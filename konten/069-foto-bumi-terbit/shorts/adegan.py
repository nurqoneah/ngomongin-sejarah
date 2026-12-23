"""Shorts ±88 detik: Earthrise, foto Bumi terbit yang nyaris kelewatan (Apollo 8, 24 Desember 1968).

Tren pemicu: supermoon malam Natal, 24 Desember 2026.
Bumi, Bulan, kawah, dan kabin digambar sendiri secara prosedural (ilustrasi, bukan foto NASA). Tanpa wajah tokoh.
Waktu animasi memakai waktu kata dari TTS: w(c, "kata") = detik kata itu mulai diucapkan.
"""

import json
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import peta_data as pd
import shorts_engine as se
from shorts_engine import MERAH, PUTIH, TINTA, W, H, KUNING, Adegan, Peta, back_out, clamp, lerp

NAMA_FILE = "foto-bumi-terbit-shorts"
SUARA = "id-ID-ArdiNeural"
KECEPATAN = "+15%"
NADA = "-2Hz"
JUDUL = "FOTO 24 DESEMBER 1968"

MASKOT = Path(__file__).resolve().parents[3] / "branding" / "maskot.png"
KREM = (250, 238, 205)
COKLAT = (120, 80, 45)
BIRU = (30, 70, 130)
HIJAU_TUA = (30, 110, 60)
MERAH_CAP = (200, 30, 25)
MERAH_TUA = (170, 30, 20)
TERANG = (255, 235, 190)
ABU = (90, 70, 50)
ES = (170, 215, 245)
EMAS = (232, 180, 60)
KUNING_MUDA = (255, 232, 140)
MERAH_MUDA = (255, 205, 195)

# ------------------------------------------------------------------ pengaman PIL (kotak terbalik)


def _kotak(box):
    if len(box) == 2:
        (x0, y0), (x1, y1) = box
    else:
        x0, y0, x1, y1 = box
    x0, x1 = sorted((int(round(x0)), int(round(x1))))
    y0, y1 = sorted((int(round(y0)), int(round(y1))))
    return [x0, y0, max(x1, x0 + 1), max(y1, y0 + 1)]


_rr_asli = ImageDraw.ImageDraw.rounded_rectangle
_el_asli = ImageDraw.ImageDraw.ellipse
_re_asli = ImageDraw.ImageDraw.rectangle


def _rr_aman(self, xy, radius=0, *args, **kw):
    b = _kotak(xy)
    r = int(min(radius, (b[2] - b[0]) // 2 - 1, (b[3] - b[1]) // 2 - 1))
    if r < 1:
        return _re_asli(self, b, kw.get("fill", args[0] if args else None), kw.get("outline"), kw.get("width", 1))
    return _rr_asli(self, b, r, *args, **kw)


def _el_aman(self, xy, *args, **kw):
    return _el_asli(self, _kotak(xy), *args, **kw)


def _re_aman(self, xy, *args, **kw):
    return _re_asli(self, _kotak(xy), *args, **kw)


ImageDraw.ImageDraw.rounded_rectangle = _rr_aman
ImageDraw.ImageDraw.ellipse = _el_aman
ImageDraw.ImageDraw.rectangle = _re_aman

print("  menyiapkan peta Nusantara...")
NUS = Peta(88, 145, -42, 42, 26, [], [(1, 101, 2), (-1, 114, 2), (-3.5, 138, 2)], seed=69, darat=pd.SEMUA)
JAKARTA = (-6.2, 106.8)


# ------------------------------------------------------------------ helper

def cam(peta, lat, lon, zoom):
    x, y = peta.px(lat, lon)
    return (x, y, zoom)


def besar(d, xy, isi, uk, warna=PUTIH, alpha=1.0, stroke=9, sw=(0, 0, 0)):
    se.teks(d, xy, isi, uk, warna, nama_font="caption", stroke=stroke, stroke_warna=sw, alpha=alpha)


def kecil(d, xy, isi, uk=40, alpha=1.0, warna=TERANG):
    se.teks(d, xy, isi, uk, warna, nama_font="ui", alpha=alpha, stroke=4, stroke_warna=(0, 0, 0))


def hdr(img, sub="", alpha=1.0):
    se.header(img, JUDUL, sub, alpha)


def skl(c, mulai, lama=0.1):
    return back_out((c.t / c.d - mulai) / lama)


def cap(img, cx, cy, isi, alpha=1.0, skala=1.0, sudut=-12, warna=MERAH_CAP, uk=96):
    """Stempel miring."""
    if alpha <= 0.01 or skala <= 0.01:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lap)
    f = se.font("caption", int(uk * skala) + 1)
    lw = f.getlength(isi) + 70 * skala
    lh = uk * skala * 1.5
    dl.rounded_rectangle((cx - lw / 2, cy - lh / 2, cx + lw / 2, cy + lh / 2), 18, fill=(250, 240, 215, 235),
                         outline=warna + (255,), width=max(3, int(10 * skala)))
    dl.text((cx, cy), isi, font=f, fill=warna, anchor="mm")
    lap = lap.rotate(sudut, center=(cx, cy), resample=Image.BICUBIC)
    se.tempel(img, lap, alpha)


_CACHE = {}


def gradien(atas, bawah, sampai=H):
    kunci = (atas, bawah, sampai)
    if kunci not in _CACHE:
        k = np.clip(np.arange(H, dtype=np.float32) / sampai, 0, 1)[:, None, None]
        arr = np.array(atas, np.float32) * (1 - k) + np.array(bawah, np.float32) * k
        arr = np.repeat(arr, W, axis=1)
        _CACHE[kunci] = Image.fromarray(arr.astype(np.uint8), "RGB").convert("RGBA")
    return _CACHE[kunci].copy()


def latar(atas=(24, 30, 70), bawah=(10, 10, 24), gl=(255, 200, 120), kuat=0.45, gy=900):
    img = gradien(atas, bawah, sampai=1500)
    se.glow(img, 540, gy, 560, gl, kuat)
    return img


def titik(img, kamera, peta, ll, warna=MERAH, r=15, denyut=0.0):
    x, y = kamera.layar(*peta.px(*ll))
    if denyut:
        se.glow(img, x, y, 150, (255, 210, 110), denyut)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse((x - r, y - r, x + r, y + r), fill=warna + (255,), outline=PUTIH + (255,), width=4)
    return x, y


def balon(img, cx, cy, isi, warna=KREM, alpha=1.0, s=1.0, ekor=1, uk=44, tinta=TINTA):
    """Balon ucapan."""
    if alpha <= 0.01 or s <= 0.01:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    f = se.font("caption", int(uk * s) + 1)
    lw = f.getlength(isi) + 60 * s
    lh = uk * s * 1.9
    d.rounded_rectangle((cx - lw / 2, cy - lh / 2, cx + lw / 2, cy + lh / 2), int(lh / 2.4), fill=warna + (245,),
                        outline=(60, 40, 25, 255), width=4)
    ex = cx + ekor * lw * 0.2
    if ekor:
        d.polygon([(ex - 16 * s, cy + lh / 2 - 3), (ex + 16 * s, cy + lh / 2 - 3), (ex + ekor * 10 * s, cy + lh / 2 + 34 * s)],
                  fill=warna + (245,), outline=(60, 40, 25, 255))
        d.line((ex - 13 * s, cy + lh / 2 - 3, ex + 13 * s, cy + lh / 2 - 3), fill=warna + (255,), width=6)
    d.text((cx, cy), isi, font=f, fill=tinta, anchor="mm")
    se.tempel(img, lap, alpha)


# ------------------------------------------------------------------ sinkron ke kata

_WAKTU = {}


def w(c, kata, ke=1):
    """Detik lokal saat `kata` (awalan, huruf kecil) ke-n mulai diucapkan di adegan ini."""
    i = ADEGAN.index(c.adegan)
    if i not in _WAKTU:
        js = Path(__file__).parent / "_cache" / f"{i:02}-{c.adegan.nama}.json"
        _WAKTU[i] = json.loads(js.read_text(encoding="utf-8"))["kata"]
    n = 0
    for k in _WAKTU[i]:
        if k["teks"].lower().startswith(kata):
            n += 1
            if n == ke:
                return k["mulai"]
    raise ValueError(f"kata {kata!r} ke-{ke} tidak ada di adegan {c.adegan.nama}")


def pw(c, mulai, lama=0.25):
    return se.prog(c.t, mulai - 0.05, mulai - 0.05 + lama)


def sk(c, mulai, lama=0.35):
    return back_out((c.t - mulai + 0.05) / lama)


_MASKOT = None


def maskot():
    global _MASKOT
    if _MASKOT is None and MASKOT.exists():
        m = Image.open(MASKOT).convert("RGBA").crop((140, 90, 940, 870))
        _MASKOT = m.resize((380, int(380 * m.height / m.width)), Image.LANCZOS)
    return _MASKOT


# ------------------------------------------------------------------ Bumi, Bulan, bintang (prosedural)

def _bola(r, seed):
    """Koordinat bola: mask, z, dan bidang noise yang digeser supaya terasa melengkung."""
    n = 2 * r
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    x, y = (xx - r + .5) / r, (yy - r + .5) / r
    rr = x * x + y * y
    z = np.sqrt(np.clip(1 - rr, 0, 1))
    tepi = np.clip((1 - np.sqrt(rr)) * r, 0, 1)
    return x, y, z, tepi


def _ambil(tekstur, x, y, z):
    n = tekstur.shape[0]
    u = np.arcsin(np.clip(x, -1, 1)) / math.pi + .5
    v = np.arcsin(np.clip(y, -1, 1)) / math.pi + .5
    return tekstur[np.clip((v * n).astype(int), 0, n - 1), np.clip((u * n).astype(int), 0, n - 1)]


def _buat_bumi(r=330, warna=True):
    x, y, z, tepi = _bola(r, 5)
    darat = _ambil(se.fbm(900, 900, 260, 21), x, y, z)
    awan = _ambil(se.fbm(900, 900, 170, 77), x, y, z) * .65 + _ambil(se.fbm(900, 900, 60, 91), x, y, z) * .35
    laut = np.array((22, 82, 170), np.float32)
    tanah = np.array((150, 112, 66), np.float32)
    k = np.clip((darat - .54) * 18, 0, 1)[..., None]
    rgb = laut * (1 - k) + tanah * k
    aw = np.clip((awan - .5) * 6, 0, 1)[..., None]
    kutub = np.clip((np.abs(y) - .86) * 9, 0, 1)[..., None]
    aw = np.maximum(aw, kutub)
    rgb = rgb * (1 - aw) + np.array((248, 250, 255), np.float32) * aw
    pinggir = np.clip(1 - z, 0, 1)[..., None] ** 3
    rgb = rgb * (1 - .5 * pinggir) + np.array((140, 195, 255), np.float32) * .5 * pinggir
    sinar = np.clip((x * .25 - y * .85 + z * .30) * 2.6 + .35, .035, 1)[..., None]
    rgb = rgb * sinar
    if not warna:
        g = rgb @ np.array((.3, .59, .11), np.float32)
        rgb = np.repeat(g[..., None], 3, axis=2)
    a = np.dstack([np.clip(rgb, 0, 255), tepi * 255]).astype(np.uint8)
    return Image.fromarray(a, "RGBA")


def _kawah(arr, cx, cy, rx, ry, kuat):
    h, wd = arr.shape
    x0, x1 = max(0, int(cx - rx * 1.4)), min(wd, int(cx + rx * 1.4))
    y0, y1 = max(0, int(cy - ry * 1.4)), min(h, int(cy + ry * 1.4))
    if x1 - x0 < 2 or y1 - y0 < 2:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    u, v = (xx - cx) / rx, (yy - cy) / ry
    q = np.sqrt(u * u + v * v)
    dalam = np.clip((1 - q) * 5, 0, 1)
    bibir = np.exp(-((q - 1.02) / .13) ** 2)
    arr[y0:y1, x0:x1] += kuat * (dalam * (v * .75 + u * .3 - .22) + bibir * (-v * .5 + .28))


def _buat_bulan(r=430):
    n = 2 * r
    x, y, z, tepi = _bola(r, 1)
    t = 178 + (se.fbm(n, n, 260, 8) - .5) * 190 + (se.fbm(n, n, 40, 3) - .5) * 40
    rng = random.Random(4)
    for _ in range(150):
        rr = rng.choice([8, 12, 16, 24, 38, 60]) * rng.uniform(.7, 1.2)
        a, m = rng.uniform(0, 6.28), math.sqrt(rng.random()) * .93
        _kawah(t, r + math.cos(a) * m * r, r + math.sin(a) * m * r, rr, rr, 62)
    t = t * np.clip(.35 + .75 * z, 0, 1)
    rgb = np.dstack([t * 1.0, t * .97, t * .90])
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), tepi * 255]).astype(np.uint8), "RGBA")


TW, TH = 1500, 1000


def _buat_tanah():
    """Permukaan Bulan dari orbit: cakrawala sedikit melengkung, kawah makin gepeng ke arah cakrawala."""
    rng = random.Random(11)
    a, b = se.fbm(TH, TW, 240, 31), se.fbm(TH, TW, 22, 41)
    t = 138 + (a - .5) * 110 + (b - .5) * 46
    for _ in range(260):
        f = rng.random() ** 1.7
        y = 40 + f * (TH - 40)
        s = (.12 + f) * rng.choice([14, 20, 30, 46, 90])
        _kawah(t, rng.uniform(0, TW), y, s * 1.5, s * (.35 + .4 * f), 74)
    yy, xx = np.mgrid[0:TH, 0:TW].astype(np.float32)
    t *= .62 + .5 * np.clip(yy / 420, 0, 1)
    garis = 34 + ((xx - TW / 2) / (TW / 2)) ** 2 * 60 + (a[60] - .5)[None, :] * 26
    m = np.clip(yy - garis, 0, 1)
    rgb = np.dstack([t * 1.0, t * .95, t * .86])
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), m * 255]).astype(np.uint8), "RGBA")


print("  menggambar Bumi dan Bulan...")
BUMI, BUMI_BW = _buat_bumi(), _buat_bumi(warna=False)
BULAN = _buat_bulan()
TANAH = _buat_tanah()
TANAH_BW = Image.merge("RGBA", [TANAH.convert("L")] * 3 + [TANAH.getchannel("A")])
BIRU_LANGIT = (120, 190, 255)
_UKURAN = {}


_HALO = {}


def _glow_halus(img, x, y, r, warna=(255, 220, 120), kuat=1.0):
    """Cahaya radial tanpa garis tepi (pengganti se.glow yang bertingkat)."""
    if r < 2 or kuat <= .01:
        return
    n = 256
    if "a" not in _HALO:
        yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
        q = np.sqrt((xx - n / 2 + .5) ** 2 + (yy - n / 2 + .5) ** 2) / (n / 2)
        _HALO["a"] = np.clip(1 - q, 0, 1) ** 1.6
    a = Image.fromarray(np.clip(_HALO["a"] * 200 * kuat, 0, 255).astype(np.uint8)).resize((int(2 * r), int(2 * r)), Image.BICUBIC)
    lap = Image.new("RGBA", img.size, tuple(warna) + (0,))
    m = Image.new("L", img.size, 0)
    m.paste(a, (int(x - r), int(y - r)))
    lap.putalpha(m)
    img.alpha_composite(lap)


se.glow = _glow_halus


def bola(img, sumber, cx, cy, r, alpha=1.0):
    r = int(r)
    if r < 2 or alpha <= .01:
        return
    kunci = (id(sumber), r)
    if kunci not in _UKURAN:
        if len(_UKURAN) > 60:
            _UKURAN.clear()
        _UKURAN[kunci] = sumber.resize((2 * r, 2 * r), Image.LANCZOS)
    lap = _UKURAN[kunci]
    x, y = int(cx - r), int(cy - r)
    ptg = (max(0, -x), max(0, -y), min(lap.width, img.width - x), min(lap.height, img.height - y))
    if ptg[2] <= ptg[0] or ptg[3] <= ptg[1]:
        return
    se.tempel(img, lap.crop(ptg), alpha, (x + ptg[0], y + ptg[1]))


_rb = random.Random(9)
BINTANG = [(_rb.uniform(0, W), _rb.uniform(0, H), _rb.choice([1, 1, 2, 2, 3]), _rb.uniform(0, 6)) for _ in range(230)]


def angkasa(t, atas=(5, 7, 20), bawah=(12, 16, 38)):
    img = gradien(atas, bawah)
    d = ImageDraw.Draw(img, "RGBA")
    for x, y, r, f in BINTANG:
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, int(150 + 90 * math.sin(t * 2 + f))))
    return img


def pemandangan(t, x_bumi, y_bumi, r_bumi, y_tanah, geser=0, bw=False, lebar=W, tinggi=H, alpha_bumi=1.0):
    """Bumi di atas cakrawala Bulan. Bumi digambar dulu, tanah Bulan menutupi bagian bawahnya."""
    img = angkasa(t, (0, 0, 0), (0, 0, 0)).crop((0, 0, lebar, tinggi))
    if not bw:
        se.glow(img, x_bumi, y_bumi, r_bumi * 2.0, (70, 130, 255), .55 * alpha_bumi)
    bola(img, BUMI_BW if bw else BUMI, x_bumi, y_bumi, r_bumi, alpha_bumi)
    tn = TANAH_BW if bw else TANAH
    x0 = int((TW - lebar) / 2 + geser) % max(1, TW - lebar)
    b = tn.crop((x0, 0, x0 + lebar, min(TH, max(1, tinggi - int(y_tanah)))))
    img.alpha_composite(b, (0, int(y_tanah)))
    return img


def kapal(img, cx, cy, s=1.0, sudut=0.0, alpha=1.0, api=0.0):
    """Modul komando + modul servis Apollo, menghadap kanan."""
    if alpha <= .01:
        return
    n = int(460 * s)
    lap = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    m = n / 2

    def P(*p):
        return [(m + a * s, m + b * s) for a, b in p]
    if api > 0:
        d.polygon(P((-150, -20), (-150, 20), (-150 - 70 * api, 0)), fill=(255, 190, 80, 230))
    d.polygon(P((-108, -14), (-108, 14), (-152, 36), (-152, -36)), fill=(110, 112, 122, 255), outline=(30, 30, 40, 255))
    d.rectangle(P((-108, -58), (62, 58)), fill=(196, 200, 210, 255), outline=(30, 30, 40, 255), width=max(2, int(4 * s)))
    for y in (-30, 0, 30):
        d.line(P((-104, y), (58, y)), fill=(150, 154, 166, 255), width=max(1, int(3 * s)))
    d.rectangle(P((-64, -58), (-10, 58)), fill=(232, 234, 240, 255))
    d.polygon(P((62, -58), (62, 58), (140, 16), (140, -16)), fill=(168, 172, 184, 255), outline=(30, 30, 40, 255))
    d.polygon(P((84, -26), (104, -18), (104, 0), (84, 0)), fill=(30, 50, 90, 255))
    if sudut:
        lap = lap.rotate(sudut, resample=Image.BICUBIC)
    se.tempel(img, lap, alpha, (int(cx - n / 2), int(cy - n / 2)))


def helm(img, cx, cy, s=1.0, warna=BIRU, alpha=1.0):
    """Helm astronaut dengan kaca gelap (tanpa wajah)."""
    if alpha <= .01 or s <= .02:
        return
    lap = Image.new("RGBA", (int(320 * s) + 2, int(330 * s) + 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)

    def B(a, b, c_, e):
        return (a * s, b * s, c_ * s, e * s)
    g = max(2, int(5 * s))
    d.rounded_rectangle(B(26, 224, 294, 420), 60 * s, fill=(225, 228, 236, 255), outline=(40, 40, 50, 255), width=g)
    d.rectangle(B(30, 268, 290, 292), fill=warna + (255,))
    d.ellipse(B(50, 16, 270, 240), fill=(240, 242, 248, 255), outline=(40, 40, 50, 255), width=g)
    d.rounded_rectangle(B(78, 70, 242, 190), 56 * s, fill=(18, 26, 50, 255), outline=(150, 156, 170, 255), width=g)
    d.ellipse(B(100, 86, 146, 116), fill=(130, 180, 240, 200))
    se.tempel(img, lap, alpha, (int(cx - 160 * s), int(cy - 165 * s)))


def kamera_foto(img, cx, cy, s=1.0, alpha=1.0, sudut=0):
    if alpha <= .01 or s <= .02:
        return
    n = int(420 * s) + 2
    lap = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)

    def B(a, b, c_, e):
        return (a * s, b * s, c_ * s, e * s)
    g = max(2, int(5 * s))
    d.rounded_rectangle(B(60, 130, 210, 300), 18 * s, fill=(60, 62, 72, 255), outline=(220, 224, 235, 255), width=g)
    d.rounded_rectangle(B(20, 140, 66, 290), 10 * s, fill=(160, 164, 176, 255), outline=(220, 224, 235, 255), width=g)
    d.rectangle(B(210, 160, 350, 272), fill=(34, 36, 44, 255), outline=(220, 224, 235, 255), width=g)
    d.rectangle(B(350, 146, 384, 286), fill=(80, 130, 200, 255), outline=(220, 224, 235, 255), width=g)
    d.rectangle(B(100, 104, 160, 130), fill=(60, 62, 72, 255), outline=(220, 224, 235, 255), width=g)
    if sudut:
        lap = lap.rotate(sudut, resample=Image.BICUBIC)
    se.tempel(img, lap, alpha, (int(cx - n / 2), int(cy - n / 2)))


def film(img, cx, cy, isi, warna, s=1.0, alpha=1.0, sudut=0):
    if alpha <= .01 or s <= .02:
        return
    lw, lh = int(330 * s), int(210 * s)
    lap = Image.new("RGBA", (lw + 40, lh + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    d.rounded_rectangle((20, 20, 20 + lw, 20 + lh), 24 * s, fill=(42, 42, 50, 255), outline=PUTIH + (255,), width=max(2, int(6 * s)))
    for i in range(6):
        for y in (34, 20 + 210 - 34):
            x = 20 + (24 + i * 50) * s
            d.rectangle((x, 20 + (y - 20) * s, x + 28 * s, 20 + y * s), fill=(235, 235, 240, 255))
    d.rectangle((20, 20 + 55 * s, 20 + lw, 20 + 155 * s), fill=warna + (255,))
    d.text((20 + lw / 2, 20 + 105 * s), isi, font=se.font("caption", int(48 * s) + 1), fill=PUTIH, anchor="mm",
           stroke_width=int(5 * s), stroke_fill=(0, 0, 0))
    if sudut:
        lap = lap.rotate(sudut, resample=Image.BICUBIC, expand=True)
    se.tempel(img, lap, alpha, (int(cx - lap.width / 2), int(cy - lap.height / 2)))


def jendela(img, isi, cx, cy, sorot=0.0):
    """Tempel pemandangan `isi` sebagai jendela kabin (sudut bulat, bingkai logam)."""
    lw, lh = isi.size
    x0, y0 = int(cx - lw / 2), int(cy - lh / 2)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle((x0 - 34, y0 - 34, x0 + lw + 34, y0 + lh + 34), 110, fill=(104, 110, 124, 255), outline=(30, 32, 40, 255), width=6)
    if sorot > 0:
        d.rounded_rectangle((x0 - 40, y0 - 40, x0 + lw + 40, y0 + lh + 40), 116, outline=KUNING + (int(255 * sorot),), width=14)
    m = Image.new("L", isi.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, lw - 1, lh - 1), 80, fill=255)
    img.paste(isi.convert("RGB"), (x0, y0), m)
    d.rounded_rectangle((x0, y0, x0 + lw, y0 + lh), 80, outline=(30, 32, 40, 255), width=8)
    for a in (-1, 1):
        for b in (-1, 1):
            x, y = cx + a * (lw / 2 + 4), cy + b * (lh / 2 + 4)
            d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(60, 64, 74, 255))


def kabin():
    kunci = "kabin"
    if kunci not in _CACHE:
        img = gradien((56, 62, 78), (22, 25, 34))
        d = ImageDraw.Draw(img, "RGBA")
        rng = random.Random(3)
        for y in range(1060, 1900, 70):
            for x in range(50, 1050, 70):
                c = rng.choice([(90, 96, 112), (90, 96, 112), (110, 116, 130), (180, 120, 50), (70, 130, 90)])
                d.rounded_rectangle((x, y, x + 42, y + 42), 8, fill=c + (90,))
        for x in (30, 1050):
            d.line((x, 360, x, 1900), fill=(90, 96, 112, 160), width=8)
        _CACHE[kunci] = img
    return _CACHE[kunci].copy()


def bidik(d, x0, y0, x1, y1, warna=PUTIH, alpha=1.0, g=12, p=90):
    c = warna + (int(255 * alpha),)
    for x, sx in ((x0, 1), (x1, -1)):
        for y, sy in ((y0, 1), (y1, -1)):
            d.line((x, y, x + sx * p, y), fill=c, width=g)
            d.line((x, y, x, y + sy * p), fill=c, width=g)


def kilat(img, c, mulai, lama=.35):
    k = (c.t - mulai) / lama
    if 0 <= k < 1:
        se.tint(img, (255, 255, 255), .9 * (1 - k))


def cetak(img, isi, cx, cy, s, alpha, sudut=0.0, tulisan=""):
    """Foto tercetak berbingkai putih."""
    if alpha <= .01 or s <= .02:
        return
    lw, lh = int(isi.width * s), int(isi.height * s)
    b = int(34 * s) + 2
    lap = Image.new("RGBA", (lw + 2 * b, lh + 2 * b + int(80 * s)), (252, 250, 244, 255))
    lap.paste(isi.convert("RGB").resize((lw, lh), Image.BICUBIC), (b, b))
    if tulisan:
        ImageDraw.Draw(lap).text((lap.width / 2, lh + b + 48 * s), tulisan, font=se.font("tangan", int(50 * s) + 1), fill=TINTA, anchor="mm")
    if sudut:
        lap = lap.rotate(sudut, resample=Image.BICUBIC, expand=True)
    se.tempel(img, lap, alpha, (int(cx - lap.width / 2), int(cy - lap.height / 2)))


# ------------------------------------------------------------------ adegan

def a_hook(c):
    t1, t2, t3 = w(c, "lagi"), w(c, "tanggal"), w(c, "nyaris")
    a1 = 1 - pw(c, t1)
    z = .06 * se.ease_out(c.t / 1.2)
    b = pw(c, t1) * (1 - pw(c, t2))
    if c.t < t1 + .2 or c.t >= t3 - .05:
        y = 830 - 14 * c.t if c.t < t1 + .2 else 860
        img = pemandangan(c.t, 540, y, 215 * (1 + z), 990, geser=c.t * 6)
        d = ImageDraw.Draw(img, "RGBA")
        g = back_out(c.t / .25) if c.t < t1 + .2 else 1
        bidik(d, 110 - 30 * (1 - g), 580, 970 + 30 * (1 - g), 1290, PUTIH, 1)
        if c.t < t1 + .2:
            s = .9 + .1 * back_out(c.t / .3)
            besar(d, (540, 408), "FOTO INI", int(108 * s), PUTIH, stroke=14, alpha=a1)
            besar(d, (540, 512), "HAMPIR GAGAL", int(106 * s), KUNING, stroke=15, alpha=a1)
            if int(c.t * 2.5) % 2 == 0:
                d.ellipse((880, 1215, 920, 1255), fill=(235, 40, 40, 255))
        else:
            besar(d, (540, 450), "NYARIS KELEWATAN", int(88 * sk(c, t3)) + 1, KUNING, stroke=14)
    else:
        img = angkasa(c.t, (10, 14, 40), (30, 34, 70))
        if b > 0:
            se.glow(img, 540, 850, 560, (255, 236, 180), .9 * b)
            bola(img, BULAN, 540, 850, 330 * (.7 + .3 * sk(c, t1)), b)
            d = ImageDraw.Draw(img, "RGBA")
            besar(d, (540, 430), "SUPERMOON", int(134 * sk(c, w(c, "supermoon"))) + 1, KUNING, alpha=b * pw(c, w(c, "supermoon")), stroke=15)
            cap(img, 540, 1260, "24 DESEMBER 2026", b * pw(c, w(c, "supermoon") + .25), sk(c, w(c, "supermoon") + .25), sudut=-4, uk=74)
        e = pw(c, t2)
        if e > 0:
            to = w(c, "muterin") - .7
            bola(img, BULAN, 540, 880, 250, e)
            d = ImageDraw.Draw(img, "RGBA")
            d.ellipse((180, 520, 900, 1240), outline=(255, 255, 255, int(130 * e)), width=5)
            sdt = -2.2 + (c.t - t2) * 1.0
            kapal(img, 540 + 360 * math.cos(sdt), 880 + 360 * math.sin(sdt), .62, -math.degrees(sdt) - 90, e)
            d = ImageDraw.Draw(img, "RGBA")
            besar(d, (540, 430), "24 DESEMBER 1968", int(92 * sk(c, t2)) + 1, KUNING, alpha=e, stroke=14)
            cap(img, 540, 1290, "3 ORANG DI SANA", pw(c, to), sk(c, to), sudut=-4, uk=76)
    hdr(img, "Kisah di balik foto paling terkenal dari Bulan")
    return img


def a_berangkat(c):
    img = angkasa(c.t)
    tb = w(c, "apollo")
    bola(img, BUMI, 170, 1230, 250)
    bola(img, BULAN, 890, 640, 105)
    d = ImageDraw.Draw(img, "RGBA")
    jalur = [(170 + 700 * f + 40 * math.sin(f * 3.1), 1230 - 590 * f - 150 * math.sin(f * 3.1416)) for f in [i / 40 for i in range(41)]]
    jalur = [p for p in jalur if math.hypot(p[0] - 170, p[1] - 1230) > 262 and math.hypot(p[0] - 890, p[1] - 640) > 122]
    k = se.prog(c.t, tb, c.d - .3)
    if k > 0.01:
        se.garis_putus(d, jalur, k, KUNING, tebal=8, panah=False)
        (x, y), (dx, dy) = se.titik_di_jalur(jalur, k)
        kapal(img, x, y, .6, -math.degrees(math.atan2(dy, dx)), 1, api=.6 + .4 * math.sin(c.t * 30))
    d = ImageDraw.Draw(img, "RGBA")
    tn = w(c, "frank")
    besar(d, (540, 430), "APOLLO 8", int(140 * sk(c, .1)) + 1, KUNING, alpha=1, stroke=15)
    tj = w(c, "belum")
    a = 1 - pw(c, tj)
    for i, (nm, kata, wr) in enumerate((("Frank Borman", "frank", MERAH), ("Jim Lovell", "jim", BIRU), ("Bill Anders", "bill", HIJAU_TUA))):
        m = w(c, kata)
        x = 215 + i * 325
        if pw(c, m) * a > 0:
            helm(img, x, 900, .85 * sk(c, m), wr, pw(c, m) * a)
            se.kartu(img, x, 1080, nm, "", wr, alpha=pw(c, m) * a, tiang=False, skala=1.12 * sk(c, m))
    cap(img, 560, 1290, "TERJAUH DALAM SEJARAH", pw(c, tj), sk(c, tj), sudut=-4, uk=60)
    hdr(img, "Desember 1968")
    return img


def a_balik(c):
    img = angkasa(c.t)
    tp = w(c, "kontak")
    bola(img, BUMI, 130, 900, 90)
    cx, cy, R = 640, 860, 300
    sdt = math.pi * 1.02 + (c.t / tp) * 2.6
    if c.t > tp:
        sdt = math.pi * 1.02 + 2.6 + (c.t - tp) * .55
    kx, ky = cx + R * 1.24 * math.cos(sdt), cy + R * 1.24 * math.sin(sdt)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse((cx - R * 1.24, cy - R * 1.24, cx + R * 1.24, cy + R * 1.24), outline=(255, 255, 255, 120), width=5)
    putus = pw(c, tp)
    if putus < 1:
        for i in range(8):
            f = (i / 8 + c.t * .5) % 1
            x, y = lerp(220, kx - 40, f), lerp(900, ky, f)
            d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(120, 230, 255, int(255 * (1 - putus))))
    else:
        for i in range(4):
            x = 250 + i * 32
            d.ellipse((x - 9, 891, x + 9, 909), fill=(255, 80, 70, 255))
    bola(img, BULAN, cx, cy, R)
    kapal(img, kx, ky, .6, -math.degrees(sdt) - 90)
    d = ImageDraw.Draw(img, "RGBA")
    se.kartu(img, 135, 1070, "Bumi", "", BIRU, tiang=False, skala=1.2)
    besar(d, (540, 430), "ORBIT BULAN" if putus < .5 else "KONTAK PUTUS!", int(100 * (1 if putus < .5 else sk(c, tp))) + 1,
          KUNING if putus < .5 else (255, 90, 80), stroke=14)
    cap(img, 640, 860, "NGGAK ADA SINYAL", putus, sk(c, tp), sudut=-6, uk=62)
    hdr(img, "24 Desember 1968")
    return img


def a_tugas(c):
    tb = w(c, "motret", 2)
    img = pemandangan(c.t, 0, 0, 0, 380, geser=c.t * 40, alpha_bumi=0)
    # tanah penuh layar: lanjutkan ke bawah
    a = 1 - pw(c, tb)
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle((0, 1375, W, H), fill=(60, 57, 52, 255))
    if a > 0:
        k = (c.t * 1.1) % 1
        bx = [(330, 760), (720, 980), (420, 1090), (690, 720)][int(c.t * 1.1) % 4]
        bidik(d, bx[0] - 170, bx[1] - 130, bx[0] + 170, bx[1] + 130, KUNING, a, 10, 60)
        if k < .14:
            se.tint(img, (255, 255, 255), .45 * (1 - k / .14))
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 480), "CARI TEMPAT MENDARAT", 68, PUTIH, alpha=a * pw(c, w(c, "tempat")), stroke=12)
    b = pw(c, tb)
    if b > 0:
        se.tint(img, (6, 8, 20), .62 * b)
        se.panel(img, (110, 470, 970, 1290), alpha=b)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 550), "DAFTAR FOTO", 66, TINTA, nama_font="judul", alpha=b)
        tl = w(c, "paling")
        for i, isi in enumerate(("Kawah & permukaan", "Tempat pendaratan", "Sisi jauh Bulan")):
            y = 670 + i * 120
            d.ellipse((180, y - 34, 248, y + 34), fill=HIJAU_TUA + (int(255 * b),))
            d.line((196, y, 210, y + 15, 234, y - 15), fill=PUTIH + (int(255 * b),), width=9)
            se.teks(d, (290, y), isi, 48, TINTA, alpha=b, anchor="lm")
        p = pw(c, tl)
        lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lap).rounded_rectangle((160, 1040, 920, 1230), 24, fill=(255, 214, 90, 255), outline=MERAH + (255,), width=7)
        se.tempel(img, lap, p)
        bola(img, BUMI, 250, 1135, 62, b)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (340, 1105), "Foto Bumi", 54, TINTA, alpha=b, anchor="lm")
        se.teks(d, (340, 1178), "prioritas paling bawah", 38, MERAH_TUA, alpha=p, anchor="lm")
    hdr(img, "Tugas awak Apollo 8")
    return img


def a_putaran(c):
    tk, tn = w(c, "keempat"), w(c, "bumi")
    ts = w(c, "nggak")
    if c.t < tk - .3:
        img = angkasa(c.t)
        cx, cy = 540, 860
        n = clamp(c.t / max(.1, ts)) * 3 if c.t < ts else 3
        bola(img, BULAN, cx, cy, 260)
        d = ImageDraw.Draw(img, "RGBA")
        for i in range(3):
            r = 310 + i * 42
            f = clamp(n - i)
            if f > 0:
                d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * f, fill=(KUNING, (255, 160, 70), (120, 200, 255))[i] + (255,), width=13)
        i = min(2, int(n))
        f = clamp(n - i)
        sdt = -math.pi / 2 + 2 * math.pi * f
        r = 310 + i * 42
        kapal(img, cx + r * math.cos(sdt), cy + r * math.sin(sdt), .45, -math.degrees(sdt) - 90)
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, cy), str(max(1, math.ceil(n))), 260, PUTIH, stroke=18)
        cap(img, 540, 1300, "NGGAK ADA YANG SADAR", pw(c, ts), sk(c, ts), sudut=-4, uk=66)
    else:
        naik = se.prog(c.t, tn - .1, c.d - .2)
        img = pemandangan(c.t, 560, 1230 - 420 * naik, 180, 960, geser=c.t * 10)
        d = ImageDraw.Draw(img, "RGBA")
        if c.t < tn:
            besar(d, (540, 560), "PUTARAN", int(120 * sk(c, tk - .3)) + 1, PUTIH, stroke=15)
            besar(d, (540, 720), "KEEMPAT", int(150 * sk(c, tk)) + 1, KUNING, stroke=16)
        else:
            besar(d, (540, 460), "BUMI!", int(190 * sk(c, tn)) + 1, KUNING, stroke=18)
    hdr(img, "Orbit ke-4")
    return img


def a_film(c):
    tj, tb, th, tw = w(c, "jepret"), w(c, "borman"), w(c, "hitam"), w(c, "buru")
    img = kabin()
    bw = th - .05 <= c.t < tw
    isi = pemandangan(c.t, 330 + c.t * 14, 200, 88, 330, geser=c.t * 10, bw=bw, lebar=760, tinggi=560)
    jendela(img, isi, 540, 700)
    d = ImageDraw.Draw(img, "RGBA")
    a = pw(c, tb) * (1 - pw(c, w(c, "masalahnya")))
    if c.t < tb:
        kamera_foto(img, 540, 1130, 1.0 * sk(c, .1), 1, 35)
        cap(img, 540, 440, "JEPRET!", pw(c, tj), sk(c, tj), sudut=-6, uk=100)
        kilat(img, c, tj)
    if a > 0:
        helm(img, 240, 1180, .95 * sk(c, tb), MERAH, a)
        balon(img, 690, 1060, "“Jangan! Itu nggak", KREM, a * pw(c, w(c, "jangan")), sk(c, w(c, "jangan")), 0, 52)
        balon(img, 690, 1180, "ada di jadwal!”", KREM, a * pw(c, w(c, "jadwal") - .3), sk(c, w(c, "jadwal") - .3), -1, 52)
        se.kartu(img, 240, 1330, "Borman (bercanda)", "", MERAH, alpha=a, tiang=False, skala=1.0)
    tm = w(c, "masalahnya")
    if c.t >= tm:
        kamera_foto(img, 540, 1170, 1.1 * sk(c, tm), pw(c, tm) * (1 - pw(c, th)), 0)
    p = pw(c, th)
    if p > 0:
        geser = pw(c, tw)
        film(img, 540 - 220 * geser, 1150, "HITAM PUTIH", (90, 90, 96), sk(c, th) * (1.25 - .3 * geser), p, 5)
        cf = w(c, "film", 2)
        film(img, 770, 1150, "WARNA?!", (214, 60, 50), sk(c, cf) * .98, pw(c, cf), -7 + 5 * math.sin(c.t * 14))
    hdr(img, "Di dalam kabin")
    return img


def a_kelewat(c):
    th, tk = w(c, "hilang"), w(c, "kayaknya")
    img = kabin()
    k = se.prog(c.t, 0, th + .1)
    isi = pemandangan(c.t, 470 + 420 * k, 200, 88, 330, geser=40 + c.t * 10, lebar=760, tinggi=560)
    if c.t > th:
        se.tint(isi, (0, 0, 0), .35 * pw(c, th))
    jendela(img, isi, 540, 700)
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 640), "HILANG!", int(150 * sk(c, th)) + 1, (255, 80, 70), alpha=pw(c, th), stroke=17)
    if c.t < th:
        film(img, 540, 1150, "WARNA", (214, 60, 50), 1.2 * sk(c, .1), 1, -5)
    a = pw(c, tk - .4)
    if a > 0:
        helm(img, 240, 1180, .95, HIJAU_TUA, a)
        se.kartu(img, 240, 1330, "Anders", "", HIJAU_TUA, alpha=a, tiang=False, skala=1.1)
        balon(img, 690, 1120, "“Kayaknya kita", KREM, pw(c, tk), sk(c, tk), 0, 56)
        balon(img, 690, 1250, "kelewatan…”", KREM, pw(c, tk + .4), sk(c, tk + .4), -1, 56)
    hdr(img, "Beberapa saat kemudian")
    return img


def foto_akhir(t=0.0):
    if "foto" not in _CACHE:
        _CACHE["foto"] = pemandangan(0, 420, 330, 150, 520, geser=60, lebar=800, tinggi=800)
    return _CACHE["foto"]


def a_dapat(c):
    ts, tj, te = w(c, "di"), w(c, "jepret"), w(c, "earthrise")
    ti = w(c, "di", 2)
    if c.t < tj + .02:
        img = kabin()
        isi = pemandangan(c.t, 330 + c.t * 18, 250, 110, 400, geser=c.t * 10, lebar=700, tinggi=700)
        jendela(img, isi, 540, 850, .6 + .4 * math.sin(c.t * 12))
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 430), "DI SINI KELIHATAN!", int(84 * sk(c, ts)) + 1, KUNING, alpha=pw(c, ts), stroke=14)
        tm = w(c, "anders")
        if pw(c, tm) > 0:
            kamera_foto(img, 540, 1250, 1.0 * sk(c, tm), pw(c, tm), 40)
    elif c.t < ti - .05:
        img = latar((20, 34, 74), (6, 8, 22), (110, 170, 255), .6)
        cetak(img, foto_akhir(), 540, 910, .96 * (.8 + .2 * sk(c, tj, .5)), 1, -3 * se.ease_out((c.t - tj) / .6), "Earthrise, 1968")
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 400), "“BUMI TERBIT”", int(92 * sk(c, te)) + 1, KUNING, alpha=pw(c, te), stroke=14)
        kilat(img, c, tj, .5)
    else:
        kamera = se.kamera_antara(cam(NUS, -2.5, 117, .75), cam(NUS, -4.5, 111, 1.15), se.prog(c.t, ti, c.d))
        img = se.render_peta(NUS, kamera)
        se.tint(img, (6, 10, 40), .62)
        d = ImageDraw.Draw(img, "RGBA")
        x, y = titik(img, kamera, NUS, JAKARTA, KUNING, denyut=1)
        se.kartu(img, x, y - 14, "Jakarta", "malam Natal 1968", MERAH, alpha=pw(c, ti), skala=1.6 * sk(c, ti))
        d = ImageDraw.Draw(img, "RGBA")
        tt = w(c, "tengah")
        besar(d, (540, 480), "23.39", int(190 * sk(c, ti)) + 1, KUNING, alpha=pw(c, ti), stroke=17)
        besar(d, (540, 610), "WIB", 80, PUTIH, alpha=pw(c, tt), stroke=11)
    hdr(img, "24 Desember 1968")
    return img


def a_dampak(c):
    img = latar((14, 60, 50), (4, 14, 20), (120, 230, 170), .6)
    th = w(c, "hari")
    cetak(img, foto_akhir(), 540, 860 - 90 * pw(c, th), .92 - .24 * pw(c, th), 1, 3 + math.sin(c.t * 1.5), "Earthrise, 1968")
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 420), "FOTO BERPENGARUH", int(86 * sk(c, w(c, "sering"))) + 1, PUTIH, alpha=pw(c, w(c, "sering")), stroke=13)
    p = pw(c, th)
    if p > 0:
        besar(d, (540, 1180), "HARI BUMI", int(150 * sk(c, th)) + 1, (120, 235, 140), alpha=p, stroke=16)
        t7 = w(c, "tahun")
        cap(img, 540, 1310, "22 APRIL 1970", pw(c, t7), sk(c, t7), sudut=-3, uk=66, warna=HIJAU_TUA)
    hdr(img, "Setelah pulang ke Bumi")
    return img


def a_arti(c):
    tm = w(c, "menemukan")
    k = se.prog(c.t, 0, c.d)
    img = angkasa(c.t)
    if c.t < tm - .1:
        bola(img, BULAN, 540, 850, 270 + 60 * k)
        d = ImageDraw.Draw(img, "RGBA")
        tj = w(c, "menjelajahi")
        besar(d, (540, 430), "PERGI KE BULAN…", int(92 * sk(c, tj)) + 1, PUTIH, alpha=pw(c, tj), stroke=14)
        se.kartu(img, 540, 1270, "Bill Anders", "pemotret Earthrise", HIJAU_TUA, tiang=False, skala=1.4)
    else:
        se.glow(img, 540, 850, 640, (80, 150, 255), 1.0)
        bola(img, BUMI, 540, 850, 330 * (.6 + .4 * sk(c, tm, .5)))
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 430), "MENEMUKAN BUMI", int(94 * sk(c, tm)) + 1, KUNING, stroke=14)
        se.kartu(img, 540, 1270, "Bill Anders", "pemotret Earthrise", HIJAU_TUA, tiang=False, skala=1.4)
    hdr(img, "Kata sang pemotret")
    return img


def a_penutup(c):
    tf, td = w(c, "follow"), w(c, "dari")
    img = angkasa(c.t, (10, 14, 40), (30, 34, 70))
    a = 1 - pw(c, tf)
    if a > 0:
        g = pw(c, td, .5)
        se.glow(img, 540, 850, 600, (255, 236, 180), .8 * a)
        bola(img, BULAN, 540, 850, 320, a)
        if g > 0:
            pm = pemandangan(c.t, 540, 850, 170, 990, geser=c.t * 8)
            se.tempel(img, pm, g * a)
        d = ImageDraw.Draw(img, "RGBA")
        if g < .5:
            besar(d, (540, 430), "LIHAT SUPERMOON?", 90, KUNING, alpha=a, stroke=14)
        else:
            besar(d, (540, 430), "KITA JUGA KELIHATAN", int(80 * sk(c, td)) + 1, KUNING, alpha=a, stroke=13)
    e = pw(c, tf)
    if e > 0:
        se.tint(img, (10, 6, 14), .5 * e)
        m = maskot()
        if m is not None:
            loncat = abs(math.sin(c.t * 5)) * 18
            se.tempel(img, m, e, (540 - m.width // 2, int(520 - loncat)))
        lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lap)
        s = sk(c, tf)
        w2 = 380 * s
        dl.rounded_rectangle((540 - w2, 920, 540 + w2, 1050), 40, fill=(200, 52, 44, 245))
        dl.text((540, 985), "NGOMONGIN SEJARAH", font=se.font("caption", int(56 * s) + 1), fill=PUTIH, anchor="mm")
        dl.text((540, 1120), "Follow buat cerita berikutnya", font=se.font("ui", 46), fill=PUTIH, anchor="mm",
                stroke_width=4, stroke_fill=(0, 0, 0))
        se.tempel(img, lap, e)
    hdr(img, "Sekarang giliran kamu lihat ke atas", a)
    return img


ADEGAN = [
    Adegan("hook", "Foto ini hampir nggak pernah ada. Lagi rame supermoon, kan? Nah, di tanggal yang sama, tahun seribu "
                   "sembilan ratus enam puluh delapan, tiga orang lagi muterin Bulan. Dan mereka nyaris kelewatan "
                   "foto ini.", a_hook, transisi=False),
    Adegan("berangkat", "Namanya Apollo delapan. Isinya: Frank Borman, Jim Lovell, dan Bill Anders. Belum pernah ada "
                        "manusia pergi sejauh itu.", a_berangkat),
    Adegan("balik", "Begitu masuk orbit Bulan, tiap lewat di baliknya, kontak ke Bumi putus total.", a_balik),
    Adegan("tugas", "Tugasnya, motret permukaan Bulan, buat nyari tempat mendarat. Motret Bumi? Ada di rencana, "
                    "tapi prioritas paling bawah.", a_tugas),
    Adegan("putaran", "Tiga putaran lewat, nggak ada yang sadar. Nah, di putaran keempat, posisi pesawatnya berubah. "
                      "Dan tiba-tiba, Bumi nongol dari balik cakrawala.", a_putaran),
    Adegan("film", "Anders langsung jepret. Borman malah bercanda: jangan, itu nggak ada di jadwal! Masalahnya, "
                   "filmnya hitam putih. Anders buru-buru minta film warna.", a_film, transisi=False),
    Adegan("kelewat", "Begitu filmnya dapat, Bumi udah hilang dari jendela. Kata Anders: kayaknya kita kelewatan.",
           a_kelewat, transisi=False),
    Adegan("dapat", "Eh, temannya teriak: di sini kelihatan! Anders pindah jendela, jepret! Jadilah foto ini: "
                    "Earthrise, Bumi terbit. Di Jakarta, itu hampir tengah malam.", a_dapat, transisi=False),
    Adegan("dampak", "Foto itu sering disebut ikut mendorong lahirnya Hari Bumi, tahun seribu sembilan ratus "
                     "tujuh puluh.", a_dampak),
    Adegan("arti", "Puluhan tahun kemudian, Anders bilang: kami pergi menjelajahi Bulan, tapi malah menemukan Bumi.",
           a_arti),
    Adegan("penutup", "Jadi kalau kamu lihat supermoon, ingat: dari sana, kita juga kelihatan. Follow Ngomongin Sejarah "
                      "buat cerita berikutnya!", a_penutup),
]
