# Video 4: Teaser Pesta Ikan v5, 9:16

Sumber: Drive folder 1nl4L_MDf6xAgT8foJLdYmOwEJDy2ivgA, `teaser pesta ikan v5.mp4` (1920×1080, 25fps, 34 s).

## Apa yang diubah
1. **Tarikh**: tajuk "BERMULA 1 DISEMBER" (24.76–26.7 s) dibuang terus dari footage dron
   (`tools/cleanplate.py`: kawasan teks ditampal dengan frame bersih 30.84 s, diselaraskan dengan
   homography ikut gerakan dron; jalur oren peralihan seterusnya dikekalkan).
   Diganti dengan "25 – 27 DISEMBER 2026", animasi masuk/keluar ikut gaya asal.
2. **9:16**: frame asal dipotong ke x 377–1543 (semua tajuk asal muat), dipaparkan 1080×1000,
   dengan latar footage yang sama dikaburkan di atas dan bawah.
3. Tambahan: logo Pesta Ikan di atas, sarikata VO, dan blok "25 – 27 DIS 2026 · Banglo289,
   Jalan Raja Chulan, KL" selepas VO tamat (21 s).
4. Audio asal (peak +0.3 dBFS) diturunkan 2 dB.

## Nota
- VO menyebut "Pesta Ikan Sungai Pahang" (tanpa "Segar"); sarikata ikut apa yang disebut.
- Penjanaan semula footage bersih:
  `python3 tools/cleanplate.py teaser.mp4 assets/footage/teaser.mp4 771 619 669`
  dan `ffmpeg -i assets/footage/teaser.mp4 -an -vf scale=640:360 -crf 22 assets/footage/teaser_bg.mp4`.
