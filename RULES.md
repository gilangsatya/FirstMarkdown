# Project Rules — HematTokenAI

1. **Ikuti Alur `ui-ux-lengkap` & `anti-slop-ui`:**
   - Untuk revisi UI yang sudah ada, mulai dari tahap *"pahami dulu"* sebelum mengubah layout/warna.
   - Jangan gunakan klaim persentase fiktif (mis. *"hemat 80%"*, *"99% lebih cepat"*). Biarkan pengguna membuktikan dari perbandingan ukuran file mereka sendiri.
   - Gunakan CSS custom properties / token warna yang jelas dan cek kontras (min. 4.5:1 teks isi, target sentuh min. 44px di HP).

2. **Privasi & Keamanan Backend (`app.py`):**
   - Pertahankan batas ukuran upload (maks. 50 MB per file) agar server publik tetap aman.
   - Jangan pernah menyimpan file user secara permanen—pastikan file sementara selalu dihapus di blok `finally`.

3. **Copywriting:**
   - Gunakan bahasa Indonesia yang natural, langsung ke masalah pengguna, dan hindari buzzword AI.
   - Label tombol harus spesifik (*Copy Teks*, *Copy + Prompt*, *Download .md*).

4. **Footer Wajib Setelah Tugas UI/UX:**
   - Di akhir respons tugas UI/UX, sertakan ringkasan singkat **"Cek aturan"** yang memastikan poin-poin di atas terpenuhi.
