#!/usr/bin/env bash
# Prepare one camera file: 16k WAV for Whisper + 1920p 25fps H.264 proxy for HyperFrames.
# Usage: tools/prep.sh SRC.mp4 OUTDIR NAME   -> OUTDIR/NAME.wav, OUTDIR/NAME_1920.mp4
set -euo pipefail
src=$1; out=$2; name=$3; mkdir -p "$out"
ffmpeg -v error -y -i "$src" -vn -ac 1 -ar 16000 "$out/$name.wav"
ffmpeg -v error -y -i "$src" -vf "fps=25,scale=3414:1920:flags=lanczos" -c:v libx264 -preset medium \
  -crf 14 -g 25 -pix_fmt yuv420p -c:a aac -b:a 256k -ar 48000 "$out/${name}_1920.mp4"
