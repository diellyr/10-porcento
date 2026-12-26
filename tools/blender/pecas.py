"""Peças modeladas por nós para o elenco: óculos, coque, estetoscópio, capacete, colete, suspensórios, tiara de áudio e objetos de mão.

Mesmas unidades e convenções de `adornos.py`: decímetros da MakeHuman, Y para cima, frente +Z, tudo assentado no corpo já deformado.
"""
import math

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import ConvexHull

import adornos as A
import humano as H

COR = {c: i for i, c in enumerate(A.PALETA)}


def bvh(v, f):
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromPolygons([Vector(q) for q in v], f)


def raio(b, o, d, longe=12.0):
    """Ponto em que um raio vindo de fora (de o + d·longe, na direção −d) encosta na superfície; None se passa direto."""
    from mathutils import Vector
    d = np.asarray(d, float) / np.linalg.norm(d); h = b.ray_cast(Vector(np.asarray(o, float) + d * longe), Vector(-d)); return None if h[0] is None else np.array(h[0])


def caixa(c, u, w, n, hx, hy, hz, chanfro=0.0):
    """Caixa orientada (meias medidas), com as quinas cortadas quando há chanfro."""
    c, u, w, n = (np.asarray(x, float) for x in (c, u, w, n)); b = min(chanfro, hx * 0.98, hy * 0.98)
    ct = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)] if b <= 0 else [(-hx + b, -hy), (hx - b, -hy), (hx, -hy + b), (hx, hy - b), (hx - b, hy), (-hx + b, hy), (-hx, hy - b), (-hx, -hy + b)]
    m = len(ct); v = np.array([c + x * u + y * w + z * n for z in (-hz, hz) for x, y in ct]); return v, [list(range(m))[::-1], [m + i for i in range(m)]] + [[i, (i + 1) % m, m + (i + 1) % m, m + i] for i in range(m)]


def esfera(c, r, seg=14, m=8, achata=1.0, eixo=(0, 1.0, 0)):
    a = np.linspace(0, math.pi, m); return A.torno([(max(r * math.sin(x), 1e-4), -r * achata * math.cos(x)) for x in a], c, np.asarray(eixo, float), seg)


# ───────────────────────── óculos ─────────────────────────
def contorno(forma, n=40):
    """Contorno da lente (meia largura 1): x cresce para a têmpora."""
    a = np.arange(n) / n * 2 * math.pi; c, s = np.cos(a), np.sin(a); q = lambda t, e: np.sign(t) * np.abs(t) ** e
    if forma == "redondo":
        return np.stack([c, s * 0.97], 1)
    if forma == "quadrado":
        return np.stack([q(c, 0.42), q(s, 0.45) * 0.72], 1)
    if forma == "gatinho":                                                 # canto de fora sobe
        x, y = q(c, 0.62), q(s, 0.72) * 0.68; k = np.clip(x, 0, 1) ** 2 * np.clip(y + 0.25, 0, 1); return np.stack([x + 0.16 * k, y + 0.42 * k], 1)
    if forma == "aviador":
        x, y = q(c, 0.80), q(s, 0.80) * 0.86; return np.stack([x * (1 - 0.14 * (y < 0) * np.abs(y)), y - 0.10 * (y < 0) * np.clip(x, -0.4, 1)], 1)
    if forma == "meia-lua":                                                # reta em cima, arredondada embaixo
        x, y = q(c, 0.78), s; return np.stack([x, np.where(y > 0, y * 0.16, y * 0.66) + 0.10], 1)
    raise SystemExit(f"óculos: forma {forma!r} não existe")


def oculos(ex, p, C, k, cfg, so_cab):
    """Armação, lentes, ponte e hastes na frente dos olhos deste rosto. k = escala da cabeça."""
    forma, R, esp = cfg.get("forma", "quadrado"), cfg.get("raio", 0.27) * k, cfg.get("esp", 0.030) * k; rosto = [f for f, g in zip(C.f, C.g) if g == "body" and C.W[f, C.ossos.index("head")].min() > 0.4]; b = bvh(p[:13380], rosto)
    ct = contorno(forma); olhos = [(lambda e: (e.min(0) + e.max(0)) / 2)(p[C.grupo[f"helper-{l}-eye"]]) for l in ("l", "r")]; dy = cfg.get("desce", 0.0) * k; pesos = lambda n: np.repeat(so_cab, n, 0); incl = math.radians(cfg.get("inclina", 6)); lados = []
    for s, o in ((1, olhos[0]), (-1, olhos[1])):
        cx, cy = s * max(abs(o[0]) + cfg.get("afasta", 0.02) * k, R + esp + 0.055 * k), o[1] + dy; X = cx + s * ct[:, 0] * R; Y = cy + ct[:, 1] * R; lados.append([s, cx, cy, X, Y])                         # os aros nunca se encostam no nariz
    z0 = max(max((h[2] for h in (raio(b, (x, y, 0), (0, 0, 1)) for x, y in zip(X, Y)) if h is not None), default=0) for s, cx, cy, X, Y in lados); z0 = z0 - cfg.get("entra", 0.10) * k + esp
    for s, cx, cy, X, Y in lados:
        Z = np.array([max(z0 - ((x * s - abs(cx)) / R * 0.05 + (y - cy) / R * math.tan(incl) * 0.0) * k, (lambda h: -9 if h is None else h[2])(raio(b, (x, y, 0), (0, 0, 1))) + esp * 0.7) for x, y in zip(X, Y)]); Z = gaussian_filter1d(Z, 2.5, mode="wrap")
        pts = np.stack([X, Y, Z], 1); v, f = A.tubo(pts, esp, 8); ex.por("armacao", v, f, pesos(len(v)))
        c = pts.mean(0); v = np.concatenate([pts - [0, 0, esp * 0.2], [c - [0, 0, esp * 0.2]]]); n = len(pts); ex.por("lente", v, [[i, (i + 1) % n, n] if s > 0 else [(i + 1) % n, i, n] for i in range(n)], pesos(len(v)))
        i = int(np.argmax(X * s - np.abs(Y - (cy + 0.45 * R)) * 0.6)); a = pts[i]; m = np.nonzero((C.v[:13380, 0] * s > 0.70) & (np.abs(C.v[:13380, 1] - 7.38) < 0.09) & (np.abs(C.v[:13380, 2] - 0.45) < 0.12))[0]; or_ = np.array([p[m, 0].mean(), p[m, 1].max(), p[m, 2].mean()])   # onde a orelha nasce, em cima
        sx = [h for z in np.linspace(a[2] - 0.35 * k, or_[2], 6) for h in [raio(b, (0, a[1], z), (s, 0, 0))] if h is not None]; lx = max([abs(q[0]) for q in sx], default=abs(or_[0])) + 0.03 * k
        h = np.array([a, [s * max(abs(a[0]) + 0.05 * k, lx * 0.97), a[1], a[2] - 0.10 * k], [s * lx, a[1] + 0.01 * k, (a[2] + or_[2]) / 2], [s * max(abs(or_[0]) * 0.97, lx), max(or_[1], a[1]) + 0.015 * k, or_[2] - 0.02 * k], [s * abs(or_[0]) * 0.95, or_[1] - 0.17 * k, or_[2] - 0.17 * k]])
        t = np.linspace(0, len(h) - 1, 18); h = np.stack([np.interp(t, np.arange(len(h)), h[:, j]) for j in range(3)], 1); h[1:-1] = gaussian_filter1d(h, 1.2, axis=0, mode="nearest")[1:-1]; v, f = A.tubo(h, esp * 0.85, 6, False); ex.por("armacao", v, f, pesos(len(v)))
    (_, _, cy, X1, Y1), (_, _, _, X2, Y2) = lados; y = cy + cfg.get("ponte", 0.12) * R; xi = X1[X1 > 0].min(); t = np.linspace(-1, 1, 9); h = raio(b, (0, y, 0), (0, 0, 1)); zb = max(z0, (h[2] if h is not None else 0) + esp * 1.2)
    v, f = A.tubo(np.stack([t * xi * 1.02, y + (1 - t ** 2) * 0.05 * k, z0 + (zb - z0) * (1 - t ** 2)], 1), esp * 0.9, 6, False); ex.por("armacao", v, f, pesos(len(v)))


def monoculo(ex, p, C, k, so_cab, wr, vr, sorrindo):
    """Monóculo dourado preso entre a sobrancelha e a bochecha do olho esquerdo, com cordão até a lapela (o Barão). O cordão passa à frente da bochecha também no sorriso."""
    from scipy.spatial import cKDTree
    rosto = [f for f, g in zip(C.f, C.g) if g == "body" and C.W[f, C.ossos.index("head")].min() > 0.4]; bv = bvh(p[:13380], rosto); e = p[C.grupo["helper-l-eye"]]; o = (e.min(0) + e.max(0)) / 2; R = 0.235 * k; P = lambda m: np.repeat(so_cab, m, 0); ct = contorno("redondo", 44) * R; X, Y = o[0] + ct[:, 0], o[1] - 0.01 * k + ct[:, 1]
    hz = np.array([(lambda h: o[2] if h is None else h[2])(raio(bv, (x, y, 0), (0, 0, 1))) for x, y in zip(X, Y)]); pl = np.linalg.lstsq(np.stack([X, Y, np.ones(44)], 1), hz, rcond=None)[0]; Z = pl[0] * X + pl[1] * Y + pl[2]; Z += max((hz - Z).max(), 0) * 0.75 + 0.02 * k; pts = np.stack([X, Y, np.maximum(Z, hz + 0.012 * k)], 1); v, f = A.tubo(pts, 0.030 * k, 8); ex.por("ouro", v, f, P(len(v))); c = pts.mean(0); v = np.concatenate([pts, [c]]); ex.por("lente", v, [[i, (i + 1) % 44, 44] for i in range(44)], P(45))
    a = pts[np.argmin(np.abs(np.degrees(np.arctan2(ct[:, 1], ct[:, 0])) + 25))]; b = np.array([0.95 * k / 1.5, p[C.grupo["joint-neck"]].mean(0)[1] - 0.95, 0]); i = np.argmin(np.linalg.norm(vr[:, :2] - b[:2], axis=1) - vr[:, 2] * 0.5); b = vr[i] + [0, 0, 0.05]; t = np.linspace(0, 1, 26); h = a + (b - a) * t[:, None]; h[:, 0] += np.sin(t * math.pi) * 0.30 * k; h[:, 1] -= np.sin(t * math.pi) * 0.12 * k
    fz = np.max([[(lambda q: -9 if q is None else q[2])(raio(b_, (x, y, 0), (0, 0, 1))) for x, y in h[:, :2]] for b_ in (bv, bvh(sorrindo[:13380], rosto))], axis=0); h[:, 2] = np.maximum(gaussian_filter1d(np.maximum(h[:, 2], fz + 0.03 * k), 1.5, mode="nearest"), fz + 0.02 * k); v, f = A.tubo(h, 0.012 * k, 5, False); w = np.repeat(so_cab, len(v), 0); wp = wr[cKDTree(vr).query(b)[1]]; s = np.repeat(H.suave(t, 0.35, 0.95), 5)[:, None]; ex.por("ouro", v, f, w * (1 - s) + wp[None] * s)


# ───────────────────────── cabelo e cabeça ─────────────────────────
def coque(ex, p, C, k, so_cab, onde=(0, 8.45, -0.55), raio_=0.52, voltas=3.1, achata=0.80):
    """Coque enrolado como caracol, com as mechas da cor do cabelo."""
    v0 = C.v[:13380]; m = np.argmin(np.linalg.norm(v0 - np.asarray(onde), axis=1)); viz = np.linalg.norm(v0 - v0[m], axis=1) < 0.45; c = p[:13380][viz].mean(0); cab = p[C.grupo["joint-head"]].mean(0); n = c - (cab + np.array([0, 0.75, 0.10]) * k); n /= np.linalg.norm(n); u, w, n = A.eixo_para(n); R = raio_ * k; P = lambda m_: np.repeat(so_cab, m_, 0)
    v, f = esfera(c + n * R * 0.42, R * 0.86, 20, 10, achata * 1.05, n); ex.por("cachos", v, f, P(len(v)), uv=np.stack([np.arange(len(v)) / 20.0 * 0.4, (np.arange(len(v)) % 20) / 20], 1))
    s = np.linspace(0, 1, 74); a = s * voltas * 2 * math.pi; rr = R * (1.02 - 0.86 * s ** 1.15); h = R * (0.10 + 0.92 * achata * np.sin(s * math.pi * 0.5) ** 1.1); pts = c + (rr * np.cos(a))[:, None] * u + (rr * np.sin(a))[:, None] * w + h[:, None] * n; v, f = A.tubo(pts, R * 0.25 * np.clip(np.minimum(s / 0.05 + 0.35, 1), 0, 1) * (1 - 0.25 * s), 8, False)
    ex.por("cachos", v, f, P(len(v)), uv=np.stack([np.repeat(s * 5, 8), np.tile(np.arange(8) / 8, len(s))], 1)); v, f = A.aro(c + n * R * 0.02, n, R * 0.80, R * 0.10, 26, 7); ex.por("paleta", v, f, P(len(v)), 3)


def capacete(ex, p, C, k, so_cab, cor, tomba=-9):
    """Capacete de obra com aba, nervuras e faixa branca, um pouco para trás na cabeça (o olhar aparece)."""
    m = (C.W[:13380, C.ossos.index("head")] > 0.9) & (C.v[:13380, 1] > 7.78); q = p[:13380][m]; lo, hi = q.min(0), q.max(0); c = np.array([0, lo[1] + 0.02 * k, (lo[2] + hi[2]) / 2]); rx, rz, h = (hi[0] - lo[0]) / 2 + 0.17 * k, (hi[2] - lo[2]) / 2 + 0.17 * k, hi[1] - c[1] + 0.20 * k; P = lambda n: np.repeat(so_cab, n, 0); t = math.radians(tomba); R = np.array([[1, 0, 0], [0, math.cos(t), -math.sin(t)], [0, math.sin(t), math.cos(t)]]); por = lambda mat, V, F, cc: ex.por(mat, c + (np.asarray(V) - c) @ R.T, F, P(len(V)), cc)
    a = np.arange(40) / 40 * 2 * math.pi; t = np.linspace(0, math.pi / 2, 10); pf = [(1.0, -0.10)] + [(math.cos(x) ** 0.80, math.sin(x)) for x in t]; anel = lambda r, y, e=0.0: np.array([[c[0] + (r * rx + e) * math.sin(b), c[1] + y * h, c[2] + (r * rz + e) * math.cos(b)] for b in a]); V = np.concatenate([anel(r, y) for r, y in pf]); F = [[i * 40 + j, i * 40 + (j + 1) % 40, (i + 1) * 40 + (j + 1) % 40, (i + 1) * 40 + j] for i in range(len(pf) - 1) for j in range(40)]; por("plastico", V, F, cor)
    aba = 0.10 + 0.27 * np.clip(np.cos(a), 0, 1) ** 1.6; y = c[1] - 0.10 * h; r0 = np.stack([c[0] + rx * np.sin(a), np.full(40, y), c[2] + rz * np.cos(a)], 1); r1 = np.stack([c[0] + (rx + aba * 0.75 * k) * np.sin(a), y - (0.04 + 0.05 * np.clip(np.cos(a), 0, 1)) * k, c[2] + (rz + aba * k) * np.cos(a)], 1); e = np.array([0, 0.035 * k, 0]); V = np.concatenate([r0 + e, r1 + e, r1 - e, r0 - e * 2]); por("plastico", V, [[i * 40 + j, (i + 1) * 40 + j, (i + 1) * 40 + (j + 1) % 40, i * 40 + (j + 1) % 40][::-1] for i in range(3) for j in range(40)], cor)
    V = np.concatenate([anel(1.0, 0.02, 0.012 * k), anel(0.995, 0.16, 0.012 * k)]); por("paleta", V, [[j, (j + 1) % 40, 40 + (j + 1) % 40, 40 + j] for j in range(40)], 8)
    for x in (-0.24, 0, 0.24):                                             # nervuras de ponta a ponta
        s = np.linspace(-1.22, 1.22, 26); pts = np.stack([np.full(26, x * rx), c[1] + np.cos(s) ** 0.9 * h * math.sqrt(1 - x * x) * 1.005, c[2] + np.sin(s) * rz * math.sqrt(1 - x * x) * 1.005], 1); v, f = A.tubo(pts, (0.055 if x == 0 else 0.032) * k, 6, False); por("plastico", v, f, cor)


def fone(ex, p, C, k, so_cab, cor=3):
    """Fone de atendente: arco, concha na orelha e microfone na frente da boca."""
    v0 = C.v[:13380]; P = lambda n: np.repeat(so_cab, n, 0); g = lambda c, r: p[:13380][np.linalg.norm(v0 - np.asarray(c, float), axis=1) < r].mean(0); topo = p[:13380][C.W[:13380, C.ossos.index("head")] > 0.9][:, 1].max(); or_ = [g((0.84 * s, 7.12, 0.46), 0.18) + np.array([0.09 * s, 0, 0]) * k for s in (1, -1)]; t = np.linspace(0, math.pi, 25); m = (or_[0] + or_[1]) / 2; rx = abs(or_[0][0] - or_[1][0]) / 2; h = topo - m[1] + 0.20 * k
    pts = np.stack([m[0] + rx * np.cos(t) * (1 + 0.06 * np.sin(t)), m[1] + h * np.sin(t) ** 0.92, np.full(25, m[2] - 0.02 * k)], 1); v, f = A.tubo(pts, 0.045 * k, 7, False); ex.por("paleta", v, f, P(len(v)), cor)
    for s, o in ((1, or_[0]), (-1, or_[1])):
        v, f = A.torno([(0.001, -0.02 * k), (0.21 * k, -0.02 * k), (0.23 * k, 0.05 * k), (0.17 * k, 0.12 * k), (0.001, 0.13 * k)], o, (s, 0, 0.05), 20); ex.por("paleta", v, f, P(len(v)), cor)
    b = g((0, 6.55, 1.62), 0.16) + np.array([-0.24, -0.06, 0.16]) * k; a = or_[1] + np.array([0, -0.10, 0.10]) * k; t = np.linspace(0, 1, 16)[:, None]; q = a * (1 - t) ** 2 + 2 * t * (1 - t) * (np.array([a[0] - 0.10 * k, b[1] - 0.10 * k, (a[2] + b[2]) / 2 + 0.25 * k])) + b * t ** 2; v, f = A.tubo(q, 0.020 * k, 6, False); ex.por("paleta", v, f, P(len(v)), cor); v, f = esfera(b, 0.062 * k, 12, 7, 1.0); ex.por("paleta", v, f, P(len(v)), cor)


# ───────────────────────── sobre a roupa ─────────────────────────
class Pano:
    """Superfície da roupa do tronco (sem os braços), para assentar peças por cima."""

    def __init__(self, vr, fr, wr, p, C, extras=()):
        from scipy.spatial import cKDTree
        i = [k for k, o in enumerate(C.ossos) if o[:-2] in ("upperarm", "lowerarm", "hand") or o.split("_")[0] in ("thumb", "index", "middle", "ring", "pinky")]; self.br = wr[:, i].sum(1); self.vr, self.wr, self.p, self.C = vr, wr, p, C; self.fs = [f for f in fr if self.br[f].max() < 0.62]
        fb = [f for f, g in zip(C.f, C.g) if g == "body" and C.W[f][:, i].sum(1).max() < 0.5 and C.W[f, C.ossos.index("head")].max() < 0.45]; self.b = bvh(vr, self.fs); self.bp = bvh(p[:13380], fb); us = np.unique(np.concatenate(self.fs)); self.us = us; self.ar = cKDTree(vr[us]); self.k = np.ptp(p[:13380, 1]) / 14.6; self.eixo = p[C.grupo["joint-spine-2"]].mean(0); self.pes = p[C.grupo["joint-neck"]].mean(0)

    def em(self, o, d, folga):
        """Ponto da roupa (ou da pele, onde não há roupa) visto da direção d a partir do eixo o, afastado em `folga` dm."""
        hs = [h for h in (raio(self.b, o, d), raio(self.bp, o, d)) if h is not None]
        if not hs:
            return None
        d = np.asarray(d, float) / np.linalg.norm(d); return max(hs, key=lambda h: (h - o) @ d) + d * folga * self.k

    def frente(self, x, y, folga=0.05):
        return self.em(np.array([x, y, 0.0]), (0, 0, 1), folga)

    def alto(self, o, d, folga, u, r=0.10):
        """Como `em`, mas pelo ponto mais saliente em volta (u = eixo lateral): prega e gola não furam a peça."""
        d = np.asarray(d, float) / np.linalg.norm(d); w = np.cross(d, u); qs = [q for a in (-r, 0, r) for b in (-r, 0, r) for q in [self.em(np.asarray(o) + (a * np.asarray(u) + b * w) * self.k, d, folga)] if q is not None]
        if not qs:
            return None
        h = max((q - o) @ d for q in qs); return np.asarray(o) + d * h

    def pesos(self, v):
        d, j = self.ar.query(np.asarray(v), k=5); w = 1 / (d + 0.05); return (self.wr[self.us][j] * w[..., None]).sum(1) / w.sum(1)[:, None]


def estetoscopio(ex, P, cor=3):
    """Tubo em volta do pescoço, com as olivas de um lado e a campânula pendurada do outro."""
    k, pe = P.k, P.pes; fr = lambda s, desce: [q for q in (P.frente(s * k * (0.50 + 0.16 * min(t / 0.6, 1)), pe[1] - (0.18 + t) * k, 0.07) for t in np.linspace(0, desce, 12)) if q is not None]
    esq, dir_ = fr(1, 1.55), fr(-1, 1.05); a = np.linspace(-1, 1, 17)[1:-1]; cost = []
    for t in a:                                                            # volta por trás do pescoço, encostado na gola
        th = t * math.pi / 2; q = P.em(np.array([0, pe[1] + 0.12 * k, pe[2] - 0.05 * k]), (math.sin(-th), 0, -math.cos(th)), 0.07); cost.append(np.array([-math.sin(th) * 0.72 * k, pe[1] + 0.12 * k, pe[2] - math.cos(th) * 0.72 * k]) if q is None or np.hypot(q[0], q[2] - pe[2]) > 1.05 * k else q)
    pts = np.array(esq[::-1] + cost + dir_); pts = gaussian_filter1d(np.array(pts), 1.3, axis=0, mode="nearest"); v, f = A.tubo(pts, 0.052 * k, 8, False); ex.por("paleta", v, f, P.pesos(v), cor)
    c = np.array(esq[-1]) + np.array([0, -0.10, 0.03]) * k; n = np.array([0, 0.10, 1.0]); v, f = A.torno([(0.001, -0.03 * k), (0.20 * k, -0.03 * k), (0.21 * k, 0.04 * k), (0.16 * k, 0.075 * k), (0.15 * k, 0.06 * k), (0.001, 0.06 * k)], c, n, 24); ex.por("prata", v, f, P.pesos(v)); v, f = esfera(np.array(esq[-1]) + np.array([0, 0.03, 0]) * k, 0.065 * k, 10, 6); ex.por("prata", v, f, P.pesos(v))
    o = np.array(dir_[-1])
    for s in (-1, 1):
        q = np.array([o, o + np.array([0.10 * s, -0.22, 0.02]) * k, o + np.array([0.13 * s, -0.48, 0.0]) * k]); q = np.array([(lambda z: np.array([a_[0], a_[1], z[2] if z is not None else a_[2]]))(P.frente(a_[0], a_[1], 0.05)) for a_ in q]); v, f = A.tubo(q, 0.026 * k, 6, False); ex.por("prata", v, f, P.pesos(v)); v, f = esfera(q[-1], 0.05 * k, 8, 6); ex.por("paleta", v, f, P.pesos(v), cor)


def colete(ex, P, cor, faixas=None, decote=0.62, mat="colete", folga=0.055, baixo=0.30, fenda=0.115):
    """Colete aberto na frente: molde recortado da malha do corpo (cava, decote e barra em curvas lisas), assentado por fora da camisa; com faixas refletivas quando é de obra. `fenda` negativa: fechado."""
    C, p, k = P.C, P.p, P.k; N = len(C.v); y = lambda a: A.ret_alt(p, C.v, a); br = C.W[:, [i for i, o in enumerate(C.ossos) if o[:-2] in ("lowerarm", "hand") or o.split("_")[0] in ("thumb", "index", "middle", "ring", "pinky")]].sum(1)
    fs = [f for f, g in zip(C.f, C.g) if g == "body" and C.v[f, 1].min() > baixo - 0.6 and C.v[f, 1].max() < 6.4 and np.abs(C.v[f, 0]).max() < 2.7 and br[f].max() < 0.1]; ret = A.Retalho(N, fs).dividir(); q = lambda: ret.em(C.v)
    maior = lambda a, b, r=0.22: r * np.logaddexp(a / r, b / r); menor = lambda a, b, r=0.22: -maior(-a, -b, r); a = q(); ax = np.abs(a[:, 0]); lado = -((ax - 1.50) * 0.96 - (a[:, 1] - 5.5) * 0.28)
    ret.cortar(maior(lado, np.minimum(3.78 - a[:, 1], 2.02 - ax))); a = q(); ret.cortar(a[:, 1] - baixo); a = q(); ax = np.abs(a[:, 0]); frente = H.suave(a[:, 2], -0.05, 0.30); abre = fenda + decote * np.clip((a[:, 1] - 3.3) / 2.3, 0, 1)
    ret.cortar(menor((ax - abre) * frente + (1 - frente) * 1.0, np.hypot(ax, a[:, 2] + 0.05) - 0.80 + 3 * np.clip(5.35 - a[:, 1], 0, 9), 0.12)); x = ret.em(p); L = ret.bordas(); livre = np.ones(len(x))
    for l in L:
        x[l] = gaussian_filter1d(x[l], 1.6, axis=0, mode="wrap"); livre[l] = 0
    um = np.ones(len(x)); a = q(); saia = H.suave(-a[:, 1], -1.5, -baixo); eixo = np.array([0, P.eixo[2]]); m = H.suave(-a[:, 1], -4.5, -3.7); ys = np.linspace(baixo, baixo + 1.4, 8); reta = np.interp(a[:, 1], ys, [y(b) for b in ys]); h = H.suave(-a[:, 1], -baixo - 1.2, -baixo - 0.2)
    x[:, 1] = x[:, 1] * (1 - h) + reta * h; costas = 0.03 + 0.07 * H.suave(-a[:, 2], -0.4, 0.2); saia = saia * costas / 0.03; novo = x.copy()     # barra na horizontal
    for i in np.nonzero(m > 0)[0]:                                         # o pano estica em volta do tronco (envoltória de cada altura): não entra no peito nem nas costas
        b = x[np.abs(x[:, 1] - x[i, 1]) < 0.16 * k][:, [0, 2]] - eixo; h = ConvexHull(b).equations; u = x[i, [0, 2]] - eixo; u = u / max(np.linalg.norm(u), 1e-6); c = h[:, :2] @ u; r = np.min(-h[c > 1e-6, 2] / c[c > 1e-6]); novo[i, [0, 2]] += (eixo + u * r - x[i, [0, 2]]) * m[i]
    x = H.alisar(novo, ret.f, livre * (0.4 + 0.6 * m), 12)
    for l in L:
        x[l] = gaussian_filter1d(x[l], 1.6, axis=0, mode="wrap")
    nn = A.normais(x, ret.f)
    for _ in range(3):
        nn = H.alisar(nn, ret.f, um, 3); nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
    viz = [set() for _ in x]
    for f in ret.f:
        for i in f:
            viz[i].update(f)
    def fora(v):                                                           # quanto falta para a peça passar por cima da camisa em cada ponto
        return np.array([-1 if h is None else (h - c) @ n for h, c, n in ((raio(P.b, c, n, 0.6 * k), c, n) for c, n in zip(v, nn))])
    d = np.maximum(fora(x), 0)
    for _ in range(2):
        d = np.array([d[list(s)].max() for s in viz])
    v = x + nn * (H.alisar(d[:, None], ret.f, um, 10) + (folga + 0.03 * saia[:, None]) * k)
    for _ in range(2):                                                     # depois de alisar, o que ainda ficar por baixo sobe
        v = H.alisar(v, ret.f, livre, 4); f = np.maximum(fora(v) + (folga * 0.6 + 0.03 * saia) * k, 0); f = np.maximum(f, H.alisar(f[:, None], ret.f, um, 5)[:, 0]); v = v + nn * f[:, None]
    w = H.alisar(ret.em(C.W), ret.f, um, 3); w /= np.maximum(w.sum(1, keepdims=True), 1e-9); ex.por(mat, v, ret.f, w, cor)
    for l in L:                                                            # beirada com viés arredondado e virada para dentro
        m = len(l); ex.por(mat, np.concatenate([v[l], v[l] - nn[l] * (folga + 0.05) * k]), [[(i + 1) % m, i, m + i, m + (i + 1) % m] for i in range(m)], np.concatenate([w[l], w[l]]), cor)
        g, j = A.reamostrar(v[l], 0.13 * k); a, f = A.tubo(gaussian_filter1d(g, 0.8, axis=0, mode="wrap"), 0.030 * k, 6); ex.por(mat, a, f, np.repeat(w[np.array(l)[j]], 6, 0), cor)
    for (y0, y1, xs) in faixas or ():
        r2 = A.Retalho(len(v), ret.f); a = r2.em(v); g = np.minimum(a[:, 1] - y(y0), y(y1) - a[:, 1]) if xs is None else np.minimum(np.minimum(np.abs(a[:, 0]) - xs[0] * k, xs[1] * k - np.abs(a[:, 0])), a[:, 1] - y(y0)); r2.cortar(g)
        if r2.f:
            x2 = r2.em(v); n2 = r2.em(nn); n2 /= np.maximum(np.linalg.norm(n2, axis=1, keepdims=True), 1e-9); ex.por("refletivo", x2 + n2 * 0.020 * k, r2.f, r2.em(w))


def suspensorios(ex, P, cor):
    """Duas tiras do cós ao ombro, na frente e nas costas, com presilhas douradas."""
    k, C, p = P.k, P.C, P.p; y = lambda a: A.ret_alt(p, C.v, a); la = 0.105 * k
    for s in (1, -1):
        tiras = []
        for lado in (1, -1):
            pts = [q for t in np.linspace(0, 1, 16) for q in [P.alto(np.array([s * (0.86 if lado > 0 else 0.62) * k * (1 - 0.06 * t), y(1.25) + (y(5.62) - y(1.25)) * t, P.eixo[2]]), (0, 0, lado), 0.05, (1.0, 0, 0))] if q is not None]; tiras.append(np.array(pts))
        a, b = tiras; topo = (a[-1] + b[-1]) / 2; h = P.em(np.array([topo[0], topo[1] - 1.0 * k, topo[2]]), (0, 1, 0), 0.035); pts = np.concatenate([a, [h if h is not None else topo], b[::-1]]); pts[2:-2] = gaussian_filter1d(pts, 1.0, axis=0, mode="nearest")[2:-2]
        t = np.gradient(pts, axis=0); t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9); u = np.array([1.0, 0, 0]) - t * t[:, :1]; u /= np.linalg.norm(u, axis=1, keepdims=True); m = len(pts); v = np.concatenate([pts - u * la, pts + u * la]); F = [[i, m + i, m + i + 1, i + 1] for i in range(m - 1)]; ex.por("paleta", v, F + [f[::-1] for f in F], P.pesos(v), cor)
        for e in (0, -1):
            n = np.array([0, 0.1, 1.0 if e == 0 else -1.0]); v, f = caixa(pts[e] + n * 0.02 * k, (1, 0, 0), (0, 1, 0), n / np.linalg.norm(n), 0.13 * k, 0.10 * k, 0.025 * k, 0.03 * k); ex.por("ouro", v, f, P.pesos(v))


def gravata(ex, P, cor, comp=1.0, larg=0.27):
    """Gravata com nó, assentada na camisa (acompanha o ponto mais saliente em volta, para a gola e as pregas não a furarem)."""
    k, pe = P.k, P.pes; y0 = pe[1] - 0.24 * k; y1 = y0 - 2.7 * k * comp; ts = np.linspace(0, 1, 18); lin = []

    def alto(x, y):
        zs = [q[2] for dy in (-0.14, -0.07, 0, 0.07, 0.14) for dx in (-0.06, 0, 0.06) for q in [P.frente(x + dx * k, y + dy * k, 0.055)] if q is not None]; return np.array([x, y, max(zs)]) if zs else None
    for t in ts:
        y = y0 + (y1 - y0) * t; L = larg * k * (0.40 + 0.60 * min(t / 0.70, 1)) * (1 if t < 0.90 else 1 - (t - 0.90) / 0.10 * 0.82); l = [alto(x * L, y) for x in (-1, -0.5, 0, 0.5, 1)]; lin.append(np.array(l) if all(q is not None for q in l) else lin[-1] - np.array([0, abs(y1 - y0) / 17, 0]))
    G = np.array(lin); z = G[:, :, 2]; z = np.maximum(z, z.max(1, keepdims=True) - 0.035 * k); z[0] = np.maximum(z[0], z[1]); G[:, :, 2] = np.maximum(gaussian_filter1d(z, 1.2, axis=0, mode="nearest"), z - 0.02 * k); m, n = 5, len(ts); v = G.reshape(-1, 3); F = [[(i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1, i * m + j] for i in range(n - 1) for j in range(4)]; w = P.pesos(v); uv = np.stack([np.tile(np.linspace(0, 1, 5), n), np.repeat(ts * 5, 5)], 1); ex.por("gravata", v, F, w, cor, uv=uv); ex.por("gravata", v - [0, 0, 0.02 * k], [f[::-1] for f in F], w, cor, uv=uv)
    c = G[0].mean(0) + np.array([0, 0.05, 0.05]) * k; v, f = caixa(c, (1, 0, 0), (0, 1, -0.15), (0, 0.15, 1), 0.18 * k, 0.16 * k, 0.085 * k, 0.06 * k); b = v[:, 1] < c[1]; v[b, 0] = c[0] + (v[b, 0] - c[0]) * 0.62; ex.por("gravata", v, f, P.pesos(v), cor, uv=np.full((len(v), 2), 0.3))


def fio_do_pescoco(P, larg, desce, folga, n=70, curva=2.2):
    """Curva pendurada: dá a volta por trás do pescoço e cai em U na frente, sempre por cima da pele e da roupa. O meio da lista é o ponto mais baixo."""
    k, pe = P.k, P.pes; t = np.linspace(-1, 1, n); fr = [q for a in t for q in [P.frente(larg * k * a * (1 - 0.25 * (1 - abs(a))), pe[1] - 0.08 * k - desce * k * (1 - abs(a) ** curva), folga)] if q is not None]; tr = []
    for a in np.linspace(1, -1, 15)[1:-1]:
        th = a * math.pi / 2; d = np.array([math.sin(th), 0, -math.cos(th)]); q = P.em(np.array([0, pe[1] + 0.05 * k, pe[2] - 0.05 * k]), d, folga); q = q if q is not None and np.hypot(q[0], q[2] - pe[2]) < 1.05 * k else np.array([0, pe[1] + 0.05 * k, pe[2]]) + d * 0.74 * k; tr.append(q)
    f = np.array(fr); f[:, 2] = np.maximum(gaussian_filter1d(f[:, 2], 1.6, mode="nearest"), f[:, 2] - 0.015 * k); t = np.array(tr); t[:, 1] = np.linspace(f[-1, 1], f[0, 1], len(t)) + 0.16 * k * np.sin(np.linspace(0, math.pi, len(t))); return f, t


def colar(ex, P, tipo, pingente=False):
    """Colar de pérolas, de contas coloridas ou corrente de ouro."""
    k = P.k; f, t = fio_do_pescoco(P, 0.64, 0.80 if tipo == "perola" else 1.05, 0.05)
    if tipo == "ouro":                                                     # corda torcida
        c = np.concatenate([f, t]); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]); m = 150; s = np.linspace(0, d[-1], m, endpoint=False); q = np.stack([np.interp(s, d, c[:, i]) for i in range(3)], 1); v, F = A.tubo(q, 0.042 * k * (1 + 0.28 * np.sin(np.arange(m) * 2.1)), 6); ex.por("ouro", v, F, P.pesos(v))
        if pingente:
            o = f[np.argmin(f[:, 1])] + np.array([0, -0.13, 0.02]) * k; v, F = A.torno([(0.001, -0.03 * k), (0.13 * k, -0.03 * k), (0.14 * k, 0.02 * k), (0.001, 0.035 * k)], o, (0, 0.15, 1.0), 20); ex.por("ouro", v, F, P.pesos(v))
        return
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(f, axis=0), axis=1))]); m = int(d[-1] / ((0.17 if tipo == "perola" else 0.15) * k))
    for i in range(m + 1):
        c = np.array([np.interp(i / m * d[-1], d, f[:, a]) for a in range(3)]); r = (0.085 if tipo == "perola" else 0.070 * (1 + 0.35 * math.exp(-((i / m - 0.5) / 0.16) ** 2))) * k; v, F = esfera(c, r, 10, 7); ex.por("ouro" if tipo is True and i % 4 == 0 else "paleta", v, F, P.pesos(v), 16 if tipo == "perola" else 4 if i % 4 != 2 else 12)


def cracha(ex, P, texto, cor=0, desce=2.25):
    """Crachá com foto e cordão contínuo em volta do pescoço."""
    k = P.k; f, t = fio_do_pescoco(P, 0.56, desce, 0.04); c = np.concatenate([f, t]); n = len(c); tg = np.roll(c, -1, 0) - np.roll(c, 1, 0); tg /= np.maximum(np.linalg.norm(tg, axis=1, keepdims=True), 1e-9); fora = c - np.array([0, 0, P.eixo[2]]); fora[:, 1] = 0; fora /= np.maximum(np.linalg.norm(fora, axis=1, keepdims=True), 1e-9); lado = np.cross(tg, fora); lado /= np.maximum(np.linalg.norm(lado, axis=1, keepdims=True), 1e-9); la = 0.052 * k; w = P.pesos(c)
    v = np.concatenate([c - lado * la, c + lado * la]); F = [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]; W = np.concatenate([w, w]); ex.por("paleta", v, F, W, cor); ex.por("paleta", v, [q[::-1] for q in F], W, cor)
    b = f[np.argmin(f[:, 1])] + np.array([0, -0.42 * k, 0]); zs = [q[2] for x in (-0.3, 0, 0.3) for y in (-0.45, 0, 0.45) for q in [P.frente(b[0] + x * k, b[1] + y * k, 0.05)] if q is not None]; o = np.array([b[0], b[1], max(zs) if zs else b[2]]); u = np.array([1.0, 0, 0]); nm = np.array([0, 0.10, 1.0]); nm /= np.linalg.norm(nm); wv = np.cross(nm, u); lx, ly, e = 0.42 * k, 0.55 * k, 0.03 * k; R = lambda m: np.repeat(P.pesos(o[None]), m, 0)

    def ret(cx, cy, hx, hy, z0, z1, ind, mat="paleta"):
        v, F = caixa(o + cx * u + cy * wv + nm * (z0 + z1) / 2, u, wv, nm, hx, hy, (z1 - z0) / 2); ex.por(mat, v, F, R(len(v)), ind)
    ret(0, 0, lx, ly, 0, e, 8); ret(0, ly * 0.72, lx, ly * 0.28, e, e * 1.3, cor); ret(0, ly * 0.10, lx * 0.42, ly * 0.30, e, e * 1.3, 17); ret(0, ly * 1.06, lx * 0.22, ly * 0.10, 0, e * 1.6, 0, "prata")
    v, F = esfera(o + wv * ly * 0.17 + nm * e * 1.3, lx * 0.17, 10, 5, 1.0, nm); ex.por("paleta", v, F, R(len(v)), 21); v, F = esfera(o - wv * ly * 0.12 + nm * e * 1.2, lx * 0.27, 10, 5, 0.5, nm); ex.por("paleta", v, F, R(len(v)), cor)
    for i, pal in enumerate(texto.split("|")):
        v, F = A.texto(pal, o - wv * (ly * (0.42 + 0.27 * i)) + nm * e, u, wv, nm, lx * min(0.40, 2.1 / max(len(pal), 1)), e * 0.25); ex.por("paleta", v, F, R(len(v)), 3)


def broche(ex, P, x, desce, cor=1, r=0.13):
    """Broche redondo na lapela."""
    k = P.k; c = P.frente(x * k, P.pes[1] - desce * k, 0.03); n = np.array([0.12 * np.sign(x), 0.12, 1.0])
    if c is not None:
        v, f = A.torno([(r * k, -0.02 * k), (r * k, 0.02 * k), (r * 0.82 * k, 0.035 * k)], c, n, 20); ex.por("ouro", v, f, P.pesos(v)); v, f = A.torno([(r * 0.80 * k, 0.03 * k), (0.001, 0.035 * k)], c, n, 20); ex.por("paleta", v, f, P.pesos(v), cor)


def cortina(v, q, k, abre=46, abre2=24, alto=8.00, baixo=7.36, divisao=17, recua=0.10):
    """Abre a franja que tapa o olho: cada mecha da frente gira em volta da cabeça até emoldurar o rosto (q = cabelo na cabeça neutra)."""
    c = np.array([0, 0, 0.30]); d = q - c; f = np.degrees(np.arctan2(d[:, 0], d[:, 2])); r = np.hypot(d[:, 0], d[:, 2]); w = H.suave((alto - q[:, 1]) / (alto - baixo), 0, 1); e = f < divisao; t = np.where(e, (divisao - f) / (divisao + 105), (f - divisao) / (105 - divisao)); m = (t >= 0) & (t <= 1) & (np.abs(f) < 105)
    alvo = np.where(e, -(abre + t * (105 - abre)), abre2 + t * (105 - abre2)); g = np.where(m, f + w * (alvo - f), f); mexe = np.abs(g - f) / 60; r2 = r * (1 - recua * np.clip(mexe, 0, 1)); n = q.copy(); n[:, 0] = r2 * np.sin(np.radians(g)); n[:, 2] = c[2] + r2 * np.cos(np.radians(g)); return v + (n - q) * k


def levanta_franja(v, q, p, C, k, folga=0.02, grosso=0.13):
    """Franja que cai na testa sobe e enrola na linha do cabelo. v: cabelo no rosto deformado; q: o mesmo na cabeça neutra; p: corpo deformado."""
    from mathutils import Vector
    lim = A.linha_cabelo(q) + folga; m = np.nonzero((q[:, 2] > 0.30) & (q[:, 1] < lim) & (np.abs(q[:, 0]) < 0.80 + 0.25 * (q[:, 2] > 0.7)))[0]; v = v.copy(); b = bvh(p[:13380], [f for f, g in zip(C.f, C.g) if g == "body" and C.W[f, C.ossos.index("head")].min() > 0.4]); dy = (lim[m] - q[m, 1]); v[m, 1] += dy * 0.90 * k; f = 1 - dy / max(dy.max(), 1e-6)
    for i, s in zip(m, f):
        c, n, _, _ = b.find_nearest(Vector(v[i])); v[i] = np.array(c) + np.array(n) * (0.03 + grosso * s ** 0.7) * k
    return v


def lenco(ex, P, cor, volta=0.80, desce=0.75):
    """Lenço no pescoço, com nó e duas pontas."""
    k, pe = P.k, P.pes; a = np.linspace(0, 2 * math.pi, 40, endpoint=False); pts = np.stack([np.sin(a) * volta * k, pe[1] + (0.06 - 0.20 * np.clip(np.cos(a), 0, 1)) * k, pe[2] + 0.02 * k + np.cos(a) * volta * 0.92 * k], 1); v, f = A.tubo(pts, (0.125 + 0.02 * np.sin(a * 7)) * k, 9); ex.por("paleta", v, f, P.pesos(v), cor)
    c = pts[0] + np.array([0.12, -0.10, 0.08]) * k; v, f = esfera(c, 0.15 * k, 12, 8, 0.85); ex.por("paleta", v, f, P.pesos(v), cor)
    for s in (1, -1):
        q = [c]; [q.append((lambda h: h if h is not None else q[-1])(P.frente(c[0] + s * t * 0.26 * k, c[1] - t * desce * k, 0.06))) for t in (0.4, 0.75, 1.0)]; v, f = A.tubo(np.array(q), np.array([0.07, 0.11, 0.13, 0.09]) * k, 7, False); ex.por("paleta", v, f, P.pesos(v), cor)


def cortar(faces, marca, d, *arr):
    """Corta as faces onde o campo d (por vértice) troca de sinal. Devolve faces, marcas, lado (True = d < 0), vetores com os vértices novos e as arestas do corte."""
    arr = [list(a) for a in arr]; novo = {}; F, M, L, borda = [], [], [], []

    def corte(i, j):
        c = (min(i, j), max(i, j))
        if c not in novo:
            t = d[c[0]] / (d[c[0]] - d[c[1]]); novo[c] = len(arr[0])
            for a in arr:
                a.append(a[c[0]] * (1 - t) + a[c[1]] * t)
        return novo[c]

    for f, m in zip(faces, marca):
        f = [int(i) for i in f]; s = [d[i] < 0 for i in f]
        if all(s) or not any(s):
            F.append(f); M.append(m); L.append(s[0]); continue
        for lado in (True, False):
            g = []
            for a, b in zip(f, f[1:] + f[:1]):
                if (d[a] < 0) == lado:
                    g.append(a)
                if (d[a] < 0) != (d[b] < 0):
                    g.append(corte(a, b))
            F.append(g); M.append(m); L.append(lado)
            if lado:
                n = [i for i in g if i in novo.values()]
                if len(n) == 2:
                    borda.append((n[0], n[1]) if g[(g.index(n[0]) + 1) % len(g)] == n[1] else (n[1], n[0]))
    return F, M, L, [np.array(a) for a in arr], borda


def tenis(vs, q, w, faces, mf, k, alto=0.34, salto=0.10):
    """Tênis a partir do sapato liso: solado reto e saltado, contraforte no calcanhar e cadarço. Marcas: 0 couro, 1 meia, 2 solado, 3 cadarço."""
    h = q[:, 1] - q[:, 1].min(); z = q[:, 2]; m = h < 1.25; zc, L = (z[m].max() + z[m].min()) / 2, np.ptp(z[m]) / 2
    couro = [f for f, a in zip(faces, mf) if a == 0]; outras = [(f, a) for f, a in zip(faces, mf) if a != 0]
    d = h - (alto + 0.12 * np.clip((z - zc) / L, 0, 1) ** 2 + 0.05 * np.clip((zc - z) / L, 0, 1) ** 2)
    F, _, lado, (vs, q, w), borda = cortar(couro, [0] * len(couro), d, vs, q, w)
    # contraforte do calcanhar, acima do solado
    cima = [f for f, l in zip(F, lado) if not l]; baixo = [f for f, l in zip(F, lado) if l]
    Fc, _, tras, (vs, q, w), _ = cortar(cima, [0] * len(cima), q[:, 2] - (zc - L + 0.62) + 0.30 * np.clip(q[:, 1] - q[:, 1].min() - alto, 0, 1), vs, q, w)
    # solado: cópia própria dos vértices do corte, empurrada para fora na horizontal
    nn = A.normais(vs, [f for f in baixo]); r = np.linalg.norm(nn[:, [0, 2]], axis=1); fora = np.stack([nn[:, 0], np.zeros(len(nn)), nn[:, 2]], 1) / np.maximum(r, 1e-6)[:, None] * (np.clip((r - 0.15) / 0.5, 0, 1) * salto * k)[:, None]
    us = np.unique(np.concatenate([np.asarray(f) for f in baixo])); mapa = {int(i): len(vs) + j for j, i in enumerate(us)}; vs = np.concatenate([vs, vs[us] + fora[us]]); q = np.concatenate([q, q[us]]); w = np.concatenate([w, w[us]])
    baixo = [[mapa[i] for i in f] for f in baixo]; ar = sorted({i for b in borda for i in b}); m2 = {i: len(vs) + j for j, i in enumerate(ar)}; vs = np.concatenate([vs, vs[ar]]); q = np.concatenate([q, q[ar]]); w = np.concatenate([w, w[ar]])
    degrau = [[mapa[b], mapa[a], m2[a], m2[b]] for a, b in borda]
    F = Fc + baixo + degrau; M = [2 if t else 0 for t in tras] + [2] * (len(baixo) + len(degrau))
    # cadarço: cinco voltas atravessadas no peito do pé, apoiadas na superfície
    from mathutils import Vector
    b = bvh(vs, Fc)
    for lx in (1, -1):
        p = [i for i in range(len(q)) if q[i, 0] * lx > 0 and q[i, 1] - q[:, 1].min() < 1.0]; pz = q[p, 2]; bico = vs[[i for i, zz in zip(p, pz) if zz > zc + 0.75 * L]].mean(0); calc = vs[[i for i, zz in zip(p, pz) if zz < zc - 0.75 * L]].mean(0)
        e = bico - calc; e[1] = 0; comp = np.linalg.norm(e); e /= comp; t = np.cross([0, 1.0, 0], e); base = calc + e * comp * 0.5
        for j in range(5):
            c = base + e * comp * (0.01 + 0.072 * j); pts = []
            for x in np.linspace(-1, 1, 9):
                o = c + t * x * (0.27 - 0.012 * j) * k + e * 0.035 * k * (1 if j % 2 else -1) * x; o[1] = vs[:, 1].min() + 3.0 * k; a = b.ray_cast(Vector(o), Vector((0, -1, 0)))
                if a[0] is not None:
                    n = np.array(a[1]); pts.append(np.array(a[0]) + n * (1 if n[1] > 0 else -1) * 0.030 * k)
            if len(pts) < 6:
                continue
            tv, tf = A.tubo(np.array(pts), 0.040 * k * np.array([0.55] + [1.0] * (len(pts) - 2) + [0.55]), 6, False); n0 = len(vs); pert = np.argmin(((tv[:, None] - vs[None, :n0]) ** 2).sum(2), 1)
            vs = np.concatenate([vs, tv]); q = np.concatenate([q, q[pert]]); w = np.concatenate([w, w[pert]]); F += [[i + n0 for i in f] for f in tf]; M += [3] * len(tf)
    return vs, q, w, F + [list(f) for f, _ in outras], M + [a for _, a in outras]
