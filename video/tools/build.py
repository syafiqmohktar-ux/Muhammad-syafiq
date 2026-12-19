#!/usr/bin/env python3
"""Generate the HyperFrames composition for the Pesta Ikan Segar Sungai Pahang reel.

Edit decision list (EDL) -> index.html (footage + SFX + scene hosts)
                          -> compositions/*.html (overlays, captions)
Run: python3 tools/build.py <transcript.json>
"""
import json, sys, html, re
from pathlib import Path

PROJ = Path(__file__).resolve().parent.parent / "proj"
FPS = 30
W, H = 1080, 1920

# ---------------------------------------------------------------- EDL
# (id, clip, src_in, src_out, audio, grade_group, section, cam)
#   cam: base scale for punch-ins (1.0 wide, >1 punched in)
EDL = [
    ("hook",   "P1148309", 2.80, 5.74,  True,  "day",     "hook",   1.10),
    ("intro1", "P1148302", 2.30, 5.97,  True,  "day",     "intro",  1.00),
    ("intro2", "P1148302", 6.70, 9.80,  True,  "day",     "intro",  1.16),
    ("intro3", "P1148302", 10.25, 11.72, True, "day",     "intro",  1.00),
    ("fish",   "P1148303", 10.30, 22.85, True, "day",     "fish",   1.00),
    ("dish",   "P1148306", 1.70, 15.00, True,  "day",     "dish",   1.00),
    ("draw1",  "P1148309", 5.85, 12.32, True,  "day",     "draw",   1.00),
    ("draw2",  "P1148313", 3.95, 9.20,  True,  "day",     "draw",   1.08),
    ("draw3",  "P1148314", 6.12, 8.85,  True,  "day",     "draw",   1.12),
    ("cash",   "P1148318", 3.25, 11.35, True,  "counter", "cash",   1.00),
    ("coup1",  "P1148320", 3.10, 6.97,  True,  "counter", "coupon", 1.00),
    ("coup2",  "P1148321", 6.64, 8.60,  True,  "counter", "coupon", 1.14),
    ("write",  "P1148322", 1.00, 3.80,  False, "counter", "broll",  1.06),
    ("end",    "P1148323", 3.00, 10.40, False, "counter", "end",    1.00),
]

segs = []
t = 0.0
for sid, clip, a, b, aud, grp, sec, cam in EDL:
    d = round(b - a, 3)
    segs.append(dict(id=sid, clip=clip, a=a, b=b, d=d, start=round(t, 3), audio=aud,
                     grade=grp, section=sec, cam=cam))
    t += d
TOTAL = round(t, 3)
S = {s["id"]: s for s in segs}


def at(sid, src_t):
    """Map a source-clip time inside segment sid to film time."""
    s = S[sid]
    return round(s["start"] + (src_t - s["a"]), 3)


def sec_span(section):
    ss = [s for s in segs if s["section"] == section]
    return ss[0]["start"], round(ss[-1]["start"] + ss[-1]["d"], 3)


# ---------------------------------------------------------------- captions
FIX = {
    "pescai": "Pesta", "ika": "Ikan", "pelampam,": "lampam,", "botol": "motor",
    "span": "spend", "sepan": "spend", "akad": "akak", "kopang,": "kupon,",
    "jual": "join", "resik": "resit", "lelaki": "lucky",
}
GOLD = {"rm100", "rm200", "200,", "motor", "lucky", "draw", "draw?", "draw,", "draw.",
        "kupon", "kupon.", "kupon?", "kupon,", "dua", "dua.", "baung,", "jelawat,", "lampam,",
        "tenggalan", "patin", "buah.", "kerai", "goreng.", "menang", "menang,", "pemenang",
        "goreng", "-goreng,", "bakar", "-bakar,", "lemak", "rebus.", "asam", "masak", "ramai", "-ramai."}

def build_words(tr):
    words = []
    for s in segs:
        if not s["audio"] or s["id"] == "hook":
            continue
        for ws, we, txt in tr[s["clip"]]["words"]:
            ov = min(we, s["b"]) - max(ws, s["a"])
            if ov <= 0.05 or (ov / max(we - ws, 0.01) < 0.5 and (txt.strip(), s["id"]) not in (("Eh,", "intro2"), ("Ini", "cash"))):
                continue
            raw = txt.strip()
            low = raw.lower()
            raw = FIX.get(low, raw)
            if low == "tenggalan":
                raw = "tengalan"
            if raw.startswith("-") and words:          # goreng -goreng -> goreng-goreng
                words[-1]["text"] += raw
                words[-1]["end"] = at(s["id"], min(we, s["b"]))
                words[-1]["gold"] = words[-1]["gold"] or low in GOLD
                continue
            words.append(dict(text=raw, start=at(s["id"], max(ws, s["a"])),
                              end=at(s["id"], min(we, s["b"])), gold=low in GOLD,
                              seg=s["id"]))
    # small text fixes
    prev = None
    for w in words:
        if prev is None or prev != w["seg"]:
            w["text"] = w["text"][:1].upper() + w["text"][1:]
        prev = w["seg"]
        if w["text"] == "200,":
            w["text"] = "RM200,"
        w["text"] = w["text"].replace("RM100", "RM100").replace("Kakak", "kakak")
    return words


def group_words(words):
    groups, cur = [], []
    for i, w in enumerate(words):
        if cur:
            gap = w["start"] - cur[-1]["end"]
            chars = sum(len(x["text"]) for x in cur) + len(w["text"])
            if (len(cur) >= 3 or gap >= 0.15 or chars > 17 or w["seg"] != cur[-1]["seg"]
                    or re.search(r"[.,?!]$", cur[-1]["text"]) or (w["text"][:1].isupper() and not w["text"].startswith("RM") and w["text"] not in ("Sungai","Pahang","Ikan","Segar","Pesta"))):
                groups.append(cur)
                cur = []
        cur.append(w)
    if cur:
        groups.append(cur)
    return groups


# ---------------------------------------------------------------- HTML helpers
HEAD_FONTS = """
      @import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@800;900&display=swap');
"""
PALETTE = """
        --cream: #F7EDD8;
        --green: #1E4A2C;
        --green-2: #2F6B3F;
        --red: #C62D2F;
        --gold: #F2B84B;
        --ink: #101510;
"""


def esc(s):
    return html.escape(s, quote=True)


def scene(cid, body, css, js, dur):
    return f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; pointer-events: none; {PALETTE} }}
    #root * {{ box-sizing: border-box; }}
    #root .card {{ position: absolute; font-family: 'Montserrat', sans-serif; font-weight: 900; }}
{css}
  </style>
  <div id="root" data-composition-id="{cid}" data-width="{W}" data-height="{H}" data-duration="{dur}">
{body}
  </div>
  <script>
    (() => {{
    const tl = gsap.timeline({{ paused: true }});
{js}
    window.__timelines["{cid}"] = tl;
    }})();
  </script>
</template>
"""


# ---------------------------------------------------------------- scenes
def build_scenes(words):
    files = {}

    # ---- HOOK (0 -> end of hook seg) ----
    h0, h1 = sec_span("hook")
    dur = round(h1 - h0, 3)
    body = """
    <div id="hook-scrim" class="scrim"></div>
    <div id="hook-kicker" class="card kicker">PESTA IKAN SEGAR</div>
    <div id="hook-l1" class="card pill"><span>BELANJA RM100</span></div>
    <div id="hook-l2" class="card big"><span class="w" id="hook-w1">MENANG</span> <span class="w hl" id="hook-w2">MOTOR?!</span></div>
"""
    css = """
    #root .scrim { position:absolute; left:0; right:0; top:860px; height:520px;
      background: linear-gradient(180deg, rgba(10,14,10,0) 0%, rgba(10,14,10,.55) 45%, rgba(10,14,10,.7) 100%); opacity:0; }
    #root .kicker { left:120px; width:660px; top:925px; text-align:left; font-size:30px; letter-spacing:.14em;
      color: var(--cream); font-weight:800; }
    #root .pill { left:120px; top:975px; padding:12px 24px; background: var(--red); color:#fff; font-size:54px;
      border-radius:14px; letter-spacing:.01em; box-shadow: 0 10px 30px rgba(0,0,0,.35); }
    #root .big { left:116px; width:780px; top:1075px; font-size:96px; line-height:1; color:#fff; letter-spacing:-.02em;
      text-shadow: 0 6px 0 var(--green), 0 14px 30px rgba(0,0,0,.45); white-space:nowrap; }
    #root .big .w { display:inline-block; }
    #root .big .hl { color: var(--gold); }
"""
    js = """
    tl.fromTo("#hook-scrim", {opacity:0}, {opacity:1, duration:0.25, ease:"power2.out"}, 0);
    tl.fromTo("#hook-kicker", {opacity:0, filter:"blur(8px)"}, {opacity:1, filter:"blur(0px)", duration:0.2, ease:"power4.out"}, 0.05);
    tl.fromTo("#hook-l1", {opacity:0, scale:1.6, rotation:-4}, {opacity:1, scale:1, rotation:-2, duration:0.32, ease:"expo.out", transformOrigin:"0%% 50%%"}, 0.1);
    tl.fromTo("#hook-w1", {opacity:0, y:40}, {opacity:1, y:0, duration:0.3, ease:"expo.out"}, 0.55);
    tl.fromTo("#hook-w2", {opacity:0, scale:2.2}, {opacity:1, scale:1, duration:0.4, ease:"back.out(1.6)", transformOrigin:"20%% 60%%"}, 0.8);
    tl.to(["#hook-kicker","#hook-l1","#hook-l2","#hook-scrim"], {opacity:0, filter:"blur(8px)", duration:0.18, ease:"power2.in"}, %(out)s);
""" % {"out": round(dur - 0.22, 3)}
    files["hook"] = (h0, dur, scene("hook", body, css, js, dur))

    # ---- INTRO chip + prize tag ----
    i0, i1 = sec_span("intro")
    dur = round(i1 - i0, 3)
    t_prize = round(at("intro2", 8.84) - i0, 3)   # "ini untuk pemenang"
    body = """
    <div id="in-prize" class="card prize"><div class="lbl">HADIAH UTAMA</div><div class="val">MOTOR!</div></div>
"""
    css = """
    #root .prize { left:150px; top:900px; background: var(--gold); color: var(--ink); padding:16px 28px 18px;
      border-radius:18px; box-shadow:0 12px 30px rgba(0,0,0,.35); transform-origin: 0% 100%; }
    #root .prize .lbl { font-size:30px; letter-spacing:.16em; font-weight:800; }
    #root .prize .val { font-size:74px; line-height:1; color: var(--red); letter-spacing:-.01em; }
"""
    js = f"""
    tl.fromTo("#in-prize", {{opacity:0, scale:0.3, rotation:-12}}, {{opacity:1, scale:1, rotation:-5, duration:0.5, ease:"back.out(1.7)"}}, {t_prize});
    tl.to("#in-prize", {{opacity:0, scale:0.85, duration:0.2, ease:"power2.in"}}, {round(at('intro3', 11.70) - i0 - 0.25, 3)});
"""
    files["intro"] = (i0, dur, scene("intro", body, css, js, dur))

    # ---- FISH list ----
    f0, f1 = sec_span("fish")
    dur = round(f1 - f0, 3)
    fish = [("Ikan Baung", 18.22), ("Ikan Jelawat", 19.14), ("Ikan Lampam", 20.20),
            ("Ikan Tengalan", 21.52), ("Patin Buah", 22.12)]
    t_head = round(at("fish", 13.86) - f0, 3)   # "banyak jenis ikan segar"
    body = ['    <div id="fi-head" class="card head">IKAN SEGAR <span>DARI SUNGAI PAHANG</span></div>',
            '    <div id="fi-list" class="card list">']
    js = [f'    tl.fromTo("#fi-head", {{opacity:0, y:-30}}, {{opacity:1, y:0, duration:0.5, ease:"expo.out"}}, {t_head});']
    for k, (name, st) in enumerate(fish):
        tt = round(at("fish", st) - f0 - 0.05, 3)
        body.append(f'      <div id="fi-{k}" class="item"><span class="n">{k+1:02d}</span>{name}</div>')
        js.append(f'    tl.fromTo("#fi-{k}", {{opacity:0, x:-50, scale:0.9}}, {{opacity:1, x:0, scale:1, duration:0.4, ease:"back.out(1.5)"}}, {tt});')
    body.append('    </div>')
    out = round(dur - 0.35, 3)
    js.append(f'    tl.to(["#fi-head",' + ",".join(f'"#fi-{k}"' for k in range(5)) +
              f'], {{opacity:0, x:-40, duration:0.25, stagger:0.03, ease:"power3.in"}}, {out - 0.12});')
    css = """
    #root .head { left:120px; top:818px; padding:8px 16px; background: rgba(12,20,14,.78); border-radius:10px;
      color:#fff; font-size:30px; line-height:1; letter-spacing:.06em; }
    #root .head span { color: var(--gold); font-weight:800; }
    #root .list { left:120px; width:660px; top:880px; display:flex; flex-wrap:wrap; gap:10px; }
    #root .item { position:relative; height:52px; display:flex; align-items:center; gap:16px; padding:0 26px 0 12px;
      background: rgba(247,237,216,.94); color: var(--green); font-size:30px; border-radius:12px;
      box-shadow: 0 8px 22px rgba(0,0,0,.28); }
    #root .item .n { background: var(--green); color: var(--gold); font-size:28px; padding:8px 10px; border-radius:9px; }
"""
    files["fish"] = (f0, dur, scene("fish", "\n".join(body), css, "\n".join(js), dur))

    # ---- DISHES + hero ----
    d0, d1 = sec_span("dish")
    dur = round(d1 - d0, 3)
    dishes = [("GORENG-GORENG", 6.90), ("BAKAR-BAKAR", 7.70), ("MASAK LEMAK", 8.56), ("ASAM REBUS", 9.78)]
    body, js = ['    <div id="di-list" class="card dlist">'], []
    for k, (name, st) in enumerate(dishes):
        tt = round(at("dish", st) - d0 - 0.04, 3)
        body.append(f'      <div id="di-{k}" class="dchip">{name}</div>')
        js.append(f'    tl.fromTo("#di-{k}", {{opacity:0, y:30, scale:0.7}}, {{opacity:1, y:0, scale:1, duration:0.35, ease:"back.out(1.8)"}}, {tt});')
    body.append('    </div>')
    t_out = round(at("dish", 10.54) - d0, 3)   # "Tapi..."
    js.append(f'    tl.to([' + ",".join(f'"#di-{k}"' for k in range(4)) + f'], {{opacity:0, y:-20, duration:0.2, stagger:0.03, ease:"power3.in"}}, {t_out});')
    t_hero = round(at("dish", 13.40) - d0, 3)  # "ikan kerai goreng"
    body.append("""    <div id="di-flash" class="flash"></div>
    <div id="di-hero" class="card hero"><div class="k">MENU WAJIB CUBA</div><div class="t1">IKAN KERAI</div><div class="t2">GORENG</div></div>""")
    js.append(f'    tl.fromTo("#di-flash", {{opacity:0}}, {{opacity:0.55, duration:0.05, ease:"none"}}, {t_hero});')
    js.append(f'    tl.to("#di-flash", {{opacity:0, duration:0.3, ease:"power2.out"}}, {round(t_hero + 0.05, 3)});')
    js.append(f'    tl.fromTo("#di-hero", {{opacity:0, scale:1.9}}, {{opacity:1, scale:1, duration:0.42, ease:"expo.out"}}, {t_hero});')
    js.append(f'    tl.to("#di-hero", {{opacity:0, filter:"blur(10px)", duration:0.18, ease:"power2.in"}}, {round(dur - 0.2, 3)});')
    css = """
    #root .dlist { left:120px; width:660px; top:880px; display:flex; flex-wrap:wrap; gap:12px; }
    #root .dchip { height:66px; padding:0 24px; display:flex; align-items:center; background: var(--green);
      color: var(--cream); font-size:30px; letter-spacing:.04em; border-radius:999px; border:3px solid var(--gold);
      box-shadow: 0 8px 22px rgba(0,0,0,.3); }
    #root .flash { position:absolute; inset:0; background:#FFF6E2; opacity:0; }
    #root .hero { left:120px; width:660px; top:850px; text-align:left; color:#fff; transform-origin: 30% 50%; }
    #root .hero .k { display:table; background: var(--red); color:#fff; font-size:28px; letter-spacing:.14em;
      padding:8px 16px; border-radius:8px; margin-bottom:10px; font-weight:800; }
    #root .hero .t1 { font-size:66px; line-height:.95; display:inline; letter-spacing:-.02em; color: var(--gold);
      text-shadow: 0 6px 0 var(--green), 0 16px 32px rgba(0,0,0,.5); }
    #root .hero .t2 { font-size:110px; line-height:.92; letter-spacing:-.03em;
      text-shadow: 0 7px 0 var(--red), 0 16px 32px rgba(0,0,0,.5); }
"""
    files["dish"] = (d0, dur, scene("dish", "\n".join(body), css, "\n".join(js), dur))

    # ---- LUCKY DRAW ----
    l0, l1 = sec_span("draw")
    dur = round(l1 - l0, 3)
    t_badge = round(at("draw1", 7.70) - l0, 3)
    t_b_out = round(at("draw1", 12.30) - l0 - 0.2, 3)
    t_r1 = round(at("draw2", 5.78) - l0, 3)
    t_r2 = round(at("draw2", 7.56) - l0, 3)
    t_r_out = round(S["draw3"]["start"] - l0 - 0.2, 3)
    t_cta = round(at("draw3", 7.22) - l0, 3)   # "Jom korang join"
    body = """
    <div id="ld-badge" class="card badge"><span class="s">&#9733;</span> LUCKY DRAW <span class="s">&#9733;</span></div>
    <div id="ld-r1" class="card rule"><div class="amt">RM100</div><div class="eq">=</div><div class="cp">1 KUPON</div></div>
    <div id="ld-r2" class="card rule r2"><div class="amt">RM200</div><div class="eq">=</div><div class="cp">2 KUPON</div></div>
    <div id="ld-cta" class="card cta">JOM JOIN<br><span>RAMAI-RAMAI!</span></div>
"""
    js = f"""
    tl.fromTo("#ld-badge", {{opacity:0, scale:0.2, rotation:8}}, {{opacity:1, scale:1, rotation:-3, duration:0.5, ease:"back.out(1.8)"}}, {t_badge});
    tl.to("#ld-badge", {{opacity:0, scale:0.8, duration:0.2, ease:"power2.in"}}, {t_b_out});
    tl.fromTo("#ld-r1", {{opacity:0, x:-80}}, {{opacity:1, x:0, duration:0.45, ease:"expo.out"}}, {t_r1});
    tl.fromTo("#ld-r1 .amt", {{scale:1.5}}, {{scale:1, duration:0.4, ease:"back.out(2)"}}, {t_r1});
    tl.fromTo("#ld-r2", {{opacity:0, x:-80}}, {{opacity:1, x:0, duration:0.45, ease:"expo.out"}}, {t_r2});
    tl.fromTo("#ld-r2 .amt", {{scale:1.5}}, {{scale:1, duration:0.4, ease:"back.out(2)"}}, {t_r2});
    tl.to(["#ld-r1","#ld-r2"], {{opacity:0, x:-50, duration:0.2, stagger:0.04, ease:"power3.in"}}, {t_r_out});
    tl.fromTo("#ld-cta", {{opacity:0, scale:1.8, rotation:-6}}, {{opacity:1, scale:1, rotation:-3, duration:0.4, ease:"expo.out"}}, {t_cta});
    tl.to("#ld-cta", {{opacity:0, duration:0.15, ease:"power2.in"}}, {round(dur - 0.18, 3)});
"""
    css = """
    #root .badge { left:120px; top:900px; padding:16px 30px; background: linear-gradient(180deg,#FFD36E,#F2B84B);
      color: var(--red); font-size:56px; letter-spacing:.04em; border-radius:16px; border:4px solid #fff;
      box-shadow: 0 12px 30px rgba(0,0,0,.35); }
    #root .badge .s { color: var(--green); font-size:40px; }
    #root .rule { left:120px; top:872px; display:flex; align-items:center; gap:18px; padding:14px 26px 14px 14px;
      background: rgba(15,22,16,.82); border-radius:18px; border:2px solid rgba(242,184,75,.6); }
    #root .rule.r2 { top:962px; }
    #root .rule .amt { background: var(--gold); color: var(--ink); font-size:42px; padding:4px 14px; border-radius:12px; }
    #root .rule .eq { color: var(--cream); font-size:44px; }
    #root .rule .cp { color: #fff; font-size:40px; }
    #root .cta { left:120px; top:880px; color:#fff; font-size:80px; line-height:.95; letter-spacing:-.02em;
      text-shadow: 0 6px 0 var(--red), 0 16px 32px rgba(0,0,0,.5); transform-origin: 0% 50%; }
    #root .cta span { color: var(--gold); text-shadow: 0 6px 0 var(--green), 0 16px 32px rgba(0,0,0,.5); }
"""
    files["draw"] = (l0, dur, scene("draw", body, css, js, dur))

    # ---- CASHIER: 2X peluang ----
    c0, c1 = sec_span("cash")
    dur = round(c1 - c0, 3)
    t_x2 = round(at("cash", 8.74) - c0, 3)
    body = """
    <div id="ca-x2" class="card x2"><div class="n">2X</div><div class="t">PELUANG<br>MENANG</div></div>
"""
    js = f"""
    tl.fromTo("#ca-x2", {{opacity:0, scale:0.3, rotation:-10}}, {{opacity:1, scale:1, rotation:-4, duration:0.5, ease:"back.out(1.9)"}}, {t_x2});
    tl.to("#ca-x2", {{opacity:0, scale:0.85, duration:0.2, ease:"power2.in"}}, {round(dur - 0.25, 3)});
"""
    css = """
    #root .x2 { left:400px; top:900px; display:flex; align-items:center; gap:14px; padding:14px 24px;
      background: var(--red); color:#fff; border-radius:20px; border:4px solid #fff; box-shadow:0 12px 30px rgba(0,0,0,.35);
      transform-origin: 50% 50%; }
    #root .x2 .n { font-size:92px; line-height:1; color: var(--gold); }
    #root .x2 .t { font-size:30px; line-height:1.05; letter-spacing:.06em; }
"""
    files["cash"] = (c0, dur, scene("cash", body, css, js, dur))

    # ---- B-ROLL instruction ----
    b0, b1 = sec_span("broll")
    dur = round(b1 - b0, 3)
    body = """
    <div id="br-step" class="card step"><div class="k">LANGKAH TERAKHIR</div><div class="t">Isi butiran,<br>masuk kotak cabutan!</div></div>
"""
    js = f"""
    tl.fromTo("#br-step", {{opacity:0, y:40}}, {{opacity:1, y:0, duration:0.45, ease:"expo.out"}}, 0.15);
    tl.fromTo("#br-step .t", {{opacity:0, filter:"blur(6px)"}}, {{opacity:1, filter:"blur(0px)", duration:0.2, ease:"power4.out"}}, 0.3);
    tl.to("#br-step", {{opacity:0, y:-20, duration:0.2, ease:"power2.in"}}, {round(dur - 0.25, 3)});
"""
    css = """
    #root .step { left:120px; width:660px; top:480px; padding:24px 30px; background: rgba(247,237,216,.95);
      border-radius:22px; box-shadow:0 14px 34px rgba(0,0,0,.3); }
    #root .step .k { color: var(--red); font-size:30px; letter-spacing:.16em; font-weight:800; margin-bottom:8px; }
    #root .step .t { color: var(--green); font-size:52px; line-height:1.02; letter-spacing:-.01em; }
"""
    files["broll"] = (b0, dur, scene("broll", body, css, js, dur))

    # ---- END CARD ----
    e0, e1 = sec_span("end")
    dur = round(e1 - e0, 3)
    body = """
    <div id="en-scrim" class="escrim"></div>
    <div id="en-k" class="card ek">JOM KE BANGLO289!</div>
    <img id="en-logo" class="elogo" src="assets/brand/pesta-ikan-segar.png" alt="Pesta Ikan Segar Sungai Pahang">
    <div id="en-date" class="card edate"><div class="d">25 &ndash; 27</div><div class="m">DISEMBER 2026</div></div>
    <div id="en-loc" class="card eloc"><img class="blogo" src="assets/brand/banglo289.png" alt="Banglo289"><div><span class="pin"></span> Jalan Raja Chulan,<br>Kuala Lumpur</div></div>
    <div id="en-line" class="card eline"><span class="a">Belanja RM100</span><span class="b">peluang menang MOTOR!</span></div>
    <div id="en-tc" class="card etc">*Tertakluk kepada terma &amp; syarat</div>
"""
    js = """
    tl.fromTo("#en-scrim", {opacity:0}, {opacity:1, duration:0.5, ease:"power2.inOut"}, 0.2);
    tl.fromTo("#en-k", {opacity:0, y:20}, {opacity:1, y:0, duration:0.4, ease:"expo.out"}, 0.6);
    tl.fromTo("#en-logo", {opacity:0, scale:1.35, filter:"blur(8px)"}, {opacity:1, scale:1, filter:"blur(0px)", duration:0.5, ease:"expo.out"}, 1.4);
    tl.fromTo("#en-date", {opacity:0, scale:0.6}, {opacity:1, scale:1, duration:0.5, ease:"back.out(1.7)"}, 2.0);
    tl.fromTo("#en-loc", {opacity:0, y:30}, {opacity:1, y:0, duration:0.45, ease:"expo.out"}, 2.4);
    tl.fromTo("#en-line", {opacity:0, y:30}, {opacity:1, y:0, duration:0.45, ease:"expo.out"}, 2.8);
    tl.fromTo("#en-tc", {opacity:0}, {opacity:0.85, duration:0.4, ease:"power2.out"}, 3.2);
"""
    css = """
    #root .escrim { position:absolute; inset:0; background: radial-gradient(120% 70% at 50% 38%, rgba(16,30,20,.55) 0%, rgba(10,16,12,.86) 70%); opacity:0; }
    #root .elogo { position:absolute; left:214px; top:350px; width:580px; height:auto; filter: drop-shadow(0 14px 30px rgba(0,0,0,.5)); }
    #root .ek { left:120px; width:768px; top:300px; text-align:center; color: var(--gold); font-size:36px; letter-spacing:.16em; font-weight:800; }
    #root .et1 { left:120px; width:768px; top:392px; text-align:center; color:#fff; font-size:70px; white-space:nowrap; line-height:1; letter-spacing:-.02em;
      text-shadow: 0 6px 0 var(--red), 0 14px 30px rgba(0,0,0,.5); }
    #root .et2 { left:120px; width:768px; top:492px; text-align:center; color: var(--cream); font-size:70px; white-space:nowrap; line-height:1; letter-spacing:-.02em;
      text-shadow: 0 6px 0 var(--green-2), 0 14px 30px rgba(0,0,0,.5); }
    #root .edate { left:254px; width:500px; top:722px; text-align:center; background: var(--red); color:#fff;
      border-radius:22px; padding:14px 10px 16px; border:4px solid var(--gold); box-shadow:0 14px 34px rgba(0,0,0,.4); }
    #root .edate .d { font-size:84px; line-height:1; letter-spacing:-.01em; }
    #root .edate .m { font-size:34px; letter-spacing:.14em; color: var(--gold); margin-top:4px; }
    #root .eloc { left:120px; width:660px; top:900px; display:flex; align-items:center; justify-content:center; gap:18px;
      color:#fff; font-size:32px; line-height:1.15; font-weight:800; text-align:left; }
    #root .eloc .blogo { width:170px; height:auto; flex:none; filter: drop-shadow(0 6px 14px rgba(0,0,0,.5)); }
    #root .eloc .pin { display:inline-block; width:22px; height:22px; background: var(--gold); border-radius:50% 50% 50% 0; transform: rotate(-45deg);
      box-shadow: inset 0 0 0 6px var(--gold), inset 0 0 0 12px var(--ink); margin-right:4px; }
    #root .eline { left:120px; width:660px; top:1040px; display:flex; flex-direction:column; align-items:center; gap:10px; }
    #root .eline .a { background: var(--gold); color: var(--ink); font-size:46px; padding:8px 22px; border-radius:12px; }
    #root .eline .b { color:#fff; font-size:40px; text-align:center; }
    #root .etc { left:120px; width:660px; top:1196px; text-align:center; color: var(--cream); font-size:28px; font-weight:800; letter-spacing:.04em; }
"""
    files["end"] = (e0, dur, scene("end", body, css, js, dur))

    # ---- BRAND STICKERS (persistent corners, intro -> end card) ----
    b_st = S["intro1"]["start"]
    b_dur = round(S["end"]["start"] + 0.4 - b_st, 3)
    body = """
    <img id="br-pesta" class="stk" src="assets/brand/pesta-ikan-segar.png" alt="Pesta Ikan Segar Sungai Pahang">
    <img id="br-banglo" class="stk" src="assets/brand/banglo289.png" alt="Banglo289">
"""
    js = f"""
    tl.fromTo("#br-pesta", {{opacity:0, scale:0.6, rotation:-8}}, {{opacity:1, scale:1, rotation:-3, duration:0.5, ease:"back.out(1.6)"}}, 0.25);
    tl.fromTo("#br-banglo", {{opacity:0, scale:0.6, rotation:8}}, {{opacity:1, scale:1, rotation:2, duration:0.5, ease:"back.out(1.6)"}}, 0.4);
    tl.to(["#br-pesta", "#br-banglo"], {{opacity:0, scale:0.85, duration:0.3, ease:"power2.in"}}, {round(b_dur - 0.35, 3)});
"""
    css = """
    #root .stk { position:absolute; height:auto; filter: drop-shadow(0 6px 14px rgba(0,0,0,.45)); opacity:0; }
    #root #br-pesta { left:120px; top:292px; width:180px; transform-origin: 0% 0%; }
    #root #br-banglo { left:743px; top:290px; width:145px; transform-origin: 100% 0%; }
"""
    files["brand"] = (b_st, b_dur, scene("brand", body, css, js, b_dur))

    # ---- CAPTIONS ----
    groups = group_words(words)
    body, js = [], []
    for gi, g in enumerate(groups):
        spans = "".join(
            f'<span class="cw{" g" if w["gold"] else ""}" id="c{gi}-{wi}">{esc(w["text"])}</span> '
            for wi, w in enumerate(g))
        body.append(f'    <div class="cg" id="cg{gi}"><div class="ct">{spans.strip()}</div></div>')
        gs = max(0.0, g[0]["start"] - 0.05)
        nxt = groups[gi + 1][0]["start"] if gi + 1 < len(groups) else TOTAL
        seg_end = S[g[-1]["seg"]]["start"] + S[g[-1]["seg"]]["d"]
        ge = min(g[-1]["end"] + 0.25, nxt - 0.07, seg_end)
        ge = max(ge, gs + 0.3)
        js.append(f'    tl.fromTo("#cg{gi}", {{opacity:0, scale:0.86, y:14}}, {{opacity:1, scale:1, y:0, duration:0.14, ease:"back.out(2)"}}, {gs:.3f});')
        for wi, w in enumerate(g):
            js.append(f'    tl.fromTo("#c{gi}-{wi}", {{color:"#FFFFFF"}}, {{color:"{ "#F2B84B" if w["gold"] else "#FFF3C9" }", duration:0.06, ease:"none"}}, {w["start"]:.3f});')
        js.append(f'    tl.to("#cg{gi}", {{opacity:0, duration:0.08, ease:"power2.in"}}, {ge - 0.08:.3f});')
        js.append(f'    tl.set("#cg{gi}", {{opacity:0, visibility:"hidden"}}, {ge:.3f});')
    css = """
    #root .cg { position:absolute; left:120px; width:660px; top:1068px; height:180px; display:flex; align-items:flex-end;
      justify-content:center; text-align:center; opacity:0;
      font-family:'Montserrat', sans-serif; font-weight:900; font-size:60px; line-height:1.08; color:#fff;
      letter-spacing:-.01em; overflow:visible;
      text-shadow: 0 4px 0 rgba(0,0,0,.85), 0 0 18px rgba(0,0,0,.55), 3px 3px 0 #000, -3px 3px 0 #000, 3px -3px 0 #000, -3px -3px 0 #000; }
    #root .ct { width:100%; }
    #root .cw { display:inline-block; }
"""
    files["captions"] = (0, TOTAL, scene("captions", "\n".join(body), css, "\n".join(js), TOTAL))
    return files, groups


# ---------------------------------------------------------------- SFX
def build_sfx():
    # (file, film_time_of_visual_hit, onset_in_file, volume)
    WH, WH_ON = "whoosh.mp3", 0.162
    WC, WC_ON = "whoosh-cinematic.mp3", 2.503
    POP, POP_ON = "pop.mp3", 0.11
    CLK, CLK_ON = "click-soft.mp3", 0.045
    IMP, IMP_ON = "impact-bass-1.mp3", 0.045
    SPK, SPK_ON = "sparkle.mp3", 0.02
    RIS, RIS_PK = "riser.mp3", 3.472
    f1 = 1 / FPS
    out = []
    def add(fname, hit, onset, vol, dur=None, media_start=0.0):
        st = round(hit + f1 - onset, 3)
        if st < 0:
            media_start = round(-st, 3); st = 0.0
        out.append((fname, st, vol, dur, media_start))
    add(IMP, 0.10, IMP_ON, 0.55)                                  # hook slam
    add(POP, 0.80, POP_ON, 0.7)                                   # MOTOR?!
    add(WH, S["intro1"]["start"], WH_ON, 0.5)                     # into intro
    add(POP, at("intro2", 8.84), POP_ON, 0.7)                     # prize tag
    add(WC, S["fish"]["start"], WC_ON, 0.35, 3.2, 1.2)            # into fish
    for k, st in enumerate([18.22, 19.14, 20.20, 21.52, 22.12]):
        add(POP if k % 2 == 0 else CLK, at("fish", st) - 0.05, POP_ON if k % 2 == 0 else CLK_ON, 0.55 if k % 2 == 0 else 0.9)
    add(WH, S["dish"]["start"], WH_ON, 0.45)
    for k, st in enumerate([6.90, 7.70, 8.56, 9.78]):
        add(CLK if k % 2 == 0 else POP, at("dish", st) - 0.04, CLK_ON if k % 2 == 0 else POP_ON, 0.9 if k % 2 == 0 else 0.5)
    add(IMP, at("dish", 13.40), IMP_ON, 0.5)                      # IKAN KERAI GORENG
    add(WC, S["draw1"]["start"], WC_ON, 0.35, 3.2, 1.2)
    add(SPK, at("draw1", 7.70), SPK_ON, 0.35)                     # LUCKY DRAW badge
    add(POP, at("draw2", 5.78), POP_ON, 0.6)
    add(POP, at("draw2", 7.56), POP_ON, 0.6)
    add(WH, S["draw3"]["start"], WH_ON, 0.4)
    add(POP, at("draw3", 7.22), POP_ON, 0.6)
    add(WH, S["cash"]["start"], WH_ON, 0.45)
    add(POP, at("cash", 8.74), POP_ON, 0.65)                      # 2X
    add(WH, S["write"]["start"], WH_ON, 0.45)
    add(WH, S["end"]["start"], WH_ON, 0.4)
    end_hit = round(S["end"]["start"] + 1.4, 3)                   # end title lands
    out.append((RIS, round(end_hit - RIS_PK, 3), 0.3, 3.6, 0.0))
    add(IMP, end_hit, IMP_ON, 0.5)
    return out


# ---------------------------------------------------------------- root
# in-shot punch-ins on the long takes: (source time, scale, duration)
PUNCHES = {
    "fish":  [(17.18, 1.08, 0.35)],                      # "Contohnya" -> list of fish
    "dish":  [(10.54, 1.12, 0.35), (13.40, 1.28, 0.3)],  # "Tapi..." / IKAN KERAI GORENG
    "draw1": [(9.26, 1.12, 0.35)],                       # "Macam mana saya nak join"
    "cash":  [(5.96, 1.12, 0.35)],                       # RM200
}
def build_root(files, sfx):
    vids, cams, tl = [], [], []
    z = 1
    for i, s in enumerate(segs):
        vol = {"coup1": 1.25, "hook": 1.1, "draw1": 1.1, "cash": 1.1}.get(s["id"], 1)
        aud = f'data-has-audio="true" data-volume="{vol}" data-fade-in="0.03" data-fade-out="0.04"' if s["audio"] else "muted"
        vids.append(f"""      <div id="cam-{s['id']}" class="cam" style="z-index:{z}">
        <video id="v-{s['id']}" class="clip grade-{s['grade']}" src="assets/clips/{s['clip']}.mp4"
          data-start="{s['start']}" data-duration="{s['d']}" data-media-start="{s['a']}" data-track-index="0"
          {aud} playsinline></video>
      </div>""")
        z += 1
        # camera motion (one chain of non-overlapping tweens per shot):
        # settle-in on a section change, slow drift, then punches on emphasis words
        base = s["cam"]
        first_of_section = i == 0 or segs[i - 1]["section"] != s["section"]
        st, d = s["start"], s["d"]
        end = round(st + d, 3)
        t0, cur = st, base
        if first_of_section and i > 0:
            tl.append(f'    tl.fromTo("#cam-{s["id"]}", {{scale:{base + 0.14:.2f}, y:-50}}, {{scale:{base:.2f}, y:0, duration:0.45, ease:"expo.out"}}, {st});')
            t0 = round(st + 0.45, 3)
        else:
            tl.append(f'    tl.set("#cam-{s["id"]}", {{scale:{base:.2f}, y:0}}, {st});')
        for (pt, to, pd) in PUNCHES.get(s["id"], []):
            ft = at(s["id"], pt)
            if ft - t0 > 0.1:
                cur = round(cur + 0.02, 3)
                tl.append(f'    tl.to("#cam-{s["id"]}", {{scale:{cur}, duration:{ft - t0:.3f}, ease:"none"}}, {t0});')
            tl.append(f'    tl.to("#cam-{s["id"]}", {{scale:{to}, duration:{pd}, ease:"power3.out"}}, {ft});')
            t0, cur = round(ft + pd, 3), to
        if end - t0 > 0.1:
            tl.append(f'    tl.to("#cam-{s["id"]}", {{scale:{round(cur + 0.03, 3)}, duration:{end - t0:.3f}, ease:"none"}}, {t0});')
    # flash on section changes
    flashes = [s["start"] for i, s in enumerate(segs) if i > 0 and segs[i - 1]["section"] != s["section"]]
    tl.append('    tl.set("#flash", {opacity:0}, 0);')
    for k, ft in enumerate(flashes):
        tl.append(f'    tl.set("#flash", {{opacity:0.45}}, {ft});')
        tl.append(f'    tl.to("#flash", {{opacity:0, duration:0.22, ease:"power2.out"}}, {ft});')
    hosts = []
    for name in ["hook", "intro", "fish", "dish", "draw", "cash", "broll", "end", "brand"]:
        st, dur, _ = files[name]
        hosts.append(f'      <div id="{name}" data-composition-id="{name}" data-composition-src="compositions/{name}.html" '
                     f'data-start="{st}" data-duration="{dur}" data-track-index="1" data-track-kind="graphics" '
                     f'data-width="{W}" data-height="{H}" style="z-index:50"></div>')
    hosts.append(f'      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" '
                 f'data-start="0" data-duration="{TOTAL}" data-track-index="2" data-track-kind="captions" '
                 f'data-width="{W}" data-height="{H}" style="z-index:60"></div>')
    auds = []
    SFX_LEN = {"whoosh.mp3": 0.57, "whoosh-cinematic.mp3": 5.5, "pop.mp3": 0.7, "click-soft.mp3": 0.36,
               "impact-bass-1.mp3": 2.1, "sparkle.mp3": 1.8, "riser.mp3": 10.0}
    lane_end = {3: -1, 4: -1}
    for k, (fname, st, vol, dur, ms) in enumerate(sfx):
        dur = dur or SFX_LEN[fname]
        extra = f' data-duration="{round(min(dur, TOTAL - st), 3)}"'
        extra += f' data-media-start="{ms}"' if ms else ""
        lane = 3 if lane_end[3] <= st else 4
        lane_end[lane] = st + dur
        auds.append(f'      <audio id="sfx-{k}" class="clip" src="assets/sfx/{fname}" data-start="{st}"{extra} data-track-index="{lane}" data-volume="{vol}"></audio>')
    return f"""<!doctype html>
<html lang="ms">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="assets/vendor/gsap.min.js"></script>
    <style>{HEAD_FONTS}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; }}
      .cam {{ position: absolute; inset: 0; transform-origin: 50% 38%; }}
      .cam video {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; object-fit: cover; }}
      #flash {{ position: absolute; inset: 0; background: #FFF6E2; opacity: 0; z-index: 40; pointer-events: none; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-fps="{FPS}"
      data-width="{W}" data-height="{H}">
{chr(10).join(vids)}
      <div id="flash"></div>
{chr(10).join(hosts)}
{chr(10).join(auds)}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
{chr(10).join(tl)}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""


def main():
    tr = json.load(open(sys.argv[1]))
    words = build_words(tr)
    files, groups = build_scenes(words)
    (PROJ / "compositions").mkdir(exist_ok=True)
    for name, (_, _, content) in files.items():
        (PROJ / "compositions" / f"{name}.html").write_text(content)
    (PROJ / "index.html").write_text(build_root(files, build_sfx()))
    # human-readable edit list + transcript
    lines = [f"# EDL — total {TOTAL:.2f}s\n", "| # | film in-out | clip | source in-out | section |", "|---|---|---|---|---|"]
    for i, s in enumerate(segs):
        lines.append(f"| {i+1} | {s['start']:.2f}–{s['start']+s['d']:.2f} | {s['clip']} | {s['a']:.2f}–{s['b']:.2f} | {s['section']} |")
    lines.append("\n## Caption groups\n")
    for g in groups:
        lines.append(f"- {g[0]['start']:.2f}s  " + " ".join(w["text"] for w in g))
    (PROJ / "EDL.md").write_text("\n".join(lines) + "\n")
    print("total", TOTAL, "groups", len(groups))


if __name__ == "__main__":
    main()
