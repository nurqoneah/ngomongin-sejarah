"""Tema ASAL-USUL BENDA SEHARI-HARI — Plastik Gelembung (bubble wrap). (konten 072)

Fakta: 1957, Alfred Fielding & Marc Chavannes (New Jersey) merekatkan dua tirai kamar mandi plastik untuk membuat
wallpaper bertekstur — gagal laku; dicoba jadi pelapis rumah kaca — ternyata tidak efektif; 1960 mereka mendirikan Sealed Air;
terobosan: ditawarkan ke IBM untuk melindungi komputer 1401 saat dikirim (1960 atau 1961, sumber berbeda).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "drama"))
from pemeran import GEMINI  # noqa: E402

SERIAL = "Asal-Usul"
EPISODE = "PLASTIK GELEMBUNG"
NAMA_FILE = "asal-usul-plastik-gelembung"
GAYA = "komik"
SUARA = "adegan"
TEMPO = 1.0  # rekaman Charon sudah wajar temponya
TOKOH = {"narator": dict(GEMINI["narator"], gaya="seperti kreator video pendek yang santai, akrab, dan bikin penasaran; "
                         "jelas, mengalir, tempo agak cepat")}
PELAFALAN = {"1957": "seribu sembilan ratus lima puluh tujuh", "1960": "seribu sembilan ratus enam puluh",
             "wallpaper": "wolpeper", "IBM": "ai bi em"}
N = "narator"

ADEGAN = [
    dict(gambar="01.png", fade_masuk=False, teks_besar="INI AWALNYA\nWALLPAPER?!", teks_besar_durasi=3.0,
         baris=[(N, "Plastik gelembung itu awalnya bukan buat bungkus paket."),
                (N, "Iya, yang suka kamu pencet-pencet dari paket belanja online itu. Dia lahir sebagai produk gagal. Dua kali.")]),
    dict(gambar="02.png", label="Amerika, 1957",
         baris=[(N, "Tahun 1957, dua penemu di Amerika punya ide: wallpaper dinding yang bertekstur."),
                (N, "Mereka merekatkan dua lembar tirai kamar mandi dari plastik. Hasilnya, ada gelembung udara yang terjebak di tengahnya.")]),
    dict(gambar="03.png", label="Gagal pertama",
         baris=[(N, "Masalahnya, nggak ada yang mau menempel plastik bergelembung di dinding rumah. Wallpaper itu nggak laku.")]),
    dict(gambar="04.png", label="Gagal kedua",
         baris=[(N, "Mereka nggak menyerah. Plastik itu dicoba lagi sebagai pelapis rumah kaca, biar tanaman tetap hangat."),
                (N, "Gagal juga. Tapi justru dari sini, ceritanya berbalik.")]),
    dict(gambar="05.png", label="Akhirnya ketemu",
         baris=[(N, "Sekitar tahun 1960, perusahaan komputer IBM punya mesin baru. Mahal, gampang rusak, dan harus dikirim ke banyak pelanggan."),
                (N, "Pembuat plastik gelembung pun menawarkan ide: bungkus saja mesinnya pakai ini. Ringan, empuk, dan udara di dalamnya jadi bantalan. Kali ini, berhasil.")]),
    dict(gambar="06.png", label="Sekarang",
         baris=[(N, "Sejak itu, plastik yang gagal jadi wallpaper ini malah membungkus paket di seluruh dunia. Termasuk paket yang kamu tunggu-tunggu.")]),
    dict(gambar="06.png", redup=.78, label="FAKTANYA…", min_durasi=9,
         baris=[(N, "Jadi, kadang sebuah ide nggak salah. Cuma belum ketemu tempatnya.")],
         kartu=[[.03, "1957 · dibuat dari dua tirai kamar mandi plastik"],
                [.25, "Rencana awal: wallpaper bertekstur — gagal"],
                [.47, "Rencana kedua: pelapis rumah kaca — gagal"],
                [.69, "Awal 1960-an · dipakai melindungi kiriman komputer"]]),
    dict(gambar="01.png", arah="keluar", min_durasi=6.5, jeda_akhir=1.2,
         baris=[(N, "Benda apa lagi yang mau kamu tahu asal-usulnya? Tulis di kolom komentar.")],
         kartu_akhir=dict(mulai=.45, atas="ASAL-USUL", judul="BESOK:\nBENDA LAINNYA", bawah="Follow biar nggak ketinggalan!")),
]
for _a in ADEGAN:
    _a.setdefault("jeda_akhir", .7); _a.setdefault("waktu", "siang"); _a.setdefault("kamera", dict(dari=[0, 4, 16], ke=[0, 4, 15], lihat=[0, 2.5, 0]))
