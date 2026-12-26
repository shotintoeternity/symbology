"""Build one font collection that has every character in Unicode, and sets of symbols from outside it.

  build.py            fetch the extra sources, build all parts, fill the gaps, pack the collection
  build.py finish     only redo the gap file, the collection and the reports (after drawing a glyph)

A font holds at most 65,535 glyphs and Unicode has more than 170,000 characters, so the
result is a collection: one .ttc file with several fonts in it. symbology.css joins the same
parts under one font name for web pages.

To replace a glyph, draw symbology/glyphs/<code point>.svg, such as 10D40.svg, and run
"build.py finish", which needs one full build first. The viewBox is the glyph's space: 1000 units tall, baseline at y = 880.
"""
import collections, functools, hashlib, json, math, pathlib, shutil, sys, time, unicodedata, zipfile
from concurrent.futures import ProcessPoolExecutor, as_completed
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import build_family as bf, sources as src
import uharfbuzz as hb
from build_text import fix_mark_classes, set_names as named
from build import rect
from get_sources import fetch
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.otlLib.builder import (buildAnchor, buildCoverage, buildLookup, buildMarkBasePosSubtable,
                                      buildSingleSubstSubtable)
from fontTools.svgLib import SVGPath
from fontTools.svgLib.path import parse_path
from fontTools.ttLib import TTCollection, TTFont
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable
from fontTools.ttLib.tables import otTables
from fontTools.varLib.instancer import instantiateVariableFont

NAME, VERSION = "Symbology", "0.2"  # its own number: Lookalike has another
STYLE = "Sans"
ROOT, OUT, EXTRA, GLYPHS = bf.ROOT, bf.ROOT / "dist/symbology", bf.ROOT / "sources/symbology", HERE / "glyphs"
FONTS = ROOT / "fonts"
OUTLINES = ["NotoEmoji.ttf", "AlariXuwasunJurchen-Regular.otf", "Catrinity.otf"]
# Sets from outside Unicode. Each is a font of its own in the collection. It keeps the codes its field uses, and since
# those clash, every character also has a code that is unique here: BASE + STEP * place in this list + (code - E000).
# Conlangs keep their codes in planes 15 and 16, which their registry assigns. Add new sets at the end, so the codes never change.
SETS = [("Music", "Bravura.otf"), ("Medieval", "Junicode.ttf"), ("Conlangs", "FairfaxHD.ttf"),
        ("Sign Language", "HamNoSysUnicode.ttf"), ("Weather", "weather.tsv"),  # weather.py makes weather.tsv
        ("Symbols", "symbols.tsv")]  # drawings.py makes symbols.tsv. Its codes are the last free block, so new sets of ours go in here
BASE, STEP = 0x104000, 0x2000
# These two sets are not under the Open Font License like the rest. Each is a font of its own, so it keeps its license.
CC_BY = {"Sign Language": ("HamNoSys 4.1.7 by Thomas Hanke, Universität Hamburg (https://doi.org/10.25592/uhhfdm.9725), licensed under CC BY 4.0. "
                           "Changed for Symbology: outlines only, with additional codes.",),
         "Weather": ("Copyright (C) 2013-2021 OGC Meteorology and Oceanography Domain Working Group. "
                     "World Weather Symbols by the World Meteorological Organization and the OGC Meteorology and Oceanography Domain Working Group "
                     "(https://github.com/OGCMetOceanDWG/WorldWeatherSymbols), licensed under CC BY 4.0. Changed for Symbology: lines and arrows "
                     "turned into filled outlines, and the digits drawn again.",)}
# Styles: a script in a hand from its own tradition. Each is a font of its own in the collection, chosen by name, such as
# "Symbology Khmer Moul". It keeps its joining rules. (script, style, source, the blocks it has to cover)
KHMER = (range(0x1780, 0x1800), range(0x19E0, 0x1A00))
STYLES = [("Khmer", n, f"Khmer{n}.ttf", KHMER) for n in ("Moul", "Moulpali", "Bokor", "Angkor", "Fasthand", "Metal", "Taprom", "Flame")]
# These are named for the tradition, not for the font. They get no characters from elsewhere, since a borrowed letter would not join.
STYLED = {"Arabic": "Naskh Nastaliq Ruqaa Kufi OldKufi Kano Poster Floriated",
          "Hebrew": "Book Rashi Solitreo Crowned",
          "Syriac": "Serto Madnhaya",
          "Devanagari": "Book Jain Signpainter Plump Handwriting",
          "Bengali": "Book Lettering",
          "Gurmukhi": "Book Lettering",
          "Gujarati": "Handwriting Signpainter Inline",
          "Odia": "Book",
          "Tamil": "Book Handwriting",
          "Telugu": "Book Lettering Ornamental",
          "Kannada": "Book Lettering",
          "Malayalam": "Handwriting",
          "Sinhala": "Book Stencil",
          "Thai": "Rattanakosin Swash Pen",
          "Lao": "Book",
          "Lanna": "Book",
          "Burmese": "Book",
          "Tibetan": "Uchen Ume",
          "PhagsPa": "Tibetan",
          "Ethiopic": "Book",
          "Georgian": "Book Vines",
          "Armenian": "Book Birds",
          "Chinese": "Seal Bird Kaishu Xingshu Caoshu",
          "Japanese": "Brush Hentaigana",
          "Korean": "Brush Myeongjo",
          "Latin": "Fraktur Uncial Foundational Roman Spencerian Needlepoint Insular",
          "Greek": "Book",
          "Cyrillic": "Ustav Slavonic Handwriting Beasts",
          "Glagolitic": "Manuscript",
          "Newa": "Ranjana",
          "Nushu": "Traditional",
          "Adlam": "Lettering",
          "TaiViet": "Traditional"}
STYLES += [(script, style, f"{script}{style}.ttf", ()) for script, styles in STYLED.items() for style in styles.split()]
# Styles we drew: our outlines, from ornaments/<style>.tsv, in a copy of this font. The letters we did not draw stay as they are there.
DRAWN = {"ChineseSeal.ttf": "../extra/Sealie-Regular.ttf", "ChineseBird.ttf": "../extra/Sealie-Regular.ttf", "CyrillicBeasts.ttf": "CyrillicSlavonic.ttf",
         "KhmerFlame.ttf": "KhmerMoul.ttf", "LatinInsular.ttf": "LatinUncial.ttf", "ArabicFloriated.ttf": "ArabicKufi.ttf", "HebrewCrowned.ttf": "HebrewBook.ttf",
         "ArmenianBirds.ttf": "ArmenianBook.ttf", "GeorgianVines.ttf": "GeorgianBook.ttf"}
STYLES = [(script, style, DRAWN.get(f, f), blocks) for script, style, f, blocks in STYLES]
# Drawn characters that only work in the same font as the rest of their script, and a letter of it: marks, and letters that join.
CROWNS = range(0x10ED9, 0x10EEF)  # Arabic crown letters: they join the letter after them
JOIN = {0x113D2: 0x11392, 0x11DF0: 0x995, 0x11DF1: 0x995, **dict.fromkeys(CROWNS, 0x628), **dict.fromkeys([0x860, 0x862, 0x863, 0x864, 0x865, 0x867, 0x868, 0x869, 0x86A], 0x712)}
BITMAPS = ["unifont.otf", "unifont_upper.otf"]  # pixel drawings: they hold the place until someone draws the glyph
# Characters that Unicode defines as blank although they count as letters or symbols.
BLANK = {0x115F, 0x1160, 0x17B4, 0x17B5, 0x2800, 0x3164, 0xFFA0, 0x1D159, 0x16FE4, 0x34F, *range(0x180B, 0x1810),
         0x13441, 0x13442,  # Egyptian blanks
         0x11D45, 0x11D97}  # Gondi viramas: they join letters and are not seen
SPACES = {0x2000: 500, 0x2001: 1000, 0x2002: 500, 0x2003: 1000, 0x2004: 333, 0x2005: 250, 0x2006: 167, 0x2007: 556,
          0x2008: 278, 0x2009: 200, 0x200A: 100, 0x202F: 200, 0x205F: 222, 0x3000: 1000, 0x20: 278, 0xA0: 278}


# The parts come from the code in scripts/, minus the step that puts letters in blocks. That step is switched off here by
# putting other functions in its place, so stop if a name has changed. finish() checks that no marks got into a part.
for module, name in ((bf, "apply_marks"), (bf, "set_names"), (bf, "han_copies"), (src, "han_copies")):
    assert callable(getattr(module, name, None)), f"scripts/{module.__name__}.py has no {name} any more. Update symbology/build.py"


def no_marks(font, family, main=None):
    fix_mark_classes(font)
    return ""


def own_name(font, name, style, credit):
    name = name.replace(f"Lookalike {STYLE}", NAME)
    assert name.startswith(NAME), f"{name}: this part would get the name of a Lookalike font"
    ps = named(font, name, style, credit)
    font["name"].setName(f"{VERSION};{ps}", 3, 3, 1, 0x409)
    font["name"].setName(f"Version {VERSION}", 5, 3, 1, 0x409)
    font["head"].fontRevision = float(VERSION)
    return ps


bf.apply_marks, bf.set_names = no_marks, own_name
bf.han_copies = src.han_copies = lambda: {}


@functools.cache
def notices():
    """What the license file of each extra source says, where we have it. The font itself often leaves out the reserved names."""
    return {e.get("as", e["path"]): e["notice"] for e in json.loads((HERE / "sources.json").read_text("utf-8")) if "notice" in e}


def credits(paths, own=False):
    """The copyright line of every font used. With own, also the one inside the font, if that says something else."""
    lines = set()
    for p in paths:
        notice = notices().get(p.name) if p.parent == EXTRA else None
        if notice:
            lines.add(notice)
        if own or not notice:
            found = [c for c in bf.credits([p]) if c != p.name]
            assert found or notice, f"{p.name} has no copyright line. Add a notice to its entry in sources.json"
            lines |= set(found)
    return sorted(lines)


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


def write_part(path, drop, guests):
    """Copy a finished part, without the characters that another part draws better."""
    font = TTFont(path)
    if "CFF " in font:
        font["CFF "].cff[0].FullName = font["name"].getDebugName(4)
        font["CFF "].cff[0].FamilyName = font["name"].getDebugName(1)
    for t in font["cmap"].tables:
        if t.isUnicode() and t.format != 14:
            t.cmap = {c: g for c, g in t.cmap.items() if c not in drop}
    settle(font, guests)
    if path.stem == f"{NAME}-Regular":
        fix_accents(font)
    font.save(OUT / path.name)


def settle(font, guests):
    """Add drawn characters to the font that has the rest of their script, with their joined forms."""
    best, added = font.getBestCmap(), {}
    for (c, form), (glyph, width) in guests.items():
        if JOIN[c] not in best or "glyf" not in font:
            continue
        z, pen, g = font["head"].unitsPerEm / 1000, TTGlyphPen(None), f"drawn.u{c:04X}{form and '.' + form}"
        glyph.draw(TransformPen(pen, (z, 0, 0, z, 0, 0)), None)
        font["glyf"][g] = new = pen.glyph()
        new.recalcBounds(font["glyf"])
        font["hmtx"][g] = (round(width * z), new.xMin)
        font["GDEF"].table.GlyphClassDef.classDefs[g] = 1 if width else 3
        added[c, form] = g
        for t in font["cmap"].tables if not form else ():
            if t.isUnicode() and (t.format == 12 or t.format == 4 and c < 0x10000):
                t.cmap[c] = g
    joined = {k: g for k, g in added.items() if k[1]}
    if not joined:
        return
    gsub, gpos = font["GSUB"].table, font["GPOS"].table

    def lookups(table, tag):
        script = next(r.Script for r in table.ScriptList.ScriptRecord if r.ScriptTag == "syrc")
        found = {i for f in script.DefaultLangSys.FeatureIndex if table.FeatureList.FeatureRecord[f].FeatureTag == tag for i in table.FeatureList.FeatureRecord[f].Feature.LookupListIndex}
        return [getattr(t, "ExtSubTable", t) for i in sorted(found) for t in table.LookupList.Lookup[i].SubTable]
    for (c, form), g in joined.items():
        if c not in CROWNS:
            lookups(gsub, form)[0].mapping[added[c, ""]] = g
    # The crown letters get a rule of their own, since Arabic shares its rules between forms
    crowns = {added[c, ""]: g for (c, _), g in joined.items() if c in CROWNS}
    if crowns:
        rule = len(gsub.LookupList.Lookup)
        gsub.LookupList.Lookup.append(buildLookup([buildSingleSubstSubtable(crowns)]))
        gsub.LookupList.LookupCount = rule + 1
        arab = next(r.Script for r in gsub.ScriptList.ScriptRecord if r.ScriptTag == "arab")
        for i in {i for lang in [arab.DefaultLangSys, *(r.LangSys for r in arab.LangSysRecord)] if lang for i in lang.FeatureIndex}:
            f = gsub.FeatureList.FeatureRecord[i]
            if f.FeatureTag == "init" and rule not in f.Feature.LookupListIndex:  # languages may share one list
                f.Feature.LookupListIndex = [*f.Feature.LookupListIndex, rule]
                f.Feature.LookupCount = len(f.Feature.LookupListIndex)
    letters = [g for (c, _), g in added.items() if 0x860 <= c <= 0x86A]
    like, glyf = best[0x712], font["glyf"]
    for t in lookups(gpos, "mark"):  # vowel signs: as far above or below the letter as they are on beth
        if t.LookupType != 4 or like not in t.BaseCoverage.glyphs:
            continue
        model = t.BaseArray.BaseRecord[t.BaseCoverage.glyphs.index(like)]
        for g in letters:
            record = otTables.BaseRecord()
            record.BaseAnchor = []
            for a in model.BaseAnchor:
                over = a and a.YCoordinate > (glyf[like].yMin + glyf[like].yMax) / 2
                record.BaseAnchor.append(a and buildAnchor((glyf[g].xMin + glyf[g].xMax) // 2, a.YCoordinate + (max(0, glyf[g].yMax - glyf[like].yMax) if over else min(0, glyf[g].yMin - glyf[like].yMin))))
            t.BaseCoverage.glyphs.append(g)
            t.BaseArray.BaseRecord.append(record)
        t.BaseArray.BaseCount = len(t.BaseArray.BaseRecord)


def fix_accents(font):
    """Make room for a second accent. Many languages of Africa and the Americas put two on a letter, and the rules in
    Liberation place the second one where the first already is. They also leave the dot on i and j, and skip some letters."""
    cmap, glyf, pos = font.getBestCmap(), font["glyf"], font["GPOS"].table
    lookups = [(l, [getattr(s, "ExtSubTable", s) for s in l.SubTable]) for l in pos.LookupList.Lookup]
    grave, cedilla = cmap[0x300], cmap[0x327]
    top, low = (next(s for l, subs in lookups for s in subs if s.LookupType == 4 and m in s.MarkCoverage.glyphs and cmap[0x49 if m == grave else 0x43] in s.BaseCoverage.glyphs)
                for m in (grave, cedilla))
    above = top.MarkArray.MarkRecord[top.MarkCoverage.glyphs.index(grave)].Class
    dotted = {cmap[0x69]: cmap[0x131], cmap[0x6A]: cmap[0x237]}
    for g, rec in zip(top.BaseCoverage.glyphs, top.BaseArray.BaseRecord):
        a = rec.BaseAnchor[above]
        if a and g not in dotted:
            a.YCoordinate = max(a.YCoordinate, glyf[g].yMax + 70)
    # Letters without anchors: Georgian, some Greek and Coptic, and capitals with a cedilla
    placed = {g for _, subs in lookups for s in subs if s.LookupType == 4 and grave in s.MarkCoverage.glyphs for g in s.BaseCoverage.glyphs}
    letters = {c: g for c, g in cmap.items() if src.categories().get(c, "")[:1] == "L" and glyf[g].numberOfContours}
    middle = lambda g: (glyf[g].xMin + glyf[g].xMax) // 2
    kinds = [r.Class for r in top.MarkArray.MarkRecord]
    marks = {g: (r.Class, r.MarkAnchor) for g, r in zip(top.MarkCoverage.glyphs, top.MarkArray.MarkRecord)}
    bare = {g: {k: buildAnchor(middle(g), max(glyf[g].yMax + 70, 1200) if k == above else min(glyf[g].yMin, 0) - 60) for k in set(kinds)}
            for c, g in letters.items() if g not in placed and (0x10A0 <= c < 0x1100 or 0x1C90 <= c < 0x1CC0 or 0x370 <= c < 0x400 or 0x2C80 <= c < 0x2D00)}
    have = set(low.BaseCoverage.glyphs)
    under = {g: {0: buildAnchor(middle(g), 0)} for c, g in letters.items()
             if g not in have and (0x41 <= c <= 0x5A or 0x61 <= c <= 0x7A or 0xC0 <= c <= 0x24F) and glyf[g].yMin > -60}
    new = []
    for m, bases in ((marks, bare), ({cedilla: (0, low.MarkArray.MarkRecord[low.MarkCoverage.glyphs.index(cedilla)].MarkAnchor)}, under)):
        pos.LookupList.Lookup.append(buildLookup([buildMarkBasePosSubtable(m, bases, font.getReverseGlyphMap())]))
        new.append(len(pos.LookupList.Lookup) - 1)
    pos.LookupList.LookupCount = len(pos.LookupList.Lookup)
    records = pos.FeatureList.FeatureRecord
    scripts = {r.ScriptTag: r.Script for r in pos.ScriptList.ScriptRecord}
    latin = {records[i].FeatureTag: i for i in scripts["latn"].DefaultLangSys.FeatureIndex}
    for tag in ("latn", "geor", "grek", "copt"):
        if tag not in scripts:
            continue
        for lang in [scripts[tag].DefaultLangSys] + [r.LangSys for r in scripts[tag].LangSysRecord]:
            if lang and not any(records[i].FeatureTag == "mark" for i in lang.FeatureIndex):
                lang.FeatureIndex += [latin["mark"], latin["mkmk"]]
                lang.FeatureCount = len(lang.FeatureIndex)
            for i in lang.FeatureIndex if lang else ():
                f = records[i].Feature
                if records[i].FeatureTag == "mark" and new[0] not in f.LookupListIndex:
                    f.LookupListIndex += new
                    f.LookupCount = len(f.LookupListIndex)
    # i and j lose their dot under an accent, also when a mark below stands between them
    sub, ids = font["GSUB"].table, font.getReverseGlyphMap()
    combining = lambda kind: sorted({g for c, g in cmap.items() if c < 0x2000 and unicodedata.combining(chr(c)) == kind}, key=ids.get)
    cover = lambda glyphs: buildCoverage(glyphs, ids)
    swap, rules = len(sub.LookupList.Lookup), []
    for ahead in ([combining(230)], [combining(220) + [cedilla], combining(230)]):
        rule = otTables.ChainContextSubst()
        rule.Format = 3
        rule.BacktrackCoverage, rule.InputCoverage, rule.LookAheadCoverage = [], [cover(sorted(dotted, key=ids.get))], [cover(g) for g in ahead]
        rec = otTables.SubstLookupRecord()
        rec.SequenceIndex, rec.LookupListIndex = 0, swap
        rule.SubstLookupRecord = [rec]
        rules.append(rule)
    sub.LookupList.Lookup += [buildLookup([buildSingleSubstSubtable(dotted)]), buildLookup(rules)]
    for r in sub.FeatureList.FeatureRecord:
        if r.FeatureTag == "ccmp" and r.Feature.LookupListIndex and id(r.Feature) in {
                id(sub.FeatureList.FeatureRecord[i].Feature) for t in sub.ScriptList.ScriptRecord if t.ScriptTag == "latn"
                for lang in [t.Script.DefaultLangSys] + [x.LangSys for x in t.Script.LangSysRecord] if lang for i in lang.FeatureIndex}:
            r.Feature.LookupListIndex = [*r.Feature.LookupListIndex, swap + 1]


def extra_set(index):
    """One set from outside Unicode, outlines only. Returns, for each symbol, its standard code, unique code and name."""
    name, file = SETS[index]
    if file.endswith(".tsv"):
        return drawn_set(index)
    font = TTFont(EXTRA / file)
    shapes, best, codes = font.getGlyphSet(), font.getBestCmap(), []
    full, _ = inked(font)
    glyphs, widths, cmap = {".notdef": TTGlyphPen(None).glyph()}, {".notdef": 500}, {}
    z = 1000 / font["head"].unitsPerEm
    high = sorted(c for c in full if c >= 0xF0000)
    taken = set() if name == "Conlangs" else set(TTFont(EXTRA / dict(SETS)["Conlangs"], lazy=True).getBestCmap())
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
        cmap[unique] = g
        if c < 0xF0000 or c == unique or c < BASE and c not in taken:  # in planes 15 and 16, never use a code of another set
            cmap[c] = g
        codes.append((c, unique, best[c] if name == "Sign Language" else ""))
    return save_set(name, simple_font(f"{NAME} {name}", glyphs, widths, cmap, [EXTRA / file])), codes


def save_set(name, font):
    path = OUT / f"{NAME}{name.replace(' ', '')}-Regular.ttf"
    if name in CC_BY:
        font["name"].setName(CC_BY[name][0], 13, 3, 1, 0x409)
        font["name"].setName("https://creativecommons.org/licenses/by/4.0/", 14, 3, 1, 0x409)
    if name == "Weather":
        font["name"].setName(CC_BY[name][0].split(". ")[0] + ".", 0, 3, 1, 0x409)
    font.save(path)
    return path.name


def drawn_set(index):
    """A set that comes as a list of outlines. Its field has no codes for it, so it only gets ours."""
    name, file = SETS[index]
    glyphs, widths, cmap, codes = {".notdef": TTGlyphPen(None).glyph()}, {".notdef": 500}, {}, []
    for i, line in enumerate((HERE / file).read_text("utf-8").splitlines()[1:]):
        symbol, meaning, width, outline = line.split("\t")
        unique, pen = BASE + STEP * index + i, TTGlyphPen(None)
        parse_path(outline, Cu2QuPen(pen, 1.0))
        g = f"u{unique:04X}"
        glyphs[g], widths[g], cmap[unique] = pen.glyph(), int(width), g
        codes.append((None, unique, f"{symbol}: {meaning}"))
    return save_set(name, simple_font(f"{NAME} {name}", glyphs, widths, cmap, [])), codes


def perch(font, path, show=True):
    """Set birds and tails on the ends of seal strokes. The first lines of the list draw them, the others say where they go.
    Chinese Seal holds the birds too, without showing them: then the two fonts have the same glyphs, and the collection stores them once."""
    glyf, best = font["glyf"], font.getBestCmap()
    code, new = {g: c for c, g in best.items()}, {}
    for row in path.read_text("utf-8").splitlines():
        name, *cells = row.split("\t")
        if name not in code:
            pen = TTGlyphPen(None)
            parse_path(cells[1], Cu2QuPen(pen, 1.0, reverse_direction=True))
            glyf["bird." + name] = part = pen.glyph()
            part.recalcBounds(glyf)
            font["hmtx"]["bird." + name] = (0, part.xMin)
            continue
        pen = TTGlyphPen(glyf)
        pen.addComponent(name, (1, 0, 0, 1, 0, 0))
        for cell in cells:
            part, x, y, size, lean = cell.split(" ")
            z, a = float(size) / 100, float(lean)
            c, s = z * math.cos(a), z * math.sin(a)
            pen.addComponent("bird." + part, (c, s, -s, c, int(x), int(y)))
        glyf[name + ".bird"] = glyph = pen.glyph()
        glyph.recalcBounds(glyf)
        font["hmtx"][name + ".bird"] = (font["hmtx"][name][0], glyph.xMin)
        new[name] = name + ".bird"
    for t in font["cmap"].tables if show else ():
        t.cmap = {c: new.get(g, g) for c, g in t.cmap.items()}


def ornament(font, path):
    """Put drawn outlines into a font. A name that ends in .crown is an opening letter, for the ss01 feature."""
    best, order, crowns, drawn = font.getBestCmap(), font.getGlyphOrder(), {}, set()
    wider = False
    for row in path.read_text("utf-8").splitlines():
        name, width, d = row.split("\t")
        g = name if name in order or name.endswith(".crown") else best[int(name, 16)]
        pen = TTGlyphPen(None)
        parse_path(d, Cu2QuPen(pen, 1.0, reverse_direction=False))
        font["glyf"][g] = glyph = pen.glyph()
        glyph.recalcBounds(font["glyf"])
        wider = wider or g in font["hmtx"].metrics and abs(int(width) - font["hmtx"][g][0]) > 20
        font["hmtx"][g] = (int(width), glyph.xMin)
        drawn.add(g)
        if g.endswith(".crown"):
            crowns[g[:-6]] = g
            font["GDEF"].table.GlyphClassDef.classDefs[g] = 1
    if wider and "GPOS" in font:  # the old kerning no longer fits
        for r in font["GPOS"].table.FeatureList.FeatureRecord:
            if r.FeatureTag == "kern":
                r.Feature.LookupListIndex, r.Feature.LookupCount = [], 0
    if crowns:
        font["glyf"].glyphOrder = font.glyphOrder = [*dict.fromkeys(font.getGlyphOrder())]
        gsub = font["GSUB"].table
        gsub.LookupList.Lookup.append(buildLookup([buildSingleSubstSubtable(crowns)]))
        gsub.LookupList.LookupCount = len(gsub.LookupList.Lookup)
        record = otTables.FeatureRecord()
        record.FeatureTag, record.Feature = "ss01", otTables.Feature()
        record.Feature.FeatureParams, record.Feature.LookupListIndex, record.Feature.LookupCount = None, [gsub.LookupList.LookupCount - 1], 1
        gsub.FeatureList.FeatureRecord.append(record)
        gsub.FeatureList.FeatureCount = len(gsub.FeatureList.FeatureRecord)
        for s in gsub.ScriptList.ScriptRecord:
            for lang in [s.Script.DefaultLangSys, *(r.LangSys for r in s.Script.LangSysRecord)]:
                if lang:
                    lang.FeatureIndex.append(gsub.FeatureList.FeatureCount - 1)
                    lang.FeatureCount = len(lang.FeatureIndex)


def modern_codes(font):
    """Let modern Chinese text show in seal script. The links are in seal.tsv, which seal.py makes."""
    best = font.getBestCmap()
    new = {int(c, 16): best[int(s, 16)] for c, s in (r.split() for r in (HERE / "seal.tsv").read_text().splitlines())}
    tables = font["cmap"].tables = []
    for number, encoding, codes in ((4, 1, {c: g for c, g in new.items() if c < 0x10000}), (12, 10, {**best, **new})):
        t = CmapSubtable.newSubtable(number)
        t.platformID, t.platEncID, t.language, t.cmap = 3, encoding, 0, codes
        tables.append(t)


def style_font(index, main):
    """A whole font under our name, with the characters it lacks added from the main part."""
    script, style, file, blocks = STYLES[index]
    font, lender = TTFont(EXTRA / file), TTFont(main, lazy=True)
    if "fvar" in font:
        font = instantiateVariableFont(font, {a.axisTag: 400 if a.axisTag == "wght" else a.defaultValue for a in font["fvar"].axes})
    drawn = HERE / f"ornaments/{script}{style}.tsv"
    if f"{script}{style}.ttf" in DRAWN and drawn.exists() and "Sealie" not in file:
        ornament(font, drawn)
    if "Sealie" in file:
        modern_codes(font)
        perch(font, HERE / "ornaments/ChineseBird.tsv", style == "Bird")
    have, lend, shapes = font.getBestCmap(), lender.getBestCmap(), lender.getGlyphSet()
    z, new = font["head"].unitsPerEm / lender["head"].unitsPerEm, {}
    for c in (c for block in blocks for c in block if c in every() and c not in have and c in lend):
        rec, pen, g = DecomposingRecordingPen(shapes), TTGlyphPen(None), f"added.u{c:04X}"
        shapes[lend[c]].draw(rec)
        rec.replay(TransformPen(pen, (z, 0, 0, z, 0, 0)))
        glyph = pen.glyph()
        font["glyf"][g] = glyph
        glyph.recalcBounds(font["glyf"])
        font["hmtx"][g] = (round(lender["hmtx"][lend[c]][0] * z), getattr(glyph, "xMin", 0))
        new[c] = g
    for t in font["cmap"].tables:
        if t.isUnicode() and t.format != 14:
            t.cmap.update({c: g for c, g in new.items() if c < 0x10000 or t.format == 12})
    ps = own_name(font, f"{NAME} {script} {style}", "Regular", bf.short_credit(credits([EXTRA / file, *(lender_sources() if blocks else [])])))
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
    own_name(fb.font, name, "Regular", bf.short_credit(credits(used) or ["Drawn for this font"]))
    bf.tidy(fb.font)
    return fb.font


def read_svg(path):
    """A drawing, with y going up from its top edge, its scale and its width in the font."""
    svg = SVGPath(str(path))
    x, y, w, h = (float(v) for v in svg.root.get("viewBox").replace(",", " ").split())
    rec = DecomposingRecordingPen(None)
    svg.draw(Cu2QuPen(TransformPen(rec, (1, 0, 0, -1, -x, y)), 1.0, reverse_direction=False))
    assert rec.value, f"{path.name}: no outline found. Convert strokes to paths"
    return rec, 1000 / h, w * 1000 / h


def ruled(font):
    """The glyphs that a font's rules change or hang marks on. A drawing in another font would break them."""
    out = set()

    def walk(x):
        if isinstance(x, otTables.Coverage):
            out.update(x.glyphs)
        elif isinstance(x, (list, tuple)):
            for y in x:
                walk(y)
        elif isinstance(x, (otTables.SingleSubst, otTables.MultipleSubst, otTables.AlternateSubst)):
            out.update(getattr(x, "mapping", None) or getattr(x, "alternates", None) or ())
        elif isinstance(x, otTables.LigatureSubst):
            for first, ligs in x.ligatures.items():
                out.add(first)
                out.update(g for lig in ligs for g in lig.Component)
        elif hasattr(x, "__dict__"):
            for y in vars(x).values():
                walk(y)

    for tag in ("GSUB", "GPOS"):
        for lookup in font[tag].table.LookupList.Lookup if tag in font and font[tag].table.LookupList else ():
            for t in lookup.SubTable:
                t.ensureDecompiled()
                t = getattr(t, "ExtSubTable", t)
                t.ensureDecompiled(recurse=True)
                if (tag, t.LookupType) not in (("GPOS", 1), ("GPOS", 2)):  # spacing alone breaks nothing
                    walk(t)
    return out


def check_drawings(drawn, owner, folder):
    """Stop at a drawing that would pull a letter away from the rules it needs."""
    parts, bad = {}, []
    for c in sorted(drawn - set(JOIN)):
        if c in owner:
            parts.setdefault(owner[c], []).append(c)
    for file, cps in parts.items():
        font = TTFont(folder / file)
        cmap, busy = font.getBestCmap(), ruled(font)
        bad += [c for c in cps if cmap[c] in busy]
    assert not bad, ("These characters join their neighbors or carry marks, so a drawing of the letter alone would break words: "
                     + ", ".join(f"{c:04X}" for c in bad) + ". See \"Draw a glyph\" in docs/symbology.md")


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
        rec, z, width = read_svg(path)
        add(c, rec, z, 0 if src.categories()[c] == "Mn" else width, 880, "drawn here")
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


def garay_marks(font):
    """Rules that put Garay's marks centered above a letter, and a second mark above the first."""
    glyf, cmap = font["glyf"], font.getBestCmap()
    marks = [g for c, g in cmap.items() if 0x10D69 <= c <= 0x10D6D]
    bases = [g for c, g in cmap.items() if 0x10D4A <= c <= 0x10D65 or 0x10D70 <= c <= 0x10D85]
    middle = lambda g: round((glyf[g].xMin + glyf[g].xMax) / 2)
    lines = [f"markClass {g} <anchor {middle(g)} {glyf[g].yMin}> @TOP;" for g in marks]
    lines += ["languagesystem DFLT dflt;", "languagesystem gara dflt;", "feature mark {"]
    lines += [f"pos base {g} <anchor {middle(g)} {glyf[g].yMax + 60}> mark @TOP;" for g in bases] + ["} mark;", "feature mkmk {"]
    lines += [f"pos mark {g} <anchor {middle(g)} {glyf[g].yMax + 50}> mark @TOP;" for g in marks] + ["} mkmk;"]
    lines.sort(key=lambda x: not x.startswith("languagesystem"))
    addOpenTypeFeaturesFromString(font, "\n".join(lines))


def spans(cps):
    out = []
    for c in sorted(cps):
        if out and c == out[-1][1] + 1:
            out[-1][1] = c
        else:
            out.append([c, c])
    return out


def finish(names):
    paths = [next((ROOT / "dist").glob(f"{n}.[ot]tf"), None) for n in names]
    assert all(paths), "A part is missing from dist/. Run build.py once without \"finish\""
    for p in paths:
        assert not [g for g in TTFont(p, lazy=True).getGlyphOrder() if g.startswith("spoof.")], f"{p.name} holds Lookalike's marks"
    OUT.mkdir(parents=True, exist_ok=True)
    owner, empty = {}, {}
    with ProcessPoolExecutor(6) as pool:
        for path, (full, bare) in zip(paths, pool.map(inspect, paths)):
            for c in full & every():
                owner.setdefault(c, path.name)
            for c in bare & every():
                empty.setdefault(c, path.name)
        drawn = {int(p.stem, 16) for p in GLYPHS.glob("*.svg")}
        check_drawings(drawn, owner, ROOT / "dist")
        need = (shaped() - set(owner)) | drawn
        gaps, origin, left, used = fill(need, every() - shaped() - set(owner) - set(empty))
        name = f"{NAME}Gaps-Regular.ttf"
        garay_marks(gaps)
        best = gaps.getBestCmap()
        guests = {(c, ""): (gaps["glyf"][best[c]], gaps["hmtx"][best[c]][0]) for c in JOIN}
        for path in sorted((GLYPHS / "joined").glob("*.svg")):
            c, form = path.stem.split(".")
            rec, z, width, pen = *read_svg(path), TTGlyphPen(None)
            rec.replay(TransformPen(pen, (z, 0, 0, z, 0, 880)))
            guests[int(c, 16), form] = pen.glyph(), round(width)
        for t in gaps["cmap"].tables:
            t.cmap = {c: g for c, g in t.cmap.items() if c not in JOIN}
        gaps.save(OUT / name)
        # Drawn glyphs win, and an empty glyph must not hide a real one.
        copies = [pool.submit(write_part, p, set(origin), guests) for p in paths]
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
    FONTS.mkdir(exist_ok=True)
    for file in ("LICENSE.txt", "extra-codes.tsv"):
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
        mine = {u for _, u, _ in sets[file]} if file in sets else {c for c in every() if (have.get(c) or mapped.get(c)) == file}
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
             "## Styles", "", "| Style | Characters of its script | Of all in Unicode |", "|---|---|---|", *style_table(styles), "",
             "Gap file: " + ", ".join(f"{k} {v:,}" for k, v in by.most_common()) + ".", "",
             *(["## To draw", "", "No open outline font was found for these. Unifont's pixels hold the place.", ""] if todo else [])]
    for b, group in sorted(collections.Counter(block[c] for c in todo).items(), key=lambda x: -x[1]):
        lines += [f"### {b} ({group})", ""] + [f"- `{c:04X}` {names.get(c, '')}" for c in todo if block[c] == b] + [""]
    if missing:
        lines += ["## Missing", "", " ".join(f"{c:04X}" for c in sorted(missing)), ""]
    (HERE / "coverage.md").write_text("\n".join(lines), "utf-8")
    licensed = {p for g in ("everyday", "extended") for p, _ in src.choose(STYLE, "Regular", g)} | {p for p, _ in src.rare_han(STYLE)}
    bf.write_license(OUT / "LICENSE.txt", bf.CORE_NOTICE + credits(licensed | set((ROOT / "sources/noto-cjk").glob(f"Noto{STYLE}CJK*-Regular.otf")) | set(used) | {EXTRA / f for n, f in SETS if n not in CC_BY and not f.endswith(".tsv")} | {EXTRA / f for _, _, f, _ in STYLES}, own=True), NAME)
    with open(OUT / "LICENSE.txt", "a", encoding="utf-8", newline="\n") as f:
        f.write("\n\nTwo fonts in the collection are not under the license above, but under Creative Commons Attribution 4.0 International\n"
                "(https://creativecommons.org/licenses/by/4.0/):\n\n" + "\n".join(f"{NAME} {n}: {t}" for n, (t,) in CC_BY.items()) + "\n"
                "\nIn Symbology Symbols, the eight munjado characters are traced from a screen in the Cleveland Museum of Art (2017.6), which the\n"
                "museum gave to the public domain (CC0). The transport signs are by AIGA for the US Department of Transportation, public domain.\n"
                "\nWhich modern character shows which seal character in Symbology Chinese Seal and Chinese Bird is worked out from OpenCC\n"
                "(https://github.com/BYVoid/OpenCC), by Carbo Kuo and contributors, under the Apache License 2.0\n"
                "(https://www.apache.org/licenses/LICENSE-2.0), with changes.\n"
                "\nThe park signs in Symbology Symbols come from the map symbols of the US National Park Service\n"
                "(https://github.com/nationalparkservice/symbol-library), which carry this license:\n\n" + (HERE / "parks-LICENSE.txt").read_text("utf-8"))
    every_code = [u for codes in sets.values() for _, u, _ in codes]
    assert len(every_code) == len(set(every_code)), "two extra symbols share a code"
    # In planes 15 and 16 no two sets may share a code. Below that they do: each field gave out its own, so pick the set by name.
    high = [c for file in sets for c in TTFont(OUT / file, lazy=True).getBestCmap() if c >= 0xF0000]
    assert len(high) == len(set(high)), "two extra sets share a code above F0000"
    table = [f"{f'{c:04X}' if c else ''}\t{u:X}\t{SETS[i][0]}\t{n}" for i, codes in enumerate(sets.values()) for c, u, n in codes]
    (OUT / "extra-codes.tsv").write_text("standard code\tunique code\tset\tname\n" + "\n".join(table) + "\n", "utf-8")
    print("\n".join(lines[2:18]))
    print(f"{NAME}.ttc: {(OUT / f'{NAME}.ttc').stat().st_size / 1e6:.0f} MB, {len(files) + len(styles)} fonts inside")


def style_table(files):
    """How much of its script each style covers. Most leave out rare letters, and the East Asian ones hold the common characters."""
    kinds = {"Chinese": {"Han"}, "Japanese": {"Han", "Hiragana", "Katakana"}, "Korean": {"Hangul"},
             "Lanna": {"Tai_Tham"}, "Burmese": {"Myanmar"}, "Odia": {"Oriya"}, "PhagsPa": {"Phags_Pa"}, "TaiViet": {"Tai_Viet"}}
    of = {c: s for r, s in src.rows("Scripts.txt") for c in r}
    for file, (script, style, _, _) in zip(files, STYLES):
        mine = {c for c in every() if of.get(c) in ({"Hiragana"} if style == "Hentaigana" else kinds.get(script, {script}))}
        have = mine & set(TTFont(OUT / file, lazy=True).getBestCmap())
        yield f"| {script} {style} | {len(have):,} | {len(have) / len(mine):.0%} |"


def get_extra():
    EXTRA.mkdir(parents=True, exist_ok=True)
    for e in json.loads((HERE / "sources.json").read_text("utf-8")):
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
    assert listing.exists(), "Run build.py once without \"finish\" first"
    finish(json.loads(listing.read_text()))
