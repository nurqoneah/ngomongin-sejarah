"""Shorts ±88 detik: Sawit Indonesia berawal dari empat bibit di Kebun Raya Bogor (1848–1911–sekarang).

Tren pemicu: harga TBS sawit petani naik (periode 9–15 Desember 2026).
Peta ilustrasi: Afrika Barat–Samudra Hindia–Nusantara, Sumatra & Kalimantan (garis pantai disederhanakan).
Tidak menampilkan wajah tokoh: pakai kartu nama, ikon pohon sawit, tandan buah, peta.
Waktu animasi di dalam adegan pakai fraksi durasi: ctx.p(0.2, 0.5).
"""

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

import peta_data as pd
import shorts_engine as se
from shorts_engine import MERAH, PUTIH, TINTA, W, H, KUNING, Adegan, Kamera, Peta, back_out, clamp, lerp

NAMA_FILE = "sawit-empat-pohon-bogor-shorts"
SUARA = "id-ID-ArdiNeural"
KECEPATAN = "+15%"
NADA = "-2Hz"
JUDUL = "SAWIT DARI 4 POHON"

MASKOT = Path(__file__).resolve().parents[3] / "branding" / "maskot.png"
KREM_LABEL = (240, 225, 190)
DAUN = (40, 125, 55)
DAUN_TUA = (20, 75, 35)
DAUN_MUDA = (95, 170, 70)
BATANG = (120, 85, 50)
BUAH = (215, 70, 30)
BUAH_TUA = (120, 25, 15)
COKLAT = (120, 80, 45)
BIRU = (30, 70, 130)
HIJAU_TUA = (30, 110, 60)
EMAS = (240, 190, 60)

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

# pantai Afrika Barat (tidak ada di peta_data; disederhanakan), menyambung ke ASIA_AFRIKA di bujur 15
AFRIKA_BARAT = [(31, -10), (21, -17.2), (14.7, -17.5), (11, -15.6), (7.5, -13.2), (4.5, -7.6), (5.0, -2.0),
                (6.2, 2.5), (4.3, 6.0), (4.4, 8.8), (2.0, 9.8), (-1.0, 9.2), (-5.0, 11.9), (-12.0, 13.6),
                (-17.0, 11.8), (-22.5, 14.4), (-28.6, 16.4), (-34.6, 18.5), (-34.6, 16.0), (31, 16.0)]
MAURITIUS = [(-19.9, 57.4), (-20.5, 57.3), (-20.6, 57.8), (-20.0, 57.8)]

print("  menyiapkan peta Afrika-Nusantara...")
DUNIA = Peta(-22, 125, -38, 30, 28, [], [(5, 102, 2), (-1, 114, 2), (5, 10, 3)], seed=60,
             darat=pd.SEMUA + [AFRIKA_BARAT, MAURITIUS])
print("  menyiapkan peta Nusantara barat...")
NUS = Peta(94, 121, -14, 8, 140, [], [(1, 101, 1.2), (-1, 114, 1.5), (-7.2, 110, 0.6), (3.3, 98.6, 0.6)],
           seed=61, darat=pd.SEMUA)
print("  menyiapkan peta Sumatra Utara...")
DELI = Peta(95.0, 101.5, 0.0, 6.5, 420, [], [(3.0, 98.4, 0.5), (2.2, 99.0, 0.4), (4.4, 97.2, 0.5)],
            seed=62, darat=[pd.SUMATRA, pd.ASIA_AFRIKA])

AFRIKA_BRT = (6.0, -1.0)
BOGOR = (-6.60, 106.80)
MAURI = (-20.2, 57.5)
MEDAN = (3.59, 98.67)
PULAU_RAJA = (2.72, 99.60)
SUNGAI_LIPUT = (4.25, 98.0)
RUTE_LAUT = [AFRIKA_BRT, (2.0, 3.0), (-6, 8.5), (-20, 11.5), (-35, 18.0), (-36.5, 25.0), (-30, 40),
             (-22, 50.0), MAURI, (-17, 70), (-11, 92), (-7.5, 103.5), (-6.9, 105.6), BOGOR]
RUTE_DELI = [BOGOR, (-5.6, 106.2), (-3.5, 106.6), (-1.2, 105.4), (1.0, 104.4), (2.4, 101.6), (3.4, 99.6), MEDAN]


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
    """Chaikin untuk garis terbuka (se.halus menganggap poligon tertutup)."""
    for _ in range(iterasi):
        baru = [titik[0]]
        for (x0, y0), (x1, y1) in zip(titik, titik[1:]):
            baru += [(0.75 * x0 + 0.25 * x1, 0.75 * y0 + 0.25 * y1), (0.25 * x0 + 0.75 * x1, 0.25 * y0 + 0.75 * y1)]
        baru.append(titik[-1])
        titik = baru
    return titik


def _jalur(peta, kamera, titik):
    return _halus_buka([layar(peta, kamera, ll) for ll in titik], 2)


def di_dalam(lat, lon, poli):
    """Ray casting: apakah (lat, lon) di dalam poligon (lat, lon)."""
    ada = False
    n = len(poli)
    for i in range(n):
        y0, x0 = poli[i]
        y1, x1 = poli[(i + 1) % n]
        if (y0 > lat) != (y1 > lat):
            xc = x0 + (lat - y0) * (x1 - x0) / (y1 - y0)
            if lon < xc:
                ada = not ada
    return ada


def titik_acak(poli, n, seed, margin=0.25):
    rng = random.Random(seed)
    lats = [p[0] for p in poli]
    lons = [p[1] for p in poli]
    out = []
    coba = 0
    while len(out) < n and coba < n * 60:
        coba += 1
        la = rng.uniform(min(lats), max(lats))
        lo = rng.uniform(min(lons), max(lons))
        if all(di_dalam(la + dy, lo + dx, poli) for dy, dx in ((0, 0), (margin, 0), (-margin, 0), (0, margin), (0, -margin))):
            out.append((la, lo, rng.random()))
    return out


# kebun sawit sekarang (ilustratif): titik acak di Sumatra & Kalimantan, urut dari dekat Deli/Bogor
KEBUN_SUM = sorted(titik_acak(pd.SUMATRA, 170, 7), key=lambda p: (p[0] - 3.0) ** 2 + (p[1] - 99.0) ** 2)
KEBUN_KAL = sorted(titik_acak(pd.KALIMANTAN, 150, 8, 0.4), key=lambda p: (p[0] + 1.5) ** 2 + (p[1] - 111.5) ** 2)


def pohon_sawit(d, x, y, s=1.0, alpha=1.0, t=0.0, buah=True, warna=DAUN, tinggi=1.0):
    """Pohon kelapa sawit ilustrasi: batang bersisik + pelepah melengkung + tandan buah. (x, y) = pangkal."""
    if alpha <= 0.01 or s <= 0.01:
        return
    a = int(255 * alpha)
    tb = 230 * s * tinggi
    lb = 26 * s
    puncak = (x + 6 * s * math.sin(t * 1.3), y - tb)
    d.polygon([(x - lb, y), (x + lb, y), (puncak[0] + lb * 0.7, puncak[1]), (puncak[0] - lb * 0.7, puncak[1])],
              fill=BATANG + (a,), outline=(60, 40, 22, a))
    # sisik pangkal pelepah
    n = max(3, int(tb / (22 * s)))
    for i in range(n):
        k = i / n
        cx = lerp(x, puncak[0], k)
        cy = lerp(y, puncak[1], k) - 6 * s
        w = lerp(lb, lb * 0.7, k)
        d.line((cx - w * 0.9, cy, cx, cy + 10 * s, cx + w * 0.9, cy), fill=(80, 55, 30, a), width=max(1, int(3 * s)))
    px, py = puncak
    kib = math.sin(t * 2.0) * 0.05
    # pelepah: 11 arah, dari belakang ke depan
    sudut = [-170, -150, -128, -105, -80, -55, -32, -12, 8, 160 + 25, -190 + 20]
    for j, sd in enumerate(sudut):
        rad = math.radians(sd) + kib * (1 if j % 2 else -1)
        L = (170 + 30 * ((j * 37) % 3)) * s
        titik = []
        for m in range(9):
            u = m / 8
            # melengkung ke bawah karena berat
            xx = px + math.cos(rad) * L * u
            yy = py + math.sin(rad) * L * u + (u ** 2) * 95 * s
            titik.append((xx, yy))
        warna_p = warna if j % 3 else DAUN_TUA
        d.line(titik, fill=warna_p + (a,), width=max(2, int(7 * s)), joint="curve")
        # anak daun
        for m in range(1, 8):
            (x0, y0), (x1, y1) = titik[m], titik[m + 1]
            dx, dy = x1 - x0, y1 - y0
            nn = math.hypot(dx, dy) or 1
            nx, ny = -dy / nn, dx / nn
            ld = 30 * s * (1 - m / 10)
            for sg in (1, -1):
                d.line((x0, y0, x0 + nx * ld * sg + dx * 0.4, y0 + ny * ld * sg + dy * 0.4 + 8 * s),
                       fill=warna_p + (a,), width=max(1, int(4 * s)))
    if buah:
        rng = random.Random(3)
        for sx in (-1, 1):
            bx, by = px + sx * 26 * s, py + 26 * s
            for _ in range(14):
                ox, oy = rng.uniform(-18, 18) * s, rng.uniform(-14, 18) * s
                r = 8 * s
                d.ellipse((bx + ox - r, by + oy - r, bx + ox + r, by + oy + r), fill=BUAH + (a,),
                          outline=BUAH_TUA + (a,), width=max(1, int(2 * s)))


def sawit_mini(d, x, y, s=1.0, alpha=1.0):
    """Ikon sawit kecil untuk titik kebun di peta."""
    if alpha <= 0.01 or s <= 0.01:
        return
    a = int(255 * alpha)
    d.line((x, y, x, y - 16 * s), fill=BATANG + (a,), width=max(2, int(4 * s)))
    for sd in (-160, -120, -60, -20, -90):
        r = math.radians(sd)
        d.line((x, y - 16 * s, x + math.cos(r) * 18 * s, y - 16 * s + math.sin(r) * 12 * s + 5 * s),
               fill=DAUN + (a,), width=max(2, int(4 * s)))


def tandan(d, x, y, s=1.0, alpha=1.0, seed=4):
    """Tandan buah segar (TBS) besar."""
    if alpha <= 0.01 or s <= 0.01:
        return
    a = int(255 * alpha)
    rng = random.Random(seed)
    d.ellipse((x - 80 * s, y - 95 * s, x + 80 * s, y + 95 * s), fill=(90, 30, 15, a))
    for _ in range(70):
        ang = rng.uniform(0, math.tau)
        rr = math.sqrt(rng.random())
        ox, oy = math.cos(ang) * 70 * s * rr, math.sin(ang) * 85 * s * rr
        r = 15 * s
        warna = BUAH if rng.random() < 0.7 else (60, 20, 15)
        d.ellipse((x + ox - r, y + oy - r, x + ox + r, y + oy + r), fill=warna + (a,), outline=BUAH_TUA + (a,),
                  width=max(1, int(2 * s)))
        d.ellipse((x + ox - r * 0.5, y + oy - r * 0.6, x + ox - r * 0.05, y + oy - r * 0.15), fill=(255, 170, 110, a))
    d.line((x, y - 95 * s, x + 6 * s, y - 135 * s), fill=(90, 70, 35, a), width=max(2, int(10 * s)))


def kebun_di_peta(d, peta, kamera, titik, k, s=1.0, alpha=1.0):
    n = int(len(titik) * clamp(k))
    for i, (la, lo, r) in enumerate(titik[:n]):
        x, y = layar(peta, kamera, (la, lo))
        muncul = clamp((k * len(titik) - i) / 6)
        sawit_mini(d, x, y, s * (0.8 + 0.4 * r) * back_out(muncul), alpha)


def cap(img, cx, cy, isi, alpha=1.0, skala=1.0, sudut=-12, warna=(200, 30, 25), uk=96):
    """Stempel miring."""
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


_TAMAN = None
_JALAN = None


def taman():
    """Latar Kebun Raya: rumput hijau bertekstur."""
    global _TAMAN
    if _TAMAN is None:
        _TAMAN = se.latar_tekstur(W, H, 71, warna=(120, 150, 85), bukit=[(200, 500, 400, 200), (900, 450, 380, 180)])
    return _TAMAN.copy().convert("RGBA")


def jalan_deli():
    """Latar jalan tanah di perkebunan tembakau."""
    global _JALAN
    if _JALAN is None:
        img = se.latar_tekstur(W, H, 72, warna=(150, 160, 95))
        d = ImageDraw.Draw(img)
        d.polygon([(470, 380), (610, 380), (1000, H), (80, H)], fill=(196, 160, 110))
        for i in range(10):
            y = 420 + i * 120
            d.line((540 - 3, y, 540 + 3, y + 40), fill=(170, 135, 90), width=4)
        _JALAN = img
    return _JALAN.copy().convert("RGBA")


def tembakau(d, x, y, s=1.0, alpha=1.0):
    a = int(255 * alpha)
    d.line((x, y, x, y - 50 * s), fill=(70, 110, 40, a), width=max(2, int(4 * s)))
    for i in range(3):
        yy = y - 12 * s - i * 14 * s
        w = (26 - i * 6) * s
        d.ellipse((x - w - 4 * s, yy - 7 * s, x - 2 * s, yy + 7 * s), fill=(110, 160, 60, a))
        d.ellipse((x + 2 * s, yy - 7 * s, x + w + 4 * s, yy + 7 * s), fill=(110, 160, 60, a))


# ------------------------------------------------------------------ adegan

def a_hook(c):
    kamera = Kamera(*cam(NUS, -3.6, 106.4, 0.86 + 0.04 * c.p(0, 1)))
    img, d = peta_gambar(NUS, kamera, 0.35)
    k = 0.45 + 0.55 * c.p(0, 0.75)
    kebun_di_peta(d, NUS, kamera, KEBUN_SUM, k, 1.5)
    kebun_di_peta(d, NUS, kamera, KEBUN_KAL, k, 1.5)
    xb, yb = layar(NUS, kamera, BOGOR)
    se.glow(img, xb, yb, 230, (255, 210, 110), 1.4 + 0.25 * math.sin(c.t * 5))
    d = ImageDraw.Draw(img, "RGBA")
    # empat pohon besar di Bogor
    for i, dx in enumerate((-150, -50, 50, 150)):
        pohon_sawit(d, xb + dx, yb + 30 + (i % 2) * 14, 0.62, 1.0, t=c.t + i, buah=True)
    label(d, (xb + 250, yb + 20), "Bogor", 50, TINTA)
    s = 0.88 + 0.12 * back_out(c.t / 0.3)
    besar(d, (540, 470), "SEMUA DARI", int(104 * s), PUTIH, stroke=10, sw=(0, 0, 0))
    besar(d, (540, 600), "4 POHON", int(150 * s), KUNING, stroke=11, sw=(0, 0, 0))
    a = c.p(0.12, 0.2) * (1 - c.p(0.56, 0.6))
    se.kartu(img, 540, 800, "Lagi rame: harga TBS sawit naik", "Desember 2026", MERAH, alpha=a, tiang=False,
             skala=skl(c, 0.12))
    e = c.p(0.72, 0.8)
    if e > 0:
        besar(d, (540, 800), "Sekarang di mana?", 72, KUNING, alpha=e, stroke=8, sw=(0, 0, 0))
    return img


def a_afrika(c):
    k = c.p(0.12, 0.95)
    lat = lerp(2.0, -14.0, c.p(0.1, 0.5))
    lat = lerp(lat, -8.0, c.p(0.6, 0.95))
    lon = lerp(1.5, 45.0, c.p(0.1, 0.5))
    lon = lerp(lon, 92.0, c.p(0.5, 0.95))
    kamera = Kamera(*cam(DUNIA, lat, lon, 1.02))
    img, d = peta_gambar(DUNIA, kamera)
    jalur = _jalur(DUNIA, kamera, RUTE_LAUT)
    uj = se.garis_putus(d, jalur, k, (200, 52, 44), tebal=7)
    if uj and k < 0.99:
        se.glow(img, uj[0], uj[1], 70, (255, 230, 150), 1.2)
        d = ImageDraw.Draw(img, "RGBA")
        sawit_mini(d, uj[0], uj[1] - 10, 2.4, 1.0)
    xa, ya = layar(DUNIA, kamera, AFRIKA_BRT)
    for i, (dx, dy) in enumerate(((-120, 60), (-40, 110), (60, 70), (140, 130))):
        pohon_sawit(d, xa + dx, ya - 70 + dy * 0.3, 0.38, 1.0, t=c.t + i, buah=True)
    label(d, (xa + 10, ya - 230), "Afrika Barat", 46, TINTA)
    se.kartu(img, 540, 1050, "Sawit: tanaman asli Afrika Barat", "bukan asli Nusantara", HIJAU_TUA,
             alpha=c.p(0.02, 0.08) * (1 - c.p(0.4, 0.45)), tiang=False, skala=skl(c, 0.02))
    xm, ym = layar(DUNIA, kamera, MAURI)
    if -50 < xm < W + 50:
        d.ellipse((xm - 11, ym - 11, xm + 11, ym + 11), fill=MERAH + (255,), outline=PUTIH + (255,), width=3)
        label(d, (xm, ym + 50), "Mauritius", 40, TINTA, c.p(0.45, 0.55))
    xb, yb = layar(DUNIA, kamera, BOGOR)
    if -50 < xb < W + 50:
        d.ellipse((xb - 12, yb - 12, xb + 12, yb + 12), fill=MERAH + (255,), outline=PUTIH + (255,), width=3)
        label(d, (xb - 60, yb - 50), "Bogor", 44, TINTA, c.p(0.85, 0.92))
    hdr(img, "Dari Afrika ke Jawa")
    return img


def a_1848(c):
    img = taman()
    d = ImageDraw.Draw(img, "RGBA")
    s0 = back_out(c.t / 0.3)
    besar(d, (540, 450), "1848", int(140 * s0) + 1, (255, 235, 190))
    # empat bibit kecil tumbuh pelan
    for i, x in enumerate((240, 440, 640, 840)):
        m = 0.12 + i * 0.07
        a = c.p(m, m + 0.05)
        pohon_sawit(d, x, 1150, 0.42 * skl(c, m), a, t=c.t + i, buah=False, warna=DAUN_MUDA, tinggi=0.6)
    se.kartu(img, 540, 650, "Kebun Raya Bogor", "dulu: 's Lands Plantentuin, Buitenzorg", HIJAU_TUA,
             alpha=c.p(0.05, 0.12), tiang=False, skala=skl(c, 0.05))
    se.kartu(img, 300, 1280, "2 dari Mauritius", "", BIRU, alpha=c.p(0.5, 0.57), tiang=False, skala=skl(c, 0.5))
    se.kartu(img, 780, 1280, "2 dari Amsterdam", "", MERAH, alpha=c.p(0.68, 0.75), tiang=False, skala=skl(c, 0.68))
    hdr(img, "Empat bibit tiba")
    return img


def a_hias(c):
    img = taman()
    d = ImageDraw.Draw(img, "RGBA")
    g = c.p(0.0, 0.35)
    for i, x in enumerate((240, 440, 640, 840)):
        pohon_sawit(d, x, 1200, lerp(0.42, 0.6, g), 1.0, t=c.t + i, buah=g > 0.6, tinggi=lerp(0.6, 1.0, g))
    s0 = back_out(c.t / 0.3)
    besar(d, (540, 450), "1853", int(130 * s0) + 1, (255, 235, 190), alpha=1 - c.p(0.4, 0.45))
    se.kartu(img, 540, 580, "Mulai berbuah", "5 tahun setelah ditanam", HIJAU_TUA,
             alpha=c.p(0.12, 0.2) * (1 - c.p(0.4, 0.45)), tiang=False, skala=skl(c, 0.12))
    a = c.p(0.5, 0.58)
    if a > 0:
        se.panel(img, (150, 400, 930, 640), alpha=a, warna=(40, 28, 10), garis=EMAS)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 470), "dianggap cuma…", 44, (255, 235, 190), nama_font="ui", alpha=a)
        besar(d, (540, 560), "TANAMAN HIAS", 92, KUNING, alpha=a, stroke=7)
    hdr(img, "Kebun Raya Bogor")
    return img


def a_deli(c):
    if c.t / c.d < 0.42:
        kamera = Kamera(*cam(NUS, -1.2, 102.8, 0.65 + 0.03 * c.p(0, 0.4)))
        img, d = peta_gambar(NUS, kamera)
        jalur = _jalur(NUS, kamera, RUTE_DELI)
        se.garis_putus(d, jalur, c.p(0.04, 0.32), (200, 52, 44), tebal=8)
        xb, yb = layar(NUS, kamera, BOGOR)
        d.ellipse((xb - 12, yb - 12, xb + 12, yb + 12), fill=MERAH + (255,), outline=PUTIH + (255,), width=3)
        label(d, (xb - 20, yb - 50), "Bogor", 42)
        xm, ym = layar(NUS, kamera, MEDAN)
        d.ellipse((xm - 12, ym - 12, xm + 12, ym + 12), fill=MERAH + (255,), outline=PUTIH + (255,), width=3)
        label(d, (xm + 90, ym - 30), "Deli", 48, TINTA, c.p(0.2, 0.3))
        se.kartu(img, 380, 1250, "Biji sawit dibawa ke Sumatra Timur", "", COKLAT, alpha=c.p(0.05, 0.12),
                 tiang=False, skala=skl(c, 0.05))
        hdr(img, "1870-an")
        return img
    img = jalan_deli()
    d = ImageDraw.Draw(img, "RGBA")
    # tembakau di kiri-kanan, sawit berjajar di tepi jalan (perspektif)
    rng = random.Random(9)
    for i in range(40):
        x = rng.choice((rng.uniform(20, 300), rng.uniform(780, 1060)))
        y = rng.uniform(560, 1340)
        tembakau(d, x, y, 0.6 + (y - 560) / 900, 1.0)
    jajar = [(0.0, 470, 380), (0.18, 420, 560), (0.36, 345, 820), (0.54, 230, 1220)]
    for j, (m, xl, y) in enumerate(jajar):
        s = 0.16 + (y - 380) / 1000
        a = c.p(0.45 + m * 0.3, 0.5 + m * 0.3)
        pohon_sawit(d, xl - (y - 380) * 0.05, y, s, a, t=c.t + j, buah=False)
        pohon_sawit(d, W - xl + (y - 380) * 0.05, y, s, a, t=c.t + j + 2, buah=False)
    se.kartu(img, 540, 470, "Ditanam di pinggir jalan", "kebun tembakau Deli", HIJAU_TUA, alpha=c.p(0.5, 0.57),
             tiang=False, skala=skl(c, 0.5))
    a = c.p(0.75, 0.82)
    if a > 0:
        cap(img, 540, 700, "BUAT HIASAN", a, skl(c, 0.75), sudut=-8, warna=(200, 40, 30), uk=80)
    hdr(img, "Deli, Sumatra Timur · 1870-an")
    return img


def a_hallet(c):
    img = jalan_deli()
    se.tint(img, (12, 8, 4), 0.55)
    d = ImageDraw.Draw(img, "RGBA")
    s0 = back_out(c.t / 0.3)
    besar(d, (540, 450), "TAPI…", int(130 * s0) + 1, KUNING, alpha=1 - c.p(0.18, 0.24))
    se.kartu(img, 540, 560, "Adrien Hallet", "pengusaha Belgia", MERAH, alpha=c.p(0.22, 0.3), tiang=False,
             skala=skl(c, 0.22))
    # perbandingan tandan: Afrika vs Sumatra
    a = c.p(0.42, 0.5)
    if a > 0:
        se.panel(img, (90, 680, 990, 1330), alpha=a)
        d = ImageDraw.Draw(img, "RGBA")
        tandan(d, 300, 960, 0.7, a, seed=2)
        tandan(d, 760, 950, 0.7 + 0.45 * c.p(0.55, 0.7), a, seed=5)
        se.teks(d, (300, 1200), "di Afrika", 46, (90, 60, 40), alpha=a)
        se.teks(d, (760, 1200), "di Sumatra", 46, (170, 30, 20), alpha=a)
        se.teks(d, (540, 760), "buahnya lebih lebat!", 48, TINTA, nama_font="judul", alpha=c.p(0.62, 0.7))
        se.teks(d, (540, 1270), "(yang dia lihat sendiri)", 30, (90, 70, 50), nama_font="ui", alpha=a)
    hdr(img, "Bagian paling gila-nya")
    return img


def a_1911(c):
    kamera = Kamera(*cam(DELI, 3.4, 98.8, 0.88 + 0.04 * c.p(0, 1)))
    img, d = peta_gambar(DELI, kamera)
    s0 = back_out(c.t / 0.3)
    besar(d, (540, 450), "1911", int(140 * s0) + 1, (255, 235, 190))
    for i, (ll, nama, dx, dy, m) in enumerate(((PULAU_RAJA, "Pulau Raja, Asahan", 0, -125, 0.2),
                                               (SUNGAI_LIPUT, "Sungai Liput, Aceh", 40, 125, 0.42))):
        x, y = layar(DELI, kamera, ll)
        se.glow(img, x, y, 150, (255, 220, 120), c.p(m, m + 0.08))
        d = ImageDraw.Draw(img, "RGBA")
        rng = random.Random(i)
        for j in range(26):
            ox, oy = rng.uniform(-120, 120), rng.uniform(-80, 80)
            mm = m + j * 0.006
            sawit_mini(d, x + ox, y + oy, 1.5 * back_out(c.p(mm, mm + 0.04)), c.p(mm, mm + 0.02))
        label(d, (x + dx, y + dy), nama, 40, TINTA, c.p(m + 0.04, m + 0.1))
    se.kartu(img, 540, 1030, "Kebun sawit komersial pertama", "di Hindia Belanda", MERAH, alpha=c.p(0.62, 0.7),
             tiang=False, skala=skl(c, 0.62))
    xm, ym = layar(DELI, kamera, MEDAN)
    d.ellipse((xm - 10, ym - 10, xm + 10, ym + 10), fill=TINTA + (255,), outline=PUTIH + (255,), width=3)
    label(d, (xm - 40, ym - 40), "Medan", 36)
    hdr(img, "Sumatra Timur & Aceh")
    return img


def a_meledak(c):
    kamera = se.kamera_antara(cam(NUS, 1.5, 101.0, 1.2), cam(NUS, -2.0, 108.0, 0.74), c.p(0.0, 0.5))
    img, d = peta_gambar(NUS, kamera)
    kebun_di_peta(d, NUS, kamera, KEBUN_SUM, c.p(0.0, 0.45), 1.5)
    kebun_di_peta(d, NUS, kamera, KEBUN_KAL, c.p(0.3, 0.7), 1.5)
    a = c.p(0.04, 0.1) * (1 - c.p(0.45, 0.5))
    se.kartu(img, 540, 470, "Menyebar ke seluruh Sumatra", "lalu Kalimantan", HIJAU_TUA, alpha=a, tiang=False,
             skala=skl(c, 0.04))
    b = c.p(0.52, 0.6)
    if b > 0:
        se.panel(img, (100, 420, 980, 640), alpha=b, warna=(200, 52, 44), garis=(120, 20, 16))
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 480), "SEKARANG INDONESIA", 40, (255, 235, 200), nama_font="ui", alpha=b)
        besar(d, (540, 565), "PRODUSEN NO. 1 DUNIA", 70, PUTIH, alpha=b, stroke=6, sw=(80, 15, 10))
    for i, (isi, x, m) in enumerate((("minyak goreng", 260, 0.72), ("sabun", 560, 0.8), ("cokelat", 820, 0.88))):
        se.kartu(img, x, 1290, isi, "", COKLAT, alpha=c.p(m, m + 0.05), tiang=False, skala=skl(c, m))
    hdr(img, "Dari 1911 sampai sekarang")
    return img


def a_nasib(c):
    img = taman()
    se.tint(img, (12, 8, 4), 0.45 * c.p(0.2, 0.4))
    d = ImageDraw.Draw(img, "RGBA")
    mati = c.p(0.22, 0.42)
    for i, x in enumerate((240, 440, 640, 840)):
        if mati < 1:
            pohon_sawit(d, x, 1150, 0.55, 1 - mati, t=c.t + i, buah=False,
                        warna=se.lerp_rgb(DAUN, (140, 120, 70), mati))
        # tunggul
        a = int(255 * mati)
        d.polygon([(x - 26, 1150), (x + 26, 1150), (x + 20, 1090), (x - 20, 1080)], fill=BATANG + (a,),
                  outline=(60, 40, 22, a))
    s0 = back_out(c.t / 0.3)
    besar(d, (540, 450), "4 POHON INDUK?", int(96 * s0) + 1, KUNING, alpha=1 - c.p(0.24, 0.3), sw=(0, 0, 0))
    a = c.p(0.26, 0.34)
    if a > 0:
        besar(d, (540, 450), "SUDAH MATI", 120, (255, 235, 190), alpha=a * (1 - c.p(0.55, 0.6)))
        se.kartu(img, 540, 600, "dimakan usia", "± akhir 1980-an", COKLAT, alpha=a * (1 - c.p(0.55, 0.6)),
                 tiang=False, skala=skl(c, 0.26))
    b = c.p(0.58, 0.66)
    if b > 0:
        for i, x in enumerate((140, 340, 540, 740, 940)):
            m = 0.6 + i * 0.04
            pohon_sawit(d, x, 1300, 0.22 * skl(c, m), c.p(m, m + 0.03), t=c.t + i, buah=False, warna=DAUN_MUDA,
                        tinggi=0.6)
        besar(d, (540, 450), "KETURUNANNYA", 96, PUTIH, alpha=b)
        se.kartu(img, 540, 600, "DURA DELI", "masih dipakai buat bibit unggul", HIJAU_TUA, alpha=b, tiang=False,
                 skala=skl(c, 0.58))
    hdr(img, "Nasib empat pohon")
    return img


_MASKOT = None


def maskot():
    global _MASKOT
    if _MASKOT is None and MASKOT.exists():
        m = Image.open(MASKOT).convert("RGBA").crop((140, 90, 940, 870))
        _MASKOT = m.resize((380, int(380 * m.height / m.width)), Image.LANCZOS)
    return _MASKOT


def a_penutup(c):
    kamera = Kamera(*cam(NUS, -3.6, 106.4, 0.9))
    img, d = peta_gambar(NUS, kamera, 0.6)
    kebun_di_peta(d, NUS, kamera, KEBUN_SUM, 1.0, 1.0, 0.5)
    kebun_di_peta(d, NUS, kamera, KEBUN_KAL, 1.0, 1.0, 0.5)
    a = c.p(0.02, 0.1) * (1 - c.p(0.6, 0.66))
    if a > 0:
        se.panel(img, (90, 470, 990, 1080), alpha=a)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 555), "Industri raksasa", 56, TINTA, nama_font="judul", alpha=a)
        se.teks(d, (540, 620), "bisa berawal dari empat bibit kecil", 36, (90, 70, 50), alpha=a)
        for i, x in enumerate((300, 460, 620, 780)):
            pohon_sawit(d, x, 960, 0.3, a, t=c.t + i, buah=False, tinggi=0.7)
        se.teks(d, (540, 1020), "4 → jutaan hektare", 50, (170, 30, 20), nama_font="caption", alpha=a)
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
    Adegan("hook", "Sawit kita berawal dari empat pohon. Lagi rame harga sawit naik? Kebun sawit di Indonesia, "
                   "ternyata berawal dari empat bibit di Bogor. Terus, empat pohon itu sekarang di mana?",
           a_hook, transisi=False),
    Adegan("afrika", "Sawit itu bukan tanaman asli kita. Kampung halamannya di Afrika Barat. Bibitnya dibawa "
                     "orang Eropa, nyebrang samudra, lewat Mauritius, sampai ke Jawa.", a_afrika),
    Adegan("1848", "Tahun delapan belas empat puluh delapan, empat bibit sawit ditanam di Kebun Raya Bogor. "
                   "Dua dari Mauritius, dua dari Amsterdam.", a_1848),
    Adegan("hias", "Lima tahun kemudian, pohonnya mulai berbuah. Tapi waktu itu, sawit dianggap cuma tanaman hias.",
           a_hias),
    Adegan("deli", "Bijinya lalu dibawa ke Deli, Sumatra Timur. Di kebun tembakau, sawit ditanam berjajar di "
                   "pinggir jalan. Buat hiasan!", a_deli),
    Adegan("hallet", "Tapi bagian paling gila-nya: seorang pengusaha Belgia, Adrien Hallet, lihat sawit hias di "
                     "Sumatra itu. Buahnya lebih lebat daripada sawit di Afrika, kampung asalnya sendiri.",
           a_hallet, transisi=False),
    Adegan("1911", "Tahun sembilan belas sebelas, dia buka kebun sawit komersial pertama, di Pulau Raja, Asahan, "
                   "dan Sungai Liput, Aceh.", a_1911),
    Adegan("meledak", "Dari situ, sawit menyebar ke seluruh Sumatra, lalu Kalimantan. Sekarang, Indonesia produsen "
                      "sawit terbesar di dunia. Ada di minyak goreng, sabun, sampai cokelat.", a_meledak),
    Adegan("nasib", "Terus, empat pohon induk di Bogor itu? Sudah mati, dimakan usia. Tapi keturunannya, Dura Deli, "
                    "masih dipakai buat bibit unggul sampai sekarang.", a_nasib, transisi=False),
    Adegan("penutup", "Jadi, industri raksasa bisa berawal dari empat bibit kecil. Follow Ngomongin Sejarah buat "
                      "cerita berikutnya!", a_penutup),
]
