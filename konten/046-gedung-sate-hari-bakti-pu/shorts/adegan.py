"""Shorts ±88 detik: Tujuh pegawai yang nggak pernah pulang — Gedung Sate & asal-usul Hari Bakti PU (3 Desember 1945).

Hook: tujuh pegawai PU tak pernah pulang dari Gedung Sate → tren Hari Bakti PU (3 Des) → gedung dibangun mulai 1920
untuk kantor pemerintah Hindia Belanda → kenapa namanya "sate" (6 bulatan di puncak, konon lambang 6 juta gulden) →
setelah merdeka jadi kantor Pekerjaan Umum → akhir Nov 1945 Sekutu/NICA + Gurkha masuk Bandung → re-hook: penjaganya
bukan tentara → 21 pemuda PU dengan senjata seadanya vs satu kompi Gurkha → 3 Des 1945, 11.00–14.00 → 14 mundur, 7 tak
kembali → payoff: dikubur musuh di halaman gedung; Agustus 1952 tiga jenazah ditemukan, empat belum → batu peringatan
& Hari Bakti PU.

Tren: Hari Bakti Pekerjaan Umum ke-81, 3 Desember 2026.
Visual: ilustrasi Gedung Sate, peta Jawa Barat bergaya perkamen, pasukan titik. Tidak menggambar jenazah/wajah.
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

NAMA_FILE = "gedung-sate-hari-bakti-pu-shorts"
SUARA = "id-ID-ArdiNeural"
KECEPATAN = "+15%"
NADA = "-2Hz"
JUDUL = "GEDUNG SATE"

MASKOT = Path(__file__).resolve().parents[3] / "branding" / "maskot.png"
KREM_LABEL = (240, 225, 190)
BIRU = (30, 80, 150)
HIJAU_TUA = (40, 80, 50)
KUNING = (255, 210, 60)
MERAH_TUA = (150, 30, 25)
COKLAT = (120, 90, 50)
ABU = (90, 90, 95)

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

print("  menyiapkan peta Nusantara...")
NUSA = Peta(90, 142, -16, 24, 60, [], [(-2, 114, 1.5), (0, 101, 1.2), (14, 106, 2), (-2, 121, 1.2),
                                       (-7.0, 107.6, 0.35), (-6.8, 108.2, 0.3)],
            seed=46, darat=pd.SEMUA)
BANDUNG = (-6.90, 107.62)
JAKARTA = (-6.13, 106.82)


def cam(peta, lat, lon, zoom):
    x, y = peta.px(lat, lon)
    return (x, y, zoom)


def layar(peta, kamera, ll):
    return kamera.layar(*peta.px(*ll))


def label(d, xy, isi, uk=40, warna=TINTA, alpha=1.0, font="tangan"):
    se.teks(d, xy, isi, uk, warna, nama_font=font, stroke=5, stroke_warna=KREM_LABEL, alpha=alpha)


def hdr(img, sub="Asal-usul Hari Bakti PU", alpha=1.0):
    se.header(img, JUDUL, sub, alpha)


def besar(d, xy, isi, uk, warna=PUTIH, alpha=1.0, stroke=9, sw=(25, 15, 5)):
    se.teks(d, xy, isi, uk, warna, nama_font="caption", stroke=stroke, stroke_warna=sw, alpha=alpha)


def titik_merah(d, x, y, t, alpha=1.0, r=14):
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


# ------------------------------------------------------------------ ilustrasi Gedung Sate

GW, GH = 900, 620
SPIRE_X, SPIRE_Y = 450, 90  # titik puncak (lokal) untuk zoom ke "tusuk sate"


def gambar_gedung(gaya="siang", bendera_rp=False):
    """Ilustrasi Gedung Sate (disederhanakan): sayap panjang, blok tengah, menara bertingkat, puncak 6 bulatan."""
    im = Image.new("RGBA", (GW, GH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if gaya == "malam":
        dinding, atap, jendela, garis = (70, 55, 55, 255), (30, 22, 26, 255), (255, 170, 80, 255), (25, 18, 20, 255)
    else:
        dinding, atap, jendela, garis = (240, 232, 214, 255), (70, 62, 68, 255), (60, 70, 90, 255), (90, 75, 60, 255)
    tanah = 590
    # bayangan
    d.rectangle((50, tanah - 4, 870, tanah + 14), fill=(0, 0, 0, 70))
    # sayap
    d.rectangle((40, 420, 860, tanah), fill=dinding, outline=garis, width=3)
    d.polygon([(30, 422), (60, 380), (840, 380), (870, 422)], fill=atap, outline=garis)
    for x in list(range(70, 320, 42)) + list(range(600, 850, 42)):
        for y in (445, 515):
            d.rounded_rectangle((x, y, x + 22, y + 48), 10, fill=jendela)
    # blok tengah
    d.rectangle((320, 330, 580, tanah), fill=dinding, outline=garis, width=3)
    d.polygon([(305, 332), (335, 300), (565, 300), (595, 332)], fill=atap, outline=garis)
    for x in range(345, 560, 46):
        d.rounded_rectangle((x, 360, x + 24, 410), 10, fill=jendela)
    d.rounded_rectangle((405, 470, 495, tanah), 40, fill=jendela)  # pintu lengkung
    d.line((410, 455, 490, 455), fill=garis, width=4)
    # menara bertingkat (atap ala pura/pagoda)
    d.rectangle((400, 240, 500, 300), fill=dinding, outline=garis, width=3)
    d.rectangle((425, 255, 475, 290), fill=jendela)
    d.polygon([(355, 302), (395, 250), (505, 250), (545, 302)], fill=atap, outline=garis)
    d.polygon([(380, 252), (410, 205), (490, 205), (520, 252)], fill=atap, outline=garis)
    d.polygon([(405, 207), (428, 168), (472, 168), (495, 207)], fill=atap, outline=garis)
    # tiang puncak + 6 bulatan (tusuk sate)
    d.line((SPIRE_X, 168, SPIRE_X, 30), fill=garis, width=6)
    warna_bulat = (200, 160, 70, 255) if gaya != "malam" else (120, 90, 50, 255)
    for i in range(6):
        y = 152 - i * 20
        d.ellipse((SPIRE_X - 10, y - 9, SPIRE_X + 10, y + 9), fill=warna_bulat, outline=garis, width=2)
    if bendera_rp:
        d.line((560, 300, 560, 190), fill=garis, width=5)
        d.rectangle((562, 192, 640, 218), fill=(210, 30, 35, 255))
        d.rectangle((562, 218, 640, 244), fill=(255, 255, 255, 255), outline=(200, 200, 200, 255))
    return im


_GEDUNG = {}


def gedung(img, cx, cy, s=1.0, alpha=1.0, gaya="siang", bendera_rp=False, jangkar=None):
    """Tempel gedung. jangkar = titik lokal (x, y) yang diletakkan di (cx, cy); default tengah gambar."""
    if alpha <= 0.01 or s <= 0.01:
        return
    kunci = (gaya, bendera_rp)
    if kunci not in _GEDUNG:
        _GEDUNG[kunci] = gambar_gedung(gaya, bendera_rp)
    g = _GEDUNG[kunci]
    jx, jy = jangkar or (GW / 2, GH / 2)
    if abs(s - 1) > 0.005:
        g = g.resize((max(1, int(GW * s)), max(1, int(GH * s))), Image.BICUBIC)
    se.tempel(img, g, alpha, (int(cx - jx * s), int(cy - jy * s)))


def kilat_tembak(d, t, area, n=10, seed=3, alpha=1.0):
    """Kilatan tembakan acak di dalam area (x0, y0, x1, y1)."""
    rnd = random.Random(seed)
    x0, y0, x1, y1 = area
    for i in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        fase = (t * rnd.uniform(1.5, 3.0) + rnd.random()) % 1
        if fase < 0.18:
            r = 10 + 26 * (1 - fase / 0.18)
            a = int(255 * alpha * (1 - fase / 0.18))
            d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 220, 120, a))
            d.ellipse((x - r / 2, y - r / 2, x + r / 2, y + r / 2), fill=(255, 255, 230, a))


def asap(img, t, y0=420, kuat=0.6, seed=5):
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    rnd = random.Random(seed)
    for i in range(14):
        x = rnd.uniform(0, W) + math.sin(t * 0.5 + i) * 30
        y = y0 + rnd.uniform(0, 500) - (t * 20 + i * 30) % 200
        r = rnd.uniform(90, 170)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(60, 50, 50, int(60 * kuat)))
    se.tempel(img, lap, 1.0)


def pasukan(d, cx, cy, n, warna, seed, lebar=300, tinggi=120, alpha=1.0, s=1.0):
    rnd = random.Random(seed)
    for i in range(n):
        x = cx + rnd.uniform(-lebar / 2, lebar / 2)
        y = cy + rnd.uniform(-tinggi / 2, tinggi / 2)
        se.prajurit(d, x, y, warna, s, alpha)


# ------------------------------------------------------------------ adegan


def a_hook(c):
    img = _langit((90, 25, 15), (15, 6, 6))
    se.glow(img, 540, 760, 560, (255, 110, 40), 0.8)
    sk = lerp(1.08, 1.0, ease(clamp(c.t / 0.6)))
    gedung(img, 540, 780, 1.05 * sk, gaya="malam")
    asap(img, c.t, 560, 0.8)
    d = ImageDraw.Draw(img, "RGBA")
    kilat_tembak(d, c.t, (80, 820, 1000, 1000), 12, seed=4)
    pasukan(d, 540, 1065, 30, HIJAU_TUA, 9, lebar=920, tinggi=36, s=1.3)
    besar(d, (540, 1135), "7 PEGAWAI", 120, KUNING, stroke=10)
    besar(d, (540, 1260), "TAK PERNAH PULANG", 82, PUTIH, stroke=10)
    a = c.p(0.22, 0.29) * (1 - c.p(0.52, 0.58))
    se.kartu(img, 540, 440, "Hari ini: Hari Bakti PU", "3 Desember", MERAH, alpha=a, tiang=False,
             skala=skl(c, 0.22))
    pita_teks(img, 440, "4 belum ditemukan. Di mana?", alpha=c.p(0.6, 0.67), uk=46)
    hdr(img, alpha=c.p(0.88, 0.97))
    return img


def a_bandung(c):
    kamera = se.kamera_antara(cam(NUSA, -4, 110, 1.0), cam(NUSA, -6.8, 107.5, 3.0), c.p(0.0, 0.4))
    img = se.render_peta(NUSA, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    x, y = layar(NUSA, kamera, BANDUNG)
    titik_merah(d, x, y, c.t, c.p(0.2, 0.3))
    label(d, (x + 20, y - 60), "Bandung", 50, alpha=c.p(0.2, 0.3))
    s = back_out((c.t / c.d) / 0.12)
    besar(d, (540, 470), "1920", int(130 * s) + 1, (255, 225, 150))
    gedung(img, 540, 900, 0.85 * skl(c, 0.38, 0.12), c.p(0.38, 0.46))
    se.kartu(img, 540, 1250, "Kantor pemerintah Hindia Belanda", "selesai 1924", COKLAT, alpha=c.p(0.6, 0.67),
             tiang=False, skala=skl(c, 0.6))
    hdr(img, "Bandung, 1920")
    return img


def tusuk_sate(d, x, y, s=1.0, alpha=1.0):
    a = int(255 * alpha)
    d.line((x, y + 200 * s, x, y - 30 * s), fill=(200, 170, 110, a), width=max(2, int(8 * s)))
    for i in range(6):
        yy = y + 150 * s - i * 34 * s
        d.rounded_rectangle((x - 22 * s, yy - 15 * s, x + 22 * s, yy + 15 * s), 8, fill=(150, 75, 35, a),
                            outline=(80, 40, 20, a), width=3)


def a_sate(c):
    img = _LATAR.copy()
    z = lerp(0.9, 2.6, ease(c.p(0.05, 0.4)))
    jy = lerp(GH / 2, SPIRE_Y + 30, ease(c.p(0.05, 0.4)))
    cy = lerp(850, 760, ease(c.p(0.05, 0.4)))
    gedung(img, 540, cy, z, jangkar=(GW / 2, jy))
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 460), "KENAPA \"SATE\"?", 100, KUNING, alpha=c.p(0.0, 0.06))
    # sorot 6 bulatan dengan angka
    if c.t / c.d > 0.4:
        for i in range(6):
            k = c.p(0.4 + i * 0.03, 0.44 + i * 0.03)
            if k <= 0:
                continue
            ly = SPIRE_Y + 30 + (152 - i * 20 - (SPIRE_Y + 30)) * 1
            y = cy + (152 - i * 20 - jy) * z
            x = 540
            d.ellipse((x - 34, y - 34, x + 34, y + 34), outline=(220, 30, 30, int(255 * k)), width=5)
            se.teks(d, (x - 80, y), str(i + 1), 40, (200, 30, 30), nama_font="caption", stroke=4,
                    stroke_warna=KREM_LABEL, alpha=k)
    b = c.p(0.55, 0.62)
    if b > 0:
        tusuk_sate(d, 850, 640, 1.0, b)
        label(d, (850, 920), "mirip sate!", 44, alpha=b)
    e = c.p(0.72, 0.78)
    se.kartu(img, 540, 1250, "6 bulatan = 6 juta gulden?", "konon, lambang biaya pembangunannya", MERAH_TUA,
             alpha=e, tiang=False, skala=skl(c, 0.72))
    hdr(img, "Asal-usul nama")
    return img


def a_merdeka(c):
    img = _langit((120, 170, 210), (235, 215, 175))
    d = ImageDraw.Draw(img, "RGBA")
    s = back_out((c.t / c.d) / 0.12)
    besar(d, (540, 460), "1945", int(130 * s) + 1, PUTIH)
    gedung(img, 540, 830, 1.0, bendera_rp=c.t / c.d > 0.2)
    se.kartu(img, 540, 1150, "Jadi kantor Pekerjaan Umum", "", BIRU, alpha=c.p(0.25, 0.32), tiang=False,
             skala=skl(c, 0.25))
    se.kartu(img, 540, 1290, "Dijaga pegawai mudanya", "Angkatan Muda PU", MERAH, alpha=c.p(0.6, 0.67),
             tiang=False, skala=skl(c, 0.6))
    hdr(img, "Setelah merdeka")
    return img


def a_sekutu(c):
    kamera = Kamera(*NUSA.px(-6.55, 107.25), 4.0)
    img = se.render_peta(NUSA, kamera)
    se.tint(img, (40, 10, 5), 0.15)
    d = ImageDraw.Draw(img, "RGBA")
    xj, yj = layar(NUSA, kamera, JAKARTA)
    xb, yb = layar(NUSA, kamera, BANDUNG)
    label(d, (xj, yj - 50), "Jakarta", 44)
    d.ellipse((xj - 10, yj - 10, xj + 10, yj + 10), fill=TINTA)
    titik_merah(d, xb, yb, c.t)
    label(d, (xb + 30, yb + 60), "Bandung", 48)
    jalur = [(xj, yj), (lerp(xj, xb, 0.5) - 60, lerp(yj, yb, 0.5)), (xb - 10, yb - 20)]
    jalur = se.halus(jalur, 3)
    ujung = se.garis_putus(d, jalur, c.p(0.08, 0.4), (40, 90, 50), tebal=9, alpha=1.0)
    if ujung:
        pasukan(d, ujung[0], ujung[1], 14, HIJAU_TUA, 2, lebar=110, tinggi=80, s=1.2)
    s = back_out((c.t / c.d) / 0.12)
    besar(d, (540, 450), "NOVEMBER 1945", int(96 * s) + 1, (255, 225, 150))
    se.kartu(img, 540, 1130, "Sekutu & NICA masuk Bandung", "termasuk serdadu Gurkha", HIJAU_TUA,
             alpha=c.p(0.15, 0.22) * (1 - c.p(0.6, 0.66)), tiang=False, skala=skl(c, 0.15))
    se.kartu(img, 540, 1270, "Target: gedung ini", "", MERAH, alpha=c.p(0.38, 0.44) * (1 - c.p(0.6, 0.66)),
             tiang=False, skala=skl(c, 0.38))
    hdr(img, "Sekutu datang")
    a = c.p(0.64, 0.7)
    if a > 0:
        lap = Image.new("RGBA", (W, H), (15, 8, 6, 225))
        se.tempel(img, lap, a)
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 800), "Tapi penjaganya…", 86, PUTIH, alpha=a)
        besar(d, (540, 920), "BUKAN TENTARA", 100, KUNING, alpha=c.p(0.74, 0.8))
    return img


def a_lawan(c):
    img = _LATAR.copy()
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 450), "21  vs  1 KOMPI", 100, PUTIH, alpha=c.p(0.0, 0.06))
    # kiri: 21 pemuda PU
    a = c.p(0.04, 0.14)
    if a > 0:
        se.panel(img, (60, 560, 520, 1180), alpha=a)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (290, 620), "Pemuda PU", 48, TINTA, nama_font="judul", alpha=a)
        for i in range(21):
            k = c.p(0.06 + i * 0.006, 0.1 + i * 0.006)
            col, row = i % 5, i // 5
            x, y = 170 + col * 60, 720 + row * 60
            if k > 0.02:
                se.prajurit(d, x, y, (210, 40, 40), 1.6 * k)
        se.teks(d, (290, 1060), "pegawai, bukan tentara", 30, (90, 70, 50), nama_font="ui", alpha=a)
    b = c.p(0.32, 0.4)
    if b > 0:
        d = ImageDraw.Draw(img, "RGBA")
        se.kartu(img, 290, 1290, "Senjata seadanya", "beberapa revolver", MERAH, alpha=b, tiang=False,
                 skala=skl(c, 0.32), lebar=400)
    e = c.p(0.55, 0.63)
    if e > 0:
        se.panel(img, (560, 560, 1020, 1180), alpha=e, warna=(205, 215, 195))
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (790, 620), "Gurkha", 48, TINTA, nama_font="judul", alpha=e)
        rnd = random.Random(11)
        for i in range(90):
            k = c.p(0.57 + i * 0.002, 0.6 + i * 0.002)
            x, y = rnd.uniform(610, 970), rnd.uniform(690, 1030)
            if k > 0.02:
                se.prajurit(d, x, y, HIJAU_TUA, 1.15 * k)
        se.teks(d, (790, 1100), "tentara Sekutu", 30, (60, 70, 50), nama_font="ui", alpha=e)
        se.kartu(img, 790, 1290, "Senapan lengkap", "plus pisau kukri", HIJAU_TUA, alpha=c.p(0.75, 0.82),
                 tiang=False, skala=skl(c, 0.75), lebar=400)
    hdr(img, "Perbandingan")
    return img


def jam(d, x, y, r, jam_f, alpha=1.0):
    a = int(255 * alpha)
    d.ellipse((x - r, y - r, x + r, y + r), fill=(247, 236, 208, a), outline=(60, 40, 20, a), width=8)
    for i in range(12):
        s = i / 12 * math.tau
        d.line((x + math.sin(s) * r * 0.8, y - math.cos(s) * r * 0.8, x + math.sin(s) * r * 0.92,
                y - math.cos(s) * r * 0.92), fill=(60, 40, 20, a), width=5)
    sj = (jam_f % 12) / 12 * math.tau
    sm = (jam_f % 1) * math.tau
    d.line((x, y, x + math.sin(sj) * r * 0.5, y - math.cos(sj) * r * 0.5), fill=(40, 25, 10, a), width=10)
    d.line((x, y, x + math.sin(sm) * r * 0.78, y - math.cos(sm) * r * 0.78), fill=(180, 30, 25, a), width=6)
    d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(40, 25, 10, a))


def a_tempur(c):
    img = _langit((150, 110, 80), (60, 40, 30))
    gedung(img, 540, 820, 1.0)
    asap(img, c.t, 520, 1.0, seed=8)
    d = ImageDraw.Draw(img, "RGBA")
    # pasukan mengepung: titik-titik bergerak mendekat dari kiri & kanan
    k = ease(c.p(0.1, 0.5))
    rnd = random.Random(21)
    for i in range(46):
        sisi = -1 if i % 2 else 1
        y = rnd.uniform(950, 1120)
        x_awal = 540 + sisi * rnd.uniform(560, 700)
        x_akhir = 540 + sisi * rnd.uniform(220, 470)
        se.prajurit(d, lerp(x_awal, x_akhir, k), y, HIJAU_TUA, 1.3)
    kilat_tembak(d, c.t, (100, 600, 980, 1100), 16, seed=7, alpha=c.p(0.2, 0.3))
    s = back_out((c.t / c.d) / 0.12)
    besar(d, (540, 450), "3 DESEMBER 1945", int(92 * s) + 1, (255, 225, 150))
    jam_f = lerp(11, 14, ease(c.p(0.45, 0.9)))
    jam(d, 900, 600, 95, jam_f, c.p(0.05, 0.12))
    mnt = int(round(jam_f * 12)) * 5
    se.teks(d, (900, 735), f"{mnt // 60:02d}.{mnt % 60:02d}", 48, PUTIH, nama_font="caption", stroke=5,
            stroke_warna=(25, 15, 5), alpha=c.p(0.05, 0.12))
    se.kartu(img, 540, 1270, "Gedung dikepung", "bertahan ± 3 jam", MERAH, alpha=c.p(0.25, 0.32), tiang=False,
             skala=skl(c, 0.25))
    hdr(img, "Hari pertempuran")
    return img


def a_korban(c):
    img = _langit((40, 30, 30), (12, 8, 8))
    d = ImageDraw.Draw(img, "RGBA")
    k = ease(c.p(0.2, 0.55))
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lap)
    for i in range(14):
        # 14 mundur: bergeser ke kiri & memudar
        col, row = i % 7, i // 7
        x, y = 240 + col * 100, 720 + row * 110
        se.prajurit(dl, x - k * 700, y + k * 40, (210, 40, 40), 2.4)
    se.tempel(img, lap, 1 - k * 0.85)
    d = ImageDraw.Draw(img, "RGBA")
    for j in range(7):
        x, y = 240 + j * 100, 940
        kk = c.p(0.55, 0.7)
        warna = (int(lerp(210, 120, kk)), int(lerp(40, 115, kk)), int(lerp(40, 110, kk)))
        se.prajurit(d, x, y, warna, 2.4)
        if kk > 0:
            se.teks(d, (x, y - 70), "?", 54, KUNING, nama_font="caption", stroke=5, stroke_warna=(25, 15, 5),
                    alpha=kk)
    a = c.p(0.25, 0.32)
    se.kartu(img, 280, 1150, "14 mundur", "selamat keluar gedung", BIRU, alpha=a, tiang=False, skala=skl(c, 0.25))
    besar(d, (540, 470), "21 PENJAGA", 104, PUTIH, alpha=c.p(0.0, 0.06) * (1 - c.p(0.55, 0.6)))
    besar(d, (540, 470), "7 TAK KEMBALI", 104, KUNING, alpha=c.p(0.6, 0.66))
    se.kartu(img, 790, 1150, "7 tak kembali", "", MERAH, alpha=c.p(0.6, 0.67), tiang=False, skala=skl(c, 0.6))
    hdr(img, "Setelah pertempuran")
    return img


def a_payoff(c):
    img = _langit((150, 180, 210), (200, 190, 170))
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lap)
    # penampang tanah
    dl.rectangle((0, 760, W, 1400), fill=(120, 85, 55, 255))
    dl.rectangle((0, 760, W, 790), fill=(90, 140, 60, 255))
    rnd = random.Random(3)
    for i in range(140):
        x, y = rnd.uniform(0, W), rnd.uniform(800, 1400)
        r = rnd.uniform(3, 9)
        dl.ellipse((x - r, y - r, x + r, y + r), fill=(95, 65, 40, 255))
    se.tempel(img, lap, 1.0)
    gedung(img, 540, 760, 0.62, jangkar=(GW / 2, 590))
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 450), "DI HALAMANNYA SENDIRI", 66, KUNING, alpha=c.p(0.0, 0.06))
    angkat = ease(c.p(0.42, 0.56))
    for j in range(7):
        x = 200 + j * 113
        y = 1020
        a = c.p(0.1 + j * 0.02, 0.16 + j * 0.02)
        if j < 3:
            y = lerp(1020, 860, angkat)
        if a > 0.02:
            d.rounded_rectangle((x - 40 * a, y - 26 * a, x + 40 * a, y + 26 * a), 12, fill=(240, 228, 200, 255),
                                outline=(60, 40, 20, 255), width=4)
        if j >= 3 and c.p(0.68, 0.74) > 0:
            se.teks(d, (x, y), "?", 46, (200, 30, 30), nama_font="caption", alpha=c.p(0.68, 0.74))
    se.kartu(img, 540, 620, "Dikubur musuh di halaman gedung", "", MERAH, alpha=c.p(0.08, 0.15) * (1 - c.p(0.4, 0.45)),
             tiang=False, skala=skl(c, 0.08))
    se.kartu(img, 330, 1190, "Agustus 1952: 3 ditemukan", "dipindah ke TMP Cikutra", BIRU,
             alpha=c.p(0.45, 0.52), tiang=False, skala=skl(c, 0.45))
    b = c.p(0.7, 0.77)
    if b > 0:
        pita_teks(img, 1330, "4 lainnya: belum ditemukan", uk=46, alpha=b)
    hdr(img, "Jawabannya")
    return img


NAMA = ["Didi Hardianto Kamarga", "Muchtaruddin", "Soehodo", "Rio Soesilo", "Soebengat", "Ranu", "Soerjono"]


def a_sekarang(c):
    img = _langit((120, 160, 200), (225, 210, 180))
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lap)
    dl.rectangle((0, 1180, W, 1400), fill=(110, 150, 80, 255))
    # batu peringatan
    dl.rounded_rectangle((200, 560, 880, 1220), 40, fill=(150, 150, 150, 255), outline=(80, 80, 85, 255), width=8)
    dl.rounded_rectangle((235, 595, 845, 1185), 26, outline=(110, 110, 115, 255), width=3)
    se.tempel(img, lap, c.p(0.0, 0.08))
    d = ImageDraw.Draw(img, "RGBA")
    se.teks(d, (540, 650), "7 PAHLAWAN PU", 46, (40, 40, 45), nama_font="judul", alpha=c.p(0.05, 0.12))
    for i, nm in enumerate(NAMA):
        se.teks(d, (540, 730 + i * 62), nm, 40, (45, 45, 50), nama_font="tangan", alpha=c.p(0.1 + i * 0.04, 0.16 + i * 0.04))
    se.teks(d, (540, 1160), "3 Desember 1945", 32, (60, 60, 65), nama_font="ui", alpha=c.p(0.4, 0.46))
    besar(d, (540, 460), "DIKENANG", 104, PUTIH, alpha=c.p(0.0, 0.06))
    b = c.p(0.55, 0.62)
    if b > 0:
        pita_teks(img, 1300, "Tiap 3 Desember: Hari Bakti PU", uk=46, alpha=b)
    hdr(img, "Hari ini")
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
    a = c.p(0.02, 0.1) * (1 - c.p(0.52, 0.58))
    if a > 0:
        gedung(img, 540, 930, 0.95, a)
        se.panel(img, (110, 420, 970, 640), alpha=a)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 490), "Di balik gedung ikonik Bandung", 44, TINTA, nama_font="judul", alpha=a)
        se.teks(d, (540, 570), "ada 7 penjaga sampai akhir", 40, (90, 70, 50), alpha=a)
    b = c.p(0.56, 0.64)
    if b > 0:
        m = maskot()
        if m is not None:
            loncat = abs(math.sin(c.t * 5)) * 18
            se.tempel(img, m, b, (540 - m.width // 2, int(560 - loncat)))
        lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lap)
        sk = back_out((c.t / c.d - 0.56) / 0.1)
        w2 = 380 * sk
        dl.rounded_rectangle((540 - w2, 960, 540 + w2, 1090), 40, fill=(200, 52, 44, 245))
        dl.text((540, 1025), "NGOMONGIN SEJARAH", font=se.font("caption", int(56 * sk) + 1), fill=PUTIH, anchor="mm")
        dl.text((540, 1160), "Follow buat cerita berikutnya", font=se.font("ui", 42), fill=PUTIH, anchor="mm",
                stroke_width=4, stroke_fill=(0, 0, 0))
        se.tempel(img, lap, b)
    return img


print("  menyiapkan latar...")
_LATAR = se.latar_tekstur(W, H, 46, warna=(222, 200, 155)).convert("RGBA")
se.tint(_LATAR, (30, 15, 5), 0.55)

ADEGAN = [
    Adegan("hook", "Tujuh pegawai kantor ini nggak pernah pulang. Lagi rame Hari Bakti PU hari ini? Ini "
                   "asal-usulnya. Dan empat dari mereka, sampai sekarang belum ditemukan. Di mana? Jawabannya di "
                   "akhir.", a_hook, transisi=False),
    Adegan("bandung", "Ini Gedung Sate di Bandung. Mulai dibangun tahun sembilan belas dua puluh, buat kantor "
                      "pemerintah Hindia Belanda.", a_bandung),
    Adegan("sate", "Kenapa namanya sate? Lihat puncaknya. Ada enam bulatan, mirip tusuk sate. Konon, itu lambang "
                   "biaya pembangunannya, enam juta gulden.", a_sate),
    Adegan("merdeka", "Setelah Indonesia merdeka, gedung ini jadi kantor Pekerjaan Umum. Pegawai mudanya bertekad "
                      "menjaganya.", a_merdeka),
    Adegan("sekutu", "Akhir November empat lima, pasukan Sekutu dan NICA masuk Bandung, termasuk serdadu Gurkha. "
                     "Gedung ini mau direbut. Tapi penjaganya, bukan tentara.", a_sekutu),
    Adegan("lawan", "Cuma dua puluh satu pemuda PU. Senjatanya seadanya, beberapa revolver. Lawannya? Satu kompi "
                    "Gurkha, bersenapan lengkap.", a_lawan),
    Adegan("tempur", "Tiga Desember, jam sebelas siang, gedung dikepung. Mereka bertahan sampai jam dua siang.",
           a_tempur),
    Adegan("korban", "Empat belas orang berhasil mundur. Tujuh lainnya, nggak pernah kembali.", a_korban),
    Adegan("payoff", "Ternyata, mereka dikubur musuh di halaman gedung itu sendiri. Tahun lima dua, tanahnya digali. "
                     "Tiga jenazah ditemukan. Empat lainnya? Sampai sekarang belum ketemu.", a_payoff),
    Adegan("sekarang", "Nama mereka diukir di batu peringatan di Gedung Sate. Tiap tiga Desember, mereka dikenang "
                       "lewat Hari Bakti PU.", a_sekarang),
    Adegan("penutup", "Di balik gedung ikonik itu, ada tujuh penjaga sampai akhir. Follow Ngomongin Sejarah buat "
                      "cerita berikutnya!", a_penutup),
]
