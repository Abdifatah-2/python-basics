from __future__ import annotations

import argparse
import json
import re
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from .calibration import calibrate_inspection
from .inspection import InspectionConfig, decode_data_url, inspect_part
from .profiles import ProfileStore
from .storage import InspectionStore


PROJECT_ROOT = Path(__file__).resolve().parents[1]
STATIC_ROOT = PROJECT_ROOT / "static"
DATA_ROOT = PROJECT_ROOT / "data"
RESULTS_ROOT = DATA_ROOT / "results"
STORE = InspectionStore(DATA_ROOT / "inspections.db")
PROFILE_STORE = ProfileStore(DATA_ROOT / "profiles")
MAX_BODY_BYTES = 100 * 1024 * 1024


def _safe_name(value: str, fallback: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "-", value.strip()).strip("-._")
    return cleaned[:80] or fallback


def _save_artifacts(
    inspection_id: int,
    reference: bytes,
    sample: bytes,
    overlay: bytes,
    difference: bytes,
) -> str:
    directory = RESULTS_ROOT / f"inspection-{inspection_id:06d}"
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "reference-image").write_bytes(reference)
    (directory / "sample-image").write_bytes(sample)
    (directory / "overlay.png").write_bytes(overlay)
    (directory / "difference-map.png").write_bytes(difference)
    return str(directory.relative_to(PROJECT_ROOT))


class InspectionHandler(BaseHTTPRequestHandler):
    server_version = "MetalInspection/0.1"

    def log_message(self, format: str, *args: Any) -> None:
        print(f"[{self.log_date_time_string()}] {format % args}")

    def _send_json(self, payload: Any, status: int = HTTPStatus.OK) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, path: Path, content_type: str) -> None:
        if not path.is_file():
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        body = path.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        request_path = urlparse(self.path).path
        if request_path in {"/", "/index.html"}:
            self._send_file(STATIC_ROOT / "index.html", "text/html; charset=utf-8")
        elif request_path == "/styles.css":
            self._send_file(STATIC_ROOT / "styles.css", "text/css; charset=utf-8")
        elif request_path == "/app.js":
            self._send_file(STATIC_ROOT / "app.js", "application/javascript; charset=utf-8")
        elif request_path == "/api/health":
            self._send_json({"status": "ok", "service": "metal-defect-inspection"})
        elif request_path == "/api/recent":
            self._send_json({"inspections": STORE.recent()})
        elif request_path == "/api/profiles":
            self._send_json({"profiles": PROFILE_STORE.list()})
        else:
            self.send_error(HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        parsed_url = urlparse(self.path)
        request_path = parsed_url.path
        if request_path == "/api/inspect/raw":
            self._inspect_raw_image(parse_qs(parsed_url.query))
            return
        if request_path not in {"/api/inspect", "/api/profiles", "/api/calibrate"}:
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > MAX_BODY_BYTES:
                raise ValueError("Request must be between 1 byte and 30 MB")
            payload = json.loads(self.rfile.read(length))
            requested_config = InspectionConfig(
                difference_threshold=int(payload.get("difference_threshold", 28)),
                minimum_defect_area=int(payload.get("minimum_defect_area", 24)),
                maximum_defect_ratio=float(payload.get("maximum_defect_ratio", 0.003)),
                blur_radius=float(payload.get("blur_radius", 1.2)),
                morphology_size=int(payload.get("morphology_size", 3)),
                maximum_alignment_shift=int(payload.get("maximum_alignment_shift", 12)),
            )
            if request_path == "/api/calibrate":
                profile_id = str(payload.get("profile_id", "")).strip()
                if profile_id:
                    profile = PROFILE_STORE.get(profile_id)
                    reference = profile.reference_png
                    requested_config = profile.config
                else:
                    reference = decode_data_url(payload["reference_image"])
                good_images = [decode_data_url(value) for value in payload.get("good_images", [])]
                defective_images = [decode_data_url(value) for value in payload.get("defective_images", [])]
                calibration = calibrate_inspection(
                    reference,
                    good_images,
                    defective_images,
                    requested_config,
                )
                self._send_json(calibration.to_dict())
                return
            if request_path == "/api/profiles":
                reference = decode_data_url(payload["reference_image"])
                profile = PROFILE_STORE.save(
                    str(payload["profile_id"]),
                    str(payload.get("display_name", payload["profile_id"])),
                    reference,
                    requested_config,
                )
                self._send_json({"profile": profile.summary()}, HTTPStatus.CREATED)
                return

            sample = decode_data_url(payload["sample_image"])
            profile_id = str(payload.get("profile_id", "")).strip()
            if profile_id:
                profile = PROFILE_STORE.get(profile_id)
                reference = profile.reference_png
                config = profile.config
            else:
                reference = decode_data_url(payload["reference_image"])
                config = requested_config
            result = inspect_part(reference, sample, config)
            part_id = _safe_name(str(payload.get("part_id", "unknown")), "unknown")
            operator = _safe_name(str(payload.get("operator", "operator")), "operator")

            inspection_id = STORE.add(part_id, operator, result)
            artifact_directory = None
            if bool(payload.get("retain_images", False)):
                artifact_directory = _save_artifacts(
                    inspection_id,
                    reference,
                    sample,
                    result.overlay_png,
                    result.difference_png,
                )
                with STORE._connect() as connection:
                    connection.execute(
                        "UPDATE inspections SET artifact_directory = ? WHERE id = ?",
                        (artifact_directory, inspection_id),
                    )

            response = result.to_dict(include_images=True)
            response.update(
                {
                    "inspection_id": inspection_id,
                    "part_id": part_id,
                    "operator": operator,
                    "artifact_directory": artifact_directory,
                    "profile_id": profile_id or None,
                }
            )
            self._send_json(response)
        except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
            self._send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
        except Exception as exc:
            self._send_json({"error": f"Inspection failed: {exc}"}, HTTPStatus.INTERNAL_SERVER_ERROR)

    def _inspect_raw_image(self, query: dict[str, list[str]]) -> None:
        """Low-overhead binary image endpoint for ESP32 and industrial cameras."""
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 12 * 1024 * 1024:
                raise ValueError("Raw image must be between 1 byte and 12 MB")
            content_type = self.headers.get("Content-Type", "").split(";", 1)[0].strip()
            if content_type not in {"image/jpeg", "image/png"}:
                raise ValueError("Content-Type must be image/jpeg or image/png")
            profile_id = query.get("profile_id", [""])[0].strip()
            if not profile_id:
                raise ValueError("profile_id is required")
            profile = PROFILE_STORE.get(profile_id)
            sample = self.rfile.read(length)
            result = inspect_part(profile.reference_png, sample, profile.config)
            part_id = _safe_name(query.get("part_id", ["ESP32"])[0], "ESP32")
            operator = _safe_name(query.get("operator", ["ESP32-CAM"])[0], "ESP32-CAM")
            inspection_id = STORE.add(part_id, operator, result)
            retain_images = query.get("retain_images", ["false"])[0].lower() in {"1", "true", "yes"}
            artifact_directory = None
            if retain_images:
                artifact_directory = _save_artifacts(
                    inspection_id,
                    profile.reference_png,
                    sample,
                    result.overlay_png,
                    result.difference_png,
                )
                with STORE._connect() as connection:
                    connection.execute(
                        "UPDATE inspections SET artifact_directory = ? WHERE id = ?",
                        (artifact_directory, inspection_id),
                    )
            response = result.to_dict(include_images=False)
            response.update(
                {
                    "inspection_id": inspection_id,
                    "part_id": part_id,
                    "profile_id": profile_id,
                    "artifact_directory": artifact_directory,
                }
            )
            self._send_json(response)
        except (KeyError, TypeError, ValueError) as exc:
            self._send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
        except Exception as exc:
            self._send_json({"error": f"Raw inspection failed: {exc}"}, HTTPStatus.INTERNAL_SERVER_ERROR)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the metal defect inspection web app")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=3000)
    args = parser.parse_args()
    server = ThreadingHTTPServer((args.host, args.port), InspectionHandler)
    print(f"Metal inspection server: http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()

