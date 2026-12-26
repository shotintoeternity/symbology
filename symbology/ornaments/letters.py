"""Ornament that a program adds to the letters of a plain font: dots and knots (Latin), leaves (Arabic), crowns (Hebrew)."""
import math, re
from carve import carve_with, field, glyph, polys
from kit import *


def shift(p, dx):
    from fontTools.pens.transformPen import TransformPen
    q = Path()
    p.draw(TransformPen(q.getPen(), (1, 0, 0, 1, dx, 0)))
    q.fillType = FillType.EVEN_ODD
    return q


def knot(x, y, a, d, i):
    """A white loop with a dark almond in it; in a row they read as a twisted cord."""
    l, w = d * 1.25, d * .62
    at = lambda s: leaf(x - math.cos(a) * l * s, y - math.sin(a) * l * s, a, l * 2 * s, w * 2.3 * s)
    return cut(at(1), at(.62)) if d > 75 else at(.72)


def insular(p):
    """Rows of dots round the letter, and a cord down its strokes, like the initials of Irish and Northumbrian gospel books."""
    q = Path()
    p.draw(q.getPen())
    q.stroke(2 * 92, LineCap.ROUND_CAP, LineJoin.ROUND_JOIN, 4)
    q.convertConicsToQuads()
    q.fillType = FillType.WINDING
    dots = []
    for line_ in polys(both(flat(q), p), 6):
        length = sum(math.dist(a, b) for a, b in zip(line_, line_[1:]))
        n = max(1, round(length / 66))
        step, gone, k = length / n, 0, 0
        for a, b in zip(line_, line_[1:]):
            if gone >= k * step and k < n:
                dots.append(disc(*a, 19))
                k += 1
            gone += math.dist(a, b)
    return both(carve_with(p, knot, most=150)[0], *dots)


def tops(p, g=12, low=430):
    """The ends of upright strokes: middle, height and width."""
    X, Y, D, N = field(p, g)
    ins, out = D > 0, []
    for j in range(len(Y) - 1, 0, -1):
        i = 0
        while i < len(X):
            if ins[j, i]:
                k = i
                while k < len(X) and ins[j, k]:
                    k += 1
                if Y[j] > low and (j + 1 >= len(Y) or not ins[j + 1, i:k].any()):
                    out.append(((X[i] + X[k - 1]) / 2, Y[j], (k - i) * g, X[i], j, (i + k) // 2))
                i = k
            i += 1
    return out, ins, X, Y, g


def floriated(p, name=""):
    """Stems that end in leaves, after floriated Kufic. Alef leans right and lam left, so that the two do not meet."""
    sides = (1,) if re.match("alef", name) else (-1,) if re.match("lam(?!.*alef)", name) else (-1, 1)
    found, ins, X, Y, g = tops(p)
    add = []
    for x, y, w, x0, j, i in found:
        deep = j - int(190 / g)
        if deep < 0 or not all(ins[k, max(0, i - 1):i + 2].any() for k in range(deep, j)) or ins[j + 2:, max(0, i - 6):i + 7].any():
            continue
        wide = ins[j - 5, max(0, i - 14):i + 15].sum() * g
        if wide > 190:
            continue
        r = 108
        for s in sides:
            f = lambda *q: " ".join(f"{x + s * u * r:.1f} {y - 18 + v * r:.1f}" for u, v in q)
            half = fill(f"M{f((-.12, -.1))} C{f((-.1, .5), (.25, .95), (.75, 1.05))} C{f((1.15, 1.1), (1.5, .85), (1.42, .48))} C{f((1.36, .2), (1.0, .2), (.98, .46))} C{f((.72, .5), (.42, .2), (.36, -.1))} Z")
            add.append(cut(half, pen(f"M{f((.16, .2))} C{f((.3, .55), (.6, .75), (.95, .78))}", 11)))
        add.append(leaf(x, y + r * .2, math.pi / 2, r * 1.5, r * .62))
    return both(p, *add) if add else None


THREE, ONE = "שעטנןזגצץ", "בדקחיה"


def crowned(p, letter):
    """The tagin that scribes put on the letters of a Torah scroll: three on seven letters, one on six."""
    found = tops(p, low=300)[0]
    high = max(y for _, y, *_ in found)
    x0, w = min((x0, w) for x, y, w, x0, *_ in found if y > high - 60)
    top, x = high - 6, x0 + min(w / 2, 62)
    add = []
    for dx, h in ((-34, 120), (0, 150), (34, 120)) if letter in THREE else ((0, 135),):
        tx = x + dx * 1.35
        add += [pen(f"M{x + dx * .8:.1f} {top - 14} L{tx:.1f} {top + h}", 9), leaf(tx, top + h - 26, math.pi / 2, 58, 34)]
    return both(p, *add)
