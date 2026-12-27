"""Collect the signs that armies put on maps into military.tsv: MIL-STD-2525D, with older forms from 2525C and 2525B. Needs resvg-py, lxml,
pillow, numpy, scipy, potracer and skia-pathops.

  military.py <folder>      a copy of https://github.com/Esri/joint-military-symbology-xml by Esri and contributors, Apache License 2.0
The names come from its lists. We draw each sign in one color: light fills are left empty, and anything else is ink. Letters are Liberation Sans."""
import re, sys
from concurrent.futures import ProcessPoolExecutor
from io import BytesIO
from pathlib import Path as File
import numpy as np
import resvg_py
from lxml import etree
from PIL import Image
from drawings import HERE, outline
from munjado import trace, whole

ROOT = File(sys.argv[1]) if len(sys.argv) > 1 else None
FONTS = [str(p) for p in (HERE.parent / "sources/liberation").rglob("LiberationSans-*.ttf")]
SHAPES = {"Clover": "unknown", "Rectangle": "friend", "Square": "neutral", "Diamond": "hostile"}


def tone(color):
    r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    return .3 * r + .59 * g + .11 * b


def plain(file):
    root = etree.fromstring(file.read_bytes())
    for e in list(root.iter()):
        if isinstance(e.tag, str) and e.get("display") == "none" and e.getparent() is not None:
            e.getparent().remove(e)
    for e in root.iter():
        if not isinstance(e.tag, str):
            continue
        if re.fullmatch(r"#[0-9A-Fa-f]{6}", e.get("fill", "")):
            e.set("fill", "#FFFFFF" if tone(e.get("fill")) > 135 and etree.QName(e).localname != "text" else "#000000")
        if re.fullmatch(r"#[0-9A-Fa-f]{6}", e.get("stroke", "")):
            e.set("stroke", "#FFFFFF" if e.get("stroke").upper() == "#FFFFFF" else "#000000")
        if e.get("font-family"):
            e.set("font-family", "Liberation Sans")
            if "Bold" in e.get("font-family", ""):
                e.set("font-weight", "bold")
    return etree.tostring(root).decode()


def draw(file):
    try:
        png = resvg_py.svg_to_bytes(svg_string=plain(file), zoom=4, background="#FFFFFF", skip_system_fonts=True, font_files=FONTS, sans_serif_family="Liberation Sans")
        ink = np.asarray(Image.open(BytesIO(bytes(png))).convert("L")) < 128
        rows, cols = np.where(ink.any(1))[0], np.where(ink.any(0))[0]
        if not len(rows):
            return None
        ink = np.pad(ink[rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1], 8)
        p = trace(ink, 1, .4)
        x0, y0, x1, y1 = p.bounds
        z = min(2.4, 960 / (y1 - y0), 1400 / (x1 - x0))
        return round((x1 - x0) * z + 90), whole(outline(p, (z, 0, 0, -z, 45 - x0 * z, 360 + (y0 + y1) / 2 * z)))
    except Exception as e:
        return f"{type(e).__name__} {str(e)[:60]}"


def said(e):
    return re.sub(r"\s+", " ", e.get("Label") or e.get("Name") or e.get("ID", "").replace("_", " ").lower()).strip()


def names():
    """file name -> what it is"""
    out = {}
    for f in sorted((ROOT / "instance").glob("*.xml")):
        root = etree.parse(str(f)).getroot()
        for e in root.iter():
            if not isinstance(e.tag, str):
                continue
            kind = etree.QName(e).localname
            for key, file in e.attrib.items():
                if not file.endswith(".svg") or file in out:
                    continue
                if kind == "Affiliation":
                    who, field = e.get("StandardIdentityID", "")[3:].replace("_", " or ").lower(), e.get("DimensionID", "").replace("_", " ").lower()
                    context = {"REALITY": "", "EXERCISE": ", exercise", "SIMULATION": ", simulation"}.get(e.get("ContextID"), "")
                    more = (", planned" if "Planned" in key else "") + (", civilian" if "Civilian" in key else "")
                    name = f"frame, {who}, {field}{more}{context}"
                elif kind == "LegacyFrame":
                    up = e.getparent().getparent()
                    name = f"frame, {up.get('StandardIdentityID', '')[3:].replace('_', ' or ').lower()}, {up.get('DimensionID', '').replace('_', ' ').lower()}, 2525B form"
                elif kind == "Graphic":
                    up = [a for a in e.iterancestors() if a.get("Label")]
                    name = f"{said(up[0])}, {e.get('StandardIdentityGroup', '')[4:].lower()}, {e.get('DimensionID', '').replace('_', ' ').lower()}" if up else file[:-4]
                else:
                    path = [said(a) for a in reversed(list(e.iterancestors())) if etree.QName(a).localname in ("SymbolSet", "Entity", "EntityType")] + [said(e)]
                    path = [p for i, p in enumerate(path) if p and p not in path[:i]]
                    name = ", ".join(path)
                    if kind == "Modifier":
                        name += " (modifier)"
                    if kind == "LegacyEntity":
                        up = [said(a) for a in e.iterancestors() if etree.QName(a).localname in ("EntitySubType", "EntityType", "Entity")]
                        name = f"{said(root)}, {(e.get('ID') or '').removesuffix('_LE').replace('_', ' ').lower()}, older form"
                    shape = next((s for s in SHAPES if key.startswith(s)), None)
                    name += f", in the {SHAPES[shape]} frame" if shape else ", other form" if key.startswith("Alt") else ""
                out[file] = name
    return out


if __name__ == "__main__":
    label = names()
    files = {}
    for f in sorted((ROOT / "svg").rglob("*.svg")):
        if "Template" not in f.parts:
            files.setdefault(f.name, f)
    order = [f for n, f in files.items() if n in label]
    print(len(files), "drawings,", len(files) - len(order), "without a name in the lists")
    with ProcessPoolExecutor() as pool:
        drawn = list(pool.map(draw, order, chunksize=20))
    rows, seen, bad = [], {}, []
    for f, d in zip(order, drawn):
        if not isinstance(d, tuple):
            bad.append((f.name, d))
            continue
        name = label[f.name]
        seen[name] = seen.get(name, 0) + 1
        name += f", form {seen[name]}" if seen[name] > 1 else ""
        rows.append(f"Military: {name}\ton military maps, number {f.stem} in MIL-STD-2525\t{d[0]}\t{d[1]}\n")
    (HERE / "military.tsv").write_text("symbol\tmeaning\twidth\toutline\n" + "".join(rows), "utf-8")
    print(len(rows), "signs. Empty or failed:", bad)
    print("no name:", [n for n in files if n not in label][:30])
