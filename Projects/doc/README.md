# Source of the group project PDFs

`python3 build.py` rebuilds `Projects/<group>/<group>.pdf` for all six groups
and `Projects/Projects_Overview.pdf` (`python3 build.py P01 P05` for some groups,
`python3 build.py overview` for the overview only). The overview is made from the
group questions in `build.py` and the "In short" text (`short`) of each part in
`content.py`, so it follows any change of the briefs. Intermediate files go to `build/`
(not in git). Needs `pdflatex` with tcolorbox, titlesec, enumitem, eso-pic and
helvet; on the DTU HPC the TeX Live 2021 install is used automatically.

| File | Content |
|------|---------|
| `content.py` | Text of the 13 parts: title, question, theory, setup changes, day-by-day plan (`week`), cases, questions, pitfalls, references |
| `build.py` | LaTeX template of a part, the tank sketch, and `GROUPS`: which parts make up each group project |
| `results.json` | Numbers of the "Check your setup run" table of each part |
| `fig/` | `ts<NN>.pdf` (time series) and `snap<NN>.pdf` (snapshot) of each setup run |
| `dtuarticle.tex` | DTU page style: logo, DTU Wind, blue footer band, navy title band (as `Tools/dtu_beamer`) |

`<NN>` is the part's number 1-13 (keys of `content.B` and `results.json`).
To change a brief, edit `content.py` (or `GROUPS` in `build.py`) and rebuild.
The figures and table numbers come from the setup runs; after a new setup run,
replace the two figures and the part's entry in `results.json`.
