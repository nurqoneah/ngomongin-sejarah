"""Shorts ±88 detik: Pearl Harbor dibom demi minyak kita. Embargo minyak 1941, ladang minyak Hindia Belanda,
serangan 7 Desember 1941, sampai Belanda menyerah di Kalijati 8 Maret 1942.

Hook: Pearl Harbor dibom demi minyak kita → tren: peringatan Pearl Harbor (7 Des) & harga minyak dunia
bergejolak (Des 2026) → open loop: Belanda kehilangan Hindia dalam < 100 hari, gimana bisa? → Jepang perang di
Tiongkok, butuh minyak → embargo AS, Inggris, Belanda 1941 → ladang minyak Tarakan, Balikpapan, Palembang
→ re-hook: "tapi ada satu masalah" armada AS di Hawaii → serangan 7 Des 1941 (353 pesawat, 2.403 tewas)
→ di jam kita sudah 8 Des, Belanda menyatakan perang → Jan 1942 Tarakan, sumur diledakkan sendiri
→ payoff: Kalijati 8 Maret 1942, 90 hari setelah Pearl Harbor → penutup.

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

NAMA_FILE = "pearl-harbor-minyak-hindia-shorts"
SUARA = "id-ID-ArdiNeural"
KECEPATAN = "+15%"
NADA = "-2Hz"
JUDUL = "PEARL HARBOR & MINYAK KITA"

MASKOT = Path(__file__).resolve().parents[3] / "branding" / "maskot.png"
KREM_LABEL = (240, 225, 190)
KUNING = (255, 210, 60)
COKLAT = (120, 80, 45)
MERAH_TUA = (150, 30, 25)
BIRU_TUA = (25, 45, 95)
HIJAU_TUA = (25, 85, 40)
ABU_KAPAL = (70, 78, 88)
ABU_GELAP = (38, 42, 50)
HITAM_MINYAK = (30, 26, 24)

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

JEPANG = [(41.5, 140.0), (40.5, 141.5), (39.0, 141.9), (37.5, 141.0), (35.7, 140.8), (35.0, 139.8), (34.6, 138.3),
          (34.2, 136.5), (33.5, 135.8), (33.9, 134.6), (33.0, 133.0), (32.7, 132.0), (31.0, 131.0), (31.3, 130.2),
          (33.2, 129.6), (34.0, 130.9), (34.4, 131.5), (35.5, 133.2), (35.6, 135.3), (36.9, 136.7), (37.5, 137.3),
          (38.3, 139.4), (39.7, 140.0), (40.8, 139.9)]
HOKKAIDO = [(45.4, 141.9), (44.0, 145.3), (43.0, 145.5), (42.0, 143.3), (41.6, 140.8), (42.6, 139.8), (43.4, 141.3)]
KOREA = [(38.6, 125.2), (37.7, 126.6), (35.0, 126.3), (34.7, 127.6), (35.2, 129.3), (37.5, 129.4), (38.6, 128.3),
         (40.5, 129.5), (42.3, 130.5), (40.0, 124.3)]
SIBERIA = [(45.0, 125.0), (42.6, 130.6), (43.2, 132.0), (45.0, 136.0), (48.5, 140.8), (48.5, 125.0)]
OAHU = [(21.72, 201.95), (21.25, 201.8), (21.28, 202.32), (21.6, 202.35)]
KAUAI = [(22.23, 200.35), (21.88, 200.3), (21.9, 200.65), (22.2, 200.7)]
MAUI = [(21.03, 203.4), (20.6, 203.5), (20.6, 203.95), (20.9, 204.05)]
BIG_ISLAND = [(20.25, 204.1), (19.0, 204.2), (18.9, 204.4), (19.7, 205.0), (20.2, 204.3)]

print("  menyiapkan peta Pasifik...")
PASIFIK = Peta(95, 215, -12, 48, 32, [], [(36, 138, 1.2), (30, 104, 3), (36, 112, 3), (-2, 114, 1.5)],
               seed=60, darat=pd.SEMUA + [JEPANG, HOKKAIDO, KOREA, SIBERIA, OAHU, KAUAI, MAUI, BIG_ISLAND])
TOKYO = (35.7, 139.7)
TIONGKOK = (34.0, 120.0)
HAWAII = (21.35, 202.05)
HINDIA = (-1.5, 114.0)

print("  menyiapkan peta Hindia Belanda...")
INDO = Peta(92, 132, -18, 14, 90, [], [(-2, 114, 1.5), (0, 101, 1.2), (-2, 121, 1.2), (-7.4, 110.4, 0.5)],
            seed=61, darat=pd.SEMUA)
TARAKAN = (3.3, 117.6)
BALIKPAPAN = (-1.27, 116.83)
PALEMBANG = (-2.98, 104.75)
BATAVIA = (-6.13, 106.82)

print("  menyiapkan peta Jawa...")
JAWA = Peta(104.5, 115.5, -9.6, -5.2, 260, [], [(-7.0, 107.6, 0.35), (-7.5, 110.4, 0.3), (-7.3, 110.0, 0.25),
                                                  (-7.9, 112.9, 0.35), (-7.6, 111.6, 0.3)],
            seed=62, darat=[pd.JAWA, pd.SUMATRA, pd.BALI, pd.KALIMANTAN])
KALIJATI = (-6.53, 107.66)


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


def menara_minyak(d, x, by, s=1.0, alpha=1.0, warna=HITAM_MINYAK):
    """Menara bor minyak (derrick) dari rangka besi. by = kaki menara."""
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    c = tuple(warna) + (a,)
    tinggi, lebar = 300 * s, 110 * s
    kiri, kanan = (x - lebar / 2, by), (x + lebar / 2, by)
    puncak_k, puncak_n = (x - 14 * s, by - tinggi), (x + 14 * s, by - tinggi)
    w = max(2, int(7 * s))
    d.line((kiri, puncak_k), fill=c, width=w)
    d.line((kanan, puncak_n), fill=c, width=w)
    for i in range(1, 7):
        f = i / 7
        yl = by - tinggi * f
        xl = lerp(kiri[0], puncak_k[0], f)
        xr = lerp(kanan[0], puncak_n[0], f)
        d.line((xl, yl, xr, yl), fill=c, width=max(2, int(4 * s)))
        f0 = (i - 1) / 7
        d.line((lerp(kiri[0], puncak_k[0], f0), by - tinggi * f0, xr, yl), fill=c, width=max(1, int(3 * s)))
    d.rectangle(_kotak((x - 26 * s, by - tinggi - 22 * s, x + 26 * s, by - tinggi)), fill=c)
    d.rectangle(_kotak((x - 80 * s, by - 6 * s, x + 80 * s, by + 10 * s)), fill=c)


def drum(d, x, y, s=1.0, alpha=1.0, warna=(40, 70, 50)):
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    w, h = 70 * s, 100 * s
    d.rounded_rectangle((x - w, y - h, x + w, y + h), int(14 * s), fill=tuple(warna) + (a,),
                        outline=(20, 20, 20, a), width=max(2, int(5 * s)))
    for f in (-0.45, 0.45):
        d.line((x - w, y + h * f, x + w, y + h * f), fill=(20, 20, 20, a), width=max(2, int(5 * s)))
    se.teks(d, (x, y), "OIL", int(44 * s) + 1, (240, 225, 190), nama_font="caption", alpha=alpha)


def kapal_perang(d, x, y, s=1.0, alpha=1.0, warna=ABU_KAPAL, miring=0.0):
    """Siluet kapal tempur. miring 0..1: kapal oleng/tenggelam."""
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    c = tuple(warna) + (a,)
    gelap = tuple(int(v * 0.6) for v in warna) + (a,)
    y = y + miring * 30 * s
    lambung = [(x - 210 * s, y - 20 * s), (x + 230 * s, y - 26 * s), (x + 190 * s, y + 18 * s), (x - 190 * s, y + 18 * s)]
    d.polygon(lambung, fill=c, outline=gelap)
    d.rectangle(_kotak((x - 70 * s, y - 70 * s, x + 50 * s, y - 20 * s)), fill=c, outline=gelap)
    d.rectangle(_kotak((x - 40 * s, y - 120 * s, x + 10 * s, y - 70 * s)), fill=c, outline=gelap)
    d.line((x - 15 * s, y - 120 * s, x - 15 * s, y - 165 * s), fill=gelap, width=max(2, int(5 * s)))
    d.rectangle(_kotak((x + 60 * s, y - 52 * s, x + 80 * s, y - 20 * s)), fill=gelap)
    for tx in (-150, -105, 110, 155):
        d.rounded_rectangle(_kotak((x + (tx - 22) * s, y - 42 * s, x + (tx + 22) * s, y - 20 * s)), int(8 * s),
                            fill=c, outline=gelap)
        arah = -1 if tx < 0 else 1
        d.line((x + tx * s, y - 34 * s, x + (tx + arah * 50) * s, y - 38 * s), fill=gelap, width=max(2, int(5 * s)))


def pesawat(d, x, y, s=1.0, alpha=1.0, sudut=0.0, warna=(45, 48, 40)):
    """Siluet pesawat dilihat dari atas, menghadap ke kanan, diputar 'sudut' derajat."""
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    cs, sn = math.cos(math.radians(sudut)), math.sin(math.radians(sudut))

    def r(px, py):
        return (x + (px * cs - py * sn) * s, y + (px * sn + py * cs) * s)

    c = tuple(warna) + (a,)
    d.polygon([r(-40, -5), r(40, -6), r(48, 0), r(40, 6), r(-40, 5)], fill=c)
    d.polygon([r(4, -6), r(-10, -58), r(-22, -58), r(-14, -6)], fill=c)
    d.polygon([r(4, 6), r(-10, 58), r(-22, 58), r(-14, 6)], fill=c)
    d.polygon([r(-30, -4), r(-40, -22), r(-46, -22), r(-42, -4)], fill=c)
    d.polygon([r(-30, 4), r(-40, 22), r(-46, 22), r(-42, 4)], fill=c)
    for side in (-1, 1):
        cx, cy = r(-12, side * 38)
        rr = 6 * s
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=(200, 30, 30, a))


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


def pelabuhan(img, t, ledak=1.0, seed=0, n_pesawat=6, kuat_langit=1.0):
    """Pelabuhan saat fajar: bukit, laut, deretan kapal tempur, ledakan, asap, pesawat (ilustratif)."""
    d = ImageDraw.Draw(img, "RGBA")
    # bukit di cakrawala
    pts = [(0, 1010)]
    for i in range(0, W + 60, 60):
        pts.append((i, 1010 - 90 - 70 * math.sin(i / 170 + 1) - 40 * math.sin(i / 63)))
    pts.append((W, 1010))
    d.polygon(pts, fill=(60, 45, 55, 255))
    # laut
    d.rectangle((0, 1000, W, H), fill=(28, 40, 66, 255))
    for i in range(14):
        yy = 1030 + i * 30
        d.line((0, yy, W, yy + 4), fill=(60, 80, 110, 90), width=2)
    # kapal
    posisi = [(170, 1120, 0.62), (520, 1150, 0.7), (880, 1125, 0.62), (330, 1250, 0.75), (760, 1265, 0.78)]
    for i, (x, y, s) in enumerate(posisi):
        kapal_perang(d, x, y, s, 1.0, miring=0.6 * ledak if i in (1, 3) else 0.0)
    # asap & ledakan
    if ledak > 0.01:
        for i, (x, y, s) in enumerate(posisi):
            asap(d, x - 10, y - 60 * s, t + i * 0.7, 1.0, ledak, seed=seed + i, tinggi=600)
        for i, (x, y, s) in enumerate(posisi):
            ph = (t * 0.9 + i * 0.37) % 1
            ledakan(img, x + 30 * math.sin(i * 2.1), y - 40 * s, (80 + 60 * (1 - ph)) * s, t, ledak, seed=seed + i)
        d = ImageDraw.Draw(img, "RGBA")
    # pesawat
    for i in range(n_pesawat):
        fase = (t * 0.12 + i / max(1, n_pesawat)) % 1
        x = lerp(-120, W + 120, fase)
        y = 470 + (i % 3) * 110 + 30 * math.sin(fase * 6 + i)
        pesawat(d, x, y, 0.75 + 0.15 * (i % 2), 1.0, sudut=8 + 4 * math.sin(i))


def langit_fajar():
    img = _langit((30, 20, 40), (235, 130, 70))
    se.glow(img, 540, 1000, 520, (255, 190, 110), 0.5)
    return img


def pengukur(img, cx, cy, isi, alpha=1.0):
    """Indikator bensin: isi 1 = penuh (F), 0 = kosong (E)."""
    if alpha <= 0.01:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    R = 230
    d.pieslice((cx - R, cy - R, cx + R, cy + R), 180, 360, fill=(30, 28, 26, 245), outline=(200, 180, 140, 255),
               width=8)
    for i in range(9):
        ang = math.radians(180 + i * 22.5)
        x0, y0 = cx + (R - 20) * math.cos(ang), cy + (R - 20) * math.sin(ang)
        x1, y1 = cx + (R - 55) * math.cos(ang), cy + (R - 55) * math.sin(ang)
        warna = (220, 50, 40, 255) if i <= 1 else (240, 225, 190, 255)
        d.line((x0, y0, x1, y1), fill=warna, width=6)
    d.text((cx - R + 60, cy - 30), "E", font=se.font("caption", 56), fill=(230, 60, 50), anchor="mm")
    d.text((cx + R - 60, cy - 30), "F", font=se.font("caption", 56), fill=(240, 225, 190), anchor="mm")
    ang = math.radians(180 + 180 * clamp(isi))
    d.line((cx, cy, cx + (R - 40) * math.cos(ang), cy + (R - 40) * math.sin(ang)), fill=(255, 120, 40, 255), width=12)
    d.ellipse((cx - 22, cy - 22, cx + 22, cy + 22), fill=(200, 180, 140, 255))
    d.text((cx, cy - 110), "MINYAK", font=se.font("judul", 46), fill=(240, 225, 190), anchor="mm")
    se.tempel(img, lap, alpha)


def jam(img, cx, cy, r, jam_, menit, alpha=1.0, judul="", sub="", warna=(247, 236, 208)):
    if alpha <= 0.01:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    d.ellipse((cx - r + 10, cy - r + 14, cx + r + 10, cy + r + 14), fill=(0, 0, 0, 110))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=tuple(warna) + (255,), outline=TINTA + (255,), width=10)
    for i in range(12):
        ang = math.radians(i * 30 - 90)
        d.line((cx + (r - 18) * math.cos(ang), cy + (r - 18) * math.sin(ang),
                cx + (r - 42) * math.cos(ang), cy + (r - 42) * math.sin(ang)), fill=TINTA + (255,), width=6)
    am = math.radians(menit * 6 - 90)
    aj = math.radians((jam_ % 12 + menit / 60) * 30 - 90)
    d.line((cx, cy, cx + r * 0.78 * math.cos(am), cy + r * 0.78 * math.sin(am)), fill=TINTA + (255,), width=9)
    d.line((cx, cy, cx + r * 0.5 * math.cos(aj), cy + r * 0.5 * math.sin(aj)), fill=MERAH_TUA + (255,), width=14)
    d.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=TINTA + (255,))
    if judul:
        d.text((cx, cy + r + 60), judul, font=se.font("caption", 54), fill=PUTIH, anchor="mm", stroke_width=6,
               stroke_fill=(25, 15, 5))
    if sub:
        d.text((cx, cy + r + 125), sub, font=se.font("ui", 40), fill=KUNING, anchor="mm", stroke_width=5,
               stroke_fill=(25, 15, 5))
    se.tempel(img, lap, alpha)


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


def api_kecil(d, x, y, t, s=1.0, alpha=1.0):
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    for i in range(5):
        fx = x + (i - 2) * 12 * s
        tg = (40 + 20 * math.sin(t * 9 + i * 1.7)) * s
        d.polygon([(fx - 12 * s, y), (fx, y - tg), (fx + 12 * s, y)], fill=(255, 130 + 30 * (i % 2), 40, a))
    for i in range(6):
        f = (t * 0.6 + i / 6) % 1
        rr = (10 + 22 * f) * s
        yy = y - 40 * s - f * 120 * s
        d.ellipse((x - rr + 10 * f * s, yy - rr, x + rr + 10 * f * s, yy + rr),
                  fill=(35, 32, 30, int(a * 0.8 * (1 - f))))


# ------------------------------------------------------------------ adegan


def a_hook(c):
    img = langit_fajar()
    pelabuhan(img, c.t + 2.0, 1.0, seed=3, n_pesawat=5)
    d = ImageDraw.Draw(img, "RGBA")
    menara_minyak(d, 120, 1330, 0.8, 1.0)
    drum(d, 980, 1290, 0.6, 1.0)
    a_teks = 1 - c.p(0.17, 0.2)
    overlay_gelap(img, 0.35 * a_teks, (10, 6, 4, 255))
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 520), "PEARL HARBOR", 96, PUTIH, alpha=a_teks, stroke=10)
    besar(d, (540, 660), "DIBOM DEMI", 130, KUNING, alpha=a_teks, stroke=11)
    besar(d, (540, 800), "MINYAK KITA", 130, KUNING, alpha=a_teks, stroke=11)
    # nempel tren
    a = c.p(0.19, 0.23) * (1 - c.p(0.4, 0.43))
    if a > 0:
        se.panel(img, (120, 450, 960, 690), alpha=a)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 520), "Lagi rame:", 44, TINTA, nama_font="judul", alpha=a)
        se.teks(d, (540, 610), "harga minyak dunia naik-turun", 46, MERAH_TUA, nama_font="caption", alpha=a)
    a2 = c.p(0.42, 0.46) * (1 - c.p(0.63, 0.66))
    if a2 > 0:
        s2 = back_out((c.t / c.d - 0.42) / 0.1)
        besar(d, (540, 560), "1941", int(170 * s2) + 1, KUNING, alpha=a2, stroke=11)
        se.teks(d, (540, 690), "minyak tanah kita ikut nyulut perang", 46, PUTIH, nama_font="caption", stroke=6,
                stroke_warna=(25, 15, 5), alpha=a2)
    a3 = c.p(0.65, 0.69)
    if a3 > 0:
        overlay_gelap(img, a3 * 0.4, (10, 6, 4, 255))
        d = ImageDraw.Draw(img, "RGBA")
        s3 = back_out((c.t / c.d - 0.65) / 0.1)
        besar(d, (540, 540), "< 100 HARI", int(140 * s3) + 1, KUNING, alpha=a3, stroke=11)
        se.teks(d, (540, 670), "Belanda kehilangan Hindia", 54, PUTIH, nama_font="caption", stroke=6,
                stroke_warna=(25, 15, 5), alpha=a3)
        pita_teks(img, 820, "Gimana bisa? Jawabannya di akhir…", alpha=c.p(0.84, 0.88), uk=46)
    hdr(img, "Lagi rame: harga minyak dunia", alpha=c.p(0.85, 0.95))
    return img


def a_jepang(c):
    kamera = se.kamera_antara(cam(PASIFIK, 31.0, 131.0, 1.0), cam(PASIFIK, 32.0, 132.0, 1.1), ease(c.p(0.0, 1.0)))
    img = se.render_peta(PASIFIK, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    xj, yj = layar(PASIFIK, kamera, TOKYO)
    xt, yt = layar(PASIFIK, kamera, TIONGKOK)
    titik_merah(d, xj, yj, c.t, c.p(0.0, 0.08), r=16)
    label(d, (xj - 130, yj + 90), "JEPANG", 64, alpha=c.p(0.0, 0.08))
    a = c.p(0.12, 0.2)
    label(d, (230, yt + 160), "TIONGKOK", 60, alpha=a)
    if a > 0:
        rng = random.Random(4)
        for i in range(10):
            ex = xt + rng.uniform(-260, 0)
            ey = yt + rng.uniform(-200, 120)
            api_kecil(d, ex, ey, c.t + i, 0.6, a)
    se.kartu(img, 560, 800, "Perang dengan Tiongkok", "sejak 1937", MERAH_TUA, alpha=c.p(0.1, 0.16), tiang=False,
             skala=skl(c, 0.1))
    a2 = c.p(0.42, 0.48)
    if a2 > 0:
        isi = lerp(0.85, 0.12, ease(c.p(0.6, 0.95)))
        pengukur(img, 540, 1220, isi, a2)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 1300), "sumur sendiri cuma sedikit", 40, PUTIH, nama_font="caption", stroke=5,
                stroke_warna=(25, 15, 5), alpha=c.p(0.7, 0.76))
    hdr(img, "Jepang haus minyak")
    return img


def a_embargo(c):
    img = se.latar_tekstur(W, H, 60, warna=(222, 200, 155)).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    se.teks(d, (540, 430), "1941", 110, MERAH_TUA, nama_font="caption", alpha=c.p(0.0, 0.08))
    for i, (nama, warna) in enumerate([("Amerika", BIRU_TUA), ("Inggris", MERAH_TUA), ("Belanda", (200, 100, 30))]):
        m = 0.12 + i * 0.1
        se.kartu(img, 540, 560 + i * 120, nama, "", warna, alpha=c.p(m, m + 0.05), tiang=False, skala=skl(c, m),
                 lebar=360)
    d = ImageDraw.Draw(img, "RGBA")
    # drum minyak berangkat ke Jepang, lalu distop
    k = ease(c.p(0.35, 0.65))
    a = c.p(0.35, 0.4)
    se.garis_putus(d, [(200, 1060), (880, 1060)], c.p(0.35, 0.6), COKLAT, tebal=6, alpha=a)
    drum(d, lerp(200, 560, k), 1060, 0.75, a)
    d.ellipse((840, 1020, 920, 1100), fill=(220, 35, 30, int(255 * a)), outline=PUTIH + (int(255 * a),), width=4)
    label(d, (880, 1150), "Jepang", 52, alpha=a)
    a2 = c.p(0.66, 0.7)
    cap(img, 560, 1240, "DISETOP!", a2, skl(c, 0.66), uk=110)
    hdr(img, "Keran minyak ditutup")
    return img


def a_hindia(c):
    kamera = se.kamera_antara(cam(INDO, 2.0, 112.0, 0.7), cam(INDO, -0.5, 111.0, 0.7), ease(c.p(0.0, 1.0)))
    img = se.render_peta(INDO, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    for i, (nama, ll, dx, dy) in enumerate([("Tarakan", TARAKAN, 0, -60), ("Balikpapan", BALIKPAPAN, 30, 60),
                                            ("Palembang", PALEMBANG, -10, 70)]):
        m = 0.22 + i * 0.13
        a = c.p(m, m + 0.05)
        x, y = layar(INDO, kamera, ll)
        menara_minyak(d, x, y, 0.32 * skl(c, m), a)
        label(d, (x + dx, y + dy), nama, 46, alpha=a)
    xb, yb = layar(INDO, kamera, BATAVIA)
    a = c.p(0.66, 0.72)
    d.ellipse((xb - 10, yb - 10, xb + 10, yb + 10), fill=TINTA + (int(255 * a),))
    label(d, (xb + 10, yb + 50), "Batavia", 40, alpha=a)
    se.kartu(img, 540, 470, "Hindia Belanda", "ladang minyak di mana-mana", COKLAT, alpha=c.p(0.0, 0.08),
             tiang=False, skala=skl(c, 0.0))
    hdr(img, "Di selatan: lautan minyak")
    return img


def a_rencana(c):
    k = ease(c.p(0.3, 0.62))
    kamera = se.kamera_antara(cam(PASIFIK, 20.0, 125.0, 1.0), cam(PASIFIK, 20.0, 192.0, 1.0), k)
    img = se.render_peta(PASIFIK, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    xj, yj = layar(PASIFIK, kamera, TOKYO)
    xh, yh = layar(PASIFIK, kamera, HAWAII)
    xi, yi = layar(PASIFIK, kamera, HINDIA)
    titik_merah(d, xj, yj, c.t, 1.0, r=14)
    label(d, (xj - 60, yj - 60), "Jepang", 54)
    label(d, (xi, yi + 80), "Hindia Belanda", 50)
    se.garis_putus(d, se.halus([(xj, yj), (xj - 120, yj + 400), (xi + 60, yi - 200), (xi, yi)], 3), c.p(0.22, 0.32),
                   MERAH_TUA, tebal=7)
    # armada AS
    a = c.p(0.55, 0.62)
    if a > 0:
        titik_merah(d, xh, yh, c.t, a, r=16)
        label(d, (xh, yh + 80), "Hawaii", 58, alpha=a)
        for i in range(6):
            kapal_perang(d, xh - 150 + (i % 3) * 140, yh - 160 - (i // 3) * 90, 0.28, a, warna=(55, 75, 120))
        se.kartu(img, 540, 1250, "Armada Pasifik Amerika", "Pearl Harbor", BIRU_TUA, alpha=a, tiang=False,
                 skala=skl(c, 0.55))
    a2 = c.p(0.78, 0.82)
    if a2 > 0:
        d = ImageDraw.Draw(img, "RGBA")
        se.garis_putus(d, [(xh - 80, yh - 60), (xh - 900, yh + 200)], c.p(0.78, 0.9), (200, 30, 25), tebal=8)
        cap(img, 540, 600, "HANCURKAN DULUAN", a2, skl(c, 0.82), sudut=-6, uk=74)
    r = 1 - c.p(0.17, 0.22)
    if r > 0:
        overlay_gelap(img, r, (12, 8, 6, 255))
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 720), "TAPI ADA", 120, PUTIH, alpha=r)
        besar(d, (540, 860), "SATU MASALAH…", 110, KUNING, alpha=r)
    hdr(img, "Rencana nekat", alpha=c.p(0.2, 0.26))
    return img


def a_serangan(c):
    img = langit_fajar()
    ledak = c.p(0.3, 0.45)
    pelabuhan(img, c.t, ledak, seed=11, n_pesawat=int(lerp(3, 10, c.p(0.0, 0.5))))
    d = ImageDraw.Draw(img, "RGBA")
    a0 = 1 - c.p(0.3, 0.34)
    if a0 > 0:
        s0 = back_out((c.t / c.d) / 0.1)
        besar(d, (540, 560), "7 DESEMBER 1941", int(96 * s0) + 1, KUNING, alpha=a0)
        se.teks(d, (540, 670), "Minggu pagi, Hawaii", 52, PUTIH, nama_font="caption", stroke=6,
                stroke_warna=(25, 15, 5), alpha=a0)
    a1 = c.p(0.34, 0.4) * (1 - c.p(0.66, 0.7))
    if a1 > 0:
        n = int(lerp(0, 353, ease(c.p(0.34, 0.55))))
        besar(d, (540, 560), f"{n} PESAWAT", 120, KUNING, alpha=a1)
    a2 = c.p(0.7, 0.75)
    if a2 > 0:
        overlay_gelap(img, a2 * 0.35, (10, 6, 4, 255))
        d = ImageDraw.Draw(img, "RGBA")
        n = int(lerp(0, 2403, ease(c.p(0.7, 0.9))))
        besar(d, (540, 560), f"{n:,}".replace(",", ".") + " TEWAS", 120, (255, 120, 90), alpha=a2)
        se.teks(d, (540, 690), "orang Amerika", 54, PUTIH, nama_font="caption", stroke=6, stroke_warna=(25, 15, 5),
                alpha=a2)
    hdr(img, "Pearl Harbor, Hawaii")
    return img


def a_jamkita(c):
    img = _langit((20, 22, 40), (8, 8, 16))
    se.glow(img, 540, 900, 520, (120, 140, 220), 0.35)
    jam(img, 300, 760, 170, 7, 55, c.p(0.0, 0.1), "HAWAII", "7 Des · pagi")
    a = c.p(0.12, 0.2)
    jam(img, 780, 760, 170, 2, 0, a, "JAWA", "8 Des · dini hari", warna=(255, 235, 170))
    d = ImageDraw.Draw(img, "RGBA")
    if a > 0:
        se.garis_putus(d, [(490, 760), (590, 760)], c.p(0.12, 0.22), KUNING, tebal=7)
    a2 = c.p(0.55, 0.6)
    if a2 > 0:
        se.panel(img, (90, 1080, 990, 1330), alpha=a2)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 1150), "Hari itu juga, Belanda", 46, TINTA, nama_font="judul", alpha=a2)
        se.teks(d, (540, 1250), "MENYATAKAN PERANG", 66, MERAH_TUA, nama_font="caption", alpha=a2)
    hdr(img, "Di jam kita")
    return img


def a_serbuan(c):
    kamera = se.kamera_antara(cam(INDO, 3.0, 114.0, 0.72), cam(INDO, -0.5, 111.0, 0.68), ease(c.p(0.0, 0.9)))
    img = se.render_peta(INDO, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    titik = [(TARAKAN, "Tarakan", 0.05, (0, -70)), (BALIKPAPAN, "Balikpapan", 0.62, (40, 70)),
             (PALEMBANG, "Palembang", 0.8, (-10, 80))]
    for ll, nama, m, (dx, dy) in titik:
        x, y = layar(INDO, kamera, ll)
        a = c.p(m, m + 0.06)
        if a <= 0:
            continue
        asal = (x + 160, y - 420) if nama != "Palembang" else (x + 60, y - 460)
        se.garis_putus(d, [asal, (x, y)], c.p(m, m + 0.1), MERAH_TUA, tebal=7)
        menara_minyak(d, x, y, 0.3, a)
        label(d, (x + dx, y + dy), nama, 46, alpha=a)
    # Tarakan: sumur diledakkan sendiri
    x, y = layar(INDO, kamera, TARAKAN)
    a2 = c.p(0.3, 0.36)
    if a2 > 0:
        ledakan(img, x, y - 60, 70 * skl(c, 0.3), c.t, a2 * (1 - 0.4 * c.p(0.6, 0.8)), seed=5)
        d = ImageDraw.Draw(img, "RGBA")
        api_kecil(d, x - 30, y, c.t, 1.0, a2)
        api_kecil(d, x + 40, y + 10, c.t + 1, 0.8, a2)
    se.kartu(img, 540, 470, "11 Januari 1942", "Jepang mendarat di Tarakan", MERAH_TUA, alpha=c.p(0.0, 0.08),
             tiang=False, skala=skl(c, 0.0))
    se.kartu(img, 540, 1270, "Sumur diledakkan Belanda sendiri", "biar nggak direbut utuh", COKLAT,
             alpha=c.p(0.3, 0.36) * (1 - c.p(0.6, 0.64)), tiang=False, skala=skl(c, 0.3))
    if c.p(0.62, 0.64) > 0:
        a = c.p(0.82, 0.86)
        for ll in (BALIKPAPAN, PALEMBANG):
            px, py = layar(INDO, kamera, ll)
            api_kecil(d, px, py, c.t, 0.8, c.p(0.66, 0.7) if ll == BALIKPAPAN else a)
    hdr(img, "Jepang datang")
    return img


def a_kalijati(c):
    kamera = se.kamera_antara(cam(JAWA, -7.2, 108.6, 1.68), cam(JAWA, -6.9, 107.8, 1.85), ease(c.p(0.0, 0.5)))
    img = se.render_peta(JAWA, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    xk, yk = layar(JAWA, kamera, KALIJATI)
    a = c.p(0.22, 0.3)
    titik_merah(d, xk, yk, c.t, a, r=18)
    label(d, (xk, yk + 80), "Kalijati, Subang", 58, alpha=a * (1 - c.p(0.6, 0.63)))
    a0 = 1 - c.p(0.14, 0.18)
    if a0 > 0:
        overlay_gelap(img, a0 * 0.8, (12, 8, 6, 255))
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 720), "NAH, INI", 130, PUTIH, alpha=a0)
        besar(d, (540, 860), "JAWABANNYA", 120, KUNING, alpha=a0)
    se.kartu(img, 540, 470, "8 Maret 1942", "Belanda menyerah tanpa syarat", MERAH_TUA, alpha=c.p(0.2, 0.26),
             tiang=False, skala=skl(c, 0.2))
    a2 = c.p(0.62, 0.67)
    if a2 > 0:
        overlay_gelap(img, a2 * 0.45, (12, 8, 6, 255))
        d = ImageDraw.Draw(img, "RGBA")
        s = back_out((c.t / c.d - 0.62) / 0.12)
        besar(d, (540, 800), "90 HARI", int(200 * s) + 1, KUNING, alpha=a2, stroke=12)
        se.teks(d, (540, 950), "setelah Pearl Harbor", 56, PUTIH, nama_font="caption", stroke=6,
                stroke_warna=(25, 15, 5), alpha=a2)
    hdr(img, "Akhir Hindia Belanda", alpha=c.p(0.18, 0.24))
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
        d = ImageDraw.Draw(img, "RGBA")
        menara_minyak(d, 260, 1250, 0.9, a, warna=(25, 18, 12))
        menara_minyak(d, 560, 1280, 1.1, a, warna=(25, 18, 12))
        menara_minyak(d, 850, 1240, 0.8, a, warna=(25, 18, 12))
        se.panel(img, (90, 420, 990, 700), alpha=a)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 500), "Minyak bukan cuma soal SPBU", 46, TINTA, nama_font="judul", alpha=a)
        se.teks(d, (540, 600), "dulu, ia mengubah nasib bangsa", 42, MERAH_TUA, alpha=a)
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
    Adegan("hook", "Pearl Harbor dibom demi minyak kita. Beneran. Lagi rame harga minyak dunia naik turun? Dulu, "
                   "minyak dari tanah kita ikut bikin Perang Pasifik meledak. Dan Belanda kehilangan Hindia "
                   "nggak sampai seratus hari. Gimana bisa?", a_hook, transisi=False),
    Adegan("jepang", "Waktu itu Jepang lagi perang di Tiongkok. Kapal, tank, pesawat, semuanya butuh minyak. Tapi "
                     "sumurnya sendiri cuma sedikit.", a_jepang),
    Adegan("embargo", "Tahun seribu sembilan ratus empat puluh satu, Amerika, Inggris, dan Belanda kompak menyetop "
                      "minyak buat Jepang. Kerannya ditutup.", a_embargo),
    Adegan("hindia", "Padahal di selatan, ada ladang minyak yang menggiurkan. Tarakan, Balikpapan, Palembang. "
                     "Semuanya di Hindia Belanda.", a_hindia),
    Adegan("rencana", "Tapi ada satu masalah. Armada Amerika di Hawaii bisa nyegat. Jadi Jepang bikin rencana nekat: "
                      "hancurkan armadanya duluan.", a_rencana),
    Adegan("serangan", "Minggu pagi, tujuh Desember seribu sembilan ratus empat puluh satu. Tiga ratus lima puluh "
                       "tiga pesawat Jepang menyerang Pearl Harbor. Lebih dari dua ribu empat ratus orang Amerika "
                       "tewas.", a_serangan),
    Adegan("jamkita", "Di jam kita, itu sudah delapan Desember dini hari. Hari itu juga, Belanda menyatakan perang "
                      "ke Jepang.", a_jamkita),
    Adegan("serbuan", "Sebulan kemudian, Jepang mendarat di Tarakan. Belanda ngeledakin "
                      "sumur minyaknya sendiri, biar nggak direbut utuh. Lalu Balikpapan. Lalu Palembang.", a_serbuan),
    Adegan("kalijati", "Nah, ini jawabannya. Delapan Maret seribu sembilan ratus empat puluh dua, di Kalijati, "
                       "Subang, Belanda menyerah tanpa syarat. Cuma sembilan puluh hari setelah Pearl Harbor.",
           a_kalijati),
    Adegan("penutup", "Jadi minyak bukan cuma soal harga di SPBU. Dulu, minyak bisa mengubah nasib bangsa. "
                      "Follow Ngomongin Sejarah buat cerita berikutnya!", a_penutup),
]
