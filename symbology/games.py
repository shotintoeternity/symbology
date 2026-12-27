"""Collect the icons of game-icons.net into games.tsv, with who drew each one in games-credits.tsv. Needs picosvg, skia-pathops and fonttools.

  games.py <folder>      a copy of https://github.com/game-icons/icons, CC BY 3.0, with some in the public domain (CC0)
CC BY asks for credit, so these are a font of their own, Symbology Game Icons. New signs go at the end, so that no code changes."""
import re, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path as File
from fontTools.svgLib.path import parse_path
from pathops import FillType, Path
from picosvg.svg import SVG
from drawings import HERE, outline
from munjado import whole

FREE = {"viscious-speed", "zeromancer"}  # CC0


def draw(file):
    p = Path()
    for shape in SVG.fromstring(file.read_text("utf-8")).topicosvg().shapes():
        if not re.fullmatch(r"M0[ ,]?0h512v512H0z?", re.sub(r"\s+", " ", shape.d.replace(".0", "")).strip(), re.I) and shape.fill.lower() in ("#fff", "white", "#ffffff"):
            q = Path()
            parse_path(shape.d, q.getPen())
            q.fillType = FillType.EVEN_ODD if shape.fill_rule == "evenodd" else FillType.WINDING
            q.simplify(fix_winding=True, keep_starting_points=False)
            p.addPath(q)
    p.simplify(fix_winding=True, keep_starting_points=False)
    x0, y0, x1, y1 = p.bounds
    z = min(960 / (y1 - y0), 1300 / (x1 - x0))
    return round((x1 - x0) * z + 90), whole(outline(p, (z, 0, 0, -z, 45 - x0 * z, 360 + (y0 + y1) / 2 * z)))


def safe(file):
    try:
        return draw(file)
    except Exception as e:
        return f"{type(e).__name__} {e}"[:90]


if __name__ == "__main__":
    files = sorted(File(sys.argv[1]).glob("*/*.svg"), key=lambda f: (f.stem, f.parent.name))
    with ProcessPoolExecutor() as pool:
        drawn = list(pool.map(safe, files, chunksize=30))
    rows, credits, seen = [], [], {}
    for f, d in zip(files, drawn):
        if isinstance(d, str):
            print("skipped", f.stem, d)
            continue
        name = f.stem.replace("-", " ")
        seen[name] = seen.get(name, 0) + 1
        name = f"Game icon: {name}" + (f", form {seen[name]}" if seen[name] > 1 else "")
        who = f.parent.name.replace("-", " ").title()
        rows.append(f"{name}\ta picture for games and maps, by {who}\t{d[0]}\t{d[1]}\n")
        credits.append(f"{name}\t{who}\t{'CC0' if f.parent.name in FREE else 'CC BY 3.0'}\thttps://game-icons.net/1x1/{f.parent.name}/{f.stem}.html\n")
    (HERE / "games.tsv").write_text("symbol\tmeaning\twidth\toutline\n" + "".join(rows), "utf-8")
    (HERE / "games-credits.tsv").write_text("symbol\tartist\tlicense\tsource\n" + "".join(credits), "utf-8")
    print(len(rows), "icons")
