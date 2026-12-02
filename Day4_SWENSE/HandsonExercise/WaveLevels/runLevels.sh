#!/bin/sh
#------------------------------------------------------------------------------
# Day 4 wave-only level study: plain waveIsoFoam against SWENSE in an empty
# tank, on the meshes L0 .. L4
#
#     ./runLevels.sh regular              regular wave, levels 0 1 2  (6 cases)
#     ./runLevels.sh irregular            irregular wave, levels 0 1 2
#     ./runLevels.sh regular 0 1 2 3 4    all levels (L4 is the reference)
#     ./runLevels.sh irregular 4          one level
#     END=23 ./runLevels.sh regular 2     shorter run (endTime 23 s)
#     NP=4 ./runLevels.sh regular 4       own number of cores per case
#     PAIR=no ./runLevels.sh regular 4    plain and SWENSE one after the other
#
# Run times are in ../../README.md (TIMES).
#
# For every level the templates <wave>_plain/ and <wave>_SWENSE/ are copied to
# <wave>_plain_L<k>/ and <wave>_SWENSE_L<k>/ and run there (the two solvers of
# a level at the same time, the levels one after the other). An existing case
# folder is skipped: remove it to run it again. Then compare:
#
#     python3 ../../../Tools/compareWaveLevels.py . --wave regular --plot regular.png
#     python3 ../../../Tools/compareWaveLevels.py . --wave irregular --plot irregular.png
#------------------------------------------------------------------------------
cd "${0%/*}" || exit 1
: ${WM_PROJECT_DIR:?"OpenFOAM is not loaded"}

wave=$1
case "$wave" in
    regular|irregular) shift ;;
    *) echo "usage: ./runLevels.sh regular|irregular [levels, default 0 1 2]"; exit 1 ;;
esac
levels=${*:-"0 1 2"}
for L in $levels
do
    case "$L" in 0|1|2|3|4) ;; *) echo "level must be 0 .. 4, got $L"; exit 1 ;; esac
done

for L in $levels
do
    pids=""
    for solver in plain SWENSE
    do
        case=${wave}_${solver}_L$L
        if [ -d $case ]
        then
            echo "$case exists, skipped (remove it to run it again)"
            continue
        fi
        cp -r ${wave}_$solver $case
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
