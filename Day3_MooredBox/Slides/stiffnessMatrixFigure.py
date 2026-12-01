#!/usr/bin/env python3
"""
Slide figure: MoorDyn against the linear 6x6 stiffness matrix for the three
Day 3 solvers (waveIsoFoam, FloatStepper, HOS_FloatStepper).

    cd Day3_MooredBox/Slides
    python3 stiffnessMatrixFigure.py        # -> stiffnessMatrixComparison.png

Needs the six cases run (mooredBox and mooredBoxStiffnessMatrix in each of
HandsonExercise/waveIsoFoam, FloatStepper and HOS_FloatStepper). Prints the
surge, heave and pitch amplitudes, (max - min)/2 per wave period averaged
over t = 13.04-23 s, as in the "How good are the results?" slide.
"""
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools"))
from plotSixDoFMotion import from_postprocessing  # noqa: E402
from plotFloatStepper import read_state  # noqa: E402

CASES = os.path.join(HERE, "..", "HandsonExercise")
T = 1.993
T0, T1 = 23 - 5 * T, 23.0
SOLVERS = [("waveIsoFoam", "waveIsoFoam (sixDoF)"),
           ("FloatStepper", "FloatStepper"),
           ("HOS_FloatStepper", "HOS + FloatStepper")]


def motions(case):
    """t, surge [m], heave [m], pitch [deg] of a sixDoF or FloatStepper case."""
    r = from_postprocessing(case)
    if r is not None:
        t, com, pitch = r
        return t, com[:, 0] - com[0, 0], com[:, 2] - com[0, 2], pitch
    t, x, _, Q = read_state(case)
    return t, x[:, 0] - x[0, 0], x[:, 2] - x[0, 2], np.degrees(np.arctan2(Q[:, 2], Q[:, 0]))


def amplitude(t, y):
    a = [np.ptp(y[(t >= s) & (t < s + T)]) / 2 for s in np.arange(T0, T1 - 0.5 * T, T)]
    return np.mean(a)


def main():
    fig, ax = plt.subplots(3, 3, sharex=True, sharey="row", figsize=(11, 5.6))
    rows = ("surge [m]", "heave [m]", "pitch [deg]")
    print(f"{'':22s}" + "".join(f"{r:>22s}" for r in rows))
    for j, (folder, title) in enumerate(SOLVERS):
        amp = {}
        for model, label, style in (("mooredBox", "MoorDyn", "-"),
                                    ("mooredBoxStiffnessMatrix", "C matrix", "--")):
            t, *ys = motions(os.path.join(CASES, folder, model))
            w = (t >= T0 - 1) & (t <= T1)
            for i, y in enumerate(ys):
                ax[i, j].plot(t[w], y[w], style, color="C0" if model == "mooredBox" else "C1",
                              lw=1.4, label=label)
            amp[label] = [amplitude(t, y) for y in ys]
        for label in amp:
            print(f"{title + ' ' + label:22s}" + "".join(f"{a:22.4f}" for a in amp[label]))
        ratio = [c / m for c, m in zip(amp["C matrix"], amp["MoorDyn"])]
        print(f"{'  C / MoorDyn':22s}" + "".join(f"{r:22.2f}" for r in ratio))
        ax[0, j].set_title(title, fontsize=11)
    for i, r in enumerate(rows):
        ax[i, 0].set_ylabel(r)
    for a in ax.flat:
        a.grid(alpha=0.3)
    for a in ax[-1]:
        a.set_xlabel("time [s]")
    h, lab = ax[0, 0].get_legend_handles_labels()
    fig.legend(h, lab, loc="upper right", ncol=2, fontsize=10, frameon=False)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    out = os.path.join(HERE, "stiffnessMatrixComparison.png")
    fig.savefig(out, dpi=200)
    print("wrote", out)


if __name__ == "__main__":
    main()
