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
    """Correct brightness from aisle pixels or fixture margins, then inspect each region."""
    threshold = float(option)
    require(0 < threshold <= 255, "Use a change threshold between 0 and 255")
    ref = np.asarray(reference, float)
    target = np.asarray(current, float)
    border = np.ones(ref.shape, bool)
    for x,y,r,b in cells:
        border[y+6:b-6,x+6:r-6] = False
    offset = float(np.median((target-ref)[border]))
    corrected = target-offset
    overlay = current.convert("RGB")
    draw = ImageDraw.Draw(overlay)
    table = []
    for i,(x,y,r,b) in enumerate(cells,1):
        a,c = ref[y:b,x:r],corrected[y:b,x:r]
        diff = abs(c-a)
        score = float(diff.mean())
        if parking:
            coverage = float((diff>=threshold).mean())
            status = "Occupied" if coverage>=.22 else "Free" if coverage<.08 else "Uncertain"
            detail = round(100*coverage,1)
            changed = status!="Free"
        else:
            # This fixture has bright components seated in darker sockets.
            cut = (np.percentile(a,95)+np.median(a)) / 2
            original,observed = a>cut,c>cut
            if np.ptp(a)<20 or original.mean()<.05:
                detail = "Poor reference"
            elif observed.sum()<.4*original.sum():
                detail = "Missing"
            else:
                center = np.array(ndi.center_of_mass(observed))
                shift = np.linalg.norm(center-ndi.center_of_mass(original))
                if shift>8:
                    detail = f"Shift {shift:.1f} px"
                else:
                    detail = "Appearance" if score>=threshold else "Aligned"
            changed = detail!="Aligned"
            status = "Review" if changed else "Match"
        color = "#ff693c" if changed else "#37e6b2"
        if status=="Uncertain":
            color="#ffcc42"
        draw.rectangle((x,y,r-1,b-1),outline=color,width=4)
        draw.text((x+7,y+7),str(i),fill=color,font_size=20,stroke_width=2,stroke_fill="black")
        table.append([i,round(score,2),detail,status])
    count = lambda value: sum(row[-1]==value for row in table)
    metrics = ({"Free":count("Free"),"Occupied":count("Occupied"),"Uncertain":count("Uncertain")}
               if parking else {"Matched":count("Match"),"Review":count("Review")})
    return dict(metrics=metrics,table=table,image=encode(overlay),
                columns=["Zone","Mean change","Changed %" if parking else "Finding","Estimate"],
                note=f"Estimated brightness shift {offset:+.1f}. Fixed zones require aligned views. Shadows may change the result.")
