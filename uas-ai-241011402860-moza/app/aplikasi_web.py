"""Antarmuka web tanpa pustaka tambahan. Jalankan: python -m app.aplikasi_web"""
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

from engine.backward_chaining import backward_chain
from engine.certainty_factor import certainty, load_threats
from engine.forward_chaining import diagnose, load_kb

KB, TKB = load_kb(), load_threats()
CHOICES = {"0": "Tidak", "0.4": "Mungkin", "0.7": "Cukup yakin", "1": "Ya, yakin"}
GOALS = {"risiko_tinggi": "Risiko tinggi", "risiko_sedang": "Risiko sedang"}

STYLE = """<!doctype html><html lang="id"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Sistem Pakar Keamanan Akun</title>
<style>body{font-family:system-ui,sans-serif;max-width:760px;margin:auto;padding:16px;line-height:1.5}
label{display:block;margin:12px 0}select{display:block;padding:6px;margin-top:4px}
button,a.btn{padding:10px 18px}pre{background:#f2f2f2;padding:10px;overflow:auto}
.err{color:#b00020}section{border:1px solid #ccc;border-radius:8px;padding:0 14px;margin:14px 0}</style>
<h1>Sistem Pakar Keamanan Akun Digital</h1>"""


def form(error=""):
    rows = ""
    for code, text in KB["facts"].items():
        options = "".join(f'<option value="{v}">{t}</option>' for v, t in CHOICES.items())
        rows += (f'<label>{code}. {escape(text)}?<select name="{code}" required>'
                 f'<option value="">-- pilih --</option>{options}</select></label>')
    goals = "".join(f'<option value="{v}">{t}</option>' for v, t in GOALS.items())
    return (f'<p><b>Petunjuk:</b> jawab semua pertanyaan, pilih tujuan yang ingin dibuktikan, '
            f'lalu tekan Diagnosis. Jangan memasukkan kata sandi atau OTP.</p>'
            f'<p class="err">{escape(error)}</p><form method="post">{rows}'
            f'<label>Tujuan Backward Chaining<select name="goal">{goals}</select></label>'
            f'<button>Diagnosis</button></form>')


def result(data):
    if any(data.get(code) not in CHOICES for code in KB["facts"]) or data.get("goal") not in GOALS:
        return form("Semua pertanyaan wajib dijawab dengan pilihan yang tersedia.")
    user_cf = {code: float(data[code]) for code in KB["facts"] if float(data[code]) > 0}
    forward = diagnose(list(user_cf), KB)
    html = (f'<section><h2>Tingkat risiko: {forward["level"]}</h2><p>{escape(forward["advice"])}</p></section>'
            '<section><h2>Kemungkinan ancaman (Certainty Factor)</h2>')
    ranked = certainty(user_cf, TKB)
    for code, item in ranked:
        threat = TKB["threats"][code]
        html += (f'<h3>{escape(threat["name"])}: {item["cf"]:.1%}</h3><p>{escape(threat["advice"])}</p>'
                 f'<details><summary>Perhitungan</summary><pre>{escape(chr(10).join(item["steps"]))}</pre></details>')
    if not ranked:
        html += "<p>Tidak ada ancaman yang terindikasi.</p>"
    fired = "\n".join(f'{r["id"]}: {" DAN ".join(r["if"])} -> {r["then"]}' for r in forward["fired"])
    proven, trace = backward_chain(data["goal"], set(user_cf), KB["rules"])
    html += (f'</section><section><h2>Forward Chaining</h2><pre>{escape(fired or "Tidak ada aturan aktif")}</pre></section>'
             f'<section><h2>Backward Chaining: {GOALS[data["goal"]]} {"TERBUKTI" if proven else "TIDAK TERBUKTI"}</h2>'
             f'<pre>{escape(chr(10).join(trace))}</pre></section>'
             '<p><a class="btn" href="/">Ulangi diagnosis</a></p>'
             '<p><small>Skrining edukatif, bukan pengganti audit profesional.</small></p>')
    return html


class Handler(BaseHTTPRequestHandler):
    def send_page(self, body):
        content = (STYLE + body).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self):
        self.send_page(form())

    def do_POST(self):
        try:
            length = min(int(self.headers.get("Content-Length", 0)), 10000)
            raw = self.rfile.read(length).decode("utf-8")
        except ValueError:
            raw = ""
        self.send_page(result({k: v[0] for k, v in parse_qs(raw).items()}))


if __name__ == "__main__":
    print("Buka http://localhost:8000 (Ctrl+C untuk berhenti)")
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
