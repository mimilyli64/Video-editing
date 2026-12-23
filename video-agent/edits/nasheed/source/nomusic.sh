#!/bin/bash
# Remove background music, keep the voice: demucs htdemucs_ft vocals stem, video stream copied untouched.
#   bash nomusic.sh <in.mp4> <out.mp4> <workdir>
set -e
IN=$1; OUT=$2; WD=$3; mkdir -p "$WD"; B=$(basename "${IN%.*}")
ffmpeg -v error -y -i "$IN" -vn -ac 2 -ar 44100 "$WD/$B.wav"
python3 -I -m demucs --two-stems=vocals -n htdemucs_ft -o "$WD/sep" "$WD/$B.wav" >/dev/null 2>&1
ffmpeg -v error -y -i "$IN" -i "$WD/sep/htdemucs_ft/$B/vocals.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
