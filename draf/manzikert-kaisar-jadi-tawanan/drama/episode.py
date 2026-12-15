"""Format INFO (permintaan pemilik 16 Des 2026: bukan cerita/dialog, cukup informasi; tanpa balon ucapan).
Kaisar Jadi Tawanan — Pertempuran Manzikert, 26 Agustus 1071. (DRAF — belum diunggah)

Gaya dongeng: satu narator bercerita mengalir, satu rekaman utuh per adegan (SUARA = "adegan"),
kutipan tokoh tampil sebagai balon ucapan. Gaya gambar: komik boneka kertas.
Sumber: ringkasan sejarah Pertempuran Manzikert (Alp Arslan, Romanos IV Diogenes, Andronikos Doukas);
dialog pengampunan mengikuti versi yang umum dikutip dari kronik abad pertengahan (versinya berbeda-beda);
jawaban Romanos atas tawaran damai ("dibicarakan di ibu kotamu") diparafrasekan dari kronik.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "drama"))
from pemeran import GEMINI  # noqa: E402

SERIAL = "Ngomongin Sejarah"
EPISODE = "MANZIKERT 1071"
NAMA_FILE = "manzikert-info"
GAYA = "komik"
SUARA = "adegan"

TOKOH = {
    "narator": dict(GEMINI["narator"], gaya="seperti pembawa konten sejarah yang santai, jelas, dan enak didengar, mengalir tanpa terputus, tempo sedang"),
    "alp": dict(nama="Alp Arslan", warna="#1f7a8c"),
    "romanos": dict(nama="Kaisar Romanos", warna="#6c3483"),
    "doukas": dict(nama="Andronikos Doukas", warna="#566573"),
    "seljuk": dict(nama="Prajurit Seljuk"),
    "bizantium": dict(nama="Prajurit Bizantium"),
}
PELAFALAN = {"1071": "seribu tujuh puluh satu", "Doukas": "Dukas", "Seljuk": "Seljuk", "26": "dua puluh enam"}
N = "narator"

ADEGAN = [
    # 1. COLD OPEN
    dict(waktu="senja", fade_masuk=False, teks_besar="KAISAR\nJADI TAWANAN", teks_besar_durasi=3.2,
         kamera=dict(dari=[0, 4, 17], ke=[0, 4, 15], lihat=[0, 2.5, 0]),
         props=[["ger", 5.5, -6, 0], ["panji", -5.2, -2.5]],
         aktor=[dict(id="romanos", tokoh="romanos", pos=[-1.6, 1.8], pose="duduk", ekspresi="sedih"),
                dict(id="alp", tokoh="alp", pos=[1.8, .6], ekspresi="normal"),
                dict(id="s1", tokoh="seljuk", pos=[4.6, -1.2], ekspresi="marah"),
                dict(id="s2", tokoh="seljuk", pos=[-4.6, -1.0], ekspresi="marah")],
         baris=[(N, "Tahukah kamu? Pernah ada kaisar Romawi yang tertangkap hidup-hidup di medan perang."),
                (N, "Dan yang lebih aneh lagi, musuhnya nggak membunuhnya. Dia malah dibebaskan."),
                (N, "Ini terjadi di Pertempuran Manzikert, tahun 1071.")]),
    # 2. Tawaran damai ditolak
    dict(waktu="siang", label="Tahun 1071",
         kamera=dict(dari=[0, 4, 17], ke=[0, 4, 15], lihat=[0, 2.5, 0]),
         props=[["panji", 4.8, -2.5]],
         aktor=[dict(id="romanos", tokoh="romanos", pos=[1.4, 1.2], ekspresi="senyum"),
                dict(id="b1", tokoh="bizantium", pos=[3.8, -.6]), dict(id="b2", tokoh="bizantium", pos=[5.8, -2.2]),
                dict(id="utusan", tokoh="seljuk", pos=[-2.4, 1.4], ekspresi="normal")],
         baris=[(N, "Tahun 1071. Kaisar Romanos dari Bizantium membawa pasukan raksasa ke timur, untuk mengusir bangsa Seljuk selamanya."),
                (N, "Sultan Seljuk, Alp Arslan, sebenarnya nggak mengincar perang ini. Dia sempat mengirim utusan untuk menawarkan damai."),
                (N, "Tawaran itu ditolak. Menurut kronik, Romanos bilang damai baru akan dibahas setelah dia merebut ibu kota Seljuk.")],
         aksi=[[("baris", 2), "romanos", "pose", "tunjuk"], [("baris", 2), "utusan", "ekspresi", "kaget"]]),
    # 3. Jumat pagi
    dict(waktu="siang", label="Manzikert, hari Jumat",
         kamera=dict(dari=[0, 4, 17], ke=[0, 4, 15], lihat=[0, 2.5, 0]),
         props=[["ger", -6, -6, 0]],
         aktor=[dict(id="alp", tokoh="alp", pos=[0, 1.6], ekspresi="tekad"),
                dict(id="s1", tokoh="seljuk", pos=[-3.0, .2], rupa=dict(busur=True)),
                dict(id="s2", tokoh="seljuk", pos=[3.0, .2], rupa=dict(busur=True)),
                dict(id="s3", tokoh="seljuk", pos=[5.4, -1.8])],
         baris=[(N, "Pertempuran pecah hari Jumat, 26 Agustus 1071. Alp Arslan disebut memakai pakaian serba putih, seperti kain kafan,"),
                (N, "dan berpesan supaya dikuburkan di tempat itu kalau dia gugur."),
                (N, "Pasukannya lebih sedikit. Jadi taktiknya sederhana: para pemanah berkuda terus mundur sambil memanah, memancing lawan makin jauh dari kemahnya.")],
         aksi=[[("baris", 1), "alp", "pose", "kepal"], [("baris", 2), "alp", "pose", "berdiri"],
               [("baris", 2), "s1", "pose", "panah"], [("baris", 2), "s2", "pose", "panah"]]),
    # 4. Pengkhianatan
    dict(waktu="senja", label="Menjelang malam",
         kamera=dict(dari=[0, 4, 17], ke=[0, 4, 15], lihat=[0, 2.5, 0], goyang=.008),
         aktor=[dict(id="romanos", tokoh="romanos", pos=[-2.2, 1.6], ekspresi="marah"),
                dict(id="b1", tokoh="bizantium", pos=[-4.6, -.2], ekspresi="takut"),
                dict(id="doukas", tokoh="doukas", pos=[2.6, .4], ekspresi="senyum", gerak=[[.45, 2.6, .4], [.8, 10.5, -.5]])],
         baris=[(N, "Menjelang malam, Romanos memerintahkan pasukannya berbalik ke kemah. Di situlah semuanya runtuh."),
                (N, "Jenderalnya sendiri, Andronikos Doukas, menyebar kabar bahwa kaisar sudah tewas, lalu pergi membawa pasukan cadangan."),
                (N, "Romanos bertarung sampai kudanya roboh dan tangannya terluka. Malam itu, dia tertangkap.")],
         aksi=[[("baris", 2), "romanos", "pose", "marah"], [("baris", 2, 2.6), "romanos", "pose", "sedih"],
               [("baris", 2, 2.6), "romanos", "ekspresi", "sedih"]]),
    # 5. Dialog pengampunan
    dict(waktu="malam", label="Tenda sang Sultan",
         kamera=dict(dari=[0, 4, 16], ke=[0, 4, 13.5], lihat=[0, 2.5, 0]),
         props=[["ger", 0, -7, 0], ["api", 0, 3.2]],
         aktor=[dict(id="alp", tokoh="alp", pos=[1.9, 1.2], ekspresi="normal"),
                dict(id="romanos", tokoh="romanos", pos=[-1.9, 1.4], pose="sedih", ekspresi="sedih")],
         baris=[(N, "Bagian paling terkenal terjadi setelahnya. Sang kaisar dibawa ke hadapan Alp Arslan."),
                (N, "Menurut kronik, sultan bertanya: apa yang akan Romanos lakukan kalau posisinya dibalik."),
                (N, "Romanos mengaku mungkin akan membunuhnya, atau mengaraknya keliling Konstantinopel."),
                (N, "Jawaban Alp Arslan: hukumannya lebih berat. Dia memaafkan Romanos, dan membebaskannya.")],
         aksi=[[("baris", 2), "romanos", "pose", "berdiri"], [("baris", 3), "alp", "pose", "angkat"],
               [("baris", 3, 1.5), "romanos", "ekspresi", "kaget"]]),
    # 6. Pulang — dan dikhianati lagi
    dict(waktu="siang", label="Delapan hari kemudian",
         kamera=dict(dari=[0, 4, 17], ke=[0, 4, 15], lihat=[0, 2.5, 0]),
         props=[["ger", -5.5, -6, 0]],
         aktor=[dict(id="alp", tokoh="alp", pos=[-2.4, 1.0], ekspresi="senyum", pose="lambai"),
                dict(id="romanos", tokoh="romanos", pos=[1.6, 1.2], ekspresi="normal", gerak=[[.3, 1.6, 1.2], [.55, 9.5, 1.2]]),
                dict(id="s1", tokoh="seljuk", pos=[4.2, -.6], gerak=[[.3, 4.2, -.6], [.55, 12, -.6]])],
         baris=[(N, "Selama delapan hari, Romanos diperlakukan sebagai tamu. Dia makan semeja dengan sultan, lalu dilepas pulang dengan pengawal dan hadiah."),
                (N, "Tapi di Konstantinopel, takhtanya sudah direbut. Orang-orangnya sendiri membutakan matanya, dan dia meninggal nggak lama kemudian.")]),
    # 7. FAKTA
    dict(waktu="studio", label="FAKTANYA…",
         kamera=dict(dari=[0, 4, 15], ke=[0, 4, 14], lihat=[0, 4, 0]),
         baris=[(N, "Catatan penting: percakapan soal pengampunan itu berasal dari kronik abad pertengahan, dan versinya berbeda-beda."),
                (N, "Yang pasti, kekalahan ini membuka pintu Anatolia bagi bangsa Turki."),
                (N, "Wilayah itulah yang sekarang kita kenal sebagai Turki.")],
         kartu=[[.03, "26 Agustus 1071 · Manzikert (kini Malazgirt, Turki)"],
                [.28, "Sultan Alp Arslan vs Kaisar Romanos IV Diogenes"],
                [.52, "Romanos dibebaskan, lalu digulingkan dan dibutakan (1072)"],
                [.76, "Dialog pengampunan: dari kronik, versinya beragam"]]),
    # 8. PENUTUP
    dict(waktu="senja", min_durasi=7.5, jeda_akhir=1.4,
         kamera=dict(dari=[0, 4, 16], ke=[0, 4, 14], lihat=[0, 2.5, 0]),
         aktor=[dict(id="romanos", tokoh="romanos", pos=[0, 1.4], pose="sedih", ekspresi="sedih")],
         baris=[(N, "Jadi, kaisar ini diampuni musuhnya, tapi dijatuhkan orang-orangnya sendiri."),
                (N, "Ikuti terus buat info sejarah lainnya.")],
         kartu_akhir=dict(mulai=.5, atas="NGOMONGIN SEJARAH", judul="INFO SEJARAH\nBERIKUTNYA",
                          bawah="Follow biar nggak ketinggalan!")),
]
