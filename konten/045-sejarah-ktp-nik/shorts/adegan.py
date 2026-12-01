"""Shorts ±88 detik: Dulu di balik KTP ada sumpah — sejarah KTP & NIK di Indonesia.

Hook: KTP zaman Jepang (1942–1945) memuat kalimat sumpah setia ke tentara Jepang di baliknya → zaman Belanda:
Verklaring van Ingezetenschap (± 1929, Batavia, 15×10 cm, 1,5 gulden, lewat kontrolir) → Jepang → merdeka: Surat
Tanda Kewarganegaraan Indonesia (kertas, tulis tangan / mesin tik) → re-hook → 1977 KTP laminasi (foto ditempel,
tanda tangan camat) → masalah KTP ganda (satu orang sampai belasan KTP; 9 juta data ganda saat perekaman 2011) →
UU 23/2006: NIK unik, tunggal, seumur hidup → e-KTP diluncurkan Februari 2011 (chip, sidik jari) → payoff: arti 16
digit NIK, tanggal lahir perempuan + 40 → sekarang: RUU Adminduk, NIK identitas tunggal.

Tren: "nomor induk kependudukan" di Google Trends Indonesia (1–2 Des 2026), RUU Adminduk (NIK identitas tunggal).
Visual: ilustrasi kartu identitas tiap zaman, peta Nusantara bergaya perkamen. Wajah tidak digambar (siluet polos).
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

NAMA_FILE = "sejarah-ktp-nik-shorts"
SUARA = "id-ID-ArdiNeural"
KECEPATAN = "+15%"
NADA = "-2Hz"
JUDUL = "SEJARAH KTP"

MASKOT = Path(__file__).resolve().parents[3] / "branding" / "maskot.png"
KREM = (247, 236, 208)
KREM_LABEL = (240, 225, 190)
BIRU = (30, 80, 150)
BIRU_KTP = (40, 110, 190)
HIJAU_TUA = (20, 110, 70)
KUNING = (255, 210, 60)
MERAH_TUA = (150, 30, 25)
ABU = (70, 70, 80)
COKLAT = (120, 90, 50)
UNGU = (120, 60, 150)
KERTAS = (236, 222, 186)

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
NUSA = Peta(90, 142, -16, 24, 60, [], [(-2, 114, 1.5), (0, 101, 1.2), (14, 106, 2), (-2, 121, 1.2)],
            seed=45, darat=pd.SEMUA)
BATAVIA = (-6.13, 106.82)


def cam(peta, lat, lon, zoom):
    x, y = peta.px(lat, lon)
    return (x, y, zoom)


def layar(peta, kamera, ll):
    return kamera.layar(*peta.px(*ll))


def label(d, xy, isi, uk=40, warna=TINTA, alpha=1.0, font="tangan"):
    se.teks(d, xy, isi, uk, warna, nama_font=font, stroke=5, stroke_warna=KREM_LABEL, alpha=alpha)


def hdr(img, sub="Dari kertas sampai NIK", alpha=1.0):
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


# ------------------------------------------------------------------ ilustrasi kartu identitas


def _coretan(d, x0, y0, x1, n, jarak, warna, seed, tebal=3):
    """Baris-baris tulisan tangan (garis bergelombang)."""
    rnd = random.Random(seed)
    for i in range(n):
        y = y0 + i * jarak
        xe = x1 - rnd.randint(0, int((x1 - x0) * 0.35))
        pts = []
        x = x0
        while x < xe:
            pts.append((x, y + math.sin(x * 0.11 + i) * 4 + rnd.uniform(-2, 2)))
            x += 7
        if len(pts) > 1:
            d.line(pts, fill=warna, width=tebal)


def _baris_ketik(d, x0, y0, label_list, jarak, uk, warna):
    f = se.font("ui", uk)
    for i, isi in enumerate(label_list):
        d.text((x0, y0 + i * jarak), isi, font=f, fill=warna, anchor="lm")


def _siluet(d, box, latar=(170, 175, 185), warna=(95, 100, 115)):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=latar, outline=(60, 60, 70), width=3)
    cx = (x0 + x1) / 2
    w = x1 - x0
    h = y1 - y0
    d.ellipse((cx - w * 0.2, y0 + h * 0.16, cx + w * 0.2, y0 + h * 0.52), fill=warna)
    d.chord((cx - w * 0.42, y0 + h * 0.58, cx + w * 0.42, y1 + h * 0.45), 180, 360, fill=warna)


def gambar_kartu(gaya, belakang=False, seed=1):
    """Kembalikan Image RGBA kartu identitas sesuai zaman."""
    if gaya == "belanda":
        w, h = 600, 400
        im = Image.new("RGBA", (w + 24, h + 24), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rectangle((16, 18, w + 16, h + 18), fill=(0, 0, 0, 90))
        d.rectangle((4, 4, w + 4, h + 4), fill=(240, 228, 196, 255), outline=(110, 80, 45, 255), width=5)
        d.rectangle((18, 18, w - 10, h - 10), outline=(150, 115, 70, 255), width=2)
        d.text((w / 2 + 4, 58), "VERKLARING VAN", font=se.font("judul", 34), fill=(70, 45, 25), anchor="mm")
        d.text((w / 2 + 4, 100), "INGEZETENSCHAP", font=se.font("judul", 40), fill=(70, 45, 25), anchor="mm")
        _coretan(d, 50, 160, 420, 5, 40, (60, 50, 120, 255), seed)
        # cap timbul
        for r, a in ((70, 70), (56, 50)):
            d.ellipse((w - 130 - r, h - 110 - r, w - 130 + r, h - 110 + r), outline=(150, 120, 80, a + 80), width=4)
        d.text((w - 130, h - 110), "1,5 f", font=se.font("judul", 30), fill=(130, 100, 60), anchor="mm")
        d.line([(60, h - 50), (110, h - 70), (140, h - 45), (190, h - 75), (230, h - 50)], fill=(60, 50, 120), width=3)
        return im
    if gaya == "jepang":
        w, h = 760, 420
        im = Image.new("RGBA", (w + 24, h + 24), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rectangle((16, 18, w + 16, h + 18), fill=(0, 0, 0, 100))
        d.rectangle((4, 4, w + 4, h + 4), fill=(232, 216, 176, 255), outline=(100, 70, 40, 255), width=5)
        rnd = random.Random(seed)
        if not belakang:
            d.ellipse((40, 40, 160, 160), fill=(200, 30, 30, 255))
            _coretan(d, 200, 60, 720, 1, 0, (70, 45, 25, 255), seed + 3, 8)
            _coretan(d, 200, 150, 720, 6, 38, (50, 40, 30, 255), seed)
            _siluet(d, (50, 200, 170, 360), latar=(210, 200, 170), warna=(120, 105, 85))
        else:
            for col in range(14):
                x = w - 50 - col * 48
                y = 40
                while y < h - 60:
                    ln = rnd.randint(14, 30)
                    d.line((x, y, x, y + ln), fill=(50, 40, 30, 255), width=6)
                    y += ln + rnd.randint(8, 16)
            d.ellipse((w - 170, h - 170, w - 50, h - 50), outline=(200, 30, 30, 255), width=6)
        return im
    if gaya == "merdeka":
        w, h = 600, 400
        im = Image.new("RGBA", (w + 24, h + 24), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rectangle((16, 18, w + 16, h + 18), fill=(0, 0, 0, 90))
        d.rectangle((4, 4, w + 4, h + 4), fill=(242, 236, 215, 255), outline=(90, 70, 40, 255), width=5)
        d.rectangle((4, 4, w + 4, 30), fill=(205, 30, 35, 255))
        d.rectangle((4, 30, w + 4, 56), fill=(255, 255, 255, 255))
        d.text((w / 2 + 4, 92), "SURAT TANDA", font=se.font("judul", 32), fill=(60, 40, 20), anchor="mm")
        d.text((w / 2 + 4, 132), "KEWARGANEGARAAN", font=se.font("judul", 36), fill=(60, 40, 20), anchor="mm")
        _baris_ketik(d, 50, 190, ["Nama   : ..................", "Lahir  : ..................",
                                  "Alamat : .................."], 46, 28, (40, 40, 40))
        d.line([(380, h - 40), (420, h - 70), (450, h - 42), (500, h - 72), (540, h - 45)], fill=(40, 40, 120), width=3)
        return im
    if gaya == "laminasi":
        w, h = 640, 400
        im = Image.new("RGBA", (w + 24, h + 24), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((16, 18, w + 16, h + 18), 20, fill=(0, 0, 0, 90))
        d.rounded_rectangle((4, 4, w + 4, h + 4), 20, fill=(214, 228, 236, 255), outline=(150, 170, 185, 255), width=5)
        d.rounded_rectangle((18, 18, w - 10, h - 10), 12, fill=(250, 246, 225, 255))
        d.text((w / 2 + 4, 56), "KARTU TANDA PENDUDUK", font=se.font("judul", 34), fill=(40, 60, 90), anchor="mm")
        _siluet(d, (40, 100, 190, 300))
        _baris_ketik(d, 220, 120, ["Nama", "Tgl. Lahir", "Alamat", "Agama"], 44, 26, (60, 60, 70))
        _coretan(d, 360, 120, 600, 4, 44, (40, 40, 110, 255), seed, 3)
        d.text((480, h - 72), "Camat", font=se.font("ui", 22), fill=(60, 60, 70), anchor="mm")
        d.line([(420, h - 40), (450, h - 60), (480, h - 38), (520, h - 62), (550, h - 40)], fill=(40, 40, 120), width=3)
        # kilau plastik
        d.polygon([(w * 0.55, 4), (w * 0.72, 4), (w * 0.4, h + 4), (w * 0.23, h + 4)], fill=(255, 255, 255, 70))
        return im
    # ektp
    w, h = 640, 400
    im = Image.new("RGBA", (w + 24, h + 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((16, 18, w + 16, h + 18), 26, fill=(0, 0, 0, 100))
    g = np.linspace(0, 1, w, dtype=np.float32)[None, :, None]
    arr = (np.array((150, 200, 240), np.float32) * (1 - g) + np.array((60, 130, 210), np.float32) * g).repeat(h, axis=0)
    kart = Image.fromarray(arr.astype(np.uint8), "RGB").convert("RGBA")
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), 26, fill=255)
    im.paste(kart, (4, 4), mask)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w + 4, h + 4), 26, outline=(30, 70, 130, 255), width=4)
    d.text((w / 2 + 4, 48), "KARTU TANDA PENDUDUK", font=se.font("judul", 32), fill=(20, 40, 80), anchor="mm")
    d.text((40, 100), "NIK", font=se.font("caption", 34), fill=(20, 40, 80), anchor="lm")
    d.text((120, 100), ": 9901 0145 0598 0001", font=se.font("ui", 32), fill=(20, 30, 60), anchor="lm")
    _baris_ketik(d, 40, 160, ["Nama", "Tempat/Tgl Lahir", "Alamat"], 44, 24, (20, 40, 80))
    _siluet(d, (470, 140, 610, 330), latar=(200, 60, 60), warna=(140, 35, 35))
    # chip
    d.rounded_rectangle((330, 250, 420, 320), 10, fill=(225, 190, 90, 255), outline=(150, 115, 40, 255), width=3)
    for yy in (272, 298):
        d.line((330, yy, 420, yy), fill=(150, 115, 40, 255), width=2)
    d.line((375, 250, 375, 320), fill=(150, 115, 40, 255), width=2)
    return im


_KARTU = {}


def kartu_id(img, cx, cy, gaya, s=1.0, alpha=1.0, rot=0.0, belakang=False):
    if alpha <= 0.01 or s <= 0.01:
        return
    kunci = (gaya, belakang)
    if kunci not in _KARTU:
        _KARTU[kunci] = gambar_kartu(gaya, belakang)
    k = _KARTU[kunci]
    if abs(s - 1) > 0.005:
        k = k.resize((max(1, int(k.width * s)), max(1, int(k.height * s))), Image.BICUBIC)
    if abs(rot) > 0.05:
        k = k.rotate(rot, Image.BICUBIC, expand=True)
    se.tempel(img, k, alpha, (int(cx - k.width / 2), int(cy - k.height / 2)))


def balik(img, cx, cy, gaya, s, k, alpha=1.0):
    """Animasi kartu dibalik: k 0..1 (0 = depan, 1 = belakang)."""
    lebar = abs(math.cos(k * math.pi))
    bel = k > 0.5
    kunci = (gaya, bel)
    if kunci not in _KARTU:
        _KARTU[kunci] = gambar_kartu(gaya, bel)
    kk = _KARTU[kunci]
    nw = max(2, int(kk.width * s * max(lebar, 0.02)))
    nh = max(2, int(kk.height * s))
    kk = kk.resize((nw, nh), Image.BICUBIC)
    se.tempel(img, kk, alpha, (int(cx - nw / 2), int(cy - nh / 2)))


def stempel(img, cx, cy, isi, uk=70, warna=(200, 30, 30), alpha=1.0, rot=-12, s=1.0):
    if alpha <= 0.01 or s <= 0.01:
        return
    f = se.font("caption", int(uk * s) + 1)
    tw = int(f.getlength(isi)) + 70
    th = int(uk * s * 1.5) + 30
    lap = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    d.rounded_rectangle((6, 6, tw - 6, th - 6), 16, outline=tuple(warna) + (255,), width=8)
    d.text((tw / 2, th / 2), isi, font=f, fill=tuple(warna) + (255,), anchor="mm")
    lap = lap.rotate(rot, Image.BICUBIC, expand=True)
    se.tempel(img, lap, alpha, (int(cx - lap.width / 2), int(cy - lap.height / 2)))


# ------------------------------------------------------------------ adegan


def a_hook(c):
    img = _langit((60, 10, 12), (12, 4, 6))
    se.glow(img, 540, 760, 520, (230, 60, 40), 0.7)
    sk = lerp(1.18, 1.0, ease(clamp(c.t / 0.6)))
    goyang = math.sin(c.t * 1.6) * 2.5
    kartu_id(img, 540, 780, "jepang", 1.12 * sk, rot=6 + goyang, belakang=True)
    stempel(img, 560, 760, "SUMPAH SETIA", 78, s=sk)
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 1115), "DI BALIK KTP:", 112, PUTIH, stroke=10)
    besar(d, (540, 1245), "SUMPAH SETIA", 118, KUNING, stroke=10)
    a = c.p(0.3, 0.37) * (1 - c.p(0.66, 0.72))
    se.kartu(img, 540, 440, "Lagi rame: NIK jadi identitas tunggal", "RUU Adminduk", MERAH, alpha=a, tiang=False,
             skala=skl(c, 0.3))
    pita_teks(img, 440, "Satu angka di NIK-mu? Nanti di akhir…", alpha=c.p(0.72, 0.8), uk=42)
    hdr(img, alpha=c.p(0.86, 0.97))
    return img


def a_belanda(c):
    kamera = se.kamera_antara(cam(NUSA, -3, 110, 1.0), cam(NUSA, -6.6, 107.6, 2.2), c.p(0.0, 0.4))
    img = se.render_peta(NUSA, kamera)
    d = ImageDraw.Draw(img, "RGBA")
    x, y = layar(NUSA, kamera, BATAVIA)
    titik_merah(d, x, y, c.t, c.p(0.15, 0.25))
    label(d, (x + 10, y - 60), "Batavia", 48, alpha=c.p(0.15, 0.25))
    s = back_out((c.t / c.d) / 0.12)
    besar(d, (540, 470), "± 1929", int(120 * s) + 1, (255, 225, 150))
    kartu_id(img, 540, 900, "belanda", 1.2 * skl(c, 0.32, 0.12), c.p(0.32, 0.4), rot=-4)
    se.kartu(img, 300, 1240, "15 × 10 cm", "kertas bercap", COKLAT, alpha=c.p(0.62, 0.68), tiang=False,
             skala=skl(c, 0.62))
    se.kartu(img, 780, 1240, "Bayar 1,5 gulden", "urus ke kontrolir", MERAH_TUA, alpha=c.p(0.76, 0.82), tiang=False,
             skala=skl(c, 0.76))
    hdr(img, "Zaman Belanda")
    return img


def a_jepang(c):
    img = _langit((70, 20, 20), (20, 8, 8))
    se.glow(img, 540, 300, 600, (255, 200, 200), 0.25)
    d = ImageDraw.Draw(img, "RGBA")
    s = back_out((c.t / c.d) / 0.12)
    besar(d, (540, 450), "1942–1945", int(110 * s) + 1, (255, 225, 150))
    se.kartu(img, 540, 580, "Jepang datang, KTP diganti", "", MERAH, alpha=c.p(0.05, 0.12), tiang=False,
             skala=skl(c, 0.05))
    k = c.p(0.36, 0.5)
    balik(img, 540, 900, "jepang", 1.08, k, alpha=c.p(0.08, 0.16))
    if k > 0.99:
        stempel(img, 560, 890, "SUMPAH SETIA", 72, s=skl(c, 0.5, 0.08), alpha=c.p(0.5, 0.55))
    b = c.p(0.66, 0.73)
    if b > 0:
        pita_teks(img, 1210, "Halaman belakang: sumpah setia", uk=44, alpha=b)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 1300), "ke tentara Jepang", 42, PUTIH, nama_font="caption", stroke=5,
                stroke_warna=(25, 15, 5), alpha=b)
    hdr(img, "Zaman Jepang")
    return img


def a_merdeka(c):
    img = _LATAR.copy()
    d = ImageDraw.Draw(img, "RGBA")
    s = back_out((c.t / c.d) / 0.12)
    besar(d, (540, 450), "MERDEKA", int(110 * s) + 1, PUTIH)
    kartu_id(img, 540, 800, "merdeka", 1.25 * skl(c, 0.08, 0.12), c.p(0.08, 0.16), rot=3)
    se.kartu(img, 300, 1120, "Masih kertas", "tanpa laminasi", COKLAT, alpha=c.p(0.35, 0.41), tiang=False,
             skala=skl(c, 0.35))
    se.kartu(img, 780, 1120, "Tulis tangan", "atau mesin tik", COKLAT, alpha=c.p(0.45, 0.51), tiang=False,
             skala=skl(c, 0.45))
    a = c.p(0.68, 0.74)
    if a > 0:
        lap = Image.new("RGBA", (W, H), (15, 8, 6, 225))
        se.tempel(img, lap, a)
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 820), "Tapi masalah", 86, PUTIH, alpha=a)
        besar(d, (540, 930), "paling ribet…", 86, KUNING, alpha=a)
        se.teks(d, (540, 1040), "baru muncul belakangan", 46, PUTIH, nama_font="caption", alpha=c.p(0.78, 0.85))
    hdr(img, "Awal kemerdekaan")
    return img


def a_laminasi(c):
    img = _LATAR.copy()
    d = ImageDraw.Draw(img, "RGBA")
    s = back_out((c.t / c.d) / 0.12)
    besar(d, (540, 450), "1977", int(130 * s) + 1, (255, 225, 150))
    kartu_id(img, 540, 820, "laminasi", 1.3 * skl(c, 0.08, 0.12), c.p(0.08, 0.16), rot=-3)
    # kilau laminasi yang lewat
    k = c.p(0.3, 0.5)
    if 0 < k < 1:
        lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lap)
        x = lerp(80, 1000, k)
        dl.polygon([(x, 560), (x + 90, 560), (x - 60, 1080), (x - 150, 1080)], fill=(255, 255, 255, 120))
        se.tempel(img, lap, 1.0)
    se.kartu(img, 290, 1180, "Foto ditempel", "lalu dilapis plastik", BIRU, alpha=c.p(0.35, 0.42), tiang=False,
             skala=skl(c, 0.35))
    se.kartu(img, 790, 1180, "Diteken camat", "", BIRU, alpha=c.p(0.6, 0.66), tiang=False, skala=skl(c, 0.6))
    hdr(img, "KTP laminasi")
    return img


def a_ganda(c):
    img = _langit((35, 30, 40), (15, 12, 18))
    # kartu-kartu laminasi berjatuhan menumpuk
    n = 12
    rnd = random.Random(7)
    for i in range(n):
        mulai = 0.18 + i * 0.035
        k = c.p(mulai, mulai + 0.06)
        if k <= 0:
            continue
        x = 540 + rnd.uniform(-250, 250)
        y_akhir = 920 + rnd.uniform(-110, 120)
        y = lerp(y_akhir - 220, y_akhir, ease(k))
        kartu_id(img, x, y, "laminasi", 0.6, k, rot=rnd.uniform(-25, 25))
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 450), "KTP GANDA", 110, KUNING, alpha=c.p(0.0, 0.08))
    se.kartu(img, 540, 600, "Satu orang, banyak KTP", "dibikin di daerah berbeda", MERAH, alpha=c.p(0.12, 0.18),
             tiang=False, skala=skl(c, 0.12))
    b = c.p(0.62, 0.69)
    if b > 0:
        pita_teks(img, 1260, "Ada yang punya sampai belasan!", uk=46, alpha=b)
    hdr(img, "Masalah besar")
    return img


def kotak_digit(img, y, digit, warna_kelompok, alpha=1.0, sorot=None, tinggi=110, hapus=None):
    """16 kotak digit. warna_kelompok: list warna per digit. sorot: set index yang di-highlight."""
    if alpha <= 0.01:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    lebar = 58
    jarak = 4
    celah = 16
    total = 16 * lebar + 15 * jarak + 2 * celah
    x = (W - total) / 2
    f = se.font("caption", 56)
    for i, ch in enumerate(digit):
        if i in (6, 12):
            x += celah
        w = warna_kelompok[i]
        on = sorot is None or i in sorot
        isi = (250, 246, 235, 255) if on else (120, 115, 105, 200)
        d.rounded_rectangle((x, y - tinggi / 2, x + lebar, y + tinggi / 2), 10, fill=isi,
                            outline=tuple(w) + (255,), width=5)
        d.text((x + lebar / 2, y), ch, font=f, fill=tuple(w) + (255,) if on else (60, 55, 50, 255), anchor="mm")
        x += lebar + jarak
    se.tempel(img, lap, alpha)


DIGIT_COWOK = "9901010505980001"
DIGIT_CEWEK = "9901014505980001"
WARNA_DIGIT = [BIRU] * 6 + [MERAH] * 6 + [HIJAU_TUA] * 4


def a_nik(c):
    img = _LATAR.copy()
    d = ImageDraw.Draw(img, "RGBA")
    s = back_out((c.t / c.d) / 0.12)
    besar(d, (540, 450), "2006", int(130 * s) + 1, (255, 225, 150))
    se.kartu(img, 540, 590, "UU Administrasi Kependudukan", "", BIRU, alpha=c.p(0.05, 0.12), tiang=False,
             skala=skl(c, 0.05))
    a = c.p(0.3, 0.4)
    if a > 0:
        se.panel(img, (110, 700, 970, 1000), alpha=a)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 780), "Satu orang = satu nomor", 50, TINTA, nama_font="judul", alpha=a)
        se.teks(d, (540, 860), "unik · tunggal · seumur hidup", 40, (90, 70, 50), alpha=c.p(0.4, 0.48))
        se.teks(d, (540, 935), "berlaku sampai meninggal", 32, (110, 90, 60), nama_font="ui", alpha=c.p(0.5, 0.56))
    b = c.p(0.66, 0.72)
    if b > 0:
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 1090), "NIK", int(110 * skl(c, 0.66)) + 1, KUNING, b)
        kotak_digit(img, 1230, "################", [ABU] * 16, alpha=c.p(0.76, 0.84), tinggi=90)
        se.teks(d, (540, 1310), "16 digit", 40, PUTIH, nama_font="caption", stroke=5, stroke_warna=(25, 15, 5),
                alpha=c.p(0.8, 0.86))
    hdr(img, "Lahirnya NIK")
    return img


def a_ektp(c):
    img = _langit((20, 40, 80), (8, 14, 30))
    se.glow(img, 540, 820, 460, (90, 160, 255), 0.5)
    d = ImageDraw.Draw(img, "RGBA")
    s = back_out((c.t / c.d) / 0.12)
    besar(d, (540, 450), "FEBRUARI 2011", int(96 * s) + 1, (255, 225, 150))
    sk = skl(c, 0.08, 0.12)
    kartu_id(img, 540, 880, "ektp", 1.25 * sk, c.p(0.08, 0.16), rot=-4 + math.sin(c.t * 1.5) * 1.5)
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 560), "e-KTP", int(72 * sk) + 1, PUTIH, c.p(0.1, 0.18))
    se.kartu(img, 290, 1215, "Ada chip", "data tersimpan elektronik", (180, 140, 30), alpha=c.p(0.4, 0.46),
             tiang=False, skala=skl(c, 0.4))
    se.kartu(img, 790, 1215, "Rekam sidik jari", "biar nggak bisa ganda", BIRU_KTP, alpha=c.p(0.55, 0.61),
             tiang=False, skala=skl(c, 0.55))
    b = c.p(0.78, 0.84)
    if b > 0:
        pita_teks(img, 1335, "Perekaman 2011: 9 juta data ganda", uk=40, alpha=b, tinggi=90, warna_garis=BIRU)
    # pemindai sidik jari: garis scan bergerak di kartu
    k = c.p(0.55, 0.9)
    if 0 < k < 1:
        lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lap)
        yy = 700 + (k * 3 % 1) * 360
        dl.rectangle((150, yy - 4, 930, yy + 4), fill=(120, 255, 160, 170))
        se.tempel(img, lap, 1.0)
    hdr(img, "Era e-KTP")
    return img


def a_payoff(c):
    img = _langit((30, 22, 18), (12, 8, 6))
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 450), "16 DIGIT NIK-MU", 92, KUNING, alpha=c.p(0.0, 0.06))
    t = c.t / c.d
    perempuan = c.p(0.62, 0.68)
    digit = DIGIT_CEWEK if perempuan > 0.5 else DIGIT_COWOK
    if t < 0.12:
        sorot = None
    elif t < 0.27:
        sorot = set(range(6))
    elif t < 0.42:
        sorot = set(range(6, 12))
    elif t < 0.55:
        sorot = set(range(12, 16))
    elif t < 0.6:
        sorot = None
    else:
        sorot = {6, 7}
    kotak_digit(img, 680, digit, WARNA_DIGIT, alpha=c.p(0.02, 0.08), sorot=sorot)
    d = ImageDraw.Draw(img, "RGBA")
    se.teks(d, (540, 580), "contoh", 32, (220, 200, 170), nama_font="ui", alpha=c.p(0.02, 0.08))
    se.kartu(img, 255, 860, "Kode wilayah", "provinsi · kota · kecamatan", BIRU, alpha=c.p(0.13, 0.19), tiang=False,
             skala=skl(c, 0.13), lebar=380)
    se.kartu(img, 540, 1000, "Tanggal lahir", "tgl · bln · thn", MERAH, alpha=c.p(0.28, 0.34), tiang=False,
             skala=skl(c, 0.28), lebar=330)
    se.kartu(img, 840, 860, "Nomor urut", "mulai 0001", HIJAU_TUA, alpha=c.p(0.43, 0.49), tiang=False,
             skala=skl(c, 0.43), lebar=300)
    if perempuan > 0:
        lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lap)
        dl.rounded_rectangle((80, 1110, 1000, 1360), 30, fill=(247, 236, 208, 245), outline=(170, 30, 20, 255), width=6)
        se.tempel(img, lap, perempuan)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 1170), "Perempuan: tanggal lahir + 40", 46, (170, 30, 20), nama_font="caption",
                alpha=perempuan)
        k2 = c.p(0.78, 0.84)
        se.teks(d, (540, 1275), "lahir tgl 05  →  ditulis 45", 52, TINTA, nama_font="caption", alpha=k2)
    hdr(img, "Jawabannya")
    return img


def a_sekarang(c):
    img = _LATAR.copy()
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 450), "SEKARANG", 100, PUTIH, alpha=c.p(0.0, 0.08))
    se.kartu(img, 540, 555, "RUU Adminduk dibahas di DPR", "November 2026", MERAH, alpha=c.p(0.08, 0.15),
             tiang=False, skala=skl(c, 0.08))
    # NIK di tengah, ikon-ikon urusan mengelilingi
    a = c.p(0.3, 0.4)
    if a > 0:
        lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lap)
        cx, cy = 540, 920
        urusan = ["Bank", "Sekolah", "BPJS", "Pajak", "Bansos", "Pemilu"]
        for i, nm in enumerate(urusan):
            k = c.p(0.35 + i * 0.05, 0.42 + i * 0.05)
            if k <= 0:
                continue
            sud = -math.pi / 2 + i / len(urusan) * math.tau
            x, y = cx + math.cos(sud) * 330, cy + math.sin(sud) * 210
            dl.line((cx, cy, lerp(cx, x, k), lerp(cy, y, k)), fill=(250, 240, 210, 220), width=5)
            r = 74 * k
            dl.ellipse((x - r, y - r, x + r, y + r), fill=(247, 236, 208, 245), outline=(120, 90, 50, 255), width=4)
            dl.text((x, y), nm, font=se.font("ui", max(1, int(30 * k))), fill=TINTA, anchor="mm")
        dl.ellipse((cx - 110, cy - 110, cx + 110, cy + 110), fill=(200, 52, 44, 255), outline=(255, 255, 255, 255),
                   width=6)
        dl.text((cx, cy), "NIK", font=se.font("caption", 76), fill=PUTIH, anchor="mm")
        se.tempel(img, lap, a)
    b = c.p(0.72, 0.78)
    if b > 0:
        pita_teks(img, 1250, "NIK = identitas tunggal", uk=50, alpha=b)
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
        kartu_id(img, 330, 960, "belanda", 0.62, a, rot=8)
        kartu_id(img, 750, 960, "ektp", 0.66, a, rot=-6)
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 975), "→", 90, KUNING, a)
        se.panel(img, (110, 420, 970, 640), alpha=a)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 490), "Dari selembar kertas bercap", 44, TINTA, nama_font="judul", alpha=a)
        se.teks(d, (540, 570), "sampai satu nomor seumur hidup", 40, (90, 70, 50), alpha=a)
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
_LATAR = se.latar_tekstur(W, H, 45, warna=(222, 200, 155)).convert("RGBA")
se.tint(_LATAR, (30, 15, 5), 0.55)

ADEGAN = [
    Adegan("hook", "Dulu, di balik KTP ada sumpah. Lagi rame soal NIK jadi identitas tunggal? Kartu ini punya "
                   "sejarah aneh. Dan satu angka di NIK kamu beda buat cewek. Jawabannya di akhir.",
           a_hook, transisi=False),
    Adegan("belanda", "Zaman Belanda, sekitar sembilan belas dua puluh sembilan, warga Batavia pakai surat "
                      "Verklaring van Ingezetenschap. Bayarnya satu setengah gulden.", a_belanda),
    Adegan("jepang", "Tahun empat puluh dua, Jepang datang. Di halaman belakang kartunya, ada sumpah setia ke "
                     "tentara Jepang.", a_jepang),
    Adegan("merdeka", "Setelah merdeka, namanya Surat Tanda Kewarganegaraan. Masih kertas, ditulis tangan. Tapi "
                      "masalah paling ribetnya, baru muncul belakangan.", a_merdeka),
    Adegan("laminasi", "Tahun tujuh puluh tujuh, lahir KTP laminasi. Foto ditempel, dilapis plastik, diteken "
                       "camat.", a_laminasi),
    Adegan("ganda", "Masalahnya, KTP dibikin per daerah. Satu orang bisa punya banyak, sampai belasan.",
           a_ganda),
    Adegan("nik", "Makanya, undang-undang tahun dua ribu enam bikin aturan: satu orang, satu nomor, seumur hidup. "
                  "Namanya NIK, enam belas digit.", a_nik),
    Adegan("ektp", "Februari dua ribu sebelas, e-KTP diluncurkan, lengkap dengan chip dan rekam sidik jari. "
                   "Hasilnya? Ketemu sembilan juta data ganda!", a_ektp),
    Adegan("payoff", "Nah, enam belas digit itu bukan acak. Enam pertama, kode wilayah. Enam berikutnya, tanggal "
                     "lahir. Empat terakhir, nomor urut. Kalau kamu perempuan, tanggal lahirnya ditambah empat "
                     "puluh. Lahir tanggal lima? Jadi empat puluh lima.", a_payoff),
    Adegan("sekarang", "Sekarang, DPR lagi bahas aturan biar NIK jadi identitas tunggal.",
           a_sekarang),
    Adegan("penutup", "Dari selembar kertas bercap, sampai satu nomor seumur hidup. Follow Ngomongin Sejarah buat "
                      "cerita berikutnya!", a_penutup),
]
