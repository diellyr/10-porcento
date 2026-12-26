"""Escolhe a melhor gravação de cada fala, corta, iguala o volume e põe no jogo.
uso: publicar.py <pasta> <falas.json> [--ver]     --ver só mostra o que falta, sem gravar nada
Lê <pasta>/conferencia.jsonl e <pasta>/ondas; escreve public/audio/vozes/<id>.mp3 e src/game/audio/vozes.json. Falas sem gravação boa vão para <pasta>/refazer.json."""
import os,sys,re,json,hashlib,tempfile,subprocess,collections,numpy as np,soundfile as sf; from concurrent.futures import ThreadPoolExecutor
AQUI=os.path.dirname(os.path.abspath(__file__))+"/"; RAIZ=os.path.abspath(AQUI+"../..")+"/"; sys.path.insert(0,AQUI); from preparar import preparar; from chiado import brasileira
P=sys.argv[1].rstrip("/")+"/"; FALAS=json.load(open(sys.argv[2],encoding="utf-8")); VER="--ver" in sys.argv; SAI=RAIZ+"public/audio/vozes/"; IND=RAIZ+"src/game/audio/vozes.json"
R=collections.defaultdict(list); ATUAL={x["id"]:x["lido"] for x in FALAS}; ULTIMA=collections.defaultdict(int)
for l in open(P+"conferencia.jsonl",encoding="utf-8") if os.path.exists(P+"conferencia.jsonl") else []:
    r=json.loads(l); ULTIMA[r["id"]]=max(ULTIMA[r["id"]],r["semente"])
    if r["lido"]==ATUAL.get(r["id"]): R[r["id"]].append(r)   # gravação de uma legenda antiga não vale
ACEITAS=set(json.load(open(P+"aceitas.json",encoding="utf-8"))) if os.path.exists(P+"aceitas.json") else set()   # gravações conferidas à mão: a transcrição errou, a fala está certa
CHIADO=json.load(open(P+"chiado.json",encoding="utf-8")) if os.path.exists(P+"chiado.json") else {}
def brasil(r): return 1. if brasileira(CHIADO.get(r["nome"],[])) else r["brasil"]   # o "ti/di" chiado vale mais que a dúvida do classificador
def ponta(r):
    """Volume dos últimos 45 ms, em dB abaixo das partes fortes. Perto de 0: a fala acabou no meio de um som."""
    y,sr=sf.read(P+f"ondas/{r['nome']}.wav",start=int(r["ini"]*24000),stop=int(r["fim"]*24000)); n=int(.05*sr); e=[np.sqrt(np.mean(y[i:i+n]**2)) for i in range(0,len(y),n)]; return round(float(20*np.log10(np.sqrt(np.mean(y[-int(.06*sr):-int(.015*sr)]**2))/np.percentile(e,95)+1e-4)),1)
with ThreadPoolExecutor(4) as ex: L=[r for v in R.values() for r in v]; PONTA=dict(zip([r["nome"] for r in L],ex.map(ponta,L)))
def tom_de(q): v=[r["tom"] for x in FALAS if x["quem"]==q for r in R[x["id"]] if r["tom"]]; return float(np.median(v)) if v else 0
TOM={q:tom_de(q) for q in {x["quem"] for x in FALAS}}
def impressao(t):
    h=0x811c9dc5; b=t.encode("utf-16-le")
    for i in range(0,len(b),2): h=((h^(b[i]|b[i+1]<<8))*0x01000193)&0xffffffff
    return f"{h:08x}"
def problemas(r,x):
    """O que impede de usar a gravação (lista vazia: serve)."""
    p=[]; curta=r["dur"]<2.2; semi=abs(12*np.log2(max(r["tom"],1)/max(TOM[x["quem"]],1)))
    if r["erros"]>.25 and r["duvida"]<-2.5: p.append("palavras")   # a legenda não serve para o que se ouve
    if brasil(r)<(.5 if curta else .85): p.append("sotaque")
    if r["igual"]<(.74 if curta else .82): p.append("outra voz")
    if semi>(7 if curta else 5.5): p.append("tom")
    if r["pausa"]>1.35: p.append("pausa")
    if PONTA[r["nome"]]>-28: p.append("fim cortado")
    if not (2.2 if curta else 2.6)<=r["silabas_s"]<=8.6: p.append("ritmo")
    return p
def nota(r,x): return -4*len(problemas(r,x) if r["nome"] not in ACEITAS else [])+.3*max(-10,min(0,r["duvida"]))+3*r["igual"]+brasil(r)-.12*abs(12*np.log2(max(r["tom"],1)/max(TOM[x["quem"]],1)))-.6*max(0,r["pausa"]-.8)-.05*max(0,PONTA[r["nome"]]+36)-.8*max(0,r["dur"]-x.get("cabe",99))
def silencios(y,sr):
    """[começo, fim] de cada trecho calado, em amostras (20 ms de passo; calado: 34 dB abaixo das partes fortes)."""
    q=int(.02*sr); e=20*np.log10(np.array([np.sqrt(np.mean(y[i:i+q]**2)) for i in range(0,len(y)-q,q)])+1e-6); m=np.r_[0,(e<np.percentile(e,95)-34).astype(int),0]; d=np.diff(m); return [(a*q,b*q) for a,b in zip(np.where(d==1)[0],np.where(d==-1)[0])]
def caber(y,sr,cabe):
    """Fala de vídeo tem hora para acabar. Se passar dela: pontas aparadas, pausas de no máximo .22 s e, só se ainda faltar, fala apressada até 15%, sem mudar o tom."""
    S=silencios(y,sr); a=S[0][1] if S and S[0][0]==0 else 0; b=S[-1][0] if S and S[-1][1]>=len(y)-int(.05*sr) else len(y); a,b=max(0,a-int(.03*sr)),min(len(y),b+int(.05*sr))
    if b-a<=cabe*sr: return y,None
    pedaços=[]; i=a; c=int(.012*sr); r=np.linspace(0,1,c)
    for p,q in S:
        if p>a and q<b and q-p>.22*sr: pedaços.append(y[i:p+int(.11*sr)].copy()); i=q-int(.11*sr)
    pedaços.append(y[i:b].copy())
    for k,z in enumerate(pedaços):
        if k: z[:c]*=r
        if k<len(pedaços)-1: z[-c:]*=r[::-1]
    y=np.concatenate(pedaços); k=len(y)/sr/cabe; f=0   # f: silêncio no fim, para o apressar não comer a última sílaba
    if k>1.004:
        k=min(k,1.15)
        with tempfile.NamedTemporaryFile(suffix=".wav") as e, tempfile.NamedTemporaryFile(suffix=".wav") as s: sf.write(e.name,np.r_[y,np.zeros(int(.16*sr))],sr); subprocess.run(["ffmpeg","-y","-loglevel","error","-i",e.name,"-af",f"atempo={k:.4f}",s.name],check=True); y=sf.read(s.name)[0]; y=y[:len(y)-int(.14/k*sr)]; f=.02/k   # e o que sobrou desse silêncio sai: o arquivo também tem de caber
    return y,f"coube em {len(y)/sr-f:.2f} s (cabem {cabe}), {max(0,round((k-1)*100))}% mais depressa" + ("" if len(y)/sr-f<=cabe+.02 else "  << NÃO COUBE")
FEITO=P+"publicado.json"; feito=json.load(open(FEITO)) if os.path.exists(FEITO) else {}; usar={}; refazer=[]
for x in FALAS:
    if not R[x["id"]]: refazer.append((x,["sem gravação"],None)); continue
    m=max(R[x["id"]],key=lambda r:nota(r,x)); fica=[r for r in R[x["id"]] if [r["nome"],r["ini"],r["fim"]]==feito.get(x["id"],[])[:3] and (r["nome"] in ACEITAS or not problemas(r,x))]
    if fica: m=fica[0]   # a que já está no jogo não sai por causa de décimos de nota: a boca dos vídeos foi filmada com ela
    p=[] if m["nome"] in ACEITAS else problemas(m,x); usar[x["id"]]=(x,m)
    if p: refazer.append((x,p,m))
print(f"{len(FALAS)} falas, {len(FALAS)-len(refazer)} prontas, {len(refazer)} a refazer",dict(collections.Counter(p for _,ps,_ in refazer for p in ps)))
for x,p,m in refazer: print(" ",x["id"],p,"" if not m else f'{m["nome"].split("@")[1]} erros {m["erros"]} BR {m["brasil"]} igual {m["igual"]} tom {m["tom"]}/{TOM[x["quem"]]:.0f} pausa {m["pausa"]} {m["silabas_s"]} síl/s {m["trocas"]}')
json.dump([dict(x,semente=1+ULTIMA[x["id"]]) for x,_,_ in refazer],open(P+"refazer.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
if VER: sys.exit(0)
os.makedirs(SAI,exist_ok=True); ind=json.load(open(IND,encoding="utf-8")) if os.path.exists(IND) else {}
def faz(i):
    x,m=usar[i]; s=SAI+i+".mp3"; qual=[m["nome"],m["ini"],m["fim"]]   # o corte também conta: se mudar, refaz
    if "cabe" in x and m["dur"]>x["cabe"]: qual.append(x["cabe"])
    if feito.get(i)!=qual or not os.path.exists(s):
        y,sr=sf.read(P+f"ondas/{m['nome']}.wav"); y=y[int(m["ini"]*sr):int(m["fim"]*sr)]; k=int(.012*sr)
        if len(qual)>3:
            y,q=caber(y,sr,x["cabe"])
            if q: print(" ",i,q)
        y[:k]*=np.linspace(0,1,k); y[-k:]*=np.linspace(1,0,k)
        with tempfile.NamedTemporaryFile(suffix=".wav") as t: sf.write(t.name,y,sr); r=preparar(t.name,s)
        if r["fim"]>-22 or r["comeco"]>-12: print("  ponta cortada?",m["nome"],"começo",r["comeco"],"dB, fim",r["fim"],"dB")
    return i,qual,[impressao(x["texto"]),hashlib.sha256(open(s,"rb").read()).hexdigest()[:8]]
with ThreadPoolExecutor(4) as ex:
    for i,n,v in ex.map(faz,usar): feito[i]=n; ind[i]=v
ind={k:v for k,v in ind.items() if k in {x["id"] for x in FALAS}}
for f in os.listdir(SAI):
    if f.endswith(".mp3") and f[:-4] not in ind: os.remove(SAI+f); print("sobrava:",f)
json.dump(feito,open(FEITO,"w"),indent=0); open(IND,"w",encoding="utf-8").write("{\n"+",\n".join(f"  {json.dumps(k,ensure_ascii=False)}: {json.dumps(ind[k])}" for k in sorted(ind))+"\n}\n")
t=sum(os.path.getsize(SAI+k+".mp3") for k in ind); print(f"{len(ind)} arquivos no jogo, {t/1e6:.1f} MB")
