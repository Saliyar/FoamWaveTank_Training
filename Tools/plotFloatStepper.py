#!/usr/bin/env python3
"""
Plot the body motion written by the FloatStepper floaterStateWriter function object.

    python3 Tools/plotFloatStepper.py <case> [more cases] [-o floatStepper.png]
    python3 Tools/plotFloatStepper.py caseA caseB --labels MoorDyn "C matrix"

Reads postProcessing/floaterMotion/*/*StateWriter.dat (blocks of "Time = ...",
"Centre of rotation : (...)", "Velocity", "Orientation", ...).
Plots surge and heave (from the initial centre of rotation), pitch (rotation
about +y, degrees) and the surge/heave velocities. Needs numpy and matplotlib.
"""
import argparse
import glob
import os

import numpy as np
import matplotlib.pyplot as plt


def vec(line):
    return [float(a) for a in line[line.index("(") + 1:line.index(")")].split()]


def read_state(case):
    files = glob.glob(os.path.join(case, "postProcessing", "floaterMotion", "*", "*StateWriter.dat"))
    if not files:
        raise SystemExit(f"{case}: no postProcessing/floaterMotion/*/*StateWriter.dat")
    state, now = {}, None
    for f in sorted(files, key=lambda p: float(os.path.basename(os.path.dirname(p)))):
        for line in open(f):
            if line.startswith("Time = "):
                now = float(line.split()[2])
                state[now] = {}
            elif ":" in line and now is not None:
                state[now][line.split(":")[0].strip()] = vec(line)
    t = np.array(sorted(state))
    get = lambda k: np.array([state[s][k] for s in t])
    return t, get("Centre of rotation"), get("Velocity"), get("Orientation")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cases", nargs="+")
    ap.add_argument("-o", "--out", default="floatStepperMotion.png")
    ap.add_argument("--labels", nargs="+", help="legend names (default: folder names)")
    a = ap.parse_args()
    if a.labels and len(a.labels) != len(a.cases):
        ap.error("give one label per case")

    fig, ax = plt.subplots(4, 1, sharex=True, figsize=(8, 9))
    for i, case in enumerate(a.cases):
        t, x, v, Q = read_state(case)
        pitch = np.degrees(np.arctan2(Q[:, 2], Q[:, 0]))
        name = a.labels[i] if a.labels else os.path.basename(os.path.abspath(case))
        c = f"C{i}"     # one colour per case in every panel
        ax[0].plot(t, x[:, 0] - x[0, 0], c, label=name)
        ax[1].plot(t, x[:, 2] - x[0, 2], c, label=name)
        ax[2].plot(t, pitch, c, label=name)
        ax[3].plot(t, v[:, 0], c, label=f"{name} u")
        ax[3].plot(t, v[:, 2], c, ls="--", label=f"{name} w")
        print(f"{name}: {len(t)} steps, t = {t[0]:g}-{t[-1]:g} s")

    for x_, lab in zip(ax, ("surge [m]", "heave [m]", "pitch [deg]", "velocity [m/s]")):
        x_.set_ylabel(lab)
        x_.grid(alpha=0.3)
    ax[0].legend(fontsize=8)
    ax[3].legend(fontsize=8)
    ax[-1].set_xlabel("time [s]")
    fig.tight_layout()
    fig.savefig(a.out, dpi=150)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
