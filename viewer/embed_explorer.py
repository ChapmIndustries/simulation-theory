"""Refresh the offline page, or test its embedded copies without modifying it."""

import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODULES = ("stledger", "lattice_em", "light_lab", "walk_lab", "recoil_lab")
QUIZZES = {"quizdata": "quiz_v0.2.json", "recoilquiz": "quiz_recoil.json"}


def replace(html: str, marker: str, src: str) -> str:
    if html.count(marker) != 1 or "</script" in src.lower():
        raise ValueError(f"Bad marker or script end tag for {marker!r}")
    start = html.index(marker) + len(marker)
    end = html.index("</script>", start)
    if "<script" in html[start:end].lower():
        raise ValueError(f"Missing closing tag for {marker!r}")
    return html[:start] + src + html[end:]


def render(html: str) -> str:
    for name in MODULES:
        src = (HERE / f"{name}.js").read_text(encoding="utf-8")
        if not src.endswith("\n"):
            raise ValueError(f"Missing final LF for {name}")
        html = replace(html, f'<script id="{name}">\n', src)
    for name, filename in QUIZZES.items():
        data = json.loads((HERE / filename).read_text(encoding="utf-8"))
        src = json.dumps(data, ensure_ascii=False).replace("<", r"\u003c")
        html = replace(html, f'<script type="application/json" id="{name}">', src)
    return html


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="refuse stale copies without writing")
    args = parser.parse_args()
    page = HERE / "explorer.html"
    original = page.read_bytes()
    result = render(original.decode("utf-8")).encode("utf-8")
    if args.check:
        if result != original:
            raise SystemExit("Stale offline page. Run python viewer/embed_explorer.py")
        print("PASS explorer.html matches all five modules and both quiz sources")
    else:
        page.write_bytes(result)


if __name__ == "__main__":
    main()
