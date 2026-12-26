"""Book Pahlavi, the script of Zoroastrian books in Middle Persian. It is not in Unicode yet.

Drawn with a slanted reed pen after the chart in Anshuman Pandey's proposal, https://www.unicode.org/L2/L2024/24040r-book-pahlavi.pdf
Only the separate forms: without codes of their own the letters cannot join. The numbers are places in the cells of that chart, y down."""
import math
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path
from pathops import Path
from drawings import both, circ, cut, disc, fill, flat, ROUND

MEM = "M96 66 C70 60 64 84 71 100 C78 116 95 112 97 96 L97 88"
LETTERS = [
    ("tooth", "M56 90 L78 90 Q86 89 84 68"), ("descending tooth", "M61 115 C78 111 85 94 79 70"), ("belly", "M54 87 C52 116 90 116 91 90 C91 80 88 74 84 69"),
    ("curled tooth", "M58 90 L78 90 Q87 88 84 75 C82 63 73 67 74 77 L83 79", (79, 74)), ("descending curled tooth", "M61 113 C79 110 85 95 81 78 C78 65 68 69 68 83 L80 84", (75, 78)),
    ("curled belly", "M54 88 C54 119 91 117 89 90 C88 71 79 70 76 85 L87 87", (82, 82)),
    ("beth", "M37 124 L88 124 Q104 123 104 106 L103 70"), ("old daleth", "M37 124 L90 124 Q107 122 105 100 C104 72 92 62 85 86 Q92 94 104 89"),
    ("waw-nun-ayin-resh", "M71 72 L72 114"), ("short waw-nun-ayin-resh", "M71 84 L72 112"), ("curved waw-nun-ayin-resh", "M58 72 L60 100 Q74 104 84 104 Q82 112 82 118"),
    ("zayin", "M86 51 C64 50 58 62 72 70 C88 78 84 90 74 90 L58 90"), ("descending zayin", "M84 56 C66 56 64 66 74 80 C88 96 78 112 58 113"), ("zayin belly", "M86 56 C66 56 66 66 78 80 C96 104 56 130 54 92"),
    ("kaph", "M66 112 C82 110 86 94 80 78 C74 60 62 72 66 88 Q74 94 81 88"), ("old kaph", "M46 90 C32 84 42 62 54 74 C62 84 62 104 52 126 L80 122 Q94 120 106 125"),
    ("lamedh", "M61 24 C78 42 88 62 86 78 Q84 90 62 90"), ("descending lamedh", "M56 26 C84 44 100 84 84 108 Q80 113 73 113"), ("lamedh belly", "M56 26 C84 44 96 78 90 98 C84 122 56 118 59 88"),
    ("stroked lamedh", "M54 26 L78 58 Q86 88 74 90 L54 90 M77 58 L93 43"), ("descending stroked lamedh", "M52 26 C74 46 90 76 82 100 Q78 113 70 113 M75 56 L96 42"), ("stroked lamedh belly", "M52 26 C74 44 92 74 86 98 C80 122 54 118 57 90 M75 56 L98 40"),
    ("looped lamedh", "M54 26 C70 42 84 60 82 76 Q80 90 54 89 M75 60 C78 44 92 34 95 44 C95 56 82 56 74 62"), ("descending looped lamedh", "M50 26 C74 44 92 76 82 102 Q78 113 70 113 M75 58 C80 42 96 32 99 44 C97 58 82 56 74 62"),
    ("looped lamedh belly", "M52 26 C74 44 92 74 86 98 C80 122 54 116 57 88 M75 58 C80 42 96 32 99 44 C97 58 82 56 74 62"), ("hooked lamedh", "M56 44 C52 22 70 20 74 40 L76 58 C92 56 98 68 91 80 Q88 90 78 90 L58 90"),
    ("old lamedh", "M44 58 L100 80 Q106 88 94 90 L42 90"),
    ("mem-qoph", "M50 88 L98 88 " + MEM), ("descending mem-qoph", "M50 113 C62 108 63 92 70 80 C76 64 88 63 94 66 M66 92 C58 120 98 120 94 88 L70 88"), ("mem-qoph belly", "M46 88 C46 114 63 118 70 94 C74 72 88 63 99 66 M74 94 C68 120 102 120 100 90 L74 90"),
    ("low mem-qoph", "M50 101 L98 101 " + "M96 79 C70 73 64 97 71 113 C78 129 95 125 97 109 L97 101"), ("low descending mem-qoph", "M50 116 C62 114 64 100 70 90 C76 78 88 78 94 80 M66 102 C60 130 98 130 94 100 L70 100"), ("low mem-qoph belly", "M48 86 C48 114 64 114 71 98 C76 84 88 84 98 86 M74 100 C68 132 100 132 98 103 L74 103"),
    ("hooked mem-qoph", "M50 88 L98 88 " + MEM + " M80 112 Q77 131 90 130 Q100 128 100 121"), ("old nun", "M36 74 C52 60 65 70 62 92 L57 124 L80 121 Q94 119 111 126"),
    ("final pe-sadhe", "M84 114 C60 110 58 84 69 74 C82 65 90 86 78 92 Q70 95 64 89"), ("independent sadhe", "M74 81 C68 95 91 96 89 78 C84 60 55 70 57 90 C60 110 91 104 89 116 Q88 124 82 130"),
    ("independent upright sadhe", "M56 92 C54 107 73 105 71 89 C64 74 49 84 51 100 C56 121 88 120 88 92 Q88 64 96 58"), ("final sadhe", "M64 83 C61 97 81 96 79 78 C70 60 45 78 47 96 C51 113 74 111 90 111 Q99 112 97 121"),
    ("taw", "M56 73 Q61 96 57 122 M56 74 Q68 76 78 91 C90 98 97 76 85 72 C74 69 71 84 78 91"),
    ("ligature yodh-heth", "M42 113 C52 82 64 78 76 102 C84 118 105 113 103 88 C101 69 91 72 91 87 L102 90", (97, 84)), ("number one", "M49 121 C76 121 98 113 97 68"),
]
ROUNDS = [("three dots", 0, [(58, 74), (84, 74), (71, 100)]), ("three circles", 1, [(58, 74), (84, 74), (71, 100)]),
          ("four dots", 0, [(72, 60), (56, 82), (90, 82), (72, 104)]), ("four circles", 1, [(72, 60), (52, 80), (90, 80), (72, 100)])]
Z = 7.6
place = lambda x, y: ((x - 40) * Z, (92 - y) * Z)


def reed(d, wide=62, thin=.5, slant=50):
    """A stroke of a flat pen: squeeze the drawing across the nib, draw a round line, and stretch it back."""
    c, s = math.cos(math.radians(slant)), math.sin(math.radians(slant))
    squeeze = lambda k: (c * c * k + s * s, c * s * (k - 1), c * s * (k - 1), s * s * k + c * c, 0, 0)
    p, out = Path(), Path()
    parse_path(d, TransformPen(TransformPen(p.getPen(), squeeze(thin)), (Z, 0, 0, -Z, -40 * Z, 92 * Z)))
    p.stroke(wide * thin, *ROUND, 4)
    p.convertConicsToQuads()
    p.draw(TransformPen(out.getPen(), squeeze(1 / thin)))
    return flat(out)


def sign(name, d, head=None):
    return both(reed(d), *([disc(*place(*head), 34)] if head else []))


def rounds(open_, at):
    dots = both(*(disc(*place(*p), 58) for p in at))
    return cut(dots, *(disc(*place(*p), 28) for p in at)) if open_ else dots


PAHLAVI = ([(f"Book Pahlavi: {l[0]}", "a letter of Zoroastrian books in Middle Persian", lambda l=l: sign(*l)) for l in LETTERS]
           + [(f"Book Pahlavi: {n}", "punctuation of Zoroastrian books in Middle Persian", lambda o=o, at=at: rounds(o, at)) for n, o, at in ROUNDS])
