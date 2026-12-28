"""Tema ASAL-USUL BENDA SEHARI-HARI — Teh Celup. (Konten 073)

Fakta (kisah yang paling terkenal): sekitar 1908, pedagang teh New York Thomas Sullivan mengirim sampel teh dalam
kantong sutra kecil sebagai pengganti kaleng; pelanggan mencelupkan kantongnya langsung; sutra lalu diganti kain
kasa, kemudian kertas. Bukti kisah ini tipis (Smithsonian): dua perempuan Amerika, Lawson & McLaren, sudah mengajukan
paten "tea leaf holder" 26 Agustus 1901 (US 723,287, terbit 1903). Sullivan lebih aman disebut ikut mempopulerkan.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "drama"))
from pemeran import GEMINI  # noqa: E402

SERIAL = "Asal-Usul"
EPISODE = "TEH CELUP"
NAMA_FILE = "asal-usul-teh-celup"
GAYA = "komik"
SUARA = "adegan"
KATA_PER_DETIK = 2.25
TOKOH = {"narator": dict(GEMINI["narator"], gaya="seperti kreator video pendek yang santai, akrab, dan bikin penasaran; "
                         "jelas, mengalir, tempo agak cepat")}
PELAFALAN = {"1908": "seribu sembilan ratus delapan", "1901": "seribu sembilan ratus satu", "Sullivan": "Salivan", "York": "York"}
N = "narator"

ADEGAN = [
    dict(gambar="01.png", fade_masuk=False, teks_besar="LAHIR KARENA\nSALAH PAHAM?", teks_besar_durasi=3.0,
         baris=[(N, "Teh celup katanya lahir gara-gara salah paham."),
                (N, "Ceritanya seru banget. Tapi ada satu bagian yang jarang disebut.")]),
    dict(gambar="02.png", label="New York, sekitar 1908",
         baris=[(N, "Menurut kisah yang paling terkenal, semuanya berawal dari seorang pedagang teh di New York, sekitar tahun 1908."),
                (N, "Biasanya dia mengirim contoh teh ke pelanggan dalam kaleng. Masalahnya, kaleng itu mahal.")]),
    dict(gambar="03.png", label="Biar hemat",
         baris=[(N, "Supaya hemat, dia membungkus contoh tehnya dalam kantong sutra kecil."),
                (N, "Maksudnya, pelanggan membuka kantong itu, lalu menuang daun tehnya ke teko.")]),
    dict(gambar="04.png", label="Salah paham",
         baris=[(N, "Tapi pelanggannya mengira lain. Kantongnya langsung dicelupkan ke air panas, sekalian sama isinya."),
                (N, "Dan ternyata, enak. Nggak ada ampas, nggak perlu saringan.")]),
    dict(gambar="05.png", label="Pesanan berdatangan",
         baris=[(N, "Pesanan pun berdatangan. Anehnya, semua minta teh yang di dalam kantong."),
                (N, "Si pedagang baru sadar, dia nggak sengaja menemukan sesuatu. Sutra diganti kain kasa, lalu kertas.")]),
    dict(gambar="06.png", label="Sekarang",
         baris=[(N, "Hari ini, kantong kecil itu ada di dapur mana-mana. Mungkin termasuk dapurmu.")]),
    dict(gambar="06.png", redup=.78, label="FAKTANYA…",
         baris=[(N, "Nah, ini yang jarang disebut. Bukti kisah tadi sebenarnya tipis. Dan sejak tahun 1901, dua perempuan Amerika sudah lebih dulu mengajukan paten kantong teh. Jadi si pedagang mungkin bukan penemunya, tapi ikut membuatnya populer.")],
         kartu=[[.03, "1901 · Lawson & McLaren mengajukan paten kantong teh"],
                [.25, "1903 · patennya terbit di Amerika"],
                [.47, "±1908 · kisah Thomas Sullivan, buktinya tipis"],
                [.69, "Bahan: sutra → kain kasa → kertas"]]),
    dict(gambar="01.png", arah="keluar", min_durasi=6.5, jeda_akhir=1.2,
         baris=[(N, "Benda apa lagi yang mau kamu tahu asal-usulnya? Tulis di kolom komentar.")],
         kartu_akhir=dict(mulai=.45, atas="ASAL-USUL", judul="BESOK:\nBENDA LAINNYA", bawah="Follow biar nggak ketinggalan!")),
]
for _a in ADEGAN:
    _a.setdefault("jeda_akhir", .6)
    _a.setdefault("waktu", "siang"); _a.setdefault("kamera", dict(dari=[0, 4, 16], ke=[0, 4, 15], lihat=[0, 2.5, 0]))
