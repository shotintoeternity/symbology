"""Zip the fonts that build.py made into packs by subject, for people who don't need all of Symbology.  packs.py <version> <folder>
Each pack has its fonts, the licenses, and the codes of its extra symbols. Every font of the collection has to be in exactly one pack."""
import pathlib
import sys
import zipfile
from fontTools.ttLib import TTCollection, TTFont
ROOT = pathlib.Path(__file__).parent.parent
OUT = ROOT / "dist/symbology"
# file name: (what is in it, fonts). A name that ends in * takes every font that starts that way
PACKS = {
    "Unicode": ("Every character in Unicode 18, in one plain style", "Regular Gaps Plus* CJK*"),
    "Rare-Chinese": ("18,880 rare Chinese characters from Taiwan's national standard", "Taiwan"),
    "First-Writing": ("Proto-Cuneiform and Proto-Elamite, from clay tablets", "Proto-Cuneiform Proto-Elamite"),
    "Signs": ("Cave signs, hobo signs, crests, Adinkra, Maya, Aztec, Voynich, Rongorongo, safety signs and many more", "Symbols Signs Shared LaTeX SignLanguage Commons CommonsShared"),
    "Music": ("Music notation", "Music"),
    "Medieval": ("Letters and marks from medieval manuscripts", "Medieval"),
    "Invented-Scripts": ("Tengwar, Klingon and other made-up scripts", "Conlangs"),
    "Astronomy-Weather": ("Planets, moons, asteroids and weather maps", "Astronomy Weather"),
    "Machines-Icons": ("Symbols from machines and their controls, and icons for screens and maps", "Devices Icons"),
    "Maps-Flags": ("Army map symbols, signal flags and railway signals", "Military Flags"),
    "Games": ("Pictures for games", "GameIcons"),
    "Styles-Arabic-Hebrew-Syriac": ("Naskh, Nastaliq, Kufi, Rashi, Serto and other hands", "Arabic* Hebrew* Syriac*"),
    "Styles-Chinese": ("Seal script, bird script, running, cursive and regular hands", "Chinese*"),
    "Styles-Japanese-Korean": ("Brush, hentaigana and Myeongjo", "Japanese* Korean*"),
    "Styles-Europe": ("Fraktur, uncial, Slavonic, Armenian birds, Georgian vines and more", "Latin* Greek* Cyrillic* Glagolitic* Georgian* Armenian*"),
    "Styles-South-Asia": ("Devanagari, Bengali, Tamil, Telugu, Sinhala, Newa and others", "Devanagari* Bengali* Gujarati* Gurmukhi* Kannada* Malayalam* Odia* Sinhala* Tamil* Telugu* Newa*"),
    "Styles-Southeast-Asia": ("Khmer, Thai, Lao, Burmese, Lanna and Tai Viet", "Khmer* Thai* Lao* Burmese* Lanna* TaiViet*"),
    "Styles-Tibet-Africa-and-more": ("Tibetan, Phags-pa, Nüshu, Ethiopic and Adlam", "Tibetan* PhagsPa* Nushu* Ethiopic* Adlam*"),
}

if __name__ == "__main__":
    version, folder = sys.argv[1], pathlib.Path(sys.argv[2])
    folder.mkdir(parents=True, exist_ok=True)
    name = lambda f: f["name"].getDebugName(4)
    whole = {name(f): len(f.getBestCmap()) for f in TTCollection(ROOT / "fonts/Symbology.ttc", lazy=True).fonts}
    files = {p.name[9:].split("-Regular")[0]: p for p in OUT.glob("Symbology*-Regular.[ot]tf")}
    files["Regular"] = files.pop("")
    fonts = {k: TTFont(p, lazy=True) for k, p in files.items()}
    files = {k: p for k, p in files.items() if name(fonts[k]) in whole}  # one that isn't released stays out
    codes = [l.split("\t") for l in (ROOT / "fonts/extra-codes.tsv").read_text("utf-8").splitlines()]
    used = []
    for pack, (about, want) in PACKS.items():
        mine = [k for w in want.split() for k in sorted(files) if k == w or w.endswith("*") and k.startswith(w[:-1])]
        assert mine, pack
        used += mine
        sets = {k.replace(" ", ""): k for k in {c[2] for c in codes[1:]}}
        rows = [c for c in codes[1:] if c[2].replace(" ", "") in mine]
        top, target = f"Symbology-{pack}", folder / f"Symbology-{version}-{pack}.zip"
        text = (f"Symbology {version}: {about}\n\n" + ("Open Symbology-Unicode.ttc to install it" if pack == "Unicode" else "Open the font files to install them") + ". In your font menu you will see:\n" + "".join(f"  {name(fonts[k])}\n" for k in mine) +
                ("\nThis version has every character in Unicode 18. It leaves out the symbols from outside Unicode and the styles, which are in the full\n"
                 f"symbol set, Symbology-{version}.zip. Install one or the other, not both.\n" if pack == "Unicode" else "") +
                ("" if pack == "Unicode" else "\nIf you have all of Symbology installed (Symbology.ttc), you already have these fonts, so don't install them again.\n") +
                ("\ncodes.tsv lists the code of each symbol.\n" if rows else "") +
                "\nLICENSE.txt covers all of Symbology's fonts, with the artists. Some are share-alike. Each font also names its own license inside.\n"
                "\nhttps://github.com/shotintoeternity/symbology\n")
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for k in mine:
                assert len(fonts[k].getBestCmap()) == whole[name(fonts[k])], k
                if pack != "Unicode":
                    z.write(files[k], f"{top}/{files[k].name}")
            if pack == "Unicode":  # one file, so that there is one thing to install
                one = TTCollection()
                one.fonts = [TTFont(files[k]) for k in mine]
                one.save(folder / "Symbology-Unicode.ttc", shareTables=True)
                z.write(folder / "Symbology-Unicode.ttc", f"{top}/Symbology-Unicode.ttc")
            z.write(ROOT / "fonts/LICENSE.txt", f"{top}/LICENSE.txt")
            z.writestr(f"{top}/README.txt", text)
            if rows:
                z.writestr(f"{top}/codes.tsv", "\n".join("\t".join(c) for c in [codes[0], *rows]) + "\n")
            if "ArabicNaskh2" in mine:  # its license, the AGPL, asks for the source
                z.write(ROOT / "symbology/licenses/amiri2-source.tar.gz", f"{top}/amiri2-source.tar.gz")
        print(f"| [{about}](https://github.com/shotintoeternity/symbology/releases/download/symbology-{version}/{target.name}) | {len(mine)} | {target.stat().st_size / 1e6:.1f} MB |")
    assert sorted(used) == sorted(files) and len(used) == len(whole), set(files) ^ set(used)
