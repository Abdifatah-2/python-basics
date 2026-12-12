"""Compare a six-position fixture against a fully assembled example."""
from PIL import ImageDraw
from vision import canvas, grid

parameter = "18"
hint = "Use a complete fixture as reference. Center each component in a 3 × 2 grid. Set mean change threshold."
cells = [(x-78, y-74, x+78, y+74) for y in (100, 300) for x in (106, 320, 534)]


def demo():
    frames = []
    for missing in ((), (1, 5)):
        frame = canvas(92)
        d = ImageDraw.Draw(frame)
        for i, (x, y, _, _) in enumerate(cells):
            d.ellipse((x+19, y+14, x+137, y+134), fill=44)
            if i not in missing:
                d.regular_polygon((x+78, y+74, 54), 6, fill=207)
                d.ellipse((x+57, y+53, x+99, y+95), fill=64)
        frames.append(frame)
    return frames


def run(data, option, images, **_):
    return grid(*images, option, cells)
