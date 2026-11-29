#!/usr/bin/env python3
"""
Wave gauges of a regular-wave case against Stokes theory, in one figure.

    python3 plotGauges.py [case ...] [--gauges X ...] [--all | --middle]
                          [--start t0] [--end t1] [--out file.png]

From a case folder, e.g. Day 1 waveIsoFoam/01_regularWaves:

    python3 ../../../../Tools/plotGauges.py

It reads the waves2Foam gauges (postProcessing/surfaceElevation/<t>/surfaceElevation.dat)
and the inlet wave of constant/waveProperties (written by setWaveParameters:
height, depth, omega, waveNumber, phi, Tsoft) and plots, for each gauge, the
CFD surface elevation and the Stokes first- or second-order theory of that wave
at the gauge position (the formula waves2Foam imposes in the inlet zone).

Gauges: by default those between the relaxation zones (the free part of the
tank, where the CFD wave is not forced); the gauge nearest the middle of that
part is marked "middle". --middle plots only that gauge, --all every gauge,
--gauges 4 8 the gauges nearest x = 4 and 8 m.

The theory curve starts when the wave front reaches the gauge (Tsoft ramp
delayed by the travel time from the inlet zone at the group velocity). Wave
height, crest, trough and the phase lag CFD - theory are compared in a window
of steady waves (shaded): from the time the front has passed the end of the
free tank (start of the outlet zone) plus two periods, to the end of the
record (or --start / --end). The window is the same whichever gauges are plotted.

Several cases (e.g. waveFoam and waveIsoFoam) are overlaid on the same panels;
the theory is taken from the first case. Needs numpy and matplotlib.
"""
import argparse
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from waveStats import read_waves2foam, stats  # noqa: E402

G = 9.81
CASE_COLORS = ["#257de0", "#f47230", "#00b894"]       # categorical slots 1-3
INK, INK2, GRID, WINDOW = "#191919", "#666666", "#e6e6e6", "#efefef"


# ----------------------------------------------------------------- input
def read_dict_block(text, name):
    """Body of the sub-dictionary 'name { ... }' (balanced braces)."""
    m = re.search(r"\b%s\s*\{" % re.escape(name), text)
    if not m:
        return None
    depth, i = 1, m.end()
    while depth and i < len(text):
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        i += 1
    return text[m.end():i - 1]


def strip_comments(text):
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    return re.sub(r"//[^\n]*", "", text)


def number(block, key, default=None):
    m = re.search(r"\b%s\s+([-+0-9.eE]+)\s*;" % key, block)
    return float(m.group(1)) if m else default


def vector(block, key):
    m = re.search(r"\b%s\s*\(([^)]*)\)" % key, block)
    return np.array(m.group(1).split(), float) if m else None


def read_waves(case):
    """Inlet wave and relaxation zones from constant/waveProperties."""
    path = os.path.join(case, "constant", "waveProperties")
    if not os.path.isfile(path):
        sys.exit("%s not found: run ./Allrun (setWaveParameters) first" % path)
    text = strip_comments(open(path).read())
    sea = number(text, "seaLevel", 0.0)
    names = re.search(r"relaxationNames\s*\(([^)]*)\)", text)
    zones, wave = [], None
    for name in (names.group(1).split() if names else []):
        block = read_dict_block(text, name + "Coeffs")
        if not block:
            continue
        rz = read_dict_block(block, "relaxationZone") or ""
        start, end = vector(rz, "startX"), vector(rz, "endX")
        kind = re.search(r"relaxType\s+(\w+)", rz)
        if start is not None and end is not None:
            zones.append((kind.group(1) if kind else name, min(start[0], end[0]), max(start[0], end[0])))
        wtype = re.search(r"waveType\s+(\w+)", block).group(1)
        if wave is None and kind and kind.group(1) == "INLET":
            wave = dict(type=wtype, H=number(block, "height"), h=number(block, "depth"),
                        omega=number(block, "omega"), k=vector(block, "waveNumber"),
                        phi=number(block, "phi", 0.0), Tsoft=number(block, "Tsoft"), sea=sea)
    return wave, zones


class Stokes:
    """eta(x, t) of waves2Foam stokesFirst / stokesSecond (2D, wave along x)."""

    def __init__(self, w):
        if w is None or w["type"] not in ("stokesFirst", "stokesSecond") or None in (w["H"], w["h"], w["omega"]):
            self.ok = False
            return
        self.ok = True
        self.order = 2 if w["type"] == "stokesSecond" else 1
        self.H, self.h, self.omega, self.phi, self.sea = w["H"], w["h"], w["omega"], w["phi"], w["sea"]
        self.kx = w["k"][0]
        self.K = float(np.linalg.norm(w["k"]))
        self.T = 2 * np.pi / self.omega
        self.Tsoft = w["Tsoft"] if w["Tsoft"] is not None else self.T
        th = np.tanh(self.K * self.h)
        self.a2 = self.K * self.H ** 2 / 16 * (3 / th ** 3 - 1 / th) if self.order == 2 else 0.0
        kh = self.K * self.h
        self.cg = self.omega / self.K * 0.5 * (1 + 2 * kh / np.sinh(2 * kh))
        self.L = 2 * np.pi / self.K

    def steady(self, x, t):
        arg = self.omega * t - self.kx * x + self.phi
        return self.H / 2 * np.cos(arg) + self.a2 * np.cos(2 * arg)

    def ramp(self, t):
        if self.Tsoft <= 0:
            return np.ones_like(t)
        return np.sin(np.pi / 2 / self.Tsoft * np.clip(t, 0, self.Tsoft))

    def arrival(self, x, x_inlet):
        return max(0.0, x - x_inlet) / self.cg

    def eta(self, x, t, x_inlet):
        """Theory at x: zero until the front arrives, then the ramp, then steady."""
        delay = self.arrival(x, x_inlet)
        return self.steady(x, t) * self.ramp(t - delay) * (t >= delay) + self.sea

    def name(self):
        return "Stokes %s theory" % ("II" if self.order == 2 else "I")


# ----------------------------------------------------------------- analysis
def phase_lag(t, cfd, ref, T):
    """Time shift of cfd behind ref (s, in [-T/2, T/2]) from the cross-correlation."""
    dt = np.median(np.diff(t))
    a, b = cfd - cfd.mean(), ref - ref.mean()
    n = int(round(T / 2 / dt))
    best, lag = -np.inf, 0
    for s in range(-n, n + 1):
        c = np.dot(a[max(0, s):len(a) + min(0, s)], b[max(0, -s):len(b) - max(0, s)])
        if c > best:
            best, lag = c, s
    return lag * dt


def pick_gauges(x, zones, args):
    inlet = max([z[2] for z in zones if z[0] == "INLET"], default=x.min())
    outlet = min([z[1] for z in zones if z[0] == "OUTLET"], default=x.max())
    free = [i for i, xi in enumerate(x) if inlet < xi < outlet] or list(range(len(x)))
    middle = min(free, key=lambda i: abs(x[i] - 0.5 * (inlet + outlet)))
    if args.gauges:
        sel = sorted({int(np.argmin(abs(x - g))) for g in args.gauges})
    elif args.all:
        sel = list(range(len(x)))
    elif args.middle:
        sel = [middle]
    else:
        sel = free
    return sel, middle, inlet, outlet


# ----------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cases", nargs="*", default=["."], help="case folders (default: .)")
    ap.add_argument("--gauges", type=float, nargs="+", metavar="X", help="gauges nearest these x [m]")
    ap.add_argument("--all", action="store_true", help="every gauge, also in the relaxation zones")
    ap.add_argument("--middle", action="store_true", help="only the gauge in the middle of the free tank")
    ap.add_argument("--start", type=float, help="start of the comparison window [s]")
    ap.add_argument("--end", type=float, help="end of the comparison window [s]")
    ap.add_argument("--out", help="figure file (default: <first case>/gauges_vs_theory.png)")
    args = ap.parse_args()

    data = []
    for c in args.cases:
        g = read_waves2foam(c)
        if not g:
            sys.exit("%s: no postProcessing/surfaceElevation/*/surfaceElevation.dat (run ./Allrun)" % c)
        _, x, t, eta = g[0]
        label = os.path.basename(os.path.abspath(c))
        if len(args.cases) > 1 and len({os.path.basename(os.path.abspath(d)) for d in args.cases}) < len(args.cases):
            label = os.path.relpath(os.path.abspath(c), os.path.commonpath([os.path.abspath(d) for d in args.cases]))
        data.append((label, x, t, eta))

    wave, zones = read_waves(args.cases[0])
    th = Stokes(wave)
    x0 = data[0][1]
    sel, middle, x_in, x_out = pick_gauges(x0, zones, args)

    # comparison window: steady waves at every plotted gauge
    t_end = min(d[2][-1] for d in data)
    if th.ok:   # the same window for every gauge selection: front past the end of the free tank
        t0 = th.Tsoft + th.arrival(max([x_out] + [x0[i] for i in sel]), x_in) + 2 * th.T
    else:
        t0 = 0.5 * t_end
    t1 = args.end if args.end is not None else t_end
    if args.start is not None:
        t0 = args.start
    elif th.ok and t1 - t0 < 2 * th.T:          # short record (run stopped early)
        t0 = th.Tsoft + th.arrival(max(x0[i] for i in sel), x_in) + 2 * th.T
        if t1 - t0 < 2 * th.T:
            t0 = t1 - 2 * th.T
        print("Note: the record ends at %.2f s, before 2 periods of steady waves at the end of the free tank."
              "\n      Window %.2f - %.2f s instead; run the case to its endTime for the full comparison."
              % (t_end, t0, t1))

    if th.ok:
        print("%s: H = %.4f m, T = %.3f s, h = %.3f m, L = %.3f m, kh = %.2f, cg = %.2f m/s"
              % (th.name(), th.H, th.T, th.h, th.L, th.K * th.h, th.cg))
        print("crest %.4f m, trough %.4f m;  free tank x = %g .. %g m;  window %.2f - %.2f s"
              % (th.H / 2 + th.a2, th.H / 2 - th.a2, x_in, x_out, t0, t1))
    else:
        print("No Stokes I/II inlet wave in constant/waveProperties (%s): CFD only"
              % (wave["type"] if wave else "no INLET zone"))

    print("\n%-26s %7s %8s %8s %8s %8s %9s" % ("case / gauge", "x [m]", "H [m]", "H/Hth", "crest/th", "trough/th", "lag [s]"))
    results = {}
    for label, x, t, eta in data:
        for i in sel:
            j = int(np.argmin(abs(x - x0[i])))
            w = (t >= t0) & (t <= t1)
            n, H, C, Tr, _, _, _ = stats(t[w], eta[w, j]) if w.sum() > 3 else (0,) + (np.nan,) * 6
            row = [H, np.nan, np.nan, np.nan, np.nan]
            if th.ok and n:
                ref = th.steady(x[j], t[w]) + th.sea
                lag = phase_lag(t[w], eta[w, j], ref, th.T)
                row = [H, H / th.H, C / (th.H / 2 + th.a2), Tr / (th.H / 2 - th.a2), lag]
            results[(label, i)] = row
            tag = " (middle)" if i == middle else ""
            print("%-26s %7.2f %8.4f %8.3f %8.3f %8.3f %9.3f" % ((label + tag)[:26], x[j], *row))
    if th.ok:
        print("\nlag > 0: the CFD wave arrives later than the theory (one period is %.3f s)" % th.T)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    n = len(sel)
    head = 0.6                                   # inches for the title and the legend line
    fig_h = 2.0 * n + head + 0.5
    fig, axes = plt.subplots(n, 1, figsize=(10, fig_h), sharex=True, squeeze=False)
    axes = axes[:, 0]
    tt = np.linspace(0, t_end, int(t_end * 200) + 1)
    lim = 1.15 * max(np.nanmax(abs(d[3][:, [int(np.argmin(abs(d[1] - x0[i]))) for i in sel]])) for d in data)
    if th.ok:
        lim = max(lim, 1.15 * (th.H / 2 + th.a2))
    for ax, i in zip(axes, sel):
        ax.axvspan(t0, t1, color=WINDOW, lw=0, zorder=0)
        if th.ok:
            ax.plot(tt, th.eta(x0[i], tt, x_in), color=INK, lw=1.4, ls=(0, (4, 2)), label=th.name(), zorder=3)
        for k, (label, x, t, eta) in enumerate(data):
            j = int(np.argmin(abs(x - x0[i])))
            ax.plot(t, eta[:, j], color=CASE_COLORS[k % len(CASE_COLORS)], lw=2, label="CFD " + label, zorder=2)
        name = "x = %g m" % x0[i] + ("  (middle of the free tank)" if i == middle else "")
        if not x_in < x0[i] < x_out:
            name += "  (in a relaxation zone)"
        ax.set_title(name, loc="left", fontsize=10, color=INK, pad=4,
                     fontweight="bold" if i == middle else "normal")
        if th.ok:
            r = results[(data[0][0], i)]
            ax.set_title("H/H$_{th}$ = %.2f    lag = %+.2f s" % (r[1], r[4]), loc="right",
                         fontsize=9, color=INK2, pad=4)
        ax.set_ylim(-lim, lim)
        ax.set_ylabel(r"$\eta$ [m]", color=INK2)
        ax.grid(True, color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        for s in ("left", "bottom"):
            ax.spines[s].set_color("#bdbdbd")
        ax.tick_params(colors=INK2, labelsize=9)
    axes[-1].set_xlabel("t [s]", color=INK2)
    axes[-1].set_xlim(0, t_end)
    handles, labels = axes[0].get_legend_handles_labels()
    handles.append(plt.Rectangle((0, 0), 1, 1, color=WINDOW))
    labels.append("comparison window")
    title = "Wave gauges against %s" % th.name() if th.ok else "Wave gauges"
    if th.ok:
        title += ":  H = %g m, T = %g s, h = %g m" % (th.H, th.T, th.h)
    fig.suptitle(title, x=0.01, ha="left", va="top", fontsize=12, color=INK, y=1 - 0.12 / fig_h)
    fig.legend(handles, labels, loc="upper left", ncol=len(labels), frameon=False, fontsize=9,
               bbox_to_anchor=(0.005, 1 - 0.42 / fig_h), labelcolor=INK)
    fig.tight_layout(rect=(0, 0, 1, 1 - head / fig_h), h_pad=1.2)
    out = args.out or os.path.join(args.cases[0], "gauges_vs_theory.png")
    fig.savefig(out, dpi=140)
    print("\nFigure: %s" % out)


if __name__ == "__main__":
    main()
