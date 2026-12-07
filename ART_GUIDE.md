# Panduan Art GEPREK!

Disusun dari semua referensi desain yang ada di proyek (7 Desember 2026). Tahap
polish visual mengacu ke dokumen ini. Kalau suatu elemen tidak punya referensi,
ikuti elemen terdekat di tabel bawah.

## Sumber referensi

| Berkas | Isi | Dipakai untuk |
|---|---|---|
| `ArtSource/Aset/CustomerTiers/Miskin.png` | Mockup dapur + ruang makan, kondisi lusuh | Warung (Arc 1) |
| `ArtSource/Aset/CustomerTiers/Menengah.png` | Mockup yang sama, lebih rapi, kayu hangat | Ruko (Arc 2) |
| `ArtSource/Aset/CustomerTiers/Kaya.png` | Mockup yang sama, marmer hitam-krem + emas | Restoran (Arc 3) |
| `ArtSource/Aset/CustomerTiers/Aset Miskin.png` | Lembar tile: lantai semen, dinding plester-hijau-keramik, meja, lampu, ventilasi, pagar, pot | Kepingan Warung |
| `ArtSource/Aset/CustomerTiers/Aset Menengah.png` | Lembar tile versi menengah | Kepingan Ruko |
| `ArtSource/Aset/CustomerTiers/Aset Kaya.png` | Lembar tile marmer krem/hitam, lis emas, lampu kaca | Kepingan Restoran |
| `ArtSource/Aset/Referensi/Referensi Dapur 1.png` | 24 perabot: meja, kursi plastik, tanaman, lampu, kipas, papan kapur, rak bumbu, tenda, keset cabai | Dekorasi |
| `ArtSource/Aset/Referensi/Referensi Dapur 2.png` | 24 peralatan dan makanan: penggorengan, rice cooker, wadah sambal, cobek, etalase, piring geprek, kotak, minuman | Stasiun dan ikon menu |
| `Assets/_Project/Art/Sprites/Character 1.png`, `Character 2.png` | Sheet karakter 8 arah per baris | Pemain, pelanggan, keluarga, staf |
| `ArtSource/Aset/WarungPhase2/*` | Balon pesanan, wajah mood, bingkai kesabaran, papan menu | UI dunia |

## Aset yang dipakai di game

| Elemen | Sumber |
|---|---|
| Stasiun dapur, meja, kursi, dekorasi | `Household.png`, `Environment.png` (sheet tim, pixel art bergaris luar) |
| Makanan dan 8 menu | `Foods.png` |
| Pemain, keluarga, staf, 9 tipe pelanggan | `Character 1.png`, `Character 2.png` (4 arah, animasi jalan) |
| Lantai, dinding, meja dapur per tingkat, rumah, latar menu | `Tools/pixel_tiles.py`, 32 piksel per unit, dibesarkan 4 kali dengan filter Point |

| Tingkat | Lantai makan | Dapur | Dinding | Meja dapur | Meja dan kursi |
|---|---|---|---|---|---|
| Warung | semen bernoda, retak | keramik kusam | plester + pita hijau | kayu tua | `table_wood`/`table_round` + `stool_red` |
| Ruko | papan kayu madu | keramik krem | krem + lis kayu | kayu madu | `table_modern`/`table_round_modern` + `chair_wood_a` |
| Restoran | marmer krem | marmer krem kecil | marmer krem + lis emas | marmer hitam + lis emas | `table_marble` + `chair_cream` |

Tipe pelanggan dan sosoknya: anak sekolah (kemeja putih), remaja (kaus oranye),
ibu muda (hijab hijau), driver ojol (helm hijau), karyawan (cardigan ungu),
kakek (kacamata, kemeja zaitun), nenek (sanggul, jaket merah muda), dosen (batik
biru, kacamata), food vlogger (blazer teal).

## Gaya dasar

- **Pixel art painterly, tampak atas 3/4.** Benda terlihat dari depan-atas, sisi
  atas meja dan kompor kelihatan. Bukan isometrik.
- **Garis luar gelap** (cokelat tua, bukan hitam murni) di semua benda dan
  karakter. Tebal 1 px pada skala asli.
- **Shading berlapis 3 sampai 4 nada** per material, ada tekstur (serat kayu,
  noda, retak, urat marmer). Tidak ada gradasi halus ala render 3D.
- **Cahaya hangat dari kiri atas.** Bayangan jatuh ke kanan bawah, lembut,
  cokelat kemerahan. Lampu gantung memberi lingkaran cahaya kuning.
- **Nuansa Indonesia sehari-hari:** kursi plastik merah, rice cooker merah
  bermotif bunga, cobek batu, galon air, kalender dinding, kipas angin dinding,
  papan menu kapur, keset cabai.

## Proporsi

- Karakter chibi: kepala sekitar 40% tinggi badan, tinggi karakter sekitar
  1,2 kali tinggi meja dapur. Mata hitam bulat, rambut bervolume.
- Satu stasiun dapur menempati satu slot selebar sekitar 1,25 unit; sepuluh slot
  sejajar di meja atas, lima di baris tengah.
- Meja makan selebar sekitar 1,3 kali karakter, dua kursi di kiri-kanan.

## Tata letak (sama untuk ketiga tingkat)

1. Dinding atas: rak bumbu, lampu atau tudung asap, papan nama, kalender, kipas, papan menu.
2. Meja dapur atas, kiri ke kanan: NASI, GORENG, GORENG 2, GEPREK, SAMBAL, S. IJO, TELUR, TAHU, LALAPAN, KEJU.
3. Baris tengah: SAMPAH, PREP, MEJA SAJI, CUCI PIRING, KASIR, etalase/kulkas ayam.
4. Lantai makan: keset dan "ANTRE SINI" di kiri, meja bernomor, galon dan rak piring di kanan.

Label stasiun berupa plakat gelap kecil di depan meja, huruf kapital putih
tulang, tetap terbaca tanpa zoom.

## Palet per tingkat

Nilai rata-rata diambil dari mockup, lalu dilengkapi warna aksen yang terlihat.

| Elemen | Warung (Miskin) | Ruko (Menengah) | Restoran (Kaya) |
|---|---|---|---|
| Dinding atas | plester krem kusam `#9D866A`, bercak dan retak | krem bersih `#A18064` | marmer krem `#E8D3B4` di bawah lis hitam |
| Pita dinding | hijau pudar `#6F8A62` | tidak ada, keramik krem | lis emas `#C8963E` |
| Keramik dinding | putih keabuan bernoda | krem muda bersih | marmer krem bercahaya |
| Meja dapur | kayu tua gelap `#604835` | kayu madu `#B67D49` | marmer hitam `#33261D` berurat emas |
| Lantai makan | semen bernoda `#685748` | papan kayu hangat `#9F653B` | marmer krem mengilap `#BC916D` |
| Kursi | plastik merah `#C8382E` | plastik merah | kursi empuk krem `#D9C7AE` |
| Meja makan | kayu kasar, ada yang bundar | kayu rapi | marmer hitam, vas bunga |
| Cahaya | lampu bohlam kuning redup | lampu siang dari jendela | lampu kuning hangat + strip LED emas di bawah meja |
| Label | plakat abu tua `#544B43` | plakat cokelat `#6A594D` | plakat hitam berbingkai emas |

Kesan perkembangan: kusam dan berdebu, lalu hangat dan rapi, lalu mewah dan
berkilau. Tata letak tetap sama supaya pemain langsung paham.

## Karakter

- Pemain: hoodie kuning mustard, celana jeans, rambut hitam acak.
- Sheet sudah memuat ibu muda (cardigan ungu), pria kemeja putih, wanita
  berhijab hijau, kakek berkacamata, nenek bersanggul, pengemudi ojol berhelm
  hijau, remaja kaus oranye, dan baris lain di `Character 2.png`.
- Tiap tipe pelanggan harus bisa dibedakan dari siluet dan warna baju utama
  dalam sekejap. Jangan ada dua tipe dengan warna baju dominan yang sama.
- Arah: depan, samping, belakang. Samping kiri didapat dari cermin.

## Makanan dan stasiun

Ikuti `Referensi Dapur 2.png`: piring bulat beralas daun pisang, nasi putih,
ayam geprek oranye bertekstur remah, sambal merah atau hijau di atasnya,
irisan timun dan kemangi. Keju berupa parutan kuning. Ayam gosong cokelat
kehitaman dengan asap.

## UI

- Panel krem `#F6EEDC` bersudut membulat, garis tipis cokelat, bayangan lembut.
- Tombol utama merah cabai, tombol kedua cokelat kayu, tombol positif hijau daun.
- Judul tebal kuning-oranye dengan garis luar merah tua, seperti logo GEPREK!.
- Ikon bergaya sama dengan sprite dunia: garis luar gelap, 2 sampai 3 nada.
- Bar kesabaran: hijau `#5DBB4A`, kuning `#F2C230`, merah `#D9482B`.
- Teks minimal setara 28 px pada layar 1080p supaya terbaca di ponsel.

## Larangan

- Tanpa gradasi halus atau pencahayaan render 3D di benda dunia.
- Tanpa sprite tanpa garis luar di samping sprite bergaris luar.
- Tanpa warna neon atau ungu-biru generik; semua warna turunan cokelat, krem,
  merah cabai, hijau daun, emas.
- Tanpa tulisan latin acak atau huruf rusak pada papan dan label.
