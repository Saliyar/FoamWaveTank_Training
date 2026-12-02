#!/usr/bin/env python3
"""
Day 4 wave-only level study: the wave at the probe, plain waveIsoFoam against
waveIsoFoamSWENSE on the meshes L0 .. L4.

    python3 compareWaveLevels.py DIR --wave regular
    python3 compareWaveLevels.py DIR --wave irregular --plot irregular.png
    python3 compareWaveLevels.py DIR --wave regular --plot regular.png --csv regular.csv

DIR holds the case folders <wave>_plain_L<k> and <wave>_SWENSE_L<k> made by
Day4_SWENSE/HandsonExercise/WaveLevels/runLevels.sh. For every case the
script reads the wave gauge at the probe (--probe, default x = 0 m; the cells
there are the same on every level) and compares it, in the window --start ..
--end, with

  - the finest plain run found, normally <wave>_plain_L4 ("ref" columns), and
  - the target wave: Stokes II for the regular wave (H, T of the case), the
    sum of the wave components for the irregular wave ("tgt" columns).

Columns
    std      standard deviation of the elevation [mm]  (Hs = 4 std for the sea)
    a1, a2   amplitudes at the wave period and at half of it [mm]  (regular)
    crest    highest elevation in the window [mm]
    err      rms of (case - reference) in percent of the rms of the reference
    corr     correlation coefficient with the reference
    core-h   cores x run time of the solver

The window is the last --periods wave periods for the regular wave (default
10) and from --start (default 20 s) to the end for the irregular wave.

Needs numpy (matplotlib for --plot).
"""
import argparse
import glob
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from waveStats import read_waves2foam  # noqa: E402
from compareLevels import harmonics, cost  # noqa: E402

G = 9.81


def wavenumber(T, h):
    """Linear dispersion, omega^2 = g k tanh(k h)."""
    om = 2 * np.pi / T
    k = om * om / G
    for _ in range(100):
        k = om * om / (G * np.tanh(k * h))
    return k


def entry(text, key, default=None):
    m = re.search(r"^\s*%s\s+([^;\s]+)\s*;" % key, text, re.M)
    return float(m.group(1)) if m else default


def foam_list(text, key):
    m = re.search(r"%s\s+nonuniform\s+List<(scalar|vector)>\s*\d+\s*\((.*?)\n\s*\)\s*;" % key, text, re.S)
    if not m:
        return None
    v = np.array([float(s) for s in re.findall(r"[-+0-9.eE]+", m.group(2))])
    return v.reshape(-1, 3) if m.group(1) == "vector" else v


def target_regular(case, x, t, depth):
    """Stokes II of the ESI wave model (StokesIIWaveModel.C), phase 1.5 pi."""
    s = open(os.path.join(case, "constant", "waveProperties")).read()
    H, T = entry(s, "waveHeight"), entry(s, "wavePeriod")
    k = wavenumber(T, depth)
    sg = np.tanh(k * depth)
    th = k * x - 2 * np.pi / T * t + 1.5 * np.pi
    return H / 2 * np.cos(th) + k * H * H / 4 * (3 - sg * sg) / (4 * sg ** 3) * np.cos(2 * th), T


def target_irregular(case, x, t):
    """Sum of the components written by setWaveParameters (waves2Foam irregular)."""
    s = open(os.path.join(case, "constant", "waveProperties")).read()
    a, f, ph, k = (foam_list(s, n) for n in ("amplitude", "frequency", "phaselag", "waveNumber"))
    if a is None:
        return None, None
    e = np.zeros_like(t)
    for ai, fi, pi, ki in zip(a, f, ph, k):
        e += ai * np.cos(2 * np.pi * fi * t - ki[0] * x + pi)
    return e, entry(s, "Tp")


def read_probe(case, xp):
    g = read_waves2foam(case)
    if not g:
        return None
    _, x, t, e = g[0]
    i = int(np.argmin(np.abs(x - xp)))
    return x[i], t, e[:, i]


def err_corr(y, ref):
    r = ref - ref.mean()
    return 100 * np.sqrt(np.mean((y - ref) ** 2)) / np.sqrt(np.mean(r ** 2)), np.corrcoef(y, ref)[0, 1]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dir", nargs="?", default=".")
    ap.add_argument("--wave", choices=("regular", "irregular"), default="regular")
    ap.add_argument("--probe", type=float, default=0.0, help="x of the gauge [m] (default 0)")
    ap.add_argument("--start", type=float, help="start of the window [s]")
    ap.add_argument("--end", type=float, help="end of the window [s] (default: end of the shortest run)")
    ap.add_argument("--periods", type=float, default=10, help="regular wave: window = last PERIODS periods")
    ap.add_argument("--depth", type=float, default=0.5)
    ap.add_argument("--zoom", nargs=2, type=float, metavar=("T0", "T1"), help="time range of the plotted series")
    ap.add_argument("--plot", metavar="PNG")
    ap.add_argument("--csv", metavar="CSV")
    a = ap.parse_args()

    cases = {}
    for d in sorted(glob.glob(os.path.join(a.dir, a.wave + "_*_L[0-9]"))):
        m = re.search(r"_(plain|SWENSE)_L(\d)$", d)
        if not m:
            continue
        p = read_probe(d, a.probe)
        if p is None:
            print("no gauge data in", d)
            continue
        cases[(m.group(1), int(m.group(2)))] = dict(dir=d, x=p[0], t=p[1], e=p[2])
    if not cases:
        sys.exit("no %s_plain_L<k> / %s_SWENSE_L<k> folders with gauge data in %s" % (a.wave, a.wave, a.dir))

    t1 = a.end if a.end else min(c["t"][-1] for c in cases.values())
    for key in list(cases):
        if cases[key]["t"][-1] < t1 - 0.5:
            print("%s L%d stops at %.1f s, before the end of the window: left out" % (key + (cases[key]["t"][-1],)))
            del cases[key]
    any_case = next(iter(cases.values()))
    xg = any_case["x"]
    dt = 0.02
    tu = np.arange(0.0, t1 + 1e-9, dt)
    if a.wave == "regular":
        tgt, T = target_regular(any_case["dir"], xg, tu, a.depth)
        t0 = a.start if a.start is not None else t1 - a.periods * T
    else:
        src = cases.get(("SWENSE", 4)) or cases.get(("plain", 4)) or any_case
        tgt, T = target_irregular(src["dir"], xg, tu)
        t0 = a.start if a.start is not None else 20.0
    w = (tu >= t0) & (tu <= t1)
    ref_key = ("plain", max(k for s, k in cases if s == "plain")) if any(s == "plain" for s, _ in cases) else None

    for c in cases.values():
        c["u"] = np.interp(tu, c["t"], c["e"])
    ref = cases[ref_key]["u"] if ref_key else None

    rows = []
    hdr = "%-11s %7s" % ("case", "std")
    hdr += " %7s %7s" % ("a1", "a2") if a.wave == "regular" else ""
    hdr += " %7s | %7s %6s | %7s %6s | %7s" % ("crest", "err ref", "corr", "err tgt", "corr", "core-h")
    print("Probe at x = %.2f m, window %.1f - %.1f s (%s wave)%s" %
          (xg, t0, t1, a.wave, "" if ref_key is None else ", reference %s L%d" % ref_key))
    print("elevations in mm; err in percent of the rms of the reference\n" + hdr)

    def line(name, y, costs):
        r = {"case": name, "std": 1e3 * np.std(y[w]), "crest": 1e3 * np.max(y[w])}
        s = "%-11s %7.1f" % (name, r["std"])
        if a.wave == "regular":
            _, r["a1"], r["a2"] = (1e3 * v for v in harmonics(tu, y, t0, t1, T))
            s += " %7.1f %7.1f" % (r["a1"], r["a2"])
        s += " %7.1f |" % r["crest"]
        for tag, rf in (("ref", ref), ("tgt", tgt)):
            if rf is None or rf is y:
                r["err " + tag], r["corr " + tag] = (0.0, 1.0) if rf is y else (np.nan, np.nan)
            else:
                r["err " + tag], r["corr " + tag] = err_corr(y[w], rf[w])
            s += " %7.1f %6.3f |" % (r["err " + tag], r["corr " + tag])
        r["core-h"] = costs
        s += " %7.2f" % costs if costs == costs else "       -"
        rows.append(r)
        print(s)

    if tgt is not None:
        line("target", tgt, np.nan)
    for key in sorted(cases, key=lambda k: (k[1], k[0] != "plain")):
        c = cost(cases[key]["dir"])
        line("%s L%d" % key, cases[key]["u"], c[2] * c[1] / 3600 if c else np.nan)

    if a.csv:
        keys = [k for k in ("case", "std", "a1", "a2", "crest", "err ref", "corr ref", "err tgt", "corr tgt", "core-h") if k in rows[0]]
        with open(a.csv, "w") as f:
            f.write(",".join(keys) + "\n")
            for r in rows:
                f.write(",".join(r[k] if k == "case" else "%.4g" % r[k] for k in keys) + "\n")
        print("wrote", a.csv)

    if a.plot:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        levels = sorted({k for _, k in cases})
        z0, z1 = a.zoom if a.zoom else ((t1 - 4 * T, t1) if a.wave == "regular" else (max(t0, t1 - 30), t1))
        z = (tu >= z0) & (tu <= z1)
        fig = plt.figure(figsize=(15, max(2.1 * len(levels) + 1.2, 6)))
        gs = fig.add_gridspec(len(levels), 2, width_ratios=(2.6, 1), hspace=0.12, wspace=0.16)
        col = {"plain": "tab:red", "SWENSE": "tab:blue"}
        for i, L in enumerate(levels):
            ax = fig.add_subplot(gs[i, 0])
            if tgt is not None:
                ax.plot(tu[z], 1e3 * tgt[z], "k-", lw=2.2, alpha=0.35, label="target")
            if ref is not None:
                ax.plot(tu[z], 1e3 * ref[z], "k--", lw=0.9, label="plain L%d" % ref_key[1])
            for s in ("plain", "SWENSE"):
                if (s, L) in cases:
                    ax.plot(tu[z], 1e3 * cases[(s, L)]["u"][z], color=col[s], lw=1.2, label=s)
            ax.set_ylabel("L%d\neta [mm]" % L)
            ax.grid(alpha=0.3)
            ax.set_xlim(z0, z1)
            if i == 0:
                ax.legend(ncol=4, fontsize=8, loc="upper right")
                ax.set_title("%s wave at the probe x = %.2f m" % (a.wave.capitalize(), xg), fontsize=11)
            if i < len(levels) - 1:
                ax.set_xticklabels([])
            else:
                ax.set_xlabel("t [s]")
        byname = {r["case"]: r for r in rows}
        right = gs[:, 1].subgridspec(2, 1, hspace=0.25)
        ax1 = fig.add_subplot(right[0])
        ax2 = fig.add_subplot(right[1])
        for s in ("plain", "SWENSE"):
            Ls = [L for L in levels if (s, L) in cases]
            ax1.plot(Ls, [byname["%s L%d" % (s, L)]["err tgt"] for L in Ls], "o-", color=col[s], label=s + ", to the target")
            ax1.plot(Ls, [byname["%s L%d" % (s, L)]["err ref"] for L in Ls], "s--", color=col[s], alpha=0.6, mfc="none",
                     label=s + ", to plain L%d" % ref_key[1] if ref_key else None)
            q = "a1" if a.wave == "regular" else "std"
            ax2.plot(Ls, [byname["%s L%d" % (s, L)][q] for L in Ls], "o-", color=col[s], label=s)
        if "target" in byname:
            ax2.axhline(byname["target"][q], color="k", lw=1, ls=":", label="target")
        ax1.set_ylabel("error [% of the rms]")
        ax1.set_title("Difference at the probe, %.0f - %.0f s" % (t0, t1), fontsize=10)
        ax1.set_ylim(bottom=0)
        ax1.legend(fontsize=7)
        ax2.set_ylabel("first-harmonic amplitude [mm]" if a.wave == "regular" else "standard deviation [mm]")
        ax2.set_xlabel("mesh level")
        ax2.legend(fontsize=8)
        for ax in (ax1, ax2):
            ax.set_xticks(levels)
            ax.set_xticklabels(["L%d" % L for L in levels])
            ax.grid(alpha=0.3)
        fig.savefig(a.plot, dpi=130, bbox_inches="tight")
        print("wrote", a.plot)


if __name__ == "__main__":
    main()
