"""One-class visual screening for centered objects on dark backgrounds."""
import io
import numpy as np
from PIL import Image, ImageOps
from scipy import ndimage as ndi

N = 256
Y, X = np.indices((N, N))
R = np.hypot(X-127.5, Y-127.5)/128


def describe(raw):
    with Image.open(io.BytesIO(raw), formats=['PNG', 'JPEG']) as im:
        if im.width * im.height > 12000000 or min(im.size) < 120:
            raise ValueError('Unsupported image size')
        frame = ImageOps.fit(ImageOps.exif_transpose(im).convert('RGB'), (N, N))
    rgb = np.asarray(frame, dtype=float)
    gray = rgb.mean(axis=2)
    if np.std(gray) < 12 or (gray > 250).mean() > .15:
        raise ValueError('Low contrast or excessive glare')
    face = gray > np.median(gray[R > 1.15]) + 22
    if not .12 < face.mean() < .84:
        raise ValueError('Check background, framing and exposure')
    inner = ndi.binary_erosion(face, iterations=4)
    if inner.sum() < 1500:
        raise ValueError('Insufficient surface area')
    detail = abs(gray - ndi.gaussian_filter(gray, 2))
    texture = ndi.uniform_filter(detail, 7)
    chroma = rgb.max(2)-rgb.min(2)
    v = [face.mean(), inner.mean()]
    for band in [.25,.35,.45,.55,.65,.75,.85,.95]:
        region = (R >= band-.1) & (R < band)
        v.extend([gray[region].mean(), face[region].mean()])
    for field in [gray, texture, chroma, detail]:
        v.extend(np.percentile(field[inner], [5,50,95,99.5]))
    return np.array(v)


class Detector:
    def __init__(self, examples):
        x = np.asarray(examples)
        if len(x) < 10:
            raise ValueError('At least 10 usable known-good images required')
        self.center = np.median(x, axis=0)
        self.scale = np.maximum(1.4826*np.median(abs(x-self.center), axis=0),
                                np.where(abs(self.center) <= 1, .015, 1.5))
        self.limit = max(3., float(np.percentile([self.score(v) for v in x], 95))*1.25)

    def score(self, features):
        z = np.sort(abs(features-self.center)/self.scale)
        return float(z[-4:].mean())

    def check(self, raw):
        try:
            score = self.score(describe(raw))
        except (ValueError, OSError, Image.DecompressionBombError):
            return 'REVIEW', None
        return ('FLAG' if score >= self.limit else 'CLEAR'), score
