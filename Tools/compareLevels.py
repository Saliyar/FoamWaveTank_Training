#!/usr/bin/env python3
"""
Day 4 level study: plain waveIsoFoam against SWENSE on the meshes L0 .. L4.

    python3 Tools/compareLevels.py <folder with plain_L<k> and SWENSE_L<k>>
    python3 Tools/compareLevels.py . --plot levels.png --series series.png --csv levels.csv
    python3 Tools/compareLevels.py . --periods 10          # shorter window
    python3 Tools/compareLevels.py plain_L2 SWENSE_L2      # chosen cases

For every case it prints, over the last 25 wave periods of the run (--periods,
or --start/--end):

    pitch     mean, first and second harmonic [deg]
    surge     first harmonic [mm]
    heave     first harmonic [mm]
    wave      crest / trough [mm] at one gauge (--gauge, default x = -0.25 m)
    cost      time steps, cores, core-hours (ExecutionTime of the log x cores)

The harmonics are a least-squares fit of  mean + trend + cos/sin at T and T/2
(T from --T, default 1.993 s). Judge the pitch by mean, first and second
harmonic together. Short windows early in the run (13-23 s) are not reliable:
the pitch settles slowly.

The gauge: on the coarse levels the gauges away from the box sit in large
cells and misread the surface (L0: all gauges but x = +-0.25 m; L1: x = -2,
-1.5, -1 m). x = -0.25 m is in the refined zone on every level; it also sees
the wave reflected by the box.

Needs numpy (matplotlib for --plot and --series).
"""
import argparse
import glob
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from waveStats import read_waves2foam  # noqa: E402
from plotSixDoFMotion import from_postprocessing  # noqa: E402

# Experiment BOX3 (Wu et al. 2019), settled regular-wave response
EXP = {"pitch mean": 0.37, "pitch h1": 3.17, "pitch h2": 1.62, "surge h1": 109.1, "heave h1": 54.7}
THEORY = (73.0, -47.0)      # Stokes II crest / trough [mm], H = 0.1195 m


def harmonics(t, y, t0, t1, T):
    """Mean and the amplitudes at T and T/2 of y in [t0, t1]."""
    w = (t >= t0) & (t <= t1)
    tt, yy = t[w], y[w]
    om = 2 * np.pi / T
    tm = tt - 0.5 * (t0 + t1)
    A = np.column_stack([np.ones_like(tt), tm, np.cos(om * tt), np.sin(om * tt),
                         np.cos(2 * om * tt), np.sin(2 * om * tt)])
    # equal weight in time (the solver step varies)
    wt = np.sqrt(np.gradient(tt))
    c = np.linalg.lstsq(A * wt[:, None], yy * wt, rcond=None)[0]
    return c[0], np.hypot(c[2], c[3]), np.hypot(c[4], c[5])


def crest_trough(t, e, t0, t1, T):
    """Mean of the highest and lowest value of each wave period in [t0, t1]."""
    c, tr = [], []
    for s in np.arange(t0, t1 - 0.5 * T, T):
        w = (t >= s) & (t < s + T)
        if w.sum() > 3:
            c.append(e[w].max())
            tr.append(e[w].min())
    return (np.mean(c), np.mean(tr)) if c else (np.nan, np.nan)


def cost(case):
    """Steps, cores, execution time [s] and end time from the solver log."""
    logs = [p for p in glob.glob(os.path.join(case, "log.waveIsoFoam*"))]
    if not logs:
        return None
    steps, exe, n, tend = 0, 0.0, 1, 0.0
    for line in open(logs[0], errors="ignore"):
        if line.startswith("Time = "):
            steps += 1
            tend = float(line.split()[2])
        elif line.startswith("ExecutionTime"):
            exe = float(line.split()[2])
        elif line.startswith("nProcs"):
            n = int(line.split()[-1])
    return steps, n, exe, tend


def label(case):
    """('plain' | 'SWENSE', level) from a folder name like SWENSE_L2."""
    name = os.path.basename(os.path.abspath(case))
    m = re.search(r"L(\d)", name)
    solver = "SWENSE" if re.search(r"swense|^sw|^su", name, re.I) else "plain"
    return solver, (int(m.group(1)) if m else -1), name


def analyse(case, a):
    r = from_postprocessing(case)
    if r is None:
        return None
    t, com, pitch = r
    t1 = a.end if a.end else t[-1]
    t0 = a.start if a.start is not None else t1 - a.periods * a.T
    if t0 < t[0]:
        t0 = t[0]
    out = {"t0": t0, "t1": t1, "t": t, "surge": (com[:, 0] - com[0, 0]) * 1e3,
           "heave": (com[:, 2] - com[0, 2]) * 1e3, "pitch": pitch}
    out["pitch mean"], out["pitch h1"], out["pitch h2"] = harmonics(t, pitch, t0, t1, a.T)
    out["surge h1"] = harmonics(t, out["surge"], t0, t1, a.T)[1]
    out["heave h1"] = harmonics(t, out["heave"], t0, t1, a.T)[1]
    out["crest"] = out["trough"] = np.nan
    g = read_waves2foam(case)
    if g:
        _, x, tg, e = g[0]
        i = int(np.argmin(np.abs(x - a.gauge)))
        out["gauge x"] = x[i]
        # still-water reading of this gauge on this mesh (first samples) is the zero
        out["crest"], out["trough"] = (1e3 * v for v in crest_trough(tg, e[:, i] - e[0, i], t0, t1, a.T))
    c = cost(case)
    out["steps"], out["cores"], out["exe"], out["tend"] = c if c else (0, 1, np.nan, t[-1])
    out["core-h"] = out["exe"] * out["cores"] / 3600
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cases", nargs="+", help="case folders, or one folder holding plain_L<k> and SWENSE_L<k>")
    ap.add_argument("--T", type=float, default=1.993, help="wave period [s] (1.993)")
    ap.add_argument("--periods", type=float, default=25, help="window: the last N periods (25)")
    ap.add_argument("--start", type=float, help="window start [s] (instead of --periods)")
    ap.add_argument("--end", type=float, help="window end [s] (default: end of each run)")
    ap.add_argument("--gauge", type=float, default=-0.25, help="gauge x [m] for crest/trough (-0.25)")
    ap.add_argument("--plot", help="png: motions and cost against the level")
    ap.add_argument("--series", help="png: surge, heave and pitch in time, last 3 periods")
    ap.add_argument("--csv", help="csv file of the table")
    a = ap.parse_args()

    cases = []
    for c in a.cases:
        sub = sorted(glob.glob(os.path.join(c, "plain_L[0-9]")) + glob.glob(os.path.join(c, "SWENSE_L[0-9]")))
        cases += sub if sub else [c]
    res = []
    for c in cases:
        r = analyse(c, a)
        if r is None:
            print(f"{c}: no postProcessing/sixDoFState, skipped")
            continue
        r["solver"], r["level"], r["name"] = label(c)
        res.append(r)
    if not res:
        sys.exit("No cases with results")
    res.sort(key=lambda r: (r["level"], r["solver"] != "plain"))

    head = (f"{'case':14s} {'window [s]':>12s} {'pitch mean':>10s} {'h1':>6s} {'h2':>6s} {'surge':>7s} {'heave':>7s}"
            f" {'crest':>6s} {'trough':>7s} {'steps':>7s} {'cores':>5s} {'core-h':>7s}")
    print(head)
    print(f"{'':14s} {'':>12s} {'[deg]':>10s} {'[deg]':>6s} {'[deg]':>6s} {'[mm]':>7s} {'[mm]':>7s}"
          f" {'[mm]':>6s} {'[mm]':>7s}")
    print(f"{'experiment':14s} {'':>12s} {EXP['pitch mean']:+10.2f} {EXP['pitch h1']:6.2f} {EXP['pitch h2']:6.2f}"
          f" {EXP['surge h1']:7.1f} {EXP['heave h1']:7.1f} {THEORY[0]:+6.0f} {THEORY[1]:+7.0f}   (crest/trough: Stokes II)")
    rows = []
    for r in res:
        win = f"{r['t0']:.0f}-{r['t1']:.0f}"
        print(f"{r['name']:14s} {win:>12s} {r['pitch mean']:+10.2f} {r['pitch h1']:6.2f} {r['pitch h2']:6.2f}"
              f" {r['surge h1']:7.1f} {r['heave h1']:7.1f} {r['crest']:+6.0f} {r['trough']:+7.0f}"
              f" {r['steps']:7d} {r['cores']:5d} {r['core-h']:7.2f}")
        rows.append([r["name"], r["solver"], r["level"], r["t0"], r["t1"], r["pitch mean"], r["pitch h1"],
                     r["pitch h2"], r["surge h1"], r["heave h1"], r["crest"], r["trough"], r["steps"],
                     r["cores"], r["exe"], r["core-h"]])
    short = [r["name"] for r in res if r["t1"] - r["t0"] < 0.99 * a.periods * a.T and a.start is None]
    if short:
        print("Shorter window than asked (run too short):", ", ".join(short))
    if "gauge x" in res[0]:
        print(f"Wave: gauge at x = {res[0]['gauge x']:g} m, zero = its still-water reading at t = 0.")

    if a.csv:
        with open(a.csv, "w") as f:
            f.write("case,solver,level,t0,t1,pitch_mean_deg,pitch_h1_deg,pitch_h2_deg,surge_h1_mm,heave_h1_mm,"
                    "crest_mm,trough_mm,steps,cores,execution_s,core_h\n")
            for row in rows:
                f.write(",".join(f"{v:.6g}" if isinstance(v, float) else str(v) for v in row) + "\n")
        print("wrote", a.csv)

    if a.plot or a.series:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        style = {"plain": dict(color="C0", marker="o"), "SWENSE": dict(color="C1", marker="s")}

    if a.plot:
        panels = [("surge h1", "surge, 1st harmonic [mm]"), ("heave h1", "heave, 1st harmonic [mm]"),
                  ("core-h", "cost [core-hours]"), ("pitch h1", "pitch, 1st harmonic [deg]"),
                  ("pitch h2", "pitch, 2nd harmonic [deg]"), ("pitch mean", "pitch, mean [deg]")]
        fig, ax = plt.subplots(2, 3, figsize=(11, 6), sharex=True)
        for x_, (key, title) in zip(ax.flat, panels):
            for solver in ("plain", "SWENSE"):
                rr = [r for r in res if r["solver"] == solver and r["level"] >= 0]
                if rr:
                    x_.plot([r["level"] for r in rr], [r[key] for r in rr], lw=1.5, label=solver, **style[solver])
            if key in EXP:
                x_.axhline(EXP[key], color="k", ls="--", lw=1, label="experiment")
            x_.set_title(title, fontsize=10)
            x_.grid(alpha=0.3)
            x_.set_xticks(sorted({r["level"] for r in res if r["level"] >= 0}))
        for x_ in ax[1]:
            x_.set_xlabel("mesh level L (free surface away from the box)")
        ax[0, 0].legend(fontsize=9)
        fig.tight_layout()
        fig.savefig(a.plot, dpi=170)
        print("wrote", a.plot)

    if a.series:
        levels = sorted({r["level"] for r in res})
        fig, ax = plt.subplots(3, len(levels), figsize=(2.6 * len(levels) + 1, 6), sharex="col", sharey="row",
                               squeeze=False)
        for j, L in enumerate(levels):
            for r in [r for r in res if r["level"] == L]:
                w = r["t"] >= r["t1"] - 3 * a.T
                for i, key in enumerate(("surge", "heave", "pitch")):
                    y = r[key] - (np.mean(r[key][w]) if key == "surge" else 0)
                    ax[i, j].plot(r["t"][w] - r["t1"], y[w], color=style[r["solver"]]["color"],
                                  ls="-" if r["solver"] == "plain" else "--", lw=1.4, label=r["solver"])
            ax[0, j].set_title(f"L{L}" if L >= 0 else "", fontsize=11)
            ax[2, j].set_xlabel("t - end [s]")
        for i, lab in enumerate(("surge - mean [mm]", "heave [mm]", "pitch [deg]")):
            ax[i, 0].set_ylabel(lab)
        for x_ in ax.flat:
            x_.grid(alpha=0.3)
        h, lab = ax[0, 0].get_legend_handles_labels()
        fig.legend(h, lab, loc="upper right", ncol=2, fontsize=10, frameon=False)
        fig.tight_layout(rect=(0, 0, 1, 0.95))
        fig.savefig(a.series, dpi=170)
        print("wrote", a.series)


if __name__ == "__main__":
    main()
