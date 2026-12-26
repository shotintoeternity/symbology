# Symbology

**One font for every character in Unicode, and then the rest of human symbology.**

![Samples of many writing systems and symbols, all drawn by the Symbology font](docs/images/symbology-preview.png)

Unicode 18 has 172,808 characters. We looked for a font that draws all of them with real outlines, and did not find one.
Symbology is our attempt to build it, first complete and then beautiful.

**Status:** early prototype. Every Unicode 18 character is mapped, but 135 of them are still rough pixel placeholders.

> This branch changes the direction of the repository. The original project here, Lookalike, marks fake letters and hidden
> characters. Its code still works and is still here: see [docs/lookalike.md](docs/lookalike.md). Symbology is built on its
> font-merging code, and would not exist without it.

## Contents

- [Where we are](#where-we-are)
- [What is in it](#what-is-in-it)
- [How we do it](#how-we-do-it)
- [Build it](#build-it)
- [Draw a glyph](#draw-a-glyph)
- [The way forward](#the-way-forward)
- [Known limits](#known-limits)
- [License and credits](#license-and-credits)

## Where we are

| | Characters |
|---|---|
| Unicode 18, without control codes and private use | 172,808 |
| Mapped to a glyph | 172,808 |
| Still a pixel placeholder, to be drawn | 135 |
| Extra symbols from outside Unicode | 20,743 |

[symbology/coverage.md](symbology/coverage.md) has the full count and lists every glyph left to draw. The build writes it by
reading the finished font back, so it describes the font and not the plan.

## What is in it

### Layer 1: Unicode

Some kinds overlap, so these do not add up to the total.

| Kind | Examples | Characters |
|---|---|---|
| **Chinese characters** | Common, rare and historical | 103,352 |
| **Korean** | Hangul syllables and letters | 11,739 |
| **Ancient Chinese Seal script** | New in Unicode 18 | 11,328 |
| **Other East Asian scripts** | Tangut 7,061, Yi 1,220, Jurchen 965 | 9,246 |
| **Living alphabets and syllabaries** | Latin, Greek, Cyrillic, Arabic, Hebrew, Devanagari, Thai, Khmer, Ethiopic, Cherokee and many more | 175 scripts in all, ancient ones included |
| **Hieroglyphs** | Egyptian 5,105, Anatolian 583 | 5,688 |
| **Cuneiform** | Signs, numbers, early forms | 1,557 |
| **Sign language** | Sutton SignWriting | 672 |
| **Touch** | Braille patterns | 256 |
| **Sound** | Phonetic letters, including the IPA | 304 |
| **Mathematics** | Operators, number forms, math alphabets | 1,898 |
| **Music** | Western, Byzantine, Znamenny, ancient Greek | 807 |
| **Arrows** | | 710 |
| **Pictographs and emoji** | People, animals, transport, maps. One color | 1,352 |
| **Shapes and early computer graphics** | Boxes, blocks, geometric shapes | 1,321 |
| **Technical symbols** | Keyboard, electronics, engineering | 256 |
| **Games** | Chess, cards, mahjong, dominoes | 328 |
| **Alchemy** | | 128 |
| **Divination** | I Ching and Tai Xuan Jing | 151 |
| **Ornaments** | Dingbats | 240 |
| **Money** | Currency signs | 37 |

### Layer 2: Symbols from outside Unicode

These are part of the same font file.

| Set | What it adds | Characters | Source |
|---|---|---|---|
| **Music** | Noteheads, ornaments, microtones, tablature | 3,435 | Bravura, which follows the SMuFL standard |
| **Medieval** | Manuscript letterforms, ligatures, abbreviations | 1,109 | Junicode |
| **Conlangs and more** | Tengwar, Klingon, sitelen pona and other private-use symbols | 16,199 | Fairfax HD |

Fields outside Unicode number their symbols themselves, and the numbers clash. So each set is a font of its own inside the
file and keeps the codes its field uses. Where codes clash, a symbol also gets one that is unique across Symbology.
The build lists them in `extra-codes.tsv`.

### Layer 3: Styles (planned)

![Fourteen writing samples, plain on the left and in a calligraphic style on the right](docs/images/symbology-styles.png)

Every script has its own tradition of beauty. This layer shows each one in its own: Moul for Khmer, Nastaliq for Urdu, brush
writing for Chinese, Japanese and Korean, blackletter for Latin. The picture uses existing open fonts, to show the idea.

## How we do it

1. **Use what exists.** People have spent decades on open fonts. We take each character from the best one we have.
2. **Merge with the rules, not just the shapes.** Arabic letters join and Khmer letters stack because of rules inside a font.
   The main parts keep those rules.
3. **Fill the gaps in order.** A glyph we drew comes first, then an outline from an open font, and last a pixel drawing from
   GNU Unifont, which holds the place.
4. **Draw what nobody has.** The 135 placeholders are the list of work.
5. **Count from the finished font.** A character is counted as drawn only if the font puts something on the page for it.
   Characters that Unicode defines as blank are kept apart.
6. **Stay open.** Every source allows reuse. We do not trace proprietary fonts. We may note which symbols they have, then draw
   our own from independent sources such as manuscripts, standards and signs, and record those sources.
7. **Work with the people who use the script.** They decide when a letter looks right, and are credited.

### One font, one file

A normal font holds at most 65,535 glyphs, and Unicode has far more characters than that. So there are two ways to be "one font":

- **Now:** one collection file, `Symbology.ttc`, with 16 fonts inside. On web pages, `symbology.css` joins them under one name.
- **Later:** a true single font in the experimental
  [Beyond 64k](https://github.com/harfbuzz/boring-expansion-spec/blob/main/beyond-64k.md) format. HarfBuzz has code for it.
  Browsers do not support it yet.

## Build it

Needs Python 3, about 1 GB of disk space, and an internet connection for the source fonts.

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/get_sources.py     # source fonts, about 315 MB
.venv/bin/python symbology/build.py         # a few minutes on a recent Mac
.venv/bin/python symbology/preview.py       # a page of samples
```

Everything lands in `dist/symbology/`:

| File | What it is |
|---|---|
| `Symbology.ttc` | The font, about 100 MB. Too big for git, so build it yourself |
| `symbology.css` and the `.ttf` and `.otf` files | The same font for web pages |
| `extra-codes.tsv` | Codes of the symbols from outside Unicode |
| `preview.html` | Samples to look at |
| `LICENSE.txt` | Notices of the source fonts. Keep it with the font |

## Draw a glyph

1. Pick a character from [symbology/coverage.md](symbology/coverage.md), such as `10D50`.
2. Draw it as filled shapes in an SVG with `viewBox="0 0 <width> 1000"`. The baseline is at y = 880.
3. Save it as `symbology/glyphs/10D50.svg`.
4. Run `.venv/bin/python symbology/build.py finish`, which takes under a minute.

Your drawing replaces what was there. Add a line to your pull request saying what you based it on.

## The way forward

**1. Finish the drawings.** 135 glyphs:

| Script | Left | Who could help |
|---|---|---|
| Garay, for Wolof | 69 | The authors of its [Unicode proposal](https://www.unicode.org/L2/L2022/22048-garay-script.pdf). They already have a font, so first ask if it can be opened |
| Arabic | 25 | The authors of the [crown letters proposal](https://www.unicode.org/L2/L2024/24131-arabic-crown-letters.pdf) |
| Recent emoji | 17 | |
| Syriac letters for Malayalam | 9 | The author of the [proposal](https://www.unicode.org/L2/L2015/15156-syriac-malayalam.pdf) |
| Khitan, Japanese kana, Tulu-Tigalari, Bengali | 15 | |

Nobody has been contacted yet. The [Script Encoding Initiative](https://sei.berkeley.edu/) at UC Berkeley could help with introductions.

**2. Add more symbols.**

| Collection | What it adds | Status |
|---|---|---|
| [Taiwan's CNS 11643](https://data.gov.tw/dataset/5961) | Up to 21,517 rare Chinese characters | Open license. Next to add. Needs a check for duplicates and a plan for codes |
| [Comprehensive LaTeX Symbol List](https://ctan.org/pkg/comprehensive) | A catalog of over 25,000 symbols in science and other fields | Go through by subject. Check each font's license |
| US Geological Survey map symbols | Geology | License to be checked |
| Blissymbols | A symbolic language | Needs permission |
| Scripts not in Unicode | Maya, Demotic, Book Pahlavi, Rongorongo, Proto-Cuneiform | Needs scholars to agree on the signs first |
| Dance notation, chess variants, circuits | | When someone in the field asks |

**3. Make it beautiful.** Choose our own Latin, since the current one imitates Arial. Match weight and size across scripts without
forcing them to look like Latin. Then build the styles layer, starting with Khmer.

**4. Make it a true single font** in the Beyond 64k format.

### Questions to settle

- Should Symbology move to a repository of its own, and leave Lookalike here? We are open to it. The new work is in one folder, but the
  build still uses Lookalike's code in `scripts/` and its source list, so those would have to come along.
- Is the name free to use? A decorative font called JP Symbology exists, and nobody has done a trademark search.

## Known limits

- One weight and one style so far, regular sans.
- Glyphs come from many designers, so weight and size vary between scripts.
- The extra sets are single shapes without their fonts' rules for joining and positioning.
- Emoji are one color, and joined emoji such as families show as separate pictures.
- Checked in Chromium and in the Mac's text system. Not yet checked in Word, Windows, phones or other browsers.
- No speaker or scholar has reviewed any script yet.

## Repository layout

```
symbology/   the build, drawn glyphs, list of extra sources, coverage report
scripts/     Lookalike's build. Symbology uses its font-merging code
sources/     list of source fonts and their licenses. The fonts are downloaded
docs/        pictures, font notes and Lookalike's README
extension/ cli/ android/ tests/   Lookalike's tools and tests
```

## License and credits

- **The font:** [SIL Open Font License 1.1](https://openfontlicense.org). Use, change and share it, but do not sell it on its own.
- **Code:** [MIT](LICENSE-MIT) or [Apache 2.0](LICENSE-APACHE), whichever you prefer.
- **Unicode data:** [Unicode License v3](LICENSE-UNICODE).

Symbology is made from Liberation, Noto, Noto CJK, Noto Emoji, Plangothic, Jigmo, Kanchenjunga, Kedebideri, Mallige, Lai Tay Original,
UniHieroglyphica, Sealie, Alari Xuwasun Jurchen, Catrinity, GNU Unifont, Bravura, Junicode and Fairfax HD. Their authors did not make or
endorse Symbology, and their reserved names are not used for it.
