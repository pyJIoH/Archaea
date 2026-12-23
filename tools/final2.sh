#!/bin/zsh
# Сборка версии 2: ./tools/final2.sh [выход.mp4] [папка кадров в build2] [шаг]
set -e; R=${0:a:h:h}; cd $R; OUT=${1:-археи_v2.mp4}; D=${2:-frames}; ST=${3:-1}
.venv/bin/python tools/anchors.py build2/$D edit/src2/anchors.json >/dev/null
(cd edit && ./remotion.sh render src2/index.ts film $R/build2/video_$D.mp4 --public-dir=$R/build2 --props="{\"dir\":\"$D\",\"step\":$ST}" --concurrency=10 --crf=15 --jpeg-quality=95 --log=error </dev/null)
FF=$(.venv/bin/python -c 'import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())')
$FF -v error -y -i build2/video_$D.mp4 -i audio/mix2.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart $OUT </dev/null
ls -la $OUT
