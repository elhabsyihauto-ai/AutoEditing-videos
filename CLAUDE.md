# AutoEditing-videos — catatan proyek

Bahasa kerja dengan pemilik: **Bahasa Indonesia** (pemilik awam teknis: jelaskan sederhana, beri analogi).
Proyek ini mengedit video vertikal 9:16 (TikTok/Reels) dengan skill HyperFrames di `.claude/skills/`.

## Status
- Skill terpasang: hyperframes, hyperframes-cli, hyperframes-registry, media-use, reverse-any-video, style-sampling (dari heygen-com/hyperframes @ dff5300).
- Proyek aktif: `video-edit2/` (video "penjelasan karakter sheet", 39 s). Dihasilkan oleh `video-edit2/generate.py` dari `assets/transcript.json`; ubah skrip lalu `check` + `render`.
  - Fitur sudah jadi: caption kata-per-kata dengan neon, kartu neon, zoom/geser kamera, SFX, hook visual 0–6 s (MANCUNG→PESEK), teks neon di belakang karakter (KARAKTERSHEET, FLOW) + latar gradien neon via background removal.
  - Hasil render disimpan di `hasil/` (tidak di-commit). Video, render, dan potongan `.webm` masuk `.gitignore` (video pribadi pemilik).
- `video-edit/` = proyek pertama (subtitle + kartu sederhana).
- `video-edit4/` = video "suami muka masam" (39.7 s, ustad podcast, latar putih). Dihasilkan `video-edit4/generate.py`; hasil `hasil/suami muka masam.mp4`.
  - Teks di belakang kepala: SENYUM? / RUMAH? / BANTU? (cutout `assets/cut-{a,b,c}.webm` dari potongan 7.7/22.4/33.6 s).
  - Latar putih + baju putih: subtitle diberi pil gelap semi-transparan (`.bx`) agar terbaca; teks neon di belakang kepala selalu pakai latar gradien gelap.
  - Kepala tinggi (peci top 210–360 px): kartu top 96 px, kamera `transformOrigin 50% 17%` (titik tumpu dekat peci) supaya zoom tidak menaikkan kepala.
  - Ada dip-to-black bawaan di 9.8–10.3 / 19.8–20.3 / 29.8–30.3 s: jangan taruh efek di belakang kepala melewati dip.
- `video-edit5/` = video "beban nafkah" v2 (40.08 s; pemilik mengirim versi baru dengan penutup "nafkah bukan beban, itu ibadah" + tulisan biru "Follow akun ini" bawaan). Hasil `hasil/beban nafkah.mp4`. Zoom in/out + pindah posisi + kartu samping; teks belakang kepala PAHALA! / KELUARGA / IKHLAS.
  - 4 foto selipan kiriman pemilik (`assets/foto-*.jpg`, komposisi `broll.html`): tiap foto ±1–1.3 s tepat di kata benda (jalan Allah / budak / orang miskin / keluarga), zoom pelan; ustad muncul lagi di "satu buat…" dan berpindah posisi di balik foto.
  - Bila video sudah punya ajakan follow bawaan, ganti kartu Follow dengan kartu penutup isi pesan (BEBAN dicoret → IBADAH).
- `video-edit3/` = transkrip video "nafkah keluarga" (belum diedit; pemilik memilih video lain).

## Gaya edit "Ustad Taysir" (TERKUNCI)
Untuk setiap video baru pakai skill **`gaya-ustad-taysir`** (gaya edit "Ustad Taysir"; pemilik akan menambah gaya lain dengan nama sendiri, bagian-bagiannya boleh saling diadopsi) (`.claude/skills/gaya-ustad-taysir/`): alur kerja, aturan gaya, template `generate.py`, dan skrip `prepare.sh` / `cutouts.sh` / `check_render.py`. Pemilik menyetujui gaya ini ("sudah sangat bagus") — jangan ubah gaya tanpa diminta.

## Preferensi & koreksi dari pemilik (WAJIB diikuti di edit berikutnya)
1. **B-roll hanya dari kiriman pemilik** (foto/klip buatan Google Flow; pola di `video-edit5`); selebihnya kartu/teks neon animasi. Musik latar sudah ada di video: **jangan tambah musik**, hanya SFX.
2. **Hook visual wajib ada di 0–5 detik** (judul neon sejak frame 0 + gerak/efek). Awal yang "hampa" tidak diterima.
3. **Perubahan visual minimal tiap 3 detik**; jangan pakai jenis perubahan yang sama >2× berturut-turut.
4. **Subtitle**: kata-per-kata, maks 3–5 kata, kata kunci berwarna + membesar (pop); posisi **rendah** (bottom ≈ 640 px dari bawah di kanvas 1920; sengaja sedikit melewati batas aman TikTok, atas permintaan pemilik). Naikkan hanya saat gambar bawaan video muncul di dada (≈11–16.6 s).
5. **Kartu & teks di atas kepala harus tinggi**: jangan menyentuh kepala/rambut (kartu top ≈ 226 px). Zoom akhir dibatasi (≤1.12) supaya kepala tidak naik menabrak kartu.
6. **SFX harus pelan**: dialog harus tetap jelas. Target ≥ 10 dB di bawah suara dialog pada tiap momen SFX (ukur dengan selisih RMS render vs video asli). Faktor `VOLK = 0.4` di `generate.py`.
7. Neon: maksimal 2–3 warna (cyan, magenta, lime); kartu gelap semi-transparan dengan tepi menyala; glow tipis agar teks tajam di layar HP.
8. Jaga wajah utuh di frame; semua gerakan memakai easing.
9. Logo CapCut di ujung video **dipotong** (video dipendekkan ke 39.05 s).
10. Istilah: tulis **Karaktersheet** (satu kata), **Flow**, **Prompt lengkapnya**; whisper sering salah ("Charactershit", "Proplengkapnya") — koreksi otomatis di `generate.py`.
11. Nama file hasil yang dipilih pemilik: `penjelasan karakter sheet.mp4`.
12. **Efek favorit pemilik: teks neon besar di belakang kepala karakter** (karakter tetap utuh di depan, via background removal). Pakai di 2–3 kata kunci tiap video; tulisan harus terbaca sekitar 60–70% (jangan lebih dari ±40% tertutup kepala), posisikan di atas kepala/bahu dan ukur dari snapshot.
14. **Efek di belakang kepala: badan tidak boleh hilang.** Background removal sering gagal di bagian bawah (lengan, meja, baju putih). Latar neon gelap hanya di kepala–bahu dan memudar ke video asli (mask `.bgrad` di `generate.py`), sehingga badan/tangan/mic/meja selalu dari video asli. Selalu cek snapshot bagian bawah frame.
13. Alur kerja: transkrip → tabel rencana per 3 detik → **tunggu persetujuan** → edit → render → periksa frame (tiap ~3 s) + ukur audio → kirim file.

## Catatan teknis (sesi cloud ini)
- Jalankan CLI: `node .claude/skills/hyperframes/scripts/plugin-cli.mjs <perintah>` di folder proyek, dengan env
  `NODE_USE_ENV_PROXY=1 NODE_EXTRA_CA_CERTS=/root/.ccr/ca-bundle.crt NODE_NO_WARNINGS=1`.
- Transkripsi: `transcribe <video> --model small --language id`. Perlu host `huggingface.co` dan CDN-nya diizinkan (sudah di environment `autoediting-videos`).
- Background removal: `ONNXRUNTIME_NODE_INSTALL_CUDA=skip` wajib saat memasang `onnxruntime-node` (jika tidak, pemasang mengunduh versi GPU yang 404). ±2 fps di CPU; proses hanya potongan yang dipakai. Potong dulu dengan ffmpeg (`-g 30`), lalu `remove-background ... --quality best`.
- Video sumber punya keyframe jarang → enkode ulang `-g 30` sebelum dipakai. Ada kilatan hitam bawaan di 10.0/20.0/30.0 s (bukan bug).
- SFX dari pustaka bawaan `media-use/audio/assets/sfx` (Pixabay, bebas pakai). Panduan skill melarang nada sintetis.
- Kontras "WAJAH KONSISTEN" 2.98:1 dan peringatan `outside_safe_zone` untuk elemen atas/bawah itu disengaja.
- Lingkungan Claude Code ini tidak menyimpan instalasi antar-sesi: ulangi pemasangan `onnxruntime-node` bila perlu.

## AutoKlip (proyek terpisah: editor penyambung klip untuk Gemini Canvas)
- Arah produk (diputuskan pemilik 4 Des 2026): AutoKlip = editor otomatis **1 video mentah → video hasil edit profesional** (orang bicara/podcast/video Flow); menyambung beberapa klip = fitur tambahan.
- Alur kerja seperti Sugi: temuan diberi nomor **AK** (AK1, AK2, …), dijelaskan + diusulkan, dikerjakan setelah pemilik bilang "kerjakan". Selesai: AK1, AK3, AK4, AK6 (AK2 bukan bug). Terbuka: AK5 (aplikasi Gemini memblokir semua cara simpan: unduh, share, tab baru, menu Download video; v3 "Coba cara simpan lain" (unduh data-URL, unduh target _blank, tab baru) juga GAGAL di aplikasi Gemini; tersisa uji lewat Chrome: gemini.google.com atau tautan bagikan Canvas dibuka di Chrome).
- `autoklip/tahap1-uji-mesin.html` = Tahap 1 (uji mesin, 1–4 video → MP4), versi v3. Satu file HTML.
- Hasil di HP pemilik (Android 16, aplikasi Gemini, WebView Chrome 158): Cara A lolos (2×41 dtk HEVC → MP4 H.264/AAC 80,8 dtk dalam 24–27 dtk, selisih durasi 0,000). Cara B: perekam MP4 avc1 didukung; v2 gagal di klip 2 karena aturan sentuhan (diperbaiki v3, AK4).
- Cara uji seperti Sugi: Canvas hanya diberi `autoklip/pemanggil-tahap1.html` (±50 baris) yang mengambil aplikasi dari `raw.githubusercontent.com/elhabsyihauto-ai/AutoEditing-videos/ccr-6e478e83-vie11q/...` (repo publik) dan menjalankan script lewat `textContent` (tanpa `document.write`). Perbaikan cukup di-push; Canvas tidak perlu dibuat ulang (cache raw GitHub ±5 menit). AutoKlip tidak memanggil AI, jadi pemanggil tidak perlu penanda AI.
- Cara A: WebCodecs + Mediabunny 1.66.5 (MPL-2.0, dari CDN jsDelivr `+esm`); AAC cadangan `@mediabunny/aac-encoder` bila HP tidak punya AAC bawaan. Cara B (cadangan otomatis): canvas + MediaRecorder.
- Diuji di Chromium headless: 3 klip (720p + 1080p/44,1 kHz mono) → MP4 H.264/AAC 25,003 dtk (target 25,000), sambungan tanpa frame hitam, audio sinkron. Belum diuji di HP/Gemini Canvas.
