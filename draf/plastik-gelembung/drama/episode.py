"""Tema ASAL-USUL BENDA SEHARI-HARI — Plastik Gelembung (bubble wrap). (DRAF — belum diunggah)

Fakta: 1957, Alfred Fielding & Marc Chavannes (New Jersey) merekatkan dua tirai kamar mandi plastik untuk membuat
wallpaper bertekstur — gagal laku; dicoba jadi pelapis rumah kaca — gagal juga; 1960 mereka mendirikan Sealed Air;
terobosan: dipakai melindungi komputer IBM 1401 saat dikirim (awal 1960-an).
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
TOKOH = {"narator": dict(GEMINI["narator"], gaya="seperti kreator video pendek yang santai, akrab, dan bikin penasaran; "
                         "jelas, mengalir, tempo agak cepat")}
PELAFALAN = {"1957": "seribu sembilan ratus lima puluh tujuh", "1960": "seribu sembilan ratus enam puluh",
             "wallpaper": "wolpeper", "IBM": "ai bi em"}
N = "narator"

ADEGAN = [
    dict(gambar="01.png", fade_masuk=False, teks_besar="INI AWALNYA\nWALLPAPER?!", teks_besar_durasi=3.0,
         baris=[(N, "Plastik gelembung yang suka kamu pencet-pencet dari paket belanja online itu, awalnya bukan buat bungkus paket."),
                (N, "Dia lahir sebagai produk gagal. Dua kali.")]),
    dict(gambar="02.png", label="Amerika, 1957",
         baris=[(N, "Tahun 1957, dua penemu di Amerika punya ide: wallpaper dinding yang bertekstur."),
                (N, "Mereka merekatkan dua lembar tirai kamar mandi dari plastik. Hasilnya, ada gelembung udara yang terjebak di tengahnya.")]),
    dict(gambar="03.png", label="Gagal pertama",
         baris=[(N, "Masalahnya, nggak ada yang mau menempel plastik bergelembung di dinding rumah. Wallpaper itu nggak laku.")]),
    dict(gambar="04.png", label="Gagal kedua",
         baris=[(N, "Mereka nggak menyerah. Plastik itu dijual lagi sebagai pelapis rumah kaca, biar tanaman tetap hangat."),
                (N, "Gagal juga.")]),
    dict(gambar="05.png", label="Akhirnya ketemu",
         baris=[(N, "Sampai suatu hari, sebuah perusahaan komputer butuh cara mengirim mesin barunya yang mahal dan gampang rusak."),
                (N, "Plastik gelembung ternyata pelindung yang sempurna. Ringan, empuk, dan murah.")]),
    dict(gambar="06.png", label="Sekarang",
         baris=[(N, "Sejak itu, plastik yang gagal jadi wallpaper ini malah membungkus paket di seluruh dunia. Termasuk paket yang kamu tunggu-tunggu.")]),
    dict(gambar="06.png", redup=.78, label="FAKTANYA…",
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
    _a.setdefault("waktu", "siang"); _a.setdefault("kamera", dict(dari=[0, 4, 16], ke=[0, 4, 15], lihat=[0, 2.5, 0]))
