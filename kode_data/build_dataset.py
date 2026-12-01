import csv,json,glob,statistics as st,os,collections
# Jalankan: python build_dataset.py  (dari folder kode_data)
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","proposal_pdf","dataset")
tk={r['kode']:r for r in csv.DictReader(open(os.path.join(D,'tkpi_2017_lengkap.csv'),encoding='utf-8'))}
# ---- harga: median semua pasar (Sleman 5 hari x 8 pasar, Kota Yogyakarta 3 berkas)
P=collections.defaultdict(list)
for f in glob.glob(D+"/*.json"):
    if "kab_sleman" in f: continue
    j=json.load(open(f,encoding='utf-8'))
    if "result" in j:
        for r in j["result"]:
            for k in ["hrg_skr","hrg_kmr","hrg_3","hrg_2","hrg_1"]:
                if r.get(k): P[r["nama_jenis_komoditas"].strip()].append(float(r[k]))
    else:
        for r in j["data"]:
            if r["harga_pangan"]: P[r["komoditas"]["nama_komoditas"].split(",")[0].strip()].append(float(r["harga_pangan"]))
# id, nama, kode TKPI, nama komoditas harga (list) atau harga sintetis Rp/kg, BDD override
B=[
("beras","Beras giling","AR001",["Beras Medium","Beras Cap IR 64 (Medium)","Beras Cap C4 (Medium)"],None,None),
("jagung","Jagung kuning pipil","AR016",["Jagung Pipilan"],None,None),
("kentang","Kentang","BR013",["Kentang","Kentang Sedang"],None,None),
("terigu","Tepung terigu","AP025",["Terigu Kunci","Terigu Cakra Kembar","Segitiga biru kemasan bening protein sedang / merk lain protein sedang","Tepung Terigu"],None,None),
("ayam","Daging ayam ras","FR005",["Daging Ayam Ras/Broiler","Daging Ayam Ras Karkas"],None,None),
("telur","Telur ayam ras","HR002",["Telur Ayam Ras/Layer","Telur Ayam Ras"],None,None),
("bandeng","Ikan bandeng","GR007",["Ikan Bandeng"],None,80),
("tongkol","Ikan tongkol","GR070",["Ikan Tongkol"],None,None),
("kembung","Ikan kembung","GR050",["Ikan Kembung"],None,None),
("udang","Udang","GR084",["Udang (udang basah ukuran sedang)","Udang Basah"],None,None),
("tempe","Tempe kedelai murni","CP077",["Tempe","Tempe Bungkus"],None,None),
("tahu","Tahu","CP061",["Tahu (tahu putih)","Tahu Putih"],None,None),
("bayam","Bayam","DR008",[],10000,None),
("kangkung","Kangkung","DR100",["Kangkung"],None,None),
("sawi","Sawi hijau (caisim)","DR141",["Caisim","Sawi Hijau"],None,None),
("kol","Kubis/kol","DR044",["Kol/Kobis"],None,None),
("wortel","Wortel","DR166",["Wortel"],None,None),
("buncis","Buncis","DR013",["Buncis Putih"],None,None),
("kacang_panjang","Kacang panjang","DR097",["Kacang Panjang"],None,None),
("labu_siam","Labu siam","DR123",[],6000,None),
("tomat","Tomat merah","DR161",["Tomat Sayur","Tomat"],None,None),
("ketimun","Ketimun","DR109",["Ketimun","Ketimun Sedang"],None,None),
("pisang","Pisang ambon","ER074",["Pisang Lokal (setara pisang ambon/pisang konsumsi)","Pisang Lokal"],None,None),
("pepaya","Pepaya","ER073",["Pepaya Kalifornia"],None,None),
("jeruk","Jeruk manis","ER039",["Jeruk Lokal (ukuran sedang )","Jeruk Lokal"],None,None),
("melon","Melon","ER067",["Melon"],None,None),
("semangka","Semangka","ER105",[],8000,None),
("salak","Salak pondoh","ER100",["Salak Pondoh"],None,None),
("apel","Apel malang","ER003",["Apel Malang"],None,None),
("minyak","Minyak goreng sawit","KR012",["Minyakita"],None,None),
("gula_jawa","Gula kelapa (gula jawa)","MP006",["Gula Jawa"],None,None),
("gula_pasir","Gula pasir","MP007",["Gula Pasir Curah"],None,None),
("kecap","Kecap manis","NP005",[],35000,None),
("santan","Santan (dengan air)","KP003",[],25000,None),
("kacang_hijau","Kacang hijau","CR014",["Kacang Hijau"],None,None),
("kacang_tanah","Kacang tanah","CR032",["Kacang Tanah"],None,None),
("teri","Ikan teri kering","GP042",["Ikan Teri Asin (kering)","Ikan Teri"],None,100),
("singkong","Singkong","BR016",["Ketela Pohon"],None,None),
("ubi_jalar","Ubi jalar kuning","BR028",[],8000,None),
("daun_singkong","Daun singkong","DR071",[],6000,None),
("jagung_muda","Jagung muda (manis)","AR015",[],10000,45),
("nanas","Nanas","ER070",[],10000,None),
]
G=["energi","protein","lemak","kh","serat","besi","kalsium"]
# Perkiraan serat pangan (g/100 g BDD), dikira-kira dari nilai serat pangan yang umum
# dilaporkan untuk bahan serupa. Dipakai hanya bila lebih tinggi dari nilai TKPI.
SERAT_PANGAN={"beras":1.3,"jagung":7.3,"kentang":1.8,"terigu":2.7,"tempe":3.5,"tahu":0.5,
 "bayam":2.2,"kangkung":2.1,"sawi":2.0,"kol":2.5,"wortel":2.8,"buncis":2.7,"kacang_panjang":2.7,
 "labu_siam":1.7,"tomat":1.2,"ketimun":0.5,"pisang":2.6,"pepaya":1.7,"jeruk":2.4,"melon":0.9,
 "semangka":0.4,"salak":2.0,"apel":2.4,"kecap":0.8,"santan":1.0,
 "kacang_tanah":8.5,"singkong":1.8,"daun_singkong":4.0,"jagung_muda":2.7,"nanas":1.4}

bahan={}
rows=[]
for bid,nama,kode,src,synt,bdd_o in B:
    t=tk[kode]
    vals=[v for s in src for v in P.get(s,[])]
    if vals: hk=st.median(vals); sh="pasar"; nobs=len(vals)
    else: hk=float(synt); sh="sintetis"; nobs=0
    if bdd_o: bdd=float(bdd_o); sb="asumsi"
    elif t['bdd']: bdd=float(t['bdd']); sb="TKPI"
    else: raise SystemExit("no bdd "+kode)
    pg=hk/1000/(bdd/100)
    r=dict(id=bid,nama=nama,kode_tkpi=kode,nama_tkpi=t['nama'],harga_per_kg=round(hk),n_obs_harga=nobs,sumber_harga=sh,
           komoditas_harga="; ".join(s for s in src if s in P) or "-",bdd_persen=bdd,sumber_bdd=sb,harga_per_g_bdd=round(pg,2))
    for g in G: r[g+"_per100g"]=float(t[g]) if t[g] not in("",None) else 0.0
    r["gizi_kosong_di_tkpi"]=",".join(g for g in G if t[g] in("",None))
    # Serat: TKPI mencampur serat kasar dan serat pangan (lihat catatan Tabel 3 TKPI 2017),
    # sedangkan AKG memakai serat pangan. Nilai TKPI yang lebih rendah dari perkiraan
    # serat pangan diganti perkiraan (data sintetis).
    r["serat_tkpi_per100g"]=r["serat_per100g"]
    est=SERAT_PANGAN.get(bid,0.0)
    if est>r["serat_per100g"]:
        r["serat_per100g"]=est; r["sumber_serat"]="sintetis"
    else:
        r["sumber_serat"]="TKPI"
    r["catatan"]=""
    if kode=="ER073":
        r["lemak_per100g"]=0.12; r["catatan"]="Lemak di TKPI tertulis 12.0 g (tidak konsisten dengan energi 46 kkal); dikoreksi ke 0.12 g"
    if kode=="AR001":
        r["catatan"]="Kalsium 147 mg/100 g sesuai TKPI 2017, tetapi tampak tinggi untuk beras; perlu dicek"
    if bdd_o: r["catatan"]=(r["catatan"]+"; " if r["catatan"] else "")+"BDD kosong di TKPI; diasumsikan 80%"
    bahan[bid]=r; rows.append(r)
with open(D+"/bahan.csv","w",newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
# ---- harga per pasar (untuk pilihan pasar di dashboard): median per bahan per pasar
HP=[]
for f in sorted(glob.glob(D+"/*.json")):
    if "kab_sleman" in f: continue
    j=json.load(open(f,encoding='utf-8')); per=collections.defaultdict(list)
    if "result" in j:
        pasar=os.path.basename(f).split("harga_pangan-")[1][:-5].replace("_"," ").title(); wil="Kabupaten Sleman"
        tgl="29 Okt - 2 Nov 2026"
        for x in j["result"]:
            for k in ["hrg_skr","hrg_kmr","hrg_3","hrg_2","hrg_1"]:
                if x.get(k): per[x["nama_jenis_komoditas"].strip()].append(float(x[k]))
    else:
        pasar=j["data"][0]["pasar"]["nama_pasar"]; wil="Kota Yogyakarta"; tgl="29 Okt 2026"
        if not pasar.lower().startswith("pasar"): pasar=pasar+" (data tingkat kota)"
        for x in j["data"]:
            if x["harga_pangan"]: per[x["komoditas"]["nama_komoditas"].split(",")[0].strip()].append(float(x["harga_pangan"]))
    for bid,nama,kode,src,synt,bdd_o in B:
        v=[p for s_ in src for p in per.get(s_,[])]
        if v: HP.append(dict(id_bahan=bid,pasar=pasar,wilayah=wil,tanggal=tgl,harga_per_kg=round(st.median(v)),n_obs=len(v)))
with open(D+"/harga_pasar.csv","w",newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=list(HP[0])); w.writeheader(); w.writerows(HP)
print(len(HP),"baris harga_pasar,",len({h["pasar"] for h in HP}),"pasar")
# ---- resep
# id, nama, komponen, bahan_utama, cara_masak, label (;), bumbu Rp, sumber, [(bahan,g)]
R=[
("P01","Nasi putih","pokok","beras","rebus","pati",0,"kurasi",[("beras",60)]),
("P02","Nasi putih porsi besar","pokok","beras","rebus","pati",0,"kurasi",[("beras",75)]),
("P03","Nasi jagung","pokok","beras","rebus","pati",0,"kurasi",[("beras",40),("jagung",20)]),
("P04","Nasi kuning","pokok","beras","rebus","pati",300,"kurasi",[("beras",60),("santan",15)]),
("P05","Kentang rebus","pokok","kentang","rebus","pati",0,"kurasi",[("kentang",200)]),
("H01","Ayam goreng lengkuas","hewani","ayam","goreng","gorengan",500,"Cookpad",[("ayam",50),("minyak",7)]),
("H02","Ayam kecap","hewani","ayam","tumis","",400,"Cookpad",[("ayam",50),("kecap",8),("tomat",10),("minyak",5)]),
("H03","Opor ayam","hewani","ayam","rebus","",500,"Cookpad",[("ayam",50),("santan",30)]),
("H04","Ayam bumbu kuning","hewani","ayam","rebus","",500,"Cookpad",[("ayam",50)]),
("H05","Telur dadar","hewani","telur","goreng","gorengan",300,"Cookpad",[("telur",55),("minyak",7)]),
("H06","Telur ceplok kecap","hewani","telur","goreng","gorengan",300,"Cookpad",[("telur",55),("kecap",8),("minyak",7)]),
("H07","Telur bumbu bali","hewani","telur","tumis","",500,"Cookpad",[("telur",55),("tomat",15),("gula_pasir",3),("minyak",5)]),
("H08","Pindang telur","hewani","telur","rebus","",500,"Cookpad",[("telur",55),("kecap",5)]),
("H09","Orak-arik telur wortel","hewani","telur","tumis","",300,"Cookpad",[("telur",55),("wortel",20),("minyak",5)]),
("H10","Pindang bandeng","hewani","bandeng","rebus","",500,"Cookpad",[("bandeng",50)]),
("H11","Tongkol suwir kecap","hewani","tongkol","tumis","",400,"Cookpad",[("tongkol",50),("kecap",5),("minyak",5)]),
("H12","Ikan kembung goreng","hewani","kembung","goreng","gorengan",300,"Cookpad",[("kembung",50),("minyak",7)]),
("H13","Udang goreng tepung","hewani","udang","goreng","gorengan",300,"Cookpad",[("udang",40),("terigu",10),("minyak",7)]),
("N01","Tempe bacem","nabati","tempe","bacem","olahan_kedelai",500,"Cookpad",[("tempe",50),("gula_jawa",5),("minyak",5)]),
("N02","Tempe goreng tepung","nabati","tempe","goreng","olahan_kedelai;gorengan",300,"Cookpad",[("tempe",50),("terigu",10),("minyak",7)]),
("N03","Orek tempe","nabati","tempe","tumis","olahan_kedelai",400,"Cookpad",[("tempe",50),("kecap",5),("gula_jawa",3),("minyak",5)]),
("N04","Perkedel tempe","nabati","tempe","goreng","olahan_kedelai;gorengan",300,"Cookpad",[("tempe",40),("telur",10),("minyak",7)]),
("N05","Tumis tempe kacang panjang","nabati","tempe","tumis","olahan_kedelai",400,"Cookpad",[("tempe",40),("kacang_panjang",20),("minyak",5)]),
("N06","Tahu bacem","nabati","tahu","bacem","olahan_kedelai",500,"Cookpad",[("tahu",50),("gula_jawa",5),("minyak",5)]),
("N07","Tahu goreng","nabati","tahu","goreng","olahan_kedelai;gorengan",300,"Cookpad",[("tahu",50),("minyak",7)]),
("N08","Pepes tahu","nabati","tahu","kukus","olahan_kedelai",500,"Cookpad",[("tahu",50),("telur",10),("tomat",5)]),
("N09","Perkedel tahu","nabati","tahu","goreng","olahan_kedelai;gorengan",300,"Cookpad",[("tahu",45),("wortel",10),("telur",10),("minyak",7)]),
("N10","Tahu kecap","nabati","tahu","tumis","olahan_kedelai",400,"Cookpad",[("tahu",50),("kecap",8),("tomat",10),("minyak",5)]),
("S01","Sayur sop","sayur","wortel","rebus","",300,"kurasi",[("wortel",25),("kentang",20),("kol",25),("tomat",5)]),
("S02","Sayur bening bayam","sayur","bayam","rebus","",300,"kurasi",[("bayam",65),("tomat",10)]),
("S03","Sayur asem","sayur","labu_siam","rebus","",400,"kurasi",[("labu_siam",30),("kacang_panjang",20),("tomat",10),("gula_jawa",3)]),
("S04","Kangkung tumis","sayur","kangkung","tumis","",300,"kurasi",[("kangkung",75),("minyak",5)]),
("S05","Tumis kacang panjang wortel","sayur","kacang_panjang","tumis","",300,"kurasi",[("kacang_panjang",50),("wortel",25),("minyak",5)]),
("S06","Capcay sederhana","sayur","kol","tumis","",400,"kurasi",[("kol",25),("wortel",20),("sawi",25),("minyak",5)]),
("S07","Tumis buncis wortel","sayur","buncis","tumis","",300,"kurasi",[("buncis",50),("wortel",25),("minyak",5)]),
("S08","Sayur lodeh labu siam","sayur","labu_siam","rebus","",400,"kurasi",[("labu_siam",40),("kacang_panjang",20),("santan",20)]),
("S09","Oseng sawi","sayur","sawi","tumis","",300,"kurasi",[("sawi",75),("minyak",5)]),
("S10","Lalapan ketimun tomat","sayur","ketimun","mentah","",300,"kurasi",[("ketimun",50),("tomat",25)]),
("F01","Pisang","buah","pisang","mentah","",0,"kurasi",[("pisang",75)]),
("F02","Pepaya","buah","pepaya","mentah","",0,"kurasi",[("pepaya",100)]),
("F03","Jeruk","buah","jeruk","mentah","",0,"kurasi",[("jeruk",100)]),
("F04","Melon","buah","melon","mentah","",0,"kurasi",[("melon",100)]),
("F05","Semangka","buah","semangka","mentah","",0,"kurasi",[("semangka",100)]),
("F06","Salak","buah","salak","mentah","",0,"kurasi",[("salak",75)]),
("F07","Apel","buah","apel","mentah","",0,"kurasi",[("apel",100)]),
("P06","Singkong rebus","pokok","singkong","rebus","pati",0,"kurasi",[("singkong",150)]),
("P07","Ubi jalar kukus","pokok","ubi_jalar","kukus","pati",0,"kurasi",[("ubi_jalar",150)]),
("H14","Sop ayam","hewani","ayam","rebus","",400,"Cookpad",[("ayam",40),("wortel",20),("kentang",20),("kol",15)]),
("H15","Semur telur","hewani","telur","rebus","",500,"Cookpad",[("telur",55),("kecap",8),("kentang",20)]),
("H16","Teri goreng kacang","hewani","teri","goreng","gorengan",300,"Cookpad",[("teri",15),("kacang_tanah",15),("minyak",7)]),
("H17","Tongkol bumbu kuning","hewani","tongkol","rebus","",500,"Cookpad",[("tongkol",50)]),
("H18","Pepes ikan kembung","hewani","kembung","kukus","",500,"Cookpad",[("kembung",50),("tomat",5)]),
("N11","Tahu isi sayur","nabati","tahu","goreng","olahan_kedelai;gorengan",300,"Cookpad",[("tahu",45),("wortel",10),("kol",10),("terigu",10),("minyak",7)]),
("N12","Semur tahu","nabati","tahu","rebus","olahan_kedelai",400,"Cookpad",[("tahu",50),("kecap",8),("kentang",20)]),
("N13","Kering tempe kacang","nabati","tempe","goreng","olahan_kedelai;gorengan",400,"Cookpad",[("tempe",40),("kacang_tanah",10),("gula_jawa",5),("minyak",7)]),
("N14","Tempe bumbu kuning","nabati","tempe","rebus","olahan_kedelai",400,"Cookpad",[("tempe",50)]),
("N15","Bubur kacang hijau","nabati","kacang_hijau","rebus","",300,"kurasi",[("kacang_hijau",25),("gula_jawa",8),("santan",20)]),
("S11","Sayur daun singkong santan","sayur","daun_singkong","rebus","",400,"kurasi",[("daun_singkong",60),("santan",20)]),
("S12","Sayur bayam jagung","sayur","bayam","rebus","",300,"kurasi",[("bayam",50),("jagung_muda",25)]),
("S13","Pecel sayur","sayur","bayam","rebus","",500,"kurasi",[("bayam",25),("kacang_panjang",25),("kol",20),("kacang_tanah",15),("gula_jawa",3)]),
("S14","Sup sawi wortel","sayur","sawi","rebus","",300,"kurasi",[("sawi",50),("wortel",25)]),
("S15","Tumis labu siam wortel","sayur","labu_siam","tumis","",300,"kurasi",[("labu_siam",50),("wortel",25),("minyak",5)]),
("F08","Nanas","buah","nanas","mentah","",0,"kurasi",[("nanas",100)]),
]
rr=[];rb=[];sumr=[]
for qid,nama,komp,bu,cara,lab,bumbu,src,items in R:
    rr.append(dict(id=qid,nama=nama,komponen=komp,bahan_utama=bu,cara_masak=cara,label_kelompok=lab,biaya_bumbu=bumbu,sumber_bumbu="sintetis" if bumbu else "-",sumber_resep=src))
    c=bumbu; n={g:0.0 for g in G}; syn=[]
    for b,g_ in items:
        rb.append(dict(id_resep=qid,id_bahan=b,gram_bdd=g_))
        x=bahan[b]; c+=x["harga_per_g_bdd"]*g_
        if x["sumber_harga"]=="sintetis": syn.append(b)
        for g in G: n[g]+=x[g+"_per100g"]*g_/100
    s=dict(id=qid,nama=nama,komponen=komp,biaya=round(c),**{g:round(n[g],1) for g in G},bahan_harga_sintetis=",".join(syn))
    sumr.append(s)
# Kelas 4-6: porsi semua resep dikali faktor sebanding AKG energi (1950/1650 = 1,18), asumsi
FAKTOR_PORSI_46=1.18
sum46=[dict(s, biaya=round(s["biaya"]*FAKTOR_PORSI_46), **{g:round(s[g]*FAKTOR_PORSI_46,1) for g in G}) for s in sumr]
for fn,data in [("resep.csv",rr),("resep_bahan.csv",rb),("resep_ringkasan.csv",sumr),("resep_ringkasan_kelas4_6.csv",sum46)]:
    with open(D+"/"+fn,"w",newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(data[0])); w.writeheader(); w.writerows(data)
print(len(rows),"bahan",len(rr),"resep",len(rb),"baris komposisi")
