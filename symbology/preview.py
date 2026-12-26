"""Write dist/symbology/preview.html: a page of samples that uses only the built font. Open it in a browser."""
import pathlib

NAME = "Symbology"
OUT = pathlib.Path(__file__).resolve().parent.parent / "dist/symbology"

codes = {}
for line in (OUT / "extra-codes.tsv").read_text("utf-8").splitlines()[1:]:
    standard, unique, name, _ = line.split("\t")
    codes.setdefault(name, {})[int(standard or unique, 16)] = chr(int(unique, 16))
extra = lambda name, cps: " ".join(codes[name][c] for c in cps if c in codes[name])
run = lambda a, b: "".join(map(chr, range(a, b)))
ROWS = [
    ("Latin / Greek / Cyrillic", "Hamburgefonstiv — Ελληνικά — Русский язык"),
    ("Vietnamese / IPA", "Tiếng Việt  ðə ˈnɔːθ wɪnd"),
    ("Arabic / Hebrew", "الخط العربي جميل — שלום עולם"),
    ("Devanagari / Bengali / Tamil", "हिन्दी में क्षत्रिय  বাংলা ভাষা  தமிழ் எழுத்து"),
    ("Thai / Khmer", "ภาษาไทย  ភាសាខ្មែរ"),
    ("Chinese / Japanese / Korean", "漢字 汉字 ひらがな カタカナ 한국어"),
    ("Rare Chinese", "𠀀𪛖𫝀𰻞𱍐"),
    ("Ethiopic / Georgian / Armenian", "አማርኛ ქართული Հայերեն"),
    ("Cuneiform / Hieroglyphs", "𒀀𒀭𒂗 𓀀𓂀𓆣"),
    ("Jurchen", run(0x18E00, 0x18E0C)),
    ("Garay (pixel placeholders)", run(0x10D50, 0x10D5E)),
    ("Math / arrows / alchemy", "∀∃∮∑√∞  ←⇒↻⟿  🜁🜂🜃🜄🜍"),
    ("Games / divination", "♔♛♞ 🂡🂮 🀀🀄 ䷀䷊䷿"),
    ("Emoji", "😀🚀🌍🎻"),
    ("Music (Unicode)", "𝄞 𝄢 𝅘𝅥𝅮"),
    ("Music (extra set)", extra("Music", [0xE050, 0xE062, 0xE0A4, 0xE262, 0xE4C0, 0xE566, 0xE520])),
    ("Medieval (extra set)", extra("Medieval", sorted(codes["Medieval"])[100:112])),
    ("Tengwar (extra set)", extra("Conlangs", range(0xE000, 0xE00C))),
    ("Klingon (extra set)", extra("Conlangs", range(0xF8D0, 0xF8DC))),
    ("Sign language (extra set)", extra("Sign Language", range(0xE000, 0xE00C))),
    ("Weather (extra set)", extra("Weather", [*range(0x10C1A8, 0x10C1B4)])),
    ("sitelen pona (extra set)", extra("Conlangs", range(0xF1900, 0xF190A))),
]
(OUT / "preview.html").write_text(f"""<!doctype html><meta charset="utf-8"><title>{NAME} preview</title><link rel="stylesheet" href="symbology.css">
<style>body{{margin:24px;width:1050px;background:#fff}}div{{display:flex;align-items:center;border-bottom:1px solid #ddd;min-height:50px}}
b{{font:13px monospace;width:270px;flex:none;color:#666}}span{{font:32px/1.4 "{NAME}"}}</style>
""" + "\n".join(f"<div><b>{a}</b><span>{b}</span></div>" for a, b in ROWS) + "\n", "utf-8")
