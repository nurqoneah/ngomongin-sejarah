"""Shorts ±88 detik: Tugu Khatulistiwa Pontianak ternyata meleset ±117 meter dari garis nol.

Tren pemicu: video viral "22 Desember 2026 Indonesia terbelah dua" (titik balik matahari / solstis
Desember jatuh 22 Desember 2026 dini hari WIB).
Ilustrasi: peta Nusantara dengan garis khatulistiwa, peta Kalimantan Barat, tugu kayu belian,
kubah duplikat 1991, denah tugu + Sungai Kapuas + garis nol hasil ukur BPPT 2005.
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

NAMA_FILE = "tugu-khatulistiwa-meleset-shorts"
SUARA = "id-ID-ArdiNeural"
KECEPATAN = "+15%"
NADA = "-2Hz"
JUDUL = "TUGU YANG MELESET"

MASKOT = Path(__file__).resolve().parents[3] / "branding" / "maskot.png"
KREM = (250, 238, 205)
COKLAT = (120, 80, 45)
KAYU = (128, 82, 44)
KAYU_TUA = (82, 50, 26)
BIRU = (30, 70, 130)
SUNGAI = (70, 120, 170)
HIJAU_TUA = (30, 110, 60)
MERAH_CAP = (200, 30, 25)
MERAH_TUA = (170, 30, 20)
TERANG = (255, 235, 190)
ABU = (90, 70, 50)
EMAS = (240, 190, 60)
ES = (170, 215, 245)
KUNING_MUDA = (255, 232, 140)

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

HALMAHERA = [(2.3, 127.9), (1.0, 128.7), (0.5, 128.0), (-0.5, 128.2), (-0.8, 127.5), (0.4, 127.6), (1.1, 127.5)]
SERAM = [(-2.8, 128.0), (-3.4, 128.5), (-3.5, 130.5), (-3.0, 130.8), (-2.9, 129.0)]
PNG = [(0, 140), (-2.6, 141), (-3.3, 143), (-4.0, 144.5), (-5.5, 146), (-6.8, 147.8), (-8.1, 147.5), (-8.0, 146),
       (-7.6, 144), (-9.0, 143), (-9.1, 141), (-9, 135), (-1, 135)]
AUS_TIMUR = [(-11, 139.5), (-10.7, 142.5), (-14, 143.5), (-15, 145.3), (-19, 146.5), (-23, 150.6), (-28, 153.5),
             (-33, 151.8), (-37.5, 149.9), (-39, 146.5), (-38, 141), (-40, 139.5)]
DARAT = pd.SEMUA + [HALMAHERA, SERAM, PNG, AUS_TIMUR]

print("  menyiapkan peta Nusantara...")
NUS = Peta(85, 150, -45, 45, 24, [], [(1, 101, 2), (-1, 114, 2), (-3.5, 138, 2)], seed=67, darat=DARAT)
print("  menyiapkan peta Kalimantan Barat...")
KALBAR = Peta(102, 117, -9, 9, 110, [], [(1.0, 113.5, 1.4), (-0.5, 111.5, 1.0), (0.8, 101.5, 0.8)], seed=68,
              darat=DARAT)
PONTIANAK = (-0.03, 109.34)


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


def balon(img, cx, cy, isi, warna=KREM, alpha=1.0, s=1.0, ekor=1, uk=44, tinta=TINTA):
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


def garis_h(d, x0, x1, y, warna, alpha=1.0, tebal=8, putus=26, celah=16, progres=1.0):
    """Garis putus-putus mendatar (garis khatulistiwa)."""
    if alpha <= 0.01 or progres <= 0:
        return
    c = warna + (int(255 * alpha),)
    akhir = x0 + (x1 - x0) * clamp(progres)
    x = x0
    while x < akhir:
        d.line((x, y, min(x + putus, akhir), y), fill=c, width=tebal)
        x += putus + celah


def kurung_v(d, x, y0, y1, isi, alpha=1.0, warna=MERAH_CAP, uk=60, kiri=False):
    """Kurung ukuran vertikal + label."""
    if alpha <= 0.01:
        return
    c = warna + (int(255 * alpha),)
    d.line((x, y0, x, y1), fill=c, width=7)
    for y in (y0, y1):
        d.line((x - 22, y, x + 22, y), fill=c, width=7)
    tx = x - 30 if kiri else x + 30
    se.teks(d, (tx, (y0 + y1) / 2), isi, uk, warna, nama_font="caption", anchor="rm" if kiri else "lm", stroke=6,
            stroke_warna=PUTIH, alpha=alpha)


# ------------------------------------------------------------------ ilustrasi tugu

def tugu(img, cx, by, s=1.0, alpha=1.0, versi=1938, goyang=0.0):
    """Tugu Khatulistiwa tampak depan. by = garis tanah. versi 1928: tonggak + panah; 1938: empat tiang belian,
    lingkaran EVENAAR dan anak panah."""
    if alpha <= 0.01 or s <= 0.02:
        return
    lw, lh = int(760 * s), int(900 * s)
    lap = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    mx, gy = lw / 2, lh - 30 * s
    # bayangan tanah
    d.ellipse((mx - 300 * s, gy - 22 * s, mx + 300 * s, gy + 22 * s), fill=(0, 0, 0, 90))
    if versi == 1928:
        d.rectangle((mx - 26 * s, gy - 560 * s, mx + 26 * s, gy), fill=KAYU + (255,), outline=KAYU_TUA + (255,),
                    width=max(2, int(5 * s)))
        ay = gy - 520 * s
        d.line((mx - 230 * s, ay, mx + 200 * s, ay), fill=KAYU_TUA + (255,), width=max(3, int(16 * s)))
        d.polygon([(mx + 250 * s, ay), (mx + 180 * s, ay - 40 * s), (mx + 180 * s, ay + 40 * s)], fill=KAYU_TUA + (255,))
        d.polygon([(mx - 230 * s, ay - 34 * s), (mx - 200 * s, ay), (mx - 230 * s, ay + 34 * s), (mx - 260 * s, ay)],
                  fill=KAYU_TUA + (255,))
    else:
        # dua tiang belakang (lebih tinggi) dan dua tiang depan
        for dx, tinggi, warna in ((-110, 610, KAYU_TUA), (110, 610, KAYU_TUA), (-190, 430, KAYU), (190, 430, KAYU)):
            x = mx + dx * s
            d.rectangle((x - 24 * s, gy - tinggi * s, x + 24 * s, gy), fill=warna + (255,), outline=(50, 30, 15, 255),
                        width=max(2, int(4 * s)))
            d.rectangle((x - 30 * s, gy - tinggi * s - 14 * s, x + 30 * s, gy - tinggi * s), fill=(60, 36, 18, 255))
        # lingkaran EVENAAR
        cy = gy - 700 * s
        r = 140 * s
        d.ellipse((mx - r, cy - r, mx + r, cy + r), outline=KAYU_TUA + (255,), width=max(3, int(18 * s)))
        d.line((mx, cy + r, mx, gy - 610 * s), fill=KAYU_TUA + (255,), width=max(3, int(16 * s)))
        d.text((mx, cy + 8 * s), "EVENAAR", font=se.font("judul", int(44 * s) + 1), fill=KUNING_MUDA, anchor="mm",
               stroke_width=max(1, int(3 * s)), stroke_fill=KAYU_TUA)
        # anak panah utara-selatan menembus lingkaran
        ay = cy - 50 * s
        d.line((mx - 230 * s, ay, mx + 200 * s, ay), fill=KAYU_TUA + (255,), width=max(3, int(14 * s)))
        d.polygon([(mx + 250 * s, ay), (mx + 185 * s, ay - 34 * s), (mx + 185 * s, ay + 34 * s)], fill=KAYU_TUA + (255,))
        # balok penghubung
        d.rectangle((mx - 214 * s, gy - 440 * s, mx + 214 * s, gy - 416 * s), fill=(60, 36, 18, 255))
    if goyang:
        lap = lap.rotate(goyang, center=(lw / 2, lh), resample=Image.BICUBIC)
    se.tempel(img, lap, alpha, (int(cx - lw / 2), int(by - lh + 30 * s)))


def kubah(img, cx, by, s=1.0, alpha=1.0, isi_tugu=1.0, duplikat=1.0):
    """Gedung kubah pelindung (1990–1991) dengan tugu asli di dalam + duplikat besar di atas kubah."""
    if alpha <= 0.01:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    w2 = 330 * s
    tb = 300 * s  # tinggi dinding
    d.ellipse((cx - w2 - 40, by - 24, cx + w2 + 40, by + 24), fill=(0, 0, 0, 90))
    d.rectangle((cx - w2, by - tb, cx + w2, by), fill=(236, 230, 215, 255), outline=(90, 80, 70, 255), width=5)
    d.pieslice((cx - w2, by - tb - w2 * 0.9, cx + w2, by - tb + w2 * 0.9), 180, 360, fill=(200, 210, 200, 255),
               outline=(90, 80, 70, 255), width=5)
    # jendela kaca: tugu asli kelihatan di dalam
    d.rounded_rectangle((cx - w2 * 0.7, by - tb * 0.95, cx + w2 * 0.7, by - 10), 16, fill=(60, 80, 100, 255),
                        outline=(90, 80, 70, 255), width=4)
    se.tempel(img, lap, alpha)
    tugu(img, cx, by - 14, 0.2 * s, alpha * isi_tugu)
    # duplikat lima kali lebih besar di puncak kubah
    if duplikat > 0.01:
        tugu(img, cx, by - tb - w2 * 0.8, 0.45 * s * back_out(duplikat), alpha * clamp(duplikat * 3), versi=1938)


def matahari(img, x, y, r, alpha=1.0, t=0.0):
    if alpha <= 0.01:
        return
    se.glow(img, x, y, r * 3, (255, 200, 90), 0.8 * alpha)
    d = ImageDraw.Draw(img, "RGBA")
    for i in range(12):
        a = i * math.pi / 6 + t * 0.6
        d.line((x + math.cos(a) * r * 1.2, y + math.sin(a) * r * 1.2, x + math.cos(a) * r * 1.6,
                y + math.sin(a) * r * 1.6), fill=(255, 210, 80, int(255 * alpha)), width=8)
    d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 200, 60, int(255 * alpha)), outline=(255, 240, 180, int(255 * alpha)),
              width=5)


def bumi(img, cx, cy, r, alpha=1.0, sorot=0.0):
    """Bumi skematis: khatulistiwa (emas) + dua garis balik."""
    if alpha <= 0.01:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(40, 80, 140, 255), outline=(200, 225, 255, 255), width=6)
    # benua kasar
    rng = random.Random(5)
    for _ in range(9):
        bx, by_ = cx + rng.uniform(-0.6, 0.6) * r, cy + rng.uniform(-0.6, 0.6) * r
        br = rng.uniform(0.12, 0.25) * r
        d.ellipse((bx - br, by_ - br * 0.7, bx + br, by_ + br * 0.7), fill=(190, 170, 120, 255))
    dy = math.sin(math.radians(23.4)) * r
    for yy, warna in ((cy - dy, ES), (cy + dy, ES)):
        hw = math.sqrt(max(r * r - (yy - cy) ** 2, 0))
        d.line((cx - hw, yy, cx + hw, yy), fill=warna + (200,), width=4)
    d.line((cx - r, cy, cx + r, cy), fill=EMAS + (255,), width=8)
    if sorot > 0:
        hw = math.sqrt(r * r - dy * dy)
        d.line((cx - hw, cy + dy, cx + hw, cy + dy), fill=(255, 120, 90, int(255 * sorot)), width=10)
    se.tempel(img, lap, alpha)


# ------------------------------------------------------------------ adegan

def a_hook(c):
    img = latar((80, 20, 22), (14, 8, 14), (255, 140, 80), 0.55 + 0.1 * math.sin(c.t * 6), 980)
    d = ImageDraw.Draw(img, "RGBA")
    s = 0.9 + 0.1 * back_out(c.t / 0.3)
    besar(d, (540, 420), "TUGU KHATULISTIWA", int(86 * s), PUTIH, stroke=12)
    besar(d, (540, 545), "MELESET!", int(124 * s), KUNING, stroke=13)
    # A: tugu + garis nol yang tidak pas (sejak t=0)
    a = 1 - c.p(0.17, 0.2)
    z = c.p(0.56, 0.59) * (1 - c.p(0.95, 0.98))
    k = max(a, z)
    if k > 0:
        tugu(img, 540, 1180, 0.66 * s, k, goyang=math.sin(c.t * 2.2) * 1.2)
        d = ImageDraw.Draw(img, "RGBA")
        garis_h(d, 40, 1040, 1180, (255, 230, 120), k * 0.8, tebal=6)
        kecil(d, (150, 1150), "garis tugu", 30, k * 0.9)
        garis_h(d, 40, 1040, 1300, MERAH_CAP, k, tebal=10)
        se.teks(d, (200, 1340), "garis nol asli", 34, MERAH_CAP, nama_font="ui", stroke=5, stroke_warna=PUTIH, alpha=k)
        kurung_v(d, 820, 1186, 1294, "?", k * (0.6 + 0.4 * math.sin(c.t * 8) ** 2), uk=70, kiri=True)
    # B: tren "22 Desember Indonesia terbelah dua?"
    b = c.p(0.18, 0.21) * (1 - c.p(0.53, 0.56))
    if b > 0:
        balon(img, 540, 760 + math.sin(c.t * 3) * 5, "22 Desember, Indonesia", alpha=b, s=1.35 * skl(c, 0.18), uk=48)
        balon(img, 540, 900 + math.sin(c.t * 3 + 1) * 5, "terbelah dua?!", (255, 215, 205), b * c.p(0.28, 0.31),
              1.5 * skl(c, 0.28), ekor=-1, uk=52)
        se.kartu(img, 540, 1110, "Lagi viral di medsos", "titik balik matahari 2026", MERAH, alpha=b, tiang=False,
                 skala=1.3)
        cap(img, 540, 1290, "NGGAK BENER", c.p(0.44, 0.47) * b, skl(c, 0.44, 0.06), sudut=-6, uk=84)
    # C: "melesetnya berapa?"
    g = c.p(0.86, 0.89) * (1 - c.p(0.95, 0.98))
    if g > 0:
        cap(img, 540, 760, "BERAPA METER?", g, skl(c, 0.86, 0.06), sudut=-5, uk=88)
    return img


def a_solstis(c):
    img = latar((14, 26, 60), (6, 8, 20), (120, 160, 255), 0.3)
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 420), "TITIK BALIK MATAHARI", int(80 * back_out(c.t / 0.3)) + 1, KUNING, stroke=11)
    kecil(d, (540, 520), "solstis Desember · 22 Des 2026 dini hari WIB", 34, c.p(0.05, 0.12))
    bx, by, r = 640, 860, 290
    bumi(img, bx, by, r, c.p(0.02, 0.1), sorot=c.p(0.42, 0.5))
    mx = lerp(-120, 150, c.p(0.05, 0.25))
    matahari(img, mx, by + 116, 80, c.p(0.05, 0.15), c.t)
    d = ImageDraw.Draw(img, "RGBA")
    sinar = c.p(0.3, 0.45)
    dy = math.sin(math.radians(23.4)) * r
    if sinar > 0:
        for i in (-1, 0, 1):
            y = by + dy + i * 30
            x1 = lerp(mx + 120, bx - math.sqrt(max(r * r - (y - by) ** 2, 0)), sinar)
            d.line((mx + 120, y, x1, y), fill=(255, 220, 100, 220), width=6)
    se.kartu(img, 760, by + dy + 150, "Garis balik selatan", "± 23,4° Lintang Selatan", MERAH, alpha=c.p(0.44, 0.5),
             tiang=False, skala=1.2)
    se.kartu(img, 560, by - 30, "Khatulistiwa", "", (200, 150, 30), alpha=c.p(0.1, 0.18), tiang=False, skala=1.0)
    cap(img, 540, 1290, "TIAP TAHUN · AMAN", c.p(0.68, 0.73), skl(c, 0.68), sudut=-4, uk=74, warna=HIJAU_TUA)
    hdr(img, "Yang terjadi dini hari tadi")
    return img


def a_garis(c):
    kamera = se.kamera_antara(cam(NUS, -1.5, 117.5, 0.9), cam(NUS, -0.2, 110.5, 1.6), c.p(0.76, 0.92))
    img = se.render_peta(NUS, kamera)
    se.tint(img, (10, 8, 4), 0.12)
    d = ImageDraw.Draw(img, "RGBA")
    _, ye = kamera.layar(*NUS.px(0, 110))
    garis_h(d, 0, W, ye, (255, 215, 60), 1.0, tebal=9, progres=c.p(0.06, 0.4))
    se.glow(img, 540, ye, 300, (255, 200, 80), 0.25 * c.p(0.12, 0.3))
    d = ImageDraw.Draw(img, "RGBA")
    a = c.p(0.08, 0.16) * (1 - c.p(0.74, 0.8))
    besar(d, (540, ye - 280), "BELAHAN UTARA", 58, PUTIH, alpha=a)
    besar(d, (540, ye + 280), "BELAHAN SELATAN", 58, ES, alpha=a)
    for i, (nama, lat, lon) in enumerate((("Sumatra", 0.3, 100.3), ("Kalimantan", 0.4, 113.5),
                                         ("Sulawesi", 0.6, 121.0), ("Maluku", 0.5, 127.9))):
        m = (0.36, 0.44, 0.52, 0.63)[i]
        x, y = kamera.layar(*NUS.px(lat, lon))
        if 60 < x < W - 60:
            aa = c.p(m, m + 0.05) * (1 - c.p(0.74, 0.78))
            if i % 2 == 0:
                se.kartu(img, x, y - 10, nama, "", BIRU, alpha=aa, skala=1.0)
            else:
                se.kartu(img, x, y + 90, nama, "", BIRU, alpha=aa, skala=1.0, tiang=False)
    besar(d, (540, 430), "TERBELAH TIAP HARI", int(86 * back_out(c.t / 0.3)) + 1, KUNING, stroke=11)
    p = c.p(0.86, 0.9)
    if p > 0:
        x, y = kamera.layar(*NUS.px(*PONTIANAK))
        se.glow(img, x, y, 150, (255, 210, 110), p * (0.7 + 0.3 * math.sin(c.t * 6)))
        d = ImageDraw.Draw(img, "RGBA")
        d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=MERAH + (255,), outline=PUTIH + (255,), width=4)
        se.kartu(img, clamp(x, 300, 780), y - 30, "PONTIANAK", "tepat di garisnya", MERAH, alpha=p, skala=1.6 * skl(c, 0.86))
    hdr(img, "Garis khatulistiwa")
    return img


def a_1928(c):
    kamera = se.kamera_antara(cam(KALBAR, 0.0, 110.2, 0.75), cam(KALBAR, 0.1, 109.6, 1.3), c.p(0.0, 0.5))
    img = se.render_peta(KALBAR, kamera)
    se.tint(img, (12, 8, 4), 0.15)
    d = ImageDraw.Draw(img, "RGBA")
    _, ye = kamera.layar(*KALBAR.px(0, 109))
    garis_h(d, 0, W, ye, (255, 215, 60), 0.9, tebal=7)
    # rute kapal ekspedisi dari laut
    rute = [KALBAR.px(-3.5, 106.0), KALBAR.px(-1.8, 107.6), KALBAR.px(-0.5, 108.9), KALBAR.px(*PONTIANAK)]
    rute = [kamera.layar(*p) for p in rute]
    se.garis_putus(d, rute, c.p(0.15, 0.45), PUTIH, tebal=7)
    x, y = kamera.layar(*KALBAR.px(*PONTIANAK))
    d.ellipse((x - 15, y - 15, x + 15, y + 15), fill=MERAH + (255,), outline=PUTIH + (255,), width=4)
    besar(d, (540, 420), "31 MARET 1928", int(120 * back_out(c.t / 0.3)) + 1, KUNING, stroke=12)
    se.kartu(img, 540, 1100, "Ekspedisi internasional", "dipimpin ahli geografi Belanda", BIRU,
             alpha=c.p(0.33, 0.4) * (1 - c.p(0.7, 0.74)), tiang=False, skala=1.4 * skl(c, 0.33))
    e = c.p(0.74, 0.79)
    if e > 0:
        se.tint(img, (14, 10, 6), 0.55 * e)
        tugu(img, 540, 1250, 0.95 * skl(c, 0.74), e, versi=1928, goyang=math.sin(c.t * 2) * 1.0)
        d = ImageDraw.Draw(img, "RGBA")
        cap(img, 540, 600, "TONGGAK + PANAH", c.p(0.84, 0.88), skl(c, 0.84), sudut=-4, uk=74, warna=COKLAT)
    hdr(img, "Tugu pertama")
    return img


def a_silaban(c):
    img = latar((60, 40, 20), (14, 10, 8), (255, 205, 120), 0.45, 960)
    d = ImageDraw.Draw(img, "RGBA")
    a0 = 1 - c.p(0.15, 0.18)
    besar(d, (540, 700), "TAPI TUGU INI", int(100 * back_out(c.t / 0.3)) + 1, PUTIH, alpha=a0)
    besar(d, (540, 850), "NGGAK PERNAH DIAM", int(82 * back_out(c.t / 0.3)) + 1, KUNING, alpha=a0, stroke=12)
    b = c.p(0.18, 0.22)
    if b > 0:
        besar(d, (540, 420), "1938", int(150 * skl(c, 0.18)) + 1, KUNING, alpha=b * (1 - c.p(0.78, 0.81)), stroke=13)
        tugu(img, 540, 1180, 0.8 * skl(c, 0.2), b * (1 - c.p(0.78, 0.81)))
        d = ImageDraw.Draw(img, "RGBA")
        se.kartu(img, 540, 1290, "4 tiang kayu belian", "ditambah lingkaran & anak panah", COKLAT,
                 alpha=c.p(0.46, 0.52) * (1 - c.p(0.78, 0.81)), tiang=False, skala=1.3)
    e = c.p(0.62, 0.67)
    if e > 0:
        se.kartu(img, 540, 540, "Friedrich Silaban", "arsitek", MERAH, alpha=e * (1 - c.p(0.78, 0.81)), tiang=False,
                 skala=1.5 * skl(c, 0.62))
    m = c.p(0.79, 0.82)
    if m > 0:
        d = ImageDraw.Draw(img, "RGBA")
        se.kartu(img, 540, 520, "Friedrich Silaban", "yang kelak merancang…", MERAH, alpha=m, tiang=False, skala=1.5)
        panel = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(panel).ellipse((340, 760, 740, 1110), fill=(250, 238, 205, 235), outline=(120, 90, 50, 255),
                                      width=6)
        se.tempel(img, panel, m)
        d = ImageDraw.Draw(img, "RGBA")
        se.ikon_masjid(d, 540, 960, 3.2 * skl(c, 0.8), m)
        besar(d, (540, 1180), "MASJID ISTIQLAL", int(96 * skl(c, 0.86)) + 1, KUNING, alpha=c.p(0.86, 0.9), stroke=12)
        kecil(d, (540, 1290), "Jakarta · menang sayembara 1955", 38, c.p(0.9, 0.94))
    hdr(img, "Dibangun ulang")
    return img


def a_kubah(c):
    img = latar((22, 40, 84), (8, 12, 28), (255, 210, 140), 0.4, 1000)
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 420), "1990–1991", int(120 * back_out(c.t / 0.3)) + 1, KUNING, stroke=12)
    kubah(img, 540, 1250, 0.85, c.p(0.05, 0.15), isi_tugu=c.p(0.1, 0.2), duplikat=c.p(0.6, 0.72))
    d = ImageDraw.Draw(img, "RGBA")
    se.kartu(img, 540, 1335, "tugu asli", "di dalam kubah", COKLAT, alpha=c.p(0.25, 0.32), tiang=False, skala=1.0)
    se.kartu(img, 215, 700, "duplikat", "5× lebih besar", MERAH, alpha=c.p(0.78, 0.84), tiang=False,
             skala=1.15 * skl(c, 0.78))
    hdr(img, "Dilindungi kubah")
    return img


def denah(img, alpha_baru=0.0, kurung=0.0, t=0.0, gps=0.0):
    """Denah dari atas: tanah, tugu, Sungai Kapuas di selatan, garis tugu vs garis nol hasil ukur 2005."""
    d = ImageDraw.Draw(img, "RGBA")
    # Sungai Kapuas (bawah)
    pts = [(x, 1250 + math.sin(x / 170 + 1) * 30) for x in range(-20, W + 40, 20)]
    d.polygon(pts + [(W + 40, 1500), (-20, 1500)], fill=SUNGAI + (255,))
    d.line(pts, fill=(40, 70, 110, 255), width=6)
    for i in range(10):
        x = (i * 130 + t * 40) % (W + 100) - 50
        d.line((x, 1330 + (i % 3) * 30, x + 50, 1330 + (i % 3) * 30), fill=(170, 205, 235, 160), width=4)
    se.teks(d, (860, 1380), "Sungai Kapuas", 44, PUTIH, nama_font="tangan", stroke=4, stroke_warna=(30, 50, 80))
    # tugu (tampak atas: kubah lingkaran)
    tx, ty = 540, 760
    d.ellipse((tx - 90, ty - 90, tx + 90, ty + 90), fill=(225, 225, 210, 255), outline=(80, 70, 60, 255), width=6)
    d.ellipse((tx - 40, ty - 40, tx + 40, ty + 40), fill=(200, 210, 200, 255), outline=(80, 70, 60, 255), width=4)
    se.kartu(img, tx, ty - 110, "Tugu Khatulistiwa", "", MERAH, skala=1.2)
    d = ImageDraw.Draw(img, "RGBA")
    garis_h(d, 20, W - 20, ty, (255, 230, 120), 1.0, tebal=6)
    se.teks(d, (180, ty - 30), "garis tugu", 34, TINTA, nama_font="ui", stroke=4, stroke_warna=KREM)
    if alpha_baru > 0:
        yb = 1080
        garis_h(d, 20, W - 20, yb, MERAH_CAP, alpha_baru, tebal=11, progres=alpha_baru)
        se.teks(d, (200, yb + 42), "0° 0' 0\" asli", 40, MERAH_CAP, nama_font="caption", stroke=6, stroke_warna=PUTIH,
                alpha=alpha_baru)
        kurung_v(d, 300, ty + 4, yb - 4, "± 117 M", kurung, uk=74, kiri=False)
    if gps > 0:
        gx, gy = 880, 560 + math.sin(t * 2) * 8
        d.rectangle((gx - 34, gy - 22, gx + 34, gy + 22), fill=(200, 205, 215, int(255 * gps)), outline=(60, 60, 70, int(255 * gps)), width=4)
        for sx in (-1, 1):
            d.rectangle((gx + sx * 40, gy - 14, gx + sx * 110, gy + 14), fill=(50, 80, 160, int(255 * gps)),
                        outline=(30, 40, 80, int(255 * gps)), width=3)
        for k in range(3):
            rr = 40 + k * 26 + (t * 40) % 26
            d.arc((gx - rr, gy + 30 - rr, gx + rr, gy + 30 + rr), 110, 160, fill=(255, 255, 255, int(200 * gps)), width=4)


def a_bppt(c):
    img = se.latar_tekstur(W, H, 67, se.PASIR) if hasattr(se, "latar_tekstur") else latar()
    img = img.convert("RGBA")
    denah(img, alpha_baru=c.p(0.5, 0.62), kurung=c.p(0.69, 0.74), t=c.t, gps=c.p(0.06, 0.14))
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 420), "MARET 2005", int(118 * back_out(c.t / 0.3)) + 1, KUNING, stroke=12)
    se.kartu(img, 540, 1170, "Tim BPPT", "ukur ulang pakai GPS", BIRU, alpha=c.p(0.08, 0.15) * (1 - c.p(0.45, 0.5)),
             tiang=False,
             skala=1.25 * skl(c, 0.08))
    k = c.p(0.86, 0.9)
    if k > 0:
        cap(img, 680, 1180, "KE ARAH KAPUAS", k, skl(c, 0.86), sudut=-5, uk=60)
    hdr(img, "Diukur ulang")
    return img


def a_wajar(c):
    img = latar((20, 44, 40), (8, 14, 12), (200, 255, 200), 0.3)
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 420), "MELESET? IYA.", int(108 * back_out(c.t / 0.3)) + 1, PUTIH, stroke=12)
    a = c.p(0.36, 0.42)
    if a > 0:
        se.kartu(img, 540, 600, "Diukur 1928", "belum ada satelit GPS", COKLAT, alpha=a, tiang=False, skala=1.35 * skl(c, 0.36))
    # perbandingan: titik 117 m vs garis 40.000 km
    b = c.p(0.5, 0.56)
    if b > 0:
        d = ImageDraw.Draw(img, "RGBA")
        cx, cy, r = 540, 960, 230
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(40, 80, 140, int(255 * b)), outline=PUTIH + (int(255 * b),),
                  width=5)
        lingkar = c.p(0.7, 0.9)
        d.arc((cx - r, cy - r * 0.18, cx + r, cy + r * 0.18), 0, max(1, 360 * lingkar), fill=EMAS + (int(255 * b),),
              width=10)
        besar(d, (540, 1270), "40.000 KM", int(110 * skl(c, 0.83)) + 1, KUNING, alpha=c.p(0.83, 0.87), stroke=12)
        kecil(d, (540, 1210), "panjang khatulistiwa sekitar", 34, c.p(0.8, 0.84))
        # titik merah mungil = 117 m
        tt = c.p(0.58, 0.63)
        d.ellipse((cx + r * 0.95 - 6, cy - 6, cx + r * 0.95 + 6, cy + 6), fill=MERAH_CAP + (int(255 * tt),))
        se.teks(d, (cx + r * 0.95 + 20, cy - 40), "117 m", 40, (255, 140, 120), nama_font="caption", anchor="lm",
                stroke=5, stroke_warna=(0, 0, 0), alpha=tt * b)
    hdr(img, "Wajar, kok")
    return img


_MASKOT = None


def maskot():
    global _MASKOT
    if _MASKOT is None and MASKOT.exists():
        m = Image.open(MASKOT).convert("RGBA").crop((140, 90, 940, 870))
        _MASKOT = m.resize((380, int(380 * m.height / m.width)), Image.LANCZOS)
    return _MASKOT


def a_penutup(c):
    img = latar((80, 20, 22), (14, 8, 14), (255, 170, 100), 0.5, 960)
    d = ImageDraw.Draw(img, "RGBA")
    a = 1 - c.p(0.7, 0.73)
    if a > 0:
        a1 = 1 - c.p(0.33, 0.36)
        besar(d, (540, 420), "BUKAN GARA-GARA", int(90 * back_out(c.t / 0.3)) + 1, PUTIH, alpha=a * a1, stroke=12)
        besar(d, (540, 530), "22 DESEMBER", int(100 * back_out(c.t / 0.3)) + 1, KUNING, alpha=a * a1, stroke=12)
        besar(d, (540, 420), "UDAH TERBELAH", int(100 * skl(c, 0.35)) + 1, PUTIH, alpha=a * c.p(0.35, 0.38), stroke=12)
        besar(d, (540, 530), "DARI DULU", int(100 * skl(c, 0.35)) + 1, KUNING, alpha=a * c.p(0.35, 0.38), stroke=12)
        tugu(img, 540, 1160, 0.7, a, goyang=math.sin(c.t * 2.2) * 1.2)
        d = ImageDraw.Draw(img, "RGBA")
        garis_h(d, 40, 1040, 1160, (255, 230, 120), a * 0.8, tebal=6)
        garis_h(d, 40, 1040, 1260, MERAH_CAP, a, tebal=10)
        kurung_v(d, 860, 1166, 1254, "117 M", a * c.p(0.54, 0.6), uk=56, kiri=True)
        cap(img, 540, 1335, "GESER DIKIT AJA", a * c.p(0.6, 0.65), skl(c, 0.6), sudut=-4, uk=62)
    e = c.p(0.72, 0.77)
    if e > 0:
        se.tint(img, (10, 6, 14), 0.55 * e)
        m = maskot()
        if m is not None:
            loncat = abs(math.sin(c.t * 5)) * 18
            se.tempel(img, m, e, (540 - m.width // 2, int(520 - loncat)))
        lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lap)
        sk = back_out((c.t / c.d - 0.72) / 0.07)
        w2 = 380 * sk
        dl.rounded_rectangle((540 - w2, 920, 540 + w2, 1050), 40, fill=(200, 52, 44, 245))
        dl.text((540, 985), "NGOMONGIN SEJARAH", font=se.font("caption", int(56 * sk) + 1), fill=PUTIH, anchor="mm")
        dl.text((540, 1120), "Follow buat cerita berikutnya", font=se.font("ui", 46), fill=PUTIH, anchor="mm",
                stroke_width=4, stroke_fill=(0, 0, 0))
        se.tempel(img, lap, e)
    return img


ADEGAN = [
    Adegan("hook", "Tugu Khatulistiwa ternyata meleset. Lagi rame kan, dua puluh dua Desember Indonesia terbelah "
                   "dua? Itu nggak bener. Tapi tugu penanda garis tengah bumi kita, ternyata nggak pas di garisnya. "
                   "Melesetnya, berapa?", a_hook, transisi=False),
    Adegan("solstis", "Dini hari tadi cuma titik balik matahari. Matahari sampai di titik paling selatannya. Datang "
                      "tiap tahun, dan nggak membelah apa-apa.", a_solstis),
    Adegan("garis", "Tapi Indonesia memang terbelah dua, tiap hari. Garis khatulistiwa lewat Sumatra, Kalimantan, "
                    "Sulawesi, sampai Maluku. Dan satu kota duduk tepat di atasnya: Pontianak.", a_garis),
    Adegan("1928", "Tiga puluh satu Maret, seribu sembilan ratus dua puluh delapan. Ekspedisi internasional pimpinan "
                   "ahli geografi Belanda datang buat nentuin titiknya. Hasilnya, tonggak kayu dengan anak panah.",
           a_1928),
    Adegan("silaban", "Tapi tugu ini nggak pernah diam. Tahun seribu sembilan ratus tiga puluh delapan, dibangun "
                      "ulang pakai empat tiang kayu belian, oleh Friedrich Silaban. Yang kelak merancang Masjid "
                      "Istiqlal.", a_silaban, transisi=False),
    Adegan("kubah", "Tahun sembilan puluhan, tugu aslinya dilindungi kubah. Lalu di atasnya dibikin duplikat, lima "
                    "kali lebih besar.", a_kubah),
    Adegan("bppt", "Lalu Maret dua ribu lima, tim BPPT ngukur ulang pakai GPS. Hasilnya? Titik nol yang sebenarnya "
                   "ada sekitar seratus tujuh belas meter dari tugu, ke arah Sungai Kapuas.", a_bppt, transisi=False),
    Adegan("wajar", "Meleset? Iya. Tapi itu diukur tanpa satelit, dan cuma seratusan meter, dari garis yang "
                    "panjangnya empat puluh ribu kilometer.", a_wajar),
    Adegan("penutup", "Jadi, Indonesia nggak terbelah gara-gara dua puluh dua Desember. Udah terbelah dari dulu. "
                      "Penandanya aja yang geser dikit. Follow Ngomongin Sejarah buat cerita berikutnya!", a_penutup),
]
