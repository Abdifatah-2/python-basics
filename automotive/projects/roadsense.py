"""Separate elongated marks from broad dark patches on cropped road surfaces."""
import numpy as np
from scipy import ndimage as ndi
from PIL import ImageDraw
from vision import canvas, encode, require

parameter = "26"
hint = "Use a close road-surface crop. Adjust minimum local darkness from 1 to 255."


def demo():
    road = canvas(145)
    d = ImageDraw.Draw(road)
    d.line([(70,240),(155,218),(204,236),(260,218)],fill=59,width=9)
    d.ellipse((431,85,493,125),fill=73)
    return [road]


def run(data, option, images, **_):
    threshold = float(option)
    require(0 < threshold <= 255, "Check contrast threshold")
    gray = np.asarray(images[0], float)
    contrast = ndi.uniform_filter(gray,141)-ndi.gaussian_filter(gray,1)
    mask = ndi.binary_opening(contrast>=threshold,iterations=2)
    labels,_ = ndi.label(mask,np.ones((3,3)))
    overlay = images[0].convert("RGB")
    draw = ImageDraw.Draw(overlay)
    table = []
    for i,(ys,xs) in enumerate(ndi.find_objects(labels),1):
        region = labels[ys,xs]==i
        size = int(region.sum())
        if size<180:
            continue
        lo,hi = np.linalg.eigvalsh(np.cov(np.nonzero(region)))
        ratio = float(np.sqrt(hi/max(lo,.01)))
        elongated = ratio>=3
        name = "Elongated" if elongated else "Broad"
        draw.rectangle((xs.start,ys.start,xs.stop-1,ys.stop-1),width=3,
                       outline="#ff7046" if elongated else "#76fdd8")
        table.append([name,size,round(ratio,2),round(float(contrast[ys,xs][region].mean()),2),
                      xs.start,ys.start])
    table.sort(key=lambda r:-r[1])
    return dict(metrics={"Candidates":len(table),"Elongated":sum(r[0]=="Elongated" for r in table),
                         "Coverage":f"{100*sum(r[1] for r in table)/gray.size:.2f}%"},
                image=encode(overlay),columns=["Shape","Area px","Axis ratio","Contrast","Left","Top"],
                table=table,note="Shapes are measured at 640 × 400. Shadows and markings can mimic damage. No depth or severity estimate.")
