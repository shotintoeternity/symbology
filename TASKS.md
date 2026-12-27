# Tasks: symbols that aren't in yet

This is the work list for every symbol we've found and haven't put in the font. Nothing here is rejected. If a symbol gets set aside for any
reason, it goes on this list with what it needs. When it's in the font, take it off.

[What we still need to include](docs/still-to-include.md) covers whole fields that nobody has searched yet. This page is for symbols we've already found.

Started December 27, 2026, during work on 0.5.

## 1. Found and queued: Wikimedia Commons

[commons-queue.tsv](symbology/commons-queue.tsv) lists 52,774 drawings by name, with the artist, license and page of each. All of their licenses fit.

- [x] Machines, astronomy, signs of many kinds, and the files our first rules passed over. They're in 0.5
- [ ] Road signs: download them with `python symbology/fetch_commons.py`, which can stop and start again. See below
- [ ] Give proper names to the signs in the Commons sets that are still called after their file

## 2. Found, and needs work by hand

- [ ] **Photos and scans on Commons (3,209).** They can't be traced by a program without someone choosing the sign and cropping it. The largest groups:
  Christian crosses 276, Biohazard symbols 239, Kosovorotka 182, Taijitu 164, Trail blazes 102, Kaō 100, Dhvaja 91, Labanotation 84, Flag semaphore 78, Peace symbols 65, Peace sign (☮) 63, Hallmarks 54, Grammar (Blissymbols) 45, Aztec glyphs for places 45, Hex signs 41, Tryzub 41, Faravahar 41, Runic calendars 39, Indus script 36, Peaches of Immortality 36, Indus civilization seals 35, Aztec glyphs 35, State (Blissymbols) 34, Slavic heraldry 33
- [ ] **28 Dongba signs from Japan's TRON codes.** They're in, but drawn from pictures 16 dots wide. Redraw them from a better source
- [ ] **Cattle brands.** Hugh E. Campbell's is an advertisement where the brand itself can't be seen, and Rancho La Tajauta's is a photo of the iron. Draw both by hand
- [ ] **Proto-Elamite M351.** Its file at CDLI is empty. Draw it from a photograph of a tablet
- [ ] **Charts that show many signs in one picture.** 381 signs from 11 of them are cut and named. Left to cut:
  relays with two poles, telephone jacks and the Czech circuit charts (most repeat signs we have), the rest of the "Electrical symbols library" (meters, connectors, wires, resistors with
  sliders), the small "Concepts" signs of the IEC chart, stonecutters' marks with numbered parts, the resin code chart, and the drawings of welded joints
- [ ] **Circuit signs with a number for a name.** Some diodes, filters, MOSFETs, transformers and switches are called "form 2" and so on. Check them against IEC 60617 and name them
- [ ] **Déjernon's nyctograph.** The only picture is a page of a French bulletin. Read it, and draw its letters
- [ ] **Hungarian trail signs.** We named them by what they show. Find the official names
- [ ] **Afaka, better drawings.** All 56 syllables are in, cut from a small chart. "Fe" and "be" are blotted. The charts of 1920 and of the Patili Molosi Buku have other forms to add
- [ ] **House marks and family marks (44)**, among them the marks of Rensselaerswyck. Most are drawn inside a coat of arms, so take the mark out of the shield
- [ ] **Arms of Aztec towns (20).** Each holds an old place glyph inside a modern shield
- [ ] **Woleai and Kpelle.** Only one drawn syllable of each on Commons. Find full charts
- [ ] **Road signs of every country, for 0.6.** 39,267 are queued from Wikimedia Commons in [commons-queue.tsv](symbology/commons-queue.tsv), marked `road` and `road-shared`. `hatch.py`
  turns their colors into lines. There are too many for the free codes, so they won't have any: you type a country code and the name of the sign, and the font puts the sign there. Give every
  sign a short, clear name first
- [ ] **446 road signs of New Zealand,** under the terms of its transport agency (NZTA). Read the terms, and ask if they don't allow it
- [ ] **20 more signs for geological maps.** 84 lines and points of the FGDC standard are in, from [gsymblib](https://github.com/afrigeri/geologic-symbols-qgis). Left are 19 area patterns and
  "inclined bedding", which needs a number next to it. That library covers mostly maps of other planets, so the faults and folds of ordinary maps still have to be found. Its license notes disagree
  (CC0 and CC BY-SA), so we follow the stricter one
- [ ] **123 military drawings** that the official lists don't name. Find out what they are
- [ ] **Seven Icelandic staves, four Pahlavi ligatures and other redrawing jobs** are in [what we still need](docs/still-to-include.md)

## 3. Found, with a license that doesn't fit. Redraw or ask

- [ ] **236 files on Commons** under GPL, LGPL, Apache, BSD or "attribution" terms. The largest group is 83 gender-neutral icons under GPLv3. Apache and BSD ones can go in the Icons font. For the rest, ask the artist or draw our own
- [ ] **Stencils in diagrams.net** (thousands, for networks, chemistry, plumbing, floor plans and more). The license forbids some uses. Draw our own from the standards behind them, or ask
- [ ] **Byblos and Cretan sign collections by hawkinsnick** on GitHub. Not for commercial use. Ask, or draw from Dunand and from Evans, whose books are old
- [ ] **Linear Elamite.** The one font is under AGPL. It could go in as a font of its own, the way Amiri 2 did. Find it again, and check its signs, since the preprint with it hasn't been reviewed
- [ ] **Theater lighting signs.** No open license. Ask USITT, or draw from its description
- [ ] **Company logos** (53 in OpenMoji, more in the icon sets). The drawings are open, but each logo is its owner's trademark. Decide whether they belong, and how to label them

## 4. Not sure yet

- [ ] **Signs that look the same as one we have.** [already-in.tsv](symbology/already-in.tsv) lists each with its twin and how alike they are. A program matched them. Look
  through the ones below 0.99, since some may be signs of their own
- [ ] **1,914 Taiwan characters close to one in Unicode.** They're in, and marked "close to". Someone who reads them should say which are the same character
- [ ] **Pictures in the Commons sets that aren't really signs.** Some are whole pages of writing (the Mi'kmaw pages), portraits, cartoons, or drawings too fine for a glyph. They're in for now.
  Look through them: cut the pages into single signs, redraw what's too fine, and decide about the rest
- [ ] **11 pictures that came out solid black:** five battery icons and an empty battery, two resin codes for polypropylene, a storage electrode, the sign for a man in a family chart, and the Aztec
  flower Xochitl. Draw them again from the originals
- [ ] **21 lines on geological maps that are the same plain line** under different names, such as a fold crest or a fracture. They need a label or a color to tell them apart, so we have one of them
- [ ] **14 pictures that wouldn't trace,** among them four stonecutters' grids, three Labanotation direction charts, a family chart and the cross of Saint Stephen. Draw them by hand
- [ ] **Signs a people keeps secret,** such as those of closed Nsibidi societies. We note that they exist and don't show them. This changes only if the people they belong to ask us to

## Done in 0.5, after being set aside at first

- [x] Voynich: all 88 signs, and the forms and joining parts
- [x] Indus rows: cut into 222 single signs
- [x] Melin shorthand: 59 signs cut from its charts
- [x] Banners, signal flags, ships' flags, pride flags and railway signals. Their colors are drawn as lines, the way engravers have done it since the 1600s
- [x] Military signs that are only letters, and physics signs for particles
- [x] Afaka, the script of the Ndyuka people of Suriname: 56 syllables cut from a chart
- [x] Amiri 2 by Khaled Hosny, with 108 newer Arabic letters and marks in Naskh style. It's under AGPL, so it's a font of its own, Symbology Arabic Naskh2
- [x] 84 lines and points of geological maps, drawn from their QGIS styles
- [x] Six cattle brands, eight stupas and three Aztec city glyphs that the first pass lost

