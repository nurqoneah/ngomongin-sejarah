"""Daftar suara Gemini TTS per tokoh untuk serial drama (dipakai episode.py: TOKOH[x].update(GEMINI[x])).

Narator = Charon dipilih pemilik (15 Des 2026). Sisanya dipilih dari deskripsi watak suara Google
(belum didengar pemilik satu per satu) — ganti di sini kalau ada yang kurang cocok.
"""

def _g(suara, gaya):
    return dict(mesin="gemini", suara=suara, gaya=gaya)


GEMINI = {
    "narator": _g("Charon", "seperti narator film dokumenter yang dramatis dan misterius, tempo sedang"),
    "maskot": _g("Puck", "dengan gaya santai, ceria, dan antusias seperti kreator konten edukasi"),
    "temujin": _g("Leda", "sebagai anak laki-laki yang pemberani dan keras kepala"),
    "hoelun": _g("Kore", "sebagai seorang ibu yang tegar dan berwibawa"),
    "yesugei": _g("Gacrux", "sebagai kepala suku yang gagah dan hangat kepada anaknya"),
    "targutai": _g("Algenib", "sebagai laki-laki dewasa yang dingin, kejam, dan merendahkan"),
    "charaqa": _g("Rasalgethi", "sebagai kakek tua yang setia, suara serak dan pelan"),
    "dei": _g("Sadaltager", "sebagai tetua yang bijak dan ramah"),
    "tatar": _g("Alnilam", "sebagai laki-laki yang pura-pura ramah padahal licik"),
    "tatar2": _g("Orus", "berbisik penuh dendam"),
    "begter": _g("Fenrir", "sebagai remaja laki-laki yang sombong dan suka memerintah"),
    "belgutei": _g("Iapetus", "sebagai remaja laki-laki yang ikut-ikutan kakaknya"),
    "qasar": _g("Achird", "sebagai anak laki-laki yang berani dan cepat marah"),
    "sorqan": _g("Sadaltager", "sebagai laki-laki paruh baya yang baik hati, berbicara pelan dan hati-hati"),
    "pengikut": _g("Orus", "sebagai prajurit yang kasar dan tidak sabar"),
}
