// Peta potongan lembar tokoh -> bagian boneka. Nomor = file tools/komik/potongan/<lembar>/NN.png
// (lihat potongan/<lembar>/ikhtisar.jpg). Pecahan (0..1) relatif kotak potongan.
window.LEMBAR = {
  'temujin-anak': { kepala: { normal: 0, marah: 1, sedih: 2, takut: 2, sakit: 2 }, topi: { no: 3, ax: .36, ay: .3, y: .2, s: .95 },
    badan: 5, la: 4, lb: 10, kaki: [11, 12], busur: 8, skala: .8 },
  hoelun: { kepala: { normal: 0, marah: 3, sedih: 8, takut: 8 }, topi: { no: 1, ax: .5, ay: .93, y: .15, s: 1 },
    badan: 5, la: 4, lb: 9, kaki: null, panji: 2, cx: .355, lebar: 285 },
  yesugei: { kepala: { normal: 0, senyum: 2, sakit: 10, pejam: 10, marah: 14, kaget: 15, takut: 15, sedih: 3 }, topi: { no: 1, ax: .5, ay: .9, y: .27, s: 1 },
    badan: 7, la: 6, lb: 11, kaki: [12, 13], mangkuk: 5 },
  targutai: { kepala: { normal: 0, marah: 3, senyum: 10, kaget: 15, takut: 15, tekad: 14 }, topi: { no: 1, ax: .5, ay: .9, y: .27, s: 1 },
    badan: 6, la: 5, lb: 11, kaki: [12, 13], cambuk: 9 },
  begter: { kepala: { normal: 13, senyum: 0, marah: 1, kaget: 14, takut: 14, sakit: 14 }, topi: { no: 3, ax: .4, ay: .3, y: .3, s: .95 },
    badan: 6, la: 5, lb: 10, kaki: [11, 12], ikan: 4, skala: .9 },
  qasar: { kepala: { normal: 0, senyum: 0, marah: 14, sedih: 2, takut: 9, kaget: 15 }, topi: { no: 3, ax: .4, ay: .3, y: .22, s: .95 },
    badan: 5, la: 4, lb: 10, kaki: [12, 13], busur: 8, skala: .8 },
  borte: { kepala: { normal: 0, senyum: 2, takut: 3, sedih: 8, marah: 10, kaget: 11 }, topi: { no: 1, ax: .5, ay: .9, y: .12, s: 1 },
    badan: 5, la: 4, lb: 9, kaki: null, cx: .512, lebar: 285, skala: .75 },
};
// tokoh di episode.py -> lembar (+ filter warna untuk tokoh yang belum punya lembar sendiri)
window.PERAN = {
  temujin: ['temujin-anak'], hoelun: ['hoelun'], yesugei: ['yesugei'], targutai: ['targutai'], begter: ['begter'],
  qasar: ['qasar'], borte: ['borte'],
  belgutei: ['qasar', 'hue-rotate(150deg)'], adik: ['qasar', 'hue-rotate(220deg)'],
  charaqa: ['yesugei', 'grayscale(.75) brightness(1.12)'], dei: ['yesugei', 'hue-rotate(75deg) saturate(.8)'],
  munglig: ['yesugei', 'hue-rotate(140deg) saturate(.7)'],
  tatar: ['targutai', 'hue-rotate(210deg) saturate(1.6)'], tatar2: ['targutai', 'hue-rotate(250deg) saturate(1.5)'],
  pengikut: ['targutai', 'saturate(.3) brightness(.9)'],
  sorqan: ['yesugei', 'hue-rotate(40deg) saturate(.75) brightness(.95)'], penjaga: ['begter', 'hue-rotate(180deg) saturate(.7)'],
  chimbai: ['begter', 'hue-rotate(90deg)'],
  // SEMENTARA (kisah Manzikert): pinjam boneka Mongol sampai lembar alp-arslan / romanos / prajurit jadi
  alp: ['yesugei', 'saturate(.12) brightness(1.55)'], romanos: ['targutai', 'hue-rotate(280deg) saturate(2.2) brightness(1.15)'],
  doukas: ['targutai', 'saturate(.2)'], seljuk: ['yesugei', 'hue-rotate(170deg) saturate(.9)'], bizantium: ['targutai', 'hue-rotate(350deg) saturate(2.4) brightness(1.1)'],
};
