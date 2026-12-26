"""Write seal.tsv: modern Chinese characters and the seal character for each. build.py uses it for the styles Chinese Seal and Bird.

  seal.py <SealCharacters.txt> <SealVariants.txt> <Unihan_Variants.txt>
The first two are from OpenCC (Apache 2.0, github.com/BYVoid/OpenCC, data/dictionary, commit 342cfd2). They follow Unicode's own links
and add reviewed old spellings, such as 秊 for 年. The third, from unicode.org, gives simplified characters."""
import sys
from pathlib import Path

seals, better, found = {}, {}, {}
for row in open(sys.argv[1], encoding="utf-8"):
    if row.startswith("# @reverse-prefer:"):
        a, b = row.split()[2:4]
        better.update({b: a} if ord(a) >= 0x3D000 else {a: b})
    elif row[0] != "#" and "\t" in row:
        seal, modern = row.rstrip("\n").split("\t")
        for m in modern.split(" "):
            seals.setdefault(m, seal)
seals.update({m: s for m, s in better.items() if ord(s) >= 0x3D000 and m in seals})
found.update(seals)
direct = len(found)
for row in open(sys.argv[2], encoding="utf-8"):
    if row[0] != "#" and "\t" in row:
        modern, old = row.rstrip("\n").split("\t")
        if old.split(" ")[0] in seals:
            found.setdefault(modern, seals[old.split(" ")[0]])
close = len(found)
for modern, old in ("春萅", "黄黃"):  # ours
    found.setdefault(modern, seals[old])
for row in open(sys.argv[3], encoding="utf-8"):
    p = row.split()
    if len(p) > 2 and p[1] == "kTraditionalVariant":  # only when it stands for a single traditional character
        c, old = chr(int(p[0][2:], 16)), [chr(int(x[2:], 16)) for x in p[2:]]
        if c not in found and len(old) == 1 and old[0] in found:
            found[c] = found[old[0]]
Path(__file__).with_name("seal.tsv").write_text("".join(f"{ord(c):04X}\t{ord(s):X}\n" for c, s in sorted(found.items())), "utf-8")
print(f"{direct} linked by Unicode, {close - direct} by an old spelling, {len(found) - close} simplified")
