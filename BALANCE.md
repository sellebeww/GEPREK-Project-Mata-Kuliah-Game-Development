# Balance GEPREK!

Disusun 7 Desember 2026 dari `Tools/balance_sim.py`, yang membaca data asli game
(`GameConfig`, resep, hari, arc, pelanggan, upgrade). Jalankan ulang dengan
`python3 Tools/balance_sim.py` setelah mengubah angka; argumen opsional memilih
profil (`pemula`, `rata-rata`, `mahir`, `kesulitan`).

## Prinsip

1. Tiga arc berisi tiga hari. Durasi hari dan target naik setiap hari. Pemain rata-rata hampir selalu mencapainya,
   pemula kadang meleset.
2. Target arc sekitar 80% dari omzet pemula selama tiga hari, jadi satu hari
   buruk tidak menggagalkan arc.
3. Pindah lokasi terasa sebagai langkah besar: meja dan alat bertambah, tetapi
   sewa juga muncul.
4. Uang tidak menumpuk tanpa arti: bahan memakan 30% omzet, gaji dan sewa
   dipotong setiap hari.
5. Tidak ada jalan buntu: gagal laporan memberi keringanan, bangkrut mengulang
   arc dengan modal awal arc.

## Ringkasan simulasi

| Profil | Detik per porsi | Target harian tercapai | Laporan arc | Uang di akhir |
|---|---:|---:|---|---:|
| pemula | 20 | 5/9 | Arc 1: lulus, Arc 2: lulus, Arc 3: lulus | 1.490.500 |
| rata-rata | 15 | 9/9 | Arc 1: lulus, Arc 2: lulus, Arc 3: lulus | 3.074.000 |
| mahir | 11 | 9/9 | Arc 1: lulus, Arc 2: lulus, Arc 3: lulus | 4.929.500 |
| kesulitan | 26 | 13/21 | Arc 1: lulus percobaan ke-2, Arc 2: lulus percobaan ke-2, Arc 3: lulus percobaan ke-3 | 1.000.500 |

Durasi hari naik 30 detik setiap hari (2:30, 3:00, 3:30, 4:00, 4:30, lalu 5:00 untuk sisa hari), dan jumlah
pelanggan ikut naik sebanding. Pemula mencapai sebagian target harian tetapi tetap lulus ketiga laporan arc;
profil kesulitan lulus lewat keringanan dosen. Tidak ada profil yang bangkrut.

## Model simulasi

| Parameter | Nilai |
|---|---|
| Lama hari efektif | 150 detik + 30 detik per hari (maks 300) + separuh waktu tutup 30 detik |
| Kapasitas pemain | durasi hari / detik per porsi, dipercepat upgrade sepatu, kompor, ulekan, penggorengan kedua |
| Jam sibuk | kapasitas x 0,9 |
| Karyawan | juru masak +0,6 porsi per 12 detik, pramusaji +0,3, kasir +6% harga |
| Kursi | Warung 3, Ruko 6, Restoran 10, masing-masing +2 dari upgrade |
| Pelanggan | target hari x (1 + reputasi x 0,55) |
| Bayaran | harga rata-rata menu terbuka x bonus waktu x (0,75 + 0,35 x kualitas) x bonus harga x rata-rata pengali pelanggan |
| Belanja malam | resep termurah yang bisa dibeli, lalu karyawan (Arc 2+), cabang (Arc 3), lalu upgrade berurutan; sisakan uang untuk biaya besok |

Model ini optimis: tidak menghitung salah menu, jalan bolak-balik karena lupa
bahan, atau pesanan yang ditolak. Angkanya perlu dicocokkan dengan bermain
sungguhan.

## Perubahan angka

| Item | Sebelum | Sesudah | Alasan |
|---|---|---|---|
| Biaya bahan | tetap Rp8.000/hari | Rp8.000 + 30% omzet pelanggan | uang sebelumnya menumpuk sampai jutaan di Arc 1 |
| Sewa | tidak ada | Warung Rp0 (milik Ibu), Ruko Rp35.000, Restoran Rp80.000 per hari | pindah lokasi punya konsekuensi |
| Target harian Arc 1 | 55-170 ribu | 90 / 140 / 175 / 205 / 225 ribu | pemula dulu meraup 2 kali target |
| Target harian Arc 2 | 180-320 ribu | 240 / 420 / 600 / 720 / 800 ribu | menu premium dan karyawan melipatgandakan omzet |
| Target harian Arc 3 | 360-600 ribu | 800 / 860 / 920 / 1.000 / 1.100 ribu | |
| Target arc | 420 ribu / 1,15 juta / 2,2 juta | 850 ribu / 2,6 juta / 4,2 juta | sekitar 80% omzet pemula |
| Pelanggan Arc 2 | 18-28 | 17 / 19 / 22 / 25 / 28 | menyesuaikan kapasitas |
| Pelanggan Arc 3 | 30-42 | 28 / 30 / 32 / 34 / 36 | dulu 10-15 pelanggan kabur tiap hari dan reputasi anjlok ke nol |
| Target "layani N" | 15, 24, 26, 36 | 14, 22, 24, 30 | mengikuti jumlah pelanggan baru |
| Gagal laporan arc | ulang dengan syarat sama | syarat omzet -10% per kegagalan (minimal 70%), kepuasan -5 poin (minimal 30%) | menghapus jalan buntu bagi pemain yang kesulitan |

## Harga dan biaya

| Menu | Harga | Dibuka |
|---|---:|---|
| Original | 15.000 | awal |
| Sambal Merah | 18.000 | awal |
| Telur Ceplok | 22.000 | beli 30.000, level 2 |
| Lalapan | 24.000 | beli 45.000, level 3 |
| Sambal Ijo | 26.000 | hadiah Ibu, level 4 |
| Tahu Tempe | 27.000 | beli 70.000, level 5, Arc 2 |
| Keju Leleh | 32.000 | beli 110.000, level 6, Arc 2 |
| Komplit | 38.000 | hadiah Ibu, level 7, Arc 2 |

| Upgrade | Biaya per tingkat | Efek per tingkat |
|---|---|---|
| Sepatu | 25.000 / 40.000 / 70.000 | jalan +12% |
| Kompor | 35.000 / 60.000 / 100.000 | goreng +15% |
| Ulekan | 30.000 / 50.000 / 85.000 | geprek +20% |
| Penggorengan kedua | 60.000 | +1 penggorengan |
| Kursi | 55.000 / 105.000 | +1 meja |
| Kipas | 40.000 / 70.000 / 130.000 | kesabaran +10% |
| Branding | 70.000 / 125.000 / 225.000 | harga +8% |

| Karyawan dan cabang | Angka |
|---|---|
| Rekrut | 90.000 x 1,55^n (90 / 140 / 215 / 335 ribu) |
| Gaji | 15.000 x tingkat per hari |
| Buka cabang | 260.000 x 1,75^n |
| Setoran cabang | 32.000 x tingkat x faktor karyawan x faktor reputasi |
| Biaya cabang | 8.000 per tingkat + 6.000 per karyawan per hari |

Semua angka ini ada di `GameConfig.asset` dan aset data, dan ditulis oleh
`GeprekBuilder.Data.cs` saat `Build Everything`.

## Contoh 9 hari pemain rata-rata

| Arc | Hari | Target | Pelanggan | Dilayani | Omzet | Uang akhir | Bintang | Catatan malam |
|---|---|---:|---:|---:|---:|---:|---:|---|
| 1 | 1 | 60.000 | 5 | 5 | 82.500 | 99.500 | 2 | modal Ayah, sepatu 1 |
| 1 | 2 | 150.000 | 12 | 12 | 222.000 | 132.000 | 2 | resep telur, resep lalapan, sepatu 2 |
| 1 | 3 | 200.000 | 18 | 14 | 315.000 | 274.500 | 1 | resep sambal_ijo (Ibu), sepatu 3 |
| 1 | lapor | 330.000 |  |  | 619.500 | 274.500 |  | LULUS (kepuasan 57%) |
| 2 | 1 | 260.000 | 25 | 17 | 425.000 | 359.000 | 1 | modal Ayah, resep tahu_tempe, rekrut cook, kompor 1 |
| 2 | 2 | 560.000 | 33 | 32 | 848.000 | 584.500 | 2 | resep keju, resep komplit (Ibu), rekrut server, kompor 2 |
| 2 | 3 | 820.000 | 55 | 43 | 1.354.500 | 1.144.500 | 1 | rekrut cashier, kompor 3 |
| 2 | lapor | 1.350.000 |  |  | 2.627.500 | 1.144.500 |  | LULUS (kepuasan 61%) |
| 3 | 1 | 950.000 | 51 | 44 | 1.496.000 | 2.028.500 | 1 | modal Ayah, kursi 1 |
| 3 | 2 | 1.000.000 | 62 | 44 | 1.518.000 | 2.593.000 | 1 | buka cabang, kursi 2 |
| 3 | 3 | 1.050.000 | 64 | 44 | 1.575.000 | 3.074.000 | 1 | buka cabang, ulekan 1 |
| 3 | lapor | 2.750.000 |  |  | 4.589.000 | 3.074.000 |  | LULUS (kepuasan 64%) |

## Perubahan 9 hari (Desember 2026)

| Item | Sesudah |
|---|---|
| Hari per arc | 3 (total 9) |
| Durasi hari | 150 s, naik 30 s per hari, maks 300 s |
| Target harian | Arc 1: 60 / 150 / 200 ribu; Arc 2: 260 / 560 / 820 ribu; Arc 3: 950 ribu / 1 juta / 1,05 juta |
| Target arc | 330 ribu / 1,35 juta / 2,75 juta |
| Upgrade dekorasi | Tanaman Hias (+4% sabar, 3 tingkat), Lampu Hias (+3% harga, 2), Hiasan Dinding (+3% harga, 2), Karpet & Kursi Tunggu (+4% sabar, 2) |
