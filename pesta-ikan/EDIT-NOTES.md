# Nota edit — Pesta Ikan Segar Sungai Pahang

**Format sekarang: 9:16 (1080×1920)** dengan subtitle BM. Versi 16:9 asal boleh dijana semula dengan `python3 tools/build_landscape.py` (perlu proxy 1080p).

## Subtitle
- Dijana dari transcript Whisper (`transcript/*.json`), 3–5 perkataan sebaris, perkataan menyala ikut sebutan.
- Pembetulan ejaan: Bangalore → Banglo289, Pertenak → Penternak, sangka → sangkar, sari → sehari, tenggalan/tinggalan → tengalan, jelawa → jelawat.
- **Perlu semak:** nama hos ditulis "Syedmon" (ikut bunyi), jenama pelet ditulis "Cargill" dan "TP" (ikut bunyi "kagil", "teepee"). Ubah dalam `FIX` di `tools/build.py`.

Panjang asal: 3:07 (interview) + 0:10 (outro). Selepas edit: **2:17** (hook 0:05, title 0:02, isi 2:05, end card 0:05).

## Apa yang dibuang
- "3, 2, 1, action" dan "Angkat dulu, angkat dulu" di hujung
- Semua pause janggal antara soalan/jawapan (dipotong di titik paling senyap dalam audio)
- Ulangan: "25 tahun" kali kedua, "80 sangkar" (3x → 1x), senarai ikan kali kedua (simpan lampam & tengalan sahaja), host ulang "disebabkan perubahan air…", "sehari satu, pagi sekali malam sekali", soalan kelebihan pelet kali kedua, "Ok, temoleh" kali kedua, "Ok / faham / ya" pengisi

## Senarai potongan (masa sumber, saat)

| # | Sumber | Masuk | Keluar | Isi |
|---|---|---|---|---|
| 1 | Interview | 162.08 | 164.40 | Apa dia ikan yang rare? |
| 2 | Interview | 173.76 | 175.28 | Itu memang susah nak dapat lah |
| 3 | Interview | 149.92 | 151.44 | Ikan dia rasa manis |
| 4 | Interview | 2.64 | 4.96 | saya .. bersama saya hari ni |
| 5 | Interview | 6.16 | 10.36 | pengusaha sangkar di Pekan dan supplier kita di Banglo 289 |
| 6 | Interview | 11.16 | 12.28 | Encik Razak |
| 7 | Interview | 13.28 | 14.80 | boleh perkenalkan diri Encik |
| 8 | Interview | 14.72 | 16.36 | Saya Encik Razak |
| 9 | Interview | 18.92 | 20.88 | Penternak ikan ni dah lama dah |
| 10 | Interview | 21.20 | 24.28 | dah berapa tahun? 25 tahun macam tu lah. 25 tahun? |
| 11 | Interview | 26.72 | 30.16 | sangkar yang ada di sini berapa banyak? |
| 12 | Interview | 30.24 | 33.36 | lebih kurang 80 biji sangkar |
| 13 | Interview | 33.64 | 35.32 | daripada sana sampai ke sini lah |
| 14 | Interview | 36.08 | 41.20 | ada lagi sangkar lain? seberang pulau sana, belah atas |
| 15 | Interview | 45.60 | 48.56 | lain sangkar lain lah ternaknya |
| 16 | Interview | 51.68 | 53.76 | yang belah sana tu ternak apa? |
| 17 | Interview | 53.76 | 56.84 | itu semua sama je, patin buah |
| 18 | Interview | 57.76 | 61.64 | jelawat, kerai, tapah, baung |
| 19 | Interview | 61.92 | 64.24 | kalau dekat sini? sama juga |
| 20 | Interview | 64.88 | 67.80 | kita ada patin cuma ikut peringkat |
| 21 | Interview | 77.56 | 78.80 | ikan lampam |
| 22 | Interview | 80.16 | 81.80 | ikan tengalan pun ada |
| 23 | Interview | 83.92 | 86.08 | nak tanya lebih detail dengan Encik Razak |
| 24 | Interview | 87.04 | 88.08 | macam mana |
| 25 | Interview | 88.72 | 90.32 | perubahan untuk ikan ni? |
| 26 | Interview | 90.32 | 94.96 | nampak mudah tapi agak susah jugalah |
| 27 | Interview | 96.68 | 106.32 | air tak menentu, hujan air keruh, ikan mati |
| 28 | Interview | 110.16 | 111.76 | dari segi pemakanan macam mana? |
| 29 | Interview | 111.88 | 114.84 | makan sehari dua kali |
| 30 | Interview | 115.08 | 119.08 | guna pelet apa? pelet .. dengan .. |
| 31 | Interview | 127.00 | 130.60 | apa perbezaan dua jenis tadi? |
| 32 | Interview | 133.36 | 134.72 | beza dia sama je |
| 33 | Interview | 135.28 | 140.28 | protein sama, cuma cepat membesar |
| 34 | Interview | 142.00 | 145.36 | ada benefit kalau bagi makan pelet ni |
| 35 | Interview | 149.12 | 151.44 | ikan dia sedap, rasa manis |
| 36 | Interview | 152.96 | 158.44 | pertumbuhan lagi sihat sebab boleh kawal. ya betul |
| 37 | Interview | 159.16 | 161.96 | kalau dalam sangkar Encik Razak ni |
| 38 | Interview | 162.08 | 166.16 | apa ikan yang rare? susah orang nak jumpa? |
| 39 | Interview | 166.16 | 169.16 | ikan rare tu temoleh |
| 40 | Interview | 169.56 | 170.72 | temoleh |
| 41 | Interview | 172.36 | 173.28 | tengalan |
| 42 | Interview | 173.76 | 178.48 | memang susah nak dapat. kerai susah ke? kerai pun susah |
| 43 | Interview | 178.60 | 179.84 | ikut musim |
| 44 | Outro | 0.00 | 3.76 | tak payah datang jauh-jauh ke Pekan untuk ikan segar |
| 45 | Outro | 5.12 | 10.28 | korang boleh dapat di Banglo 289 + thumbs up |

Klip 1–3 = hook (diambil dari bahagian ikan rare & rasa manis).

## Transcript penuh (Whisper large-v3, BM)

Fail: `transcript/interview.json`, `transcript/outro.json` (word-level).

## Untuk ubah suai
- Ubah potongan: edit `tools/edl.py` → `python3 tools/snap.py tools <interview.wav> <outro.wav> tools/cuts.json` → `python3 tools/build.py`
- Atau edit terus dalam HyperFrames Studio (`npx hyperframes preview`). Tarikh/lokasi end card ialah variables (`eventDate`, `venue`, `cta`).
- Footage tidak di-commit (besar). Letak proxy 1920p H.264 25fps (3414×1920, dari fail 4K: `ffmpeg -i IN -vf "fps=25,scale=3414:1920:flags=lanczos" -c:v libx264 -crf 14 -g 25 -c:a aac -b:a 256k OUT`) di `assets/footage/interview.mp4` dan `assets/footage/outro.mp4`.
- Render akhir: `hyperframes render -q delivery -f 25 -o renders/pesta-ikan-final-1080x1920.mp4` (137.4s, -15.2 LUFS, puncak -1.0 dBTP).
