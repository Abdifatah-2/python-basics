"""Find dark depressions in a cropped road surface by local contrast."""
import numpy as np
from scipy import ndimage as ndi
from PIL import ImageDraw
from vision import canvas, inspect, require

parameter = "26"
hint = "Use a close road-surface crop. Adjust minimum local darkness from 1 to 255."


def demo():
    road = canvas(145)
    d = ImageDraw.Draw(road)
    d.polygon([(100, 240), (130, 206), (218, 221), (240, 260), (140, 276)], fill=59)
    d.ellipse((431, 85, 493, 125), fill=73)
    return [road]


def run(data, option, images, **_):
    threshold = float(option)
    require(0 < threshold <= 255, "Check contrast threshold")
    gray = np.asarray(images[0], float)
    mask = ndi.uniform_filter(gray, 141)-ndi.gaussian_filter(gray, 1) >= threshold
    return inspect(images[0], ndi.binary_opening(mask, iterations=2), 180,
                   "Dark patches are candidates only. Shadows and road markings can trigger flags.")
