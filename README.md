# Menu MBG: Optimasi Menu Makan Bergizi Gratis dengan Genetic Algorithm

Website untuk menyusun menu makan siang 5 hari sekolah program **Makan Bergizi Gratis (MBG)** yang
memenuhi target gizi Permenkes 28/2019, sesuai anggaran bahan baku per porsi, dan bervariasi.
Harga diambil dari 10 pasar di Kabupaten Sleman dan Kota Yogyakarta, gizi dari TKPI 2017.

**Demo:** https://rande-ops.github.io/optimasi-menu-mbg/

Proyek mata kuliah KKPM, Universitas Gadjah Mada, 2026.

## Fitur

- **Susun menu** untuk SD kelas 1–3 atau 4–6: siklus 1–5 minggu yang saling berbeda, ditampilkan sebagai ompreng 5 sekat.
- **Status gizi per hari** (hijau sesuai, kuning meleset ≤ 10%, merah > 10%) dan rincian biaya serta gizi tiap hidangan.
- **Ganti hidangan manual** di rincian hari: status gizi, biaya, daftar belanja, CSV, dan cetak langsung ikut diperbarui; bisa dikembalikan ke pilihan algoritma.
- **Pasar sumber harga**, perbandingan biaya menu di 10 pasar, dan **daftar belanja** (kg, sudah memperhitungkan BDD) dengan sumber harga.
- **Bahan yang dihindari** (alergi atau tidak tersedia) dan **preferensi nasi minimal** N hari per minggu.
- **Database resep** (63 resep) dan **tabel harga pasar** (42 bahan × 10 pasar) yang bisa dicari.
- **Metode & evaluasi**: formulasi, fungsi fitness, hasil eksperimen 30 run, uji Mann–Whitney.
- Unduh CSV (pemisah `;`, terbaca Excel berbahasa Indonesia) dan **cetak/PDF** kartu menu + daftar belanja.
- Responsif (ponsel sampai desktop), tanpa server: GA berjalan di browser.

## Struktur

| Folder | Isi |
|---|---|
| `docs/` | Website statis (GitHub Pages). `assets/js/ga.js` = mesin GA (port dari Python), `app.js` = antarmuka, `data.js` = data hasil build |
| `web_build/build_data.py` | Membangun `docs/assets/js/data.js` dari CSV dan hasil eksperimen |
| `kode_ga/` | Implementasi Python asli (`ga_menu.py`), eksperimen Bab IV (`eksperimen.py`), prototipe Streamlit lama (`app.py`) |
| `kode_data/` | Skrip penyusun dataset dari TKPI dan data harga pasar |
| `proposal_pdf/dataset/` | `bahan.csv`, `resep.csv`, `resep_bahan.csv`, `harga_pasar.csv`, dan data mentah harga |
| `ANALISIS.md` | Evaluasi konsep, tujuan, manfaat, dan fitur, beserta pengembangan yang dilakukan |

## Menjalankan secara lokal

```bash
python web_build/build_data.py      # hanya bila dataset berubah
cd docs && python -m http.server 8000
# buka http://localhost:8000
```

`docs/index.html` juga bisa dibuka langsung dari file explorer.

Versi Python (baris perintah):

```bash
cd kode_ga
python ga_menu.py                               # SD kelas 1-3
python ga_menu.py --config config_kelas4_6.json
python eksperimen.py --runs 30                  # eksperimen Bab IV
```

## Pengembangan dari proposal

1. **Pencarian lokal (memetic GA / iterated local search)** setelah GA, dengan prioritas kelayakan.
   Uji 20 seed: rata-rata hari yang memenuhi semua target naik dari 1,8 → 4,95 dari 5 (kelas 1–3)
   dan 2,2 → 5,0 (kelas 4–6), dengan biaya rata-rata sedikit lebih rendah.
2. **Preferensi nasi minimal** per minggu (penalti `w_P`), karena GA murni cenderung memilih singkong rebus.
3. **Pengecualian bahan** untuk alergi atau ketersediaan.
4. Website statis menggantikan Streamlit: tidak perlu server atau instalasi, bisa di-host gratis.

Rincian di [ANALISIS.md](ANALISIS.md).

## Sumber data

- Permenkes No. 28 Tahun 2019 tentang Angka Kecukupan Gizi
- Tabel Komposisi Pangan Indonesia (TKPI) 2017
- Harga pangan pasar Kabupaten Sleman dan Kota Yogyakarta, 29 Okt – 2 Nov 2026
- Indonesian Food Recipes (Cookpad, Kaggle)

Alat bantu perencanaan, bukan pengganti penilaian ahli gizi.
