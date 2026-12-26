# Symbology

**One font for every sign humans have used to communicate.**

![Sixty glyphs from Symbology: among them a cave hand, a scarab, a bear, an Armenian letter made of birds, a Korean picture letter, an ouroboros, a treble clef, a mahjong tile and a hobo sign for a kind lady](docs/images/symbology-hero.png)

Someone blew paint around their hand on a cave wall. Someone pressed a reed into clay, carved an owl to stand for the sound *m*, and
wrote down how a hand moves in sign language. Hobos in the Great Depression chalked a cat on the fence of a kind woman.

Most fonts show a lot of these characters as an empty box, or "tofu" as font enthusiasts call it. Instead of doing that, Symbology draws all 172,808 characters in Unicode 18, then keeps going, with 24,130 symbols that Unicode doesn't have.

**[See every glyph](fonts/symbology-every-glyph.html)** (110 MB, nothing to install) · **[Download the font](fonts/Symbology.ttc)**

## What's in it

**Every character in Unicode.** That covers 175 scripts, living and ancient: Khmer, Arabic, Cherokee, cuneiform, 5,105 Egyptian hieroglyphs,
and more than 100,000 Chinese characters. It also has braille, chess, alchemy and emoji. We drew 135 characters ourselves, because
no open font had them.

**Signs from outside Unicode.** They include Ice Age cave signs, music notation, medieval letters, Tolkien's Tengwar, Klingon, sign language
notation, weather maps, dance steps, heraldry, knitting charts, park signs, hobo signs, Icelandic magical staves,
Adinkra stamps from Ghana, and 1,482 Japanese family crests.

![Thirty Japanese family crests, eighteen Icelandic staves, and knitting chart signs](docs/images/symbology-crests.png)

![Eight Korean picture letters, hobo signs, transport signs, and the letters of Book Pahlavi](docs/images/symbology-signs-3.png)

**Styles from each script's own tradition.** There are 88 so far, in 34 scripts and languages: Khmer letters cut with flames, Armenian capitals made of
birds and fish, Chinese seal script with birds on its strokes, crowned Hebrew, and Arabic for writing boards in northern Nigeria.

![Ornamental styles: Armenian birds, Georgian vines, Khmer flames, Slavic beasts, Latin gospel letters, floriated Kufic, crowned Hebrew, Chinese bird and seal script, and Ranjana](docs/images/symbology-ornaments.png)

[See the full list](docs/symbology.md#what-is-in-it), with sources and more pictures.

## Get it

1. Open [fonts/Symbology.ttc](fonts/Symbology.ttc) and press the download button. The file is 194 MB.
2. Open the file to install the font.

Just want to look? Download [the page of every glyph](fonts/symbology-every-glyph.html) with the download button there, and open it in your browser. The font is inside it, so there's nothing to
install, and it works offline. You can search by name, code or character.

To use a style, pick it by name in your font menu, such as "Symbology Khmer Flame" or "Symbology Arabic Nastaliq".

This is an early prototype. People who read these scripts haven't checked the letters yet, and the 135 we drew are first drafts. The
[known limits](docs/symbology.md#known-limits) say what else to expect.

Letters that look alike in real life look alike here too, so don't use Symbology to check whether a link or a sender is genuine.

**Related project:** [Lookalike](https://github.com/shotintoeternity/lookalike), [@jvanschaack]'s font for spotting fake letters and hidden characters.

## Help us fill it in

- **Do you read one of these scripts?** Tell us which letters look wrong. We'll credit you.
- **Do you know a sign we're missing?** Check [what we still need](docs/still-to-include.md), then [open an issue](../../issues). A source helps, such as a book,
  a photograph or a manuscript.
- **Do you draw?** [Draw a glyph](docs/symbology.md#draw-a-glyph) as an SVG and send it in.

[The way forward](docs/symbology.md#the-way-forward) covers what we plan to add next.

## Build it

You need Python 3.13 and about 1 GB of disk space. [Build Symbology](docs/symbology.md#build-it) has the steps.

## Credits

- [@shotintoeternity](https://github.com/shotintoeternity) had the idea for Symbology, and designed and built it.
- [@jvanschaack](https://github.com/jvanschaack) wrote the shared build that Symbology grew from, which picks and merges the open fonts. He also
  brought Symbology into this repository and published its releases.
- Most of the glyphs were drawn by other people, over decades, and shared in open fonts. [They're all listed here](docs/symbology.md#license-and-credits).
  They did not make or endorse Symbology.

## License

Free to use, change and share. The font is under the [Open Font License](fonts/LICENSE.txt), so don't sell it on its own. The sign language and
weather symbols also ask for credit to their makers, and that file names them. The code is [MIT](LICENSE).
