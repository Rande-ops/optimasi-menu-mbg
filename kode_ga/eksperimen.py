"""
Eksperimen Bab IV proposal: GA dijalankan 30 kali (seed 0..29) per konfigurasi, untuk tiap kelompok penerima.

  utama        : GA (konfigurasi default) vs random search dengan jumlah evaluasi sama (populasi x generasi)
  crossover    : uniform per hari vs uniform per gen
  penalti      : penalti kuadrat vs linear
  tuning       : populasi {50,100,200} x p_mutasi {0,01;0,04;0,1;0,3} x p_crossover {0,6;0,7;0,8;0,95} = 48 konfigurasi
  sensitivitas : harga telur/ayam +20%, harga sintetis +/-20%, anggaran turun 12,5%, w_G dan w_R x0,5 dan x2

Contoh:
  python eksperimen.py                                  # semua eksperimen, 30 run
  python eksperimen.py --hanya utama,crossover --runs 10 --proses 4
Hasil di folder hasil_eksperimen/. Uji Mann-Whitney U dua sisi (alpha 0,05), pendekatan normal dengan koreksi ties.
"""
import argparse, copy, csv, json, math, os, statistics as st, time
from multiprocessing import Pool
import ga_menu as G

HERE = os.path.dirname(os.path.abspath(__file__))
KELOMPOK = {"kelas1_3": "config_default.json", "kelas4_6": "config_kelas4_6.json"}
METRIK = ["F", "fitness", "biaya_rata", "hari_layak", "skor_pelanggaran", "resep_berbeda", "vMC", "R", "V",
          "generasi_konvergen", "generasi_total", "waktu_detik"] + ["penuhi_" + k for k in G.GIZI]


def gabung(dst, src):
    for k, v in src.items():
        if isinstance(v, dict) and isinstance(dst.get(k), dict): gabung(dst[k], v)
        else: dst[k] = v
    return dst


def kerja(tugas):
    kel, eks, nama, ubah, data, seed, metode = tugas
    cfg = json.load(open(os.path.join(HERE, KELOMPOK[kel]), encoding="utf-8"))
    gabung(cfg, copy.deepcopy(ubah)); cfg["ga"]["seed"] = seed
    if callable(data.get("anggaran")): cfg["harga_per_porsi"] = data["anggaran"](cfg["harga_per_porsi"])
    elif data.get("anggaran_kali"): cfg["harga_per_porsi"] *= data["anggaran_kali"]
    faktor = round(cfg["target_gizi"]["energi"]["min"] / G.ENERGI_ACUAN, 2)
    harga_kali = dict(data.get("harga_kali", {}))
    if data.get("sintetis_kali"):
        for b in G.baca_csv("bahan.csv"):
            if b["sumber_harga"] == "sintetis": harga_kali[b["id"]] = data["sintetis_kali"]
    _, pk = G.muat_data(faktor, harga_kali, data.get("sintetis_kali", 1.0))
    ev = G.Evaluator(cfg, pk); t0 = time.time()
    if metode == "random":
        krom = G.random_search(cfg, ev, cfg["ga"]["populasi"] * cfg["ga"]["generasi"]); riwayat = []
    else:
        krom, riwayat = G.jalankan_ga(cfg, ev, log=False)
    row = dict(kelompok=kel, eksperimen=eks, konfigurasi=nama, seed=seed, **ev.metrik(krom))
    row["waktu_detik"] = time.time() - t0
    best, gk = -1, 0
    for g, b, _ in riwayat:
        if b > best + cfg["ga"]["epsilon"]: best, gk = b, g
    row["generasi_konvergen"] = gk; row["generasi_total"] = len(riwayat)
    return row, [b for _, b, _ in riwayat]


def mann_whitney(x, y):
    n1, n2 = len(x), len(y); data = sorted([(v, 0) for v in x] + [(v, 1) for v in y])
    rank = [0.0] * len(data); i = 0; ties = 0.0
    while i < len(data):
        j = i
        while j + 1 < len(data) and data[j + 1][0] == data[i][0]: j += 1
        for k in range(i, j + 1): rank[k] = (i + j) / 2 + 1
        t = j - i + 1; ties += t ** 3 - t; i = j + 1
    r1 = sum(r for r, (_, g) in zip(rank, data) if g == 0)
    u1 = r1 - n1 * (n1 + 1) / 2; u = min(u1, n1 * n2 - u1); n = n1 + n2
    sd = math.sqrt(n1 * n2 / 12 * ((n + 1) - ties / (n * (n - 1))))
    if sd == 0: return u1, 1.0, 0.0
    z = (abs(u1 - n1 * n2 / 2) - 0.5) / sd
    return u1, math.erfc(z / math.sqrt(2)), z / math.sqrt(n)


def daftar_tugas(hanya, runs):
    T = []
    S = range(runs)
    for kel in KELOMPOK:
        def tambah(eks, nama, ubah=None, data=None, metode="ga"):
            for s in S: T.append((kel, eks, nama, ubah or {}, data or {}, s, metode))
        if "utama" in hanya:
            tambah("utama", "GA"); tambah("utama", "random search", metode="random")
        if "crossover" in hanya:
            tambah("crossover", "per hari", {"ga": {"jenis_crossover": "per_hari"}})
            tambah("crossover", "per gen", {"ga": {"jenis_crossover": "per_gen"}})
        if "penalti" in hanya:
            tambah("penalti", "kuadrat", {"bentuk_penalti": "kuadrat"})
            tambah("penalti", "linear", {"bentuk_penalti": "linear"})
        if "tuning" in hanya:
            for p in (50, 100, 200):
                for pm in (0.01, 0.04, 0.1, 0.3):
                    for pc in (0.6, 0.7, 0.8, 0.95):
                        tambah("tuning", f"pop={p} pm={pm} pc={pc}", {"ga": {"populasi": p, "p_mutasi": pm, "p_crossover": pc}})
        if "sensitivitas" in hanya:
            cfg = json.load(open(os.path.join(HERE, KELOMPOK[kel]), encoding="utf-8")); w = cfg["bobot"]
            tambah("sensitivitas", "dasar")
            tambah("sensitivitas", "harga telur dan ayam +20%", data={"harga_kali": {"telur": 1.2, "ayam": 1.2}})
            tambah("sensitivitas", "harga sintetis +20%", data={"sintetis_kali": 1.2})
            tambah("sensitivitas", "harga sintetis -20%", data={"sintetis_kali": 0.8})
            tambah("sensitivitas", "anggaran turun 12,5%", data={"anggaran_kali": 0.875})
            for k in ("w_G", "w_R"):
                for f in (0.5, 2):
                    tambah("sensitivitas", f"{k} x{f}", {"bobot": {k: w[k] * f}})
    return T


def tulis(path, rows, kolom=None):
    if not rows: return
    kolom = kolom or list(rows[0])
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=kolom, extrasaction="ignore"); w.writeheader(); w.writerows(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs", type=int, default=30)
    ap.add_argument("--hanya", default="utama,crossover,penalti,tuning,sensitivitas")
    ap.add_argument("--proses", type=int, default=os.cpu_count() or 1)
    ap.add_argument("--keluaran", default=os.path.join(HERE, "hasil_eksperimen"))
    a = ap.parse_args(); hanya = set(a.hanya.split(","))
    os.makedirs(a.keluaran, exist_ok=True)
    tugas = daftar_tugas(hanya, a.runs); print(f"{len(tugas)} run, {a.proses} proses"); t0 = time.time()
    rows, kurva = [], {}
    with Pool(a.proses) as pool:
        for i, (row, rw) in enumerate(pool.imap_unordered(kerja, tugas, chunksize=4)):
            rows.append(row)
            if row["eksperimen"] == "utama" and row["konfigurasi"] == "GA": kurva.setdefault(row["kelompok"], []).append(rw)
            if (i + 1) % 200 == 0: print(f"  {i+1}/{len(tugas)} selesai ({time.time()-t0:.0f} detik)")
    rows.sort(key=lambda r: (r["kelompok"], r["eksperimen"], r["konfigurasi"], r["seed"]))
    tulis(os.path.join(a.keluaran, "runs_semua.csv"), rows)

    # ringkasan
    grup = {}
    for r in rows: grup.setdefault((r["kelompok"], r["eksperimen"], r["konfigurasi"]), []).append(r)
    ring = []
    for (kel, eks, nama), rs in grup.items():
        d = dict(kelompok=kel, eksperimen=eks, konfigurasi=nama, n=len(rs))
        for m in METRIK:
            v = [float(r[m]) for r in rs]
            d[m + "_rata"] = round(st.mean(v), 4); d[m + "_sd"] = round(st.stdev(v), 4) if len(v) > 1 else 0
        best = min(rs, key=lambda r: r["F"]); d["menu_run_terbaik"] = best["menu"]
        ring.append(d)
    tulis(os.path.join(a.keluaran, "ringkasan.csv"), ring)
    tuning = sorted([d for d in ring if d["eksperimen"] == "tuning"], key=lambda d: (d["kelompok"], d["F_rata"]))
    tulis(os.path.join(a.keluaran, "tuning_urut.csv"), tuning)

    # uji Mann-Whitney U
    uji = []
    def banding(kel, eks, a1, a2, metrik):
        x = [r[metrik] for r in grup.get((kel, eks, a1), [])]; y = [r[metrik] for r in grup.get((kel, eks, a2), [])]
        if len(x) < 2 or len(y) < 2: return
        u, p, r = mann_whitney(x, y)
        uji.append(dict(kelompok=kel, eksperimen=eks, A=a1, B=a2, metrik=metrik, median_A=round(st.median(x), 4),
                        median_B=round(st.median(y), 4), U=round(u, 1), p_value=round(p, 6), effect_size_r=round(r, 3),
                        signifikan="ya" if p < 0.05 else "tidak"))
    for kel in KELOMPOK:
        banding(kel, "utama", "GA", "random search", "F")
        banding(kel, "crossover", "per hari", "per gen", "F")
        for m in ("skor_pelanggaran", "biaya_rata", "hari_layak"):
            banding(kel, "penalti", "kuadrat", "linear", m)
        for (k2, e2, n2) in grup:
            if k2 == kel and e2 == "sensitivitas" and n2 != "dasar":
                banding(kel, "sensitivitas", "dasar", n2, "biaya_rata")
                banding(kel, "sensitivitas", "dasar", n2, "skor_pelanggaran")
    tulis(os.path.join(a.keluaran, "uji_mann_whitney.csv"), uji)

    # kurva konvergensi rata-rata (run yang berhenti lebih awal diperpanjang dengan nilai terakhirnya)
    kon = []
    for kel, ks in kurva.items():
        L = max(len(k) for k in ks)
        for g in range(L):
            v = [k[min(g, len(k) - 1)] for k in ks]
            kon.append(dict(kelompok=kel, generasi=g + 1, fitness_terbaik_rata=round(st.mean(v), 6),
                            fitness_terbaik_sd=round(st.stdev(v), 6) if len(v) > 1 else 0))
    tulis(os.path.join(a.keluaran, "konvergensi_rata.csv"), kon)

    try:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(7, 4))
        for kel in kurva:
            ks = [d for d in kon if d["kelompok"] == kel]
            ax.plot([d["generasi"] for d in ks], [d["fitness_terbaik_rata"] for d in ks], label=kel.replace("_", " ").replace("kelas", "kelas "))
        ax.set_xlabel("Generasi"); ax.set_ylabel("Fitness terbaik (rata-rata 30 run)"); ax.legend(); ax.grid(alpha=.3)
        fig.tight_layout(); fig.savefig(os.path.join(a.keluaran, "konvergensi.png"), dpi=150)
    except ImportError:
        print("matplotlib tidak tersedia; grafik dilewati")
    print(f"Selesai dalam {time.time()-t0:.0f} detik. Hasil di {a.keluaran}")
    for u in uji:
        if u["eksperimen"] in ("utama", "crossover", "penalti"):
            print(f"  {u['kelompok']} {u['eksperimen']} {u['metrik']}: {u['A']} {u['median_A']} vs {u['B']} {u['median_B']}, p={u['p_value']} ({u['signifikan']})")


if __name__ == "__main__":
    main()
