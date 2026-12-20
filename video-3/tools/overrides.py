"""Hand fixes applied to tools/cuts.json after snap.py: python3 -I tools/overrides.py tools/cuts.json
Each entry: (list, src, snapped in, field, new value). Used where the snapped edge kept a stray word
or clipped the last one."""
import json, sys
FIX = [
    ("hook", "A", 119.16, "in", 119.30),    # drop "tadi"
    ("body", "A", 11.76, "out", 14.70),     # keep "ni" in "ikan-ikan macam ni"
    ("body", "A", 22.96, "out", 26.96),     # stop before the second "goreng kunyit"
    ("body", "A", 100.52, "out", 104.70),   # drop the start of "lagi kemanisan"
    ("body", "A", 164.32, "in", 164.46),    # drop "tanyalah"
    ("body", "A", 182.12, "out", 186.76),   # keep "lah" in "kaw sikit lah"
    ("body", "A", 107.76, "in", 107.92),    # drop "lagi" from "kita tak campur lagi"
]
p = sys.argv[1]
d = json.load(open(p))
for lst, src, a, field, v in FIX:
    hit = [s for s in d[lst] if s["src"] == src and abs(s["in"] - a) < 0.01]
    assert hit, (lst, src, a)
    hit[0][field] = v
json.dump(d, open(p, "w"), indent=1, ensure_ascii=False)
print("applied", len(FIX), "fixes")
