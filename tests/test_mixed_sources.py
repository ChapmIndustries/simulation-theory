"""Native-free witness graphs for RM-36d, including boundary and identity traps."""

from __future__ import annotations

import csv
import math
from pathlib import Path

import pytest

from experiments import mixed_sources as s
from simtheory import mixed_paths as mp, mixed_reference as ref

E = tuple[tuple[int, int], ...]
H, O, N, C = range(4)
L = math.ceil(5 / mp.DT)


def trace(sp: s.Key, *rows: tuple[int, E]) -> mp.Trace:
    return mp.Trace(sp, [t for t, _ in rows], [mp.adjacency(len(sp), edges) for _, edges in rows])


@pytest.mark.parametrize(
    "sp,edges,after,pair",
    [
        ((C, O, O, H), ((0, 1), (2, 3)), ((0, 1), (0, 2)), s.Pair("CO+OH", 2, (3,))),
        ((C, O, O, O), ((0, 2), (1, 3)), ((0, 1), (0, 2)), s.Pair("CO+O2", 1, (3,))),
        ((C, O, O, O, H), ((0, 1), (2, 3), (2, 4)), ((0, 1), (0, 2), (3, 4)), s.Pair("CO+HO2", 2, (3, 4))),
        ((C, O, O, H, O), ((0, 1), (2, 4), (3, 4)), ((0, 1), (0, 2), (3, 4)), s.Pair("CO+HO2", 2, (3, 4))),
        ((C, O, O), ((0, 1),), ((0, 1), (0, 2)), s.Pair("CO+O(+M)", 2, ())),
        ((N, O, O), ((1, 2),), ((0, 1),), s.Pair("N+O2", 1, (2,))),
        ((N, O, H), ((1, 2),), ((0, 1),), s.Pair("N+OH", 1, (2,))),
        ((N, O, N), ((0, 2),), ((0, 1),), s.Pair("O+N2", 1, (2,))),
    ],
)
def test_pairs(sp: s.Key, edges: E, after: E, pair: s.Pair) -> None:
    (e,) = s.spells(trace(sp, (0, edges), (L, after)), 2)
    assert e.evidence.pair == pair and e.evidence.direct and e.evidence.stop == L
    assert e.tick == e.first == e.episode == L and e.exit == mp.END + 1
    assert e.route == pair.route and e.ten == "other" and e.one == pair.route
    assert e.row(sp)["held200"] == "yes"
    assert e.active(e.tick) and not e.active(e.tick - 1)


def test_threshold_and_outside() -> None:
    sp = (N, O, H, H)
    a = ((1, 2),)
    b = ((0, 1),)
    (e,) = s.spells(trace(sp, (0, a), (L - 1, b)), 0)
    assert e.route == "other" and e.one == "N+OH"
    (e,) = s.spells(trace(sp, (0, a), (L, ((0, 3), (1, 2))), (L + 1, b)), 0)
    assert e.route == "N+OH" and not e.evidence.direct
    (e,) = s.spells(trace(sp, (0, a), (L, ((0, 1), (2, 3)))), 0)
    assert not e.evidence.direct
    # N+O is a real omitted channel candidate, not N+O2.
    (e,) = s.spells(trace(sp, (0, ()), (L, b)), 0)
    assert e.evidence.free and e.route == "other"
    # Disconnected residence cannot be accumulated.
    (e,) = s.spells(trace(sp, (0, a), (L - 1, ()), (L, a), (L + 1, b)), 0)
    assert e.route == "other"


def test_continuity_and_competing_donors() -> None:
    sp = (N, O, O, H, H, H)
    a = ((1, 2),)
    b = ((0, 1),)
    c = ((1, 3),)
    e, f, g = s.spells(
        trace(sp, (0, a), (10, (*a, (4, 5))), (L, b), (L + 2, ()), (L + 3, b), (L + 4, c), (2 * L + 4, b)), 0
    )
    assert e.evidence.direct and e.exit == L + 2 and not e.active(L + 2)
    assert f.episode == e.episode and f.route == "N+O2" and not f.evidence.pair
    assert g.first == L and g.first_route == "N+O2" and g.route == "N+OH" and g.tick == g.episode
    assert e.row(sp)["held200"] == "no"
    # A different oxygen on the same N starts a distinct key.
    d, h = s.spells(trace(sp, (0, a), (L, b), (L + 1, ((0, 2),))), 0)
    assert h.first == h.tick and h.key != d.key and h.route == "N+O2"
    assert h.evidence.stop == d.evidence.stop  # Both daughters share one precursor.


def test_hoco_proxy_and_donor_mismatch() -> None:
    sp = (C, O, O, H, O)
    co = ((0, 1),)
    hit = ((0, 1), (0, 2))
    hoco = (*hit, (2, 3))
    (e,) = s.spells(trace(sp, (0, hoco), (1, hit)), 0)
    assert e.evidence.h == 3 and e.route == "CO+OH" and e.evidence.pair is None
    assert e.row(sp)["local"] == "HOCO" and not e.evidence.direct
    (e,) = s.spells(trace(sp, (0, co), (L, hoco), (L + 1, hit)), 0)
    assert e.evidence.h == 3 and e.route == "CO+O(+M)" and not e.evidence.direct
    # O-H-O lacks the oxygen center required for HO2.
    (e,) = s.spells(trace(sp, (0, (*co, (2, 3), (3, 4))), (L, hit)), 0)
    assert e.route == "other"
    # Intact coproduct OH is required, even if all atoms stayed within the group.
    (e,) = s.spells(trace(sp, (0, (*co, (2, 4), (3, 4))), (L, hit)), 0)
    assert e.route == "CO+HO2" and not e.evidence.direct


def test_default_window_clips_one_precursor_tick() -> None:
    # OH is present on [0,L) only. Moving NO entry one tick later
    # removes tick 0 from the default search, leaving L-1 eligible ticks.
    def history(entry: int) -> mp.Trace:
        return trace((N, O, H), (0, ((1, 2),)), (L, ()), (entry, ((0, 1),)))

    on = s.search(history(mp.LOOK), 2, (0, 1), 0)
    late = history(mp.LOOK + 1)
    assert on.route == "N+OH" and on.stop == L
    assert s.search(late, 2, (0, 1), 0).route == "other"
    assert s.search(late, 2, (0, 1), 0, window=mp.LOOK + 1).route == "N+OH"


def test_horizon_censor_and_window() -> None:
    sp = (N, O, H)
    a = ((1, 2),)
    b = ((0, 1),)
    (e,) = s.spells(trace(sp, (0, a), (L, ()), (L + mp.LOOK, b)), 0)
    assert e.route == "other" and e.long == "N+OH"
    for dt, expected in [(0, "censored"), (mp.WAIT - 1, "censored"), (mp.WAIT, "yes")]:
        (e,) = s.spells(trace(sp, (0, a), (mp.END - dt, b)), 0)
        assert e.row(sp)["held200"] == expected
    with pytest.raises(ValueError, match="genesis"):
        s.spells(trace(sp, (0, b)), 0)


def test_flux_conservation() -> None:
    oh = ref.Rate("test", "a", ("CO", "OH"), ("CO2", "H"), 1e-12)
    n = ref.Rate("test", "b", ("N", "O2"), ("NO", "O"), 2e-12)
    out = s.extent((oh, n), points=(1, 64, 96))
    assert math.isclose(out[1]["CO+OH"], 4 * 24 * 23 * 1e-12 * 1e9 / 18**3 * mp.DT, rel_tol=1e-6)
    for r in out.values():
        assert math.isclose(r["N+O2"], r["NO"])
        assert math.isclose(r["CO2"] + r["CO"], 96)
        assert math.isclose(r["N"] + r["NO"], 64)
    assert out[96]["NO"] > out[64]["NO"] > out[1]["NO"]
    with pytest.raises(ValueError, match="duplicate"):
        s.extent((oh, oh), points=(1,))


def test_reject_damaged_receipt(tmp_path: Path) -> None:
    folder = tmp_path / "law25_0"
    folder.mkdir()
    (folder / "metadata.json").write_text('{"law":24}')
    with pytest.raises(ValueError, match="receipt law"):
        s.authenticate(tmp_path, {"law": "25"}, 0)
    with pytest.raises(ValueError, match="bad pin"):
        s.read(folder / "metadata.json", s.RECEIPTS)
    assert s.digest(s.ROOT / (s.OUT + "REGISTRATION.md")) == s.PIN
    assert len(s.chemistry()) == 3


def table(label: str) -> list[dict[str, str]]:
    with (s.ROOT / f"{s.OUT}{label}.tsv").open(encoding="utf8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def test_raw_to_checkpoint() -> None:
    # Rebuild the pooled comparison from the delivered text alone.
    events = table("events")
    episodes = table("episodes")
    assert episodes == [r for r in events if r["episode"] == r["tick"]]
    assert len({(r["draw"], r["ids"], r["tick"]) for r in events}) == len(events)
    assert all(
        math.isclose(float(r["fs"]), int(r["tick"]) * mp.DT, abs_tol=5.1e-9)
        and int(r["tick"]) < int(r["exit_excl"]) <= mp.END + 1
        for r in events
    )
    assert sum(r["product"] == "CO2" for r in events) == 4533
    assert sum(r["product"] == "CO2" and r["tick"] == r["first"] for r in events) == 14
    audit = table("replay")
    assert len(audit) == 4 and sum(int(a["entries"]) for a in audit) == len(events)
    assert all(int(r["snapshots"]) == 193 for r in audit)
    for r in s.read(s.ROOT / (s.SRC + "receipts.tsv"), s.RECEIPTS):
        if r["law"] == "25":
            a = audit[int(r["draw"])]
            assert all(v == a[k] for k, v in r.items() if k.endswith(("_root", "sha256")) or k == "root")
    routes = table("routes")
    live = table("occupants")
    assert len(routes) == 33 and len(live) == 58
    for t in s.POINTS:
        for product, labels in s.ROUTES.items():
            block = {r["route"]: r for r in routes if r["product"] == product and int(r["tick"]) == t}
            assert set(block) == set(labels) | {"total"}
            assert math.isclose(sum(float(block[k]["extent"]) for k in labels), float(block["total"]["extent"]))
            for k, a in block.items():
                batch = [
                    e
                    for e in events
                    if int(e["tick"]) <= t and e["product"] == product and (k == "total" or e["route"] == k)
                ]
                assert len(batch) == int(a["entries"])
                assert sum(int(e["exit_excl"]) > t for e in batch) == int(a["live"])
                assert sum(e["episode"] == e["tick"] for e in batch) == int(a["episodes"])
                assert math.isclose(
                    int(a["episodes"]) - int(a["lost_episodes"]) - float(a["extent"]),
                    float(a["live_minus_extent"]),
                    abs_tol=1e-12,
                )
            assert int(block["total"]["live"]) == sum(int(r["tick"]) == t and r["product"] == product for r in live)


def test_passive_geometry() -> None:
    from experiments import mixed_box as box

    q = box.Q
    side = 18 * q
    # Exactly on the boundary counts, outward and starting on it do not.
    outside = [0, 0, 0, side - 9 * q // 4 - 1, 0, 0]
    inside = [0, 0, 0, side - 9 * q // 4, 0, 0]
    assert box.crossing(outside + inside, 6, 6, (0, 1), side) == 1
    assert box.crossing(inside + outside, 6, 6, (0, 1), side) == -1
    assert box.crossing(inside + inside, 6, 6, (0, 1), side) == -1
    assert box.image_sq(((0, 0, 0), (side - 1, 0, 0)), 0, 1, side) == 1
    geom = [r for d in range(4) for r in table(f"geometry{d}")]

    def uid(r: dict[str, str]) -> tuple[str, str, str]:
        return r["draw"], r["ids"], r["tick"]

    assert sorted(uid(r) for r in geom if r["stage"] == "entry") == sorted(map(uid, table("episodes")))
    assert sorted(uid(r) for r in geom if r["stage"] == "vote") == sorted(map(uid, table("occupants")))
    (witness,) = [
        r
        for r in geom
        if r["draw"] == "3" and r["ids"] == "C118,O119,O174" and r["episode"] == "681074" and r["stage"] == "cross"
    ]
    assert witness["tick"] == "673351" and witness["H"] == "175" and witness["incident"] == "174"
    assert math.isclose(float(witness["to_H_A"]), 1.0035, abs_tol=5.1e-5)


def test_isolated_scale_and_censoring(monkeypatch: pytest.MonkeyPatch) -> None:
    from experiments import mixed_box as box

    for name, k in (("N+OH", 3.936103466e-11), ("N+O2", 4.398581448e-12), ("CO+OH", 8.070914842e-13)):
        assert math.isclose(box.probe_target(name), k, rel_tol=1e-8)
    for name in ("N+OH", "N+O2"):
        f, impact, en = box.atom_launch(name, 12345)
        assert 0 <= impact < box.BEAM and en > 0
        assert f.momentum() == (0, 0, 0) and f.identity[2] == 25
        assert f == box.atom_launch(name, 12345)[0]
        assert len(f.forces().bonds) == 1
    n = 1024
    monkeypatch.setattr(box, "PROBES", {"N+OH": n})
    rows = [dict(route="N+OH", i=i, status="return", ever=0, peak_eV=0.0) for i in range(n)]
    assert box.probe_summary("N+OH", rows, "test")["flag"] == "low"
    for r in rows:
        r["status"] = "open"
    assert box.probe_summary("N+OH", rows, "test")["flag"] == "none"
    for r in rows:
        r["status"] = "product"
    assert box.probe_summary("N+OH", rows, "test")["flag"] == "high"
    with pytest.raises(ArithmeticError):
        box.probe_summary("N+OH", rows[::-1], "test")


def test_published_probes() -> None:
    from experiments import mixed_box as box

    box.freeze_d("qct_REGISTRATION.md", box.PROBE_PIN)
    box.freeze_d("geometry_REGISTRATION.md", box.GEOM_PIN)
    assert s.digest(s.ROOT / (s.OUT + "exposure_REGISTRATION.md")) == s.EXPOSURE_PIN
    data = table("qct")
    assert [r["route"] for r in data] == list(box.PROBES)
    for r in data:
        name = r["route"]
        n = int(r["N"])
        assert n == box.PROBES[name] == sum(int(r[k]) for k in ("product", "returned", "NH_O", "guard", "open"))
        assert len(bytes.fromhex(r["sha256"])) == 32 and float(r["peak_eV"]) <= 0.1
        h = int(r["product"])
        assert 0 <= h <= int(r["graph"]) <= n
        f = float(r["flux"])
        lo, hi = box.interval(h, n)
        all_hi = box.interval(h + int(r["open"]) + int(r["guard"]), n)[1]
        k = box.probe_target(name)
        for key, v in [
            ("k", f * h / n),
            ("lo95", lo * f),
            ("hi95", hi * f),
            ("all_open_hi95", all_hi * f),
            ("target", k),
            ("ratio", f * h / n / k),
        ]:
            assert math.isclose(float(r[key]), v, rel_tol=1e-12)
        assert r["flag"] == ("high" if lo * f > 3 * k else "low" if all_hi * f < k / 3 else "none")


def test_exposure_support() -> None:
    sp = (N, O, O, H, C, O, H, O, O, N, N)
    g = mp.adjacency(len(sp), ((1, 2), (2, 3), (4, 5), (6, 7), (9, 10)))
    assert dict(s.populations(sp, g)) == {"N": 1, "O": 1, "HO2": 1, "CO": 1, "OH": 1, "N2": 1}
    data = table("exposure")
    assert len(data) == 24
    for r in data:
        e = int(r["pair_phases"]) * mp.DT * 1e9 / 18**3
        assert math.isclose(float(r["exposure_s_cm3"]), e, rel_tol=1e-12)
        if r["route"] == "N+O":
            assert r["k"] == r["k_exposure"] == "NA"
        else:
            assert math.isclose(float(r["k_exposure"]), e * float(r["k"]), rel_tol=1e-12)


def test_first_crossings_and_returns() -> None:
    from collections import Counter

    rows = table("lineage")
    assert len(rows) == len({(r["draw"], r["ids"]) for r in rows}) == 31
    entries = Counter((r["draw"], r["ids"]) for r in table("events"))
    for r in rows:
        assert entries[r["draw"], r["ids"]] == int(r["entries"])
        assert 0 < int(r["cross_tick"]) <= int(r["first"])
        if r["product"] == "CO2":
            assert r["cross_inner"] == "1" and r["mark"] == "0"
    assert Counter(r["approach_route"] for r in rows if r["product"] == "CO2") == {"CO+OH": 9, "other": 5}
    early = [r for r in rows if r["at_262144"] != "-" and r["product"] == "NO"]
    assert Counter(r["approach_route"] for r in early) == {"other": 4, "N+OH": 6, "N+O2": 1}
    final = {
        r["ids"] for r in rows if r["product"] == "CO2" and r["at_786432"] != "-" and r["approach_route"] == "CO+OH"
    }
    assert len(final) == 5
    for r in table("occupants"):
        if r["product"] == "CO2" and r["tick"] == "786432" and r["held200"] == "1":
            assert r["ids"] in final


def test_followup() -> None:
    from experiments import mixed_box as box

    box.freeze_d("followup_REGISTRATION.md", box.FOLLOW_PIN)
    (co,) = [r for r in table("qct") if r["route"] == "CO+OH"]
    assert co["sha256"] == box.RAW_CO
    extended = table("followup")
    assert len(extended) == len({r["i"] for r in extended}) == int(co["open"]) == 61
    assert all(int(r["seed"]) == 34020261231 * 10000000 + int(r["i"]) for r in extended)
    assert sum(int(r["ever5"]) for r in extended) == 9
    for r in extended:
        assert int(r["ever"]) >= int(r["ever5"])
        assert int(r["tick"]) > 8 * math.ceil(5000 / (8 * mp.DT))
        assert len(bytes.fromhex(r["end5"])) == len(bytes.fromhex(r["end"])) == 32
        assert r["status"] in ("product", "return", "guard", "open")
        assert float(r["peak_eV"]) <= 0.1


def test_censor_prefixes() -> None:
    from experiments import mixed_box as box

    box.freeze_d("tail_REGISTRATION.md", box.TAIL_PIN)
    box.freeze_d("followup.tsv", box.FOLLOW_DATA)
    mid = {r["i"]: r for r in table("followup") if r["status"] == "open"}
    assert len(mid) == 8
    tail = table("tail")
    assert len(tail) == 8 and {r["i"] for r in tail} == set(mid)
    for r in tail:
        prior = mid[r["i"]]
        assert (r["end5"], r["end20"]) == (prior["end5"], prior["end"])
        assert (r["at5"], r["at20"]) == (prior["at5"], prior["terminal"])
        assert int(prior["tick"]) < int(r["tick"]) <= 8 * math.ceil(100000 / (8 * mp.DT))
        assert r["status"] in {"product", "return", "guard", "open"}
        assert float(r["peak_eV"]) <= 0.1
