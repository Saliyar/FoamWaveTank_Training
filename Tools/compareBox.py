#!/usr/bin/env python3
"""
Day 4, exercise 3: the motions of the moored box in two (or more) runs.

    python3 Tools/compareBox.py plain_L4 SWENSE_L2
    python3 Tools/compareBox.py plain_L4 SWENSE_L2 --plot box.png --csv box.csv
    python3 Tools/compareBox.py plain_L4 SWENSE_L2 --periods 10 --show 5

The first case is the reference (here the fine plain run), the others are
compared with it. For every case, over the last 25 wave periods of the run
(--periods, or --start/--end), it prints

    surge, heave   first-harmonic amplitude [mm]
    pitch          mean, first and second harmonic [deg]
    wave           crest / trough [mm] at one gauge (--gauge, default x = -0.25 m)
    cost           time steps, cores, core-hours (ExecutionTime of the log x cores)

and for every other case the difference to the reference in percent, and the
cost as a fraction of the reference. The experiment (BOX3, Wu et al. 2019) is
printed for orientation.

--plot writes one figure: surge, heave and pitch in time over the last
--show periods (default 3), all cases overlaid, and the amplitudes as bars.
Both runs must have reached the same end time for the curves to line up;
the script warns if they have not.

The cases are folders with postProcessing/sixDoFState (any waveIsoFoam or
waveIsoFoamSWENSE run of the moored box). Needs numpy (matplotlib for --plot).
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compareLevels import EXP, THEORY, analyse  # noqa: E402

KEYS = [("surge h1", "surge", "mm"), ("heave h1", "heave", "mm"), ("pitch mean", "pitch mean", "deg"),
        ("pitch h1", "pitch h1", "deg"), ("pitch h2", "pitch h2", "deg")]


def pct(v, ref):
    return 100.0 * (v - ref) / ref if abs(ref) > 1e-12 else float("nan")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cases", nargs="+", help="case folders; the first one is the reference")
    ap.add_argument("--labels", nargs="+", help="names in table and figure (default: folder names)")
    ap.add_argument("--T", type=float, default=1.993, help="wave period [s] (1.993)")
    ap.add_argument("--periods", type=float, default=25, help="window: the last N periods (25)")
    ap.add_argument("--start", type=float, help="window start [s] (instead of --periods)")
    ap.add_argument("--end", type=float, help="window end [s] (default: end of each run)")
    ap.add_argument("--gauge", type=float, default=-0.25, help="gauge x [m] for crest/trough (-0.25)")
    ap.add_argument("--show", type=float, default=3, help="figure: the last N periods in time (3)")
    ap.add_argument("--plot", metavar="PNG", help="figure of the motions and the amplitudes")
    ap.add_argument("--csv", metavar="CSV", help="csv file of the table")
    a = ap.parse_args()
    if a.labels and len(a.labels) != len(a.cases):
        sys.exit("--labels needs one name per case")

    res = []
    for i, c in enumerate(a.cases):
        if not os.path.isdir(c):
            sys.exit(f"{c}: no such case folder")
        r = analyse(c, a)
        if r is None:
            sys.exit(f"{c}: no postProcessing/sixDoFState (has the run started?)")
        r["name"] = a.labels[i] if a.labels else os.path.basename(os.path.abspath(c))
        res.append(r)
    ref = res[0]

    print(f"Reference: {ref['name']}.  Window: the last {a.periods:g} periods"
          if a.start is None else f"Reference: {ref['name']}.  Window from {a.start:g} s")
    print(f"{'case':16s} {'window [s]':>11s} {'surge':>7s} {'heave':>7s} {'pitch mean':>10s} {'h1':>6s} {'h2':>6s}"
          f" {'crest':>6s} {'trough':>7s} {'steps':>7s} {'cores':>5s} {'core-h':>7s}")
    print(f"{'':16s} {'':>11s} {'[mm]':>7s} {'[mm]':>7s} {'[deg]':>10s} {'[deg]':>6s} {'[deg]':>6s}"
          f" {'[mm]':>6s} {'[mm]':>7s}")
    print(f"{'experiment':16s} {'':>11s} {EXP['surge h1']:7.1f} {EXP['heave h1']:7.1f} {EXP['pitch mean']:+10.2f}"
          f" {EXP['pitch h1']:6.2f} {EXP['pitch h2']:6.2f} {THEORY[0]:+6.0f} {THEORY[1]:+7.0f}"
          f"   (crest/trough: Stokes II)")
    for r in res:
        win = f"{r['t0']:.0f}-{r['t1']:.0f}"
        print(f"{r['name']:16s} {win:>11s} {r['surge h1']:7.1f} {r['heave h1']:7.1f} {r['pitch mean']:+10.2f}"
              f" {r['pitch h1']:6.2f} {r['pitch h2']:6.2f} {r['crest']:+6.0f} {r['trough']:+7.0f}"
              f" {r['steps']:7d} {r['cores']:5d} {r['core-h']:7.2f}")

    print(f"\nDifference to {ref['name']} [%]   (cost: fraction of the reference)")
    print(f"{'case':16s} {'surge':>7s} {'heave':>7s} {'pitch mean':>10s} {'h1':>6s} {'h2':>6s} {'cost':>7s}")
    for r in res[1:]:
        d = [pct(r[k], ref[k]) for k, _, _ in KEYS]
        frac = r["core-h"] / ref["core-h"] if ref["core-h"] > 0 else float("nan")
        print(f"{r['name']:16s} {d[0]:+7.1f} {d[1]:+7.1f} {d[2]:+10.1f} {d[3]:+6.1f} {d[4]:+6.1f} {frac:7.2f}")
        r["diff"], r["cost frac"] = d, frac

    for r in res:
        if abs(r["t1"] - ref["t1"]) > 0.5 * a.T:
            print(f"Note: {r['name']} ends at {r['t1']:.1f} s, {ref['name']} at {ref['t1']:.1f} s: "
                  "the windows differ; let both runs finish, or give --end")
        if r["t1"] - r["t0"] < 0.99 * a.periods * a.T and a.start is None:
            print(f"Note: {r['name']} is shorter than {a.periods:g} periods; the window starts at the start of the run")
    if "gauge x" in ref:
        print(f"Wave: gauge at x = {ref['gauge x']:g} m, zero = its still-water reading at t = 0.")

    if a.csv:
        with open(a.csv, "w") as f:
            f.write("case,t0,t1,surge_h1_mm,heave_h1_mm,pitch_mean_deg,pitch_h1_deg,pitch_h2_deg,crest_mm,trough_mm,"
                    "steps,cores,core_h,d_surge_pct,d_heave_pct,d_pitch_mean_pct,d_pitch_h1_pct,d_pitch_h2_pct,"
                    "cost_fraction\n")
            for r in res:
                row = [r["t0"], r["t1"]] + [r[k] for k, _, _ in KEYS] + [r["crest"], r["trough"]]
                row += [r["steps"], r["cores"], r["core-h"]] + r.get("diff", [0.0] * 5) + [r.get("cost frac", 1.0)]
                f.write(r["name"] + "," + ",".join(f"{v:.6g}" for v in row) + "\n")
        print("wrote", a.csv)

    if a.plot:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        col = ["k", "C1", "C0", "C2", "C3", "C4"]
        fig = plt.figure(figsize=(12, 6.5))
        gs = fig.add_gridspec(3, 2, width_ratios=[2.2, 1])
        rows = (("surge", "surge - mean [mm]"), ("heave", "heave [mm]"), ("pitch", "pitch [deg]"))
        axt = None
        for i, (key, lab) in enumerate(rows):
            axt = fig.add_subplot(gs[i, 0], sharex=axt)
            for j, r in enumerate(res):
                w = r["t"] >= r["t1"] - a.show * a.T
                y = r[key] - (np.mean(r[key][w]) if key == "surge" else 0)
                axt.plot(r["t"][w], y[w], color=col[j % len(col)], lw=1.8 if j == 0 else 1.4,
                         ls="-" if j == 0 else "--", label=r["name"])
            axt.set_ylabel(lab)
            axt.grid(alpha=0.3)
            if i == 0:
                axt.legend(fontsize=9, ncol=len(res), loc="upper right")
                axt.set_title(f"Moored box: the last {a.show:g} wave periods", fontsize=11)
        axt.set_xlabel("t [s]")

        n = len(res)
        wbar = 0.8 / (n + 1)
        for i, (keys, title, unit) in enumerate(((KEYS[:2], "amplitude at T", "mm"),
                                                 (KEYS[2:], "pitch", "deg"))):
            axb = fig.add_subplot(gs[i, 1])
            x = np.arange(len(keys))
            axb.bar(x - 0.4 + 0.5 * wbar, [EXP[k] for k, _, _ in keys], wbar, color="0.75", label="experiment")
            for j, r in enumerate(res):
                axb.bar(x - 0.4 + (j + 1.5) * wbar, [r[k] for k, _, _ in keys], wbar, color=col[j % len(col)],
                        label=r["name"])
            axb.set_xticks(x)
            axb.set_xticklabels([lab for _, lab, _ in keys])
            axb.set_ylabel(f"[{unit}]")
            axb.set_title(f"{title}, t = {ref['t0']:.0f}-{ref['t1']:.0f} s", fontsize=10)
            axb.grid(alpha=0.3, axis="y")
            if i == 0:
                axb.legend(fontsize=8)
        axc = fig.add_subplot(gs[2, 1])
        axc.bar(np.arange(n), [r["core-h"] for r in res], 0.6, color=[col[j % len(col)] for j in range(n)])
        axc.set_xticks(np.arange(n))
        axc.set_xticklabels([r["name"] for r in res], fontsize=8)
        axc.set_ylabel("[core-hours]")
        axc.set_title("cost", fontsize=10)
        axc.grid(alpha=0.3, axis="y")
        fig.tight_layout()
        fig.savefig(a.plot, dpi=170)
        print("wrote", a.plot)


if __name__ == "__main__":
    main()
