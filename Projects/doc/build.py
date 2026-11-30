#!/usr/bin/env python3
"""Group project briefs in the DTU look -> Projects/<group>/<group>.pdf

Usage (from anywhere):  python3 Projects/doc/build.py [P01 P02 ...]
Needs pdflatex (TeX Live with tcolorbox, titlesec, enumitem, eso-pic, helvet).
The intermediate .tex, .log and .pdf files go to Projects/doc/build/ (not in git).

  content.py     text of the 13 parts (title, question, theory, cases, plan, ...)
  results.json   numbers of the "Check your setup run" table of each part
  fig/           ts<NN>.pdf (time series) and snap<NN>.pdf (snapshot) of each setup run
  dtuarticle.tex DTU page style (logo, DTU Wind, blue footer band, navy title band)

Part numbers <NN> are the old project numbers 1-13; GROUPS below maps them to
the six group projects and their part folders.
"""
import os, sys, re, json, math, subprocess, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from content import B, REFS
OUT = os.path.dirname(HERE)                      # the Projects folder
BUILD = HERE + '/build'
RES = json.load(open(HERE + '/results.json'))
TEX = '/services/tools/texlive/2021/bin/x86_64-linux'   # DTU HPC; any pdflatex on the PATH works too


# Run times quoted to the students (2D cases, 2 cores by default, at most 4): the P01 setup measured
# on a recent PC (WSL, OpenFOAM v2506), scaled for the other parts by the ratio of their setup run
# times in results.json (same machine and core count there). Part 10 ran on 16 instead of 8 cores,
# so its ratio is set by hand, like the plate (13).
# The week: each day of the course the project does the matching step (content.B[n]['week'])
DAYS = [('Day 1', 'Waves'), ('Day 2', 'Floating body'), ('Day 3', 'Mooring'),
        ('Day 4', 'Run all cases'), ('Friday morning', 'Presentation')]

T4_MIN, T2_MIN = 11, 18                 # P01 A setup to 23 s; rates measured after the ramp, Nov 2026
RUNTIME_FACTOR = {10: 2.0}


def up5(m):
    return max(5, 5 * math.ceil(m / 5.))


def tt(s):
    return s.replace('_', r'\_')


def items(L, env='itemize'):
    return '\\begin{%s}[nosep,leftmargin=*]\n%s\n\\end{%s}\n' % (env, '\n'.join('\\item ' + x for x in L), env)


def sketch(n):
    H = {1: '0.08', 2: '0.06', 8: '0.10'}.get(n, '0.1195')
    T = {2: '1.4', 8: '1.0'}.get(n, '1.993')
    wave = r'$H=%s$\,m, $T=%s$\,s' % (H, T)
    if n == 3:
        wave = r'HOS wave, $H\approx0.12$\,m, $T=1.993$\,s'
    if n == 7:
        wave = r'HOS focused group, $A=0.08$\,m'
    if n == 10:
        body = r'\fill[gray!70] (0,0) circle (0.1);'
    elif n == 8:
        body = r'\fill[gray!70] (-0.1,-0.0786) rectangle (0.1,0.020);'
    else:
        body = r'\fill[gray!70] (-0.1,-0.0786) rectangle (0.1,0.053);'
    if n == 13:
        body += r'\fill[black!70] (-0.15,-0.0986) rectangle (0.15,-0.0786);'
    if n == 6:
        lines = r'''\draw[thick] (-1.385,-.5) .. controls (-.75,-.5) and (-.3,-.3) .. (-.1,-.0736);
\draw[thick] (1.385,-.5) .. controls (.75,-.5) and (.3,-.3) .. (.1,-.0736);
\draw[red,thick,dashed] (-1.385,-.5)--(-.1,-.0736) (1.385,-.5)--(.1,-.0736);
\node[red,font=\scriptsize] at (-.85,-.2){taut};'''
    else:
        lines = r'''\draw[thick] (-1.385,-.5) .. controls (-.75,-.5) and (-.3,-.3) .. (-.1,-.0736);
\draw[thick] (1.385,-.5) .. controls (.75,-.5) and (.3,-.3) .. (.1,-.0736);'''
    if n in (3, 7):
        zones = r'\fill[green!50!black,opacity=.12] (-2.5,-.5) rectangle (-1.5,.4) (1.5,-.5) rectangle (2.5,.4);'
        zlab = (r'\node[font=\scriptsize] at (-2.0,-.25){relaxation zone};'
                r'\node[font=\scriptsize] at (2.0,-.25){relaxation zone};')
    else:
        zones = r'\draw[green!50!black,line width=2pt] (-2.5,-.5)--(-2.5,0) (2.5,-.5)--(2.5,0);'
        zlab = (r'\node[font=\scriptsize,anchor=west] at (-2.48,-.25){wave generation};'
                r'\node[font=\scriptsize,anchor=east] at (2.48,-.25){absorption};')
    return r'''\begin{center}\begin{tikzpicture}[x=3.15cm,y=3.15cm]
\fill[blue!13] (-2.5,-.5)--(-2.5,0) sin (-2.0,.05) cos (-1.5,0) sin (-1.0,-.04) cos (-.5,0) sin (0,.05) cos (.5,0) sin (1.0,-.04) cos (1.5,0) sin (2.0,.05) cos (2.5,0)--(2.5,-.5)--cycle;
%s
\draw[dashed,red!70!black] (-.5,-.5) rectangle (.5,.112);
\draw (-2.5,-.5) rectangle (2.5,.4);
%s
%s
\draw[->,very thick,blue!70!black] (-2.4,.17)--(-1.8,.17);
\node[font=\scriptsize,anchor=west] at (-2.45,.29){%s};
%s
\node[font=\scriptsize,red!70!black] at (0,.18){morphing band};
\draw[<->] (-2.5,-.58)--(2.5,-.58) node[midway,below,font=\scriptsize]{5 m ($x=-2.5\ldots2.5$), depth 0.5 m, anchors at $x=\pm1.385$\,m};
\end{tikzpicture}\end{center}''' % (zones, lines, body, wave, zlab)


def band(n):
    return (r'''

\textbf{Mesh morphing.} All projects use the Day 3 morphing band (\texttt{innerDistance 0.075}, \texttt{outerDistance 0.4}). It held in all test runs, including the fine mesh, the taut lines and the curved bodies. If a much larger motion squeezes the cells, the time step falls below $10^{-5}$\,s without an error message, so watch \texttt{deltaT} in the log. Then widen the band (for example 0.04 and 0.8\,m) and repeat the run you compare with, because the band itself changes the result a little.''')


def reference(n):
    r = RES.get(str(n))
    if not r:
        return ''
    rows = [('surge [m]', 'Surge [m]'), ('heave [m]', 'Heave [m]'), ('pitch [deg]', 'Pitch [deg]'),
            ('tension line 1 [N]', 'Tension, line 1 [N]'), ('tension line 3 [N]', 'Tension, line 3 [N]'),
            ('eta x=-1 [m]', r'$\eta$ at $x=-1$\,m [m]')]
    if n == 7:
        rows += [('Fx Front [N]', '$F_x$ front [N]'), ('Fz Bottom [N]', '$F_z$ bottom [N]')]
    if n == 8:
        rows += [('Fz Deck [N]', '$F_z$ deck [N]'), ('wetted fraction Deck', 'Wetted deck fraction')]
    cols = ['max', 'min', 'mean'] if n == 7 else ['mean', 'amp', '1st', '2nd', 'max', 'min']
    head = dict(amp='amplitude', mean='mean', max='max', min='min')
    head.update({'1st': '1st harm.', '2nd': '2nd harm.'})
    lines = []
    for k, lab in rows:
        t = r['tab'].get(k)
        if not t:
            continue
        v = []
        for c in cols:
            x = t.get(c)
            v.append('--' if x is None else '0' if abs(x) < 5e-5 else
                     ('%.3f' % x if abs(x) >= .1 else '%.4f' % x))
        lines.append(lab + ' & ' + ' & '.join(v) + r' \\')
    s = r'''\section{Check your setup run}
These are the results of the \emph{unchanged setup}, window %.1f--%.1f\,s. Before you change anything, reproduce surge, heave and tension within a few per cent. The pitch harmonics are more sensitive: they also move with the number of cores and the output times, which both change the adaptive time steps.
''' % (r['t0'], r['t1'])
    if r.get('exec'):
        f = RUNTIME_FACTOR.get(n, r['exec'] / RES['1']['exec'])
        s += (r'On a recent PC the run to $t=%.0f$\,s takes about %d minutes on 4 cores and %d minutes on 2 cores.' '\n'
              % (r['tend'], up5(f * T4_MIN), up5(f * T2_MIN)))
    s += r'''
\begin{center}\small\begin{tabular}{l%s}\toprule
 & %s \\ \midrule
%s
\bottomrule\end{tabular}\end{center}
''' % ('r'*len(cols), ' & '.join(head[c] for c in cols), '\n'.join(lines))
    h = 0.42 if n in (7, 8) else 0.38
    s += r'\begin{center}\includegraphics[width=\linewidth,height=%.2f\textheight,keepaspectratio]{../fig/ts%02d.pdf}\end{center}' % (h, n) + '\n'
    if r.get('snap'):
        s += r'\begin{center}\includegraphics[width=.86\linewidth]{../fig/snap%02d.pdf}\end{center}' % n + '\n'
    return s


def tex(name):
    n = int(name[:2])
    b = B[n]
    head, rows = b['matrix']
    keep = [i for i in range(len(head)) if head[i] or any(r[i] for r in rows)]
    mat = r'\begin{center}\small\begin{tabular}{%s}\toprule' % ('l' + 'c'*(len(keep) - 1)) + '\n'
    mat += ' & '.join(head[i] for i in keep) + r' \\ \midrule' + '\n'
    mat += '\n'.join(' & '.join(r[i] for i in keep) + r' \\' for r in rows)
    mat += '\n' + r'\bottomrule\end{tabular}\end{center}'
    change = '\n'.join(r'\texttt{%s} & %s \\' % (f if r'\_' in f else tt(f), d) for f, d in b['change'])
    total = sum(h for h, _ in b['steps'])
    week = '\n'.join(r'%s\newline{\mdseries\footnotesize %s} & %s & %s \\[3pt]' % (day, topic, tg, do)
                     for (day, topic), (tg, do) in zip(DAYS, b['week']))
    hos = (r' The wave is computed by HOS-NWT in \texttt{HOS/}, so HOS-NWT and its modules (FFTW, LAPACK) are needed too.'
           if n in (3, 7) else '')
    return r'''\documentclass[11pt,a4paper]{article}
\usepackage[T1]{fontenc}\usepackage{lmodern}\usepackage[margin=2cm,top=3.0cm,bottom=2.6cm]{geometry}
\usepackage{amsmath,booktabs,tabularx,enumitem,graphicx,xcolor,tikz,listings,microtype,titlesec,tcolorbox,eso-pic}
\usepackage[hidelinks]{hyperref}
\input{../dtuarticle.tex}
\titleformat{\section}{\large\bfseries\color{dtu}}{\thesection}{0.6em}{}
\titlespacing*{\section}{0pt}{1.3ex plus .4ex}{.6ex}
\setlength{\parindent}{0pt}\setlength{\parskip}{.45ex}\setlength{\emergencystretch}{8em}
\lstset{basicstyle=\ttfamily\small,backgroundcolor=\color{codebg},frame=single,rulecolor=\color{black!20},columns=fullflexible,keepspaces=true}
\hypersetup{pdftitle={Project %(n)d}}
\begin{document}
{\LARGE\bfseries\color{dtu} Project %(n)d: %(title)s\par}
\smallskip
{Moored floating box in waves, waveIsoFoam \quad$|$\quad workload %(total)d--16 hours\par}
\smallskip
\begin{tcolorbox}[colback=foam,colframe=dtu,title=The problem]
%(question)s
\end{tcolorbox}
\begin{tcolorbox}[colback=white,colframe=dtu!45,boxrule=0.5pt,left=2mm,right=2mm,top=1mm,bottom=1mm]
\textbf{In short}\par\smallskip
\begin{tabularx}{\linewidth}{@{}>{\bfseries}p{0.2\linewidth}>{\raggedright\arraybackslash}X@{}}
You change & %(s_change)s \\[2pt]
The setup does & %(s_setup)s \\[2pt]
You get & %(s_get)s \\
\end{tabularx}
\end{tcolorbox}

\section{Day by day}
{\small\begin{tabularx}{\linewidth}{@{}>{\bfseries\raggedright\arraybackslash}p{0.14\linewidth}>{\raggedright\arraybackslash}p{0.22\linewidth}>{\raggedright\arraybackslash}X@{}}\toprule
Day & Target & What to do \\ \midrule
%(week)s
Friday afternoon & Present. & The group presentation (page 1). \\
\bottomrule\end{tabularx}}

\textbf{Why it matters.} %(why)s

\textbf{What you use from the course.} %(days)s
%(sketch)s

\section{The physical model}
The base is the Day 3 moored box: $0.2\times0.2$\,m, 0.1316\,m high, draft 0.0786\,m, mass 3.148\,kg, $I_{yy}=0.0167$\,kgm$^2$, moored with four MoorDyn lines in 0.5\,m of water and free in surge, heave and pitch. It is solved as on Day 3 with \texttt{waveIsoFoam} of FoamWaveTank: the box moves with OpenFOAM's \texttt{sixDoFRigidBodyMotion} solver, the mesh morphs around it, and MoorDyn~v2 computes the lines (\texttt{moorDynR2} restraint). %(forcing)s The project changes this base as described below.

%(theory)s

\section{Before you run: predict}
Write the answers down first, and compare them with your results in the presentation.
%(before)s

\section{The setup}
The folder \texttt{setup/} is one complete, tested case. Keep it clean and make one copy per run next to it.%(hos)s

\begin{center}\small\begin{tabularx}{\linewidth}{>{\raggedright\arraybackslash}p{0.36\linewidth}>{\raggedright\arraybackslash}X}\toprule
File & What to change \\ \midrule
%(change)s
\bottomrule\end{tabularx}\end{center}

Source OpenFOAM-v2506 as on Days 1--4, then start from the project folder\\ \texttt{Projects/%(name)s}
\begin{lstlisting}
%(cmd)s
\end{lstlisting}
Results go to \texttt{postProcessing/} and \texttt{Mooring/}, and fields for ParaView every 0.5\,s. Compare runs from the project folder with
\begin{lstlisting}
python3 ../Tools/compareRuns.py setup <case1> <case2> --plot compare.png
\end{lstlisting}

\section{Cases to run}
%(matrix)s
%(matrix_note)s

%(reference)s

\section{What to present}
A presentation of 5--6 slides on Friday, 10--20 minutes. There is no written report. Show the input changes of every run, and:
%(deliver)s

\section{Questions to answer}
%(questions)s

\section{Known pitfalls}
%(pitfalls)s
\textbf{Limits of the model.} The case is mostly a 2D slice with 3D mooring lines. In the Day 3 validation against Wu et al.\ (2019) (medium mesh) the surge amplitude was 8--11\,\%% and heave 4--6\,\%% high, the tension amplitude of line 1 11--17\,\%% low, and pitch about 80$^\circ$ late in phase with too high a peak. Trust trends more than absolute values, and say so in the presentation. %(band)s

\section{Reading}
%(refs)s
\end{document}
''' % dict(n=n, name=tt(name), title=b['title'], question=b['question'], why=b['why'], days=b['days'],
           band=band(n), sketch=sketch(n), forcing=(r'The wave comes from HOS-NWT through Grid2Grid and is imposed in waves2Foam relaxation zones at both ends.' if n in (3, 7) else r'The regular wave is generated at the inlet boundary and absorbed at the outlet (OpenFOAM \texttt{waveModels}).'), theory=b['theory'], before=items(b['before'], 'enumerate'), hos=hos,
           change=change, cmd=b['cmd'], matrix=mat, week=week, total=total, reference=reference(n),
           s_change=b['short'][0], s_setup=b['short'][1], s_get=b['short'][2],
           matrix_note=b.get('matrix_note', r'Change one thing at a time. The listed cases are the minimum. Add a case where the result changes fastest.'),
           deliver=items(b['deliver']), questions=items(b['questions'], 'enumerate'),
           pitfalls=items(b['pitfalls']), refs=items([REFS[r] for r in b['refs']]))


# group folder, title, [(old project number, part folder)], one line on the group
GROUPS = [
    ('P01_WavesSeverity', 'Waves Severity',
     [(1, 'A_WaveHeight'), (2, 'B_WavePeriod')],
     r'For which waves can a designer trust a linear RAO for this moored box, and is the steepness $H/L$ alone enough to predict when it fails?'),
    ('P02_FloatingProperties', 'Floating Properties',
     [(4, 'A_MassDraft'), (5, 'B_Inertia')],
     r'How do mass, draft and pitch inertia of the box change its motions and mooring loads?'),
    ('P03_FloatingShapeDamping', 'Floating Shape and Damping',
     [(10, 'A_BodyShape'), (13, 'B_HeavePlate')],
     r'How do the shape of the body and an added heave plate change the motions and the damping?'),
    ('P04_MooringProperties', 'Mooring Properties',
     [(6, 'A_TautVsCatenary')],
     r'How do the mooring system and its line properties set the offsets and tensions?'),
    ('P05_ExtremeWaves', 'Extreme Waves',
     [(7, 'A_FocusedWaveSlamming'), (8, 'B_GreenWater')],
     r'What happens to the box in a steep focused wave group and when water comes over the deck?'),
    ('P06_OpenFOAMParameters', 'OpenFOAM parameters',
     [(9, 'A_TurbulenceModel'), (11, 'B_CourantNumber'), (12, 'C_MeshRefinement'),
      (3, 'D_RelaxationZone_HOS')],
     r'Which numerical choices change the answer, and by how much?'),
]

PRESENT_OLD = r'A presentation of 5--6 slides on Friday, 10--20 minutes. There is no written report.'
PRESENT_NEW = r'These results go into the group presentation on Friday (see page 1).'


def part_body(n, gname, gtitle, part):
    old = '%02d_' % n
    t = tex(old + 'x')                      # full single-project document
    body = t.split(r'\begin{document}')[1].split(r'\end{document}')[0]
    L = part[0]
    body = re.sub(r'\{\\LARGE\\bfseries\\color\{dtu\} Project \d+: ',
                  r'\\clearpage\\setcounter{section}{0}\\renewcommand\\thesection{%s.\\arabic{section}}'
                  r'\\phantomsection\\addcontentsline{toc}{section}{Part %s: %s}'
                  '\n' r'{\\LARGE\\bfseries\\color{dtu} Part %s: ' % (L, L, B[n]['title'], L), body)
    body = body.replace(r'workload ', r'part of %s\quad$|$\quad workload ' % gname.split('_')[0])
    body = body.replace(r'Projects/%s' % tt(old + 'x'), r'Projects/%s/%s' % (tt(gname), tt(part)))
    body = re.sub(r'((?:\.\./)+)Tools/', lambda m: '../' + m.group(1) + 'Tools/', body)
    body = body.replace(PRESENT_OLD, PRESENT_NEW)
    body = body.replace(r'Presentation (5--6 slides).', r'Animations and slides for the group presentation.')
    assert PRESENT_NEW in body, n
    return body


def front(gname, gtitle, parts, line):
    g = gname.split('_')[0]
    rows = '\n'.join(r'\textbf{%s} & %s & \texttt{%s/setup} & %d \\' %
                     (p[0], B[n]['title'], tt(p), sum(h for h, _ in B[n]['steps'])) for n, p in parts)
    qs = '\n'.join(r'\item[\textbf{%s}] %s' % (p[0], B[n]['question']) for n, p in parts)
    many = len(parts) > 1
    split = (r'Split the parts between the members of the group. Each part is a complete study of 12--16 hours, '
             r'so with %d parts every member should own one part and help on another. Agree on common plots '
             r'(same axes, colours and time window) on day one, so the parts fit together in one story.'
             % len(parts)) if many else \
            (r'There is one part. Split it by runs: for example one member runs the catenary variants and one the taut '
             r'variants, and all members do the hand calculations. Use the extension hours for a variant of your own '
             r'(line length, EA, mass per metre or anchor position).')
    return r'''\dtubanner{%(g)s}{%(title)s}{Group project \quad$|$\quad moored floating box in waves, waveIsoFoam}
\begin{tcolorbox}[colback=foam,colframe=dtu,title=The group question]
%(line)s
\end{tcolorbox}

\section*{Parts}
\begin{center}\small\begin{tabularx}{\linewidth}{lXlc}\toprule
Part & Topic & Folder & Hours \\ \midrule
%(rows)s
\bottomrule\end{tabularx}\end{center}
\begin{description}[nosep,leftmargin=2em,labelwidth=1.4em]
%(qs)s
\end{description}

\section*{How to work as a group}
%(split)s

All parts start from the Day 3 moored box and share the same tank, wave and mooring unless the part changes them, so their results can be compared directly. Every part folder has one complete, tested case in \texttt{setup/}: keep it clean and make one copy per run next to it. Compare runs from the part folder with \texttt{python3 ../../Tools/compareRuns.py setup <case1> <case2>}.
%(work)s
\section*{The week}
Each day you take the step of your project that matches the course topic of that day. Every chapter has a ``Day by day'' table with your targets.

{\small\begin{tabularx}{\linewidth}{@{}>{\bfseries}p{0.2\linewidth}>{\raggedright\arraybackslash}X@{}}\toprule
Day 1: Waves & The waves of all your cases, without the box: empty tank, \texttt{waveStats.py}, spectra, ParaView. \\
Day 2: Floating body & The body of every case defined and checked (hand calculations, mesh); the setup run. \\
Day 3: Mooring & The mooring checked or designed; tensions and line shapes in ParaView. \\
Day 4: Run all cases & All cases run and compared (\texttt{compareRuns.py}). Long runs start the evening before. \\
Friday morning & Slides and animations. \\
Friday afternoon & The group presentation. \\
\bottomrule\end{tabularx}}

\textbf{Day 1, the empty tank.} \texttt{Projects/EmptyTank/setup} is the project tank without the box (default: the Day 3 wave, $H=0.1195$\,m, $T=1.993$\,s), with a gauge at the box position. It takes about 3 minutes on 2 cores. Make one copy per wave of your cases:
\begin{lstlisting}
cd Projects/EmptyTank
cp -r setup H012_T1993          # name it after the wave
cd H012_T1993                   # set waveHeight, wavePeriod in constant/waveProperties
./Allrun
cd ..
python3 ../../Tools/waveStats.py H012_T1993 --start 13 \
        --spectrum spectra.png --gauges -1 0.005
\end{lstlisting}
\texttt{waveStats.py} prints wave height, crest, trough and period at every gauge, and plots the amplitude spectrum: the peak at $1/T$ is the wave amplitude, the peaks at $2/T$, $3/T$ its harmonics. For the Day 3 wave the wave at the box is about 7\,\%% lower than the input. Open \texttt{case.foam} in ParaView and look at \texttt{alpha.water} along the tank.

\section*{What to present}
One group presentation on Friday, 10--20 minutes, about 5--6 slides per part. There is no written report. Start with the group question, show the input changes of every run, give each part its results and finish with one slide that answers the group question from all parts together.

\textbf{Animations are part of the presentation.} Every part shows the animations listed under ``What to present'' in its chapter, played on the slides (mp4 or gif, and keep the files on a USB stick in case the embedding fails). Make them in ParaView from \texttt{alpha.water} and the body (\emph{File $\rightarrow$ Save Animation}), over the last 2--3 wave periods or over the event, with a time label and, where the mooring matters, the lines from \texttt{mooringToParaview.py}. Use the same colour scale and the same view in animations that are compared side by side. The fields are written every 0.5\,s, which gives only 2--4 frames per wave period: set \texttt{writeInterval 0.05} in \texttt{system/controlDict} of the cases you animate \emph{before} you run them, unless the chapter says otherwise. The controlDict is re-read during a run, so you can also shorten the interval for the last periods only.
%(present)s
''' % dict(g=g, title=gtitle, line=line, rows=rows, qs=qs, split=split,
           work=GROUP_EXTRA.get(gname, {}).get('work', ''), present=GROUP_EXTRA.get(gname, {}).get('present', ''))


# extra text on page 1 of a group, after "How to work as a group" and "What to present"
GROUP_EXTRA = {
    'P01_WavesSeverity': dict(
        work=r'''
\textbf{Shared runs.} Both parts need the incident wave at the box, measured without the box: run one empty-tank case for every wave you run, in \texttt{Projects/EmptyTank} (see ``The week''). Name the copies after the wave, for example \texttt{H006\_T1993}, so both parts can use them. The wave $H=0.06$\,m, $T=1.993$\,s is H006 in part A and T199 in part B: part A runs it once for both.

\textbf{One axis for both parts.} Part A covers $H/L=0.010$--0.033 and part B $H/L=0.012$--0.040. Agree on day one on one plot of RAO (divided by the measured wave) against $H/L$ that holds the results of both parts. If steepness alone controlled the response, the two sets of points would fall on one curve. Whether they do, and why not, is the answer to the group question.
''',
        present=r'''
The last slide answers the group question: the RAO against $H/L$ of both parts on one plot, the linear range you found with your criterion, and when a designer can and cannot use a linear RAO for this box.
'''),
}


def make(gname, gtitle, parts, line):
    t = tex('%02d_x' % parts[0][0])
    pre = t.split(r'\begin{document}')[0]
    pre = pre.replace(r'\input{../dtuarticle.tex}', r'\def\dturunning{FoamWaveTank training \,$\cdot$\, Student projects \,$\cdot$\, %s -- %s}' % (gname.split('_')[0], gtitle) + '\n' + r'\input{../dtuarticle.tex}')
    pre = re.sub(r'pdftitle=\{Project \d+\}', 'pdftitle={%s %s}' % (gname.split('_')[0], gtitle), pre)
    pre = pre.replace(r'\begin{document}', '')
    doc = pre + r'\begin{document}' + '\n' + front(gname, gtitle, parts, line)
    for n, p in parts:
        doc += part_body(n, gname, gtitle, p)
    doc += r'\end{document}' + '\n'
    doc = re.sub(r'\\texttt\{[^{}]*\}', lambda m: m.group(0).replace('--', '-{}-'), doc)
    open('%s/%s.tex' % (BUILD, gname), 'w').write(doc)
    env = dict(os.environ, PATH=TEX + ':' + os.environ['PATH'])
    for _ in range(3):
        p = subprocess.run(['pdflatex', '-interaction=nonstopmode', '-halt-on-error', gname + '.tex'],
                           cwd=BUILD, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           stdin=subprocess.DEVNULL, timeout=300)
        out = p.stdout.decode('latin-1')
        if p.returncode:
            return gname + ' FAILED\n' + out[-1500:]
    os.makedirs('%s/%s' % (OUT, gname), exist_ok=True)
    shutil.copyfile('%s/%s.pdf' % (BUILD, gname), '%s/%s/%s.pdf' % (OUT, gname, gname))
    over = [l for l in out.splitlines() if l.startswith('Overfull')]
    m = re.search(r'\((\d+) pages?', out)
    return '%s: %s pages %s' % (gname, m and m.group(1), over[:4])


def overview():
    """Projects/Projects_Overview.pdf: all groups on a few pages, in simple words, for the students."""
    t = tex('%02d_x' % GROUPS[0][2][0][0])
    pre = t.split(r'\begin{document}')[0]
    pre = pre.replace(r'\input{../dtuarticle.tex}', r'\def\dturunning{FoamWaveTank training \,$\cdot$\, Student projects \,$\cdot$\, Overview}' + '\n' + r'\input{../dtuarticle.tex}')
    pre = re.sub(r'pdftitle=\{Project \d+\}', 'pdftitle={Student projects: overview}', pre)
    groups = ''
    for gname, gtitle, parts, line in GROUPS:
        rows = '\n'.join(r'\textbf{%s} %s\newline{\footnotesize\texttt{%s/}, %d\,h} & %s & %s \\ \midrule' %
                         (p[0], B[n]['title'], tt(p), sum(h for h, _ in B[n]['steps']), B[n]['short'][0], B[n]['short'][2])
                         for n, p in parts)
        rows = rows[:-len(r' \midrule')]
        groups += r'''
\par\medskip\noindent\begin{minipage}{\linewidth}
{\bfseries\color{dtu} %(g)s -- %(title)s}\par\smallskip
\textit{Group question:} %(line)s\par\smallskip
{\small\begin{tabularx}{\linewidth}{>{\raggedright\arraybackslash}p{0.27\linewidth}>{\raggedright\arraybackslash}X>{\raggedright\arraybackslash}p{0.3\linewidth}}\toprule
Part & You change & You find out \\ \midrule
%(rows)s
\bottomrule\end{tabularx}}
\end{minipage}
''' % dict(g=gname.split('_')[0], title=gtitle, line=line, rows=rows)
    body = r'''\dtubanner{Student projects}{Overview}{Six group projects on the moored floating box in waves \quad$|$\quad read this first}

\section*{What this is}
During the course week you work in groups on one project, one step each day next to the course topic of the day. Every project starts from the \textbf{Day 3 moored box}: the same 0.2\,m box, the same tank, the same four mooring lines, solved with \texttt{waveIsoFoam}. Each project changes one thing about this case (the waves, the box, the mooring or the numerical settings) and asks what that does to the motion of the box and to the forces in the mooring lines.

There are \textbf{six group projects}. Each one has a \textbf{group question} and one to four \textbf{parts}. A part is a small study of 12--16 hours for one or two people. On Friday each group answers its group question in one presentation.

\section*{What we give you}
\begin{itemize}[nosep,leftmargin=*]
\item \textbf{One PDF per group} in its folder, for example \texttt{P01\_WavesSeverity/P01\_WavesSeverity.pdf}. Page 1 has the group question and how to work together; then one chapter per part with the problem, the theory you need, a day-by-day plan, the cases to run, the questions to answer and the known pitfalls.
\item \textbf{One ready, tested case per part}, in \texttt{<part>/setup/}. It runs as it is. You never start from an empty folder.
\item \textbf{Scripts} that make the changes for you where several files must change together (for example \texttt{setBox.py} for the draft of the box), and \texttt{Tools/compareRuns.py}, which prints and plots the motions, tensions and wave gauges of several runs side by side.
\item \textbf{Reference results} of every setup in its chapter (``Check your setup run''), so you know that your first run is right before you change anything.
\end{itemize}

\section*{What you do: the week}
Read your group PDF together on Day 1 and split the parts between you. Then each day you take the step of your project that matches the course topic of that day; the ``Day by day'' table of your chapter says exactly what.

{\small\begin{tabularx}{\linewidth}{@{}>{\bfseries}p{0.2\linewidth}>{\raggedright\arraybackslash}X@{}}\toprule
Day 1: Waves & The waves of all your cases, without the box: the empty tank (\texttt{Projects/EmptyTank}, 3 minutes a run), \texttt{Tools/waveStats.py --spectrum}, ParaView. \\
Day 2: Floating body & The body of every case defined and checked: hand calculations, mesh, the setup run against the reference results. \\
Day 3: Mooring & The mooring checked or designed; tensions and line shapes in ParaView (\texttt{mooringToParaview.py}). \\
Day 4: Run all cases & Copy \texttt{setup} once per run, change one thing, run; compare with \texttt{compareRuns.py}. Long runs start the evening before. \\
Friday morning & Slides and animations. Explain what changed and why, and compare with your predictions. \\
Friday afternoon & The group presentation. \\
\bottomrule\end{tabularx}}

\textbf{Predict first.} Each chapter has a few hand calculations (``Before you run''). Write the answers down on the day they belong to: you compare them with your results on Friday.

\section*{Good habits}
\begin{itemize}[nosep,leftmargin=*]
\item Change one thing at a time, and give each run folder a name that says what you changed.
\item Never edit \texttt{setup/} itself; copy it.
\item Leave out the first seconds of a run (the wave is ramped up) when you compute amplitudes.
\item Watch \texttt{deltaT} in the log. If it keeps falling, something is wrong: ask a teacher.
\item The model is good for trends, less for exact values (see ``Limits of the model'' in each chapter). Say so in the presentation.
\item Ask early. A question on Tuesday saves a run on Thursday.
\end{itemize}

\clearpage
\section*{The six projects}
The table shows, for every part, what you change and what you find out. The ``In short'' box at the start of each chapter says the same, plus what the setup does for you.
%(groups)s

\section*{The Friday presentation}
\begin{itemize}[nosep,leftmargin=*]
\item One presentation per group, 10--20 minutes, about 5--6 slides per part. There is \textbf{no written report}.
\item Start with the group question. For every run, show what you changed. Then the results of each part.
\item \textbf{Animations are part of the presentation.} Each chapter lists the animations to show. Set \texttt{writeInterval 0.05} in \texttt{system/controlDict} of the cases you animate \emph{before} you run them (the default 0.5\,s gives only a few frames per wave). Keep a copy of the files on a USB stick.
\item Compare your results with what you predicted by hand.
\item Finish with \textbf{one slide that answers the group question}, from all parts together.
\end{itemize}

\section*{Running a case}
\begin{lstlisting}
source <OpenFOAM-v2506>/etc/bashrc
cd Projects/P01_WavesSeverity/A_WaveHeight
cp -r setup H006            # one copy per run; keep setup clean
cd H006
#   ... make the one change described in your chapter
NP=4 ./Allrun               # 4 cores (default 2, at most 4)
cd ..
python3 ../../Tools/compareRuns.py setup H006 --plot compare.png
\end{lstlisting}
All cases are 2D: run them on 2 cores (default) or at most 4. On a recent PC a 23\,s run takes about 15 minutes on 4 cores, 20 on 2; P03 takes about twice as long. Fine meshes take a few hours: run them overnight. P05 A and P06 D also need HOS-NWT (Day 1).
''' % dict(groups=groups)
    doc = pre + r'\begin{document}' + '\n' + body + r'\end{document}' + '\n'
    doc = re.sub(r'\\texttt\{[^{}]*\}', lambda m: m.group(0).replace('--', '-{}-'), doc)
    return compile_pdf('Projects_Overview', doc, '%s/Projects_Overview.pdf' % OUT)


def compile_pdf(job, doc, dest):
    open('%s/%s.tex' % (BUILD, job), 'w').write(doc)
    env = dict(os.environ, PATH=TEX + ':' + os.environ['PATH'])
    for _ in range(3):
        p = subprocess.run(['pdflatex', '-interaction=nonstopmode', '-halt-on-error', job + '.tex'],
                           cwd=BUILD, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           stdin=subprocess.DEVNULL, timeout=300)
        out = p.stdout.decode('latin-1')
        if p.returncode:
            return job + ' FAILED\n' + out[-1500:]
    shutil.copyfile('%s/%s.pdf' % (BUILD, job), dest)
    over = [l for l in out.splitlines() if l.startswith('Overfull')]
    m = re.search(r'\((\d+) pages?', out)
    return '%s: %s pages %s' % (job, m and m.group(1), over[:4])


if __name__ == '__main__':
    os.makedirs(BUILD, exist_ok=True)
    want = sys.argv[1:]
    for grp in GROUPS:
        if not want or grp[0] in want or grp[0].split('_')[0] in want:
            print(make(*grp))
    if not want or 'overview' in want:
        print(overview())
