"""Árvores, arbustos e cercas vivas: cachos de folhas (textura "ramo", recortada pelo jogo) em volta de um miolo escuro; pétalas são losangos. Origem no chão."""
from __future__ import annotations

import math

import numpy as np

from malha import TAU, curva, hexa, lin

VERDES = ("#4f7a34", "#5f8c3a", "#3f6a30", "#739a44")
IPE = ("#e8b21c", "#f0c43a", "#d99a14", "#c9b03a")
ROXO = ("#8a5fb0", "#a57ac8", "#744a98", "#b590d2")
FLOR = ("#e05a8a", "#f07aa4", "#c8407a", "#f2a0bc")
LEVE = False                                                                        # jardim visto de longe: miolo e troncos com menos faces


def _ruido(d, k, f=2.3):
    """Ondulação suave e repetível, para a copa não virar uma bola."""
    return 0.5 * np.sin(d[:, 0] * f + k) * np.cos(d[:, 2] * f * 1.3 + k * 2.1) + 0.35 * np.sin(d[:, 1] * f * 1.7 + k * 1.3) + 0.25 * np.sin(d[:, 0] * f * 2.9 + d[:, 2] * f * 2.2 + k * 0.7)


def _losangos(s, p, fora, tam, cores, claro, larg=0.62, dobra=0.16, cai=0.25, asp=0.6, solta=0.55):
    """Uma folha por ponto `p`, virada para `fora`; `claro`: multiplicador de cor por folha."""
    g = s.g; n = len(p); q = fora + g.normal(0, solta, (n, 3)); q /= np.linalg.norm(q, axis=1, keepdims=True); a = g.normal(0, 1, (n, 3)); a[:, 1] -= 0.8; a -= q * (a * q).sum(1, keepdims=True); a /= np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-6); b = np.cross(q, a)
    L = (tam * g.uniform(0.7, 1.25, n))[:, None]; v = np.stack([p - a * L * 0.5, p + b * L * larg * 0.5 + q * L * dobra, p + a * L * 0.5 - q * L * cai, p - b * L * larg * 0.5 + q * L * dobra], 1); f = np.arange(n)[:, None] * 4; t = np.concatenate([f + (0, 1, 2), f + (0, 2, 3)])
    fn = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]); vira = (fn * q).sum(1) < 0; v[vira] = v[vira][:, (0, 3, 2, 1)]; nn = fora * 0.62 + q * 0.38; nn /= np.linalg.norm(nn, axis=1, keepdims=True)
    pal = np.array([lin(hexa(c.lstrip("#"))) for c in cores]); c = pal[g.integers(0, len(pal), n)] * (claro * g.uniform(0.78, 1.22, n))[:, None]; s.peca(f"liso#ffffff~{asp}", v.reshape(-1, 3), t, np.repeat(nn, 4, 0), cor=np.clip(np.repeat(c, 4, 0) / 0.8, 0, 1)); return s


def _ramos(s, p, fora, lado, cores, claro, solta=0.42, cai=0.16, asp=0.62):
    """Um cacho de folhas por ponto `p`: quadrado de `lado` metros, virado para `fora`, com as pontas caídas."""
    g = s.g; n = len(p); q = fora + g.normal(0, solta, (n, 3)); q /= np.linalg.norm(q, axis=1, keepdims=True); a = g.normal(0, 1, (n, 3)); a -= q * (a * q).sum(1, keepdims=True); a /= np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-6); b = np.cross(q, a)
    L = (lado * g.uniform(0.78, 1.22, n))[:, None] * 0.5; v = np.stack([p - (a + b) * L, p + (a - b) * L - q * L * cai, p + (a + b) * L, p + (b - a) * L - q * L * cai], 1); f = np.arange(n)[:, None] * 4; t = np.concatenate([f + (0, 1, 2), f + (0, 2, 3)]); nn = fora * 0.6 + q * 0.4; nn /= np.linalg.norm(nn, axis=1, keepdims=True)
    pal = np.array([lin(hexa(c.lstrip("#"))) for c in cores]); c = pal[g.integers(0, len(pal), n)] * (claro * g.uniform(0.80, 1.24, n))[:, None]; s.peca(f"ramo#ffffff~{asp}", v.reshape(-1, 3), t, np.repeat(nn, 4, 0), np.tile([[0.0, 0.0], [1, 0], [1, 1], [0, 1]], (n, 1)), cor=np.clip(np.repeat(c, 4, 0) / 0.8, 0, 1)); return s


def _bola(n):
    k = np.arange(n) + 0.5; y = 1 - 2 * k / n; r = np.sqrt(1 - y * y); a = k * 2.399963; return np.stack([r * np.cos(a), y, r * np.sin(a)], 1)


def moita(s, c, r, n, tam, cores=VERDES, chao=-0.75, irregular=0.13, miolo=True):
    """`n` cachos de `tam` metros em torno de `c`, raios `r` = (x, y, z); `chao`: corta por baixo (−1 a 1)."""
    g = s.g; r = np.asarray(r, float); c = np.asarray(c, float); k = float(g.uniform(0, 9)); d = _bola(int(n * 2 / (1 - chao))) + g.normal(0, 0.05, (int(n * 2 / (1 - chao)), 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); d = d[d[:, 1] > chao]
    q = (1 + irregular * _ruido(d, k)) * g.uniform(0.84, 1.03, len(d)); fora = d / r; fora /= np.linalg.norm(fora, axis=1, keepdims=True); _ramos(s, c + d * r * q[:, None], fora, tam, cores, 0.66 + 0.46 * (d[:, 1] * 0.5 + 0.5))
    if miolo:
        _nucleo(s, c, r * 0.88, k, irregular, cores)
    return s


def _nucleo(s, c, r, k, irregular, cores):
    seg, an = (9, 6) if LEVE else (16, 9); t = np.radians(np.linspace(-90, 90, an)); a = np.arange(seg) / seg * TAU; d = np.stack([np.outer(np.cos(t), np.cos(a)), np.repeat(np.sin(t)[:, None], seg, 1), np.outer(np.cos(t), np.sin(a))], 2).reshape(-1, 3); v = c + d * r * (1 + irregular * _ruido(d, k))[:, None]
    f = [[i * seg + j, (i + 1) * seg + j, (i + 1) * seg + (j + 1) % seg, i * seg + (j + 1) % seg] for i in range(an - 1) for j in range(seg)]; esc = lin(hexa(cores[0].lstrip("#"))) * 0.42; s.peca("liso#ffffff~.95", v, f, cor=np.tile(esc / 0.8, (len(v), 1)), ang=80)


def arbusto(s, x, z, r=0.34, h=0.62, y=0.0, cores=VERDES, n=None, flores=0, tam=0.19):
    """Arbusto baixo e cheio; `flores`: quantas, na cor de FLOR."""
    ry = h / 2; moita(s, (x, y + ry * 0.94, z), (r, ry, r), n or int(150 * r / 0.34), tam, cores, -0.8, 0.12)
    if flores:
        d = _bola(flores * 2); d = d[d[:, 1] > -0.15] + s.g.normal(0, 0.12, (int((d[:, 1] > -0.15).sum()), 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); _losangos(s, np.array([x, y + ry * 0.94, z]) + d * (r * 1.08, ry * 1.08, r * 1.08), d, 0.062 if tam < 0.2 else 0.085, FLOR, np.ones(len(d)), larg=0.95, solta=0.25)
    return s


def cerca_viva(s, a, b, h=0.7, d=0.42, y=0.0, cores=VERDES, dens=130, tam=0.17):
    """Cerca viva podada do ponto `a` ao `b` (x, z); `dens`: cachos por m²."""
    g = s.g; a, b = np.asarray(a, float), np.asarray(b, float); L = float(np.linalg.norm(b - a)); u = (b - a) / L; ry = math.atan2(-u[1], u[0])
    with s.em((a[0] + b[0]) / 2, y, (a[1] + b[1]) / 2, ry):
        s.caixa("liso#26361a~.95", (0, 0, 0), (L - 0.05, h - 0.05, d - 0.05), 0.03, mapa=False); P, F = [], []
        for o, ex, ey, w, k in (((0, h, 0), (1, 0, 0), (0, 0, 1), L, d), ((0, h / 2, d / 2), (1, 0, 0), (0, 1, 0), L, h), ((0, h / 2, -d / 2), (1, 0, 0), (0, 1, 0), L, h), ((L / 2, h / 2, 0), (0, 0, 1), (0, 1, 0), d, h), ((-L / 2, h / 2, 0), (0, 0, 1), (0, 1, 0), d, h)):
            m = max(4, int(w * k * dens)); n = np.asarray(o, float) * (0, 0, 0) + np.cross(ex, ey); n = n * (1 if n @ np.asarray(o, float) >= 0 else -1); q = np.asarray(o, float) + np.outer(g.uniform(-0.5, 0.5, m) * w, ex) + np.outer(g.uniform(-0.5, 0.5, m) * k, ey) + np.outer(g.uniform(-0.03, 0.012, m), n); P.append(q); F.append(np.tile(n, (m, 1)))
        P, F = np.concatenate(P), np.concatenate(F); _ramos(s, P, F, tam, cores, 0.62 + 0.48 * np.clip(P[:, 1] / h, 0, 1), solta=0.34)
    return s


def tronco(s, pts, r0, r1, mat="concreto#7a6550~.95", seg=9):
    seg = min(seg, 7 if r0 > 0.05 else 4) if LEVE else seg; c = curva(pts, 5 if LEVE else 9); k = np.linspace(0, 1, len(c)); s.tubo(mat, c, r0 + (r1 - r0) * k + r0 * 0.55 * np.maximum(0, 1 - k * 7) ** 2, seg); return c


def arvore(s, x=0, z=0, h=4.4, copa=1.5, cores=VERDES, n=700, tam=0.42, y=0.0, massas=7):
    """Árvore de copa larga: tronco, galhos e massas de folhas."""
    g = s.g
    with s.em(x, y, z, float(g.uniform(0, TAU))):
        th = h * 0.42; c = tronco(s, [(0, 0, 0), (0.05 * h * 0.4, th * 0.5, 0.03), (0.02, th, -0.03)], 0.055 * h * 0.62, 0.036 * h * 0.62); topo = c[-1]; C = [(topo + (0, h - th - copa * 0.62, 0), (copa * 0.74, copa * 0.62, copa * 0.74))]
        for i in range(massas - 1):
            a = i / (massas - 1) * TAU + g.uniform(-0.25, 0.25); q = copa * g.uniform(0.52, 0.66); C.append((topo + (math.cos(a) * q, (h - th) * g.uniform(0.18, 0.42), math.sin(a) * q), (copa * g.uniform(0.44, 0.56), copa * g.uniform(0.36, 0.46), copa * g.uniform(0.44, 0.56))))
        for p, r in C[1:]:
            tronco(s, [topo - (0, th * 0.12, 0), (topo + p) / 2 + (0, -0.12, 0), p], 0.018 * h * 0.62, 0.008 * h * 0.62, seg=6)
        tot = sum(r[0] * r[1] for _, r in C)
        for p, r in C:
            moita(s, p, r, int(n * r[0] * r[1] / tot), tam, cores, -0.85, 0.16)
    return s


def palmeira(s, x=0, z=0, h=5.2, y=0.0, folhas=15, comp=1.75, cores=("#5a8238", "#6d9742", "#486f30")):
    """Palmeira imperial: estipe claro, capitel verde e folhas pendentes com franja."""
    g = s.g
    with s.em(x, y, z, float(g.uniform(0, TAU))):
        r = 0.17; s.torno("concreto#b3a894~.85", (0, 0, 0), [(0, 0), (r * 1.55, 0), (r * 1.35, 0.12), (r * 1.0, 0.45), (r * 1.18, h * 0.38), (r * 0.92, h * 0.78), (r * 0.80, h * 0.80), (0, h * 0.80)], 14, raio=lambda a, k: np.full(len(a), 1 + 0.018 * math.sin(k * 42)))
        s.torno("liso#6f8f42~.45", (0, h * 0.79, 0), [(0, 0), (r * 0.86, 0), (r * 0.94, h * 0.05), (r * 0.62, h * 0.17), (r * 0.25, h * 0.20), (0, h * 0.20)], 12); topo = np.array([0, h * 0.965, 0]); pal = np.array([lin(hexa(c.lstrip("#"))) for c in cores])
        for i in range(folhas):
            a = i * 2.399963; ergue = 1.15 - 1.35 * (i / (folhas - 1)); d = np.array([math.cos(a), 0, math.sin(a)]); lado = np.array([-d[2], 0, d[0]]); L = comp * g.uniform(0.88, 1.08); t = np.linspace(0, 1, 12); esp = topo + d * (L * np.sin(t * 1.25) / 1.0)[:, None] * 0.98 + np.outer(L * (ergue * t - 1.05 * t * t), (0, 1, 0)); s.tubo("liso#7f9450~.6", esp, 0.014 * (1 - t * 0.8), 4)
            P, N = [], []
            for k in range(1, 12):
                for m in (0.0, 0.5):
                    if k == 11 and m:
                        continue
                    p = esp[k] * (1 - m) + esp[min(k + 1, 11)] * m; tg = esp[min(k + 1, 11)] - esp[k - 1]; tg /= np.linalg.norm(tg); cima = np.cross(lado, tg); cima *= 1 if cima[1] > 0 else -1; w = comp * 0.24 * math.sin(math.pi * min(0.97, (k + m) / 11.6) ** 0.75) + 0.05
                    for q in (-1, 1):
                        dir_ = lado * q * 0.86 + tg * 0.42 - np.array([0, 0.34, 0]); dir_ /= np.linalg.norm(dir_); b = np.cross(cima, dir_) * 0.036; A = [p - b, p + b, p + dir_ * w + b * 0.1, p + dir_ * w - b * 0.1]; n_ = np.cross(A[1] - A[0], A[2] - A[0]); A = A if n_ @ cima > 0 else A[::-1]; P.append(A); N.append(np.tile(cima * 0.8 + lado * q * 0.3, (4, 1)))
            v = np.concatenate(P); n = np.concatenate(N); n /= np.linalg.norm(n, axis=1, keepdims=True); f = [[j * 4, j * 4 + 1, j * 4 + 2, j * 4 + 3] for j in range(len(P))]; c = np.repeat(pal[g.integers(0, len(pal), len(P))] * g.uniform(0.75, 1.15, (len(P), 1)), 4, 0) / 0.8
            s.peca("liso#ffffff~.55", v, f, n, cor=np.clip(c, 0, 1)); s.peca("liso#ffffff~.7", v, [q[::-1] for q in f], -n, cor=np.clip(c * 0.55, 0, 1))
    return s
