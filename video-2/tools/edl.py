# Edit decision list: (src, in, out, speaker, note). src: A = main interview (video_20261220_191911.mp4),
# B = outro clip (video_20261220_104026.mp4). Times are rough (Whisper); snap.py refines them to quiet points.
# Removed: first take of the question (0-21.9, "sekali lagi"), "Okay" restarts, the host repeating
# "7-8 bulan" (43.2-47.7, also a different camera angle), "Berapa bulan tu bang / 8 ke 7 bulan" (repeat),
# "So daripada 8 ke 7 bulan tu" (repeat), the host repeating "sekilo ke atas", the crew's off-camera prompts
# and Encik Razak fixing his cap (60-78), the second and third "biasanya tempoyak" takes, the tail (87-92).
HOOK = [
    ("A", 40.46, 43.14, "razak", "Sampai ke 7-8 bulan lah, baru kita boleh tuai"),
    ("A", 55.34, 56.62, "razak", "Sekilo ke atas"),
    ("A", 81.10, 82.90, "razak", "Biasanya tempoyak je"),
]
BODY = [
    ("A", 22.70, 31.84, "host",  "Sekarang ni abang ternak ni daripada benih, so macam mana proses dia ... sampai boleh dijual"),
    ("A", 31.88, 37.04, "razak", "Daripada benih dia biasanya kita masuk dalam 4 inci setengah ke 5 inci benih dia"),
    ("A", 37.92, 43.14, "razak", "daripada sampai 4 inci setengah tu, sampai ke 7-8 bulan lah baru kita boleh tuai"),
    ("A", 53.95, 55.30, "host",  "Sizing dia tu berapa?"),
    ("A", 55.34, 56.62, "razak", "Sekilo ke atas"),
    ("A", 78.10, 80.70, "razak", "(off-camera) Isi dia manis, masakan dia apa yang best?  [frame on Encik Razak listening]"),
    ("A", 81.10, 82.90, "razak", "Biasanya tempoyak je"),
    ("A", 85.50, 86.70, "both",  "(both laugh)"),
    ("B",  0.00,  3.52, "host",  "outro: tak payah jauh-jauh ke Pekan"),
    ("B",  5.30, 10.30, "host",  "outro: korang boleh dapat di Banglo289"),
]
