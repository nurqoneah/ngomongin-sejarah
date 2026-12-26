"""Tema ASAL-USUL BENDA SEHARI-HARI — Teh Celup. (DRAF — belum diunggah)

Fakta (kisah yang paling terkenal): sekitar 1908, pedagang teh New York Thomas Sullivan mengirim sampel teh dalam
kantong sutra kecil sebagai pengganti kaleng; pelanggan mencelupkan kantongnya langsung; sutra lalu diganti kain
kasa, kemudian kertas. Catatan: paten "tea leaf holder" sudah diajukan 1901 (Lawson & McLaren) — jadi pakai
frasa "menurut kisah yang paling terkenal".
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
TOKOH = {"narator": dict(GEMINI["narator"], gaya="seperti kreator video pendek yang santai, akrab, dan bikin penasaran; "
                         "jelas, mengalir, tempo agak cepat")}
PELAFALAN = {"1908": "seribu sembilan ratus delapan", "Sullivan": "Salivan", "York": "York"}
N = "narator"

ADEGAN = [
    dict(gambar="01.png", fade_masuk=False, teks_besar="LAHIR KARENA\nSALAH PAHAM", teks_besar_durasi=3.0,
         baris=[(N, "Teh celup yang kamu seduh tiap pagi itu, lahir gara-gara salah paham."),
                (N, "Penemunya sendiri nggak pernah berniat membuatnya.")]),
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
         baris=[(N, "Hari ini, kantong kecil hasil salah paham itu ada di hampir setiap dapur. Termasuk dapurmu.")]),
    dict(gambar="06.png", redup=.78, label="FAKTANYA…",
         baris=[(N, "Jadi, kadang penemuan besar datang dari pelanggan yang salah cara pakai.")],
         kartu=[[.03, "±1908 · contoh teh dikirim dalam kantong sutra"],
                [.25, "Tujuannya cuma menghemat kaleng"],
                [.47, "Pelanggan mencelup kantongnya langsung"],
                [.69, "Sutra → kain kasa → kertas saring"]]),
    dict(gambar="01.png", arah="keluar", min_durasi=6.5, jeda_akhir=1.2,
         baris=[(N, "Benda apa lagi yang mau kamu tahu asal-usulnya? Tulis di kolom komentar.")],
         kartu_akhir=dict(mulai=.45, atas="ASAL-USUL", judul="BESOK:\nBENDA LAINNYA", bawah="Follow biar nggak ketinggalan!")),
]
for _a in ADEGAN:
    _a.setdefault("waktu", "siang"); _a.setdefault("kamera", dict(dari=[0, 4, 16], ke=[0, 4, 15], lihat=[0, 2.5, 0]))
