"""NB differential driver. From root run PYTHONPATH=.:src python experiments/nb_recoil.py all."""
import argparse
import hashlib
import json
from pathlib import Path
from unittest.mock import patch

import numpy as np

from impl import dipole_recoil_ref as ref
from simtheory.contracts import walk_reaction as wr
from simtheory.contracts import walk_radiate as rad
from simtheory.contracts.dipole_recoil import Dipole
from simtheory.walk_radiate9 import launch
from simtheory.reaction_boundary import boundary, freeze

ROOT = Path(__file__).resolve().parents[1]
PINS = {
    "impl/dipole_recoil_ref.py": "d316f34f68c5bc496fc7a9463741a039f42ed91170e2848d3fe12bc18b7a4ef2",
    "runs/2026-12-28_nb_recoil_REGISTRATION.md": "4530c1bdd5d64f72f3e938a956115daa3deac4c6201f511b87f41e788eb2d959",
}


def pinned():
    for path, sha in PINS.items():
        ref.require(hashlib.sha256((ROOT/path).read_bytes()).hexdigest() == sha, path)
    freeze()


def digest(job, state):
    """Job LF then sorted key, dimensions, integer hex tokens, each LF-terminated."""
    h = hashlib.sha256((job + "\n").encode("ascii"))
    for name in sorted(state):
        x = np.asarray(state[name], object)
        h.update((name + "\n" + ",".join(map(str, x.shape)) + "\n").encode("ascii"))
        for item in x.flat:
            h.update((hex(item) + "\n").encode("ascii"))
    return h.hexdigest()


class Audit:
    def __init__(self, job):
        self.job = job
        self.bad = []
        self.count = self.ticks = 0
        self.last = None

    def check(self, tick, prod, oracle):
        if prod.keys() != oracle.keys():
            raise KeyError(prod.keys() ^ oracle.keys())
        self.count += len(prod)
        self.ticks += 1
        for name in sorted(prod):
            a, b = (np.asarray(v[name], object) for v in (prod, oracle))
            if a.shape != b.shape:
                self.bad.append([tick, name, "shape", a.shape, b.shape])
            elif not np.array_equal(a, b):
                mask = a != b
                k = int(np.argmax(mask))
                self.bad.append([tick, name, int(mask.sum()), k, hex(a.flat[k]), hex(b.flat[k])])
        self.last = prod, oracle
        if tick and tick % 16 == 0:
            print(self.job, "tick", tick, "field_diffs", len(self.bad), flush=True)

    def finish(self, expected):
        ref.require(self.ticks == expected, "coverage " + self.job)
        p, r = (digest(self.job, v) for v in self.last)
        print(json.dumps(dict(job=self.job, comparisons=self.ticks, fields=self.count,
                              differences=self.bad, production=p, reference=r),
                         sort_keys=True), flush=True)
        return not self.bad and p == r


def cold(p, q, charge=4, funded=True):
    n = p.shape[1]
    x = np.broadcast_to(np.arange(n)-n//2, (n, n)).astype(object)
    law = ref.Law((np.zeros_like(x), x % q), charge, funded)
    d = sum(i*i for i in p.flat)
    return ref.Native.cold(np.moveaxis(p, 0, 2), d, law, (16,) if n == 96 else ())


def overlap(a, b):
    """Passive XB-9 adapter. Resolve 2 Re and -2 Im of <a,b> by lag."""
    h = a.shape[-1]
    r = h//2
    c = []
    for j in range(h):
        val = (a[..., :h-j]*b[..., j:]).sum()
        if j:
            val -= (a[..., h-j:]*b[..., :j]).sum()
        c.append(val)
    re = [2*c[0]] + [c[j]-c[h-j] for j in range(1, r)]
    k = [-2*c[r]] + [-c[r-j]-c[r+j] for j in range(1, r)]
    return np.array([re, k], object)


class Charged:
    """Accounts at every height, with the old signed transcript derived separately."""
    def __init__(self, job, p, q, funded=True):
        self.audit = Audit(job)
        self.r = cold(p, q, funded=funded)
        self.law = rad.Radiator(q, p.shape[1], 0, True)
        self.s = wr.begin(self.law, p)
        self.fl = np.zeros(q//4, object)
        a = self.r
        self.re, self.k = overlap(a.psi, ref.flip(ref.coin(a.psi), a.links))
        self.initial = self.k*a.d
        self.z = np.zeros_like(self.fl)
        _, pm = ref.matter(a.psi, a.d)
        self.record(dict(J=a.E, H4=self.z, PF=a.mount, PM=ref.total(pm)), True)

    def record(self, report, accepted):
        s, r = self.s, self.r
        prod = {**vars(s.s), **{f"joint_{k}": v for k, v in vars(s).items() if k != "s"}}
        prod.update(admitted=int(accepted), funded=int(r.law.funded), q=self.law.q,
                    width=self.law.n, gauge=self.law.gauge, feedback=int(self.law.on),
                    bias=self.law.bias)
        d = r.d
        h, pw, pf = report["H4"], report["PM"], report["PF"]
        old_total = self.initial*16**r.t
        oracle = dict(t=r.t, d=d, psi=np.moveaxis(r.psi, 2, 0), links=r.links,
                      rho=r.rho-r.fixed, beta=r.fixed, e=r.E, b=r.b, a=r.a, j=report["J"],
                      re=self.re, k=self.k, field=h, support=old_total-d*self.k-h,
                      total=old_total, joint_m=r.m, joint_bank=r.bank, joint_pw=pw,
                      joint_pf=pf, joint_mount=r.mount,
                      joint_total=d*ref.total(r.m)+h+ref.total(r.bank),
                      joint_momentum=d*pw+pf+r.mount, q=2*r.psi.shape[-1],
                      width=r.psi.shape[0], gauge=0, feedback=1, bias=r.law.bias,
                      admitted=int(report.get("accepted", True)), funded=int(r.law.funded))
        if r.flux4:
            prod["flux16"], oracle["flux16"] = self.fl, r.flux4[16]
        if r.t and accepted:
            prod["field_impulse"] = wr.impulse(self.parent.s, s.s)
            oracle["field_impulse"] = ref.total(report["L"])
            prod["local_work"] = 2*wr.multiply(s.s.j, s.s.e+4*self.parent.s.e).sum(0)
            oracle["local_work"] = report["W4"]
            prod["coin_impulse"] = s.pw-4*self.parent.pw
            oracle["coin_impulse"] = ref.total(report["impulse"])
        self.audit.check(r.t, prod, oracle)

    def step(self):
        self.parent, a = self.s, self.r
        accepted = True
        try:
            self.s = wr.advance(self.law, self.parent, funded=a.law.funded)
        except wr.Unfunded:
            accepted = False
        self.r, report = a.step()
        if accepted != report["accepted"]:
            raise ArithmeticError((self.audit.job, a.t+1, "admission", accepted))
        if not accepted:
            ref.require(self.r is a and self.s is self.parent, "atomic rejection")
            _, pm = ref.matter(a.psi, a.d)
            self.record(dict(J=a.E, H4=self.z, PF=a.mount,
                             PM=ref.total(pm), accepted=False), False)
            return False
        self.re, self.k = 4*overlap(a.psi, self.r.psi)
        if self.r.flux4:
            self.fl = 16*self.fl + boundary(self.parent.s.e, self.s.s.e, self.s.s.b, 16, 4)
        self.record(report, True)
        return True


def native(q):
    x = Charged(f"N{q}", launch(q), q)
    # Repeat the driver's guide-only continuation until charge returns differently.
    branch = Audit(f"bias{q}")
    p = r = seen = None
    for t in range(1, 125):
        old, a = x.s.s, x.r
        ref.require(x.step(), "funded")
        if seen is None and not np.array_equal(a.law.bias, x.r.links):
            p, r, seen = old.psi, a.psi, t
        if r is not None:
            p = rad.hop(p, rad.shifts(x.law.bias))
            r = ref.flip(ref.coin(r), a.law.bias)
            cp, cr = 4*rad.weights(p).sum(0), 4*ref.norm(r).sum(axis=2)
            changed = not np.array_equal(cp, x.s.s.rho)
            branch.check(t, dict(t=t, d=x.s.s.d, psi=p, rho=cp, changed=int(changed)),
                         dict(t=x.r.t, d=x.r.d, psi=np.moveaxis(r, 2, 0), rho=cr,
                              changed=int(not np.array_equal(cr, x.r.rho-x.r.fixed))))
            if changed:
                print("bias", q, "first", seen, "return", t, flush=True)
                end, r = t, None
            elif t >= seen+4:
                raise ArithmeticError("no return")
    ref.require(seen is not None and r is None, "bias control")
    return all([x.audit.finish(125), branch.finish(end-seen+1)])


def controls(q):
    x = Charged(f"denied{q}", launch(q), q, funded=False)
    ref.require(not x.step(), "unexpected cold acceptance")
    ok = x.audit.finish(2)
    a, b, c = wr.rectangle(q)
    # Construct the initial alternating perimeter independently of rectangle().
    p = np.zeros((4, 2*q, 2*q, q//2), object)
    for i in range(0, q+1, 2):
        p[0 if i < q else 1, 0, i, 0] = 1
        p[2 if i else 1, 0, i, 0] = -1
        p[2 if i else 3, 2, i, 0] = 1
        p[0 if i < q else 3, 2, i, 0] = -1
    w = Charged(f"O{q}", p, q)
    for t, s in enumerate([a, b, c]):
        if t:
            ref.require(w.step(), "rectangle")
        for k, value in vars(s).items():
            ref.require(np.array_equal(value, getattr(w.s.s, k)), "rectangle "+k)
    return w.audit.finish(3) and ok


def neutral(q):
    """Observe actual neutral() at each end-of-step check without changing its math."""
    p = launch(q)
    law = rad.Radiator(q, 96, 0, True)
    r = cold(p, q, 0, False)
    log = Audit(f"neutral{q}")
    initial_m = ref.total(r.m)
    original, measure = wr.same, wr.mechanical
    local = None

    def capture(*args, **kwargs):
        nonlocal local
        local = measure(*args, **kwargs)
        return local

    def observe(v, t, report):
        d = v["d"]
        fields = dict(t=t, d=d, psi=v["p"], m=local, M=v["m"]*4**t, pw=v["pw"],
                      mount=v["mount"]*d, phases=v["phases"], start=v["start"])
        links = r.links
        expected = dict(t=r.t, d=r.d, psi=np.moveaxis(r.psi, 2, 0), m=r.m,
                        M=ref.total(r.m), pw=report["PM"], mount=r.mount,
                        phases=(-links[0], -links[1], ref.west(links[0]), ref.south(links[1])),
                        start=start)
        if t:
            fields.update(weights=v["w"], norm=v["norm"], outgoing=v["outgoing"])
            w = ref.norm(r.psi)
            expected.update(weights=np.moveaxis(w, 2, 0), norm=w.sum(axis=(0, 1, 2)),
                            outgoing=report["PM"])
        for name, data in dict(E=r.E, b=r.b, a=r.a, rho=r.rho, fixed=r.fixed,
                               bank=r.bank, work=r.work4, flux=r.flux4[16]).items():
            expected[name], fields[name] = data, np.zeros_like(data, dtype=object)
        log.check(t, fields, expected)

    def watch(left, right, reason):
        import sys
        nonlocal r
        original(left, right, reason)
        if reason == "neutral energy":
            frame = sys._getframe(1).f_locals
            r, report = r.step()
            observe(frame, frame["t"], report)

    s = law.start(p)
    start = ref.total(ref.matter(r.psi, r.d)[1])
    local = measure(s.psi, law.bias)
    pw = -wr.port_p(rad.weights(s.psi))
    observe(dict(p=s.psi, d=s.d, m=wr.sum_grid(local), pw=pw, mount=np.zeros_like(pw),
                 phases=rad.shifts(law.bias), start=pw), 0, dict(PM=start))
    with patch.object(wr, "same", watch), patch.object(wr, "mechanical", capture):
        m = wr.neutral(law, p, 124)
    ref.require(np.array_equal(m, initial_m), "neutral return")
    return log.finish(125)


def dipole(bias, g):
    """Compare in the oracle's unreduced units. Production cancels gcd(c,256)^2."""
    from math import gcd
    from simtheory.contracts import dipole_recoil as dr

    p = Dipole(bias, g)
    r = ref.Dipole.cold(160, bias, g, (8, 16))
    audit = Audit(f"D{bias}" + ("" if g else "_free"))
    fl, shift = {8: 0, 16: 0}, 0
    original = dr._impulse
    observed = {}

    def capture(e, b1, j, scale):
        observed["J"] = j
        observed["L"] = original(e, b1, j, scale)
        return observed["L"]

    def up(a, order=1):
        return np.asarray(a, object) << (order*shift)

    for t in range(129):
        if t:
            e0, d0 = p.e, p.d
            with patch.object(dr, "_impulse", capture):
                p.step()
            r, report = r.step()
            fac = gcd(bias*(512 + report["ell"]), 256)
            shift += 2*(fac.bit_length()-1)
            scale, rem = divmod(p.d, d0)
            ref.require(not rem, "integral production scale")
            for k in fl:
                fl[k] = fl[k]*scale**2 + boundary(e0, p.e, p.b, k, scale)
            pj, pl = observed["J"], observed["L"]
            rj, rl = report["J"], ref.total(report["L"])
        else:
            pj, pl = np.zeros_like(p.e), (0, 0)
            rj, rl = r.E, r.mount
            report = dict(H4=0, K=32, W2=0, PF=r.mount)
        prod = dict(bias=p.bias, g=p.charge, n=p.n, t=p.t, d=p.d << shift,
                    z=up(p.z), v=up(p.v), E=up(p.e), b=up(p.b),
                    rho=up(rad.div(p.e)), J=up(pj), L=up(pl, 2),
                    H4=up(2*p.field, 2), K2=up(p.kinetic, 2), W2=up(p.work, 2),
                    PF=up(p.pfield, 2), mount=up(p.support, 2), level=p.level,
                    flux4=up([fl[8], fl[16]], 2))
        oracle = dict(bias=r.guide, g=r.g, n=len(r.b), t=r.t, d=r.d, z=r.z, v=r.v,
                      E=r.E, b=r.b, rho=r.rho, J=rj, L=rl, H4=report["H4"],
                      K2=2*report["K"], W2=report["W2"], PF=report["PF"],
                      mount=r.mount, level=256*(r.d*r.d-r.v@r.v)//(r.d*r.d),
                      flux4=[r.flux4[8], r.flux4[16]])
        audit.check(t, prod, oracle)
    print(audit.job, "terminal scale ratio 2^", shift, flush=True)
    return audit.finish(129)


def main():
    jobs = {f"{name}{q}": (fn, q) for q in (16, 32)
            for name, fn in [("N", native), ("control", controls), ("neutral", neutral)]}
    jobs.update({f"D{bias}": (dipole, bias, 1) for bias in (15, 20)})
    jobs.update({f"free{bias}": (dipole, bias, 0) for bias in (15, 20)})
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job", choices=["all", *jobs])
    choice = parser.parse_args().job
    pinned()
    outcomes = [fn(*args) for name, (fn, *args) in jobs.items() if choice in ("all", name)]
    return 0 if outcomes and all(outcomes) else 1


if __name__ == "__main__":
    raise SystemExit(main())
