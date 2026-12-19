# Pesta Ikan Segar Sungai Pahang — reel (HyperFrames)

Vertical 1080×1920, 30 fps, ~74.8 s. Built with [HyperFrames](https://hyperframes.heygen.com).

## Layout
- `proj/index.html` — root: 14 footage cuts (EDL), camera punch-ins, flashes, SFX.
- `proj/compositions/` — overlays per section (hook, intro, fish, dish, draw, cash, broll, end) + captions.
- `proj/EDL.md` — edit decision list (source clip in/out → film time) and caption groups.
- `proj/transcript.json` — Whisper large-v3-turbo word timestamps (Malay) for all 22 raw clips.
- `tools/build.py` — regenerates the composition from the EDL + transcript.
- `tools/grade.sh` — applies the colour grade with `hyperframes media-treatment` (run after build).

## Rebuild
1. Put the 1080×1920 H.264 proxies in `proj/assets/clips/P11483NN.mp4`
   (`ffmpeg -i P11483NN.MP4 -vf scale=1080:1920 -r 30 -c:v libx264 -crf 17 -g 30 -c:a aac -ar 48000 …`).
2. `python3 tools/build.py proj/transcript.json && tools/grade.sh`
3. `cd proj && npx hyperframes check && npx hyperframes preview`
4. Final render (after approval): `npx hyperframes render -q delivery`
