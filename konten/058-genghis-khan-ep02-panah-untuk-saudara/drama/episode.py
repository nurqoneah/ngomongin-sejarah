"""Serial Genghis Khan — Episode 2: Panah untuk Saudara.

Sumber: Secret History of the Mongols §76–79; Wikipedia (Genghis Khan, Behter, Belgutei, Hö'elün).
Inti: Begter (Behter) & Belgutei, kakak tiri Temujin, merampas hasil buruan (burung lark, lalu ikan).
Hö'elün menegur ("tak punya teman selain bayangan sendiri"). Temujin & Qasar memanah Begter
(Temujin dari depan, Qasar dari belakang); Begter minta Belgutei jangan dibunuh. Hö'elün murka.
Belgutei kelak jadi pengikut setia. Setelahnya Tayichiud (Targutai) datang menangkap Temujin.
Dialog didramatisasi.
"""

SERIAL = "Genghis Khan"
EPISODE = 2
NAMA_FILE = "genghis-khan-ep02"

MONGOL = "#2b1d14"
TOKOH = {
    "narator": dict(suara="id-ID-ArdiNeural", laju="+14%", nada="-4Hz"),
    "maskot": dict(nama="Fakta Sejarah", warna="#2e7d32", suara="id-ID-ArdiNeural", laju="+16%", nada="-2Hz",
                   rupa=dict(kulit="#e9b88f", baju="#4f8a3c", aksen="#7a4a2a", topi="safari", rambut="#3b2a20", tas=True, skala=.95)),
    "temujin": dict(nama="Temujin", warna="#c0392b", suara="en-US-AvaMultilingualNeural", laju="+4%", nada="+4Hz",
                    rupa=dict(baju="#3f6fa0", aksen="#c9a13b", topi="ikat", warnaTopi="#a3262a", rambut=MONGOL, kepang=True, skala=.86)),
    "qasar": dict(nama="Qasar", warna="#d35400", suara="en-AU-WilliamMultilingualNeural", laju="+8%", nada="+8Hz",
                  rupa=dict(baju="#5a7a3a", aksen="#c9a13b", topi="ikat", warnaTopi="#3a4a6b", rambut=MONGOL, kepang=True, skala=.8)),
    "hoelun": dict(nama="Hö'elün", warna="#16a085", suara="id-ID-GadisNeural", laju="+6%", nada="-2Hz",
                   rupa=dict(baju="#2f5f4f", aksen="#d9b44a", topi="putri", warnaTopi="#7a2a4a", rambut=MONGOL, kepang=True)),
    "begter": dict(nama="Begter", warna="#7d3c98", suara="en-US-BrianMultilingualNeural", laju="+6%", nada="+4Hz",
                   rupa=dict(baju="#5a4a2a", aksen="#2b2b2b", topi="ikat", warnaTopi="#2b2b2b", rambut=MONGOL, skala=.9)),
    "belgutei": dict(nama="Belgutei", warna="#8e44ad", suara="en-US-AndrewMultilingualNeural", laju="+8%", nada="+10Hz",
                     rupa=dict(baju="#6a5a3a", aksen="#2b2b2b", topi="ikat", warnaTopi="#5a2c2c", rambut=MONGOL, skala=.82)),
    "targutai": dict(nama="Targutai", warna="#566573", suara="en-US-BrianMultilingualNeural", laju="+0%", nada="-10Hz",
                     rupa=dict(baju="#3b3b3b", aksen="#8a2a2a", topi="bulu", warnaTopi="#2b2b2b", rambut="#111", kumis=True)),
    "pengikut": dict(rupa=dict(baju="#4a4a4a", aksen="#6b2f2f", topi="bulu", warnaTopi="#3b3b3b", rambut="#111", kumis=True)),
}

PELAFALAN = {"Hö'elün": "Hoelun", "Yesügei": "Yesugei", "Qasar": "Kasar", "Belgutei": "Belgutey",
             "Tayichiud": "Tayichiut", "Begter": "Bekter"}

BUSUR = dict(busur=True)

ADEGAN = [
    # 1. COLD OPEN — dua busur
    dict(waktu="senja", fade_masuk=False, teks_besar="PANAH UNTUK\nSAUDARA", teks_besar_durasi=3.2, jeda_awal=.35,
         kamera=dict(dari=[10, 3.6, 9], ke=[8, 3.4, 7], lihat=[-1.5, 2.6, -3.5], fov=40),
         props=[["sungai", -14, 8]],
         kuda=[dict(id="k1", pos=[6, -12], rot=80, warna="#c9a06a"), dict(id="k2", pos=[9, -13], rot=100, warna="#7a4a2a")],
         aktor=[dict(id="temujin", tokoh="temujin", pos=[-.2, 1.6], rot=200, pose="panah", ekspresi="marah", rupa=BUSUR),
                dict(id="qasar", tokoh="qasar", pos=[2.2, 3.6], rot=200, ekspresi="tekad", rupa=BUSUR),
                dict(id="begter", tokoh="begter", pos=[-3, -8], rot=20, pose="duduk", ekspresi="normal")],
         baris=[("narator", "Dua anak lelaki membawa busur. Sasarannya... kakak tiri mereka sendiri."),
                ("temujin", "Hari ini, semuanya berakhir.", "marah")],
         aksi=[[("baris", 1), "qasar", "pose", "panah"]]),
    # 2. Ikan yang dirampas
    dict(waktu="siang", label="Beberapa hari sebelumnya…",
         kamera=dict(dari=[0, 4.8, 20], ke=[.4, 4.2, 16], lihat=[0, 2.6, 0], fov=40),
         props=[["sungai", -4.5, 6], ["ikan", 2.2, 2.6, 1.6, 0]],
         aktor=[dict(id="temujin", tokoh="temujin", pos=[-1.4, 1.6], rot=35, ekspresi="kaget"),
                dict(id="qasar", tokoh="qasar", pos=[-3.2, 1.0], rot=40, ekspresi="marah"),
                dict(id="begter", tokoh="begter", pos=[1.6, 1.4], rot=-35, pose="minum", ekspresi="marah"),
                dict(id="belgutei", tokoh="belgutei", pos=[3.4, .6], rot=-40, ekspresi="senyum")],
         baris=[("narator", "Begter dan Belgutei adalah kakak tiri Temujin, anak istri lain Yesügei."),
                ("begter", "Ikan ini punyaku. Aku yang tertua di sini!", "marah"),
                ("qasar", "Kemarin burung buruan kita, sekarang ikan kita!", "marah"),
                ("narator", "Sejak ayah mereka meninggal, Begter mulai bertingkah seperti pemimpin keluarga.")],
         aksi=[[("baris", 2), "qasar", "pose", "tunjuk"], [("baris", 3), "temujin", "ekspresi", "marah"],
               [("baris", 3), "temujin", "pose", "kepal"]]),
    # 3. Teguran Hö'elün
    dict(waktu="senja", label="Di rumah",
         kamera=dict(dari=[0, 4.6, 19], ke=[.3, 4.0, 15.5], lihat=[0, 2.6, 0], fov=40),
         props=[["ger", 0, -7, 0], ["api", 3.8, -1.2]],
         aktor=[dict(id="hoelun", tokoh="hoelun", pos=[0, -.4], rot=0, ekspresi="marah"),
                dict(id="temujin", tokoh="temujin", pos=[-1.8, 2.0], rot=160, ekspresi="marah"),
                dict(id="qasar", tokoh="qasar", pos=[1.6, 2.2], rot=200, ekspresi="marah")],
         baris=[("temujin", "Ibu, mereka merampas hasil buruan kita lagi!", "marah"),
                ("hoelun", "Cukup! Kita nggak punya teman selain bayangan kita sendiri.", "marah"),
                ("hoelun", "Bagaimana kita bisa membalas Tayichiud, kalau kalian saling bertengkar?", "sedih"),
                ("narator", "Tapi Temujin dan Qasar nggak mau mendengar.")],
         aksi=[[("baris", 1), "hoelun", "pose", "tunjuk"], [("baris", 2), "hoelun", "pose", "berdiri"],
               [("baris", 3), "temujin", "ekspresi", "tekad"], [("baris", 3), "qasar", "ekspresi", "tekad"]]),
    # 4. Di bukit
    dict(waktu="senja", label="Di atas bukit",
         kamera=dict(dari=[5, 4.2, 15], ke=[3.5, 3.6, 12], lihat=[0, 2.4, 0], fov=40, goyang=.01),
         kuda=[dict(id="k1", pos=[-7, -8], rot=60, warna="#c9a06a"), dict(id="k2", pos=[-10, -10], rot=120, warna="#7a4a2a")],
         aktor=[dict(id="begter", tokoh="begter", pos=[0, -1.5], rot=0, pose="duduk", ekspresi="kaget"),
                dict(id="temujin", tokoh="temujin", pos=[-1.5, 3.6], rot=170, pose="panah", ekspresi="marah", rupa=BUSUR),
                dict(id="qasar", tokoh="qasar", pos=[1.8, -4.6], rot=-10, pose="panah", ekspresi="tekad", rupa=BUSUR)],
         baris=[("begter", "Kalian mau membunuhku? Baik.", "takut"),
                ("begter", "Tapi jangan sakiti Belgutei. Dia nggak bersalah.", "sedih"),
                ("narator", "Temujin dari depan. Qasar dari belakang."),
                ("narator", "Hari itu, Begter tewas di tangan adik-adiknya sendiri.")],
         aksi=[[("baris", 1), "begter", "ekspresi", "sedih"], [("baris", 3, .6), "begter", "pose", "jatuh"],
               [("baris", 3, .6), "begter", "ekspresi", "pejam"], [("baris", 3, .6), "temujin", "pose", "berdiri"],
               [("baris", 3, .6), "temujin", "ekspresi", "sedih"]]),
    # 5. Murka sang ibu
    dict(waktu="malam", label="Malam itu",
         kamera=dict(dari=[0, 4.4, 17], ke=[0, 3.9, 13.5], lihat=[0, 2.6, 0], fov=40),
         props=[["api", 0, 1.2], ["ger", -1, -8, 0]],
         aktor=[dict(id="hoelun", tokoh="hoelun", pos=[0, -1.6], rot=0, pose="marah", ekspresi="marah"),
                dict(id="temujin", tokoh="temujin", pos=[-2.6, 1.2], rot=50, pose="sedih", ekspresi="sedih"),
                dict(id="qasar", tokoh="qasar", pos=[2.6, 1.4], rot=-50, pose="sedih", ekspresi="sedih")],
         baris=[("hoelun", "Perusak! Kalian seperti serigala yang menerkam bayangannya sendiri!", "marah"),
                ("narator", "Hö'elün marah besar. Tapi Belgutei dibiarkan hidup."),
                ("narator", "Dan kelak, dia justru jadi salah satu orang paling setia kepada Temujin.")],
         aksi=[[("baris", 1), "hoelun", "pose", "sedih"], [("baris", 1), "hoelun", "ekspresi", "sedih"]]),
    # 6. FAKTA
    dict(waktu="studio", label="FAKTANYA…",
         kamera=dict(dari=[0, 4.6, 15], ke=[0, 4.5, 14], lihat=[0, 4.7, 0], fov=40),
         aktor=[dict(id="maskot", tokoh="maskot", pos=[0, 0], rot=0, ekspresi="senyum", pose="lambai")],
         baris=[("maskot", "Faktanya, kisah ini juga tercatat di Secret History of the Mongols."),
                ("maskot", "Temujin dan Qasar membunuh kakak tiri mereka, Begter, karena rebutan hasil buruan."),
                ("maskot", "Belgutei, adik Begter, kelak jadi salah satu pendukung setia Genghis Khan.")],
         kartu=[[.04, "Begter (Behter): kakak tiri Temujin"],
                [.3, "Dibunuh Temujin & Qasar karena rebutan hasil buruan"],
                [.62, "Belgutei kelak jadi pendukung setia Temujin"],
                [.8, "Sumber: Secret History of the Mongols"]],
         aksi=[[("baris", 0, 1.2), "maskot", "pose", "berdiri"], [("baris", 1), "maskot", "pose", "tunjuk"],
               [("baris", 2), "maskot", "pose", "berdiri"]]),
    # 7. CLIFFHANGER
    dict(waktu="malam", label="Sementara itu…", min_durasi=8.5, jeda_akhir=1.6,
         kamera=dict(dari=[0, 4.2, 17], ke=[0, 4, 13], lihat=[0, 3.4, 0], fov=40, goyang=.015),
         props=[["api", 4.5, 1.5]],
         kuda=[dict(id="k1", pos=[0, 0], rot=0, warna="#3b2a20", gerak=[[0, 0, -14], [1, 0, -1.5]]),
               dict(id="k2", pos=[0, 0], rot=0, warna="#5a3b22", gerak=[[0, -3.5, -17], [1, -3.5, -4.5]]),
               dict(id="k3", pos=[0, 0], rot=0, warna="#7a4a2a", gerak=[[0, 3.5, -17], [1, 3.5, -4.5]])],
         aktor=[dict(id="targutai", tokoh="targutai", naik="k1", ekspresi="marah"),
                dict(id="p1", tokoh="pengikut", naik="k2", ekspresi="marah"),
                dict(id="p2", tokoh="pengikut", naik="k3", ekspresi="marah")],
         baris=[("targutai", "Anak Yesügei sudah tumbuh besar. Tangkap dia, sebelum dia jadi ancaman!", "marah"),
                ("narator", "Episode tiga, segera tayang. Ikuti terus biar nggak ketinggalan!")],
         kartu_akhir=dict(mulai=.55, atas="BERSAMBUNG…", judul="EPISODE 3:\nKALUNG KAYU",
                          bawah="Follow biar nggak ketinggalan!")),
]
