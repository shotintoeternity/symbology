"""Trace share-alike drawings of signs into shared.tsv, and list who made each one in shared-credits.tsv. Needs pillow, numpy, scipy, potracer
and skia-pathops.

  shared.py <folder>
The folder has list.tsv (file, sign, meaning, artist, license, page) and the pictures it names, all from commons.wikimedia.org. These
drawings are under Creative Commons licenses that ask for credit and, for most, for the same license on whatever is made from them. So they are a
font of their own, Symbology Shared, under CC BY-SA 4.0. New signs go at the end of the list, so that no code changes."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path as File
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from drawings import HERE, outline
from munjado import trace, whole


def draw(file):
    im = Image.open(file).convert("RGBA")
    im.thumbnail((960, 960), Image.LANCZOS)
    solid, gray = np.asarray(im)[..., 3] > 127, np.asarray(im.convert("L"))
    ink = solid & (gray < 128)
    if not ink.any():  # white on nothing
        ink = solid
    big = max(1, round(1100 / max(ink.shape)))
    ink = np.pad(ink, 8)
    if big > 1:
        ink = nd.zoom(nd.gaussian_filter(ink.astype(float), .6), big, order=3) > .5
    p = trace(ink, 1.05, .5)
    x0, y0, x1, y1 = p.bounds
    z = min(960 / (y1 - y0), 1200 / (x1 - x0))
    return round((x1 - x0) * z + 90), whole(outline(p, (z, 0, 0, -z, 45 - x0 * z, 360 + (y0 + y1) / 2 * z)))


if __name__ == "__main__":
    folder = File(sys.argv[1])
    signs = [line.split("\t") for line in (folder / "list.tsv").read_text("utf-8").splitlines()]
    with ProcessPoolExecutor() as pool:
        drawn = list(pool.map(draw, [folder / s[0] for s in signs]))
    (HERE / "shared.tsv").write_text("symbol\tmeaning\twidth\toutline\n" + "".join(
        f"{name}\t{meaning}\t{w}\t{d}\n" for (_, name, meaning, *_), (w, d) in zip(signs, drawn)), "utf-8")
    (HERE / "shared-credits.tsv").write_text("symbol\tartist\tlicense\tsource\n" + "".join(
        f"{name}\t{artist}\t{license}\t{page}\n" for _, name, _, artist, license, page in signs), "utf-8")
    print(len(signs), "shared signs")
