"""Trace the AIGA and US Department of Transportation signs (1974 and 1979, public domain) into transport.tsv. Needs pillow, numpy, potracer
and skia-pathops.

  transport.py <folder with the 1280 pixel pictures of commons.wikimedia.org/wiki/Category:AIGA_symbol_signs>
The Red Cross asked people not to use the first aid cross, and the sign of the Red Cross is protected by law in many countries. It is here as a record."""
import sys
from pathlib import Path as File
import numpy as np
from PIL import Image
from drawings import HERE, outline
from munjado import trace, whole

SIGNS = """air transportation=20 airtransportation|information=AIGA information|barber shop=Aiga BarberShop|beauty salon=Aiga BeautySalon
barber shop and beauty salon=Aiga BarberShop-BeautySalon|arriving flights=Aiga arrivingflights|departing flights=Aiga departingflights
baggage check-in=Aiga baggage check in|baggage lockers=Aiga baggagelockers|bar=Aiga bar|bus=Aiga bus|car rental=Aiga carrental|cashier=Aiga cashier
coat check=Aiga coatcheck|coffee shop=Aiga coffeeshop|currency exchange=Aiga currencyexchange|customs=Aiga customs|drinking fountain=Aiga drinkingfountain
elevator=Aiga elevator|escalator=Aiga escalator|escalator down=Aiga escalator down|escalator up=Aiga escalator up|exit=Aiga exit
fire extinguisher=Aiga fire extinguisher|ground transportation=Aiga groundtransportation|heliport=Aiga heliport|hotel information=Aiga hotelinformation
immigration=Aiga immigration|litter disposal=Aiga litterdisposal|lost and found=Aiga lostandfound|mail=Aiga mail|no dogs=Aiga nodogs|no entry=Aiga noentry
no parking=Aiga noparking|no smoking=Aiga nosmoking|nursery=Aiga nursery|parking=Aiga parking|rail transportation=Aiga railtransportation 25
restaurant=Aiga restaurant|shops=Aiga shops|stairs=Aiga stairs|taxi=Aiga taxi|telephone=Aiga telephone|ticket purchase=Aiga ticketpurchase
men's toilet=Aiga toiletsq men|waiting room=Aiga waitingroom|water transportation=Aiga watertransportation|smoking=Smoking AIGA symbol|toilets=Toilets unisex
first aid=Aiga firstaid|arrow left=Aiga leftarrow|arrow down=Aiga downarrow|arrow left and down=Aiga leftanddownarrow|arrow forward and left=Aiga forwardandleftarrow
arrow forward and right=Aiga forwardandrightarrow"""

if __name__ == "__main__":
    rows = []
    for item in SIGNS.replace("\n", "|").split("|"):
        name, file = item.split("=")
        im = Image.open(File(sys.argv[1], file + ".png")).convert("RGBA")
        im = Image.alpha_composite(Image.new("RGBA", im.size, "white"), im).convert("L")
        p = trace(np.pad(np.asarray(im) < 128, 4), 1.0, .3)
        x0, y0, x1, y1 = p.bounds
        z = 860 / max(y1 - y0, (x1 - x0) * .8)
        rows.append(f"Sign: {name}\ta public transport sign by AIGA and the US Department of Transportation\t{round((x1 - x0) * z + 100)}\t"
                    + whole(outline(p, (z, 0, 0, -z, 50 - x0 * z, 330 + (y0 + y1) / 2 * z))))
    # the first 49 have published codes in the middle of the set, so later ones go in a list at its end
    (HERE / "transport.tsv").write_text("\n".join(rows[:49]) + "\n", "utf-8")
    (HERE / "transport2.tsv").write_text("\n".join(rows[49:]) + "\n", "utf-8")
    print(len(rows), "signs")
