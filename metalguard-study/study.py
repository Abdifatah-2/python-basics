"""Reproducible, offline inspection experiment for fixed-view metal parts."""
import argparse
import base64
import csv
import io
import json
import platform
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageOps
from scipy import ndimage as ndi
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent
SIZE = 160
Y, X = np.indices((SIZE, SIZE))
R = np.hypot(X-80, Y-80)
EDGE = np.maximum(abs(X-80), abs(X-80)*.5 + abs(Y-80)*.866)
FACE = (EDGE < 64) & (R > 25)
ROI = (EDGE < 59) & (R > 30)
REFERENCE = np.where(FACE, 157 + (X-80)*.21 + 3*np.sin(Y*2), 34.)
SPLITS = {"train": (31, 240), "validation": (47, 120), "test": (89, 240)}


def simulate(seed, index):
    rng = np.random.default_rng([seed, index])
    kind = ["clean", "scratch", "clean", "pit"][index % 4]
    lighting = ["diffuse", "uneven"][(index//4) % 2]
    frame = REFERENCE + rng.uniform(-20, 20)
    frame += rng.normal(0, rng.uniform(2, 8), R.shape)
    frame += rng.normal(0, 2, (SIZE, 1))
    if lighting == "uneven":
        frame += rng.uniform(20, 55)*np.sin(X/36 + rng.uniform(0, 6))
    if kind != "clean":
        theta = rng.uniform(0, 2*np.pi)
        a, b = np.cos(theta), np.sin(theta)
        along = (X-80)*a + (Y-80)*b - rng.uniform(38, 51)
        across = (Y-80)*a - (X-80)*b
        if kind == "pit":
            mark = np.hypot(along, across) <= rng.uniform(1.6, 5)
        else:
            mark = (abs(along) < rng.uniform(.65, 1.8)) & (abs(across) < rng.uniform(6, 17))
        frame[mark & ROI] -= rng.uniform(16, 85)
    return frame.clip(0, 255).astype('uint8'), kind, lighting


def features(frame, reference=REFERENCE):
    """Only intensities inside the inset face contribute to the residual."""
    delta = frame.astype(float) - reference
    smooth = ndi.uniform_filter
    background = smooth(delta*ROI, 21)/np.maximum(smooth(ROI.astype(float), 21), .01)
    residual = np.where(ROI, np.abs(delta-background), 0)
    mask = residual > 19
    mask &= ndi.convolve(mask.astype(int), np.ones((3, 3), int)) >= 3
    labels, count = ndi.label(mask, np.ones((3, 3)))
    sizes = np.bincount(labels.ravel())[1:]
    area = int(sizes.max()) if count else 0
    peak = float(smooth(residual, 3)[ROI].max())
    spread = float(np.median(residual[ROI]))
    vector = [area, peak, spread, peak/(spread+1), int(mask.sum())]
    box = None
    if count:
        yy, xx = np.where(labels == sizes.argmax()+1)
        box = [int(xx.min()-3), int(yy.min()-3), int(xx.max()+3), int(yy.max()+3)]
    return vector, box


def batch(split):
    seed, n = SPLITS[split]
    rows = [simulate(seed, i) for i in range(n)]
    return rows, np.array([kind != "clean" for _, kind, _ in rows])


def calibrate(scores, truth):
    """Maximize balanced accuracy. Break ties in favor of higher sensitivity."""
    def objective(t):
        recall = np.mean(scores[truth] >= t)
        return recall + np.mean(scores[~truth] < t), recall
    return float(max(np.append(np.unique(scores), np.nextafter(max(scores), np.inf)), key=objective))


def fit():
    train, labels = batch("train")
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    model.fit([features(f)[0] for f, _, _ in train], labels)
    validation, labels = batch("validation")
    x = np.array([features(f)[0] for f, _, _ in validation])
    return model, calibrate(x[:, 0], labels), calibrate(model.predict_proba(x)[:, 1], labels)


def inspect(frame, model, area_limit, score_limit, reference=REFERENCE):
    start = time.perf_counter()
    x, box = features(frame, reference)
    score = float(model.predict_proba([x])[0, 1])
    elapsed = (time.perf_counter()-start)*1000
    rule, learned = x[0] >= area_limit, score >= score_limit
    clipped = float(np.mean((frame[ROI] <= 3) | (frame[ROI] >= 252)))
    invalid = clipped > .05 or np.std(frame) < 5
    status = "REVIEW" if invalid or rule != learned else ("FLAG" if rule else "CLEAR")
    return dict(area=x[0], score=round(score, 6), rule=int(rule), learned=int(learned),
                status=status, ms=round(elapsed, 4)), box


def metrics(rows, method):
    defect = [r for r in rows if r["kind"] != "clean"]
    clean = [r for r in rows if r["kind"] == "clean"]
    tp = sum(r[method] for r in defect)
    fp = sum(r[method] for r in clean)
    return dict(tp=tp, fn=len(defect)-tp, fp=fp, tn=len(clean)-fp,
                recall=round(100*tp/len(defect), 2), false_reject=round(100*fp/len(clean), 2))


def picture(frame, box):
    image = Image.fromarray(frame).convert("RGB")
    if box:
        ImageDraw.Draw(image).rectangle(box, outline="#ff6035", width=2)
    buffer = io.BytesIO()
    image.save(buffer, "JPEG", quality=86)
    return base64.b64encode(buffer.getvalue()).decode()


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def run(out):
    out.mkdir(exist_ok=True, parents=True)
    params = fit()
    samples, _ = batch("test")
    rows, images = [], []
    for i, (frame, kind, light) in enumerate(samples):
        result, box = inspect(frame, *params)
        rows.append(dict(part=f"MG-{i+1:03}", kind=kind, light=light, **result))
        images.append(picture(frame, box if result["status"] != "CLEAR" else None))
    summary = {"area_limit": params[1], "score_limit": params[2],
               "system": platform.platform(), "python": platform.python_version()}
    for group in ("all", "diffuse", "uneven"):
        subset = [r for r in rows if group == "all" or r["light"] == group]
        summary[group] = {m: metrics(subset, m) for m in ("rule", "learned")}
    summary["triage"] = {s: [sum(r["status"] == s and (r["kind"] != "clean") == d
                                   for r in rows) for d in (False, True)]
                         for s in ("CLEAR", "REVIEW", "FLAG")}
    summary["ms_p50_p95"] = np.percentile([r["ms"] for r in rows], [50, 95]).round(3).tolist()
    write_csv(out/"results.csv", rows)
    (out/"summary.json").write_text(json.dumps(summary, indent=2))
    page = (ROOT/"dashboard.html").read_text(encoding="utf-8")
    page = page.replace("/*DATA*/", json.dumps([summary, rows, images]))
    (out/"index.html").write_text(page, encoding="utf-8")
    print(json.dumps(summary, indent=2))


def photo(path):
    with Image.open(path) as image:
        if image.width*image.height > 16000000:
            raise ValueError("Use images under 16 megapixels")
        return np.asarray(ImageOps.exif_transpose(image).convert("L").resize((SIZE, SIZE)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=Path("output"))
    parser.add_argument("--pair", nargs=2, type=Path, metavar=("REFERENCE", "TEST"))
    args = parser.parse_args()
    if args.pair:
        ref, test = map(photo, args.pair)
        result, box = inspect(test, *fit(), reference=ref)
        args.out.mkdir(exist_ok=True, parents=True)
        (args.out/"candidate.jpg").write_bytes(base64.b64decode(picture(test, box)))
        print(json.dumps(result, indent=2))
    else:
        run(args.out)
