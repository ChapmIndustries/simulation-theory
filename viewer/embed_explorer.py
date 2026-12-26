"""Refresh the offline page after editing a JS module. Run python viewer/embed_explorer.py."""

from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    page = HERE / "explorer.html"
    html = page.read_text(encoding="utf-8")
    for name in ("stledger", "lattice_em", "light_lab", "walk_lab"):
        src = (HERE / f"{name}.js").read_text(encoding="utf-8")
        marker = f'<script id="{name}">\n'
        if html.count(marker) != 1 or "</script" in src.lower() or not src.endswith("\n"):
            raise ValueError(f"Bad marker, script end tag or missing final LF for {name}")
        start = html.index(marker) + len(marker)
        end = html.index("</script>", start)
        html = html[:start] + src + html[end:]
    page.write_text(html, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
