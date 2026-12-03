# FirstMarkdown

**FirstMarkdown** (`firstmarkdown.online`) adalah web app ringan untuk mengonversi dokumen **PDF, PPTX, DOCX, XLSX, CSV, HTML, dan TXT** menjadi teks **Markdown (`.md`)** yang bersih dan terstruktur sebelum dikirim ke AI (ChatGPT, Claude, Gemini, dll).

## Fitur Utama
- **Mode 1 — Single Converter**: Drag & drop atau pilih satu file (maks. 50 MB), lihat hasil Markdown langsung di editor, lengkapi dengan **Ultra-Ringkas**, **Pecah Bagian** (10.000 karakter/bagian), **Copy Teks**, **Copy + Prompt**, dan **Download `.md` / `.txt`**.
- **Mode 2 — Batch Converter**: Konversi banyak file sekaligus, unduh satu per satu, unduh semua, atau gabungkan menjadi satu file `.md`.
- **Preset Prompt Workflow**: `Umum`, `Learn`, `Coding`, dan `Work`.
- **Multilanguage (`ID` / `EN`) & Theme (`Light` / `Dark`)**: Tersimpan otomatis di `localStorage`.
- **Privasi Terjaga**: File hanya diproses sementara di server menggunakan `MarkItDown` dan langsung dihapus otomatis di blok `finally`.

## Menjalankan Secara Lokal
```bash
pip install -r requirements.txt
python app.py
```
Lalu buka `http://localhost:8787/`.
