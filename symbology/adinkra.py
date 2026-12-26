"""Trace the Adinkra stamps of the Akan people of Ghana into adinkra.tsv. Needs pillow, numpy, scipy, potracer and skia-pathops.

  adinkra.py <folder with "Adinkra Rattray.JPG" and 960 pixel PNGs of the drawings in DRAWN, all from commons.wikimedia.org>
The first 16 are from a plate in R. S. Rattray, Religion and Art in Ashanti (Oxford, 1927), page 265, which is in the public domain. The names and meanings are
the ones he was given. Spellings and meanings differ today, and a reader of Twi should check them. Ghana's law protects the designs there.
The others are drawings that kasahorow, Georges Mbakop and Pablo Busatto released for anyone to use."""
import sys
from pathlib import Path as File
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from drawings import HERE, outline
from munjado import trace, whole

# where the middle of each stamp is on the plate
STAMPS = [("Gyawu Atiko", "the back of Gyawu's head, from how a chief had his hair shaved", 170, 135),
          ("Akoma ntoaso", "joined hearts", 396, 152), ("Epa", "handcuffs", 658, 171), ("Nkyimkyim", "the twisted pattern", 175, 330),
          ("Nsirewa", "cowrie shells", 412, 380), ("Nsa", "from a design on nsa cloth", 654, 404),
          ("Mpuannum", "five tufts of hair", 163, 547), ("Duafe", "the wooden comb", 422, 608),
          ("Nkuruma kese", "dried okra", 647, 640), ("Aya", "the fern. It also means: I am not afraid of you", 182, 755),
          ("Aban", "a castle, once worn only by the king of Ashanti", 424, 845),
          ("Nkotimsefuopua", "from the hair of the Queen Mother's attendants", 667, 873),
          ("Sankofa, scrolls", "turn back and fetch it", 187, 958), ("Sankofa, heart", "turn back and fetch it", 196, 1145),
          ("Kuntinkantan", "bent and spread out: do not boast", 456, 1075), ("Epa, form 2", "handcuffs", 666, 1069)]
DRAWN = [("Gye Nyame", "except for God", "Gye Nyame (Adinkra Symbol)"), ("Adinkrahene", "the chief of the Adinkra signs, for greatness", "Adinkrahene 1"),
         ("Dwennimmen", "the ram's horns, for strength and humility", "Dwennimmen (1)"), ("Nyansapo", "the wisdom knot", "Nyansapo"),
         ("Denkyem", "the crocodile, which lives in water and breathes air", "Denkyem"),
         ("Funtunfunefu Denkyemfunefu", "the joined crocodiles, which share one stomach", "Funtunfunefu Denkyemfunefu"),
         ("Owo Foro Adobe", "the snake climbs the raffia palm, for doing something very hard", "Owo Foro Adobe"),
         ("Boa Me Na Me Mmoa Wo", "help me and let me help you", "Boa Me Na Me Mmoa Wo (1)"), ("Nteasee", "understanding", "Nteasee"),
         ("Esono Anantam", "the elephant's footprint", "Esono Anantam"), ("Abe dua", "the palm tree", "Abe dua"), ("Abusua pa", "good family", "Abusua pa"),
         ("Kramo bone", "the bad make it hard to see the good", "Kramo bone - Adinkra symbol"),
         ("Kuntinkantan, form 2", "bent and spread out: do not boast", "Kuntinkantan")]


def row(name, meaning, p):
    x0, y0, x1, y1 = p.bounds
    z = min(960 / (y1 - y0), 1000 / (x1 - x0))
    return f"Adinkra: {name}\t{meaning}\t{round((x1 - x0) * z + 90)}\t{whole(outline(p, (z, 0, 0, -z, 45 - x0 * z, 360 + (y0 + y1) / 2 * z)))}"


if __name__ == "__main__":
    ink = np.asarray(Image.open(File(sys.argv[1], "Adinkra Rattray.JPG")).convert("L")) < 128
    label, _ = nd.label(ink, np.ones((3, 3)))
    parts, rows = nd.find_objects(label), []
    sizes = np.bincount(label.ravel())
    for name, meaning, x, y in STAMPS:
        near = [(abs((s[1].start + s[1].stop) / 2 - x) + abs((s[0].start + s[0].stop) / 2 - y), i)
                for i, s in enumerate(parts, 1) if 5000 < sizes[i] < 50000]
        gap, i = min(near)
        assert gap < 12, (name, gap)
        g = np.pad((label[parts[i - 1]] == i).astype(float), 8)
        g = nd.zoom(nd.gaussian_filter(g, 1.1), 6, order=3) > .5  # the edge of the print is rough, so it is smoothed a little
        holes, n = nd.label(~g)
        for k, size in enumerate(np.bincount(holes.ravel())[1:], 1):
            if size < 900:  # specks of white in the ink
                g[holes == k] = True
        rows.append(row(name, meaning, trace(g, 1.1, .8)))
    for name, meaning, file in DRAWN:
        im = Image.open(File(sys.argv[1], file + ".png")).convert("RGBA")
        color, solid = np.asarray(im.convert("L")), np.asarray(im)[..., 3] > 127
        g = solid & (color < 128) if (solid & (color < 128)).any() else solid  # some are white on nothing
        g = nd.zoom(np.pad(g.astype(float), 8), 2, order=3) > .5
        rows.append(row(name, meaning, trace(g, 1.0, .4)))
    (HERE / "adinkra.tsv").write_text("\n".join(rows) + "\n", "utf-8")
    print(len(rows), "signs")
