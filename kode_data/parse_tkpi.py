import re,csv,sys
txt=open(sys.argv[1],encoding='utf-8').read()
cols=["air","energi","protein","lemak","kh","serat","abu","kalsium","fosfor","besi","natrium","kalium","tembaga","seng","retinol","b_karoten","karoten_total","thiamin","riboflavin","niasin","vit_c"]
code_re=re.compile(r'^([A-Z]{2}\d{3})\s')
num_re=re.compile(r'-?\d+(?:\.\d+)?|\.\d+')
rows=[]
for page in txt.split('\f'):
    L=page.split('\n')
    unit=[l for l in L if '(Kal)' in l and '(mcg)' in l]
    if not unit: continue
    u=unit[0]; centers=[m.start()+len(m.group())/2 for m in re.finditer(r'\((?:g|Kal|mg|mcg)\)',u)]
    if len(centers)!=21: print("WARN centers",len(centers),file=sys.stderr); continue
    src_x=u.index('(')-2  # data starts here roughly
    for i,l in enumerate(L):
        m=code_re.match(l)
        if not m: continue
        code=m.group(1)
        # source token like KZGPI- 1990 / DABM-1964 sits before first numeric column
        mm=re.search(r'\s([A-Z]{3,}[A-Z\-]*\s?-?\s?\d{4})\s',l)
        if mm:
            name_part=l[len(code):mm.start()].strip(); sumber=mm.group(1).replace(' ',''); start=mm.end()
        else:
            # no source: numbers start near first center
            start=int(centers[0]-6); name_part=l[len(code):start].strip(); sumber=''
        if not name_part:
            up=L[i-1].strip() if i>0 else ''; dn=L[i+1].strip() if i+1<len(L) else ''
            name_part=(up+' '+dn).strip()
        vals={}
        bdd=''
        for t in num_re.finditer(l[start:]):
            x=start+t.start()+len(t.group())/2; v=t.group()
            if x>centers[-1]+5: bdd=v; continue
            j=min(range(21),key=lambda k:abs(centers[k]-x))
            vals[cols[j]]=v
        rows.append(dict(kode=code,nama=re.sub(r'\s+',' ',name_part),sumber=sumber,**vals,bdd=bdd))
with open(sys.argv[2],'w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=['kode','nama','sumber']+cols+['bdd']); w.writeheader(); w.writerows(rows)
print(len(rows),"rows")
