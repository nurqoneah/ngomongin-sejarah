"""Shorts ±88 detik: Jalan tol pernah ditolak — Jagorawi, tol pertama Indonesia (1978).

1955 Wali Kota Sudiro usul jalan berbayar → ditolak dewan kota (DPRDS). Awal 1970-an Jakarta–Bogor macet (truk semen
Cibinong), Menteri PU Sutami angkat lagi ide tol. 1973 dibangun (kontraktor Hyundai, sebagian dana pinjaman AS).
9 Maret 1978 diresmikan Soeharto, Jasa Marga lahir 1 Maret 1978. Warga belum terbiasa (nyeberang, lempar batu, bambu).
Payoff: tarif Rp 13/km sedan, Rp 20/km truk. Sekarang tol beroperasi > 3.100 km.

Tren: "jalan tol jagorawi" naik di Google Trends Indonesia (kecelakaan KM 18, 29 November 2026).
Visual: gerbang tol ilustrasi, peta Jakarta–Bogor bergaya perkamen, rute tol tergambar, mobil/truk titik, peta Jawa–Sumatra.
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

NAMA_FILE = "jagorawi-tol-pertama-shorts"
SUARA = "id-ID-ArdiNeural"
KECEPATAN = "+15%"
NADA = "-2Hz"
JUDUL = "TOL PERTAMA"

MASKOT = Path(__file__).resolve().parents[3] / "branding" / "maskot.png"
KREM = (247, 236, 208)
KREM_LABEL = (240, 225, 190)
BIRU = (30, 80, 150)
HIJAU_TOL = (20, 110, 70)
ASPAL = (55, 55, 62)
KUNING = (255, 210, 60)
ORANYE = (230, 120, 30)
MERAH_TUA = (150, 30, 25)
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

DARAT = [(-5.98, 106.3), (-5.98, 106.45), (-6.0, 106.55), (-6.01, 106.67), (-6.06, 106.72), (-6.105, 106.77), (-6.11, 106.79),
         (-6.122, 106.808), (-6.123, 106.84), (-6.1, 106.885), (-6.1, 106.93), (-6.095, 106.96), (-6.03, 107.0),
         (-5.93, 107.03), (-5.95, 107.25), (-5.9, 107.45), (-7.3, 107.45), (-7.3, 106.3)]

print("  menyiapkan peta Jakarta–Bogor...")
JKT = Peta(106.4, 107.3, -7.2, -5.6, 1400, [], [(-6.72, 106.73, 0.07), (-6.78, 106.98, 0.08), (-6.6, 107.05, 0.05)],
           seed=43, darat=[DARAT])
print("  menyiapkan peta Jawa–Sumatra...")
NUSA = Peta(95, 125, -14.5, 2.5, 90, [], [(-7.2, 110.0, 0.5), (-7.6, 112.6, 0.4), (-2.0, 102.0, 0.8)],
            seed=44, darat=pd.SEMUA)

KOTA = {"Jakarta": (-6.175, 106.827), "Cawang": (-6.245, 106.873), "Cibinong": (-6.48, 106.85),
        "Bogor": (-6.595, 106.80), "Ciawi": (-6.655, 106.85)}
TOL = [(-6.245, 106.873), (-6.30, 106.885), (-6.37, 106.895), (-6.43, 106.882), (-6.49, 106.872), (-6.55, 106.85),
       (-6.60, 106.825), (-6.625, 106.832), (-6.655, 106.848)]
JALAN_LAMA = [(-6.235, 106.86), (-6.29, 106.852), (-6.36, 106.838), (-6.42, 106.826), (-6.48, 106.83),
              (-6.54, 106.808), (-6.59, 106.795)]
PABRIK = (-6.475, 106.875)

TRANS_JAWA = [(-5.93, 105.99), (-6.18, 106.63), (-6.2, 106.85), (-6.42, 107.45), (-6.75, 108.5), (-6.87, 109.0),
              (-6.9, 109.67), (-6.99, 110.42), (-7.55, 110.8), (-7.4, 111.45), (-7.6, 112.1), (-7.3, 112.7),
              (-7.75, 113.2)]
CIPULARANG = [(-6.42, 107.45), (-6.6, 107.45), (-6.92, 107.6)]
TRANS_SUMATRA = [(-5.87, 105.75), (-5.4, 105.27), (-4.9, 105.2), (-3.4, 104.83), (-2.98, 104.75)]
SUMATRA_UTARA = [(-2.98, 104.75), (-3.2, 104.65)]


def cam(lat, lon, zoom, p=JKT):
    x, y = p.px(lat, lon)
    return (x, y, zoom)


def peta(kamera, p=JKT):
    img = se.render_peta(p, kamera)
    return img, ImageDraw.Draw(img, "RGBA")


def layar(kamera, ll, p=JKT):
    return kamera.layar(*p.px(*ll))


def label(d, xy, isi, uk=40, warna=TINTA, alpha=1.0, font="tangan"):
    se.teks(d, xy, isi, uk, warna, nama_font=font, stroke=5, stroke_warna=KREM_LABEL, alpha=alpha)


def hdr(img, sub="Jagorawi · 1978", alpha=1.0):
    se.header(img, JUDUL, sub, alpha)


def potong(titik, k):
    """Bagian awal polyline sepanjang fraksi k."""
    if k <= 0 or len(titik) < 2:
        return titik[:1]
    seg = [math.dist(titik[i], titik[i + 1]) for i in range(len(titik) - 1)]
    total = sum(seg) * clamp(k)
    hasil = [titik[0]]
    for i, s in enumerate(seg):
        if total >= s:
            hasil.append(titik[i + 1])
            total -= s
        else:
            f = total / s if s else 0
            a, b = titik[i], titik[i + 1]
            hasil.append((lerp(a[0], b[0], f), lerp(a[1], b[1], f)))
            break
    return hasil


def jalan(d, kamera, rute, k, p=JKT, tebal=22, warna=ASPAL, garis=True, alpha=1.0):
    """Jalan tol tebal (aspal + marka putih putus-putus) tergambar sampai fraksi k."""
    if k <= 0.001 or alpha <= 0.01:
        return
    pts = [layar(kamera, ll, p) for ll in rute]
    pts = potong(pts, k)
    if len(pts) < 2:
        return
    a = int(255 * alpha)
    d.line(pts, fill=(20, 15, 10, a), width=tebal + 8, joint="curve")
    d.line(pts, fill=tuple(warna) + (a,), width=tebal, joint="curve")
    if garis:
        se.garis_putus(d, pts, 1.0, (250, 245, 230), tebal=max(2, tebal // 6), putus=14, celah=12, alpha=alpha,
                       panah=False)


def titik_kota(d, kamera, nama, alpha=1.0, uk=40, dy=-46, p=JKT, kota=None):
    ll = (kota or KOTA)[nama]
    x, y = layar(kamera, ll, p)
    a = int(255 * alpha)
    d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=(200, 40, 30, a), outline=(255, 255, 255, a), width=3)
    label(d, (x, y + dy), nama, uk, TINTA, alpha)
    return x, y


def stempel(img, isi, cx, cy, s, uk=76, sudut=-8, warna=(210, 30, 30)):
    if s <= 0.01:
        return
    f = se.font("caption", uk)
    lw = int(f.getlength(isi)) + 80
    lap = Image.new("RGBA", (lw, uk + 90), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lap)
    dl.rounded_rectangle((10, 10, lw - 10, uk + 80), 22, fill=(247, 236, 208, 225), outline=tuple(warna) + (255,),
                         width=12)
    dl.text((lw / 2, (uk + 90) / 2), isi, font=f, fill=tuple(warna) + (255,), anchor="mm")
    lap = lap.rotate(sudut, Image.BICUBIC, expand=True)
    lap = lap.resize((max(1, int(lap.width * s)), max(1, int(lap.height * s))))
    se.tempel(img, lap, 1.0, (int(cx - lap.width // 2), int(cy - lap.height // 2)))


def pita(img, y, isi, warna_garis=(170, 30, 20), uk=50, alpha=1.0, x0=70, x1=1010, tinggi=104):
    if alpha <= 0.01:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lap)
    dl.rounded_rectangle((x0, y - tinggi / 2, x1, y + tinggi / 2), 30, fill=(247, 236, 208, 242),
                         outline=tuple(warna_garis) + (255,), width=6)
    se.tempel(img, lap, alpha)
    d = ImageDraw.Draw(img, "RGBA")
    se.teks(d, ((x0 + x1) / 2, y), isi, uk, warna_garis, nama_font="caption", alpha=alpha)


def besar(d, xy, isi, uk, warna=PUTIH, alpha=1.0, stroke=9, sw=(25, 15, 5)):
    se.teks(d, xy, isi, uk, warna, nama_font="caption", stroke=stroke, stroke_warna=sw, alpha=alpha)


def mobil_samping(d, x, y, s=1.0, warna=(200, 50, 40), alpha=1.0, truk=False):
    """Mobil / truk tampak samping, menghadap ke kanan. (x, y) = titik tengah bawah."""
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    gelap = (25, 20, 18, a)
    if truk:
        d.rounded_rectangle((x - 120 * s, y - 110 * s, x + 40 * s, y - 22 * s), int(6 * s), fill=(150, 150, 150, a),
                            outline=gelap, width=max(2, int(4 * s)))
        d.rounded_rectangle((x + 40 * s, y - 85 * s, x + 110 * s, y - 22 * s), int(10 * s), fill=tuple(warna) + (a,),
                            outline=gelap, width=max(2, int(4 * s)))
        d.rectangle((x + 70 * s, y - 75 * s, x + 100 * s, y - 50 * s), fill=(160, 200, 220, a))
        roda = (-85, -40, 75)
    else:
        d.polygon([(x - 60 * s, y - 55 * s), (x - 35 * s, y - 95 * s), (x + 40 * s, y - 95 * s), (x + 70 * s, y - 55 * s)],
                  fill=tuple(warna) + (a,), outline=gelap)
        d.polygon([(x - 45 * s, y - 58 * s), (x - 28 * s, y - 86 * s), (x + 2 * s, y - 86 * s), (x + 2 * s, y - 58 * s)],
                  fill=(160, 200, 220, a))
        d.polygon([(x + 10 * s, y - 58 * s), (x + 10 * s, y - 86 * s), (x + 36 * s, y - 86 * s), (x + 58 * s, y - 58 * s)],
                  fill=(160, 200, 220, a))
        d.rounded_rectangle((x - 100 * s, y - 60 * s, x + 105 * s, y - 20 * s), int(12 * s), fill=tuple(warna) + (a,),
                            outline=gelap, width=max(2, int(4 * s)))
        roda = (-60, 62)
    for rx in roda:
        cx = x + rx * s
        d.ellipse((cx - 22 * s, y - 42 * s, cx + 22 * s, y + 2 * s), fill=gelap)
        d.ellipse((cx - 9 * s, y - 29 * s, cx + 9 * s, y - 11 * s), fill=(170, 170, 170, a))


def koin(d, x, y, r, alpha=1.0):
    a = int(255 * alpha)
    d.ellipse((x - r, y - r, x + r, y + r), fill=(235, 190, 60, a), outline=(120, 80, 20, a), width=max(2, r // 8))
    se.teks(d, (x, y + 2), "Rp", max(10, int(r * 0.8)), (120, 80, 20), nama_font="caption", alpha=alpha)


# ------------------------------------------------------------------ ilustrasi gerbang tol


def _langit(atas, bawah):
    g = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    arr = (np.array(atas, np.float32) * (1 - g) + np.array(bawah, np.float32) * g).repeat(W, axis=1)
    img = Image.fromarray(arr.astype(np.uint8), "RGB").convert("RGBA")
    return img


def gerbang(t, gelap=0.0, buka=0.0, angka=None):
    """Gerbang tol tampak depan + jalan perspektif. buka: 0..1 palang terangkat. angka: teks layar tarif."""
    img = _langit(se.lerp_rgb((40, 70, 130), (15, 20, 40), gelap), se.lerp_rgb((245, 160, 80), (90, 60, 50), gelap))
    d = ImageDraw.Draw(img, "RGBA")
    cak = 900  # garis cakrawala
    # bukit jauh
    d.polygon([(0, cak), (0, cak - 90), (200, cak - 150), (420, cak - 80), (650, cak - 170), (880, cak - 90),
               (1080, cak - 140), (1080, cak)], fill=(70, 80, 90, 255))
    # tanah + jalan perspektif
    d.rectangle((0, cak, W, H), fill=(95, 120, 70, 255))
    d.polygon([(470, cak), (610, cak), (1300, H), (-220, H)], fill=ASPAL + (255,))
    for i in range(10):
        f0 = ((i / 10) + t * 0.6) % 1
        f1 = f0 + 0.04
        y0, y1 = cak + (H - cak) * f0 ** 2, cak + (H - cak) * f1 ** 2
        w0, w1 = 4 + 30 * f0 ** 2, 4 + 30 * f1 ** 2
        d.polygon([(540 - w0, y0), (540 + w0, y0), (540 + w1, y1), (540 - w1, y1)], fill=(250, 240, 200, 230))
    # kanopi gerbang
    d.rectangle((60, 520, 1020, 610), fill=(20, 110, 70, 255), outline=(10, 40, 25, 255), width=6)
    d.rectangle((60, 610, 1020, 632), fill=(240, 240, 235, 255))
    se.teks(d, (540, 566), "GERBANG TOL", 58, PUTIH, nama_font="caption", stroke=4, stroke_warna=(10, 40, 25))
    for px in (110, 330, 750, 970):
        d.rectangle((px - 16, 632, px + 16, 905), fill=(200, 200, 195, 255), outline=(60, 60, 60, 255), width=3)
    # dua bilik
    for bx in (330, 750):
        d.rounded_rectangle((bx - 70, 720, bx + 70, 905), 10, fill=(240, 235, 220, 255), outline=(40, 40, 40, 255),
                            width=4)
        d.rectangle((bx - 50, 745, bx + 50, 810), fill=(150, 190, 210, 255), outline=(40, 40, 40, 255), width=3)
        lampu = (60, 200, 90) if buka > 0.5 else (220, 50, 40)
        d.ellipse((bx - 14, 660, bx + 14, 688), fill=lampu + (255,), outline=(30, 30, 30, 255), width=3)
    # palang (dari bilik kiri ke tengah)
    sud = math.radians(-70 * clamp(buka))
    px0, py0 = 400, 840
    pjg = 280
    ex, ey = px0 + pjg * math.cos(sud), py0 + pjg * math.sin(sud)
    n = 7
    for i in range(n):
        f0, f1 = i / n, (i + 1) / n
        d.line((lerp(px0, ex, f0), lerp(py0, ey, f0), lerp(px0, ex, f1), lerp(py0, ey, f1)),
               fill=((220, 40, 30) if i % 2 == 0 else (250, 250, 250)) + (255,), width=16)
    if angka:
        d.rounded_rectangle((640, 690, 860, 730), 6, fill=(15, 15, 15, 255))
        se.teks(d, (750, 711), angka, 28, (255, 190, 40), nama_font="ui")
    if gelap > 0:
        se.tint(img, (10, 8, 20), 0.35 * gelap)
    return img


# ------------------------------------------------------------------ adegan


def a_hook(c):
    img = gerbang(c.t, gelap=0.25)
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 1030), "JALAN TOL", 130, KUNING, stroke=10)
    s = lerp(1.9, 1.0, ease(clamp(c.t / 0.35)))
    stempel(img, "DITOLAK!", 540, 1200, s, uk=118, sudut=-7)
    a = c.p(0.32, 0.4) * (1 - c.p(0.7, 0.76))
    se.kartu(img, 540, 430, "Lagi rame: Tol Jagorawi", "tol pertama di Indonesia", HIJAU_TOL, alpha=a, tiang=False,
             skala=back_out((c.t / c.d - 0.32) / 0.1))
    pita(img, 430, "Tarif pertamanya? Nanti di akhir…", alpha=c.p(0.76, 0.84), uk=44)
    hdr(img, alpha=c.p(0.85, 0.97))
    return img


def a_sudiro(c):
    kamera = se.kamera_antara(cam(-6.12, 106.83, 2.4), cam(-6.15, 106.84, 1.7), c.p(0.0, 0.6))
    img, d = peta(kamera)
    x, y = titik_kota(d, kamera, "Jakarta", uk=48)
    s = back_out((c.t / c.d) / 0.12)
    besar(d, (540, 470), "1955", int(130 * s) + 1, (255, 225, 150))
    se.kartu(img, 540, 640, "Sudiro", "Wali Kota Jakarta 1953–1960", BIRU, alpha=c.p(0.08, 0.16), tiang=False,
             skala=back_out((c.t / c.d - 0.08) / 0.1))
    # kas menipis
    k = c.p(0.2, 0.45)
    if k > 0:
        a = c.p(0.2, 0.28) * (1 - c.p(0.55, 0.6))
        se.panel(img, (240, 900, 840, 1080), alpha=a)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 940), "Kas kota", 40, TINTA, nama_font="judul", alpha=a)
        isi = 1 - 0.8 * k
        d.rounded_rectangle((290, 990, 790, 1040), 14, outline=(90, 70, 50, int(255 * a)), width=4)
        d.rounded_rectangle((296, 996, 296 + 488 * isi, 1034), 10, fill=(200, 60, 40, int(255 * a)))
    b = c.p(0.6, 0.68)
    if b > 0:
        se.kartu(img, 540, 990, "Ide: jalan berbayar", "mau lewat? bayar dulu", (180, 120, 20), alpha=b, tiang=False,
                 skala=back_out((c.t / c.d - 0.6) / 0.1))
        d = ImageDraw.Draw(img, "RGBA")
        for i in range(3):
            f = (c.t * 0.9 + i / 3) % 1
            koin(d, 380 + i * 160, 1150 - 40 * math.sin(f * math.pi), 34, b)
    hdr(img, "Ide awal · 1955")
    return img


def a_ditolak(c):
    img = Image.new("RGBA", (W, H), (32, 30, 36, 255))
    se.panel(img, (80, 420, 1000, 1300), alpha=c.p(0, 0.06))
    d = ImageDraw.Draw(img, "RGBA")
    se.teks(d, (540, 500), "Usul jalan tol, 1955", 50, MERAH_TUA, nama_font="judul", alpha=c.p(0.0, 0.08))
    se.teks(d, (540, 560), "dibahas dewan kota (DPRD Sementara)", 32, (90, 70, 50), alpha=c.p(0.02, 0.1))
    alasan = [("Memberatkan warga", 0.12), ("Bisa bikin macet", 0.32), ("Mirip pungutan zaman kolonial", 0.52)]
    for i, (isi, mulai) in enumerate(alasan):
        se.kartu(img, 540, 680 + i * 150, isi, "", (120, 90, 50), alpha=c.p(mulai, mulai + 0.06), tiang=False,
                 lebar=760)
    s = c.p(0.72, 0.8)
    if s > 0:
        stempel(img, "DITOLAK", 540, 1170, lerp(1.8, 1.0, s), uk=110, sudut=-9)
    hdr(img, "Ide awal · 1955")
    return img


def _jalan_lama_macet(d, kamera, t, kuat=1.0, alpha=1.0):
    pts = [layar(kamera, ll) for ll in JALAN_LAMA]
    a = int(255 * alpha)
    d.line(pts, fill=(60, 40, 25, a), width=18, joint="curve")
    d.line(pts, fill=(200, 175, 130, a), width=11, joint="curve")
    rng = random.Random(4)
    n = int(70 * kuat)
    for i in range(n):
        f = (i / 70 + t * 0.004 * (1 + rng.random())) % 1
        x, y = se.titik_di_jalur(pts, f)[0]
        w = 8
        warna = [(220, 60, 40), (240, 240, 235), (60, 110, 200), (240, 200, 40), (150, 150, 150)][i % 5]
        d.rectangle((x - w, y - w * 0.6, x + w, y + w * 0.6), fill=warna + (a,), outline=(20, 15, 10, a))


def a_macet(c):
    kamera = Kamera(*cam(-6.42, 106.84, 0.95))
    img, d = peta(kamera)
    _jalan_lama_macet(d, kamera, c.t, kuat=c.p(0.0, 0.4), alpha=c.p(0, 0.08))
    for n in ("Jakarta", "Bogor"):
        titik_kota(d, kamera, n, uk=46)
    titik_kota(d, kamera, "Cibinong", uk=36, dy=40)
    besar(d, (540, 450), "AWAL 1970-AN", 80, (255, 225, 150), alpha=c.p(0.0, 0.08))
    a = c.p(0.45, 0.53)
    if a > 0:
        x, y = layar(kamera, PABRIK)
        se.kartu(img, min(x + 60, W - 230), y - 20, "Pabrik semen", "truk-truk berat", ABU, alpha=a,
                 skala=back_out((c.t / c.d - 0.45) / 0.1))
        d = ImageDraw.Draw(img, "RGBA")
        for i in range(3):
            f = (c.t * 0.05 + i * 0.12) % 0.5
            xx, yy = se.titik_di_jalur([layar(kamera, ll) for ll in JALAN_LAMA], 0.45 - f)[0]
            mobil_samping(d, xx - 20, yy + 6, 0.32, (90, 90, 95), a, truk=True)
    se.kartu(img, 270, 820, "Jakarta–Bogor:", "macet parah", MERAH, alpha=c.p(0.15, 0.23), tiang=False)
    hdr(img, "Jakarta makin padat")
    return img


def a_sutami(c):
    kamera = Kamera(*cam(-6.42, 106.85, 0.95))
    img, d = peta(kamera)
    _jalan_lama_macet(d, kamera, c.t, kuat=0.7, alpha=0.6)
    pts = [layar(kamera, ll) for ll in TOL]
    se.garis_putus(d, pts, c.p(0.25, 0.6), (200, 30, 30), tebal=10, putus=22, celah=14)
    for n in ("Jakarta", "Bogor"):
        titik_kota(d, kamera, n, uk=46)
    se.kartu(img, 540, 450, "Sutami", "Menteri Pekerjaan Umum", (180, 120, 20), alpha=c.p(0.02, 0.1), tiang=False,
             skala=back_out((c.t / c.d - 0.02) / 0.1))
    se.kartu(img, 760, 1000, "Jalan bebas hambatan", "tarif buat biaya perawatan", HIJAU_TOL,
             alpha=c.p(0.35, 0.43) * (1 - c.p(0.68, 0.72)), tiang=False, skala=back_out((c.t / c.d - 0.35) / 0.1))
    a = c.p(0.72, 0.78)
    if a > 0:
        se.tint(img, (10, 6, 0), 0.45 * a)
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 900), "Tapi bagian paling", 74, PUTIH, alpha=a)
        besar(d, (540, 1000), "serunya…", 96, KUNING, alpha=a)
    hdr(img, "Ide lama diangkat lagi")
    return img


def a_bangun(c):
    kamera = se.kamera_antara(cam(-6.40, 106.86, 1.15), cam(-6.42, 106.85, 0.95), c.p(0.0, 0.8))
    img, d = peta(kamera)
    jalan(d, kamera, TOL, c.p(0.05, 0.85), tebal=20)
    for n in ("Jakarta", "Bogor"):
        titik_kota(d, kamera, n, uk=46)
    s = back_out((c.t / c.d) / 0.12)
    besar(d, (540, 450), "1973", int(120 * s) + 1, (255, 225, 150))
    se.kartu(img, 790, 560, "Mulai dibangun", "", HIJAU_TOL, alpha=c.p(0.05, 0.12), tiang=False)
    se.kartu(img, 290, 900, "Kontraktor: Hyundai", "dari Korea Selatan", BIRU, alpha=c.p(0.3, 0.38), tiang=False,
             skala=back_out((c.t / c.d - 0.3) / 0.1))
    se.kartu(img, 790, 1100, "Sebagian dana", "pinjaman dari Amerika", (120, 90, 50), alpha=c.p(0.62, 0.7),
             tiang=False, skala=back_out((c.t / c.d - 0.62) / 0.1))
    hdr(img, "Pembangunan")
    return img


def a_resmi(c):
    kamera = Kamera(*cam(-6.42, 106.85, 0.95))
    img, d = peta(kamera)
    jalan(d, kamera, TOL, 1.0, tebal=20)
    # mobil melaju di tol
    pts = [layar(kamera, ll) for ll in TOL]
    for i in range(5):
        f = (c.t * 0.08 + i * 0.2) % 1
        x, y = se.titik_di_jalur(pts, f)[0]
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=[(220, 60, 40), (250, 250, 250), (60, 110, 200)][i % 3] + (255,),
                  outline=(20, 15, 10, 255), width=2)
    besar(d, (540, 440), "9 MARET 1978", 90, (255, 225, 150), alpha=c.p(0.0, 0.06))
    se.kartu(img, 540, 540, "Diresmikan Presiden Soeharto", "", MERAH, alpha=c.p(0.04, 0.12), tiang=False)
    nama = [("Jakarta", "JA·karta"), ("Bogor", "bo·GOR"), ("Ciawi", "ci·AWI")]
    for i, (n, sing) in enumerate(nama):
        a = c.p(0.3 + i * 0.07, 0.36 + i * 0.07)
        if a > 0:
            x, y = layar(kamera, KOTA[n])
            d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(200, 40, 30, int(255 * a)), outline=(255, 255, 255, int(255 * a)), width=3)
            besar(d, (820, 690 + i * 95), sing, 60, KUNING, a, stroke=7)
    b = c.p(0.55, 0.62)
    if b > 0:
        pita(img, 1030, "JA + GOR + AWI = JAGORAWI", warna_garis=HIJAU_TOL, uk=50, alpha=b)
    se.kartu(img, 540, 1150, "Pengelola: PT Jasa Marga", "dibentuk 1 Maret 1978", BIRU, alpha=c.p(0.78, 0.85),
             tiang=False, skala=back_out((c.t / c.d - 0.78) / 0.1))
    hdr(img, "Diresmikan")
    return img


def a_warga(c):
    img = _langit((150, 195, 235), (220, 235, 245))
    d = ImageDraw.Draw(img, "RGBA")
    jy = 1060
    d.rectangle((0, 760, W, H), fill=(110, 150, 80, 255))
    # pohon & rumah kampung di belakang
    rng = random.Random(8)
    for i in range(7):
        x = 60 + i * 160 + rng.uniform(-20, 20)
        d.polygon([(x - 60, 760), (x, 700), (x + 60, 760)], fill=(150, 70, 50, 255), outline=(60, 30, 20, 255))
        d.rectangle((x - 50, 760, x + 50, 830), fill=(230, 210, 170, 255), outline=(60, 30, 20, 255), width=3)
    d.rectangle((0, jy - 110, W, jy + 40), fill=ASPAL + (255,))
    for i in range(8):
        x0 = (i * 160 - c.t * 120) % (W + 160) - 80
        d.rectangle((x0, jy - 40, x0 + 80, jy - 30), fill=(250, 245, 230, 255))
    # mobil melaju
    mx = lerp(-150, 1250, (c.t / c.d * 1.1) % 1)
    mobil_samping(d, mx, jy - 30, 1.0, (60, 110, 200))
    # 1) orang nyeberang (siluet sederhana)
    a1 = c.p(0.08, 0.16)
    if a1 > 0:
        ox = lerp(1000, 760, c.p(0.08, 0.4))
        a = int(255 * a1)
        d.ellipse((ox - 18, jy - 190, ox + 18, jy - 154), fill=(40, 35, 35, a))
        d.rounded_rectangle((ox - 20, jy - 152, ox + 20, jy - 80), 10, fill=(40, 35, 35, a))
        step = math.sin(c.t * 9) * 14
        d.line((ox, jy - 82, ox - 12 + step, jy - 30), fill=(40, 35, 35, a), width=12)
        d.line((ox, jy - 82, ox + 12 - step, jy - 30), fill=(40, 35, 35, a), width=12)
    # 2) batu melayang
    a2 = c.p(0.35, 0.42)
    if a2 > 0:
        for i in range(4):
            f = (c.t * 0.9 + i * 0.25) % 1
            bx = lerp(80 + i * 40, 520 + i * 60, f)
            by = 820 - math.sin(f * math.pi) * 260
            d.ellipse((bx - 16, by - 12, bx + 16, by + 12), fill=(120, 115, 110, int(255 * a2)),
                      outline=(40, 40, 40, int(255 * a2)), width=3)
    # 3) bambu melintang
    a3 = c.p(0.62, 0.7)
    if a3 > 0:
        a = int(255 * a3)
        x0, x1 = 300, 820
        y0, y1 = jy - 20, jy - 90
        d.line((x0, y0, x1, y1), fill=(170, 160, 60, a), width=26)
        for k in range(1, 8):
            f = k / 8
            xx, yy = lerp(x0, x1, f), lerp(y0, y1, f)
            d.line((xx - 4, yy - 14, xx + 4, yy + 14), fill=(110, 100, 30, a), width=6)
    se.kartu(img, 540, 450, "Nyeberang tiba-tiba", "", (120, 90, 50), alpha=c.p(0.08, 0.15), tiang=False)
    se.kartu(img, 540, 560, "Lempar batu", "", (120, 90, 50), alpha=c.p(0.35, 0.42), tiang=False)
    se.kartu(img, 540, 1250, "Bambu di tengah jalan", "", MERAH, alpha=c.p(0.62, 0.7), tiang=False,
             skala=back_out((c.t / c.d - 0.62) / 0.1))
    hdr(img, "Warga belum terbiasa")
    return img


def a_tarif(c):
    k = c.p(0.2, 0.55)
    angka = f"Rp {int(round(13 * k))}/km" if c.t / c.d > 0.2 else "Rp …"
    img = gerbang(c.t, gelap=0.55, buka=c.p(0.75, 0.9), angka=angka)
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 450), "Tarif 1978?", 84, PUTIH, alpha=c.p(0.0, 0.08))
    a = c.p(0.2, 0.28)
    if a > 0:
        lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lap)
        dl.rounded_rectangle((150, 940, 930, 1170), 30, fill=(12, 12, 14, 240), outline=(255, 190, 40, 255), width=8)
        se.tempel(img, lap, a)
        d = ImageDraw.Draw(img, "RGBA")
        sk = back_out((c.t / c.d - 0.2) / 0.12)
        se.teks(d, (540, 1050), f"Rp {int(round(13 * k))} / km", int(130 * sk) + 1, (255, 200, 40), nama_font="caption",
                alpha=a)
        se.teks(d, (540, 1135), "mobil sedan", 34, (230, 220, 200), nama_font="ui", alpha=a)
    se.kartu(img, 540, 1260, "Truk: Rp 20 / km", "", ABU, alpha=c.p(0.62, 0.7), tiang=False,
             skala=back_out((c.t / c.d - 0.62) / 0.1))
    hdr(img, "Tarif pertama")
    return img


def a_sekarang(c):
    kamera = Kamera(*cam(-6.0, 108.7, 1.2, NUSA))
    img, d = peta(kamera, NUSA)
    k = c.p(0.05, 0.75)
    for rute, mulai in ((TRANS_JAWA, 0.0), (CIPULARANG, 0.3), (TRANS_SUMATRA, 0.15)):
        kk = clamp((k - mulai) / (1 - mulai))
        jalan(d, kamera, rute, kk, p=NUSA, tebal=16, warna=(200, 40, 30), garis=False)
    x, y = layar(kamera, (-6.4, 106.86), NUSA)
    d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=(255, 210, 60, 255), outline=(20, 15, 10, 255), width=4)
    se.kartu(img, x - 30, y + 150, "1978: Jagorawi", "", HIJAU_TOL, alpha=c.p(0.0, 0.08), tiang=False)
    for nm, ll in (("SUMATRA", (-3.4, 105.0)), ("JAWA", (-7.35, 110.3)), ("KALIMANTAN", (-1.0, 112.0))):
        xx, yy = layar(kamera, ll, NUSA)
        label(d, (xx, yy), nm, 40, TINTA, c.p(0.0, 0.1))
    km = int(3100 * c.p(0.05, 0.75))
    besar(d, (540, 520), f"{km:,}".replace(",", ".") + ("+ km" if km >= 3100 else " km"), 110, KUNING,
          alpha=c.p(0.02, 0.1))
    se.teks(d, (540, 620), "jalan tol beroperasi (2026)", 40, PUTIH, nama_font="caption", stroke=5,
            stroke_warna=(25, 15, 5), alpha=c.p(0.05, 0.12))
    pita(img, 1250, "Berawal dari ide yang ditolak", alpha=c.p(0.62, 0.7), uk=46)
    hdr(img, "Sekarang")
    return img


_MASKOT = None


def maskot():
    global _MASKOT
    if _MASKOT is None and MASKOT.exists():
        m = Image.open(MASKOT).convert("RGBA").crop((140, 90, 940, 870))
        _MASKOT = m.resize((380, int(380 * m.height / m.width)), Image.LANCZOS)
    return _MASKOT


def a_penutup(c):
    img = gerbang(c.t, gelap=0.9, buka=1.0)
    d = ImageDraw.Draw(img, "RGBA")
    a = c.p(0.02, 0.1) * (1 - c.p(0.5, 0.57))
    if a > 0:
        se.panel(img, (90, 470, 990, 960), alpha=a)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 610), "Ide yang ditolak hari ini", 48, TINTA, nama_font="judul", alpha=a)
        se.teks(d, (540, 690), "bisa jadi jalan buat besok", 44, (90, 70, 50), alpha=a)
        d.line((200, 860, 880, 860), fill=(55, 55, 62, int(255 * a)), width=40)
        se.garis_putus(d, [(220, 860), (860, 860)], 1.0, (250, 245, 230), tebal=6, putus=30, celah=20, alpha=a,
                       panah=False)
        mobil_samping(d, lerp(260, 820, c.p(0.05, 0.5)), 850, 0.8, (60, 110, 200), a)
    b = c.p(0.55, 0.63)
    if b > 0:
        m = maskot()
        if m is not None:
            loncat = abs(math.sin(c.t * 5)) * 18
            se.tempel(img, m, b, (540 - m.width // 2, int(560 - loncat)))
        lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lap)
        sk = back_out((c.t / c.d - 0.55) / 0.1)
        w2 = 380 * sk
        dl.rounded_rectangle((540 - w2, 960, 540 + w2, 1090), 40, fill=(200, 52, 44, 245))
        dl.text((540, 1025), "NGOMONGIN SEJARAH", font=se.font("caption", int(56 * sk) + 1), fill=PUTIH, anchor="mm")
        dl.text((540, 1160), "Follow buat cerita berikutnya", font=se.font("ui", 42), fill=PUTIH, anchor="mm",
                stroke_width=4, stroke_fill=(0, 0, 0))
        se.tempel(img, lap, b)
    return img


ADEGAN = [
    Adegan("hook", "Jalan tol pernah ditolak mentah-mentah. Lagi rame soal Tol Jagorawi? Ini tol pertama di Indonesia. "
                   "Dan tarif pertamanya, bakal bikin kamu kaget.", a_hook, transisi=False),
    Adegan("sudiro", "Tahun sembilan belas lima puluh lima, kas kota Jakarta lagi tipis. Wali Kota Sudiro punya ide: "
                     "bikin jalan berbayar. Mau lewat, ya bayar.", a_sudiro),
    Adegan("ditolak", "Tapi dewan kota menolak. Katanya memberatkan warga, bisa bikin macet, dan mirip pungutan zaman "
                      "kolonial.", a_ditolak),
    Adegan("macet", "Awal tahun tujuh puluhan, Jakarta makin padat. Jalan Jakarta ke Bogor macet parah, apalagi ditambah "
                    "truk-truk semen dari pabrik di Cibinong.", a_macet),
    Adegan("sutami", "Menteri Pekerjaan Umum, Sutami, mengangkat lagi ide lama itu. Bikin jalan bebas hambatan, terus "
                     "tarik tarif buat biaya perawatannya. Tapi bagian paling serunya, baru mulai.", a_sutami),
    Adegan("bangun", "Tahun sembilan belas tujuh puluh tiga, proyeknya dimulai. Kontraktornya Hyundai dari Korea "
                     "Selatan, dan sebagian dananya pinjaman dari Amerika.", a_bangun),
    Adegan("resmi", "Sembilan Maret sembilan belas tujuh puluh delapan, Presiden Soeharto meresmikannya. Namanya "
                    "singkatan: Jakarta, Bogor, Ciawi. Jagorawi. Dan buat ngurusnya, lahirlah Jasa Marga.", a_resmi),
    Adegan("warga", "Tapi warga sekitar belum terbiasa. Tercatat ada yang nyeberang tiba-tiba, melempar batu, sampai "
                    "malangin bambu di tengah jalan.", a_warga),
    Adegan("tarif", "Terus, tarifnya berapa? Cuma tiga belas rupiah per kilometer buat sedan. Truk, dua puluh rupiah.",
           a_tarif),
    Adegan("sekarang", "Sekarang, jalan tol kita udah lebih dari tiga ribu kilometer. Semuanya berawal dari ide yang "
                       "dulu ditolak.", a_sekarang),
    Adegan("penutup", "Jadi, ide yang ditolak hari ini, bisa jadi jalan buat besok. Follow Ngomongin Sejarah buat cerita "
                      "berikutnya!", a_penutup),
]
