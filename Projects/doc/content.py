# -*- coding: utf-8 -*-
# Text of the 13 project briefs (LaTeX). Audience: students who followed Days 1-4.
B = {}

B[1] = dict(
title=r'Influence of wave height',
short=(r'Only the wave height $H$: one number in \texttt{constant/waveProperties}.',
 r'Makes the wave at the inlet and absorbs it at the outlet. The empty tank (\texttt{../../EmptyTank}) gives the wave that really reaches the box.',
 r'How motions and mooring tension grow with $H$, and from which $H$ a linear RAO is no longer right.'),
week=[(r'The wave at the box, for every $H$.',
  r'Empty tank (page 1) for H006, the setup ($H=0.08$\,m), H012 and your own heights. \texttt{waveStats.py --spectrum}: measured $H$ at the box against the input, and $a_2/a_1$ against the Stokes II value of the case table. Choose your linearity criterion.'),
 (r'Natural periods of the box.',
  r'The box is the Day 3 box. Compute heave and pitch periods and compare them with $T$ and $T/2$. Run the setup and check it against the reference table.'),
 (r'The mooring of the setup understood.',
  r'Lines of the setup in ParaView (\texttt{mooringToParaview.py}): which line is slack, which taut, and when? Maximum and minimum tension of lines 1 and 3.'),
 (r'All runs done, RAOs plotted.',
  r'Run H006 (shared with part B), H012 and your runs of choice; H004 on the fine mesh overnight if you chose it. \texttt{compareRuns.py}: RAO (divided by the measured $a_1$) against $H/L$.'),
 (r'Slides and animations.',
  r'Smallest and largest wave side by side; one plot with part B on the $H/L$ axis.')],
question=r'How do motions, mooring tension and loads of the moored box grow with wave height, and where does the linear picture ($\propto H$) stop working?',
why=r'Offshore design often starts from response amplitude operators (RAOs), which assume that the response is proportional to the wave amplitude. Mooring lines, overtopping and steep waves all break this assumption. Here you find out how early this happens for a real moored body.',
days=r'Day 1 (regular waves, Stokes theory, gauges), Day 3 (moored box with waveIsoFoam, sixDoFRigidBodyMotion and MoorDyn).',
theory=r'''For a wave of height $H$, period $T$ and depth $h$:
\[ \omega^2 = g k \tanh(kh),\qquad \eta = \tfrac{H}{2}\cos\theta + \frac{kH^2}{16}\,\frac{3-\sigma^2}{\sigma^3}\cos 2\theta,\qquad \sigma=\tanh kh . \]
The second term grows with $H^2$. Stokes II is limited by the Ursell number $Ur=HL^2/h^3<26$ and by a second harmonic below 1/4 of the first (otherwise a false secondary crest appears). For $T=1.993$\,s and $h=0.5$\,m that second limit is reached at $H\approx0.137$\,m. A linear response gives a constant $\hat x/a_1$, a harmonic ratio $\hat x_2/\hat x_1$ proportional to $H$ and a mean drift proportional to $H^2$.

\textbf{Divide by the measured wave, not the input.} The wave loses height on its way from the inlet to the box (numerical damping, which depends on the cells per wave height), so $a_1$ is the first-harmonic amplitude of the incident wave \emph{measured} at the box position in the empty-tank run of the same wave (\texttt{../../EmptyTank}, gauge \texttt{eta x=0.005}, just off the centre so that it is not on a cell face). For the setup wave it is $a_1=0.0368$\,m, 8\,\% below the input $H/2=0.04$\,m, and along the empty tank the amplitude varies between 0.035 and 0.041\,m (imperfect absorption at the outlet). The gauges of the box run cannot give $a_1$: the one at $x=+2$\,m is behind the box (transmitted wave), and all of them also see the waves reflected and radiated by the box.''',
before=[r'Compute $L$, $kh$, $Ur$ and the crest height for each height of the matrix.',
 r'Sketch your expected surge, heave, pitch and peak tension against $H$.',
 r'At which $H$ does the crest exceed the 0.053\,m freeboard of a box that does not move?',
 r'Choose your own criterion for the end of the linear range, for example a 10\,\% change of the RAO from its value at $H=0.06$\,m, or $\hat x_2/\hat x_1>0.1$. Write down why you chose it: you use it on the results later.'],
change=[(r'constant/waveProperties', r'\texttt{inlet \{ waveHeight \}}. This is the only entry to change: the inlet boundary generates the wave (OpenFOAM \texttt{waveModels}, Stokes II with active absorption).'),
 (r'../../EmptyTank/setup', r'The same tank, wave and mesh without the box (static mesh, extra gauge at the box position). One copy per wave, with the same \texttt{waveHeight} and \texttt{wavePeriod} as the box run. A run takes a few minutes on 2 cores.'),
 (r'system/controlDict', r'\texttt{writeInterval 0.05} in the cases you animate (default 0.5\,s, only 4 frames per period).')],
cmd=r'''cp -r setup H006
cd H006
sed -i 's/waveHeight .*/waveHeight      0.06;/' constant/waveProperties
NP=4 ./Allrun
# the incident wave of the same case, in the empty tank:
cd ../../../EmptyTank && cp -r setup H006_T1993 && cd H006_T1993
sed -i 's/waveHeight .*/waveHeight      0.06;/' constant/waveProperties
NP=4 ./Allrun''',
matrix=(['Case',r'$H$ [m]',r'$H/L$',r'$Ur$',r'$a_2/a_1$','run'],
 [['H006','0.06','0.015','7.8','0.11','required, linear reference'],['setup','0.08','0.020','10.4','0.15','required'],['H012 (Day 3)','0.1195','0.030','15.6','0.22','required'],['H004','0.04','0.010','5.2','0.07','your choice'],['H010','0.10','0.025','13.1','0.18','your choice'],['H013','0.135','0.033','17.6','0.25','your choice']]),
matrix_note=r'''Run the three required cases first, each with its empty-tank run. H006 is the same run as T199 of part B ($H=0.06$\,m, $T=1.993$\,s): run it once, here, and give the results to part B. Then choose \textbf{at least three runs of your own}, from the list below or from your own idea. For each one, write on a slide what you expect to learn from it before you run it. Change one thing at a time.
\begin{itemize}[nosep,leftmargin=*]
\item H004 on the medium and the fine mesh (\texttt{MESH=fine}, a few hours on 4 cores: run it overnight): is the small-wave RAO a physical result or numerical damping? (1.5 cells over $H$ on the medium mesh.)
\item H010 and H013: find where your linearity criterion is crossed, and whether line 3 comes close to slack.
\item A height sweep at $T=1.4$\,s, close to pitch resonance (agree on it with part B): does the nonlinearity start earlier near resonance?
\item Mean surge against $H^2$: is the drift second order? It is small (2.5\,mm at the setup) and the mooring is soft, so use \texttt{endTime 35} and check with a running mean that it has settled.
\item An idea of your own, agreed with a teacher (for example a free-decay test for the natural periods).
\end{itemize}''',
extension=r'the runs of your choice are part of these hours',
steps=[(2,r'Hand calculations and your linearity criterion, then run and inspect the setup in ParaView.'),(1,r'Run the empty tank for the setup wave. Compare the gauge at the box position with Stokes II and note the measured $H$ there.'),(5,r'Run the required cases and the runs of your choice, each with its empty-tank run. While they run, prepare the theory slide.'),(3,r'Extract amplitudes, means and harmonics. Plot them against $H$, dimensional and divided by the measured $a_1$.'),(2,r'Explain each departure from linearity with an animation or a time series.'),(1,r'Animations and slides for the group presentation.')],
deliver=[r'Table of input $H$ and measured $H$ at the box position (empty tank) for every wave.',r'RAO of surge, heave and pitch (divided by the measured $a_1$) against $H/L$, with your linearity criterion marked.',r'Maximum, mean and minimum tension of lines 1 and 3 against $H$.',r'Second-to-first harmonic ratio of the pitch and of the incident wave against $H$.',r'The runs of your choice: why you chose each one and what it showed.',r'\textbf{Animations}, played in the presentation: the smallest and the largest wave side by side, same time window, same colour scale, with the mooring lines; and one animation that shows the first departure from linearity you found.'],
questions=[r'Which response becomes nonlinear first, and why that one?',r'Is the second harmonic in pitch forced by the wave, or amplified by the body? Estimate the pitch natural period (about 1.3\,s) and compare it with $T/2$.',r'A designer scales the maximum tension linearly from $H=0.06$\,m to $H=0.12$\,m. Is that safe or unsafe, and by how much?'],
pitfalls=[r'H006 is the linear reference, not H004: at $H=0.04$\,m there are only 1.5 cells over the wave height on the medium mesh. Use H004 only as a mesh check (medium against fine).',r'Divide by the measured wave at the box position from the empty tank, not by the input $H/2$, and not by a gauge of the box run.',r'Do not go above $H=0.137$\,m with Stokes II.',r'The wave is ramped over 3\,s: never include it in the statistics.'],
refs=['wu','faltinsen','li'])

B[2] = dict(
title=r'Influence of wave period',
short=(r'Only the wave period $T$: one number in \texttt{constant/waveProperties} ($H$ stays 0.06\,m).',
 r'Makes the wave at the inlet and absorbs it at the outlet. The empty tank (\texttt{../../EmptyTank}) gives the wave that really reaches the box.',
 r'The RAOs from short to long waves, and the natural periods of the box.'),
week=[(r'The wave at the box, for every $T$.',
  r'Empty tank for T100, the setup ($T=1.4$\,s), T240 and your own periods (T199 comes from part A). \texttt{waveStats.py --spectrum}: the loss of height grows at short $T$; check the cells per $L$ and per $H$.'),
 (r'Natural periods, before any run.',
  r'Estimate $T_3$ and $T_5$ with your own added mass. Which falls inside your period range? Run the setup and check it against the reference table.'),
 (r'Surge stiffness of the mooring.',
  r'From the setup run: tension against surge offset, and a surge natural period from it. Lines in ParaView.'),
 (r'All runs done, RAOs and phases plotted.',
  r'Run T100, T240 and your runs of choice. RAOs (divided by the measured $a_1$) and phases against $T$.'),
 (r'Slides and animations.',
  r'The pitch-resonant period and the longest wave; one plot with part A on the $H/L$ axis.')],
question=r'How does the response of the moored box change from short to long waves, and which natural periods show up in the RAOs?',
why=r'A floater follows long waves, ignores very short waves and resonates in between. The designer moves the natural periods away from the wave energy. To do that, one must first find them.',
days=r'Day 1 (dispersion), Day 2 (free box), Day 3 (mooring stiffness).',
theory=r'''The wave length follows from $\omega^2=gk\tanh kh$. In each degree of freedom $j$,
\[ \frac{\hat x_j}{H/2}=\frac{|F_j|/(H/2)}{\left|C_{jj}-\omega^2(M_{jj}+A_{jj})+i\omega B_{jj}\right|},\qquad T_j=2\pi\sqrt{\frac{M_{jj}+A_{jj}}{C_{jj}}} . \]
For this box $C_{33}=\rho g A_{wp}=392$\,N/m and $C_{55}=\rho g V\,GM=0.48$\,Nm/rad ($GM=0.0157$\,m). With an added mass of about one body mass the heave period is $T_3\approx0.8$\,s. The pitch period is $T_5\approx1.3$\,s. Surge has only the soft stiffness of the mooring. The height is kept at 0.06\,m so that Stokes II is valid at every period.

\textbf{Divide by the measured wave, not the input.} The wave loses height on its way to the box, and the loss depends on the period (cells per $L$ and per $H$). The RAO is therefore the response divided by $a_1$, the first-harmonic amplitude of the incident wave \emph{measured} at the box position in the empty-tank run of the same wave (\texttt{../../EmptyTank}, gauge \texttt{eta x=0.005}). For the $T=1.993$\,s, $H=0.08$\,m wave it is 8\,\% below the input $H/2$; expect more at the short periods. The gauges of the box run cannot give $a_1$: they also see the waves reflected and radiated by the box, and the one at $x=+2$\,m is behind it.''',
before=[r'Compute $L$ for every period and the ratio of box width to $L$.',r'Estimate $T_3$ and $T_5$ with your own added-mass assumption.',r'What are the limits of the heave RAO for $T\to0$ and $T\to\infty$?'],
change=[(r'constant/waveProperties', r'\texttt{inlet \{ wavePeriod \}}. Keep \texttt{waveHeight 0.06}.'),(r'system/controlDict', r'\texttt{endTime}: at least 8 periods after the 3\,s ramp.'),
 (r'../../EmptyTank/setup', r'The same tank, wave and mesh without the box (static mesh, extra gauge at the box position). One copy per wave, with the same \texttt{waveHeight} and \texttt{wavePeriod} as the box run. A run takes a few minutes on 2 cores.'),
 (r'system/controlDict', r'\texttt{writeInterval 0.05} in the cases you animate (default 0.5\,s, too few frames per period).')],
cmd=r'''cp -r setup T100
cd T100
sed -i 's/wavePeriod .*/wavePeriod      1.0;/' constant/waveProperties
NP=4 ./Allrun
# the incident wave of the same case, in the empty tank:
cd ../../../EmptyTank && cp -r setup H006_T100 && cd H006_T100
sed -i -e 's/waveHeight .*/waveHeight      0.06;/' \
       -e 's/wavePeriod .*/wavePeriod      1.0;/' constant/waveProperties
NP=4 ./Allrun''',
matrix=(['Case',r'$T$ [s]',r'$L$ [m]',r'$kh$',r'$H/L$','run'],
 [['T100','1.0','1.51','2.08','0.040','required'],['setup','1.4','2.57','1.22','0.023','required'],['T240','2.4','5.01','0.63','0.012','required'],['T199 (= A: H006)','1.993','4.04','0.78','0.015','shared, run by part A'],['T120','1.2','2.05','1.53','0.029','your choice'],['T160','1.6','3.08','1.02','0.020','your choice']]),
matrix_note=r'''Run the three required cases first, each with its empty-tank run. T199 ($H=0.06$\,m, $T=1.993$\,s) is the same run as H006 of part A: part A runs it once and gives you the results. It is the point where the curves of the two parts cross. Then choose \textbf{at least three runs of your own}, from the list below or from your own idea. For each one, write on a slide what you expect to learn from it before you run it. Change one thing at a time.
\begin{itemize}[nosep,leftmargin=*]
\item T120 and T160, or other periods around the pitch peak: where exactly is the peak, and how wide is it?
\item One period where your RAO changes fastest.
\item A height sweep at $T=1.4$\,s ($H=0.04$ and 0.08\,m, agree on it with part A): is the pitch response at resonance still linear?
\item T100 on the fine mesh (\texttt{MESH=fine}, a few hours on 4 cores: run it overnight): how much of the short-period result is numerical damping?
\item An idea of your own, agreed with a teacher (for example a free-decay test for the natural periods).
\end{itemize}''',
extension=r'the runs of your choice are part of these hours',
steps=[(2,r'Natural periods and wave table by hand.'),(1,r'Run the setup and its empty tank. Check the wave at the box and the number of cells per $L$ and $H$.'),(5,r'Run the required cases and the runs of your choice, each with its empty-tank run.'),(3,r'RAOs (first harmonic, divided by the measured $a_1$) and phase of each motion relative to the wave.'),(2,r'Explain the peaks with mass, added mass and stiffness.'),(1,r'Animations and slides for the group presentation.')],
deliver=[r'Table of input $H$ and measured $H$ at the box position (empty tank) for every period.',r'RAOs of surge, heave and pitch, divided by the measured $a_1$ (pitch also divided by $ka_1$).',r'Phase of each motion against $T$.',r'Tension amplitude and mean against $T$.',r'Table of estimated and observed natural periods.',r'The runs of your choice: why you chose each one and what it showed.',r'\textbf{Animations}, played in the presentation: the box at the pitch-resonant period and in the longest wave, same time window and colour scale, with the mooring lines.'],
questions=[r'Which mode is resonant inside the tested range?',r'What added moment of inertia $A_{55}$ follows from the observed pitch peak? Compare it with your estimate before the runs.',r'Is the largest tension at the largest surge, or at the largest fairlead velocity?'],
pitfalls=[r'At $T=1$\,s there are 60 cells per $L$ and about 2 per $H$: check the damping along the tank, and do not go shorter on this mesh.',r'The outlet absorbs with \texttt{shallowWaterAbsorption}, which works best for long waves: check the gauges for reflection at the short periods.',r'Divide by the measured wave at the box position from the empty tank, not by the input $H/2$, and not by a gauge of the box run.',r'Use a whole number of periods in the statistics (\texttt{compareRuns.py} does it).'],
refs=['faltinsen','newman','wu'])

B[3] = dict(
title=r'Influence of the relaxation zone in a HOS-driven case',
short=(r'The length and the shape of the two relaxation zones, in \texttt{constant/waveProperties.input}.',
 r'Runs HOS-NWT first to make the wave, and feeds it into the CFD tank through the zones.',
 r'How long the zones must be so that the box result no longer depends on them.'),
week=[(r'The HOS wave and its spectrum.',
  r'Run HOS-NWT alone (\texttt{HOS/Allrun}, about 4 minutes). \texttt{waveStats.py HOS --spectrum} at $x_{HOS}=7$ and 11\,m: the wave period, its harmonics and the free second harmonic. Express each zone length in $L$ and $L(T/2)$.'),
 (r'What the box sends to the zones.',
  r'The box radiates and scatters waves of period $T$ and $T/2$: compute their lengths. The body is the Day 3 box; nothing to change.'),
 (r'The setup run checked against HOS.',
  r'Run the setup (zones of 1\,m). \texttt{waveStats.py} on the CFD case and on \texttt{HOS}: same wave at the same place ($x_{HOS}=x_{CFD}+9$\,m, $t_{HOS}=t_{CFD}+4$\,s)?'),
 (r'The zone matrix done.',
  r'Run zone05, zone15, zone20, zoneOut, exp15 (copy \texttt{HOS/Results} between cases). Differences to the longest zone, gauge by gauge.'),
 (r'Slides and animations.',
  r'Shortest and longest zone side by side; your recommended zone.')],
question=r'How long, and how sharp, must a relaxation zone be so that the body response no longer depends on it, when the incident wave comes from a nonlinear potential-flow tank (HOS-NWT)?',
why=r'A CFD domain is a small window in a much larger wave tank. The zones feed the wave in and remove what the body scatters. Too short zones reflect; too long zones waste cells and bring the forced wave close to the body.',
days=r'Day 1 (HOS-NWT and Grid2Grid, relaxation zones), Day 3 (moored box, \texttt{HOS\_FloatStepper/mooredBox}).',
theory=r'''HOS-NWT gives the wave $\chi_{HOS}$ (velocity and volume fraction) in the whole CFD domain. In a waves2Foam relaxation zone the CFD solution is blended with it in every time step:
\[ \chi\leftarrow w\,\chi+(1-w)\,\chi_{HOS},\qquad w(\sigma)=1-\frac{\exp(\sigma^{p})-1}{e-1}, \]
where $\sigma$ goes from 0 at the inner end of the zone to 1 at the boundary and $p$ is \texttt{exponent} (3.5 by default). Both zones relax towards the HOS wave, so they absorb only what differs from it: the waves scattered and radiated by the body. These carry the wave period and its harmonics, so the zone length is judged against both $L\approx4$\,m and $L(T/2)\approx1.5$\,m. The mapping is
\[ x_{HOS}=x_{CFD}+9\ \mathrm{m},\qquad t_{HOS}=t_{CFD}+4\ \mathrm{s}. \]''',
before=[r'Sketch the HOS tank, the CFD window and both zones on one axis.',r'Express each zone length of the matrix in wave lengths of $T$ and $T/2$.',r'Predict which signal is most sensitive to reflections.'],
change=[(r'constant/waveProperties.input', r'\texttt{startX}, \texttt{endX} of the \texttt{relaxationZone} in \texttt{inletCoeffs} and \texttt{outletCoeffs}. Shape: add \texttt{relaxationWeight Exponential; exponent 1.5;} to the zone.'),(r'HOS/input\_HOS-NWT.yml', r'The incident wave. Run \texttt{HOS/Allclean} after a change.'),(r'constant/waveProperties.input', r'\texttt{referencePosition}, \texttt{referenceTime}: where and when the CFD window sits in the HOS tank.')],
cmd=r'''cp -r setup zone20
cd zone20
sed -i -e 's/endX        (-1.5 0 0.5)/endX        (-0.5 0 0.5)/' \
       -e 's/startX      (1.5 0 -0.5)/startX      (0.5 0 -0.5)/' \
       constant/waveProperties.input
NP=4 ./Allrun          # runs HOS-NWT first (about 4 min)''',
matrix=(['Case','inlet [m]','outlet [m]','exponent','purpose'],
 [['zone05','0.5','0.5','3.5','too short?'],['setup','1.0','1.0','3.5','reference'],['zone15','1.5','1.5','3.5','converged?'],['zone20','2.0','2.0','3.5','up to the morphing band'],['zoneOut','1.0','2.0','3.5','asymmetric'],['exp15','1.0','1.0','1.5','smoother weight']]),
steps=[(2,r'Run HOS alone and plot \texttt{HOS/Results/probes.dat}.'),(1,r'Run the setup. Compare the CFD gauges with the HOS probes at the same place and time.'),(5,r'Run the zone matrix. Copy \texttt{HOS/Results} between cases to save time.'),(3,r'Differences to the longest zone, gauge by gauge and motion by motion.'),(2,r'Incident and reflected wave from two gauges (Goda and Suzuki), and the recommendation.'),(1,r'Presentation (5--6 slides).')],
deliver=[r'HOS against CFD elevation at two gauges.',r'Motion amplitudes against zone length.',r'RMS of $\eta_{CFD}-\eta_{HOS}$ along the tank, for each zone.',r'A recommended zone setting with its justification.',r'\textbf{Animations}, played in the presentation: the shortest and the longest zone side by side over the same window, with the zones marked: the waves the box sends towards the boundaries, and what comes back.'],
questions=[r'Why does the outlet zone not have to absorb the incident wave here?',r'Why is the HOS wave not identical at $x=7$ and $x=11$\,m (free second harmonic of the wavemaker)?',r'Is a difference to HOS at the body an error?'],
pitfalls=[r'A zone must end before the morphing band ($|x|<0.5$\,m): 2.0\,m is the maximum in this tank.',r'All \texttt{Tsoft} entries must stay 0. The run starts from the HOS field (\texttt{setWaveField}) at a time when the water at the box is still almost calm.',r'The HOS duration (32\,s) must exceed \texttt{referenceTime}+\texttt{endTime} (27\,s).',r'The wave differs a little from the Stokes II wave of Day 3, so compare only HOS cases with each other.'],
refs=['ducrozet','jacobsen','li'])

B[4] = dict(
title=r'Influence of mass and draft',
short=(r'Only the draft: \texttt{python3 setBox.py --draft 0.05}.',
 r'The script computes the new mass (the box weighs as much as the water it pushes away: $1000\times0.2\times0.2\times$ draft) and writes it, the centre of gravity, the inertia, the mesh and the mooring file. The box height stays 0.1316\,m, so a deeper box has less freeboard.',
 r'How a lighter or a heavier box moves and loads the mooring.'),
week=[(r'The Day 3 wave at the box.',
  r'One empty-tank run of the Day 3 wave for the whole group (the default of \texttt{EmptyTank}). \texttt{waveStats.py --spectrum}: measured $H$ and crest at the box. Compare the crest (about 0.07\,m) with the freeboard of each of your drafts.'),
 (r'Every box defined and checked.',
  r'Hydrostatic table by hand ($m$, $V$, $GM$, $T_3$, $T_5$, freeboard). Make each case with \texttt{setBox.py --draft} and compare the printed mass with yours. checkMesh of the lightest and the heaviest box.'),
 (r'Mooring consistent with the box.',
  r'Check that \texttt{setBox.py} wrote the new body mass and height into \texttt{Mooring/lines\_v2\_bodyC.txt}. Run the setup: mean $F_z$ = weight + mooring pull; compare with the reference table.'),
 (r'All drafts run.',
  r'Run d050, d065, d090, d105 and d050 fixed I. \texttt{compareRuns.py}: motions, forces and tensions against mass.'),
 (r'Slides and animations.',
  r'Lightest and heaviest box side by side: does water come on deck?')],
question=r'How do mass and the draft that comes with it change the motions, loads and mooring tensions of the box?',
why=r'Ballast is the easiest design change of a floater. It changes displacement, inertia, stability, natural periods, wave excitation and freeboard, all at the same time.',
days=r'Day 2 (floating body, added mass), Day 3 (moored box).',
theory=r'''At equilibrium $m=\rho A_{wp}d$ ($d$ is the draft). The waterplane stiffness $C_{33}=\rho gA_{wp}$ does not depend on $d$, but the mass does:
\[ T_3=2\pi\sqrt{\frac{\rho A_{wp}d+A_{33}}{\rho g A_{wp}}},\qquad GM=\frac{d}{2}+\frac{B^2}{12d}-KG,\qquad T_5=2\pi\sqrt{\frac{I_{55}+A_{55}}{\rho gVGM}} . \]
The excitation changes too, because the dynamic pressure on the keel falls as $\cosh k(h-d)/\cosh kh$ and the wetted sides grow with $d$. In \texttt{setBox.py} the centre of gravity stays 0.066\,m above the keel and the inertia scales with the mass. The box height stays 0.1316\,m, so the freeboard is $0.1316\,\mathrm{m}-d$: a deeper box has less freeboard and may take water on deck.''',
before=[r'Compute $m$, $V$, $GM$, $C_{55}$, $T_3$ and $T_5$ for each draft.',r'Which draft has the smallest $GM$?',r'What freeboard is left at each draft, compared with the crest (0.073\,m)?'],
change=[(r'setBox.py', r'The only thing you run. \texttt{--draft} sets the draft; \texttt{--iyy} keeps an inertia of your choice. It writes the three files below together: do not edit them by hand.'),(r'system/boxGeometry', r'Keel and deck level of the mesh (written by the script).'),(r'constant/massProperties', r'Mass, centre of gravity, inertia (written by the script).'),(r'Mooring/lines\_v2\_bodyC.txt', r'Body position and mass in MoorDyn (written by the script).')],
cmd=r'''cp -r setup d050
cd d050
python3 setBox.py --draft 0.05          # add --iyy 0.0167 to keep the inertia
NP=4 ./Allrun''',
matrix=(['Case','draft [m]','mass [kg]','GM [m]','freeboard [m]'],
 [['d050','0.050','2.00','0.026','0.082'],['d065','0.065','2.60','0.018','0.067'],['setup','0.0786','3.15','0.016','0.053'],['d090','0.090','3.61','0.016','0.042'],['d105','0.105','4.21','0.018','0.027'],['d050 fixed I','0.050','2.00','0.026','0.082']]),
matrix_note=r'''\textbf{d050 fixed I} has the draft and mass of d050 but the inertia of the setup box (\texttt{python3 setBox.py --draft 0.05 --iyy 0.0167}). Comparing it with d050 separates the effect of the mass from the effect of the inertia. Change one thing at a time. The listed cases are the minimum. Add a case where the result changes fastest.''',
steps=[(3,r'Hydrostatics and natural periods for all drafts.'),(1,r'Run the setup. Check that the mean $F_z$ over the last periods equals weight plus mooring pull.'),(4,r'Run the matrix.'),(3,r'Motions, loads and tensions against draft. Check the mean heave offset.'),(2,r'Separate the effects of mass, inertia and $GM$ with the fixed-inertia case.'),(1,r'Presentation (5--6 slides).')],
deliver=[r'Hydrostatic table.',r'Surge, heave and pitch amplitude against $m$.',r'Force per displaced weight and peak tension against $m$.',r'Pictures at the highest pitch for the lightest and heaviest box.',r'\textbf{Animations}, played in the presentation: the lightest and the heaviest box side by side, same window and colour scale, with the mooring lines. Show whether water comes on deck.'],
questions=[r'Why does heave react weakly to mass in this long wave?',r'Which changes pitch more: $GM$ or inertia?',r'Does the heavy box take water on deck? What does that do to its motion?'],
pitfalls=[r'A mass change without a draft change starts the box out of equilibrium.',r'The four lines pull the box down by about 3\,mm. That is physical.',r'Pitch at small $GM$ is sensitive: compare over at least five periods.'],
refs=['newman','faltinsen','wu'])

B[5] = dict(
title=r'Influence of the inertia values',
short=(r'Only the pitch inertia $I_{yy}$: the middle of the three numbers of \texttt{momentOfInertia} in \texttt{constant/dynamicMeshDict}.',
 r'Everything else stays as in the setup: same mass, draft, mesh and mooring.',
 r'How the spread of the mass inside the box changes pitch and mooring tension.'),
week=[(r'The Day 3 wave at the box.',
  r'The group empty-tank run of the Day 3 wave (shared with part A). \texttt{waveStats.py --spectrum}: the wave and its second harmonic at $T/2\approx1$\,s, the period you compare $T_5$ with.'),
 (r'Every inertia defined.',
  r'$T_5$ for each $I_{yy}$ (with $A_{55}=0$ and 0.004\,kgm$^2$) and the radius of gyration: which cases are physical? Make each case folder (middle number of \texttt{momentOfInertia}) and the $I_{xx}$ check.'),
 (r'Pitch, fairleads and lines.',
  r'Run the setup and check it against the reference table. Fairlead motion and tension of lines 1 and 3: which motions couple to pitch through the lines?'),
 (r'All inertias run.',
  r'Run I050, I075, I150, I200 and the $I_{xx}$ check. First and second pitch harmonic against $I_{yy}$ and against $T_5/T$.'),
 (r'Slides and animations.',
  r'Smallest and largest $I_{yy}$ side by side.')],
question=r'How much do the moment of inertia and the distribution of mass matter for a moored box of fixed mass and draft?',
why=r'Inertia is often the least certain number of a model test. A wrong value shifts the pitch resonance, changes the fairlead motion and so the tension, with no visible error at rest.',
days=r'Day 2 (rigid-body solvers), Day 3 (moored box).',
theory=r'''Only pitch is free in rotation in this 2D case, so only $I_{yy}$ is used. For a uniform box $I_{yy}=m(B^2+D^2)/12=0.0150$\,kgm$^2$. The model has 0.0167\,kgm$^2$. The equation of pitch is
\[ (I_{55}+A_{55})\ddot\theta+B_{55}\dot\theta+C_{55}\theta=M_{wave}+M_{moor},\qquad T_5=2\pi\sqrt{\frac{I_{55}+A_{55}}{C_{55}}} . \]
With $C_{55}=0.48$\,Nm/rad, $T_5$ can be moved from near $T/2\approx1$\,s (second harmonic of the wave) to near $T\approx2$\,s. All mass at the corners gives the physical upper limit, $I_{yy}\approx0.045$\,kgm$^2$.''',
before=[r'Compute $T_5$ for every case with $A_{55}=0$ and with $A_{55}=0.004$\,kgm$^2$.',r'Predict for which case the first, and for which the second pitch harmonic is largest.',r'Compute the radius of gyration of each case. Is it physical?'],
change=[(r'constant/dynamicMeshDict', r'\texttt{momentOfInertia (Ixx Iyy Izz)}: the inertia about $x$, $y$ and $z$. Change only the middle number, $I_{yy}$ (pitch).')],
cmd=r'''cp -r setup I050
cd I050
sed -i 's/(0.015 0.0167 0.021)/(0.015 0.00835 0.021)/' constant/dynamicMeshDict
NP=4 ./Allrun''',
matrix=(['Case',r'$I_{yy}$ [kgm$^2$]','ratio','radius [m]',''],
 [['I050','0.00835','0.5','0.052',''],['I075','0.0125','0.75','0.063',''],['setup','0.0167','1.0','0.073',''],['I150','0.0250','1.5','0.089',''],['I200','0.0334','2.0','0.103',''],['Ixx check','0.0167','1.0','','']]),
matrix_note=r'''\textbf{Ixx check:} keep $I_{yy}$ and double the \emph{first} number, $I_{xx}$. Nothing should change, because the box cannot roll in this 2D case: the run checks that you change the right number. Change one thing at a time. The listed cases are the minimum. Add a case where the result changes fastest.

\textbf{Extension:} move the centre of gravity (\texttt{centreOfMass} in \texttt{constant/dynamicMeshDict}). Then also change Z0 of the body and the body-frame fairlead heights in the MoorDyn file.''',
steps=[(2,r'Uniform-box inertia, limits and natural periods.'),(1,r'Run the setup and confirm which constraints act on the body.'),(5,r'Run the matrix, including the $I_{xx}$ check.'),(3,r'First and second pitch harmonic, phase and fairlead motion.'),(2,r'Fit a one-degree-of-freedom model to the results.'),(1,r'Presentation (5--6 slides).')],
deliver=[r'Pitch harmonics against $I_{yy}$ and against $T_5/T$.',r'Surge and heave against $I_{yy}$ (coupling).',r'Tension of lines 1 and 3 against $I_{yy}$.',r'Estimated uncertainty of pitch for a 10\,\% error in inertia.',r'\textbf{Animations}, played in the presentation: the smallest and the largest $I_{yy}$ side by side, same window, with the mooring lines, so that the change of pitch and of fairlead motion can be seen.'],
questions=[r'Why can a larger inertia give a larger pitch?',r'Which motions are coupled to pitch, and through what?',r'Does a change of $I_{xx}$ change anything? Why?'],
pitfalls=[r'Very small inertia with a partitioned coupling can be unstable (added-mass instability). \texttt{accelerationRelaxation} is 0.4.',r'Judge pitch by harmonics, because (max$-$min)/2 hides the change of shape.',r'Values above 0.045\,kgm$^2$ are impossible for this box.'],
refs=['newman','faltinsen','wu'])

B[6] = dict(
title=r'Taut and catenary mooring',
short=(r'The mooring system: \texttt{MOORING=taut ./Allrun} uses \texttt{Mooring/moorings.taut}. For your own lines, copy a file and change length, stiffness (EA) or mass per metre.',
 r'MoorDyn computes the lines; the box and the wave stay as on Day 3.',
 r'Offsets and line tensions of a slack catenary against a taut mooring.'),
week=[(r'The Day 3 wave at the box.',
  r'Empty tank with the Day 3 wave (the default of \texttt{EmptyTank}). \texttt{waveStats.py --spectrum}: measured $H$, period and harmonics at the box.'),
 (r'What the lines must hold.',
  r'The box is the Day 3 box. Its heave stiffness ($C_{33}=392$\,N/m) and how far a taut pretension would pull it down.'),
 (r'Both mooring systems designed.',
  r'Static analysis of catenary and taut by hand (length, pretension, angle, stiffness, surge period). Write your own \texttt{Mooring/moorings.<name>} files; check \texttt{dtM}. Run catenary and taut and look at the lines (\texttt{mooringToParaview.py}).'),
 (r'All variants run.',
  r'Run cat short, taut soft, taut high, taut low and your own lines. Tension at fairlead and anchor, offsets, slack events.'),
 (r'Slides and animations.',
  r'Catenary and taut side by side with the lines; your choice of system.')],
question=r'What changes in motion and line load when the slack chain catenary is replaced by pre-tensioned taut tethers?',
why=r'A catenary restores by lifting weight from the seabed, a taut line by stretching. Taut systems save seabed area, limit offsets and add vertical load, but they can go slack and snap.',
days=r'Day 3 (MoorDyn input, line output, moored box).',
theory=r'''The anchor-to-fairlead distance is $D\approx1.39$\,m.
\begin{itemize}[nosep]
\item \textbf{Catenary:} $L_0=1.455\,\mathrm{m}>D$. With submerged weight $w=(m_l-\rho\pi d^2/4)g\approx0.49$\,N/m the tension is geometric: $T=T_h+wz$.
\item \textbf{Taut:} $L_0=1.15\,\mathrm{m}<D$, nearly neutral tether. The tension is elastic: $T_0=EA(D-L_0)/L_0$.
\end{itemize}
The horizontal stiffness of the taut system is the sum over lines of $(EA/L_0)\cos^2\alpha+(T_0/D)\sin^2\alpha$ ($\alpha$: angle between line and $x$). A line goes slack when the fairlead motion along the line exceeds $D-L_0$. The wave is the Day 3 wave.''',
before=[r'Compute $D$, the strain and the pretension of the taut line.',r'Compute the surge stiffness and surge period of the taut system.',r'Estimate how far the vertical pretension pushes the box down ($C_{33}=392$\,N/m).'],
change=[(r'Mooring/moorings.catenary', r'Day 3 system.'),(r'Mooring/moorings.taut', r'Taut system: columns \texttt{Mass/m}, \texttt{EA} and \texttt{UnstrLen}.'),(r'Allrun', r'\texttt{MOORING=name} selects the file \texttt{Mooring/moorings.name}. Add your own files.')],
cmd=r'''cp -r setup taut
cd taut
NP=4 MOORING=taut ./Allrun
python3 ../../../Tools/mooringToParaview.py''',
matrix=(['Case','$L_0$ [m]','EA [N]','mass/m [kg/m]','type'],
 [['setup','1.455','29','0.0607','catenary'],['cat short','1.430','29','0.0607','tighter catenary'],['taut','1.150','10','0.015','taut'],['taut soft','1.000','5','0.015','same D, softer'],['taut high','1.050','10','0.015','higher pretension'],['taut low','1.200','10','0.015','close to slack']]),
steps=[(2,r'Static analysis of both systems by hand.'),(1,r'Run catenary and taut. Look at the lines in ParaView.'),(5,r'Run the variants.'),(3,r'Tension time series, spectra, offsets and tension against fairlead position.'),(2,r'Select a system for a 3\,N breaking load and a 0.15\,m offset limit.'),(1,r'Presentation (5--6 slides).')],
deliver=[r'Static table: pretension, angle, stiffness.',r'Motions of all systems.',r'Maximum, mean and minimum tension at fairlead and anchor.',r'Line shapes at maximum positive and negative surge.',r'\textbf{Animations}, played in the presentation: catenary and taut system side by side over the same periods, with the lines from \texttt{mooringToParaview.py}: the catenary lifting from the seabed, and the taut line closest to slack.'],
questions=[r'Why is the tension of the catenary so non-sinusoidal?',r'Where does each system get its damping from?',r'Which system is more sensitive to a 1\,\% error of line length?'],
pitfalls=[r'A light line with high EA that goes slack stops MoorDyn (a taut line with EA 29\,N, $L_0$ 1.32\,m crashed at 2.4\,s in the tests). With EA 10\,N, $L_0=1.25$\,m also crashes at \texttt{dtM} 1e-4 and needs 2e-5. Keep the pretension above the dynamic amplitude, or reduce \texttt{dtM}.',r'\texttt{dtM} must stay below (segment length)$/\sqrt{EA/m_l}$.',r'Outputs are \texttt{FAIRTEN} and \texttt{ANCHTEN} in \texttt{Mooring/lines\_v2\_bodyC.out}.'],
refs=['hall','wu','faltinsen'])

B[7] = dict(
title=r'Focused wave slamming',
short=(r'The height and the focus point of the wave group: \texttt{Tools/makeFocusedWaveHOS.py} in \texttt{HOS/}.',
 r'HOS-NWT computes the wave group, the CFD tank takes it through relaxation zones, and the load on each face of the box is written.',
 r'The peak load and the impulse of a near-extreme wave event.'),
week=[(r'The focused wave group, without CFD.',
  r'For $A=0.05$, 0.065 and 0.08\,m: \texttt{makeFocusedWaveHOS.py}, then \texttt{HOS/Allrun} (minutes). \texttt{waveStats.py HOS --spectrum}: true focus position, time and crest against the linear focus ($x=9$\,m, $t=25$\,s); the spectrum of the group.'),
 (r'What the box will meet.',
  r'The box is the Day 3 box. Crest against freeboard (0.053\,m) and draft; crest velocity and $\rho V^2/2$ for each $A$.'),
 (r'The event with the mooring.',
  r'Run the setup ($A=0.08$\,m) and make a ParaView animation of the event with the lines. Tension at the moment of the largest load.'),
 (r'All events run.',
  r'Run A005, A0065, early, late and dt. Peak, rise time and impulse on each face (\texttt{compareRuns.py --start --end}).'),
 (r'Slides and animations.',
  r'The event, slowed down, with the pressure on the box.')],
question=r'What loads does a focused, near-extreme wave group put on the moored box, and how do amplitude and focus point control the impact?',
why=r'Design loads often come from one wave event in a three-hour storm. A focused group reproduces such an event in seconds. Impacts are short and local, and they test mesh, time step and post-processing.',
days=r'Day 1 (focused waves, HOS-NWT), Day 2 (box in a focused wave), Day 3 (mooring).',
theory=r'''The NewWave group has components proportional to the spectrum, all in phase at $(x_f,t_f)$:
\[ \eta(x,t)=\sum_n a_n\cos\!\left[\omega_n(t-t_f)-k_n(x-x_f)\right],\qquad a_n=A\,\frac{S(f_n)}{\sum_mS(f_m)} . \]
Here $A=0.08$\,m, $T_p=1.6$\,s, with the linear focus at HOS $x=9$\,m (the box) and $t=25$\,s (CFD $t=10$\,s). Nonlinearity moves the real focus. An impact has a peak pressure of order $C_p\tfrac12\rho V^2$ and an impulse $J=\int(F-F_{qs})\,\mathrm{d}t$, where $F_{qs}$ is the slowly varying load. The impulse converges much sooner than the peak.''',
before=[r'Compute the crest velocity and the pressure $\rho V^2/2$ for $A=0.08$\,m.',r'Compare the expected crest with the 0.053\,m freeboard and the 0.079\,m draft.',r'Compute the group velocity at 0.35 and 1.2\,Hz: which components leave first?'],
change=[(r'HOS/focusedWave.cfg, .dat', r'Written by \texttt{Tools/makeFocusedWaveHOS.py}. Then run \texttt{HOS/Allclean}.'),(r'system/controlDict', r'\texttt{maxDeltaT} (0.002\,s). Loads are written for the patches boxFront, boxBack, boxBottom and boxDeck.'),(r'constant/waveProperties.input', r'\texttt{referenceTime}: shift between HOS and CFD time (15\,s).')],
cmd=r'''cp -r setup A005
cd A005/HOS
python3 ../../../../Tools/makeFocusedWaveHOS.py --A 0.05 --Tp 1.6 \
        --fmin 0.35 --fmax 1.2 --xf 9 --tf 25
./Allclean && cd ..
NP=4 ./Allrun''',
matrix=(['Case','$A$ [m]','$x_f$ HOS [m]','max dt [s]','purpose'],
 [['A005','0.05','9.0','0.002','mild'],['setup','0.08','9.0','0.002','reference'],['A0065','0.065','9.0','0.002','intermediate'],['early','0.08','8.5','0.002','focus before box'],['late','0.08','9.5','0.002','focus behind box'],['dt','0.08','9.0','0.001','time resolution']]),
steps=[(2,r'Run HOS, find the true focus position, time and height.'),(1,r'Run the setup and make a ParaView animation of the event.'),(5,r'Run the matrix.'),(3,r'Peak, rise time and impulse on each face. Tension and motion maxima.'),(2,r'Repeat the worst case on the fine mesh or with the smaller time step.'),(1,r'Presentation (5--6 slides).')],
deliver=[r'Wave at the box, load per face and tension on one time axis.',r'Frames before, at and after the largest load.',r'Peak and impulse against $A$ and $x_f$.',r'A statement on the numerical uncertainty of the peak.',r'\textbf{Animations}, played in the presentation: the focused event at the box from about 1\,s before to 1\,s after the largest load, slowed down, with the pressure on the box. Set \texttt{writeInterval 0.02} so that the impact does not fall between two frames (2D: little disk).'],
questions=[r'Is the largest load a true impact or a fast hydrostatic load? Use the rise time.',r'Does the largest tension occur at the largest force?',r'Why is the worst focus point not necessarily the box position?'],
pitfalls=[r'Do not go above $A=0.08$\,m without checks: at $A=0.11$\,m HOS-NWT fails (the group breaks).',r'A floating box rides on the group, so its front load may rise slowly (quasi-static). Use the rise time to say whether any of your cases is a true impact.',r'Peaks of a single cell do not converge: report averages and impulses too.',r'The pressure \texttt{p} contains the hydrostatic part.',r'Air is incompressible here, so air cushioning is not modelled.',r'Give \texttt{--start} and \texttt{--end} to \texttt{compareRuns.py}. Period averages mean nothing for a transient.'],
refs=['tromans','ducrozet','faltinsen'])

B[8] = dict(
title=r'Green water loading and its influence',
short=(r'The freeboard (\texttt{python3 setBox.py --height ...}) and the wave ($H$, $T$).',
 r'The script keeps draft, mass and inertia; the deck force and the wetted part of the deck are written.',
 r'When water comes on deck, how large the deck load is, and what it does to the motion.'),
week=[(r'The steep waves at the box.',
  r'Empty tank for $H=0.10$\,m, $T=1.0$\,s; $H=0.06$\,m, $T=1.0$\,s; $H=0.10$\,m, $T=1.4$\,s. \texttt{waveStats.py --spectrum}: this steep wave is damped on the mesh, so note the measured $H$ and crest at the box. Compare the crest with the freeboards 0.020--0.053\,m.'),
 (r'Every freeboard defined.',
  r'Make each case with \texttt{setBox.py --height}. Relative-motion estimate by hand; weight of 1\,cm of water on the deck.'),
 (r'Overtopping and the lines.',
  r'Run the setup (freeboard 0.020\,m). Find the overtopping events in ParaView and the tension at those moments.'),
 (r'All cases run.',
  r'Run fb030, fb040, fb053, H006 and T140. Deck force, wetted fraction, number of events against freeboard.'),
 (r'Slides and animations.',
  r'One overtopping event from the first water on deck until the deck is dry.')],
question=r'When does water come onto the deck, how large is the load, and how does it feed back on the motions and the mooring?',
why=r'Green water damages equipment and can change the motion of a small floater, because the water on deck is extra mass high above the centre of gravity. It depends on relative motion and not on wave height alone.',
days=r'Day 1 (waves), Day 2 (floating box), Day 3 (mooring).',
theory=r'''Water reaches the deck when the relative elevation at the edge exceeds the freeboard $f_b$:
\[ \eta_r(x_e,t)=\eta(x_e,t)-\left[z(t)-(x_e-x_g)\,\theta(t)\right]>f_b . \]
The flow on deck starts like a dam break, with front speed up to $2\sqrt{g\eta_0}$, where $\eta_0=\eta_r-f_b$. The vertical deck load is first hydrostatic, $\rho g h_wA$, plus a part from the deck acceleration, $\rho h_wA\ddot z$. A small box rides on a long wave and stays almost dry. The setup therefore has a short, steep wave, $H=0.10$\,m, $T=1.0$\,s ($H/L=0.066$, between the heave and pitch periods), and the freeboard reduced from 0.053 to 0.020\,m.''',
before=[r'Compute the undisturbed crest and compare it with both freeboards.',r'How much does 1\,cm of water on the full deck weigh, compared with the box?',r'Predict which edge is overtopped first.'],
change=[(r'setBox.py', r'\texttt{--height}: freeboard = height $-$ draft, with draft, mass and inertia kept.'),(r'constant/waveProperties', r'\texttt{waveHeight}, \texttt{wavePeriod}.'),(r'system/controlDict', r'Outputs: \texttt{force\_boxDeck}, \texttt{areaAverage\_boxDeck} (pressure and wetted fraction).')],
cmd=r'''cp -r setup fb053
cd fb053
python3 setBox.py --height 0.1316        # freeboard 0.053 m
NP=4 ./Allrun''',
matrix=(['Case','freeboard [m]','height [m]','$H$ [m]','$T$ [s]'],
 [['setup','0.020','0.0986','0.10','1.0'],['fb030','0.030','0.1086','0.10','1.0'],['fb040','0.040','0.1186','0.10','1.0'],['fb053','0.053','0.1316','0.10','1.0'],['H006','0.020','0.0986','0.06','1.0'],['T140','0.020','0.0986','0.10','1.4']]),
steps=[(2,r'Relative-motion estimate by hand.'),(1,r'Run the setup and find the overtopping events in ParaView.'),(5,r'Run the matrix.'),(3,r'Number, duration and load of events. Relative elevation at both edges.'),(2,r'Feedback: compare motions and tensions with and without water on deck.'),(1,r'Presentation (5--6 slides).')],
deliver=[r'Wetted fraction and deck force in time.',r'Frames of one event.',r'Deck load and number of events against freeboard.',r'Change of pitch, heave and tension caused by green water.',r'\textbf{Animations}, played in the presentation: one overtopping event from the first water on deck until the deck is dry again, for the setup and for the highest freeboard, same window and colour scale.'],
questions=[r'Is the deck load explained by the weight of the water?',r'Does green water raise or damp the pitch? Why?',r'Which freeboard would you choose for this sea?'],
pitfalls=[r'A film thinner than a cell (0.025\,m) is smeared: check with \texttt{MESH=fine}.',r'Deck force is negative when it points down.',r'At $H/L=0.066$ the Stokes II wave is approximate and is damped on this mesh: report the measured wave height at the box.',r'This is 2D: in reality water also runs off at the sides.'],
refs=['greco','faltinsen','roenby'])

B[9] = dict(
title=r'Influence of the turbulence model',
short=(r'The turbulence model: \texttt{TURB=laminar ./Allrun} (or kOmegaSST, kEpsilon), and the turbulence level in \texttt{0.orig}.',
 r'Allrun picks the model file; nothing else changes.',
 r'Whether a turbulence model makes the result better, or only damps waves and motion.'),
week=[(r'Wave damping along the tank.',
  r'Empty tank (laminar) with the Day 3 wave: \texttt{waveStats.py} at all gauges from $x=-2$ to 2\,m. Which $\nu_e$ would damp the wave by 5\,\% over 5\,m? Read Larsen and Fuhrman (2018).'),
 (r'The flow at the box.',
  r'$U_m$ at the keel, $KC$, $Re$, and $y^+$ of the first cell at the box.'),
 (r'Laminar against kOmegaSST.',
  r'Run the setup (kOmegaSST) and \texttt{TURB=laminar}. Watch \texttt{nut/nu} grow in ParaView; compare motions and tensions.'),
 (r'All models run.',
  r'Run kEps, SST low and SST high; SST fine runs for hours, so start it on the evening of Day 3. $\nu_t$ in time and space; the wave along the tank.'),
 (r'Slides and animations.',
  r'$\nu_t/\nu$ for two models next to the laminar free surface.')],
question=r'Does a RANS model improve the simulation of the moored box, or does it mainly add false damping to waves and motions?',
why=r'Standard two-equation models are unstable under waves and create eddy viscosity in nearly potential flow. Separation at the box corners, on the other hand, is real. A CFD user must know which effect is being bought.',
days=r'Day 1 (wave damping), Day 3 (moored box).',
theory=r'''A RANS model adds $\nu_t$ to $\nu$. The production in the standard models is $P_k=\nu_tS^2$. A potential wave has strain but no rotation, so $k$ grows exponentially beneath it (Larsen and Fuhrman, 2018). The decay of a wave by a uniform viscosity is
\[ a(x)=a_0\exp\!\left(-\frac{2\nu_ek^2}{c_g}\,x\right). \]
The Keulegan--Carpenter number $KC=U_mT/B$ indicates whether separation matters. The Reynolds number of the model is about $Re=U_mB/\nu\sim4\times10^4$.''',
before=[r'Compute $U_m$ at the keel, $KC$ and $Re$.',r'Which $\nu_e$ would damp the wave by 5\,\% over 5\,m? Compare it with $\nu$.',r'Compute the size of the first cell in $y^+$ at the box.'],
change=[(r'constant/turbulenceProperties.*', r'\texttt{TURB=name} selects the file. Add your own models.'),(r'0.orig/k, omega, epsilon, nut', r'Initial and boundary values (turbulence level).'),(r'system/fvSchemes', r'Convection of the turbulence fields (upwind in the setup).')],
cmd=r'''cp -r setup laminar
cd laminar
NP=4 TURB=laminar ./Allrun''',
matrix=(['Case','model','$k_0$','$\omega_0$','purpose'],
 [['laminar','laminar','--','--','reference'],['setup','kOmegaSST',r'$10^{-5}$','10','standard'],['kEps','kEpsilon',r'$10^{-5}$','--','standard'],['SST low','kOmegaSST',r'$10^{-7}$','10','inflow level'],['SST high','kOmegaSST',r'$10^{-4}$','10','inflow level'],['SST fine','kOmegaSST',r'$10^{-5}$','10','MESH=fine']]),
steps=[(2,r'Reading: Larsen and Fuhrman (2018). Hand estimates.'),(1,r'Run the setup and watch \texttt{nut/nu} grow in ParaView.'),(5,r'Run the matrix.'),(3,r'Wave height along the tank, motions, tensions and $\nu_t$ in time.'),(2,r'Decide where turbulence is physical in this case.'),(1,r'Presentation (5--6 slides).')],
deliver=[r'Field of $\nu_t/\nu$ for two models at the same phase.',r'Maximum or mean $\nu_t/\nu$ against time.',r'Motions, tensions and gauges against the laminar run.',r'Split of the box force into pressure and viscous parts.',r'\textbf{Animations}, played in the presentation: $\nu_t/\nu$ over 2--3 periods for kOmegaSST and kEpsilon, same logarithmic colour scale, next to the laminar free surface: where does the eddy viscosity grow?'],
questions=[r'Is the turbulence at the box, or under the waves and in the air?',r'Do the results converge to a periodic state with each model?',r'Which model would you use for this case, and for a full-scale heave plate?'],
pitfalls=[r'The models act everywhere: under the waves, in the air and at the generating and absorbing boundaries, not only at the box.',r'Wall functions need $y^+>30$: check it.',r'Keep the \texttt{smoothSolver} for k, omega and epsilon.',r'After \texttt{TURB=laminar} the turbulence fields in the folder are unused.'],
refs=['larsen','devolder','li'])

B[10] = dict(
title=r'Influence of body shape at the same mass',
short=(r'The body: \texttt{SHAPE=box ./Allrun} (or cylinder, the default), and the wave period. Both bodies are 2D.',
 r'Mesh, mass and fairleads of each body are ready. Both bodies have the same mass.',
 r'How the shape alone changes motions, forces and tensions, and whether that depends on the wave.'),
week=[(r'Both waves at the box.',
  r'Empty tank with the Day 3 wave and with $H=0.06$\,m, $T=1.4$\,s. \texttt{waveStats.py --spectrum}: measured $H$ at the box for each.'),
 (r'Both bodies defined and meshed.',
  r'Displacement, waterplane, $GM$ and $A_{33}$ of box and cylinder; heave periods. Build both meshes (\texttt{blockMesh} with \texttt{shapes/<shape>/blockMeshDict}) and look at them with checkMesh and \texttt{Tools/plotSection.py}.'),
 (r'Fairleads on each surface.',
  r'Check the fairlead positions in \texttt{shapes/<shape>/lines\_v2\_bodyC.txt}. Run the setup (cylinder) and check it against the reference table.'),
 (r'All cases run.',
  r'Run box, cylT140 and boxT140 (cylFine overnight if you chose it). Motions, forces and tensions of both bodies in both waves.'),
 (r'Slides and animations.',
  r'Box and cylinder side by side in the same wave.')],
question=r'How do a box and a horizontal cylinder (a circle in 2D) of the same mass respond to the same wave with the same mooring?',
why=r'Equal mass does not mean equal dynamics. Shape sets waterplane, added mass, radiation damping, excitation and the pitch moment from pressure.',
days=r'Day 2 (floating body and meshes), Day 3 (mooring).',
theory=r'''Both bodies are 2D, 0.2\,m across the tank, weigh 3.148\,kg and float at their design waterline:
\begin{itemize}[nosep]
\item box $0.2\times0.2$\,m, draft 0.0786\,m: $A_{wp}=0.040$\,m$^2$;
\item cylinder $D=0.2$\,m (a circle in the 2D plane), half submerged, $\rho\pi R^2l/2=3.14$\,kg: $A_{wp}=0.040$\,m$^2$.
\end{itemize}
So $C_{33}=\rho gA_{wp}$ is almost the same and the differences come from hydrodynamics. Pressure on a circle points at its centre and gives no moment about it. The meshes are body-fitted blockMesh grids. The O-grid around the circle is explained in \texttt{makeBodyMesh.py}.''',
before=[r'Check the two displacements and waterplanes.',r'Compute $GM$ for each body ($KG$ follows from a centre of gravity at $z=-0.0126$\,m).',r'Look up $A_{33}$ of a half-submerged circle and of a rectangle, and predict the heave periods.'],
change=[(r'Allrun', r'\texttt{SHAPE=box | cylinder} (both 2D).'),(r'shapes/$<$shape$>$/', r'blockMeshDict, mass properties and fairleads of each body.'),(r'constant/waveProperties', r'\texttt{wavePeriod} and \texttt{waveHeight} for the second wave.'),(r'makeBodyMesh.py', r'\texttt{--dx}: a finer mesh, \texttt{--out shapes/cylinder/blockMeshDict}.')],
cmd=r'''cp -r setup box
cd box
SHAPE=box NP=4 ./Allrun''',
matrix=(['Case','body','wave','cells'],
 [['setup','cylinder',r'$H=0.1195$\,m, $T=1.993$\,s (Day 3)','4200'],['box','box',r'$H=0.1195$\,m, $T=1.993$\,s (Day 3)','3800'],['cylT140','cylinder',r'$H=0.06$\,m, $T=1.4$\,s','4200'],['boxT140','box',r'$H=0.06$\,m, $T=1.4$\,s','3800'],['cylFine (optional)','cylinder, \\texttt{--dx 0.0125}',r'Day 3','about 16900']]),
matrix_note=r'''The second wave ($T=1.4$\,s, close to the pitch resonance of the box) shows whether the difference between the shapes depends on the wave. cylFine is a mesh check of the circle: with four times the cells it runs for hours on 4 cores, so start it in the evening or leave it out. Change one thing at a time.''',
steps=[(2,r'Hydrostatics of the bodies. Read the mesh script.'),(1,r'Build and inspect both meshes with checkMesh and ParaView.'),(5,r'Run cylinder and box in the Day 3 wave, then in the second wave.'),(3,r'Compare cylinder with box in each wave.'),(2,r'Explain the differences with added mass, damping and moment.'),(1,r'Presentation (5--6 slides).')],
deliver=[r'Picture and mesh quality of each body.',r'Motions, forces and tensions of both bodies in both waves.',r'Wave gauges behind each body (scattering).',r'How the difference between the shapes changes with the wave period.',r'\textbf{Animations}, played in the presentation: box and cylinder side by side in the same wave, same window and colour scale, with the mooring lines.'],
questions=[r'Which body moves more, and does the answer change with the wave period? Why?',r'What turns the cylinder, if pressure gives no moment about its centre?',r'Which body radiates the largest waves?'],
pitfalls=[r'The fairleads differ, because they must lie on each surface.',r'The centre of gravity is below the centre of the circle, so surge and pitch couple.',r'After a change of the wave, check the measured wave height at $x=-1$\,m: compare the bodies in the same measured wave.'],
refs=['newman','faltinsen','roenby'])

B[11] = dict(
title=r'Influence of the Courant number',
short=(r'The Courant number: \texttt{maxCo} and \texttt{maxAlphaCo} in \texttt{system/controlDict}.',
 r'The time step adapts itself to keep the Courant number below your limit.',
 r'How small the time step must be, and what it costs in run time.'),
week=[(r'Courant number and the wave.',
  r'Empty tank with \texttt{maxCo}/\texttt{maxAlphaCo} 1.0, 0.5, 0.25 and 0.125 (minutes each). \texttt{waveStats.py}: wave height at the box against $Co$; $\Delta t$ from the log.'),
 (r'Time step by hand.',
  r'$\Delta t$ from the crest velocity and from an air velocity of 6\,m/s; steps per period; predicted run time of each case.'),
 (r'The setup run understood.',
  r'Run the setup. Plot $\Delta t$ and both Courant numbers from the log: where in the domain is the limit reached?'),
 (r'All runs done.',
  r'Run Co100, Co025, Co0125, split and fixed (same number of cores for all). Observed order, extrapolated values, cost against error.'),
 (r'Slides and animations.',
  r'Cheapest and reference run side by side near the box.')],
question=r'How small must the time step be for waves, body motion and mooring tension, and what does that cost?',
why=r'The time step is the most common compromise in CFD. With first-order time integration, an interface method and a loosely coupled body, a stable run can still be a wrong run.',
days=r'Day 1 (Courant number and wave damping), Day 2 (body coupling).',
theory=r'''The adaptive step keeps
\[ Co=\frac{\Delta t}{2V}\sum_f|\phi_f|\le Co_{max} \]
both in all cells (\texttt{maxCo}) and at the interface (\texttt{maxAlphaCo}). Euler integration has an error proportional to $\Delta t$. For three runs with a refinement ratio $r$,
\[ p=\frac{\ln\left|\dfrac{f_3-f_2}{f_2-f_1}\right|}{\ln r},\qquad f_0\approx f_1+\frac{f_1-f_2}{r^{p}-1} \]
with $f_1$ the finest. The limiting velocity is often in the air and not in the water.''',
before=[r'Estimate $\Delta t$ from the crest velocity, and from an air velocity of 6\,m/s, at $Co=0.5$.',r'How many steps per wave period is each of these?',r'Predict the run time ratios.'],
change=[(r'system/controlDict', r'\texttt{maxCo}, \texttt{maxAlphaCo}, \texttt{maxDeltaT}. For a fixed step: \texttt{adjustTimeStep no} and \texttt{deltaT}.'),(r'system/fvSolution', r'Extension: \texttt{nOuterCorrectors}, \texttt{nCorrectors}.'),(r'constant/dynamicMeshDict', r'Extension: \texttt{accelerationRelaxation}.')],
cmd=r'''cp -r setup Co025
cd Co025
sed -i -e 's/^maxCo .*/maxCo           0.25;/' \
       -e 's/^maxAlphaCo .*/maxAlphaCo      0.25;/' system/controlDict
NP=4 ./Allrun''',
matrix=(['Case','maxCo','maxAlphaCo','dt','purpose'],
 [['Co100','1.0','1.0','adaptive','cheap'],['setup','0.5','0.5','adaptive','course value'],['Co025','0.25','0.25','adaptive','accurate'],['Co0125','0.125','0.125','adaptive','reference'],['split','1.0','0.25','adaptive','interface only'],['fixed','--','--','0.001 fixed','no step changes']]),
steps=[(1,r'Estimates by hand.'),(2,r'Run the setup and plot $\Delta t$ and both Courant numbers from the log.'),(5,r'Run the matrix, from cheap to expensive.'),(3,r'Observed order and extrapolated value for each quantity.'),(2,r'Cost against error, and find what limits the step.'),(1,r'Presentation (5--6 slides).')],
deliver=[r'$\Delta t(t)$ and Courant numbers of each run.',r'Amplitudes and peak tension against $Co$.',r'Observed order and time-step uncertainty.',r'Error against CPU time, with a recommendation.',r'\textbf{Animations}, played in the presentation: the cheapest and the reference run side by side near the box, same window: the interface and the velocity in the air.'],
questions=[r'Where in the domain is the Courant limit reached?',r'Which quantity converges last?',r'Why can a lower $Co$ increase spurious air velocities?'],
pitfalls=[r'The step uses the previous Courant number, so the logged maximum overshoots the limit.',r'Use the same window for all runs.',r'Use the same number of cores for timing.'],
refs=['roenby','larsen19','celik'])

B[12] = dict(
title=r'Influence of mesh refinement',
short=(r'The mesh: \texttt{MESH=fine ./Allrun} (or coarse, medium). Each level halves the cell size.',
 r'Builds the mesh from \texttt{system/meshSize.<name>}; nothing else changes.',
 r'The numerical uncertainty of every result.'),
week=[(r'Mesh and the wave alone.',
  r'Empty tank with \texttt{MESH=coarse}, medium and fine. \texttt{waveStats.py --spectrum}: does the wave at the box converge? Cells per $L$ and per $H$ of each mesh.'),
 (r'Meshes at the box.',
  r'Cells per draft for each level; checkMesh of all three meshes with the box and \texttt{Tools/plotSection.py} at the box. Estimate the fine run time.'),
 (r'Coarse and medium run, fine started.',
  r'Run coarse and medium. Start fine in the evening: about 2--3 hours on 4 cores.'),
 (r'All levels run, GCI.',
  r'Run your own level and ``fine, fixed dt (start it early). Order $p$ and GCI for each quantity.'),
 (r'Slides and animations.',
  r'Coarse, medium and fine side by side at the box.')],
question=r'Is the moored-box solution mesh independent, and what is the numerical uncertainty of each result?',
why=r'A comparison with experiment means little without the discretisation error. A grid study is the first thing a reviewer asks for, and it is rarely monotonic for moving bodies in waves.',
days=r'Day 1 (cells per wave), Day 3 (moored box).',
theory=r'''Three meshes with a ratio $r=2$ are supplied. With $f_1$ the fine result,
\[ p=\frac{\ln\left|(f_3-f_2)/(f_2-f_1)\right|}{\ln r},\qquad GCI_{21}=1.25\,\frac{\left|(f_1-f_2)/f_1\right|}{r^{p}-1} . \]
This is valid only for monotonic convergence, $0<(f_2-f_1)/(f_3-f_2)<1$. At a fixed $Co$ the time step also halves, so the cost in 2D grows as about $r^3$ per level.''',
before=[r'Compute cells per $L$, per $H$ and per draft for each mesh.',r'Estimate the fine run time from the medium one.',r'Predict which quantity is least converged.'],
change=[(r'system/meshSize.*', r'Cell numbers. \texttt{MESH=name} selects the file. You can add a level such as \texttt{meshSize.mediumFine}.')],
cmd=r'''cp -r setup fine
cd fine
NP=4 MESH=fine ./Allrun''',
matrix=(['Case','dx [m]','cells','cells per $H$'],
 [['coarse','0.050','1088','about 3'],['setup (medium)','0.025','3760','about 5'],['fine','0.0125','15040','about 9'],['own level','0.018','about 7500','about 6'],['fine, fixed dt','0.0125','15040','about 9']]),
steps=[(1,r'Mesh table by hand, checkMesh of all levels.'),(2,r'Run coarse and medium.'),(5,r'Start fine on the first evening: it runs for hours. Run the extra level.'),(3,r'Amplitudes, means, order and GCI for each quantity.'),(2,r'Separate space from time error. Draw your conclusion.'),(1,r'Presentation (5--6 slides).')],
deliver=[r'Time series of the three meshes on one axis.',r'Convergence plot against cell size.',r'Table of $p$ and GCI, with non-monotonic cases marked.',r'Free-surface pictures at the box for each mesh.',r'\textbf{Animations}, played in the presentation: coarse, medium and fine side by side at the box, with the cell edges visible, same window and colour scale.'],
questions=[r'Which quantities are converged at medium mesh, and which are not?',r'Why is second-harmonic pitch harder than surge?',r'Is the difference to the experiment (Wu et al., 2019) larger than the numerical uncertainty?'],
pitfalls=[r'The fine run takes about 2--3 hours on 4 cores: start it on the first evening and let it run overnight. The same holds for ``fine, fixed dt''.',r'The meshes refine in all regions by about, but not exactly, 2 (integer cell numbers).',r'A negative or very large $p$ means no convergence, not a good scheme.',r'Finer meshes can show higher air velocities and lose the benefit in $\Delta t$.'],
refs=['celik','wu','larsen19'])

B[13] = dict(
title=r'Influence of a heave plate',
short=(r'The plate: \texttt{BODY=box ./Allrun} for no plate; a new size or gap with \texttt{makeBodyMesh.py}.',
 r'The script writes the mesh and the new mass, centre of gravity and inertia. The plate weighs as much as the water it pushes away, so the draft does not change.',
 r'How a heave plate changes heave, pitch and mooring tension.'),
week=[(r'Both waves at the box.',
  r'Empty tank with the Day 3 wave and with $H=0.06$\,m, $T=1.2$\,s. \texttt{waveStats.py --spectrum}: measured $H$ at the box for each.'),
 (r'Every plate defined.',
  r'$A_{33}$ and $T_3$ with and without plate; mass, centre of gravity and inertia of each plate by hand, then with \texttt{makeBodyMesh.py --properties}. Build the plate meshes (Bp040, gap) and checkMesh.'),
 (r'Mooring after the plate.',
  r'The plate moves the centre of gravity, so the fairlead heights in the body frame change: check \texttt{bodies/boxPlate/lines\_v2\_bodyC.txt}. Run the setup and noPlate.'),
 (r'All plates run.',
  r'Run Bp040, gap and the short-wave pair. Motions, tensions; vorticity at the plate edge.'),
 (r'Slides and animations.',
  r'Vorticity at the plate edge; box with and without plate.')],
question=r'How does a heave plate under the box change its heave and pitch, the loads and the mooring tension?',
why=r'Heave plates are used on spars and floating wind turbines. They add mass and viscous damping at little displacement, and move the heave period out of the wave range. This project transfers the idea of a cylinder with a heave plate to the course box, with a blockMesh that you can change.',
days=r'Day 2 (added mass, blockMesh with a body), Day 3 (moored box).',
theory=r'''A plate of width $B_p$ moved normal to itself carries water with it, in 2D about
\[ A_{33}\approx\rho\frac{\pi}{4}B_p^2\,l,\qquad T_3=2\pi\sqrt{\frac{m+A_{33}}{\rho gA_{wp}}} . \]
Shedding at the edges gives quadratic damping, $F=\tfrac12\rho C_DA_p|w|w$, governed by $KC=2\pi\hat z/B_p$. The setup has a plate $0.30\times0.20\times0.02$\,m at the keel. Its mass equals its displaced water (1.2\,kg), so the draft and $C_{33}$ are unchanged while mass, inertia and centre of gravity change.''',
before=[r'Estimate $A_{33}$ and $T_3$ with and without plate.',r'Check mass, centre of gravity and inertia in \texttt{bodies/boxPlate/massProperties}.',r'Compute $KC$ for a heave amplitude of 0.06\,m.'],
change=[(r'Allrun', r'\texttt{BODY=boxPlate | box}. Both meshes come from the same script.'),(r'makeBodyMesh.py', r'\texttt{--plateWidth}, \texttt{--plateThickness}, \texttt{--plateGap} (0 = attached).'),(r'bodies/boxPlate/massProperties', r'Mass $=3.148+\rho B_pt_pl$, centre of gravity and inertia (parallel-axis theorem). \texttt{--properties} of the script writes them and the MoorDyn body. Check one case by hand.')],
cmd=r'''cp -r setup noPlate
cd noPlate
NP=4 BODY=box ./Allrun
# another plate:
cd .. && cp -r setup Bp040 && cd Bp040
python3 makeBodyMesh.py --shape boxPlate --plateWidth 0.4 \
        --out bodies/boxPlate/blockMeshDict \
        --properties bodies/boxPlate
NP=4 ./Allrun''',
matrix=(['Case','$B_p$ [m]','$t_p$ [m]','gap [m]','$T$ [s]'],
 [['noPlate','--','--','--','1.993'],['setup','0.30','0.02','0','1.993'],['Bp040','0.40','0.02','0','1.993'],['gap','0.30','0.02','0.05','1.993'],['short wave','0.30','0.02','0','1.2, H 0.06'],['short, none','--','--','--','1.2, H 0.06']]),
steps=[(2,r'Added mass, periods and mass properties by hand.'),(2,r'Understand the blockMesh: draw the blocks of the plate.'),(4,r'Run the matrix.'),(3,r'Motions, forces, tensions. Vortices at the plate edge ($\omega_y$).'),(2,r'Separate the mass effect from the damping effect.'),(1,r'Presentation (5--6 slides).')],
deliver=[r'Block sketch and mesh picture.',r'Motions with and without plate at two periods.',r'Vorticity at the plate edge over half a period.',r'Recommended plate, with the cost in displacement and tension.',r'\textbf{Animations}, played in the presentation: the vorticity $\omega_y$ at the plate edge over one or two periods (ParaView: \emph{Gradient} filter with \emph{Compute Vorticity}), and the box with and without plate side by side.'],
questions=[r'Can a plate increase the motion? In which wave?',r'How much of the change comes from mass and how much from damping?',r'What does a gap between box and plate change?'],
pitfalls=[r'A new plate needs a new mass, centre of gravity and inertia, or the body will not float level.',r'A gap must be at least 0.03\,m. The connecting struts are not meshed.',r'Air velocities can run away on some meshes. After any mesh change check \texttt{deltaT} in the log: a step that keeps falling means trouble.',r'Resolve the plate edge (\texttt{--dx 0.0125}) before quoting a damping coefficient.',r'After moving the centre of gravity, the fairlead heights in the body frame change too.'],
refs=['tao','faltinsen','newman'])

REFS = dict(
wu=r'M.~Wu et al. (2019). Experimental study of a moored floating oscillating water column wave-energy converter and of a moored cubic box. \emph{Energies} 12, 1834.',
faltinsen=r'O.~M.~Faltinsen (1990). \emph{Sea Loads on Ships and Offshore Structures}. Cambridge University Press.',
newman=r'J.~N.~Newman (1977). \emph{Marine Hydrodynamics}. MIT Press.',
li=r'Z.~Li et al. (2019). Comparison of wave modeling methods in CFD solvers for ocean engineering applications. \emph{Ocean Engineering} 188, 106237.',
ducrozet=r'G.~Ducrozet, F.~Bonnefoy, D.~Le Touz\'e, P.~Ferrant (2012). A modified high-order spectral method for wavemaker modeling in a numerical wave tank. \emph{Eur. J. Mech. B/Fluids} 34, 19--34.',
jacobsen=r'N.~G.~Jacobsen, D.~R.~Fuhrman, J.~Freds\o e (2012). A wave generation toolbox for the open-source CFD library: OpenFoam. \emph{Int. J. Numer. Meth. Fluids} 70, 1073--1088.',
hall=r'M.~Hall, A.~Goupee (2015). Validation of a lumped-mass mooring line model with DeepCwind semisubmersible model test data. \emph{Ocean Engineering} 104, 590--603.',
tromans=r'P.~S.~Tromans, A.~R.~Anaturk, P.~Hagemeijer (1991). A new model for the kinematics of large ocean waves: application as a design wave. \emph{Proc. ISOPE}.',
greco=r'M.~Greco, G.~Colicchio, O.~M.~Faltinsen (2007). Shipping of water on a two-dimensional structure. Part 2. \emph{J. Fluid Mech.} 581, 371--399.',
roenby=r'J.~Roenby, H.~Bredmose, H.~Jasak (2016). A computational method for sharp interface advection. \emph{R. Soc. Open Sci.} 3, 160405.',
larsen=r'B.~E.~Larsen, D.~R.~Fuhrman (2018). On the over-production of turbulence beneath surface waves in Reynolds-averaged Navier--Stokes models. \emph{J. Fluid Mech.} 853, 419--460.',
larsen19=r'B.~E.~Larsen, D.~R.~Fuhrman, J.~Roenby (2019). Performance of interFoam on the simulation of progressive waves. \emph{Coastal Eng. J.} 61, 380--400.',
devolder=r'B.~Devolder, P.~Rauwoens, P.~Troch (2017). Application of a buoyancy-modified k-$\omega$ SST turbulence model to simulate wave run-up around a monopile subjected to regular waves using OpenFOAM. \emph{Coastal Engineering} 125, 81--94.',
celik=r'I.~B.~Celik et al. (2008). Procedure for estimation and reporting of uncertainty due to discretization in CFD applications. \emph{J. Fluids Eng.} 130, 078001.',
tao=r'L.~Tao, S.~Cai (2004). Heave motion suppression of a Spar with a heave plate. \emph{Ocean Engineering} 31, 669--692.')
