"""Shorts ±88 detik: Kenapa pita merah? — Hari AIDS Sedunia & kasus AIDS pertama di Indonesia.

1981 laporan pertama (MMWR, Los Angeles) → 1983 virus ditemukan Institut Pasteur (Nobel 2008) → 1987 turis Belanda
meninggal di Bali, kasus AIDS pertama yang diakui resmi di Indonesia → mitos (WHO: tidak menular lewat salaman, pelukan,
makanan) → 1987 James Bunn & Thomas Netter (WHO, Jenewa) usul hari khusus → 1 Desember dipilih: sesudah pemilu AS, sebelum
Natal → peringatan pertama 1 Desember 1988 → payoff: 1991 seniman Visual AIDS (New York) terinspirasi pita kuning Perang
Teluk → pita merah, Tony Awards Juni 1991, tidak diberi hak cipta → sekarang ARV.

Tren: Hari AIDS Sedunia, 1 Desember 2026.
Visual: pita merah ilustrasi, peta dunia bergaya perkamen, peta Nusantara, kalender, panggung. Tanpa wajah tokoh.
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

NAMA_FILE = "hari-aids-pita-merah-shorts"
SUARA = "id-ID-ArdiNeural"
KECEPATAN = "+15%"
NADA = "-2Hz"
JUDUL = "PITA MERAH"

MASKOT = Path(__file__).resolve().parents[3] / "branding" / "maskot.png"
KREM = (247, 236, 208)
KREM_LABEL = (240, 225, 190)
BIRU = (30, 80, 150)
HIJAU_TUA = (20, 110, 70)
KUNING = (255, 210, 60)
MERAH_PITA = (205, 25, 35)
MERAH_TUA = (150, 30, 25)
ABU = (70, 70, 80)
COKLAT = (120, 90, 50)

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

# ------------------------------------------------------------------ garis pantai dunia (disederhanakan, ilustratif)

AA = pd.ASIA_AFRIKA
_i_djibouti = AA.index((12, 43.4))
_i_aden = AA.index((12.8, 45))
_i_ujung = AA.index((45, 125))

AFRIKA_BARAT = [(35.8, -5.9), (34.0, -6.8), (31.5, -9.8), (28.0, -13.0), (24.0, -15.9), (21.0, -17.0),
                (15.0, -17.4), (10.0, -14.8), (7.5, -13.0), (5.0, -7.5), (5.0, -4.0), (6.0, 1.0), (6.4, 3.4),
                (4.3, 6.0), (4.0, 9.0), (1.0, 9.5), (-5.0, 12.0), (-17.0, 11.8), (-22.0, 14.4), (-29.0, 16.5),
                (-34.5, 18.5)]
LAUT_MERAH_BARAT = [(15.5, 39.5), (18.0, 38.5), (22.0, 36.8), (26.0, 34.3), (29.9, 32.5)]
LAUT_MERAH_TIMUR = [(28.0, 34.6), (24.0, 37.5), (20.0, 40.0), (16.0, 42.7), (12.7, 43.6)]
EROPA_UTARA = [(75.0, 140.0), (75.0, 31.0), (70.5, 31.0), (71.0, 26.0), (70.0, 19.0), (67.0, 14.0), (64.0, 10.0),
               (62.0, 5.0), (59.0, 5.2), (58.0, 6.5), (58.5, 8.0), (59.0, 10.5), (57.7, 11.8), (56.0, 12.8),
               (55.4, 13.0), (56.2, 14.5), (56.0, 16.0), (58.0, 16.7), (60.0, 18.5), (62.5, 17.5), (65.5, 22.0),
               (64.0, 24.5), (61.0, 21.5), (60.0, 22.5), (60.0, 29.0), (59.4, 28.0), (57.8, 24.3), (56.5, 21.0),
               (54.5, 19.5), (54.0, 14.0), (54.5, 10.0), (57.5, 10.5), (57.0, 8.0),
               (55.0, 8.5), (53.5, 7.0), (53.3, 5.0), (52.0, 4.2), (51.3, 3.3), (51.0, 2.0), (50.0, 1.5),
               (49.6, 0.0), (49.3, -1.3), (48.7, -1.6), (48.6, -4.7), (47.5, -2.5), (46.0, -1.2), (43.5, -1.5),
               (43.4, -8.2), (42.0, -8.9), (38.7, -9.5), (37.0, -9.0), (37.0, -7.4), (36.15, -5.4)]
LAUT_TENGAH_UTARA = [(36.7, -4.4), (36.7, -2.2), (38.5, -0.4), (41.5, 2.2), (43.0, 3.3), (43.3, 5.4), (43.5, 7.0),
                     (44.4, 8.9), (44.0, 10.2), (41.9, 12.3), (40.8, 14.2), (38.9, 16.1), (38.0, 15.7),
                     (38.0, 16.3), (39.0, 17.1), (40.5, 17.0), (40.6, 18.5), (41.9, 16.0), (43.6, 13.5),
                     (45.4, 12.3), (45.7, 13.7), (42.6, 18.0), (40.0, 19.8), (38.3, 21.2), (36.8, 22.5),
                     (38.0, 24.0), (40.6, 22.9), (40.9, 26.0), (38.5, 26.6), (37.0, 27.4), (36.6, 30.5),
                     (36.8, 34.5), (36.5, 36.0), (35.0, 35.9), (33.0, 35.1), (31.5, 34.4), (31.2, 32.3),
                     (31.5, 30.0), (30.9, 28.5), (32.5, 23.0), (30.3, 19.7), (32.4, 15.3), (33.5, 11.2),
                     (36.8, 11.0), (37.2, 9.8), (36.9, 7.0), (36.8, 3.0), (35.6, -0.6), (35.2, -2.9), (35.9, -5.3)]
AFRO_EURASIA = (AFRIKA_BARAT + AA[:_i_djibouti + 1] + LAUT_MERAH_BARAT + LAUT_MERAH_TIMUR
                + AA[_i_aden:_i_ujung + 1] + [(45, 140)] + EROPA_UTARA + LAUT_TENGAH_UTARA)
BRITANIA = [(50.1, -5.7), (50.8, 0.8), (51.4, 1.4), (52.9, 1.7), (53.6, 0.0), (55.8, -2.0), (57.7, -1.8),
            (58.6, -3.0), (58.5, -5.0), (56.5, -6.2), (55.0, -4.9), (54.5, -3.4), (53.3, -3.0), (52.8, -4.7),
            (51.7, -5.2), (51.6, -3.0), (51.2, -4.2), (50.3, -5.0)]
IRLANDIA = [(55.3, -7.3), (54.3, -10.0), (51.6, -10.0), (51.8, -8.0), (52.2, -6.3), (54.0, -6.0)]
JEPANG = [(41.5, 140.0), (40.0, 142.0), (36.0, 140.8), (34.6, 138.5), (33.5, 135.5), (34.3, 132.0), (35.5, 135.0),
          (37.5, 137.0), (39.5, 140.0)]

AMERIKA = [(75.0, -118.0), (72.0, -80.0), (66.0, -62.0), (60.0, -64.0), (55.0, -60.0), (52.0, -56.0),
           (47.5, -52.7), (46.5, -60.0), (45.0, -61.0), (44.0, -66.0), (43.5, -70.0), (41.5, -70.0),
           (40.6, -74.0), (39.0, -74.5), (37.0, -76.0), (35.2, -75.5), (33.8, -78.0), (32.0, -81.0),
           (30.0, -81.3), (27.0, -80.0), (25.2, -80.4), (25.8, -81.5), (28.0, -82.7), (30.0, -84.0),
           (30.3, -87.0), (29.5, -89.5), (29.2, -91.5), (29.7, -94.0), (28.0, -97.0), (25.9, -97.2),
           (23.0, -97.8), (21.2, -97.3), (19.2, -96.1), (18.5, -94.5), (18.6, -92.0), (20.5, -90.4),
           (21.4, -87.1), (20.0, -87.4), (18.0, -88.0), (16.0, -88.5), (15.8, -86.0), (15.9, -84.0),
           (14.0, -83.3), (11.0, -83.6), (9.5, -82.2), (9.2, -79.5), (8.5, -77.5), (10.5, -75.5),
           (11.3, -74.0), (12.3, -71.6), (11.0, -68.0), (10.6, -64.0), (10.5, -61.8), (8.5, -60.0),
           (6.8, -58.0), (5.5, -55.0), (4.5, -51.5), (1.5, -50.0), (-1.2, -48.5), (-1.5, -44.0),
           (-2.9, -40.0), (-5.0, -36.5), (-8.0, -34.9), (-13.0, -38.5), (-18.0, -39.5), (-22.9, -42.0),
           (-23.0, -44.5), (-25.5, -48.5), (-29.0, -48.8), (-32.0, -52.0), (-34.9, -56.0), (-36.5, -56.8),
           (-39.0, -62.0), (-41.0, -65.0), (-46.0, -67.0), (-46.0, -75.0), (-40.0, -73.7), (-30.0, -71.5),
           (-23.6, -70.4), (-18.4, -70.3), (-15.4, -75.1), (-12.0, -77.1), (-7.5, -79.6), (-5.8, -81.1),
           (-2.2, -80.9), (0.9, -80.1), (4.0, -77.4), (7.0, -77.8), (8.0, -79.8), (7.5, -81.0), (8.3, -83.0),
           (9.6, -85.0), (11.0, -85.7), (13.0, -87.5), (13.5, -90.0), (14.5, -92.5), (15.7, -95.5),
           (16.5, -99.0), (18.0, -102.5), (19.5, -105.3), (21.5, -105.5), (23.2, -106.5), (25.5, -109.0),
           (28.0, -111.0), (31.0, -113.5), (32.5, -117.1), (34.0, -118.5), (34.5, -120.5), (36.5, -121.9),
           (37.8, -122.5), (40.4, -124.4), (43.0, -124.4), (46.2, -124.0), (48.4, -124.7), (50.0, -127.5),
           (54.5, -130.5), (58.5, -136.5), (60.0, -145.0), (59.0, -152.0), (57.0, -157.0), (55.0, -162.0),
           (58.5, -158.0), (61.0, -165.0), (64.5, -165.0), (66.0, -168.0), (68.0, -166.0), (70.5, -160.0),
           (71.3, -156.5), (70.5, -150.0), (70.0, -141.0), (69.5, -135.0), (70.0, -128.0), (75.0, -125.0)]
KUBA = [(23.1, -82.4), (23.2, -80.0), (22.4, -78.0), (21.1, -75.7), (20.2, -74.2), (19.9, -77.5), (21.8, -80.5),
        (21.9, -84.9)]
HISPANIOLA = [(19.9, -72.8), (19.7, -70.0), (18.6, -68.3), (18.2, -71.0), (18.0, -74.4), (18.6, -74.4)]
GREENLAND = [(60.0, -44.0), (65.0, -40.0), (70.0, -22.0), (75.0, -20.0), (75.0, -58.0), (68.0, -53.0),
             (64.0, -51.0), (61.0, -48.0)]

DARAT = ([AFRO_EURASIA, BRITANIA, IRLANDIA, JEPANG, AMERIKA, KUBA, HISPANIOLA, GREENLAND, pd.SRI_LANKA,
          pd.MADAGASKAR, pd.FILIPINA, pd.TAIWAN, pd.AUSTRALIA] + pd.INDONESIA)


print("  menyiapkan peta dunia...")
DUNIA = Peta(-170, 140, -45, 74, 14, [], [(40, -110, 4.0), (31, 82, 4), (46.3, 9.0, 1.6), (40.5, 44.0, 2.0),
                                          (0, 101, 1.0), (-2, 114, 1.3)], seed=44, darat=DARAT)
print("  menyiapkan peta Nusantara...")
NUSA = Peta(90, 142, -16, 24, 60, [], [(-2, 114, 1.5), (0, 101, 1.2), (14, 106, 2), (-2, 121, 1.2)],
            seed=45, darat=pd.SEMUA)

LA = (34.05, -118.0)
PARIS = (48.85, 2.35)
JENEWA = (46.2, 6.15)
NEW_YORK = (40.7, -74.0)
AMSTERDAM = (52.37, 4.9)
BALI = (-8.45, 115.2)
KOTA_DUNIA = [LA, NEW_YORK, PARIS, (51.5, -0.1), (-23.5, -46.6), (19.4, -99.1), (30.0, 31.2), (-1.3, 36.8),
              (-26.2, 28.0), (28.6, 77.2), (13.7, 100.5), (-6.2, 106.8), (35.7, 139.7), (-33.9, 151.0),
              (55.7, 37.6), (39.9, 116.4), (6.5, 3.4), (-12.0, -77.0), (14.6, 121.0), (24.9, 67.0)]


def cam(peta, lat, lon, zoom):
    x, y = peta.px(lat, lon)
    return (x, y, zoom)


def layar(peta, kamera, ll):
    return kamera.layar(*peta.px(*ll))


def label(d, xy, isi, uk=40, warna=TINTA, alpha=1.0, font="tangan"):
    se.teks(d, xy, isi, uk, warna, nama_font=font, stroke=5, stroke_warna=KREM_LABEL, alpha=alpha)


def hdr(img, sub="Hari AIDS Sedunia", alpha=1.0):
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


def _bezier(p0, p1, p2, p3, n=24):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out.append((u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
                    u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1]))
    return out


def pita_merah(img, cx, cy, s=1.0, warna=MERAH_PITA, alpha=1.0, k=1.0):
    """Pita kesadaran (awareness ribbon): loop di atas, dua ekor menyilang. k: progres tergambar 0..1."""
    if alpha <= 0.01 or s <= 0.01 or k <= 0.01:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)

    def P(x, y):
        return (cx + x * s, cy + y * s)

    # jalur A: ekor kanan bawah -> silang -> naik kiri -> lengkung atas -> turun kanan -> silang -> ekor kiri
    a1 = [P(190, 360), P(0, 60)]
    a2 = _bezier(P(0, 60), P(-150, -110), P(-150, -330), P(0, -330))
    a3 = _bezier(P(0, -330), P(150, -330), P(150, -110), P(0, 60))
    a4 = [P(0, 60), P(-190, 360)]
    jalur = a1 + a2[1:] + a3[1:] + a4[1:]
    n = max(2, int(len(jalur) * clamp(k)))
    pts = jalur[:n]
    lebar = int(70 * s)
    gelap = tuple(int(c * 0.45) for c in warna)
    d.line(pts, fill=gelap + (255,), width=lebar + int(12 * s), joint="curve")
    d.line(pts, fill=tuple(warna) + (255,), width=lebar, joint="curve")
    # bagian yang menimpa (dari puncak kanan ke ekor kiri) digambar ulang di atas supaya silangnya terlihat
    if n > len(a1) + len(a2) + len(a3) // 2:
        atas = jalur[len(a1) + len(a2) + len(a3) // 2 - 2:n]
        d.line(atas, fill=gelap + (255,), width=lebar + int(12 * s), joint="curve")
        d.line(atas, fill=tuple(warna) + (255,), width=lebar, joint="curve")
        sorot = [(x - 14 * s, y) for x, y in atas]
        d.line(sorot, fill=(255, 140, 140, 150), width=max(2, int(10 * s)), joint="curve")
    # potongan ekor (ujung serong)
    se.tempel(img, lap, alpha)


def virus(d, x, y, r, t=0.0, alpha=1.0, warna=(200, 60, 60)):
    a = int(255 * alpha)
    for i in range(12):
        sud = i / 12 * math.tau + t * 0.6
        x1, y1 = x + math.cos(sud) * r, y + math.sin(sud) * r
        x2, y2 = x + math.cos(sud) * r * 1.35, y + math.sin(sud) * r * 1.35
        d.line((x1, y1, x2, y2), fill=(90, 30, 30, a), width=max(2, int(r * 0.08)))
        d.ellipse((x2 - r * 0.11, y2 - r * 0.11, x2 + r * 0.11, y2 + r * 0.11), fill=(240, 200, 80, a))
    d.ellipse((x - r, y - r, x + r, y + r), fill=tuple(warna) + (a,), outline=(90, 30, 30, a), width=max(2, int(r * 0.08)))
    d.ellipse((x - r * 0.45, y - r * 0.45, x + r * 0.45, y + r * 0.45), fill=(240, 150, 120, a))


# ------------------------------------------------------------------ adegan


def a_hook(c):
    img = _langit((40, 6, 10), (10, 4, 8))
    se.glow(img, 540, 720, 480, (200, 30, 40), 0.7)
    sk = lerp(1.25, 1.0, ease(clamp(c.t / 0.5)))
    pita_merah(img, 540, 760, 0.85 * sk)
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 1135), "KENAPA", 120, PUTIH, stroke=10)
    besar(d, (540, 1265), "PITA MERAH?", 120, KUNING, stroke=10)
    a = c.p(0.3, 0.38) * (1 - c.p(0.68, 0.74))
    se.kartu(img, 540, 430, "Hari ini: Hari AIDS Sedunia", "1 Desember", MERAH, alpha=a, tiang=False,
             skala=back_out((c.t / c.d - 0.3) / 0.1))
    pita_teks(img, 430, "Jawabannya? Nanti di akhir…", alpha=c.p(0.74, 0.82), uk=46)
    hdr(img, alpha=c.p(0.85, 0.97))
    return img


def a_1981(c):
    kamera = se.kamera_antara(cam(DUNIA, 38, -60, 1.25), cam(DUNIA, 36, -108, 1.7), c.p(0.0, 0.5))
    img = se.render_peta(DUNIA, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    label(d, layar(DUNIA, kamera, (40, -98)), "AMERIKA SERIKAT", 46, alpha=c.p(0.0, 0.15))
    x, y = layar(DUNIA, kamera, LA)
    titik_merah(d, x, y, c.t, c.p(0.3, 0.4))
    s = back_out((c.t / c.d) / 0.12)
    besar(d, (540, 470), "1981", int(130 * s) + 1, (255, 225, 150))
    se.kartu(img, min(max(x, 230), W - 230), y - 14, "Los Angeles", "laporan dokter, Juni 1981", MERAH,
             alpha=c.p(0.35, 0.43), skala=back_out((c.t / c.d - 0.35) / 0.1))
    se.kartu(img, 600, 1170, "Kekebalan tubuh rusak", "penyakit aneh, belum ada nama", COKLAT,
             alpha=c.p(0.55, 0.62), tiang=False, skala=back_out((c.t / c.d - 0.55) / 0.1))
    se.kartu(img, 600, 1300, "Belum ada obatnya", "", MERAH_TUA, alpha=c.p(0.78, 0.85), tiang=False,
             skala=back_out((c.t / c.d - 0.78) / 0.1))
    hdr(img, "Awal mula · 1981")
    return img


def a_virus(c):
    kamera = se.kamera_antara(cam(DUNIA, 40, -40, 1.4), cam(DUNIA, 47, 3, 2.6), c.p(0.0, 0.35))
    img = se.render_peta(DUNIA, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    x, y = layar(DUNIA, kamera, PARIS)
    titik_merah(d, x, y, c.t, c.p(0.15, 0.25))
    label(d, (x, y + 50), "Paris", 44, alpha=c.p(0.15, 0.25))
    s = back_out((c.t / c.d) / 0.12)
    besar(d, (540, 470), "1983", int(130 * s) + 1, (255, 225, 150))
    se.kartu(img, 540, 600, "Institut Pasteur, Prancis", "tim ilmuwan menemukan penyebabnya", BIRU,
             alpha=c.p(0.12, 0.2), tiang=False, skala=back_out((c.t / c.d - 0.12) / 0.1))
    v = c.p(0.35, 0.5)
    if v > 0:
        lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        se.panel(lap, (290, 760, 790, 1180), alpha=1.0)
        se.tempel(img, lap, v)
        d = ImageDraw.Draw(img, "RGBA")
        virus(d, 540, 930, 95 * back_out(clamp((c.t / c.d - 0.35) / 0.15)) + 1, c.t, v)
        se.teks(d, (540, 1120), "sebuah virus", 40, TINTA, nama_font="judul", alpha=v)
    b = c.p(0.72, 0.79)
    if b > 0:
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (820, 1040), "HIV", int(110 * back_out(clamp((c.t / c.d - 0.72) / 0.1))) + 1, KUNING, b)
    hdr(img, "Virusnya ketemu · 1983")
    return img


def a_bali(c):
    kamera = se.kamera_antara(cam(NUSA, -3, 115, 1.1), cam(NUSA, -7.6, 115.3, 2.6), c.p(0.0, 0.5))
    img = se.render_peta(NUSA, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    for nm, ll in (("JAWA", (-7.3, 110.3)), ("KALIMANTAN", (0.5, 114.0)), ("BALI", (-8.2, 115.1)),
                   ("LOMBOK", (-8.6, 116.3))):
        xx, yy = layar(NUSA, kamera, ll)
        if -100 < xx < W + 100 and 300 < yy < 1400:
            label(d, (xx, yy - 60 if nm == "BALI" else yy), nm, 40, alpha=c.p(0.0, 0.15))
    x, y = layar(NUSA, kamera, BALI)
    titik_merah(d, x, y + 20, c.t, c.p(0.3, 0.4))
    s = back_out((c.t / c.d) / 0.12)
    besar(d, (540, 470), "1987", int(130 * s) + 1, (255, 225, 150))
    se.kartu(img, 540, 600, "Turis asal Belanda", "meninggal di Bali", BIRU, alpha=c.p(0.25, 0.33), tiang=False,
             skala=back_out((c.t / c.d - 0.25) / 0.1))
    b = c.p(0.6, 0.68)
    if b > 0:
        pita_teks(img, 1210, "Kasus AIDS pertama yang diakui", uk=44, alpha=b, tinggi=96)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 1300), "resmi oleh pemerintah Indonesia", 38, PUTIH, nama_font="caption", stroke=5,
                stroke_warna=(25, 15, 5), alpha=b)
    hdr(img, "Sampai ke Indonesia · 1987")
    return img


def a_mitos(c):
    img = Image.new("RGBA", (W, H), (32, 30, 36, 255))
    a0 = c.p(0, 0.06) * (1 - c.p(0.76, 0.8))
    if a0 > 0:
        se.panel(img, (80, 420, 1000, 1300), alpha=a0)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 505), "Dulu banyak mitos", 54, MERAH_TUA, nama_font="judul", alpha=a0)
        se.teks(d, (540, 565), "HIV nggak menular lewat:", 36, (90, 70, 50), alpha=c.p(0.12, 0.2) * a0)
        mitos = [("Salaman", 0.18), ("Pelukan", 0.32), ("Makan & minum bareng", 0.46)]
        for i, (isi, mulai) in enumerate(mitos):
            se.kartu(img, 540, 690 + i * 150, isi, "", COKLAT, alpha=c.p(mulai, mulai + 0.05) * a0, tiang=False,
                     lebar=700, coret=c.p(mulai + 0.06, mulai + 0.14))
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 1210), "sumber: WHO", 32, (90, 70, 50), nama_font="ui", alpha=c.p(0.5, 0.58) * a0)
    a = c.p(0.78, 0.84)
    if a > 0:
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 840), "Tapi bagian", 84, PUTIH, alpha=a)
        besar(d, (540, 950), "paling serunya…", 84, KUNING, alpha=a)
        se.teks(d, (540, 1060), "justru di Swiss", 46, PUTIH, nama_font="caption", alpha=c.p(0.86, 0.92))
    hdr(img, "Mitos vs fakta")
    return img


def a_jenewa(c):
    kamera = se.kamera_antara(cam(DUNIA, 45, 0, 1.6), cam(DUNIA, 46.4, 6.3, 3.0), c.p(0.0, 0.4))
    img = se.render_peta(DUNIA, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    x, y = layar(DUNIA, kamera, JENEWA)
    titik_merah(d, x, y, c.t, c.p(0.05, 0.15))
    label(d, (x, y + 52), "Jenewa", 46, alpha=c.p(0.05, 0.15))
    se.kartu(img, 540, 460, "Kantor WHO, Jenewa", "Badan Kesehatan Dunia", BIRU, alpha=c.p(0.05, 0.12), tiang=False,
             skala=back_out((c.t / c.d - 0.05) / 0.1))
    se.kartu(img, 290, 1040, "James Bunn", "staf WHO", HIJAU_TUA, alpha=c.p(0.25, 0.32), tiang=False,
             skala=back_out((c.t / c.d - 0.25) / 0.1))
    se.kartu(img, 790, 1040, "Thomas Netter", "staf WHO", HIJAU_TUA, alpha=c.p(0.35, 0.42), tiang=False,
             skala=back_out((c.t / c.d - 0.35) / 0.1))
    b = c.p(0.62, 0.7)
    if b > 0:
        pita_teks(img, 1220, "Usul: satu hari khusus buat AIDS", uk=44, alpha=b, warna_garis=BIRU)
    hdr(img, "Idenya lahir · 1987")
    return img


def _kalender(img, x, y, bulan, tgl, warna, s=1.0, alpha=1.0, sub=""):
    if alpha <= 0.01 or s <= 0.01:
        return
    lap = Image.new("RGBA", (320, 360), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    d.rounded_rectangle((14, 20, 306, 340), 22, fill=(0, 0, 0, 90))
    d.rounded_rectangle((6, 10, 296, 330), 22, fill=(250, 246, 235, 255), outline=(60, 45, 30, 255), width=5)
    d.rounded_rectangle((6, 10, 296, 90), 22, fill=tuple(warna) + (255,))
    d.rectangle((6, 60, 296, 90), fill=tuple(warna) + (255,))
    d.text((151, 52), bulan, font=se.font("caption", 40), fill=PUTIH, anchor="mm")
    d.text((151, 195), tgl, font=se.font("caption", 120), fill=TINTA, anchor="mm")
    if sub:
        d.text((151, 292), sub, font=se.font("tangan", 30), fill=(90, 70, 50), anchor="mm")
    lap = lap.resize((max(1, int(lap.width * s)), max(1, int(lap.height * s))), Image.BICUBIC)
    se.tempel(img, lap, alpha, (int(x - lap.width / 2), int(y - lap.height / 2)))


def a_tanggal(c):
    img = _LATAR.copy()
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 470), "Kenapa 1 Desember?", 76, PUTIH, alpha=c.p(0.0, 0.08))
    k1 = c.p(0.12, 0.2)
    _kalender(img, 200, 760, "NOV", "8", ABU, 0.85 * back_out(clamp((c.t / c.d - 0.12) / 0.1)), k1, "pemilu AS")
    k3 = c.p(0.32, 0.4)
    _kalender(img, 880, 760, "DES", "25", HIJAU_TUA, 0.85 * back_out(clamp((c.t / c.d - 0.32) / 0.1)), k3, "Natal")
    k2 = c.p(0.42, 0.5)
    _kalender(img, 540, 800, "DES", "1", MERAH, 1.0 * back_out(clamp((c.t / c.d - 0.42) / 0.1)), k2, "")
    if k2 > 0:
        pita_merah(img, 540, 908, 0.09, alpha=k2)
    se.kartu(img, 540, 1080, "Berita lagi sepi", "media pasti meliput", COKLAT, alpha=c.p(0.5, 0.57), tiang=False,
             skala=back_out((c.t / c.d - 0.5) / 0.1))
    b = c.p(0.72, 0.79)
    if b > 0:
        pita_teks(img, 1240, "Pertama: 1 Desember 1988", uk=50, alpha=b)
    hdr(img, "Tanggalnya dipilih")
    return img


def _pohon(d, x, y, s=1.0):
    d.rectangle((x - 30 * s, y - 380 * s, x + 30 * s, y), fill=(95, 65, 40, 255), outline=(50, 30, 15, 255), width=4)
    for dx, dy, r in ((-90, -470, 150), (90, -480, 150), (0, -560, 170), (-150, -380, 110), (150, -380, 110)):
        d.ellipse((x + (dx - r) * s, y + (dy - r) * s, x + (dx + r) * s, y + (dy + r) * s), fill=(70, 120, 60, 255),
                  outline=(35, 70, 30, 255), width=4)


def a_pita(c):
    if c.t / c.d < 0.4:
        kamera = se.kamera_antara(cam(DUNIA, 40, -30, 1.3), cam(DUNIA, 41, -76, 2.6), c.p(0.0, 0.3))
        img = se.render_peta(DUNIA, kamera)
        d = ImageDraw.Draw(img, "RGBA")
        x, y = layar(DUNIA, kamera, NEW_YORK)
        titik_merah(d, x, y, c.t, c.p(0.05, 0.12))
        label(d, (x - 20, y + 52), "New York", 44, alpha=c.p(0.05, 0.12))
        s = back_out((c.t / c.d) / 0.1)
        besar(d, (540, 470), "1991", int(130 * s) + 1, (255, 225, 150))
        se.kartu(img, 540, 1100, "Seniman Visual AIDS", "kelompok seniman di New York", MERAH,
                 alpha=c.p(0.12, 0.2), tiang=False, skala=back_out((c.t / c.d - 0.12) / 0.1))
        hdr(img, "Jawabannya · 1991")
        return img
    img = _langit((150, 195, 235), (230, 225, 200))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle((0, 1150, W, H), fill=(110, 150, 80, 255))
    _pohon(d, 540, 1200, 1.0)
    m = c.p(0.66, 0.78)  # kuning -> merah
    warna = se.lerp_rgb((245, 200, 30), MERAH_PITA, m)
    d.rectangle((505, 940, 575, 980), fill=warna + (255,), outline=(60, 40, 10, 255), width=3)
    pita_merah(img, 540, 1010, 0.42, warna=warna)
    se.kartu(img, 540, 450, "Pita kuning", "buat tentara AS di Perang Teluk", (190, 150, 20),
             alpha=c.p(0.42, 0.5) * (1 - c.p(0.64, 0.68)), tiang=False, skala=back_out((c.t / c.d - 0.42) / 0.08))
    b = c.p(0.7, 0.78)
    if b > 0:
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 470), "JADI MERAH", int(120 * back_out(clamp((c.t / c.d - 0.7) / 0.1))) + 1, MERAH_PITA, b,
              sw=(255, 255, 255))
    hdr(img, "Jawabannya · 1991")
    return img


def a_tony(c):
    img = _langit((20, 12, 30), (60, 20, 30))
    d = ImageDraw.Draw(img, "RGBA")
    # panggung + lampu sorot
    d.rectangle((0, 1150, W, H), fill=(70, 30, 25, 255))
    d.rectangle((0, 1140, W, 1160), fill=(160, 120, 60, 255))
    for i, x0 in enumerate((140, 940)):
        d.polygon([(x0, 300), (x0 + 30, 300), (540 + 230, 1150), (540 - 230, 1150)], fill=(255, 240, 190, 40))
    for i in range(7):
        x = 90 + i * 150
        d.rectangle((x - 60, 330, x + 60, 1140), fill=(140, 20, 30, 120))
    se.glow(img, 540, 900, 330, (255, 230, 160), 0.6)
    pita_merah(img, 540, 900, 0.62 * back_out(clamp(c.t / c.d / 0.15)), alpha=c.p(0.0, 0.08))
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 450), "TONY AWARDS", 86, KUNING, alpha=c.p(0.0, 0.08))
    se.teks(d, (540, 540), "Juni 1991 · New York", 40, PUTIH, nama_font="caption", stroke=5, stroke_warna=(25, 15, 5),
            alpha=c.p(0.03, 0.1))
    se.kartu(img, 540, 1250, "Sengaja nggak diberi hak cipta", "siapa pun boleh pakai", (180, 120, 20),
             alpha=c.p(0.32, 0.4) * (1 - c.p(0.6, 0.64)), tiang=False, skala=back_out((c.t / c.d - 0.32) / 0.1))
    a = c.p(0.62, 0.68)
    if a > 0:
        peta = _LATAR_GELAP.copy()
        sk_d = W / DUNIA.lebar
        kecil = _DUNIA_KECIL
        y0 = 900 - kecil.height // 2
        peta.paste(kecil, (0, y0))
        dp = ImageDraw.Draw(peta, "RGBA")
        for i, ll in enumerate(KOTA_DUNIA):
            k = c.p(0.66 + i * 0.012, 0.7 + i * 0.012)
            if k > 0:
                px, py = DUNIA.px(*ll)
                x, y = px * sk_d, y0 + py * sk_d
                r = 10 + 8 * k
                dp.ellipse((x - r, y - r, x + r, y + r), fill=MERAH_PITA + (int(255 * k),), outline=(255, 255, 255, 255),
                           width=3)
        se.tempel(img, peta, a)
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 470), "SELURUH DUNIA", 86, KUNING, alpha=a)
    hdr(img, "Pita merah menyebar")
    return img


def a_sekarang(c):
    img = _LATAR.copy()
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 460), "SEKARANG", 100, PUTIH, alpha=c.p(0.0, 0.08))
    se.kartu(img, 290, 640, "Dulu", "belum ada obat", ABU, alpha=c.p(0.05, 0.12), tiang=False, lebar=380,
             coret=c.p(0.5, 0.6))
    se.kartu(img, 790, 640, "Sekarang", "ada obat ARV", HIJAU_TUA, alpha=c.p(0.2, 0.28), tiang=False, lebar=380,
             skala=back_out((c.t / c.d - 0.2) / 0.1))
    # pil kapsul
    a = c.p(0.25, 0.35)
    if a > 0:
        lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lap)
        cx, cy = 540, 930
        goyang = math.sin(c.t * 2) * 6
        dl.rounded_rectangle((cx - 220, cy - 80 + goyang, cx + 220, cy + 80 + goyang), 80, fill=(250, 250, 245, 255),
                             outline=(40, 40, 40, 255), width=6)
        dl.rounded_rectangle((cx - 220, cy - 80 + goyang, cx, cy + 80 + goyang), 80, fill=(40, 140, 90, 255),
                             outline=(40, 40, 40, 255), width=6)
        dl.rectangle((cx - 40, cy - 74 + goyang, cx, cy + 74 + goyang), fill=(40, 140, 90, 255))
        dl.line((cx - 170, cy - 40 + goyang, cx - 60, cy - 40 + goyang), fill=(255, 255, 255, 140), width=10)
        se.tempel(img, lap, a)
    b = c.p(0.55, 0.63)
    if b > 0:
        pita_teks(img, 1160, "Diminum rutin: hidup panjang & sehat", uk=42, alpha=b, warna_garis=HIJAU_TUA)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 1250), "sumber: WHO", 32, PUTIH, nama_font="ui", stroke=4, stroke_warna=(25, 15, 5), alpha=b)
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
    img = _langit((40, 6, 10), (10, 4, 8))
    se.glow(img, 540, 760, 480, (200, 30, 40), 0.5)
    a = c.p(0.02, 0.1) * (1 - c.p(0.5, 0.57))
    if a > 0:
        pita_merah(img, 540, 900, 0.6, alpha=a)
        se.panel(img, (110, 420, 970, 600), alpha=a)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 480), "Pita merah = ajakan", 46, TINTA, nama_font="judul", alpha=a)
        se.teks(d, (540, 545), "buat peduli, bukan menjauhi", 40, (90, 70, 50), alpha=a)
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


print("  menyiapkan latar...")
_LATAR = se.latar_tekstur(W, H, 44, warna=(222, 200, 155)).convert("RGBA")
se.tint(_LATAR, (40, 10, 10), 0.55)
_LATAR_GELAP = _LATAR.copy()
se.tint(_LATAR_GELAP, (5, 5, 15), 0.6)
_DUNIA_KECIL = DUNIA.gambar.convert("RGBA").resize((W, int(DUNIA.tinggi * W / DUNIA.lebar)), Image.LANCZOS)

ADEGAN = [
    Adegan("hook", "Pita merah ini punya asal-usul tak terduga. Hari ini, satu Desember, Hari AIDS Sedunia. "
                   "Kenapa simbolnya pita merah? Jawabannya di akhir.", a_hook, transisi=False),
    Adegan("1981", "Tahun sembilan belas delapan puluh satu, dokter di Amerika melaporkan penyakit aneh. Sistem "
                   "kekebalan tubuh pasiennya rusak. Dan belum ada obatnya.", a_1981),
    Adegan("virus", "Tahun delapan puluh tiga, ilmuwan Institut Pasteur di Prancis menemukan penyebabnya: sebuah "
                    "virus, yang belakangan dinamai HIV.", a_virus),
    Adegan("bali", "Lalu tahun delapan puluh tujuh, seorang turis asal Belanda meninggal di Bali. Itulah kasus AIDS "
                   "pertama yang diakui resmi di Indonesia.", a_bali),
    Adegan("mitos", "Waktu itu banyak mitos beredar. Padahal, HIV nggak menular lewat salaman, pelukan, atau makan "
                    "bareng. Nah, bagian paling serunya, justru di Swiss.", a_mitos),
    Adegan("jenewa", "Di kantor WHO di Jenewa, dua stafnya, James Bunn dan Thomas Netter, mengusulkan satu hari "
                     "khusus buat AIDS.", a_jenewa),
    Adegan("tanggal", "Kenapa satu Desember? Pas sesudah pemilu Amerika, sebelum libur Natal. Berita "
                      "lagi sepi, media pasti meliput. Peringatan pertamanya, satu Desember sembilan belas "
                      "delapan puluh delapan.", a_tanggal),
    Adegan("pita", "Terus, kenapa pita merah? Tahun sembilan belas sembilan puluh satu, seniman di New York "
                   "terinspirasi pita kuning buat tentara Amerika di Perang Teluk. Warnanya mereka ganti jadi merah.", a_pita),
    Adegan("tony", "Pita itu tampil di malam Tony Awards, dan sengaja nggak diberi hak cipta, biar "
                   "siapa pun boleh pakai. Sejak itu, pita merah dipakai di seluruh dunia.", a_tony),
    Adegan("sekarang", "Dan sekarang, dengan obat ARV yang diminum rutin, orang dengan HIV bisa hidup panjang dan "
                       "sehat.", a_sekarang),
    Adegan("penutup", "Jadi, pita merah itu ajakan buat peduli, bukan menjauhi. Follow Ngomongin Sejarah buat cerita "
                      "berikutnya!", a_penutup),
]
