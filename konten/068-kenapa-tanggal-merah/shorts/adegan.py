"""Shorts ±88 detik: Kenapa tanggal libur di kalender warnanya merah?

Tren pemicu: libur panjang Natal 24-27 Desember 2026 (orang ramai mencari tanggal merah & cuti bersama).
Ilustrasi: kalender dinding Desember 2026, lembar aturan 1946, naskah abad pertengahan, dinding kalender Romawi.
Tidak menampilkan wajah tokoh: hanya kartu, kalender, dan benda.
Waktu animasi memakai waktu kata dari TTS: w(c, "kata") = detik kata itu mulai diucapkan.
"""

import json
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import peta_data as pd
import shorts_engine as se
from shorts_engine import MERAH, PUTIH, TINTA, W, H, KUNING, Adegan, Peta, back_out, clamp, lerp

NAMA_FILE = "kenapa-tanggal-merah-shorts"
SUARA = "id-ID-ArdiNeural"
KECEPATAN = "+15%"
NADA = "-2Hz"
JUDUL = "KENAPA MERAH?"

MASKOT = Path(__file__).resolve().parents[3] / "branding" / "maskot.png"
KREM = (250, 238, 205)
COKLAT = (120, 80, 45)
BIRU = (30, 70, 130)
HIJAU_TUA = (30, 110, 60)
MERAH_CAP = (200, 30, 25)
MERAH_TUA = (170, 30, 20)
TERANG = (255, 235, 190)
ABU = (90, 70, 50)
ES = (170, 215, 245)
EMAS = (232, 180, 60)
KUNING_MUDA = (255, 232, 140)
MERAH_MUDA = (255, 205, 195)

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

# ------------------------------------------------------------------ peta Laut Tengah (garis pantai kasar)

EROPA = [(53, -1), (53, 27), (41, 27), (40.6, 26), (40.9, 24.5), (40.2, 23.7), (40.5, 22.8), (39.2, 23.2),
         (38.0, 24.0), (37.9, 23.0), (36.5, 22.5), (37.0, 21.6), (38.3, 21.2), (39.5, 20.2), (40.5, 19.4),
         (41.8, 19.5), (42.5, 18.5), (43.5, 16.0), (44.8, 14.6), (45.3, 13.7), (45.7, 13.6), (45.4, 12.3),
         (44.5, 12.3), (43.6, 13.5), (42.0, 14.8), (41.9, 16.1), (41.2, 16.6), (40.6, 18.0), (39.8, 18.4),
         (40.4, 17.0), (39.6, 16.6), (39.0, 17.1), (38.0, 16.2), (37.95, 15.65), (38.9, 16.1), (40.0, 15.6),
         (40.7, 14.5), (41.25, 13.3), (41.75, 12.25), (42.4, 11.2), (43.5, 10.3), (44.1, 9.8), (44.4, 8.9),
         (43.8, 7.6), (43.2, 6.0), (43.4, 4.6), (43.3, 3.4), (42.4, 3.1), (41.3, 2.1), (40.5, 0.5), (39.5, -0.2),
         (39.5, -1)]
SISILIA = [(38.2, 15.6), (37.0, 15.3), (36.7, 15.0), (37.1, 14.0), (37.6, 12.5), (38.1, 12.6), (38.0, 14.0)]
SARDINIA = [(41.2, 9.3), (40.5, 9.8), (39.2, 9.6), (38.9, 8.8), (39.2, 8.4), (40.6, 8.2), (41.0, 8.3)]
KORSIKA = [(43.0, 9.4), (42.0, 9.5), (41.4, 9.2), (41.9, 8.6), (42.6, 8.7)]
AFRIKA = [(35.8, -1), (36.8, 3), (36.9, 7.5), (37.3, 9.8), (36.9, 11.0), (35.5, 11.0), (34.3, 10.1), (33.6, 10.9),
          (32.9, 12.5), (32.4, 15.2), (31.0, 17.5), (30.3, 19.2), (31.5, 20.0), (32.9, 21.7), (32.6, 23.1),
          (31.9, 25.0), (31.4, 27), (29, 27), (29, -1)]
KRETA = [(35.6, 23.6), (35.2, 24.0), (35.0, 25.5), (35.3, 26.2), (35.4, 25.0)]

print("  menyiapkan peta Laut Tengah...")
LAUT_TENGAH = Peta(0, 26, 30, 52, 110, [], [(46.3, 8.5, 1.2), (46.6, 12.0, 1.0), (43.6, 12.0, 0.6),
                                             (41.6, 14.3, 0.6), (39.3, 16.4, 0.4)],
                   seed=68, darat=[EROPA, SISILIA, SARDINIA, KORSIKA, AFRIKA, KRETA])
ROMA = (41.9, 12.5)
ANZIO = (41.45, 12.62)
print("  menyiapkan peta Nusantara...")
NUS = Peta(88, 145, -42, 42, 26, [], [(1, 101, 2), (-1, 114, 2), (-3.5, 138, 2)], seed=69, darat=pd.SEMUA)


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


# ------------------------------------------------------------------ ilustrasi

def kalender(img, cx, cy, atas, besar_, bawah, warna, s=1.0, alpha=1.0, sudut=0.0, warna_besar=TINTA):
    """Lembar kalender sobek: pita warna (atas), tulisan besar, keterangan."""
    if alpha <= 0.01 or s <= 0.01:
        return
    lw, lh = int(400 * s), int(480 * s)
    lap = Image.new("RGBA", (lw + 80, lh + 80), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    ox, oy = 40, 40
    d.rounded_rectangle((ox + 8, oy + 12, ox + lw + 8, oy + lh + 12), 22, fill=(0, 0, 0, 110))
    d.rounded_rectangle((ox, oy, ox + lw, oy + lh), 22, fill=(252, 246, 228, 255), outline=(60, 40, 25, 255),
                        width=max(3, int(6 * s)))
    d.rounded_rectangle((ox, oy, ox + lw, oy + 110 * s), 22, fill=warna + (255,))
    d.rectangle((ox, oy + 70 * s, ox + lw, oy + 110 * s), fill=warna + (255,))
    for i in range(2):
        hx = ox + lw * (0.28 + 0.44 * i)
        d.ellipse((hx - 14 * s, oy - 14 * s, hx + 14 * s, oy + 22 * s), fill=(60, 40, 25, 255))
    d.text((ox + lw / 2, oy + 58 * s), atas, font=se.font("caption", int(44 * s) + 1), fill=PUTIH, anchor="mm")
    d.text((ox + lw / 2, oy + 255 * s), besar_, font=se.font("caption", int(190 * s) + 1), fill=warna_besar,
           anchor="mm")
    d.text((ox + lw / 2, oy + 415 * s), bawah, font=se.font("ui", int(38 * s) + 1), fill=ABU, anchor="mm")
    if sudut:
        lap = lap.rotate(sudut, resample=Image.BICUBIC, expand=True)
    se.tempel(img, lap, alpha, (int(cx - lap.width / 2), int(cy - lap.height / 2)))


def ubin(img, cx, cy, no, nama, sub="", warna=COKLAT, s=1.0, alpha=1.0, lw=440, lh=130, isi=KREM, tinta=TINTA,
         coret=0.0, uk=46):
    """Ubin nama bulan: lencana nomor (opsional) + nama + keterangan."""
    if alpha <= 0.01 or s <= 0.05:
        return
    w, h = int(lw * s), int(lh * s)
    lap = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    ox, oy = 30, 30
    d.rounded_rectangle((ox + 6, oy + 9, ox + w + 6, oy + h + 9), int(22 * s), fill=(0, 0, 0, 110))
    d.rounded_rectangle((ox, oy, ox + w, oy + h), int(22 * s), fill=isi + (255,), outline=warna + (255,),
                        width=max(3, int(6 * s)))
    tx = ox + w / 2
    if no != "":
        r = h * 0.36
        bx = ox + h * 0.5
        d.ellipse((bx - r, oy + h / 2 - r, bx + r, oy + h / 2 + r), fill=warna + (255,))
        d.text((bx, oy + h / 2), str(no), font=se.font("caption", int(r * 1.0) + 1), fill=PUTIH, anchor="mm")
        tx = ox + h * 0.9 + (w - h * 0.9) / 2 - 6 * s
    if sub:
        d.text((tx, oy + h * 0.36), nama, font=se.font("judul", int(uk * s) + 1), fill=tinta, anchor="mm")
        d.text((tx, oy + h * 0.75), sub, font=se.font("ui", int(uk * 0.6 * s) + 1), fill=ABU, anchor="mm")
    else:
        d.text((tx, oy + h / 2), nama, font=se.font("judul", int(uk * s) + 1), fill=tinta, anchor="mm")
    if coret > 0:
        d.line((ox + 14, oy + h / 2, ox + 14 + (w - 28) * clamp(coret), oy + h / 2), fill=MERAH_CAP + (255,),
               width=max(4, int(10 * s)))
    se.tempel(img, lap, alpha, (int(cx - lap.width / 2), int(cy - lap.height / 2)))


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
    d.polygon([(ex - 16 * s, cy + lh / 2 - 3), (ex + 16 * s, cy + lh / 2 - 3), (ex + ekor * 10 * s, cy + lh / 2 + 34 * s)],
              fill=warna + (245,), outline=(60, 40, 25, 255))
    d.line((ex - 13 * s, cy + lh / 2 - 3, ex + 13 * s, cy + lh / 2 - 3), fill=warna + (255,), width=6)
    d.text((cx, cy), isi, font=f, fill=tinta, anchor="mm")
    se.tempel(img, lap, alpha)


def panah(d, x0, x1, y, warna=PUTIH, alpha=1.0, tebal=12):
    if alpha <= 0.01:
        return
    c = warna + (int(255 * alpha),)
    d.line((x0, y, x1 - 10, y), fill=c, width=tebal)
    d.polygon([(x1, y), (x1 - 30, y - 24), (x1 - 30, y + 24)], fill=c)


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


# ------------------------------------------------------------------ ilustrasi khusus

HARI = ["MIN", "SEN", "SEL", "RAB", "KAM", "JUM", "SAB"]
MERAH_TGL = (214, 28, 28)


def kal_dinding(img, cx, cy, s=1.0, alpha=1.0, sorot=0.0, warna=MERAH_TGL, sudut=0.0, denyut=0.0):
    """Kalender dinding Desember 2026 (1 Desember = Selasa). warna = warna angka libur; sorot = lingkaran 24-27."""
    if alpha <= 0.01 or s <= 0.01:
        return
    lw, lh = int(900 * s), int(760 * s)
    lap = Image.new("RGBA", (lw + 80, lh + 80), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    o = 40
    d.rounded_rectangle((o + 10, o + 14, o + lw + 10, o + lh + 14), 24, fill=(0, 0, 0, 120))
    d.rounded_rectangle((o, o, o + lw, o + lh), 24, fill=(253, 249, 236, 255), outline=(60, 40, 25, 255), width=6)
    d.rounded_rectangle((o, o, o + lw, o + 130 * s), 24, fill=(48, 38, 44, 255))
    d.rectangle((o, o + 90 * s, o + lw, o + 130 * s), fill=(48, 38, 44, 255))
    d.text((o + lw / 2, o + 66 * s), "DESEMBER 2026", font=se.font("caption", int(66 * s) + 1), fill=PUTIH, anchor="mm")
    kw = lw / 7
    for i, h in enumerate(HARI):
        d.text((o + kw * (i + .5), o + 172 * s), h, font=se.font("ui", int(36 * s) + 1),
               fill=warna if i == 0 else ABU, anchor="mm")
    for t in range(1, 32):
        k, b = (t + 1) % 7, (t + 1) // 7
        x, y = o + kw * (k + .5), o + (252 + b * 104) * s
        libur = k == 0 or t == 25
        uk = 62 + (14 * denyut if libur else 0)
        if t == 24:
            d.rounded_rectangle((x - 50 * s, y - 44 * s, x + 50 * s, y + 44 * s), 14, fill=(255, 218, 208, 255))
        d.text((x, y), str(t), font=se.font("caption", int(uk * s) + 1), fill=warna if libur or t == 24 else (45, 40, 40),
               anchor="mm")
    if sorot > 0:
        y = o + (252 + 3 * 104) * s
        x0 = o + kw * 4 + 4
        d.rounded_rectangle((x0, y - 52 * s, x0 + (kw * 3 - 8) * clamp(sorot), y + 52 * s), 26, outline=(255, 170, 0, 255),
                            width=max(4, int(10 * s)))
        if sorot > .9:
            y2 = y + 104 * s
            d.rounded_rectangle((o + 6, y2 - 52 * s, o + kw - 6, y2 + 52 * s), 26, outline=(255, 170, 0, 255),
                                width=max(4, int(10 * s)))
    if sudut:
        lap = lap.rotate(sudut, resample=Image.BICUBIC, expand=True)
    se.tempel(img, lap, alpha, (int(cx - lap.width / 2), int(cy - lap.height / 2)))


NASKAH = [("KL", "Ianuarius", True), ("iii", "Circumcisio", True), ("", "vigilia", False), ("xi", "octava", False),
          ("", "Epiphania", True), ("xix", "feria", False), ("viii", "commemoratio", False)]


def naskah_tua(img, cx, cy, s=1.0, alpha=1.0, hitam=1.0, merah=1.0, t=0.0):
    """Halaman kalender tulisan tangan ala abad pertengahan. hitam/merah: progres baris yang ditulis."""
    if alpha <= 0.01 or s <= 0.01:
        return
    lw, lh = int(760 * s), int(800 * s)
    lap = Image.new("RGBA", (lw + 60, lh + 60), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    o = 30
    d.rectangle((o + 10, o + 14, o + lw + 10, o + lh + 14), fill=(0, 0, 0, 120))
    d.rectangle((o, o, o + lw, o + lh), fill=(238, 220, 176, 255), outline=(120, 84, 44, 255), width=6)
    d.rectangle((o + 26 * s, o + 26 * s, o + lw - 26 * s, o + lh - 26 * s), outline=(170, 124, 60, 255), width=3)
    for i in (0.17,):
        d.line((o + lw * i, o + 40 * s, o + lw * i, o + lh - 40 * s), fill=(190, 150, 90, 255), width=3)
    ih = im = 0
    nh, nm = sum(not x[2] for x in NASKAH), sum(x[2] for x in NASKAH)
    pena = None
    for i, (a, b, red) in enumerate(NASKAH):
        y = o + (88 + i * 102) * s
        d.line((o + 40 * s, y + 44 * s, o + lw - 40 * s, y + 44 * s), fill=(205, 176, 122, 255), width=2)
        if red:
            p = clamp(merah * nm - im); im += 1
        else:
            p = clamp(hitam * nh - ih); ih += 1
        if p <= 0:
            continue
        f = se.font("judul", int((66 if red else 54) * s) + 1)
        isi = b[:max(1, int(round(len(b) * p)))]
        wr = (190, 24, 20) if red else (50, 36, 26)
        d.text((o + lw * .095, y), a, font=se.font("judul", int(44 * s) + 1), fill=wr, anchor="mm")
        d.text((o + lw * .21, y), isi, font=f, fill=wr, anchor="lm")
        if p < 1:
            pena = (o + lw * .21 + f.getlength(isi), y + 14 * s, wr)
    if pena:
        x, y, wr = pena
        g = math.sin(t * 22) * 4
        d.polygon([(x, y + g), (x + 26 * s, y - 40 * s + g), (x + 150 * s, y - 210 * s + g), (x + 70 * s, y - 60 * s + g)],
                  fill=(250, 250, 245, 255), outline=(90, 70, 50, 255))
        d.line((x, y + g, x + 140 * s, y - 195 * s + g), fill=(90, 70, 50, 255), width=4)
    se.tempel(img, lap, alpha, (int(cx - lap.width / 2), int(cy - lap.height / 2)))


_DINDING = {}


def dinding_roma(img, cx, cy, s=1.0, alpha=1.0, merah=1.0, hitam=1.0):
    """Kalender dinding Romawi (ilustrasi, bukan salinan persis): kolom bulan, huruf hitam & merah."""
    if alpha <= 0.01 or s <= 0.01:
        return
    lw, lh = int(940 * s), int(600 * s)
    lap = Image.new("RGBA", (lw + 60, lh + 60), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    o = 30
    d.rectangle((o + 10, o + 14, o + lw + 10, o + lh + 14), fill=(0, 0, 0, 120))
    d.rectangle((o, o, o + lw, o + lh), fill=(236, 228, 206, 255), outline=(130, 110, 84, 255), width=8)
    bulan = ["IAN", "FEB", "MAR", "APR", "MAI", "IVN"]
    mr = (188, 30, 22, int(255 * clamp(merah)))
    ht = (45, 38, 34, int(255 * clamp(hitam)))
    lt = Image.new("RGBA", lap.size, (0, 0, 0, 0))
    dt = ImageDraw.Draw(lt)
    kw = lw / 6
    for i, b in enumerate(bulan):
        x = o + kw * i
        if i:
            d.line((x, o + 10, x, o + lh - 10), fill=(180, 164, 134, 255), width=3)
        dt.text((x + kw / 2, o + 50 * s), "K·" + b, font=se.font("judul", int(42 * s) + 1), fill=mr, anchor="mm")
        for j in range(11):
            y = o + (108 + j * 45) * s
            h = "ABCDEFGH"[(i * 5 + j) % 8]
            m = h == "A"
            f = se.font("judul", int(34 * s) + 1)
            dt.text((x + kw * .22, y), h, font=f, fill=mr if m else ht, anchor="mm")
            isi = {4: "NON", 8: "EID"}.get(j, "FNC"[(i + j) % 3])
            dt.text((x + kw * .62, y), isi, font=f, fill=mr if j in (4, 8) else ht, anchor="mm")
    lap.alpha_composite(lt)
    # retakan
    rng = random.Random(9)
    d = ImageDraw.Draw(lap)
    for _ in range(7):
        x, y = o + rng.uniform(.05, .95) * lw, o + rng.uniform(.05, .8) * lh
        for _ in range(5):
            x2, y2 = min(o + lw - 8, x + rng.uniform(-22, 30) * s), min(o + lh - 8, y + rng.uniform(8, 34) * s)
            d.line((x, y, x2, y2), fill=(150, 134, 108, 255), width=3)
            x, y = x2, y2
    se.tempel(img, lap, alpha, (int(cx - lap.width / 2), int(cy - lap.height / 2)))


def tetes(d, x, y, r, warna):
    d.polygon([(x, y - r * 1.9), (x - r * .86, y - r * .4), (x + r * .86, y - r * .4)], fill=warna + (255,))
    d.ellipse((x - r, y - r, x + r, y + r), fill=warna + (255,))


_MASKOT = None


def maskot():
    global _MASKOT
    if _MASKOT is None and MASKOT.exists():
        m = Image.open(MASKOT).convert("RGBA").crop((140, 90, 940, 870))
        _MASKOT = m.resize((380, int(380 * m.height / m.width)), Image.LANCZOS)
    return _MASKOT


# ------------------------------------------------------------------ adegan

def a_hook(c):
    img = latar((120, 18, 20), (24, 6, 10), (255, 110, 70), 0.6 + 0.12 * math.sin(c.t * 6), 960)
    d = ImageDraw.Draw(img, "RGBA")
    s = 0.92 + 0.08 * back_out(c.t / 0.3)
    besar(d, (540, 330), "TANGGAL LIBUR", int(84 * s), PUTIH, stroke=12)
    besar(d, (540, 460), "KENAPA MERAH?", int(106 * s), KUNING, stroke=14)
    tb, tk, tj = w(c, "besok"), w(c, "kenapa", 2), w(c, "jawabannya")
    # A: angka 25 raksasa (t=0) -> B: kalender -> C: biru? -> D: umur
    a = 1 - pw(c, tb)
    if a > 0:
        kalender(img, 540, 930, "DESEMBER", "25", "tanggal merah", MERAH_TGL, 1.5 * s, a,
                 sudut=math.sin(c.t * 3) * 3, warna_besar=MERAH_TGL)
    b = pw(c, tb) * (1 - pw(c, tj))
    if b > 0:
        biru = pw(c, w(c, "biru")) if c.t > tk else 0
        warna = se.lerp_rgb(MERAH_TGL, (30, 90, 210), biru)
        kal_dinding(img, 540, 930, 1.0 * (0.9 + 0.1 * sk(c, tb)), b, sorot=pw(c, w(c, "empat"), .5), warna=warna,
                    denyut=pw(c, w(c, "semua")) * (0.5 + 0.5 * math.sin(c.t * 9)))
        x = pw(c, w(c, "empat")) * (1 - pw(c, tk)) * b
        cap(img, 540, 1320, "LIBUR 4 HARI", x, sk(c, w(c, "empat")), sudut=-4, uk=80)
    g = pw(c, tj)
    if g > 0:
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 720), "LEBIH TUA DARI", int(84 * sk(c, tj)) + 1, PUTIH, alpha=g, stroke=12)
        q = w(c, "dua")
        besar(d, (540, 940), "2.000", int(270 * sk(c, q)) + 1, KUNING, alpha=pw(c, q), stroke=18)
        besar(d, (540, 1150), "TAHUN", int(140 * sk(c, q + .3)) + 1, PUTIH, alpha=pw(c, q + .3), stroke=14)
    return img


def a_1946(c):
    kamera = se.kamera_antara(cam(NUS, -2, 116, 0.95), cam(NUS, -4, 112, 1.25), clamp(c.t / c.d))
    img = se.render_peta(NUS, kamera)
    se.tint(img, (14, 8, 4), 0.3)
    d = ImageDraw.Draw(img, "RGBA")
    t0 = w(c, "seribu")
    besar(d, (540, 440), "1946", int(190 * sk(c, t0)) + 1, KUNING, alpha=pw(c, t0), stroke=15)
    te, ti = w(c, "belum"), w(c, "isinya")
    a = pw(c, te) * (1 - pw(c, ti))
    se.kartu(img, 540, 700, "Indonesia", "belum genap setahun merdeka", MERAH, alpha=a, tiang=False, skala=1.5 * sk(c, te))
    ta = w(c, "aturan")
    ubin(img, 540, 960, "", "ATURAN HARI RAYA", "Penetapan Pemerintah No. 2/Um", MERAH_TUA, sk(c, ta), a * pw(c, ta),
         lw=860, lh=190, uk=62)
    besar(d, (540, 620), "4 KELOMPOK", int(86 * sk(c, ti)) + 1, PUTIH, alpha=pw(c, ti), stroke=11)
    for i, (kata, nama, warna) in enumerate((("umum", "Hari raya umum", COKLAT), ("islam", "Hari raya Islam", HIJAU_TUA),
                                             ("kristen", "Hari raya Kristen", BIRU),
                                             ("tionghoa", "Hari raya Tionghoa", MERAH_TUA))):
        m = w(c, kata)
        ubin(img, 540, 760 + i * 160, i + 1, nama, "", warna, sk(c, m), pw(c, m), lw=800, lh=136, uk=56)
    hdr(img, "Aturan libur zaman awal merdeka")
    return img


def a_1953(c):
    img = latar((40, 34, 22), (12, 10, 8), (255, 200, 120), 0.4)
    d = ImageDraw.Draw(img, "RGBA")
    td, tl = w(c, "dipangkas"), w(c, "alasannya")
    besar(d, (540, 440), "1953", int(190 * sk(c, 0.1)) + 1, KUNING, stroke=15)
    # lembar-lembar libur yang jatuh
    for i in range(6):
        x = 210 + (i % 3) * 330
        y = 720 + (i // 3) * 270
        jatuh = clamp((c.t - td - (i % 3) * .18) / 1.0) if i in (1, 3, 5) else 0
        kalender(img, x, y + jatuh ** 2 * 1300, "LIBUR", "", "", MERAH_TGL, 0.5, 1 - jatuh * .6, sudut=jatuh * 80 * (1 if i % 2 else -1))
        if jatuh == 0:
            se.teks(ImageDraw.Draw(img, "RGBA"), (x, y + 20), str((1, 17, 25, 1, 10, 12)[i]), 90, MERAH_TGL, nama_font="caption")
    cap(img, 540, 850, "DIPANGKAS", pw(c, td) * (1 - pw(c, tl)), sk(c, td), sudut=-7, uk=130)
    te = w(c, "demi")
    ubin(img, 540, 1270, "", "demi pembangunan nasional", "alasan resmi di aturannya", COKLAT, sk(c, te), pw(c, te), lw=900, lh=170, uk=56)
    hdr(img, "Kebanyakan libur?")
    return img


def a_cuti(c):
    img = latar((20, 44, 84), (8, 12, 28), (150, 190, 255), 0.4)
    d = ImageDraw.Draw(img, "RGBA")
    t2 = w(c, "dua")
    besar(d, (540, 430), "CUTI BERSAMA?", int(108 * back_out(c.t / .3)) + 1, KUNING, stroke=13)
    a = 1 - pw(c, t2)
    kalender(img, 540, 880, "DESEMBER", "24", "besok, cuti bersama", (200, 80, 50), 1.35, a, sudut=math.sin(c.t * 3) * 2)
    kalender(img, 540, 850, "DESEMBER 2002", "26", "cuti bersama Natal", MERAH_TUA, 1.35 * sk(c, t2), pw(c, t2), sudut=-3, warna_besar=MERAH_TGL)
    tu = w(c, "umurnya")
    cap(img, 540, 1290, "BELUM 25 TAHUN", pw(c, tu), sk(c, tu), sudut=-4, uk=90)
    hdr(img, "Ternyata masih muda")
    return img


def a_naskah(c):
    img = latar((70, 44, 20), (16, 10, 8), (255, 190, 100), 0.5 + .08 * math.sin(c.t * 7), 900)
    d = ImageDraw.Draw(img, "RGBA")
    te = w(c, "di")
    a = 1 - pw(c, te)
    besar(d, (540, 720), "TAPI MERAHNYA…", int(100 * back_out(c.t / .3)) + 1, PUTIH, alpha=a, stroke=12)
    tj = w(c, "jauh")
    besar(d, (540, 900), "JAUH LEBIH TUA", int(112 * sk(c, tj)) + 1, KUNING, alpha=a * pw(c, tj), stroke=13)
    b = pw(c, te)
    if b > 0:
        th, tm = w(c, "hitam"), w(c, "tinta", 2)
        besar(d, (540, 430), "EROPA ABAD PERTENGAHAN", 64, KUNING, alpha=b, stroke=10)
        naskah_tua(img, 540, 900, 1.0 * (.9 + .1 * sk(c, te)), b, hitam=clamp((c.t - te - .6) / max(.5, th + .5 - te - .6)),
                   merah=clamp((c.t - tm + .6) / 1.3), t=c.t)
        hb, hr = w(c, "biasa"), w(c, "raya")
        se.kartu(img, 780, 1120, "Hari biasa", "tinta hitam", TINTA, alpha=pw(c, hb) * (1 - pw(c, hr)), tiang=False, skala=1.3 * sk(c, hb))
        cap(img, 700, 1300, "TINTA MERAH!", pw(c, tm), sk(c, tm), sudut=-6, uk=84)
    hdr(img, "Kalender tulisan tangan")
    return img


def a_redletter(c):
    img = latar((22, 30, 60), (8, 8, 20), (255, 120, 100), 0.4)
    d = ImageDraw.Draw(img, "RGBA")
    t1, t2 = w(c, "red"), w(c, "hari", 2)
    a = pw(c, t1)
    se.kartu(img, 540, 540, "Bahasa Inggris", "buat hari yang istimewa", BIRU, alpha=pw(c, .2), tiang=False, skala=1.5 * sk(c, .2))
    for i, (k, s) in enumerate((("RED", 200), ("LETTER", 200), ("DAY", 200))):
        m = t1 + i * .22
        besar(d, (540, 730 + i * 185), k, int(s * sk(c, m)) + 1, (255, 70, 60) if i == 0 else PUTIH, alpha=pw(c, m), stroke=15)
    ubin(img, 540, 1290, "", "hari berhuruf merah", "", MERAH_TGL, sk(c, t2), pw(c, t2), lw=800, lh=130, uk=62, tinta=MERAH_TUA)
    hdr(img, "Jejaknya di bahasa")
    return img


def a_rubrik(c):
    img = latar((96, 36, 22), (20, 8, 8), (255, 150, 90), 0.5)
    d = ImageDraw.Draw(img, "RGBA")
    tr, tt = w(c, "rubrica"), w(c, "tanah")
    # koran
    k = pw(c, .05)
    se.panel(img, (150, 420, 930, 760), alpha=k, warna=(240, 236, 226))
    d = ImageDraw.Draw(img, "RGBA")
    se.teks(d, (540, 500), "RUBRIK", int(110 * sk(c, .1)) + 1, TINTA, nama_font="judul", alpha=k)
    for i in range(3):
        for j in range(4):
            x0 = 195 + i * 240
            d.line((x0, 600 + j * 34, x0 + (205 if j < 3 else 130), 600 + j * 34), fill=(120, 110, 100, int(200 * k)), width=8)
    a = pw(c, tr)
    if a > 0:
        d.line((540, 780, 540, 780 + 90 * a), fill=PUTIH + (255,), width=12)
        d.polygon([(505, 860), (575, 860), (540, 905)], fill=PUTIH + (int(255 * a),))
        besar(d, (540, 985), "RUBRICA", int(150 * sk(c, tr)) + 1, KUNING, alpha=a, stroke=14)
    b = pw(c, tt)
    if b > 0:
        d.ellipse((230, 1130, 850, 1360), fill=(176, 58, 34, int(255 * b)))
        d.ellipse((300, 1110, 780, 1290), fill=(200, 76, 44, int(255 * b)))
        besar(d, (540, 1210), "TANAH MERAH", int(84 * sk(c, tt)) + 1, PUTIH, alpha=b, stroke=11)
    hdr(img, "Rubrik di koran")
    return img


def a_anzio(c):
    t0, t1, t2 = w(c, "di"), w(c, "ditemukan"), w(c, "umurnya")
    kamera = se.kamera_antara(cam(LAUT_TENGAH, 42, 12.5, 0.75), cam(LAUT_TENGAH, 41.6, 12.6, 1.7), se.prog(c.t, .3, t1))
    img = se.render_peta(LAUT_TENGAH, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    a = pw(c, t1)
    besar(d, (540, 450), "ADA YANG LEBIH TUA" if c.t < w(c, "tahun") else "1915", 84 if c.t < w(c, "tahun") else 170, KUNING, alpha=1 - a, stroke=13)
    p = pw(c, t0)
    if p > 0 and a < 1:
        x, y = titik(img, kamera, LAUT_TENGAH, ANZIO, denyut=p * .8)
        se.kartu(img, x, y - 16, "ANZIO", "Italia, selatan Roma", MERAH, alpha=p, skala=1.6 * sk(c, t0))
    if a > 0:
        se.tint(img, (20, 12, 6), .62 * a)
        tm, th = w(c, "merah"), w(c, "hitam")
        dua = w(c, "hurufnya")
        # sebelum "dua warna": semua tampak samar; lalu hitam menyala, lalu merah
        dinding_roma(img, 540, 850, 1.0 * (.9 + .1 * sk(c, t1)), a, hitam=.35 + .65 * pw(c, th),
                     merah=.35 + .65 * pw(c, tm, .4))
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 430), "KALENDER ROMAWI", int(90 * sk(c, t1)) + 1, PUTIH, alpha=a, stroke=12)
        cap(img, 540, 1260, "2.000+ TAHUN", pw(c, t2) * (1 - pw(c, dua)), sk(c, t2), sudut=-4, uk=104, warna=COKLAT)
        besar(d, (285, 1270), "HITAM", int(100 * sk(c, th)) + 1, (40, 34, 32), alpha=pw(c, th), sw=PUTIH, stroke=12)
        if pw(c, tm) > 0:
            se.glow(img, 750, 1270, 300, (255, 60, 40), 1.0 * pw(c, tm))
            d = ImageDraw.Draw(img, "RGBA")
        besar(d, (755, 1270), "MERAH", int(120 * sk(c, tm)) + 1, (255, 60, 50), alpha=pw(c, tm), sw=PUTIH, stroke=12)
    hdr(img, "Kalender dinding")
    return img


def a_arti(c):
    img = latar((110, 20, 22), (20, 6, 10), (255, 130, 80), 0.5)
    d = ImageDraw.Draw(img, "RGBA")
    t1, t2, t3 = w(c, "merah", 2), w(c, "kebiasaan"), w(c, "nempel")
    a = 1 - pw(c, t2)
    besar(d, (540, 520), "MERAH = LIBUR", int(112 * back_out(c.t / .3)) + 1, PUTIH, alpha=a, stroke=13)
    cr = pw(c, w(c, "tanda"), .4) * a
    if cr > 0 and a > .5:
        d.line((110, 530, 110 + 860 * cr, 510), fill=(255, 214, 10, 255), width=20)
    if a > 0:
        tetes(d, 540, 780, 70 + 6 * math.sin(c.t * 5), (225, 30, 28))
    tp = w(c, "penting")
    besar(d, (540, 990), "MERAH =", int(110 * sk(c, t1)) + 1, PUTIH, alpha=pw(c, t1) * a, stroke=13)
    besar(d, (540, 1160), "PENTING!", int(180 * sk(c, tp)) + 1, KUNING, alpha=pw(c, tp) * a, stroke=16)
    b = pw(c, t2)
    if b > 0:
        besar(d, (540, 430), "TULISAN TANGAN" if c.t < w(c, "mesin") else ("MESIN CETAK" if c.t < t3 else "DINDING RUMAHMU"), 92, KUNING, alpha=b, stroke=12)
        g = pw(c, t3, .4)
        naskah_tua(img, 300, 830, .56, b * (1 - g))
        m = pw(c, w(c, "mesin")) * (1 - g)
        if m > 0:
            d = ImageDraw.Draw(img, "RGBA")
            panah(d, 535, 625, 830, PUTIH, m)
            kalender(img, 820, 830, "CETAK", "25", "", MERAH_TGL, .85 * sk(c, w(c, "mesin")), m, warna_besar=MERAH_TGL)
        kal_dinding(img, 540, 900, 1.02 * (.85 + .15 * sk(c, t3)), g, denyut=.5 + .5 * math.sin(c.t * 7))
    hdr(img, "Jadi, kenapa merah?")
    return img


def a_penutup(c):
    img = latar((110, 20, 22), (20, 6, 10), (255, 150, 90), 0.5, 960)
    d = ImageDraw.Draw(img, "RGBA")
    tf = w(c, "follow")
    a = 1 - pw(c, tf)
    if a > 0:
        tk = w(c, "tanggal")
        besar(d, (540, 330), "SELAMAT LIBUR!" if c.t < tk else "TANGGAL MERAH", 96, PUTIH, alpha=a, stroke=12)
        besar(d, (540, 450), "24–27 DESEMBER" if c.t < tk else "FAVORIT KAMU?", 100, KUNING, alpha=a, stroke=12)
        kal_dinding(img, 540, 910, 1.0, a, sorot=pw(c, .3, .5), denyut=.5 + .5 * math.sin(c.t * 7), sudut=math.sin(c.t * 2) * 1.2)
        cap(img, 540, 1330, "TULIS DI KOMENTAR", a * pw(c, w(c, "paling")), sk(c, w(c, "paling")), sudut=-3, uk=68)
    e = pw(c, tf)
    if e > 0:
        se.tint(img, (10, 6, 14), 0.5 * e)
        m = maskot()
        if m is not None:
            loncat = abs(math.sin(c.t * 5)) * 18
            se.tempel(img, m, e, (540 - m.width // 2, int(520 - loncat)))
        lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lap)
        s = sk(c, tf)
        w2 = 380 * s
        dl.rounded_rectangle((540 - w2, 920, 540 + w2, 1050), 40, fill=(200, 52, 44, 245))
        dl.text((540, 985), "NGOMONGIN SEJARAH", font=se.font("caption", int(56 * s) + 1), fill=PUTIH, anchor="mm")
        dl.text((540, 1120), "Follow buat cerita berikutnya", font=se.font("ui", 46), fill=PUTIH, anchor="mm",
                stroke_width=4, stroke_fill=(0, 0, 0))
        se.tempel(img, lap, e)
    return img


ADEGAN = [
    Adegan("hook", "Kenapa tanggal libur warnanya merah? Besok mulai libur Natal, empat hari. Semua "
                   "orang nyari angka merah. Tapi kenapa merah? Kenapa bukan biru? Jawabannya, lebih tua dari "
                   "dua ribu tahun.", a_hook, transisi=False),
    Adegan("1946", "Kita mundur dulu ke tahun seribu sembilan ratus empat puluh enam. Belum setahun merdeka, "
                   "Indonesia udah punya aturan hari raya. Isinya empat kelompok: umum, Islam, Kristen, dan Tionghoa.",
           a_1946),
    Adegan("1953", "Tujuh tahun kemudian, jumlah hari libur malah dipangkas. Alasannya? Demi pembangunan nasional.", a_1953),
    Adegan("cuti", "Kalau cuti bersama? Baru ada tahun dua ribu dua. Umurnya belum dua puluh lima tahun.",
           a_cuti, transisi=False),
    Adegan("naskah", "Nah, tapi merahnya, jauh lebih tua. Di Eropa abad pertengahan, kalender ditulis tangan. Hari "
                     "biasa, pakai tinta hitam. Hari raya? Tinta merah.", a_naskah, transisi=False),
    Adegan("redletter", "Makanya dalam bahasa Inggris, hari istimewa disebut red letter day. Hari berhuruf merah.",
           a_redletter),
    Adegan("rubrik", "Kata rubrik di koran juga, asalnya dari bahasa Latin, rubrica. "
                     "Artinya, tanah merah.", a_rubrik),
    Adegan("anzio", "Tapi ada yang lebih tua lagi. Tahun seribu sembilan ratus lima belas, di Anzio, Italia, "
                    "ditemukan kalender dinding Romawi. Umurnya, lebih dari dua ribu tahun. Dan hurufnya udah dicat "
                    "dua warna: hitam, dan merah.", a_anzio),
    Adegan("arti", "Jadi awalnya, merah itu bukan tanda libur. Merah itu tanda, hari ini penting. Kebiasaan itu "
                   "kebawa ke mesin cetak, dan sekarang, nempel di dinding rumah kamu.", a_arti, transisi=False),
    Adegan("penutup", "Selamat libur panjang! Tanggal merah mana yang paling kamu tunggu? Follow Ngomongin Sejarah "
                      "buat cerita berikutnya!", a_penutup),
]
