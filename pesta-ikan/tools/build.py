"""Generate index.html and compositions/*.html from tools/cuts.json.

The cut list (tools/edl.py -> tools/snap.py -> tools/cuts.json) is the edit; this script lays the
clips on the timeline and times every overlay to the word it belongs to (source time -> film time).
Re-run after changing the EDL:  python3 tools/build.py
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FPS = 25
F = 1 / FPS
cuts = json.load(open(os.path.join(HERE, "cuts.json")))


def q(t):  # snap to frame grid
    return round(round(t / F) * F, 2)


def merge(lst):
    out = []
    for s in lst:
        if out and out[-1]["src"] == s["src"] and abs(s["in"] - out[-1]["out"]) <= 0.12:
            out[-1]["out"] = s["out"]
            out[-1]["note"] += " / " + s["note"]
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

# Where each person stands (fraction of frame width) for punch-ins, by source time.
def speaker_x(src, t, spk):
    if src == "B":
        return {"razak": 0.33, "host": 0.61}.get(spk, 0.47)
    mid = 45.0 <= t < 141.0  # the camera's tighter framing
    pos = {"razak": 0.25 if mid else 0.34, "host": 0.66 if mid else 0.61}
    return pos.get(spk, 0.47)


# ---------------------------------------------------------------- timeline
hook = merge(cuts["hook"])
body = merge(cuts["body"])
TITLE_LEN = 2.4
clips = []  # dicts: id, src, in, out, start, spk, kind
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
  --cream: #f4dfc0; --paper: #fbf1e1; --ink: #1b1714;
  --font-display: 'Archivo Black', sans-serif; --font-body: 'Inter', sans-serif;
  --font-serif: 'Playfair Display', serif;
"""

CARD_CSS = """
  .card { position: absolute; font-family: var(--font-body); }
  .pill { display: inline-flex; align-items: center; gap: 14px; padding: 14px 26px 14px 20px;
          background: var(--paper); color: var(--red); border-radius: 999px;
          font-family: var(--font-display); font-size: 28px; letter-spacing: .02em;
          box-shadow: 0 10px 30px rgba(0,0,0,.28); }
  .pill .dot { width: 14px; height: 14px; border-radius: 50%; background: var(--green); }
  .retro { font-family: var(--font-display); color: var(--cream); line-height: .92;
           text-shadow: 5px 5px 0 var(--red), 10px 10px 0 rgba(0,0,0,.25); }
  .glass { background: rgba(20,18,16,.72); backdrop-filter: blur(18px); border-radius: 22px;
           border: 1px solid rgba(244,223,192,.18); box-shadow: 0 18px 50px rgba(0,0,0,.35); }
  .kicker { font-family: var(--font-body); font-weight: 900; letter-spacing: .22em; font-size: 28px;
            text-transform: uppercase; color: var(--cream); opacity: .85; }
"""


def scene(cid, start, dur, body_html, css, js):
    path = os.path.join(ROOT, "compositions", f"{cid}.html")
    html = f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; {FONTS_CSS} }}
{CARD_CSS}
{css}
  </style>
  <div id="root" data-composition-id="{cid}" data-width="1920" data-height="1080" data-layout-allow-overlap>
{body_html}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{js}
    window.__timelines["{cid}"] = tl;
  </script>
</template>
"""
    open(path, "w").write(html)
    return dict(id=cid, start=q(start), dur=q(dur))


def L(t, s0):  # local time inside a scene
    return round(t - s0, 2)


scenes = []
PANELS = []  # film-time windows where a card sits on the right: keep people out of it
sfx = []  # (id, file, t, vol)


def add_sfx(name, file, t, vol=0.4):
    sfx.append((name, file, q(max(0, t)), vol))


# ================================================================= HOOK + TITLE
s0 = 0.0
h = [c for c in clips if c["kind"] == "hook"]
hook_lines = [("hk1", "IKAN <em>RARE?</em>", h[0]["start"] + 0.15),
              ("hk2", "SUSAH NAK <em>DAPAT!</em>", h[1]["start"] + 0.1),
              ("hk3", "RASA <em>MANIS</em>", h[2]["start"] + 0.1)]
bh, js = [], []
bh.append(f'    <div id="hk-kick" class="clip card" data-start="0" data-duration="{HOOK_END:.2f}" data-track-index="1" '
          f'style="left:0;right:0;top:96px;text-align:center"><span class="kicker" id="hk-kick-t">Dari sangkar Sungai Pahang</span></div>')
js.append('    tl.fromTo("#hk-kick-t", {opacity:0, y:-12}, {opacity:.9, y:0, duration:.8, ease:"expo.out"}, 0.05);')
for k, (eid, txt, ts) in enumerate(hook_lines):
    end = h[k]["start"] + h[k]["dur"]
    bh.append(f'    <div id="{eid}" class="clip card hookline" data-start="{L(ts, s0)}" data-duration="{round(end-ts,2)}" data-track-index="2">'
              f'<div class="retro hk-t" id="{eid}-t">{txt}</div></div>')
    js.append(f'    tl.fromTo("#{eid}-t", {{opacity:0, scale:1.35, filter:"blur(14px)"}}, {{opacity:1, scale:1, filter:"blur(0px)", duration:.32, ease:"expo.out"}}, {L(ts, s0)});')
    js.append(f'    tl.to("#{eid}-t", {{opacity:0, filter:"blur(8px)", duration:.16, ease:"power3.in"}}, {round(end - 0.2, 2)});')
    add_sfx(f"sfx-hook{k+1}", "whoosh-short.mp3" if k % 2 else "whoosh.mp3", ts - 0.06, 0.45)
# title plate
tt = HOOK_END
bh.append(f'''    <div id="ttl" class="clip card" data-start="{L(tt, s0)}" data-duration="{TITLE_LEN}" data-track-index="2" style="inset:0">
      <div id="ttl-flash" style="position:absolute;inset:0;background:#fff8ec;opacity:0"></div>
      <div id="ttl-wrap" style="position:absolute;left:50%;top:47%;width:980px;margin-left:-490px;margin-top:-300px;text-align:center">
        <img id="ttl-logo" src="assets/img/logo-pesta-ikan.png" style="width:980px;filter:drop-shadow(0 24px 40px rgba(0,0,0,.45))" alt="Pesta Ikan Segar Sungai Pahang">
        <div id="ttl-sub" class="kicker" style="margin-top:6px;font-size:30px">Bersama Encik Razak, Pekan</div>
      </div>
    </div>''')
js.append(f'    tl.fromTo("#ttl-flash", {{opacity:.85}}, {{opacity:0, duration:.35, ease:"power2.out"}}, {L(tt, s0)});')
js.append(f'    tl.fromTo("#ttl-logo", {{opacity:0, scale:1.25, filter:"blur(16px) drop-shadow(0 24px 40px rgba(0,0,0,.45))"}}, {{opacity:1, scale:1, filter:"blur(0px) drop-shadow(0 24px 40px rgba(0,0,0,.45))", duration:.55, ease:"expo.out"}}, {L(tt, s0)});')
js.append(f'    tl.fromTo("#ttl-sub", {{opacity:0, y:14}}, {{opacity:.9, y:0, duration:.5, ease:"power3.out"}}, {L(tt + 0.45, s0)});')
js.append(f'    tl.to("#ttl-wrap", {{opacity:0, scale:.94, filter:"blur(10px)", duration:.25, ease:"power3.in"}}, {L(tt + TITLE_LEN - 0.3, s0)});')
add_sfx("sfx-title-swell", "whoosh-cinematic.mp3", tt - 5.0, 0.35)
add_sfx("sfx-title-hit", "impact-bass-1.mp3", tt + 0.04, 0.6)
scenes.append(scene("hook", s0, BODY_START, "\n".join(bh), """
  .hookline { left: 0; right: 0; top: 720px; text-align: center; }
  .hk-t { font-size: 132px; letter-spacing: -.01em; }
  .hk-t em { font-style: normal; color: #ffd9a0; }
""", "\n".join(js)))

# ================================================================= INTRO (who + numbers)
s0 = BODY_START
t_loc = s0 + 0.3
t_bang = T("A", 9.5)
t_raz = T("A", 15.34)
t_25 = T("A", 22.28)
t_80 = T("A", 31.36)
t_end = T("A", 35.3)
bh = [f'''    <div id="in-loc" class="clip card" data-start="{L(t_loc, s0)}" data-duration="{round(t_bang - t_loc + 1.6, 2)}" data-track-index="1" style="left:120px;bottom:120px">
      <div id="in-loc-p" class="pill"><span class="dot"></span>SANGKAR IKAN &middot; PEKAN, PAHANG</div>
      <div id="in-bang" class="pill" style="margin-left:14px;background:var(--red);color:var(--cream)">SUPPLIER BANGLO289</div>
    </div>''',
      f'''    <div id="in-lt" class="clip card" data-start="{L(t_raz - 0.1, s0)}" data-duration="{round(t_25 - t_raz - 0.3, 2)}" data-track-index="1" style="left:120px;bottom:118px">
      <div id="in-lt-bar" style="width:8px;height:118px;background:var(--cream);position:absolute;left:0;top:0;border-radius:4px"></div>
      <div id="in-lt-name" style="margin-left:28px;font-family:var(--font-display);font-size:64px;color:var(--cream);line-height:1;text-shadow:4px 4px 0 var(--red)">ENCIK RAZAK</div>
      <div id="in-lt-role" style="margin-left:28px;margin-top:12px;display:inline-block;padding:8px 16px;background:var(--green);color:var(--cream);font-weight:800;font-size:30px;border-radius:6px;letter-spacing:.04em">Penternak Ikan Sangkar &middot; Pekan</div>
    </div>''',
      f'''    <div id="in-25" class="clip card statbox" data-start="{L(t_25 - 0.05, s0)}" data-duration="{round(t_80 - t_25 - 1.0, 2)}" data-track-index="2">
      <div id="in-25-n" class="retro statn"><span id="in-25-v">25</span></div>
      <div id="in-25-l" class="statl">TAHUN PENGALAMAN</div>
    </div>''',
      f'''    <div id="in-80" class="clip card statbox" data-start="{L(t_80 - 0.05, s0)}" data-duration="{round(t_end - t_80 + 0.6, 2)}" data-track-index="2">
      <div id="in-80-n" class="retro statn">&plusmn;<span id="in-80-v">80</span></div>
      <div id="in-80-l" class="statl">SANGKAR IKAN</div>
    </div>''']
js = [f'    tl.fromTo("#in-loc-p", {{opacity:0, x:-40}}, {{opacity:1, x:0, duration:.5, ease:"expo.out"}}, {L(t_loc, s0)});',
      f'    tl.fromTo("#in-bang", {{opacity:0, scale:.6}}, {{opacity:1, scale:1, duration:.45, ease:"back.out(1.6)"}}, {L(t_bang, s0)});',
      f'    tl.to("#in-loc", {{opacity:0, duration:.3, ease:"power2.in"}}, {L(t_bang + 1.25, s0)});',
      f'    tl.fromTo("#in-lt-bar", {{scaleY:0, transformOrigin:"50% 100%"}}, {{scaleY:1, duration:.4, ease:"expo.out"}}, {L(t_raz - 0.1, s0)});',
      f'    tl.fromTo("#in-lt-name", {{opacity:0, x:-30, filter:"blur(8px)"}}, {{opacity:1, x:0, filter:"blur(0px)", duration:.45, ease:"expo.out"}}, {L(t_raz, s0)});',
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
  .statbox { right: 70px; top: 330px; width: 440px; text-align: center; }
  .statn { font-size: 170px; }
  .statl { margin-top: 14px; font-family: var(--font-display); font-size: 34px; color: var(--ink);
           background: var(--paper); display: inline-block; padding: 8px 20px; border-radius: 8px; letter-spacing: .04em; }
""", "\n".join(js)))

# ================================================================= FISH LIST
fish = [("Patin Buah", T("A", 55.52)), ("Jelawat", T("A", 57.88)), ("Kerai", T("A", 58.40)),
        ("Tapah", T("A", 60.22)), ("Baung", T("A", 61.02)), ("Lampam", T("A", 77.94)), ("Tengalan", T("A", 80.76))]
s0 = q(T("A", 53.86) - 0.2)
f_end = T("A", 81.8) + 0.9
PANELS.append((s0, f_end))
bh = [f'    <div id="fs-panel" class="clip card glass" data-start="{L(s0 + 0.15, s0)}" data-duration="{round(f_end - s0 - 0.15, 2)}" data-track-index="1" style="right:110px;top:240px;width:400px;padding:30px 30px 18px">',
      '      <div id="fs-head" class="kicker" style="color:#ffd9a0">Ikan di sangkar</div>',
      '      <div id="fs-rule" style="height:3px;background:var(--red);margin:14px 0 8px;border-radius:2px"></div>']
js = [f'    tl.fromTo("#fs-panel", {{opacity:0, x:60}}, {{opacity:1, x:0, duration:.55, ease:"expo.out"}}, {L(s0 + 0.15, s0)});',
      f'    tl.fromTo("#fs-rule", {{scaleX:0, transformOrigin:"0 50%"}}, {{scaleX:1, duration:.5, ease:"power3.out"}}, {L(s0 + 0.35, s0)});']
for k, (name, ts) in enumerate(fish):
    fid = f"fs-{k+1}"
    bh.append(f'      <div id="{fid}" class="fish"><span class="fdot"></span><span>{name}</span></div>')
    js.append(f'    tl.fromTo("#{fid}", {{opacity:0, x:40, filter:"blur(6px)"}}, {{opacity:1, x:0, filter:"blur(0px)", duration:.35, ease:"expo.out"}}, {L(ts, s0)});')
    add_sfx(f"sfx-fish{k+1}", "pop.mp3" if k % 2 == 0 else "click-soft.mp3", ts + 0.04, 0.38 if k % 2 == 0 else 0.55)
bh.append("    </div>")
js.append(f'    tl.to("#fs-panel", {{opacity:0, x:40, duration:.3, ease:"power3.in"}}, {L(f_end - 0.35, s0)});')
scenes.append(scene("fish", s0, f_end - s0, "\n".join(bh), """
  .fish { display: flex; align-items: center; gap: 16px; padding: 10px 0; font-family: var(--font-display);
          font-size: 40px; color: var(--paper); border-bottom: 1px solid rgba(244,223,192,.12); }
  .fdot { width: 14px; height: 14px; border-radius: 50%; background: var(--green); box-shadow: 0 0 0 4px rgba(46,91,68,.35); }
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


def listcard(cid, title, items, t_in, t_out, top=250):
    """A glass card whose rows arrive on the words that say them."""
    PANELS.append((t_in, t_out))
    h_ = [f'    <div id="{cid}" class="clip card glass listc" data-start="{L(t_in, s0)}" data-duration="{round(t_out - t_in, 2)}" data-track-index="1" style="top:{top}px">',
          f'      <div id="{cid}-h" class="kicker" style="color:#ffd9a0">{title}</div>',
          f'      <div id="{cid}-r" style="height:3px;background:var(--red);margin:14px 0 6px;border-radius:2px"></div>']
    j_ = [f'    tl.fromTo("#{cid}", {{opacity:0, x:60}}, {{opacity:1, x:0, duration:.5, ease:"expo.out"}}, {L(t_in, s0)});',
          f'    tl.fromTo("#{cid}-r", {{scaleX:0, transformOrigin:"0 50%"}}, {{scaleX:1, duration:.45, ease:"power3.out"}}, {L(t_in + 0.2, s0)});']
    for k, (txt, ts) in enumerate(items):
        iid = f"{cid}-{k+1}"
        h_.append(f'      <div id="{iid}" class="row"><span class="num">{k+1:02d}</span><span>{txt}</span></div>')
        j_.append(f'    tl.fromTo("#{iid}", {{opacity:0, y:18, filter:"blur(6px)"}}, {{opacity:1, y:0, filter:"blur(0px)", duration:.4, ease:"expo.out"}}, {L(ts, s0)});')
        add_sfx(f"sfx-{iid}", "click-soft.mp3" if k % 2 else "pop.mp3", ts + 0.04, 0.5 if k % 2 else 0.36)
    h_.append("    </div>")
    j_.append(f'    tl.to("#{cid}", {{opacity:0, x:40, duration:.3, ease:"power3.in"}}, {L(t_out - 0.32, s0)});')
    return h_, j_


def bigword(cid, html_, t_in, t_out, size=150, top=730):
    h_ = [f'    <div id="{cid}" class="clip card bigw" data-start="{L(t_in, s0)}" data-duration="{round(t_out - t_in, 2)}" data-track-index="2" style="top:{top}px">'
          f'<div id="{cid}-t" class="retro" style="font-size:{size}px">{html_}</div></div>']
    j_ = [f'    tl.fromTo("#{cid}-t", {{opacity:0, scale:1.3, filter:"blur(12px)"}}, {{opacity:1, scale:1, filter:"blur(0px)", duration:.32, ease:"expo.out"}}, {L(t_in, s0)});',
          f'    tl.to("#{cid}-t", {{opacity:0, filter:"blur(8px)", duration:.18, ease:"power3.in"}}, {L(t_out - 0.22, s0)});']
    return h_, j_


bh, js = [], []
for hh, jj in (
    bigword("cr-susah", 'NAMPAK MUDAH,<br>TAPI <em>SUSAH!</em>', t_susah - 0.15, T("A", 94.74) + 0.7, 118, 650),
    listcard("cr-air", "Cabaran #1 &middot; Air", [("Air tak menentu", t_air), ("Hujan &rarr; air keruh", t_hujan), ("Risiko ikan mati", t_mati)], t_air - 0.25, t_air_end + 0.9),
    listcard("cr-feed", "Pemakanan", [("2&times; sehari", t_2x), ("Pagi &amp; malam", t_2x + 0.7)], max(t_feed - 0.1, t_air_end + 1.0), t_feed_end),
    listcard("cr-pel", "Kesan pelet", [("Protein seimbang", t_prot), ("Cepat membesar", t_besar)], t_prot - 0.3, t_prot_end),
    bigword("cr-manis", 'SEDAP &amp; <em>MANIS</em>', t_sedap - 0.1, T("A", 151.24) + 0.25, 150),
    listcard("cr-sihat", "Kenapa pelet", [("Tumbesaran lebih sihat", t_sihat), ("Pemakanan terkawal", t_kawal)], t_sihat - 0.3, c_end),
):
    bh += hh; js += jj
add_sfx("sfx-susah", "whoosh.mp3", t_susah - 0.2, 0.4)
add_sfx("sfx-manis", "sparkle.mp3", t_manis - 0.1, 0.45)
scenes.append(scene("care", s0, c_end - s0, "\n".join(bh), """
  .listc { right: 100px; width: 440px; padding: 30px 32px 20px; }
  .row { display: flex; align-items: baseline; gap: 18px; padding: 12px 0; font-family: var(--font-display);
         font-size: 36px; color: var(--paper); border-bottom: 1px solid rgba(244,223,192,.12); }
  .row .num { font-family: var(--font-body); font-weight: 900; font-size: 28px; color: #ffd9a0; letter-spacing: .1em; }
  .bigw { left: 0; right: 0; text-align: center; }
  .bigw em { font-style: normal; color: #ffd9a0; }
""", "\n".join(js)))

# ================================================================= RARE
s0 = q(T("A", 162.22) - 0.2)
t_rare = T("A", 163.36)
t_tem = T("A", 167.34)
t_ten = T("A", 172.52)
t_ker = T("A", 175.68)
t_mus = T("A", 179.0)
r_end = T("A", 179.76) + 0.35
PANELS.append((t_tem - 0.1, r_end))
bh = [f'''    <div id="rr-ch" class="clip card" data-start="{L(t_rare - 0.1, s0)}" data-duration="{round(t_tem - t_rare - 0.1, 2)}" data-track-index="2" style="left:0;right:0;top:700px;text-align:center">
      <div id="rr-ch-t" class="retro" style="font-size:140px">IKAN <em style="font-style:normal;color:#ffd9a0">RARE</em></div>
    </div>''',
      f'''    <div id="rr-card" class="clip card glass" data-start="{L(t_tem - 0.1, s0)}" data-duration="{round(r_end - t_tem + 0.1, 2)}" data-track-index="1" style="right:100px;top:220px;width:440px;padding:30px 34px 24px">
      <div class="kicker" style="color:#ffd9a0">Susah nak jumpa</div>
      <div id="rr-r" style="height:3px;background:var(--red);margin:14px 0 6px;border-radius:2px"></div>
      <div id="rr-1" class="rare"><span>TEMOLEH</span><span class="tag">paling rare</span></div>
      <div id="rr-2" class="rare"><span>TENGALAN</span></div>
      <div id="rr-3" class="rare"><span>KERAI</span></div>
    </div>''',
      f'''    <div id="rr-mus" class="clip card" data-start="{L(t_mus - 0.15, s0)}" data-duration="{round(r_end - t_mus + 0.15, 2)}" data-track-index="2" style="left:0;right:0;top:740px;text-align:center">
      <div id="rr-mus-t" class="stamp">IKUT MUSIM</div>
    </div>''']
js = [f'    tl.fromTo("#rr-ch-t", {{opacity:0, scale:1.3, filter:"blur(12px)"}}, {{opacity:1, scale:1, filter:"blur(0px)", duration:.32, ease:"expo.out"}}, {L(t_rare - 0.1, s0)});',
      f'    tl.to("#rr-ch-t", {{opacity:0, filter:"blur(8px)", duration:.18, ease:"power3.in"}}, {L(t_tem - 0.42, s0)});',
      f'    tl.fromTo("#rr-card", {{opacity:0, x:60}}, {{opacity:1, x:0, duration:.5, ease:"expo.out"}}, {L(t_tem - 0.1, s0)});',
      f'    tl.fromTo("#rr-r", {{scaleX:0, transformOrigin:"0 50%"}}, {{scaleX:1, duration:.45, ease:"power3.out"}}, {L(t_tem + 0.1, s0)});']
for k, ts in enumerate((t_tem, t_ten, t_ker)):
    js.append(f'    tl.fromTo("#rr-{k+1}", {{opacity:0, x:30, filter:"blur(6px)"}}, {{opacity:1, x:0, filter:"blur(0px)", duration:.4, ease:"expo.out"}}, {L(ts, s0)});')
    add_sfx(f"sfx-rare{k+1}", "ping.mp3" if k == 0 else ("pop.mp3" if k == 1 else "click-soft.mp3"), ts + 0.04, 0.35 if k == 0 else 0.4)
js += [f'    tl.fromTo("#rr-mus-t", {{opacity:0, scale:1.8, rotation:-8}}, {{opacity:1, scale:1, rotation:-4, duration:.35, ease:"back.out(2)"}}, {L(t_mus - 0.15, s0)});',
       f'    tl.to(["#rr-card", "#rr-mus-t"], {{opacity:0, duration:.25, ease:"power2.in"}}, {L(r_end - 0.3, s0)});']
add_sfx("sfx-rare-ch", "whoosh.mp3", t_rare - 0.16, 0.4)
add_sfx("sfx-musim", "impact-bass-2.mp3", t_mus - 0.6, 0.3)
scenes.append(scene("rare", s0, r_end - s0, "\n".join(bh), """
  .rare { display: flex; align-items: center; justify-content: space-between; padding: 12px 0;
          font-family: var(--font-display); font-size: 46px; color: var(--paper); border-bottom: 1px solid rgba(244,223,192,.12); }
  .rare .tag { font-family: var(--font-body); font-weight: 900; font-size: 28px; letter-spacing: .06em; text-transform: uppercase;
               background: var(--red); color: var(--cream); padding: 6px 10px; border-radius: 6px; }
  .stamp { display: inline-block; font-family: var(--font-display); font-size: 96px; color: var(--red);
           background: var(--paper); padding: 10px 36px; border: 6px solid var(--red); border-radius: 14px;
           box-shadow: 0 16px 40px rgba(0,0,0,.35); }
""", "\n".join(js)))

# ================================================================= OUTRO + PROMO END CARD
b = [c for c in clips if c["src"] == "B"]
s0 = b[0]["start"]
t_jauh = T("B", 1.4)
t_b289 = T("B", 6.6)
t_promo = T("B", 7.7)
bh = [f'''    <div id="en-jauh" class="clip card" data-start="{L(t_jauh, s0)}" data-duration="{round(b[0]['start'] + b[0]['dur'] - t_jauh, 2)}" data-track-index="2" style="left:0;right:0;top:730px;text-align:center">
      <div id="en-jauh-t" class="retro" style="font-size:112px">TAK PAYAH JAUH-JAUH<br>KE <em style="font-style:normal;color:#ffd9a0">PEKAN!</em></div>
    </div>''',
      f'''    <div id="en-b289" class="clip card" data-start="{L(t_b289 - 0.6, s0)}" data-duration="{round(t_promo - t_b289 + 0.6, 2)}" data-track-index="2" style="left:0;right:0;top:760px;text-align:center">
      <div id="en-b289-t" class="retro" style="font-size:124px">DI <em style="font-style:normal;color:#ffd9a0">BANGLO289</em>, KL</div>
    </div>''',
      f'''    <div id="en-card" class="clip card" data-start="{L(t_promo, s0)}" data-duration="{round(TOTAL - t_promo, 2)}" data-track-index="1" style="inset:0">
      <div id="en-bg" class="paper"></div>
      <div id="en-stripe" style="position:absolute;left:0;right:0;bottom:0;height:22px;background:linear-gradient(90deg,var(--red) 0 50%,var(--green) 50% 100%)"></div>
      <img id="en-logo" src="assets/img/logo-pesta-ikan.png" alt="Pesta Ikan Segar Sungai Pahang" style="position:absolute;left:50%;top:70px;width:900px;margin-left:-450px">
      <div id="en-info" style="position:absolute;left:0;right:0;top:640px;text-align:center">
        <div id="en-date" class="edate"><span data-var-text="eventDate">25 &ndash; 27 DISEMBER 2026</span></div>
        <div id="en-venue" class="evenue"><span class="pin"></span><span data-var-text="venue">Banglo289, Jalan Raja Chulan, Kuala Lumpur</span></div>
        <div id="en-cta" class="ecta"><span data-var-text="cta">Jom datang &mdash; ikan segar terus dari Sungai Pahang!</span></div>
      </div>
      <img id="en-b289img" src="assets/img/banglo289.png" alt="Banglo289" class="eimg">
    </div>''']
js = [f'    tl.fromTo("#en-jauh-t", {{opacity:0, y:30, filter:"blur(10px)"}}, {{opacity:1, y:0, filter:"blur(0px)", duration:.4, ease:"expo.out"}}, {L(t_jauh, s0)});',
      f'    tl.to("#en-jauh-t", {{opacity:0, filter:"blur(8px)", duration:.18, ease:"power3.in"}}, {L(b[0]["start"] + b[0]["dur"] - 0.22, s0)});',
      f'    tl.fromTo("#en-b289-t", {{opacity:0, scale:1.3, filter:"blur(12px)"}}, {{opacity:1, scale:1, filter:"blur(0px)", duration:.32, ease:"expo.out"}}, {L(t_b289 - 0.6, s0)});',
      f'    tl.to("#en-b289-t", {{opacity:0, duration:.15}}, {L(t_promo - 0.16, s0)});',
      f'    tl.fromTo("#en-bg", {{clipPath:"circle(0% at 50% 55%)"}}, {{clipPath:"circle(75% at 50% 55%)", duration:.7, ease:"power3.inOut"}}, {L(t_promo, s0)});',
      f'    tl.fromTo("#en-stripe", {{scaleX:0, transformOrigin:"0 50%"}}, {{scaleX:1, duration:.6, ease:"power3.out"}}, {L(t_promo + 0.5, s0)});',
      f'    tl.fromTo("#en-logo", {{opacity:0, scale:1.2, filter:"blur(14px)"}}, {{opacity:1, scale:1, filter:"blur(0px)", duration:.6, ease:"expo.out"}}, {L(t_promo + 0.45, s0)});',
      f'    tl.fromTo("#en-date", {{opacity:0, y:24}}, {{opacity:1, y:0, duration:.5, ease:"expo.out"}}, {L(t_promo + 0.95, s0)});',
      f'    tl.fromTo("#en-venue", {{opacity:0, y:24}}, {{opacity:1, y:0, duration:.5, ease:"expo.out"}}, {L(t_promo + 1.25, s0)});',
      f'    tl.fromTo("#en-cta", {{opacity:0}}, {{opacity:1, duration:.5, ease:"power2.out"}}, {L(t_promo + 1.7, s0)});',
      f'    tl.fromTo("#en-b289img", {{opacity:0, scale:.5, rotation:-14}}, {{opacity:1, scale:1, rotation:-6, duration:.55, ease:"back.out(1.7)"}}, {L(t_promo + 1.45, s0)});']
add_sfx("sfx-jauh", "whoosh-short.mp3", t_jauh - 0.06, 0.35)
add_sfx("sfx-b289", "whoosh.mp3", t_b289 - 0.66, 0.4)
add_sfx("sfx-riser", "riser.mp3", t_promo + 0.45 - 10.03, 0.22)
add_sfx("sfx-promo-hit", "impact-bass-1.mp3", t_promo + 0.49, 0.6)
add_sfx("sfx-date", "pop.mp3", t_promo + 0.99, 0.4)
add_sfx("sfx-venue", "click-soft.mp3", t_promo + 1.29, 0.5)
add_sfx("sfx-b289img", "pop.mp3", t_promo + 1.49, 0.4)
scenes.append(scene("endcard", s0, TOTAL - s0, "\n".join(bh), """
  .paper { position: absolute; inset: 0; background: radial-gradient(120% 90% at 50% 40%, #fff6e8 0%, var(--cream) 60%, #e8c99d 100%); }
  .edate { display: inline-block; font-family: var(--font-display); font-size: 76px; color: var(--paper);
           background: var(--red); padding: 10px 40px; border-radius: 14px; letter-spacing: .01em;
           box-shadow: 6px 6px 0 var(--red-deep); }
  .evenue { margin-top: 26px; display: flex; justify-content: center; align-items: center; gap: 16px;
            font-family: var(--font-display); font-size: 46px; color: var(--green-deep); }
  .evenue .pin { width: 26px; height: 26px; border-radius: 50% 50% 50% 0; transform: rotate(-45deg); background: var(--red); }
  .ecta { margin-top: 22px; font-family: var(--font-body); font-weight: 700; font-size: 30px; color: var(--ink); opacity: .8; }
  .eimg { position: absolute; right: 120px; top: 120px; width: 300px; border-radius: 18px; border: 8px solid #fff;
          box-shadow: 0 18px 40px rgba(0,0,0,.3); }
""", "\n".join(js)))
END_CARD_START = t_promo

# ================================================================= STICKERS (corners, while the video runs)
s0 = BODY_START
st_end = END_CARD_START
bh = [f'''    <div id="stk-l" class="clip card" data-start="0.2" data-duration="{round(st_end - s0 - 0.2, 2)}" data-track-index="1" style="left:96px;top:60px">
      <img id="stk-l-i" src="assets/img/logo-pesta-ikan.png" alt="Pesta Ikan Segar Sungai Pahang" class="stk" style="width:260px">
    </div>''',
      f'''    <div id="stk-r" class="clip card" data-start="0.45" data-duration="{round(st_end - s0 - 0.45, 2)}" data-track-index="2" style="right:96px;top:60px">
      <img id="stk-r-i" src="assets/img/banglo289.png" alt="Banglo289" class="stk stk-photo" style="width:270px">
    </div>''']
js = ['    tl.fromTo("#stk-l-i", {opacity:0, scale:.3, rotation:-24}, {opacity:1, scale:1, rotation:-5, duration:.6, ease:"back.out(1.8)"}, 0.2);',
      '    tl.fromTo("#stk-r-i", {opacity:0, scale:.3, rotation:22}, {opacity:1, scale:1, rotation:5, duration:.6, ease:"back.out(1.8)"}, 0.45);',
      f'    tl.to(["#stk-l-i", "#stk-r-i"], {{opacity:0, scale:.6, duration:.25, ease:"power3.in"}}, {L(st_end - 0.3, s0)});']
add_sfx("sfx-stk-l", "pop.mp3", s0 + 0.24, 0.35)
add_sfx("sfx-stk-r", "pop.mp3", s0 + 0.49, 0.3)
scenes.append(scene("stickers", s0, st_end - s0, "\n".join(bh), """
  .stk { display: block; filter: drop-shadow(0 0 0 #fff) drop-shadow(0 10px 18px rgba(0,0,0,.35)); }
  .stk-photo { border: 6px solid #fff; border-radius: 16px; }
""", "\n".join(js)))

# ================================================================= ROOT
def framing(c, k):
    a, z = c["start"], c["start"] + c["dur"]
    if c["kind"] == "body" and any(a < pe and z > ps for ps, pe in PANELS):
        mid = c["src"] == "A" and 45.0 <= c["in"] < 141.0
        if mid:
            return (1.28 if k % 2 else 1.2), 1.0, 0.08  # tighter framing: push the host well left of the card
        return (1.12 if k % 2 else 1.0), 1.0, 0.2  # anchor right edge: both people slide left of the card
    if c["kind"] == "title":
        return 1.06, 0.5, 0.38
    if c["src"] == "B" and c is b[-1]:
        return 1.0, 0.5, 0.38
    if c["kind"] == "hook":
        return 1.28, speaker_x(c["src"], c["in"], c["spk"]), 0.38
    if k % 2 == 1 and c["spk"] in ("razak", "host"):
        return 1.2, speaker_x(c["src"], c["in"], c["spk"]), 0.38
    if k % 2 == 1:
        return 1.1, 0.47, 0.38
    return 1.0, 0.5, 0.38


vids, sets = [], []
k = 0
for c in clips:
    g = GRADE_TITLE if c["kind"] == "title" else GRADE
    audio = 'muted' if c["kind"] == "title" else 'data-has-audio="true" data-volume="1" data-fade-in="0.03" data-fade-out="0.03"'
    vids.append(f'        <video id="{c["id"]}" class="clip" src="{SRC[c["src"]]}" data-start="{c["start"]:.2f}" data-duration="{c["dur"]:.2f}" '
                f'data-media-start="{c["in"]:.2f}" data-track-index="0" {audio} playsinline '
                f"data-color-grading='{json.dumps(g, separators=(',', ':'))}'></video>"
                f'<!-- {c["note"]} -->')
    sc, ox, oy = framing(c, k)
    sets.append(f'      tl.set("#frame", {{scale:{sc}, transformOrigin:"{ox*100:.0f}% {oy*100:.0f}%"}}, {c["start"]:.2f});')
    if c["kind"] == "body":
        k += 1
# end: footage sinks back as the promo card opens
sets.append(f'      tl.to("#frame", {{scale:1.08, duration:.7, ease:"power3.inOut"}}, {END_CARD_START:.2f});')

hosts = "\n".join(
    f'      <div id="{s["id"]}" data-composition-id="{s["id"]}" data-composition-src="compositions/{s["id"]}.html" '
    f'data-start="{s["start"]:.2f}" data-duration="{s["dur"]:.2f}" data-track-index="{1 if s["id"] != "stickers" else 2}" '
    f'data-track-kind="graphics" data-width="1920" data-height="1080" style="z-index:{10 if s["id"] != "stickers" else 20}"></div>'
    for s in scenes)
lane = {}
auds = []
busy = []  # (end, lane)
for name, file, ts, vol in sorted(sfx, key=lambda x: x[2]):
    dur = {"riser.mp3": 10.03, "whoosh-cinematic.mp3": 5.54, "impact-bass-1.mp3": 2.12, "impact-bass-2.mp3": 2.59,
           "sparkle.mp3": 1.8, "ping.mp3": 1.32, "whoosh.mp3": 0.57, "whoosh-short.mp3": 0.57, "click-soft.mp3": 0.37}.get(file, 0.72)
    ln = 3
    while any(e > ts and l == ln for e, l in busy):
        ln += 1
    busy.append((ts + dur, ln))
    auds.append(f'      <audio id="{name}" class="clip" src="assets/sfx/{file}" data-start="{ts:.2f}" data-duration="{dur}" data-track-index="{ln}" data-volume="{vol}"></audio>')

variables = json.dumps([
    {"id": "eventDate", "type": "string", "label": "Tarikh", "default": "25 – 27 DISEMBER 2026"},
    {"id": "venue", "type": "string", "label": "Lokasi", "default": "Banglo289, Jalan Raja Chulan, Kuala Lumpur"},
    {"id": "cta", "type": "string", "label": "Ayat penutup", "default": "Jom datang — ikan segar terus dari Sungai Pahang!"},
], ensure_ascii=False)

index = f"""<!doctype html>
<html lang="ms" data-composition-variables='{variables}'>
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #000; }}
      #root {{ width: 100%; height: 100%; position: relative; overflow: hidden; }}
      #edit {{ position: absolute; inset: 0; overflow: hidden; z-index: 1; }}
      #frame {{ position: absolute; inset: 0; }}
      #frame video {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; object-fit: cover; }}
    </style>
  </head>
  <body>
    <!-- Pesta Ikan Segar Sungai Pahang: interview edit. Generated by tools/build.py from tools/cuts.json -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL:.2f}" data-width="1920" data-height="1080">
      <div id="edit"><div id="frame">
{chr(10).join(vids)}
      </div></div>
{hosts}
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
print(f"hook end {HOOK_END}, body {BODY_START}-{VIDEO_END}, end card {END_CARD_START}, total {TOTAL}s, {len(clips)} clips, {len(sfx)} sfx")
