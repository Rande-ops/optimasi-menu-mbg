"""
Optimasi menu MBG berbasis resep dengan Genetic Algorithm.

Input utama (lihat config_default.json):
  - jumlah_porsi    : jumlah porsi yang dimasak per hari (untuk total biaya dan daftar belanja)
  - target_gizi     : batas min/maks 7 zat gizi per porsi makan siang
  - harga_per_porsi : batas anggaran bahan baku per porsi (Rp)

Contoh:
  python ga_menu.py                                   # pakai config_default.json (kelas 1-3)
  python ga_menu.py --config config_kelas4_6.json
  python ga_menu.py --porsi 500 --harga 9000          # timpa sebagian input dari baris perintah
Hanya memakai pustaka standar Python 3.
"""
import argparse, csv, json, os, random, time

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "proposal_pdf", "dataset")
KOMPONEN = ["pokok", "hewani", "nabati", "sayur", "buah"]
NAMA_KOMPONEN = {"pokok": "Makanan pokok", "hewani": "Lauk hewani", "nabati": "Lauk nabati", "sayur": "Sayur", "buah": "Buah"}
HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat"]
# nama zat gizi di config -> kolom di bahan.csv
GIZI = {"energi": "energi", "protein": "protein", "lemak": "lemak", "karbohidrat": "kh",
        "serat": "serat", "zat_besi": "besi", "kalsium": "kalsium"}
ENERGI_ACUAN = 495.0  # target energi minimum kelas 1-3; porsi standar di resep_bahan.csv disusun untuk kelompok ini


def baca_csv(nama):
    with open(os.path.join(DATA, nama), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def harga_per_pasar():
    """{nama_pasar: {id_bahan: harga_per_kg}} dari harga_pasar.csv."""
    out = {}
    for r in baca_csv("harga_pasar.csv"):
        out.setdefault(r["pasar"], {})[r["id_bahan"]] = float(r["harga_per_kg"])
    return out


def muat_data(faktor, harga_kali=None, bumbu_kali=1.0, pasar=None):
    """harga_kali: {id_bahan: faktor} untuk analisis sensitivitas harga; bumbu_kali: faktor biaya bumbu.
    pasar: nama pasar di harga_pasar.csv; bahan yang tidak dijual di pasar itu memakai median semua pasar."""
    harga_kali = harga_kali or {}
    bahan = {b["id"]: b for b in baca_csv("bahan.csv")}
    hp = harga_per_pasar().get(pasar, {}) if pasar else {}
    for bid, b in bahan.items():
        if b["sumber_harga"] == "sintetis":
            b["sumber_harga_tampil"] = "Sintetis (perkiraan)"
        elif bid in hp:
            b["harga_per_kg"] = hp[bid]
            b["harga_per_g_bdd"] = hp[bid] / 1000 / (float(b["bdd_persen"]) / 100)
            b["sumber_harga_tampil"] = pasar
        else:
            b["sumber_harga_tampil"] = "Median 10 pasar" + (f" (tidak tercatat di {pasar})" if pasar else "")
    resep = baca_csv("resep.csv")
    komposisi = {}
    for r in baca_csv("resep_bahan.csv"):
        komposisi.setdefault(r["id_resep"], []).append((r["id_bahan"], float(r["gram_bdd"])))
    for r in resep:
        biaya = float(r["biaya_bumbu"]) * faktor * bumbu_kali
        gizi = {k: 0.0 for k in GIZI}
        for bid, g in komposisi[r["id"]]:
            b = bahan[bid]; g *= faktor
            biaya += float(b["harga_per_g_bdd"]) * harga_kali.get(bid, 1.0) * g
            for k, kol in GIZI.items():
                gizi[k] += float(b[kol + "_per100g"]) * g / 100
        r["biaya"] = biaya; r["gizi"] = gizi
        r["label"] = [x for x in r["label_kelompok"].split(";") if x]
        r["komposisi"] = [(bid, g * faktor) for bid, g in komposisi[r["id"]]]
    per_komp = {c: [r for r in resep if r["komponen"] == c] for c in KOMPONEN}
    return bahan, per_komp


class Evaluator:
    def __init__(self, cfg, per_komp):
        self.K = per_komp
        self.B = float(cfg["harga_per_porsi"])
        self.T = {k: (v["min"], v["maks"]) for k, v in cfg["target_gizi"].items()}
        self.w = cfg["bobot"]
        self.pi_g = cfg["penalti_kelompok"]
        self.pi_rep = {int(k): v for k, v in cfg["penalti_ulang"].items()}
        # penalti antarminggu (opsi menu ke-2 dst.): resep yang sudah dipakai di minggu sebelumnya
        self.w_W = cfg["bobot"].get("w_W", 2)
        self.pakai_sebelumnya = {}      # id resep -> jumlah kemunculan di minggu sebelumnya
        self.hari_sebelumnya = set()    # kombinasi (hewani, nabati, sayur) yang sudah pernah disajikan
        # "kuadrat" (default proposal) atau "linear" (pembanding pada eksperimen tambahan)
        self.pangkat = 1 if cfg.get("bentuk_penalti", "kuadrat") == "linear" else 2

    def menu(self, krom):
        return [[self.K[c][krom[5 * d + i]] for i, c in enumerate(KOMPONEN)] for d in range(5)]

    def rinci(self, krom):
        w = self.w; m = self.menu(krom); F = 0.0; hari = []
        for d, isi in enumerate(m):
            C = sum(r["biaya"] for r in isi)
            N = {k: sum(r["gizi"][k] for r in isi) for k in GIZI}
            e = self.pangkat
            pg = sum(max(0, (lo - N[k]) / lo) ** e for k, (lo, hi) in self.T.items() if lo)
            pu = sum(max(0, (N[k] - hi) / hi) ** e for k, (lo, hi) in self.T.items() if hi)
            pb = max(0, (C - self.B) / self.B) ** e
            lab = {}
            for r in isi:
                for l in r["label"]: lab[l] = lab.get(l, 0) + 1
            vmc = sum(max(0, n - 1) * self.pi_g.get(l, 0) for l, n in lab.items())
            F += C / self.B + w["w_G"] * pg + w["w_U"] * pu + w["w_B"] * pb + w["w_M"] * vmc
            hari.append(dict(biaya=C, gizi=N, vmc=vmc))
        # pengulangan bahan utama antarhari (hewani, nabati, sayur)
        R = 0.0
        for i, c in enumerate(KOMPONEN):
            if c not in ("hewani", "nabati", "sayur"): continue
            terakhir = {}
            for d in range(5):
                u = m[d][i]["bahan_utama"]
                if u in terakhir: R += self.pi_rep.get(d - terakhir[u], 0)
                terakhir[u] = d
        # variasi mingguan: resep non-pokok maks 2 kali
        hit = {}
        for d in range(5):
            for i, c in enumerate(KOMPONEN):
                if c != "pokok": hit[m[d][i]["id"]] = hit.get(m[d][i]["id"], 0) + 1
        V = sum(max(0, n - 2) for n in hit.values())
        F += w["w_V"] * V + w["w_R"] * R
        # variasi antarminggu: resep yang sudah muncul di minggu sebelumnya dan hari yang sama persis
        Wm = 0.0
        if self.pakai_sebelumnya or self.hari_sebelumnya:
            for isi in m:
                Wm += sum(self.pakai_sebelumnya.get(r["id"], 0) for r in isi if r["komponen"] != "pokok") / 5
                if tuple(r["id"] for r in isi[1:4]) in self.hari_sebelumnya: Wm += 3
            F += self.w_W * Wm
        return dict(F=F, fitness=1 / (1 + F), hari=hari, R=R, V=V, W=Wm, menu=m)

    def catat_minggu(self, krom):
        """Simpan menu satu minggu agar minggu berikutnya memakai resep dan kombinasi lain."""
        for isi in self.menu(krom):
            for r in isi:
                if r["komponen"] != "pokok": self.pakai_sebelumnya[r["id"]] = self.pakai_sebelumnya.get(r["id"], 0) + 1
            self.hari_sebelumnya.add(tuple(r["id"] for r in isi[1:4]))

    def fitness(self, krom):
        return self.rinci(krom)["fitness"]

    def metrik(self, krom):
        """Metrik evaluasi Bab IV, tidak bergantung pada bentuk penalti."""
        h = self.rinci(krom); m = h["menu"]
        layak = 0; pelanggaran = 0.0; penuhi = {k: 0.0 for k in GIZI}
        for d in h["hari"]:
            v = max(0, (d["biaya"] - self.B) / self.B)
            for k, (lo, hi) in self.T.items():
                if lo:
                    v += max(0, (lo - d["gizi"][k]) / lo); penuhi[k] += min(1.0, d["gizi"][k] / lo) * 100 / 5
                if hi: v += max(0, (d["gizi"][k] - hi) / hi)
            pelanggaran += v; layak += v == 0
        beda = len({r["id"] for isi in m for r in isi if r["komponen"] != "pokok"})
        out = dict(F=h["F"], fitness=h["fitness"], biaya_rata=sum(d["biaya"] for d in h["hari"]) / 5,
                   hari_layak=layak, skor_pelanggaran=pelanggaran, resep_berbeda=beda,
                   vMC=sum(d["vmc"] for d in h["hari"]), R=h["R"], V=h["V"],
                   menu=" / ".join(", ".join(r["nama"] for r in isi) for isi in m))
        out.update({"penuhi_" + k: v for k, v in penuhi.items()})
        return out


def susun_beberapa_minggu(cfg, ev, n_minggu=5, log=False):
    """Menyusun n_minggu opsi menu berurutan; tiap minggu dihukum bila mengulang resep atau
    kombinasi harian dari minggu sebelumnya, sehingga setiap opsi berbeda."""
    hasil = []
    seed0 = cfg["ga"]["seed"]
    for w in range(n_minggu):
        cfg["ga"]["seed"] = seed0 + w
        krom, riwayat = jalankan_ga(cfg, ev, log=log)
        hasil.append(dict(krom=krom, riwayat=riwayat, rinci=ev.rinci(krom), metrik=ev.metrik(krom)))
        ev.catat_minggu(krom)
    cfg["ga"]["seed"] = seed0
    return hasil


def random_search(cfg, ev, n_evaluasi):
    """Acuan sederhana: menu acak sebanyak n_evaluasi, ambil yang terbaik."""
    rnd = random.Random(cfg["ga"]["seed"])
    ukuran = [len(ev.K[c]) for c in KOMPONEN] * 5
    best, bf = None, -1
    for _ in range(n_evaluasi):
        x = [rnd.randrange(n) for n in ukuran]; f = ev.fitness(x)
        if f > bf: best, bf = x, f
    return best


def jalankan_ga(cfg, ev, log=True):
    g = cfg["ga"]; rnd = random.Random(g["seed"])
    ukuran = [len(ev.K[c]) for c in KOMPONEN] * 5
    acak = lambda: [rnd.randrange(n) for n in ukuran]
    pop = [acak() for _ in range(g["populasi"])]
    fit = [ev.fitness(x) for x in pop]
    riwayat = []; terbaik = max(fit); stagnan = 0
    for gen in range(g["generasi"]):
        urut = sorted(range(len(pop)), key=lambda i: -fit[i])
        anak = [pop[i][:] for i in urut[:g["elitisme"]]]
        def pilih():
            ikut = rnd.sample(range(len(pop)), g["tournament_k"])
            return pop[max(ikut, key=lambda i: fit[i])]
        while len(anak) < g["populasi"]:
            a, b = pilih()[:], pilih()[:]
            if rnd.random() < g["p_crossover"]:
                if g["jenis_crossover"] == "per_hari":
                    for d in range(5):
                        if rnd.random() < 0.5:
                            a[5*d:5*d+5], b[5*d:5*d+5] = b[5*d:5*d+5], a[5*d:5*d+5]
                else:  # per_gen
                    for j in range(25):
                        if rnd.random() < 0.5: a[j], b[j] = b[j], a[j]
            for x in (a, b):
                for j in range(25):
                    if rnd.random() < g["p_mutasi"]: x[j] = rnd.randrange(ukuran[j])
                anak.append(x)
        pop = anak[:g["populasi"]]
        fit = [ev.fitness(x) for x in pop]
        best = max(fit); riwayat.append((gen + 1, best, sum(fit) / len(fit)))
        if best - terbaik < g["epsilon"]: stagnan += 1
        else: stagnan = 0
        terbaik = max(terbaik, best)
        if log and (gen + 1) % 25 == 0:
            print(f"  generasi {gen+1:3d}  fitness terbaik {best:.4f}  rata-rata {riwayat[-1][2]:.4f}")
        if stagnan >= g["henti_tanpa_perbaikan"]:
            if log: print(f"  berhenti di generasi {gen+1}: {stagnan} generasi tanpa perbaikan")
            break
    i = max(range(len(pop)), key=lambda i: fit[i])
    return pop[i], riwayat


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default=os.path.join(HERE, "config_default.json"))
    ap.add_argument("--porsi", type=int, help="jumlah porsi per hari")
    ap.add_argument("--harga", type=float, help="harga (anggaran bahan baku) per porsi, Rp")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--keluaran", default=os.path.join(HERE, "hasil"))
    a = ap.parse_args()
    cfg = json.load(open(a.config, encoding="utf-8"))
    if a.porsi: cfg["jumlah_porsi"] = a.porsi
    if a.harga: cfg["harga_per_porsi"] = a.harga
    if a.seed is not None: cfg["ga"]["seed"] = a.seed
    fp = cfg.get("faktor_porsi", "auto")
    faktor = round(cfg["target_gizi"]["energi"]["min"] / ENERGI_ACUAN, 2) if fp == "auto" else float(fp)

    print(f"Input: {cfg['jumlah_porsi']} porsi/hari, anggaran Rp{cfg['harga_per_porsi']:,.0f}/porsi, faktor porsi {faktor}")
    bahan, per_komp = muat_data(faktor)
    ev = Evaluator(cfg, per_komp)
    t0 = time.time()
    krom, riwayat = jalankan_ga(cfg, ev)
    hasil = ev.rinci(krom)
    print(f"Selesai dalam {time.time()-t0:.1f} detik. Fitness {hasil['fitness']:.4f} (F = {hasil['F']:.2f})\n")

    os.makedirs(a.keluaran, exist_ok=True)
    n = cfg["jumlah_porsi"]; label_gizi = list(GIZI)
    # 1) menu + status gizi per hari
    with open(os.path.join(a.keluaran, "menu_terbaik.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["hari"] + [NAMA_KOMPONEN[c] for c in KOMPONEN] + ["biaya_per_porsi", "biaya_total"] + label_gizi + ["target_tidak_terpenuhi"])
        for d in range(5):
            h = hasil["hari"][d]; gagal = []
            for k, (lo, hi) in ev.T.items():
                if lo and h["gizi"][k] < lo: gagal.append(f"{k} kurang")
                if hi and h["gizi"][k] > hi: gagal.append(f"{k} lebih")
            if h["biaya"] > ev.B: gagal.append("biaya lewat")
            w.writerow([HARI[d]] + [r["nama"] for r in hasil["menu"][d]] + [round(h["biaya"]), round(h["biaya"] * n)]
                       + [round(h["gizi"][k], 1) for k in label_gizi] + ["; ".join(gagal) or "-"])
            print(f"{HARI[d]:7} " + " | ".join(r["nama"] for r in hasil["menu"][d]))
            print(f"        Rp{h['biaya']:,.0f}/porsi (total Rp{h['biaya']*n:,.0f})  " +
                  "  ".join(f"{k} {h['gizi'][k]:.1f}" for k in label_gizi) + f"  -> {'; '.join(gagal) or 'semua target terpenuhi'}")
    # 2) daftar belanja seminggu (berat beli = berat BDD / BDD)
    belanja = {}
    for isi in hasil["menu"]:
        for r in isi:
            for bid, g in r["komposisi"]:
                belanja[bid] = belanja.get(bid, 0) + g / (float(bahan[bid]["bdd_persen"]) / 100)
    with open(os.path.join(a.keluaran, "daftar_belanja_mingguan.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["bahan", "berat_beli_kg", "harga_per_kg", "perkiraan_biaya", "sumber_harga"])
        for bid, g in sorted(belanja.items(), key=lambda x: -x[1]):
            kg = g * n / 1000; b = bahan[bid]
            w.writerow([b["nama"], round(kg, 1), b["harga_per_kg"], round(kg * float(b["harga_per_kg"])), b["sumber_harga"]])
    # 3) kurva konvergensi
    with open(os.path.join(a.keluaran, "konvergensi.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["generasi", "fitness_terbaik", "fitness_rata_rata"]); w.writerows(riwayat)
    total = sum(h["biaya"] for h in hasil["hari"])
    print(f"\nRata-rata Rp{total/5:,.0f}/porsi; total seminggu untuk {n} porsi/hari: Rp{total*n:,.0f}")
    print(f"Penalti variasi V = {hasil['V']}, pengulangan R = {hasil['R']}")
    print(f"File hasil: {os.path.abspath(a.keluaran)}")


if __name__ == "__main__":
    main()
