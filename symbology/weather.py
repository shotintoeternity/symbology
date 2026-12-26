"""Turn the World Meteorological Organization's weather symbols into outlines for the font: symbology/weather.tsv.

  weather.py <folder>      a copy of github.com/OGCMetOceanDWG/WorldWeatherSymbols at commit 1b907f04

The drawings are strokes, arrowheads and digits, and a font needs filled shapes. This needs picosvg and
fonttools (pip install picosvg fonttools).
build.py only reads the result, so nobody has to run this again unless the drawings change. A symbol's place in the list
sets its code in the font: add new ones at the end.
"""
import math, pathlib, re, sys
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from lxml import etree
from pathops import FillType, Path, PathOp, op
from picosvg.svg import SVG
from picosvg.svg_types import SVGPath

HERE = pathlib.Path(__file__).resolve().parent
NS, LINK = "http://www.w3.org/2000/svg", "{http://www.w3.org/1999/xlink}href"
# Our own digits, as pen lines: y goes up and an em is 1000. The symbols are CC BY, so digits from an open font cannot go in them.
SIX = "M440 560 C415 640 355 675 290 675 C150 675 90 530 90 330 C90 130 160 30 285 30 C395 30 470 110 470 215 C470 325 395 400 290 400 C180 400 90 320 90 230"
DIGITS = {"0": "M88 352 A190 322 0 1 1 468 352 A190 322 0 1 1 88 352 Z", "1": "M130 560 L300 690 L300 0",
          "2": "M90 520 C100 640 180 675 270 675 C390 675 460 600 460 500 C460 360 300 240 90 42 L480 42",
          "3": "M95 545 C120 640 190 675 275 675 C380 675 445 610 445 520 C445 420 370 370 240 370 C390 370 470 310 470 200 C470 90 385 30 270 30 C165 30 100 80 80 175",
          "4": "M370 0 L370 690 L60 215 L510 215",
          "5": "M450 645 L150 645 L115 350 C170 400 220 415 280 415 C395 415 470 335 470 225 C470 110 390 30 270 30 C170 30 105 80 85 165",
          "6": SIX, "7": "M80 645 L475 645 C330 460 240 250 220 0",
          "8": "M130 515 A148 160 0 1 1 426 515 A148 160 0 1 1 130 515 Z M88 193 A190 162 0 1 1 468 193 A190 162 0 1 1 88 193 Z",
          "9": SIX}  # turned around


def local(e):
    return etree.QName(e).localname


def style(e):
    s = dict(p.split(":", 1) for p in e.get("style", "").split(";") if ":" in p)
    return {k.strip(): v.strip() for k, v in s.items()}


def copy(e):
    keep = {k: v for k, v in e.attrib.items() if not k.startswith("{") or k == LINK}
    if "style" in keep:
        keep["style"] = re.sub(r"(stroke-width:\s*[\d.]+)(px|pt)", r"\1", keep["style"])  # browsers' pt is close to 1.33
        if "pt" in e.get("style") and (m := re.search(r"stroke-width:\s*([\d.]+)pt", e.get("style"))):
            keep["style"] = re.sub(r"stroke-width:\s*[\d.]+", f"stroke-width:{float(m[1]) * 4 / 3:.4f}", keep["style"])
    new = etree.Element(e.tag, keep, nsmap={None: NS, "xlink": LINK[1:].split("}")[0]})
    new.text = e.text
    new.extend(copy(c) for c in e if isinstance(c.tag, str) and c.tag.startswith(f"{{{NS}}}") and local(c) not in ("title", "desc", "metadata"))
    return new


def arrowheads(root):
    """Draw the markers as ordinary shapes at the ends of their lines."""
    marks = {m.get("id"): m for m in root.iter(f"{{{NS}}}marker")}
    for e in list(root.iter(f"{{{NS}}}path")):
        s = style(e)
        for end in ("start", "end"):
            ref = re.match(r"url\(#(.*)\)", s.get(f"marker-{end}", ""))
            if not ref or ref[1] not in marks:
                continue
            m, points = marks[ref[1]], []
            path = SVGPath(d=e.get("d")).explicit_lines().absolute().expand_shorthand().arcs_to_cubics()
            for _, args in path:
                points += list(zip(args[::2], args[1::2]))
            if end == "start":
                at, b = points[0], next(p for p in points if p != points[0])
                turn = math.atan2(b[1] - at[1], b[0] - at[0])
            else:
                at, b = points[-1], next(p for p in reversed(points) if p != points[-1])
                turn = math.atan2(at[1] - b[1], at[0] - b[0])
            width = float(s.get("stroke-width", 1)) if m.get("markerUnits") != "userSpaceOnUse" else 1
            g = etree.Element(f"{{{NS}}}g", {"transform": f"{e.get('transform', '')} translate({at[0]},{at[1]}) rotate({math.degrees(turn)}) "
                                             f"scale({width}) translate({-float(m.get('refX', 0))},{-float(m.get('refY', 0))})".strip(),
                                             "style": "fill:#000000;stroke:none;stroke-width:1"})
            g.extend(copy(c) for c in m)
            e.addnext(g)
    for m in marks.values():
        m.getparent().remove(m)


def digits(root):
    for t in list(root.iter(f"{{{NS}}}text")):
        z = float(style(t)["font-size"].replace("px", "")) / 1000
        spans = [c for c in t if local(c) == "tspan"]
        x, y = (float((spans or [t])[0].get(k) or t.get(k)) for k in "xy")
        for ch in "".join(t.itertext()).strip():
            by = f"matrix({-z} 0 0 {z} {x + 556 * z} {y - 705 * z})" if ch == "9" else f"matrix({z} 0 0 {-z} {x} {y})"
            t.addprevious(etree.Element(f"{{{NS}}}path", {"d": DIGITS[ch], "transform": f"{t.get('transform', '')} {by}".strip(),
                                                          "style": "fill:none;stroke:#000000;stroke-width:86"}))
            x += 556 * z
        t.getparent().remove(t)


def figure_eight(d):
    """Split a line that comes back to its start and goes on. The outliner would lose the second loop."""
    steps = list(SVGPath(d=d).explicit_lines().absolute().expand_shorthand().arcs_to_cubics())
    if sum(c == "M" for c, _ in steps) != 1 or steps[-1][0] != "Z":
        return []
    start, loops, now = steps[0][1], [], []
    for cmd, args in steps[1:-1]:
        now.append(f"{cmd}{' '.join(map(str, args))}")
        if len(now) > 1 and math.dist(args[-2:], start) < .01:
            loops.append(f"M{start[0]} {start[1]} {' '.join(now)} Z")
            now = []
    return loops if len(loops) > 1 and not now else []


def convert(file):
    old = etree.parse(file, etree.XMLParser(remove_comments=True, remove_pis=True)).getroot()
    title = " ".join(old.findtext(f"{{{NS}}}title").split())
    root = copy(old)
    ids = {e.get("id") for e in root.iter()}
    for u in list(root.iter(f"{{{NS}}}use")):
        if u.get(LINK)[1:] not in ids:  # a few files point at a shape they do not hold. Browsers draw nothing there
            u.getparent().remove(u)
    arrowheads(root)
    digits(root)
    for e in list(root.iter(f"{{{NS}}}path")):
        loops = figure_eight(e.get("d")) if style(e).get("fill") == "none" else []
        for d in loops:
            e.addprevious(etree.Element(e.tag, {**e.attrib, "d": d, "id": ""}))
        if loops:
            e.getparent().remove(e)
    box = [float(v) for v in root.get("viewBox", f"0 0 {root.get('width')} {root.get('height')}").split()]
    high = float(root.get("height", "55").replace("px", ""))
    z = 1000 / 55 * high / box[3]  # 55 pixels are one em, so that symbols keep their size beside each other
    top = 380 + high * 1000 / 55 / 2  # centered on the same line as the rest of the font
    done = Path()
    for shape in SVG(root).topicosvg().shapes():  # join them one by one, or lines that cross would cancel out
        one = Path(fillType=FillType.EVEN_ODD)  # picosvg's shapes never overlap themselves, but holes may turn the wrong way
        replay(shape.as_path(), TransformPen(one.getPen(), (z, 0, 0, -z, -box[0] * z, top + box[1] * z)))
        done = op(done, one, PathOp.UNION, fix_winding=False)
        done.fillType = FillType.EVEN_ODD
    out = SVGPathPen(None, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    turn_holes(done, out)
    return title, round(box[2] * z), out.getCommands()


def turn_holes(path, pen):
    """Draw the outlines so that a shape and the hole in it run in opposite directions, which is how fonts tell them apart."""
    parts = []
    for contour in path.contours:
        rec, flat = RecordingPen(), []
        contour.draw(rec)
        for _, pts in contour:  # points along the outline
            for t in (.25, .5, .75) if len(pts) > 1 else ():
                level = [flat[-1], *pts]
                while len(level) > 1:
                    level = [((1 - t) * p[0] + t * q[0], (1 - t) * p[1] + t * q[1]) for p, q in zip(level, level[1:])]
                flat.append(level[0])
            flat += pts[-1:]
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(flat, flat[1:] + flat[:1]))
        parts.append((rec, flat, area))

    def inside(pt, poly):
        hit = False
        for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
            if (y1 > pt[1]) != (y2 > pt[1]) and pt[0] < (x2 - x1) * (pt[1] - y1) / (y2 - y1) + x1:
                hit = not hit
        return hit

    for i, (rec, flat, area) in enumerate(parts):
        if abs(area) < 2:
            continue  # specks left over from joining
        around = sum(abs(other[2]) > abs(area) and sum(inside(q, other[1]) for q in flat) * 2 > len(flat) for j, other in enumerate(parts) if j != i)
        clockwise = around % 2 == 0
        rec.replay(pen if (area < 0) == clockwise else ReverseContourPen(pen))


def replay(path, pen):
    is_open = False
    for cmd, a in path.explicit_lines().absolute().expand_shorthand().arcs_to_cubics():
        p = list(zip(a[::2], a[1::2]))
        if cmd == "M":
            if is_open:
                pen.closePath()
            pen.moveTo(p[0])
            is_open = True
        elif cmd == "L":
            pen.lineTo(p[0])
        elif cmd == "C":
            pen.curveTo(*p)
        elif cmd == "Q":
            pen.qCurveTo(*p)
        elif cmd == "Z":
            pen.closePath()
            is_open = False
    if is_open:
        pen.closePath()


if __name__ == "__main__":
    lines = ["symbol\tmeaning\twidth\toutline"]
    for file in sorted((pathlib.Path(sys.argv[1]) / "symbols").glob("*/*.svg")):
        title, width, d = convert(file)
        name = file.stem.removeprefix("WeatherSymbol_")
        if d:
            lines.append(f"{name}\t{title}\t{width}\t{d}")
        else:
            print("blank, left out:", name)
    (HERE / "weather.tsv").write_text("\n".join(lines) + "\n", "utf-8")
    print(len(lines) - 1, "symbols")
