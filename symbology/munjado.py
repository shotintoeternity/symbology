"""Trace the eight characters of a Korean munjado screen into munjado.tsv. Needs pillow, scipy, potracer and skia-pathops.

  munjado.py <2017.6_full.tif>
The scan is Cleveland Museum of Art 2017.6, which the museum gave to the public domain (CC0):
https://www.clevelandart.org/art/2017.6   file: https://openaccess-cdn.clevelandart.org/2017.6/2017.6_full.tif"""
import re
import sys
from pathlib import Path as File
import numpy as np
import potrace
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from drawings import HERE, fill, outline

Image.MAX_IMAGE_PIXELS = None
# Per character: its meaning and pictures; its box on the screen, as if that were 1700 wide; then what to erase (the still life
# below) and what to fill, on a crop 470 wide.
PANELS = [
    ("孝", "filial piety, with a carp, bamboo, a fan and a zither", (1506.5, 91.5, 1646, 330), [[(20, 640), (48, 660), (78, 705), (110, 745), (150, 770), (200, 784), (250, 765), (285, 715), (300, 640), (470, 600), (470, 830), (20, 830)]], []),
    ("悌", "brotherly love, with a lotus and a pair of birds", (1299.5, 91.5, 1439, 306), [[(60, 700), (240, 690), (305, 684), (335, 672), (345, 666), (470, 666), (470, 730), (60, 730)]], []),
    ("忠", "loyalty, with a dragon, a fish, a clam and a shrimp", (1091.5, 91.5, 1231.5, 306), [[(45, 661), (110, 658), (110, 730), (45, 730)], [(180, 703), (300, 703), (300, 730), (180, 730)]], []),
    ("信", "trust, with two birds that carry a letter", (884.5, 91.5, 1024, 290), [[(100, 636), (145, 622), (180, 622), (212, 640), (212, 680), (100, 680)], [(370, 601), (470, 601), (470, 680), (370, 680)]], []),
    ("禮", "propriety, with a turtle that carries a book", (677, 91.5, 816.5, 306), [[(145, 693), (470, 693), (470, 730), (80, 730), (80, 700), (100, 700), (104, 712), (143, 712)]], []),
    ("義", "righteousness, with a pair of birds and plum blossom", (468.5, 91.5, 609.5, 322), [[(205, 632), (215, 640), (262, 700), (300, 732), (345, 741), (440, 738), (470, 738), (470, 780), (110, 780), (110, 728), (150, 722), (175, 690), (190, 655)]], []),
    ("廉", "integrity, with a crab and a pine", (261.5, 91.5, 400.5, 306), [[(0, 680), (236, 677), (350, 670), (360, 735), (0, 735)]], [[(225, 640), (345, 640), (352, 666), (240, 674), (225, 674)]]),
    ("恥", "a sense of shame, with the hare in the moon and a pagoda", (53.5, 91.5, 194.5, 306), [[(212, 606), (255, 588), (290, 603), (330, 616), (360, 616), (365, 730), (40, 730), (40, 690), (200, 660)]], []),
]


def sizes(m):
    lab, _ = nd.label(m)
    n = np.bincount(lab.ravel())
    n[0] = 0
    return n[lab]


def ink(crop, erase, add):
    a = np.asarray(crop).astype(float)
    light = np.stack([nd.gaussian_filter(a[..., k], 1.6) for k in range(3)], 2) @ [.3, .59, .11]
    solid = sizes(nd.gaussian_filter(light, 1.2) < 64) > 9000  # the brush strokes. What is painted on them stays white
    near = nd.binary_closing(nd.binary_fill_holes(solid), iterations=4)
    lines = ((light < nd.gaussian_filter(light, 26) - 13) | (light < 78)) & ~near  # the pictures around them, as line art
    lines = sizes(nd.binary_opening(lines)) > 420
    mask = Image.fromarray(((solid | nd.binary_dilation(lines, iterations=1)) * 255).astype("uint8"))
    draw, z = ImageDraw.Draw(mask), 1400 / 470
    for shapes, color in ((add, 255), (erase, 0)):
        for s in shapes:
            draw.polygon([(x * z, y * z) for x, y in s], fill=color)
    m = np.asarray(mask) > 127
    m = sizes(m) > 420
    return ~(sizes(~m) > 90)


def trace(m, corner, slack):
    """The outline of what is True in an array."""
    d = ""
    for c in potrace.Bitmap(~m).trace(turdsize=60, alphamax=corner, opttolerance=slack):  # potracer turns an array around, so it gets the paper
        d += f"M{c.start_point.x:.1f} {c.start_point.y:.1f} "
        for s in c.segments:
            d += "L{:.1f} {:.1f} L{:.1f} {:.1f} ".format(s.c.x, s.c.y, s.end_point.x, s.end_point.y) if s.is_corner else \
                "C{:.1f} {:.1f} {:.1f} {:.1f} {:.1f} {:.1f} ".format(s.c1.x, s.c1.y, s.c2.x, s.c2.y, s.end_point.x, s.end_point.y)
        d += "Z "
    return fill(d)


whole = lambda d: re.sub(r"-?\d+\.\d+", lambda n: str(round(float(n[0]))), d)

if __name__ == "__main__":
    scan, rows = Image.open(sys.argv[1]), []
    k = scan.size[0] / 1700
    for char, meaning, box, erase, add in PANELS:
        crop = scan.crop(tuple(round(v * k) for v in box)).convert("RGB")
        m = ink(crop.resize((1400, round(1400 * crop.size[1] / crop.size[0])), Image.LANCZOS), erase, add)
        p = trace(m, 1.15, .6)
        x0, y0, x1, y1 = p.bounds
        z = 1040 / (y1 - y0)
        rows.append(f"Munjado: {char}\tKorean picture letter for {meaning}\t{round((x1 - x0) * z + 80)}\t{whole(outline(p, (z, 0, 0, -z, 40 - x0 * z, 860 + y0 * z)))}")
        print(char, round((x1 - x0) * z), len(rows[-1]))
    (HERE / "munjado.tsv").write_text("\n".join(rows) + "\n", "utf-8")
