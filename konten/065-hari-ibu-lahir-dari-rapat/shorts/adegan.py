"""Shorts ±94 detik: Hari Ibu 22 Desember — lahir dari Kongres Perempuan Indonesia I (Yogyakarta, 1928).

Tren pemicu: menjelang Hari Ibu, 22 Desember 2026 (peringatan ke-98).
Ilustrasi: pendopo malam bersiluet, lembar kalender, peta Jawa, kertas pidato, daftar keputusan.
Tidak menampilkan wajah tokoh: hanya siluet kerumunan, kartu nama, dan benda.
Waktu animasi di dalam adegan pakai fraksi durasi: ctx.p(0.2, 0.5).
"""

import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import peta_data as pd
import shorts_engine as se
from shorts_engine import MERAH, PUTIH, TINTA, W, H, KUNING, Adegan, Peta, back_out, clamp, lerp

NAMA_FILE = "hari-ibu-lahir-dari-rapat-shorts"
SUARA = "id-ID-ArdiNeural"
KECEPATAN = "+15%"
NADA = "-2Hz"
JUDUL = "HARI IBU 1928"

MASKOT = Path(__file__).resolve().parents[3] / "branding" / "maskot.png"
KREM = (250, 238, 205)
COKLAT = (120, 80, 45)
BIRU = (30, 70, 130)
HIJAU_TUA = (30, 110, 60)
MERAH_CAP = (200, 30, 25)
MERAH_TUA = (170, 30, 20)
TERANG = (255, 235, 190)
PINK = (236, 110, 150)
ABU = (90, 70, 50)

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
JAWA = Peta(98, 120, -20, 6, 150, [], [(-7.54, 110.45, 0.25), (-7.2, 109.2, 0.3), (-6.9, 107.6, 0.35),
                                        (-7.9, 112.9, 0.3), (-8.1, 114.0, 0.25), (-6.75, 106.9, 0.25)],
            seed=65, darat=pd.SEMUA)

YOGYA = (-7.8, 110.36)
BANDUNG = (-6.91, 107.61)
JAWA_LEBAR = (-7.3, 110.0, 0.72)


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


def titik(img, kamera, peta, ll, warna=MERAH, r=15, denyut=0.0):
    x, y = kamera.layar(*peta.px(*ll))
    if denyut:
        se.glow(img, x, y, 150, (255, 210, 110), denyut)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse((x - r, y - r, x + r, y + r), fill=warna + (255,), outline=PUTIH + (255,), width=4)
    return x, y


# ------------------------------------------------------------------ ilustrasi

def _latar_pendopo():
    """Malam, bintang, pendopo joglo yang terang dari dalam (tanpa kerumunan)."""
    if "pendopo" in _CACHE:
        return _CACHE["pendopo"]
    img = gradien((30, 34, 78), (60, 30, 40), sampai=1300)
    d = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(65)
    for i in range(80):
        x, y = rng.uniform(0, W), rng.uniform(360, 760)
        r = rng.uniform(1.5, 3.5)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 250, 220, rng.randint(90, 200)))
    se.glow(img, 540, 1080, 620, (255, 190, 90), 0.9)
    d = ImageDraw.Draw(img, "RGBA")
    # pohon siluet kiri-kanan
    for x in (40, 1040):
        d.rectangle((x - 10, 950, x + 10, 1240), fill=(18, 16, 28, 255))
        for dx, dy, r in ((0, -40, 110), (-60, 20, 80), (60, 10, 85)):
            d.ellipse((x + dx - r, 900 + dy - r, x + dx + r, 900 + dy + r), fill=(18, 16, 28, 255))
    # dalam pendopo (terang)
    d.rectangle((190, 940, 890, 1240), fill=(255, 214, 130, 255))
    d.rectangle((190, 940, 890, 1010), fill=(240, 180, 95, 255))
    # lampu gantung
    for x in (360, 540, 720):
        d.line((x, 940, x, 990), fill=(70, 45, 25, 255), width=4)
        d.ellipse((x - 20, 985, x + 20, 1025), fill=(255, 250, 215, 255), outline=(150, 100, 40, 255), width=3)
    # tiang
    for x in (200, 370, 540, 710, 880):
        d.rectangle((x - 13, 940, x + 13, 1240), fill=(78, 48, 26, 255))
        d.rectangle((x - 22, 940, x + 22, 962), fill=(60, 36, 20, 255))
    # atap joglo
    atap, tepi = (70, 40, 26, 255), (30, 16, 10, 255)
    d.polygon([(110, 945), (970, 945), (760, 815), (320, 815)], fill=atap, outline=tepi)
    d.polygon([(350, 818), (730, 818), (615, 665), (465, 665)], fill=(84, 48, 30, 255), outline=tepi)
    d.rectangle((455, 652, 625, 668), fill=tepi)
    for i in range(1, 12):
        x0 = 110 + i * 860 / 12
        x1 = 320 + i * 440 / 12
        d.line((x0, 945, x1, 815), fill=(52, 28, 18, 255), width=3)
    d.rectangle((100, 940, 980, 956), fill=tepi)
    # lantai & tanah
    d.rectangle((150, 1240, 930, 1262), fill=(96, 62, 36, 255))
    d.rectangle((0, 1262, W, H), fill=(26, 18, 24, 255))
    _CACHE["pendopo"] = img
    return img


_ORANG = None


def _daftar_orang():
    global _ORANG
    if _ORANG is None:
        rng = random.Random(28)
        _ORANG = []
        for baris, (y, n, s) in enumerate(((1150, 13, 0.8), (1205, 12, 0.95), (1265, 11, 1.1), (1330, 10, 1.28))):
            for i in range(n):
                x = 215 + (i + 0.5 * (baris % 2)) * 650 / (n - 0.5) + rng.uniform(-10, 10)
                if baris == 3:
                    x = 110 + i * 860 / (n - 1) + rng.uniform(-14, 14)
                _ORANG.append((x, y + rng.uniform(-6, 6), s, rng.random(), rng.random() < 0.7))
        rng.shuffle(_ORANG)
    return _ORANG


def pendopo(t=0.0, isi=1.0):
    """Pendopo + kerumunan siluet (dari belakang, bersanggul). isi 0..1 = seberapa penuh."""
    img = _latar_pendopo().copy()
    d = ImageDraw.Draw(img, "RGBA")
    orang = _daftar_orang()
    n = int(len(orang) * clamp(isi))
    for x, y, s, f, sanggul in sorted(orang[:n], key=lambda o: o[1]):
        g = 16 + int(f * 14)
        warna = (g + 8, g, g + 10, 255)
        y2 = y + math.sin(t * 2 + f * 9) * 2
        d.rounded_rectangle((x - 30 * s, y2, x + 30 * s, y2 + 90 * s), int(22 * s), fill=warna)
        d.ellipse((x - 19 * s, y2 - 34 * s, x + 19 * s, y2 + 4 * s), fill=warna)
        if sanggul:
            d.ellipse((x - 11 * s, y2 - 20 * s, x + 11 * s, y2 + 2 * s), fill=(8, 6, 10, 255))
    d.rectangle((0, 1400, W, H), fill=(20, 14, 20, 255))
    return img


def bunga(img, cx, cy, s=1.0, alpha=1.0, goyang=0.0):
    """Seikat bunga sederhana."""
    if alpha <= 0.01 or s <= 0.01:
        return
    lap = Image.new("RGBA", (int(420 * s) + 40, int(480 * s) + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    ox, oy = lap.width / 2, 20
    for dx in (-70, 0, 70):
        d.line((ox + dx * s, oy + 150 * s, ox, oy + 400 * s), fill=(40, 120, 60, 255), width=max(3, int(10 * s)))
    d.polygon([(ox - 60 * s, oy + 330 * s), (ox + 60 * s, oy + 330 * s), (ox + 34 * s, oy + 470 * s),
               (ox - 34 * s, oy + 470 * s)], fill=(250, 238, 205, 255), outline=COKLAT + (255,))
    d.rectangle((ox - 50 * s, oy + 372 * s, ox + 50 * s, oy + 392 * s), fill=MERAH_CAP + (255,))
    for dx, dy, warna in ((-90, 130, PINK), (0, 80, (240, 70, 80)), (90, 130, (250, 170, 60))):
        fx, fy = ox + dx * s, oy + dy * s
        for k in range(6):
            a = k * math.pi / 3
            px_, py_ = fx + math.cos(a) * 44 * s, fy + math.sin(a) * 44 * s
            d.ellipse((px_ - 34 * s, py_ - 34 * s, px_ + 34 * s, py_ + 34 * s), fill=warna + (255,))
        d.ellipse((fx - 26 * s, fy - 26 * s, fx + 26 * s, fy + 26 * s), fill=(255, 225, 110, 255))
    if goyang:
        lap = lap.rotate(goyang, resample=Image.BICUBIC)
    se.tempel(img, lap, alpha, (int(cx - lap.width / 2), int(cy - lap.height / 2)))


def silang(img, cx, cy, r, k, tebal=26):
    """Tanda silang merah, k 0..1 progres."""
    if k <= 0:
        return
    d = ImageDraw.Draw(img, "RGBA")
    k1, k2 = clamp(k * 2), clamp(k * 2 - 1)
    d.line((cx - r, cy - r, cx - r + 2 * r * k1, cy - r + 2 * r * k1), fill=MERAH_CAP + (255,), width=tebal)
    if k2 > 0:
        d.line((cx + r, cy - r, cx + r - 2 * r * k2, cy - r + 2 * r * k2), fill=MERAH_CAP + (255,), width=tebal)


def kalender(img, cx, cy, atas, besar_, bawah, warna, s=1.0, alpha=1.0, sudut=0.0):
    """Lembar kalender sobek: pita warna (atas), tulisan besar, keterangan."""
    if alpha <= 0.01 or s <= 0.01:
        return
    lw, lh = int(400 * s), int(480 * s)
    lap = Image.new("RGBA", (lw + 80, lh + 80), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    ox, oy = 40, 40
    d.rounded_rectangle((ox + 8, oy + 12, ox + lw + 8, oy + lh + 12), 22, fill=(0, 0, 0, 110))
    d.rounded_rectangle((ox, oy, ox + lw, oy + lh), 22, fill=(252, 246, 228, 255), outline=(60, 40, 25, 255),
                        width=max(3, int(6 * s)))
    d.rounded_rectangle((ox, oy, ox + lw, oy + 110 * s), 22, fill=warna + (255,))
    d.rectangle((ox, oy + 70 * s, ox + lw, oy + 110 * s), fill=warna + (255,))
    for i in range(2):
        hx = ox + lw * (0.28 + 0.44 * i)
        d.ellipse((hx - 14 * s, oy - 14 * s, hx + 14 * s, oy + 22 * s), fill=(60, 40, 25, 255))
    d.text((ox + lw / 2, oy + 58 * s), atas, font=se.font("caption", int(38 * s) + 1), fill=PUTIH, anchor="mm")
    d.text((ox + lw / 2, oy + 255 * s), besar_, font=se.font("caption", int(150 * s) + 1), fill=TINTA, anchor="mm")
    d.text((ox + lw / 2, oy + 410 * s), bawah, font=se.font("ui", int(38 * s) + 1), fill=ABU, anchor="mm")
    if sudut:
        lap = lap.rotate(sudut, resample=Image.BICUBIC, expand=True)
    se.tempel(img, lap, alpha, (int(cx - lap.width / 2), int(cy - lap.height / 2)))


def kertas(img, cx, cy, judul_baris, sub="", s=1.0, alpha=1.0, sudut=0.0, label="PIDATO"):
    """Lembar kertas pidato dengan judul."""
    if alpha <= 0.01 or s <= 0.01:
        return
    lw, lh = int(640 * s), int(430 * s)
    lap = Image.new("RGBA", (lw + 80, lh + 80), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    ox, oy = 40, 40
    d.rectangle((ox + 8, oy + 12, ox + lw + 8, oy + lh + 12), fill=(0, 0, 0, 110))
    d.rectangle((ox, oy, ox + lw, oy + lh), fill=KREM + (255,), outline=COKLAT + (255,), width=max(3, int(5 * s)))
    d.text((ox + lw / 2, oy + 52 * s), label, font=se.font("ui", int(30 * s) + 1), fill=ABU, anchor="mm")
    d.line((ox + 60 * s, oy + 82 * s, ox + lw - 60 * s, oy + 82 * s), fill=COKLAT + (160,), width=2)
    y = oy + 150 * s
    for baris in judul_baris:
        d.text((ox + lw / 2, y), baris, font=se.font("judul", int(62 * s) + 1), fill=TINTA, anchor="mm")
        y += 78 * s
    if sub:
        d.text((ox + lw / 2, oy + lh - 100 * s), sub, font=se.font("ui", int(30 * s) + 1), fill=BIRU, anchor="mm")
    for i in range(2):
        yy = oy + lh - 56 * s + i * 20 * s
        d.line((ox + 70 * s, yy, ox + lw - (70 + 120 * i) * s, yy), fill=(170, 145, 105, 255), width=3)
    if sudut:
        lap = lap.rotate(sudut, resample=Image.BICUBIC, expand=True)
    se.tempel(img, lap, alpha, (int(cx - lap.width / 2), int(cy - lap.height / 2)))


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
    d.polygon([(ex - 16 * s, cy + lh / 2 - 3), (ex + 16 * s, cy + lh / 2 - 3), (ex + ekor * 10 * s, cy + lh / 2 + 34 * s)],
              fill=warna + (245,), outline=(60, 40, 25, 255))
    d.line((ex - 13 * s, cy + lh / 2 - 3, ex + 13 * s, cy + lh / 2 - 3), fill=warna + (255,), width=6)
    d.text((cx, cy), isi, font=f, fill=tinta, anchor="mm")
    se.tempel(img, lap, alpha)


def busur(a, b, angkat=90, n=28):
    """Lengkung terbuka dari a ke b (Bezier kuadrat), melengkung ke atas."""
    mx, my = (a[0] + b[0]) / 2, min(a[1], b[1]) - angkat
    return [((1 - k) ** 2 * a[0] + 2 * k * (1 - k) * mx + k * k * b[0],
             (1 - k) ** 2 * a[1] + 2 * k * (1 - k) * my + k * k * b[1]) for k in (i / n for i in range(n + 1))]


def centang(d, x, y, s, k, warna=HIJAU_TUA):
    """Kotak centang; k 0..1 progres coretan."""
    d.rounded_rectangle((x - 36 * s, y - 36 * s, x + 36 * s, y + 36 * s), 10, fill=(255, 250, 235, 255),
                        outline=(90, 70, 50, 255), width=4)
    if k > 0:
        a, b, e = (x - 22 * s, y), (x - 6 * s, y + 18 * s), (x + 26 * s, y - 22 * s)
        k1, k2 = clamp(k * 2), clamp(k * 2 - 1)
        d.line((a[0], a[1], lerp(a[0], b[0], k1), lerp(a[1], b[1], k1)), fill=warna + (255,), width=int(11 * s))
        if k2 > 0:
            d.line((b[0], b[1], lerp(b[0], e[0], k2), lerp(b[1], e[1], k2)), fill=warna + (255,), width=int(11 * s))


# ------------------------------------------------------------------ adegan

def a_hook(c):
    img = pendopo(c.t)
    d = ImageDraw.Draw(img, "RGBA")
    s = 0.88 + 0.12 * back_out(c.t / 0.3)
    besar(d, (540, 410), "HARI IBU", int(170 * s), PUTIH, stroke=13)
    besar(d, (540, 570), "BUKAN SOAL BUNGA", int(98 * s), KUNING, stroke=11)
    # bunga dicoret
    a = c.p(0.2, 0.26) * (1 - c.p(0.56, 0.62))
    if a > 0:
        se.tint(img, (10, 6, 14), 0.45 * a)
        bunga(img, 540, 1010, 1.05 * skl(c, 0.2), a, goyang=math.sin(c.t * 3) * 4)
        se.kartu(img, 540, 740, "Bentar lagi: 22 Desember", "Hari Ibu 2026", MERAH, alpha=a, tiang=False,
                 skala=1.45 * skl(c, 0.22))
        silang(img, 540, 1010, 170, c.p(0.44, 0.52) * (a > 0.9))
    b = c.p(0.6, 0.66)
    if b > 0:
        cap(img, 540, 760, "LAHIR DARI RAPAT", b * (1 - c.p(0.84, 0.88)), 1.05 * skl(c, 0.6), sudut=-6, uk=84)
    e = c.p(0.84, 0.9)
    if e > 0:
        se.tint(img, (10, 6, 14), 0.4 * e)
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 800), "YANG DIBAHAS?", int(100 * skl(c, 0.84)) + 1, PUTIH, alpha=e)
        cap(img, 540, 990, "BUKAN SOAL KADO", c.p(0.9, 0.95), skl(c, 0.9), sudut=-5, uk=70)
    return img


def a_mei(c):
    img = gradien((26, 46, 88), (10, 14, 30), sampai=1500)
    se.glow(img, 540, 900, 560, (255, 200, 120), 0.4)
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 430), "HARI IBU DI DUNIA", int(88 * back_out(c.t / 0.3)) + 1, PUTIH, alpha=1 - c.p(0.74, 0.8))
    kalender(img, 290, 860, "BANYAK NEGARA", "MEI", "Mother's Day", BIRU, 1.05 * skl(c, 0.04), c.p(0.04, 0.1), sudut=4)
    kalender(img, 790, 900, "INDONESIA", "DES", "tanggal 22", MERAH_TUA, 1.05 * skl(c, 0.5), c.p(0.5, 0.56),
             sudut=-4)
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 430), "KOK BEDA?", int(140 * skl(c, 0.78)) + 1, KUNING, alpha=c.p(0.78, 0.84), stroke=12)
    kecil(d, (540, 1300), "AS & banyak negara: Minggu kedua Mei", 32, c.p(0.14, 0.22) * 0.9)
    hdr(img, "Tanggalnya beda")
    return img


def a_1928(c):
    kamera = se.kamera_antara(cam(JAWA, *JAWA_LEBAR), cam(JAWA, -7.6, 110.3, 1.9), c.p(0.0, 0.4))
    img = se.render_peta(JAWA, kamera)
    se.tint(img, (12, 8, 4), 0.15)
    x, y = titik(img, kamera, JAWA, YOGYA, MERAH, denyut=0.7 + 0.3 * math.sin(c.t * 6))
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 420), "22 DESEMBER", int(120 * back_out(c.t / 0.3)) + 1, KUNING, stroke=11)
    besar(d, (540, 550), "1928", int(150 * skl(c, 0.18)) + 1, PUTIH, alpha=c.p(0.18, 0.24), stroke=12)
    se.kartu(img, clamp(x, 300, 780), y - 40, "Yogyakarta", "", MERAH, alpha=c.p(0.42, 0.5), skala=1.6)
    se.kartu(img, 540, 1270, "Belum genap 2 bulan", "setelah Sumpah Pemuda (28 Oktober 1928)", BIRU,
             alpha=c.p(0.6, 0.68), tiang=False, skala=1.5 * skl(c, 0.6))
    hdr(img, "Mundur 98 tahun")
    return img


def a_kongres(c):
    img = pendopo(c.t, isi=c.p(0.0, 0.6))
    d = ImageDraw.Draw(img, "RGBA")
    a1 = 1 - c.p(0.72, 0.77)
    besar(d, (540, 420), "DI SEBUAH PENDOPO", int(88 * back_out(c.t / 0.3)) + 1, PUTIH, alpha=a1)
    se.kartu(img, 540, 540, "Dalem Jayadipuran, Yogyakarta", "", COKLAT, alpha=c.p(0.06, 0.12) * a1, tiang=False,
             skala=1.2)
    se.kartu(img, 300, 660, "± 30 organisasi", "perempuan", MERAH, alpha=c.p(0.12, 0.18) * a1, tiang=False,
             skala=1.45 * skl(c, 0.12))
    se.kartu(img, 790, 660, "12 kota", "Jawa & Sumatra", BIRU, alpha=c.p(0.3, 0.36) * a1, tiang=False,
             skala=1.45 * skl(c, 0.3))
    se.kartu(img, 540, 800, "± 1.000 orang", "hadir di pembukaan", HIJAU_TUA, alpha=c.p(0.52, 0.58) * a1,
             tiang=False, skala=1.5 * skl(c, 0.52))
    b = c.p(0.75, 0.82)
    if b > 0:
        se.tint(img, (10, 6, 14), 0.4 * b)
        se.panel(img, (90, 430, 990, 860), alpha=b)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 510), "KONGRES", int(96 * skl(c, 0.76)) + 1, MERAH_TUA, nama_font="caption", alpha=b)
        se.teks(d, (540, 625), "Perempuan Indonesia", 72, TINTA, nama_font="judul", alpha=b)
        se.teks(d, (540, 720), "yang pertama", 60, TINTA, nama_font="judul", alpha=b)
        se.teks(d, (540, 800), "22–25 Desember 1928", 40, BIRU, nama_font="caption", alpha=c.p(0.84, 0.9))
    hdr(img, "Yogyakarta, 1928")
    return img


def a_bahas(c):
    img = gradien((60, 22, 30), (16, 8, 14), sampai=1500)
    se.glow(img, 540, 900, 560, (255, 170, 90), 0.45 + 0.08 * math.sin(c.t * 5))
    d = ImageDraw.Draw(img, "RGBA")
    a0 = 1 - c.p(0.16, 0.2)
    besar(d, (540, 620), "NAH, INI YANG", int(100 * back_out(c.t / 0.3)) + 1, PUTIH, alpha=a0)
    besar(d, (540, 760), "JARANG DICERITAIN", int(96 * back_out(c.t / 0.3)) + 1, KUNING, alpha=a0, stroke=11)
    # bukan resep, bukan kado
    a1 = c.p(0.2, 0.25) * (1 - c.p(0.42, 0.47))
    if a1 > 0:
        besar(d, (540, 430), "YANG DIBAHAS…", 92, PUTIH, alpha=a1)
        for i, nm in enumerate(("resep", "kado")):
            se.kartu(img, 300 + i * 480, 860, nm, "", ABU, alpha=a1 * c.p(0.22 + i * 0.07, 0.27 + i * 0.07),
                     tiang=False, skala=2.4, lebar=170, coret=c.p(0.27 + i * 0.07, 0.34 + i * 0.07))
    # kertas pidato
    b = c.p(0.45, 0.52)
    if b > 0:
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 420), "JUDUL PIDATONYA:", int(84 * skl(c, 0.45)) + 1, PUTIH, alpha=b)
        kecil_a = c.p(0.72, 0.78)
        kertas(img, 320, 1120, ["Perkawinan &", "Perceraian"], s=0.62, alpha=kecil_a, sudut=5)
        kertas(img, 770, 1140, ["Derajat", "Perempuan"], s=0.62, alpha=c.p(0.84, 0.9), sudut=-6)
        kertas(img, 540, 760, ["Perkawinan", "Anak-Anak"], "oleh Moegaroemah (Poeteri Indonesia)",
               s=1.2 * skl(c, 0.46), alpha=b, sudut=-3)
    hdr(img, "Isi rapatnya")
    return img


def a_hasil(c):
    img = pendopo(c.t)
    se.tint(img, (10, 6, 14), 0.55)
    se.panel(img, (70, 540, 1010, 1290))
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 430), "HASILNYA?", int(128 * back_out(c.t / 0.3)) + 1, KUNING, stroke=12)
    butir = [(0.1, "Cegah perkawinan anak", "keputusan kongres"),
             (0.36, "Dana belajar", "buat gadis yang nggak mampu"),
             (0.64, "Tambah sekolah putri", "mosi ke pemerintah Hindia Belanda")]
    for i, (mulai, judul, sub) in enumerate(butir):
        aa = c.p(mulai, mulai + 0.06)
        if aa <= 0:
            continue
        y = 670 + i * 240
        centang(d, 180, y + 10, 1.5, c.p(mulai + 0.06, mulai + 0.16), MERAH_TUA if i == 2 else HIJAU_TUA)
        se.teks(d, (260, y - 18), judul, 56, TINTA, nama_font="judul", anchor="lm", alpha=aa)
        se.teks(d, (260, y + 52), sub, 36, BIRU, nama_font="ui", anchor="lm", alpha=aa)
        if i < 2:
            d.line((150, y + 122, 930, y + 122), fill=(120, 90, 50, int(140 * aa)), width=2)
    hdr(img, "Keputusan kongres")
    return img


def a_bahasa(c):
    img = pendopo(c.t)
    se.tint(img, (10, 6, 14), 0.3)
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 410), "HAMPIR SEMUA PIDATO", int(80 * back_out(c.t / 0.3)) + 1, PUTIH)
    besar(d, (540, 530), "BAHASA MELAYU", int(102 * skl(c, 0.22)) + 1, KUNING, alpha=c.p(0.22, 0.28), stroke=11)
    posisi = [(280, 700, 1), (780, 760, -1), (430, 850, 1), (740, 960, -1)]
    for i, (x, y, ek) in enumerate(posisi):
        m = 0.18 + i * 0.07
        goy = math.sin(c.t * 3 + i) * 5
        balon(img, x, y + goy, "Melayu", alpha=c.p(m, m + 0.06), s=1.15 * skl(c, m), ekor=ek)
    balon(img, 250, 990, "Jawa", (220, 205, 175), c.p(0.5, 0.56), 0.9 * skl(c, 0.5), ekor=1, tinta=ABU)
    kecil(d, (300, 1085), "cuma 1 pidato", 32, c.p(0.52, 0.58))
    se.kartu(img, 540, 1290, "Bahasa persatuan", "diikrarkan di Sumpah Pemuda, Oktober 1928", BIRU,
             alpha=c.p(0.56, 0.64), tiang=False, skala=1.45 * skl(c, 0.56))
    hdr(img, "Uniknya")
    return img


def a_1938(c):
    kamera = se.kamera_antara(cam(JAWA, -7.5, 109.6, 1.25), cam(JAWA, -7.3, 108.9, 1.45), c.p(0.0, 0.6))
    img = se.render_peta(JAWA, kamera)
    se.tint(img, (12, 8, 4), 0.15)
    a_, b_ = kamera.layar(*JAWA.px(*YOGYA)), kamera.layar(*JAWA.px(*BANDUNG))
    jalur = busur(a_, b_, 110)
    d = ImageDraw.Draw(img, "RGBA")
    se.garis_putus(d, jalur, c.p(0.12, 0.46), MERAH_TUA, tebal=10, putus=22, celah=14)
    titik(img, kamera, JAWA, YOGYA, MERAH)
    titik(img, kamera, JAWA, BANDUNG, HIJAU_TUA, denyut=c.p(0.42, 0.52))
    se.kartu(img, clamp(a_[0] + 60, 250, 860), a_[1] + 110, "Yogyakarta", "1928 · Kongres I", MERAH, skala=1.3,
             tiang=False)
    se.kartu(img, clamp(b_[0], 240, 840), b_[1] - 36, "Bandung", "1938 · Kongres III", HIJAU_TUA,
             alpha=c.p(0.36, 0.44), skala=1.45)
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 430), "10 TAHUN KEMUDIAN", int(92 * back_out(c.t / 0.3)) + 1, PUTIH, alpha=1 - c.p(0.56, 0.61))
    besar(d, (540, 430), "22 DESEMBER", int(112 * skl(c, 0.61)) + 1, KUNING, alpha=c.p(0.61, 0.67), stroke=11)
    cap(img, 540, 1250, "DIPILIH JADI HARI IBU", c.p(0.74, 0.8), skl(c, 0.74), sudut=-5, uk=72)
    hdr(img, "Kongres ketiga")
    return img


def a_payoff(c):
    img = gradien((16, 34, 60), (8, 12, 22), sampai=1500)
    se.glow(img, 540, 900, 560, (255, 200, 110), 0.55)
    d = ImageDraw.Draw(img, "RGBA")
    a1 = 1 - c.p(0.3, 0.35)
    besar(d, (540, 420), "1959", int(170 * back_out(c.t / 0.3)) + 1, KUNING, alpha=a1, stroke=13)
    if a1 * c.p(0.03, 0.09) > 0.02:
        se.panel(img, (150, 580, 930, 1140), alpha=a1 * c.p(0.03, 0.09))
        d = ImageDraw.Draw(img, "RGBA")
        aa = a1 * c.p(0.03, 0.09)
        se.teks(d, (540, 660), "KEPUTUSAN PRESIDEN", 50, TINTA, nama_font="caption", alpha=aa)
        se.teks(d, (540, 740), "No. 316 Tahun 1959", 58, TINTA, nama_font="judul", alpha=aa)
        d.line((230, 800, 850, 800), fill=(120, 90, 50, int(255 * aa)), width=3)
        se.teks(d, (540, 880), "22 Desember = Hari Ibu", 52, MERAH_TUA, nama_font="judul", alpha=aa)
        se.teks(d, (540, 970), "hari nasional, bukan hari libur", 36, BIRU, nama_font="ui", alpha=aa)
        se.teks(d, (540, 1070), "diteken Presiden Sukarno", 40, ABU, nama_font="judul", alpha=a1 * c.p(0.12, 0.18))
        cap(img, 770, 1185, "RESMI", a1 * c.p(0.18, 0.23), skl(c, 0.18), sudut=-14, uk=80)
    b = c.p(0.34, 0.4) * (1 - c.p(0.62, 0.67))
    if b > 0:
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 520), "BUKAN SEKADAR", int(100 * skl(c, 0.34)) + 1, PUTIH, alpha=b)
        bunga(img, 540, 900, 0.8, b)
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 1230), "HARI SAYANG MAMA", int(88 * skl(c, 0.44)) + 1, PINK, alpha=b * c.p(0.44, 0.5))
    e = c.p(0.66, 0.72)
    if e > 0:
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 560), "HARI LAHIRNYA", int(104 * skl(c, 0.66)) + 1, PUTIH, alpha=e)
        besar(d, (540, 740), "PERSATUAN", int(150 * skl(c, 0.7)) + 1, KUNING, alpha=e, stroke=13)
        besar(d, (540, 900), "GERAKAN", int(150 * skl(c, 0.74)) + 1, KUNING, alpha=e, stroke=13)
        besar(d, (540, 1060), "PEREMPUAN", int(150 * skl(c, 0.78)) + 1, KUNING, alpha=e, stroke=13)
        besar(d, (540, 1210), "INDONESIA", int(100 * skl(c, 0.86)) + 1, PUTIH, alpha=c.p(0.86, 0.92))
    hdr(img, "Jadi…")
    return img


_MASKOT = None


def maskot():
    global _MASKOT
    if _MASKOT is None and MASKOT.exists():
        m = Image.open(MASKOT).convert("RGBA").crop((140, 90, 940, 870))
        _MASKOT = m.resize((380, int(380 * m.height / m.width)), Image.LANCZOS)
    return _MASKOT


def a_penutup(c):
    img = pendopo(c.t)
    d = ImageDraw.Draw(img, "RGBA")
    a = (1 - c.p(0.62, 0.68))
    besar(d, (540, 410), "TETAP PELUK IBUMU", int(92 * back_out(c.t / 0.3)) + 1, KUNING, alpha=a, stroke=11)
    pa = c.p(0.16, 0.24) * a
    if pa > 0:
        se.tint(img, (10, 6, 14), 0.3 * pa)
        se.panel(img, (80, 520, 1000, 860), alpha=pa)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 590), "Hampir seabad lalu,", 50, ABU, nama_font="judul", alpha=pa)
        se.teks(d, (540, 680), "ada perempuan yang rapat", 60, TINTA, nama_font="judul", alpha=pa)
        se.teks(d, (540, 785), "BIAR ANAK PEREMPUAN BISA SEKOLAH", 44, MERAH_TUA, nama_font="caption",
                alpha=c.p(0.42, 0.5) * a)
    b = c.p(0.68, 0.76)
    if b > 0:
        se.tint(img, (10, 6, 14), 0.55 * b)
        m = maskot()
        if m is not None:
            loncat = abs(math.sin(c.t * 5)) * 18
            se.tempel(img, m, b, (540 - m.width // 2, int(520 - loncat)))
        lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lap)
        sk = back_out((c.t / c.d - 0.68) / 0.1)
        w2 = 380 * sk
        dl.rounded_rectangle((540 - w2, 920, 540 + w2, 1050), 40, fill=(200, 52, 44, 245))
        dl.text((540, 985), "NGOMONGIN SEJARAH", font=se.font("caption", int(56 * sk) + 1), fill=PUTIH, anchor="mm")
        dl.text((540, 1120), "Follow buat cerita berikutnya", font=se.font("ui", 46), fill=PUTIH, anchor="mm",
                stroke_width=4, stroke_fill=(0, 0, 0))
        se.tempel(img, lap, b)
    return img


ADEGAN = [
    Adegan("hook", "Hari Ibu itu, awalnya bukan soal bunga. Bentar lagi dua puluh dua Desember, timeline kamu bakal "
                   "penuh bunga dan ucapan. Padahal, tanggal itu lahir dari sebuah rapat. Dan yang dibahas, bukan "
                   "soal kado.", a_hook, transisi=False),
    Adegan("mei", "Di banyak negara, Hari Ibu itu bulan Mei. Kita? Desember. Kok beda?", a_mei),
    Adegan("1928", "Mundur ke dua puluh dua Desember, sembilan belas dua delapan. Yogyakarta. Belum genap dua bulan "
                   "setelah Sumpah Pemuda.", a_1928),
    Adegan("kongres", "Di sebuah pendopo, sekitar tiga puluh organisasi perempuan, dari dua belas kota di Jawa dan "
                      "Sumatra, ngumpul. Pembukaannya dihadiri sekitar seribu orang. Namanya, Kongres Perempuan "
                      "Indonesia yang pertama.", a_kongres),
    Adegan("bahas", "Nah, ini yang jarang diceritain. Yang mereka bahas bukan resep, bukan kado. Salah satu pidatonya "
                    "berjudul, Perkawinan Anak-Anak. Ada juga soal perceraian, dan derajat perempuan.", a_bahas,
           transisi=False),
    Adegan("hasil", "Hasilnya? Mereka sepakat mencegah perkawinan anak. Bikin dana belajar buat gadis yang nggak "
                    "mampu. Dan nuntut pemerintah Belanda, nambah sekolah buat anak perempuan.", a_hasil),
    Adegan("bahasa", "Uniknya, hampir semua pidato pakai bahasa Melayu. Bahasa persatuan, yang baru aja diikrarkan "
                     "di Sumpah Pemuda.", a_bahasa),
    Adegan("1938", "Sepuluh tahun kemudian, di kongres ketiga di Bandung, dua puluh dua Desember dipilih jadi Hari "
                   "Ibu.", a_1938),
    Adegan("payoff", "Tahun lima sembilan, Presiden Sukarno meresmikannya. Jadi, Hari Ibu kita itu bukan sekadar hari "
                     "sayang mama. Ini hari lahirnya persatuan gerakan perempuan Indonesia.", a_payoff,
           transisi=False),
    Adegan("penutup", "Jadi, tetap peluk ibumu. Tapi inget juga, hampir seabad lalu, ada perempuan-perempuan yang "
                      "rapat, biar anak perempuan bisa sekolah. Follow Ngomongin Sejarah buat cerita berikutnya!",
           a_penutup),
]
