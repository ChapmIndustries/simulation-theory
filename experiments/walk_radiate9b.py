"""XB-9b verdict and retrospective ledger tables. Run capture, metrics and controls first."""

from hashlib import sha256
import json
from itertools import pairwise
from pathlib import Path
import re
import sys

import numpy as np

from experiments import walk_radiate9 as old
from experiments.walk_radiate9b_capture import PIN, ROOT, freeze
from experiments.walk_radiate9b_replay import Completed
from simtheory.contracts.walk_radiate import embedding
from simtheory.contracts.walk_waves import require

EXPECTED = "e448baa43a11260ab998761c805dcb94488ccf05300709f38c824933c797c66b"
VECTORS = "KRHSTWLM"


def records(q, label):
    path = ROOT / f"{q}-{label}.jsonl"
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    require(len(rows) == 125, "length " + label)
    for t, x in enumerate(rows):
        require(x["t"] == t and x["D"] == rows[0]["D"] * 4**t, "clock")
        for key in VECTORS:
            v = x[key]
            require(len(v) == q // 4 and all(type(i) is int for i in v), "coefficient")
            x[key] = np.array(v, object)
    return rows


def value(x, k):
    return float(old.physical(x[k], 4 * x["D"] ** (2 if k in "HSTW" else 1)))


def signed(v):
    if not v.any():
        return 0
    for bits in (112, 224, 448, 896, 1792):
        mid, radius = embedding(len(v) * 4, bits)
        seen, err = v @ mid, abs(v) @ radius
        if abs(seen) > err:
            return 1 if seen > 0 else -1
    raise ArithmeticError("ambiguous sign")


def digest(rows):
    h = sha256()
    for x in rows:
        for k in "KRHST":
            h.update((" ".join(map(str, x[k])) + "\n").encode("ascii"))
    return h.hexdigest()


def check(rows):
    # Start from K0 and integrate independently from exported W and L.
    h = np.zeros_like(rows[0]["K"])
    s = h.copy()
    k = rows[0]["K"]
    for t, x in enumerate(rows):
        d = x["D"]
        if t:
            h = 16 * h - x["W"]
            k = 4 * k + x["L"]
            s = 16 * s + x["W"] - d * x["L"]
        else:
            require(not x["W"].any() and not x["L"].any(), "genesis work")
        for name, v in (("K", k), ("H", h), ("S", s), ("T", h + s + d * k)):
            require(np.array_equal(v, x[name]), "reconstruct " + name)
        require(np.array_equal(x["T"], 16**t * rows[0]["T"]), "total")
        if not x["changed"]:
            require(not x["L"].any() and not x["M"].any(), "fixed link")
    return digest(rows)


def compare_metrics(q, ref):
    row = json.loads((ROOT / f"{q}-metrics.json").read_text())
    # Read only the private cache returned by the original paired() worker.
    reference, _ = next(Completed(4).map(old.paired, [(q, True)]))
    require(set(row) == set(reference) - {"norm", "ledger", "accounts", "first_link"}, "metric set")
    require(all(reference[k] == v for k, v in row.items()), "full precision metrics")
    print(f"q={q} exact equality before formatting for {len(row)} orbit, detector and gate entries")
    # Compare the independently acquired B partner metrics to every printed A
    # reference metric. Full input equality is checked separately for every tick.
    lines = [
        "orbit_f={orbit_f:.9f} radius={radius:.7f} turns={turns:.6f} max_step={max_step:.6f} seam={seam:.4e}",
        "literal16={first16} literal24={first24} arrival16={arrival16} arrival24={arrival24} delay={delay}",
        "EyB_E={eyb_e:+.6e} ExB_N={exb_n:+.6e} EyB_W={eyb_w:+.6e} ExB_S={exb_s:+.6e}",
        "corr_EW={corr_ew:.6f} corr_NS={corr_ns:.6f} rms_b={rms_b:.6e} rms_j={rms_j:.6e}",
        "bin={bin} field_f={field_f:.9f} rel=" + f"{abs(row['field_f'] * old.XB7[q][0] - 1):.6f}",
    ]
    flags = ("orbit", "timing", "outward", "opposite", "clean", "frequency", "radiation")
    outputs = [line.format(**row) for line in lines] + [" ".join(k + "=" + old.status(row[k]) for k in flags)]
    actual = ref.split(f"q={q} T_XB7=")[1].split(" ON paired_slices=")[1].splitlines()[1:7]
    require(outputs == [s.strip() for s in actual], "partner metrics")
    require(row["outward"] and row["eyb_e"] > 0 > row["exb_n"] and row["eyb_w"] < 0 < row["exb_s"], "outward signs")


def pair(q, off, on, partner, ref):
    detectors = [json.loads(line) for line in (ROOT / f"{q}-detectors.jsonl").read_text().splitlines()]
    require(len(detectors) == 125, "partner gauge record")
    for key, rows in (("one-way", off), ("ON", on)):
        code = check(rows)
        excerpt = ref.split(f"q={q} T_XB7=")[1].split(f" {key} paired_slices=")[1].splitlines()[0]
        require(excerpt.endswith("ledger_sha256=" + code), "published ledger")
    pc = check(partner)
    h = sha256()
    for t, (c, x, y, m) in enumerate(zip(off, on, partner, detectors, strict=True)):
        d = x["D"]
        require(c["D"] == d == y["D"] and m[0] == t, "scale")
        require(np.array_equal(c["K"], 4**t * on[0]["K"]) and not c["changed"], "one-way")
        require(x["state"] == y["state"] == m[1] and len(m[1]) == 64, "full paired state")
        h.update(bytes.fromhex(m[1]))
        require([y[k].tolist() for k in "KRHST"] == m[2:], "partner B energy")
        require(x["changed"] == y["changed"], "switch count")
        for k in "HWTKRLM":
            sign = 1 if k in "HW" else -1
            require(np.array_equal(sign * x[k], y[k]), "pair " + k)
        require(np.array_equal(y["S"] - x["S"], 2 * d * (x["K"] - c["K"])), "support difference")
    compare_metrics(q, ref)
    require(any(x["changed"] for x in on) and any(x["L"].any() for x in on), "inactive")
    require(signed(on[-1]["H"]) > 0, "field end")
    for sign, row in ((1, on), (-1, partner)):
        require(signed(row[-1]["K"] - 4**124 * row[0]["K"]) == sign, "K forecast")
    print(
        f"q={q} A-reference/A-partner/B-partner matching_slices=125 metrics=PASS "
        "W,L,S,overlap,total=PASS active=PASS outward=PASS"
    )
    print(" pair_state_sha256=" + h.hexdigest() + " partner_ledger_sha256=" + pc)
    for name, rows in (("off", off), ("on", on), ("partner", partner)):
        print(
            f" {name} K0={value(rows[0], 'K'):+.12f} K124={value(rows[-1], 'K'):+.12f} "
            f"delta_K={value(rows[-1], 'K') - value(rows[0], 'K'):+.12f} "
            f"H124={value(rows[-1], 'H'):.12f} S124={value(rows[-1], 'S'):+.12f}"
        )


def diagnostics(rows):
    # All sums of work or switch terms use a common exact endpoint denominator.
    def add(keys, subset):
        return sum((scale * x[k] * scale_power(k, x) for x in subset for scale, k in keys), np.zeros_like(rows[0]["K"]))

    def scale_power(k, x):
        return (16 if k == "W" else 4) ** (124 - x["t"])

    d = rows[-1]["D"]
    even = add([(1, "L"), (1, "M")], rows)
    odd = add([(1, "L"), (-1, "M")], rows)
    require(np.array_equal(even + odd, 2 * (rows[-1]["K"] - 4**124 * rows[0]["K"])), "split")
    print(
        f" switch_even={float(old.physical(even, 8 * d)):+.12f} sign={signed(even)} "
        f"odd={float(old.physical(odd, 8 * d)):+.12f} sign={signed(odd)}"
    )
    for key in "WL":
        for direction in (-1, 0, 1):
            subset = [x for x in rows[1:] if signed(x[key]) == direction]
            base = 4 * d ** (2 if key == "W" else 1)
            print(
                f" {key} sign={direction:+d} count={len(subset)} "
                f"sum={float(old.physical(add([(1, key)], subset), base)):+.12f}"
            )
    moved = [x for x in rows if x["changed"]]
    fixed = [x for x in rows[1:] if not x["changed"]]
    print(
        f" switch_ticks={len(moved)} links={sum(x['changed'] for x in moved)} "
        f"W_without_switch={float(old.physical(add([(1, 'W')], fixed), 4 * d * d)):+.12f}"
    )
    if moved:
        x = moved[0]
        print(
            f" first t={x['t']} W={value(x, 'W'):+.12f} L={value(x, 'L'):+.12f} "
            f"H={value(x, 'H'):.12f} HL={x['HL']:.12f} aLmax={x['aLmax']:.9f} aNmax={x['aNmax']:.9f}"
        )
        prefix = rows[: x["t"] + 1]
        print(
            " prefix |a| max before switch={:.9f} through first switch |a_L|={:.9f} |a-a_L|={:.9f}".format(
                max(z["amax"] for z in prefix[:-1]), max(z["aLmax"] for z in prefix), max(z["aNmax"] for z in prefix)
            )
        )
        for a, al in x["at_change"]:
            print(f"  a={a:+.9f} longitudinal={al:+.9f} remainder={a - al:+.9f}")
    last = rows[-1]
    print(
        f" H1={value(rows[1], 'H'):.12f} HL124={last['HL']:.12f} DC124={last['H0']:.12f} "
        f"transverse124={value(last, 'H') - last['HL'] - last['H0']:.12f}"
    )
    residual = max(abs(y["HL"] - x["HL"] + y["WL"]) for x, y in pairwise(rows))
    direct = max(abs(x["Wdirect"] - value(x, "W")) for x in rows)
    print(f" max_longitudinal_balance_error={residual:.3e} max_direct_W_error={direct:.3e}")
    c = np.array([complex(*x["center"]) for x in rows])
    (u, v), _, _, _ = np.linalg.lstsq(np.column_stack((c[:-1], np.ones(124))), c[1:], rcond=None)
    rel = c - v / (1 - u)
    delta = np.angle(rel[1:] * rel[:-1].conj())
    model = np.exp(1j * np.angle(u)) * rel[:-1]
    weighted = (abs(rel[1:] * rel[:-1]) * np.exp(1j * delta)).sum()
    require(abs(weighted / (abs(rel[:-1]) ** 2).sum() - u) < 1e-12, "centroid identity")
    print(f" unweighted_circular_f={abs(np.angle(np.exp(1j * delta).sum())) / (2 * np.pi):.9f}")
    print(
        f" abs_u={abs(u):.9f} centroid_f={abs(np.angle(u)) / np.pi / 2:.9f} "
        f"winding_f={abs(delta.mean()) / np.pi / 2:.9f} std_step_rad={delta.std():.9f} "
        f"radius_std={abs(rel).std():.9f} rms_rigid_residual={np.mean(abs(rel[1:] - model) ** 2) ** 0.5:.9f}"
    )


def emit(q, off, on, exact):
    if exact:

        def vec(v):
            return ",".join(map(str, v))

        print(f"q={q} N={on[0]['D']} K0_numerator={vec(on[0]['K'])}")
        print("t\tW_off\tW_on\tL_on\tM_on")
        for c, x in zip(off[1:], on[1:], strict=True):
            print(x["t"], vec(c["W"]), vec(x["W"]), vec(x["L"]), vec(x["M"]), sep="\t")
        return
    print(f"q={q}  K_initial={value(on[0], 'K'):+.12f}")
    print(
        "  t   n          K         H          S          W          L         dS      H_long       H_off       W_off"
    )
    for c, x in zip(off, on, strict=True):
        k, h, s, w, ell = (value(x, key) for key in "KHSWL")
        fields = (k, h, s, w, ell, w - ell, x["HL"], value(c, "H"), value(c, "W"))
        print(f"{x['t']:3d} {x['changed']:3d} " + " ".join(f"{v:+10.6f}" for v in fields))


def main():
    freeze()
    if sys.argv[1:] in (["--exact"], ["--ticks"]):
        for q in (16, 32):
            off, on = (records(q, name) for name in ("off", "on"))
            check(off)
            check(on)
            emit(q, off, on, sys.argv[1] == "--exact")
        return
    ref, controls = (Path(p).read_bytes() for p in sys.argv[1:])
    require(sha256(ref).hexdigest() == EXPECTED, "XB-9 stdout")
    note = old.PLAN.with_name("2026-12-27_walk_radiate9.md").read_bytes()
    require(b"~~~text\n" + ref + b"~~~" in note, "XB-9 bytes")
    from experiments import walk_radiate9b_controls
    from contextlib import redirect_stdout
    from io import StringIO

    check_stream = StringIO()
    with redirect_stdout(check_stream):
        walk_radiate9b_controls.run()
    require(controls == check_stream.getvalue().encode(), "controls replay")
    killed = len(set(re.findall(rb"^KILL (\S+)", controls, re.MULTILINE)))
    require(killed >= 8, "mutants")
    print(f"XB-9b rule=0x52500008 registration_sha256={PIN} XB-9_stdout=identical mutants={killed}")
    table = {}
    for q in (16, 32):
        table[q] = records(q, "off"), records(q, "on"), records(q, "partner")
        pair(q, *table[q], ref.decode("ascii"))
    print("XB-9b conjunction=PASS (branch and work forecast). XB-9 remains FAIL.")
    print("Retrospective diagnostics")
    for q, cases in table.items():
        for label, rows in zip(("off", "on"), cases[:2], strict=True):
            print(f"q={q} {label}")
            diagnostics(rows)


if __name__ == "__main__":
    main()
