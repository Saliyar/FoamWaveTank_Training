#!/usr/bin/env python3
"""
Section view (x-z cut) of a 2D OpenFOAM case: the mesh, the water (alpha.water),
the body, and the SWENSE bodyZone. One row per case.

    # the mesh of three cases, full tank and a zoom on the box
    python3 Tools/plotSection.py coarse medium fine --time 0 --zoom -0.75 0.75 -0.25 0.25 --out mesh.png
    # the water at t = 20 s in two cases
    python3 Tools/plotSection.py ../plain ../swense --time 20 --zoom -0.75 0.75 -0.25 0.25 --out t20.png

The title of each row gives the cell size at the still water level and the cells
per wave length L and per wave height H of the Day 3/4 wave (H = 0.1195 m,
T = 1.993 s, depth 0.5 m; change with --wave H T depth).

In the plot:
  blue          alpha.water of the case at --time (if the field is there)
  black line    the free surface of the case (alpha.water = 0.5)
  red dashes    the incident wave of a SWENSE case (alphaI = 0.5)
  orange        outline of the cellZones (bodyZone: where SWENSE solves Uc, pc)
  thick black   the walls of the body (and the tank)
  dotted lines  still water level, Stokes II crest and trough (mesh-only view)

The mesh is read from <time>/polyMesh if it is there (moving mesh), otherwise from
constant/polyMesh; ASCII files only. Needs numpy and matplotlib.
"""
import argparse
import os
import re

import numpy as np

NUM = r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?"


def body(path):
    s = open(path).read()
    i = s.find("FoamFile")
    return s[s.find("}", i) + 1:] if i >= 0 else s


def first_list(s):
    m = re.search(r"(\d+)\s*\(", s)
    return int(m.group(1)), s[m.end():]


def read_points(case, time):
    for p in (os.path.join(case, time, "polyMesh", "points"), os.path.join(case, "constant", "polyMesh", "points")):
        if os.path.exists(p):
            n, s = first_list(body(p))
            return np.array(re.findall(NUM, s)[:3 * n], float).reshape(n, 3)
    raise SystemExit("%s: no polyMesh/points" % case)


def read_faces(case):
    n, s = first_list(body(os.path.join(case, "constant", "polyMesh", "faces")))
    out = []
    for m in re.finditer(r"\d+\s*\(([\d\s]+)\)", s):
        out.append([int(v) for v in m.group(1).split()])
        if len(out) == n:
            break
    return out


def read_labels(path):
    n, s = first_list(body(path))
    return np.array(re.findall(r"\d+", s)[:n], int)


def read_boundary(case):
    s = body(os.path.join(case, "constant", "polyMesh", "boundary"))
    out = {}
    for m in re.finditer(r"(\w+)\s*\{([^}]*)\}", s):
        d = dict(re.findall(r"(\w+)\s+([^;]+);", m.group(2)))
        out[m.group(1)] = (d.get("type", ""), int(d["startFace"]), int(d["nFaces"]))
    return out


def read_zones(case):
    p = os.path.join(case, "constant", "polyMesh", "cellZones")
    if not os.path.exists(p):
        return {}
    s = body(p)
    out = {}
    for m in re.finditer(r"(\w+)\s*\{\s*type\s+cellZone;\s*cellLabels\s+List<label>\s*(\d+)\s*\(", s):
        n = int(m.group(2))
        out[m.group(1)] = np.array(re.findall(r"\d+", s[m.end():])[:n], int)
    return out


def read_field(case, time, name, ncells):
    p = os.path.join(case, time, name)
    if not os.path.exists(p):
        return None
    s = body(p)
    m = re.search(r"internalField\s+uniform\s+(%s)" % NUM, s)
    if m:
        return np.full(ncells, float(m.group(1)))
    m = re.search(r"internalField\s+nonuniform\s+List<scalar>\s*(\d+)\s*\(", s)
    if not m:
        return None
    return np.array(re.findall(NUM, s[m.end():])[:int(m.group(1))], float)


def stokes2(H, T, h, g=9.81):
    w = 2 * np.pi / T
    k = w * w / g
    for _ in range(200):
        k = w * w / (g * np.tanh(k * h))
    s = np.tanh(k * h)
    a2 = k * H * H / 16 * (3 - s * s) / s ** 3
    return 2 * np.pi / k, H / 2 + a2, H / 2 - a2


class Section:
    """The faces of the case on its y-min side: one polygon per cell."""

    def __init__(self, case, time):
        self.case = case
        pts = read_points(case, time)
        faces = read_faces(case)
        owner = read_labels(os.path.join(case, "constant", "polyMesh", "owner"))
        self.ncells = owner.max() + 1
        ymin = pts[:, 1].min()
        tol = 1e-6 * (pts[:, 1].max() - ymin)
        side = pts[:, 1] < ymin + tol
        self.poly, self.cell, sface = [], [], []
        bnd = read_boundary(case)
        first_bnd = min(s for _, s, _ in bnd.values())
        for f in range(first_bnd, len(faces)):
            if all(side[faces[f]]):
                self.poly.append(pts[faces[f]][:, [0, 2]])
                self.cell.append(owner[f])
                sface.append(f)
        self.cell = np.array(self.cell)
        order = np.argsort(self.cell)
        self.poly = [self.poly[i] for i in order]
        self.cell = self.cell[order]
        sface = [sface[i] for i in order]
        if len(self.cell) != self.ncells:
            raise SystemExit("%s: %d cells, %d faces on the y-min side: is the case 2D (one cell in y)?"
                             % (case, self.ncells, len(self.cell)))
        self.cent = np.array([p.mean(axis=0) for p in self.poly])
        # walls: the y-min edge of every boundary face that is not empty
        self.walls = []
        for name, (typ, start, n) in bnd.items():
            if typ == "empty":
                continue
            for f in range(start, start + n):
                e = [v for v in faces[f] if side[v]]
                if len(e) == 2:
                    self.walls.append(pts[e][:, [0, 2]])
        self.zones = read_zones(case)
        # cell size at the still water level (z = 0), on the mesh as built (constant/polyMesh),
        # not on the moved mesh
        p0 = read_points(case, "constant")
        poly0 = [p0[faces[f]][:, [0, 2]] for f in sface]
        lo = np.array([p[:, 1].min() for p in poly0])
        hi = np.array([p[:, 1].max() for p in poly0])
        wl = (lo <= 0) & (hi > 0)
        dx = np.array([np.ptp(p[:, 0]) for p in poly0])
        self.dx = (dx[wl].min(), dx[wl].max())     # graded meshes: finest and coarsest
        self.dz = np.median((hi - lo)[wl])

    def outline(self, cells):
        """Edges of the union of the given cells (edges used by one cell only)."""
        count = {}
        for c in cells:
            p = self.poly[c]
            for i in range(len(p)):
                a, b = tuple(np.round(p[i], 9)), tuple(np.round(p[(i + 1) % len(p)], 9))
                k = (a, b) if a < b else (b, a)
                count[k] = count.get(k, 0) + 1
        return [np.array(k) for k, n in count.items() if n == 1]


def contour(ax, sec, val, **kw):
    import matplotlib.tri as mtri
    tri = mtri.Triangulation(sec.cent[:, 0], sec.cent[:, 1])
    x, z = sec.cent[tri.triangles, 0], sec.cent[tri.triangles, 1]
    edge = np.max(np.hypot(x - np.roll(x, 1, 1), z - np.roll(z, 1, 1)), axis=1)
    # drop triangles that bridge a hole (the body): longer than the cells they join
    size = np.array([np.hypot(np.ptp(p[:, 0]), np.ptp(p[:, 1])) for p in sec.poly])
    tri.set_mask(edge > 1.6 * size[tri.triangles].max(axis=1))
    return ax.tricontour(tri, val, levels=[0.5], **kw)


def draw(ax, sec, alpha, alphaI, xlim, zlim, waveinfo, lw):
    from matplotlib.collections import LineCollection, PolyCollection
    keep = [i for i, p in enumerate(sec.poly)
            if p[:, 0].max() >= xlim[0] and p[:, 0].min() <= xlim[1]
            and p[:, 1].max() >= zlim[0] and p[:, 1].min() <= zlim[1]]
    polys = [sec.poly[i] for i in keep]
    if alpha is not None:
        pc = PolyCollection(polys, array=alpha[keep], cmap="Blues", clim=(-0.25, 1.6),
                            edgecolors="0.35", linewidths=lw)
    else:
        pc = PolyCollection(polys, facecolors="none", edgecolors="0.35", linewidths=lw)
    ax.add_collection(pc)
    if alpha is not None:
        contour(ax, sec, alpha, colors="k", linewidths=1.0)
    if alphaI is not None:
        contour(ax, sec, alphaI, colors="r", linewidths=1.0, linestyles="--")
    for name, cells in sec.zones.items():
        ax.add_collection(LineCollection(sec.outline(cells), colors="darkorange", linewidths=1.6))
    ax.add_collection(LineCollection(sec.walls, colors="k", linewidths=1.8))
    if alpha is None and waveinfo:
        L, crest, trough = waveinfo
        ax.axhline(0, color="tab:blue", lw=1.0, ls=":")
        ax.axhline(crest, color="tab:red", lw=0.8, ls=":")
        ax.axhline(-trough, color="tab:red", lw=0.8, ls=":")
    ax.set_xlim(*xlim)
    ax.set_ylim(*zlim)
    ax.set_aspect("equal")
    ax.tick_params(labelsize=7)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cases", nargs="+")
    ap.add_argument("--time", default="0", help="time folder (default 0; the mesh only if it has no alpha.water)")
    ap.add_argument("--zoom", nargs=4, type=float, metavar=("X0", "X1", "Z0", "Z1"), help="add a zoomed view")
    ap.add_argument("--labels", nargs="+", help="row titles (default: the case paths)")
    ap.add_argument("--wave", nargs=3, type=float, default=(0.1195, 1.993, 0.5), metavar=("H", "T", "DEPTH"))
    ap.add_argument("--out", default="section.png")
    a = ap.parse_args()

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    H = a.wave[0]
    L, crest, trough = stokes2(*a.wave)
    secs = [Section(c, a.time) for c in a.cases]
    full = (min(s.cent[:, 0].min() for s in secs) - 0.05, max(s.cent[:, 0].max() for s in secs) + 0.05)
    fz = (min(p[:, 1].min() for s in secs for p in s.poly), max(p[:, 1].max() for s in secs for p in s.poly))
    ncol = 2 if a.zoom else 1
    wfull = 9.0
    hrow = wfull * (fz[1] - fz[0]) / (full[1] - full[0])
    if a.zoom:
        wz = 5.0
        hrow = max(hrow, wz * (a.zoom[3] - a.zoom[2]) / (a.zoom[1] - a.zoom[0]))
    fig, axs = plt.subplots(len(secs), ncol, figsize=(wfull + (wz if a.zoom else 0), (hrow + 0.75) * len(secs)),
                            squeeze=False, gridspec_kw=dict(width_ratios=[wfull, wz] if a.zoom else [1]))
    for r, sec in enumerate(secs):
        alpha = read_field(sec.case, a.time, "alpha.water", sec.ncells)
        alphaI = read_field(sec.case, a.time, "alphaI", sec.ncells)
        lw = 0.3 if sec.ncells < 5000 else 0.12
        draw(axs[r, 0], sec, alpha, alphaI, full, fz, (L, crest, trough), lw)
        lab = a.labels[r] if a.labels and r < len(a.labels) else os.path.relpath(sec.case)
        d0, d1 = sec.dx
        if d1 > 1.05 * d0:
            dxs = "dx = %.4f - %.4f m" % (d0, d1)
            nl = "%.0f - %.0f cells per L" % (L / d1, L / d0)
        else:
            dxs, nl = "dx = %.4f m" % d1, "%.0f cells per L" % (L / d1)
        info = "%d cells;  at z = 0: %s, dz = %.4f m;  %s (%.2f m), %.1f cells per H" % (
            sec.ncells, dxs, sec.dz, nl, L, H / sec.dz)
        tl = "%s   (t = %s s)" % (lab, a.time) if alpha is not None else lab
        axs[r, 0].set_title(tl + "\n" + info, fontsize=8, loc="left")
        axs[r, 0].set_ylabel("z [m]", fontsize=8)
        if a.zoom:
            draw(axs[r, 1], sec, alpha, alphaI, a.zoom[:2], a.zoom[2:], (L, crest, trough), 0.4)
            axs[r, 1].set_title("zoom", fontsize=8, loc="left")
    for ax in axs[-1]:
        ax.set_xlabel("x [m]", fontsize=8)
    fig.tight_layout()
    fig.savefig(a.out, dpi=150)
    print("plot:", a.out)


if __name__ == "__main__":
    main()
