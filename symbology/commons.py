"""Trace signs from Wikimedia Commons into devices.tsv (ISO 7000 and IEC 60417), signs.tsv and astronomy.tsv, and list where each one is from in
the matching -credits.tsv. Needs what shared.py needs.

  commons.py <folder>
The folder has list.tsv (set, file, sign, meaning, artist, license, page) and the pictures it names. Signs we already have stay as they are, and new
ones go at the end, so that no code changes. Drawings under a share-alike license go through shared.py, except the astronomical ones, which are a font of their own."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path as File
from pathops import LineCap, LineJoin, Path
from drawings import HERE, outline
from munjado import whole
from shared import safe as traced


def cistercian():
    """the parts of the numbers that Cistercian monks wrote. Ones are at the top right, tens top left, hundreds bottom right and thousands bottom left"""
    near, far = 0, 300
    parts = {1: [(near, 0, far, 0)], 2: [(near, far, far, far)], 3: [(near, 0, far, far)], 4: [(near, far, far, 0)], 5: [(near, 0, far, 0), (near, far, far, 0)],
             6: [(far, 0, far, far)], 7: [(near, 0, far, 0), (far, 0, far, far)], 8: [(near, far, far, far), (far, 0, far, far)],
             9: [(near, 0, far, 0), (near, far, far, far), (far, 0, far, far)]}
    for size, right, top in ((1, 1, 1), (10, -1, 1), (100, 1, -1), (1000, -1, -1)):
        for digit, lines in parts.items():
            p = Path()
            pen = p.getPen()
            for a, b, c, d in [(0, 0, 0, 940)] + lines:
                x0, y0, x1, y1 = 390 + a * right, 470 + (470 - b) * top, 390 + c * right, 470 + (470 - d) * top
                pen.moveTo((x0, y0)), pen.lineTo((x1, y1)), pen.endPath()
            p.stroke(56, LineCap.SQUARE_CAP, LineJoin.MITER_JOIN, 4)
            p.simplify(fix_winding=True, keep_starting_points=False)
            yield f"Cistercian numeral {digit * size}", "in the number signs of medieval Cistercian monks, where one stem can carry up to four digits", (780, whole(outline(p, (1, 0, 0, 1, 0, -110))))


def safe(art):
    return art if isinstance(art, tuple) else traced(art)


if __name__ == "__main__":
    folder = File(sys.argv[1])
    rows = [line.split("\t") for line in (folder / "list.tsv").read_text("utf-8").splitlines()]
    for kind in dict.fromkeys(r[0] for r in rows):
        out, credits = HERE / f"{kind}.tsv", HERE / f"{kind}-credits.tsv"
        if not out.exists():
            out.write_text("symbol\tmeaning\twidth\toutline\n", "utf-8")
            credits.write_text("symbol\tartist\tlicense\tsource\n", "utf-8")
        have = {line.split("\t")[0] for line in out.read_text("utf-8").splitlines()}
        signs = [[folder / r[1], *r[2:]] for r in rows if r[0] == kind and r[2] not in have]
        if kind == "signs":
            signs = [[d, name, meaning, "Symbology", "CC0", "drawn from the usual description"] for name, meaning, d in cistercian() if name not in have] + signs
        with ProcessPoolExecutor() as pool:
            drawn = list(pool.map(safe, [s[0] for s in signs], chunksize=8))
        with out.open("a", encoding="utf-8") as f, credits.open("a", encoding="utf-8") as c:
            for (file, name, meaning, artist, license, page), d in zip(signs, drawn):
                if isinstance(d, str):
                    print("skipped", name, d)
                    continue
                f.write(f"{name}\t{meaning}\t{d[0]}\t{d[1]}\n")
                c.write(f"{name}\t{artist}\t{license}\t{page}\n")
        print(kind, len(signs), "new signs")
