"""Shorts ±88 detik: Ragunan dulu di Cikini, pindahan 450+ satwa (1864–1968).

Tren pemicu: Ragunan gratis saat libur Natal 2026.
Truk, satwa, kandang, dan gerbang adalah ilustrasi. Tanpa wajah tokoh.
Waktu animasi memakai waktu kata dari TTS: w(c, "kata") = detik kata itu mulai diucapkan.
"""

import json
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import shorts_engine as se
from shorts_engine import MERAH, PUTIH, TINTA, W, H, KUNING, Adegan, Peta, back_out, clamp, lerp

NAMA_FILE = "ragunan-pindah-malam-shorts"
SUARA = "id-ID-ArdiNeural"
KECEPATAN = "+15%"
NADA = "-2Hz"
JUDUL = "RAGUNAN DULU DI CIKINI"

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


# ------------------------------------------------------------------ peta Jakarta

print("  menyiapkan peta Jakarta...")
PANTAI = [(-6.095, 106.60), (-6.090, 106.68), (-6.100, 106.74), (-6.108, 106.79), (-6.118, 106.81), (-6.122, 106.85),
          (-6.105, 106.88), (-6.095, 106.93), (-6.090, 106.99), (-6.05, 107.10)]
JKT = Peta(106.66, 107.00, -6.46, -5.98, 4400, [], [], seed=70,
           darat=[PANTAI + [(-6.7, 107.10), (-6.7, 106.60)]])
CIKINI, RAGUNAN, MONAS = (-6.1905, 106.8385), (-6.3125, 106.8200), (-6.1754, 106.8272)
CILIWUNG = [(-6.46, 106.835), (-6.40, 106.828), (-6.35, 106.842), (-6.31, 106.850), (-6.27, 106.862), (-6.24, 106.862),
            (-6.215, 106.856), (-6.20, 106.848), (-6.17, 106.838), (-6.14, 106.832), (-6.115, 106.828)]


def peta_jkt(kamera, gelap=0.0):
    img = se.render_peta(JKT, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    p = [kamera.layar(*JKT.px(*q)) for q in se.halus(CILIWUNG, 2)[:-6]]
    d.line(p, fill=(60, 100, 130, 220), width=max(4, int(12 * kamera.zoom)), joint="curve")
    if gelap:
        se.tint(img, (6, 10, 40), gelap)
    return img


# ------------------------------------------------------------------ satwa (siluet kartun, menghadap kanan, y = tanah)

ORANYE = (222, 130, 45)


def hewan(img, jenis, x, y, s=1.0, warna=None, alpha=1.0, t=0.0, mata=None, balik=False):
    if alpha <= .01 or s <= .02:
        return
    n = int(420 * s)
    lap = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    ox, oy = 210, 380 + 5 * math.sin(t * 5 + x)

    def P(*p):
        return [((ox + a) * s, (oy + b) * s) for a, b in p]

    def E(a, b, c_, e, w_):
        d.ellipse(P((a, b), (c_, e)), fill=w_ + (255,))

    def L(w_, tebal, *p):
        d.line(P(*p), fill=w_ + (255,), width=max(2, int(tebal * s)), joint="curve")
        for q in (p[0], p[-1]):
            r = tebal / 2
            E(q[0] - r, q[1] - r, q[0] + r, q[1] + r, w_)
    m = None
    if jenis == "gajah":
        c1 = warna or (120, 126, 140)
        c2 = se.lerp_rgb(c1, (0, 0, 0), .22)
        for a in (-85, -40, 30, 70):
            L(c2 if a in (-40, 30) else c1, 38, (a, -90), (a, -18))
        E(-130, -215, 95, -60, c1)
        L(c1, 34, (130, -170), (160, -110), (158, -50), (178, -30))
        E(50, -250, 160, -130, c1)
        E(30, -245, 100, -135, c2)
        L((245, 240, 225), 10, (140, -140), (178, -122))
        L(c2, 8, (-126, -150), (-148, -90))
        m = (124, -198)
    elif jenis == "rusa":
        c1 = warna or (176, 112, 58)
        for a in (-62, -44, 38, 56):
            L(c1, 13, (a, -90), (a, -8))
        E(-85, -150, 75, -70, c1)
        L(c1, 34, (55, -120), (88, -195))
        E(66, -232, 132, -186, c1)
        for k in (0, 18):
            L((110, 74, 44), 8, (84 + k, -226), (70 + k, -275), (90 + k, -312))
            L((110, 74, 44), 7, (72 + k, -272), (108 + k, -290))
        m = (100, -214)
    elif jenis == "buaya":
        c1 = warna or (88, 126, 70)
        d.polygon(P((-190, -22), (-60, -72), (-60, -16)), fill=c1 + (255,))
        E(-95, -84, 85, -12, c1)
        d.polygon(P((60, -74), (185, -48), (185, -34), (60, -24)), fill=c1 + (255,))
        for a in range(90, 180, 18):
            d.polygon(P((a, -36), (a + 10, -36), (a + 5, -22)), fill=(250, 250, 240, 255))
        for a in range(-150, 70, 24):
            d.polygon(P((a, -58 - 20 * (a > -90)), (a + 24, -58 - 20 * (a > -90)), (a + 12, -84 - 20 * (a > -90))), fill=c1 + (255,))
        for a in (-60, 50):
            L(c1, 20, (a, -30), (a + 14, -8))
        E(58, -96, 86, -66, c1)
        m = (74, -80)
    elif jenis == "burung":
        c1 = warna or (60, 130, 190)
        L((120, 90, 50), 7, (-8, -60), (-8, -4)); L((120, 90, 50), 7, (16, -60), (16, -4))
        d.polygon(P((-60, -110), (-150, -60), (-140, -40), (-40, -70)), fill=c1 + (255,))
        E(-75, -160, 60, -50, c1)
        L(c1, 34, (35, -130), (52, -205))
        E(24, -245, 86, -185, c1)
        d.polygon(P((80, -226), (128, -210), (80, -200)), fill=(240, 180, 50, 255))
        d.polygon(P((-50, -130), (30, -120), (-60, -70)), fill=se.lerp_rgb(c1, (0, 0, 0), .25) + (255,))
        m = (60, -218)
    elif jenis == "orangutan":
        c1 = warna or (176, 82, 34)
        L(c1, 40, (-30, -50), (-52, -16)); L(c1, 40, (30, -50), (52, -16))
        E(-78, -190, 78, -30, c1)
        ay = -30 + 14 * math.sin(t * 5 + x)
        L(c1, 34, (-62, -150), (-122, -90), (-116, ay)); L(c1, 34, (62, -150), (122, -90), (116, ay))
        E(-62, -278, 62, -158, c1)
        E(-44, -252, 44, -166, (96, 66, 50) if warna is None else c1)
        if warna is None:
            for a in (-17, 17):
                E(a - 7, -230, a + 7, -216, (20, 14, 10))
            L((40, 26, 18), 5, (-16, -190), (0, -184), (16, -190))
        m = (-17, -223)
    elif jenis == "ular":
        c1 = warna or (150, 150, 50)
        p = [(-150 + i * 9, -30 - 22 * math.sin(i * .5 + t * 3)) for i in range(28)]
        L(c1, 26, *p, (118, -80), (140, -92))
        E(112, -114, 172, -76, c1)
        m = (148, -100)
    elif jenis == "harimau":
        c1 = warna or ORANYE
        for a in (-80, -56, 40, 62):
            L(c1, 24, (a, -80), (a, -12))
        L(c1, 16, (-100, -110), (-150, -150), (-160, -200))
        E(-115, -160, 85, -60, c1)
        E(50, -205, 145, -112, c1)
        for a in (62, 116):
            E(a, -220, a + 26, -190, c1)
        if warna is None:
            for a in range(-86, 50, 26):
                L((40, 26, 18), 9, (a, -152 + abs(a) * .08), (a + 6, -112))
            E(104, -156, 146, -122, (250, 240, 225))
        m = (112, -170)
    if m:
        r = 8 if mata else 6
        xs = [m[0]] + ([m[0] + 34] if mata else [])
        for a in xs:
            if mata:
                E(a - r, m[1] - r, a + r, m[1] + r, mata)
            elif jenis != "orangutan":
                E(a - r, m[1] - r, a + r, m[1] + r, (20, 15, 10))
    if balik:
        lap = lap.transpose(Image.FLIP_LEFT_RIGHT)
    se.tempel(img, lap, alpha, (int(x - n / 2), int(y - 380 * s)))


# ------------------------------------------------------------------ properti

def malam(t, laju=0.0):
    img = gradien((8, 12, 40), (38, 36, 72), 1200)
    se.glow(img, 880, 640, 230, (255, 240, 190), .8)
    d = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(5)
    for _ in range(90):
        x, y = rng.uniform(0, W), rng.uniform(330, 900)
        d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(255, 255, 255, int(130 + 90 * math.sin(t * 2 + x))))
    d.ellipse((830, 590, 930, 690), fill=(255, 244, 205, 255))
    for i in range(14):
        lb = 150
        x = (i * lb - t * laju * .15) % (14 * lb) - 2 * lb
        rr = random.Random(i)
        h = rr.uniform(110, 260)
        d.rectangle((x, 1130 - h, x + lb - 16, 1130), fill=(20, 22, 48, 255))
        for a in range(3):
            for b in range(int(h // 60)):
                if rr.random() < .4:
                    d.rectangle((x + 20 + a * 38, 1150 - h + b * 55, x + 38 + a * 38, 1174 - h + b * 55), fill=(250, 210, 110, 170))
    d.rectangle((0, 1130, W, H), fill=(44, 46, 58, 255))
    d.rectangle((0, 1130, W, 1146), fill=(92, 94, 104, 255))
    for i in range(9):
        x = (i * 190 - t * laju) % (9 * 190) - 190
        d.rectangle((x, 1322, x + 100, 1336), fill=(235, 225, 170, 255))
    return img


def truk(img, x, y, s, isi, t, sorot=True):
    """Truk bak berkandang menghadap kanan; y = tanah. Isi: jenis satwa per kandang."""
    y += 3 * math.sin(t * 22)
    d = ImageDraw.Draw(img, "RGBA")

    def B(a, b, c_, e):
        return (x + a * s, y + b * s, x + c_ * s, y + e * s)
    if sorot:
        lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lap).polygon([(x + 415 * s, y - 118 * s), (x + 900 * s, y - 230 * s), (x + 900 * s, y + 20 * s)], fill=(255, 236, 160, 95))
        img.alpha_composite(lap)
        d = ImageDraw.Draw(img, "RGBA")
    d.rectangle(B(-420, -96, 400, -56), fill=(58, 48, 42, 255))
    lk = 580 / len(isi)
    for i, j in enumerate(isi):
        a = -415 + i * lk
        d.rectangle(B(a, -390, a + lk - 8, -96), fill=(24, 18, 22, 255))
        hewan(img, j, x + (a + lk / 2 - 6) * s, y - 98 * s, s * min(1.0, lk / 330) * .95, (108, 92, 100), t=t, mata=(255, 226, 70))
        d = ImageDraw.Draw(img, "RGBA")
        n = max(4, int(lk // 40))
        for k in range(n + 1):
            xx = a + k * (lk - 8) / n
            d.line((x + xx * s, y - 390 * s, x + xx * s, y - 96 * s), fill=(168, 124, 72, 255), width=max(3, int(9 * s)))
        for yy in (-390, -100):
            d.line((x + a * s, y + yy * s, x + (a + lk - 8) * s, y + yy * s), fill=(140, 98, 54, 255), width=max(4, int(16 * s)))
    d.rounded_rectangle(B(180, -330, 330, -70), 24 * s, fill=(176, 54, 44, 255), outline=(40, 20, 16, 255), width=max(2, int(5 * s)))
    d.rounded_rectangle(B(300, -200, 420, -70), 20 * s, fill=(176, 54, 44, 255), outline=(40, 20, 16, 255), width=max(2, int(5 * s)))
    d.rectangle(B(290, -192, 326, -76), fill=(176, 54, 44, 255))
    d.rounded_rectangle(B(214, -300, 320, -205), 12 * s, fill=(130, 180, 215, 255))
    d.ellipse(B(396, -140, 426, -104), fill=(255, 245, 190, 255))
    for a in (-320, -200, 300):
        d.ellipse(B(a - 54, -96, a + 54, 12), fill=(18, 18, 22, 255))
        d.ellipse(B(a - 24, -66, a + 24, -18), fill=(150, 150, 160, 255))
        for k in range(3):
            q = t * 9 + k * 2.09
            d.line((x + a * s, y - 42 * s, x + (a + 22 * math.cos(q)) * s, y + (-42 + 22 * math.sin(q)) * s), fill=(60, 60, 66, 255), width=max(2, int(6 * s)))


def siang(t, atas=(120, 190, 235), bawah=(226, 240, 220), tanah=(116, 164, 84), yt=1040):
    img = gradien(atas, bawah, 1100)
    d = ImageDraw.Draw(img, "RGBA")
    for i in range(4):
        x = (i * 340 + t * 12) % 1360 - 140
        y = 620 + 70 * (i % 2)
        for a, b, r in ((-60, 8, 36), (0, -10, 52), (60, 8, 38)):
            d.ellipse((x + a - r, y + b - r, x + a + r, y + b + r), fill=(255, 255, 255, 190))
    for i in range(9):
        x = i * 135
        h = 150 + 50 * ((i * 7) % 3)
        d.rectangle((x - 9, yt - h * .5, x + 9, yt + 6), fill=(98, 68, 42, 255))
        d.ellipse((x - 78, yt - h - 60, x + 78, yt - h * .35), fill=(62, 124, 62, 255), outline=(40, 86, 44, 255), width=4)
    d.rectangle((0, yt, W, H), fill=tanah + (255,))
    return img


def gapura(img, cx, y, tulis, sub="", s=1.0, warna=HIJAU_TUA, alpha=1.0):
    """Gerbang kebun binatang; y = tanah."""
    if alpha <= .01 or s <= .02:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    for a in (-1, 1):
        x = cx + a * 370 * s
        d.rectangle((x - 40 * s, y - 380 * s, x + 40 * s, y), fill=(196, 170, 130, 255), outline=(70, 50, 30, 255), width=5)
        for k in range(1, 6):
            d.line((x - 40 * s, y - k * 63 * s, x + 40 * s, y - k * 63 * s), fill=(150, 122, 86, 255), width=4)
    d.rounded_rectangle((cx - 440 * s, y - 540 * s, cx + 440 * s, y - 360 * s), 30, fill=warna + (255,), outline=KREM + (255,), width=9)
    uk = 78
    while se.font("caption", uk).getlength(tulis) > 800:
        uk -= 2
    d.text((cx, y - (474 if sub else 450) * s), tulis, font=se.font("caption", int(uk * s) + 1), fill=KREM, anchor="mm")
    if sub:
        d.text((cx, y - 402 * s), sub, font=se.font("ui", int(42 * s) + 1), fill=KUNING_MUDA, anchor="mm")
    se.tempel(img, lap, alpha)


def kerumunan(d, n, y0, y1, t, seed=3, x0=40, x1=1040):
    rng = random.Random(seed)
    P = sorted([(rng.uniform(y0, y1), rng.uniform(x0, x1), rng.choice([MERAH, BIRU, EMAS, HIJAU_TUA, (240, 240, 240), ORANYE, (150, 80, 160)]))
                for _ in range(400)][:n])
    for y, x, w_ in P:
        s = .8 + .8 * (y - y0) / max(1, y1 - y0)
        yy = y - abs(math.sin(t * 5 + x)) * 7
        xx = x + 8 * math.sin(t * 1.3 + y)
        d.rounded_rectangle((xx - 15 * s, yy - 34 * s, xx + 15 * s, yy + 8 * s), 12 * s, fill=w_ + (255,), outline=(40, 30, 25, 255), width=2)
        d.ellipse((xx - 11 * s, yy - 56 * s, xx + 11 * s, yy - 34 * s), fill=(94, 64, 44, 255))


def kandang(img, cx, y, lw, lh, alpha=1.0, latar_=(30, 26, 34), isi=None, t=0.0):
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    d.rectangle((cx - lw / 2, y - lh, cx + lw / 2, y), fill=latar_ + (255,))
    if isi:
        hewan(lap, isi, cx, y - 14, min(lw / 400, lh / 340), t=t)
        d = ImageDraw.Draw(lap)
    n = max(3, int(lw // 70))
    for i in range(n + 1):
        x = cx - lw / 2 + i * lw / n
        d.line((x, y - lh, x, y), fill=(150, 154, 166, 255), width=12)
    for yy in (y - lh, y):
        d.line((cx - lw / 2 - 12, yy, cx + lw / 2 + 12, yy), fill=(104, 108, 122, 255), width=24)
    se.tempel(img, lap, alpha)


def kuda_lukis(img, cx, cy, s, alpha, k):
    """Kuda-kuda lukis berisi lukisan rusa di hutan yang makin jadi (k 0..1)."""
    if alpha <= .01 or s <= .02:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    for a in (-1, 1):
        d.line((cx + a * 60 * s, cy - 330 * s, cx + a * 250 * s, cy + 420 * s), fill=(120, 80, 45, 255), width=int(24 * s) + 1)
    d.rectangle((cx - 350 * s, cy + 235 * s, cx + 350 * s, cy + 266 * s), fill=(92, 60, 34, 255))
    x0, y0, x1, y1 = cx - 330 * s, cy - 250 * s, cx + 330 * s, cy + 235 * s
    d.rectangle((x0, y0, x1, y1), fill=(150, 104, 40, 255), outline=(80, 52, 20, 255), width=6)
    lk = Image.new("RGBA", (int(610 * s), int(435 * s)), (246, 238, 216, 255))
    if k > .02:
        g = gradien((226, 160, 90), (120, 90, 60), 500).crop((0, 0, lk.width, lk.height))
        dg = ImageDraw.Draw(g)
        dg.polygon([(0, 260 * s), (170 * s, 90 * s), (330 * s, 250 * s), (470 * s, 130 * s), (610 * s, 270 * s), (610 * s, 435 * s), (0, 435 * s)], fill=(74, 84, 92, 255))
        dg.rectangle((0, 300 * s, 610 * s, 435 * s), fill=(66, 78, 40, 255))
        for a in (50, 120, 530, 580):
            dg.rectangle(((a - 8) * s, 120 * s, (a + 8) * s, 340 * s), fill=(48, 34, 22, 255))
            dg.ellipse(((a - 70) * s, 40 * s, (a + 70) * s, 210 * s), fill=(40, 62, 34, 255))
        hewan(g, "rusa", 310 * s, 390 * s, .85 * s)
        m = Image.new("L", lk.size, 0)
        dm = ImageDraw.Draw(m)
        for i in range(9):
            f = clamp(k * 9 - i)
            if f > 0:
                yy = (i + .5) * lk.height / 9
                dm.line((0, yy, lk.width * f, yy), fill=255, width=int(lk.height / 9) + 6)
        lk.paste(g, (0, 0), m)
    lap.alpha_composite(lk, (int(cx - 305 * s), int(cy - 225 * s)))
    se.tempel(img, lap, alpha)


# ------------------------------------------------------------------ adegan

def a_hook(c):
    t1, t2, t3 = w(c, "lagi"), w(c, "nah"), w(c, "dan")
    if c.t < t1:
        img = malam(c.t, 520)
        truk(img, 470 + 14 * math.sin(c.t), 1300, 1.06, ["rusa", "orangutan"], c.t)
        d = ImageDraw.Draw(img, "RGBA")
        s = .9 + .1 * back_out(c.t / .3)
        besar(d, (540, 430), "450+ SATWA", int(150 * s), KUNING, stroke=17)
        besar(d, (540, 560), "PINDAH MALAM-MALAM", int(75 * s), PUTIH, stroke=14)
    elif c.t < t2:
        img = siang(c.t)
        gapura(img, 540, 1090, "RAGUNAN", "Taman Margasatwa", .96)
        d = ImageDraw.Draw(img, "RGBA")
        kerumunan(d, 130, 1110, 1370, c.t)
        tg = w(c, "gratis")
        cap(img, 540, 850, "GRATIS!", pw(c, tg), sk(c, tg), sudut=-8, uk=120)
    elif c.t < t3:
        kamera = se.kamera_antara(cam(JKT, -6.25, 106.83, .95), cam(JKT, -6.29, 106.825, 1.25), se.prog(c.t, t2, t3))
        img = peta_jkt(kamera)
        x, y = titik(img, kamera, JKT, RAGUNAN, HIJAU_TUA, 18)
        tb = w(c, "bukan")
        se.kartu(img, x, y - 14, "Ragunan", "kebun binatang", HIJAU_TUA, skala=1.7, coret=pw(c, tb, .5))
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 450), "DULU BUKAN DI SINI", int(86 * sk(c, tb)) + 1, KUNING, alpha=pw(c, tb), stroke=14)
    else:
        img = latar((40, 30, 60), (10, 8, 20), (255, 190, 110), .5)
        kandang(img, 540, 1270, 760, 560)
        d = ImageDraw.Draw(img, "RGBA")
        ts = w(c, "sekarang")
        besar(d, (540, 990), "?", int(420 * sk(c, ts)) + 1, KUNING, alpha=pw(c, ts), stroke=22)
        besar(d, (540, 450), "BEKAS KANDANGNYA…", int(78 * sk(c, t3)) + 1, PUTIH, stroke=14)
        besar(d, (540, 580), "JADI APA?", int(110 * sk(c, ts)) + 1, KUNING, alpha=pw(c, ts), stroke=15)
    hdr(img, "Kisah pindahan kebun binatang")
    return img


def a_ramai(c):
    img = siang(c.t)
    te = w(c, "empat")
    k = se.prog(c.t, .1, te + .7)
    hewan(img, "gajah", 250, 1060, .95, t=c.t)
    hewan(img, "harimau", 800, 1060, .95, t=c.t)
    d = ImageDraw.Draw(img, "RGBA")
    kerumunan(d, int(20 + 330 * k), 1110, 1380, c.t, 8)
    besar(d, (540, 480), f"{int(40890 * k):,}".replace(",", "."), 190, KUNING, stroke=18)
    besar(d, (540, 620), "PENGUNJUNG", 80, PUTIH, stroke=13)
    kecil(d, (540, 700), "24 Desember 2026, sampai pukul 12.30", 38)
    hdr(img, "Ragunan, libur Natal")
    return img


def a_cikini(c):
    tc, tb, tp = w(c, "cikini"), w(c, "berdiri"), w(c, "planten")
    if c.t < tb:
        kamera = se.kamera_antara(cam(JKT, -6.312, 106.822, 1.2), cam(JKT, -6.205, 106.835, 1.5), se.prog(c.t, 0, tc + .3))
        img = peta_jkt(kamera)
        titik(img, kamera, JKT, RAGUNAN, HIJAU_TUA, 16)
        mx, my = titik(img, kamera, JKT, MONAS, (120, 100, 70), 11)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (mx - 24, my), "Monas", 36, TINTA, anchor="rm", stroke=5, stroke_warna=KREM)
        x, y = titik(img, kamera, JKT, CIKINI, MERAH, 20, pw(c, tc))
        se.kartu(img, x, y - 16, "Cikini", "lokasi pertama", MERAH, alpha=pw(c, tc), skala=1.8 * sk(c, tc))
    else:
        img = siang(c.t, (232, 206, 150), (246, 232, 196), (150, 150, 84))
        s = sk(c, tb)
        gapura(img, 540, 1170, "PLANTEN EN DIERENTUIN" if c.t >= tp - .1 else "CIKINI", "Batavia", s, (120, 60, 34))
        hewan(img, "burung", 330, 1290, .8, t=c.t)
        hewan(img, "rusa", 740, 1290, .85, t=c.t, balik=True)
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 460), "1864", int(200 * s) + 1, KUNING, stroke=18)
        ta = w(c, "artinya")
        cap(img, 540, 970, "KEBUN TANAMAN & BINATANG", pw(c, ta), sk(c, ta), sudut=-3, uk=48, warna=HIJAU_TUA)
    hdr(img, "Jakarta, waktu masih Batavia")
    return img


def a_pelukis(c):
    tp, tr, th, ts = w(c, "pelukis"), w(c, "raden"), w(c, "menghibahkan"), w(c, "sepuluh")
    if c.t < th:
        img = latar((92, 60, 40), (30, 18, 14), (255, 200, 120), .7)
        kuda_lukis(img, 540, 850, 1.12, 1, se.prog(c.t, 0, th))
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 440), "SEORANG PELUKIS!", int(92 * sk(c, tp)) + 1, KUNING, alpha=pw(c, tp), stroke=14)
        se.kartu(img, 540, 1290, "Raden Saleh", "pelukis, ± 1811–1880", MERAH, alpha=pw(c, tr), tiang=False, skala=1.6 * sk(c, tr))
    else:
        img = siang(c.t, (232, 206, 150), (246, 232, 196), (150, 160, 84), 900)
        d = ImageDraw.Draw(img, "RGBA")
        k = pw(c, th, .8)
        P = [(170, 1290), (330, 960), (850, 960), (960, 1290)]
        d.polygon(P, fill=(104, 160, 74, 255))
        se.garis_putus(d, P + [P[0]], k, MERAH, tebal=12, panah=False)
        for i, (jx, x, y) in enumerate((("rusa", 400, 1140), ("burung", 600, 1230), ("buaya", 790, 1130))):
            hewan(img, jx, x, y, .55 * sk(c, th + .3 + i * .2), t=c.t, alpha=pw(c, th + .3 + i * .2))
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 460), "± 10 HEKTARE", int(124 * sk(c, ts)) + 1, KUNING, alpha=pw(c, ts), stroke=16)
        cap(img, 540, 620, "HIBAH", pw(c, th), sk(c, th), sudut=-6, uk=96)
    hdr(img, "Pemilik tanahnya")
    return img


def a_sempit(c):
    tn, tp, tl = w(c, "kebun"), w(c, "tapi"), w(c, "nggak")
    if c.t < tp:
        img = siang(c.t)
        s = .85 + .15 * sk(c, tn)
        gapura(img, 540, 1130, "KEBUN BINATANG CIKINI" if c.t > tn - .1 else "PLANTEN EN DIERENTUIN", "Djakarta", s,
               MERAH_TUA if c.t > tn - .1 else (120, 60, 34))
        hewan(img, "orangutan", 540, 1300, 1.0, t=c.t)
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 460), "1949: GANTI NAMA", int(94 * sk(c, tn)) + 1, KUNING, alpha=pw(c, tn), stroke=14)
    else:
        img = siang(c.t, (190, 176, 160), (232, 214, 184), (120, 116, 108))
        k = se.prog(c.t, tp, tl + .3)
        d = ImageDraw.Draw(img, "RGBA")
        rng = random.Random(6)
        for sisi in (-1, 1):
            for i in range(4):
                lb = 170
                x = 540 + sisi * (lerp(640, 285, k) + i * 172)
                h = rng.uniform(420, 660)
                w_ = rng.choice([(150, 110, 92), (128, 128, 142), (170, 142, 104)])
                d.rectangle((x - lb / 2, 1270 - h, x + lb / 2, 1270), fill=w_ + (255,), outline=(50, 40, 36, 255), width=5)
                for a in range(3):
                    for b in range(int(h // 90)):
                        d.rectangle((x - 62 + a * 46, 1300 - h + b * 86, x - 32 + a * 46, 1346 - h + b * 86), fill=(250, 226, 150, 255))
        g = 4 * math.sin(c.t * 30) * pw(c, tl)
        kandang(img, 540 + g, 1270, lerp(620, 380, k), 400, latar_=(196, 206, 170), isi="orangutan", t=c.t)
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 450), "MAKIN PADAT", int(116 * sk(c, tp)) + 1, PUTIH, stroke=15)
        cap(img, 540, 1330, "LAHAN NGGAK CUKUP", pw(c, tl), sk(c, tl), sudut=-3, uk=70)
    hdr(img, "Setelah Indonesia merdeka")
    return img


def a_lahan(c):
    tj, tp, tt, tk = w(c, "jakarta"), w(c, "pasar"), w(c, "tiga"), w(c, "tiga", 2)
    kamera = se.kamera_antara(cam(JKT, -6.20, 106.835, 1.5), cam(JKT, -6.262, 106.829, 1.3), se.prog(c.t, tj - .5, tp + .3))
    img = peta_jkt(kamera)
    d = ImageDraw.Draw(img, "RGBA")
    a, b = kamera.layar(*JKT.px(*CIKINI)), kamera.layar(*JKT.px(*RAGUNAN))
    jl = [(lerp(a[0], b[0], f) - 60 * math.sin(f * 3.14), lerp(a[1], b[1], f)) for f in [i / 30 for i in range(31)]]
    k = se.prog(c.t, tj, tp + .4)
    se.garis_putus(d, jl, k, MERAH, tebal=12)
    titik(img, kamera, JKT, CIKINI, MERAH, 18)
    d = ImageDraw.Draw(img, "RGBA")
    se.teks(d, (a[0] + 34, a[1]), "Cikini", 52, TINTA, anchor="lm", stroke=6, stroke_warna=KREM)
    titik(img, kamera, JKT, RAGUNAN, HIJAU_TUA, 18, pw(c, tp))
    d = ImageDraw.Draw(img, "RGBA")
    if c.t > tp:
        se.teks(d, (b[0] + 34, b[1]), "Ragunan, Pasar Minggu", 38, TINTA, anchor="lm", stroke=6, stroke_warna=KREM, alpha=pw(c, tp))
    if c.t < tj:
        se.tint(img, (10, 6, 20), .45)
        d = ImageDraw.Draw(img, "RGBA")
        t0 = w(c, "tahun")
        if c.t < t0:
            besar(d, (540, 800), "BAGIAN SERUNYA…", int(84 * sk(c, .15)) + 1, KUNING, stroke=15)
        else:
            besar(d, (540, 800), "1964", int(270 * sk(c, t0)) + 1, KUNING, stroke=20)
    p = pw(c, tt)
    if p > 0:
        se.panel(img, (90, 390, 990, 800), alpha=p)
        d = ImageDraw.Draw(img, "RGBA")
        for i, (n, x, w_, nm) in enumerate(((1, 220, MERAH, "Cikini"), (3, 520, HIJAU_TUA, "Ragunan"))):
            for j in range(n):
                q = sk(c, tt + j * .15 + i * .1)
                x0 = x + j * 128
                d.rectangle((x0, 590 - 60 * q, x0 + 118 * q, 590 + 60 * q), fill=w_ + (int(255 * p),), outline=(40, 30, 20, 255), width=4)
            se.teks(d, (x + n * 64 - 5, 480), nm, 44, TINTA, alpha=p)
            se.teks(d, (x + n * 64 - 5, 710), "± 10 ha" if i == 0 else "± 30 ha", 56, w_, nama_font="caption", alpha=p)
        cap(img, 760, 820, "3× LEBIH LUAS", pw(c, tk), sk(c, tk), sudut=-5, uk=62)
    hdr(img, "Rencana pindah rumah")
    return img


def a_pindah(c):
    tl, tm, tj, tg, tu = w(c, "lebih"), w(c, "mamalia"), w(c, "jawabannya"), w(c, "benjamin"), w(c, "ulla")
    if c.t < tj:
        img = latar((20, 70, 60), (8, 22, 30), (180, 240, 170), .5)
        J = ["rusa", "buaya", "burung", "orangutan", "ular", "rusa", "burung", "buaya", "orangutan"]
        waktu = {"rusa": tm, "orangutan": tm, "buaya": w(c, "reptil"), "ular": w(c, "reptil"), "burung": w(c, "burung")}
        for i, j in enumerate(J):
            x, y = 200 + (i % 3) * 340, 900 + (i // 3) * 215
            aktif = pw(c, waktu[j])
            m = pw(c, .15 + i * .12)
            hewan(img, j, x, y, .70 * m * (1 + .12 * aktif), alpha=m * (1 if c.t < tm else .45 + .55 * aktif), t=c.t)
        d = ImageDraw.Draw(img, "RGBA")
        k = se.prog(c.t, .3, w(c, "satwa"))
        besar(d, (540, 470), f"{int(450 * k)}+", int(220), KUNING, stroke=19)
        besar(d, (540, 620), "SATWA", 84, PUTIH, stroke=13)
    else:
        img = malam(c.t, 520)
        u = c.t - tj
        truk(img, lerp(-500, 500, se.ease_out(u / 1.1)), 1290, .98, ["burung", "buaya"] if c.t < tg else ["orangutan", "rusa"], c.t)
        d = ImageDraw.Draw(img, "RGBA")
        ta = w(c, "malam")
        a = pw(c, ta) * (1 - pw(c, tg))
        besar(d, (540, 470), "MALAM-MALAM!", int(98 * sk(c, ta)) + 1, KUNING, alpha=a, stroke=16)
        se.kartu(img, 540, 470, "Benjamin Galstaun", "pengurus kebun binatang Cikini", BIRU, alpha=pw(c, tg), tiang=False, skala=1.6 * sk(c, tg))
        se.kartu(img, 540, 680, "Ulla", "rekannya", MERAH, alpha=pw(c, tu), tiang=False, skala=1.6 * sk(c, tu))
    hdr(img, "Pindahan besar-besaran")
    return img


def a_ulla(c):
    tj, tt, to = w(c, "jerman"), w(c, "tinggal"), w(c, "satwa")
    img = siang(c.t, (246, 190, 130), (250, 226, 180), (106, 150, 78))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle((300, 830, 780, 1150), fill=(236, 222, 190, 255), outline=(80, 56, 36, 255), width=7)
    d.polygon([(240, 840), (540, 640), (840, 840)], fill=(160, 66, 44, 255), outline=(80, 36, 26, 255))
    d.rectangle((490, 960, 590, 1150), fill=(112, 72, 42, 255), outline=(60, 36, 20, 255), width=5)
    for x in (350, 640):
        d.rectangle((x, 920, x + 100, 1020), fill=(255, 226, 140, 255), outline=(80, 56, 36, 255), width=6)
    for i, x in enumerate((180, 540, 900)):
        m = pw(c, to - .5 + i * .15)
        hewan(img, "orangutan", x, 1350 - 20 * (i == 1), .95 * sk(c, to - .5 + i * .15), t=c.t, alpha=m)
    d = ImageDraw.Draw(img, "RGBA")
    a = 1 - pw(c, w(c, "lima") - .1)
    se.kartu(img, 540, 480, "Ulrike von Mengden", "dipanggil “Ulla”, asal Jerman", MERAH, alpha=a, tiang=False, skala=1.55 * sk(c, .1))
    tl = w(c, "lima")
    besar(d, (540, 470), "55 TAHUN", int(160 * sk(c, tl)) + 1, KUNING, alpha=pw(c, tl), stroke=17)
    kecil(d, (540, 590), "tinggal di dalam kebun binatang", 46, pw(c, tl))
    hdr(img, "Sosok di balik Ragunan")
    return img


def a_resmi(c):
    tu, tr = w(c, "ulang"), w(c, "ali")
    img = siang(c.t)
    gapura(img, 540, 1130, "RAGUNAN", "Taman Margasatwa", 1.0)
    k = pw(c, w(c, "meresmikan"), .5)
    d = ImageDraw.Draw(img, "RGBA")
    for a in (-1, 1):
        d.polygon([(540 + a * 330, 960), (540 + a * (4 + 200 * k), 975 + 120 * k), (540 + a * (4 + 200 * k), 1010 + 120 * k), (540 + a * 330, 995)], fill=MERAH + (255,))
    hewan(img, "gajah", 230, 1340, .8, t=c.t)
    hewan(img, "harimau", 850, 1340, .8, t=c.t, balik=True)
    d = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(2)
    for _ in range(90):
        x, y = rng.uniform(0, W), (rng.uniform(0, 1100) + c.t * rng.uniform(140, 300)) % 1100 + 330
        w_ = rng.choice([MERAH, KUNING, PUTIH, (80, 190, 120), (90, 150, 240)])
        d.rectangle((x, y, x + 12, y + 18), fill=w_ + (230,))
    besar(d, (540, 460), "22 JUNI 1966", int(134 * sk(c, .1)) + 1, KUNING, stroke=16)
    cap(img, 540, 850, "HUT JAKARTA KE-439", pw(c, tu) * (1 - pw(c, tr)), sk(c, tu), sudut=-4, uk=66)
    se.kartu(img, 540, 860, "Ali Sadikin", "Gubernur Jakarta", MERAH, alpha=pw(c, tr), tiang=False, skala=1.6 * sk(c, tr))
    hdr(img, "Ragunan resmi dibuka")
    return img


def tirai(img, buka, t):
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle((0, 1180, W, H), fill=(94, 56, 32, 255))
    for i in range(12):
        d.line((i * 98, 1180, i * 98 - (540 - i * 98) * .5, H), fill=(66, 38, 22, 255), width=5)
    lb = lerp(545, 150, buka)
    for sisi in (0, 1):
        n = 7
        for i in range(n):
            a, b = i * lb / n, (i + 1) * lb / n + 2
            if sisi:
                a, b = W - b, W - a
            d.rectangle((a, 520, b, 1200 + 8 * math.sin(t * 2 + i)), fill=((168, 28, 34) if i % 2 else (128, 16, 26)) + (255,))
    for i in range(9):
        d.pieslice((i * 120 - 4, 440, i * 120 + 128, 620), 0, 180, fill=(188, 34, 38, 255), outline=(230, 180, 70, 255), width=6)
    d.rectangle((0, 340, W, 530), fill=(120, 14, 24, 255))


def a_tim(c):
    tj, tt, td = w(c, "taman"), w(c, "tempat"), w(c, "dulu")
    if c.t < tj:
        img = latar((40, 30, 60), (10, 8, 20), (255, 190, 110), .5)
        kandang(img, 540, 1270, 760, 560)
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 990), "?", int(420 + 20 * math.sin(c.t * 8)), KUNING, stroke=22)
        besar(d, (540, 470), "BEKAS KANDANGNYA?", 78, PUTIH, stroke=14)
    elif c.t < td - .05:
        img = latar((60, 30, 60), (16, 8, 24), (255, 214, 130), 1.0, 860)
        lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lap).polygon([(440, 500), (640, 500), (880, 1240), (200, 1240)], fill=(255, 240, 180, 60))
        img.alpha_composite(lap)
        tirai(img, se.ease_out((c.t - tj) / .9), c.t)
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 780), "TAMAN", int(110 * sk(c, tj)) + 1, PUTIH, stroke=15)
        besar(d, (540, 900), "ISMAIL MARZUKI", int(84 * sk(c, tj + .2)) + 1, KUNING, stroke=14)
        cap(img, 540, 1060, "SEJAK 1968", pw(c, tt), sk(c, tt), sudut=-4, uk=62)
        d = ImageDraw.Draw(img, "RGBA")
        for i in range(9):
            x = 60 + i * 120
            d.ellipse((x - 34, 1262, x + 34, 1330), fill=(20, 12, 18, 255))
            d.rounded_rectangle((x - 54, 1322, x + 54, 1420), 30, fill=(20, 12, 18, 255))
    else:
        img = siang(c.t, (232, 206, 150), (246, 232, 196), (150, 160, 84))
        kandang(img, 290, 1270, 430, 430, latar_=(206, 212, 176), isi="rusa", t=c.t)
        kandang(img, 790, 1270, 430, 430, latar_=(206, 212, 176), isi="orangutan", t=c.t)
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 470), "DULU: SATWA", int(116 * sk(c, td)) + 1, PUTIH, stroke=15)
        besar(d, (540, 620), "SEKARANG: SENI", int(98 * sk(c, td + .5)) + 1, KUNING, alpha=pw(c, td + .5), stroke=15)
    hdr(img, "Cikini Raya No. 73")
    return img


def a_penutup(c):
    tf, ts = w(c, "follow"), w(c, "pelukis")
    img = siang(c.t)
    a = 1 - pw(c, tf)
    ti = w(c, "ingat")
    if a > 0:
        if c.t < ti:
            gapura(img, 540, 1090, "RAGUNAN", "Taman Margasatwa", .96)
            hewan(img, "gajah", 260, 1310, .85, t=c.t)
            hewan(img, "orangutan", 800, 1310, .85, t=c.t)
        else:
            kuda_lukis(img, 540, 900, 1.05 * (.8 + .2 * sk(c, ti)), 1, 1)
        d = ImageDraw.Draw(img, "RGBA")
        if c.t >= ti:
            besar(d, (540, 440), "BERAWAL DARI PELUKIS", int(73 * sk(c, ts - .8)) + 1, KUNING, alpha=a * pw(c, ts - .8), stroke=14)
    e = pw(c, tf)
    if e > 0:
        se.tint(img, (10, 6, 14), .55 * e)
        m = maskot()
        if m is not None:
            se.tempel(img, m, e, (540 - m.width // 2, int(520 - abs(math.sin(c.t * 5)) * 18)))
        lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lap)
        s = sk(c, tf)
        dl.rounded_rectangle((540 - 380 * s, 920, 540 + 380 * s, 1050), 40, fill=(200, 52, 44, 245))
        dl.text((540, 985), "NGOMONGIN SEJARAH", font=se.font("caption", int(56 * s) + 1), fill=PUTIH, anchor="mm")
        dl.text((540, 1120), "Follow buat cerita berikutnya", font=se.font("ui", 46), fill=PUTIH, anchor="mm",
                stroke_width=4, stroke_fill=(0, 0, 0))
        se.tempel(img, lap, e)
    hdr(img, "Dari Cikini ke Pasar Minggu", a)
    return img


ADEGAN = [
    Adegan("hook", "Ratusan satwa ini pindah rumah malam-malam. Lagi rame Ragunan gratis, kan? Nah, dulu kebun binatangnya "
                   "bukan di situ. Dan bekas kandangnya, sekarang jadi tempat yang nggak bakal kamu sangka.",
           a_hook, transisi=False),
    Adegan("ramai", "Libur Natal ini, sampai siang aja, udah empat puluh ribu orang lebih yang datang ke Ragunan.", a_ramai),
    Adegan("cikini", "Padahal awalnya, kebun binatang ini ada di Cikini. Berdiri tahun seribu delapan ratus enam puluh empat, "
                     "namanya Planten en Dierentuin. Artinya, kebun tanaman dan binatang.", a_cikini),
    Adegan("pelukis", "Tanahnya dari siapa? Dari seorang pelukis! Raden Saleh, maestro lukis kita, menghibahkan sekitar "
                      "sepuluh hektare lahannya.", a_pelukis),
    Adegan("sempit", "Habis merdeka, namanya ganti jadi Kebun Binatang Cikini. Tapi kawasannya makin padat, lahannya "
                     "nggak cukup lagi.", a_sempit),
    Adegan("lahan", "Nah, ini bagian serunya. Tahun seribu sembilan ratus enam puluh empat, Jakarta nyiapin lahan baru "
                    "di Pasar Minggu. Luasnya tiga puluh hektare, tiga kali lipat!", a_lahan),
    Adegan("pindah", "Masalahnya, gimana mindahin lebih dari empat ratus lima puluh satwa? Ada mamalia, reptil, burung. "
                     "Jawabannya: diangkut malam-malam, sama Benjamin Galstaun dan rekannya, Ulla.", a_pindah),
    Adegan("ulla", "Ulla ini orang Jerman. Saking sayangnya sama satwa, dia tinggal di dalam Ragunan lima puluh lima tahun, "
                   "ngerawat orangutan.", a_ulla),
    Adegan("resmi", "Dua puluh dua Juni seribu sembilan ratus enam puluh enam, pas ulang tahun Jakarta, Gubernur Ali Sadikin "
                    "meresmikan Ragunan.", a_resmi),
    Adegan("tim", "Terus, bekas kandangnya di Cikini jadi apa? Jadi Taman Ismail Marzuki! Sekarang tempat nonton seni. "
                  "Dulu, nonton satwa.", a_tim),
    Adegan("penutup", "Jadi kalau kamu ke Ragunan, ingat: semuanya berawal dari tanah seorang pelukis. Follow Ngomongin "
                      "Sejarah buat cerita berikutnya!", a_penutup),
]
