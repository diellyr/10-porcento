"""Tom de voz rápido: mediana, faixa e parte sonora. uso: tom.py arquivo..."""
import sys,librosa,numpy as np,parselmouth
for f in sys.argv[1:]:
    y,_=librosa.load(f,sr=16000,mono=True); p=parselmouth.Sound(y.astype(np.float64),16000).to_pitch_ac(0.01,50,15,False,0.03,0.45,0.02,0.35,0.14,600).selected_array["frequency"]; v=p[p>0]
    F=parselmouth.Sound(y.astype(np.float64),16000).to_formant_burg(0.01,5,5500 if np.median(v)>170 else 5000,0.025); t=[i*0.01 for i in range(len(p)) if p[i]>0]; f3=np.nanmedian([F.get_value_at_time(3,x) for x in t]); f2=np.nanmedian([F.get_value_at_time(2,x) for x in t])
    print(f"{f.split('/')[-1]:28s} {len(y)/16000:4.1f}s tom {np.median(v):3.0f}Hz ({np.percentile(v,10):.0f}-{np.percentile(v,90):.0f}) F2 {f2:.0f} F3 {f3:.0f}")
