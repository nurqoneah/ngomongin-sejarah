"""Shorts ±88 detik: Rarud Batur 1926 — letusan Gunung Batur yang memindahkan satu desa & puranya.

Peta ilustrasi kaldera Batur (Kintamani, Bali): danau, kerucut gunung, desa lama di kaki gunung,
aliran lava, rute pengungsian, desa & pura baru di bibir kaldera.
Peta disederhanakan; posisi desa lama & rute bersifat ilustratif.
Waktu animasi di dalam adegan pakai fraksi durasi: ctx.p(0.2, 0.5).
"""

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

import shorts_engine as se
from shorts_engine import MERAH, PUTIH, TINTA, W, H, KUNING, Adegan, Kamera, Peta, back_out, clamp, lerp

NAMA_FILE = "rarud-batur-1926-shorts"
SUARA = "id-ID-ArdiNeural"
KECEPATAN = "+15%"
NADA = "-2Hz"
JUDUL = "RARUD BATUR 1926"

MASKOT = Path(__file__).resolve().parents[3] / "branding" / "maskot.png"
KREM_LABEL = (240, 225, 190)
ORANYE = (240, 120, 30)
BIRU = (30, 70, 130)
COKLAT = (110, 75, 40)

# ------------------------------------------------------------------ peta kaldera Batur (ilustratif)
DANAU = [(-8.226, 115.402), (-8.231, 115.413), (-8.244, 115.421), (-8.261, 115.426), (-8.279, 115.421),
         (-8.292, 115.409), (-8.291, 115.397), (-8.279, 115.391), (-8.266, 115.394), (-8.252, 115.396),
         (-8.238, 115.395)]
PUNCAK = (-8.242, 115.375)
ABANG = (-8.282, 115.443)
PUSAT_KALDERA = (-8.255, 115.383)
RX, RY = 0.057, 0.056          # jari-jari kaldera (derajat bujur, lintang)
DESA_LAMA = (-8.266, 115.361)
PURA_LAMA = (-8.2685, 115.3665)
RETAKAN = [(-8.249, 115.369), (-8.253, 115.365), (-8.257, 115.363)]
LAVA_1917 = [(-8.247, 115.371), (-8.253, 115.369), (-8.259, 115.368), (-8.2655, 115.3672)]
LAVA_1926 = [(-8.255, 115.364), (-8.259, 115.3625), (-8.263, 115.3615), (-8.266, 115.361), (-8.270, 115.362),
             (-8.274, 115.365)]
BAYUNG_GEDE = (-8.205, 115.337)
KALANGANYAR = (-8.262, 115.333)
KINTAMANI = (-8.236, 115.322)
BUKIT_PAYANG = (-8.232, 115.345)
RUTE_UNGSI = [DESA_LAMA, (-8.256, 115.356), (-8.240, 115.349), (-8.222, 115.343), (-8.207, 115.339), BAYUNG_GEDE]
RUTE_BARU = [DESA_LAMA, (-8.266, 115.352), (-8.265, 115.343), KALANGANYAR]
RUTE_TILAS = [DESA_LAMA, (-8.256, 115.356), (-8.240, 115.349), (-8.222, 115.343), BAYUNG_GEDE, (-8.214, 115.346),
              BUKIT_PAYANG, (-8.248, 115.338), KALANGANYAR]

print("  menyiapkan peta kaldera Batur...")
PETA = Peta(115.28, 115.47, -8.33, -8.15, 14000, [DANAU],
            [(PUNCAK[0], PUNCAK[1], 0.016), (ABANG[0], ABANG[1], 0.02), (-8.30, 115.34, 0.02), (-8.20, 115.43, 0.02)],
            seed=57)

RUMAH = [(-8.2640, 115.3585), (-8.2655, 115.3605), (-8.2670, 115.3590), (-8.2635, 115.3625), (-8.2680, 115.3615),
         (-8.2625, 115.3600), (-8.2690, 115.3590), (-8.2650, 115.3640), (-8.2700, 115.3630), (-8.2615, 115.3635)]


# ------------------------------------------------------------------ helper

def cam(lat, lon, zoom):
    x, y = PETA.px(lat, lon)
    return (x, y, zoom)


def peta(kamera, goyang=0.0, seed=0, malam=0.0):
    if goyang > 0:
        rng = random.Random(seed)
        kamera.x += rng.uniform(-1, 1) * goyang / kamera.zoom
        kamera.y += rng.uniform(-1, 1) * goyang / kamera.zoom
    img = se.render_peta(PETA, kamera)
    if malam > 0:
        se.tint(img, (10, 8, 28), 0.55 * malam)
    return img, ImageDraw.Draw(img, "RGBA")


def layar(kamera, ll):
    return kamera.layar(*PETA.px(*ll))


def label(d, xy, isi, uk=40, warna=TINTA, alpha=1.0, font="tangan"):
    se.teks(d, xy, isi, uk, warna, nama_font=font, stroke=5, stroke_warna=KREM_LABEL, alpha=alpha)


def hdr(img, sub="Kintamani, Bali", alpha=1.0):
    se.header(img, JUDUL, sub, alpha)


def tinju(c, a, lama=0.1):
    """Skala 'pop' kartu mulai fraksi a."""
    return back_out((c.t / c.d - a) / lama)


def kaldera(d, kamera, alpha=1.0):
    """Dinding kaldera: garis tebal + arsiran ke dalam."""
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    titik = []
    for i in range(73):
        u = i / 72 * 2 * math.pi
        lat = PUSAT_KALDERA[0] + RY * math.sin(u) * (1 + 0.04 * math.sin(u * 5))
        lon = PUSAT_KALDERA[1] + RX * math.cos(u) * (1 + 0.04 * math.cos(u * 3))
        titik.append(layar(kamera, (lat, lon)))
    cx, cy = layar(kamera, PUSAT_KALDERA)
    for i, (x, y) in enumerate(titik[:-1]):
        if i % 2 == 0:
            vx, vy = cx - x, cy - y
            n = math.hypot(vx, vy) or 1
            d.line((x, y, x + vx / n * 26 * kamera.zoom, y + vy / n * 26 * kamera.zoom), fill=(95, 65, 35, int(a * 0.8)),
                   width=max(2, int(4 * kamera.zoom)))
    d.line(titik, fill=(85, 55, 30, a), width=max(3, int(9 * kamera.zoom)))


def kerucut(img, kamera, t, kuat=0.0, alpha=1.0):
    """Gunung Batur dilihat dari atas: lereng gelap, kawah, bisa membara."""
    x, y = layar(kamera, PUNCAK)
    r = 0.007 * PETA.skala * kamera.zoom
    d = ImageDraw.Draw(img, "RGBA")
    a = int(255 * alpha)
    d.ellipse((x - r, y - r * 0.92, x + r, y + r * 0.92), fill=(92, 76, 64, int(a * 0.85)), outline=(40, 30, 22, a),
              width=max(2, int(5 * kamera.zoom)))
    for i in range(8):
        u = i / 8 * 2 * math.pi
        d.line((x + math.cos(u) * r * 0.28, y + math.sin(u) * r * 0.26, x + math.cos(u) * r * 0.95,
                y + math.sin(u) * r * 0.88), fill=(55, 42, 32, int(a * 0.3)), width=max(2, int(3 * kamera.zoom)))
    rk = r * 0.26
    d.ellipse((x - rk, y - rk * 0.85, x + rk, y + rk * 0.85), fill=(40, 30, 26, a), outline=(25, 18, 14, a), width=3)
    if kuat > 0.01:
        d.ellipse((x - rk * 0.7, y - rk * 0.6, x + rk * 0.7, y + rk * 0.6), fill=(255, 120, 40, int(a * kuat)))
        se.glow(img, x, y, r * 0.9, (255, 120, 40), 1.6 * kuat * (0.85 + 0.15 * math.sin(t * 9)))
    return x, y, r


def asap(img, x, y, t, kuat=1.0, tinggi=600, lebar=1.0, seed=1, warna=(80, 76, 72)):
    if kuat <= 0.01:
        return
    lap = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    rng = random.Random(seed)
    for i in range(46):
        fase = (rng.random() + t * rng.uniform(0.15, 0.3)) % 1.0
        yy = y - fase * tinggi
        xx = x + math.sin(fase * 6 + i) * 30 * lebar + rng.uniform(-40, 40) * lebar * fase
        r = (30 + fase * 140) * lebar * rng.uniform(0.7, 1.2)
        a = int(190 * kuat * (1 - fase * 0.7))
        g = rng.randint(-15, 15)
        c = tuple(int(clamp(v + g, 0, 255)) for v in warna)
        d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=c + (a,))
    img.alpha_composite(lap)


def lontaran(img, x, y, t, kuat=1.0, tinggi=260, seed=3):
    if kuat <= 0.01:
        return
    d = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(seed)
    for i in range(26):
        fase = (rng.random() + t * rng.uniform(0.5, 0.9)) % 1.0
        vx = rng.uniform(-1, 1) * 160
        xx = x + vx * fase
        yy = y - tinggi * (fase * 2 - fase * fase * 1.6) * rng.uniform(0.6, 1.1)
        r = rng.uniform(4, 9)
        d.ellipse((xx - r, yy - r, xx + r, yy + r),
                  fill=(255, int(120 + 100 * (1 - fase)), 40, int(255 * kuat * (1 - fase * 0.6))))


def _jalur(kamera, titik, iterasi=2):
    """Polyline terbuka yang dihaluskan (Chaikin, ujung tetap)."""
    p = [layar(kamera, ll) for ll in titik]
    for _ in range(iterasi):
        baru = [p[0]]
        for (x0, y0), (x1, y1) in zip(p, p[1:]):
            baru += [(0.75 * x0 + 0.25 * x1, 0.75 * y0 + 0.25 * y1), (0.25 * x0 + 0.75 * x1, 0.25 * y0 + 0.75 * y1)]
        baru.append(p[-1])
        p = baru
    return p


def _potong(titik, k):
    """Ambil bagian awal polyline sepanjang fraksi k."""
    if k >= 1:
        return titik
    seg = [math.dist(titik[i], titik[i + 1]) for i in range(len(titik) - 1)]
    total = sum(seg) * k
    hasil = [titik[0]]
    for i, s in enumerate(seg):
        if total >= s:
            hasil.append(titik[i + 1])
            total -= s
        else:
            f = total / s if s else 0
            hasil.append((lerp(titik[i][0], titik[i + 1][0], f), lerp(titik[i][1], titik[i + 1][1], f)))
            break
    return hasil


def lava(img, kamera, titik, k, t, lebar=46, dingin=0.0):
    """Aliran lava yang memanjang (k 0..1). dingin: 0 = membara, 1 = batu hitam."""
    if k <= 0.01:
        return
    p = _potong(_jalur(kamera, titik), k)
    if len(p) < 2:
        return
    lb = max(6, int(lebar * kamera.zoom))
    lap = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    d.line(p, fill=se.lerp_rgb((140, 30, 10), (35, 30, 30), dingin) + (235,), width=lb + 14, joint="curve")
    d.line(p, fill=se.lerp_rgb((255, 110, 25), (55, 48, 46), dingin) + (255,), width=lb, joint="curve")
    if dingin < 0.9:
        d.line(p, fill=(255, 220, 90, int(220 * (1 - dingin) * (0.75 + 0.25 * math.sin(t * 8)))),
               width=max(3, lb // 3), joint="curve")
    img.alpha_composite(lap)
    if dingin < 0.8:
        x, y = p[-1]
        se.glow(img, x, y, lb * 2.2, (255, 120, 40), 1.4 * (1 - dingin))


def rumah(d, x, y, s=1.0, alpha=1.0, bara=0.0):
    """Rumah Bali sederhana: dinding + atap ijuk."""
    if alpha <= 0.01 or s <= 0.01:
        return
    a = int(255 * alpha)
    dinding = se.lerp_rgb((225, 200, 160), (60, 30, 20), bara)
    atap = se.lerp_rgb((95, 70, 45), (230, 90, 30), bara)
    d.rectangle((x - 16 * s, y - 6 * s, x + 16 * s, y + 16 * s), fill=dinding + (a,), outline=(50, 35, 20, a))
    d.polygon([(x - 24 * s, y - 4 * s), (x, y - 26 * s), (x + 24 * s, y - 4 * s)], fill=atap + (a,), outline=(40, 28, 16, a))


def meru(d, x, y, s=1.0, alpha=1.0, tingkat=11, bara=0.0):
    """Meru (bangunan suci bertingkat) — siluet atap bersusun."""
    if alpha <= 0.01 or s <= 0.01:
        return
    a = int(255 * alpha)
    d.rectangle((x - 34 * s, y - 8 * s, x + 34 * s, y + 18 * s), fill=(200, 190, 175, a), outline=(60, 45, 30, a))
    d.rectangle((x - 18 * s, y - 34 * s, x + 18 * s, y - 8 * s), fill=(150, 90, 60, a), outline=(60, 45, 30, a))
    yy = y - 34 * s
    for i in range(tingkat):
        w = (44 - i * 3.2) * s
        h = 9 * s
        warna = se.lerp_rgb((45, 38, 32), (230, 90, 30), bara)
        d.polygon([(x - w, yy), (x - w * 0.62, yy - h), (x + w * 0.62, yy - h), (x + w, yy)], fill=warna + (a,),
                  outline=(20, 15, 10, a))
        yy -= h * 0.95
    d.line((x, yy, x, yy - 14 * s), fill=(220, 180, 60, a), width=max(2, int(4 * s)))


def gerbang(d, x, y, s=1.0, alpha=1.0):
    """Candi bentar (gerbang terbelah)."""
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    for arah in (-1, 1):
        x0 = x + arah * 10 * s
        x1 = x + arah * 40 * s
        d.polygon([(x0, y), (x0, y - 46 * s), (lerp(x0, x1, 0.5), y - 62 * s), (x1, y - 40 * s), (x1, y)],
                  fill=(150, 85, 55, a), outline=(50, 30, 20, a))


def orang(d, x, y, s=1.0, warna=(60, 40, 30), alpha=1.0):
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    d.ellipse((x - 7 * s, y - 7 * s, x + 7 * s, y + 7 * s), fill=tuple(warna) + (a,), outline=(255, 245, 220, a), width=2)


def desa_lama(d, kamera, alpha=1.0, munculkan=1.0, bara=0.0, pura=True):
    n = int(len(RUMAH) * clamp(munculkan) + 0.999)
    s = 0.75 * kamera.zoom / 0.9
    for i, ll in enumerate(RUMAH[:n]):
        x, y = layar(kamera, ll)
        rumah(d, x, y, s, alpha, bara)
    if pura:
        x, y = layar(kamera, PURA_LAMA)
        meru(d, x, y, s * 0.9, alpha, bara=bara)


def bintang_judul(d, baris, warna2=(255, 120, 40), s=1.0):
    """Dua baris teks hook besar."""
    se.teks(d, (540, 520), baris[0], int(108 * s), PUTIH, nama_font="caption", stroke=10, stroke_warna=(0, 0, 0))
    se.teks(d, (540, 660), baris[1], int(118 * s), warna2, nama_font="caption", stroke=11, stroke_warna=(0, 0, 0))


# ------------------------------------------------------------------ adegan

def a_hook(c):
    k = c.t / c.d
    kamera = Kamera(*cam(-8.2485, 115.368, 1.2))
    img, d = peta(kamera, 9 * (0.5 + 0.5 * math.sin(c.t * 9)), int(c.t * 30), malam=1.0)
    kaldera(d, kamera, 0.7)
    lava(img, kamera, LAVA_1926, 0.55 + 0.45 * c.p(0.0, 0.6), c.t, 50)
    d = ImageDraw.Draw(img, "RGBA")
    desa_lama(d, kamera, bara=0.7 + 0.3 * math.sin(c.t * 6))
    x, y, r = kerucut(img, kamera, c.t, kuat=1.0)
    asap(img, x, y - 20, c.t, kuat=0.6, tinggi=300, lebar=0.7, warna=(70, 64, 60))
    lontaran(img, x, y - 20, c.t, 1.0, 220)
    se.glow(img, *layar(kamera, DESA_LAMA), 160, (255, 100, 30), 1.0)
    d = ImageDraw.Draw(img, "RGBA")
    s = 0.86 + 0.14 * back_out(c.t / 0.3)
    bintang_judul(d, ("GUNUNG INI", "USIR SATU DESA"), s=s)
    se.kartu(img, 540, 1320, "Viral: pendaki diusir dari puncak Batur", "Desember 2026", MERAH,
             alpha=c.p(0.22, 0.3) * (1 - c.p(0.66, 0.71)), tiang=False, skala=tinju(c, 0.22))
    a = c.p(0.74, 0.82)
    if a > 0:
        se.teks(d, (540, 1330), "Desanya di mana sekarang?", 66, KUNING, nama_font="caption", stroke=8,
                stroke_warna=(0, 0, 0), alpha=a)
    hdr(img, alpha=c.p(0.85, 0.95))
    return img


CAM_LOK = (cam(-8.245, 115.375, 0.76), cam(-8.258, 115.366, 1.35))


def a_lokasi(c):
    kamera = se.kamera_antara(*CAM_LOK, c.p(0.45, 0.9))
    img, d = peta(kamera)
    kaldera(d, kamera)
    x, y, r = kerucut(img, kamera, c.t)
    d = ImageDraw.Draw(img, "RGBA")
    a1 = 1 - c.p(0.5, 0.62)
    label(d, (x, y - r - 30), "Gunung Batur", 44, TINTA, c.p(0.05, 0.12))
    label(d, layar(kamera, (-8.246, 115.411)), "Danau Batur", 40, (230, 240, 250), c.p(0.12, 0.2) * a1, "tangan")
    label(d, layar(kamera, KINTAMANI), "Kintamani", 38, TINTA, c.p(0.2, 0.28) * a1)
    label(d, layar(kamera, (-8.305, 115.372)), "dinding kaldera", 34, COKLAT, c.p(0.26, 0.34) * a1, "tangan_tipis")
    desa_lama(d, kamera, munculkan=c.p(0.55, 0.8))
    xd, yd = layar(kamera, DESA_LAMA)
    se.kartu(img, xd, yd - 60, "Desa Batur (lama)", "di kaki gunung", COKLAT, alpha=c.p(0.7, 0.78),
             skala=tinju(c, 0.7))
    se.kartu(img, 540, 1320, "Kaldera raksasa · Kintamani, Bali", "", BIRU, alpha=c.p(0.02, 0.1) * (1 - c.p(0.58, 0.64)),
             tiang=False, skala=tinju(c, 0.02))
    hdr(img)
    return img


CAM_DESA = cam(-8.2591, 115.3674, 1.5)


def a_1917(c):
    kamera = Kamera(*CAM_DESA)
    img, d = peta(kamera, 5 * c.p(0.05, 0.15) * (1 - c.p(0.5, 0.6)), int(c.t * 30))
    kaldera(d, kamera, 0.6)
    lava(img, kamera, LAVA_1917, c.p(0.1, 0.62), c.t, 40, dingin=c.p(0.8, 1.0) * 0.5)
    d = ImageDraw.Draw(img, "RGBA")
    desa_lama(d, kamera)
    xp, yp = layar(kamera, PURA_LAMA)
    gerbang(d, xp, yp - 80, 1.1)
    x, y, r = kerucut(img, kamera, c.t, kuat=c.p(0.02, 0.1) * (1 - c.p(0.7, 0.9)))
    asap(img, x, y - 10, c.t, kuat=0.6 * (1 - c.p(0.7, 0.95)), tinggi=420, lebar=0.8)
    d = ImageDraw.Draw(img, "RGBA")
    s = back_out(c.t / 0.35)
    se.teks(d, (800, 1000), "1917", int(150 * s) + 1, (255, 235, 190), nama_font="caption", stroke=10,
            stroke_warna=(0, 0, 0))
    a = c.p(0.62, 0.68)
    if a > 0:
        cincin = 1 + 0.08 * math.sin(c.t * 6)
        d.ellipse((xp - 90 * cincin, yp - 170 * cincin, xp + 90 * cincin, yp + 10), outline=(200, 30, 30, int(255 * a)),
                  width=8)
    se.kartu(img, 540, 1310, "Lavanya berhenti di gerbang pura", "menurut catatan sejarah pura", MERAH, alpha=a,
             tiang=False, skala=tinju(c, 0.62))
    hdr(img, "1917")
    return img


def a_bertahan(c):
    kamera = se.kamera_antara(CAM_DESA, cam(-8.262, 115.365, 1.8), c.p(0.0, 1.0))
    img, d = peta(kamera)
    lava(img, kamera, LAVA_1917, 1.0, c.t, 40, dingin=1.0)
    d = ImageDraw.Draw(img, "RGBA")
    desa_lama(d, kamera, munculkan=0.4 + 0.6 * c.p(0.3, 0.8))
    kerucut(img, kamera, c.t)
    d = ImageDraw.Draw(img, "RGBA")
    se.kartu(img, 540, 560, "Dianggap pertanda baik", "pura dilindungi", (46, 140, 80), alpha=c.p(0.05, 0.13),
             tiang=False, skala=tinju(c, 0.05))
    se.kartu(img, 540, 1320, "Warga bertahan, desa dibangun lagi", "di tempat yang sama", COKLAT,
             alpha=c.p(0.45, 0.53), tiang=False, skala=tinju(c, 0.45))
    hdr(img, "Setelah 1917")
    return img


def a_gelisah(c):
    kamera = Kamera(*cam(-8.256, 115.37, 1.3))
    img, d = peta(kamera, malam=0.35)
    kaldera(d, kamera, 0.7)
    d = ImageDraw.Draw(img, "RGBA")
    desa_lama(d, kamera)
    tahun = 1921 + min(4, int(c.p(0.08, 0.6) * 5))
    denyut = (c.t * 1.3) % 1.0
    x, y, r = kerucut(img, kamera, c.t, kuat=0.6 * (1 - denyut) * c.p(0.05, 0.12))
    asap(img, x, y - 10, c.t, kuat=0.55 * c.p(0.05, 0.15), tinggi=380, lebar=0.7, seed=tahun)
    d = ImageDraw.Draw(img, "RGBA")
    a = c.p(0.03, 0.1) * (1 - c.p(0.7, 0.76))
    se.teks(d, (540, 460), str(tahun), 130, (255, 200, 120), nama_font="caption", stroke=10, stroke_warna=(30, 15, 5),
            alpha=a)
    se.kartu(img, 540, 1320, "Hampir tiap tahun meletus", "lima tahun beruntun", ORANYE, alpha=c.p(0.25, 0.33) * (1 - c.p(0.7, 0.76)),
             tiang=False, skala=tinju(c, 0.25))
    b = c.p(0.74, 0.82)
    if b > 0:
        se.tint(img, (0, 0, 0), 0.35 * b)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 700), "Yang paling parah…", 84, KUNING, nama_font="caption", stroke=9, stroke_warna=(0, 0, 0),
                alpha=b)
    hdr(img, "1921 – 1925")
    return img


def a_1926(c):
    kamera = se.kamera_antara(cam(-8.2565, 115.3674, 1.5), cam(-8.2585, 115.3664, 1.6), c.p(0.2, 0.9))
    img, d = peta(kamera, 7 * c.p(0.1, 0.2), int(c.t * 30), malam=1.0)
    kaldera(d, kamera, 0.5)
    x, y, r = kerucut(img, kamera, c.t, kuat=0.9)
    d = ImageDraw.Draw(img, "RGBA")
    # retakan di lereng barat daya
    kr = c.p(0.22, 0.4)
    if kr > 0:
        p = _potong([layar(kamera, ll) for ll in RETAKAN], kr)
        d.line(p, fill=(255, 140, 40, 255), width=8)
        se.glow(img, p[-1][0], p[-1][1], 90, (255, 120, 40), 1.2 * kr)
    lava(img, kamera, LAVA_1926[:5], c.p(0.42, 0.9), c.t, 50)
    d = ImageDraw.Draw(img, "RGBA")
    desa_lama(d, kamera, bara=c.p(0.8, 1.0) * 0.6)
    asap(img, x, y - 10, c.t, kuat=0.7, tinggi=440, lebar=0.8, warna=(60, 56, 54))
    d = ImageDraw.Draw(img, "RGBA")
    s = back_out(c.t / 0.35)
    se.teks(d, (540, 420), "2 AGUSTUS 1926", int(100 * s) + 1, (255, 200, 120), nama_font="caption", stroke=9,
            stroke_warna=(0, 0, 0))
    se.teks(d, (540, 495), "tengah malam", 44, PUTIH, nama_font="caption", stroke=6, stroke_warna=(0, 0, 0),
            alpha=c.p(0.08, 0.16))
    xr, yr = layar(kamera, RETAKAN[1])
    if kr > 0.5:
        label(d, (xr - 150, yr - 30), "retakan!", 42, (150, 30, 20), c.p(0.3, 0.38))
    se.kartu(img, 540, 1320, "Lava ngalir ke tengah desa", "", MERAH, alpha=c.p(0.62, 0.7), tiang=False,
             skala=tinju(c, 0.62))
    hdr(img, "1926")
    return img


BENDA = [("Arca suci", 0.3), ("Gamelan", 0.45), ("Lontar Raja Purana", 0.6)]


def a_evakuasi(c):
    kamera = Kamera(*cam(-8.2355, 115.358, 0.9))
    img, d = peta(kamera, malam=0.7)
    kaldera(d, kamera, 0.8)
    lava(img, kamera, LAVA_1926, 1.0, c.t, 50)
    d = ImageDraw.Draw(img, "RGBA")
    desa_lama(d, kamera, bara=0.6)
    kerucut(img, kamera, c.t, kuat=0.7)
    d = ImageDraw.Draw(img, "RGBA")
    jalur = _jalur(kamera, RUTE_UNGSI)
    se.garis_putus(d, jalur, c.p(0.05, 0.35), (255, 235, 190), tebal=7, putus=18, celah=12)
    for i in range(18):
        f = clamp((c.t / c.d - 0.12 - i * 0.025) * 1.25)
        if f > 0:
            (x, y), _ = se.titik_di_jalur(jalur, f)
            orang(d, x + (i % 3 - 1) * 10, y + (i % 2) * 10, 1.0, (60, 40, 30))
    xb, yb = layar(kamera, BAYUNG_GEDE)
    label(d, (xb, yb - 40), "Bayung Gede", 40, TINTA, c.p(0.3, 0.38))
    for i, (nama, mulai) in enumerate(BENDA):
        se.kartu(img, 860, 1020 + i * 100, nama, "diselamatkan", (180, 140, 40), alpha=c.p(mulai, mulai + 0.07),
                 tiang=False, skala=tinju(c, mulai))
    se.kartu(img, 540, 440, "Evakuasi atas perintah Belanda", "tentara & tahanan ikut mengangkut", BIRU,
             alpha=c.p(0.03, 0.1), tiang=False, skala=tinju(c, 0.03))
    hdr(img, "Agustus 1926")
    return img


def a_tertimbun(c):
    kamera = Kamera(*cam(-8.266, 115.363, 2.2))
    img, d = peta(kamera)
    lava(img, kamera, LAVA_1926, 1.0, c.t, 50, dingin=c.p(0.2, 0.7))
    # lava melebar menimbun desa
    k = c.p(0.0, 0.5)
    hilang = c.p(0.15, 0.5)
    d = ImageDraw.Draw(img, "RGBA")
    desa_lama(d, kamera, alpha=1 - hilang, bara=0.5)
    lap = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dl = ImageDraw.Draw(lap)
    rng = random.Random(8)
    for i in range(70):
        ll = RUMAH[i % len(RUMAH)]
        x, y = layar(kamera, (ll[0] + rng.gauss(0, 0.0012), ll[1] + rng.gauss(0, 0.0012)))
        r = rng.uniform(30, 60) * k
        warna = se.lerp_rgb((230, 90, 25), (45, 40, 40), c.p(0.3, 0.8))
        dl.ellipse((x - r, y - r, x + r, y + r), fill=warna + (235,))
    img.alpha_composite(lap)
    d = ImageDraw.Draw(img, "RGBA")
    se.kartu(img, 540, 540, "Desa lama rata dengan tanah", "lava mengalir sampai September", MERAH,
             alpha=c.p(0.05, 0.13), tiang=False, skala=tinju(c, 0.05))
    a = c.p(0.52, 0.6)
    if a > 0:
        se.panel(img, (170, 1080, 910, 1300), alpha=a)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 1160), "RARUD BATUR", 72, (150, 40, 30), nama_font="judul", alpha=a)
        se.teks(d, (540, 1240), "rarud = pengungsian", 40, (90, 70, 50), alpha=a)
    hdr(img, "1926")
    return img


def a_pindah(c):
    kamera = se.kamera_antara(cam(-8.264, 115.350, 1.5), cam(-8.2677, 115.333, 2.0), c.p(0.35, 0.85))
    img, d = peta(kamera)
    kaldera(d, kamera)
    lava(img, kamera, LAVA_1926, 1.0, c.t, 50, dingin=1.0)
    kerucut(img, kamera, c.t)
    d = ImageDraw.Draw(img, "RGBA")
    jalur = _jalur(kamera, RUTE_BARU)
    se.garis_putus(d, jalur, c.p(0.05, 0.3), (200, 52, 44), tebal=8, putus=18, celah=12)
    xk, yk = layar(kamera, KALANGANYAR)
    s = 0.9 + 0.6 * c.p(0.5, 0.7)
    for i, (dx, dy) in enumerate([(-120, 70), (-60, 110), (70, 100), (120, 60), (-150, -10)]):
        rumah(d, xk + dx, yk + dy, 0.9, c.p(0.28 + i * 0.03, 0.34 + i * 0.03))
    meru(d, xk, yk, s, c.p(0.48, 0.56))
    se.kartu(img, 540, 450, "Naik ke bibir kaldera", "Kalanganyar · resmi 1928", COKLAT, alpha=c.p(0.12, 0.2),
             tiang=False, skala=tinju(c, 0.12))
    se.kartu(img, 540, 1060, "Pura baru meniru pura lama", "selesai 1935", (46, 140, 80),
             alpha=c.p(0.5, 0.57) * (1 - c.p(0.7, 0.75)), tiang=False, skala=tinju(c, 0.5))
    a = c.p(0.74, 0.8)
    if a > 0:
        se.panel(img, (110, 1100, 970, 1310), alpha=a, warna=(200, 52, 44), garis=(120, 20, 16))
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 1175), "PURA ULUN DANU BATUR", 62, PUTIH, nama_font="caption", stroke=5,
                stroke_warna=(80, 15, 10), alpha=a)
        se.teks(d, (540, 1255), "yang berdiri di pinggir jalan Kintamani", 34, (255, 235, 200), nama_font="ui", alpha=a)
    hdr(img, "1928 – 1935")
    return img


def a_seabad(c):
    kamera = Kamera(*cam(-8.236, 115.346, 0.9))
    img, d = peta(kamera)
    kaldera(d, kamera)
    lava(img, kamera, LAVA_1926, 1.0, c.t, 50, dingin=1.0)
    kerucut(img, kamera, c.t)
    d = ImageDraw.Draw(img, "RGBA")
    jalur = _jalur(kamera, RUTE_TILAS)
    se.garis_putus(d, jalur, c.p(0.15, 0.85), (30, 70, 130), tebal=7, putus=16, celah=12)
    for i in range(10):
        f = clamp(c.p(0.2, 0.95) - i * 0.03)
        if f > 0:
            (x, y), _ = se.titik_di_jalur(jalur, f)
            orang(d, x, y, 1.0, (200, 52, 44))
    for nama, ll, a0 in [("bekas desa lama", DESA_LAMA, 0.18), ("Bayung Gede", BAYUNG_GEDE, 0.4),
                         ("Pura Ulun Danu Batur", KALANGANYAR, 0.75)]:
        x, y = layar(kamera, ll)
        dy = -170 if ll == KALANGANYAR else (-40 if ll == DESA_LAMA else 40)
        label(d, (x, y + dy), nama, 34, TINTA, c.p(a0, a0 + 0.07))
    meru(d, *layar(kamera, KALANGANYAR), 0.8, 1.0)
    s = back_out(c.t / 0.35)
    se.teks(d, (540, 425), "1926 → 2026", int(96 * s) + 1, (255, 235, 190), nama_font="caption", stroke=9,
            stroke_warna=(0, 0, 0))
    se.teks(d, (540, 510), "100 TAHUN", 64, KUNING, nama_font="caption", stroke=8, stroke_warna=(0, 0, 0),
            alpha=c.p(0.06, 0.14))
    se.kartu(img, 540, 1180, "Napak tilas · 3 Agustus 2026", "jalan kaki dari desa lama ke pura baru", BIRU,
             alpha=c.p(0.25, 0.33) * (1 - c.p(0.64, 0.7)), tiang=False, skala=tinju(c, 0.25))
    hdr(img, "2026")
    return img


_MASKOT = None


def maskot():
    global _MASKOT
    if _MASKOT is None and MASKOT.exists():
        m = Image.open(MASKOT).convert("RGBA").crop((140, 90, 940, 870))
        _MASKOT = m.resize((380, int(380 * m.height / m.width)), Image.LANCZOS)
    return _MASKOT


def a_penutup(c):
    kamera = Kamera(*cam(-8.25, 115.37, 1.0))
    img, d = peta(kamera)
    se.tint(img, (10, 6, 0), 0.6)
    d = ImageDraw.Draw(img, "RGBA")
    a = c.p(0.02, 0.1) * (1 - c.p(0.6, 0.66))
    if a > 0:
        se.panel(img, (90, 470, 990, 1040), alpha=a)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 560), "Puncak yang direbutin hari ini", 46, TINTA, nama_font="judul", alpha=a)
        se.teks(d, (540, 620), "dulu bikin satu desa kehilangan rumah", 34, (90, 70, 50), alpha=a)
        meru(d, 540, 905, 1.5, a)
        se.teks(d, (540, 985), "Hormati gunungnya!", 48, (170, 30, 20), nama_font="caption", alpha=a)
    b = c.p(0.66, 0.74)
    if b > 0:
        m = maskot()
        if m is not None:
            loncat = abs(math.sin(c.t * 5)) * 18
            se.tempel(img, m, b, (540 - m.width // 2, int(560 - loncat)))
        lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lap)
        sk = back_out((c.t / c.d - 0.66) / 0.1)
        w2 = 380 * sk
        dl.rounded_rectangle((540 - w2, 960, 540 + w2, 1090), 40, fill=(200, 52, 44, 245))
        dl.text((540, 1025), "NGOMONGIN SEJARAH", font=se.font("caption", int(56 * sk) + 1), fill=PUTIH, anchor="mm")
        dl.text((540, 1160), "Follow buat cerita berikutnya", font=se.font("ui", 42), fill=PUTIH, anchor="mm",
                stroke_width=4, stroke_fill=(0, 0, 0))
        se.tempel(img, lap, b)
    return img


ADEGAN = [
    Adegan("hook", "Gunung ini pernah ngusir satu desa. Lagi rame pendaki diusir dari puncak Batur? Seratus tahun "
                   "lalu, gunungnya sendiri yang ngusir warga. Dan desa itu, mungkin pernah kamu lewatin.",
           a_hook, transisi=False),
    Adegan("lokasi", "Gunung Batur ada di Kintamani, Bali. Dulu, Desa Batur dan puranya ada di kaki gunung ini.", a_lokasi),
    Adegan("1917", "Tahun sembilan belas tujuh belas, Batur meletus. Menurut catatan sejarah pura, lavanya berhenti "
                   "tepat di gerbang pura.", a_1917),
    Adegan("bertahan", "Warga anggap itu pertanda baik. Mereka bertahan, dan bangun lagi desanya di situ.", a_bertahan),
    Adegan("gelisah", "Tapi sejak sembilan belas dua puluh satu, Batur hampir tiap tahun meletus. Yang paling parah, "
                      "baru datang.", a_gelisah),
    Adegan("1926", "Tengah malam, dua Agustus sembilan belas dua puluh enam. Lereng barat dayanya retak. Lava pijar "
                   "ngalir, langsung ke tengah desa.", a_1926, transisi=False),
    Adegan("evakuasi", "Belanda memerintahkan evakuasi. Tentara, bahkan tahanan, ikut angkut. Arca suci, gamelan, "
                       "dan lontar Raja Purana diselametin.", a_evakuasi),
    Adegan("tertimbun", "Lava ngalir sampai September. Desa lama rata dengan tanah. Pengungsian ini dikenal sebagai "
                        "Rarud Batur.", a_tertimbun),
    Adegan("pindah", "Terus, warganya ke mana? Naik ke bibir kaldera, ke Kalanganyar. Pura barunya dibangun meniru pura "
                     "lama, selesai tahun sembilan belas tiga puluh lima. Itulah Pura Ulun Danu Batur, yang berdiri "
                     "megah di pinggir jalan Kintamani.", a_pindah),
    Adegan("seabad", "Agustus kemarin, tepat seratus tahun Rarud Batur. Warga napak tilas, jalan kaki dari desa lama ke "
                     "pura baru.", a_seabad),
    Adegan("penutup", "Jadi, puncak yang sekarang direbutin buat lihat matahari terbit, dulu bikin satu desa kehilangan "
                      "rumah. Hormati gunungnya, ya. Follow Ngomongin Sejarah buat cerita berikutnya!", a_penutup),
]
