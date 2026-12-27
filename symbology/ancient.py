"""Turn two open lists of the oldest writing into proto-cuneiform.tsv and proto-elamite.tsv. Needs skia-pathops.

  ancient.py <PCSL.ttf> <pcsl.asl> <folder of Proto-Elamite EPS files>
Proto-Cuneiform: https://github.com/oracc/pcsl by Steve Tinney, with Anshuman Pandey and Robin Leroy, after Robert Englund's drawings. CC0.
  The files are fepc/PCSL.ttf and 00lib/pcsl.asl. Unicode has accepted 1,392 of the signs for version 19. Those have that code too.
Proto-Elamite: https://github.com/cdli-gh/proto-elamite_data by Jacob L. Dahl, CC BY 4.0. The drawings are Illustrator files. We read their lines, and
  paint black and white in the same order as they do. Their y axis points down."""
import re, sys
from pathlib import Path as File
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from pathops import FillType, LineCap, LineJoin, Path
from drawings import HERE, both, cut, flat, outline
from munjado import whole

ENDS, TURNS = (LineCap.BUTT_CAP, LineCap.ROUND_CAP, LineCap.SQUARE_CAP), (LineJoin.MITER_JOIN, LineJoin.ROUND_JOIN, LineJoin.BEVEL_JOIN)


def cuneiform(font, listing):
    font = TTFont(font)
    shapes, best, seen, rows = font.getGlyphSet(), font.getBestCmap(), {}, []
    text = File(listing).read_text("utf-8")
    for sign in re.findall(r"^@sign .*?^@end sign", text, re.S | re.M):
        name = re.search(r"^@uname (?:PROTO-CUNEIFORM (?:NUMERIC )?SIGN )?(.*)", sign, re.M)
        for g in re.finditer(r"^@glyf (\S+) .*? ([0-9A-F]{5}) o\d+", sign, re.M):
            code = int(g[2], 16)
            if code in best:
                seen.setdefault(code, (g[1], name[1].strip().lower() if name else ""))
    drawn = {}
    for code, (sign, name) in sorted(seen.items()):
        if 0x12550 <= code <= 0x12686:  # already in Unicode 18, and so in the main font
            continue
        rec = DecomposingRecordingPen(shapes)
        shapes[best[code]].draw(rec)
        if not rec.value or drawn.setdefault(repr(rec.value), code) != code:
            continue
        path = Path()
        rec.replay(TransformPen(path.getPen(), (1, 0, 0, 1, 0, 0)))
        planned = f"{code:X}" if 0x12690 <= code <= 0x12BFF else ""
        rows.append((not planned, code, f"Proto-Cuneiform: {sign.replace('~', ' ~')}\t{name or 'a form of the sign, or a sign without a Unicode name'}"
                     f"{', accepted for Unicode 19' if planned else ''}\t{font['hmtx'][best[code]][0]}\t{whole(outline(path))}\t{planned}"))
    return [r for *_, r in sorted(rows)]


def elamite(file):
    """Read one drawing. mo, li, cv and cp draw lines, f fills them, s strokes them. A color with no black in it is the clay, and covers what is below."""
    text = file.read_bytes().replace(b"\r\n", b"\n").replace(b"\r", b"\n").decode("latin1")
    body = re.search(r"%%EndPageSetup\n(.*?)%%PageTrailer", text, re.S)[1]
    ink, path, pen = Path(fillType=FillType.EVEN_ODD), Path(), None
    wide, cap, join, limit, dark, open_ = 30, 0, 0, 4, True, False
    for row in body.split("\n"):
        *v, op = row.split() or [""]
        if op in ("mo", "li", "cv", "lw", "lc", "lj", "ml", "cmyk"):
            if not all(re.fullmatch(r"-?[\d.]+", x) for x in v):  # inside the definition of a pattern
                continue
            v = [float(x) for x in v]
        if op in ("mo", "li", "cv", "lw"):
            v = [x * 30 for x in v]  # Skia joins large shapes better
        if op == "mo":
            if pen is None:
                path = Path()
                pen = path.getPen(glyphSet=None)
            elif open_:
                pen.endPath()
            pen.moveTo(v)
            open_ = True
        elif op == "li":
            pen.lineTo(v)
        elif op == "cv":
            pen.curveTo(v[:2], v[2:4], v[4:])
        elif op == "cp":
            pen.closePath()
            open_ = False
        elif op == "lw":
            wide = v[0]
        elif op == "lc":
            cap = int(v[0])
        elif op == "lj":
            join = int(v[0])
        elif op == "ml":
            limit = v[0]
        elif op == "cmyk":
            dark = max(v) > .5
        elif op in ("f", "s", "ef") and pen is not None:
            if open_:
                pen.endPath()
            if op == "s":
                path.stroke(max(wide, 24), ENDS[cap], TURNS[join], limit)  # a hairline would vanish at reading size
            path.convertConicsToQuads()
            ink = (both if dark else cut)(ink, flat(path))
            pen, open_ = None, False
        elif op in ("clp", "clip", "np", "newpath"):
            if open_:
                pen.endPath()
            pen, open_ = None, False
    return ink


def tablet(folder):
    rows, order = [], lambda f: [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", f.stem)]
    for file in sorted((f for f in File(folder).iterdir() if f.suffix.lower() == ".eps"), key=lambda f: [str(x).zfill(6) for x in order(f)]):
        p = elamite(file)
        if not list(p.segments):
            print("empty:", file.name)
            continue
        if file.stem == "M433":  # a line from the page it was drawn on
            page, p = p, Path(fillType=FillType.EVEN_ODD)
            for c in page.contours:
                if c.bounds[3] - c.bounds[1] < 9000:
                    c.draw(p.getPen())
        x0, y0, x1, y1 = p.bounds
        z = min(.36, 900 / (y1 - y0), 1600 / (x1 - x0))  # small signs stay small
        rows.append(f"Proto-Elamite: {file.stem}\tnot deciphered{', a form of ' + re.match(r'[MN][0-9]+', file.stem)[0] if re.match(r'[MN][0-9]+[-@+]', file.stem) and '+' not in file.stem else ''}"
                    f"\t{round((x1 - x0) * z + 90)}\t{whole(outline(p, (z, 0, 0, -z, 45 - x0 * z, 370 + (y0 + y1) / 2 * z)))}\t")
    return rows


if __name__ == "__main__":
    for name, make in (("proto-cuneiform", lambda: cuneiform(*sys.argv[1:3])), ("proto-elamite", lambda: tablet(sys.argv[3]))):
        rows = make()
        (HERE / f"{name}.tsv").write_text("symbol\tmeaning\twidth\toutline\tstandard code\n" + "\n".join(rows) + "\n", "utf-8")
        print(name, len(rows))
