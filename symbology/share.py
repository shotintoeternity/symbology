"""Write the page of every glyph in two forms that need no installed font. Run it after browse.py.

  dist/symbology/symbology-every-glyph.html  one file with the whole font inside it, to send to someone
  dist/symbology/site/                       the website, on the branch gh-pages. A browser only fetches the fonts it has to show

The fonts are packed as WOFF2, which takes a few minutes the first time."""
import base64, json, pathlib, re, shutil
from concurrent.futures import ProcessPoolExecutor
from fontTools.ttLib import TTFont

HERE = pathlib.Path(__file__).resolve().parent
OUT, PAGE = HERE.parent / "dist/symbology", HERE.parent / "fonts/browse.html"
PACKED = OUT / "woff2"


def pack(file):
    font, small = OUT / file, PACKED / f"{pathlib.Path(file).stem}.woff2"
    if not small.exists() or small.stat().st_mtime < font.stat().st_mtime:
        f = TTFont(font, lazy=True)
        f.flavor = "woff2"
        f.save(small)
    return small.read_bytes()


# Each font waits in the page as text. The browser gets an address for each one, and only unpacks those it needs to show.
START = """<script>
{const s=document.createElement("style"),url={}
for(const e of document.querySelectorAll("script[data-font]")){const t=atob(e.textContent),b=new Uint8Array(t.length);for(let i=0;i<t.length;i++)b[i]=t.charCodeAt(i)
 url[e.dataset.font]=URL.createObjectURL(new Blob([b],{type:"font/woff2"}));e.remove()}
s.textContent=RULES.replace(/url\\("([^"]+)"\\)/g,(_,f)=>`url("${url[f]}")`);document.head.append(s)}
</script>
"""

if __name__ == "__main__":
    PACKED.mkdir(exist_ok=True)
    css = (OUT / "symbology.css").read_text("utf-8")
    files = sorted(set(re.findall(r'url\("([^"]+)"\)', css)), key=lambda f: -(OUT / f).stat().st_size)
    with ProcessPoolExecutor(8) as pool:
        fonts = dict(zip(files, pool.map(pack, files)))
    page = PAGE.read_text("utf-8")
    page = re.sub(r"@font-face\{[^}]*\}\n?", "", page)
    page = page.replace("Install Symbology.ttc, then open this page in Chrome.", "Try a current version of Chrome.")
    notice = (OUT / "LICENSE.txt").read_text("utf-8").replace("--", "- -")
    head, tail = page.split("<script>\n", 1)
    data = "".join(f'<script type="text/plain" data-font="{f}">{base64.b64encode(b).decode()}</script>\n' for f, b in fonts.items())
    out = OUT / "symbology-every-glyph.html"
    out.write_text(f"{head}{data}{START.replace('RULES', json.dumps(css))}<script>\n{tail}\n<!--\n{notice}\n-->\n", "utf-8")
    print(f"{out}: {out.stat().st_size / 1e6:.0f} MB, {len(fonts)} fonts inside")

    site = OUT / "site"
    shutil.rmtree(site, ignore_errors=True)
    (site / "fonts").mkdir(parents=True)
    for f in files:
        shutil.copy(PACKED / f"{pathlib.Path(f).stem}.woff2", site / "fonts")
    shutil.copy(HERE.parent / "fonts/LICENSE.txt", site)
    (site / ".nojekyll").touch()  # the files are ready as they are
    rules = re.sub(r'url\("([^"]+)\.[ot]tf"\)', r'url("fonts/\1.woff2")', css)
    about = '<p><a href="https://github.com/shotintoeternity/symbology" style="color:inherit">About Symbology, and the font to download</a></p>'
    web = page.replace("<style>\n", "<style>\n" + rules, 1).replace("<h1>Symbology</h1>", "<h1>Symbology</h1>" + about, 1)
    web = web.replace('<meta name="viewport"', '<meta name="description" content="One font for every sign humans have used to communicate. See every glyph.">\n<meta name="viewport"', 1)
    (site / "index.html").write_text(web, "utf-8")
    print(f"{site}: {sum(f.stat().st_size for f in site.rglob('*') if f.is_file()) / 1e6:.0f} MB")
