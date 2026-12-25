"""Segunda opinião sobre o sotaque: mede no som o "ti/di" chiado ("tchi", "dji"), que é a marca do Brasil.
uso: chiado.py <threads> <pasta>   lê <pasta>/conferencia.jsonl e mede só as falas em que o classificador de sotaque duvidou; escreve <pasta>/chiado.json {gravação: [ms de chiado em cada ti/di]}
O classificador erra com vozes graves: das 72 falas que ele reprovou na primeira leva, 46 tinham o chiado. A medida foi provada com vozes de verdade:
em 14 pessoas do Brasil o ruído agudo depois do t/d dura de 65 a 170 ms na maioria dos casos; numa voz de Portugal, de 0 a 10 ms; no "ta/do", perto de 5 ms nos dois."""
import os,sys,json,re
V=os.environ.get("VOZ_DIR","voz").rstrip("/")+"/"; VOG="aeiouáàâãéêíóôõúü"; DUVIDA=.85
VOGAL={"á":"a","à":"a","â":"ɐ","ã":"ɐ","é":"ɛ","ê":"e","í":"i","ó":"ɔ","ô":"o","õ":"o","ú":"u","ü":"u"}
def sons(w):
    """Sons aproximados de uma palavra. Os t/d antes de som de i (inclusive o "te/de" do fim) saem marcados. Serve só para achar onde cada som está no áudio."""
    o=[]; i=0; n=len(w)
    while i<n:
        c=w[i]; s=w[i+1] if i+1<n else ""; dep=w[i+2] if i+2<n else ""; ti=False
        if c+s in ("ch","nh","lh","rr","ss"): o.append(({"ch":"ʃ","nh":"ɲ","lh":"ʎ","rr":"ʁ","ss":"s"}[c+s],False)); i+=2; continue
        if c+s in ("qu","gu") and dep and dep in "eiéêí": o.append(("k" if c=="q" else "ɡ",False)); i+=2; continue
        if c in "td": x=c; ti=s in ("i","í") or (s=="e" and (not dep or (dep=="s" and i+3==n)))
        elif c in "cg": x={"c":"sk","g":"ʒɡ"}[c][0 if s and s in "eéêií" else 1]
        elif c=="s": x="z" if 0<i<n-1 and w[i-1] in VOG and s in VOG else "s"
        elif c=="r": x="ʁ" if i==0 else "ɾ"
        elif c in "mn": x=c if s and s in VOG else ""
        elif c in "eo" and (i==n-1 or (i==n-2 and s=="s")): x={"e":"i","o":"ʊ"}[c]
        elif c in VOG: x=VOGAL.get(c,c)
        else: x={"q":"k","ç":"s","j":"ʒ","x":"ʃ","y":"i","h":""}.get(c,c)
        if x: o.append((x,ti))
        i+=1
    return o
def brasileira(v): return bool(v) and sum(x>=40 for x in v)>=len(v)/2
class Chiado:
    def __init__(s,threads=2):
        global torch,torchaudio,librosa,np; import torch,torchaudio,librosa,numpy as np; from transformers import Wav2Vec2ForCTC,Wav2Vec2FeatureExtractor; torch.set_num_threads(threads)   # só aqui: publicar.py usa brasileira() e não precisa deles
        s.voc=json.load(open(V+"modelos/fonemas/vocab.json",encoding="utf-8")); s.m=Wav2Vec2ForCTC.from_pretrained(V+"modelos/fonemas").eval(); s.fe=Wav2Vec2FeatureExtractor.from_pretrained(V+"modelos/fonemas")
    def mede(s,y,texto):
        """Milissegundos seguidos de ruído agudo em cada t/d antes de som de i. y: 16 kHz."""
        S=[(s.voc[a],k) for w in re.findall(r"[a-záàâãéêíóôõúüç]+",texto.lower()) for a,k in sons(w) if a in s.voc]; vazio=s.voc["<pad>"]
        if not any(k for _,k in S): return []
        with torch.inference_mode(): L=s.m(s.fe(y,sampling_rate=16000,return_tensors="pt").input_values).logits.log_softmax(-1)
        if len(S)*2>=L.shape[1]: return []
        al,sc=torchaudio.functional.forced_align(L,torch.tensor([[a for a,_ in S]]),blank=vazio); sp=torchaudio.functional.merge_tokens(al[0],sc[0].exp(),blank=vazio)
        z=np.abs(librosa.stft(y,n_fft=256,win_length=160,hop_length=80))**2; fr=librosa.fft_frequencies(sr=16000,n_fft=256); tot=z.sum(0); ruido=(z[fr>=2500].sum(0)>z[fr<1000].sum(0))&(tot>np.percentile(tot,95)*10**(-38/10)); q=len(y)/L.shape[1]/80; r=[]
        for j,((_,k),x) in enumerate(zip(S,sp)):
            if not k or j+1>=len(sp): continue
            c=(x.start+x.end)/2*q; mai=at=0
            for t in ruido[int(max(0,c-8)):int(max(sp[j+1].start*q,c)+14)]: at=at+1 if t else 0; mai=max(mai,at)
            r.append(mai*5)
        return r
if __name__=="__main__":
    P=sys.argv[2].rstrip("/")+"/"; arq=P+"chiado.json"; R=json.load(open(arq,encoding="utf-8")) if os.path.exists(arq) else {}
    L=[r for r in map(json.loads,open(P+"conferencia.jsonl",encoding="utf-8")) if r["brasil"]<DUVIDA and r["nome"] not in R]; M=Chiado(int(sys.argv[1])) if L else None
    for r in L: y,_=librosa.load(P+f"ondas/{r['nome']}.wav",sr=16000); R[r["nome"]]=M.mede(y[int(r["ini"]*16000):int(r["fim"]*16000)],r["lido"])
    json.dump(R,open(arq,"w",encoding="utf-8")); v=[R[r["nome"]] for r in L]; print(f"FIM chiado: {len(v)} em dúvida, {sum(map(brasileira,v))} com o chiado do Brasil, {sum(not x for x in v)} sem ti/di na frase",flush=True)
