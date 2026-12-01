"""
Membangun docs/assets/js/data.js dari dataset CSV dan hasil eksperimen,
agar website statis (GitHub Pages) bisa berjalan tanpa server dan tanpa fetch.

    python web_build/build_data.py
"""
import csv, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "proposal_pdf", "dataset")
GA = os.path.join(ROOT, "kode_ga")
OUT = os.path.join(ROOT, "docs", "assets", "js", "data.js")


def baca(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def angka(x):
    try:
        v = float(x)
        return int(v) if v.is_integer() else round(v, 4)
    except (TypeError, ValueError):
        return None


bahan = []
for b in baca(os.path.join(DATA, "bahan.csv")):
    bahan.append(dict(
        id=b["id"], nama=b["nama"], tkpi=b["kode_tkpi"], nama_tkpi=b["nama_tkpi"],
        harga_kg=angka(b["harga_per_kg"]), n_obs=angka(b["n_obs_harga"]), sumber=b["sumber_harga"],
        bdd=angka(b["bdd_persen"]), harga_g_bdd=angka(b["harga_per_g_bdd"]),
        gizi=dict(energi=angka(b["energi_per100g"]), protein=angka(b["protein_per100g"]),
                  lemak=angka(b["lemak_per100g"]), karbohidrat=angka(b["kh_per100g"]),
                  serat=angka(b["serat_per100g"]), zat_besi=angka(b["besi_per100g"]),
                  kalsium=angka(b["kalsium_per100g"])),
        catatan=b.get("catatan", "")))

komp = {}
for r in baca(os.path.join(DATA, "resep_bahan.csv")):
    komp.setdefault(r["id_resep"], []).append([r["id_bahan"], angka(r["gram_bdd"])])

resep = []
for r in baca(os.path.join(DATA, "resep.csv")):
    resep.append(dict(
        id=r["id"], nama=r["nama"], komponen=r["komponen"], bahan_utama=r["bahan_utama"],
        cara=r["cara_masak"], label=[x for x in r["label_kelompok"].split(";") if x],
        bumbu=angka(r["biaya_bumbu"]), sumber_bumbu=r["sumber_bumbu"], sumber_resep=r["sumber_resep"],
        komposisi=komp[r["id"]]))

harga = [dict(b=r["id_bahan"], p=r["pasar"], w=r["wilayah"], t=r["tanggal"], h=angka(r["harga_per_kg"]), n=angka(r["n_obs"]))
         for r in baca(os.path.join(DATA, "harga_pasar.csv"))]

preset = {}
for key, fn in (("kelas1_3", "config_default.json"), ("kelas4_6", "config_kelas4_6.json")):
    with open(os.path.join(GA, fn), encoding="utf-8") as f:
        preset[key] = json.load(f)

EKS = os.path.join(GA, "hasil_eksperimen")
kol = ["kelompok", "eksperimen", "konfigurasi", "n", "F_rata", "F_sd", "biaya_rata_rata", "biaya_rata_sd",
       "hari_layak_rata", "hari_layak_sd", "skor_pelanggaran_rata", "resep_berbeda_rata", "R_rata",
       "generasi_total_rata", "waktu_detik_rata"]
ringkasan = [{k: (r[k] if k in ("kelompok", "eksperimen", "konfigurasi") else angka(r[k])) for k in kol}
             for r in baca(os.path.join(EKS, "ringkasan.csv"))]
uji = [{k: (angka(v) if k not in ("kelompok", "eksperimen", "A", "B", "metrik", "signifikan") else v) for k, v in r.items()}
       for r in baca(os.path.join(EKS, "uji_mann_whitney.csv"))]
konv = {}
for r in baca(os.path.join(EKS, "konvergensi_rata.csv")):
    konv.setdefault(r["kelompok"], []).append(angka(r["fitness_terbaik_rata"]))

data = dict(bahan=bahan, resep=resep, harga=harga, preset=preset,
            eksperimen=dict(ringkasan=ringkasan, uji=uji, konvergensi=konv))
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    f.write("/* Dibuat otomatis oleh web_build/build_data.py. Jangan diedit manual. */\n")
    f.write("window.MBG_DATA = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n")
print(f"{OUT}: {len(bahan)} bahan, {len(resep)} resep, {len(harga)} harga pasar, {os.path.getsize(OUT)/1024:.0f} KB")
