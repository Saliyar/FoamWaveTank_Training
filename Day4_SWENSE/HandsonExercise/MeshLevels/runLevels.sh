#!/bin/sh
#------------------------------------------------------------------------------
# Day 4 level study: plain waveIsoFoam against SWENSE on the meshes L0 .. L4
#
#     ./runLevels.sh                 levels 0 1 2  (6 cases, about 2 h on 4 cores)
#     ./runLevels.sh 0 1 2 3 4       all ten cases (about 4.5 h, 16 cores for L4)
#     ./runLevels.sh 3               one level
#     END=23 ./runLevels.sh 2        shorter run (endTime 23 s instead of 103 s)
#     NP=4 ./runLevels.sh 4          own number of cores per case
#     PAIR=no ./runLevels.sh 4       plain and SWENSE one after the other
#     SOLVERS=SWENSE ./runLevels.sh 2    one solver only (plain | SWENSE)
#
# Exercise 3 of the hands-on, the coarse SWENSE run against the fine plain run
# (two terminals, 2 + 8 cores, about 50 min each on our workstation):
#
#     SOLVERS=SWENSE ./runLevels.sh 2
#     SOLVERS=plain  ./runLevels.sh 4
#     python3 ../../../Tools/compareBox.py plain_L4 SWENSE_L2 --plot box.png
#
# For every level the templates plain/ and SWENSE/ are copied to plain_L<k>/
# and SWENSE_L<k>/ and run there (the two solvers of a level at the same
# time, the levels one after the other). An existing case folder is skipped:
# remove it to run it again. Then compare:
#
#     python3 ../../../Tools/compareLevels.py . --plot levels.png
#------------------------------------------------------------------------------
cd "${0%/*}" || exit 1
: ${WM_PROJECT_DIR:?"OpenFOAM is not loaded"}

levels=${*:-"0 1 2"}
solvers=${SOLVERS:-"plain SWENSE"}
for s in $solvers
do
    case "$s" in plain|SWENSE) ;; *) echo "SOLVERS must be plain, SWENSE or both, got $s"; exit 1 ;; esac
done
for L in $levels
do
    case "$L" in 0|1|2|3|4) ;; *) echo "level must be 0 .. 4, got $L"; exit 1 ;; esac
done

for L in $levels
do
    pids=""
    for solver in $solvers
    do
        case=${solver}_L$L
        if [ -d $case ]
        then
            echo "$case exists, skipped (remove it to run it again)"
            continue
        fi
        mkdir $case
        cp -r $solver/0.orig $solver/constant $solver/system $solver/Mooring \
              $solver/Allrun $solver/Allclean $case/
        [ -n "$END" ] && foamDictionary -entry endTime -set $END $case/system/controlDict > /dev/null
        echo "$(date +%H:%M:%S)  start $case"
        if [ "$PAIR" = no ]
        then
            LEVEL=$L ./$case/Allrun > $case/log.Allrun 2>&1
            echo "$(date +%H:%M:%S)  end   $case"
        else
            LEVEL=$L ./$case/Allrun > $case/log.Allrun 2>&1 &
            pids="$pids $!"
        fi
    done
    [ -n "$pids" ] && wait $pids && echo "$(date +%H:%M:%S)  end   level L$L"
done

#------------------------------------------------------------------------------
