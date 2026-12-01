# GA Optimasi Menu MBG

Program Python (hanya pustaka standar) untuk menyusun menu makan siang 5 hari berbasis resep.
Data dibaca dari `../proposal_pdf/dataset/` (`bahan.csv`, `resep.csv`, `resep_bahan.csv`).

## Cara menjalankan

```
python ga_menu.py                                  # input default (SD kelas 1-3)
python ga_menu.py --config config_kelas4_6.json    # preset SD kelas 4-6
python ga_menu.py --porsi 500 --harga 9000         # ubah jumlah porsi dan harga per porsi
```

## Input utama dan nilai default

| Input | Default (kelas 1-3) | Preset kelas 4-6 | Dasar |
|---|---|---|---|
| `jumlah_porsi` | 3.000 porsi/hari | 3.000 | Asumsi BGN: satu SPPG melayani 3.000 penerima |
| `harga_per_porsi` | Rp8.000 | Rp10.000 | Anggaran bahan baku BGN per porsi |
| `target_gizi` energi | 495 - 577,5 kkal | 585 - 682,5 | 30-35% AKG (Permenkes 28/2019) |
| protein | min 12 g | min 15,8 | 30% AKG |
| lemak | 16,5 - 19,3 g | 19,5 - 22,8 | 30-35% AKG |
| karbohidrat | min 75 g | min 87 | 30% AKG |
| serat | min 6,9 g | min 8,3 | 30% AKG |
| zat besi | min 3 mg | min 2,4 | 30% AKG |
| kalsium | min 300 mg | min 360 | 30% AKG |

`maks: null` berarti tidak ada batas atas. `jumlah_porsi` tidak mengubah menu; dipakai untuk total biaya dan daftar belanja.

`faktor_porsi: "auto"` memperbesar porsi semua resep sebanding target energi minimum terhadap 495 kkal
(kelas 1-3 = 1,0; kelas 4-6 = 1,18). Isi angka untuk mengatur sendiri.

Parameter GA (`ga`), bobot penalti (`bobot`), dan nilai penalti mengikuti proposal (Bab III dan IV).

## Keluaran (folder `hasil/`)

- `menu_terbaik.csv`: menu Senin-Jumat, biaya per porsi dan total, gizi per hari, target yang tidak terpenuhi
- `daftar_belanja_mingguan.csv`: berat beli (kg) per bahan untuk seluruh porsi, sudah memperhitungkan BDD
- `konvergensi.csv`: fitness terbaik dan rata-rata per generasi

## Eksperimen (Bab IV)

```
python eksperimen.py                                 # semua eksperimen, 30 run per konfigurasi
python eksperimen.py --hanya utama,crossover --runs 10 --proses 4
```

| Eksperimen | Isi |
|---|---|
| `utama` | GA default vs random search dengan jumlah evaluasi sama (populasi x generasi = 30.000) |
| `crossover` | uniform per hari vs uniform per gen |
| `penalti` | penalti kuadrat vs linear (dibandingkan pada skor pelanggaran, biaya, dan hari layak) |
| `tuning` | populasi {50, 100, 200} x p_mutasi {0,01; 0,04; 0,1; 0,3} x p_crossover {0,6; 0,7; 0,8; 0,95} |
| `sensitivitas` | harga telur dan ayam +20%, harga sintetis +-20%, anggaran turun 12,5%, w_G dan w_R x0,5 dan x2 |

Setiap konfigurasi dijalankan dengan seed 0-29 untuk kedua kelompok. Varian B (faktor porsi) belum diimplementasikan.

Keluaran (folder `hasil_eksperimen/`):
- `runs_semua.csv`: metrik setiap run (F, fitness, biaya, hari layak, skor pelanggaran, variasi, vMC, R, V, generasi konvergen, waktu, % pemenuhan tiap zat gizi, menu)
- `ringkasan.csv`: rata-rata dan simpangan baku per konfigurasi, beserta menu dari run terbaik
- `tuning_urut.csv`: konfigurasi tuning diurutkan dari F rata-rata terkecil
- `uji_mann_whitney.csv`: uji Mann-Whitney U dua sisi (alpha 0,05) dan effect size r
- `konvergensi_rata.csv` dan `konvergensi.png`: kurva fitness terbaik rata-rata 30 run

Skor pelanggaran = jumlah pelanggaran relatif (kekurangan gizi, kelebihan energi/lemak, kelebihan biaya) selama 5 hari,
tanpa kuadrat dan tanpa bobot, sehingga dapat membandingkan penalti kuadrat dan linear secara adil.

## Dashboard (prototipe Streamlit)

```
pip install -r requirements.txt
streamlit run app.py          # jalankan dari folder kode_ga agar tema terang (.streamlit/config.toml) terbaca
```

Browser terbuka di http://localhost:8501. Isi dashboard:
- **Panel kiri:** kelompok penerima (mengisi nilai default), **pasar sumber harga** (semua pasar atau salah satu dari 10 pasar),
  jumlah porsi, harga per porsi, target 7 zat gizi (min/maks), dan pengaturan GA. Setiap isian punya ikon bantuan.
- **Tab Menu mingguan:** 5 opsi menu mingguan (Minggu 1-5) yang saling berbeda, tabel perbandingan, lalu rincian per minggu:
  menu harian dengan status, grafik pemenuhan gizi (urut Senin-Jumat), tabel gizi berwarna (hijau sesuai target,
  kuning meleset <=10%, merah >10%), biaya per hari, konvergensi, rincian resep, daftar belanja dengan sumber pasar,
  serta tombol unduh menu, resep, dan daftar belanja (CSV).
- **Tab Panduan:** cara pakai dan penjelasan setiap isian dan pengaturan GA dengan bahasa sederhana.
- **Tab Database resep & harga:** 63 resep (unduh satu resep atau semua), harga bahan per pasar, dan 42 bahan.
- **Tab Hasil eksperimen:** tabel dari folder `hasil_eksperimen/`.

### Tampilan

- **Tema merah putih**: warna bendera dan seragam SD, banner bermotif kawung, judul bagian berpenanda bendera kecil.
  Font Nunito (isi) dan Baloo 2 (judul) diatur di `.streamlit/config.toml`.
- **Grafik interaktif** (Altair): klik batang hari di rapor gizi atau biaya per hari untuk membedah hari itu
  (biaya tiap hidangan dan sumbangan gizi per komponen); arahkan kursor untuk tooltip; klik legenda untuk menyorot;
  grafik konvergensi punya garis bidik dan bisa diperbesar; peta resep di tab Resep & harga bisa diklik untuk membuka resep.

- Menu setiap hari digambar sebagai **ompreng** (nampan 5 sekat): makanan pokok, lauk hewani, lauk nabati, sayur, dan buah.
  Warna sekat menandai komponen; posisi dan nama hidangan selalu ikut, jadi warna tidak bekerja sendirian.
- **Grafik biaya per pasar** (batang horizontal): biaya menu minggu terpilih bila semua bahan dibeli di tiap pasar,
  urut dari termurah, dengan selisih terhadap pasar termurah dan garis anggaran. Pasar yang dipilih di panel kiri berwarna gelap.
- **Foto hidangan (opsional, saat ini nonaktif):** simpan di `images/resep/<ID>.jpg`, misalnya `N01.jpg` untuk Tempe bacem
  (lihat `images/resep/BACA_SAYA.txt`), lalu ubah `FOTO_OMPRENG = True` di `app.py`. Selama nonaktif, setiap sekat tampil
  sebagai blok warna dengan nama hidangan.
- Font Plus Jakarta Sans dan warna tema diatur di `.streamlit/config.toml` (butuh internet untuk memuat font; tanpa internet memakai font bawaan).

Tabel: baris judul dan kolom pertama tetap terlihat saat digulir.

Default dashboard berbeda dari default proposal pada dua hal, berdasarkan hasil eksperimen:
penalti **linear** (lebih sering memenuhi semua target) dan **keragaman antarminggu** w_W = 0,5.
Data harga per pasar ada di `../proposal_pdf/dataset/harga_pasar.csv` (dibuat oleh `kode_data/build_dataset.py`).
Catatan: berkas harga "Kota Yogyakarta" (tingkat kota) berisi harga 0 semua, sehingga data harga berasal dari 10 pasar
(8 pasar di Sleman, Pasar Beringharjo, dan Pasar Prawirotaman).
