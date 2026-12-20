"""Generate the 9:16 edit: index.html and compositions/*.html from tools/cuts.json.

The cut list (tools/edl.py -> tools/snap.py -> tools/cuts.json) is the edit; this script lays the
clips on a 1080x1920 timeline, reframes the 16:9 footage onto whoever is talking, times every
overlay to the word it belongs to (source time -> film time) and builds word-lit subtitles from
the Whisper transcript. Re-run after changing the EDL:  python3 tools/build.py
(The earlier 16:9 version is kept as tools/build_landscape.py.)
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
W, H = 1080, 1920
FPS = 25
F = 1 / FPS
cuts = json.load(open(os.path.join(HERE, "cuts.json")))
WORDS = {"A": json.load(open(os.path.join(ROOT, "transcript", "interview.json"))),
         "B": json.load(open(os.path.join(ROOT, "transcript", "outro.json")))}


def q(t):  # snap to frame grid
    return round(round(t / F) * F, 2)


def merge(lst):
    out = []
    for s in lst:
        if out and out[-1]["src"] == s["src"] and abs(s["in"] - out[-1]["out"]) <= 0.12:
            out[-1]["out"] = s["out"]
            out[-1]["note"] += " / " + s["note"]
            if out[-1]["spk"] != s["spk"]:
                out[-1]["spk"] = "both"
        else:
            out.append(dict(s))
    return out


GRADE = {
    "preset": "deep-contrast", "intensity": 0.5,
    "adjust": {"exposure": 0.03, "contrast": 0.1, "highlights": -0.35, "shadows": 0.1,
               "temperature": 0.06, "vibrance": 0.24},
    "wheels": {"shadows": {"hue": 195, "amount": 0.1, "level": -0.02},
               "highlights": {"hue": 35, "amount": 0.08, "level": 0}},
    "secondaries": [{"key": {"hue": {"center": 100, "range": 35, "softness": 15},
                             "saturation": {"min": 0.1, "max": 1, "softness": 0.08},
                             "luma": {"min": 0.05, "max": 0.9, "softness": 0.08}},
                     "correction": {"saturation": 0.15, "luma": -0.03}}],
    "details": {"vignette": 0.18},
}
GRADE_TITLE = dict(GRADE, details={"vignette": 0.35}, effects={"blur": 0.55})

SRC = {"A": "assets/footage/interview.mp4", "B": "assets/footage/outro.mp4"}
VW = round(H * 16 / 9)  # the 16:9 footage drawn 1920 tall: 3413 px wide


def speaker_x(src, t, spk):
    """Where each person stands, as a fraction of the 16:9 frame's width."""
    if src == "B":
        return {"razak": 0.34, "host": 0.60}.get(spk, 0.47)
    mid = 45.0 <= t < 141.0  # the camera's tighter framing
    pos = {"razak": 0.30 if mid else 0.34, "host": 0.67 if mid else 0.61}
    return pos.get(spk, 0.47)


# Who is talking from a source time on, inside clips the EDL marks "both" (from the transcript).
TURNS = {"A": [(21.20, "host"), (22.00, "razak"), (23.70, "host"),
               (36.08, "host"), (37.70, "razak"),
               (61.92, "host"), (62.96, "razak"),
               (115.08, "host"), (116.24, "razak"),
               (152.96, "host"), (157.95, "razak"),
               (173.76, "razak"), (175.10, "host"), (176.32, "razak")],
         # outro: the host says "korang boleh dapat", Encik Razak answers "di Banglo 289"
         "B": [(5.12, "host"), (6.30, "razak")]}

# Every EDL segment marked with one speaker is a turn too (merged clips keep them).
for seg in cuts["body"] + cuts["hook"]:
    if seg["spk"] in ("host", "razak"):
        TURNS.setdefault(seg["src"], []).append((seg["in"], seg["spk"]))
for v in TURNS.values():
    v.sort()

# ---------------------------------------------------------------- timeline
hook = merge(cuts["hook"])
body = merge(cuts["body"])
TITLE_LEN = 2.4
clips = []
t = 0.0
for i, s in enumerate(hook):
    d = q(s["out"] - s["in"])
    clips.append(dict(s, id=f"hook{i+1}", start=q(t), dur=d, kind="hook"))
    t += d
HOOK_END = q(t)
clips.append(dict(src="A", **{"in": 0.40, "out": 0.40 + TITLE_LEN}, spk="both", note="title plate (muted)",
                  id="titleplate", start=HOOK_END, dur=TITLE_LEN, kind="title"))
t = HOOK_END + TITLE_LEN
BODY_START = q(t)
for i, s in enumerate(body):
    d = q(s["out"] - s["in"])
    clips.append(dict(s, id=f"c{i+1:02d}", start=q(t), dur=d, kind="body"))
    t += d
VIDEO_END = q(t)
END_HOLD = 4.6
TOTAL = q(VIDEO_END + END_HOLD)


def T(src, st, kind="body"):
    """Film time of source time st (first clip of that kind containing it)."""
    for c in clips:
        if c["kind"] == kind and c["src"] == src and c["in"] - 0.05 <= st <= c["out"] + 0.05:
            return q(c["start"] + (st - c["in"]))
    raise ValueError(f"source time {src}:{st} not in the {kind} edit")


# ---------------------------------------------------------------- shared css
FONTS_CSS = """
  --red: #a3201f; --red-deep: #7d1517; --green: #2e5b44; --green-deep: #1f3f2f;
  --cream: #f4dfc0; --paper: #fbf1e1; --ink: #1b1714; --hi: #ffd9a0;
  --font-display: 'Archivo Black', sans-serif; --font-body: 'Inter', sans-serif;
"""
CARD_CSS = """
  .card { position: absolute; font-family: var(--font-body); }
  .zone { left: 120px; right: 180px; text-align: center; }   /* inside the 9:16 safe band */
  .pill { display: inline-flex; align-items: center; gap: 14px; padding: 14px 26px 14px 20px;
          background: var(--paper); color: var(--red); border-radius: 999px;
          font-family: var(--font-display); font-size: 32px; letter-spacing: .02em;
          box-shadow: 0 10px 30px rgba(0,0,0,.28); }
  .pill .dot { width: 16px; height: 16px; border-radius: 50%; background: var(--green); }
  .retro { font-family: var(--font-display); color: var(--cream); line-height: .95;
           text-shadow: 5px 5px 0 var(--red), 10px 10px 0 rgba(0,0,0,.25); }
  .retro em { font-style: normal; color: var(--hi); }
  .glass { background: rgba(20,18,16,.74); backdrop-filter: blur(18px); border-radius: 26px;
           border: 1px solid rgba(244,223,192,.18); box-shadow: 0 18px 50px rgba(0,0,0,.35); }
  .kicker { font-family: var(--font-body); font-weight: 900; letter-spacing: .16em; font-size: 30px;
            text-transform: uppercase; color: var(--hi); }
  .rule { height: 4px; background: var(--red); margin: 14px auto 10px; border-radius: 2px; width: 100%; }
"""
Z_TOP = 820      # top of the card zone (chest height, between the faces and the subtitles)
Z_BIG = 700      # big kinetic words


def scene(cid, start, dur, body_html, css, js, kind="graphics"):
    html = f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; {FONTS_CSS} }}
{CARD_CSS}
{css}
  </style>
  <div id="root" data-composition-id="{cid}" data-width="{W}" data-height="{H}" data-layout-allow-overlap>
{body_html}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{js}
    window.__timelines["{cid}"] = tl;
  </script>
</template>
"""
    open(os.path.join(ROOT, "compositions", f"{cid}.html"), "w").write(html)
    return dict(id=cid, start=q(start), dur=q(dur), kind=kind)


def L(t, s0):
    return round(t - s0, 2)


scenes, sfx = [], []


def add_sfx(name, file, t, vol=0.4):
    sfx.append((name, file, q(max(0, t)), vol))


def bigword(cid, html_, t_in, t_out, s0, size=118, top=Z_BIG, lane=2):
    h_ = [f'    <div id="{cid}" class="clip card zone" data-start="{L(t_in, s0)}" data-duration="{round(t_out - t_in, 2)}" data-track-index="{lane}" style="top:{top}px">'
          f'<div id="{cid}-t" class="retro" style="font-size:{size}px">{html_}</div></div>']
    j_ = [f'    tl.fromTo("#{cid}-t", {{opacity:0, scale:1.3, filter:"blur(12px)"}}, {{opacity:1, scale:1, filter:"blur(0px)", duration:.32, ease:"expo.out"}}, {L(t_in, s0)});',
          f'    tl.to("#{cid}-t", {{opacity:0, filter:"blur(8px)", duration:.18, ease:"power3.in"}}, {L(t_out - 0.22, s0)});']
    return h_, j_


# ================================================================= HOOK + TITLE
s0 = 0.0
h = [c for c in clips if c["kind"] == "hook"]
bh = [f'    <div id="hk-kick" class="clip card zone" data-start="0" data-duration="{HOOK_END:.2f}" data-track-index="1" style="top:300px">'
      f'<span class="kicker" id="hk-kick-t" style="color:var(--cream)">Dari sangkar Sungai Pahang</span></div>']
js = ['    tl.fromTo("#hk-kick-t", {opacity:0, y:-12}, {opacity:.95, y:0, duration:.8, ease:"expo.out"}, 0.05);']
for k, (txt, c, sz) in enumerate(zip(["IKAN<br><em>RARE?</em>", "SUSAH NAK<br><em>DAPAT!</em>", "RASA<br><em>MANIS</em>"], h, (150, 106, 150))):
    ts = c["start"] + (0.15 if k == 0 else 0.1)
    end = c["start"] + c["dur"]
    hh, jj = bigword(f"hk{k+1}", txt, ts, end, s0, sz)
    bh += hh; js += jj
    add_sfx(f"sfx-hook{k+1}", "whoosh-short.mp3" if k % 2 else "whoosh.mp3", ts - 0.06, 0.45)
tt = HOOK_END
bh.append(f'''    <div id="ttl" class="clip card" data-start="{L(tt, s0)}" data-duration="{TITLE_LEN}" data-track-index="2" style="inset:0">
      <div id="ttl-flash" style="position:absolute;inset:0;background:#fff8ec;opacity:0"></div>
      <div id="ttl-wrap" class="zone" style="position:absolute;top:560px">
        <img id="ttl-logo" src="assets/img/logo-pesta-ikan.png" style="width:780px;filter:drop-shadow(0 24px 40px rgba(0,0,0,.45))" alt="Pesta Ikan Segar Sungai Pahang">
        <div id="ttl-sub" class="kicker" style="margin-top:18px;color:var(--cream)">Bersama Encik Razak, Pekan</div>
      </div>
    </div>''')
js += [f'    tl.fromTo("#ttl-flash", {{opacity:.85}}, {{opacity:0, duration:.35, ease:"power2.out"}}, {L(tt, s0)});',
       f'    tl.fromTo("#ttl-logo", {{opacity:0, scale:1.25, filter:"blur(16px) drop-shadow(0 24px 40px rgba(0,0,0,.45))"}}, {{opacity:1, scale:1, filter:"blur(0px) drop-shadow(0 24px 40px rgba(0,0,0,.45))", duration:.55, ease:"expo.out"}}, {L(tt, s0)});',
       f'    tl.fromTo("#ttl-sub", {{opacity:0, y:14}}, {{opacity:.95, y:0, duration:.5, ease:"power3.out"}}, {L(tt + 0.3, s0)});',
       f'    tl.to("#ttl-wrap", {{opacity:0, scale:.94, filter:"blur(10px)", duration:.25, ease:"power3.in"}}, {L(tt + TITLE_LEN - 0.3, s0)});']
add_sfx("sfx-title-swell", "whoosh-cinematic.mp3", tt - 5.0, 0.35)
add_sfx("sfx-title-hit", "impact-bass-1.mp3", tt + 0.04, 0.6)
scenes.append(scene("hook", s0, BODY_START, "\n".join(bh), "", "\n".join(js)))

# ================================================================= INTRO (who + numbers)
s0 = BODY_START
t_loc = s0 + 0.3
t_bang = T("A", 9.5)
t_raz = T("A", 15.34)
t_25 = T("A", 22.28)
t_80 = T("A", 31.36)
t_end = T("A", 35.3)
bh = [f'''    <div id="in-loc" class="clip card zone" data-start="{L(t_loc, s0)}" data-duration="{round(t_bang - t_loc + 1.6, 2)}" data-track-index="1" style="top:{Z_TOP + 80}px">
      <div id="in-loc-p" class="pill"><span class="dot"></span>SANGKAR IKAN &middot; PEKAN</div><br>
      <div id="in-bang" class="pill" style="margin-top:16px;background:var(--red);color:var(--cream)">SUPPLIER BANGLO289</div>
    </div>''',
      f'''    <div id="in-lt" class="clip card zone" data-start="{L(t_raz - 0.1, s0)}" data-duration="{round(t_25 - t_raz - 0.3, 2)}" data-track-index="1" style="top:{Z_TOP + 60}px">
      <div id="in-lt-name" style="font-family:var(--font-display);font-size:84px;color:var(--cream);line-height:1;text-shadow:5px 5px 0 var(--red)">ENCIK RAZAK</div>
      <div id="in-lt-bar" style="width:220px;height:6px;background:var(--cream);margin:18px auto 16px;border-radius:3px"></div>
      <div id="in-lt-role" style="display:inline-block;padding:10px 20px;background:var(--green);color:var(--cream);font-weight:800;font-size:34px;border-radius:8px">Penternak Ikan Sangkar &middot; Pekan</div>
    </div>''',
      f'''    <div id="in-25" class="clip card zone" data-start="{L(t_25 - 0.05, s0)}" data-duration="{round(t_80 - t_25 - 1.0, 2)}" data-track-index="2" style="top:{Z_TOP}px">
      <div id="in-25-n" class="retro statn"><span id="in-25-v">25</span></div>
      <div id="in-25-l" class="statl">TAHUN PENGALAMAN</div>
    </div>''',
      f'''    <div id="in-80" class="clip card zone" data-start="{L(t_80 - 0.05, s0)}" data-duration="{round(t_end - t_80 + 0.6, 2)}" data-track-index="2" style="top:{Z_TOP}px">
      <div id="in-80-n" class="retro statn">&plusmn;<span id="in-80-v">80</span></div>
      <div id="in-80-l" class="statl">SANGKAR IKAN</div>
    </div>''']
js = [f'    tl.fromTo("#in-loc-p", {{opacity:0, y:30}}, {{opacity:1, y:0, duration:.5, ease:"expo.out"}}, {L(t_loc, s0)});',
      f'    tl.fromTo("#in-bang", {{opacity:0, scale:.6}}, {{opacity:1, scale:1, duration:.45, ease:"back.out(1.6)"}}, {L(t_bang, s0)});',
      f'    tl.to("#in-loc", {{opacity:0, duration:.3, ease:"power2.in"}}, {L(t_bang + 1.25, s0)});',
      f'    tl.fromTo("#in-lt-name", {{opacity:0, y:24, filter:"blur(8px)"}}, {{opacity:1, y:0, filter:"blur(0px)", duration:.45, ease:"expo.out"}}, {L(t_raz - 0.1, s0)});',
      f'    tl.fromTo("#in-lt-bar", {{scaleX:0}}, {{scaleX:1, duration:.4, ease:"expo.out"}}, {L(t_raz + 0.1, s0)});',
      f'    tl.fromTo("#in-lt-role", {{opacity:0, clipPath:"inset(0 100% 0 0)"}}, {{opacity:1, clipPath:"inset(0 0% 0 0)", duration:.5, ease:"power3.out"}}, {L(t_raz + 0.25, s0)});',
      f'    tl.to("#in-lt", {{opacity:0, y:12, duration:.3, ease:"power2.in"}}, {L(t_25 - 0.75, s0)});']
for key, ts, nv, te in (("25", t_25, 25, t_80 - 1.0), ("80", t_80, 80, t_end + 0.6)):
    js += [f'    tl.fromTo("#in-{key}-n", {{opacity:0, scale:.5, rotation:-6}}, {{opacity:1, scale:1, rotation:0, duration:.55, ease:"back.out(1.7)"}}, {L(ts, s0)});',
           f'    tl.fromTo("#in-{key}-v", {{textContent:0}}, {{textContent:{nv}, duration:.8, ease:"power2.out", snap:{{textContent:1}}}}, {L(ts, s0)});',
           f'    tl.fromTo("#in-{key}-l", {{opacity:0, y:16}}, {{opacity:1, y:0, duration:.4, ease:"power3.out"}}, {L(ts + 0.2, s0)});',
           f'    tl.to("#in-{key}", {{opacity:0, scale:.92, filter:"blur(6px)", duration:.25, ease:"power3.in"}}, {L(te - 0.3, s0)});']
    add_sfx(f"sfx-stat{key}", "pop.mp3", ts + 0.04, 0.5)
add_sfx("sfx-lt", "whoosh-short.mp3", t_raz - 0.12, 0.3)
add_sfx("sfx-bang", "pop.mp3", t_bang + 0.04, 0.35)
scenes.append(scene("intro", s0, t_end + 0.8 - s0, "\n".join(bh), """
  .statn { font-size: 200px; }
  .statl { margin-top: 10px; font-family: var(--font-display); font-size: 40px; color: var(--ink);
           background: var(--paper); display: inline-block; padding: 8px 22px; border-radius: 8px; }
""", "\n".join(js)))

# ================================================================= FISH LIST (chips)
fish = [("Patin Buah", T("A", 55.52)), ("Jelawat", T("A", 57.88)), ("Kerai", T("A", 58.40)),
        ("Tapah", T("A", 60.22)), ("Baung", T("A", 61.02)), ("Lampam", T("A", 77.94)), ("Tengalan", T("A", 80.76))]
s0 = q(T("A", 53.86) - 0.2)
f_end = T("A", 81.8) + 0.9
bh = [f'    <div id="fs-panel" class="clip card zone" data-start="{L(s0 + 0.15, s0)}" data-duration="{round(f_end - s0 - 0.15, 2)}" data-track-index="1" style="top:{Z_TOP}px">',
      '      <div id="fs-head" class="kicker" style="color:var(--cream);text-shadow:0 2px 12px rgba(0,0,0,.6)">Ikan di sangkar</div>',
      '      <div id="fs-rule" class="rule" style="width:180px"></div>',
      '      <div class="chips">']
js = [f'    tl.fromTo("#fs-head", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:.5, ease:"expo.out"}}, {L(s0 + 0.15, s0)});',
      f'    tl.fromTo("#fs-rule", {{scaleX:0}}, {{scaleX:1, duration:.5, ease:"power3.out"}}, {L(s0 + 0.35, s0)});']
for k, (name, ts) in enumerate(fish):
    fid = f"fs-{k+1}"
    bh.append(f'        <div id="{fid}" class="chip"><span class="fdot"></span>{name}</div>')
    js.append(f'    tl.fromTo("#{fid}", {{opacity:0, scale:.5, y:20}}, {{opacity:1, scale:1, y:0, duration:.4, ease:"back.out(1.8)"}}, {L(ts, s0)});')
    add_sfx(f"sfx-fish{k+1}", "pop.mp3" if k % 2 == 0 else "click-soft.mp3", ts + 0.04, 0.38 if k % 2 == 0 else 0.55)
bh += ["      </div>", "    </div>"]
js.append(f'    tl.to("#fs-panel", {{opacity:0, y:20, duration:.3, ease:"power3.in"}}, {L(f_end - 0.35, s0)});')
scenes.append(scene("fish", s0, f_end - s0, "\n".join(bh), """
  .chips { display: flex; flex-wrap: wrap; justify-content: center; gap: 14px; }
  .chip { display: inline-flex; align-items: center; gap: 12px; padding: 12px 22px; border-radius: 999px;
          background: rgba(20,18,16,.78); border: 2px solid rgba(244,223,192,.25);
          font-family: var(--font-display); font-size: 38px; color: var(--paper); box-shadow: 0 10px 24px rgba(0,0,0,.3); }
  .fdot { width: 14px; height: 14px; border-radius: 50%; background: #5fae84; }
""", "\n".join(js)))

# ================================================================= CARE (challenges, feed, taste)
s0 = q(T("A", 88.72) - 0.1)
t_susah = T("A", 94.10)
t_air, t_hujan, t_mati = T("A", 97.06), T("A", 101.36), T("A", 105.92)
t_air_end = T("A", 106.30) + 0.3
t_feed, t_2x = T("A", 110.80), T("A", 114.16)
t_feed_end = T("A", 118.9)
t_prot, t_besar = T("A", 136.12), T("A", 139.76)
t_prot_end = T("A", 140.2) + 0.4
t_sedap, t_manis = T("A", 149.54), T("A", 150.84)
t_sihat, t_kawal = T("A", 154.06), T("A", 156.74)
c_end = T("A", 158.40) + 0.5


def listcard(cid, title, items, t_in, t_out):
    """A glass card whose rows arrive on the words that say them."""
    h_ = [f'    <div id="{cid}" class="clip card glass listc" data-start="{L(t_in, s0)}" data-duration="{round(t_out - t_in, 2)}" data-track-index="1" style="top:{Z_TOP}px">',
          f'      <div id="{cid}-h" class="kicker">{title}</div>',
          f'      <div id="{cid}-r" class="rule"></div>']
    j_ = [f'    tl.fromTo("#{cid}", {{opacity:0, y:40}}, {{opacity:1, y:0, duration:.5, ease:"expo.out"}}, {L(t_in, s0)});',
          f'    tl.fromTo("#{cid}-r", {{scaleX:0}}, {{scaleX:1, duration:.45, ease:"power3.out"}}, {L(t_in + 0.2, s0)});']
    for k, (txt, ts) in enumerate(items):
        iid = f"{cid}-{k+1}"
        h_.append(f'      <div id="{iid}" class="row"><span class="num">{k+1:02d}</span><span>{txt}</span></div>')
        j_.append(f'    tl.fromTo("#{iid}", {{opacity:0, y:18, filter:"blur(6px)"}}, {{opacity:1, y:0, filter:"blur(0px)", duration:.4, ease:"expo.out"}}, {L(ts, s0)});')
        add_sfx(f"sfx-{iid}", "click-soft.mp3" if k % 2 else "pop.mp3", ts + 0.04, 0.5 if k % 2 else 0.36)
    h_.append("    </div>")
    j_.append(f'    tl.to("#{cid}", {{opacity:0, y:30, duration:.3, ease:"power3.in"}}, {L(t_out - 0.32, s0)});')
    return h_, j_


bh, js = [], []
for hh, jj in (
    bigword("cr-susah", 'NAMPAK MUDAH,<br>TAPI <em>SUSAH!</em>', t_susah - 0.15, T("A", 94.74) + 0.7, s0, 80),
    listcard("cr-air", "Cabaran &middot; Air", [("Air tak menentu", t_air), ("Hujan &rarr; air keruh", t_hujan), ("Risiko ikan mati", t_mati)], t_air - 0.25, t_air_end + 0.9),
    listcard("cr-feed", "Pemakanan", [("2&times; sehari", t_2x), ("Pagi &amp; malam", t_2x + 0.7)], max(t_feed - 0.1, t_air_end + 1.0), t_feed_end),
    listcard("cr-pel", "Kesan pelet", [("Protein seimbang", t_prot), ("Cepat membesar", t_besar)], t_prot - 0.3, t_prot_end),
    bigword("cr-manis", 'SEDAP &amp;<br><em>MANIS</em>', t_sedap - 0.1, T("A", 151.24) + 0.25, s0, 130),
    listcard("cr-sihat", "Kenapa pelet", [("Tumbesaran lebih sihat", t_sihat), ("Pemakanan terkawal", t_kawal)], t_sihat - 0.3, c_end),
):
    bh += hh; js += jj
add_sfx("sfx-susah", "whoosh.mp3", t_susah - 0.2, 0.4)
add_sfx("sfx-manis", "sparkle.mp3", t_manis - 0.1, 0.45)
scenes.append(scene("care", s0, c_end - s0, "\n".join(bh), """
  .listc { left: 120px; right: 180px; padding: 26px 34px 16px; text-align: left; }
  .listc .kicker { text-align: center; }
  .row { display: flex; align-items: baseline; gap: 18px; padding: 10px 0; font-family: var(--font-display);
         font-size: 40px; color: var(--paper); border-bottom: 1px solid rgba(244,223,192,.12); }
  .row .num { font-family: var(--font-body); font-weight: 900; font-size: 28px; color: var(--hi); letter-spacing: .1em; }
""", "\n".join(js)))

# ================================================================= RARE
s0 = q(T("A", 162.22) - 0.2)
t_rare = T("A", 163.36)
t_tem = T("A", 167.34)
t_ten = T("A", 172.52)
t_ker = T("A", 175.68)
t_mus = T("A", 179.0)
r_end = T("A", 179.76) + 0.35
hh, jj = bigword("rr-ch", 'IKAN <em>RARE</em>', t_rare - 0.1, t_tem - 0.1, s0, 140)
bh = hh + [f'''    <div id="rr-card" class="clip card glass" data-start="{L(t_tem - 0.1, s0)}" data-duration="{round(r_end - t_tem + 0.1, 2)}" data-track-index="1" style="top:{Z_TOP}px;left:120px;right:180px;padding:26px 30px 18px">
      <div class="kicker" style="text-align:center">Susah nak jumpa</div>
      <div id="rr-r" class="rule"></div>
      <div id="rr-1" class="rare"><span>TEMOLEH</span><span class="tag">paling rare</span></div>
      <div id="rr-2" class="rare"><span>TENGALAN</span></div>
      <div id="rr-3" class="rare"><span>KERAI</span></div>
    </div>''',
           f'''    <div id="rr-mus" class="clip card zone" data-start="{L(t_mus - 0.15, s0)}" data-duration="{round(r_end - t_mus + 0.15, 2)}" data-track-index="2" style="top:330px">
      <div id="rr-mus-t" class="stamp">IKUT MUSIM</div>
    </div>''']
js = jj + [f'    tl.fromTo("#rr-card", {{opacity:0, y:40}}, {{opacity:1, y:0, duration:.5, ease:"expo.out"}}, {L(t_tem - 0.1, s0)});',
           f'    tl.fromTo("#rr-r", {{scaleX:0}}, {{scaleX:1, duration:.45, ease:"power3.out"}}, {L(t_tem + 0.1, s0)});']
for k, ts in enumerate((t_tem, t_ten, t_ker)):
    js.append(f'    tl.fromTo("#rr-{k+1}", {{opacity:0, x:30, filter:"blur(6px)"}}, {{opacity:1, x:0, filter:"blur(0px)", duration:.4, ease:"expo.out"}}, {L(ts, s0)});')
    add_sfx(f"sfx-rare{k+1}", "ping.mp3" if k == 0 else ("pop.mp3" if k == 1 else "click-soft.mp3"), ts + 0.04, 0.35 if k == 0 else 0.4)
js += [f'    tl.fromTo("#rr-mus-t", {{opacity:0, scale:1.8, rotation:-8}}, {{opacity:1, scale:1, rotation:-4, duration:.35, ease:"back.out(2)"}}, {L(t_mus - 0.15, s0)});',
       f'    tl.to(["#rr-card", "#rr-mus-t"], {{opacity:0, duration:.25, ease:"power2.in"}}, {L(r_end - 0.3, s0)});']
add_sfx("sfx-rare-ch", "whoosh.mp3", t_rare - 0.16, 0.4)
add_sfx("sfx-musim", "impact-bass-2.mp3", t_mus - 0.6, 0.3)
scenes.append(scene("rare", s0, r_end - s0, "\n".join(bh), """
  .rare { display: flex; align-items: center; justify-content: space-between; padding: 10px 0;
          font-family: var(--font-display); font-size: 44px; color: var(--paper); border-bottom: 1px solid rgba(244,223,192,.12); }
  .rare .tag { font-family: var(--font-body); font-weight: 900; font-size: 28px; letter-spacing: .04em; text-transform: uppercase;
               background: var(--red); color: var(--cream); padding: 6px 12px; border-radius: 8px; }
  .stamp { display: inline-block; font-family: var(--font-display); font-size: 92px; color: var(--red);
           background: var(--paper); padding: 10px 34px; border: 6px solid var(--red); border-radius: 14px;
           box-shadow: 0 16px 40px rgba(0,0,0,.35); }
""", "\n".join(js)))

# ================================================================= OUTRO + PROMO END CARD
b = [c for c in clips if c["src"] == "B"]
s0 = b[0]["start"]
t_jauh = T("B", 1.4)
t_b289 = T("B", 6.6)
t_promo = T("B", 7.7)
hh1, jj1 = bigword("en-jauh", 'TAK PAYAH<br>JAUH-JAUH KE<br><em>PEKAN!</em>', t_jauh, b[0]["start"] + b[0]["dur"], s0, 92, 720)
t_razak289 = T("B", 6.30)  # cut to Encik Razak as he says "di Banglo 289"
hh2, jj2 = bigword("en-b289", 'DI <em>BANGLO289</em><br>KL', t_razak289, t_promo, s0, 100)
bh = hh1 + hh2 + [f'''    <div id="en-card" class="clip card" data-start="{L(t_promo, s0)}" data-duration="{round(TOTAL - t_promo, 2)}" data-track-index="1" style="inset:0">
      <div id="en-bg" class="paper"></div>
      <div id="en-stripe" style="position:absolute;left:0;right:0;bottom:0;height:28px;background:linear-gradient(90deg,var(--red) 0 50%,var(--green) 50% 100%)"></div>
      <img id="en-logo" src="assets/img/logo-pesta-ikan.png" alt="Pesta Ikan Segar Sungai Pahang" style="position:absolute;left:120px;top:320px;width:780px">
      <div id="en-info" class="zone" style="position:absolute;top:880px">
        <div id="en-date" class="edate"><span data-var-text="eventDate">25 &ndash; 27 DIS 2026</span></div>
        <div id="en-venue" class="evenue"><span class="pin"></span><span data-var-text="venue">Banglo289, Jalan Raja Chulan, Kuala Lumpur</span></div>
      </div>
      <img id="en-b289img" src="assets/img/banglo289.png" alt="Banglo289" class="eimg">
    </div>''']
js = jj1 + jj2 + [
    f'    tl.fromTo("#en-bg", {{clipPath:"circle(0% at 50% 50%)"}}, {{clipPath:"circle(75% at 50% 50%)", duration:.7, ease:"power3.inOut"}}, {L(t_promo, s0)});',
    f'    tl.fromTo("#en-stripe", {{scaleX:0, transformOrigin:"0 50%"}}, {{scaleX:1, duration:.6, ease:"power3.out"}}, {L(t_promo + 0.5, s0)});',
    f'    tl.fromTo("#en-logo", {{opacity:0, scale:1.2, filter:"blur(14px)"}}, {{opacity:1, scale:1, filter:"blur(0px)", duration:.6, ease:"expo.out"}}, {L(t_promo + 0.45, s0)});',
    f'    tl.fromTo("#en-date", {{opacity:0, y:24}}, {{opacity:1, y:0, duration:.5, ease:"expo.out"}}, {L(t_promo + 0.95, s0)});',
    f'    tl.fromTo("#en-venue", {{opacity:0, y:24}}, {{opacity:1, y:0, duration:.5, ease:"expo.out"}}, {L(t_promo + 1.25, s0)});',
    f'    tl.fromTo("#en-b289img", {{opacity:0, scale:.5, rotation:-14}}, {{opacity:1, scale:1, rotation:-4, duration:.55, ease:"back.out(1.7)"}}, {L(t_promo + 1.5, s0)});']
add_sfx("sfx-jauh", "whoosh-short.mp3", t_jauh - 0.06, 0.35)
add_sfx("sfx-b289", "whoosh.mp3", t_razak289 - 0.06, 0.4)
add_sfx("sfx-riser", "riser.mp3", t_promo + 0.45 - 10.03, 0.22)
add_sfx("sfx-promo-hit", "impact-bass-1.mp3", t_promo + 0.49, 0.6)
add_sfx("sfx-date", "pop.mp3", t_promo + 0.99, 0.4)
add_sfx("sfx-venue", "click-soft.mp3", t_promo + 1.29, 0.5)
add_sfx("sfx-b289img", "pop.mp3", t_promo + 1.54, 0.4)
scenes.append(scene("endcard", s0, TOTAL - s0, "\n".join(bh), """
  .paper { position: absolute; inset: 0; background: radial-gradient(120% 80% at 50% 38%, #fff6e8 0%, var(--cream) 60%, #e8c99d 100%); }
  .edate { display: inline-block; font-family: var(--font-display); font-size: 66px; color: var(--paper);
           background: var(--red); padding: 12px 34px; border-radius: 14px; box-shadow: 6px 6px 0 var(--red-deep); }
  .evenue { margin-top: 30px; display: flex; justify-content: center; align-items: flex-start; gap: 16px;
            font-family: var(--font-display); font-size: 44px; line-height: 1.15; color: var(--green-deep); }
  .evenue .pin { flex: none; margin-top: 8px; width: 30px; height: 30px; border-radius: 50% 50% 50% 0; transform: rotate(-45deg); background: var(--red); }
  .eimg { position: absolute; left: 350px; top: 1110px; width: 320px; border-radius: 18px; box-shadow: 0 18px 40px rgba(0,0,0,.3); }
""", "\n".join(js)))
END_CARD_START = t_promo

# ================================================================= STICKERS (top corners, while the video runs)
s0 = BODY_START
st_end = END_CARD_START
bh = [f'''    <div id="stk-l" class="clip card" data-start="0.2" data-duration="{round(st_end - s0 - 0.2, 2)}" data-track-index="1" style="left:60px;top:150px">
      <img id="stk-l-i" src="assets/img/logo-pesta-ikan.png" alt="Pesta Ikan Segar Sungai Pahang" class="stk" style="width:280px">
    </div>''',
      f'''    <div id="stk-r" class="clip card" data-start="0.45" data-duration="{round(st_end - s0 - 0.45, 2)}" data-track-index="2" style="right:60px;top:150px">
      <img id="stk-r-i" src="assets/img/banglo289.png" alt="Banglo289" class="stk stk-photo" style="width:250px">
    </div>''']
js = ['    tl.fromTo("#stk-l-i", {opacity:0, scale:.3, rotation:-24}, {opacity:1, scale:1, rotation:-5, duration:.6, ease:"back.out(1.8)"}, 0.2);',
      '    tl.fromTo("#stk-r-i", {opacity:0, scale:.3, rotation:22}, {opacity:1, scale:1, rotation:5, duration:.6, ease:"back.out(1.8)"}, 0.45);',
      f'    tl.to(["#stk-l-i", "#stk-r-i"], {{opacity:0, scale:.6, duration:.25, ease:"power3.in"}}, {L(st_end - 0.3, s0)});']
add_sfx("sfx-stk-l", "pop.mp3", s0 + 0.24, 0.35)
add_sfx("sfx-stk-r", "pop.mp3", s0 + 0.49, 0.3)
scenes.append(scene("stickers", s0, st_end - s0, "\n".join(bh), """
  .stk { display: block; filter: drop-shadow(0 10px 18px rgba(0,0,0,.4)); }
  .stk-photo { border-radius: 16px; }
""", "\n".join(js)))

# ================================================================= SUBTITLES
FIX = {"pertenak": "Penternak", "sangka": "sangkar", "sari": "sehari", "tinggalan": "tengalan",
       "tenggalan": "tengalan", "jelawa": "jelawat", "kagil": "Cargill", "teepee": "TP", "syedmon": "Syedmon"}


def words_in(src, a, b):
    out = []
    for si, seg in enumerate(WORDS[src]):
        for w in seg["words"]:
            mid = (w["s"] + w["e"]) / 2
            if mid < b and w["e"] - a >= 0.08 and w["s"] >= a - 0.15 and w["e"] - w["s"] >= 0.03:
                out.append(dict(w, seg=si))
    # transcript fixes
    res = []
    for i, w in enumerate(out):
        txt = w["w"].strip()
        core = re.sub(r"[^\w-]", "", txt).lower()
        if core in ("bangalore", "banglo"):
            txt = "Banglo289" + ("" if not out[i + 1:] or out[i + 1]["w"].strip() != "289" else "")
            if out[i + 1:] and re.sub(r"\D", "", out[i + 1]["w"]) == "289":
                out[i + 1]["skip"] = True
        elif core in FIX:
            txt = re.sub(re.escape(re.sub(r"[^\w-]", "", txt)), FIX[core], txt)
        if w.get("skip"):
            continue
        txt = txt.replace("...", "…")
        if txt.startswith("-") and res:  # "ikan -ikan" -> "ikan-ikan"
            res[-1]["w"] += txt
            res[-1]["e"] = w["e"]
            continue
        res.append(dict(w, w=txt))
    return res


groups = []
for c in clips:
    if c["kind"] == "title":
        continue
    ws = words_in(c["src"], c["in"], c["out"])
    cur = []
    for i, w in enumerate(ws):
        t0 = q(c["start"] + max(0.0, w["s"] - c["in"]))
        t1 = q(min(c["start"] + c["dur"], c["start"] + (w["e"] - c["in"])))
        w2 = dict(text=w["w"], s=t0, e=max(t1, t0 + 0.08), seg=w["seg"], src_e=w["e"])
        turn = cur and any(cur[-1]["src_e"] - 0.1 <= ts <= w["s"] + 0.05 for ts, _ in TURNS.get(c["src"], []))
        gap = cur and (w2["s"] - cur[-1]["e"] >= 0.25 or w2["seg"] != cur[-1]["seg"] or turn)
        chars = sum(len(x["text"]) + 1 for x in cur) + len(w2["text"])
        if cur and (gap or len(cur) >= 4 or chars > 24 or re.search(r"[.?!]$", cur[-1]["text"])):
            groups.append(cur); cur = []
        cur.append(w2)
    if cur:
        groups.append(cur)

# fold one-word leftovers ("Pekan", "lah") back into the line they belong to
folded = []
for g in groups:
    if folded and len(g) == 1 and g[0]["seg"] == folded[-1][-1]["seg"] and g[0]["s"] - folded[-1][-1]["e"] < 0.3 \
            and sum(len(x["text"]) + 1 for x in folded[-1]) + len(g[0]["text"]) <= 32:
        folded[-1] = folded[-1] + g
    else:
        folded.append(g)
groups = folded

cap_html, cap_js = [], []
for gi, g in enumerate(groups):
    g0 = max(0.1, g[0]["s"] - 0.05)
    nxt = groups[gi + 1][0]["s"] - 0.05 if gi + 1 < len(groups) else TOTAL
    g1 = min(g[-1]["e"] + 0.25, nxt, END_CARD_START)
    if g1 - g0 < 0.3:
        g1 = min(g0 + 0.3, nxt)
    gid = f"cap{gi+1:03d}"
    spans = "".join(f'<span id="{gid}w{k}" class="w">{w["text"].rstrip(",")}</span> ' for k, w in enumerate(g))
    cap_html.append(f'    <div id="{gid}" class="clip cap" data-start="{g0:.2f}" data-duration="{g1 - g0:.2f}" data-track-index="1"><div class="capbox">{spans.strip()}</div></div>')
    for k, w in enumerate(g):
        cap_js.append(f'    tl.fromTo("#{gid}w{k}", {{color:"#ffffff"}}, {{color:"#ffd9a0", duration:.08, ease:"none"}}, {min(max(w["s"], g0), g1 - 0.1):.2f});')
scenes.append(scene("captions", 0, TOTAL, "\n".join(cap_html), """
  .cap { position: absolute; left: 120px; right: 180px; bottom: 470px; text-align: center; }
  .capbox { display: inline-block; padding: 10px 22px 12px; border-radius: 16px; background: rgba(0,0,0,.38);
            font-family: var(--font-display); font-size: 54px; line-height: 1.12; color: #fff;
            text-shadow: 0 3px 0 rgba(0,0,0,.55); }
""", "\n".join(cap_js), kind="captions"))

# ================================================================= ROOT
def speaker_at(src, st, default):
    turns = [x for x in TURNS.get(src, []) if st - 0.3 <= x[0] <= st + 0.01]
    return turns[-1][1] if turns else default


def frame_set(t_film, sc, sx, oy=0.3):
    wv, hv = VW * sc, H * sc
    x = min(0, max(W - wv, W / 2 - sx * wv))
    y = -(hv - H) * oy
    return f'      tl.set("#frame", {{x:{x:.0f}, y:{y:.0f}, scale:{sc}}}, {t_film:.2f});'


vids, sets = [], []
k = 0
for c in clips:
    g = GRADE_TITLE if c["kind"] == "title" else GRADE
    audio = 'muted' if c["kind"] == "title" else 'data-has-audio="true" data-volume="1" data-fade-in="0.03" data-fade-out="0.03"'
    vids.append(f'        <video id="{c["id"]}" class="clip" src="{SRC[c["src"]]}" data-start="{c["start"]:.2f}" data-duration="{c["dur"]:.2f}" '
                f'data-media-start="{c["in"]:.2f}" data-track-index="0" {audio} playsinline '
                f"data-color-grading='{json.dumps(g, separators=(',', ':'))}'></video>"
                f'<!-- {c["note"]} -->')
    if c["kind"] == "title":
        sets.append(frame_set(c["start"], 1.0, 0.47))
        continue
    sc = 1.0 if c["kind"] == "body" and k % 2 == 0 else 1.12  # alternate the size so cuts read as edits
    if c["kind"] == "hook":
        sc = 1.18
    spk = speaker_at(c["src"], c["in"], c["spk"])
    sets.append(frame_set(c["start"], sc, speaker_x(c["src"], c["in"], spk)))
    # turn changes inside the clip: reframe onto the new speaker
    for st, who in TURNS.get(c["src"], []):
        if c["in"] + 0.2 < st < c["out"] - 0.2:
            sets.append(frame_set(q(c["start"] + st - c["in"]), sc, speaker_x(c["src"], st, who)))
    if c["kind"] == "body":
        k += 1
sets.sort(key=lambda s: float(s.rsplit(",", 1)[1].strip(" );")))

hosts = []
for s in scenes:
    lane = {"stickers": 2, "captions": 3}.get(s["id"], 1)
    z = {"stickers": 20, "captions": 30}.get(s["id"], 10)
    hosts.append(f'      <div id="{s["id"]}" data-composition-id="{s["id"]}" data-composition-src="compositions/{s["id"]}.html" '
                 f'data-start="{s["start"]:.2f}" data-duration="{s["dur"]:.2f}" data-track-index="{lane}" '
                 f'data-track-kind="{s["kind"]}" data-width="{W}" data-height="{H}" style="z-index:{z}"></div>')
auds, busy = [], []
DUR = {"riser.mp3": 10.03, "whoosh-cinematic.mp3": 5.54, "impact-bass-1.mp3": 2.12, "impact-bass-2.mp3": 2.59,
       "sparkle.mp3": 1.8, "ping.mp3": 1.32, "whoosh.mp3": 0.57, "whoosh-short.mp3": 0.57, "click-soft.mp3": 0.37}
for name, file, ts, vol in sorted(sfx, key=lambda x: x[2]):
    dur = DUR.get(file, 0.72)
    ln = 4
    while any(e > ts and l == ln for e, l in busy):
        ln += 1
    busy.append((ts + dur, ln))
    auds.append(f'      <audio id="{name}" class="clip" src="assets/sfx/{file}" data-start="{ts:.2f}" data-duration="{dur}" data-track-index="{ln}" data-volume="{vol}"></audio>')

variables = json.dumps([
    {"id": "eventDate", "type": "string", "label": "Tarikh", "default": "25 – 27 DIS 2026"},
    {"id": "venue", "type": "string", "label": "Lokasi", "default": "Banglo289, Jalan Raja Chulan, Kuala Lumpur"},
], ensure_ascii=False)

index = f"""<!doctype html>
<html lang="ms" data-composition-variables='{variables}'>
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: #000; }}
      #root {{ width: 100%; height: 100%; position: relative; overflow: hidden; }}
      #edit {{ position: absolute; inset: 0; overflow: hidden; z-index: 1; }}
      #frame {{ position: absolute; left: 0; top: 0; width: {VW}px; height: {H}px; transform-origin: 0 0; }}
      #frame video {{ position: absolute; left: 0; top: 0; width: {VW}px; height: {H}px; object-fit: cover; }}
    </style>
  </head>
  <body>
    <!-- Pesta Ikan Segar Sungai Pahang: 9:16 interview edit. Generated by tools/build.py from tools/cuts.json -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL:.2f}" data-width="{W}" data-height="{H}">
      <div id="edit" data-layout-allow-overflow><div id="frame" data-layout-allow-overflow>
{chr(10).join(vids)}
      </div></div>
{chr(10).join(hosts)}
{chr(10).join(auds)}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
{chr(10).join(sets)}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
os.makedirs(os.path.join(ROOT, "compositions"), exist_ok=True)
open(os.path.join(ROOT, "index.html"), "w").write(index)
print(f"9:16 · hook end {HOOK_END}, body {BODY_START}-{VIDEO_END}, end card {END_CARD_START}, total {TOTAL}s, "
      f"{len(clips)} clips, {len(sfx)} sfx, {len(groups)} subtitle groups")
