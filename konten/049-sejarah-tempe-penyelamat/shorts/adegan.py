"""Shorts ±88 detik: Tempe pernah nyelametin nyawa tawanan perang. Sejarah tempe, dari Serat Centhini sampai UNESCO.

Hook: tempe pernah nyelametin nyawa tawanan perang → tren harga kedelai meroket + tempe baru diakui UNESCO (2 Des 2026)
→ open loop: gimana ceritanya? → tahu/kecap/tauco dari Cina, tempe lahir di Jawa → Serat Centhini (awal abad ke-19):
jae santen tempe di Tembayat, Klaten → resep: kedelai direbus, dibungkus daun, jamur menjalin → re-hook: ironi, >90%
kedelai impor, kebanyakan dari AS → UNESCO 2 Des 2026 → payoff: kamp tawanan zaman Jepang, kelaparan & kurang protein,
Roelofsen bikin tempe, laporan 1946: tempe bantu menekan kematian → Yap Bwee Hwa 1958 bikin tempe di lab Amerika →
tempe mendunia → penutup.

Tren: harga kedelai naik (CNBC Indonesia 3 Des 2026; Gakoptindo rata-rata Rp12.405/kg per 4 Des) + Budaya Tempe
ditetapkan UNESCO di Xiamen, 2 Des 2026.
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

NAMA_FILE = "sejarah-tempe-penyelamat-shorts"
SUARA = "id-ID-ArdiNeural"
KECEPATAN = "+15%"
NADA = "-2Hz"
JUDUL = "SEJARAH TEMPE"

MASKOT = Path(__file__).resolve().parents[3] / "branding" / "maskot.png"
KREM_LABEL = (240, 225, 190)
KUNING = (255, 210, 60)
HIJAU_DAUN = (60, 135, 60)
HIJAU_TUA = (25, 85, 40)
COKLAT = (120, 80, 45)
MERAH_TUA = (150, 30, 25)
BIRU_TUA = (25, 45, 95)
KEDELAI = (214, 178, 112)
KEDELAI_GELAP = (160, 120, 65)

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
            seed=49, darat=pd.SEMUA + [JEPANG, KOREA])
CINA = (31.0, 114.0)
JAWA_TENGAH = (-7.4, 110.3)

print("  menyiapkan peta Jawa...")
JAWA = Peta(104.5, 115.5, -9.6, -5.2, 260, [], [(-7.0, 107.6, 0.35), (-7.5, 110.4, 0.3), (-7.3, 110.0, 0.25),
                                                  (-7.9, 112.9, 0.35), (-7.6, 111.6, 0.3)],
            seed=50, darat=[pd.JAWA, pd.SUMATRA, pd.BALI, pd.KALIMANTAN])
TEMBAYAT = (-7.78, 110.67)
SURAKARTA = (-7.57, 110.82)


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


def tempe(img, cx, cy, w, h, alpha=1.0, jamur=1.0, seed=1, daun=False):
    """Balok tempe: biji kedelai cokelat muda yang diselimuti jamur putih (jamur 0..1)."""
    if alpha <= 0.01 or w < 4:
        return
    lap = Image.new("RGBA", (int(w + 80), int(h + 80)), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap, "RGBA")
    ox, oy = 40, 40
    if daun:
        d.rounded_rectangle((ox - 30, oy - 24, ox + w + 30, oy + h + 24), 30, fill=(60, 130, 55, 255),
                            outline=(25, 80, 30, 255), width=5)
        for i in range(1, 7):
            x = ox - 30 + (w + 60) * i / 7
            d.line((x, oy - 20, x - 12, oy + h + 20), fill=(40, 100, 45, 255), width=3)
    d.rounded_rectangle((ox + 8, oy + 12, ox + w + 8, oy + h + 12), 26, fill=(0, 0, 0, 90))
    d.rounded_rectangle((ox, oy, ox + w, oy + h), 26, fill=(236, 226, 200, 255), outline=(170, 150, 110, 255),
                        width=4)
    rng = random.Random(seed)
    r = max(6, w / 22)
    n = int(w * h / (r * r * 3.2))
    for _ in range(n):
        x = rng.uniform(ox + r, ox + w - r)
        y = rng.uniform(oy + r, oy + h - r)
        rx, ry = r * rng.uniform(0.9, 1.15), r * rng.uniform(0.7, 0.9)
        d.ellipse((x - rx, y - ry, x + rx, y + ry), fill=KEDELAI + (255,), outline=KEDELAI_GELAP + (255,), width=2)
    if jamur > 0:
        k = clamp(jamur)
        put = Image.new("RGBA", lap.size, (0, 0, 0, 0))
        dp = ImageDraw.Draw(put)
        dp.rounded_rectangle((ox, oy, ox + w, oy + h), 26, fill=(252, 250, 244, int(135 * k)))
        for _ in range(int(90 * k)):
            x = rng.uniform(ox + 6, ox + w - 6)
            y = rng.uniform(oy + 6, oy + h - 6)
            rr = rng.uniform(3, 9)
            dp.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 255, 255, int(220 * k)))
        lap.alpha_composite(put)
        d = ImageDraw.Draw(lap, "RGBA")
        d.rounded_rectangle((ox, oy, ox + w, oy + h), 26, outline=(190, 175, 140, 255), width=4)
    se.tempel(img, lap, alpha, (int(cx - w / 2 - ox), int(cy - h / 2 - oy)))


def biji(d, x, y, r=16, alpha=1.0, warna=KEDELAI):
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    d.ellipse((x - r, y - r * 0.8, x + r, y + r * 0.8), fill=tuple(warna) + (a,), outline=KEDELAI_GELAP + (a,),
              width=2)
    d.arc((x - r * 0.4, y - r * 0.5, x + r * 0.2, y + r * 0.1), 200, 320, fill=(255, 240, 210, a), width=2)


def pagar_kawat(d, t, y0=760, y1=1180, alpha=1.0):
    """Pagar kawat berduri kamp tawanan (siluet)."""
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    warna = (20, 18, 16, a)
    for x in range(-40, W + 80, 230):
        d.rectangle((x - 9, y0 - 40, x + 9, y1 + 40), fill=warna)
        d.line((x, y0 - 40, x + 40, y0 - 80), fill=warna, width=8)
    for i in range(6):
        y = y0 + i * (y1 - y0) / 5
        pts = [(x, y + 6 * math.sin(x / 90 + i)) for x in range(-20, W + 40, 40)]
        d.line(pts, fill=warna, width=4)
        for x in range(10 + (i % 2) * 30, W, 60):
            yy = y + 6 * math.sin(x / 90 + i)
            d.line((x - 9, yy - 9, x + 9, yy + 9), fill=warna, width=4)
            d.line((x - 9, yy + 9, x + 9, yy - 9), fill=warna, width=4)


def barak(d, alpha=1.0, y=1080):
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    for i, (x, s) in enumerate([(170, 1.0), (560, 1.2), (930, 0.95)]):
        w, h = 300 * s, 120 * s
        d.rectangle((x - w / 2, y - h, x + w / 2, y), fill=(45, 40, 35, a), outline=(25, 20, 18, a), width=3)
        d.polygon([(x - w / 2 - 20, y - h), (x, y - h - 70 * s), (x + w / 2 + 20, y - h)], fill=(60, 50, 40, a))
        for j in range(3):
            wx = x - w / 2 + 40 * s + j * 90 * s
            d.rectangle((wx, y - h + 30 * s, wx + 40 * s, y - h + 60 * s), fill=(230, 190, 100, int(a * 0.8)))


def lampu_sorot(img, t, alpha=1.0):
    if alpha <= 0.01:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    sud = math.radians(135 + 25 * math.sin(t * 0.9))
    x0, y0 = 1000, 380
    L = 1700
    for lebar, a in ((0.20, 28), (0.11, 40)):
        p1 = (x0 + L * math.cos(sud - lebar), y0 + L * math.sin(sud - lebar))
        p2 = (x0 + L * math.cos(sud + lebar), y0 + L * math.sin(sud + lebar))
        d.polygon([(x0, y0), p1, p2], fill=(255, 245, 200, int(a * alpha)))
    img.alpha_composite(lap)


def titik_tawanan(d, t, n=28, alpha=1.0, y=1150, seed=3):
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    rng = random.Random(seed)
    for i in range(n):
        x = rng.uniform(60, W - 60) + 6 * math.sin(t * 1.5 + i)
        yy = y + rng.uniform(-30, 50)
        d.ellipse((x - 11, yy - 11, x + 11, yy + 11), fill=(150, 140, 125, a), outline=(40, 35, 30, a), width=2)


def panci(d, x, y, s=1.0, alpha=1.0, t=0.0):
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    d.rectangle((x - 120 * s, y - 90 * s, x + 120 * s, y + 70 * s), fill=(110, 110, 120, a), outline=(40, 40, 45, a),
                width=5)
    d.rectangle((x - 150 * s, y - 80 * s, x - 120 * s, y - 60 * s), fill=(60, 60, 65, a))
    d.rectangle((x + 120 * s, y - 80 * s, x + 150 * s, y - 60 * s), fill=(60, 60, 65, a))
    d.ellipse((x - 120 * s, y - 110 * s, x + 120 * s, y - 70 * s), fill=(200, 215, 225, a), outline=(40, 40, 45, a),
              width=4)
    rng = random.Random(4)
    for _ in range(14):
        bx = x + rng.uniform(-90, 90) * s
        by = y - 92 * s + rng.uniform(-8, 8) * s
        biji(d, bx, by, 12 * s, alpha)
    for i in range(3):
        bx = x - 60 * s + i * 60 * s
        pts = [(bx + 14 * s * math.sin(t * 3 + i + k * 0.6), y - 130 * s - k * 22 * s) for k in range(7)]
        d.line(pts, fill=(255, 255, 255, int(a * 0.6)), width=int(8 * s) + 1, joint="curve")


def lencana(img, cx, cy, skala=1.0, alpha=1.0, t=0.0):
    """Lencana penghargaan generik (bukan logo resmi mana pun)."""
    if alpha <= 0.01 or skala <= 0.01:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    R = 230 * skala
    for i in range(24):
        sud = i * math.pi / 12 + t * 0.3
        d.polygon([(cx + math.cos(sud) * R * 1.12, cy + math.sin(sud) * R * 1.12),
                   (cx + math.cos(sud + 0.13) * R * 0.9, cy + math.sin(sud + 0.13) * R * 0.9),
                   (cx + math.cos(sud - 0.13) * R * 0.9, cy + math.sin(sud - 0.13) * R * 0.9)],
                  fill=(225, 175, 50, 255))
    d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(240, 195, 70, 255), outline=(150, 100, 20, 255), width=8)
    d.ellipse((cx - R * 0.82, cy - R * 0.82, cx + R * 0.82, cy + R * 0.82), outline=(170, 120, 30, 255), width=4)
    f1 = se.font("caption", int(50 * skala) + 1)
    f2 = se.font("judul", int(30 * skala) + 1)
    d.text((cx, cy - 55 * skala), "WARISAN", font=f1, fill=(110, 55, 10), anchor="mm")
    d.text((cx, cy + 5 * skala), "BUDAYA DUNIA", font=f2, fill=(110, 55, 10), anchor="mm")
    d.text((cx, cy + 55 * skala), "takbenda", font=f2, fill=(110, 55, 10), anchor="mm")
    se.tempel(img, lap, alpha)


def label_harga(img, cx, cy, alpha=1.0, skala=1.0):
    if alpha <= 0.01 or skala <= 0.01:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    w, h = 520 * skala, 170 * skala
    d.rounded_rectangle((cx - w / 2 + 8, cy - h / 2 + 10, cx + w / 2 + 8, cy + h / 2 + 10), 22, fill=(0, 0, 0, 110))
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 22, fill=(255, 245, 220, 255),
                        outline=(190, 30, 25, 255), width=7)
    d.text((cx, cy - 38 * skala), "HARGA KEDELAI", font=se.font("judul", int(36 * skala) + 1), fill=TINTA,
           anchor="mm")
    d.text((cx - 30 * skala, cy + 30 * skala), "Rp12.400/kg", font=se.font("caption", int(52 * skala) + 1),
           fill=(190, 30, 25), anchor="mm")
    ax = cx + 195 * skala
    d.polygon([(ax, cy - 5 * skala), (ax + 28 * skala, cy + 35 * skala), (ax + 12 * skala, cy + 35 * skala),
               (ax + 12 * skala, cy + 62 * skala), (ax - 12 * skala, cy + 62 * skala),
               (ax - 12 * skala, cy + 35 * skala), (ax - 28 * skala, cy + 35 * skala)], fill=(190, 30, 25, 255))
    se.tempel(img, lap, alpha)


def kapal_kargo(d, x, y, s=1.0, alpha=1.0):
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    d.polygon([(x - 80 * s, y), (x + 70 * s, y), (x + 90 * s, y - 26 * s), (x - 90 * s, y - 26 * s)],
              fill=(150, 40, 35, a), outline=(40, 20, 15, a))
    for i in range(4):
        bx = x - 60 * s + i * 32 * s
        d.rectangle((bx, y - 50 * s, bx + 28 * s, y - 26 * s), fill=(215, 175, 100, a), outline=(80, 60, 30, a))
    d.rectangle((x + 50 * s, y - 62 * s, x + 74 * s, y - 26 * s), fill=(235, 235, 235, a), outline=(40, 40, 40, a))


def labu(d, x, y, s=1.0, alpha=1.0):
    """Labu Erlenmeyer laboratorium."""
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    d.polygon([(x - 30 * s, y - 200 * s), (x + 30 * s, y - 200 * s), (x + 30 * s, y - 110 * s), (x + 120 * s, y + 60 * s),
               (x - 120 * s, y + 60 * s), (x - 30 * s, y - 110 * s)], fill=(210, 235, 245, int(a * 0.55)),
              outline=(230, 245, 255, a))
    d.polygon([(x - 78 * s, y - 20 * s), (x + 78 * s, y - 20 * s), (x + 120 * s, y + 60 * s), (x - 120 * s, y + 60 * s)],
              fill=(250, 248, 240, a))
    d.rectangle((x - 40 * s, y - 220 * s, x + 40 * s, y - 200 * s), fill=(230, 245, 255, a))


# ------------------------------------------------------------------ adegan


def a_hook(c):
    img = _langit((10, 12, 25), (40, 35, 40))
    lampu_sorot(img, c.t, 1.0)
    d = ImageDraw.Draw(img, "RGBA")
    barak(d, 0.9, 960)
    se.glow(img, 540, 1050, 380, (255, 220, 140), 0.55 + 0.1 * math.sin(c.t * 4))
    d = ImageDraw.Draw(img, "RGBA")
    a_teks = 1 - c.p(0.3, 0.35)
    s0 = 1.0 + 0.04 * math.sin(c.t * 5)
    tempe(img, 540, 1050, 440 * s0, 200 * s0, 1.0, 1.0, seed=2, daun=True)
    d = ImageDraw.Draw(img, "RGBA")
    pagar_kawat(d, c.t, 1230, 1340, 1.0)
    besar(d, (540, 500), "TEMPE", 150, KUNING, alpha=a_teks, stroke=11)
    besar(d, (540, 650), "PENYELAMAT", 120, PUTIH, alpha=a_teks, stroke=10)
    besar(d, (540, 790), "NYAWA?", 120, PUTIH, alpha=a_teks, stroke=10)
    # nempel tren
    a = c.p(0.32, 0.38) * (1 - c.p(0.6, 0.64))
    label_harga(img, 540, 480, a, skl(c, 0.32))
    a2 = c.p(0.44, 0.5) * (1 - c.p(0.6, 0.64))
    lencana(img, 540, 720, 0.55 * skl(c, 0.44), a2, c.t)
    d = ImageDraw.Draw(img, "RGBA")
    se.teks(d, (540, 885), "baru diakui UNESCO · 2 Des 2026", 38, PUTIH, nama_font="ui", stroke=4,
            stroke_warna=(10, 10, 10), alpha=a2)
    a3 = c.p(0.66, 0.72)
    if a3 > 0:
        besar(d, (540, 560), "KOK BISA?", 130, KUNING, alpha=a3, stroke=11)
        pita_teks(img, 760, "Jawabannya di akhir…", alpha=a3, uk=52)
    hdr(img, "Lagi rame: harga kedelai & UNESCO", alpha=c.p(0.85, 0.95))
    return img


def a_asal(c):
    kamera = se.kamera_antara(cam(ASIA, 22.0, 116.0, 1.15), cam(ASIA, -8.0, 112.0, 0.95), ease(c.p(0.38, 0.7)))
    img = se.render_peta(ASIA, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    xc, yc = layar(ASIA, kamera, CINA)
    label(d, (xc - 60, yc - 90), "CINA", 64, alpha=c.p(0.0, 0.08) * (1 - c.p(0.38, 0.44)))
    xjp, yjp = layar(ASIA, kamera, (37.5, 139.0))
    label(d, (xjp - 40, yjp + 70), "JEPANG", 44, alpha=c.p(0.0, 0.08) * (1 - c.p(0.38, 0.44)))
    for i, (nama, kx, ky) in enumerate([("TAHU", 270, 520), ("KECAP", 540, 640), ("TAUCO", 810, 520)]):
        mulai = 0.03 + i * 0.07
        se.kartu(img, kx, ky, nama, "resep dari Cina", COKLAT, alpha=c.p(mulai, mulai + 0.06) * (1 - c.p(0.38, 0.44)),
                 tiang=False, skala=skl(c, mulai))
    xj, yj = layar(ASIA, kamera, JAWA_TENGAH)
    a = c.p(0.5, 0.58)
    if a > 0:
        se.glow(img, xj, yj, 220, (255, 220, 120), a)
        d = ImageDraw.Draw(img, "RGBA")
        titik_merah(d, xj, yj, c.t, a, r=16)
        tempe(img, xj, yj - 150, 220 * skl(c, 0.5), 110 * skl(c, 0.5), a, 1.0, seed=5)
        d = ImageDraw.Draw(img, "RGBA")
        label(d, (xj + 10, yj + 70), "JAWA", 60, alpha=a)
    a2 = c.p(0.72, 0.78)
    if a2 > 0:
        besar(d, (540, 470), "TEMPE: ASLI JAWA!", 92, KUNING, alpha=a2)
        se.kartu(img, 540, 1290, "Bukan dari Cina, bukan dari Jepang", "", MERAH, alpha=a2, tiang=False,
                 skala=skl(c, 0.72))
    hdr(img, "Kedelai olahan, dari mana?")
    return img


def a_centhini(c):
    kamera = se.kamera_antara(cam(JAWA, -7.3, 110.0, 0.42), cam(JAWA, -7.7, 110.65, 1.0), ease(c.p(0.0, 0.5)))
    img = se.render_peta(JAWA, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    xs, ys = layar(JAWA, kamera, SURAKARTA)
    xt, yt = layar(JAWA, kamera, TEMBAYAT)
    label(d, layar(JAWA, kamera, (-7.25, 110.3)), "JAWA TENGAH", 58, alpha=c.p(0.0, 0.1) * (1 - c.p(0.4, 0.45)))
    a0 = c.p(0.0, 0.1) * (1 - c.p(0.45, 0.5))
    if a0 > 0:
        se.panel(img, (110, 1040, 970, 1320), alpha=a0)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 1120), "SERAT CENTHINI", 62, MERAH_TUA, nama_font="caption", alpha=a0)
        se.teks(d, (540, 1210), "naskah Jawa, awal abad ke-19", 40, TINTA, nama_font="judul", alpha=a0)
        se.teks(d, (540, 1268), "catatan tertua yang menyebut tempe", 32, (90, 70, 50), alpha=a0)
    a = c.p(0.45, 0.52)
    d.ellipse((xs - 10, ys - 10, xs + 10, ys + 10), fill=TINTA + (int(255 * a),))
    label(d, (xs + 40, ys - 50), "Surakarta", 40, alpha=a)
    titik_merah(d, xt, yt, c.t, a, r=16)
    label(d, (xt - 10, yt + 60), "Tembayat, Klaten", 48, alpha=a)
    # jejak pengembara
    k = c.p(0.5, 0.7)
    se.garis_putus(d, [(xt - 420, yt - 300), (xt - 250, yt - 140), (xt - 60, yt - 40)], k, MERAH_TUA, tebal=6)
    a2 = c.p(0.74, 0.8)
    if a2 > 0:
        se.panel(img, (150, 420, 930, 830), alpha=a2)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 480), "Pengembara dijamu:", 40, TINTA, nama_font="judul", alpha=a2)
        besar(d, (540, 560), "JAE SANTEN TEMPE", 64, MERAH_TUA, alpha=a2, stroke=5, sw=(255, 245, 220))
        tempe(img, 540, 715, 280 * skl(c, 0.74), 120 * skl(c, 0.74), a2, 1.0, seed=8)
    hdr(img, "Catatan tertua")
    return img


def a_resep(c):
    img = se.latar_tekstur(W, H, 49, warna=(222, 200, 155)).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 470), "RESEPNYA JENIUS", 90, KUNING, alpha=c.p(0.0, 0.06))
    # langkah 1: rebus
    a1 = c.p(0.1, 0.18)
    panci(d, 270, 800, 0.95, a1, c.t)
    label(d, (270, 920), "1. direbus", 44, alpha=a1)
    # langkah 2: bungkus daun
    a2 = c.p(0.3, 0.38)
    if a2 > 0:
        se.garis_putus(d, [(420, 760), (620, 760)], a2, COKLAT, tebal=6)
        tempe(img, 790, 770, 250, 120, a2, 0.0, seed=3, daun=True)
        d = ImageDraw.Draw(img, "RGBA")
        label(d, (790, 920), "2. dibungkus daun", 40, alpha=a2)
    # langkah 3: jamur menjalin
    a3 = c.p(0.52, 0.6)
    if a3 > 0:
        se.garis_putus(d, [(800, 1000), (700, 1080)], a3, COKLAT, tebal=6)
        jamur = ease(c.p(0.58, 0.9))
        tempe(img, 480, 1160, 520, 220, a3, jamur, seed=7)
        d = ImageDraw.Draw(img, "RGBA")
        label(d, (480, 1320), "3. jamur menjalin jadi balok", 44, alpha=a3)
        se.kartu(img, 860, 1050, "jamur Rhizopus", "", HIJAU_TUA, alpha=c.p(0.7, 0.76), tiang=False,
                 skala=skl(c, 0.7) * 0.9)
    hdr(img, "Cara bikin tempe")
    return img


def a_impor(c):
    kamera = se.kamera_antara(cam(ASIA, -12.0, 117.0, 0.95), cam(ASIA, -11.0, 114.0, 1.15), ease(c.p(0.2, 0.9)))
    img = se.render_peta(ASIA, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    xj, yj = layar(ASIA, kamera, (-6.9, 110.0))
    label(d, (xj, yj + 70), "JAWA", 54, alpha=c.p(0.2, 0.3))
    k = c.p(0.25, 1.0)
    if k > 0:
        for i in range(4):
            f = clamp(k * 1.6 - i * 0.18)
            if f <= 0:
                continue
            y0 = 560 + i * 90
            x = lerp(W + 140, xj + 120 + i * 60, ease(f))
            y = lerp(y0, yj - 30 + i * 22, ease(f))
            se.garis_putus(d, [(W + 40, y0), (x, y)], 1.0, MERAH_TUA, tebal=4, panah=False, alpha=0.6)
            kapal_kargo(d, x, y, 0.8)
        label(d, (760, 660), "dari Amerika Serikat →", 46, MERAH_TUA, alpha=c.p(0.45, 0.52))
    a = c.p(0.32, 0.38)
    if a > 0:
        se.panel(img, (110, 1010, 970, 1330), alpha=a)
        d = ImageDraw.Draw(img, "RGBA")
        s = back_out((c.t / c.d - 0.32) / 0.12)
        besar(d, (540, 1090), "> 90% IMPOR", int(92 * s) + 1, MERAH_TUA, alpha=a, stroke=6, sw=(255, 245, 220))
        d.rounded_rectangle((180, 1170, 900, 1220), 14, fill=(220, 210, 185, int(255 * a)))
        lebar = 720 * 0.92 * ease(c.p(0.36, 0.6))
        if lebar > 30:
            d.rounded_rectangle((180, 1170, 180 + lebar, 1220), 14, fill=(170, 40, 30, int(255 * a)))
        se.teks(d, (540, 1275), "dari kebutuhan kedelai nasional", 36, TINTA, nama_font="judul", alpha=a)
    a2 = c.p(0.72, 0.78)
    se.kartu(img, 540, 460, "Rupiah melemah", "harga tempe ikut goyang", MERAH, alpha=a2, tiang=False,
             skala=skl(c, 0.72))
    # re-hook di awal adegan
    a0 = 1 - c.p(0.2, 0.26)
    if a0 > 0:
        overlay_gelap(img, a0, (12, 8, 6, 255))
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 720), "TAPI ADA", 120, PUTIH, alpha=a0)
        besar(d, (540, 860), "IRONINYA…", 120, KUNING, alpha=a0)
    hdr(img, "Tempe kita, kedelai siapa?", alpha=c.p(0.22, 0.3))
    return img


def a_unesco(c):
    img = _langit((120, 60, 30), (60, 25, 15))
    se.glow(img, 540, 760, 520, (255, 200, 110), 0.55)
    d = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(9)
    for i in range(70):
        x = rng.uniform(0, W)
        y = (rng.uniform(0, H) + c.t * rng.uniform(80, 200)) % (H - 300) + 300
        warna = rng.choice([(255, 210, 60), (230, 60, 50), (255, 255, 255), (90, 170, 90)])
        sud = c.t * 3 + i
        d.polygon([(x + 10 * math.cos(sud), y + 10 * math.sin(sud)), (x - 10 * math.cos(sud), y - 10 * math.sin(sud)),
                   (x + 4, y + 8)], fill=warna + (220,))
    se.kartu(img, 540, 460, "Tapi budayanya tetap milik kita", "", COKLAT,
             alpha=c.p(0.0, 0.06) * (1 - c.p(0.28, 0.32)), tiang=False)
    a = c.p(0.28, 0.34)
    lencana(img, 540, 690, skl(c, 0.28), a, c.t)
    d = ImageDraw.Draw(img, "RGBA")
    tempe(img, 540, 1090, 420, 180, c.p(0.05, 0.12), 1.0, seed=11, daun=True)
    d = ImageDraw.Draw(img, "RGBA")
    a2 = c.p(0.45, 0.52)
    pita_teks(img, 1290, "UNESCO · 2 Desember 2026", (140, 80, 10), uk=52, alpha=a2)
    hdr(img, "Budaya Tempe, warisan dunia")
    return img


def a_perang(c):
    img = _langit((12, 14, 22), (45, 40, 38))
    lampu_sorot(img, c.t, 1.0)
    d = ImageDraw.Draw(img, "RGBA")
    barak(d, 1.0, 1000)
    titik_tawanan(d, c.t, 30, c.p(0.3, 0.4), 1110)
    pagar_kawat(d, c.t, 1170, 1330, 1.0)
    a0 = c.p(0.0, 0.08) * (1 - c.p(0.25, 0.3))
    besar(d, (540, 560), "SOAL TAWANAN", 110, KUNING, alpha=a0)
    besar(d, (540, 700), "TADI…", 110, PUTIH, alpha=a0)
    a = c.p(0.28, 0.34)
    s = back_out((c.t / c.d - 0.28) / 0.12)
    besar(d, (540, 500), "1942–1945", int(110 * s) + 1, (255, 225, 150), alpha=a)
    se.kartu(img, 540, 650, "Kamp tawanan zaman Jepang", "banyak tawanan kelaparan", MERAH, alpha=c.p(0.32, 0.38),
             tiang=False, skala=skl(c, 0.32))
    for i, nama in enumerate(["jagung", "ubi", "kedelai"]):
        mulai = 0.62 + i * 0.07
        se.kartu(img, 230 + i * 310, 830, nama, "", COKLAT, alpha=c.p(mulai, mulai + 0.05), tiang=False,
                 skala=skl(c, mulai))
    hdr(img, "Zaman pendudukan Jepang", alpha=c.p(0.25, 0.32))
    return img


def a_roelofsen(c):
    img = _langit((25, 22, 30), (60, 50, 45))
    d = ImageDraw.Draw(img, "RGBA")
    a0 = 1 - c.p(0.3, 0.36)
    rng = random.Random(2)
    for i in range(40):
        x = 540 + rng.uniform(-260, 260)
        y = 820 + rng.uniform(-120, 120)
        biji(d, x, y, 22, a0)
    besar(d, (540, 520), "KEDELAI MENTAH", 92, PUTIH, alpha=a0)
    se.kartu(img, 540, 1080, "susah dicerna", "", MERAH, alpha=c.p(0.05, 0.12) * a0, tiang=False,
             coret=0.0)
    a = c.p(0.32, 0.4)
    if a > 0:
        se.glow(img, 540, 820, 380, (255, 230, 160), a * 0.7)
        tempe(img, 540, 820, 500 * skl(c, 0.32), 240 * skl(c, 0.32), a, 1.0, seed=4)
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 520), "JADI TEMPE!", 110, KUNING, alpha=a * (1 - c.p(0.55, 0.6)))
        se.kartu(img, 540, 1060, "Roelofsen", "tawanan Belanda", COKLAT, alpha=a * (1 - c.p(0.55, 0.6)), tiang=False)
    a2 = c.p(0.58, 0.64)
    if a2 > 0:
        se.panel(img, (90, 420, 990, 700), alpha=a2)
        d = ImageDraw.Draw(img, "RGBA")
        s = back_out((c.t / c.d - 0.58) / 0.12)
        besar(d, (540, 490), "LAPORAN 1946", int(70 * s) + 1, MERAH_TUA, alpha=a2, stroke=5, sw=(255, 245, 220))
        se.teks(d, (540, 575), "tempe berperan penting", 44, TINTA, nama_font="judul", alpha=a2)
        se.teks(d, (540, 640), "menekan angka kematian di kamp", 40, MERAH_TUA, nama_font="judul", alpha=a2)
        pita_teks(img, 1270, "Tempe = penyelamat nyawa", (40, 110, 50), uk=54, alpha=c.p(0.78, 0.84))
    hdr(img, "Dari kedelai jadi penyelamat")
    return img


def a_yap(c):
    img = _langit((20, 40, 70), (10, 18, 35))
    d = ImageDraw.Draw(img, "RGBA")
    # garis lintang-bujur ala globe
    for i in range(7):
        y = 420 + i * 140
        d.line((0, y, W, y + 20 * math.sin(i)), fill=(80, 110, 150, 70), width=2)
    se.kartu(img, 540, 470, "Yap Bwee Hwa", "peneliti Indonesia", COKLAT, alpha=c.p(0.0, 0.08), tiang=False,
             skala=skl(c, 0.0))
    a = c.p(0.3, 0.36)
    s = back_out((c.t / c.d - 0.3) / 0.12)
    besar(d, (540, 640), "1958", int(140 * s) + 1, (255, 225, 150), alpha=a)
    k = c.p(0.12, 0.5)
    p0, p1 = (170, 980), (910, 980)
    jalur = [(lerp(p0[0], p1[0], f), 980 - 260 * math.sin(math.pi * f)) for f in np.linspace(0, 1, 30)]
    se.garis_putus(d, jalur, k, KUNING, tebal=6)
    label(d, (170, 1060), "Indonesia", 44, alpha=c.p(0.1, 0.16))
    label(d, (850, 1060), "Amerika Serikat", 42, alpha=c.p(0.4, 0.46))
    a2 = c.p(0.4, 0.48)
    labu(d, 900, 940, 0.65, a2)
    tempe(img, 900, 975, 130, 44, a2, 1.0, seed=6)
    d = ImageDraw.Draw(img, "RGBA")
    se.kartu(img, 540, 1270, "Bikin tempe di laboratorium", "New York, Amerika Serikat", BIRU_TUA,
             alpha=c.p(0.42, 0.48) * (1 - c.p(0.7, 0.74)), tiang=False, skala=skl(c, 0.42))
    a3 = c.p(0.74, 0.8)
    if a3 > 0:
        overlay_gelap(img, a3 * 0.45)
        d = ImageDraw.Draw(img, "RGBA")
        s3 = back_out((c.t / c.d - 0.74) / 0.12)
        besar(d, (540, 820), "TEMPE MENDUNIA", int(110 * s3) + 1, KUNING, alpha=a3)
    hdr(img, "Dari kamp ke laboratorium")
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
    a = c.p(0.02, 0.1) * (1 - c.p(0.55, 0.6))
    if a > 0:
        tempe(img, 540, 960, 520, 230, a, 1.0, seed=12, daun=True)
        se.panel(img, (90, 420, 990, 680), alpha=a)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 500), "Bukan sekadar lauk murah", 48, TINTA, nama_font="judul", alpha=a)
        se.teks(d, (540, 590), "tempe pernah jadi penyelamat nyawa", 38, MERAH_TUA, alpha=a)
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
    Adegan("hook", "Tempe pernah nyelametin nyawa tawanan perang. Lagi rame harga kedelai, dan tempe baru diakui "
                   "UNESCO? Tapi kok bisa tempe nyelametin nyawa? Jawabannya di akhir.", a_hook, transisi=False),
    Adegan("asal", "Tahu, kecap, tauco, resepnya dari Cina. Tapi tempe beda. Tempe lahir bukan di Cina atau Jepang, "
                   "tapi di Jawa.", a_asal),
    Adegan("centhini", "Catatan tertua soal tempe ada di Serat Centhini, naskah Jawa awal abad kesembilan belas. "
                       "Seorang pengembara mampir di Tembayat, Klaten, dan dijamu jae santen tempe.", a_centhini),
    Adegan("resep", "Resepnya jenius. Kedelai direbus, dibungkus daun, lalu didiamkan. Jamur menjalin bijinya jadi "
                    "balok putih yang padat.", a_resep),
    Adegan("impor", "Tapi ironisnya, lebih dari sembilan puluh persen kedelai kita impor, kebanyakan dari Amerika. "
                    "Rupiah melemah, harga tempe ikut goyang.", a_impor),
    Adegan("unesco", "Meski begitu, budaya tempe tetap milik kita. Dua Desember kemarin, UNESCO menetapkannya "
                     "sebagai warisan budaya takbenda dunia.", a_unesco),
    Adegan("perang", "Nah, soal tawanan tadi. Zaman pendudukan Jepang, banyak tawanan di kamp kelaparan. "
                     "Jatahnya seadanya: jagung, ubi, kedelai.", a_perang),
    Adegan("roelofsen", "Kedelai mentah susah dicerna. Jadi tawanan Belanda bernama Roelofsen mengolahnya jadi "
                        "tempe. Laporannya tahun sembilan belas empat puluh enam: tempe berperan penting menekan "
                        "kematian di kamp.", a_roelofsen),
    Adegan("yap", "Cerita itu bikin peneliti Indonesia, Yap Bwee Hwa, tertarik. Tahun sembilan belas lima puluh "
                  "delapan, dia bikin tempe di laboratorium Amerika. Tempe pun mendunia.", a_yap),
    Adegan("penutup", "Jadi, tempe bukan sekadar lauk murah. Dia pernah jadi penyelamat nyawa. Follow Ngomongin "
                      "Sejarah buat cerita berikutnya!", a_penutup),
]
