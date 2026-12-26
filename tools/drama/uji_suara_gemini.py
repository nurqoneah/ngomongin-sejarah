"""Bikin contoh suara Gemini TTS untuk dibandingkan (butuh GEMINI_API_KEY di .env).

    python tools/drama/uji_suara_gemini.py            # semua contoh -> tools/drama/uji_suara/
    python tools/drama/uji_suara_gemini.py --cek      # tes key saja

Hasil: file .wav + uji_suara/index.html (pemutar untuk membandingkan).
"""

import argparse
import base64
import html
import json
import sys
import time
import urllib.error
import urllib.request
import wave
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "uji_suara"
MODEL = "gemini-3.8-flash-tts"


def env():
    e = {}
    for b in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        if "=" in b and not b.lstrip().startswith("#"):
            k, v = b.split("=", 1)
            e[k.strip()] = v.strip().strip('"')
    if not e.get("GEMINI_API_KEY"):
        raise SystemExit("GEMINI_API_KEY belum ada di .env")
    return e


def tts(key, teks, suara, gaya=None, model=MODEL):
    """GenerateContent v1beta: gaya dibacakan lewat instruksi di depan teks."""
    isi = f"{gaya}:\n{teks}" if gaya else teks
    body = {"contents": [{"parts": [{"text": isi}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": suara}}}}}
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    req = urllib.request.Request(url, json.dumps(body).encode(), {"Content-Type": "application/json", "x-goog-api-key": key})
    for coba in range(5):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                data = json.load(r)
            break
        except urllib.error.HTTPError as e:
            penuh = e.read().decode(errors="replace")
            pesan = penuh[:300]
            harian = "perday" in penuh.lower().replace("_", "").replace(" ", "")  # kuota harian habis: menunggu tidak menolong
            if e.code in (500, 503) and coba < 4:
                print(f"    server sibuk ({e.code}), tunggu {15 * (coba + 1)} dtk…"); time.sleep(15 * (coba + 1)); continue
            if e.code == 429 and coba < 4 and not harian:
                print(f"    batas kuota, tunggu {20 * (coba + 1)} dtk…"); time.sleep(20 * (coba + 1)); continue
            raise SystemExit(f"HTTP {e.code}: {pesan}")
    inl = data["candidates"][0]["content"]["parts"][0]["inlineData"]
    raw = base64.b64decode(inl["data"])
    if raw[:4] == b"RIFF":
        return raw
    # PCM mentah 24 kHz mono 16-bit -> bungkus WAV
    import io
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(raw)
    return buf.getvalue()


# (peran, teks, gaya, [suara yang dicoba])
CONTOH = [
    ("Narator", "Anak ini bernama Temujin. Umurnya baru sekitar sembilan tahun. Dan suatu hari nanti, seluruh dunia akan gemetar mendengar namanya.",
     "Bacakan dalam bahasa Indonesia seperti narator film dokumenter yang dramatis dan misterius, pelan dan berat",
     ["Charon", "Algenib", "Gacrux", "Orus", "Rasalgethi", "Iapetus"]),
    ("Targutai (marah)", "Yesügei sudah mati. Kami nggak akan menunggu janda dan anak-anaknya.",
     "Ucapkan dalam bahasa Indonesia dengan suara laki-laki dewasa yang dingin, kejam, dan merendahkan",
     ["Algenib", "Alnilam", "Fenrir", "Orus"]),
    ("Hö'elün (marah & sedih)", "Kalian mau meninggalkan kami di sini? Di tengah stepa?",
     "Ucapkan dalam bahasa Indonesia sebagai seorang ibu yang marah sekaligus putus asa, suaranya bergetar",
     ["Kore", "Sulafat", "Vindemiatrix", "Despina"]),
    ("Temujin kecil (tekad)", "Ibu... suatu hari, mereka semua akan menyesal.",
     "Ucapkan dalam bahasa Indonesia sebagai anak laki-laki sembilan tahun yang menahan tangis tapi penuh tekad, pelan",
     ["Leda", "Puck", "Laomedeia", "Achird"]),
    ("Yesügei (sekarat)", "Münglig... jemput Temujin. Bawa dia pulang...",
     "Bisikkan dalam bahasa Indonesia sebagai laki-laki yang sekarat dan kesakitan, terputus-putus",
     ["Charon", "Gacrux", "Enceladus"]),
    ("Maskot fakta", "Faktanya, kisah ini tercatat di Secret History of the Mongols, kitab abad ketiga belas.",
     "Bacakan dalam bahasa Indonesia dengan gaya santai, ceria, dan antusias seperti kreator konten edukasi",
     ["Puck", "Zephyr", "Sadachbia", "Achird"]),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cek", action="store_true")
    ap.add_argument("--model", default=MODEL)
    a = ap.parse_args()
    key = env()["GEMINI_API_KEY"]
    if a.cek:
        wav = tts(key, "Halo, ini tes suara.", "Charon", model=a.model)
        print(f"Key OK, model {a.model}: {len(wav) / 48000:.1f} dtk audio")
        return
    OUT.mkdir(exist_ok=True)
    kartu = []
    log = OUT / "model.json"
    catatan = json.loads(log.read_text(encoding="utf-8")) if log.exists() else {}
    habis = False
    for peran, teks, gaya, daftar in CONTOH:
        baris = []
        for s in daftar:
            f = OUT / f"{peran.split()[0].lower().replace(chr(246), 'o')}-{s}.wav"
            if not f.exists() and not habis:
                print(f"  {peran} · {s}")
                try:
                    f.write_bytes(tts(key, teks, s, gaya, a.model))
                    catatan[f.name] = a.model
                except SystemExit as e:
                    print("  berhenti:", str(e)[:80]); habis = True
            if f.exists():
                tanda = " (lite)" if "lite" in catatan.get(f.name, "") else ""
                baris.append(f'<div class="s"><b>{s}{tanda}</b><audio controls preload="none" src="{f.name}"></audio></div>')
        kartu.append(f'<section><h2>{html.escape(peran)}</h2><p>“{html.escape(teks)}”</p>{"".join(baris)}</section>')
    log.write_text(json.dumps(catatan, indent=1), encoding="utf-8")
    (OUT / "index.html").write_text(
        "<!doctype html><meta charset=utf-8><title>Uji suara Gemini TTS</title><style>body{font-family:system-ui;max-width:760px;margin:24px auto;padding:0 16px}"
        "section{border:1px solid #ddd;border-radius:12px;padding:12px 16px;margin:12px 0}.s{display:flex;align-items:center;gap:12px;margin:6px 0}"
        ".s b{width:110px}audio{flex:1}</style><h1>Uji suara Gemini TTS</h1>" + "".join(kartu), encoding="utf-8")
    print(f"Selesai: {OUT / 'index.html'}")


if __name__ == "__main__":
    main()
