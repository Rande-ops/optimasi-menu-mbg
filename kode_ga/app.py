"""
Dashboard prototipe optimasi menu MBG dengan Genetic Algorithm.

Jalankan dari folder kode_ga (agar tema di .streamlit/config.toml terbaca):
    pip install -r requirements.txt
    streamlit run app.py

Foto hidangan (opsional): simpan sebagai images/resep/<ID>.jpg (atau .png/.webp), misalnya images/resep/N01.jpg
untuk Tempe bacem. Hidangan tanpa foto ditampilkan sebagai sekat ompreng berwarna.
"""
import base64, copy, html, json, os, time

import altair as alt
import pandas as pd
import streamlit as st

import ga_menu as G

HERE = os.path.dirname(os.path.abspath(__file__))
FOTO = os.path.join(HERE, "images", "resep")
PRESET = {"SD kelas 1-3 (7-9 tahun)": "config_default.json", "SD kelas 4-6 (10-12 tahun)": "config_kelas4_6.json"}
LABEL_GIZI = {"energi": "Energi (kkal)", "protein": "Protein (g)", "lemak": "Lemak (g)", "karbohidrat": "Karbohidrat (g)",
              "serat": "Serat (g)", "zat_besi": "Zat besi (mg)", "kalsium": "Kalsium (mg)"}
BANTU_GIZI = {
    "energi": "Tenaga untuk belajar dan bermain. Ada batas atas agar porsi tidak berlebihan.",
    "protein": "Zat pembangun tubuh, dari lauk seperti telur, ikan, ayam, tempe, dan tahu.",
    "lemak": "Sumber tenaga cadangan. Dibatasi agar menu tidak terlalu berminyak.",
    "karbohidrat": "Sumber tenaga utama, terutama dari nasi, jagung, singkong, atau ubi.",
    "serat": "Membantu pencernaan; banyak di sayur, buah, dan kacang-kacangan.",
    "zat_besi": "Mencegah anemia (kurang darah) agar anak tidak mudah lelah.",
    "kalsium": "Untuk tulang dan gigi; banyak di teri, tahu, tempe, dan sayur hijau.",
}
SEMUA = "Semua pasar (median 10 pasar)"
# warna komponen menu: posisi sekat dan label nama selalu ikut, jadi warna tidak bekerja sendirian
KOMP_WARNA = {"pokok": "#C99000", "hewani": "#C2412D", "nabati": "#9B59C9", "sayur": "#2F8A2F", "buah": "#2A78D6"}
HARI_WARNA = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4"]  # urutan tetap Senin..Jumat
WARNA = {"hijau": "background-color:#dcf1e3;color:#14532d", "kuning": "background-color:#fdf1c4;color:#6b4708",
         "merah": "background-color:#f9dcdc;color:#7f1d1d"}
# foto di sekat ompreng; False = blok warna + nama saja (tampilan seragam selama foto 63 resep belum lengkap)
FOTO_OMPRENG = False

st.set_page_config(page_title="Menu MBG", page_icon="🍱", layout="wide")

st.html("""
<style>
:root { --merah: #C8102E; --merah-tua: #A50D26; --putih: #FFFFFF; --kertas: #FFFDF8; --krem: #FBF1E6;
        --garis: #EADFD2; --tinta: #1E2330; --tinta-2: #545B6B; }
[data-testid="stMetricValue"], .angka { font-variant-numeric: tabular-nums; }
.block-container { padding-top: 3.6rem; max-width: 1320px; }

/* judul bagian: bendera kecil merah putih di depan setiap h3 */
h3::before { content: ""; display: inline-block; width: 9px; height: .95em; margin-right: 10px; vertical-align: -1px;
  background: linear-gradient(var(--merah) 50%, var(--putih) 50%); border: 1px solid var(--garis); border-radius: 2px; }

/* sidebar: pita merah putih di atas */
[data-testid="stSidebar"] { border-right: 1px solid var(--garis); }
[data-testid="stSidebar"] > div:first-child { background:
  linear-gradient(var(--merah), var(--merah)) top / 100% 6px no-repeat,
  linear-gradient(var(--putih), var(--putih)) 0 6px / 100% 6px no-repeat, var(--putih); }
[data-testid="stMetric"] { background: var(--putih); }

/* banner: merah dengan motif kawung putih tipis */
.hero { position: relative; overflow: hidden; border-radius: 22px; padding: 26px 30px 24px; margin-bottom: 6px; color: #fff;
  background-color: var(--merah);
  background-image: url("data:image/svg+xml;utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' width='56' height='56' viewBox='0 0 56 56'%3E%3Cg fill='none' stroke='white' stroke-width='1.3' opacity='.17'%3E%3Cellipse cx='28' cy='13' rx='7.5' ry='11.5'/%3E%3Cellipse cx='28' cy='43' rx='7.5' ry='11.5'/%3E%3Cellipse cx='13' cy='28' rx='11.5' ry='7.5'/%3E%3Cellipse cx='43' cy='28' rx='11.5' ry='7.5'/%3E%3Ccircle cx='28' cy='28' r='2.4' fill='white'/%3E%3Ccircle cx='0' cy='0' r='2.4' fill='white'/%3E%3Ccircle cx='56' cy='56' r='2.4' fill='white'/%3E%3C/g%3E%3C/svg%3E");
  display: flex; flex-wrap: wrap; gap: 18px 32px; align-items: flex-end; justify-content: space-between; }
.hero-isi { max-width: 760px; position: relative; }
.hero .alis { display: inline-block; font-size: .78rem; font-weight: 800; letter-spacing: .06em; text-transform: uppercase;
  background: rgba(255,255,255,.16); border: 1px solid rgba(255,255,255,.35); padding: 3px 10px; border-radius: 999px; }
.hero h1 { font-family: 'Baloo 2', Nunito, sans-serif; color: #fff; font-size: clamp(1.9rem, 4vw, 2.8rem); line-height: 1.05;
  margin: 10px 0 6px; padding: 0; font-weight: 800; letter-spacing: -.01em; }
.hero p { margin: 0 0 8px; font-size: 1rem; line-height: 1.5; color: #FFE9EC; }
.hero-angka { display: flex; gap: 10px; position: relative; margin-bottom: 8px; }
.hero-angka div { background: var(--putih); color: var(--tinta); border-radius: 14px; padding: 8px 14px; min-width: 78px; text-align: center;
  box-shadow: 0 6px 14px -8px rgba(80,10,20,.55); }
.hero-angka b { display: block; font-family: 'Baloo 2', Nunito, sans-serif; font-size: 1.55rem; line-height: 1.1; color: var(--merah); }
.hero-angka span { font-size: .75rem; font-weight: 700; color: var(--tinta-2); }

/* ompreng: nampan stainless 5 sekat */
.minggu { display: grid; grid-template-columns: repeat(auto-fit, minmax(168px, 1fr)); gap: 14px; margin: 6px 0 4px; }
.hari h4 { margin: 0 0 6px; font-size: 1rem; font-weight: 800; color: var(--tinta); display: flex; justify-content: space-between;
  font-family: 'Baloo 2', Nunito, sans-serif; }
.hari h4 span { font-weight: 600; color: var(--tinta-2); font-variant-numeric: tabular-nums; font-family: Nunito, sans-serif; font-size: .9rem; }
.ompreng { aspect-ratio: 1 / 1.08; padding: 8px; border-radius: 18px; display: grid; gap: 7px;
  grid-template-columns: 1.15fr 1fr; grid-template-rows: 1fr 1fr 1fr;
  grid-template-areas: "pokok hewani" "pokok nabati" "sayur buah";
  background: linear-gradient(145deg, #f4f6f7 0%, #cfd6da 55%, #e6eaec 100%);
  box-shadow: inset 0 1px 0 #fff, inset 0 -2px 3px rgba(60,75,85,.25), 0 6px 14px -8px rgba(30,45,55,.45); }
.sekat { border-radius: 10px; padding: 5px 7px; display: flex; flex-direction: column; justify-content: flex-end;
  background-size: cover; background-position: center; position: relative; overflow: hidden;
  box-shadow: inset 0 2px 4px rgba(40,55,65,.28); border-top: 4px solid var(--k); background-color: var(--t); }
.sekat b { font-size: .78rem; line-height: 1.15; color: var(--tinta); font-weight: 800;
  display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; }
.sekat i { font-style: normal; font-size: .66rem; color: var(--tinta-2); }
.sekat.foto b, .sekat.foto i { color: #fff; text-shadow: 0 1px 2px rgba(0,0,0,.6); }
.sekat.foto::before { content: ""; position: absolute; inset: 0; background: linear-gradient(to top, rgba(0,0,0,.65), rgba(0,0,0,0) 65%); }
.sekat.foto b, .sekat.foto i { position: relative; }
.status { margin-top: 7px; font-size: .8rem; font-weight: 600; line-height: 1.3; padding: 5px 9px; border-radius: 8px; }
.status.ok { background: #dcf1e3; color: #14532d; }
.status.warn { background: #fdf1c4; color: #6b4708; }
.legenda { display: flex; flex-wrap: wrap; gap: 14px; font-size: .82rem; font-weight: 600; color: var(--tinta-2); margin: 2px 0 10px; }
.legenda span::before { content: ""; display: inline-block; width: 10px; height: 10px; border-radius: 3px;
  background: var(--k); margin-right: 6px; vertical-align: -1px; }
.petunjuk { font-size: .82rem; color: var(--tinta-2); background: var(--krem); border: 1px dashed var(--garis);
  border-radius: 10px; padding: 6px 12px; margin: 0 0 8px; display: inline-block; }
@media (prefers-reduced-motion: no-preference) { .ompreng { animation: muncul .45s ease-out both; } }
@keyframes muncul { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: none; } }
@media (max-width: 640px) { .hero { padding: 20px 18px 22px; } .hero-angka div { min-width: 64px; padding: 6px 10px; } }
</style>
""")


# ------------------------------------------------------------------ data
@st.cache_data
def baca_config(nama):
    with open(os.path.join(HERE, nama), encoding="utf-8") as f:
        return json.load(f)


@st.cache_data
def baca_dataset():
    return {n: pd.read_csv(os.path.join(G.DATA, n)) for n in
            ["bahan.csv", "resep.csv", "resep_bahan.csv", "resep_ringkasan.csv", "harga_pasar.csv"]}


@st.cache_data
def foto_resep(rid):
    for ext, mime in (("jpg", "jpeg"), ("jpeg", "jpeg"), ("png", "png"), ("webp", "webp")):
        p = os.path.join(FOTO, f"{rid}.{ext}")
        if os.path.exists(p):
            with open(p, "rb") as f:
                return f"data:image/{mime};base64," + base64.b64encode(f.read()).decode()
    return None


def rp(x):
    return "Rp" + f"{x:,.0f}".replace(",", ".")


def tint(hexc, t=0.82):
    r, g, b = (int(hexc[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02x%02x%02x" % tuple(int(c + (255 - c) * t) for c in (r, g, b))


def tabel(df, pin=None, **kw):
    """st.dataframe lebar penuh; kolom pertama (atau `pin`) dibekukan. Baris judul tetap terlihat saat digulir."""
    data = df.data if hasattr(df, "data") else df
    pin = pin or data.columns[0]
    st.dataframe(df, width="stretch", hide_index=True, column_config={pin: st.column_config.Column(pinned=True)}, **kw)


def ompreng_html(menu_hari, judul, kanan, status=None):
    sekat = []
    for r in menu_hari:
        c = r["komponen"]; f = foto_resep(r["id"]) if FOTO_OMPRENG else None
        gaya = f"--k:{KOMP_WARNA[c]};--t:{tint(KOMP_WARNA[c])};" + (f"background-image:url('{f}');" if f else "")
        sekat.append(f'<div class="sekat{" foto" if f else ""}" style="grid-area:{c};{gaya}" title="{html.escape(r["nama"])}">'
                     f'<b>{html.escape(r["nama"])}</b></div>')
    st_html = ""
    if status is not None:
        st_html = ('<div class="status ok">✓ Semua target terpenuhi</div>' if not status
                   else f'<div class="status warn">⚠ {html.escape(", ".join(status))}</div>')
    return f'<div class="hari"><h4>{judul}<span>{kanan}</span></h4><div class="ompreng">{"".join(sekat)}</div>{st_html}</div>'


LEGENDA = '<div class="legenda">' + "".join(f'<span style="--k:{KOMP_WARNA[c]}">{G.NAMA_KOMPONEN[c]}</span>' for c in G.KOMPONEN) + "</div>"

D = baca_dataset()
hp = D["harga_pasar.csv"]
daftar_pasar = hp[["pasar", "wilayah"]].drop_duplicates().sort_values(["wilayah", "pasar"])
LABEL_PASAR = {SEMUA: SEMUA, **{r.pasar: f"{r.pasar} ({r.wilayah.replace('Kabupaten ', '')})" for r in daftar_pasar.itertuples()}}

# ------------------------------------------------------------------ input
with st.sidebar:
    st.header("Atur menu")
    st.caption("Belum yakin? Biarkan nilai default. Arahkan kursor ke ikon ⓘ atau buka tab **Panduan**.")
    preset = st.selectbox("Kelompok penerima", list(PRESET),
                          help="Menentukan nilai awal anggaran dan target gizi. Anak kelas 4-6 butuh porsi dan gizi lebih besar.")
    base = baca_config(PRESET[preset])
    k = PRESET[preset]

    pasar = st.selectbox("Pasar sumber harga", list(LABEL_PASAR), format_func=LABEL_PASAR.get,
                         help="Harga bahan diambil dari pasar ini. 'Semua pasar' memakai harga tengah (median) dari 10 pasar. "
                              "Bahan yang tidak dijual di pasar terpilih memakai harga median semua pasar.")
    porsi = st.number_input("Jumlah porsi per hari", 1, 100000, int(base["jumlah_porsi"]), 100, key=k + "porsi",
                            help="Berapa anak yang diberi makan setiap hari. Hanya memengaruhi total belanja, bukan isi menu. "
                                 "Default 3.000 = kapasitas satu dapur SPPG menurut BGN.")
    harga = st.number_input("Anggaran bahan per porsi (Rp)", 1000, 50000, int(base["harga_per_porsi"]), 500, key=k + "harga",
                            help="Batas uang belanja bahan untuk satu piring. Default dari BGN: Rp8.000 (kelas 1-3) "
                                 "dan Rp10.000 (kelas 4-6), di luar biaya operasional.")

    with st.expander("Target gizi per porsi"):
        st.caption("Min = paling sedikit, maks = paling banyak; kosongkan maks bila tidak ada batas atas. "
                   "Default = 30-35% kebutuhan harian (AKG), karena makan siang kira-kira sepertiga makan sehari.")
        target = {}
        for g, lab in LABEL_GIZI.items():
            t = base["target_gizi"][g]
            c1, c2 = st.columns(2)
            lo = c1.number_input(f"{lab} min", 0.0, 5000.0, float(t["min"]), key=k + g + "min", help=BANTU_GIZI[g])
            hi = c2.number_input("maks", 0.0, 5000.0, None if t["maks"] is None else float(t["maks"]), key=k + g + "max")
            target[g] = {"min": lo, "maks": hi, "satuan": t["satuan"]}

    with st.expander("Pengaturan GA (lanjutan)"):
        n_opsi = st.slider("Jumlah opsi menu mingguan", 1, 5, 5,
                           help="Berapa minggu menu berbeda yang disusun. Setiap minggu diusahakan memakai resep dan "
                                "kombinasi harian yang berbeda dari minggu sebelumnya.")
        w_W = st.slider("Keragaman antarminggu", 0.0, 4.0, 0.5, 0.5,
                        help="Seberapa keras komputer menghindari resep yang sudah dipakai minggu sebelumnya. "
                             "Makin besar makin beragam, tetapi bisa sedikit lebih mahal atau kurang pas gizinya.")
        bentuk = st.radio("Cara menghukum pelanggaran", ["linear", "kuadrat"], horizontal=True,
                          help="Linear: setiap kekurangan, sekecil apa pun, dihukum sebanding. Kuadrat: kekurangan kecil "
                               "hampir diabaikan, kekurangan besar dihukum sangat berat. Hasil eksperimen: linear lebih "
                               "sering memenuhi semua target.")
        pop = st.select_slider("Ukuran populasi", [50, 100, 200], base["ga"]["populasi"],
                               help="Jumlah calon menu yang diuji bersamaan di setiap putaran. Lebih banyak = lebih teliti tetapi lebih lambat.")
        gen = st.slider("Generasi maksimum", 50, 500, base["ga"]["generasi"], 50,
                        help="Batas jumlah putaran perbaikan. Komputer berhenti lebih awal bila 50 putaran berturut-turut tidak ada perbaikan.")
        pm = st.select_slider("Laju mutasi", [0.01, 0.04, 0.1, 0.3], base["ga"]["p_mutasi"],
                              help="Peluang satu hidangan diganti acak, agar muncul ide menu baru. Terlalu tinggi (0,3) membuat hasil acak-acakan.")
        pc = st.select_slider("Laju crossover", [0.6, 0.7, 0.8, 0.95], base["ga"]["p_crossover"],
                              help="Peluang dua menu yang bagus 'dikawinkan': sebagian hari diambil dari menu A, sisanya dari menu B.")
        seed = st.number_input("Seed", 0, 10000, base["ga"]["seed"],
                               help="Angka awal pengacak. Seed sama + input sama = hasil sama, sehingga bisa diulang.")

    jalan = st.button("Susun menu", type="primary", width="stretch")


# ------------------------------------------------------------------ proses
def susun_cfg():
    cfg = copy.deepcopy(base)
    cfg.update(jumlah_porsi=porsi, harga_per_porsi=harga, target_gizi=target, bentuk_penalti=bentuk)
    cfg["ga"].update(populasi=pop, generasi=gen, p_mutasi=pm, p_crossover=pc, seed=int(seed))
    cfg["bobot"]["w_W"] = w_W
    return cfg


def optimasi(cfg, nama_pasar, n):
    emin = cfg["target_gizi"]["energi"]["min"]
    faktor = round(emin / G.ENERGI_ACUAN, 2) if emin else 1.0
    bahan, pk = G.muat_data(faktor, pasar=None if nama_pasar == SEMUA else nama_pasar)
    ev = G.Evaluator(cfg, pk)
    t0 = time.time()
    opsi = G.susun_beberapa_minggu(cfg, ev, n)
    return dict(cfg=cfg, pasar=nama_pasar, faktor=faktor, bahan=bahan, ev=ev, opsi=opsi, waktu=time.time() - t0)


@st.cache_data
def biaya_per_pasar(krom, faktor):
    """Biaya rata-rata per porsi untuk menu yang sama bila semua bahan dibeli di tiap pasar."""
    out = []
    for p in daftar_pasar.itertuples():
        _, pk = G.muat_data(faktor, pasar=p.pasar)
        m = [[pk[c][krom[5 * d + i]] for i, c in enumerate(G.KOMPONEN)] for d in range(5)]
        out.append(dict(pasar=p.pasar, wilayah=p.wilayah, biaya=sum(r["biaya"] for isi in m for r in isi) / 5))
    return pd.DataFrame(out)


if jalan:
    with st.spinner(f"Menyusun {n_opsi} opsi menu mingguan..."):
        st.session_state["hasil"] = optimasi(susun_cfg(), pasar, n_opsi)


def status_hari(ev, d):
    gagal = [f"{LABEL_GIZI[g].split(' (')[0].lower()} kurang" for g, (lo, hi) in ev.T.items() if lo and d["gizi"][g] < lo]
    gagal += [f"{LABEL_GIZI[g].split(' (')[0].lower()} lebih" for g, (lo, hi) in ev.T.items() if hi and d["gizi"][g] > hi]
    if d["biaya"] > ev.B: gagal.append("biaya lewat")
    return gagal


def warna_gizi(nilai, lo, hi):
    """hijau = sesuai target; kuning = meleset ≤10%; merah = meleset >10%."""
    if lo and nilai < lo:
        return "kuning" if nilai >= 0.9 * lo else "merah"
    if hi and nilai > hi:
        return "kuning" if nilai <= 1.1 * hi else "merah"
    return "hijau"


def daftar_belanja(R, bahan, n):
    b = {}
    for isi in R["menu"]:
        for r in isi:
            for bid, g in r["komposisi"]:
                b[bid] = b.get(bid, 0) + g / (float(bahan[bid]["bdd_persen"]) / 100)
    return pd.DataFrame([{"Bahan": bahan[i]["nama"], "Berat beli (kg)": round(g * n / 1000, 1),
                          "Harga per kg": rp(float(bahan[i]["harga_per_kg"])),
                          "Perkiraan biaya": rp(g * n / 1000 * float(bahan[i]["harga_per_kg"])),
                          "Sumber harga (pasar)": bahan[i]["sumber_harga_tampil"]}
                         for i, g in sorted(b.items(), key=lambda x: -x[1])])


def resep_menu(R, bahan, n, label_opsi, faktor):
    rows = []
    for d, isi in enumerate(R["menu"]):
        for i, r in enumerate(isi):
            for bid, g in r["komposisi"]:
                beli = g / (float(bahan[bid]["bdd_persen"]) / 100)
                rows.append({"Opsi": label_opsi, "Hari": G.HARI[d], "Komponen": G.NAMA_KOMPONEN[G.KOMPONEN[i]],
                             "Resep": r["nama"], "Cara masak": r["cara_masak"], "Bahan": bahan[bid]["nama"],
                             "Berat bersih per porsi (g)": round(g, 1), "Berat beli per porsi (g)": round(beli, 1),
                             f"Total beli untuk {n} porsi (kg)": round(beli * n / 1000, 2),
                             "Biaya bumbu per porsi (Rp)": round(float(r["biaya_bumbu"]) * faktor)})
    return pd.DataFrame(rows)


TINTA, KERTAS = "#1E2330", "#FFFDF8"
SATUAN = {g: lab.split("(")[1].rstrip(")") for g, lab in LABEL_GIZI.items()}
URUT_GIZI = [lab.split(" (")[0] for lab in LABEL_GIZI.values()]
LABEL_RP = "replace(format(datum.value, ',.0f'), /,/g, '.')"  # 8,000 -> 8.000


def nama_gizi(g):
    return LABEL_GIZI[g].split(" (")[0]


def teks_target(lo, hi, sat):
    return f"{lo:g} – {hi:g} {sat}" if hi else f"≥ {lo:g} {sat}"


def garis_anggaran(nilai, sumbu):
    """Garis ambang anggaran per porsi beserta labelnya; memakai warna tinta, bukan warna status."""
    df = pd.DataFrame({"v": [nilai], "t": [f"Anggaran {rp(nilai)}"]})
    if sumbu == "y":
        g = alt.Chart(df).mark_rule(strokeDash=[5, 4], color=TINTA, size=1.5).encode(y="v:Q")
        t = alt.Chart(df).mark_text(align="right", dx=-2, dy=-7, fontSize=11, fontWeight=700, color=TINTA).encode(
            y="v:Q", x=alt.XValue(alt.ExprRef("width")), text="t:N")
    else:
        g = alt.Chart(df).mark_rule(strokeDash=[5, 4], color=TINTA, size=1.5).encode(x="v:Q")
        t = alt.Chart(df).mark_text(align="left", dx=4, fontSize=11, fontWeight=700, color=TINTA).encode(
            x="v:Q", y=alt.value(-8), text="t:N")
    return g + t


def ambil_pilihan(key, nama):
    try:
        return st.session_state[key]["selection"][nama] or []
    except (KeyError, TypeError):
        return []


def klik_hari(key):
    """Callback klik batang hari: pindahkan fokus 'Bedah menu satu hari' ke hari yang diklik."""
    sel = ambil_pilihan(key, "klik_hari")
    if sel and sel[0].get("Hari") in G.HARI:
        st.session_state["hari_fokus"] = sel[0]["Hari"]


def klik_resep():
    """Callback klik titik di peta resep: tampilkan resep itu di 'Lihat satu resep'."""
    sel = ambil_pilihan("peta_resep", "klik_resep")
    if sel and sel[0].get("Resep"):
        st.session_state["resep_satu"] = sel[0]["Resep"]


# ------------------------------------------------------------------ tampilan
st.html(f"""
<div class="hero">
  <div class="hero-isi">
    <span class="alis">Makan Bergizi Gratis · Sekolah Dasar</span>
    <h1>Menu Makan Bergizi Gratis</h1>
    <p>Menu makan siang sekolah 5 hari yang disusun Genetic Algorithm dari {len(D["resep.csv"])} resep,
       dengan harga {len(daftar_pasar)} pasar di Sleman dan Kota Yogyakarta serta gizi dari TKPI 2017.</p>
  </div>
  <div class="hero-angka">
    <div><b>{len(D["resep.csv"])}</b><span>resep</span></div>
    <div><b>{len(daftar_pasar)}</b><span>pasar</span></div>
    <div><b>{len(LABEL_GIZI)}</b><span>zat gizi</span></div>
  </div>
</div>
""")

tab_menu, tab_panduan, tab_data, tab_eks = st.tabs(["Menu mingguan", "Panduan", "Resep & harga", "Hasil eksperimen"])

with tab_menu:
    if "hasil" not in st.session_state:
        st.subheader("Satu ompreng, lima komponen")
        st.markdown(LEGENDA, unsafe_allow_html=True)
        contoh = [dict(id="-", nama=n, komponen=c) for n, c in
                  [("Nasi putih", "pokok"), ("Pindang telur", "hewani"), ("Tempe bacem", "nabati"), ("Sayur bening bayam", "sayur"), ("Pisang", "buah")]]
        c1, c2 = st.columns([1, 2], vertical_alignment="center")
        c1.html(ompreng_html(contoh, "Contoh", ""))
        c2.markdown("Setiap hari anak menerima satu ompreng berisi **makanan pokok, lauk hewani, lauk nabati, sayur, dan buah**. "
                    "Komputer memilih isi kelima sekat ini untuk Senin sampai Jumat, supaya:\n\n"
                    "- biayanya tidak melewati anggaran,\n- gizinya memenuhi target makan siang, dan\n- menunya tidak membosankan.\n\n"
                    "Atur kelompok penerima, pasar, dan jumlah porsi di panel kiri, lalu klik **Susun menu**.")
    else:
        H = st.session_state["hasil"]; cfg = H["cfg"]; ev = H["ev"]; n = cfg["jumlah_porsi"]; bahan = H["bahan"]
        label = [f"Minggu {i+1}" for i in range(len(H["opsi"]))]
        ringkas = {}
        for lab, o in zip(label, H["opsi"]):
            R = o["rinci"]; b = [d["biaya"] for d in R["hari"]]
            ringkas[lab] = dict(biaya=sum(b) / 5, layak=sum(not status_hari(ev, d) for d in R["hari"]))

        pilih = st.segmented_control("Pilih minggu", label, default=label[0], label_visibility="collapsed",
                                     format_func=lambda s: f"{s} · {rp(ringkas[s]['biaya'])} · {ringkas[s]['layak']}/5 pas")
        pilih = pilih or label[0]
        o = H["opsi"][label.index(pilih)]; R = o["rinci"]; biaya = [d["biaya"] for d in R["hari"]]
        status = [status_hari(ev, d) for d in R["hari"]]

        st.markdown(LEGENDA, unsafe_allow_html=True)
        st.html('<div class="minggu">' + "".join(ompreng_html(R["menu"][d], G.HARI[d], rp(biaya[d]), status[d]) for d in range(5)) + "</div>")

        rata = sum(biaya) / 5
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Biaya per porsi", rp(rata), border=True, help="Rata-rata Senin sampai Jumat.",
                  delta=(f"{rp(cfg['harga_per_porsi'] - rata)} di bawah" if rata <= cfg["harga_per_porsi"]
                         else f"{rp(rata - cfg['harga_per_porsi'])} di atas"),
                  delta_color="normal" if rata <= cfg["harga_per_porsi"] else "inverse")
        c2.metric("Belanja seminggu", f"Rp{sum(biaya) * n / 1e6:,.1f} jt".replace(".", ","), border=True,
                  help=f"{rp(sum(biaya) * n)} untuk {n:,} porsi per hari selama 5 hari.".replace(",", "."))
        c3.metric("Hari pas target", f"{sum(not s for s in status)} dari 5", border=True,
                  help="Jumlah hari yang memenuhi semua target gizi dan anggaran.")
        c4.metric("Fitness", f"{R['fitness']:.4f}", border=True,
                  help=f"Nilai mutu menu (makin besar makin baik), dicapai setelah {len(o['riwayat'])} generasi.")
        st.caption(f"Harga: {LABEL_PASAR[H['pasar']]} · anggaran {rp(cfg['harga_per_porsi'])}/porsi · "
                   f"{len(H['opsi'])} opsi disusun dalam {H['waktu']:.1f} detik"
                   + (f" · porsi resep dikali {H['faktor']} mengikuti target energi" if H["faktor"] != 1.0 else ""))

        with st.expander(f"Bandingkan {len(H['opsi'])} opsi mingguan dan unduh semuanya"):
            ring = [{"Opsi": lab, "Biaya rata-rata/porsi": rp(ringkas[lab]["biaya"]),
                     "Belanja seminggu": rp(ringkas[lab]["biaya"] * 5 * n), "Hari pas target": f"{ringkas[lab]['layak']} dari 5",
                     "Lauk hewani": ", ".join(isi[1]["nama"] for isi in oo["rinci"]["menu"]), "Fitness": round(oo["rinci"]["fitness"], 4)}
                    for lab, oo in zip(label, H["opsi"])]
            tabel(pd.DataFrame(ring))
            semua_menu = pd.concat([pd.DataFrame([{"Opsi": lab, "Hari": G.HARI[d],
                                                   **{G.NAMA_KOMPONEN[c]: oo["rinci"]["menu"][d][i]["nama"] for i, c in enumerate(G.KOMPONEN)},
                                                   "Biaya per porsi (Rp)": round(oo["rinci"]["hari"][d]["biaya"])} for d in range(5)])
                                    for lab, oo in zip(label, H["opsi"])])
            semua_resep = pd.concat([resep_menu(oo["rinci"], bahan, n, lab, H["faktor"]) for lab, oo in zip(label, H["opsi"])])
            a, b = st.columns(2)
            a.download_button("Unduh semua opsi menu (CSV)", semua_menu.to_csv(index=False).encode("utf-8"), "menu_semua_opsi.csv", "text/csv", width="stretch")
            b.download_button("Unduh resep semua opsi (CSV)", semua_resep.to_csv(index=False).encode("utf-8"), "resep_semua_opsi.csv", "text/csv", width="stretch")

        # ---- rapor gizi: grafik bisa diklik untuk memilih hari yang dibedah
        st.session_state.setdefault("hari_fokus", "Senin")
        fokus = st.session_state.get("hari_fokus")
        st.subheader("Rapor gizi minggu ini")
        st.html('<div class="petunjuk"><b>Klik batang</b> untuk membedah hari itu di bagian berikutnya · arahkan kursor untuk melihat angkanya</div>')
        long = pd.DataFrame([{"Zat gizi": nama_gizi(g), "Hari": G.HARI[d],
                              "Nilai": f"{R['hari'][d]['gizi'][g]:.1f} {SATUAN[g]}", "Target": teks_target(*ev.T[g], SATUAN[g]),
                              "Persen target": round(R["hari"][d]["gizi"][g] / ev.T[g][0] * 100, 1),
                              "Sorot": 1.0 if fokus in (None, G.HARI[d]) else 0.28}
                             for g in LABEL_GIZI if ev.T[g][0] for d in range(5)])
        klik = alt.selection_point(name="klik_hari", fields=["Hari"], on="click")
        arah = alt.selection_point(name="arah", fields=["Hari", "Zat gizi"], on="pointerover", clear="pointerout", empty=False)
        batang = alt.Chart(long).mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4, stroke=TINTA, cursor="pointer").encode(
            x=alt.X("Zat gizi:N", sort=URUT_GIZI, title=None, axis=alt.Axis(labelAngle=0, labelFontSize=12, labelFontWeight=700)),
            xOffset=alt.XOffset("Hari:N", sort=G.HARI, scale=alt.Scale(paddingInner=0.12)),
            y=alt.Y("Persen target:Q", title="% dari target minimum", axis=alt.Axis(gridOpacity=.35)),
            color=alt.Color("Hari:N", sort=G.HARI, scale=alt.Scale(domain=G.HARI, range=HARI_WARNA),
                            legend=alt.Legend(orient="top", title=None, labelFontSize=12, symbolStrokeWidth=0)),
            opacity=alt.Opacity("Sorot:Q", scale=None, legend=None),
            strokeWidth=alt.condition(arah, alt.value(1.5), alt.value(0)),
            tooltip=["Hari", "Zat gizi", alt.Tooltip("Nilai", title="Isi menu"), "Target",
                     alt.Tooltip("Persen target", title="% target minimum")]).add_params(klik, arah)
        garis = alt.Chart(pd.DataFrame({"y": [100]})).mark_rule(strokeDash=[4, 4], color=TINTA).encode(y="y:Q")
        st.altair_chart((batang + garis).properties(height=330).configure_view(strokeWidth=0), width="stretch",
                        key="grafik_gizi", on_select=lambda: klik_hari("grafik_gizi"), selection_mode="klik_hari")
        st.caption("Garis putus-putus = 100% target minimum. Energi dan lemak juga punya batas atas; lihat rapor di bawah.")

        st.markdown("<span style='background:#dcf1e3;padding:2px 7px;border-radius:5px'>hijau</span> sesuai target · "
                    "<span style='background:#fdf1c4;padding:2px 7px;border-radius:5px'>kuning</span> meleset paling banyak 10% · "
                    "<span style='background:#f9dcdc;padding:2px 7px;border-radius:5px'>merah</span> meleset lebih dari 10%",
                    unsafe_allow_html=True)
        isi_tabel, gaya = [], []
        for g, lab in LABEL_GIZI.items():
            lo, hi = ev.T[g]
            isi_tabel.append({"Zat gizi": lab, "Target": (f"{lo:g} – {hi:g}" if hi else f"≥ {lo:g}"),
                              **{G.HARI[d]: round(R["hari"][d]["gizi"][g], 1) for d in range(5)}})
            gaya.append({G.HARI[d]: WARNA[warna_gizi(R["hari"][d]["gizi"][g], lo, hi)] for d in range(5)})
        df_gizi = pd.DataFrame(isi_tabel)
        df_gaya = pd.DataFrame(gaya).reindex(columns=df_gizi.columns).astype(object).where(lambda x: x.notna(), "")
        tabel(df_gizi.style.apply(lambda _: df_gaya, axis=None).format({h: "{:.1f}" for h in G.HARI}))

        # ---- bedah satu hari: biaya per hidangan dan siapa menyumbang gizi
        st.subheader("Bedah menu satu hari")
        st.segmented_control("Hari yang dibedah", G.HARI, key="hari_fokus", label_visibility="collapsed")
        fokus = st.session_state.get("hari_fokus")
        if not fokus:
            st.html('<div class="petunjuk">Pilih salah satu hari di atas, atau klik batang pada grafik rapor gizi.</div>')
        else:
            d = G.HARI.index(fokus); isi = R["menu"][d]
            skala_komp = alt.Scale(domain=[G.NAMA_KOMPONEN[c] for c in G.KOMPONEN], range=[KOMP_WARNA[c] for c in G.KOMPONEN])
            c1, c2 = st.columns([2, 3], gap="large")
            with c1:
                st.markdown(f"**Biaya tiap hidangan, {fokus}** · total {rp(biaya[d])} dari anggaran {rp(cfg['harga_per_porsi'])}")
                rinci = pd.DataFrame([{"Hidangan": r["nama"], "Komponen": G.NAMA_KOMPONEN[r["komponen"]], "Biaya": r["biaya"],
                                       "Label": rp(r["biaya"]), "Cara masak": r["cara_masak"],
                                       "Energi": f"{r['gizi']['energi']:.0f} kkal", "Protein": f"{r['gizi']['protein']:.1f} g"} for r in isi])
                arah_h = alt.selection_point(fields=["Hidangan"], on="pointerover", clear="pointerout", empty=False)
                dasar_h = alt.Chart(rinci).encode(
                    y=alt.Y("Hidangan:N", sort=list(rinci["Hidangan"]), title=None, axis=alt.Axis(labelFontSize=12, labelLimit=170)),
                    tooltip=["Hidangan", "Komponen", alt.Tooltip("Label", title="Biaya/porsi"), "Cara masak", "Energi", "Protein"])
                bar_h = dasar_h.mark_bar(cornerRadiusTopRight=4, cornerRadiusBottomRight=4, height=26, stroke=TINTA).encode(
                    x=alt.X("Biaya:Q", title="Rp per porsi", scale=alt.Scale(domain=[0, rinci["Biaya"].max() * 1.35]),
                            axis=alt.Axis(gridOpacity=.35, labelExpr=LABEL_RP, tickCount=4)),
                    color=alt.Color("Komponen:N", scale=skala_komp, legend=None),
                    strokeWidth=alt.condition(arah_h, alt.value(1.5), alt.value(0))).add_params(arah_h)
                teks_h = dasar_h.mark_text(align="left", dx=6, fontSize=12, fontWeight=700, color=TINTA).encode(x="Biaya:Q", text="Label:N")
                st.altair_chart((bar_h + teks_h).properties(height=250).configure_view(strokeWidth=0), width="stretch")
            with c2:
                st.markdown("**Siapa menyumbang gizi?** · persen dari target minimum; klik legenda untuk menyorot satu komponen")
                sumbang = pd.DataFrame([{"Zat gizi": nama_gizi(g), "Hidangan": r["nama"], "Komponen": G.NAMA_KOMPONEN[r["komponen"]],
                                         "Urut": i, "Persen": r["gizi"][g] / ev.T[g][0] * 100,
                                         "Nilai": f"{r['gizi'][g]:.1f} {SATUAN[g]}"}
                                        for g in LABEL_GIZI if ev.T[g][0] for i, r in enumerate(isi)])
                pilih_k = alt.selection_point(fields=["Komponen"], bind="legend")
                tumpuk = alt.Chart(sumbang).mark_bar(height=22, stroke=KERTAS, strokeWidth=1.5).encode(
                    y=alt.Y("Zat gizi:N", sort=URUT_GIZI, title=None, axis=alt.Axis(labelFontSize=12, labelFontWeight=700)),
                    x=alt.X("sum(Persen):Q", title="% dari target minimum", axis=alt.Axis(gridOpacity=.35, tickCount=6)),
                    color=alt.Color("Komponen:N", scale=skala_komp, legend=alt.Legend(orient="top", title=None, labelFontSize=12)),
                    order=alt.Order("Urut:Q"),
                    opacity=alt.condition(pilih_k, alt.value(1), alt.value(0.18)),
                    tooltip=["Zat gizi", "Hidangan", "Komponen", alt.Tooltip("Nilai", title="Sumbangan"),
                             alt.Tooltip("Persen:Q", title="% target", format=".0f")]).add_params(pilih_k)
                seratus = alt.Chart(pd.DataFrame({"x": [100]})).mark_rule(strokeDash=[4, 4], color=TINTA).encode(x="x:Q")
                st.altair_chart((tumpuk + seratus).properties(height=280).configure_view(strokeWidth=0), width="stretch")

        # ---- biaya menu yang sama di tiap pasar (batang horizontal, urut termurah)
        st.subheader("Kalau belanja di pasar lain, berapa biayanya?")
        bp = biaya_per_pasar(tuple(o["krom"]), H["faktor"]).sort_values("biaya")
        lo_b, hi_b = bp["biaya"].min(), bp["biaya"].max()
        bp["Label"] = [rp(v) + ("" if v - lo_b < 1 else f"  (+{rp(v - lo_b)})") for v in bp["biaya"]]
        bp["Jenis"] = ["Pasar terpilih" if p == H["pasar"] else "Pasar lain" for p in bp["pasar"]]
        bp["Seminggu"] = [rp(v * 5 * n) for v in bp["biaya"]]
        st.markdown(f"Menu **{pilih}** paling murah dibeli di **{bp.iloc[0]['pasar']}** ({rp(lo_b)}/porsi) "
                    f"dan paling mahal di **{bp.iloc[-1]['pasar']}** ({rp(hi_b)}/porsi). "
                    f"Untuk {format(n, ',').replace(',', '.')} porsi per hari, selisihnya {rp((hi_b - lo_b) * 5 * n)} seminggu.")
        urut_pasar = list(bp["pasar"])
        sumbu_maks = max(hi_b, cfg["harga_per_porsi"]) * 1.08
        arah_p = alt.selection_point(fields=["pasar"], on="pointerover", clear="pointerout", empty=False)
        dasar = alt.Chart(bp).encode(
            y=alt.Y("pasar:N", sort=urut_pasar, title=None, axis=alt.Axis(labelFontSize=12, labelLimit=180)),
            tooltip=[alt.Tooltip("pasar", title="Pasar"), alt.Tooltip("wilayah", title="Wilayah"), alt.Tooltip("Label", title="Biaya/porsi"),
                     alt.Tooltip("Seminggu", title=f"Belanja seminggu ({n:,} porsi/hari)".replace(",", "."))])
        batang_pasar = dasar.mark_bar(cornerRadiusTopRight=4, cornerRadiusBottomRight=4, height=20, stroke=TINTA).encode(
            x=alt.X("biaya:Q", title="Rp per porsi", scale=alt.Scale(domain=[0, sumbu_maks]), axis=alt.Axis(gridOpacity=.35, labelExpr=LABEL_RP, tickCount=6)),
            color=alt.Color("Jenis:N", scale=alt.Scale(domain=["Pasar terpilih", "Pasar lain"], range=["#2a78d6", "#A9C8EE"]),
                            legend=alt.Legend(orient="top", title=None, labelFontSize=12, symbolStrokeWidth=0) if H["pasar"] in set(bp["pasar"]) else None),
            strokeWidth=alt.condition(arah_p, alt.value(1.5), alt.value(0))).add_params(arah_p)
        teks = dasar.mark_text(align="right", dx=-8, fontSize=12, fontWeight=700, color=TINTA).encode(x="biaya:Q", text="Label:N")
        st.altair_chart((batang_pasar + teks + garis_anggaran(cfg["harga_per_porsi"], "x"))
                        .properties(height=36 * len(bp) + 40).configure_view(strokeWidth=0), width="stretch")
        st.caption("Biaya rata-rata per porsi bila semua bahan menu ini dibeli di pasar tersebut; angka dalam kurung = selisih dari pasar termurah."
                   + ("" if H["pasar"] in urut_pasar else " Menu disusun dengan harga median 10 pasar."))

        c1, c2 = st.columns(2, gap="large")
        with c1:
            st.subheader("Biaya per hari")
            bd = pd.DataFrame({"Hari": G.HARI, "Biaya per porsi": biaya, "Label": [rp(x) for x in biaya],
                               "Sorot": [1.0 if fokus in (None, h) else 0.28 for h in G.HARI]})
            klik2 = alt.selection_point(name="klik_hari", fields=["Hari"], on="click")
            dasar_b = alt.Chart(bd).encode(x=alt.X("Hari:N", sort=G.HARI, title=None,
                                                   axis=alt.Axis(labelAngle=0, labelFontSize=12, labelFontWeight=700)))
            ch = dasar_b.mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4, size=62, cursor="pointer").encode(
                y=alt.Y("Biaya per porsi:Q", title="Rp per porsi", axis=alt.Axis(gridOpacity=.35, labelExpr=LABEL_RP),
                        scale=alt.Scale(domain=[0, max(max(biaya), cfg["harga_per_porsi"]) * 1.15])),
                color=alt.Color("Hari:N", scale=alt.Scale(domain=G.HARI, range=HARI_WARNA), legend=None),
                opacity=alt.Opacity("Sorot:Q", scale=None, legend=None),
                tooltip=["Hari", alt.Tooltip("Label", title="Biaya/porsi")]).add_params(klik2)
            lab_b = dasar_b.mark_text(baseline="top", dy=8, fontSize=12, fontWeight=700, color=TINTA).encode(y="Biaya per porsi:Q", text="Label:N")
            st.altair_chart((ch + lab_b + garis_anggaran(cfg["harga_per_porsi"], "y")).properties(height=300).configure_view(strokeWidth=0),
                            width="stretch", key="grafik_biaya", on_select=lambda: klik_hari("grafik_biaya"), selection_mode="klik_hari")
            st.caption("Klik batang untuk membedah hari itu. Warna hari sama dengan grafik rapor gizi.")
        with c2:
            st.subheader("Proses pencarian GA")
            kv = pd.DataFrame(o["riwayat"], columns=["Generasi", "Terbaik", "Rata-rata populasi"])
            kl = kv.melt("Generasi", var_name="Seri", value_name="Fitness")
            dekat = alt.selection_point(nearest=True, on="pointerover", fields=["Generasi"], empty=False, clear="pointerout")
            zoom = alt.selection_interval(bind="scales", encodings=["x"])
            warna_seri = alt.Color("Seri:N", scale=alt.Scale(domain=["Terbaik", "Rata-rata populasi"], range=["#2a78d6", "#eb6834"]),
                                   legend=alt.Legend(orient="top", title=None, labelFontSize=12))
            dasar_k = alt.Chart(kl).encode(x=alt.X("Generasi:Q", axis=alt.Axis(gridOpacity=.2)),
                                           y=alt.Y("Fitness:Q", axis=alt.Axis(gridOpacity=.35)), color=warna_seri)
            garis_k = dasar_k.mark_line(strokeWidth=2).add_params(zoom)
            pemilih = dasar_k.mark_point(size=400, opacity=0).add_params(dekat)
            titik = dasar_k.mark_point(filled=True, size=70, stroke=KERTAS, strokeWidth=2).encode(
                opacity=alt.condition(dekat, alt.value(1), alt.value(0)))
            silang = alt.Chart(kv).mark_rule(color="#8A8F9C").encode(x="Generasi:Q").transform_filter(dekat)
            bacaan = alt.Chart(kv).transform_filter(dekat).transform_calculate(
                teks="'Generasi ' + datum.Generasi + '  ·  terbaik ' + format(datum.Terbaik, '.4f')"
                     " + '  ·  rata-rata ' + format(datum['Rata-rata populasi'], '.4f')"
            ).mark_text(align="left", baseline="top", fontSize=12, fontWeight=700, color=TINTA).encode(
                x=alt.value(8), y=alt.value(6), text="teks:N")
            st.altair_chart((garis_k + pemilih + silang + titik + bacaan).properties(height=300).configure_view(strokeWidth=0),
                            width="stretch")
            st.caption("Arahkan kursor untuk membaca nilai tiap generasi; scroll untuk memperbesar, geser untuk menggulir. "
                       "Fitness naik cepat di awal lalu mendatar: tanda GA sudah menemukan menu yang sulit diperbaiki lagi.")

        st.subheader("Resep dan daftar belanja")
        resep_ini = resep_menu(R, bahan, n, pilih, H["faktor"])
        bl = daftar_belanja(R, bahan, n)
        t1, t2 = st.tabs(["Daftar belanja seminggu", "Rincian bahan setiap resep"])
        with t1:
            tabel(bl)
            st.caption("Berat beli sudah memperhitungkan bagian yang dapat dimakan (BDD). Biaya bumbu (perkiraan) tidak masuk daftar ini.")
        with t2:
            tabel(resep_ini.drop(columns=["Opsi"]), pin="Hari")
        c1, c2, c3 = st.columns(3)
        nm = pilih.replace(" ", "_").lower()
        menu_csv = pd.DataFrame([{**{"Hari": G.HARI[d]}, **{G.NAMA_KOMPONEN[c]: R["menu"][d][i]["nama"] for i, c in enumerate(G.KOMPONEN)},
                                  "Biaya per porsi (Rp)": round(biaya[d]), "Status": "semua target" if not status[d] else ", ".join(status[d])}
                                 for d in range(5)])
        c1.download_button(f"Unduh menu {pilih}", menu_csv.to_csv(index=False).encode("utf-8"), f"menu_{nm}.csv", "text/csv", width="stretch")
        c2.download_button(f"Unduh resep {pilih}", resep_ini.to_csv(index=False).encode("utf-8"), f"resep_{nm}.csv", "text/csv", width="stretch")
        c3.download_button(f"Unduh daftar belanja {pilih}", bl.to_csv(index=False).encode("utf-8"), f"belanja_{nm}.csv", "text/csv", width="stretch")

with tab_panduan:
    st.subheader("Cara memakai dashboard")
    st.markdown("""
1. **Pilih kelompok penerima** di panel kiri. Anggaran dan target gizi langsung terisi sesuai kelompok itu.
2. **Pilih pasar** tempat belanja. Harga bahan akan mengikuti pasar itu.
3. **Isi jumlah porsi** sesuai jumlah anak yang dilayani.
4. Klik **Susun menu**. Dalam beberapa detik muncul 5 opsi menu (Minggu 1 sampai Minggu 5) yang isinya berbeda-beda.
5. Pilih salah satu minggu untuk melihat ompreng tiap hari, kecukupan gizi, perbandingan harga antarpasar, resep, dan daftar belanja. Semua bisa diunduh sebagai CSV (dibuka di Excel).
""")
    st.subheader("Arti setiap isian")
    st.markdown("""
| Isian | Artinya | Kapan diubah |
|---|---|---|
| Kelompok penerima | Kelas 1-3 atau kelas 4-6. Anak lebih besar butuh porsi dan gizi lebih banyak. | Sesuai sekolah yang dilayani |
| Pasar sumber harga | Pasar tempat harga bahan diambil. "Semua pasar" memakai harga tengah dari 10 pasar. | Bila dapur belanja di pasar tertentu |
| Jumlah porsi | Jumlah anak per hari. Tidak mengubah isi menu, hanya total belanja. | Sesuai jumlah penerima |
| Anggaran bahan per porsi | Batas uang bahan untuk satu piring. | Bila anggaran berubah |
| Target gizi (min/maks) | Batas kecukupan gizi satu kali makan siang, sekitar sepertiga kebutuhan sehari. | Bila ada arahan ahli gizi |
""")
    st.subheader("Bagaimana komputer menyusun menu (Genetic Algorithm)")
    st.markdown("""
Bayangkan komputer membuat **100 contoh menu seminggu secara acak**, lalu menilai setiap menu: makin murah dan makin pas gizinya, makin tinggi nilainya (**fitness**). Menu yang bagus kemudian "dikawinkan" dan sesekali diubah sedikit, sehingga lahir menu-menu baru yang lebih baik. Proses ini diulang puluhan sampai ratusan kali (**generasi**) sampai tidak ada perbaikan lagi.

| Pengaturan | Penjelasan sederhana | Saran |
|---|---|---|
| Jumlah opsi menu | Berapa minggu menu berbeda yang dibuat. | 5 untuk siklus menu sebulan |
| Keragaman antarminggu | Seberapa keras menghindari resep yang sudah dipakai minggu sebelumnya. | 0,5; naikkan bila menu terasa mirip |
| Cara menghukum pelanggaran | Linear menghukum setiap kekurangan sebanding; kuadrat mengabaikan kekurangan kecil. | Linear (lebih sering memenuhi target) |
| Ukuran populasi | Jumlah contoh menu yang diuji bersamaan. | 100 |
| Generasi maksimum | Batas jumlah putaran perbaikan. | 300 |
| Laju mutasi | Peluang satu hidangan diganti acak untuk mencari ide baru. | 0,04; jangan 0,3 |
| Laju crossover | Peluang dua menu bagus digabung. | 0,8 |
| Seed | Angka awal pengacak; pakai angka sama untuk mengulang hasil yang sama. | Bebas |
""")
    st.subheader("Cara membaca hasil")
    st.markdown("""
- **Ompreng**: setiap sekat berisi satu hidangan; warnanya menandai komponen (makanan pokok, lauk hewani, lauk nabati, sayur, buah).
- **Kotak di bawah ompreng**: hijau berarti semua target gizi dan anggaran terpenuhi; kuning menyebut target yang belum pas.
- **Rapor gizi**: grafik dan tabel kecukupan gizi tiap hari. Warna tabel: hijau = sesuai target, kuning = meleset sedikit (paling banyak 10%), merah = meleset jauh.
- **Bedah menu satu hari**: klik batang di grafik rapor gizi atau grafik biaya per hari (atau pilih tombol hari) untuk melihat biaya tiap hidangan dan hidangan mana yang paling banyak menyumbang setiap zat gizi. Klik legenda untuk menyorot satu komponen.
- **Grafik biaya per pasar**: biaya menu yang sama bila semua bahan dibeli di tiap pasar, diurutkan dari yang termurah. Batang biru tua = pasar yang dipilih di panel kiri.
- **Proses pencarian GA**: arahkan kursor untuk membaca nilai tiap generasi; scroll untuk memperbesar.
- **Peta resep** (tab Resep & harga): setiap titik satu resep; klik titik untuk membuka resepnya.
- **Fitness**: makin besar makin baik. Gunanya untuk membandingkan opsi, bukan nilai mutlak.
- **Sumber harga** di daftar belanja: nama pasar, "Median 10 pasar" bila bahan tidak dijual di pasar terpilih, atau "Sintetis" untuk harga perkiraan.

**Keterbatasan:** harga beberapa bahan dan bumbu masih perkiraan, nilai serat sebagian diperkirakan, dan menu belum mempertimbangkan selera atau alergi anak. Hasil sebaiknya diperiksa ahli gizi sebelum dipakai.
""")

with tab_data:
    rs = D["resep.csv"]; rb = D["resep_bahan.csv"]; bh = D["bahan.csv"]
    st.subheader(f"{len(rs)} resep dalam 5 komponen")
    komp = st.multiselect("Komponen", list(G.KOMPONEN), default=list(G.KOMPONEN), format_func=G.NAMA_KOMPONEN.get)
    tampil = rs.merge(D["resep_ringkasan.csv"][["id", "biaya", "energi", "protein", "lemak", "kh", "serat", "besi", "kalsium"]], on="id")
    tampil = tampil[tampil["komponen"].isin(komp)][["nama", "komponen", "bahan_utama", "cara_masak", "biaya", "energi", "protein", "lemak",
                                                     "kh", "serat", "besi", "kalsium", "label_kelompok", "sumber_resep", "id"]]
    tampil["komponen"] = tampil["komponen"].map(G.NAMA_KOMPONEN)
    tampil = tampil.fillna("–").rename(columns={
        "nama": "Resep", "komponen": "Komponen", "bahan_utama": "Bahan utama", "cara_masak": "Cara masak", "biaya": "Biaya (Rp)",
        "energi": "Energi (kkal)", "protein": "Protein (g)", "lemak": "Lemak (g)", "kh": "Karbohidrat (g)", "serat": "Serat (g)",
        "besi": "Zat besi (mg)", "kalsium": "Kalsium (mg)", "label_kelompok": "Label", "sumber_resep": "Sumber", "id": "ID"})
    tabel(tampil)
    st.caption("Biaya (median 10 pasar) dan gizi per porsi standar kelas 1-3.")
    lengkap = rb.merge(rs[["id", "nama", "komponen", "cara_masak", "biaya_bumbu"]], left_on="id_resep", right_on="id") \
                .merge(bh[["id", "nama"]].rename(columns={"id": "id_bahan", "nama": "bahan"}), on="id_bahan")
    lengkap = lengkap[["id_resep", "nama", "komponen", "cara_masak", "bahan", "gram_bdd", "biaya_bumbu"]] \
        .rename(columns={"nama": "resep", "gram_bdd": "gram_per_porsi_bdd"})

    st.subheader("Peta resep: murah dan bergizi?")
    sumbu_y = st.segmented_control("Zat gizi pada sumbu tegak", list(LABEL_GIZI), default="protein", format_func=nama_gizi,
                                   key="sumbu_gizi") or "protein"
    st.html('<div class="petunjuk"><b>Klik titik</b> untuk membuka resepnya di bawah · klik legenda untuk menyorot satu komponen · '
            'scroll untuk memperbesar, geser untuk menggulir</div>')
    kolom_y = LABEL_GIZI[sumbu_y]
    peta_df = tampil[tampil[kolom_y] != "–"].copy()
    peta_df[kolom_y] = peta_df[kolom_y].astype(float); peta_df["Biaya (Rp)"] = peta_df["Biaya (Rp)"].astype(float)
    peta_df["Biaya"] = peta_df["Biaya (Rp)"].map(rp)
    skala_k = alt.Scale(domain=[G.NAMA_KOMPONEN[c] for c in G.KOMPONEN], range=[KOMP_WARNA[c] for c in G.KOMPONEN])
    pilih_kp = alt.selection_point(fields=["Komponen"], bind="legend")
    klik_r = alt.selection_point(name="klik_resep", fields=["Resep"], on="click")
    geser = alt.selection_interval(bind="scales")
    titik_r = alt.Chart(peta_df).mark_circle(size=110, stroke=KERTAS, strokeWidth=2, cursor="pointer").encode(
        x=alt.X("Biaya (Rp):Q", title="Biaya per porsi (Rp)", axis=alt.Axis(gridOpacity=.3, labelExpr=LABEL_RP)),
        y=alt.Y(f"{kolom_y}:Q", title=kolom_y, axis=alt.Axis(gridOpacity=.3)),
        color=alt.Color("Komponen:N", scale=skala_k, legend=alt.Legend(orient="top", title=None, labelFontSize=12)),
        opacity=alt.condition(pilih_kp, alt.value(0.95), alt.value(0.12)),
        tooltip=["Resep", "Komponen", "Biaya", alt.Tooltip(f"{kolom_y}:Q", format=".1f"), "Cara masak"]
    ).add_params(pilih_kp, klik_r, geser)
    st.altair_chart(titik_r.properties(height=380).configure_view(strokeWidth=0), width="stretch",
                    key="peta_resep", on_select=klik_resep, selection_mode="klik_resep")
    st.caption("Kiri atas = murah tetapi kaya zat gizi terpilih. Biaya memakai harga median 10 pasar, porsi kelas 1-3.")

    st.subheader("Lihat satu resep")
    c1, c2 = st.columns([1, 2], vertical_alignment="top")
    satu = c2.selectbox("Resep", rs["nama"], label_visibility="collapsed", key="resep_satu")
    baris = rs[rs["nama"] == satu].iloc[0]
    detail = lengkap[lengkap["resep"] == satu]
    with c1:
        f = foto_resep(baris["id"])
        if f:
            st.image(f, width="stretch")
        else:
            st.html(f'<div class="ompreng" style="aspect-ratio:3/2;grid-template-columns:1fr;grid-template-rows:1fr;grid-template-areas:\'x\'">'
                    f'<div class="sekat" style="grid-area:x;--k:{KOMP_WARNA[baris["komponen"]]};--t:{tint(KOMP_WARNA[baris["komponen"]])}">'
                    f'<b style="font-size:1.05rem">{html.escape(satu)}</b><i>{G.NAMA_KOMPONEN[baris["komponen"]]} · belum ada foto ({baris["id"]})</i></div></div>')
    with c2:
        tabel(detail[["bahan", "gram_per_porsi_bdd"]].rename(columns={"bahan": "Bahan", "gram_per_porsi_bdd": "Berat per porsi (g, bersih)"}))
        st.caption(f"Cara masak: {baris['cara_masak']} · biaya bumbu (perkiraan) {rp(baris['biaya_bumbu'])} per porsi.")
        a, b = st.columns(2)
        a.download_button("Unduh resep ini (CSV)", detail.to_csv(index=False).encode("utf-8"), f"resep_{satu.lower().replace(' ', '_')}.csv", "text/csv", width="stretch")
        b.download_button("Unduh semua resep (CSV)", lengkap.to_csv(index=False).encode("utf-8"), "database_resep.csv", "text/csv", width="stretch")

    st.subheader("Harga bahan per pasar (Rp/kg)")
    piv = hp.pivot_table(index="id_bahan", columns="pasar", values="harga_per_kg").reindex(columns=list(daftar_pasar["pasar"]))
    piv = piv.merge(bh.set_index("id")[["nama", "harga_per_kg", "sumber_harga"]], left_index=True, right_index=True, how="right")
    piv = piv.rename(columns={"nama": "Bahan", "harga_per_kg": "Median 10 pasar", "sumber_harga": "Sumber"})
    piv = piv[["Bahan", "Median 10 pasar", "Sumber"] + list(daftar_pasar["pasar"])]
    tabel(piv.style.format({c: "{:,.0f}" for c in piv.columns if c not in ("Bahan", "Sumber")}, na_rep="–"))
    st.caption("– = bahan tidak tercatat di pasar itu. Bahan bersumber 'sintetis' memakai harga perkiraan.")
    with st.expander(f"Semua {len(bh)} bahan beserta gizi TKPI per 100 g"):
        tabel(bh, pin="nama")

with tab_eks:
    E = os.path.join(HERE, "hasil_eksperimen")
    if not os.path.exists(os.path.join(E, "ringkasan.csv")):
        st.info("Belum ada hasil eksperimen. Jalankan `python eksperimen.py` terlebih dahulu.")
    else:
        rg = pd.read_csv(os.path.join(E, "ringkasan.csv")); uji = pd.read_csv(os.path.join(E, "uji_mann_whitney.csv"))
        kel = st.segmented_control("Kelompok", ["kelas1_3", "kelas4_6"], default="kelas1_3",
                                   format_func=lambda s: "SD kelas 1-3" if s == "kelas1_3" else "SD kelas 4-6") or "kelas1_3"
        kol = ["konfigurasi", "F_rata", "F_sd", "biaya_rata_rata", "hari_layak_rata", "skor_pelanggaran_rata", "generasi_konvergen_rata"]
        nama_kol = {"konfigurasi": "Konfigurasi", "F_rata": "F rata-rata", "F_sd": "F sd", "biaya_rata_rata": "Biaya (Rp)",
                    "hari_layak_rata": "Hari layak", "skor_pelanggaran_rata": "Skor pelanggaran", "generasi_konvergen_rata": "Generasi konvergen"}
        for eks, judul in [("utama", "GA dibanding random search"), ("crossover", "Crossover per hari dibanding per gen"),
                           ("penalti", "Penalti kuadrat dibanding linear"), ("sensitivitas", "Analisis sensitivitas")]:
            st.subheader(judul)
            tabel(rg[(rg.kelompok == kel) & (rg.eksperimen == eks)][kol].rename(columns=nama_kol).round(3))
        st.subheader("Tuning parameter (5 terbaik dari 48)")
        tabel(rg[(rg.kelompok == kel) & (rg.eksperimen == "tuning")].sort_values("F_rata")[kol].head(5).rename(columns=nama_kol).round(3))
        st.subheader("Uji Mann-Whitney U (α = 0,05)")
        tabel(uji[uji.kelompok == kel].drop(columns=["kelompok"]))
        if os.path.exists(os.path.join(E, "konvergensi.png")):
            st.image(os.path.join(E, "konvergensi.png"), caption="Kurva konvergensi rata-rata 30 run")
