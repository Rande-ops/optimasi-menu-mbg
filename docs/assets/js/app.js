/* Menu MBG — antarmuka */
(function () {
  "use strict";
  const D = window.MBG_DATA, M = window.MBG;
  const { KOMPONEN, NAMA_KOMPONEN, HARI, GIZI } = M;
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const nf = (d) => new Intl.NumberFormat("id-ID", { minimumFractionDigits: d, maximumFractionDigits: d });
  const fmt = (x, d = 0) => (x == null || isNaN(x) ? "–" : nf(d).format(x));
  const rp = (x) => "Rp" + fmt(Math.round(x));
  const rpJuta = (x) => (x >= 1e9 ? "Rp" + fmt(x / 1e9, 2) + " M" : x >= 1e6 ? "Rp" + fmt(x / 1e6, 1) + " jt" : rp(x));

  const KW = { pokok: "#C28A00", hewani: "#C2412D", nabati: "#7A4BB5", sayur: "#2C8530", buah: "#2470CC" };
  const tint = (hex, t = 0.84) => {
    const [r, g, b] = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16));
    return `rgb(${[r, g, b].map((c) => Math.round(c + (255 - c) * t)).join(",")})`;
  };
  const kvar = (c) => `--k:${KW[c]};--t:${tint(KW[c])}`;
  const LABEL_GIZI = { energi: ["Energi", "kkal"], protein: ["Protein", "g"], lemak: ["Lemak", "g"], karbohidrat: ["Karbohidrat", "g"],
    serat: ["Serat", "g"], zat_besi: ["Zat besi", "mg"], kalsium: ["Kalsium", "mg"] };
  const KELOMPOK = { kelas1_3: "SD kelas 1–3", kelas4_6: "SD kelas 4–6" };
  const SEMUA = "";
  const ALERGI = [
    ["Telur", ["telur"]], ["Udang", ["udang"]], ["Ikan", ["bandeng", "tongkol", "kembung", "teri"]], ["Kacang tanah", ["kacang_tanah"]],
    ["Kedelai (tempe, tahu, kecap)", ["tempe", "tahu", "kecap"]], ["Gluten (terigu)", ["terigu"]], ["Santan", ["santan"]], ["Ayam", ["ayam"]],
  ];
  const pasarList = M.daftarPasar(D);
  const EMOJI_BAHAN = { beras: "🍚", jagung: "🌽", kentang: "🥔", singkong: "🍠", ubi_jalar: "🍠", ayam: "🍗", telur: "🥚",
    bandeng: "🐟", tongkol: "🐟", kembung: "🐟", teri: "🐟", udang: "🦐", tempe: "🫘", tahu: "🫘", kacang_hijau: "🫘",
    bayam: "🥬", kangkung: "🥬", sawi: "🥬", daun_singkong: "🥬", kol: "🥬", wortel: "🥕", kacang_panjang: "🥗", buncis: "🥗",
    labu_siam: "🥒", ketimun: "🥒", tomat: "🍅", pisang: "🍌", pepaya: "🥭", jeruk: "🍊", melon: "🍈", semangka: "🍉",
    salak: "🌰", apel: "🍎", nanas: "🍍" };
  const EMOJI_RESEP = { P03: "🌽", P04: "🍛", H05: "🍳", H06: "🍳", H09: "🍳", H03: "🍲", H14: "🍲", S01: "🍲", S03: "🍲", N15: "🥣" };
  const EMOJI_KOMP = { pokok: "🍚", hewani: "🍗", nabati: "🫘", sayur: "🥬", buah: "🍌" };
  const ikon = (r) => EMOJI_RESEP[r.id] || EMOJI_BAHAN[r.bahan_utama] || EMOJI_KOMP[r.komponen];
  // kelompok belanja
  const KAT_BAHAN = { lauk: ["ayam", "telur", "bandeng", "tongkol", "kembung", "udang", "teri", "tempe", "tahu", "kacang_hijau", "kacang_tanah"],
    pokok: ["beras", "jagung", "kentang", "terigu", "singkong", "ubi_jalar"], bumbu: ["minyak", "gula_jawa", "gula_pasir", "kecap", "santan"] };
  const katBahan = (id) => Object.keys(KAT_BAHAN).find((k) => KAT_BAHAN[k].includes(id)) || "sayur";
  const NAMA_KAT = { semua: "Semua", lauk: "🍗 Lauk", pokok: "🍚 Pokok", sayur: "🥬 Sayur & buah", bumbu: "🧂 Bumbu" };
  const cekBelanja = (() => { try { return new Set(JSON.parse(localStorage.getItem("mbg-cek") || "[]")); } catch (e) { return new Set(); } })();
  const simpanCek = () => { try { localStorage.setItem("mbg-cek", JSON.stringify([...cekBelanja])); } catch (e) { /* abaikan */ } };
  const IKON_STAT = [`<path d="M4 11h16a8 8 0 0 1-16 0Z"/><path d="M8 7c0-1.5 1-2 1-3M12 7c0-1.5 1-2 1-3M16 7c0-1.5 1-2 1-3"/>`,`<path d="M5 19c0-8 6-14 14-14 0 8-6 14-14 14Z"/><path d="M5 19 13 11"/>`,`<path d="M4 9 5.5 4h13L20 9"/><path d="M4 9h16v2a3 3 0 0 1-5.3 2 3 3 0 0 1-5.4 0A3 3 0 0 1 4 11Z"/><path d="M5 13v7h14v-7"/>`,`<path d="M5 20V10M12 20V4M19 20v-7"/>`];
  const bahanById = Object.fromEntries(D.bahan.map((b) => [b.id, b]));
  const clone = (o) => JSON.parse(JSON.stringify(o));
  const state = { hasil: null, minggu: 0, contoh: null };

  // ------------------------------------------------------------------ router
  const pages = $$(".page");
  function route() {
    let h = location.hash.slice(1) || "beranda";
    let anchor = null;
    if (!pages.some((p) => p.dataset.page === h)) {
      const el = document.getElementById(h);
      const pg = el && el.closest(".page");
      if (pg) { anchor = el; h = pg.dataset.page; } else h = "beranda";
    }
    pages.forEach((p) => (p.hidden = p.dataset.page !== h));
    $$(".nav a").forEach((a) => a.toggleAttribute("aria-current", a.getAttribute("href") === "#" + h && !a.classList.contains("nav-cta")));
    $$(".nav a[aria-current]").forEach((a) => a.setAttribute("aria-current", "page"));
    const cur = $(".nav a[aria-current]"); if (cur) $("#nav").scrollTo({ left: cur.offsetLeft - 24, behavior: "smooth" });
    if (anchor) anchor.scrollIntoView({ block: "start" }); else window.scrollTo(0, 0);
    document.title = ({ beranda: "Menu MBG · Optimasi Menu Makan Bergizi Gratis", susun: "Susun Menu · Menu MBG", resep: "Resep · Menu MBG",
      harga: "Harga Pasar · Menu MBG", metode: "Metode & Evaluasi · Menu MBG", panduan: "Panduan · Menu MBG" })[h];
    if (h === "susun" && !state.hasil && !state.berjalan) jalankan();
    if (h === "harga") renderHarga();
    if (h === "metode") renderMetode();
  }
  window.addEventListener("hashchange", route);

  // ------------------------------------------------------------------ helpers
  function unduhCSV(nama, rows) {
    // pemisah ";" dan koma desimal agar langsung terbaca Excel berbahasa Indonesia
    const sel = (v) => {
      if (typeof v === "number") v = Number.isInteger(v) ? String(v) : String(Math.round(v * 100) / 100).replace(".", ",");
      v = v == null ? "" : String(v);
      return /[;"\n]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v;
    };
    const csv = "﻿" + rows.map((r) => r.map(sel).join(";")).join("\r\n");
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([csv], { type: "text/csv;charset=utf-8" }));
    a.download = nama; document.body.appendChild(a); a.click();
    setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 500);
  }
  const modal = $("#modal");
  function bukaModal(judul, html) {
    $("#modal-title").textContent = judul; $("#modal-body").innerHTML = html;
    if (!modal.open) modal.showModal();
  }
  $("#modal-close").addEventListener("click", () => modal.close());
  modal.addEventListener("click", (e) => { if (e.target === modal) modal.close(); });

  function ompreng(isi, besar) {
    return `<div class="ompreng">${isi.map((r) => `<div class="sekat${besar ? " sekat-lg" : ""}" style="grid-area:${r.komponen};${kvar(r.komponen)}" title="${esc(NAMA_KOMPONEN[r.komponen] + ": " + r.nama)}"><b>${esc(r.nama)}</b></div>`).join("")}</div>`;
  }
  const legenda = () => `<div class="legend">${KOMPONEN.map((c) => `<span style="${kvar(c)}">${NAMA_KOMPONEN[c]}</span>`).join("")}</div>`;

  /** Status satu hari: daftar masalah + tingkat terburuk. */
  function statusHari(ev, hari) {
    const msg = []; let lvl = "ok";
    GIZI.forEach((k) => {
      const s = ev.statusGizi(k, hari.gizi[k]);
      if (s.s !== "ok") { msg.push(`${LABEL_GIZI[k][0]} ${s.arah} ${fmt(s.d * 100)}%`); if (s.s === "jauh" || lvl === "ok") lvl = s.s === "jauh" ? "jauh" : lvl === "jauh" ? "jauh" : "dekat"; }
    });
    if (hari.biaya > ev.B) { const d = (hari.biaya - ev.B) / ev.B; msg.push(`Biaya lebih ${fmt(d * 100)}%`); lvl = d > 0.1 ? "jauh" : lvl === "jauh" ? "jauh" : "dekat"; }
    return { msg, lvl };
  }

  // ------------------------------------------------------------------ form
  const form = $("#form");
  function isiPasar() {
    const sel = $("#pasar");
    sel.innerHTML = `<option value="">Semua pasar (median 10 pasar)</option>` +
      ["Kota Yogyakarta", "Kabupaten Sleman"].map((w) => `<optgroup label="${w}">${pasarList.filter((p) => p.wilayah === w)
        .map((p) => `<option value="${esc(p.pasar)}">${esc(p.pasar)}</option>`).join("")}</optgroup>`).join("");
  }
  function isiAlergi() {
    $("#alergi").innerHTML = ALERGI.map(([lab, ids], i) => `<label class="chip"><input type="checkbox" data-grup="${i}" value="${ids.join(",")}"><span>${lab}</span></label>`).join("");
    $("#bahan-lain").innerHTML = [...D.bahan].sort((a, b) => a.nama.localeCompare(b.nama))
      .map((b) => `<label class="chip"><input type="checkbox" value="${b.id}"><span>${esc(b.nama)}</span></label>`).join("");
  }
  function terapkanPreset(key) {
    const p = D.preset[key];
    $("#porsi").value = p.jumlah_porsi; $("#anggaran").value = p.harga_per_porsi;
    $("#target").innerHTML = `<span class="th">Zat gizi</span><span class="th">Min</span><span class="th">Maks</span>` +
      GIZI.map((k) => { const t = p.target_gizi[k], [lab, sat] = LABEL_GIZI[k];
        return `<label for="t-${k}-min">${lab} <span class="muted">(${sat})</span></label>
        <input id="t-${k}-min" type="number" min="0" step="any" value="${t.min ?? ""}" aria-label="${lab} minimum">
        <input id="t-${k}-max" type="number" min="0" step="any" value="${t.maks ?? ""}" placeholder="–" aria-label="${lab} maksimum">`; }).join("");
    const g = p.ga;
    $("#ga-pop").value = g.populasi; $("#ga-gen").value = g.generasi; $("#ga-pc").value = g.p_crossover; $("#ga-pm").value = g.p_mutasi;
    $("#ga-seed").value = g.seed; $("#ga-ww").value = p.bobot.w_W;
  }
  function bacaForm() {
    const key = form.kelompok.value, cfg = clone(D.preset[key]);
    const num = (id, def) => { const v = parseFloat($(id).value); return isNaN(v) ? def : v; };
    cfg.kelompok = key;
    cfg.jumlah_porsi = Math.max(1, Math.round(num("#porsi", cfg.jumlah_porsi)));
    cfg.harga_per_porsi = Math.max(1000, num("#anggaran", cfg.harga_per_porsi));
    GIZI.forEach((k) => {
      const lo = parseFloat($(`#t-${k}-min`).value), hi = parseFloat($(`#t-${k}-max`).value);
      cfg.target_gizi[k].min = isNaN(lo) ? 0 : lo; cfg.target_gizi[k].maks = isNaN(hi) || hi <= 0 ? null : hi;
    });
    Object.assign(cfg.ga, { populasi: Math.round(num("#ga-pop", 100)), generasi: Math.round(num("#ga-gen", 300)),
      p_crossover: num("#ga-pc", 0.8), p_mutasi: num("#ga-pm", 0.04), seed: Math.round(num("#ga-seed", 42)) });
    cfg.ga.populasi = Math.min(500, Math.max(10, cfg.ga.populasi)); cfg.ga.generasi = Math.min(2000, Math.max(10, cfg.ga.generasi));
    cfg.bobot.w_W = num("#ga-ww", 0.5);
    cfg.bentuk_penalti = $("#penalti").value;
    cfg.min_hari_nasi = +$("#nasi").value;
    cfg.pasar = $("#pasar").value || null;
    cfg.hindari = new Set($$("#alergi input:checked, #bahan-lain input:checked").flatMap((i) => i.value.split(",")));
    cfg.minggu = +$("#minggu").value;
    cfg.lokal = $("#lokal").checked;
    return cfg;
  }
  form.addEventListener("change", (e) => { if (e.target.name === "kelompok") terapkanPreset(e.target.value); });
  form.addEventListener("submit", (e) => { e.preventDefault(); jalankan(); });
  $("#btn-reset").addEventListener("click", () => {
    form.reset(); terapkanPreset(form.kelompok.value);
    $("#minggu").value = "4"; $("#nasi").value = "3"; $("#penalti").value = "kuadrat"; $("#lokal").checked = true;
  });

  // ------------------------------------------------------------------ run
  async function jalankan() {
    if (state.berjalan) return;
    const cfg = bacaForm();
    const faktor = M.faktorPorsi(cfg);
    const prep = M.siapkanData(D, { faktor, pasar: cfg.pasar, hindari: cfg.hindari });
    if (prep.kosong.length) {
      $("#results").innerHTML = `<div class="alert">Tidak ada resep tersisa untuk komponen <b>${prep.kosong.map((c) => NAMA_KOMPONEN[c]).join(", ")}</b> setelah bahan yang dihindari dikeluarkan. Kurangi bahan yang dihindari.</div>`;
      return;
    }
    if (cfg.min_hari_nasi && !prep.perKomp.pokok.some((r) => r.nasi)) cfg.min_hari_nasi = 0;
    state.berjalan = true;
    const btn = $("#btn-run"); btn.disabled = true; btn.textContent = "Menyusun…";
    $("#progress").hidden = false;
    const ev = new M.Evaluator(cfg, prep.perKomp);
    const t0 = performance.now();
    try {
      const minggu = await M.susunBeberapaMinggu(cfg, ev, cfg.minggu, {
        lokal: cfg.lokal,
        onProgress: (w, gen, maks) => {
          const p = (w + Math.min(1, gen / Math.max(60, maks * 0.4))) / cfg.minggu;
          $("#progress-fill").style.width = Math.min(100, p * 100) + "%";
          $("#progress-text").textContent = `Minggu ${w + 1} dari ${cfg.minggu} · generasi ${gen}`;
        },
      });
      state.hasil = { cfg, prep, ev, faktor, minggu, waktu: (performance.now() - t0) / 1000 };
      state.minggu = 0;
      renderHasil();
      if (window.matchMedia("(max-width: 960px)").matches) $("#results").scrollIntoView({ behavior: "smooth", block: "start" });
    } catch (err) {
      console.error(err);
      $("#results").innerHTML = `<div class="alert">Penyusunan menu gagal: ${esc(err.message)}. Coba kembalikan pengaturan default lalu jalankan lagi.</div>`;
    } finally {
      state.berjalan = false; btn.disabled = false; btn.textContent = "Susun menu";
      $("#progress-fill").style.width = "100%"; $("#progress-text").textContent = state.hasil ? `Selesai dalam ${fmt(state.hasil.waktu, 1)} detik` : "";
    }
  }

  // ------------------------------------------------------------------ results
  function renderHasil() {
    const H = state.hasil, { cfg, ev } = H;
    const tabs = H.minggu.map((w, i) => {
      const dots = w.rinci.hari.map((h) => `<i class="${statusHari(ev, h).lvl}"></i>`).join("");
      return `<button class="week-tab" role="tab" aria-selected="${i === state.minggu}" data-w="${i}">
        <b>Minggu ${i + 1}${w.diubah ? ' <span class="tag tag-new">diubah</span>' : ""}</b><span>${rp(w.metrik.biayaRata)} · ${w.metrik.hariLayak}/5 hari sesuai</span><div class="dots" aria-hidden="true">${dots}</div></button>`;
    }).join("");
    const pasarLabel = cfg.pasar || "Median 10 pasar";
    const hindari = [...cfg.hindari].map((id) => bahanById[id].nama);
    $("#results").innerHTML = `
      <div class="section section-head summary-card">
        <div><span class="kicker">${H.minggu.length > 1 ? `Siklus menu ${H.minggu.length} minggu` : "Menu mingguan"} · ${KELOMPOK[cfg.kelompok]}</span><h2 style="font-size:1.25rem;margin:2px 0 0">Hasil penyusunan menu</h2>
        <p>${esc(pasarLabel)} · anggaran ${rp(cfg.harga_per_porsi)}/porsi · ${fmt(cfg.jumlah_porsi)} porsi/hari${cfg.min_hari_nasi ? ` · nasi ≥ ${cfg.min_hari_nasi} hari` : ""}${hindari.length ? ` · tanpa ${esc(hindari.join(", "))}` : ""}</p></div>
        <div class="actions">
          <button class="btn btn-ghost btn-sm" id="aksi-cetak">🖨️ Cetak / PDF</button>
          <button class="btn btn-primary btn-sm" id="aksi-menu">📥 Unduh menu (CSV)</button>
        </div>
      </div>
      ${H.minggu.length > 1 ? `<div class="week-tabs" role="tablist" aria-label="Opsi minggu">${tabs}</div>` : ""}
      <div id="week-view"></div>`;
    $$(".week-tab").forEach((b) => b.addEventListener("click", () => {
      state.minggu = +b.dataset.w;
      $$(".week-tab").forEach((x) => x.setAttribute("aria-selected", x === b));
      renderMinggu();
    }));
    $("#aksi-cetak").addEventListener("click", cetak);
    $("#aksi-menu").addEventListener("click", unduhMenu);
    renderMinggu();
  }

  function renderMinggu() {
    const H = state.hasil, { cfg, ev, prep } = H, W = H.minggu[state.minggu], R = W.rinci, m = W.metrik;
    const total = R.hari.reduce((s, h) => s + h.biaya, 0) * cfg.jumlah_porsi;
    const pakai = m.biayaRata / cfg.harga_per_porsi;
    const belanja = M.daftarBelanja(R.menu, prep.bahan, cfg.jumlah_porsi);

    const hari = R.menu.map((isi, d) => {
      const st = statusHari(ev, R.hari[d]);
      return `<button class="day day-list" data-d="${d}" aria-label="Rincian dan ganti hidangan ${HARI[d]}">
        <div class="day-head"><b>${HARI[d]}</b><span class="cost-pill">${rp(R.hari[d].biaya)}</span></div>
        <ul>${isi.map((r) => `<li style="${kvar(r.komponen)}" title="${esc(NAMA_KOMPONEN[r.komponen])}"><span class="em" aria-hidden="true">${ikon(r)}</span><span>${esc(r.nama)}</span></li>`).join("")}</ul>
        <div class="status ${st.lvl}">${st.lvl === "ok" ? "✓ Semua target terpenuhi" : "⚠ " + esc(st.msg.join(", "))}</div></button>`;
    }).join("");

    // tabel gizi: baris zat gizi, kolom hari
    const head = `<tr><th class="sticky">Zat gizi</th><th>Target</th>${HARI.map((h) => `<th class="n">${h}</th>`).join("")}</tr>`;
    const rows = GIZI.map((k) => {
      const [lo, hi] = ev.T[k], [lab, sat] = LABEL_GIZI[k], dp = k === "energi" || k === "kalsium" ? 0 : 1;
      const target = hi ? `${fmt(lo, dp)}–${fmt(hi, dp)}` : `≥ ${fmt(lo, dp)}`;
      return `<tr><td class="sticky"><b>${lab}</b> <small>${sat}</small></td><td>${target}</td>${R.hari.map((h) => {
        const s = ev.statusGizi(k, h.gizi[k]);
        return `<td class="n c-${s.s}" title="${s.s === "ok" ? "Sesuai target" : (s.arah === "kurang" ? "Kurang " : "Lebih ") + fmt(s.d * 100) + "%"}">${fmt(h.gizi[k], dp)}</td>`;
      }).join("")}</tr>`;
    }).join("") + `<tr><td class="sticky"><b>Biaya</b> <small>Rp</small></td><td>≤ ${fmt(ev.B)}</td>${R.hari.map((h) => {
      const s = h.biaya <= ev.B ? "ok" : (h.biaya - ev.B) / ev.B <= 0.1 ? "dekat" : "jauh";
      return `<td class="n c-${s}">${fmt(h.biaya)}</td>`; }).join("")}</tr>`;

    // biaya per hari
    const maks = Math.max(ev.B * 1.15, ...R.hari.map((h) => h.biaya));
    const barHari = R.hari.map((h, d) => `<div class="bar-row"><span>${HARI[d]}</span><div class="bar-track">
      <div class="bar-fill${h.biaya > ev.B ? " over" : ""}" style="width:${(h.biaya / maks) * 100}%"></div>
      ${d === 0 ? `<div class="bar-limit" data-l="Anggaran ${rp(ev.B)}" style="left:${(ev.B / maks) * 100}%"></div>` : `<div class="bar-limit" style="left:${(ev.B / maks) * 100}%"></div>`}
      </div><span class="v">${rp(h.biaya)}</span></div>`).join("");

    // biaya per pasar
    const pp = M.biayaPerPasar(D, R.menu, H.faktor);
    const mp = Math.max(...pp.map((p) => p.biaya), ev.B) * 1.02, minp = pp[0].biaya;
    const barPasar = pp.map((p) => `<div class="bar-row${p.pasar === cfg.pasar ? " sel" : ""}" title="${esc(p.pasar)} (${esc(p.wilayah)}): ${Math.round(p.cakupan * 100)}% bahan tercatat di pasar ini">
      <span>${esc(p.pasar.replace("Pasar ", ""))}</span><div class="bar-track"><div class="bar-fill${p.pasar === cfg.pasar ? "" : " dim"}" style="width:${(p.biaya / mp) * 100}%"></div>
      <div class="bar-limit" style="left:${(ev.B / mp) * 100}%"></div></div>
      <span class="v">${p.biaya === minp ? rp(p.biaya) : "+" + fmt(p.biaya - minp)}</span></div>`).join("");

    const totalBelanja = belanja.reduce((s, b) => s + b.total, 0);
    const tBelanja = `<table class="tbl tbl-cek"><thead><tr><th class="cek-col"><span class="sr">Sudah dibeli</span>✓</th><th class="sticky">Bahan</th><th class="n">Berat beli</th><th class="n">Harga/kg</th><th class="n">Perkiraan biaya</th><th>Sumber harga</th></tr></thead>
      <tbody>${belanja.map((b) => { const key = `${state.minggu}:${b.id}`, on = cekBelanja.has(key);
        return `<tr data-kat="${katBahan(b.id)}" class="${on ? "done" : ""}"><td class="cek-col"><input type="checkbox" data-key="${key}" ${on ? "checked" : ""} aria-label="Sudah membeli ${esc(b.nama)}"></td><td class="sticky">${esc(b.nama)}</td><td class="n">${fmt(b.kg, 1)} kg</td><td class="n">${rp(b.hargaKg)}</td><td class="n">${rp(b.total)}</td>
      <td>${b.sumber.startsWith("Sintetis") ? `<span class="tag tag-warn">sintetis</span>` : esc(b.sumber)}</td></tr>`; }).join("")}</tbody>
      <tfoot><tr><td class="cek-col"></td><td class="sticky">Total semua bahan</td><td></td><td></td><td class="n">${rp(totalBelanja)}</td><td></td></tr></tfoot></table>`;

    $("#week-view").innerHTML = `
      <div class="kpis">
        <div class="kpi"><span>Biaya rata-rata / porsi</span><b>${rp(m.biayaRata)}</b><small>${fmt(pakai * 100)}% dari anggaran ${rp(cfg.harga_per_porsi)}</small>
          <div class="meter"><i style="width:${Math.min(100, pakai * 100)}%;${pakai > 1 ? "background:var(--jauh)" : ""}"></i></div></div>
        <div class="kpi"><span>Hari memenuhi semua target</span><b>${m.hariLayak} / 5</b><small>${m.hariLayak === 5 ? "Gizi dan anggaran aman" : "Lihat status tiap hari"}</small>
          <div class="meter"><i style="width:${m.hariLayak * 20}%"></i></div></div>
        <div class="kpi"><span>Total belanja seminggu</span><b>${rpJuta(total)}</b><small>untuk ${fmt(cfg.jumlah_porsi)} porsi × 5 hari</small></div>
        <div class="kpi"><span>Variasi</span><b>${m.resepBerbeda} resep</b><small>berbeda (di luar makanan pokok), nasi ${R.nasi} hari</small></div>
      </div>

      <section class="section">
        <div class="section-head"><div><h2>Menu Senin–Jumat</h2><p>Klik kartu hari untuk melihat rincian gizi atau mengganti hidangan.</p></div>${legenda()}</div>
        <div class="week">${hari}</div>
      </section>

      <section class="section">
        <div class="section-head"><div><h2>Pemenuhan gizi per porsi</h2><p>Hijau sesuai target · kuning meleset ≤ 10% · merah meleset > 10%.</p></div></div>
        <div class="table-wrap"><table class="tbl"><thead>${head}</thead><tbody>${rows}</tbody></table></div>
      </section>

      <div class="two-col">
        <section class="section">
          <div class="section-head"><div><h2>Biaya per hari</h2><p>Garis hitam = batas anggaran per porsi.</p></div></div>
          <div class="bars bars-pad">${barHari}</div>
        </section>
        <section class="section">
          <div class="section-head"><div><h2>Biaya menu ini di tiap pasar</h2><p>Rata-rata per porsi; angka + adalah selisih dari pasar termurah.</p></div></div>
          <div class="bars">${barPasar}</div>
        </section>
      </div>

      <section class="section">
        <div class="section-head"><div><h2>Daftar belanja mingguan</h2><p>Berat beli sudah memperhitungkan bagian yang dapat dimakan (BDD), untuk ${fmt(cfg.jumlah_porsi)} porsi/hari. Centang bahan yang sudah dibeli.</p>
          <div class="chips seg-chips" id="kat-belanja" role="group" aria-label="Filter kategori">${Object.entries(NAMA_KAT).map(([k, l]) => `<button type="button" class="chip-btn" data-kat="${k}" aria-pressed="${k === "semua"}">${l}</button>`).join("")}</div></div>
          <div class="actions"><button class="btn btn-ghost btn-sm" id="aksi-belanja">Unduh daftar belanja (CSV)</button></div></div>
        <div class="table-wrap" style="max-height:440px">${tBelanja}</div>
      </section>

      <section class="section">
        <div class="section-head"><div><h2>Proses algoritma</h2><p>${W.riwayat.length} generasi GA dalam ${fmt(W.waktu, 2)} detik${cfg.lokal ? ` · pencarian lokal ${W.langkahLokal} perbaikan (hari sesuai ${W.sebelumLokal.hariLayak} → ${m.hariLayak})` : ""} · F = ${fmt(m.F, 2)}</p></div></div>
        <div class="chart">${grafikGaris([{ data: W.riwayat.map((r) => r[1]), warna: "var(--brand)", nama: "Fitness terbaik" },
          { data: W.riwayat.map((r) => r[2]), warna: "#9DBFB1", nama: "Rata-rata populasi" }], "Generasi")}</div>
      </section>`;

    $$("#week-view .day").forEach((b) => b.addEventListener("click", () => detailHari(+b.dataset.d)));
    $$("#kat-belanja button").forEach((b) => b.addEventListener("click", () => {
      $$("#kat-belanja button").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
      $$("#week-view .tbl-cek tbody tr").forEach((tr) => (tr.hidden = b.dataset.kat !== "semua" && tr.dataset.kat !== b.dataset.kat));
    }));
    $$("#week-view .tbl-cek tbody input").forEach((c) => c.addEventListener("change", () => {
      c.checked ? cekBelanja.add(c.dataset.key) : cekBelanja.delete(c.dataset.key);
      c.closest("tr").classList.toggle("done", c.checked); simpanCek();
    }));
    $("#aksi-belanja").addEventListener("click", () => unduhCSV(`daftar_belanja_minggu${state.minggu + 1}.csv`,
      [["bahan", "berat_beli_kg", "harga_per_kg", "perkiraan_biaya", "sumber_harga"],
       ...belanja.map((b) => [b.nama, Math.round(b.kg * 10) / 10, b.hargaKg, Math.round(b.total), b.sumber])]));
  }

  function detailHari(d) {
    const H = state.hasil, { ev } = H, W = H.minggu[state.minggu], R = W.rinci, isi = R.menu[d], h = R.hari[d];
    const st = statusHari(ev, h);
    const kol = ["energi", "protein", "lemak", "karbohidrat", "serat", "zat_besi", "kalsium"];
    const rows = isi.map((r) => `<tr><td class="sticky"><span class="tag tag-k" style="${kvar(r.komponen)}">${NAMA_KOMPONEN[r.komponen]}</span><br><a href="#resep" data-r="${r.id}">${esc(r.nama)}</a></td>
      <td class="n">${fmt(r.biaya)}</td>${kol.map((k) => `<td class="n">${fmt(r.gizi[k], k === "energi" || k === "kalsium" ? 0 : 1)}</td>`).join("")}</tr>`).join("");
    const tot = `<tr><td class="sticky">Total</td><td class="n">${fmt(h.biaya)}</td>${kol.map((k) => { const s = ev.statusGizi(k, h.gizi[k]);
      return `<td class="n c-${s.s}">${fmt(h.gizi[k], k === "energi" || k === "kalsium" ? 0 : 1)}</td>`; }).join("")}</tr>`;
    bukaModal(`${HARI[d]} · Minggu ${state.minggu + 1}`, `
      <div class="modal-grid"><div>${ompreng(isi, true)}</div>
      <div><div class="status ${st.lvl}" style="margin-top:0">${st.lvl === "ok" ? "✓ Semua target gizi dan anggaran terpenuhi" : "⚠ " + esc(st.msg.join(", "))}</div>
      <p class="small muted" style="margin-top:10px">Biaya ${rp(h.biaya)} dari anggaran ${rp(ev.B)} per porsi (${fmt(h.biaya / ev.B * 100)}%).</p>
      <div class="swap"><p class="swap-title">Ganti hidangan</p>
      ${isi.map((r, i) => { const c = KOMPONEN[i], g = W.krom[5 * d + i];
        return `<label class="swap-row"><span style="${kvar(c)}">${NAMA_KOMPONEN[c]}</span><select data-i="${i}" aria-label="Ganti ${NAMA_KOMPONEN[c]} hari ${HARI[d]}">${H.prep.perKomp[c].map((x, v) =>
          `<option value="${v}"${v === g ? " selected" : ""}>${esc(x.nama)} · ${rp(x.biaya)}</option>`).join("")}</select></label>`; }).join("")}
      ${W.asli && W.asli[d].join() !== W.krom.slice(5 * d, 5 * d + 5).join() ? `<button type="button" class="btn btn-text btn-sm" id="swap-reset">Kembalikan pilihan algoritma untuk ${HARI[d]}</button>` : ""}
      </div></div></div>
      <h3>Biaya dan gizi tiap hidangan (per porsi)</h3>
      <div class="table-wrap"><table class="tbl"><thead><tr><th class="sticky">Hidangan</th><th class="n">Rp</th>${kol.map((k) => `<th class="n">${LABEL_GIZI[k][0]}<br><small>${LABEL_GIZI[k][1]}</small></th>`).join("")}</tr></thead>
      <tbody>${rows}</tbody><tfoot>${tot}</tfoot></table></div>`);
    $$("#modal-body a[data-r]").forEach((a) => a.addEventListener("click", (e) => { e.preventDefault(); detailResep(a.dataset.r, H.prep); }));
    $$("#modal-body .swap select").forEach((sel) => sel.addEventListener("change", () => {
      const k = W.krom.slice(); k[5 * d + +sel.dataset.i] = +sel.value; gantiMenu(W, k, d, sel.dataset.i);
    }));
    const rs = $("#swap-reset");
    if (rs) rs.addEventListener("click", () => {
      const k = W.krom.slice(); W.asli[d].forEach((v, i) => (k[5 * d + i] = v)); gantiMenu(W, k, d);
    });
  }

  /** Ganti hidangan secara manual; perhitungan biaya dan gizi tetap memakai evaluator yang sama. */
  function gantiMenu(W, krom, d, fokus) {
    const ev = state.hasil.ev;
    if (!W.asli) W.asli = HARI.map((_, i) => W.krom.slice(5 * i, 5 * i + 5));
    W.krom = krom; W.rinci = ev.rinci(krom); W.metrik = ev.metrik(krom);
    W.diubah = W.asli.some((a, i) => a.join() !== krom.slice(5 * i, 5 * i + 5).join());
    const y = window.scrollY;
    renderHasil(); window.scrollTo(0, y);
    detailHari(d);
    if (fokus != null) { const el = $(`#modal-body .swap select[data-i="${fokus}"]`); if (el) el.focus(); }
  }

  function unduhMenu() {
    const H = state.hasil, { ev, cfg } = H, rows = [["minggu", "hari", ...KOMPONEN.map((c) => NAMA_KOMPONEN[c]), "biaya_per_porsi", "biaya_total", ...GIZI, "status"]];
    H.minggu.forEach((w, i) => w.rinci.menu.forEach((isi, d) => {
      const h = w.rinci.hari[d], st = statusHari(ev, h);
      rows.push([i + 1, HARI[d], ...isi.map((r) => r.nama), Math.round(h.biaya), Math.round(h.biaya * cfg.jumlah_porsi),
        ...GIZI.map((k) => Math.round(h.gizi[k] * 10) / 10), st.lvl === "ok" ? "semua target terpenuhi" : st.msg.join(", ")]);
    }));
    unduhCSV("menu_mbg.csv", rows);
  }

  function cetak() {
    const H = state.hasil, { ev, cfg, prep } = H;
    const w = H.minggu[state.minggu], R = w.rinci;
    const belanja = M.daftarBelanja(R.menu, prep.bahan, cfg.jumlah_porsi);
    $("#print-area").innerHTML = `
      <div class="pr-head"><div><h1>Menu Makan Bergizi Gratis · Minggu ${state.minggu + 1}</h1>
      <p>${KELOMPOK[cfg.kelompok]} · ${esc(cfg.pasar || "Harga median 10 pasar")} · anggaran ${rp(cfg.harga_per_porsi)}/porsi · ${fmt(cfg.jumlah_porsi)} porsi/hari</p></div>
      <p>Rata-rata ${rp(w.metrik.biayaRata)}/porsi · ${w.metrik.hariLayak}/5 hari memenuhi semua target</p></div>
      <div class="pr-week">${R.menu.map((isi, d) => { const h = R.hari[d], st = statusHari(ev, h);
        return `<div class="pr-day"><h3>${HARI[d]}</h3><ul>${isi.map((r) => `<li><i>${NAMA_KOMPONEN[r.komponen]}</i>${esc(r.nama)}</li>`).join("")}</ul>
        <small>${fmt(h.gizi.energi)} kkal · protein ${fmt(h.gizi.protein, 1)} g · lemak ${fmt(h.gizi.lemak, 1)} g<br>${rp(h.biaya)}/porsi · ${st.lvl === "ok" ? "✓ sesuai target" : esc(st.msg.join(", "))}</small></div>`; }).join("")}</div>
      <table class="tbl"><thead><tr><th>Zat gizi</th><th>Target</th>${HARI.map((h) => `<th>${h}</th>`).join("")}</tr></thead><tbody>
      ${GIZI.map((k) => { const [lo, hi] = ev.T[k]; return `<tr><td>${LABEL_GIZI[k][0]} (${LABEL_GIZI[k][1]})</td><td>${hi ? fmt(lo, 1) + "–" + fmt(hi, 1) : "≥ " + fmt(lo, 1)}</td>${R.hari.map((h) => `<td>${fmt(h.gizi[k], 1)}</td>`).join("")}</tr>`; }).join("")}
      </tbody></table>
      <div class="pr-break"></div>
      <div class="pr-head"><div><h1>Daftar belanja · Minggu ${state.minggu + 1}</h1><p>${fmt(cfg.jumlah_porsi)} porsi/hari × 5 hari, berat beli termasuk bagian tidak dimakan</p></div></div>
      <table class="tbl"><thead><tr><th>Bahan</th><th>Berat beli</th><th>Harga/kg</th><th>Perkiraan biaya</th><th>Sumber harga</th></tr></thead><tbody>
      ${belanja.map((b) => `<tr><td>${esc(b.nama)}</td><td>${fmt(b.kg, 1)} kg</td><td>${rp(b.hargaKg)}</td><td>${rp(b.total)}</td><td>${esc(b.sumber)}</td></tr>`).join("")}</tbody></table>
      <p style="margin-top:8px;color:#555">Dibuat dengan Menu MBG. Draf perencanaan; tinjau bersama ahli gizi sebelum dipakai.</p>`;
    window.print();
  }

  // ------------------------------------------------------------------ grafik garis (SVG)
  function grafikGaris(seri, labelX, opsi = {}) {
    const W = 640, Hh = opsi.tinggi || 190, pl = 44, pr = 12, pt = 10, pb = 28;
    const n = Math.max(...seri.map((s) => s.data.length));
    const semua = seri.flatMap((s) => s.data);
    let lo = Math.min(...semua), hi = Math.max(...semua); const pad = (hi - lo) * 0.08 || 0.001; lo -= pad; hi += pad;
    const x = (i) => pl + (i / Math.max(1, n - 1)) * (W - pl - pr), y = (v) => pt + (1 - (v - lo) / (hi - lo)) * (Hh - pt - pb);
    const ticks = [0, 0.5, 1].map((t) => lo + t * (hi - lo));
    const xt = [0, Math.floor((n - 1) / 2), n - 1];
    return `<div class="chart-legend">${seri.map((s) => `<span style="--c:${s.warna}">${esc(s.nama)}</span>`).join("")}</div><svg viewBox="0 0 ${W} ${Hh}" role="img" aria-label="Grafik ${esc(seri.map((s) => s.nama).join(" dan "))}">
      ${ticks.map((t) => `<line class="axis" x1="${pl}" x2="${W - pr}" y1="${y(t)}" y2="${y(t)}" stroke-dasharray="${t === ticks[0] ? "" : "3 4"}"/><text x="${pl - 6}" y="${y(t) + 4}" text-anchor="end">${fmt(t, 3)}</text>`).join("")}
      ${xt.map((i, k) => `<text x="${x(i)}" y="${Hh - 8}" text-anchor="${k === 2 ? "end" : k ? "middle" : "start"}">${k === 2 ? labelX + " " : ""}${i + 1}</text>`).join("")}
      ${seri.map((s) => `<polyline fill="none" stroke="${s.warna}" stroke-width="${s.tebal || 2.2}" stroke-linejoin="round" points="${s.data.map((v, i) => `${x(i).toFixed(1)},${y(v).toFixed(1)}`).join(" ")}"/>`).join("")}
    </svg>`;
  }

  // ------------------------------------------------------------------ resep
  const prepDefault = M.siapkanData(D, { faktor: 1 });
  const filterKomp = new Set();
  function renderResep() {
    const q = $("#cari-resep").value.trim().toLowerCase(), urut = $("#urut-resep").value;
    let list = prepDefault.semua.filter((r) => (!filterKomp.size || filterKomp.has(r.komponen)) &&
      (!q || r.nama.toLowerCase().includes(q) || r.rincianBahan.some((b) => b.nama.toLowerCase().includes(q))));
    const key = { biaya: (r) => r.biaya, protein: (r) => -r.gizi.protein, energi: (r) => -r.gizi.energi }[urut];
    if (key) list.sort((a, b) => key(a) - key(b));
    else list.sort((a, b) => KOMPONEN.indexOf(a.komponen) - KOMPONEN.indexOf(b.komponen) || a.id.localeCompare(b.id, "id", { numeric: true }));
    $("#count-resep").textContent = `${list.length} dari ${prepDefault.semua.length} resep`;
    $("#grid-resep").innerHTML = list.map((r) => `<button class="recipe" style="${kvar(r.komponen)}" data-r="${r.id}">
      <div class="recipe-art"><span class="tag tag-k" style="${kvar(r.komponen)}">${NAMA_KOMPONEN[r.komponen]}</span><span class="em" aria-hidden="true">${ikon(r)}</span></div>
      <small class="rid">${r.id} · ${esc(r.cara)}</small>
      <h3>${esc(r.nama)}</h3>
      <dl><div><dt>Biaya</dt><dd>${rp(r.biaya)}</dd></div><div><dt>Energi</dt><dd>${fmt(r.gizi.energi)} kkal</dd></div><div><dt>Protein</dt><dd>${fmt(r.gizi.protein, 1)} g</dd></div></dl>
    </button>`).join("") || `<div class="empty" style="grid-column:1/-1"><h2>Tidak ada resep yang cocok</h2><p>Coba kata kunci lain atau hapus filter komponen.</p></div>`;
  }
  function detailResep(id, prep = prepDefault) {
    const r = prep.semua.find((x) => x.id === id);
    const rows = r.rincianBahan.map((b) => `<tr><td class="sticky">${esc(b.nama)}</td><td class="n">${fmt(b.gram, 1)} g</td><td class="n">${fmt(b.beli, 1)} g</td>
      <td class="n">${rp(prep.bahan[b.id].harga_kg)}</td><td class="n">${rp(b.biaya)}</td><td>${b.sumber.startsWith("Sintetis") ? '<span class="tag tag-warn">sintetis</span>' : esc(b.sumber)}</td></tr>`).join("");
    const label = { pati: "Sumber pati", olahan_kedelai: "Olahan kedelai", gorengan: "Gorengan" };
    bukaModal(r.nama, `
      <div class="modal-hero"><span class="em-tile" style="${kvar(r.komponen)}" aria-hidden="true">${ikon(r)}</span>
      <div class="meta"><span class="tag tag-k" style="${kvar(r.komponen)}">${NAMA_KOMPONEN[r.komponen]}</span><span class="tag" style="background:var(--surface-2)">${r.id}</span>
      <span class="tag" style="background:var(--surface-2)">Dimasak: ${esc(r.cara)}</span>${r.label.map((l) => `<span class="tag tag-warn">${label[l] || l}</span>`).join("")}</div></div>
      <div class="kpis kpis-sm" style="grid-template-columns:repeat(4,1fr)">${["energi", "protein", "lemak", "serat"].map((k) =>
        `<div class="kpi"><span>${LABEL_GIZI[k][0]}</span><b>${fmt(r.gizi[k], k === "energi" ? 0 : 1)}</b><small>${LABEL_GIZI[k][1]}</small></div>`).join("")}</div>
      <h3>Komposisi per porsi</h3>
      <div class="table-wrap"><table class="tbl"><thead><tr><th class="sticky">Bahan</th><th class="n">Berat BDD</th><th class="n">Berat beli</th><th class="n">Harga/kg</th><th class="n">Biaya</th><th>Sumber</th></tr></thead>
      <tbody>${rows}${r.bumbu ? `<tr><td class="sticky">Bumbu dan minyak tambahan</td><td></td><td></td><td></td><td class="n">${rp(r.bumbu * (prep === prepDefault ? 1 : state.hasil.faktor))}</td><td><span class="tag tag-warn">sintetis</span></td></tr>` : ""}</tbody>
      <tfoot><tr><td class="sticky">Total</td><td></td><td></td><td></td><td class="n">${rp(r.biaya)}</td><td></td></tr></tfoot></table></div>
      <h3>Gizi lengkap per porsi</h3>
      <div class="table-wrap"><table class="tbl"><tbody><tr>${GIZI.map((k) => `<td><small>${LABEL_GIZI[k][0]}</small><br><b>${fmt(r.gizi[k], k === "energi" || k === "kalsium" ? 0 : 1)}</b> <small>${LABEL_GIZI[k][1]}</small></td>`).join("")}</tr></tbody></table></div>
      <div class="row-end" style="margin:16px 0 0"><button class="btn btn-ghost btn-sm" id="unduh-satu">Unduh resep (CSV)</button></div>`);
    $("#unduh-satu").addEventListener("click", () => unduhCSV(`resep_${r.id}.csv`, [["id", "nama", "komponen", "bahan", "gram_bdd", "gram_beli", "biaya"],
      ...r.rincianBahan.map((b) => [r.id, r.nama, r.komponen, b.nama, Math.round(b.gram * 10) / 10, Math.round(b.beli * 10) / 10, Math.round(b.biaya)]),
      [r.id, r.nama, r.komponen, "bumbu", "", "", r.bumbu || 0]]));
  }
  $("#filter-komp").innerHTML = KOMPONEN.map((c) => `<button type="button" class="chip-btn chip-k" style="${kvar(c)}" aria-pressed="false" data-k="${c}">${EMOJI_KOMP[c]} ${NAMA_KOMPONEN[c]}</button>`).join("");
  $$("#filter-komp button").forEach((b) => b.addEventListener("click", () => {
    const k = b.dataset.k; filterKomp.has(k) ? filterKomp.delete(k) : filterKomp.add(k);
    b.setAttribute("aria-pressed", filterKomp.has(k)); renderResep();
  }));
  $("#cari-resep").addEventListener("input", renderResep);
  $("#urut-resep").addEventListener("change", renderResep);
  $("#grid-resep").addEventListener("click", (e) => { const b = e.target.closest(".recipe"); if (b) detailResep(b.dataset.r); });
  $("#unduh-resep").addEventListener("click", () => unduhCSV("resep_mbg.csv", [["id", "nama", "komponen", "cara_masak", "bahan", "gram_bdd", "biaya_porsi", ...GIZI],
    ...prepDefault.semua.map((r) => [r.id, r.nama, r.komponen, r.cara, r.rincianBahan.map((b) => `${b.nama} ${Math.round(b.gram)} g`).join(", "),
      r.komposisi.reduce((s, [, g]) => s + g, 0), Math.round(r.biaya), ...GIZI.map((k) => Math.round(r.gizi[k] * 10) / 10)])]));

  // ------------------------------------------------------------------ harga
  function renderHarga() {
    const q = ($("#cari-harga").value || "").trim().toLowerCase();
    const peta = {}; D.harga.forEach((h) => ((peta[h.b] ||= {})[h.p] = h.h));
    const rows = D.bahan.filter((b) => !q || b.nama.toLowerCase().includes(q)).map((b) => {
      const v = pasarList.map((p) => peta[b.id]?.[p.pasar]);
      const ada = v.filter((x) => x != null), min = ada.length ? Math.min(...ada) : null;
      return `<tr><td class="sticky"><b>${esc(b.nama)}</b>${b.sumber === "sintetis" ? ' <span class="tag tag-warn">sintetis</span>' : ""}<br><small>BDD ${fmt(b.bdd)}% · ${b.tkpi}</small></td>
        <td class="n"><b>${fmt(b.harga_kg)}</b></td>${v.map((x) => `<td class="n${x == null ? " c-na" : x === min && ada.length > 1 ? " c-min" : ""}">${x == null ? "–" : fmt(x)}</td>`).join("")}</tr>`;
    }).join("");
    $("#tabel-harga").innerHTML = `<table class="tbl"><thead><tr><th class="sticky">Bahan</th><th class="n">Median</th>${pasarList.map((p) => `<th class="n">${esc(p.pasar.replace("Pasar ", ""))}<br><small>${p.wilayah === "Kota Yogyakarta" ? "Kota Yk" : "Sleman"}</small></th>`).join("")}</tr></thead><tbody>${rows}</tbody></table>`;
    const menu = state.hasil ? state.hasil.minggu[state.minggu].rinci.menu : state.contoh?.menu;
    if (menu) {
      const faktor = state.hasil ? state.hasil.faktor : 1, pp = M.biayaPerPasar(D, menu, faktor), mx = Math.max(...pp.map((p) => p.biaya)) * 1.03;
      $("#pasar-bars").innerHTML = `<div class="market-grid">${pp.map((p, i) => `<div class="market${i ? "" : " best"}">
        <div class="mk-top"><b>${esc(p.pasar)}</b><span class="pill${i ? "" : " pill-lime"}">${i ? "+" + rp(p.biaya - pp[0].biaya) : "Termurah"}</span></div>
        <p class="mk-num">${rp(p.biaya)}</p><small>rata-rata per porsi · ${esc(p.wilayah.replace("Kabupaten ", ""))}</small></div>`).join("")}</div>
        <p class="small muted" style="margin:12px 0 0">${state.hasil ? "Memakai menu yang terakhir Anda susun." : "Memakai menu contoh; susun menu Anda sendiri untuk perbandingan yang sesuai."}
        Termurah: <b>${esc(pp[0].pasar)}</b>, selisih ${rp(pp[pp.length - 1].biaya - pp[0].biaya)}/porsi dengan yang termahal.</p>`;
    }
  }
  $("#cari-harga").addEventListener("input", renderHarga);
  const sint = D.bahan.filter((b) => b.sumber === "sintetis").map((b) => b.nama);
  $("#catatan-data").innerHTML = `
    <li>${sint.length} bahan tidak tercatat di pasar dan memakai harga sintetis: ${esc(sint.join(", "))}.</li>
    <li>Biaya bumbu setiap resep juga perkiraan (Rp300–500 per porsi).</li>
    <li>Berkas harga tingkat Kota Yogyakarta berisi nol semua sehingga tidak dipakai.</li>
    <li>Kalsium beras giling di TKPI 2017 tercatat 147 mg/100 g, tampak tinggi; kalsium menu bernasi kemungkinan terlalu optimistis.</li>
    <li>Harga adalah satu periode pengamatan (29 Okt – 2 Nov 2026); perbarui berkala.</li>`;

  // ------------------------------------------------------------------ metode
  let metodeSiap = false;
  function renderMetode() {
    const kel = $("input[name=eks]:checked").value;
    const R = D.eksperimen.ringkasan.filter((r) => r.kelompok === kel);
    const cari = (e, k) => R.find((r) => r.eksperimen === e && r.konfigurasi === k);
    const ga = cari("utama", "GA"), rs = cari("utama", "random search"), lin = cari("penalti", "linear"), kua = cari("penalti", "kuadrat");
    $("#eks-kpi").innerHTML = `
      <div class="kpi"><span>Nilai F rata-rata (makin kecil makin baik)</span><b>${fmt(ga.F_rata, 1)}</b><small>random search ${fmt(rs.F_rata, 1)} · ${fmt((1 - ga.F_rata / rs.F_rata) * 100)}% lebih baik</small></div>
      <div class="kpi"><span>Biaya rata-rata GA</span><b>${rp(ga.biaya_rata_rata)}</b><small>random search ${rp(rs.biaya_rata_rata)}</small></div>
      <div class="kpi"><span>Hari memenuhi semua target</span><b>${fmt(kua.hari_layak_rata, 1)} / 5</b><small>penalti kuadrat · linear ${fmt(lin.hari_layak_rata, 1)}/5</small></div>
      <div class="kpi"><span>Konvergen</span><b>${fmt(ga.generasi_total_rata)} gen</b><small>± ${fmt(ga.waktu_detik_rata, 1)} detik per run (Python)</small></div>`;
    const kv = D.eksperimen.konvergensi[kel];
    $("#eks-konv").innerHTML = grafikGaris([{ data: kv, warna: "var(--brand)", nama: "Fitness terbaik (rata-rata 30 run)" }], "Generasi");
    const sens = R.filter((r) => r.eksperimen === "sensitivitas");
    const dasar = sens.find((r) => r.konfigurasi === "dasar");
    $("#eks-sens").innerHTML = `<table class="tbl"><thead><tr><th class="sticky">Skenario</th><th class="n">Biaya rata-rata</th><th class="n">Δ biaya</th><th class="n">Hari sesuai</th><th class="n">Skor pelanggaran</th></tr></thead><tbody>
      ${sens.sort((a, b) => (a.konfigurasi === "dasar" ? -1 : b.konfigurasi === "dasar" ? 1 : a.konfigurasi.localeCompare(b.konfigurasi))).map((r) => `<tr${r === dasar ? ' style="font-weight:700"' : ""}>
      <td class="sticky">${esc(r.konfigurasi)}</td><td class="n">${rp(r.biaya_rata_rata)}</td><td class="n">${r === dasar ? "–" : (r.biaya_rata_rata >= dasar.biaya_rata_rata ? "+" : "−") + fmt(Math.abs(r.biaya_rata_rata - dasar.biaya_rata_rata))}</td>
      <td class="n">${fmt(r.hari_layak_rata, 1)}</td><td class="n">${fmt(r.skor_pelanggaran_rata, 3)}</td></tr>`).join("")}</tbody></table>`;
    const U = D.eksperimen.uji.filter((u) => u.kelompok === kel);
    $("#eks-uji").innerHTML = `<table class="tbl"><thead><tr><th class="sticky">Perbandingan</th><th>Metrik</th><th class="n">Median A</th><th class="n">Median B</th><th class="n">p</th><th class="n">r</th><th>Signifikan</th></tr></thead><tbody>
      ${U.map((u) => `<tr><td class="sticky">${esc(u.A)} vs ${esc(u.B)}</td><td>${esc(u.metrik)}</td><td class="n">${fmt(u.median_A, u.median_A < 10 ? 3 : 0)}</td><td class="n">${fmt(u.median_B, u.median_B < 10 ? 3 : 0)}</td>
      <td class="n">${u.p_value < 0.001 ? "< 0,001" : fmt(u.p_value, 3)}</td><td class="n">${fmt(u.effect_size_r, 2)}</td><td>${u.signifikan === "ya" ? '<span class="pill ok">ya</span>' : '<span class="pill" style="background:var(--surface-2)">tidak</span>'}</td></tr>`).join("")}</tbody></table>`;
    if (!metodeSiap) {
      metodeSiap = true;
      $$("input[name=eks]").forEach((i) => i.addEventListener("change", renderMetode));
    }
  }

  // ------------------------------------------------------------------ beranda
  $("#stats").innerHTML = [[D.resep.length, "resep hidangan lokal"], [D.bahan.length, "bahan dengan data gizi TKPI"],
    [pasarList.length, "pasar di Sleman & Yogyakarta"], [7, "zat gizi dipantau"]].map(([n, l], i) => `<li><span class="stat-ic s${i}" aria-hidden="true"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${IKON_STAT[i]}</svg></span><b>${n}</b><span>${l}</span></li>`).join("");

  // pita harga termurah per bahan (data asli harga_pasar.csv)
  (function pitaHarga() {
    const termurah = {};
    D.harga.forEach((h) => { if (!termurah[h.b] || h.h < termurah[h.b].h) termurah[h.b] = h; });
    const item = D.bahan.filter((b) => termurah[b.id]).map((b) => { const t = termurah[b.id];
      return `<span class="tick"><i></i><b>${esc(t.p.replace("Pasar ", ""))}</b> ${esc(b.nama)} ${rp(t.h)}/kg</span>`; }).join("");
    $("#ticker").innerHTML = `<div class="ticker-set">${item}</div><div class="ticker-set" aria-hidden="true">${item}</div>`;
  })();

  function badgeTarget(key) {
    const e = D.preset[key].target_gizi.energi;
    $("#target-badge").textContent = `Target energi ${fmt(e.min)}–${fmt(e.maks)} kkal`;
  }
  $$("input[name=qj]").forEach((i) => i.addEventListener("change", () => badgeTarget(i.value)));
  badgeTarget($("input[name=qj]:checked").value);

  async function contoh() {
    // menu contoh cepat untuk beranda, ilustrasi kromosom, dan keranjang pasar
    const cfg = clone(D.preset.kelas1_3); cfg.min_hari_nasi = 3; cfg.ga.populasi = 60; cfg.ga.generasi = 150;
    const ev = new M.Evaluator(cfg, prepDefault.perKomp);
    const { krom } = await M.jalankanGA(cfg, ev);
    const x = M.pencarianLokal(ev, krom, cfg.ga.seed).krom, r = ev.rinci(x);
    state.contoh = { krom: x, menu: r.menu };
    let d = r.hari.findIndex((h) => statusHari(ev, h).lvl === "ok" && r.menu[r.hari.indexOf(h)][0].nasi);
    if (d < 0) d = r.hari.findIndex((h) => statusHari(ev, h).lvl === "ok");
    if (d < 0) d = 0;
    const pills = $("#hero-hari");
    pills.innerHTML = HARI.map((h, i) => `<button type="button" data-d="${i}" aria-pressed="${i === d}">${h}</button>`).join("");
    pills.onclick = (e) => {
      const b = e.target.closest("button"); if (!b) return;
      $$("button", pills).forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
      piring(r.menu[+b.dataset.d], r.hari[+b.dataset.d], ev);
    };
    piring(r.menu[d], r.hari[d], ev);
    $("#chromo").innerHTML = HARI.map((h, i) => `<div class="d"><b>${h}</b>${KOMPONEN.map((c, j) => `<div class="g" style="${kvar(c)}"><span>${c}</span>${x[5 * i + j]}</div>`).join("")}</div>`).join("");
    if (!$('[data-page="harga"]').hidden) renderHarga();
  }

  /** "Cek isi piringku": ompreng contoh yang sekatnya bisa diklik untuk melihat sumbangan gizinya. */
  function piring(isi, hari, ev) {
    const kunci = ["energi", "protein", "karbohidrat", "serat", "zat_besi", "kalsium"];
    $("#hero-biaya").innerHTML = `${rp(hari.biaya)} <small>/porsi</small>`;
    $("#hero-ompreng").innerHTML = `<div class="ompreng ompreng-klik">${isi.map((r, i) =>
      `<button type="button" class="sekat sekat-lg" data-i="${i}" aria-pressed="false" style="grid-area:${r.komponen};${kvar(r.komponen)}"><span class="sk-top"><small>${NAMA_KOMPONEN[r.komponen]}</small><span class="em" aria-hidden="true">${ikon(r)}</span></span><b>${esc(r.nama)}</b><i class="meta">${fmt(r.gizi.energi)} kkal · ${rp(r.biaya)}</i></button>`).join("")}</div>`;
    const warnaStatus = { ok: "var(--ok-bar)", dekat: "var(--dekat-bar)", jauh: "var(--jauh)" };
    const bar = (k, v, warna) => {
      const lo = ev.T[k][0], p = lo ? v / lo : 0, w = warna || warnaStatus[ev.statusGizi(k, v).s];
      return `<div class="mini"><div class="mini-top"><span>${LABEL_GIZI[k][0]}</span><b>${fmt(p * 100)}%</b></div>
        <div class="mini-track"><i style="width:${Math.min(1.5, p) / 1.5 * 100}%;background:${w}"></i><em style="left:${100 / 1.5}%"></em></div></div>`;
    };
    const tampil = (i) => {
      $$("#hero-ompreng .sekat").forEach((b) => b.setAttribute("aria-pressed", String(+b.dataset.i === i)));
      if (i == null) {
        const st = statusHari(ev, hari);
        $("#piring-detail").innerHTML = `<p class="piring-judul"><b>Capaian gizi satu piring</b><span class="pill ${st.lvl}">${st.lvl === "ok" ? "✓ semua target terpenuhi" : esc(st.msg.join(", "))}</span></p>
          <div class="mini-grid">${kunci.map((k) => bar(k, hari.gizi[k])).join("")}</div><p class="piring-tip">Garis tipis = target minimum makan siang. Klik satu sekat untuk melihat sumbangan gizinya.</p>`;
        return;
      }
      const r = isi[i];
      $("#piring-detail").innerHTML = `<p class="piring-judul"><b>${esc(r.nama)}</b><span>${rp(r.biaya)} · ${fmt(r.gizi.energi)} kkal</span></p>
        <div class="mini-grid">${kunci.map((k) => bar(k, r.gizi[k], KW[r.komponen])).join("")}</div><p class="piring-tip">% dari target minimum makan siang. <button type="button" class="link" id="piring-semua">Lihat satu piring</button></p>`;
      $("#piring-semua").addEventListener("click", () => tampil(null));
    };
    $("#hero-ompreng").onclick = (e) => {
      const b = e.target.closest(".sekat"); if (!b) return;
      tampil(b.getAttribute("aria-pressed") === "true" ? null : +b.dataset.i);
    };
    tampil(null);
  }

  $("#quick").addEventListener("submit", (e) => {
    e.preventDefault();
    const key = e.currentTarget.qj.value;
    form.kelompok.value = key; terapkanPreset(key);
    state.hasil = null;
    if (location.hash === "#susun") route(); else location.hash = "susun";
  });

  // ------------------------------------------------------------------ init
  isiPasar(); isiAlergi(); terapkanPreset("kelas1_3"); renderResep();
  route(); contoh();
})();
