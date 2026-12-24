"""Adereços e peças modeladas por código: faixa, medalha, colar, crachá, cachos, armadura e capa.

Tudo é assentado sobre o corpo já deformado (raios ou recortes da própria malha do corpo), então acompanha qualquer personagem.
Unidades da MakeHuman: decímetros, Y para cima, frente +Z.
"""
import math

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.sparse import csr_matrix, vstack

import humano as H
import pintura as T

PALETA = ["#0f7a3d", "#f4c81e", "#0b5c2d", "#1b1b22", "#e9e4d8", "#7a1f2a", "#2b2350", "#c9a227",                # 0–7 (bandeira, faixa, crachá)
          "#f5f3ee", "#2f6fb5", "#e8701a", "#c5262e", "#1c9c8c", "#6b4226", "#8fd0ff", "#d94a8c",                # 8 branco, 9 azul, 10 laranja, 11 vermelho, 12 verde-água, 13 marrom, 14 tela, 15 rosa
          "#efe6da", "#3a3d46", "#5b3a7a", "#16784c", "#f2b705", "#c9a066", "#8a5a2b", "#0d0c10", "#4b6d5c"]     # 16 pérola, 17 grafite, 18 roxo, 19 verde, 20 amarelo, 21 pardo, 22 couro, 23 preto, 24 musgo


class Extras:
    """Adereços reunidos numa malha por material ('ouro', 'paleta' de cores chapadas, 'metal', 'capa'…)."""

    def __init__(self, ossos):
        self.OS, self.d = ossos, {}

    def por(self, mat, v, f, pesos, cor=0, uv=None):
        V, F, U, P = self.d.setdefault(mat, [[], [], [], []]); k = sum(len(x) for x in V); V.append(np.asarray(v, float)); F += [[i + k for i in q] for q in f]
        U.append(np.tile([(cor + 0.5) / len(PALETA), 0.5], (len(v), 1)) if uv is None else uv); P.append(pesos)

    def rigido(self, osso, n):
        w = np.zeros((n, len(self.OS))); w[:, self.OS.index(osso)] = 1; return w

    def malhas(self, N, mats, B):
        r = []
        for k, (V, F, U, P) in self.d.items():
            if V:
                r.append(H.malha(f"{k.capitalize()}_{N}", B(np.concatenate(V)), F, np.concatenate(U), F, [mats[k]], pesos=np.concatenate(P), ossos=self.OS))
        return r


def eixo_para(n):
    n = np.asarray(n, float) / np.linalg.norm(n); a = np.array([0, 1.0, 0]) if abs(n[1]) < 0.9 else np.array([1.0, 0, 0]); u = np.cross(a, n); u /= np.linalg.norm(u); return u, np.cross(n, u), n


def torno(perfil, c, n, seg=28, onda=None):
    """Sólido de revolução: perfil [(raio, altura)…] em volta do eixo n; `onda` deixa a borda recortada."""
    u, w, n = eixo_para(n); a = np.arange(seg) / seg * 2 * math.pi; vs = []
    for r, h in perfil:
        rr = r * (1 + (onda[0] * np.cos(a * onda[1]) if onda and r > onda[2] else 0)); vs.append(c + (rr * np.cos(a))[:, None] * u + (rr * np.sin(a))[:, None] * w + h * n)
    f = [[i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k] for i in range(len(perfil) - 1) for k in range(seg)]; return np.concatenate(vs), f


def aro(c, n, R, r, seg=24, m=10):
    a = np.arange(m + 1) / m * 2 * math.pi; return torno([(R + r * math.cos(t), r * math.sin(t)) for t in a], c, n, seg)


def texto(t, c, u, w, n, tam, prof):
    """Texto em relevo (fonte embutida do Blender) no plano (u, w)."""
    import bpy
    cv = bpy.data.curves.new("txt", "FONT"); cv.body = t; cv.size = tam; cv.extrude = prof; cv.align_x = "CENTER"; cv.align_y = "CENTER"; cv.resolution_u = 2; cv.offset = tam * 0.025
    o = bpy.data.objects.new("txt", cv); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    v = np.array([p.co[:] for p in me.vertices]); f = [list(p.vertices) for p in me.polygons]; bpy.data.objects.remove(o, do_unlink=True); return c + v[:, :1] * u + v[:, 1:2] * w + v[:, 2:] * n, f


def faixa(ex, vr, fr, wr, p, C, k0=1.0, medalha=True, cores=(0, 1)):
    """Faixa do ombro direito ao quadril esquerdo, assentada sobre o paletó, com a medalha dos 10% (ou só o brasão liso)."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from scipy.ndimage import gaussian_filter1d, maximum_filter1d
    braco = sum(wr[:, C.ossos.index(o)] for o in C.ossos if o[:-2] in ("upperarm", "lowerarm", "hand") or "0" in o and "spine" not in o and "neck" not in o); perna = sum(wr[:, C.ossos.index(o)] for o in ("calf_l", "calf_r", "foot_l", "foot_r"))
    ok = (braco < 0.55) & (perna < 0.3); fs = [f for f in fr if ok[f].all()]; bvh = BVHTree.FromPolygons([Vector(q) for q in vr], fs)
    J = lambda n: p[C.grupo[n]].mean(0)
    om, pe = J("joint-r-shoulder"), J("joint-pelvis"); esp = J("joint-spine-2") if "joint-spine-2" in C.grupo else (om + pe) / 2
    S = np.array([om[0] * 0.68, om[1] + 0.55 * k0, 0]); Q = np.array([-om[0] * 0.95, pe[1] + 0.72 * k0, 0]); d = (Q - S) / np.linalg.norm(Q - S); z = np.array([0, 0, 1.0]); nn = np.cross(d, z); O = (S + Q) / 2; O[2] = esp[2]
    n = 120; larg = 0.56 * k0; col = np.array([-0.5, -0.47, -0.40, -0.285, -0.17, 0, 0.17, 0.285, 0.40, 0.47, 0.5]) * larg; th = np.arange(n) / n * 2 * math.pi
    # o paletó é medido três vezes mais fino que a faixa: cada ponto dela passa por cima de tudo o que existe até os vizinhos (gola, ombro e pregas não furam o pano)
    nf, fino = n * 3, np.linspace(-0.62, 0.62, 41) * larg; M = np.full((len(fino), nf), np.nan)
    for i, k in enumerate(fino):
        for j in range(nf):
            t = j / nf * 2 * math.pi; di = math.cos(t) * d + math.sin(t) * z; h = bvh.ray_cast(Vector(O + k * nn + di * 12), Vector(-di)); M[i, j] = 12 - h[3] if h[0] else np.nan
    M = np.where(np.isnan(M), np.nanmedian(M), M); teto = maximum_filter1d(M, 7, axis=1, mode="wrap"); teto = np.stack([teto[np.abs(fino - k) <= 0.105 * larg].max(0) for k in col])
    R = gaussian_filter1d(gaussian_filter1d(maximum_filter1d(teto, 11, axis=1, mode="wrap"), 5.0, axis=1, mode="wrap"), 0.8, axis=0, mode="nearest"); R = np.maximum(R, teto)[:, ::3]
    alt = np.array([-0.02, 0.045, 0.055, 0.06, 0.06, 0.06, 0.06, 0.06, 0.055, 0.045, -0.02]) * k0; V = np.array([[O + k * nn + (math.cos(t) * d + math.sin(t) * z) * (R[i, j] + alt[i]) for j, t in enumerate(th)] for i, k in enumerate(col)])
    from scipy.spatial import cKDTree
    ids = np.nonzero(ok)[0]; ds, vi = cKDTree(vr[ids]).query(V.reshape(-1, 3), k=6); pw = 1 / (ds + 0.05); W = (wr[ids][vi] * pw[..., None]).sum(1) / pw.sum(1)[:, None]
    for a in range(len(col) - 1):                                        # verde com miolo amarelo e friso dourado
        ma, cor = ("ouro", 0) if a in (0, 1, 8, 9) else ("paleta", cores[1] if a in (4, 5) else cores[0]); vs = np.concatenate([V[a], V[a + 1]]); w2 = np.concatenate([W[a * n:(a + 1) * n], W[(a + 1) * n:(a + 2) * n]])
        ex.por(ma, vs, [[k, (k + 1) % n, n + (k + 1) % n, n + k] for k in range(n)], w2, cor)
    # medalha na frente, abaixo do peito
    fr_ = [j for j, t in enumerate(th) if math.sin(t) > 0.2]; j = min(fr_, key=lambda j: abs(V[5, j, 0] - (-om[0]) * 0.42)); c = V[5, j]; c0 = c; tj = V[6, j] - V[4, j]; tl = V[5, (j + 1) % n] - V[5, j - 1]; nm = np.cross(tl, tj); nm /= np.linalg.norm(nm); nm = nm if nm[2] > 0 else -nm
    u = np.array([1.0, 0, 0]); u = u - (u @ nm) * nm; u /= np.linalg.norm(u); w = np.cross(nm, u); c = c0 + nm * 0.07 * k0; wm = lambda q: np.tile(W[5 * n + j], (q, 1)); r = 0.46 * k0
    v, f = torno([(r * 1.05, -0.03), (r * 1.18, 0.05), (r * 1.06, 0.09), (r * 0.94, 0.075), (r * 0.90, 0.10), (r * 0.84, 0.10), (r * 0.82, 0.07)], c, nm, 48, (0.045, 12, r * 1.0)); ex.por("ouro", v, f, wm(len(v)))
    v, f = torno([(r * 0.83, 0.07), (0.001, 0.075)], c, nm, 48); ex.por("paleta", v, f, wm(len(v)), 2)                 # esmalte verde
    if not medalha:
        v, f = torno([(r * 0.50, 0.075), (r * 0.46, 0.12), (0.001, 0.13)], c, nm, 5); ex.por("ouro", v, f, wm(len(v))); return
    v, f = texto("10%", c + nm * 0.09, u, w, nm, r * 0.98, 0.05); ex.por("ouro", v, f, wm(len(v)))


def adereco_pescoco(ex, vr, fr, wr, p, C, cfg):
    """Colar de contas e crachá com cordão, assentados sobre a blusa."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from scipy.spatial import cKDTree
    corpo_f = [f for f in C.f[:20000] if max(f) < 13380]; bv = BVHTree.FromPolygons([Vector(q) for q in vr], fr); bc = BVHTree.FromPolygons([Vector(q) for q in p[:13380]], corpo_f)
    J = lambda n: p[C.grupo[n]].mean(0)
    pes, sp = J("joint-neck"), J("joint-spine-1") if "joint-spine-1" in C.grupo else J("joint-spine-2"); ar = cKDTree(vr); k = np.ptp(p[:13380, 1]) / 14.6

    def assenta(x, y, folga):
        zs = [h[0][2] for b in (bv, bc) for h in [b.ray_cast(Vector((x, y, 12)), Vector((0, 0, -1)))] if h[0]]; return np.array([x, y, max(zs) + folga]) if zs else None

    def curva(larg, desce, folga, n):
        """U pendurado: dos lados do pescoço até o meio do peito, sempre por cima da roupa."""
        t = np.linspace(-1, 1, n); r = [assenta(larg * k * a * (1 - 0.25 * (1 - abs(a))), pes[1] - 0.10 * k - desce * k * (1 - abs(a) ** 2.2), folga * k) for a in t]; return np.array([q for q in r if q is not None])
    pesos = lambda v: wr[ar.query(v.mean(0))[1]][None].repeat(len(v), 0)
    if cfg.get("colar"):
        pts = curva(0.62, 0.95, 0.06, 90); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]); L = d[-1]; m = int(L / (0.15 * k))
        for i in range(m + 1):
            c = np.array([np.interp(i / m * L, d, pts[:, a]) for a in range(3)]); r = 0.070 * k * (1 + 0.35 * math.exp(-((i / m - 0.5) / 0.16) ** 2)); a = np.linspace(0, math.pi, 7)
            v, f = torno([(max(r * math.sin(x), 1e-4), -r * math.cos(x)) for x in a], c, np.array([0, 0.2, 1.0]), 10); ex.por("ouro" if cfg["colar"] == "ouro" or (cfg["colar"] is True and i % 4 == 0) else "paleta", v, f, pesos(v), 16 if cfg["colar"] == "perola" else 4 if i % 4 != 2 else 5)
    if cfg.get("cracha"):
        pts = curva(0.50, 2.25, 0.035, 60); la = 0.045 * k
        for a, b in zip(pts[:-1], pts[1:]):                                # cordão: fita estreita
            t = (b - a) / max(np.linalg.norm(b - a), 1e-6); n = np.cross(t, [0, 0, 1.0]); n /= max(np.linalg.norm(n), 1e-6); v = np.array([a - n * la, a + n * la, b + n * la, b - n * la]); ex.por("paleta", v, [[0, 1, 2, 3], [3, 2, 1, 0]], pesos(v), cfg.get("cracha_cor", 0))
        c = pts[np.argmin(pts[:, 1])]; c = c + np.array([0, -0.42 * k, 0]); q = assenta(c[0], c[1], 0.08 * k); q2 = assenta(c[0], c[1] - 0.35 * k, 0.08 * k); q = c if q is None else q; q2 = q if q2 is None else q2
        c = (q + q2) / 2; c[2] = max(q[2], q2[2]); u = np.array([1.0, 0, 0]); n = np.array([0, 0.12, 1.0]); n /= np.linalg.norm(n); w = np.cross(n, u); lx, ly, e = 0.40 * k, 0.52 * k, 0.03 * k

        def caixa(cx, cy, hx, hy, z0, z1, cor, mat="paleta"):
            o = c + cx * u + cy * w; v = np.array([o + sx * hx * u + sy * hy * w + z * n for z in (z0, z1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); ex.por(mat, v, [[4, 5, 6, 7], [3, 2, 1, 0], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], pesos(v), cor)
        caixa(0, 0, lx, ly, 0, e, 4); caixa(0, ly * 0.72, lx, ly * 0.28, e, e * 1.3, cfg.get("cracha_cor", 0)); caixa(0, ly * 0.10, lx * 0.42, ly * 0.30, e, e * 1.3, 5)
        for i, pal in enumerate(cfg["cracha"].split(" DE ")):
            v, f = texto(("DE " if i else "") + pal, c - w * (ly * (0.42 + 0.27 * i)) + n * e, u, w, n, lx * 0.36, e * 0.25); ex.por("paleta", v, f, pesos(v), 3)


# ───────────────────────── recortes da malha do corpo ─────────────────────────
def normais(v, faces):
    n = np.zeros_like(v)
    for k in {len(f) for f in faces}:
        F = np.array([f for f in faces if len(f) == k]); c = np.zeros((len(F), 3))
        for i in range(k):
            c += np.cross(v[F[:, i]], v[F[:, (i + 1) % k]])
        for i in range(k):
            np.add.at(n, F[:, i], c)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)


class Retalho:
    """Pedaço da malha do corpo cortado por funções implícitas; cada vértice é uma mistura dos vértices da base."""

    def __init__(self, n, faces):
        us = np.unique(np.concatenate([np.asarray(f) for f in faces])); mapa = -np.ones(n, int); mapa[us] = np.arange(len(us))
        self.f = [[int(mapa[i]) for i in f] for f in faces]; self.M = csr_matrix((np.ones(len(us)), (np.arange(len(us)), us)), shape=(len(us), n))

    def em(self, q):
        return self.M @ q

    def limpar(self):
        us = np.unique(np.concatenate([np.asarray(f) for f in self.f])); mapa = -np.ones(self.M.shape[0], int); mapa[us] = np.arange(len(us)); self.f = [[int(mapa[i]) for i in f] for f in self.f]; self.M = self.M[us]; return self

    def cortar(self, g):
        """Mantém g >= 0; as arestas cruzadas ganham vértices novos, então a borda sai lisa, sem degraus."""
        g = np.asarray(g, float); n = len(g); novos, A, B, T, out = {}, [], [], [], []
        for f in self.f:
            r = []
            for i, a in enumerate(f):
                b = f[(i + 1) % len(f)]
                if g[a] >= 0:
                    r.append(a)
                if (g[a] >= 0) != (g[b] >= 0):
                    k = (min(a, b), max(a, b))
                    if k not in novos:
                        novos[k] = n + len(A); A.append(k[0]); B.append(k[1]); T.append(g[k[0]] / (g[k[0]] - g[k[1]]))
                    r.append(novos[k])
            if len(r) >= 3:
                out.append(r)
        if A:
            t = np.array(T); d = lambda x: csr_matrix((x, (np.arange(len(x)), np.arange(len(x)))), shape=(len(x), len(x))); self.M = vstack([self.M, d(1 - t) @ self.M[A] + d(t) @ self.M[B]]).tocsr()
        self.f = out; return self.limpar()

    def dividir(self):
        n = self.M.shape[0]; linhas, meio, out = [], {}, []

        def m(a, b):
            k = (min(a, b), max(a, b))
            if k not in meio:
                meio[k] = n + len(linhas); linhas.append(k)
            return meio[k]
        for f in self.f:
            c = n + len(linhas); linhas.append(tuple(f)); ms = [m(f[i], f[(i + 1) % len(f)]) for i in range(len(f))]; out += [[f[i], ms[i], c, ms[i - 1]] for i in range(len(f))]
        i = np.concatenate([[k] * len(q) for k, q in enumerate(linhas)]); j = np.concatenate(linhas); x = np.concatenate([[1 / len(q)] * len(q) for q in linhas])
        self.M = vstack([self.M, csr_matrix((x, (i, j)), shape=(len(linhas), n)) @ self.M]).tocsr(); self.f = out; return self

    def bordas(self):
        """Laços de borda, em ordem."""
        ar = {}
        for f in self.f:
            for i in range(len(f)):
                ar[(f[i], f[(i + 1) % len(f)])] = 1
        prox = {a: b for a, b in ar if (b, a) not in ar}; r = []
        while prox:
            a = next(iter(prox)); l = []
            while a in prox:
                l.append(a); a = prox.pop(a)
            if len(l) > 5:
                r.append(l)
        return r


def tubo(pts, raio, m=8, fechado=True):
    """Friso redondo ao longo de uma linha."""
    pts = np.asarray(pts, float); n = len(pts); t = np.roll(pts, -1, 0) - np.roll(pts, 1, 0)
    if not fechado:
        t[0], t[-1] = pts[1] - pts[0], pts[-1] - pts[-2]
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9); u = np.cross(t[0], [0.31, 0.83, 0.46]); u /= np.linalg.norm(u); vs = []; a = np.arange(m) / m * 2 * math.pi; r = np.broadcast_to(raio, (n,))
    for i in range(n):
        u = u - (u @ t[i]) * t[i]; u /= max(np.linalg.norm(u), 1e-9); w = np.cross(t[i], u); vs.append(pts[i] + r[i] * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w))
    f = [[i * m + k, i * m + (k + 1) % m, ((i + 1) % n) * m + (k + 1) % m, ((i + 1) % n) * m + k] for i in range(n if fechado else n - 1) for k in range(m)]; return np.concatenate(vs), f


def reamostrar(pts, passo):
    q = np.concatenate([pts, pts[:1]]); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); n = max(8, int(d[-1] / passo)); s = np.arange(n) / n * d[-1]
    return np.stack([np.interp(s, d, q[:, k]) for k in range(3)], 1), np.clip(np.searchsorted(d, s, side="right") - 1, 0, len(pts) - 1)


def placa(ex, ret, p, W, folga, friso=0.0, mat="metal", voltas=10, incha=0.0, lacos=None, pesos=None, fino=False):
    """Chapa sobre o corpo: superfície alisada, borda virada para dentro e friso dourado na beirada."""
    if fino:
        ret.dividir()
    x = ret.em(p); L = ret.bordas(); livre = np.ones(len(x))
    for l in L:
        x[l] = gaussian_filter1d(x[l], 2.0 if fino else 1.2, axis=0, mode="wrap"); livre[l] = 0
    x = H.alisar(x, ret.f, livre, voltas); n = normais(x, ret.f)
    for _ in range(3):
        n = H.alisar(n, ret.f, np.ones(len(x)), 2); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    w = ret.em(W) if pesos is None else np.repeat(np.asarray(pesos)[None], len(x), 0); w = H.alisar(w, ret.f, np.ones(len(x)), 6); w = w / np.maximum(w.sum(1, keepdims=True), 1e-9)
    d = livre.copy()
    if incha:                                                              # leve abaulado: mais alto no miolo da chapa
        d = H.alisar(d[:, None], ret.f, livre, 14)[:, 0]; d = (d / max(d.max(), 1e-6)) * incha
    v = x + n * (folga + (d if incha else 0 * d))[:, None]; ex.por(mat, v, ret.f, w)
    for k, l in enumerate(L):
        m = len(l); dentro = x[l] + n[l] * max(folga - 0.16, 0.01); ex.por(mat, np.concatenate([v[l], dentro]), [[(i + 1) % m, i, m + i, m + (i + 1) % m] for i in range(m)], np.concatenate([w[l], w[l]]))
        if friso and (lacos is None or lacos(x[l].mean(0))):
            q, j = reamostrar(v[l], friso * 4.2); q = gaussian_filter1d(q, 1.0, axis=0, mode="wrap"); a, f = tubo(q, friso, 6); ex.por("ouro", a, f, np.repeat(w[np.array(l)[j]], 6, 0))
    return v, w


# ───────────────────────── cabelo cacheado ─────────────────────────
def linha_cabelo(q, alt=(7.98, 7.86, 7.42, 7.36, 6.78, 6.52)):
    """Altura da linha do cabelo na cabeça neutra, em volta do rosto (frente → nuca)."""
    th = np.degrees(np.arctan2(np.abs(q[:, 0]), q[:, 2] - 0.15)); return np.interp(th, [0, 32, 62, 92, 122, 180], alt)


def cachos(ex, p, C, k, passo=0.235, semente=11, so_cab=None):
    """Cabelo cacheado curto: mechas em fita, enroladas em mola, com fios recortados; por baixo, a base escura do couro cabeludo."""
    ih = C.ossos.index("head"); fs = [f for f, g in zip(C.f, C.g) if g == "body" and C.W[f, ih].min() > 0.5]; ret = Retalho(len(C.v), fs); q = ret.em(C.v)
    orelha = (np.abs(q[:, 0]) > 0.76) & (q[:, 1] < 7.52) & (q[:, 2] > -0.35) & (q[:, 2] < 0.5); ret.cortar(np.where(orelha, -0.05, q[:, 1] - linha_cabelo(q))); q = ret.em(C.v); x = ret.em(p); n = normais(x, ret.f)
    alto = H.suave(q[:, 1], 7.3, 8.4); v = x + n * (0.04 + 0.19 * alto)[:, None] * k; L = ret.bordas()
    for l in L:
        v[l] = gaussian_filter1d(x[l] + n[l] * 0.012 * k, 1.5, axis=0, mode="wrap")
    v = H.alisar(v, ret.f, np.ones(len(v)) * 0.6, 3); F = T.FAIXAS_MECHA; borda = q[:, 1] - linha_cabelo(q); base = 1 / 8; zig = np.abs((np.maximum(borda - 0.14, 0) / 0.34 + 1) % 2 - 1); giro = np.abs(np.arctan2(q[:, 0], q[:, 2] - 0.15)) / math.pi
    ex.por("cachos", v, ret.f, np.repeat(so_cab, len(v), 0), uv=np.stack([giro, np.where(borda < 0.14, 0.004 + 0.086 * np.clip(borda / 0.14, 0, 1), 0.09 + 0.13 * zig)], 1))
    g = np.random.default_rng(semente); tri = np.array([[f[0], f[i], f[i + 1]] for f in ret.f for i in range(1, len(f) - 1)]); ar = np.linalg.norm(np.cross(q[tri[:, 1]] - q[tri[:, 0]], q[tri[:, 2]] - q[tri[:, 0]]), axis=1)
    M = 14000; t = g.choice(len(tri), M, p=ar / ar.sum()); b = g.dirichlet([1, 1, 1], M); Q = (q[tri[t]] * b[..., None]).sum(1); X = (v[tri[t]] * b[..., None]).sum(1); N = (n[tri[t]] * b[..., None]).sum(1); N /= np.linalg.norm(N, axis=1, keepdims=True); bo = Q[:, 1] - linha_cabelo(Q); esc = []
    for i in range(M):                                                     # distribuição sem sobreposição (Poisson simples), mais miúda na linha da testa e na nuca
        e = passo * (0.40 + 0.16 * H.suave(bo[i], 0.02, 0.45))
        if not esc or np.min(np.linalg.norm(Q[esc] - Q[i], axis=1)) > e:
            esc.append(i)
    S = 15; s = np.linspace(0, 1, S)
    for i in esc:
        nn = N[i]; perto = H.suave(bo[i], 0.0, 0.40); R = passo * k * g.uniform(0.30, 0.42) * (0.62 + 0.38 * perto) * (1 + 0.22 * H.suave(Q[i, 1], 7.7, 8.3)); lado = g.choice([-1, 1]); cai = np.array([0, -1.0, 0]) + nn * nn[1]; r = g.normal(0, 1, 3); r -= nn * (r @ nn)
        a = 0.55 * cai + 0.85 * r / max(np.linalg.norm(r), 1e-6) + nn * g.uniform(0.10, 0.45); a /= np.linalg.norm(a); u = nn - a * (nn @ a); u /= np.linalg.norm(u); w = np.cross(a, u); th = math.pi * g.uniform(0.85, 1.15) + lado * s * g.uniform(1.25, 1.75) * 2 * math.pi
        raio_ = R * (1.0 - 0.22 * s) * (1 - 0.30 * H.suave(s, 0.75, 1.0)); rad = np.cos(th)[:, None] * u + np.sin(th)[:, None] * w; pts = X[i] + nn * R * (0.62 + 0.25 * g.uniform()) + a * ((s - 0.32) * R * g.uniform(1.7, 2.5))[:, None] + rad * raio_[:, None]
        tg = np.gradient(pts, axis=0); tg /= np.maximum(np.linalg.norm(tg, axis=1, keepdims=True), 1e-9); dd = np.cross(tg, rad); dd /= np.maximum(np.linalg.norm(dd, axis=1, keepdims=True), 1e-9); W = R * g.uniform(0.62, 0.80) * (0.80 + 0.30 * np.sin(math.pi * s)); fx = g.integers(0, F)
        vv = np.concatenate([pts - dd * W[:, None], pts + rad * (0.30 * W)[:, None], pts + dd * W[:, None]]); ff = [[c * S + m, c * S + m + 1, (c + 1) * S + m + 1, (c + 1) * S + m] for c in range(2) for m in range(S - 1)]
        topo = 1 - fx * base; uv = np.stack([np.tile(s, 3) * 0.985 + 0.0075, np.repeat([topo - 0.004, topo - base / 2, topo - base + 0.004], S)], 1); ex.por("cachos", vv, ff if lado > 0 else [f[::-1] for f in ff], np.repeat(so_cab, len(vv), 0), uv=uv)
    return Q[esc]


# ───────────────────────── armadura, cinto e capa ─────────────────────────
def volante(ex, c, n, R, pesos, raios=5, cifrao=True, esp=1.0):
    """Volante de cofre em relevo (aro, raios com punho e miolo com cifrão) — a marca do Guardião."""
    u, w, n = eixo_para(n); u = np.array([1.0, 0, 0]) - n[0] * n; u /= np.linalg.norm(u); w = np.cross(n, u); W = lambda v: np.repeat(np.asarray(pesos)[None], len(v), 0); e = R * 0.16 * esp
    v, f = torno([(R * 0.92, -e), (R * 0.92, e * 0.5), (0.001, e * 0.5)], c, n, 28); ex.por("metal", v, f, W(v))
    v, f = aro(c + n * e * 0.8, n, R * 0.92, R * 0.105, 30, 7); ex.por("ouro", v, f, W(v))
    for i in range(raios):
        a = i / raios * 2 * math.pi + math.pi / 2; d = math.cos(a) * u + math.sin(a) * w; pts = np.array([c + n * e * 1.3 + d * R * t for t in (0.22, 1.06)]); v, f = tubo(pts, R * 0.055, 6, False); ex.por("ouro", v, f, W(v))
        b = c + n * e * 1.3 + d * R * 1.10; q = np.linspace(0, math.pi, 6); v, f = torno([(max(R * 0.115 * math.sin(x), 1e-4), -R * 0.115 * math.cos(x)) for x in q], b, d, 8); ex.por("ouro", v, f, W(v))
    v, f = torno([(R * 0.40, 0), (R * 0.40, e * 1.9), (R * 0.34, e * 2.3), (0.001, e * 2.3)], c, n, 22); ex.por("ouro", v, f, W(v))
    if cifrao:
        v, f = torno([(R * 0.30, e * 2.32), (0.001, e * 2.34)], c, n, 22); ex.por("paleta", v, f, W(v), 3); v, f = texto("$", c + n * e * 2.5, u, w, n, R * 0.62, R * 0.035); ex.por("ouro", v, f, W(v))


def armadura(ex, p, C, k, W):
    """Armadura preta e dourada do Guardião do Cofre: malha acolchoada, couraça, ombreiras, braçais, cinto, saiotes, grevas."""
    N = len(C.v); v0 = C.v; J0, J = H.juntas(v0), H.juntas(p); corpo_f = [f for f, g in zip(C.f, C.g) if g == "body"]; O = C.ossos.index
    peso = lambda *n: W[:, [O(x) for x in n]].sum(1); so = lambda **d: np.array([d.get(o, 0.0) for o in C.ossos])
    bracos = peso(*[o for o in C.ossos if o[:-2] in ("upperarm", "lowerarm", "hand") or o.split("_")[0] in ("thumb", "index", "middle", "ring", "pinky")])
    lado = lambda s: "l" if s > 0 else "r"
    # malha de baixo: corpo inteiro menos cabeça, mãos e pés
    cab, mao, pe = peso("head"), peso("hand_l", "hand_r"), peso("foot_l", "foot_r", "ball_l", "ball_r"); dedos = bracos - peso("upperarm_l", "upperarm_r", "lowerarm_l", "lowerarm_r") - mao
    ret = Retalho(N, corpo_f); q = ret.em(v0); escondido = [(2.75, 4.75, 1.45), (-6.7, -4.7, 9)]; ret.f = [f for f in ret.f if not any(q[f, 1].min() > a and q[f, 1].max() < b and np.abs(q[f, 0]).max() < c for a, b, c in escondido)]; ret.limpar(); q = ret.em(v0); ret.cortar(np.minimum.reduce([6.05 - q[:, 1] - 0.10 * q[:, 2], ret.em((0.6 - mao - dedos)[:, None])[:, 0], q[:, 1] + 7.7])); x = ret.em(p); n = normais(x, ret.f); w = ret.em(W); q = ret.em(v0)
    ex.por("malha", x + n * 0.05 * k, ret.f, w, uv=np.stack([np.arctan2(q[:, 0], q[:, 2] + 0.2) * 1.6 + q[:, 0] * 0.8, q[:, 1] * 1.1], 1))
    for s in (1, -1):                                                      # luvas de couro
        fs = [f for f in corpo_f if (mao + dedos)[f].min() > 0.35 and v0[f[0], 0] * s > 0]; ret = Retalho(N, fs); x = ret.em(p); n = normais(x, ret.f); ex.por("couro", x + n * 0.035 * k, ret.f, ret.em(W))
    tronco = [f for f in corpo_f if v0[f, 1].min() > -0.6 and v0[f, 1].max() < 6.3 and np.abs(v0[f, 0]).max() < 2.6 and (mao + dedos)[f].max() < 0.1]
    dentro = lambda q, w_b: np.minimum.reduce([np.maximum(-((q[:, 0] * s - 1.62) * 0.636 - (q[:, 1] - 5.25) * 0.772), 0.30 - w_b) for s in (1, -1)])
    # abdômen em lâminas, da de baixo para a de cima
    for i, (y0, y1) in enumerate(((0.55, 1.25), (1.02, 1.80), (1.55, 2.40))):
        ret = Retalho(N, tronco); q = ret.em(v0); ret.cortar(q[:, 1] - y0 + 0.10 * np.maximum(q[:, 2], 0)); q = ret.em(v0); ret.cortar(y1 - q[:, 1]); q = ret.em(v0); wb = ret.em(bracos[:, None])[:, 0]; ret.cortar(dentro(q, wb))
        placa(ex, ret, p, W, (0.13 + 0.035 * i) * k, 0.045 * k, lacos=lambda c, y=y0: c[1] < ret_alt(p, v0, y + 0.35))
    ret = Retalho(N, tronco); q = ret.em(v0); ret.cortar(np.maximum(5.0 - q[:, 1], np.hypot(q[:, 0], q[:, 2] - 0.05) - 0.80)); q = ret.em(v0); ret.cortar(q[:, 1] - 2.20 + 0.16 * np.maximum(q[:, 2], 0)); q = ret.em(v0); ret.cortar(dentro(q, ret.em(bracos[:, None])[:, 0]))
    couraca, _ = placa(ex, ret, p, W, 0.24 * k, 0.075 * k, voltas=10, incha=0.10 * k)
    # braçais e grevas (anéis cortados perpendicularmente ao osso)
    for s in (1, -1):
        l = lado(s)
        for (osso, a0, a1, fol, fr) in ((f"lowerarm_{l}", 0.20, 0.93, 0.12, 0.055), (f"upperarm_{l}", 0.52, 0.86, 0.10, 0.045), (f"calf_{l}", 0.16, 0.86, 0.13, 0.060)):
            a, b = J0[osso]; d = b - a; L = np.linalg.norm(d); d = d / L; W1 = peso(osso, *((f"hand_{l}",) if "lowerarm" in osso else (f"lowerarm_{l}",) if "upperarm" in osso else (f"foot_{l}", f"thigh_{l}")))
            fs = [f for f in corpo_f if W1[f].min() > 0.25 and v0[f[0], 0] * s > 0 and dedos[f].max() < 0.05]; ret = Retalho(N, fs); q = ret.em(v0); ret.cortar(((q - a) @ d) / L - a0); q = ret.em(v0); ret.cortar(a1 - ((q - a) @ d) / L); placa(ex, ret, p, W, fol * k, fr * k, voltas=8, incha=0.07 * k)
        # saiote: chapa curva na coxa, presa mais ao quadril do que à perna
        a, b = J0[f"thigh_{l}"]; W1 = peso(f"thigh_{l}", "pelvis"); fs = [f for f in corpo_f if W1[f].min() > 0.5 and v0[f, 1].max() < 1.3 and v0[f, 1].min() > -3.3 and (v0[f, 0] * s).min() > 0]
        ret = Retalho(N, fs); q = ret.em(v0); ret.cortar(np.minimum(0.55 - q[:, 1], q[:, 1] + 2.35)); q = ret.em(v0); t = np.clip((0.5 - q[:, 1]) / 4.2, 0, 1); cx = 1.1 * s + t * 0.45 * s; r = np.stack([q[:, 0] - cx, q[:, 2] - 0.12], 1); r /= np.maximum(np.linalg.norm(r, axis=1, keepdims=True), 1e-6)
        ret.cortar(r @ np.array([0.62 * s, 0.785]) - 0.22 - 0.30 * H.suave(-q[:, 1], 0.6, 2.4)); placa(ex, ret, p, W, 0.22 * k, 0.065 * k, voltas=14, incha=0.06 * k)
        # joelheira e cotoveleira
        for (jt, dz, R) in ((f"calf_{l}", np.array([0.10 * s, 0, 1.0]), 0.62), (f"lowerarm_{l}", np.array([0.55 * s, 0.25, -0.80]), 0.46)):
            c = J[jt][0]; dz = dz / np.linalg.norm(dz); R = R * k; dst = [h for h in ((p[i] - c) @ dz for i in np.nonzero(np.linalg.norm(p[:13380] - c, axis=1) < R * 1.6)[0])]; c = c + dz * (np.percentile(dst, 97) - R * 0.38); o = jt; pai = f"thigh_{l}" if "calf" in jt else f"upperarm_{l}"; w1 = so(**{o: 0.5, pai: 0.5})
            v, f = torno([(R, -0.05 * k), (R * 0.98, 0.10 * k), (R * 0.80, 0.30 * k), (R * 0.45, 0.44 * k), (0.001, 0.49 * k)], c, dz, 22); ex.por("metal", v, f, np.repeat(w1[None], len(v), 0)); v, f = aro(c, dz, R, 0.055 * k, 24, 6); ex.por("ouro", v, f, np.repeat(w1[None], len(v), 0)); v, f = torno([(R * 0.22, 0.44 * k), (R * 0.20, 0.55 * k), (0.001, 0.60 * k)], c, dz, 12); ex.por("ouro", v, f, np.repeat(w1[None], len(v), 0))
        # ombreiras: domo grande e duas lâminas sobrepostas
        c = J[f"upperarm_{l}"][0] + np.array([0.18 * s, 0.10, 0]) * k; pontos = p[:13380][(bracos[:13380] > 0.4) & (np.linalg.norm(p[:13380] - c, axis=1) < 1.6 * k)]; ax = np.array([0.80 * s, 0.60, 0.02]); ax /= np.linalg.norm(ax); R0 = max(np.percentile(np.linalg.norm(pontos - c, axis=1), 70), 1.05 * k) * 1.12
        for i, (q0, q1, esc, eixo) in enumerate(((0, 78, 1.16, ax), (52, 92, 1.08, np.array([0.93 * s, 0.36, 0.02])), (60, 98, 1.00, np.array([0.99 * s, 0.08, 0.02])))):
            eixo = eixo / np.linalg.norm(eixo); th = np.radians(np.linspace(max(q0, 0.5), q1, 8)); R = R0 * esc; cc = c - np.array([0, 0.16 * i, 0]) * k; perfil = [(R * math.sin(t), R * 0.92 * math.cos(t)) for t in th]; w1 = so(**{f"clavicle_{l}": 0.45 - 0.2 * i, f"upperarm_{l}": 0.55 + 0.2 * i}); v, f = torno(perfil + [(perfil[-1][0] * 0.95, perfil[-1][1])], cc, eixo, 32); ex.por("metal", v, f, np.repeat(w1[None], len(v), 0))
            v, f = aro(cc + eixo * perfil[-1][1], eixo, perfil[-1][0], 0.075 * k, 36, 6); ex.por("ouro", v, f, np.repeat(w1[None], len(v), 0))
            if i == 0:
                volante(ex, cc + eixo * R * 0.90, eixo, 0.52 * k, w1, 5, False, 0.8)
    # cinto com volante de cofre e molho de chaves
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    todos = [(np.concatenate(ex.d[m][0]), ex.d[m][1]) for m in ("malha", "metal")]; n1 = len(todos[0][0]); bv = BVHTree.FromPolygons([Vector(q) for q in np.concatenate([todos[0][0], todos[1][0]])], todos[0][1] + [[i + n1 for i in f] for f in todos[1][1]])
    y = ret_alt(p, v0, 0.55); o = np.array([0, y, J["pelvis"][0][2]]); th = np.linspace(0, 2 * math.pi, 96, endpoint=False); alt = np.array([-0.30, -0.27, 0, 0.27, 0.30]) * k; R = np.zeros((5, 96))
    for i, a in enumerate(alt):
        for j, t in enumerate(th):
            d = np.array([math.sin(t), 0, math.cos(t)]); h = bv.ray_cast(Vector(o + [0, a, 0] + d * 9), Vector(-d)); R[i, j] = 9 - h[3] if h[0] else np.nan
    base = np.nanmax(R, 0); base = np.where(base > np.nanmedian(base) * 1.5, np.nan, base); base = np.interp(np.arange(96), np.nonzero(~np.isnan(base))[0], base[~np.isnan(base)]); base = gaussian_filter1d(np.maximum(base, gaussian_filter1d(base, 3, mode="wrap")), 2.5, mode="wrap"); fol = np.array([0.02, 0.12, 0.14, 0.12, 0.02]) * k; wp = so(pelvis=1.0)
    V = np.array([[o + [0, a, 0] + np.array([math.sin(t), 0, math.cos(t)]) * (base[j] + fol[i]) for j, t in enumerate(th)] for i, a in enumerate(alt)]); F = [[i * 96 + j, i * 96 + (j + 1) % 96, (i + 1) * 96 + (j + 1) % 96, (i + 1) * 96 + j] for i in range(4) for j in range(96)]; ex.por("couro", V.reshape(-1, 3), F, np.repeat(wp[None], 480, 0))
    for i in (1, 3):
        v, f = tubo(V[i][::2], 0.055 * k, 6); ex.por("ouro", v, f, np.repeat(wp[None], len(v), 0))
    volante(ex, V[2, 0] + np.array([0, 0.02, 0.06]) * k, np.array([0, 0.06, 1.0]), 0.74 * k, wp)
    j = int(96 * 0.115); c = V[0, j] + np.array([0.02, -0.02, 0.10]) * k; v, f = aro(c - [0, 0.20 * k, 0], np.array([0.35, 0, 1.0]), 0.26 * k, 0.035 * k, 28, 8); ex.por("ouro", v, f, np.repeat(wp[None], len(v), 0))
    for i, g in enumerate((-22, 4, 30)):                                   # chaves
        d = np.array([math.sin(math.radians(g)) * 0.94, -math.cos(math.radians(g)), 0.05]); a = c - np.array([0, 0.20, -0.03 * i]) * k + d * 0.26 * k; lat = np.cross(d, [0, 0, 1.0]); L = (0.85 - 0.08 * i) * k; v, f = tubo(np.array([a + d * L * t for t in (0.22, 0.6, 1.0)]), 0.040 * k, 8, False); ex.por("ouro", v, f, np.repeat(wp[None], len(v), 0)); v, f = aro(a + d * L * 0.12, np.array([0.1, 0, 1.0]), 0.115 * k, 0.036 * k, 20, 8); ex.por("ouro", v, f, np.repeat(wp[None], len(v), 0))
        for t, m in ((0.80, 0.17), (0.94, 0.22)):
            v, f = tubo(np.array([a + d * L * t, a + d * L * t + lat * m * k]), 0.042 * k, 8, False); ex.por("ouro", v, f, np.repeat(wp[None], len(v), 0))
    # volante no peito e gola alta
    i = np.argmin(np.linalg.norm(couraca[:, :2] - np.array([0, ret_alt(p, v0, 4.15)]), axis=1) - 0.4 * couraca[:, 2]); volante(ex, couraca[i] + np.array([0, 0, 0.05]) * k, np.array([0, 0.18, 1.0]), 0.58 * k, so(spine_03=1.0), 5, True, 0.8)


def ret_alt(p, v0, y):
    """Altura, no corpo deformado, correspondente à altura y do corpo neutro (medida no eixo do tronco)."""
    m = (np.abs(v0[:13380, 0]) < 0.9) & (np.abs(v0[:13380, 1] - y) < 0.35); w = np.exp(-((v0[:13380, 1][m] - y) / 0.15) ** 2); return float((p[:13380, 1][m] * w).sum() / w.sum() + (y - (v0[:13380, 1][m] * w).sum() / w.sum()))


def capa(ex, p, C, k, W, comprimento=0.85):
    """Capa com dobras: nasce sob as ombreiras, cai pelas costas e abre na barra, com friso dourado."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    O = C.ossos.index; J = H.juntas(p); br = W[:, [i for i, o in enumerate(C.ossos) if o[:-2] in ("upperarm", "lowerarm", "hand") or o.split("_")[0] in ("thumb", "index", "middle", "ring", "pinky")]].sum(1)
    fs = [f for f, g in zip(C.f, C.g) if g == "body" and br[f].max() < 0.45 and W[f, O("head")].max() < 0.3]; bv = BVHTree.FromPolygons([Vector(q) for q in p[:13380]], fs)
    y0 = ret_alt(p, C.v, 5.50); y1 = p[:13380, 1].min() + (1 - comprimento) * np.ptp(p[:13380, 1]); nu, nv = 85, 26; o = np.array([0, 0, J["spine_03"][0][2]]); th = np.radians(np.linspace(-104, 104, nu)); cai = 0.46 * k * np.abs(np.sin(th)) ** 1.6
    Y = np.stack([y0 - cai + (y1 - (y0 - cai)) * t ** 1.15 for t in np.linspace(0, 1, nv)]); R = np.zeros((nv, nu))
    for i in range(nv):
        for j, t in enumerate(th):
            d = np.array([math.sin(t), 0, -math.cos(t)]); h = bv.ray_cast(Vector(o + [0, Y[i, j], 0] + d * 12), Vector(-d)); R[i, j] = 12 - h[3] if h[0] else 0
    R = np.maximum.accumulate(np.maximum(R, 0.75 * k), 0); R = gaussian_filter1d(gaussian_filter1d(R, 1.4, axis=0, mode="nearest"), 3.0, axis=1, mode="nearest") + 0.44 * k
    s = np.linspace(0, 1, nv)[:, None]; g = np.random.default_rng(3); fase = g.uniform(0, 6.28, 3); dob = (np.sin(th * 9 + fase[0]) * 0.55 + np.sin(th * 15 + fase[1]) * 0.30 + np.sin(th * 5 + fase[2]) * 0.35)[None]
    R = R + s ** 0.8 * 0.85 * k + dob * (0.02 + 0.30 * s) * k; larg = 0.86 + 0.14 * s ** 0.7; T = th[None] * larg
    P = np.stack([np.sin(T) * R, Y + 0.10 * k * dob * s, o[2] - np.cos(T) * R], -1); f = [[i * nu + j, i * nu + j + 1, (i + 1) * nu + j + 1, (i + 1) * nu + j] for i in range(nv - 1) for j in range(nu - 1)]
    # quem manda em cada altura: peito em cima, quadril no meio e um pouco das pernas na barra
    q = P.reshape(-1, 3); t = np.repeat(s, nu, 1).ravel(); yq = J["pelvis"][0][1]; tq = np.clip((y0 - yq) / (y0 - y1), 0.05, 0.95); a = H.suave(t, 0.15 * tq, tq); b = H.suave(t, tq, 1.0); w = np.zeros((len(q), len(C.ossos))); lat = np.clip(q[:, 0] / (1.6 * k), -1, 1) * 0.5 + 0.5
    w[:, O("spine_03")] = 1 - a; w[:, O("spine_01")] = a * 0.35 * (1 - b); w[:, O("pelvis")] = a * (0.65 + 0.35 * b) - b * 0.44; w[:, O("thigh_l")] = b * 0.34 * lat; w[:, O("thigh_r")] = b * 0.34 * (1 - lat); w[:, O("calf_l")] = b ** 2 * 0.10 * lat; w[:, O("calf_r")] = b ** 2 * 0.10 * (1 - lat); w = np.clip(w, 0, None); w /= w.sum(1, keepdims=True)
    uv = np.stack([np.tile(np.linspace(0, 6, nu), nv), np.repeat(np.linspace(0, 6, nv), nu)], 1); ex.por("capa", q, f, w, uv=uv)
    G = P; beira = np.concatenate([G[:, 0], G[-1, 1:], G[::-1, -1][1:]]); wb = w.reshape(nv, nu, -1); wbe = np.concatenate([wb[:, 0], wb[-1, 1:], wb[::-1, -1][1:]]); v, ff = tubo(beira, 0.07 * k, 6, False); ex.por("ouro", v, ff, np.repeat(wbe, 6, 0))
    # gola enrolada, que esconde o encontro do pescoço com a couraça
    c = np.array([0, ret_alt(p, C.v, 5.72), J["neck_01"][0][2] * 0.6 + 0.02]); an = np.linspace(0, 2 * math.pi, 48, endpoint=False); rx, rz = 1.12 * k, 0.98 * k
    pts = np.stack([np.sin(an) * rx, c[1] - 0.34 * k * np.clip(np.cos(an), 0, 1) ** 1.5 + 0.10 * k * np.clip(-np.cos(an), 0, 1), c[2] + np.cos(an) * rz], 1); v, ff = tubo(pts, (0.24 + 0.03 * np.sin(an * 11)) * k, 12); w1 = np.zeros(len(C.ossos)); w1[O("spine_03")] = 1; ex.por("capa", v, ff, np.repeat(w1[None], len(v), 0), uv=np.stack([np.repeat(an, 12), np.tile(np.arange(12) / 12, 48)], 1))
