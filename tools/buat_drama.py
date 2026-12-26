"""Render episode serial drama claymation (Three.js) jadi video 9:16.

    python tools/buat_drama.py konten/044-genghis-khan-ep01
    python tools/buat_drama.py konten/044-genghis-khan-ep01 --pratinjau 0.5 10 30   # PNG saja

Isi episode ada di <folder>/drama/episode.py: SERIAL, EPISODE, TOKOH, PELAFALAN, ADEGAN.
Suara: edge-tts (suara beda per tokoh), sorot kata per kata, musik latar & efek dibuat prosedural.
Gambar: tools/drama/panggung.html dirender lewat Edge headless (Playwright), frame dikirim ke ffmpeg.
"""

import argparse
import asyncio
import base64
import hashlib
import importlib.util
import json
import subprocess
import sys
import time
import wave
from pathlib import Path

import edge_tts
import imageio_ffmpeg
import numpy as np
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
PANGGUNG = (ROOT / "tools" / "drama" / "panggung.html").as_uri()
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
SR, FPS = 24000, 30
JEDA_BARIS = 0.2


def muat(folder: Path):
    spec = importlib.util.spec_from_file_location("episode", folder / "drama" / "episode.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


async def tts(teks, suara, laju, nada, mp3: Path):
    kom = edge_tts.Communicate(teks, suara, rate=laju, pitch=nada, boundary="WordBoundary")
    kata = []
    with open(mp3, "wb") as f:
        async for p in kom.stream():
            if p["type"] == "audio":
                f.write(p["data"])
            elif p["type"] == "WordBoundary":
                kata.append(p["offset"] / 1e7)
    return kata


RASA = {"marah": "dengan marah dan keras", "sedih": "dengan sedih, suara bergetar", "takut": "dengan takut dan gugup",
        "sakit": "dengan lemah dan kesakitan, terputus-putus", "tekad": "dengan tegas dan penuh tekad",
        "senyum": "dengan hangat dan ramah", "kaget": "dengan terkejut"}


def tts_gemini(teks, T, ekspresi, wav: Path):
    """Suara Gemini TTS (GEMINI_API_KEY di .env). Tidak ada waktu per kata -> dibagi rata menurut panjang kata."""
    sys.path.insert(0, str(ROOT / "tools" / "drama"))
    import uji_suara_gemini as g
    gaya = "Ucapkan dalam bahasa Indonesia " + T.get("gaya", "dengan natural")
    if ekspresi in RASA:
        gaya += ", " + RASA[ekspresi]
    try:
        data = g.tts(g.env()["GEMINI_API_KEY"], teks, T["suara"], gaya, T.get("model", g.MODEL))
    except SystemExit as e:
        if "429" in str(e) and T.get("model") is None:  # kuota model utama habis -> coba model lite
            data = g.tts(g.env()["GEMINI_API_KEY"], teks, T["suara"], gaya, "gemini-3.8-flash-lite-tts")
        else:
            raise
    wav.write_bytes(data)
    pcm = ke_pcm(wav)
    d, kata_ = len(pcm) / SR, teks.split()
    bobot = [len(k) + 2 for k in kata_]
    t, hasil = 0.0, []
    for w in bobot:
        hasil.append(round(t, 3)); t += d * w / sum(bobot)
    return hasil


def ke_pcm(mp3: Path) -> np.ndarray:
    raw = subprocess.run([FFMPEG, "-v", "error", "-i", str(mp3), "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    pcm = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    keras = np.nonzero(np.abs(pcm) > .01)[0]
    return pcm[:keras[-1] + int(.06 * SR)] if len(keras) else pcm


def rapatkan(pcm, tempo, maks_jeda=.2):
    """Suara Gemini lambat & banyak jeda: pangkas hening panjang jadi maks_jeda dtk, lalu percepat (atempo)."""
    k = int(.02 * SR)
    sunyi = np.array([np.abs(pcm[i:i + k]).mean() < .006 for i in range(0, len(pcm), k)])
    simpan, lari = np.ones(len(sunyi), bool), 0
    for i, sy in enumerate(sunyi):
        lari = lari + 1 if sy else 0
        if lari * .02 > maks_jeda:
            simpan[i] = False
    pcm = np.concatenate([pcm[i * k:(i + 1) * k] for i in np.nonzero(simpan)[0]]) if simpan.any() else pcm
    if abs(tempo - 1) < .01:
        return pcm
    raw = subprocess.run([FFMPEG, "-v", "error", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"atempo={tempo:.3f}",
                          "-f", "s16le", "-ar", str(SR), "-ac", "1", "-"], input=(np.clip(pcm, -1, 1) * 32767).astype(np.int16).tobytes(),
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def ucapan(teks, pelafalan):
    for a, b in pelafalan.items():
        teks = teks.replace(a, b)
    return teks


def waktu_aksi(w, baris_t, dur):
    """Waktu aksi relatif adegan: angka detik, ('baris', i[, geser]) atau ('frac', k)."""
    if isinstance(w, (int, float)):
        return float(w)
    if w[0] == "baris":
        return baris_t[w[1]] + (w[2] if len(w) > 2 else 0)
    if w[0] == "frac":
        return w[1] * dur
    raise ValueError(w)


# ---------------- musik & efek prosedural ----------------
def musik(total, adegan_t, waktu_list, sr=SR):
    n = int(total * sr) + sr
    t = np.arange(n) / sr
    rng = np.random.default_rng(3)
    out = np.zeros(n, np.float32)
    # drone dua nada (A1 + E2) dengan denyut pelan, berganti nada tiap adegan
    akar = [55.0, 49.0, 58.27, 43.65]
    for i, (t0, t1) in enumerate(adegan_t):
        a, b = int(t0 * sr), min(n, int(t1 * sr) + sr // 2)
        tt = t[a:b]
        f = akar[i % len(akar)]
        gelap = waktu_list[i] in ("malam",)
        env = np.minimum(1, (tt - t0) / 1.2) * np.minimum(1, np.maximum(0, (t1 + .5 - tt)) / .6)
        lfo = .75 + .25 * np.sin(2 * np.pi * .18 * tt)
        sig = (np.sin(2 * np.pi * f * tt) * .5 + np.sin(2 * np.pi * f * 1.5 * tt) * .25 + np.sin(2 * np.pi * f * 2.01 * tt) * .12)
        out[a:b] += (sig * env * lfo * (.08 if gelap else .065)).astype(np.float32)
        # pukulan drum di awal adegan
        d = int(.9 * sr)
        if a + d < n:
            td = np.arange(d) / sr
            frek = 62 * np.exp(-td * 3) + 38
            drum = np.sin(2 * np.pi * np.cumsum(frek) / sr) * np.exp(-td * 5.5)
            drum += rng.normal(0, 1, d) * np.exp(-td * 40) * .25
            out[a:a + d] += (drum * .32).astype(np.float32)
    # angin stepa (noise disaring kasar)
    angin = np.convolve(rng.normal(0, 1, n), np.ones(80) / 80, mode="same")
    angin *= (.6 + .4 * np.sin(2 * np.pi * .07 * t)) * .05
    return out + angin.astype(np.float32)


def tulis_wav(path, pcm):
    pcm = np.clip(pcm, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((pcm * 32767).astype(np.int16).tobytes())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", type=Path)
    ap.add_argument("--pratinjau", type=float, nargs="*", default=None)
    ap.add_argument("--fps", type=int, default=FPS)
    ap.add_argument("--draf", action="store_true", help="suara sementara (edge-tts) untuk cek gambar tanpa memakai kuota Gemini; hasil diberi akhiran -draf")
    ap.add_argument("--gaya", choices=["clay", "komik"], default=None, help="panggung: clay (3D) atau komik (boneka kertas); bawaan dari GAYA di episode.py")
    a = ap.parse_args()
    folder = a.folder.resolve()
    ep = muat(folder)
    gaya = a.gaya or getattr(ep, "GAYA", "clay")
    panggung = (ROOT / "tools" / "komik" / "panggung.html").as_uri() if gaya == "komik" else PANGGUNG
    tokoh, pelaf = ep.TOKOH, getattr(ep, "PELAFALAN", {})
    if a.draf:
        tokoh = {k: {**{x: y for x, y in v.items() if x not in ("mesin", "gaya")}, "suara": "id-ID-ArdiNeural", "laju": "+10%"} for k, v in tokoh.items()}
    out_dir = folder / "shorts"
    cache = out_dir / "_cache"
    cache.mkdir(parents=True, exist_ok=True)

    # 0. hemat kuota Gemini (10 permintaan/hari): beberapa adegan direkam dalam SATU permintaan, lalu dipotong di jeda terpanjang
    if getattr(ep, "SUARA", "baris") == "adegan" and tokoh["narator"].get("mesin") == "gemini":
        TN = tokoh["narator"]
        antre = []
        for A in ep.ADEGAN:
            if not A.get("baris"):
                continue
            semua = " ".join(ucapan(b[1], pelaf) for b in A["baris"])
            sidik = hashlib.sha1(json.dumps([semua, TN["suara"], TN.get("laju"), TN.get("nada"), TN.get("gaya"), True, "adegan"]).encode()).hexdigest()[:12]
            if not (cache / f"{sidik}.wav").exists():
                antre.append((semua, cache / f"{sidik}.wav"))
        maks_kata, rombongan = getattr(ep, "KATA_PER_REKAMAN", 115), []
        for item in antre:
            if rombongan and sum(len(x[0].split()) for x in rombongan[-1]) + len(item[0].split()) <= maks_kata:
                rombongan[-1].append(item)
            else:
                rombongan.append([item])
        for ri, R in enumerate(rombongan):
            if len(R) == 1:
                continue  # direkam biasa di bawah
            print(f"  TTS rombongan {ri + 1}/{len(rombongan)}: {len(R)} adegan, {sum(len(x[0].split()) for x in R)} kata")
            f_r = cache / f"rombongan-{R[0][1].stem}.wav"
            tts_gemini("\n\n".join(x[0] for x in R), TN, None, f_r)
            pcm_r = ke_pcm(f_r)
            k = int(.02 * SR)
            sunyi = np.array([np.abs(pcm_r[i:i + k]).mean() < .006 for i in range(0, len(pcm_r), k)])
            jeda, awal = [], None  # (tengah_dtk, panjang_dtk)
            for i, sy in enumerate(list(sunyi) + [False]):
                if sy and awal is None:
                    awal = i
                elif not sy and awal is not None:
                    if (i - awal) * .02 >= .25:
                        jeda.append(((i + awal) / 2 * .02, (i - awal) * .02))
                    awal = None
            bobot = np.cumsum([len(x[0]) + 30 for x in R]).astype(float)
            total, batas = len(pcm_r) / SR, [0.0]
            for x in bobot[:-1] / bobot[-1]:
                c = x * total
                kand = [j for j in jeda if j[0] > batas[-1] + 1.0 and abs(j[0] - c) < 5.0]
                batas.append(max(kand, key=lambda j: j[1] - .35 * abs(j[0] - c))[0] if kand else c)
            batas.append(total)
            for (teks_a, f_a), b0, b1 in zip(R, batas, batas[1:]):
                tulis_wav(f_a, pcm_r[int(b0 * SR):int(b1 * SR)])
            print("   batas adegan (dtk):", [round(b, 1) for b in batas])

    # 1. suara per baris
    timeline_adegan, semua_baris, potongan, adegan_t = [], [], [], []
    t = 0.0
    for ai, A in enumerate(ep.ADEGAN):
        A = dict(A)
        aktor_dari_tokoh = {x["tokoh"]: x["id"] for x in A.get("aktor", [])}
        dongeng = getattr(ep, "SUARA", "baris") == "adegan"
        tr = A.get("jeda_awal", .15 if dongeng else .35)
        baris_t = []
        # mode dongeng: satu rekaman utuh per adegan (narator membacakan semuanya) -> tidak patah-patah
        irisan = None
        if getattr(ep, "SUARA", "baris") == "adegan" and A.get("baris"):
            TN = tokoh["narator"]
            semua = " ".join(ucapan(b[1], pelaf) for b in A["baris"])
            gem = TN.get("mesin") == "gemini"
            sidik = hashlib.sha1(json.dumps([semua, TN["suara"], TN.get("laju"), TN.get("nada"), TN.get("gaya"), gem, "adegan"]).encode()).hexdigest()[:12]
            f_adegan = cache / f"{sidik}.{'wav' if gem else 'mp3'}"
            if not f_adegan.exists():
                print(f"  TTS adegan {ai + 1}: {semua[:60]}")
                if gem:
                    tts_gemini(semua, TN, None, f_adegan)
                else:
                    for coba in range(10):
                        try:
                            asyncio.run(tts(semua, TN["suara"], TN.get("laju", "+0%"), TN.get("nada", "+0Hz"), f_adegan)); break
                        except edge_tts.exceptions.NoAudioReceived:
                            if coba == 9:
                                raise
                            time.sleep(2 + coba * 2)
            pcm_a = ke_pcm(f_adegan)
            if gem:
                # tempo otomatis: rekaman per adegan Charon lambat (±1,5 kata/dtk), rekaman rombongan sudah wajar (±2,4)
                pcm_a = rapatkan(pcm_a, 1.0)
                laju_kata = len(semua.split()) / max(.5, len(pcm_a) / SR)
                tempo = getattr(ep, "TEMPO", None) or float(np.clip(getattr(ep, "KATA_PER_DETIK", 2.45) / laju_kata, 1.0, 1.25))
                pcm_a = rapatkan(pcm_a, tempo)
            # batas antarbaris: proporsi jumlah huruf, digeser ke titik paling sunyi di sekitarnya
            bobot = np.cumsum([len(ucapan(b[1], pelaf)) + 8 for b in A["baris"]]).astype(float)
            batas = [0]
            jendela, langkah = int(.7 * SR), int(.02 * SR)
            for x in bobot[:-1] / bobot[-1]:
                c = int(x * len(pcm_a)); lo, hi = max(batas[-1] + langkah, c - jendela), min(len(pcm_a) - langkah, c + jendela)
                kand = range(lo, hi, langkah)
                batas.append(min(kand, key=lambda i: float(np.mean(np.abs(pcm_a[i:i + 4 * langkah]))) + abs(i - c) / len(pcm_a)) + 2 * langkah if len(kand) else c)
            batas.append(len(pcm_a))
            irisan = [pcm_a[batas[i]:batas[i + 1]] for i in range(len(A["baris"]))]
        for bi, b in enumerate(A.get("baris", [])):
            siapa, teks = b[0], b[1]
            ekspresi = b[2] if len(b) > 2 else None
            T = tokoh[siapa]
            ucap = ucapan(teks, pelaf)
            if irisan is not None:
                pcm = irisan[bi]; d = len(pcm) / SR
                kk, bb, tt = teks.split(), [len(k) + 2 for k in teks.split()], 0.0
                kata = []
                for w in bb:
                    kata.append(round(tt, 3)); tt += d * w / sum(bb)
                env = []
                for f in range(int(d * FPS) + 1):
                    sg = pcm[int(f * SR / FPS):int((f + 1) * SR / FPS)]
                    env.append(float(np.sqrt(np.mean(sg ** 2))) if len(sg) else 0.0)
                mx = max(env) or 1
                env = [round(e / mx, 3) for e in env]
                baris_t.append(tr)
                semua_baris.append({"t0": round(t + tr, 3), "t1": round(t + tr + d, 3), "tokoh": siapa, "teks": teks,
                                    "aktor": aktor_dari_tokoh.get(siapa), "ekspresi": ekspresi, "kata": kata, "env": env})
                potongan.append((t + tr, pcm))
                tr += d
                continue
            gemini = T.get("mesin") == "gemini"
            sidik = hashlib.sha1(json.dumps([ucap, T["suara"], T.get("laju", "+0%"), T.get("nada", "+0Hz")]
                                            + ([T.get("gaya"), b[2] if len(b) > 2 else None, "gemini"] if gemini else [])).encode()).hexdigest()[:12]
            mp3, js = cache / f"{sidik}.{'wav' if gemini else 'mp3'}", cache / f"{sidik}.json"
            if not mp3.exists() or not js.exists():
                print(f"  TTS  [{siapa}] {teks[:50]}")
                if gemini:
                    kata = tts_gemini(ucap, T, ekspresi, mp3)
                else:
                    for coba in range(10):
                        try:
                            kata = asyncio.run(tts(ucap, T["suara"], T.get("laju", "+0%"), T.get("nada", "+0Hz"), mp3))
                            break
                        except edge_tts.exceptions.NoAudioReceived:
                            if coba == 9:
                                raise
                            time.sleep(2 + coba * 2)
                js.write_text(json.dumps(kata), encoding="utf-8")
            kata = json.loads(js.read_text(encoding="utf-8"))
            pcm = ke_pcm(mp3)
            d = len(pcm) / SR
            # kata tampilan vs kata ucapan bisa beda jumlah -> skala indeks
            n_tampil = len(teks.split())
            if kata and len(kata) != n_tampil:
                kata = [kata[min(len(kata) - 1, int(i * len(kata) / n_tampil))] for i in range(n_tampil)]
            env = []
            for f in range(int(d * FPS) + 1):
                s = pcm[int(f * SR / FPS):int((f + 1) * SR / FPS)]
                env.append(float(np.sqrt(np.mean(s ** 2))) if len(s) else 0.0)
            mx = max(env) or 1
            env = [round(e / mx, 3) for e in env]
            baris_t.append(tr)
            semua_baris.append({"t0": round(t + tr, 3), "t1": round(t + tr + d, 3), "tokoh": siapa, "teks": teks,
                                "aktor": aktor_dari_tokoh.get(siapa), "ekspresi": ekspresi, "kata": kata, "env": env})
            potongan.append((t + tr, pcm))
            tr += d + (b[3] if len(b) > 3 else JEDA_BARIS)
        dur = max(A.get("min_durasi", 0), tr + A.get("jeda_akhir", .2 if dongeng else .45))
        A["aksi"] = [[round(waktu_aksi(w, baris_t, dur), 3), *rest] for w, *rest in A.get("aksi", [])]
        A["durasi"] = round(dur, 3)
        A.pop("baris", None)
        if A.get("gambar"):
            A["gambar"] = (folder / "gambar" / A["gambar"]).as_uri()
        timeline_adegan.append(A)
        adegan_t.append((t, t + dur))
        t += dur
    total = t
    print(f"Durasi total: {total:.1f} detik ({len(semua_baris)} baris dialog, {len(timeline_adegan)} adegan)")

    timeline = {"serial": ep.SERIAL, "episode": ep.EPISODE,
                "tokoh": {k: {"nama": v.get("nama"), "warna": v.get("warna"), "rupa": v.get("rupa", {})} for k, v in tokoh.items()},
                "adegan": timeline_adegan, "baris": semua_baris}
    (cache / "timeline.json").write_text(json.dumps(timeline, ensure_ascii=False), encoding="utf-8")

    # 2. audio
    if a.pratinjau is None:
        dialog = np.zeros(int(total * SR) + SR, np.float32)
        for t0, pcm in potongan:
            i = int(t0 * SR)
            dialog[i:i + len(pcm)] += pcm * .95
        bg = musik(total, adegan_t, [x.get("waktu", "siang") for x in timeline_adegan])[:len(dialog)]
        # ducking musik saat ada dialog
        duck = np.convolve((np.abs(dialog) > .02).astype(np.float32), np.ones(SR // 5) / (SR // 5), mode="same")
        mix = dialog + bg * (1 - .55 * np.clip(duck * 3, 0, 1))
        mix /= max(1e-6, np.max(np.abs(mix))) / .92
        wav = cache / "audio.wav"
        tulis_wav(wav, mix)

    # 3. gambar
    nama = getattr(ep, "NAMA_FILE", folder.name)
    if a.draf:
        nama += "-draf"
    if gaya != getattr(ep, "GAYA", "clay"):
        nama += f"-{gaya}"      # versi pembanding: jangan menimpa video utama
    mp4 = out_dir / f"{nama}.mp4"
    with sync_playwright() as p:
        br = p.chromium.launch(channel="msedge", headless=True,
                               args=["--use-angle=d3d11", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist",
                                     "--allow-file-access-from-files"])
        pg = br.new_page(viewport={"width": 1080, "height": 1920})
        pg.on("console", lambda m: m.type == "error" and print("  [browser]", m.text))
        pg.on("pageerror", lambda e: print("  [browser error]", e))
        pg.goto(panggung)
        pg.wait_for_function("window.siapPanggung === true", timeout=60000)
        pg.evaluate("tl => muat(tl)", timeline)
        if a.pratinjau is not None:
            for s in a.pratinjau:
                data = pg.evaluate(f"gambar({s}, .92)")
                f = folder / f"pratinjau-{'komik-' if gaya == 'komik' else ''}{s:05.1f}.jpg"
                f.write_bytes(base64.b64decode(data.split(",", 1)[1]))
                print("  ", f.name)
            br.close()
            return
        n = int(total * a.fps)
        tmp = mp4.with_suffix(".tmp.mp4")
        ff = subprocess.Popen([FFMPEG, "-y", "-v", "error", "-f", "image2pipe", "-framerate", str(a.fps), "-c:v", "mjpeg", "-i", "-",
                               "-i", str(cache / "audio.wav"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "25", "-maxrate", "2500k", "-bufsize", "5000k",
                               "-preset", "medium", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(tmp)],
                              stdin=subprocess.PIPE)
        mulai = time.time()
        try:
            for i in range(n):
                data = pg.evaluate(f"gambar({i / a.fps})")
                ff.stdin.write(base64.b64decode(data.split(",", 1)[1]))
                if i % 150 == 0:
                    el = time.time() - mulai
                    print(f"  frame {i}/{n}  ({el:.0f}s, sisa ~{el / max(i, 1) * (n - i):.0f}s)", flush=True)
            ff.stdin.close()
            if ff.wait() != 0:
                raise SystemExit("ffmpeg gagal")
        except BaseException:
            ff.kill(); tmp.unlink(missing_ok=True); raise
        br.close()
    tmp.replace(mp4)
    # SRT
    def st(s):
        ms = int(round(s * 1000)); return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"
    srt = "\n".join(f"{i + 1}\n{st(b['t0'])} --> {st(b['t1'])}\n{(tokoh[b['tokoh']].get('nama') + ': ') if tokoh[b['tokoh']].get('nama') else ''}{b['teks']}\n"
                    for i, b in enumerate(semua_baris))
    mp4.with_suffix(".srt").write_text(srt, encoding="utf-8")
    print(f"Selesai: {mp4} ({mp4.stat().st_size / 1e6:.1f} MB, {total:.1f} s, render {time.time() - mulai:.0f}s)")


if __name__ == "__main__":
    main()
