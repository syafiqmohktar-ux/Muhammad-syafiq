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


# Measured on contact sheets: (source time, Encik Razak x, host x) as fractions of the 16:9 width.
POS_A = [(3, .29, .675), (12, .325, .70), (18, .29, .64), (23, .31, .69), (29.5, .29, .65), (33.3, .31, .675),
         (37, .26, .70), (49.2, .325, .71), (51.5, .34, .70), (58, .31, .71), (60, .31, .66), (89, .30, .69),
         (95, .27, .67), (101, .29, .70), (105, .29, .70), (108, .30, .71), (116, .29, .69), (123.5, .29, .66),
         (128, .31, .71), (160.6, .30, .70), (165, .275, .675), (174.2, .29, .69), (182.3, .26, .66), (185, .26, .71)]


def speaker_x(src, t, spk):
    """Where each person stands, as a fraction of the 16:9 frame's width."""
    if src == "B":
        return {"razak": 0.34, "host": 0.60}.get(spk, 0.47)
    _, rx, hx = min(POS_A, key=lambda p: abs(p[0] - t))
    return {"razak": rx, "host": hx}.get(spk, (rx + hx) / 2)


# Who is talking from a source time on, inside clips the EDL marks "both" (from the transcript).
TURNS = {"A": [],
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
clips.append(dict(src="A", **{"in": 0.20, "out": 0.20 + TITLE_LEN}, spk="both", note="title plate (muted, blurred)",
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
for k, (txt, c, sz) in enumerate(zip(["PALING<br><em>FAVOURITE?</em>", "TAKDE<br><em>TANDINGAN!</em>", "MEMANG<br><em>WAJIB!</em>"], h, (120, 120, 140))):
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
        <div id="ttl-sub" class="kicker" style="margin-top:18px;color:var(--cream)">Menu ikan sungai &middot; Encik Razak</div>
      </div>
    </div>''')
js += [f'    tl.fromTo("#ttl-flash", {{opacity:.85}}, {{opacity:0, duration:.35, ease:"power2.out"}}, {L(tt, s0)});',
       f'    tl.fromTo("#ttl-logo", {{opacity:0, scale:1.25, filter:"blur(16px) drop-shadow(0 24px 40px rgba(0,0,0,.45))"}}, {{opacity:1, scale:1, filter:"blur(0px) drop-shadow(0 24px 40px rgba(0,0,0,.45))", duration:.55, ease:"expo.out"}}, {L(tt, s0)});',
       f'    tl.fromTo("#ttl-sub", {{opacity:0, y:14}}, {{opacity:.95, y:0, duration:.5, ease:"power3.out"}}, {L(tt + 0.3, s0)});',
       f'    tl.to("#ttl-wrap", {{opacity:0, scale:.94, filter:"blur(10px)", duration:.25, ease:"power3.in"}}, {L(tt + TITLE_LEN - 0.3, s0)});']
add_sfx("sfx-title-swell", "whoosh-cinematic.mp3", tt - 5.0, 0.35)
add_sfx("sfx-title-hit", "impact-bass-1.mp3", tt + 0.04, 0.6)
scenes.append(scene("hook", s0, BODY_START, "\n".join(bh), "", "\n".join(js)))

EXTRA_CSS = """
  .listc { left: 120px; right: 180px; padding: 26px 34px 16px; text-align: left; }
  .listc .kicker { text-align: center; }
  .row { display: flex; align-items: baseline; gap: 18px; padding: 10px 0; font-family: var(--font-display);
         font-size: 40px; color: var(--paper); border-bottom: 1px solid rgba(244,223,192,.12); }
  .row .num { font-family: var(--font-body); font-weight: 900; font-size: 28px; color: var(--hi); letter-spacing: .1em; }
  .chips { display: flex; flex-wrap: wrap; justify-content: center; gap: 14px; }
  .chip { display: inline-flex; align-items: center; gap: 12px; padding: 12px 22px; border-radius: 999px;
          background: rgba(20,18,16,.78); border: 2px solid rgba(244,223,192,.25);
          font-family: var(--font-display); font-size: 38px; color: var(--paper); box-shadow: 0 10px 24px rgba(0,0,0,.3); }
  .fdot { width: 14px; height: 14px; border-radius: 50%; background: #5fae84; }
  .stamp { display: inline-block; font-family: var(--font-display); font-size: 100px; color: var(--red);
           background: var(--paper); padding: 10px 34px; border: 6px solid var(--red); border-radius: 14px;
           box-shadow: 0 16px 40px rgba(0,0,0,.35); }
"""


def listcard(cid, title, items, t_in, t_out, s0):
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


# ================================================================= MENU (question, who, the menu list, steam fish)
s0 = BODY_START
t_loc = s0 + 0.3
t_pt = T("A", 7.38)
t_menu_q = T("A", 12.38)
t_raz = T("A", 18.00)
t_tem = T("A", 20.18)
t_kun = T("A", 24.98)
t_stm = T("A", 30.70)
m_end = T("A", 35.70)
t_kicap = T("A", 39.84)
k_end = T("A", 42.20)
t_q2 = T("A", 49.14)
t_ker, t_baw, t_pb = T("A", 54.40), T("A", 58.22), T("A", 60.00)
f_end = T("A", 60.95) + 0.6
bh, js = [], []
bh.append(f'''    <div id="mn-loc" class="clip card zone" data-start="{L(t_loc, s0)}" data-duration="{round(t_pt - t_loc - 0.1, 2)}" data-track-index="1" style="top:{Z_TOP + 80}px">
      <div id="mn-loc-p" class="pill"><span class="dot"></span>SANGKAR IKAN &middot; PEKAN</div>
    </div>''')
js += [f'    tl.fromTo("#mn-loc-p", {{opacity:0, y:30}}, {{opacity:1, y:0, duration:.5, ease:"expo.out"}}, {L(t_loc, s0)});',
       f'    tl.to("#mn-loc", {{opacity:0, duration:.25, ease:"power2.in"}}, {L(t_pt - 0.4, s0)});']
add_sfx("sfx-loc", "pop.mp3", t_loc + 0.04, 0.35)
for hh, jj in (bigword("mn-pt", 'PATIN<br><em>TEMPOYAK</em>', t_pt - 0.05, T("A", 8.70) + 0.6, s0, 120),
               bigword("mn-q", 'MENU<br><em>APA?</em>', t_menu_q, T("A", 14.55), s0, 130)):
    bh += hh; js += jj
add_sfx("sfx-pt", "whoosh.mp3", t_pt - 0.1, 0.4)
add_sfx("sfx-mq", "whoosh-short.mp3", t_menu_q - 0.06, 0.35)
bh.append(f'''    <div id="mn-lt" class="clip card zone" data-start="{L(t_raz - 0.1, s0)}" data-duration="{round(t_tem - t_raz - 0.2, 2)}" data-track-index="1" style="top:{Z_TOP + 60}px">
      <div id="mn-lt-name" style="font-family:var(--font-display);font-size:84px;color:var(--cream);line-height:1;text-shadow:5px 5px 0 var(--red)">ENCIK RAZAK</div>
      <div id="mn-lt-bar" style="width:220px;height:6px;background:var(--cream);margin:18px auto 16px;border-radius:3px"></div>
      <div id="mn-lt-role" style="display:inline-block;padding:10px 20px;background:var(--green);color:var(--cream);font-weight:800;font-size:34px;border-radius:8px">Penternak Ikan Sangkar &middot; Pekan</div>
    </div>''')
js += [f'    tl.fromTo("#mn-lt-name", {{opacity:0, y:24, filter:"blur(8px)"}}, {{opacity:1, y:0, filter:"blur(0px)", duration:.45, ease:"expo.out"}}, {L(t_raz - 0.1, s0)});',
       f'    tl.fromTo("#mn-lt-bar", {{scaleX:0}}, {{scaleX:1, duration:.4, ease:"expo.out"}}, {L(t_raz + 0.1, s0)});',
       f'    tl.fromTo("#mn-lt-role", {{opacity:0, clipPath:"inset(0 100% 0 0)"}}, {{opacity:1, clipPath:"inset(0 0% 0 0)", duration:.5, ease:"power3.out"}}, {L(t_raz + 0.25, s0)});',
       f'    tl.to("#mn-lt", {{opacity:0, y:12, duration:.25, ease:"power2.in"}}, {L(t_tem - 0.45, s0)});']
add_sfx("sfx-lt", "whoosh-short.mp3", t_raz - 0.12, 0.3)
for hh, jj in (listcard("mn-list", "Menu kampung Encik Razak", [("Masak tempoyak <span class='tg'>wajib</span>", t_tem), ("Goreng kunyit", t_kun), ("Steam", t_stm)], t_tem - 0.2, m_end, s0),
               bigword("mn-kicap", 'STEAM +<br><em>KICAP</em>', t_kicap - 0.1, k_end, s0, 130)):
    bh += hh; js += jj
add_sfx("sfx-kicap", "sparkle.mp3", t_kicap, 0.4)
fish = [("Kerai", t_ker), ("Bawang", t_baw), ("Patin Buah", t_pb)]
bh += [f'    <div id="fs-panel" class="clip card zone" data-start="{L(t_q2 + 0.1, s0)}" data-duration="{round(f_end - t_q2 - 0.1, 2)}" data-track-index="1" style="top:{Z_TOP}px">',
       '      <div id="fs-head" class="kicker" style="color:var(--cream);text-shadow:0 2px 12px rgba(0,0,0,.6)">Ikan untuk steam</div>',
       '      <div id="fs-rule" class="rule" style="width:180px"></div>',
       '      <div class="chips">']
js += [f'    tl.fromTo("#fs-head", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:.5, ease:"expo.out"}}, {L(t_q2 + 0.1, s0)});',
       f'    tl.fromTo("#fs-rule", {{scaleX:0}}, {{scaleX:1, duration:.5, ease:"power3.out"}}, {L(t_q2 + 0.3, s0)});']
for k, (name, ts) in enumerate(fish):
    fid = f"fs-{k+1}"
    bh.append(f'        <div id="{fid}" class="chip"><span class="fdot"></span>{name}</div>')
    js.append(f'    tl.fromTo("#{fid}", {{opacity:0, scale:.5, y:20}}, {{opacity:1, scale:1, y:0, duration:.4, ease:"back.out(1.8)"}}, {L(ts, s0)});')
    add_sfx(f"sfx-fish{k+1}", "pop.mp3" if k % 2 == 0 else "click-soft.mp3", ts + 0.04, 0.38 if k % 2 == 0 else 0.55)
bh += ["      </div>", "    </div>"]
js.append(f'    tl.to("#fs-panel", {{opacity:0, y:20, duration:.3, ease:"power3.in"}}, {L(f_end - 0.35, s0)});')
scenes.append(scene("menu", s0, f_end - s0, "\n".join(bh), EXTRA_CSS + """
  .tg { margin-left: 12px; font-family: var(--font-body); font-weight: 900; font-size: 24px; letter-spacing: .06em; text-transform: uppercase;
        background: var(--red); color: var(--cream); padding: 4px 10px; border-radius: 8px; vertical-align: middle; }
""", "\n".join(js)))

# ================================================================= BAKAR TAWAR (the host's grandmother's way)
s0 = q(T("A", 88.64) - 0.05)
t_tml = T("A", 91.68)
t_nen = T("A", 95.42)
t_bak = T("A", 97.48)
t_aut = T("A", 103.46)
t_cic = T("A", 108.24)
b_end = T("A", 109.40)
bh = [f'''    <div id="bk-tml" class="clip card zone" data-start="{L(t_tml - 0.05, s0)}" data-duration="{round(t_bak - t_tml - 0.15, 2)}" data-track-index="1" style="top:{Z_TOP + 80}px">
      <div id="bk-tml-p" class="pill"><span class="dot"></span>RESIPI NENEK &middot; TEMERLOH</div>
    </div>''']
js = [f'    tl.fromTo("#bk-tml-p", {{opacity:0, y:30}}, {{opacity:1, y:0, duration:.5, ease:"expo.out"}}, {L(t_tml - 0.05, s0)});',
      f'    tl.to("#bk-tml", {{opacity:0, duration:.25, ease:"power2.in"}}, {L(t_bak - 0.45, s0)});']
add_sfx("sfx-tml", "pop.mp3", t_tml, 0.35)
for hh, jj in (bigword("bk-bt", 'BAKAR<br><em>TAWAR</em>', t_bak - 0.1, T("A", 100.40) + 0.3, s0, 140),
               bigword("bk-aut", 'LAGI<br><em>AUTENTIK</em>', t_aut - 0.1, T("A", 104.68), s0, 120)):
    bh += hh; js += jj
add_sfx("sfx-bak", "whoosh.mp3", t_bak - 0.16, 0.4)
add_sfx("sfx-aut", "whoosh-short.mp3", t_aut - 0.16, 0.35)
bh.append(f'''    <div id="bk-ca" class="clip card zone" data-start="{L(t_cic - 0.1, s0)}" data-duration="{round(b_end - t_cic + 0.6, 2)}" data-track-index="2" style="top:{Z_TOP - 40}px">
      <div id="bk-ca-t" class="stamp" style="font-size:76px">CICAH AIR ASAM</div>
    </div>''')
js += [f'    tl.fromTo("#bk-ca-t", {{opacity:0, scale:1.8, rotation:-8}}, {{opacity:1, scale:1, rotation:-4, duration:.35, ease:"back.out(2)"}}, {L(t_cic - 0.1, s0)});',
       f'    tl.to("#bk-ca-t", {{opacity:0, scale:.9, duration:.25, ease:"power3.in"}}, {L(b_end + 0.25, s0)});']
add_sfx("sfx-cicah", "impact-bass-2.mp3", t_cic - 0.4, 0.3)
scenes.append(scene("bakar", s0, b_end + 0.6 - s0, "\n".join(bh), EXTRA_CSS, "\n".join(js)))

# ================================================================= FAVOURITE + PEKAN vs TEMERLOH
s0 = q(T("A", 115.92) - 0.05)
t_fav = T("A", 120.16)
t_mt = T("A", 124.48)
t_tt = T("A", 129.42)
t_tt_end = T("A", 131.30)
t_pk = T("A", 162.40)
t_vs = T("A", 169.48)
t_sama = T("A", 175.36)
t_ptem, t_ptim = T("A", 177.34), T("A", 178.58)
t_kaw = T("A", 185.28)
e_end = T("A", 186.50)
bh, js = [], []
for hh, jj in (bigword("fv-q", 'PALING<br><em>FAVOURITE?</em>', t_fav - 0.1, T("A", 122.70), s0, 120),
               bigword("fv-tt", 'TAKDE<br><em>TANDINGAN!</em>', t_tt - 0.05, t_tt_end, s0, 120),
               bigword("vs-kaw", 'TEMPOYAK PEKAN<br><em>LEBIH KAW!</em>', t_kaw - 0.1, e_end + 0.3, s0, 92)):
    bh += hh; js += jj
bh.append(f'''    <div id="fv-ans" class="clip card zone" data-start="{L(t_mt - 0.1, s0)}" data-duration="{round(t_tt - t_mt - 0.1, 2)}" data-track-index="2" style="top:{Z_TOP - 60}px">
      <div id="fv-stamp" class="stamp">TEMPOYAK!</div>
    </div>''')
js += [f'    tl.fromTo("#fv-stamp", {{opacity:0, scale:1.8, rotation:-8}}, {{opacity:1, scale:1, rotation:-4, duration:.35, ease:"back.out(2)"}}, {L(t_mt - 0.1, s0)});',
       f'    tl.to("#fv-stamp", {{opacity:0, scale:.9, duration:.22, ease:"power3.in"}}, {L(t_tt - 0.35, s0)});']
bh.append(f'''    <div id="vs-pk" class="clip card zone" data-start="{L(t_pk - 0.1, s0)}" data-duration="{round(t_vs - t_pk - 0.2, 2)}" data-track-index="1" style="top:{Z_TOP + 80}px">
      <div id="vs-pk-p" class="pill"><span class="dot"></span>ORANG PEKAN</div>
    </div>''')
js += [f'    tl.fromTo("#vs-pk-p", {{opacity:0, y:30}}, {{opacity:1, y:0, duration:.5, ease:"expo.out"}}, {L(t_pk - 0.1, s0)});',
       f'    tl.to("#vs-pk", {{opacity:0, duration:.25, ease:"power2.in"}}, {L(t_vs - 0.5, s0)});']
hh, jj = listcard("vs-card", "Tempoyak &middot; Pekan vs Temerloh", [("Rasa? Sama je", t_sama), ("Pakai tempoyak", t_ptem), ("Pakai timun", t_ptim)], t_vs - 0.1, t_kaw - 0.15, s0)
bh += hh; js += jj
add_sfx("sfx-fav", "whoosh.mp3", t_fav - 0.16, 0.4)
add_sfx("sfx-mt", "impact-bass-2.mp3", t_mt - 0.4, 0.3)
add_sfx("sfx-tt", "whoosh-short.mp3", t_tt - 0.11, 0.4)
add_sfx("sfx-pk", "pop.mp3", t_pk, 0.35)
add_sfx("sfx-kaw", "sparkle.mp3", t_kaw, 0.45)
scenes.append(scene("tempoyak", s0, e_end + 0.3 - s0, "\n".join(bh), EXTRA_CSS, "\n".join(js)))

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
FIX = {"pertenak": "Penternak", "sangka": "sangkar", "tumeluh": "Temerloh", "tawa": "tawar", "perbezanya": "perbezaannya",
       "paha": "Pahang"}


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


# The off-camera question is quiet on the camera mic: play a compressed, lifted copy instead.
QBOOST = None  # e.g. {"src": "A", "in": 77.92, "file": "assets/audio/question-boost.m4a", "dur": 2.72}
# B-roll cutaways (fish in the cage) laid over the interview while its sound keeps playing.
BROLL = []  # (film in, film out, b-roll source in), see video-2

vids, sets, extra_audio = [], [], []
k = 0
for c in clips:
    g = GRADE_TITLE if c["kind"] == "title" else GRADE
    audio = 'muted' if c["kind"] == "title" else 'data-has-audio="true" data-volume="1" data-fade-in="0.03" data-fade-out="0.03"'
    if QBOOST and c["src"] == QBOOST["src"] and abs(c["in"] - QBOOST["in"]) < 0.05:
        audio = 'muted'
        extra_audio.append(f'      <audio id="qboost-{c["id"]}" class="clip" src="{QBOOST["file"]}" data-start="{c["start"]:.2f}" '
                           f'data-duration="{min(c["dur"], QBOOST["dur"]):.2f}" data-track-index="3" data-volume="1"></audio>')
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
brolls = []
for i, (a_, b_, cin) in enumerate(BROLL):
    brolls.append(f'        <video id="broll{i+1}" class="clip broll" src="{SRC["C"]}" data-start="{a_:.2f}" data-duration="{b_ - a_:.2f}" '
                  f'data-media-start="{cin:.2f}" data-track-index="1" muted playsinline '
                  f"data-color-grading='{json.dumps(GRADE, separators=(',', ':'))}'></video>")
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
      .broll {{ position: absolute; top: 0; left: {(W - VW) // 2}px; width: {VW}px; height: {H}px; object-fit: cover; z-index: 2; }}
      #frame video {{ position: absolute; left: 0; top: 0; width: {VW}px; height: {H}px; object-fit: cover; }}
    </style>
  </head>
  <body>
    <!-- Menu ikan sungai Encik Razak (tempoyak, goreng kunyit, steam, bakar tawar): 9:16 interview edit for Pesta Ikan Segar Sungai Pahang. Generated by tools/build.py from tools/cuts.json -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL:.2f}" data-width="{W}" data-height="{H}">
      <div id="edit" data-layout-allow-overflow><div id="frame" data-layout-allow-overflow>
{chr(10).join(vids)}
      </div>
{chr(10).join(brolls)}
      </div>
{chr(10).join(hosts)}
{chr(10).join(auds)}
{chr(10).join(extra_audio)}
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
