"""Sala do trono da coroação final ("Imperador"): trono capitonê com o brasão "10%", degraus de mármore, tapete, cortinas,
glória dourada, colunas e tocheiros.

    python tools/blender/sala_trono.py --saida <pasta> [--previa imagem.png]
    node tools/blender/versoes.mjs <pasta> public/jogo/3d/blender cenario-sala-trono

Medidas em metros no referencial do three.js (x direita, y para cima, z para a câmera). O estrado termina em y = ALTO, o trono fica em
x = 0 com o encosto em z = ENCOSTO. A luz indireta (oclusão) é calculada no Cycles e gravada na cor dos vértices; por isso as superfícies
grandes são subdivididas. Os nós Escabelo, Coroa e Chamas ficam separados: o jogo ajusta a altura do escabelo, desce a coroa e anima o fogo.
"""
from __future__ import annotations

import argparse
import math
import sys
import tempfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import adornos as A  # noqa: E402

ALTO, ASSENTO, ENCOSTO, FRENTE, TOMBA = 0.42, 0.56, -0.42, 0.05, 0.08
CENTRO_Z, RAIOS = -0.35, (1.22, 1.62, 2.02)
TAU = 2 * math.pi
X, Y, Z = np.eye(3)


# ───────────────────────── malhas ─────────────────────────
class Cena:
    """Junta as peças por nó e material; cada par vira um objeto."""

    def __init__(s):
        s.p = {}

    def por(s, no, mat, v, f, uv=None, rumo=None):
        """`uv` por vértice (None: projeção em caixa). `rumo`: para onde a superfície aberta deve olhar."""
        v = np.asarray(v, float); f = [list(q) for q in f]
        if rumo is not None:
            q = np.array([q[:3] for q in f]); n = np.cross(v[q[:, 1]] - v[q[:, 0]], v[q[:, 2]] - v[q[:, 0]])
            if (n @ np.asarray(rumo, float)).sum() < 0:
                f = [q[::-1] for q in f]
        s.p.setdefault((no, mat), []).append((v, f, None if uv is None else np.asarray(uv, float)))


def grade(nu, nv, fecha=False):
    m = nu if fecha else nu + 1
    return [[j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i] for j in range(nv) for i in range(nu)]


def torno(perfil, c=(0, 0, 0), n=Y, seg=40, raio=None):
    """Sólido de revolução; `raio(ângulo, altura)` multiplica o raio (caneluras, gomos)."""
    u = np.cross(n, [0.0, 0.0, 1.0] if abs(n[2]) < 0.9 else [0.0, 1.0, 0.0]); u = u / np.linalg.norm(u); w = np.cross(n, u); a = np.arange(seg) / seg * TAU; vs = []
    for r, h in perfil:
        k = r * (raio(a, h) if raio else 1); vs.append(np.asarray(c, float) + np.outer(k * np.cos(a), u) + np.outer(k * np.sin(a), w) + h * n)
    f = [[i * seg + (k + 1) % seg, i * seg + k, (i + 1) * seg + k, (i + 1) * seg + (k + 1) % seg] for i in range(len(perfil) - 1) for k in range(seg)]
    v = np.concatenate(vs); q = np.array(f); m = np.cross(v[q[:, 1]] - v[q[:, 0]], v[q[:, 3]] - v[q[:, 0]]); fora = v[q].mean(1) - np.asarray(c) - np.outer((v[q].mean(1) - np.asarray(c)) @ n, n)
    if perfil[-1][1] >= perfil[0][1] and (m * fora).sum() < 0:
        f = [k[::-1] for k in f]
    return v, f


def varrer(P, perfil, b, escala=None, fecha=False, seg_perfil_fechado=True):
    """Leva um perfil 2D (para fora, ao longo de b) por um caminho; `b` é o eixo fixo do quadro (o caminho é quase plano)."""
    P = np.asarray(P, float); t = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    if not fecha:
        t[0], t[-1] = P[1] - P[0], P[-1] - P[-2]
    t /= np.linalg.norm(t, axis=1, keepdims=True); n = np.cross(t, b); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); bb = np.cross(n, t); k = np.ones(len(P)) if escala is None else np.asarray(escala); perfil = np.asarray(perfil, float)
    v = np.concatenate([P[i] + k[i] * (np.outer(perfil[:, 0], n[i]) + np.outer(perfil[:, 1], bb[i])) for i in range(len(P))]); m = len(perfil); N = len(P)
    f = [[i * m + j, i * m + (j + 1) % m, ((i + 1) % N) * m + (j + 1) % m, ((i + 1) % N) * m + j] for i in range(N if fecha else N - 1) for j in range(m if seg_perfil_fechado else m - 1)]
    if not fecha:
        f += [list(range(m))[::-1], [(N - 1) * m + j for j in range(m)]]
    return v, f


def curva(pts, n=80):
    """Catmull-Rom centrípeta pelos pontos."""
    from scipy.interpolate import CubicSpline
    p = np.asarray(pts, float); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1) ** 0.5)]); c = CubicSpline(d, p, bc_type="natural"); q = c(np.linspace(0, d[-1], n * 8)); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); u = np.linspace(0, s[-1], n)
    return np.stack([np.interp(u, s, q[:, i]) for i in range(q.shape[1])], 1)


def bloco(c, tam, r=0.02, seg=3):
    """Caixa com cantos arredondados."""
    import bmesh
    import bpy
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=tam, verts=bm.verts); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(r, min(tam) * 0.49), segments=seg, profile=0.5, affect="EDGES"); bm.verts.index_update()
    v = np.array([p.co[:] for p in bm.verts]) + np.asarray(c); f = [[p.index for p in q.verts] for q in bm.faces]; bm.free(); del bpy; return v, f


def almofada(c, meia, e=(0.28, 0.75), nu=72, nv=24):
    """Superelipsoide: almofada de cantos arredondados."""
    a = np.arange(nu) / nu * TAU; b = np.linspace(-math.pi / 2, math.pi / 2, nv + 1); p = lambda x, k: np.sign(x) * np.abs(x) ** k
    v = np.concatenate([np.stack([meia[0] * p(np.cos(t), e[1]) * p(np.cos(a), e[0]), np.full(nu, meia[1] * p(np.sin(t), e[1])), -meia[2] * p(np.cos(t), e[1]) * p(np.sin(a), e[0])], 1) for t in b]) + np.asarray(c); return v, grade(nu, nv, True)


def esfera(c, r, nu=16, nv=10, achata=1.0):
    t = np.linspace(-math.pi / 2, math.pi / 2, nv + 1); return torno([(max(r * math.cos(k), 1e-5), r * achata * math.sin(k)) for k in t], c, Y, nu)


def voluta(c, r0, voltas, u, w, ini=0.0, decai=0.62, n=70):
    """Espiral no plano (u, w), do lado de fora para o centro."""
    a = np.linspace(0, voltas * TAU, n); r = r0 * np.exp(-a / TAU * decai * 1.6); return np.asarray(c) + np.outer(r * np.cos(a + ini), u) + np.outer(r * np.sin(a + ini), w), r / r0


def folha(base, sobe, fora, comp, larg, enrola=1.1, nu=8, nv=14, lobos=3):
    """Folha de acanto: sobe pela peça e vira a ponta para fora."""
    lado = np.cross(sobe, fora); u = np.linspace(-1, 1, nu + 1); v = np.linspace(0, 1, nv + 1); ang = enrola * v ** 2.2 * math.pi / 2; ds = comp / nv; s = np.concatenate([[0], np.cumsum(np.cos(ang[1:]) * ds)]); o = np.concatenate([[0], np.cumsum(np.sin(ang[1:]) * ds)]); P = []
    for i, t in enumerate(v):
        w = larg * (math.sin(math.pi * min(1, 0.18 + 0.82 * t)) ** 0.7) * (1 + 0.16 * math.sin(lobos * TAU * t)); nn = np.cos(ang[i]) * fora - np.sin(ang[i]) * sobe
        P.append(base + s[i] * sobe + o[i] * fora + np.outer(u * w, lado) - np.outer(np.abs(u) ** 1.6 * larg * 0.45, nn))
    return np.concatenate(P), grade(nu, nv)


def no_contorno(q, borda):
    """Pontos dentro do polígono (cruzamentos na horizontal)."""
    a, b = borda, np.roll(borda, -1, 0); y = q[:, 1:2]; cruza = (a[None, :, 1] > y) != (b[None, :, 1] > y); dy = b[:, 1] - a[:, 1]; x = a[None, :, 0] + (y - a[None, :, 1]) / np.where(np.abs(dy) < 1e-12, 1e-12, dy) * (b[:, 0] - a[:, 0]); return (cruza & (q[:, 0:1] < x)).sum(1) % 2 == 1


# ───────────────────────── texturas ─────────────────────────
def ruido(n, beta, seed, m=None):
    """Ruído repetível com espectro 1/f^beta, de 0 a 1."""
    m = m or n; g = np.random.default_rng(seed); fy, fx = np.fft.fftfreq(m)[:, None], np.fft.rfftfreq(n)[None]; f = np.hypot(fx, fy); f[0, 0] = 1; a = f ** (-beta / 2); a[0, 0] = 0
    z = np.fft.irfft2(a * np.exp(1j * TAU * g.random(f.shape)), (m, n)); z = (z - z.mean()) / z.std(); return np.clip(0.5 + z * 0.2, 0, 1)


def cor(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])


def mistura(a, b, k):
    return a + (b - a) * k[..., None]


def marmore(n, base, veio, seed, forca=1.0):
    """Mármore polido: nuvens suaves e veios finos."""
    a, b, c = ruido(n, 2.6, seed), ruido(n, 2.9, seed + 1), ruido(n, 1.2, seed + 2); v = np.exp(-np.abs(a - 0.5 + (c - 0.5) * 0.05) * 95) * 0.75 + np.exp(-np.abs(b - 0.47) * 60) * 0.4; return np.clip(mistura(base * (0.90 + 0.18 * ruido(n, 2.4, seed + 3))[..., None], veio, np.clip(v * forca, 0, 0.85)), 0, 1)


def salvar(arr, arq):
    from PIL import Image
    Image.fromarray(np.uint8(np.clip(arr, 0, 1) * 255)).save(arq); return str(arq)


def texturas(d):
    """Desenha as imagens da sala na pasta `d`."""
    from PIL import Image, ImageDraw, ImageFont
    from scipy.ndimage import gaussian_filter
    r = {}; r["marmore"] = salvar(marmore(1024, cor("#efe6d6"), cor("#b09a7c"), 5), d / "marmore.png")
    # piso: embutidos de mármore escuro, creme e latão em volta do estrado (6 m de raio)
    n = 2048; e = np.linspace(-6, 6, n); xx, yy = np.meshgrid(e, e); R, T = np.hypot(xx, yy), np.arctan2(yy, xx); esc = np.tile(marmore(1024, cor("#2a1f3d"), cor("#6b5a86"), 21, 0.8), (2, 2, 1)); cre = np.tile(marmore(1024, cor("#d9cdb8"), cor("#9c8768"), 31, 0.9), (2, 2, 1)); rox = np.tile(marmore(1024, cor("#4a2f6e"), cor("#8b74ad"), 41, 0.8), (2, 2, 1)); k = lambda a: np.clip(a * n / 12 + 0.5, 0, 1)
    P = esc.copy(); anel = np.floor((R - 3.55) / 0.62); th = T / TAU * 36 + (anel % 2) * 0.5; xad = (np.floor(th) % 2 == 0) & (R > 3.55); P = np.where(xad[..., None], esc * 1.0, rox * 0.62 + esc * 0.38)
    P = np.where((R < 3.55)[..., None], cre, P); est = np.abs(((T / TAU * 24) % 1) - 0.5) * 2; meio, larg = 2.95, 0.52; losa = 1 - np.abs(R - meio) / larg - (1 - est) * 1.0; P = mistura(P, rox, k(losa * 0.4) * (R < 3.55)); P = np.where((R < 2.36)[..., None], esc, P)
    ouro = np.zeros_like(R)
    for a, w in ((2.36, 0.022), (2.43, 0.008), (3.47, 0.008), (3.55, 0.022)):
        ouro = np.maximum(ouro, k(w - np.abs(R - a)))
    ouro = np.maximum(ouro, k(0.007 - np.abs(losa) * 0.35) * (np.abs(R - meio) < larg)); jun = np.where(R > 3.57, np.maximum(k(0.006 - np.abs(((R - 3.55) / 0.62 + 0.5) % 1 - 0.5) * 0.62), k(0.006 - np.abs((th + 0.5) % 1 - 0.5) * TAU / 36 * R)), 0); ouro = np.maximum(ouro, jun)
    P = mistura(P, cor("#d8a746"), ouro); r["piso"] = salvar(P, d / "piso.png"); rug = 0.16 + 0.10 * np.tile(ruido(1024, 2.0, 77), (2, 2)); r["piso_mr"] = salvar(np.stack([np.ones_like(R), mistura(rug[..., None], np.array([0.30]), ouro)[..., 0], ouro], 2), d / "piso_mr.png")
    # tapete: trama com losangos e barras douradas nas bordas (u = largura, v repete)
    n = 512; u = (np.arange(n) + 0.5) / n; uu, vv = np.meshgrid(u, u); los = np.abs(((uu * 6 + vv * 6) % 1) - 0.5) + np.abs(((uu * 6 - vv * 6) % 1) - 0.5); base = mistura(np.broadcast_to(cor("#7d1020"), (n, n, 3)), cor("#5c0a17"), np.clip((0.5 - los) * 8, 0, 1)); flor = np.hypot(((uu * 6 + 0.5) % 1) - 0.5, ((vv * 6 + 0.5) % 1) - 0.5); base = mistura(base, cor("#b0733a"), np.clip((0.085 - flor) * 40, 0, 1) * 0.8); b = np.minimum(uu, 1 - uu)
    for a, w in ((0.035, 0.030), (0.105, 0.010)):
        base = mistura(base, cor("#d9a441"), np.clip((w - np.abs(b - a)) * 260, 0, 1))
    base = mistura(base, cor("#5c0a17"), ((b > 0.066) & (b < 0.094)) * 0.7); base *= (0.86 + 0.28 * ruido(n, 0.2, 3))[..., None]; r["tapete"] = salvar(base, d / "tapete.png")
    # parede: treliça de losangos com o "%" no centro e pontos nos cruzamentos
    n = 1024; yy, xx = np.mgrid[0:n, 0:n] / n; a, b = (xx * 2 + yy * 2) % 1, (xx * 2 - yy * 2) % 1; tr = np.minimum(np.minimum(a, 1 - a), np.minimum(b, 1 - b)); im = Image.new("L", (n, n), 0); D = ImageDraw.Draw(im); fonte = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", 150)
    for cx in range(0, 5):
        for cy in range(0, 5):
            if (cx + cy) % 2 == 1:                                          # centro dos losangos
                for ox in (-n, 0, n):
                    for oy in (-n, 0, n):
                        x, y = cx * n / 4 + ox, cy * n / 4 + oy
                        if -200 < x < n + 200 and -200 < y < n + 200:
                            D.text((x, y), "%", font=fonte, fill=255, anchor="mm")
            else:
                for r_, v in ((30, 255), (17, 0), (9, 255)):
                    D.ellipse((cx * n / 4 - r_, cy * n / 4 - r_, cx * n / 4 + r_, cy * n / 4 + r_), fill=v)
    linhas = np.clip((0.0085 - np.abs(tr - 0.030)) * 400, 0, 1) + np.clip((0.0045 - np.abs(tr - 0.062)) * 400, 0, 1); im = Image.fromarray(np.uint8(np.maximum(np.asarray(im), np.where(np.asarray(im) > 0, 0, np.clip(linhas, 0, 1) * 255))))
    mk = gaussian_filter(np.asarray(im, np.float32) / 255, 1.2); r["parede"] = salvar(mistura(np.broadcast_to(cor("#23123f"), (n, n, 3)), cor("#47286f"), mk) * (0.93 + 0.14 * ruido(n, 0.6, 9))[..., None], d / "parede.png"); return r


# ───────────────────────── trono ─────────────────────────
def contorno_encosto(n=150):
    """Alto o bastante para o brasão passar da coroa de quem senta."""
    m = [(0.385, 0.46), (0.39, 0.95), (0.405, 1.45), (0.425, 1.71), (0.405, 1.825), (0.345, 1.88), (0.265, 1.93), (0.15, 2.025), (0.0, 2.07)]; d = curva(m, n // 2); return np.concatenate([d, (d * [-1, 1])[::-1][1:]])


def trono(c):
    b = np.array([0, ALTO, 0.0]); zc = lambda y: ENCOSTO - TOMBA * (y - ASSENTO); no = "Trono"; borda = contorno_encosto()
    # estofado capitonê do encosto
    passo = 0.0105; xs = np.arange(-0.45, 0.4501, passo); ys = np.arange(0.44, 2.10, passo); xx, yy = np.meshgrid(xs, ys); q = np.stack([xx.ravel(), yy.ravel()], 1); dentro = no_contorno(q, borda); d = np.min(np.hypot(q[:, None, 0] - borda[None, ::2, 0], q[:, None, 1] - borda[None, ::2, 1]), 1)
    sx, sy = 0.155, 0.185; a, e = q[:, 0] / sx + (q[:, 1] - 0.62) / sy, q[:, 0] / sx - (q[:, 1] - 0.62) / sy; gomo = (np.abs(np.sin(math.pi * a)) * np.abs(np.sin(math.pi * e))) ** 0.42; ra, re = np.round(a), np.round(e); bx, by = (ra + re) / 2 * sx, 0.62 + (ra - re) / 2 * sy; rb = np.hypot(q[:, 0] - bx, q[:, 1] - by)
    k = np.clip(d / 0.075, 0, 1); k = k * k * (3 - 2 * k); alt = 0.012 + 0.052 * gomo * k - 0.022 * np.exp(-(rb / 0.022) ** 2) * k; v = np.stack([q[:, 0], q[:, 1], zc(q[:, 1]) - 0.045 + alt], 1); m = len(xs); f = [t for t in ([j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i] for j in range(len(ys) - 1) for i in range(m - 1)) if dentro[t].all()]; c.por(no, "veludo", v + b, f, rumo=Z)
    bt = np.unique(np.round(np.stack([bx, by], 1)[dentro & (d > 0.06)], 4), axis=0)
    for x, y in bt:
        c.por(no, "ouro", *esfera(b + [x, y, zc(y) - 0.045 + 0.004], 0.0125, 12, 6, 1.0))
    # costas lisas e moldura entalhada
    B = np.column_stack([borda, zc(borda[:, 1])]) + b; meio = b + [0, 1.0, zc(1.0) - 0.075]; c.por(no, "veludo", np.vstack([B - [0, 0, 0.075], meio]), [[i, i + 1, len(B)] for i in range(len(B) - 1)], rumo=-Z)
    perfil = [(-0.036, -0.080), (-0.036, 0.010), (-0.028, 0.024), (-0.016, 0.018), (-0.008, 0.030), (0.004, 0.043), (0.018, 0.045), (0.030, 0.036), (0.034, 0.020), (0.046, 0.016), (0.050, 0.0), (0.050, -0.080)]
    c.por(no, "ouro", *varrer(B[::-1], perfil, Z)); per = A.reamostrar(np.vstack([B, B[::-1]]), 0.031)[0][: int(len(B) and np.linalg.norm(np.diff(B, axis=0), axis=1).sum() / 0.031)]
    for p in per[2:-1]:
        i = int(np.argmin(np.linalg.norm(B - p, axis=1))); t = B[min(i + 1, len(B) - 1)] - B[max(i - 1, 0)]; n = np.cross(t, Z); n /= np.linalg.norm(n); n = -n if n @ (p - meio) < 0 else n; c.por(no, "ouro", *esfera(p - n * 0.041 + [0, 0, 0.012], 0.0095, 8, 6))
    # pináculos nos ombros
    for s in (-1, 1):
        c.por(no, "ouro", *torno([(0.034, 0), (0.034, 0.012), (0.018, 0.022), (0.016, 0.034), (0.040, 0.056), (0.046, 0.078), (0.038, 0.105), (0.020, 0.124), (0.010, 0.134), (0.013, 0.146), (0.008, 0.160), (1e-5, 0.166)], b + [s * 0.418, 1.815, zc(1.815) - 0.02], Y, 24))
    # brasão: medalhão com o "10%", raios, volutas e folhas
    M = b + [0, 2.145, zc(2.14) + 0.012]; c.por(no, "ouro", *torno([(0.105, 0.020), (0.110, 0.034), (0.119, 0.038), (0.128, 0.034), (0.132, 0.020), (0.146, 0.014), (0.150, 0.0), (0.150, -0.05), (1e-5, -0.05)][::-1], M, Z, 64)); c.por(no, "esmalte", *torno([(0.106, 0.0205), (0.06, 0.026), (1e-5, 0.028)], M, Z, 64), rumo=Z)
    v, f = A.texto("10%", M + [0, -0.002, 0.030], X, Y, Z, 0.108, 0.007); c.por(no, "ouro", v, f)
    for i in range(28):
        a_ = i / 28 * TAU; c.por(no, "ouro", *esfera(M + 0.150 * (math.cos(a_) * X + math.sin(a_) * Y) + [0, 0, 0.002], 0.0135, 10, 6))
    tira = [(math.cos(t) * 1.0, math.sin(t) * 0.8) for t in np.arange(10) / 10 * TAU]
    for s in (-1, 1):
        haste = curva([(s * 0.10, 2.04), (s * 0.19, 2.075), (s * 0.27, 2.04), (s * 0.335, 1.975)], 36); esp, er = voluta([0, 0, 0], 0.056, 1.6, X * s, Y, -math.pi / 2, 0.8); centro = np.array([haste[-1][0], haste[-1][1] + 0.056, 0]); P = np.vstack([np.column_stack([haste, np.zeros(len(haste))]), (centro + esp)[2:]]); P[:, 2] = zc(P[:, 1]) + 0.012; r = np.concatenate([np.linspace(0.016, 0.021, len(haste)), 0.020 * er[2:] ** 0.6]); P += b; per_ = np.array(tira)
        c.por(no, "ouro", *varrer(P if s > 0 else P[::-1], per_, Z, r if s > 0 else r[::-1])); c.por(no, "ouro", *esfera(centro + b + [0, 0, zc(2.04) + 0.02], 0.017, 12, 8))
        v, f = folha(b + [s * 0.12, 2.07, zc(2.07) + 0.02], (Y * 0.55 + X * s * 0.84), Z, 0.17, 0.040, 0.9); c.por(no, "ouro", v, f, rumo=Z)
    for ang, comp, w in ((0, 0.19, 0.045), (0.62, 0.15, 0.036), (-0.62, 0.15, 0.036)):
        v, f = folha(M + 0.13 * (math.sin(ang) * X + math.cos(ang) * Y) + [0, 0, 0.0], math.sin(ang) * X + math.cos(ang) * Y, Z, comp, w, 0.8); c.por(no, "ouro", v, f, rumo=Z)
    # assento: moldura, almofada com cordão e pés
    lados = np.array([(-0.455, -0.47), (-0.455, -0.10), (-0.455, 0.02), (-0.43, 0.055), (-0.38, 0.065), (0, 0.075), (0.38, 0.065), (0.43, 0.055), (0.455, 0.02), (0.455, -0.10), (0.455, -0.47)]); L = curva(lados, 90); L3 = np.column_stack([L[:, 0], np.full(len(L), 0.345), L[:, 1]]) + b
    moldura = [(-0.05, 0.0), (0.0, 0.0), (0.010, 0.010), (0.010, 0.024), (0.0, 0.034), (-0.004, 0.050), (0.004, 0.066), (0.018, 0.078), (0.020, 0.094), (0.010, 0.106), (0.012, 0.116), (0.0, 0.124), (-0.05, 0.124)]; v, f = varrer(L3, moldura, Y); c.por(no, "ouro", v, f); c.por(no, "ouro", *bloco(b + [0, 0.40, -0.2], (0.86, 0.10, 0.50), 0.01))
    c.por(no, "veludo", *almofada(b + [0, 0.498, -0.185], (0.405, 0.066, 0.262))); t = np.arange(96) / 96 * TAU; se = lambda w: np.sign(w) * np.abs(w) ** 0.28; cord = np.stack([0.408 * se(np.cos(t)), np.full(96, 0.484), -0.185 - 0.265 * se(np.sin(t))], 1) + b; c.por(no, "ouro", *A.tubo(cord, 0.0085, 8))
    concha = b + [0, 0.388, 0.080]
    for i in range(9):
        a_ = math.pi * (i + 0.5) / 9; dirc = math.cos(a_) * X + math.sin(a_) * Y; P = concha + np.outer(np.linspace(0.012, 0.088, 10), dirc) + np.outer(np.sin(np.linspace(0, math.pi, 10)) * 0.014, Z); c.por(no, "ouro", *A.tubo(P, np.linspace(0.004, 0.0135, 10), 8, False)); c.por(no, "ouro", *esfera(P[-1], 0.0135, 10, 6))
    c.por(no, "ouro", *esfera(concha, 0.020, 14, 8))
    for s in (-1, 1):
        d2 = np.array([s, 0, 1]) / math.sqrt(2); q = curva([(0.0, 0.375), (0.034, 0.31), (0.040, 0.23), (0.018, 0.13), (0.004, 0.065), (0.010, 0.030)], 40); P = b + [s * 0.405, 0, 0.012] + np.outer(q[:, 0], d2) + np.outer(q[:, 1], Y); r = np.interp(np.linspace(0, 1, 40), [0, 0.15, 0.4, 0.7, 0.88, 1], [0.050, 0.058, 0.040, 0.025, 0.028, 0.034]); c.por(no, "ouro", *A.tubo(P, r, 16, False)); c.por(no, "ouro", *esfera(b + [s * 0.405, 0.030, 0.012] + d2 * 0.012, 0.040, 18, 10, 0.78))
        v, f = folha(P[3] + d2 * 0.05, -Y, d2, 0.15, 0.040, 0.35); c.por(no, "ouro", v, f, rumo=d2); c.por(no, "ouro", *torno([(0.030, 0), (0.034, 0.02), (0.022, 0.06), (0.036, 0.36), (0.036, 0.40)], b + [s * 0.40, 0, -0.44], Y, 16))
        # braço com voluta, almofada e balaústre
        xb = s * 0.452; bz = curva([(0.845, -0.455), (0.842, -0.30), (0.826, -0.12), (0.812, 0.02), (0.806, 0.075)], 40); esp, er = voluta([0, 0, 0], 0.052, 1.7, Y, Z, 0.0, 0.8); ce = np.array([bz[-1][0] - 0.052, bz[-1][1]]); yz = np.vstack([bz, np.column_stack([ce[0] + esp[2:, 1], ce[1] + esp[2:, 2]])]); P = np.column_stack([np.full(len(yz), xb), yz]) + b; r = np.concatenate([np.ones(len(bz)), er[2:] ** 0.55]); perf = np.array([(-0.020, -0.036), (-0.022, 0.0), (-0.020, 0.036), (-0.008, 0.042), (0.008, 0.042), (0.017, 0.036), (0.013, 0.0), (0.017, -0.036), (0.008, -0.042), (-0.008, -0.042)]); c.por(no, "ouro", *varrer(P, perf, X, r)); c.por(no, "ouro", *torno([(1e-5, -0.050), (0.012, -0.048), (0.016, -0.040), (0.016, 0.040), (0.012, 0.048), (1e-5, 0.050)], np.array([xb, *ce]) + b, X, 16))
        c.por(no, "veludo", *almofada(b + [xb, 0.862, -0.185], (0.036, 0.022, 0.165), (0.5, 0.8), 40, 12)); c.por(no, "ouro", *torno([(0.036, 0), (0.036, 0.022), (0.020, 0.036), (0.026, 0.060), (0.039, 0.105), (0.036, 0.140), (0.020, 0.200), (0.017, 0.225), (0.028, 0.245), (0.030, 0.262), (0.020, 0.278), (0.034, 0.300), (0.034, 0.330)], b + [xb, 0.466, 0.012], Y, 28))
        g = 24; uu, vv = np.meshgrid(np.linspace(0, 1, g + 1), np.linspace(0, 1, 13)); h = 0.016 * np.sin(math.pi * uu) ** 0.5 * np.sin(math.pi * vv) ** 0.5
        for lado in (-1, 1):
            c.por(no, "veludo", np.stack([xb + lado * (0.010 + h), 0.47 + vv * 0.345, -0.44 + uu * 0.42], -1).reshape(-1, 3) + b, grade(g, 12), rumo=X * lado)
        for z in (0.052,):                                                  # borla no canto da almofada
            o = b + [s * 0.36, 0.470, z + 0.022]; c.por(no, "ouro", *torno([(1e-5, 0.03), (0.010, 0.022), (0.013, 0.010), (0.009, 0.0), (0.013, -0.006), (0.019, -0.060), (0.012, -0.060), (1e-5, -0.058)][::-1], o, Y, 20, lambda a, h: 1 + (0.10 * np.sign(np.sin(a * 10)) if h < -0.004 else 0)))


def escabelo(c):
    """Apoio dos pés, 10 cm de altura nominal: o jogo estica na vertical conforme a perna de quem senta."""
    no = "Escabelo"; o = np.array([0, 0, 0.29]); c.por(no, "veludo", *almofada(o + [0, 0.078, 0], (0.31, 0.022, 0.185), (0.3, 0.8), 64, 12)); c.por(no, "ouro", *bloco(o + [0, 0.045, 0], (0.60, 0.034, 0.35), 0.012)); t = np.arange(80) / 80 * TAU; se = lambda w: np.sign(w) * np.abs(w) ** 0.3; c.por(no, "ouro", *A.tubo(np.stack([0.312 * se(np.cos(t)), np.full(80, 0.068), -0.187 * se(np.sin(t))], 1) + o, 0.006, 8))
    for x in (-1, 1):
        for z in (-1, 1):
            c.por(no, "ouro", *esfera(o + [x * 0.26, 0.018, z * 0.14], 0.022, 14, 8, 0.82))


def coroa(c):
    """Coroa aberta de oito pontas, 31 cm de boca, com pedras, pérolas e forro de veludo. Base em y = 0."""
    no = "Coroa"; n = 192; a = np.arange(n) / n * TAU; onda = (0.5 + 0.5 * np.cos(8 * a)); topo = 0.074 + 0.088 * onda ** 1.7 + 0.018 * (0.5 + 0.5 * np.cos(8 * a + math.pi)) ** 6; m = 16; raio = lambda y: 0.155 + 0.075 * np.maximum(y, 0) ** 1.35 * 2.2; V = []
    for lado, e in ((0, 0.0), (1, -0.0075)):
        for i in range(m + 1):
            y = 0.0 + topo * i / m; r = raio(y) + e; V.append(np.stack([r * np.sin(a), y, r * np.cos(a)], 1))
    V = np.concatenate(V); g = grade(n, m, True); M = (m + 1) * n; c.por(no, "ouro", V, g + [[i + M for i in q[::-1]] for q in g] + [[m * n + i, m * n + (i + 1) % n, M + m * n + (i + 1) % n, M + m * n + i] for i in range(n)])
    for y, r in ((0.004, 0.0085), (0.062, 0.0062)):
        c.por(no, "ouro", *A.aro(np.array([0, y, 0]), Y, raio(y) + 0.001, r, 96, 10))
    for i in range(96):
        t = i / 96 * TAU; c.por(no, "ouro", *esfera([math.sin(t) * (raio(0.071) + 0.003), 0.0715, math.cos(t) * (raio(0.071) + 0.003)], 0.0042, 8, 5))
    for i in range(16):
        t = i / 16 * TAU; d = np.array([math.sin(t), 0, math.cos(t)]); p = d * raio(0.033) + [0, 0.033, 0]
        if i % 2 == 0:                                                      # pedra grande sob cada ponta, com garras; pérola no alto
            w = np.cross(Y, d); q = [p + d * h + w * x * k + Y * y * k for h, k in ((0.001, 1.0), (0.0075, 0.92), (0.0125, 0.5)) for x, y in ((0.0165 * math.cos(z), 0.0195 * math.sin(z)) for z in np.arange(8) / 8 * TAU + TAU / 16)]; c.por(no, "rubi" if i % 4 == 0 else "ametista", np.vstack([q, p + d * 0.013]), [[j * 8 + k, j * 8 + (k + 1) % 8, (j + 1) * 8 + (k + 1) % 8, (j + 1) * 8 + k] for j in range(2) for k in range(8)] + [[16 + k, 16 + (k + 1) % 8, 24] for k in range(8)], rumo=d)
            v, f = A.aro(p + d * 0.0015, d, 0.0195, 0.0035, 28, 8); c.por(no, "ouro", (v - p) @ np.diag([1, 1.14, 1]) + p, f); c.por(no, "perola", *esfera(d * (raio(0.162) + 0.0) + [0, 0.173, 0], 0.0128, 18, 12)); f_ = d * (raio(0.105) + 0.002) + [0, 0.105, 0]; c.por(no, "ouro", *esfera(f_, 0.008, 12, 8))
        else:
            c.por(no, "perola", *esfera(p + d * 0.004, 0.0088, 16, 10))
    t = np.linspace(0, 1, 15); c.por(no, "veludo", *torno([(max(1e-5, 0.147 * math.cos(k * math.pi / 2) ** 0.55), 0.030 + 0.098 * math.sin(k * math.pi / 2)) for k in t], (0, 0, 0), Y, 64, lambda a_, h: 1 + 0.035 * np.cos(8 * a_) * min(1, h / 0.1)))
    c.por(no, "ouro", *esfera([0, 0.134, 0], 0.013, 16, 10))


# ───────────────────────── sala ─────────────────────────
def estrado(c):
    p = [(1e-5, ALTO)]
    for i, R in enumerate(RAIOS):
        h = ALTO - i * 0.14; p += [(r, h) for r in np.linspace(0.3 if i == 0 else RAIOS[i - 1] - 0.02, R - 0.03, 8 if i == 0 else 4)] + [(R - 0.012, h - 0.004), (R - 0.002, h - 0.014), (R, h - 0.026)]
        c.por("Sala", "ouro", *torno([(R - 0.02, h - 0.028), (R + 0.004, h - 0.030), (R + 0.009, h - 0.038), (R + 0.004, h - 0.046), (R - 0.02, h - 0.048)][::-1], (0, 0, CENTRO_Z), Y, 128)); p += [(R - 0.016, h - 0.050), (R - 0.018, h - 0.095), (R - 0.018, h - 0.14)]
    c.por("Sala", "marmore", *torno(p[::-1], (0, 0, CENTRO_Z), Y, 128), rumo=None)


def piso(c):
    r = np.concatenate([np.linspace(1.9, 3.2, 14), np.linspace(3.4, 6, 9), np.linspace(6.8, 9, 4)]); v, f = torno([(k, 0) for k in r], (0, 0, CENTRO_Z), Y, 96); c.por("Sala", "piso", v, f, np.stack([0.5 + v[:, 0] / 12, 0.5 - (v[:, 2] - CENTRO_Z) / 12], 1), Y)


def tapete(c, meia=0.50, e=0.014):
    """Desce os degraus acompanhando a borda redonda."""
    xs = np.linspace(-meia, meia, 25); linhas = []; r = 0.03
    for x in xs:
        z = lambda R: CENTRO_Z + math.sqrt(R * R - x * x); p = [(0.02, ALTO)] + [(k, ALTO) for k in np.linspace(0.15, z(RAIOS[0]) - r, 6)]
        for i, R in enumerate(RAIOS):
            h = ALTO - i * 0.14; zz = z(R); p += [(zz + r * math.sin(a), h - r + r * math.cos(a)) for a in np.linspace(0.2, math.pi / 2, 6)] + [(zz + r, h - 0.09)] + [(zz + r + 0.03 * (1 - math.cos(a)), h - 0.14 + 0.03 * (1 - math.sin(a))) for a in np.linspace(0, math.pi / 2, 5)]; prox = z(RAIOS[i + 1]) - r if i < 2 else 5.2; p += [(k, h - 0.14) for k in np.linspace(zz + r + 0.08, prox, 5 if i < 2 else 16)]
        p = np.array(p); linhas.append(np.column_stack([np.full(len(p), x), p[:, 1] + e, p[:, 0]]))
    L = np.stack(linhas, 1); m = L[:, 12]; d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(m, axis=0), axis=1))]); uv = np.stack([np.broadcast_to((xs + meia) / (2 * meia), L.shape[:2]), np.broadcast_to(d[:, None], L.shape[:2])], -1).reshape(-1, 2); v = L.reshape(-1, 3); c.por("Sala", "tapete", v, grade(24, len(d) - 1), uv, Y)
    for s in (0, -1):                                                       # beirada grossa, para o tapete não parecer papel
        q = L[:, s]; c.por("Sala", "ouro", *A.tubo(q - [0, e * 0.45, 0], 0.0075, 6, False))


def parede(c, z=-2.35):
    xs, ys = np.linspace(-7.6, 7.6, 77), np.linspace(0, 5.2, 27); xx, yy = np.meshgrid(xs, ys); v = np.stack([xx, yy, np.full_like(xx, z)], -1).reshape(-1, 3); c.por("Sala", "parede", v, grade(76, 26), v[:, :2] / 1.15, Z)
    rod = [(0.0, 0.0), (0.045, 0.0), (0.045, 0.16), (0.034, 0.18), (0.028, 0.20), (0.030, 0.215), (0.016, 0.235), (0.0, 0.24)]; c.por("Sala", "marmore", *varrer(np.array([[-7.6, 0, z], [0, 0, z], [7.6, 0, z]]), np.array(rod), Y))
    # glória: raios dourados saindo de trás do brasão
    o = np.array([0, ALTO + 2.10, z + 0.34]); n = 56
    for i in range(n):
        a = i / n * TAU + TAU / n / 2; r1 = (1.62, 1.06, 1.34, 0.98)[i % 4]; r0, w = 0.30, 0.030 if i % 2 == 0 else 0.022; d, l = math.cos(a) * X + math.sin(a) * Y, -math.sin(a) * X + math.cos(a) * Y; v = [o + d * r0 - l * w * 0.55, o + d * r0 + l * w * 0.55, o + d * r1 * 0.80 + l * w, o + d * r1 - l * 0, o + d * r1 * 0.80 - l * w, o + d * r0 + Z * 0.020, o + d * r1 * 0.80 + Z * 0.032]; c.por("Sala", "ouro", v, [[0, 5, 1], [1, 5, 6, 2], [2, 6, 3], [3, 6, 4], [4, 6, 5, 0]], rumo=Z)
    c.por("Sala", "ouro", *torno([(0.60, 0.0), (0.60, 0.030), (0.615, 0.044), (0.635, 0.044), (0.650, 0.030), (0.650, 0.0)][::-1], o - Z * 0.03, Z, 96)); c.por("Sala", "ouro", *torno([(0.30, 0.0), (0.33, 0.045), (0.36, 0.0)][::-1], o - Z * 0.01, Z, 64)); c.por("Sala", "veludo_roxo", *torno([(0.31, 0.0), (1e-5, 0.012)], o - Z * 0.01, Z, 48), rumo=Z)


def cortinas(c, z=-1.98):
    """Dois panos presos por abraçadeira, e três ondas com franja no alto."""
    nu, nv, y0, y1, ya = 150, 44, 0.03, 4.75, 1.62
    for s in (-1, 1):
        t = np.linspace(0, 1, nv + 1); yy = y1 + (y0 - y1) * t; ab = np.exp(-((yy - ya) / 0.62) ** 2); den = 1.18 + 0.10 * t + ab * 1.02; fo = 3.35 - ab * 0.18; fo = np.where(yy < ya, 3.35 - 0.18 * np.exp(-((yy - ya) / 0.35) ** 2), fo); den = np.where(yy < ya, 1.86 + (den - 1.86) * np.exp(-((yy - ya) / 0.40) ** 2) - 0.0, den); P = []
        for i in range(nv + 1):
            u = np.linspace(0, 1, nu + 1); x = den[i] + (fo[i] - den[i]) * u; am = 0.075 * (1 - 0.62 * ab[i]); P.append(np.stack([s * x, np.full(nu + 1, yy[i]) - (ab[i] if yy[i] > ya else math.exp(-((yy[i] - ya) / 0.16) ** 2)) * 0.16 * (1 - u) ** 2, z + am * (np.sin(u * TAU * 10 + 0.8 * np.sin(yy[i] * 0.9)) + 0.32 * np.sin(u * TAU * 23 + 1.7 + yy[i] * 0.5)) + 0.10 * ab[i]], 1))
        v = np.concatenate(P); c.por("Sala", "veludo_roxo", v, grade(nu, nv), rumo=Z); bor = np.array([p[0] for p in P]); c.por("Sala", "ouro", *A.tubo(bor + [0, 0, 0.012], 0.016, 8, False))
        faixa = curva([(s * 2.20, 1.56, z + 0.04), (s * 2.23, 1.50, z + 0.17), (s * 2.45, 1.49, z + 0.25), (s * 2.80, 1.56, z + 0.25), (s * 3.06, 1.66, z + 0.17), (s * 3.14, 1.70, z + 0.02)], 40); c.por("Sala", "ouro", *varrer(faixa, np.array([(-0.012, -0.055), (0.012, -0.055), (0.020, -0.03), (0.022, 0.0), (0.020, 0.03), (0.012, 0.055), (-0.012, 0.055)]), Y)); borla(c, faixa[13] + [0, -0.10, 0.04], 1.5)
    # ondas do bandô
    largs = [(-3.1, -1.05), (-1.15, 1.15), (1.05, 3.1)]
    for q, (a, b) in enumerate(largs):
        nu, nv = 72, 22; u = np.linspace(0, 1, nu + 1); P = []; frente = 0.05 if q == 1 else 0.0
        for j in range(nv + 1):
            t = j / nv; queda = (0.22 + 0.62 * t) * 4 * u * (1 - u) * 0.92 + 0.10 * t; P.append(np.stack([a + (b - a) * (u + 0.03 * math.sin(t * 3) * np.sin(TAU * u)), 4.42 - queda, z + 0.16 + frente + 0.055 * np.sin(t * TAU * 5.5) * (0.35 + 0.65 * np.sin(math.pi * u)) + 0.10 * np.sin(math.pi * u) * (0.4 + t)], 1))
        c.por("Sala", "veludo", np.concatenate(P), grade(nu, nv), rumo=Z); bo = P[-1] + [0, 0, 0.004]; n = 150; w = np.linspace(0, nu, n * 2 + 1); bx = np.stack([np.interp(w, np.arange(nu + 1), bo[:, k]) for k in range(3)], 1); c.por("Sala", "ouro", *A.tubo(bo, 0.017, 8, False)); fr = np.concatenate([bx, bx - [0, 0.105, 0] + np.stack([np.zeros(len(bx)), np.zeros(len(bx)), 0.012 * (-1.0) ** np.arange(len(bx))], 1)]); c.por("Sala", "ouro", fr, [[i, i + 1, i + 1 + len(bx), i + len(bx)] for i in range(len(bx) - 1)], rumo=Z)
    for x in (-1.1, 1.1):
        borla(c, np.array([x, 4.30, z + 0.30]), 2.2)
    c.por("Sala", "ouro", *varrer(np.array([[-7.6, 4.36, z + 0.02], [0, 4.36, z + 0.02], [7.6, 4.36, z + 0.02]]), np.array([(0, 0), (0.17, 0), (0.18, 0.03), (0.15, 0.05), (0.17, 0.09), (0.24, 0.16), (0.27, 0.20), (0.27, 0.24), (0, 0.24)]), Y))


def borla(c, o, k=1.0):
    c.por("Sala", "ouro", *torno([(1e-5, -0.20 * k), (0.030 * k, -0.20 * k), (0.026 * k, -0.10 * k), (0.017 * k, -0.045 * k), (0.021 * k, -0.034 * k), (0.030 * k, -0.018 * k), (0.026 * k, 0.0), (0.010 * k, 0.014 * k), (0.004 * k, 0.05 * k)], o, Y, 28, lambda a, h: 1 + (0.09 * np.cos(a * 14) if h < -0.05 * k else 0)))


def coluna(c, x, z, alt=4.10, R=0.235):
    o = np.array([x, 0, z]); c.por("Sala", "marmore", *bloco(o + [0, 0.07, 0], (0.74, 0.14, 0.74), 0.012)); c.por("Sala", "marmore", *torno([(0.35, 0.14), (0.365, 0.165), (0.365, 0.195), (0.35, 0.22), (0.315, 0.23), (0.30, 0.25), (0.31, 0.27), (0.325, 0.285), (0.32, 0.31), (0.29, 0.325), (0.27, 0.33)], o, Y, 64)); c.por("Sala", "ouro", *torno([(0.27, 0.325), (0.275, 0.332), (0.275, 0.345), (0.25, 0.352)], o, Y, 64))
    ys = np.linspace(0.34, alt - 0.62, 26); fuste = [(R * (1 - 0.13 * ((y - 0.34) / (alt - 0.96)) ** 1.8), y) for y in ys]; can = lambda a, h: 1 - 0.060 * np.clip(np.abs(np.sin(a * 10)) ** 0.7 * 1.25 - 0.16, 0, 1) * min(1, (h - 0.34) * 9, (alt - 0.62 - h) * 9 + 0.0); c.por("Sala", "marmore", *torno(fuste, o, Y, 160, can))
    b = alt - 0.62; r = R * 0.87; c.por("Sala", "ouro", *torno([(r - 0.01, b - 0.02), (r + 0.022, b - 0.012), (r + 0.030, b + 0.006), (r + 0.022, b + 0.024), (r + 0.002, b + 0.030), (r + 0.012, b + 0.20), (r + 0.05, b + 0.33), (r + 0.10, b + 0.40), (r + 0.10, b + 0.42), (1e-5, b + 0.42)], o, Y, 48))
    for k, (n, h, comp, w, inc) in enumerate(((10, 0.03, 0.24, 0.078, 1.15), (10, 0.12, 0.29, 0.075, 1.2))):
        for i in range(n):
            a = (i + 0.5 * k) / n * TAU; d = np.array([math.cos(a), 0, math.sin(a)]); v, f = folha(o + d * (r + 0.016 + 0.012 * k) + [0, b + h, 0], Y, d, comp, w, inc); c.por("Sala", "ouro", v, f, rumo=d)
    for i in range(4):
        a = (i + 0.5) / 4 * TAU; d = np.array([math.cos(a), 0, math.sin(a)]); esp, er = voluta(o + d * (r + 0.13) + [0, b + 0.345, 0], 0.062, 1.5, d, Y, math.pi / 2, 0.8); c.por("Sala", "ouro", *A.tubo(esp, 0.018 * er ** 0.6, 8, False))
    c.por("Sala", "marmore", *bloco(o + [0, b + 0.46, 0], (0.70, 0.08, 0.70), 0.014)); c.por("Sala", "ouro", *bloco(o + [0, b + 0.52, 0], (0.76, 0.045, 0.76), 0.010))


def tocheiro(c, x, z, y0):
    o = np.array([x, y0, z]); c.por("Sala", "ouro", *torno([(0.19, 0), (0.19, 0.03), (0.165, 0.045), (0.10, 0.06), (0.055, 0.09), (0.040, 0.13), (0.052, 0.17), (0.040, 0.21), (0.024, 0.25), (0.021, 0.60), (0.030, 0.64), (0.042, 0.68), (0.030, 0.72), (0.021, 0.76), (0.019, 1.16), (0.028, 1.19), (0.038, 1.225), (0.028, 1.26), (0.045, 1.285), (0.115, 1.33), (0.165, 1.40), (0.180, 1.465), (0.172, 1.468), (0.150, 1.41), (0.06, 1.36), (1e-5, 1.35)], o, Y, 40))
    for i in range(12):
        a = i / 12 * TAU; d = np.array([math.cos(a), 0, math.sin(a)]); v, f = folha(o + d * 0.075 + [0, 1.292, 0], Y * 0.62 + d * 0.78, d * 0.62 - Y * 0.78, 0.15, 0.030, 0.55); c.por("Sala", "ouro", v, f, rumo=-Y + d)
    for k, (dx, dz, h, r) in enumerate(((0, 0, 0.36, 0.085), (0.06, 0.03, 0.24, 0.055), (-0.055, 0.045, 0.26, 0.055), (0.005, -0.065, 0.28, 0.055))):   # línguas de fogo
        t = np.linspace(0, 1, 13); p = []; seg = 14; a = np.arange(seg) / seg * TAU
        for q in t:
            rr = r * (math.sin(math.pi * q ** 0.62) ** 0.9 + 0.02) * (1 - 0.35 * q); cx = o + [dx + 0.035 * math.sin(q * 4 + k * 2) * q, 1.375 + h * q, dz + 0.03 * math.cos(q * 3.4 + k) * q]; p.append(cx + np.stack([rr * np.cos(a), np.zeros(seg), rr * np.sin(a)], 1))
        c.por("Chamas", "fogo", np.concatenate(p), [f_[::-1] for f_ in grade(seg, 12, True)], np.stack([np.tile(a / TAU, 13), np.repeat(t, seg)], 1))


# ───────────────────────── montagem ─────────────────────────
def materiais(tex):
    import bonecos as B
    import bpy
    h = lambda x: tuple(cor(x)); m = {"ouro": B.material("ouro", h("#e3ad4a"), 0.27, 1.0), "veludo": B.material("veludo", h("#7a0e20"), 0.78), "veludo_roxo": B.material("veludo_roxo", h("#3a1a6b"), 0.82), "marmore": B.material("marmore", rug=0.24, tex=tex["marmore"]), "tapete": B.material("tapete", rug=0.95, tex=tex["tapete"]),
                                  "parede": B.material("parede", rug=0.72, tex=tex["parede"]), "piso": B.material("piso", rug=0.2, tex=tex["piso"]), "esmalte": B.material("esmalte", h("#2b1056"), 0.12), "rubi": B.material("rubi", h("#c40d2c"), 0.05), "ametista": B.material("ametista", h("#6a22c4"), 0.05), "perola": B.material("perola", h("#f4ecdf"), 0.18), "fogo": B.material("fogo", h("#ffb14a"), 0.9)}
    for k, c, f in (("veludo", (1.0, 0.30, 0.28, 1), 0.35), ("veludo_roxo", (0.50, 0.30, 0.95, 1), 0.30)):
        b = m[k].node_tree.nodes["Principled BSDF"]; b.inputs["Sheen Weight"].default_value = f; b.inputs["Sheen Roughness"].default_value = 0.42; b.inputs["Sheen Tint"].default_value = c
    for k in ("marmore", "esmalte", "rubi", "ametista", "perola", "piso"):
        b = m[k].node_tree.nodes["Principled BSDF"]; b.inputs["Coat Weight"].default_value = 0.6; b.inputs["Coat Roughness"].default_value = 0.08
    b = m["fogo"].node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (1.0, 0.36, 0.06, 1); b.inputs["Emission Strength"].default_value = 4.0
    nt = m["piso"].node_tree; b = nt.nodes["Principled BSDF"]; n = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(tex["piso_mr"]); n.image.colorspace_settings.name = "Non-Color"; s = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(n.outputs["Color"], s.inputs["Color"]); nt.links.new(s.outputs["Green"], b.inputs["Roughness"]); nt.links.new(s.outputs["Blue"], b.inputs["Metallic"])
    for k in ("veludo", "veludo_roxo", "ouro"):
        m[k].use_backface_culling = False
    return m


def montar(c, mats):
    """Cria os objetos: um por nó e material, com quinas vivas marcadas e UV em caixa onde não há desenho próprio."""
    import bmesh
    import bpy
    nos, objs = {}, []
    for no in dict.fromkeys(k[0] for k in c.p):
        nos[no] = bpy.data.objects.new(no, None); bpy.context.scene.collection.objects.link(nos[no])
    for (no, mat), partes in c.p.items():
        V = np.concatenate([p[0] for p in partes]); F, U = [], []; o = 0
        for v, f, uv in partes:
            for q in f:
                F.append([i + o for i in q])
                if uv is not None:
                    U.append(uv[q])
                else:
                    n = np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]]); e = int(np.argmax(np.abs(n))); U.append(v[q][:, [(2, 1), (0, 2), (0, 1)][e]] / 1.6)
            o += len(v)
        me = bpy.data.meshes.new(f"{no}_{mat}"); me.from_pydata(np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1).tolist(), [], F); ul = me.uv_layers.new(name="UVMap"); ul.data.foreach_set("uv", np.concatenate(U).astype(np.float32).ravel()); me.materials.append(mats[mat])
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6); bm.to_mesh(me); bm.free(); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(38)); ob = bpy.data.objects.new(f"{no}_{mat}", me); bpy.context.scene.collection.objects.link(ob); ob.parent = nos[no]; objs.append(ob)
    return nos, objs


def assar(objs, nos, amostras=48, alcance=0.9):
    """Oclusão de ambiente na cor dos vértices. As peças que se mexem são assadas longe da sala."""
    import bpy
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = amostras; w = bpy.data.worlds.new("w"); sc.world = w; w.light_settings.distance = alcance; nos["Coroa"].location = (30, 0, 0); nos["Escabelo"].location = (0, 0, ALTO); esconde = [o for o in objs if o.name.startswith("Chamas")]
    for o in esconde:
        o.hide_render = True
    for o in objs:
        if o in esconde:
            continue
        a = o.data.color_attributes.new("ao", "BYTE_COLOR", "POINT"); o.data.color_attributes.active_color = a; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type="AO", target="VERTEX_COLORS")
        n = len(o.data.vertices); k = np.empty(n * 4, np.float32); a.data.foreach_get("color", k); k = k.reshape(-1, 4); v = 0.16 + 0.84 * np.clip(k[:, 0], 0, 1) ** 0.9; k[:, :3] = v[:, None]; k[:, 3] = 1; a.data.foreach_set("color", k.ravel()); print(f"  {o.name}: {n} vértices, oclusão média {v.mean():.2f}")
    for o in esconde:
        o.hide_render = False
    nos["Coroa"].location = (0, 0, 0); nos["Escabelo"].location = (0, 0, 0)


def previa(arq, amostras=40):
    """Render de conferência no enquadramento do jogo."""
    import bpy
    from mathutils import Vector
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = amostras; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 1280, 720; sc.view_settings.view_transform = "AgX"; w = bpy.data.worlds.new("p"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.30, 0.24, 0.34, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.35; sc.world = w; novos = []

    def alvo(o, p):
        o.rotation_euler = (Vector(p) - o.location).to_track_quat("-Z", "Y").to_euler()
    cd = bpy.data.cameras.new("cam"); cd.sensor_fit = "VERTICAL"; cd.angle = math.radians(32); cam = bpy.data.objects.new("cam", cd); cam.location = (0.55, -5.6, 2.35); sc.collection.objects.link(cam); alvo(cam, (0, 0, 1.55)); sc.camera = cam; novos.append(cam)
    for p, e, co, t in (((-2.8, -4.2, 4.8), 420, (1, 0.84, 0.62), 1.2), ((3.4, -3.2, 2.6), 90, (0.66, 0.72, 1), 2.0), ((0, 1.4, 4.4), 160, (1, 0.7, 0.45), 1.6), ((-1.62, 0.55, 2.2), 25, (1, 0.5, 0.2), 0.3), ((1.62, 0.55, 2.2), 25, (1, 0.5, 0.2), 0.3)):
        ld = bpy.data.lights.new("l", "AREA"); ld.energy, ld.color, ld.size = e, co, t; lo = bpy.data.objects.new("l", ld); lo.location = p; sc.collection.objects.link(lo); alvo(lo, (0, 0, 1.2)); novos.append(lo)
    k = bpy.data.objects.get("Coroa"); e = bpy.data.objects.get("Escabelo"); k.location = (0, 0.18, ALTO + ASSENTO + 0.02); e.location = (0, 0, ALTO); sc.render.filepath = str(arq); bpy.ops.render.render(write_still=True); k.location = (0, 0, 0); e.location = (0, 0, 0)
    for o in novos:
        bpy.data.objects.remove(o, do_unlink=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--saida", default="."); ap.add_argument("--previa"); ap.add_argument("--sem-luz", action="store_true"); a = ap.parse_args()
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); c = Cena(); trono(c); escabelo(c); coroa(c); estrado(c); piso(c); tapete(c); parede(c); cortinas(c)
    for s_ in (-1, 1):
        coluna(c, s_ * 2.55, -1.35); tocheiro(c, s_ * 1.72, -0.35, ALTO - 0.28)
    with tempfile.TemporaryDirectory() as tmp:
        nos_, objs_ = montar(c, materiais(texturas(Path(tmp)))); print("sala do trono:", {o.name: len(o.data.polygons) for o in objs_})
        if not a.sem_luz:
            assar(objs_, nos_)
        if a.previa:
            previa(a.previa)
        s = Path(a.saida); s.mkdir(parents=True, exist_ok=True); arq = s / "cenario-sala-trono.glb"; bpy.ops.object.select_all(action="SELECT")
        bpy.ops.export_scene.gltf(filepath=str(arq), export_format="GLB", use_selection=True, export_yup=True, export_apply=False, export_animations=False, export_vertex_color="ACTIVE", export_image_format="AUTO", export_cameras=False, export_lights=False); print(arq, arq.stat().st_size // 1024, "KB")
