#!/bin/zsh
# Финальная сборка: кадры build/frames + титры (Remotion) + audio/mix.wav → <имя>.mp4
set -e; R=${0:a:h:h}; cd $R; OUT=${1:-археи_v1.mp4}
.venv/bin/python tools/anchors.py build/frames >/dev/null
(cd edit && ./remotion.sh render src/index.ts film $R/build/video.mp4 --public-dir=$R/build --props='{"dir":"frames","step":1}' --concurrency=10 --crf=15 --jpeg-quality=95 --log=error </dev/null)
FF=$(.venv/bin/python -c 'import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())')
$FF -v error -y -i build/video.mp4 -i audio/mix.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart $OUT </dev/null
ls -la $OUT
