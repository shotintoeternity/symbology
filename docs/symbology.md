# Symbology

A font for every character in Unicode, plus as many of the symbols outside it as we can manage.

![Samples of many writing systems and symbols, all drawn by the Symbology font](images/symbology-preview.png)

Unicode 18 has 172,808 characters. We went looking for a font that draws all of them with real outlines and didn't find one, so
we're building it. Getting everything covered comes first. Making it beautiful comes after that.

**Symbology shows every character the way it is meant to look. It does not warn you about fake letters.** A Russian "а" and an English "a"
look the same in it. Its sister font [Lookalike](lookalike.md) marks those.

The font is on the [Releases](../../../releases) page, in `Symbology-0.2.zip`. Unpack it, then open `Symbology.ttc` to install it.
Keep `LICENSE.txt` with the font if you pass it on.

To see every glyph, install the font, then open `browse.html` from the same zip in Chrome. You can search it by name,
code or character.

This is an early prototype. Every character now has a real outline, including 135 that we drew because no open font had them. Those are
first drafts, and people who read the scripts still need to check them.

**Status:** early prototype, version 0.2. It has its own version number, separate from Lookalike's.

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
| Drawn by us, because no open font had them | 135 |
| Still a pixel placeholder | 0 |
| Extra symbols from outside Unicode | 22,028 |

The full count is in [symbology/coverage.md](../symbology/coverage.md). The build writes that file by
opening the finished font and checking what's in it.

## What is in it

### Layer 1: Unicode

This isn't a full breakdown, and some rows overlap, so don't expect the numbers to add up to the total.

| Kind | Examples | Characters |
|---|---|---|
| Chinese characters | Common, rare and historical | 103,352 |
| Korean | Hangul syllables and letters | 11,739 |
| Ancient Chinese Seal script | New in Unicode 18 | 11,328 |
| Other East Asian scripts | Tangut 7,061, Yi 1,220, Jurchen 965 | 9,246 |
| Living alphabets and syllabaries | Latin, Greek, Cyrillic, Arabic, Hebrew, Devanagari, Thai, Khmer, Ethiopic, Cherokee and many more | 175 scripts in all, ancient ones included |
| Hieroglyphs | Egyptian 5,105, Anatolian 583 | 5,688 |
| Cuneiform | Signs, numbers, early forms | 1,557 |
| Sign language | Sutton SignWriting | 672 |
| Touch | Braille patterns | 256 |
| Sound | Phonetic letters, including the IPA | 304 |
| Mathematics | Operators, number forms, math alphabets | 1,898 |
| Music | Western, Byzantine, Znamenny, ancient Greek | 807 |
| Arrows | | 710 |
| Pictographs and emoji | People, animals, transport, maps. One color | 1,352 |
| Shapes and early computer graphics | Boxes, blocks, geometric shapes | 1,321 |
| Technical symbols | Keyboard, electronics, engineering | 256 |
| Games | Chess, cards, mahjong, dominoes | 328 |
| Alchemy | | 128 |
| Divination | I Ching and Tai Xuan Jing | 151 |
| Ornaments | Dingbats | 240 |
| Money | Currency signs | 37 |

### Layer 2: Symbols from outside Unicode

These ship in the same font file.

| Set | What it adds | Characters | Source |
|---|---|---|---|
| Music | Noteheads, ornaments, microtones, tablature | 3,435 | Bravura, which follows the SMuFL standard |
| Medieval | Manuscript letterforms, ligatures, abbreviations | 1,109 | Junicode |
| Conlangs and more | Tengwar, Klingon, sitelen pona and other private-use symbols | 16,199 | Fairfax HD |
| Sign language | HamNoSys, which writes down hand shapes, places and movements | 201 | University of Hamburg |
| Weather | Clouds, fronts, wind, and the symbols on weather station maps | 539 | World Meteorological Organization |
| Symbols: signs and emblems | Triquetra, valknut, ouroboros, horseshoe and others that have no character in Unicode | 26 | Drawn for this font |
| Symbols: caves | The signs that keep turning up in Ice Age caves in Europe, such as the negative hand | 28 | Drawn for this font, after the types in Genevieve von Petzinger's survey |
| Symbols: dance | Labanotation's direction signs, at three heights | 33 | Drawn for this font |
| Symbols: heraldry | Colors as engravers' lines, furs, and the main shapes on shields | 24 | Drawn for this font |
| Symbols: crochet | The basic stitches | 7 | Drawn for this font |
| Symbols: parks | Trails, animals, boats, services and other signs on park maps | 293 | US National Park Service |
| Symbols: harag | Woven headpieces, after Ethiopian books | 3 | Drawn for this font |
| Symbols: munjado | The eight Confucian virtues as Korean picture letters, with a carp, a dragon, a crab and the hare in the moon | 8 | Traced from a [painted screen](https://www.clevelandart.org/art/2017.6) that the Cleveland Museum of Art gave to the public domain |
| Symbols: Book Pahlavi | The script of Zoroastrian books in Middle Persian, one form of each letter | 46 | Drawn for this font, after the [Unicode proposal](https://www.unicode.org/L2/L2024/24040r-book-pahlavi.pdf) |
| Symbols: hobo signs | What hobos are said to have chalked on fences (11), and French beggars' signs from a newspaper of 1921 (17) | 28 | Drawn for this font, mostly after [a museum board](https://commons.wikimedia.org/wiki/File:Hobo_signs_and_symbols.jpg) and [the newspaper](https://commons.wikimedia.org/wiki/File:Beggersignsinfrance-sept1921.jpg) |
| Symbols: transport | Airport and station signs by AIGA and the US Department of Transportation | 49 | Public domain |

Each of these fields hands out its own codes, and the codes clash. A music symbol and a medieval letter can have the same number.
To get around that, each set is a separate font inside the file and keeps the codes its field already uses. Symbols whose codes
could clash also get a second one that nothing else in Symbology has. The 205 medieval letters whose own codes are
F0000 or higher only have the second one, because other sets use those numbers. The weather symbols and our own had no
codes, so they only have ours. [extra-codes.tsv](../fonts/extra-codes.tsv) lists them all, with names for the sign language, weather and
symbols sets.

![Letters with stacked accents, sign language notation and weather symbols, all in Symbology](images/symbology-signs.png)

![The Garay alphabet and 26 symbols, all drawn for this font](images/symbology-drawn.png)

![The other 66 characters we drew: emoji, Arabic crown letters and phrases, Syriac, Khitan, kana and more](images/symbology-drawn-2.png)

![Cave signs, dance notation, heraldry, crochet stitches and park signs](images/symbology-signs-2.png)

![Eight Korean picture letters, hobo signs, transport signs, and the letters of Book Pahlavi](images/symbology-signs-3.png)

[What could still go in](catalog.md) is our list of signs we're still missing.

### Layer 3: Styles

Each script should also come in styles from its own tradition. There are 85 so far, in 34 scripts and languages. You pick one by
name, such as "Symbology Arabic Nastaliq" or "Symbology Latin Fraktur".

![Ornamental styles: Armenian birds, Georgian vines, Khmer flames, Slavic beasts, Latin gospel letters, floriated Kufic, crowned Hebrew, Chinese bird and seal script, and Ranjana](images/symbology-ornaments.png)

We drew the ornament of eight of them ourselves, on top of open fonts, so the letters still join and stack as they should:

| Style | What it is |
|---|---|
| Armenian Birds | Capitals made of birds and fish, after the initials in medieval gospel books |
| Georgian Vines | Asomtavruli capitals with vines, beads and flowers |
| Khmer Flame | Moul letters with flames cut into the strokes. Turn on stylistic set 1 (`ss01`) and consonants get a crown of flames |
| Latin Insular | Uncials with a cord down each stroke and rows of dots around them, after Irish and Northumbrian gospel books |
| Cyrillic Beasts | Capitals of braided straps with dragon heads, after the initials in Slavic books of the 13th and 14th centuries |
| Chinese Bird | Seal script with birds on the ends of its strokes, after the inscriptions on swords from Yue and Wu, around 500 BC. 2,117 seal characters have birds, and the rest stay plain |
| Arabic Floriated | Kufic with stems that end in leaves |
| Hebrew Crowned | The tagin that scribes put on 13 letters of a Torah scroll, final forms included. This is a picture of the custom, not a text fit for ritual use |

![One line of text in each of the 85 styles](images/symbology-styles.png)

| | Styles |
|---|---|
| Khmer | Moul, Moulpali, Bokor, Angkor, Fasthand, Metal, Taprom, Flame |
| Arabic | Naskh, Nastaliq, Ruqaa, Kufi, OldKufi (early manuscripts), Kano (writing boards of northern Nigeria and Niger), Poster (Egyptian film posters), Floriated |
| Hebrew | Book, Rashi, Solitreo (the cursive of Judeo-Spanish), Crowned |
| Syriac | Serto (western), Madnhaya (eastern) |
| Devanagari | Book, Jain (a Kalpasutra manuscript from 1503), Signpainter (from the Mumbai local railway), Plump, Handwriting |
| Bengali, Gurmukhi, Kannada | Book, Lettering |
| Telugu | Book, Lettering, Ornamental |
| Gujarati | Handwriting, Signpainter (street lettering), Inline |
| Tamil | Book, Handwriting |
| Malayalam | Handwriting |
| Sinhala | Book, Stencil |
| Odia, Lao, Lanna, Burmese, Ethiopic, Greek | Book |
| Georgian | Book, Vines |
| Armenian | Book, Birds |
| Thai | Rattanakosin, Swash, Pen |
| Tibetan | Uchen, Ume (headless, in a modern hand) |
| Phags-pa | Tibetan |
| Chinese | Seal (type modern Chinese and it shows the ancient form), Bird, Kaishu (regular), Xingshu (running), Caoshu (grass) |
| Japanese | Brush, Hentaigana (old kana dropped in 1900) |
| Korean | Brush, Myeongjo |
| Latin | Fraktur, Uncial, Foundational, Roman (after inscriptions), Spencerian, Needlepoint (a Berlin pattern from about 1880), Insular |
| Cyrillic | Ustav, Slavonic, Handwriting, Beasts |
| Glagolitic | Manuscript |
| Newa | Ranjana (the ceremonial script of Nepal, which has no codes of its own yet. Type it as Newa) |
| Nushu, Tai Viet | Traditional |
| Adlam | Lettering |

They come from open fonts, and we named them for the tradition. Most cover the everyday letters of their script and leave out rare
ones. The [coverage report](../symbology/coverage.md) has the numbers. Only the Khmer styles are filled up: we added the number and date
signs they lack from the plain Khmer, so those don't match the style yet.

![Kingdom of Cambodia written in the plain Khmer and in six styles](images/symbology-khmer.png)

Three styles are out for now: Thuluth and Diwani for Arabic, and Joyig, the cursive of Bhutan. We could not find a license that lets us
use the fonts they came from (Layla Thuluth, Layla Diwani and DDC Joyig). They can come back when we have it in writing.

Still to find or draw: clerical script for Chinese, the brush-written Umê hands of Tibet, more temple hands of Southeast Asia, and Mongolian calligraphy. The
[catalog](catalog.md) says where we looked.

## How we do it

Most of the work has already been done by other people, over decades, in open fonts. For each character we use the best open
drawing we have. The main parts also keep the rules inside those fonts, because without them Arabic letters don't join and
Khmer letters don't stack.

When several drawings are available for a gap, the order is:

1. a glyph drawn for this project
2. an outline from an open font
3. a pixel drawing from GNU Unifont, as a placeholder (none are left)

A character only counts as drawn if the finished font puts something on the page for it.
Characters that Unicode defines as blank are counted separately.

Every source has to allow reuse. We don't trace proprietary fonts. We might look at which symbols they include, but then we draw
our own from independent sources such as manuscripts, standards or signs, and write down what we used.

We also want people who read each script to decide when a letter looks right, and to be credited for it. That hasn't started yet.

### One font, one file

An ordinary font file can hold 65,535 glyphs, which is well short of Unicode. For now we get around this with a collection:
`Symbology.ttc` is one file with 104 fonts inside. On web pages, `symbology.css` joins them under one name.

Later we'd like to make a true single font in the experimental
[Beyond 64k](https://github.com/harfbuzz/boring-expansion-spec/blob/main/beyond-64k.md) format. HarfBuzz already has code for it,
but browsers don't support it yet.

## Build it

You only need this to change the font.

You need Python 3.13, about 1 GB of disk space, and an internet connection to download the source fonts.

On a Mac or Linux:

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/get_sources.py     # source fonts, about 315 MB
.venv/bin/python symbology/build.py         # a few minutes on a recent Mac
.venv/bin/python symbology/browse.py        # the page of every glyph, and the zip
.venv/bin/python tests/symbology.py         # checks the finished font
```

On Windows:

```powershell
py -3.13 -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
$env:PYTHONUTF8 = 1
.venv/Scripts/python scripts/get_sources.py
.venv/Scripts/python symbology/build.py
.venv/Scripts/python symbology/browse.py
.venv/Scripts/python tests/symbology.py
```

`symbology/preview.py` and `symbology/styles.py` make the sample pages that the pictures here come from.

Everything lands in `dist/symbology/`:

| File | What it is |
|---|---|
| `Symbology.ttc` | The font |
| `Symbology-0.2.zip` | The font with its license, the table of codes and the page of every glyph. This goes on the Releases page |
| `symbology.css` and the `.ttf` and `.otf` files | The same font for web pages |
| `preview.html`, `styles.html` | Samples to look at |

The font is over 100 MB, so it stays out of the repository. The license, the table of codes and the glyph page go to `fonts/`.

GitHub can also build it: Actions, Build Symbology, Run workflow. The zip is under Artifacts for a day.

To publish a version, set `VERSION` in `symbology/build.py`, build, and put the zip on a release with the tag `symbology-` and the number.
Tags that start with `v` are for Lookalike, and they start its Mac tests.

## Draw a glyph

1. Pick a character you want to improve, such as `10D50`.
2. Draw it as filled shapes in an SVG with `viewBox="0 0 <width> 1000"`. The baseline is at y = 880.
3. Save it as `symbology/glyphs/10D50.svg`.
4. Run `.venv/bin/python symbology/build.py finish`. It needs one full build first, and then takes under a minute.

**This works for characters that stand alone.** Letters that join, stack or carry marks, such as Arabic beh or Khmer ka, need their
font's rules, and a single drawing would break the words they are in. The build stops and names them. To add one anyway,
list it in `JOIN` in `symbology/build.py` with a letter from the same script, and draw its joined forms in `symbology/glyphs/joined/`.

Your drawing replaces whatever was there. Run `.venv/bin/python symbology/browse.py` to update the page that shows every glyph. In your pull request, say what you based it on.

The ornamental styles come from the programs in [symbology/ornaments/](../symbology/ornaments/). `make.py` writes their outlines, and it
needs skia-pathops and numpy. The cave, dance, heraldry and crochet signs are in [symbology/signs.py](../symbology/signs.py).

## The way forward

### Finish the drawings

None are left as pixels. The 135 we drew need a review:

| Script | Characters | Based on | Who could check them |
|---|---|---|---|
| Garay, for Wolof | 69 | Assane Faye's handwritten primer and Unicode's chart | The authors of its [Unicode proposal](https://www.unicode.org/L2/L2022/22048-garay-script.pdf) |
| Arabic crown letters and phrases | 25 | Unicode's charts, built with this font's own Arabic letters | The authors of the [crown letters proposal](https://www.unicode.org/L2/L2024/24131-arabic-crown-letters.pdf) |
| Recent emoji | 17 | Our own pictures | |
| Syriac letters for Malayalam | 9 | Unicode's chart | The author of the [proposal](https://www.unicode.org/L2/L2015/15156-syriac-malayalam.pdf) |
| Khitan, Japanese kana, Tulu-Tigalari, Bengali | 15 | Unicode's charts | |

The Syriac letters for Malayalam join to their neighbors, following the shapes in their proposal. The Arabic crown letters join the
letter after them. To change a drawing, edit its lines in
[symbology/drawings.py](../symbology/drawings.py) (Garay) or [symbology/drawings2.py](../symbology/drawings2.py) (the rest).

We've written to authors of the Garay, Arabic and Syriac proposals and are waiting to hear back. The [Script Encoding Initiative](https://sei.berkeley.edu/) at UC Berkeley could help with introductions.

### Add more symbols

| Collection | What it adds | Status |
|---|---|---|
| [Taiwan's CNS 11643](https://data.gov.tw/dataset/5961) | Up to 21,517 rare Chinese characters | Open license. Next to add. Needs a check for duplicates and a plan for codes |
| [Comprehensive LaTeX Symbol List](https://ctan.org/pkg/comprehensive) | A catalog of over 25,000 symbols in science and other fields | Go through by subject. Check each font's license |
| US Geological Survey map symbols | Geology | License to be checked |
| [Blissymbols](https://www.blissymbolics.org/) | A symbolic language | Open, but its license (CC BY-SA) asks that whatever uses it carry the same one, and ours differs. We'd ask |
| Scripts not in Unicode | Maya, Demotic, Rongorongo, Linear Elamite, Proto-Cuneiform | Needs scholars to agree on the signs first. Book Pahlavi is in, but its letters can't join until it has codes |
| The rest of dance notation, chess variants, circuits | | When someone in the field asks |

### Make it beautiful

The Latin letters currently imitate Arial, and we want to choose our own. We also want scripts to match in weight and size without
being bent to look like Latin. The styles layer grows alongside that. It has 85 so far.

The true single font is a separate job and can happen at any point.

### Questions to settle

- Is the name free to use? A decorative font called JP Symbology exists, and we haven't done a trademark search.

## Known limits

- One weight so far. 34 scripts and languages have other styles, and most of those lack rare letters.
- The glyphs come from many designers, so weight and size vary between scripts.
- The extra sets are single shapes without their fonts' rules for joining and positioning.
- Emoji are one color, and joined emoji such as families show as separate pictures.
- We've looked at it in Chrome on Mac and Windows and opened it in the Mac's text system. We haven't tried Word, phones or other browsers.
- Windows lists every font inside the file by itself. "Symbology" holds 19,566 characters there, and Chinese, emoji and the rest are under names
  such as "Symbology CJK". It also cuts names after 31 letters, so two of the Devanagari styles lose their last one.
- Programs do not know the newest letters yet. The Bengali letter 11DF1, new in Unicode 18, shows a dotted circle before a vowel sign.
- Nobody who reads or studies these scripts has reviewed them yet.

## License and credits

- The font: [SIL Open Font License 1.1](https://openfontlicense.org). Use, change and share it, but do not sell it on its own.
- Two of the fonts inside the file, sign language and weather: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Use them for
  anything, but credit their makers. [LICENSE.txt](../fonts/LICENSE.txt) has the wording.
- Code: [MIT](../LICENSE-MIT) or [Apache 2.0](../LICENSE-APACHE), whichever you prefer.
- Unicode data: [Unicode License v3](../LICENSE-UNICODE).

[@shotintoeternity](https://github.com/shotintoeternity) designed and built Symbology.

Symbology is made from Liberation, Noto, Noto CJK, Noto Emoji, Plangothic, Jigmo, Kanchenjunga, Kedebideri, Mallige, Lai Tay Original,
UniHieroglyphica, Sealie, Alari Xuwasun Jurchen, Catrinity, Bravura, Junicode, Fairfax HD, HamNoSys by Thomas Hanke, the World Weather Symbols of the World Meteorological Organization, and the Khmer fonts Moul, Moulpali, Bokor, Angkor, Fasthand, Metal and Taprom.
The other styles are made from Amiri, Noto Nastaliq Urdu, Aref Ruqaa, Reem Kufi, Frank Ruhl Libre, Noto Rashi Hebrew, Solitreo,
Tiro, Yatra One, Kalam, Galada, Farsan, Kavivanar, Ravi Prakash, Chilanka, Abhaya Libre, Srisakdi, Charmonman, Jomolhari, Abyssinica
SIL, Ma Shan Zheng, Zhi Mang Xing, Liu Jian Mao Cao, Yuji Boku, Nanum Brush Script, Song Myung, UnifrakturMaguntia, Uncial Antiqua,
Fondamento, GFS Didot, Ruslan Display, Ponomar, Marck Script, Qahiri, Alkalami, Rakkas, Jaini, Modak, Shrikhand, Kumar One Outline, Langar, Dhurjati, Akaya Kanadaka, Stick No Bills,
Charm, Payap Lanna, BabelStone Phags-pa Tibetan A, Yuji Hentaigana Akari, Ballet, Cinzel Decorative, Jacquard 24,
Shafarik, Nithya Ranjana, Noto Traditional Nushu, ADLaM Display, Tai Heritage Pro and an Umê font by Kedi Zhang. The seal and bird styles are made from Sealie, and
[OpenCC](https://github.com/BYVoid/OpenCC) (Apache 2.0) worked out which modern character goes with which seal character. The park signs are from the US National Park Service. Their authors did not make or
endorse Symbology, and their reserved names are not used for it.
