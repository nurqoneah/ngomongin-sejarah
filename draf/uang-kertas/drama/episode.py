"""Tema ASAL-USUL BENDA SEHARI-HARI — Uang Kertas. (DRAF — belum diunggah)

Format info: satu narator (Gemini Charon), satu rekaman per adegan, ilustrasi kertas potong per adegan.
Fakta: jiaozi muncul di Sichuan (Dinasti Song) awal abad ke-11 karena koin besi berat; negara mengambil alih
penerbitannya ±1023–1024; Marco Polo menulis soal uang kertas di masa Kubilai Khan (akhir abad ke-13);
uang kertas pertama Eropa: Stockholms Banco, Swedia, 1661 (koin pelat tembaga Swedia bisa belasan kilo);
Indonesia: Oeang Republik Indonesia (ORI) beredar 30 Oktober 1946 — kini Hari Oeang.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "drama"))
from pemeran import GEMINI  # noqa: E402

SERIAL = "Asal-Usul"
EPISODE = "UANG KERTAS"
NAMA_FILE = "asal-usul-uang-kertas"
GAYA = "komik"
SUARA = "adegan"
TOKOH = {"narator": dict(GEMINI["narator"], gaya="seperti kreator video pendek yang santai, akrab, dan bikin penasaran; "
                         "jelas, mengalir, tempo agak cepat")}
PELAFALAN = {"1661": "seribu enam ratus enam puluh satu", "1946": "seribu sembilan ratus empat puluh enam",
             "30": "tiga puluh", "Sichuan": "Sicuan", "Marco": "Marko"}
N = "narator"

ADEGAN = [
    dict(gambar="01.png", fade_masuk=False, teks_besar="CUMA KERTAS,\nKOK BERHARGA?", teks_besar_durasi=3.0,
         baris=[(N, "Coba pikir. Uang di dompetmu itu cuma selembar kertas. Kenapa semua orang mau menukarnya dengan barang?"),
                (N, "Jawabannya ada di Tiongkok, seribu tahun yang lalu.")]),
    dict(gambar="02.png", label="Sichuan, Tiongkok · abad ke-11",
         baris=[(N, "Di daerah Sichuan, uangnya terbuat dari besi. Berat banget."),
                (N, "Mau beli kain sutra saja, pedagang harus memikul koin berkilo-kilo ke pasar.")]),
    dict(gambar="03.png", label="Titip koin, bawa kertas",
         baris=[(N, "Para pedagang lalu punya akal. Koinnya dititipkan di toko yang dipercaya, dan mereka cuma membawa selembar kertas tanda titipan."),
                (N, "Lama-lama, kertas itu sendiri yang dipakai untuk membayar.")]),
    dict(gambar="04.png", label="Negara ikut mencetak",
         baris=[(N, "Pemerintah melihat ide itu, lalu mengambil alih. Lahirlah uang kertas resmi pertama di dunia."),
                (N, "Nilainya bukan dari kertasnya, tapi dari janji: kertas ini bisa ditukar.")]),
    dict(gambar="05.png", label="Dua abad kemudian",
         baris=[(N, "Waktu pengelana Eropa, Marco Polo, sampai di Tiongkok, dia tercengang. Orang di sana membeli apa saja dengan kertas."),
                (N, "Di Eropa, ceritanya nyaris tidak dipercaya.")]),
    dict(gambar="06.png", label="Swedia, 1661",
         baris=[(N, "Eropa baru menyusul tahun 1661, di Swedia. Alasannya mirip: koin tembaga mereka berupa pelat, dan ada yang beratnya belasan kilo."),
                (N, "Sebuah bank di Stockholm akhirnya mencetak kertas sebagai gantinya.")]),
    dict(gambar="07.png", label="Indonesia, 30 Oktober 1946",
         baris=[(N, "Di Indonesia, uang kertas Republik pertama beredar tanggal 30 Oktober 1946."),
                (N, "Namanya Oeang Republik Indonesia. Tanggal itu sekarang diperingati sebagai Hari Oeang.")]),
    dict(gambar="07.png", redup=.78, label="FAKTANYA…",
         baris=[(N, "Jadi uang kertas lahir bukan karena orang suka kertas, tapi karena orang capek memikul besi.")],
         kartu=[[.03, "Abad ke-11 · jiaozi, uang kertas pertama (Sichuan)"],
                [.25, "Awalnya: tanda titipan koin besi milik pedagang"],
                [.47, "1661 · uang kertas pertama Eropa (Swedia)"],
                [.69, "30 Okt 1946 · ORI beredar — Hari Oeang"]]),
    dict(gambar="01.png", arah="keluar", min_durasi=6.5, jeda_akhir=1.2,
         baris=[(N, "Benda apa lagi yang mau kamu tahu asal-usulnya? Tulis di kolom komentar.")],
         kartu_akhir=dict(mulai=.45, atas="ASAL-USUL", judul="BESOK:\nBENDA LAINNYA", bawah="Follow biar nggak ketinggalan!")),
]
for _a in ADEGAN:
    _a.setdefault("waktu", "siang"); _a.setdefault("kamera", dict(dari=[0, 4, 16], ke=[0, 4, 15], lihat=[0, 2.5, 0]))
