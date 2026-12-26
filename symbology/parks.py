"""Turn the map symbols of the US National Park Service into parks.tsv. Needs picosvg and skia-pathops.

  parks.py <folder with the files of github.com/nationalparkservice/symbol-library, commit 27e9720>"""
import re, sys
from pathlib import Path as File
from picosvg.svg import SVG
from drawings import HERE, both, fill, outline

BIG = 64
rows, left_out = [], []
for file in sorted(File(sys.argv[1], "src/standalone").glob("*-black-22.svg")):
    name = file.name[:-len("-black-22.svg")]
    if name in ("transparent", "dot"):
        continue
    try:
        text = re.sub(r"<!DOCTYPE[^>]*(\[.*?\])?>", "", file.read_text("utf-8"), flags=re.S)
        size = SVG.fromstring(text).view_box().h * BIG
        # Skia loses small parts, such as the dot of an i, when a drawing is only 22 units high. So make it big first.
        text = re.sub(r"(<svg[^>]*>)", rf'\1<g transform="scale({BIG})">', text, count=1, flags=re.S).replace("</svg>", "</g></svg>")
        svg = SVG.fromstring(re.sub(r'viewBox="[^"]*"', f'viewBox="0 0 {size} {size}"', text)).topicosvg()
        shapes = [fill(s.as_path().d) for s in svg.shapes() if s.fill != "none" and s.opacity > .5]
        p = both(*shapes)
        x0, y0, x1, y1 = p.bounds
    except Exception as e:
        left_out.append(f"{name} ({type(e).__name__}: {e})")
        continue
    z = 820 / size  # 22 units become 820, from a little below the baseline to a little above the capitals
    d = outline(p, (z, 0, 0, -z, 50 - x0 * z, 790))
    rows.append(f"Park: {name.replace('-', ' ')}\ton maps and signs of the US National Park Service\t{round((x1 - x0) * z + 100)}\t{d}")
(HERE / "parks.tsv").write_text("\n".join(rows) + "\n", "utf-8")
print(len(rows), "symbols; left out:", left_out)
