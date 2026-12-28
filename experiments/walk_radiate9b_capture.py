"""Passive XB-9 accounting plus independent checkerboard evolutions. CPython 3.12."""

from hashlib import sha256
import json
from pathlib import Path
import pickle
import sys

import numpy as np

from experiments import walk_radiate9 as old
from simtheory.contracts import walk_radiate as r
from simtheory.contracts.walk_waves import require

PLAN = old.PLAN.with_name("2026-12-27_walk_radiate9b_REGISTRATION.md")
PIN = "a2eadf48e0028399c221e1aa9e244a44596854b344e21bafa13692e7d6815ee1"
ROOT = Path("xb9b_records")


def freeze():
    old.freeze()
    require(sha256(PLAN.read_bytes()).hexdigest() == PIN, "9b registration")
    require((r.RULE, old.SIZE, old.STOP) == (0x52500008, 96, 124), "configuration")


def parity(p, t):
    out = p.copy()
    mask = (np.indices(p.shape[1:3]).sum(0) + t) % 2 == 1
    out[:, mask] = -p[:, mask]
    return out


def state_hash(s, partner):
    # Fixed array order. Lists of Python ints avoid addresses and object aliases.
    h = sha256()
    for a in (parity(s.psi, s.t) if partner else s.psi, s.rho, s.beta, s.j, s.e, s.b, s.a, s.links):
        h.update(pickle.dumps(a.tolist(), protocol=5))
    return h.hexdigest()


def longitudinal(f):
    """Periodic orthogonal projection on discrete gradients, excluding DC."""
    n = f.shape[-1]
    k = np.exp(2j * np.pi * np.fft.fftfreq(n)) - 1
    g = np.stack(np.broadcast_arrays(k[None, :], k[:, None]))
    lam = (abs(g) ** 2).sum(0)
    lam[0, 0] = 1
    phi = (g.conj() * np.fft.fft2(f)).sum(0) / lam
    return np.fft.ifft2(g * phi).real


def observe(law, s, before, work, switch, partner):
    d = s.d
    z = np.zeros_like(s.k)
    rev, changed = z, 0
    if before is not None:
        require(np.array_equal(s.beta, 4 * before.beta), "fixed countercharge")
        require(np.array_equal(s.field - 16 * before.field, -work), "W")
        require(np.array_equal(s.k - 4 * before.k, switch), "L")
        require(np.array_equal(s.support - 16 * before.support, work - d * switch), "S")
        changed = int(np.count_nonzero(before.links != s.links))
        if changed:
            rev = r.switching(before.psi, before.links, (2 * before.links - s.links) % law.q)
    # The reflected operator acts only on a copy of the old state for diagnosis.
    obs = dict(t=s.t, D=d, changed=changed, state=state_hash(s, partner) if law.on else "")
    for key, vec in zip(
        ("K", "R", "H", "S", "T", "W", "L", "M"),
        (s.k, s.re, s.field, s.support, s.total, work, switch, rev),
        strict=True,
    ):
        obs[key] = list(map(int, vec))
    if not partner:
        e = old.physical(s.e, d)
        j = old.physical(s.j, d)
        el = longitudinal(e)
        obs["HL"] = float((el * el).sum() / 2)
        obs["H0"] = float((e.mean((1, 2)) ** 2).sum() * law.n**2 / 2)
        em = (e + old.physical(before.e, before.d)) / 2 if before else e
        obs["WL"] = float((j * longitudinal(em)).sum())
        obs["Wdirect"] = float((j * em).sum())
        a = old.physical(s.a, d)
        al = longitudinal(a)
        obs["aLmax"] = float(abs(al).max())
        obs["aNmax"] = float(abs(a - al).max())
        obs["amax"] = float(abs(a).max())
        if changed:
            idx = s.links != before.links
            obs["at_change"] = [[float(x), float(y)] for x, y in zip(a[idx], al[idx], strict=True)]
        yy, xx = np.indices(e.shape[1:]) - law.n // 2
        center = (old.physical(s.rho, 4 * d) * (xx + 1j * yy)).sum()
        obs["center"] = [float(center.real), float(center.imag)]
    name = "partner" if partner else ("on" if law.on else "off")
    path = ROOT / f"{law.q}-{name}.jsonl"
    with path.open("a" if s.t else "w", encoding="ascii") as stream:
        stream.write(json.dumps(obs, separators=(",", ":"), allow_nan=False) + "\n")


def trace(partner):
    # Observe the implementation's local work terms at return. No writes to its
    # frames, its methods, the original runner or the propagated arrays.
    def watch(frame, event, result):
        if event != "return" or result is None:
            return
        code = frame.f_code
        if code is r.Radiator.step.__code__ or code is r.Radiator.start.__code__:
            f = frame.f_locals
            law = f["self"]
            if law.gauge == 0:
                if result.t:
                    observe(law, result, f["s"], f["work"], f["switch"], partner)
                else:
                    z = np.zeros_like(result.k)
                    observe(law, result, None, z, z, partner)

    sys.setprofile(watch)


def run_partner(q):
    freeze()
    trace(True)
    law = r.Radiator(q, old.SIZE, 0, True)
    state = law.start(parity(old.launch(q), 0))
    for _ in range(old.STOP):
        state = law.step(state)
    sys.setprofile(None)
    print(f"partner q={q} gauge=A ON ticks={state.t} D0={state.d // 4**state.t}")


if __name__ == "__main__":
    freeze()
    ROOT.mkdir(exist_ok=True)
    if sys.argv[1:] == ["reference"]:
        # Linux fork workers inherit the observer. stdout is old.run's own.
        import multiprocessing as mp

        mp.set_start_method("fork", force=True)
        trace(False)
        old.run()
        sys.setprofile(None)
    elif sys.argv[1:] in (["16"], ["32"]):
        run_partner(int(sys.argv[1]))
    else:
        raise SystemExit("use reference, 16 or 32")
