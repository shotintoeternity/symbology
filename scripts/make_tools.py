"""Build the command-line checker (dist/cli) and the browser extension (dist/extension-chrome, dist/extension-firefox).
Run scripts/build_web.py and scripts/make_check_page.py first."""
import json
import re
import shutil
import sys
import zipfile
from build import ROOT

VERSION = "0.1.4"
LICENSES = {"LICENSE": "LICENSE", "sources/extra/licenses/Unicode.txt": "LICENSE-UNICODE"}  # the code, and the character data inside it
D, X = ROOT / "dist", ROOT / "extension"
read = lambda p: (ROOT / p).read_text("utf-8")
units = lambda c: [int.from_bytes(b, "big") for b in re.findall(rb"(?s)..", c.encode("utf-16-be"))]


def cli():
    out = D / "cli"
    out.mkdir(exist_ok=True)
    wrap = lambda src: "(() => { const module = { exports: {} };\n" + src + "\nreturn module.exports; })()"
    text = "\n".join([
        "#!/usr/bin/env node", "// Built by scripts/make_tools.py. Needs Node 18 or newer and nothing else. It never uses the network.",
        "// Copyright (c) 2026 the Lookalike authors. SPDX-License-Identifier: MIT. The character data in it is made from Unicode data:",
        *(f"// {line}".rstrip() for line in read("sources/extra/licenses/Unicode.txt").replace("\u00a9", "(c)").strip().splitlines()), '"use strict";',
        f"const VERSION = {json.dumps(VERSION)};",
        f"const checkText = {wrap(read('scripts/check.js'))};",
        f"const {{ makeReport, plainText, readable, code }} = {wrap(read('scripts/report.js'))};",
        f"const tool = makeReport(checkText, {read('build/check-data.json')});",
        read("cli/main.js")])
    # Plain ASCII, so that the checker has nothing to report about its own file.
    text = re.sub(r"[^\x00-\x7f]", lambda m: "".join(f"\\u{u:04x}" for u in units(m[0])), text)
    (out / "lookalike.js").write_text(text, "utf-8", newline="\n")
    (out / "package.json").write_text(json.dumps({"name": "lookalike-check", "version": VERSION, "private": True, "license": "MIT", "description": "Finds lookalike and hidden characters in files, git changes and lists of names",
                                                  "bin": {"lookalike": "lookalike.js"}, "engines": {"node": ">=18"}}, indent=2) + "\n", "utf-8", newline="\n")
    shutil.copy(ROOT / "cli/README.md", out / "README.md")
    shutil.copy(ROOT / "cli/pre-commit", out / "pre-commit")
    for f, name in LICENSES.items():
        shutil.copy(ROOT / f, out / name)
    return out


def extension(browser):
    out = D / f"extension-{browser}"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir()
    for f in ("content.js", "content.css", "background.js", "popup.html", "popup.css", "popup.js", "README.md"):
        shutil.copy(X / f, out / f)
    for f in (X / "icons").glob("*.png"):
        shutil.copy(f, out / f.name)
    for f in ("check.js", "report.js"):
        shutil.copy(ROOT / "scripts" / f, out / f)
    # Kept as text, so that a page with nothing unusual never has to unpack it.
    (out / "data.js").write_text(f"globalThis.lookalikeData = {json.dumps(read('build/check-data.json'))};\n", "utf-8", newline="\n")
    shutil.copy(D / "web/lookalike-sans-regular.woff2", out)
    shutil.copy(D / "web/LICENSE.txt", out / "FONT-LICENSE.txt")
    for f, name in LICENSES.items():
        shutil.copy(ROOT / f, out / name)
    m = json.loads(read("extension/manifest.json"))
    m["version"] = VERSION
    if browser == "chrome":
        m["background"] = {"service_worker": "background.js"}
        m["minimum_chrome_version"] = "119"
    else:
        m["background"] = {"scripts": ["background.js"]}
        m["browser_specific_settings"] = {"gecko": {"id": "lookalike-check@example.invalid", "strict_min_version": "140.0", "data_collection_permissions": {"required": ["none"]}}}
    (out / "manifest.json").write_text(json.dumps(m, indent=2) + "\n", "utf-8", newline="\n")
    return out


def pack(folder, name):
    path = D / name
    if empty := [f.name for f in folder.rglob("*") if f.is_file() and not f.stat().st_size]:
        sys.exit(f"empty files: {empty}")
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(p for p in folder.rglob("*") if p.is_file()):
            z.write(f, f.relative_to(folder))
    print(f"{path.name}: {path.stat().st_size / 1000:.0f} KB")


if __name__ == "__main__":
    pack(cli(), f"lookalike-cli-{VERSION}.zip")
    if "cli" not in sys.argv:
        for b in ("chrome", "firefox"):
            pack(extension(b), f"lookalike-extension-{b}-{VERSION}.zip")
