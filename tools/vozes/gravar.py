"""Grava falas com o Chatterbox pt-BR, em lote. Escolhe os sons de cada fala (T3) e deixa a onda para ondas.py.
uso: gravar.py <threads> <pasta> <tomadas.json>   tomadas.json = [{"id","quem","lido","emocao","semente"}]; "ref" (opcional) troca refs/<quem>.flac
Sai em <pasta>/sons/<id>@<semente>.json; as vozes analisadas ficam em <pasta>/vozes/<quem>.pt. O que já existe não é refeito."""
import os,sys,json,time,gc,ctypes,torch; AQUI=os.path.dirname(os.path.abspath(__file__))+"/"; sys.path.insert(0,AQUI); torch.set_num_threads(int(sys.argv[1]))
C=ctypes.CDLL(None); C.mallopt(-3,8<<20)   # blocos acima de 8 MB voltam para o sistema quando soltos; sem isto o processo passava de 8 GB
from chatter_br import carregar; from lote import Motor,Falante
# exagero e cfg por emoção: quanto maior o exagero, mais viva a fala; cfg menor segura o ritmo quando ela fica viva demais
EMO={"serio":(.45,.5),"neutro":(.45,.5),"triste":(.4,.5),"preocupado":(.5,.5),"irônico":(.55,.5),"irritado":(.65,.5),"surpreso":(.7,.4),"feliz":(.75,.4)}
P=sys.argv[2].rstrip("/")+"/"; os.makedirs(P+"sons",exist_ok=True); os.makedirs(P+"vozes",exist_ok=True); fora=lambda x:P+f"sons/{x['id']}@{x['semente']}.json"
F=[x for x in json.load(open(sys.argv[3],encoding="utf-8")) if not os.path.exists(fora(x))]; F.sort(key=lambda x:len(x["lido"])); m=carregar(); V={}
for q,ref in sorted({x["quem"]:x.get("ref") for x in F}.items()):
    V[q]=Falante(m,ref or AQUI+f"refs/{q}.flac"); json.dump(ref or AQUI+f"refs/{q}.flac",open(P+f"vozes/{q}.json","w")); torch.save({k:v for k,v in V[q].gen.items()},P+f"vozes/{q}.pt")
M=Motor(m); m.s3gen=None; gc.collect(); C.malloc_trim(0); t0=time.time(); n=i=0; N=int(os.environ.get("LOTE","12"))
while i<len(F):
    k=N
    while k>1 and k*(260+5*len(F[min(len(F),i+k)-1]["lido"]))>7500: k-=1   # memória do lote: perto de 2 GB no máximo
    L=F[i:i+k]; i+=k; t=time.time(); r=M.sons([(V[x["quem"]],x["lido"],EMO[x["emocao"]][0],x["semente"],EMO[x["emocao"]][1]) for x in L])
    for x,(k,ok,pq) in zip(L,r): json.dump(dict(id=x["id"],quem=x["quem"],semente=x["semente"],lido=x["lido"],texto=x.get("texto"),terminou=ok,fim=pq,sons=k),open(fora(x)+".tmp","w"),ensure_ascii=False); os.replace(fora(x)+".tmp",fora(x))
    n+=len(L); C.malloc_trim(0); print(f"{n}/{len(F)} lote em {time.time()-t:.0f}s, {sum(len(k) for k,_,_ in r)/(time.time()-t):.0f} sons/s, total {time.time()-t0:.0f}s",[pq for _,ok,pq in r if not ok],flush=True)
open(P+"sons/FIM","w").close(); print("FIM gravar",flush=True)
