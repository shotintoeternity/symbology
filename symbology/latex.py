"""Collect signs that live only in LaTeX fonts into latex.tsv. Needs skia-pathops.

  latex.py <folder with the unpacked packages epiolmec, protosem, svrsymbols, cryst, knitting and dictsym from https://ctan.org>
All six are under the LaTeX Project Public License 1.3 or later (Epi-Olmec and Proto-Semitic: 1.2 or later), which lets changed copies be
shared under another name. So these signs are a font of their own, Symbology LaTeX, under that license."""
import re, sys
from pathlib import Path as File
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.t1Lib import T1Font
from fontTools.tfmLib import TFM
from pathops import Path, PathOp, op
from drawings import HERE, both, outline
from munjado import whole

ROOT = File(sys.argv[1])
ROMAN = "i ii iii iv v vi vii viii ix x xi xii xiii xiv xv xvi xvii xviii xix xx".split()


def find(name):
    return next(ROOT.rglob(name))


def load(name):
    font = T1Font(str(find(name)), encoding="latin-1")
    font.parse()
    codes = [g if isinstance(g, str) else g.decode() for g in font.font["Encoding"]] if isinstance(font.font["Encoding"], list) else None
    return font.getGlyphSet(), codes


def path(shapes, name):
    pen = DecomposingRecordingPen(shapes)
    shapes[name].draw(pen)
    p, start = Path(), None
    q = p.getPen()
    for what, points in pen.value:
        if what == "moveTo" and start:
            q.closePath()
        start = what not in ("closePath", "endPath")
        getattr(q, what)(*points)
    if start:
        q.closePath()
    p.simplify(fix_winding=True, keep_starting_points=False)
    return p


def fit(p, tall=960, wide=1300, z=None):
    x0, y0, x1, y1 = p.bounds
    z = z or min(tall / max(y1 - y0, 1), wide / max(x1 - x0, 1))
    return round((x1 - x0) * z + 90), whole(outline(p, (z, 0, 0, z, 45 - x0 * z, 360 - (y0 + y1) / 2 * z)))


def words(name):
    """DealWith -> deal with"""
    return re.sub(r"(?<=[a-z])(?=[A-Z])", " ", name).lower()


def epi_olmec():
    shapes, codes = load("Epi-Olmec.pfb")
    fixed = {"SPAN": "span", "Span": "span", "JI": "ji", "loinCloth": "loincloth", "andThen": "and then", "undef": "unidentified", "mexNew": "Mexican new", "Scorpius": "Scorpius"}
    for name, code in re.findall(r"DeclareTextSymbol\{\\EO(\w+)\}\{LEO\}\{'([0-7]+)\}", find("epiolmec.dtx").read_text("latin-1")):
        name = fixed.get(name, name)
        if name in ROMAN or name == "zero":
            yield f"Epi-Olmec number {ROMAN.index(name) + 1 if name in ROMAN else 0}", "a number in the Isthmian script of Mexico, about 300 BCE to 500 CE", shapes, codes[int(code, 8)]
            continue
        form = ", form 2" if name.startswith("var") else ""
        name = name.removeprefix("var")
        end = re.search(r"(?<=[a-z])(II|IV|III|I)$", name)
        if end:
            form, name = f", form {ROMAN.index(end[1].lower()) + 1}", name[:end.start()]
        syllable = re.fullmatch(r"(tz|[ptkjSsmnwy])(i|e|uu|a|u|o)", name)
        said = name.replace("S", "x").replace("uu", "ʉ") if syllable else words(name)
        yield (f"Epi-Olmec {'syllable' if syllable else 'sign'} {said}{form}",
               "in the Isthmian script of Mexico, about 300 BCE to 500 CE. The name is the reading proposed by John Justeson and Terrence Kaufman, which others dispute",
               shapes, codes[int(code, 8)])


def proto_semitic():
    shapes, codes = load("proto10.pfb")
    text, seen = find("protosem.dtx").read_text("latin-1"), {}
    for first, char, second in re.findall(r"^\\chardef\\(A\w+)=`(.)\s+\\chardef\\(A\w+)=`", text, re.M):
        letter = re.sub(r"^AA?(?=[a-z])", "", second)
        letter = {"leph": "aleph", "yin": "ayin", "helmet": "v (helmet)"}.get(letter, letter)
        seen[letter] = seen.get(letter, 0) + 1
        yield (f"Proto-Sinaitic letter {letter}" + (f", form {seen[letter]}" if seen[letter] > 1 else ""),
               "in the oldest known alphabet, about 1800 to 1500 BCE. The matches between signs and sounds are partly uncertain", shapes, codes[ord(char)])


PARTS = {"plus": " (positive)", "minus": " (negative)", "null": " (neutral)", "prime": " prime"}
PLAIN = {"quarkb": "bottom quark", "quarkc": "charm quark", "quarkd": "down quark", "quarks": "strange quark", "quarkt": "top quark", "quarku": "up quark",
         "varphoton": "photon, form 2", "svrphoton": "photon", "fermiDistrib": "Fermi distribution", "maxwellDistrib": "Maxwell distribution",
         "boseDistrib": "Bose distribution", "errorsym": "error", "experimentalsym": "experimental result", "externalsym": "external", "internalsym": "internal",
         "bigassumption": "assumption, form 2", "biggassumption": "assumption, form 3", "Bigassumption": "assumption, form 4", "covbond": "covalent bond",
         "doublecovbond": "double covalent bond", "triplecovbond": "triple covalent bond", "metalbond": "metallic bond", "hbond": "hydrogen bond",
         "ionicbond": "ionic bond", "svrexample": "example", "tauleptonplus": "tau lepton (positive)", "tauleptonminus": "tau lepton (negative)",
         "Upsilonmeson": "upsilon meson", "Wboson": "W boson", "Wbosonplus": "W boson (positive)", "Wbosonminus": "W boson (negative)", "Zboson": "Z boson",
         "Higgsboson": "Higgs boson", "Jpsimeson": "J/psi meson", "spinup": "spin up", "spindown": "spin down", "Gluon": "gluon"}


def physics():
    shapes, codes = load("SVRsymbols.pfb")
    seen = set()
    for name, char, hexa in re.findall(r"DeclareMathSymbol\{\\(\w+)\}\{\\mathord\}\{svrsymbols\}\{(?:`(.)|\"(\w\w))", find("svrsymbols.dtx").read_text("latin-1")):
        said = PLAIN.get(name)
        if not said:
            if name.startswith("antiquark") and name != "antiquark":
                said = PLAIN[name[4:]].replace("quark", "antiquark")
            else:
                end = re.search(r"(plus|minus|null|prime)$", name)
                said = name[:end.start()] + PARTS[end[1]] if end else name
                said = re.sub(r"^([BDT])meson", r"\1 meson", said).replace("phimeson", "phi meson").replace("rhomeson", "rho meson").replace("etameson", "eta meson").replace("Kaon", "kaon")
        if said in seen:
            said += ", form 2"
        seen.add(said)
        yield f"Physics: {said}", "a teaching symbol from the svrsymbols set by Pablo García Risueño, Apostolos Syropoulos and Natàlia Vergés, 2016", shapes, codes[ord(char) if char else int(hexa, 16)]


def crystal():
    shapes, codes = load("cryst.pfb")
    text = find("cryst1.tex").read_text("latin-1")
    text = text[text.index(r"\cry{0}&0"):]
    axes = {**{str(n): f"{n}-fold rotation axis" for n in (2, 3, 4, 6)}, **{f"{a}{b}": f"{a}-fold screw axis {a}{'₀₁₂₃₄₅'[b]}" for a, b in
            [(2, 1), (3, 1), (3, 2), (4, 1), (4, 2), (4, 3), (6, 1), (6, 2), (6, 3), (6, 4), (6, 5)]}}
    axes |= {"0": "center of inversion", "10": "center of inversion, form 2", "30": "3-fold inversion axis", "40": "4-fold rotation axis with a center of inversion",
             "20": "2-fold rotation axis with a center of inversion", "60": "6-fold rotation axis with a center of inversion", "66": "6-fold inversion axis", "44": "4-fold inversion axis"}
    axes |= {"210": "2-fold screw axis 2₁ with a center of inversion"}
    for n in dict.fromkeys(re.findall(r"\\cry\{(\d+)\}", text[:text.index(r"\end{tabular}")])):
        name = codes[int(n)]
        if name in shapes and name != ".notdef":
            said = axes.get(n)
            yield (f"Crystallography: {said}" if said else f"Crystallography: symmetry sign {n}",
                   "marks a symmetry element in crystal diagrams" + ("" if said else ". The number is the one in Ulrich Müller's list. It is a tilted or in-plane axis"), shapes, name)


def knitting():
    text = re.sub(r"(?<!\\)%.*", "", find("knitkey.tex").read_text("latin-1"))
    text = text[text.index(r"\keyrow{Symbol}"):]
    font, tfm = load("knitnn.pfb"), TFM(str(find("knitnn.tfm")))
    shapes, codes = font

    def braces(t, i):
        depth, start = 0, i
        while True:
            depth += {"{": 1, "}": -1}.get(t[i], 0)
            i += 1
            if not depth:
                return t[start + 1:i - 1], i

    def clean(t):
        t = re.sub(r"\\(textbf|emph)\{(.*?)\}", r"\2", t)
        t = re.sub(r"\\textknit\{.*?\}|\\par|[{}]|\\", " ", t)
        return re.sub(r"\s+", " ", t).strip().rstrip(".")

    def joined(s):
        """TeX's own joining rules, from the font's metrics"""
        line, i = [ord(c) for c in s], 0
        while i < len(line) - 1:
            rule = tfm.ligatures.get(line[i], {}).get(line[i + 1])
            if not rule:
                i += 1
                continue
            how, new = rule
            keep_left, keep_right = how.startswith("/"), how.rstrip(">").endswith("/")
            line[i:i + 2] = ([line[i]] if keep_left else []) + [new] + ([line[i + 1]] if keep_right else [])
            i += how.count(">")
        x, parts = 0, []
        for a, b in zip(line, line[1:] + [None]):
            if codes[a] in shapes:
                q = path(shapes, codes[a])
                parts.append(q.transform(1, 0, 0, 1, x, 0))
            x += (tfm.chars[a]["width"] + tfm.kerning.get(a, {}).get(b, 0)) * 1000
        return both(*[p for p in parts if len(list(p.segments))]) if parts else None

    seen = set()
    for m in re.finditer(r"\\(dbl)?keyrow(?=\{)", text):
        sign, i = braces(text, m.end())
        right = braces(text, re.compile(r"\s*").match(text, i).end())
        r = clean(right[0])
        if not m[1]:
            left = clean(braces(text, re.compile(r"\s*").match(text, right[1]).end())[0])
        if r"\cableset" in sign or r"\twistset" in sign:
            marks = [braces(sign, sign.index("{"))[0]]
        elif re.search(r"\\(?!textknit)|purlbackground", sign.replace(r"\&", "&")):
            continue  # signs with counted boxes, or built on the page
        else:
            marks = re.findall(r"\\textknit\{(.*?)\}", sign.replace(r"\&", "&"))
        for k, s in enumerate(marks):
            if s in seen or s in '-=,.") (' or s == "Symbol":
                continue
            seen.add(s)
            p = joined(s)
            if not p or not list(p.segments):
                continue
            said = r if m[1] else f"right side: {r}. Wrong side: {left}"
            yield f"Knitting: {s}", f"on a knitting chart. {said[:1].upper() + said[1:]}", None, p


def subjects():
    shapes, codes = load("dictsym.pfb")
    for name, char in re.findall(r"\\newcommand\{\\ds(\w+)\}\{\{\\Pifont\{dictsym\}(\w)", find("dictsym.sty").read_text("latin-1")):
        name = {"heraldical": "heraldic", "juridical": "legal", "railways": "railway"}.get(name, name)
        yield f"Dictionary label: {name}", f"marks {'an' if name[0] in 'aeiou' else 'a'} {name} term in a dictionary", shapes, codes[ord(char)]


if __name__ == "__main__":
    rows, names = [], set()
    for make in (epi_olmec, proto_semitic, physics, crystal, knitting, subjects):
        n = len(rows)
        for name, meaning, shapes, glyph in make():
            p = path(shapes, glyph) if shapes else glyph
            if not list(p.segments):
                print("empty:", name)
                continue
            while name in names:
                k = re.search(r", form (\d+)$", name)
                name = f"{name[:k.start()]}, form {int(k[1]) + 1}" if k else name + ", form 2"
            names.add(name)
            x0, y0, x1, y1 = p.bounds
            z = min(960 / 700, 1300 / (x1 - x0)) if " number " in name else 260 / 230 if make is knitting and len(name) > 13 else None
            w, d = fit(p, *((960, 2600) if make is knitting else (960, 1300)), z)
            rows.append(f"{name}\t{meaning}\t{w}\t{d}\n")
        print(make.__name__, len(rows) - n)
    (HERE / "latex.tsv").write_text("symbol\tmeaning\twidth\toutline\n" + "".join(rows), "utf-8")
