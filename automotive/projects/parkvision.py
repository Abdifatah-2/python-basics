"""Estimate occupancy against a fixed empty overhead view."""
from PIL import ImageDraw
from vision import canvas, grid

parameter = "20"
hint = "Use an empty lot reference and the same view with vehicles. Four columns, two rows. Set the minimum intensity change per pixel."
cells = [(x, y, x+160, y+200) for y in (0, 200) for x in range(0, 640, 160)]


def demo():
    empty = canvas(79)
    d = ImageDraw.Draw(empty)
    for cell in cells:
        d.rectangle(cell, outline=211, width=3)
    current = empty.copy()
    d = ImageDraw.Draw(current)
    for i in [0, 2, 3, 5, 6]:
        x, y = cells[i][:2]
        d.rounded_rectangle((x+31, y+12, x+129, y+188), 21, fill=200)
        for offset in (41, 126):
            d.rectangle((x+39, y+offset, x+121, y+offset+28), fill=38)
    return empty, current


def run(data, option, images, **_):
    return grid(*images, option, cells, parking=True)
