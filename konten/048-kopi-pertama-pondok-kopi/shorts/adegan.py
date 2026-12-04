"""Shorts ±88 detik: Kopi pertama di Jawa mati kena banjir. Sejarah masuknya kopi ke Nusantara (1696–1699) dan jejaknya
di nama Pondok Kopi.

Hook: kopi pertama di Jawa mati kena banjir → tren usulan ganti nama Stasiun Klender Baru jadi Stasiun Pondok Kopi
(Pemkot Jakarta Timur, 4 Des 2026) → open loop: nama itu nyimpen rahasia → kopi dunia dulu dari Yaman (Mokha) → VOC kirim
bibit dari Malabar ke Batavia 1696 → ditanam di kebun Kedawung, mati kena banjir & gempa → re-hook → 1699 bibit baru,
tumbuh → nenek moyang kopi Hindia Belanda, contoh sampai Amsterdam 1706 → Priangan: wajib tanam, ± 1725 kopi Jawa
menyalip Yaman → "java" jadi sebutan kopi → payoff: salah satu kebun kopi pertama Batavia, konon di kawasan Pondok Kopi.

Tren: usulan Stasiun Klender Baru → Stasiun Pondok Kopi (ANTARA, 4 Des 2026).
Visual: ilustrasi kebun kopi kebanjiran, peta Samudra Hindia & Jawa gaya perkamen, peta Batavia–Pondok Kopi.
Waktu animasi di dalam adegan pakai fraksi durasi: ctx.p(0.2, 0.5).
"""

import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import peta_data as pd
import shorts_engine as se
from shorts_engine import MERAH, PUTIH, TINTA, W, H, Adegan, Kamera, Peta, back_out, clamp, ease, lerp

NAMA_FILE = "kopi-pertama-pondok-kopi-shorts"
SUARA = "id-ID-ArdiNeural"
KECEPATAN = "+15%"
NADA = "-2Hz"
JUDUL = "KOPI PERTAMA DI JAWA"

MASKOT = Path(__file__).resolve().parents[3] / "branding" / "maskot.png"
KREM_LABEL = (240, 225, 190)
BIRU = (30, 80, 150)
BIRU_TUA = (25, 45, 95)
HIJAU_DAUN = (50, 120, 60)
HIJAU_TUA = (25, 75, 40)
KUNING = (255, 210, 60)
MERAH_TUA = (150, 30, 25)
MERAH_BUAH = (200, 35, 35)
COKLAT = (120, 80, 45)
KOPI = (75, 45, 25)

# ------------------------------------------------------------------ pengaman PIL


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


def _rr_aman(self, xy, radius=0, *args, **kw):
    b = _kotak(xy)
    r = int(min(radius, (b[2] - b[0]) // 2 - 1, (b[3] - b[1]) // 2 - 1))
    if r < 1:
        return self.rectangle(b, kw.get("fill", args[0] if args else None), kw.get("outline"), kw.get("width", 1))
    return _rr_asli(self, b, r, *args, **kw)


def _el_aman(self, xy, *args, **kw):
    return _el_asli(self, _kotak(xy), *args, **kw)


ImageDraw.ImageDraw.rounded_rectangle = _rr_aman
ImageDraw.ImageDraw.ellipse = _el_aman

# ------------------------------------------------------------------ peta

print("  menyiapkan peta Samudra Hindia...")
DUNIA = Peta(38, 125, -30, 30, 45, [], [(-2, 114, 1.5), (0, 101, 1.2), (14, 106, 2), (-2, 121, 1.2),
                                        (-7.0, 107.6, 0.4), (-7.3, 108.2, 0.35), (11.5, 76.5, 1.2), (15, 44.5, 1.2)],
             seed=48, darat=pd.SEMUA)
MOKHA = (13.32, 43.25)
MALABAR = (11.87, 75.37)
BATAVIA = (-6.13, 106.82)
PRIANGAN = (-7.0, 107.6)

# Batavia & sekitarnya, garis pantai Teluk Jakarta disederhanakan (bukan peta presisi).
PANTAI_JKT = [(-6.06, 106.50), (-6.08, 106.62), (-6.10, 106.70), (-6.11, 106.76), (-6.12, 106.80),
              (-6.115, 106.84), (-6.10, 106.87), (-6.105, 106.90), (-6.10, 106.94), (-6.09, 106.98),
              (-6.06, 107.01), (-6.00, 107.03), (-5.97, 107.06), (-5.95, 107.10), (-5.90, 107.25),
              (-6.60, 107.25), (-6.60, 106.50)]
print("  menyiapkan peta Batavia...")
JKT = Peta(106.55, 107.15, -6.45, -5.95, 3000, [], [], seed=49, darat=[PANTAI_JKT])
KOTA_TUA = (-6.135, 106.813)
PONDOK_KOPI = (-6.222, 106.940)
CILIWUNG = [(-6.45, 106.84), (-6.38, 106.85), (-6.30, 106.86), (-6.24, 106.855), (-6.20, 106.835),
            (-6.17, 106.825), (-6.135, 106.815), (-6.115, 106.81)]
REL = [(-6.200, 106.845), (-6.214, 106.870), (-6.215, 106.900), (-6.218, 106.935), (-6.226, 106.975),
       (-6.236, 107.000), (-6.25, 107.15)]


def cam(peta, lat, lon, zoom):
    x, y = peta.px(lat, lon)
    return (x, y, zoom)


def layar(peta, kamera, ll):
    return kamera.layar(*peta.px(*ll))


def label(d, xy, isi, uk=40, warna=TINTA, alpha=1.0, font="tangan"):
    se.teks(d, xy, isi, uk, warna, nama_font=font, stroke=5, stroke_warna=KREM_LABEL, alpha=alpha)


def hdr(img, sub="Dari Malabar ke Batavia", alpha=1.0):
    se.header(img, JUDUL, sub, alpha)


def besar(d, xy, isi, uk, warna=PUTIH, alpha=1.0, stroke=9, sw=(25, 15, 5)):
    se.teks(d, xy, isi, uk, warna, nama_font="caption", stroke=stroke, stroke_warna=sw, alpha=alpha)


def skl(c, mulai, lama=0.1):
    return back_out((c.t / c.d - mulai) / lama)


def titik_merah(d, x, y, t, alpha=1.0, r=14):
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    rr = r + 26 * ((t * 1.2) % 1)
    d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=(220, 30, 30, int(a * (1 - (t * 1.2) % 1))), width=5)
    d.ellipse((x - r, y - r, x + r, y + r), fill=(220, 35, 30, a), outline=(255, 255, 255, a), width=4)


def pita_teks(img, y, isi, warna_garis=(170, 30, 20), uk=50, alpha=1.0, x0=70, x1=1010, tinggi=104):
    if alpha <= 0.01:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lap)
    dl.rounded_rectangle((x0, y - tinggi / 2, x1, y + tinggi / 2), 30, fill=(247, 236, 208, 242),
                         outline=tuple(warna_garis) + (255,), width=6)
    se.tempel(img, lap, alpha)
    d = ImageDraw.Draw(img, "RGBA")
    se.teks(d, ((x0 + x1) / 2, y), isi, uk, warna_garis, nama_font="caption", alpha=alpha)


def _langit(atas, bawah):
    g = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    arr = (np.array(atas, np.float32) * (1 - g) + np.array(bawah, np.float32) * g).repeat(W, axis=1)
    return Image.fromarray(arr.astype(np.uint8), "RGB").convert("RGBA")


def overlay_gelap(img, a, warna=(15, 8, 6, 225)):
    if a > 0:
        se.tempel(img, Image.new("RGBA", (W, H), warna), a)


# ------------------------------------------------------------------ ilustrasi

def bibit(d, x, y, s=1.0, alpha=1.0, layu=0.0, tumbuh=1.0):
    """Bibit kopi kecil: batang + pasangan daun. layu 0..1 bikin miring & cokelat."""
    if alpha <= 0.01 or tumbuh <= 0.01:
        return
    a = int(255 * alpha)
    tinggi = 120 * s * tumbuh
    miring = 40 * s * layu
    atas = (x + miring, y - tinggi)
    d.line((x, y, (x + atas[0]) / 2 + miring * 0.2, y - tinggi / 2, atas[0], atas[1]), fill=(85, 60, 35, a),
           width=max(2, int(6 * s)), joint="curve")
    warna = se.lerp_rgb(HIJAU_DAUN, (130, 105, 55), layu)
    gelap = se.lerp_rgb(HIJAU_TUA, (80, 60, 30), layu)
    for i in range(3):
        f = 0.45 + i * 0.25
        if f > tumbuh + 0.2:
            continue
        px = lerp(x, atas[0], f)
        py = lerp(y, atas[1], f)
        L = (38 - i * 6) * s
        jatuh = 22 * s * layu
        for arah in (-1, 1):
            ex = px + arah * L
            ey = py - 8 * s + jatuh
            d.polygon([(px, py), (lerp(px, ex, 0.5), py - 16 * s + jatuh * 0.5), (ex, ey),
                       (lerp(px, ex, 0.5), py + 6 * s + jatuh * 0.5)], fill=tuple(warna) + (a,),
                      outline=tuple(gelap) + (a,))


def pohon_kopi(d, x, y, s=1.0, alpha=1.0, tumbuh=1.0, buah=1.0, seed=1):
    """Semak kopi dewasa: daun hijau tua mengilap + gerombol buah merah."""
    if alpha <= 0.01 or tumbuh <= 0.01:
        return
    a = int(255 * alpha)
    rng = random.Random(seed)
    tinggi = 420 * s * tumbuh
    d.line((x, y, x, y - tinggi), fill=(90, 62, 38, a), width=max(3, int(14 * s * tumbuh)))
    n = int(7 * tumbuh) + 1
    for i in range(n):
        f = 0.25 + 0.75 * i / max(1, n)
        py = y - tinggi * f
        L = (200 - 120 * f) * s * tumbuh
        for arah in (-1, 1):
            ex, ey = x + arah * L, py + 30 * s
            d.line((x, py, ex, ey), fill=(90, 62, 38, a), width=max(2, int(6 * s)))
            for j in range(4):
                g = (j + 1) / 5
                lx, ly = lerp(x, ex, g), lerp(py, ey, g)
                for sisi in (-1, 1):
                    dx, dy = 26 * s * arah, 30 * s * sisi
                    d.ellipse((lx + dx * 0.2 - 20 * s, ly + dy - 12 * s, lx + dx * 0.2 + 20 * s, ly + dy + 12 * s),
                              fill=(45, 110, 55, a), outline=(20, 60, 30, a), width=2)
                if buah > 0 and rng.random() < 0.55:
                    for k in range(3):
                        bx = lx + rng.uniform(-10, 10) * s
                        by = ly + rng.uniform(4, 16) * s
                        r = 8 * s * clamp(buah)
                        d.ellipse((bx - r, by - r, bx + r, by + r), fill=MERAH_BUAH + (a,), outline=(110, 15, 15, a),
                                  width=1)


def air_naik(img, level, t, alpha=1.0):
    """Air banjir cokelat keruh dengan permukaan bergelombang dari y=level ke bawah."""
    if alpha <= 0.01:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    pts = [(x, level + 14 * math.sin(x / 70 + t * 3) + 6 * math.sin(x / 23 - t * 5)) for x in range(0, W + 20, 20)]
    d.polygon(pts + [(W, H), (0, H)], fill=(110, 95, 70, int(215 * alpha)))
    for i in range(6):
        y = level + 60 + i * 70
        pts2 = [(x, y + 8 * math.sin(x / 50 + t * 2 + i)) for x in range(0, W + 20, 30)]
        d.line(pts2, fill=(170, 155, 120, int(90 * alpha)), width=4)
    d.line(pts, fill=(200, 190, 160, int(200 * alpha)), width=6)
    se.tempel(img, lap)


def kilat(img, d, t, mulai, alpha=1.0, x=760, seed=3):
    """Kilatan petir singkat sekitar waktu `mulai` (detik)."""
    f = t - mulai
    if f < 0 or f > 0.35:
        return
    k = (1 - f / 0.35) * alpha
    se.tempel(img, Image.new("RGBA", (W, H), (235, 240, 255, 255)), 0.45 * k)
    d = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(seed)
    pts = [(x, 330)]
    for i in range(6):
        pts.append((pts[-1][0] + rng.uniform(-60, 60), pts[-1][1] + rng.uniform(50, 80)))
    d.line(pts, fill=(255, 255, 230, int(255 * k)), width=8)
    return d


def kebun(img, d, t, level=None, layu=0.0, goyang=0.0, alpha_bibit=1.0, skala=1.0, alpha_air=1.0):
    """Barisan bibit kopi di tanah kebun, opsional terendam air."""
    d.rectangle((0, 980, W, H), fill=(105, 75, 45, 255))
    for i in range(6):
        y = 1000 + i * 70
        d.line((0, y, W, y + 6), fill=(85, 60, 35, 255), width=5)
    for baris, (y, s) in enumerate([(1000, 0.75), (1090, 0.9), (1190, 1.05)]):
        for i in range(6):
            x = 90 + i * 180 + (60 if baris % 2 else 0)
            if x > W - 40:
                continue
            dx = goyang * 14 * math.sin(t * 40 + i + baris)
            bibit(d, x + dx, y, s * skala, alpha_bibit, layu)
    if level is not None:
        air_naik(img, level, t, alpha_air)


def cangkir(d, x, y, s=1.0, alpha=1.0, t=0.0):
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    d.ellipse((x - 190 * s, y + 40 * s, x + 190 * s, y + 110 * s), fill=(240, 235, 225, a), outline=(80, 60, 45, a),
              width=6)
    d.ellipse((x + 110 * s, y - 150 * s, x + 220 * s, y - 30 * s), outline=(240, 235, 225, a), width=int(22 * s))
    d.polygon([(x - 150 * s, y - 200 * s), (x + 150 * s, y - 200 * s), (x + 120 * s, y + 60 * s),
               (x - 120 * s, y + 60 * s)], fill=(245, 240, 230, a), outline=(80, 60, 45, a))
    d.ellipse((x - 150 * s, y - 225 * s, x + 150 * s, y - 175 * s), fill=(70, 40, 20, a), outline=(80, 60, 45, a),
              width=5)
    for i in range(3):
        bx = x - 70 * s + i * 70 * s
        pts = [(bx + 18 * s * math.sin(t * 3 + i + k * 0.6), y - 240 * s - k * 30 * s) for k in range(8)]
        d.line(pts, fill=(255, 255, 255, int(a * 0.55)), width=int(10 * s), joint="curve")


def papan_stasiun(img, cx, cy, isi, alpha=1.0, skala=1.0, coret=0.0, warna=BIRU_TUA):
    """Papan nama stasiun generik (bukan logo operator mana pun)."""
    if alpha <= 0.01 or skala <= 0.01:
        return
    f = se.font("caption", int(64 * skala) + 1)
    lw = f.getlength(isi) + 120 * skala
    lh = 130 * skala
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    x0, y0 = cx - lw / 2, cy - lh / 2
    d.rectangle((cx - lw / 2 + 50 * skala, cy + lh / 2, cx - lw / 2 + 64 * skala, cy + lh / 2 + 90 * skala),
                fill=(60, 60, 70, 255))
    d.rectangle((cx + lw / 2 - 64 * skala, cy + lh / 2, cx + lw / 2 - 50 * skala, cy + lh / 2 + 90 * skala),
                fill=(60, 60, 70, 255))
    d.rounded_rectangle((x0 + 8, y0 + 10, x0 + lw + 8, y0 + lh + 10), 18, fill=(0, 0, 0, 110))
    d.rounded_rectangle((x0, y0, x0 + lw, y0 + lh), 18, fill=tuple(warna) + (255,), outline=(255, 255, 255, 255),
                        width=int(7 * skala) + 1)
    d.text((cx, cy), isi, font=f, fill=PUTIH, anchor="mm")
    if coret > 0:
        k = clamp(coret)
        d.line((x0 + 20, cy, lerp(x0 + 20, x0 + lw - 20, k), cy), fill=(220, 40, 30, 255), width=int(14 * skala) + 1)
    se.tempel(img, lap, alpha)


def kapal(d, x, y, s=1.0, alpha=1.0):
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    d.polygon([(x - 46 * s, y), (x + 46 * s, y), (x + 32 * s, y + 18 * s), (x - 34 * s, y + 18 * s)],
              fill=(110, 70, 40, a), outline=(40, 25, 15, a))
    d.line((x, y, x, y - 70 * s), fill=(60, 40, 25, a), width=max(2, int(4 * s)))
    d.polygon([(x + 3 * s, y - 66 * s), (x + 38 * s, y - 30 * s), (x + 3 * s, y - 14 * s)], fill=(245, 238, 220, a),
              outline=(60, 40, 25, a))
    d.polygon([(x - 3 * s, y - 60 * s), (x - 34 * s, y - 20 * s), (x - 3 * s, y - 14 * s)], fill=(235, 228, 210, a),
              outline=(60, 40, 25, a))
    d.polygon([(x, y - 70 * s), (x + 20 * s, y - 64 * s), (x, y - 58 * s)], fill=(200, 60, 40, a))


def biji_kopi(d, x, y, r, alpha=1.0, sudut=0.0):
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    lap = Image.new("RGBA", (int(r * 2.4), int(r * 2.4)), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lap)
    c = r * 1.2
    dl.ellipse((c - r * 0.75, c - r, c + r * 0.75, c + r), fill=(95, 55, 30, a), outline=(40, 22, 10, a), width=3)
    dl.line((c, c - r * 0.85, c - r * 0.15, c, c, c + r * 0.85), fill=(40, 22, 10, a), width=max(2, int(r / 6)),
            joint="curve")
    return lap.rotate(sudut, expand=False)


# ------------------------------------------------------------------ adegan

def a_hook(c):
    img = _langit((35, 40, 60), (80, 85, 95))
    d = ImageDraw.Draw(img, "RGBA")
    level = 1060 - 110 * ease(clamp(c.t / 3.0))
    kebun(img, d, c.t, level=level, layu=0.55, skala=1.9, alpha_air=0.72)
    se.hujan(img, c.t, 1.0, seed=4)
    d = ImageDraw.Draw(img, "RGBA")
    kilat(img, d, c.t, 0.05, 1.0, 780)
    kilat(img, d, c.t, 2.4, 0.8, 260, seed=7)
    d = ImageDraw.Draw(img, "RGBA")
    a_teks = 1 - c.p(0.34, 0.4)
    besar(d, (540, 560), "KOPI PERTAMA", 132, KUNING, alpha=a_teks, stroke=11)
    besar(d, (540, 710), "KENA BANJIR!", 132, PUTIH, alpha=a_teks, stroke=11)
    # nempel tren: papan stasiun
    a = c.p(0.38, 0.44)
    papan_stasiun(img, 540, 520, "KLENDER BARU", a, skl(c, 0.38) * 0.95, coret=c.p(0.5, 0.56))
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 650), "↓", 90, PUTIH, alpha=c.p(0.5, 0.55))
    papan_stasiun(img, 540, 780, "PONDOK KOPI?", c.p(0.52, 0.58), skl(c, 0.52) * 0.95, warna=(150, 40, 30))
    pita_teks(img, 1270, "Nama ini nyimpen rahasia…", alpha=c.p(0.66, 0.72), uk=48)
    hdr(img, "Lagi rame: Stasiun Pondok Kopi", alpha=c.p(0.85, 0.95))
    return img


def a_yaman(c):
    kamera = se.kamera_antara(cam(DUNIA, 15.0, 52.0, 1.0), cam(DUNIA, 14.0, 46.0, 1.7), ease(c.p(0.0, 0.5)))
    img = se.render_peta(DUNIA, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    x, y = layar(DUNIA, kamera, MOKHA)
    xa, ya = layar(DUNIA, kamera, (17.0, 49.5))
    label(d, (xa, ya), "ARAB", 60, alpha=c.p(0.05, 0.15))
    a = c.p(0.3, 0.38)
    titik_merah(d, x, y, c.t, a, r=16)
    label(d, (x + 190, y + 15), "Mokha, Yaman", 52, alpha=a)
    # karung/biji kopi mengalir ke Eropa (keluar layar kiri atas)
    k = c.p(0.5, 1.0)
    if k > 0:
        for i in range(10):
            f = (c.t * 0.35 + i / 10) % 1
            bx, by = lerp(x, -120, f), lerp(y, 300, f)
            lap = biji_kopi(d, bx, by, 22, 1.0, c.t * 120 + i * 40)
            img.alpha_composite(lap, (int(bx - lap.width / 2), int(by - lap.height / 2)))
        d = ImageDraw.Draw(img, "RGBA")
        se.garis_putus(d, [(x, y), (x - 300, y - 300), (40, 420)], k, MERAH_TUA, tebal=8)
        label(d, (250, 600), "ke Eropa", 50, MERAH_TUA, alpha=c.p(0.55, 0.62))
    s = back_out((c.t / c.d) / 0.12)
    besar(d, (540, 470), "DULU…", int(110 * s) + 1, (255, 225, 150))
    se.kartu(img, 540, 1290, "Sebagian besar kopi dunia", "datang dari Yaman", COKLAT, alpha=c.p(0.2, 0.28),
             tiang=False, skala=skl(c, 0.2))
    hdr(img, "Sebelum ada kopi Jawa")
    return img


def a_malabar(c):
    kamera = se.kamera_antara(cam(DUNIA, 6.0, 80.0, 1.3), cam(DUNIA, 2.0, 91.0, 0.72), ease(c.p(0.0, 0.35)))
    img = se.render_peta(DUNIA, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    xm, ym = layar(DUNIA, kamera, MALABAR)
    xb, yb = layar(DUNIA, kamera, BATAVIA)
    xi, yi = layar(DUNIA, kamera, (20.0, 78.0))
    label(d, (xi, yi), "INDIA", 54, alpha=c.p(0.0, 0.1))
    titik_merah(d, xm, ym, c.t, c.p(0.05, 0.12), r=13)
    label(d, (xm + 110, ym - 45), "Malabar", 48, alpha=c.p(0.05, 0.12))
    jalur = [layar(DUNIA, kamera, ll) for ll in
             [MALABAR, (8.0, 75.5), (5.0, 80.5), (3.0, 92.0), (-2.5, 98.5), (-6.4, 104.5), BATAVIA]]
    k = c.p(0.45, 0.88)
    se.garis_putus(d, jalur, k, MERAH_TUA, tebal=7)
    if 0 < k:
        (kx, ky), _ = se.titik_di_jalur(jalur, k)
        kapal(d, kx, ky - 10, 0.9)
    a = c.p(0.82, 0.9)
    titik_merah(d, xb, yb, c.t, a, r=13)
    label(d, (xb - 110, yb + 55), "Batavia", 48, alpha=a)
    a2 = c.p(0.0, 0.08) * (1 - c.p(0.38, 0.44))
    se.kartu(img, 540, 1270, "Belanda mau kebun sendiri", "biar nggak beli dari Yaman terus", MERAH, alpha=a2,
             tiang=False)
    s = back_out((c.t / c.d - 0.42) / 0.12)
    besar(d, (540, 460), "1696", int(150 * s) + 1, (255, 225, 150), alpha=c.p(0.42, 0.46))
    se.kartu(img, 540, 1270, "Bibit kopi dari Malabar, India", "dikirim VOC ke Batavia", COKLAT, alpha=c.p(0.5, 0.56),
             tiang=False, skala=skl(c, 0.5))
    hdr(img, "Bibit pertama")
    return img


def a_banjir(c):
    img = _langit((120, 160, 200), (200, 215, 225))
    gelap = c.p(0.35, 0.5)
    se.tint(img, (30, 35, 50), 0.7 * gelap)
    d = ImageDraw.Draw(img, "RGBA")
    level = None
    if c.p(0.55, 0.6) > 0:
        level = 1240 - 300 * ease(c.p(0.55, 0.85))
    goyang = 1.0 if 0.38 < c.t / c.d < 0.55 else 0.0
    kebun(img, d, c.t, level=level, layu=c.p(0.55, 0.9), goyang=goyang)
    se.hujan(img, c.t, gelap, seed=9)
    d = ImageDraw.Draw(img, "RGBA")
    se.kartu(img, 540, 560, "Kebun Kedawung", "dekat Batavia", HIJAU_TUA, alpha=c.p(0.0, 0.08) * (1 - c.p(0.36, 0.4)),
             tiang=False, skala=skl(c, 0.0))
    if goyang:
        besar(d, (540, 560), "GEMPA!", 120, (255, 200, 120), stroke=10)
    a = c.p(0.58, 0.64)
    besar(d, (540, 560), "BANJIR!", 130, PUTIH, alpha=a * (1 - c.p(0.78, 0.82)), stroke=10)
    a2 = c.p(0.8, 0.86)
    if a2 > 0:
        overlay_gelap(img, a2 * 0.5)
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 620), "SEMUA BIBIT MATI", 104, (255, 120, 100), alpha=a2, stroke=10)
    hdr(img, "Percobaan pertama, 1696")
    return img


def a_1699(c):
    img = _langit((150, 190, 225), (225, 235, 220))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle((0, 1180, W, H), fill=(105, 75, 45, 255))
    for i in range(5):
        d.line((0, 1200 + i * 60, W, 1206 + i * 60), fill=(85, 60, 35, 255), width=5)
    tumbuh = ease(c.p(0.45, 0.9))
    pohon_kopi(d, 540, 1190, 1.35, 1.0, tumbuh=max(0.02, tumbuh), buah=c.p(0.82, 0.95), seed=3)
    if tumbuh < 0.15:
        bibit(d, 540, 1190, 1.4, 1.0)
    s = back_out((c.t / c.d - 0.3) / 0.12)
    besar(d, (540, 480), "1699", int(150 * s) + 1, (255, 225, 150), alpha=c.p(0.3, 0.34))
    se.kartu(img, 540, 1290, "Bibit baru dari Malabar", "", COKLAT, alpha=c.p(0.32, 0.38) * (1 - c.p(0.72, 0.76)),
             tiang=False, skala=skl(c, 0.32))
    pita_teks(img, 1290, "KALI INI… TUMBUH!", (40, 110, 50), uk=62, alpha=c.p(0.8, 0.86), x0=150, x1=930, tinggi=120)
    # re-hook di awal adegan
    a = 1 - c.p(0.26, 0.32)
    if a > 0:
        overlay_gelap(img, a, (12, 8, 6, 255))
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 700), "BELANDA", 120, PUTIH, alpha=a)
        besar(d, (540, 840), "NGGAK NYERAH", 110, KUNING, alpha=a)
        se.teks(d, (540, 1010), "dan di sinilah bagian paling gilanya…", 46, (255, 235, 200), nama_font="ui", alpha=a)
    hdr(img, "Percobaan kedua", alpha=c.p(0.3, 0.36))
    return img


# titik kebun yang menyebar di Jawa
KEBUN_JAWA = [(-6.35, 106.85), (-6.6, 106.8), (-6.9, 107.0), (-7.0, 107.6), (-6.85, 107.9), (-7.2, 107.9),
              (-7.3, 108.2), (-6.75, 108.4), (-7.1, 109.2), (-7.3, 110.4), (-7.5, 111.0), (-7.8, 112.0),
              (-7.9, 113.0), (-8.0, 113.7), (-7.2, 112.6)]


def a_amsterdam(c):
    kamera = se.kamera_antara(cam(DUNIA, -6.8, 107.2, 2.6), cam(DUNIA, -7.3, 109.8, 1.55), ease(c.p(0.0, 0.45)))
    img = se.render_peta(DUNIA, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    xb, yb = layar(DUNIA, kamera, BATAVIA)
    titik_merah(d, xb, yb, c.t, 1.0, r=13)
    label(d, (xb - 20, yb - 55), "Batavia", 46)
    xj, yj = layar(DUNIA, kamera, (-8.6, 110.5))
    label(d, (xj, yj + 40), "JAWA", 60, alpha=c.p(0.05, 0.12))
    k = c.p(0.08, 0.5)
    n = int(len(KEBUN_JAWA) * k + 0.999)
    for i, ll in enumerate(KEBUN_JAWA[:n]):
        x, y = layar(DUNIA, kamera, ll)
        se.garis_putus(d, [(xb, yb), (x, y)], 1.0, (60, 110, 50), tebal=3, putus=8, celah=8, panah=False,
                       alpha=0.6)
        d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=(45, 120, 55, 255), outline=(255, 255, 255, 255), width=3)
    se.kartu(img, 540, 560, "Nenek moyang kopi", "se-Hindia Belanda", HIJAU_TUA, alpha=c.p(0.12, 0.2),
             tiang=False, skala=skl(c, 0.12))
    a = c.p(0.55, 0.62)
    if a > 0:
        se.panel(img, (110, 1000, 970, 1330), alpha=a)
        d = ImageDraw.Draw(img, "RGBA")
        s = back_out((c.t / c.d - 0.55) / 0.12)
        besar(d, (540, 1085), "1706", int(96 * s) + 1, (150, 40, 30), alpha=a, stroke=6, sw=(255, 245, 220))
        se.teks(d, (540, 1180), "Contoh kopi & bibitnya sampai", 42, TINTA, nama_font="judul", alpha=a)
        se.teks(d, (540, 1250), "di Kebun Raya Amsterdam", 42, (150, 40, 30), nama_font="judul", alpha=a)
    hdr(img, "Kopi menyebar")
    return img


def batang(d, x, y, panjang, **kw):
    if panjang >= 30:
        d.rounded_rectangle((x, y, x + panjang, y + 70), 12, **kw)


def a_priangan(c):
    kamera = se.kamera_antara(cam(DUNIA, -7.0, 107.6, 2.2), cam(DUNIA, -7.0, 107.6, 3.2), ease(c.p(0.0, 0.5)))
    img = se.render_peta(DUNIA, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    xp, yp = layar(DUNIA, kamera, PRIANGAN)
    rng = random.Random(11)
    k = c.p(0.05, 0.45)
    for i in range(int(60 * k)):
        lat = PRIANGAN[0] + rng.gauss(0, 0.22)
        lon = PRIANGAN[1] + rng.gauss(0, 0.45)
        x, y = layar(DUNIA, kamera, (lat, lon))
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(45, 120, 55, 255), outline=(20, 60, 30, 255), width=2)
        d.ellipse((x - 3, y - 7, x + 3, y - 1), fill=MERAH_BUAH + (255,))
    label(d, (xp, yp + 130), "PRIANGAN", 64, alpha=c.p(0.05, 0.12))
    se.kartu(img, 540, 470, "Rakyat wajib tanam kopi", "hasilnya disetor ke VOC", MERAH,
             alpha=c.p(0.2, 0.28) * (1 - c.p(0.55, 0.6)), tiang=False, skala=skl(c, 0.2))
    a = c.p(0.58, 0.64)
    if a > 0:
        se.panel(img, (90, 420, 990, 870), alpha=a)
        d = ImageDraw.Draw(img, "RGBA")
        s = back_out((c.t / c.d - 0.58) / 0.12)
        besar(d, (540, 495), "± 1725", int(80 * s) + 1, (150, 40, 30), alpha=a, stroke=6, sw=(255, 245, 220))
        x0, lebar = 330, 560
        se.teks(d, (300, 620), "Jawa", 44, TINTA, nama_font="judul", anchor="rm", alpha=a)
        batang(d, x0, 585, lebar * ease(c.p(0.62, 0.85)), fill=(45, 120, 55, int(255 * a)))
        se.teks(d, (300, 750), "Yaman", 44, TINTA, nama_font="judul", anchor="rm", alpha=a)
        batang(d, x0, 715, lebar * 0.55 * ease(c.p(0.62, 0.75)), fill=(150, 110, 60, int(255 * a)))
        besar(d, (540, 960), "KOPI JAWA MENYALIP!", 74, KUNING, alpha=c.p(0.84, 0.9))
    hdr(img, "Priangan, abad ke-18")
    return img


def a_java(c):
    img = _langit((60, 35, 20), (20, 12, 8))
    se.glow(img, 540, 900, 520, (240, 170, 90), 0.6)
    d = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(5)
    for i in range(14):
        x = rng.uniform(60, W - 60)
        y = (rng.uniform(380, 1350) + c.t * rng.uniform(20, 60)) % 1000 + 380
        lap = biji_kopi(d, x, y, rng.uniform(16, 30), 0.5, c.t * 40 + i * 30)
        img.alpha_composite(lap, (int(x - lap.width / 2), int(y - lap.height / 2)))
    d = ImageDraw.Draw(img, "RGBA")
    cangkir(d, 540, 1120, 1.15, 1.0, c.t)
    se.kartu(img, 540, 470, "Bukan cuma itu…", "", COKLAT, alpha=c.p(0.0, 0.06) * (1 - c.p(0.34, 0.37)),
             tiang=False)
    s = back_out((c.t / c.d - 0.36) / 0.12)
    besar(d, (540, 560), "JAVA", int(220 * s) + 1, KUNING, alpha=c.p(0.36, 0.39), stroke=12)
    se.teks(d, (540, 700), "= kopi (slang Amerika, sejak ± 1850)", 40, PUTIH, nama_font="ui", stroke=4,
            stroke_warna=(20, 10, 5), alpha=c.p(0.44, 0.5))
    pita_teks(img, 1310, "\"a cup of java\"", KOPI, uk=60, alpha=c.p(0.62, 0.68), x0=190, x1=890, tinggi=116)
    hdr(img, "Nama pulau jadi nama minuman")
    return img


def a_payoff(c):
    kamera = se.kamera_antara(cam(JKT, -6.17, 106.86, 1.35), cam(JKT, -6.20, 106.90, 1.8), ease(c.p(0.0, 0.55)))
    img = se.render_peta(JKT, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    sungai = [layar(JKT, kamera, ll) for ll in CILIWUNG]
    d.line(sungai, fill=(70, 100, 140, 255), width=8, joint="curve")
    rel = [layar(JKT, kamera, ll) for ll in REL]
    d.line(rel, fill=(60, 50, 45, 255), width=7)
    for i in range(0, 60):
        (x, y), _ = se.titik_di_jalur(rel, i / 60)
        d.line((x, y - 9, x, y + 9), fill=(60, 50, 45, 255), width=3)
    xt, yt = layar(JKT, kamera, KOTA_TUA)
    d.ellipse((xt - 13, yt - 13, xt + 13, yt + 13), fill=TINTA)
    label(d, (xt + 210, yt - 45), "Batavia (Kota Tua)", 44, alpha=1 - c.p(0.5, 0.55))
    label(d, (layar(JKT, kamera, (-6.06, 106.70))), "Teluk Jakarta", 42, (230, 230, 240), font="tangan_tipis")
    a0 = c.p(0.0, 0.08) * (1 - c.p(0.4, 0.46))
    besar(d, (540, 470), "DI MANA?", 120, PUTIH, alpha=a0)
    se.kartu(img, 540, 1270, "Kebun kopi pertama Batavia…", "", COKLAT, alpha=a0, tiang=False)
    xp, yp = layar(JKT, kamera, PONDOK_KOPI)
    a = c.p(0.55, 0.6)
    if a > 0:
        se.glow(img, xp, yp, 260, (255, 210, 80), a)
        d = ImageDraw.Draw(img, "RGBA")
        titik_merah(d, xp, yp, c.t, a, r=18)
        for i in range(5):
            sud = i * 2 * math.pi / 5 + c.t
            pohon_kopi(d, xp + math.cos(sud) * 90, yp + 40 + math.sin(sud) * 40, 0.18, a, seed=i)
    papan_stasiun(img, 540, 520, "PONDOK KOPI", a, skl(c, 0.55), warna=(150, 40, 30))
    pita_teks(img, 700, "Jejaknya ada di nama ini!", alpha=c.p(0.68, 0.74), uk=50)
    se.teks(ImageDraw.Draw(img, "RGBA"), (540, 790), "konon · menurut cerita & catatan populer", 30, PUTIH,
            nama_font="ui", stroke=4, stroke_warna=(20, 10, 5), alpha=c.p(0.7, 0.76))
    hdr(img, "Batavia, akhir 1600-an")
    return img


_MASKOT = None


def maskot():
    global _MASKOT
    if _MASKOT is None and MASKOT.exists():
        m = Image.open(MASKOT).convert("RGBA").crop((140, 90, 940, 870))
        _MASKOT = m.resize((380, int(380 * m.height / m.width)), Image.LANCZOS)
    return _MASKOT


def a_penutup(c):
    img = _langit((55, 32, 18), (15, 9, 5))
    se.glow(img, 540, 800, 480, (220, 140, 70), 0.4)
    a = c.p(0.02, 0.1) * (1 - c.p(0.55, 0.6))
    if a > 0:
        d = ImageDraw.Draw(img, "RGBA")
        cangkir(d, 540, 1020, 0.8, a, c.t)
        se.panel(img, (90, 420, 990, 650), alpha=a)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 495), "Bukan sekadar nama stasiun", 46, TINTA, nama_font="judul", alpha=a)
        se.teks(d, (540, 575), "itu jejak awal kopi Nusantara", 38, (90, 70, 50), alpha=a)
    b = c.p(0.58, 0.66)
    if b > 0:
        m = maskot()
        if m is not None:
            loncat = abs(math.sin(c.t * 5)) * 18
            se.tempel(img, m, b, (540 - m.width // 2, int(560 - loncat)))
        lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lap)
        sk = back_out((c.t / c.d - 0.58) / 0.1)
        w2 = 380 * sk
        dl.rounded_rectangle((540 - w2, 960, 540 + w2, 1090), 40, fill=(200, 52, 44, 245))
        dl.text((540, 1025), "NGOMONGIN SEJARAH", font=se.font("caption", int(56 * sk) + 1), fill=PUTIH, anchor="mm")
        dl.text((540, 1160), "Follow buat cerita berikutnya", font=se.font("ui", 42), fill=PUTIH, anchor="mm",
                stroke_width=4, stroke_fill=(0, 0, 0))
        se.tempel(img, lap, b)
    return img


ADEGAN = [
    Adegan("hook", "Kopi pertama di Jawa, mati kena banjir. Lagi rame Stasiun Klender Baru mau diganti jadi "
                   "Pondok Kopi? Nama itu ternyata nyimpen rahasia. Jawabannya di akhir.", a_hook, transisi=False),
    Adegan("yaman", "Dulu, sebagian besar kopi dunia datang dari Yaman, lewat pelabuhan Mokha di Yaman. Orang Eropa harus beli "
                    "dari sana.", a_yaman),
    Adegan("malabar", "Belanda nggak mau terus-terusan beli. Mereka pengin punya kebun sendiri. Tahun enam belas "
                      "sembilan puluh enam, VOC kirim bibit kopi dari Malabar, India, ke Batavia.", a_malabar),
    Adegan("banjir", "Bibitnya ditanam di kebun Kedawung, dekat Batavia. Tapi lalu datang gempa dan banjir. "
                     "Semua bibit mati.", a_banjir),
    Adegan("1699", "Tapi Belanda nggak nyerah. Dan di sinilah bagian paling gilanya. Tahun enam belas sembilan "
                   "puluh sembilan, bibit baru dikirim lagi dari Malabar. Kali ini, tumbuh!", a_1699, transisi=False),
    Adegan("amsterdam", "Pohon-pohon inilah nenek moyang kopi di seluruh Hindia Belanda. Tahun tujuh belas nol enam, "
                        "contoh kopi dan bibitnya sampai di kebun raya Amsterdam.", a_amsterdam),
    Adegan("priangan", "Lalu kebun kopi dibuka besar-besaran di Priangan. Rakyat diwajibkan menanam, hasilnya "
                       "disetor ke VOC. Sekitar tahun tujuh belas dua puluh lima, kopi Jawa menyalip kopi Yaman.",
           a_priangan),
    Adegan("payoff", "Terus, kebun kopi pertama di Batavia itu di mana? Konon, kawasannya sekarang kamu kenal "
                     "dengan nama... Pondok Kopi!", a_payoff),
    Adegan("java", "Bukan cuma itu. Saking terkenalnya kopi Jawa, orang Amerika sampai nyebut kopi dengan satu kata. "
                   "Java! Secangkir kopi pun disebut a cup of java.", a_java),
    Adegan("penutup", "Jadi, Pondok Kopi bukan sekadar nama stasiun. Itu jejak awal kopi Nusantara. Follow Ngomongin "
                      "Sejarah buat cerita berikutnya!", a_penutup),
]
