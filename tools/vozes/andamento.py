"""Barra de progresso de uma leva de gravações. uso: andamento.py <pasta> <tomadas.json>"""
import sys,json,glob,os
P=sys.argv[1].rstrip("/")+"/"; F={f"{x['id']}@{x['semente']}" for x in json.load(open(sys.argv[2],encoding="utf-8"))}; T=len(F)
tem=lambda padrao: sum(os.path.basename(a).rsplit(".",1)[0] in F for a in glob.glob(P+padrao) if ".tmp" not in a)
conf={json.loads(l)["nome"] for l in open(P+"conferencia.jsonl",encoding="utf-8")}&F if os.path.exists(P+"conferencia.jsonl") else set()
for nome,n in (("Escolher os sons",tem("sons/*.json")),("Gerar o áudio",tem("ondas/*.wav")),("Conferir",len(conf))):
    print(f"{nome:<17} {'█'*(20*n//T)}{'░'*(20-20*n//T)} {100*n//T:3d}%  {n} de {T}")
