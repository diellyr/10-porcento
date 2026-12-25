"""Apara o silêncio, iguala o volume (-17 LUFS) e grava MP3 mono. Devolve a duração, o volume de origem, a curva de volume (20 por segundo, 0 a 9)
e quanto som há nas pontas, em dB abaixo das partes fortes (perto de 0: a fala foi cortada no meio de um som). uso: preparar.py entrada.wav saida.mp3"""
import sys,subprocess,re,json,numpy as np
def preparar(ent,sai,taxa=None):
    corte="silenceremove=start_periods=1:start_threshold=-46dB:start_silence=0.05,areverse,silenceremove=start_periods=1:start_threshold=-46dB:start_silence=0.2,areverse,highpass=f=65"
    m=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",ent,"-af",corte+",ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr
    I=float(re.findall(r"I:\s+(-?[\d.]+) LUFS",m)[-1]); g=-17-I
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",ent,"-af",f"{corte},volume={g:.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=disabled,afade=t=in:d=0.02","-ac","1",*(["-ar",str(taxa)] if taxa else []),"-c:a","libmp3lame","-b:a","64k","-map_metadata","-1",sai],check=True)
    y=np.frombuffer(subprocess.run(["ffmpeg","-loglevel","error","-i",sai,"-f","s16le","-ac","1","-ar","16000","-"],capture_output=True,check=True).stdout,dtype=np.int16)/32768
    e=np.array([np.sqrt(np.mean(y[i:i+800]**2)) for i in range(0,len(y),800)]); v=np.clip(np.round(e/np.percentile(e,95)*8),0,9).astype(int).tolist()
    ponta=lambda z: round(20*np.log10(np.sqrt(np.mean(z**2))/np.percentile(e,95)+1e-4),1)
    return dict(dur=round(len(y)/16000,2),lufs=round(I,1),v=v,comeco=ponta(y[320:800]),fim=ponta(y[-960:-240]))
if __name__=="__main__": print(json.dumps(preparar(*sys.argv[1:3])))
