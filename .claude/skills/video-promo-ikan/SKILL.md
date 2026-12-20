---
name: video-promo-ikan
description: Resipi untuk edit video temubual dari Google Drive menjadi video promosi 9:16 dengan HyperFrames, ikut cara video Pesta Ikan Segar Sungai Pahang (folder pesta-ikan/). Guna bila pengguna beri link Drive baru dan minta video "ikut cara ni" / "macam video sebelum ni".
---

# Resipi video promosi (cara video Pesta Ikan)

Contoh rujukan yang dah siap: `pesta-ikan/` (projek HyperFrames, skrip dalam `pesta-ikan/tools/`,
nota suntingan dalam `pesta-ikan/EDIT-NOTES.md`). Untuk video baru, **salin projek ni ke folder baru**
(cth. `video-2/`) dan ubah EDL, kedudukan orang, teks dan promosi. Jangan tulis atas `pesta-ikan/`.

Baca skill `/hyperframes` dulu (kontrak render), dan `/media-use` sebelum ubah grade.

## Apa yang pengguna mahu (piawai dari video pertama)

1. Pasang HyperFrames (`npm i -g hyperframes`), muat turun semua fail dari folder Drive.
2. Transcribe dulu (Bahasa Melayu, word timestamps) supaya tahu di mana letak animasi, SFX, motion design.
3. Buang **semua awkward pause** dan **apa-apa yang berulang** (soalan diulang, jawapan kali kedua,
   "3, 2, 1 action", "angkat dulu", filler).
4. **Hook kuat** di depan (3 klip pendek, ~5 saat), kemudian title plate.
5. **Color grade** premium dan betulkan lighting (guna `data-color-grading`, bukan CSS filter).
6. **Dua sticker** di sudut atas kiri (logo acara) dan kanan (logo tempat), sepanjang video. Tiada bingkai putih.
7. **Subtitle** bawah (bottom 470px), perkataan menyala ikut sebutan.
8. **Nisbah 9:16** (1080×1920), reframe ikut siapa yang bercakap.
9. **Hujung video: promosi acara** (tarikh, tempat) dan potong ke orang yang sebut nama tempat.
10. **Jangan render akhir dulu.** Tunjuk preview (draf MP4 720×1280 bertanda "PREVIEW DRAF") dan tunggu kelulusan.
11. Selepas lulus: render akhir 1080×1920, buat **caption + hashtag** (Threads, Instagram Reels, TikTok)
    dan **thumbnail** 1080×1920.

Tanya pengguna jika butiran promosi (nama acara, tarikh, tempat) tiada dalam mesej atau fail.

## Langkah teknikal

Semua fail besar dalam scratchpad (`$S`), bukan dalam git. `assets/footage/` di-gitignore.

### 1. Muat turun dari Drive
Senarai fail: Google Drive `search_files` dengan `parentId = '<FOLDER_ID>'`.
Muat turun fail awam terus (laju, untuk fail besar):
```bash
curl -sSL -o big.mp4 "https://drive.usercontent.google.com/download?id=<FILE_ID>&export=download&confirm=t"
```

### 2. Audio + proxy
```bash
pesta-ikan/tools/prep.sh $S/src/big.mp4 $S/src big      # big.wav (16k) + big_1920.mp4
```
Proxy 3414×1920 25fps H.264 `-g 25` = saiz footage dilukis (VW=3413), jadi tajam tanpa upscale.
Untuk draf yang lebih cepat, proxy 1440p (`scale=2560:1440`) pun boleh.

### 3. Transcribe
```bash
pip install -q faster-whisper
HF_HUB_DISABLE_XET=1 python3 -c "from huggingface_hub import snapshot_download; snapshot_download('Systran/faster-whisper-large-v3')"
HF_HUB_OFFLINE=1 python3 -I pesta-ikan/tools/transcribe.py $S/src/big.wav,$S/src/small.wav lg large-v3
```
(Host `cas-bridge.xethub.hf.co` disekat, sebab tu `HF_HUB_DISABLE_XET=1`. Audio dibaca melalui numpy kerana
PyAV dalam faster-whisper rosak dengan `metadata_errors`.) Salin JSON ke `transcript/interview.json` dsb.

Buat contact sheet untuk tahu kedudukan orang dan framing kamera:
```bash
ffmpeg -i big_1920.mp4 -vf "fps=1/6,scale=384:-1,drawtext=text='%{pts\:hms}':x=6:y=6:fontsize=20:fontcolor=yellow,tile=4x8" -frames:v 1 contact.jpg
```

### 4. EDL (keputusan suntingan) — `tools/edl.py`
- `HOOK`: 3 klip paling menarik (soalan + jawapan mengejutkan), ~1.3–2 s setiap satu.
- `BODY`: senarai `(src, in, out, speaker, note)` dari transkrip, dalam urutan cerita.
  Buang pause > ~0.4 s, ulangan, salah sebut, kiraan, arahan krew.
- `OUTRO`: klip penutup (cth. "korang boleh dapat di Banglo289").
- Suara di belakang kamera yang perlahan: buat salinan audio yang dikuatkan (ffmpeg highpass + acompressor) dan tambah teks besar di skrin (lihat `video-2`, `QBOOST`).
- B-roll (klip tanpa temubual): guna untuk title plate dan cutaway semasa audio temubual berjalan (`BROLL` dalam `video-2/tools/build.py`).
- Kemudian snap ke titik senyap + grid frame (snap.py dalam video-2 juga elak audio berulang bila dua potongan bertindih):
  `python3 -I tools/snap.py tools <big.wav> <small.wav> tools/cuts.json`
  Pembetulan tepi yang snap tak dapat (perkataan tersisa / terpotong): `tools/overrides.py` (lihat `video-3`).
- Semak siapa bercakap pada wajah (crop muka) bila tak pasti: transkrip tak tahu pembicara.

### 5. Bina komposisi — `tools/build.py`
`python3 tools/build.py` menjana `index.html` + `compositions/*.html`. Perkara yang perlu diubah untuk video baru:
- `speaker_x()`: kedudukan setiap orang sebagai pecahan lebar 16:9 (lihat contact sheet; berbeza ikut framing).
- `TURNS`: masa pertukaran pembicara dalam sumber, untuk reframe dalam satu klip dan pecah subtitle.
- `FIX`: pembetulan ejaan Whisper (nama orang, nama ikan, jenama). **Sahkan nama dengan pengguna.**
- Overlay (bigword, stat, chips, kad senarai, stamp) — setiap satu ditambat pada perkataan dalam transkrip
  dengan `T(src, masa_sumber)`. Ganti teks ikut kandungan video baru.
- Sticker: `assets/img/` (logo kiri w280, logo kanan w250, top 150, tiada border).
- End card: pembolehubah `eventDate`, venue, logo; potong ke orang yang sebut nama tempat.
- SFX dari `assets/sfx/` (whoosh, pop, ping, impact, riser, sparkle) pada setiap overlay dan potongan hook.
- Grade: `GRADE` (deep-contrast 0.5, highlights −0.35, vibrance 0.24, warm, vignette 0.18). Title plate guna `effects.blur`.
- Zon selamat 9:16: y 288–1248, x 120–888. Subtitle `bottom:470px`, Archivo Black 54px.

Selepas setiap perubahan: `hyperframes check` (mesti 0 error), kemudian
`hyperframes snapshot --at <saat>` dan **lihat frame** sebelum lapor.

### 6. Preview (sebelum render akhir)
Pengguna tak boleh buka localhost. Render draf dan hantar fail:
```bash
hyperframes render -q draft -f 25 -w 3 -o $S/draft/preview.mp4
ffmpeg -i $S/draft/preview.mp4 -vf "scale=720:1280,drawtext=text='PREVIEW DRAF':x=w-tw-20:y=h-th-20:fontsize=22:fontcolor=white@0.6" -c:v libx264 -crf 26 -c:a aac PREVIEW-draft-916.mp4
```
Hantar dengan SendUserFile. Render ~25 min (4 CPU).

### 7. Render akhir (selepas pengguna lulus)
```bash
hyperframes render -q delivery -f 25 -w 3 -o renders/<nama>-final-1080x1920.mp4
```
Semak: tempoh, 1080×1920, kekuatan bunyi (~−15 LUFS, puncak −1 dBTP), dan beberapa frame.

### 8. Thumbnail
`thumbnail/thumbnail.html` (1080×1920): frame terbaik (kedua-dua orang menghadap kamera, menunjuk/ibu jari),
diwarnakan dengan ffmpeg `eq`, latar langit kabur di atas, logo, kicker, hook besar ("IKAN RARE?"),
pil tarikh merah dan nama tempat. Kandungan penting dalam y 240–1680 (potongan grid Instagram).
```bash
node tools/thumbnail_shot.cjs $PWD/thumbnail/thumbnail.html $PWD/thumbnail/THUMBNAIL-1080x1920.jpg 1
```

### 9. Caption & hashtag — `SOCIAL-CAPTIONS.md`
- **Threads**: ≤500 aksara, hook soalan, cerita ringkas, 📅 tarikh, 📍 tempat, tagline, **1 topic tag** sahaja.
- **Instagram Reels**: hook dalam 125 aksara pertama, senarai emoji, blok acara, CTA "tag kawan", ~15–20 hashtag.
- **TikTok**: caption pendek satu perenggan + 5–6 hashtag (termasuk #fyp).
- Nota: masa pos, pin komen alamat, collab tag, perkara belum disahkan.

### 10. Simpan
Commit (tanpa footage/render) dan push ke branch sesi. Jangan buat PR kecuali diminta.
