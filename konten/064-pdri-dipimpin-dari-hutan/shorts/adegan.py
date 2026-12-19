"""Shorts ±88 detik: PDRI 1948–1949 — Republik yang dipimpin dari hutan Sumatra.

Tren pemicu: 19 Desember 2026 = Hari Bela Negara ke-78.
Ilustrasi: peta Sumatra–Jawa, peta Sumatra Barat, hutan malam bersiluet, pemancar radio, amplop telegram.
Tidak menampilkan wajah tokoh: hanya kartu nama, titik, dan benda.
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

NAMA_FILE = "pdri-dipimpin-dari-hutan-shorts"
SUARA = "id-ID-ArdiNeural"
KECEPATAN = "+15%"
NADA = "-2Hz"
JUDUL = "PDRI 1948"

MASKOT = Path(__file__).resolve().parents[3] / "branding" / "maskot.png"
KREM = (250, 238, 205)
COKLAT = (120, 80, 45)
BIRU = (30, 70, 130)
HIJAU_TUA = (30, 110, 60)
MERAH_CAP = (200, 30, 25)
MERAH_TUA = (170, 30, 20)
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

print("  menyiapkan peta Sumatra–Jawa...")
NUS = Peta(92, 116, -18, 8, 100, [], [(-0.4, 100.4, 0.9), (-2.5, 102, 0.8), (3, 98, 0.7), (-7.5, 110.4, 0.5),
                                     (-7.0, 107.6, 0.6), (-7.9, 112.9, 0.5)], seed=64, darat=pd.SEMUA)

PANTAI_BARAT = [(1.4, 98.75), (0.9, 98.95), (0.55, 99.1), (0.2, 99.35), (-0.1, 99.65), (-0.35, 99.9), (-0.63, 100.12),
                (-0.95, 100.35), (-1.2, 100.42), (-1.35, 100.57), (-1.7, 100.8), (-2.05, 100.95), (-2.4, 101.15)]
DARAT_DEKAT = PANTAI_BARAT + [(-2.4, 102.4), (1.4, 102.4)]
GUNUNG_DEKAT = [(-0.38, 100.47, 0.09), (-0.39, 100.33, 0.08), (-0.48, 100.38, 0.06), (-0.31, 100.66, 0.06),
                (0.08, 99.98, 0.09), (-1.7, 101.26, 0.12), (-0.9, 100.75, 0.2), (0.0, 100.3, 0.25),
                (-1.2, 101.0, 0.2), (-0.6, 101.3, 0.15)]
print("  menyiapkan peta Sumatra Barat...")
DEKAT = Peta(98.8, 102.2, -2.2, 1.2, 650, [], GUNUNG_DEKAT, seed=65, darat=[DARAT_DEKAT])

YOGYA = (-7.8, 110.36)
BUKITTINGGI = (-0.305, 100.37)
HALABAN = (-0.36, 100.72)
BIDAR_ALAM = (-1.42, 101.33)
# rute kira-kira (ilustratif): Halaban -> Bangkinang -> Taluk Kuantan -> Kiliran Jao -> Bidar Alam
RUTE = [HALABAN, (0.0, 100.85), (0.33, 101.03), (-0.1, 101.35), (-0.53, 101.57), (-0.87, 101.33), (-1.2, 101.2),
        BIDAR_ALAM]
SEMUA_LEBAR = (-4.2, 105.0, 0.8)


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

def pohon(d, x, y, s, warna):
    """Siluet pohon rimba. (x, y) = pangkal batang."""
    d.rectangle((x - 9 * s, y - 130 * s, x + 9 * s, y), fill=warna)
    for dx, dy, r in ((0, -210, 95), (-70, -150, 70), (70, -160, 75), (-30, -260, 60), (40, -270, 55)):
        d.ellipse((x + (dx - r) * s, y + (dy - r * 0.85) * s, x + (dx + r) * s, y + (dy + r * 0.85) * s), fill=warna)


def rimba(t=0.0, bulan=True):
    """Latar hutan malam: langit, bulan, tiga lapis pohon, tanah."""
    if "rimba" not in _CACHE:
        img = gradien((34, 92, 104), (14, 44, 48), sampai=1250)
        d = ImageDraw.Draw(img, "RGBA")
        rng = random.Random(64)
        for i in range(70):
            x, y = rng.uniform(0, W), rng.uniform(380, 900)
            r = rng.uniform(1.5, 3.5)
            d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 250, 220, rng.randint(90, 200)))
        lapis = [((22, 66, 60, 255), 1060, 1.5, 9), ((12, 42, 38, 255), 1160, 1.9, 7), ((5, 20, 18, 255), 1290, 2.4, 6)]
        for warna, dasar, s, n in lapis:
            for i in range(n):
                x = -40 + i * (W + 80) / (n - 1) + rng.uniform(-40, 40)
                if 380 < x < 700 and dasar > 1100:
                    continue  # celah di tengah buat pemancar
                pohon(d, x, dasar + rng.uniform(-20, 20), s * rng.uniform(0.85, 1.15), warna)
            d.rectangle((0, dasar - 10, W, H), fill=warna)
        _CACHE["rimba"] = img
    img = _CACHE["rimba"].copy()
    if bulan:
        se.glow(img, 830, 520, 230, (255, 245, 200), 0.9)
        d = ImageDraw.Draw(img, "RGBA")
        d.ellipse((770, 460, 890, 580), fill=(255, 248, 215, 255))
    return img


def pemancar(img, x, dasar, tinggi, t, a=1.0, gelombang=True, bendera=True):
    """Tiang pemancar radio + kotak radio + gelombang siaran + bendera merah putih."""
    if a <= 0.01:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    baja = (225, 215, 190, 255)
    px_, py_ = x, dasar - tinggi
    lb = tinggi * 0.16
    d.line((x - lb, dasar, px_, py_), fill=baja, width=8)
    d.line((x + lb, dasar, px_, py_), fill=baja, width=8)
    n = 7
    for i in range(n):
        k0, k1 = i / n, (i + 1) / n
        y0, y1 = dasar - tinggi * k0, dasar - tinggi * k1
        w0, w1 = lb * (1 - k0), lb * (1 - k1)
        d.line((x - w0, y0, x + w1, y1), fill=baja, width=4)
        d.line((x + w0, y0, x - w1, y1), fill=baja, width=4)
    d.ellipse((px_ - 14, py_ - 14, px_ + 14, py_ + 14), fill=(255, 80, 60, 255), outline=(255, 240, 200, 255), width=3)
    # kotak radio
    rx, ry = x + lb + 40, dasar - 50
    d.rounded_rectangle((rx, ry - 70, rx + 190, ry + 50), 12, fill=(120, 80, 45, 255), outline=(50, 30, 15, 255), width=5)
    d.ellipse((rx + 16, ry - 50, rx + 86, ry + 20), fill=(60, 40, 25, 255))
    d.rectangle((rx + 102, ry - 46, rx + 172, ry - 16), fill=(250, 225, 150, 255))
    d.line((x + lb * 0.5, dasar - 20, rx, ry), fill=(30, 20, 14, 255), width=5)
    if bendera:
        bx, by = x - lb - 150, dasar
        d.line((bx, by, bx, by - 300), fill=(90, 62, 36, 255), width=9)
        kib = math.sin(t * 3) * 8
        d.polygon([(bx, by - 300), (bx + 150, by - 292 + kib), (bx + 150, by - 247 + kib), (bx, by - 255)],
                  fill=(215, 40, 34, 255))
        d.polygon([(bx, by - 255), (bx + 150, by - 247 + kib), (bx + 150, by - 202 + kib), (bx, by - 210)],
                  fill=(250, 246, 235, 255))
    if gelombang:
        for i in range(4):
            f = (t * 0.8 + i / 4) % 1
            r = 40 + f * 330
            aa = int(255 * (1 - f))
            d.arc((px_ - r, py_ - r, px_ + r, py_ + r), 200, 340, fill=(255, 220, 120, aa), width=8)
    se.tempel(img, lap, a)


def amplop(img, cx, cy, s=1.0, alpha=1.0, goyang=0.0, label="TELEGRAM"):
    if alpha <= 0.01 or s <= 0.01:
        return
    lw, lh = int(520 * s), int(330 * s)
    lap = Image.new("RGBA", (lw + 120, lh + 120), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    ox, oy = 60, 60
    d.rounded_rectangle((ox + 8, oy + 12, ox + lw + 8, oy + lh + 12), 16, fill=(0, 0, 0, 110))
    d.rounded_rectangle((ox, oy, ox + lw, oy + lh), 16, fill=KREM + (255,), outline=COKLAT + (255,),
                        width=max(3, int(7 * s)))
    d.polygon([(ox, oy + 5), (ox + lw, oy + 5), (ox + lw / 2, oy + lh * 0.55)], fill=(238, 220, 178, 255),
              outline=COKLAT + (255,))
    d.ellipse((ox + lw / 2 - 34 * s, oy + lh * 0.55 - 34 * s, ox + lw / 2 + 34 * s, oy + lh * 0.55 + 34 * s),
              fill=MERAH_TUA + (255,))
    if label:
        d.text((ox + lw / 2, oy + lh * 0.83), label, font=se.font("caption", int(52 * s) + 1), fill=MERAH_TUA + (255,),
               anchor="mm")
    if goyang:
        lap = lap.rotate(goyang, resample=Image.BICUBIC)
    se.tempel(img, lap, alpha, (int(cx - lap.width / 2), int(cy - lap.height / 2)))


def ledakan(img, x, y, t, kuat=1.0, n=5, sebar=90):
    rng = random.Random(3)
    for i in range(n):
        f = (t * 1.3 + i / n) % 1
        ex, ey = x + rng.uniform(-sebar, sebar), y + rng.uniform(-sebar, sebar)
        se.glow(img, ex, ey, 60 + f * 130, (255, 120, 40), kuat * (1 - f) * 2.2)
    d = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(3)
    for i in range(n):
        f = (t * 1.3 + i / n) % 1
        ex, ey = x + rng.uniform(-sebar, sebar), y + rng.uniform(-sebar, sebar)
        r = 10 + f * 34
        d.ellipse((ex - r, ey - r, ex + r, ey + r), fill=(255, 235, 150, int(230 * (1 - f) * kuat)))


# ------------------------------------------------------------------ adegan

def a_hook(c):
    img = rimba(c.t)
    se.glow(img, 540, 780, 420, (255, 200, 110), 0.55 + 0.1 * math.sin(c.t * 5))
    pemancar(img, 540, 1250, 560, c.t)
    d = ImageDraw.Draw(img, "RGBA")
    s = 0.88 + 0.12 * back_out(c.t / 0.3)
    besar(d, (540, 400), "RI DIPIMPIN", int(128 * s), PUTIH, stroke=11)
    besar(d, (540, 545), "DARI HUTAN", int(150 * s), KUNING, stroke=13)
    a = c.p(0.2, 0.26) * (1 - c.p(0.44, 0.5))
    se.kartu(img, 540, 1310, "Hari ini: Hari Bela Negara", "19 Desember 2026", MERAH, alpha=a, tiang=False,
             skala=1.35 * skl(c, 0.2))
    b = c.p(0.46, 0.52) * (1 - c.p(0.68, 0.73))
    if b > 0:
        cap(img, 540, 1040, "KENAPA 19 DESEMBER?", b, skl(c, 0.46), sudut=-6, uk=70, warna=BIRU)
    e = c.p(0.72, 0.78)
    if e > 0:
        se.tint(img, (4, 10, 10), 0.5 * e)
        amplop(img, 540, 1010, 0.95 * skl(c, 0.72), e, goyang=math.sin(c.t * 3) * 3)
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 740), "satu telegram yang…", 62, PUTIH, alpha=e, stroke=8)
        cap(img, 540, 1250, "NGGAK PERNAH SAMPAI", c.p(0.84, 0.9), skl(c, 0.84), sudut=-5, uk=64)
    return img


def a_agresi(c):
    kamera = se.kamera_antara(cam(NUS, *SEMUA_LEBAR), cam(NUS, -6.6, 109.6, 2.0), c.p(0.0, 0.3))
    img = se.render_peta(NUS, kamera)
    se.tint(img, (60, 8, 4), 0.22 + 0.08 * math.sin(c.t * 7))
    x, y = kamera.layar(*NUS.px(*YOGYA))
    ledakan(img, x, y, c.t, clamp(c.t / 0.4))
    x, y = titik(img, kamera, NUS, YOGYA)
    d = ImageDraw.Draw(img, "RGBA")
    s0 = back_out(c.t / 0.3)
    besar(d, (540, 420), "19 DESEMBER 1948", int(104 * s0) + 1, KUNING, stroke=11)
    se.kartu(img, clamp(x, 300, 780), y - 40, "Yogyakarta", "ibu kota RI waktu itu", MERAH,
             alpha=c.p(0.22, 0.3) * (1 - c.p(0.6, 0.66)), skala=1.5)
    besar(d, (540, 540), "BELANDA MENYERANG", int(72 * skl(c, 0.2)) + 1, PUTIH, alpha=c.p(0.2, 0.26))
    b = c.p(0.66, 0.72)
    if b > 0:
        se.tint(img, (12, 6, 4), 0.3 * b)
        ledakan(img, x, y, c.t, 1.0)
        for i, nm in enumerate(("Sukarno", "Hatta")):
            se.kartu(img, 300 + i * 480, 820, nm, "Presiden" if i == 0 else "Wakil Presiden", BIRU, alpha=b,
                     tiang=False, skala=1.6 * skl(c, 0.66 + i * 0.04), lebar=250)
        cap(img, 540, 1090, "DITANGKAP", c.p(0.8, 0.85), 1.1 * skl(c, 0.8), sudut=-8, uk=120)
    hdr(img, "Agresi Militer II")
    return img


def a_bubar(c):
    img = gradien((50, 14, 14), (14, 8, 10), sampai=1500)
    se.glow(img, 540, 900, 520, (255, 120, 70), 0.5 + 0.1 * math.sin(c.t * 6))
    d = ImageDraw.Draw(img, "RGBA")
    # radio besar
    d.rounded_rectangle((300, 800, 780, 1100), 30, fill=(120, 80, 45, 255), outline=(50, 30, 15, 255), width=8)
    d.ellipse((340, 840, 560, 1060), fill=(60, 40, 25, 255))
    for r in (40, 75, 105):
        d.ellipse((450 - r, 950 - r, 450 + r, 950 + r), outline=(110, 80, 55, 255), width=5)
    d.rectangle((600, 850, 740, 920), fill=(250, 225, 150, 255))
    d.line((640 + 50 * math.sin(c.t * 2), 850, 640 + 50 * math.sin(c.t * 2), 920), fill=MERAH_CAP + (255,), width=5)
    for i in range(2):
        d.ellipse((610 + i * 80, 980, 660 + i * 80, 1030), fill=(50, 30, 15, 255))
    for i in range(4):
        f = (c.t * 0.9 + i / 4) % 1
        r = 60 + f * 300
        d.arc((540 - r, 800 - r, 540 + r, 800 + r), 205, 335, fill=(255, 220, 120, int(255 * (1 - f))), width=9)
    s0 = back_out(c.t / 0.3)
    besar(d, (540, 430), "RADIO BELANDA:", int(88 * s0) + 1, PUTIH)
    cap(img, 540, 1200, "“REPUBLIK SUDAH BUBAR”", c.p(0.3, 0.38), skl(c, 0.3), sudut=-5, uk=62)
    hdr(img, "Kata Belanda")
    return img


def a_telegram(c):
    kamera = se.Kamera(*cam(NUS, *SEMUA_LEBAR))
    img = se.render_peta(NUS, kamera)
    se.tint(img, (12, 8, 4), 0.18)
    a_, b_ = kamera.layar(*NUS.px(*YOGYA)), kamera.layar(*NUS.px(*BUKITTINGGI))
    jalur = [a_, (lerp(a_[0], b_[0], 0.5), min(a_[1], b_[1]) - 60), b_]
    jalur = se.halus(jalur, 3)
    p = c.p(0.12, 0.5)
    d = ImageDraw.Draw(img, "RGBA")
    se.garis_putus(d, jalur, p, MERAH_TUA, tebal=9, putus=22, celah=14)
    titik(img, kamera, NUS, YOGYA)
    titik(img, kamera, NUS, BUKITTINGGI, HIJAU_TUA, denyut=c.p(0.45, 0.55))
    if 0 < p < 1:
        (ex, ey), _ = se.titik_di_jalur(jalur, p)
        amplop(img, ex, ey - 50, 0.3, 1.0, label="")
    se.kartu(img, 800, a_[1] - 30, "Yogyakarta", "", MERAH, skala=1.4, alpha=1 - c.p(0.44, 0.5))
    se.kartu(img, 420, b_[1] + 10, "Bukittinggi", "Sumatra Barat", HIJAU_TUA, alpha=c.p(0.2, 0.28), skala=1.4,
             tiang=False)
    d = ImageDraw.Draw(img, "RGBA")
    s0 = back_out(c.t / 0.3)
    besar(d, (540, 430), "TELEGRAM", int(120 * s0) + 1, KUNING, stroke=11)
    b = c.p(0.46, 0.54)
    if b > 0:
        se.panel(img, (90, 880, 990, 1300), alpha=b)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 950), "Mandat untuk:", 44, (90, 70, 50), alpha=b)
        se.teks(d, (540, 1030), "Syafruddin Prawiranegara", 64, TINTA, nama_font="judul", alpha=b)
        se.teks(d, (540, 1105), "Menteri Kemakmuran", 42, BIRU, nama_font="caption", alpha=b)
        se.teks(d, (540, 1215), "BENTUK PEMERINTAHAN DARURAT", int(50 * skl(c, 0.78)) + 1, MERAH_TUA,
                nama_font="caption", alpha=c.p(0.78, 0.84))
    hdr(img, "Sebelum ditangkap")
    return img


def a_halaban(c):
    kamera = se.kamera_antara(cam(DEKAT, -0.5, 100.5, 0.95), cam(DEKAT, -0.2, 100.62, 1.9), c.p(0.0, 0.35))
    img = se.render_peta(DEKAT, kamera)
    se.tint(img, (12, 8, 4), 0.15)
    xb, yb = titik(img, kamera, DEKAT, BUKITTINGGI, HIJAU_TUA)
    xh, yh = titik(img, kamera, DEKAT, HALABAN, MERAH, denyut=0.8 + 0.3 * math.sin(c.t * 6))
    d = ImageDraw.Draw(img, "RGBA")
    se.garis_putus(d, [(xb, yb), (xh, yh)], c.p(0.1, 0.34), MERAH_TUA, tebal=8)
    se.kartu(img, clamp(xb - 40, 200, 880), yb - 30, "Bukittinggi", "", HIJAU_TUA, skala=1.3,
             alpha=1 - c.p(0.5, 0.56))
    se.kartu(img, clamp(xh + 60, 250, 830), yh + 130, "Halaban", "kebun teh, dekat Payakumbuh", MERAH,
             alpha=c.p(0.3, 0.38) * (1 - c.p(0.5, 0.56)), tiang=False, skala=1.45)
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 430), "NAH, INI GILANYA…", int(84 * back_out(c.t / 0.3)) + 1, PUTIH, alpha=1 - c.p(0.16, 0.2))
    besar(d, (540, 430), "22 DESEMBER 1948", int(100 * skl(c, 0.2)) + 1, KUNING, alpha=c.p(0.2, 0.26), stroke=11)
    b = c.p(0.54, 0.62)
    if b > 0:
        se.tint(img, (12, 8, 4), 0.35 * b)
        se.panel(img, (90, 620, 990, 1240), alpha=b)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 760), "PDRI", int(210 * skl(c, 0.56)) + 1, MERAH_TUA, nama_font="caption", alpha=b)
        se.teks(d, (540, 910), "Pemerintah Darurat", 60, TINTA, nama_font="judul", alpha=c.p(0.62, 0.68))
        se.teks(d, (540, 985), "Republik Indonesia", 60, TINTA, nama_font="judul", alpha=c.p(0.62, 0.68))
        d.line((200, 1050, 880, 1050), fill=(120, 90, 50, int(255 * c.p(0.8, 0.86))), width=3)
        se.teks(d, (540, 1110), "Ketua: Syafruddin Prawiranegara", 46, BIRU, nama_font="caption",
                alpha=c.p(0.8, 0.86))
        se.teks(d, (540, 1180), "tiga hari setelah Yogyakarta diserang", 34, (90, 70, 50), alpha=c.p(0.84, 0.9))
    hdr(img, "Berdiri di kebun teh")
    return img


def a_rimba(c):
    kamera = se.kamera_antara(cam(DEKAT, -0.3, 101.0, 1.0), cam(DEKAT, -0.75, 101.15, 1.0), c.p(0.0, 0.75))
    img = se.render_peta(DEKAT, kamera)
    se.tint(img, (10, 40, 20), 0.3)
    jalur = se.halus([kamera.layar(*DEKAT.px(*ll)) for ll in RUTE], 3)
    p = c.p(0.04, 0.72)
    d = ImageDraw.Draw(img, "RGBA")
    # pepohonan kecil di peta
    rng = random.Random(9)
    for i in range(70):
        ll = (rng.uniform(-1.9, 0.9), rng.uniform(100.5, 102.1))
        x, y = kamera.layar(*DEKAT.px(*ll))
        if 360 < y < 1380:
            r = rng.uniform(12, 20)
            d.polygon([(x, y - r * 2), (x - r, y), (x + r, y)], fill=(30, 84, 48, 215))
    se.garis_putus(d, jalur, p, MERAH_TUA, tebal=9, putus=22, celah=14)
    (ex, ey), _ = se.titik_di_jalur(jalur, p)
    for i in range(7):
        f = clamp(p - 0.012 * (i + 1))
        (qx, qy), _ = se.titik_di_jalur(jalur, f)
        se.prajurit(d, qx + math.sin(c.t * 5 + i) * 3, qy, MERAH if i % 2 else PUTIH, 1.5)
    # radio digotong di depan
    d.rounded_rectangle((ex - 34, ey - 26, ex + 34, ey + 26), 8, fill=(120, 80, 45, 255), outline=(40, 25, 12, 255),
                        width=4)
    d.line((ex + 20, ey - 26, ex + 44, ey - 80), fill=(40, 25, 12, 255), width=5)
    for i in range(3):
        f = (c.t * 1.1 + i / 3) % 1
        r = 30 + f * 110
        d.arc((ex + 44 - r, ey - 80 - r, ex + 44 + r, ey - 80 + r), 200, 340,
              fill=(255, 225, 120, int(255 * (1 - f) * c.p(0.3, 0.4))), width=6)
    xh, yh = titik(img, kamera, DEKAT, HALABAN, MERAH, r=11)
    se.kartu(img, clamp(xh - 120, 180, 900), yh - 20, "Halaban", "", MERAH, alpha=1 - c.p(0.3, 0.4), skala=1.1)
    xa, ya = kamera.layar(*DEKAT.px(*BIDAR_ALAM))
    if c.p(0.7, 0.78) > 0:
        titik(img, kamera, DEKAT, BIDAR_ALAM, HIJAU_TUA, r=13)
        se.kartu(img, clamp(xa - 190, 220, 860), ya + 10, "Bidar Alam", "salah satu pusat PDRI", HIJAU_TUA,
                 alpha=c.p(0.7, 0.78), tiang=False, skala=1.3)
    d = ImageDraw.Draw(img, "RGBA")
    s0 = back_out(c.t / 0.3)
    besar(d, (540, 430), "PINDAH-PINDAH", int(112 * s0) + 1, KUNING, alpha=1 - c.p(0.36, 0.42), stroke=11)
    besar(d, (540, 430), "SAMBIL GOTONG RADIO", int(82 * skl(c, 0.42)) + 1, PUTIH,
          alpha=c.p(0.42, 0.48) * (1 - c.p(0.7, 0.75)))
    besar(d, (540, 430), "“REPUBLIK MASIH ADA”", int(80 * skl(c, 0.76)) + 1, KUNING, alpha=c.p(0.76, 0.82),
          stroke=10)
    kecil(d, (540, 1330), "rute di peta: kira-kira", 30, 0.85)
    hdr(img, "Masuk hutan")
    return img


def a_ejekan(c):
    img = rimba(c.t)
    pemancar(img, 540, 1250, 420, c.t, bendera=True)
    se.tint(img, (4, 10, 10), 0.3)
    d = ImageDraw.Draw(img, "RGBA")
    s0 = back_out(c.t / 0.3)
    a1 = 1 - c.p(0.46, 0.52)
    besar(d, (540, 420), "DIEJEK BELANDA", int(104 * s0) + 1, PUTIH, alpha=a1)
    if a1 > 0:
        se.panel(img, (110, 560, 970, 1010), alpha=c.p(0.1, 0.18) * a1)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 620), "PDRI itu…", 46, (90, 70, 50), alpha=c.p(0.1, 0.18) * a1)
        baris = [("P", "emerintah"), ("D", "alam"), ("R", "imba"), ("I", "ndonesia")]
        for i, (h1, sisa) in enumerate(baris):
            aa = c.p(0.16 + i * 0.05, 0.22 + i * 0.05) * a1
            y = 705 + i * 80
            se.teks(d, (330, y), h1, 80, MERAH_TUA, nama_font="caption", anchor="mm", alpha=aa)
            se.teks(d, (375, y), sisa, 62, TINTA, nama_font="judul", anchor="lm", alpha=aa)
    b = c.p(0.5, 0.58)
    if b > 0:
        besar(d, (540, 420), "JAWABAN SYAFRUDDIN", int(84 * skl(c, 0.5)) + 1, KUNING, alpha=b)
        se.panel(img, (90, 580, 990, 1010), alpha=b)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 670), "Biar di rimba,", 60, TINTA, nama_font="judul", alpha=b)
        se.teks(d, (540, 765), "kami masih di wilayah RI", 60, TINTA, nama_font="judul", alpha=c.p(0.6, 0.66))
        se.teks(d, (540, 900), "JADI KAMI YANG SAH", int(72 * skl(c, 0.8)) + 1, MERAH_TUA, nama_font="caption",
                alpha=c.p(0.8, 0.86))
        se.teks(d, (540, 975), "(diringkas dari jawabannya)", 28, (90, 70, 50), alpha=c.p(0.8, 0.86))
    hdr(img, "“Pemerintah rimba”")
    return img


def a_payoff(c):
    img = gradien((16, 34, 60), (8, 12, 22), sampai=1500)
    se.glow(img, 540, 900, 560, (255, 200, 110), 0.55)
    d = ImageDraw.Draw(img, "RGBA")
    s0 = back_out(c.t / 0.3)
    besar(d, (540, 430), "TELEGRAM TADI?", int(108 * s0) + 1, PUTIH, alpha=1 - c.p(0.5, 0.56))
    # jalur putus: Yogya -> X -> Bukittinggi
    y = 1210
    ja = 1 - c.p(0.86, 0.9)
    d.ellipse((150, y - 16, 182, y + 16), fill=MERAH + (int(255 * ja),), outline=PUTIH + (int(255 * ja),), width=4)
    d.ellipse((898, y - 16, 930, y + 16), fill=HIJAU_TUA + (int(255 * ja),), outline=PUTIH + (int(255 * ja),), width=4)
    kecil(d, (166, y + 60), "Yogyakarta", 34, ja)
    kecil(d, (914, y + 60), "Bukittinggi", 34, ja)
    se.garis_putus(d, [(190, y), (520, y)], c.p(0.04, 0.2), (250, 225, 160), tebal=8, panah=False, alpha=ja)
    xk = c.p(0.2, 0.28)
    if xk > 0 and ja > 0:
        for sgn in (1, -1):
            d.line((560 - 44, y - 44 * sgn, 560 - 44 + 88 * xk, y - 44 * sgn + 88 * xk * sgn),
                   fill=MERAH_CAP + (int(255 * ja),), width=16)
    amplop(img, 540, 860, 0.95, 1 - c.p(0.5, 0.56), goyang=math.sin(c.t * 3) * 3)
    cap(img, 540, 900, "NGGAK PERNAH SAMPAI", c.p(0.2, 0.26) * (1 - c.p(0.5, 0.56)), skl(c, 0.2), sudut=-8, uk=72)
    b = c.p(0.52, 0.6)
    if b > 0:
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 430), "BARU TAHU…", int(100 * skl(c, 0.52)) + 1, PUTIH, alpha=b * (1 - c.p(0.8, 0.84)))
        se.kartu(img, 540, 760, "berbulan-bulan kemudian", "", BIRU, alpha=b * (1 - c.p(0.84, 0.88)), tiang=False,
                 skala=1.7 * skl(c, 0.54))
    e = c.p(0.82, 0.88)
    if e > 0:
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 620), "ATAS", int(120 * skl(c, 0.82)) + 1, PUTIH, alpha=e)
        besar(d, (540, 800), "INISIATIF", int(170 * skl(c, 0.84)) + 1, KUNING, alpha=e, stroke=13)
        besar(d, (540, 980), "SENDIRI", int(170 * skl(c, 0.86)) + 1, KUNING, alpha=e, stroke=13)
    hdr(img, "Jawabannya")
    return img


def a_akhir(c):
    kamera = se.Kamera(*cam(NUS, *SEMUA_LEBAR))
    img = se.render_peta(NUS, kamera)
    se.tint(img, (12, 8, 4), 0.18)
    a_, b_ = kamera.layar(*NUS.px(*BIDAR_ALAM)), kamera.layar(*NUS.px(*YOGYA))
    jalur = se.halus([a_, (lerp(a_[0], b_[0], 0.5), min(a_[1], b_[1]) - 40), b_], 3)
    d = ImageDraw.Draw(img, "RGBA")
    se.garis_putus(d, jalur, c.p(0.3, 0.7), HIJAU_TUA, tebal=10, putus=22, celah=14)
    titik(img, kamera, NUS, BIDAR_ALAM, HIJAU_TUA)
    titik(img, kamera, NUS, YOGYA, MERAH, denyut=c.p(0.66, 0.74))
    se.kartu(img, 470, a_[1] + 10, "PDRI", "Sumatra", HIJAU_TUA, skala=1.4, tiang=False)
    se.kartu(img, 800, b_[1] - 30, "Yogyakarta", "", MERAH, skala=1.4)
    d = ImageDraw.Draw(img, "RGBA")
    s0 = back_out(c.t / 0.3)
    besar(d, (540, 430), "± 7 BULAN", int(130 * s0) + 1, KUNING, alpha=1 - c.p(0.22, 0.27), stroke=11)
    besar(d, (540, 430), "13 JULI 1949", int(120 * skl(c, 0.27)) + 1, KUNING, alpha=c.p(0.27, 0.33), stroke=11)
    se.kartu(img, 540, 1290, "Mandat dikembalikan", "Syafruddin → Presiden Sukarno", BIRU, alpha=c.p(0.6, 0.68),
             tiang=False, skala=1.6 * skl(c, 0.6))
    hdr(img, "Tugas selesai")
    return img


_MASKOT = None


def maskot():
    global _MASKOT
    if _MASKOT is None and MASKOT.exists():
        m = Image.open(MASKOT).convert("RGBA").crop((140, 90, 940, 870))
        _MASKOT = m.resize((380, int(380 * m.height / m.width)), Image.LANCZOS)
    return _MASKOT


def a_penutup(c):
    img = rimba(c.t)
    se.glow(img, 540, 800, 420, (255, 200, 110), 0.5)
    pemancar(img, 540, 1250, 430, c.t)
    d = ImageDraw.Draw(img, "RGBA")
    a = (1 - c.p(0.6, 0.66))
    besar(d, (540, 410), "19 DESEMBER", int(104 * back_out(c.t / 0.3)) + 1, KUNING, alpha=a, stroke=11)
    besar(d, (540, 520), "= HARI BELA NEGARA", 70, PUTIH, alpha=c.p(0.08, 0.14) * a)
    pa = c.p(0.26, 0.34) * a
    if pa > 0:
        se.panel(img, (90, 600, 990, 860), alpha=pa)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 680), "Republik ini pernah bertahan", 54, TINTA, nama_font="judul", alpha=pa)
        se.teks(d, (540, 780), "dari hutan & sebuah radio", 58, MERAH_TUA, nama_font="caption",
                alpha=c.p(0.4, 0.48) * a)
    b = c.p(0.66, 0.74)
    if b > 0:
        se.tint(img, (4, 10, 10), 0.5 * b)
        m = maskot()
        if m is not None:
            loncat = abs(math.sin(c.t * 5)) * 18
            se.tempel(img, m, b, (540 - m.width // 2, int(520 - loncat)))
        lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lap)
        sk = back_out((c.t / c.d - 0.66) / 0.1)
        w2 = 380 * sk
        dl.rounded_rectangle((540 - w2, 920, 540 + w2, 1050), 40, fill=(200, 52, 44, 245))
        dl.text((540, 985), "NGOMONGIN SEJARAH", font=se.font("caption", int(56 * sk) + 1), fill=PUTIH, anchor="mm")
        dl.text((540, 1120), "Follow buat cerita berikutnya", font=se.font("ui", 46), fill=PUTIH, anchor="mm",
                stroke_width=4, stroke_fill=(0, 0, 0))
        se.tempel(img, lap, b)
    return img


ADEGAN = [
    Adegan("hook", "Indonesia pernah dipimpin dari hutan. Hari ini, Hari Bela Negara. Tapi kenapa tanggalnya sembilan "
                   "belas Desember? Jawabannya, ada di satu telegram, yang nggak pernah sampai.", a_hook,
           transisi=False),
    Adegan("agresi", "Sembilan belas Desember, empat delapan. Belanda nyerang Yogyakarta, ibu kota kita waktu itu. "
                     "Sukarno dan Hatta, ditangkap.", a_agresi),
    Adegan("bubar", "Radio Belanda langsung nyiarin, Republik Indonesia sudah bubar.", a_bubar),
    Adegan("telegram", "Padahal sebelum ditangkap, Sukarno dan Hatta sempat ngirim telegram ke Bukittinggi. Isinya, "
                       "mandat buat Menteri Kemakmuran, Syafruddin Prawiranegara. Bentuk pemerintahan darurat.",
           a_telegram),
    Adegan("halaban", "Nah, ini bagian gilanya. Tiga hari kemudian, di kebun teh Halaban, pemerintahan darurat itu "
                      "beneran berdiri. Namanya, PDRI. Syafruddin jadi ketuanya.", a_halaban, transisi=False),
    Adegan("rimba", "Mereka pindah-pindah, dari desa ke desa, masuk hutan, sambil ngegotong radio. Biar dunia tahu, "
                    "Republik masih ada.", a_rimba),
    Adegan("ejekan", "Radio Belanda ngejek. PDRI itu, Pemerintah Dalam Rimba Indonesia. Jawaban Syafruddin? Biar di "
                     "rimba, kami masih di wilayah sendiri. Jadi kami yang sah.", a_ejekan),
    Adegan("payoff", "Terus, telegram mandat tadi? Ternyata, nggak pernah sampai ke tangan Syafruddin. Dia baru tahu, "
                     "berbulan-bulan kemudian. Jadi, dia bergerak atas inisiatif sendiri.", a_payoff, transisi=False),
    Adegan("akhir", "Sekitar tujuh bulan kemudian, tiga belas Juli empat sembilan, Syafruddin ngembaliin mandat ke "
                    "Sukarno.", a_akhir),
    Adegan("penutup", "Makanya, sembilan belas Desember jadi Hari Bela Negara. Republik ini pernah bertahan, cuma dari "
                      "hutan dan sebuah radio. Follow Ngomongin Sejarah buat cerita berikutnya!", a_penutup),
]
