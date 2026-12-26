"""Build one font collection that has every character in Unicode, and sets of symbols from outside it.

  build.py            fetch the extra sources, build all parts, fill the gaps, pack the collection
  build.py finish     only redo the gap file, the collection and the reports (after drawing a glyph)

A font holds at most 65,535 glyphs and Unicode has more than 170,000 characters, so the
result is a collection: one .ttc file with several fonts in it. symbology.css joins the same
parts under one font name for web pages.

To replace a glyph, draw symbology/glyphs/<code point>.svg, such as 10D40.svg, and run
"build.py finish". The viewBox is the glyph's space: 1000 units tall, baseline at y = 880.
"""
import collections, functools, hashlib, json, pathlib, shutil, sys, time, zipfile
from concurrent.futures import ProcessPoolExecutor, as_completed
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import build_family as bf, sources as src
import uharfbuzz as hb
from build_text import fix_mark_classes, set_names as named
from build import rect
from get_sources import fetch
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib import SVGPath
from fontTools.ttLib import TTCollection, TTFont

NAME = "Symbology"
STYLE = "Sans"
ROOT, OUT, EXTRA, GLYPHS = bf.ROOT, bf.ROOT / "dist/symbology", bf.ROOT / "sources/symbology", HERE / "glyphs"
FONTS = ROOT / "fonts"
OUTLINES = ["NotoEmoji.ttf", "AlariXuwasunJurchen-Regular.otf", "Catrinity.otf"]
# Sets from outside Unicode. Each is a font of its own in the collection. It keeps the codes its field uses, and since
# those clash, every character also has a code that is unique here: BASE + STEP * place in this list + (code - E000).
# Conlangs keep their codes in planes 15 and 16, which their registry assigns. Add new sets at the end, so the codes never change.
SETS = [("Music", "Bravura.otf"), ("Medieval", "Junicode.ttf"), ("Conlangs", "FairfaxHD.ttf")]
BASE, STEP = 0x104000, 0x2000
# Styles: a script in a hand from its own tradition. Each is a font of its own in the collection, chosen by name, such as
# "Symbology Khmer Moul". It keeps its joining rules. (script, style, source, the blocks it has to cover)
KHMER = (range(0x1780, 0x1800), range(0x19E0, 0x1A00))
STYLES = [("Khmer", n, f"Khmer{n}.ttf", KHMER) for n in ("Moul", "Moulpali", "Bokor", "Angkor", "Fasthand", "Metal")]
BITMAPS = ["unifont.otf", "unifont_upper.otf"]  # pixel drawings: they hold the place until someone draws the glyph
# Characters that Unicode defines as blank although they count as letters or symbols.
BLANK = {0x115F, 0x1160, 0x17B4, 0x17B5, 0x2800, 0x3164, 0xFFA0, 0x1D159, 0x16FE4, 0x34F, *range(0x180B, 0x1810),
         0x13441, 0x13442,  # Egyptian blanks
         0x11D45, 0x11D97}  # Gondi viramas: they join letters and are not seen
SPACES = {0x2000: 500, 0x2001: 1000, 0x2002: 500, 0x2003: 1000, 0x2004: 333, 0x2005: 250, 0x2006: 167, 0x2007: 556,
          0x2008: 278, 0x2009: 200, 0x200A: 100, 0x202F: 200, 0x205F: 222, 0x3000: 1000, 0x20: 278, 0xA0: 278}


# The parts come from the code in scripts/, minus the step that puts letters in blocks.
def no_marks(font, family, main=None):
    fix_mark_classes(font)
    return ""


def own_name(font, name, style, credit):
    return named(font, name.replace(f"Lookalike {STYLE}", NAME), style, credit)


bf.apply_marks, bf.set_names = no_marks, own_name
bf.han_copies = src.han_copies = lambda: {}


@functools.cache
def every():
    """All assigned characters: those with a shape, spaces and format characters. No control codes or private use."""
    return {c for c, k in src.categories().items() if k not in ("Co", "Cs", "Cc")}


@functools.cache
def shaped():
    return src.visible() - BLANK


def part(job):
    t = time.time()
    ps, n, _ = getattr(bf, job[0])(*job[1:])
    return ps, f"{ps}: {n:,} glyphs ({time.time() - t:.0f}s)"


def inked(font):
    """Characters that the font really draws, and those it maps to an empty glyph."""
    cmap, full, empty = font.getBestCmap(), set(), set()
    if "glyf" in font:
        glyf = font["glyf"]
        has = lambda g: glyf[g].numberOfContours != 0
    else:
        shapes = font.getGlyphSet()
        def has(g):
            pen = BoundsPen(shapes)
            shapes[g].draw(pen)
            return pen.bounds is not None
    seen = {}
    for c, g in cmap.items():
        if g not in seen:
            seen[g] = g != ".notdef" and has(g)
        (full if seen[g] else empty).add(c)
    return full, empty


def drawn_by_rules(path, cps):
    """Characters whose own glyph is empty but that the font's rules draw, such as Duployan letters."""
    face = hb.Face(hb.Blob.from_file_path(str(path)))
    font, out = hb.Font(face), set()
    for c in cps:
        buf = hb.Buffer()
        buf.add_str(chr(c))
        buf.guess_segment_properties()
        hb.shape(font, buf)
        if any(i.codepoint and (e := font.get_glyph_extents(i.codepoint)) and e.width and e.height for i in buf.glyph_infos):
            out.add(c)
    return out


def inspect(path, number=-1):
    font = TTFont(path, fontNumber=number, lazy=True)
    full, bare = inked(font)
    if number < 0 and (maybe := bare & shaped()):
        more = drawn_by_rules(path, maybe)
        full, bare = full | more, bare - more
    return full, bare


def write_part(path, drop):
    """Copy a finished part, without the characters that another part draws better."""
    font = TTFont(path)
    if "CFF " in font:
        font["CFF "].cff[0].FullName = font["name"].getDebugName(4)
        font["CFF "].cff[0].FamilyName = font["name"].getDebugName(1)
    for t in font["cmap"].tables:
        if t.isUnicode() and t.format != 14:
            t.cmap = {c: g for c, g in t.cmap.items() if c not in drop}
    font.save(OUT / path.name)


def extra_set(index):
    """One set from outside Unicode, outlines only. Returns its standard code -> unique code."""
    name, file = SETS[index]
    font = TTFont(EXTRA / file)
    shapes, best, codes = font.getGlyphSet(), font.getBestCmap(), {}
    full, _ = inked(font)
    glyphs, widths, cmap = {".notdef": TTGlyphPen(None).glyph()}, {".notdef": 500}, {}
    z = 1000 / font["head"].unitsPerEm
    high = sorted(c for c in full if c >= 0xF0000)
    for c in sorted(full):
        if not (0xE000 <= c <= 0xF8FF or c >= 0xF0000):
            continue
        if c < 0xF0000:
            unique = BASE + STEP * index + c - 0xE000
        elif name == "Conlangs":
            unique = c
        else:  # another set may use the same code, so these go after the set's other codes
            unique = BASE + STEP * index + 0x1900 + high.index(c)
            assert unique < BASE + STEP * (index + 1)
        rec, pen, g = DecomposingRecordingPen(shapes), TTGlyphPen(None), f"u{c:04X}"
        shapes[best[c]].draw(Cu2QuPen(rec, 1.0, reverse_direction=True) if "CFF " in font else rec)
        rec.replay(TransformPen(pen, (z, 0, 0, z, 0, 0)))
        glyphs[g], widths[g] = pen.glyph(), round(font["hmtx"][best[c]][0] * z)
        cmap[c] = cmap[unique] = g
        codes[c] = unique
    out = simple_font(f"{NAME} {name}", glyphs, widths, cmap, [EXTRA / file])
    path = OUT / f"{NAME}{name}-Regular.ttf"
    out.save(path)
    return path.name, codes


def style_font(index, main):
    """A whole font under our name, with the characters it lacks added from the main part."""
    script, style, file, blocks = STYLES[index]
    font, lender = TTFont(EXTRA / file), TTFont(main, lazy=True)
    have, lend, shapes = font.getBestCmap(), lender.getBestCmap(), lender.getGlyphSet()
    z, order, new = font["head"].unitsPerEm / lender["head"].unitsPerEm, font.getGlyphOrder(), {}
    for c in (c for block in blocks for c in block if c in every() and c not in have and c in lend):
        rec, pen, g = DecomposingRecordingPen(shapes), TTGlyphPen(None), f"added.u{c:04X}"
        shapes[lend[c]].draw(rec)
        rec.replay(TransformPen(pen, (z, 0, 0, z, 0, 0)))
        glyph = pen.glyph()
        font["glyf"][g] = glyph
        glyph.recalcBounds(font["glyf"])
        font["hmtx"][g] = (round(lender["hmtx"][lend[c]][0] * z), getattr(glyph, "xMin", 0))
        new[c] = g
    assert font.getGlyphOrder()[:len(order) - len(new)] == order[:len(order) - len(new)]
    for t in font["cmap"].tables:
        if t.isUnicode() and t.format != 14:
            t.cmap.update({c: g for c, g in new.items() if c < 0x10000 or t.format == 12})
    ps = own_name(font, f"{NAME} {script} {style}", "Regular", bf.short_credit(bf.credits([EXTRA / file, *lender_sources()])))
    font["OS/2"].recalcUnicodeRanges(font)
    font.save(OUT / f"{ps}.ttf")
    return f"{ps}.ttf", len(new)


def lender_sources():
    return [p for p, _ in src.choose(STYLE, "Regular", "everyday") if "Khmer" in p.name]


def simple_font(name, glyphs, widths, cmap, used):
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(list(glyphs))
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics({g: (w, getattr(fb.font["glyf"][g], "xMin", 0)) for g, w in widths.items()})
    fb.setupHorizontalHeader(ascent=905, descent=-212)
    fb.setupNameTable({})
    fb.setupOS2(sTypoAscender=728, sTypoDescender=-210, usWinAscent=905, usWinDescent=212, usWeightClass=400, fsSelection=64)
    fb.setupPost(keepGlyphNames=False)
    own_name(fb.font, name, "Regular", bf.short_credit(bf.credits(used) or ["Drawn for this font"]))
    bf.tidy(fb.font)
    return fb.font


def fill(need, blanks):
    """The gap file. Returns the font, and which source drew each character."""
    glyphs, widths, cmap, origin, used = {}, {}, {}, {}, []
    box = TTGlyphPen(None)
    rect(box, 60, -80, 640, 740)
    rect(box, 110, -30, 590, 690, hole=True)
    glyphs[".notdef"], widths[".notdef"] = box.glyph(), 700
    for c in sorted(blanks):
        w = SPACES.get(c, 1000 if c in (0x2800, 0x3164) else 500 if c == 0xFFA0 else 0)
        glyphs[f"blank{w}"], widths[f"blank{w}"], cmap[c] = TTGlyphPen(None).glyph(), w, f"blank{w}"
    left = set(need)

    def add(c, record, z, width, dy, who):
        g, pen = f"u{c:04X}", TTGlyphPen(None)
        # Straight pixel edges need no conversion, and Cu2QuPen leaves them alone.
        record.replay(TransformPen(pen, (z, 0, 0, z, 0, dy)))
        glyphs[g], widths[g], cmap[c], origin[c] = pen.glyph(), round(width), g, who
        left.discard(c)

    for path in sorted(GLYPHS.glob("*.svg")):
        c = int(path.stem, 16)
        assert c in shaped(), f"{path.name}: not a character with a shape"
        svg = SVGPath(str(path))
        x, y, w, h = (float(v) for v in svg.root.get("viewBox").replace(",", " ").split())
        rec, z = DecomposingRecordingPen(None), 1000 / h
        svg.draw(Cu2QuPen(TransformPen(rec, (1, 0, 0, -1, -x, y)), 1.0, reverse_direction=False))
        assert rec.value, f"{path.name}: no outline found. Convert strokes to paths"
        add(c, rec, z, 0 if src.categories()[c] == "Mn" else w * z, 880, "drawn here")
    for name in OUTLINES + BITMAPS:
        font = TTFont(EXTRA / name)
        cps, shapes = font.getBestCmap(), font.getGlyphSet()
        full, _ = inked(font)
        take = sorted(left & full)
        if take:
            used.append(EXTRA / name)
        for c in take:
            rec = DecomposingRecordingPen(shapes)
            shapes[cps[c]].draw(Cu2QuPen(rec, 1.0, reverse_direction=True) if "CFF " in font else rec)
            z = 1000 / font["head"].unitsPerEm
            add(c, rec, z, font["hmtx"][cps[c]][0] * z, 0, name.split(".")[0].split("-")[0])
    return simple_font(f"{NAME} Gaps", glyphs, widths, cmap, used), origin, left, used


def spans(cps):
    out = []
    for c in sorted(cps):
        if out and c == out[-1][1] + 1:
            out[-1][1] = c
        else:
            out.append([c, c])
    return out


def finish(names):
    paths = [next((ROOT / "dist").glob(f"{n}.[ot]tf")) for n in names]
    OUT.mkdir(parents=True, exist_ok=True)
    owner, empty = {}, {}
    with ProcessPoolExecutor(6) as pool:
        for path, (full, bare) in zip(paths, pool.map(inspect, paths)):
            for c in full & every():
                owner.setdefault(c, path.name)
            for c in bare & every():
                empty.setdefault(c, path.name)
        drawn = {int(p.stem, 16) for p in GLYPHS.glob("*.svg")}
        need = (shaped() - set(owner)) | drawn
        gaps, origin, left, used = fill(need, every() - shaped() - set(owner) - set(empty))
        name = f"{NAME}Gaps-Regular.ttf"
        gaps.save(OUT / name)
        # Drawn glyphs win, and an empty glyph must not hide a real one.
        copies = [pool.submit(write_part, p, set(origin)) for p in paths]
        sets = list(pool.map(extra_set, range(len(SETS))))
        for f in copies:
            f.result()
        styles = [f for f, _ in pool.map(style_font, range(len(STYLES)), [OUT / paths[0].name] * len(STYLES))]
        files = [p.name for p in paths] + [name] + [f for f, _ in sets]
        pack = TTCollection()
        pack.fonts = [TTFont(OUT / f) for f in files + styles]
        pack.save(OUT / f"{NAME}.ttc")
        read = [f.result() for f in [pool.submit(inspect, OUT / f"{NAME}.ttc", i) for i in range(len(files))]]
        read = [(full | (drawn_by_rules(OUT / f, bare & shaped()) if bare & shaped() else set()), bare) for f, (full, bare) in zip(files, read)]
    report(files, read, origin, left, used, dict(sets), styles)
    FONTS.mkdir(exist_ok=True)  # the finished font is kept in the repository
    for file in (f"{NAME}.ttc", "LICENSE.txt", "extra-codes.tsv"):
        shutil.copy(OUT / file, FONTS / file)


def report(files, read, origin, left, used, sets, styles):
    """Read the finished collection back and count from that."""
    have, mapped, css = {}, {}, []
    for file, (full, bare) in zip(files, read):
        for c in full:
            have.setdefault(c, file)
        for c in full | bare:
            mapped.setdefault(c, file)
    missing = {c for c in every() if c not in mapped} | (shaped() - set(have))
    for file in files:
        mine = set(sets[file].values()) if file in sets else {c for c in every() if (have.get(c) or mapped.get(c)) == file}
        rng = ",".join(f"U+{a:X}" if a == b else f"U+{a:X}-{b:X}" for a, b in spans(mine))
        css.append(f'@font-face{{font-family:"{NAME}";src:url("{file}");unicode-range:{rng}}}')
    for file, (script, style, _, _) in zip(styles, STYLES):
        css.append(f'@font-face{{font-family:"{NAME} {script} {style}";src:url("{file}")}}')
    (OUT / "symbology.css").write_text("\n".join(css) + "\n", "utf-8")
    block = {c: s for r, s in src.rows("Blocks.txt") for c in r}
    names = {int(l.split(";")[0], 16): l.split(";")[1] for l in open(src.UCD / "UnicodeData.txt", encoding="utf-8")}
    todo = sorted(c for c, who in origin.items() if who.startswith("unifont"))
    by = collections.Counter(origin.values())
    lines = [f"# {NAME}: coverage of Unicode 18", "", "| | Characters |", "|---|---|",
             f"| Assigned, without control codes and private use | {len(every()):,} |",
             f"| With a shape | {len(shaped()):,} |", f"| Drawn | {len(shaped() & set(have)):,} |",
             f"| Missing | {len(missing):,} |", f"| Still a pixel placeholder | {len(todo):,} |", "",
             "## Extra sets, from outside Unicode", "", "| Set | Characters | Unique codes |", "|---|---|---|",
             *(f"| {SETS[i][0]} | {len(codes):,} | {BASE + STEP * i:X}-{BASE + STEP * (i + 1) - 1:X}{", and its own codes from F0000 up" if SETS[i][0] == "Conlangs" else ""} |"
               for i, codes in enumerate(sets.values())), "",
             "## Styles", "", ", ".join(f"{a} {b}" for a, b, _, _ in STYLES) + ".", "",
             "Gap file: " + ", ".join(f"{k} {v:,}" for k, v in by.most_common()) + ".", "",
             "## To draw", "", "No open outline font was found for these. Unifont's pixels hold the place.", ""]
    for b, group in sorted(collections.Counter(block[c] for c in todo).items(), key=lambda x: -x[1]):
        lines += [f"### {b} ({group})", ""] + [f"- `{c:04X}` {names.get(c, '')}" for c in todo if block[c] == b] + [""]
    if missing:
        lines += ["## Missing", "", " ".join(f"{c:04X}" for c in sorted(missing)), ""]
    (HERE / "coverage.md").write_text("\n".join(lines), "utf-8")
    licensed = {p for g in ("everyday", "extended") for p, _ in src.choose(STYLE, "Regular", g)} | {p for p, _ in src.rare_han(STYLE)}
    bf.write_license(OUT / "LICENSE.txt", bf.CORE_NOTICE + bf.credits(licensed | set((ROOT / "sources/noto-cjk").glob(f"Noto{STYLE}CJK*-Regular.otf")) | set(used) | {EXTRA / f for _, f in SETS} | {EXTRA / f for _, _, f, _ in STYLES})
                     + ["Copyright (c) 2024, Alexander Lange (http://catrinity-font.de), with Reserved Font Name Catrinity.",
                        "Alari Xuwasun Jurchen by Sulfa, Dooran and Raxon7 (https://dorontu.com/)."])
    every_code = [u for codes in sets.values() for u in codes.values()]
    assert len(every_code) == len(set(every_code)), "two extra symbols share a code"
    table = [f"{c:04X}\t{u:X}\t{SETS[i][0]}" for i, codes in enumerate(sets.values()) for c, u in codes.items()]
    (OUT / "extra-codes.tsv").write_text("standard code\tunique code\tset\n" + "\n".join(table) + "\n", "utf-8")
    print("\n".join(lines[2:18]))
    print(f"{NAME}.ttc: {(OUT / f'{NAME}.ttc').stat().st_size / 1e6:.0f} MB, {len(files) + len(styles)} fonts inside")


def get_extra():
    EXTRA.mkdir(parents=True, exist_ok=True)
    for e in json.loads((HERE / "sources.json").read_text()):
        path = EXTRA / e["path"]
        if not path.exists() or hashlib.sha256(path.read_bytes()).hexdigest() != e["sha256"]:
            data = fetch(e["url"])
            assert hashlib.sha256(data).hexdigest() == e["sha256"], f"{e['url']} is not the listed file"
            path.write_bytes(data)
        if "member" in e:
            (EXTRA / e["as"]).write_bytes(zipfile.ZipFile(path).read(e["member"]))


if __name__ == "__main__":
    import logging
    logging.disable(logging.WARNING)
    get_extra()
    (ROOT / "build").mkdir(exist_ok=True)
    listing = ROOT / "build/symbology.json"
    if "finish" not in sys.argv:
        jobs = [("everyday", STYLE, "Regular"), ("cjk", STYLE, "Regular")] + [("han", STYLE, "Regular", i) for i in (0, 1, 2)]
        jobs += [("extended", STYLE, "Regular", i) for i in range(len(bf.extended_bins(STYLE, "Regular")))]
        done = {}
        with ProcessPoolExecutor(6) as pool:
            slow = [("han", STYLE, "Regular", 2), ("everyday", STYLE, "Regular")]  # first, so they do not hold up the end
            running = {pool.submit(part, j): j for j in sorted(jobs, key=lambda j: j not in slow)}
            for f in as_completed(running):
                done[jobs.index(running[f])], note = f.result()
                print(note, flush=True)
        listing.write_text(json.dumps([done[i] for i in range(len(jobs))]))
    finish(json.loads(listing.read_text()))
