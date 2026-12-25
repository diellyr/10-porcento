"""Desenha timbres novos a partir da descrição do personagem (elenco.py). uso: desenhar.py <threads> <quantos> personagem...; grava desenho/<personagem>-<n>.wav"""
import os,sys,time,torch,soundfile as sf; V=os.environ.get("VOZ_DIR","voz").rstrip("/")+"/"; AQUI=os.path.dirname(os.path.abspath(__file__))+"/"; sys.path.insert(0,AQUI); torch.set_num_threads(int(sys.argv[1]))
from elenco import REF; from qwen_tts import Qwen3TTSModel
os.makedirs(V+"desenho",exist_ok=True); m=Qwen3TTSModel.from_pretrained(V+"modelos/Qwen3-TTS-12Hz-1.7B-VoiceDesign",device_map="cpu",dtype=torch.bfloat16,attn_implementation="sdpa"); n=int(sys.argv[2])
for q in sys.argv[3:]:
    a=time.time(); torch.manual_seed(3); w,sr=m.generate_voice_design(text=[REF[q][0]]*n,instruct=[REF[q][1]]*n,language=["Portuguese"]*n)
    for i,x in enumerate(w): sf.write(V+f"desenho/{q}-{i}.wav",x,sr)
    print(q,["%.1f"%(len(x)/sr) for x in w],"%.0fs"%(time.time()-a),flush=True)
