"""Turn Japanese family crests (kamon) into kamon.tsv. Needs skia-pathops.

  kamon.py <the unpacked npm package @johnmorrisdotca/kamon-crests, version 1.30.0>
The drawings are by John Morris, MIT license, most of them after crest books of 1891 and 1892.
He measured 18 of his crests from present-day pictures, some of which are share-alike. We don't use his drawings of those. We drew them ourselves from
the traditional designs, using leaves and hexagons from his crests that follow the old books. They come last."""
import json, re, sys
from pathlib import Path as File
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path
from pathops import FillType, Path
from drawings import FLAT, HERE, at, both, cut, disc, fill, flat, line, move, outline, stroke
from munjado import whole

# How far to enlarge and lean the shapes before joining them. Skia joins large shapes better, and fails on some corners that touch. These crests
# need their own numbers. A lean of None means that the parts touch but don't overlap, so they are left as they are.
USUAL = 37.3, 1e-3
TRICKY = {"yukiwa": (1, 0), "matsuba-guruma": (1, 0), "fusen-ryo-giku": (3.7, 0), "maru-ni-mitsu-uroko": (1, None), "mitsu-kumiawase-kikyo": (1, None)}


def shape(d, even_odd, size, lean):
    p = Path(fillType=FillType.EVEN_ODD if even_odd else FillType.WINDING)
    parse_path(d, TransformPen(p.getPen(), (size, lean * size, 0, size, 0, 0)))
    return flat(p)


def crest(svg, size, lean):
    assert 'viewBox="0 0 200 200"' in svg and "stroke=" not in svg
    if lean is None:
        apart = Path(fillType=FillType.EVEN_ODD)
        for d in re.findall(r' d="([^"]+)"', svg):
            parse_path(d, apart.getPen())
        return apart
    return both(*(shape(d, "evenodd" in rule, size, lean) for rule, d in re.findall(r'<path([^>]*?) d="([^"]+)"', svg)))



def ours(old):
    """The crests we drew. old(name) gives the outline of one that follows the old books."""
    C = 500, 380
    bar = lambda y, h, x0=0, x1=1000: fill(f"M{x0} {y - h / 2} L{x1} {y - h / 2} L{x1} {y + h / 2} L{x0} {y + h / 2} Z")
    circle = cut(disc(*C, 470), disc(*C, 388))
    ringed = lambda p, z=.74: both(circle, move(p, about=C, z=z))
    within = lambda p: cut(p, cut(fill("M-100 -300 L1100 -300 L1100 1100 L-100 1100 Z"), disc(*C, 430)))  # bars that run into the ring
    stars = lambda n, far, big, small: both(disc(*C, big), *(disc(*at(90 + 360 / n * k, far), small) for k in range(n)))
    nock = both(*(fill(line([(500 + s * 30, -20), (500 + s * 30, 330), (500 + s * 330, 800), (500 + s * 330, 440), (500 + s * 150, 160), (500 + s * 150, -20)], True)) for s in (1, -1)))
    # the top leaf of a standing hollyhock, turned so that its tip points to the middle, three times
    whole_plant, leaf = fill(old("tachi-aoi")), Path(fillType=FillType.EVEN_ODD)
    for c in whole_plant.contours:
        x0, y0, x1, y1 = c.bounds
        if x0 > 300 and x1 < 700 and y0 > 480:
            c.draw(leaf.getPen())
    x0, y0, x1, y1 = leaf.bounds
    leaf = move(leaf, 500 - (x0 + x1) / 2, 392 - y1, about=((x0 + x1) / 2, y1), turn=180, z=1.5)
    leaf = move(leaf, 0, 12)
    mallow = both(*(move(leaf, turn=120 * k, about=C) for k in range(3)))
    gate = both(fill("M40 760 C300 700 700 700 960 760 L930 640 C700 600 300 600 70 640 Z"), bar(440, 80, 130, 870), bar(530, 150, 455, 545),
                *(fill(line([(500 + s * 215, 640), (500 + s * 305, 640), (500 + s * 345, -60), (500 + s * 245, -60)], True)) for s in (1, -1)))
    plover = cut(both(fill("M70 470 L190 520 C230 640 390 660 450 560 C520 640 640 740 850 790 C800 700 770 640 760 570 C840 560 920 520 980 450 C900 440 840 420 790 370 "
                           "C740 190 560 90 400 130 C260 165 180 290 185 440 Z")), disc(300, 520, 24),
                 stroke("M430 420 C530 400 640 450 730 560 M400 330 C520 300 650 330 760 400", 20, FLAT))
    square = both(*(disc(500 + 315 * i, 380 + 315 * j, 145) for i in (-1, 0, 1) for j in (-1, 0, 1)))
    return {"torii": gate, "mitsuba-aoi": mallow, "maru-ni-mitsuba-aoi": ringed(mallow, .8), "ichimonji": bar(380, 230, 60, 940), "yahazu": nock, "maru-ni-yahazu": ringed(nock, .72),
            "shichiyo": stars(6, 318, 150, 150), "maru-ni-shichiyo": ringed(stars(6, 318, 150, 150)), "futatsu-hikiryo": both(bar(530, 170, 60, 940), bar(230, 170, 60, 940)),
            "mitsu-hikiryo": both(*(bar(380 + 260 * k, 150, 60, 940) for k in (-1, 0, 1))),
            "maru-ni-mitsu-hikiryo": both(circle, within(both(*(bar(380 + 215 * k, 112) for k in (-1, 0, 1))))),
            "maru-ni-tate-futatsu-hikiryo": both(circle, move(within(both(bar(505, 130), bar(255, 130))), turn=90, about=C)),
            "maru-ni-kagome": ringed(fill(old("kagome")), .76), "maru-ni-izutsu": ringed(fill(old("izutsu")), .78), "chidori": plover,
            "maru-ni-kuyo": ringed(stars(8, 340, 170, 112)), "kaku-kuyo": square, "maru-ni-mitsumori-kikko-ni-hanabishi": ringed(fill(old("mitsumori-kikko-ni-hanabishi")), .8)}


if __name__ == "__main__":
    home, rows, left = File(sys.argv[1]), [], []
    notice = (home / "NOTICE.md").read_text("utf-8").split("\n## Crests measured from present-day pictures")[1].split("\n## ")[0]
    modern = set(re.findall(r"`([a-z0-9-]+)`", notice))
    for c in sorted(json.loads((home / "dist/manifest.json").read_text("utf-8"))["crests"], key=lambda c: c["no"]):
        if c["id"] in modern:
            left.append(c)
            continue
        svg, (size, lean) = (home / f"dist/svg/{c['id']}.svg").read_text("utf-8"), TRICKY.get(c["id"], USUAL)
        p = crest(svg, size, lean)
        # a crest is as wide as a Chinese character, and sits as one does
        rows.append(f"Crest: {c['name']['romaji']} {c['name']['ja']}\t{c['name']['en']}, a Japanese family crest\t1000\t{whole(outline(p, (4.7 / size, 0, 0, -4.7 / size, 30, 850)))}")
    drawn = ours(lambda name: whole(outline(crest((home / f"dist/svg/{name}.svg").read_text("utf-8"), *USUAL), (4.7 / 37.3, 0, 0, -4.7 / 37.3, 30, 850))))
    assert drawn.keys() == {c["id"] for c in left} == modern
    rows += [f"Crest: {c['name']['romaji']} {c['name']['ja']}\t{c['name']['en']}, a Japanese family crest, drawn for this font\t1000\t{whole(outline(drawn[c['id']]))}" for c in left]
    assert len({r.split("\t")[0] for r in rows}) == len(rows), "two crests share a name"
    (HERE / "kamon.tsv").write_text("\n".join(rows) + "\n", "utf-8")
    print(len(rows), "crests;", len(left), "of them ours")
