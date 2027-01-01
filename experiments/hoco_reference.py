"""RM-27h reference controls. Use only with the pinned, local MESMER tree."""
from __future__ import annotations

import argparse
import csv
import hashlib
import math
import re
from pathlib import Path
from xml.etree import ElementTree

SOURCE = "32f6a1f6c8019d4c005363ef15013d8b9538a94c38db5ec9063f46202fa8af0c"
XML = ("39045b4db7b89e56609aaf67a4be721678e6168a46364173c80ba072906814e0",
       "3d9b8a8b6d9f2b843b9c35be27b8c92fb772b45ad7cfecf06ce3e60316d4691a")
DIAG = "a15e2ce7df26f2cfd9e598dbcc3597e3225a9c47bd566d4b4d45eafd8e472a31"
CM = 0.00012398419843320026 * 96.48533212331002
FRAG = (2169.81358 + 3737.76) / 2


def check() -> None:
    if hashlib.sha256(Path("runs/2027-01-01_rm27h_diagnosis_REGISTRATION.md").read_bytes()).hexdigest() != DIAG:
        raise ValueError("diagnosis registration")


def inputs(raw: bytes, folder: Path) -> None:
    """Retain even the commented-out Eckart inputs. Only one WKB element is live."""
    check()
    if hashlib.sha256(raw).hexdigest() != SOURCE:
        raise ValueError("Blitz supplement")
    head = re.sub(r' (?:upper|lower|stepsize)="[^"]+"', '', raw.decode().replace('\r\n', '\n')).split('<me:PTs>')[0]
    folder.mkdir(parents=True, exist_ok=True)
    for i, (bath, t, p) in enumerate((("a", 667, 30.9), ("b", 800, 100))):
        full = head + f'''<me:PTs>
<me:PTpair units="Torr" P="{p}" T="{t}" precision="d"/>
</me:PTs></me:conditions>
<me:modelParameters>
<me:grainSize units="cm-1">35</me:grainSize>
<me:energyAboveTheTopHill>25.0</me:energyAboveTheTopHill>
</me:modelParameters>
<me:control>
<me:calcMethod name="simpleCalc"/>
<me:printGrainkfE/>
<me:calculateRateCoefficientsOnly/>
</me:control></me:mesmer>
'''
        if hashlib.sha256(full.encode()).hexdigest() != XML[i]:
            raise ValueError("RM-27f XML")
        off, n = re.subn(r'<me:tunneling\s+xsi:type="me:WKB">.*?</me:tunneling>', '', full, flags=re.S)
        if n != 1 or '<me:tunneling' in re.sub(r'<!--.*?-->', '', off, flags=re.S):
            raise ValueError("live tunnelling control")
        ext = off.replace('name="QMRotors"', 'name="ClassicalRotors"')
        both = ext.replace('me:HinderedRotorQM1D', 'me:HinderedRotorCM1D')
        states = off.replace("<bondRef>b1</bondRef>", "<bondRef>b1</bondRef><me:WriteStates/>")
        for tag, xml in (("on", full), ("off", off), ("states", states), ("external", ext), ("rotors", both),
                         ("continuum", both)):
            path = folder / f"{tag}_{bath}.xml"
            path.write_bytes(xml.encode())
            print(hashlib.sha256(path.read_bytes()).hexdigest(), path)


def origins(folder: Path) -> float:
    """Undo approximate differential ground energies. This is a sensitivity."""
    check()
    modes = (folder / "continuum_a.test").read_text()
    states = (folder / "states_a.test").read_text()
    # Identify rotor origins by energy, independently of species processing order.
    roots = sorted(float(x) for x in re.findall(r"Hindered rotor states \(cm-1\):b1\s+([\d.]+)", states))
    if len(roots) != 2 or not 90 < roots[0] < 120 or not 220 < roots[1] < 265:
        raise ValueError("rotor ground levels")
    z: list[float] = []
    for name, n, offset in (("HOCO", 5, roots[1]), ("HOCO_OH_TS", 4, roots[0]), ("HOCO_H_TS", 5, 0.)):
        line, = [line for line in modes.splitlines() if line.startswith(f"KB projected {name} ")]
        values = [float(s) for s in line.split()[4:]]
        if len(values) != n or not all(v > 0 for v in values):
            raise ValueError("projected modes")
        z.append(math.fsum(values) / 2 + offset)
    shift = z[0] - FRAG
    if not all(math.isclose(x, y, rel_tol=1.e-9) for x, y in zip(z, (4559.9, 3464.1165, 2763.875), strict=True)):
        raise ValueError("ground energies disagree with the pinned grid")
    print("Z/cm-1 well OH_TS H_TS fragments", *z, FRAG, "grain shift", shift / 35)
    for bath in "ab":
        data = re.sub(r"<!--.*?-->", "", (folder / f"continuum_{bath}.xml").read_text(), flags=re.S)
        for literal, ground in zip((" 107.10", "110.04"), z[1:], strict=True):
            key = f">{literal}</scalar>"
            if data.count(key) != 1:
                raise ValueError("unexpected energy origin")
            data = data.replace(key, f">{float(literal)+(z[0]-ground)*CM:.10f}</scalar>")
        (folder / f"bare_{bath}.xml").write_text(data)
    return shift


def continuum(src: Path) -> None:
    """Generate a separate optional projection. Never replace the stock executable or sources."""
    check()
    base = (src / "plugins/BeyerSwinehart.cpp").read_text()
    a = base.index("    // Implementation of the Beyer-Swinehart algorithm.")
    z = base.index("    pDOS->setCellDensityOfStates(cellDOS);", a)
    # Each classical oscillator has constant dN/dE = 1/nu. Cell-centred integral
    # of a piecewise constant input. Keep the original graining and rotations.
    code = """
    if (cellDOS.size() != MaximumCell) return false;
    ctest << "KB projected " << pMol->getName() << " (cm-1)";
    for (const double nu : VibFreq) ctest << " " << nu;
    ctest << endl;
    for (const double nu : VibFreq) {
      if (!(nu > 0.0)) return false;
      double before = 0.0;
      for (double& cell : cellDOS) {
        const double old = cell;
        cell = (before + 0.5*old)*env.CellSize/nu;
        before += old;
      }
    }
"""
    (src / "plugins/KBContinuum.cpp").write_text(base[:a]+code+base[z:])
    makefile = (src / "Makefile").read_text()
    if makefile.count("plugins/BeyerSwinehart.cpp") != 1:
        raise ValueError("MESMER build input")
    (src / "Makefile.kb").write_text(makefile.replace("plugins/BeyerSwinehart.cpp", "plugins/KBContinuum.cpp"))


def quadrature(raw: bytes, output: Path) -> None:
    """Independent inverse Laplace transform. No MESMER cell sums or level bins."""
    import numpy as np

    check()
    if hashlib.sha256(raw).hexdigest() != SOURCE:
        raise ValueError("Blitz supplement")
    doc = ElementTree.fromstring(raw)
    # Projected frequencies from the pinned run. R6 constants use the input.
    modes = ((612.712, 1075.03, 1253.42, 1882.48, 3804.67), (206.024, 653.281, 2130.28, 3729.88),
             (518.495, 639.684, 926.931, 1283.24, 2159.4))
    rot = ((.355234, .379699, 5.51315), (.213232, .226275, 3.69925), (.348733, .365484, 7.60879))
    ground = (4559.9, 3464.1165, 2763.875)
    # Internal free rotor times the angular mean of exp(-V/kT).
    hindered: list[tuple[float, np.ndarray]] = []
    for name in ("HOCO", "HOCO_OH_TS"):
        node = doc.find(f".//{{*}}molecule[@id='{name}']")
        if node is None:
            raise ValueError("molecule")
        pos = np.array([[float(a.attrib[k]) for k in ("x3", "y3", "z3")] for a in node.findall(".//{*}atom")])
        axis = pos[2]-pos[0]
        axis /= np.linalg.norm(axis)
        a, b = [mass*float(np.linalg.norm(np.cross(pos[j]-pos[0], axis)))**2
                for j, mass in ((1, 15.994914620), (3, 1.007825032))]
        v = [float(p.attrib["potential"])/CM for p in node.findall(".//{*}PotentialPoint")]
        if len(v) != 37:
            raise ValueError("rotor grid")
        # Periodic trigonometric interpolation including the Nyquist cosine.
        n = 4096
        coef = np.fft.rfft(v[:-1])/36
        coef[-1] *= .5
        hindered.append((16.85763*(1/a+1/b), np.fft.irfft(coef, n=n)*n))

    def count(j: int, energy: float, discrete: bool) -> float:
        # Discard common spin and symmetry. dN/dE for well, N for exits.
        norm = math.sqrt(math.pi/math.prod(rot[j]))
        power = 1.5-int(j == 0)
        if j < 2:
            inertia_b, potential = hindered[j]
            norm *= math.sqrt(math.pi/inertia_b)
            power += .5
        else:
            potential = np.zeros(1)
        # Discrete sensitivity: every oscillator tuple once. No zero shift.
        levels = [0.]
        if discrete:
            for mode in modes[j]:
                levels = [x+i*mode for x in levels for i in range(1+math.floor((energy-x)/mode))]
        else:
            power += len(modes[j])
            norm /= math.prod(modes[j])
        values = (float(np.mean(np.maximum(0., energy-x-potential)**power)) for x in levels)
        return norm*math.fsum(values)/math.gamma(power+1)

    with output.open("w", encoding="ascii", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow("model grain rho N5 N6 k5 k6 total".split())
        for tag in ("continuum", "bare", "discrete_well", "discrete_exits", "discrete_both"):
            for g in (315, 370, 425):
                energy = 35*g+17.5
                values: list[float] = []
                for j, level in enumerate((0., 107.10, 110.04)):
                    discrete = tag in ("discrete_both", "discrete_well" if j == 0 else "discrete_exits")
                    values.append(count(j, energy-level/CM+(ground[j]-FRAG if tag == "bare" else 0.), discrete))
                rho, n5, n6 = values
                k5, k6 = (.0299792458*n/rho for n in (n5, n6))
                writer.writerow((tag, g, rho, n5, n6, k5, k6, k5+k6))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="pinned MESMER build directory")
    parser.add_argument("supplement", nargs="?", type=Path, help="original file 55926925 to prepare inputs")
    parser.add_argument("integral", nargs="?", type=Path, help="only do independent quadrature, writing this TSV")
    args = parser.parse_args()
    if args.supplement is None:
        origins(args.root / "examples/kb")
    elif args.integral:
        quadrature(args.supplement.read_bytes(), args.integral)
    else:
        inputs(args.supplement.read_bytes(), args.root / "examples/kb")
        continuum(args.root / "src")
