"""RM-27h. No compiler, shared library, MESMER installation or network needed."""
from __future__ import annotations

import csv
import hashlib
import math
from fractions import Fraction
from pathlib import Path
from xml.etree import ElementTree

import pytest

from experiments import carbon as ex
from experiments import hoco_reference as ref


def table(name: str) -> list[dict[str, str]]:
    with Path(f"{ex.KB}_{name}.tsv").open(encoding="ascii") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def compare(expected: Path, actual: Path) -> None:
    with expected.open() as a, actual.open() as b:
        for left, right in zip(csv.reader(a, delimiter="\t"), csv.reader(b, delimiter="\t"), strict=True):
            for x, y in zip(left, right, strict=True):
                if x != y:
                    assert math.isclose(float(x), float(y), rel_tol=2e-11, abs_tol=1.e-25)


def test_classical_energy_zero_and_interpolation() -> None:
    # Grain-315 worked example. The change of origin moves the well and both saddles.
    shift = (612.712+1075.03+1253.42+1882.48+3804.67)/2+245.744-(2169.81358+3737.76)/2
    assert math.isclose(shift/35, float(ex.KB_SHIFT), abs_tol=1e-11)
    assert math.isclose(104.62+shift*ref.CM, 123.83338073392434)
    w = Fraction(3111321, 3500000)
    a = (1-w)*15_687_400_000+w*16_842_900_000
    b = (1-w)*73_985_300+w*83_421_000
    rates = ex.kb_targets()
    assert rates[315] == ((a+b)/10**12, b/(a+b))
    for g, k in zip(ex.IE_GRAINS, (.01679695355916, .26598947262906, 1.23903906048694), strict=True):
        assert math.isclose(float(rates[g][0]), k, rel_tol=2e-12)


def test_bath_control_and_wkb() -> None:
    data = {(r["model"], int(r["grain"])): r for r in table("mesmer")}
    assert len(data) == 21
    for (_, g), r in data.items():
        for key in ("R5_s", "R6_s"):
            k = Fraction(r[key])
            assert k > 0 and abs(Fraction(r["check_"+key])-k) <= k/100
        for key in ("E_cm1", "check_E_cm1"):
            assert Fraction(r[key])//35 == g
    for g in ex.IE_GRAINS:
        orig, off = data["on", g], data["off", g]
        assert orig["R5_s"] == off["R5_s"]
        assert 0 < float(off["R6_s"]) < float(orig["R6_s"])
        assert Fraction(off["R5_s"]) > 3*Fraction(table("comparison")[ex.IE_GRAINS.index(g)]["k26"])*10**12


def test_state_counts() -> None:
    rows = {(r["model"], int(r["grain"])): r for r in table("integral")}
    me = {(r["model"], int(r["grain"])): r for r in table("comparison")}
    for g in ex.IE_GRAINS:
        for tag, alt in (("bare", "bare"), ("continuum", "continuum"), ("discrete_both", "rotors")):
            r = rows[tag, g]
            k = .0299792458*(float(r["N5"])+float(r["N6"]))/float(r["rho"])
            assert math.isclose(float(r["total"]), k, rel_tol=1e-12)
            assert math.isclose(k, float(me[alt, g]["total"]), rel_tol=.025)
        base, well, ts, both = [float(rows[key, g]["total"]) for key in
                                ("continuum", "discrete_well", "discrete_exits", "discrete_both")]
        assert well < base < both < ts
        assert math.isclose(base*both, well*ts, rel_tol=2e-12)


def test_rrkm_recalculation(tmp_path: Path) -> None:
    pytest.importorskip("scipy")
    from experiments import carbon_surface as surface

    prefix = tmp_path / "control"
    Path(f"{prefix}_comparison.tsv").write_bytes(Path(f"{ex.KB}_comparison.tsv").read_bytes())
    surface.rrkm26(prefix)
    compare(Path(f"{ex.KB}_rrkm.tsv"), Path(f"{prefix}_rrkm.tsv"))
    rows = {(r["origins"], int(r["grain"])): r for r in table("rrkm") if r["states"] == "Jsum"}
    for g, reference in zip(ex.IE_GRAINS, (.2084989465, 2.9735223479, 12.5959589546), strict=True):
        base = rows["law26", g]
        assert math.isclose(float(base["k"]), reference, rel_tol=1e-8)
        assert float(rows["reserve_well", g]["k"]) > float(base["k"]) > float(rows["release_well", g]["k"])
        for key in ("reserve_well", "reserve_relative", "release_well", "release_relative"):
            assert math.isclose(float(base["H_frac"]), float(rows[key, g]["H_frac"]), rel_tol=1e-12)
        # J=0, explicit two-well sum with no inertia factor.
        with Path(f"{ex.JE}_26_sites.tsv").open() as f:
            sites = {r["label"]: r for r in csv.DictReader(f, delimiter="\t")}
        energy = (g*35+17.5)*ref.CM-104.62
        weights: list[float] = []
        for name in ("relax_trans", "relax_cis", "TS1", "TS2"):
            s = sites[name]
            nu = [float(s[f"w{i}"]) for i in range(1, 7)]
            weights.append((energy-4.184*float(s["kcal_mol"]))**5/math.prod(v for v in nu if v > 0))
        j0, = [r for r in table("rrkm") if (r["states"], r["origins"], int(r["grain"])) == ("J0", "law26", g)]
        assert math.isclose(float(j0["k"]), .0299792458*sum(weights[2:])/sum(weights[:2]), rel_tol=1.e-11)


def test_reject_bad_inputs(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    with pytest.raises(ValueError, match="supplement"):
        ref.inputs(b"<me:mesmer/>", tmp_path)
    for g, i in ((314, 0), (315, -1), (370, 960), (425, True)):
        with pytest.raises(ValueError, match="address"):
            ex.kb_seed(g, i)
    with pytest.raises(ValueError, match="isolated"):
        ex.je_run(tmp_path/"wrong", 1, False, kb=True)
    inc = tmp_path / "cut.tsv"
    inc.write_text("\t".join(ex.IE_FIELDS)+"\n")
    with pytest.raises(ValueError):
        ex.kb_score(inc, tmp_path/"bad")
    for key in ("KB_REF", "KB_PIN"):
        with monkeypatch.context() as m:
            m.setattr(ex, key, "0"*64)
            with pytest.raises(ValueError, match="pin"):
                ex.kb_targets()


def test_extract_displaced_grains(tmp_path: Path) -> None:
    test = tmp_path/"data.test"
    block = "k_f(e) grains for R{}:\n{{\n12617.5 1e10\n12652.5 2e10\n}}\n"
    test.write_text(block.format(5)+block.format(6))
    assert set(ex._ie_extract(test, (360, 361))) == {360, 361}
    with pytest.raises(ValueError):
        ex._ie_extract(test)
    test.write_text(block.format(5)+block.format(6).replace("12617.5", "12617.4"))
    with pytest.raises(ValueError):
        ex._ie_extract(test, (360, 361))


def test_35_cm_grains_in_both_baths(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # Stand-in supplement with one live WKB element. Pin the two expected
    # 35 cm^-1 documents independently. Keep the real digest checks active.
    raw = (b'<me:mesmer xmlns:me="urn:test" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
           b'<me:tunneling xsi:type="me:WKB">1</me:tunneling>'
           b'<me:conditions><me:PTs></me:PTs></me:conditions></me:mesmer>')
    monkeypatch.setattr(ref, "SOURCE", hashlib.sha256(raw).hexdigest())
    monkeypatch.setattr(ref, "XML", (
        "52c970af87f5c5a8c4f1084ea5f515ef01969763e1144393134afe60b283f281",
        "d8b74215c5b63dff737b2f8d57d4e40c2df0ee77e650d172b2b69eb45c51fc17",
    ))
    ref.inputs(raw, tmp_path)
    for bath, temp in (("a", "667"), ("b", "800")):
        for tag in ("on", "off"):
            root = ElementTree.parse(tmp_path/f"{tag}_{bath}.xml").getroot()
            grain, = root.findall(".//{urn:test}grainSize")
            assert (grain.get("units"), grain.text) == ("cm-1", "35")
            pair, = root.findall(".//{urn:test}PTpair")
            assert pair.get("T") == temp
            assert len(root.findall(".//{urn:test}tunneling")) == int(tag == "on")


def _projection(tmp_path: Path, rotor: str, mode: str) -> None:
    (tmp_path/"states_a.test").write_text("Hindered rotor states (cm-1):b1\n104.384\n"
                                         f"Hindered rotor states (cm-1):b1\n{rotor}\n")
    (tmp_path/"continuum_a.test").write_text(
        "KB projected HOCO_OH_TS (cm-1) 206.024 653.281 2130.28 3729.88\n"
        f"KB projected HOCO (cm-1) {mode} 1075.03 1253.42 1882.48 3804.67\n"
        "KB projected HOCO_H_TS (cm-1) 518.495 639.684 926.931 1283.24 2159.4\n")
    for bath in "ab":
        (tmp_path/f"continuum_{bath}.xml").write_text(
            "<scalar> 107.10</scalar><scalar>110.04</scalar><!-- <scalar>110.04</scalar> -->")


def test_rotor_above_250_with_fixed_origin(tmp_path: Path) -> None:
    # Increase the rotor by 10 and reduce the harmonic half-sum by 10.
    _projection(tmp_path, "255.744", "592.712")
    assert math.isclose(ref.origins(tmp_path), 1606.11321, rel_tol=1.e-12)
    _projection(tmp_path, "265", "574.2")
    with pytest.raises(ValueError, match="rotor"):
        ref.origins(tmp_path)


def test_resolved_ground_energy_tolerance(tmp_path: Path) -> None:
    # A 2e-6 shift in 4559.9 is 4.39e-10 relative. A 1e-5 shift is too large.
    _projection(tmp_path, "245.744", "612.712004")
    assert math.isclose(ref.origins(tmp_path), 1606.113212, rel_tol=1.e-12)
    _projection(tmp_path, "245.744", "612.71202")
    with pytest.raises(ValueError, match="ground energies"):
        ref.origins(tmp_path)


def test_projected_origins(tmp_path: Path) -> None:
    _projection(tmp_path, "245.744", "612.712")
    assert math.isclose(ref.origins(tmp_path), 1606.11321, rel_tol=1.e-12)
    for bath in "ab":
        text = (tmp_path/f"bare_{bath}.xml").read_text()
        levels = [float(s.partition("</scalar>")[0]) for s in text.split("<scalar>")[1:]]
        assert math.isclose(levels[0], 123.83338073392434-3.624899055069221, rel_tol=1.e-10)
        assert math.isclose(levels[1], 123.83338073392434+7.691849521199746, rel_tol=1.e-10)
    (tmp_path/"states_a.test").write_text("")
    with pytest.raises(ValueError, match="rotor"):
        ref.origins(tmp_path)


def test_seed_domain_and_law() -> None:
    seeds = {ex.kb_seed(g, i) for g in ex.IE_GRAINS for i in range(960)}
    assert len(seeds) == 2880
    assert seeds.isdisjoint(seed(g, i) for seed in (ex.ie_seed, ex.je_seed)
                             for g in ex.IE_GRAINS for i in range(320))
    for g in ex.IE_GRAINS:
        f, _ = ex._shell(g, 27820270101*10**7+1000*g, ex.he.EscapeFrame)
        assert f.identity == (b"st-chem-v25", 0x434D0019, 26)
        assert math.isclose(float(f.energy()), ex.ie_energy(g), rel_tol=0., abs_tol=1e-8)
        assert f.momentum() == (0, 0, 0)
        assert f.step().undo() == f


def test_only_total_rates_vote(tmp_path: Path) -> None:
    # One hundred H exits at a common exposure. A failed branch cannot veto a valid rate.
    rows = [{"status": "1", "ticks": "16000", "occupied": "100", "first": "100", "spells": "1",
             "L_hbar": "30"} for _ in range(100)]
    k = Fraction(10)/Fraction(str(ex.qct.DT))
    for ratio, decision in ((Fraction(1, 3), "PASS"), (Fraction(3), "PASS"), (Fraction(301, 100), "FAIL"),
                            (Fraction(333, 1000), "FAIL")):
        result = ex._decay_tables({315: rows}, tmp_path/"demo", {315: (k/ratio, Fraction(1, 20))},
                                  escape=True, kb=True)
        assert result == decision


def test_frozen_cohort(tmp_path: Path) -> None:
    raw = Path(f"{ex.KB}_raw.tsv")
    assert hashlib.sha256(raw.read_bytes()).hexdigest() == "4c281314603c8b588da09b1b72798228aec0530d19ca1142181da7cbe6bd955d"
    out = tmp_path / "score"
    decision = ex.kb_score(raw, out)
    for name in ("gate", "angular", "sensitivity"):
        compare(Path(f"{ex.KB}_{name}.tsv"), Path(f"{out}_{name}.tsv"))
    dt = Fraction("0.00994190010816349")/1000
    failed = False
    rows = table("raw")
    assert len(rows) == len({r["start_root"] for r in rows}) == 2880
    for row, g in zip(table("gate"), (315, 370, 425), strict=True):
        starts = [r for r in rows if int(r["grain"]) == g]
        assert len(starts) == 960
        for i, r in enumerate(starts):
            assert int(r["seed"]) == 27820270101*10**7+1000*g+i
            if r["status"] == "2":
                assert int(r["ticks"]) == 1609350
        alive = sum(int(r["occupied"]) for r in starts)
        k = sum(r["status"] != "2" for r in starts)/(dt*alive)
        ratio = k/ex.kb_targets()[g][0]
        assert math.isclose(float(row["ratio"]), float(ratio), rel_tol=1e-12)
        failed |= not 1 <= 3*ratio <= 9
    assert decision == ("FAIL" if failed else "PASS")
    with pytest.raises(ValueError):
        ex.ie_read(raw, escape=True)
    for key, bad in (("seed", "0"), ("ticks", "1609351"), ("drift_Q40", str(2**40)), ("energy_eV", "nan")):
        with pytest.raises(ValueError):
            ex._ie_validate(dict(rows[0], **{key: bad}), 315, 0, escape=True, kb=True)
