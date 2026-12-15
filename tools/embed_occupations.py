"""Copy data/occupations.json into coc6e.html and coc7e.html.

The sheets read occupation categories from data/occupations.json when they are
served from a web server (GitHub Pages). A copy is also embedded in each HTML file
so the sheet still works when opened straight from disk. After editing
data/occupations.json, run:

    python tools/embed_occupations.py

Occupation categories are a house rule of kaitzitt.
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "occupations.json"
PAGES = [ROOT / "coc6e.html", ROOT / "coc7e.html"]
BLOCK = re.compile(r"<!--OCC-DATA-START-->.*?<!--OCC-DATA-END-->", re.S)


def build_block(data: dict) -> str:
    text = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    return (
        '<!--OCC-DATA-START--><script type="application/json" id="occData">'
        f"{text}</script><!--OCC-DATA-END-->"
    )


def main() -> int:
    data = json.loads(DATA.read_text(encoding="utf-8"))
    if not isinstance(data.get("categories"), list) or not data["categories"]:
        print("occupations.json has no categories", file=sys.stderr)
        return 1
    block = build_block(data)
    for page in PAGES:
        html = page.read_text(encoding="utf-8")
        if not BLOCK.search(html):
            print(f"{page.name}: marker not found", file=sys.stderr)
            return 1
        page.write_text(BLOCK.sub(lambda _m: block, html, count=1), encoding="utf-8")
        print(f"{page.name}: {len(data['categories'])} categories")
    return 0


if __name__ == "__main__":
    sys.exit(main())
