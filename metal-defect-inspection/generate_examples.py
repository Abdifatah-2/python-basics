from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter


OUTPUT = Path(__file__).resolve().parent / "examples"
OUTPUT.mkdir(exist_ok=True)


def base_part() -> Image.Image:
    image = Image.new("RGB", (720, 480), (25, 30, 34))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((110, 75, 610, 405), radius=35, fill=(145, 151, 156), outline=(211, 217, 220), width=6)
    draw.ellipse((170, 165, 250, 245), fill=(27, 31, 34), outline=(205, 210, 214), width=4)
    draw.ellipse((470, 165, 550, 245), fill=(27, 31, 34), outline=(205, 210, 214), width=4)
    draw.rectangle((310, 285, 410, 335), fill=(70, 76, 80), outline=(215, 220, 223), width=3)
    return image.filter(ImageFilter.GaussianBlur(0.35))


reference = base_part()
reference.save(OUTPUT / "reference-good.png")
reference.copy().save(OUTPUT / "sample-pass.png")

scratch = reference.copy()
scratch_draw = ImageDraw.Draw(scratch)
scratch_draw.line((185, 345, 495, 115), fill=(40, 42, 43), width=11)
scratch_draw.line((190, 348, 500, 118), fill=(225, 228, 230), width=2)
scratch.save(OUTPUT / "sample-fail-scratch.png")

missing = reference.copy()
missing_draw = ImageDraw.Draw(missing)
missing_draw.ellipse((470, 165, 550, 245), fill=(145, 151, 156))
missing.save(OUTPUT / "sample-fail-missing-hole.png")

print(f"Generated examples in {OUTPUT}")

