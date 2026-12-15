"""Buat lembar tokoh (paper puppet, latar hijau) lewat Gemini API.

  python tools/komik/buat_lembar.py                 # semua tokoh yang belum ada
  python tools/komik/buat_lembar.py temujin-anak    # satu tokoh
  python tools/komik/buat_lembar.py hoelun --acuan temujin-anak   # ikut gaya lembar lain
  python tools/komik/buat_lembar.py temujin-anak --ulang

Prompt dibaca dari tools/komik/prompt-tokoh-genghis-khan.md, hasil ke tools/komik/lembar/.
"""
import argparse, base64, json, re, sys, urllib.error, urllib.request
from pathlib import Path

SINI = Path(__file__).resolve().parent
sys.path.insert(0, str(SINI.parent / "drama"))
import uji_suara_gemini as g  # noqa: E402

MODEL = ["gemini-3.1-flash-image", "gemini-3-pro-image", "gemini-3.1-flash-lite-image", "gemini-2.5-flash-image"]
LEMBAR = SINI / "lembar"
IKUT = (" Match the exact drawing style, line weight, paper texture and proportions of the attached sheet, "
        "but draw the new character described above.")


def daftar_prompt():
    teks = (SINI / "prompt-tokoh-genghis-khan.md").read_text(encoding="utf-8")
    return dict(re.findall(r"## \d+\. `([\w-]+)\.png`.*?```\n(.*?)\n```", teks, flags=re.S))


def gambar(key, prompt, model, acuan: Path | None):
    parts = [{"text": prompt + (IKUT if acuan else "") + " Wide 16:9 landscape image."}]
    if acuan:
        parts.append({"inlineData": {"mimeType": "image/png", "data": base64.b64encode(acuan.read_bytes()).decode()}})
    body = {"contents": [{"parts": parts}],
            "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "16:9"}}}
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        data=json.dumps(body).encode(), headers={"x-goog-api-key": key, "Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(req, timeout=300))
    for p in d["candidates"][0]["content"]["parts"]:
        if "inlineData" in p:
            return base64.b64decode(p["inlineData"]["data"]), p["inlineData"].get("mimeType", "")
    raise RuntimeError("tidak ada gambar di jawaban: " + json.dumps(d)[:400])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tokoh", nargs="*")
    ap.add_argument("--acuan")
    ap.add_argument("--ulang", action="store_true")
    ap.add_argument("--model")
    a = ap.parse_args()
    key = g.env()["GEMINI_API_KEY"]
    semua = daftar_prompt()
    LEMBAR.mkdir(exist_ok=True)
    acuan = LEMBAR / f"{a.acuan}.png" if a.acuan else None
    for nama in a.tokoh or list(semua):
        keluar = LEMBAR / f"{nama}.png"
        if keluar.exists() and not a.ulang:
            print(nama, "sudah ada, lewati"); continue
        for model in ([a.model] if a.model else MODEL):
            try:
                data, mime = gambar(key, semua[nama], model, acuan if acuan and acuan != keluar else None)
            except urllib.error.HTTPError as e:
                pesan = e.read().decode("utf-8", "replace")
                print(f"  {model}: HTTP {e.code} {pesan[:300]}"); continue
            if "png" not in mime:
                from PIL import Image
                import io
                b = io.BytesIO(); Image.open(io.BytesIO(data)).save(b, "PNG"); data = b.getvalue()
            keluar.write_bytes(data)
            print(f"{nama}: {model} -> {keluar.name} ({len(data)//1024} KB)"); break
        else:
            print(nama, "GAGAL di semua model")


if __name__ == "__main__":
    main()
