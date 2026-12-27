"""Download the pictures in commons-queue.tsv from Wikimedia Commons into sources/commons/pictures. Stop and start it whenever you like: it skips
what it already has.

  python symbology/fetch_commons.py
It asks for one picture at a time, in the sizes Wikimedia keeps ready, says who is asking, and waits as long as the server tells it to:
https://foundation.wikimedia.org/wiki/Policy:Wikimedia_Foundation_User-Agent_Policy"""
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
PICTURES = HERE.parent / "sources/commons/pictures"
AGENT = {"User-Agent": "Symbology/0.5 (https://github.com/shotintoeternity/symbology)"}
ORDER = ["signs", "shared", "devices", "astronomy", "more", "more-shared", "road", "road-shared"]


def main():
    PICTURES.mkdir(parents=True, exist_ok=True)
    rows = [line.split("\t") for line in (HERE / "commons-queue.tsv").read_text("utf-8").splitlines()[1:]]
    rows.sort(key=lambda r: ORDER.index(r[0]))
    todo = [r for r in rows if not (PICTURES / r[1]).exists()]
    print(len(rows), "in the queue,", len(todo), "to download", flush=True)
    again, tries = todo, 0
    while again and tries < 5:
        todo, again, tries = again, [], tries + 1
        for i, (kind, file, sign, *_, address) in enumerate(todo):
            if i % 200 == 0:
                print(time.strftime("%H:%M"), len(todo) - i, "left, now", kind, flush=True)
            while True:
                try:
                    data = urllib.request.urlopen(urllib.request.Request(address, headers=AGENT), timeout=60).read()
                    (PICTURES / file).write_bytes(data)
                    time.sleep(.5)
                except urllib.error.HTTPError as e:
                    if e.code == 429 or e.code >= 500:
                        time.sleep(int(e.headers.get("Retry-After") or 60))
                        continue
                    print("gone", e.code, sign, address, flush=True)
                except Exception as e:  # the connection dropped, or the computer slept
                    print("later:", sign, type(e).__name__, flush=True)
                    again.append(todo[i])
                    time.sleep(5)
                break
    print("done, still missing:", len(again))


if __name__ == "__main__":
    main()
