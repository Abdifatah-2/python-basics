"""Local-only portfolio server. All input is processed in memory."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import importlib
import batch
import json
from pathlib import Path
import webbrowser
import sys
from vision import load, encode
from common import require

ROOT = Path(__file__).parent
NAMES = ["MetalGuard", "TruckPilot", "DriveGuard", "AutoPredict", "FactoryVision",
         "RoadSense", "FleetMind", "BatteryIQ", "ParkVision", "AutoDoc"]
MODULES = {name: importlib.import_module("projects." + name.lower()) for name in NAMES}


def describe(name):
    module = MODULES[name]
    return dict(title=module.__doc__, hint=module.hint, parameter=module.parameter,
                sample=getattr(module, "sample", ""),
                images=[encode(im) for im in module.demo()] if hasattr(module, "demo") else [])


def analyze(payload):
    name = payload["name"]
    module = MODULES[name]
    images = []
    if hasattr(module, "demo"):
        supplied = payload.get("images", [])
        if supplied:
            require(len(supplied) == len(module.demo()), "Check number of images")
            images = [load(item) for item in supplied]
        else:
            images = module.demo()
    return module.run(payload.get("data", ""), payload["option"], images=images)


class Handler(BaseHTTPRequestHandler):
    def send(self, body, mime="application/json", status=200):
        if mime == "application/json":
            body = json.dumps(body, allow_nan=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", "default-src 'self'; img-src 'self' data: blob:; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(body)

    def valid_host(self):
        return self.headers.get("Host") == f"127.0.0.1:{self.server.server_port}"

    def do_GET(self):
        if not self.valid_host():
            return self.send_error(403)
        if self.path == "/catalog":
            return self.send({name: describe(name) for name in NAMES})
        if self.path == "/batch.zip":
            raw = batch.bundle(MODULES)
            self.send_response(200)
            self.send_header("Content-Type","application/zip")
            self.send_header("Content-Disposition",'attachment; filename="Lab-results.zip"')
            self.send_header("Content-Length",str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
            return
        files = {"/": ("templates/index.html", "text/html"),
                 "/app.js": ("static/app.js", "text/javascript"),
                 "/style.css": ("static/style.css", "text/css")}
        if self.path not in files:
            return self.send_error(404)
        path, mime = files[self.path]
        self.send((ROOT/path).read_bytes(), mime)

    def do_POST(self):
        if not self.valid_host() or self.path != "/run" or self.headers.get_content_type() != "application/json":
            return self.send_error(403)
        try:
            size = int(self.headers.get("Content-Length", "0"))
            require(0 < size <= 18000000, "Limit request size to 18 MB")
            result = analyze(json.loads(self.rfile.read(size)))
            self.send(result)
        except (ValueError, OSError) as exc:
            self.send({"error": str(exc)}, status=400)
        except Exception:
            self.send({"error": "Check the input format and image dimensions."}, status=400)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 8765), Handler)
    url = "http://127.0.0.1:8765"
    print(url, flush=True)
    if "--no-browser" not in sys.argv:
        webbrowser.open(url)
    server.serve_forever()
