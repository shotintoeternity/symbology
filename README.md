# Symbology

**Our goal is creating a single font for  every symbol that people use to communicate.**

![Sixty glyphs from Symbology: among them a cave hand, a scarab, a bear, an Armenian letter made of birds, a Korean picture letter, an ouroboros, a treble clef, a mahjong tile and a hobo sign for a kind lady](docs/images/symbology-hero.png)

We use language and symbols to make art, literature, religious texts, scientific documents, and more, and those are the signs that form our language and communication. Most fonts show a lot of those characters as empty boxes (or "tofu" as typographers call these blank symbols), and the meaning behind them gets lost. That's why we created Symbology. Symbology contains all 172,808 characters in Unicode 18, along with 75,306 symbols that Unicode doesn't have.

**[See every letter](https://shotintoeternity.github.io/symbology/)** · **[Download the font](../../releases/latest)**

## What's in it

**Every character in Unicode.** That covers 175 scripts, living and ancient: Khmer, Arabic, Cherokee, cuneiform, 5,105 Egyptian hieroglyphs,
and more than 100,000 Chinese characters. It also has braille, chess, alchemy and emoji. We drew 135 characters ourselves, because
no open font had them.

**Signs from outside Unicode.** They include Ice Age cave signs, music notation, medieval letters, Tolkien's Tengwar, Klingon, sign language
notation, weather maps, dance steps, heraldry, knitting charts, park signs, hobo signs, Icelandic magical staves,
139 Adinkra stamps from Ghana, and 1,482 Japanese family crests.

**New in 0.5.** 18,880 rare Chinese characters from Taiwan's national standard. The first writing we know of, on clay from Iraq and Iran:
3,580 signs. The Voynich manuscript, Rongorongo, Maya and Aztec glyphs, Cretan hieroglyphs, Byblos, Nsibidi, Dongba and Blissymbols.
2,983 symbols from machines and their controls, 1,943 for astronomy, 2,962 from army maps, and signs for sea charts, circuits, rocks,
crystals, games and screens. We drew colors as lines, the way engravers did.

![Thirty Japanese family crests, eighteen Icelandic staves, and knitting chart signs](docs/images/symbology-crests.png)

![Eight Korean picture letters, hobo signs, transport signs, and the letters of Book Pahlavi](docs/images/symbology-signs-3.png)

**Styles from each script's own tradition.** There are 89 styles so far in 34 scripts and languages: Khmer letters cut with flames, Armenian capitals made of
birds and fish, Chinese seal script with birds on its strokes, crowned Hebrew, and Arabic for writing boards in northern Nigeria.

![Ornamental styles: Armenian birds, Georgian vines, Khmer flames, Slavic beasts, Latin gospel letters, floriated Kufic, crowned Hebrew, Chinese bird and seal script, and Ranjana](docs/images/symbology-ornaments.png)

[See the full list](docs/symbology.md#what-is-in-it), with sources and more pictures.

## Get it

1. Pick one and unzip it:
   - [Symbology Unicode](https://github.com/shotintoeternity/symbology/releases/download/symbology-0.5/Symbology-0.5-Unicode.zip) **(recommended for most users)**, 53 MB. All 172,808 characters in Unicode 18. It leaves out the 75,306 symbols from outside Unicode, and the styles.
   - [Symbology](https://github.com/shotintoeternity/symbology/releases/download/symbology-0.5/Symbology-0.5.zip) **(full symbol set)**, 126 MB. Every character, every symbol and all 89 styles.
2. Open the `.ttc` file to install the font. Install one or the other, not both.

Only want some of the symbols? [Font packs](docs/packs.md) have music, astronomy, first writing, Arabic styles and more. The smallest is under 1 MB.

Just want to look? [See every glyph online](https://shotintoeternity.github.io/symbology/). You can search by name, code or character. To use it offline, [download the page](https://github.com/shotintoeternity/symbology/releases/latest/download/symbology-every-glyph.zip) (105 MB),
unzip it, and open it in your browser. The font is inside it, so there's nothing to install.

To use a style, pick it by name in your font menu, such as "Symbology Khmer Flame" or "Symbology Arabic Nastaliq".

This is an early prototype. People who read these scripts haven't checked the letters yet, and the 135 we drew are first drafts. The
[known limits](docs/symbology.md#known-limits) say what else to expect.

Letters that look alike in real life look alike here too, so don't use Symbology to check whether a link or a sender is genuine.

**Related project:** [Lookalike](https://github.com/shotintoeternity/lookalike), [@jvanschaack](https://github.com/jvanschaack)'s font for spotting fake letters and hidden characters.

## Help us fill in the rest

- **Do you read one of these scripts or languages?** Tell us which letters look wrong, and we'll make sure to credit you.
- **Do you know a sign we're missing?** Check [what we've found](TASKS.md) and [what we still need](docs/still-to-include.md), then [open an issue](../../issues). A source helps, like a book,
  a photograph or a manuscript.
- **Do you draw?** [Draw a glyph](docs/symbology.md#draw-a-glyph) as an SVG and send it in.

[The way forward](docs/symbology.md#the-way-forward) covers what we plan to add next.

## Build it

You need Python 3.13 and about 1 GB of disk space. [Build Symbology](docs/symbology.md#build-it) has the steps.

## Credits

- Kevin Carter ([@shotintoeternity](https://github.com/shotintoeternity)) had the idea for Symbology and is the primary designer and maintainer of the project.
- Jonathan VanSchaack ([@jvanschaack](https://github.com/jvanschaack)) wrote the shared build that Symbology grew from, which picks and merges the open fonts. He also
  brought Symbology into this repository and published its releases.
- Most of the glyphs were drawn by other people over decades, and they've been shared with the community in open fonts. Below are the fonts and the people behind them:

**The main font**

| Font | Made by | What Symbology used |
|---|---|---|
| [Liberation](https://github.com/liberationfonts/liberation-fonts) | Red Hat, Google | Latin, Greek and Cyrillic |
| [Noto](https://notofonts.github.io/), [Noto CJK](https://github.com/notofonts/noto-cjk), [Noto Emoji](https://github.com/googlefonts/noto-emoji) | Google, Monotype, Adobe and many others | Most of the world's scripts, Chinese, Japanese, Korean and emoji |
| [Plangothic](https://github.com/Fitzgerald-Porthmouth-Koenigsegg/Plangothic_Project) | Fitzgerald P. Köeingsegg | Rare Chinese characters |
| [Jigmo](https://kamichikoichi.github.io/jigmo/) | Koichi Kamichi | Rare Chinese characters |
| [Sealie](https://github.com/iebb/sealie) | ieb and contributors | Ancient Chinese Seal script |
| [UniHieroglyphica](https://github.com/thesaurus-linguae-aegyptiae/unihieroglyphica) | Michel Suignard, Jochen Hallof, Hans van den Berg and others | Egyptian hieroglyphs |
| [Alari Xuwasun Jurchen](https://dorontu.com/) | Sulfa, Dooran and Raxon7 | Jurchen |
| [Kanchenjunga](https://github.com/silnrsi/font-kanchenjunga), [Kedebideri](https://github.com/silnrsi/font-kedebideri) | SIL | Kirat Rai, Beria Erfe |
| [Mallige](https://github.com/TantryTuluFonts/Mallige_unicode) | Prahlad Prasad Tantry | Tulu-Tigalari |
| [Lai Tay Original](https://github.com/ruzvaliakhmetov/lai-tay-original) | Nguyen Viet Khoi, Sam Cong Danh | Tai Yo |
| [Catrinity](https://catrinity-font.de/) | Alexander Lange | Characters the others lack |

**Beyond Unicode**

| Source | Made by | What Symbology used |
|---|---|---|
| [Bravura](https://github.com/steinbergmedia/bravura) | Daniel Spreadbury and others, Steinberg | Music |
| [Junicode](https://github.com/psb1558/Junicode-font) | Peter S. Baker | Medieval letters |
| [Fairfax HD](https://github.com/kreativekorp/open-relay) | Kreative Software | Tengwar, Klingon, sitelen pona and more |
| [HamNoSys](https://doi.org/10.25592/uhhfdm.9725) | Thomas Hanke, University of Hamburg | Sign language notation |
| [World Weather Symbols](https://github.com/OGCMetOceanDWG/WorldWeatherSymbols) | World Meteorological Organization | Weather |
| [Kamon Crests](https://github.com/johnmorrisdotca/kamon-crests) | John Morris | Japanese family crests |
| [Armoria](https://github.com/Azgaar/armoria) | Azgaar | Heraldic crosses |
| [Adinkra chart](https://commons.wikimedia.org/wiki/File:Gyaman_Adinkra_Symbols.jpg) | Bosomba Amosah | 108 Adinkra signs |
| [CNS 11643](https://data.gov.tw/dataset/5961) | Ministry of Digital Affairs, Taiwan | Rare Chinese characters |
| [CDLI](https://cdli.mpiwg-berlin.mpg.de) | Jacob L. Dahl, Robert K. Englund and the Cuneiform Digital Library Initiative | Proto-Cuneiform, Proto-Elamite |
| [Gonzaleph](https://github.com/vince-gonzalez/gonzaleph) | Vince Gonzalez | The Voynich manuscript's script |
| [Byblos Syllabary](https://github.com/justinmeader/byblos-syllabary-font) | Hans van Deukeren, Justin Meader | Byblos script |
| [Wikimedia Commons](https://commons.wikimedia.org) | More than 2,000 artists, [listed one by one](fonts/LICENSE.txt) | Rongorongo, Maya, machines, astronomy, safety and many more |
| LaTeX fonts: [epiolmec](https://ctan.org/pkg/epiolmec), [protosem](https://ctan.org/pkg/protosem), [svrsymbols](https://ctan.org/pkg/svrsymbols), [cryst](https://ctan.org/pkg/cryst), [knitting](https://ctan.org/pkg/knitting), [dictsym](https://ctan.org/pkg/dictsym) | Apostolos Syropoulos, Peter Wilson, Ulrich Müller, Ariel Barton, Georg Verweyen and others | Epi-Olmec, Proto-Sinaitic, physics, crystals, knitting, dictionaries |
| [Material Symbols](https://github.com/google/material-design-icons), [Maki](https://github.com/mapbox/maki), [Temaki](https://github.com/rapideditor/temaki), [Health Icons](https://github.com/resolvetosavelives/healthicons) | Google, Mapbox, OpenStreetMap contributors, Resolve to Save Lives | Screens, maps, health |
| [Electronic Symbols](https://github.com/chris-pikul/electronic-symbols), [ElectricalSymbolLibrary](https://github.com/basverdoes/ElectricalSymbolLibrary) | Chris Pikul, Bas Verdoes | Circuits |
| [Joint Military Symbology](https://github.com/Esri/joint-military-symbology-xml), [Nautical Chart Symbols](https://github.com/Esri/nautical-chart-symbols) | Esri and contributors | Army maps, sea charts |
| [Geologic patterns](https://github.com/davenquinn/geologic-patterns) | US Geological Survey, Daven Quinn | Rock patterns |
| [gsymblib](https://github.com/afrigeri/geologic-symbols-qgis) | Alessandro Frigeri and contributors | Lines and points on geological maps |
| [Nautical symbols](https://github.com/karlnorling/nautical-symbols), [Railway signals](https://github.com/Nakaner/railway-signals) | Karl Norling, Michael Reichert and others | Flags at sea, railway signals |
| [game-icons.net](https://game-icons.net) | Lorc, Delapouite and others | Games |
| [OpenMoji](https://openmoji.org) | HfG Schwäbisch Gmünd | Emergencies, climate, health |
| [Woodcut Tarot](https://github.com/SONDLecT/woodcut-tarot) | SONDLecT, after Jean Noblet, about 1650 | Tarot cards |
| [Park signs](https://github.com/nationalparkservice/symbol-library) and [transport signs](https://commons.wikimedia.org/wiki/Category:AIGA_symbol_signs) | US National Park Service, AIGA | Map and station signs |

**Styles**

| Script | Fonts and their makers |
|---|---|
| Khmer | [Moul](https://fonts.google.com/specimen/Moul), [Moulpali](https://fonts.google.com/specimen/Moulpali), [Bokor](https://fonts.google.com/specimen/Bokor), [Angkor](https://fonts.google.com/specimen/Angkor), [Fasthand](https://fonts.google.com/specimen/Fasthand), [Metal](https://fonts.google.com/specimen/Metal) and [Taprom](https://fonts.google.com/specimen/Taprom), all by Danh Hong |
| Arabic | [Amiri](https://fonts.google.com/specimen/Amiri), [Reem Kufi](https://fonts.google.com/specimen/Reem+Kufi) and [Qahiri](https://github.com/aliftype/qahiri) (Khaled Hosny), [Amiri 2](https://github.com/aliftype/amiri2) (Khaled Hosny, AGPL), [Aref Ruqaa](https://fonts.google.com/specimen/Aref+Ruqaa) (Abdullah Aref), [Noto Nastaliq Urdu](https://fonts.google.com/specimen/Noto+Nastaliq+Urdu) (Patrick Giasson, Kamal Mansour), [Alkalami](https://fonts.google.com/specimen/Alkalami) (Becca Hirsbrunner Spalinger, SIL), [Rakkas](https://fonts.google.com/specimen/Rakkas) (Zeynep Akay), [Layla Thuluth](https://fontlibrary.org/en/font/layla-thuluth) and [Layla Diwani](https://fontlibrary.org/en/font/layla-diwani) (Mohammed Isam) |
| Hebrew | [Frank Ruhl Libre](https://fonts.google.com/specimen/Frank+Ruhl+Libre) (Yanek Iontef), [Noto Rashi Hebrew](https://fonts.google.com/specimen/Noto+Rashi+Hebrew) (Borys Kosmynka), [Solitreo](https://fonts.google.com/specimen/Solitreo) (Nathan Gross, Bryan Kirschen) |
| Syriac | [Noto Sans Syriac Eastern](https://fonts.google.com/specimen/Noto+Sans+Syriac+Eastern) and [Western](https://fonts.google.com/specimen/Noto+Sans+Syriac+Western) (Patrick Giasson, Monotype) |
| Devanagari | [Tiro Devanagari](https://fonts.google.com/specimen/Tiro+Devanagari+Sanskrit) (John Hudson, Fiona Ross), [Jaini](https://fonts.google.com/specimen/Jaini) (Maithili Shingre, Girish Dalvi, Taresh Vohra), [Yatra One](https://fonts.google.com/specimen/Yatra+One) (Catherine Leigh Schmidt), [Modak](https://fonts.google.com/specimen/Modak) (Sarang Kulkarni, Maithili Shingre, Noopur Datye), [Kalam](https://fonts.google.com/specimen/Kalam) (Lipi Raval, Jonny Pinhorn) |
| Bengali, Gurmukhi, Kannada, Telugu, Tamil | [Tiro](https://github.com/TiroTypeworks/Indigo) (John Hudson, Fiona Ross, Fernando Mello), [Galada](https://fonts.google.com/specimen/Galada) (Pablo Impallari, Jeremie Hornus, Yoann Minet, Juan Bruce), [Langar](https://fonts.google.com/specimen/Langar) (Alessia Mazzarella), [Akaya Kanadaka](https://fonts.google.com/specimen/Akaya+Kanadaka) (Vaishnavi Murthy Yerkadithaya, Juan Luis Blanco Aristondo), [Ravi Prakash](https://fonts.google.com/specimen/Ravi+Prakash) (Appaji Ambarisha Darbha), [Dhurjati](https://fonts.google.com/specimen/Dhurjati) (Purushoth Kumar Guthula), [Kavivanar](https://fonts.google.com/specimen/Kavivanar) (Tharique Azeez) |
| Gujarati | [Farsan](https://fonts.google.com/specimen/Farsan) (Pooja Saxena), [Shrikhand](https://fonts.google.com/specimen/Shrikhand) (Jonny Pinhorn), [Kumar One Outline](https://fonts.google.com/specimen/Kumar+One+Outline) (Parimal Parmar) |
| Malayalam, Sinhala, Odia | [Chilanka](https://fonts.google.com/specimen/Chilanka) (Santhosh Thottingal), [Abhaya Libre](https://fonts.google.com/specimen/Abhaya+Libre) (Pushpananda Ekanayake, Sol Matas, Pathum Egodawatta), [Stick No Bills](https://fonts.google.com/specimen/Stick+No+Bills) (Kosala Senevirathne, Siva Puranthara, Lasantha Premarathna, Tharique Azeez), [Noto Serif Oriya](https://fonts.google.com/specimen/Noto+Serif+Oriya) (David Williams) |
| Newa | [Nithya Ranjana](https://github.com/EkType/Nithya-Ranjana) (Tathagata Biswas, Noopur Datye, Ananda Maharjan) |
| Thai, Lao, Lanna, Tai Viet, Burmese | [Srisakdi](https://fonts.google.com/specimen/Srisakdi) and [Charm](https://fonts.google.com/specimen/Charm) (Cadson Demak), [Charmonman](https://fonts.google.com/specimen/Charmonman) (Ekaluck Peanpanawate), [Noto Serif Lao](https://fonts.google.com/specimen/Noto+Serif+Lao) (Monotype), [Payap Lanna](https://github.com/silnrsi/font-payap-lanna) (Becca Hirsbrunner Spalinger, SIL), [Tai Heritage Pro](https://fonts.google.com/specimen/Tai+Heritage+Pro) (Faah Baccam, Walt Agee, Victor Gaultney, Annie Olsen), [Noto Serif Myanmar](https://fonts.google.com/specimen/Noto+Serif+Myanmar) (Ben Mitchell, Monotype) |
| Tibetan, Phags-pa | [Jomolhari](https://fonts.google.com/specimen/Jomolhari) (Christopher J. Fynn), [DDC Joyig](https://github.com/WeBuddhist/tibetan-fonts) (Christopher J. Fynn, from the handwriting of Zunglop Wangdi Gyeltshen), [KhaWa Betsugs Sans](https://github.com/Keedizhang/UmeSansBeta) (Kedi Zhang), [BabelStone Phags-pa](https://www.babelstone.co.uk/Fonts/Phags-pa.html) (Andrew West) |
| Chinese, Nushu | [Ma Shan Zheng](https://fonts.google.com/specimen/Ma+Shan+Zheng) and [Zhi Mang Xing](https://fonts.google.com/specimen/Zhi+Mang+Xing) (ZhongQi), [Liu Jian Mao Cao](https://fonts.google.com/specimen/Liu+Jian+Mao+Cao) (Liu Zhengjiang, Kimberly Geswein, ZhongQi), [Sealie](https://github.com/iebb/sealie), [Noto Traditional Nushu](https://fonts.google.com/specimen/Noto+Traditional+Nushu) (Liu Zhao) |
| Japanese, Korean | [Yuji Boku](https://fonts.google.com/specimen/Yuji+Boku) and [Yuji Hentaigana Akari](https://fonts.google.com/specimen/Yuji+Hentaigana+Akari) (Kataoka Yuji), [Nanum Brush Script](https://fonts.google.com/specimen/Nanum+Brush+Script) (NHN), [Song Myung](https://fonts.google.com/specimen/Song+Myung) (JIKJI) |
| Latin | [UnifrakturMaguntia](https://fonts.google.com/specimen/UnifrakturMaguntia) (j. 'mach' wust, Peter Wiegel), [Uncial Antiqua](https://fonts.google.com/specimen/Uncial+Antiqua) and [Fondamento](https://fonts.google.com/specimen/Fondamento) (Brian J. Bonislawsky), [Cinzel Decorative](https://fonts.google.com/specimen/Cinzel+Decorative) (Natanael Gama), [Ballet](https://fonts.google.com/specimen/Ballet) (Maximiliano R. Sproviero), [Jacquard 24](https://fonts.google.com/specimen/Jacquard+24) (Sarah Cadigan-Fried) |
| Greek, Cyrillic, Glagolitic | [GFS Didot](https://fonts.google.com/specimen/GFS+Didot) (Takis Katsoulidis, George D. Matthiopoulos), [Ruslan Display](https://fonts.google.com/specimen/Ruslan+Display) (Oleg Snarsky, Denis Masharov, Vladimir Rabdu), [Ponomar](https://fonts.google.com/specimen/Ponomar) and [Shafarik](https://fonts.google.com/specimen/Shafarik) (their project authors), [Marck Script](https://fonts.google.com/specimen/Marck+Script) (Denis Masharov, Marck Fogel) |
| Armenian, Georgian | [Noto Serif Armenian](https://fonts.google.com/specimen/Noto+Serif+Armenian) (Monotype), [Noto Serif Georgian](https://fonts.google.com/specimen/Noto+Serif+Georgian) (Monotype, Akaki Razmadze) |
| Ethiopic, Adlam | [Abyssinica SIL](https://fonts.google.com/specimen/Abyssinica+SIL) (Victor Gaultney, Lorna Evans), [ADLaM Display](https://fonts.google.com/specimen/ADLaM+Display) (Mark Jamra, Neil Patel, Andrew Footit) |

The font's [license file](fonts/LICENSE.txt) has their full copyright notices.

## License

Free to use, change and share. The font is under the [Open Font License](fonts/LICENSE.txt), so please don't sell it on its own. A few sets inside it have [their own terms](docs/symbology.md#license-and-credits). The code is under an [MIT](LICENSE).
