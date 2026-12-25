"""Confere áudios: transcreve (Whisper), erro por palavra, fonemas (sotaque), tom, ritmo, pausas e volume. uso: ouvir.py lista.json saida.json [--fonemas]"""
import os,sys, json, re, unicodedata, subprocess, numpy as np, soundfile as sf, librosa, parselmouth, torch
from faster_whisper import WhisperModel
from jiwer import process_words
V=os.environ.get("VOZ_DIR","voz").rstrip("/")+"/"; AQUI=os.path.dirname(os.path.abspath(__file__))+"/"; torch.set_num_threads(2)
itens=json.load(open(sys.argv[1])); W=WhisperModel(V+"modelos/whisper",device="cpu",compute_type="int8",cpu_threads=2)
def norm(t):
    t=unicodedata.normalize("NFC",t.lower()); t=re.sub(r"[^\w\s]"," ",t.replace("-"," ")); return re.sub(r"\s+"," ",t).strip()
fon=None
if "--fonemas" in sys.argv:
    from transformers import Wav2Vec2ForCTC
    fon=Wav2Vec2ForCTC.from_pretrained(V+"modelos/fonemas",torch_dtype=torch.float32).eval(); voc={v:k for k,v in json.load(open(V+"modelos/fonemas/vocab.json")).items()}
out=[]
for it in itens:
    y,sr=librosa.load(it["arquivo"],sr=16000,mono=True); seg,info=W.transcribe(y,language="pt",beam_size=3,condition_on_previous_text=False); seg=list(seg); txt=" ".join(s.text.strip() for s in seg)
    r=process_words(norm(it["texto"]),norm(txt)) if txt.strip() else None; d=len(y)/16000
    s=parselmouth.Sound(y.astype(np.float64),16000); p=s.to_pitch(None,60,500).selected_array["frequency"]; p=p[p>0]; med=float(np.median(p)) if len(p) else 0
    st=12*np.log2(p/med) if len(p) else np.zeros(1); e=librosa.feature.rms(y=y,frame_length=400,hop_length=160)[0]; db=20*np.log10(e+1e-6); lim=np.percentile(db,95)-32; fala=db>lim
    ini=int(np.argmax(fala)); fim=len(fala)-int(np.argmax(fala[::-1])); miolo=fala[ini:fim]; sil=len(re.findall(r"[aeiouáàâãéêíóôõúü]+",norm(it["texto"]))); 
    o=dict(id=it["id"],dur=round(d,2),erro=round(r.wer*100,1) if r else 100,ouvido=txt,tom=round(med),variacao=round(float(np.percentile(st,95)-np.percentile(st,5)),1),silabas_s=round(sil/max(.1,miolo.sum()/100),1),pausa=round(100*float((~miolo).mean())),conf=round(float(np.mean([x.avg_logprob for x in seg])),2) if seg else -9)
    if fon is not None:
        with torch.no_grad(): z=fon(torch.from_numpy((y-y.mean())/(y.std()+1e-7))[None]).logits[0].argmax(-1).tolist()
        o["fonemas"]=" ".join(voc[a] for i,a in enumerate(z) if (i==0 or a!=z[i-1]) and voc[a] not in("<pad>","<s>","</s>","<unk>"))
    out.append(o); print(json.dumps(o,ensure_ascii=False),flush=True)
json.dump(out,open(sys.argv[2],"w"),ensure_ascii=False,indent=1)
