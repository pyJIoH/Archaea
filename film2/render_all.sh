#!/bin/zsh
# ./render_all.sh <pct> <samples> <outdir> <step> <workers> [shots...]  — готовые кадры пропускает, можно перезапускать
H=${0:a:h}; PCT=$1 SMP=$2 OUT=$3 STEP=$4 W=$5; shift 5; SH=($@); [[ ${#SH} -eq 0 ]] && SH=(s01 s02a s02b s02c s03a s03b s03c s03d s04a s04b s05q s05a s05b s05c s05m s06a s06b s06c s07a s07b s07c s08a s08b)
mkdir -p $OUT; T=$(date +%s)
print -l $SH | xargs -P $W -I{} /bin/zsh -c "/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P $H/render.py -- {} anim $PCT $SMP $OUT $STEP 2>&1 | grep -E 'DONE|FAILED|Error|line '"
echo "ALL DONE $(( $(date +%s) - T )) s"
