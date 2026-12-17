"""Copy data/traits.json into coc6e.html and coc7e.html.

Same idea as embed_occupations.py: the sheets reload data/traits.json on a web
server, and keep an embedded copy so they also work when opened from disk.
After editing data/traits.json, run:

    python tools/embed_traits.py

The trait table is an optional rule from the Japanese 6e supplement クトゥルフ2015,
used on these sheets as a house rule.
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "traits.json"
PAGES = [ROOT / "coc6e.html", ROOT / "coc7e.html"]
BLOCK = re.compile(r"<!--TRAIT-DATA-START-->.*?<!--TRAIT-DATA-END-->", re.S)


def build_block(data: dict) -> str:
    text = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    return (
        '<!--TRAIT-DATA-START--><script type="application/json" id="traitData">'
        f"{text}</script><!--TRAIT-DATA-END-->"
    )


def main() -> int:
    data = json.loads(DATA.read_text(encoding="utf-8"))
    if not isinstance(data.get("traits"), list) or not data["traits"]:
        print("traits.json has no traits", file=sys.stderr)
        return 1
    block = build_block(data)
    for page in PAGES:
        html = page.read_text(encoding="utf-8")
        if not BLOCK.search(html):
            print(f"{page.name}: marker not found", file=sys.stderr)
            return 1
        page.write_text(BLOCK.sub(lambda m: block, html, count=1), encoding="utf-8")
        print(f"updated {page.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
