"""Check the finished Symbology font: symbology.py [Symbology.ttc]. Run it after symbology/build.py."""
import importlib.util, io, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import sources as src
import uharfbuzz as hb
from fontTools.ttLib import TTCollection, TTFont

spec = importlib.util.spec_from_file_location("symbology_build", ROOT / "symbology/build.py")  # scripts/ has a build.py too
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)
FILE = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "dist/symbology/Symbology.ttc"
fonts = [TTFont(FILE, fontNumber=i, lazy=True) for i in range(len(TTCollection(FILE, lazy=True).fonts))]
name = lambda f, i=1: f["name"].getDebugName(i) or ""
maps = {name(f): set(f.getBestCmap()) for f in fonts}
styles = {f"{build.NAME} {script} {style}" for script, style, _, _ in build.STYLES}
sets = {f"{build.NAME} {n}" for n, _ in build.SETS}
plain = [n for n in maps if n not in styles | sets]
failed = 0


def check(text, ok, note=""):
    global failed
    failed += not ok
    print("ok  " if ok else "FAIL", text, "" if ok else note)


mapped = set().union(*(maps[n] for n in plain))
check(f"every character has a place ({len(build.every()):,})", build.every() <= mapped, [f"{c:04X}" for c in sorted(build.every() - mapped)[:9]])
check("the fonts inside are the ones listed", len(maps) == len(fonts) and styles | sets <= set(maps), sorted((styles | sets) - set(maps)))
check("all carry Symbology's name and version", all(name(f).startswith(build.NAME) and name(f, 5) == f"Version {build.VERSION}" for f in fonts))
check("no marks from Lookalike", not any(g.startswith("spoof.") for f in fonts for g in f.getGlyphOrder()))
check("every font has a copyright line", all(name(f, 0) and not name(f, 0).lower().endswith((".ttf", ".otf")) for f in fonts))
high = [c for n in sets for c in maps[n] if c >= 0xF0000]
check("no two extra sets share a code above F0000", len(high) == len(set(high)), len(high) - len(set(high)))

data = io.BytesIO()
fonts[0].save(data)
main, order = hb.Font(hb.Face(data.getvalue())), fonts[0].getGlyphOrder()


def shape(text):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(main, buf)
    names = [order[i.codepoint] for i in buf.glyph_infos]
    return names[::-1] if buf.direction == "rtl" else names  # in reading order


broken = lambda names: ".notdef" in names or "uni25CC" in names
crowns = {c: shape(chr(c) + "\u0633") for c in build.CROWNS}
check("Arabic crown letters join the next letter", all(not broken(g) and g[0].endswith(".init") and g[1].endswith(".fina") for g in crowns.values()), crowns)
alone = {c: shape(chr(c)) for c in build.CROWNS}
check("and keep their own shape when alone", all(g == [f"drawn.u{c:04X}"] for c, g in alone.items()), alone)
check("Arabic itself still joins", [g.rsplit(".", 1)[-1] for g in shape("\u0633\u0633\u0633")] == ["init", "medi", "fina"], shape("\u0633\u0633\u0633"))
# HarfBuzz does not know this letter of Unicode 18 yet and puts a dotted circle before its vowel signs. No font can prevent that.
bengali = {sign: shape("\U00011DF1" + sign) for sign in "\u09BE\u09BF\u09C0\u09C1\u09C7"}
check("Bengali 11DF1 is in the font with the vowel signs", not any(".notdef" in g for g in bengali.values()), bengali)
print("note", "HarfBuzz joins them" if not any(map(broken, bengali.values())) else "HarfBuzz does not join them yet")
syriac = {c: shape("\u0712" + chr(c)) for c in build.JOIN if 0x860 <= c <= 0x86A}
check("Syriac letters for Malayalam join", all(not broken(g) and g[1].endswith(".fina") for g in syriac.values()), syriac)

best, busy = fonts[0].getBestCmap(), build.ruled(fonts[0])
check("the build refuses drawings of letters that need rules", all(best[c] in busy for c in (0x628, 0x41, 0x915, 0x1780)), [hex(c) for c in (0x628, 0x41, 0x915, 0x1780) if best[c] not in busy])
check("but not of all characters", best[0x20AC] not in busy)
license = (ROOT / "fonts/LICENSE.txt").read_text("utf-8")
check("the license file holds every notice", all(n in license for n in build.notices().values()), [n for n in build.notices().values() if n not in license][:5])
sys.exit(1 if failed else 0)
