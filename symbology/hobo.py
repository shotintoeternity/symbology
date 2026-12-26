"""Signs that American hobos and French beggars are said to have chalked on fences. Drawn with a round chalk line.

Hobo: after the board in the National Cryptologic Museum (photo: https://commons.wikimedia.org/wiki/File:Hobo_signs_and_symbols.jpg).
Beggar: after a chart in the New-York Tribune of September 18, 1921 (https://commons.wikimedia.org/wiki/File:Beggersignsinfrance-sept1921.jpg).
Historians doubt that hobos used them much. The numbers are places in those two pictures, y down."""
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path
from pathops import Path
from drawings import both, disc, flat, ROUND


def ring(x, y, r, ry=None):
    ry = ry or r
    return f"M{x - r} {y} A{r} {ry} 0 1 0 {x + r} {y} A{r} {ry} 0 1 0 {x - r} {y} Z "


def lines(*ls):
    return "".join("M" + " L".join(f"{x} {y}" for x, y in l) + " " for l in ls)


grid = lambda xs, ys, o: lines(*([(x, ys[0] - o), (x, ys[-1] + o)] for x in xs), *([(xs[0] - o, y), (xs[-1] + o, y)] for y in ys))
tooth = lambda x, y, w, h: f"M{x} {y} L{x + w / 2} {y - h} L{x + w} {y} Z "
ALL = [  # name, lines, dots (x, y, size)
    ("Hobo: a judge lives here", "M389 199 C372 195 364 206 365 218 C368 236 391 240 392 226 C391 214 372 212 368 224 C364 236 366 246 369 252 C376 260 388 257 387 249 C385 240 371 240 369 250 C370 264 374 276 380 281"),
    ("Hobo: good place for a hand-out", ring(601, 251, 30) + "M588 237 L614 265 M613 236 L590 266"),
    ("Hobo: the doctor won't charge", "M785 252 L841 252 M810 224 L811 280 " + ring(838, 225, 18, 17), [(838, 218, 2), (833, 228, 2), (843, 227, 2)]),
    ("Hobo: the owner is out", "M393 370 L394 387 C382 379 366 380 361 396 C360 412 382 416 395 404 L398 426"),
    ("Hobo: a kind gentleman lives here", "M567 422 L632 421 M581 421 L581 369 L619 367 L622 421"),
    ("Hobo: a kind lady lives here", ring(809, 374, 8, 11) + "M799 379 L798 362 L804 366 M815 365 L822 361 L820 379 M800 377 L782 378 M800 380 L788 388 M820 376 L832 372 M819 378 L831 381 "
     + "M806 386 C796 392 794 402 804 407 C818 412 838 411 846 406 C853 400 852 390 844 388 C832 384 818 386 806 386 Z M843 387 L853 370 M804 408 L801 419 M812 410 L812 419 M836 410 L836 419 M843 408 L847 417"),
    ("Hobo: a vicious dog", "M342 517 L415 515 L417 566 L343 569 Z M357 552 L358 536 L404 534 L405 551 M371 536 L372 554 M387 535 L387 552"),
    ("Hobo: they will give to get rid of you", "M614 545 L616 507 L554 512 L559 553 C566 549 568 541 575 543 C582 546 582 551 587 551 C592 548 596 536 602 538 Z M581 523 L639 521 L639 563 L581 565 Z"),
    ("Hobo: fresh water and a safe campsite", "M776 508 Q783 519 795 506 Q803 517 813 506 Q820 520 831 507 Q848 522 855 503 " + ring(787, 542, 10) + ring(844, 541, 10) + "M804 525 L829 558 M831 524 L801 559"),
    ("Hobo: a barking dog", "M548 676 L562 698 L574 684 L587 696 L596 676 L605 697 L617 683 L632 698 L648 673"),
    ("Hobo: the owner has a gun", "M20 84 L50 28 L80 84 Z M34 56 L10 40 L10 22 M10 32 L2 24 M10 32 L18 24 M66 56 L90 40 L90 22 M90 32 L82 24 M90 32 L98 24"),
    ("Beggar: poor welcome", ring(161, 172, 27, 26) + "M125 161 L216 161 M206 155 L217 161 L206 167 M125 184 L219 184 M209 178 L220 184 L209 190"),
    ("Beggar: danger", grid((328, 344, 361), (154, 169, 185), 9)),
    ("Beggar: beware of prison", grid((514, 536, 558, 580, 600), (138, 157, 177, 196, 216), 6)),
    ("Beggar: nothing to be had", ring(758, 165, 20, 27), [(726, 171, 3)]),
    ("Beggar: food", ring(943, 171, 27) + "M943 144 L943 198 M916 171 L970 171"),
    ("Beggar: threats will get you anything", "M1075 133 L1119 133 L1119 165 L1075 165 Z M1101 150 L1139 150 L1139 190 L1101 190 Z"),
    ("Beggar: do not threaten them", "".join(f"M{x} 351 L{x} 414 M{x - 12} 361 L{x + 12} 361 M{x - 11} 380 L{x + 11} 380 M{x - 8} 399 L{x + 8} 399 " for x in (154, 205))),
    ("Beggar: take revenge", "M352 336 L354 380 L336 416 L354 450 L374 422 L354 380"),
    ("Beggar: they might give in", "M512 392 Q550 440 590 394"),
    ("Beggar: a brutal owner", "M908 381 L974 381 L974 430 L908 430 Z", [(944, 404, 8)]),
    ("Beggar: money given here", ring(1084, 399, 11) + ring(1121, 398, 11) + ring(1158, 397, 11)),
    ("Beggar: men and dogs ready to attack", "M104 577 L232 577 L232 650 L104 654 Z M130 616 L141 632 L153 618 L164 634 L176 618 L190 634 L208 616"),
    ("Beggar: a woman alone with child or servant", tooth(284, 644, 32, 58) + tooth(331, 643, 26, 36) + tooth(370, 641, 19, 18)),
    ("Beggar: hard luck stories pay", "M490 590 L504 638 Q560 575 617 575 " + tooth(526, 655, 22, 24) + tooth(559, 656, 22, 24) + tooth(592, 655, 22, 24)),
    ("Beggar: charity given", "M717 597 L744 654 L770 572"),
    ("Beggar: insist and they will give in", ring(909, 623, 12, 18) + ring(945, 622, 13, 18)),
    ("Beggar: talk religion", "M1128 573 L1124 667 M1102 594 L1153 594"),
]


def chalk(d, dots=()):
    p = Path()
    parse_path(d, p.getPen())
    x0, y0, x1, y1 = p.bounds
    for x, y, r in dots:
        x0, y0, x1, y1 = min(x0, x - r), min(y0, y - r), max(x1, x + r), max(y1, y + r)
    z = min(700 / (y1 - y0), 840 / (x1 - x0), 9)
    by, out = (z, 0, 0, -z, -x0 * z, 360 + (y0 + y1) / 2 * z), Path()
    parse_path(d, TransformPen(out.getPen(), by))
    out.stroke(54, *ROUND, 4)
    out.convertConicsToQuads()
    return both(flat(out), *(disc(x * z + by[4], by[5] - y * z, max(r * z, 40)) for x, y, r in dots))


HOBO = [(n, "a sign chalked for other hobos, or so the stories say" if n.startswith("Hobo") else "a French beggars' sign, from a newspaper of 1921",
         lambda a=a: chalk(*a)) for n, *a in ALL]
