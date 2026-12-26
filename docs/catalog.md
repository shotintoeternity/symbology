# What could still go in

This is our running list of human signs that Unicode doesn't have, and what we know about each. It's a first pass. Add to it,
and correct it if you know better.

"Open source" means we found drawings we may reuse. Everything else has to be drawn, from sources we write down.

## Languages

We tested the font against two open databases of the letters each language uses:
[Google Fonts' language data](https://github.com/googlefonts/lang) (1,083 entries with letter lists) and
[Hyperglot](https://github.com/rosettatype/hyperglot) (768 entries). The two overlap. No letters are missing, and stacked accents
no longer collide. Languages that neither database lists haven't been checked.

## Writing systems not in Unicode yet

The Script Encoding Initiative at Berkeley [lists 192](https://sei.berkeley.edu/scripts-to-encode/) and rates how ready each one is.
These are the 36 it rates "high":

Afáka, Bima, Blissymbols, Book Pahlavi, Box-Headed, Chisoi, Initial Teaching Alphabet, Jurchen, Karani, Kerinci, Khamti, Khotanese,
Kore Sebeli, Kulitan, Lampung, Leke, Linear Elamite, Lisu Monosyllabic, Masaba, Maya hieroglyphs (codical), Mayan hieroglyphs
(classic), Minim Dag Noore, Mwangwego, N'ti, Naxi Dongba, Odùduwà, Persian Siyaq numbers, Proto-Elamite, Ranjana, Shaaldaa,
Sirmauri, Surat Ulu, Tocharian, Vatteluttu, Wei Rma, Zou.

Further off, but on the list: Aztec, Mixtec, Zapotec, Rongorongo, Nsibidi, Adinkra, Indus Valley, Demotic Egyptian, Naxi Geba,
Micmac hieroglyphs, and shorthand systems such as Pitman and Gregg.

Ranjana is in the font as a style of Newa, which it shares its letters with. For the Mayan glyphs we found no font with a license we can
use. Berkeley's project is [designing one](https://sei.berkeley.edu/2025/12/30/from-stone-to-screen/), so that is who to ask.

Book Pahlavi is in the Symbols set: 41 letters and signs, a number and 4 punctuation marks, drawn after the chart in the
[2024 proposal](https://www.unicode.org/L2/L2024/24040r-book-pahlavi.pdf). Left out are its marks and four ligatures. The letters don't join, since that needs codes of
their own. We drew them because the one font that calls itself open copies its shapes from a font whose license is disputed.

We looked for open fonts of the others in December 2026:

| Script | What we found |
|---|---|
| Linear Elamite | One font, under AGPL, which clashes with ours. It comes with a preprint that hasn't been reviewed |
| Proto-Elamite | Sign lists and [open data](https://github.com/cdli-gh/proto-elamite_data), no font |
| Indus | A font without a license |
| Demotic | A [project](https://github.com/christiancasey/Demotic-Font) in progress, no font yet |
| Rongorongo, Tocharian | No font with a license we can use |

Unicode has [accepted more for version 19](https://www.unicode.org/alloc/Pipeline.html), among them 1,392 Proto-Cuneiform signs,
Sirmauri, Chisoi, and Leibniz's mathematical signs. Those will get official codes, so we should follow them.

## Sciences, arts and crafts

| Field | What there is | Status |
|---|---|---|
| Sign languages | SignWriting (672 characters, in Unicode) and HamNoSys (201) | Both in the font |
| Weather | World Meteorological Organization symbols (539) | In the font |
| Music | Beyond Unicode: SMuFL (3,435) | In the font |
| Knitting | [LaTeX knitting font](https://ctan.org/tex-archive/fonts/knitting) | Open source. License to be checked against ours |
| Dance | Labanotation's 27 directions (33 signs with their mirrored forms) | In the font. Its body, turn and hold signs, and all of Benesh, are to draw |
| Theater lighting | [USITT symbols](https://www.stagelightingprimer.com/USITT_Lighting_Design_Graphics.pdf) | Published, no open license found |
| Ice Age caves | [32 recurring signs](https://www.npr.org/2022/10/28/1134027564/why-did-ancient-humans-paint-the-same-32-symbols-in-caves-all-over-europe) | 28 in the font, the types in her [survey of France](https://www.bradshawfoundation.com/geometric_signs/index.php). The other 4 are to look up |
| Heraldry | Colors, furs and the main shapes (24) | In the font. Lions, eagles and other charges are to draw |
| Crochet | The basic stitches (7) | In the font |
| Maps | Park signs (293) | In the font |
| Public signs | Airport and station signs by AIGA and the US Department of Transportation (49) | In the font. The first aid cross is left out because the Red Cross objected to it, and plain arrows because Unicode has them |
| Hobo signs | 11, and 17 of French beggars | In the font. More are in the 1911 book below |
| Picture letters | The eight characters of Korean munjado screens | In the font. Regional kinds, such as those of Jeju, are to draw |
| Book ornament | Woven headpieces from Ethiopia (3) | In the font. Many more to draw, from every manuscript tradition |
| Geology, LaTeX symbols, rare Chinese | See the [Symbology](symbology.md#add-more-symbols) | Not started |

Not looked into yet: weaving, kinship charts, film and storyboards, cattle brands, masons' marks, juggling, sports plays,
stage blocking, braille music, electrical and plumbing plans.

About the hobo signs: people who studied hobos, and some hobos too, [doubted that the signs were really used](https://en.wikipedia.org/wiki/Hobo#Hobo_signs_and_graffiti). Newspapers and
books have printed them for over a century, and they became symbols that way. A fuller list is in A-No. 1's *Hobo-Camp-Fire-Tales* (1911), which is in the
public domain, but the library scan wasn't open to our tools.

Styles we looked for and didn't find with a usable license:

- Chinese clerical script. The one open font we found is made by a program from regular script and has about 1,000 characters
- Mongolian calligraphy. One archive calls its fonts open, but some of them are Menksoft's and don't allow it
- Umê written with a brush. The Ume style in the font is a modern, even-lined design

## Cultural and religious symbols

[Symbology Wiki](https://symbology.wiki/) explains the meaning of well-known symbols. We went through the 76 it lists and looked for each
in Unicode. We use it as a checklist only, not for its texts or pictures. (It isn't connected to this font, despite the name.)

Most are there, such as the ankh, chi-rho, hamsa, nazar, fleur-de-lis and torii. We drew 26 that had no character of their own, and they
are in the font as the Symbols set:

- Knots and geometry: Borromean rings, triquetra, triskelion, valknut, unicursal hexagram, triple moon (triple goddess)
- Christian: shield of the Trinity (without its words), crown of thorns, three nails, INRI, keys of heaven, rose cross
- Esoteric: all-seeing eye, John Dee's monad, ouroboros, ouija board
- Folk and other: horseshoe, jumis, paisley, Phrygian cap, olive branch, tuning fork, Banner of Peace, Gungnir, Horned God, Mjölnir

Mithras, Mephistopheles and Typhon are left out. They are figures, and we know of no settled sign for them.

We compared names only, so a few of the matches in Unicode may be loose. Some of these symbols, the valknut and Mjölnir among them, have
also been taken up by hate groups. The name we give a symbol says what it is and where it comes from.

## Ask first

Some signs belong to living communities, and being able to copy a drawing doesn't settle whether we should. Adinkra, for example, is
[protected by copyright in Ghana](https://journals.ku.edu/jcel/article/download/21007/20748). For Adinkra, Nsibidi, Dongba, Micmac
hieroglyphs and others like them, we talk to people from the community before adding anything.
