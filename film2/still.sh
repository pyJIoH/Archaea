#!/bin/zsh
# ./still.sh shot t1 t2 ... → контрольный лист sheet_<shot>.jpg (каждый прогон в новой папке)
R=${ARCHAEA_TMP:-/tmp/archaea}; mkdir -p $R; H=${0:a:h}; shot=$1; shift; S=$R/v2-$shot-$(date +%H%M%S); mkdir -p $S
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P $H/render.py -- $shot still ${PCT:-33} ${SMP:-20} $S $@ 2>&1 | grep -E "FAILED|Error|error|File.*film|^    |TIME" | tail -${TAILN:-12}
$H/../.venv/bin/python - $S $R/v2_$shot.jpg <<'P'
import sys,glob; from PIL import Image
f=sorted(glob.glob(sys.argv[1]+'/*.jpg')); I=[Image.open(x) for x in f]
if I:
    w,h=I[0].size; W=Image.new('RGB',(w*len(I)+6*(len(I)-1),h),'white'); [W.paste(i,(k*(w+6),0)) for k,i in enumerate(I)]; W.save(sys.argv[2],quality=88)
P
