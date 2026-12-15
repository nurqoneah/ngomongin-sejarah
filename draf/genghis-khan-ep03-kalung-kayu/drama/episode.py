"""Serial Genghis Khan — Episode 3: Kalung Kayu. (DRAF — belum diunggah, belum dapat nomor konten)

Sumber utama: Secret History of the Mongols §79–87 (serbuan Tayichiud, sembilan hari di hutan, Temujin dipasangi
kalung kayu/cangue dan digilir dari kemah ke kemah, pesta di tepi Onon tanggal 16 bulan pertama musim panas,
penjaga muda yang lemah dipukul dengan kalung kayu, bersembunyi di sungai, ditolong Sorqan-shira dari suku Suldus
beserta anak-anaknya Chimbai dan Chila'un, disembunyikan di gerobak bulu domba). Dialog didramatisasi.
Gaya: komik boneka kertas (tools/komik/panggung.html). Suara: Gemini TTS (tools/drama/pemeran.py).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "drama"))
from pemeran import GEMINI  # noqa: E402

SERIAL = "Genghis Khan"
EPISODE = 3
NAMA_FILE = "genghis-khan-ep03"
GAYA = "komik"

TOKOH = {
    "narator": dict(),
    "maskot": dict(nama="Fakta Sejarah", warna="#2e7d32"),
    "temujin": dict(nama="Temujin", warna="#c0392b"),
    "hoelun": dict(nama="Hö'elün", warna="#16a085"),
    "targutai": dict(nama="Targutai", warna="#566573"),
    "sorqan": dict(nama="Sorqan Shira", warna="#b9770e"),
    "pengikut": dict(nama="Prajurit Tayichiud", warna="#2c3e50"),
    "penjaga": dict(nama="Penjaga"),
    "chimbai": dict(nama="Chimbai"),
    "qasar": dict(nama="Qasar"),
    "borte": dict(nama="Börte"),
}
for _k, _v in TOKOH.items():
    _v.update(GEMINI.get(_k, {}))

PELAFALAN = {"Hö'elün": "Hoelun", "Börte": "Burte", "Tayichiud": "Tayichiut", "Sorqan Shira": "Sorkan Syira",
             "Chilaun": "Cilaun", "Onon": "Onon"}
KALUNG = dict(kalung=True)

ADEGAN = [
    # 1. COLD OPEN — bersembunyi di sungai
    dict(waktu="malam", fade_masuk=False, teks_besar="BURONAN", teks_besar_durasi=3.0,
         kamera=dict(dari=[0, 4, 17], ke=[0, 4, 15], lihat=[0, 2.5, 0]),
         props=[["sungai", 0, 3.2]],
         kuda=[dict(id="k1", pos=[0, 0], rot=-90, warna="#3b2a20", gerak=[[0, 9, -5], [1, 2.5, -5]])],
         aktor=[dict(id="temujin", tokoh="temujin", pos=[-2.2, 2.2], pose="duduk", ekspresi="takut", rupa=KALUNG),
                dict(id="targutai", tokoh="targutai", naik="k1", ekspresi="marah")],
         baris=[("narator", "Malam itu, Temujin bersembunyi di sungai. Lehernya masih terjepit kalung kayu."),
                ("targutai", "Cari dia! Anak itu nggak mungkin lari jauh!", "marah")]),
    # 2. Serbuan Tayichiud
    dict(waktu="siang", label="Beberapa hari sebelumnya…",
         kamera=dict(dari=[0, 4, 18], ke=[0, 4, 16], lihat=[0, 2.5, 0]),
         props=[["ger", -5.5, -6, 0]],
         kuda=[dict(id="k1", pos=[0, 0], rot=-90, warna="#3b2a20", gerak=[[0, 10, -4], [.7, 4.2, -4]]),
               dict(id="k2", pos=[0, 0], rot=-90, warna="#5a3b22", gerak=[[0, 13, -7], [.8, 6.5, -7]])],
         aktor=[dict(id="targutai", tokoh="targutai", naik="k1", ekspresi="marah"),
                dict(id="p1", tokoh="pengikut", naik="k2", ekspresi="marah"),
                dict(id="hoelun", tokoh="hoelun", pos=[-1.6, 1.0], ekspresi="takut"),
                dict(id="temujin", tokoh="temujin", pos=[-3.6, 2.2], ekspresi="kaget", gerak=[[.55, -3.6, 2.2], [1, -9.5, 1.0]])],
         baris=[("narator", "Beberapa hari sebelumnya, Targutai dan pasukan Tayichiud datang menyerbu. Yang mereka cari cuma satu orang: Temujin."),
                ("hoelun", "Lari, Temujin! Lari ke hutan!", "marah")],
         aksi=[[("baris", 1), "hoelun", "pose", "tunjuk"]]),
    # 3. Tertangkap
    dict(waktu="senja", label="Sembilan hari kemudian",
         kamera=dict(dari=[0, 4, 17], ke=[0, 4, 14.5], lihat=[0, 2.5, 0]),
         aktor=[dict(id="temujin", tokoh="temujin", pos=[-.4, 2.0], pose="sedih", ekspresi="sedih"),
                dict(id="targutai", tokoh="targutai", pos=[2.6, .4], ekspresi="senyum"),
                dict(id="p1", tokoh="pengikut", pos=[-3.2, .2], ekspresi="marah"),
                dict(id="p2", tokoh="pengikut", pos=[5.0, -1.5], ekspresi="marah")],
         baris=[("narator", "Sembilan hari dia bersembunyi di hutan tanpa makanan. Begitu keluar, mereka sudah menunggu."),
                ("targutai", "Pasang kalung kayu di lehernya. Gilir dia dari tenda ke tenda.", "senyum")],
         aksi=[[("baris", 1), "targutai", "pose", "tunjuk"]]),
    # 4. Malam pesta — kabur
    dict(waktu="malam", label="Malam pesta",
         kamera=dict(dari=[0, 4, 17], ke=[0, 4, 15], lihat=[0, 2.5, 0], goyang=.01),
         props=[["api", 4.6, -3.5], ["ger", 6.5, -8, 0]],
         aktor=[dict(id="temujin", tokoh="temujin", pos=[-1.2, 1.8], ekspresi="tekad", rupa=KALUNG,
                     gerak=[[.72, -1.2, 1.8], [1, -10, 2.4]]),
                dict(id="penjaga", tokoh="penjaga", pos=[1.2, 1.6], ekspresi="normal")],
         baris=[("narator", "Suatu malam, suku Tayichiud berpesta di tepi Sungai Onon. Temujin cuma dijaga satu pemuda kurus."),
                ("narator", "Temujin menghantam kepala penjaganya dengan kalung kayu itu. Lalu lari.")],
         aksi=[[("baris", 1, .9), "temujin", "pose", "marah"], [("baris", 1, 1.3), "penjaga", "pose", "jatuh"],
               [("baris", 1, 1.3), "penjaga", "ekspresi", "kaget"], [("baris", 1, 1.6), "temujin", "pose", "berdiri"]]),
    # 5. Sorqan Shira menemukan dia
    dict(waktu="malam", label="Di tepi Sungai Onon",
         kamera=dict(dari=[0, 4, 16], ke=[0, 4, 14], lihat=[0, 2.5, 0]),
         props=[["sungai", 0, 3.4]],
         aktor=[dict(id="temujin", tokoh="temujin", pos=[-1.8, 2.4], pose="duduk", ekspresi="takut", rupa=KALUNG),
                dict(id="sorqan", tokoh="sorqan", pos=[1.8, .4], ekspresi="normal")],
         baris=[("sorqan", "Jadi kamu di sini. Tetap berbaring. Aku nggak akan bilang siapa-siapa.", "senyum"),
                ("narator", "Namanya Sorqan Shira. Dia bawahan suku Tayichiud, tapi diam-diam kasihan pada Temujin.")],
         aksi=[[("baris", 0, .4), "sorqan", "pose", "tunjuk"], [("baris", 1), "sorqan", "pose", "berdiri"],
               [("baris", 1), "temujin", "ekspresi", "normal"]]),
    # 6. Di tenda Sorqan Shira
    dict(waktu="malam", label="Tenda Sorqan Shira",
         kamera=dict(dari=[0, 4, 16], ke=[0, 4, 14], lihat=[0, 2.5, 0]),
         props=[["ger", -4.5, -6, 0], ["api", 0, 3.0], ["wol", 5.2, -1.5]],
         aktor=[dict(id="temujin", tokoh="temujin", pos=[-1.6, 1.4], ekspresi="sedih", rupa=KALUNG),
                dict(id="sorqan", tokoh="sorqan", pos=[1.4, .2], ekspresi="kaget"),
                dict(id="chimbai", tokoh="chimbai", pos=[3.4, 1.6], ekspresi="normal")],
         baris=[("temujin", "Tolong aku. Kalau aku kembali ke sana, aku mati.", "sedih"),
                ("narator", "Anak-anak Sorqan Shira melepas kalung kayu itu dan membakarnya. Temujin disembunyikan di gerobak penuh bulu domba.")],
         aksi=[[("baris", 1), "chimbai", "pose", "tunjuk"], [("baris", 1), "sorqan", "ekspresi", "normal"]]),
    # 7. Gerobak digeledah
    dict(waktu="siang", label="Keesokan harinya",
         kamera=dict(dari=[0, 4, 16], ke=[0, 4, 14], lihat=[0, 2.5, 0]),
         props=[["wol", -2.6, -.6], ["ger", 6, -7, 0]],
         aktor=[dict(id="p1", tokoh="pengikut", pos=[-.2, 1.4], ekspresi="marah", pose="tunjuk"),
                dict(id="sorqan", tokoh="sorqan", pos=[2.8, 1.0], ekspresi="normal")],
         baris=[("pengikut", "Bongkar gerobak itu!", "marah"),
                ("sorqan", "Di cuaca sepanas ini? Siapa yang tahan sembunyi di dalam bulu domba?", "senyum"),
                ("narator", "Para pencari pun pergi. Temujin selamat, karena kebaikan satu orang.")],
         aksi=[[("baris", 1), "sorqan", "pose", "angkat"], [("baris", 2), "sorqan", "pose", "berdiri"],
               [("baris", 2), "p1", "pose", "berdiri"]]),
    # 8. FAKTA
    dict(waktu="studio", label="FAKTANYA…",
         kamera=dict(dari=[0, 4, 15], ke=[0, 4, 14], lihat=[0, 4, 0]),
         baris=[("maskot", "Faktanya, kisah ini tercatat di Secret History of the Mongols."),
                ("maskot", "Anak Sorqan Shira, Chilaun, kelak jadi salah satu dari empat panglima andalan Genghis Khan.")],
         kartu=[[.04, "Temujin ditawan suku Tayichiud saat remaja"],
                [.28, "Dipasangi kalung kayu, digilir dari kemah ke kemah"],
                [.52, "Ditolong Sorqan Shira dari suku Suldus"],
                [.76, "Sumber: Secret History of the Mongols §79–87"]]),
    # 9. CLIFFHANGER
    dict(waktu="siang", label="Beberapa tahun kemudian…", min_durasi=8.5, jeda_akhir=1.6,
         kamera=dict(dari=[0, 4, 16], ke=[0, 4, 14], lihat=[0, 2.5, 0]),
         props=[["ger", 4.5, -6, 0]],
         aktor=[dict(id="temujin", tokoh="temujin", pos=[-1.4, 1.2], ekspresi="normal"),
                dict(id="borte", tokoh="borte", pos=[1.4, 1.2], ekspresi="senyum")],
         baris=[("narator", "Beberapa tahun kemudian, Temujin menjemput tunangannya, Börte. Tapi kebahagiaan itu nggak bertahan lama."),
                ("narator", "Episode empat, segera tayang. Ikuti terus biar nggak ketinggalan!")],
         aksi=[[("baris", 0, 3.5), "borte", "ekspresi", "takut"], [("baris", 0, 3.5), "temujin", "ekspresi", "marah"]],
         kartu_akhir=dict(mulai=.55, atas="BERSAMBUNG…", judul="EPISODE 4:\nPENGANTIN YANG DICULIK",
                          bawah="Follow biar nggak ketinggalan!")),
]
