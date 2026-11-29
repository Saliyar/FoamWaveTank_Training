#!/usr/bin/env python3
"""
Wave gauges of a waves2Foam case against the wave the inlet generates, in one figure.

    python3 plotGauges.py [case ...] [--gauges X ...] [--all | --middle]
                          [--start t0] [--end t1] [--out file.png]

From a case folder, e.g. Day 1 waveIsoFoam/01_regularWaves (or 02, 03):

    python3 ../../../../Tools/plotGauges.py --middle

It reads the waves2Foam gauges (postProcessing/surfaceElevation/<t>/surfaceElevation.dat)
and the inlet wave of constant/waveProperties (written by setWaveParameters) and
plots, for each gauge, the CFD surface elevation against the reference wave at
the gauge position, i.e. the formula waves2Foam imposes in the inlet zone:

  stokesFirst, stokesSecond   Stokes I/II theory of height, period, depth, phase.
                              Printed: H/H_th, crest, trough and the phase lag.
  irregular (irregular sea,   the linear input wave: the sum of the N components
  focused wave group)         (amplitude, frequency, phaselag, waveNumber). It has
                              no nonlinear (bound) harmonics, so it is the target of
                              the wave maker, not a theory of the steep wave.
                              Printed: Hm0 = 4 std(eta), the largest crest and its
                              time, the correlation r and the phase lag.

Gauges: by default those between the relaxation zones (the free part of the
tank, where the CFD wave is not forced); the gauge nearest the middle of that
part is marked "middle". --middle plots only that gauge, --all every gauge,
--gauges 4 8 the gauges nearest x = 4 and 8 m.

The reference curve starts when the wave front reaches the gauge (Tsoft ramp
delayed by the travel time from the inlet zone at the peak group velocity).
CFD and reference are compared in the shaded window: from the time the waves
have crossed the free tank (regular: front at the start of the outlet zone plus
two periods; irregular: the slow components, 95 % of the energy below their
frequency, at the outlet zone) to the end of the record, or --start / --end.
The window is the same whichever gauges are plotted; a shorter one is used,
with a note, if the run was stopped early.

Several cases (e.g. waveFoam and waveIsoFoam) are overlaid on the same panels;
the reference wave is taken from the first case.

--profile draws the wave height along the tank instead: H/H_th (regular) or
Hm0/lin (irregular) at every gauge, one line per case, and prints how much
height each case loses across the free tank. From Day1_Waves/HandsonExercise:

    python3 ../../Tools/plotGauges.py --profile \\
        ExtraExercisesToPlay/waveFoam/01_regularWaves waveIsoFoam/01_regularWaves

Needs numpy and matplotlib.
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


# ----------------------------------------------------------------- dictionary input
def strip_comments(text):
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    return re.sub(r"//[^\n]*", "", text)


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


def number(block, key, default=None):
    m = re.search(r"\b%s\s+([-+0-9.eE]+)\s*;" % key, block)
    return float(m.group(1)) if m else default


def word(block, key):
    m = re.search(r"\b%s\s+(\w+)\s*;" % key, block)
    return m.group(1) if m else None


def vector(block, key):
    m = re.search(r"\b%s\s*\(([^)]*)\)" % key, block)
    return np.array(m.group(1).split(), float) if m else None


def scalar_list(block, key, n):
    m = re.search(r"\b%s\s+nonuniform\s+List<scalar>\s*\d*\s*\(([^)]*)\)\s*;" % key, block)
    if m:
        return np.array(m.group(1).split(), float)
    m = re.search(r"\b%s\s+uniform\s+([-+0-9.eE]+)\s*;" % key, block)
    return np.full(n, float(m.group(1))) if m else None


def vector_list(block, key, n):
    m = re.search(r"\b%s\s+nonuniform\s+List<vector>\s*\d*\s*\(\s*((?:\([^)]*\)\s*)*)\)\s*;" % key, block)
    if m:
        return np.array([v.split() for v in re.findall(r"\(([^)]*)\)", m.group(1))], float)
    m = re.search(r"\b%s\s+uniform\s+\(([^)]*)\)\s*;" % key, block)
    return np.tile(np.array(m.group(1).split(), float), (n, 1)) if m else None


def read_waves(case):
    """Inlet wave block and relaxation zones from constant/waveProperties."""
    path = os.path.join(case, "constant", "waveProperties")
    if not os.path.isfile(path):
        sys.exit("%s not found: run ./Allrun (setWaveParameters) first" % path)
    text = strip_comments(open(path).read())
    sea = number(text, "seaLevel", 0.0)
    names = re.search(r"relaxationNames\s*\(([^)]*)\)", text)
    zones, inlet = [], None
    for name in (names.group(1).split() if names else []):
        block = read_dict_block(text, name + "Coeffs")
        if not block:
            continue
        rz = read_dict_block(block, "relaxationZone") or ""
        start, end = vector(rz, "startX"), vector(rz, "endX")
        kind = re.search(r"relaxType\s+(\w+)", rz)
        if start is not None and end is not None:
            zones.append((kind.group(1) if kind else name, min(start[0], end[0]), max(start[0], end[0])))
        if inlet is None and kind and kind.group(1) == "INLET":
            inlet = block
    return inlet, zones, sea


# ----------------------------------------------------------------- reference waves
def group_velocity(omega, K, h):
    kh = K * h
    return omega / K * 0.5 * (1 + 2 * kh / np.sinh(2 * kh))


def ramp(t, Tsoft):
    if Tsoft <= 0:
        return np.ones_like(t)
    return np.sin(np.pi / 2 / Tsoft * np.clip(t, 0, Tsoft))


class Stokes:
    """waves2Foam stokesFirst / stokesSecond, wave along x."""
    kind = "regular"

    def __init__(self, b, sea):
        self.order = 2 if word(b, "waveType") == "stokesSecond" else 1
        self.H, self.h, self.omega = number(b, "height"), number(b, "depth"), number(b, "omega")
        self.phi, self.sea = number(b, "phi", 0.0), sea
        k = vector(b, "waveNumber")
        self.kx, self.K = k[0], float(np.linalg.norm(k))
        self.T = 2 * np.pi / self.omega
        self.Tsoft = number(b, "Tsoft", self.T)
        th = np.tanh(self.K * self.h)
        self.a2 = self.K * self.H ** 2 / 16 * (3 / th ** 3 - 1 / th) if self.order == 2 else 0.0
        self.cg = group_velocity(self.omega, self.K, self.h)
        self.cg_slow = self.cg
        self.L = 2 * np.pi / self.K
        self.label = "Stokes %s theory" % ("II" if self.order == 2 else "I")
        self.title = "Wave gauges against %s:  H = %g m, T = %g s, h = %g m" % (self.label, self.H, self.T, self.h)
        self.extra_window = 2 * self.T
        self.Tref = self.T

    def steady(self, x, t):
        arg = self.omega * t - self.kx * x + self.phi
        return self.H / 2 * np.cos(arg) + self.a2 * np.cos(2 * arg) + self.sea

    def describe(self):
        return ("%s: H = %.4f m, T = %.3f s, h = %.3f m, L = %.3f m, kh = %.2f, cg = %.2f m/s; "
                "crest %.4f m, trough %.4f m" % (self.label, self.H, self.T, self.h, self.L, self.K * self.h,
                                                 self.cg, self.H / 2 + self.a2, self.H / 2 - self.a2))


class Linear:
    """waves2Foam irregular: sum of N linear components (irregular sea or focused group)."""
    kind = "irregular"

    def __init__(self, b, sea):
        n = int(number(b, "N"))
        self.h, self.sea = number(b, "depth"), sea
        self.a = scalar_list(b, "amplitude", n)
        self.omega = 2 * np.pi * scalar_list(b, "frequency", n)        # written in Hz
        self.phi = scalar_list(b, "phaselag", n)
        k = vector_list(b, "waveNumber", n)
        if any(v is None for v in (self.a, self.omega, self.phi, k)) or not (len(self.a) == len(self.omega) == len(k)):
            raise ValueError("amplitude / frequency / phaselag / waveNumber lists not found")
        self.kx, self.K = k[:, 0], np.linalg.norm(k, axis=1)
        self.Tsoft = number(b, "Tsoft", 0.0)
        cg = group_velocity(self.omega, self.K, self.h)
        e = self.a ** 2
        self.cg = cg[np.argmax(e)]                                    # peak component
        cum = np.cumsum(e[np.argsort(self.omega)]) / e.sum()
        self.cg_slow = cg[np.argsort(self.omega)][np.searchsorted(cum, 0.95)]
        self.Tref = 2 * np.pi / self.omega[np.argmax(e)]               # peak period
        self.extra_window = 0.0
        spec, tp = word(b, "spectrum") or "", number(b, "Tp")
        focus = word(b, "phaseMethod") == "focusingPhase" or "newWave" in spec
        self.label = "linear input wave (%d components)" % n
        if focus:
            what = "focused group %s, crest %g m" % (spec, number(b, "etaMax", float("nan")))
        else:
            what = "%s, Hs = %g m" % (spec, number(b, "Hs", float("nan")))
        self.title = "Wave gauges against the linear input wave:  %s, Tp = %g s, h = %g m" % (what, tp, self.h)

    def steady(self, x, t):
        t = np.atleast_1d(t)
        arg = np.outer(t, self.omega) - self.kx * x + self.phi
        return np.cos(arg) @ self.a + self.sea

    def describe(self):
        return ("%s: Hm0 = 4 sqrt(sum a^2/2) = %.4f m, Tp = %.3f s, h = %.3f m, peak cg = %.2f m/s, "
                "slow components (95 %% energy) cg = %.2f m/s"
                % (self.label, 4 * np.sqrt(np.sum(self.a ** 2) / 2), self.Tref, self.h, self.cg, self.cg_slow))


def make_reference(block, sea):
    wtype = word(block, "waveType") if block else None
    try:
        if wtype in ("stokesFirst", "stokesSecond"):
            return Stokes(block, sea), wtype
        if wtype == "irregular":
            return Linear(block, sea), wtype
    except (TypeError, ValueError) as err:
        print("Note: no reference wave (%s)" % err)
        return None, wtype
    return None, wtype or "no INLET zone"


def reference_curve(ref, x, t, x_in):
    """Reference at x: zero until the front arrives, then the Tsoft ramp, then steady."""
    delay = max(0.0, x - x_in) / ref.cg
    return (ref.steady(x, t) - ref.sea) * ramp(t - delay, ref.Tsoft) * (t >= delay) + ref.sea


# ----------------------------------------------------------------- comparison
def phase_lag(t, cfd, ref, T):
    """Time shift of cfd behind ref (s, in [-T/2, T/2]) and the correlation at that shift."""
    dt = np.median(np.diff(t))
    a, b = cfd - cfd.mean(), ref - ref.mean()
    n = int(round(T / 2 / dt))
    best, lag = -np.inf, 0
    for s in range(-n, n + 1):
        c = np.dot(a[max(0, s):len(a) + min(0, s)], b[max(0, -s):len(b) - max(0, s)])
        if c > best:
            best, lag = c, s
    r = np.corrcoef(a, b)[0, 1]
    return lag * dt, r


def compare(ref, t, cfd, x):
    """Numbers for one gauge in the window: dict of the printed quantities."""
    out = {}
    if len(t) < 4:
        return out
    if ref is None:
        n, H, C, Tr, _, cmax, tmax = stats(t, cfd)
        return dict(H=H, crest=cmax, tcrest=tmax)
    r_eta = ref.steady(x, t)
    lag, r = phase_lag(t, cfd, r_eta, ref.Tref)
    if ref.kind == "regular":
        n, H, C, Tr, _, _, _ = stats(t, cfd)
        if n:
            out = dict(H=H, H_r=H / ref.H, crest_r=C / (ref.H / 2 + ref.a2), trough_r=Tr / (ref.H / 2 - ref.a2), lag=lag)
    else:
        i, j = int(np.argmax(cfd)), int(np.argmax(r_eta))
        out = dict(Hm0=4 * cfd.std(), Hm0_r=cfd.std() / r_eta.std(), crest=cfd[i], tcrest=t[i],
                   crest_lin=r_eta[j], tcrest_lin=t[j], crest_r=cfd[i] / r_eta[j], r=r, lag=lag)
    return out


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


def plot_profile(plt, args, data, results, sel, x0, zones, x_in, x_out, ref, t0, t1):
    """Wave height along the tank: H/H_th (regular) or Hm0/lin (irregular) against gauge x."""
    key, ylab = ("H_r", "H / H$_{th}$") if ref.kind == "regular" else ("Hm0_r", "H$_{m0}$ / H$_{m0,lin}$")
    xs = np.array([x0[i] for i in sel])
    fig, ax = plt.subplots(figsize=(10, args.panel_height + 1.4))
    xmin, xmax = xs.min() - 0.5, xs.max() + 0.5
    for kind, a, b in zones:
        ax.axvspan(a, b, color=WINDOW, lw=0, zorder=0)
        va, vb = max(a, xmin), min(b, xmax)                          # visible part of the zone
        if vb > va:
            ax.text(0.5 * (va + vb), 0.05, "%s\nzone" % kind.lower(), transform=ax.get_xaxis_transform(),
                    ha="center", va="bottom", fontsize=8, color=INK2, linespacing=1.0)
    ax.axhline(1.0, color=INK, lw=1.4, ls=(0, (4, 2)), label=ref.label, zorder=2)
    lo = 1.0
    xa = min((x for x in xs if x > x_in), default=xs[0])            # first and last gauge of the free tank
    xb = max((x for x in xs if x <= x_out), default=xs[-1])
    print("\nWave height from x = %g to %g m (%s, window %.2f - %.2f s):" % (xa, xb, key, t0, t1))
    for k, (label, x, t, eta) in enumerate(data):
        y = np.array([results[(label, i)].get(key, np.nan) for i in sel])
        c = CASE_COLORS[k % len(CASE_COLORS)]
        ax.plot(xs, y, color=c, lw=2, marker="o", ms=8, mec="white", mew=2, label="CFD " + label, zorder=3)
        lo = min(lo, np.nanmin(y))
        ya, yb = y[list(xs).index(xa)], y[list(xs).index(xb)]
        for xv, yv in ((xa, ya), (xb, yb)):
            ax.annotate("%.2f" % yv, (xv, yv), textcoords="offset points", xytext=(8, -4 - 10 * k),
                        fontsize=9, color=INK)
        print("  %-24s %.3f -> %.3f   loses %.1f %% of its height" % (label, ya, yb, 100 * (ya - yb) / ya))
    ax.set_xlim(xmin, xmax)
    ax.set_ylim(min(0.8, lo - 0.04) - 0.06, 1.06)                  # room for the zone labels
    ax.set_xlabel("gauge x [m]", color=INK2)
    ax.set_ylabel(ylab, color=INK2)
    ax.set_xticks(xs)
    ax.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#bdbdbd")
    ax.tick_params(colors=INK2, labelsize=9)
    what = "Wave height" if ref.kind == "regular" else "H$_{m0}$"
    fig.suptitle("%s along the tank (window %.1f - %.1f s)" % (what, t0, t1), x=0.01, ha="left", fontsize=12, color=INK)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=len(data) + 1, frameon=False, fontsize=9, labelcolor=INK)
    fig.tight_layout()
    out = args.out or os.path.join(args.cases[0], "gauges_profile.png")
    fig.savefig(out, dpi=140)
    print("\nFigure: %s" % out)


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
    ap.add_argument("--panel-height", type=float, default=2.0, metavar="IN",
                    help="height of each panel in inches (default 2.0; smaller for slides)")
    ap.add_argument("--profile", action="store_true",
                    help="instead of time series: H/H_th (Hm0/lin) against gauge x, one line per case, "
                         "every gauge (default file gauges_profile.png)")
    args = ap.parse_args()
    if args.profile and not args.gauges:
        args.all = True

    def application(case):
        try:
            return word(strip_comments(open(os.path.join(case, "system", "controlDict")).read()), "application")
        except OSError:
            return None

    # labels: folder name; if two cases share it, the solver (waveFoam, waveIsoFoam); else the path
    names = [os.path.basename(os.path.abspath(c)) for c in args.cases]
    apps = [application(c) for c in args.cases]
    common = os.path.commonpath([os.path.abspath(c) for c in args.cases]) if len(args.cases) > 1 else ""
    data = []
    for c, name, app in zip(args.cases, names, apps):
        g = read_waves2foam(c)
        if not g:
            sys.exit("%s: no postProcessing/surfaceElevation/*/surfaceElevation.dat (run ./Allrun)" % c)
        _, x, t, eta = g[0]
        if names.count(name) == 1:
            label = name
        elif app and apps.count(app) == 1:
            label = app
        else:
            label = os.path.relpath(os.path.abspath(c), common)
        data.append((label, x, t, eta))

    block, zones, sea = read_waves(args.cases[0])
    ref, wtype = make_reference(block, sea)
    x0 = data[0][1]
    sel, middle, x_in, x_out = pick_gauges(x0, zones, args)

    # comparison window, the same for every gauge selection
    t_end = min(d[2][-1] for d in data)
    t1 = args.end if args.end is not None else t_end
    if ref is not None:
        x_far = max([x_out] + [x0[i] for i in sel])
        t0 = ref.Tsoft + max(0.0, x_far - x_in) / ref.cg_slow + ref.extra_window
    else:
        t0 = 0.5 * t_end
    if args.start is not None:
        t0 = args.start
    elif ref is not None and t1 - t0 < 2 * ref.Tref:          # short record (run stopped early)
        x_far = max(x0[i] for i in sel)
        t0 = ref.Tsoft + max(0.0, x_far - x_in) / ref.cg_slow + ref.extra_window
        if t1 - t0 < 2 * ref.Tref:
            t0 = t1 - 2 * ref.Tref
        print("Note: the record ends at %.2f s, before the waves have crossed the free tank."
              "\n      Window %.2f - %.2f s instead; run the case to its endTime for the full comparison."
              % (t_end, t0, t1))

    if ref is not None:
        print(ref.describe())
        print("free tank x = %g .. %g m;  comparison window %.2f - %.2f s" % (x_in, x_out, t0, t1))
    else:
        print("No reference wave for waveType %s: CFD only" % wtype)

    # table
    if ref is not None and ref.kind == "irregular":
        head = ("%-26s %6s %8s %8s %8s %7s %8s %7s %6s %8s"
                % ("case / gauge", "x [m]", "Hm0 [m]", "Hm0/lin", "crest", "t [s]", "lin", "t [s]", "r", "lag [s]"))
    elif ref is not None:
        head = "%-26s %6s %8s %8s %8s %9s %8s" % ("case / gauge", "x [m]", "H [m]", "H/Hth", "crest/th", "trough/th", "lag [s]")
    else:
        head = "%-26s %6s %8s %8s %7s" % ("case / gauge", "x [m]", "H [m]", "crest", "t [s]")
    print("\n" + head)
    results = {}
    nan = float("nan")
    for label, x, t, eta in data:
        w = (t >= t0) & (t <= t1)
        for i in sel:
            j = int(np.argmin(abs(x - x0[i])))
            r = compare(ref, t[w], eta[w, j], x[j])
            results[(label, i)] = r
            name = (label + (" (middle)" if i == middle else ""))[:26]
            g = lambda k: r.get(k, nan)
            if ref is not None and ref.kind == "irregular":
                print("%-26s %6.2f %8.4f %8.3f %8.4f %7.2f %8.4f %7.2f %6.3f %8.3f"
                      % (name, x[j], g("Hm0"), g("Hm0_r"), g("crest"), g("tcrest"), g("crest_lin"),
                         g("tcrest_lin"), g("r"), g("lag")))
            elif ref is not None:
                print("%-26s %6.2f %8.4f %8.3f %8.3f %9.3f %8.3f"
                      % (name, x[j], g("H"), g("H_r"), g("crest_r"), g("trough_r"), g("lag")))
            else:
                print("%-26s %6.2f %8.4f %8.4f %7.2f" % (name, x[j], g("H"), g("crest"), g("tcrest")))
    if ref is not None:
        print("\nlag > 0: the CFD wave arrives later than the reference (peak period %.3f s)" % ref.Tref)
        if ref.kind == "irregular":
            print("crest: largest crest in the window, CFD and linear input wave; r: correlation coefficient")

    # figure
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if args.profile:
        if ref is None:
            sys.exit("--profile needs a reference wave (Stokes or irregular inlet)")
        plot_profile(plt, args, data, results, sel, x0, zones, x_in, x_out, ref, t0, t1)
        return

    n = len(sel)
    head_in = 0.6                                # inches for the title and the legend line
    fig_h = args.panel_height * n + head_in + 0.5
    fig, axes = plt.subplots(n, 1, figsize=(10, fig_h), sharex=True, squeeze=False)
    axes = axes[:, 0]
    tt = np.linspace(0, t_end, int(t_end * 100) + 1)
    lim = 1.15 * max(np.nanmax(abs(d[3][:, [int(np.argmin(abs(d[1] - x0[i]))) for i in sel]] - sea)) for d in data)
    for ax, i in zip(axes, sel):
        ax.axvspan(t0, t1, color=WINDOW, lw=0, zorder=0)
        if ref is not None:
            curve = reference_curve(ref, x0[i], tt, x_in)
            lim = max(lim, 1.15 * np.max(abs(curve - sea)))
            ax.plot(tt, curve, color=INK, lw=1.4, ls=(0, (4, 2)), label=ref.label, zorder=3)
        for k, (label, x, t, eta) in enumerate(data):
            j = int(np.argmin(abs(x - x0[i])))
            ax.plot(t, eta[:, j], color=CASE_COLORS[k % len(CASE_COLORS)], lw=2 if ref is None or ref.kind == "regular" else 1.6,
                    label="CFD " + label, zorder=2)
        name = "x = %g m" % x0[i] + ("  (middle of the free tank)" if i == middle else "")
        if not x_in < x0[i] < x_out:
            name += "  (in a relaxation zone)"
        ax.set_title(name, loc="left", fontsize=10, color=INK, pad=4, fontweight="bold" if i == middle else "normal")
        r = results[(data[0][0], i)]
        if ref is not None and ref.kind == "regular" and r:
            ax.set_title("H/H$_{th}$ = %.2f    lag = %+.2f s" % (r["H_r"], r["lag"]), loc="right", fontsize=9, color=INK2, pad=4)
        elif ref is not None and r:
            ax.set_title("Hm0/lin = %.2f    crest/lin = %.2f    r = %.2f" % (r["Hm0_r"], r["crest_r"], r["r"]),
                         loc="right", fontsize=9, color=INK2, pad=4)
        ax.set_ylim(sea - lim, sea + lim)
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
    title = ref.title if ref is not None else "Wave gauges"
    fig.suptitle(title, x=0.01, ha="left", va="top", fontsize=12, color=INK, y=1 - 0.12 / fig_h)
    fig.legend(handles, labels, loc="upper left", ncol=len(labels), frameon=False, fontsize=9,
               bbox_to_anchor=(0.005, 1 - 0.42 / fig_h), labelcolor=INK)
    fig.tight_layout(rect=(0, 0, 1, 1 - head_in / fig_h), h_pad=1.2)
    out = args.out or os.path.join(args.cases[0], "gauges_vs_theory.png")
    fig.savefig(out, dpi=140)
    print("\nFigure: %s" % out)


if __name__ == "__main__":
    main()
