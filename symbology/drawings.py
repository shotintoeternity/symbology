"""Draw the glyphs that no open font has, and the symbols of our own set.

  drawings.py      writes glyphs/10D40.svg to 10D8F.svg (Garay) and symbols.tsv

Every shape is a pen stroke, given as the line down its middle: y goes up, the baseline is 0 and an em is 1000.
To adjust a glyph, change its line and run this again, then build.py finish. This needs weather.py's tools
(pip install picosvg fonttools). build.py only reads the results. A symbol's place in the list sets its code: add new ones at the end.

Garay is drawn after the alphabet page of Assane Faye's handwritten primer (figure 1 of Unicode document L2/22-048), which has the
digits and small letters, and the Unicode code chart, which also has the capitals. No font outlines were copied.
Nobody who reads Garay has reviewed it.
"""
import math
from pathlib import Path as File
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path
from pathops import FillType, LineCap, LineJoin, Path, PathOp, op
from weather import turn_holes

HERE = File(__file__).resolve().parent
ROUND, FLAT = (LineCap.ROUND_CAP, LineJoin.ROUND_JOIN), (LineCap.BUTT_CAP, LineJoin.MITER_JOIN)


def circ(x, y, rx, ry=None):
    ry, k = ry or rx, .5523
    return (f"M{x + rx} {y} C{x + rx} {y + k * ry} {x + k * rx} {y + ry} {x} {y + ry} C{x - k * rx} {y + ry} {x - rx} {y + k * ry} {x - rx} {y} "
            f"C{x - rx} {y - k * ry} {x - k * rx} {y - ry} {x} {y - ry} C{x + k * rx} {y - ry} {x + rx} {y - k * ry} {x + rx} {y} Z ")


# Garay. The last two digits of each code, and the pen's line.
a="M250 610 L150 500 C120 465 150 420 180 380 C225 310 200 170 60 20 "
ca="M560 340 C620 300 610 210 520 210 L170 210 C60 210 60 42 170 42 L600 42 "
ma="M50 0 L195 390 L305 90 L425 390 L570 0 "
ka="M250 380 L80 42 L600 42 "
ba="M50 0 L190 390 L330 42 L680 42 "
ja="M510 660 L340 0 M490 600 C390 650 215 630 205 490 C200 385 300 345 425 345 C240 350 85 300 85 175 C85 45 230 25 352 48 "
sa="M70 0 L280 640 M310 0 L520 640 "
wa=circ(340,460,150)+"M262 330 L100 0 "
la="M50 0 L190 390 L320 60 L560 640 "
ga="M60 0 L290 640 M330 0 L560 640 M172 310 L440 310 "
da="M50 210 C40 90 130 25 225 60 C325 100 425 205 480 355 L160 355 C215 205 315 100 415 60 C510 25 600 90 590 210 "
xa="M60 210 C40 90 60 42 140 42 L640 42 L265 350 L265 42 "
ya="M50 0 L190 390 L295 130 C330 20 500 30 520 140 C530 205 515 250 480 290 "
ta="M30 42 L690 42 M130 42 L265 370 L395 42 L525 370 L650 42 "
ra="M270 410 C100 390 60 190 170 20 C210 165 340 265 550 220 "
nya="M610 300 C600 440 470 440 390 330 C320 230 270 60 165 60 C40 60 40 330 170 330 C290 330 340 60 470 60 C560 60 610 90 640 140 "
fa="M60 210 C40 90 60 42 140 42 L330 42 C440 42 520 90 490 155 L265 350 L265 42 M400 62 C480 5 570 -5 660 60 "
na="M60 42 L560 42 L430 350 "
pa="M600 490 C540 300 430 120 310 90 C190 70 200 270 300 270 C405 270 390 100 300 40 C230 -5 140 -5 60 30 "
ha="M50 0 L125 210 L175 42 L720 42 L330 350 L330 42 "
oka="M60 42 L620 42 M120 42 L225 360 M270 42 L375 360 M420 42 L525 360 "
ona="M40 42 L250 42 C325 42 355 90 350 220 M350 140 C350 15 495 15 495 140 L495 220 M495 140 C495 15 645 15 645 140 L645 220 "
G={0x40:circ(280,320,175,300),0x41:"M150 0 L150 640",0x42:"M380 600 L120 310 L380 20",0x43:"M390 640 L130 340 L390 340 L190 0",0x44:"M400 640 L140 350 L370 350 L130 42 L440 42",
0x45:circ(280,460,165)+"M280 295 L280 0",0x46:circ(280,430,190,165)+"M280 660 L280 0",0x47:"M430 640 L430 0 M430 598 L250 598 C80 598 80 370 250 370 L430 370 M250 370 C80 370 80 142 250 142 L430 142",
0x48:"M530 640 L310 0 L200 400 C160 560 50 620 50 520 C50 420 150 400 210 400 L590 430",0x49:"M130 0 L130 440 C130 690 470 690 470 460 C470 250 210 250 130 370",
0x4A:"M60 30 L230 400",0x4B:"M230 30 L60 400",0x4C:"M205 300 C205 180 150 80 80 20",0x4D:"M165 400 L100 325 C80 300 98 272 118 246 C148 200 132 110 40 14",0x4E:"M40 42 L400 42",0x4F:"M270 240 C200 340 70 290 70 170 C70 40 200 5 270 100",
0x50:"M215 490 L130 405 C105 375 130 340 150 310 C185 250 165 135 55 20 C300 -10 500 200 480 500 C465 720 270 790 235 640",0x51:ca+"M95 480 C95 640 250 690 430 670 C640 645 730 500 715 300 C705 130 660 42 590 42",
0x52:ma+"M195 390 C230 640 490 740 600 510",0x53:ka+"M590 42 C720 42 770 310 670 510 C570 690 260 700 190 550",0x54:ba+"M50 0 L520 610 C600 710 690 640 665 480",
0x55:ja+"M352 48 C570 60 720 300 675 540 C645 710 520 770 430 730",0x56:"M70 0 L250 540 M290 0 L470 540 M190 640 C270 750 520 770 640 560 C730 360 610 60 440 0 C330 -35 180 -35 70 0",
0x57:wa+"M250 690 C360 760 575 700 595 480 C610 250 350 50 100 0",0x58:"M50 0 L190 400 L340 70 L525 575 M480 610 C490 790 770 790 740 610 C710 450 480 300 50 0",
0x59:ga+"M400 720 C540 790 715 720 700 540 C690 390 570 310 430 310",0x5A:da+"M560 590 C400 730 100 660 55 400 C45 320 45 260 50 210",
0x5B:"M530 560 C400 710 60 620 60 250 C60 100 60 42 140 42 L640 42 L265 350 L265 42",0x5C:"M50 0 L190 330 L285 120 C330 10 560 -10 590 250 C615 500 520 670 340 655 C230 640 190 570 205 480",
0x5D:ta+"M560 580 C420 720 50 640 50 300 L50 42",0x5E:ra+"M560 540 C540 710 240 730 170 580 C130 480 180 420 270 410",0x5F:nya+"M640 140 C810 300 770 710 490 710 C340 710 250 630 225 510",
0x60:"M530 560 C400 710 60 620 60 250 "+fa.replace("M60 210","L60 210",1),0x61:"M430 350 L560 42 L80 42 C80 310 140 650 360 650 C460 650 520 610 550 560",
0x62:pa+"M470 640 C300 750 60 640 80 450 C95 350 160 330 210 320 C70 290 30 90 160 12",0x63:ha+"M270 480 C250 640 380 700 540 690 C800 680 880 500 870 260 C860 40 760 -70 560 -90 C330 -110 60 -100 50 0",
0x64:oka+"M600 42 C740 80 780 350 680 520 C580 690 260 700 190 560",0x65:ona+"M700 520 C640 700 100 690 50 300 C35 150 100 42 250 42",
0x69:"M150 160 C150 90 110 40 60 10",0x6A:"M40 0 L160 130 L280 0",0x6B:"M60 60 L61 60",0x6C:"M60 60 L61 60 M250 60 L251 60",0x6D:"M20 40 L320 40",0x6E:"M40 190 L250 220 M330 420 L180 20",0x6F:"M60 60 L330 350 M330 60 L60 350",
0x70:a,0x71:ca,0x72:ma,0x73:ka,0x74:ba,0x75:ja,0x76:sa,0x77:wa,0x78:la,0x79:ga,0x7A:da,0x7B:xa,0x7C:ya,0x7D:ta,0x7E:ra,0x7F:nya,0x80:fa,0x81:na,0x82:pa,0x83:ha,0x84:oka,0x85:ona,
0x8E:"M80 480 L480 480 M300 480 L180 20",0x8F:"M60 42 L460 42 M235 42 L355 500"}
# Round heads and dots, wider than the pen: center and radius.
DOTS = {0x4C: [(150, 300, 72)], 0x69: [(110, 160, 58)], 0x6B: [(60, 60, 56)], 0x6C: [(60, 60, 56), (250, 60, 56)]}


def flat(p):
    """Remove overlaps. What is left are shapes and holes that take turns."""
    p.simplify(fix_winding=False)
    p.fillType = FillType.EVEN_ODD
    return p


def stroke(d, width=76, ends=ROUND):
    p = Path()
    parse_path(d, p.getPen())
    p.stroke(width, *ends, 4)
    p.convertConicsToQuads()
    return flat(p)


def fill(d):
    p = Path()
    parse_path(d, p.getPen())
    return flat(p)


def both(*paths):
    done = Path()
    for p in paths:
        done = op(done, p, PathOp.UNION, fix_winding=False)
        done.fillType = FillType.EVEN_ODD
    return done


def cut(p, *holes):
    p = op(p, both(*holes), PathOp.DIFFERENCE, fix_winding=False)
    p.fillType = FillType.EVEN_ODD
    return p


def move(p, dx=0, dy=0, turn=0, about=(0, 0), z=1, flip=False):
    """Scale and turn around a point, then shift."""
    c, s = z * math.cos(math.radians(turn)), z * math.sin(math.radians(turn))
    m, out = -1 if flip else 1, Path(fillType=p.fillType)
    x, y = about
    p.draw(TransformPen(out.getPen(), (m * c, m * s, -s, c, x + dx - m * c * x + s * y, y + dy - m * s * x - c * y)))
    return out


def outline(p, by=(1, 0, 0, 1, 0, 0)):
    out = SVGPathPen(None, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    turn_holes(p, TransformPen(out, by))
    return out.getCommands()


def at(angle, r, c=(500, 380)):
    return c[0] + r * math.cos(math.radians(angle)), c[1] + r * math.sin(math.radians(angle))


def line(points, closed=False):
    return "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in points) + (" Z" if closed else "")


def disc(x, y, r):
    return fill(circ(x, y, r))


def weave(strands, width, gap):
    """Closed lines that pass over and under each other in turn."""
    segs = [[(s[i], s[(i + 1) % len(s)]) for i in range(len(s))] for s in strands]
    hits = [[] for _ in strands]  # where along each strand it crosses another
    n = 0
    flat = [(a, i, p, q) for a, ss in enumerate(segs) for i, (p, q) in enumerate(ss)]
    for k, (a, i, p, q) in enumerate(flat):
        for b, j, u, v in flat[k + 1:]:
            if a == b and (abs(i - j) < 2 or abs(i - j) > len(segs[a]) - 2):
                continue
            det = (q[0] - p[0]) * (v[1] - u[1]) - (q[1] - p[1]) * (v[0] - u[0])
            if abs(det) < 1e-9:
                continue
            s = ((u[0] - p[0]) * (v[1] - u[1]) - (u[1] - p[1]) * (v[0] - u[0])) / det
            t = ((u[0] - p[0]) * (q[1] - p[1]) - (u[1] - p[1]) * (q[0] - p[0])) / det
            if 0 <= s < 1 and 0 <= t < 1:
                hits[a].append((i + s, n, "first"))
                hits[b].append((j + t, n, "second"))
                n += 1
    over, todo = {}, [(0, 0)]
    turns = [sorted(h) for h in hits]
    seen = set()
    while todo:  # go along a strand, then on to the ones it crosses
        a, high = todo.pop()
        if a in seen:
            continue
        seen.add(a)
        for k, (_, x, side) in enumerate(turns[a]):
            up = (k + high) % 2 == 0
            top = side if up else {"first": "second", "second": "first"}[side]
            assert over.setdefault(x, top) == top, "these lines cannot alternate"
        for b in range(len(strands)):
            for k, (_, x, side) in enumerate(turns[b]):
                if b not in seen and x in over:
                    todo.append((b, k if over[x] == side else k + 1))
                    break
    done = both(*(stroke(line(s, True), width, FLAT) for s in strands))
    for a, h in enumerate(turns):
        for where, x, side in h:
            if over[x] != side:
                continue
            s, i, f = strands[a], int(where), where % 1
            size = len(s)
            here = tuple(s[i][k] + f * (s[(i + 1) % size][k] - s[i][k]) for k in (0, 1))
            reach, ends = width * .5 + gap + 14, []
            for step in (-1, 1):  # the piece of the strand on both sides of the crossing
                pts, last, left, j = [], here, reach, i if step < 0 else i + 1
                while left > 0:
                    p = s[j % size]
                    d = math.dist(last, p)
                    if d >= left:
                        pts.append(tuple(last[k] + (p[k] - last[k]) * left / d for k in (0, 1)))
                        break
                    if d:
                        pts.append(p)
                    left, last, j = left - d, p, j + step
                ends.append(pts)
            piece = line([*reversed(ends[0]), here, *ends[1]])
            done = both(cut(done, stroke(piece, width + 2 * gap, FLAT)), stroke(piece, width, FLAT))
    return done


def ring(x, y, r, a=0, b=360, n=120):
    return [at(a + (b - a) * i / n, r, (x, y)) for i in range(n)]


def triquetra():
    pts = []
    for k in range(3):
        pts += ring(*at(270 + 120 * k, 220, (500, 300)), 220 * 3 ** .5, 180 + 120 * k, 120 * k, 90)
    return weave([pts], 60, 22)


def triskelion():
    arms = []
    for a in (90, 210, 330):
        c = at(a, 215, (500, 330))
        arms.append(stroke(line([at(a + 180 + 630 * i / 200, 215 - 185 * i / 200, c) for i in range(201)]), 54))
    return both(*arms)


def valknut():
    return weave([[at(b, 300, at(a + 19, 150, (500, 300))) for b in (90, 210, 330)] for a in (90, 210, 330)], 50, 18)


def crescent(x, y, r, dx, dy, small):
    return cut(disc(x, y, r), disc(x + dx, y + dy, small))


def trinity():
    corners, mid = [(120, 670), (880, 670), (500, 12)], (500, 450)
    links = " ".join(line(p) for p in [(corners[0], corners[1]), (corners[1], corners[2]), (corners[2], corners[0]), *((c, mid) for c in corners)])
    bands = cut(stroke(links, 104, FLAT), stroke(links, 40, FLAT), *(disc(*c, 120) for c in [*corners, mid]))
    return both(bands, *(stroke(circ(*c, 104), 34) for c in [*corners, mid]))


def thorns():
    waves = [[at(t * 1.5, 300 + s * 42 * math.sin(math.radians(9 * t * 1.5 + 11))) for t in range(240)] for s in (1, -1)]
    spikes = []
    for k in range(18):
        a, out = k * 20 + 9, 1 if k % 2 else -1
        a0, a1, tip = at(a - 4, 300 + out * 36), at(a + 4, 300 + out * 36), at(a + 9, 300 + out * 140)
        spikes.append(fill(line([a0, a1, tip], True)))
    return both(weave(waves, 34, 12), *spikes)


def nails():
    nail = fill("M400 770 L600 770 L585 700 L540 690 L528 100 L500 -40 L472 100 L460 690 L415 700 Z")
    return both(nail, *(move(nail, dx, 0, t, (500, -40), .95) for dx, t in ((-75, 27), (75, -27))))


def inri():
    letters = "M190 230 L190 530 M300 230 L300 530 L460 230 L460 530 M570 230 L570 530 L660 530 C770 530 770 380 660 380 L570 380 M665 380 L750 230 M850 230 L850 530"
    return both(stroke("M60 90 L980 90 L980 670 L60 670 Z", 44, FLAT), stroke(letters, 50, FLAT))


def keys():
    key = both(stroke("M500 180 L500 760", 60, FLAT), stroke(circ(500, 50, 100), 56), disc(500, 180, 48),
               fill("M520 760 L700 760 L700 690 L645 690 L645 640 L700 640 L700 560 L520 560 Z"))
    one, two = move(key, 0, 0, 38, (500, 380), 1, True), move(key, 0, 0, -38, (500, 380))
    shaft = "M500 330 L500 480"
    over = move(stroke(shaft, 104, FLAT), 0, 0, -38, (500, 380))
    return both(cut(one, over), two)


def rose_cross():
    cross = "M500 -60 L500 820 M180 480 L820 480"
    petals = [disc(*at(90 + 72 * k, 92, (500, 480)), 50) for k in range(5)]
    inner = line([(500, -20), (500, 780)]) + line([(220, 480), (780, 480)])
    return both(cut(stroke(cross, 170, FLAT), stroke(inner, 90, FLAT), disc(500, 480, 178)), *petals, disc(500, 480, 30))


def eye():
    tri = [(500, 640), (190, 90), (810, 90)]
    lens = "M320 250 C400 365 600 365 680 250 C600 140 400 140 320 250 Z"
    rays = [stroke(line([at(a, r0, (500, 270)), at(a, r1, (500, 270))]), 34, FLAT)
            for a, r0, r1 in ((90, 450, 560), (60, 390, 520), (120, 390, 520), (32, 350, 480), (148, 350, 480), (4, 370, 480), (176, 370, 480))]
    return both(stroke(line(tri, True), 50, FLAT), stroke(lens, 36), disc(500, 250, 48), *rays)


def monad():
    return both(stroke(circ(500, 440, 160), 54), disc(500, 440, 36), stroke("M330 770 C340 545 660 545 670 770", 54, FLAT),
                stroke("M500 280 L500 20 M350 165 L650 165", 54, FLAT), stroke("M320 -70 C320 50 500 50 500 -70 C500 50 680 50 680 -70", 54, FLAT))


def ouroboros():
    c, r, outer, inner = (500, 370), 330, [], []
    for i in range(161):
        a, w = 112 + 316 * i / 160, 8 + 50 * min(1, (i / 160) ** .6 * 1.05)
        outer.append(at(a, r + w, c))
        inner.append(at(a, r - w, c))
    body = fill(line(outer + inner[::-1], True))
    head = [(66, 56), (72, 82), (80, 92), (88, 82), (97, 62), (104, 50), (106, 30)]
    jaw = [(106, -30), (100, -56), (88, -74), (78, -76), (66, -56)]
    skull = fill(line([at(a, r + w, c) for a, w in head] + [at(96, r, c)] + [at(a, r + w, c) for a, w in jaw], True))
    tail = fill(line([at(a, r + w, c) for a, w in ((98, 7), (112, 9), (112, -9), (98, -7))], True))
    return both(cut(both(body, skull), disc(*at(84, r + 42, c), 17)), tail)


def ouija():
    board = "M90 20 L910 20 C945 20 960 35 960 70 L960 690 C960 725 945 740 910 740 L90 740 C55 740 40 725 40 690 L40 70 C40 35 55 20 90 20 Z"
    dots = [disc(*at(128 - 76 * k / 12, r, (500, -60)), 19) for r in (650, 560) for k in range(13)]
    pointer = cut(fill("M500 460 C450 370 335 300 335 200 C335 110 450 80 500 140 C550 80 665 110 665 200 C665 300 550 370 500 460 Z"), disc(500, 270, 58))
    return both(stroke(board, 44, FLAT), *dots, pointer, disc(140, 640, 38), crescent(860, 640, 42, 24, 10, 36))


def horseshoe():
    shoe = "M300 760 C130 520 130 40 500 40 C870 40 870 520 700 760"
    return cut(stroke(shoe, 130, FLAT), *(disc(x, y, 21) for a in (1, -1) for x, y in ((500 + a * 260, 560), (500 + a * 286, 420), (500 + a * 278, 280), (500 + a * 215, 150))))


def paisley():
    drop = "M690 780 C560 800 440 740 340 600 C200 420 190 60 470 10 C760 -30 860 270 730 440 C640 550 560 620 690 780 Z"
    inner = "M480 560 C330 430 300 160 480 120 C660 90 720 280 620 390 C560 455 500 500 480 560 Z"
    return both(stroke(drop, 48), stroke(inner, 34), disc(500, 260, 62))


def cap():
    crown = "M190 190 C180 480 330 770 580 770 C790 770 890 600 800 520 C740 470 660 520 650 570 C720 460 790 330 800 190 Z"
    band = "M150 60 L850 60 C880 60 880 190 850 190 L150 190 C120 190 120 60 150 60 Z"
    return both(stroke(crown, 48), stroke(band, 48))


def olive():
    stem = lambda t: (180 + 640 * t, 20 + 690 * t - 170 * math.sin(math.pi * t))
    leaf, parts = "M0 0 C60 75 190 80 260 0 C190 -80 60 -75 0 0 Z", [stroke(line([stem(i / 60) for i in range(61)]), 30)]
    slope = lambda t: math.degrees(math.atan2(stem(t + .01)[1] - stem(t)[1], stem(t + .01)[0] - stem(t)[0]))
    for k, t in enumerate((.3, .52, .71, .87)):
        for side in (1, -1):
            parts.append(move(fill(leaf), *stem(t), slope(t) + side * 50, z=.86 - .07 * k))
    for t in (.485, .68):
        a = slope(t) - 90
        parts += [move(fill(circ(0, 0, 28, 36)), *at(a, 66, stem(t))), stroke(line([stem(t), at(a, 40, stem(t))]), 16)]
    parts.append(move(fill(leaf), *stem(1), 45, z=.7))
    return both(*parts)


def banner():
    return both(stroke(circ(500, 380, 400), 56), *(disc(*at(a, 175, (500, 365)), 112) for a in (90, 210, 330)))


def spear():
    p = both(stroke("M500 -150 L500 610", 44, FLAT), cut(fill("M500 930 C400 790 380 710 440 590 L560 590 C620 710 600 790 500 930 Z"), stroke("M500 640 L500 800", 20)),
             stroke("M430 560 L570 560", 40, FLAT))
    return move(p, 0, 0, -45, (500, 380))


def hammer():
    head = "M455 330 L455 280 L150 280 L110 150 L330 60 L500 -50 L670 60 L890 150 L850 280 L545 280 L545 330 Z"
    p = both(fill(head), fill("M452 300 L548 300 L535 620 L465 620 Z"), stroke(circ(500, 690, 78), 46))
    return cut(p, stroke("M205 215 L375 215 M625 215 L795 215 M500 40 L500 200", 22))


SYMBOLS = [
    ("Borromean rings", "three rings that hold together only as three", lambda: weave([ring(*at(a, 150, (500, 340)), 235) for a in (90, 210, 330)], 56, 20)),
    ("Triquetra", "a knot of three arcs, in Celtic, Norse and Christian art", triquetra),
    ("Triskelion", "a triple spiral, as carved at Newgrange in Ireland", triskelion),
    ("Valknut", "three interlocked triangles, on Viking Age picture stones", valknut),
    ("Unicursal hexagram", "a six-pointed star drawn in one line, used in Thelema",
     lambda: weave([[at(a, 430) for a in (90, -30, 150, -90, 30, 210)]], 50, 0)),
    ("Triple moon", "waxing, full and waning moon, for the triple goddess of modern Pagans",
     lambda: both(stroke(circ(500, 380, 165), 54), crescent(120, 380, 192, -90, 0, 180), crescent(880, 380, 192, 90, 0, 180))),
    ("Shield of the Trinity", "the Christian diagram of Father, Son and Holy Spirit, without its words", trinity),
    ("Crown of thorns", "Christian, for the Passion", thorns),
    ("Three nails", "Christian, for the Crucifixion", nails),
    ("INRI", "Christian, the Latin initials on the board above the cross", inri),
    ("Keys of heaven", "the crossed keys of Saint Peter", keys),
    ("Rose cross", "a cross with a rose, for the Rosicrucians", rose_cross),
    ("All-seeing eye", "an eye in a triangle with rays, for divine providence", eye),
    ("Monas Hieroglyphica", "John Dee's sign of 1564, joining moon, sun, cross and Aries", monad),
    ("Ouroboros", "a serpent that eats its tail, from ancient Egypt and Greek alchemy", ouroboros),
    ("Ouija board", "a talking board with its pointer, from 1890s America", ouija),
    ("Horseshoe", "for luck", horseshoe),
    ("Jumis", "crossed ears of grain, a Latvian sign of the harvest",
     lambda: both(stroke("M250 0 L700 450 L880 270", 110, FLAT), stroke("M750 0 L300 450 L120 270", 110, FLAT))),
    ("Paisley", "the boteh, a curved drop from Persian and Kashmiri textiles", paisley),
    ("Phrygian cap", "the cap of liberty", cap),
    ("Olive branch", "for peace", olive),
    ("Tuning fork", "for music and tuning", lambda: both(stroke("M345 800 L345 400 C345 190 655 190 655 400 L655 800", 84, FLAT), stroke("M500 250 L500 -30", 76, FLAT), disc(500, -30, 62))),
    ("Banner of Peace", "three spheres in a circle, from Nicholas Roerich's pact to protect culture", banner),
    ("Gungnir", "Odin's spear", spear),
    ("Horned God", "a disc with horns, for the horned god of modern Pagans",
     lambda: both(stroke(circ(500, 240, 235), 58), stroke("M190 760 C190 390 810 390 810 760", 62, FLAT))),
    ("Mjölnir", "Thor's hammer, as worn as a pendant in the Viking Age", hammer),
]


if __name__ == "__main__":
    (HERE / "glyphs").mkdir(exist_ok=True)
    for k, d in G.items():
        p = both(stroke(d), *(disc(*c) for c in DOTS.get(k, [])))
        x0, y0, x1, _ = p.bounds
        width, dx, dy = round(x1 - x0 + 110), 55 - x0, 0
        if k < 0x4A:  # digits line up in columns
            width, dx = 660, 330 - (x0 + x1) / 2
        if 0x69 <= k <= 0x6D:  # marks sit above the letters
            dy = 480 - y0
        (HERE / f"glyphs/{0x10D00 + k:X}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 1000"><path d="{outline(p, (1, 0, 0, -1, dx, 880 - dy))}"/></svg>\n', "utf-8")
    lines = ["symbol\tmeaning\twidth\toutline"]
    from hobo import HOBO
    from pahlavi import PAHLAVI
    from signs import KNIT, LATE, SIGNS
    for name, meaning, draw in SYMBOLS + SIGNS + LATE + PAHLAVI + HOBO + KNIT:
        if (name, meaning, draw) == LATE[0]:
            lines += (HERE / "parks.tsv").read_text("utf-8").splitlines()  # from parks.py. New symbols go at the very end, so that no code changes
        if name == PAHLAVI[0][0]:
            lines += (HERE / "munjado.tsv").read_text("utf-8").splitlines()  # from munjado.py
        if name == HOBO[0][0]:
            lines += (HERE / "transport.tsv").read_text("utf-8").splitlines()  # from transport.py
        p = draw()
        x0, y0, x1, y1 = p.bounds
        width = round(x1 - x0 + 100)
        lines.append(f"{name}\t{meaning}\t{width}\t{outline(p, (1, 0, 0, 1, 50 - x0, 0))}")
        print(f"{name}: {width} wide, {y0:.0f} to {y1:.0f}")
    for more in ("staves", "heraldry", "adinkra", "transport2", "adinkra2"):  # from staves.py, heraldry.py, adinkra.py, transport.py and adinkra_chart.py. New lists go at the end
        lines += (HERE / f"{more}.tsv").read_text("utf-8").splitlines()
    (HERE / "symbols.tsv").write_text("\n".join(lines) + "\n", "utf-8")
    print(len(G), "Garay characters,", len(lines) - 1, "symbols")
