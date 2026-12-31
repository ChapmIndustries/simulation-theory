"""Refresh the offline page, or test its embedded copies without modifying it."""

import argparse
import base64
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODULES = ("stledger", "lattice_em", "light_lab", "walk_lab", "recoil_lab", "walk_plasma_lab", "walk_waves_lab", "walk_light_lab", "walk_light_turn", "walk_crossed_lab", "molecules_lab")
QUIZZES = {
    "quizdata": "quiz_v0.2.json",
    "recoilquiz": "quiz_recoil.json",
    "plasmaquiz": "quiz_walk_plasma.json",
    "wavesquiz": "quiz_walk_waves.json",
    "lightquiz": "quiz_walk_light.json",
    "crossquiz": "quiz_walk_crossed.json",
    "turnquiz": "quiz_walk_light_turn.json",
}
PLASMA = HERE.parent / "tests" / "fixtures" / "walk_plasma_lab.json"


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
    # The browser recomputes the short traces. Only the long-run summaries
    # come from Python, with no trajectory or snapshot supplied to JS.
    records = json.loads(PLASMA.read_text(encoding="utf-8"))
    if records["ticks"] != 1024 or records["window"] != 256:
        raise ValueError("Unexpected XB-3 duration")
    keys = ("s", "mode", "count", "periodTenths")
    long_runs = [{k: row[k] for k in keys} for row in records["cases"]]
    src = json.dumps(long_runs).replace("<", r"\u003c")
    html = replace(html, '<script type="application/json" id="xb3periods">', src)

    # XB-4 has large spinors. Keep seeking instant while an optional worker
    # reconstructs a run. Periods and answers are computed in the browser.
    waves = json.loads(PLASMA.with_name("walk_waves_lab.json").read_text(encoding="utf-8"))
    if (waves["width"], waves["ticks"], [c["m"] for c in waves["cases"]]) != (32, 136, [0, 1, 2, 3]):
        raise ValueError("Unexpected XB-4 cases")
    curves = [{key: case[key] for key in ("field", "density")} for case in waves["cases"]]
    for case in curves:
        for trace in case.values():
            if len(trace) != 137 or any(len(row) != 32 for row in trace):
                raise ValueError("Incomplete XB-4 trace")
            if any(type(x) is not int or abs(x) > 3 << 47 for row in trace for x in row):
                raise ValueError("XB-4 sample outside chart bounds")
    src = json.dumps(curves, separators=(",", ":"))
    html = replace(html, '<script type="application/json" id="xb4waves">', src)

    # Only the raw samples travel as curves. JS generates the isolated beat
    # and envelope from XB-5 quadratures. Sources let a worker replay the law.
    light = json.loads(PLASMA.with_name("walk_light_lab.json").read_text(encoding="utf-8"))
    jobs = [(s, upper) for s in (2, 3) for upper in (False, True)]
    if (light["width"], light["ticks"], len(light["cases"])) != (24, 128, 4):
        raise ValueError("Unexpected XB-5 geometry")
    keep = ("s", "upper", "source", "raw", "channels", "trig", "wp", "omega", "measured", "predicted", "ratio")
    runs = []
    for c, (s, upper) in zip(light["cases"], jobs, strict=True):
        if type(c["s"]) is not int or c["s"] != s or c["upper"] is not upper:
            raise ValueError("Unexpected XB-5 case")
        for key, height, width in (("raw", 129, 24), ("source", 128, 24), ("channels", 2, 24), ("trig", 129, 2)):
            rows = c[key]
            if len(rows) != height or any(len(row) != width for row in rows):
                raise ValueError(f"Incomplete XB-5 {key}")
            for row in rows:
                for v in row:
                    if key in ("raw", "source"):
                        if type(v) is not int or abs(v) > (1 << 44 if key == "source" else (1 << 53) - 1):
                            raise ValueError(f"Unsafe XB-5 {key}")
                    elif not isinstance(v, str) or str(int(v)) != v:
                        raise ValueError(f"Invalid XB-5 fixed-point {key}")
        for key in keep[-5:]:
            a, point, b = c[key].partition(".")
            if not (a.isdigit() and point and b.isdigit() and len(b) == 9):
                raise ValueError(f"Invalid XB-5 {key}")
        runs.append({key: c[key] for key in keep})
    src = json.dumps(runs, separators=(",", ":"))
    html = replace(html, '<script type="application/json" id="xb5light">', src)

    # XB-6. The browser checks both traces from the two launch parameters.
    # Keep the unrounded-fit difference as published, separate from the rates.
    turn = json.loads(PLASMA.with_name("walk_light_turn.json").read_text(encoding="utf-8"))
    keys = ("ticks", "measured", "predicted")
    if tuple(turn[k] for k in keys) != (64, "0.009424671", "0.009516729"):
        raise ValueError("Unexpected XB-6 window or split")
    modes = ("full", "feedback-off", "phase-off")
    jobs = [(tag, mode) for tag in ("NE", "SE") for mode in modes]
    compact = []
    for c, (tag, mode) in zip(turn["cases"], jobs, strict=True):
        rate = {"NE": "0.461620023", "SE": "0.471044695"}[tag] if mode == "full" else "0.432915316"
        if (c["tag"], c["mode"], c["rate"]) != (tag, mode, rate):
            raise ValueError("Unexpected XB-6 direction, connection or fit")
        values = c["trace"]
        if len(values) != 65 or values[0] != 1 << 24 or any(type(x) is not int or abs(x) >= 1 << 53 for x in values):
            raise ValueError("Invalid XB-6 projection")
        compact.append({k: c[k] for k in ("tag", "mode", "rate", "trace")})
    if any(compact[i]["trace"] != compact[i + 1]["trace"] for i in (1, 4)):
        raise ValueError("XB-6 control fields differ")
    payload = {k: turn[k] for k in keys}
    src = json.dumps(dict(payload, cases=compact), separators=(",", ":"))
    html = replace(html, '<script type="application/json" id="xb6turn">', src)

    # XB-8. Keep seeking instantaneous. Only the 121 precise displacement
    # pairs are needed. JS computes the centres and speeds and can rebuild
    # the whole path from e,b without reading these numbers.
    crossed = json.loads(PLASMA.with_name("walk_crossed_lab.json").read_text(encoding="utf-8"))
    if (crossed["width"], crossed["ticks"], crossed["scaleBits"]) != (16, 120, 100):
        raise ValueError("Unexpected XB-8 scale or duration")
    settings = [(e, b) for b in (-16, 0, 16) for e in range(-2, 3)]
    published = {(1, 16), (2, 16), (-1, 16), (1, -16), (0, 16), (1, 0), (0, 0)}
    runs = []
    for c, (e, b) in zip(crossed["cases"], settings, strict=True):
        if type(c["e"]) is not int or type(c["b"]) is not int or (c["e"], c["b"]) != (e, b):
            raise ValueError("Unexpected XB-8 field pair")
        if c["published"] is not ((e, b) in published):
            raise ValueError("Wrong XB-8 attribution")
        path = c["path"]
        if type(path) is not list or len(path) != 121 or path[0] != ["0", "0"]:
            raise ValueError("Incomplete XB-8 path")
        for t, pair in enumerate(path):
            if type(pair) is not list or len(pair) != 2 or any(
                type(v) is not str or str(int(v)) != v or abs(int(v)) > t << 100 for v in pair
            ):
                raise ValueError("Invalid XB-8 displacement")
        runs.append(dict(e=e, b=b, published=c["published"], path=path))
    src = json.dumps(runs, separators=(",", ":"))
    html = replace(html, '<script type="application/json" id="xb8paths">', src)

    # Explorer 16. Precomputed ReactiveMD movies, played back only.
    movies = json.loads(PLASMA.with_name("molecules_lab.json").read_text(encoding="utf-8"))["movies"]
    if [m["key"] for m in movies] != ["water", "air", "co2", "mix"]:
        raise ValueError("Unexpected molecule movies")
    for m in movies:
        n, frames = len(m["species"]), m["frames"]
        if set(m["species"]) - set("HONC") or len(m["bondCounts"]) != frames or len(m["temperature"]) != frames:
            raise ValueError("Incomplete molecule movie")
        if len(base64.b64decode(m["positions"])) != 6 * n * frames or not m["momentumExact"]:
            raise ValueError("Bad molecule positions")
    src = json.dumps(movies, separators=(",", ":")).replace("<", r"\u003c")
    return replace(html, '<script type="application/json" id="moleculesdata">', src)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="refuse stale copies without writing")
    args = parser.parse_args()
    page = HERE / "explorer.html"
    original = page.read_bytes()
    result = render(original.decode("utf-8")).encode("utf-8")
    if len(result) >= 2_200_000:
        raise SystemExit("Offline page must stay below 2,200,000 bytes")
    if args.check:
        if result != original:
            raise SystemExit("Stale offline page. Run python viewer/embed_explorer.py")
        print("PASS explorer.html matches eleven modules, seven quiz sources, XB-3 through XB-6, XB-8 and the molecule movies")
    else:
        page.write_bytes(result)


if __name__ == "__main__":
    main()
