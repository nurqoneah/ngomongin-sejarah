"""Shorts ±88 detik: Tahu lebih tua dari Majapahit. Asal-usul tahu, dari legenda Liu An sampai tahu Sumedang.

Hook: tahu lebih tua dari Majapahit → tren perajin tahu-tempe mogok produksi (harga kedelai naik, Des 2026)
→ open loop: tahu Sumedang terkenal gara-gara satu bupati, ceritanya di akhir → asal Tiongkok, legenda Liu An
(Dinasti Han) → nama dari Hokkian "tau-hu" → pedagang Fujian ke pelabuhan Jawa → re-hook: "tapi ini yang bikin
kaget" → Prasasti Watukura 902 M sudah menyebut tahu (Fadly Rahman), ± 400 tahun sebelum Majapahit (1293)
→ Kediri 1912: Bah Kacung, tahu takwa kuning kunyit → Sumedang: Ong Kino, anaknya Ong Bung Keng ± 1917
→ payoff: Bupati Pangeran Aria Soeria Atmadja mampir, memuji, menyarankan dijual → tahu Sumedang laris → penutup.

Tren: perajin tahu-tempe Jawa Barat mogok produksi serentak mulai 7 Des 2026 karena harga kedelai naik
(Bloomberg Technoz, 4 Des 2026).
Waktu animasi di dalam adegan pakai fraksi durasi: ctx.p(0.2, 0.5).
"""

import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import peta_data as pd
import shorts_engine as se
from shorts_engine import MERAH, PUTIH, TINTA, W, H, Adegan, Peta, back_out, clamp, ease, lerp

NAMA_FILE = "tahu-lebih-tua-dari-majapahit-shorts"
SUARA = "id-ID-ArdiNeural"
KECEPATAN = "+15%"
NADA = "-2Hz"
JUDUL = "ASAL-USUL TAHU"

MASKOT = Path(__file__).resolve().parents[3] / "branding" / "maskot.png"
KREM_LABEL = (240, 225, 190)
KUNING = (255, 210, 60)
COKLAT = (120, 80, 45)
MERAH_TUA = (150, 30, 25)
MERAH_BATA = (170, 75, 50)
BIRU_TUA = (25, 45, 95)
HIJAU_TUA = (25, 85, 40)
TAHU_PUTIH = (246, 240, 222)
TAHU_GARIS = (205, 192, 160)
TAHU_GORENG = (200, 135, 55)
TAHU_GORENG_GELAP = (140, 85, 30)
TAHU_KUNING = (240, 190, 50)
TAHU_KUNING_GELAP = (185, 135, 25)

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

JEPANG = [(41.5, 140.0), (40.0, 142.0), (36.0, 140.8), (34.6, 138.5), (33.5, 135.5), (34.3, 132.0), (35.5, 135.0),
          (37.5, 137.0), (39.5, 140.0)]
KOREA = [(38.6, 125.2), (37.7, 126.6), (35.0, 126.3), (34.7, 127.6), (35.2, 129.3), (37.5, 129.4), (38.6, 128.3)]

print("  menyiapkan peta Asia...")
ASIA = Peta(92, 150, -38, 44, 36, [], [(-2, 114, 1.5), (0, 101, 1.2), (14, 106, 2), (-2, 121, 1.2),
                                       (30, 104, 3), (36, 112, 3), (-7.4, 110.4, 0.5)],
            seed=50, darat=pd.SEMUA + [JEPANG, KOREA])
CINA = (32.0, 112.0)
FUJIAN = (25.5, 118.5)
JAWA_UTARA = (-6.9, 110.4)

print("  menyiapkan peta Jawa...")
JAWA = Peta(104.5, 115.5, -9.6, -5.2, 260, [], [(-7.0, 107.6, 0.35), (-7.5, 110.4, 0.3), (-7.3, 110.0, 0.25),
                                                  (-7.9, 112.9, 0.35), (-7.6, 111.6, 0.3), (-7.9, 112.3, 0.25)],
            seed=51, darat=[pd.JAWA, pd.SUMATRA, pd.BALI, pd.KALIMANTAN])
JATENG = (-7.45, 110.2)
KEDIRI = (-7.82, 112.01)
TROWULAN = (-7.56, 112.38)
SUMEDANG = (-6.86, 107.92)
CIREBON = (-6.72, 108.55)


def cam(peta, lat, lon, zoom):
    x, y = peta.px(lat, lon)
    return (x, y, zoom)


def layar(peta, kamera, ll):
    return kamera.layar(*peta.px(*ll))


def label(d, xy, isi, uk=40, warna=TINTA, alpha=1.0, font="tangan"):
    se.teks(d, xy, isi, uk, warna, nama_font=font, stroke=5, stroke_warna=KREM_LABEL, alpha=alpha)


def hdr(img, sub="", alpha=1.0):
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


def tahu(img, cx, cy, s, alpha=1.0, jenis="putih", seed=1):
    """Balok tahu isometrik sederhana. jenis: putih | goreng | kuning."""
    if alpha <= 0.01 or s < 4:
        return
    warna = {"putih": (TAHU_PUTIH, TAHU_GARIS), "goreng": (TAHU_GORENG, TAHU_GORENG_GELAP),
             "kuning": (TAHU_KUNING, TAHU_KUNING_GELAP)}[jenis]
    atas, gelap = warna
    sisi = tuple(int(v * 0.86) for v in atas)
    depan = tuple(int(v * 0.94) for v in atas)
    pad = int(s * 0.6) + 20
    lap = Image.new("RGBA", (int(s * 1.6) + pad * 2, int(s * 1.5) + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap, "RGBA")
    ox, oy = pad, pad + s * 0.35
    k = s * 0.35  # kedalaman isometrik
    # bayangan
    d.ellipse((ox - s * 0.05, oy + s * 0.85, ox + s * 1.45, oy + s * 1.2), fill=(0, 0, 0, 80))
    depan_box = [(ox, oy), (ox + s, oy), (ox + s, oy + s), (ox, oy + s)]
    atas_poly = [(ox, oy), (ox + k, oy - k), (ox + s + k, oy - k), (ox + s, oy)]
    sisi_poly = [(ox + s, oy), (ox + s + k, oy - k), (ox + s + k, oy + s - k), (ox + s, oy + s)]
    d.polygon(depan_box, fill=depan + (255,), outline=gelap + (255,))
    d.polygon(atas_poly, fill=atas + (255,), outline=gelap + (255,))
    d.polygon(sisi_poly, fill=sisi + (255,), outline=gelap + (255,))
    rng = random.Random(seed)
    if jenis == "putih":
        # jejak kain saring di permukaan atas
        for i in range(1, 6):
            f = i / 6
            d.line((ox + s * f, oy, ox + s * f + k, oy - k), fill=gelap + (110,), width=2)
        for _ in range(int(s / 5)):
            x = rng.uniform(ox + 6, ox + s - 6)
            y = rng.uniform(oy + 6, oy + s - 6)
            d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=gelap + (90,))
    else:
        # permukaan goreng berbintil
        for _ in range(int(s / 2.2)):
            x = rng.uniform(ox + 6, ox + s - 6)
            y = rng.uniform(oy + 6, oy + s - 6)
            r = rng.uniform(3, 8) * s / 200
            d.ellipse((x - r, y - r, x + r, y + r), fill=gelap + (120,))
        for _ in range(int(s / 4)):
            u, v = rng.random(), rng.random()
            x = ox + s * u + k * v
            y = oy - k * v
            r = rng.uniform(3, 7) * s / 200
            d.ellipse((x - r, y - r, x + r, y + r), fill=tuple(min(255, c + 30) for c in atas) + (160,))
    w = max(2, int(s / 45))
    d.line((ox, oy, ox + s, oy), fill=gelap + (255,), width=w)
    d.line((ox + s, oy, ox + s, oy + s), fill=gelap + (255,), width=w)
    se.tempel(img, lap, alpha, (int(cx - ox - (s + k) / 2), int(cy - oy - (s - k) / 2)))


def prasasti(img, cx, cy, w, h, alpha=1.0, teks="902 M", t=0.0):
    """Batu prasasti dengan baris aksara (garis-garis abstrak, bukan aksara asli)."""
    if alpha <= 0.01:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    d.rounded_rectangle((x0 + 14, y0 + 18, x1 + 14, y1 + 18), int(w * 0.18), fill=(0, 0, 0, 110))
    d.rounded_rectangle((x0, y0, x1, y1), int(w * 0.18), fill=(125, 118, 105, 255), outline=(60, 55, 48, 255),
                        width=6)
    rng = random.Random(7)
    for _ in range(40):
        x = rng.uniform(x0 + 20, x1 - 20)
        y = rng.uniform(y0 + 20, y1 - 20)
        r = rng.uniform(3, 10)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(105, 98, 88, 255))
    baris = 9
    for i in range(baris):
        y = y0 + h * 0.12 + i * h * 0.08
        x = x0 + w * 0.12
        while x < x1 - w * 0.14:
            pj = rng.uniform(12, 30) * w / 360
            d.arc((x, y - 10, x + pj, y + 10), 180, 360, fill=(60, 55, 48, 255), width=4)
            d.line((x + pj / 2, y, x + pj / 2, y + 12), fill=(60, 55, 48, 255), width=3)
            x += pj + 8
    if teks:
        se.glow(lap, cx, y0 + h * 0.86, w * 0.5, (255, 220, 120), 0.6 + 0.15 * math.sin(t * 4))
        d = ImageDraw.Draw(lap)
        d.text((cx, y0 + h * 0.86), teks, font=se.font("caption", int(w * 0.22)), fill=(255, 225, 140),
               anchor="mm", stroke_width=6, stroke_fill=(40, 30, 20))
    se.tempel(img, lap, alpha)


def gapura(d, cx, by, s=1.0, alpha=1.0):
    """Siluet gapura bata merah ala candi bentar (ilustratif)."""
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    for arah in (-1, 1):
        x_in = cx + arah * 40 * s
        x_out = cx + arah * 190 * s
        pts = [(x_in, by), (x_out, by)]
        for i in range(6):
            yy = by - (60 + i * 55) * s
            lebar = (150 - i * 22) * s
            pts_l = (x_in, yy, x_in + arah * lebar, yy + 55 * s)
            d.rectangle(_kotak(pts_l), fill=(MERAH_BATA[0], MERAH_BATA[1], MERAH_BATA[2], a),
                        outline=(110, 45, 30, a), width=3)
        d.rectangle(_kotak((x_in, by - 60 * s, x_out, by)), fill=(150, 65, 45, a), outline=(110, 45, 30, a),
                    width=3)
        d.polygon([(x_in, by - 390 * s), (x_in + arah * 30 * s, by - 430 * s), (x_in + arah * 18 * s, by - 380 * s)],
                  fill=(150, 65, 45, a))


def kapal_jung(d, x, y, s=1.0, alpha=1.0, t=0.0):
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    goyang = 4 * math.sin(t * 3)
    y = y + goyang
    d.polygon([(x - 70 * s, y - 18 * s), (x + 80 * s, y - 24 * s), (x + 55 * s, y + 10 * s), (x - 50 * s, y + 10 * s)],
              fill=(110, 60, 30, a), outline=(50, 25, 10, a))
    for i, (dx, tinggi) in enumerate([(-25, 95), (25, 120)]):
        mx = x + dx * s
        d.line((mx, y - 18 * s, mx, y - (18 + tinggi) * s), fill=(60, 35, 20, a), width=max(2, int(4 * s)))
        d.polygon([(mx + 4 * s, y - (22 + tinggi) * s), (mx + 48 * s, y - (12 + tinggi * 0.85) * s),
                   (mx + 44 * s, y - 28 * s), (mx + 4 * s, y - 26 * s)], fill=(195, 80, 50, a), outline=(90, 35, 20, a))
        for j in range(1, 4):
            yy = y - (26 + tinggi * j / 4) * s
            d.line((mx + 4 * s, yy, mx + 46 * s, yy + 4 * s), fill=(90, 35, 20, a), width=2)


def wajan(img, cx, cy, s=1.0, alpha=1.0, t=0.0, n_tahu=5):
    """Wajan berisi minyak panas dan tahu yang lagi digoreng."""
    if alpha <= 0.01:
        return
    d = ImageDraw.Draw(img, "RGBA")
    a = int(255 * alpha)
    # api
    for i in range(7):
        fx = cx - 150 * s + i * 50 * s
        tinggi = (50 + 25 * math.sin(t * 9 + i * 1.7)) * s
        d.polygon([(fx - 22 * s, cy + 150 * s), (fx, cy + 150 * s - tinggi), (fx + 22 * s, cy + 150 * s)],
                  fill=(255, 140 + 40 * (i % 2), 40, int(a * 0.9)))
    d.chord((cx - 300 * s, cy - 120 * s, cx + 300 * s, cy + 160 * s), 0, 180, fill=(45, 42, 40, a),
            outline=(20, 18, 16, a), width=6)
    d.ellipse((cx - 300 * s, cy - 40 * s, cx + 300 * s, cy + 40 * s), fill=(185, 140, 40, a),
              outline=(20, 18, 16, a), width=6)
    for arah in (-1, 1):
        d.rounded_rectangle(_kotak((cx + arah * 300 * s, cy - 14 * s, cx + arah * 360 * s, cy + 14 * s)), 10,
                            fill=(30, 28, 26, a))
    for i in range(n_tahu):
        tx = cx - 190 * s + i * (380 * s / max(1, n_tahu - 1))
        tahu(img, tx, cy - 30 * s, 70 * s, alpha, "goreng", seed=20 + i)
    d = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(3)
    for i in range(18):
        bx = cx + rng.uniform(-260, 260) * s
        fase = (t * 1.5 + rng.random()) % 1
        by = cy + rng.uniform(-20, 20) * s
        r = (4 + 6 * fase) * s
        d.ellipse((bx - r, by - r, bx + r, by + r), outline=(255, 240, 190, int(a * (1 - fase))), width=2)
    for i in range(3):
        bx = cx - 120 * s + i * 120 * s
        pts = [(bx + 16 * s * math.sin(t * 3 + i + k * 0.6), cy - 90 * s - k * 26 * s) for k in range(7)]
        d.line(pts, fill=(255, 255, 255, int(a * 0.5)), width=int(10 * s) + 1, joint="curve")


def payung(d, cx, cy, s=1.0, alpha=1.0, t=0.0):
    """Payung kebesaran (songsong) emas, lambang pejabat — tanpa sosok orang."""
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    d.line((cx, cy - 10 * s, cx, cy + 330 * s), fill=(90, 60, 20, a), width=max(3, int(10 * s)))
    d.pieslice((cx - 170 * s, cy - 120 * s, cx + 170 * s, cy + 120 * s), 180, 360, fill=(230, 180, 50, a),
               outline=(140, 95, 20, a), width=5)
    for i in range(9):
        fx = cx - 170 * s + i * 340 * s / 8
        d.ellipse((fx - 12 * s, cy - 6 * s, fx + 12 * s, cy + 18 * s), fill=(200, 145, 30, a))
    d.arc((cx - 120 * s, cy - 85 * s, cx + 120 * s, cy + 85 * s), 180, 360, fill=(150, 30, 25, a), width=6)
    d.ellipse((cx - 14 * s, cy - 140 * s, cx + 14 * s, cy - 112 * s), fill=(230, 180, 50, a))


def label_mogok(img, cx, cy, alpha=1.0, skala=1.0):
    if alpha <= 0.01 or skala <= 0.01:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    w, h = 820 * skala, 180 * skala
    d.rounded_rectangle((cx - w / 2 + 8, cy - h / 2 + 10, cx + w / 2 + 8, cy + h / 2 + 10), 22, fill=(0, 0, 0, 110))
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 22, fill=(255, 245, 220, 255),
                        outline=(190, 30, 25, 255), width=7)
    d.text((cx, cy - 40 * skala), "PERAJIN TAHU-TEMPE", font=se.font("judul", int(40 * skala) + 1), fill=TINTA,
           anchor="mm")
    d.text((cx, cy + 32 * skala), "MOGOK PRODUKSI", font=se.font("caption", int(64 * skala) + 1),
           fill=(190, 30, 25), anchor="mm")
    se.tempel(img, lap, alpha)


def label_kedelai(img, cx, cy, alpha=1.0, skala=1.0):
    if alpha <= 0.01 or skala <= 0.01:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    w, h = 560 * skala, 110 * skala
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 22, fill=(190, 30, 25, 245),
                        outline=(255, 245, 220, 255), width=5)
    d.text((cx - 30 * skala, cy), "HARGA KEDELAI", font=se.font("caption", int(48 * skala) + 1), fill=PUTIH,
           anchor="mm")
    ax, ay = cx + 225 * skala, cy
    d.polygon([(ax, ay - 38 * skala), (ax + 26 * skala, ay), (ax + 10 * skala, ay), (ax + 10 * skala, ay + 34 * skala),
               (ax - 10 * skala, ay + 34 * skala), (ax - 10 * skala, ay), (ax - 26 * skala, ay)], fill=PUTIH + (255,))
    se.tempel(img, lap, alpha)


def kunyit(d, x, y, s=1.0, alpha=1.0):
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    for i, (dx, dy, sud) in enumerate([(0, 0, 10), (50, -20, -25), (-45, -15, 30)]):
        cx, cy = x + dx * s, y + dy * s
        L = 60 * s
        ex, ey = cx + L * math.cos(math.radians(sud)), cy - L * math.sin(math.radians(sud))
        d.line((cx, cy, ex, ey), fill=(190, 120, 40, a), width=int(26 * s))
        d.ellipse((ex - 13 * s, ey - 13 * s, ex + 13 * s, ey + 13 * s), fill=(190, 120, 40, a))
        d.ellipse((cx - 13 * s, cy - 13 * s, cx + 13 * s, cy + 13 * s), fill=(235, 150, 20, a))


# ------------------------------------------------------------------ adegan


def a_hook(c):
    img = _langit((22, 12, 8), (70, 40, 20))
    se.glow(img, 540, 1000, 460, (255, 200, 110), 0.55 + 0.1 * math.sin(c.t * 4))
    d = ImageDraw.Draw(img, "RGBA")
    gapura(d, 900, 1180, 0.6, 0.6)
    label(d, (900, 880), "Majapahit · 1293", 32, alpha=0.9)
    prasasti(img, 360, 990, 330, 470, 1.0, "902 M", c.t)
    s0 = 1.0 + 0.04 * math.sin(c.t * 5)
    tahu(img, 640, 1240, 180 * s0, 1.0, "putih", seed=2)
    d = ImageDraw.Draw(img, "RGBA")
    a_teks = 1 - c.p(0.2, 0.24)
    besar(d, (540, 470), "TAHU", 150, KUNING, alpha=a_teks, stroke=11)
    besar(d, (540, 610), "LEBIH TUA DARI", 96, PUTIH, alpha=a_teks, stroke=10)
    besar(d, (540, 730), "MAJAPAHIT", 120, KUNING, alpha=a_teks, stroke=10)
    # nempel tren
    a = c.p(0.22, 0.27) * (1 - c.p(0.43, 0.46))
    label_mogok(img, 540, 520, a, skl(c, 0.22))
    a2 = c.p(0.33, 0.38) * (1 - c.p(0.43, 0.46))
    label_kedelai(img, 540, 700, a2, skl(c, 0.33))
    a3 = c.p(0.45, 0.49) * (1 - c.p(0.62, 0.66))
    if a3 > 0:
        s3 = back_out((c.t / c.d - 0.45) / 0.1)
        besar(d, (540, 560), "1.000+ TAHUN", int(130 * s3) + 1, KUNING, alpha=a3, stroke=11)
        se.teks(d, (540, 690), "nemenin lauk kita", 50, PUTIH, nama_font="caption", stroke=6,
                stroke_warna=(25, 15, 5), alpha=a3)
    a4 = c.p(0.64, 0.68)
    if a4 > 0:
        besar(d, (540, 520), "TAHU SUMEDANG?", 110, KUNING, alpha=a4, stroke=10)
        se.teks(d, (540, 640), "terkenal gara-gara 1 bupati", 50, PUTIH, nama_font="caption", stroke=6,
                stroke_warna=(25, 15, 5), alpha=a4)
        pita_teks(img, 790, "Ceritanya di akhir…", alpha=c.p(0.86, 0.9), uk=52)
    hdr(img, "Lagi rame: perajin tahu-tempe mogok", alpha=c.p(0.85, 0.95))
    return img


def a_cina(c):
    kamera = se.kamera_antara(cam(ASIA, 26.0, 112.0, 1.0), cam(ASIA, 26.0, 112.0, 1.08), ease(c.p(0.0, 1.0)))
    img = se.render_peta(ASIA, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    xc, yc = layar(ASIA, kamera, CINA)
    label(d, (xc, yc + 100), "TIONGKOK", 70, alpha=c.p(0.0, 0.08))
    titik_merah(d, xc, yc, c.t, c.p(0.0, 0.08), r=16)
    tahu(img, xc, yc + 300, 130 * skl(c, 0.05), c.p(0.05, 0.12), "putih", seed=3)
    se.kartu(img, 540, 930, "Pangeran Liu An", "Dinasti Han · ± 2.000 tahun lalu", COKLAT,
             alpha=c.p(0.38, 0.44), tiang=False, skala=skl(c, 0.38))
    d = ImageDraw.Draw(img, "RGBA")
    a = c.p(0.82, 0.86)
    if a > 0:
        s = back_out((c.t / c.d - 0.82) / 0.12)
        sud = -12
        lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lap)
        dl.rounded_rectangle((300, 1110, 780, 1250), 18, outline=(200, 30, 25, 255), width=10)
        dl.text((540, 1180), "LEGENDA", font=se.font("caption", 88), fill=(200, 30, 25), anchor="mm")
        lap = lap.rotate(sud + 8 * (1 - clamp(s)), center=(540, 1180), resample=Image.BICUBIC)
        se.tempel(img, lap, a)
    hdr(img, "Dari mana tahu berasal?")
    return img


def a_nama(c):
    img = se.latar_tekstur(W, H, 50, warna=(222, 200, 155)).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    se.kartu(img, 540, 470, "bahasa Hokkian", "", COKLAT, alpha=c.p(0.0, 0.08), tiang=False, skala=skl(c, 0.0))
    d = ImageDraw.Draw(img, "RGBA")
    k = c.p(0.74, 0.8)
    a1 = 1 - k
    besar(d, (540, 660), "TAU-HU", 170, MERAH_TUA, alpha=c.p(0.24, 0.3) * a1, stroke=8, sw=(255, 245, 220))
    se.teks(d, (540, 790), "tau = kacang", 54, TINTA, nama_font="judul", alpha=c.p(0.52, 0.58) * a1)
    if k > 0:
        s = back_out((c.t / c.d - 0.74) / 0.12)
        besar(d, (540, 680), "TAHU", int(190 * s) + 1, KUNING, alpha=k, stroke=11)
        se.teks(d, (540, 820), "di lidah kita", 54, TINTA, nama_font="judul", alpha=k)
    tahu(img, 540, 1110, 220, c.p(0.05, 0.12), "putih", seed=4)
    hdr(img, "Asal namanya")
    return img


def a_jalur(c):
    kamera = se.kamera_antara(cam(ASIA, 18.0, 114.0, 0.85), cam(ASIA, 6.0, 114.0, 0.85), ease(c.p(0.1, 0.9)))
    img = se.render_peta(ASIA, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    xf, yf = layar(ASIA, kamera, FUJIAN)
    xj, yj = layar(ASIA, kamera, JAWA_UTARA)
    jalur = [(xf, yf), (xf - 30, yf + 150), (xf - 140, yf + 330), ((xf + xj) / 2 - 60, (yf + yj) / 2 + 60),
             (xj + 40, yj - 120), (xj, yj)]
    jalur = se.halus(jalur, 3)
    k = c.p(0.1, 0.55)
    se.garis_putus(d, jalur, k, MERAH_TUA, tebal=6)
    titik_merah(d, xf, yf, c.t, c.p(0.0, 0.08), r=14)
    label(d, (xf + 90, yf - 50), "FUJIAN", 54, alpha=c.p(0.0, 0.08))
    if k > 0.02:
        (x, y), _ = se.titik_di_jalur(jalur, k)
        kapal_jung(d, x, y, 0.8, 1.0, c.t)
    a = c.p(0.5, 0.56)
    if a > 0:
        titik_merah(d, xj, yj, c.t, a, r=14)
        label(d, (xj - 20, yj + 70), "JAWA", 60, alpha=a)
        tahu(img, xj + 190, yj - 60, 110 * skl(c, 0.5), a, "putih", seed=5)
    se.kartu(img, 540, 1290, "Pedagang Tionghoa", "resep ikut menyeberang", COKLAT, alpha=c.p(0.2, 0.26),
             tiang=False, skala=skl(c, 0.2))
    hdr(img, "Ikut kapal dagang")
    return img


def a_prasasti(c):
    kamera = se.kamera_antara(cam(JAWA, -7.3, 110.0, 0.42), cam(JAWA, -7.45, 110.6, 0.5), ease(c.p(0.2, 1.0)))
    img = se.render_peta(JAWA, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    label(d, (540, 640), "MATARAM KUNO", 54, alpha=c.p(0.46, 0.5) * (1 - c.p(0.7, 0.74)))
    a1 = c.p(0.22, 0.28) * (1 - c.p(0.7, 0.74))
    prasasti(img, 540, 920, 300 * skl(c, 0.22), 420 * skl(c, 0.22), a1, "902 M", c.t)
    se.kartu(img, 540, 1250, "Prasasti Watukura", "sudah menyebut kata \"tahu\"", COKLAT, alpha=a1, tiang=False,
             skala=skl(c, 0.3))
    # garis waktu
    a2 = c.p(0.72, 0.76)
    if a2 > 0:
        se.panel(img, (80, 430, 1000, 1000), alpha=a2)
        d = ImageDraw.Draw(img, "RGBA")
        x0, x1, y = 200, 860, 740
        k = ease(c.p(0.74, 0.86))
        d.line((x0, y, lerp(x0, x1, k), y), fill=MERAH_TUA + (int(255 * a2),), width=10)
        d.ellipse((x0 - 22, y - 22, x0 + 22, y + 22), fill=(120, 110, 95, int(255 * a2)), outline=TINTA + (255,),
                  width=4)
        se.teks(d, (x0 + 10, y - 90), "902", 70, TINTA, nama_font="caption", alpha=a2)
        se.teks(d, (x0 + 10, y + 70), "tahu", 44, TINTA, nama_font="judul", alpha=a2)
        if k > 0.98:
            d.ellipse((x1 - 22, y - 22, x1 + 22, y + 22), fill=MERAH_BATA + (int(255 * a2),), outline=TINTA + (255,),
                      width=4)
            se.teks(d, (x1 - 10, y - 90), "1293", 70, TINTA, nama_font="caption", alpha=a2)
            se.teks(d, (x1 - 10, y + 70), "Majapahit", 44, TINTA, nama_font="judul", alpha=a2)
        a3 = c.p(0.86, 0.9)
        s3 = back_out((c.t / c.d - 0.86) / 0.12)
        besar(d, (540, 560), "± 400 TAHUN", int(84 * s3) + 1, MERAH_TUA, alpha=a3, stroke=6, sw=(255, 245, 220))
        se.teks(d, (540, 900), "lebih dulu!", 52, MERAH_TUA, nama_font="caption", alpha=a3)
    # re-hook di awal adegan
    r = 1 - c.p(0.18, 0.24)
    if r > 0:
        overlay_gelap(img, r, (12, 8, 6, 255))
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 720), "TAPI INI YANG", 110, PUTIH, alpha=r)
        besar(d, (540, 860), "BIKIN KAGET…", 120, KUNING, alpha=r)
    hdr(img, "Bukti tertua di Jawa", alpha=c.p(0.2, 0.28))
    return img


def a_kediri(c):
    kamera = se.kamera_antara(cam(JAWA, -7.5, 111.0, 0.45), cam(JAWA, -8.6, 112.0, 0.75), ease(c.p(0.0, 0.45)))
    img = se.render_peta(JAWA, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    xk, yk = layar(JAWA, kamera, KEDIRI)
    a = c.p(0.2, 0.28)
    titik_merah(d, xk, yk, c.t, a, r=16)
    label(d, (xk, yk + 70), "Kediri", 60, alpha=a)
    a0 = c.p(0.0, 0.08) * (1 - c.p(0.3, 0.35))
    s0 = back_out((c.t / c.d) / 0.12)
    besar(d, (540, 560), "1912", int(150 * s0) + 1, (255, 225, 150), alpha=a0)
    se.kartu(img, 540, 470, "Bah Kacung", "Lauw Soen Hok · Kediri", COKLAT, alpha=c.p(0.32, 0.38), tiang=False,
             skala=skl(c, 0.32))
    a2 = c.p(0.5, 0.56)
    if a2 > 0:
        se.panel(img, (110, 570, 970, 930), alpha=a2)
        d = ImageDraw.Draw(img, "RGBA")
        kunyit(d, 280, 790, 1.1, a2)
        se.garis_putus(d, [(380, 780), (520, 780)], c.p(0.56, 0.66), COKLAT, tebal=6)
        jenis = "kuning" if c.p(0.62, 0.66) > 0.5 else "putih"
        tahu(img, 740, 790, 160, a2, jenis, seed=6)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 630), "direbus pakai kunyit", 40, TINTA, nama_font="judul", alpha=a2)
    a3 = c.p(0.8, 0.85)
    if a3 > 0:
        s3 = back_out((c.t / c.d - 0.8) / 0.12)
        besar(d, (540, 1330), "TAHU TAKWA", int(100 * s3) + 1, KUNING, alpha=a3)
    hdr(img, "Kediri, Jawa Timur")
    return img


def a_sumedang(c):
    kamera = se.kamera_antara(cam(JAWA, -7.0, 108.6, 0.55), cam(JAWA, -6.85, 108.25, 0.9), ease(c.p(0.0, 0.5)))
    img = se.render_peta(JAWA, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    xc, yc = layar(JAWA, kamera, CIREBON)
    xs, ys = layar(JAWA, kamera, SUMEDANG)
    a = c.p(0.0, 0.1)
    d.ellipse((xc - 12, yc - 12, xc + 12, yc + 12), fill=TINTA + (int(255 * a),))
    label(d, (xc + 40, yc - 60), "Pelabuhan Cirebon", 42, alpha=a)
    k = c.p(0.12, 0.4)
    se.garis_putus(d, se.halus([(xc, yc), (xc - 120, yc + 30), (xs + 60, ys - 40), (xs, ys)], 3), k, MERAH_TUA,
                   tebal=6)
    a2 = c.p(0.35, 0.42)
    titik_merah(d, xs, ys, c.t, a2, r=16)
    label(d, (xs - 20, ys + 70), "Sumedang", 62, alpha=a2)
    se.kartu(img, 540, 960, "Ong Kino", "imigran Tionghoa · awal 1900-an", COKLAT,
             alpha=c.p(0.22, 0.28), tiang=False, skala=skl(c, 0.22))
    se.kartu(img, 540, 1110, "Ong Bung Keng", "anaknya · ± 1917", COKLAT, alpha=c.p(0.7, 0.76), tiang=False,
             skala=skl(c, 0.7))
    a3 = c.p(0.42, 0.5)
    if a3 > 0:
        tahu(img, 760, 1260, 120 * skl(c, 0.42), a3, "goreng", seed=7)
        tahu(img, 910, 1280, 120 * skl(c, 0.46), a3, "goreng", seed=8)
    hdr(img, "Sumedang, Jawa Barat")
    return img


def a_bupati(c):
    img = _langit((60, 35, 18), (25, 14, 8))
    se.glow(img, 540, 1080, 460, (255, 190, 90), 0.5)
    d = ImageDraw.Draw(img, "RGBA")
    a0 = 1 - c.p(0.14, 0.18)
    if a0 > 0:
        besar(d, (540, 560), "NAH,", 140, PUTIH, alpha=a0)
        besar(d, (540, 710), "INI DIA!", 140, KUNING, alpha=a0)
    wajan(img, 540, 1130, 0.95, 1.0, c.t)
    d = ImageDraw.Draw(img, "RGBA")
    # payung kebesaran datang dari kiri
    k = ease(c.p(0.16, 0.34))
    payung(d, lerp(-200, 170, k), 820, 0.8, c.p(0.16, 0.2), c.t)
    se.kartu(img, 600, 500, "Pangeran Aria Soeria Atmadja", "Bupati Sumedang · 1882–1919", BIRU_TUA,
             alpha=c.p(0.2, 0.26) * (1 - c.p(0.55, 0.58)), tiang=False, skala=skl(c, 0.2))
    a2 = c.p(0.58, 0.62) * (1 - c.p(0.81, 0.84))
    if a2 > 0:
        se.panel(img, (330, 610, 1000, 840), alpha=a2)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (665, 680), "nyicip, lalu memuji rasanya", 40, TINTA, nama_font="judul", alpha=a2)
        se.teks(d, (665, 770), "→ disarankan dijual", 44, MERAH_TUA, nama_font="caption", alpha=a2)
    a3 = c.p(0.83, 0.87)
    if a3 > 0:
        overlay_gelap(img, a3 * 0.35)
        d = ImageDraw.Draw(img, "RGBA")
        s3 = back_out((c.t / c.d - 0.83) / 0.12)
        besar(d, (540, 560), "TAHU SUMEDANG", int(110 * s3) + 1, KUNING, alpha=a3)
        besar(d, (540, 690), "LARIS!", int(130 * s3) + 1, PUTIH, alpha=a3)
    hdr(img, "Konon, kisahnya begini")
    return img


_MASKOT = None


def maskot():
    global _MASKOT
    if _MASKOT is None and MASKOT.exists():
        m = Image.open(MASKOT).convert("RGBA").crop((140, 90, 940, 870))
        _MASKOT = m.resize((380, int(380 * m.height / m.width)), Image.LANCZOS)
    return _MASKOT


def a_penutup(c):
    img = _langit((60, 45, 25), (18, 12, 6))
    se.glow(img, 540, 800, 480, (230, 190, 110), 0.4)
    a = c.p(0.02, 0.1) * (1 - c.p(0.68, 0.72))
    if a > 0:
        tahu(img, 360, 1010, 190, a, "putih", seed=12)
        tahu(img, 640, 1050, 170, a, "goreng", seed=13)
        tahu(img, 850, 990, 130, a, "kuning", seed=14)
        se.panel(img, (90, 420, 990, 700), alpha=a)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 500), "Lauk sederhana", 50, TINTA, nama_font="judul", alpha=a)
        se.teks(d, (540, 600), "udah nemenin kita 1.000+ tahun", 40, MERAH_TUA, alpha=a)
    b = c.p(0.72, 0.78)
    if b > 0:
        m = maskot()
        if m is not None:
            loncat = abs(math.sin(c.t * 5)) * 18
            se.tempel(img, m, b, (540 - m.width // 2, int(560 - loncat)))
        lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lap)
        sk = back_out((c.t / c.d - 0.72) / 0.1)
        w2 = 380 * sk
        dl.rounded_rectangle((540 - w2, 960, 540 + w2, 1090), 40, fill=(200, 52, 44, 245))
        dl.text((540, 1025), "NGOMONGIN SEJARAH", font=se.font("caption", int(56 * sk) + 1), fill=PUTIH, anchor="mm")
        dl.text((540, 1160), "Follow buat cerita berikutnya", font=se.font("ui", 42), fill=PUTIH, anchor="mm",
                stroke_width=4, stroke_fill=(0, 0, 0))
        se.tempel(img, lap, b)
    return img


ADEGAN = [
    Adegan("hook", "Tahu lebih tua dari Majapahit. Beneran. Lagi rame perajin tahu tempe mogok gara-gara kedelai "
                   "mahal? Padahal tahu udah nemenin lauk kita seribu tahun lebih. Dan tahu Sumedang? Terkenal "
                   "gara-gara satu bupati. Ceritanya di akhir.", a_hook, transisi=False),
    Adegan("cina", "Asalnya dari Tiongkok. Konon, tahu ditemukan Pangeran Liu An dari Dinasti Han, dua ribu tahun "
                   "lalu. Tapi itu cuma legenda.", a_cina),
    Adegan("nama", "Namanya juga dari sana. Orang Hokkian nyebutnya tau hu. Tau artinya kacang. Di lidah kita, "
                   "jadi tahu.", a_nama),
    Adegan("jalur", "Pedagang Tionghoa dari Fujian udah lama bolak-balik ke pelabuhan Jawa. Dan resep tahu ikut "
                    "nyebrang.", a_jalur),
    Adegan("prasasti", "Tapi ini yang bikin kaget. Prasasti Watukura, tahun sembilan ratus dua, zaman Mataram Kuno, "
                       "udah nyebut tahu. Itu hampir empat ratus tahun sebelum Majapahit berdiri.", a_prasasti),
    Adegan("kediri", "Tahun seribu sembilan ratus dua belas, di Kediri, Bah Kacung bikin tahu yang direbus pakai "
                     "kunyit sampai kuning. Namanya tahu takwa.", a_kediri),
    Adegan("sumedang", "Di Sumedang, imigran Tionghoa bernama Ong Kino bikin tahu sejak awal seribu sembilan "
                       "ratusan. Lalu diterusin anaknya, Ong Bung Keng.", a_sumedang),
    Adegan("bupati", "Nah, ini dia. Konon, Bupati Sumedang, Pangeran Aria Soeria Atmadja, mampir dan nyicip tahu "
                     "yang lagi digoreng. Beliau memuji rasanya, dan nyaranin buat dijual. Sejak itu, tahu Sumedang "
                     "makin laris.", a_bupati),
    Adegan("penutup", "Jadi kalau minggu ini tahu susah dicari, inget: lauk sederhana ini udah nemenin kita lebih "
                      "dari seribu tahun. Follow Ngomongin Sejarah buat cerita berikutnya!", a_penutup),
]
