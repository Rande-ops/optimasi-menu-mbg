# Analisis Proyek Optimasi Menu MBG

Evaluasi konsep, tujuan, manfaat, dan fitur, beserta pengembangan yang dilakukan pada versi website.

## 1. Konsep

**Sudah tepat**

- **Resep sebagai satuan keputusan.** Keluaran langsung bisa dimasak dapur SPPG. Ini pembeda utama dari *diet problem* klasik yang hanya menghasilkan daftar bahan.
- **Lima komponen** (pokok, lauk hewani, lauk nabati, sayur, buah) sesuai pola Isi Piringku dan ompreng MBG.
- **Batasan** memakai 30–35% AKG Permenkes 28/2019 dan anggaran bahan baku BGN (Rp8.000 / Rp10.000).
- **Biaya per gram BDD** dari harga pasar nyata; data sintetis diberi tanda.
- **Soft constraint + GA** cocok karena penalti pengulangan berjarak dan penalti kuadrat bersifat nonlinear, dan ruang solusi ±10²⁵.
- **Desain eksperimen** kuat: pembanding random search dengan jumlah evaluasi sama, 30 seed, uji Mann–Whitney dan effect size, sensitivitas.

**Celah yang ditemukan**

| Temuan | Bukti | Dampak | Tindakan |
|---|---|---|---|
| Kelayakan rendah | GA (penalti kuadrat) rata-rata hanya 2,1 dari 5 hari memenuhi semua target | Tujuan 4 proposal ("biaya tidak melebihi anggaran dan memenuhi target gizi") belum tercapai di sebagian besar hari | **Diperbaiki**: iterated local search → 4,95/5 |
| Penalti R mendominasi F | R ≈ 3,5 × w_R 5 = 17,5 dari F ≈ 22,5 | Lauk nabati hanya punya 3 bahan utama (tempe, tahu, kacang hijau) sehingga pengulangan tak terhindarkan; F sulit ditafsirkan | Saran: tambah resep nabati (oncom, kacang merah, jamur, telur puyuh sebagai hewani), atau perlakukan tempe↔tahu sebagai variasi |
| Makanan pokok tidak realistis | GA memilih singkong rebus 3 hari/minggu karena termurah | Daya terima anak rendah, berisiko sisa makanan | **Diperbaiki**: preferensi nasi minimal N hari |
| Zat gizi pembatas belum ada | Hanya 7 zat gizi; tidak ada natrium, gula, vitamin A/C | Menu bisa tinggi garam/gula (kecap, gula jawa pada bacem) | Saran: tambah batas atas natrium dan gula (Permenkes 30/2013), dan vitamin A/C |
| Kalsium beras | TKPI: 147 mg/100 g, tampak terlalu tinggi | Kalsium menu bernasi terlalu optimistis | Saran: verifikasi ke TKPI terbaru atau USDA |
| Alergi dan ketersediaan | Tidak ada mekanisme | Tidak bisa dipakai untuk sekolah dengan siswa alergi | **Diperbaiki**: pengecualian bahan |
| Varian B (faktor porsi per resep) | Belum diimplementasikan | Porsi kelas 4–6 hanya diskalakan seragam 1,18 | Tetap sebagai pekerjaan lanjutan |
| Cakupan data | 63 resep, 10 pasar DIY, satu periode harga | Belum bisa digeneralisasi nasional | Saran: pembaruan harga berkala (API Panel Harga Badan Pangan) |

## 2. Tujuan

| Tujuan proposal | Status |
|---|---|
| 1. Database resep (resep, komposisi, harga, gizi) | Tercapai: 63 resep, 42 bahan, 309 harga pasar |
| 2. Model optimasi menu mingguan untuk dua kelompok | Tercapai |
| 3. GA encoding integer (Varian A) | Tercapai. Varian B belum |
| 4. Menu yang tidak melebihi anggaran dan memenuhi target gizi | Sebagian pada versi lama (~2/5 hari); **tercapai** setelah pencarian lokal (~5/5 hari) |

## 3. Manfaat

Manfaat bagi SPPG dan ahli gizi sudah jelas. Versi website memperluas manfaat ke:

- **Sekolah dan orang tua**: kartu menu siap cetak.
- **Pemda/BGN**: perbandingan biaya antarpasar dan simulasi anggaran.
- **Aksesibilitas**: tanpa instalasi Python/Streamlit, berjalan di ponsel, bisa di-host gratis di GitHub Pages.

## 4. Fitur: Streamlit lama vs website baru

| Fitur | Streamlit | Website |
|---|---|---|
| Butuh server Python | Ya | Tidak (statis) |
| Ponsel | Terbatas | Responsif penuh |
| 5 opsi menu mingguan | Ya | Ya (1–5, default siklus 4 minggu) |
| Pasar sumber harga | Ya | Ya + biaya menu di semua pasar |
| Pencarian lokal / kelayakan | Tidak | **Ya** |
| Preferensi nasi | Tidak | **Ya** |
| Bahan dihindari (alergi) | Tidak | **Ya** |
| Cetak / PDF | Tidak | **Ya** |
| CSV untuk Excel Indonesia | Pemisah koma | Pemisah `;` |
| Halaman metode & evaluasi | Tabel mentah | Narasi, grafik, uji statistik |

## 5. Hasil uji pengembangan

20 seed per konfigurasi, parameter GA default, satu minggu, data median 10 pasar.

| Kelompok | Penalti | Hari sesuai: GA → GA + ILS | Biaya rata-rata: GA → GA + ILS |
|---|---|---|---|
| Kelas 1–3 | kuadrat | 1,80 → **4,95** | Rp7.355 → Rp7.298 |
| Kelas 1–3 | linear | 4,20 → 4,90 | Rp7.470 → Rp7.353 |
| Kelas 4–6 | kuadrat | 2,20 → **5,00** | Rp8.779 → Rp8.683 |
| Kelas 4–6 | linear | 4,35 → 4,80 | Rp8.919 → Rp8.752 |

Dengan pencarian lokal, penalti kuadrat (sesuai proposal) memberi hasil terbaik, sehingga dipakai sebagai default.
Port JavaScript divalidasi terhadap Python: biaya dan gizi setiap resep sama persis (contoh Tempe bacem: Rp1.401, 164 kkal),
dan GA tanpa pencarian lokal mereproduksi hasil Bab IV (~2 hari sesuai untuk penalti kuadrat, ~4 untuk linear).
