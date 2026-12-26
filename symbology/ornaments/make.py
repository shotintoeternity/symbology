"""Draw the ornamental styles into <style>.tsv, one glyph per line: name or code, width, outline. Needs skia-pathops and numpy.

  make.py [style ...]
build.py puts the outlines into a copy of a plain font, so the letters keep their joining and stacking rules."""
import pathlib, sys, unicodedata
from concurrent.futures import ProcessPoolExecutor
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from weather import turn_holes

SOURCES = HERE.parent.parent / "sources/symbology"


def line(name, p, width):
    pen = SVGPathPen(None, ntos=lambda v: str(round(v)))
    turn_holes(p, pen)  # so that every renderer sees the holes
    return f"{name}\t{round(width)}\t{pen.getCommands()}"


def armenian():
    from armenian import ARM
    return [line(f"{c:04X}", p, w) for c, (p, w) in sorted(ARM.items())]


def georgian():
    from georgian import GEO
    return [line(f"{c:04X}", p, w) for c, (p, w) in sorted(GEO.items())]


def flames(job):
    from carve import carve, crown, glyph
    file, names, crowned = job
    font = TTFont(SOURCES / file)
    shapes, out = font.getGlyphSet(), []
    for g in names:
        p = glyph(shapes, g)
        if not any(True for _ in p.segments):
            continue
        q, n = carve(p)
        if n:
            out.append(line(g, q, font["hmtx"][g][0]))
        if g in crowned:
            out.append(line(g + ".crown", crown(q), font["hmtx"][g][0]))
    return out


def khmer():
    font = TTFont(SOURCES / "KhmerMoul.ttf")
    cmap = font.getBestCmap()
    latin = {g for c, g in cmap.items() if c < 0x1780}
    names = [g for g in font.getGlyphOrder() if g not in latin and g != ".notdef"]
    crowned = {cmap[c] for c in range(0x1780, 0x17B4) if c in cmap}
    with ProcessPoolExecutor(6) as pool:
        return [x for part in pool.map(flames, [("KhmerMoul.ttf", names[i::12], crowned) for i in range(12)]) for x in part]


def added(job):
    """One ornament for each letter of a font."""
    import letters
    kind, names = job
    font = TTFont(BASES[kind])
    shapes, best, out = font.getGlyphSet(), font.getBestCmap(), []
    of = {g: chr(c) for c, g in best.items()}
    names_of = {g: g.replace('uni0627', 'alef').replace('uni0644', 'lam') for g in font.getGlyphOrder()}
    for g in names:
        p, width = letters.glyph(shapes, g), font["hmtx"][g][0]
        if not any(True for _ in p.segments):
            continue
        if kind == "insular":
            q = letters.insular(p)
            q, width = letters.shift(q, 70), width + 140
        elif kind == "floriated":
            q = letters.floriated(p, names_of.get(g, g))
        else:
            q = letters.crowned(p, of[g])
        if q:
            out.append(line(g, q, width))
    return out


BUILT = HERE.parent.parent / "dist/symbology"
BASES = {"insular": SOURCES / "LatinUncial.ttf", "floriated": BUILT / "SymbologyArabicKufi-Regular.ttf", "crowned": BUILT / "SymbologyHebrewBook-Regular.ttf"}


def spread(kind, wanted):
    font = TTFont(BASES[kind])
    names = wanted(font)
    with ProcessPoolExecutor(6) as pool:
        return [x for part in pool.map(added, [(kind, names[i::12]) for i in range(12)]) for x in part]


def insular():
    return spread("insular", lambda f: [g for c, g in f.getBestCmap().items() if unicodedata.category(chr(c)) in ("Lu", "Ll", "Nd")])


def floriated():
    latin = lambda f: {g for c, g in f.getBestCmap().items() if c < 0x600}
    return spread("floriated", lambda f: [g for g in f.getGlyphOrder() if g not in latin(f) and g != ".notdef" and f["hmtx"][g][0]])


def crowned():
    return spread("crowned", lambda f: [f.getBestCmap()[ord(c)] for c in "שעטנןזגצץבדקחיה"])


def beast(c):
    from slavic import make
    p, w = make(c)
    return line(f"{ord(c):04X}", p, w)


def beasts():
    from slavic import SLAV
    with ProcessPoolExecutor(6) as pool:
        return list(pool.map(beast, SLAV))


def perched(names):
    from birdseal import birds
    from carve import field, glyph
    font = TTFont(HERE.parent.parent / "sources/extra/Sealie-Regular.ttf")
    shapes, best, out = font.getGlyphSet(), font.getBestCmap(), []
    for g in (best[int(n, 16)] for n in names):
        p = glyph(shapes, g)
        where = birds(p, min(60, field(p, 8)[2].max() * 2))
        if where:
            out.append(g + "\t" + "\t".join(f"{kind}{'R' if side > 0 else 'L'} {x:.0f} {y:.0f} {s:.1f} {lean:.2f}" for kind, side, x, y, s, lean in where))
    return out


def bird_seal():
    """The seal forms of the characters that children learn in Hong Kong (kGradeLevel in Unihan)."""
    names = (HERE / "bird-characters.txt").read_text().split()
    from birdseal import small_bird, tail
    parts = [line(kind + ("R" if side > 0 else "L"), draw(0, 0, 100, side), 0) for kind, draw in (("B", small_bird), ("T", tail)) for side in (1, -1)]
    with ProcessPoolExecutor(6) as pool:
        return parts + [x for part in pool.map(perched, [names[i::24] for i in range(24)]) for x in part]


ALL = {"CyrillicBeasts": beasts, "ChineseBird": bird_seal, "LatinInsular": insular, "ArabicFloriated": floriated, "HebrewCrowned": crowned, "ArmenianBirds": armenian, "GeorgianVines": georgian, "KhmerFlame": khmer}
if __name__ == "__main__":
    for style in sys.argv[1:] or ALL:
        rows = ALL[style]()
        (HERE / f"{style}.tsv").write_text("\n".join(rows) + "\n", "utf-8")
        print(style, len(rows), "glyphs")
