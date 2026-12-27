"""Find the characters of Taiwan's CNS 11643 that Unicode doesn't have, and write taiwan.ttf, taiwan.tsv and taiwan-in-unicode.tsv.
Needs numpy, scipy, pillow and fonttools.

  taiwan.py <folder>
The folder has, from https://data.gov.tw/dataset/5961 (release of October 28, 2026, used under the Open Font License 1.1):
  the fonts of Fonts_Sung.zip; CNS2UNICODE_*.txt from MapingTables.zip; CNS_component.txt, CNS_component_ref.txt, CNS_phonetic.txt, CNS_stroke.txt and
  CNS_source.txt from Properties.zip
and Unihan_IRGSources.txt from Unicode 18, IDS.TXT from https://www.babelstone.co.uk/CJK/IDS.TXT, and ids_lv0.txt from https://github.com/yi-bai/ids.

Taiwan keeps 21,517 characters at private codes, most of them from its registers of people and land. Unicode has added some of them since, often at the
request of another country, and Taiwan's table doesn't say so. So each one is checked three ways:
  1. Unicode's list of Taiwan source codes.
  2. The drawing, against every Chinese character in Taiwan's own fonts and in Jigmo.
  3. The parts it is built from, in order, against the parts of every Chinese character in Unicode, and then the drawing again.
One that is in Unicode gets no second code. taiwan-in-unicode.tsv says where it is. One that is only close, such as a form with one stroke that
differs, is a character of its own in Taiwan's registers. It goes in, and its name says what it is close to. When in doubt, it goes in."""
import collections, re, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path as File
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont

HERE = File(__file__).resolve().parent
JIGMO = [HERE.parent / f"sources/extra/{n}.ttf" for n in ("Jigmo", "Jigmo2", "Jigmo3")]
SIZE = 48
KEEP = {0xF0194, 0xFB355, 0xFA467}  # looked at: these match by parts, but are other characters
SOURCES = {"內政部戶政用字": "household registers", "內政部地政用字": "land registers", "財政部財稅用字": "tax records", "教育部《異體字字典》字": "dictionary of variants",
           "CNS 11643-2&3 中文字筆畫分類及基礎部件": "strokes and parts of characters", "經濟部工商登記用字": "business registers", "文獻用字": "historical texts",
           "內政部移民署用字": "immigration records", "文書及其他用字": "documents", "元素、化學、符號用字": "chemistry and symbols", "國語注音符號": "Bopomofo"}


def pictures(job):
    path, codes = job
    font, out = ImageFont.truetype(str(path), SIZE * 2), np.zeros((len(codes), SIZE, SIZE), np.float32)
    for i, c in enumerate(codes):
        im = Image.new("L", (SIZE * 3, SIZE * 3))
        ImageDraw.Draw(im).text((SIZE // 2, SIZE // 2), chr(c), font=font, fill=255)
        if box := im.getbbox():
            w, h = box[2] - box[0], box[3] - box[1]
            m, x, y = max(w, h), (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
            w, h = w if w > m * .55 else m, h if h > m * .55 else m  # a thin shape stays thin
            out[i] = np.asarray(im.crop((int(x - w / 2), int(y - h / 2), int(x + w / 2), int(y + h / 2))).resize((SIZE, SIZE), Image.BILINEAR)) / 255
    return out


def looks(path, codes, pool):
    a = np.concatenate(list(pool.map(pictures, [(path, codes[i:i + 1500]) for i in range(0, len(codes), 1500)])))
    a = nd.gaussian_filter(a, (0, 1.1, 1.1)).reshape(len(a), -1)
    a -= a.mean(1, keepdims=True)
    return a / (np.linalg.norm(a, axis=1, keepdims=True) + 1e-6)


def build_parts(folder, rows, cns):
    """The parts of each character, as Taiwan numbers them. For a character that Taiwan doesn't have, they come from its description in Unicode terms."""
    parts, ids = collections.defaultdict(set), collections.defaultdict(list)
    for key, c in cns.items():
        parts[c] |= rows.get(key, set())
    for r in table(folder / "CNS_component_ref.txt"):
        if len(r) > 2 and re.fullmatch("[0-9A-F]{4,5}", r[2]):
            parts[int(r[2], 16)].add((int(r[0]),))
    for r in table(folder / "IDS.TXT"):
        if r[0].startswith("U+"):
            ids[int(r[0][2:], 16)] += [m[1] for s in r[2:] if (m := re.match(r"\^(.+?)\$", s))]
    for r in table(folder / "ids_lv0.txt"):
        if len(r) > 1 and len(r[0]) == 1:
            for s in re.split("[;,]", r[-1]):
                s = re.sub(r"\([^)]*\)|\[[^]]*\]|\{[^}]*\}|[.#]", "", s)
                if len(s) > 1:
                    ids[ord(r[0])].append(s)
    known = {}

    def of(c, depth=0):
        if c not in known:
            known[c] = set(parts.get(c, ()))
            found = set(known[c])
            for s in ids.get(c, ()) if depth < 8 else ():
                inside = [ord(x) for x in s if not 0x2FF0 <= ord(x) <= 0x2FFF and ord(x) != 0x31EF]
                if not inside or inside == [c] or set(s) & set("{?"):
                    continue
                ways = {()}
                for p in inside:
                    ways = sorted({a + b for a in ways for b in of(p, depth + 1)}, key=lambda w: (len(w), w))
                    ways = set(ways[:100] + ways[::len(ways) // 200 + 1])  # there can be thousands
                found |= ways
            known[c] = found
        return known[c]

    index = collections.defaultdict(set)
    for c in ids:
        for way in of(c):
            index[tuple(sorted(way))].add((c, way))
    return index


def table(path):
    return [line.split("\t") for line in path.read_text("utf-8-sig").splitlines() if line.strip()]


def main(folder):
    han = lambda c: 0x3400 <= c <= 0x9FFF or 0xF900 <= c <= 0xFAFF or 0x20000 <= c <= 0x3FFFF or 0x2E80 <= c <= 0x2FDF or 0x31C0 <= c <= 0x31EF
    mine = TTFont(folder / "TW-Sung-Plus.ttf")
    codes = sorted(c for c in mine.getBestCmap() if 0xF0000 <= c <= 0xFFFFF)
    key = {int(b, 16): a for a, b in table(folder / "CNS2UNICODE_Unicode 15.txt")}
    cns = {}
    for n in ("BMP", "2", "3"):
        for a, b in table(folder / f"CNS2UNICODE_Unicode {n}.txt"):
            cns.setdefault(a, int(b, 16))
    rows = collections.defaultdict(set)
    for r in table(folder / "CNS_component.txt"):
        rows[r[0]] |= {tuple(int(x) for x in re.findall(r"\d+", way)) for way in r[1].split(";")}
    index = build_parts(folder, rows, cns)
    official = {r[2]: int(r[0][2:], 16) for r in table(folder / "Unihan_IRGSources.txt") if len(r) > 2 and r[1] == "kIRG_TSource"}

    near, new, look, place = {}, {}, {}, {}
    with ProcessPoolExecutor(8) as pool:
        ours, seen = looks(folder / "TW-Sung-Plus.ttf", codes, pool), set()
        for path in [folder / f"TW-Sung{p}.ttf" for p in ("", "-Ext-B", "-Ext-G")] + JIGMO:
            taiwan = path not in JIGMO
            there = sorted(c for c in TTFont(path).getBestCmap() if han(c) and c not in seen)
            theirs = looks(path, there, pool)
            seen |= set(there)
            for i, c in enumerate(there):
                place[c] = taiwan, theirs[i]
            best = near if taiwan else new
            for i in range(0, len(codes), 2000):
                d = ours[i:i + 2000] @ theirs.T
                for r, k in enumerate(d.argmax(1)):
                    best[codes[i + r]] = max(best.get(codes[i + r], (0, 0)), (float(d[r, k]), there[k]))
    encoded, close = {}, {}
    for i, c in enumerate(codes):
        cell = key.get(c)
        source = official.get("T%X-%s" % (int(cell.split("-")[0]), cell.split("-")[1])) if cell else None
        built = {}
        for way in rows.get(cell, ()):
            for u, theirs in index.get(tuple(sorted(way)), ()):
                built[u] = max(built.get(u, False), theirs == way)
        built = sorted(((float(ours[i] @ place[u][1]), u, same, place[u][0]) for u, same in built.items() if u in place), reverse=True)
        other = next((b for b in built if not b[3]), None)
        own = next((b for b in built if b[3]), None)
        (like, u), (like2, u2) = near[c], new[c]
        if source:
            encoded[c] = source, "Taiwan's source code"
        elif not cell and like >= .94 and u > 0x3200:
            encoded[c] = u, "the same drawing"
        elif c not in KEEP and other and other[0] >= (.55 if other[2] else .62):
            encoded[c] = other[1], "the same parts and layout"
        elif like2 >= .9 and u2 != 0x2C09B:
            encoded[c] = u2, "the same drawing"
        elif not cell and .8 <= like and u > 0x3400 or like >= .9 and u > 0x3200:
            close[c] = u
        elif own and own[0] >= .55:
            close[c] = own[1]
    sound, strokes, where = ({r[0]: r[1:] for r in reversed(table(folder / f"CNS_{n}.txt"))} for n in ("phonetic", "stroke", "source"))
    names = {c: n for n, c in ((g, c) for c, g in mine.getBestCmap().items())}
    lines, keep = ["taiwan code\tname"], [c for c in codes if c not in encoded]
    for c in keep:
        cell = key.get(c)
        source = next((v for k, v in SOURCES.items() if cell in where and k in where[cell][0]), "other registers")
        what = f"Taiwan {cell}: from the {source}" if cell and "parts" not in source and "Bopomofo" not in source else \
            f"Taiwan {cell}: one of the {source}" if cell else f"Taiwan {c:X}: a letter for writing the languages of Taiwan" if 0xFE000 <= c < 0xFE270 or 0xF9100 <= c < 0xF9200 \
            else f"Taiwan {c:X}: not in its published table"
        what += f", read {sound[cell][0]}" if cell in sound and sound[cell][0] else ""
        what += f", {strokes[cell][0]} strokes" if cell in strokes and "parts" not in source else ""
        lines.append(f"{c:X}\t{what}" + (f", close to {chr(close[c])} {close[c]:X}" if c in close else ""))
    (HERE / "taiwan.tsv").write_text("\n".join(lines) + "\n", "utf-8")
    (HERE / "taiwan-in-unicode.tsv").write_text("taiwan code\tCNS 11643\tUnicode\tcharacter\thow we know\n" + "".join(
        f"{c:X}\t{key.get(c, '')}\t{u:X}\t{chr(u)}\t{why}\n" for c, (u, why) in sorted(encoded.items())), "utf-8")
    options = Options(layout_features=[], hinting=False, name_IDs=["*"], notdef_outline=True)
    cutter = Subsetter(options)
    cutter.populate(unicodes=keep)
    cutter.subset(mine)
    mine.save(HERE / "taiwan.ttf")
    print(len(codes), "characters;", len(encoded), "already in Unicode;", len(keep), "new,", len(close), "of them close to another")


if __name__ == "__main__":
    main(File(sys.argv[1]))
