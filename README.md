# Symbology

**One project, two fonts, made from the same open sources.**

Symbology draws every character there is. Lookalike marks fake letters and hidden characters. The project began as Lookalike alone and
took its new name when Symbology joined it. [@shotintoeternity](https://github.com/shotintoeternity) had the idea for the project
and made Symbology.

![Samples of many writing systems and symbols, all drawn by the Symbology font](docs/images/symbology-preview.png)

| | Symbology | Lookalike |
|---|---|---|
| What it is for | Showing every character there is | Spotting fake letters and hidden characters |
| A Russian "а" that passes for an English "a" | Looks like any other "a" | Stands out as a solid block |
| A character you cannot see | Stays invisible, as it should | Shows as a small box with its name in it |
| Unicode 18 characters | 172,808, which is all of them | 170,067 of the 172,377 with a visible shape |
| Beyond Unicode | 22,028 symbols, such as music, sign language, weather and hobo signs | None |
| Looks | Like Arial, plus 85 traditional styles | Like Arial or Times New Roman, regular and bold |
| Version | 0.2 | 0.7 |
| Read more | [docs/symbology.md](docs/symbology.md) | [docs/lookalike.md](docs/lookalike.md) |

> **Only Lookalike protects you.** Symbology draws a fake letter exactly like the real one. Don't use it to check a link, a sender or code.
> Lookalike doesn't catch everything either. No mark does not mean safe.

## Which one do I want?

- **You read email, links or code and worry about tricks:** Lookalike. It also has a [paste checker](docs/lookalike.md#paste-checker), a
  [browser extension](docs/lookalike.md#browser-extension), an [Android app](docs/lookalike.md#android-app) and a
  [command line tool](docs/lookalike.md#command-line).
- **You need a rare script, an old symbol or a sign that shows up as an empty box:** Symbology.
- **You want both:** install both. They have different names, so they don't get in each other's way.

![An email in which five fake letters stand out as red blocks and a hidden message is written out](docs/images/lookalike-share-card.png)

## Get them

Both are on the [Releases](../../releases) page.

| Font | File | Then |
|---|---|---|
| Symbology | `Symbology-0.1.zip` | Unpack it and open `Symbology.ttc`. `browse.html` in the same zip shows every glyph |
| Lookalike | `Lookalike-0.7.zip` | Unpack it and install the four `.ttf` files. [More languages](docs/lookalike.md#fonts) are in other zips |

Symbology 0.2, with 14 more styles and 519 more symbols, is built but not uploaded yet.

Both are prototypes. People who read these scripts have not reviewed the letters yet.

## How they fit together

`scripts/` picks the best open drawing of each character and merges them, with the rules that join Arabic letters and stack Khmer ones.
Lookalike then adds its marks. Symbology leaves the marks out, and adds characters we drew, sets of symbols from outside Unicode, and styles.

A fix to the shared part helps both.

```
scripts/     the shared build, and Lookalike's marks and checks
symbology/   Symbology's build, drawn glyphs, list of extra sources and coverage report
fonts/       Symbology's license, table of codes and page of every glyph
sources/     list of source fonts and their licenses. The fonts are downloaded
extension/ cli/ android/   Lookalike's tools
tests/       tests for both
docs/        a page for each font, notes and pictures
dist/        Lookalike's coverage reports and licenses
```

The finished fonts are too large for the repository, so they are only on the Releases page.

- [Build Symbology](docs/symbology.md#build-it) and [draw a glyph for it](docs/symbology.md#draw-a-glyph)
- [Build Lookalike](docs/lookalike.md#build-it-yourself) and [change it](docs/lookalike.md#change-it)

## Where it is going

**Next**

- **More for Symbology:** up to 21,517 rare Chinese characters from [Taiwan's open list](https://data.gov.tw/dataset/5961), once we have
  checked them for duplicates.
- **More for Lookalike:** the roughly 2,370 characters that only Symbology has, and Symbology's better placing of stacked accents.

**After that**

- Have people who read each script check the letters, starting with the 135 characters we drew ourselves.
- Add more symbols from outside Unicode. The [catalog](docs/catalog.md) lists what is missing.
- Give Symbology its own look. Its Latin letters imitate Arial for now.
- Make Symbology a true single font, once programs can open one that large. Today it is a collection of fonts in one file.

[The way forward](docs/symbology.md#the-way-forward) has the details for Symbology.

## Credits

- [@shotintoeternity](https://github.com/shotintoeternity) had the idea of one font for all of Unicode that shows fakes, and designed and
  built Symbology: its build, drawn characters, symbol sets and styles.
- The fonts are made from the work of many other people, listed for [Symbology](docs/symbology.md#license-and-credits) and
  [Lookalike](docs/lookalike.md#license-and-credits). They did not make or endorse either one.

## License

- **Fonts:** [SIL Open Font License 1.1](https://openfontlicense.org). Use, change and share them, but do not sell them on their own. Two
  of the fonts inside Symbology, sign language and weather, are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): credit their makers.
- **Code:** [MIT](LICENSE-MIT) or [Apache 2.0](LICENSE-APACHE), whichever you prefer.
- **Unicode data:** [Unicode License v3](LICENSE-UNICODE).
