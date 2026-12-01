/*
 * Mesin optimasi menu MBG (port JavaScript dari kode_ga/ga_menu.py).
 * Genetic Algorithm dengan encoding integer 25 gen (5 hari x 5 komponen),
 * ditambah dua pengembangan: pencarian lokal (memetic) dan preferensi nasi/pengecualian bahan.
 */
(function (global) {
  "use strict";

  const KOMPONEN = ["pokok", "hewani", "nabati", "sayur", "buah"];
  const NAMA_KOMPONEN = { pokok: "Makanan pokok", hewani: "Lauk hewani", nabati: "Lauk nabati", sayur: "Sayur", buah: "Buah" };
  const HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat"];
  const GIZI = ["energi", "protein", "lemak", "karbohidrat", "serat", "zat_besi", "kalsium"];
  const ENERGI_ACUAN = 495;

  // RNG deterministik (mulberry32) agar hasil bisa diulang dengan seed yang sama
  function rng(seed) {
    let a = (seed >>> 0) || 1;
    const f = () => {
      a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
    f.int = (n) => Math.floor(f() * n);
    f.sample = (n, k) => { // k indeks berbeda dari 0..n-1
      const s = new Set(); while (s.size < Math.min(k, n)) s.add(f.int(n)); return [...s];
    };
    return f;
  }

  function median(xs) {
    const s = [...xs].sort((a, b) => a - b), m = s.length >> 1;
    return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2;
  }

  /** Daftar pasar unik {pasar, wilayah}. */
  function daftarPasar(D) {
    const m = new Map();
    D.harga.forEach((h) => m.set(h.p, h.w));
    return [...m].map(([pasar, wilayah]) => ({ pasar, wilayah }))
      .sort((a, b) => a.wilayah.localeCompare(b.wilayah) || a.pasar.localeCompare(b.pasar));
  }

  /**
   * Menghitung biaya dan gizi setiap resep.
   * opsi: faktor (porsi), pasar (null = median semua pasar), hindari (Set id bahan), hargaKali {id: faktor}
   */
  function siapkanData(D, opsi) {
    const faktor = opsi.faktor || 1, hindari = opsi.hindari || new Set(), hk = opsi.hargaKali || {};
    const hp = {};
    if (opsi.pasar) D.harga.forEach((h) => { if (h.p === opsi.pasar) hp[h.b] = h.h; });
    const bahan = {};
    D.bahan.forEach((b0) => {
      const b = { ...b0 };
      if (b.sumber === "sintetis") b.sumberTampil = "Sintetis (perkiraan)";
      else if (opsi.pasar && hp[b.id] != null) {
        b.harga_kg = hp[b.id]; b.harga_g_bdd = hp[b.id] / 1000 / (b.bdd / 100); b.sumberTampil = opsi.pasar;
      } else b.sumberTampil = "Median 10 pasar" + (opsi.pasar ? " (tidak tercatat di pasar ini)" : "");
      bahan[b.id] = b;
    });
    const perKomp = {}; KOMPONEN.forEach((c) => (perKomp[c] = []));
    const semua = [];
    D.resep.forEach((r0) => {
      const r = { ...r0 };
      let biaya = (r.bumbu || 0) * faktor;
      const gizi = {}; GIZI.forEach((k) => (gizi[k] = 0));
      const rincianBahan = [];
      r.komposisi.forEach(([bid, g0]) => {
        const b = bahan[bid], g = g0 * faktor;
        const c = b.harga_g_bdd * (hk[bid] || 1) * g;
        biaya += c;
        GIZI.forEach((k) => (gizi[k] += (b.gizi[k] || 0) * g / 100));
        rincianBahan.push({ id: bid, nama: b.nama, gram: g, biaya: c, beli: g / (b.bdd / 100), sumber: b.sumberTampil });
      });
      r.biaya = biaya; r.gizi = gizi; r.rincianBahan = rincianBahan;
      r.nasi = r.komponen === "pokok" && r.bahan_utama === "beras";
      r.dihindari = r.komposisi.some(([bid]) => hindari.has(bid));
      semua.push(r);
      if (!r.dihindari) perKomp[r.komponen].push(r);
    });
    const kosong = KOMPONEN.filter((c) => perKomp[c].length === 0);
    return { bahan, perKomp, semua, kosong };
  }

  class Evaluator {
    constructor(cfg, perKomp) {
      this.K = perKomp;
      this.B = +cfg.harga_per_porsi;
      this.T = {};
      GIZI.forEach((k) => { const t = cfg.target_gizi[k]; this.T[k] = [t.min || 0, t.maks == null ? null : t.maks]; });
      this.w = cfg.bobot;
      this.piG = cfg.penalti_kelompok;
      this.piRep = {}; Object.entries(cfg.penalti_ulang).forEach(([k, v]) => (this.piRep[+k] = v));
      this.wW = cfg.bobot.w_W != null ? cfg.bobot.w_W : 2;
      this.pangkat = cfg.bentuk_penalti === "linear" ? 1 : 2;
      this.minNasi = cfg.min_hari_nasi || 0;   // pengembangan: preferensi nasi minimal N hari
      this.wP = cfg.bobot.w_P != null ? cfg.bobot.w_P : 15;
      this.pakaiSebelumnya = {}; this.hariSebelumnya = new Set();
      this.ukuran = []; for (let d = 0; d < 5; d++) KOMPONEN.forEach((c) => this.ukuran.push(this.K[c].length));
      this.cache = new Map();
    }
    menu(x) {
      const m = [];
      for (let d = 0; d < 5; d++) m.push(KOMPONEN.map((c, i) => this.K[c][x[5 * d + i]]));
      return m;
    }
    rinci(x) {
      const w = this.w, m = this.menu(x), e = this.pangkat; let F = 0; const hari = [];
      let nasi = 0;
      for (const isi of m) {
        let C = 0; const N = {}; GIZI.forEach((k) => (N[k] = 0));
        for (const r of isi) { C += r.biaya; GIZI.forEach((k) => (N[k] += r.gizi[k])); }
        let pg = 0, pu = 0;
        for (const k of GIZI) {
          const [lo, hi] = this.T[k];
          if (lo) pg += Math.max(0, (lo - N[k]) / lo) ** e;
          if (hi) pu += Math.max(0, (N[k] - hi) / hi) ** e;
        }
        const pb = Math.max(0, (C - this.B) / this.B) ** e;
        const lab = {};
        isi.forEach((r) => r.label.forEach((l) => (lab[l] = (lab[l] || 0) + 1)));
        let vmc = 0; Object.entries(lab).forEach(([l, n]) => (vmc += Math.max(0, n - 1) * (this.piG[l] || 0)));
        F += C / this.B + w.w_G * pg + w.w_U * pu + w.w_B * pb + w.w_M * vmc;
        if (isi[0].nasi) nasi++;
        hari.push({ biaya: C, gizi: N, vmc });
      }
      // pengulangan bahan utama antarhari (hewani, nabati, sayur)
      let R = 0;
      [1, 2, 3].forEach((i) => {
        const terakhir = {};
        for (let d = 0; d < 5; d++) {
          const u = m[d][i].bahan_utama;
          if (u in terakhir) R += this.piRep[d - terakhir[u]] || 0;
          terakhir[u] = d;
        }
      });
      // variasi mingguan: resep non-pokok maksimal 2 kali
      const hit = {};
      m.forEach((isi) => isi.slice(1).forEach((r) => (hit[r.id] = (hit[r.id] || 0) + 1)));
      let V = 0; Object.values(hit).forEach((n) => (V += Math.max(0, n - 2)));
      F += w.w_V * V + w.w_R * R;
      // variasi antarminggu
      let W = 0;
      if (Object.keys(this.pakaiSebelumnya).length || this.hariSebelumnya.size) {
        m.forEach((isi) => {
          W += isi.slice(1).reduce((s, r) => s + (this.pakaiSebelumnya[r.id] || 0), 0) / 5;
          if (this.hariSebelumnya.has(isi.slice(1, 4).map((r) => r.id).join("|"))) W += 3;
        });
        F += this.wW * W;
      }
      // preferensi nasi
      const P = Math.max(0, this.minNasi - nasi);
      F += this.wP * P;
      return { F, fitness: 1 / (1 + F), hari, R, V, W, P, nasi, menu: m };
    }
    fitness(x) {
      const key = x.join(",");
      let f = this.cache.get(key);
      if (f === undefined) { f = this.rinci(x).fitness; if (this.cache.size < 200000) this.cache.set(key, f); }
      return f;
    }
    catatMinggu(x) {
      this.menu(x).forEach((isi) => {
        isi.slice(1).forEach((r) => (this.pakaiSebelumnya[r.id] = (this.pakaiSebelumnya[r.id] || 0) + 1));
        this.hariSebelumnya.add(isi.slice(1, 4).map((r) => r.id).join("|"));
      });
      this.cache.clear();
    }
    /** Status setiap zat gizi: ok / dekat (meleset <=10%) / jauh. */
    statusGizi(k, v) {
      const [lo, hi] = this.T[k];
      if (lo && v < lo) { const d = (lo - v) / lo; return { s: d <= 0.1 ? "dekat" : "jauh", arah: "kurang", d }; }
      if (hi && v > hi) { const d = (v - hi) / hi; return { s: d <= 0.1 ? "dekat" : "jauh", arah: "lebih", d }; }
      return { s: "ok", d: 0 };
    }
    metrik(x) {
      const h = this.rinci(x); let layak = 0, pel = 0; const penuhi = {}; GIZI.forEach((k) => (penuhi[k] = 0));
      const masalah = h.hari.map((d) => {
        let v = Math.max(0, (d.biaya - this.B) / this.B); const msg = [];
        if (d.biaya > this.B) msg.push("biaya melebihi anggaran");
        GIZI.forEach((k) => {
          const [lo, hi] = this.T[k];
          if (lo) { v += Math.max(0, (lo - d.gizi[k]) / lo); penuhi[k] += Math.min(1, d.gizi[k] / lo) * 20; if (d.gizi[k] < lo) msg.push(k + " kurang"); }
          if (hi) { v += Math.max(0, (d.gizi[k] - hi) / hi); if (d.gizi[k] > hi) msg.push(k + " lebih"); }
        });
        pel += v; if (v === 0) layak++;
        return msg;
      });
      const beda = new Set(h.menu.flatMap((isi) => isi.slice(1).map((r) => r.id))).size;
      return { F: h.F, fitness: h.fitness, biayaRata: h.hari.reduce((s, d) => s + d.biaya, 0) / 5,
               hariLayak: layak, skorPelanggaran: pel, resepBerbeda: beda, R: h.R, V: h.V, penuhi, masalah, nasi: h.nasi };
    }
  }

  const tunggu = () => new Promise((r) => setTimeout(r, 0));

  /** GA utama. onGen(gen, best, mean) dipanggil setiap generasi. */
  async function jalankanGA(cfg, ev, onGen) {
    const g = cfg.ga, rnd = rng(g.seed), U = ev.ukuran;
    const acak = () => U.map((n) => rnd.int(n));
    let pop = Array.from({ length: g.populasi }, acak);
    let fit = pop.map((x) => ev.fitness(x));
    const riwayat = []; let terbaik = Math.max(...fit), stagnan = 0;
    for (let gen = 0; gen < g.generasi; gen++) {
      const urut = [...pop.keys()].sort((a, b) => fit[b] - fit[a]);
      const anak = urut.slice(0, g.elitisme).map((i) => pop[i].slice());
      const pilih = () => pop[rnd.sample(pop.length, g.tournament_k).reduce((a, b) => (fit[b] > fit[a] ? b : a))];
      while (anak.length < g.populasi) {
        const a = pilih().slice(), b = pilih().slice();
        if (rnd() < g.p_crossover) {
          if (g.jenis_crossover === "per_gen") {
            for (let j = 0; j < 25; j++) if (rnd() < 0.5) { const t = a[j]; a[j] = b[j]; b[j] = t; }
          } else {
            for (let d = 0; d < 5; d++) if (rnd() < 0.5) for (let j = 5 * d; j < 5 * d + 5; j++) { const t = a[j]; a[j] = b[j]; b[j] = t; }
          }
        }
        for (const x of [a, b]) {
          for (let j = 0; j < 25; j++) if (rnd() < g.p_mutasi) x[j] = rnd.int(U[j]);
          anak.push(x);
        }
      }
      pop = anak.slice(0, g.populasi);
      fit = pop.map((x) => ev.fitness(x));
      const best = Math.max(...fit), mean = fit.reduce((s, v) => s + v, 0) / fit.length;
      riwayat.push([gen + 1, best, mean]);
      stagnan = best - terbaik < g.epsilon ? stagnan + 1 : 0;
      terbaik = Math.max(terbaik, best);
      if (onGen) onGen(gen + 1, best, mean);
      if ((gen + 1) % 10 === 0) await tunggu();
      if (stagnan >= g.henti_tanpa_perbaikan) break;
    }
    let ib = 0; fit.forEach((f, i) => { if (f > fit[ib]) ib = i; });
    return { krom: pop[ib], riwayat };
  }

  /**
   * Pencarian lokal (memetic): coba ganti satu gen dengan setiap resep lain,
   * ambil perbaikan terbaik, ulangi hingga tidak ada perbaikan. Menutup celah kecil
   * (energi/lemak sedikit lebih) yang sering tersisa setelah GA.
   */
  function skorLokal(ev, x) {
    // objektif leksikografis: pelanggaran target (gizi, anggaran, preferensi nasi) dulu, baru nilai F
    const m = ev.metrik(x);
    return (m.skorPelanggaran + 0.1 * Math.max(0, ev.minNasi - m.nasi)) * 1e3 + m.F;
  }

  function hillClimb(ev, x0, maksPutaran = 40) {
    let x = x0.slice(), fx = skorLokal(ev, x), langkah = 0;
    for (let p = 0; p < maksPutaran; p++) {
      let best = null, bf = fx;
      for (let j = 0; j < 25; j++) {
        const asli = x[j];
        for (let v = 0; v < ev.ukuran[j]; v++) {
          if (v === asli) continue;
          x[j] = v; const f = skorLokal(ev, x);
          if (f < bf - 1e-9) { bf = f; best = [j, v]; }
        }
        x[j] = asli;
      }
      // tukar urutan dua hari: memengaruhi penalti pengulangan berjarak dekat
      let tukar = null;
      for (let a = 0; a < 5; a++) for (let b = a + 1; b < 5; b++) {
        const y = x.slice();
        for (let i = 0; i < 5; i++) { y[5 * a + i] = x[5 * b + i]; y[5 * b + i] = x[5 * a + i]; }
        const f = skorLokal(ev, y);
        if (f < bf - 1e-9) { bf = f; tukar = y; }
      }
      if (tukar) x = tukar; else if (best) x[best[0]] = best[1]; else break;
      fx = bf; langkah++;
    }
    return { krom: x, skor: fx, langkah };
  }

  /**
   * Iterated local search: hill-climbing, lalu beberapa kali "goyang" 3 gen acak
   * dan hill-climbing lagi; simpan hasil terbaik. Keluar dari optimum lokal hasil GA.
   */
  function pencarianLokal(ev, x0, seed = 1, goyang = 12) {
    const rnd = rng(seed * 7919 + 13);
    let best = hillClimb(ev, x0), langkah = best.langkah;
    for (let k = 0; k < goyang; k++) {
      const y = best.krom.slice();
      for (let t = 0; t < 3; t++) { const j = rnd.int(25); y[j] = rnd.int(ev.ukuran[j]); }
      const c = hillClimb(ev, y);
      if (c.skor < best.skor - 1e-9) { langkah += c.langkah + 1; best = c; }
    }
    return { krom: best.krom, langkah };
  }

  /** Menyusun beberapa opsi menu mingguan yang saling berbeda. */
  async function susunBeberapaMinggu(cfg, ev, nMinggu, opsi = {}) {
    const hasil = [], seed0 = cfg.ga.seed;
    for (let w = 0; w < nMinggu; w++) {
      const c = { ...cfg, ga: { ...cfg.ga, seed: seed0 + w } };
      const t0 = performance.now();
      const { krom, riwayat } = await jalankanGA(c, ev, (gen, best) => opsi.onProgress && opsi.onProgress(w, gen, c.ga.generasi, best));
      let akhir = krom, ls = { langkah: 0 };
      const sebelum = ev.metrik(krom);
      if (opsi.lokal !== false) { ls = pencarianLokal(ev, krom, c.ga.seed); akhir = ls.krom; }
      hasil.push({ krom: akhir, riwayat, rinci: ev.rinci(akhir), metrik: ev.metrik(akhir), sebelumLokal: sebelum,
                   langkahLokal: ls.langkah, waktu: (performance.now() - t0) / 1000 });
      ev.catatMinggu(akhir);
      await tunggu();
    }
    return hasil;
  }

  /** Daftar belanja (berat beli = berat BDD / BDD) untuk satu menu mingguan. */
  function daftarBelanja(menu, bahan, porsi) {
    const agg = {};
    menu.forEach((isi) => isi.forEach((r) => r.rincianBahan.forEach((rb) => {
      const a = agg[rb.id] || (agg[rb.id] = { id: rb.id, nama: rb.nama, gramBeli: 0, biaya: 0, sumber: rb.sumber });
      a.gramBeli += rb.beli; a.biaya += rb.biaya;
    })));
    return Object.values(agg).map((a) => ({ ...a, kg: a.gramBeli * porsi / 1000, hargaKg: bahan[a.id].harga_kg,
      total: a.biaya * porsi })).sort((a, b) => b.total - a.total);
  }

  /** Biaya rata-rata per porsi bila semua bahan menu dibeli di satu pasar. */
  function biayaPerPasar(D, menu, faktor) {
    return daftarPasar(D).map(({ pasar, wilayah }) => {
      const { bahan } = siapkanData(D, { faktor, pasar });
      let total = 0, tercatat = 0, semua = 0;
      menu.forEach((isi) => isi.forEach((r) => {
        total += (r.bumbu || 0) * faktor;
        r.komposisi.forEach(([bid, g]) => {
          total += bahan[bid].harga_g_bdd * g * faktor;
          if (bahan[bid].sumber !== "sintetis") { semua++; if (bahan[bid].sumberTampil === pasar) tercatat++; }
        });
      }));
      return { pasar, wilayah, biaya: total / 5, cakupan: semua ? tercatat / semua : 0 };
    }).sort((a, b) => a.biaya - b.biaya);
  }

  function faktorPorsi(cfg) {
    const fp = cfg.faktor_porsi;
    return fp === "auto" || fp == null ? Math.round(cfg.target_gizi.energi.min / ENERGI_ACUAN * 100) / 100 : +fp;
  }

  global.MBG = { KOMPONEN, NAMA_KOMPONEN, HARI, GIZI, rng, median, daftarPasar, siapkanData, Evaluator,
                 jalankanGA, pencarianLokal, susunBeberapaMinggu, daftarBelanja, biayaPerPasar, faktorPorsi };
})(typeof window !== "undefined" ? window : globalThis);
