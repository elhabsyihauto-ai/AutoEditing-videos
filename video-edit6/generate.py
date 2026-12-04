"""Proyek video-edit6 "suami muka masam" v2 (39.70 s) -- gaya Ustad Taysir terbaru: zoom in/out, pindah posisi,
kartu samping, foto kiriman pemilik sebagai latar di belakang kepala, teks neon di belakang kepala (SENYUM?/RUMAH?/BANTU?).
Jalankan: python3 generate.py  -> menulis index.html + compositions/*.html

YANG DIUBAH PER VIDEO (cari tanda  # >>> PER VIDEO):
  DUR, FIX, KEY, items (+ animasi khusus di bawahnya), hook h0, BEH, CUTS, PHOTOS, cam, cues.
YANG JANGAN DIUBAH tanpa izin pemilik: gaya caption (.cg/.bx), warna neon, VOLK, mask .bgrad.
"""
import json, html, shutil, os

P = os.path.dirname(os.path.abspath(__file__))
SFX_SRC = os.path.join(P, "..", ".claude/skills/media-use/audio/assets/sfx")
# >>> PER VIDEO
DUR = 39.70
CY, MG, LM = (41, 240, 255), (255, 79, 216), (198, 255, 61)
HEX = {CY: "#29f0ff", MG: "#ff4fd8", LM: "#c6ff3d"}


def rgba(c, a):
    return f"rgba({c[0]},{c[1]},{c[2]},{a})"


# ---------------- transkrip + koreksi ----------------
# >>> PER VIDEO
FIX = {"diluar": "di luar", "Saidah": "Sayyidah", "mesjid,": "masjid,", "diantara": "di antara",
       "tanggur": "tangga"}
w = json.load(open(f"{P}/assets/transcript.json"))
w = w if isinstance(w, list) else w["words"]
words = [(FIX.get(x["text"], x["text"]), x["start"], min(x["end"], DUR)) for x in w if x["start"] < DUR]

# >>> PER VIDEO
KEY = {"ramah": LM, "dermawan": LM, "sabar": LM, "senyum": MG, "rasulullah": CY, "terbaik": LM,
       "keluarganya": LM, "kantor": MG, "masjid": MG, "rumah": CY, "aisyah": CY, "bantu-bantu": LM,
       "gengsi": MG, "bantuin": LM, "istri": MG, "bantu": LM, "follow": MG}


def keyof(t):
    return KEY.get(t.lower()) or KEY.get(t.lower().strip(".,?!"))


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
    start = max(0.05, g[0][1] - 0.05)
    nxt = groups[gi + 1][0][1] - 0.05 if gi + 1 < len(groups) else DUR
    end = min(DUR, max(g[-1][2] + 0.15, start + 0.4), nxt)
    spans = " ".join(f'<span class="w{" kw" if keyof(t) else ""}" id="c{gi}w{wi}">{html.escape(t)}</span>' for wi, (t, s, e) in enumerate(g))
    cap_html.append(f'    <div id="cg{gi}" class="cg clip" data-start="{start:.2f}" data-duration="{end-start:.2f}" data-track-index="0"><span class="bx">{spans}</span></div>')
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
    .bx {{ display:inline-block; padding:4px 24px 10px; border-radius:24px; background:rgba(8,10,20,0.66);
      box-shadow:0 0 22px rgba(8,10,20,0.35); }}
    .w {{ display:inline-block; color:rgba(255,255,255,0.66); text-shadow:{GREY}; transform-origin:50% 80%; }}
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

# ---------------- kartu & tulisan neon (semua di atas peci: peci top >= 210 px) ----------------
SV = 'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"'
IC = {
    "chk": f'<svg {SV} width="34" height="34" stroke-width="2.4"><circle cx="12" cy="12" r="9.5"/><path d="M7.5 12.5l3 3 6-6.5"/></svg>',
    "x": f'<svg {SV} width="34" height="34" stroke-width="2.4"><circle cx="12" cy="12" r="9.5"/><path d="M8.5 8.5l7 7M15.5 8.5l-7 7"/></svg>',
    "quote": f'<svg {SV} width="46" height="46"><path d="M10 7H6.5A1.5 1.5 0 0 0 5 8.5V12h5V7zM10 12c0 3-1.5 4.5-4 5M19 7h-3.5A1.5 1.5 0 0 0 14 8.5V12h5V7zM19 12c0 3-1.5 4.5-4 5"/></svg>',
    "home": f'<svg {SV} width="46" height="46"><path d="M3.5 11.5L12 4.5l8.5 7"/><path d="M6 10v9.5h12V10"/><path d="M10 19.5v-5h4v5"/></svg>',
    "hand": f'<svg {SV} width="46" height="46"><path d="M7 11V6.5a1.5 1.5 0 0 1 3 0V11M10 10V5a1.5 1.5 0 0 1 3 0v5M13 10V6a1.5 1.5 0 0 1 3 0v6"/><path d="M16 9.5a1.5 1.5 0 0 1 3 0V14a7 7 0 0 1-7 7h-.5a6 6 0 0 1-4.6-2.2L4 15.2a1.5 1.5 0 0 1 2.3-1.9L7 14v-3"/></svg>',
    "smile": f'<svg {SV} width="46" height="46"><circle cx="12" cy="12" r="9.5"/><path d="M8 14.2c1 1.4 2.3 2.1 4 2.1s3-.7 4-2.1"/><path d="M9 9.5h.01M15 9.5h.01" stroke-width="2.8"/></svg>',
    "user": f'<svg {SV} width="46" height="46"><circle cx="12" cy="8" r="3.5"/><path d="M5 20c.8-3.6 3.6-5.5 7-5.5M17.5 14v6M14.5 17h6"/></svg>',
    "coin": f'<svg {SV} width="40" height="40"><circle cx="12" cy="12" r="9.5"/><circle cx="12" cy="12" r="6"/><path d="M12 9v6"/></svg>',
    "heart": f'<svg {SV} width="46" height="46"><path d="M12 20s-7.5-4.6-7.5-10A4.2 4.2 0 0 1 12 7.4 4.2 4.2 0 0 1 19.5 10c0 5.4-7.5 10-7.5 10z"/></svg>',
}


def card_vars(c):
    return f"--c:{HEX[c]}; --g1:{rgba(c,0.75)}; --g2:{rgba(c,0.38)}; --g3:{rgba(c,0.22)};"


# (id, start, end, kelas, warna, isi, arah masuk)
# >>> PER VIDEO
items = [
    ("k1", 3.95, 7.30, "card top chips", LM,
     f'<span class="chip" id="k1a">{IC["chk"]}Ramah</span><span class="chip" id="k1b">{IC["chk"]}Dermawan</span><span class="chip" id="k1c">{IC["chk"]}Sabar</span>', "y"),
    ("k2", 10.35, 12.40, "card side r", CY, f'{IC["quote"]}<div class="tx"><small>Padahal&hellip;</small><b>Sabda Rasulullah</b></div>', "xr"),
    ("k3", 12.50, 16.48, "card top", LM, '<div class="tx"><b>Orang TERBAIK</b><small>= paling baik pada <span id="k3k" class="hl">KELUARGA</span></small></div>', "y"),
    ("k4", 16.52, 19.30, "card top chips two", MG,
     f'<span class="chip" id="k4a">{IC["x"]}<span class="st">Kantor<i></i></span></span><span class="chip" id="k4b">{IC["x"]}<span class="st">Masjid<i></i></span></span>', "xr"),
    ("k5", 19.30, 19.95, "card top pillc", LM, f'{IC["home"]}<div class="tx"><b>Di RUMAH</b></div>', "s"),
    ("k6", 20.35, 22.50, "card side l", CY, f'{IC["quote"]}<div class="tx"><small>Sayyidah Aisyah ditanya</small><b>Nabi di rumah ngapain?</b></div>', "xl"),
    ("k7", 24.50, 27.75, "card top", LM, f'{IC["hand"]}<div class="tx"><small>Jawabnya&hellip;</small><b>Nabi bantu-bantu</b></div>', "y"),
    ("s1", 27.80, 29.80, "sign", MG, '<small>Seorang Nabi lho!</small><b><span class="st">GENGSI<i id="s1x"></i></span></b>', "s"),
    ("k8", 30.35, 33.80, "card top", MG, f'<span id="k8i">{IC["smile"]}</span><div class="tx"><small>Malam ini, coba&hellip;</small><b>Sapa istri + senyum</b></div>', "xr"),
    ("k9", 36.40, DUR, "card top follow", MG, f'{IC["user"]}<div class="tx"><b>Follow ya!</b><small>lanjut bahas rumah tangga</small></div>', "y"),
]
c_html, c_js = [], []
c_html.append(f'    <div id="h0" class="sign hook clip" style="{card_vars(CY)}" data-start="0" data-duration="3.90" data-track-index="0">'
              '<small>Ada lho, suami yang&hellip;</small><b>IDAMAN <em id="h0e">DI LUAR?</em></b><i id="h0u" class="uline"></i></div>')
c_js += [
    # judul sudah menyala di frame 0 (thumbnail), lalu kedip neon singkat
    *[f'    tl.set("#h0", {{opacity:{o}}}, {t});' for t, o in ((0.30, 0.3), (0.35, 1), (0.41, 0.45), (0.46, 1))],
    '    tl.fromTo("#h0", {scale:1.08}, {scale:1, duration:0.6, ease:"power3.out"}, 0);',
    f'    tl.to("#h0e", {{textShadow:"{kglow(MG, 1.5)}", duration:0.35, ease:"sine.inOut", yoyo:true, repeat:3}}, 0.9);',
    '    tl.fromTo("#h0u", {scaleX:0}, {scaleX:1, duration:0.35, ease:"power2.out"}, 2.40);',
    '    tl.to("#h0", {opacity:0, y:-10, duration:0.3, ease:"power2.in"}, 3.58);',
]
for cid, s, e, cls, col, inner, way in items:
    c_html.append(f'    <div id="{cid}" class="{cls} clip" style="{card_vars(col)}" data-start="{s:.2f}" data-duration="{e-s:.2f}" data-track-index="0">{inner}</div>')
    frm = {"y": "{y:18}", "xr": "{x:40}", "xl": "{x:-40}", "s": "{scale:0.85}"}[way]
    to = {"y": "{y:0", "xr": "{x:0", "xl": "{x:0", "s": "{scale:1"}[way]
    c_js.append(f'    tl.fromTo("#{cid}", {frm}, {to}, duration:0.45, ease:"power2.out"}}, {s:.2f});')
    for dt, op in ((0, 1), (0.06, 0.2), (0.11, 1), (0.18, 0.35), (0.23, 1)):
        c_js.append(f'    tl.set("#{cid}", {{opacity:{op}}}, {s+dt:.2f});')
    if cid == "k1":
        continue  # k1 jatuh dengan efek glitch (di bawah)
    if e < DUR - 0.05:
        c_js.append(f'    tl.to("#{cid}", {{opacity:0, duration:0.3, ease:"power2.in"}}, {e-0.3:.2f});')
# centang / silang menyala tepat saat kata diucapkan
for sid, t in (("k1a", 4.00), ("k1b", 4.69), ("k1c", 5.81), ("k4a", 17.56), ("k4b", 18.61)):
    c_js.append(f'    tl.fromTo("#{sid}", {{opacity:0.38}}, {{opacity:1, duration:0.2, ease:"power2.out"}}, {t:.2f});')
    c_js.append(f'    tl.fromTo("#{sid} svg", {{scale:0.6}}, {{scale:1, duration:0.3, ease:"back.out(2.5)"}}, {t:.2f});')
for sid, t in (("k4a", 17.62), ("k4b", 18.67)):
    c_js.append(f'    tl.fromTo("#{sid} .st i", {{scaleX:0}}, {{scaleX:1, duration:0.18, ease:"power2.out"}}, {t:.2f});')
    c_js.append(f'    tl.to("#{sid} .st", {{color:"rgba(255,255,255,0.45)", duration:0.2, ease:"none"}}, {t+0.1:.2f});')
# "tapi pas sampai rumah..." -> kartu pujian glitch lalu jatuh
c_js += [
    *[f'    tl.set("#k1", {{x:{x}}}, {t});' for t, x in ((6.50, 12), (6.54, -14), (6.58, 8), (6.62, -5), (6.66, 0))],
    '    tl.to("#k1", {borderColor:"#ff4fd8", boxShadow:"0 0 10px rgba(255,79,216,0.75), 0 0 30px rgba(255,79,216,0.38), inset 0 0 14px rgba(255,79,216,0.22), 0 10px 34px rgba(0,0,0,0.5)", duration:0.12, ease:"none"}, 6.50);',
    '    tl.to("#k1 svg", {color:"#ff4fd8", duration:0.12, ease:"none"}, 6.50);',
    '    tl.to("#k1", {y:70, rotation:5, opacity:0, duration:0.6, ease:"power2.in"}, 6.70);',
    # KELUARGA menyala saat diucapkan
    f'    tl.to("#k3k", {{color:"{HEX[LM]}", textShadow:"{kglow(LM)}", scale:1.12, duration:0.16, ease:"back.out(2.2)"}}, 15.59);',
    '    tl.to("#k3k", {scale:1.04, duration:0.22, ease:"power2.out"}, 15.75);',
    # GENGSI dicoret + getar
    '    tl.fromTo("#s1x", {scaleX:0}, {scaleX:1, duration:0.16, ease:"power2.out"}, 28.90);',
    *[f'    tl.set("#s1 b", {{x:{x}}}, {t});' for t, x in ((28.95, 10), (28.99, -12), (29.03, 7), (29.07, -4), (29.11, 0))],
    '    tl.to("#s1 b", {opacity:0.55, duration:0.3, ease:"power2.out"}, 29.15);',
    # senyum: ikon senyum memantul saat "senyum" diucapkan
    '    tl.fromTo("#k8i svg", {scale:1}, {scale:1.3, duration:0.18, ease:"back.out(3)", yoyo:true, repeat:1}, 33.10);',
    # FOLLOW berdenyut
    '    tl.to("#k9", {scale:1.05, duration:0.45, ease:"sine.inOut", yoyo:true, repeat:5}, 37.0);',
]

open(f"{P}/compositions/cards.html", "w").write(f"""<template>
  <style>
    #root {{ position:absolute; inset:0; }}
    .card {{ position:absolute; display:flex; align-items:center; gap:20px; color:#fff; font-family:'Inter',sans-serif;
      background:rgba(8,10,20,0.76); border:2px solid var(--c); border-radius:24px;
      box-shadow:0 0 10px var(--g1), 0 0 30px var(--g2), inset 0 0 14px var(--g3), 0 10px 34px rgba(0,0,0,0.5);
      backdrop-filter:blur(14px); -webkit-backdrop-filter:blur(14px); }}
    .card svg {{ color:var(--c); flex:none; filter:drop-shadow(0 0 6px var(--g1)); }}
    .top {{ top:96px; left:160px; width:760px; min-height:100px; padding:14px 30px; }}
    .tx {{ display:flex; flex-direction:column; gap:0px; }}
    .tx b {{ font-size:46px; font-weight:900; letter-spacing:-0.02em; line-height:1.08;
      text-shadow:0 2px 6px rgba(0,0,0,0.7), 0 0 8px var(--g1), 0 0 20px var(--g2); }}
    .tx small {{ font-size:28px; font-weight:700; color:rgba(255,255,255,0.72); line-height:1.2; }}
    .hl {{ display:inline-block; font-weight:900; color:#fff; transform-origin:50% 70%; }}
    .chips {{ justify-content:space-between; gap:12px; padding:16px 28px; }}
    .chips.two {{ justify-content:space-around; }}
    .chip {{ display:flex; align-items:center; gap:10px; font-size:38px; font-weight:900; }}
    .st {{ position:relative; display:inline-block; }}
    .st i {{ position:absolute; left:-4%; right:-4%; top:52%; height:7px; margin-top:-3px; border-radius:4px; background:#ff4fd8;
      box-shadow:0 0 8px #ff4fd8, 0 0 18px rgba(255,79,216,0.7); transform:scaleX(0); transform-origin:0 50%; }}
    .pillc {{ left:330px; width:420px; justify-content:center; }}
    .follow {{ left:220px; width:640px; }}
    .sign {{ position:absolute; top:86px; left:130px; width:820px; padding:14px 0 20px; text-align:center; font-family:'Inter',sans-serif;
      border-radius:36px; background:rgba(6,8,16,0.78); box-shadow:0 0 40px rgba(6,8,16,0.5); }}
    .sign small {{ display:block; font-size:32px; font-weight:800; color:#fff; letter-spacing:0.02em;
      text-shadow:0 2px 6px rgba(0,0,0,0.85), 0 0 8px rgba(41,240,255,0.6); }}
    .sign b {{ display:block; font-size:76px; font-weight:900; letter-spacing:0.03em; color:#fff; line-height:1.05;
      text-shadow:0 0 4px var(--c), 0 0 12px var(--c), 0 0 28px var(--g1), 0 0 52px var(--g2), 0 3px 10px rgba(0,0,0,0.6); }}
    .sign.hook b {{ font-size:64px; }}
    .sign b em {{ font-style:normal; color:#ffd6f5; text-shadow:{kglow(MG)}; }}
    .sign .st i {{ height:10px; margin-top:-5px; }}
    .uline {{ position:absolute; left:120px; right:120px; bottom:12px; height:5px; border-radius:3px; background:#c6ff3d;
      box-shadow:0 0 8px #c6ff3d, 0 0 18px rgba(198,255,61,0.6); transform-origin:0 50%; transform:scaleX(0); }}
    .sign.hook {{ top:76px; padding:10px 0 14px; }}
    .hrow {{ font-size:32px; font-weight:800; color:rgba(255,255,255,0.55); letter-spacing:0.02em; margin-top:2px;
      text-shadow:0 2px 6px rgba(0,0,0,0.85); }}
    .hrow span {{ display:inline-block; }}
    .sign:not(.hook) {{ top:76px; padding:12px 0 18px; }}
    .side {{ top:250px; width:440px; padding:20px 24px; flex-direction:column; align-items:flex-start; gap:10px; }}
    .side.r {{ top:120px; left:650px; width:400px; }}  /* kepala tinggi di video ini: kartu di atas peci */
    .side.l {{ top:96px; left:40px; }}
    .side .tx b {{ font-size:40px; }}
    .coins {{ display:flex; gap:8px; margin-left:auto; }}
    .coins svg {{ color:#ffd84a; filter:drop-shadow(0 0 6px rgba(255,216,74,0.8)); }}
    .grid {{ display:grid; grid-template-columns:1fr 1fr; gap:8px 18px; padding:16px 26px; }}
    .gi {{ display:flex; align-items:center; gap:12px; font-size:33px; font-weight:900; white-space:nowrap; transform-origin:0 50%; }}
    .gi i {{ font-style:normal; flex:none; width:44px; height:44px; border-radius:50%; border:2px solid var(--c); color:var(--c);
      display:flex; align-items:center; justify-content:center; font-size:28px; box-shadow:0 0 8px var(--g1); }}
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

# ---------------- di belakang kepala (latar neon gelap + teks raksasa, orang = cutout di atasnya) ----------------
# (id, teks, warna, mulai, selesai, top, ukuran, waktu-kata-kunci)
# >>> PER VIDEO
BEH = [("bs", "SENYUM?", MG, 7.92, 9.82, 150, 186, 9.53),
       ("br", "RUMAH?", CY, 22.60, 24.45, 190, 205, 23.19),
       ("bb", "BANTU?", LM, 33.86, 36.32, 160, 212, 35.64)]
CUTS = [("cuta", "cut-a.webm", 7.7, 2.2), ("cutb", "cut-b.webm", 22.4, 2.2), ("cutc", "cut-c.webm", 33.6, 2.8),
        ("cutp1", "cut-p1.webm", 1.85, 2.15), ("cutp2", "cut-p2.webm", 6.70, 1.05), ("cutp3", "cut-p3.webm", 14.45, 2.1),
        ("cutp4", "cut-p4.webm", 25.50, 2.35), ("cutp5", "cut-p5.webm", 28.85, 0.95), ("cutp6", "cut-p6.webm", 31.50, 2.35)]
# foto kiriman pemilik sebagai LATAR di belakang kepala-bahu (orang = cutout di depan):
# (id, file, mulai, selesai, fokus-x, fokus-y, lebar-tampil-px[, (x, y) tujuan fokus di kanvas]). Foto yang belum dikirim dilewati.
PHOTOS = [("ph1", "foto-1-dipuji.jpg", 1.95, 3.90, 0.75, 0.56, 1000, (880, 520)),      # wajah jamaah tersenyum: kanan kepala
          ("ph2", "foto-2-pulang.jpg", 6.80, 7.75, 0.62, 0.40, 1000, (860, 520)),     # pintu + lampu: kanan
          ("ph3", "foto-3-makan.jpg", 14.55, 16.45, 0.54, 0.29, 700, (230, 420)),     # 4 wajah keluarga: kiri kepala, di bawah kartu
          ("ph4", "foto-4-sandal.jpg", 25.60, 27.75, 0.45, 0.38, 900, (880, 450)),    # tangan menjahit sandal: kanan
          ("ph5", "foto-5-cuci-piring.jpg", 28.95, 29.75, 0.55, 0.36, 800, (880, 470)),  # tangan cuci + piring: kanan
          ("ph6", "foto-6-teh.jpg", 31.60, 33.75, 0.80, 0.52, 700, (920, 620))]       # wajah istri kanan, cangkir di atas peci
PHOTOS = [p for p in PHOTOS if os.path.exists(f"{P}/assets/{p[1]}")]
PH_AT = (250, 520)   # titik di kanvas tempat fokus foto ditaruh (kiri kepala, di bawah kartu atas)
# rentang foto berurutan (foto berikutnya mulai sebelum foto ini selesai = satu rangkaian)
PH_SPANS = []
for ph in PHOTOS:  # (kosong bila belum ada foto)
    if PH_SPANS and ph[2] < PH_SPANS[-1][1]:
        PH_SPANS[-1][1] = ph[3]
    else:
        PH_SPANS.append([ph[2], ph[3]])


def tglow(c, k=1.0):
    return f"0 0 {4*k:.0f}px {rgba(c,1)}, 0 0 {14*k:.0f}px {rgba(c,0.9)}, 0 0 {34*k:.0f}px {rgba(c,0.65)}, 0 0 {70*k:.0f}px {rgba(c,0.4)}"


b_html, b_js, b_css = [], [], []
for n, (bid, txt, col, s, e, top, size, kt) in enumerate(BEH):
    pale = {MG: "#ffe3f8", CY: "#e9fdff", LM: "#f3ffd0"}[col]
    b_css.append(f"    #{bid} {{ top:{top}px; font-size:{size}px; color:{pale}; text-shadow:{tglow(col)}; }}")
    b_html.append(f'    <div id="g{bid}" class="bgrad clip" data-start="{s-0.02:.2f}" data-duration="{e-s+0.02:.2f}" data-track-index="0"><i style="top:760px"></i><i style="top:1010px"></i><i style="top:1260px"></i><i style="top:1510px"></i></div>')
    b_html.append(f'    <div id="{bid}" class="big clip" data-start="{s:.2f}" data-duration="{e-s:.2f}" data-track-index="{n+1}">{txt}</div>')
    b_js += [
        f'    tl.fromTo("#g{bid}", {{opacity:0}}, {{opacity:1, duration:0.18, ease:"power2.out"}}, {s-0.02:.2f});',
        *[f'    tl.set("#{bid}", {{opacity:{o}}}, {s+dt:.2f});' for dt, o in ((0.04, 1), (0.10, 0.25), (0.15, 1), (0.21, 0.4), (0.26, 1))],
        f'    tl.fromTo("#{bid}", {{scale:1.25, y:-20}}, {{scale:1, y:0, duration:0.5, ease:"power3.out"}}, {s+0.04:.2f});',
        f'    tl.to("#{bid}", {{textShadow:"{tglow(col, 1.6)}", scale:1.04, duration:0.3, ease:"sine.inOut", yoyo:true, repeat:1}}, {max(kt, s+0.56):.2f});',
        f'    tl.to(["#{bid}", "#g{bid}"], {{opacity:0, duration:0.25, ease:"power2.in"}}, {e-0.26:.2f});',
    ]

open(f"{P}/compositions/behind.html", "w").write(f"""<template>
  <style>
    #root {{ position:absolute; inset:0; }}
    .bgrad {{ position:absolute; left:-320px; top:-320px; width:1720px; height:2560px; opacity:0;
      background:radial-gradient(circle at 62% 30%, rgba(255,79,216,0.55), rgba(255,79,216,0) 42%),
                 radial-gradient(circle at 25% 70%, rgba(41,240,255,0.45), rgba(41,240,255,0) 45%),
                 linear-gradient(165deg, #0a0524 0%, #2a0a52 55%, #06223f 100%);
      /* hanya kepala-bahu: memudar ke video asli (y 600-930 di kanvas) agar badan/tangan/meja selalu dari video asli */
      -webkit-mask-image:linear-gradient(to bottom, #000 920px, transparent 1250px); mask-image:linear-gradient(to bottom, #000 920px, transparent 1250px); }}
    .bgrad i {{ position:absolute; left:0; right:0; height:3px; background:rgba(255,255,255,0.10); }}
    .big {{ position:absolute; left:0; right:0; text-align:center; font-family:'Inter',sans-serif; font-weight:900; opacity:0;
      line-height:0.92; letter-spacing:0.02em; }}
{chr(10).join(b_css)}
  </style>
  <div id="root" data-composition-id="behind" data-width="1080" data-height="1920">
{chr(10).join(b_html)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{chr(10).join(b_js)}
    window.__timelines["behind"] = tl;
  </script>
</template>
""")

# ---------------- kamera (titik tumpu dekat peci -> kepala tidak naik saat zoom; maks 1.10) ----------------
# >>> PER VIDEO
# (waktu, durasi, scale, x, ease) -- x = pindah posisi (|x| <= (scale-1)*540 agar tepi tidak hitam)
cam = [
    (0.0, 3.9, 1.06, 0, "sine.inOut"),        # hook: zoom-in pelan
    (3.95, 0.5, 1.0, 0, "power2.inOut"),
    (6.50, 0.25, 1.10, 0, "power2.out"),      # "tapi pas sampai rumah": hentak masuk
    (6.80, 0.3, 1.0, 0, "power2.out"),        # lalu zoom-out cepat
    (7.92, 1.85, 1.05, 0, "sine.inOut"),      # SENYUM?
    (10.30, 0.05, 1.0, 0, "none"),
    (10.35, 0.5, 1.25, -130, "power2.inOut"), # pindah posisi: ustad ke kiri, kartu kanan
    (12.40, 0.4, 1.0, 0, "power2.inOut"),
    (12.80, 3.6, 1.08, 0, "sine.inOut"),      # orang terbaik... keluarganya: zoom-in pelan
    (16.52, 0.25, 1.12, 0, "power2.out"),     # "Ukurannya": hentak masuk
    (17.10, 0.25, 1.0, 0, "power2.out"),      # "bukan": zoom-out cepat
    (18.60, 1.1, 1.06, 0, "sine.inOut"),
    (19.85, 0.05, 1.0, 0, "none"),
    (20.35, 0.5, 1.25, 130, "power2.inOut"),  # pindah posisi: ustad ke kanan, kartu kiri
    (22.45, 0.12, 1.0, 0, "power2.inOut"),
    (22.60, 1.85, 1.05, 0, "sine.inOut"),     # RUMAH?
    (24.50, 0.5, 1.0, 0, "power2.inOut"),
    (25.60, 2.1, 1.08, 0, "sine.inOut"),      # bantu-bantu
    (27.80, 0.3, 1.0, 0, "power2.inOut"),
    (30.35, 3.4, 1.08, 0, "sine.inOut"),      # sapa istri
    (33.86, 0.4, 1.0, 0, "power2.inOut"),
    (34.30, 2.0, 1.05, 0, "sine.inOut"),
    (36.40, 0.5, 1.0, 0, "power2.inOut"),
    (36.90, 2.8, 1.10, 0, "sine.inOut"),      # penutup
]
cam_js = "\n".join(f'      tl.to("#cam", {{scale:{s}, x:{x}, duration:{d}, ease:"{e}"}}, {t});' for t, d, s, x, e in cam)
cam_js += "\n" + "\n".join(f'      tl.set("#cam", {{x:{x}}}, {t});' for t, x in ((28.92, 9), (28.96, -8), (29.00, 5), (29.04, 0)))

# ---------------- SFX (pustaka bawaan skill), pelan ----------------
PEAK = {"impact-bass-1": 0.073, "pop": 0.119, "click-soft": 0.072, "whoosh": 0.162, "whoosh-short": 0.162, "glitch-3": 0.455,
        "glitch-1": 0.82, "ping": 0.323, "chime": 0.416, "sparkle": 0.025}
VOL = {"pop": 0.6, "click-soft": 0.8, "whoosh": 0.24, "whoosh-short": 0.32, "glitch-3": 1.2,
       "glitch-1": 0.25, "ping": 0.85, "chime": 0.6, "sparkle": 0.12, "impact-bass-1": 0.05}
VOLK = 0.4  # SFX jauh di bawah dialog
VOL = {k: round(v * VOLK, 3) for k, v in VOL.items()}
LEN = {"impact-bass-1": 1.3, "glitch-3": 0.9, "glitch-1": 1.4, "chime": 1.6, "ping": 1.0, "sparkle": 1.2, "pop": 0.72,
       "click-soft": 0.37, "whoosh": 0.57, "whoosh-short": 0.57}
# >>> PER VIDEO
cues = [
    ("whoosh", 1.95), ("click-soft", 2.40), ("whoosh-short", 3.95), ("pop", 4.00), ("click-soft", 4.69), ("pop", 5.81),
    ("glitch-1", 6.50), ("glitch-3", 7.95), ("ping", 9.53),
    ("whoosh", 10.35), ("click-soft", 12.50), ("whoosh-short", 14.55), ("chime", 15.59),
    ("whoosh-short", 16.52), ("glitch-3", 17.62), ("glitch-3", 18.67), ("pop", 19.60),
    ("whoosh", 20.35), ("glitch-3", 22.62), ("impact-bass-1", 23.19),
    ("whoosh-short", 24.50), ("sparkle", 25.58),
    ("whoosh-short", 27.80), ("glitch-1", 28.92),
    ("whoosh", 30.35), ("whoosh-short", 31.60), ("pop", 33.10),
    ("glitch-3", 33.88), ("chime", 35.64),
    ("click-soft", 36.40), ("ping", 37.00),
]
os.makedirs(f"{P}/assets/sfx", exist_ok=True)
for f in set(c[0] for c in cues) | {"glitch-3"}:
    shutil.copy(f"{SFX_SRC}/{f}.mp3", f"{P}/assets/sfx/{f}.mp3")
shutil.copy(f"{SFX_SRC}/CREDITS.md", f"{P}/assets/sfx/CREDITS.md")

aud, lanes = [], []


def place(s, e):
    for i, last in enumerate(lanes):
        if last <= s:
            lanes[i] = e; return i
    lanes.append(e); return len(lanes) - 1


events = [(round(max(0, t - PEAK[fx]), 3), LEN.get(fx, 0.7), fx, f"sfx{n}", "") for n, (fx, t) in enumerate(cues)]
events.append((0.0, 0.7, "glitch-3", "sfxh0", ' data-media-start="0.1"'))  # dengung neon judul
for s, d, fx, aid, extra in sorted(events):
    d = min(d, DUR - s)
    lane = place(s, s + d)
    aud.append(f'      <audio id="{aid}" class="clip" src="assets/sfx/{fx}.mp3" data-start="{s:.3f}" data-duration="{d:.2f}" data-track-index="{3+lane}" data-volume="{VOL[fx]}"{extra}></audio>')

ph_html, ph_js, ph_css = [], [], []
from PIL import Image
for n, (pid, f, s, e, fx, fy, w, *at) in enumerate(PHOTOS):
    PW, PHH = Image.open(f"{P}/assets/{f}").size
    h = round(w * PHH / PW)
    ax, ay = at[0] if at else PH_AT
    l, t = 320 + ax - fx * w, 320 + ay - fy * h
    ph_css.append(f"    #{pid} .sh {{ left:{l:.0f}px; top:{t:.0f}px; width:{w}px; height:{h}px; transform-origin:{fx*100:.0f}% {fy*100:.0f}%; }}")
    ph_html.append(f'    <div id="{pid}" class="ph clip" data-start="{s:.2f}" data-duration="{e-s:.2f}" data-track-index="{n}">'
                   f'<img class="bl" src="assets/{f}" alt=""><img class="sh" src="assets/{f}" alt=""><i class="tn"></i></div>')
    ph_js.append(f'    tl.fromTo("#{pid}", {{opacity:0}}, {{opacity:1, duration:0.25, ease:"power2.out"}}, {s:.2f});')
    ph_js.append(f'    tl.fromTo("#{pid} .sh", {{scale:1.10, x:{-20 if n % 2 else 20}}}, {{scale:1.0, x:0, duration:{e-s:.2f}, ease:"sine.out"}}, {s:.2f});')
    if n == len(PHOTOS) - 1 or PHOTOS[n + 1][2] >= e:
        ph_js.append(f'    tl.to("#{pid}", {{opacity:0, duration:0.2, ease:"power2.in"}}, {e-0.2:.2f});')
open(f"{P}/compositions/broll.html", "w").write(f"""<template>
  <style>
    #root {{ position:absolute; inset:0; }}
    /* sama seperti .bgrad: hanya kepala-bahu, memudar ke video asli (mask 920->1250 = kanvas 600->930) */
    .ph {{ position:absolute; left:-320px; top:-320px; width:1720px; height:2560px; overflow:hidden; opacity:0; background:#0a0524;
      -webkit-mask-image:linear-gradient(to bottom, #000 920px, transparent 1250px); mask-image:linear-gradient(to bottom, #000 920px, transparent 1250px); }}
    .ph .bl {{ position:absolute; inset:0; width:100%; height:100%; object-fit:cover; filter:blur(26px) brightness(0.55) saturate(1.1); transform:scale(1.1); }}
    /* foto tajam dengan tepi lembut di keempat sisi -> menyatu dengan latar foto yang sama yang diburamkan */
    .ph .sh {{ position:absolute;
      -webkit-mask-image:linear-gradient(to right, transparent, #000 16%, #000 84%, transparent), linear-gradient(to bottom, transparent, #000 12%, #000 88%, transparent);
      -webkit-mask-composite:source-in; mask-image:linear-gradient(to right, transparent, #000 16%, #000 84%, transparent), linear-gradient(to bottom, transparent, #000 12%, #000 88%, transparent);
      mask-composite:intersect; }}
    .ph .tn {{ position:absolute; inset:0; background:linear-gradient(to bottom, rgba(6,4,20,0.45) 0px, rgba(6,4,20,0) 700px); }}
{chr(10).join(ph_css)}
  </style>
  <div id="root" data-composition-id="broll" data-width="1080" data-height="1920">
{chr(10).join(ph_html)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{chr(10).join(ph_js)}
    window.__timelines["broll"] = tl;
  </script>
</template>
""")
cut_html = "\n".join(f'          <video id="{cid}" class="clip" src="assets/{src}" data-start="{s}" data-duration="{d}" data-track-index="2" data-layout-allow-occlusion muted playsinline></video>' for cid, src, s, d in CUTS)
cut_js = "\n".join(f'      tl.set("#cutwrap", {{ opacity: {o} }}, {t});' for t, o in sorted([(b[3], 1) for b in BEH] + [(b[4], 0) for b in BEH] + [(a, 1) for a, _ in PH_SPANS] + [(b, 0) for _, b in PH_SPANS]))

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
      #cutwrap video {{ position:absolute; left:0; top:0; width:1080px; height:1920px; object-fit:cover; }}
      #brollh {{ position:absolute; inset:0; z-index:2; }}
      #cardsh {{ position:absolute; inset:0; z-index:2; }}
      #caps {{ position:absolute; inset:0; z-index:3; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
      <div id="cam">
        <video id="vid" class="clip" src="assets/source.mp4" data-start="0" data-duration="{DUR}" data-track-index="0" data-has-audio="true" data-fade-out="0.3" playsinline></video>
        <div id="brollh" data-composition-id="broll" data-composition-src="compositions/broll.html" data-start="0" data-duration="{DUR}" data-track-index="3" data-track-kind="graphics" data-width="1080" data-height="1920"></div>
        <div id="behind" data-composition-id="behind" data-composition-src="compositions/behind.html" data-start="0" data-duration="{DUR}" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920"></div>
        <div id="cutwrap">
{cut_html}
        </div>
      </div>
      <div id="cardsh" data-composition-id="cards" data-composition-src="compositions/cards.html" data-start="0" data-duration="{DUR}" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920"></div>
      <div id="caps" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{DUR}" data-track-index="2" data-track-kind="captions" data-width="1080" data-height="1920"></div>
{chr(10).join(aud)}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      tl.set("#cam", {{ transformOrigin: "50% 17%", scale: 1.0, x: 0 }}, 0);
{cut_js}
{cam_js}
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
""")
print(len(groups), "grup caption;", len(items) + 1, "kartu/tulisan;", len(events), "SFX di", len(lanes), "lajur")
print(" / ".join(" ".join(t for t, _, _ in g) for g in groups))
