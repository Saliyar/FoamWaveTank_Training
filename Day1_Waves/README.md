# Day 1 - Waves

2D numerical wave flume (18 m long, 0.5 m deep, about 33 000 cells) with
waves2Foam relaxation zones. The same three cases are given for two solvers:

- `HandsonExercise/waveIsoFoam/`: `waveIsoFoam` (isoAdvector interface)
- `HandsonExercise/ExtraExercisesToPlay/waveFoam/`: `waveFoam` (MULES interface), to play with

```
x = 0 ---- 3 ----------------------------- 12 --------------- 18 m
    | inlet |          working region       |   outlet zone   |
    | zone  |  gauges x = 4, 6, 8, 10, 12   |   (absorption)  |
```

| Case (in both folders) | Wave | `endTime` |
|------|------|-----------|
| `01_regularWaves` | Stokes 2nd order, H = 0.08 m, T = 1.5 s | 20 s |
| `02_irregularWaves` | JONSWAP, Hs = 0.06 m, Tp = 1.5 s, gamma 3.3, 100 components, random phases | 40 s |
| `03_focusedWave` | NewWave (JONSWAP), crest 0.06 m focused at x = 8 m, t = 15 s | 22 s |

Steps in `Allrun`: `blockMesh` -> `setWaveParameters` (reads
`constant/waveProperties.input`) -> `relaxationZoneLayout` -> `setWaveField`
-> `waveGaugesNProbes` (reads `constant/probeDefinitions`) -> the solver
(`application` in `system/controlDict`).

Surface elevation: `postProcessing/surfaceElevation/0/surfaceElevation.dat`.

Gauges against the input wave: in any of the three cases (either folder), after `./Allrun`,

```
python3 ../../../../Tools/plotGauges.py --middle    # x = 8 m, the middle of the free tank
python3 ../../../../Tools/plotGauges.py             # all gauges between the relaxation zones
```

plots the gauges against the wave the inlet generates (`gauges_vs_theory.png`). For
`01_regularWaves` that is Stokes II theory, and it prints H/H_theory and the phase lag in the
window of steady waves. For `02_irregularWaves` and `03_focusedWave` there is no theory of the
nonlinear wave: the reference is the linear input wave (the sum of the N components), and it
prints Hm0, the largest crest and its time (for `03`, the focused crest at x = 8 m) and the
correlation r. With
`python3 ../../../../Tools/plotGauges.py . ../../ExtraExercisesToPlay/waveFoam/01_regularWaves`
(from `waveIsoFoam/01_regularWaves`) waveIsoFoam and waveFoam are on the same panels.

Compare the solvers, from the repository root, with `python3 Tools/waveStats.py <waveFoam case> <waveIsoFoam case> --start 12`:
how much wave height does each lose along the tank? `python3 Tools/plotGauges.py --profile <waveFoam case> <waveIsoFoam case>`
plots H/H_theory at every gauge, one line per solver (`gauges_profile.png`). On the course mesh
(20 s runs) waveFoam loses about 7 % and waveIsoFoam about 10 % of the height from x = 4 to 12 m.

Things to try: change H or T, the length of the relaxation zones, the
number of spectral components or the focus point and time.

## The waves of Day 2, 3 and 4 in the empty tank (`HandsonExercise/WavesForDay2Day3/`, cases 04 - 06)

The same tank, mesh, wave generation and gauges as the floating-body cases
of the later days, without the body. Run them on Day 1 to see the incident
wave the box will meet; compare with the Day 2 - 4 gauges upstream of the box.

| Case | Same wave as | Wave | Tank | Solver |
|------|--------------|------|------|--------|
| `04_floatingBoxRegularWaves` | Day 2 `01_freeBoxRegularWaves` | StokesV, H = 0.1 m, T = 1.2 s (OpenFOAM waveModels) | depth 0.4 m, x = 0 .. 8 m | `interIsoFoam` |
| `05_floatingBoxFocusedWave` | Day 2 `02_freeBoxFocusedWave` | NewWave JONSWAP, Tp = 1.2 s, crest 0.06 m at x = 2 m, t = 10 s (waves2Foam) | depth 0.4 m, x = -2 .. 8 m | `waveIsoFoam` |
| `06_mooredBoxRegularWaves` | Day 3 and Day 4 | StokesII, H = 0.1195 m, T = 1.993 s (OpenFOAM waveModels) | depth 0.5 m, x = -2.5 .. 2.5 m | `interIsoFoam` |

The box position is x = 2 m (Day 2) and x = 0 (Day 3, 4); each case has a
gauge there. `04` and `05` use the Day 2 course meshes (7280 and 9520 cells) and take
about 1 minute each in serial; `06` takes about 10 minutes. These meshes damp the waves:
at the box the focused crest of `05` is 0.042 m, against 0.048 m on a 2x finer mesh and
0.06 m nominal (linear focus). Measure the wave here before you judge the Day 2 motions.

Wave statistics at every gauge (mean wave height, crest, trough, period):

```
python3 ../../../../Tools/waveStats.py . --start 8        # in a case folder
```

`04` also has the measured gauge record of the experiment
(`Ren2015data/H010WaveGauge`, as in Day 2).

## Potential-flow waves: HOS-NWT and CFD (`HandsonExercise/potentialFlowDrivenWaves`)

The same kinds of waves computed first with the potential-flow wave tank
HOS-NWT (`HOS/`) and then in a shorter CFD domain coupled to it with Grid2Grid
(`CFD/`). Hands-on: `RegularWaves`, `IrregularWaves` and
`WavemakerMotion/{Piston,Flap}`. To try on your own, in
`HOS/ExtraExercisesToPlay/` and `CFD/ExtraExercisesToPlay/`: `FocusingWaves` and
the Day 2 - 4 waves `FloatingBoxRegularWaves`, `FloatingBoxFocusedWave` and
`MooredBoxRegularWaves`.
See `potentialFlowDrivenWaves/README.md`. HOS-NWT must be installed: see
[Installing HOS-NWT](../README.md#installing-hos-nwt).

## Slides

`Slides/Day1_Waves_HandsOn.pdf` is the background for the hands-on: wave input,
mesh, gauges, boundary conditions, schemes, HOS-NWT and the Grid2Grid coupling.
To edit it, change `Slides/Day1_Waves_HandsOn.tex` (LaTeX Beamer) and run
`pdflatex Day1_Waves_HandsOn.tex` twice in `Slides/`.
