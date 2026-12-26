"""Shorts ±90 detik: Smong, satu kata yang menyelamatkan Pulau Simeulue (1907-2004).

Tren pemicu: peringatan 22 tahun tsunami Aceh, 26 Desember 2026.
Desa, ombak, bukit, dan orang adalah ilustrasi (korban tidak digambarkan). Tanpa wajah tokoh.
Waktu animasi memakai waktu kata dari TTS: w(c, "kata") = detik kata itu mulai diucapkan.
"""

import hashlib
import json
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import shorts_engine as se
from shorts_engine import MERAH, PUTIH, TINTA, W, H, KUNING, Adegan, Peta, back_out, clamp, lerp

NAMA_FILE = "smong-simeulue-shorts"
SUARA = "id-ID-ArdiNeural"
KECEPATAN = "+15%"
NADA = "-2Hz"
JUDUL = "SATU KATA PENYELAMAT"

MASKOT = Path(__file__).resolve().parents[3] / "branding" / "maskot.png"
KREM = (250, 238, 205)
BIRU = (30, 70, 130)
HIJAU_TUA = (30, 110, 60)
MERAH_CAP = (200, 30, 25)
TERANG = (255, 235, 190)
EMAS = (232, 180, 60)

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
    if ekor:
        d.polygon([(ex - 16 * s, cy + lh / 2 - 3), (ex + 16 * s, cy + lh / 2 - 3), (ex + ekor * 10 * s, cy + lh / 2 + 34 * s)],
                  fill=warna + (245,), outline=(60, 40, 25, 255))
        d.line((ex - 13 * s, cy + lh / 2 - 3, ex + 13 * s, cy + lh / 2 - 3), fill=warna + (255,), width=6)
    d.text((cx, cy), isi, font=f, fill=tinta, anchor="mm")
    se.tempel(img, lap, alpha)


# ------------------------------------------------------------------ sinkron ke kata

_WAKTU = {}


def w(c, kata, ke=1):
    """Detik lokal saat `kata` (awalan, huruf kecil) ke-n mulai diucapkan di adegan ini."""
    i = ADEGAN.index(c.adegan)
    if i not in _WAKTU:
        js = Path(__file__).parent / "_cache" / f"{i:02}-{c.adegan.nama}.json"
        _WAKTU[i] = json.loads(js.read_text(encoding="utf-8"))["kata"]
    n = 0
    for k in _WAKTU[i]:
        if k["teks"].lower().startswith(kata):
            n += 1
            if n == ke:
                return k["mulai"]
    raise ValueError(f"kata {kata!r} ke-{ke} tidak ada di adegan {c.adegan.nama}")


def pw(c, mulai, lama=0.25):
    return se.prog(c.t, mulai - 0.05, mulai - 0.05 + lama)


def sk(c, mulai, lama=0.35):
    return back_out((c.t - mulai + 0.05) / lama)


_MASKOT = None


def maskot():
    global _MASKOT
    if _MASKOT is None and MASKOT.exists():
        m = Image.open(MASKOT).convert("RGBA").crop((140, 90, 940, 870))
        _MASKOT = m.resize((380, int(380 * m.height / m.width)), Image.LANCZOS)
    return _MASKOT


_HALO = {}


def _glow_halus(img, x, y, r, warna=(255, 220, 120), kuat=1.0):
    """Cahaya radial tanpa garis tepi (pengganti se.glow yang bertingkat)."""
    if r < 2 or kuat <= .01:
        return
    n = 256
    if "a" not in _HALO:
        yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
        q = np.sqrt((xx - n / 2 + .5) ** 2 + (yy - n / 2 + .5) ** 2) / (n / 2)
        _HALO["a"] = np.clip(1 - q, 0, 1) ** 1.6
    a = Image.fromarray(np.clip(_HALO["a"] * 200 * kuat, 0, 255).astype(np.uint8)).resize((int(2 * r), int(2 * r)), Image.BICUBIC)
    lap = Image.new("RGBA", img.size, tuple(warna) + (0,))
    m = Image.new("L", img.size, 0)
    m.paste(a, (int(x - r), int(y - r)))
    lap.putalpha(m)
    img.alpha_composite(lap)


se.glow = _glow_halus


# ------------------------------------------------------------------ peta

print("  menyiapkan peta Aceh & Simeulue...")
SUMATRA = [(5.57, 95.22), (5.20, 95.24), (4.64, 95.57), (4.14, 96.12), (3.72, 96.82), (3.25, 97.17), (2.90, 97.45),
           (2.28, 97.78), (1.74, 98.76), (0.90, 98.95), (0.2, 99.2), (-1.0, 100.2), (-1.0, 103.0), (1.5, 102.0),
           (2.9, 100.2), (3.80, 98.72), (4.25, 98.28), (4.55, 98.05), (5.00, 97.80), (5.26, 97.45), (5.18, 97.12),
           (5.26, 96.70), (5.38, 95.98), (5.62, 95.62), (5.66, 95.40)]
SIMEULUE = [(2.94, 95.70), (2.87, 95.88), (2.68, 96.03), (2.63, 96.22), (2.50, 96.42), (2.37, 96.52), (2.31, 96.42),
            (2.43, 96.20), (2.50, 96.00), (2.62, 95.85), (2.77, 95.72)]
NIAS = [(1.52, 97.33), (1.30, 97.68), (0.90, 97.97), (0.56, 97.95), (0.58, 97.72), (1.00, 97.42), (1.40, 97.08)]


class PetaCache(Peta):
    """Peta yang rasternya disimpan di _cache supaya pratinjau & render tidak menggambar ulang."""

    def _render(self):
        sidik = repr((self.lon0, self.lon1, self.lat0, self.lat1, self.skala, self.gunung, self.seed, self.darat))
        f = Path(__file__).parent / "_cache" / f"peta-{hashlib.md5(sidik.encode()).hexdigest()[:10]}.png"
        if f.exists():
            return Image.open(f).convert("RGB")
        img = super()._render()
        f.parent.mkdir(exist_ok=True)
        img.save(f, compress_level=1)
        return img


ACEH = PetaCache(92.8, 99.4, 0.0, 7.4, 330, [], [(4.6, 96.6, .6), (3.9, 97.4, .6), (3.0, 98.2, .6)], seed=71,
            darat=[SUMATRA, SIMEULUE, NIAS])
SIM = PetaCache(95.0, 97.0, 1.9, 4.1, 1050, [], [(2.62, 96.05, .12), (2.75, 95.85, .08)], seed=72, darat=[SIMEULUE, SUMATRA])
EPI, LANGI, BANDA, SINABANG = (3.316, 95.854), (2.85, 95.77), (5.55, 95.33), (2.47, 96.38)


def denyut(img, x, y, t, kuat=1.0, warna=(230, 50, 40), n=3, rmax=420):
    """Lingkaran getaran gempa."""
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    for i in range(n):
        f = (t * .7 + i / n) % 1
        r = 20 + rmax * f
        d.ellipse((x - r, y - r, x + r, y + r), outline=warna + (int(230 * (1 - f) * kuat),), width=9)
    img.alpha_composite(lap)


# ------------------------------------------------------------------ desa pantai (penampang samping)

BUKIT = [(-20, 640), (90, 610), (200, 690), (300, 830), (380, 1000), (450, 1130)]
TANAH = BUKIT + [(560, 1160), (900, 1175), (1000, 1230), (1100, 1330)]
RUMAH = [(520, 1158, .8, (176, 92, 60)), (640, 1166, .95, (90, 128, 150)), (770, 1172, .85, (190, 150, 80)),
         (890, 1176, .9, (130, 104, 140))]


def y_tanah(x):
    for (x0, y0), (x1, y1) in zip(TANAH, TANAH[1:]):
        if x0 <= x <= x1:
            return lerp(y0, y1, (x - x0) / (x1 - x0))
    return TANAH[-1][1]


def orang(d, x, y, s=1.0, warna=MERAH, t=0.0, lari=False, tua=False):
    """Orang-orangan sederhana tanpa wajah; y = kaki."""
    yy = y - (abs(math.sin(t * 11 + x)) * 10 * s if lari else 0)
    k = math.sin(t * 11 + x) * 11 * s if lari else 6 * s
    for a in (-1, 1):
        d.line((x, yy - 24 * s, x + a * k, yy), fill=(50, 36, 28, 255), width=max(2, int(7 * s)))
    d.rounded_rectangle((x - 14 * s, yy - 64 * s, x + 14 * s, yy - 18 * s), 12 * s, fill=warna + (255,), outline=(40, 30, 25, 255), width=2)
    d.ellipse((x - 13 * s, yy - 90 * s, x + 13 * s, yy - 62 * s), fill=(110, 74, 50, 255), outline=(40, 30, 25, 255), width=2)
    if tua:
        d.pieslice((x - 15 * s, yy - 94 * s, x + 15 * s, yy - 62 * s), 180, 360, fill=(235, 235, 235, 255))


def rumah(d, x, y, s, warna):
    for a in (-46, 46):
        d.rectangle((x + (a - 6) * s, y - 34 * s, x + (a + 6) * s, y + 6), fill=(84, 58, 36, 255))
    d.rectangle((x - 60 * s, y - 112 * s, x + 60 * s, y - 28 * s), fill=warna + (255,), outline=(50, 34, 24, 255), width=4)
    d.rectangle((x - 14 * s, y - 88 * s, x + 14 * s, y - 28 * s), fill=(70, 46, 30, 255))
    d.polygon([(x - 80 * s, y - 108 * s), (x, y - 172 * s), (x + 80 * s, y - 108 * s)], fill=(112, 60, 40, 255), outline=(50, 30, 20, 255))


def kelapa(d, x, y, s, t):
    ay = 8 * math.sin(t * 2 + x)
    d.line((x, y, x + 14 * s, y - 130 * s, x + 30 * s + ay, y - 250 * s), fill=(110, 78, 46, 255), width=max(4, int(15 * s)), joint="curve")
    cx, cy = x + 30 * s + ay, y - 250 * s
    for a in range(0, 360, 45):
        r = math.radians(a + 12)
        ux, uy = cx + 92 * s * math.cos(r), cy + 46 * s * math.sin(r) + 24 * s
        d.line((cx, cy, (cx + ux) / 2, (cy + uy) / 2 - 20 * s, ux, uy), fill=(50, 116, 58, 255), width=max(4, int(15 * s)), joint="curve")


def ombak(img, fx, puncak, t, alas=1420):
    """Dinding ombak dari kanan; fx = bibir depan, puncak = y puncak."""
    if fx > W + 160:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    h = alas - puncak

    def muka(g):   # lengkung cekung bagian depan + bibir menggulung
        return [(fx + 40 + g, alas), (fx + 95 + g, puncak + .62 * h), (fx + 120 + g, puncak + .42 * h), (fx + 92 + g, puncak + .25 * h),
                (fx + 10 + g, puncak + .15 * h), (fx - 80 + g, puncak + .17 * h), (fx - 40 + g, puncak + .06 * h),
                (fx + 60 + g, puncak), (fx + 190 + g, puncak + 14)]
    for i, w_ in enumerate(((20, 62, 98), (30, 90, 128), (46, 122, 156))):
        P = [(x, y + i * 46 + 5 * math.sin(t * 6 + x * .03)) for x, y in se.halus(muka(i * 74) + [(W + 700, puncak + 34 + i * 20), (W + 700, alas)], 2)]
        d.polygon(P, fill=w_ + (255,))
    rng = random.Random(4)
    for i in range(26):   # guratan air
        x0 = fx + 190 + rng.uniform(0, 900)
        y0 = puncak + h * rng.uniform(.14, .9)
        L = rng.uniform(50, 150)
        g = 14 * math.sin(t * 5 + i)
        d.line((x0, y0 + g, x0 + L * .5, y0 - 16 + g, x0 + L, y0 + g), fill=(150, 205, 220, 120), width=6, joint="curve")
    tepi = [(fx - 80, puncak + .17 * h), (fx - 40, puncak + .06 * h), (fx + 60, puncak), (fx + 190, puncak + 14), (W + 700, puncak + 34)]
    for i in range(90):   # buih
        f = i / 89
        (x, y), _ = se.titik_di_jalur(tepi, f ** 1.4)
        r = rng.uniform(12, 34)
        d.ellipse((x - r, y - r + 8 * math.sin(t * 7 + i), x + r, y + r + 8 * math.sin(t * 7 + i)), fill=(240, 248, 250, 235))
    for i in range(46):   # cipratan
        a = rng.uniform(-60, 420)
        u = (t * rng.uniform(.6, 1.2) + rng.random()) % 1
        x, y = fx + a - 110 * u, puncak + 20 - 130 * math.sin(u * 3.14) * rng.random() + 90 * u
        r = rng.uniform(4, 10)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(240, 248, 250, int(220 * (1 - u))))
    img.alpha_composite(lap)


def desa(t, laut=1.0, gelombang=None, puncak=600, di_bukit=0, di_desa=0, naik=0.0, hancur=False, suram=0.0):
    """laut 1 = normal, 0 = surut. gelombang = posisi bibir ombak."""
    img = gradien(se.lerp_rgb((130, 190, 225), (84, 96, 116), suram), se.lerp_rgb((244, 232, 200), (172, 164, 158), suram), 1150)
    d = ImageDraw.Draw(img, "RGBA")
    for i in range(4):
        x, y = (i * 330 + t * 14) % 1320 - 120, 700 + 60 * (i % 2)
        for a, b, r in ((-60, 8, 34), (0, -10, 50), (60, 8, 36)):
            d.ellipse((x + a - r, y + b - r, x + a + r, y + b + r), fill=(255, 255, 255, 150))
    ys = lerp(1330, 1222, laut)
    d.rectangle((lerp(1010, 880, laut), ys, W, 1500), fill=(48, 112, 146, 255))
    d.polygon(TANAH + [(1100, H), (-20, H)], fill=(196, 170, 118, 255))
    d.polygon(BUKIT + [(545, 1159), (520, 1210), (440, 1290), (390, 1400), (300, 1560), (240, H), (-20, H)], fill=(92, 136, 72, 255))
    rng = random.Random(8)
    for _ in range(26):
        x = rng.uniform(0, 400)
        y = y_tanah(x) + rng.uniform(70, 420)
        r = rng.uniform(22, 44)
        d.ellipse((x - r, y - r * .8, x + r, y + r * .8), fill=(66, 108, 58, 255))
    for x in range(int(lerp(1010, 900, laut)), W, 60):
        yy = ys + 6 * math.sin(t * 3 + x)
        d.line((x, yy, x + 40, yy), fill=(210, 235, 240, 200), width=5)
    depan = gelombang if gelombang is not None else 9999
    if hancur:
        for x, y, s, w_ in RUMAH:
            d.rectangle((x - 62 * s, y - 14, x + 62 * s, y + 6), fill=(150, 146, 138, 255), outline=(80, 76, 70, 255), width=3)
            r2 = random.Random(x)
            for _ in range(7):
                a, b = x + r2.uniform(-80, 80), y + r2.uniform(-12, 60)
                q = r2.uniform(0, 3.1)
                d.line((a, b, a + 60 * math.cos(q), b + 22 * math.sin(q)), fill=(110, 78, 50, 255), width=9)
    else:
        for x, y, s, w_ in RUMAH:
            if x < depan + 30:
                rumah(d, x, y, s, w_)
    for x in (590, 835):
        if x < depan + 30 or hancur:
            kelapa(d, x, y_tanah(x) + 4, .85, t)
    warna = [MERAH, BIRU, EMAS, HIJAU_TUA, (240, 240, 240), (222, 130, 45), (150, 80, 160)]
    for i in range(di_bukit):
        x = 30 + (i * 53) % 250
        orang(d, x, y_tanah(x) + 6 + (i % 3) * 26, .8, warna[i % 7], t)
    for i in range(di_desa):
        x = lerp(500 + i * 380 / max(1, di_desa - 1), 40 + (i * 61) % 260, se.ease(clamp(naik * 1.5 - .5 * i / max(1, di_desa))))
        orang(d, x, y_tanah(x) + 8, .85, warna[i % 7], t, lari=0 < naik < 1)
    if gelombang is not None:
        ombak(img, gelombang, puncak, t)
    return img


# ------------------------------------------------------------------ adegan

def a_hook(c):
    t1, t2, t3 = w(c, "tapi"), w(c, "hari"), w(c, "dan")
    if c.t < t2:
        fx = lerp(760, 470, se.ease_out(c.t / t2))
        img = desa(c.t, gelombang=fx, puncak=690, di_bukit=14, suram=.7)
        d = ImageDraw.Draw(img, "RGBA")
        s = .9 + .1 * back_out(c.t / .3)
        besar(d, (540, 430), "DESA RATA.", int(140 * s), PUTIH, stroke=17)
        besar(d, (540, 570), "0 KORBAN?", int(150 * s * (1 + .1 * pw(c, t1) * (1 - pw(c, t1 + .4)))), KUNING, stroke=17)
        ts = w(c, "selamat")
        cap(img, 290, 1290, "800 SELAMAT", pw(c, ts), sk(c, ts), sudut=6, uk=66, warna=HIJAU_TUA)
    elif c.t < t3:
        kamera = se.kamera_antara(cam(ACEH, 3.9, 96.0, 1.0), cam(ACEH, 3.4, 95.95, 1.25), se.prog(c.t, t2, t3))
        img = se.render_peta(ACEH, kamera)
        x, y = kamera.layar(*ACEH.px(*EPI))
        denyut(img, x, y, c.t)
        titik(img, kamera, ACEH, EPI, MERAH, 18)
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 450), "26 DESEMBER 2004", int(100 * sk(c, t2)) + 1, KUNING, stroke=15)
        kecil(d, (540, 550), "22 tahun lalu, hari ini", 48)
    else:
        img = latar((24, 50, 80), (8, 12, 26), (255, 210, 130), .7, 880)
        tb, tk = w(c, "bukan"), w(c, "satu", 2)
        d = ImageDraw.Draw(img, "RGBA")
        a = 1.0 if c.t < tk - .05 else 0.0
        if a > 0:   # menara sirine
            d.line((540, 720, 540, 1290), fill=(150, 156, 170, int(255 * a)), width=26)
            for q in (-1, 1):
                d.polygon([(540 + q * 20, 700), (540 + q * 190, 610), (540 + q * 190, 830), (540 + q * 20, 750)], fill=(214, 70, 50, int(255 * a)), outline=(60, 20, 16, int(255 * a)))
            besar(d, (540, 450), "BUKAN SIRINE", int(110 * sk(c, tb)) + 1, PUTIH, alpha=a * pw(c, tb), stroke=15)
            k = pw(c, tb, .4)
            d.line((300, 600, lerp(300, 780, k), lerp(600, 1100, k)), fill=(230, 40, 30, int(255 * a)), width=30)
        balon(img, 540, 880, "? ? ? ? ?", s=2.6 * sk(c, tk), alpha=pw(c, tk))
        besar(d, (540, 450), "SATU KATA", int(150 * sk(c, tk)) + 1, KUNING, alpha=pw(c, tk), stroke=17)
    hdr(img, "Kisah dari Pulau Simeulue, Aceh")
    return img


def a_gempa(c):
    tg, tl, td = w(c, "gempa"), w(c, "lebih"), w(c, "kita")
    if c.t < tl:
        kamera = se.kamera_antara(cam(ACEH, 4.4, 96.0, .82), cam(ACEH, 4.4, 95.9, .86), c.t / tl)
        g = 14 * pw(c, tg)
        kamera.x += g * math.sin(c.t * 50)
        img = se.render_peta(ACEH, kamera)
        x, y = kamera.layar(*ACEH.px(*EPI))
        denyut(img, x, y, c.t, rmax=700, n=4)
        titik(img, kamera, ACEH, EPI, MERAH, 20)
        bx, by = titik(img, kamera, ACEH, BANDA, BIRU, 14)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (bx + 26, by - 8), "Banda Aceh", 44, TINTA, anchor="lm", stroke=6, stroke_warna=KREM)
        se.teks(d, (x, y + 60), "pusat gempa", 44, MERAH, stroke=6, stroke_warna=KREM)
        besar(d, (540, 415), "MAGNITUDO 9+", int(96 * sk(c, tg)) + 1, KUNING, alpha=pw(c, tg), stroke=16)
    else:   # lentera untuk para korban
        img = gradien((10, 18, 46), (40, 60, 96), 1200)
        d = ImageDraw.Draw(img, "RGBA")
        d.rectangle((0, 1060, W, H), fill=(18, 40, 68, 255))
        rng = random.Random(12)
        for i in range(34):
            x, y = rng.uniform(40, 1040), rng.uniform(1080, 1380)
            s = .5 + (y - 1080) / 420
            x += 10 * math.sin(c.t + i)
            m = pw(c, tl + i * .05)
            se.glow(img, x, y - 20 * s, 74 * s, (255, 190, 90), .9 * m)
            d = ImageDraw.Draw(img, "RGBA")
            d.rounded_rectangle((x - 17 * s, y - 46 * s, x + 17 * s, y), 6, fill=(255, 214, 130, int(255 * m)), outline=(150, 90, 40, int(255 * m)), width=2)
        besar(d, (540, 580), "160 RIBU+", int(170 * sk(c, tl)) + 1, PUTIH, stroke=17)
        kecil(d, (540, 710), "meninggal & hilang di Aceh", 52)
        kecil(d, (540, 850), "Doa kita untuk mereka", 56, pw(c, td), (255, 220, 150))
    hdr(img, "26 Desember 2004")
    return img


def a_dekat(c):
    ts, tu = w(c, "simeulue"), w(c, "empat")
    kamera = se.kamera_antara(cam(SIM, 3.05, 96.0, .85), cam(SIM, 2.98, 95.92, 1.12), se.prog(c.t, 0, tu))
    img = se.render_peta(SIM, kamera)
    x, y = kamera.layar(*SIM.px(*EPI))
    denyut(img, x, y, c.t)
    titik(img, kamera, SIM, EPI, MERAH, 22)
    d = ImageDraw.Draw(img, "RGBA")
    se.teks(d, (x, y - 62), "pusat gempa", 52, MERAH, stroke=7, stroke_warna=KREM)
    a = kamera.layar(*SIM.px(2.93, 95.74))
    se.garis_putus(d, [(x, y + 24), (a[0], a[1] - 12)], pw(c, tu - .3, .5), MERAH, tebal=13)
    se.teks(d, ((x + a[0]) / 2 + 40, (y + a[1]) / 2), "± 40 km", int(84 * sk(c, tu)) + 1, KUNING, nama_font="caption", anchor="lm",
            stroke=13, stroke_warna=(0, 0, 0), alpha=pw(c, tu))
    sx, sy = kamera.layar(*SIM.px(2.60, 96.12))
    se.kartu(img, min(sx + 60, 770), sy, "Pulau Simeulue", "Aceh", HIJAU_TUA, alpha=pw(c, ts), skala=1.7 * sk(c, ts))
    hdr(img, "Dekat banget sama pusat gempa")
    return img


def a_langi(c):
    tl, tm, to = w(c, "langi"), w(c, "delapan"), w(c, "lalu")
    if c.t < tl + .9:
        kamera = se.kamera_antara(cam(SIM, 2.98, 95.92, 1.12), cam(SIM, 2.84, 95.80, 1.9), se.prog(c.t, 0, tl))
        img = se.render_peta(SIM, kamera)
        x, y = titik(img, kamera, SIM, LANGI, MERAH, 22, pw(c, tl))
        se.kartu(img, x, y - 18, "Desa Langi", "± 800 warga", MERAH, alpha=pw(c, tl - .2), skala=1.8 * sk(c, tl - .2))
    elif c.t < to:
        img = desa(c.t, laut=1 - se.prog(c.t, tl + .9, to), di_desa=9, suram=.3)
        d = ImageDraw.Draw(img, "RGBA")
        cx, cy, r = 540, 700, 150
        s = sk(c, tm)
        if s > .05:
            d.ellipse((cx - r * s, cy - r * s, cx + r * s, cy + r * s), fill=KREM + (255,), outline=(60, 40, 25, 255), width=12)
            f = se.prog(c.t, tm, to)
            d.pieslice((cx - r * s + 16, cy - r * s + 16, cx + r * s - 16, cy + r * s - 16), -90, -90 + 48, fill=(222, 70, 50, 255))
            q = -math.pi / 2 + f * math.radians(48)
            d.line((cx, cy, cx + 112 * s * math.cos(q), cy + 112 * s * math.sin(q)), fill=TINTA + (255,), width=12)
            d.ellipse((cx - 13, cy - 13, cx + 13, cy + 13), fill=TINTA + (255,))
        besar(d, (540, 450), "± 8 MENIT", int(150 * s) + 1, KUNING, alpha=pw(c, tm), stroke=17)
    else:
        fx = lerp(1080, 560, se.prog(c.t, to, c.d + .3))
        img = desa(c.t, gelombang=fx, puncak=660, di_bukit=14, suram=.7)
        d = ImageDraw.Draw(img, "RGBA")
        ts = w(c, "sepuluh")
        besar(d, (540, 460), "10+ METER", int(150 * sk(c, ts)) + 1, KUNING, alpha=pw(c, ts), stroke=17)
    hdr(img, "Ujung utara Simeulue")
    return img


def a_nol(c):
    tr, tn, ts, tt = w(c, "semua"), w(c, "nggak", 2), w(c, "di"), w(c, "tujuh")
    if c.t < ts:
        img = desa(c.t, hancur=True, di_bukit=22, suram=.35)
        d = ImageDraw.Draw(img, "RGBA")
        if c.t < tr:
            se.tint(img, (10, 6, 20), .5)
            d = ImageDraw.Draw(img, "RGBA")
            besar(d, (540, 780), "NGGAK MASUK AKAL…", int(80 * sk(c, .15)) + 1, KUNING, stroke=15)
        else:
            besar(d, (540, 440), "RUMAH: HANCUR", int(98 * sk(c, tr)) + 1, PUTIH, stroke=15)
            besar(d, (540, 570), "KORBAN: 0", int(140 * sk(c, tn)) + 1, KUNING, alpha=pw(c, tn), stroke=17)
    else:
        img = latar((26, 70, 84), (8, 20, 30), (200, 240, 210), .5, 1050)
        d = ImageDraw.Draw(img, "RGBA")
        n = int(39 * 20 * se.prog(c.t, ts, tt - .2))
        for i in range(n):   # 780 titik, 1 titik = 100 orang
            x, y = 82 + (i % 39) * 24.1, 760 + (i // 39) * 27
            d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=(120, 214, 150, 255))
        besar(d, (540, 450), "78.128 WARGA", int(112 * sk(c, ts)) + 1, PUTIH, stroke=15)
        besar(d, (540, 590), "KORBAN TSUNAMI: 7", int(88 * sk(c, tt)) + 1, KUNING, alpha=pw(c, tt), stroke=15)
        kecil(d, (540, 700), "1 titik = 100 orang", 36)
    hdr(img, "Simeulue, setelah tsunami")
    return img


def a_tanpa(c):
    ta, tn, tt = w(c, "nggak"), w(c, "nggak", 2), w(c, "terus")
    img = latar((30, 40, 80), (10, 10, 26), (150, 190, 255), .5, 900)
    d = ImageDraw.Draw(img, "RGBA")
    if c.t < tt:
        for i, (x, t0, nm) in enumerate(((200, .4, "ALAT LAUT"), (540, ta, "SIRINE"), (880, tn, "NOTIFIKASI"))):
            s, a = sk(c, t0), pw(c, t0)
            if a <= .01:
                continue
            d.rounded_rectangle((x - 155 * s, 700, x + 155 * s, 1130), 30, fill=(236, 226, 200, int(255 * a)), outline=(70, 50, 30, int(255 * a)), width=6)
            if i == 0:   # pelampung
                yy = 900 + 10 * math.sin(c.t * 4)
                d.line((x, yy - 110, x, yy - 30), fill=(60, 60, 70, 255), width=12)
                d.polygon([(x - 66, yy + 40), (x + 66, yy + 40), (x + 36, yy - 40), (x - 36, yy - 40)], fill=(236, 170, 40, 255), outline=(60, 40, 20, 255))
                d.rectangle((x - 140, yy + 30, x + 140, 1000), fill=(60, 130, 170, 255))
            elif i == 1:
                d.line((x, 850, x, 1000), fill=(90, 90, 100, 255), width=18)
                for q in (-1, 1):
                    d.polygon([(x + q * 10, 830), (x + q * 100, 780), (x + q * 100, 910), (x + q * 10, 860)], fill=(210, 64, 48, 255), outline=(60, 20, 16, 255))
            else:
                d.rounded_rectangle((x - 62, 750, x + 62, 1000), 20, fill=(34, 34, 44, 255))
                d.rectangle((x - 50, 776, x + 50, 966), fill=(130, 180, 215, 255))
                d.rounded_rectangle((x - 42, 800, x + 42, 850), 10, fill=(250, 250, 250, 255))
            d.text((x, 1070), nm, font=se.font("caption", 40), fill=TINTA, anchor="mm")
            k = pw(c, t0 + .35, .3)
            d.line((x - 120, 740, lerp(x - 120, x + 120, k), lerp(740, 1020, k)), fill=(220, 36, 28, int(255 * min(1, k * 4))), width=20)
        besar(d, (540, 460), "BELUM ADA", int(130 * sk(c, .1)) + 1, KUNING, stroke=16)
        kecil(d, (540, 580), "peringatan tsunami di Samudra Hindia, 2004", 42)
    else:
        besar(d, (540, 480), "KOK BISA TAHU?", int(112 * sk(c, tt)) + 1, KUNING, stroke=16)
        besar(d, (540, 900), "?", int((430 + 24 * math.sin(c.t * 8)) * sk(c, tt)) + 1, PUTIH, stroke=22)
    hdr(img, "Tahun 2004")
    return img


def a_1907(c):
    ts, tb, tm, tp = w(c, "seribu"), w(c, "tsunami"), w(c, "menurut"), w(c, "tujuh", 2)
    if c.t < tm:
        img = desa(c.t, gelombang=lerp(1250, 620, se.prog(c.t, tb - .7, tm - .2)), puncak=700, suram=.55)
        # kesan foto lama
        arr = np.asarray(img.convert("L"), np.float32)[..., None] / 255
        sep = arr * np.array([255, 226, 176], np.float32) + (1 - arr) * np.array([46, 28, 16], np.float32)
        img = Image.fromarray(np.clip(sep, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 480), "1907", int(260 * sk(c, ts)) + 1, KUNING, alpha=pw(c, ts), stroke=20)
    else:
        img = latar((70, 48, 34), (22, 14, 12), (255, 200, 120), .5, 1000)
        d = ImageDraw.Draw(img, "RGBA")
        k = pw(c, tp, .8)
        for i in range(50):   # 50 lentera, 70% padam
            x, y = 150 + (i % 10) * 87, 800 + (i // 10) * 108
            mati = k if (i * 7) % 10 < 7 else 0
            if mati < .9:
                se.glow(img, x, y, 56, (255, 200, 100), .8 * (1 - mati))
                d = ImageDraw.Draw(img, "RGBA")
            d.rounded_rectangle((x - 20, y - 28, x + 20, y + 28), 8, fill=se.lerp_rgb((255, 216, 130), (74, 62, 56), mati) + (255,), outline=(40, 28, 20, 255), width=3)
        besar(d, (540, 460), "SAMPAI 70%", int(140 * sk(c, tp)) + 1, KUNING, alpha=pw(c, tp), stroke=17)
        kecil(d, (540, 590), "penduduk meninggal (menurut cerita warga)", 42, pw(c, tp))
    hdr(img, "Hampir 100 tahun sebelumnya")
    return img


def a_cerita(c):
    td, tl, tn, th = w(c, "lewat"), w(c, "lagu"), w(c, "nina"), w(c, "hampir")
    img = gradien((12, 18, 48), (52, 48, 84), 1200)
    d = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(5)
    for _ in range(80):
        x, y = rng.uniform(0, W), rng.uniform(340, 900)
        d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(255, 255, 255, int(130 + 90 * math.sin(c.t * 2 + x))))
    d.rectangle((0, 1240, W, H), fill=(74, 52, 36, 255))
    d.line((0, 1240, W, 1240), fill=(120, 86, 56, 255), width=8)
    if c.t < th:
        se.glow(img, 540, 1130, 520, (255, 190, 90), .8)
        d = ImageDraw.Draw(img, "RGBA")
        d.rectangle((526, 1150, 554, 1240), fill=(110, 78, 46, 255))
        d.rounded_rectangle((512, 1080, 568, 1156), 12, fill=(255, 226, 140, 255), outline=(110, 70, 30, 255), width=5)
        orang(d, 290, 1330, 2.9, (150, 80, 160), c.t, tua=True)
        for i, (x, w_) in enumerate(((700, MERAH), (820, EMAS), (940, BIRU))):
            orang(d, x, 1330 - 5 * abs(math.sin(c.t * 4 + i)), 1.75, w_, c.t)
        isi, t0 = ("“Dulu, di pulau ini…”", .1)
        for q, s_ in ((td, "DONGENG"), (tl, "LAGU"), (tn, "NINA BOBO")):
            if c.t >= q - .05:
                isi, t0 = s_, q
        balon(img, 470, 850, isi, s=1.5 * sk(c, t0), alpha=pw(c, t0), ekor=-1)
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 460), "DARI KAKEK-NENEK", 88, PUTIH, stroke=14)
        besar(d, (540, 570), "KE ANAK CUCU", 88, KUNING, stroke=14)
        if c.t >= tl:
            for i in range(6):
                u = (c.t * .5 + i / 6) % 1
                x, y = 380 + 480 * u, 1080 - 130 * math.sin(u * 3) + 20 * math.sin(c.t * 4 + i)
                a = int(255 * math.sin(u * 3.14))
                d.ellipse((x - 15, y - 10, x + 15, y + 12), fill=(255, 226, 120, a))
                d.line((x + 13, y, x + 13, y - 56, x + 34, y - 44), fill=(255, 226, 120, a), width=6)
    else:
        k = se.prog(c.t, th, th + 1.0)
        d.line((110, 1180, 970, 1180), fill=(255, 235, 190, 110), width=8)
        d.line((110, 1180, lerp(110, 970, k), 1180), fill=KUNING + (255,), width=14)
        for i in range(5):
            x = 110 + i * 215
            m = clamp(k * 5 - i + .6)
            if m > 0:
                orang(d, x, 1160, 1.9 * m, (150, 80, 160) if i == 0 else [MERAH, EMAS, BIRU, HIJAU_TUA][i - 1], c.t, tua=i == 0)
                balon(img, x, 940 - 14 * abs(math.sin(c.t * 4 - i)), "…", s=1.1 * m, uk=54)
                d = ImageDraw.Draw(img, "RGBA")
        kecil(d, (130, 1260), "1907", 56)
        kecil(d, (950, 1260), "2004", 56)
        besar(d, (540, 480), "97 TAHUN", int(170 * sk(c, th)) + 1, KUNING, stroke=18)
        kecil(d, (540, 610), "diceritain terus, turun-temurun", 48)
    hdr(img, "Pesan yang dititipkan")
    return img


def a_smong(c):
    ts, ta, tg, tl, tr = w(c, "smong"), w(c, "artinya"), w(c, "gempa"), w(c, "laut", 2), w(c, "lari")
    if c.t < tg - .3:
        img = desa(c.t, gelombang=700, puncak=880, di_bukit=10, suram=.3)
        se.tint(img, (6, 16, 40), .35)
        s = sk(c, ts)
        balon(img, 540, 650, "SMONG" if c.t >= ts - .05 else "? ? ?", s=4.2 * (s if c.t >= ts - .05 else 1) * .9, ekor=-1)
        d = ImageDraw.Draw(img, "RGBA")
        kecil(d, (540, 880), "laut yang naik ke daratan", 60, pw(c, ta))
        besar(d, (540, 430), "SATU KATA ITU:", 90, KUNING, stroke=14)
    else:
        surut = se.prog(c.t, tl, tr)
        naik = se.prog(c.t, tr - .1, tr + 1.3)
        img = desa(c.t, laut=1 - surut, di_desa=10, naik=naik, suram=.2)
        if tg <= c.t < tl:
            g = int(12 * math.sin(c.t * 60))
            img = img.transform(img.size, Image.AFFINE, (1, 0, g, 0, 1, 0))
        d = ImageDraw.Draw(img, "RGBA")
        for i, (t0, s_) in enumerate(((tg, "1. GEMPA KUAT"), (tl, "2. LAUT SURUT"), (tr, "3. LARI KE BUKIT!"))):
            akt = c.t >= t0 and (i == 2 or c.t < (tl, tr)[i])
            besar(d, (540, 430 + i * 112), s_, int(84 * sk(c, t0)) + 1, KUNING if akt else PUTIH, alpha=pw(c, t0), stroke=14)
    hdr(img, "Kata dari bahasa lokal Simeulue")
    return img


def a_pagi(c):
    ts, tk, tn = w(c, "smong"), w(c, "kampung"), w(c, "semua")
    if c.t < tk - .5 or c.t >= tn - .1:
        naik = se.prog(c.t, ts - .8, tk) if c.t < tn else se.prog(c.t, tn - .6, c.d - .1)
        img = desa(c.t, laut=.1, di_desa=14, naik=.15 + .8 * naik, suram=.25, di_bukit=0 if c.t < tn else 12)
        if c.t < tn:
            for i, (x, y) in enumerate(((620, 860), (840, 1000), (400, 720))):
                t0 = ts + i * .4
                balon(img, x, y, "SMONG!", s=1.35 * sk(c, t0), alpha=pw(c, t0), ekor=-1)
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 460), "SMONG! SMONG!" if c.t < tn else "SEMUA KE ATAS!", int(104 * (sk(c, ts) if c.t < tn else sk(c, tn))) + 1, KUNING, alpha=pw(c, ts) if c.t < tn else 1, stroke=16)
    else:
        kamera = se.Kamera(*cam(SIM, 2.66, 96.08, 1.05))
        img = se.render_peta(SIM, kamera)
        KP = [(2.83, 95.80), (2.74, 95.92), (2.66, 96.02), (2.59, 96.17), (2.49, 96.30), (2.40, 96.43)]
        p = [kamera.layar(*SIM.px(*q)) for q in KP]
        d = ImageDraw.Draw(img, "RGBA")
        k = se.prog(c.t, tk - .5, tn - .1)
        se.garis_putus(d, p, k, MERAH, tebal=12)
        for i, (x, y) in enumerate(p):
            m = clamp(k * 6 - i + .8)
            if m > 0:
                d.ellipse((x - 16 * m, y - 16 * m, x + 16 * m, y + 16 * m), fill=MERAH + (255,), outline=PUTIH + (255,), width=4)
                balon(img, x + (90 if i % 2 else -40), y - 90, "SMONG!", s=.95 * m, ekor=-1)
                d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 460), "KAMPUNG KE KAMPUNG", int(72 * sk(c, tk - .4)) + 1, KUNING, stroke=14)
    hdr(img, "Pagi itu, di Simeulue")
    return img


def a_penutup(c):
    tj, tl, tf = w(c, "jangan"), w(c, "lari"), w(c, "follow")
    a = 1 - pw(c, tf)
    img = desa(c.t, laut=1 - .5 * se.prog(c.t, tj, tl), di_desa=10, naik=se.prog(c.t, tl - .1, tf + .2), suram=.15)
    if a > 0:
        d = ImageDraw.Draw(img, "RGBA")
        if c.t < tl - .05:
            besar(d, (540, 440), "GEMPA KUAT / LAMA?", int(80 * sk(c, .15)) + 1, PUTIH, alpha=a, stroke=14)
            besar(d, (540, 560), "JANGAN NUNGGU!", int(94 * sk(c, tj)) + 1, KUNING, alpha=a * pw(c, tj), stroke=15)
        else:
            besar(d, (540, 460), "KE TEMPAT TINGGI!", int(98 * sk(c, tl)) + 1, KUNING, alpha=a, stroke=15)
    e = pw(c, tf)
    if e > 0:
        se.tint(img, (10, 6, 14), .55 * e)
        m = maskot()
        if m is not None:
            se.tempel(img, m, e, (540 - m.width // 2, int(520 - abs(math.sin(c.t * 5)) * 18)))
        lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lap)
        s = sk(c, tf)
        dl.rounded_rectangle((540 - 380 * s, 920, 540 + 380 * s, 1050), 40, fill=(200, 52, 44, 245))
        dl.text((540, 985), "NGOMONGIN SEJARAH", font=se.font("caption", int(56 * s) + 1), fill=PUTIH, anchor="mm")
        dl.text((540, 1120), "Follow buat cerita berikutnya", font=se.font("ui", 46), fill=PUTIH, anchor="mm",
                stroke_width=4, stroke_fill=(0, 0, 0))
        se.tempel(img, lap, e)
    hdr(img, "Pelajaran dari Simeulue", a)
    return img


ADEGAN = [
    Adegan("hook", "Satu desa ini rata disapu tsunami. Tapi delapan ratus warganya? Selamat semua! Hari ini, dua puluh dua "
                   "tahun lalu. Dan yang nyelametin mereka bukan sirine, tapi satu kata.", a_hook, transisi=False),
    Adegan("gempa", "Gempa dahsyat mengguncang Aceh. Lebih dari seratus enam puluh ribu "
                    "orang meninggal dan hilang. Kita doain mereka, ya.", a_gempa),
    Adegan("dekat", "Nah, ada pulau yang deket banget sama pusat gempanya: Simeulue. Dari ujung utaranya, cuma sekitar empat "
                    "puluh kilometer!", a_dekat),
    Adegan("langi", "Di ujung itu ada Desa Langi. Begitu gempa berhenti, warganya cuma punya sekitar delapan menit. Lalu "
                    "datang ombak, lebih dari sepuluh meter.", a_langi),
    Adegan("nol", "Dan ini bagian yang nggak masuk akal. Semua rumah hancur, tapi nggak ada satu pun warga Langi yang meninggal. "
                  "Di seluruh pulau, korban tsunaminya tujuh orang.", a_nol),
    Adegan("tanpa", "Padahal, Samudra Hindia belum punya peringatan tsunami. Nggak ada sirine, nggak ada notifikasi. "
                    "Terus, kok mereka bisa tahu?", a_tanpa),
    Adegan("lama", "Jawabannya ada di tahun seribu sembilan ratus tujuh. Tsunami besar menghantam pulau ini. Menurut cerita "
                   "warga, sampai tujuh puluh persen penduduknya meninggal.", a_1907),
    Adegan("cerita", "Yang selamat terus cerita ke anak cucunya. Lewat dongeng, lagu, sampai nina bobo. Hampir seratus tahun!",
           a_cerita),
    Adegan("smong", "Isinya satu kata: smong. Artinya, laut yang naik ke daratan. Pesannya, kalau gempa kuat dan laut surut, "
                    "lari ke bukit!", a_smong),
    Adegan("pagi", "Jadi pagi itu, anak-anak mudanya teriak: smong, smong! Nyambung dari kampung ke kampung, dan semua lari "
                   "ke atas.", a_pagi),
    Adegan("penutup", "Jadi kalau kamu di pantai dan gempanya kuat atau lama, jangan nunggu sirine. Lari ke tempat tinggi! "
                      "Follow Ngomongin Sejarah buat cerita berikutnya!", a_penutup),
]
