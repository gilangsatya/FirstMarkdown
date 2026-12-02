# Panduan Deploy Online — HematTokenAI

Aplikasi ini siap dideploy ke **Railway**, **Render**, atau host Docker apa pun. Backend membaca `PORT` otomatis dari environment variable dan menyediakan endpoint `/health`.

## Opsi 1: Railway (Paling Cepat)
1. Push folder `hemat-token-ai/` ke repository GitHub.
2. Buka [railway.app](https://railway.app) -> **New Project** -> **Deploy from GitHub repo**.
3. Railway akan otomatis mendeteksi `railway.json` & `Procfile` (`python app.py`) dan mengecek `/health`.
4. Tambahkan custom domain di tab **Settings -> Networking** jika sudah ada.

## Opsi 2: Render
1. Push folder `hemat-token-ai/` ke repository GitHub.
2. Buka [render.com](https://render.com) -> **New +** -> **Blueprint** (atau **Web Service**).
3. Render otomatis membaca `render.yaml` (`buildCommand: pip install -r requirements.txt`, `startCommand: python app.py`, `healthCheckPath: /health`).

## Opsi 3: Docker (Fly.io / VPS / Cloud Run)
```bash
docker build -t hemat-token-ai .
docker run -p 8765:8765 -e PORT=8765 hemat-token-ai
```
