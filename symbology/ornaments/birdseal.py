"""Chinese bird script: seal characters whose strokes end in birds, as on the swords of Yue and Wu around 500 BC."""
import math
from kit import *
from carve import polys


def small_bird(x, y, s, side=1):
    """A bird that stands on the end of a stroke at x, y and looks to one side. s is the width of the stroke."""
    f = lambda *q: " ".join(f"{x + side * u * s:.1f} {y + v * s:.1f}" for u, v in q)
    e = lambda u, v, r: disc(x + side * u * s, y + v * s, r * s)
    neck = fill(f"M{f((-.5, -.3))} C{f((-.55, .8), (-.75, 1.3), (-.3, 2.0))} C{f((0, 2.5), (.7, 2.55), (1.05, 2.1))} C{f((1.5, 2.05), (2.0, 1.8), (2.3, 1.25))} C{f((1.8, 1.45), (1.4, 1.45), (1.0, 1.4))} C{f((.6, 1.3), (.45, .9), (.5, -.3))} Z")
    crest = both(pen(f"M{f((-.1, 2.1))} C{f((-.3, 2.7), (-.9, 2.9), (-1.35, 2.55))}", .3 * s), e(-1.35, 2.5, .28))
    return cut(both(neck, crest), cut(e(.5, 1.88, .3), e(.5, 1.88, .13)))


def tail(x, y, s, side=1):
    """A tail that curls away under the end of a stroke."""
    f = lambda *q: " ".join(f"{x + side * u * s:.1f} {y + v * s:.1f}" for u, v in q)
    return both(fill(f"M{f((-.5, .3))} C{f((-.5, -.6), (-.2, -1.3), (.7, -1.5))} C{f((1.3, -1.6), (1.7, -1.2), (1.6, -.75))} C{f((1.3, -1.1), (.9, -1.1), (.65, -.8))} C{f((.45, -.5), (.5, 0), (.5, .3))} Z"))


def ends(p, s):
    """The free ends of strokes: where the outline turns back within the width of a stroke. Gives each point and the way it faces."""
    out = []
    for ring in polys(p, 5):
        pts, left = [], 0
        for q, r in zip(ring, ring[1:]):  # points 6 apart along the outline
            d = math.dist(q, r)
            while left < d:
                pts.append((q[0] + (r[0] - q[0]) * left / d, q[1] + (r[1] - q[1]) * left / d))
                left += 6
            left -= d
        n, k = len(pts), max(2, round(s * 1.15 / 6))
        if n < 6 * k:
            continue
        way = lambda i: math.atan2(pts[(i + 3) % n][1] - pts[(i - 3) % n][1], pts[(i + 3) % n][0] - pts[(i - 3) % n][0])
        turn = []
        for i in range(n):
            a, b = pts[(i - k) % n], pts[(i + k) % n]
            back = math.cos(way(i - k) - way(i + k))
            turn.append((back, math.dist(a, b)))
        i = 0
        good = [t < -.8 and d < s * 1.35 for t, d in turn]
        start = next((i for i in range(n) if not good[i]), 0)
        run = []
        for j in range(start, start + n + 1):
            if good[j % n]:
                run.append(j % n)
            elif run:
                m = run[len(run) // 2]
                a, b, c = pts[(m - k) % n], pts[(m + k) % n], pts[m]
                mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                d = math.dist(mid, c)
                if d > s * .4:
                    e = (c[0] + (mid[0] - c[0]) / d * s * .5, c[1] + (mid[1] - c[1]) / d * s * .5)
                    if abs(inside(p, disc(*e, s * .15)).area) > 1:  # an end of ink, not the end of a gap
                        out.append((*e, math.atan2(c[1] - mid[1], c[0] - mid[0])))
                run = []
    return out


def spin(p, x, y, a):
    from fontTools.pens.transformPen import TransformPen
    c, s, q = math.cos(a), math.sin(a), Path()
    p.draw(TransformPen(q.getPen(), (c, s, -s, c, x - c * x + s * y, y - s * x - c * y)))
    q.fillType = FillType.EVEN_ODD
    return q


def birds(p, s, most=4):
    """Where birds and tails go: kind, side, place, size and lean."""
    x0, y0, x1, y1 = p.bounds
    middle, placed, where, count = (x0 + x1) / 2, [], [], [0, 0]
    todo = sorted(ends(p, s), key=lambda t: (-math.sin(t[2]) - (t[1] - y0) / (y1 - y0)))
    for x, y, a in todo:
        foot = math.sin(a) < -.45
        if count[foot] >= most:
            continue
        first = 1 if x >= middle else -1
        lean = 0 if foot else max(-.45, min(.45, (a - math.pi / 2 + math.pi) % (2 * math.pi) - math.pi)) if math.sin(a) > .3 else 0
        for side in (first, -first):
            q = tail(x, y, s, side) if foot else spin(small_bird(x, y, s * 1.12, side), x, y, lean)
            base = disc(x, y, s * 1.0)
            if abs(inside(cut(q, base), p).area) > s * s * .05:
                continue
            wide = halo(q, s * .5)
            if abs(inside(cut(wide, disc(x, y, s * 1.5)), p).area) > s * s * .3 or any(abs(inside(wide, o).area) > 1 for o in placed):
                continue
            placed.append(q)
            where.append(("T" if foot else "B", side, x, y, s if foot else s * 1.12, lean))
            count[foot] += 1
            break
    return where
