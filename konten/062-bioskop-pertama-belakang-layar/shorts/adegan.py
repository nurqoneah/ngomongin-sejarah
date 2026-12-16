"""Shorts ±86 detik: Bioskop pertama di Indonesia (Kebon Jahe, Tanah Abang, 1900) & "kelas kambing".

Tren pemicu: ramai film Avengers: Doomsday di bioskop (pertengahan Desember 2026).
Ilustrasi: ruang bioskop tempo dulu (layar, sorot proyektor, siluet penonton), peta Jawa, karcis.
Tidak menampilkan wajah tokoh: hanya siluet kepala penonton, kartu nama, dan benda.
Waktu animasi di dalam adegan pakai fraksi durasi: ctx.p(0.2, 0.5).
"""

import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageOps

import peta_data as pd
import shorts_engine as se
from shorts_engine import MERAH, PUTIH, TINTA, W, H, KUNING, Adegan, Kamera, Peta, back_out, clamp, lerp

NAMA_FILE = "bioskop-pertama-belakang-layar-shorts"
SUARA = "id-ID-ArdiNeural"
KECEPATAN = "+15%"
NADA = "-2Hz"
JUDUL = "BIOSKOP PERTAMA KITA"

MASKOT = Path(__file__).resolve().parents[3] / "branding" / "maskot.png"
KREM_LABEL = (240, 225, 190)
COKLAT = (120, 80, 45)
BIRU = (30, 70, 130)
HIJAU_TUA = (30, 110, 60)
EMAS = (240, 190, 60)
GELAP = (60, 42, 30)
LAYAR = (236, 228, 204)
SILUET = (10, 8, 14)
SEPIA = (70, 52, 36)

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

# ------------------------------------------------------------------ peta

print("  menyiapkan peta Jawa...")
JAWA = Peta(103.0, 116.0, -16.0, 2.0, 130, [], [(-7.5, 110.4, 0.5), (-7.0, 107.6, 0.6), (-7.9, 112.9, 0.5)],
            seed=62, darat=pd.SEMUA)

BATAVIA = (-6.18, 106.82)
BANDUNG = (-6.92, 107.61)


# ------------------------------------------------------------------ helper

def cam(peta, lat, lon, zoom):
    x, y = peta.px(lat, lon)
    return (x, y, zoom)


def layar_px(peta, kamera, ll):
    return kamera.layar(*peta.px(*ll))


def peta_gambar(peta, kamera, gelap=0.0):
    img = se.render_peta(peta, kamera)
    if gelap > 0:
        se.tint(img, (12, 8, 4), gelap)
    return img, ImageDraw.Draw(img, "RGBA")


def besar(d, xy, isi, uk, warna=PUTIH, alpha=1.0, stroke=9, sw=(0, 0, 0)):
    se.teks(d, xy, isi, uk, warna, nama_font="caption", stroke=stroke, stroke_warna=sw, alpha=alpha)


def hdr(img, sub="", alpha=1.0):
    se.header(img, JUDUL, sub, alpha)


def skl(c, mulai, lama=0.1):
    return back_out((c.t / c.d - mulai) / lama)


def titik(d, x, y, r=12, warna=MERAH):
    d.ellipse((x - r, y - r, x + r, y + r), fill=warna + (255,), outline=PUTIH + (255,), width=3)


def cap(img, cx, cy, isi, alpha=1.0, skala=1.0, sudut=-12, warna=(200, 30, 25), uk=96):
    """Stempel miring."""
    if alpha <= 0.01 or skala <= 0.01:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lap)
    f = se.font("caption", int(uk * skala) + 1)
    lw = f.getlength(isi) + 70 * skala
    lh = uk * skala * 1.5
    dl.rounded_rectangle((cx - lw / 2, cy - lh / 2, cx + lw / 2, cy + lh / 2), 18, fill=(250, 240, 215, 225),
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


def perkamen():
    if "perkamen" not in _CACHE:
        _CACHE["perkamen"] = se.latar_tekstur(W, H, 84).convert("RGBA")
    return _CACHE["perkamen"].copy()


# ------------------------------------------------------------------ ilustrasi bioskop

def ruang():
    """Ruang gelap bioskop: dinding gedek + lantai."""
    if "ruang" not in _CACHE:
        img = gradien((16, 12, 24), (46, 30, 28), sampai=1500)
        d = ImageDraw.Draw(img, "RGBA")
        for x in range(0, W, 54):  # anyaman dinding
            d.line((x, 360, x, 1160), fill=(70, 50, 40, 46), width=3)
        for y in range(360, 1160, 46):
            d.line((0, y, W, y), fill=(70, 50, 40, 30), width=2)
        d.rectangle((0, 1160, W, H), fill=(22, 15, 14, 255))
        d.line((0, 1160, W, 1160), fill=(90, 62, 44, 255), width=5)
        _CACHE["ruang"] = img
    return _CACHE["ruang"].copy()


def kepala(d, x, y, r=44, warna=SILUET, peci=False, a=255):
    """Siluet penonton dari belakang. (x, y) = pusat kepala."""
    w = warna + (a,)
    d.ellipse((x - r * 1.9, y + r * 0.75, x + r * 1.9, y + r * 3.6), fill=w)
    d.rectangle((x - r * 0.42, y + r * 0.5, x + r * 0.42, y + r * 1.2), fill=w)
    d.ellipse((x - r, y - r, x + r, y + r), fill=w)
    if peci:
        d.polygon([(x - r * 0.95, y - r * 0.35), (x - r * 0.8, y - r * 1.5), (x + r * 0.8, y - r * 1.5),
                   (x + r * 0.95, y - r * 0.35)], fill=w)


def barisan(d, y, n, r, seed, geser=0.0, t=0.0, peci_di=None):
    rng = random.Random(seed)
    jarak = W / n
    for i in range(n):
        x = jarak * (i + 0.5) + geser + rng.uniform(-14, 14)
        yy = y + rng.uniform(-10, 10) + math.sin(t * 1.3 + i * 1.7) * 3
        kepala(d, x, yy, r * rng.uniform(0.9, 1.08), peci=(peci_di == i))


def isi_kereta(d, w, h, t):
    """Isi layar: kereta kuda kerajaan lewat (siluet sepia) + mahkota."""
    gy = h * 0.78
    d.line((0, gy, w, gy), fill=SEPIA + (255,), width=5)
    for i in range(7):  # deretan gedung
        x = (i * 150 - (t * 26) % 150)
        tg = 90 + (i * 37) % 70
        d.rectangle((x, gy - tg - 60, x + 110, gy - 60), fill=(150, 132, 104, 255))
        d.polygon([(x - 6, gy - tg - 60), (x + 116, gy - tg - 60), (x + 55, gy - tg - 100)], fill=(150, 132, 104, 255))
    x = w * 0.56 + math.sin(t * 0.9) * 26
    s = h / 430
    c = SEPIA + (255,)
    # kereta
    d.rounded_rectangle((x - 120 * s, gy - 150 * s, x + 20 * s, gy - 52 * s), 26 * s, fill=c)
    d.rectangle((x - 96 * s, gy - 136 * s, x - 56 * s, gy - 96 * s), fill=LAYAR + (255,))
    d.rectangle((x - 40 * s, gy - 136 * s, x, gy - 96 * s), fill=LAYAR + (255,))
    for ox, r in ((-92, 34), (-6, 28)):
        cx = x + ox * s
        d.ellipse((cx - r * s, gy - 2 * r * s, cx + r * s, gy), outline=c, width=max(3, int(7 * s)))
        for j in range(4):
            sd = t * 4 + j * math.pi / 4
            d.line((cx - math.cos(sd) * r * s, gy - r * s - math.sin(sd) * r * s, cx + math.cos(sd) * r * s,
                    gy - r * s + math.sin(sd) * r * s), fill=c, width=max(2, int(4 * s)))
    # mahkota di atap
    mx, my = x - 50 * s, gy - 150 * s
    d.polygon([(mx - 30 * s, my), (mx - 34 * s, my - 34 * s), (mx - 14 * s, my - 16 * s), (mx, my - 42 * s),
               (mx + 14 * s, my - 16 * s), (mx + 34 * s, my - 34 * s), (mx + 30 * s, my)], fill=c)
    # kuda
    kx = x + 120 * s
    d.line((x + 20 * s, gy - 80 * s, kx - 50 * s, gy - 84 * s), fill=c, width=max(2, int(5 * s)))
    d.ellipse((kx - 56 * s, gy - 116 * s, kx + 44 * s, gy - 62 * s), fill=c)
    d.polygon([(kx + 20 * s, gy - 100 * s), (kx + 62 * s, gy - 160 * s), (kx + 84 * s, gy - 150 * s),
               (kx + 50 * s, gy - 78 * s)], fill=c)
    d.ellipse((kx + 54 * s, gy - 176 * s, kx + 106 * s, gy - 140 * s), fill=c)
    for i, ox in enumerate((-40, -18, 16, 34)):
        ay = math.sin(t * 7 + i * 1.6) * 14 * s
        d.line((kx + ox * s, gy - 70 * s, kx + ox * s + ay, gy), fill=c, width=max(3, int(9 * s)))


def isi_teks(isi, uk=0.3, sub=""):
    def f(d, w, h, t):
        d.rounded_rectangle((w * 0.06, h * 0.1, w * 0.94, h * 0.9), 18, outline=SEPIA + (255,), width=6)
        d.text((w / 2, h * (0.44 if sub else 0.5)), isi, font=se.font("judul", int(h * uk)), fill=SEPIA + (255,),
               anchor="mm")
        if sub:
            d.text((w / 2, h * 0.72), sub, font=se.font("tangan", int(h * 0.13)), fill=SEPIA + (255,), anchor="mm")
    return f


def isi_gabung(*fs):
    def f(d, w, h, t):
        for g in fs:
            g(d, w, h, t)
    return f


def layar_film(img, box, isi, t, cermin=False, terang=1.0):
    """Layar bioskop berisi gambar (bisa dicerminkan) + goresan film + kedip."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    kedip = 0.93 + 0.07 * math.sin(t * 31) * math.sin(t * 7.3)
    se.glow(img, (x0 + x1) / 2, (y0 + y1) / 2, int(w * 0.72), (255, 236, 190), 0.55 * terang * kedip)
    lyr = Image.new("RGBA", (w, h), LAYAR + (255,))
    d = ImageDraw.Draw(lyr, "RGBA")
    isi(d, w, h, t)
    rng = random.Random(int(t * 12))
    for _ in range(5):
        x = rng.uniform(0, w)
        d.line((x, 0, x + rng.uniform(-6, 6), h), fill=(40, 30, 20, rng.randint(40, 110)), width=rng.choice((1, 2, 3)))
    for _ in range(10):
        x, y, r = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(2, 7)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(40, 30, 20, 120))
    if cermin:
        lyr = ImageOps.mirror(lyr)
    if terang * kedip < 0.999:
        se.tint(lyr, (20, 14, 10), 1 - terang * kedip)
    img.alpha_composite(lyr, (int(x0), int(y0)))
    d2 = ImageDraw.Draw(img, "RGBA")
    d2.rectangle((x0 - 10, y0 - 10, x1 + 10, y1 + 10), outline=(30, 20, 14, 255), width=10)
    return d2


def sorot(img, asal, box, alpha=0.22):
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    x0, y0, x1, y1 = box
    d.polygon([asal, (x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill=(255, 240, 190, int(255 * alpha)))
    se.tempel(img, lap, 1.0)


def not_musik(d, x, y, s=1.0, a=255, warna=(255, 225, 140)):
    w = warna + (a,)
    d.ellipse((x - 20 * s, y - 14 * s, x + 14 * s, y + 14 * s), fill=w)
    d.line((x + 12 * s, y, x + 12 * s, y - 84 * s), fill=w, width=max(2, int(7 * s)))
    d.polygon([(x + 12 * s, y - 84 * s), (x + 50 * s, y - 58 * s), (x + 12 * s, y - 52 * s)], fill=w)


def karcis(img, cx, cy, judul, harga, warna, alpha=1.0, skala=1.0, sub="", lebar=760, sorotan=False):
    if alpha <= 0.01 or skala <= 0.01:
        return
    lw, lh = int(lebar * skala), int(190 * skala)
    lap = Image.new("RGBA", (lw + 40, lh + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    d.rounded_rectangle((26, 30, lw + 26, lh + 30), 22, fill=(0, 0, 0, 90))
    d.rounded_rectangle((20, 20, lw + 20, lh + 20), 22, fill=(250, 238, 205, 255) if not sorotan else (255, 226, 200, 255),
                        outline=warna + (255,), width=max(3, int(7 * skala)))
    xs = 20 + lw * 0.56
    for y in range(34, lh + 10, 22):
        d.ellipse((xs - 5, y, xs + 5, y + 10), fill=warna + (255,))
    for yy in (20, lh + 20):
        d.ellipse((xs - 20, yy - 20, xs + 20, yy + 20), fill=(0, 0, 0, 0))
    d.text((20 + lw * 0.28, 20 + lh * (0.38 if sub else 0.5)), judul, font=se.font("judul", int(54 * skala) + 1),
           fill=TINTA, anchor="mm")
    if sub:
        d.text((20 + lw * 0.28, 20 + lh * 0.74), sub, font=se.font("tangan", int(30 * skala) + 1), fill=warna,
               anchor="mm")
    d.text((20 + lw * 0.78, 20 + lh * 0.5), harga, font=se.font("caption", int(50 * skala) + 1), fill=warna,
           anchor="mm")
    se.tempel(img, lap, alpha, (int(cx - lap.width / 2), int(cy - lap.height / 2)))


def rumah_bioskop(d, cx, by, s=1.0, alpha=1.0):
    """Rumah beratap limasan dengan papan BIOSCOOP. (cx, by) = tengah-bawah."""
    if alpha <= 0.01 or s <= 0.01:
        return
    a = int(255 * alpha)
    gr = GELAP + (a,)
    lw = max(2, int(4 * s))
    d.rectangle((cx - 250 * s, by - 170 * s, cx + 250 * s, by), fill=(236, 222, 190, a), outline=gr, width=lw)
    d.polygon([(cx - 300 * s, by - 170 * s), (cx + 300 * s, by - 170 * s), (cx + 170 * s, by - 300 * s),
               (cx - 170 * s, by - 300 * s)], fill=(150, 60, 45, a), outline=gr)
    for ox in (-230, -110, 110, 230):  # tiang beranda
        d.rectangle((cx + ox * s - 8 * s, by - 170 * s, cx + ox * s + 8 * s, by), fill=(250, 244, 226, a), outline=gr)
    d.rectangle((cx - 36 * s, by - 120 * s, cx + 36 * s, by), fill=(90, 60, 40, a))
    for ox in (-170, 170):
        d.rectangle((cx + ox * s - 34 * s, by - 124 * s, cx + ox * s + 34 * s, by - 50 * s), fill=(255, 225, 140, a),
                    outline=gr, width=lw)
        d.line((cx + ox * s, by - 124 * s, cx + ox * s, by - 50 * s), fill=gr, width=max(1, int(3 * s)))
    d.rectangle((cx - 150 * s, by - 232 * s, cx + 150 * s, by - 178 * s), fill=(50, 36, 28, a), outline=EMAS + (a,),
                width=lw)
    d.text((cx, by - 205 * s), "GAMBAR IDOEP", font=se.font("ui", int(30 * s) + 1), fill=(250, 240, 215, a),
           anchor="mm")
    d.rectangle((cx - 330 * s, by, cx + 330 * s, by + 10 * s), fill=(90, 110, 60, a))


# ------------------------------------------------------------------ adegan

BOX_BLK = (130, 650, 950, 1110)  # layar dilihat dari belakang


def dari_belakang(c, isi, terang=1.0, peci_di=None):
    """Pemandangan penonton di belakang layar: gambar di layar tercermin."""
    img = ruang()
    layar_film(img, BOX_BLK, isi, c.t, cermin=True, terang=terang)
    # lampu proyektor tembus dari balik layar
    se.glow(img, 540, 870, 150, (255, 250, 225), 0.5 + 0.12 * math.sin(c.t * 23))
    d = ImageDraw.Draw(img, "RGBA")
    barisan(d, 1150, 5, 50, 7, t=c.t)
    barisan(d, 1275, 4, 66, 9, t=c.t + 1, peci_di=peci_di)
    return img, d


def a_hook(c):
    img, d = dari_belakang(c, isi_gabung(isi_kereta, lambda d, w, h, t: d.text(
        (w / 2, h * 0.14), "GAMBAR IDOEP", font=se.font("judul", int(h * 0.15)), fill=SEPIA + (255,), anchor="mm")))
    s = 0.88 + 0.12 * back_out(c.t / 0.3)
    besar(d, (540, 405), "NONTON DARI", int(100 * s), PUTIH, stroke=10)
    besar(d, (540, 535), "BELAKANG LAYAR", int(112 * s), KUNING, stroke=11)
    a = c.p(0.22, 0.28) * (1 - c.p(0.58, 0.63))
    se.kartu(img, 540, 1290, "Lagi rame: Avengers: Doomsday di bioskop", "Desember 2026", MERAH, alpha=a,
             tiang=False, skala=skl(c, 0.22))
    b = c.p(0.44, 0.5) * (1 - c.p(0.66, 0.7))
    if b > 0:
        cap(img, 540, 880, "DULU BEDA BANGET", b, skl(c, 0.44), sudut=-8, uk=84)
    e = c.p(0.76, 0.83)
    if e > 0:
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 1250), "Salah satunya…", 70, PUTIH, alpha=e, stroke=8)
        besar(d, (540, 1340), "calon presiden?", 84, KUNING, alpha=c.p(0.84, 0.9), stroke=9)
    return img


def a_rumah(c):
    kamera = se.kamera_antara(cam(JAWA, -7.0, 108.6, 1.0), cam(JAWA, -6.6, 107.4, 2.0), c.p(0.05, 0.4))
    img, d = peta_gambar(JAWA, kamera, gelap=0.35 * c.p(0.3, 0.42))
    xb, yb = layar_px(JAWA, kamera, BATAVIA)
    se.glow(img, xb, yb, 170, (255, 210, 110), 1.0 + 0.3 * math.sin(c.t * 6))
    d = ImageDraw.Draw(img, "RGBA")
    titik(d, xb, yb, 15)
    se.kartu(img, clamp(xb + 30, 260, 800), yb - 100, "Batavia (Jakarta)", "", MERAH, alpha=1 - c.p(0.3, 0.36),
             tiang=False)
    s0 = back_out(c.t / 0.3)
    besar(d, (540, 430), "BUKAN GEDUNG MEGAH", int(82 * s0) + 1, KUNING, alpha=1 - c.p(0.3, 0.36))
    b = c.p(0.34, 0.42)
    if b > 0:
        se.panel(img, (90, 400, 990, 1320), alpha=b)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 470), "CUMA SEBUAH RUMAH", 64, (170, 30, 20), nama_font="caption", alpha=b)
        rumah_bioskop(d, 540, 900, 1.15 * skl(c, 0.36), b)
        se.teks(d, (540, 985), "Kebon Jahe, Tanah Abang", 58, TINTA, nama_font="judul", alpha=c.p(0.46, 0.53))
        se.teks(d, (540, 1055), "Batavia", 42, (90, 70, 50), alpha=c.p(0.6, 0.66))
        se.teks(d, (540, 1170), "5 Desember 1900", 92, (170, 30, 20), nama_font="caption", alpha=c.p(0.72, 0.79))
        se.teks(d, (540, 1262), "menurut iklan koran Bintang Betawi", 30, (90, 70, 50), nama_font="ui",
                alpha=c.p(0.8, 0.86))
    hdr(img, "Di mana?")
    return img


BOX_DPN = (150, 560, 930, 1000)  # layar dilihat dari depan


def dari_depan(c, isi, terang=1.0):
    img = ruang()
    sorot(img, (540, 1560), BOX_DPN, 0.10)
    d = layar_film(img, BOX_DPN, isi, c.t, terang=terang)
    return img, d


def a_film(c):
    img, d = dari_depan(c, isi_kereta)
    barisan(d, 1180, 5, 48, 11, t=c.t)
    barisan(d, 1300, 4, 62, 13, t=c.t + 1)
    s0 = back_out(c.t / 0.3)
    besar(d, (540, 440), "“GAMBAR IDOEP”", int(96 * s0) + 1, KUNING, alpha=1 - c.p(0.5, 0.55))
    cap(img, 540, 780, "BUKAN SUPERHERO", c.p(0.36, 0.42) * (1 - c.p(0.54, 0.6)), skl(c, 0.36), sudut=-9, uk=80)
    b = c.p(0.58, 0.65)
    if b > 0:
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 440), "FILM PERTAMANYA", int(84 * skl(c, 0.58)) + 1, (255, 235, 190), alpha=b)
        se.kartu(img, 540, 1090, "Ratu Belanda & Pangeran Hendrik", "masuk kota Den Haag · rekaman tahun 1900",
                 BIRU, alpha=c.p(0.64, 0.7), tiang=False, skala=1.15 * skl(c, 0.64))
    hdr(img, "Tontonannya")
    return img


def _isi_bisu(d, w, h, t):
    isi_kereta(d, w, h, t)


def a_bisu(c):
    img, d = dari_depan(c, _isi_bisu)
    # ikon pengeras suara dicoret
    a = c.p(0.04, 0.1) * (1 - c.p(0.5, 0.56))
    if a > 0:
        lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lap)
        cx, cy = 540, 780
        dl.ellipse((cx - 130, cy - 130, cx + 130, cy + 130), fill=(250, 240, 215, 235), outline=(200, 30, 25, 255),
                   width=14)
        dl.rectangle((cx - 70, cy - 30, cx - 30, cy + 30), fill=TINTA + (255,))
        dl.polygon([(cx - 30, cy - 30), (cx + 30, cy - 76), (cx + 30, cy + 76), (cx - 30, cy + 30)], fill=TINTA + (255,))
        dl.line((cx - 88, cy + 88, cx + 88, cy - 88), fill=(200, 30, 25, 255), width=16)
        se.tempel(img, lap, a)
        d = ImageDraw.Draw(img, "RGBA")
    s0 = back_out(c.t / 0.3)
    besar(d, (540, 440), "FILMNYA BISU", int(110 * s0) + 1, KUNING, alpha=1 - c.p(0.5, 0.56))
    b = c.p(0.52, 0.6)
    if b > 0:
        besar(d, (540, 440), "DIIRINGI ORKES", int(92 * skl(c, 0.52)) + 1, (255, 235, 190), alpha=b)
        for i in range(7):
            f = (c.t * 0.35 + i / 7) % 1.0
            x = 120 + i * 140 + math.sin(c.t * 2 + i) * 30
            y = 1340 - 330 * f
            not_musik(d, x, y, 0.9 + 0.3 * ((i * 3) % 4) / 3, int(255 * b * (1 - f) ** 0.6))
    barisan(d, 1300, 4, 62, 15, t=c.t)
    se.kartu(img, 540, 1110, "…yang sering nggak nyambung sama gambarnya", "", COKLAT, alpha=c.p(0.78, 0.84),
             tiang=False, skala=skl(c, 0.78))
    hdr(img, "Tanpa suara")
    return img


def a_harga(c):
    img = perkamen()
    d = ImageDraw.Draw(img, "RGBA")
    s0 = back_out(c.t / 0.3)
    besar(d, (540, 440), "TIKETNYA?", int(120 * s0) + 1, (255, 235, 190), sw=(20, 12, 4))
    karcis(img, 540, 700, "Paling mahal", "2 gulden", (170, 30, 20), c.p(0.1, 0.18), skl(c, 0.1), sub="kelas I")
    karcis(img, 540, 960, "Paling murah", "½ gulden", HIJAU_TUA, c.p(0.58, 0.66), skl(c, 0.58))
    d = ImageDraw.Draw(img, "RGBA")
    se.teks(d, (540, 1180), "Bioskop Kebon Jahe, Desember 1900", 40, (90, 70, 50), alpha=c.p(0.3, 0.4))
    hdr(img, "Harga karcis")
    return img


def a_kelas(c):
    img = perkamen()
    se.tint(img, (12, 8, 4), 0.3)
    d = ImageDraw.Draw(img, "RGBA")
    s0 = back_out(c.t / 0.3)
    besar(d, (540, 440), "PALING NYESEK…", int(96 * s0) + 1, KUNING, alpha=1 - c.p(0.26, 0.31))
    b = c.p(0.3, 0.36)
    if b > 0:
        besar(d, (540, 420), "1903", int(130 * skl(c, 0.3)) + 1, (255, 235, 190), alpha=b)
        se.teks(d, (540, 520), "harga karcis The Royal Bioscope", 38, (255, 235, 190), nama_font="ui", alpha=b,
                stroke=4, stroke_warna=(20, 12, 4))
    karcis(img, 540, 640, "Loge", "f 1", COKLAT, c.p(0.36, 0.42), 0.8 * skl(c, 0.36))
    karcis(img, 540, 800, "Kelas 1", "f 1", COKLAT, c.p(0.42, 0.48), 0.8 * skl(c, 0.42))
    karcis(img, 540, 960, "Kelas 2", "f 0,50", COKLAT, c.p(0.48, 0.54), 0.8 * skl(c, 0.48))
    k3 = c.p(0.58, 0.66)
    if k3 > 0:
        se.glow(img, 540, 1150, 420, (255, 120, 90), 0.5 * k3 * (1 + 0.2 * math.sin(c.t * 7)))
    karcis(img, 540, 1150, "Kelas 3", "f 0,25", (190, 30, 25), k3, 1.0 * skl(c, 0.58),
           sub="“orang Slam dan Jawa saja”", lebar=860, sorotan=True)
    d = ImageDraw.Draw(img, "RGBA")
    se.teks(d, (540, 1300), "Slam = sebutan untuk orang Betawi muslim", 30, (255, 235, 190), nama_font="ui",
            alpha=c.p(0.72, 0.8), stroke=4, stroke_warna=(20, 12, 4))
    hdr(img, "Duduk per kelas")
    return img


def a_kambing(c):
    """Penampang samping ruang bioskop: proyektor – penonton – layar – penonton belakang layar."""
    img = gradien((16, 12, 24), (46, 30, 28), sampai=1500)
    GYK = 1090
    XL = 790
    sorot(img, (150, 800), (XL - 4, 640, XL, 1010), 0.2)
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle((0, GYK, W, H), fill=(22, 15, 14, 255))
    d.line((0, GYK, W, GYK), fill=(90, 62, 44, 255), width=5)
    # proyektor
    d.rectangle((70, 770, 160, 840), fill=(60, 60, 70, 255), outline=(20, 20, 24, 255), width=4)
    d.ellipse((60, 700, 120, 760), outline=(60, 60, 70, 255), width=10)
    d.ellipse((112, 700, 172, 760), outline=(60, 60, 70, 255), width=10)
    d.line((115, 840, 90, GYK), fill=(60, 60, 70, 255), width=8)
    d.line((115, 840, 140, GYK), fill=(60, 60, 70, 255), width=8)
    # sorotan kelompok
    dpn = c.p(0.46, 0.54)
    blk = c.p(0.74, 0.82)
    if dpn > 0:
        se.glow(img, 705, 1000, 130, (255, 200, 90), 0.8 * dpn * (1 - 0.6 * blk))
    if blk > 0:
        se.glow(img, 925, 1000, 180, (255, 90, 70), 0.9 * blk * (1 + 0.2 * math.sin(c.t * 7)))
    d = ImageDraw.Draw(img, "RGBA")
    # layar (tampak samping)
    d.rectangle((XL - 8, 630, XL + 8, 1020), fill=LAYAR + (255,), outline=(30, 20, 14, 255), width=3)
    d.line((XL, 1020, XL, GYK), fill=(90, 62, 44, 255), width=8)
    se.teks(d, (XL, 596), "layar", 36, (255, 235, 190), nama_font="tangan")
    # penonton: (x, warna)
    for x in (255, 335, 415):
        kepala(d, x, 985, 28, (96, 88, 120))
    for x in (510, 585):
        kepala(d, x, 985, 28, (96, 88, 120))
    for x in (670, 735):
        kepala(d, x, 985, 28, (190, 140, 60) if dpn > 0.5 else (96, 88, 120))
    ab = c.p(0.7, 0.78)
    for x in (860, 930, 1000):
        kepala(d, x, 985, 28, (210, 70, 55), a=int(255 * max(ab, 0.0)))
    se.kartu(img, 335, 1190, "makin jauh dari layar", "makin mahal", COKLAT, alpha=c.p(0.3, 0.38) * (1 - blk),
             tiang=False, skala=skl(c, 0.3))
    se.kartu(img, 690, 1290, "paling depan, nempel layar", "", EMAS, alpha=dpn, tiang=False, skala=skl(c, 0.46))
    se.kartu(img, 800, 1190, "…atau DI BELAKANG layar", "", MERAH, alpha=blk, tiang=False, skala=1.1 * skl(c, 0.74))
    d = ImageDraw.Draw(img, "RGBA")
    s0 = back_out(c.t / 0.3)
    besar(d, (540, 430), "JULUKANNYA…", int(92 * s0) + 1, PUTIH, alpha=1 - c.p(0.2, 0.25))
    b = c.p(0.24, 0.3)
    if b > 0:
        besar(d, (540, 430), "KELAS KAMBING", int(118 * skl(c, 0.24)) + 1, KUNING, alpha=b, stroke=10)
        se.teks(d, (540, 530), "sebutan kelas paling murah", 36, (255, 235, 190), nama_font="ui", alpha=b, stroke=4,
                stroke_warna=(0, 0, 0))
    hdr(img, "Duduknya di mana?")
    return img


def a_karno(c):
    k = c.t / c.d
    img, d = dari_belakang(c, isi_gabung(isi_kereta, lambda d, w, h, t: d.text(
        (w / 2, h * 0.14), "BIOSCOOP", font=se.font("judul", int(h * 0.17)), fill=SEPIA + (255,), anchor="mm")),
                           peci_di=1 if k > 0.6 else None)
    s0 = back_out(c.t / 0.3)
    besar(d, (540, 420), "GAMBARNYA KEBALIK", int(88 * s0) + 1, KUNING, alpha=1 - c.p(0.4, 0.45))
    se.teks(d, (540, 530), "tulisannya juga", 44, (255, 235, 190), nama_font="ui", alpha=c.p(0.16, 0.22) * (1 - c.p(0.4, 0.45)),
            stroke=4, stroke_warna=(0, 0, 0))
    b = c.p(0.62, 0.7)
    if b > 0:
        # sorot penonton berpeci (baris depan, kursi ke-2)
        se.glow(img, 400, 1250, 220, (255, 210, 110), 0.9 * b * (1 + 0.15 * math.sin(c.t * 6)))
        d = ImageDraw.Draw(img, "RGBA")
        barisan(d, 1275, 4, 66, 9, t=c.t + 1, peci_di=1)
        besar(d, (540, 400), "SUKARNO", int(150 * skl(c, 0.62)) + 1, KUNING, alpha=b, stroke=11)
        se.teks(d, (540, 520), "remaja, nonton dari belakang layar", 40, (255, 235, 190), nama_font="ui",
                alpha=c.p(0.7, 0.76), stroke=4, stroke_warna=(0, 0, 0))
        se.kartu(img, 540, 610, "“…hanya dapat menyewa tempat di belakang layar”", "otobiografi Bung Karno (Cindy Adams)",
                 MERAH, alpha=c.p(0.8, 0.86), tiang=False, skala=0.95 * skl(c, 0.8))
    return img


def a_lutung(c):
    kamera = se.kamera_antara(cam(JAWA, -6.6, 107.4, 2.0), cam(JAWA, -7.1, 107.9, 2.4), c.p(0.0, 0.3))
    img, d = peta_gambar(JAWA, kamera)
    xb, yb = layar_px(JAWA, kamera, BATAVIA)
    titik(d, xb, yb, 10, TINTA)
    se.teks(d, (xb + 20, yb - 44), "Batavia", 38, TINTA, stroke=5, stroke_warna=KREM_LABEL)
    xg, yg = layar_px(JAWA, kamera, BANDUNG)
    g = c.p(0.26, 0.34)
    se.glow(img, xg, yg, 170, (255, 210, 110), g * (1.0 + 0.3 * math.sin(c.t * 6)))
    d = ImageDraw.Draw(img, "RGBA")
    titik(d, xg, yg, 15)
    se.kartu(img, clamp(xg, 300, 780), yg - 90, "Bandung", "", MERAH, alpha=g, tiang=False, skala=skl(c, 0.26))
    s0 = back_out(c.t / 0.3)
    besar(d, (540, 430), "FILM BUATAN SINI?", int(86 * s0) + 1, PUTIH, alpha=1 - c.p(0.24, 0.3))
    b = c.p(0.3, 0.36) * (1 - c.p(0.7, 0.75))
    if b > 0:
        besar(d, (540, 430), "1926", int(150 * skl(c, 0.3)) + 1, (255, 235, 190), alpha=b, sw=(20, 12, 4))
    p = c.p(0.5, 0.57)
    if p > 0:
        se.panel(img, (110, 980, 970, 1300), alpha=p)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 1050), "Loetoeng Kasaroeng", 78, (170, 30, 20), nama_font="judul", alpha=p)
        se.teks(d, (540, 1140), "film cerita pertama yang dibuat di sini", 40, TINTA, alpha=p)
        se.teks(d, (540, 1220), "tayang perdana 31 Desember 1926", 40, (90, 70, 50), alpha=c.p(0.58, 0.64))
    e = c.p(0.76, 0.83)
    if e > 0:
        besar(d, (540, 420), "100 TAHUN", int(140 * skl(c, 0.76)) + 1, KUNING, alpha=e, stroke=11)
        se.teks(d, (540, 540), "akhir Desember 2026", 44, (255, 235, 190), nama_font="ui", alpha=e, stroke=4,
                stroke_warna=(0, 0, 0))
    hdr(img, "Dari penonton jadi pembuat")
    return img


_MASKOT = None


def maskot():
    global _MASKOT
    if _MASKOT is None and MASKOT.exists():
        m = Image.open(MASKOT).convert("RGBA").crop((140, 90, 940, 870))
        _MASKOT = m.resize((380, int(380 * m.height / m.width)), Image.LANCZOS)
    return _MASKOT


def a_penutup(c):
    img, d = dari_depan(c, isi_teks("TAMAT", 0.34), terang=0.8)
    barisan(d, 1300, 4, 62, 17, t=c.t)
    se.tint(img, (12, 8, 4), 0.25)
    a = c.p(0.02, 0.1) * (1 - c.p(0.56, 0.62))
    if a > 0:
        se.panel(img, (90, 420, 990, 760), alpha=a)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 500), "Pas duduk nyaman di bioskop…", 54, TINTA, nama_font="judul", alpha=a)
        se.teks(d, (540, 590), "ingat: dulu kursi itu", 44, (90, 70, 50), alpha=c.p(0.2, 0.28) * a)
        se.teks(d, (540, 670), "nggak buat semua orang", 60, (170, 30, 20), nama_font="caption",
                alpha=c.p(0.3, 0.38) * a)
    b = c.p(0.62, 0.7)
    if b > 0:
        se.tint(img, (12, 8, 4), 0.35 * b)
        m = maskot()
        if m is not None:
            loncat = abs(math.sin(c.t * 5)) * 18
            se.tempel(img, m, b, (540 - m.width // 2, int(520 - loncat)))
        lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lap)
        sk = back_out((c.t / c.d - 0.62) / 0.1)
        w2 = 380 * sk
        dl.rounded_rectangle((540 - w2, 920, 540 + w2, 1050), 40, fill=(200, 52, 44, 245))
        dl.text((540, 985), "NGOMONGIN SEJARAH", font=se.font("caption", int(56 * sk) + 1), fill=PUTIH, anchor="mm")
        dl.text((540, 1120), "Follow buat cerita berikutnya", font=se.font("ui", 46), fill=PUTIH, anchor="mm",
                stroke_width=4, stroke_fill=(0, 0, 0))
        se.tempel(img, lap, b)
    return img


ADEGAN = [
    Adegan("hook", "Dulu, ada yang nonton bioskop dari belakang layar. Lagi rame film Avengers baru, dan bioskop penuh? "
                   "Dulu, ceritanya beda banget. Dan salah satu penonton belakang "
                   "layar itu, kelak jadi presiden.", a_hook, transisi=False),
    Adegan("rumah", "Bioskop pertama kita, bukan gedung megah. Cuma sebuah rumah, di Tanah Abang, Batavia. "
                    "Lima Desember, tahun seribu sembilan ratus.", a_rumah),
    Adegan("film", "Orang-orang nyebutnya, gambar idup. Film pertamanya? Bukan superhero. Cuma rekaman Ratu "
                   "Belanda dan Pangeran Hendrik, masuk kota Den Haag.", a_film),
    Adegan("bisu", "Filmnya bisu. Nggak ada suaranya. Jadi, diiringi musik orkes, yang sering nggak "
                   "nyambung sama gambarnya.", a_bisu, transisi=False),
    Adegan("harga", "Tiketnya? Paling mahal, dua gulden. Paling murah, setengah gulden.", a_harga),
    Adegan("kelas", "Tapi yang paling nyesek, bukan harganya. Tahun sembilan belas nol tiga, ada bioskop yang bikin "
                    "kelas tiga, kelas paling murah, khusus buat pribumi.", a_kelas, transisi=False),
    Adegan("kambing", "Kelas termurah ini punya julukan. Kelas kambing. Duduknya, paling depan, nempel layar. Atau "
                      "malah, di belakang layar.", a_kambing),
    Adegan("karno", "Dari belakang layar, semua gambarnya kebalik. Tulisannya juga. Dan salah satu remaja yang nonton "
                    "dari situ, karena nggak punya uang, adalah Sukarno. Iya, Bung Karno.", a_karno),
    Adegan("lutung", "Film cerita pertama yang dibuat di sini, baru muncul tahun sembilan belas dua enam, di "
                     "Bandung. Judulnya, Lutung Kasarung. Akhir bulan ini, umurnya seratus tahun.", a_lutung),
    Adegan("penutup", "Jadi, pas duduk nyaman di bioskop nanti, ingat. Dulu, kursi itu nggak buat semua orang. "
                      "Follow Ngomongin Sejarah buat cerita berikutnya!", a_penutup),
]
