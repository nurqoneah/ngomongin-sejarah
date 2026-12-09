"""Shorts ±88 detik: VOC, perusahaan terkaya di zamannya, bangkrut gara-gara korupsi (1602–1799).

Hook: perusahaan terkaya dunia bangkrut gara-gara korupsi → tren: Hari Antikorupsi Sedunia (9 Des 2026)
→ open loop: singkatan VOC sampai diplesetin orang, jadi apa? → lahir 20 Maret 1602, saham buat orang biasa
→ kuasa kayak negara (tentara, perang, perjanjian, uang) → monopoli rempah, Batavia, dividen ± 18% / tahun
→ re-hook: busuk dari dalam (gaji kecil, dagang buat kantong sendiri, penyelundupan) → contoh setoran disunat
→ perang Inggris 1780–1784, rugi puluhan juta gulden → bubar 31 Des 1799, aset & utang diambil alih
→ payoff: Vergaan Onder Corruptie → penutup.

Waktu animasi di dalam adegan pakai fraksi durasi: ctx.p(0.2, 0.5).
"""

import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import peta_data as pd
import shorts_engine as se
from shorts_engine import PUTIH, TINTA, W, H, Adegan, Peta, back_out, clamp, ease, lerp

NAMA_FILE = "voc-bangkrut-korupsi-shorts"
SUARA = "id-ID-ArdiNeural"
KECEPATAN = "+15%"
NADA = "-2Hz"
JUDUL = "VOC & KORUPSI"

MASKOT = Path(__file__).resolve().parents[3] / "branding" / "maskot.png"
KREM_LABEL = (240, 225, 190)
KUNING = (255, 210, 60)
EMAS = (235, 185, 60)
EMAS_TUA = (160, 110, 30)
COKLAT = (120, 80, 45)
MERAH_TUA = (150, 30, 25)
BIRU_TUA = (25, 45, 95)
ORANYE_VOC = (205, 105, 30)
GELAP = (25, 15, 5)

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

SERAM = [(-2.8, 128.0), (-3.4, 128.2), (-3.5, 129.5), (-3.9, 130.8), (-3.3, 130.9), (-2.9, 129.5)]
BURU = [(-3.1, 126.0), (-3.8, 126.1), (-3.8, 127.2), (-3.2, 127.2)]
HALMAHERA = [(2.2, 127.9), (1.0, 127.4), (0.4, 127.8), (-0.8, 128.0), (0.5, 128.3), (1.0, 128.6),
             (1.4, 128.2), (1.6, 128.7), (0.9, 128.4)]

print("  menyiapkan peta Nusantara...")
INDO = Peta(92, 134, -30, 18, 60, [], [(-2, 114, 1.5), (0, 101, 1.2), (-2, 121, 1.2), (-7.4, 110.4, 0.5)],
            seed=71, darat=pd.SEMUA + [SERAM, BURU, HALMAHERA])
BATAVIA = (-6.13, 106.82)
AMBON = (-3.7, 128.18)
BANDA = (-4.53, 129.9)
TERNATE = (0.8, 127.35)


def cam(peta, lat, lon, zoom):
    x, y = peta.px(lat, lon)
    return (x, y, zoom)


def layar(peta, kamera, ll):
    return kamera.layar(*peta.px(*ll))


def label(d, xy, isi, uk=40, warna=TINTA, alpha=1.0, font="tangan"):
    se.teks(d, xy, isi, uk, warna, nama_font=font, stroke=5, stroke_warna=KREM_LABEL, alpha=alpha)


def hdr(img, sub="", alpha=1.0):
    se.header(img, JUDUL, sub, alpha)


def besar(d, xy, isi, uk, warna=PUTIH, alpha=1.0, stroke=9, sw=GELAP):
    se.teks(d, xy, isi, uk, warna, nama_font="caption", stroke=stroke, stroke_warna=sw, alpha=alpha)


def kecil(d, xy, isi, uk=50, warna=PUTIH, alpha=1.0):
    se.teks(d, xy, isi, uk, warna, nama_font="caption", stroke=6, stroke_warna=GELAP, alpha=alpha)


def gelap_teks(d, xy, isi, uk=54, alpha=1.0):
    se.teks(d, xy, isi, uk, TINTA, nama_font="caption", stroke=5, stroke_warna=KREM_LABEL, alpha=alpha)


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


def kertas():
    return se.latar_tekstur(W, H, 72, warna=(222, 200, 155)).convert("RGBA")


# ------------------------------------------------------------------ ilustrasi


def koin(d, x, y, r=40, alpha=1.0, miring=1.0, tulisan="VOC"):
    """Koin emas; miring 0..1 = lebar elips (efek berputar)."""
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    rx = max(3, r * abs(miring))
    d.ellipse((x - rx, y - r, x + rx, y + r), fill=EMAS + (a,), outline=EMAS_TUA + (a,), width=max(2, int(r / 9)))
    if abs(miring) > 0.45 and r > 22:
        d.ellipse((x - rx * 0.74, y - r * 0.74, x + rx * 0.74, y + r * 0.74), outline=EMAS_TUA + (a,),
                  width=max(1, int(r / 16)))
        se.teks(d, (x, y), tulisan, int(r * 0.55 * abs(miring)) + 1, EMAS_TUA, nama_font="caption", alpha=alpha)


def tumpukan_koin(d, x, y, n, r=50, alpha=1.0, jatuh=0.0, t=0.0, seed=1):
    """Tumpukan koin dilihat dari samping; jatuh 0..1 membuat koin berhamburan."""
    rng = random.Random(seed)
    a = int(255 * alpha)
    for i in range(n):
        yy = y - i * r * 0.32
        xx = x + rng.uniform(-6, 6)
        if jatuh > 0:
            arah = rng.uniform(-1, 1)
            xx += arah * 420 * jatuh * (i / max(1, n))
            yy += (i * r * 0.32) * jatuh + 60 * math.sin(jatuh * math.pi) * (i / n) * -1
        d.ellipse((xx - r, yy - r * 0.32, xx + r, yy + r * 0.32), fill=EMAS + (a,), outline=EMAS_TUA + (a,),
                  width=4)


def logo_voc(img, cx, cy, s=1.0, alpha=1.0, retak=0.0):
    """Monogram VOC ilustratif: V besar, O dan C dari tiap kaki (gaya lambang dagang abad ke-17)."""
    if alpha <= 0.01 or s <= 0.01:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    R = 250 * s
    d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(247, 236, 208, 245), outline=ORANYE_VOC + (255,),
              width=max(3, int(14 * s)))
    d.ellipse((cx - R * 0.9, cy - R * 0.9, cx + R * 0.9, cy + R * 0.9), outline=ORANYE_VOC + (160,),
              width=max(2, int(4 * s)))
    d.text((cx, cy + 6 * s), "VOC", font=se.font("caption", int(190 * s) + 1), fill=TINTA, anchor="mm")
    d.line((cx - 170 * s, cy + 120 * s, cx + 170 * s, cy + 120 * s), fill=ORANYE_VOC + (255,), width=max(2, int(8 * s)))
    if retak > 0:
        rng = random.Random(9)
        x, y = cx + 30 * s, cy - R
        pts = [(x, y)]
        for i in range(8):
            x += rng.uniform(-50, 50) * s
            y += (2 * R / 8)
            pts.append((x, y))
        k = int(len(pts) * clamp(retak)) + 1
        d.line(pts[:k], fill=(30, 10, 5, 255), width=max(3, int(12 * s)))
    se.tempel(img, lap, alpha)


def kapal_layar(d, x, y, s=1.0, alpha=1.0, miring=0.0, warna_layar=(240, 228, 200)):
    """Kapal layar kayu (ilustratif). miring 0..1 = tenggelam."""
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    y = y + miring * 40 * s
    kayu = (95, 60, 30, a)
    gelap = (55, 35, 18, a)
    d.polygon([(x - 120 * s, y - 30 * s), (x + 130 * s, y - 40 * s), (x + 95 * s, y + 20 * s),
               (x - 95 * s, y + 20 * s)], fill=kayu, outline=gelap)
    d.rectangle(_kotak((x - 120 * s, y - 62 * s, x - 70 * s, y - 30 * s)), fill=kayu, outline=gelap)
    for mx, tinggi in ((-40, 210), (30, 250), (95, 170)):
        d.line((x + mx * s, y - 30 * s, x + mx * s, y - tinggi * s), fill=gelap, width=max(2, int(6 * s)))
        for j, lebar in enumerate((48, 40)):
            yy0 = y - tinggi * s + (20 + j * 75) * s
            d.polygon([(x + (mx - lebar) * s, yy0), (x + (mx + lebar) * s, yy0),
                       (x + (mx + lebar - 6) * s, yy0 + 62 * s), (x + (mx - lebar + 6) * s, yy0 + 62 * s)],
                      fill=tuple(warna_layar) + (a,), outline=gelap)
    d.polygon([(x + 30 * s, y - 250 * s), (x + 70 * s, y - 240 * s), (x + 30 * s, y - 228 * s)],
              fill=(220, 60, 40, a))


def kapal_mini(d, x, y, s=0.3, alpha=1.0):
    kapal_layar(d, x, y, s, alpha)


def ledakan(img, x, y, r, t, alpha=1.0, seed=1):
    if alpha <= 0.01 or r < 2:
        return
    se.glow(img, x, y, r * 2.2, (255, 160, 60), alpha * (0.8 + 0.2 * math.sin(t * 9 + seed)))
    d = ImageDraw.Draw(img, "RGBA")
    a = int(255 * alpha)
    rng = random.Random(seed)
    for lapis, (warna, f) in enumerate([((255, 110, 30), 1.0), ((255, 190, 60), 0.68), ((255, 245, 190), 0.35)]):
        pts = []
        n = 14
        for i in range(n):
            ang = 2 * math.pi * i / n + rng.random() * 0.2
            rr = r * f * (0.75 + 0.35 * ((i % 2) * 0.8 + 0.2 * math.sin(t * 8 + i + seed + lapis)))
            pts.append((x + rr * math.cos(ang), y + rr * math.sin(ang) * 0.85))
        d.polygon(pts, fill=warna + (a,))


def asap(d, x, y, t, s=1.0, alpha=1.0, seed=1, tinggi=520):
    if alpha <= 0.01:
        return
    rng = random.Random(seed)
    for i in range(14):
        f = ((t * 0.35 + i / 14) % 1)
        yy = y - f * tinggi * s
        xx = x + (40 * f + 12 * math.sin(t * 1.5 + i)) * s + rng.uniform(-10, 10) * s
        rr = (22 + 48 * f) * s
        aa = int(150 * alpha * (1 - f) ** 1.2)
        g = int(30 + 25 * f)
        d.ellipse((xx - rr, yy - rr, xx + rr, yy + rr), fill=(g, g, g + 4, aa))


def cap(img, cx, cy, isi, alpha=1.0, skala=1.0, sudut=-12, warna=(200, 30, 25), uk=96):
    """Stempel merah miring."""
    if alpha <= 0.01 or skala <= 0.01:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lap)
    f = se.font("caption", int(uk * skala) + 1)
    lw = f.getlength(isi) + 70 * skala
    lh = uk * skala * 1.5
    dl.rounded_rectangle((cx - lw / 2, cy - lh / 2, cx + lw / 2, cy + lh / 2), 18, outline=warna + (255,),
                         width=max(3, int(10 * skala)))
    dl.text((cx, cy), isi, font=f, fill=warna, anchor="mm")
    lap = lap.rotate(sudut, center=(cx, cy), resample=Image.BICUBIC)
    se.tempel(img, lap, alpha)


def ikon_prajurit(d, x, y, s=1.0, alpha=1.0):
    a = int(255 * alpha)
    c = (45, 35, 25, a)
    d.ellipse((x - 16 * s, y - 70 * s, x + 16 * s, y - 38 * s), fill=c)
    d.polygon([(x - 26 * s, y - 34 * s), (x + 26 * s, y - 34 * s), (x + 20 * s, y + 30 * s),
               (x - 20 * s, y + 30 * s)], fill=c)
    d.line((x + 30 * s, y - 90 * s, x + 30 * s, y + 30 * s), fill=c, width=max(2, int(6 * s)))
    d.polygon([(x - 34 * s, y - 72 * s), (x + 34 * s, y - 72 * s), (x, y - 92 * s)], fill=c)


def ikon_meriam(d, x, y, s=1.0, alpha=1.0):
    a = int(255 * alpha)
    c = (45, 35, 25, a)
    d.polygon([(x - 60 * s, y - 20 * s), (x + 50 * s, y - 50 * s), (x + 58 * s, y - 30 * s),
               (x - 50 * s, y + 4 * s)], fill=c)
    d.ellipse((x - 46 * s, y - 10 * s, x + 2 * s, y + 38 * s), outline=c, width=max(2, int(8 * s)))


def ikon_gulungan(d, x, y, s=1.0, alpha=1.0):
    a = int(255 * alpha)
    d.rectangle(_kotak((x - 46 * s, y - 56 * s, x + 46 * s, y + 56 * s)), fill=(250, 240, 215, a),
                outline=(90, 60, 30, a), width=max(2, int(4 * s)))
    for i in range(4):
        d.line((x - 30 * s, y - 30 * s + i * 20 * s, x + 30 * s, y - 30 * s + i * 20 * s),
               fill=(90, 60, 30, a), width=max(1, int(3 * s)))
    d.ellipse((x + 6 * s, y + 26 * s, x + 34 * s, y + 54 * s), fill=(200, 30, 25, a))


def kantong(d, x, y, s=1.0, alpha=1.0, isi=0.0):
    """Kantong uang; isi 0..1 bikin kantong menggembung."""
    a = int(255 * alpha)
    g = 1 + 0.35 * isi
    d.ellipse((x - 90 * s * g, y - 60 * s * g, x + 90 * s * g, y + 100 * s * g), fill=(140, 95, 50, a),
              outline=(70, 45, 20, a), width=max(2, int(6 * s)))
    d.polygon([(x - 40 * s, y - 60 * s * g), (x + 40 * s, y - 60 * s * g), (x + 60 * s, y - 110 * s * g),
               (x - 60 * s, y - 110 * s * g)], fill=(140, 95, 50, a), outline=(70, 45, 20, a))
    d.line((x - 44 * s, y - 64 * s * g, x + 44 * s, y - 64 * s * g), fill=(220, 180, 60, a), width=max(2, int(8 * s)))
    se.teks(d, (x, y + 25 * s * g), "ƒ", int(80 * s * g) + 1, (240, 210, 120), nama_font="judul", alpha=alpha)


def tanggal(img, cx, cy, hari, bulan, tahun, alpha=1.0, skala=1.0):
    """Lembar kalender."""
    if alpha <= 0.01 or skala <= 0.01:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    w, h = 300 * skala, 340 * skala
    d.rounded_rectangle((cx - w / 2 + 10, cy - h / 2 + 14, cx + w / 2 + 10, cy + h / 2 + 14), 24, fill=(0, 0, 0, 110))
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 24, fill=(250, 244, 228, 255),
                        outline=TINTA + (255,), width=6)
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + 90 * skala), 24, fill=(200, 40, 30, 255))
    d.text((cx, cy - h / 2 + 46 * skala), bulan, font=se.font("caption", int(50 * skala) + 1), fill=PUTIH, anchor="mm")
    d.text((cx, cy + 20 * skala), hari, font=se.font("caption", int(150 * skala) + 1), fill=TINTA, anchor="mm")
    d.text((cx, cy + 128 * skala), tahun, font=se.font("judul", int(52 * skala) + 1), fill=(150, 30, 25), anchor="mm")
    se.tempel(img, lap, alpha)


# ------------------------------------------------------------------ adegan


def a_hook(c):
    img = _langit((45, 12, 8), (12, 6, 4))
    se.glow(img, 540, 1000, 560, (255, 150, 60), 0.45)
    d = ImageDraw.Draw(img, "RGBA")
    jatuh = 0.15 + 0.85 * ease(c.p(0.0, 0.6))
    tumpukan_koin(d, 330, 1300, 16, 60, 1.0, jatuh * 0.6, c.t, seed=2)
    tumpukan_koin(d, 760, 1310, 14, 60, 1.0, jatuh * 0.8, c.t, seed=5)
    rng = random.Random(3)
    for i in range(16):
        f = (c.t * 0.55 + i / 16) % 1
        x = rng.uniform(80, 1000) + 40 * math.sin(c.t + i)
        y = lerp(360, 1360, f)
        koin(d, x, y, rng.uniform(22, 40), 0.9 * (1 - f * 0.4), math.cos(c.t * 4 + i))
    logo_voc(img, 540, 1010, 0.62, 1.0, retak=0.3 + 0.7 * c.p(0.0, 0.35))
    a_teks = 1 - c.p(0.2, 0.23)
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 470), "PERUSAHAAN TERKAYA", 80, PUTIH, alpha=a_teks, stroke=9)
    besar(d, (540, 590), "BANGKRUT", 150, KUNING, alpha=a_teks, stroke=12)
    besar(d, (540, 720), "GARA-GARA KORUPSI", 92, (255, 120, 90), alpha=a_teks, stroke=10)
    # nempel tren
    a = c.p(0.22, 0.26) * (1 - c.p(0.55, 0.58))
    if a > 0:
        tanggal(img, 540, 560, "9", "DESEMBER", "2026", a, skl(c, 0.22))
        se.panel(img, (110, 790, 970, 930), alpha=a)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 860), "Hari Antikorupsi Sedunia", 52, MERAH_TUA, nama_font="caption", alpha=a)
    a3 = c.p(0.58, 0.62)
    if a3 > 0:
        overlay_gelap(img, a3 * 0.45, (10, 6, 4, 255))
        d = ImageDraw.Draw(img, "RGBA")
        s3 = back_out((c.t / c.d - 0.58) / 0.1)
        besar(d, (540, 520), "VOC = ???", int(150 * s3) + 1, KUNING, alpha=a3, stroke=11)
        kecil(d, (540, 650), "singkatannya sampai diplesetin", 52, PUTIH, alpha=a3)
        pita_teks(img, 790, "Jadi apa? Jawabannya di akhir…", alpha=c.p(0.8, 0.85), uk=46)
    hdr(img, "Hari ini: Hari Antikorupsi Sedunia", alpha=c.p(0.85, 0.95))
    return img


def a_lahir(c):
    img = kertas()
    d = ImageDraw.Draw(img, "RGBA")
    logo_voc(img, 540, 700, 0.75 * skl(c, 0.0, 0.15), c.p(0.0, 0.08))
    tanggal(img, 830, 470, "20", "MARET", "1602", c.p(0.12, 0.18), 0.75 * skl(c, 0.12))
    se.kartu(img, 540, 1020, "Vereenigde Oostindische Compagnie", "Kongsi Dagang Hindia Timur, Belanda", ORANYE_VOC,
             alpha=c.p(0.05, 0.12), tiang=False, skala=skl(c, 0.05))
    # surat saham + orang biasa
    a = c.p(0.5, 0.56)
    if a > 0:
        lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lap)
        dl.rounded_rectangle((300, 1110, 780, 1300), 16, fill=(250, 242, 220, 255), outline=COKLAT + (255,), width=6)
        dl.text((540, 1160), "SURAT SAHAM", font=se.font("caption", 48), fill=MERAH_TUA, anchor="mm")
        dl.text((540, 1235), "boleh dibeli rakyat biasa", font=se.font("tangan", 34), fill=TINTA, anchor="mm")
        se.tempel(img, lap, a)
        d = ImageDraw.Draw(img, "RGBA")
        for i in range(8):
            m = 0.58 + i * 0.04
            ai = c.p(m, m + 0.04)
            x = 140 + i * 115 if i < 4 else 140 + (i - 4) * 115 + 560
            x = [130, 220, 860, 950, 175, 905, 85, 995][i]
            y = [1180, 1250, 1180, 1250, 1320, 1320, 1280, 1290][i]
            ikon_prajurit_orang(d, x, y, 0.7, ai)
    hdr(img, "Lahir di Belanda")
    return img


def ikon_orang(d, x, y, s=1.0, alpha=1.0, warna=(60, 45, 30)):
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    c = tuple(warna) + (a,)
    d.ellipse((x - 16 * s, y - 70 * s, x + 16 * s, y - 38 * s), fill=c)
    d.rounded_rectangle((x - 24 * s, y - 34 * s, x + 24 * s, y + 30 * s), int(14 * s), fill=c)


def ikon_prajurit_orang(d, x, y, s=1.0, alpha=1.0):
    ikon_orang(d, x, y, s, alpha)
    if alpha > 0.01:
        koin(d, x + 26 * s, y - 10 * s, 14 * s + 2, alpha)


def a_kuasa(c):
    img = kertas()
    d = ImageDraw.Draw(img, "RGBA")
    gelap_teks(d, (540, 430), "Hak istimewa dari negara:", 54, alpha=c.p(0.0, 0.08))
    items = [("Punya tentara", ikon_prajurit), ("Boleh berperang", ikon_meriam),
             ("Bikin perjanjian", ikon_gulungan), ("Cetak uang sendiri", None)]
    for i, (nama, fn) in enumerate(items):
        m = 0.12 + i * 0.13
        a = c.p(m, m + 0.05)
        if a <= 0:
            continue
        y = 560 + i * 165
        s = skl(c, m)
        lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lap)
        dl.rounded_rectangle((140, y - 70, 940, y + 70), 26, fill=(247, 236, 208, 250), outline=COKLAT + (255,),
                             width=5)
        se.tempel(img, lap, a)
        d = ImageDraw.Draw(img, "RGBA")
        if fn is None:
            koin(d, 240, y, 52 * s, a, 0.55 + 0.45 * abs(math.cos(c.t * 3)))
        else:
            fn(d, 240, y + 15, 1.0 * s, a)
        se.teks(d, (610, y), nama, 58, TINTA, nama_font="caption", alpha=a)
    a2 = c.p(0.72, 0.76)
    cap(img, 540, 1250, "KAYAK NEGARA!", a2, skl(c, 0.72), uk=100)
    hdr(img, "Kuasanya gila")
    return img


def a_kaya(c):
    kamera = se.kamera_antara(cam(INDO, -4.0, 118.0, 0.68), cam(INDO, -4.5, 117.8, 0.73), ease(c.p(0.0, 1.0)))
    img = se.render_peta(INDO, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    xb, yb = layar(INDO, kamera, BATAVIA)
    a = c.p(0.0, 0.08)
    titik_merah(d, xb, yb, c.t, a, r=16)
    label(d, (xb + 90, yb + 70), "Batavia", 52, alpha=a)
    rempah = [(AMBON, "Ambon", (-40, -55)), (BANDA, "Banda", (-50, 60)), (TERNATE, "Ternate", (0, -60))]
    for i, (ll, nama, (dx, dy)) in enumerate(rempah):
        m = 0.15 + i * 0.07
        ai = c.p(m, m + 0.05)
        x, y = layar(INDO, kamera, ll)
        d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(120, 60, 20, int(255 * ai)), outline=PUTIH + (int(255 * ai),),
                  width=3)
        label(d, (x + dx, y + dy), nama, 42, alpha=ai)
    se.kartu(img, 760, 520, "Rempah Maluku", "pala, cengkih: dimonopoli", COKLAT, alpha=c.p(0.2, 0.26),
             tiang=False, skala=skl(c, 0.2))
    # kapal bolak-balik Maluku -> Batavia -> Eropa
    xa, ya = layar(INDO, kamera, AMBON)
    jalur = [layar(INDO, kamera, ll) for ll in [AMBON, (-5.0, 124.0), (-6.0, 115.0), (-5.4, 110.0), BATAVIA,
                                                (-5.6, 104.5), (-6.5, 98.0)]]
    jalur = se.halus(jalur, 3)
    a2 = c.p(0.3, 0.36)
    se.garis_putus(d, jalur, c.p(0.3, 0.55), MERAH_TUA, tebal=6, alpha=a2)
    if a2 > 0:
        for k in range(3):
            f = (c.t * 0.12 + k / 3) % 1
            (x, y), _ = se.titik_di_jalur(jalur, f)
            kapal_layar(d, x, y, 0.28, a2)
        label(d, (170, yb - 90), "← ke Belanda", 44, alpha=c.p(0.5, 0.55))
    a3 = c.p(0.6, 0.65)
    if a3 > 0:
        lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lap)
        dl.rounded_rectangle((150, 1150, 930, 1370), 30, fill=(20, 14, 8, 220))
        se.tempel(img, lap, a3)
        d = ImageDraw.Draw(img, "RGBA")
        s = back_out((c.t / c.d - 0.6) / 0.1)
        besar(d, (540, 1225), "± 18% / TAHUN", int(96 * s) + 1, KUNING, alpha=a3)
        kecil(d, (540, 1320), "dividen, hampir 200 tahun", 46, PUTIH, alpha=a3)
    hdr(img, "Swasta terkaya di zamannya")
    return img


def a_busuk(c):
    img = _langit((40, 25, 15), (14, 8, 5))
    se.glow(img, 540, 900, 500, (200, 140, 60), 0.3)
    d = ImageDraw.Draw(img, "RGBA")
    a = c.p(0.12, 0.18)
    if a > 0:
        logo_voc(img, 540, 760, 0.55, a, retak=c.p(0.15, 0.4))
        d = ImageDraw.Draw(img, "RGBA")
        # koin bocor keluar dari logo ke kantong
        for i in range(10):
            f = (c.t * 0.6 + i / 10) % 1
            x0, y0 = 600, 860
            x1, y1 = 920, 1150
            x = lerp(x0, x1, f)
            y = lerp(y0, y1, f) - 120 * math.sin(f * math.pi)
            koin(d, x, y, 22, a * c.p(0.3, 0.35), math.cos(c.t * 5 + i))
    poin = [("Gaji pegawai kecil", 0.3), ("Dagang buat kantong sendiri", 0.45), ("Penyelundupan di mana-mana", 0.7)]
    for i, (isi, m) in enumerate(poin):
        ai = c.p(m, m + 0.05)
        if ai > 0:
            y = 1060 + i * 100
            lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            dl = ImageDraw.Draw(lap)
            dl.rounded_rectangle((70, y - 42, 780, y + 42), 20, fill=(247, 236, 208, 245), outline=MERAH_TUA + (255,),
                                 width=5)
            dl.text((425, y), isi, font=se.font("caption", 44), fill=MERAH_TUA, anchor="mm")
            se.tempel(img, lap, ai)
    d = ImageDraw.Draw(img, "RGBA")
    kantong(d, 920, 1200, 0.7, c.p(0.42, 0.48), isi=c.p(0.45, 1.0))
    r = 1 - c.p(0.14, 0.18)
    if r > 0:
        overlay_gelap(img, r, (12, 8, 6, 255))
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 720), "TAPI ADA YANG", 110, PUTIH, alpha=r)
        besar(d, (540, 860), "BUSUK…", 150, KUNING, alpha=r)
    hdr(img, "Digerogoti dari dalam", alpha=c.p(0.16, 0.22))
    return img


def batang(img, x, y_dasar, tinggi, lebar, warna, alpha, judul, angka):
    if alpha <= 0.01:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    if tinggi > 2:
        d.rounded_rectangle((x - lebar / 2, y_dasar - tinggi, x + lebar / 2, y_dasar), 18, fill=tuple(warna) + (255,),
                            outline=TINTA + (255,), width=5)
    se.tempel(img, lap, alpha)
    d = ImageDraw.Draw(img, "RGBA")
    se.teks(d, (x, y_dasar + 50), judul, 44, TINTA, nama_font="caption", alpha=alpha)
    se.teks(d, (x, y_dasar - tinggi - 50), angka, 56, TINTA, nama_font="caption", alpha=alpha)


def a_sunat(c):
    img = kertas()
    d = ImageDraw.Draw(img, "RGBA")
    gelap_teks(d, (540, 440), "Contohnya gini…", 60, alpha=c.p(0.0, 0.06))
    yd = 1180
    a1 = c.p(0.08, 0.14)
    batang(img, 300, yd, 240 * ease(c.p(0.08, 0.25)), 220, (90, 130, 190), a1, "Diminta Batavia", "15.000")
    a2 = c.p(0.32, 0.38)
    batang(img, 760, yd, 480 * ease(c.p(0.32, 0.5)), 220, (200, 90, 50), a2, "Ditarik pejabat", "30.000")
    d = ImageDraw.Draw(img, "RGBA")
    se.teks(d, (540, 1300), "(ringgit)", 40, COKLAT, nama_font="tangan", alpha=a1)
    a3 = c.p(0.62, 0.68)
    if a3 > 0:
        # selisih: separuh atas batang kanan dilingkari
        d.rounded_rectangle((635, yd - 490, 885, yd - 235), 20, outline=(220, 30, 30, int(255 * a3)), width=8)
        se.teks(d, (300, yd - 400), "selisih", 52, (200, 30, 25), nama_font="tangan", alpha=a3)
        se.garis_putus(d, [(400, yd - 400), (620, yd - 370)], c.p(0.62, 0.72), (200, 30, 25), tebal=7, alpha=a3)
        pita_teks(img, 560, "Selisihnya? Masuk kantong!", uk=50, alpha=c.p(0.76, 0.8))
    hdr(img, "Setoran disunat")
    return img


def a_perang(c):
    img = _langit((70, 40, 35), (200, 110, 60))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle((0, 1000, W, H), fill=(28, 40, 66, 255))
    for i in range(14):
        yy = 1030 + i * 30
        d.line((0, yy, W, yy + 4), fill=(60, 80, 110, 90), width=2)
    ledak = c.p(0.12, 0.3)
    posisi = [(220, 1080, 0.85), (620, 1110, 0.95), (900, 1250, 0.8), (360, 1280, 0.9)]
    for i, (x, y, s) in enumerate(posisi):
        kapal_layar(d, x, y, s, 1.0, miring=0.8 * ledak if i in (1, 3) else 0.0)
    if ledak > 0.01:
        for i, (x, y, s) in enumerate(posisi):
            asap(d, x, y - 120 * s, c.t + i * 0.7, 0.8, ledak, seed=i, tinggi=380)
        for i, (x, y, s) in enumerate(posisi):
            ph = (c.t * 0.9 + i * 0.37) % 1
            ledakan(img, x + 20 * math.sin(i * 2.1), y - 60 * s, (70 + 50 * (1 - ph)) * s, c.t, ledak, seed=i)
    d = ImageDraw.Draw(img, "RGBA")
    a0 = 1 - c.p(0.45, 0.5)
    if a0 > 0:
        s0 = back_out((c.t / c.d) / 0.1)
        besar(d, (540, 480), "1780–1784", int(120 * s0) + 1, KUNING, alpha=a0)
        kecil(d, (540, 600), "Perang lawan Inggris", 56, PUTIH, alpha=a0)
    a1 = c.p(0.5, 0.55)
    if a1 > 0:
        overlay_gelap(img, a1 * 0.4, (10, 6, 4, 255))
        d = ImageDraw.Draw(img, "RGBA")
        s1 = back_out((c.t / c.d - 0.5) / 0.1)
        besar(d, (540, 500), "RUGI PULUHAN", int(96 * s1) + 1, (255, 120, 90), alpha=a1)
        besar(d, (540, 620), "JUTA GULDEN", int(96 * s1) + 1, (255, 120, 90), alpha=a1)
        cap(img, 540, 800, "UTANG NUMPUK", c.p(0.72, 0.76), skl(c, 0.72), sudut=-8, uk=90)
    hdr(img, "Pukulan terakhir")
    return img


def a_bubar(c):
    img = kertas()
    d = ImageDraw.Draw(img, "RGBA")
    tanggal(img, 540, 650, "31", "DESEMBER", "1799", c.p(0.0, 0.06) * (1 - c.p(0.44, 0.48)), skl(c, 0.0, 0.12))
    logo_voc(img, 540, 1120, 0.45, c.p(0.05, 0.1) * (1 - 0.5 * c.p(0.3, 0.4)), retak=1.0)
    cap(img, 540, 1120, "DIBUBARKAN", c.p(0.25, 0.3), skl(c, 0.25), sudut=-14, uk=110)
    a = c.p(0.45, 0.5)
    if a > 0:
        se.panel(img, (110, 440, 970, 860), alpha=a)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 520), "Aset & utangnya", 54, TINTA, nama_font="caption", alpha=a)
        se.teks(d, (540, 600), "diambil alih pemerintah Belanda", 44, TINTA, nama_font="judul", alpha=a)
        a2 = c.p(0.7, 0.75)
        se.garis_putus(d, [(540, 650), (540, 730)], c.p(0.7, 0.8), MERAH_TUA, tebal=7, alpha=a2)
        se.teks(d, (540, 790), "Lahirlah HINDIA BELANDA", 56, MERAH_TUA, nama_font="caption", alpha=a2)
    hdr(img, "Tamat")
    return img


def a_plesetan(c):
    img = _langit((30, 18, 10), (10, 6, 4))
    se.glow(img, 540, 850, 520, (255, 180, 80), 0.35)
    d = ImageDraw.Draw(img, "RGBA")
    a0 = 1 - c.p(0.1, 0.13)
    if a0 > 0:
        besar(d, (540, 720), "NAH, INI", 130, PUTIH, alpha=a0)
        besar(d, (540, 860), "PLESETANNYA", 110, KUNING, alpha=a0)
    a = c.p(0.13, 0.17)
    if a > 0:
        asli = ["ereenigde", "ostindische", "ompagnie"]
        plesetan = ["ergaan", "nder", "orruptie"]
        huruf = ["V", "O", "C"]
        ganti = c.p(0.52, 0.57)
        for i in range(3):
            y = 540 + i * 170
            besar(d, (170, y), huruf[i], 150, KUNING, alpha=a, stroke=10)
            kata1 = asli[i]
            kata2 = plesetan[i]
            se.teks(d, (250, y + 10), kata1, 64, PUTIH, nama_font="caption", anchor="lm", stroke=6,
                    stroke_warna=GELAP, alpha=a * (1 - ganti))
            se.teks(d, (250, y + 10), kata2, 80, (255, 120, 90), nama_font="caption", anchor="lm", stroke=7,
                    stroke_warna=GELAP, alpha=a * ganti)
        a2 = c.p(0.72, 0.77)
        if a2 > 0:
            pita_teks(img, 1150, "= RUNTUH KARENA KORUPSI", uk=58, alpha=a2, tinggi=130)
            d = ImageDraw.Draw(img, "RGBA")
            kecil(d, (540, 1290), "dipakai orang Belanda sejak ± 1790-an", 40, KREM_LABEL, alpha=a2)
    hdr(img, "VOC = Vergaan Onder Corruptie", alpha=c.p(0.5, 0.56))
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
    a = c.p(0.02, 0.1) * (1 - c.p(0.66, 0.7))
    if a > 0:
        d = ImageDraw.Draw(img, "RGBA")
        tumpukan_koin(d, 300, 1250, 10, 55, a, 0.0, c.t, seed=4)
        tumpukan_koin(d, 780, 1250, 7, 55, a, 0.0, c.t, seed=6)
        logo_voc(img, 540, 1010, 0.42, a, retak=1.0)
        se.panel(img, (90, 420, 990, 700), alpha=a)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 500), "Sebesar apa pun,", 50, TINTA, nama_font="judul", alpha=a)
        se.teks(d, (540, 600), "digerogoti dari dalam = runtuh", 44, MERAH_TUA, nama_font="caption", alpha=a)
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
    Adegan("hook", "Perusahaan terkaya dunia bangkrut. Gara-gara korupsi. Hari ini Hari Antikorupsi Sedunia. "
                   "Dan singkatan nama perusahaan ini sampai diplesetin orang. Jadi apa? "
                   "Tunggu di akhir.", a_hook, transisi=False),
    Adegan("lahir", "Namanya VOC. Lahir dua puluh Maret seribu enam ratus dua, di Belanda. Salah satu perusahaan "
                    "pertama yang sahamnya bisa dibeli orang biasa.", a_lahir),
    Adegan("kuasa", "Dan kuasanya gila. Boleh punya tentara, boleh berperang, bikin perjanjian, sampai nyetak uang "
                    "sendiri. Udah kayak negara.", a_kuasa),
    Adegan("kaya", "Pusatnya di Batavia. Rempah Maluku dimonopoli. Dividennya rata-rata sekitar delapan belas persen "
                   "setahun, hampir dua ratus tahun.", a_kaya),
    Adegan("busuk", "Tapi ada yang busuk dari dalam. Gaji pegawainya kecil. Jadi banyak yang dagang buat kantong "
                    "sendiri, padahal dilarang. Penyelundupan di mana-mana.", a_busuk),
    Adegan("sunat", "Contohnya gini. Batavia minta setoran lima belas ribu ringgit. Pejabatnya narik tiga puluh "
                    "ribu dari daerah. Selisihnya? Masuk kantong sendiri.", a_sunat),
    Adegan("perang", "Lalu perang lawan Inggris, seribu tujuh ratus delapan puluhan. Kapalnya banyak "
                     "hancur, rugi puluhan juta gulden. Utang makin numpuk.", a_perang),
    Adegan("bubar", "Tiga puluh satu Desember seribu tujuh ratus sembilan puluh sembilan, VOC resmi dibubarkan. "
                    "Aset dan utangnya diambil alih pemerintah Belanda. Lahirlah Hindia Belanda.", a_bubar),
    Adegan("plesetan", "Nah, ini plesetannya. Ve O Ce, Vereenigde Oostindische Compagnie, diplesetin jadi Vergaan "
                       "Onder Corruptie. Artinya: runtuh karena korupsi.", a_plesetan),
    Adegan("penutup", "Jadi sebesar apa pun, kalau digerogoti dari dalam, bisa runtuh juga. "
                      "Follow Ngomongin Sejarah buat cerita berikutnya!", a_penutup),
]
