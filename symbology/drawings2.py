"""Draw the other 66 characters that no open font has: writes glyphs/<code>.svg. Run it like drawings.py, with uharfbuzz installed too.

The shapes follow the Unicode code charts, looked at and drawn again. No outlines were copied from the charts.
Where a character is made of letters we already have, those letters come from the finished font's own parts in dist/symbology:
the three Arabic phrases, the letters inside the Arabic crowns, and one kana.
The emoji are our own pictures. Nobody who reads these scripts has reviewed them.
"""
import math
import uharfbuzz as hb
from fontTools.svgLib.path import parse_path
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from pathops import Path, PathOp, op
from drawings import FLAT, HERE, at, both, circ, cut, disc, fill, flat, line, move, outline, stroke

FONTS = HERE.parent / "dist/symbology"
SANS, KANA = "Symbology-Regular.ttf", "SymbologyPlus2-Regular.ttf"
OUT = {}  # code: (shape, left edge or None to fit it, width)


def put(code, p, width=None, left=None, side=55):
    x0, _, x1, _ = p.bounds
    OUT[code] = (p, x0 - side if left is None else left, round(x1 - x0 + 2 * side) if width is None else width)


_open = {}


def text(s, file=SANS, features=None):
    """Our own letters, joined by their rules. The result starts at 0 on the baseline."""
    if file not in _open:
        _open[file] = (TTFont(FONTS / file), hb.Font(hb.Face(hb.Blob.from_file_path(str(FONTS / file)))))
    tt, font = _open[file]
    buf = hb.Buffer()
    buf.add_str(s)
    buf.guess_segment_properties()
    hb.shape(font, buf, features or {})
    names, shapes, z, x, p = tt.getGlyphOrder(), tt.getGlyphSet(), 1000 / tt["head"].unitsPerEm, 0, []
    for i, q in zip(buf.glyph_infos, buf.glyph_positions):
        assert i.codepoint, f"no glyph for a letter of {s}"
        one, rec = Path(), DecomposingRecordingPen(shapes)
        shapes[names[i.codepoint]].draw(rec)
        rec.replay(TransformPen(one.getPen(), (z, 0, 0, z, (x + q.x_offset) * z, q.y_offset * z)))
        p.append(flat(one))
        x += q.x_advance
    return both(*p)


def within(p, area):
    return op(p, area, PathOp.INTERSECTION, fix_winding=False)


def spline(points, closed=True, k=6):
    """A smooth line through the points."""
    n = len(points)
    get = (lambda i: points[i % n]) if closed else (lambda i: points[max(0, min(n - 1, i))])
    d = f"M{points[0][0]} {points[0][1]} "
    for i in range(n if closed else n - 1):
        a, b, c, e = get(i - 1), get(i), get(i + 1), get(i + 2)
        d += f"C{b[0] + (c[0] - a[0]) / k:.1f} {b[1] + (c[1] - a[1]) / k:.1f} {c[0] - (e[0] - b[0]) / k:.1f} {c[1] - (e[1] - b[1]) / k:.1f} {c[0]} {c[1]} "
    return d + ("Z" if closed else "")


def mirror(p, x=635):
    return move(p, 0, 0, 0, (x, 0), 1, True)


# Suriyani Malayalam, in the Syriac script, and single letters of other scripts: the line down the middle of the pen.
JOINT = 76  # the line that joins Syriac letters runs from 0 to this height
BASE = "M24 165 C30 70 70 48 140 48 L440 48 "
PEN = {
    0x860: (JOINT, BASE + "C440 110 415 180 365 222 M262 225 L320 230 C420 240 465 330 465 420 C465 530 400 570 285 570 C200 560 80 510 80 440 C90 380 130 365 180 368 C250 375 275 450 245 540"),
    0x862: (JOINT, BASE + "L440 240 " + circ(335, 264, 76) + "M440 230 C520 290 570 400 650 395 C740 390 730 255 650 255 C560 260 480 420 380 510 C320 565 270 590 205 585 C130 570 110 520 118 490 "
            "C130 430 170 415 205 420 C260 425 300 470 325 520"),
    0x863: (JOINT, "M20 220 L200 10 C280 -80 340 -125 380 -110 C425 -90 420 -30 415 20"),
    0x864: (JOINT, BASE + "L440 240 " + circ(335, 264, 76) + "M435 250 C500 300 535 360 535 430 C535 540 430 602 317 602 C220 595 110 530 110 470 C115 415 150 400 200 400 C270 405 305 470 290 560"),
    0x865: (JOINT, BASE + "C440 110 415 180 365 222 M262 225 L320 230 C420 240 465 330 465 420 C465 530 400 570 285 570 C170 570 70 500 70 390 C75 340 95 310 135 285"),
    0x867: (JOINT, "M215 180 C300 120 290 20 230 -60 C180 -125 100 -145 20 -140"),
    0x868: (JOINT, "M50 240 C190 280 345 400 345 480 C340 570 240 570 190 510 C110 420 34 330 34 200 C34 90 60 48 130 48 L270 48 L312 135 C340 70 370 48 420 48 L590 48 C690 48 670 235 565 235 C490 235 460 130 455 48"),
    0x869: (JOINT, "M30 385 C110 340 100 230 45 60 M8 48 L470 48 C565 48 550 235 430 235 C350 235 320 120 320 48 C310 0 350 -70 320 -105 C290 -140 240 -145 190 -140"),
    0x86A: (JOINT, "M95 405 C20 340 20 260 75 48 M65 48 L400 48 C480 48 480 130 420 200 L300 345 C240 440 290 490 355 490 C440 480 480 420 420 340 L320 220 C280 170 250 120 235 48"),
    0x11DF1: (74, "M-10 585 L606 585 M513 585 L513 0 M513 475 L85 362 L155 205 C300 200 430 115 513 20 M110 330 C280 370 400 320 513 250"),
    0x113D3: (78, "M30 500 C200 575 330 500 290 410 C250 320 70 290 60 220 C60 160 220 60 300 -20"),
}
# How each letter joins: where the line meets it on the right, and on the left if it joins there too.
JOINS = {0x860: (400, 160), 0x862: (400, 160), 0x863: (440, 180), 0x864: (400, 160), 0x865: (400, 160), 0x867: (250, None), 0x868: (590, 130), 0x869: (470, None), 0x86A: (400, None)}
FORMS = {}  # (code, form): (shape, left edge, width)


def syriac(code, d, form="isol"):
    if form in ("init", "medi"):
        d = d.replace(BASE, "M100 48 L440 48 ")  # the end that curls up becomes the joining line
    p = move(stroke(d, JOINT, FLAT), 0, -10)
    if code == 0x863:
        p = both(p, fill("M355 0 L480 0 L480 90 L355 90 Z"))
    x0, _, x1, _ = p.bounds
    right, left = JOINS[code]
    bar = lambda a, b: fill(f"M{a} 0 L{b} 0 L{b} {JOINT} L{a} {JOINT} Z")
    start, end = x0 - 55, x1 + 55
    if form in ("fina", "medi"):
        end = x1 + 25
        p = both(p, bar(right, end + 2))
    if form in ("init", "medi"):
        start = x0 - 25
        p = both(p, bar(start - 39, left))
    return p, start, round(end - start)


for code, (w, d) in PEN.items():
    if code in JOINS:
        OUT[code] = syriac(code, d)
        for form in ("fina",) if JOINS[code][1] is None else ("init", "medi", "fina"):
            FORMS[code, form] = syriac(code, d, form)
        continue
    p = stroke(d, w, FLAT)
    if code == 0x11DF1:
        put(code, p, 596, 0)
    else:
        put(code, p)

# Marks have no width. They hang over the letter before them, at half the width of an average letter.
put(0x11DF0, move(cut(fill(circ(0, 0, 92, 72)), fill(circ(0, 0, 40, 26))), -300, 745, -35), 0, 0)
put(0x113D2, stroke("M-455 -350 C-455 -235 -285 -235 -285 -350", 62, FLAT), 0, 0)


def fit(p, x0, y0, x1, y1):
    a, b, c, d = p.bounds
    m = Path()
    zx, zy = (x1 - x0) / (c - a), (y1 - y0) / (d - b)
    p.draw(TransformPen(m.getPen(), (zx, 0, 0, zy, x0 - a * zx, y0 - b * zy)))
    m.fillType = p.fillType
    return m


def brush(d, kind, w=52, soft=False):
    """One stroke of a brush. h: across, v: down, p: falling left to a point, n: falling right and swelling, d: a dot, u: across, with a turn."""
    rec = DecomposingRecordingPen(None)
    parse_path(d, rec)
    pts, last = [], None
    for cmd, a in rec.value:
        if cmd == "moveTo":
            pts, last = [a[0]], a[0]
        elif cmd in ("lineTo", "curveTo"):
            c = [last, *a] if cmd == "curveTo" else [last, last, a[0], a[0]]
            for k in range(1, 25):
                t = k / 24
                pts.append(tuple((1 - t) ** 3 * c[0][n] + 3 * t * (1 - t) ** 2 * c[1][n] + 3 * t * t * (1 - t) * c[2][n] + t ** 3 * c[3][n] for n in (0, 1)))
            last = a[-1]
    run = [0]
    for a, b in zip(pts, pts[1:]):
        run.append(run[-1] + math.dist(a, b))
    marks = {"h": [(0, 1.15), (.1, .8), (.8, .82), (.93, 1.2), (1, .75)], "v": [(0, 1.35), (.08, 1.15), (.2, .95), (.85, 1), (1, 1.15)], "p": [(0, 1.4), (.12, 1.15), (.6, .85), (1, .16)],
             "n": [(0, .3), (.3, .7), (.88, 1.65), (1, .5)], "d": [(0, .2), (.75, 1.6), (1, 1)], "u": [(0, 1.2), (.1, .85), (.9, .9), (1, .25)]}[kind]
    left, right = [], []
    for k, (x, y) in enumerate(pts):
        a, b = pts[max(0, k - 1)], pts[min(len(pts) - 1, k + 1)]
        size, t = math.dist(a, b) or 1, run[k] / run[-1]
        (t0, w0), (t1, w1) = next((p, q) for p, q in zip(marks, marks[1:]) if t <= q[0] + 1e-9)
        half = w * (w0 + (w1 - w0) * (t - t0) / (t1 - t0)) / 2
        nx, ny = -(b[1] - a[1]) / size, (b[0] - a[0]) / size
        left.append((x + nx * half, y + ny * half))
        right.append((x - nx * half, y - ny * half))
    p = both(*(fill(line([left[k], left[k + 1], right[k + 1], right[k]], True)) for k in range(len(pts) - 1)), *(disc(*q, w * .42) for q in pts[1:-1] if kind == "u"))
    (x, y), (u, v) = pts[0], pts[-1]
    if soft:  # kana: rounded ends
        p = both(p, disc(x, y, w * marks[0][1] * .5), disc(u, v, w * marks[-1][1] * .5))
        if kind == "h":
            p = both(p, fill(spline([(x - 12, y + 44), (x + 26, y + 20), (x + 70, y + 12), (x + 30, y - 24), (x - 14, y - 6)])))
    elif kind == "h":  # Khitan: the pointed ends of a cut brush letter
        p = both(p, fill(line([(u - 105, v + 8), (u - 38, v + 50), (u + 22, v + 4), (u - 20, v - 22)], True)), fill(line([(x - 14, y + 34), (x + 34, y + 18), (x + 30, y - 24), (x + 4, y - 24)], True)))
    elif kind in "vp":
        p = both(p, fill(line([(x - 40, y + 18), (x + 2, y + 40), (x + 40, y + 8), (x + 26, y - 40), (x - 24, y - 34)], True)))
    return p


BRUSH = {
    0x18CD6: (("h", "M90 500 L430 555"), ("v", "M270 750 L262 -150"), ("p", "M440 310 L80 170"), ("u", "M640 750 L640 60 C640 -70 710 -85 900 -72 L930 100")),
    0x18CD7: (("h", "M80 440 L890 520"), ("v", "M430 750 L425 -150"), ("p", "M412 440 C350 240 220 90 60 -30"), ("u", "M872 500 L850 0 C845 -60 820 -60 730 10")),
    0x18CD8: (("v", "M250 725 L310 500"), ("h", "M250 715 L770 745"), ("v", "M745 730 L690 510"), ("h", "M60 475 L940 510"), ("u", "M505 490 L505 -60 C500 -130 480 -120 385 -40"),
              ("p", "M315 370 C260 220 170 110 70 20"), ("d", "M650 350 L880 50")),
    0x18CD9: (("h", "M280 700 L740 745"), ("h", "M80 500 L925 560"), ("p", "M485 525 C430 410 370 330 265 240"), ("n", "M270 255 C430 110 620 -20 850 -125"), ("p", "M690 420 C620 180 450 0 160 -130"),
              ("p", "M200 330 L85 110"), ("d", "M770 330 L930 130")),
    0x18CDA: (("h", "M60 400 L920 550"), ("v", "M412 750 L335 -110"), ("p", "M330 -100 L610 90"), ("d", "M650 280 L880 -70")),
    0x1B123: (("h", "M320 690 C480 735 620 735 760 695"), ("p", "M765 700 C640 635 530 575 470 500 C435 455 440 410 485 375"), ("u", "M850 490 C620 390 260 300 250 120 C245 -50 560 -50 850 -5")),
    0x1B124: (("v", "M170 770 L170 -45"), ("d", "M185 490 L345 370"), ("h", "M410 500 L890 590"), ("h", "M390 230 L930 330"), ("v", "M590 790 L745 -55")),
    0x1B127: (("h", "M270 695 L745 728"), ("p", "M750 730 C690 640 610 575 510 520"), ("u", "M510 535 C535 300 535 100 515 10 C505 -40 480 -30 370 50"), ("h", "M80 360 L930 410")),
    0x1B128: (("h", "M170 570 L860 612"), ("h", "M80 310 L930 352"), ("p", "M350 775 L350 380 C350 190 250 50 100 -45"), ("v", "M655 785 L650 -55")),
}
for code, strokes in BRUSH.items():
    kana = code > 0x1B000
    put(code, both(*(brush(d, k, 70 if kana else 68, kana) for k, d in strokes)), 1000, 0)
put(0x18CFF, stroke("M120 -110 L880 -110 L880 700 L120 700 Z", 62, FLAT), 1000, 0)
put(0x1B168, fit(text("\U0001B121", KANA), 190, -65, 810, 520), 1000, 0)

# Arabic crown letters: a small letter whose line runs up into a loop and back underneath it.
BOWL, FIN = "\u06BA", "\u200D"
CROWNS = [(BOWL, 0, 1), (BOWL, 0, 3), (BOWL, 2, 0), (BOWL, 3, 0), ("\u062D" + FIN, 0, 1), ("\u062D" + FIN, 0, 0), ("\u062E" + FIN, 0, 0), ("\u0633" + FIN, 0, 0), ("\u0634" + FIN, 0, 0),
          ("\u0635" + FIN, 0, 0), ("\u0636" + FIN, 0, 0), ("\u0637", 0, 0), ("\u0638", 0, 0), ("\u0639" + FIN, 0, 0), ("\u063A" + FIN, 0, 0), ("\u066F", 1, 0), ("\u066F", 2, 0), ("\u06A9" + FIN, 0, 0),
          ("\u0645" + FIN, 0, 0), (BOWL, 1, 0), ("\u0647" + FIN, 0, 0), (BOWL, 0, 2)]
SPOTS = {1: [(0, 0)], 2: [(-52, 0), (52, 0)], 3: [(-52, 0), (52, 0), (0, 82)]}


def crown(letter, above, below):
    own = letter in (BOWL, "\u066F")  # a bowl is drawn in one stroke with the crown
    if own:
        p, x0, x1, top, side = Path(), -130, 130, 270 if letter == BOWL else 325, 235
    else:
        p = text(letter)
        x0, y0, x1, y1 = p.bounds
        z = min(.62, (430 if letter[0] == "\u06A9" else 330) / (x1 - x0), 330 / (y1 - y0))  # kaf is the wide one
        p = move(p, z=z)
        x0, y0, x1, y1 = p.bounds
        p = move(p, -(x0 + x1) / 2, 85 - y0)
        x0, _, x1, top = p.bounds
        side = max(x1, 130) + 120
    dots = top + 68 if letter != BOWL else 290
    for x, y in SPOTS.get(above, []):
        p = both(p, disc(x * .85 + (18 if letter == "\u066F" else 0), dots + y * .85, 36))
        top = max(top, dots + y + 36)
    peak = max(560, top + (190 if letter == "\u066F" else 130))  # where the line crosses itself
    ring = (f"M{-side} -20 L{side * .2} -20 C{side * .8} -20 {side} 40 {side} 150 C{side} 290 {side * .5} {peak - 150} 15 {peak} C-50 {peak + 65} -80 {peak + 195} 0 {peak + 195} "
            f"C80 {peak + 195} 50 {peak + 65} -15 {peak} C{-side * .5} {peak - 150} {-side} 330 {-side} 215 ")
    if own:  # down the left side, through the bowl and up again
        ring += f"C{-side} 125 -150 95 -40 95 C70 95 125 140 115 "
        ring += "270" if letter == BOWL else "255 C105 340 -10 335 -10 255 C-10 185 70 180 115 205"
    else:
        ring += f"C{-side} 145 {(x0 - side) / 2} 115 {x0 + 20} 115"
    p = both(p, stroke(ring, 58, FLAT))
    for x, y in SPOTS.get(below, []):
        p = both(p, disc(x, -120 - y, 40))
    return p


for i, spec in enumerate(CROWNS):
    p = crown(*spec)
    put(0x10ED9 + i, p)
    # Before another letter, the line underneath runs on into it, at the height where our Arabic letters join
    p, (x0, _, x1, _) = move(p, 0, 44), p.bounds
    start = x0 - 70
    p = both(p, fill(f"M{start} -5 L{x0 + 40} -5 L{x0 + 40} 53 L{x0 - 5} 53 L{start} 77 Z"))
    FORMS[0x10ED9 + i, "init"] = p, start, round(x1 + 55 - start)


def stack(rows, high):
    """The rows of a phrase, one under the other without touching, as tall as asked."""
    done, y = [], 0
    for r in rows:
        p = text(r)
        x0, _, x1, top = p.bounds
        done.append(move(p, -(x0 + x1) / 2, y - top))
        y = done[-1].bounds[1] - 40
    p = both(*done)
    z = high / (p.bounds[3] - p.bounds[1])
    p = move(p, z=z)
    return move(p, 0, 300 - (p.bounds[1] + p.bounds[3]) / 2)


put(0xFBCB, stack(["رَضِيَ اللّٰهُ", "تَعَالَىٰ عَنْهُمْ"], 1050))
put(0xFDCD, stack(["عَجَّلَ اللّٰهُ", "تَعَالَىٰ فَرَجَهُ", "الشَّرِيفَ"], 1250))
put(0x10ED7, stack(["قُدِّسَتْ", "أَسْرَارُهُمْ"], 1050))

# Emoji. The rest of them come from Noto Emoji: 1270 wide, between -166 and 850, with a pen of about 56.
W = 56
S = lambda d, w=W: stroke(d, w)


def landslide():
    rocks = [[(90, 40), (170, -60), (320, -70), (400, 40), (370, 190), (230, 240), (110, 170)], [(400, 260), (470, 210), (550, 250), (560, 350), (480, 400), (400, 350)],
             [(240, 370), (300, 330), (360, 370), (350, 450), (280, 470), (230, 430)], [(480, 520), (540, 490), (590, 540), (570, 600), (500, 610)], [(660, 610), (710, 600), (730, 650), (690, 690), (650, 660)]]
    peak = S("M430 -130 L640 170 L700 190 L880 700 C905 780 975 780 990 700 L1020 520 L1090 480 L1190 -130 Z")
    return both(peak, S("M700 -20 L900 300 L880 420 M800 140 L960 180 M1040 60 L1010 260"), *(fill(line(r, True)) for r in rocks))


def lighthouse():
    tower = fill("M440 -70 L520 500 L750 500 L830 -70 Z")
    bands = both(*(fill(f"M300 {y} L960 {y} L960 {y + 105} L300 {y + 105} Z") for y in (150, 345)))
    door = fill("M580 -70 L580 20 C580 85 690 85 690 20 L690 -70 Z")
    beams = [S(d, 44) for d in ("M830 640 L1160 740 M830 590 L1160 490", "M440 640 L110 740 M440 590 L110 490")]
    return both(within(tower, bands), S("M440 -70 L520 500 L750 500 L830 -70 Z", 50), door, stroke("M460 520 L810 520", 60), S("M545 520 L545 690 L725 690 L725 520", 46),
                disc(635, 610, 42), fill("M510 690 C520 790 590 815 635 815 C680 815 750 790 760 690 Z"), S("M635 800 L635 850", 36),
                S("M220 -120 C300 -20 380 -60 420 -120 M850 -120 C900 -20 990 -20 1050 -120 M160 -135 L1110 -135", 52), *beams)


def harp():
    d = "M380 -90 L380 690 C480 850 560 560 760 640 C930 720 1010 600 920 500 Z"
    frame = cut(stroke(d, 150), stroke(d, 46))
    strings = []
    for x, top in ((500, 700), (590, 640), (680, 610), (770, 620)):
        strings.append(stroke(f"M{x} {top} L{x} {-90 + (x - 380) * 1.09:.0f}", 26, FLAT))
    return both(frame, cut(both(*strings), stroke(d, 140)), S("M310 -140 L470 -140", 60))


def trombone():
    bell = "M420 235 L-60 235 C-260 240 -400 300 -470 420 L-470 -20 C-400 100 -260 160 -60 165 L420 165"
    parts = [S(bell, 50), S("M-470 420 C-540 330 -540 70 -470 -20", 50), S("M420 200 C590 200 590 -90 420 -90 L-600 -90 C-690 -90 -690 -210 -600 -210 L330 -210", 62),
             S("M350 -250 L350 -170", 62), S("M-250 -90 L-250 -210 M60 -90 L60 -210 M150 200 L150 -90", 44)]
    return move(both(*parts), 670, 290, 38, z=.86)


def eraser():
    a, b, c, d = (150, 230), (720, 780), (1120, 560), (550, 10)
    e, f, g = (165, 80), (560, -140), (1125, 400)
    s, t = (340, 413), (740, 193)
    u = (745, 40)
    top = line([a, b, c, d], True) + line([a, e, f, g, c]) + line([d, f]) + line([s, t, u])
    return both(S(top), fill(line([a, s, t, d], True)))


def net():
    hoop = move(fill(circ(0, 0, 200, 290)), 430, 480, 30)
    bag = fill("M280 730 C560 890 900 830 1190 640 C1120 420 860 280 560 230 Z")
    mesh = [f"M{x} 900 C{x + 130} 640 {x + 60} 380 {x - 60} 150" for x in range(620, 1200, 120)]
    mesh += [f"M300 {y} C600 {y + 40} 850 {(y + 650) / 2 + 30:.0f} 1190 640" for y in range(330, 760, 105)]
    mesh = both(*(cut(within(S(d, 26), bag), hoop) for d in mesh))
    grid = [f"M{x} 100 L{x + 330} 900" for x in range(-160, 700, 110)] + [f"M100 {y} L800 {y - 260}" for y in range(300, 1100, 115)]
    grid = both(*(within(S(d, 24), hoop) for d in grid))
    handle = "M590 215 L1010 -110"
    ring = move(stroke(circ(0, 0, 200, 290), 60), 430, 480, 30)
    return both(ring, grid, mesh, cut(stroke("M280 730 C560 890 900 830 1190 640 C1120 420 860 280 560 230", 50), hoop), cut(stroke(handle, 120), stroke(handle, 30)))


def chest():
    coins = [cut(both(*(disc(x, y, 92) for x, y in ((330, 330), (490, 390), (650, 420), (810, 390), (950, 330)))), *(disc(x, y, 46) for x, y in ((330, 330), (490, 390), (650, 420), (810, 390), (950, 330))))]
    box = "M170 -130 L1100 -130 L1100 280 L170 280 Z"
    lid = "M220 560 L220 640 C220 880 1050 880 1050 640 L1050 560 Z"
    star = lambda x, y, r: fill(line([at(k * 45, r if k % 2 == 0 else r * .32, (x, y)) for k in range(8)], True))
    return both(cut(both(*coins), fill(box)), S(box), S(lid), S("M170 170 L1100 170", 44), S("M370 -130 L370 280 M900 -130 L900 280 M400 580 L400 770 M870 580 L870 770", 44),
                cut(fill("M555 50 L715 50 L715 290 L555 290 Z"), disc(635, 190, 30), fill("M620 180 L650 180 L650 100 L620 100 Z")),
                S("M220 560 L170 300 M1050 560 L1100 300", 48), star(100, 560, 95), star(1180, 480, 80))


def shovel():
    blade = "M-190 60 L190 60 L190 -190 C190 -360 90 -470 0 -540 C-90 -470 -190 -360 -190 -190 Z"
    shaft = "M0 40 L0 520"
    grip = "M-120 720 L120 720 L70 560 L-70 560 Z"
    p = both(stroke(blade, 58), cut(stroke(shaft, 130, FLAT), stroke(shaft, 34, FLAT)), stroke(grip, 66), S("M0 -60 L0 -300", 46))
    return move(p, 600, 310, -45, z=.92)


def tree():
    parts = []

    def branch(x, y, a, size, w, deep):
        u, v = x + size * math.cos(math.radians(a)), y + size * math.sin(math.radians(a))
        nx, ny = -math.sin(math.radians(a)), math.cos(math.radians(a))
        e = w * .68
        parts.append(fill(line([(x + nx * w / 2, y + ny * w / 2), (u + nx * e / 2, v + ny * e / 2), (u - nx * e / 2, v - ny * e / 2), (x - nx * w / 2, y - ny * w / 2)], True)))
        parts.append(disc(u, v, e / 2))
        if deep:
            turn = 31 + 5 * (deep % 2)
            branch(u, v, a + turn, size * .74, e, deep - 1)
            branch(u, v, a - turn + 9, size * .8, e, deep - 1)

    parts.append(fill("M530 -120 C590 -20 590 120 575 260 L695 260 C680 120 680 -20 740 -120 L690 -90 L635 -140 L580 -90 Z"))
    branch(635, 240, 118, 200, 78, 4)
    branch(635, 240, 58, 200, 78, 4)
    parts.append(S("M560 -100 C480 -110 420 -140 330 -140 M710 -100 C790 -110 850 -140 940 -140", 34))
    return both(*parts)


def fingerprint():
    ridges, gaps = [], []
    c = (635, 330)
    for i, r in enumerate((55, 130, 205, 280, 355, 430)):
        left, right = c[0] - r, c[0] + r
        ridges.append(S(f"M{left} -200 L{left} {c[1]} C{left} {c[1] + r * 1.25:.0f} {right} {c[1] + r * 1.25:.0f} {right} {c[1]} L{right} -200", 44))
        for a in ((200, 75), (150, 330), (40, 215), (110, 345), (65, 185), (130, 20))[i]:
            u, v = at(a, r, c) if a < 180 else (left if a < 270 else right, c[1] - 90 - 40 * i)
            gaps.append(fill(line([at(k, 42, (u, v)) for k in range(0, 360, 30)], True)))
    return within(cut(both(*ridges), *gaps), fill(circ(635, 340, 440, 515)))


def creature():
    body = [(560, 850), (640, 840), (700, 780), (720, 700), (820, 640), (880, 520), (960, 380), (1010, 260), (960, 200), (890, 240), (830, 350), (800, 330), (800, 220), (850, 100), (930, 0), (1000, -60),
            (960, -150), (860, -110), (740, 20), (660, 130), (600, 60), (560, -40), (560, -130), (470, -160), (340, -160), (320, -110), (430, -70), (440, 40), (460, 190), (490, 320), (440, 400), (370, 340),
            (310, 260), (240, 250), (230, 320), (300, 420), (380, 540), (450, 620), (460, 720), (490, 810)]
    rough = []
    n = len(body)
    for i, (x, y) in enumerate(body):  # small tufts along the outline
        u, v = body[(i + 1) % n]
        size = math.dist((x, y), (u, v))
        steps = max(1, round(size / 46))
        for k in range(steps):
            t = k / steps
            nx, ny = -(v - y) / size, (u - x) / size
            rough.append((x + (u - x) * t, y + (v - y) * t))
            t += .55 / steps
            rough.append((x + (u - x) * t + nx * 24 + 6, y + (v - y) * t + ny * 24 - 16))
    face = fill(spline([(500, 760), (560, 780), (610, 750), (610, 680), (560, 640), (500, 660), (480, 710)]))
    return both(cut(fill(line(rough, True)), face), disc(526, 712, 16), disc(582, 712, 16), S("M500 742 L545 736 M565 736 L605 742", 18), S("M528 672 C545 660 565 660 580 672", 18))


def fur(p):
    tufts = ["M600 560 L570 500", "M690 580 L660 520", "M640 460 L610 400", "M740 460 L710 400", "M590 340 L560 280", "M690 320 L660 260", "M540 160 L520 100", "M800 90 L770 40", "M420 520 L390 470", "M880 440 L860 380"]
    return cut(p, *(S(t, 22) for t in tufts))


def monarch():
    upper = fill(spline([(655, 430), (780, 620), (980, 780), (1180, 800), (1200, 700), (1120, 500), (960, 380), (780, 350)]))
    lower = fill(spline([(655, 370), (800, 350), (960, 330), (1040, 200), (1000, 20), (880, -80), (760, -20), (690, 160)]))
    cells = [[(740, 470), (850, 620), (980, 700), (930, 570), (820, 470)], [(800, 440), (950, 540), (1040, 660), (1070, 600), (980, 470), (870, 405)], [(730, 320), (850, 320), (900, 270), (800, 250), (720, 270)],
             [(720, 225), (830, 215), (920, 230), (930, 130), (800, 130), (720, 170)], [(745, 95), (850, 90), (900, 70), (850, 0), (780, 20)]]
    dots = [(1060, 755), (1130, 750), (1140, 680), (1110, 600), (1070, 520), (1000, 435), (985, 240), (985, 150), (965, 60), (900, -30), (1090, 700)]
    wing = cut(both(upper, lower), *(fill(spline(c)) for c in cells), *(disc(x, y, 19) for x, y in dots))
    return both(wing, mirror(wing), fill(spline([(635, 560), (680, 500), (672, 350), (655, 150), (635, 40), (615, 150), (598, 350), (590, 500)])), disc(635, 585, 48),
                S("M655 620 C680 720 730 780 790 800 M615 620 C590 720 540 780 480 800", 30), disc(795, 802, 28), disc(475, 802, 28))


def orca():
    body = fill(spline([(85, 400), (125, 560), (260, 690), (450, 745), (570, 755), (640, 860), (745, 915), (740, 800), (775, 700), (930, 560), (1030, 390), (1070, 210), (1100, 110), (1220, 90), (1255, -10), (1130, -15), (1060, -45),
                        (1000, -150), (900, -130), (930, -20), (985, 60), (960, 160), (860, 250), (690, 290), (450, 280), (230, 300), (110, 350)]))
    belly = fill(spline([(130, 385), (260, 405), (430, 390), (620, 370), (800, 340), (915, 240), (850, 270), (690, 315), (450, 306), (240, 326), (150, 355)]))
    fin = fill(spline([(400, 370), (540, 370), (600, 240), (590, 90), (510, 40), (430, 130), (385, 260)]))
    patch = fill(spline([(290, 560), (370, 620), (470, 595), (430, 535), (340, 525)]))
    saddle = fill(spline([(800, 610), (890, 520), (930, 420), (840, 480), (775, 560)]))
    return both(cut(body, belly, patch, saddle, stroke(spline([(385, 370), (375, 250), (425, 110)], False), 26)), fin)


def turnip():
    root = spline([(560, 480), (750, 460), (850, 320), (800, 130), (620, 30), (440, 40), (330, -30), (220, -120), (150, -130), (170, -70), (270, 30), (300, 180), (340, 370), (430, 460)])
    leaf = spline([(700, 480), (690, 640), (610, 740), (690, 840), (820, 800), (880, 840), (980, 830), (1010, 730), (1110, 700), (1120, 570), (1010, 520), (920, 540), (830, 420)])
    return both(cut(S(leaf), fill(root)), S(root), S("M750 470 L890 690 M820 590 L820 700 M830 590 L960 610", 40), S("M430 330 L520 300 M640 180 L730 200 M430 170 L500 190", 40))


def pickle():
    side = [(-520, 60), (-440, 170), (-250, 190), (-190, 235), (-120, 195), (80, 190), (180, 225), (250, 185), (430, 160), (520, 50)]
    low = [(515, -70), (430, -165), (300, -185), (230, -230), (160, -190), (-60, -190), (-130, -235), (-200, -190), (-430, -170), (-520, -60)]
    p = both(S(spline(side + low)), S("M-350 60 C-150 85 150 85 350 60 M-330 -70 C-120 -45 120 -95 320 -65", 40), disc(-60, 0, 28), disc(180, 5, 28), disc(-260, -5, 24), disc(400, 0, 24), disc(-420, 10, 24))
    return move(p, 635, 342, 42, z=.95)


def splatter():
    pts = []
    for i, (long, short) in enumerate(((430, 210), (330, 200), (470, 220), (300, 190), (420, 205), (360, 200), (480, 215), (320, 200), (400, 205))):
        a = 90 + 40 * i
        for da, r in ((-13, short), (-6, long * .78), (-7, long * .95), (0, long + 10), (7, long * .95), (6, long * .78), (13, short), (20, short * .9)):
            pts.append(at(a + da, r, (635, 340)))
    drops = [fill(spline([at(a, r - 42, (635, 340)), at(a + 5, r, (635, 340)), at(a, r + 46, (635, 340)), at(a - 5, r, (635, 340))])) for a, r in ((110, 455), (232, 480), (310, 500), (28, 500))]
    return both(fill(spline(pts)), *drops)


def fight():
    puffs = [(at(a, 250 + 25 * (k % 2), (635, 330)), 150 + 20 * (k % 3)) for k, a in enumerate(range(0, 360, 45))]
    cloud = both(disc(635, 330, 260), *(disc(*c, r) for c, r in puffs))
    inside = both(disc(635, 330, 220), *(disc(*c, r - 56) for c, r in puffs))
    star = lambda x, y, r, t=0, n=5: fill(line([at(t + k * 180 / n, r if k % 2 == 0 else r * .42, (x, y)) for k in range(2 * n)], True))
    bolt = fill("M150 830 L330 850 L270 740 L370 730 L190 540 L230 660 L120 670 Z")
    burst = cut(star(635, 330, 190, 90, 8), star(635, 330, 112, 90, 8))
    curls = S("M330 330 C300 390 330 450 390 440 M900 220 C960 230 980 300 930 340 M560 610 C600 660 690 650 710 590 M520 60 C560 20 640 20 670 60", 40)
    return both(cut(cloud, inside), burst, curls, star(850, 520, 60, 40), star(400, 160, 60, 10), bolt, star(1090, 790, 95, 20), S("M1090 40 L1190 -60 M1010 -50 L1070 -140 M180 40 L80 -60 M260 -50 L200 -140", 46))



for code, p in ((0x1F6D8, landslide()), (0x1F6D9, lighthouse()), (0x1FA89, harp()), (0x1FA8A, trombone()), (0x1FA8C, eraser()), (0x1FA8D, net()), (0x1FA8E, chest()), (0x1FA8F, shovel()), (0x1FABE, tree()),
                (0x1FAC6, fingerprint()), (0x1FAC8, fur(creature())), (0x1FACC, monarch()), (0x1FACD, orca()), (0x1FADC, turnip()), (0x1FADD, pickle()), (0x1FADF, splatter()), (0x1FAEF, fight())):
    x0, y0, x1, y1 = p.bounds
    z = min(1.0, 1016 / (y1 - y0), 1150 / (x1 - x0))  # centered in the same box as the others
    put(code, move(p, 635 - z * (x0 + x1) / 2, 342 - z * (y0 + y1) / 2, z=z), 1270, 0)

if __name__ == "__main__":
    (HERE / "glyphs/joined").mkdir(exist_ok=True)
    files = {f"{code:04X}": v for code, v in OUT.items()} | {f"joined/{code:04X}.{form}": v for (code, form), v in FORMS.items()}
    for name, (p, left, width) in files.items():
        box = width or 1000  # marks: build.py gives them no width
        (HERE / f"glyphs/{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {box} 1000"><path d="{outline(p, (1, 0, 0, -1, -left, 880))}"/></svg>\n', "utf-8")
    print(len(OUT), "characters and", len(FORMS), "joined forms")
