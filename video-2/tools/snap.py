"""Snap EDL boundaries to quiet points in the audio and to the 25 fps frame grid."""
import json, sys, wave, numpy as np
sys.path.insert(0, sys.argv[1]); from edl import HOOK, BODY
def env(path):
    w = wave.open(path); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    hop = 160  # 10 ms at 16 kHz
    n = len(a) // hop
    return np.sqrt((a[: n * hop].reshape(n, hop) ** 2).mean(1) + 1e-9), len(a) / 16000
E = {"A": env(sys.argv[2]), "B": env(sys.argv[3])}
def snap(src, t, lo, hi):
    e, dur = E[src]
    i0, i1 = max(0, int((t + lo) * 100)), min(len(e) - 1, int((t + hi) * 100))
    i = i0 + int(np.argmin(e[i0 : i1 + 1]))
    return min(round(i / 100 / 0.04) * 0.04, dur)
out = {}
for name, lst in (("hook", HOOK), ("body", BODY)):
    res = []
    for src, a, b, spk, note in lst:
        a2 = snap(src, a, -0.18, 0.04); b2 = snap(src, b, -0.04, 0.22)
        res.append({"src": src, "in": round(a2, 2), "out": round(b2, 2), "spk": spk, "note": note})
    for x, y in zip(res, res[1:]):  # never play the same audio twice across a cut
        if x["src"] == y["src"] and y["in"] < x["out"] and y["in"] > x["in"]:
            x["out"] = y["in"]
    out[name] = res
json.dump(out, open(sys.argv[4], "w"), indent=1, ensure_ascii=False)
tot = sum(s["out"] - s["in"] for l in out.values() for s in l)
for l in out.values():
    for s in l: print(f'{s["src"]} {s["in"]:7.2f} {s["out"]:7.2f} {s["out"]-s["in"]:5.2f}  {s["note"]}')
print("total", round(tot, 2))
