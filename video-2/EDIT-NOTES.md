# Video 2: Ikan sangkar Pekan (benih → 7–8 bulan → tempoyak)

Dibuat ikut resipi `.claude/skills/video-promo-ikan/SKILL.md`, daripada folder Drive
`1G_2mtdFbs00sfKx-6SvI8SVFr6DCkCP6`:

| Fail Drive | Dalam projek | Guna |
|---|---|---|
| video_20261220_191911.mp4 (91.8 s, 4K) | `assets/footage/interview.mp4` (A) | temubual utama |
| video_20261220_104026.mp4 (10.3 s) | `assets/footage/outro.mp4` (B) | outro, sama seperti video 1 |
| P1106569.MP4 (13 s, ikan dalam sangkar) | `assets/footage/broll.mp4` (C) | b-roll: title plate + 2 cutaway |
| Logo Pesta Ikan, Banglo289 | `assets/img/` | sticker + end card (sama seperti video 1) |

9:16, 1080×1920, 43.9 s. Hook (sampai boleh jual? / 7–8 bulan / sekilo ke atas) → title plate atas b-roll →
soalan proses → Encik Razak: benih 4.5–5″, 7–8 bulan, 1 kg+ → outro → kad promosi 25–27 Dis 2026, Banglo289.

## Yang dibuang
- Take pertama soalan (0–21.9 s, "sekali lagi"), "Okay" mula semula.
- Hos ulang "7–8 bulan" (43.2–47.7 s), "Berapa bulan tu bang / 8 ke 7 bulan", "So daripada 8 ke 7 bulan tu".
- Hos ulang "sekilo ke atas", krew menggesa di belakang kamera dan Encik Razak betulkan topi (60–78 s).
- Bahagian masakan ("isi manis, masak apa paling best?" dan "masak tempoyak", 78–87 s), dibuang atas permintaan.
- Hujung (87–92 s).

## Nota
- `QBOOST` dalam build.py (kini `None`): cara guna audio yang dikuatkan untuk suara perlahan di belakang kamera.
- Pembetulan manual selepas snap.py (dalam `tools/cuts.json`): hook 1 = 30.40–31.76, "sekilo ke atas" tamat 56.62.
- Kedudukan orang (`speaker_x`): sebelum 76 s Razak 0.37 / hos 0.635; selepas 76 s (kamera dekat) 0.32 / 0.72.

## Bina semula
```bash
tools/prep.sh <video.mp4> $S name          # wav + proxy 1920p
python3 -I tools/transcribe.py ...          # transcript/interview.json, outro.json
python3 -I tools/snap.py tools <interview.wav> <outro.wav> tools/cuts.json
python3 tools/build.py && hyperframes check
hyperframes render -q draft -f 25 -w 3 -o <preview.mp4>
```
