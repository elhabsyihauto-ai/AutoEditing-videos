---
name: gaya-ustad-taysir
description: Gaya edit "Ustad Taysir" - gaya edit terkunci milik pemilik repo untuk video talking-head/podcast vertikal 9:16 (TikTok/Reels, konten dakwah/rumah tangga) - caption neon kata-per-kata, kartu neon gelap, teks neon raksasa di belakang kepala, zoom kamera, SFX pelan, foto selipan hanya dari kiriman pemilik, tanpa musik tambahan. Pakai setiap kali pemilik mengirim video lalu minta "edit", "editkan", "edit video ini", "pakai gaya biasa", atau menyebut "gaya ustad taysir" / gaya neon. Dibangun di atas HyperFrames.
---

# Gaya edit "Ustad Taysir" (terkunci)

Gaya ini **sudah disetujui pemilik** ("sudah sangat bagus"). Ikuti persis; jangan ganti gaya, warna, atau tata letak
kecuali pemilik minta. Bahasa kerja: **Bahasa Indonesia**, sederhana, pemilik awam teknis.

Contoh hasil acuan: `video-edit4/` (video "suami muka masam") — `generate.py` di sana = template di `template/generate.py`.
Muat juga skill `hyperframes` (kontrak render) sebelum mengubah komposisi.

## Alur kerja (WAJIB urut)

1. **Siapkan** (dari akar repo; `SCRATCH` = folder scratchpad sesi):
   `SCRATCH=<scratchpad> bash .claude/skills/gaya-ustad-taysir/scripts/prepare.sh <video> video-editN`
   Mencetak: kata + waktu, waktu dip/transisi, posisi peci per 0,5 s, dan lembar frame per detik (lihat gambarnya).
   Commit transkrip (video tidak ikut: `.gitignore`).
2. **Tabel rencana per ±3 detik** (Detik | Ucapan | Visual | SFX) + transkrip terkoreksi + nama file hasil.
   Usulkan 3 kata untuk teks di belakang kepala. **Tunggu persetujuan pemilik** sebelum mengedit.
3. **Cutout** untuk 3 momen teks-di-belakang-kepala (di background, ~1 menit per 2 detik):
   `cd video-editN && bash ../.claude/skills/gaya-ustad-taysir/scripts/cutouts.sh a:<mulai>:<durasi> b:... c:...`
4. **Isi `generate.py`** di bagian bertanda `# >>> PER VIDEO`, lalu `python3 generate.py` dan
   `node ../.claude/skills/hyperframes/scripts/plugin-cli.mjs check` (env: `NODE_USE_ENV_PROXY=1 NODE_EXTRA_CA_CERTS=/root/.ccr/ca-bundle.crt NODE_NO_WARNINGS=1`).
5. **Snapshot** (`snapshot --at ...` tiap ~3 s + tiap momen efek) dan lihat semua gambarnya. Cek terutama: kartu tidak
   menyentuh peci, teks belakang kepala terbaca, **badan/tangan/mic/meja utuh** di momen cutout, subtitle terbaca.
6. **Render**: `render -o "../hasil/<nama>.mp4" --quality delivery --skill=hyperframes` (background).
7. **Periksa**: `python3 ../.claude/skills/gaya-ustad-taysir/scripts/check_render.py "../hasil/<nama>.mp4" <scratch>/render.png`
   — semua SFX ≥ 10 dB di bawah dialog (impact-bass mudah terlalu keras: turunkan VOL-nya); lihat lembar frame. Gagal → perbaiki, render ulang.
8. Kirim file ke pemilik, commit + push proyek, catat status di `CLAUDE.md` akar.

## Aturan gaya (sudah dikunci di template)

- **Tanpa musik tambahan** (musik sudah di video); B-roll hanya dari klip kiriman pemilik (lihat Footage selipan). Hanya SFX dari `media-use/audio/assets/sfx`, `VOLK = 0.4`.
- **Hook 0–4 s**: judul neon (kartu `sign hook`) tampil sejak frame 0, kedip neon, kata kunci magenta berdenyut,
  garis bawah lime; kamera push-in pelan.
- **Perubahan visual ≤ 3 s**, jenis perubahan tidak sama > 2× berturut-turut (kartu, centang/silang, coret, glitch, zoom, teks belakang kepala).
- **Caption**: kata-per-kata, 3–5 kata, `bottom: 640px`, kata kunci berwarna + pop (`KEY`), dalam pil gelap
  semi-transparan `.bx` (wajib: baju/latar putih membuat teks putih tak terbaca).
- **Neon**: hanya cyan `#29f0ff`, magenta `#ff4fd8`, lime `#c6ff3d`; kartu gelap `rgba(8,10,20,.76)` + tepi menyala; Inter 900.
- **Kartu di atas kepala, tidak menyentuh peci/rambut.** Ukur peci dari `prepare.sh`: kartu top 96 px bila peci ≥ 210 px;
  bila kepala lebih rendah (peci ≥ 350) boleh turun sampai ~226 px. Sisakan ≥ 30 px.
- **Kamera** (disetujui pemilik di "beban nafkah", contoh `video-edit5/generate.py`): selalu dengan easing,
  `transformOrigin` setinggi peci (mis. `50% 17%`) supaya kepala tidak naik ke kartu. Pakai variasi:
  zoom-in pelan (1.06–1.15) untuk momen menegangkan, **hentak masuk lalu zoom-out cepat** di kata yang dibantah,
  dan **pindah posisi**: scale 1.25 + geser x ±130 (syarat |x| ≤ (scale−1)×540 agar tepi tidak hitam), ustad ke
  kiri/kanan lalu kartu `card side r/l` di sisi kosong. Ukur dari snapshot: kartu samping tidak boleh menyentuh peci.
  Reset ke 1.0 tepat di dip bawaan. Getar x kecil untuk momen glitch (jangan bertabrakan dengan tween kamera).
- **Foto/footage selipan (B-roll)**: hanya dari kiriman pemilik (pemilik memilih **foto** buatan Google Flow; beri
  prompt foto 9:16 dalam satu kotak). **Foto tampil sebagai LATAR di belakang kepala–bahu, bukan layar penuh**
  (koreksi pemilik: lebih elegan) — persis seperti latar ungu efek belakang kepala: ustad tetap di depan (cutout satu
  potongan untuk seluruh rentang foto), latar foto memudar ke video asli di bawah bahu (mask 920→1250 px), badan/mic/meja
  dari video asli. Pola di `video-edit5` (`PHOTOS` + `PH_AT` + `compositions/broll.html` di dalam `#cam`):
  tiap foto punya **titik fokus** (bagian yang ditonjolkan: tangan, benda, wajah keluarga) yang ditaruh di ruang kosong
  samping kepala (mis. kiri kepala, di bawah kartu atas) dengan tepi lembut; sisa latar = foto yang sama diburamkan & digelapkan.
  Foto berganti berurutan (crossfade 0,25 s) tepat di kata bendanya, zoom pelan 1.10→1.0; kamera hanya zoom-in pelan
  (jangan pindah posisi mendadak karena ustad terlihat). Cek snapshot: subjek foto terbaca, tidak tertutup kepala. SFX whoosh pelan per foto.
- **Ajakan follow bawaan video**: bila video sudah punya teks follow sendiri, jangan tambah kartu Follow; pakai kartu
  penutup yang merangkum pesan (mis. BEBAN dicoret → IBADAH).
- **Teks neon di belakang kepala (efek favorit)**: 2–3 kata per video, huruf besar + `?` bila pertanyaan, ukuran
  ~185–215 px (jangan terpotong tepi), ditutup kepala ≤ 40%. Latar gradien gelap `.bgrad` **hanya kepala–bahu**,
  memudar ke video asli (mask 920→1250 px) — badan/tangan/meja selalu dari video asli (cutout sering gagal di bawah).
  Jangan melewati dip/transisi bawaan video.
- **Teks belakang kepala & kartu tidak tampil bersamaan.** Caption tetap tampil.
- **Koreksi istilah** di `FIX` (whisper: "diluar"→"di luar", "mesjid"→"masjid", "Saidah"→"Sayyidah", "rumah tanggur"→"rumah tangga", dll.).
- Logo CapCut di akhir (bila ada) dipotong dengan memperpendek `DUR`. Fade/dip bawaan video dibiarkan.
- Nama file hasil = judul video yang disetujui pemilik, di `hasil/` (tidak di-commit).

## Pola kartu yang tersedia di template

`card top` (ikon + judul + sub), `card top chips` (3 label dengan centang menyala per kata), `chips two` + `.st`
(silang + coret: "bukan ini, bukan itu"), `pillc` (label pendek), `sign` (kata besar dicoret + getar), `follow`
(ajakan follow berdenyut di akhir), `card side r/l` (kartu samping saat pindah posisi), `grid` (daftar bernomor 2×2 menyala per kata), `coins` (ikon muncul berputar), kartu jatuh-glitch (`k1`: pujian runtuh saat kalimat berbalik), kata menyala di dalam kartu (`.hl`).
Ikon SVG di `IC` (chk, x, quote, home, hand, smile, user) — tambah ikon garis sederhana bila perlu; jangan emoji.
