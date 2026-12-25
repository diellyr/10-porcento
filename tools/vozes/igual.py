"""Semelhança da voz de cada arquivo com a voz de referência (0 a 1). uso: igual.py saida.json ref1.wav=arq1.wav,arq2.wav ..."""
import os,sys,json,librosa,numpy as np,torch; V=os.environ.get("VOZ_DIR","voz").rstrip("/")+"/"; AQUI=os.path.dirname(os.path.abspath(__file__))+"/"; torch.set_num_threads(2)
from safetensors.torch import load_file; from chatterbox.models.voice_encoder import VoiceEncoder
ve=VoiceEncoder(); ve.load_state_dict(load_file(V+"modelos/chatter-ptbr/ve.safetensors")); ve.eval(); r={}
def e(f):
    y,_=librosa.load(f,sr=16000,mono=True); x=ve.embeds_from_wavs([y],sample_rate=16000)[0]; return x/np.linalg.norm(x)
for g in sys.argv[2:]:
    a,b=g.split("="); ea=e(a)
    for f in b.split(","): r[f]=round(float(ea@e(f)),3)
json.dump(r,open(sys.argv[1],"w"),indent=1); print(json.dumps({k.split("/")[-1]:v for k,v in r.items()}))
