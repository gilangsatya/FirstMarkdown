---
name: ui-ux-lengkap
description: Alur UI/UX end-to-end untuk proyek apa pun milik Gilang: rancangan ide, PRD, daftar fitur, arsitektur informasi, layout dan halaman, teks UI, copywriting, call to action, desain visual, warna, dan palet warna. Pakai saat mulai desain produk, halaman, landing page, atau dashboard dari nol, atau saat merevisi UI yang sudah ada.
---

# UI/UX lengkap

Alur ini berurutan. Setiap tahap punya keluaran tertulis. Jangan lompat ke visual (warna, font) sebelum tujuan dan pengguna jelas.

Aturan umum: ikuti `anti-slop` untuk semua teks. Untuk pencarian pola desain yang lebih dalam, skill `ui-ux-pro-max` dan `unslop` boleh dipakai bersama skill ini, tapi keputusan utama tetap mengikuti tahap di bawah.

## 0. Input yang harus ada
Minta ini sebelum menilai atau merancang. Jangan mengarang angka.
- Produk apa, untuk siapa, dan masalah apa yang diselesaikan.
- Tujuan bisnis (omzet, leads, pendaftaran) dan angka saat ini jika ada.
- Batas: tenggat, anggaran, stack yang sudah dipakai.
- Jika ada, referensi visual yang disukai dan yang tidak disukai.

## 1. Rancangan ide (1 halaman)
Keluaran:
- Satu kalimat: "Untuk [pengguna], [produk] membantu [tugas] dengan [cara berbeda]."
- Pengguna utama (maks. 2 persona), dengan satu kebutuhan dan satu hambatan masing-masing.
- Definisi "berhasil" yang terukur (mis. "pelanggan menyelesaikan checkout dalam 3 langkah").

Gerbang: Gilang bisa menjelaskan pengguna dan tujuan tanpa melihat catatan.

## 2. PRD ringan (maks. 2 halaman)
Isi:
- Masalah dan tujuan.
- Fitur wajib (MoSCoW: must / should / could / won't). Setiap fitur wajib punya kriteria uji yang bisa dicek ya/tidak.
- Yang TIDAK dibuat di versi ini.
- Risiko utama dan asumsi yang belum diverifikasi.

Gerbang: setiap fitur wajib punya kriteria uji.

## 3. Arsitektur informasi dan alur
- Daftar halaman dan tujuan utama masing-masing (satu tujuan per halaman).
- Peta navigasi: dari mana pengguna masuk, dan ke mana setelahnya.
- Alur utama ditulis langkah demi langkah, dengan kondisi kosong dan error.

Gerbang: setiap halaman punya satu tujuan utama dan satu aksi utama.

## 4. Layout dan halaman
- Sketsa struktur per halaman dalam urutan atas ke bawah: hero/header, bukti, penjelasan, aksi.
- Satu aksi utama per layar. Aksi sekunder dibedakan secara visual.
- Desain mobile dulu, lalu desktop. Margin 16px di HP, tanpa scroll horizontal.
- Catat pola kosong: data kosong, loading, error.

## 5. Teks UI dan copywriting
- Pakai bahasa pengguna, bukan istilah internal.
- Judul: menyatakan manfaat atau tindakan, maks. ±8 kata.
- Label tombol: kata kerja spesifik ("Simpan alamat", bukan "Submit").
- Pesan error: apa yang salah + apa yang harus dilakukan.
- Tulis 2-3 versi, lalu pilih satu dengan alasan.
- Hindari klaim yang tidak bisa dibuktikan. Jangan tulis "terbaik", "nomor 1", atau angka tanpa sumber.

## 6. Call to action (CTA)
- Satu CTA utama per halaman. Teks CTA menyebut hasilnya: "Mulai uji coba gratis", bukan "Daftar sekarang".
- Letakkan CTA di tempat pengguna sudah cukup yakin untuk bertindak, biasanya setelah bukti atau manfaat.
- Jika ada aksi berisiko (bayar, hapus), tambahkan konfirmasi dan jelaskan konsekuensinya di dekat tombol.

## 7. Desain visual
- Tipografi: maks. 2 keluarga font. Skala ukuran tetap (mis. 12, 14, 16, 20, 24, 32, 40).
- Spasi: pakai kelipatan 4 atau 8, dan simpan sebagai token.
- Komponen: tombol, input, kartu, dan badge punya status lengkap (normal, hover, fokus, disabled, error).
- Ikon: satu set yang konsisten. Jangan campur gaya.
- Hindari default AI: gradien ungu, glow, teks gradien, badge "New ✨", blob mengkilap, dan uppercase berjarak lebar untuk semua label.

## 8. Warna dan palet
Urutan kerja:
1. Pilih satu warna utama dari identitas produk atau referensi. Jelaskan alasannya.
2. Buat skala 50-900 untuk warna utama (minimal 5 langkah).
3. Tambahkan warna netral (abu-abu, 6-8 langkah), satu warna sukses, peringatan, dan error.
4. Aturan proporsi: sekitar 60% netral, 30% sekunder, 10% aksen (CTA dan penekanan).
5. Cek kontras: teks isi minimal 4.5:1 (WCAG AA), teks besar dan ikon minimal 3:1. Nilai sebenarnya diukur dengan alat, jangan ditebak.
6. Siapkan mode gelap jika dibutuhkan, dengan token yang sama dan nilai yang berbeda.
7. Simpan palet sebagai variabel (CSS custom properties atau token), bukan nilai hex yang tersebar.

Keluaran: tabel palet dengan nama token, nilai hex, rasio kontras terhadap latar, dan penggunaannya.

## 9. Tinjauan sebelum selesai
- Uji di HP nyata dan di desktop dengan data sungguhan atau data uji yang realistis.
- Cek kontras, fokus keyboard, dan target sentuh minimal 44px.
- Cek setiap fitur wajib dari PRD: lulus atau belum.
- Tulis 3 hal yang belum diverifikasi.

## Aturan skill
- Lewati tahap hanya dengan `override: [alasan]`, dicatat di akhir.
- Di akhir tugas, tulis footer "Cek aturan" sesuai CLAUDE.md.
- Untuk proyek yang sudah ada, mulai dari tahap "pahami dulu": baca UI yang ada, buat peta halaman, lalu revisi per tahap yang relevan.
