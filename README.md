# FoamWaveTank Training

Hands-on exercises for the FoamWaveTank course (4 days). Every exercise is
a complete OpenFOAM case with an `Allrun` (mesh, initial fields, probes,
serial run) and an `Allclean` (resets the case to the state in git).

| Day | Topic | Exercises (`DayN_*/HandsonExercise/`) | Solver |
|-----|-------|----------------------------------------|--------|
| 1 | Waves | `waveIsoFoam/` with `01_regularWaves`, `02_irregularWaves`, `03_focusedWave`; `potentialFlowDrivenWaves/`. Also `ExtraExercisesToPlay/waveFoam/` (the same three cases) and `WavesForDay2Day3/` (cases `04`-`06`) | `waveFoam`, `waveIsoFoam`, HOS-NWT + Grid2Grid |
| 2 | Free floating box | `waveIsoFoam/` and `FloatStepper/`, each with `01_freeBoxRegularWaves`, `02_freeBoxFocusedWave`; the same two in `HOS_FloatStepper/` | `waveIsoFoam` + sixDoF; `floatStepper`, `floatStepperWaveIsoFoam`; HOS-NWT + Grid2Grid |
| 3 | Moored floating box | `waveIsoFoam/mooredBox`, `FloatStepper/mooredBox`; `HOS_FloatStepper/mooredBox` and `mooredBoxFocusedWave` | `waveIsoFoam` + sixDoF + MoorDyn; `floatStepper` + MoorDyn; HOS-NWT + `floatStepperWaveIsoFoam` |
| 4 | SWENSE: waves only and the moored box | `WaveOnly/waveIsoFoam` and `WaveOnly/waveIsoFoamSWENSE`; `WaveIsoFoamSWENSE/mooredBox` and `mooredBoxFocusedWave` | `waveIsoFoam`, `waveIsoFoamSWENSE` |

## Student projects

`Projects/` has 6 group projects (P01 Waves Severity, P02 Floating Properties,
P03 Floating Shape and Damping, P04 Mooring Properties, P05 Extreme Waves,
P06 OpenFOAM parameters), made of 13 parts of 12-16 hours based on the Day 3 moored
box, solved with `waveIsoFoam` + sixDoF + MoorDyn v2 (no SWENSE). Each group has a
problem description (PDF) and each part one tested setup; see [Projects/README.md](Projects/README.md).

## Requirements

- OpenFOAM v2506 (openfoam.com)
- FoamWaveTank (waves2Foam, waveIsoFoam, waveIsoFoamSWENSE, MoorDyn
  restraints, FloatStepper), compiled with `./Allwmake`
- HOS-NWT (https://gitlab.com/lheea/HOS-NWT) for Day 1 `potentialFlowDrivenWaves`, Day 2 and 3
  `HOS_FloatStepper`, the Day 4 focused wave and projects P05 A and P06 D: see
  [Installing HOS-NWT](#installing-hos-nwt). The coupled cases also need a `setWaveField` that
  updates Grid2Grid to the start time (`externalWave->step()`).
- Python 3 with numpy (matplotlib for the plots) for the `Tools/` scripts

- Day 2 and Day 3 `waveIsoFoam` cases and the projects use `waveIsoFoam` of
  FoamWaveTank (with moving-mesh support); set `SOLVER=/path/to/waveIsoFoam`
  for another build.

## Installing HOS-NWT

Only the HOS cases need it. On Ubuntu or WSL, about 5 minutes:

```sh
sudo apt install -y gfortran cmake git libfftw3-dev liblapack-dev
git clone https://gitlab.com/lheea/HOS-NWT.git ~/HOS/HOS-NWT
cd ~/HOS/HOS-NWT
cmake -S. -Bbuild -DCMAKE_BUILD_TYPE=Release     # downloads a YAML parser: needs internet
cmake --build build -j 4
cmake --install build --prefix ~/.local          # -> ~/.local/bin/HOS-NWT
```

Nothing else to set: the `Allrun` in each `HOS/` folder looks for HOS-NWT in this order:
`HOSNWT=/path/to/HOS-NWT ./Allrun`, `HOS-NWT` on the `PATH`, `~/.local/bin/HOS-NWT`,
`~/HOS/HOS-NWT/install/bin/HOS-NWT`. To type `HOS-NWT` yourself, open a new terminal
(Ubuntu adds `~/.local/bin` to the `PATH` when it exists at login).

The CFD cases coupled to HOS run the `HOS/` case first when its `Results/` are missing.
In a terminal, the HOS-NWT output is shown live and written to `log.HOS-NWT`.

## Running an exercise

```sh
source <OpenFOAM-v2506>/etc/bashrc
cd Day1_Waves/HandsonExercise/waveIsoFoam/01_regularWaves
./Allrun          # serial
paraview case.foam
./Allclean        # back to the clean case
```

To clean every case of a day in one go, run `./Allclean` in the day folder
(`Day1_Waves/`, `Day2_FloatStepper/`, `Day3_MooredBox/`, `Day4_SWENSE/`). It
runs the `Allclean` of each case in `HandsonExercise/`, so HOS-NWT `Results/`
are removed too.

Logs are written to `log.<application>`; wave gauges, forces and body
motions go to `postProcessing/`.

## Tools

Post-processing scripts shared by all days live in `Tools/`.

- `Tools/compareHOS_CFD.py` plots the CFD wave gauges against the HOS-NWT probes
  of the coupled cases (Day 1 `potentialFlowDrivenWaves/CFD`, Day 2 and 3 `HOS_FloatStepper`). From a CFD case folder:
  `python3 <repo>/Tools/compareHOS_CFD.py` (all gauges); `--middle` only the gauge in the middle of
  the free tank, `--gauges 3 5 7` chosen gauges, `--title`, `--panel-height`, `--out` for figures
- `Tools/makeFocusedWaveHOS.py` writes the HOS-NWT wavemaker files (`.cfg`/`.dat`) for a
  focused wave group (Day 1 `potentialFlowDrivenWaves/HOS/ExtraExercisesToPlay/FocusingWaves`).
- `Tools/mooringToParaview.py` turns the MoorDyn line output (`Mooring/*_Line<N>.out`)
  into a ParaView time series `Mooring/Mooring.pvd` with segment tensions (Day 3, Day 4).
  From a case folder: `python3 ../../../../Tools/mooringToParaview.py` (one frame per saved time folder)
- `Tools/waveStats.py` prints the mean wave height, crest, trough and period at every
  wave gauge of one or more cases (OpenFOAM `interfaceHeight`, waves2Foam gauges or
  HOS-NWT probes), e.g. to check that Day 1 to Day 4 have the same incident wave:
  `python3 Tools/waveStats.py <case1> <case2> --start 10`. With
  `--spectrum spectra.png --gauges -1 0` it also plots the amplitude spectrum (wave
  and harmonics) at the chosen gauges, all cases overlaid.
- `Tools/plotGauges.py` plots the wave gauges of a waves2Foam case against the wave its inlet
  generates (read from `constant/waveProperties`), one panel per gauge: Stokes I/II theory for
  regular waves (prints H/H_theory and the phase lag), the linear input wave (sum of the N
  components) for irregular seas and focused groups (prints Hm0, the largest crest and its time,
  the correlation r). Default: the gauges between the relaxation zones; `--middle` the gauge in
  the middle of the free tank, `--all`, or `--gauges 4 8`. Several cases are overlaid. From a
  case folder (e.g. Day 1 `waveIsoFoam/01_regularWaves`, `02_irregularWaves`, `03_focusedWave`):
  `python3 ../../../../Tools/plotGauges.py --middle` -> `gauges_vs_theory.png`.
  `--profile` plots H/H_theory (Hm0/lin) against gauge x instead, one line per case, e.g. waveFoam
  against waveIsoFoam -> `gauges_profile.png`
- `Tools/compareSWENSE.py` compares SWENSE with plain waveIsoFoam (Day 4): wave height at every
  gauge against Stokes II theory (`waves`), or motions and tensions of the moored box (`moored`):
  `python3 Tools/compareSWENSE.py waves <plain case> <SWENSE case> --plot waves.png`
- `Tools/plotSection.py` draws the x-z cut of 2D cases: the mesh, the water, the free surface,
  the body and the SWENSE `bodyZone`, with cells per wave length and per wave height in the title:
  `python3 Tools/plotSection.py <case1> <case2> --time 20 --zoom -0.75 0.75 -0.25 0.25 --out section.png`

## Status (Nov 2026)

- Day 1 `waveIsoFoam/` and `ExtraExercisesToPlay/waveFoam/` run in serial in 7 to 16 minutes (regular 7-8,
  irregular 15, focused 8-9 min on one core).
- Day 1 empty-tank cases `WavesForDay2Day3/04` and `05` take about 1 minute each, `06` about 10 minutes.
- Day 2 runs in serial in 10 to 15 minutes per case.
- Day 3 runs in serial in 12 (`waveIsoFoam`) and 20 minutes (`FloatStepper`), or 6 and 8
  minutes with `MESH=coarse`.
- Day 2 and Day 3 `HOS_FloatStepper` run in serial in 12 to 26 minutes including HOS-NWT.
- Day 4 runs in serial in 17 minutes (`WaveIsoFoamSWENSE/mooredBox`), 10 with `MESH=fs40`
  (the same mesh around the box, 40 cells per wave length away from it), 10 minutes for the
  focused wave (needs HOS-NWT) and 1-2 minutes for the `WaveOnly` cases (medium mesh).
  All Day 4 cases run with `waveIsoFoamSWENSE` from FoamWaveTank master;
  results against plain waveIsoFoam are in `Day4_SWENSE/README.md` and `Day4_SWENSE/Results/`.
- Projects: 23 s of a default setup take about 35-75 minutes on 8 cores.

## Licence

- OpenFOAM cases, scripts and `Tools/`: GNU General Public License v3.0 or later,
  see [LICENSE](LICENSE).
- Text and project PDFs: Creative Commons Attribution 4.0 (CC BY 4.0),
  see [LICENSE-docs.md](LICENSE-docs.md).

To cite this material, use [CITATION.cff](CITATION.cff) ("Cite this repository" on GitHub).

## Credits

The exercises use:

- OpenFOAM v2506 (https://www.openfoam.com)
- waves2Foam: N. G. Jacobsen, D. R. Fuhrman, J. Fredsøe (2012), Int. J. Numer. Meth. Fluids 70, 1073-1088
- isoAdvector (waveIsoFoam): J. Roenby, H. Bredmose, H. Jasak (2016), R. Soc. Open Sci. 3, 160405
- HOS-NWT and Grid2Grid (https://gitlab.com/lheea/HOS-NWT): G. Ducrozet et al. (2012), Eur. J. Mech. B/Fluids 34, 19-34
- MoorDyn: M. Hall, A. Goupee (2015), Ocean Engineering 104, 590-603

Validation data:

- Free floating box (Days 1-2): B. Ren, M. He, P. Dong, H. Wen (2015), Applied Ocean Research 50, 1-12
- Moored box (Day 3 and projects): M. Wu et al. (2019), Energies 12, 1834

OpenFOAM® is a registered trademark of OpenCFD Limited, producer and distributor
of the OpenFOAM software via www.openfoam.com. This offering is not approved or
endorsed by OpenCFD Limited.
