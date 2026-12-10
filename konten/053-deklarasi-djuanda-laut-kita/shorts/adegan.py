"""Shorts ±88 detik: Dulu Laut Jawa bukan milik kita. Deklarasi Djuanda 13 Desember 1957 & lahirnya
konsep negara kepulauan, sampai diakui hukum laut PBB (UNCLOS) 1982.

Hook: Laut Jawa bukan milik kita → tren: Hari Nusantara 13 Desember 2026 → open loop: gimana caranya laut
ini jadi punya kita? → TZMKO 1939: laut teritorial 3 mil, sisanya laut bebas → peta "bolong" → kapal Belanda
mondar-mandir 1950-an → re-hook: Mochtar Kusumaatmadja, ide yang bikin dunia geger → garis pangkal lurus
→ 13 Des 1957 Djuanda umumkan, 3 → 12 mil → diprotes AS, Inggris, Australia, Belanda → payoff (± 80%):
25 tahun diplomasi, UNCLOS 1982 mengakui negara kepulauan, wilayah ± 2,5 kali lipat → penutup.

Waktu animasi di dalam adegan pakai fraksi durasi: ctx.p(0.2, 0.5).
"""

import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw

import peta_data as pd
import shorts_engine as se
from shorts_engine import MERAH, PUTIH, TINTA, W, H, Adegan, Kamera, Peta, back_out, clamp, ease, lerp

NAMA_FILE = "deklarasi-djuanda-laut-kita-shorts"
SUARA = "id-ID-ArdiNeural"
KECEPATAN = "+15%"
NADA = "-2Hz"
JUDUL = "DEKLARASI DJUANDA"

MASKOT = Path(__file__).resolve().parents[3] / "branding" / "maskot.png"
KREM_LABEL = (240, 225, 190)
KUNING = (255, 210, 60)
MERAH_TUA = (150, 30, 25)
BIRU_TUA = (25, 45, 95)
BIRU_KITA = (40, 170, 210)
MERAH_LAUT = (215, 45, 40)
ABU_KAPAL = (70, 78, 88)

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

HALMAHERA = [(2.2, 127.9), (1.0, 128.7), (0.3, 128.0), (-0.8, 128.3), (0.5, 127.6), (1.4, 127.5)]
SERAM = [(-2.8, 128.0), (-2.9, 130.8), (-3.6, 130.5), (-3.4, 128.2)]
BURU = [(-3.1, 126.0), (-3.2, 127.2), (-3.8, 126.8), (-3.7, 126.0)]
SUMBA = [(-9.4, 119.0), (-9.7, 120.8), (-10.3, 120.6), (-9.8, 119.1)]
BANGKA = [(-1.6, 105.2), (-1.9, 106.2), (-3.0, 106.6), (-2.4, 105.6)]
BELITUNG = [(-2.6, 107.6), (-2.7, 108.3), (-3.2, 108.2), (-3.1, 107.6)]
NATUNA = [(4.2, 107.9), (3.8, 108.4), (3.5, 108.0)]
PNG = [(-1.0, 140.0), (-2.6, 141.0), (-3.2, 143.0), (-4.2, 145.0), (-5.5, 146.5), (-6.8, 147.8), (-8.0, 148.0),
       (-9.0, 149.0), (-10.5, 150.5), (-9.5, 147.5), (-8.0, 146.0), (-7.6, 144.0), (-9.1, 143.2), (-9.1, 141.0),
       (-8.5, 137.0)]
EKSTRA = [HALMAHERA, SERAM, BURU, SUMBA, BANGKA, BELITUNG, NATUNA, PNG]
PULAU_ID = pd.INDONESIA + [HALMAHERA, SERAM, BURU, SUMBA, BANGKA, BELITUNG, NATUNA]

# garis pangkal lurus (disederhanakan, ilustratif) menghubungkan pulau-pulau terluar
GARIS_PANGKAL = [(5.9, 95.1), (2.6, 95.8), (0.9, 97.1), (-1.6, 98.8), (-3.3, 100.3), (-5.5, 102.3), (-7.1, 105.1),
                 (-8.5, 110.0), (-8.9, 113.0), (-9.1, 116.0), (-10.5, 120.4), (-11.1, 122.9), (-9.6, 124.9),
                 (-8.4, 127.3), (-8.4, 131.1), (-7.0, 134.9), (-8.6, 137.6), (-9.2, 141.0), (-2.6, 141.0),
                 (-1.2, 137.6), (-0.6, 136.0), (0.4, 130.8), (2.6, 128.7), (4.4, 127.1), (5.6, 126.6),
                 (4.2, 124.2), (4.3, 118.0), (1.4, 115.0), (1.0, 112.0), (1.7, 110.5), (2.1, 109.6),
                 (4.9, 108.1), (3.4, 105.6), (1.2, 104.4), (2.4, 101.4), (4.3, 98.6), (5.6, 97.2)]


def _mask_laut(peta):
    w, h = peta.lebar, peta.tinggi
    m = Image.new("L", (w, h), 255)
    md = ImageDraw.Draw(m)
    for poli in peta.darat:
        md.polygon(se.halus([peta.px(a, b) for a, b in poli]), fill=0)
    return m


print("  menyiapkan peta Nusantara (lebar)...")
NUSA = Peta(88, 150, -50, 40, 36, [], [(-2, 114, 2.0), (0, 101, 1.5), (-2, 121, 1.5), (-4, 138, 2.0), (-7.4, 110.4, 0.8)],
            seed=81, darat=pd.SEMUA + EKSTRA)
NUSA.mask = _mask_laut(NUSA)

print("  menyiapkan peta Laut Jawa...")
LJ = Peta(98, 124, -18, 12, 110, [], [(-2, 114, 1.5), (0, 101, 1.2), (-2, 121, 1.2), (-7.4, 110.4, 0.5),
                                       (-7.0, 107.6, 0.35), (-7.9, 112.9, 0.35)],
          seed=82, darat=pd.SEMUA + EKSTRA)
LJ.mask = _mask_laut(LJ)


def cam(peta, lat, lon, zoom):
    x, y = peta.px(lat, lon)
    return (x, y, zoom)


def layar(peta, kamera, ll):
    return kamera.layar(*peta.px(*ll))


def peta(p, kamera):
    img = se.render_peta(p, kamera)
    return img, ImageDraw.Draw(img, "RGBA")


def laut_layar(p, kamera):
    vw, vh = W / kamera.zoom, H / kamera.zoom
    x0, y0 = kamera.x - vw / 2, kamera.y - vh / 2
    return p.mask.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + vw, y0 + vh))


def warnai_laut(img, p, kamera, warna, alpha, poligon=GARIS_PANGKAL):
    """Warnai laut (hanya laut) di dalam poligon. Panggil setelah peta() supaya kamera sudah dijepit."""
    if alpha <= 0.01:
        return
    m = laut_layar(p, kamera)
    if poligon:
        pm = Image.new("L", (W, H), 0)
        ImageDraw.Draw(pm).polygon([layar(p, kamera, ll) for ll in poligon], fill=255)
        m = ImageChops.multiply(m, pm)
    m = m.point(lambda v: int(v * alpha))
    lap = Image.new("RGBA", (W, H), tuple(warna) + (0,))
    lap.putalpha(m)
    img.alpha_composite(lap)


def pita_3mil(img, p, kamera, alpha=1.0, tebal=10, warna=(255, 228, 110)):
    """Pita tipis di sekeliling tiap pulau (dibesar-besarkan, tidak sesuai skala)."""
    if alpha <= 0.01:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lap)
    for poli in PULAU_ID:
        pts = se.halus([layar(p, kamera, ll) for ll in poli])
        dl.line(pts + [pts[0]], fill=tuple(warna) + (255,), width=tebal, joint="curve")
    se.tempel(img, lap, alpha)


def garis_pangkal(d, p, kamera, progres, warna=(255, 240, 150), tebal=6, alpha=1.0):
    pts = [layar(p, kamera, ll) for ll in GARIS_PANGKAL]
    pts.append(pts[0])
    return se.garis_putus(d, pts, progres, warna, tebal=tebal, putus=16, celah=10, alpha=alpha, panah=False)


def label(d, xy, isi, uk=40, warna=TINTA, alpha=1.0, font="tangan"):
    se.teks(d, xy, isi, uk, warna, nama_font=font, stroke=5, stroke_warna=KREM_LABEL, alpha=alpha)


def hdr(img, sub="13 Desember 1957", alpha=1.0):
    se.header(img, JUDUL, sub, alpha)


def besar(d, xy, isi, uk, warna=PUTIH, alpha=1.0, stroke=9, sw=(25, 15, 5)):
    se.teks(d, xy, isi, uk, warna, nama_font="caption", stroke=stroke, stroke_warna=sw, alpha=alpha)


def skl(c, mulai, lama=0.1):
    return back_out((c.t / c.d - mulai) / lama)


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


def overlay_gelap(img, a, y0=0, y1=H, warna=(10, 8, 12)):
    if a <= 0.01:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lap).rectangle((0, y0, W, y1), fill=tuple(warna) + (int(255 * clamp(a)),))
    img.alpha_composite(lap)


def gradasi_atas(img, a, y1=900):
    """Gelap di bagian atas, memudar ke bawah (biar teks besar terbaca di atas peta)."""
    if a <= 0.01:
        return
    g = np.clip(1 - np.linspace(0, 1, y1, dtype=np.float32) ** 1.5, 0, 1) * 210 * a
    lap = np.zeros((H, W, 4), np.uint8)
    lap[:y1, :, 3] = g[:, None].astype(np.uint8)
    img.alpha_composite(Image.fromarray(lap, "RGBA"))


def _langit(atas, bawah):
    g = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    arr = (np.array(atas, np.float32) * (1 - g) + np.array(bawah, np.float32) * g).repeat(W, axis=1)
    return Image.fromarray(arr.astype(np.uint8), "RGB").convert("RGBA")


def kapal(d, x, y, s=1.0, alpha=1.0, warna=ABU_KAPAL, belanda=False, t=0.0):
    """Siluet kapal perang menghadap kanan, dengan buih di haluan."""
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    c = tuple(warna) + (a,)
    gelap = tuple(int(v * 0.6) for v in warna) + (a,)
    y = y + math.sin(t * 2.4 + x * 0.01) * 3 * s
    for i in range(3):
        rr = (30 + i * 26) * s
        d.arc(_kotak((x - 210 * s - rr * 2, y + 4 * s, x - 210 * s, y + 26 * s)), 90, 270,
              fill=(235, 240, 245, int(a * (0.6 - i * 0.18))), width=max(2, int(4 * s)))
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
    if belanda:
        px, py = x - 185 * s, y - 20 * s
        d.line((px, py, px, py - 110 * s), fill=gelap, width=max(2, int(5 * s)))
        kib = math.sin(t * 5) * 4 * s
        for i, wr in enumerate(((174, 28, 40), (255, 255, 255), (33, 70, 139))):
            y0 = py - 110 * s + i * 16 * s
            d.polygon([(px, y0), (px - 70 * s, y0 + kib), (px - 70 * s, y0 + 16 * s + kib), (px, y0 + 16 * s)],
                      fill=wr + (a,))


def kalender(img, cx, cy, tgl, bulan, tahun, alpha=1.0, skala=1.0, warna=(200, 40, 35)):
    if alpha <= 0.01 or skala <= 0.01:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lap)
    w2, h2 = 190 * skala, 150 * skala
    dl.rounded_rectangle((cx - w2 + 8, cy - h2 + 12, cx + w2 + 8, cy + h2 + 12), int(26 * skala), fill=(0, 0, 0, 110))
    dl.rounded_rectangle((cx - w2, cy - h2, cx + w2, cy + h2), int(26 * skala), fill=(250, 244, 228, 255),
                         outline=(90, 60, 40, 255), width=max(2, int(5 * skala)))
    dl.rounded_rectangle((cx - w2, cy - h2, cx + w2, cy - h2 + 80 * skala), int(26 * skala), fill=warna + (255,))
    dl.rectangle((cx - w2, cy - h2 + 50 * skala, cx + w2, cy - h2 + 80 * skala), fill=warna + (255,))
    dl.text((cx, cy - h2 + 42 * skala), bulan, font=se.font("caption", int(44 * skala) + 1), fill=PUTIH, anchor="mm")
    dl.text((cx, cy + 10 * skala), tgl, font=se.font("caption", int(120 * skala) + 1), fill=TINTA, anchor="mm")
    dl.text((cx, cy + 108 * skala), tahun, font=se.font("judul", int(44 * skala) + 1), fill=(110, 70, 40), anchor="mm")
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
    dl.rounded_rectangle((cx - lw / 2, cy - lh / 2, cx + lw / 2, cy + lh / 2), 18, fill=(250, 240, 225, 200),
                         outline=warna + (255,), width=max(3, int(10 * skala)))
    dl.text((cx, cy), isi, font=f, fill=warna, anchor="mm")
    lap = lap.rotate(sudut, center=(cx, cy), resample=Image.BICUBIC)
    se.tempel(img, lap, alpha)


def label_lj(d, kamera, alpha=1.0, laut=True):
    for nama, ll in (("JAWA", (-7.35, 110.2)), ("KALIMANTAN", (-0.8, 113.5)), ("SUMATRA", (-2.2, 102.6)),
                     ("SULAWESI", (-2.6, 120.6))):
        x, y = layar(LJ, kamera, ll)
        label(d, (x, y), nama, 42, TINTA, alpha)
    if laut:
        x, y = layar(LJ, kamera, (-4.9, 110.6))
        se.teks(d, (x, y), "Laut Jawa", 40, (225, 235, 245), nama_font="tangan", alpha=alpha * 0.9)


# ------------------------------------------------------------------ adegan


RUTE_JAWA = [(-4.6, 103.5), (-5.0, 108.0), (-5.3, 113.0), (-6.0, 118.5)]
RUTE_MAKASSAR = [(2.0, 118.9), (-1.5, 118.3), (-4.5, 117.0), (-8.3, 115.8)]


def a_hook(c):
    kamera = se.kamera_antara(cam(LJ, -4.5, 110.2, 0.80), cam(LJ, -4.6, 111.4, 0.84), c.p(0.0, 1.0))
    img, d = peta(LJ, kamera)
    denyut = 0.38 + 0.1 * math.sin(c.t * 4)
    warnai_laut(img, LJ, kamera, MERAH_LAUT, denyut, poligon=None)
    d = ImageDraw.Draw(img, "RGBA")
    a_teks = 1 - c.p(0.30, 0.34)
    a_tanya = c.p(0.70, 0.74)
    label_lj(d, kamera, 0.85 * (1 - a_teks) * (1 - a_tanya), laut=False)
    x, y = layar(LJ, kamera, (-4.9, 110.6))
    se.teks(d, (x, y + 60), "Laut Jawa", 44, (235, 240, 250), nama_font="tangan", stroke=4, stroke_warna=(60, 10, 10),
            alpha=1 - a_teks)
    # kapal-kapal asing lewat seenaknya
    for i, (lat, v, off) in enumerate(((-5.0, 0.55, 0.0), (-5.75, 0.45, 0.45), (-4.4, 0.38, 0.75))):
        lon = 104.5 + ((off + c.t * v / 10) % 1) * 13
        x, y = layar(LJ, kamera, (lat, lon))
        kapal(d, x, y, 0.46 + 0.05 * i, 1.0, t=c.t)
    gradasi_atas(img, max(a_teks, 0.55, c.p(0.70, 0.74)), 960)
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 470), "LAUT JAWA", 136, PUTIH, alpha=a_teks, stroke=11)
    besar(d, (540, 615), "BUKAN", 136, KUNING, alpha=a_teks, stroke=11)
    besar(d, (540, 760), "MILIK KITA", 136, KUNING, alpha=a_teks, stroke=11)
    # nempel tren
    a = c.p(0.35, 0.39) * (1 - c.p(0.66, 0.69))
    if a > 0:
        kalender(img, 540, 560, "13", "DESEMBER", "Hari Nusantara", a, skl(c, 0.35))
    a3 = c.p(0.70, 0.74)
    if a3 > 0:
        s3 = skl(c, 0.70)
        besar(d, (540, 500), "GIMANA CARANYA", int(84 * s3) + 1, PUTIH, alpha=a3, stroke=9)
        besar(d, (540, 610), "LAUT INI JADI", int(84 * s3) + 1, PUTIH, alpha=a3, stroke=9)
        besar(d, (540, 730), "PUNYA KITA?", int(118 * s3) + 1, KUNING, alpha=a3, stroke=10)
    hdr(img, "Lagi rame: Hari Nusantara", alpha=c.p(0.86, 0.95))
    return img


def kamera_lebar():
    return Kamera(*cam(NUSA, -2.5, 118.0, 0.61))


def label_nusa(d, kamera, alpha=1.0):
    for nama, ll, uk in (("SUMATRA", (-0.3, 101.4), 26), ("JAWA", (-7.4, 110.0), 26), ("KALIMANTAN", (0.2, 113.8), 26),
                         ("SULAWESI", (-2.0, 120.8), 24), ("PAPUA", (-4.3, 138.5), 26)):
        x, y = layar(NUSA, kamera, ll)
        label(d, (x, y), nama, uk, TINTA, alpha)


def a_tzmko(c):
    kamera = kamera_lebar()
    img, d = peta(NUSA, kamera)
    warnai_laut(img, NUSA, kamera, MERAH_LAUT, 0.5 * c.p(0.55, 0.7))
    pita_3mil(img, NUSA, kamera, c.p(0.3, 0.42), tebal=7)
    d = ImageDraw.Draw(img, "RGBA")
    label_nusa(d, kamera)
    se.kartu(img, 540, 520, "TZMKO 1939", "aturan laut warisan Belanda", (120, 80, 45), alpha=c.p(0.02, 0.1),
             tiang=False, skala=skl(c, 0.02))
    a = c.p(0.3, 0.4)
    besar(d, (430, 1270), "3 MIL", int(110 * skl(c, 0.3)) + 1, KUNING, alpha=a, stroke=9)
    se.teks(d, (770, 1270), "≈ 5,5 km", 56, PUTIH, nama_font="caption", stroke=6, stroke_warna=(25, 15, 5), alpha=c.p(0.45, 0.52))
    se.teks(d, (540, 1350), "dari pantai tiap pulau (ilustrasi, bukan skala)", 28, (240, 225, 190), nama_font="ui",
            stroke=3, stroke_warna=(25, 15, 5), alpha=a)
    b = c.p(0.66, 0.74)
    for ll in ((-5.0, 111.0), (-5.6, 127.0), (-1.5, 104.5)):
        x, y = layar(NUSA, kamera, ll)
        se.teks(d, (x, y), "laut bebas", 30, PUTIH, nama_font="caption", stroke=5, stroke_warna=(120, 15, 10), alpha=b)
    cap(img, 540, 680, "LAUT BEBAS", c.p(0.72, 0.78), skl(c, 0.72), sudut=-8, uk=80)
    hdr(img, "Sebelum 1957")
    return img


def a_bolong(c):
    kamera = se.kamera_antara(cam(LJ, -4.2, 109.0, 0.68), cam(LJ, -3.4, 114.0, 0.68), ease(c.p(0.0, 0.9)))
    img, d = peta(LJ, kamera)
    warnai_laut(img, LJ, kamera, MERAH_LAUT, 0.42, poligon=None)
    pita_3mil(img, LJ, kamera, 0.9, tebal=12)
    d = ImageDraw.Draw(img, "RGBA")
    label_lj(d, kamera)
    for i, rute in enumerate((RUTE_JAWA, RUTE_MAKASSAR)):
        pts = [layar(LJ, kamera, ll) for ll in rute]
        k = c.p(0.15 + i * 0.25, 0.6 + i * 0.25)
        se.garis_putus(d, pts, k, (255, 235, 200), tebal=6, putus=16, celah=12)
        if k > 0.02:
            (x, y), _ = se.titik_di_jalur(pts, k)
            kapal(d, x, y - 10, 0.26, 1.0, t=c.t)
    se.kartu(img, 540, 490, "Laut di antara pulau", "= laut internasional", MERAH, alpha=c.p(0.02, 0.1), tiang=False,
             skala=skl(c, 0.02))
    pita_teks(img, 1290, "Kapal negara mana aja boleh lewat", alpha=c.p(0.55, 0.62), uk=46)
    hdr(img, "Sebelum 1957")
    return img


def a_gelisah(c):
    kamera = se.kamera_antara(cam(LJ, -5.2, 109.5, 0.92), cam(LJ, -5.2, 111.0, 0.96), c.p(0.0, 1.0))
    img, d = peta(LJ, kamera)
    warnai_laut(img, LJ, kamera, MERAH_LAUT, 0.3, poligon=None)
    se.tint(img, (10, 8, 20), 0.25)
    d = ImageDraw.Draw(img, "RGBA")
    label_lj(d, kamera, 0.8, laut=False)
    for i, (lat, v, off) in enumerate(((-4.9, 0.5, 0.1), (-5.6, 0.4, 0.6))):
        lon = 105.5 + ((off + c.t * v / 9) % 1) * 11
        x, y = layar(LJ, kamera, (lat, lon))
        kapal(d, x, y, 0.42, 1.0, belanda=True, t=c.t)
    gradasi_atas(img, 0.6, 820)
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 470), "1950-AN", int(130 * skl(c, 0.0, 0.12)) + 1, KUNING, stroke=10)
    se.kartu(img, 540, 640, "Kapal Belanda bebas mondar-mandir", "di Laut Jawa", (33, 70, 139), alpha=c.p(0.08, 0.16),
             tiang=False, skala=skl(c, 0.08))
    pita_teks(img, 1300, "Bahaya buat keutuhan negara", alpha=c.p(0.6, 0.67), uk=50)
    hdr(img, "Pemerintah gelisah")
    return img


PULAU_SKETSA = [(300, 760, 120, 40, -25), (470, 900, 150, 34, -5), (560, 730, 120, 80, 0), (720, 790, 50, 70, 20),
                (780, 930, 46, 22, 0), (870, 830, 80, 46, 10), (640, 960, 60, 16, 0)]
GARIS_SKETSA = [(170, 660), (420, 950), (700, 1010), (940, 900), (930, 740), (780, 660), (480, 640), (170, 660)]


def a_mochtar(c):
    img = _langit((45, 35, 28), (15, 10, 8))
    se.glow(img, 540, 860, 520, (230, 190, 110), 0.5)
    se.panel(img, (110, 580, 970, 1080), alpha=c.p(0.0, 0.06))
    d = ImageDraw.Draw(img, "RGBA")
    # sketsa pulau di kertas
    k_pulau = c.p(0.05, 0.25)
    for i, (x, y, rx, ry, rot) in enumerate(PULAU_SKETSA):
        a = clamp(k_pulau * len(PULAU_SKETSA) - i)
        if a <= 0:
            continue
        lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lap)
        dl.ellipse((x - rx, y - ry, x + rx, y + ry), fill=(214, 188, 138, 255), outline=(43, 30, 18, 255), width=4)
        lap = lap.rotate(rot, center=(x, y), resample=Image.BICUBIC)
        se.tempel(img, lap, a)
    d = ImageDraw.Draw(img, "RGBA")
    k = c.p(0.3, 0.75)
    ujung = se.garis_putus(d, GARIS_SKETSA, k, (170, 30, 20), tebal=6, putus=14, celah=10, panah=False)
    if ujung and k < 0.999:
        x, y = ujung
        d.line((x, y, x + 60, y - 90), fill=(40, 30, 20, 255), width=10)
        d.polygon([(x, y), (x + 4, y - 16), (x + 12, y - 12)], fill=(40, 30, 20, 255))
    se.kartu(img, 540, 470, "Mochtar Kusumaatmadja", "ahli hukum muda · lulusan Yale", (25, 85, 40),
             alpha=c.p(0.02, 0.1), tiang=False, skala=skl(c, 0.02))
    a = c.p(0.66, 0.72)
    if a > 0:
        overlay_gelap(img, a * 0.55)
        d = ImageDraw.Draw(img, "RGBA")
        s = skl(c, 0.66)
        besar(d, (540, 1180), "IDE YANG BIKIN", int(84 * s) + 1, PUTIH, alpha=a)
        besar(d, (540, 1290), "DUNIA GEGER", int(110 * s) + 1, KUNING, alpha=a, stroke=10)
    hdr(img, "Nah, ini bagian serunya")
    return img


def a_garis(c):
    kamera = kamera_lebar()
    img, d = peta(NUSA, kamera)
    k_biru = c.p(0.55, 0.72)
    warnai_laut(img, NUSA, kamera, MERAH_LAUT, 0.45 * (1 - k_biru))
    warnai_laut(img, NUSA, kamera, BIRU_KITA, 0.55 * k_biru)
    d = ImageDraw.Draw(img, "RGBA")
    label_nusa(d, kamera)
    k = c.p(0.06, 0.52)
    ujung = garis_pangkal(d, NUSA, kamera, k, tebal=6)
    for ll in GARIS_PANGKAL[::3]:
        x, y = layar(NUSA, kamera, ll)
        a = 1.0 if k > 0.02 else 0
        d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(255, 240, 150, int(255 * a * c.p(0.04, 0.1))))
    if ujung and k < 0.999:
        se.glow(img, ujung[0], ujung[1], 40, (255, 240, 150), 1.5)
    se.kartu(img, 540, 520, "Tarik garis lurus", "dari pulau-pulau paling luar", (200, 150, 30), alpha=c.p(0.0, 0.08),
             tiang=False, skala=skl(c, 0.0))
    a = c.p(0.6, 0.68)
    se.kartu(img, 540, 1270, "Laut di dalam garis = wilayah kita", "satu kesatuan, nggak bolong lagi", (25, 110, 150),
             alpha=a, tiang=False, skala=skl(c, 0.6))
    x, y = layar(NUSA, kamera, (-5.2, 113.0))
    se.teks(d, (x, y + 4), "perairan Indonesia", 28, PUTIH, nama_font="caption", stroke=5, stroke_warna=BIRU_TUA,
            alpha=c.p(0.7, 0.78))
    hdr(img, "Konsep negara kepulauan")
    return img


def a_deklarasi(c):
    kamera = kamera_lebar()
    img, d = peta(NUSA, kamera)
    warnai_laut(img, NUSA, kamera, BIRU_KITA, 0.55)
    d = ImageDraw.Draw(img, "RGBA")
    k12 = c.p(0.58, 0.75)
    if k12 > 0:
        pts = [layar(NUSA, kamera, ll) for ll in GARIS_PANGKAL]
        lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lap).line(pts + [pts[0]], fill=(120, 220, 255, 150), width=int(6 + 22 * k12), joint="curve")
        img.alpha_composite(lap)
        d = ImageDraw.Draw(img, "RGBA")
    garis_pangkal(d, NUSA, kamera, 1.0, tebal=5)
    label_nusa(d, kamera, 0.8)
    a = c.p(0.0, 0.08) * (1 - c.p(0.5, 0.55))
    kalender(img, 540, 560, "13", "DESEMBER", "1957", a, skl(c, 0.0))
    se.kartu(img, 540, 1270, "Djuanda Kartawidjaja", "Perdana Menteri RI", (200, 52, 44), alpha=c.p(0.18, 0.26),
             tiang=False, skala=skl(c, 0.18))
    b = c.p(0.56, 0.62)
    if b > 0:
        s = skl(c, 0.56)
        se.teks(d, (540, 470), "laut teritorial", 46, PUTIH, nama_font="caption", stroke=6, stroke_warna=(25, 15, 5), alpha=b)
        besar(d, (360, 600), "3 MIL", int(100 * s) + 1, (230, 230, 230), alpha=b)
        besar(d, (560, 600), "→", int(100 * s) + 1, PUTIH, alpha=b)
        besar(d, (780, 600), "12 MIL", int(110 * s) + 1, KUNING, alpha=c.p(0.66, 0.72), stroke=10)
    hdr(img, "Diumumkan ke dunia")
    return img


PROTES = [("AMERIKA", (850, 470), (700, 820)), ("INGGRIS", (230, 470), (380, 820)),
          ("BELANDA", (200, 640), (330, 880)), ("AUSTRALIA", (540, 1290), (600, 1120))]


def a_protes(c):
    kamera = kamera_lebar()
    img, d = peta(NUSA, kamera)
    warnai_laut(img, NUSA, kamera, BIRU_KITA, 0.5)
    se.tint(img, (40, 10, 5), 0.25 * c.p(0.0, 0.2))
    d = ImageDraw.Draw(img, "RGBA")
    garis_pangkal(d, NUSA, kamera, 1.0, tebal=5)
    for i, (nama, asal, tuju) in enumerate(PROTES):
        m = 0.06 + i * 0.13
        a = c.p(m, m + 0.06)
        se.garis_putus(d, [asal, tuju], c.p(m + 0.03, m + 0.15), (230, 60, 40), tebal=8, putus=20, celah=10)
    for i, (nama, asal, tuju) in enumerate(PROTES):
        m = 0.06 + i * 0.13
        se.kartu(img, asal[0], asal[1], nama, "menolak", MERAH, alpha=c.p(m, m + 0.06), tiang=False, skala=skl(c, m))
    cap(img, 540, 960, "DITOLAK!", c.p(0.62, 0.68), skl(c, 0.62), sudut=-10, uk=110)
    pita_teks(img, 1150, "Dianggap nyerobot laut internasional", alpha=c.p(0.75, 0.8), uk=44, tinggi=96)
    hdr(img, "Dunia langsung protes")
    return img


def a_unclos(c):
    img = _langit((20, 40, 80), (8, 14, 30))
    se.glow(img, 540, 900, 560, (90, 170, 230), 0.45)
    d = ImageDraw.Draw(img, "RGBA")
    tahun = int(round(lerp(1957, 1982, c.p(0.04, 0.22))))
    besar(d, (540, 470), f"1957 → {tahun}", 96, PUTIH, alpha=c.p(0.0, 0.05), stroke=9)
    besar(d, (540, 580), "25 TAHUN DIPLOMASI", 60, KUNING, alpha=c.p(0.12, 0.18), stroke=7)
    se.kartu(img, 540, 720, "UNCLOS 1982", "Hukum Laut PBB mengakui negara kepulauan", (25, 110, 150),
             alpha=c.p(0.28, 0.34), tiang=False, skala=skl(c, 0.28))
    a = c.p(0.5, 0.56)
    if a > 0:
        x0, maks = 140, 800
        se.teks(d, (x0, 875), "Luas wilayah sebelum 1957", 34, PUTIH, nama_font="ui", anchor="lm", alpha=a)
        d.rounded_rectangle((x0, 905, x0 + maks * 0.39 * c.p(0.5, 0.6), 975), 14, fill=(200, 60, 40, int(255 * a)))
        se.teks(d, (x0 + maks * 0.39 + 24, 940), "± 2 juta km²", 40, PUTIH, nama_font="caption", anchor="lm",
                stroke=5, stroke_warna=(10, 10, 20), alpha=a)
        b = c.p(0.6, 0.66)
        se.teks(d, (x0, 1035), "Sesudah diakui", 34, PUTIH, nama_font="ui", anchor="lm", alpha=b)
        d.rounded_rectangle((x0, 1065, x0 + maks * c.p(0.62, 0.78), 1135), 14, fill=(40, 170, 210, int(255 * b)))
        se.teks(d, (x0 + 30, 1100), "± 5,2 juta km²", 40, PUTIH, nama_font="caption", anchor="lm",
                stroke=5, stroke_warna=(10, 30, 60), alpha=c.p(0.72, 0.78))
        cap(img, 780, 1250, "× 2,5", c.p(0.8, 0.85), skl(c, 0.8), sudut=-8, warna=(240, 190, 40), uk=100)
    hdr(img, "Ini jawabannya")
    return img


_MASKOT = None


def maskot():
    global _MASKOT
    if _MASKOT is None and MASKOT.exists():
        m = Image.open(MASKOT).convert("RGBA").crop((140, 90, 940, 870))
        _MASKOT = m.resize((380, int(380 * m.height / m.width)), Image.LANCZOS)
    return _MASKOT


def a_penutup(c):
    kamera = kamera_lebar()
    img, d = peta(NUSA, kamera)
    warnai_laut(img, NUSA, kamera, BIRU_KITA, 0.55)
    d = ImageDraw.Draw(img, "RGBA")
    garis_pangkal(d, NUSA, kamera, 1.0, tebal=5)
    se.tint(img, (8, 6, 4), 0.25 + 0.4 * c.p(0.55, 0.62))
    a = c.p(0.02, 0.1) * (1 - c.p(0.55, 0.6))
    if a > 0:
        se.panel(img, (90, 430, 990, 690), alpha=a)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 510), "Laut bukan pemisah", 54, TINTA, nama_font="judul", alpha=a)
        se.teks(d, (540, 610), "tapi penyambung pulau-pulau kita", 42, (25, 90, 130), alpha=a)
        pita_teks(img, 1270, "Selamat Hari Nusantara!", warna_garis=(25, 90, 130), uk=52, alpha=a)
    b = c.p(0.6, 0.66)
    if b > 0:
        m = maskot()
        if m is not None:
            loncat = abs(math.sin(c.t * 5)) * 18
            se.tempel(img, m, b, (540 - m.width // 2, int(560 - loncat)))
        lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lap)
        sk = back_out((c.t / c.d - 0.6) / 0.1)
        w2 = 380 * sk
        dl.rounded_rectangle((540 - w2, 960, 540 + w2, 1090), 40, fill=(200, 52, 44, 245))
        dl.text((540, 1025), "NGOMONGIN SEJARAH", font=se.font("caption", int(56 * sk) + 1), fill=PUTIH, anchor="mm")
        dl.text((540, 1160), "Follow buat cerita berikutnya", font=se.font("ui", 42), fill=PUTIH, anchor="mm",
                stroke_width=4, stroke_fill=(0, 0, 0))
        se.tempel(img, lap, b)
    return img


ADEGAN = [
    Adegan("hook", "Dulu, Laut Jawa bukan milik kita. Beneran. Kapal perang asing bebas lewat. "
                   "Tiga belas Desember nanti Hari Nusantara, dan asal-usulnya dari sini. "
                   "Gimana caranya laut ini jadi punya kita?", a_hook, transisi=False),
    Adegan("tzmko", "Aturannya warisan Belanda, tahun seribu sembilan ratus tiga puluh sembilan. Laut kita cuma "
                    "tiga mil dari pantai tiap pulau. Sisanya? Laut bebas.", a_tzmko),
    Adegan("bolong", "Jadi, peta kita bolong di tengah. Di antara Jawa dan Kalimantan, "
                     "kapal negara mana aja boleh lewat.", a_bolong),
    Adegan("gelisah", "Tahun lima puluhan, kapal Belanda masih bebas mondar-mandir di sini. "
                      "Pemerintah gelisah. Ini bahaya buat keutuhan negara.", a_gelisah),
    Adegan("mochtar", "Lalu, ahli hukum muda Mochtar Kusumaatmadja diminta nyari jalan keluar. "
                      "Nah, idenya ini yang bikin dunia geger.", a_mochtar),
    Adegan("garis", "Tarik garis lurus dari pulau-pulau terluar. Semua laut di dalamnya jadi satu "
                    "kesatuan wilayah Indonesia. Nggak ada lagi laut bebas di tengah.", a_garis),
    Adegan("deklarasi", "Tiga belas Desember seribu sembilan ratus lima puluh tujuh, Perdana Menteri Djuanda "
                        "mengumumkannya. Laut teritorial pun dilebarkan, dari tiga jadi dua belas mil.",
           a_deklarasi),
    Adegan("protes", "Dunia langsung protes. Amerika, Inggris, Australia, sampai Belanda menolak. Indonesia dianggap "
                     "nyerobot laut internasional.", a_protes, transisi=False),
    Adegan("unclos", "Nah, ini jawabannya. Dua puluh lima tahun Indonesia berjuang lewat diplomasi. Tahun "
                     "seribu sembilan ratus delapan puluh dua, hukum laut PBB akhirnya mengakui negara kepulauan. "
                     "Wilayah kita jadi sekitar dua setengah kali lipat.", a_unclos),
    Adegan("penutup", "Jadi, laut itu bukan pemisah, tapi penyambung. Selamat Hari Nusantara! "
                      "Follow Ngomongin Sejarah buat cerita berikutnya!", a_penutup),
]
