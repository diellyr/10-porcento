"""Confere cada gravação: palavras (transcrição), onde a fala começa e termina, sotaque do Brasil, tom, ritmo e pausas.
uso: conferir.py <threads> <pasta>   lê <pasta>/ondas/*.wav, escreve <pasta>/conferencia.jsonl e termina quando não resta onda nem processo gravando."""
import os,sys,re,json,glob,time,zlib,unicodedata,difflib,numpy as np,librosa,parselmouth,torch; AQUI=os.path.dirname(os.path.abspath(__file__))+"/"; V=os.environ.get("VOZ_DIR","voz").rstrip("/")+"/"; T=int(sys.argv[1]); torch.set_num_threads(T)
UN="zero um dois três quatro cinco seis sete oito nove dez onze doze treze catorze quinze dezesseis dezessete dezoito dezenove".split(); DZ="- - vinte trinta quarenta cinquenta sessenta setenta oitenta noventa".split(); CT="- cento duzentos trezentos quatrocentos quinhentos seiscentos setecentos oitocentos novecentos".split()
def ext(n):
    if n<20: return UN[n]
    if n<100: return DZ[n//10]+(" e "+UN[n%10] if n%10 else "")
    if n==100: return "cem"
    if n<1000: return CT[n//100]+(" e "+ext(n%100) if n%100 else "")
    if n<10**6: r=n%1000; return ("mil" if n//1000==1 else ext(n//1000)+" mil")+((" e " if r<100 or r%100==0 else " ")+ext(r) if r else "")
    r=n%10**6; return ext(n//10**6)+(" milhão" if n//10**6==1 else " milhões")+(" "+ext(r) if r else "")
def dec(i,f): return ext(int(i.replace(".","")))+" vírgula "+(ext(int(f)) if len(f)==2 and f[0]!="0" else " ".join(UN[int(c)] for c in f))
IGUAIS=[(r"\bu bê ésses?\b|\bu\.?b\.?s\.?\b","ubs"),(r"\bó ésse\b|\bo\.? ?s\.(?= )|\bo, s\b","os"),(r"\bcê ene pê jota\b","cnpj"),(r"\b(três|3) ?(dê|d)\b","três d"),(r"\boquei\b|\bokay\b","ok"),(r"\bdr\.?(?= )","doutor"),(r"\bcia\b","companhia"),(r"\bpra\b","para"),(r"\bpro\b","para o"),(r"\btá\b","está"),(r"\btamos? juntos?\b","tamo junto"),(r"\bquatorze\b","catorze"),(r"\bbloco bê\b","bloco b"),(r"\bein\b","hein"),(r"\bpronto socorro\b","pronto-socorro"),(r"\bbem vind","bem-vind"),(r"\bduas\b","dois"),(r"\buma\b","um"),(r"centas\b","centos"),(r"\bquinhentas\b","quinhentos"),(r"\b(\d+) ?min\b",r"\1 minutos"),(r"\byara\b","iara"),(r"\boswaldo\b","osvaldo"),(r"\brecisão\b","rescisão"),(r"\bondancetrona\b","ondansetrona"),(r"\btelesaúde\b","telessaúde")]
ORD="primeiro segundo terceiro quarto quinto sexto sétimo oitavo nono décimo".split()
def canon(t):
    t=unicodedata.normalize("NFC",t.lower()).replace("&"," e "); t=re.sub(r"r\$\s*(\d[\d.]*(?:,\d+)?)(?:\s*(mil\b|milh(?:ões|ão)|bilh(?:ões|ão)))?",lambda m:re.sub(r",00$","",m[1])+(f" {m[2]}"+("" if m[2]=="mil" else " de") if m[2] else "")+" reais",t); t=re.sub(r"\b(\d{1,2})([ºª°])",lambda m:ORD[int(m[1])-1][:-1]+("a" if m[2]=="ª" else "o") if 0<int(m[1])<=10 else m[0],t); t=re.sub(r"(\d)\s*%",r"\1 por cento",t); t=re.sub(r"\b(\d)\.0\b",lambda m:UN[int(m[1])]+" ponto zero",t)
    t=re.sub(r"\b(\d+)h\b",r"\1 horas",t); t=re.sub(r"\b(\d+) ?km\b",r"\1 quilômetros",t); t=re.sub(r"\b3 ?d\b","três d",t); t=re.sub(r"\b([\d.]*\d),(\d{1,2})\b",lambda m:dec(m[1],m[2]),t); t=re.sub(r"\b\d{1,3}(?:\.\d{3})+\b|\b\d+\b",lambda m:ext(int(m[0].replace(".",""))),t)
    for a,b in IGUAIS: t=re.sub(a,b,t)
    return re.sub(r"\s+"," ",re.sub(r"[^\w\s]"," ",t.replace("-"," "))).strip().split()
liso=lambda w:"".join(c for c in unicodedata.normalize("NFD",w) if unicodedata.category(c)!="Mn")
def compara(esp,ouv):
    """(erros, trocas, primeira e última palavra ouvida que bate com o texto)"""
    s=difflib.SequenceMatcher(None,esp,[w for w,_ in ouv],autojunk=False); er=0.; tr=[]; bate=[]
    for op,a,b,c,d in s.get_opcodes():
        if op=="equal": bate+=range(c,d); continue
        A,B=esp[a:b]," ".join(w for w,_ in ouv[c:d]).split(); x,y="".join(A),"".join(B)
        if op!="insert" and liso(x)==liso(y): er+=.1 if x!=y else 0; tr+=[("acento" if x!=y else "junta",x,y)] if x!=y else []; bate+=range(c,d); continue
        if op=="replace" and difflib.SequenceMatcher(None,liso(x),liso(y)).ratio()>=.8: er+=.3; tr.append(("parecida"," ".join(A)," ".join(B))); bate+=range(c,d); continue
        tr.append((op," ".join(A)," ".join(B),c)); er+=max(b-a,d-c)
    return er,tr,bate
def mescla(ouvido,texto):
    """O texto ouvido com as palavras em dúvida trocadas pelas da legenda. O resto, com a pontuação, fica igual."""
    A=[a for a in ouvido.split() if canon(a)]; B=[b for b in re.sub(r"[—…“”‘’\"]"," ",texto).split() if canon(b)]; j=lambda L:" ".join(L); sai=[]
    for op,a,b,c,d in difflib.SequenceMatcher(None,["".join(canon(w)) for w in A],["".join(canon(w)) for w in B],autojunk=False).get_opcodes():
        if op=="equal" or canon(j(A[a:b]))==canon(j(B[c:d])): sai+=A[a:b]; continue
        fim=re.search(r"[.,!?:;]*$",A[b-1])[0] if b>a else ""; sai+=B[c:d]
        if d>c and b>a: sai[-1]=re.sub(r"[.,!?:;]*$","",sai[-1])+fim
        if d>c and a==0: sai[c-d]=sai[c-d][0].upper()+sai[c-d][1:]
    return j(sai)
def chance(W,y,textos):
    """Logaritmo da probabilidade de cada texto, dado o áudio. Serve para saber se a fala diz a legenda ou outra coisa."""
    from faster_whisper.tokenizer import Tokenizer; from faster_whisper.audio import pad_or_trim
    k=Tokenizer(W.hf_tokenizer,True,task="transcribe",language="pt"); f=W.feature_extractor(y)[...,:3000]; e=W.encode(pad_or_trim(f))
    return [float(np.sum(np.log(np.maximum(W.model.align(e,k.sot_sequence,[k.encode(" "+t)],f.shape[-1])[0].text_token_probs,1e-9)))) for t in textos]
def mede(W,S,f,esp,legenda):
    y,_=librosa.load(f,sr=16000,mono=True); seg,_=W.transcribe(y,language="pt",beam_size=3,condition_on_previous_text=False,word_timestamps=True); P=[p for s in seg for p in (s.words or [])]; ouv=[(w,p) for p in P for w in (canon(p.word) or [])]
    # números e siglas viram várias palavras: refaz a conta no texto inteiro, guardando a que pedaço do áudio cada palavra pertence
    txt="".join(p.word for p in P); inteiro=canon(txt)
    if [w for w,_ in ouv]!=inteiro and P:
        pos=np.linspace(0,1,len(inteiro)+1); q=np.array([p.start for p in P]+[P[-1].end]); ouv=[(w,P[min(len(P)-1,int(pos[i]*len(P)))]) for i,w in enumerate(inteiro)]
    er,tr,bate=compara(esp,ouv); ini,fim=(ouv[bate[0]][1].start,ouv[bate[-1]][1].end) if bate else (0.,len(y)/16000)
    # palavras a mais depois da última certa são ruído no fim: saem no corte, não contam como erro
    extra=[t for t in tr if t[0]=="insert" and bate and t[3]>bate[-1]]; er-=sum(len(t[2].split()) for t in extra); tr=[t[:3] for t in tr if t not in extra]
    duvida=0.
    if er: d,o=chance(W,y,[mescla(txt.strip(),legenda),txt.strip()]); duvida=round(d-o,1)   # perto de 0: a legenda também serve para o que se ouve
    e=librosa.feature.rms(y=y,frame_length=400,hop_length=160)[0]; db=20*np.log10(e+1e-6); teto=np.percentile(db[int(ini*100):max(int(fim*100),int(ini*100)+10)],95); cala=db<teto-38
    a=int(max(0,ini-.02)*100); 
    while a>0 and not cala[max(0,a-5):a+1].all(): a-=1
    som=~cala[:max(0,a-5)]
    if som.sum()>=12 and esp:   # há som antes do corte: pode ser a primeira palavra, que o relógio da transcrição às vezes põe depois da pausa
        o=canon(" ".join(s.text for s in W.transcribe(y[:a*160],language="pt",beam_size=3,condition_on_previous_text=False)[0]))
        if o and difflib.SequenceMatcher(None,liso(o[0]),liso(esp[0])).ratio()>=.7: a=int(np.argmax(som))
    b=int(max(0,fim-.06)*100)
    while b<len(cala)-6 and not cala[b:b+6].all() and b<int(fim*100)+70: b+=1
    y=y[max(0,a-3)*160:min(len(y),(b+4)*160)]; d=len(y)/16000
    s=parselmouth.Sound(y.astype(np.float64),16000); p=s.to_pitch_ac(0.01,55,15,False,0.03,0.45,0.02,0.35,0.14,600).selected_array["frequency"]; v=p[p>0]; med=float(np.median(v)) if len(v) else 0; st=12*np.log2(v/med) if len(v) else np.zeros(1)
    m=cala[a:b]; mai=at=0
    for c in m: at=at+1 if c else 0; mai=max(mai,at)
    n=80000; ch=[y] if len(y)<=n*1.3 else [y[i:i+n] for i in np.linspace(0,len(y)-n,max(2,round(len(y)/n))).astype(int)]; br=[]
    with torch.inference_mode():
        for c in ch: c=(c-c.mean())/(c.std()+1e-7); br.append(float(S(torch.from_numpy(c.astype(np.float32))[None]).logits.softmax(-1)[0,0]))
    return dict(erros=round(er,1),trocas=tr,duvida=duvida,ouvido=txt.strip(),ini=round(max(0,a-3)/100,2),fim=round((b+4)/100,2),total=round(len(e)/100,2),brasil=round(float(np.mean(br)),2),tom=round(med),variacao=round(float(np.percentile(st,95)-np.percentile(st,5)),1),pausa=round(mai/100,2),dur=round(d,2))
if __name__=="__main__":
    from faster_whisper import WhisperModel; from transformers import Wav2Vec2ForSequenceClassification
    PARTE,DE=map(int,os.environ.get("PARTE","0/1").split("/"))   # PARTE=0/2 e PARTE=1/2 dividem o trabalho entre dois processos
    P=sys.argv[2].rstrip("/")+"/"; W=WhisperModel(V+"modelos/whisper",device="cpu",compute_type="int8",cpu_threads=T); S=Wav2Vec2ForSequenceClassification.from_pretrained(V+"modelos/sotaque").eval()
    arq=P+"conferencia.jsonl"; feitos={json.loads(l)["nome"] for l in open(arq,encoding="utf-8")} if os.path.exists(arq) else set(); t0=time.time(); n=0
    while True:
        falta=[w for w in sorted(glob.glob(P+"ondas/*.wav"),key=os.path.getmtime) if not w.endswith(".tmp.wav") and os.path.basename(w)[:-4] not in feitos and zlib.crc32(os.path.basename(w).encode())%DE==PARTE]; acabou=os.path.exists(P+"sons/FIM") and len(glob.glob(P+"sons/*.json"))<=len([w for w in glob.glob(P+"ondas/*.wav") if not w.endswith(".tmp.wav")])
        if not falta and acabou: break
        if not falta: time.sleep(3); continue
        for w in falta:
            nome=os.path.basename(w)[:-4]; x=json.load(open(P+f"sons/{nome}.json",encoding="utf-8")); r=mede(W,S,w,canon(x["lido"]),x.get("texto") or x["lido"]); r=dict(nome=nome,id=x["id"],lido=x["lido"],quem=x["quem"],semente=x["semente"],fimsons=x["fim"],igual=json.load(open(w[:-4]+".json"))["igual"],**r)
            letras=len(re.findall(r"[aeiouáàâãéêíóôõúü]+",x["lido"].lower())); r["silabas_s"]=round(letras/max(.3,r["dur"]),1)
            open(arq,"a",encoding="utf-8").write(json.dumps(r,ensure_ascii=False)+"\n"); feitos.add(nome); n+=1
            if n%20==0: print(n,"conferidas em %.0fs"%(time.time()-t0),flush=True)
    print("FIM conferir",n,"em %.0fs"%(time.time()-t0),flush=True)
