"""Tema ASAL-USUL BENDA SEHARI-HARI — Korek api. (DRAF — belum diunggah)

Fakta: pemantik Döbereiner (Jerman, 1823: hidrogen + platina) lebih dulu daripada korek gesek; John Walker (apoteker,
Stockton-on-Tees, Inggris) 1826 tak sengaja menyalakan batang pengaduk berlapis campuran kimia kering, dijual 1827,
tidak dipatenkan; korek fosfor putih 1830-an menyebabkan nekrosis rahang ("phossy jaw") pada buruh; korek aman
(fosfor merah di sisi kotak) dirintis Gustaf Erik Pasch, Swedia, 1844.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "drama"))
from pemeran import GEMINI  # noqa: E402

SERIAL = "Asal-Usul"
EPISODE = 'KOREK API'
NAMA_FILE = 'asal-usul-korek-api'
GAYA = "komik"
SUARA = "adegan"
TOKOH = {"narator": dict(GEMINI["narator"], gaya="seperti kreator video pendek yang santai, akrab, dan bikin penasaran; "
                         "jelas, mengalir, tempo agak cepat")}
PELAFALAN = {'1823': 'seribu delapan ratus dua puluh tiga', '1826': 'seribu delapan ratus dua puluh enam', 'John Walker': 'Jon Woker', 'Walker': 'Woker'}
N = "narator"

ADEGAN = [
    dict(gambar="01.png", fade_masuk=False, teks_besar='PEMANTIK\nLEBIH TUA', teks_besar_durasi=3.0,
         baris=[(N, 'Percaya nggak, pemantik api ternyata ditemukan lebih dulu daripada korek api kayu.'), (N, 'Dan korek kayu pertama, lahir karena nggak sengaja.')]),
    dict(gambar="02.png", label='Jerman, 1823',
         baris=[(N, 'Tahun 1823, seorang ahli kimia Jerman membuat pemantik meja. Isinya gas hidrogen yang menyala begitu kena platina.'), (N, 'Praktis, tapi besar dan berbahaya.')]),
    dict(gambar="03.png", label='Inggris, 1826',
         baris=[(N, 'Tiga tahun kemudian di Inggris, apoteker John Walker sedang mengaduk campuran bahan kimia dengan sebatang kayu.'), (N, 'Di ujung kayunya, tersisa gumpalan kering.')]),
    dict(gambar="04.png", label='Nggak sengaja',
         baris=[(N, 'Dia mencoba mengeriknya ke lantai perapian. Dan kayu itu langsung menyala.')]),
    dict(gambar="05.png", label='Nggak dipatenkan',
         baris=[(N, 'Walker menjualnya di tokonya, tapi menolak mematenkannya. Orang lain pun menirunya, dan jadi kaya.')]),
    dict(gambar="06.png", label='Korek yang beracun',
         baris=[(N, 'Korek generasi berikutnya memakai fosfor putih yang beracun, sampai merusak rahang para buruh pabriknya.'), (N, 'Makanya lahir korek aman. Bahan pemicunya dipindah ke sisi kotak.')]),
    dict(gambar="06.png", redup=.78, label="FAKTANYA…",
         baris=[(N, 'Jadi sisi kasar di kotak korekmu itu bukan hiasan. Itu penyelamat nyawa.')],
         kartu=[[0.03, '1823 · pemantik hidrogen dan platina'], [0.25, '1826 · John Walker, korek gesek pertama'], [0.47, '1830-an · fosfor putih, beracun'], [0.69, '1844 · korek aman dari Swedia']]),
    dict(gambar="01.png", arah="keluar", min_durasi=6.5, jeda_akhir=1.2,
         baris=[(N, "Benda apa lagi yang mau kamu tahu asal-usulnya? Tulis di kolom komentar.")],
         kartu_akhir=dict(mulai=.45, atas="ASAL-USUL", judul="BESOK:\nBENDA LAINNYA", bawah="Follow biar nggak ketinggalan!")),
]
for _a in ADEGAN:
    _a.setdefault("waktu", "siang"); _a.setdefault("kamera", dict(dari=[0, 4, 16], ke=[0, 4, 15], lihat=[0, 2.5, 0]))
