#!/usr/bin/env python3
"""
Compare the free-surface elevation of a CFD case (waves2Foam gauges) with the
HOS-NWT probes it was coupled to (Grid2Grid).

    cd <CFD case>;  python3 <path>/Tools/compareHOS_CFD.py
    python3 <path>/Tools/compareHOS_CFD.py <CFD-case> [--hos <HOS-case>] [--no-plot]
                     [--middle | --gauges X ...] [--panel-height IN] [--out file.png]

--middle plots only the CFD gauge nearest the middle of the free tank (between
the relaxation zones), --gauges 3 7 the gauges nearest x_CFD = 3 and 7 m.

It reads
  CFD: postProcessing/surfaceElevation/<t>/surfaceElevation.dat (gauge x on line "-1")
  HOS: <HOS-case>/Results/probes.dat and <HOS-case>/prob.inp
  map: constant/waveProperties.input  (referencePosition, referenceTime)
The HOS case is found from constant/Grid2Grid.dict (filePath) unless --hos is given.

For each CFD gauge it takes the HOS probe at the same place (x_HOS = x_CFD -
referencePosition), shifts the HOS time by referenceTime, and prints the RMS
difference relative to the HOS wave height. With matplotlib it also writes
compareHOS_CFD.png in the CFD case. Needs numpy (matplotlib optional).
"""
import argparse
import glob
import os
import re
import sys

import numpy as np


def foam_value(text, key):
    m = re.search(r"^\s*%s\s+([^;]+);" % key, re.sub(r"//.*", "", text), re.M)
    return m.group(1).strip() if m else None


def read_cfd(case):
    files = sorted(glob.glob(os.path.join(case, "postProcessing", "surfaceElevation", "*", "surfaceElevation.dat")),
                   key=lambda f: float(os.path.basename(os.path.dirname(f))))
    if not files:
        sys.exit("No postProcessing/surfaceElevation/*/surfaceElevation.dat in %s (has the case run?)" % case)
    x, rows = None, []
    for f in files:  # restarts write a new time folder: append them
        for line in open(f):
            p = line.split()
            if not p or p[0] == "Time":
                continue
            v = float(p[0])
            if v == -1:
                x = np.array(p[1:], float)
            elif v >= 0:
                rows.append([float(s) for s in p])
    d = np.array(rows)
    d = d[np.unique(d[:, 0], return_index=True)[1]]
    return x, d[:, 0], d[:, 1:]


def read_hos(hos):
    pf = os.path.join(hos, "Results", "probes.dat")
    if not os.path.isfile(pf):
        sys.exit("No %s (run the HOS case first)" % pf)
    rows = []
    for line in open(pf):
        p = line.split()
        try:
            rows.append([float(s) for s in p])
        except ValueError:
            continue
    d = np.array([r for r in rows if len(r) == len(rows[-1])])
    x = np.loadtxt(os.path.join(hos, "prob.inp"), ndmin=2)[:, 0]
    return x, d[:, 0], d[:, 1:]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("case", nargs="?", default=".", help="CFD case folder (default: current folder)")
    ap.add_argument("--hos", help="HOS case folder (default: from constant/Grid2Grid.dict)")
    ap.add_argument("--no-plot", action="store_true", help="only print the numbers")
    ap.add_argument("--middle", action="store_true", help="plot only the gauge in the middle of the free tank")
    ap.add_argument("--gauges", type=float, nargs="+", metavar="X", help="plot the gauges nearest these x_CFD [m]")
    ap.add_argument("--panel-height", type=float, default=1.9, metavar="IN", help="panel height in inches")
    ap.add_argument("--out", help="figure file (default: <CFD case>/compareHOS_CFD.png)")
    ap.add_argument("--title", help="text in front of each panel title, e.g. the case name")
    a = ap.parse_args()
    case = os.path.abspath(a.case)

    wp = open(os.path.join(case, "constant", "waveProperties.input")).read()
    ref = foam_value(wp, "referencePosition")
    x0 = float(ref.strip("()").split()[0]) if ref else 0.0
    t0 = float(foam_value(wp, "referenceTime") or 0.0)
    sea = float(foam_value(wp, "seaLevel") or 0.0)  # the CFD gauges give the absolute level z

    hos = a.hos
    if hos is None:
        g = open(os.path.join(case, "constant", "Grid2Grid.dict")).read()
        fp = foam_value(g, "filePath")
        hos = os.path.dirname(os.path.dirname(os.path.join(case, fp)))
    hos = os.path.abspath(hos)

    xc, tc, ec = read_cfd(case)
    ec = ec - sea
    xh, th, eh = read_hos(hos)
    print("CFD %s\nHOS %s\nmapping: x_HOS = x_CFD + %g,  t_HOS = t_CFD + %g" % (case, hos, -x0, t0))
    print("%8s %8s %10s %10s %10s" % ("x_CFD", "x_HOS", "H_HOS", "RMS diff", "RMS/H"))

    pairs = []
    for i, x in enumerate(xc):
        j = int(np.argmin(np.abs(xh - (x - x0))))
        if abs(xh[j] - (x - x0)) > 1.5e-3:
            print("%8.3f   no HOS probe at x_HOS = %g" % (x, x - x0))
            continue
        hos_on_cfd = np.interp(tc + t0, th, eh[:, j], left=np.nan, right=np.nan)
        ok = ~np.isnan(hos_on_cfd)
        H = np.nanmax(hos_on_cfd) - np.nanmin(hos_on_cfd)
        rms = np.sqrt(np.mean((ec[ok, i] - hos_on_cfd[ok]) ** 2))
        print("%8.3f %8.3f %10.4f %10.4f %10.3f" % (x, xh[j], H, rms, rms / H if H > 0 else np.nan))
        pairs.append((x, i, j, rms / H if H > 0 else np.nan))

    if a.no_plot or not pairs:
        return
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("(matplotlib not available: no plot)")
        return

    # which gauges: all, --gauges, or --middle (between the relaxation zones of the CFD case)
    middle = None
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from plotGauges import read_waves
        _, zones, _ = read_waves(case)
        x_in = max([z[2] for z in zones if z[0] == "INLET"], default=min(p[0] for p in pairs))
        x_out = min([z[1] for z in zones if z[0] == "OUTLET"], default=max(p[0] for p in pairs))
        middle = min(pairs, key=lambda p: abs(p[0] - 0.5 * (x_in + x_out)))[0]
    except (ImportError, SystemExit, ValueError):
        pass
    if a.gauges:
        keep = {min(pairs, key=lambda p: abs(p[0] - g))[0] for g in a.gauges}
        pairs = [p for p in pairs if p[0] in keep]
    elif a.middle and middle is not None:
        pairs = [p for p in pairs if p[0] == middle]

    hos_c, cfd_c, ink2, grid = "#191919", "#257de0", "#666666", "#e6e6e6"
    n = len(pairs)
    fig_h = a.panel_height * n + 1.1
    fig, axs = plt.subplots(n, 1, figsize=(10, fig_h), sharex=True, squeeze=False)
    lim = 1.15 * max(max(np.nanmax(abs(ec[:, i])), np.nanmax(abs(eh[:, j]))) for _, i, j, _ in pairs)
    for ax, (x, i, j, rel) in zip(axs[:, 0], pairs):
        ax.plot(th - t0, eh[:, j], color=hos_c, lw=1.4, ls=(0, (4, 2)), label="HOS-NWT", zorder=3)
        ax.plot(tc, ec[:, i], color=cfd_c, lw=1.8, label="CFD (Grid2Grid)", zorder=2)
        ax.set_xlim(tc[0], tc[-1])
        ax.set_ylim(-lim, lim)
        ax.set_ylabel(r"$\eta$ [m]", color=ink2)
        name = "x$_{CFD}$ = %g m  (x$_{HOS}$ = %g m)" % (x, x - x0) + ("   middle of the free tank" if x == middle else "")
        if a.title:
            name = r"$\bf{%s}$:   " % a.title.replace("_", r"\_").replace(" ", r"\ ") + name
        ax.set_title(name, fontsize=10, loc="left", pad=4)
        ax.set_title("RMS difference = %.1f %% of H$_{HOS}$" % (100 * rel), fontsize=9, loc="right", color=ink2, pad=4)
        ax.grid(True, color=grid, lw=0.8)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        for s in ("left", "bottom"):
            ax.spines[s].set_color("#bdbdbd")
        ax.tick_params(colors=ink2, labelsize=9)
    axs[-1, 0].set_xlabel("CFD time [s]   (HOS time - %g s)" % t0, color=ink2)
    h, l = axs[0, 0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper left", ncol=2, frameon=False, fontsize=9, bbox_to_anchor=(0.005, 1 - 0.08 / fig_h))
    fig.tight_layout(rect=(0, 0, 1, 1 - 0.35 / fig_h), h_pad=1.2)
    out = a.out or os.path.join(case, "compareHOS_CFD.png")
    fig.savefig(out, dpi=140)
    print("Plot: %s" % out)


if __name__ == "__main__":
    main()
