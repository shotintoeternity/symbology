"""Trace share-alike drawings of signs into shared.tsv, and list who made each one in shared-credits.tsv. Needs pillow, numpy, scipy, potracer,
skia-pathops, resvg-py and fonttools.

  shared.py <folder>
The folder has list.tsv (file, sign, meaning, artist, license, page) and the pictures it names. A picture can also be a glyph: font.ttf#name. Signs
that shared.tsv already has stay as they are, and new ones go at the end, so that no code changes. The drawings are from commons.wikimedia.org,
OpenMoji (https://openmoji.org, black versions) and Byblos Syllabary (https://github.com/justinmeader/byblos-syllabary-font). These
drawings are under Creative Commons licenses that ask for credit and, for most, for the same license on whatever is made from them. So they are a
font of their own, Symbology Shared, under CC BY-SA 4.0."""
import hashlib
import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from io import BytesIO
from pathlib import Path as File
import numpy as np
import resvg_py
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from pathops import Path
from PIL import Image
from scipy import ndimage as nd
from drawings import HERE, outline
from hatch import hatched
from munjado import trace, whole


def picture(file, width):
    """an SVG as pixels. resvg refuses some that give their size in millimeters, so those get a size from their view box"""
    try:
        return Image.open(BytesIO(bytes(resvg_py.svg_to_bytes(svg_path=str(file), width=width))))
    except ValueError:
        text = file.read_text("utf-8")
        head = re.search(r"<svg\b[^>]*>", text, re.S)[0]
        size = lambda name: float(re.search(rf'\s{name}="([\d.]+)', head)[1])
        box = re.search(r'viewBox="([^"]+)"', head)
        w, h = map(float, re.split(r"[ ,]+", box[1].strip())[2:]) if box else (size("width"), size("height"))
        new = re.sub(r'\s(width|height)="[^"]*"', "", head).replace("<svg", f'<svg width="{width}" height="{width * h / w:.0f}"' + ("" if box else f' viewBox="0 0 {w} {h}"'), 1)
        return Image.open(BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=text.replace(head, new)))))


def fit(p):
    x0, y0, x1, y1 = p.bounds
    z = min(960 / (y1 - y0), 1200 / (x1 - x0))
    return round((x1 - x0) * z + 90), whole(outline(p, (z, 0, 0, -z, 45 - x0 * z, 360 + (y0 + y1) / 2 * z)))


def draw(file):
    whole_picture = not isinstance(file, BytesIO) and file.name.endswith("@canvas")  # signs of one script, on pictures of one height
    if whole_picture:
        file = file.with_name(file.name[:-7])
    if not isinstance(file, BytesIO) and file.name.endswith("@color"):  # see hatch.py
        file = file.with_name(file.name[:-6])
        im = picture(file, 900) if file.suffix == ".svg" else Image.open(file)
        return fit(trace(np.pad(hatched(im), 8), .6, .4))
    if isinstance(file, BytesIO):
        im = Image.open(file).convert("RGBA")
    elif "#" in file.name:
        name, _, glyph = file.name.partition("#")
        glyph, _, size = glyph.partition("@")
        glyphs, p = TTFont(file.parent / name).getGlyphSet(), Path()
        glyphs[glyph].draw(TransformPen(p.getPen(glyphSet=glyphs), (1, 0, 0, -1, 0, 0)))
        p.simplify(fix_winding=True, keep_starting_points=False)
        if size:  # signs of one script keep their sizes and their line: font.ttf#name@scale,baseline
            z, base = map(float, size.split(","))
            x0, _, x1, _ = p.bounds
            return round((x1 - x0) * z + 90), whole(outline(p, (z, 0, 0, -z, 45 - x0 * z, -base * z)))
        return fit(p)
    elif file.suffix == ".svg":
        im = picture(file, 960).convert("RGBA")
    else:
        im = Image.open(file)
        if getattr(im, "n_frames", 1) > 1:  # a drawing that builds up as it plays
            im.seek(im.n_frames - 1)
        im = im.convert("RGBA")
    im.thumbnail((960, 960), Image.LANCZOS)
    solid, gray = np.asarray(im)[..., 3] > 127, np.asarray(im.convert("L"))
    ink = solid & (gray < 128)
    if ink.sum() < solid.sum() * .03 and solid.mean() < .9:  # white on nothing
        ink = solid
    if ink.sum() < 30 and solid.any() and np.ptp(gray[solid]) > 20:  # pale on pale
        ink = solid & (gray < (int(gray[solid].min()) + int(gray[solid].max())) / 2)
    big = max(1, round(1100 / max(ink.shape)))
    ink = np.pad(ink, 8)
    if big > 1:
        ink = nd.zoom(nd.gaussian_filter(ink.astype(float), .6), big, order=3) > .5
    p = trace(ink, 1.05, .5)
    if whole_picture:
        z, (x0, _, x1, _) = 1000 / ink.shape[0], p.bounds
        return round((x1 - x0) * z + 120), whole(outline(p, (z, 0, 0, -z, 60 - x0 * z, 860)))
    return fit(p)


TRACED = HERE.parent / "sources/commons/traced"  # outlines from earlier runs, so that only new pictures take time
RULES = "".join((HERE / f).read_text("utf-8") for f in ("shared.py", "hatch.py"))


def safe(file):
    kept, source = None, File(re.split("[@#]", str(file))[0]) if isinstance(file, (str, File)) else None
    if source and source.is_file() and source.suffix != ".ttf":
        key = hashlib.sha1(source.read_bytes() + str(file)[len(str(source)):].encode() + source.suffix.encode() + RULES.encode()).hexdigest()
        kept = TRACED / key
        if kept.exists():
            return json.loads(kept.read_text())
    try:
        out = draw(file)
    except Exception as e:
        return f"{type(e).__name__} {e}"[:100]
    if kept:
        TRACED.mkdir(parents=True, exist_ok=True)
        kept.write_text(json.dumps(out))
    return out


if __name__ == "__main__":
    folder = File(sys.argv[1])
    out, credits = HERE / "shared.tsv", HERE / "shared-credits.tsv"
    have = {line.split("\t")[0] for line in out.read_text("utf-8").splitlines()}
    signs = [line.split("\t") for line in (folder / "list.tsv").read_text("utf-8").splitlines()]
    signs = [s for s in signs if s[1] not in have]
    with ProcessPoolExecutor() as pool:
        drawn = list(pool.map(safe, [folder / s[0] for s in signs]))
    for s, d in zip(signs, drawn):
        if isinstance(d, str):
            print("skipped", s[1], d)
    signs, drawn = [s for s, d in zip(signs, drawn) if not isinstance(d, str)], [d for d in drawn if not isinstance(d, str)]
    with out.open("a", encoding="utf-8") as f:
        f.writelines(f"{name}\t{meaning}\t{w}\t{d}\n" for (_, name, meaning, *_), (w, d) in zip(signs, drawn))
    with credits.open("a", encoding="utf-8") as f:
        f.writelines(f"{name}\t{artist}\t{license}\t{page}\n" for _, name, _, artist, license, page in signs)
    print(len(signs), "new shared signs")
