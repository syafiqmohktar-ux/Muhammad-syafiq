# Video 3: Menu ikan sungai Encik Razak (tempoyak, goreng kunyit, steam, bakar tawar)

Dibuat ikut resipi `.claude/skills/video-promo-ikan/SKILL.md`, daripada folder Drive
`1Ypl1oxvunuy-PT8M9UREFip-MWUT5UrA`:

| Fail Drive | Dalam projek | Guna |
|---|---|---|
| video_20261220_212239.mp4 (201 s, 4K) | `assets/footage/interview.mp4` (A) | temubual utama |
| video_20261220_104026.mp4 (10.3 s) | `assets/footage/outro.mp4` (B) | outro, sama seperti video 1 dan 2 |
| Logo Pesta Ikan, Banglo289 | `assets/img/` | sticker + end card |

9:16, 1080×1920, 107.4 s. Hook (paling favourite? / takde tandingan! / memang wajib!) → title plate →
patin tempoyak, menu apa? → Encik Razak: menu kampung (tempoyak, goreng kunyit, steam + kicap) →
ikan untuk steam (kerai, bawang, patin buah) → bakar tawar resipi nenek hos (cicah air asam) →
paling favourite: tempoyak, takde tandingan → tempoyak Pekan vs Temerloh (sama, pakai timun,
Pekan lebih kaw) → outro → kad promosi 25–27 Dis 2026, Banglo289.

## Yang dibuang
- "Okay dah / okay bang", hos ulang soalan menu, "goreng kunyit" kali kedua, "Oh steam eh", "lagi rasa" berulang.
- Take pertama soalan steam ("Sekali lagi bang", 42–48 s), "ikan kerai / ikan bawang" berulang.
- Perbincangan sisik ikan (61–87 s): kebanyakannya cakap bertindih, tak jelas siapa jawab.
- Nama tempat asal hos yang tak jelas (92.6–94.8 s), take pertama soalan tempoyak Pekan vs Temerloh (133–155 s),
  "memang tempoyak" berulang, "ada tak perbezaan dia", "ada pakai timun kan?", hujung (187–201 s).

## Nota
- "Mungkin tempoyak daripada sini kaw sikit lah" disebut oleh hos (disemak pada wajah), bukan Encik Razak.
- Kedudukan orang: jadual `POS_A` dalam build.py (diukur pada frame setiap segmen).
- Pembetulan manual selepas snap.py: `tools/overrides.py` (jalankan selepas snap).
- Ejaan dari Whisper dibetulkan: Tumeluh → Temerloh, tawa → tawar.

## Bina semula
```bash
python3 -I tools/snap.py tools <interview.wav> <outro.wav> tools/cuts.json
python3 -I tools/overrides.py tools/cuts.json
python3 tools/build.py && hyperframes check
```
