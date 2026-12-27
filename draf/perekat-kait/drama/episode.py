"""Tema ASAL-USUL BENDA SEHARI-HARI — Perekat kait (Velcro). (DRAF — belum diunggah)

Fakta: Georges de Mestral (insinyur Swiss), 1941 pulang berjalan/berburu di pegunungan bersama anjingnya, biji burdock
menempel di pakaian dan bulu anjing; di mikroskop terlihat kait kecil; bertahun-tahun mencari cara produksi (nilon);
paten Swiss diberikan 1955; nama dari "velours" + "crochet"; populer setelah dipakai program antariksa 1960-an.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "drama"))
from pemeran import GEMINI  # noqa: E402

SERIAL = "Asal-Usul"
EPISODE = 'PEREKAT KAIT'
NAMA_FILE = 'asal-usul-perekat-kait'
GAYA = "komik"
SUARA = "adegan"
TOKOH = {"narator": dict(GEMINI["narator"], gaya="seperti kreator video pendek yang santai, akrab, dan bikin penasaran; "
                         "jelas, mengalir, tempo agak cepat")}
PELAFALAN = {'1941': 'seribu sembilan ratus empat puluh satu', '1955': 'seribu sembilan ratus lima puluh lima', 'Georges': 'Jorj'}
N = "narator"

ADEGAN = [
    dict(gambar="01.png", fade_masuk=False, teks_besar='DITIRU DARI\nBIJI RUMPUT', teks_besar_durasi=3.0,
         baris=[(N, 'Perekat kretek-kretek di sepatu dan tasmu itu, idenya datang dari biji rumput yang nempel di bulu anjing.'), (N, 'Dan penemunya sempat ditertawakan.')]),
    dict(gambar="02.png", label='Swiss, 1941',
         baris=[(N, 'Tahun 1941, insinyur Swiss bernama Georges de Mestral pulang berburu di pegunungan bersama anjingnya.'), (N, 'Celananya dan bulu anjingnya penuh biji tanaman yang menempel kuat.')]),
    dict(gambar="03.png", label='Di bawah mikroskop',
         baris=[(N, 'Dia nggak kesal. Dia malah penasaran, lalu melihat biji itu di bawah mikroskop.'), (N, 'Ternyata ujungnya penuh kait kecil yang nyangkut di serat kain.')]),
    dict(gambar="04.png", label='Kait dan gelung',
         baris=[(N, 'Idenya sederhana. Satu sisi kain penuh kait, sisi lain penuh gelung halus. Ditekan, nempel. Ditarik, lepas.')]),
    dict(gambar="05.png", label='Bertahun-tahun mencoba',
         baris=[(N, 'Tapi membuatnya susah. Butuh bertahun-tahun, sampai dia menemukan bahan yang pas, yaitu nilon. Patennya baru keluar tahun 1955.')]),
    dict(gambar="06.png", label='Era antariksa',
         baris=[(N, 'Awalnya nggak laku. Sampai para astronot memakainya untuk menahan barang supaya nggak melayang.'), (N, 'Sejak itu, perekat ini ada di mana-mana.')]),
    dict(gambar="06.png", redup=.78, label="FAKTANYA…",
         baris=[(N, 'Jadi lain kali celanamu penuh biji rumput, jangan buru-buru kesal. Siapa tahu itu ide besar.')],
         kartu=[[0.03, '1941 · biji tanaman menempel di bulu anjing'], [0.25, 'Mikroskop · ratusan kait kecil'], [0.47, '1955 · paten keluar, bahan nilon'], [0.69, '1960-an · dipakai astronot, lalu mendunia']]),
    dict(gambar="01.png", arah="keluar", min_durasi=6.5, jeda_akhir=1.2,
         baris=[(N, "Benda apa lagi yang mau kamu tahu asal-usulnya? Tulis di kolom komentar.")],
         kartu_akhir=dict(mulai=.45, atas="ASAL-USUL", judul="BESOK:\nBENDA LAINNYA", bawah="Follow biar nggak ketinggalan!")),
]
for _a in ADEGAN:
    _a.setdefault("waktu", "siang"); _a.setdefault("kamera", dict(dari=[0, 4, 16], ke=[0, 4, 15], lihat=[0, 2.5, 0]))
