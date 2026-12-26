# Panduan seri "Asal-Usul" (tema harian sejak 27 Des 2026)

Tema: **asal-usul benda sehari-hari** — sejarah di balik barang yang dipakai semua orang (mi instan, uang kertas,
teh celup, kaleng, resleting, sikat gigi, es batu, payung, sandal jepit, helm, sabun, korek api, kancing, …).
Tidak bergantung tren. Format **info**, bukan drama: satu narator, tanpa dialog, tanpa balon kata.

Yang diganti dari format lama (permintaan pemilik kanal): **suara** (sekarang Gemini TTS "Charon", bukan edge-tts)
dan **tampilan** (sekarang ilustrasi kertas potong satu gambar per adegan, bukan peta/kartu).

## Struktur folder

```
draf/<slug>/                 stok yang belum tayang (shorts/ di sini tidak ikut git)
konten/NNN-<slug>/           yang tayang
    drama/episode.py         naskah + pengaturan (lihat contoh di bawah)
    gambar/01.png … 06.png   ilustrasi 3:4 (896×1200), satu per adegan
    shorts/<NAMA_FILE>.mp4   hasil render (harus tepat SATU .mp4 di folder ini)
    naskah.md, caption.md
```

Contoh lengkap yang bisa ditiru: `draf/mi-instan/`, `draf/uang-kertas/`, `draf/teh-celup/` (atau yang sudah pindah
ke `konten/`).

## Naskah (`drama/episode.py`)

- `SERIAL = "Asal-Usul"`, `EPISODE = "NAMA BENDA"` (huruf besar), `GAYA = "komik"`, `SUARA = "adegan"`,
  narator `GEMINI["narator"]` dengan `gaya` seperti contoh.
- 8 adegan: 1 hook → 4–5 adegan cerita → 1 adegan "FAKTANYA…" (`redup=.78` + 4 `kartu`) → 1 penutup
  (`gambar="01.png", arah="keluar"`, `kartu_akhir`).
- **140–200 kata total** (≈ 80–115 detik). Lebih dari 200 kata = terlalu panjang.
- Hook: kalimat pertama ≤ 12 kata, langsung menyebut bendanya dan satu hal yang mengejutkan. `teks_besar`
  ≤ 4 kata, dua baris. Jawaban hook baru dibayar di adegan 4–6.
- Bahasa ngobrol ("kamu", "nggak", "banget"), kalimat pendek. Tanpa dialog.
- Angka tahun ditulis angka di naskah, lalu ejaannya dimasukkan ke `PELAFALAN`
  (`"1958": "seribu sembilan ratus lima puluh delapan"`). Nama asing juga (`"Appert": "Aper"`).
- Setiap angka/tahun/nama harus punya sumber. Kalau kisahnya berupa legenda populer, bilang
  "menurut kisah yang paling terkenal". Catat faktanya di docstring atas file.
- Jangan menyebut merek dagang yang masih dijual sebagai promosi; nama penemu dan tahun boleh.
- Nabi Muhammad dan para Sahabat tidak pernah digambarkan.

## Suara

Gemini TTS gratis: **10 permintaan per hari per model**, reset sekitar pukul 15.00 WIB. `buat_drama.py`
menggabungkan beberapa adegan dalam satu permintaan (±2 permintaan per video) dan memotongnya di jeda terpanjang;
jeda hening dipangkas dan tempo dinaikkan 1,22× (`TEMPO` di episode.py bisa mengubahnya).
Kalau kuota habis (HTTP 429 harian), **jangan** ganti ke suara edge-tts — tunda render sampai kuota kembali.

## Gambar (Gemini web lewat browser bawaan)

API gambar Gemini butuh billing, jadi gambar dibuat di `https://gemini.google.com/app` (akun kanal sudah login di
browser bawaan). Kalau muncul halaman login/persetujuan: berhenti, jangan klik apa pun, laporkan.

1. Jalankan penerima di latar: `python tools/komik/terima_gambar.py` (port 8794, menyimpan ke `tools/komik/lembar/`).
2. Buka chat baru, ketik prompt pertama **lengkap dengan gayanya**:

   > Generate an image, portrait 3:4. Paper cut-out collage illustration: layered coloured paper with slightly
   > rough hand-cut edges, subtle paper texture and soft drop shadows between the layers, warm vintage palette,
   > detailed cartoon storybook look, our own original design, no real person's likeness. No text, no letters,
   > no numbers, no logos anywhere. Scene: …

   Gambar berikutnya di chat yang sama: "Generate another image in exactly the same paper cut-out collage style,
   portrait 3:4, no text, no letters, no numbers, no logos. Scene: …".
   Adegan ditulis konkret: tempat + zaman, siapa, sedang apa, ekspresi, 2–3 benda latar. Satu ide per gambar.
3. Tunggu ±40 detik, **muat ulang halaman chat**, tunggu 10 detik, lalu pastikan jumlah gambar besar di halaman
   sama dengan nomor gambar yang ditunggu (kalau tidak, jangan simpan — bisa tersimpan gambar lama). Simpan:

   ```js
   const ims=[...document.querySelectorAll('img')].filter(i=>i.naturalWidth>300&&i.complete);
   const im=ims.pop(), c=document.createElement('canvas');
   c.width=im.naturalWidth; c.height=im.naturalHeight; c.getContext('2d').drawImage(im,0,0);
   let d=c.toDataURL('image/png'); if(d.length>1900000) d=c.toDataURL('image/jpeg',0.93);
   location.href='http://127.0.0.1:8794/terima.html#NAMA.png|'+d;
   ```

   Halaman penerima menampilkan `TERSIMPAN NAMA.png`. Tombol unduh Gemini, fetch, dan form POST tidak bisa dipakai.
4. Pindahkan ke `gambar/01.png…`, buat lembar kontak dengan Pillow dan **lihat**: semua gambar harus berbeda,
   cocok dengan adegannya, dan tanpa tulisan. Gambar yang salah dibuat ulang.
5. Kalau Gemini menjawab "limit" → berhenti, lanjutkan hari berikutnya.

## Render

```
python tools/buat_drama.py <folder> --pratinjau 0.5 20 50 80     # juga merekam suara; cek "Durasi total"
python tools/buat_drama.py <folder>                              # 10–25 menit, jalankan di latar
```

Setelah render: pastikan video bisa didekode sampai akhir, durasi 75–130 detik, dan hanya ada satu `.mp4`
di `shorts/` (hapus `*.tmp.mp4` kalau tersisa).
