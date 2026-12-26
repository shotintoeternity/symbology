"""Trace Icelandic magical staves (galdrastafir) into staves.tsv. Needs pillow, numpy, scipy, potracer and skia-pathops.

  staves.py <folder with the 1280 pixel pictures of "Stave 4.svg" and so on, "Helm of Awe.svg" and "Vegvisir.svg" from commons.wikimedia.org>
All are in the public domain. The staves were traced from the Museum of Icelandic Sorcery and Witchcraft. That set has no names, so we matched
it with the named list at https://en.wikipedia.org/wiki/Icelandic_magical_staves. The ones we could not match say "no name found"."""
import sys
from pathlib import Path as File
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from drawings import HERE, at, outline, stroke
from munjado import trace, whole

STAVES = [("Ægishjálmur", "the Helm of Awe, to cause fear and win in battle", "Helm of Awe", 9), ("Vegvísir", "to find the way in rough weather", "Vegvisir", 0),
          ("Að fá stúlku", "to win a girl's love", "Stave 4", 3), ("Angurgapi", "meaning unsure", "Stave 6", 2), ("Brýnslustafir, first", "for whetstones", "Stave 9", 2),
          ("Brýnslustafir, second", "for whetstones", "Stave 8", 3), ("Draumstafir", "to dream of what you wish for", "Stave 14", 3),
          ("Dreprún", "to kill an enemy's cattle", "Stave 15", 3), ("Feingur", "for fertility", "Stave 21", 4), ("Gapaldur", "to win at wrestling, worn under the right heel", "Stave 30", 0),
          ("Ginfaxi", "to win at wrestling, worn under the left toes", "Stave 31", 0), ("Hólastafur", "to open hills", "Stave 35", 0), ("Kaupaloki", "to do well in trade", "Stave 40", 0),
          ("Lásabrjótur", "to open a lock without a key", "Stave 42", 0), ("Máladeilan", "to win in court", "Stave 17", 0),
          ("Nábrókarstafur", "for the necropants, which never run out of money", "Stave 43", 0), ("Óttastafur", "to frighten your enemies", "Stave 44", 3),
          ("Rósahringur minni", "a lesser circle of protection", "Stave 45", 0),
          ("Veiðistafur", "for luck in fishing", "Veiðistafur traced from LBS 3902 4to by Ræveðis", 0),
          ("Gapandi and Ginfaxi", "whose two names are written in the drawing", "Stave 32", 2)]
STAVES += [(f"no name found, {i}", "its name and use are unknown to us", f"Stave {n}", 2) for i, n in
           enumerate((n for n in range(1, 46) if f"Stave {n}" not in {s[2] for s in STAVES}), 1)]


def butter():
    p = stroke("".join(f"M{x0:.0f} {y0:.0f} L{x1:.0f} {y1:.0f} " for (x0, y0), (x1, y1) in ((at(90 + 144 * k, 470, (500, 360)), at(234 + 144 * k, 470, (500, 360))) for k in range(5))) + "M500 830 L500 180", 40)
    return f"Stave: Smj\u00f6rhn\u00fatur\tan Icelandic magical sign to find out whether butter was made with stolen milk, drawn for this font\t1000\t{outline(p)}"


if __name__ == "__main__":
    rows = []
    for name, use, file, heavier in STAVES:
        im = Image.open(File(sys.argv[1], file + ".png")).convert("RGBA")
        im = Image.alpha_composite(Image.new("RGBA", im.size, "white"), im).convert("L")
        ink = np.pad(np.asarray(im) < 140, 20)
        if heavier:  # lines too thin to read at the size of text
            ink = nd.binary_dilation(ink, iterations=heavier)
        p = trace(ink, 1.1, .4)
        x0, y0, x1, y1 = p.bounds
        z = min(900 / (y1 - y0), 1500 / (x1 - x0))
        rows.append(f"Stave: {name}\tan Icelandic magical sign {use if use.startswith('for') or use.startswith('to') else '(' + use + ')'}\t{round((x1 - x0) * z + 100)}\t"
                    + whole(outline(p, (z, 0, 0, -z, 50 - x0 * z, 350 + (y0 + y1) / 2 * z))))
    (HERE / "staves.tsv").write_text("\n".join([butter()] + rows) + "\n", "utf-8")
    print(len(rows), "staves")
