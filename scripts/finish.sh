#!/usr/bin/env bash
# Join the picture and the mixed sound, then check the result.
# usage: scripts/finish.sh picture.mp4 mix.wav final.mp4
set -euo pipefail
[ $# -eq 3 ] || { echo "usage: $0 picture.mp4 mix.wav final.mp4"; exit 1; }
ffmpeg -v error -y -i "$1" -i "$2" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -movflags +faststart -shortest "$3"
echo "-- size, frame rate and length"
ffprobe -v error -show_entries stream=codec_type,width,height,r_frame_rate,duration -of csv=p=0 "$3"
echo "-- loudness"
ffmpeg -hide_banner -nostats -i "$3" -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
echo "-- black gaps (nothing below means none)"
ffmpeg -hide_banner -i "$3" -vf blackdetect=d=0.1:pix_th=0.08 -an -f null - 2>&1 | grep -o "black_start.*" || true
