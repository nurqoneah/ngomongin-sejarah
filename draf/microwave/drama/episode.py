"""Tema ASAL-USUL BENDA SEHARI-HARI — Microwave. (DRAF — belum diunggah)

Fakta: Percy Spencer (Raytheon, AS), berhenti sekolah usia ±12 tahun, 1945 menyadari camilan cokelat di sakunya meleleh
saat menguji magnetron radar; mencoba biji jagung (jadi popcorn) lalu telur (meledak ke muka rekannya); oven pertama
"Radarange" dijual 1947: tinggi ±1,7 m, berat ±340 kg, harga ribuan dolar; versi meja dapur (Amana) 1967.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "drama"))
from pemeran import GEMINI  # noqa: E402

SERIAL = "Asal-Usul"
EPISODE = 'MICROWAVE'
NAMA_FILE = 'asal-usul-microwave'
GAYA = "komik"
SUARA = "adegan"
TOKOH = {"narator": dict(GEMINI["narator"], gaya="seperti kreator video pendek yang santai, akrab, dan bikin penasaran; "
                         "jelas, mengalir, tempo agak cepat")}
PELAFALAN = {'1945': 'seribu sembilan ratus empat puluh lima', '1947': 'seribu sembilan ratus empat puluh tujuh', '1967': 'seribu sembilan ratus enam puluh tujuh', '340': 'tiga ratus empat puluh', 'Percy Spencer': 'Persi Spenser'}
N = "narator"

ADEGAN = [
    dict(gambar="01.png", fade_masuk=False, teks_besar='GARA-GARA\nCOKELAT MELELEH', teks_besar_durasi=3.0,
         baris=[(N, 'Microwave di dapurmu itu ditemukan gara-gara sebatang cokelat yang meleleh di saku celana.'), (N, 'Dan penemunya, bahkan nggak tamat sekolah dasar.')]),
    dict(gambar="02.png", label='Amerika, 1945',
         baris=[(N, 'Tahun 1945, insinyur bernama Percy Spencer sedang menguji magnetron, tabung pemancar gelombang untuk radar perang.'), (N, 'Tiba-tiba, cokelat di sakunya lembek dan meleleh.')]),
    dict(gambar="03.png", label='Percobaan pertama',
         baris=[(N, 'Dia penasaran. Dia ambil biji jagung, lalu didekatkan ke tabung itu. Jadilah popcorn.')]),
    dict(gambar="04.png", label='Percobaan kedua',
         baris=[(N, 'Besoknya dia coba sebutir telur. Telurnya meledak, tepat di muka rekan kerjanya.')]),
    dict(gambar="05.png", label='1947 · oven pertama',
         baris=[(N, 'Dua tahun kemudian, oven microwave pertama dijual. Tingginya setinggi orang dewasa, beratnya sekitar 340 kilo, dan harganya lebih mahal dari mobil.')]),
    dict(gambar="06.png", label='1967 · masuk dapur',
         baris=[(N, 'Baru tahun 1967 muncul versi kecil yang muat di meja dapur.'), (N, 'Sejak itu, memanaskan makanan cukup hitungan menit.')]),
    dict(gambar="06.png", redup=.78, label="FAKTANYA…",
         baris=[(N, 'Jadi perjalanannya dari radar perang, cokelat yang meleleh, sampai nasi semalam yang hangat lagi.')],
         kartu=[[0.03, '1945 · Percy Spencer menguji magnetron radar'], [0.25, 'Uji pertama · popcorn, lalu telur yang meledak'], [0.47, '1947 · oven pertama, berat ±340 kg'], [0.69, '1967 · versi kecil untuk meja dapur']]),
    dict(gambar="01.png", arah="keluar", min_durasi=6.5, jeda_akhir=1.2,
         baris=[(N, "Benda apa lagi yang mau kamu tahu asal-usulnya? Tulis di kolom komentar.")],
         kartu_akhir=dict(mulai=.45, atas="ASAL-USUL", judul="BESOK:\nBENDA LAINNYA", bawah="Follow biar nggak ketinggalan!")),
]
for _a in ADEGAN:
    _a.setdefault("waktu", "siang"); _a.setdefault("kamera", dict(dari=[0, 4, 16], ke=[0, 4, 15], lihat=[0, 2.5, 0]))
