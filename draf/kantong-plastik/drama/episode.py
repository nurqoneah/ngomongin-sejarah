"""Tema ASAL-USUL BENDA SEHARI-HARI — Kantong plastik. (DRAF — belum diunggah)

Fakta: Sten Gustaf Thulin (insinyur Swedia, perusahaan Celloplast) merancang kantong plastik satu lembar berpegangan
sekitar 1959, dipatenkan 1965; menurut anaknya (Raoul Thulin, wawancara BBC 2019) tujuannya mengganti kantong kertas
yang menebang pohon dan dipakai berulang, dan ayahnya selalu membawa satu kantong terlipat di saku; akhir 1970-an
kantong plastik menguasai ±80% pasar kantong di Eropa.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "drama"))
from pemeran import GEMINI  # noqa: E402

SERIAL = "Asal-Usul"
EPISODE = 'KANTONG PLASTIK'
NAMA_FILE = 'asal-usul-kantong-plastik'
GAYA = "komik"
SUARA = "adegan"
TOKOH = {"narator": dict(GEMINI["narator"], gaya="seperti kreator video pendek yang santai, akrab, dan bikin penasaran; "
                         "jelas, mengalir, tempo agak cepat")}
PELAFALAN = {'1959': 'seribu sembilan ratus lima puluh sembilan', '1965': 'seribu sembilan ratus enam puluh lima', 'Sten Gustaf Thulin': 'Sten Gustaf Tulin'}
N = "narator"

ADEGAN = [
    dict(gambar="01.png", fade_masuk=False, teks_besar='DIBUAT UNTUK\nSELAMATKAN BUMI', teks_besar_durasi=3.0,
         baris=[(N, 'Kantong kresek yang sekarang dimusuhi itu, awalnya dibuat untuk menyelamatkan bumi.'), (N, 'Serius. Itu cerita anak penemunya sendiri.')]),
    dict(gambar="02.png", label='Swedia, 1959',
         baris=[(N, 'Tahun 1959, insinyur Swedia bernama Sten Gustaf Thulin gelisah melihat kantong kertas.'), (N, 'Untuk membuatnya, pohon harus terus ditebang.')]),
    dict(gambar="03.png", label='Satu lembar plastik',
         baris=[(N, 'Dia merancang kantong dari satu lembar plastik yang dilipat, direkatkan dengan panas, lalu dilubangi jadi pegangan.'), (N, 'Ringan, kuat, dan tahan air.')]),
    dict(gambar="04.png", label='Untuk dipakai ulang',
         baris=[(N, 'Rencananya, satu kantong dipakai berkali-kali. Dia sendiri selalu membawa satu, terlipat di sakunya.')]),
    dict(gambar="05.png", label='Paten 1965',
         baris=[(N, 'Desain itu dipatenkan tahun 1965. Dalam belasan tahun, kantong plastik menguasai toko-toko di Eropa, lalu seluruh dunia.')]),
    dict(gambar="06.png", label='Kenyataannya',
         baris=[(N, 'Masalahnya, kantong itu terlalu murah. Orang memakainya sekali, lalu membuangnya.'), (N, 'Padahal plastiknya bertahan ratusan tahun.')]),
    dict(gambar="06.png", redup=.78, label="FAKTANYA…",
         baris=[(N, 'Jadi masalahnya bukan di kantongnya. Tapi di cara kita memakainya.')],
         kartu=[[0.03, '1959 · dirancang Sten Gustaf Thulin, Swedia'], [0.25, 'Tujuan · mengganti kantong kertas'], [0.47, '1965 · dipatenkan'], [0.69, 'Akhir 1970-an · menguasai pasar Eropa']]),
    dict(gambar="01.png", arah="keluar", min_durasi=6.5, jeda_akhir=1.2,
         baris=[(N, "Benda apa lagi yang mau kamu tahu asal-usulnya? Tulis di kolom komentar.")],
         kartu_akhir=dict(mulai=.45, atas="ASAL-USUL", judul="BESOK:\nBENDA LAINNYA", bawah="Follow biar nggak ketinggalan!")),
]
for _a in ADEGAN:
    _a.setdefault("waktu", "siang"); _a.setdefault("kamera", dict(dari=[0, 4, 16], ke=[0, 4, 15], lihat=[0, 2.5, 0]))
