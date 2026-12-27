"""Turn a drawing in color into one in black, so that signs that differ only in color stay different. Each color gets lines of its own. Those for
red, blue, green, purple, orange and gold are the ones engravers of coats of arms have used since the 1600s. The rest are ours."""
import numpy as np
from PIL import Image
from scipy import ndimage as nd

STEP, LINE = 40, 11
NAMES = ["white", "black", "red", "blue", "green", "purple", "orange", "yellow", "pink", "brown", "gray", "light blue"]


def classes(rgb):
    v = rgb.astype(int)
    r, g, b = v[..., 0], v[..., 1], v[..., 2]
    top, low = v.max(-1), v.min(-1)
    span = np.maximum(top - low, 1)
    hue = np.where(top == r, ((g - b) / span) % 6, np.where(top == g, (b - r) / span + 2, (r - g) / span + 4)) * 60
    out = np.zeros(r.shape, int)
    pale = span < 40
    out[pale & (top < 215)] = 10
    out[pale & (top < 85)] = 1
    c = ~pale
    out[c & ((hue < 17) | (hue >= 340))] = 2
    out[c & (hue >= 185) & (hue < 255)] = 3
    out[c & (hue >= 75) & (hue < 185)] = 4
    out[c & (hue >= 255) & (hue < 340)] = 5
    out[c & (hue >= 17) & (hue < 42)] = 6
    out[c & (hue >= 42) & (hue < 75)] = 7
    out[c & ((hue < 17) | (hue >= 290)) & (low > 115)] = 8
    out[c & (hue < 42) & (top < 165)] = 9
    out[c & (hue < 17) & (top < 165) & (low < 45)] = 2
    out[c & (hue >= 180) & (hue < 255) & (low > 95)] = 11
    out[c & (top < 70)] = 1
    return out


def hatched(im, frame=True):
    """a true and false picture, about 900 across"""
    im = im.convert("RGBA")
    z = 900 / max(im.size)
    im = im.resize((max(1, round(im.width * z)), max(1, round(im.height * z))), Image.LANCZOS)
    rgba = np.asarray(im)
    solid = rgba[..., 3] > 127
    kind = np.where(solid, classes(rgba[..., :3]), -1)
    # thin rims of mixed color between two areas take the kind of the larger area beside them
    best, most = kind.copy(), np.zeros(kind.shape)
    for k in np.unique(kind):
        near = nd.uniform_filter((kind == k).astype(float), 5) * (1.1 if k == 1 else 1)
        best, most = np.where(near > most, k, best), np.maximum(most, near)
    kind = best
    y, x = np.indices(kind.shape)
    up, down, level, tall = (x + y) % STEP < LINE * 1.3, (x - y) % STEP < LINE * 1.3, y % STEP < LINE, x % STEP < LINE
    dots = lambda s: ((x % s - s / 2) ** 2 + ((y + (x // s % 2) * s / 2) % s - s / 2) ** 2) < (LINE * .75) ** 2
    lines = {2: tall, 3: level, 4: down, 5: up, 6: level & (x % 80 < 50) | tall & (y % 80 < 50), 7: dots(44), 8: tall & (y % 50 < 26), 9: up | down, 10: dots(26),
             11: level & (x % 50 < 26)}
    ink = kind == 1
    for k, pattern in lines.items():
        ink |= (kind == k) & pattern
    grown = nd.maximum_filter(kind, 9) != nd.minimum_filter(kind, 9)
    ink |= grown & ~nd.maximum_filter(kind == 1, 9)  # black needs no line around it, and small lamps would drown in one
    edge = np.concatenate([kind[8], kind[-9], kind[:, 8], kind[:, -9]])
    if frame and (edge > 0).mean() > .2:
        ink[:9], ink[-9:], ink[:, :9], ink[:, -9:] = True, True, True, True
    return ink
