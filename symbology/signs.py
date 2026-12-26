"""Signs drawn from published descriptions: the marks of Ice Age caves, the direction signs
of Labanotation, the colors and shapes of heraldry, and crochet stitches.

drawings.py writes them into symbols.tsv after its own symbols."""
import math, random
from drawings import at, both, circ, cut, disc, fill, line, move, ring, stroke, weave, FLAT


def daub(points, w=62, seed=1):
    """A finger's line of ochre: the width wavers and the ends are blunt."""
    r, pts = random.Random(seed), []
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        n = max(1, round(math.dist((x0, y0), (x1, y1)) / 9))
        pts += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
    pts.append(points[-1])
    waves = [(r.uniform(60, 260), r.uniform(0, 7), r.uniform(.04, .09)) for _ in range(5)]
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        (ax, ay), (bx, by) = pts[max(0, i - 3)], pts[min(len(pts) - 1, i + 3)]
        d = math.dist((ax, ay), (bx, by)) or 1
        nx, ny = (ay - by) / d, (bx - ax) / d
        for side, s, p in ((left, 1, 0), (right, -1, 2)):
            h = w / 2 * (1 + sum(a * math.sin(i * 9 / l * 6.28 + f + p) for l, f, a in waves))
            side.append((x + s * nx * h, y + s * ny * h))
    return both(fill(line(left + right[::-1], True)), disc(*pts[0], w * .46), disc(*pts[-1], w * .5))


def daubs(*lines, w=62, seed=1):
    return both(*(daub(l, w, seed + i) for i, l in enumerate(lines)))


def blob(x, y, rx, ry, seed=1):
    r = random.Random(seed)
    waves = [(k, r.uniform(0, 7), r.uniform(.015, .04)) for k in (2, 3, 5, 7)]
    pts = []
    for a in range(0, 360, 4):
        t = math.radians(a)
        q = 1 + sum(h * math.sin(k * t + f) for k, f, h in waves)
        pts.append((x + rx * q * math.cos(t), y + ry * q * math.sin(t)))
    return fill(line(pts, True))


def curve(f, a=0, b=1, n=80):
    return [f(a + (b - a) * i / n) for i in range(n + 1)]


def loop(points):
    return points + points[:2]


def hand():
    fingers = [((330, 330), (235, 610), 66), ((425, 380), (395, 735), 70), ((515, 385), (540, 745), 70), ((600, 340), (680, 660), 62), ((620, 180), (800, 370), 72)]
    return both(blob(480, 215, 172, 205, 3), *(daub([a, b], w, i) for i, (a, b, w) in enumerate(fingers)), daub([(470, 120), (460, -20)], 210, 9))


def negative():
    """Paint blown round a hand held to the wall."""
    r, spots = random.Random(5), []
    for _ in range(150):
        a, d = r.uniform(0, 360), r.uniform(395, 470)
        spots.append(disc(*at(a, d, (500, 370)), r.uniform(5, 15)))
    return both(cut(blob(500, 370, 405, 415, 8), move(hand(), 0, 20, 0, (500, 370), .84)), *spots)


def heart(t):
    a = t * 2 * math.pi
    return 500 + 19 * 16 * math.sin(a) ** 3, 410 + 19 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))


def kidney(t):
    a = t * 2 * math.pi
    r = 285 - 120 * math.exp(-((a - 1.5 * math.pi) / .55) ** 2)
    return 500 + 1.2 * r * math.cos(a), 350 + r * math.sin(a)


rows = lambda xs, a, b: [[(x, a), (x, b)] for x in xs]
bars = lambda ys, a, b: [[(a, y), (b, y)] for y in ys]
CAVE = [
    ("Aviform", "like a bird with spread wings", lambda: daubs(curve(lambda t: (120 + 380 * t, 380 + 150 * math.sin(t * 3.14))), curve(lambda t: (500 + 380 * t, 380 + 150 * math.sin(t * 3.14))), [(500, 390), (500, 180)])),
    ("Circle", "a ring", lambda: daub(loop(ring(500, 370, 290)), seed=2)),
    ("Claviform", "like a club: a line with a bump on one side", lambda: both(daub([(420, 750), (420, 0)], seed=3), blob(500, 520, 105, 120, 4))),
    ("Cordiform", "like a heart", lambda: daub(loop(curve(heart, 0, .99)), seed=4)),
    ("Crosshatch", "lines across lines", lambda: daubs(*[[(180 + 160 * i, 730), (180 + 160 * i + 40, 10)] for i in range(4)], *[[(110, 160 + 150 * i), (790, 130 + 150 * i)] for i in range(4)], w=46, seed=5)),
    ("Cruciform", "a cross", lambda: daubs([(500, 740), (500, 0)], [(150, 390), (850, 370)], w=70, seed=6)),
    ("Cupule", "a cup-shaped hollow, pecked into the rock", lambda: both(cut(blob(500, 370, 235, 230, 7), blob(520, 350, 185, 180, 8)), blob(545, 330, 105, 100, 9))),
    ("Dot", "a spot of paint, alone or in rows", lambda: blob(200, 370, 130, 125, 10)),
    ("Finger fluting", "tracks of fingers in soft clay", lambda: daubs(*[curve(lambda t: (120 + 760 * t, 200 + 105 * k + 110 * math.sin(t * 6.6))) for k in range(4)], w=50, seed=11)),
    ("Flabelliform", "like a fan", lambda: daubs(*[[(500, 10), at(a, 700, (500, 10))] for a in (50, 70, 90, 110, 130)], w=52, seed=12)),
    ("Half circle", "an arc", lambda: daub(ring(500, 160, 340, 0, 183, 60), seed=13)),
    ("Line", "one stroke", lambda: daub([(160, 740), (140, 0)], 72, 14)),
    ("Negative hand", "paint blown around a hand held to the wall", negative),
    ("Open angle", "two lines that meet", lambda: daub([(170, 700), (500, 80), (830, 700)], 68, 15)),
    ("Oval", "a long ring", lambda: daub(loop([(500 + 215 * math.cos(a / 50 * math.pi), 370 + 350 * math.sin(a / 50 * math.pi)) for a in range(100)]), seed=16)),
    ("Pectiform", "like a comb", lambda: daubs([(110, 620), (890, 620)], *rows((150, 325, 500, 675, 850), 610, 120), w=56, seed=17)),
    ("Penniform", "like a feather", lambda: daubs([(500, 760), (500, -10)], *[[(500, y), (500 + s * 250, y + 170)] for y in (120, 270, 420, 560) for s in (-1, 1)], w=48, seed=18)),
    ("Positive hand", "the print of a painted hand", hand),
    ("Quadrangle", "four sides, often split into cells", lambda: daubs(*bars((90, 640), 120, 880), *rows((120, 373, 626, 880), 90, 640), w=54, seed=19)),
    ("Reniform", "like a kidney", lambda: daub(loop(curve(kidney, 0, .99)), seed=20)),
    ("Scalariform", "like a ladder", lambda: daubs(*rows((290, 710), 760, -10), *bars((100, 240, 380, 520, 660), 290, 710), w=50, seed=21)),
    ("Serpentiform", "like a snake", lambda: daub(curve(lambda t: (100 + 800 * t, 370 + 190 * math.sin(t * 4 * math.pi)), n=140), 66, 22)),
    ("Spiral", "a line that winds in", lambda: daub([at(i * 5, 35 + i * 1.6, (500, 370)) for i in range(200)], 54, 23)),
    ("Tectiform", "like a roof on a post", lambda: daubs([(120, 370), (500, 720), (880, 370)], [(500, 720), (500, 0)], [(130, 350), (870, 350)], [(310, 520), (310, 350)], [(690, 520), (690, 350)], w=54, seed=24)),
    ("Triangle", "three sides", lambda: daub([(500, 90), (840, 660), (160, 660), (500, 90), (510, 107)], seed=25)),
    ("Zigzag", "a line that turns back and forth", lambda: daub([(90, 220), (250, 540), (410, 220), (570, 540), (730, 220), (890, 540)], 60, 26)),
    ("Unciform", "like a hook", lambda: daub([(330, 750), (330, 250)] + ring(500, 250, 170, 180, 370, 40), 68, 27)),
    ("W-sign", "like the letter W", lambda: daub([(110, 660), (300, 100), (500, 520), (700, 100), (890, 660)], 62, 28)),
]

# Labanotation, by Rudolf Laban, 1928. The shape says where the body moves, the shading how high.
SHAPES = {
    "in place": "M80 0 L420 0 L420 760 L80 760 Z",
    "forward": "M80 0 L420 0 L420 420 L260 420 L260 760 L80 760 Z",
    "forward, mirrored": "M80 0 L420 0 L420 760 L240 760 L240 420 L80 420 Z",
    "back": "M80 760 L420 760 L420 340 L260 340 L260 0 L80 0 Z",
    "back, mirrored": "M80 760 L420 760 L420 0 L240 0 L240 340 L80 340 Z",
    "to the left": "M420 0 L420 760 L60 380 Z",
    "to the right": "M80 0 L80 760 L440 380 Z",
    "left and forward": "M80 0 L420 0 L420 440 L80 760 Z",
    "right and forward": "M80 0 L420 0 L420 760 L80 440 Z",
    "left and back": "M80 760 L420 760 L420 320 L80 0 Z",
    "right and back": "M80 760 L420 760 L420 0 L80 320 Z",
}
DOT = {"to the left": (300, 380), "to the right": (200, 380), "forward": (170, 330), "forward, mirrored": (330, 330), "back": (170, 430), "back, mirrored": (330, 430)}


def direction(where, level):
    body, x = fill(SHAPES[where]), 34
    if level == "low":
        return body
    from pathops import Path, PathOp, op
    from fontTools.svgLib.path import parse_path
    rim = Path()
    parse_path(SHAPES[where], rim.getPen())
    rim.stroke(x * 2, *FLAT, 8)
    rim.convertConicsToQuads()
    from drawings import flat
    inner = cut(body, flat(rim))
    if level == "middle":
        return both(cut(body, inner), disc(*DOT.get(where, (250, 380)), 44))
    stripes = both(*(stroke(f"M0 {y} L500 {y + 330}", 30, FLAT) for y in range(-330, 800, 92)))
    return cut(body, cut(inner, stripes))


DANCE = [(f"Labanotation {where}, {level}", f"dance notation: move {where}, at {level} level", lambda where=where, level=level: direction(where, level))
         for level in ("high", "middle", "low") for where in SHAPES]
# Heraldry. Engravers show the colors by lines, in the system Silvester Petra Sancta published in the 1630s.
SHIELD = "M100 760 L700 760 L700 400 C700 180 560 40 400 -40 C240 40 100 180 100 400 Z"


def shield(*charge):
    """An outlined shield, with a charge inside it."""
    body, rim = fill(SHIELD), stroke(SHIELD, 36, FLAT)
    return both(rim, *(cut(c, cut(fill("M-900 -900 L1700 -900 L1700 1700 L-900 1700 Z"), body)) for c in charge))


def hatch(turn, step=62, w=15):
    return move(both(*(stroke(f"M-400 {y} L1200 {y}", w, FLAT) for y in range(-400, 1200, step))), 0, 0, turn, (400, 380))


def ermine():
    spots = []
    for j in range(5):
        for i in range(5):
            x, y = 130 + i * 145 + (72 if j % 2 else 0), 650 - j * 145
            spots += [fill(f"M{x} {y + 28} C{x + 6} {y - 10} {x + 14} {y - 38} {x + 30} {y - 58} L{x + 8} {y - 46} L{x} {y - 66} L{x - 8} {y - 46} L{x - 30} {y - 58} C{x - 14} {y - 38} {x - 6} {y - 10} {x} {y + 28} Z"),
                      *(disc(x + a, y + b, 9) for a, b in ((0, 48), (-20, 32), (20, 32)))]
    return both(*spots)


def vair():
    bells = []
    for j in range(6):
        for i in range(-1, 6):
            x, y, s = 100 + i * 150 + (75 if j % 2 else 0), 760 - j * 140, 140
            bells.append(fill(f"M{x} {y - s} L{x} {y - s * .72} L{x + 37} {y - s * .5} L{x + 37} {y - s * .25} L{x + 75} {y} L{x + 113} {y - s * .25} L{x + 113} {y - s * .5} L{x + 150} {y - s * .72} L{x + 150} {y - s} Z"))
    return both(*bells)


band = lambda d, w=150: stroke(d, w, FLAT)
HERALDRY = [
    ("Or", "gold, shown by dots", lambda: shield(both(*(disc(120 + 70 * i + (35 if j % 2 else 0), 730 - 62 * j, 12) for i in range(9) for j in range(13))))),
    ("Argent", "silver or white, left plain", lambda: shield()),
    ("Gules", "red, shown by upright lines", lambda: shield(hatch(90))),
    ("Azure", "blue, shown by level lines", lambda: shield(hatch(0))),
    ("Vert", "green, shown by lines that fall to the right", lambda: shield(hatch(-45))),
    ("Purpure", "purple, shown by lines that rise to the right", lambda: shield(hatch(45))),
    ("Sable", "black, shown by crossed lines", lambda: shield(hatch(90), hatch(0))),
    ("Ermine", "the winter fur of the stoat", lambda: shield(ermine())),
    ("Vair", "squirrel fur, sewn in bells", lambda: shield(vair())),
    ("Chief", "a band along the top", lambda: shield(band("M0 670 L800 670", 200))),
    ("Fess", "a band across the middle", lambda: shield(band("M0 400 L800 400", 190))),
    ("Pale", "an upright band", lambda: shield(band("M400 900 L400 -200", 190))),
    ("Bend", "a band from the top left to the bottom right", lambda: shield(band("M0 860 L800 60", 160))),
    ("Bend sinister", "a band from the top right to the bottom left", lambda: shield(band("M800 860 L0 60", 160))),
    ("Chevron", "a band like a rafter", lambda: shield(band("M-50 60 L400 510 L850 60", 145))),
    ("Cross", "a cross that reaches the edges", lambda: shield(band("M400 900 L400 -200", 150), band("M0 440 L800 440", 150))),
    ("Saltire", "a diagonal cross, like Saint Andrew's", lambda: shield(band("M20 820 L780 60", 125), band("M780 820 L20 60", 125))),
    ("Pall", "a band like the letter Y", lambda: shield(band("M20 840 L400 440 L780 840", 125), band("M400 470 L400 -200", 125))),
    ("Pile", "a wedge from the top", lambda: shield(fill("M190 800 L610 800 L400 60 Z"))),
    ("Bordure", "a band around the edge", lambda: shield(stroke(SHIELD, 190, FLAT))),
    ("Quarterly", "divided in four", lambda: shield(fill("M0 400 L400 400 L400 900 L0 900 Z"), fill("M400 400 L800 400 L800 -200 L400 -200 Z"))),
    ("Gyronny", "divided in eight, like slices", lambda: shield(*(fill(line([(400, 400), at(a, 1200, (400, 400)), at(a + 45, 1200, (400, 400))], True)) for a in (45, 135, 225, 315)))),
    ("Checky", "small squares in two colors", lambda: shield(both(*(fill(f"M{x} {y} L{x + 100} {y} L{x + 100} {y + 100} L{x} {y + 100} Z") for i, x in enumerate(range(100, 700, 100)) for j, y in enumerate(range(-40, 760, 100)) if (i + j) % 2)))),
    ("Barry", "level stripes", lambda: shield(both(*(band(f"M0 {y} L800 {y}", 80) for y in range(-20, 800, 160))))),
]


def post(slashes):
    """A crochet stitch: a T, with a slash for each time the yarn goes round the hook."""
    return stroke("M170 760 L530 760 M350 760 L350 0 " + " ".join(f"M250 {420 + 90 * i - 45 * slashes} L450 {500 + 90 * i - 45 * slashes}" for i in range(slashes)), 54)


CROCHET = [
    ("Chain", "ch", lambda: stroke(circ(400, 300, 260, 130), 54)),
    ("Slip stitch", "sl st", lambda: disc(200, 300, 105)),
    ("Single crochet", "sc, double crochet in Britain", lambda: stroke("M160 120 L520 480 M520 120 L160 480", 56)),
    ("Half double crochet", "hdc, half treble in Britain", lambda: post(0)),
    ("Double crochet", "dc, treble in Britain", lambda: post(1)),
    ("Treble crochet", "tr, double treble in Britain", lambda: post(2)),
    ("Double treble crochet", "dtr, triple treble in Britain", lambda: post(3)),
]
SIGNS = ([(f"Cave sign: {n}", f"Ice Age caves of Europe, {m}", d) for n, m, d in CAVE] + DANCE
         + [(f"Heraldry: {n}", m, d) for n, m, d in HERALDRY] + [(f"Crochet: {n}", m, d) for n, m, d in CROCHET])


def plait(a, b, step=92, top=640, width=38):
    """Straps that run to the edge of a box and turn back, over and under each other: a cells wide, b cells high, both even."""
    wave = lambda t, n: n - abs(t % (2 * n) - n)
    strands, seen = [], set()
    for first in range(1, 2 * b, 2):
        way = [(wave(t, a), wave(t + first, b)) for t in range(2 * math.lcm(a, b))]
        legs = {frozenset(leg) for leg in zip(way, way[1:] + way[:1])}
        if legs & seen:
            continue
        seen |= legs
        strands.append([(60 + x * step, top - (b - y) * step) for x, y in way if x in (0, a) or y in (0, b)])
    return weave(strands, width, 12)


def harag(a, b, gate=False):
    p = plait(a, b)
    x0, y0, x1, y1 = p.bounds
    mid = (x0 + x1) / 2
    cross = lambda x, y, z: both(stroke(f"M{x} {y} L{x} {y + 190 * z}", 34 * z, FLAT), stroke(f"M{x - 62 * z} {y + 112 * z} L{x + 62 * z} {y + 112 * z}", 34 * z, FLAT),
                                 *(disc(u, v, 27 * z) for u, v in ((x, y + 200 * z), (x - 72 * z, y + 112 * z), (x + 72 * z, y + 112 * z))))
    parts = [p, stroke(f"M{x0 - 40} {y0 - 40} L{x1 + 40} {y0 - 40} L{x1 + 40} {y1 + 40} L{x0 - 40} {y1 + 40} Z", 20, FLAT), cross(mid, y1 + 45, 1)]
    if gate:  # posts at both sides, like the arcades around the first page of a book
        for x in (x0 + 24, x1 - 24):
            post = move(plait(6, 2, step=62, top=0, width=28), 0, 0, 90)
            u0, v0, u1, v1 = post.bounds
            parts += [move(post, x - (u0 + u1) / 2, y0 - 60 - v1), stroke(f"M{x - 75} {y0 - 80 - (v1 - v0)} L{x + 75} {y0 - 80 - (v1 - v0)}", 34, FLAT)]
    return both(*parts)


LATE = [("Harag: narrow band", "a woven headpiece, after the ones that open pages in Ethiopian books", lambda: harag(16, 2)),
        ("Harag: wide band", "a woven headpiece, after the ones that open pages in Ethiopian books", lambda: harag(14, 4)),
        ("Harag: gate", "a woven headpiece with posts, after the ones that frame pages in Ethiopian books", lambda: harag(12, 4, True))]


# Knitting charts use one square per stitch. The signs follow the usual ones, as in the list of the Craft Yarn Council.
BOX = "M190 40 L810 40 L810 660 L190 660 Z "
WIDE = "M60 40 L1300 40 L1300 660 L60 660 Z "  # four stitches


def stitch(d="", *more):
    return both(stroke(BOX + d, 44, FLAT), *more)


KNIT = [(f"Knit: {n}", "a sign in knitting charts", f) for n, f in [
    ("knit", lambda: stitch()),
    ("purl", lambda: stitch("", disc(500, 350, 72))),
    ("yarn over", lambda: stitch(circ(500, 350, 150))),
    ("knit two together", lambda: stitch("M320 170 L680 530")),
    ("slip, slip, knit", lambda: stitch("M680 170 L320 530")),
    ("purl two together", lambda: stitch("M320 170 L680 530", disc(400, 460, 52))),
    ("knit three together", lambda: stitch("M320 170 L680 530 M500 350 L500 170")),
    ("slip, slip, slip, knit", lambda: stitch("M680 170 L320 530 M500 350 L500 170")),
    ("central double decrease", lambda: stitch("M320 170 L500 530 L680 170 M500 530 L500 170")),
    ("knit through the back loop", lambda: stitch("M370 160 L570 390 C640 480 580 550 500 550 C420 550 360 480 430 390 L630 160")),
    ("slip", lambda: stitch("M340 540 L500 180 L660 540")),
    ("make one", lambda: stitch("M340 190 L340 510 L500 300 L660 510 L660 190")),
    ("bobble", lambda: stitch("", disc(500, 350, 190))),
    ("no stitch", lambda: fill(BOX)),
    ("slip, slip, purl", lambda: stitch("M680 170 L320 530", disc(600, 460, 52))),
    ("slip with yarn in front", lambda: stitch("M340 540 L500 180 L660 540 M310 380 L690 380")),
    ("increase one to three", lambda: stitch("M330 520 L500 180 L670 520 M500 180 L500 520")),
    ("cast on", lambda: stitch("M500 200 L500 500 M350 350 L650 350")),
    ("bind off", lambda: stitch("M300 270 C360 500 640 500 700 270")),
    ("cable two over two, leaning right", lambda: stroke(WIDE + "M60 40 L680 660 M680 40 L1300 660 M60 660 L370 350 M990 350 L1300 40", 44, FLAT)),
    ("cable two over two, leaning left", lambda: stroke(WIDE + "M60 660 L680 40 M680 660 L1300 40 M60 40 L370 350 M990 350 L1300 660", 44, FLAT)),
]]
