"""Write fonts/browse.html, a page that shows every glyph in the font, and pack the file for the Releases page. Run it after build.py.

The page uses the font files in dist/symbology if you have built them, and the installed font if not.
"""
import importlib.util, json, pathlib, re, sys, zipfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import sources as src
from fontTools.ttLib import TTFont

spec = importlib.util.spec_from_file_location("symbology_build", HERE / "build.py")  # scripts/ has a build.py too
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)
OUT, PAGE = HERE.parent / "dist/symbology", HERE.parent / "fonts/browse.html"


def spans(cps):
    out = []
    for c in sorted(cps):
        if out and c == out[-1][1] + 1:
            out[-1][1] = c
        else:
            out.append([c, c])
    return out


names, first = {}, None
kinds = src.categories()
every = {c for c, k in kinds.items() if k not in ("Co", "Cs", "Cc")}
ranges = []
for line in open(src.UCD / "UnicodeData.txt", encoding="utf-8"):
    code, name = line.split(";")[:2]
    if name.endswith("First>"):
        first = int(code, 16)
    elif name.endswith("Last>"):
        ranges.append([first, int(code, 16), name[1:-7]])
    elif int(code, 16) in every:
        names[int(code, 16)] = name

groups = [["Unicode", block, "Symbology", spans(mine)] for r, block in src.rows("Blocks.txt") if (mine := [c for c in r if c in every])]
sets = {}
for line in (OUT / "extra-codes.tsv").read_text("utf-8").splitlines()[1:]:
    old, unique, kind, name = line.split("\t")
    sets.setdefault(kind, []).append(int(unique, 16))
    names[int(unique, 16)] = name or f"{kind} {old}"
groups += [["Extra sets", kind, "Symbology", spans(cps)] for kind, cps in sets.items()]
# Each style starts with its own script, not with the Latin letters many of them also have.
for family, file in re.findall(r'font-family:"(Symbology [^"]+)";src:url\("([^"]+)"\)', (OUT / "symbology.css").read_text("utf-8")):
    cmap = TTFont(OUT / file, lazy=True).getBestCmap()
    groups.append(["Styles", family.removeprefix("Symbology "), family,
                   sorted(spans(c for c in cmap if c in every), key=lambda r: (r[0] < 0x250) != family.startswith("Symbology Latin") and r[0] < 0x2000)])

data = json.dumps({"groups": groups, "names": names, "ranges": ranges, "blank": spans(build.every() - build.shaped())}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
css = re.sub(r'src:url\("(.+?)\.([ot]tf)"\)', r'src:url("../dist/symbology/\1.\2"),local("\1")', (OUT / "symbology.css").read_text("utf-8"))
PAGE.write_text((HERE / "browse.html").read_text("utf-8").replace("/*DATA*/null", data).replace("/*FONTS*/", css), "utf-8")
count = {k: sum(b - a + 1 for kind, _, _, r in groups if kind == k for a, b in r) for k in ("Unicode", "Extra sets", "Styles")}
blank = build.every() - build.shaped()
print(count, len(blank), "invisible,", f"{PAGE.stat().st_size / 1e6:.1f} MB")
# The font is too large for the repository. This zip goes on the Releases page and carries the license notices with the font.
pack = OUT / f"{build.NAME}-{build.VERSION}.zip"
with zipfile.ZipFile(pack, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for file in (OUT / f"{build.NAME}.ttc", OUT / "LICENSE.txt", OUT / "extra-codes.tsv", PAGE):
        z.write(file, file.name)
print(pack.name, f"{pack.stat().st_size / 1e6:.0f} MB")
