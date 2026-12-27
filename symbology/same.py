"""Look for signs we already have. Needs numpy, pillow and fonttools.

  same.py index <Symbology.ttc>          makes a small picture of every glyph but Han characters, Hangul syllables and seals
  same.py check <set.tsv> [limit]        compares each sign of a set with those, and with the signs before it. Prints the closest ones
  same.py drop <set.tsv> [limit]         also takes the matches out of the set, and logs them in already-in.tsv
Each sign is cut to its ink and squeezed to a square of 32 pixels. Two signs match if the pictures agree and the proportions are alike."""
import re, sys
from pathlib import Path as File
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = File(__file__).resolve().parent
INDEX = HERE / "sources-index.npz"
N, BIG = 32, 128
SELF = .997  # within a set, small differences can matter: 10 and 16 megapixels, or two kinds of transistor
# rock patterns all have the same frame. Letters and signs of a script are not the same as a look-alike from another script, so they are only compared with their own set
SCRIPTS = re.compile("Epi-Olmec|Proto-Sinaitic|Isthmian|Cascajal|Rongorongo|Nsibidi|Cretan|Byblos|Indus|Dongba|Mandombe|Theban|Nyctography|New York Point|Shorthand|Maya|Aztec|Rock pattern|Voynich|Afaka|Geology map|Cistercian|Tarot|Signal flag|Ship's flag|Railway signal|Banner sign")


def contours(d):
    """polygons from an SVG outline"""
    out, now, at, start = [], [], (0, 0), (0, 0)
    for op, nums in re.findall(r"([MLHVQCZ])([^MLHVQCZ]*)", d):
        v = [float(n) for n in re.findall(r"-?\d*\.?\d+", nums)]
        if op == "M":
            if len(now) > 2:
                out.append(now)
            at = start = (v[0], v[1])
            now, op, v = [at], "L", v[2:]
        if op == "Z":
            if len(now) > 2:
                out.append(now)
            now, at = [start], start
            continue
        size = {"L": 2, "H": 1, "V": 1, "Q": 4, "C": 6}[op]
        for i in range(0, len(v) - size + 1, size):
            p = v[i:i + size]
            if op in "LHV":
                at = {"L": lambda: (p[0], p[1]), "H": lambda: (p[0], at[1]), "V": lambda: (at[0], p[0])}[op]()
                now.append(at)
                continue
            q = [at] + list(zip(p[::2], p[1::2]))
            for t in np.linspace(0, 1, 7)[1:]:
                r = q
                while len(r) > 1:
                    r = [((1 - t) * a[0] + t * b[0], (1 - t) * a[1] + t * b[1]) for a, b in zip(r, r[1:])]
                now.append(r[0])
            at = q[-1]
    if len(now) > 2:
        out.append(now)
    return out


def picture(polygons, evenodd=True):
    if not polygons:
        return None
    ink = np.concatenate([np.array(p, float) for p in polygons])
    (x0, y0), (x1, y1) = ink.min(0), ink.max(0)
    if max(x1 - x0, y1 - y0) < 1:
        return None
    total = np.zeros((BIG + 1, BIG + 1), np.int16)
    for p in polygons:
        q = [((x - x0) * BIG / max(x1 - x0, 1), (y1 - y) * BIG / max(y1 - y0, 1)) for x, y in p]
        way = 1 if evenodd or sum(q[i - 1][0] * q[i][1] - q[i][0] * q[i - 1][1] for i in range(len(q))) > 0 else -1
        im = Image.new("1", (BIG + 1, BIG + 1))
        ImageDraw.Draw(im).polygon(q, fill=1)
        total += np.asarray(im).astype(np.int16) * way
    im = Image.fromarray((((total % 2 if evenodd else total) != 0) * 255).astype(np.uint8))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(3)).resize((N, N), Image.BOX)), (x1 - x0) / max(y1 - y0, 1)


def ready(pictures):
    a = np.asarray(pictures, np.float32).reshape(len(pictures), -1)
    a -= a.mean(1, keepdims=True)
    return a / np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-6)


def index(path):
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.ttLib import TTCollection
    codes, pictures, shapes = [], [], []
    skip = lambda c: 0x3400 <= c <= 0x9FFF or 0xAC00 <= c <= 0xD7AF or 0xF900 <= c <= 0xFAFF or 0x20000 <= c <= 0x3FFFF or 0xF3000 <= c < 0xF9600
    seen = set()
    for font in TTCollection(path).fonts:
        if re.search("Bold|Italic", font["name"].getDebugName(2) or ""):
            continue
        glyphs = font.getGlyphSet()
        for c, g in font.getBestCmap().items():
            if c in seen or skip(c):
                continue
            seen.add(c)
            pen = SVGPathPen(glyphs)
            glyphs[g].draw(pen)
            p = picture(contours(re.sub(r"(?<=[\d.])(?=[A-Z])", " ", pen.getCommands())), False)
            if p:
                codes.append(c), pictures.append(p[0]), shapes.append(p[1])
    np.savez(INDEX, codes=codes, pictures=pictures, shapes=shapes)
    print(len(codes), "glyphs")


def check(file, limit, drop):
    head, *rows = [r.split("\t") for r in file.read_text("utf-8").splitlines()]
    have = np.load(INDEX)
    old, shapes, codes = ready(have["pictures"]), np.log(have["shapes"]), have["codes"]
    mine = [picture(contours(r[3])) for r in rows]
    new, form = ready([m[0] for m in mine]), np.log([m[1] for m in mine])
    gone, out = set(), []
    for i in range(len(rows)):
        script = SCRIPTS.match(rows[i][0])
        s = np.zeros(1) if script else np.where(abs(shapes - form[i]) < .16, old @ new[i], 0)
        j = int(s.argmax())
        t = np.where(abs(form[:i] - form[i]) < .16, new[:i] @ new[i], 0) if i else np.zeros(1)
        t[[k for k in gone if k < i]] = 0
        k = int(t.argmax())
        if s[j] >= limit or t[k] >= SELF:
            gone.add(i)
            out.append((float(max(s[j], t[k])), i, f"{codes[j]:04X}" if s[j] >= limit else rows[k][0]))
    if drop:
        log = HERE / "already-in.tsv"
        lines = log.read_text("utf-8").splitlines()[1:] if log.exists() else []
        lines = [x for x in lines if not x.startswith(file.stem + "\t")] + [f"{file.stem}\t{rows[i][0]}\t{what}\t{s:.3f}" for s, i, what in out]
        log.write_text("set\tsymbol\tsame as\tlikeness\n" + "\n".join(lines) + "\n", "utf-8")
        file.write_text("\n".join("\t".join(r) for r in [head] + [r for i, r in enumerate(rows) if i not in gone]) + "\n", "utf-8")
    print(file.stem, len(rows), "signs,", len(out), "matches")
    return rows, sorted(out)


if __name__ == "__main__":
    if sys.argv[1] == "index":
        index(sys.argv[2])
    else:
        _, found = check(File(sys.argv[2]), float((sys.argv + [".97"])[3]), sys.argv[1] == "drop")
        for s, i, what in found:
            print(f"{s:.3f}\t{_[i][0]}\t{what}")
