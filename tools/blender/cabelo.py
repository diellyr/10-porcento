"""Cabelo curto autoral: nasce das faces do couro cabeludo (malha base CC0), com risca lateral, corte rente, penteado para trás ou calvície.

Como na barba, os fios são desenhados um a um na direção do penteado; o volume é um relevo sobre o couro cabeludo.
"""
import math

import numpy as np
from PIL import Image, ImageDraw
from scipy.interpolate import LinearNDInterpolator
from scipy.ndimage import gaussian_filter

import adornos as A
import humano as H

suave = H.suave
CENTRO = np.array([0, 7.45, 0.30]); POLO = np.array([0, 0.90, -0.43]) / math.hypot(0.90, 0.43)

# por estilo: altura da linha do cabelo (frente → nuca), espessura (topo, lado, nuca) em dm e comprimento do fio
ESTILOS = {"risca": ((7.98, 7.90, 7.26, 6.92, 6.70, 6.54), (0.27, 0.10, 0.09), 0.62), "rente": ((7.98, 7.90, 7.24, 6.96, 6.76, 6.60), (0.13, 0.065, 0.055), 0.16),
           "tras": ((8.00, 7.94, 7.26, 6.90, 6.64, 6.44), (0.22, 0.10, 0.12), 0.66), "coroa": ((7.20, 7.20, 7.18, 6.90, 6.66, 6.48), (0.10, 0.12, 0.11), 0.42), "cheio": ((7.92, 7.78, 7.16, 6.84, 6.58, 6.40), (0.40, 0.20, 0.20), 0.60)}


class Cabelo:
    """Mesma interface de `humano.Peca`: `f`, `vt`, `ft`, `ajustar(corpo)` e `textura(lado)`."""

    def __init__(self, estilo="risca", risca=0.42, volume=1.0, topete=0.0, entradas=0.0, costeleta=0.0, ondas=1.0, escala=1.0, semente=5):
        alt, self.vol, self.comp = ESTILOS[estilo]; a = np.array(alt); a[1] += entradas; a[2] += entradas * 0.4 - costeleta; a[0] += entradas * 0.25; self.alt, self.estilo, self.xr, self.topete, self.escala, self.sem, self.ondas = tuple(a), estilo, risca, topete, escala, semente, ondas
        C = H.corpo(); ih = C.ossos.index("head"); fs = [f for f, g in zip(C.f, C.g) if g == "body" and C.W[f, ih].min() > 0.5]; n = A.normais(C.v[:13380], [f for f in fs]); fs = [f for f in fs if ((C.v[f].mean(0) - CENTRO) * n[f].mean(0)).sum() > 0]
        ret = A.Retalho(len(C.v), fs); q = ret.em(C.v); ret.cortar(self.dist(q) + 0.03); q = ret.em(C.v); il = np.asarray(T_cartas(ret.f)); ret.f = [f for f, k in zip(ret.f, il) if k == np.bincount(il).argmax()]; ret.limpar(); ret.dividir(); self.ret = ret; P = self.P = ret.em(C.v); f0 = ret.f; self.f0 = f0; self.n0 = A.normais(P, f0)
        d = P - CENTRO; r = np.linalg.norm(d, axis=1); th = np.arccos(np.clip(d @ POLO / r, -1, 1)); e1 = np.array([1.0, 0, 0]); e2 = np.cross(POLO, e1); ph = np.arctan2(d @ e2, d @ e1); u = np.stack([th * np.cos(ph), th * np.sin(ph)], 1); self.uv = 0.02 + 0.96 * (u - u.min(0)) / np.ptp(u, 0)
        D = self.dist(P); self.d = D; topo = suave(P[:, 1], 7.75, 8.35); nuca = suave(-P[:, 2], 0.0, 0.45); t, l, k = self.vol; e = (t * topo + (1 - topo) * (l * (1 - nuca) + k * nuca)) * volume * suave(D, -0.03, 0.26 if estilo not in ("rente", "coroa") else 0.14)
        if estilo == "risca":                                              # sulco da risca e mais volume do lado para onde o cabelo vai
            e *= 1 - 0.80 * np.exp(-((P[:, 0] - risca) / 0.055) ** 2) * suave(P[:, 1], 7.80, 8.05) * suave(P[:, 2], -0.35, 0.10); e *= 1 + 0.25 * suave(-P[:, 0], -0.30, 0.55) * topo - 0.25 * suave(P[:, 0], risca, risca + 0.2)
        self.esp = e; self.sobe = topete * np.exp(-(((P - [0 if estilo != "risca" else -0.12, 8.05, 1.10]) / [0.62, 0.42, 0.55]) ** 2).sum(1)) * suave(D, 0.0, 0.22)
        n = len(P); self.f = self.ft = [[i + n * c for i in f] for c in range(2) for f in f0]; self.vt = np.concatenate([np.stack([self.uv[:, 0], self.uv[:, 1] / 2 + (0.5 if c == 0 else 0)], 1) for c in range(2)])

    def dist(self, q):
        """Distância (dm) até a borda do cabelo, positiva dentro."""
        d = (q[:, 1] - A.linha_cabelo(q, self.alt)) * 0.85; o = (np.hypot((q[:, 2] - 0.50) / 0.23, (q[:, 1] - 7.10) / 0.40) - 1) * 0.28; d = np.minimum(d, np.where((np.abs(q[:, 0]) > 0.6) & (q[:, 1] < 7.62), o, 9))
        if self.estilo == "coroa":                                         # calvície: só a coroa dos lados e da nuca
            lim = np.interp(np.degrees(np.arctan2(np.abs(q[:, 0]), q[:, 2] - 0.15)), [0, 55, 75, 100, 180], [6.9, 7.40, 7.72, 7.80, 7.62]); d = np.minimum((q[:, 1] - A.linha_cabelo(q, self.alt)) * 0.85, np.minimum((lim - q[:, 1]) * 0.85, np.where((np.abs(q[:, 0]) > 0.6) & (q[:, 1] < 7.62), o, 9)))
        return d

    def fluxo(self, P, n):
        """Direção do penteado em cada ponto."""
        topo = suave(n[:, 1], 0.25, 0.75)[:, None]; tras = suave(-P[:, 2], -0.05, 0.45)[:, None]; um = lambda *v: np.tile(np.array(v, float), (len(P), 1))
        if self.estilo in ("risca", "cheio"):
            s = np.where(P[:, 0] > self.xr, 1.0, -1.0); t = np.stack([s, np.zeros(len(P)), np.full(len(P), -0.42)], 1); l = um(0, -1, -0.45)
        elif self.estilo == "tras":
            t = um(0, 0.1, -1); l = um(0, -0.35, -1)
        elif self.estilo == "coroa":
            t = um(0, -0.6, -0.8); l = um(0, -0.55, -0.85)
        else:
            t = um(0, 0, 0.9); l = um(0, -1, 0.30)
        D = t * topo + (l * (1 - tras) + um(0, -1, 0) * tras) * (1 - topo); return D / np.maximum(np.linalg.norm(D, axis=1, keepdims=True), 1e-6)

    def pesos(self):
        C = H.corpo(); w = np.zeros((len(self.P) * 2, len(C.ossos))); w[:, C.ossos.index("head")] = 1; return w

    def ajustar(self, q):
        v = self.ret.em(q); n = A.normais(v, self.f0)
        for _ in range(2):
            n = H.alisar(n, self.f0, np.ones(len(v)), 6); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        return np.concatenate([v + (n * (self.esp * a + 0.016 + b)[:, None] + np.outer(self.sobe, [0, 1.0, 0.55])) * self.escala for a, b in ((1.0, 0.0), (1.03, 0.022))])

    def textura(self, lado=1024, fios=(15000, 3200)):
        """RGBA dos fios em cinza neutro (para `pintura.fios` colorir): camada densa em cima, fios soltos embaixo."""
        w, h = lado * 2, lado; g = np.random.default_rng(self.sem); px = self.uv * [w, h]; px[:, 1] = h - px[:, 1]; k = 4; tri = np.array([t for f in self.f0 for t in ([f[0], f[i], f[i + 1]] for i in range(1, len(f) - 1))])
        Y, X = np.mgrid[0:h // k, 0:w // k]; q = np.stack([X * k + k / 2, Y * k + k / 2], -1); P = np.nan_to_num(LinearNDInterpolator(px, self.P)(q), nan=99.0); d = np.nan_to_num(LinearNDInterpolator(px, self.d)(q), nan=-9.0)
        a, b, c = (self.P[tri[:, i]] for i in range(3)); E = np.stack([b - a, c - a], 1); U = np.stack([px[tri[:, 1]] - px[tri[:, 0]], px[tri[:, 2]] - px[tri[:, 0]]], 1); Gm = np.einsum("nij,nkj->nik", E, E); ok = np.abs(np.linalg.det(Gm)) > 1e-12; tri, a, b, c, E, U, Gm = (x[ok] for x in (tri, a, b, c, E, U, Gm))
        co = np.linalg.solve(Gm, np.einsum("nij,nj->ni", E, self.fluxo((a + b + c) / 3, self.n0[tri].mean(1)))[..., None])[..., 0]; du = np.einsum("ni,nij->nj", co, U); F = np.zeros((len(self.P), 2)); np.add.at(F, tri.ravel(), np.repeat(du, 3, 0)); F /= np.maximum(np.bincount(tri.ravel(), minlength=len(F)), 1)[:, None]; F = np.nan_to_num(LinearNDInterpolator(px, F)(q))
        onda = gaussian_filter(g.standard_normal((h // k, w // k)), 10); onda /= onda.std(); tufo = gaussian_filter(g.standard_normal((h // k, w // k)), 4.5); tufo /= tufo.std(); saida = np.zeros((2 * h, w, 2), np.float32); peso = np.clip((d + 0.01) / 0.05, 0, 1) ** 1.4; ys, xs = np.nonzero(peso > 0); passos = 10
        for bloco, n in enumerate(fios):
            i = g.choice(len(ys), n, p=peso[ys, xs] / peso[ys, xs].sum()); r = np.stack([xs[i], ys[i]], 1) * k + g.random((n, 2)) * k; Pr = P[ys[i], xs[i]]; nasce = np.abs(Pr[:, 0] - self.xr) if self.estilo in ("risca", "cheio") else -Pr[:, 2] if self.estilo == "tras" else -Pr[:, 1]; o = np.argsort(-nasce + 0.0 * n); r, Pr = r[o], Pr[o]; dr = d[ys[i], xs[i]][o]
            comp = self.comp * g.uniform(0.65, 1.2, n) * (0.45 + 0.55 * suave(dr, 0.0, 0.35)); cam = [r]; torto = g.normal(0, 0.07, n)
            for s in range(passos):
                j = np.clip(cam[-1] / k, 0, [w // k - 1, h // k - 1]).astype(int); f = F[j[:, 1], j[:, 0]]; t = torto + 0.20 * self.ondas * onda[j[:, 1], j[:, 0]]; cs, sn = np.cos(t), np.sin(t); cam.append(cam[-1] + np.stack([f[:, 0] * cs - f[:, 1] * sn, f[:, 0] * sn + f[:, 1] * cs], 1) * (comp / passos)[:, None])
            cam = np.stack(cam, 1); j = np.clip(r / k, 0, [w // k - 1, h // k - 1]).astype(int); tom = np.clip(0.60 + 0.10 * tufo[j[:, 1], j[:, 0]] + g.normal(0, 0.075, n), 0.25, 0.95); lum, alfa = Image.new("L", (w, h), 0), Image.new("L", (w, h), 0); dl, da = ImageDraw.Draw(lum), ImageDraw.Draw(alfa)
            for c_, t in zip(cam, tom):
                for s in range(passos):
                    l = (4 if s < 3 else 3 if s < 8 else 2) + (1 if bloco == 0 else 0); xy = [tuple(c_[s]), tuple(c_[s + 1])]; dl.line(xy, fill=int(255 * min(t * (0.60 + 0.50 * math.sin(math.pi * min((s + 1) / passos * 0.8, 1))), 1)), width=l); da.line(xy, fill=255, width=l)
            saida[bloco * h:(bloco + 1) * h, :, 0] = np.asarray(lum, np.float32) / 255; saida[bloco * h:(bloco + 1) * h, :, 1] = np.asarray(alfa, np.float32) / 255
        al, L = saida[..., 1], saida[..., 0]; dentro = np.asarray(Image.fromarray(np.float32(d)).resize((w, h), Image.BILINEAR)); al[:h][dentro > 0.10] = 1.0; cheio = gaussian_filter(L, 6) / np.maximum(gaussian_filter(np.float32(L > 0), 6), 1e-3); L = np.where(L > 0, L, cheio * 0.8); return np.stack([L, L, L, al], -1).reshape(h, 2, w // 2, 2, 4).mean((1, 3))


def T_cartas(f):
    import pintura
    return pintura.cartas(f)
