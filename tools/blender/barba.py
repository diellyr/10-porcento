"""Barba, cavanhaque e bigode autorais: nascem das faces do rosto (malha base CC0) e seguem todas as expressões.

A forma vem de um contorno traçado sobre o rosto neutro (costeleta, linha da bochecha, bigode, queixo e pescoço); os fios são
desenhados um a um, na direção do pelo. Nenhum arquivo de terceiros além da malha base.
"""
import numpy as np
from PIL import Image, ImageDraw
from scipy.interpolate import LinearNDInterpolator
from scipy.ndimage import gaussian_filter, maximum_filter
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import lsqr

import humano as H
import pintura as T

# borda de cima: ângulo em volta da cabeça (0 = frente, 90 = orelha) × altura
TOPO = np.array([[0, 6.800], [8, 6.812], [15, 6.775], [22, 6.700], [30, 6.655], [42, 6.665], [55, 6.770], [66, 6.930], [74, 7.120], [79, 7.300], [83, 7.420], [95, 7.420]])
suave = H.suave


# por estilo: volume e queda do queixo padrão, tamanho da textura, quantos fios (camada densa, camada solta) e comprimento do fio
ESTILOS = {"cheia": (1.0, 1.0, 1024, (15000, 2600), 1.0), "curta": (0.32, 0.1, 1024, (17000, 2600), 0.36), "cavanhaque": (1.0, 1.6, 512, (7000, 1100), 0.62), "bigode": (1.45, 0.0, 512, (4200, 700), 0.50)}


def partes(P, so_boca=False, estilo="cheia"):
    """Distância (dm) até a borda, positiva dentro da barba; e quanto cada ponto é bigode, queixo ou costeleta."""
    S, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]; ang = np.degrees(np.arctan2(S, z - 0.55))
    topo = (np.interp(ang, TOPO[:, 0], TOPO[:, 1]) - y) * 0.8; baixo = ((z - 0.60) * 0.62 + (y - 6.70) * 0.30) / 0.689; orelha = np.where(y > 6.78, z - 0.63, 9.0)
    meia = np.where(y > 6.612, 0.080, 0.118); boca = np.where(z > 1.2, (np.hypot(S / 0.315, (y - 6.612) / meia) - 1) * meia * 1.1, 9.0)
    d = np.minimum(np.minimum(topo, baixo), np.minimum(orelha, boca))
    if estilo == "cavanhaque":                                             # bigode ligado ao queixo, com as bochechas limpas
        d = np.minimum(d, 0.385 - S - 0.45 * np.clip(6.40 - y, 0, 1))
    if estilo == "bigode":                                                 # só acima da boca, com as pontas descendo um pouco no canto
        d = np.minimum(d, np.minimum(y - (6.632 - 0.085 * suave(S, 0.22, 0.38)), (0.425 - S) * 0.60))
    bi, co = suave(y, 6.63, 6.69) * suave(-ang, -32, -22) * (z > 1.2), suave(ang, 60, 74)
    if estilo == "curta":                                                  # contorno aparado, mais baixo na bochecha; bigode, canto da boca e costeleta ficam inteiros, numa peça só
        d = d - 0.045 * (1 - bi) * (1 - co) * (1 - suave(-np.hypot((S - 0.38) / 0.17, (y - 6.60) / 0.17), -1.4, -0.8))
    if so_boca:
        return boca
    return d, bi, suave(-y, -6.56, -6.36) * suave(-S, -0.50, -0.22) * suave(z, 0.80, 1.15), co


def pelo(P, estilo="cheia"):
    """Direção do pelo: desce e avança pela mandíbula; o bigode abre do meio para os lados; o queixo converge."""
    d, bi, qx, _ = partes(P, estilo=estilo); s = np.sign(P[..., 0]); m = np.clip(np.abs(P[..., 0]) / 0.10, 0, 1); D = np.stack([-0.45 * P[..., 0] * qx, -np.ones_like(d), np.full_like(d, 0.22)], -1)
    B = np.stack([s * m * 1.15, np.full_like(d, -0.75), -0.45 * m], -1); return D * (1 - bi[..., None]) + B * bi[..., None]


def planificar(v, tris):
    """Planificação conforme (LSCM) numa peça só, com o queixo para baixo, ajustada a 0..1 em cada eixo."""
    a, b, c = v[tris[:, 0]], v[tris[:, 1]], v[tris[:, 2]]; x = b - a; L = np.linalg.norm(x, axis=1); x = x / L[:, None]; n = np.cross(x, c - a); A = np.linalg.norm(n, axis=1); y = np.cross(n / A[:, None], x)
    q = np.stack([np.zeros(len(L)), L, ((c - a) * x).sum(1) + 1j * ((c - a) * y).sum(1)], 1); W = np.stack([q[:, 2] - q[:, 1], q[:, 0] - q[:, 2], q[:, 1] - q[:, 0]], 1) / np.sqrt(A)[:, None]
    m, k = len(tris), len(v); i = np.repeat(np.arange(m), 3); j = tris.ravel(); r, s = W.real.ravel(), W.imag.ravel(); M = coo_matrix((np.concatenate([r, -s, s, r]), (np.concatenate([i, i, i + m, i + m]), np.concatenate([j, j + k, j, j + k]))), shape=(2 * m, 2 * k)).tocsc()
    e, d = int(np.argmin(v[:, 0])), int(np.argmax(v[:, 0])); pin = [e, d, e + k, d + k]; val = np.array([0, np.ptp(v[:, 0]), 0, 0.0]); livre = np.setdiff1d(np.arange(2 * k), pin); u = np.zeros(2 * k); u[pin] = val
    u[livre] = lsqr(M[:, livre], -(M[:, pin] @ val), atol=1e-10, btol=1e-10, iter_lim=20000)[0]; u = u.reshape(2, k).T; qx = np.argmin(v[:, 1]); u[:, 1] *= 1 if u[qx, 1] < u[e, 1] else -1; return u


class Barba:
    """Mesma interface de `humano.Peca`: `f`, `vt`, `ft` e `ajustar(corpo)`. Camadas: uma densa e duas de fios soltos."""

    def __init__(self, camadas=((1.0, 0.0), (1.05, 0.02), (1.10, 0.045)), volume=None, escala=1.0, estilo="cheia", queda=None):
        C = H.corpo(); ih = C.ossos.index("head"); self.camadas, self.escala, self.estilo = camadas, escala, estilo; fs = []; e = ESTILOS[estilo]; volume = e[0] if volume is None else volume * e[0]; queda = e[1] if queda is None else queda
        for i, g in enumerate(C.g):
            f = C.f[i]
            if g != "body" or C.W[f, ih].min() < 0.25:
                continue
            q = C.v[f]; n = np.cross(q[1] - q[0], q[2] - q[0]); n /= max(np.linalg.norm(n), 1e-9); c = q.mean(0); fora = (c - [0, 6.75, 0.55]) * [1, 0.6, 1]
            if n @ fora > 0.02 and partes(q, estilo=estilo)[0].max() > -0.03 and c[2] > 0.5:
                fs.append(C.f[i])
        il = T.cartas(fs); fs = [f for f, k in zip(fs, il) if k == np.bincount(il).argmax()]                                       # só a pele de fora
        self.vj = np.unique(np.concatenate(fs)); m = -np.ones(len(C.v), int); m[self.vj] = np.arange(len(self.vj)); self.f0 = [[int(m[k]) for k in f] for f in fs]; P = self.P = C.v[self.vj]
        self.tri = np.array([t for f in self.f0 for t in ([f[0], f[1], f[2]], [f[0], f[2], f[3]])[:len(f) - 2]]); u = planificar(P, self.tri); self.dm = np.ptp(u, 0); self.uv = 0.01 + 0.98 * (u - u.min(0)) / self.dm
        n = len(P); L = len(camadas); self.f = self.ft = [[k + n * c for k in f] for c in range(L) for f in self.f0]                 # metade de cima da imagem: densa; de baixo: ralos (a 3ª camada usa os mesmos, espelhados)
        self.vt = np.concatenate([np.stack([1 - self.uv[:, 0] if c == 2 else self.uv[:, 0], self.uv[:, 1] / 2 + (0.5 if c == 0 else 0)], 1) for c in range(L)])
        d, bi, qx, co = partes(P, estilo=estilo); cheio = suave(d, -0.01, 0.17 if estilo == "cheia" else 0.10) * (0.35 + 0.65 * suave(partes(P, True), 0.0, 0.26)); self.baixo = suave(-P[:, 1], -6.50, -6.25); self.esp = volume * cheio * (0.070 + 0.015 * bi + 0.10 * qx - 0.045 * co); self.cai = volume * cheio * (0.13 * queda * qx * suave(-P[:, 1], -6.42, -6.18))
        self.solto = cheio * (1 - 0.85 * co) * (0.55 if estilo == "curta" else 1.0)                  # as camadas de fios soltos encostam na pele na borda e na costeleta

    def ajustar(self, q):
        """Posição das camadas para um corpo (qualquer personagem ou expressão)."""
        v = q[self.vj]; n = np.zeros_like(v)
        for f in self.f0:
            a = v[f]; n[f] += np.cross(a[2] - a[0], a[-1] - a[1])
        for _ in range(2):
            n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); n = H.alisar(n, self.f0, np.ones(len(v)), 5)
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        return np.concatenate([v + (n * (self.esp * k + 0.012 + extra * self.solto)[:, None] + np.outer(self.cai * k, [0, -1, 0.35])) * self.escala for k, extra in self.camadas])

    def textura(self, lado=None, fios=None, semente=3):
        """RGBA com os fios (cinza neutro, para `pintura.fios` colorir): denso na metade de cima, soltos na de baixo."""
        partes = lambda P, so_boca=False: globals()["partes"](P, so_boca, self.estilo); e = ESTILOS[self.estilo]; lado = min(lado or e[2], e[2]); fios = fios or e[3]; w, h = lado * 2, lado; g = np.random.default_rng(semente); px = self.uv * [w, h]; px[:, 1] = h - px[:, 1]; k = 4         # desenha no dobro do tamanho e reduz
        Y, X = np.mgrid[0:h // k, 0:w // k]; q = np.stack([X * k + k / 2, Y * k + k / 2], -1); P = np.nan_to_num(LinearNDInterpolator(px, self.P)(q), nan=99.0); d = partes(P)[0]; d[P[..., 0] > 90] = -9
        # direção do pelo levada para a imagem, face a face
        a, b, c = (self.P[self.tri[:, i]] for i in range(3)); E = np.stack([b - a, c - a], 1); U = np.stack([px[self.tri[:, 1]] - px[self.tri[:, 0]], px[self.tri[:, 2]] - px[self.tri[:, 0]]], 1)
        D = pelo((a + b + c) / 3, self.estilo); G = np.einsum("nij,nkj->nik", E, E); co = np.linalg.solve(G, np.einsum("nij,nj->ni", E, D)[..., None])[..., 0]; du = np.einsum("ni,nij->nj", co, U)          # px por dm
        F = np.zeros((len(self.P), 2)); np.add.at(F, self.tri.ravel(), np.repeat(du, 3, 0)); F /= np.bincount(self.tri.ravel())[:, None]; F = np.nan_to_num(LinearNDInterpolator(px, F)(q))
        onda = gaussian_filter(g.standard_normal((h // k, w // k)), 9); onda /= onda.std(); tufo = gaussian_filter(g.standard_normal((h // k, w // k)), (7, 3.5)); tufo /= tufo.std()
        saida = np.zeros((2 * h, w, 2), np.float32); peso = np.clip((d + 0.012) / 0.05, 0, 1) ** 1.5; fino = lado / 1024; ys, xs = np.nonzero(peso > 0)
        for bloco, n in enumerate(fios):
            i = g.choice(len(ys), n, p=peso[ys, xs] / peso[ys, xs].sum()); r = np.stack([xs[i], ys[i]], 1) * k + g.random((n, 2)) * k; Pr = P[ys[i], xs[i]]; _, bi, qx, cs = partes(Pr); r = r[(o := np.argsort(Pr[:, 1] - 0.25 * Pr[:, 2]))]; Pr, bi, qx, cs = Pr[o], bi[o], qx[o], cs[o]
            comp = (0.24 + 0.16 * qx - 0.02 * bi - 0.10 * cs) * g.uniform(0.7, 1.25, n) * e[4]; passos = 9; cam = [r]; torto = g.normal(0, 0.10, n)
            for s in range(passos):
                j = np.clip(cam[-1] / k, 0, [w // k - 1, h // k - 1]).astype(int); f = F[j[:, 1], j[:, 0]]; t = torto + 0.24 * onda[j[:, 1], j[:, 0]]; cs_, sn = np.cos(t), np.sin(t)
                cam.append(cam[-1] + np.stack([f[:, 0] * cs_ - f[:, 1] * sn, f[:, 0] * sn + f[:, 1] * cs_], 1) * (comp / passos)[:, None])
            cam = np.stack(cam, 1); j = np.clip(r / k, 0, [w // k - 1, h // k - 1]).astype(int); tom = np.clip(0.60 + 0.085 * tufo[j[:, 1], j[:, 0]] + g.normal(0, 0.085, n), 0.25, 0.95); lum = Image.new("L", (w, h), 0); alfa = Image.new("L", (w, h), 0); dl, da = ImageDraw.Draw(lum), ImageDraw.Draw(alfa)
            for c_, t in zip(cam, tom):
                for s in range(passos):
                    l = max(1, round(((4 if s < 3 else 3 if s < 7 else 2) + (1 if bloco == 0 else 0)) * (fino * 1.9 if fino < 1 else 1))); xy = [tuple(c_[s]), tuple(c_[s + 1])]; dl.line(xy, fill=int(255 * min(t * (0.62 + 0.50 * s / passos), 1)), width=l); da.line(xy, fill=255, width=l)
            saida[bloco * h:(bloco + 1) * h, :, 0] = np.asarray(lum, np.float32) / 255; saida[bloco * h:(bloco + 1) * h, :, 1] = np.asarray(alfa, np.float32) / 255
        ap = np.asarray(Image.fromarray(np.float32(np.where(P[..., 0] > 90, 9, partes(P, True)))).resize((w, h), Image.BILINEAR)); saida[..., 1] *= np.tile(ap > -0.030, (2, 1))                    # bigode aparado na linha do lábio
        al = saida[..., 1]; L = saida[..., 0]; cheio = gaussian_filter(L, 6) / np.maximum(gaussian_filter(al, 6), 1e-3); L = np.where(al > 0, L, cheio)                                             # cor sangra para fora do fio: a borda não escurece
        t = np.stack([L, L, L, al], -1).reshape(h, 2, w // 2, 2, 4).mean((1, 3)); self.podar(t[..., 3]); return t

    def podar(self, alfa):
        """Tira as faces em que não aparece fio nenhum."""
        A = maximum_filter(alfa, 9); n = len(alfa); ve = []
        for f in self.f:
            q = self.vt[f]; q = np.concatenate([q, (q + np.roll(q, 1, 0)) / 2, q.mean(0)[None]]); j = np.clip(np.stack([(1 - q[:, 1]) * n, q[:, 0] * n], 1).astype(int), 0, n - 1); ve.append(A[j[:, 0], j[:, 1]].max() > 0.38)
        self.f = self.ft = [f for f, k in zip(self.f, ve) if k]
