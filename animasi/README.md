# Mari, Nenek!
Animasi 60 saat (1080p, 30 fps): seorang budak membantu nenek melintas jalan di lampu isyarat.

- `mari-nenek.mp4` – video siap
- `adegan.html` / `adegan.js` – adegan (buka dalam pelayar untuk pratonton tanpa bunyi)
- `render.js` – hasilkan bingkai; `audio.py` – hasilkan muzik dan kesan bunyi

    node render.js bingkai && python3 audio.py a.wav
    ffmpeg -framerate 30 -i bingkai/%05d.jpg -i a.wav -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -movflags +faststart mari-nenek.mp4

Fon: Baloo 2 (SIL Open Font License).
