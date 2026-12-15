"""Potong lembar tokoh (latar hijau) jadi potongan transparan + gambar ikhtisar bernomor.

  python tools/komik/potong.py [tokoh ...]

Hasil: tools/komik/potongan/<tokoh>/NN.png, potongan/<tokoh>/ikhtisar.jpg, potongan/<tokoh>/kotak.json
"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

SINI = Path(__file__).resolve().parent


def kunci(rgb):
    """alpha 0..1 dari jarak warna ke hijau latar (diambil dari tepi gambar); tumpahan hijau di tepi dibuang."""
    f = rgb.astype(np.float32)
    tepi = np.concatenate([f[:6].reshape(-1, 3), f[-6:].reshape(-1, 3), f[:, :6].reshape(-1, 3), f[:, -6:].reshape(-1, 3)])
    latar = np.median(tepi, 0)
    # latar sedikit bergradasi: bandingkan rona (dinormalkan terang) + terang
    def rona(x):
        return x / (x.sum(-1, keepdims=True) + 1e-3)
    dr = np.linalg.norm(rona(f) - rona(latar), axis=-1) * 255
    dt = np.abs(f.sum(-1) - latar.sum()) / 3
    jarak = dr + .35 * dt
    a = np.clip((jarak - 16) / 22, 0, 1)
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    tepi_a = a < .98
    g2 = np.where(tepi_a & (g > np.maximum(r, b)), np.maximum(r, b), g)
    return a, np.stack([r, g2, b], -1).astype(np.uint8)


def potong(nama):
    im = Image.open(SINI / "lembar" / f"{nama}.png").convert("RGB")
    rgb = np.asarray(im)
    a, bersih = kunci(rgb)
    padat = ndi.binary_opening(a > .5, iterations=1)
    padat = ndi.binary_closing(padat, iterations=2)
    label, n = ndi.label(padat)
    keluar = SINI / "potongan" / nama
    keluar.mkdir(parents=True, exist_ok=True)
    for f in keluar.glob("*.png"):
        f.unlink()
    kotak = []
    for i, sl in enumerate(ndi.find_objects(label), 1):
        luas = int((label[sl] == i).sum())
        if luas < 250:
            continue
        y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
        kotak.append(dict(x=x0, y=y0, w=x1 - x0, h=y1 - y0, luas=luas, lab=i))
    kotak.sort(key=lambda k: (round(k["y"] / 120), k["x"]))
    ikh = im.copy(); d = ImageDraw.Draw(ikh)
    try:
        font = ImageFont.truetype("arialbd.ttf", 26)
    except OSError:
        font = None
    for no, k in enumerate(kotak):
        p = 3
        x0, y0 = max(k["x"] - p, 0), max(k["y"] - p, 0)
        x1, y1 = min(k["x"] + k["w"] + p, rgb.shape[1]), min(k["y"] + k["h"] + p, rgb.shape[0])
        m = ndi.binary_dilation(label[y0:y1, x0:x1] == k["lab"], iterations=3)
        al = a[y0:y1, x0:x1] * m
        # buang pinggiran kehijauan: susutkan alpha 2 px, warna pita tepi diambil dari piksel dalam terdekat
        dalam = ndi.binary_erosion(al > .9, iterations=4)
        warna = bersih[y0:y1, x0:x1]
        if dalam.any():
            idx = ndi.distance_transform_edt(~dalam, return_distances=False, return_indices=True)
            warna = warna[idx[0], idx[1]]
        al = ndi.minimum_filter(al, size=5)
        al = ndi.gaussian_filter(al, .7)
        Image.fromarray(np.dstack([warna, (al * 255).astype(np.uint8)]), "RGBA").save(keluar / f"{no:02d}.png")
        k.update(no=no, x=x0, y=y0, w=x1 - x0, h=y1 - y0); del k["lab"]
        d.rectangle([x0, y0, x1, y1], outline=(255, 0, 255), width=2)
        d.text((x0 + 4, y0 + 2), str(no), fill=(255, 255, 255), font=font, stroke_width=3, stroke_fill=(0, 0, 0))
    ikh.save(keluar / "ikhtisar.jpg", quality=85)
    (keluar / "kotak.json").write_text(json.dumps(kotak), encoding="utf-8")
    print(nama, len(kotak), "potongan")


if __name__ == "__main__":
    for n in sys.argv[1:] or [p.stem for p in (SINI / "lembar").glob("*.png")]:
        potong(n)
