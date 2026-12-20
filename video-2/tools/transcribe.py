# Transcribe 16k mono WAVs in Malay with word timestamps.
# Usage: python3 -I transcribe.py a.wav,b.wav lg large-v3   -> a.lg.json, b.lg.json
# Model download: HF_HUB_DISABLE_XET=1 python3 -c "from huggingface_hub import snapshot_download; snapshot_download('Systran/faster-whisper-large-v3')"
import sys, json, wave, numpy as np
from faster_whisper import WhisperModel
m = WhisperModel(sys.argv[3], device="cpu", compute_type="int8", cpu_threads=4)
for wav in sys.argv[1].split(","):
    w_=wave.open(wav); a=np.frombuffer(w_.readframes(w_.getnframes()),np.int16).astype(np.float32)/32768
    segs, info = m.transcribe(a, language="ms", word_timestamps=True, vad_filter=False, beam_size=5)
    out = []
    for s in segs:
        out.append({"start": s.start, "end": s.end, "text": s.text, "words": [{"w": w.word, "s": w.start, "e": w.end, "p": w.probability} for w in s.words]})
        print(f"[{s.start:7.2f}-{s.end:7.2f}] {s.text}", flush=True)
    json.dump(out, open(wav.replace(".wav", f".{sys.argv[2]}.json"), "w"), ensure_ascii=False, indent=1)
