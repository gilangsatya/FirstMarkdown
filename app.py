import base64
import binascii
import json
import logging
import os
import signal
import tempfile
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from markitdown import MarkItDown

PORT = int(os.environ.get("PORT", 8765))
HOST = os.environ.get("HOST", "0.0.0.0")
MAX_FILE_BYTES = 50 * 1024 * 1024  # 50 MB limit
MAX_REQUEST_BYTES = int(MAX_FILE_BYTES * 1.45)
ALLOWED_EXTENSIONS = {".pdf", ".pptx", ".docx", ".xlsx", ".csv", ".html", ".htm", ".txt"}
CORS_ALLOW_ORIGIN = os.environ.get("CORS_ALLOW_ORIGIN", "").strip()
LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO").upper()

BASE_DIR = Path(__file__).resolve().parent
INDEX_PATH = BASE_DIR / "index.html"
HEALTH_BODY = json.dumps({"status": "ok"}).encode("utf-8")

logging.basicConfig(
    level=getattr(logging, LOG_LEVEL, logging.INFO),
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger("hemat-token-ai")

_thread_local = threading.local()


def _get_md_engine() -> MarkItDown:
    """Return a thread-local MarkItDown instance."""
    engine = getattr(_thread_local, "md_engine", None)
    if engine is None:
        engine = MarkItDown()
        _thread_local.md_engine = engine
    return engine


class HematTokenServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True
    request_queue_size = 32


class Handler(BaseHTTPRequestHandler):
    timeout = 30

    def _send_security_headers(self) -> None:
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        if CORS_ALLOW_ORIGIN:
            self.send_header("Access-Control-Allow-Origin", CORS_ALLOW_ORIGIN)
            self.send_header("Access-Control-Allow-Methods", "GET, POST, HEAD, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            if CORS_ALLOW_ORIGIN != "*":
                self.send_header("Vary", "Origin")

    def _send_json(self, status: int, data: dict) -> None:
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self._send_security_headers()
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_index_bytes(self) -> bytes | None:
        try:
            return INDEX_PATH.read_bytes()
        except FileNotFoundError:
            logger.error("index.html not found at %s", INDEX_PATH)
            return None

    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self._send_security_headers()
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_HEAD(self) -> None:
        path = urlsplit(self.path).path
        if path in ("/", "/index.html"):
            html = self._read_index_bytes()
            if html is None:
                self.send_response(500)
                self._send_security_headers()
                self.end_headers()
                return
            self.send_response(200)
            self._send_security_headers()
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html)))
            self.end_headers()
            return
        if path == "/health":
            self.send_response(200)
            self._send_security_headers()
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(HEALTH_BODY)))
            self.end_headers()
            return
        self.send_response(404)
        self._send_security_headers()
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_GET(self) -> None:
        path = urlsplit(self.path).path
        if path in ("/", "/index.html"):
            html = self._read_index_bytes()
            if html is None:
                self._send_json(500, {"ok": False, "error": "Halaman utama tidak tersedia."})
                return
            self.send_response(200)
            self._send_security_headers()
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html)))
            self.end_headers()
            self.wfile.write(html)
            return

        if path == "/qris.png":
            qris_path = os.path.join(BASE_DIR, "qris.png")
            if os.path.isfile(qris_path):
                with open(qris_path, "rb") as f:
                    data = f.read()
                self.send_response(200)
                self._send_security_headers()
                self.send_header("Content-Type", "image/png")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return
            self.send_error(404)
            return
        if path == "/health":
            self._send_json(200, {"status": "ok"})
            return
        self._send_json(404, {"ok": False, "error": "Endpoint tidak ditemukan."})

    def do_POST(self) -> None:
        path = urlsplit(self.path).path
        if path != "/convert":
            self._send_json(404, {"ok": False, "error": "Endpoint tidak ditemukan."})
            return

        try:
            raw_len = self.headers.get("Content-Length")
            if raw_len is None:
                self._send_json(411, {"ok": False, "error": "Header Content-Length wajib ada."})
                return
            try:
                length = int(raw_len)
            except ValueError:
                self._send_json(400, {"ok": False, "error": "Header Content-Length tidak valid."})
                return

            if length <= 0:
                self._send_json(400, {"ok": False, "error": "Body permintaan tidak boleh kosong."})
                return
            if length > MAX_REQUEST_BYTES:
                self._send_json(413, {"ok": False, "error": "Ukuran file maksimal 50 MB."})
                return

            raw_body = self.rfile.read(length)
            if len(raw_body) != length:
                self._send_json(400, {"ok": False, "error": "Permintaan terpotong sebelum selesai dikirim."})
                return

            try:
                payload = json.loads(raw_body.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                self._send_json(400, {"ok": False, "error": "Format permintaan tidak valid (harus JSON)."})
                return

            if not isinstance(payload, dict):
                self._send_json(400, {"ok": False, "error": "Format permintaan harus berupa objek JSON."})
                return

            raw_filename = payload.get("filename")
            if raw_filename is not None and not isinstance(raw_filename, str):
                self._send_json(400, {"ok": False, "error": "Nama file harus berupa teks."})
                return

            clean_name = (raw_filename or "").replace("\\", "/").replace("\x00", "").strip()
            filename = os.path.basename(clean_name) or "document.pdf"
            suffix = Path(filename).suffix.lower()
            if suffix not in ALLOWED_EXTENSIONS:
                self._send_json(
                    400,
                    {
                        "ok": False,
                        "error": f"Format '{suffix or 'tanpa ekstensi'}' belum didukung. Gunakan .pdf, .pptx, .docx, .xlsx, atau .csv.",
                    },
                )
                return

            encoded = payload.get("data")
            if not isinstance(encoded, str) or not encoded.strip():
                self._send_json(400, {"ok": False, "error": "Data file kosong atau tidak valid."})
                return

            try:
                raw_bytes = base64.b64decode(encoded, validate=True)
            except (binascii.Error, ValueError):
                self._send_json(400, {"ok": False, "error": "Data file base64 tidak valid."})
                return

            if len(raw_bytes) == 0:
                self._send_json(400, {"ok": False, "error": "File kosong (0 byte)."})
                return
            if len(raw_bytes) > MAX_FILE_BYTES:
                self._send_json(413, {"ok": False, "error": "Ukuran file maksimal 50 MB."})
                return

            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                tmp.write(raw_bytes)
                tmp_path = tmp.name

            try:
                result = _get_md_engine().convert(tmp_path)
                text = result.text_content or ""
            finally:
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)

            if not text.strip():
                self._send_json(
                    422,
                    {
                        "ok": False,
                        "error": "Teks tidak ditemukan di dokumen ini (kemungkinan PDF hasil scan gambar atau file kosong).",
                    },
                )
                return

            md_bytes = len(text.encode("utf-8"))
            est_tokens = max(1, len(text) // 4)
            self._send_json(
                200,
                {
                    "ok": True,
                    "filename": filename,
                    "markdown": text,
                    "origBytes": len(raw_bytes),
                    "mdBytes": md_bytes,
                    "chars": len(text),
                    "estTokens": est_tokens,
                },
            )
        except Exception:
            logger.exception("Error while converting uploaded file")
            self._send_json(
                500,
                {
                    "ok": False,
                    "error": "Gagal memproses file. Pastikan file tidak rusak atau terenkripsi password.",
                },
            )

    def log_message(self, format: str, *args) -> None:
        path = urlsplit(getattr(self, "path", "")).path
        msg = format % args
        if path == "/health":
            logger.debug("%s - %s", self.address_string(), msg)
        else:
            logger.info("%s - %s", self.address_string(), msg)


def run_server() -> None:
    server = HematTokenServer((HOST, PORT), Handler)
    logger.info("FirstMarkdown berjalan di http://%s:%s", HOST, PORT)

    browser_timer = None
    if os.environ.get("OPEN_BROWSER", "1") == "1" and "PORT" not in os.environ:
        browser_timer = threading.Timer(0.6, lambda: webbrowser.open(f"http://localhost:{PORT}"))
        browser_timer.daemon = True
        browser_timer.start()

    def _request_shutdown(signum, _frame) -> None:
        logger.info("Menerima sinyal %s, menghentikan server...", signum)
        threading.Thread(target=server.shutdown, daemon=True).start()

    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            signal.signal(sig, _request_shutdown)
        except (ValueError, OSError):
            pass

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        if browser_timer is not None:
            browser_timer.cancel()
        server.server_close()
        logger.info("Server HematTokenAI berhenti dengan bersih.")


if __name__ == "__main__":
    run_server()
