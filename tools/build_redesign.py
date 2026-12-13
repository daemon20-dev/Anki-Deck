"""Assemble the Lumen redesign templates from src/redesign/.

    python3 tools/build_redesign.py

Writes the files you paste into Anki, all under redesign/:
  redesign/front.html, redesign/back.html          basic note type (Front, Back, Explanation)
  redesign/cloze/front.html, redesign/cloze/back.html  cloze note type (Text, Back Extra)
  redesign/cloze/styling.css                        a copy of redesign/styling.css
and the interactive preview, redesign/preview.html.

`<!-- @include name -->` lines are replaced with src/redesign/name
(`../format.html` is the shared reviewer formatter in src/).
The scene (src/redesign/scene.html) is drawn by tools/gen_fresco.py; its
@SCENE_VERSION@ is stamped with a hash so the live background survives card flips.
The current Moonlit Hills files are not touched.
"""
import hashlib
import json
import pathlib
import re
import shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src" / "redesign"
OUT = ROOT / "redesign"
INCLUDE = re.compile(r"^<!-- @include ([\w./-]+) -->\n", re.M)
HEADER = "<!-- Generated from src/redesign/ by tools/build_redesign.py — edit src/redesign/, then rebuild. -->\n"


def include(name: str) -> str:
    text = (SRC / name).read_text(encoding="utf-8")
    if "@SCENE_VERSION@" in text:
        text = text.replace("@SCENE_VERSION@", hashlib.sha1(text.encode("utf-8")).hexdigest()[:10])
    return expand(text)


def expand(text: str) -> str:
    return INCLUDE.sub(lambda m: include(m.group(1)), text)


TEMPLATES = ["front.html", "back.html", "cloze/front.html", "cloze/back.html"]
built = {}
for name in TEMPLATES:
    out = HEADER + expand((SRC / name).read_text(encoding="utf-8"))
    (OUT / name).parent.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(out, encoding="utf-8")
    built[name] = out
    print(f"wrote redesign/{name}")

shutil.copyfile(OUT / "styling.css", OUT / "cloze" / "styling.css")
print("wrote redesign/cloze/styling.css")

# Interactive preview: the real templates and stylesheet, rendered the way
# Anki does (fields filled in, scripts run), with sample bar-review cards.
shell = (ROOT / "tools" / "preview_shell.html").read_text(encoding="utf-8")
data = {
    "css": (OUT / "styling.css").read_text(encoding="utf-8"),
    "basic": {"front": built["front.html"], "back": built["back.html"]},
    "cloze": {"front": built["cloze/front.html"], "back": built["cloze/back.html"]},
}
blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
(OUT / "preview.html").write_text(shell.replace("/*@TEMPLATES@*/null", blob), encoding="utf-8")
print("wrote redesign/preview.html")
