# HematTokenAI — Handoff & Project Recap

**Nama Produk:** HematTokenAI  
**Tagline:** *Sering kena limit saat kirim PDF ke AI? Ubah ke Markdown dulu.*  
**Target Pasar:** Mahasiswa, pekerja, dan pengguna Claude / ChatGPT / Gemini di Indonesia (distribusi utama via TikTok).

---

## 1. Apa yang Sudah Dibangun (`hemat-token-ai/`)
- **[app.py](file:///c:/ANTI%20GRAVITY/IDEAS/hemat-token-ai/app.py):** Backend Python (`ThreadingHTTPServer` + `markitdown`) yang melayani `index.html` di `/` dan endpoint `POST /convert` (maks. 15 MB, file sementara otomatis dihapus lewat `os.remove` di blok `finally`). Siap jalan lokal (`localhost:8765`) maupun deploy (`0.0.0.0`, baca `PORT` dari env).
- **[index.html](file:///c:/ANTI%20GRAVITY/IDEAS/hemat-token-ai/index.html):** UI responsif dengan alur *problem-first*:
  1. Hero & Penjelasan (**Masalahnya**, **Cara Kerja**, **Privasi**) di atas
  2. CTA **Coba Sekarang & Buktikan ↓** + **Isi Contoh Materi Kuliah**
  3. Workspace 2 kolom (Kiri: Drag & Drop `.pdf`, `.pptx`, `.docx`, `.xlsx`; Kanan: Output `.md` dengan **Copy Teks**, **Copy + Prompt**, dan **Download .md** beserta perbandingan ukuran nyata)
- **[requirements.txt](file:///c:/ANTI%20GRAVITY/IDEAS/hemat-token-ai/requirements.txt) & [Procfile](file:///c:/ANTI%20GRAVITY/IDEAS/hemat-token-ai/Procfile):** Siap deploy ke Railway, Render, atau Fly.io.
- **[Start-HematTokenAI.bat](file:///c:/ANTI%20GRAVITY/IDEAS/hemat-token-ai/Start-HematTokenAI.bat):** Launcher 1-klik lokal di Windows.

---

## 2. Strategi Monetisasi
- **Fase 1 (Launch & Viral TikTok):** **100% Gratis & Tanpa Login** (*zero friction*).
- **Fase 2 (Setelah Trafik Ramai — Freemium):**
  - **Gratis selamanya:** Convert satuan (maks. 15 MB), Copy & Download `.md`.
  - **Pro (opsional):** Batch multi-file sekaligus, gabung banyak file jadi 1 `.md`, OCR untuk PDF scan foto, dan preset prompt khusus.

---

## 3. Langkah Berikutnya di Workspace `HematTokenAI`
1. Audit & poles UI/UX akhir mengikuti `skills/ui-ux-lengkap/SKILL.md` (cek token warna CSS variables, kontras WCAG AA, target sentuh 44px di HP).
2. Uji upload real file (`.pdf`, `.pptx`, `.docx`, `.xlsx`) di desktop & mobile.
3. Deploy ke Railway / Render dan hubungkan ke domain / link bio TikTok.
