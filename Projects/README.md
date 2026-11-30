# Student projects - moored floating box in waves

Six group projects, done during the course week: Day 1 the waves (empty tank), Day 2 the floating
body, Day 3 the mooring, Day 4 all runs, Friday morning the presentation, Friday afternoon
the talk; each chapter has a day-by-day table. Each group project combines one to
four parts. Every part is a study of 12-16 hours that starts from the Day 3 moored
box, solved with `waveIsoFoam` of FoamWaveTank (`sixDoFRigidBodyMotion` + MoorDyn v2,
`moorDynR2` restraint). Each group folder has one problem description
(`<group>.pdf`: the group question on page 1, then one chapter per part), and each
part folder has one ready, tested case (`setup/`). **Read the PDF first.**
For all projects on four pages, in simple words (what we give, what students do,
what each part changes), see [Projects_Overview.pdf](Projects_Overview.pdf).

| Group | Part | Topic | You vary | How |
|-------|------|-------|----------|-----|
| [P01 Waves Severity](P01_WavesSeverity/P01_WavesSeverity.pdf) | A_WaveHeight | Wave height | H | `constant/waveProperties` |
| | B_WavePeriod | Wave period | T at H = 0.06 m | `constant/waveProperties` |
| [P02 Floating Properties](P02_FloatingProperties/P02_FloatingProperties.pdf) | A_MassDraft | Mass and draft | draft, mass | `python3 setBox.py --draft ..` |
| | B_Inertia | Inertia | Iyy | `constant/dynamicMeshDict` |
| [P03 Floating Shape and Damping](P03_FloatingShapeDamping/P03_FloatingShapeDamping.pdf) | A_BodyShape | Body shape, same mass (2D) | box, cylinder; wave period | `SHAPE=box ./Allrun` |
| | B_HeavePlate | Heave plate | plate size, gap | `makeBodyMesh.py`, `BODY=box ./Allrun` |
| [P04 Mooring Properties](P04_MooringProperties/P04_MooringProperties.pdf) | A_TautVsCatenary | Taut and catenary mooring | mooring system, line properties | `MOORING=taut ./Allrun` |
| [P05 Extreme Waves](P05_ExtremeWaves/P05_ExtremeWaves.pdf) | A_FocusedWaveSlamming | Focused wave slamming, HOS wave | amplitude, focus point | `Tools/makeFocusedWaveHOS.py` |
| | B_GreenWater | Green water | freeboard, H, T | `python3 setBox.py --height ..` |
| [P06 OpenFOAM parameters](P06_OpenFOAMParameters/P06_OpenFOAMParameters.pdf) | A_TurbulenceModel | Turbulence model | RANS model, inflow level | `TURB=laminar ./Allrun` |
| | B_CourantNumber | Courant number | maxCo, maxAlphaCo | `system/controlDict` |
| | C_MeshRefinement | Mesh refinement | cell size | `MESH=fine ./Allrun` |
| | D_RelaxationZone_HOS | Relaxation zone, HOS wave | zone length and shape | `constant/waveProperties.input` |

| [EmptyTank](EmptyTank/setup) | (all groups) | Day 1: the wave of each case without the box, about 3 min on 2 cores | H, T | `constant/waveProperties`; then `Tools/waveStats.py --spectrum` |

Split the parts between the members of a group. Each group gives one presentation
on Friday (10-20 minutes, about 5-6 slides per part, no written report) that ends
with one answer to the group question from all parts together.

## Running

```sh
source <OpenFOAM-v2506>/etc/bashrc
cd Projects/P01_WavesSeverity/A_WaveHeight
cp -r setup H004            # one copy per run, next to setup; keep setup clean
cd H004
#   ... make the change described in the PDF
NP=4 ./Allrun               # default 2 cores, at most 4; NP=1 is serial
./Allclean                  # back to the clean case
```

The setups use `waveIsoFoam` from `./Allwmake` of FoamWaveTank (set `SOLVER` for
another build). P05 part A and P06 part D also need HOS-NWT (`HOSNWT=/path/to/HOS-NWT`):
the wave is computed in `HOS/` and imposed in waves2Foam relaxation zones. All
other parts generate the wave at the inlet with OpenFOAM `waveModels`, as on
Day 3. All cases are 2D: run them on 2 cores (default) or at most 4 (`NP=4`). On a recent PC
a 23 s run of the default case takes about 15 minutes on 4 cores and 20 minutes on 2 cores;
fine meshes take a few hours on 4 cores (run them overnight).

## Comparing runs

From a part folder (for example `P01_WavesSeverity/A_WaveHeight`):

```sh
python3 ../../Tools/compareRuns.py setup H004 H010 --plot compare.png --csv compare.csv
```

It prints mean, amplitude, first and second harmonic, maximum and minimum of
motions, tensions, wave gauges and forces. For the mooring lines in ParaView run
`python3 ../../../../Tools/mooringToParaview.py` from a case folder.

## Differences from the Day 3 case

- Parallel by default; fields written every 0.5 s; wave gauges at x = -2 ... 2 m.
- All parts keep the Day 3 mesh-morphing band (`innerDistance 0.075`,
  `outerDistance 0.4`). It held in all test runs, also on the fine mesh, with
  taut lines and with the cylinder.
- P06 part A solves k, omega and epsilon with `smoothSolver`.
- P05 part A and P06 part D use waves2Foam relaxation zones (`constant/waveProperties.input`)
  instead of the inlet and outlet boundary conditions.

The PDFs are built from `doc/` (`python3 doc/build.py`, see `doc/README.md`).
