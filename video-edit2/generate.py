"""Generator proyek video-edit2: caption neon kata-per-kata, kartu neon, gerak kamera, SFX."""
import json, html, shutil, os  # noqa

P = os.path.dirname(os.path.abspath(__file__))
SFX_SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".claude/skills/media-use/audio/assets/sfx")
BT_TOP, BT_SIZE, BF_TOP, BF_SIZE = 222, 118, 232, 300
DUR = 39.05  # logo CapCut mulai 39.067
HI = (11.0, 16.6)
HOOK = (1.25, 3.95)  # caption diganti animasi MANCUNG -> PESEK  # gambar karaktersheet bawaan video di dada: caption dinaikkan

CY, MG, LM = (41, 240, 255), (255, 79, 216), (198, 255, 61)
HEX = {CY: "#29f0ff", MG: "#ff4fd8", LM: "#c6ff3d"}

def rgba(c, a):
    return f"rgba({c[0]},{c[1]},{c[2]},{a})"

# ---------------- transkrip + koreksi ----------------
w = json.load(open(f"{P}/assets/transcript.json"))
w = w if isinstance(w, list) else w["words"]
words = []
for x in w:
    t, s, e = x["text"], x["start"], x["end"]
    if t.startswith("Charactershit"):
        t = t.replace("Charactershit", "Karaktersheet")
    elif t == "Proplengkapnya":
        m = (s + e) / 2
        words += [("Prompt", s, m), ("lengkapnya", m, e)]
        continue
    elif t.lower().startswith("flow"):
        t = t.replace("flow", "Flow")
    elif t == "ujang":
        t = "Ujang"
    elif t == "KTPnya":
        t = "KTP-nya"
    if s >= DUR:
        continue
    words.append((t, s, min(e, DUR)))

KEY = {"pesek": MG, "obatnya": CY, "karaktersheet": LM, "ktp-nya": MG, "depan": CY, "samping": CY,
       "bajunya": CY, "gampang": LM, "jelas": CY, "terang": CY, "flow": CY, "selesai": LM,
       "setiap": LM, "scene": LM, "komentar": MG, "follow": MG}
def keyof(t):
    return KEY.get(t.lower().strip(".,?!"))

groups, cur = [], []
for i, (t, s, e) in enumerate(words):
    if cur and len(" ".join([c[0] for c in cur] + [t])) > 16:
        groups.append(cur); cur = []
    cur.append((t, s, e))
    gap = (words[i + 1][1] - e) if i + 1 < len(words) else 9
    if len(cur) >= 4 or (t[-1] in ".?!") or (t[-1] == "," and len(cur) >= 2) or gap >= 0.3:
        groups.append(cur); cur = []
if cur:
    groups.append(cur)

GREY = "0 2px 8px rgba(0,0,0,0.9), 0 0 0px rgba(41,240,255,0), 0 0 0px rgba(41,240,255,0), 0 0 0px rgba(41,240,255,0)"
LIVE = "0 2px 6px rgba(0,0,0,0.85), 0 0 6px rgba(41,240,255,0.5), 0 0 14px rgba(41,240,255,0.28), 0 0 0px rgba(41,240,255,0)"
def kglow(c, k=1.0):
    return f"0 2px 6px rgba(0,0,0,0.85), 0 0 {6*k:.0f}px {rgba(c,0.95)}, 0 0 {16*k:.0f}px {rgba(c,0.7)}, 0 0 {32*k:.0f}px {rgba(c,0.42)}"

cap_html, cap_js = [], []
for gi, g in enumerate(groups):
    start = max(0.1, g[0][1] - 0.05)
    nxt = groups[gi + 1][0][1] - 0.05 if gi + 1 < len(groups) else DUR
    end = min(DUR, max(g[-1][2] + 0.15, start + 0.4), nxt)
    if HOOK[0] <= start < HOOK[1]:
        continue
    if start < HOOK[0]:
        end = min(end, HOOK[0])
    hi = " hi" if HI[0] <= start <= HI[1] else ""
    spans = " ".join(f'<span class="w{" kw" if keyof(t) else ""}" id="c{gi}w{wi}">{html.escape(t)}</span>' for wi, (t, s, e) in enumerate(g))
    cap_html.append(f'    <div id="cg{gi}" class="cg{hi} clip" data-start="{start:.2f}" data-duration="{end-start:.2f}" data-track-index="0">{spans}</div>')
    fi, fo = min(0.18, (end - start) * 0.3), min(0.1, (end - start) * 0.2)
    cap_js.append(f'    tl.fromTo("#cg{gi}", {{opacity:0, y:16, scale:0.96}}, {{opacity:1, y:0, scale:1, duration:{fi:.2f}, ease:"power2.out"}}, {start:.2f});')
    for wi, (t, s, e) in enumerate(g):
        at = max(s, start)
        k = keyof(t)
        sel = f"#c{gi}w{wi}"
        if k:
            cap_js.append(f'    tl.to("{sel}", {{color:"{HEX[k]}", scale:1.12, textShadow:"{kglow(k)}", duration:0.14, ease:"back.out(2.2)"}}, {at:.2f});')
            cap_js.append(f'    tl.to("{sel}", {{scale:1.05, duration:0.22, ease:"power2.out"}}, {at+0.14:.2f});')
            if end - at > 0.9:
                cap_js.append(f'    tl.to("{sel}", {{textShadow:"{kglow(k, 1.45)}", duration:0.32, ease:"sine.inOut", yoyo:true, repeat:1}}, {at+0.3:.2f});')
        else:
            cap_js.append(f'    tl.to("{sel}", {{color:"#ffffff", textShadow:"{LIVE}", duration:0.08, ease:"none"}}, {at:.2f});')
    cap_js.append(f'    tl.to("#cg{gi}", {{opacity:0, duration:{fo:.2f}, ease:"power2.in"}}, {end-fo:.2f});')

open(f"{P}/compositions/captions.html", "w").write(f"""<template>
  <style>
    #root {{ position:absolute; inset:0; }}
    .cg {{ position:absolute; left:110px; right:192px; bottom:640px; text-align:center; overflow:visible;
      font-family:'Inter',sans-serif; font-weight:900; font-size:62px; line-height:1.16; letter-spacing:-0.015em; }}
    .cg.hi {{ bottom:850px; }}
    .w {{ display:inline-block; color:rgba(255,255,255,0.62); text-shadow:{GREY}; transform-origin:50% 80%; }}
    .kw {{ margin:0 0.2em; }}
  </style>
  <div id="root" data-composition-id="captions" data-width="1080" data-height="1920">
{chr(10).join(cap_html)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{chr(10).join(cap_js)}
    window.__timelines["captions"] = tl;
  </script>
</template>
""")

# ---------------- kartu & tulisan neon ----------------
SV = 'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"'
IC = {
    "id": f'<svg {SV} width="46" height="46"><rect x="2.5" y="5" width="19" height="14" rx="2.5"/><circle cx="8.5" cy="11" r="2.2"/><path d="M5.5 16c.6-1.6 1.7-2.4 3-2.4s2.4.8 3 2.4M14.5 10h4M14.5 13.5h3"/></svg>',
    "chat": f'<svg {SV} width="46" height="46"><path d="M4 5.5h16v10H10l-4.5 3.5v-3.5H4z"/><path d="M8 9.5h8M8 12.5h5"/></svg>',
    "user": f'<svg {SV} width="46" height="46"><circle cx="12" cy="8" r="3.5"/><path d="M5 20c.8-3.6 3.6-5.5 7-5.5M17.5 14v6M14.5 17h6"/></svg>',
    "pill": f'<svg {SV} width="46" height="46"><g transform="rotate(-35 12 12)"><rect x="3" y="8" width="18" height="8" rx="4"/><path d="M12 8.6v6.8"/></g></svg>',
    "chk": f'<svg {SV} width="34" height="34" stroke-width="2.4"><circle cx="12" cy="12" r="9.5"/><path d="M7.5 12.5l3 3 6-6.5"/></svg>',
}
def card_vars(c):
    return f"--c:{HEX[c]}; --g1:{rgba(c,0.75)}; --g2:{rgba(c,0.38)}; --g3:{rgba(c,0.22)};"

# (id, start, end, kelas, warna, isi, arah masuk)
items = [
    ("h2", 4.1, 6.15, "card top pillc", LM, f'{IC["pill"]}<div class="tx"><b>Ada obatnya!</b></div>', "y"),
    ("k2", 9.95, 11.25, "card side left", MG, '<div class="tx"><small>Karaktersheet =</small><b>KTP-nya karakter</b></div>', "xl"),
    ("k3", 13.3, 16.6, "card top chips", CY, f'<span class="chip" id="k3a">{IC["chk"]}Depan</span><span class="chip" id="k3b">{IC["chk"]}Samping</span><span class="chip" id="k3c">{IC["chk"]}Baju</span>', "y"),
    ("s1", 16.7, 19.9, "sign", LM, '<small>AI tahu persis</small><b>WAJAH KONSISTEN</b>', "s"),
    ("k4", 21.45, 25.3, "card top", CY, '<div class="num">1</div><div class="tx"><b>Foto wajah jelas</b><small>terang, tanpa filter</small></div>', "y"),
    ("k5", 27.5, 29.95, "card side right list", LM, f'<div class="row" id="k5a">{IC["chk"]}<span>Masukin ke Flow</span></div><div class="row" id="k5b">{IC["chk"]}<span>Minta karaktersheet</span></div>', "xr"),
    ("k6", 33.85, 36.1, "card top", MG, f'{IC["chat"]}<div class="tx"><b>Prompt lengkap</b><small>ada di komentar</small></div>', "y"),
    ("k7", 36.25, DUR, "card top", MG, f'{IC["user"]}<div class="tx"><b>Follow dulu</b><small>biar gak kelewatan tips</small></div>', "y"),
]
c_html, c_js = [], []
SPLIT = "-8px 0 0 rgba(41,240,255,0.9), 8px 0 0 rgba(255,79,216,0.9), 0 0 16px rgba(255,79,216,0.7), 0 0 32px rgba(255,79,216,0.4)"
c_html += [
    f'    <div id="h0" class="sign hook clip" style="{card_vars(MG)}" data-start="0" data-duration="3.90" data-track-index="0"><b class="mid">WAJAH AI <em>BERUBAH?!</em></b></div>',
    '    <div id="hm" class="morph clip" data-start="1.25" data-duration="2.67" data-track-index="1"><small id="hml">Hidung Ujang</small><div class="mrow">'
    '<div class="mwrap"><span id="hm1" class="mw cy">MANCUNG<i id="hstrike" class="strike"></i></span></div>'
    '<div class="mwrap"><span id="hm2" class="mw mg">PESEK?!</span></div></div></div>',
    '    <div id="hf" class="flash clip" data-start="2.15" data-duration="0.40" data-track-index="2"></div>',
]
c_js += [
    # judul sudah menyala di frame 0 (thumbnail), lalu kedip neon singkat
    *[f'    tl.set("#h0", {{opacity:{o}}}, {t});' for t, o in ((0.35, 0.3), (0.40, 1), (0.46, 0.45), (0.50, 1))],
    '    tl.to("#h0 b", {opacity:0.84, duration:0.4, ease:"sine.inOut", yoyo:true, repeat:3}, 1.0);',
    '    tl.to("#h0", {opacity:0, y:-10, duration:0.3, ease:"power2.in"}, 3.58);',
    '    tl.fromTo("#hml", {opacity:0, y:10}, {opacity:1, y:0, duration:0.2, ease:"power2.out"}, 1.25);',
    '    tl.fromTo("#hm1", {opacity:0, scale:0.7}, {opacity:1, scale:1, duration:0.22, ease:"back.out(2.4)"}, 1.30);',
    '    tl.fromTo("#hstrike", {scaleX:0}, {scaleX:1, duration:0.14, ease:"power2.out"}, 2.04);',
    *[f'    tl.set("#hm1", {{x:{x}}}, {t});' for t, x in ((2.12, 10), (2.15, -12), (2.18, 6))],
    '    tl.set("#hm1", {opacity:0}, 2.20);',
    '    tl.fromTo("#hm2", {opacity:0, scale:1.5}, {opacity:1, scale:1, duration:0.24, ease:"back.out(1.8)"}, 2.20);',
    f'    tl.fromTo("#hm2", {{textShadow:"{SPLIT}"}}, {{textShadow:"{kglow(MG)}", duration:0.35, ease:"power2.out"}}, 2.20);',
    *[f'    tl.set("#hm2", {{x:{x}}}, {t});' for t, x in ((2.46, -8), (2.50, 6), (2.54, 0))],
    f'    tl.to("#hm2", {{textShadow:"{kglow(MG, 1.45)}", duration:0.35, ease:"sine.inOut", yoyo:true, repeat:1}}, 2.9);',
    '    tl.to("#hm", {opacity:0, duration:0.2, ease:"power2.in"}, 3.72);',
    '    tl.fromTo("#hf", {opacity:0}, {opacity:0.24, duration:0.06, ease:"none"}, 2.18);',
    '    tl.to("#hf", {opacity:0, duration:0.25, ease:"power2.out"}, 2.24);',
]
for cid, s, e, cls, col, inner, way in items:
    c_html.append(f'    <div id="{cid}" class="{cls} clip" style="{card_vars(col)}" data-start="{s:.2f}" data-duration="{e-s:.2f}" data-track-index="0">{inner}</div>')
    frm = {"y": "{y:18}", "xr": "{x:40}", "xl": "{x:-40}", "s": "{scale:0.9}"}[way]
    to = {"y": "{y:0", "xr": "{x:0", "xl": "{x:0", "s": "{scale:1"}[way]
    c_js.append(f'    tl.fromTo("#{cid}", {frm}, {to}, duration:0.45, ease:"power2.out"}}, {s:.2f});')
    # nyala neon: flicker 2-3 kali lalu stabil
    for dt, op in ((0, 1), (0.06, 0.2), (0.11, 1), (0.18, 0.35), (0.23, 1)):
        c_js.append(f'    tl.set("#{cid}", {{opacity:{op}}}, {s+dt:.2f});')
    if e < DUR - 0.05:
        c_js.append(f'    tl.to("#{cid}", {{opacity:0, duration:0.3, ease:"power2.in"}}, {e-0.3:.2f});')
# centang muncul tepat saat kata diucapkan
for sid, t in (("k3a", 13.94), ("k3b", 14.67), ("k3c", 15.85), ("k5a", 27.6), ("k5b", 29.24)):
    c_js.append(f'    tl.fromTo("#{sid}", {{opacity:0.38}}, {{opacity:1, duration:0.2, ease:"power2.out"}}, {t:.2f});')
    c_js.append(f'    tl.fromTo("#{sid} svg", {{scale:0.6}}, {{scale:1, duration:0.3, ease:"back.out(2.5)"}}, {t:.2f});')
# denyut pelan pada tulisan neon besar
for sid, s in (("s1", 16.7),):
    c_js.append(f'    tl.to("#{sid} b", {{opacity:0.82, duration:0.45, ease:"sine.inOut", yoyo:true, repeat:1}}, {s+0.6:.2f});')

open(f"{P}/compositions/cards.html", "w").write(f"""<template>
  <style>
    #root {{ position:absolute; inset:0; }}
    .card {{ position:absolute; display:flex; align-items:center; gap:20px; color:#fff; font-family:'Inter',sans-serif;
      background:rgba(8,10,20,0.74); border:2px solid var(--c); border-radius:24px;
      box-shadow:0 0 10px var(--g1), 0 0 30px var(--g2), inset 0 0 14px var(--g3), 0 10px 34px rgba(0,0,0,0.5);
      backdrop-filter:blur(14px); -webkit-backdrop-filter:blur(14px); }}
    .card svg {{ color:var(--c); flex:none; filter:drop-shadow(0 0 6px var(--g1)); }}
    .top {{ top:226px; left:200px; width:680px; min-height:112px; padding:20px 32px; }}
    .side {{ top:520px; width:310px; padding:22px 24px; flex-direction:column; align-items:flex-start; gap:12px; }}
    .right {{ left:574px; }}
    .left {{ left:128px; width:360px; }}
    .tx {{ display:flex; flex-direction:column; gap:2px; }}
    .tx b {{ font-size:46px; font-weight:900; letter-spacing:-0.02em; line-height:1.08;
      text-shadow:0 2px 6px rgba(0,0,0,0.7), 0 0 8px var(--g1), 0 0 20px var(--g2); }}
    .side .tx b {{ font-size:44px; }}
    .tx small {{ font-size:29px; font-weight:700; color:rgba(255,255,255,0.68); line-height:1.15; }}
    .num {{ flex:none; width:62px; height:62px; border-radius:50%; border:2px solid var(--c); color:var(--c); font-weight:900; font-size:36px;
      display:flex; align-items:center; justify-content:center; box-shadow:0 0 10px var(--g1), inset 0 0 8px var(--g2); }}
    .chips {{ justify-content:space-between; gap:12px; padding:18px 26px; }}
    .chip {{ display:flex; align-items:center; gap:10px; font-size:38px; font-weight:900; }}
    .list .row {{ display:flex; align-items:center; gap:12px; font-size:30px; font-weight:900; line-height:1.15; }}
    .sign {{ position:absolute; top:250px; left:120px; width:768px; padding:22px 0 30px; text-align:center; font-family:'Inter',sans-serif;
      border-radius:40px; background:rgba(6,8,16,0.78); box-shadow:0 0 40px rgba(6,8,16,0.5); }}
    .sign small {{ display:block; font-size:34px; font-weight:800; color:#fff; letter-spacing:0.02em;
      text-shadow:0 2px 6px rgba(0,0,0,0.85), 0 0 8px rgba(41,240,255,0.6); }}
    .sign b {{ display:block; font-size:72px; font-weight:900; letter-spacing:0.02em; color:#fff; line-height:1.05;
      text-shadow:0 0 4px var(--c), 0 0 12px var(--c), 0 0 28px var(--g1), 0 0 52px var(--g2), 0 3px 10px rgba(0,0,0,0.6); }}
    .sign b.big {{ font-size:132px; letter-spacing:0.08em; }}
    .sign.hook {{ top:236px; padding:12px 0 14px; }}
    .sign b.mid {{ font-size:60px; }}
    .sign b em {{ font-style:normal; color:#ffb8ee; }}
    .pillc {{ left:300px; width:480px; justify-content:center; }}
    .morph {{ position:absolute; left:110px; right:192px; bottom:640px; text-align:center; font-family:'Inter',sans-serif; overflow:visible; }}
    .morph small {{ display:block; font-size:40px; font-weight:800; color:#fff; text-shadow:0 2px 8px rgba(0,0,0,0.9); margin-bottom:2px; }}
    .mrow {{ position:relative; height:116px; }}
    .mwrap {{ position:absolute; left:0; right:0; top:0; text-align:center; }}
    .mw {{ display:inline-block; position:relative; font-size:100px; font-weight:900; line-height:1.1; letter-spacing:0.03em; }}
    .mw.cy {{ color:#e9fdff; text-shadow:{kglow(CY)}; }}
    .mw.mg {{ color:#ffe3f8; opacity:0; text-shadow:{kglow(MG)}; }}
    .strike {{ position:absolute; left:-4%; right:-4%; top:50%; height:10px; margin-top:-5px; border-radius:5px; background:#ff4fd8;
      box-shadow:0 0 10px #ff4fd8, 0 0 24px rgba(255,79,216,0.7); transform-origin:0 50%; }}
    .flash {{ position:absolute; inset:0; opacity:0; background:radial-gradient(circle at 50% 58%, rgba(255,79,216,0.6), rgba(255,79,216,0) 70%); }}
  </style>
  <div id="root" data-composition-id="cards" data-width="1080" data-height="1920">
{chr(10).join(c_html)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{chr(10).join(c_js)}
    window.__timelines["cards"] = tl;
  </script>
</template>
""")

# ---------------- di belakang karakter (teks raksasa + latar neon) ----------------
def tglow(c, k=1.0):
    return f"0 0 {4*k:.0f}px {rgba(c,1)}, 0 0 {14*k:.0f}px {rgba(c,0.9)}, 0 0 {34*k:.0f}px {rgba(c,0.65)}, 0 0 {70*k:.0f}px {rgba(c,0.4)}"
flick = lambda sel, t: "\n".join(f'    tl.set("{sel}", {{opacity:{o}}}, {t+dt:.2f});' for dt, o in ((0, 1), (0.06, 0.25), (0.11, 1), (0.17, 0.4), (0.22, 1)))
open(f"{P}/compositions/behind.html", "w").write(f"""<template>
  <style>
    #root {{ position:absolute; inset:0; }}
    #bgrad {{ position:absolute; left:-320px; top:-320px; width:1720px; height:2560px; opacity:0;
      background:radial-gradient(circle at 62% 38%, rgba(255,79,216,0.55), rgba(255,79,216,0) 42%),
                 radial-gradient(circle at 25% 70%, rgba(41,240,255,0.45), rgba(41,240,255,0) 45%),
                 linear-gradient(165deg, #0a0524 0%, #2a0a52 55%, #06223f 100%); }}
    #bgrad i {{ position:absolute; left:0; right:0; height:3px; background:rgba(255,255,255,0.10); }}
    .big {{ position:absolute; left:0; right:0; text-align:center; font-family:'Inter',sans-serif; font-weight:900; opacity:0; line-height:0.92; }}
    #bt {{ top:{BT_TOP}px; font-size:{BT_SIZE}px; letter-spacing:0.01em; color:#f3ffd0; text-shadow:{tglow(LM)}; }}
    #bf {{ top:{BF_TOP}px; font-size:{BF_SIZE}px; letter-spacing:0.04em; color:#e9fdff; text-shadow:{tglow(CY)}; }}
  </style>
  <div id="root" data-composition-id="behind" data-width="1080" data-height="1920">
    <div id="bgrad" class="clip" data-start="9.5" data-duration="1.95" data-track-index="0"><i style="top:760px"></i><i style="top:1010px"></i><i style="top:1260px"></i><i style="top:1510px"></i></div>
    <div id="bt" class="big clip" data-start="6.3" data-duration="3.2" data-track-index="1">KARAKTER<br>SHEET</div>
    <div id="bf" class="big clip" data-start="25.45" data-duration="1.95" data-track-index="2">FLOW</div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{flick("#bt", 6.3)}
    tl.fromTo("#bt", {{scale:1.22, y:-26}}, {{scale:1, y:0, duration:0.5, ease:"power3.out"}}, 6.3);
    tl.to("#bt", {{textShadow:"{tglow(LM, 1.5)}", duration:0.5, ease:"sine.inOut", yoyo:true, repeat:2}}, 6.9);
    tl.to("#bt", {{opacity:0, duration:0.3, ease:"power2.in"}}, 9.2);
    tl.to("#bgrad", {{opacity:1, duration:0.22, ease:"power2.out"}}, 9.5);
    tl.to("#bgrad", {{opacity:0, duration:0.3, ease:"power2.in"}}, 11.15);
{flick("#bf", 25.45)}
    tl.fromTo("#bf", {{scale:1.3}}, {{scale:1, duration:0.45, ease:"power3.out"}}, 25.45);
    tl.to("#bf", {{textShadow:"{tglow(CY, 1.5)}", duration:0.4, ease:"sine.inOut", yoyo:true, repeat:1}}, 26.0);
    tl.to("#bf", {{opacity:0, duration:0.25, ease:"power2.in"}}, 27.15);
    window.__timelines["behind"] = tl;
  </script>
</template>
""")

# ---------------- kamera: zoom & geser ----------------
cam = [  # (waktu, durasi, scale, x, ease)
    (0.0, 1.2, 1.03, None, "power2.out"),
    (1.2, 2.6, 1.08, None, "sine.inOut"),
    (3.95, 0.9, 1.15, 0, "power2.inOut"),
    (5.9, 0.6, 1.0, 0, "power2.inOut"),
    (9.55, 0.55, 1.4, 170, "power2.inOut"),
    (10.95, 0.5, 1.0, 0, "power2.inOut"),
    (16.7, 2.4, 1.06, 0, "sine.inOut"),
    (19.25, 0.6, 1.0, 0, "power2.inOut"),
    (21.5, 3.6, 1.1, 0, "sine.inOut"),
    (25.3, 0.5, 1.0, 0, "power2.inOut"),
    (27.25, 0.6, 1.45, -220, "power2.inOut"),
    (29.95, 0.6, 1.0, 0, "power2.inOut"),
    (30.6, 3.0, 1.12, 0, "sine.inOut"),
    (33.65, 0.6, 1.0, 0, "power2.inOut"),
    (36.2, 2.6, 1.12, 0, "sine.inOut"),
]
cam_js = "\n".join(f'      tl.to("#cam", {{scale:{s},{"" if x is None else f" x:{x},"} duration:{d}, ease:"{e}"}}, {t});' for t, d, s, x, e in cam)
cam_js += "\n" + "\n".join(f'      tl.set("#cam", {{x:{x}}}, {t});' for t, x in ((2.20, 10), (2.24, -9), (2.28, 6), (2.32, 0)))

# ---------------- SFX (pustaka bawaan skill) ----------------
PEAK = {"impact-bass-1": 0.073, "pop": 0.119, "click-soft": 0.072, "whoosh": 0.162, "whoosh-short": 0.162, "glitch-3": 0.455,
        "glitch-1": 0.82, "ping": 0.323, "chime": 0.416, "sparkle": 0.025}
VOL = {"pop": 0.6, "click-soft": 0.8, "whoosh": 0.36, "whoosh-short": 0.32, "glitch-3": 1.5,
       "glitch-1": 0.25, "ping": 0.85, "chime": 0.6, "sparkle": 0.35, "riser": 0.3, "impact-bass-1": 0.11}
VOLK = 0.4  # SFX harus jauh di bawah dialog (koreksi: dialog sempat kurang jelas)
VOL = {k: round(v * VOLK, 3) for k, v in VOL.items()}
LEN = {"impact-bass-1": 1.3, "glitch-3": 0.9, "glitch-1": 1.4, "chime": 1.6, "ping": 1.0, "sparkle": 1.2, "pop": 0.72, "click-soft": 0.37, "whoosh": 0.57, "whoosh-short": 0.57}
cues = [  # (efek, waktu visual)
    ("pop", 1.30), ("impact-bass-1", 2.20), ("glitch-1", 2.20), ("sparkle", 4.12), ("whoosh-short", 4.0), ("glitch-3", 6.4), ("ping", 6.4),
    ("whoosh", 9.65), ("glitch-3", 9.97), ("whoosh-short", 11.0), ("glitch-3", 13.3),
    ("pop", 13.94), ("click-soft", 14.67), ("pop", 15.85), ("sparkle", 16.72),
    ("whoosh-short", 19.25), ("pop", 20.52), ("glitch-3", 21.5), ("glitch-1", 25.5),
    ("whoosh", 27.25), ("glitch-3", 27.55), ("chime", 29.24), ("whoosh-short", 29.95),
    ("pop", 31.91), ("glitch-3", 33.9), ("glitch-3", 36.3), ("ping", 36.2),
]
os.makedirs(f"{P}/assets/sfx", exist_ok=True)
for f in set(c[0] for c in cues) | {"riser"}:
    shutil.copy(f"{SFX_SRC}/{f}.mp3", f"{P}/assets/sfx/{f}.mp3")
shutil.copy(f"{SFX_SRC}/CREDITS.md", f"{P}/assets/sfx/CREDITS.md")

aud, lanes = [], []  # lanes: waktu selesai terakhir per lajur
def place(s, e):
    for i, last in enumerate(lanes):
        if last <= s:
            lanes[i] = e; return i
    lanes.append(e); return len(lanes) - 1
events = []
for n, (fx, t) in enumerate(cues):
    s = round(t - PEAK[fx], 3)
    d = LEN.get(fx, 0.7)
    events.append((s, d, fx, f"sfx{n}", ""))
# riser halus: bagian naik dari file (detik 1.0-3.3), puncaknya jatuh di "Selesai."
events.append((0.0, 0.7, "glitch-3", "sfxh0", ' data-media-start="0.1"'))  # dengung neon judul, puncak ~0.35 s
events.append((27.24, 2.3, "riser", "sfxriser", ' data-media-start="1.0" data-fade-out="0.25"'))
for s, d, fx, aid, extra in sorted(events):
    d = min(d, DUR - s)
    lane = place(s, s + d)
    aud.append(f'      <audio id="{aid}" class="clip" src="assets/sfx/{fx}.mp3" data-start="{s:.3f}" data-duration="{d:.2f}" data-track-index="{3+lane}" data-volume="{VOL[fx]}"{extra}></audio>')

open(f"{P}/index.html", "w").write(f"""<!doctype html>
<html lang="id">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ margin:0; width:1080px; height:1920px; overflow:hidden; background:#000; }}
      #root {{ position:relative; width:1080px; height:1920px; overflow:hidden; }}
      #cam {{ position:absolute; left:0; top:0; width:1080px; height:1920px; z-index:1; }}
      #vid {{ position:absolute; left:0; top:0; width:1080px; height:1920px; object-fit:cover; z-index:1; }}
      #behind {{ position:absolute; inset:0; z-index:2; }}
      #cutwrap {{ position:absolute; inset:0; z-index:3; opacity:0; }}
      #cuta, #cutb {{ position:absolute; left:0; top:0; width:1080px; height:1920px; object-fit:cover; }}
      #cardsh {{ position:absolute; inset:0; z-index:2; }}
      #caps {{ position:absolute; inset:0; z-index:3; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
      <div id="cam">
        <video id="vid" class="clip" src="assets/video.mp4" data-start="0" data-duration="{DUR}" data-track-index="0" data-has-audio="true" data-fade-out="0.3" playsinline></video>
        <div id="behind" data-composition-id="behind" data-composition-src="compositions/behind.html" data-start="0" data-duration="{DUR}" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920"></div>
        <div id="cutwrap">
          <video id="cuta" class="clip" src="assets/cut-a.webm" data-start="6.0" data-duration="5.5" data-track-index="2" data-layout-allow-occlusion muted playsinline></video>
          <video id="cutb" class="clip" src="assets/cut-b.webm" data-start="25.3" data-duration="2.2" data-track-index="2" data-layout-allow-occlusion muted playsinline></video>
        </div>
      </div>
      <div id="cardsh" data-composition-id="cards" data-composition-src="compositions/cards.html" data-start="0" data-duration="{DUR}" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920"></div>
      <div id="caps" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{DUR}" data-track-index="2" data-track-kind="captions" data-width="1080" data-height="1920"></div>
{chr(10).join(aud)}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      tl.set("#cam", {{ transformOrigin: "50% 35%", scale: 1.1, x: 0 }}, 0);
      tl.set("#cutwrap", {{ opacity: 1 }}, 6.25);
      tl.set("#cutwrap", {{ opacity: 0 }}, 11.5);
      tl.set("#cutwrap", {{ opacity: 1 }}, 25.4);
      tl.set("#cutwrap", {{ opacity: 0 }}, 27.5);
{cam_js}
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
""")
print(len(groups), "grup caption;", len(items), "kartu/tulisan;", len(events), "SFX di", len(lanes), "lajur")
print(" / ".join(" ".join(t for t, _, _ in g) for g in groups))
