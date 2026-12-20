"""Shorts ±88 detik: Desember artinya "bulan kesepuluh" — kenapa sekarang jadi bulan ke-12?

Tren pemicu: permainan kata "Desember D-nya apa?" yang ramai lagi di media sosial (Desember 2026).
Ilustrasi: lembar kalender, ubin nama bulan, peta Laut Tengah (Roma), batang 304 hari, salju.
Tidak menampilkan wajah tokoh: hanya kartu nama, ubin, dan benda.
Waktu animasi di dalam adegan pakai fraksi durasi: ctx.p(0.2, 0.5).
"""

import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import shorts_engine as se
from shorts_engine import MERAH, PUTIH, TINTA, W, H, KUNING, Adegan, Peta, back_out, clamp, lerp

NAMA_FILE = "desember-bulan-kesepuluh-shorts"
SUARA = "id-ID-ArdiNeural"
KECEPATAN = "+15%"
NADA = "-2Hz"
JUDUL = "DESEMBER = 10?"

MASKOT = Path(__file__).resolve().parents[3] / "branding" / "maskot.png"
KREM = (250, 238, 205)
COKLAT = (120, 80, 45)
BIRU = (30, 70, 130)
HIJAU_TUA = (30, 110, 60)
MERAH_CAP = (200, 30, 25)
MERAH_TUA = (170, 30, 20)
TERANG = (255, 235, 190)
ABU = (90, 70, 50)
ES = (170, 215, 245)
EMAS = (232, 180, 60)
KUNING_MUDA = (255, 232, 140)
MERAH_MUDA = (255, 205, 195)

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

# ------------------------------------------------------------------ peta Laut Tengah (garis pantai kasar)

EROPA = [(53, -1), (53, 27), (41, 27), (40.6, 26), (40.9, 24.5), (40.2, 23.7), (40.5, 22.8), (39.2, 23.2),
         (38.0, 24.0), (37.9, 23.0), (36.5, 22.5), (37.0, 21.6), (38.3, 21.2), (39.5, 20.2), (40.5, 19.4),
         (41.8, 19.5), (42.5, 18.5), (43.5, 16.0), (44.8, 14.6), (45.3, 13.7), (45.7, 13.6), (45.4, 12.3),
         (44.5, 12.3), (43.6, 13.5), (42.0, 14.8), (41.9, 16.1), (41.2, 16.6), (40.6, 18.0), (39.8, 18.4),
         (40.4, 17.0), (39.6, 16.6), (39.0, 17.1), (38.0, 16.2), (37.95, 15.65), (38.9, 16.1), (40.0, 15.6),
         (40.7, 14.5), (41.25, 13.3), (41.75, 12.25), (42.4, 11.2), (43.5, 10.3), (44.1, 9.8), (44.4, 8.9),
         (43.8, 7.6), (43.2, 6.0), (43.4, 4.6), (43.3, 3.4), (42.4, 3.1), (41.3, 2.1), (40.5, 0.5), (39.5, -0.2),
         (39.5, -1)]
SISILIA = [(38.2, 15.6), (37.0, 15.3), (36.7, 15.0), (37.1, 14.0), (37.6, 12.5), (38.1, 12.6), (38.0, 14.0)]
SARDINIA = [(41.2, 9.3), (40.5, 9.8), (39.2, 9.6), (38.9, 8.8), (39.2, 8.4), (40.6, 8.2), (41.0, 8.3)]
KORSIKA = [(43.0, 9.4), (42.0, 9.5), (41.4, 9.2), (41.9, 8.6), (42.6, 8.7)]
AFRIKA = [(35.8, -1), (36.8, 3), (36.9, 7.5), (37.3, 9.8), (36.9, 11.0), (35.5, 11.0), (34.3, 10.1), (33.6, 10.9),
          (32.9, 12.5), (32.4, 15.2), (31.0, 17.5), (30.3, 19.2), (31.5, 20.0), (32.9, 21.7), (32.6, 23.1),
          (31.9, 25.0), (31.4, 27), (29, 27), (29, -1)]
KRETA = [(35.6, 23.6), (35.2, 24.0), (35.0, 25.5), (35.3, 26.2), (35.4, 25.0)]

print("  menyiapkan peta Laut Tengah...")
LAUT_TENGAH = Peta(0, 26, 30, 52, 110, [], [(46.3, 8.5, 1.2), (46.6, 12.0, 1.0), (43.6, 12.0, 0.6),
                                             (41.6, 14.3, 0.6), (39.3, 16.4, 0.4)],
                   seed=66, darat=[EROPA, SISILIA, SARDINIA, KORSIKA, AFRIKA, KRETA])
ROMA = (41.9, 12.5)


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


def titik(img, kamera, peta, ll, warna=MERAH, r=15, denyut=0.0):
    x, y = kamera.layar(*peta.px(*ll))
    if denyut:
        se.glow(img, x, y, 150, (255, 210, 110), denyut)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse((x - r, y - r, x + r, y + r), fill=warna + (255,), outline=PUTIH + (255,), width=4)
    return x, y


# ------------------------------------------------------------------ ilustrasi

def kalender(img, cx, cy, atas, besar_, bawah, warna, s=1.0, alpha=1.0, sudut=0.0, warna_besar=TINTA):
    """Lembar kalender sobek: pita warna (atas), tulisan besar, keterangan."""
    if alpha <= 0.01 or s <= 0.01:
        return
    lw, lh = int(400 * s), int(480 * s)
    lap = Image.new("RGBA", (lw + 80, lh + 80), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    ox, oy = 40, 40
    d.rounded_rectangle((ox + 8, oy + 12, ox + lw + 8, oy + lh + 12), 22, fill=(0, 0, 0, 110))
    d.rounded_rectangle((ox, oy, ox + lw, oy + lh), 22, fill=(252, 246, 228, 255), outline=(60, 40, 25, 255),
                        width=max(3, int(6 * s)))
    d.rounded_rectangle((ox, oy, ox + lw, oy + 110 * s), 22, fill=warna + (255,))
    d.rectangle((ox, oy + 70 * s, ox + lw, oy + 110 * s), fill=warna + (255,))
    for i in range(2):
        hx = ox + lw * (0.28 + 0.44 * i)
        d.ellipse((hx - 14 * s, oy - 14 * s, hx + 14 * s, oy + 22 * s), fill=(60, 40, 25, 255))
    d.text((ox + lw / 2, oy + 58 * s), atas, font=se.font("caption", int(44 * s) + 1), fill=PUTIH, anchor="mm")
    d.text((ox + lw / 2, oy + 255 * s), besar_, font=se.font("caption", int(190 * s) + 1), fill=warna_besar,
           anchor="mm")
    d.text((ox + lw / 2, oy + 415 * s), bawah, font=se.font("ui", int(38 * s) + 1), fill=ABU, anchor="mm")
    if sudut:
        lap = lap.rotate(sudut, resample=Image.BICUBIC, expand=True)
    se.tempel(img, lap, alpha, (int(cx - lap.width / 2), int(cy - lap.height / 2)))


def ubin(img, cx, cy, no, nama, sub="", warna=COKLAT, s=1.0, alpha=1.0, lw=440, lh=130, isi=KREM, tinta=TINTA,
         coret=0.0, uk=46):
    """Ubin nama bulan: lencana nomor (opsional) + nama + keterangan."""
    if alpha <= 0.01 or s <= 0.05:
        return
    w, h = int(lw * s), int(lh * s)
    lap = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    ox, oy = 30, 30
    d.rounded_rectangle((ox + 6, oy + 9, ox + w + 6, oy + h + 9), int(22 * s), fill=(0, 0, 0, 110))
    d.rounded_rectangle((ox, oy, ox + w, oy + h), int(22 * s), fill=isi + (255,), outline=warna + (255,),
                        width=max(3, int(6 * s)))
    tx = ox + w / 2
    if no != "":
        r = h * 0.36
        bx = ox + h * 0.5
        d.ellipse((bx - r, oy + h / 2 - r, bx + r, oy + h / 2 + r), fill=warna + (255,))
        d.text((bx, oy + h / 2), str(no), font=se.font("caption", int(r * 1.0) + 1), fill=PUTIH, anchor="mm")
        tx = ox + h * 0.9 + (w - h * 0.9) / 2 - 6 * s
    if sub:
        d.text((tx, oy + h * 0.36), nama, font=se.font("judul", int(uk * s) + 1), fill=tinta, anchor="mm")
        d.text((tx, oy + h * 0.75), sub, font=se.font("ui", int(uk * 0.6 * s) + 1), fill=ABU, anchor="mm")
    else:
        d.text((tx, oy + h / 2), nama, font=se.font("judul", int(uk * s) + 1), fill=tinta, anchor="mm")
    if coret > 0:
        d.line((ox + 14, oy + h / 2, ox + 14 + (w - 28) * clamp(coret), oy + h / 2), fill=MERAH_CAP + (255,),
               width=max(4, int(10 * s)))
    se.tempel(img, lap, alpha, (int(cx - lap.width / 2), int(cy - lap.height / 2)))


def balon(img, cx, cy, isi, warna=KREM, alpha=1.0, s=1.0, ekor=1, uk=44, tinta=TINTA):
    """Balon ucapan."""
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


def salju(img, t, kuat=1.0, seed=12):
    if kuat <= 0.01:
        return
    lap = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    rng = random.Random(seed)
    for _ in range(int(130 * kuat)):
        x0 = rng.uniform(0, W)
        v = rng.uniform(90, 220)
        y = (rng.uniform(0, H) + t * v) % H
        x = x0 + math.sin(t * 1.5 + x0) * 18
        r = rng.uniform(3, 8)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(240, 248, 255, int(rng.uniform(110, 220) * kuat)))
    img.alpha_composite(lap)


def panah(d, x0, x1, y, warna=PUTIH, alpha=1.0, tebal=12):
    if alpha <= 0.01:
        return
    c = warna + (int(255 * alpha),)
    d.line((x0, y, x1 - 10, y), fill=c, width=tebal)
    d.polygon([(x1, y), (x1 - 30, y - 24), (x1 - 30, y + 24)], fill=c)


# ------------------------------------------------------------------ adegan

def a_hook(c):
    img = latar((70, 18, 26), (14, 8, 16), (255, 150, 90), 0.5 + 0.1 * math.sin(c.t * 6), 960)
    d = ImageDraw.Draw(img, "RGBA")
    s = 0.88 + 0.12 * back_out(c.t / 0.3)
    besar(d, (540, 410), "DESEMBER", int(160 * s), PUTIH, stroke=13)
    besar(d, (540, 560), "= BULAN KESEPULUH", int(84 * s), KUNING, stroke=11)
    # A: kalender "12" + stempel "DECEM = 10"
    a = 1 - c.p(0.19, 0.22)
    d_ = c.p(0.7, 0.73) * (1 - c.p(0.86, 0.89))
    k = max(a, d_)
    if k > 0:
        kalender(img, 540, 920, "DESEMBER", "12", "bulan kedua belas", MERAH_TUA, 1.2 * s, k,
                 sudut=math.sin(c.t * 2.5) * 2, warna_besar=MERAH_TUA if d_ > 0 else TINTA)
        cap(img, 720, 1290, "DECEM = 10", k, s, sudut=-7, uk=78, warna=BIRU)
    # B: tren "Desember D-nya apa?"
    b = c.p(0.2, 0.24) * (1 - c.p(0.37, 0.4))
    if b > 0:
        balon(img, 540, 760 + math.sin(c.t * 3) * 5, "Desember D-nya apa?", alpha=b, s=1.5 * skl(c, 0.2), uk=48)
        for i, (x, y, isi) in enumerate(((250, 980, "Duit?"), (800, 1010, "Diskon?"), (520, 1150, "Doa?"))):
            m = 0.25 + i * 0.03
            balon(img, x, y + math.sin(c.t * 3 + i) * 5, isi, (225, 235, 250), b * c.p(m, m + 0.04),
                  1.1 * skl(c, m), ekor=1 if i % 2 == 0 else -1)
        se.kartu(img, 540, 1290, "Lagi rame di medsos", "tren Desember 2026", MERAH, alpha=b, tiang=False, skala=1.3)
    # C: D = decem = sepuluh
    e = c.p(0.4, 0.43) * (1 - c.p(0.69, 0.72))
    if e > 0:
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 760), "D-NYA = DECEM", int(104 * skl(c, 0.4)) + 1, PUTIH, alpha=e)
        kecil(d, (540, 870), "bahasa Latin, artinya:", 44, e * c.p(0.54, 0.58))
        besar(d, (540, 1080), "10", int(330 * skl(c, 0.62)) + 1, KUNING, alpha=e * c.p(0.62, 0.65), stroke=16)
    # E: kok geser dua?
    g = c.p(0.88, 0.91)
    if g > 0:
        se.tint(img, (10, 6, 14), 0.35 * g)
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 800), "KE-10 → KE-12", int(110 * skl(c, 0.88)) + 1, PUTIH, alpha=g)
        cap(img, 540, 1020, "KOK GESER DUA?", c.p(0.91, 0.94), skl(c, 0.91, 0.06), sudut=-5, uk=88)
    return img


def a_angka(c):
    img = latar((22, 40, 84), (8, 12, 28), (255, 200, 120), 0.35)
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 420), "BUKAN CUMA DESEMBER", int(72 * back_out(c.t / 0.3)) + 1, PUTIH)
    baris = [("September", "septem = 7", "KE-9", 0.18), ("Oktober", "octo = 8", "KE-10", 0.41),
             ("November", "novem = 9", "KE-11", 0.61), ("Desember", "decem = 10", "KE-12", 0.04)]
    urut = [3, 0, 1, 2]  # Desember sudah tampil dari awal, di baris paling bawah
    for pos, i in enumerate(sorted(urut)):
        nama, latin, ke, mulai = baris[i]
        aa = c.p(mulai, mulai + 0.06)
        if aa <= 0:
            continue
        y = 580 + i * 170
        se.panel(img, (60, y - 70, 1020, y + 70), alpha=aa)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (100, y), nama, 52, TINTA, nama_font="judul", anchor="lm", alpha=aa)
        se.teks(d, (590, y), latin, 40, BIRU, nama_font="caption", anchor="mm", alpha=aa)
        if aa > 0.5:
            d.rounded_rectangle((770, y - 44, 990, y + 44), 20, fill=MERAH_CAP + (int(255 * aa),))
            se.teks(d, (880, y), ke, 50, PUTIH, nama_font="caption", alpha=aa)
    cap(img, 540, 1290, "SEMUA GESER DUA", c.p(0.83, 0.88), skl(c, 0.83), sudut=-4, uk=80)
    hdr(img, "Arti nama bulan")
    return img


def a_roma(c):
    kamera = se.kamera_antara(cam(LAUT_TENGAH, 41.0, 12.5, 0.82), cam(LAUT_TENGAH, 41.6, 12.6, 1.7), c.p(0.0, 0.5))
    img = se.render_peta(LAUT_TENGAH, kamera)
    se.tint(img, (12, 8, 4), 0.15)
    x, y = titik(img, kamera, LAUT_TENGAH, ROMA, MERAH, denyut=0.7 + 0.3 * math.sin(c.t * 6))
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 420), "ROMA KUNO", int(140 * back_out(c.t / 0.3)) + 1, KUNING, stroke=12)
    se.kartu(img, clamp(x, 300, 780), y - 40, "Roma", "", MERAH, alpha=c.p(0.1, 0.18), skala=1.7)
    se.kartu(img, 540, 1270, "Lebih dari 2.700 tahun lalu", "kalender pertama Roma, menurut tradisi", BIRU,
             alpha=c.p(0.28, 0.36), tiang=False, skala=1.4 * skl(c, 0.28))
    cap(img, 540, 580, "CUMA 10 BULAN", c.p(0.74, 0.8), skl(c, 0.74), sudut=-5, uk=84)
    hdr(img, "Mundur jauh")
    return img


BULAN_10 = [("Maret", "Martius"), ("April", "Aprilis"), ("Mei", "Maius"), ("Juni", "Iunius"),
            ("Quintilis", "bulan kelima"), ("Sextilis", "bulan keenam"), ("September", "septem = 7"),
            ("Oktober", "octo = 8"), ("November", "novem = 9"), ("Desember", "decem = 10")]


def a_sepuluh(c):
    img = latar((70, 48, 22), (20, 12, 8), (255, 210, 130), 0.4)
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 420), "TAHUN MULAI: MARET", int(76 * back_out(c.t / 0.3)) + 1, PUTIH, alpha=1 - c.p(0.26, 0.3))
    besar(d, (540, 420), "HABIS DI: DESEMBER", int(76 * skl(c, 0.3)) + 1, KUNING, alpha=c.p(0.3, 0.35), stroke=11)
    for i, (nama, sub) in enumerate(BULAN_10):
        kol, bar = i // 5, i % 5
        mulai = 0.02 + i * 0.04
        aa = c.p(mulai, mulai + 0.05)
        terakhir = i == 9 and c.t / c.d > 0.44
        pertama = i == 0
        ubin(img, 285 + kol * 510, 580 + bar * 152, i + 1, nama, sub,
             MERAH_CAP if terakhir else (HIJAU_TUA if pertama else COKLAT),
             (1.08 + 0.03 * math.sin(c.t * 8)) if terakhir else skl(c, mulai, 0.08), aa, lw=470, lh=132,
             isi=KUNING_MUDA if terakhir else KREM, uk=42)
    cap(img, 540, 1328, "KE-10. PAS!", c.p(0.78, 0.83), skl(c, 0.78), sudut=-3, uk=68, warna=HIJAU_TUA)
    hdr(img, "Kalender 10 bulan")
    return img


def a_dingin(c):
    k = c.p(0.46, 0.58)
    img = latar(se.lerp_rgb((70, 18, 26), (20, 44, 84), k), (10, 10, 22), se.lerp_rgb((255, 150, 90), (150, 200, 255), k),
                0.45)
    d = ImageDraw.Draw(img, "RGBA")
    a0 = 1 - c.p(0.14, 0.17)
    besar(d, (540, 700), "TAPI INI", int(130 * back_out(c.t / 0.3)) + 1, PUTIH, alpha=a0)
    besar(d, (540, 870), "YANG ANEH", int(130 * back_out(c.t / 0.3)) + 1, KUNING, alpha=a0, stroke=12)
    b = c.p(0.17, 0.21)
    if b > 0:
        salju(img, c.t, k)
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 420), "10 BULAN =", int(84 * skl(c, 0.17)) + 1, PUTIH, alpha=b)
        besar(d, (540, 560), "304 HARI", int(140 * skl(c, 0.27)) + 1, KUNING, alpha=c.p(0.27, 0.31), stroke=12)
        # batang setahun
        x0, x1, y0, y1 = 90, 990, 700, 800
        xs = x0 + (x1 - x0) * 304 / 365
        d.rounded_rectangle((x0 - 6, y0 - 6, x1 + 6, y1 + 6), 18, fill=(0, 0, 0, int(150 * b)),
                            outline=PUTIH + (int(255 * b),), width=4)
        isi = c.p(0.22, 0.4)
        if isi > 0:
            d.rectangle((x0, y0, x0 + (xs - x0) * isi, y1), fill=EMAS + (255,))
            se.teks(d, ((x0 + xs) / 2, (y0 + y1) / 2), "10 bulan bernama", 40, TINTA, nama_font="caption",
                    alpha=c.p(0.34, 0.4))
        if k > 0:
            d.rectangle((xs, y0, xs + (x1 - xs) * k, y1), fill=ES + (255,))
            se.teks(d, ((xs + x1) / 2, (y0 + y1) / 2), "?", 70, BIRU, nama_font="caption", alpha=k)
        kecil(d, (540, 850), "setahun ± 365 hari", 34, b * 0.9)
        e = c.p(0.6, 0.65)
        besar(d, (540, 990), "± 60 HARI", int(140 * skl(c, 0.6)) + 1, ES, alpha=e, stroke=12)
        besar(d, (540, 1120), "MUSIM DINGIN", int(84 * skl(c, 0.69)) + 1, PUTIH, alpha=c.p(0.69, 0.74))
        cap(img, 540, 1270, "TANPA NAMA BULAN", c.p(0.8, 0.85), skl(c, 0.8), sudut=-4, uk=76)
    hdr(img, "Ada yang hilang")
    return img


def a_numa(c):
    img = latar((20, 44, 84), (10, 10, 22), (160, 205, 255), 0.4)
    salju(img, c.t, 0.6 * (1 - c.p(0.5, 0.9)))
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 420), "+2 BULAN BARU", int(112 * back_out(c.t / 0.3)) + 1, KUNING, stroke=12)
    se.kartu(img, 540, 610, "Raja Numa Pompilius", "menurut tradisi Romawi, ± 713 SM", BIRU, alpha=c.p(0.12, 0.18),
             tiang=False, skala=1.45 * skl(c, 0.12))
    jatuh1 = 1 - back_out((c.t / c.d - 0.6) / 0.1)
    ubin(img, 540, 850 - jatuh1 * 300, "+", "JANUARI", "Ianuarius", BIRU, 1.0, c.p(0.6, 0.65), lw=760, lh=170,
         isi=(225, 238, 252), uk=64)
    jatuh2 = 1 - back_out((c.t / c.d - 0.8) / 0.1)
    ubin(img, 540, 1060 - jatuh2 * 300, "+", "FEBRUARI", "Februarius", BIRU, 1.0, c.p(0.8, 0.85), lw=760, lh=170,
         isi=(225, 238, 252), uk=64)
    kecil(d, (540, 1260), "mengisi hari-hari musim dingin tadi", 36, c.p(0.9, 0.95))
    hdr(img, "Ditambal")
    return img


BULAN_12 = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober",
            "November", "Desember"]


def a_153(c):
    img = latar((60, 40, 20), (14, 10, 10), (255, 205, 120), 0.4)
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 410), "153 SM", int(150 * back_out(c.t / 0.3)) + 1, KUNING, stroke=13)
    kecil(d, (540, 535), "tahun resmi Roma mulai 1 JANUARI", 46, c.p(0.3, 0.38), PUTIH)
    f = c.t / c.d
    for i, nama in enumerate(BULAN_12):
        kol, bar = i % 3, i // 3
        aa = c.p(0.02 + i * 0.012, 0.08 + i * 0.012)
        jan = i == 0 and f > 0.5
        des = i == 11 and f > 0.68
        if des:
            warna, isi, sub, s = MERAH_CAP, MERAH_MUDA, "bulan ke-12", 1.1 + 0.03 * math.sin(c.t * 8)
        elif jan:
            warna, isi, sub, s = HIJAU_TUA, KUNING_MUDA, "bulan ke-1", 1.1
        else:
            warna, isi, sub, s = COKLAT, KREM, f"ke-{i + 1}", 1.0
        ubin(img, 200 + kol * 340, 690 + bar * 160, "", nama, sub, warna, s, aa, lw=310, lh=136, isi=isi, uk=40)
    cap(img, 540, 1300, "DESEMBER: KE-12", c.p(0.83, 0.88), skl(c, 0.83), sudut=-4, uk=76)
    hdr(img, "Awal tahun pindah")
    return img


def a_kaisar(c):
    img = latar((54, 26, 70), (12, 8, 20), (255, 200, 130), 0.4)
    d = ImageDraw.Draw(img, "RGBA")
    a1 = 1 - c.p(0.56, 0.6)
    besar(d, (540, 420), "GANTI NAMA", int(120 * back_out(c.t / 0.3)) + 1, KUNING, alpha=a1, stroke=12)
    baris = [(0.03, "Quintilis", "bulan ke-5", "JULI", "Julius Caesar · 44 SM"),
             (0.31, "Sextilis", "bulan ke-6", "AGUSTUS", "Kaisar Augustus · 8 SM")]
    for i, (m, lama, sub, baru, dari) in enumerate(baris):
        y = 640 + i * 230
        ubin(img, 240, y, "", lama, sub, ABU, skl(c, m), c.p(m, m + 0.05) * a1, lw=380, lh=150,
             isi=(225, 215, 195), coret=c.p(m + 0.08, m + 0.14), uk=46)
        panah(d, 450, 540, y, PUTIH, c.p(m + 0.1, m + 0.14) * a1)
        ubin(img, 790, y, "", baru, dari, EMAS, skl(c, m + 0.12), c.p(m + 0.12, m + 0.17) * a1, lw=460, lh=160,
             isi=KUNING_MUDA, uk=54)
    b = c.p(0.58, 0.64)
    if b > 0:
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 430), "TAPI YANG INI?", int(96 * skl(c, 0.58)) + 1, PUTIH, alpha=b)
        empat = [("September", "septem = 7"), ("Oktober", "octo = 8"), ("November", "novem = 9"),
                 ("Desember", "decem = 10")]
        for i, (nama, sub) in enumerate(empat):
            m = 0.6 + i * 0.03
            ubin(img, 290 + (i % 2) * 500, 700 + (i // 2) * 200, "", nama, sub, MERAH_CAP if i == 3 else COKLAT,
                 skl(c, m), c.p(m, m + 0.05), lw=450, lh=160, isi=KUNING_MUDA if i == 3 else KREM, uk=52)
        cap(img, 540, 1120, "DIBIARIN", c.p(0.76, 0.8), 1.1 * skl(c, 0.76), sudut=-7, uk=110)
        besar(d, (540, 1290), "SAMPAI SEKARANG", int(80 * skl(c, 0.89)) + 1, KUNING, alpha=c.p(0.89, 0.93), stroke=11)
    hdr(img, "Dua bulan diganti")
    return img


_MASKOT = None


def maskot():
    global _MASKOT
    if _MASKOT is None and MASKOT.exists():
        m = Image.open(MASKOT).convert("RGBA").crop((140, 90, 940, 870))
        _MASKOT = m.resize((380, int(380 * m.height / m.width)), Image.LANCZOS)
    return _MASKOT


def a_penutup(c):
    img = latar((70, 18, 26), (14, 8, 16), (255, 170, 100), 0.5, 960)
    d = ImageDraw.Draw(img, "RGBA")
    a = 1 - c.p(0.45, 0.48)
    besar(d, (540, 420), "TIAP NULIS DESEMBER…", int(78 * back_out(c.t / 0.3)) + 1, PUTIH, alpha=a)
    if a > 0:
        kalender(img, 540, 850, "DESEMBER", "10", "decem · bahasa Latin", MERAH_TUA, 1.15 * (0.9 + 0.1 * back_out(c.t / 0.3)),
                 a, sudut=math.sin(c.t * 2.5) * 2, warna_besar=MERAH_TUA)
        se.kartu(img, 540, 1260, "Warisan kalender Roma", "umurnya ribuan tahun", COKLAT, alpha=a * c.p(0.28, 0.34),
                 tiang=False, skala=1.4 * skl(c, 0.28))
    b = c.p(0.48, 0.52) * (1 - c.p(0.78, 0.81))
    if b > 0:
        balon(img, 540, 620, "Desember D-nya apa?", alpha=b, s=1.5 * skl(c, 0.48), uk=48)
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 900), "D-NYA:", int(100 * skl(c, 0.62)) + 1, PUTIH, alpha=b * c.p(0.62, 0.65))
        besar(d, (540, 1090), "SEPULUH", int(160 * skl(c, 0.68)) + 1, KUNING, alpha=b * c.p(0.68, 0.71), stroke=14)
    e = c.p(0.8, 0.85)
    if e > 0:
        se.tint(img, (10, 6, 14), 0.55 * e)
        m = maskot()
        if m is not None:
            loncat = abs(math.sin(c.t * 5)) * 18
            se.tempel(img, m, e, (540 - m.width // 2, int(520 - loncat)))
        lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lap)
        sk = back_out((c.t / c.d - 0.8) / 0.07)
        w2 = 380 * sk
        dl.rounded_rectangle((540 - w2, 920, 540 + w2, 1050), 40, fill=(200, 52, 44, 245))
        dl.text((540, 985), "NGOMONGIN SEJARAH", font=se.font("caption", int(56 * sk) + 1), fill=PUTIH, anchor="mm")
        dl.text((540, 1120), "Follow buat cerita berikutnya", font=se.font("ui", 46), fill=PUTIH, anchor="mm",
                stroke_width=4, stroke_fill=(0, 0, 0))
        se.tempel(img, lap, e)
    return img


ADEGAN = [
    Adegan("hook", "Desember itu, artinya bulan kesepuluh. Lagi rame kan, Desember D-nya apa? D-nya, desem. Bahasa "
                   "Latin, artinya sepuluh. Padahal ini bulan kedua belas. Kok bisa geser dua?", a_hook,
           transisi=False),
    Adegan("angka", "Dan bukan cuma Desember. September, artinya tujuh. Oktober, delapan. November, sembilan. "
                    "Semuanya geser dua.", a_angka),
    Adegan("roma", "Mundur ke Roma kuno, lebih dari dua ribu tujuh ratus tahun lalu. Menurut tradisi, kalender "
                   "pertama mereka cuma punya sepuluh bulan.", a_roma),
    Adegan("sepuluh", "Tahunnya mulai dari Maret. Dan habis di, Desember. Bulan kesepuluh. Pas, kan?", a_sepuluh),
    Adegan("dingin", "Tapi ini yang aneh. Sepuluh bulan itu cuma tiga ratus empat hari. Sisanya? Sekitar enam puluh "
                     "hari musim dingin, nggak dikasih nama bulan sama sekali.", a_dingin, transisi=False),
    Adegan("numa", "Lalu, menurut tradisi, Raja Numa nambahin dua bulan baru. Januari, dan Februari.", a_numa),
    Adegan("153", "Lalu tahun seratus lima puluh tiga sebelum Masehi, tahun resmi Roma mulai dihitung dari satu "
                  "Januari. Desember pun jadi bulan kedua belas.", a_153),
    Adegan("kaisar", "Belakangan, bulan kelima ganti nama jadi Juli, dari Julius. Bulan keenam jadi Agustus, dari "
                     "Augustus. Tapi September sampai Desember? Dibiarin. Sampai sekarang.", a_kaisar,
           transisi=False),
    Adegan("penutup", "Jadi, tiap kamu nulis Desember, kamu lagi nyebut angka sepuluh, warisan kalender Roma ribuan "
                      "tahun lalu. Desember D-nya apa? D-nya, sepuluh. Follow Ngomongin Sejarah buat cerita "
                      "berikutnya!", a_penutup),
]
