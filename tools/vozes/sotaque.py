"""Sotaque (Brasil x Portugal) de cada áudio, em trechos de 5 s. uso: sotaque.py saida.json arquivo..."""
import os,sys,json,torch,librosa,numpy as np
from transformers import Wav2Vec2ForSequenceClassification
V=os.environ.get("VOZ_DIR","voz").rstrip("/")+"/"; AQUI=os.path.dirname(os.path.abspath(__file__))+"/"; torch.set_num_threads(4)
S=Wav2Vec2ForSequenceClassification.from_pretrained(V+"modelos/sotaque").eval(); r={}
def nota(f):
    y,_=librosa.load(f,sr=16000,mono=True); y,_=librosa.effects.trim(y,top_db=35); ps=[]; n=80000
    ch=[y] if len(y)<=n*1.3 else [y[i:i+n] for i in np.linspace(0,len(y)-n,max(2,round(len(y)/n))).astype(int)]
    with torch.inference_mode():
        for c in ch: c=(c-c.mean())/(c.std()+1e-7); ps.append(float(S(torch.from_numpy(c.astype(np.float32))[None]).logits.softmax(-1)[0,0]))
    return {"brasil":round(float(np.mean(ps)),3),"trechos":[round(p,2) for p in ps]}
for f in sys.argv[2:]: r[f]=nota(f); print(f.split("/")[-1],r[f],flush=True)
json.dump(r,open(sys.argv[1],"w"),indent=1)
