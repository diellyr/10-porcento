"""Transforma os sons escolhidos por gravar.py em onda (24 kHz), com a marca-d'água do Chatterbox. Vários processos dividem o trabalho.
uso: ondas.py <threads> <pasta>   grava <pasta>/ondas/<id>@<semente>.wav e termina quando <pasta>/sons/FIM existe e não resta nada."""
import os,sys,glob,json,time,zlib,ctypes; os.environ.setdefault("ONEDNN_PRIMITIVE_CACHE_CAPACITY","16"); C=ctypes.CDLL(None); C.mallopt(-3,8<<20)   # cada comprimento de fala deixava memória presa
import torch,soundfile as sf; AQUI=os.path.dirname(os.path.abspath(__file__))+"/"; sys.path.insert(0,AQUI); torch.set_num_threads(int(sys.argv[1]))
from pathlib import Path; from safetensors.torch import load_file; import perth, librosa, numpy as np
from chatterbox.models.voice_encoder import VoiceEncoder
from chatterbox.models.s3gen import S3Gen; from chatterbox.models.s3tokenizer import SPEECH_VOCAB_SIZE
D=Path(os.environ.get("VOZ_DIR","voz"))/"modelos/chatter-ptbr"; g=S3Gen(); g.load_state_dict(load_file(D/"s3gen_v3.safetensors"),strict=False); g.eval(); marca=perth.PerthImplicitWatermarker()
ve=VoiceEncoder(); ve.load_state_dict(load_file(D/"ve.safetensors")); ve.eval()
def timbre(y,sr): x=ve.embeds_from_wavs([librosa.resample(y,orig_sr=sr,target_sr=16000) if sr!=16000 else y],sample_rate=16000)[0]; return x/np.linalg.norm(x)
memoria=lambda: int(open("/proc/self/statm").read().split()[1])*os.sysconf("SC_PAGE_SIZE")/2**30   # GB em uso
est=g.flow.decoder.estimator; puro=est.forward
def rapido(*a,**kw):   # só esta rede roda em bfloat16; o espectro muda 0,01 em média (inaudível) e o tempo cai pela metade
    with torch.autocast("cpu",dtype=torch.bfloat16): return puro(*a,**kw).float()
est.forward=rapido; P=sys.argv[2].rstrip("/")+"/"; os.makedirs(P+"ondas",exist_ok=True); V={}; n=0; t0=time.time()
while True:
    fim=os.path.exists(P+"sons/FIM"); feito=0
    for a in sorted(glob.glob(P+"sons/*.json")):
        nome=os.path.basename(a)[:-5]; w=P+f"ondas/{nome}.wav"
        if os.path.exists(w): continue
        try: os.close(os.open(w+".trava",os.O_CREAT|os.O_EXCL))   # reserva a fala para este processo
        except FileExistsError: continue
        x=json.load(open(a,encoding="utf-8"))
        if x["quem"] not in V: V[x["quem"]]=(torch.load(P+f"vozes/{x['quem']}.pt",weights_only=True),timbre(librosa.load(json.load(open(P+f"vozes/{x['quem']}.json")),sr=16000)[0],16000))
        v,ref=V[x["quem"]]
        k=torch.tensor([s for s in x["sons"] if s<SPEECH_VOCAB_SIZE]); torch.manual_seed(zlib.crc32(nome.encode()))
        with torch.inference_mode(): y,_=g.inference(speech_tokens=k,ref_dict=dict(v)); y=marca.apply_watermark(y.squeeze(0).numpy(),sample_rate=24000)
        json.dump(dict(igual=round(float(timbre(y,24000)@ref),3)),open(w[:-4]+".json","w")); sf.write(w+".tmp.wav",y,24000); os.replace(w+".tmp.wav",w); os.remove(w+".trava"); n+=1; feito+=1; C.malloc_trim(0)
        if memoria()>3: print("recomeça com a memória limpa, depois de",n,"ondas",flush=True); os.execv(sys.executable,[sys.executable,"-I",*sys.argv])
        if n%10==0: print(n,"ondas em %.0fs"%(time.time()-t0),flush=True)
    if fim and not feito: break
    if not feito: time.sleep(2)
print("FIM ondas",n,"em %.0fs"%(time.time()-t0),flush=True)
