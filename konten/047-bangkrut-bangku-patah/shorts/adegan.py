"""Shorts ±88 detik: Bangkrut = bangku patah? Asal-usul kata bank & bangkrut, dan bank pertama di Nusantara (Bank van Leening 1746).

Hook: kata "bangkrut" asalnya dari bangku patah → tren Hari Bank Internasional (4 Des) → open loop: bank pertama di
Nusantara mirip tempat yang kamu kenal → Italia abad pertengahan, penukar uang di balik meja/bangku (banca) → lahir kata
"bank" → kalau gagal bayar, konon bangkunya dipatahkan: banca rotta → lewat Prancis & Belanda (bankroet) jadi "bangkrut"
→ re-hook → bank tertua yang masih jalan: Siena 1472, awalnya lembaga amal pinjaman dengan jaminan barang → VOC, Batavia
1746 → payoff: Bank van Leening = pinjam uang dengan jaminan barang, persis pegadaian → usaha gadai terus hidup sampai
pegadaian negara pertama di Sukabumi 1901.

Tren: Hari Bank Internasional (PBB, resolusi 74/245), 4 Desember 2026.
Visual: ilustrasi bangku/meja penukar uang, peta Italia & Nusantara bergaya perkamen, koin, kartu nama.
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

NAMA_FILE = "bangkrut-bangku-patah-shorts"
SUARA = "id-ID-ArdiNeural"
KECEPATAN = "+15%"
NADA = "-2Hz"
JUDUL = "BANGKRUT & BANK"

MASKOT = Path(__file__).resolve().parents[3] / "branding" / "maskot.png"
KREM_LABEL = (240, 225, 190)
BIRU = (30, 80, 150)
HIJAU_TUA = (40, 80, 50)
KUNING = (255, 210, 60)
MERAH_TUA = (150, 30, 25)
COKLAT = (120, 90, 50)
EMAS = (225, 180, 60)
PERAK = (200, 200, 205)
TEMBAGA = (190, 110, 60)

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

# Garis pantai Eropa selatan & Afrika utara, disederhanakan (bukan peta presisi).
EROPA = [(43.8, 7.5), (44.4, 8.9), (44.1, 9.8), (43.6, 10.3), (42.9, 10.5), (42.4, 11.2), (41.9, 12.2), (41.2, 13.6),
         (40.8, 14.2), (40.6, 14.9), (40.0, 15.6), (39.0, 16.1), (38.2, 15.6), (37.9, 15.7), (38.4, 16.5),
         (39.0, 17.1), (39.6, 16.6), (40.1, 16.6), (40.5, 17.2), (40.1, 18.0), (39.8, 18.4), (40.6, 18.0),
         (41.1, 17.0), (41.6, 16.0), (41.9, 15.5), (42.5, 14.3), (43.5, 13.6), (44.0, 12.6), (44.8, 12.3),
         (45.4, 12.3), (45.7, 13.1), (45.5, 13.6), (44.9, 14.0), (44.0, 15.3), (43.5, 16.4), (42.6, 18.1),
         (41.9, 19.4), (40.4, 19.4), (39.5, 20.2), (38.3, 21.3), (37.0, 21.6), (36.5, 22.5), (38.0, 23.8),
         (40.0, 23.0), (40.8, 24.5), (41.0, 26.5), (56.0, 26.5), (56.0, -1.0), (43.4, 3.5), (43.2, 5.2), (43.5, 7.0)]
SISILIA = [(38.3, 12.5), (38.2, 15.6), (36.7, 15.1), (37.1, 14.0), (37.6, 12.6)]
SARDINIA = [(41.2, 9.2), (40.0, 9.8), (39.0, 9.5), (39.0, 8.4), (40.9, 8.2)]
KORSIKA = [(43.0, 9.4), (42.0, 9.5), (41.4, 9.2), (42.0, 8.6), (42.9, 8.7)]
AFRIKA_UTARA = [(37.3, -1.0), (36.9, 8.0), (37.2, 10.2), (36.5, 10.9), (35.0, 11.0), (33.5, 10.5), (32.9, 13.0),
                (32.5, 15.5), (30.8, 19.5), (32.2, 20.1), (32.8, 22.0), (32.0, 26.5), (29.0, 26.5), (29.0, -1.0)]

print("  menyiapkan peta Italia...")
ITALIA = Peta(0, 26, 30, 55, 60, [], [(44.2, 10.8, 0.7), (42.5, 13.2, 0.9), (40.5, 15.8, 0.7), (46.3, 10.0, 1.4)],
              seed=47, darat=[EROPA, SISILIA, SARDINIA, KORSIKA, AFRIKA_UTARA])
FIRENZE = (43.77, 11.25)
VENESIA = (45.44, 12.33)
GENOVA = (44.41, 8.93)
SIENA = (43.32, 11.33)

print("  menyiapkan peta Nusantara...")
NUSA = Peta(88, 142, -16, 24, 60, [], [(-2, 114, 1.5), (0, 101, 1.2), (14, 106, 2), (-2, 121, 1.2),
                                       (-7.0, 107.6, 0.35), (-6.8, 108.2, 0.3)],
            seed=48, darat=pd.SEMUA)
BATAVIA = (-6.13, 106.82)
SUKABUMI = (-6.92, 106.93)


def cam(peta, lat, lon, zoom):
    x, y = peta.px(lat, lon)
    return (x, y, zoom)


def layar(peta, kamera, ll):
    return kamera.layar(*peta.px(*ll))


def label(d, xy, isi, uk=40, warna=TINTA, alpha=1.0, font="tangan"):
    se.teks(d, xy, isi, uk, warna, nama_font=font, stroke=5, stroke_warna=KREM_LABEL, alpha=alpha)


def hdr(img, sub="Asal-usul kata bangkrut", alpha=1.0):
    se.header(img, JUDUL, sub, alpha)


def besar(d, xy, isi, uk, warna=PUTIH, alpha=1.0, stroke=9, sw=(25, 15, 5)):
    se.teks(d, xy, isi, uk, warna, nama_font="caption", stroke=stroke, stroke_warna=sw, alpha=alpha)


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


def skl(c, mulai, lama=0.1):
    return back_out((c.t / c.d - mulai) / lama)


def overlay_gelap(img, a, warna=(15, 8, 6, 225)):
    if a > 0:
        se.tempel(img, Image.new("RGBA", (W, H), warna), a)


# ------------------------------------------------------------------ ilustrasi

def koin(d, x, y, r, warna=EMAS, alpha=1.0, miring=1.0):
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    ry = r * max(0.25, miring)
    gelap = tuple(int(v * 0.6) for v in warna)
    d.ellipse((x - r, y - ry, x + r, y + ry), fill=tuple(warna) + (a,), outline=gelap + (a,), width=max(2, int(r / 6)))
    if miring > 0.5:
        d.ellipse((x - r * 0.62, y - ry * 0.62, x + r * 0.62, y + ry * 0.62), outline=gelap + (a,),
                  width=max(1, int(r / 10)))


def tumpukan(d, x, y, n, r=26, warna=EMAS, alpha=1.0):
    for i in range(n):
        koin(d, x, y - i * 9, r, warna, alpha, miring=0.35)


BW, BH = 680, 300


def gambar_bangku():
    """Meja panjang kayu (bangku penukar uang)."""
    im = Image.new("RGBA", (BW, BH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    kayu, gelap, terang = (150, 95, 50, 255), (85, 50, 25, 255), (185, 130, 75, 255)
    # kaki
    for x in (70, BW - 110):
        d.polygon([(x, 95), (x + 40, 95), (x + 34, 290), (x + 6, 290)], fill=kayu, outline=gelap)
    d.rectangle((90, 150, BW - 90, 175), fill=kayu, outline=gelap, width=3)  # palang
    # papan atas
    d.rounded_rectangle((10, 40, BW - 10, 100), 10, fill=kayu, outline=gelap, width=4)
    d.rectangle((16, 44, BW - 16, 56), fill=terang)
    rnd = random.Random(2)
    for i in range(9):
        y = rnd.uniform(60, 92)
        x0 = rnd.uniform(20, BW - 220)
        d.line((x0, y, x0 + rnd.uniform(80, 200), y + rnd.uniform(-3, 3)), fill=gelap, width=2)
    return im


_BANGKU = gambar_bangku()


def _belahan():
    """Dua belahan bangku dengan potongan bergerigi di tengah."""
    kiri_mask = Image.new("L", (BW, BH), 0)
    dm = ImageDraw.Draw(kiri_mask)
    gerigi = [(BW / 2 + (18 if i % 2 else -18), y) for i, y in enumerate(range(0, BH + 30, 30))]
    dm.polygon([(0, 0)] + gerigi + [(0, BH)], fill=255)
    kanan_mask = Image.eval(kiri_mask, lambda v: 255 - v)
    kiri = Image.new("RGBA", (BW, BH), (0, 0, 0, 0))
    kiri.paste(_BANGKU, (0, 0), kiri_mask)
    kanan = Image.new("RGBA", (BW, BH), (0, 0, 0, 0))
    kanan.paste(_BANGKU, (0, 0), kanan_mask)
    return kiri, kanan


_KIRI, _KANAN = _belahan()


def bangku(img, cx, cy, s=1.0, patah=0.0, alpha=1.0):
    """patah 0..1: sudut patahan & jarak dua belahan."""
    if alpha <= 0.01:
        return
    if patah <= 0.001:
        b = _BANGKU if abs(s - 1) < 0.01 else _BANGKU.resize((int(BW * s), int(BH * s)), Image.BICUBIC)
        se.tempel(img, b, alpha, (int(cx - b.width / 2), int(cy - b.height / 2)))
        return
    sudut = 22 * patah
    for bel, arah in ((_KIRI, -1), (_KANAN, 1)):
        b = bel if abs(s - 1) < 0.01 else bel.resize((int(BW * s), int(BH * s)), Image.BICUBIC)
        r = b.rotate(sudut * arah, resample=Image.BICUBIC, expand=True)
        dx = arah * 40 * patah * s
        dy = 50 * patah * s
        se.tempel(img, r, alpha, (int(cx - r.width / 2 + dx), int(cy - r.height / 2 + dy)))


def koin_terbang(d, cx, cy, t, n=18, seed=5, alpha=1.0, periode=2.4, kuat=1.0):
    rnd = random.Random(seed)
    for i in range(n):
        sud = rnd.uniform(-math.pi * 0.95, -math.pi * 0.05)
        v = rnd.uniform(420, 820) * kuat
        fase = ((t + rnd.uniform(0, periode)) % periode)
        x = cx + rnd.uniform(-120, 120) + math.cos(sud) * v * fase
        y = cy + math.sin(sud) * v * fase + 700 * fase * fase
        warna = rnd.choice([EMAS, EMAS, PERAK, TEMBAGA])
        koin(d, x, y, rnd.uniform(16, 28), warna, alpha, miring=abs(math.sin(t * 6 + i)))


def retak(d, x, y, alpha=1.0, s=1.0):
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    pts = [(x, y - 90 * s), (x - 18 * s, y - 40 * s), (x + 14 * s, y), (x - 10 * s, y + 50 * s), (x + 8 * s, y + 90 * s)]
    d.line(pts, fill=(255, 235, 150, a), width=max(3, int(8 * s)), joint="curve")


def penukar(d, x, y, s=1.0, alpha=1.0, warna=(60, 40, 35)):
    """Siluet orang (tanpa wajah) di balik meja."""
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    c = tuple(warna) + (a,)
    d.ellipse((x - 46 * s, y - 210 * s, x + 46 * s, y - 118 * s), fill=c)  # kepala
    d.polygon([(x - 40 * s, y - 150 * s), (x + 40 * s, y - 150 * s), (x + 30 * s, y - 120 * s),
               (x - 30 * s, y - 120 * s)], fill=c)  # topi/tudung
    d.rounded_rectangle((x - 95 * s, y - 115 * s, x + 95 * s, y + 40 * s), int(50 * s), fill=c)


def timbangan(d, x, y, s=1.0, alpha=1.0, miring=0.0):
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    w = (70, 50, 30, a)
    d.line((x, y, x, y - 130 * s), fill=w, width=max(3, int(7 * s)))
    d.rectangle((x - 40 * s, y - 6 * s, x + 40 * s, y + 6 * s), fill=w)
    dy = 14 * miring * s
    xl, xr, yt = x - 85 * s, x + 85 * s, y - 125 * s
    d.line((xl, yt + dy, xr, yt - dy), fill=w, width=max(3, int(6 * s)))
    for xx, yy in ((xl, yt + dy), (xr, yt - dy)):
        d.line((xx, yy, xx - 25 * s, yy + 55 * s), fill=w, width=2)
        d.line((xx, yy, xx + 25 * s, yy + 55 * s), fill=w, width=2)
        d.chord((xx - 38 * s, yy + 35 * s, xx + 38 * s, yy + 75 * s), 0, 180, fill=(200, 160, 70, a), outline=w)


def kapal(d, x, y, s=1.0, alpha=1.0, goyang=0.0):
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    y = y + math.sin(goyang) * 3 * s
    d.polygon([(x - 46 * s, y), (x + 46 * s, y), (x + 32 * s, y + 20 * s), (x - 32 * s, y + 20 * s)],
              fill=(90, 55, 30, a), outline=(40, 25, 10, a))
    d.line((x, y, x, y - 70 * s), fill=(50, 35, 20, a), width=max(2, int(4 * s)))
    d.polygon([(x + 3 * s, y - 66 * s), (x + 38 * s, y - 34 * s), (x + 3 * s, y - 10 * s)],
              fill=(245, 235, 210, a), outline=(80, 60, 40, a))
    d.polygon([(x - 3 * s, y - 60 * s), (x - 34 * s, y - 20 * s), (x - 3 * s, y - 12 * s)],
              fill=(235, 225, 200, a), outline=(80, 60, 40, a))
    d.rectangle((x - 2 * s, y - 84 * s, x + 22 * s, y - 72 * s), fill=(220, 110, 20, a))


GBW, GBH = 640, 440


def gambar_gedung_bank():
    """Gedung kolonial sederhana bertuliskan BANK VAN LEENING."""
    im = Image.new("RGBA", (GBW, GBH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    dinding, atap, garis, jendela = (238, 228, 205, 255), (150, 60, 40, 255), (90, 70, 50, 255), (60, 75, 95, 255)
    d.rectangle((20, GBH - 14, GBW - 20, GBH), fill=(0, 0, 0, 60))
    d.rectangle((40, 170, GBW - 40, GBH - 10), fill=dinding, outline=garis, width=4)
    d.polygon([(20, 175), (GBW / 2, 40), (GBW - 20, 175)], fill=atap, outline=garis)
    d.ellipse((GBW / 2 - 30, 100, GBW / 2 + 30, 150), fill=dinding, outline=garis, width=3)
    # papan nama
    d.rounded_rectangle((90, 190, GBW - 90, 250), 10, fill=(40, 30, 25, 255))
    d.text((GBW / 2, 220), "BANK VAN LEENING", font=se.font("judul", 36), fill=(240, 210, 120, 255), anchor="mm")
    for x in (80, 180, GBW - 220, GBW - 120):
        d.rounded_rectangle((x, 280, x + 50, 380), 14, fill=jendela, outline=garis, width=3)
    d.rounded_rectangle((GBW / 2 - 55, 280, GBW / 2 + 55, GBH - 10), 30, fill=(90, 55, 30, 255), outline=garis,
                        width=4)
    return im


_GEDUNG = gambar_gedung_bank()


def gedung_bank(img, cx, cy, s=1.0, alpha=1.0):
    if alpha <= 0.01 or s <= 0.01:
        return
    g = _GEDUNG if abs(s - 1) < 0.01 else _GEDUNG.resize((int(GBW * s), int(GBH * s)), Image.BICUBIC)
    se.tempel(img, g, alpha, (int(cx - g.width / 2), int(cy - g.height / 2)))


def kain(d, x, y, s=1.0, alpha=1.0):
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    d.rounded_rectangle((x - 60 * s, y - 40 * s, x + 60 * s, y + 40 * s), int(8 * s), fill=(150, 40, 35, a),
                        outline=(70, 20, 15, a), width=3)
    for i in range(4):
        yy = y - 28 * s + i * 19 * s
        d.line((x - 52 * s, yy, x + 52 * s, yy), fill=(235, 190, 90, a), width=max(2, int(4 * s)))
        for j in range(5):
            xx = x - 44 * s + j * 22 * s
            d.ellipse((xx - 4 * s, yy + 6 * s, xx + 4 * s, yy + 14 * s), fill=(235, 190, 90, a))


def cincin(d, x, y, s=1.0, alpha=1.0):
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    d.ellipse((x - 36 * s, y - 24 * s, x + 36 * s, y + 44 * s), outline=(220, 175, 50, a), width=max(3, int(11 * s)))
    d.polygon([(x, y - 46 * s), (x + 20 * s, y - 28 * s), (x, y - 14 * s), (x - 20 * s, y - 28 * s)],
              fill=(150, 210, 235, a), outline=(60, 100, 130, a))


# ------------------------------------------------------------------ adegan


def a_hook(c):
    img = _langit((110, 30, 15), (20, 8, 6))
    se.glow(img, 540, 800, 560, (255, 150, 60), 0.9)
    d = ImageDraw.Draw(img, "RGBA")
    patah = lerp(0.55, 1.0, ease(clamp(c.t / 0.8)))
    koin_terbang(d, 540, 760, c.t + 0.6, 20, seed=4)
    bangku(img, 540, 820, 1.15, patah)
    d = ImageDraw.Draw(img, "RGBA")
    retak(d, 540, 760, 1 - clamp(c.t / 1.2), 1.4)
    besar(d, (540, 1110), "BANGKRUT", 150, KUNING, stroke=11)
    besar(d, (540, 1250), "= BANGKU PATAH?", 92, PUTIH, stroke=10)
    a = c.p(0.2, 0.27) * (1 - c.p(0.5, 0.56))
    se.kartu(img, 540, 450, "Hari ini: Hari Bank Internasional", "4 Desember", MERAH, alpha=a, tiang=False,
             skala=skl(c, 0.2))
    pita_teks(img, 450, "Bank pertama di Nusantara = ?", alpha=c.p(0.58, 0.65), uk=46)
    hdr(img, alpha=c.p(0.9, 0.98))
    return img


def a_italia(c):
    kamera = se.kamera_antara(cam(ITALIA, 41.8, 12.5, 1.8), cam(ITALIA, 44.3, 10.9, 2.6), ease(c.p(0.0, 0.45)))
    img = se.render_peta(ITALIA, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    xi, yi = layar(ITALIA, kamera, (42.3, 13.0))
    label(d, (xi + 40, yi), "ITALIA", 58, alpha=c.p(0.05, 0.15) * (1 - c.p(0.4, 0.5)))
    kota = [(FIRENZE, "Firenze", (0, -55)), (VENESIA, "Venesia", (0, -55)), (GENOVA, "Genova", (10, 55))]
    for i, (ll, nm, (ox, oy)) in enumerate(kota):
        a = c.p(0.42 + i * 0.06, 0.48 + i * 0.06)
        if a <= 0:
            continue
        x, y = layar(ITALIA, kamera, ll)
        titik_merah(d, x, y, c.t + i * 0.3, a, r=12)
        label(d, (x + ox, y + oy), nm, 46, alpha=a)
    # koin dagang mengalir masuk ke kota-kota
    k = c.p(0.55, 1.0)
    if k > 0:
        rnd = random.Random(8)
        for i in range(16):
            tujuan = kota[i % 3][0]
            tx, ty = layar(ITALIA, kamera, tujuan)
            sx, sy = rnd.choice([(-100, rnd.uniform(500, 1400)), (1180, rnd.uniform(500, 1400))])
            f = ((c.t * 0.45 + i / 16) % 1)
            koin(d, lerp(sx, tx, f), lerp(sy, ty, f), 15, rnd.choice([EMAS, PERAK, TEMBAGA]), 1.0 if k > 0.3 else 0,
                 miring=0.7)
    s = back_out((c.t / c.d) / 0.12)
    besar(d, (540, 460), "ABAD PERTENGAHAN", int(84 * s) + 1, (255, 225, 150))
    se.kartu(img, 540, 1270, "Kota dagang Italia", "koin dari macam-macam negeri", COKLAT, alpha=c.p(0.6, 0.67),
             tiang=False, skala=skl(c, 0.6))
    hdr(img, "Italia, abad pertengahan")
    return img


def a_banca(c):
    img = _LATAR.copy()
    d = ImageDraw.Draw(img, "RGBA")
    # tenda pasar
    a0 = c.p(0.0, 0.08)
    for i in range(7):
        warna = (180, 50, 40, int(255 * a0)) if i % 2 == 0 else (240, 225, 190, int(255 * a0))
        d.polygon([(120 + i * 120, 560), (240 + i * 120, 560), (240 + i * 120, 600), (180 + i * 120, 630),
                   (120 + i * 120, 600)], fill=warna, outline=(90, 40, 30, int(255 * a0)))
    d.line((120, 560, 960, 560), fill=(90, 60, 40, int(255 * a0)), width=8)
    penukar(d, 540, 830, 1.1, a0)
    bangku(img, 540, 900, 1.15, 0.0, a0)
    d = ImageDraw.Draw(img, "RGBA")
    for i, (x, n, w) in enumerate([(300, 5, EMAS), (420, 3, PERAK), (690, 4, TEMBAGA), (790, 6, EMAS)]):
        tumpukan(d, x, 835, n, 24, w, c.p(0.08 + i * 0.03, 0.12 + i * 0.03))
    timbangan(d, 560, 840, 0.7, c.p(0.12, 0.2), math.sin(c.t * 2.5) * 0.6)
    besar(d, (540, 450), "PENUKAR UANG", 96, KUNING, alpha=c.p(0.0, 0.06) * (1 - c.p(0.4, 0.46)))
    # kata: banca -> BANK
    a = c.p(0.32, 0.4)
    if a > 0:
        label(d, (540, 1110), "\"banca\" = bangku / meja", 64, (150, 40, 30), alpha=a)
    besar(d, (540, 450), "BANCA", int(110 * skl(c, 0.4)) + 1, PUTIH, alpha=c.p(0.4, 0.46) * (1 - c.p(0.63, 0.67)))
    besar(d, (540, 450), "BANK!", int(130 * skl(c, 0.66)) + 1, KUNING, alpha=c.p(0.66, 0.7))
    pita_teks(img, 1270, "Bank = bangku", uk=56, alpha=c.p(0.8, 0.86))
    hdr(img, "Asal-usul kata bank")
    return img


def a_rotta(c):
    img = _langit((60, 20, 15), (15, 8, 6))
    se.glow(img, 540, 820, 520, (255, 140, 60), 0.5 + 0.5 * c.p(0.3, 0.4))
    d = ImageDraw.Draw(img, "RGBA")
    patah = ease(c.p(0.3, 0.42))
    goyang = math.sin(c.t * 40) * 6 * (c.p(0.18, 0.3) * (1 - c.p(0.3, 0.32)))
    penukar(d, 540, 780, 1.0, 1 - c.p(0.4, 0.6), (90, 60, 50))
    bangku(img, 540 + goyang, 860, 1.15, patah)
    d = ImageDraw.Draw(img, "RGBA")
    if patah > 0:
        koin_terbang(d, 540, 800, c.t, 14, seed=9, alpha=1 - c.p(0.7, 0.9), kuat=0.7)
        retak(d, 540, 800, 1 - c.p(0.32, 0.45), 1.5)
    besar(d, (540, 460), "GAGAL BAYAR?", 100, PUTIH, alpha=c.p(0.0, 0.06) * (1 - c.p(0.42, 0.47)))
    besar(d, (540, 460), "BANCA ROTTA", int(112 * skl(c, 0.45)) + 1, KUNING, alpha=c.p(0.45, 0.5))
    a = c.p(0.55, 0.6)
    if a > 0:
        besar(d, (540, 1110), "= bangku patah", 80, PUTIH, alpha=a)
    se.kartu(img, 540, 1270, "Konon begitu", "ritual patah bangku masih diperdebatkan", MERAH_TUA,
             alpha=c.p(0.72, 0.78), tiang=False, skala=skl(c, 0.72))
    hdr(img, "Bahasa Italia")
    return img


def a_jalan(c):
    img = _LATAR.copy()
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 450), "PERJALANAN KATA", 88, PUTIH, alpha=c.p(0.0, 0.06))
    rantai = [("Italia", "banca rotta", MERAH_TUA, 610), ("Prancis", "banqueroute", BIRU, 790),
              ("Belanda", "bankroet", (210, 110, 20), 970), ("Indonesia", "bangkrut", MERAH, 1150)]
    mulai = [0.03, 0.16, 0.29, 0.44]
    for i, ((negeri, kata, warna, y), m) in enumerate(zip(rantai, mulai)):
        if i > 0:
            yp = rantai[i - 1][3]
            se.garis_putus(d, [(540, yp + 55), (540, y - 55)], c.p(m - 0.05, m), TINTA, tebal=7, alpha=1.0)
        se.kartu(img, 540, y, kata, negeri, warna, alpha=c.p(m, m + 0.05), tiang=False, skala=skl(c, m) * 1.25,
                 lebar=420)
        d = ImageDraw.Draw(img, "RGBA")
    a = c.p(0.5, 0.56)
    if a > 0:
        d.ellipse((540 - 300, 1150 - 85, 540 + 300, 1150 + 85), outline=(220, 30, 30, int(255 * a)), width=7)
    hdr(img, "Dari Italia ke Indonesia", alpha=1 - c.p(0.66, 0.7))
    # re-hook
    b = c.p(0.68, 0.74)
    overlay_gelap(img, b)
    if b > 0:
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 820), "Tapi tunggu…", 90, PUTIH, alpha=b)
        besar(d, (540, 950), "BAGIAN PALING SERU", 88, KUNING, alpha=c.p(0.78, 0.84))
        besar(d, (540, 1060), "BELUM DIMULAI", 88, KUNING, alpha=c.p(0.8, 0.86))
    return img


def a_siena(c):
    kamera = se.kamera_antara(cam(ITALIA, 44.3, 10.9, 2.6), cam(ITALIA, 43.2, 11.33, 4.6), ease(c.p(0.0, 0.3)))
    img = se.render_peta(ITALIA, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    x, y = layar(ITALIA, kamera, SIENA)
    titik_merah(d, x, y, c.t, c.p(0.1, 0.2), r=16)
    label(d, (x, y - 70), "Siena", 60, alpha=c.p(0.1, 0.2))
    xf, yf = layar(ITALIA, kamera, FIRENZE)
    label(d, (xf + 10, yf - 45), "Firenze", 40, alpha=0.8 * c.p(0.1, 0.2))
    d.ellipse((xf - 8, yf - 8, xf + 8, yf + 8), fill=TINTA)
    s = back_out((c.t / c.d - 0.18) / 0.12)
    besar(d, (540, 460), "1472", int(140 * s) + 1, (255, 225, 150), alpha=c.p(0.18, 0.22))
    a = c.p(0.22, 0.29) * (1 - c.p(0.52, 0.57))
    se.kartu(img, 540, 1250, "Bank tertua yang masih jalan", "Monte dei Paschi di Siena", BIRU, alpha=a,
             tiang=False, skala=skl(c, 0.22))
    # barang jaminan -> uang
    b = c.p(0.58, 0.66)
    if b > 0:
        se.panel(img, (150, 1080, 930, 1330), alpha=b)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 1125), "Awalnya: lembaga amal", 42, TINTA, nama_font="judul", alpha=b)
        kain(d, 300, 1230, 0.75, b)
        se.garis_putus(d, [(390, 1230), (650, 1230)], c.p(0.68, 0.8), MERAH_TUA, tebal=7)
        tumpukan(d, 760, 1250, 4, 26, EMAS, c.p(0.78, 0.84))
        se.teks(d, (300, 1300), "jaminan barang", 28, (90, 70, 50), nama_font="ui", alpha=b)
        se.teks(d, (760, 1300), "pinjaman", 28, (90, 70, 50), nama_font="ui", alpha=c.p(0.78, 0.84))
    hdr(img, "Siena, Italia")
    return img


RUTE_KAPAL = [(-9.5, 88.5), (-9.0, 95), (-7.6, 101), (-6.6, 104.6), (-5.9, 106.1), BATAVIA]


def a_batavia(c):
    kamera = se.kamera_antara(cam(NUSA, -3, 103, 0.95), cam(NUSA, -6.4, 106.3, 3.2), ease(c.p(0.35, 0.6)))
    img = se.render_peta(NUSA, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    jalur = [layar(NUSA, kamera, ll) for ll in RUTE_KAPAL]
    k = c.p(0.0, 0.5)
    ujung = se.garis_putus(d, jalur, k, (220, 110, 20), tebal=8) if c.t / c.d < 0.6 else None
    xb, yb = layar(NUSA, kamera, BATAVIA)
    if ujung and k < 0.999:
        kapal(d, ujung[0], ujung[1] - 10, 1.1, 1.0, c.t * 3)
    else:
        kapal(d, xb - 70, yb + 20, 1.1, 1.0, c.t * 3)
    a = c.p(0.45, 0.55)
    titik_merah(d, xb, yb, c.t, a, r=16)
    label(d, (xb + 10, yb - 70), "Batavia", 58, alpha=a)
    label(d, (540, 760), "NUSANTARA", 58, alpha=c.p(0.05, 0.15) * (1 - c.p(0.35, 0.42)))
    s = back_out((c.t / c.d - 0.55) / 0.12)
    besar(d, (540, 460), "1746", int(140 * s) + 1, (255, 225, 150), alpha=c.p(0.55, 0.6))
    se.kartu(img, 540, 1250, "VOC bikin bank di Batavia", "", (210, 110, 20), alpha=c.p(0.62, 0.68), tiang=False,
             skala=skl(c, 0.62))
    hdr(img, "Kapal Belanda datang")
    return img


def a_payoff(c):
    img = _LATAR.copy()
    gedung_bank(img, 540, 770, skl(c, 0.0, 0.1) * 1.0, c.p(0.0, 0.06))
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 460), "KERJANYA?", 100, KUNING, alpha=c.p(0.05, 0.1) * (1 - c.p(0.7, 0.74)))
    # barang masuk
    k = ease(c.p(0.25, 0.45))
    a = c.p(0.22, 0.28) * (1 - c.p(0.5, 0.56))
    kain(d, lerp(150, 470, k), 1090, 0.9, a)
    cincin(d, lerp(80, 440, k), 1150, 0.9, a)
    label(d, (230, 1215), "barang jaminan", 40, alpha=c.p(0.22, 0.28) * (1 - c.p(0.35, 0.4)))
    # uang keluar
    k2 = ease(c.p(0.5, 0.66))
    b = c.p(0.5, 0.55)
    if b > 0:
        for i in range(5):
            tumpukan(d, lerp(560, 700 + i * 70, k2), 1130 - (i % 2) * 30, 3 + i % 3, 26, EMAS, b)
        label(d, (840, 1215), "pinjaman uang", 40, alpha=b * (1 - c.p(0.7, 0.74)))
    e = c.p(0.72, 0.78)
    if e > 0:
        se.glow(img, 540, 1260, 360, (255, 210, 80), e)
        besar(ImageDraw.Draw(img, "RGBA"), (540, 460), "PERSIS…", 104, PUTIH, alpha=e)
        pita_teks(img, 1270, "PEGADAIAN!", uk=88, alpha=e, tinggi=140, x0=170, x1=910)
    hdr(img, "Bank van Leening, 1746")
    return img


def a_pegadaian(c):
    kamera = se.kamera_antara(cam(NUSA, -6.45, 106.85, 4.5), cam(NUSA, -6.55, 106.9, 6.0), ease(c.p(0.0, 0.5)))
    img = se.render_peta(NUSA, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    xb, yb = layar(NUSA, kamera, BATAVIA)
    xs, ys = layar(NUSA, kamera, SUKABUMI)
    d.ellipse((xb - 12, yb - 12, xb + 12, yb + 12), fill=TINTA)
    label(d, (xb, yb - 55), "Batavia", 48)
    se.kartu(img, 540, 640, "Bank van Leening", "1746", (210, 110, 20), alpha=c.p(0.0, 0.06), tiang=False,
             coret=c.p(0.15, 0.3))
    ujung = se.garis_putus(d, [(xb, yb + 25), (xb - 40, (yb + ys) / 2), (xs, ys - 30)],
                           c.p(0.35, 0.6), MERAH_TUA, tebal=9)
    if c.p(0.35, 0.6) > 0.05 and c.p(0.35, 0.6) < 1:
        label(d, (xb + 170, (yb + ys) / 2), "usaha gadai jalan terus", 38, MERAH_TUA)
    a = c.p(0.6, 0.66)
    titik_merah(d, xs, ys, c.t, a, r=16)
    label(d, (xs + 10, ys + 60), "Sukabumi", 54, alpha=a)
    s = back_out((c.t / c.d - 0.62) / 0.12)
    besar(d, (540, 460), "1901", int(140 * s) + 1, (255, 225, 150), alpha=c.p(0.62, 0.66))
    se.kartu(img, 540, 1270, "Pegadaian negara pertama", "Sukabumi, 1 April 1901", MERAH, alpha=c.p(0.66, 0.72),
             tiang=False, skala=skl(c, 0.66))
    hdr(img, "Cikal bakal Pegadaian")
    return img


_MASKOT = None


def maskot():
    global _MASKOT
    if _MASKOT is None and MASKOT.exists():
        m = Image.open(MASKOT).convert("RGBA").crop((140, 90, 940, 870))
        _MASKOT = m.resize((380, int(380 * m.height / m.width)), Image.LANCZOS)
    return _MASKOT


def a_penutup(c):
    img = _langit((40, 14, 10), (10, 6, 4))
    se.glow(img, 540, 760, 480, (220, 120, 60), 0.4)
    a = c.p(0.02, 0.1) * (1 - c.p(0.55, 0.6))
    if a > 0:
        bangku(img, 540, 930, 1.0, 1.0, a)
        se.panel(img, (90, 420, 990, 650), alpha=a)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 495), "Tiap bilang \"bangkrut\"…", 48, TINTA, nama_font="judul", alpha=a)
        se.teks(d, (540, 575), "kamu nyebut bangku patah dari Italia", 38, (90, 70, 50), alpha=a)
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


print("  menyiapkan latar...")
_LATAR = se.latar_tekstur(W, H, 47, warna=(222, 200, 155)).convert("RGBA")
se.tint(_LATAR, (30, 15, 5), 0.5)

ADEGAN = [
    Adegan("hook", "Kata bangkrut, asalnya dari bangku patah. Hari ini Hari Bank Internasional, kita bongkar "
                   "asal-usulnya. Dan bank pertama di Nusantara, ternyata mirip tempat yang kamu kenal. Tebak? "
                   "Jawabannya di akhir.", a_hook, transisi=False),
    Adegan("italia", "Mundur ke Italia, abad pertengahan. Di kota dagang kayak Firenze, Venesia dan Genova, "
                     "pedagang bawa koin dari macam-macam negeri.", a_italia),
    Adegan("banca", "Penukar uang duduk di balik meja panjang, mirip bangku. Bahasa Italianya, banca. Dari situlah "
                    "lahir kata bank.", a_banca),
    Adegan("rotta", "Terus, kalau si penukar uang gagal bayar utangnya? Konon, bangkunya dipatahkan. Namanya banca "
                    "rotta. Bangku patah.", a_rotta),
    Adegan("jalan", "Kata ini nyebar ke Prancis, lalu ke Belanda jadi bankroet. Kita nyerapnya "
                    "jadi bangkrut. Tapi tunggu, bagian paling serunya belum dimulai.", a_jalan),
    Adegan("siena", "Bank tertua di dunia yang masih jalan ada di Siena, Italia, sejak empat belas tujuh puluh "
                    "dua. Awalnya, lembaga amal yang minjemin uang ke orang miskin, dengan jaminan barang.", a_siena),
    Adegan("batavia", "Ide bank lalu ikut kapal-kapal Belanda sampai ke Nusantara. Tahun tujuh belas empat puluh enam, "
                      "VOC bikin bank di Batavia.", a_batavia),
    Adegan("payoff", "Namanya Bank van Leening. Kerjanya? Kamu titip barang, misalnya kain atau perhiasan. Kamu dapat "
                     "pinjaman uang. Persis... pegadaian!", a_payoff),
    Adegan("pegadaian", "Bank ini nggak bertahan lama. Tapi usaha gadainya terus hidup, sampai pemerintah bikin "
                        "pegadaian negara pertama di Sukabumi, tahun sembilan belas nol satu.", a_pegadaian),
    Adegan("penutup", "Jadi tiap kamu bilang bangkrut, kamu lagi nyebut bangku patah dari Italia. Follow Ngomongin "
                      "Sejarah buat cerita berikutnya!", a_penutup),
]
