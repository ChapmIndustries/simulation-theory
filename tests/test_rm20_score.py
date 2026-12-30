"""Off-ledger RM-20 arithmetic and rejection of corrupted scorer inputs."""

import math
from pathlib import Path

import pytest

from experiments import rm20_score as s
from experiments.reactive_md_rm15 import RAW, WITH_DIGEST, initial_state, launch


@pytest.mark.parametrize("side,expected", [
    (32, 3.791824559185681e-13),
    (20, 1.468774427504219e-12),
    (14, 3.972831631293015e-12),
])
def test_troe_1500(side: int, expected: float) -> None:
    # Independent route: convert k0 by NA**2 before multiplying by
    # number density, then F = 0.5**(1 / (1 + (z/d)**2)).
    pr, kinf, rate = s.troe(4e24 / side**3)
    assert math.isclose(kinf, 1.97772347466641e-10, rel_tol=1e-13)
    assert math.isclose(rate, expected, rel_tol=1e-13)
    assert 0 < rate < kinf * pr / (1 + pr)
    assert s.troe(0) == (0, kinf, 0)
    with pytest.raises(ValueError):
        s.troe(-1)


def test_joint_gate_and_all_starts_in_denominator() -> None:
    hit = s.Argon(0.4, s.HORIZON + 2, 2, 12, s.WAIT, 1, 1, -5.128, 0.5, 1, -0.001)
    hit.check()
    with pytest.raises(ValueError, match="clock"):
        hit._replace(ticks=s.HORIZON + 1).check()
    for corrupted in (hit._replace(complete=0), hit._replace(ar_tick=-1), hit._replace(clear=0),
                      hit._replace(duration=s.WAIT - 1), hit._replace(internal=-5.127), hit._replace(hit=0)):
        with pytest.raises(ValueError, match="gates"):
            corrupted.check()
    miss = hit._replace(impact=2.8, complete=0, contact=-1, ar_tick=-1, hit=0, duration=0)
    miss.check()
    score = s.argon(20, [hit, miss])
    assert score["n"] == 2 and score["horizon"] == score["then_bound"] == 1
    assert score["k"] == s.scale(2, 1500) / 2
    assert score["outer"] == 1 and score["outer_hits"] == 0
    assert score["ref"] == s.troe(5e20)[2]


def test_hit_boundary_and_uncertainty_are_distinct() -> None:
    start = s.Observation(1.0, 0.1, 4 * s.WAIT, 1, 1, 2, 64, 64, 64, s.WAIT, 0, 1, 0, 0, 0.0)
    miss = s.Observation(5.1, 0.2, 1, 0, -1, -1, 0, 0, 0, 0, 0, 0, 0, 0, 0.0)
    for h, passed in ((18, 0), (19, 1), (73, 1), (75, 1), (76, 0)):
        score = s.channel6(12, [start] * h + [miss] * (1450 - h))
        assert score["capture"] == score["separated"] == score["hits"] == h
        assert score["point_in2"] == passed and score["wholly_in2"] == 0
        assert score["intact_escape"] == 1450 - h and score["return_after_capture"] == 0
        assert score["ref"] == 1.54e-8 * math.exp(-8810 / 1500)


def test_discordance_orientation() -> None:
    a = [False, True, False, True, True]
    b = [False, False, True, True, False]
    pair, = s.pairs("retain_law", {13: a, 12: b})
    assert pair == dict(measure="retain_law", A=13, B=12, neither=1, only_A=2, only_B=1, both=1,
                        delta_B_minus_A=-0.2)


def test_case4_optional_digests(tmp_path: Path) -> None:
    path = tmp_path / "starts.tsv"
    assert s.LAWS == (9, 13, 12)
    digest = initial_state(launch(9, 4, 1500, 0)[0])[0]
    rows = [[str(law), "4", "1500", "0", *(["0"] * (len(RAW) - 4))] for law in s.LAWS]

    def write(value: str | None) -> None:
        extra = [] if value is None else [value]
        header = RAW if value is None else WITH_DIGEST
        path.write_text("\t".join(header) + "\n" + "".join("\t".join(r + extra) + "\n" for r in rows))

    for value in (None, digest):
        write(value)
        assert [r for _, _, r in s.rows(path, RAW, s.LAWS, 1)] == rows
    for bad in ("0" * 64, digest[:-1]):
        write(bad)
        with pytest.raises(ValueError, match="start_sha256"):
            list(s.rows(path, RAW, s.LAWS, 1))
    rows[2][0] = "11"
    write(digest)
    with pytest.raises(ValueError, match="unexpected"):
        list(s.rows(path, RAW, s.LAWS, 1))


def test_require_complete_unique_grid(tmp_path: Path) -> None:
    path = tmp_path / "grid.tsv"
    header = "\t".join(s.AR) + "\n"
    row = "5\t32\t1500\t0" + "\t0" * (len(s.AR) - 4) + "\n"
    for lines in (row, row + row, row.replace("\t32", "\t31"), row.replace("1500", "1501")):
        path.write_text(header + lines)
        with pytest.raises(ValueError):
            list(s.rows(path, s.AR, (32,), 2))
