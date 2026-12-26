"""CONTOH tema baru (26 Des 2026): ASAL-USUL BENDA SEHARI-HARI — Mi Instan. (DRAF — belum diunggah)

Format info: satu narator (Gemini Charon), satu rekaman utuh per adegan, tanpa dialog.
Tampilan: halaman komik + satu ilustrasi kertas potong per adegan (gambar/NN.png).
Fakta: Momofuku Ando (lahir 1910 di Taiwan) meluncurkan Chicken Ramen 25 Agustus 1958 lewat Nissin;
teknik goreng kilat terilhami tempura; harga awal ±35 yen, beberapa kali lipat mi segar; Cup Noodles 1971;
Indonesia: Supermi 1968, Indomie 1972, Indomie Mi Goreng 1983; konsumsi Indonesia ±14 miliar porsi/tahun (WINA).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "drama"))
from pemeran import GEMINI  # noqa: E402

SERIAL = "Asal-Usul"
EPISODE = "MI INSTAN"
NAMA_FILE = "asal-usul-mi-instan"
GAYA = "komik"
SUARA = "adegan"
TOKOH = {"narator": dict(GEMINI["narator"], gaya="seperti kreator video pendek yang santai, akrab, dan bikin penasaran; "
                         "jelas, mengalir, tempo agak cepat")}
PELAFALAN = {"1958": "seribu sembilan ratus lima puluh delapan", "1971": "seribu sembilan ratus tujuh puluh satu",
             "1968": "seribu sembilan ratus enam puluh delapan", "1972": "seribu sembilan ratus tujuh puluh dua",
             "1983": "seribu sembilan ratus delapan puluh tiga", "14": "empat belas", "48": "empat puluh delapan",
             "Momofuku": "Momofuku", "Nissin": "Nisin"}
N = "narator"

ADEGAN = [
    dict(gambar="01.png", fade_masuk=False, teks_besar="MI INSTAN\nITU MEWAH?", teks_besar_durasi=3.0,
         baris=[(N, "Mi instan itu makanan anak kos, kan? Murah, cepat, penyelamat tanggal tua."),
                (N, "Padahal waktu pertama kali dijual, mi instan justru barang mewah.")]),
    dict(gambar="02.png", label="Jepang, setelah perang",
         baris=[(N, "Ceritanya mulai di Jepang, setelah Perang Dunia Kedua. Makanan langka, dan orang rela antre panjang di malam yang dingin, cuma demi semangkuk ramen."),
                (N, "Seorang pengusaha bernama Momofuku Ando melihat antrean itu, dan nggak bisa melupakannya.")]),
    dict(gambar="03.png", label="Gubuk di belakang rumah",
         baris=[(N, "Di umur 48 tahun, setelah usahanya bangkrut, dia mengurung diri di gubuk kecil di belakang rumah."),
                (N, "Targetnya cuma satu: mi yang awet, enak, dan matang hanya dengan air panas. Setahun penuh dia gagal terus.")]),
    dict(gambar="04.png", label="Ide dari dapur",
         baris=[(N, "Jawabannya datang dari dapur. Dia memperhatikan istrinya menggoreng tempura."),
                (N, "Minyak panas ternyata mengusir air dari adonan dan meninggalkan lubang-lubang kecil. Kalau disiram air panas, lubang itu menyerap air, dan mi kembali lembut.")]),
    dict(gambar="05.png", label="25 Agustus 1958",
         baris=[(N, "Tahun 1958, lahirlah Chicken Ramen, mi instan pertama di dunia."),
                (N, "Harganya? Sekitar enam kali lipat mi segar di warung. Orang menyebutnya ramen ajaib, dan cuma yang berduit yang beli.")]),
    dict(gambar="06.png", label="1971 · versi gelas",
         baris=[(N, "Tahun 1971, Ando menemukan ide berikutnya. Dia melihat orang Amerika mematahkan mi, lalu menyeduhnya di gelas kertas."),
                (N, "Dari situ lahir mi gelas. Dan harga mi instan terus turun, sampai jadi makanan sejuta umat.")]),
    dict(gambar="07.png", label="Sampai di Indonesia",
         baris=[(N, "Di Indonesia, mi instan pertama muncul tahun 1968. Empat tahun kemudian, lahir merek yang kamu pasti kenal."),
                (N, "Sekarang, orang Indonesia menghabiskan sekitar 14 miliar bungkus setahun. Terbanyak kedua di dunia.")]),
    dict(gambar="07.png", redup=.78, label="FAKTANYA…",
         baris=[(N, "Jadi, makanan paling merakyat hari ini, dulunya barang mewah yang lahir dari antrean orang kelaparan.")],
         kartu=[[.03, "1958 · Chicken Ramen, mi instan pertama (Momofuku Ando)"],
                [.25, "Kuncinya: digoreng kilat, terilhami tempura"],
                [.47, "1971 · mi gelas pertama"],
                [.69, "Indonesia: ±14 miliar porsi per tahun (WINA)"]]),
    dict(gambar="01.png", arah="keluar", min_durasi=6.5, jeda_akhir=1.2,
         baris=[(N, "Besok, benda apa lagi yang mau kamu tahu asal-usulnya? Tulis di kolom komentar.")],
         kartu_akhir=dict(mulai=.45, atas="ASAL-USUL", judul="BESOK:\nBENDA LAINNYA", bawah="Follow biar nggak ketinggalan!")),
]
for _a in ADEGAN:
    _a.setdefault("waktu", "siang"); _a.setdefault("kamera", dict(dari=[0, 4, 16], ke=[0, 4, 15], lihat=[0, 2.5, 0]))
