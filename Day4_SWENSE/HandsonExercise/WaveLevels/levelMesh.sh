#!/bin/sh
#------------------------------------------------------------------------------
# Mesh of level L0 .. L4 for the Day 4 wave-only level study (the meshes of
# ../MeshLevels without the box). Run in a case folder:
#
#     ../levelMesh.sh <level>          level = 0 | 1 | 2 | 3 | 4
#
# 1. blockMesh: the Day 3 block layout with a coarse base grid, 38 x 7 cells
#    of about 0.133 m (system/meshSize is written here).
# 2. refineMesh in x and z (2D), four times. Each pass halves the cells of
#    - the probe zone x = -0.25 .. 0.25, z = -0.16 .. 0.14 m   (always to level 4;
#                     the place of the box in ../MeshLevels, the probe is at x = 0)
#    - the free-surface band  z = -0.075 .. 0.105 m over the whole tank
#                                                 (to level <level> only)
#    with 4 buffer cells between two levels.
#
# The cells at the probe are therefore the same on every level (about
# 8 x 8 mm); only the free surface on the way to the probe changes:
#     L0 132 mm, L1 66 mm, L2 33 mm, L3 16 mm, L4 8 mm   (cell height)
#------------------------------------------------------------------------------
. ${WM_PROJECT_DIR:?}/bin/tools/RunFunctions

kFS=${1:?"usage: levelMesh.sh <level 0..4>"}
kBox=4
case "$kFS" in 0|1|2|3|4) ;; *) echo "level must be 0, 1, 2, 3 or 4"; exit 1 ;; esac

# Base grid: 18 + 2 + 18 cells in x (0.133 m; 0.1 m over the box), 7 rows in z
cat > system/meshSize <<EOF
nxCells     18;
nxBox       2;
nz_L1A5     2;
nz_L2A4     1;
nz_Box      1;
gradeL      1;
gradeR      1;
EOF
runApplication blockMesh || exit 1

cat > system/refineMeshDict <<EOF
FoamFile { version 2.0; format ascii; class dictionary; object refineMeshDict; }
set             refineCells;
coordinateSystem global;
globalCoeffs    { tan1 (1 0 0); tan2 (0 0 1); }
directions      ( tan1 tan2 );      // x and z: the mesh stays one cell thick in y
useHexTopology  yes;
geometricCut    no;
writeMesh       no;
EOF

h0=0.1333       # base cell [m]
k=1
while [ $k -le $kBox ]
do
    # Zone to refine in pass k: the target zone grown by 4 cells of every
    # level between k and the target level
    box=$(awk -v k=$k -v K=$kBox -v h0=$h0 'BEGIN{
        m = 0; for (j = k; j < K; j++) m += 4*h0/2^j
        printf "(%g -1 %g) (%g 1 %g)", -0.25-m, -0.16-m, 0.25+m, 0.14+m }')
    band=""
    if [ $k -le $kFS ]
    then
        band=$(awk -v k=$k -v K=$kFS -v h0=$h0 'BEGIN{
            m = 0; for (j = k; j < K; j++) m += 4*h0/2^j
            printf "(-10 -1 %g) (10 1 %g)", -0.075-m, 0.105+m }')
    fi

    {
        echo "FoamFile { version 2.0; format ascii; class dictionary; object topoSetDict; }"
        echo "actions"
        echo "("
        echo "    { name refineCells; type cellSet; action new; source boxToCell; box $box; }"
        [ -n "$band" ] && \
        echo "    { name refineCells; type cellSet; action add; source boxToCell; box $band; }"
        echo ");"
    } > system/topoSetDict.refine

    runApplication -s refine$k topoSet -dict system/topoSetDict.refine || exit 1
    runApplication -s $k refineMesh -dict system/refineMeshDict -overwrite || exit 1
    k=$((k + 1))
done

rm -rf constant/polyMesh/sets 0/polyMesh      # sets and the cellMap of refineMesh
runApplication checkMesh || exit 1
grep -E "^ +cells:" log.checkMesh | sed "s/^ */Mesh L$kFS: /"

#------------------------------------------------------------------------------
