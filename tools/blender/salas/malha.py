"""Biblioteca de malhas das salas do jogo (metros; x direita, y para cima, z para a câmera; origem no centro do piso).

Cada peça recebe um material escrito em uma linha:   camada#cor~aspereza*metal!brilho@escala
  "nogueira"            a madeira como ela é
  "liso#2c2f36~.35"     plástico grafite acetinado
  "escovado#e0b050*1"   latão
  "liso#fff4d8!.6"      lâmpada acesa
Tudo (cor, camada, aspereza, metal, brilho) viaja nos vértices: a sala inteira é desenhada com um material só.
"""
from __future__ import annotations

import json
import math
import os
import re
import zlib
from contextlib import contextmanager
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
TAU = 2 * math.pi
MEDIAS = json.loads((AQUI / "texturas.json").read_text())
CAMADAS = list(MEDIAS)
NEUTRAS = {"liso", "parede", "concreto", "porcelanato", "azulejo", "carpete", "tecido", "couro", "escovado", "asfalto", "pedra", "ramo"}
# metros por repetição, aspereza média, metal
PADRAO = {"liso": (1, .5, 0), "parede": (2.4, .9, 0), "concreto": (2.6, .78, 0), "carvalho": (1.2, .5, 0), "nogueira": (1.2, .42, 0), "mogno": (1.2, .3, 0), "tabua": (1.5, .42, 0), "espinha": (1.5, .36, 0), "granilite": (1.3, .24, 0),
          "porcelanato": (3.6, .16, 0), "azulejo": (1.8, .2, 0), "carpete": (.8, .96, 0), "tecido": (.35, .9, 0), "couro": (.6, .42, 0), "escovado": (.6, .34, 1), "papelao": (.8, .85, 0), "marmore": (1.8, .13, 0), "marmore_preto": (1.6, .13, 0),
          "tijolo": (.86, .86, 0), "asfalto": (2.6, .9, 0), "calcada": (2, .75, 0), "grama": (1.7, .95, 0), "terra": (2.6, .95, 0), "osb": (1.6, .8, 0), "cortica": (.8, .92, 0), "folhas": (.07, .9, 0), "tapete": (1, .96, 0), "xadrez": (3, .1, 0), "pedra": (2, .62, 0), "ramo": (1, .6, 0)}
VEIO = {"carvalho", "nogueira", "mogno", "tabua", "escovado", "osb"}
W, D, H, E = 9.6, 7.0, 2.9, 0.28                                                # sala: largura, fundo, pé-direito e espessura da parede
XI, ZI = W / 2 - E / 2, D / 2 - E / 2                                            # faces de dentro: ±4,66 e ±3,36

lin = lambda c: np.where(np.asarray(c, float) <= 0.04045, np.asarray(c, float) / 12.92, ((np.asarray(c, float) + 0.055) / 1.055) ** 2.4)
srgb = lambda c: np.where(np.asarray(c, float) <= 0.0031308, np.asarray(c, float) * 12.92, 1.055 * np.maximum(np.asarray(c, float), 1e-9) ** (1 / 2.4) - 0.055)
hexa = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
_MAT = re.compile(r"^(\w+?)(?:#([0-9a-fA-F]{6}))?(?:~([\d.]+))?(?:\*([\d.]+))?(?:!([\d.]+))?(?:@([\d.]+))?$")


class Material:
    _c: dict = {}

    def __new__(cls, txt):
        if txt in cls._c:
            return cls._c[txt]
        m = _MAT.match(txt)
        if not m or m[1] not in PADRAO:
            raise ValueError(f"material inválido: {txt}")
        s = super().__new__(cls); e, a, k = PADRAO[m[1]]; s.nome = m[1]; s.camada = CAMADAS.index(m[1]); cor = lin(hexa(m[2])) if m[2] else np.full(3, 0.8 if m[1] in NEUTRAS else 1.0)
        s.tinta = np.clip(cor / 0.8, 0, 1) if m[1] in NEUTRAS else cor                                                              # linear: multiplica a textura
        s.aspereza = float(m[3]) if m[3] else a; s.metal = float(m[4]) if m[4] else k; s.brilho = float(m[5]) if m[5] else 0.0; s.escala = float(m[6]) if m[6] else e; cls._c[txt] = s; return s


def matriz(x=0, y=0, z=0, ry=0, rx=0, rz=0, e=1):
    cy, sy, cx, sx, cz, sz = math.cos(ry), math.sin(ry), math.cos(rx), math.sin(rx), math.cos(rz), math.sin(rz)
    R = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    M = np.eye(4); M[:3, :3] = R * (np.asarray(e, float) if np.ndim(e) else e); M[:3, 3] = (x, y, z); return M


def triangular(f):
    """Polígonos (convexos) → triângulos."""
    if isinstance(f, np.ndarray) and f.shape[1] == 3:
        return f.astype(np.int64)
    r = [(q[0], q[i], q[i + 1]) for q in f for i in range(1, len(q) - 1)]; return np.array(r, np.int64).reshape(-1, 3)


def normais(v, t, ang=40):
    """Normais suaves até `ang` graus entre faces; acima disso o vértice se divide. Devolve (v, t, n, de qual vértice veio cada um)."""
    fn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); area = np.linalg.norm(fn, axis=1, keepdims=True); u = fn / np.maximum(area, 1e-12); k = t.ravel(); face = np.repeat(np.arange(len(t)), 3); o = np.argsort(k, kind="stable"); ks, fs = k[o], face[o]
    ini = np.r_[0, np.flatnonzero(np.diff(ks)) + 1]; tam = np.diff(np.r_[ini, len(ks)]); acc = np.zeros((len(ks), 3)); lim = math.cos(math.radians(ang)); g = np.repeat(np.arange(len(tam)), tam); pos = np.arange(len(ks)) - np.repeat(ini, tam)
    for d in range(int(tam.max()) if len(tam) else 0):                                                                              # cada canto soma as faces vizinhas parecidas com a dele
        ok = d < tam[g]; j = np.where(ok, ini[g] + d, 0); viz = fs[j]; ok &= (u[fs] * u[viz]).sum(1) >= lim; acc += fn[viz] * ok[:, None]
    del pos; acc /= np.maximum(np.linalg.norm(acc, axis=1, keepdims=True), 1e-12); chave = np.c_[ks, np.round(acc * 200).astype(np.int64)]; _, um, inv = np.unique(chave, axis=0, return_index=True, return_inverse=True); nt = np.empty(len(k), np.int64); nt[o] = inv.ravel(); return v[ks[um]], nt.reshape(-1, 3), acc[um], ks[um]


def _molde_caixa():
    """Caixa com chanfro: 24 vértices com a normal das faces grandes; os chanfros só ligam uns aos outros."""
    P = []; idx = {}
    for i in range(3):
        j, k = (i + 1) % 3, (i + 2) % 3
        for s in (-1, 1):
            for a in (-1, 1):
                for b in (-1, 1):
                    idx[(i, s, a, b)] = len(P); p = [0, 0, 0]; p[i], p[j], p[k] = s, a, b; P.append((i, p))
    ps = np.array([p for _, p in P], float); ax = np.array([i for i, _ in P]); v = ps * 0.9; v[np.arange(24), ax] = ps[np.arange(24), ax]; F = []; tipo = []
    acha = lambda i, sinais: idx[(i, sinais[i], sinais[(i + 1) % 3], sinais[(i + 2) % 3])]
    for i in range(3):
        j, k = (i + 1) % 3, (i + 2) % 3
        for s in (-1, 1):
            F.append([idx[(i, s, a, b)] for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); tipo.append((i, s))
        for sj in (-1, 1):                                                                                                          # arestas paralelas a i
            for sk in (-1, 1):
                q = {}; q[i], q[j], q[k] = 1, sj, sk; m = dict(q); m[i] = -1; F.append([acha(j, q), acha(j, m), acha(k, m), acha(k, q)]); tipo.append(None)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                q = (sx, sy, sz); F.append([acha(0, q), acha(1, q), acha(2, q)]); tipo.append(None)
    R = []
    for q in F:
        c = v[q].mean(0); n = np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]]); R.append(q if n @ c > 0 else q[::-1])
    return ps, ax, R, tipo


_PS, _AX, _CF, _CT = _molde_caixa()
_LADO = {"b": (1, -1), "t": (1, 1), "e": (0, -1), "d": (0, 1), "f": (2, 1), "a": (2, -1)}                                             # base, topo, esquerda, direita, frente, atrás


PASSO = 0.62                                                                                                                        # a luz das peças pequenas mora nos vértices: nenhum lado pode passar disto


def repartir(v, f, n):
    """Divide os lados compridos das faces de quatro lados, para a luz dos vértices acompanhar a peça inteira."""
    V, N, F = [*v], [*n], []; ch = lambda p, q: (*np.round(p, 5), *np.round(q, 3)); idx = {ch(p, q): i for i, (p, q) in enumerate(zip(v, n))}
    def vert(p, q):
        k = ch(p, q)
        if k not in idx:
            idx[k] = len(V); V.append(p); N.append(q)
        return idx[k]
    for q in f:
        if len(q) != 4:
            F.append(list(q)); continue
        P, Q = v[list(q)], n[list(q)]; l = [np.linalg.norm(P[(i + 1) % 4] - P[i]) for i in range(4)]; a, b = (max(1, math.ceil(max(l[i], l[i + 2]) / PASSO - 0.15)) for i in (0, 1))
        if a * b == 1:
            F.append(list(q)); continue
        W_ = lambda i, j: np.array([(1 - i) * (1 - j), i * (1 - j), i * j, (1 - i) * j]); g = [[vert(W_(i / a, j / b) @ P, W_(i / a, j / b) @ Q) for i in range(a + 1)] for j in range(b + 1)]; F += [[g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]] for j in range(b) for i in range(a)]
    N = np.array(N); return np.array(V), F, N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)


def _passos(P, *outros):
    """Mais pontos nos trechos longos de um caminho; o que varia por ponto acompanha."""
    d = np.linalg.norm(np.diff(P, axis=0), axis=1); k = np.maximum(1, np.ceil(d / PASSO - 0.15).astype(int))
    if k.max() == 1:
        return (P, *outros)
    u = np.concatenate([i + np.arange(m) / m for i, m in enumerate(k)] + [[len(k)]]); x = np.arange(len(P)); return tuple(np.stack([np.interp(u, x, c) for c in q.T], 1) if q.ndim == 2 else np.interp(u, x, q) for q in (P, *outros))


def curva(pts, n=24, fecha=False):
    """Catmull-Rom pelos pontos, com passo uniforme."""
    from scipy.interpolate import CubicSpline
    p = np.asarray(pts, float); p = np.vstack([p, p[:1]]) if fecha else p; d = np.r_[0, np.cumsum(np.maximum(np.linalg.norm(np.diff(p, axis=0), axis=1), 1e-6) ** 0.5)]; q = CubicSpline(d, p, bc_type="periodic" if fecha else "natural")(np.linspace(0, d[-1], n * 6)); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; u = np.linspace(0, s[-1], n + 1 if fecha else n)
    r = np.stack([np.interp(u, s, q[:, i]) for i in range(p.shape[1])], 1); return r[:-1] if fecha else r


def cantos(pts, r, n=4):
    """Arredonda as quinas de um caminho reto."""
    p = np.asarray(pts, float); out = [p[0]]
    for i in range(1, len(p) - 1):
        a, b = p[i - 1] - p[i], p[i + 1] - p[i]; la, lb = np.linalg.norm(a), np.linalg.norm(b); k = min(r, la * 0.48, lb * 0.48); A, B = p[i] + a / la * k, p[i] + b / lb * k
        out += [(1 - t) ** 2 * A + 2 * t * (1 - t) * p[i] + t * t * B for t in np.linspace(0, 1, n + 1)]
    return np.array(out + [p[-1]])


class Sala:
    def __init__(s, nome):
        s.nome, s.p, s.M, s.no, s.artes, s.luzes, s.cont = nome, [], np.eye(4), "fixo", {}, [], 0; s.g = np.random.default_rng(zlib.crc32(nome.encode())); s.info = {"pontos": {}, "pessoas": None, "figurantes": None, "gestor": None}; s.ceu = 1.0

    # ── lugar e nó ──
    @contextmanager
    def em(s, x=0, y=0, z=0, ry=0, rx=0, rz=0, e=1, no=None):
        M, n = s.M, s.no; s.M = M @ matriz(x, y, z, ry, rx, rz, e); s.no = no or n
        try:
            yield s
        finally:
            s.M, s.no = M, n

    def parede(s, lado, x=0, y=0, z=0):
        """Dentro do bloco: x para a direita de quem olha a parede por dentro, y para cima, z saindo dela. As peças descem junto com a parede."""
        cx, cz, r = {"N": (0, -ZI, 0), "S": (0, ZI, math.pi), "W": (-XI, 0, math.pi / 2), "E": (XI, 0, -math.pi / 2)}[lado]; M = matriz(cx, 0, cz, r) @ matriz(x, y, z)
        return s._fixo(M, lado)

    @contextmanager
    def _fixo(s, M, no):
        a, b = s.M, s.no; s.M, s.no = M, no
        try:
            yield s
        finally:
            s.M, s.no = a, b

    # ── peças ──
    def peca(s, mat, v, f, n=None, uv=None, cor=None, asp=None, met=None, mapa=False, ang=40, veio=None, desloca=True, camada=None):
        """`mapa`: superfície grande, recebe a luz num mapa; as outras guardam a luz nos vértices."""
        m = Material(mat) if isinstance(mat, str) else mat; v = np.asarray(v, float); t = triangular(f); s.cont += 1
        if n is None:
            v, t, n, de = normais(v, t, ang); uv = None if uv is None else np.asarray(uv, float)[de]; cor, asp, met = (None if q is None else np.asarray(q)[de] for q in (cor, asp, met))
        else:
            n = np.asarray(n, float)
        if uv is None:
            tam = np.ptp(v, 0) if len(v) else np.zeros(3); eixo = np.abs(n).argmax(1); vv = (int(tam.argmax()) if m.nome in VEIO else None) if veio is None else veio; uv = np.empty((len(v), 2))
            for i, (a, b) in enumerate(((2, 1), (0, 2), (0, 1))):                                                                   # normal em x, y, z → (u, v)
                q = eixo == i
                if vv is not None and vv != i and vv == b:
                    a, b = b, a
                uv[q] = v[q][:, (a, b)]
            uv = uv / m.escala
            if desloca:
                h = zlib.crc32(f"{s.nome}{s.cont}".encode()); uv = uv + ((h & 1023) / 1024, (h >> 10 & 1023) / 1024)
        M = s.M; v = v @ M[:3, :3].T + M[:3, 3]; n = n @ np.linalg.inv(M[:3, :3]); n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        if np.linalg.det(M[:3, :3]) < 0:
            t = t[:, ::-1]
        k = len(v); cl = np.broadcast_to(m.tinta, (k, 3)) if cor is None else np.asarray(cor, float) * m.tinta
        s.p.append(dict(no=s.no, v=v, t=t, n=n, uv=np.asarray(uv, float), cor=np.clip(cl, 0, 1), asp=np.full(k, m.aspereza) if asp is None else np.asarray(asp, float), met=np.full(k, m.metal) if met is None else np.asarray(met, float),
                        cam=m.camada if camada is None else camada, bri=m.brilho, mapa=bool(mapa))); return s

    def caixa(s, mat, c, t, r=0.008, sem="", mapa=None, veio=None, desloca=True):
        """`c`: centro da base; `t`: largura, altura, fundo; `sem`: faces a omitir (b base, t topo, e/d lados, f frente, a atrás)."""
        a = np.asarray(t, float) / 2; r = min(r, 0.45 * float(min(t))); v = _PS * (a - r); q = np.arange(24); v[q, _AX] = _PS[q, _AX] * a[_AX]; n = np.zeros((24, 3)); n[q, _AX] = _PS[q, _AX]; fora = {_LADO[x] for x in sem}
        f = [x for x, k in zip(_CF, _CT) if k not in fora]; v = v + (c[0], c[1] + a[1], c[2])
        if mapa is None:
            d = sorted(t); mapa = d[1] * d[2] > 0.3
        if not mapa and max(t) > PASSO * 1.15:
            v, f, n = repartir(v, f, n)
        return s.peca(mat, v, f, n, mapa=mapa, veio=veio, desloca=desloca)

    def quad(s, mat, a, b, c, d, mapa=False, uv=None, desloca=True):
        v = np.array([a, b, c, d], float); n = np.cross(v[1] - v[0], v[2] - v[0]); n = np.repeat(n[None] / np.linalg.norm(n), 4, 0); f = [[0, 1, 2, 3]]
        if not mapa and uv is None:
            v, f, n = repartir(v, f, n)
        return s.peca(mat, v, f, n, uv=uv, mapa=mapa, desloca=desloca)

    def torno(s, mat, c, perfil, seg=20, eixo="y", raio=None, ang=35, cor=None, arco=TAU, mapa=False):
        """Sólido de revolução; perfil de (raio, altura), de baixo para cima. `raio(ângulo, altura)` faz gomos e caneluras."""
        p, = _passos(np.asarray(perfil, float)); fecha = arco >= TAU - 1e-6; a = np.linspace(0, arco, seg, endpoint=not fecha); m = len(a); vs = []
        for r, h in p:
            k = r * (raio(a, h) if raio else np.ones(m)); vs.append(np.stack([k * np.cos(a), np.full(m, h), -k * np.sin(a)], 1))
        f = [[i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k] for i in range(len(p) - 1) for k in range(m if fecha else m - 1)]
        v = np.concatenate(vs); t = triangular(f); ar = np.linalg.norm(np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]), axis=1); t = t[ar > 1e-10]
        if eixo != "y":
            v = v[:, (1, 0, 2)] * (1, -1, 1) if eixo == "x" else v[:, (0, 2, 1)] * (1, -1, 1)
        v, t = _soldar(v, t); return s.peca(mat, v + np.asarray(c, float), t, ang=ang, cor=None if cor is None else cor, mapa=mapa)

    def cil(s, mat, c, r, h, r2=None, seg=20, eixo="y", bisel=0.004, oco=False):
        """Cilindro (ou tronco de cone) com as bordas quebradas; `c` é o centro da base."""
        r2 = r if r2 is None else r2; b = min(bisel, h * 0.4, r * 0.4, max(r2, 1e-6) * 0.4); p = [(r - b, 0), (r, b), (r2, h - b), (r2 - b, h)]
        return s.torno(mat, c, p if oco else [(0, 0), *p, (0, h)], seg, eixo)

    def esfera(s, mat, c, r, seg=16, achata=1.0, de=-90, ate=90, raio=None):
        t = np.radians(np.linspace(de, ate, max(4, int(seg * (ate - de) / 360)) + 1)); return s.torno(mat, c, [(max(r * math.cos(k), 0), r * achata * math.sin(k)) for k in t], seg, raio=raio, ang=70)

    def tubo(s, mat, pts, r, seg=8, canto=0.0, n=4, fecha=False, tampa=True, perfil=None):
        """Tubo por um caminho; `r` pode variar por ponto; `perfil`: contorno 2D no lugar do círculo."""
        P = np.asarray(pts, float); P = cantos(P, canto, n) if canto and not fecha else P
        if not fecha:
            P, r = _passos(P, np.broadcast_to(np.asarray(r, float), (len(P),)))
        N = len(P); T = np.roll(P, -1, 0) - np.roll(P, 1, 0)
        if not fecha:
            T[0], T[-1] = P[1] - P[0], P[-1] - P[-2]
        T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); u = np.cross(T[0], (0, 1, 0) if abs(T[0][1]) < 0.9 else (1, 0, 0)); u /= np.linalg.norm(u); U = [u]
        for i in range(1, N):                                                                                                        # quadro que acompanha o caminho sem torcer
            u = U[-1] - T[i] * (U[-1] @ T[i]); U.append(u / max(np.linalg.norm(u), 1e-9))
        U = np.array(U); B = np.cross(T, U); a = np.arange(seg) / seg * TAU; pf = np.stack([np.cos(a), np.sin(a)], 1) if perfil is None else np.asarray(perfil, float); m = len(pf); k = np.broadcast_to(np.asarray(r, float), (N,))
        v = (P[:, None] + k[:, None, None] * (pf[None, :, :1] * U[:, None] + pf[None, :, 1:] * B[:, None])).reshape(-1, 3); f = [[i * m + j, i * m + (j + 1) % m, ((i + 1) % N) * m + (j + 1) % m, ((i + 1) % N) * m + j] for i in range(N if fecha else N - 1) for j in range(m)]
        f = [q[::-1] for q in f] if _dentro(v, f, P) else f
        if tampa and not fecha:
            a0, a1 = list(range(m)), [(N - 1) * m + j for j in range(m)]; f += [_para(v, a0, -T[0]), _para(v, a1, T[-1])]
        return s.peca(mat, v, f, ang=50 if perfil is None else 35)

    def prisma(s, mat, pts, h, y=0.0, r=0.008, mapa=None, plano="xz", sem=""):
        """Polígono (convexo ou estrelado em torno do centro) com espessura e bordas quebradas. `plano`: xz (h para cima) ou xy (h para a frente)."""
        p = np.asarray(pts, float); area = 0.5 * float(np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])); p = p if area > 0 else p[::-1]; m = len(p); ant, prox = np.roll(p, 1, 0), np.roll(p, -1, 0)
        nn = lambda a, b: np.stack([(b - a)[:, 1], -(b - a)[:, 0]], 1) / np.maximum(np.linalg.norm(b - a, axis=1, keepdims=True), 1e-9); n1, n2 = nn(ant, p), nn(p, prox); bi = n1 + n2; bi /= np.maximum((bi * n1).sum(1, keepdims=True), 0.3); dentro = p - bi * r
        C = dentro.mean(0); an = [(dentro, 0), (p, r), (p, h - r), (dentro, h)]; v = np.concatenate([np.c_[q, np.full(m, k)] for q, k in an] + [[[*C, 0]], [[*C, h]]]); f = [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(3) for j in range(m)]
        f = triangular(f); tb = np.array([[4 * m, (j + 1) % m, j] for j in range(m)]); tt = np.array([[4 * m + 1, 3 * m + j, 3 * m + (j + 1) % m] for j in range(m)]); f = np.concatenate([f] + ([] if "b" in sem else [tb]) + ([] if "t" in sem else [tt]))
        if plano == "xz":                                                                                                            # (x, z) no papel, altura em y
            v = np.stack([v[:, 0], v[:, 2] + y, v[:, 1]], 1); f = f[:, ::-1]
        else:
            v = v + (0, 0, y)
        if mapa is None:
            mapa = abs(area) > 0.5
        return s.peca(mat, v, f, mapa=mapa, ang=46)

    def almofada(s, mat, c, t, e=(0.35, 0.7), nu=20, nv=10, mapa=None):
        """Estofado de cantos arredondados (superelipsoide); `c` é o centro da base. Colchão e manta recebem a luz num mapa: o meio deles fica debaixo do travesseiro, e nos vértices isso virava mancha."""
        a = np.arange(nu) / nu * TAU + math.pi / nu; b = np.linspace(-math.pi / 2, math.pi / 2, nv + 1); q = lambda x, k: np.sign(x) * np.abs(x) ** k; hx, hy, hz = np.asarray(t, float) / 2
        v = np.concatenate([np.stack([hx * q(np.cos(w), e[1]) * q(np.cos(a), e[0]), np.full(nu, hy * q(np.sin(w), e[1])), -hz * q(np.cos(w), e[1]) * q(np.sin(a), e[0])], 1) for w in b]); f = triangular([[j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i] for j in range(nv) for i in range(nu)])
        v, f = _soldar(v, f); return s.peca(mat, v + (c[0], c[1] + hy, c[2]), f, ang=75, mapa=t[0] * t[2] > 0.3 if mapa is None else mapa)

    def grade(s, mat, P, dupla=False, mapa=False, uv=None, ang=60):
        """Superfície a partir de uma matriz de pontos (linhas × colunas × 3)."""
        P = np.asarray(P, float); l, c = P.shape[:2]; f = [[i * c + j, i * c + j + 1, (i + 1) * c + j + 1, (i + 1) * c + j] for i in range(l - 1) for j in range(c - 1)]; v = P.reshape(-1, 3); s.peca(mat, v, f, ang=ang, mapa=mapa, uv=None if uv is None else np.asarray(uv, float).reshape(-1, 2))
        if dupla:
            s.peca(mat, v, [q[::-1] for q in f], ang=ang, uv=None if uv is None else np.asarray(uv, float).reshape(-1, 2))
        return s

    def cortina(s, mat, x0, x1, y0, y1, ondas=9, prof=0.05, franze=1.0):
        """Tecido pendurado no plano xy, com pregas; `franze` < 1 junta a barra."""
        u = np.linspace(0, 1, ondas * 6 + 1); L = [];
        for k in np.linspace(0, 1, 5):
            g = franze + (1 - franze) * (1 - k); xm = (x0 + x1) / 2; x = xm + (x0 + (x1 - x0) * u - xm) * g; L.append(np.stack([x, np.full(len(u), y1 + (y0 - y1) * k), prof * np.sin(u * ondas * TAU + 0.7 * np.sin(k * 2.2) * np.sin(u * 7)) * (0.55 + 0.45 * k)], 1))
        return s.grade(mat, L[::-1], dupla=True, ang=80)

    def arte(s, chave, w, h, html=None, brilho=0.0, asp=0.55, ppm=None, dupla=False):
        """Quadro com desenho próprio (folha de gráficos da sala), de frente para +z, centrado na origem local."""
        if html is not None:
            s.artes[chave] = dict(w=w, h=h, html=html, ppm=ppm or 300)
        v = [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)]; M = Material(f"liso~{asp:.2f}!{brilho:.3f}"); s.quad(M, *v, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], mapa=brilho == 0 and w * h > 0.3); s.p[-1].update(cam=255, arte=chave, cor=np.ones((4, 3)))
        if dupla:
            with s.em(ry=math.pi):
                s.arte(chave, w, h, brilho=brilho, asp=asp)
        return s

    def modelo(s, nome, x=0, y=0, z=0, ry=0, e=1.0, cor=None, rx=0, rz=0, sem=None):
        """Modelo CC0 já convertido por modelos.py (origem no centro da base). `sem`: caixa (x0, y0, z0, x1, y1, z1), na medida do modelo; as faces inteiras dentro dela saem."""
        q = np.load(MODELOS / f"{nome}.npz"); c = q["cor"] if cor is None else np.clip(q["cor"] * lin(hexa(cor.lstrip("#"))), 0, 1); v, t = q["v"], q["t"]
        if sem is not None:
            t = t[~((v >= sem[:3]) & (v <= sem[3:])).all(1)[t].all(1)]; fica = np.unique(t); troca = np.full(len(v), -1); troca[fica] = np.arange(len(fica)); t = troca[t]
        else:
            fica = slice(None)
        with s.em(x, y, z, ry, rx, rz, e):
            s.peca(Material("liso#ffffff"), v[fica], t, q["n"][fica], cor=np.clip(c[fica] / 0.8, 0, 1), asp=q["asp"][fica], met=q["met"][fica], uv=v[fica][:, :2])
        return s

    def luz(s, tipo, x, y, z, forca, cor="fff1dc", tam=(0.3, 0.3), alvo=None):
        """Luz que só existe no cálculo do Cycles (tipo: ponto, area, foco)."""
        p = s.M @ np.array([x, y, z, 1.0]); a = None if alvo is None else (s.M @ np.array([*alvo, 1.0]))[:3].tolist(); s.luzes.append(dict(tipo=tipo, p=p[:3].tolist(), forca=forca, cor=lin(hexa(cor)).tolist(), tam=tam, alvo=a)); return s


MODELOS = Path(os.environ.get("MEUS10_MODELOS", AQUI / "saida" / "modelos"))                 # saída de modelos.py (não vai para o repositório)


def _soldar(v, t):
    """Une vértices no mesmo lugar (emenda do torno, polos) e tira triângulos sem área."""
    _, um, inv = np.unique(np.round(v, 6), axis=0, return_index=True, return_inverse=True); t = inv.ravel()[t]; ok = (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2]); return v[um], t[ok]


def _dentro(v, f, P):
    q = np.array([x[:3] for x in f[:: max(1, len(f) // 40)]]); c = v[q].mean(1); n = np.cross(v[q[:, 1]] - v[q[:, 0]], v[q[:, 2]] - v[q[:, 0]]); d = np.linalg.norm(c[:, None] - P[None], axis=2).argmin(1); return float(((c - P[d]) * n).sum()) < 0


def _para(v, q, rumo):
    n = np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]]); return q if n @ rumo > 0 else q[::-1]
