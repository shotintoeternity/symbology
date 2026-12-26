# Lookalike

One of the two fonts in this repository. The other, [Symbology](symbology.md), shows more characters and marks nothing.

**Fonts and tools that show fake letters and hidden characters.**

![An email in which five fake letters stand out as red blocks and a hidden message is written out](images/lookalike-share-card.png)

`paypal.com` and `pаypal.com` look the same. In the second one, the first "a" is a Russian letter, so it is a different address.
Unicode has thousands of characters that pass for another one, and hundreds that cannot be seen at all.
Scam emails, copycat sites, tampered code and hidden orders to AI assistants all use them.

Lookalike makes them visible:

- **A letter that passes for another** is cut out of a solid block.
- **A hidden character** shows as a small box with its name in it.
- **Real Russian, Greek, Vietnamese and other text stays clean**, apart from the known mistakes listed below.

> No mark does not mean safe. A fake address can be made of plain English letters, such as `paypa1.com`, and some fakes are missed.

**Status:** prototype. Fonts 0.7, tools 0.1.4. "Lookalike" is a working name and may change.

## Contents

- [What is in it](#what-is-in-it)
- [Get started](#get-started)
- [How well it works](#how-well-it-works)
- [Where the fonts work](#where-the-fonts-work)
- [Known limits](#known-limits)
- [How it works](#how-it-works)
- [Build it yourself](#build-it-yourself)
- [Run the checks](#run-the-checks)
- [Change it](#change-it)
- [Repository layout](#repository-layout)
- [License and credits](#license-and-credits)

## What is in it

| Tool | What it does | Good for |
|---|---|---|
| **Fonts** | Lookalike Sans and Lookalike Serif, laid out like Arial and Times New Roman | Reading in Word, a browser or your own website |
| **Paste checker** (`check.html`) | Names every odd character in the text you paste. Works offline and sends nothing | Checking one suspicious message, or text before it goes to an AI |
| **Browser extension** | Marks the same things on web pages and in webmail, and checks where links lead | Everyday browsing in Chrome, Edge and Firefox |
| **Android app** | The paste checker, for text you share or select in any app | Messages and mail on a phone |
| **Command line** (`lookalike.js`) | Checks files, git changes and lists of domains or user names | Code review, commit checks, watching for copycat domains |

The paste checker, extension, Android app and command line share one set of rules. The fonts have their own rules, because a font sees only
the letters next to each other and not the whole sentence.

### Coverage

The goal is every character in Unicode. Both families draw **170,067 of the 172,377** Unicode 18 characters that have a visible
shape (98.7%), including every Chinese character, the ancient Seal script and all Egyptian hieroglyphs.

| Not drawn | Characters |
|---|---|
| Emoji, left to your device | 1,215 |
| Jurchen and its radicals, an old script of northern China. No complete open font was found | 965 |
| Garay, a script for Wolof. No complete open font was found | 69 |
| Others, in small numbers | 61 |

Full lists: [dist/coverage.md](../dist/coverage.md) and [dist/missing.txt](../dist/missing.txt).

## Get started

Ready-made files are on the [Releases](../../../releases) page.

### Fonts

| Download | Contents | Size |
|---|---|---|
| `Lookalike-0.7.zip` | Everyday writing systems, regular and bold. Also web fonts, `check.html` and `languages.html` | 15 MB |
| `Lookalike-0.7-CJK.zip` | Chinese, Japanese and Korean, regular and bold | 69 MB |
| `Lookalike-0.7-CJK-rare.zip` | Rare Chinese characters, signs that copy common ones, and Seal script | 61 MB |
| `Lookalike-0.7-Plus.zip` | Other and historical scripts, and hieroglyphs | 20 MB |

1. Start with `Lookalike-0.7.zip`. Unpack it and install the four `.ttf` files.
2. Choose **Lookalike Sans** or **Lookalike Serif** in your app.
3. Install the other sets only if you read those scripts.

Each family is split into several files because one font file can hold at most 65,535 shapes. A browser can use them together if
you list them in order:

```css
font-family: "Lookalike Sans", "Lookalike Sans CJK", "Lookalike Sans CJK 2", "Lookalike Sans Plus", sans-serif;
```

### On your website

Copy the `web/` folder from the first zip, keep `LICENSE.txt` in it, and add:

```html
<link rel="stylesheet" href="web/lookalike.css">
<style>body { font-family: "Lookalike Sans", sans-serif; }</style>
```

Each file is about 200 KB. They mark Latin, Greek, Cyrillic, Armenian and Cherokee letters. A copy from another script comes from
the reader's own fonts and shows no block.

### Paste checker

Open `check.html` from the first zip in any current browser and paste some text.

### Browser extension

Chrome or Edge 119 or newer:

1. Unpack `lookalike-extension-chrome-0.1.4.zip` into a folder you will keep.
2. Open `chrome://extensions` or `edge://extensions` and turn on Developer mode.
3. Choose **Load unpacked** and pick the folder.

Firefox 140 or newer: open `about:debugging#/runtime/this-firefox`, choose **Load Temporary Add-on** and pick
`lookalike-extension-firefox-0.1.4.zip`. Firefox removes it when it closes, because Mozilla has not signed it.

The extension is not in any store yet. It reads the text of every page to check it, makes no network requests and keeps nothing
about the pages. [More about the extension](../extension/README.md).

### Android app

For text in any app on Android 10 or newer: select it and choose **Check for fakes**, or share it to **Lookalike check**. The app is the
paste checker, so it names what that finds, and misses what that misses. It asks for no permissions, cannot use the network and keeps nothing.

1. Open `lookalike-android-0.1.4.apk` on the phone. Android asks whether to allow installing from that app.
2. To update it, remove the old version first. Each build is signed with a new key.

It is not in any store yet.

### Command line

It is one file and needs only Node 18 or newer. It never uses the network.

```sh
node lookalike.js src docs                                # files and folders
node lookalike.js --staged                                # only lines added in the next commit
node lookalike.js --diff origin/main...HEAD               # only lines added on this branch
node lookalike.js --names --protect ours.txt new.txt      # domains or names that pass for yours
```

The exit code is 0 when nothing is found, 1 when something is found, and 2 when something could not be checked. It can also write
JSON and SARIF. [Commit hook, GitHub Actions and accepted words](../cli/README.md).

## How well it works

| Test | Fonts | Paste checker |
|---|---|---|
| Fakes caught, out of 194 | 154 marked | 188 reported, 18 of them only as a milder note |
| False alarms in ordinary text | 0.56% of words | 2.3% of paragraphs |

The font figures are for the main files. False alarms were measured on Wikipedia text and hand-written samples in many languages:

| Language | Words marked by mistake |
|---|---|
| Vietnamese, French, Yoruba | None |
| Russian | 0.17% |
| Greek | 0.25% |
| Turkish | 7.75%, or none when the app says the text is Turkish |

The same samples were used to tune the rules, so new text is a fairer test. AI writers who had not seen the rules wrote 210 more
fakes and 119 honest but tricky texts. These numbers are from before any change was made because of them:

| | Fonts | Paste checker |
|---|---|---|
| New fakes caught | 152 of 210 | 196 of 210, 19 of them only as a note |
| Tricky real texts marked by mistake | 11 of 119 | 2 of 119 |

The fonts miss more because they cannot see a Latin letter inside a Russian word, or an accent added to a brand name.

## Where the fonts work

| App | Lookalike letters | Hidden characters |
|---|---|---|
| Chrome, Edge | Marked | Shown, except the right-to-left mark |
| Firefox | Marked | Zero-width space, word joiner, byte order mark and direction controls stay hidden |
| Safari on Mac and iPhone | Marked | Joiners, variation selectors and tag letters show. Zero-width space, direction controls and most others stay hidden |
| Mac and iPhone apps (Core Text) | Marked | The same as Safari, and blank Korean letters |
| Chrome on Android | Marked | The same as Chrome on a computer |
| Other Android apps | Marked, but short real words in Russian, Greek and similar are marked too | Shown, except the left-to-right mark |
| LibreOffice 24.2 on Linux | Marked, except fullwidth letters. Commas in Thai or Kannada numbers are marked too | Zero-width space, left-to-right mark and direction controls stay hidden |
| Word on Windows | Marked, except fullwidth letters | Most stay hidden |
| Other Windows apps (DirectWrite) | Marked | Only joiners, blank Korean letters and, after a letter, the grapheme joiner show |
| Older Windows apps (GDI) | Real Russian, Greek and Turkish are marked too | Not checked |

Many programs remove some hidden characters before a font sees them, so no font can show them there. The paste checker and
the command line still find them. Chrome, Edge and Firefox draw the same on Windows, Mac and Linux.

Apple's text engine deletes the zero-width space, word joiner, byte order mark, direction controls and nearly every other control and
format character except the two joiners and the tag letters. It does so before it reads the font's rules, and leaves
nothing that a rule can see. This was tested on a Mac with 23 small fonts that tried different ways around it.

Android apps hand the font one word at a time. A real one-letter word such as Russian "а" then looks the same as a fake letter,
and about 4% of the words in ordinary text get a block: 3% in Russian, 8% in Bulgarian, 10% in Greek. In a browser it is 0.56%.
No font can avoid that. The [Android app](#android-app) can, because it checks whole lines.

The iPhones were simulators, from iOS 17.5 up, and the Android phone an emulator. Word for Mac was not tested. `tests/device/make.py` builds a
page that tests the real device it is opened on.

## Known limits

These matter most. The full list is in [docs/fonts.md](fonts.md#known-gaps).

**Missed**

- A whole fake word inside a sentence of its own script, when it could be a real word there.
- Plain tricks: `rn` for `m`, `1` for `l`. The command line reports these when you give it names to protect.
- Accented copies such as ΑΜΑΖΌΝ, and small capitals such as ɢ, in the fonts.
- Letters from one everyday script that match another, such as Japanese ロ for Chinese 口.
- Look-alike letters within Arabic and Persian or within Hebrew, the hyphen U+2010 in a site name, and `。` or `·` used as a dot in one.
- Text in pictures. The extension also does not see PDF files or what you type into boxes.

**Marked by mistake**

- Single-letter Russian words next to a Latin name, as in "iPhone у Саши", and most of them in Android apps.
- Turkish and related languages, when the app does not set the language.
- Codes that mix Cyrillic letters and digits, such as А123ВС77.
- Rare Chinese characters used in some real names.

## How it works

**Drawing.** The fonts are assembled from existing open fonts. Liberation supplies Latin, Greek and Cyrillic, which is why the
widths match Arial and Times New Roman. Noto supplies most other scripts, and ten other fonts fill the gaps. For each character the
build picks one source, scales it to match and merges it with its shaping rules.

**Marking.** Pairs of lookalikes come from Unicode's own `confusables.txt`, plus lists made by comparing drawings. The mark is a
solid block and not a dot or accent, because an accent would read as a real letter in Vietnamese and other languages.

**Context.** A Cyrillic "а" is only suspicious in the wrong place. Text engines hand a font one script at a time, so in `pаypal`
the font sees that letter alone. Lookalikes therefore start out marked, and OpenType rules remove the block when enough real text of
the same script stands around them.

**Checking.** The checker sees the whole text, so it can also compare scripts within a word, decode hidden messages and follow
links. That is why it catches more than the fonts do.

## Build it yourself

You need Python 3.13 and Node 24. Those are the versions it was built with. It gives the same fonts on Windows and Linux.
The commands are for PowerShell.

```powershell
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
.venv/Scripts/python scripts/get_sources.py       # downloads about 315 MB of fonts and Unicode data, and checks each file
```

Then, in this order:

```powershell
$env:PYTHONUTF8 = 1
mkdir build
.venv/Scripts/python scripts/build_family.py      # every font file, the slowest step
.venv/Scripts/python scripts/build_web.py         # small fonts for websites
.venv/Scripts/python scripts/make_check_page.py   # check.html and the data the tools share
.venv/Scripts/python scripts/make_tools.py        # extension and command line
.venv/Scripts/python scripts/audit.py             # coverage and the missing list
.venv/Scripts/python scripts/make_world_page.py   # languages.html
.venv/Scripts/python scripts/make_zips.py         # the download zips
```

Everything lands in `dist/`. To redo only the marks after changing a rule, run `scripts/build_family.py marks everyday`.

## Run the checks

```powershell
$env:PYTHONUTF8 = 1
.venv/Scripts/python scripts/verify_text.py       # marks, labels, widths and file format
.venv/Scripts/python scripts/verify_marks.py -v   # fakes caught, and words marked by mistake
.venv/Scripts/python scripts/verify_family.py     # shaping compared with the original fonts
.venv/Scripts/python tests/outline.py             # marked Seal shapes
.venv/Scripts/python tests/samples.py             # writes the samples the next two need
node tests/check.test.js                          # the shared rules
node tests/tools.test.js                          # reports and the command line
node tests/extension.test.js chrome               # or edge, firefox
```

The extension test starts the installed browser with a throwaway profile, and answers every page from memory.

Two sets of fakes were written without knowledge of the rules. `set1` was used to improve the checker afterwards, `set2` was not:

```powershell
.venv/Scripts/python tests/fresh/score.py 2       # the fonts, then the checker on the same samples
node tests/fresh/score.js -v
```

`tests/engine/` counts the marks a browser or LibreOffice really draws and compares them with HarfBuzz. `run.js` needs
`playwright-core`, and `office.py` needs Linux. Set `BROWSER` to run the extension test with a browser in another place.

`tests/dwrite/compare.py` compares the marks with the Windows text engine. It needs `dw.exe`, which you compile from
`tests/dwrite/dw.cpp` in a Visual Studio developer prompt:

```bat
cd tests\dwrite && cl /EHsc /std:c++17 /O2 dw.cpp
```

### On GitHub's machines

The workflow in `.github/workflows/devices.yml` runs these tests on Windows, Linux, a Mac, an iPhone simulator and an Android
emulator. Start it by hand: Actions, Device tests, Run workflow. The result is a table on the page of the run.

```powershell
gh workflow run devices.yml -f only=iphone        # or all, linux, windows, mac, android. For older ones: -f ios="26.2 26.4"
```

It takes the fonts from the release named at the top of the file, and everything else from the branch. In a private repository
every minute comes out of a monthly allowance, and a Mac minute costs about ten times a Linux one.

The Android run also builds the app, tests it and keeps the `.apk` under Artifacts.

### On Bitrise

`bitrise.yml` runs the Mac and iPhone tests on [Bitrise](https://bitrise.io), where the machines also have older iPhones:

| Workflow | Tests |
|---|---|
| `iphone-old` | Safari and apps on iOS 17.5 and 18.6 |
| `iphone-new` | Safari and apps on iOS 26.5 and 27.3 |
| `mac` | Safari, Mac apps, the checker and the command line |

1. Add a project on Bitrise and connect it with their GitHub app. Choose **Only select repositories** and pick this one.
2. Open **Workflows**, then the arrow beside "Stored on Bitrise", **Change storage**, **Git repository**, and leave the location empty.
   Bitrise then reads `bitrise.yml` from `main`.
3. A new Lookalike release, with a tag that starts with `v`, starts all three, one after the other, and tests the fonts of that release. To test something else, press
   **Start build**, set the branch and pick a workflow.

Pictures of every screen are under Artifacts. The Bitrise machines have no Chrome, Edge or Firefox, so those run on GitHub only.

### On your own computer

`tests/engine/open.js` is the part that opens a browser, and it runs on your own computer too:

```powershell
.venv/Scripts/python tests/device/make.py; .venv/Scripts/python tests/engine/make.py build/engine
node tests/engine/open.js edge                    # or chrome, firefox, safari, ios, android
```

## Change it

| To do this | Edit this |
|---|---|
| Add characters | Put an openly licensed `.ttf` or `.otf` in `sources/extra/` and rebuild. It fills whatever the other fonts lack. For a permanent addition, also list it in `sources/sources.json` and keep its license in `sources/extra/licenses/` |
| Add a lookalike | `scripts/han_pairs.txt` for Chinese, `scripts/other_scripts.txt` for other scripts, or the tables at the top of `scripts/build_text.py` |
| Change when a font shows the block | `scripts/rules.py` |
| Change what the checker, extension and command line report | `scripts/check.js` |
| Add a test fake | `tests/attacks.py` |
| Add ordinary text that must stay clean | `tests/corpus.py` or `tests/text/` |

Run both `verify_marks.py` and `check.test.js` after a rule change. Catching more fakes often marks more real text too.

## Repository layout

```
scripts/     builds the fonts, pages and tools. check.js holds the shared rules
extension/   browser extension source
cli/         command-line source and the commit hook
android/     Android app source. `build.sh` needs the Android SDK, so GitHub's machines build it
tests/       fakes, ordinary text in many languages, and tests for browsers, Windows, Mac, iPhone and Android
sources/     list of source files with their SHA-256, and their licenses. The fonts are downloaded
docs/        font notes, a printable handout and pictures
dist/        coverage reports and font licenses. The built files are on the Releases page
```

An [infographic](images/lookalike-infographic.png), a [longer picture](images/lookalike-showcase.png) and a
[one-page handout](handout.pdf) explain the project to people who do not write code.

## License and credits

- **Fonts:** [SIL Open Font License 1.1](https://openfontlicense.org). You may use, change and share them, but not sell them on
  their own. The license files in `dist/` carry every source font's copyright notice.
- **Code** (scripts, checker, extension, command line): [MIT](../LICENSE-MIT) or [Apache License 2.0](../LICENSE-APACHE), whichever
  you prefer. This does not cover the fonts, the source font licenses or the test text.
- **Character data** inside the tools: made from Unicode data, under the [Unicode License v3](../LICENSE-UNICODE).
- **Test text** in `tests/text/`: from Wikipedia, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

The fonts are modified from Liberation 2.1.5, Noto (December 2026 release), Noto CJK, Plangothic, Jigmo
(public domain), Kanchenjunga, Kedebideri, Mallige, Lai Tay Original, UniHieroglyphica and Sealie. An early
monospace test, which `scripts/build.py` still builds, comes from JetBrains Mono. Their authors did not
make or endorse Lookalike, and their reserved names are not used for it.
