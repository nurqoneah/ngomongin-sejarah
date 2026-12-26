"""Tema ASAL-USUL BENDA SEHARI-HARI — Sikat Gigi. (DRAF — belum diunggah)

Fakta: ranting kunyah (termasuk siwak) dipakai ribuan tahun; sikat berbulu (bulu babi pada gagang bambu/tulang)
dikenal di Tiongkok — sering disebut dari masa Dinasti Tang, yang jelas tercatat akhir abad ke-15; William Addis
(Inggris) membuat sikat gigi dari tulang dan bulu hewan ±1780, menurut kisah yang terkenal saat ia dipenjara,
lalu memproduksinya massal; bulu nilon menggantikan bulu hewan pada 1938.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "drama"))
from pemeran import GEMINI  # noqa: E402

SERIAL = "Asal-Usul"
EPISODE = "SIKAT GIGI"
NAMA_FILE = "asal-usul-sikat-gigi"
GAYA = "komik"
SUARA = "adegan"
TOKOH = {"narator": dict(GEMINI["narator"], gaya="seperti kreator video pendek yang santai, akrab, dan bikin penasaran; "
                         "jelas, mengalir, tempo agak cepat")}
PELAFALAN = {"1780": "seribu tujuh ratus delapan puluh", "1938": "seribu sembilan ratus tiga puluh delapan",
             "Addis": "Edis", "William": "Wiliam"}
N = "narator"

ADEGAN = [
    dict(gambar="01.png", fade_masuk=False, teks_besar="LAHIR DI\nPENJARA", teks_besar_durasi=3.0,
         baris=[(N, "Sikat gigi yang kamu pakai tadi pagi, menurut kisah yang paling terkenal, lahir di dalam penjara."),
                (N, "Dan bahan pertamanya, tulang sisa makan malam.")]),
    dict(gambar="02.png", label="Ribuan tahun sebelumnya",
         baris=[(N, "Selama ribuan tahun, orang membersihkan gigi dengan ranting yang ujungnya dikunyah sampai berserabut."),
                (N, "Siwak, yang masih dipakai sampai sekarang, termasuk di dalamnya.")]),
    dict(gambar="03.png", label="Tiongkok",
         baris=[(N, "Sikat berbulu pertama muncul di Tiongkok. Bulunya dari babi hutan, gagangnya dari bambu atau tulang.")]),
    dict(gambar="04.png", label="Inggris, sekitar 1780",
         baris=[(N, "Lalu, sekitar tahun 1780 di Inggris, seorang pria bernama William Addis dipenjara."),
                (N, "Waktu itu orang menggosok gigi pakai kain dan jelaga. Dia merasa cara itu nggak bersih.")]),
    dict(gambar="05.png", label="Tulang dan bulu",
         baris=[(N, "Dia menyimpan sepotong tulang dari makanannya, melubanginya, lalu memasang bulu-bulu kecil yang diikat dan dilem."),
                (N, "Begitu bebas, dia menjualnya. Dan jadi kaya raya.")]),
    dict(gambar="06.png", label="1938 · nilon",
         baris=[(N, "Bulu hewan baru diganti nilon pada tahun 1938. Sejak itu bentuknya hampir nggak berubah.")]),
    dict(gambar="06.png", redup=.78, label="FAKTANYA…",
         baris=[(N, "Jadi benda kecil di kamar mandimu itu, perjalanannya dari ranting, bulu babi, sampai sel penjara.")],
         kartu=[[.03, "Ribuan tahun · ranting kunyah, termasuk siwak"],
                [.25, "Tiongkok · sikat berbulu babi bergagang bambu/tulang"],
                [.47, "±1780 · William Addis: tulang + bulu hewan"],
                [.69, "1938 · bulu nilon menggantikan bulu hewan"]]),
    dict(gambar="01.png", arah="keluar", min_durasi=6.5, jeda_akhir=1.2,
         baris=[(N, "Benda apa lagi yang mau kamu tahu asal-usulnya? Tulis di kolom komentar.")],
         kartu_akhir=dict(mulai=.45, atas="ASAL-USUL", judul="BESOK:\nBENDA LAINNYA", bawah="Follow biar nggak ketinggalan!")),
]
for _a in ADEGAN:
    _a.setdefault("waktu", "siang"); _a.setdefault("kamera", dict(dari=[0, 4, 16], ke=[0, 4, 15], lihat=[0, 2.5, 0]))
