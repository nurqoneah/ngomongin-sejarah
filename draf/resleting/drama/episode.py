"""Tema ASAL-USUL BENDA SEHARI-HARI — Resleting. (DRAF — belum diunggah)

Fakta: Whitcomb Judson (Chicago) memamerkan "clasp locker" untuk sepatu di Pameran Dunia Chicago 1893 — sering
macet/terbuka sendiri, hampir tidak laku; Gideon Sundback menyempurnakannya ±1913 (gigi logam saling mengunci,
paten 1917); mula-mula dipakai di sepatu bot karet dan kantong tembakau; nama "zipper" dipopulerkan B.F. Goodrich
(1923) untuk sepatu botnya; baru masuk pakaian secara luas pada 1930-an (baju anak, celana pria).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "drama"))
from pemeran import GEMINI  # noqa: E402

SERIAL = "Asal-Usul"
EPISODE = "RESLETING"
NAMA_FILE = "asal-usul-resleting"
GAYA = "komik"
SUARA = "adegan"
TOKOH = {"narator": dict(GEMINI["narator"], gaya="seperti kreator video pendek yang santai, akrab, dan bikin penasaran; "
                         "jelas, mengalir, tempo agak cepat")}
PELAFALAN = {"1893": "seribu delapan ratus sembilan puluh tiga", "1913": "seribu sembilan ratus tiga belas",
             "1930-an": "seribu sembilan ratus tiga puluhan", "Chicago": "Syikago", "zipper": "ziper"}
N = "narator"

ADEGAN = [
    dict(gambar="01.png", fade_masuk=False, teks_besar="DULU SERING\nJEBOL SENDIRI", teks_besar_durasi=3.0,
         baris=[(N, "Resleting di celana dan tasmu itu, dulu barang yang nggak dipercaya orang."),
                (N, "Butuh hampir empat puluh tahun sampai dia boleh menempel di pakaian.")]),
    dict(gambar="02.png", label="Chicago, 1893",
         baris=[(N, "Tahun 1893, di Chicago, seorang penemu kesal dengan sepatu bot zaman itu. Kancingnya banyak banget, dan harus dikaitkan satu per satu."),
                (N, "Dia lalu merancang pengait yang bisa ditutup dengan sekali geser.")]),
    dict(gambar="03.png", label="Nggak laku",
         baris=[(N, "Alat itu dipamerkan di pameran dunia. Hasilnya? Hampir nggak ada yang beli."),
                (N, "Soalnya sering macet. Lebih parah lagi, suka terbuka sendiri.")]),
    dict(gambar="04.png", label="1913 · dirombak total",
         baris=[(N, "Dua puluh tahun kemudian, seorang insinyur merombaknya. Pengait besar diganti deretan gigi logam kecil yang saling mengunci."),
                (N, "Bentuknya hampir sama dengan resleting yang kamu pakai sekarang.")]),
    dict(gambar="05.png", label="Bukan buat baju",
         baris=[(N, "Tapi orang masih ragu. Resleting cuma dipakai di sepatu bot karet dan kantong tembakau."),
                (N, "Nama zipper pun lahir dari sepatu bot itu, meniru bunyinya waktu ditarik.")]),
    dict(gambar="06.png", label="1930-an",
         baris=[(N, "Baru tahun 1930-an resleting masuk ke pakaian. Awalnya baju anak-anak, supaya mereka bisa berpakaian sendiri.")]),
    dict(gambar="06.png", redup=.78, label="FAKTANYA…",
         baris=[(N, "Jadi benda yang sekarang kamu tarik tanpa mikir, dulu harus membuktikan diri puluhan tahun.")],
         kartu=[[.03, "1893 · pengait geser untuk sepatu, dipamerkan di Chicago"],
                [.25, "Sering macet dan terbuka sendiri — tidak laku"],
                [.47, "±1913 · gigi logam saling mengunci (Gideon Sundback)"],
                [.69, "1930-an · baru dipakai luas di pakaian"]]),
    dict(gambar="01.png", arah="keluar", min_durasi=6.5, jeda_akhir=1.2,
         baris=[(N, "Benda apa lagi yang mau kamu tahu asal-usulnya? Tulis di kolom komentar.")],
         kartu_akhir=dict(mulai=.45, atas="ASAL-USUL", judul="BESOK:\nBENDA LAINNYA", bawah="Follow biar nggak ketinggalan!")),
]
for _a in ADEGAN:
    _a.setdefault("waktu", "siang"); _a.setdefault("kamera", dict(dari=[0, 4, 16], ke=[0, 4, 15], lihat=[0, 2.5, 0]))
