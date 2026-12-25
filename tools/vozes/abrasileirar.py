"""Faz um timbre desenhado (desenho/*.wav) falar com sotaque do Brasil; o resultado vira a voz de referência. uso: abrasileirar.py threads personagem:arquivo:semente ..."""
import os,sys,time,torch,soundfile as sf; V=os.environ.get("VOZ_DIR","voz").rstrip("/")+"/"; AQUI=os.path.dirname(os.path.abspath(__file__))+"/"; sys.path.insert(0,AQUI); torch.set_num_threads(int(sys.argv[1]))
from elenco import REF; from chatter_br import carregar
m=carregar()
for x in sys.argv[2:]:
    q,f,s=x.split(":"); a=time.time(); torch.manual_seed(int(s)); w=m.generate(REF[q][0],language_id="pt",audio_prompt_path=V+f"desenho/{f}.wav",exaggeration=0.5,cfg_weight=0.5)
    sf.write(V+f"desenho/bs-{q}-{f}-{s}.wav",w[0].numpy(),m.sr); print("bs",q,f,s,"%.1fs em %.0fs"%(w.shape[1]/m.sr,time.time()-a),flush=True)
print("FIM bs",flush=True)
