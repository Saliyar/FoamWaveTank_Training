# Day 4 - SWENSE: waves only, and the moored box

SWENSE splits the solution into a known incident wave (Stokes II, or HOS-NWT for the
focused wave) and a complementary field (`Uc`, `pc`) caused by the body. The solver
computes the complementary field in `bodyZone` (the cells around the box, |x| < 0.5 m).
In an empty tank the wave outside `bodyZone` is the incident wave, so it does not lose
height or reflect on the way through the tank. With the box, the waves scattered and
radiated by the box also travel out of `bodyZone` to the gauges.

All cases use the Day 3 tank (5 m long, 0.5 m deep), the Day 3 wave (Stokes II,
H = 0.1195 m, T = 1.993 s, L = 4.04 m) and the same gauges (x = -2 ... 2 m). The solver is
`waveIsoFoamSWENSE` from `./Allwmake` of FoamWaveTank (set `SOLVER=...` for another build).

| Case | What | Solver |
|------|------|--------|
| `WaveOnly/waveIsoFoam` | empty tank, wave generated at the inlet (as Day 3) | `waveIsoFoam` |
| `WaveOnly/waveIsoFoamSWENSE` | empty tank, SWENSE | `waveIsoFoamSWENSE` |
| `WaveIsoFoamSWENSE/mooredBox` | Day 3 moored box, sixDoFRigidBodyMotion + MoorDyn | `waveIsoFoamSWENSE` |
| `WaveIsoFoamSWENSE/mooredBoxFocusedWave` | the same box in a focused wave from HOS-NWT | `waveIsoFoamSWENSE` |

The plain moored box is the Day 3 case `Day3_MooredBox/HandsonExercise/waveIsoFoam/mooredBox`.
Run each case on the three meshes of the study, e.g. `MESH=fs40 ./Allrun` (copy the case
folder once per mesh), then compare (plots and tables of our runs are in `Results/`):

    # wave only, from Day4_SWENSE/HandsonExercise/WaveOnly
    python3 ../../../Tools/compareSWENSE.py waves plain_fs40 plain_fs80 plain_fs160 \
                                                  SWENSE_fs40 SWENSE_fs80 SWENSE_fs160 --plot waves.png
    # moored box, two cases or more
    python3 ../../Tools/compareSWENSE.py moored <plain case> <SWENSE case> --plot moored.png
    # x-z cut of the mesh and the water at t = 20 s, with a zoom on the box
    python3 ../../../../Tools/plotSection.py <case1> <case2> --time 20 --zoom -1 1 -0.25 0.25 --out section.png

## The meshes: fs40, fs80, fs160

The study keeps the mesh around the box fixed and changes only the free surface away
from it (`system/meshSize.fs40|fs80|fs160`, `Results/mesh_sections.png`):

- |x| < 0.5 m (the box, the mesh motion and the SWENSE `bodyZone`): the same 720 cells
  in all three meshes, dx = 0.025 m, 8 cells along and 5 across the box, the same
  520-cell `bodyZone`.
- Away from the box: 40, 80 or 160 cells per wave length (dx = 0.102, 0.050, 0.025 m),
  reached by a smooth growth of 1.19 per cell from the box region (blockMesh multi-grading).
- z is the same everywhere: dz = 0.026 m at the free surface, 4.5 cells per wave height.
  The rows of a block mesh run the whole tank, so the free surface away from the box has
  the dz of the box region; coarsening it as well needs refinement with hanging nodes.

| Mesh | Cells (box / wave only) | dx away from the box | Cells per L | Cells per H |
|------|------:|------:|------:|------:|
| `fs40` | 1594 / 1634 | 0.102 m | 40 | 4.5 |
| `fs80` | 2278 / 2318 | 0.050 m | 81 | 4.5 |
| `fs160` (= `medium`) | 3760 / 3800 | 0.025 m | 162 | 4.5 |

`MESH=coarse | medium | fine` (Day 3) scale the whole mesh, box region included
(see "Whole mesh scaled" below).

## Result 1: wave only

Wave height at the 10 gauges against Stokes II theory, t = 13.04-23 s
(`Results/waveOnly_fs_SWENSE_vs_plain.png`, `Results/waveOnly_fs_table.txt`):

| Mesh | plain waveIsoFoam: RMS error of H | SWENSE: RMS error of H | Run time plain / SWENSE |
|------|------:|------:|------:|
| `fs40` | 4.7 % | **2.1 %** | 13 s / 36 s |
| `fs80` | 5.5 % | **2.2 %** | 19 s / 55 s |
| `fs160` | 6.0 % | **1.9 %** | 32 s / 90 s |

SWENSE keeps the wave within 2 % of theory with 40 cells per wave length. The plain
solver shows a standing-wave pattern along the tank (H between 0.90 and 1.09 of theory):
part of the wave is reflected at the outlet. Its error even drops a little on the
coarser meshes, because the coarse cells damp the reflected wave.

`Results/waveOnly_section_t20.png` is the x-z cut at t = 20 s for the six runs: the
water (blue), its free surface (black) and, in the SWENSE runs, the incident wave
(red dashes). In SWENSE the two lines lie on top of each other along the tank.

## Result 2: moored box in regular waves

Amplitudes over the last 5 periods (13.04-23 s), `Results/mooredBox_fs_SWENSE_vs_plain.png`,
`Results/mooredBox_fs_table.txt`. Change from `fs160` to `fs40`, each solver against itself:

| Amplitude | plain waveIsoFoam | SWENSE |
|-----------|------:|------:|
| surge | -0.1 % | -0.2 % |
| heave | -3.5 % | -0.2 % |
| pitch | +6.8 % | -8.5 % |
| tension line 1 | -0.6 % | -0.4 % |
| tension line 3 | -0.2 % | -0.6 % |

With the box region fixed, both solvers give nearly the same motions and tensions with
40 cells per wave length as with 160, at 2/3 (plain) and 3/5 (SWENSE) of the run time.

Reference: plain waveIsoFoam on `MESH=fine` (15040 cells, every cell halved, box region
included; 44 min). Amplitude against this reference (`Results/mooredBox_fine_reference.txt`):

| Amplitude | plain `fs160` | plain `fs40` | SWENSE `fs160` | SWENSE `fs40` |
|-----------|------:|------:|------:|------:|
| surge | -0.2 % | -0.3 % | +0.3 % | +0.2 % |
| heave | -2.1 % | -5.5 % | +2.3 % | +2.2 % |
| pitch | +1.3 % | +8.1 % | **-28 %** | **-35 %** |
| tension line 1 | -0.6 % | -1.2 % | **+11 %** | **+11 %** |
| tension line 3 | -0.6 % | -0.8 % | **-8 %** | **-9 %** |

Plain waveIsoFoam is mesh-converged: `fs160` (= `medium`, validated against Wu et al. (2019)
on Day 3) is within 2 % of the fine mesh, `fs40` within 8 %. SWENSE agrees in surge and heave
but converges to a different pitch (about 30 % lower) and different line tensions, on every
mesh: an error of the moored SWENSE case, not of the mesh. SWENSE also gives larger waves at
the gauges next to the box (H up to 1.24 of theory at x = 1 m, against 1.04 for plain), which
get smaller as the free surface away from the box gets coarser: the waves the box radiates
are probably not absorbed correctly in the SWENSE case. SWENSE on `MESH=fine` diverged at
t = 5.9 s (max|Uc| 207 m/s). The moored SWENSE case is therefore a demonstration of the
method, not yet a validated result; use plain waveIsoFoam for the moored box numbers.

`Results/mooredBox_section_t20.png` is the x-z cut at t = 20 s for the six runs, with a
zoom on the box: the moving mesh, the box, the water, and in SWENSE the incident wave
(red) next to the total wave (black).

Run times (serial, one core of a DTU HPC node): plain 6 / 7 / 8 min, SWENSE 10 / 12 / 16 min
(`fs40` / `fs80` / `fs160`). The focused wave case (HOS-NWT + SWENSE, `medium`) takes 10 min;
the group focuses at the box at about 10 s (crest about 0.07 m) and the box pitches up to 10 deg.

## Whole mesh scaled: coarse, medium, fine

`MESH=coarse | medium | fine` halve or double every cell, the box region included
(coarse: 4 cells along the box and 2.7 cells per wave height; fine: 16 and 9.1).
Results in `Results/waveOnly_table.txt`, `Results/waveOnly_SWENSE_vs_plain.png`,
`Results/mooredBox_table.txt`, `Results/mooredBox_SWENSE_vs_plain.png`.

- Wave only, RMS error of H: plain 6.4 / 6.0 / 7.3 %, SWENSE 2.0 / 1.9 / 2.2 %
  (coarse / medium / fine; 1100 / 3800 / 15200 cells). SWENSE on 1100 cells is closer
  to theory than plain on 15200 cells.
- Moored box, change from medium to coarse: pitch -40 % for plain, -1.5 % for SWENSE;
  surge -2.8 / +0.5 %, heave -5.3 / -0.8 %. Plain needs the resolution around the box
  (the `fs` study shows that the free surface away from it hardly matters); SWENSE gives
  nearly the same answer with 4 cells along the box as with 8, but not the converged one
  (pitch about 30 % below plain waveIsoFoam on the fine mesh, see Result 2).

## Settings

- Wave only (`WaveOnly/waveIsoFoamSWENSE`): the settings validated for pure waves in the
  FoamWaveTank tutorial `waveIsoFoamSWENSE_coarse`: `pcAtmosphereConsistent yes`,
  `incidentHydrostatic discrete`, `alphaHExact true` (`constant/waveProperties`) and
  `alphaIExactReset yes` (`system/controlDict`). Without them the wave height error of
  SWENSE was 13.6 % on the coarse mesh, worse than plain waveIsoFoam.
- Moored box (`WaveIsoFoamSWENSE/*`): the settings validated for the moving body
  (adaptive time step, `bodyZone` cut 5 cell rows below the atmosphere, level
  correction off). With the pure-wave settings above, the medium-mesh moored box
  diverged at 11.8 s, so they are not used with the moving body.
- Regular-wave cases: `incidentResidualMax 0.2`. Stokes II is a second-order theory;
  at H/L = 0.03 its free-surface residual is 13 % of omega H/2, above the default
  check of 0.005, and the solver stops without this line. A wave theory that satisfies
  the free-surface conditions exactly (`streamFunction`) is a good extension: on the
  coarse wave-only case it gave 1.7 % instead of 2.0 %.
- The SWENSE log line `SWENSE check` prints max|alpha1 - alphaI| and max|Uc| every step.
  With a body (or on a coarse mesh) Uc is not zero inside `bodyZone`: that is the
  complementary flow the solver computes.

The focused wave has the Day 2 parameters (crest 0.06 m, Tp 1.2 s, gamma 3.3, focus at
the box at 10 s) with components up to 1.4 Hz. `Allrun` runs HOS-NWT first: it needs
LAPACK and FFTW at run time (on the DTU cluster `module load lapack/3.11.0 fftw/3.3.10`),
or set `HOSNWT=/path/to/HOS-NWT`.

Wave gauges: `postProcessing/surfaceElevation`, 50 Hz. In the SWENSE cases `sets` in
`system/controlDict` must be a dictionary `{ }`, not a list `( )`.

A FloatStepper version of SWENSE (`floatStepperSWENSE`) is in development and not yet
in FoamWaveTank master, so it is not part of Day 4.

## Mooring lines in ParaView

Use `Tools/mooringToParaview.py` as in the Day 3 README: from a case folder,
`python3 ../../../../Tools/mooringToParaview.py`, then open `Mooring/Mooring.pvd`.
