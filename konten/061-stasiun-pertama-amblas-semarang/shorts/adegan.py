"""Shorts ±88 detik: Stasiun kereta pertama Indonesia (Samarang NIS, Kemijen, Semarang) yang kini amblas.

Tren pemicu: ramai berburu tiket kereta Nataru 2026/2027 (masa angkutan mulai 17 Desember 2026).
Peta ilustrasi: Jawa & Jawa Tengah (garis pantai disederhanakan, posisi stasiun perkiraan).
Tidak menampilkan wajah tokoh: pakai peta, kartu nama, ilustrasi stasiun, kereta uap, penampang tanah.
Waktu animasi di dalam adegan pakai fraksi durasi: ctx.p(0.2, 0.5).
"""

import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import peta_data as pd
import shorts_engine as se
from shorts_engine import MERAH, PUTIH, TINTA, W, H, KUNING, Adegan, Kamera, Peta, back_out, clamp, lerp

NAMA_FILE = "stasiun-pertama-amblas-semarang-shorts"
SUARA = "id-ID-ArdiNeural"
KECEPATAN = "+15%"
NADA = "-2Hz"
JUDUL = "STASIUN PERTAMA KITA"

MASKOT = Path(__file__).resolve().parents[3] / "branding" / "maskot.png"
KREM_LABEL = (240, 225, 190)
COKLAT = (120, 80, 45)
BIRU = (30, 70, 130)
HIJAU_TUA = (30, 110, 60)
EMAS = (240, 190, 60)
TEMBOK = (236, 222, 190)
ATAP = (150, 60, 45)
GELAP = (60, 42, 30)
BESI = (42, 42, 48)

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

# ------------------------------------------------------------------ peta

print("  menyiapkan peta Jawa...")
JAWA = Peta(103.0, 116.0, -16.0, 2.0, 130, [], [(-7.5, 110.4, 0.5), (-7.0, 107.6, 0.6), (-7.9, 112.9, 0.5)],
            seed=61, darat=pd.SEMUA)
print("  menyiapkan peta Jawa Tengah...")
JATENG = Peta(109.2, 112.0, -9.2, -5.6, 520, [], [(-7.54, 110.44, 0.13), (-7.45, 110.44, 0.1), (-7.18, 110.33, 0.1),
                                                   (-7.35, 110.03, 0.13), (-7.63, 111.19, 0.14)],
              seed=62, darat=[pd.JAWA])
print("  menyiapkan peta Semarang-Tanggung...")
SMG = Peta(110.0, 111.0, -7.75, -6.55, 2000, [], [(-7.18, 110.33, 0.1), (-7.45, 110.44, 0.1)], seed=63,
           darat=[pd.JAWA])

BATAVIA = (-6.13, 106.82)
SEMARANG = (-6.955, 110.435)
ALASTUA = (-7.02, 110.49)
BRUMBUNG = (-7.06, 110.55)
TANGGUNG = (-7.10, 110.65)
SOLO = (-7.56, 110.82)
YOGYA = (-7.79, 110.36)
RUTE_1867 = [SEMARANG, ALASTUA, BRUMBUNG, TANGGUNG]
RUTE_1873 = [TANGGUNG, (-7.17, 110.68), (-7.21, 110.90), (-7.40, 110.88), SOLO, (-7.70, 110.60), YOGYA]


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


def _halus_buka(titik, iterasi=2):
    for _ in range(iterasi):
        baru = [titik[0]]
        for (x0, y0), (x1, y1) in zip(titik, titik[1:]):
            baru += [(0.75 * x0 + 0.25 * x1, 0.75 * y0 + 0.25 * y1), (0.25 * x0 + 0.75 * x1, 0.25 * y0 + 0.75 * y1)]
        baru.append(titik[-1])
        titik = baru
    return titik


def _jalur(peta, kamera, titik, iterasi=2):
    return _halus_buka([layar(peta, kamera, ll) for ll in titik], iterasi)


def titik(d, x, y, r=12, warna=MERAH):
    d.ellipse((x - r, y - r, x + r, y + r), fill=warna + (255,), outline=PUTIH + (255,), width=3)


def rel_peta(d, jalur, k, tebal=9):
    """Rel di peta: garis hitam tebal + strip putih (gaya peta kereta)."""
    if k <= 0:
        return None
    total = sum(math.dist(a, b) for a, b in zip(jalur, jalur[1:]))
    sisa = total * clamp(k)
    pts = [jalur[0]]
    for a, b in zip(jalur, jalur[1:]):
        seg = math.dist(a, b)
        if seg <= sisa:
            pts.append(b)
            sisa -= seg
        else:
            u = sisa / seg if seg else 0
            pts.append((lerp(a[0], b[0], u), lerp(a[1], b[1], u)))
            break
    if len(pts) > 1:
        d.line(pts, fill=(30, 22, 16, 255), width=tebal + 6, joint="curve")
        d.line(pts, fill=(245, 235, 210, 255), width=tebal, joint="curve")
        se.garis_putus(d, pts, 1.0, (30, 22, 16), tebal=tebal, putus=16, celah=16, panah=False)
    return pts[-1]


def cap(img, cx, cy, isi, alpha=1.0, skala=1.0, sudut=-12, warna=(200, 30, 25), uk=96):
    """Stempel miring."""
    if alpha <= 0.01 or skala <= 0.01:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lap)
    f = se.font("caption", int(uk * skala) + 1)
    lw = f.getlength(isi) + 70 * skala
    lh = uk * skala * 1.5
    dl.rounded_rectangle((cx - lw / 2, cy - lh / 2, cx + lw / 2, cy + lh / 2), 18, fill=(250, 240, 215, 215),
                         outline=warna + (255,), width=max(3, int(10 * skala)))
    dl.text((cx, cy), isi, font=f, fill=warna, anchor="mm")
    lap = lap.rotate(sudut, center=(cx, cy), resample=Image.BICUBIC)
    se.tempel(img, lap, alpha)


# ------------------------------------------------------------------ ilustrasi

def stasiun(d, cx, by, s=1.0, alpha=1.0, papan="SAMARANG"):
    """Bangunan stasiun tampak depan. (cx, by) = tengah-bawah."""
    if alpha <= 0.01 or s <= 0.01:
        return
    a = int(255 * alpha)
    gr = GELAP + (a,)
    lw = max(2, int(4 * s))
    d.rectangle((cx - 310 * s, by - 190 * s, cx + 310 * s, by), fill=TEMBOK + (a,), outline=gr, width=lw)
    d.polygon([(cx - 340 * s, by - 190 * s), (cx + 340 * s, by - 190 * s), (cx + 290 * s, by - 270 * s),
               (cx - 290 * s, by - 270 * s)], fill=ATAP + (a,), outline=gr)
    for i in range(-6, 7):
        x = cx + i * 48 * s
        d.line((x, by - 268 * s, x + (i * 4) * s, by - 192 * s), fill=(110, 40, 30, a), width=max(1, int(2 * s)))
    # bagian tengah bergable
    d.rectangle((cx - 90 * s, by - 255 * s, cx + 90 * s, by), fill=(246, 234, 205, a), outline=gr, width=lw)
    d.polygon([(cx - 112 * s, by - 255 * s), (cx + 112 * s, by - 255 * s), (cx, by - 340 * s)], fill=ATAP + (a,),
              outline=gr)
    d.ellipse((cx - 24 * s, by - 248 * s, cx + 24 * s, by - 200 * s), fill=(250, 250, 240, a), outline=gr, width=lw)
    d.line((cx, by - 224 * s, cx, by - 240 * s), fill=gr, width=max(1, int(3 * s)))
    d.line((cx, by - 224 * s, cx + 10 * s, by - 220 * s), fill=gr, width=max(1, int(3 * s)))
    d.rectangle((cx - 82 * s, by - 190 * s, cx + 82 * s, by - 152 * s), fill=(50, 36, 28, a))
    if papan:
        d.text((cx, by - 171 * s), papan, font=se.font("ui", int(24 * s) + 1), fill=(250, 240, 215, a), anchor="mm")
    # pintu lengkung
    for ox, lb, tg in ((0, 34, 130), (-140, 24, 110), (140, 24, 110), (-205, 24, 110), (205, 24, 110),
                       (-270, 24, 110), (270, 24, 110)):
        x = cx + ox * s
        d.ellipse((x - lb * s, by - (tg + lb) * s, x + lb * s, by - (tg - lb) * s), fill=(70, 50, 40, a))
        d.rectangle((x - lb * s, by - tg * s, x + lb * s, by), fill=(70, 50, 40, a))
    # garis lis
    d.line((cx - 310 * s, by - 150 * s, cx - 90 * s, by - 150 * s), fill=gr, width=max(1, int(2 * s)))
    d.line((cx + 90 * s, by - 150 * s, cx + 310 * s, by - 150 * s), fill=gr, width=max(1, int(2 * s)))


def rumah(d, x, by, s=1.0, alpha=1.0, warna=(205, 190, 160), atap=(140, 70, 50)):
    if alpha <= 0.01 or s <= 0.01:
        return
    a = int(255 * alpha)
    d.rectangle((x - 60 * s, by - 80 * s, x + 60 * s, by), fill=warna + (a,), outline=GELAP + (a,),
                width=max(1, int(3 * s)))
    d.polygon([(x - 76 * s, by - 80 * s), (x + 76 * s, by - 80 * s), (x, by - 140 * s)], fill=atap + (a,),
              outline=GELAP + (a,))
    d.rectangle((x - 14 * s, by - 50 * s, x + 14 * s, by), fill=(90, 60, 40, a))
    d.rectangle((x + 26 * s, by - 58 * s, x + 48 * s, by - 34 * s), fill=(255, 225, 140, a), outline=GELAP + (a,))


def asap_lok(d, x, y, s, t, alpha=1.0):
    for i in range(7):
        f = (t * 0.9 + i / 7) % 1.0
        r = (14 + 46 * f) * s
        px = x - 150 * f * s - 20 * s * math.sin(t * 2 + i)
        py = y - 170 * f * s
        a = int(200 * (1 - f) * alpha)
        d.ellipse((px - r, py - r, px + r, py + r), fill=(235, 232, 225, a))


def roda(d, x, y, r, t, a=255):
    d.ellipse((x - r, y - r, x + r, y + r), fill=(30, 30, 34, a), outline=(150, 40, 35, a), width=max(2, int(r * 0.2)))
    for j in range(4):
        sd = t * 6 + j * math.pi / 4
        d.line((x - math.cos(sd) * r * 0.8, y - math.sin(sd) * r * 0.8, x + math.cos(sd) * r * 0.8,
                y + math.sin(sd) * r * 0.8), fill=(150, 40, 35, a), width=max(1, int(r * 0.12)))


def lokomotif(d, x, y, s=1.0, t=0.0, alpha=1.0):
    """Lokomotif uap menghadap kanan. (x, y) = tengah, permukaan rel."""
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    asap_lok(d, x + 70 * s, y - 160 * s, s, t, alpha)
    d.rectangle((x - 100 * s, y - 135 * s, x - 38 * s, y - 45 * s), fill=(150, 40, 35, a), outline=(20, 20, 20, a),
                width=max(1, int(3 * s)))
    d.rectangle((x - 88 * s, y - 122 * s, x - 52 * s, y - 92 * s), fill=(255, 225, 140, a))
    d.rectangle((x - 112 * s, y - 145 * s, x - 28 * s, y - 133 * s), fill=(20, 20, 20, a))
    d.rounded_rectangle((x - 40 * s, y - 108 * s, x + 98 * s, y - 50 * s), 14 * s, fill=BESI + (a,),
                        outline=(15, 15, 15, a), width=max(1, int(3 * s)))
    for bx in (-5, 40):
        d.line((x + bx * s, y - 106 * s, x + bx * s, y - 52 * s), fill=EMAS + (a,), width=max(1, int(4 * s)))
    d.ellipse((x + 4 * s, y - 126 * s, x + 36 * s, y - 98 * s), fill=EMAS + (a,))
    d.polygon([(x + 58 * s, y - 106 * s), (x + 84 * s, y - 106 * s), (x + 90 * s, y - 162 * s),
               (x + 52 * s, y - 162 * s)], fill=(20, 20, 22, a))
    d.rectangle((x - 104 * s, y - 52 * s, x + 104 * s, y - 38 * s), fill=(110, 30, 26, a))
    d.polygon([(x + 104 * s, y - 48 * s), (x + 136 * s, y - 4 * s), (x + 100 * s, y - 4 * s)], fill=(20, 20, 22, a))
    for ox in (-62, -4, 56):
        roda(d, x + ox * s, y - 26 * s, 26 * s, t, a)
    d.line((x - 62 * s + math.cos(t * 6) * 14 * s, y - 26 * s + math.sin(t * 6) * 14 * s,
            x + 56 * s + math.cos(t * 6) * 14 * s, y - 26 * s + math.sin(t * 6) * 14 * s), fill=(200, 200, 205, a),
           width=max(2, int(6 * s)))


def gerbong(d, x, y, s=1.0, t=0.0, alpha=1.0, karung=True, seed=1):
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    if karung:
        rng = random.Random(seed)
        for i in range(6):
            kx = x - 52 * s + (i % 3) * 52 * s + rng.uniform(-6, 6) * s
            ky = y - 96 * s - (i // 3) * 26 * s
            d.rounded_rectangle((kx - 30 * s, ky - 20 * s, kx + 30 * s, ky + 18 * s), 10 * s, fill=(228, 208, 160, a),
                                outline=(120, 90, 50, a), width=max(1, int(2 * s)))
    d.rectangle((x - 78 * s, y - 92 * s, x + 78 * s, y - 38 * s), fill=(130, 85, 50, a), outline=(50, 30, 18, a),
                width=max(1, int(3 * s)))
    for i in range(-2, 3):
        d.line((x + i * 30 * s, y - 90 * s, x + i * 30 * s, y - 40 * s), fill=(80, 50, 30, a),
               width=max(1, int(2 * s)))
    d.line((x + 78 * s, y - 46 * s, x + 96 * s, y - 46 * s), fill=(20, 20, 20, a), width=max(2, int(5 * s)))
    for ox in (-44, 44):
        roda(d, x + ox * s, y - 19 * s, 19 * s, t * 1.35, a)


def kereta(d, x, y, s=1.0, t=0.0, n=3, alpha=1.0, karung=True):
    for i in range(n):
        gerbong(d, x - 208 * s - i * 174 * s, y, s, t, alpha, karung, seed=i)
    lokomotif(d, x, y, s, t, alpha)


def rel(d, y, x0=0, x1=W, s=1.0):
    for x in range(int(x0) - 20, int(x1) + 40, int(46 * s)):
        d.rectangle((x, y + 2, x + 18 * s, y + 16 * s), fill=(80, 55, 35, 255))
    d.rectangle((x0, y - 4 * s, x1, y + 5 * s), fill=(70, 70, 78, 255))
    d.line((x0, y - 4 * s, x1, y - 4 * s), fill=(190, 190, 200, 255), width=max(1, int(2 * s)))


_CACHE = {}


def langit(atas, bawah, sampai=1100):
    kunci = (atas, bawah, sampai)
    if kunci not in _CACHE:
        k = np.clip(np.arange(H, dtype=np.float32) / sampai, 0, 1)[:, None, None]
        arr = np.array(atas, np.float32) * (1 - k) + np.array(bawah, np.float32) * k
        arr = np.repeat(arr, W, axis=1)
        _CACHE[kunci] = Image.fromarray(arr.astype(np.uint8), "RGB").convert("RGBA")
    return _CACHE[kunci].copy()


GY = 1010  # permukaan tanah di adegan penampang


def lapis_tanah(alpha=205):
    kunci = ("tanah", alpha)
    if kunci not in _CACHE:
        tex = se.latar_tekstur(W, H, 81, warna=(118, 84, 54)).convert("RGBA")
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).rectangle((0, GY, W, H), fill=alpha)
        tex.putalpha(m)
        dt = ImageDraw.Draw(tex, "RGBA")
        dt.rectangle((0, GY, W, GY + 16), fill=(72, 98, 52, 255))
        dt.rectangle((0, GY + 16, W, GY + 22), fill=(50, 36, 24, 255))
        _CACHE[kunci] = tex
    return _CACHE[kunci]


SENJA = ((34, 40, 86), (238, 140, 84))
SIANG = ((120, 180, 225), (238, 228, 196))
SINK = 118  # px amblas (ilustratif, ± 2 m)


def penampang(warna_langit, amblas, s=1.15, alpha_st=1.0, gelap=0.0, goyang=0.0):
    """Langit + stasiun (turun `amblas` px) + lapisan tanah semi-transparan di depannya."""
    img = langit(*warna_langit, sampai=GY)
    d = ImageDraw.Draw(img, "RGBA")
    # siluet kota di cakrawala
    rng = random.Random(5)
    for i in range(16):
        x = i * 72 + rng.uniform(-10, 10)
        t = rng.uniform(40, 110)
        d.rectangle((x, GY - t, x + 60, GY), fill=(40, 36, 60, 120))
    stasiun(d, 540 + goyang, GY + amblas, s, alpha_st)
    img.alpha_composite(lapis_tanah())
    if gelap > 0:
        se.tint(img, (12, 8, 4), gelap)
    return img, ImageDraw.Draw(img, "RGBA")


def panah_turun(d, x, y, s=1.0, alpha=1.0, warna=(230, 50, 40)):
    a = int(255 * alpha)
    d.line((x, y - 60 * s, x, y), fill=warna + (a,), width=max(3, int(14 * s)))
    d.polygon([(x - 30 * s, y - 6 * s), (x + 30 * s, y - 6 * s), (x, y + 34 * s)], fill=warna + (a,))


def ukuran_amblas(d, x, alpha=1.0):
    """Penanda ± 2 m: dari permukaan tanah ke lantai stasiun."""
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    y0, y1 = GY + 20, GY + SINK
    d.line((x, y0, x, y1), fill=(255, 235, 150, a), width=6)
    for y in (y0, y1):
        d.line((x - 22, y, x + 22, y), fill=(255, 235, 150, a), width=6)
    se.teks(d, (x, y1 + 56), "± 2 m", 56, KUNING, nama_font="caption", stroke=7, stroke_warna=(0, 0, 0),
            alpha=alpha)


def lanskap():
    if "lanskap" not in _CACHE:
        img = langit((130, 190, 230), (240, 232, 200), sampai=900)
        d = ImageDraw.Draw(img, "RGBA")
        for bx, by, rx, ry, w in ((180, 930, 420, 200, (96, 140, 96)), (760, 940, 520, 240, (84, 128, 92)),
                                  (1050, 950, 300, 150, (104, 150, 100))):
            d.ellipse((bx - rx, by - ry, bx + rx, by + ry), fill=w + (255,))
        tex = se.latar_tekstur(W, H, 82, warna=(132, 158, 88)).convert("RGBA")
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).rectangle((0, 900, W, H), fill=255)
        tex.putalpha(m)
        img.alpha_composite(tex)
        d = ImageDraw.Draw(img, "RGBA")
        rng = random.Random(4)
        for _ in range(90):  # tebu
            x, y = rng.uniform(0, W), rng.choice((rng.uniform(920, 1040), rng.uniform(1220, 1380)))
            tg = rng.uniform(40, 80)
            d.line((x, y, x + rng.uniform(-8, 8), y - tg), fill=(70, 120, 50, 255), width=4)
            d.line((x, y - tg * 0.7, x + 16, y - tg - 6), fill=(110, 160, 60, 255), width=3)
            d.line((x, y - tg * 0.6, x - 16, y - tg - 2), fill=(110, 160, 60, 255), width=3)
        d.rectangle((0, 1150, W, 1190), fill=(150, 130, 100, 255))
        rel(d, 1150, 0, W, 1.2)
        _CACHE["lanskap"] = img
    return _CACHE["lanskap"].copy()


def perkamen():
    if "perkamen" not in _CACHE:
        _CACHE["perkamen"] = se.latar_tekstur(W, H, 83).convert("RGBA")
    return _CACHE["perkamen"].copy()


# ------------------------------------------------------------------ adegan

def a_hook(c):
    k = c.t / c.d
    amb = lerp(0.35, 1.0, c.p(0.0, 0.5)) * SINK * 1.25
    goy = math.sin(c.t * 38) * 5 * (1 - c.p(0.4, 0.55))
    img, d = penampang(SENJA, amb, 1.25, goyang=goy)
    se.glow(img, 540, GY - 120, 420, (255, 170, 90), 0.5)
    d = ImageDraw.Draw(img, "RGBA")
    # debu di garis tanah
    rng = random.Random(int(c.t * 12))
    for _ in range(int(26 * (1 - c.p(0.4, 0.6)))):
        x = rng.uniform(120, 960)
        r = rng.uniform(14, 40)
        d.ellipse((x - r, GY - r * 0.9 + 6, x + r, GY + r * 0.6 + 6), fill=(205, 180, 140, 150))
    for i, x in enumerate((130, 950)):
        yy = GY - 150 + 34 * ((c.t * 1.6 + i * 0.5) % 1)
        panah_turun(d, x, yy, 1.1, 1 - c.p(0.5, 0.6))
    s = 0.88 + 0.12 * back_out(c.t / 0.3)
    besar(d, (540, 405), "STASIUN PERTAMA", int(96 * s), PUTIH, stroke=10, sw=(0, 0, 0))
    besar(d, (540, 535), "KITA AMBLAS", int(140 * s), KUNING, stroke=11, sw=(0, 0, 0))
    a = c.p(0.2, 0.27) * (1 - c.p(0.76, 0.8))
    se.kartu(img, 540, 1270, "Lagi rame: berburu tiket kereta Nataru", "Desember 2026", MERAH, alpha=a, tiang=False,
             skala=skl(c, 0.2))
    e = c.p(0.86, 0.92)
    if e > 0:
        besar(d, (540, 1270), "Kok bisa?", 96, KUNING, alpha=e, stroke=9, sw=(0, 0, 0))
    if k > 0.55:
        ukuran_amblas(d, 975, c.p(0.55, 0.62) * (1 - c.p(0.8, 0.86)))
    return img


def a_semarang(c):
    kamera = se.kamera_antara(cam(JAWA, -7.0, 108.6, 1.0), cam(JAWA, -7.0, 109.9, 1.7), c.p(0.3, 0.55))
    img, d = peta_gambar(JAWA, kamera)
    xb, yb = layar(JAWA, kamera, BATAVIA)
    xs, ys = layar(JAWA, kamera, SEMARANG)
    titik(d, xb, yb, 12, TINTA)
    se.kartu(img, clamp(xb + 20, 240, 800), yb - 110, "Batavia (Jakarta)", "", COKLAT, alpha=1 - c.p(0.5, 0.56), tiang=False,
             coret=c.p(0.08, 0.2))
    g = c.p(0.2, 0.3)
    se.glow(img, xs, ys, 170, (255, 210, 110), g * (1.0 + 0.3 * math.sin(c.t * 6)))
    d = ImageDraw.Draw(img, "RGBA")
    titik(d, xs, ys, 15)
    se.kartu(img, clamp(xs, 300, 780), ys - 120, "Semarang", "kereta pertama kita", MERAH, alpha=g, tiang=False,
             skala=skl(c, 0.2))
    b = c.p(0.5, 0.57)
    if b > 0:
        se.panel(img, (110, 960, 970, 1300), alpha=b)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 1020), "17 Juni 1864", 76, (170, 30, 20), nama_font="caption", alpha=b)
        se.teks(d, (540, 1105), "Pencangkulan pertama", 52, TINTA, nama_font="judul", alpha=b)
        se.teks(d, (540, 1175), "Desa Kemijen, Semarang", 40, (90, 70, 50), alpha=b)
        se.teks(d, (540, 1240), "oleh Gubernur Jenderal Sloet van de Beele", 30, (90, 70, 50), nama_font="ui",
                alpha=c.p(0.62, 0.7))
    s0 = back_out(c.t / 0.3)
    besar(d, (540, 450), "BUKAN DI JAKARTA", int(88 * s0) + 1, KUNING, alpha=1 - c.p(0.5, 0.56), sw=(0, 0, 0))
    hdr(img, "Kereta pertama")
    return img


def a_1867(c):
    kamera = Kamera(*cam(SMG, -7.035, 110.545, 1.0 + 0.04 * c.p(0, 1)))
    img, d = peta_gambar(SMG, kamera)
    jalur = _jalur(SMG, kamera, RUTE_1867, 1)
    uj = rel_peta(d, jalur, c.p(0.28, 0.72), 10)
    for ll, nama, dx, dy, m in ((SEMARANG, "Semarang", -40, -62, 0.0), (ALASTUA, "Alastua", 110, -40, 0.42),
                                (BRUMBUNG, "Brumbung", 120, -40, 0.54), (TANGGUNG, "Tanggung", 40, 66, 0.66)):
        x, y = layar(SMG, kamera, ll)
        a = 1.0 if m == 0 else c.p(m, m + 0.06)
        if a > 0:
            titik(d, x, y, 14 if nama in ("Semarang", "Tanggung") else 9, MERAH if m in (0.0, 0.66) else TINTA)
            label(d, (x + dx, y + dy), nama, 46 if m in (0.0, 0.66) else 34, TINTA, a)
    if uj and 0.28 < c.t / c.d < 0.74:
        lokomotif(d, uj[0], uj[1] + 20, 0.5, c.t)
    s0 = back_out(c.t / 0.3)
    besar(d, (540, 430), "10 AGUSTUS 1867", int(84 * s0) + 1, (255, 235, 190), alpha=1 - c.p(0.74, 0.8))
    b = c.p(0.78, 0.85)
    if b > 0:
        besar(d, (540, 430), "CUMA ± 25 KM", int(104 * skl(c, 0.78)) + 1, KUNING, alpha=b, sw=(0, 0, 0))
    se.kartu(img, 330, 1290, "Jalur pertama dibuka", "milik NIS, perusahaan kereta swasta", HIJAU_TUA,
             alpha=c.p(0.1, 0.17), tiang=False, skala=skl(c, 0.1))
    hdr(img, "Semarang – Tanggung")
    return img


def a_kenapa(c):
    img = lanskap()
    d = ImageDraw.Draw(img, "RGBA")
    x = lerp(-150, 760, c.p(0.0, 0.6)) + 40 * c.p(0.6, 1.0)
    kereta(d, x, 1146, 1.15, c.t, n=3, karung=c.t / c.d > 0.38)
    s0 = back_out(c.t / 0.3)
    besar(d, (540, 440), "KENAPA KE TANGGUNG?", int(78 * s0) + 1, PUTIH, alpha=1 - c.p(0.27, 0.32), sw=(0, 0, 0))
    a = c.p(0.36, 0.43)
    if a > 0:
        se.panel(img, (120, 380, 960, 640), alpha=a, warna=(40, 28, 10), garis=EMAS)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 445), "bukan buat ngangkut orang", 44, (255, 235, 190), nama_font="ui", alpha=a)
        besar(d, (540, 550), "TAPI HASIL BUMI", 88, KUNING, alpha=c.p(0.46, 0.52), stroke=7)
    se.kartu(img, 300, 1300, "gula & hasil kebun", "dari pedalaman Jawa", COKLAT, alpha=c.p(0.6, 0.66), tiang=False,
             skala=skl(c, 0.6))
    se.kartu(img, 780, 1300, "→ pelabuhan Semarang", "", BIRU, alpha=c.p(0.78, 0.84), tiang=False,
             skala=skl(c, 0.78))
    hdr(img, "Buat apa?")
    return img


def a_solo(c):
    kamera = se.kamera_antara(cam(JATENG, -7.05, 110.6, 2.2), cam(JATENG, -7.42, 110.6, 1.45), c.p(0.1, 0.5))
    img, d = peta_gambar(JATENG, kamera)
    rel_peta(d, _jalur(JATENG, kamera, RUTE_1867, 1), 1.0, 8)
    uj = rel_peta(d, _jalur(JATENG, kamera, RUTE_1873, 2), c.p(0.22, 0.8), 8)
    if uj and 0.22 < c.t / c.d < 0.82:
        lokomotif(d, uj[0], uj[1] + 16, 0.42, c.t)
    for ll, nama, dx, dy, m in ((SEMARANG, "Semarang", -70, -56, 0.0), (TANGGUNG, "Tanggung", 150, -10, 0.0),
                                (SOLO, "Solo", 110, 0, 0.5), (YOGYA, "Yogyakarta", -150, -8, 0.76)):
        x, y = layar(JATENG, kamera, ll)
        a = 1.0 if m == 0 else c.p(m, m + 0.06)
        if a > 0:
            if m:
                se.glow(img, x, y, 120, (255, 220, 120), a)
                d = ImageDraw.Draw(img, "RGBA")
            titik(d, x, y, 13)
            label(d, (x + dx, y + dy), nama, 44, TINTA, a)
    s0 = back_out(c.t / 0.3)
    besar(d, (540, 430), "BELUM SEBERAPA…", int(88 * s0) + 1, KUNING, alpha=1 - c.p(0.22, 0.28), sw=(0, 0, 0))
    b = c.p(0.3, 0.37)
    if b > 0:
        besar(d, (540, 430), "1873", int(140 * skl(c, 0.3)) + 1, (255, 235, 190), alpha=b)
    se.kartu(img, 540, 1335, "Rel nyambung sampai Solo & Yogyakarta", "", HIJAU_TUA, alpha=c.p(0.8, 0.86),
             tiang=False, skala=skl(c, 0.8))
    hdr(img, "Makin panjang")
    return img


def _sepur(d, cx, y, lebar, a=1.0, warna=(70, 70, 78)):
    al = int(255 * a)
    d.rounded_rectangle((cx - lebar / 2 - 110, y, cx + lebar / 2 + 110, y + 34), 8, fill=(110, 75, 45, al),
                        outline=(60, 40, 22, al), width=3)
    for sx in (-1, 1):
        x = cx + sx * lebar / 2
        d.rectangle((x - 26, y - 12, x + 26, y), fill=warna + (al,))
        d.rectangle((x - 9, y - 58, x + 9, y - 12), fill=warna + (al,))
        d.rounded_rectangle((x - 20, y - 78, x + 20, y - 56), 6, fill=warna + (al,))
    yy = y - 120
    d.line((cx - lebar / 2, yy, cx + lebar / 2, yy), fill=(170, 30, 20, al), width=6)
    for sx in (-1, 1):
        x = cx + sx * lebar / 2
        d.polygon([(x, yy), (x - sx * 26, yy - 14), (x - sx * 26, yy + 14)], fill=(170, 30, 20, al))
        d.line((x, yy - 20, x, y - 80), fill=(170, 30, 20, al), width=3)


def a_lebar(c):
    img = perkamen()
    d = ImageDraw.Draw(img, "RGBA")
    s0 = back_out(c.t / 0.3)
    besar(d, (540, 420), "REL-NYA LEBIH LEBAR", int(80 * s0) + 1, (255, 235, 190))
    a = c.p(0.12, 0.2)
    _sepur(d, 540, 800, 1435 * 0.4, a)
    se.teks(d, (540, 635), "1.435 mm", 70, (170, 30, 20), nama_font="caption", alpha=c.p(0.25, 0.32))
    se.teks(d, (540, 880), "rel pertama, 1867", 44, TINTA, alpha=a)
    b = c.p(0.55, 0.62)
    if b > 0:
        lb = lerp(1435, 1067, c.p(0.62, 0.78)) * 0.4
        _sepur(d, 540, 1200, lb, b, (40, 60, 110))
        se.teks(d, (540, 1035), "1.067 mm", 70, (30, 60, 130), nama_font="caption", alpha=c.p(0.74, 0.8))
        se.teks(d, (540, 1280), "rel kereta kita sekarang", 44, TINTA, alpha=b)
    hdr(img, "Uniknya…")
    return img


def a_tawang(c):
    img, d = penampang(SIANG, 0, 1.15, alpha_st=lerp(1.0, 0.45, c.p(0.78, 0.9)))
    rel(d, GY + 4, 0, W, 1.0)
    s0 = back_out(c.t / 0.3)
    besar(d, (540, 420), "STASIUNNYA?", int(104 * s0) + 1, KUNING, alpha=1 - c.p(0.16, 0.22), sw=(0, 0, 0))
    se.kartu(img, 540, 460, "Stasiun Samarang", "stasiun pertama, milik NIS · Kemijen", MERAH,
             alpha=c.p(0.2, 0.27) * (1 - c.p(0.44, 0.5)), tiang=False, skala=skl(c, 0.2))
    b = c.p(0.5, 0.57)
    if b > 0:
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 410), "1914", int(130 * skl(c, 0.5)) + 1, (255, 235, 190), alpha=b)
        se.kartu(img, 540, 550, "diganti Stasiun Tawang", "", BIRU, alpha=c.p(0.58, 0.64), tiang=False,
                 skala=skl(c, 0.58))
    cap(img, 540, 830, "DIBONGKAR", c.p(0.8, 0.86), skl(c, 0.8), sudut=-10, uk=110)
    se.kartu(img, 540, 1270, "sebagian besar bangunannya", "", COKLAT, alpha=c.p(0.84, 0.9), tiang=False,
             skala=skl(c, 0.84))
    hdr(img, "Nasib stasiun pertama")
    return img


RUMAH = [(120, 0.9, (205, 190, 160), (140, 70, 50)), (960, 0.95, (190, 200, 180), (90, 90, 100)),
         (300, 0.7, (215, 180, 150), (120, 60, 45)), (790, 0.72, (200, 195, 170), (150, 80, 50)),
         (540, 0.62, (210, 200, 175), (100, 95, 105))]


def a_amblas(c):
    amb = SINK * c.p(0.08, 0.42)
    goy = math.sin(c.t * 36) * 4 * (1 - c.p(0.36, 0.44)) * c.p(0.06, 0.1)
    img, d = penampang(SENJA, amb, 1.15, alpha_st=0.92, goyang=goy)
    for i, x in enumerate((110, 970)):
        yy = GY - 140 + 34 * ((c.t * 1.6 + i * 0.5) % 1)
        panah_turun(d, x, yy, 1.0, c.p(0.06, 0.12) * (1 - c.p(0.4, 0.46)))
    s0 = back_out(c.t / 0.3)
    besar(d, (540, 420), "TANAHNYA TURUN", int(92 * s0) + 1, PUTIH, alpha=1 - c.p(0.4, 0.46), sw=(0, 0, 0))
    a = c.p(0.44, 0.5)
    if a > 0:
        besar(d, (540, 400), "AMBLAS", int(140 * skl(c, 0.44)) + 1, KUNING, alpha=a, sw=(0, 0, 0))
        ukuran_amblas(d, 975, a)
    for i, (x, s, w, at) in enumerate(RUMAH):
        m = 0.62 + i * 0.045
        rumah(d, x, GY + 16 + (10 if s < 0.8 else 0), s * skl(c, m), c.p(m, m + 0.03), w, at)
    se.kartu(img, 540, 540, "Kampung Spoorlaan, Kemijen", "sekarang permukiman warga", MERAH,
             alpha=c.p(0.82, 0.88), tiang=False, skala=skl(c, 0.82))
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
    img = lanskap()
    se.tint(img, (12, 8, 4), 0.45)
    d = ImageDraw.Draw(img, "RGBA")
    x = lerp(-200, W + 700, (c.t / c.d) * 0.9)
    kereta(d, x, 1146, 1.0, c.t, n=3, karung=False)
    a = c.p(0.02, 0.1) * (1 - c.p(0.56, 0.62))
    if a > 0:
        se.panel(img, (90, 430, 990, 900), alpha=a)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 510), "Tiap kamu naik kereta…", 56, TINTA, nama_font="judul", alpha=a)
        se.teks(d, (540, 590), "semuanya berawal dari stasiun", 40, (90, 70, 50), alpha=a)
        se.teks(d, (540, 645), "yang sekarang terkubur di Semarang", 40, (90, 70, 50), alpha=a)
        stasiun(d, 540, 870, 0.42, a, papan="")
        d.rectangle((300, 838, 780, 872), fill=(118, 84, 54, int(235 * a)))
    b = c.p(0.62, 0.7)
    if b > 0:
        m = maskot()
        if m is not None:
            loncat = abs(math.sin(c.t * 5)) * 18
            se.tempel(img, m, b, (540 - m.width // 2, int(520 - loncat)))
        lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lap)
        sk = back_out((c.t / c.d - 0.62) / 0.1)
        w2 = 380 * sk
        dl.rounded_rectangle((540 - w2, 920, 540 + w2, 1050), 40, fill=(200, 52, 44, 245))
        dl.text((540, 985), "NGOMONGIN SEJARAH", font=se.font("caption", int(56 * sk) + 1), fill=PUTIH, anchor="mm")
        dl.text((540, 1120), "Follow buat cerita berikutnya", font=se.font("ui", 46), fill=PUTIH, anchor="mm",
                stroke_width=4, stroke_fill=(0, 0, 0))
        se.tempel(img, lap, b)
    return img


ADEGAN = [
    Adegan("hook", "Stasiun kereta pertama kita, sekarang amblas. Lagi rame berburu tiket kereta buat libur Natal "
                   "dan tahun baru? Stasiun pertama di Indonesia, justru udah nggak bisa kamu datangi. Kok bisa?",
           a_hook, transisi=False),
    Adegan("semarang", "Kereta pertama kita bukan di Jakarta. Tapi di Semarang. Tujuh belas Juni delapan belas enam "
                       "puluh empat, Gubernur Jenderal Hindia Belanda mencangkul tanah pertama, di Desa Kemijen.",
           a_semarang),
    Adegan("1867", "Tiga tahun kemudian, sepuluh Agustus delapan belas enam puluh tujuh, jalurnya dibuka. Dari "
                   "Semarang ke Tanggung. Panjangnya, cuma sekitar dua puluh lima kilometer.", a_1867),
    Adegan("kenapa", "Kenapa ke Tanggung, desa kecil di pedalaman? Karena tujuannya bukan ngangkut orang. Tapi hasil "
                     "bumi. Gula dan hasil kebun, dari pedalaman Jawa ke pelabuhan Semarang.", a_kenapa),
    Adegan("solo", "Tapi ini belum seberapa. Tahun delapan belas tujuh puluh tiga, relnya udah nyambung sampai Solo "
                   "dan Yogyakarta.", a_solo, transisi=False),
    Adegan("lebar", "Uniknya, rel pertama ini lebih lebar dari rel kereta kita sekarang. Belakangan, relnya "
                    "dipersempit.", a_lebar),
    Adegan("tawang", "Terus, stasiun pertamanya? Namanya Stasiun Samarang. Tahun sembilan belas empat belas, perannya "
                     "diganti Stasiun Tawang. Sebagian besar bangunannya dibongkar.", a_tawang),
    Adegan("amblas", "Sisanya? Tanah di sana terus turun. Sekarang, sisa bangunan stasiun itu amblas sekitar dua "
                     "meter. Dan jadi permukiman warga, di Kemijen.", a_amblas, transisi=False),
    Adegan("penutup", "Jadi, tiap kamu naik kereta, ingat. Semuanya berawal dari stasiun yang sekarang terkubur di "
                      "Semarang. Follow Ngomongin Sejarah buat cerita berikutnya!", a_penutup),
]
