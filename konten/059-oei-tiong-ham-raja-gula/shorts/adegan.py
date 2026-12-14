"""Shorts ±88 detik: Oei Tiong Ham, Raja Gula dari Semarang — orang terkaya se-Asia Tenggara (1866–1961).

Tren pemicu: daftar orang terkaya Indonesia versi Forbes (Desember 2026).
Peta ilustrasi: Asia Tenggara, Jawa–Singapura, pabrik gula di Jawa (lokasi disederhanakan).
Tidak menampilkan wajah tokoh: pakai kartu nama, koin, ikon pabrik, kapal, dokumen.
Waktu animasi di dalam adegan pakai fraksi durasi: ctx.p(0.2, 0.5).
"""

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

import peta_data as pd
import shorts_engine as se
from shorts_engine import MERAH, PUTIH, TINTA, W, H, KUNING, Adegan, Kamera, Peta, back_out, clamp, lerp

NAMA_FILE = "oei-tiong-ham-raja-gula-shorts"
SUARA = "id-ID-ArdiNeural"
KECEPATAN = "+15%"
NADA = "-2Hz"
JUDUL = "RAJA GULA DARI SEMARANG"

MASKOT = Path(__file__).resolve().parents[3] / "branding" / "maskot.png"
KREM_LABEL = (240, 225, 190)
EMAS = (240, 190, 60)
EMAS_TUA = (150, 105, 20)
COKLAT = (120, 80, 45)
BIRU = (30, 70, 130)
HIJAU_TUA = (30, 110, 60)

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

print("  menyiapkan peta Asia Tenggara...")
ASIA = Peta(88, 132, -25, 35, 60, [], [(25, 110, 3), (-2, 114, 1.5), (0, 101, 1.2)], seed=59, darat=pd.SEMUA)
print("  menyiapkan peta Jawa-Singapura...")
NUS = Peta(98, 117, -14, 8, 150, [], [(-2, 114, 1.2), (0, 101, 1.0), (-7.3, 110.2, 0.4), (-7.8, 112.4, 0.4)],
           seed=60, darat=pd.SEMUA)
print("  menyiapkan peta Jawa Tengah-Timur...")
JAWA = Peta(108.5, 115.0, -10.5, -4.5, 260, [], [(-7.4, 110.4, 0.3), (-7.6, 111.2, 0.25), (-7.9, 112.6, 0.3),
                                                 (-7.2, 110.0, 0.2)],
            seed=61, darat=[pd.JAWA, pd.BALI, pd.KALIMANTAN])

SEMARANG = (-6.99, 110.42)
SINGAPURA = (1.30, 103.85)
TIONGKOK = (24.5, 118.1)
# pabrik gula (posisi disederhanakan); tiga yang diberi label disebut sumber
PABRIK = [("Pakis", (-6.75, 111.05), (120, -10)), ("Rejoagung", (-7.63, 111.52), (-20, 75)),
          ("Krebet", (-8.08, 112.63), (0, 75)), ("", (-7.55, 112.23), (0, 0)), ("", (-6.82, 110.88), (0, 0))]
RUTE_SG = [SEMARANG, (-5.8, 109.6), (-3.5, 107.8), (-1.0, 106.0), (0.6, 104.8), SINGAPURA]
RUTE_TK = [TIONGKOK, (20.0, 115.5), (14.0, 112.5), (7.0, 110.0), (1.0, 108.5), (-4.0, 109.5), SEMARANG]


# ------------------------------------------------------------------ helper

def cam(peta, lat, lon, zoom):
    x, y = peta.px(lat, lon)
    return (x, y, zoom)


def layar(peta, kamera, ll):
    return kamera.layar(*peta.px(*ll))


def peta_gambar(peta, kamera, gelap=0.0):
    img = se.render_peta(peta, kamera)
    if gelap > 0:
        se.tint(img, (12, 8, 4), gelap)
    return img, ImageDraw.Draw(img, "RGBA")


def label(d, xy, isi, uk=40, warna=TINTA, alpha=1.0, font="tangan"):
    se.teks(d, xy, isi, uk, warna, nama_font=font, stroke=5, stroke_warna=KREM_LABEL, alpha=alpha)


def besar(d, xy, isi, uk, warna=PUTIH, alpha=1.0, stroke=9, sw=(20, 12, 4)):
    se.teks(d, xy, isi, uk, warna, nama_font="caption", stroke=stroke, stroke_warna=sw, alpha=alpha)


def hdr(img, sub="", alpha=1.0):
    se.header(img, JUDUL, sub, alpha)


def skl(c, mulai, lama=0.1):
    return back_out((c.t / c.d - mulai) / lama)


def _jalur(peta, kamera, titik):
    return se.halus([layar(peta, kamera, ll) for ll in titik], 2)


def koin(d, x, y, s=1.0, alpha=1.0, miring=0.0):
    """Koin emas (miring: 0 = tampak depan, 1 = tampak samping)."""
    if alpha <= 0.01 or s <= 0.01:
        return
    a = int(255 * alpha)
    rx = 26 * s * max(0.15, 1 - miring)
    ry = 26 * s
    d.ellipse((x - rx, y - ry, x + rx, y + ry), fill=EMAS + (a,), outline=EMAS_TUA + (a,), width=max(2, int(4 * s)))
    if miring < 0.6:
        d.ellipse((x - rx * 0.62, y - ry * 0.62, x + rx * 0.62, y + ry * 0.62), outline=(255, 230, 140, a),
                  width=max(1, int(3 * s)))
        se.teks(d, (x, y + 1), "ƒ", int(28 * s) + 1, EMAS_TUA, nama_font="judul", alpha=alpha * (1 - miring))


def tumpukan(d, x, y, n, s=1.0, alpha=1.0):
    """Tumpukan koin dilihat dari samping, n keping."""
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    for i in range(int(n)):
        yy = y - i * 9 * s
        d.ellipse((x - 34 * s, yy - 9 * s, x + 34 * s, yy + 9 * s), fill=EMAS + (a,), outline=EMAS_TUA + (a,),
                  width=max(1, int(3 * s)))


def hujan_koin(d, t, kuat=1.0, seed=5, n=34):
    if kuat <= 0.01:
        return
    rng = random.Random(seed)
    for i in range(n):
        x = rng.uniform(40, 1040)
        v = rng.uniform(380, 700)
        y = (rng.uniform(0, 1900) + t * v) % 2000 - 60
        koin(d, x, y, rng.uniform(0.7, 1.3), kuat * 0.95, abs(math.sin(t * rng.uniform(3, 6) + i)))


def pabrik(d, x, y, s=1.0, alpha=1.0, warna=(150, 90, 60), t=0.0, asap=True):
    """Pabrik gula: gedung beratap gergaji + cerobong."""
    if alpha <= 0.01 or s <= 0.01:
        return
    a = int(255 * alpha)
    d.rectangle((x - 46 * s, y - 34 * s, x + 46 * s, y + 10 * s), fill=warna + (a,), outline=(50, 30, 20, a),
                width=max(2, int(3 * s)))
    for i in range(3):
        x0 = x - 46 * s + i * 31 * s
        d.polygon([(x0, y - 34 * s), (x0 + 31 * s, y - 34 * s), (x0 + 31 * s, y - 52 * s)], fill=(90, 55, 35, a),
                  outline=(50, 30, 20, a))
    d.rectangle((x + 30 * s, y - 92 * s, x + 42 * s, y - 34 * s), fill=(110, 60, 40, a), outline=(50, 30, 20, a))
    for i in range(2):
        d.rectangle((x - 34 * s + i * 34 * s, y - 20 * s, x - 22 * s + i * 34 * s, y - 4 * s), fill=(255, 220, 140, a))
    if asap:
        for i in range(4):
            f = (t * 0.6 + i / 4) % 1.0
            r = (8 + f * 18) * s
            cx = x + 36 * s + f * 30 * s
            cy = y - 96 * s - f * 70 * s
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(230, 225, 215, int(a * 0.7 * (1 - f))))


def kapal(d, x, y, s=1.0, alpha=1.0, arah=1):
    """Kapal uap: lambung + cerobong merah."""
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    p = [(x - 60 * s * arah, y - 10 * s), (x + 70 * s * arah, y - 10 * s), (x + 50 * s * arah, y + 14 * s),
         (x - 50 * s * arah, y + 14 * s)]
    d.polygon(p, fill=(40, 40, 48, a), outline=(15, 15, 20, a))
    d.rectangle(_kotak((x - 34 * s * arah, y - 30 * s, x + 30 * s * arah, y - 10 * s)), fill=(235, 230, 215, a),
                outline=(40, 40, 40, a))
    d.rectangle(_kotak((x - 4 * s * arah, y - 54 * s, x + 12 * s * arah, y - 30 * s)), fill=(200, 40, 35, a),
                outline=(40, 20, 20, a))


def istana(d, x, y, s=1.0, alpha=1.0):
    """Rumah besar bergaya Indis: atap limas + pilar."""
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    d.rectangle((x - 120 * s, y - 60 * s, x + 120 * s, y + 30 * s), fill=(245, 238, 222, a), outline=(70, 50, 30, a),
                width=3)
    d.polygon([(x - 140 * s, y - 60 * s), (x - 70 * s, y - 115 * s), (x + 70 * s, y - 115 * s), (x + 140 * s, y - 60 * s)],
              fill=(150, 70, 45, a), outline=(60, 30, 20, a))
    for i in range(6):
        px = x - 95 * s + i * 38 * s
        d.rectangle((px - 6 * s, y - 55 * s, px + 6 * s, y + 30 * s), fill=(255, 252, 245, a), outline=(120, 100, 80, a))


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


def angka_gulden(n):
    return f"{int(n):,}".replace(",", ".")


# ------------------------------------------------------------------ adegan

def a_hook(c):
    kamera = Kamera(*cam(NUS, -6.82, 110.6, 1.55 + 0.05 * c.p(0, 1)))
    img, d = peta_gambar(NUS, kamera, 0.45)
    xs, ys = layar(NUS, kamera, SEMARANG)
    se.glow(img, xs, ys, 260, (255, 200, 80), 1.3 + 0.2 * math.sin(c.t * 5))
    d = ImageDraw.Draw(img, "RGBA")
    hujan_koin(d, c.t, 1.0 - 0.6 * c.p(0.7, 0.8))
    tumpukan(d, xs - 90, ys + 120, 8 + 10 * c.p(0, 0.5), 1.2)
    tumpukan(d, xs + 10, ys + 130, 12 + 12 * c.p(0, 0.5), 1.2)
    tumpukan(d, xs + 110, ys + 120, 6 + 8 * c.p(0, 0.5), 1.2)
    label(d, (xs, ys - 60), "Semarang", 48, TINTA)
    s = 0.88 + 0.12 * back_out(c.t / 0.3)
    besar(d, (540, 500), "ORANG TERKAYA", int(110 * s), PUTIH, stroke=10, sw=(0, 0, 0))
    besar(d, (540, 630), "SE-ASIA TENGGARA", int(104 * s), EMAS, stroke=10, sw=(0, 0, 0))
    a = c.p(0.12, 0.2) * (1 - c.p(0.4, 0.44))
    se.kartu(img, 540, 790, "Lagi rame: daftar orang terkaya", "Forbes, Desember 2026", MERAH, alpha=a,
             tiang=False, skala=skl(c, 0.12))
    b = c.p(0.42, 0.5)
    if b > 0:
        se.panel(img, (150, 720, 930, 880), alpha=b, warna=(40, 28, 10), garis=EMAS)
        d = ImageDraw.Draw(img, "RGBA")
        n = 200_000_000 * c.p(0.42, 0.62)
        besar(d, (540, 782), angka_gulden(n), 74, EMAS, alpha=b, stroke=6)
        se.teks(d, (540, 845), "GULDEN · harta satu orang", 34, (255, 235, 190), nama_font="ui", alpha=b)
    e = c.p(0.8, 0.88)
    if e > 0:
        besar(d, (540, 1320), "Kok bisa lenyap?", 76, KUNING, alpha=e, stroke=8, sw=(0, 0, 0))
    hdr(img, "Semarang, ± 1920", alpha=c.p(0.9, 1.0))
    return img


def a_asal(c):
    kamera = se.kamera_antara(cam(ASIA, -3.5, 111.0, 1.0), cam(ASIA, 9.0, 113.0, 0.6), c.p(0.28, 0.45))
    img, d = peta_gambar(ASIA, kamera)
    jalur = _jalur(ASIA, kamera, RUTE_TK)
    se.garis_putus(d, jalur, c.p(0.48, 0.75), (200, 52, 44), tebal=7)
    xt, yt = layar(ASIA, kamera, TIONGKOK)
    xs, ys = layar(ASIA, kamera, SEMARANG)
    d.ellipse((xs - 12, ys - 12, xs + 12, ys + 12), fill=MERAH + (255,), outline=PUTIH + (255,), width=3)
    se.kartu(img, xs, ys - 20, "Oei Tiong Ham", "lahir di Semarang, 1866", EMAS_TUA,
             alpha=c.p(0.02, 0.1) * (1 - c.p(0.26, 0.3)),
             skala=skl(c, 0.02))
    d.ellipse((xt - 12, yt - 12, xt + 12, yt + 12), fill=COKLAT + (255,), outline=PUTIH + (255,), width=3)
    se.kartu(img, xt - 120, yt + 120, "Ayahnya: Oei Tjie Sien", "pedagang dari Tiongkok", COKLAT,
             alpha=c.p(0.45, 0.52), tiang=False, skala=skl(c, 0.45))
    se.kartu(img, 540, 1000, "Kongsi dagang KIAN GWAN", "berdiri 1863 di Semarang", HIJAU_TUA,
             alpha=c.p(0.72, 0.8), tiang=False, skala=skl(c, 0.72))
    hdr(img, "1863 – 1866")
    return img


def a_candu(c):
    kamera = Kamera(*cam(JAWA, -7.2, 110.6, 1.3))
    img, d = peta_gambar(JAWA, kamera, 0.62)
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 470), "BUKAN GULA…", 92, PUTIH, alpha=c.p(0.0, 0.06) * (1 - c.p(0.2, 0.26)))
    a = c.p(0.2, 0.28)
    if a > 0:
        besar(d, (540, 470), "TAPI CANDU", 112, (255, 120, 90), alpha=a)
    se.kartu(img, 540, 620, "Legal: monopoli dari lelang", "pemerintah kolonial (pacht candu)", MERAH,
             alpha=c.p(0.3, 0.38), tiang=False, skala=skl(c, 0.3))
    k = c.p(0.5, 0.92)
    b = c.p(0.48, 0.55)
    if b > 0:
        tahun = int(lerp(1890, 1904, k))
        besar(d, (540, 790), str(tahun), 96, (255, 235, 190), alpha=b)
        for i in range(5):
            tumpukan(d, 240 + i * 150, 1150, 4 + k * (6 + i * 3), 1.4, b)
        se.panel(img, (160, 1210, 920, 1330), alpha=b, warna=(40, 28, 10), garis=EMAS)
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 1258), "± " + angka_gulden(18_000_000 * k), 62, EMAS, alpha=b, stroke=6)
        se.teks(d, (540, 1308), "gulden untung (taksiran)", 30, (255, 235, 190), nama_font="ui", alpha=b)
    hdr(img, "1890 – 1904")
    return img


def a_gula(c):
    kamera = se.kamera_antara(cam(JAWA, -7.3, 111.3, 1.25), cam(JAWA, -7.35, 111.5, 1.35), c.p(0.0, 1.0))
    img, d = peta_gambar(JAWA, kamera)
    xs, ys = layar(JAWA, kamera, SEMARANG)
    d.ellipse((xs - 12, ys - 12, xs + 12, ys + 12), fill=MERAH + (255,), outline=PUTIH + (255,), width=3)
    label(d, (xs - 20, ys - 45), "Semarang", 40)
    for i, (nama, ll, (dx, dy)) in enumerate(PABRIK):
        m = 0.08 + i * 0.08
        x, y = layar(JAWA, kamera, ll)
        pabrik(d, x, y, 1.05 * skl(c, m), c.p(m, m + 0.04), t=c.t)
        if nama:
            label(d, (x + dx, y + dy), nama, 36, TINTA, c.p(m + 0.03, m + 0.08))
    se.kartu(img, 540, 470, "5 pabrik gula yang bangkrut", "dibeli & dihidupkan lagi", COKLAT, alpha=c.p(0.05, 0.12),
             tiang=False, skala=skl(c, 0.05))
    a = c.p(0.66, 0.74)
    if a > 0:
        se.panel(img, (140, 1130, 940, 1320), alpha=a, warna=(200, 52, 44), garis=(120, 20, 16))
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 1205), "RAJA GULA JAWA", 84, PUTIH, alpha=a, stroke=6, sw=(80, 15, 10))
        se.teks(d, (540, 1280), "Sugar King of Java", 36, (255, 235, 200), nama_font="ui", alpha=a)
    hdr(img, "Jawa Tengah & Jawa Timur")
    return img


KOTA = [("London", 0.12), ("New York", 0.2)]


def a_bisnis(c):
    kamera = Kamera(*cam(NUS, -3.0, 107.5, 1.0))
    img, d = peta_gambar(NUS, kamera, 0.15 + 0.4 * c.p(0.5, 0.56))
    jalur = _jalur(NUS, kamera, RUTE_SG)
    k = c.p(0.0, 0.5)
    (x, y), _ = se.titik_di_jalur(jalur, k)
    kapal(d, x, y, 1.0, 1 - c.p(0.48, 0.54), arah=-1)
    se.kartu(img, 300, 470, "Bank", "", BIRU, alpha=c.p(0.02, 0.08) * (1 - c.p(0.5, 0.55)), tiang=False,
             skala=skl(c, 0.02))
    se.kartu(img, 760, 470, "Kapal uap", "", BIRU, alpha=c.p(0.05, 0.11) * (1 - c.p(0.5, 0.55)), tiang=False,
             skala=skl(c, 0.05))
    for i, (kota, m) in enumerate(KOTA):
        se.kartu(img, 790, 980 + i * 105, kota, "kantor cabang", MERAH, alpha=c.p(m, m + 0.06) * (1 - c.p(0.5, 0.55)),
                 tiang=False, skala=skl(c, m))
    a = c.p(0.55, 0.62)
    if a > 0:
        d = ImageDraw.Draw(img, "RGBA")
        se.panel(img, (110, 560, 970, 1000), alpha=a)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 640), "PERMOHONAN RESMI · 1889", 44, TINTA, nama_font="judul", alpha=a)
        se.teks(d, (540, 730), "minta izin potong kuncir", 46, (90, 60, 40), alpha=a)
        se.teks(d, (540, 800), "& pakai jas ala Eropa", 46, (90, 60, 40), alpha=a)
        cap(img, 620, 910, "DIKABULKAN", c.p(0.74, 0.78), skl(c, 0.74), sudut=-10, warna=(30, 120, 60), uk=70)
    hdr(img, "Kerajaan bisnis")
    return img


def a_pajak(c):
    kamera = Kamera(*cam(NUS, -6.6, 110.4, 1.5))
    img, d = peta_gambar(NUS, kamera, 0.7)
    d = ImageDraw.Draw(img, "RGBA")
    s = back_out(c.t / 0.3)
    besar(d, (540, 470), "TAPI…", int(120 * s) + 1, KUNING, alpha=1 - c.p(0.24, 0.3))
    a = c.p(0.22, 0.3)
    if a > 0:
        se.panel(img, (130, 420, 950, 1000), alpha=a, warna=(245, 238, 215))
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 500), "TAGIHAN PAJAK", 54, TINTA, nama_font="judul", alpha=a)
        se.teks(d, (540, 560), "pajak untung perang · Hindia Belanda", 32, (90, 70, 50), nama_font="ui", alpha=a)
        d.line((190, 605, 890, 605), fill=(120, 90, 50, int(200 * a)), width=3)
        n = 35_000_000 * c.p(0.3, 0.5)
        se.teks(d, (540, 720), angka_gulden(n), 96, (170, 30, 20), nama_font="caption", alpha=a)
        se.teks(d, (540, 810), "GULDEN", 50, (170, 30, 20), nama_font="caption", alpha=a)
        for i in range(4):
            d.line((220, 880 + i * 28, 860 - i * 90, 880 + i * 28), fill=(150, 130, 100, int(160 * a)), width=4)
    b = c.p(0.62, 0.7)
    se.kartu(img, 540, 1190, "Plus: hukum waris Belanda", "mau dia hindari", COKLAT, alpha=b, tiang=False,
             skala=skl(c, 0.62))
    hdr(img, "Bagian paling gila-nya")
    return img


def a_singapura(c):
    kamera = se.kamera_antara(cam(NUS, -3.0, 107.5, 0.66), cam(NUS, -2.9, 107.3, 0.68), c.p(0, 1))
    img, d = peta_gambar(NUS, kamera)
    jalur = _jalur(NUS, kamera, RUTE_SG)
    k = c.p(0.05, 0.45)
    se.garis_putus(d, jalur, k, (200, 52, 44), tebal=8)
    (x, y), _ = se.titik_di_jalur(jalur, k)
    kapal(d, x + 10, y - 10, 1.1, 1.0, arah=-1)
    xs, ys = layar(NUS, kamera, SINGAPURA)
    d.ellipse((xs - 12, ys - 12, xs + 12, ys + 12), fill=MERAH + (255,), outline=PUTIH + (255,), width=3)
    label(d, (xs + 130, ys - 45), "Singapura", 48, TINTA, c.p(0.3, 0.38))
    xm, ym = layar(NUS, kamera, SEMARANG)
    label(d, (xm, ym - 45), "Semarang", 42, TINTA)
    s = back_out(c.t / 0.35)
    besar(d, (760, 560), "± 1920", int(110 * s) + 1, (255, 235, 190))
    a = c.p(0.5, 0.58)
    se.kartu(img, 600, 890, "Nyumbang $150.000", "buat Raffles College", BIRU, alpha=a, tiang=False,
             skala=skl(c, 0.5))
    se.kartu(img, 540, 1030, "cikal bakal Universitas Nasional Singapura", "", HIJAU_TUA, alpha=c.p(0.7, 0.77),
             tiang=False, skala=skl(c, 0.7))
    hdr(img, "Pindah ke Singapura")
    return img


def a_wafat(c):
    kamera = Kamera(*cam(NUS, 0.6, 104.6, 1.7))
    img, d = peta_gambar(NUS, kamera, 0.55)
    d = ImageDraw.Draw(img, "RGBA")
    s = back_out(c.t / 0.3)
    besar(d, (540, 470), "1924", int(130 * s) + 1, (255, 235, 190))
    se.kartu(img, 540, 620, "Wafat di Singapura", "umur 57 tahun", COKLAT, alpha=c.p(0.08, 0.15), tiang=False,
             skala=skl(c, 0.08))
    k = c.p(0.3, 0.7)
    for i in range(7):
        tumpukan(d, 150 + i * 130, 1060, 3 + k * (10 + (i % 3) * 4), 1.3, c.p(0.28, 0.34))
    a = c.p(0.3, 0.36)
    if a > 0:
        se.panel(img, (130, 1100, 950, 1330), alpha=a, warna=(40, 28, 10), garis=EMAS)
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 1170), angka_gulden(200_000_000 * k) + " GULDEN", 60, EMAS, alpha=a, stroke=6)
        se.teks(d, (540, 1250), '"The Man of 200 Million"', 44, (255, 235, 190), nama_font="tangan",
                alpha=c.p(0.62, 0.7))
    hdr(img, "Warisan")
    return img


def a_sita(c):
    kamera = Kamera(*cam(JAWA, -7.35, 111.5, 1.35))
    img, d = peta_gambar(JAWA, kamera, 0.25)
    for i, (nama, ll, (dx, dy)) in enumerate(PABRIK):
        x, y = layar(JAWA, kamera, ll)
        pabrik(d, x, y, 1.05, 1.0, t=c.t, asap=False)
    s = back_out(c.t / 0.3)
    besar(d, (540, 470), "KOK LENYAP?", int(96 * s) + 1, KUNING, alpha=1 - c.p(0.22, 0.28), sw=(0, 0, 0))
    a = c.p(0.24, 0.3)
    besar(d, (540, 470), "1961", 130, (255, 235, 190), alpha=a)
    se.kartu(img, 540, 1150, "Pengadilan Ekonomi menyita", "semua aset perusahaannya di Indonesia", MERAH,
             alpha=c.p(0.3, 0.38), tiang=False, skala=skl(c, 0.3))
    for i, (nama, ll, _) in enumerate(PABRIK):
        m = 0.5 + i * 0.07
        x, y = layar(JAWA, kamera, ll)
        cap(img, x, y - 40, "DISITA", c.p(m, m + 0.03), 0.75 * skl(c, m, 0.06), sudut=-14, uk=60)
    hdr(img, "Oei Tiong Ham Concern")
    return img


def a_sekarang(c):
    kamera = Kamera(*cam(JAWA, -7.35, 111.5, 1.35))
    img, d = peta_gambar(JAWA, kamera, 0.1)
    for i, (nama, ll, _) in enumerate(PABRIK):
        x, y = layar(JAWA, kamera, ll)
        pabrik(d, x, y, 1.05, 1.0, t=c.t)
        m = 0.15 + i * 0.05
        a = c.p(m, m + 0.05)
        if a > 0:
            d.line((x - 46, y - 40, x - 46, y - 110), fill=(60, 40, 30, int(255 * a)), width=4)
            kib = math.sin(c.t * 6 + i) * 4
            d.polygon([(x - 44, y - 110), (x + 6, y - 106 + kib), (x - 44, y - 92)], fill=(210, 30, 30, int(255 * a)))
            d.polygon([(x - 44, y - 92), (x + 6, y - 88 + kib), (x - 44, y - 76)], fill=(255, 255, 255, int(255 * a)))
    s = back_out(c.t / 0.3)
    besar(d, (540, 470), "1964", int(120 * s) + 1, (255, 235, 190))
    se.kartu(img, 540, 1160, "PT Rajawali Nusantara Indonesia", "BUMN", BIRU, alpha=c.p(0.1, 0.18), tiang=False,
             skala=skl(c, 0.1))
    se.kartu(img, 540, 1300, "Sekarang: ID FOOD", "", HIJAU_TUA, alpha=c.p(0.55, 0.62), tiang=False,
             skala=skl(c, 0.55))
    hdr(img, "Dari konglomerat jadi BUMN")
    return img


_MASKOT = None


def maskot():
    global _MASKOT
    if _MASKOT is None and MASKOT.exists():
        m = Image.open(MASKOT).convert("RGBA").crop((140, 90, 940, 870))
        _MASKOT = m.resize((380, int(380 * m.height / m.width)), Image.LANCZOS)
    return _MASKOT


def a_penutup(c):
    kamera = Kamera(*cam(NUS, -6.6, 110.4, 1.2))
    img, d = peta_gambar(NUS, kamera, 0.6)
    d = ImageDraw.Draw(img, "RGBA")
    a = c.p(0.02, 0.1) * (1 - c.p(0.6, 0.66))
    if a > 0:
        se.panel(img, (90, 470, 990, 1040), alpha=a)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 560), "Terkaya hari ini", 54, TINTA, nama_font="judul", alpha=a)
        se.teks(d, (540, 625), "belum tentu terkaya selamanya", 38, (90, 70, 50), alpha=a)
        for i in range(3):
            tumpukan(d, 420 + i * 120, 880, 6 + i * 3, 1.3, a)
        se.teks(d, (540, 975), "Zaman bisa berubah", 50, (170, 30, 20), nama_font="caption", alpha=a)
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
    Adegan("hook", "Orang terkaya se-Asia Tenggara dulu orang Semarang. Lagi rame daftar orang terkaya Forbes? "
                   "Seratus tahun lalu, juaranya si Raja Gula. Tapi di Indonesia, hartanya lenyap. Kok bisa?", a_hook, transisi=False),
    Adegan("asal", "Namanya Oei Tiong Ham, lahir di Semarang, delapan belas enam puluh enam. Ayahnya pedagang "
                   "dari Tiongkok, pendiri kongsi dagang Kian Gwan.", a_asal),
    Adegan("candu", "Modal besarnya bukan dari gula, tapi candu. Waktu itu legal, lewat lelang pemerintah kolonial. "
                    "Dalam empat belas tahun, untungnya ditaksir sekitar delapan belas juta gulden.", a_candu),
    Adegan("gula", "Lalu dia beli lima pabrik gula di Jawa yang lagi bangkrut. Jadilah dia, Raja Gula Jawa.", a_gula),
    Adegan("bisnis", "Bisnisnya merambah ke bank dan kapal uap, kantornya sampai London dan New York. "
                     "Dia juga minta izin buat potong kuncir dan pakai jas ala Eropa. Dikabulkan.", a_bisnis),
    Adegan("pajak", "Tapi bagian paling gila-nya: dia malah pergi. Pemerintah kolonial menagih pajak untung perang, "
                    "tiga puluh lima juta gulden. Plus, dia mau hindari hukum waris Belanda.", a_pajak,
           transisi=False),
    Adegan("singapura", "Sekitar sembilan belas dua puluh, dia pindah ke Singapura. Dia nyumbang seratus "
                        "lima puluh ribu dolar buat Raffles College, cikal bakal Universitas Nasional Singapura.",
           a_singapura),
    Adegan("wafat", "Tahun sembilan belas dua puluh empat, dia meninggal. Warisannya dua ratus juta gulden.", a_wafat),
    Adegan("sita", "Terus, kenapa hartanya di Indonesia lenyap? Tahun sembilan belas enam puluh satu, pengadilan "
                   "ekonomi menyita semua aset perusahaannya di Indonesia.", a_sita, transisi=False),
    Adegan("sekarang", "Tahun sembilan belas enam puluh empat, pabriknya dikelola BUMN, Rajawali Nusantara Indonesia. Sekarang "
                       "dikenal sebagai ID FOOD.", a_sekarang),
    Adegan("penutup", "Jadi, orang terkaya hari ini, belum tentu terkaya selamanya. Follow Ngomongin Sejarah buat "
                      "cerita berikutnya!", a_penutup),
]
