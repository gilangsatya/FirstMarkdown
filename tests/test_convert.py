"""Tes endpoint POST /convert, /health, dan / pada app.py.

Jalankan dari folder proyek:
    python -m unittest discover -s tests -v
"""

import base64
import json
import os
import sys
import threading
import unittest
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import app  # noqa: E402

SAMPLES = ROOT / "test-samples"


def _b64(data: bytes) -> str:
    return base64.b64encode(data).decode("ascii")


class ConvertEndpointTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def request(self, method, path, body=None, headers=None):
        conn = HTTPConnection("127.0.0.1", self.port, timeout=60)
        try:
            conn.request(method, path, body=body, headers=headers or {})
            resp = conn.getresponse()
            raw = resp.read()
            return resp.status, resp.getheaders(), raw
        finally:
            conn.close()

    def post_json(self, payload):
        """Kirim payload JSON ke /convert. Mengembalikan (status, dict hasil)."""
        body = json.dumps(payload).encode("utf-8")
        status, _, raw = self.request(
            "POST",
            "/convert",
            body=body,
            headers={"Content-Type": "application/json", "Content-Length": str(len(body))},
        )
        return status, json.loads(raw.decode("utf-8"))

    def convert(self, filename, data: bytes):
        return self.post_json({"filename": filename, "data": _b64(data)})

    # ---- Halaman dan health -------------------------------------------------

    def test_health_returns_ok(self):
        status, headers, raw = self.request("GET", "/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(raw), {"status": "ok"})

    def test_root_serves_html_with_security_headers(self):
        status, headers, raw = self.request("GET", "/")
        self.assertEqual(status, 200)
        header_map = {k.lower(): v for k, v in headers}
        self.assertIn("text/html", header_map["content-type"])
        self.assertEqual(header_map["x-content-type-options"], "nosniff")
        self.assertEqual(header_map["x-frame-options"], "DENY")
        self.assertIn(b"JadiMD", raw)

    def test_unknown_path_returns_404(self):
        status, _, _ = self.request("GET", "/tidak-ada")
        self.assertEqual(status, 404)

    # ---- Konversi berhasil --------------------------------------------------

    def test_pptx_converts_to_markdown(self):
        data = (SAMPLES / "deck-saas.pptx").read_bytes()
        status, body = self.convert("deck-saas.pptx", data)
        self.assertEqual(status, 200)
        self.assertTrue(body["ok"])
        self.assertEqual(body["filename"], "deck-saas.pptx")
        self.assertEqual(body["origBytes"], 29369)
        self.assertIn("Strategi Pertumbuhan Produk SaaS", body["markdown"])
        self.assertEqual(body["mdBytes"], len(body["markdown"].encode("utf-8")))
        self.assertEqual(body["estTokens"], max(1, len(body["markdown"]) // 4))

    def test_xlsx_converts_to_markdown_table(self):
        data = (SAMPLES / "laporan-q1.xlsx").read_bytes()
        status, body = self.convert("laporan-q1.xlsx", data)
        self.assertEqual(status, 200)
        self.assertIn("| --- |", body["markdown"])
        self.assertIn("Januari", body["markdown"])

    def test_csv_converts_to_markdown_table(self):
        data = (SAMPLES / "data-endpoint.csv").read_bytes()
        status, body = self.convert("data-endpoint.csv", data)
        self.assertEqual(status, 200)
        self.assertIn("| method | path |", body["markdown"])

    def test_txt_passes_through(self):
        status, body = self.convert("catatan.txt", "Halo dunia".encode("utf-8"))
        self.assertEqual(status, 200)
        self.assertIn("Halo dunia", body["markdown"])

    def test_filename_path_is_stripped(self):
        status, body = self.convert("../../etc/catatan.txt", b"isi")
        self.assertEqual(status, 200)
        self.assertEqual(body["filename"], "catatan.txt")

    def test_missing_filename_defaults_to_pdf_and_bad_content_is_handled(self):
        # Tanpa nama file, server memakai document.pdf. Isi bukan PDF valid.
        # Perilaku nyata: MarkItDown membaca isinya sebagai teks (200).
        # Tes ini memastikan responsnya selalu JSON terkontrol, tidak crash.
        status, body = self.post_json({"data": _b64(b"bukan pdf")})
        self.assertIn(status, (200, 422, 500))
        self.assertIn("ok", body)

    # ---- Validasi input -----------------------------------------------------

    def test_unsupported_extension_returns_400(self):
        status, body = self.convert("virus.exe", b"MZ")
        self.assertEqual(status, 400)
        self.assertFalse(body["ok"])
        self.assertIn(".exe", body["error"])

    def test_invalid_json_returns_400(self):
        status, _, raw = self.request(
            "POST",
            "/convert",
            body=b"{bukan json",
            headers={"Content-Type": "application/json", "Content-Length": "11"},
        )
        self.assertEqual(status, 400)
        self.assertIn("JSON", json.loads(raw)["error"])

    def test_non_object_json_returns_400(self):
        body = b'["daftar", "bukan", "objek"]'
        status, _, _ = self.request(
            "POST", "/convert", body=body,
            headers={"Content-Type": "application/json", "Content-Length": str(len(body))},
        )
        self.assertEqual(status, 400)

    def test_filename_must_be_string(self):
        status, body = self.post_json({"filename": 123, "data": _b64(b"x")})
        self.assertEqual(status, 400)
        self.assertIn("teks", body["error"])

    def test_invalid_base64_returns_400(self):
        status, body = self.post_json({"filename": "a.txt", "data": "!!!bukan-base64!!!"})
        self.assertEqual(status, 400)
        self.assertIn("base64", body["error"])

    def test_missing_data_returns_400(self):
        status, body = self.post_json({"filename": "a.txt"})
        self.assertEqual(status, 400)
        self.assertIn("kosong", body["error"])

    def test_zero_byte_file_returns_400(self):
        # String base64 kosong sudah tertolak sebelum decode, jadi pesan yang
        # muncul adalah "kosong atau tidak valid", bukan "0 byte".
        status, body = self.convert("kosong.txt", b"")
        self.assertEqual(status, 400)
        self.assertFalse(body["ok"])

    def test_whitespace_only_text_returns_422(self):
        status, body = self.convert("spasi.txt", b"   \n\t  ")
        self.assertEqual(status, 422)
        self.assertFalse(body["ok"])

    def test_missing_content_length_returns_411(self):
        conn = HTTPConnection("127.0.0.1", self.port, timeout=10)
        try:
            conn.putrequest("POST", "/convert")
            conn.putheader("Content-Type", "application/json")
            conn.endheaders()
            resp = conn.getresponse()
            self.assertEqual(resp.status, 411)
            resp.read()
        finally:
            conn.close()

    def test_non_numeric_content_length_returns_400(self):
        status, _, _ = self.request(
            "POST", "/convert", body=b"{}",
            headers={"Content-Type": "application/json", "Content-Length": "abc"},
        )
        self.assertEqual(status, 400)

    def test_oversized_request_returns_413(self):
        too_big = app.MAX_REQUEST_BYTES + 1
        conn = HTTPConnection("127.0.0.1", self.port, timeout=10)
        try:
            conn.putrequest("POST", "/convert")
            conn.putheader("Content-Type", "application/json")
            conn.putheader("Content-Length", str(too_big))
            conn.endheaders()
            resp = conn.getresponse()
            self.assertEqual(resp.status, 413)
            resp.read()
        finally:
            conn.close()

    def test_decoded_file_over_15mb_returns_413(self):
        # Base64 dari 15 MB + 1 byte masih di bawah batas request, tapi
        # ukuran file hasil decode melewati batas 15 MB.
        data = b"a" * (app.MAX_FILE_BYTES + 1)
        status, body = self.convert("besar.txt", data)
        self.assertEqual(status, 413)
        self.assertIn("15 MB", body["error"])

    # ---- Privasi: file sementara harus dihapus ------------------------------

    def test_temp_file_is_removed_after_success(self):
        removed = []
        real_remove = os.remove

        def spy_remove(path, *a, **kw):
            removed.append(path)
            return real_remove(path, *a, **kw)

        with mock.patch.object(app.os, "remove", side_effect=spy_remove):
            status, _ = self.convert("catatan.txt", b"isi sementara")

        self.assertEqual(status, 200)
        self.assertEqual(len(removed), 1)
        self.assertFalse(os.path.exists(removed[0]))

    def test_temp_file_is_removed_after_conversion_error(self):
        removed = []
        real_remove = os.remove

        def spy_remove(path, *a, **kw):
            removed.append(path)
            return real_remove(path, *a, **kw)

        with mock.patch.object(app.MarkItDown, "convert", side_effect=RuntimeError("gagal")), \
                mock.patch.object(app.os, "remove", side_effect=spy_remove):
            status, body = self.convert("catatan.txt", b"isi")

        self.assertEqual(status, 500)
        self.assertEqual(len(removed), 1)
        self.assertFalse(os.path.exists(removed[0]))


if __name__ == "__main__":
    unittest.main()
