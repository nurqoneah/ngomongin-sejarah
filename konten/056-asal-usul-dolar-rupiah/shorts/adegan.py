"""Shorts ±88 detik: Dolar artinya lembah, rupiah artinya perak — asal-usul nama dua mata uang.

Hook: "Dolar itu artinya lembah." → tren: "1 dolar berapa rupiah" pencarian Google #2 Indonesia 2026 → open loop:
rupiah artinya apa? (jawabannya kamu ucapin hampir tiap hari) → tambang perak lembah Joachimsthal, Bohemia (± 1520)
→ koin Joachimsthaler → thaler → daler (Belanda) → dollar (Inggris) → dolar Spanyol, nama dipakai Amerika
→ re-hook (± 40%): koin Spanyol nyampe ke Nusantara → ringgit = bergerigi → rupiya Sher Shah Suri (± 1540)
→ masuk bahasa Melayu, ORI 1946 pakai rupiah → payoff (± 80%): rupya = PERAK ("seratus perak") → penutup.

Peta ilustratif (Eropa, dunia) + adegan ilustrasi (koin perak, lembah tambang, kolom pencarian, uang ORI).
Waktu animasi di dalam adegan pakai fraksi durasi: ctx.p(0.2, 0.5).
"""

import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import peta_data as pd
import shorts_engine as se
from shorts_engine import MERAH, PUTIH, TINTA, KUNING, W, H, Adegan, Kamera, Peta, back_out, clamp, lerp

NAMA_FILE = "asal-usul-dolar-rupiah-shorts"
SUARA = "id-ID-ArdiNeural"
KECEPATAN = "+15%"
NADA = "-2Hz"
JUDUL = "ASAL-USUL DOLAR & RUPIAH"

MASKOT = Path(__file__).resolve().parents[3] / "branding" / "maskot.png"
KREM_LABEL = (240, 225, 190)
BIRU = (30, 80, 150)
HIJAU_D = (40, 120, 60)
COKLAT = (120, 70, 35)
GELAP = (20, 14, 10)
PERAK = (205, 208, 215)
PERAK_TUA = (120, 124, 135)
PERAK_TERANG = (245, 246, 250)

# ------------------------------------------------------------------ garis pantai dunia (disederhanakan, ilustratif)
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
           (28.0, -111.0), (31.0, -113.5), (31.5, -118.0)]
KUBA = [(23.1, -82.4), (23.2, -80.0), (22.4, -78.0), (21.1, -75.7), (20.2, -74.2), (19.9, -77.5), (21.8, -80.5),
        (21.9, -84.9)]
HISPANIOLA = [(19.9, -72.8), (19.7, -70.0), (18.6, -68.3), (18.2, -71.0), (18.0, -74.4), (18.6, -74.4)]
GREENLAND = [(60.0, -44.0), (65.0, -40.0), (70.0, -22.0), (75.0, -20.0), (75.0, -58.0), (68.0, -53.0),
             (64.0, -51.0), (61.0, -48.0)]

DARAT = ([AFRO_EURASIA, BRITANIA, IRLANDIA, JEPANG, AMERIKA, KUBA, HISPANIOLA, GREENLAND, pd.SRI_LANKA,
          pd.MADAGASKAR, pd.FILIPINA, pd.TAIWAN, pd.AUSTRALIA] + pd.INDONESIA)

print("  menyiapkan peta dunia...")

print("  menyiapkan peta dunia...")
DUNIA = Peta(-118, 140, -45, 74, 14, [], [(19, -100, 3.0), (-15, -70, 4.0), (40, -110, 4.0), (31, 82, 4),
                                          (46.3, 9.0, 1.6), (40.5, 44.0, 2.0), (0, 101, 1.0), (-2, 114, 1.3)],
             seed=56, darat=DARAT)
print("  menyiapkan peta Eropa...")
EROPA = Peta(-14, 32, 30, 64, 40, [], [(46.3, 9.0, 1.6), (50.3, 12.9, 0.9), (42.6, 0.5, 1.0), (47.0, 14.0, 1.4)],
             seed=57, darat=[AFRO_EURASIA, BRITANIA, IRLANDIA])
print("  menyiapkan latar...")
LATAR = se.latar_tekstur(W, H, 56, warna=(222, 200, 155)).convert("RGBA")
LATAR_GELAP = LATAR.copy()
se.tint(LATAR_GELAP, (12, 14, 26), 0.78)

JOACHIMSTHAL = (50.37, 12.91)
AMSTERDAM = (52.37, 4.9)
LONDON = (51.5, -0.12)
SEVILLA = (37.4, -6.0)
MEKSIKO = (19.4, -99.1)
WASHINGTON = (38.9, -77.0)
MANILA = (14.6, 121.0)
MALAKA = (2.2, 102.25)
DELHI = (28.6, 77.2)
YOGYA = (-7.8, 110.4)

RUTE_DALER = [JOACHIMSTHAL, (51.5, 9.5), (52.2, 6.5), AMSTERDAM]
RUTE_DOLLAR = [AMSTERDAM, (52.3, 3.0), (51.7, 1.2), LONDON]
RUTE_SPANYOL = [SEVILLA, (33.0, -15.0), (25.0, -40.0), (21.0, -70.0), (20.5, -86.0), (19.4, -96.0), MEKSIKO]
RUTE_KE_AS = [MEKSIKO, (25.0, -90.0), (30.0, -80.5), (35.0, -76.5), WASHINGTON]
RUTE_PASIFIK = [(16.8, -99.9), (14.0, -120.0), (13.0, -150.0)]  # Acapulco ke barat (keluar peta)
RUTE_INDIA = [DELHI, (22.0, 73.5), (15.5, 73.0), (8.0, 76.5), (5.8, 88.0), (5.6, 97.5), MALAKA, (-2.0, 106.5), YOGYA]


# ------------------------------------------------------------------ helper

def hdr(img, sub="", alpha=1.0):
    se.header(img, JUDUL, sub, alpha)


def pop(c, a, lama=0.1):
    return back_out((c.t / c.d - a) / lama)


def cam(peta, lat, lon, zoom):
    x, y = peta.px(lat, lon)
    return (x, y, zoom)


def layar(peta, kamera, ll):
    return kamera.layar(*peta.px(*ll))


def label(d, xy, isi, uk=40, warna=TINTA, alpha=1.0, font="tangan"):
    se.teks(d, xy, isi, uk, warna, nama_font=font, stroke=5, stroke_warna=KREM_LABEL, alpha=alpha)


def besar(d, xy, isi, uk, warna=PUTIH, alpha=1.0, stroke=10, sw=GELAP):
    se.teks(d, xy, isi, uk, warna, nama_font="caption", stroke=stroke, stroke_warna=sw, alpha=alpha)


def titik_kota(d, x, y, nama, alpha=1.0, warna=(255, 200, 60), dy=50, uk=40, t=0.0, dx=0):
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    r = 15 + 3 * math.sin(t * 5)
    d.ellipse((x - r, y - r, x + r, y + r), fill=tuple(warna) + (a,), outline=PUTIH + (a,), width=4)
    label(d, (x + dx, y + dy), nama, uk, alpha=alpha)


def pita(img, y, isi, warna_garis=(170, 30, 20), uk=56, alpha=1.0, x0=90, x1=990, tinggi=110):
    if alpha <= 0.01:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lap)
    dl.rounded_rectangle((x0, y - tinggi / 2, x1, y + tinggi / 2), 30, fill=(247, 236, 208, 242),
                         outline=tuple(warna_garis) + (255,), width=6)
    se.tempel(img, lap, alpha)
    d = ImageDraw.Draw(img, "RGBA")
    se.teks(d, ((x0 + x1) / 2, y), isi, uk, warna_garis, nama_font="caption", alpha=alpha)


def tag_nama(img, cx, cy, isi, s=1.0, alpha=1.0, warna=(200, 52, 44), uk=64, sudut=0):
    """Label nama (tag kertas)."""
    if alpha <= 0.01 or s <= 0.01:
        return
    f = se.font("caption", uk)
    lw = int(f.getlength(isi)) + 70
    lh = uk + 50
    lap = Image.new("RGBA", (lw + 20, lh + 20), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lap)
    dl.rounded_rectangle((10, 10, lw + 10, lh + 10), 16, fill=tuple(warna) + (250,), outline=(40, 10, 5, 255), width=5)
    dl.ellipse((22, lh / 2 + 2, 38, lh / 2 + 18), fill=(247, 236, 208, 255))
    dl.text((lw / 2 + 22, lh / 2 + 10), isi, font=f, fill=PUTIH, anchor="mm")
    if sudut:
        lap = lap.rotate(sudut, Image.BICUBIC, expand=True)
    lap = lap.resize((max(1, int(lap.width * s)), max(1, int(lap.height * s))))
    se.tempel(img, lap, alpha, (int(cx - lap.width // 2), int(cy - lap.height // 2)))


def kapal(d, x, y, s=1.0, alpha=1.0, arah=1, warna_layar=(245, 238, 220)):
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    k = arah
    d.polygon([(x - 46 * s, y), (x + 46 * s, y), (x + 34 * s, y + 20 * s),
               (x - 34 * s, y + 20 * s)], fill=(110, 70, 35, a), outline=(40, 25, 10, a))
    d.line((x, y, x, y - 70 * s), fill=(60, 40, 20, a), width=max(2, int(5 * s)))
    d.polygon([(x + 3 * s, y - 66 * s), (x + 3 * s, y - 10 * s), (x + 40 * s * k, y - 22 * s)],
              fill=warna_layar + (a,), outline=(80, 60, 40, a))
    d.polygon([(x - 3 * s, y - 60 * s), (x - 3 * s, y - 14 * s), (x - 32 * s * k, y - 22 * s)],
              fill=warna_layar + (a,), outline=(80, 60, 40, a))


def koin(img, cx, cy, r, atas="", tengah="", bawah="", alpha=1.0, gerigi=False, t=0.0, warna_teks=(70, 72, 84),
         uk_tengah=None, putar=0.0):
    """Koin perak besar ilustratif. gerigi=True: pinggir bergerigi (ringgit). putar: 0..1 efek koin berputar."""
    if alpha <= 0.01 or r < 4:
        return
    sx = abs(math.cos(putar * math.pi * 2)) if putar else 1.0
    sx = max(sx, 0.08)
    S = int(r * 2 + 40)
    lap = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    o = S / 2
    d.ellipse((o - r + 10, o - r + 14, o + r + 10, o + r + 14), fill=(0, 0, 0, 110))
    if gerigi:
        n = 72
        pts = []
        for i in range(n * 2):
            ang = math.pi * 2 * i / (n * 2)
            rr = r if i % 2 == 0 else r * 0.94
            pts.append((o + math.cos(ang) * rr, o + math.sin(ang) * rr))
        d.polygon(pts, fill=PERAK_TUA + (255,))
        rb = r * 0.93
    else:
        d.ellipse((o - r, o - r, o + r, o + r), fill=PERAK_TUA + (255,))
        rb = r * 0.95
    # badan koin: gradasi radial sederhana
    for i in range(14):
        k = i / 13
        rr = rb * (1 - k * 0.12)
        warna = se.lerp_rgb(PERAK, PERAK_TERANG, k * 0.6)
        d.ellipse((o - rr - k * r * 0.06, o - rr - k * r * 0.08, o + rr - k * r * 0.06, o + rr - k * r * 0.08),
                  fill=warna + (255,))
    d.ellipse((o - r * 0.8, o - r * 0.8, o + r * 0.8, o + r * 0.8), outline=PERAK_TUA + (255,), width=max(2, int(r * 0.025)))
    # titik-titik hiasan di cincin
    for i in range(48):
        ang = math.pi * 2 * i / 48
        x, y = o + math.cos(ang) * r * 0.87, o + math.sin(ang) * r * 0.87
        rr = max(1.5, r * 0.012)
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=PERAK_TUA + (255,))
    if atas:
        d.text((o, o - r * 0.52), atas, font=se.font("caption", max(8, int(r * 0.17))), fill=warna_teks, anchor="mm")
    if tengah:
        d.text((o, o + r * 0.02), tengah, font=se.font("caption", max(8, int(uk_tengah or r * 0.5))), fill=warna_teks,
               anchor="mm")
    if bawah:
        d.text((o, o + r * 0.52), bawah, font=se.font("caption", max(8, int(r * 0.15))), fill=warna_teks, anchor="mm")
    # kilau bergerak
    kil = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dk = ImageDraw.Draw(kil)
    px = o - r + ((t * 0.5) % 1.6) * r * 1.6
    dk.polygon([(px - r * 0.12, o - r), (px + r * 0.12, o - r), (px - r * 0.38, o + r), (px - r * 0.62, o + r)],
               fill=(255, 255, 255, 90))
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).ellipse((o - rb, o - rb, o + rb, o + rb), fill=255)
    kil.putalpha(Image.fromarray(np.minimum(np.array(kil.split()[3]), np.array(mask))))
    lap.alpha_composite(kil)
    if sx < 0.999:
        lap = lap.resize((max(1, int(S * sx)), S), Image.BICUBIC)
    se.tempel(img, lap, alpha, (int(cx - lap.width / 2), int(cy - S / 2)))


def lembah_ikon(d, cx, cy, s=1.0, warna=(70, 72, 84), alpha=1.0):
    """Ikon lembah (dua bukit + sungai) buat di tengah koin."""
    a = int(255 * alpha)
    d.polygon([(cx - 120 * s, cy + 50 * s), (cx - 55 * s, cy - 60 * s), (cx, cy + 20 * s), (cx + 55 * s, cy - 70 * s),
               (cx + 120 * s, cy + 50 * s)], fill=tuple(warna) + (a,))
    d.line((cx - 10 * s, cy + 50 * s, cx, cy + 20 * s), fill=(235, 236, 240, a), width=max(2, int(8 * s)))


def kolom_cari(img, cx, cy, isi, alpha=1.0, s=1.0, ketik=1.0):
    """Kolom pencarian ala mesin pencari (tanpa logo)."""
    if alpha <= 0.01 or s <= 0.01:
        return
    lw, lh = 900, 120
    lap = Image.new("RGBA", (lw + 40, lh + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    d.rounded_rectangle((26, 30, lw + 26, lh + 30), 60, fill=(0, 0, 0, 90))
    d.rounded_rectangle((20, 20, lw + 20, lh + 20), 60, fill=(255, 255, 255, 255), outline=(200, 200, 210, 255), width=4)
    # kaca pembesar
    d.ellipse((60, 52, 104, 96), outline=(110, 110, 120, 255), width=7)
    d.line((98, 92, 120, 114), fill=(110, 110, 120, 255), width=8)
    n = int(len(isi) * clamp(ketik))
    d.text((150, 80), isi[:n] + ("|" if ketik < 1 else ""), font=se.font("ui", 50), fill=(40, 40, 50, 255), anchor="lm")
    lap = lap.resize((max(1, int(lap.width * s)), max(1, int(lap.height * s))), Image.BICUBIC)
    se.tempel(img, lap, alpha, (int(cx - lap.width / 2), int(cy - lap.height / 2)))


def uang_ori(img, cx, cy, alpha=1.0, s=1.0, sudut=-4):
    """Uang kertas ORI ilustratif (bukan replika)."""
    if alpha <= 0.01 or s <= 0.01:
        return
    lw, lh = 760, 380
    lap = Image.new("RGBA", (lw + 40, lh + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    d.rectangle((28, 32, lw + 28, lh + 32), fill=(0, 0, 0, 100))
    d.rectangle((20, 20, lw + 20, lh + 20), fill=(214, 200, 150, 255), outline=(90, 70, 40, 255), width=6)
    d.rectangle((44, 44, lw - 4, lh - 4), outline=(120, 90, 50, 255), width=3)
    for i in range(0, lw, 26):
        d.arc((20 + i - 60, 260, 20 + i + 60, 420), 200, 340, fill=(170, 150, 100, 255), width=2)
    d.text((lw / 2 + 20, 100), "OEANG REPUBLIK INDONESIA", font=se.font("judul", 40), fill=(80, 50, 25, 255), anchor="mm")
    d.text((lw / 2 + 20, 210), "SERATUS RUPIAH", font=se.font("caption", 50), fill=(120, 30, 20, 255), anchor="mm")
    d.ellipse((58, 165, 148, 255), outline=(90, 60, 30, 255), width=5)
    d.text((103, 210), "100", font=se.font("caption", 34), fill=(90, 60, 30, 255), anchor="mm")
    d.ellipse((lw - 108, 165, lw - 18, 255), outline=(90, 60, 30, 255), width=5)
    d.text((lw - 63, 210), "100", font=se.font("caption", 34), fill=(90, 60, 30, 255), anchor="mm")
    d.text((lw / 2 + 20, 330), "ilustrasi", font=se.font("tangan_tipis", 28), fill=(110, 90, 60, 255), anchor="mm")
    lap = lap.rotate(sudut, Image.BICUBIC, expand=True)
    lap = lap.resize((max(1, int(lap.width * s)), max(1, int(lap.height * s))), Image.BICUBIC)
    se.tempel(img, lap, alpha, (int(cx - lap.width / 2), int(cy - lap.height / 2)))


def _langit(atas, bawah):
    g = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    arr = (np.array(atas, np.float32) * (1 - g) + np.array(bawah, np.float32) * g).repeat(W, axis=1)
    return Image.fromarray(arr.astype(np.uint8), "RGB").convert("RGBA")


_LEMBAH = None


def lembah_latar():
    """Ilustrasi lembah tambang perak (Joachimsthal): bukit hutan, sungai, rumah, mulut tambang."""
    global _LEMBAH
    if _LEMBAH is None:
        img = _langit((150, 190, 225), (235, 225, 200))
        d = ImageDraw.Draw(img, "RGBA")
        rng = random.Random(5)
        # bukit belakang
        d.polygon([(0, 700), (260, 470), (520, 640), (800, 430), (1080, 620), (1080, H), (0, H)], fill=(110, 140, 110, 255))
        # bukit kiri & kanan membentuk lembah
        d.polygon([(0, 560), (180, 600), (420, 900), (560, 1180), (560, H), (0, H)], fill=(70, 110, 70, 255))
        d.polygon([(1080, 540), (900, 590), (680, 880), (520, 1180), (520, H), (1080, H)], fill=(60, 100, 65, 255))
        # pohon cemara
        for _ in range(70):
            if rng.random() < 0.5:
                x = rng.uniform(0, 430)
                y = rng.uniform(600, 1100) + x * 0.15
                if y < 560 + x * 0.8:
                    continue
            else:
                x = rng.uniform(650, 1080)
                y = rng.uniform(600, 1100) + (1080 - x) * 0.15
                if y < 540 + (1080 - x) * 0.8:
                    continue
            h = rng.uniform(40, 70)
            d.polygon([(x, y - h), (x - h * 0.4, y), (x + h * 0.4, y)], fill=(35, 70, 45, 255))
        # sungai di dasar lembah
        d.polygon([(530, 1180), (550, 1180), (620, H), (460, H)], fill=(110, 160, 200, 255))
        # mulut tambang di bukit kiri
        d.pieslice((240, 860, 400, 1020), 180, 360, fill=(30, 22, 16, 255))
        d.rectangle((240, 940, 400, 960), fill=(30, 22, 16, 255))
        d.line((240, 940, 240, 870), fill=(110, 75, 40, 255), width=10)
        d.line((400, 940, 400, 870), fill=(110, 75, 40, 255), width=10)
        d.line((230, 880, 410, 880), fill=(110, 75, 40, 255), width=12)
        # rel + kereta tambang
        d.line((300, 960, 470, 1120), fill=(70, 50, 30, 255), width=6)
        d.polygon([(380, 1010), (450, 1010), (440, 1050), (390, 1050)], fill=(90, 60, 35, 255))
        for i in range(5):
            d.ellipse((392 + i * 9, 996 - (i % 2) * 6, 404 + i * 9, 1008 - (i % 2) * 6), fill=PERAK_TERANG + (255,))
        # rumah-rumah kecil di dasar lembah
        for x, y in [(620, 1230), (700, 1200), (760, 1260), (420, 1250), (360, 1220)]:
            d.rectangle((x - 30, y - 30, x + 30, y + 20), fill=(235, 225, 200, 255), outline=(60, 40, 25, 255), width=3)
            d.polygon([(x - 40, y - 28), (x, y - 70), (x + 40, y - 28)], fill=(150, 60, 40, 255), outline=(60, 30, 20, 255))
        _LEMBAH = img
    return _LEMBAH.copy()


# ------------------------------------------------------------------ adegan

def a_hook(c):
    img = LATAR_GELAP.copy()
    se.glow(img, 540, 900, 560, (180, 200, 255), 0.9 + 0.2 * math.sin(c.t * 4))
    d = ImageDraw.Draw(img, "RGBA")
    a1 = 1 - c.p(0.25, 0.29)
    if a1 > 0:
        # koin dolar raksasa dengan lembah di tengah — langsung dari frame 0
        koin(img, 540, 930, 330, "DOLLAR", "", "THALER", a1, t=c.t)
        d = ImageDraw.Draw(img, "RGBA")
        lembah_ikon(d, 540, 940, 1.6, alpha=a1)
        besar(d, (540, 470), "DOLAR ARTINYA", 104, PUTIH, alpha=a1, stroke=10)
        besar(d, (540, 590), "LEMBAH?", 140, KUNING, alpha=a1, stroke=12)
    # tren: kolom pencarian
    a2 = c.p(0.27, 0.31) * (1 - c.p(0.66, 0.70))
    if a2 > 0:
        kolom_cari(img, 540, 640, "1 dolar berapa rupiah", a2, pop(c, 0.27), ketik=c.p(0.29, 0.38))
        ak = a2 * c.p(0.3, 0.34) * (1 - c.p(0.47, 0.5))
        if ak > 0:
            koin(img, 320, 980, 150, "", "$", "", ak, t=c.t, putar=c.t * 0.25, uk_tengah=150)
            koin(img, 760, 980, 150, "", "Rp", "", ak, t=c.t + 0.5, putar=c.t * 0.25 + 0.25, uk_tengah=120)
            d = ImageDraw.Draw(img, "RGBA")
            besar(d, (540, 980), "=", 120, KUNING, alpha=ak, stroke=9)
        d = ImageDraw.Draw(img, "RGBA")
        s = pop(c, 0.49)
        besar(d, (540, 880), "#2", int(220 * s) + 1, KUNING, alpha=a2 * c.p(0.49, 0.52), stroke=12)
        se.kartu(img, 540, 1080, "Pencarian terpopuler ke-2", "Google Indonesia 2026", MERAH, alpha=a2 * c.p(0.55, 0.59),
                 tiang=False, skala=pop(c, 0.55) * 1.2)
    a3 = c.p(0.70, 0.74)
    if a3 > 0:
        s3 = pop(c, 0.70)
        koin(img, 540, 1010, 250, "", "Rp", "", a3, t=c.t, putar=0.0, uk_tengah=170)
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 470), "TERUS RUPIAH", int(104 * s3) + 1, PUTIH, alpha=a3, stroke=10)
        besar(d, (540, 600), "ARTINYA APA?", int(118 * s3) + 1, KUNING, alpha=a3, stroke=11)
    hdr(img, "Lagi rame: kurs dolar", alpha=c.p(0.86, 0.95))
    return img


def a_bohemia(c):
    kamera = se.kamera_antara(cam(EROPA, 47.0, 8.0, 1.45), cam(EROPA, 50.0, 12.0, 2.1), c.p(0.0, 0.6))
    img = se.render_peta(EROPA, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    for nama, ll in {"EROPA": (46.5, 3.0), "BOHEMIA": (49.6, 15.2)}.items():
        x, y = layar(EROPA, kamera, ll)
        label(d, (x, y), nama, 46, alpha=c.p(0.15, 0.25))
    jx, jy = layar(EROPA, kamera, JOACHIMSTHAL)
    a = c.p(0.70, 0.78)
    if a > 0:
        se.glow(img, jx, jy, 220, (230, 235, 255), 1.4 * a)
        d = ImageDraw.Draw(img, "RGBA")
        rng = random.Random(3)
        for i in range(10):
            k = c.p(0.74 + i * 0.02, 0.8 + i * 0.02)
            ang = rng.uniform(0, math.pi * 2)
            rr = rng.uniform(40, 120)
            koin(img, jx + math.cos(ang) * rr, jy + math.sin(ang) * rr * 0.6, 24 * back_out(k), alpha=k, t=c.t + i)
        d = ImageDraw.Draw(img, "RGBA")
        titik_kota(d, jx, jy, "tambang perak", a, PERAK, dy=-70, uk=44, t=c.t)
    se.kartu(img, 540, 1230, "± 500 tahun lalu", "sekarang wilayah Ceko", BIRU, alpha=c.p(0.05, 0.13), tiang=False,
             skala=pop(c, 0.05) * 1.2)
    hdr(img, "Awal abad ke-16")
    return img


def a_thaler(c):
    img = lembah_latar()
    d = ImageDraw.Draw(img, "RGBA")
    a0 = c.p(0.0, 0.08)
    tag_nama(img, 540, 450, "Lembah Santo Joachim", 0.9 * pop(c, 0.0), a0, BIRU, uk=56)
    a1 = c.p(0.14, 0.2)
    if a1 > 0:
        se.tint(img, (10, 10, 20), 0.45 * a1)
        koin(img, 540, 800, 250 * pop(c, 0.14), "JOACHIMS", "THALER", "± 1520", a1, t=c.t, uk_tengah=80)
        d = ImageDraw.Draw(img, "RGBA")
    a2 = c.p(0.37, 0.43)
    if a2 > 0:
        # pecahan nama: Joachims · thal · er
        se.panel(img, (80, 1100, 1000, 1310), alpha=a2)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 1160), "Joachims · THAL · er", 62, TINTA, nama_font="caption", alpha=a2)
        se.teks(d, (540, 1250), "thal = lembah", 54, (170, 30, 20), nama_font="caption", alpha=c.p(0.55, 0.6))
    a3 = c.p(0.80, 0.86)
    if a3 > 0:
        tag_nama(img, 540, 450, "disingkat: THALER", pop(c, 0.80), a3, MERAH, uk=64, sudut=-4)
    hdr(img, "Koin dari lembah")
    return img


def a_daler(c):
    kamera = Kamera(*cam(EROPA, 51.6, 6.0, 1.55))
    img = se.render_peta(EROPA, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    jx, jy = layar(EROPA, kamera, JOACHIMSTHAL)
    ax, ay = layar(EROPA, kamera, AMSTERDAM)
    lx, ly = layar(EROPA, kamera, LONDON)
    k1 = c.p(0.12, 0.42)
    se.garis_putus(d, [layar(EROPA, kamera, ll) for ll in RUTE_DALER], k1, (40, 50, 80), tebal=8)
    k2 = c.p(0.6, 0.8)
    se.garis_putus(d, [layar(EROPA, kamera, ll) for ll in RUTE_DOLLAR], k2, (170, 30, 20), tebal=8)
    titik_kota(d, jx, jy, "", 1.0, PERAK, t=c.t)
    koin(img, jx - 70, jy + 130, 90, "", "THALER", "", 1.0, t=c.t, uk_tengah=34)
    a = c.p(0.42, 0.5)
    if a > 0:
        d = ImageDraw.Draw(img, "RGBA")
        titik_kota(d, ax, ay, "Belanda", a, (240, 140, 40), dy=55, t=c.t)
        tag_nama(img, ax + 70, ay - 140, "DALER", pop(c, 0.42), a, (230, 120, 30), uk=60, sudut=4)
    b = c.p(0.78, 0.84)
    if b > 0:
        d = ImageDraw.Draw(img, "RGBA")
        titik_kota(d, lx, ly, "Inggris", b, (200, 50, 50), dy=55, t=c.t)
        tag_nama(img, max(lx, 250), ly - 150, "DOLLAR", pop(c, 0.78), b, MERAH, uk=64, sudut=-5)
    se.kartu(img, 540, 1250, "Laris di seluruh Eropa", "lidah tiap bangsa beda", COKLAT, alpha=c.p(0.0, 0.08),
             tiang=False, skala=pop(c, 0.0) * 1.15)
    hdr(img, "Ganti lidah, ganti nama")
    return img


def a_spanyol(c):
    kamera = se.kamera_antara(cam(DUNIA, 32.0, -20.0, 1.35), cam(DUNIA, 26.0, -62.0, 1.35), c.p(0.08, 0.45))
    img = se.render_peta(DUNIA, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    k = c.p(0.05, 0.36)
    se.garis_putus(d, [layar(DUNIA, kamera, ll) for ll in RUTE_SPANYOL], k, (170, 30, 20), tebal=7)
    pos, _ = se.titik_di_jalur([DUNIA.px(*ll) for ll in RUTE_SPANYOL], k)
    sx, sy = kamera.layar(*pos)
    s0 = layar(DUNIA, kamera, SEVILLA)
    titik_kota(d, s0[0], s0[1], "Spanyol", 1.0, (230, 180, 40), dy=-55, t=c.t)
    if k < 0.999:
        kapal(d, sx, sy - 10, 1.2, 1.0, arah=-1)
    se.kartu(img, 540, 470, "Koin perak besar Spanyol", "orang Inggris juga nyebutnya: dollar", (170, 30, 20),
             alpha=c.p(0.02, 0.1) * (1 - c.p(0.32, 0.36)), tiang=False, skala=pop(c, 0.02) * 1.15)
    a = c.p(0.34, 0.4)
    if a > 0:
        k2 = c.p(0.36, 0.5)
        se.garis_putus(d, [layar(DUNIA, kamera, ll) for ll in RUTE_KE_AS], k2, BIRU, tebal=7)
        wx, wy = layar(DUNIA, kamera, WASHINGTON)
        d = ImageDraw.Draw(img, "RGBA")
        titik_kota(d, wx, wy, "Amerika Serikat", c.p(0.46, 0.52), BIRU, dy=-55, t=c.t)
        se.kartu(img, 540, 470, "Amerika merdeka", "uangnya dinamai: DOLLAR", BIRU, alpha=c.p(0.38, 0.44),
                 tiang=False, skala=pop(c, 0.38) * 1.15)
    r = c.p(0.68, 0.74)
    if r > 0:
        pita(img, 1230, "Tapi koin ini juga nyampe ke sini…", uk=48, alpha=r)
    hdr(img, "Koin perak Spanyol")
    return img


def a_ringgit(c):
    kamera = se.kamera_antara(cam(DUNIA, 8.0, 120.0, 1.7), cam(DUNIA, 0.0, 110.0, 1.9), c.p(0.0, 0.5))
    img = se.render_peta(DUNIA, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    mx, my = layar(DUNIA, kamera, MANILA)
    titik_kota(d, mx, my, "Manila", c.p(0.0, 0.08), (230, 180, 40), dy=-55, t=c.t)
    k = c.p(0.0, 0.2)
    rute = [MANILA, (10.0, 117.0), (4.0, 108.0), MALAKA]
    se.garis_putus(d, [layar(DUNIA, kamera, ll) for ll in rute], k, (170, 30, 20), tebal=7)
    pos, _ = se.titik_di_jalur([DUNIA.px(*ll) for ll in rute], k)
    px, py = kamera.layar(*pos)
    kapal(d, px, py - 10, 1.2, 1.0 - c.p(0.2, 0.24), arah=-1)
    for nama, ll in {"Semenanjung Melayu": (5.0, 101.0), "NUSANTARA": (-3.5, 112.0)}.items():
        x, y = layar(DUNIA, kamera, ll)
        label(d, (x, y), nama, 40, alpha=c.p(0.02, 0.1))
    a = c.p(0.2, 0.26)
    if a > 0:
        se.tint(img, (10, 10, 20), 0.5 * a)
        koin(img, 540, 830, 250 * pop(c, 0.2), "", "8", "REAL", a, gerigi=True, t=c.t, uk_tengah=170)
        tag_nama(img, 540, 1150, "RINGGIT", pop(c, 0.27), c.p(0.27, 0.32), MERAH, uk=84, sudut=-3)
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 1290), "= bergerigi", 64, KUNING, alpha=c.p(0.38, 0.44), stroke=8)
        se.kartu(img, 540, 480, "Sampai sekarang: ringgit Malaysia", "", HIJAU_D, alpha=c.p(0.74, 0.8), tiang=False,
                 skala=pop(c, 0.74) * 1.15)
    hdr(img, "Abad ke-16–17")
    return img


def a_rupiya(c):
    kamera = se.kamera_antara(cam(DUNIA, 22.0, 70.0, 1.6), cam(DUNIA, 24.0, 79.0, 2.1), c.p(0.0, 0.5))
    img = se.render_peta(DUNIA, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    x, y = layar(DUNIA, kamera, (21.0, 79.0))
    label(d, (x, y + 40), "INDIA", 54, alpha=c.p(0.1, 0.2))
    dx, dy = layar(DUNIA, kamera, DELHI)
    titik_kota(d, dx, dy, "Delhi", c.p(0.1, 0.2), (230, 180, 40), dy=-55, t=c.t)
    a0 = c.p(0.0, 0.06) * (1 - c.p(0.42, 0.46))
    if a0 > 0:
        se.tint(img, (10, 10, 20), 0.3 * a0)
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 520), "SEKARANG,", 96, PUTIH, alpha=a0, stroke=9)
        besar(d, (540, 640), "RUPIAH", 150, KUNING, alpha=a0, stroke=12)
    a = c.p(0.45, 0.51)
    if a > 0:
        se.tint(img, (10, 10, 20), 0.35 * a)
        koin(img, 540, 840, 220 * pop(c, 0.45), "", "RUPIYA", "± 1540", a, t=c.t, uk_tengah=72)
        se.kartu(img, 540, 1180, "Sher Shah Suri", "penguasa India · bikin koin perak standar", COKLAT,
                 alpha=c.p(0.68, 0.74), tiang=False, skala=pop(c, 0.68) * 1.15)
    hdr(img, "Dari India")
    return img


def a_ori(c):
    kamera = se.kamera_antara(cam(DUNIA, 14.0, 84.0, 1.35), cam(DUNIA, 2.0, 100.0, 1.35), c.p(0.0, 0.45))
    img = se.render_peta(DUNIA, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    k = c.p(0.04, 0.42)
    se.garis_putus(d, [layar(DUNIA, kamera, ll) for ll in RUTE_INDIA], k, (170, 30, 20), tebal=7)
    pos, _ = se.titik_di_jalur([DUNIA.px(*ll) for ll in RUTE_INDIA], k)
    px, py = kamera.layar(*pos)
    se.teks(d, (px, py - 50), "rupiya", 46, TINTA, nama_font="tangan", stroke=5, stroke_warna=KREM_LABEL,
            alpha=1 - c.p(0.42, 0.48))
    se.kartu(img, 540, 470, "Masuk ke bahasa Melayu", "jadi: rupiah", COKLAT, alpha=c.p(0.2, 0.28) * (1 - c.p(0.46, 0.5)),
             tiang=False, skala=pop(c, 0.2) * 1.15)
    a = c.p(0.43, 0.5)
    if a > 0:
        se.tint(img, (10, 10, 20), 0.5 * a)
        uang_ori(img, 540, 860, a, pop(c, 0.43) * 1.15)
        se.kartu(img, 540, 1190, "Uang pertama RI: ORI", "berlaku 30 Oktober 1946", MERAH, alpha=c.p(0.62, 0.7),
                 tiang=False, skala=pop(c, 0.62) * 1.15)
    hdr(img, "Sampai ke Nusantara")
    return img


def a_perak(c):
    img = LATAR_GELAP.copy()
    se.glow(img, 540, 860, 560, (200, 215, 255), 1.0 + 0.3 * math.sin(c.t * 5))
    d = ImageDraw.Draw(img, "RGBA")
    a0 = 1 - c.p(0.43, 0.47)
    besar(d, (540, 700), "RUPYA", 150, PUTIH, alpha=a0, stroke=12)
    besar(d, (540, 860), "artinya…?", 90, KUNING, alpha=a0 * c.p(0.06, 0.12), stroke=9)
    se.teks(d, (540, 990), "Sanskerta: rupya", 54, KREM_LABEL, nama_font="tangan", alpha=a0 * c.p(0.2, 0.26))
    a = c.p(0.46, 0.5)
    if a > 0:
        s = pop(c, 0.46)
        rng = random.Random(8)
        for i in range(14):
            kk = c.p(0.48 + i * 0.012, 0.56 + i * 0.012)
            x = 540 + rng.uniform(-420, 420)
            y = 1060 + rng.uniform(-60, 140)
            koin(img, x, y, 60 * back_out(kk), alpha=kk, t=c.t + i)
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 560), "RUPYA = ", int(100 * s) + 1, PUTIH, alpha=a, stroke=10)
        besar(d, (540, 760), "PERAK", int(230 * s) + 1, PERAK_TERANG, alpha=a, stroke=14, sw=(40, 44, 60))
        se.teks(d, (540, 890), "bahasa Sanskerta", 46, KREM_LABEL, nama_font="tangan", alpha=c.p(0.52, 0.58))
    b = c.p(0.8, 0.85)
    if b > 0:
        tag_nama(img, 300, 1270, "seratus perak", pop(c, 0.8) * 0.85, b, BIRU, uk=56, sudut=-5)
        tag_nama(img, 770, 1270, "lima ribu perak", pop(c, 0.88) * 0.85, c.p(0.88, 0.92), MERAH, uk=56, sudut=4)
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
    img = LATAR_GELAP.copy()
    se.glow(img, 540, 860, 520, (200, 215, 255), 0.8)
    a = c.p(0.02, 0.1) * (1 - c.p(0.55, 0.6))
    if a > 0:
        koin(img, 300, 780, 190, "", "$", "", a, t=c.t, uk_tengah=170)
        koin(img, 780, 780, 190, "", "Rp", "", a, t=c.t + 0.6, uk_tengah=140)
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (300, 1030), "lembah", 70, KUNING, alpha=a, stroke=8)
        besar(d, (780, 1030), "perak", 70, PERAK_TERANG, alpha=a, stroke=8, sw=(40, 44, 60))
        besar(d, (540, 520), "Sama-sama dari", 80, PUTIH, alpha=a * c.p(0.42, 0.47), stroke=8)
        besar(d, (540, 1190), "koin perak", 70, KREM_LABEL, alpha=a * c.p(0.42, 0.47), stroke=7)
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
    Adegan("hook", "Dolar itu artinya lembah. Serius. Lagi rame nyari satu dolar berapa rupiah? Itu pencarian nomor "
                   "dua di Google Indonesia tahun ini. Terus, rupiah artinya apa? Kamu ucapin tiap hari.",
           a_hook, transisi=False),
    Adegan("bohemia", "Mulai dari Eropa, sekitar lima ratus tahun lalu. Di sebuah lembah di Bohemia, sekarang wilayah "
                      "Ceko, ketemu tambang perak yang gede banget.", a_bohemia),
    Adegan("thaler", "Peraknya dicetak jadi koin besar, Joachimsthaler. Thal itu bahasa Jerman, artinya lembah. "
                     "Biar gampang, disingkat jadi thaler.", a_thaler),
    Adegan("daler", "Koin ini laris di seluruh Eropa. Lidah orang Belanda nyebutnya daler. Orang Inggris, dollar.",
           a_daler),
    Adegan("spanyol", "Koin perak Spanyol juga dijuluki dollar sama orang Inggris. Amerika merdeka, nama itu dipakai "
                      "buat uangnya. Tapi serunya, koin Spanyol ini juga nyampe ke sini.", a_spanyol),
    Adegan("ringgit", "Di alam Melayu, koin perak Spanyol itu disebut ringgit, alias bergerigi, karena pinggirnya "
                      "bergerigi. Makanya uang Malaysia namanya ringgit.", a_ringgit),
    Adegan("rupiya", "Nah, rupiah. Akarnya dari India. Sekitar tahun seribu lima ratus empat puluh, Sher Shah Suri "
                     "bikin koin perak standar bernama rupiya.", a_rupiya),
    Adegan("ori", "Kata itu masuk ke bahasa Melayu, jadi rupiah. Uang pertama Republik, ORI tahun empat puluh enam, "
                  "satuannya juga rupiah.", a_ori),
    Adegan("perak", "Terus, rupiya artinya apa? Dari Sanskerta, rupya. Artinya, perak. Iya, perak yang kamu ucapin "
                    "tiap hari. Seratus perak, lima ribu perak!", a_perak),
    Adegan("penutup", "Jadi, dolar itu lembah, rupiah itu perak. Dua-duanya lahir dari koin perak. "
                      "Follow Ngomongin Sejarah buat cerita berikutnya!", a_penutup),
]
