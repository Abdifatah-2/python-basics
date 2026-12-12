"""Common grayscale image I/O, synthetic fixtures and region geometry."""
import base64
import io
import numpy as np
from PIL import Image, ImageDraw, ImageOps
from scipy import ndimage as ndi
from common import require

SIZE = (640, 400)


def canvas(level):
    noise = np.random.default_rng(42).normal(level, 4, SIZE[::-1])
    return Image.fromarray(noise.clip(0, 255).astype("uint8"))


def encode(image):
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode()


def load(content):
    raw = base64.b64decode(content.split(",", 1)[-1], validate=True)
    with Image.open(io.BytesIO(raw), formats=["PNG", "JPEG"]) as image:
        require(image.width*image.height <= 12000000, "Use an image up to 12 MP")
        return ImageOps.exif_transpose(image).convert("L").resize(SIZE)


def inspect(image, mask, minimum, label):
    regions, count = ndi.label(mask, structure=np.ones((3, 3)))
    sizes = np.bincount(regions.ravel())
    overlay = image.convert("RGB")
    draw = ImageDraw.Draw(overlay)
    table = []
    for idx, (ys, xs) in enumerate(ndi.find_objects(regions), 1):
        if sizes[idx] < minimum:
            continue
        x, y = xs.start, ys.start
        draw.rectangle((x, y, xs.stop-1, ys.stop-1), outline="#ff6036", width=3)
        table.append([len(table)+1, x, y, int(sizes[idx])])
    return dict(metrics={"Candidates": len(table), "Marked pixels": sum(r[-1] for r in table),
                         "Result": "Review" if table else "No flags"},
                columns=["Region", "Left", "Top", "Area (px)"], table=table,
                image=encode(overlay), note=label + " Coordinates use a 640 × 400 frame.")


def grid(reference, current, option, cells, parking=False):
    threshold = float(option)
    require(0 < threshold <= 255, "Use a change threshold between 0 and 255")
    ref = np.asarray(reference, float)
    target = np.asarray(current, float)
    delta = abs(target-ref)
    overlay = current.convert("RGB")
    draw = ImageDraw.Draw(overlay)
    table = []
    flags = 0
    for i, (x, y, right, bottom) in enumerate(cells, 1):
        score = float(delta[y:bottom, x:right].mean())
        changed = score >= threshold
        flags += changed
        status = ("Occupied" if changed else "Free") if parking else ("Review" if changed else "Match")
        color = "#ff693c" if changed else "#37e6b2"
        draw.rectangle((x, y, right-1, bottom-1), outline=color, width=4)
        draw.text((x+7, y+7), str(i), fill=color, font_size=20, stroke_width=2, stroke_fill="black")
        table.append([i, round(score, 2), status])
    metrics = ({"Free": len(cells)-flags, "Occupied": flags} if parking else
               {"Matched": len(cells)-flags, "Review": flags})
    return dict(metrics=metrics, table=table, image=encode(overlay),
                columns=["Zone", "Mean change", "Estimate"],
                note="Zones are fixed. Alignment, lighting or shadows can change the result.")
