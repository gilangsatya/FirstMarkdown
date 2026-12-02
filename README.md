# JadiMD

> **Sering kena limit saat kirim PDF ke AI? Ubah ke Markdown, pakai JadiMD dulu.**

**JadiMD** adalah web app ringan untuk mengonversi dokumen kerja dan kuliah (`.pdf`, `.pptx`, `.docx`, `.xlsx`, `.csv`, `.html`, `.txt`) menjadi teks **Markdown (`.md`)** bersih sebelum dikirim ke Claude, ChatGPT, atau Gemini.

Dibangun dengan pendekatan **problem-first**, **zero-friction** (tanpa login), dan **privacy-by-design** (file sementara langsung dihapus setelah konversi).

---

## Masalah yang Diselesaikan

Dokumen seperti PDF dan PowerPoint menyimpan metadata tata letak, koordinat posisi, definisi font, dan struktur XML biner. Saat dikirim mentah ke AI, seluruh beban tata letak tersebut ikut diproses sehingga mempercepat batas kuota chat dan ukuran konteks.

**JadiMD** menyaring dokumen tersebut menjadi teks polos berstruktur (`.md`) yang jauh lebih ringkas dan siap di-*prompt*.

### Contoh Hasil Uji Nyata (`test-samples/`)

| File Sampel | Ukuran Asli | Hasil `.md` | Estimasi Token | Keterangan |
|---|---|---|---|---|
| `deck-saas.pptx` | `28.7 KB` (`29.369 B`) | `334 B` | `~83 token` | Struktur XML slide dibuang |
| `laporan-q1.xlsx` | `4.9 KB` (`5.001 B`) | `212 B` | `~53 token` | Otomatis menjadi tabel Markdown |
| `data-endpoint.csv` | `205 B` | `266 B` | `~66 token` | Diformat menjadi tabel Markdown terstruktur |

---

## Fitur Utama

- **Mode 1 — Single File Converter:**
  - Drag & drop atau pilih file (maks. `15 MB`) dengan preview Markdown langsung di browser.
  - **Perbandingan Ukuran Nyata:** Menampilkan ukuran file asli vs hasil `.md` dan estimasi token secara otomatis.
  - **Preset Prompt (`Umum`, `Learn`, `Coding`, `Work`):** Tombol `Copy + Prompt` membungkus hasil `.md` dengan instruksi siap pakai sesuai konteks dokumen.
  - **Optimasi Client-Side:** Toggle **`Ultra-Ringkas`** (membersihkan baris kosong/spasi berlebih) dan **`Pecah Bagian`** (membagi dokumen panjang per ~10.000 karakter) tanpa membebani server.
  - Ekspor cepat: **Copy Teks**, **Copy + Prompt**, **Download `.md`**, dan **Download `.txt`**.
- **Mode 2 — Multiple File (Batch `.md`):**
  - Upload banyak dokumen sekaligus dalam satu antrean aman.
  - Unduh masing-masing `.md` (dengan indikator status **`Terunduh`**), **`Download Semua (.md)`**, atau **`Gabung Jadi 1 .md`** (`gabungan-jadimd.md`).
- **UI/UX & Aksesibilitas:**
  - Tema **Light & Dark** berbasis CSS custom properties dengan kontras WCAG AA (≥ 4.5:1).
  - Target sentuh minimum `44px`, navigasi keyboard penuh, dan dukungan `prefers-reduced-motion`.

---

## Arsitektur, Keamanan & Privasi

- **Zero-Retention File Handling ([app.py](app.py)):** File diunggah sebagai payload JSON base64 ke `POST /convert`, ditulis ke file sementara (`tempfile.NamedTemporaryFile`), diekstrak dengan `MarkItDown`, lalu **selalu dihapus di blok `finally`** (`os.remove(tmp_path)`).
- **Thread-Safe & Hardened Server:**
  - `ThreadingHTTPServer` dengan `MarkItDown` *thread-local*, `timeout = 30s`, dan graceful shutdown (`SIGINT`/`SIGTERM`).
  - Validasi ketat `Content-Length` (maks. `15 MB`), sanitasi nama file, validasi ekstensi & base64, serta respons `422` untuk PDF scan tanpa teks.
  - Security headers (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, `Cross-Origin-Opener-Policy`, `Permissions-Policy`).
  - Non-root user (`appuser`) pada [Dockerfile](Dockerfile).

---

## Tech Stack

- **Backend:** Python 3.12+ (`http.server.ThreadingHTTPServer`), [MarkItDown](https://github.com/microsoft/markitdown) (`pdf`, `docx`, `pptx`, `xlsx`)
- **Frontend:** Vanilla HTML5, CSS Custom Properties (Light/Dark tokens), Tailwind CSS CDN, Vanilla JavaScript, Lucide inline SVG icons
- **Deployment:** Render (`render.yaml`), Railway (`railway.json`), Procfile, Docker (`Dockerfile`)

---

## Menjalankan Secara Lokal

```bash
# 1. Masuk ke folder proyek
cd hemat-token-ai

# 2. Buat virtual environment & install dependensi
python -m venv .venv
# Windows:
.\.venv\Scripts\activate
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt

# 3. Jalankan server
python app.py
```

Aplikasi akan berjalan di `http://localhost:8765` (atau set `PORT` via environment variable). Di Windows, tersedia juga launcher 1-klik [Start-HematTokenAI.bat](Start-HematTokenAI.bat).

---

## Deploy Online (Gratis via Render)

1. Push repository ini ke GitHub.
2. Login ke [render.com](https://render.com) menggunakan akun GitHub.
3. Pilih **New + → Blueprint** dan hubungkan repository ini.
4. Render otomatis membaca [render.yaml](render.yaml) (`plan: free`, `healthCheckPath: /health`) dan men-deploy aplikasi dengan HTTPS aktif.

Lihat [DEPLOY.md](DEPLOY.md) untuk panduan opsi **Railway** dan **Docker**.

---

## Struktur Proyek

```text
hemat-token-ai/
├── app.py                  # Backend Python HTTP server & endpoint /convert, /health
├── index.html              # Antarmuka web (Single & Batch converter, Light/Dark theme)
├── requirements.txt        # Dependensi Python (markitdown[pdf,docx,pptx,xlsx])
├── render.yaml             # Konfigurasi Render Blueprint (Free tier)
├── railway.json            # Konfigurasi Railway deploy
├── Dockerfile              # Container non-root siap produksi
├── Procfile                # Start command untuk PaaS
├── DEPLOY.md               # Panduan deployment detail
├── RULES.md                # Aturan kualitas UI/UX & keamanan proyek
└── test-samples/           # File sampel (.pptx, .xlsx, .csv) untuk uji benchmark
```
