"""Shorts ±88 detik: Timnas putri kita pernah empat besar Asia.

PSSI bentuk timnas wanita (1975), Piala Asia Wanita Taipei 1977 (kalah 0-5 dari tuan rumah, menang 1-0 atas
wakil Jepang FC Jinnan, semifinal, peringkat 4), Galanita & Piala Kartini, Hong Kong 1986 (4 besar lagi),
mati suri (Galanita bubar 1993, absen Piala Asia 1989-2022, kalah 0-18 dari Australia), lalu trofi pertama:
juara Piala AFF Wanita 2024 (3-1 Kamboja, Vientiane), 49 tahun setelah dibentuk.

Tren: Garuda Pertiwi vs Bhutan, FIFA Women's Matchday di Kudus (29 November & 2 Desember 2026).
Visual: papan skor, siluet pemain (tanpa wajah), peta Asia dengan rute, bagan semifinal, piala, penutup maskot.
Waktu animasi di dalam adegan pakai fraksi durasi: ctx.p(0.2, 0.5).
"""

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

import peta_data as pd
import shorts_engine as se
from shorts_engine import MERAH, PUTIH, TINTA, W, H, Adegan, Kamera, Peta, back_out, clamp, lerp

NAMA_FILE = "timnas-putri-empat-besar-asia-shorts"
SUARA = "id-ID-ArdiNeural"
KECEPATAN = "+15%"
NADA = "-2Hz"
JUDUL = "GARUDA PERTIWI"

MASKOT = Path(__file__).resolve().parents[3] / "branding" / "maskot.png"
KUNING = (255, 214, 10)
GELAP = (10, 10, 20)
KREM = (247, 236, 208)
KREM_LABEL = (240, 225, 190)
HIJAU_TUA = (30, 110, 60)
HIJAU_LAP = (60, 135, 60)
BIRU = (30, 80, 150)
MERAH_TUA = (150, 30, 25)
MERAH_ID = (210, 35, 40)
EMAS = (235, 190, 60)
ABU = (70, 70, 80)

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

print("  menyiapkan peta Asia...")
ASIA = Peta(85, 135, -30, 45, 40, [], [(-7.2, 110.0, 0.5), (-2.0, 120.2, 0.6), (20.0, 103.0, 1.5), (25.0, 110.0, 2.0)],
            seed=42, darat=pd.SEMUA)
NUSA = Peta(98, 128, -20, 6, 72, [], [(-7.2, 110.0, 0.4), (-7.6, 112.6, 0.4), (-2.0, 120.2, 0.6)],
            seed=36, darat=pd.SEMUA)

JAKARTA = (-6.2, 106.8)
TAIPEI = (25.03, 121.56)
HONGKONG = (22.3, 114.17)
VIENTIANE = (17.97, 102.6)
KUDUS = (-6.8, 110.84)
BANDUNG = (-6.91, 107.61)
PEKALONGAN = (-6.89, 109.68)

print("  menyiapkan latar...")
LATAR = se.latar_tekstur(W, H, 42, warna=(222, 200, 155)).convert("RGBA")
LATAR_GELAP = LATAR.copy()
se.tint(LATAR_GELAP, (8, 12, 24), 0.68)


# ------------------------------------------------------------------ helper

def hdr(img, sub="", alpha=1.0):
    se.header(img, JUDUL, sub, alpha)


def muncul(c, a, lama=0.1):
    return back_out((c.t / c.d - a) / lama)


def cam(lat, lon, zoom):
    x, y = ASIA.px(lat, lon)
    return (x, y, zoom)


def cam_n(lat, lon, zoom):
    x, y = NUSA.px(lat, lon)
    return (x, y, zoom)


def layar(kamera, ll):
    return kamera.layar(*ASIA.px(*ll))


def label(d, xy, isi, uk=40, warna=TINTA, alpha=1.0, font="tangan"):
    se.teks(d, xy, isi, uk, warna, nama_font=font, stroke=5, stroke_warna=KREM_LABEL, alpha=alpha)


def titik_kota(d, x, y, nama, alpha=1.0, warna=(255, 200, 60), dy=50, uk=40, t=0.0, dx=0):
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    r = 15 + 3 * math.sin(t * 5)
    d.ellipse((x - r, y - r, x + r, y + r), fill=tuple(warna) + (a,), outline=PUTIH + (a,), width=4)
    label(d, (x + dx, y + dy), nama, uk, alpha=alpha)


def stempel(img, isi, cx, cy, s, uk=76, sudut=-8, warna=(210, 30, 30)):
    if s <= 0.01:
        return
    f = se.font("caption", uk)
    lw = int(f.getlength(isi)) + 80
    lap = Image.new("RGBA", (lw, uk + 90), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lap)
    dl.rounded_rectangle((10, 10, lw - 10, uk + 80), 22, fill=(247, 236, 208, 215), outline=tuple(warna) + (255,),
                         width=12)
    dl.text((lw / 2, (uk + 90) / 2), isi, font=f, fill=tuple(warna) + (255,), anchor="mm")
    lap = lap.rotate(sudut, Image.BICUBIC, expand=True)
    lap = lap.resize((max(1, int(lap.width * s)), max(1, int(lap.height * s))))
    se.tempel(img, lap, 1.0, (int(cx - lap.width // 2), int(cy - lap.height // 2)))


def pita(img, y, isi, warna_garis=(170, 30, 20), uk=54, alpha=1.0, x0=80, x1=1000, tinggi=110):
    if alpha <= 0.01:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lap)
    dl.rounded_rectangle((x0, y - tinggi / 2, x1, y + tinggi / 2), 30, fill=(247, 236, 208, 242),
                         outline=tuple(warna_garis) + (255,), width=6)
    se.tempel(img, lap, alpha)
    d = ImageDraw.Draw(img, "RGBA")
    se.teks(d, ((x0 + x1) / 2, y), isi, uk, warna_garis, nama_font="caption", alpha=alpha)


def papan_skor(img, cy, kiri, skor, kanan, alpha=1.0, s=1.0, sub="", menang="kiri"):
    """Papan skor gaya stadion lama. menang: 'kiri' | 'kanan' | None (warna skor)."""
    if alpha <= 0.01 or s <= 0.02:
        return
    w, h = 900, 190 + (50 if sub else 0)
    lap = Image.new("RGBA", (w + 30, h + 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    d.rounded_rectangle((14, 18, w + 14, h + 18), 26, fill=(0, 0, 0, 120))
    d.rounded_rectangle((0, 0, w, h), 26, fill=(22, 26, 34, 250), outline=(235, 190, 60, 255), width=7)
    d.rounded_rectangle((300, 28, 600, 160), 18, fill=(8, 10, 14, 255))
    fn = se.font("caption", 50 if max(len(kiri), len(kanan)) <= 9 else 40)
    d.text((155, 95), kiri, font=fn, fill=PUTIH, anchor="mm")
    d.text((745, 95), kanan, font=fn, fill=PUTIH, anchor="mm")
    warna = (255, 214, 10) if menang == "kiri" else ((255, 110, 90) if menang == "kanan" else PUTIH)
    d.text((450, 96), skor, font=se.font("caption", 92), fill=warna, anchor="mm")
    if sub:
        d.text((450, 205), sub, font=se.font("tangan", 32), fill=(235, 215, 170), anchor="mm")
    if s != 1.0:
        lap = lap.resize((max(1, int(lap.width * s)), max(1, int(lap.height * s))), Image.BICUBIC)
    se.tempel(img, lap, alpha, (int(540 - lap.width / 2), int(cy - lap.height / 2)))


def bola(d, x, y, r, putar=0.0, alpha=1.0):
    a = int(255 * alpha)
    d.ellipse((x - r, y - r, x + r, y + r), fill=(250, 250, 245, a), outline=(30, 30, 30, a), width=max(2, int(r / 12)))
    for k in range(5):
        u = putar + k * 2 * math.pi / 5
        px, py = x + math.cos(u) * r * 0.55, y + math.sin(u) * r * 0.55
        rr = r * 0.22
        d.ellipse((px - rr, py - rr, px + rr, py + rr), fill=(30, 30, 30, a))
    rr = r * 0.25
    d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(30, 30, 30, a))


def pemain(d, x, y, s=1.0, kaos=MERAH_ID, celana=PUTIH, alpha=1.0, langkah=0.0, kuncir=True):
    """Siluet pemain sepak bola putri tanpa wajah (kepala polos + kuncir rambut)."""
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    kulit = (60, 42, 30, a)
    rambut = (25, 18, 12, a)
    ay = math.sin(langkah) * 14 * s
    # kaki
    d.line((x - 8 * s, y - 40 * s, x - 14 * s - ay, y), fill=kulit, width=max(2, int(11 * s)))
    d.line((x + 8 * s, y - 40 * s, x + 14 * s + ay, y), fill=kulit, width=max(2, int(11 * s)))
    d.rounded_rectangle((x - 18 * s, y - 58 * s, x + 18 * s, y - 36 * s), int(5 * s) + 1, fill=tuple(celana) + (a,))
    # badan & lengan
    d.line((x - 18 * s, y - 100 * s, x - 30 * s + ay * 0.6, y - 64 * s), fill=kulit, width=max(2, int(9 * s)))
    d.line((x + 18 * s, y - 100 * s, x + 30 * s - ay * 0.6, y - 64 * s), fill=kulit, width=max(2, int(9 * s)))
    d.rounded_rectangle((x - 20 * s, y - 108 * s, x + 20 * s, y - 56 * s), int(8 * s) + 1, fill=tuple(kaos) + (a,))
    # kepala
    d.ellipse((x - 14 * s, y - 140 * s, x + 14 * s, y - 112 * s), fill=kulit)
    d.pieslice((x - 15 * s, y - 142 * s, x + 15 * s, y - 116 * s), 180, 360, fill=rambut)
    if kuncir:
        d.ellipse((x + 10 * s, y - 136 * s, x + 26 * s, y - 116 * s + ay * 0.2), fill=rambut)


def lapangan(img, box, alpha=1.0, garis=1.0):
    x0, y0, x1, y1 = box
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    d.rounded_rectangle((x0 + 8, y0 + 12, x1 + 8, y1 + 12), 18, fill=(0, 0, 0, 100))
    d.rounded_rectangle(box, 18, fill=HIJAU_LAP + (255,))
    for k in range(6):
        if k % 2 == 0:
            yy0 = y0 + (y1 - y0) * k / 6
            d.rectangle((x0 + 4, yy0, x1 - 4, yy0 + (y1 - y0) / 6), fill=(70, 150, 70, 255))
    g = int(255 * garis)
    p = 24
    d.rectangle((x0 + p, y0 + p, x1 - p, y1 - p), outline=(250, 250, 240, g), width=6)
    cy = (y0 + y1) / 2
    d.line((x0 + p, cy, x1 - p, cy), fill=(250, 250, 240, g), width=6)
    cx = (x0 + x1) / 2
    r = (x1 - x0) * 0.14
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(250, 250, 240, g), width=6)
    se.tempel(img, lap, alpha)


def piala(d, x, y, s=1.0, alpha=1.0):
    a = int(255 * alpha)
    emas = EMAS + (a,)
    gelap = (150, 110, 30, a)
    d.pieslice((x - 110 * s, y - 260 * s, x + 110 * s, y - 40 * s), 0, 180, fill=emas, outline=gelap, width=5)
    d.rectangle((x - 110 * s, y - 220 * s, x + 110 * s, y - 150 * s), fill=emas)
    d.arc((x - 170 * s, y - 210 * s, x - 70 * s, y - 110 * s), 90, 270, fill=gelap, width=max(3, int(14 * s)))
    d.arc((x + 70 * s, y - 210 * s, x + 170 * s, y - 110 * s), 270, 90, fill=gelap, width=max(3, int(14 * s)))
    d.rectangle((x - 18 * s, y - 45 * s, x + 18 * s, y + 20 * s), fill=emas)
    d.rounded_rectangle((x - 80 * s, y + 20 * s, x + 80 * s, y + 70 * s), int(8 * s) + 1, fill=gelap)


def konfeti(d, t, y0=620, y1=1350, n=50, seed=3, alpha=1.0):
    rng = random.Random(seed)
    for i in range(n):
        u = (t * 0.5 + rng.random()) % 1
        x = rng.uniform(100, 980) + math.sin(t * 3 + i) * 14
        y = y0 + u * (y1 - y0)
        warna = rng.choice([(255, 214, 10), (230, 50, 50), (250, 250, 240)])
        d.rectangle((x, y, x + 12, y + 18), fill=warna + (int(210 * alpha),))


def medali_angka(img, cx, cy, angka, s=1.0, alpha=1.0, t=0.0):
    """Medali besar berisi angka (peringkat)."""
    if alpha <= 0.01 or s <= 0.02:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    r = 190 * s
    # pita medali
    d.polygon([(cx - 120 * s, cy - 330 * s), (cx - 40 * s, cy - 330 * s), (cx + 10 * s, cy - r + 10),
               (cx - 60 * s, cy - r + 30)], fill=(210, 35, 40, 255))
    d.polygon([(cx + 120 * s, cy - 330 * s), (cx + 40 * s, cy - 330 * s), (cx - 10 * s, cy - r + 10),
               (cx + 60 * s, cy - r + 30)], fill=(245, 245, 240, 255))
    d.ellipse((cx - r + 10, cy - r + 14, cx + r + 10, cy + r + 14), fill=(0, 0, 0, 110))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=EMAS + (255,), outline=(150, 110, 30, 255), width=max(3, int(12 * s)))
    d.ellipse((cx - r * 0.78, cy - r * 0.78, cx + r * 0.78, cy + r * 0.78), outline=(250, 225, 140, 255),
              width=max(2, int(6 * s)))
    d.text((cx, cy + 6 * s), angka, font=se.font("caption", int(230 * s) + 1), fill=(120, 80, 15, 255), anchor="mm")
    # kilau
    k = (t * 0.7) % 1.6
    if k < 1:
        xx = cx - r + 2 * r * k
        d.line((xx - 40 * s, cy - r * 0.6, xx + 10 * s, cy + r * 0.6), fill=(255, 250, 220, 120), width=int(18 * s) + 1)
    se.tempel(img, lap, alpha)


def gawang(d, x, y, s=1.0, alpha=1.0):
    a = int(255 * alpha)
    d.rectangle((x - 200 * s, y - 130 * s, x + 200 * s, y), outline=(250, 250, 245, a), width=max(3, int(12 * s)))
    for i in range(1, 10):
        xx = x - 200 * s + i * 40 * s
        d.line((xx, y - 130 * s, xx, y), fill=(230, 230, 230, int(a * 0.5)), width=2)
    for j in range(1, 4):
        yy = y - 130 * s + j * 32 * s
        d.line((x - 200 * s, yy, x + 200 * s, yy), fill=(230, 230, 230, int(a * 0.5)), width=2)


# ------------------------------------------------------------------ adegan

def a_hook(c):
    img = LATAR_GELAP.copy()
    se.glow(img, 540, 860, 600, (230, 160, 40), 1.15 + 0.25 * math.sin(c.t * 4))
    d = ImageDraw.Draw(img, "RGBA")
    se.teks(d, (540, 400), "PERNAH 4 BESAR", 110, PUTIH, nama_font="caption", stroke=11, stroke_warna=GELAP)
    se.teks(d, (540, 515), "ASIA!", 120, KUNING, nama_font="caption", stroke=11, stroke_warna=GELAP)
    medali_angka(img, 540, 930, "4", 1.0, 1.0, c.t)
    d = ImageDraw.Draw(img, "RGBA")
    # pemain putri berlari di kiri-kanan medali
    for i, (x, arah) in enumerate([(200, 1), (880, -1)]):
        pemain(d, x + math.sin(c.t * 2 + i) * 10, 1170, 2.0, MERAH_ID, PUTIH, 1.0, c.t * 8 + i * 2)
    bola(d, 540 + math.sin(c.t * 2.5) * 260, 1150 - abs(math.sin(c.t * 5)) * 60, 32, putar=c.t * 4)
    se.teks(d, (540, 1235), "Piala Asia Wanita 1977 & 1986", 42, KREM, nama_font="tangan", stroke=5,
            stroke_warna=GELAP, alpha=c.p(0.0, 0.0001) * (1 - c.p(0.2, 0.24)))
    a = c.p(0.22, 0.3) * (1 - c.p(0.6, 0.64))
    if a > 0:
        se.kartu(img, 540, 1260, "Garuda Pertiwi vs Bhutan", "FIFA Matchday · Kudus, 29 Nov 2026", HIJAU_TUA,
                 alpha=a, tiang=False, skala=muncul(c, 0.22) * 1.25)
    a2 = c.p(0.64, 0.72)
    if a2 > 0:
        pita(img, 1265, "Piala pertama? 49 tahun kemudian!", uk=48, alpha=a2)
    return img


def a_1975(c):
    img = LATAR.copy()
    lapangan(img, (140, 640, 940, 1180), c.p(0.0, 0.08))
    d = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(4)
    for i in range(8):
        a = c.p(0.1 + i * 0.03, 0.16 + i * 0.03)
        x = 250 + (i % 4) * 195 + rng.uniform(-30, 30)
        y = 850 + (i // 4) * 230 + rng.uniform(-20, 20)
        pemain(d, x + math.sin(c.t * 2 + i) * 12, y, 1.4, MERAH_ID, PUTIH, a, c.t * 6 + i)
    bola(d, 540 + math.sin(c.t * 1.8) * 200, 930, 20, putar=c.t * 4)
    s = muncul(c, 0.0, 0.12)
    se.teks(d, (540, 470), "1975", int(150 * s) + 1, MERAH_TUA, nama_font="caption", stroke=8, stroke_warna=KREM)
    se.kartu(img, 540, 580, "PSSI bentuk timnas wanita", "", MERAH, alpha=c.p(0.05, 0.12), tiang=False,
             skala=muncul(c, 0.05))
    a2 = c.p(0.55, 0.62)
    if a2 > 0:
        se.kartu(img, 540, 1300, "2 tahun kemudian:", "langsung ke Piala Asia!", BIRU, alpha=a2, tiang=False,
                 skala=muncul(c, 0.55) * 1.2)
    hdr(img, "Awal mula")
    return img


def a_taipei(c):
    kamera = se.kamera_antara(cam(9.0, 113.0, 0.64), cam(9.0, 113.0, 0.68), c.p(0.0, 0.5))
    img = se.render_peta(ASIA, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    jx, jy = layar(kamera, JAKARTA)
    tx, ty = layar(kamera, TAIPEI)
    titik_kota(d, jx, jy, "Jakarta", 1.0, MERAH, t=c.t, dy=-50, dx=-90)
    k = c.p(0.05, 0.4)
    se.garis_putus(d, [(jx, jy), (jx + 160, (jy + ty) / 2 + 80), (tx, ty)], k, MERAH, tebal=7)
    titik_kota(d, tx, ty, "Taipei", c.p(0.35, 0.42), KUNING, t=c.t, dy=-55, dx=-40)
    se.kartu(img, 540, 450, "Piala Asia Wanita · Agustus 1977", "cuma 6 tim yang ikut", BIRU,
             alpha=c.p(0.1, 0.18), tiang=False, skala=muncul(c, 0.1))
    a = c.p(0.6, 0.68)
    if a > 0:
        se.tint(img, (8, 12, 24), 0.35 * a)
        papan_skor(img, 980, "TAIWAN", "5-0", "INDONESIA", a, muncul(c, 0.6), sub="laga pertama · 2 Agustus 1977",
                   menang="kanan")
    hdr(img, "Taipei, 1977")
    return img


def a_jepang(c):
    img = LATAR_GELAP.copy()
    lapangan(img, (100, 560, 980, 1200), 1.0)
    d = ImageDraw.Draw(img, "RGBA")
    gawang(d, 540, 700, 1.0)
    # bola meluncur masuk gawang
    k = c.p(0.12, 0.3)
    bx, by = lerp(380, 600, k), lerp(1120, 640, k)
    pemain(d, 360, 1180, 2.0, MERAH_ID, PUTIH, 1.0, c.t * 8 * (1 - k))
    pemain(d, 640 + math.sin(c.t * 3) * 20, 690, 1.3, (40, 70, 160), (20, 20, 40), 0.9, c.t * 5)
    bola(d, bx, by, 26, putar=c.t * 6)
    if k >= 1:
        se.glow(img, 600, 640, 260, (255, 220, 120), 0.8 * (1 - c.p(0.3, 0.5)))
        d = ImageDraw.Draw(img, "RGBA")
    papan_skor(img, 470, "INDONESIA", "1-0", "JEPANG", c.p(0.28, 0.34), muncul(c, 0.28),
               sub="5 Agustus 1977 · gol: Lantang")
    a2 = c.p(0.45, 0.52)
    if a2 > 0:
        se.kartu(img, 540, 1300, "Jepang diwakili klub FC Jinnan", "", ABU, alpha=a2, tiang=False,
                 skala=muncul(c, 0.45))
    stempel(img, "SEMIFINAL!", 540, 930, muncul(c, 0.75, 0.08) * 1.1, uk=90, sudut=-7)
    hdr(img, "Taipei, 1977")
    return img


def a_empat(c):
    img = LATAR.copy()
    d = ImageDraw.Draw(img, "RGBA")
    a = c.p(0.0, 0.06)
    se.panel(img, (70, 400, 1010, 900), alpha=a)
    d = ImageDraw.Draw(img, "RGBA")
    se.teks(d, (540, 460), "Babak gugur", 46, MERAH_TUA, nama_font="judul", alpha=a)
    baris = [("Semifinal", "Thailand 2-1 Indonesia", 0.05), ("Perebutan juara 3", "Singapura 2-0 Indonesia", 0.25)]
    for i, (j, isi, m) in enumerate(baris):
        aa = c.p(m, m + 0.07)
        y = 580 + i * 160
        se.teks(d, (540, y), j, 34, (110, 90, 70), nama_font="tangan", alpha=aa)
        se.teks(d, (540, y + 56), isi, 56, TINTA, nama_font="caption", alpha=aa)
    medali_angka(img, 540, 1150, "4", 0.75 * muncul(c, 0.42, 0.12), c.p(0.42, 0.48), c.t)
    d = ImageDraw.Draw(img, "RGBA")
    a3 = c.p(0.45, 0.52)
    if a3 > 0:
        se.teks(d, (540, 1330), "PERINGKAT 4 ASIA", 70, MERAH_TUA, nama_font="caption", stroke=6, stroke_warna=KREM,
                alpha=a3 * (1 - c.p(0.68, 0.72)))
    a4 = c.p(0.72, 0.78)
    if a4 > 0:
        pita(img, 1330, "Bagian paling serunya baru mulai…", uk=48, alpha=a4)
    hdr(img, "Taipei, 1977")
    return img


def a_galanita(c):
    kamera = se.kamera_antara(cam_n(-4.0, 109.0, 0.9), cam_n(-6.6, 108.9, 2.1), c.p(0.0, 0.35))
    img = se.render_peta(NUSA, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    kota = [("Jakarta", JAKARTA, 0, -55), ("Bandung", BANDUNG, 0, 55), ("Pekalongan", PEKALONGAN, 60, -55)]
    for i, (nama, ll, dx, dy) in enumerate(kota):
        x, y = kamera.layar(*NUSA.px(*ll))
        titik_kota(d, x, y, nama, c.p(0.3 + i * 0.06, 0.36 + i * 0.06), MERAH_ID, t=c.t, dx=dx, dy=dy, uk=38)
    a = c.p(0.0, 0.08)
    se.panel(img, (110, 400, 970, 590), alpha=a)
    d = ImageDraw.Draw(img, "RGBA")
    se.teks(d, (540, 460), "GALANITA · 1978", 64, MERAH_TUA, nama_font="caption", alpha=a)
    se.teks(d, (540, 535), "kompetisi sepak bola wanita", 38, TINTA, nama_font="tangan", alpha=c.p(0.05, 0.12))
    a2 = c.p(0.55, 0.62)
    if a2 > 0:
        se.tint(img, (8, 12, 24), 0.4 * a2)
        d = ImageDraw.Draw(img, "RGBA")
        piala(d, 540, 1150, 0.9 * muncul(c, 0.55, 0.12), a2)
        se.kartu(img, 540, 1310, "Piala Kartini · 1981", "Buana Putri vs Putri Priangan", MERAH, alpha=c.p(0.62, 0.7),
                 tiang=False, skala=muncul(c, 0.62))
    hdr(img, "Klub-klub putri bermunculan")
    return img


def a_1986(c):
    kamera = se.kamera_antara(cam(8.0, 110.0, 0.64), cam(15.0, 112.0, 0.9), c.p(0.0, 0.3))
    img = se.render_peta(ASIA, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    hx, hy = layar(kamera, HONGKONG)
    titik_kota(d, hx, hy, "Hong Kong", c.p(0.1, 0.16), KUNING, t=c.t, dy=-55)
    se.tint(img, (8, 12, 24), 0.4 * c.p(0.3, 0.38))
    se.kartu(img, 540, 450, "Piala Asia Wanita · Desember 1986", "", BIRU, alpha=c.p(0.05, 0.12), tiang=False,
             skala=muncul(c, 0.05))
    papan_skor(img, 720, "INDONESIA", "6-0", "NEPAL", c.p(0.32, 0.38), muncul(c, 0.32) * 0.9, menang="kiri")
    papan_skor(img, 950, "CINA", "9-0", "INDONESIA", c.p(0.6, 0.66), muncul(c, 0.6) * 0.9, sub="semifinal",
               menang="kanan")
    stempel(img, "4 BESAR LAGI!", 540, 1240, muncul(c, 0.15, 0.08) * 0.95 * (c.t / c.d > 0.15), uk=84, sudut=-6,
            warna=HIJAU_TUA)
    hdr(img, "Hong Kong, 1986")
    return img


def a_suri(c):
    img = LATAR_GELAP.copy()
    se.glow(img, 540, 850, 520, (90, 120, 200), 0.6)
    d = ImageDraw.Draw(img, "RGBA")
    se.teks(d, (540, 430), "MATI SURI", 110, (200, 200, 210), nama_font="caption", stroke=9, stroke_warna=GELAP,
            alpha=c.p(0.0, 0.05))
    a = c.p(0.08, 0.15)
    if a > 0:
        se.kartu(img, 540, 580, "1993: Galanita bubar", "", ABU, alpha=a, tiang=False, skala=muncul(c, 0.08))
    # garis waktu 1989 -> 2022
    x0, x1, y = 170, 910, 790
    k = c.p(0.28, 0.5)
    if c.p(0.25, 0.3) > 0:
        aa = c.p(0.25, 0.3)
        d.line((x0, y, lerp(x0, x1, k), y), fill=(200, 200, 210, int(255 * aa)), width=10)
        for x, th in [(x0, "1989"), (x1, "2022")]:
            if x == x1 and k < 1:
                continue
            d.ellipse((x - 18, y - 18, x + 18, y + 18), fill=(255, 214, 10, int(255 * aa)), outline=(0, 0, 0, 255), width=3)
            se.teks(d, (x, y + 60), th, 46, PUTIH, nama_font="caption", stroke=5, stroke_warna=GELAP, alpha=aa)
        se.teks(d, (540, y - 70), "33 tahun absen di Piala Asia", 44, KREM, nama_font="tangan", stroke=5,
                stroke_warna=GELAP, alpha=c.p(0.4, 0.48))
    a3 = c.p(0.62, 0.68)
    if a3 > 0:
        papan_skor(img, 1110, "AUSTRALIA", "18-0", "INDONESIA", a3, muncul(c, 0.62), sub="Piala Asia 2022 · Mumbai",
                   menang="kanan")
        stempel(img, "ADUH!", 860, 1290, muncul(c, 0.75, 0.08) * 0.7, uk=70, sudut=10)
    hdr(img, "1989 – 2022")
    return img


def a_juara(c):
    img = LATAR_GELAP.copy()
    se.glow(img, 540, 900, 560, (255, 200, 80), 1.0 + 0.2 * math.sin(c.t * 5))
    d = ImageDraw.Draw(img, "RGBA")
    a = c.p(0.0, 0.06)
    se.teks(d, (540, 420), "5 Desember 2024", 62, KUNING, nama_font="caption", stroke=8, stroke_warna=GELAP, alpha=a)
    se.teks(d, (540, 500), "Vientiane, Laos", 42, KREM, nama_font="tangan", stroke=5, stroke_warna=GELAP, alpha=a)
    papan_skor(img, 640, "INDONESIA", "3-1", "KAMBOJA", c.p(0.1, 0.16), muncul(c, 0.1) * 0.9, sub="final Piala AFF Wanita")
    s = muncul(c, 0.3, 0.14)
    if c.t / c.d > 0.3:
        piala(d, 540, 1130, 1.2 * s)
        konfeti(d, c.t, alpha=c.p(0.3, 0.36))
    a3 = c.p(0.58, 0.64)
    if a3 > 0:
        se.tint(img, (8, 12, 24), 0.65 * a3)
        d = ImageDraw.Draw(img, "RGBA")
        sk = muncul(c, 0.58, 0.12)
        se.teks(d, (540, 1000), "49 TAHUN", int(150 * sk) + 1, KUNING, nama_font="caption", stroke=10,
                stroke_warna=GELAP)
        se.teks(d, (540, 1120), "1975 → 2024: trofi pertama", 48, PUTIH, nama_font="caption", stroke=6,
                stroke_warna=GELAP, alpha=a3)
    hdr(img, "Akhirnya juara!")
    return img


_MASKOT = None


def maskot():
    global _MASKOT
    if _MASKOT is None and MASKOT.exists():
        m = Image.open(MASKOT).convert("RGBA").crop((140, 90, 940, 870))
        _MASKOT = m.resize((380, int(380 * m.height / m.width)), Image.LANCZOS)
    return _MASKOT


def a_penutup(c):
    img = LATAR_GELAP.copy()
    se.glow(img, 540, 960, 480, (230, 190, 90), 0.9)
    a = c.p(0.0, 0.08) * (1 - c.p(0.6, 0.64))
    if a > 0:
        se.panel(img, (90, 420, 990, 780), alpha=a)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 495), "Yang main di Kudus", 48, TINTA, nama_font="judul", alpha=a)
        se.teks(d, (540, 595), "nerusin cerita", 70, (170, 30, 20), nama_font="caption", alpha=c.p(0.1, 0.16) * a)
        se.teks(d, (540, 695), "sejak 1975", 48, TINTA, nama_font="judul", alpha=c.p(0.2, 0.26) * a)
        for i, x in enumerate([300, 540, 780]):
            pemain(d, x, 1180, 2.2, MERAH_ID, PUTIH, a, c.t * 6 + i)
        bola(d, 540 + math.sin(c.t * 2) * 200, 1200, 30, putar=c.t * 3, alpha=a)
    b = c.p(0.62, 0.7)
    if b > 0:
        m = maskot()
        if m is not None:
            loncat = abs(math.sin(c.t * 5)) * 18
            se.tempel(img, m, b, (540 - m.width // 2, int(560 - loncat)))
        lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lap)
        sk = back_out((c.t / c.d - 0.62) / 0.1)
        w2 = 380 * sk
        dl.rounded_rectangle((540 - w2, 960, 540 + w2, 1090), 40, fill=(200, 52, 44, 245))
        dl.text((540, 1025), "NGOMONGIN SEJARAH", font=se.font("caption", int(56 * sk) + 1), fill=PUTIH, anchor="mm")
        dl.text((540, 1160), "Follow buat cerita berikutnya", font=se.font("ui", 42), fill=PUTIH, anchor="mm",
                stroke_width=4, stroke_fill=(0, 0, 0))
        se.tempel(img, lap, b)
    return img


ADEGAN = [
    Adegan("hook", "Timnas putri kita pernah empat besar Asia. Lagi rame Garuda Pertiwi lawan Bhutan di Kudus? "
                   "Ceritanya lebih tua. Piala pertamanya, baru datang empat puluh sembilan tahun kemudian.",
           a_hook, transisi=False),
    Adegan("1975", "Tahun sembilan belas tujuh puluh lima, PSSI bentuk timnas wanita. "
                   "Dua tahun kemudian, langsung ke Piala Asia.", a_1975),
    Adegan("taipei", "Taipei, sembilan belas tujuh puluh tujuh. Cuma enam tim. "
                     "Laga pertama, kita dibantai tuan rumah, nol lima.", a_taipei),
    Adegan("jepang", "Tiga hari kemudian, Indonesia menang satu nol atas Jepang, yang diwakili klub. "
                     "Kita lolos semifinal!", a_jepang, transisi=False),
    Adegan("empat", "Semifinal kalah dua satu dari Thailand, rebutan juara tiga kalah dari Singapura. "
                    "Peringkat empat Asia! Tapi bagian paling serunya baru mulai.", a_empat),
    Adegan("galanita", "Tahun sembilan belas tujuh puluh delapan lahir Galanita, kompetisi sepak bola wanita. "
                       "Klub kayak Buana Putri dan Putri Priangan, rebutan Piala Kartini.", a_galanita),
    Adegan("1986", "Sembilan belas delapan puluh enam, di Hong Kong, kita lagi-lagi empat besar Asia. "
                   "Sempat bantai Nepal enam nol, walau di semifinal dihajar Cina, nol sembilan.", a_1986),
    Adegan("suri", "Habis itu, sepak bola putri kita mati suri. Galanita bubar sembilan belas sembilan puluh tiga. "
                   "Tiga puluh tiga tahun absen di Piala Asia. Pas balik, kalah nol delapan belas dari Australia.",
           a_suri),
    Adegan("juara", "Sampai akhirnya, Desember dua ribu dua puluh empat. Garuda Pertiwi kalahkan Kamboja "
                    "tiga satu, juara Piala AFF wanita. Trofi pertama, empat puluh sembilan tahun sejak dibentuk.", a_juara),
    Adegan("penutup", "Jadi, yang main di Kudus itu nerusin cerita panjang. "
                      "Dukung terus Garuda Pertiwi! Follow Ngomongin Sejarah buat cerita berikutnya!", a_penutup),
]
