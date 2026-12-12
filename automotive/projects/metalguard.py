"""Compare aligned parts after compensating for a global exposure shift."""
import numpy as np
from PIL import ImageDraw
from scipy import ndimage as ndi
from vision import canvas, inspect, require

parameter = "38"
hint = "Upload a known-good reference and an aligned test photo. Set intensity difference from 1 to 255."


def demo():
    reference = canvas(58)
    d = ImageDraw.Draw(reference)
    d.regular_polygon((320, 200, 178), 6, rotation=30, fill=184, outline=210, width=8)
    d.ellipse((253, 133, 387, 267), fill=51, outline=230, width=8)
    test = reference.copy()
    d = ImageDraw.Draw(test)
    d.line([(390, 105), (414, 148), (432, 189)], fill=60, width=6)
    d.ellipse((214, 218, 228, 230), fill=80)
    return reference, test


def run(data, option, images, **_):
    threshold = float(option)
    require(0 < threshold <= 255, "Check intensity threshold")
    ref, current = images
    residual = np.asarray(current, float)-np.asarray(ref, float)
    mask = abs(residual-np.median(residual)) >= threshold
    return inspect(current, ndi.binary_closing(mask), 18, "Changes of at least 18 pixels are boxed.")
