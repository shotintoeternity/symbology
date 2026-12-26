"""Trace heraldic beasts, heraldic crosses and printers' ornaments into heraldry.tsv. Needs pillow, numpy, scipy, potracer, picosvg and skia-pathops.

  heraldry.py <folder>
The folder holds:
  fox/N.jpg   page N of https://archive.org/details/completeguidetoh00foxduoft, A. C. Fox-Davies, A Complete Guide to Heraldry, 1909, from
              https://archive.org/download/completeguidetoh00foxduoft/page/nN.jpg, and fox/caps, lines of page, figure number, position and text of
              each "Fig. 123" in its djvu.xml
  plomer/N.jpg  printed page N of https://archive.org/details/englishprinterso00plom, H. R. Plomer, English Printers' Ornaments, 1924 (page/n(N+15).jpg)
  armoria/    static/charges from https://github.com/Azgaar/armoria
Both books are out of copyright in the United States, and the ornaments in the second are from the 1500s to the 1700s. The crosses are public domain (CC0),
most of them by Azgaar. Figures of the first book that aren't cut out are printed at the end."""
import hashlib
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path as File
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from drawings import HERE, outline
from munjado import trace, whole

FIGURES = """
47 Lines of Partition
48 Per fess
49 Per bend
50 Per bend sinister
51 Per pale
52 Per chevron
53 Per cross or quarterly
54 Per saltire
55 Barry
56 Barry nebuly
57 Paly
58 Bendy
59 Chevronny
60 Arms of Aymer de Valence, Earl of Pembroke
61 Arms of John de Bretagne, Earl of Richmond
62 Arms of John de Beaumont, Lord Beaumont
65 Bend
66 Bend engrailed
67 Bend invecked
68 Bend embattled
69 Bend embattled counter-embattled
70 Bend raguly
71 Bend dovetailed
72 Bend indented
73 Bend dancetté
74 Bend wavy
75 Bend nebuly
76 Bend compony
77 Bend barry
78 Bend within tressure
79 Bend lozengy
80 Bendlets
81 Bend cottised
82 Bend sinister
83 Baton sinister
84 Bendlets enhanced
85 Pale
86 Pale engrailed
87 Pale invecked
88 Pale embattled
89 Pale raguly
90 Pale dovetailed
91 Pale indented
92 Pale wavy
93 Pale nebuly
94 Pale rayonné
95 Pale per fesse counter changed
96 Pallets
97 Arms of Amaury de Montfort, Earl of Gloucester; died before 1214
98 Arms of Simon de Montfort, Earl of Leicester; died 1265
99 Fess
100 Fess engrailed
101 Fess invecked
102 Fess embattled
103 Fess embattled counter-embattled
104 Fess raguly
105 Fess dovetailed
106 Fess indented
107 Fess dancetté
108 Fess wavy
109 Fess nebuly
110 Arms of Plowden
111 Fess couped
112 Fess wreathed
113 Two Bars
114 Bars embattled
115 Bars engrailed
116 Bars invecked
117 Bars raguly
118 Bars dovetailed
119 Bars gemel
120 Arms of William de Valence, Earl of Pembroke
121 Arms of Laurence de Hastings, Earl of Pembroke
122 Arms of Edmund Grey, Earl of Kent
123 Barry, per chevron counter-changed
124 Barry-bendy
125 Paly-bendy
126 Lozengy
127 Chevron
128 Chevron engrailed
129 Chevron invecked
130 Chevron embattled
131 Chevron embattled and counter-embattled
132 Chevron indented
133 Chevron wavy
134 Chevron nebuly
135 Chevron raguly
136 Chevron dovetailed
137 Chevron doubly cottised
138 Chevron quarterly
139 Achievement of Rodolph Ladeveze Adlercron
140 Chevronels
141 Chevronels braced
142 Chevron rompu
143 Pile
144 Pile engrailed
145 Pile invecked
146 Pile embattled
147 Pile indented
148 Pile wavy
149 Pile nebuly
150 Pile raguly
151 Pile dovetailed
152 Three piles, two in chief and one in base
153 Shakefork
154 Ecclesiastical pallium
155 Cross
156 Cross engrailed
157 Cross invecked
158 Cross embattled
159 Cross indented
160 Cross raguly
161 Cross dovetailed
162 Passion Cross
163 Cross Calvary
164 Crucifix
165 Cross couped
166 Cross botonny
167 Cross flory
168 Cross fleuretté
169 Cross moline
170 Cross potent
171 Cross patée
172 Cross patonce
173 Cross crosslet
174 Cross parted and fretty
175 Cross patée quadrate
176 Cross quarter-pierced
177 Cross Tau
178 Maltese Cross
179 Patriarchal Cross
180 Cross crosslet fitched
181 Cross patée fitched
182 Cross patée fitched at foot
183 Crusilly
184 Saltire
185 Saltire engrailed
186 Saltire invecked
187 Saltire embattled
188 Saltire indented
189 Saltire wavy
190 Saltire nebuly
191 Saltire raguly
192 Saltire dovetailed
193 Saltire parted and fretty
194 Chief
195 Chief engrailed
196 Chief invecked
197 Chief embattled
198 Chief indented
199 Chief dancetté
200 Chief wavy
201 Chief nebuly
202 Chief raguly
203 Chief dovetailed
204 Arms of Peter de Dreux, Earl of Richmond
205 Arms of De Vere, Earls of Oxford
206 Canton
207 Chequy
208 Gyronny
209 Arms of Roger Mortimer, Earl of March and Ulster, died 1398
210 Bordure
211 Bordure engrailed
212 Bordure invecked
213 Bordure embattled
214 Bordure indented
215 Bordure wavy
216 Bordure nebuly
217 Bordure dovetailed
218 Bordure potenté
219 Bordure per pale
220 Bordure quarterly
221 Bordure gyronny
222 Bordure tierced in pairle
223 Bordure compony
224 Bordure counter compony
225 Bordure chequy
226 Orle
227 Inescutcheon within a bordure
228 Tressure flory and counter-flory
229 Achievement of Archibald Kennedy, Marquess of Ailsa
230 Lozenge
231 Fusil
232 Mascle
233 Rustre
234 Arms of Roger de Quincy, Earl of Winchester
235 Arms of Seiher de Quincy, Earl of Winchester
236 Arms of Louis de Bruges, Earl of Winchester
237 Arms of Hubert de Burgh, Earl of Kent
238 Fret
239 Fretty
240 Arms of John Fitz Alan, Earl of Arundel
241 Flaunches
242 Fountain
243 Arms of Stourton
244 Annulet
245 Label
246 Arms of Hugh Courtenay, Earl of Devon
247 Billet
248 Billetté
250 Armorial bearings of Robert Berry, Esq
251 Arms of the Royal Burgh of Inverness
252 Arms of Marylebone
253 Savage's head
254 Blackamoor's head
255 Saracen's head
256 Woman's head and bust
257 Dexter hand
258 Sinister hand
259 Hand in benediction
260 Cubit arm
261 Arm couped at the elbow
262 Arm embowed
263 Arm embowed to the dexter
264 Arm embowed fesseways
265 Arm embowed the upper part in fesse
266 Two arms counter-embowed
267 Two arms counter-embowed and interlaced
268 Cubit arm habited
269 Arm embowed in armour
270 Cubit arm in armour, the hand in a gauntlet
275 Arms of Strange and Talbot
277 Lion rampant regardant on a shield
278 Lion passant guardant on a shield
279 Lion rampant on a shield
280 Lion rampant and lion statant guardant, together
281 Three lions: statant, passant guardant and passant regardant
282 Lion rampant on a shield, form 2
283 Lion rampant on a shield, form 3
284 Lion rampant, form 4
285 Lion rampant guardant
286 Lion rampant regardant
287 Lion rampant double queued
288 Lion rampant queue-fourché
289 Lion rampant, tail nowed
290 Lion rampant, tail elevated and turned over its head
291 Lion rampant, with two heads
292 Tricorporate lion
293 Lion coward
294 Achievement of Alexander Charles Richards Maitland
295 Two lions rampant combatant
296 Lion passant
297 Lion passant guardant, form 2
298 Lion passant regardant
299 Lion passant guardant, its tail a castle
300 Lion statant
301 Lion statant tail extended
302 Lion statant guardant
303 Lion salient
304 Lion sejant
305 Lion sejant guardant
306 Lion sejant regardant
307 Lion sejant erect
308 Lion sejant guardant erect
309 Lion sejant regardant erect
310 Arms of Sebastian Schärtlin von Burtenbach
311 Lion couchant
312 Lion dormant
313 Winged lion
314 Sea lion
315 Man-Lion
316 Arms of Richard of Conisburgh, Earl of Cambridge
317 Arms of Bohemia
318 Demi-lion rampant
319 Demi-lion passant
320 Lion's head couped
321 Lion's face
322 Heraldic tyger rampant
323 Heraldic tyger passant
324 Bengal tiger passant
325 Bengal tiger rampant
326 Leopard passant
327 Leopard passant guardant
328 Leopard rampant
329 Leopard's head erased
330 Leopard's head erased and affronté
331 Leopard's face
332 Leopard's face jessant-de-lis
333 Arms of Styria
334 Cat-a-mountain sejant guardant
335 Cat-a-mountain sejant guardant erect
336 Cat-a-mountain passant guardant
337 Wolf rampant
338 Wolf salient
339 Wolf courant
340 Wolf passant
341 Wolf statant
342 Lynx coward
343 Fox passant
344 Fox sejant
345 Fox's mask
346 Bear rampant
347 Bear passant
348 Bear statant
349 Bear sejant erect
350 Bear's head couped
351 Bear's head couped close
352 Bear's head erased and muzzled
353 Boar rampant
354 Boar passant
355 Boar statant
356 Boar's head erased, English form
357 Boar's head couped
358 Boar's head erased, Scottish form
359 Chevalier on horseback
360 Horse rampant
361 Horse courant
362 Horse passant
363 Horse-shoe
364 Sea-horse
365 Pegasus rampant
366 Pegasus passant
367 Arms of Herr von Frouberg
368 Talbot passant
369 Talbot statant
370 Talbot rampant
371 Talbot sejant
372 Greyhound passant
373 Greyhound courant
374 Sea-dog
375 Bull rampant
376 Bull passant
377 Bull's head caboshed
378 Arms of John Henry Metcalfe
379 Stag lodged
380 Stag trippant
381 Stag courant
382 Stag springing
383 Stag at gaze
384 Stag statant
385 Stag's head caboshed
386 Stag's head erased
387 Buck's head couped
388 Hind
389 Reindeer
390 Winged stag rampant
391 Heraldic antelope statant
392 Heraldic antelope rampant
393 Heraldic antelope passant
394 Achievement of Marindin
395 Ram statant
396 Ram rampant
397 Sheep passant
398 Paschal lamb
399 Fleece
400 Ram's head caboshed
401 Goat passant
402 Goat rampant
403 Goat salient
404 Elephant and castle
405 Hare salient
406 Coney
407 Squirrel
408 Ape collared and chained
409 Brock
410 Otter
411 Urcheon
412 Arms of the town of Biberach
413 Bat
414 Unicorn rampant
415 Unicorn passant
416 Unicorn statant
417 Unicorn rampant on a shield
418 Gryphon segreant
419 Gryphon passant
420 Gryphon statant
421 Gryphon's head erased
422 Seal of the town of Schweidnitz, with a griffin
423 Male gryphon
424 Dragon rampant
425 Dragon passant
426 Dragon statant
427 German dragon
428 Wyvern
429 Wyvern with wings displayed
430 Wyvern erect
431 Cockatrice
432 Camelopard
433 Merman
434 Mermaid
435 Sphinx
436 Centaur
437 Salamander
438 Enfield
439 Opinicus
443 Arms of the Duke of Calabria
444 Eagle of Tyrol
445 Arms of the Prussian province of Brandenburg
446 Eagle close
447 Eagle rising, wings elevated and addorsed
448 Eagle rising, wings addorsed and inverted
449 Eagle rising, wings displayed and inverted
450 Eagle rising, wings elevated and displayed
451 Eagle displayed
452 Eagle displayed with wings inverted
453 Arms of Ralph de Monthermer, Earl of Gloucester and Hereford
454 Arms of Piers de Gaveston, Earl of Cornwall
455 Double-headed eagle displayed
456 Napoleonic Eagle
457 Eagle's head couped
458 Pair of wings conjoined in leure
459 Eagle's leg erased à la quise
460 Phoenix
461 Falcon
462 Pelican in her piety
463 Ostrich
464 Dove
465 Martlet
466 Martlet volant
467 Swan
468 Cock
469 Peacock in his pride
470 Crane in its vigilance
471 Stork holding in its beak a snake
472 Heron
473 Raven
474 Raven, rook or crow on a shield
475 Owl
476 Popinjay
477 Moorcock
478 Shield for Peace of Edward the Black Prince
479 Dolphin naiant
480 Dolphin hauriant
481 Arms of the Count of Dälffin
482 Whelk shell
483 Serpent nowed
484 Arms of the Visconti, Dukes of Milan
485 Bee volant
486 Oak-tree eradicated
487 Trefoil
488 Quatrefoil
489 Cinquefoil
490 Arms from the seal of Robert Fitz-Pernell, Earl of Leicester, died 1206
491 Rose
492 Rose slipped and leaved
493 Thistle
494 Fleur-de-lis
495 Pomegranate
496 Acorn slipped and leaved
497 Garb
498 Anchor
499 Castle
500 Tower
501 Tower triple-towered
502 Pheon
503 Broad arrow
504 Battle-axe
505 Caltrap
506 Portcullis
507 Beacon
508 Grenade
509 Scaling ladder
510 Lance or javelin
511 Tilting-spear
512 Arms of William Shakespeare
513 Spur
514 Winged spur
515 Sword
516 Scymitar
517 Seax
518 Church-bell
519 Hawk's bell
520 Oval buckle
521 Circular buckle
522 Square buckle
523 Lozenge-shaped buckle
524 Chess-rook
525 Crescent
526 Increscent
527 Decrescent
528 Crosier, or pastoral staff
529 Palmer's staff
530 Shuttle
531 Woolpack
532 Escarbuncle
533 Fasces
534 Fetterlock
535 Fleam
536 Clarion
537 Bugle-horn
538 Bugle-horn stringed
539 Maunch
540 Gauntlet
541 Morion
542 Mill-rind
543 Lymphad, sail furled
544 Rainbow
545 Estoile
546 Mullet
547 Mullet pierced
548 Mullet of six points
549 Mullet of eight points
550 Sun in splendour
551 Water-bouget
552 Arms of Henry Bourchier, Earl of Essex
553 Escallop
554 Arms of Hammersmith
555 Arms of the Great Central Railway
556 Catherine wheel
557 Staple
558 Hawk's lure
559 Fylfot
1001 Badge of Edward IV, a rose with the rays of the sun
1002 Badge of Henry VIII and Catharine of Aragon
1003 Badge of Richard I, a star and crescent
1004 Badge of Henry VII, the sunburst
1005 Badge of Henry VII, the crowned portcullis
1006 Broom with its pods, a badge
1007 Cinquefoil in a ring
1008 Winged lion passant
1009 Lion with a tail like an arrow
1010 Winged locomotive, crest of the Great Central Railway
1011 Two hammers over a tower, crest of Hammersmith
1012 Two lions on a divided shield
1013 Lion statant guardant on a shield
1014 Virgin and Child, crest of Marylebone
"""
# Figures whose caption the text recognition missed, by page and top left corner
MISSED = {(127, 1611, 348): 57, (142, 2065, 137): 81, (146, 2056, 1075): 100, (147, 2537, 338): 108, (147, 2533, 1924): 110, (148, 1169, 271): 111, (153, 837, 236): 139, (157, 1153, 1977): 160, (160, 1611, 987): 168, (161, 805, 378): 173, (161, 2585, 1174): 180, (165, 1265, 1918): 205, (168, 2002, 236): 209, (171, 1135, 391): 220, (171, 2053, 1970): 225, (172, 2479, 188): 227, (173, 1587, 277): 228, (184, 1669, 1901): 242, (184, 2743, 191): 243, (187, 1238, 240): 245, (194, 369, 906): 1014, (194, 1453, 547): 252, (210, 2294, 387): 275, (211, 972, 227): 277, (213, 1068, 355): 278, (213, 804, 1403): 279, (214, 513, 1497): 282, (214, 561, 240): 283, (216, 854, 1335): 294, (224, 1247, 794): 317, (248, 1260, 1309): 394, (259, 755, 273): 417, (260, 1040, 476): 422, (274, 551, 1312): 443, (274, 2228, 196): 444, (275, 555, 185): 445, (291, 926, 249): 478, (295, 2143, 1755): 481, (328, 2310, 2019): 512, (345, 1406, 405): 554, (345, 1206, 1671): 555, (531, 649, 763): 1001, (531, 1735, 1856): 1002, (531, 3023, 219): 1003, (531, 3074, 837): 1004, (531, 3031, 1218): 1005, (531, 637, 215): 1006, (311, 1228, 223): 1007, (212, 636, 284): 1008, (212, 2694, 1596): 1009, (345, 633, 1694): 1010, (345, 724, 544): 1011, (213, 2383, 2042): 1012, (213, 2400, 876): 1013,
          (203, 605, 1888): 261, (228, 2721, 1886): 325, (236, 2697, 299): 355, (237, 949, 267): 358, (250, 2678, 1926): 404, (251, 1498, 1909): 407,
          (253, 746, 253): 411, (254, 825, 1904): 413, (266, 891, 1844): 431, (270, 2154, 168): 439, (276, 523, 1946): 449, (276, 1727, 1864): 452,
          (277, 887, 198): 456, (278, 798, 1932): 457, (282, 788, 1900): 461, (283, 1315, 219): 462, (284, 1299, 1944): 463, (288, 2052, 204): 471,
          (305, 1727, 228): 486, (312, 2245, 219): 492, (320, 1177, 1941): 496, (328, 1015, 291): 509, (329, 1568, 1089): 514, (329, 1570, 309): 513,
          (331, 845, 340): 520, (335, 1153, 1917): 529, (344, 620, 1946): 551, (344, 1945, 1939): 553}
WORDS = {"Savage": "a wild man with a wreath of leaves", "Blackamoor": "a Black man. The old name is offensive today", "Saracen": "an old European name for Arabs and Muslims, offensive today", "Arms of": "the arms of one family or place, from history", "engrailed": "edge of scallops, points out", "invecked": "edge of scallops, points in", "embattled": "edge like a castle wall", "indented": "edge of small teeth", "dancett\u00e9": "edge of large teeth", "wavy": "edge of waves", "nebuly": "edge of clouds", "raguly": "edge like a lopped branch", "dovetailed": "edge of dovetail joints", "potent\u00e9": "edge of T shapes", "rayonn\u00e9": "edge of flames", "Fylfot": "a cross with bent arms, in English heraldry since the Middle Ages", "rampant": "rearing up", "segreant": "rearing up", "passant": "walking", "statant": "standing", "sejant": "sitting", "couchant": "lying down", "dormant": "asleep",
         "salient": "leaping", "courant": "running", "trippant": "walking", "springing": "leaping", "lodged": "lying down", "guardant": "face toward us",
         "at gaze": "face toward us", "regardant": "looking back", "displayed": "wings spread", "couped": "cut off clean", "erased": "torn off", "caboshed": "face only",
         "coward": "tail between its legs", "queue-fourch\u00e9": "with a forked tail", "double queued": "with two tails", "nowed": "knotted", "embowed": "bent",
         "habited": "sleeved", "naiant": "swimming", "hauriant": "upright", "volant": "flying", "eradicated": "with its roots", "slipped": "with a stem", "close": "wings folded",
         "in her piety": "feeding her young with her blood", "in his pride": "tail spread", "in its vigilance": "holding a stone, so that it wakes if it nods off",
         "Tricorporate": "three bodies, one head", "jessant-de-lis": "with a fleur-de-lis through it", "Urcheon": "a hedgehog", "Brock": "a badger", "Coney": "a rabbit",
         "Camelopard": "a giraffe", "Talbot": "a hunting hound", "Popinjay": "a parrot", "Garb": "a sheaf of wheat", "Pheon": "an arrowhead", "Martlet": "a swallow without feet",
         "Seax": "a notched sword", "Lymphad": "a galley", "Maunch": "a lady's sleeve", "Fleam": "a surgeon's lancet", "Water-bouget": "two water skins on a yoke",
         "Mill-rind": "the iron center of a millstone", "Morion": "a helmet", "Escallop": "a scallop shell", "Estoile": "a star with wavy rays", "Mullet": "a star, or a spur's wheel",
         "Fetterlock": "a shackle", "Clarion": "a wind instrument", "Enfield": "part fox, part eagle, part wolf", "Opinicus": "part gryphon, part lion",
         "Cockatrice": "part cock, part dragon", "Wyvern": "a dragon with two legs", "Gryphon": "part eagle, part lion", "tyger": "a beast of legend", "Cat-a-mountain": "a wildcat",
         "Portcullis": "a castle gate", "Caltrap": "a spiked trap for horses", "Escarbuncle": "a shield boss with rays", "Increscent": "a moon that opens to the left",
         "Decrescent": "a moon that opens to the right", "Man-Lion": "a lion with a man's face"}
CROSSES = """Arrowed Avellane Biparted Bottony Burgundy Calvary Carolingian Celtic Cercelee Clechy Double Erminee Fitchy Fleury Formee Fourchy Jerusalem
Maltese Moline Occitan Patonce Pattee PatteeAlisee Pommy Potent Santiago Tau Templar Voided""".split()
PIECES = {"211e": "boy with garlands", "215a": "strapwork panel", "215b": "Virgin and Child in a wreath", "217a": "arabesque diamond with a star", "217b": "arabesque diamond", "217c": "arabesque bracket",
          "217d": "arabesque pendant", "217e": "arabesque with a woven star", "217f": "arabesque roundel", "219a": "arabesque square", "219b": "arabesque shield",
          "219d": "steps of vine", "219e": "arabesque triangle", "221a": "flowers, birds and children", "221b": "cartouche with a phoenix", "221c": "wreath with a mask", "221d": "monument with children",
          "221e": "eagle", "227b": "fountain with plumes", "227c": "fruit and ribbon", "227d": "figure in a scrolled frame", "229c": "tile with a flower", "229d": "small flowers",
          "229e": "three acorns", "229f": "steps of acorns", "231b": "scrolls with roses", "231c": "scrolls with leaves", "231d": "band of flowers", "231e": "fleur-de-lis with garlands",
          "233c": "arabesque quatrefoil"}


SHIELDS = {139, 251, 275, 277, 278, 279, 282, 283, 294, 317, 394, 417, 422, 443, 444, 445, 478, 481, 512, *range(1001, 1015), 280, 281, 367, 378, 474, 490}
BARE = r"Shakefork|pallium|Passion|Calvary|Crucifix|couped|botonny|flory|moline|potent$|pat[\u00e9e]e|patonce|Tau|Maltese|Patriarchal"


def ink(file):
    """The page with its paper made white: 1 is paper, 0 is ink."""
    g = np.asarray(Image.open(file).convert("L")).astype("float32")
    paper = nd.zoom(nd.maximum_filter(nd.zoom(g, 1 / 8, order=1), 15), 8, order=1)
    b = np.full(g.shape, 255., "float32")
    h, w = min(b.shape[0], paper.shape[0]), min(b.shape[1], paper.shape[1])
    b[:h, :w] = np.maximum(paper[:h, :w], 60)
    return np.clip(g / b, 0, 1)


def figures(folder, whole_shield):
    """The inside of each shield, by figure number, or all of it for those in whole_shield."""
    captions, got = {}, {}
    for line in (folder / "caps").read_text("utf-8").splitlines():
        page, number, box, _ = line.split("\t")
        x, _, _, y = map(int, box.split(","))
        captions.setdefault(int(page), []).append((int(number), x, y))
    for page in {p for p, _, _ in MISSED}:
        captions.setdefault(page, [])
    for page, near in sorted(captions.items()):
        g = ink(folder / f"{page}.jpg")
        L, _ = nd.label(g < .62, np.ones((3, 3)))
        for k, s in enumerate(nd.find_objects(L), 1):
            y, x = s
            known = MISSED.get((page, y.start, x.start))
            if not known and not (400 < x.stop - x.start < 800 and 480 < y.stop - y.start < 1000 and x.start > 5):
                continue
            inside = nd.binary_fill_holes(L[s] == k)
            if not known and inside.mean() < .6:
                continue
            c = [(abs(a + 250 - (x.start + x.stop) / 2) + abs(b - y.stop - 40) * 2, n) for n, a, b in near
                 if y.stop - 80 < b < y.stop + 260 and x.start - 160 < a < x.stop]
            away, number = (0, known) if known else min(c, default=(0, None))
            if number is None or number in got and got[number][0] <= away:
                continue
            got[number] = away, np.where(nd.binary_dilation(np.pad(inside, 4), iterations=3), np.pad(g[s], 4, constant_values=1.), 1.) \
                if number in whole_shield else np.where(nd.binary_erosion(np.pad(inside, 2), iterations=19)[2:-2, 2:-2], g[s], 1.)
    return {n: im for n, (_, im) in got.items()}


def pieces(folder):
    """Each ornament on a page, by page and letter."""
    for file in sorted(folder.glob("*.jpg")):
        g = ink(file)
        L, _ = nd.label(nd.binary_dilation(g < .6, iterations=14))
        i = 0
        for k, s in enumerate(nd.find_objects(L), 1):
            if min(s[0].stop - s[0].start, s[1].stop - s[1].start) < 220 or s[1].start < 4:
                continue
            i += 1
            yield file.stem + chr(96 + i), np.where(L[s] == k, g[s], 1.)


def glyph(g, limit, together, high=960):
    im = Image.fromarray((g * 255).astype("uint8"))
    im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
    m = nd.gaussian_filter(np.asarray(im) / 255., 1.) < limit
    L, n = nd.label(m)
    size = nd.sum(m, L, range(1, n + 1))
    m = np.isin(L, 1 + np.where(size >= 60)[0])
    if together:  # only what is near the largest part, not specks at the edge of the shield
        m &= np.isin(L, np.unique(L[nd.binary_dilation(L == 1 + size.argmax(), iterations=30)]))
    return fit(trace(np.pad(m, 12), 1., .45), high, -1)


def fit(p, high, up):
    x0, y0, x1, y1 = p.bounds
    z = min(high / (y1 - y0), 1500 / (x1 - x0))
    return round((x1 - x0) * z + 80), whole(outline(p, (z, 0, 0, up * z, 40 - x0 * z, 350 - up * (y0 + y1) / 2 * z)))



def crosses(folder):
    rows = []
    from picosvg.svg import SVG
    from pathops import Path
    from fontTools.svgLib.path import parse_path
    for name in CROSSES:
        text = (folder / "armoria" / f"cross{name}.svg").read_text("utf-8")
        assert "publicdomain/zero" in text, name
        text = re.sub(r"<metadata.*?/>|<metadata.*?</metadata>", "", text, flags=re.S)
        text = re.sub(r"(<svg[^>]*>)", r'\1<g transform="scale(16)">', text, count=1).replace("</svg>", "</g></svg>")
        p = Path()
        for shape in SVG.fromstring(re.sub(r'viewBox="[^"]*"', 'viewBox="0 0 4000 4000"', re.sub(r' stroke="[^"]*"', "", text))).topicosvg().shapes():
            parse_path(shape.as_path().d, p.getPen(glyphSet=None))
        words = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", name).lower().replace("alisee", "alis\u00e9e")  + ", solid"
        rows.append((f"Heraldry: Cross {words[0].upper() + words[1:] if name in ('Burgundy', 'Calvary', 'Carolingian', 'Celtic', 'Jerusalem', 'Maltese', 'Occitan', 'Santiago', 'Templar') else words}",
                     "a cross on shields", *fit(p, 800, -1)))
    return rows


def charge(g, shield):
    """Tracing takes a while, so what is done is kept in a folder named traced."""
    return kept(g, .55, not shield and (g < .55).mean() < .3, 960)


def piece(g, together):
    return kept(g, .58, together, 1100)


def kept(g, *how):
    file = File(sys.argv[1], "traced", hashlib.sha1(g.tobytes() + repr(how).encode()).hexdigest())
    if not file.exists():
        width, shape = glyph(g, *how)
        file.write_text(f"{width}\t{shape}")
    width, shape = file.read_text().split("\t")
    return int(width), shape


if __name__ == "__main__":
    folder, rows = File(sys.argv[1]), []
    (folder / "traced").mkdir(exist_ok=True)
    named = [(int(n), name) for n, name in (line.split(" ", 1) for line in FIGURES.strip().splitlines())]
    # a line, an edge or a coat of arms means nothing without its shield
    shields = {n for n, name in named if (n < 253 or name.startswith("Arms") or n in SHIELDS) and (n in MISSED.values() and n not in (168, 173, 180) or not re.search(BARE, name))}
    got = figures(folder / "fox", shields)
    print("not cut out:", [n for n, _ in named if n not in got])
    named = [(n, name) for n, name in named if n in got]
    cut = dict(pieces(folder / "plomer"))
    with ProcessPoolExecutor() as pool:
        drawn = list(pool.map(charge, [got[n] for n, _ in named], [n in shields for n, _ in named]))
        printed = list(pool.map(piece, [cut[key] for key in PIECES], [key == "233c" for key in PIECES]))
    for (number, name), done in zip(named, drawn):
        said = [say for word, say in WORDS.items() if re.search(rf"\b{word}\b", name, re.I)]
        rows.append((f"Heraldry: {name}", "a charge on shields" + ("".join(f", {s}" for s in said)), *done))
    rows += crosses(folder)
    for name, done in zip(PIECES.values(), printed):
        rows.append((f"Printer: {name}", "an English printers' ornament of the 1500s to 1700s", *done))
    (HERE / "heraldry.tsv").write_text("".join("\t".join(map(str, r)) + "\n" for r in rows), "utf-8")
    print(len(rows), "symbols;", sum(len(r[3]) for r in rows) // 1000, "KB")
