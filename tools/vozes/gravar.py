"""Grava falas com a voz de referência de cada personagem. uso: gravar.py <A|B|C> <threads> fala:semente...; grava piloto/<opção>-<fala>-<semente>.wav
A = Qwen3-TTS, B = Chatterbox pt-BR, C = VoxCPM2 no modo de continuação (segue a gravação de referência e o texto dela)."""
import os,sys,time,json,torch,soundfile as sf; V=os.environ.get("VOZ_DIR","voz").rstrip("/")+"/"; AQUI=os.path.dirname(os.path.abspath(__file__))+"/"; sys.path.insert(0,AQUI); op=sys.argv[1]; torch.set_num_threads(int(sys.argv[2]))
from falas_piloto import FALAS; T={f[0]:f for f in FALAS}; REFS={q:(AQUI+a,t) for q,(a,t) in json.load(open(AQUI+"refs.json",encoding="utf-8")).items()}; EX={"serio":.45,"ironico":.55,"feliz":.75}; os.makedirs(V+"piloto",exist_ok=True)
if op=="A":
    from qwen_tts import Qwen3TTSModel; m=Qwen3TTSModel.from_pretrained(V+"modelos/Qwen3-TTS-12Hz-1.7B-Base",device_map="cpu",dtype=torch.bfloat16,attn_implementation="sdpa"); K={}
    def fala(f):
        r,t=REFS[f[1]]; K[f[1]]=K.get(f[1]) or m.create_voice_clone_prompt(ref_audio=r,ref_text=t); w,sr=m.generate_voice_clone(text=[f[3]],language=["Portuguese"],voice_clone_prompt=K[f[1]]); return w[0],sr
elif op=="B":
    from chatter_br import carregar; m=carregar()
    def fala(f): return m.generate(f[3],language_id="pt",audio_prompt_path=REFS[f[1]][0],exaggeration=EX[f[2]],cfg_weight=0.4 if f[2]=="feliz" else 0.5)[0].numpy(),m.sr
else:
    from voxcpm import VoxCPM; m=VoxCPM(V+"modelos/voxcpm2",enable_denoiser=False,optimize=False,device="cpu")
    def fala(f): r,t=REFS[f[1]]; return m.generate(text=f[3],prompt_wav_path=r,prompt_text=t,reference_wav_path=r,cfg_value=2.0,inference_timesteps=10),m.tts_model.sample_rate
for x in sys.argv[3:]:
    i,s=x.rsplit(":",1); a=time.time(); torch.manual_seed(int(s)); w,sr=fala(T[i]); sf.write(V+f"piloto/{op}-{i}-{s}.wav",w,sr); print(op,i,s,"%.1fs em %.0fs"%(len(w)/sr,time.time()-a),flush=True)
