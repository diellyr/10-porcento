"""Baixa os modelos CC0 da Poly Haven usados nas salas (glTF, texturas de 1K), um por pasta.

    python -I tools/blender/salas/baixar_modelos.py <pasta> nome…
"""
import json
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

UA = {"User-Agent": "salas-3d/1.0"}


def pega(url, arq):
    if arq.exists() and arq.stat().st_size:
        return 0
    arq.parent.mkdir(parents=True, exist_ok=True); d = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90).read(); arq.write_bytes(d); return len(d)


def um(raiz, nome):
    p = (raiz / nome).resolve(); pega(f"https://api.polyhaven.com/files/{nome}", p / "arquivos.json"); g = json.loads((p / "arquivos.json").read_text())["gltf"]; k = g.get("1k") or g[min(g)]; k = k["gltf"]; n = pega(k["url"], p / "modelo.gltf")
    for rel, a in k.get("include", {}).items():
        alvo = (p / rel).resolve()
        if p not in alvo.parents:                                              # o nome vem de fora: nunca escrever fora da pasta do modelo
            raise ValueError(f"caminho inesperado em {nome}: {rel}")
        n += pega(a["url"], alvo)
    return nome, n


if __name__ == "__main__":
    raiz = Path(sys.argv[1]); raiz.mkdir(parents=True, exist_ok=True); total = 0
    with ThreadPoolExecutor(8) as ex:
        for t in [ex.submit(um, raiz, n) for n in sys.argv[2:]]:
            try:
                nome, n = t.result(); total += n
            except Exception as e:                                             # noqa: BLE001
                print("falhou:", e, flush=True)
    print(f"{total / 1e6:.0f} MB")
