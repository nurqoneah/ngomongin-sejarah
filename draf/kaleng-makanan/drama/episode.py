"""Tema ASAL-USUL BENDA SEHARI-HARI — Kaleng Makanan. (DRAF — belum diunggah)

Fakta: pemerintah Prancis menawarkan hadiah 12.000 franc (1795) untuk cara mengawetkan makanan tentara;
Nicolas Appert menang 1810 (makanan dalam botol kaca tertutup rapat lalu direbus); Peter Durand mematenkan wadah
besi berlapis timah di Inggris, 1810; kaleng awal dibuka dengan pahat dan palu; pembuka kaleng khusus baru
dipatenkan 1855 (Robert Yeates, Inggris) dan 1858 (Ezra Warner, AS).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "drama"))
from pemeran import GEMINI  # noqa: E402

SERIAL = "Asal-Usul"
EPISODE = "KALENG MAKANAN"
NAMA_FILE = "asal-usul-kaleng-makanan"
GAYA = "komik"
SUARA = "adegan"
TOKOH = {"narator": dict(GEMINI["narator"], gaya="seperti kreator video pendek yang santai, akrab, dan bikin penasaran; "
                         "jelas, mengalir, tempo agak cepat")}
PELAFALAN = {"1810": "seribu delapan ratus sepuluh", "1855": "seribu delapan ratus lima puluh lima",
             "12.000": "dua belas ribu", "Appert": "Aper", "Nicolas": "Nikola", "Durand": "Durand"}
N = "narator"

ADEGAN = [
    dict(gambar="01.png", fade_masuk=False, teks_besar="BUKANYA\nPAKAI PALU?!", teks_besar_durasi=3.0,
         baris=[(N, "Kaleng sarden di dapurmu punya sejarah yang aneh."),
                (N, "Kaleng makanan ditemukan hampir setengah abad lebih dulu daripada pembuka kalengnya.")]),
    dict(gambar="02.png", label="Prancis, akhir 1700-an",
         baris=[(N, "Ceritanya mulai di Prancis. Tentara harus berjalan jauh, dan makanannya keburu busuk di jalan."),
                (N, "Pemerintah pun menawarkan hadiah 12.000 franc, buat siapa saja yang bisa mengawetkan makanan.")]),
    dict(gambar="03.png", label="Botol yang direbus",
         baris=[(N, "Pemenangnya seorang juru masak, Nicolas Appert. Caranya: makanan dimasukkan ke botol kaca, ditutup rapat, lalu direbus."),
                (N, "Makanan itu tahan berbulan-bulan. Tapi botol kaca gampang pecah.")]),
    dict(gambar="04.png", label="Inggris, 1810",
         baris=[(N, "Tahun 1810, di Inggris, muncul ide yang lebih kuat: wadah dari besi berlapis timah. Lahirlah kaleng.")]),
    dict(gambar="05.png", label="Terus, bukanya gimana?",
         baris=[(N, "Masalahnya, kaleng zaman itu tebal banget. Petunjuknya pun jujur: buka dengan pahat dan palu."),
                (N, "Tentara malah membukanya pakai bayonet.")]),
    dict(gambar="06.png", label="1855 · akhirnya",
         baris=[(N, "Pembuka kaleng baru dipatenkan tahun 1855, setelah kalengnya dibuat lebih tipis. Empat puluh lima tahun kemudian.")]),
    dict(gambar="06.png", redup=.78, label="FAKTANYA…",
         baris=[(N, "Jadi selama puluhan tahun, orang makan makanan kaleng dengan cara dipalu.")],
         kartu=[[.03, "Hadiah 12.000 franc untuk pengawet makanan tentara"],
                [.25, "1810 · Appert menang dengan botol yang direbus"],
                [.47, "1810 · kaleng besi berlapis timah dipatenkan"],
                [.69, "1855 · pembuka kaleng pertama dipatenkan"]]),
    dict(gambar="01.png", arah="keluar", min_durasi=6.5, jeda_akhir=1.2,
         baris=[(N, "Benda apa lagi yang mau kamu tahu asal-usulnya? Tulis di kolom komentar.")],
         kartu_akhir=dict(mulai=.45, atas="ASAL-USUL", judul="BESOK:\nBENDA LAINNYA", bawah="Follow biar nggak ketinggalan!")),
]
for _a in ADEGAN:
    _a.setdefault("waktu", "siang"); _a.setdefault("kamera", dict(dari=[0, 4, 16], ke=[0, 4, 15], lihat=[0, 2.5, 0]))
