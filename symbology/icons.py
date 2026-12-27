"""Collect the signs on maps, in clinics, in circuit diagrams and on screens into icons.tsv. Needs picosvg, skia-pathops,
fonttools, resvg-py, potracer, numpy and pillow.

  icons.py <folder>      with copies of these:
maki/               https://github.com/mapbox/maki, by Mapbox. CC0
temaki/             https://github.com/rapideditor/temaki, by Bryan Housel and others. CC0
healthicons/        https://github.com/resolvetosavelives/healthicons, by Resolve to Save Lives and others. The drawings are CC0
electronic-symbols/ https://github.com/chris-pikul/electronic-symbols, by Chris Pikul. MIT
ms/                 MaterialSymbolsOutlined.ttf and its list of names, from https://github.com/google/material-design-icons, by Google. Apache 2.0
geopat/             https://github.com/davenquinn/geologic-patterns, the rock patterns of the US Geological Survey. Public domain and CC0
seachart/           CustomPresentationLibrary/symbols in https://github.com/Esri/nautical-chart-symbols, Apache 2.0
  circuits2/          src/symbols in https://github.com/basverdoes/ElectricalSymbolLibrary, CC0
New signs go at the end, so that no code changes."""
import re, sys
from io import BytesIO
from pathlib import Path as File
import numpy as np
import potrace
import resvg_py
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from pathops import FillType, Path
from picosvg.svg import SVG
from PIL import Image
from shared import draw
from drawings import HERE, both, cut, fill, outline
from munjado import whole

ROOT = File(sys.argv[1])
WHITE = ("white", "#fff", "#ffffff")


def drawing(file):
    """black and white shapes, painted in order"""
    text = file.read_text("utf-8").replace("currentColor", "black")
    ink = Path()
    for shape in SVG.fromstring(text).topicosvg().shapes():
        if shape.fill == "none" or not shape.d or shape.opacity == 0:
            continue
        p = Path()
        parse_path(shape.d, p.getPen())
        p.fillType = FillType.EVEN_ODD if shape.fill_rule == "evenodd" else FillType.WINDING
        p.simplify(fix_winding=True, keep_starting_points=False)
        ink = cut(ink, p) if shape.fill.lower() in WHITE else both(ink, p)
    return ink


def fit(p, box=None):
    """box: the drawing area, to keep a set's sizes in step. Otherwise as big as it goes"""
    x0, y0, x1, y1 = p.bounds
    z = 1000 / box if box else min(960 / (y1 - y0), 1300 / (x1 - x0))
    return round((x1 - x0) * z + 90), whole(outline(p, (z, 0, 0, -z, 45 - x0 * z, 360 + (y0 + y1) / 2 * z)))


def plain(name):
    return re.sub(r"\s+", " ", re.sub(r"[_-]+", " ", name)).strip()


def maps():
    for folder, who in (("maki", "Maki"), ("temaki", "Temaki")):
        for f in sorted((ROOT / folder / "icons").glob("*.svg")):
            yield f"Map icon: {plain(f.stem)}" + (" (Temaki)" if who == "Temaki" and (ROOT / "maki/icons" / f.name).exists() else ""), f"marks this on a map. From {who}", f, 15


def health():
    for f in sorted((ROOT / "healthicons/public/icons/svg/filled").rglob("*.svg")):
        if f.parent.name in ("shapes", "typography"):  # plain circles, squares, letters and digits
            continue
        yield f"Health icon: {plain(f.stem)}", f"in the Health Icons group {f.parent.name}", f, 46


def circuits():
    for f in sorted((ROOT / "electronic-symbols/SVG").glob("*.svg")):
        kind, *rest = f.stem.split("-")
        style = next((s for s in rest if s in ("IEC", "IEEE")), None)
        name = plain(" ".join(s for s in rest if s not in ("COM", "IEC", "IEEE")))
        yield f"Circuit: {plain(kind).lower()}{', ' + name if name else ''}{f' ({style})' if style else ''}", "in a circuit diagram" + (f", in the {style} style" if style else ""), f, None


def screens():
    font = instantiateVariableFont(TTFont(ROOT / "ms/o.ttf"), {"FILL": 0, "GRAD": 0, "opsz": 24, "wght": 400})
    shapes, best, seen = font.getGlyphSet(), font.getBestCmap(), {}
    for line in (ROOT / "ms/o.codepoints").read_text().split("\n"):
        if line.strip():
            name, code = line.split()
            if int(code, 16) in best:
                seen.setdefault(best[int(code, 16)], []).append(name)
    for glyph, names in sorted(seen.items(), key=lambda x: x[1][0]):
        pen, p = DecomposingRecordingPen(shapes), Path()
        shapes[glyph].draw(pen)
        pen.replay(p.getPen())
        p.simplify(fix_winding=True, keep_starting_points=False)
        others = f". Also called {', '.join(map(plain, names[1:]))}" if names[1:] else ""
        yield f"Interface icon: {plain(names[0])}", f"a button or label on a screen, from Material Symbols{others}", p.transform(1, 0, 0, -1, 0, 0), font["head"].unitsPerEm * .88


def rocks():
    """a framed piece of each pattern"""
    for line in (ROOT / "geopat/docs/names.txt").read_text("utf-8").splitlines():
        number, name = line.split(maxsplit=1)
        file = ROOT / f"geopat/assets/svg/{number}.svg"
        if not file.exists():
            continue
        # picosvg would leave out the dots, which are lines without length, so these are traced from a picture
        png = resvg_py.svg_to_bytes(svg_path=str(file), zoom=12, background="#FFFFFF")
        ink = np.asarray(Image.open(BytesIO(bytes(png))).convert("L")) < 128
        size = min(*ink.shape, 1300)
        top, left = (ink.shape[0] - size) // 2, (ink.shape[1] - size) // 2
        ink = np.pad(np.pad(ink[top:top + size, left:left + size], 16, constant_values=True), 8)
        d = "".join(f"M{c.start_point.x:.1f} {c.start_point.y:.1f} " + "".join(
            f"L{t.c.x:.1f} {t.c.y:.1f} L{t.end_point.x:.1f} {t.end_point.y:.1f} " if t.is_corner else
            f"C{t.c1.x:.1f} {t.c1.y:.1f} {t.c2.x:.1f} {t.c2.y:.1f} {t.end_point.x:.1f} {t.end_point.y:.1f} " for t in c.segments) + "Z "
            for c in potrace.Bitmap(~ink).trace(turdsize=8, alphamax=1, opttolerance=.5))
        yield f"Rock pattern: {name.strip()[:1].lower() + name.strip()[1:]}", f"on geological maps and rock columns of the US Geological Survey, pattern {number}", fill(d), None


def chart(file):
    """These are millimeters wide, too small for picosvg, and pale in places. So we trace them from a picture"""
    text = file.read_text("utf-8")
    x, y, w, h = map(float, re.split(r"[ ,]+", re.search(r'viewBox="([^"]+)"', text)[1].strip()))
    edge = max(w, h) * .1
    x, y, w, h = x - edge, y - edge, w + 2 * edge, h + 2 * edge
    size = f'viewBox="{x} {y} {w} {h}" width="{1000 * w / max(w, h):.0f}" height="{1000 * h / max(w, h):.0f}"'
    head = re.search(r"<svg[^>]*>", text)[0]
    text = text.replace(head, re.sub(r'\s(width|height|viewBox)="[^"]*"', "", head).replace("<svg", f"<svg {size}", 1))
    gray = Image.open(BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=text, background="#FFFFFF")))).convert("L")
    limit = 150 if (np.asarray(gray) < 150).any() else 235
    shapes = BytesIO()
    gray.point(lambda v: 0 if v < limit else 255).save(shapes, "PNG")
    return draw(shapes)


def charts():
    for file in sorted((ROOT / "seachart").glob("*/*.svg"), key=lambda f: (re.sub(r"\d+", lambda m: m[0].zfill(3), f.stem), f.parent.name)):
        if re.search(r"_(green|red|white|magenta)$", file.stem):
            continue  # differs only in color
        m = re.match(r"([A-Z])(\d+)([a-d]?)(?:_(\d+)([a-d]?))?_(.+)", file.stem)
        number = f"{m[1]} {m[2]}{m[3]}" + (f".{m[4]}{m[5]}" if m[4] else "") if m else ""
        name = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", m[6] if m else file.stem).replace("_", " ")
        for short, full in ((r"\bVert clr\b", "vertical clearance"), (r"\brk\b", "rock"), (r"\bRa transponder\b", "radar transponder"), (r"\bbn\b", "beacon"), (r"\bw Light\b", "with light")):
            name = re.sub(short, full, name)
        name = name if name.isupper() else name.lower()
        yield f"Sea chart: {name}" + (f" ({number})" if number else ""), "on sea charts" + (f", number {number} in the international list INT 1" if number else ""), chart(file), None


def circuits2():
    for file in sorted((ROOT / "circuits2").rglob("*.svg")):
        style = {"analog-ansi": "ANSI", "analog-iec": "IEC"}.get(file.parent.name, "")
        yield f"Circuit: {plain(file.stem)}" + (f" ({style})" if style else ""), "in a circuit diagram" + (f", in the {style} style" if style else ""), file, None


if __name__ == "__main__":
    rows, names = [], set()
    for make in (maps, health, circuits, screens, rocks, charts, circuits2):
        n = len(rows)
        for name, meaning, art, box in make():
            try:
                p = art if isinstance(art, (Path, tuple)) else drawing(art)
                if box and not isinstance(art, Path):  # most are drawn on 15 or 48 units, but some on 50
                    view = float(re.search(r'viewBox="[-\d.]+[ ,]+[-\d.]+[ ,]+[\d.]+[ ,]+([\d.]+)', art.read_text("utf-8"))[1])
                    box = view * (46 / 48 if view == 48 else 1)
                w, d = p if isinstance(p, tuple) else fit(p, box)
            except Exception as e:
                print("skipped", name, type(e).__name__, str(e)[:80])
                continue
            while name in names:
                k = re.search(r", form (\d+)$", name)
                name = f"{name[:k.start()]}, form {int(k[1]) + 1}" if k else name + ", form 2"
            names.add(name)
            rows.append(f"{name}\t{meaning}\t{w}\t{d}\n")
        print(make.__name__, len(rows) - n)
    (HERE / "icons.tsv").write_text("symbol\tmeaning\twidth\toutline\n" + "".join(rows), "utf-8")
