# Day 4 - SWENSE: waves only, and the moored box

SWENSE splits the solution into a known incident wave (Stokes II, or HOS-NWT for the
focused wave) and a complementary field (`Uc`, `pc`) caused by the body. The solver
computes the complementary field in `bodyZone` (the cells around the box, |x| < 0.5 m).
In an empty tank the wave outside `bodyZone` is the incident wave, so it does not lose
height or reflect on the way through the tank. With the box, the waves scattered and
radiated by the box also travel out of `bodyZone` to the gauges.

## The hands-on: what to run

Question: how coarse can the free surface away from the body be, and does SWENSE allow a
coarser one than plain waveIsoFoam? Three exercises on the meshes L0-L4 (the level study
below), in this order:

| Step | What | Command | Time |
|------|------|------|------|
| 1 | Check the build (fluxinator) | see "Build" below | 5 min |
| 2 | Exercise 3, started first because it runs longest: the moored box, SWENSE on L2 and plain on L4 | in `MeshLevels`, two terminals: `SOLVERS=SWENSE ./runLevels.sh 2` and `SOLVERS=plain ./runLevels.sh 4` | about 50 min each* |
| 3 | Exercise 1: regular wave, empty tank, L0, L1, L2, both solvers | in `WaveLevels`: `./runLevels.sh regular 0 1 2` | 8 min* |
| 4 | Compare the wave at the probe | `python3 ../../../Tools/compareWaveLevels.py . --wave regular --plot regular.png` | 5 min |
| 5 | Exercise 2: irregular wave, L0, shortened to 33 s | `END=33 ./runLevels.sh irregular 0` | 5 min* |
| 6 | Compare | `python3 ../../../Tools/compareWaveLevels.py . --wave irregular --plot irregular.png` | 5 min |
| 7 | Exercise 3, when both box runs have ended: compare the motions | in `MeshLevels`: `python3 ../../../Tools/compareBox.py plain_L4 SWENSE_L2 --plot box.png` | 10 min |

\* Our 14-core workstation. Steps 3 and 5 were timed with nothing else running; the box
times are those of our level-study runs. Allow two to three times that on a laptop.
Cores: 2 for SWENSE L2 and 8 for plain L4 (`NP=4 SOLVERS=plain ./runLevels.sh 4` for
fewer; it then takes longer), 4 for the wave cases. Without the cores for the box, do
exercises 1 and 2 and use our box results in `Results/`.

The folders are in `Day4_SWENSE/HandsonExercise/`. The sections below follow the same
order: the level study (build, meshes, exercises 1 and 2, exercise 3), then, as
reference, the other Day 4 cases.

## Level study: plain waveIsoFoam against SWENSE on five meshes (L0-L4)

How coarse can the free surface away from the body be, and does SWENSE allow a coarser
one than plain waveIsoFoam? Three exercises answer it on the same five meshes L0-L4.
The meshes differ only in the free surface between the inlet and the middle of the
tank; the cells in the middle (the probe zone, the place of the box) are the same.

| Exercise | Folder | Cases | Compared |
|------|------|------|------|
| 1. Regular wave, empty tank | `WaveLevels/regular_plain`, `regular_SWENSE` | Stokes II, H = 0.1195 m, T = 1.993 s, 43 s | the wave at the probe x = 0 |
| 2. Irregular wave, empty tank | `WaveLevels/irregular_plain`, `irregular_SWENSE` | JONSWAP, Hs = 0.08 m, Tp = 1.5 s, 63 s | the wave at the probe x = 0 |
| 3. Moored box in the regular wave | `MeshLevels/plain`, `MeshLevels/SWENSE` | the Day 3 moored box, 103 s | surge, heave, pitch |

In exercises 1 and 2 every run is compared with the finest plain run (plain L4) and with
the target wave (the wave the inlet is asked to make). Short answer of our runs: SWENSE
gives the target wave on every mesh, also on L0; plain waveIsoFoam needs L3-L4. With the
box, SWENSE on L2 gives the surge and heave of its own L4 run within 3 %.

### Build: both solvers need fluxinator

All templates use the geometric gravity model of fluxinator
(`interfaceForces { gravity { model geometric; } }` in `system/fvSchemes`). The solvers
only have it when FoamWaveTank is built with fluxinator, so build that first (once):

    git clone https://github.com/isoAdvector/fluxinator.git
    cd fluxinator && git checkout 1fc049b
    wmake libso src/fluxinatorVoF && wmake libso src/gravityModels
    export FLUXINATOR_DIR=$PWD
    export FLUXINATOR_LIBBIN=$FOAM_USER_LIBBIN
    cd <FoamWaveTank> && ./Allwmake

`Allrun` checks this (`ldd` of the solver must list `libfluxinatorVoF`) and stops with a
message otherwise. The other Day 1-4 cases run with either build.

### The meshes

`levelMesh.sh` starts from the Day 3 block layout with a coarse grid (38 x 7 cells of
0.133 m) and refines it four times in x and z with `refineMesh` (hanging nodes):

- the box zone (probe zone in the empty tank), x = -0.25 ... 0.25 m, z = -0.16 ... 0.14 m,
  always to level 4 (8 mm cells);
- the free-surface band, z = -0.075 ... 0.105 m over the whole tank, to level L only;
- 4 buffer cells between two levels.

The cells beside the box are therefore the same on all five meshes. Only the free
surface away from the box changes (`Results/levels_mesh.png`, `Results/levels_mesh_closeup.png`):

| Level | Cells with the box | Cells, empty tank | Free-surface cell away from the box | Cells per L | Cells per H |
|------|------:|------:|------:|------:|------:|
| L0 | 3042 | 3554 | 133 mm | 30 | 0.9 |
| L1 | 3120 | 3632 | 67 mm | 61 | 1.8 |
| L2 | 3990 | 4502 | 33 mm | 121 | 3.6 |
| L3 | 6870 | 7382 | 17 mm | 242 | 7.2 |
| L4 | 17550 | 18062 | 8 mm | 485 | 14 |

### Exercises 1 and 2: the wave in the empty tank

Folder `HandsonExercise/WaveLevels`.

| In `WaveLevels/` | What |
|------|------|
| `regular_plain/`, `regular_SWENSE/` | templates, regular wave |
| `irregular_plain/`, `irregular_SWENSE/` | templates, irregular wave |
| `levelMesh.sh <level>` | makes the mesh of level 0 ... 4 in a case folder |
| `runLevels.sh regular\|irregular [levels]` | copies the templates to `<wave>_plain_L<k>`, `<wave>_SWENSE_L<k>` and runs them |
| `Tools/compareWaveLevels.py` | table and figure of the finished cases |

    cd Day4_SWENSE/HandsonExercise/WaveLevels
    ./runLevels.sh regular                # levels 0 1 2: six cases
    ./runLevels.sh regular 3 4            # the two fine levels; plain L4 is the reference
    ./runLevels.sh irregular 0 1 2 3 4
    python3 ../../../Tools/compareWaveLevels.py . --wave regular   --plot regular.png   --csv regular.csv
    python3 ../../../Tools/compareWaveLevels.py . --wave irregular --plot irregular.png --csv irregular.csv

`LEVEL=2 NP=4 ./Allrun` in a copy of a template runs a single case; `END=23 ./runLevels.sh
regular 2` is a short run to try it out. Run the reference `plain_L4` once per wave: the
comparison needs it (without it only the target columns are filled).

The regular wave is the Day 3 wave. Plain waveIsoFoam makes it at the inlet boundary
(`waveModel StokesII`), SWENSE uses the same wave as its incident field
(`waveType StokesIIIncident`).

The irregular wave is a JONSWAP sea of waves2Foam (Hs = 0.08 m, Tp = 1.5 s, gamma = 3.3,
100 components between 0.3 and 1.6 Hz, random phases with `seedForRandomPhase 1`). Both
templates have it in `constant/waveProperties.input`, and `setWaveParameters` writes the
same 100 components for both:

- plain: the wave is made in a 1 m relaxation zone at the inlet and absorbed in a 1 m zone
  at the outlet (`relaxationNames (inlet outlet)`), as in Day 1;
- SWENSE: the components are the incident field (`externalForcing waveTheoryForcing`,
  `waveType irregular`). `Allrun` appends the SWENSE settings
  (`constant/waveProperties.swense`) to the file written by `setWaveParameters`. The air
  velocity of the incident field is the wave velocity continued upwards (`airFill water`);
  Air2Air needs a single wave length and is not used here.

`compareWaveLevels.py` reads the gauge at the probe (x = 0 m, `gauge_10`) and compares
every run with plain L4 and with the target wave: the Stokes II formula for the regular
wave, the sum of the 100 components for the irregular wave. `err` is the rms of the
difference in percent of the rms of the reference; `corr` is the correlation coefficient.
The window is the last 10 periods (regular) or 20 s to the end (irregular).

#### Results, regular wave (t = 23-43 s)

`Results/wavelevels_regular.png`, `Results/wavelevels_regular.csv`. a1, a2: amplitudes at
T and T/2.

| Case | a1 [mm] | a2 [mm] | Crest [mm] | err to plain L4 [%] | err to target [%] | Core-h |
|------|------:|------:|------:|------:|------:|------:|
| target | 59.8 | 12.9 | 72.7 | 25.3 | 0.0 |  |
| plain L0 | 52.9 | 14.5 | 71.5 | 12.7 | 22.4 | 0.13 |
| SWENSE L0 | 59.8 | 12.9 | 72.7 | 25.3 | 0.1 | 0.11 |
| plain L1 | 54.1 | 12.2 | 69.2 | 11.6 | 15.9 | 0.17 |
| SWENSE L1 | 59.8 | 12.9 | 72.7 | 25.3 | 0.1 | 0.11 |
| plain L2 | 54.8 | 12.1 | 73.0 | 9.3 | 17.7 | 0.16 |
| SWENSE L2 | 59.8 | 12.9 | 72.7 | 25.3 | 0.1 | 0.16 |
| plain L3 | 54.7 | 10.7 | 71.3 | 4.1 | 21.1 | 0.34 |
| SWENSE L3 | 59.8 | 12.9 | 72.7 | 25.3 | 0.1 | 0.36 |
| plain L4 | 55.0 | 10.1 | 69.8 | 0.0 | 23.2 | 1.15 |
| SWENSE L4 | 59.8 | 12.9 | 72.7 | 25.3 | 0.1 | 1.48 |

![Regular wave on the levels](Results/wavelevels_regular.png)

- SWENSE gives the target wave on every level: 0.1 % error, also on L0, where one
  free-surface cell (133 mm) is higher than the wave (119.5 mm). In the empty tank the
  wave is the incident field, and the solver only has to keep the difference at zero.
- Plain waveIsoFoam loses height on the way from the inlet: the first harmonic at the
  probe is 52.9 mm on L0 and 55.0 mm on L4, against 59.7 mm of the target.
- Plain converges to its own finest run (12.7 % on L0, 9.3 % on L2, 4.1 % on L3), but that
  run is still 23 % from the target: 8 % too low, with a shifted and deformed trough. This
  part does not go away with the mesh; it most likely comes with making the wave at the inlet boundary
  and absorbing it at the outlet of a tank that is 1.2 wave lengths long.
- That is why SWENSE is 25 % away from plain L4 on every level: the difference is the
  error of plain L4, not of SWENSE.
- Cost is the same for the two solvers here: 0.11-0.17 core-h on L0-L2, 1.2-1.5 core-h on L4.

#### Results, irregular wave (t = 20-63 s)

`Results/wavelevels_irregular.png`, `Results/wavelevels_irregular.csv`. Hs = 4 std.

| Case | Hs = 4 std [mm] | Highest crest [mm] | err to plain L4 [%] | corr | err to target [%] | corr | Core-h |
|------|------:|------:|------:|------:|------:|------:|------:|
| target | 82.5 | 47.7 | 27.4 | 0.963 | 0.0 | 1.000 |  |
| plain L0 | 73.3 | 54.0 | 22.0 | 0.979 | 33.3 | 0.944 | 0.16 |
| SWENSE L0 | 82.4 | 47.7 | 27.4 | 0.963 | 0.1 | 1.000 | 0.69 |
| plain L1 | 76.2 | 53.7 | 16.7 | 0.987 | 28.1 | 0.961 | 0.18 |
| SWENSE L1 | 82.4 | 47.7 | 27.4 | 0.963 | 0.1 | 1.000 | 0.73 |
| plain L2 | 78.3 | 57.3 | 10.2 | 0.995 | 29.5 | 0.956 | 0.21 |
| SWENSE L2 | 82.4 | 47.7 | 27.4 | 0.963 | 0.1 | 1.000 | 1.06 |
| plain L3 | 79.6 | 57.1 | 8.3 | 0.997 | 29.8 | 0.955 | 0.55 |
| SWENSE L3 | 82.4 | 47.7 | 27.4 | 0.963 | 0.1 | 1.000 | 2.68 |
| plain L4 | 81.4 | 55.6 | 0.0 | 1.000 | 27.1 | 0.963 | 5.59 |
| SWENSE L4 | 82.4 | 47.7 | 27.4 | 0.963 | 0.1 | 1.000 | 7.81 |

![Irregular wave on the levels](Results/wavelevels_irregular.png)

- SWENSE gives the target sea on every level: 0.1 % error and correlation 1.000, also
  on L0. Hs and the highest crest are those of the target (82.5 mm and 47.7 mm).
- Plain waveIsoFoam loses energy on the coarse meshes: Hs = 73 mm on L0, 78 mm on L2 and
  82 mm on L4, against 82.5 mm of the target.
- Plain converges to its own finest run (22 % on L0, 10 % on L2, 8 % on L3), but that run
  is still 27 % from the target, and the highest crest is 54-57 mm on every level instead
  of 47.7 mm. As for the regular wave this part does not go away with the mesh; it most
  likely comes with making and absorbing the wave in 1 m relaxation zones, which are short
  for waves up to 4 m long.
- Cost: here SWENSE is the expensive one, 0.7-1.1 core-h against 0.16-0.21 core-h of plain
  on L0-L2. The incident field is the sum of 100 components, evaluated at every point in
  every time step. SWENSE on L0 (0.7 core-h) is still eight times cheaper than plain on
  L4 (5.6 core-h), and closer to the target.
- The SWENSE runs on L2, L3 and L4 were stopped after 63 s; their core-hours are scaled
  to 63 s.

### Exercise 3: the moored box

Folder `HandsonExercise/MeshLevels`. The Day 3 moored box (Stokes II, H = 0.1195 m,
T = 1.993 s, sixDoFRigidBodyMotion + MoorDyn) is run with both solvers on the five
meshes, ten cases, to 103 s, and judged over the last 25 wave periods.

| In `MeshLevels/` | What |
|------|------|
| `plain/` | template case, `waveIsoFoam` |
| `SWENSE/` | template case, `waveIsoFoamSWENSE` |
| `levelMesh.sh <level>` | makes the mesh of level 0 ... 4 in a case folder |
| `runLevels.sh [levels]` | copies the templates to `plain_L<k>`, `SWENSE_L<k>` and runs them |
| `Tools/compareLevels.py` | table and figures of the finished cases |

Run times of our runs (14-core workstation, cases side by side): the regular wave takes
7-10 min per case on L0-L2 (one core), 10 min on L3 (2 cores) and 17-22 min on L4
(4 cores). The irregular wave takes 10-13 min (plain) and 42-65 min (SWENSE) per case on
L0-L2 on one core; L4 on 8 cores takes 42 min (plain) and about 60 min (SWENSE).
`Allrun` uses 2 cores on L0-L2, 3 on L3 and 8 on L4 unless `NP` is set.

### Exercise 3 in the hands-on: SWENSE on L2 against plain on L4

The coarse SWENSE run against the fine plain run: are the motions the same, and what
does each cost? Start the two runs in two terminals (2 + 8 cores):

    cd Day4_SWENSE/HandsonExercise/MeshLevels
    SOLVERS=SWENSE ./runLevels.sh 2        # makes and runs SWENSE_L2
    SOLVERS=plain  ./runLevels.sh 4        # makes and runs plain_L4

Follow them with `tail -f SWENSE_L2/log.waveIsoFoamSWENSE` and
`tail -f plain_L4/log.waveIsoFoam`. When both have reached 103 s:

    python3 ../../../Tools/compareBox.py plain_L4 SWENSE_L2 --plot box.png --csv box.csv

`compareBox.py` takes the first case as the reference. For each case it prints the
first-harmonic amplitude of surge and heave, mean, first and second harmonic of pitch
(last 25 periods), crest and trough at the gauge beside the box, steps and core-hours;
then the difference of the other case to the reference in percent and its cost as a
fraction of the reference. `--plot` draws surge, heave and pitch of the last 3 periods
on top of each other, and the amplitudes and the cost as bars. More cases can be given
(`compareBox.py plain_L4 SWENSE_L2 plain_L2`); `--periods`, `--start`, `--end`, `--show`,
`--gauge` and `--labels` as in the help (`-h`).

Our two runs (`Results/box_plainL4_SWENSEL2.png`, `.csv`, `.txt`):

    Reference: plain_L4.  Window: the last 25 periods
    case              window [s]   surge   heave pitch mean     h1     h2  crest  trough   steps cores  core-h
                                    [mm]    [mm]      [deg]  [deg]  [deg]   [mm]    [mm]
    experiment                     109.1    54.7      +0.37   3.17   1.62    +73     -47   (crest/trough: Stokes II)
    plain_L4              53-103   127.2    59.5      +1.13   3.88   3.29    +76     -53   24493     8    5.83
    SWENSE_L2             53-103   118.5    60.6      +0.85   2.87   3.27    +70     -46   26015     2    1.65
    
    Difference to plain_L4 [%]   (cost: fraction of the reference)
    case               surge   heave pitch mean     h1     h2    cost
    SWENSE_L2           -6.9    +1.8      -24.4  -25.9   -0.7    0.28
    Wave: gauge at x = -0.25 m, zero = its still-water reading at t = 0.

![SWENSE L2 against plain L4](Results/box_plainL4_SWENSEL2.png)

Surge is 7 % and heave 2 % from plain L4 at 0.28 of the cost. Pitch differs more (first
harmonic 26 % lower); pitch is hardly damped in this case, see the results below, so
judge by surge and heave.

### All levels: run and compare

    cd Day4_SWENSE/HandsonExercise/MeshLevels
    ./runLevels.sh                 # levels 0 1 2: six cases, about 2 h on 4 cores
    ./runLevels.sh 3 4             # the two fine levels, about 2.5 h (L4: 8 cores per case)
    END=23 ./runLevels.sh 2        # a short run to try it out
    python3 ../../../Tools/compareLevels.py . --plot levels.png --series levels_series.png --csv levels.csv

The two solvers of a level run at the same time, the levels one after the other.
With cores to spare, start the levels in separate terminals (`./runLevels.sh 0`,
`./runLevels.sh 1`, ...): all ten cases then take about 1.5 h on 28 cores.
`LEVEL=2 NP=4 ./Allrun` in a copy of a template runs a single case. `Allrun` sets
`OMPI_MCA_hwloc_base_binding_policy=none`: without it Open MPI pins every 2-core run to
cores 0 and 1, and cases started side by side share those two cores.

`compareLevels.py` fits mean + first + second harmonic (period T and T/2) to surge, heave
and pitch over the last 25 periods, reads crest and trough at one gauge, and takes steps
and core-hours from the solver log.

### Results

Our runs, last 25 periods (t = 53-103 s); `Results/levels_table.txt`, `Results/levels.csv`,
`Results/levels.png`, `Results/levels_series.png`. Pitch: mean, first and second harmonic.
Core-hours are from a 28-core workstation with the cases running side by side.

| Case | Pitch mean [deg] | Pitch 1st [deg] | Pitch 2nd [deg] | Surge [mm] | Heave [mm] | Core-h |
|------|------:|------:|------:|------:|------:|------:|
| experiment | +0.37 | 3.17 | 1.62 | 109.1 | 54.7 | |
| plain L0 | +0.50 | 2.56 | 2.77 | 106.5 | 55.8 | 0.95 |
| SWENSE L0 | +0.72 | 2.82 | 3.02 | 117.8 | 60.8 | 1.32 |
| plain L1 | +0.54 | 2.47 | 2.57 | 110.5 | 56.7 | 1.18 |
| SWENSE L1 | +0.56 | 2.87 | 2.82 | 116.8 | 60.9 | 1.37 |
| plain L2 | +0.88 | 3.38 | 3.45 | 116.6 | 57.4 | 1.05 |
| SWENSE L2 | +0.85 | 2.87 | 3.27 | 118.5 | 60.6 | 1.65 |
| plain L3 | +1.09 | 3.63 | 5.23 | 123.0 | 58.1 | 1.91 |
| SWENSE L3 | +1.10 | 3.46 | 3.68 | 120.2 | 60.4 | 3.22 |
| plain L4 | +1.13 | 3.88 | 3.29 | 127.2 | 59.5 | 5.83 |
| SWENSE L4 | +1.12 | 3.40 | 3.30 | 121.3 | 60.5 | 10.52 |

![Level study](Results/levels.png)

- On the finest mesh the two solvers agree: the same mean pitch and second harmonic,
  heave within 2 %, surge within 5 %, first pitch harmonic 12 % lower with SWENSE.
- Surge and heave: SWENSE hardly notices the mesh away from the box. From L4 to L0
  heave changes by 0.5 % and surge by 3 %; plain waveIsoFoam loses 6 % and 16 %.
- Pitch is harder. The first harmonic drops by 17 % (SWENSE) and 34 % (plain) from L4
  to L0, and the mean pitch halves for both below L2. The second harmonic of the plain
  solver is not monotonic (5.2 deg on L3).
- Pitch needs care in this case. In a still-water decay test the pitch natural period is
  1.08 s, next to half the wave period (0.9965 s), and with one outer corrector the pitch
  is hardly damped. The pitch harmonics are therefore sensitive to small changes and are
  not settled after 103 s. Judge the levels by surge and heave: SWENSE on L2 is within
  3 % of its own L4 in both, at 1.65 instead of 10.5 core-h.
- Cost: SWENSE takes 1.2-1.8 times the core-hours of plain on the same mesh. SWENSE on L0
  (1.3 core-h) gives the L4 heave and surge of SWENSE; plain needs L3-L4 (2-6 core-h).
- Against the experiment the coarse plain meshes look best in surge and heave. That is
  two errors cancelling (the wave loses height on the coarse mesh), not a better model:
  the fine meshes of both solvers agree with each other and lie above the experiment.

Reading the gauges: on L1 the gauges away from the box misread for both solvers (crest
+100 mm instead of +73 mm at x = -2 ... 1 m), because the water level sits inside one
coarse cell. Use the gauge beside the box (x = -0.25 m, the default of `compareLevels.py`).

Initial water level: the plain template uses `setAlphaField` (`system/setAlphaFieldDict`),
not `setFields`. `setFields` fills whole cells, which puts the still water level up to
5 cm off on L0 and gives a different water volume on every level.

### Settings of the SWENSE template

The SWENSE template is the Day 4 moored box plus the keys added to FoamWaveTank master
with the new SWENSE (all are off by default):

- `system/controlDict`: `alphaIExactReset yes`, `geoReconSync true`,
  `swenseFastIncTerm true`, `swensePcSolverPlain true`, `swenseLogInterval 20`.
- `constant/waveProperties`: `incidentPressureContinuous water`, `zoneFixedPoint true`,
  `zoneFixedPointLamOld true`, `incidentNoResetSource true`, `alphaHExact true`;
  `updateTolerance 1e-10` in `relaxationZone`; `fastTables yes` in `Air2Air`.
- `system/fvSolution`: solvers for `pcCorr` and `psiProj`, `psiProjNonOrthCorr 0`.
- `swenseSkipAdvectReconstruct` is left out: it needs a fluxinator build that is not
  public. It only saves 5-9 % of the run time and does not change the settled motions.

The plain template is the Day 3 moored box with the geometric gravity model.

# Reference: the other Day 4 cases

All cases use the Day 3 tank (5 m long, 0.5 m deep), the Day 3 wave (Stokes II,
H = 0.1195 m, T = 1.993 s, L = 4.04 m) and the same gauges (x = -2 ... 2 m). The solver is
`waveIsoFoamSWENSE` from `./Allwmake` of FoamWaveTank (set `SOLVER=...` for another build).

| Case | What | Solver |
|------|------|--------|
| `WaveOnly/waveIsoFoam` | empty tank, wave generated at the inlet (as Day 3) | `waveIsoFoam` |
| `WaveOnly/waveIsoFoamSWENSE` | empty tank, SWENSE | `waveIsoFoamSWENSE` |
| `WaveIsoFoamSWENSE/mooredBox` | Day 3 moored box, sixDoFRigidBodyMotion + MoorDyn | `waveIsoFoamSWENSE` |
| `WaveIsoFoamSWENSE/mooredBoxFocusedWave` | the same box in a focused wave from HOS-NWT | `waveIsoFoamSWENSE` |
| `WaveLevels/regular_*`, `WaveLevels/irregular_*` | level study: regular and irregular wave in the empty tank on five meshes L0-L4 (see below) | both |
| `MeshLevels/plain`, `MeshLevels/SWENSE` | level study: the moored box on five meshes L0-L4, both solvers (see below) | both |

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

Run times (serial, one core): plain 6 / 7 / 8 min, SWENSE 10 / 12 / 16 min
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
LAPACK and FFTW at run time (installed with HOS-NWT, see the main README),
or set `HOSNWT=/path/to/HOS-NWT`.

Wave gauges: `postProcessing/surfaceElevation`, 50 Hz. In the SWENSE cases `sets` in
`system/controlDict` must be a dictionary `{ }`, not a list `( )`.

A FloatStepper version of SWENSE (`floatStepperSWENSE`) is in development and not yet
in FoamWaveTank master, so it is not part of Day 4.

## Mooring lines in ParaView

Use `Tools/mooringToParaview.py` as in the Day 3 README: from a case folder,
`python3 ../../../../Tools/mooringToParaview.py`, then open `Mooring/Mooring.pvd`.
