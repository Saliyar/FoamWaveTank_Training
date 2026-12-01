#!/usr/bin/env python3
"""
Plot surge, heave and pitch of a waveIsoFoam sixDoFRigidBodyMotion case.

    python3 Tools/plotSixDoFMotion.py <case> [more cases] [-o motion.png]
    python3 Tools/plotSixDoFMotion.py caseA caseB --labels MoorDyn "C matrix"

Reads postProcessing/sixDoFState/*/sixDoFRigidBodyState.dat if the case has it
(sixDoFRigidBodyState function object), otherwise the "Centre of mass" and
"Orientation" lines the solver prints in log.waveIsoFoam*.
Surge and heave are measured from the initial centre of mass; pitch is the
rotation about +y in degrees. Needs numpy and matplotlib.
"""
import argparse
import glob
import os

import numpy as np
import matplotlib.pyplot as plt


def vec(line):
    return [float(a) for a in line[line.index("(") + 1:line.index(")")].split()]


def from_postprocessing(case):
    """Time, centre of mass (3), pitch [deg] from sixDoFRigidBodyState.dat."""
    files = glob.glob(os.path.join(case, "postProcessing", "sixDoFState", "*", "sixDoFRigidBodyState.dat"))
    if not files:
        return None
    rows = []
    for f in sorted(files, key=lambda p: float(os.path.basename(os.path.dirname(p)))):
        for line in open(f):
            if not line.startswith("#"):
                w = line.replace("(", " ").replace(")", " ").split()
                if len(w) >= 10:
                    rows.append([float(x) for x in w[:10]])
    d = np.array(rows)
    d = d[np.unique(d[:, 0], return_index=True)[1]]
    # columns: time, centreOfRotation(3), centreOfMass(3), rotationAngle(3) [deg]
    return d[:, 0], d[:, 4:7], d[:, 8]


def from_log(case):
    """Time, centre of mass (3), pitch [deg] from the solver log (last report per step)."""
    logs = sorted(glob.glob(os.path.join(case, "log.*Foam*")))
    if not logs:
        raise SystemExit(f"{case}: no sixDoFState output and no solver log")
    state, now, com = {}, None, None
    for log in logs:
        for line in open(log, errors="ignore"):
            s = line.strip()
            if s.startswith("Time = "):
                now = float(s.split()[2])
            elif now is not None and s.startswith("Centre of mass:"):
                com = vec(s)
            elif now is not None and s.startswith("Orientation:") and com is not None:
                Q = vec(s)
                state[now] = com + [np.degrees(np.arctan2(Q[2], Q[0]))]
    t = np.array(sorted(state))
    d = np.array([state[k] for k in t])
    return t, d[:, :3], d[:, 3]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cases", nargs="+")
    ap.add_argument("-o", "--out", default="sixDoFMotion.png")
    ap.add_argument("--labels", nargs="+", help="legend names (default: folder names)")
    a = ap.parse_args()
    if a.labels and len(a.labels) != len(a.cases):
        ap.error("give one label per case")

    fig, ax = plt.subplots(3, 1, sharex=True, figsize=(8, 7))
    for i, case in enumerate(a.cases):
        r = from_postprocessing(case)
        src = "postProcessing"
        if r is None:
            r, src = from_log(case), "log"
        t, com, pitch = r
        base = a.labels[i] if a.labels else os.path.basename(os.path.abspath(case))
        name = f"{base} ({src})"
        ax[0].plot(t, com[:, 0] - com[0, 0], label=name)
        ax[1].plot(t, com[:, 2] - com[0, 2], label=name)
        ax[2].plot(t, pitch, label=name)
        print(f"{name}: {len(t)} steps, t = {t[0]:g}-{t[-1]:g} s")

    for x, lab in zip(ax, ("surge [m]", "heave [m]", "pitch [deg]")):
        x.set_ylabel(lab)
        x.grid(alpha=0.3)
    ax[0].legend(fontsize=8)
    ax[-1].set_xlabel("time [s]")
    fig.tight_layout()
    fig.savefig(a.out, dpi=150)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
