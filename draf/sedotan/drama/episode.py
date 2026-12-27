"""Tema ASAL-USUL BENDA SEHARI-HARI — Sedotan. (DRAF — belum diunggah)

Fakta: sebelum sedotan kertas orang memakai batang rumput gandum hitam (rye) yang cepat lembek dan memberi rasa rumput;
Marvin Stone (Washington, pembuat wadah rokok kertas) melilit kertas pada pensil dan mengelemnya, paten 1888, kemudian
dilapisi parafin; Joseph Friedman 1937 membuat sedotan tekuk (sekrup di dalam + benang gigi di luar) setelah melihat
putrinya kesulitan minum milkshake; sedotan plastik menggantikan kertas sekitar 1960-an.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "drama"))
from pemeran import GEMINI  # noqa: E402

SERIAL = "Asal-Usul"
EPISODE = 'SEDOTAN'
NAMA_FILE = 'asal-usul-sedotan'
GAYA = "komik"
SUARA = "adegan"
TOKOH = {"narator": dict(GEMINI["narator"], gaya="seperti kreator video pendek yang santai, akrab, dan bikin penasaran; "
                         "jelas, mengalir, tempo agak cepat")}
PELAFALAN = {'1888': 'seribu delapan ratus delapan puluh delapan', 'Marvin Stone': 'Marvin Ston', 'Joseph Friedman': 'Josef Fridmen', 'milkshake': 'milksyeik'}
N = "narator"

ADEGAN = [
    dict(gambar="01.png", fade_masuk=False, teks_besar='GARA-GARA\nRASA RUMPUT', teks_besar_durasi=3.0,
         baris=[(N, 'Sedotan lahir gara-gara seorang pria kesal, minumannya terasa seperti rumput.'), (N, 'Dan sedotan yang bisa ditekuk, itu hadiah seorang ayah untuk anaknya.')]),
    dict(gambar="02.png", label='Amerika, 1880-an',
         baris=[(N, 'Dulu, orang minum pakai batang rumput gandum yang berongga.'), (N, 'Masalahnya, batang itu cepat lembek, dan bikin minuman terasa seperti rumput.')]),
    dict(gambar="03.png", label='Kertas dan pensil',
         baris=[(N, 'Marvin Stone nggak tahan. Dia melilitkan selembar kertas di sebatang pensil, lalu mengelemnya.')]),
    dict(gambar="04.png", label='Paten 1888',
         baris=[(N, 'Jadilah sedotan kertas pertama, yang dia patenkan tahun 1888. Supaya nggak lembek, kertasnya dilapisi lilin.')]),
    dict(gambar="05.png", label='Hampir 50 tahun kemudian',
         baris=[(N, 'Hampir lima puluh tahun kemudian, Joseph Friedman melihat putri kecilnya susah payah minum milkshake. Sedotannya lurus, dan gelasnya terlalu tinggi.')]),
    dict(gambar="06.png", label='Sekrup dan benang',
         baris=[(N, 'Dia memasukkan sekrup ke dalam sedotan, lalu melilit bagian luarnya dengan benang gigi.'), (N, 'Jadilah lekukan yang bisa ditekuk.')]),
    dict(gambar="06.png", redup=.78, label="FAKTANYA…",
         baris=[(N, 'Dari rumput, kertas, lalu plastik. Dan sekarang, balik lagi ke kertas.')],
         kartu=[[0.03, 'Dulu · batang rumput gandum hitam'], [0.25, '1888 · Marvin Stone, sedotan kertas'], [0.47, '1937 · Joseph Friedman, sedotan tekuk'], [0.69, '1960-an · plastik menggantikan kertas']]),
    dict(gambar="01.png", arah="keluar", min_durasi=6.5, jeda_akhir=1.2,
         baris=[(N, "Benda apa lagi yang mau kamu tahu asal-usulnya? Tulis di kolom komentar.")],
         kartu_akhir=dict(mulai=.45, atas="ASAL-USUL", judul="BESOK:\nBENDA LAINNYA", bawah="Follow biar nggak ketinggalan!")),
]
for _a in ADEGAN:
    _a.setdefault("waktu", "siang"); _a.setdefault("kamera", dict(dari=[0, 4, 16], ke=[0, 4, 15], lihat=[0, 2.5, 0]))
