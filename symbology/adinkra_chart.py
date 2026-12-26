"""Cut the 108 signs out of Bosomba Amosah's chart of Adinkra for shared.py to trace, and trace Ohene aniwa into adinkra2.tsv. Needs what adinkra.py needs.

  adinkra_chart.py <folder>    then    shared.py <folder>
The folder has "Gyaman Adinkra Symbols.jpg" (CC BY-SA 4.0) and "Ohene aniwa.png", 960 pixels wide (by Sarang, public domain), both from
commons.wikimedia.org. The names are the chart's. The meanings are from Rattray, csdt.org and adinkrasymbols.org, and where none of them has
one, the text says so. Ghana's law protects the designs there."""
import sys
from pathlib import Path as File
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from adinkra import row
from drawings import HERE
from munjado import trace

SIGNS = [("Aban, form 2", "a castle"),
         ("Abe dua, form 2", "the palm tree, for wealth and self-sufficiency"),
         ("Abusua pa, form 2", "good family"),
         ("Adinkrahene, form 2", "the chief of the Adinkra signs, for greatness"),
         ("Adinkrahene dua", "named on the chart without a meaning, and we have not found one"),
         ("Adwera", "a water plant, for peace"),
         ("Adwo", "calm, for peace and quiet"),
         ('Agyinduwura', "Agyin's gong, for faithfulness"),
         ("Akoben", "the war horn, a call to action"),
         ("Akoben, form 2", "the war horn, a call to action"),
         ("Akofena", "the sword of war, for courage"),
         ('Akoko nan', "the hen's foot, which steps on her chicks but does not kill them"),
         ("Akoma", "the heart, for patience"),
         ("Akoma ntoaso, form 2", "joined hearts"),
         ('Ananse ntontan', "the spider's web, for wisdom and creativity"),
         ("Ani bere", "red eyes do not spark flames, for patience and self-control"),
         ("Asase ye duru", "the earth has weight"),
         ("Aya, form 2", "the fern, for endurance"),
         ("Bese saka", "a sack of cola nuts, for plenty"),
         ("Bi nka bi", "no one should bite another, for peace"),
         ("Biribi wo soro", "there is something in the heavens, for hope"),
         ("Boa me na me boa wo", "help me and let me help you. Another form of Boa Me Na Me Mmoa Wo"),
         ("Dame dame", "a board game, for intelligence"),
         ("Denkyem, form 2", "the crocodile, which lives in water and breathes air"),
         ("Dono", "the talking drum"),
         ("Dono ntoaso", "the double talking drum"),
         ("Duafe, form 2", "the wooden comb"),
         ('Dwennimmen, form 2', "the ram's horns, for strength and humility"),
         ("Eban", "the fence, for safety and love"),
         ("Epa, form 3", "handcuffs"),
         ("Ese ne tekrema", "the teeth and the tongue, for friendship"),
         ("Fafanto", "the butterfly, for gentleness"),
         ("Fawohodie", "independence"),
         ("Fihankra", "the house or compound, for safety"),
         ("Fofoo", "a yellow-flowered plant, for jealousy"),
         ("Funtunfunefu dua", "named on the chart without a meaning, and we have not found one"),
         ("Funtunfunefu Denkyemfunefu, form 2", "the joined crocodiles, which share one stomach"),
         ('Gyawu Atiko, form 2', "the back of Gyawu's head"),
         ("Gye Nyame, form 2", "except for God"),
         ("Hwemudua", "the measuring stick, for quality"),
         ("Hye wo nhye", "he who would burn you be not burned"),
         ("Kae me", "remember me. We took this from the words of the name, and a reader of Twi should check it"),
         ("Kete pa", "a good bed, for a good marriage"),
         ("Kojo Baiden", "rays, for the cosmos"),
         ("Kontire ne Akwamu", "the elders of the state, for democracy"),
         ("Krado", "the lock. We took this from the words of the name, and a reader of Twi should check it"),
         ("Kramo bone, form 2", "the bad make it hard to see the good"),
         ("Krapa", "a good soul, for good fortune"),
         ("Kuntinkantan, form 3", "bent and spread out: do not boast"),
         ("Mako", "peppers, which do not all ripen at once"),
         ("Me ware wo", "I shall marry you"),
         ("Mframadan", "a house that stands up to the wind"),
         ("Mmere dane", "time changes"),
         ("Mmomudwan", "named on the chart without a meaning, and we have not found one"),
         ('Mmra krado', "the Hausa man's lock"),
         ("Mmusuyidee", "something to remove evil"),
         ("Mpatapo", "the knot of reconciliation"),
         ("Mpuannum, form 2", "five tufts of hair"),
         ("Nea onnim no sua a ohu", "he who does not know can know from learning"),
         ("Nea ope se obedi hene", "he who wants to be king, for service"),
         ("Nea wope se nkrofoo ye ma wo no", "what you want people to do for you. We took this from the words of the name, and a reader of Twi should check it"),
         ("Nkonsonkonson", "the links of a chain, for unity"),
         ('Nkontim', "from the hair of the Queen Mother's attendants. Another form of Nkotimsefuopua"),
         ("Nkuma kese", "dried okra. Another form of Nkuruma kese"),
         ("Nkyimu", "the lines drawn on adinkra cloth before stamping"),
         ('Nkyinkyim', "twisting, like life's journey. Another form of Nkyimkyim"),
         ("Nnonnowa", "named on the chart without a meaning, and we have not found one"),
         ("Nsaa", "from a design on nsa cloth. Another form of Nsa"),
         ("Nserewa", "cowrie shells. Another form of Nsirewa"),
         ("Nsoromma", "child of the heavens, a star"),
         ("Ntesie", "I have heard it and kept it"),
         ("Nya abotere", "have patience. We took this from the words of the name, and a reader of Twi should check it"),
         ('Nyame akuma', "God's axe. We took this from the words of the name, and a reader of Twi should check it"),
         ('Nyame dua', "God's tree, an altar"),
         ('Nyame nti', "by God's grace"),
         ("Nyame nwu na ma wu", "may God die before I die. Others read it: God never dies, so I cannot die"),
         ("Nyame ye ohene", "God is king"),
         ('Nyankopon adom nti', "by God's grace, all will be well"),
         ('Nyankopon aniwa', "God's eye. We took this from the words of the name, and a reader of Twi should check it"),
         ("Nyansapo, form 2", "the wisdom knot"),
         ("Odo nyera fie kwan", "love does not lose its way home"),
         ("Ohene", "the king. We took this from the words of the name, and a reader of Twi should check it"),
         ('Ohene adwa', "the king's stool"),
         ('Ohene aniwa, form 2', "the king's eyes: the king sees everything"),
         ('Ohene tuo', "the king's gun"),
         ('Okodee mmowere', "the eagle's talons"),
         ("Okuafo pa", "the good farmer"),
         ("Onyankopon ne yen ntena", "God be with us. We took this from the words of the name, and a reader of Twi should check it"),
         ("Osidan", "the builder. We took this from the words of the name, and a reader of Twi should check it"),
         ("Osram", "the moon. We took this from the words of the name, and a reader of Twi should check it"),
         ("Osram ne nsoroma", "the moon and the star, for faithfulness"),
         ("Owo Foro Adobe, form 2", "the snake climbs the raffia palm, for doing something very hard"),
         ("Pa gya", "to strike fire"),
         ("Pempamsie", "sew in readiness"),
         ("Sankofa, heart, form 2", "turn back and fetch it"),
         ("Sankofa, bird", "turn back and fetch it"),
         ("Sankofa dua", "named on the chart without a meaning, and we have not found one"),
         ('Sepow', "the executioner's knife"),
         ("Sesa woruban", "change your character"),
         ("Sunsum", "the soul"),
         ("Tabon", "the paddle, for strength and persistence"),
         ("Tamfo bebre", "the enemy will stew in his own juice"),
         ("Tumi te se kosua", "power is like an egg. We took this from the words of the name, and a reader of Twi should check it"),
         ("Tuo ne akofena", "the gun and the sword. We took this from the words of the name, and a reader of Twi should check it"),
         ("Wawa aba", "the seed of the wawa tree, for toughness"),
         ("Woforo dua pa a", "when you climb a good tree, for support"),
         ("Wo nsa da mu a", "if your hands are in the dish, for democracy"),
         ("Wuo atwedee", "the ladder of death")]
THREE = {37, 59, 60, 61, 76, 88}  # these have three lines of text under them, not two
PAGE = "https://commons.wikimedia.org/wiki/File:Gyaman_Adinkra_Symbols.jpg"


def tiles(g):
    """The gray tiles, row by row. A drawing that touches the edges of its tile hides it, so the gap is filled from the other rows."""
    gray = nd.binary_fill_holes(nd.binary_closing((g > 195) & (g < 228), iterations=2))
    found = [(s[0].start, s[1].start, s[0].stop, s[1].stop) for s in nd.find_objects(nd.label(nd.binary_opening(gray, iterations=6))[0])]
    rows = []
    for b in sorted(b for b in found if b[2] - b[0] > 100 and b[3] - b[1] > 90):
        if rows and abs(rows[-1][0][0] - b[0]) < 40:
            rows[-1].append(b)
        else:
            rows.append([b])
    full = sorted(next(r for r in rows if len(r) == 12), key=lambda b: b[1])
    for r in rows:
        top, bottom = int(np.median([b[0] for b in r])), int(np.median([b[2] for b in r]))
        r += [(top, f[1], bottom, f[3]) for f in full if not any(abs(b[1] - f[1]) < 40 for b in r)]
    return [b for r in rows for b in sorted(r, key=lambda b: b[1])]


def ink(g, box, lines):
    """What is black on a tile, ten times as large, without the text under it."""
    c = g[box[0]:box[2], box[1]:box[3]]
    dark = np.concatenate([[False], (c[:, 6:-6] < 120).any(1), [False]])
    starts = np.flatnonzero(dark[1:] & ~dark[:-1])
    c = c[:starts[-lines] - 1]
    c = np.pad(np.where(c > 205, 212, c), 10, constant_values=212)
    limit = (np.percentile(c[c < 200], 10) + 212) / 2  # one sign is gray, not black
    m = nd.zoom(nd.gaussian_filter(c, .35), 10, order=3) < limit
    spots, n = nd.label(m)
    return np.isin(spots, 1 + np.flatnonzero(nd.sum(m, spots, range(1, n + 1)) > 250))


if __name__ == "__main__":
    folder = File(sys.argv[1])
    g = np.asarray(Image.open(folder / "Gyaman Adinkra Symbols.jpg").convert("L")).astype(float)
    boxes = tiles(g)
    assert len(boxes) == len(SIGNS) == 108
    lines = []
    for i, (box, (name, meaning)) in enumerate(zip(boxes, SIGNS), 1):
        Image.fromarray(np.where(ink(g, box, 3 if i in THREE else 2), 0, 255).astype("uint8")).save(folder / f"{i:03}.png")
        lines.append(f"{i:03}.png\tAdinkra: {name}\t{meaning}\tBosomba Amosah\tCC BY-SA 4.0\t{PAGE}\n")
    (folder / "list.tsv").write_text("".join(lines), "utf-8")
    solid = np.pad(np.asarray(Image.open(folder / "Ohene aniwa.png").convert("RGBA"))[..., 3] > 127, 10)
    (HERE / "adinkra2.tsv").write_text(row("Ohene aniwa", "the king's eyes: the king sees everything", trace(solid, 1.05, .5)) + "\n", "utf-8")
    print(len(lines), "signs cut, and Ohene aniwa traced")
