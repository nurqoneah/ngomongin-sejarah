"""Penerima lokal: halaman browser mengirim gambar (POST /nama) -> tools/komik/lembar/nama.png.
Hanya mendengar di 127.0.0.1. Jalankan: python tools/komik/terima_gambar.py"""
import re
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

LEMBAR = Path(__file__).resolve().parent / "lembar"


class H(BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "https://gemini.google.com")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.send_header("Access-Control-Allow-Private-Network", "true")

    def do_OPTIONS(self):
        self.send_response(204); self._cors(); self.end_headers()

    def do_GET(self):
        # halaman perantara: dibuka halaman Gemini lewat window.open, menerima blob via postMessage
        html = b"""<!doctype html><title>terima</title><body>menunggu<script>
if (location.hash.length > 10) { const i = location.hash.indexOf('|'); const nama = location.hash.slice(1, i), d = location.hash.slice(i + 1);
  history.replaceState(null, '', '/terima.html');
  fetch(d).then(r => r.blob()).then(b => fetch('/' + nama, {method: 'POST', body: b})).then(async r => { document.body.textContent = 'TERSIMPAN ' + nama + ' ' + r.status + ' ' + await r.text(); }).catch(e => { document.body.textContent = 'GAGAL ' + e; }); }
else if (window.name.startsWith('GAMBAR|')) { const [, nama, d] = window.name.split('|'); window.name = '';
  fetch(d).then(r => r.blob()).then(b => fetch('/' + nama, {method: 'POST', body: b})).then(async r => { document.body.textContent = nama + ' ' + r.status + ' ' + await r.text(); }); }
addEventListener('message', async e => {
  if (e.origin !== 'https://gemini.google.com') return;
  const r = await fetch('/' + e.data.nama, {method: 'POST', body: e.data.blob});
  document.body.textContent = e.data.nama + ' ' + r.status + ' ' + await r.text();
  e.source.postMessage({beres: e.data.nama, status: r.status}, e.origin);
});
opener && opener.postMessage({siap: 1}, 'https://gemini.google.com');
</script>"""
        self.send_response(200); self.send_header("Content-Type", "text/html"); self.end_headers(); self.wfile.write(html)

    def do_POST(self):
        nama = re.sub(r"[^\w.-]", "", self.path.strip("/"))
        data = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        if data[:2] == b"d=":  # kiriman form: d=<base64 atau dataURL>
            import base64, urllib.parse
            data = base64.b64decode(urllib.parse.unquote_to_bytes(data[2:]).split(b",")[-1])
        ok = bool(nama) and data[:4] in (b"\x89PNG", b"\xff\xd8\xff\xe0", b"\xff\xd8\xff\xe1", b"\xff\xd8\xff\xdb", b"RIFF")
        if ok:
            LEMBAR.mkdir(exist_ok=True)
            (LEMBAR / nama).write_bytes(data)
        self.send_response(200 if ok else 400); self._cors(); self.end_headers()
        self.wfile.write(str(len(data)).encode())
        print(nama, len(data), ok, flush=True)


HTTPServer(("127.0.0.1", 8794), H).serve_forever()
