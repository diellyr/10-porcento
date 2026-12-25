"""Das fotos de fotografar.mjs para as cenas do modo 2D: o fundo de cada sala e uma camada recortada para cada personagem e estado.

  python -I tools/cenas2d/recortar.py <pasta das fotos> [sala …]

Cada camada é a diferença entre a foto com e sem a coisa. O que é opaco vem da comparação com a foto "fantasma" (nome~, em que o objeto
não aparece mas faz sombra); o que é sombra vira escurecimento, para cair direito também sobre as outras camadas. As camadas são
empilhadas de trás para a frente pela altura dos pés na imagem (a câmera não inclina para os lados: na mesma linha, mesma distância).
Com a foto "prova" (tudo ao mesmo tempo), confere o empilhamento e imprime o erro.
"""
import hashlib, io, json, re, sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

RAIZ = Path(__file__).resolve().parents[2]; SAI = RAIZ / "public/jogo/cenas"; FICHA = RAIZ / "src/game/ui/art/cenas.json"
L, A = 1600, 900
ler = lambda p: np.asarray(Image.open(p).convert("RGB"), np.float32)
reduz = lambda a, m=Image.LANCZOS: np.stack([np.asarray(Image.fromarray(a[..., i]).resize((L, A), m)) for i in range(a.shape[2])], 2) if a.ndim == 3 else np.asarray(Image.fromarray(a).resize((L, A), m))
sulco = lambda nome: re.sub(r"[^a-z0-9]+", "-", nome.lower()).strip("-")


def limpo(m, menor):
    """Tira os salpicos (menos de `menor` pontos ligados)."""
    r, n = nd.label(m, np.ones((3, 3)))
    if not n:
        return m
    return (np.bincount(r.ravel()) >= menor)[r] & m


def camada(ref, foto, sombra):
    """RGBA 0..1 (cor, alfa) e o que é opaco, já no tamanho final."""
    k = foto.shape[1] / L; dif = np.abs(foto - (ref if sombra is None else sombra)).max(2); cheio = limpo(dif > 3.5, int(26 * k * k)); cheio = nd.binary_closing(cheio, np.ones((3, 3)), iterations=1) | cheio
    if sombra is None:
        cheio = nd.binary_dilation(cheio, iterations=2)
    cob = np.clip(reduz(cheio.astype(np.float32), Image.BOX), 0, 1); F, R = np.clip(reduz(foto), 0, 255), np.clip(reduz(ref), 0, 255); S = R if sombra is None else np.clip(reduz(sombra), 0, 255)
    a = np.zeros((A, L), np.float32); cor = np.zeros((A, L, 3), np.float32)
    if sombra is not None:                                                       # o menor escurecimento que explica a sombra
        perto = limpo(nd.uniform_filter(np.abs(S - R).max(2), 3) > 1.6, 60); a = np.where(perto, np.clip(((R - S) / np.maximum(R, 1)).max(2), 0, 1), 0); a[a < 0.012] = 0
        cor = np.where(a[..., None] > 0, np.clip((S - (1 - a[..., None]) * R) / np.maximum(a[..., None], 1e-3), 0, 255), 0)
    c = cob[..., None]; obj = np.where(c > 0.02, np.clip((F - (1 - c) * S) / np.maximum(c, 0.02), 0, 255), 0); T = cob + (1 - cob) * a
    rgb = np.where(T[..., None] > 0, (c * obj + (1 - c) * a[..., None] * cor) / np.maximum(T[..., None], 1e-4), 0)
    return rgb, T, cob


def partes(rgb, alfa, cob):
    """Objetos separados viram camadas separadas (cada um tem a sua distância); a sombra fica com o objeto mais próximo."""
    r, n = nd.label(nd.binary_dilation(cob > 0.3, iterations=9))
    if n < 2:
        return [(rgb, alfa, cob)]
    dono = r[tuple(nd.distance_transform_edt(r == 0, return_distances=False, return_indices=True))]
    return [(rgb, np.where(dono == i, alfa, 0), np.where(dono == i, cob, 0)) for i in range(1, n + 1)]


def empilha(fundo, camadas):
    out = fundo.copy()
    for rgb, a, *_ in camadas:
        out = out * (1 - a[..., None]) + rgb * a[..., None]
    return out


def grava(nome, rgb, alfa=None, q=84):
    """WebP recortado na caixa do que aparece; devolve a caixa em % e os bytes."""
    x0, y0, x1, y1 = 0, 0, L, A
    if alfa is not None:
        ys, xs = np.nonzero(alfa > 0.012); x0, x1, y0, y1 = max(0, xs.min() - 1), min(L, xs.max() + 2), max(0, ys.min() - 1), min(A, ys.max() + 2)
    d = np.clip(rgb[y0:y1, x0:x1] + 0.5, 0, 255).astype(np.uint8)
    if alfa is not None:
        d = np.dstack([d, np.clip(alfa[y0:y1, x0:x1] * 255 + 0.5, 0, 255).astype(np.uint8)])
    b = io.BytesIO(); Image.fromarray(d).save(b, "WEBP", quality=q, method=6, alpha_quality=88); (SAI / f"{nome}.webp").write_bytes(b.getvalue())
    return [round(100 * v, 2) for v in (x0 / L, y0 / A, (x1 - x0) / L, (y1 - y0) / A)], b.getvalue()


def sala(pasta, ficha):
    nome = pasta.name; m = json.loads((pasta / "medidas.json").read_text()); base = ler(pasta / "base.png"); fotos = {"base": base}; soma = hashlib.sha1(); kb = 0
    pega = lambda n: fotos.setdefault(n, ler(pasta / f"{n}.png"))
    for velho in [p for p in SAI.glob(f"{nome}.*webp")] + [SAI / f"{nome}.webp"]:
        velho.unlink(missing_ok=True)
    fundo = np.clip(reduz(base), 0, 255); _, b = grava(nome, fundo); soma.update(b); kb += len(b); saida = {"pontos": {k: [round(100 * v, 2) for v in p] for k, p in m["base"]["pontos"].items()}, "pessoas": {}, "estados": {}}; todas = {}
    pc = lambda r: [round(100 * v, 2) for v in r[:3]]; saida["rostos"] = [pc(r) for r in m["base"]["rostos"]]
    if m["base"].get("tv"):                                                      # a espera é escrita ao vivo na televisão; quem está na frente dela volta por cima
        q = m["base"]["tv"]; area = Image.new("L", (L, A)); ImageDraw.Draw(area).polygon([(x * L, y * A) for x, y in q], fill=255); area = nd.binary_dilation(np.asarray(area) > 0, iterations=2)
        d = reduz(ler(pasta / "tv-cinza.png") - ler(pasta / "tv-preta.png")).mean(2); a = np.where(area, 1 - np.clip(d / np.percentile(d[area], 80), 0, 1), 0); a[a < 0.03] = 0; cx, b = grava(f"{nome}.tela", fundo, a); soma.update(b); kb += len(b)
        saida["tv"] = {"cantos": [[round(100 * v, 2) for v in p] for p in q], "frente": ["tela", *cx, 0]}
    for n, f in m["fotos"].items():
        gente = "quem" in f; ref = pega(f.get("sobre") or "base"); som = None if f.get("troca") else ler(pasta / f"{n}~.png"); rgb, alfa, cob = camada(ref, pega(n), som); lista = []
        if not (cob > 0.3).any():
            print(f"   {nome}/{n}: nada muda"); continue
        antes = m["fotos"][f["sobre"]]["rostos"] if f.get("sobre") else m["base"]["rostos"]; novos = [r for r in f["rostos"] if r not in antes]
        for i, (c, a, o) in enumerate([(rgb, alfa, cob)] if novos or f.get("troca") else partes(rgb, alfa, cob)):
            arq = f"{nome}.{sulco(n)}{'' if not i else '-%d' % (i + 1)}"; cx, b = grava(arq, c, a); soma.update(b); kb += len(b)
            pe = 100 * f["pe"] if gente else 100 * novos[0][3] if novos else 100 * (np.nonzero((o > 0.5).any(1))[0].max() + 1) / A
            lista.append([arq[len(nome) + 1:], *cx, round(pe, 2)]); todas[arq] = (c, a, pe, n)
        if gente:
            saida["pessoas"].setdefault(f["hotspot"], {})[f["quem"]] = {"marca": [round(100 * v, 2) for v in f["marca"]], "rosto": pc(novos[0]), "c": lista[0]}
        else:
            saida["estados"][n] = {"c": lista, **({"rostos": [pc(r) for r in novos]} if novos else {})}
    saida["v"] = soma.hexdigest()[:8]; ficha[nome] = saida; erro = ""
    if (pasta / "prova.png").exists():
        quem = {h: list(p)[-1] for h, p in saida["pessoas"].items()}; usa = lambda n: ("+" in n and any(m["fotos"][n].get("hotspot") == h and m["fotos"][n]["quem"] == q for h, q in quem.items())) or ("+" not in n and n not in FORA.get(nome, ()))
        junto = empilha(fundo, [t for t in sorted(todas.values(), key=lambda t: t[2]) if usa(t[3])]); P = np.clip(reduz(ler(pasta / "prova.png")), 0, 255); e = np.abs(junto - P).max(2); erro = f" · prova: erro médio {e.mean():.2f}, pontos com mais de 24: {(e > 24).sum()}"
        Image.fromarray(np.concatenate([junto, P, np.repeat(np.clip(e * 4, 0, 255)[..., None], 3, 2)], 1).astype(np.uint8)).resize((2400, 450), Image.LANCZOS).save(pasta / "prova.jpg", quality=88)
    print(f"{nome}: {len(todas)} camadas, {kb / 1024:.0f} KB{erro}", flush=True)


def mapa(pasta, ficha):
    """Vista aérea de um nível: a foto inteira e o contorno de cada sala (piso + alto das paredes), que vira botão."""
    from scipy.spatial import ConvexHull
    m = json.loads((pasta / "medidas.json").read_text()); im = Image.open(pasta / "base.png").convert("RGB").resize((1400, 868), Image.LANCZOS); b = io.BytesIO(); im.save(b, "WEBP", quality=82, method=6); (SAI / f"{pasta.name}.webp").write_bytes(b.getvalue()); s = {}
    for k, r in m["salas"].items():
        p = np.array(r["chao"] + r["topo"]); s[k] = {"area": [[round(100 * float(v), 2) for v in p[i]] for i in ConvexHull(p).vertices], "placa": [round(100 * v, 2) for v in r["placa"]]}
    ficha[pasta.name.removeprefix("mapa-")] = {"v": hashlib.sha1(b.getvalue()).hexdigest()[:8], "salas": s}; print(f"{pasta.name}: {len(b.getvalue()) / 1024:.0f} KB", flush=True)


FORA = {"recepcao": ("melhoria", "obra", "carrao"), "enfermagem": ("melhoria",), "cofre": ("obra", "carrao")}   # estados que não estão na foto da prova

if __name__ == "__main__":
    raiz = Path(sys.argv[1]); SAI.mkdir(parents=True, exist_ok=True); atual = json.loads(FICHA.read_text()) if FICHA.exists() else {"salas": {}, "mapas": {}}
    for p in sorted(raiz.iterdir()):
        if (p / "medidas.json").exists() and (len(sys.argv) < 3 or p.name in sys.argv[2:]):
            mapa(p, atual["mapas"]) if p.name.startswith("mapa-") else sala(p, atual["salas"])
    FICHA.write_text(json.dumps(atual, ensure_ascii=False, separators=(",", ":")) + "\n")
