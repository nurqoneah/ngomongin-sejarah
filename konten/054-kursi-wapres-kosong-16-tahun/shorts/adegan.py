"""Shorts ±88 detik: Indonesia pernah lebih dari 16 tahun tanpa wakil presiden (1 Des 1956 – 23 Mar 1973).

Hook: 16 tahun tanpa wapres → tren: MPR memilih wapres pengganti hari ini (11 Des 2026) → open loop: siapa yang
akhirnya ngisi kursi itu? → Dwitunggal 1945 → retak, beda pandangan → surat Hatta Juli 1956, berhenti 1 Des 1956
→ re-hook (± 40%): kursinya nggak diisi, bertahun-tahun → kenapa: nggak ada aturan tegas → Soeharto naik, masih kosong
→ payoff (± 80%): 1973 MPR mengangkat Sri Sultan Hamengkubuwono IX → sekarang: Pasal 8 ayat 2, 60 hari → penutup.

Waktu animasi di dalam adegan pakai fraksi durasi: ctx.p(0.2, 0.5).
"""

import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import shorts_engine as se
from shorts_engine import MERAH, PUTIH, TINTA, W, H, Adegan, back_out, clamp, lerp

NAMA_FILE = "kursi-wapres-kosong-16-tahun-shorts"
SUARA = "id-ID-ArdiNeural"
KECEPATAN = "+15%"
NADA = "-2Hz"
JUDUL = "KURSI WAPRES KOSONG"

MASKOT = Path(__file__).resolve().parents[3] / "branding" / "maskot.png"
KUNING = (255, 210, 60)
EMAS = (225, 175, 60)
KAYU = (105, 58, 28)
KAYU_GELAP = (60, 32, 14)
BELUDRU = (150, 24, 32)
BELUDRU_TUA = (95, 12, 20)
BIRU_TUA = (25, 45, 95)
KERTAS = (247, 236, 208)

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

# ------------------------------------------------------------------ bantuan


def hdr(img, sub="1956–1973", alpha=1.0):
    se.header(img, JUDUL, sub, alpha)


def besar(d, xy, isi, uk, warna=PUTIH, alpha=1.0, stroke=9, sw=(25, 15, 5)):
    se.teks(d, xy, isi, uk, warna, nama_font="caption", stroke=stroke, stroke_warna=sw, alpha=alpha)


def skl(c, mulai, lama=0.1):
    return back_out((c.t / c.d - mulai) / lama)


def _langit(atas, bawah):
    g = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    arr = (np.array(atas, np.float32) * (1 - g) + np.array(bawah, np.float32) * g).repeat(W, axis=1)
    return Image.fromarray(arr.astype(np.uint8), "RGB").convert("RGBA")


print("  menyiapkan latar kertas...")
_KERTAS = se.latar_tekstur(W, H, 54, warna=(214, 196, 150)).convert("RGBA")
_PANGGUNG = None


def latar_kertas():
    return _KERTAS.copy()


def panggung():
    """Ruang sidang gelap: dinding kayu, lantai, karpet merah."""
    global _PANGGUNG
    if _PANGGUNG is None:
        img = _langit((38, 22, 16), (12, 8, 6))
        d = ImageDraw.Draw(img, "RGBA")
        for x in range(0, W, 120):
            d.rectangle((x, 0, x + 6, 1180), fill=(70, 40, 22, 120))
        d.rectangle((0, 1180, W, H), fill=(30, 18, 12, 255))
        d.polygon([(300, 1180), (780, 1180), (1080, H), (0, H)], fill=(110, 20, 24, 255))
        d.line((0, 1180, W, 1180), fill=(120, 80, 40, 255), width=6)
        _PANGGUNG = img
    return _PANGGUNG.copy()


def sorot(img, x, kuat=1.0, warna=(255, 235, 180), lebar=260):
    """Lampu sorot dari atas ke lantai."""
    if kuat <= 0.01:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lap)
    dl.polygon([(x - 70, 0), (x + 70, 0), (x + lebar, 1250), (x - lebar, 1250)], fill=tuple(warna) + (int(55 * kuat),))
    dl.ellipse((x - lebar, 1200, x + lebar, 1300), fill=tuple(warna) + (int(80 * kuat),))
    img.alpha_composite(lap)


def kursi(img, cx, lantai, s=1.0, alpha=1.0, warna_jok=BELUDRU, debu=0.0, sarang=0.0, t=0.0, seed=1):
    """Kursi jabatan berukir. lantai = y kaki kursi. debu/sarang 0..1 untuk kursi yang lama kosong."""
    if alpha <= 0.01 or s <= 0.01:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lap)
    jok_tua = tuple(int(v * 0.65) for v in warna_jok)
    # bayangan
    d.ellipse((cx - 190 * s, lantai - 18 * s, cx + 190 * s, lantai + 22 * s), fill=(0, 0, 0, 110))
    # kaki
    for kx in (-140, 140):
        d.rectangle(_kotak((cx + (kx - 14) * s, lantai - 200 * s, cx + (kx + 14) * s, lantai)), fill=KAYU_GELAP + (255,))
    # sandaran
    top = lantai - 560 * s
    d.rounded_rectangle(_kotak((cx - 170 * s, top, cx + 170 * s, lantai - 230 * s)), int(60 * s), fill=KAYU + (255,),
                        outline=KAYU_GELAP + (255,), width=max(2, int(8 * s)))
    d.rounded_rectangle(_kotak((cx - 125 * s, top + 50 * s, cx + 125 * s, lantai - 270 * s)), int(44 * s),
                        fill=warna_jok + (255,), outline=jok_tua + (255,), width=max(2, int(6 * s)))
    # mahkota ukiran
    d.ellipse(_kotak((cx - 50 * s, top - 60 * s, cx + 50 * s, top + 30 * s)), fill=EMAS + (255,),
              outline=KAYU_GELAP + (255,), width=max(2, int(6 * s)))
    d.ellipse(_kotak((cx - 22 * s, top - 34 * s, cx + 22 * s, top + 6 * s)), fill=(255, 225, 120, 255))
    for kx in (-170, 170):
        d.ellipse(_kotak((cx + kx * s - 26 * s, top - 26 * s, cx + kx * s + 26 * s, top + 26 * s)), fill=EMAS + (255,),
                  outline=KAYU_GELAP + (255,), width=max(2, int(5 * s)))
    # dudukan
    d.rounded_rectangle(_kotak((cx - 200 * s, lantai - 270 * s, cx + 200 * s, lantai - 190 * s)), int(26 * s),
                        fill=warna_jok + (255,), outline=KAYU_GELAP + (255,), width=max(2, int(7 * s)))
    d.rectangle(_kotak((cx - 200 * s, lantai - 205 * s, cx + 200 * s, lantai - 185 * s)), fill=EMAS + (255,))
    # sandaran tangan
    for kx in (-1, 1):
        x0 = cx + kx * 200 * s
        d.rounded_rectangle(_kotak((x0 - 26 * s, lantai - 360 * s, x0 + 26 * s, lantai - 250 * s)), int(14 * s),
                            fill=KAYU + (255,), outline=KAYU_GELAP + (255,), width=max(2, int(5 * s)))
    # debu: lapisan abu-abu kusam
    if debu > 0.01:
        lap2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dd = ImageDraw.Draw(lap2)
        dd.rounded_rectangle(_kotak((cx - 205 * s, top - 64 * s, cx + 205 * s, lantai)), int(40 * s),
                             fill=(170, 165, 150, int(95 * debu)))
        mask = lap.split()[3]
        lap2.putalpha(Image.fromarray(np.minimum(np.array(lap2.split()[3]), np.array(mask))))
        lap.alpha_composite(lap2)
    # sarang laba-laba di sudut kiri atas
    if sarang > 0.01:
        ox, oy = cx - 170 * s, top + 20 * s
        a = int(200 * sarang)
        for i in range(6):
            ang = math.radians(-10 + i * 20)
            r = 230 * s * sarang
            d.line((ox, oy, ox + math.cos(ang) * r, oy + math.sin(ang) * r), fill=(235, 235, 235, a), width=2)
        for k in range(1, 5):
            r = 55 * s * k * sarang
            pts = [(ox + math.cos(math.radians(-10 + i * 20)) * r, oy + math.sin(math.radians(-10 + i * 20)) * r)
                   for i in range(6)]
            d.line(pts, fill=(235, 235, 235, a), width=2)
    se.tempel(img, lap, alpha)
    if debu > 0.2:
        rnd = random.Random(seed)
        dd = ImageDraw.Draw(img, "RGBA")
        for i in range(26):
            x = cx + rnd.uniform(-260, 260) * s
            y = (lantai - 600 * s) + ((rnd.uniform(0, 1) + t * rnd.uniform(0.02, 0.06)) % 1) * 640 * s
            r = rnd.uniform(2, 5)
            dd.ellipse((x - r, y - r, x + r, y + r), fill=(240, 230, 200, int(150 * debu * alpha)))


def plakat(img, cx, cy, isi, alpha=1.0, warna=EMAS, uk=34):
    if alpha <= 0.01:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lap)
    f = se.font("caption", uk)
    lw = f.getlength(isi) + 50
    dl.rounded_rectangle((cx - lw / 2, cy - uk * 0.9, cx + lw / 2, cy + uk * 0.9), 12, fill=(35, 22, 12, 240),
                         outline=tuple(warna) + (255,), width=4)
    dl.text((cx, cy), isi, font=f, fill=warna, anchor="mm")
    se.tempel(img, lap, alpha)


def gradasi_atas(img, a, y1=900):
    if a <= 0.01:
        return
    g = np.clip(1 - np.linspace(0, 1, y1, dtype=np.float32) ** 1.5, 0, 1) * 220 * a
    lap = np.zeros((H, W, 4), np.uint8)
    lap[:y1, :, 3] = g[:, None].astype(np.uint8)
    img.alpha_composite(Image.fromarray(lap, "RGBA"))


def overlay_gelap(img, a, y0=0, y1=H, warna=(10, 8, 12)):
    if a <= 0.01:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lap).rectangle((0, y0, W, y1), fill=tuple(warna) + (int(255 * clamp(a)),))
    img.alpha_composite(lap)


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
    """Stempel miring."""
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


def merah_putih(d, x0, x1, y, tebal=26, alpha=1.0, putus=0.0):
    """Pita merah-putih dari x0 ke x1; putus 0..1 = sobek di tengah dan menjauh."""
    a = int(255 * alpha)
    tengah = (x0 + x1) / 2
    geser = 60 * putus
    for (xa, xb, arah) in ((x0, tengah, -1), (tengah, x1, 1)):
        xa2, xb2 = xa + arah * geser, xb + arah * geser
        jatuh = 40 * putus
        d.polygon([(xa2, y - tebal), (xb2, y - tebal + (jatuh if arah < 0 else 0) * 0),
                   (xb2, y), (xa2, y)], fill=(200, 30, 35, a))
        d.polygon([(xa2, y), (xb2, y), (xb2, y + tebal), (xa2, y + tebal)], fill=(250, 250, 250, a))


def retakan(d, x, y0, y1, k, warna=(25, 15, 8), tebal=8):
    pts = []
    n = 9
    for i in range(n + 1):
        yy = lerp(y0, y1, i / n)
        xx = x + (40 if i % 2 else -40) * (0 if i in (0, n) else 1)
        pts.append((xx, yy))
    if k > 0:
        se.garis_putus(d, pts, k, warna, tebal=tebal, putus=1000, celah=0, panah=False)


def amplop(img, cx, cy, k_buka, alpha=1.0, k_tulis=0.0, skala=1.0):
    """Surat terbuka di atas amplop; k_tulis menggambar baris-baris tulisan."""
    if alpha <= 0.01:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lap)
    w2, h2 = 380 * skala, 300 * skala
    naik = 220 * k_buka * skala
    # kertas surat
    dl.rectangle((cx - w2 + 40, cy - h2 - naik, cx + w2 - 40, cy + h2 - 60 - naik), fill=(252, 248, 236, 255),
                 outline=(150, 130, 100, 255), width=4)
    f = se.font("tangan", int(34 * skala) + 1)
    dl.text((cx - w2 + 80, cy - h2 + 40 - naik), "Kepada Ketua DPR,", font=f, fill=TINTA, anchor="lm")
    for i in range(5):
        kk = clamp(k_tulis * 5 - i)
        if kk <= 0:
            continue
        y = cy - h2 + 110 - naik + i * 52
        panjang = (w2 * 2 - 160) * (0.9 if i < 4 else 0.55) * kk
        dl.line((cx - w2 + 80, y, cx - w2 + 80 + panjang, y), fill=(80, 70, 140, 255), width=5)
    # amplop
    dl.rectangle((cx - w2, cy - 40, cx + w2, cy + h2), fill=(225, 200, 150, 255), outline=(120, 90, 50, 255), width=5)
    dl.polygon([(cx - w2, cy - 40), (cx, cy + 130), (cx + w2, cy - 40)], fill=(210, 182, 128, 255),
               outline=(120, 90, 50, 255))
    dl.ellipse((cx - 40, cy + 90, cx + 40, cy + 170), fill=(170, 30, 30, 255))
    se.tempel(img, lap, alpha)


def buku_uud(img, cx, cy, alpha=1.0, skala=1.0, isi_kiri=("UUD 1945",), isi_kanan=(), warna_kanan=TINTA):
    if alpha <= 0.01 or skala <= 0.01:
        return
    lap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lap)
    w2, h2 = 420 * skala, 250 * skala
    dl.rounded_rectangle((cx - w2 - 14, cy - h2 - 10, cx + w2 + 14, cy + h2 + 18), 20, fill=(110, 20, 24, 255))
    dl.rectangle((cx - w2, cy - h2, cx - 6, cy + h2), fill=(250, 244, 226, 255), outline=(150, 130, 100, 255), width=3)
    dl.rectangle((cx + 6, cy - h2, cx + w2, cy + h2), fill=(250, 244, 226, 255), outline=(150, 130, 100, 255), width=3)
    dl.line((cx, cy - h2, cx, cy + h2), fill=(120, 90, 60, 255), width=6)
    for i, s in enumerate(isi_kiri):
        dl.text((cx - w2 / 2 - 3, cy - h2 + 70 * skala + i * 64 * skala), s,
                font=se.font("caption" if i == 0 else "tangan", int((46 if i == 0 else 36) * skala) + 1),
                fill=TINTA, anchor="mm")
    for i, s in enumerate(isi_kanan):
        dl.text((cx + w2 / 2 + 3, cy - h2 + 80 * skala + i * 70 * skala), s,
                font=se.font("tangan", int(38 * skala) + 1), fill=warna_kanan, anchor="mm")
    se.tempel(img, lap, alpha)


# ------------------------------------------------------------------ adegan


def a_hook(c):
    img = panggung()
    denyut = 0.85 + 0.15 * math.sin(c.t * 5)
    sorot(img, 540, denyut, warna=(255, 120, 100))
    se.glow(img, 540, 1050, 380, (220, 40, 40), 0.55 * denyut)
    kursi(img, 540, 1310, 0.9, 1.0, debu=0.8, sarang=0.9, t=c.t)
    plakat(img, 540, 1350, "WAKIL PRESIDEN", 1.0, uk=34)
    a_teks = 1 - c.p(0.30, 0.34)
    a_tanya = c.p(0.70, 0.74)
    gradasi_atas(img, max(a_teks, 0.6), 900)
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 410), "16 TAHUN", 150, KUNING, alpha=a_teks, stroke=12)
    besar(d, (540, 545), "TANPA", 120, PUTIH, alpha=a_teks, stroke=11)
    besar(d, (540, 675), "WAPRES", 150, KUNING, alpha=a_teks, stroke=12)
    # nempel tren: MPR memilih wapres hari ini
    a = c.p(0.35, 0.39) * (1 - c.p(0.66, 0.69))
    if a > 0:
        s = skl(c, 0.35)
        kalender(img, 540, 520, "11", "DESEMBER", "2026", a, s)
        se.kartu(img, 540, 750, "Hari ini: MPR pilih wapres baru", "lagi rame di berita", MERAH, alpha=a,
                 tiang=False, skala=s)
    if a_tanya > 0:
        s3 = skl(c, 0.70)
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 430), "SIAPA YANG", int(96 * s3) + 1, PUTIH, alpha=a_tanya, stroke=9)
        besar(d, (540, 545), "AKHIRNYA NGISI", int(96 * s3) + 1, PUTIH, alpha=a_tanya, stroke=9)
        besar(d, (540, 670), "KURSI INI?", int(124 * s3) + 1, KUNING, alpha=a_tanya, stroke=10)
    hdr(img, "Lagi rame: MPR pilih wapres", alpha=c.p(0.86, 0.95))
    return img


def a_dwitunggal(c):
    img = latar_kertas()
    se.vignette(img)
    kalender(img, 540, 560, "18", "AGUSTUS", "1945", c.p(0.0, 0.08), skl(c, 0.0))
    d = ImageDraw.Draw(img, "RGBA")
    a = c.p(0.25, 0.32)
    if a > 0:
        merah_putih(d, 230, 850, 905, alpha=c.p(0.55, 0.62))
    se.kartu(img, 290, 900, "Sukarno", "Presiden", MERAH, alpha=a, tiang=False, skala=skl(c, 0.25))
    se.kartu(img, 790, 900, "Mohammad Hatta", "Wakil Presiden", BIRU_TUA, alpha=c.p(0.35, 0.42), tiang=False,
             skala=skl(c, 0.35))
    cap(img, 540, 1150, "DWITUNGGAL", c.p(0.7, 0.76), skl(c, 0.7), sudut=-6, warna=(170, 30, 20), uk=100)
    hdr(img, "Awalnya kompak")
    return img


def a_retak(c):
    img = latar_kertas()
    se.tint(img, (40, 20, 10), 0.2 * c.p(0.0, 0.3))
    se.vignette(img)
    d = ImageDraw.Draw(img, "RGBA")
    k = c.p(0.12, 0.4)
    merah_putih(d, 230, 850, 905, putus=k)
    gx = 120 * c.p(0.15, 0.45)
    se.kartu(img, 290 - gx * 0.4, 900, "Sukarno", "Presiden", MERAH, tiang=False)
    se.kartu(img, 790 + gx * 0.4, 900, "Mohammad Hatta", "Wakil Presiden", BIRU_TUA, tiang=False)
    d = ImageDraw.Draw(img, "RGBA")
    retakan(d, 540, 420, 1320, k, tebal=10)
    se.kartu(img, 540, 560, "Makin sering beda pendapat", "soal arah negara", (120, 80, 45), alpha=c.p(0.05, 0.12),
             tiang=False, skala=skl(c, 0.05))
    pita_teks(img, 1210, "Hatta: nggak mau makan gaji buta", alpha=c.p(0.58, 0.65), uk=46)
    hdr(img, "Dwitunggal retak")
    return img


def a_surat(c):
    img = latar_kertas()
    se.vignette(img)
    a1 = 1 - c.p(0.56, 0.62)
    if a1 > 0:
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 470), "JULI 1956", int(100 * skl(c, 0.0, 0.12)) + 1, KUNING, alpha=a1, stroke=9)
        amplop(img, 540, 900, c.p(0.08, 0.25), a1, k_tulis=c.p(0.22, 0.48))
        cap(img, 540, 830, "SAYA MUNDUR", c.p(0.4, 0.46) * a1, skl(c, 0.4), sudut=-8, uk=72)
    a2 = c.p(0.58, 0.64)
    if a2 > 0:
        kalender(img, 540, 640, "1", "DESEMBER", "1956", a2, skl(c, 0.58))
        se.kartu(img, 540, 900, "Mohammad Hatta", "resmi berhenti jadi wapres", BIRU_TUA, alpha=c.p(0.66, 0.72),
                 tiang=False, skala=skl(c, 0.66), coret=c.p(0.78, 0.9))
    hdr(img, "Hatta mengundurkan diri")
    return img


def a_kosong(c):
    img = panggung()
    sorot(img, 300, 1.0)
    sorot(img, 780, 0.8, warna=(200, 210, 255))
    kursi(img, 300, 1220, 0.62, 1.0, t=c.t)
    plakat(img, 300, 1265, "PRESIDEN", 1.0, uk=28)
    k = c.p(0.2, 0.95)
    kursi(img, 780, 1220, 0.62, 1.0, debu=0.2 + 0.8 * k, sarang=k, t=c.t, seed=3)
    plakat(img, 780, 1265, "WAKIL PRESIDEN", 1.0, uk=28)
    gradasi_atas(img, 0.7, 860)
    d = ImageDraw.Draw(img, "RGBA")
    a = c.p(0.0, 0.06) * (1 - c.p(0.28, 0.32))
    besar(d, (540, 470), "BAGIAN", 96, PUTIH, alpha=a, stroke=9)
    besar(d, (540, 590), "PALING ANEHNYA", 110, KUNING, alpha=a, stroke=10)
    b = c.p(0.32, 0.36)
    if b > 0:
        tahun = int(round(lerp(1957, 1966, c.p(0.4, 0.92))))
        besar(d, (540, 480), str(tahun), int(150 * skl(c, 0.32)) + 1, PUTIH, alpha=b, stroke=11)
        besar(d, (540, 630), "MASIH KOSONG", 96, KUNING, alpha=b, stroke=9)
    hdr(img, "Nggak ada pengganti")
    return img


def a_kenapa(c):
    img = latar_kertas()
    se.vignette(img)
    d = ImageDraw.Draw(img, "RGBA")
    besar(d, (540, 460), "KENAPA?", int(130 * skl(c, 0.0, 0.12)) + 1, KUNING, stroke=11)
    a = c.p(0.12, 0.2) * (1 - c.p(0.6, 0.65))
    buku_uud(img, 540, 830, a, skl(c, 0.12), ("ATURAN", "kalau kursi", "wapres kosong?"),
             ("...", "nggak tegas"), warna_kanan=(170, 30, 20))
    b = c.p(0.64, 0.7)
    if b > 0:
        img2 = panggung()
        sorot(img2, 540, 1.0)
        kursi(img2, 540, 1220, 0.7, 1.0, t=c.t)
        plakat(img2, 540, 1265, "PRESIDEN", 1.0, uk=30)
        se.tempel(img, img2, b)
        d = ImageDraw.Draw(img, "RGBA")
        besar(d, (540, 470), "PRESIDEN", 110, PUTIH, alpha=b, stroke=10)
        besar(d, (540, 590), "JALAN SENDIRI", 100, KUNING, alpha=b, stroke=9)
    hdr(img, "Kenapa dibiarkan kosong?")
    return img


def a_soeharto(c):
    img = panggung()
    sorot(img, 300, 1.0)
    sorot(img, 780, 0.6, warna=(200, 210, 255))
    kursi(img, 300, 1220, 0.62, 1.0, t=c.t)
    kursi(img, 780, 1220, 0.62, 1.0, debu=1.0, sarang=1.0, t=c.t, seed=3)
    plakat(img, 780, 1265, "WAKIL PRESIDEN", 1.0, uk=28)
    gradasi_atas(img, 0.6, 820)
    se.kartu(img, 300, 520, "Sukarno", "lengser", MERAH, alpha=c.p(0.0, 0.08) * (1 - c.p(0.3, 0.36)), tiang=False,
             skala=skl(c, 0.0), coret=c.p(0.12, 0.25))
    se.kartu(img, 300, 520, "Soeharto", "presiden baru", (25, 85, 40), alpha=c.p(0.32, 0.38), tiang=False,
             skala=skl(c, 0.32))
    plakat(img, 300, 1265, "PRESIDEN", 1.0, uk=28)
    d = ImageDraw.Draw(img, "RGBA")
    se.teks(d, (300, 640), "1967–1968", 46, PUTIH, nama_font="caption", stroke=6, stroke_warna=(25, 15, 5),
            alpha=c.p(0.32, 0.38))
    cap(img, 780, 560, "MASIH KOSONG", c.p(0.62, 0.68), skl(c, 0.62), sudut=-10, uk=70)
    hdr(img, "Ganti presiden, wapres tetap kosong")
    return img


def a_sultan(c):
    img = panggung()
    sorot(img, 540, 1.0, warna=(255, 225, 140))
    se.glow(img, 540, 1000, 420, (255, 200, 90), 0.5 * c.p(0.2, 0.4))
    kb = c.p(0.2, 0.4)
    kursi(img, 540, 1250, 0.8, 1.0, debu=1 - kb, sarang=1 - kb, t=c.t, seed=5)
    plakat(img, 540, 1292, "WAKIL PRESIDEN", 1.0, uk=32)
    gradasi_atas(img, 0.65, 900)
    a = c.p(0.0, 0.06) * (1 - c.p(0.34, 0.4))
    kalender(img, 540, 580, "23", "MARET", "1973", a, skl(c, 0.0))
    b = c.p(0.36, 0.42) * (1 - c.p(0.7, 0.74))
    se.kartu(img, 540, 520, "Sri Sultan Hamengkubuwono IX", "Raja Yogyakarta · diangkat MPR", (150, 110, 20),
             alpha=b, tiang=False, skala=skl(c, 0.36))
    d = ImageDraw.Draw(img, "RGBA")
    se.teks(d, (540, 660), "Wakil Presiden RI kedua", 48, PUTIH, nama_font="caption", stroke=6, stroke_warna=(25, 15, 5),
            alpha=b)
    e = c.p(0.72, 0.76)
    if e > 0:
        s = skl(c, 0.72)
        besar(d, (540, 470), "KOSONG", int(100 * s) + 1, PUTIH, alpha=e, stroke=9)
        besar(d, (540, 600), "16 TAHUN LEBIH!", int(110 * s) + 1, KUNING, alpha=e, stroke=10)
        se.teks(d, (540, 700), "1 Des 1956 – 23 Mar 1973", 44, PUTIH, nama_font="caption", stroke=6,
                stroke_warna=(25, 15, 5), alpha=e)
    hdr(img, "Ini jawabannya")
    return img


def a_sekarang(c):
    img = latar_kertas()
    se.vignette(img)
    buku_uud(img, 540, 620, c.p(0.0, 0.08), skl(c, 0.0), ("UUD 1945", "hasil amandemen", "Pasal 8 ayat 2"),
             ("Wapres kosong?", "MPR wajib", "bersidang"), warna_kanan=(25, 90, 40))
    d = ImageDraw.Draw(img, "RGBA")
    a = c.p(0.35, 0.42)
    if a > 0:
        # jam pasir / hitung mundur 60 hari
        n = int(round(lerp(1, 60, c.p(0.36, 0.5))))
        besar(d, (540, 1000), f"maks. {n} HARI", int(110 * skl(c, 0.35)) + 1, KUNING, alpha=a, stroke=10)
    b = c.p(0.62, 0.68)
    se.kartu(img, 310, 1200, "Calon 1", "usulan presiden", (120, 80, 45), alpha=b, tiang=False, skala=skl(c, 0.62))
    se.kartu(img, 770, 1200, "Calon 2", "usulan presiden", (120, 80, 45), alpha=c.p(0.68, 0.74), tiang=False,
             skala=skl(c, 0.68))
    hdr(img, "Aturan sekarang")
    return img


_MASKOT = None


def maskot():
    global _MASKOT
    if _MASKOT is None and MASKOT.exists():
        m = Image.open(MASKOT).convert("RGBA").crop((140, 90, 940, 870))
        _MASKOT = m.resize((380, int(380 * m.height / m.width)), Image.LANCZOS)
    return _MASKOT


def a_penutup(c):
    img = panggung()
    sorot(img, 540, 1.0, warna=(255, 225, 140))
    kursi(img, 540, 1250, 0.8, 1.0, t=c.t)
    se.tint(img, (8, 6, 4), 0.25 + 0.4 * c.p(0.55, 0.62))
    a = c.p(0.02, 0.1) * (1 - c.p(0.55, 0.6))
    if a > 0:
        se.panel(img, (90, 430, 990, 760), alpha=a)
        d = ImageDraw.Draw(img, "RGBA")
        se.teks(d, (540, 510), "Dulu: kosong 16 tahun", 54, (170, 30, 20), nama_font="judul", alpha=a)
        se.teks(d, (540, 620), "Sekarang: maks. 60 hari", 54, (25, 90, 40), nama_font="judul", alpha=a)
        se.teks(d, (540, 705), "buat MPR bersidang", 36, TINTA, alpha=a)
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
    Adegan("hook", "Indonesia pernah enam belas tahun tanpa wapres. Beneran. Hari ini MPR lagi milih wakil presiden "
                   "baru, kan? Dulu, kursinya malah dibiarin kosong. Terus, siapa yang akhirnya ngisi kursi itu?",
           a_hook, transisi=False),
    Adegan("dwitunggal", "Mulai dari awal. Delapan belas Agustus seribu sembilan ratus empat puluh lima, Sukarno jadi "
                         "presiden, Hatta wakilnya. Orang nyebut mereka Dwitunggal.", a_dwitunggal),
    Adegan("retak", "Tapi lama-lama, mereka makin sering beda pendapat soal arah negara. Hatta merasa perannya "
                    "makin kecil, dan dia nggak mau makan gaji buta.", a_retak),
    Adegan("surat", "Juli seribu sembilan ratus lima puluh enam, Hatta kirim surat ke DPR. Isinya, dia mau mundur. "
                    "Satu Desember, Hatta resmi berhenti.", a_surat),
    Adegan("kosong", "Nah, ini bagian paling anehnya. Kursi itu nggak diisi siapa-siapa. Setahun, lima tahun, "
                     "sepuluh tahun. Tetap kosong.", a_kosong),
    Adegan("kenapa", "Kenapa? Waktu itu nggak ada aturan yang tegas soal cara ngisi kursi wapres yang kosong. "
                     "Jadi, presiden jalan sendiri.", a_kenapa),
    Adegan("soeharto", "Sukarno lengser, Soeharto naik jadi presiden. Tapi kursi wapres? Masih kosong juga.",
           a_soeharto, transisi=False),
    Adegan("sultan", "Nah, ini jawabannya. Tahun seribu sembilan ratus tujuh puluh tiga, MPR mengangkat Sri Sultan "
                     "Hamengkubuwono Kesembilan, Raja Yogyakarta, jadi wakil presiden. Kursi itu kosong lebih dari "
                     "enam belas tahun!", a_sultan),
    Adegan("sekarang", "Sekarang aturannya beda. Sejak Undang-Undang Dasar diamandemen, kalau kursi wapres kosong, "
                       "MPR wajib bersidang paling lambat enam puluh hari, dan memilih dari dua calon usulan presiden.",
           a_sekarang),
    Adegan("penutup", "Jadi, dulu kosong enam belas tahun, sekarang paling lama enam puluh hari. "
                      "Follow Ngomongin Sejarah buat cerita berikutnya!", a_penutup),
]
