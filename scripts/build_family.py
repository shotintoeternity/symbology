"""Build every file of the Lookalike Sans and Lookalike Serif families.

  Lookalike Sans           everyday writing systems, with the lookalike marks
  Lookalike Sans Plus      every other script the source fonts have (then Plus 2, 3...).
                           Not "Extended": Windows reads that word as a width.
  Lookalike Sans CJK       Chinese, Japanese and Korean
  Lookalike Sans CJK 2, 3  rare Chinese characters, and signs that copy a Chinese character
  Lookalike Sans CJK 4     Seal script, the ancient form of Chinese writing

A font file holds at most 65,535 glyphs, so a family needs several files. Add a
file by adding a job; add characters by dropping fonts into sources/extra/.
"""
import copy, functools, io, re, sys, time, unicodedata
from concurrent.futures import ProcessPoolExecutor
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.merge import Merger
from fontTools.otlLib.builder import buildAnchor, buildLookup, buildMarkBasePosSubtable
from fontTools.otlLib.maxContextCalc import maxCtxFont
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.scaleUpem import scale_upem
from fontTools.ttLib.tables import otTables as ot
from build import ROOT, rect
from outline import Lines, union
from build_text import fill_defaults, apply_marks, set_names
from sources import BROAD, CJK, CODES, CORE, EXTRA, OT_TAG, COPYING, HALVES, ONLY_FROM, SEAL, SWAPPED, TOO_BIG, categories, choose, emoji, han_copies, rare_han, scripts

# As the license asks, the notices go out whole, reserved names included.
CORE_NOTICE = ["Digitized data copyright (c) 2010 Google Corporation", "with Reserved Font Arimo, Tinos and Cousine.",
               "Copyright (c) 2012 Red Hat, Inc.", "with Reserved Font Name Liberation."]
CORE_CREDIT = ["Digitized data copyright (c) 2010 Google Corporation", "Copyright (c) 2012 Red Hat, Inc."]


# Where the font file itself does not carry the notice its license file gives.
NOTICE = {"Jigmo": "Jigmo by Koichi Kamichi, made from GlyphWiki. Dedicated to the public domain (CC0 1.0).",
          "UniHieroglyphica": 'Copyright (c) 2011-2025, Regents of the University of California, with Reserved Font Names "Hieroglyphica" and "UniHieroglyphica".',
          "Sealie": "Copyright 2026 ieb and Sealie contributors. Panorama Gothic contributors, 2026.",
          "Mallige": "Copyright (c) 2022-2026, Prahlad Prasad Tantry (https://github.com/TantryTuluFonts/Mallige_unicode)",
          "Kanchenjunga": 'Copyright (c) 2021-2024 SIL International (https://www.sil.org/) with Reserved Font Names "Kanchenjunga", "Andika", and "SIL".',
          "Kedebideri": 'Copyright (c) 2007-2025, SIL Global (https://www.sil.org/), with Reserved Font Names "Kedebideri" and "SIL". '
                        'Copyright (c) 2010-2024 Adobe (https://www.adobe.com/), with Reserved Font Name "Source" (Latin glyphs).'}


SEAL_SIZE, SEAL_MIDDLE = 1.2, 312  # the middle of its square, in thousandths


def credits(paths):
    """The copyright line of every font used, each once."""
    own = lambda p: next((v for k, v in NOTICE.items() if p.name.startswith(k)), None) if p.parent == EXTRA else None
    return sorted({(own(p) or TTFont(p, lazy=True)["name"].getDebugName(0) or p.name).strip() for p in paths})


def short_credit(lines):
    first = lines[0].rstrip(".") + "."
    return first if len(lines) == 1 else f"{first} Portions copyright by others; see the license file for all {len(lines)} notices."


def write_license(path, lines, product="Lookalike"):
    ofl = (ROOT / "sources/noto-cjk/LICENSE").read_text("utf-8")
    body = ofl[ofl.index("SIL OPEN FONT LICENSE"):]
    path.write_text(f"{product} fonts, modified from the fonts credited here. Reserved font names of the originals are not used.\n\n"
                    + "\n".join(lines) + "\n\nThis Font Software is licensed under the SIL Open Font License, Version 1.1.\n"
                    "https://openfontlicense.org\n\n" + body, "utf-8", newline="\n")


# "marks" on the command line reuses the merged fonts and only redoes the marks.
MARKS_ONLY = "marks" in sys.argv
# Latin, Japanese, Simplified Chinese, Korean, Traditional Chinese, Korean Johab. Older Windows apps swap the font without these.
CODE_PAGES = 0x3E0001
KEEP = {"GlyphOrder", "head", "hhea", "maxp", "OS/2", "hmtx", "cmap", "loca", "glyf", "name", "post", "GDEF", "GSUB", "GPOS"}


def own_scripts(font, cps):
    """Give a font that only has default rules an entry for its own scripts.

    Without one, the merge cannot keep the font's own version of accents and
    punctuation that another font also supplies.
    """
    if "GSUB" not in font:
        g = font.getGlyphOrder()[1]
        addOpenTypeFeaturesFromString(font, f"languagesystem DFLT dflt; feature ccmp {{ sub {g} by {g}; }} ccmp;", tables=["GSUB"])
    records = font["GSUB"].table.ScriptList.ScriptRecord
    if {r.ScriptTag for r in records} - {"DFLT", "latn"} or "DFLT" not in {r.ScriptTag for r in records}:
        return
    default = next(r for r in records if r.ScriptTag == "DFLT")
    sc = scripts()
    own = {c for c in cps if len(sc.get(c, ())) == 1 and not sc[c] & {"Common", "Inherited"}}
    # Thaana is laid out the simple way with or without an entry.
    if any(categories()[c] in ("Mn", "Mc") and sc[c] != {"Thaana"} for c in own):
        return  # an entry would switch text engines to a layout mode this font was not made for
    for s in {next(iter(sc[c])) for c in own} - {"Common", "Inherited", "Latin"}:
        rec = copy.deepcopy(default)
        rec.ScriptTag = OT_TAG.get(CODES[s], CODES[s].lower())
        records.append(rec)
    records.sort(key=lambda r: r.ScriptTag)
    font["GSUB"].table.ScriptList.ScriptCount = len(records)


CORE_TAGS = {"latn": "Latin", "cyrl": "Cyrillic", "grek": "Greek", "hebr": "Hebrew"}


def drop_core_scripts(font, cps):
    """Stop a font for one script from also changing accents in Latin, Greek or Cyrillic text."""
    sc = scripts()
    mine = {s for c in cps if len(sc.get(c, ())) == 1 for s in sc[c]}
    for tag in ("GSUB", "GPOS"):
        if tag not in font or not font[tag].table.ScriptList:
            continue
        slist = font[tag].table.ScriptList
        others = [r for r in slist.ScriptRecord if r.ScriptTag != "DFLT" and r.ScriptTag not in CORE_TAGS]
        slist.ScriptRecord = [r for r in slist.ScriptRecord if (r.ScriptTag != "DFLT" or not others)
                              and (r.ScriptTag not in CORE_TAGS or CORE_TAGS[r.ScriptTag] in mine or not others and "Latin" in mine)]
        slist.ScriptCount = len(slist.ScriptRecord)


def to_truetype(font):
    """Convert cubic (OTF) outlines to the quadratic ones TrueType files use."""
    glyphs, out = font.getGlyphSet(), {}
    for name in font.getGlyphOrder():
        pen = TTGlyphPen(None)
        glyphs[name].draw(Cu2QuPen(pen, 1.0, reverse_direction=True))
        out[name] = pen.glyph()
    font["loca"], font["glyf"] = newTable("loca"), newTable("glyf")
    font["glyf"].glyphOrder, font["glyf"].glyphs = font.getGlyphOrder(), out
    maxp = font["maxp"]
    maxp.tableVersion = 0x00010000
    for k in "maxZones maxTwilightPoints maxStorage maxFunctionDefs maxInstructionDefs maxStackElements maxSizeOfInstructions maxComponentElements".split():
        setattr(maxp, k, 1 if k == "maxZones" else 0)
    font.sfntVersion = "\x00\x01\x00\x00"


def repair(font, path):
    """Put right what the review found in the fonts that cover many scripts."""
    names, glyf, hmtx = dict(font.getBestCmap()), font["glyf"], font["hmtx"]
    for name in (n for n in BROAD if path.stem.startswith(n)):
        for a, b in SWAPPED.get(name, ()):
            if a in names and b in names:
                for t in font["cmap"].tables:  # tables can share one map, so set the names and do not trade them
                    if a in t.cmap and b in t.cmap:
                        t.cmap[a], t.cmap[b] = names[b], names[a]
        for c, k in TOO_BIG.get(name, {}).items():
            if c in names:
                g = glyf[names[c]]
                g.coordinates.scale((k, k))
                g.coordinates.toInt()
                g.recalcBounds(glyf)
                hmtx[names[c]] = (round(hmtx[names[c]][0] * k), g.xMin)
        for c, g in names.items():
            kind, (width, _) = categories().get(c), hmtx[g]
            if kind == "Mn" and width:
                hmtx[g] = (0, glyf[g].xMin)
            elif kind in ("Lo", "So") and not width and glyf[g].numberOfContours > 0:  # it would print over the letter before it
                x = glyf[g]
                x.coordinates.translate((60 - x.xMin, 0))
                x.recalcBounds(glyf)
                hmtx[g] = (x.xMax + 60, x.xMin)


def take(path, cps, prefix, upm, core=False):
    """Cut a font down to some characters, keeping its shaping rules."""
    font = TTFont(path, lazy=False)
    if "CFF " in font:
        to_truetype(font)
    repair(font, path)
    for tag in set(font.keys()) - KEEP:
        del font[tag]
    opt = Options()
    opt.layout_features, opt.hinting, opt.notdef_outline, opt.glyph_names = ["*"], False, True, True
    opt.name_IDs, opt.legacy_kern = [], False
    sub = Subsetter(opt)
    sub.populate(unicodes=cps | {0x200C, 0x200D, 0x25CC})
    sub.subset(font)
    # The subsetter also keeps other characters drawn with the same glyph. In the
    # merge those would override the first font's own, such as the middle dot.
    for t in font["cmap"].tables:
        if t.isUnicode() and t.format != 14:
            t.cmap = {c: g for c, g in t.cmap.items() if c in cps or c in (0x200C, 0x200D, 0x25CC)}
    if sum(len(scripts().get(c, ())) == 1 for c in cps):
        own_scripts(font, cps)
    if core:
        drop_core_scripts(font, cps)
    if "GSUB" in font and font["GSUB"].table.ScriptList:
        fill_defaults(font["GSUB"].table)
    if font["head"].unitsPerEm != upm:
        scale_upem(font, upm)
    buf = io.BytesIO()
    font["post"].formatType = 2.0
    font["post"].extraNames, font["post"].mapping = [], {}
    font.save(buf)
    # Unique glyph names, so nothing collides in the merge.
    font = TTFont(buf)
    font.setGlyphOrder([".notdef" if i == 0 else f"{prefix}.{n}" for i, n in enumerate(font.getGlyphOrder())])
    font["post"].formatType = 3.0
    out = io.BytesIO()
    cmap = font.getBestCmap()
    font["cmap"], font["glyf"], font["hmtx"]
    for tag in ("GSUB", "GPOS", "GDEF"):
        if tag in font:
            font[tag].ensureDecompiled(recurse=True)
    font["post"].formatType = 2.0
    font["post"].extraNames, font["post"].mapping = [], {}
    font.save(out)
    out.seek(0)
    return out, {c: cmap[c] for c in (0x200C, 0x200D) if c in cmap}


def rename_refs(x, names):
    """Replace glyph names everywhere inside a layout table."""
    if isinstance(x, list):
        return [rename_refs(v, names) for v in x]
    if isinstance(x, tuple):
        return tuple(rename_refs(v, names) for v in x)
    if isinstance(x, dict):
        return {rename_refs(k, names): rename_refs(v, names) for k, v in x.items()}
    if isinstance(x, str):
        return names.get(x, x)
    if type(x).__module__ == ot.__name__:
        for k, v in list(vars(x).items()):
            setattr(x, k, rename_refs(v, names))
    return x


def plain_rules(path, cps):
    """True for a font that own_scripts() will leave with default rules only."""
    font = TTFont(path, lazy=True)
    tags = {r.ScriptTag for r in font["GSUB"].table.ScriptList.ScriptRecord} if "GSUB" in font else {"DFLT"}
    return not tags - {"DFLT", "latn"} and any(categories()[c] in ("Mn", "Mc") and len(scripts().get(c, ())) == 1 for c in cps)


def merge(first, parts, upm):
    if not first:
        # A font without rules for its own script loses its accents to any default font before it.
        parts = sorted(parts, key=lambda p: not plain_rules(*p))
    files, joiners = ([first] if first else []), []
    for i, (path, cps) in enumerate(parts):
        f, j = take(path, cps, f"s{i}", upm, bool(first))
        files.append(f)
        joiners.append(j)
    font = Merger().merge(files)
    # Joiner characters are shared by all scripts: point every rule at the one
    # glyph the merged font maps them to.
    cmap = font.getBestCmap()
    alias = {n: cmap[c] for j in joiners for c, n in j.items() if cmap[c] != n}
    if "GSUB" in font:
        font["GSUB"].ensureDecompiled(recurse=True)
        rename_refs(font["GSUB"].table, alias)
    if not first:
        if "GSUB" in font:
            own_accents_first(font)
        # Some donors draw a bar for a joiner, and other scripts' rules put joiners inside words.
        for c in (0x200C, 0x200D):
            if c in cmap:
                font["glyf"][cmap[c]], font["hmtx"][cmap[c]] = TTGlyphPen(None).glyph(), (0, 0)
    return font


def own_accents_first(font):
    """Swap in a script's own accents before its other rules run, so rules that name them apply."""
    table, home = font["GSUB"].table, lambda g: g.split(".")[0]
    lookups = table.LookupList.Lookup
    swaps = {i for i, l in enumerate(lookups) if l.LookupType == 1
             and all(home(a) != home(b) for st in l.SubTable for a, b in st.mapping.items())}
    order = sorted(range(len(lookups)), key=lambda i: i not in swaps)
    new = {old: i for i, old in enumerate(order)}
    table.LookupList.Lookup = [lookups[i] for i in order]
    table.LookupList.mapLookups(new)
    table.FeatureList.mapLookups(new)


def sort_features(font):
    """List features by name, as the format asks."""
    if "GSUB" not in font:
        return
    table = font["GSUB"].table
    records = table.FeatureList.FeatureRecord
    order = sorted(range(len(records)), key=lambda i: records[i].FeatureTag)
    new = {old: i for i, old in enumerate(order)}
    table.FeatureList.FeatureRecord = [records[i] for i in order]
    for s in table.ScriptList.ScriptRecord:
        for lang in [s.Script.DefaultLangSys, *(l.LangSys for l in s.Script.LangSysRecord or [])]:
            if lang:
                lang.FeatureIndex = sorted(new[i] for i in lang.FeatureIndex)
                lang.ReqFeatureIndex = new.get(lang.ReqFeatureIndex, 0xFFFF)


def sort_coverage(font):
    """Put glyph lists in glyph order where their order carries no meaning."""
    ids = font.getReverseGlyphMap()
    for lookup in font["GSUB"].table.LookupList.Lookup if "GSUB" in font else []:
        for st in lookup.SubTable:
            st = getattr(st, "ExtSubTable", st)
            if type(st).__name__ not in ("ContextSubst", "ChainContextSubst"):
                continue
            lists = [getattr(st, k, None) or [] for k in ("BacktrackCoverage", "InputCoverage", "LookAheadCoverage")]
            covs = [c for group in lists for c in group]
            if st.Format == 2:
                covs.append(st.Coverage)
            elif st.Format == 3 and isinstance(getattr(st, "Coverage", None), list):
                covs += st.Coverage
            for c in covs:
                c.glyphs = sorted(set(c.glyphs), key=ids.__getitem__)


def tidy(font, core=None):
    """File information that apps read: nothing here changes a letter."""
    os2, post = font["OS/2"], font["post"]
    os2.fsType, os2.achVendID = 0, "    "  # free to embed; no registered vendor
    if core:
        for k in ("sxHeight", "sCapHeight", "ulCodePageRange1", "ulCodePageRange2"):
            setattr(os2, k, getattr(core["OS/2"], k))
        os2.recalcCodePageRanges(font)  # without the Arabic and Thai bits, Windows swaps in another font
        os2.ulCodePageRange1 |= core["OS/2"].ulCodePageRange1
        os2.ulCodePageRange2 |= core["OS/2"].ulCodePageRange2
        font["head"].flags = core["head"].flags
        post.underlinePosition, post.underlineThickness = core["post"].underlinePosition, core["post"].underlineThickness
    else:
        os2.panose.bFamilyType = 2
        upm = font["head"].unitsPerEm
        post.underlinePosition, post.underlineThickness = -round(upm / 10), round(upm / 20)


def save(font, ps):
    if "GSUB" in font:
        font["GSUB"].ensureDecompiled(recurse=True)
    sort_coverage(font)
    sort_features(font)
    font["OS/2"].recalcUnicodeRanges(font)
    font["OS/2"].usMaxContext = maxCtxFont(font)
    n = len(font.getGlyphOrder())
    assert n <= 65535, f"{ps} has {n} glyphs"
    font.save(ROOT / f"dist/{ps}.ttf")
    return n


def everyday(family, style):
    merged = ROOT / f"build/merged-{family}-{style}.ttf"
    if not (MARKS_ONLY and merged.exists()):
        merge_everyday(family, style, merged)
    font = TTFont(merged)
    note = apply_marks(font, family)
    core = TTFont(CORE / f"Liberation{family}-{style}.ttf")
    tidy(font, core)
    ps = set_names(font, f"Lookalike {family}", style, short_credit(CORE_CREDIT + credits(p for p, _ in choose(family, style, "everyday"))))
    return ps, save(font, ps), note


def merge_everyday(family, style, path):
    core = TTFont(CORE / f"Liberation{family}-{style}.ttf")
    for tag in ("FFTM", "DSIG", "kern"):
        if tag in core:
            del core[tag]
    for t in core["cmap"].tables:
        t.cmap = {c: g for c, g in t.cmap.items() if c not in HALVES}
    buf = io.BytesIO()
    core.save(buf)
    buf.seek(0)
    parts = choose(family, style, "everyday")
    font = merge(buf, parts, core["head"].unitsPerEm)
    if family == "Serif":
        more_marks(font)
    more_letters(font)
    place_marks(font, [f"s{i}." for i, (p, _) in enumerate(parts) if p.stem.startswith(tuple(BROAD))])
    for c in (0x5C8, 0x5C9):  # Chrome shapes these new marks alone, so no rule applies: draw them where the letter before them stands
        g = font.getBestCmap()[c]
        x = font["glyf"][g]
        x.coordinates.translate((560 - (x.xMin + x.xMax) // 2, 0))
        x.recalcBounds(font["glyf"])
        font["hmtx"][g] = (0, x.xMin)
    attach_like(font, {0x487: 0x486, 0x897: 0x64E, 0x10EFA: 0x650, 0x10EFB: 0x650, 0x5C8: 0x5B0})
    overlay(font)
    stack(font)
    # Keep the core font's line spacing, so documents lay out like Arial/Times.
    for tag, keys in (("hhea", "ascent descent lineGap"), ("OS/2", "sTypoAscender sTypoDescender sTypoLineGap usWinAscent usWinDescent xAvgCharWidth panose fsSelection usWeightClass")):
        for k in keys.split():
            setattr(font[tag], k, getattr(core[tag], k))
    font.save(path)


def subtables(font):
    for lookup in font["GPOS"].table.LookupList.Lookup:
        for st in lookup.SubTable:
            yield getattr(st, "ExtSubTable", st)


def be_mark(font, g):
    font["GDEF"].table.GlyphClassDef.classDefs[g] = 3
    font["hmtx"][g] = (0, font["hmtx"][g][1])


def add_marks(font, marks, bases, tags):
    """A new rule that sets these marks on these letters."""
    add_lookup(font, buildLookup([buildMarkBasePosSubtable(marks, bases, font.getReverseGlyphMap())]), tags)


def add_lookup(font, lookup, tags):
    table = font["GPOS"].table
    table.LookupList.Lookup.append(lookup)
    table.LookupList.LookupCount = n = len(table.LookupList.Lookup)
    records, done = table.FeatureList.FeatureRecord, set()
    for s in table.ScriptList.ScriptRecord:
        for lang in [s.Script.DefaultLangSys, *(x.LangSys for x in s.Script.LangSysRecord or [])]:
            if lang and s.ScriptTag in tags:
                for i in lang.FeatureIndex:
                    if records[i].FeatureTag == "mark" and i not in done:
                        records[i].Feature.LookupListIndex.append(n - 1)
                        records[i].Feature.LookupCount += 1
                        done.add(i)
    assert done, "no feature to hang the accents on"


def place_marks(font, prefixes):
    """Set accents on letters when they come from a font that does not say where they go on these letters."""
    cmap, glyf, k, cat = font.getBestCmap(), font["glyf"], font["head"].unitsPerEm / 1000, categories()
    height = {int(x[0], 16): int(x[3]) for x in (line.split(";") for line in open(ROOT / "sources/unicode/UnicodeData.txt", encoding="utf-8"))}
    borrowed = lambda g: re.match(r"s\d+\.", g)
    placed = {g for st in subtables(font) if type(st).__name__ == "MarkBasePos" and cmap[0x61] in st.BaseCoverage.glyphs for g in st.MarkCoverage.glyphs}
    # Where the donor hangs each accent under the middle of its own letters. Half accents that join two letters are off to one side.
    letters, hang = {g for c, g in cmap.items() if (c < 0x530 or 0x1E00 <= c < 0x2000) and cat.get(c, "")[:1] == "L"}, {}
    for st in subtables(font):
        if type(st).__name__ == "MarkBasePos" and letters & set(st.BaseCoverage.glyphs):
            for g, r in zip(st.MarkCoverage.glyphs, st.MarkArray.MarkRecord):
                hang.setdefault(g, r.MarkAnchor.XCoordinate)
    broad, noto = {}, {}
    for c, g in cmap.items():
        if borrowed(g) and g not in placed and (cat.get(c) == "Mn" and height[c] in (220, 230) or c == 0x1ABE or 0x20D2 <= c <= 0x20EB and height[c] in (0, 1)) and scripts()[c] & {"Inherited", "Latin", "Cyrillic"}:
            x, below = glyf[g], height[c] != 230
            if not x.numberOfContours:
                continue
            if c == 0x20E7 or height[c] in (0, 1):  # a corner at the right of the letter, or a sign round it
                noto[g] = (3, buildAnchor(x.xMax, 0)) if c == 0x20E7 else (2, buildAnchor((x.xMin + x.xMax) // 2, 0))
                be_mark(font, g)
                continue
            # The donor drew them for letters as tall as an x, resting on the line. One starts lower and would touch
            # the letter, also in browsers too old to know that it is an accent.
            if not below and x.yMin < 540 * k and x.numberOfContours > 0:
                x.coordinates.translate((0, round(600 * k) - x.yMin))
                x.recalcBounds(glyf)
            y = 0 if below else min(round(540 * k), x.yMin - round(60 * k))
            mid = 0 if 0x1AC1 <= c <= 0x1AC4 else hang.get(g, (x.xMin + x.xMax) // 2)  # halves of a pair of brackets
            (broad if g.startswith(tuple(prefixes)) else noto)[g] = (below, buildAnchor(mid, y))
            be_mark(font, g)
    bases = {}
    for c, g in cmap.items():
        x = glyf[g]
        if (c < 0x530 or 0x1E00 <= c < 0x2000) and (cat.get(c, "")[:1] == "L" or 0x30 <= c <= 0x39) and x.numberOfContours:
            mid = (x.xMin + x.xMax) // 2
            bases[g] = {False: buildAnchor(mid, x.yMax), True: buildAnchor(mid, x.yMin), 2: buildAnchor(mid, 0), 3: buildAnchor(x.xMax + round(90 * k), 0)}
    tags = ("DFLT", "latn", "cyrl", "grek")
    if broad:
        add_marks(font, broad, bases, tags)
    if noto:  # its own letters already know where these go
        add_marks(font, noto, {g: a for g, a in bases.items() if not borrowed(g)}, tags)


LATIN = (0x1C80, 0x1C90), (0x1D00, 0x1DC0), (0x2C60, 0x2C80), (0xA640, 0xA6A0), (0xA720, 0xA800), (0xAB30, 0xAB70)
ACCENTS = [*range(0x300, 0x370), *range(0x483, 0x488), *range(0x1DC0, 0x1E00)]


def core_rows(font):
    """The core font's own rules that set accents on Latin letters."""
    a = font.getBestCmap()[0x61]
    return [st for st in subtables(font) if type(st).__name__ == "MarkBasePos" and a in st.BaseCoverage.glyphs
            and not re.match(r"s\d+\.", st.MarkCoverage.glyphs[0])]


def more_marks(font):
    """Liberation Serif leaves out most of its accents."""
    cmap, glyf, ids, k = font.getBestCmap(), font["glyf"], font.getReverseGlyphMap(), font["head"].unitsPerEm / 1000
    sts = core_rows(font)
    done, st = {g for s in sts for g in s.MarkCoverage.glyphs}, sts[0]
    recs = dict(zip(st.MarkCoverage.glyphs, st.MarkArray.MarkRecord))
    for c in ACCENTS:
        g, h = cmap.get(c), unicodedata.combining(chr(c))
        if not g or g in done or re.match(r"s\d+\.", g) or h not in (220, 230) or not glyf[g].numberOfContours:
            continue
        x, rec = glyf[g], ot.MarkRecord()
        rec.Class = int(h == 220)
        rec.MarkAnchor = buildAnchor((x.xMin + x.xMax) // 2, 0 if h == 220 else min(round(540 * k), x.yMin - round(60 * k)))
        recs[g] = rec
        be_mark(font, g)
    st.MarkCoverage.glyphs = sorted(recs, key=ids.__getitem__)
    st.MarkArray.MarkRecord = [recs[g] for g in st.MarkCoverage.glyphs]
    st.MarkArray.MarkCount = len(recs)


def more_letters(font):
    """Let the core font's accents sit on letters from other fonts too, as they do on an o."""
    cmap, glyf, ids = font.getBestCmap(), font["glyf"], font.getReverseGlyphMap()
    chars = {g: c for c, g in cmap.items()}
    letters = {g for c, g in cmap.items() if any(a <= c < b for a, b in LATIN) and categories().get(c, "")[:1] == "L" and glyf[g].numberOfContours}
    o, mid = glyf[cmap[0x6F]], lambda x: (x.xMin + x.xMax) // 2
    table = font["GPOS"].table
    cyrl = next(s.Script.DefaultLangSys for s in table.ScriptList.ScriptRecord if s.ScriptTag == "cyrl")
    cyrl = next(r.Feature for r in (table.FeatureList.FeatureRecord[i] for i in cyrl.FeatureIndex) if r.FeatureTag == "mark")
    for st in core_rows(font):
        rows = dict(zip(st.BaseCoverage.glyphs, st.BaseArray.BaseRecord))
        if cmap[0x6F] not in rows:
            continue
        height = {r.Class: h for g, r in zip(st.MarkCoverage.glyphs, st.MarkArray.MarkRecord) if (h := unicodedata.combining(chr(chars.get(g, 0)))) in (220, 230)}
        if not height:
            continue
        n = next(i for i, l in enumerate(table.LookupList.Lookup) if any(getattr(t, "ExtSubTable", t) is st for t in l.SubTable))
        more = set()
        if n not in cyrl.LookupListIndex:  # Liberation Sans sets only four accents on 26 Cyrillic letters
            cyrl.LookupListIndex = sorted([*cyrl.LookupListIndex, n])
            cyrl.LookupCount = len(cyrl.LookupListIndex)
            more = {g for c, g in cmap.items() if 0x400 <= c < 0x530 and categories().get(c, "")[:1] == "L" and glyf[g].numberOfContours}
        for g in (letters | more) - set(rows):
            x, rows[g] = glyf[g], ot.BaseRecord()
            rows[g].BaseAnchor = [buildAnchor(mid(x) + a.XCoordinate - mid(o), a.YCoordinate + (x.yMax - o.yMax if height.get(i) == 230 else x.yMin - o.yMin))
                                  if a and height.get(i) in (220, 230) else None for i, a in enumerate(rows[cmap[0x6F]].BaseAnchor)]
        st.BaseCoverage.glyphs = sorted(rows, key=ids.__getitem__)
        st.BaseArray.BaseRecord = [rows[g] for g in st.BaseCoverage.glyphs]
        st.BaseArray.BaseCount = len(rows)


def buildMarkMarkPosSubtable(marks, onto, ids):
    a, b = buildMarkBasePosSubtable(marks, onto, ids), ot.MarkMarkPos()
    b.Format, b.ClassCount = 1, a.ClassCount
    b.Mark1Coverage, b.Mark1Array, b.Mark2Coverage = a.MarkCoverage, a.MarkArray, a.BaseCoverage
    b.Mark2Array = ot.Mark2Array()
    b.Mark2Array.Mark2Record = []
    for r in a.BaseArray.BaseRecord:
        m = ot.Mark2Record()
        m.Mark2Anchor = r.BaseAnchor
        b.Mark2Array.Mark2Record.append(m)
    b.Mark2Array.Mark2Count = len(b.Mark2Array.Mark2Record)
    return b


def stack(font):
    """A second accent goes on top of the first when they come from different fonts. Within one font its own rules do that."""
    cmap, glyf, k, ids = font.getBestCmap(), font["glyf"], font["head"].unitsPerEm / 1000, font.getReverseGlyphMap()
    groups = {}
    for c, g in cmap.items():
        if c in ACCENTS or 0x1AB0 <= c <= 0x1AFF and not 0x1AC1 <= c <= 0x1AC4 or 0x2DE0 <= c <= 0x2DFF or c in (0xA66F, *range(0xA674, 0xA67E), 0xA69E, 0xA69F):
            x, donor = glyf[g], re.match(r"s\d+\.", g)
            if categories().get(c) == "Mn" and unicodedata.combining(chr(c)) in (0, 230) and c != 0x34F and x.numberOfContours:
                mid = (x.xMin + x.xMax) // 2
                # Liberation has U+0487 but no rule for it.
                groups.setdefault(c if c == 0x487 else donor and donor[0], {})[g] = (0, buildAnchor(mid, min(round(540 * k), x.yMin - round(60 * k)))), {0: buildAnchor(mid, x.yMax)}
    rules = [buildMarkMarkPosSubtable({g: v[0] for g, v in own.items()}, {g: v[1] for d, other in groups.items() if d != donor for g, v in other.items()}, ids)
             for donor, own in groups.items()]
    add_lookup(font, buildLookup(rules), ("DFLT", "latn", "cyrl", "grek"))


def attach_like(font, pairs):
    """Give a mark the places that a mark of the same kind already has. pairs: new -> known."""
    cmap, glyf, ids, gdef = font.getBestCmap(), font["glyf"], font.getReverseGlyphMap(), font["GDEF"].table
    for new, known in pairs.items():
        a, b = cmap[new], cmap[known]
        x, y, below, hits = glyf[a], glyf[b], known in (0x650, 0x5B0), 0
        shift = x.yMax - y.yMax if below else x.yMin - y.yMin
        for st in subtables(font):
            cov, arr = (("Mark1Coverage", "Mark1Array") if type(st).__name__ == "MarkMarkPos" else ("MarkCoverage", "MarkArray"))
            if not hasattr(st, arr) or b not in getattr(st, cov).glyphs:
                continue
            cov, arr = getattr(st, cov), getattr(st, arr)
            recs = dict(zip(cov.glyphs, arr.MarkRecord))
            rec = copy.deepcopy(recs[b])
            rec.MarkAnchor = buildAnchor((x.xMin + x.xMax) // 2, rec.MarkAnchor.YCoordinate + shift)
            recs[a] = rec
            cov.glyphs = sorted(recs, key=ids.__getitem__)
            arr.MarkRecord = [recs[g] for g in cov.glyphs]
            arr.MarkCount = len(recs)
            hits += 1
        assert hits, f"no place for U+{new:04X}"
        be_mark(font, a)
        if getattr(gdef, "MarkAttachClassDef", None) and b in gdef.MarkAttachClassDef.classDefs:
            gdef.MarkAttachClassDef.classDefs[a] = gdef.MarkAttachClassDef.classDefs[b]
        for cov in getattr(getattr(gdef, "MarkGlyphSetsDef", None), "Coverage", None) or []:
            if b in cov.glyphs:
                cov.glyphs = sorted({*cov.glyphs, a}, key=ids.__getitem__)


def overlay(font):
    """Two marks that sit in the middle of the letter: a Hebrew dot and an Arabic stroke."""
    cmap, glyf = font.getBestCmap(), font["glyf"]
    middle = lambda g: buildAnchor((glyf[g].xMin + glyf[g].xMax) // 2, (glyf[g].yMin + glyf[g].yMax) // 2)
    arabic = {g for st in subtables(font) if type(st).__name__ == "MarkBasePos" and cmap[0x64E] in st.MarkCoverage.glyphs for g in st.BaseCoverage.glyphs}
    hebrew = {g for c, g in cmap.items() if 0x5D0 <= c <= 0x5EA or 0xFB1D <= c <= 0xFB4F and categories()[c] == "Lo"}
    for mark, letters, tag in ((0x5C9, hebrew, "hebr"), (0x10EFC, arabic, "arab")):
        be_mark(font, cmap[mark])
        add_marks(font, {cmap[mark]: (0, middle(cmap[mark]))}, {g: {0: middle(g)} for g in letters if glyf[g].numberOfContours}, (tag,))


def is_tall(path):
    """Scripts that stack or hang low, such as Cuneiform, need lines much taller than usual."""
    font = TTFont(path, lazy=True)
    return (font["hhea"].ascent - font["hhea"].descent) / font["head"].unitsPerEm > 1.6


def rule_count(path):
    font = TTFont(path, lazy=True)
    return sum(l.SubTableCount or len(l.SubTable) for l in font["GSUB"].table.LookupList.Lookup) if "GSUB" in font else 0


def design(path):
    return path.stem.split("-")[0].replace("Serif", "").replace("Sans", "")


@functools.cache
def extended_bins(family, style):
    """Split the extended scripts into files that stay under the limits on glyphs and on shaping rules.

    A merged file takes the tallest line spacing in it, so tall scripts are kept apart from the rest."""
    closed, bins, last = [], [], None
    broad = lambda p: p.stem.startswith(tuple(BROAD))
    parts = choose(family, style, "extended")
    own = lambda p: p.stem.startswith(tuple(ONLY_FROM))  # Egyptian gets a file of its own, last so the others keep their numbers
    for path, cps in sorted((x for x in parts if not broad(x[0]) and not own(x[0])), key=lambda p: (is_tall(p[0]), p[0])):
        n, rules_ = TTFont(path, lazy=True)["maxp"].numGlyphs, rule_count(path)
        script = design(path)  # rules of two fonts for one script would mix
        if last is False and is_tall(path):
            closed, bins = bins, []
        last = is_tall(path)
        # Very large fonts (SignWriting) get a file of their own: their shaping
        # tables are too big to pack together with others.
        home = None if n > 20000 else next((b for b in bins if b[0] + n <= 15000 and b[2] + rules_ <= 6500
                                                      and script not in {design(p) for p, _ in b[1]}), None)
        if home is None:
            bins.append(home := [0, [], 0])
        home[0] += n
        home[2] += rules_
        home[1].append((path, cps))
    egypt = [x for x in parts if own(x[0])]
    # Letters from the fonts that cover many scripts join the file that has the rest of their script.
    sc, all_bins = scripts(), closed + bins + [[sum(len(c) for _, c in egypt), egypt, 0]]
    homes = {s: b for b in all_bins for _, cps in b[1] for c in cps for s in sc.get(c, ()) if len(sc[c]) == 1}
    smallest = min(closed + bins, key=lambda b: b[0])
    for path, cps in (x for x in parts if broad(x[0])):
        for b in all_bins:
            here = {c for c in cps if next((homes[s] for s in sorted(sc.get(c, ())) if s in homes), smallest) is b}
            if here:
                b[0] += len(here)
                b[1].append((path, here))
    assert all(b[0] <= 65000 for b in all_bins)
    return [b[1] for b in all_bins]


def extended(family, style, index):
    merged, parts = ROOT / f"build/merged-{family}Plus{index}-{style}.ttf", extended_bins(family, style)[index]
    if not (MARKS_ONLY and merged.exists()):
        font = merge(None, parts, 1000)
        # A space of its own, so an app that uses this file alone shows no boxes and the rules see past it.
        font["glyf"]["space"], font["hmtx"]["space"] = TTGlyphPen(None).glyph(), (278 if family == "Sans" else 250, 0)
        if not font["glyf"][".notdef"].numberOfContours:  # the first donor leaves a gap for a character it lacks
            box = TTGlyphPen(None)
            rect(box, 60, -80, 640, 740)
            rect(box, 110, -30, 590, 690, hole=True)
            font["glyf"][".notdef"], font["hmtx"][".notdef"] = box.glyph(), (700, 60)
        font.setGlyphOrder(list(font["glyf"].glyphOrder))
        for c, g in font.getBestCmap().items():  # a few hieroglyphs are drawn wider than their space
            if 0x13000 <= c < 0x14400 and font["glyf"][g].numberOfContours and (width := font["hmtx"][g][0]):
                sign = font["glyf"][g]
                left, right = 20 - sign.xMin if sign.xMin < 0 else 0, sign.xMax + 20 - width if sign.xMax > width else 0
                if left:
                    sign.coordinates.translate((left, 0))
                    sign.recalcBounds(font["glyf"])
                font["hmtx"][g] = (width + left + right, sign.xMin)
        for t in font["cmap"].tables:
            if t.isUnicode() and t.format != 14:
                t.cmap.update({0x20: "space", 0xA0: "space"})
        font.save(merged)
    font = TTFont(merged)
    note = apply_marks(font, family, TTFont(CORE / f"Liberation{family}-{style}.ttf"))
    tidy(font)
    name = f"Lookalike {family} Plus" + (f" {index + 1}" if index else "")
    ps = set_names(font, name, style, short_credit(CORE_CREDIT + credits(p for p, _ in parts)))
    return ps, save(font, ps), note


def cjk(family, style):
    # Already at the glyph limit, so only its character map and names change.
    font = TTFont(ROOT / f"sources/noto-cjk/Noto{family}CJKsc-{style}.otf")
    sc, moved = scripts(), COPYING | set(han_copies())
    keep = lambda c: bool(sc.get(c, set()) & CJK) or 0x2E80 <= c <= 0x33FF or 0xFE30 <= c <= 0xFE4F or 0xFF00 <= c <= 0xFFEF or 0x1F200 <= c <= 0x1F2FF
    # Shared symbols, such as box drawing, that the main file does not have.
    main = set(TTFont(CORE / f"Liberation{family}-{style}.ttf", lazy=True).getBestCmap()).union(*(c for _, c in choose(family, style, "everyday")))
    spare = {c for c in font.getBestCmap() if "Common" in sc.get(c, ()) and c not in main and c not in emoji()}
    latin = {c for c in font.getBestCmap() if "Latin" in sc.get(c, ()) and c >= 0xFF00} | set(range(0xFF10, 0xFF1A))
    # Blank Hangul fillers hide things; the main file labels them. A space keeps the file usable alone.
    space = font.getBestCmap()[0x20]
    latin |= {0x3164, 0xFFA0}
    for t in font["cmap"].tables:
        if t.format != 14:
            t.cmap = {c: g for c, g in t.cmap.items() if (keep(c) or c in spare) and c not in latin and c not in moved}
            t.cmap.update({0x20: space, 0xA0: space})
    ps = set_names(font, f"Lookalike {family} CJK", style, font["name"].getDebugName(0))
    top = font["CFF "].cff[0]
    font["CFF "].cff.fontNames = [ps]
    top.FullName, top.FamilyName = f"Lookalike {family} CJK {style}", f"Lookalike {family} CJK"
    if "DSIG" in font:
        del font["DSIG"]
    tidy(font)
    font["OS/2"].ulCodePageRange1 |= CODE_PAGES
    font["OS/2"].recalcUnicodeRanges(font)
    font["OS/2"].usFirstCharIndex = 0x20
    font.save(ROOT / f"dist/{ps}.otf")
    return ps, font["maxp"].numGlyphs, f"{len(font.getBestCmap())} characters mapped"


def han(family, style, index):
    """Rare Chinese characters and radical signs: one file up to U+2FFFF, one from U+30000,
    and one for Seal script.

    A character that passes for a more common one is cut out of a block. Built glyph by
    glyph, because the donors have no shaping rules and two of them fill a file."""
    base = TTFont(ROOT / f"sources/noto-cjk/Noto{family}CJKsc-{style}.otf", lazy=True)
    copies, glyphs, widths, cmap, used = han_copies(), {}, {}, {}, []
    box, blank = TTGlyphPen(None), TTGlyphPen(None).glyph()
    rect(box, 60, -80, 940, 840)
    rect(box, 110, -30, 890, 790, hole=True)
    glyphs[".notdef"], widths[".notdef"] = box.glyph(), 1000
    glyphs["space"], widths["space"] = blank, 278 if family == "Sans" else 250
    cmap.update({0x20: "space", 0xA0: "space"})
    for path, cps in rare_han(family):
        cps = sorted(c for c in cps if (c >= 0x30000) + (c in SEAL[1]) == index)
        if not cps:
            continue
        used.append(path)
        font = TTFont(path)
        names, shapes, z = font.getBestCmap(), font.getGlyphSet(), 1000 / font["head"].unitsPerEm
        # Seal script is drawn small. Enlarge it around the middle of its square to match Chinese beside it.
        grow = SEAL_SIZE if path.stem.startswith(SEAL[0]) else 1
        for c in cps:
            g = f"u{c:04X}"
            rec, pen = DecomposingRecordingPen(shapes), TTGlyphPen(None)
            if "CFF " in font:
                shapes[names[c]].draw(Cu2QuPen(rec, 1.0, reverse_direction=True))
            else:
                shapes[names[c]].draw(rec)
            width = round(font["hmtx"][names[c]][0] * z)
            if c in copies:
                ink, area = BoundsPen(None), AreaPen(None)
                rec.replay(ink)
                rec.replay(area)
                x0, y0, x1, y1 = (v * z for v in ink.bounds)
                fit = min(grow, 860 / (x1 - x0), 900 / (y1 - y0))  # a rim on every side
                dx, dy = width / 2 - (x0 + x1) / 2 * fit, 380 - (y0 + y1) / 2 * fit if grow != 1 else (y0 + y1) / 2 * (1 - fit)
                dy = min(max(dy, -100 - y0 * fit), 860 - y1 * fit)
                rect(pen, 20, -120, width - 20, 880)
                # The shape must run against the block to be cut out of it. A few donor outlines run the wrong way round.
                cut = TransformPen(pen, (z * fit, 0, 0, z * fit, dx, dy))
                if c in SEAL[1]:  # drawn as separate strokes, which would fill the block again where they cross
                    lines = Lines()
                    rec.replay(TransformPen(lines, (z * fit, 0, 0, z * fit, dx, dy)))
                    for line in union(lines.out):
                        pen.moveTo(line[0])
                        for p in line[1:]:
                            pen.lineTo(p)
                        pen.closePath()
                else:
                    rec.replay(cut if area.value > 0 else ReverseContourPen(cut))
                g = f"spoof.u{c:04X}"
            else:
                rec.replay(TransformPen(pen, (z * grow, 0, 0, z * grow, 500 * (1 - grow), 380 - SEAL_MIDDLE * grow if grow != 1 else 0)))
            glyphs[g], widths[g], cmap[c] = pen.glyph(), width, g
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(list(glyphs))
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    table = fb.font["glyf"]
    fb.setupHorizontalMetrics({g: (w, getattr(table[g], "xMin", 0)) for g, w in widths.items()})
    up, down = base["hhea"].ascent, base["hhea"].descent
    fb.setupHorizontalHeader(ascent=up, descent=down)
    fb.setupVerticalMetrics({g: (1000, 880 - getattr(table[g], "yMax", 880)) for g in glyphs})
    fb.setupVerticalHeader(ascent=500, descent=-500)
    fb.setupNameTable({})
    fb.setupOS2(sTypoAscender=880, sTypoDescender=-120, usWinAscent=up, usWinDescent=-down, usWeightClass=400, fsSelection=64)
    fb.setupPost(keepGlyphNames=False)
    font = fb.font
    ps = set_names(font, f"Lookalike {family} CJK {index + 2}", style, short_credit(credits(used)))
    tidy(font)
    font["OS/2"].ulCodePageRange1 = CODE_PAGES
    return ps, save(font, ps), f"{sum(g.startswith('spoof.') for g in glyphs)} marked"


def run(job, marks_only):
    global MARKS_ONLY
    MARKS_ONLY = marks_only
    t = time.time()
    ps, n, note = globals()[job[0]](*job[1:])
    return f"{ps}: {n:,} glyphs {note} ({time.time() - t:.0f}s)"


if __name__ == "__main__":
    import logging
    logging.disable(logging.WARNING)
    jobs = [("everyday", f, s) for f in ("Sans", "Serif") for s in ("Regular", "Bold")]
    jobs += [("extended", f, "Regular", i) for f in ("Sans", "Serif") for i in range(len(extended_bins(f, "Regular")))]
    jobs += [("cjk", f, s) for f in ("Sans", "Serif") for s in ("Regular", "Bold")]
    jobs += [("han", f, "Regular", i) for f in ("Sans", "Serif") for i in (0, 1, 2)]
    only = [a for a in sys.argv[1:] if a != "marks"] or (["everyday", "extended"] if MARKS_ONLY else [])
    jobs = [j for j in jobs if not only or j[0] in only]
    with ProcessPoolExecutor(6) as pool:
        for f in [pool.submit(run, j, MARKS_ONLY) for j in jobs]:
            print(f.result(), flush=True)
    used = {p for f in ("Sans", "Serif") for s in ("Regular", "Bold") for p, _ in choose(f, s, "everyday")}
    plus = {p for f in ("Sans", "Serif") for p, _ in choose(f, "Regular", "extended")}
    write_license(ROOT / "dist/LICENSE-Lookalike-Sans-Serif.txt", CORE_NOTICE + credits(used))
    write_license(ROOT / "dist/LICENSE-Lookalike-Plus.txt", CORE_NOTICE + credits(plus))  # the labels are Liberation letters
    write_license(ROOT / "dist/LICENSE-Lookalike-CJK.txt", credits((ROOT / "sources/noto-cjk").glob("*.otf")))
    write_license(ROOT / "dist/LICENSE-Lookalike-CJK-rare.txt", credits({p for f in ("Sans", "Serif") for p, _ in rare_han(f)}))
