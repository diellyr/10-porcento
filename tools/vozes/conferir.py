"""Junta transcrição, sotaque, tom e semelhança num quadro. uso: conferir.py arquivo... (nomes piloto/<opção>-<fala>-<n>.wav)"""
import sys,json,subprocess,os; V=os.environ.get("VOZ_DIR","voz").rstrip("/")+"/"; AQUI=os.path.dirname(os.path.abspath(__file__))+"/"; sys.path.insert(0,AQUI)
from falas_piloto import FALAS
T={f[0]:f for f in FALAS}; A=[os.path.abspath(a) for a in sys.argv[1:]]; k=str(os.getpid())
json.dump([dict(id=a.split("/")[-1][:-4],arquivo=a,texto=T["-".join(a.split("/")[-1][:-4].split("-")[1:-1])][3]) for a in A],open(V+k+"l.json","w"),ensure_ascii=False)
P=V+"amb/ouvir/bin/python"; a=subprocess.Popen([P,"-I",AQUI+"ouvir.py",V+k+"l.json",V+k+"r.json"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); a.wait(); s=subprocess.run([P,"-I",AQUI+"sotaque.py",V+k+"s.json",*A],capture_output=True); t=subprocess.run([P,"-I",AQUI+"tom.py",*A],capture_output=True,text=True).stdout.splitlines()
S=json.load(open(V+k+"s.json")); R=json.load(open(V+k+"r.json"))
for r,a,l in zip(R,A,t): print(f"{r['id']:32s} erro {r['erro']:4.1f}% brasil {S[a]['brasil']:.2f} {S[a]['trechos']} |{l[28:]} var {r['variacao']} síl/s {r['silabas_s']} pausa {r['pausa']}% conf {r['conf']}\n     {r['ouvido']}")
for x in "lrs": os.remove(V+k+x+".json")
