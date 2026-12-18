"""Shorts ±88 detik: Asal-usul THR — dari "persekot" (utang) pamong praja sampai THR Keagamaan.

Tren pemicu: 18 Desember 2026 = batas akhir pembayaran THR Natal (H-7 Natal).
Ilustrasi: amplop THR, uang kertas, slip gaji, buruh bersiluet dengan poster, surat edaran, garis waktu.
Tidak menampilkan wajah tokoh: hanya siluet, kartu nama, dan benda.
Waktu animasi di dalam adegan pakai fraksi durasi: ctx.p(0.2, 0.5).
"""

import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import peta_data as pd
import shorts_engine as se
from shorts_engine import MERAH, PUTIH, TINTA, W, H, KUNING, Adegan, Peta, back_out, clamp

NAMA_FILE = "thr-pertama-itu-utang-shorts"
SUARA = "id-ID-ArdiNeural"
KECEPATAN = "+15%"
NADA = "-2Hz"
JUDUL = "ASAL-USUL THR"

MASKOT = Path(__file__).resolve().parents[3] / "branding" / "maskot.png"
KREM = (250, 238, 205)
KREM_LABEL = (240, 225, 190)
COKLAT = (120, 80, 45)
BIRU = (30, 70, 130)
HIJAU_TUA = (30, 110, 60)
HIJAU_UANG = (88, 150, 104)
EMAS = (240, 190, 60)
MERAH_CAP = (200, 30, 25)
MERAH_TUA = (170, 30, 20)
SILUET = (16, 12, 18)
TERANG = (255, 235, 190)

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
            seed=63, darat=pd.SEMUA)
JAKARTA = (-6.18, 106.82)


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
    dl.rounded_rectangle((cx - lw / 2, cy - lh / 2, cx + lw / 2, cy + lh / 2), 18, fill=(250, 240, 215, 230),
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


def perkamen(gelap=0.0):
    if "perkamen" not in _CACHE:
        _CACHE["perkamen"] = se.latar_tekstur(W, H, 63).convert("RGBA")
    img = _CACHE["perkamen"].copy()
    if gelap > 0:
        se.tint(img, (12, 8, 4), gelap)
    return img


# ------------------------------------------------------------------ ilustrasi

def uang(d, cx, cy, w=250, h=120, isi="Rp", a=255, warna=HIJAU_UANG):
    d.rounded_rectangle((cx - w / 2 + 5, cy - h / 2 + 7, cx + w / 2 + 5, cy + h / 2 + 7), 10, fill=(0, 0, 0, int(a * 0.3)))
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 10, fill=warna + (a,),
                        outline=(40, 80, 52, a), width=4)
    d.rounded_rectangle((cx - w / 2 + 12, cy - h / 2 + 12, cx + w / 2 - 12, cy + h / 2 - 12), 6,
                        outline=(225, 240, 215, a), width=2)
    d.ellipse((cx - h * 0.3, cy - h * 0.3, cx + h * 0.3, cy + h * 0.3), fill=(225, 240, 215, a))
    d.text((cx, cy), isi, font=se.font("caption", int(h * 0.3)), fill=(40, 80, 52, a), anchor="mm")


def amplop(img, cx, cy, s=1.0, alpha=1.0, label="THR", goyang=0.0, isi_uang=True):
    """Amplop besar dengan uang menyembul. (cx, cy) = pusat badan amplop."""
    if alpha <= 0.01 or s <= 0.01:
        return
    lw, lh = int(660 * s), int(420 * s)
    lap = Image.new("RGBA", (lw + 200, lh + 400), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    ox, oy = 100, 260
    if isi_uang:
        for i, (dx, dy) in enumerate(((-150, -150), (20, -190), (170, -130))):
            uang(d, ox + lw / 2 + dx * s, oy + (60 + dy) * s + 100 * s, int(270 * s), int(300 * s),
                 "Rp", warna=(HIJAU_UANG, (104, 166, 118), (76, 138, 96))[i])
    d.rounded_rectangle((ox + 8, oy + 12, ox + lw + 8, oy + lh + 12), 20, fill=(0, 0, 0, 100))
    d.rounded_rectangle((ox, oy, ox + lw, oy + lh), 20, fill=KREM + (255,), outline=COKLAT + (255,), width=max(3, int(7 * s)))
    d.line((ox, oy + lh, ox + lw * 0.42, oy + lh * 0.5), fill=COKLAT + (160,), width=max(2, int(4 * s)))
    d.line((ox + lw, oy + lh, ox + lw * 0.58, oy + lh * 0.5), fill=COKLAT + (160,), width=max(2, int(4 * s)))
    d.polygon([(ox, oy + 6), (ox + lw, oy + 6), (ox + lw / 2, oy + lh * 0.56)], fill=(238, 220, 178, 255),
              outline=COKLAT + (255,))
    if label:
        d.text((ox + lw / 2, oy + lh * 0.74), label, font=se.font("caption", int(120 * s) + 1), fill=MERAH_TUA + (255,),
               anchor="mm")
    if goyang:
        lap = lap.rotate(goyang, resample=Image.BICUBIC, center=(ox + lw / 2, oy + lh / 2))
    se.tempel(img, lap, alpha, (int(cx - ox - lw / 2), int(cy - oy - lh / 2)))


def orang(d, x, y, r=40, warna=SILUET, a=255, topi=False):
    """Siluet orang (tanpa wajah). (x, y) = pusat kepala."""
    w = warna + (a,)
    d.ellipse((x - r * 1.9, y + r * 0.75, x + r * 1.9, y + r * 3.8), fill=w)
    d.rectangle((x - r * 1.9, y + r * 2.2, x + r * 1.9, y + r * 5.0), fill=w)
    d.rectangle((x - r * 0.42, y + r * 0.5, x + r * 0.42, y + r * 1.2), fill=w)
    d.ellipse((x - r, y - r, x + r, y + r), fill=w)
    if topi:
        d.polygon([(x - r * 0.95, y - r * 0.35), (x - r * 0.8, y - r * 1.5), (x + r * 0.8, y - r * 1.5),
                   (x + r * 0.95, y - r * 0.35)], fill=w)


def poster(d, x, y, isi, s=1.0, a=255, warna=KREM, tinta=MERAH_TUA):
    """Poster demo bertiang. (x, y) = ujung bawah tiang."""
    f = se.font("caption", int(44 * s) + 1)
    lw = f.getlength(isi) + 44 * s
    lh = 92 * s
    d.line((x, y, x, y - 250 * s), fill=(70, 50, 30, a), width=max(3, int(9 * s)))
    d.rounded_rectangle((x - lw / 2, y - 250 * s - lh, x + lw / 2, y - 250 * s), 10, fill=warna + (a,),
                        outline=(40, 30, 20, a), width=4)
    d.text((x, y - 250 * s - lh / 2), isi, font=f, fill=tinta + (a,), anchor="mm")


def pabrik(d, x0, gy, s=1.0, warna=(34, 26, 34), a=255):
    w = warna + (a,)
    d.rectangle((x0, gy - 190 * s, x0 + 520 * s, gy), fill=w)
    for i in range(4):
        bx = x0 + i * 130 * s
        d.polygon([(bx, gy - 190 * s), (bx, gy - 290 * s), (bx + 130 * s, gy - 190 * s)], fill=w)
    for cx_, tg in ((560, 470), (650, 390)):
        d.rectangle((x0 + cx_ * s, gy - tg * s, x0 + (cx_ + 56) * s, gy), fill=w)
    for i in range(5):
        d.rectangle((x0 + (40 + i * 95) * s, gy - 130 * s, x0 + (90 + i * 95) * s, gy - 80 * s),
                    fill=(250, 200, 110, int(a * 0.8)))


def kertas(img, box, alpha=1.0):
    """Lembar kertas (surat / slip)."""
    if alpha <= 0.01:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    x0, y0, x1, y1 = box
    d.rectangle((x0 + 10, y0 + 14, x1 + 10, y1 + 14), fill=(0, 0, 0, 110))
    d.rectangle(box, fill=(252, 246, 228, 255), outline=(120, 90, 50, 255), width=4)
    se.tempel(img, lap, alpha)


TAHUN = ["1951–52", "1952", "1954", "1961", "1994", "2016"]


def garis_waktu(img, aktif, alpha=1.0):
    """Garis waktu di bawah (y ± 1310); titik sampai indeks `aktif` menyala."""
    if alpha <= 0.01:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    d.rounded_rectangle((40, 1262, 1040, 1362), 26, fill=(20, 14, 10, 205))
    xs = [130 + i * 164 for i in range(len(TAHUN))]
    d.line((xs[0], 1296, xs[-1], 1296), fill=(150, 130, 100, 255), width=6)
    d.line((xs[0], 1296, xs[aktif], 1296), fill=KUNING + (255,), width=6)
    for i, x in enumerate(xs):
        nyala = i <= aktif
        r = 15 if i == aktif else 10
        d.ellipse((x - r, 1296 - r, x + r, 1296 + r), fill=(KUNING if nyala else (150, 130, 100)) + (255,),
                  outline=(20, 14, 10, 255), width=3)
        d.text((x, 1336), TAHUN[i], font=se.font("ui", 26 if i != aktif else 30),
               fill=(KUNING if i == aktif else (235, 225, 200) if nyala else (150, 130, 100)) + (255,), anchor="mm")
    se.tempel(img, lap, alpha)


# ------------------------------------------------------------------ adegan

def a_hook(c):
    img = gradien((70, 14, 14), (24, 8, 10), sampai=1500)
    se.glow(img, 540, 980, 560, (255, 190, 90), 0.75 + 0.08 * math.sin(c.t * 5))
    amplop(img, 540, 1010, 1.0, 1.0, goyang=math.sin(c.t * 2.2) * 2.5)
    d = ImageDraw.Draw(img, "RGBA")
    s = 0.88 + 0.12 * back_out(c.t / 0.3)
    besar(d, (540, 395), "THR PERTAMA ITU", int(98 * s), PUTIH, stroke=10)
    besar(d, (540, 525), "UTANG", int(160 * s), KUNING, stroke=13)
    cap(img, 540, 930, "DIPOTONG GAJI", 1.0 - c.p(0.62, 0.68), 0.9 + 0.1 * back_out(c.t / 0.3), sudut=-10, uk=84)
    a = c.p(0.2, 0.26) * (1 - c.p(0.56, 0.62))
    se.kartu(img, 540, 1300, "Hari ini: batas akhir THR Natal dibayar", "18 Desember 2026 (H-7 Natal)", MERAH,
             alpha=a, tiang=False, skala=1.1 * skl(c, 0.2))
    b = c.p(0.44, 0.5) * (1 - c.p(0.66, 0.7))
    if b > 0:
        cap(img, 540, 1130, "BUKAN HADIAH", b, skl(c, 0.44), sudut=7, uk=88, warna=BIRU)
    e = c.p(0.7, 0.77)
    if e > 0:
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 1245), "Nama “THR” lahir tahun…", 64, PUTIH, alpha=e, stroke=8)
        besar(d, (540, 1335), "????", int(96 * skl(c, 0.78)) + 1, KUNING, alpha=c.p(0.78, 0.84), stroke=10)
    return img


def a_sukiman(c):
    kamera = se.kamera_antara(cam(JAWA, -7.0, 108.6, 1.0), cam(JAWA, -6.5, 107.3, 2.1), c.p(0.0, 0.3))
    img = se.render_peta(JAWA, kamera)
    se.tint(img, (12, 8, 4), 0.3 * c.p(0.26, 0.36))
    xb, yb = kamera.layar(*JAWA.px(*JAKARTA))
    se.glow(img, xb, yb, 170, (255, 210, 110), 1.0 + 0.3 * math.sin(c.t * 6))
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse((xb - 15, yb - 15, xb + 15, yb + 15), fill=MERAH + (255,), outline=PUTIH + (255,), width=3)
    se.kartu(img, clamp(xb + 30, 260, 800), yb - 100, "Jakarta", "", MERAH, alpha=1 - c.p(0.26, 0.32), tiang=False)
    s0 = back_out(c.t / 0.3)
    besar(d, (540, 430), "AWAL 1950-AN", int(112 * s0) + 1, KUNING, alpha=1 - c.p(0.26, 0.32))
    b = c.p(0.3, 0.38)
    if b > 0:
        se.panel(img, (90, 400, 990, 1210), alpha=b)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 475), "Kabinet Soekiman", 80, TINTA, nama_font="judul", alpha=b)
        se.teks(d, (540, 550), "Perdana Menteri, 1951–1952", 38, (90, 70, 50), alpha=b)
        amplop(img, 540, 760, 0.5 * skl(c, 0.34), b, label="")
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 915), "uang lebaran, tapi cuma buat…", 44, (90, 70, 50), alpha=c.p(0.44, 0.5))
        se.teks(d, (540, 1010), "PAMONG PRAJA", int(96 * skl(c, 0.56)) + 1, MERAH_TUA, nama_font="caption",
                alpha=c.p(0.56, 0.62))
        se.teks(d, (540, 1120), "sekarang: PNS", 58, BIRU, nama_font="caption", alpha=c.p(0.78, 0.84))
    garis_waktu(img, 0, c.p(0.1, 0.2))
    hdr(img, "Awalnya")
    return img


def a_persekot(c):
    img = perkamen(0.12)
    d = ImageDraw.Draw(img, "RGBA")
    k = c.t / c.d
    s0 = back_out(c.t / 0.3)
    if k < 0.36:
        besar(d, (540, 440), "Rp125 – Rp200", int(118 * s0) + 1, TERANG, sw=(20, 12, 4))
        for i in range(5):
            a = clamp((k - 0.03 * i) / 0.05)
            uang(d, 250 + i * 145, 760 + (i % 2) * 150 - (1 - a) * 60, 270, 130, "Rp", int(255 * a))
        se.teks(d, (540, 1090), "per orang, cair menjelang Lebaran", 44, (60, 44, 30), alpha=c.p(0.1, 0.16))
    else:
        besar(d, (540, 430), "“PERSEKOT”", int(128 * skl(c, 0.36)) + 1, KUNING, stroke=11, sw=(20, 12, 4))
        se.teks(d, (540, 540), "= uang muka (pinjaman)", 52, (60, 44, 30), nama_font="caption",
                alpha=c.p(0.4, 0.46))
        sa = c.p(0.48, 0.56)
        if sa > 0:
            kertas(img, (220, 620, 860, 1200), sa)
            d = ImageDraw.Draw(img, "RGBA")
            se.teks(d, (540, 680), "SLIP GAJI", 52, TINTA, nama_font="judul", alpha=sa)
            d.line((260, 720, 820, 720), fill=(120, 90, 50, int(255 * sa)), width=3)
            for i, (lbl, nil) in enumerate((("Gaji bulan ini", "Rp ……"), ("Gaji bulan depan", "Rp ……"))):
                y = 790 + i * 190
                se.teks(d, (270, y), lbl, 40, TINTA, anchor="lm", alpha=sa)
                se.teks(d, (810, y), nil, 40, TINTA, anchor="rm", alpha=sa)
                pa = c.p(0.72 + i * 0.08, 0.78 + i * 0.08)
                se.teks(d, (270, y + 70), "potongan", 38, MERAH_CAP, anchor="lm", alpha=pa)
                se.teks(d, (810, y + 70), "– Rp ……", 40, MERAH_CAP, nama_font="caption", anchor="rm", alpha=pa)
            cap(img, 540, 1130, "HARUS BALIK", c.p(0.86, 0.9), skl(c, 0.86), sudut=-7, uk=70)
    garis_waktu(img, 0)
    hdr(img, "Berapa?")
    return img


def a_buruh(c):
    img = gradien((34, 30, 52), (70, 46, 40), sampai=1500)
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle((0, 1130, W, H), fill=(24, 18, 20, 255))
    d.line((540, 600, 540, 1130), fill=(250, 240, 215, 90), width=4)
    # kiri: pamong praja + amplop
    se.glow(img, 270, 900, 260, (255, 210, 110), 0.7)
    d = ImageDraw.Draw(img, "RGBA")
    orang(d, 270, 890, 46, (60, 54, 80), topi=True)
    amplop(img, 270, 1040, 0.3, 1.0, label="")
    # kanan: buruh + pabrik
    d = ImageDraw.Draw(img, "RGBA")
    pabrik(d, 600, 1130, 0.62)
    orang(d, 810, 890, 46, SILUET)
    s0 = back_out(c.t / 0.3)
    besar(d, (540, 440), "BURUH SWASTA?", int(100 * s0) + 1, KUNING)
    se.kartu(img, 270, 680, "Pamong praja", "dapat", HIJAU_TUA, tiang=False, skala=1.1)
    se.kartu(img, 810, 680, "Buruh swasta", "nggak dapat apa-apa", MERAH, alpha=c.p(0.14, 0.2), tiang=False,
             skala=1.1 * skl(c, 0.14))
    x = c.p(0.2, 0.3)
    if x > 0:
        d = ImageDraw.Draw(img, "RGBA")
        d.line((720, 960, 720 + 180 * x, 960 + 150 * x), fill=MERAH_CAP + (255,), width=18)
        x2 = c.p(0.26, 0.36)
        d.line((900, 960, 900 - 180 * x2, 960 + 150 * x2), fill=MERAH_CAP + (255,), width=18)
    se.kartu(img, 540, 1200, "sama-sama kerja, sama-sama Lebaran", "", COKLAT, alpha=c.p(0.5, 0.58), tiang=False,
             skala=1.15 * skl(c, 0.5))
    garis_waktu(img, 0)
    hdr(img, "Nggak adil?")
    return img


def kerumunan(d, t, a=255, poster_a=1.0, n=7):
    rng = random.Random(5)
    isi = ["MOGOK", "KAMI JUGA!", "ADIL!", "MOGOK", "HADIAH LEBARAN"]
    for i in range(n):
        x = 80 + i * (920 / (n - 1)) + rng.uniform(-20, 20)
        y = 1010 + rng.uniform(-20, 20) + math.sin(t * 3 + i * 1.4) * 6
        orang(d, x, y, 40, (22, 16, 22), a)
    for i, x in enumerate((190, 470, 800)):
        y = 1010 + math.sin(t * 3.4 + i * 2) * 10
        poster(d, x, y, isi[i], 1.05, int(a * poster_a))
    for i in range(5):
        x = 150 + i * 195 + rng.uniform(-20, 20)
        y = 1120 + math.sin(t * 3 + i * 1.9) * 6
        orang(d, x, y, 52, (10, 8, 12), a)


def a_mogok(c):
    img = gradien((90, 20, 16), (30, 12, 14), sampai=1500)
    se.glow(img, 540, 1000, 600, (255, 120, 60), 0.5 + 0.1 * math.sin(c.t * 6))
    d = ImageDraw.Draw(img, "RGBA")
    pabrik(d, 40, 960, 1.3, (48, 18, 18))
    kerumunan(d, c.t, 255, 1.0)
    d.rectangle((0, 1250, W, H), fill=(10, 8, 12, 255))
    s0 = back_out(c.t / 0.3)
    besar(d, (540, 440), "MULAI PANAS…", int(104 * s0) + 1, PUTIH, alpha=1 - c.p(0.18, 0.23))
    b = c.p(0.22, 0.28)
    if b > 0:
        besar(d, (540, 410), "13 FEBRUARI 1952", int(100 * skl(c, 0.22)) + 1, KUNING, alpha=b, stroke=10)
        besar(d, (540, 530), "BURUH MOGOK KERJA", int(76 * skl(c, 0.5)) + 1, PUTIH, alpha=c.p(0.5, 0.56))
    se.kartu(img, 540, 1185, "Tuntutannya: kami juga mau", "persekot Lebaran jangan cuma buat pegawai negeri",
             MERAH, alpha=c.p(0.72, 0.78), tiang=False, skala=1.1 * skl(c, 0.72))
    garis_waktu(img, 1)
    hdr(img, "Protes")
    return img


def a_edaran(c):
    img = perkamen(0.3)
    kertas(img, (170, 560, 910, 1210), 1.0)
    d = ImageDraw.Draw(img, "RGBA")
    s0 = back_out(c.t / 0.3)
    besar(d, (540, 440), "1954", int(150 * s0) + 1, TERANG, sw=(20, 12, 4))
    se.teks(d, (540, 620), "SURAT EDARAN", 50, TINTA, nama_font="judul")
    se.teks(d, (540, 672), "Menteri Perburuhan", 34, (90, 70, 50))
    d.line((220, 708, 860, 708), fill=(120, 90, 50, 255), width=3)
    se.teks(d, (540, 790), "“HADIAH LEBARAN”", int(60 * skl(c, 0.3)) + 1, MERAH_TUA, nama_font="caption",
            alpha=c.p(0.3, 0.36))
    se.teks(d, (540, 920), "1/12 upah", int(110 * skl(c, 0.52)) + 1, BIRU, nama_font="caption", alpha=c.p(0.52, 0.58))
    se.teks(d, (540, 1020), "min. Rp50 · maks. Rp300", 38, (90, 70, 50), alpha=c.p(0.6, 0.66))
    for y in (1080, 1110, 1140):
        d.line((240, y, 840 - (y % 7) * 20, y), fill=(120, 90, 50, 110), width=4)
    cap(img, 540, 1120, "CUMA IMBAUAN", c.p(0.8, 0.85), skl(c, 0.8), sudut=-9, uk=92)
    garis_waktu(img, 2)
    hdr(img, "Akhirnya didengar")
    return img


def a_wajib(c):
    img = gradien((20, 50, 40), (14, 24, 22), sampai=1500)
    se.glow(img, 540, 800, 520, (120, 230, 150), 0.5)
    amplop(img, 540, 900, 0.78, 1.0, label="", goyang=math.sin(c.t * 2) * 2)
    d = ImageDraw.Draw(img, "RGBA")
    s0 = back_out(c.t / 0.3)
    besar(d, (540, 430), "1961", int(170 * s0) + 1, KUNING, stroke=12)
    cap(img, 540, 930, "WAJIB", c.p(0.3, 0.36), 1.25 * skl(c, 0.3), sudut=-10, uk=120, warna=HIJAU_TUA)
    se.kartu(img, 540, 1180, "Syarat: sudah kerja minimal 3 bulan", "Peraturan Menteri Perburuhan No. 1/1961",
             HIJAU_TUA, alpha=c.p(0.58, 0.64), tiang=False, skala=1.15 * skl(c, 0.58))
    garis_waktu(img, 3)
    hdr(img, "Jadi kewajiban")
    return img


def a_nama(c):
    img = gradien((70, 14, 14), (24, 8, 10), sampai=1500)
    se.glow(img, 540, 820, 560, (255, 190, 90), 0.7)
    d = ImageDraw.Draw(img, "RGBA")
    s0 = back_out(c.t / 0.3)
    besar(d, (540, 440), "NAMA “THR”?", int(110 * s0) + 1, PUTIH, alpha=1 - c.p(0.16, 0.2))
    b = c.p(0.2, 0.26)
    if b > 0:
        besar(d, (540, 430), "1994", int(210 * skl(c, 0.2)) + 1, KUNING, alpha=b, stroke=14)
        kecil(d, (540, 560), "baru saat itu namanya resmi", 42, b)
    amplop(img, 540, 800, 0.55 * skl(c, 0.2), b * (1 - c.p(0.62, 0.68)), isi_uang=False)
    t2 = c.p(0.42, 0.48)
    if t2 > 0:
        se.panel(img, (110, 990, 970, 1210), alpha=t2 * (1 - c.p(0.62, 0.68)))
        d = ImageDraw.Draw(img, "RGBA")
        a2 = t2 * (1 - c.p(0.62, 0.68))
        se.teks(d, (540, 1060), "Tunjangan Hari Raya", 76, MERAH_TUA, nama_font="judul", alpha=a2)
        se.teks(d, (540, 1145), "KEAGAMAAN", 66, BIRU, nama_font="caption", alpha=c.p(0.5, 0.55) * a2)
    g = c.p(0.66, 0.72)
    if g > 0:
        d = ImageDraw.Draw(img, "RGBA")
        kecil(d, (540, 680), "berlaku buat semua agama", 46, g)
        nama = [("Idulfitri", (300, 790)), ("Natal", (780, 790)), ("Nyepi", (300, 950)), ("Waisak", (780, 950))]
        for i, (nm, (x, y)) in enumerate(nama):
            natal = nm == "Natal"
            sorot = natal and c.p(0.86, 0.9) > 0
            if sorot:
                se.glow(img, x, y, 220, (255, 220, 120), 1.0 + 0.2 * math.sin(c.t * 7))
            se.kartu(img, x, y, nm, "", MERAH if natal else COKLAT, alpha=c.p(0.68 + i * 0.03, 0.73 + i * 0.03),
                     tiang=False, skala=(1.9 if sorot else 1.6), lebar=230)
        cap(img, 540, 1130, "MAKANYA ADA THR NATAL", c.p(0.88, 0.92), skl(c, 0.88), sudut=-5, uk=50)
    garis_waktu(img, 4)
    hdr(img, "Lahirnya nama THR")
    return img


def a_sekarang(c):
    img = perkamen(0.25)
    d = ImageDraw.Draw(img, "RGBA")
    s0 = back_out(c.t / 0.3)
    besar(d, (540, 440), "SEKARANG", int(120 * s0) + 1, TERANG, sw=(20, 12, 4))
    baris = [("Kerja 1 bulan sudah berhak", "sejak aturan tahun 2016", HIJAU_TUA, 0.08),
             ("Cair paling lambat H-7", "tujuh hari sebelum hari raya", BIRU, 0.36),
             ("Nggak boleh dicicil", "telat? kena denda 5%", MERAH, 0.7)]
    for i, (j, s, w, m) in enumerate(baris):
        se.kartu(img, 540, 660 + i * 200, j, s, w, alpha=c.p(m, m + 0.07), tiang=False, skala=1.55 * skl(c, m))
    garis_waktu(img, 5)
    hdr(img, "Aturan hari ini")
    return img


_MASKOT = None


def maskot():
    global _MASKOT
    if _MASKOT is None and MASKOT.exists():
        m = Image.open(MASKOT).convert("RGBA").crop((140, 90, 940, 870))
        _MASKOT = m.resize((380, int(380 * m.height / m.width)), Image.LANCZOS)
    return _MASKOT


def a_penutup(c):
    img = gradien((70, 14, 14), (24, 8, 10), sampai=1500)
    se.glow(img, 540, 1000, 600, (255, 150, 80), 0.5)
    d = ImageDraw.Draw(img, "RGBA")
    kerumunan(d, c.t, 255, 1.0)
    d.rectangle((0, 1250, W, H), fill=(10, 8, 12, 255))
    a = c.p(0.02, 0.1) * (1 - c.p(0.58, 0.64))
    if a > 0:
        se.panel(img, (90, 400, 990, 760), alpha=a)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 480), "THR yang kamu terima…", 58, TINTA, nama_font="judul", alpha=a)
        se.teks(d, (540, 570), "bukan hadiah dari langit", 46, (90, 70, 50), alpha=c.p(0.14, 0.22) * a)
        se.teks(d, (540, 670), "hasil protes panjang buruh", 58, MERAH_TUA, nama_font="caption",
                alpha=c.p(0.34, 0.42) * a)
    b = c.p(0.64, 0.72)
    if b > 0:
        se.tint(img, (12, 8, 4), 0.45 * b)
        m = maskot()
        if m is not None:
            loncat = abs(math.sin(c.t * 5)) * 18
            se.tempel(img, m, b, (540 - m.width // 2, int(520 - loncat)))
        lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lap)
        sk = back_out((c.t / c.d - 0.64) / 0.1)
        w2 = 380 * sk
        dl.rounded_rectangle((540 - w2, 920, 540 + w2, 1050), 40, fill=(200, 52, 44, 245))
        dl.text((540, 985), "NGOMONGIN SEJARAH", font=se.font("caption", int(56 * sk) + 1), fill=PUTIH, anchor="mm")
        dl.text((540, 1120), "Follow buat cerita berikutnya", font=se.font("ui", 46), fill=PUTIH, anchor="mm",
                stroke_width=4, stroke_fill=(0, 0, 0))
        se.tempel(img, lap, b)
    return img


ADEGAN = [
    Adegan("hook", "THR pertama itu, ternyata utang. Hari ini, batas akhir THR Natal dibayar. Tapi dulu, THR bukan "
                   "hadiah. Dan nama THR sendiri, jauh lebih muda dari yang kamu kira.", a_hook,
           transisi=False),
    Adegan("sukiman", "Awal tahun lima puluhan. Kabinet Perdana Menteri Sukiman, ngasih uang lebaran. Tapi cuma buat "
                      "pamong praja. Sekarang, PNS.", a_sukiman),
    Adegan("persekot", "Jumlahnya, seratus dua puluh lima sampai dua ratus rupiah. Namanya, persekot. Artinya, uang "
                       "muka. Habis lebaran, gaji mereka dipotong buat balikin.", a_persekot),
    Adegan("buruh", "Buruh swasta? Nggak dapat apa-apa. Padahal sama-sama kerja, sama-sama lebaran.", a_buruh),
    Adegan("mogok", "Nah, di sini mulai panas. Tiga belas Februari, lima puluh dua. Buruh mogok kerja. "
                    "Tuntutannya, kami juga mau.", a_mogok, transisi=False),
    Adegan("edaran", "Tahun lima empat, Menteri Perburuhan ngeluarin surat edaran. Namanya, hadiah lebaran. "
                     "Besarnya, seperdua belas upah. Tapi, sifatnya cuma imbauan.", a_edaran),
    Adegan("wajib", "Baru tahun enam satu, hadiah lebaran jadi wajib. Syaratnya, sudah kerja minimal tiga bulan.",
           a_wajib),
    Adegan("nama", "Terus, nama THR? Baru resmi tahun sembilan belas sembilan empat. Tunjangan hari raya keagamaan. "
                   "Berlaku buat semua agama. Makanya, ada THR Natal.", a_nama, transisi=False),
    Adegan("sekarang", "Sekarang, kerja sebulan aja sudah berhak. Wajib cair, paling lambat tujuh hari sebelum hari "
                       "raya.", a_sekarang),
    Adegan("penutup", "Jadi, THR yang kamu terima itu bukan hadiah dari langit. Itu hasil protes panjang para buruh. "
                      "Follow Ngomongin Sejarah buat cerita berikutnya!", a_penutup),
]
