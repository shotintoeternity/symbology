"""Write dist/symbology/hero.html: the grid of glyphs at the top of the README. Open it in a browser, 1600 pixels wide."""
import html
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "dist/symbology"
signs = {}
for line in (OUT / "extra-codes.tsv").read_text("utf-8").splitlines()[1:]:
    _, unique, group, name = line.split("\t")
    if group == "Symbols":
        signs[name] = chr(int(unique, 16))


def sign(start):
    """The symbol from outside Unicode whose name starts this way."""
    found = [c for name, c in signs.items() if name.lower().startswith(start.lower())]
    assert found, f"no symbol is called {start}"
    return "", found[0]


GRID = [
    [("Khmer Flame", "ខ"), sign("Cave sign: Negative hand"), "𓆣", ("Armenian Birds", "Ա"), "☯", ("Chinese Bird", "王"), "𝄞", sign("Ouroboros"), "𒀭", ("Arabic Nastaliq", "ع"), sign("Park: bear viewing"), "♞"],
    ["🜍", ("Newa Ranjana", "𑐖"), sign("Munjado: 忠"), "Ω", "𓅓", ("Georgian Vines", "Ⴋ"), sign("Triskelion"), "ꦲ", ("Latin Insular", "e"), "🌍", ("Hebrew Crowned", "ש"), sign("Horseshoe")],
    ["ᚠ", "🂡", ("Cyrillic Beasts", "А"), sign("Valknut"), "ༀ", "𓂀", ("Japanese Brush", "春"), "∮", sign("Munjado: 廉"), "ⵣ", ("Khmer Moul", "ក"), "𖣘"],
    [sign("Monas"), "அ", "🦋", ("Chinese Seal", "龍"), "⠿", ("Latin Fraktur", "K"), sign("All-seeing eye"), "𐦠", "🀄", ("Arabic Floriated", "ك"), "⚓", sign("Cave sign: Spiral")],
    ["𓃭", ("Tibetan Uchen", "ཧཱུྃ"), "⚗", sign("Triquetra"), "한", "𐌀", ("Latin Spencerian", "Q"), sign("Hobo: a kind lady"), "𒁹", "ꕥ", "𓋹", ("Sinhala Book", "ශ")],
]
cells = "".join(
    f'<i style="font-family:\'Symbology{" " + s if s else ""}\'">{html.escape(c)}</i>'
    for row in GRID for s, c in (x if isinstance(x, tuple) else ("", x) for x in row))
(OUT / "hero.html").write_text("""<!doctype html><meta charset="utf-8"><title>Symbology</title><link rel="stylesheet" href="symbology.css">
<style>body{margin:0;width:1600px;background:#f4eddf}canvas{display:block}i{position:absolute;opacity:0;font-style:normal}</style>
<canvas width="3200" height="1400" style="width:1600px;height:700px"></canvas>""" + cells + """
<script>
// Draw each glyph at the size where its ink fills the cell, whatever its font's own proportions are.
document.fonts.ready.then(() => {
  const g = document.querySelector("canvas").getContext("2d"), box = 156, step = 256, left = 192, top = 188
  g.fillStyle = "#1d1a16"
  document.querySelectorAll("i").forEach((el, n) => {
    const family = getComputedStyle(el).fontFamily, t = el.textContent
    const measure = s => { g.font = s + "px " + family; return g.measureText(t) }
    let m = measure(200)
    const w = m.actualBoundingBoxLeft + m.actualBoundingBoxRight, h = m.actualBoundingBoxAscent + m.actualBoundingBoxDescent
    m = measure(200 * Math.min(box * 1.15 / w, box * 1.15 / h, box * 1.05 / Math.sqrt(w * h)))
    g.fillText(t, left + n % 12 * step + (m.actualBoundingBoxLeft - m.actualBoundingBoxRight) / 2,
      top + Math.floor(n / 12) * step + (m.actualBoundingBoxAscent - m.actualBoundingBoxDescent) / 2)
  })
})
</script>
""", "utf-8")
