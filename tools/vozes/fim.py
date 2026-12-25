"""Onde termina cada palavra e quanto som sobra depois da última. uso: fim.py arquivo..."""
import os,sys,numpy as np,librosa; from faster_whisper import WhisperModel; V=os.environ.get("VOZ_DIR","voz").rstrip("/")+"/"; AQUI=os.path.dirname(os.path.abspath(__file__))+"/"
m=WhisperModel(V+"modelos/whisper",device="cpu",compute_type="int8",cpu_threads=2)
for f in sys.argv[1:]:
    y,_=librosa.load(f,sr=16000,mono=True); seg,_=m.transcribe(y,language="pt",word_timestamps=True,beam_size=5,vad_filter=False,condition_on_previous_text=False); W=[(w.word.strip(),round(w.start,2),round(w.end,2)) for s in seg for w in s.words]
    e=20*np.log10(np.sqrt(np.array([np.mean(y[i:i+1600]**2) for i in range(0,len(y)-1600,1600)]))+1e-6)
    print(f.split("/")[-1],"dur",round(len(y)/16000,1),"| últimas:",W[-4:]); print("  volume a cada 0,1 s depois:"," ".join(str(int(x)) for x in e[int(W[-1][1]*10):int(W[-1][1]*10)+30]))
