# Generator Video Slide Gambar — catatan proyek untuk Claude Code

## Tentang pengguna
- Pemilik proyek awam soal pemrograman. Jelaskan dengan bahasa sederhana, langkah demi langkah, dalam Bahasa Indonesia.
- Ia menguji di HP Android lewat Gemini Canvas.

## Apa produknya
Generator di Gemini Canvas yang membuat video dari gambar kartun diam yang berganti, lengkap dengan narasi/dialog, suara AI, dan subtitle, lalu bisa diunduh sebagai MP4.
Produk publik (akan dijual), berdiri sendiri. Nama produk belum ditentukan (sementara: "Generator Slide").

## Aturan wajib
- Hasil akhir: satu file HTML yang bisa ditempel ke Gemini Canvas.
- Kode ditulis dari nol. Jangan membuka atau meniru kode aplikasi lain (termasuk "Auto Motion").
- Gambar dibuat langsung dengan AI Gemini di dalam Canvas (bukan Google Flow).
- Nama gaya gambar berupa deskripsi. DILARANG memakai nama studio/merek (Disney, Pixar, Ghibli, dll.) sebagai nama gaya maupun di dalam prompt.
- Remotion tidak dipakai. Pustaka open source boleh, cek dan cantumkan lisensinya.
- Video pengguna dirender di HP, tidak diunggah ke server.

## Fitur yang sudah disepakati
1. Gaya dua tingkat: gaya visual 2D atau 3D, lalu gaya gambar (±7 per jenis, dengan gambar contoh).
   - 2D: anime, motion graphic datar, scrapbook, buku cerita anak (cat air), komik, ilustrasi flat, kapur/papan tulis.
   - 3D: animasi film keluarga, clay, miniatur, low-poly, boneka kain, semi-realistis sinematik, papercraft.
   - Satu video satu gaya; variasi lewat sudut kamera (lebar, dekat, detail); tombol "Acak gaya".
2. Gambar pertama = cover profesional ala thumbnail. Ada pilihan karakter dan gaya bahasa dialog.
3. Pengguna hanya memilih durasi (dan rasio). Generator menyusun naskah sesuai durasi (±2–2,5 kata/detik), memecah per ketukan, dan menentukan jumlah gambar (±durasi ÷ 3,2).
   - Tiap gambar tampil 2,5–4 detik, berganti di jeda ucapan. Kalimat > 4 detik dipecah ke 2 gambar.
   - Satu gambar boleh dipakai untuk 2 tampilan (lebar + potongan dekat) agar hemat kuota dan tokoh konsisten.
4. Kontrol isi:
   - Titik cek 1 "Papan cerita" (sebelum gambar dibuat): kartu per adegan berisi narasi, deskripsi gambar, sudut kamera, perkiraan durasi; bisa ubah/hapus/tambah/geser/pecah/gabung; penghitung durasi langsung + peringatan > 4 detik.
   - Titik cek 2 "Cek gambar" (sebelum render): buat ulang satu gambar saja, ubah deskripsi lalu buat ulang, ganti dengan gambar sendiri, perbaiki subtitle.
   - Draf tersimpan otomatis. Ada "mode cepat" tanpa cek.
5. Gabung jadi video: suara AI per adegan, durasi adegan mengikuti suara, gerak halus pada gambar (zoom/geser pelan), transisi lembut, render MP4, pratinjau, tombol "Unduh ke HP", keterangan letak file.
6. Pilihan teks subtitle: sama dengan narasi (bawaan), kata kunci saja, tulis sendiri per adegan, atau tanpa subtitle. Adegan dialog: nama tokoh boleh ditampilkan/disembunyikan. Subtitle bisa diperbaiki sebelum render.
7. Batas berdasarkan DURASI, bukan jumlah gambar. Render ditulis bertahap (tidak ditumpuk di memori) agar video panjang aman.

## TAHAP 1: uji mesin — ✅ LOLOS (5 Des 2026, v1.8)
Tujuan: membuktikan bagian paling berisiko jalan di Gemini Canvas di HP. Belum perlu tampilan cantik.

Satu layar polos:
1. Tombol "Buat 3 gambar contoh" memakai AI gambar Gemini (satu gaya, satu tokoh sederhana). Cadangan: unggah 3 gambar dari Galeri.
2. Tiga kolom teks narasi pendek (satu per gambar).
3. Tombol "Buat suara" memakai suara AI Gemini per adegan. Tampilkan durasi tiap suara.
4. Tombol "Render" → MP4 9:16 720p: gambar berganti sesuai durasi suara, zoom pelan, subtitle sederhana dari teks narasi.
5. Pratinjau + tombol unduh.
6. Kotak log berisi pesan teknis (pendekatan yang dipakai, error, langkah yang gagal).

Pertanyaan yang harus dijawab Tahap 1 (laporkan di log):
- Apakah AI gambar Gemini bisa dipanggil dari dalam Canvas?
- Apakah suara AI (text-to-speech) Gemini bisa dipanggil dari dalam Canvas, dan apakah suaranya bisa dimasukkan ke dalam file video? Bila tidak, coba cadangan dan catat hasilnya.
- Pendekatan render mana yang jalan: WebCodecs + muxer MP4 (cek lisensi dan apakah pustaka dari CDN bisa dimuat), atau cadangan <canvas> + MediaRecorder.

Ukuran berhasil:
- Video 3 adegan selesai dirender di HP Android kelas menengah.
- MP4 bisa diputar di Galeri dan diunggah ke TikTok.
- Suara dan subtitle selaras dengan gambar; tidak ada jeda hitam.

Setelah lolos: uji durasi 1, 3, dan 5 menit, lalu bangun Papan cerita dan tampilan lengkap.

## Cara distribusi (pola pemanggil, seperti Sugi)
- Kode aplikasi: `generator-slide/generator-slide.html` di repo publik `elhabsyihauto-ai/AutoEditing-videos`. Jangan diubah nama/jalurnya (pemanggil bergantung padanya).
- Yang ditempel ke Gemini Canvas hanya `generator-slide/pemanggil.html`: ia mengambil aplikasi dari raw.githubusercontent.com (cadangan jsDelivr), lalu menjalankan skrip lewat `textContent` (tanpa `document.write`).
- Pemanggil WAJIB memuat penanda AI (`var apiKey = ""` + alamat generativelanguage.googleapis.com); tanpa itu Canvas menolak AI (403). Aplikasi memakai `var apiKey = window.apiKey || ""` (jangan `const apiKey`, bentrok dengan pemanggil).
- Pemanggil sekarang menunjuk cabang `ccr-9599f8c6-4gzy7y` (konstanta `CABANG`). Pindah ke `main` hanya setelah pemilik setuju; lalu ubah `CABANG` dan pemilik membuat ulang Canvas.
- GitHub raw menyimpan salinan lama ±5 menit setelah unggah. Versi tampil di judul dan baris pertama log.
- Perintah ke Gemini: "Buat Canvas HTML dengan kode di bawah ini PERSIS apa adanya. Jangan ubah, jangan perbaiki, jangan tambah apa pun. Langsung tampilkan." + isi pemanggil. Pakai percakapan Gemini baru.

## Hasil uji Tahap 1 di HP pemilik (5 Des 2026, Android 16, Chrome 158 WebView, v1.1)
- AI gambar: `gemini-2.5-flash-image-preview` JALAN (±11 s/gambar, 768×1376). Imagen 3/4 ditolak HTTP 401 di Canvas.
- Suara AI: `gemini-2.5-flash-preview-tts` JALAN (PCM 24 kHz, 18–32 s proses per kalimat bila berurutan; v1.2 membuatnya bersamaan).
- Render: Cara A (WebCodecs H.264 avc1.42001f + AAC mp4a.40.2 + mp4-muxer dari jsDelivr) JALAN: 400 frame dalam 2,6 s.
- Canvas: `navigator.share` tidak ada; `navigator.clipboard` diblokir (v1.3 pakai execCommand + kotak teks).
- Belum terbukti: video DENGAN suara diputar di Galeri, unggah TikTok, file benar-benar masuk folder Download.
- Unduh (v1.5): di aplikasi Gemini (Android WebView, UA berisi "; wv)") tombol unduh tidak menyimpan file. Di **Chrome → gemini.google.com** tombol "Unduh ke HP" BERHASIL (4,49 MB, notifikasi "download selesai"). v1.6 menampilkan peringatan otomatis bila dibuka di aplikasi Gemini. Di Chrome, `navigator.share` tersedia.
- Suara (v1.6, aplikasi Gemini): pemilik melaporkan video hasil Cara A **tanpa suara** di pratinjau. Penyebab belum pasti. v1.7 menambah cek otomatis: kekerasan suara gabungan, info encoder AAC (description ada/tidak), dan membaca ulang suara dari file MP4 (decodeAudioData); bila file bisu → otomatis Cara B (MediaRecorder).
- v1.7 di Chrome (Android 10 UA): encoder AAC description 2 byte, **cek suara di dalam file MP4: ADA SUARA** (puncak 0,85). Jadi Cara A memang menyimpan suara. Suara 3 gagal HTTP 401 setelah ±60 s (sementara?) dan pro-tts 403 → v1.8 mencoba ulang 401, membuang pro-tts, Buat suara hanya membuat yang belum ada, Render ditahan saat suara masih dibuat.
- v1.8: pemilik memastikan **video unduhan bersuara** saat diputar. Tahap 1 hampir lolos; tinggal konfirmasi unggah TikTok.
- ✅ Video berhasil diunggah ke TikTok (5 Des 2026). **Tahap 1 LOLOS.** Berikutnya: uji durasi 1/3/5 menit, lalu Papan cerita + tampilan lengkap.
