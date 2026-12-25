"""Fabrica as salas 3D do jogo.

    export MEUS10_MODELOS=<saída de modelos.py>  MEUS10_SAIDA=<pasta de trabalho>  PW_CHROMIUM_PATH=<chromium>
    python tools/blender/salas/fazer.py [--previa[=vista]] [--rapido] [--so-graficos] [--so-ficha] sala [sala…]

Para cada sala: monta as peças (n1.py … n7.py; o lado de fora do prédio é o n0.py), desenha a folha de gráficos, calcula a luz, grava public/jogo/3d/salas/<sala>.glbz
e anota em src/game/ui/three/salas.json os lugares das pessoas e dos pontos clicáveis que mudaram.
"""
from __future__ import annotations

import importlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
sys.path.insert(0, str(AQUI))
from malha import D, W, XI, ZI, Sala, srgb  # noqa: E402

TRAB = Path(os.environ.get("MEUS10_SAIDA", AQUI / "saida"))
UV_ESC, BRILHO = 16.0, 8.0


def salas():
    r = {}
    for n in range(8):
        try:
            m = importlib.import_module(f"n{n}")
        except ModuleNotFoundError as e:
            if e.name != f"n{n}":
                raise
            continue
        r.update(m.SALAS)
    return r


def empacotar(artes):
    """Prateleiras: cada desenho ganha um lugar na folha (com sobra de 3 pontos)."""
    it = [(k, max(24, round(a["w"] * a["ppm"])), max(16, round(a["h"] * a["ppm"]))) for k, a in artes.items()]; it.sort(key=lambda i: -i[2]); melhor = None
    for L in (512, 768, 1024, 1280, 1536, 2048):
        x = y = alt = 0; pos = {}; m = 3
        for k, w, h in it:
            if w + 2 * m > L:
                break
            if x + w + 2 * m > L:
                x, y, alt = 0, y + alt, 0
            pos[k] = (x + m, y + m, w, h); x += w + 2 * m; alt = max(alt, h + 2 * m)
        else:
            A = y + alt; A += -A % 4
            if A <= 2048 and (melhor is None or max(L, A) * L * A < melhor[0]):
                melhor = (max(L, A) * L * A, L, A, pos)
    if melhor is None:
        raise RuntimeError("gráficos demais para uma folha de 2048")
    return melhor[1:]


def graficos(sala, pasta):
    """Folha de gráficos da sala; ajusta o UV das peças e devolve a cor média de cada desenho."""
    if not sala.artes:
        return None, {}
    from PIL import Image

    import artes as Q
    usadas = {p.get("arte") for p in sala.p}; sala.artes = {k: a for k, a in sala.artes.items() if k in usadas}; L, A, pos = empacotar(sala.artes); f = pasta / "graficos.png"; (pasta / "itens.json").write_text(json.dumps(dict(largura=L, altura=A, css=Q.CSS, fontes=str(AQUI / "base" / "fontes"), itens=[dict(x=x, y=y, w=w, h=h, html=sala.artes[k]["html"]) for k, (x, y, w, h) in pos.items()]))); subprocess.run(["node", str(AQUI / "graficos.mjs"), str(pasta / "itens.json"), str(f)], check=True)
    a = np.asarray(Image.open(f).convert("RGB")).copy(); med = {}
    for k, (x, y, w, h) in pos.items():
        q = a[y:y + h, x:x + w].astype(float) / 255; med[k] = np.where(q <= .04045, q / 12.92, ((q + .055) / 1.055) ** 2.4).mean((0, 1))
        for i in range(1, 4):                                                       # borda repetida para fora: nada de vizinho vazando no filtro
            a[y - i, x:x + w], a[min(y + h - 1 + i, A - 1), x:x + w] = a[y, x:x + w], a[y + h - 1, x:x + w]
        for i in range(1, 4):
            a[y - 3:y + h + 3, x - i], a[y - 3:y + h + 3, min(x + w - 1 + i, L - 1)] = a[y - 3:y + h + 3, x], a[y - 3:y + h + 3, x + w - 1]
    Image.fromarray(a).save(f)
    for p in sala.p:
        if p.get("arte"):
            x, y, w, h = pos[p["arte"]]; u = np.clip(p["uv"], 0, 1); p["uv"] = np.stack([(x + 0.5 + u[:, 0] * (w - 1)) / L, (y + 0.5 + u[:, 1] * (h - 1)) / A], 1)
    return f, med


def avesso(sala):
    """Peças fechadas com as faces viradas para dentro: a prévia mostra certo, o jogo não."""
    r = []
    for i, p in enumerate(sala.p):
        v, t = p["v"], p["t"]
        if len(t) < 4:
            continue
        _, inv = np.unique(np.round(v, 5), axis=0, return_inverse=True); q = inv.ravel()[t]; e = np.sort(np.concatenate([q[:, (0, 1)], q[:, (1, 2)], q[:, (2, 0)]]), 1); _, n = np.unique(e, axis=0, return_counts=True)
        if (n == 1).any():                                                          # aberta: não dá para saber
            continue
        c = v - v.mean(0); vol = np.einsum("ij,ij->i", c[t[:, 0]], np.cross(c[t[:, 1]], c[t[:, 2]])).sum() / 6
        if vol < -1e-9:
            r.append((i, p["no"], v.mean(0).round(2).tolist(), len(t)))
    return r


def ocupacao(sala, passo=0.1, y0=0.16, y1=1.5):
    """Grade do piso com o que está ocupado na altura do corpo: amostra as faces a cada 4 cm e fecha o miolo dos volumes."""
    from scipy.ndimage import binary_fill_holes
    nx, nz = round(W / passo), round(D / passo); g = np.zeros((nz + 2, nx + 2), bool)      # uma casa livre em volta: só enche o que é fechado de verdade
    for p in sala.p:
        if p["no"] != "fixo":
            continue
        t = p["v"][p["t"]]; t = t[(t[..., 1].max(1) > y0) & (t[..., 1].min(1) < y1)]; n = np.clip(np.ceil(np.linalg.norm(t - np.roll(t, 1, 1), axis=2).max(1) / 0.04), 1, 300).astype(int)
        for k in np.unique(n):
            a, b = np.meshgrid(np.arange(k + 1), np.arange(k + 1)); m = a + b <= k; q = np.stack([a[m], b[m], k - a[m] - b[m]], 1) / k
            for lote in np.array_split(t[n == k], max(1, (n == k).sum() * len(q) // 2_000_000 + 1)):
                c = np.einsum("pk,mkx->mpx", q, lote).reshape(-1, 3); c = c[(c[:, 1] > y0) & (c[:, 1] < y1)]; i = np.floor((c[:, 0] + W / 2) / passo).astype(int) + 1; j = np.floor((c[:, 2] + D / 2) / passo).astype(int) + 1; d = (i > 0) & (i <= nx) & (j > 0) & (j <= nz); g[j[d], i[d]] = True
    return binary_fill_holes(g)[1:-1, 1:-1]


def quantizar(sala, com, sem, pasta):
    """Junta as duas famílias de cada nó no formato de vértice do jogo."""
    nos = [n for n in ("fixo", "N", "S", "W", "E", "porta", *sorted({n for n in (*com, *sem) if n.startswith(("x_", "q"))})) if n in com or n in sem]; esc = float(max(np.abs(np.concatenate([m["v"] for m in (*com.values(), *sem.values())])).max(), 1)) * 1.0001; buf = bytearray(); mal = []

    def poe(a, tipo):
        while len(buf) % 4:
            buf.append(0)
        r = dict(tipo=tipo, de=len(buf), n=int(a.size)); buf.extend(a.astype("<" + tipo).tobytes()); return r
    u8 = lambda x: np.clip(np.round(x * 255), 0, 255)
    for no in {"N", "S", "W", "E"} & {*nos}:                                        # as paredes são malhas soltas: cada uma passa um pouco da quina, ou aparece um risco claro nela
        for m in (com.get(no), sem.get(no)):
            if m is not None and len(m["v"]):
                e, passa = (0, 0.03) if no in "NS" else (2, 0.004); canto = (np.abs(np.abs(m["v"][:, 0]) - XI) < 0.002) & (np.abs(np.abs(m["v"][:, 2]) - ZI) < 0.002); m["v"] = m["v"].copy(); m["v"][canto, e] += np.sign(m["v"][canto, e]) * passa
    for no in nos:
        L = {k: [] for k in ("v", "n", "uv", "uv2", "cor", "mat", "luz", "t")}; base = 0
        for fam, m in ((1, com.get(no)), (0, sem.get(no))):
            if m is None or not len(m["v"]):
                continue
            k = len(m["v"]); arte = m["cam"] == 255; uv = m["uv"].copy(); t = m["t"]
            if (~arte).any():                                                       # textura repetida: tira voltas inteiras, peça por peça
                from scipy.sparse import coo_matrix
                from scipy.sparse.csgraph import connected_components
                _, c = connected_components(coo_matrix((np.ones(len(t) * 2), (np.r_[t[:, 0], t[:, 1]], np.r_[t[:, 1], t[:, 2]])), shape=(k, k)), directed=False); lo = np.full((c.max() + 1, 2), np.inf); hi = -lo; np.minimum.at(lo, c, uv); np.maximum.at(hi, c, uv); uv = np.where(arte[:, None], uv, (uv - np.floor((lo + hi) / 2)[c]) / UV_ESC)
                if not fam:                                                         # peça pequena e lisa: a textura não se vê; folha: uma luz só (arquivo menor)
                    uv[m["cam"] == 0] = 0; n4 = np.bincount(c); lo3, hi3 = np.full((len(n4), 3), np.inf), np.full((len(n4), 3), -np.inf); np.minimum.at(lo3, c, m["v"]); np.maximum.at(hi3, c, m["v"]); folha = (n4 == 4) & ((hi3 - lo3).max(1) < 0.62)
                    for q in ("luz", "vis"):
                        s_ = np.zeros((len(n4), *m[q].shape[1:])); np.add.at(s_, c, m[q]); s_ = (s_.T / n4).T; f_ = folha[c]; m[q] = m[q].copy(); m[q][f_] = s_[c[f_]]
                if np.abs(uv).max() > 1:
                    print("  aviso: textura com repetição demais", round(float(np.abs(uv).max() * UV_ESC), 1))
            luz = np.sqrt(np.clip(m["luz"] / 3.0, 0, 1)) if not fam else np.zeros((k, 3)); vis = m["vis"] if not fam else np.zeros(k)
            L["v"].append(np.c_[np.round(m["v"] / esc * 32767), np.zeros(k)]); L["n"].append(np.c_[m["n"], np.zeros(k)]); L["uv"].append(np.clip(np.round(uv * 32767), -32767, 32767)); L["uv2"].append(np.clip(np.round(m["uv2"] * 65535), 0, 65535) if fam else np.zeros((k, 2))); L["cor"].append(np.c_[u8(srgb(m["cor"])), u8(m["asp"])]); L["mat"].append(np.c_[m["cam"], u8(m["met"]), u8(np.minimum(m["bri"], 1)), fam + 2 * m["passa"]]); L["luz"].append(np.c_[u8(luz), u8(vis)]); L["t"].append(t + base); base += k
        q = {k: np.concatenate(a) for k, a in L.items()}; mal.append(dict(no=no, v=poe(q["v"], "i2"), n=poe(q["n"], "f4"), uv=poe(q["uv"], "i2"), uv2=poe(q["uv2"], "u2"), cor=poe(q["cor"], "u1"), mat=poe(q["mat"], "u1"), luz=poe(q["luz"], "u1"), t=poe(q["t"], "u4")))
    (pasta / "sala.bin").write_bytes(bytes(buf)); (pasta / "sala.json").write_text(json.dumps(dict(escala=esc, malhas=mal, extras=dict(sala=sala.nome, porta=sala.info.get("porta", "S"), uv=UV_ESC, brilho=BRILHO, luz=3.0, reflexo=6.0, sonda=sala.info.get("sonda", [0, 1.45, 0]), **({"caixa": sala.info["caixa"]} if "caixa" in sala.info else {})))))


def feixe(s):
    """A força dos raios de sol depende da luz calculada: sem calcular de novo, vale a que está na ficha."""
    f = json.loads((RAIZ / "src" / "game" / "ui" / "three" / "salas.json").read_text()).get(s.nome, {}).get("feixe")
    if f is not None:
        s.info["feixe"] = min(f, s.info.get("feixe", 1))


def so_ficha(nome, montar):
    """Só mudou o lugar de alguém ou de um ponto clicável: refaz a ficha e a planta, sem calcular a luz de novo."""
    s = Sala(nome); montar(s); feixe(s); anotar(s, RAIZ / "public" / "jogo" / "3d" / "salas" / f"{nome}.glbz"); print(f"{nome}: ficha refeita", flush=True)


def fazer(nome, montar, previa=None, rapido=False, so_graficos=False):
    from PIL import Image
    t0 = time.time(); pasta = TRAB / nome; pasta.mkdir(parents=True, exist_ok=True); s = Sala(nome); montar(s); print(f"{nome}: {len(s.p)} peças, {sum(len(p['t']) for p in s.p)} triângulos, {len(s.artes)} gráficos, montada em {time.time() - t0:.1f}s", flush=True); av = avesso(s); av and print(f"  aviso: {len(av)} peças do avesso", av[:4], flush=True); folha, med = graficos(s, pasta)
    if so_graficos:                                                                # a luz já calculada (sala.bin) continua valendo
        if (pasta / "sala.bin").exists():
            feixe(s); gravar(s, pasta)
        return
    if previa:
        import previa as V
        for v in previa.split(","):
            V.previa(s, folha, pasta / f"previa-{v}.jpg", vista=v)
        print(f"  prévia em {time.time() - t0:.1f}s", flush=True); return
    import assar as A
    com, sem, luz, vis, pano = A.assar(s, med, rapido, diz=lambda t: print(t, flush=True)); g = np.random.default_rng(0); r8 = lambda a, m: Image.fromarray(np.clip(np.sqrt(np.clip(a / m, 0, 1)) * 255 + g.random(a.shape) , 0, 255).astype(np.uint8)); r8(luz, 3.0).save(pasta / "luz.png"); Image.fromarray(np.clip(vis[..., 0] * 255 + g.random(vis.shape[:2]), 0, 255).astype(np.uint8)).save(pasta / "chave.png"); r8(pano, 6.0).save(pasta / "reflexo.png"); quantizar(s, com, sem, pasta); gravar(s, pasta); print(f"  total {time.time() - t0:.1f}s", flush=True)


def gravar(s, pasta):
    glb = RAIZ / "public" / "jogo" / "3d" / "salas" / f"{s.nome}.glbz"; subprocess.run(["node", str(AQUI / "gravar.mjs"), str(pasta), str(glb)], check=True); anotar(s, glb)


def anotar(s, glb):
    """Ficha da sala para o jogo (salas.json) e grade do que está ocupado, só para os testes (ocupacao.json)."""
    import fcntl
    import zlib
    ficha = {"v": f"{zlib.crc32(glb.read_bytes()):08x}"} | {k: v for k, v in s.info.items() if v and k not in ("sonda", "caixa", "externo")}; g = ocupacao(s); grade = ["".join("#" if x else "." for x in l) for l in g]
    with open(AQUI / "ocupacao.trava", "w") as trava:                              # várias salas podem ser fabricadas ao mesmo tempo
        fcntl.flock(trava, fcntl.LOCK_EX)
        for arq, dado in ((RAIZ / "src" / "game" / "ui" / "three" / "salas.json", ficha), *(() if s.info.get("externo") else ((AQUI / "ocupacao.json", grade),))):
            d = json.loads(arq.read_text()) if arq.exists() else {}; d[s.nome] = dado; arq.write_text("{\n" + ",\n".join(f" {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in sorted(d.items())) + "\n}\n")


if __name__ == "__main__":
    ops = [a for a in sys.argv[1:] if a.startswith("--")]; nomes = [a for a in sys.argv[1:] if not a.startswith("--")]; todas = salas(); pv = next((o.split("=")[1] if "=" in o else "sala" for o in ops if o.startswith("--previa")), None)
    for n in nomes or todas:
        so_ficha(n, todas[n]) if "--so-ficha" in ops else fazer(n, todas[n], pv, "--rapido" in ops, "--so-graficos" in ops)
