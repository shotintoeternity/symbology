"""Capitals of braided straps with beasts' heads, after the initials in Slavic books of the 13th and 14th centuries."""
import math
from kit import *

WIDE, REACH, GAP = 27, 31, 9


def beast(x, y, a, up=1, z=1.0):
    """A head that looks along the angle a, with a leaf for a tongue. up says on which side its ear is."""
    c, s = math.cos(a) * z, math.sin(a) * z
    f = lambda *q: " ".join(f"{x + u * c - v * up * s:.1f} {y + u * s + v * up * c:.1f}" for u, v in q)
    skull = fill(f"M{f((-34, 30))} C{f((0, 58), (44, 62), (74, 42))} C{f((104, 34), (136, 50), (156, 32))} C{f((168, 16), (152, 6), (134, 9))} L{f((88, 0))} L{f((134, -16))} C{f((140, -34), (118, -44), (96, -40))} C{f((60, -40), (30, -52), (-34, -30))} Z")
    e = lambda u, v: (x + u * c - v * up * s, y + u * s + v * up * c)
    ear = leaf(*e(6, 34), a + up * math.radians(128), 92 * z, 44 * z)
    tongue = both(pen(f"M{f((92, -2))} C{f((150, 0), (170, -8), (186, -34))}", 12 * z), *(leaf(*e(184, -30), a + up * math.radians(g), l * z, 26 * z) for g, l in ((-125, 52), (-75, 62), (-25, 52))))
    return cut(both(skull, ear, tongue), cut(disc(*e(46, 22), 15 * z), disc(*e(46, 22), 6.5 * z)), leaf(*e(-4, 48), a + up * math.radians(128), 50 * z, 15 * z))


def sprig(x, y, a, z=1.0):
    c, s = math.cos(a), math.sin(a)
    p = both(*(leaf(x - c * 8, y - s * 8, a + math.radians(g), l * z, w * z) for g, l, w in ((-62, 84, 40), (62, 84, 40), (0, 104, 46))))
    return cut(p, *(leaf(x + math.cos(a + math.radians(g)) * 24 * z, y + math.sin(a + math.radians(g)) * 24 * z, a + math.radians(g), l * z, 12 * z) for g, l in ((-62, 42), (62, 42), (0, 56))))


def strap(d, start=None, end=None, up=1):
    """Two straps that twist round each other along a line."""
    sp = Spine(d)
    n = max(2, round(sp.L / 104))
    h = sp.L / n
    way = lambda side, a, b, m=26: "M" + " L".join("{:.1f} {:.1f}".format(*sp.at(a + (b - a) * i / m, side * REACH * math.sin(math.pi * (a + (b - a) * i / m) / h))[:2]) for i in range(m + 1))
    p = both(pen(way(1, 0, sp.L, n * 16), WIDE), pen(way(-1, 0, sp.L, n * 16), WIDE))
    for k in range(1, n):
        side = 1 if k % 2 else -1
        a, b = k * h - h * .3, k * h + h * .3
        p = both(cut(p, pen(way(side, a, b), WIDE + 2 * GAP, LineCap.BUTT_CAP)), pen(way(side, a - 6, b + 6), WIDE))
    for k in range(n):  # a pearl in each eye of the braid
        p = both(p, disc(*sp.at((k + .5) * h)[:2], 8))
    for cap, u, turn in ((start, 0, math.pi), (end, sp.L, 0)):
        x, y, a = sp.at(u)
        a += turn
        if cap == "head":
            p = both(p, beast(x, y, a, up * (-1 if turn else 1)))
        elif cap == "leaf":
            p = both(p, sprig(x, y, a))
        else:
            p = both(p, disc(x, y, WIDE * .95))
    return p


def letter(*straps):
    """Later straps pass over the earlier ones."""
    out = Path()
    out.fillType = FillType.EVEN_ODD
    for s in straps:
        q = strap(*s) if isinstance(s, tuple) else strap(s)
        out = over(out, q, 12)
    x0, _, x1, _ = out.bounds
    from letters import shift
    return shift(out, 45 - x0), x1 - x0 + 90


H, L = "head", "leaf"
stem = lambda x, a=L, b=L: (f"M{x} 640 L{x} 60", a, b)
bowl = lambda x, y0, y1, w=250, end=None: f"M{x} {y1} C{x + w * 1.25} {y1 + 20} {x + w * 1.25} {y0 - 20} {x} {y0}"
RING = "M260 660 C-40 660 -40 40 260 40 C560 40 560 660 260 660"
SLAV = {
    "А": [("M250 640 L60 40", None, L), ("M130 260 L340 260",), ("M250 640 L420 40", H, L, -1)],
    "Б": [stem(100, None), ("M100 660 L330 660", None, H), (bowl(100, 60, 380), None, None)],
    "В": [stem(100, None, None), (bowl(100, 350, 660, 200), None, None), (bowl(100, 40, 350, 260), None, None)],
    "Г": [stem(100, None), ("M100 660 L330 660", None, H)],
    "Д": [("M250 660 L90 130", H, None, 1), ("M250 660 L410 130",), ("M20 20 L20 120 L480 120 L480 20", L, L)],
    "Е": [("M100 350 L300 350", None, L), ("M340 640 C-20 740 -20 -40 340 60", H, L, -1)],
    "Ж": [("M60 640 C180 420 180 280 60 60", H, L, -1), ("M520 640 C400 420 400 280 520 60", H, L), stem(290)],
    "З": [("M60 600 C200 740 400 560 200 370 C480 330 340 -60 60 90", H, L, 1)],
    "И": [stem(90), ("M90 200 L400 500",), stem(400, H, L)],
    "Й": [stem(90), ("M90 200 L400 500",), stem(400), ("M130 800 C190 740 300 740 360 800", L, L)],
    "К": [stem(100), ("M130 350 C240 400 330 500 370 640", None, H, -1), ("M130 350 C260 300 340 180 400 50", None, L)],
    "Л": [("M250 640 L60 40", None, L), ("M250 640 L420 40", H, L, -1)],
    "М": [stem(80), ("M80 640 L280 220 L480 640",), stem(480)],
    "Н": [("M90 350 L400 350",), stem(90, H, L), stem(400)],
    "О": [(RING, None, None)],
    "П": [("M90 660 L410 660", L, L), stem(140, None), stem(360, None)],
    "Р": [stem(100, None), (bowl(100, 330, 660), None, H, 1)],
    "С": [("M370 600 C-60 800 -60 -100 370 100", H, L, -1)],
    "Т": [stem(270, None), ("M70 660 L470 660", H, H, 1)],
    "У": [("M60 640 C90 420 200 330 330 380", L, None), ("M390 640 C370 300 260 60 60 60", H, L, -1)],
    "Ф": [(RING.replace("660", "560").replace(" 40 ", " 160 ").replace("40 260", "40 260"), None, None), ("M260 700 L260 -20", L, L)],
    "Х": [("M60 640 L420 60", L, L), ("M420 640 L60 60", H, L, -1)],
    "Ц": [stem(90, L, None), stem(370, L, None), ("M90 60 L470 60 L470 -90", None, L)],
    "Ч": [("M90 640 C90 340 200 300 370 360", H, None, -1), stem(370)],
    "Ш": [("M80 60 L560 60",), stem(80, L, None), stem(320, H, None), stem(560, L, None)],
    "Щ": [("M80 60 L640 60 L640 -90", None, L), stem(80, L, None), stem(320, H, None), stem(560, L, None)],
    "Ъ": [("M180 660 L30 660", None, H, -1), stem(180, None, None), (bowl(180, 40, 350), None, None)],
    "Ы": [stem(100, L, None), (bowl(100, 40, 350, 190), None, None), stem(420, H, L)],
    "Ь": [stem(100, H, None), (bowl(100, 40, 350), None, None)],
    "Э": [("M160 350 L380 350", L, None), ("M70 640 C430 740 430 -40 70 60", H, L)],
    "Ю": [("M90 350 L260 350",), stem(90), ("M430 660 C200 660 200 40 430 40 C660 40 660 660 430 660", None, None)],
    "Я": [stem(380, None), ("M380 660 C70 680 70 310 380 330", None, None), ("M300 330 L90 60", None, H, -1)],
    "І": [stem(100, H, L)],
    "Ѣ": [("M20 520 L330 520", L, L), stem(170, H, None), (bowl(170, 40, 330), None, None)],
    "Ѧ": [("M270 640 L60 40", None, L), ("M140 270 L400 270",), ("M270 270 L270 40", None, L), ("M270 640 L480 40", H, L, -1)],
    "Ѫ": [("M80 650 L460 650 L270 390 L80 650",), ("M270 390 L70 40", None, L), ("M270 390 L470 40", None, L), ("M270 390 L270 40", None, H)],
    "Ѡ": [("M90 640 C-40 -40 290 -60 300 340 C310 -60 640 -40 510 640", H, H, 1)],
    "Ѳ": [("M40 350 L480 350",), (RING, None, None)],
    "Ѵ": [("M60 640 L250 60", L, None), ("M250 60 C330 340 340 640 470 640", None, H)],
}


def make(c):
    out, w = letter(*SLAV[c])
    return out, w
