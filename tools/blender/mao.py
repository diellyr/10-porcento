"""Mão do jogador com a caneta (cena da decisão): pele, manga e proporções são as do próprio avatar.

A pega é resolvida por mínimos quadrados sobre a mão da malha base: as polpas do indicador e do polegar e o lado do dedo médio encostam na
caneta, que descansa na raiz do indicador; o mínimo e a base da palma apoiam na mesa; dedo não atravessa dedo. Nada é posto "no olho".

Saída: GLB com a ponta da pena na origem, a mesa em y = 0 e o antebraço vindo da direita e de baixo da tela (+x, +z), medidas em palmos
da mão (1 = do punho aos nós dos dedos), com duas formas: "puxa" e "estica" (os dedos recolhem ou esticam a caneta; a mão fica parada).

    BASE_HUMANA=… python mao.py av1 --saida pasta
"""
import argparse
import math
import tempfile
from pathlib import Path

import numpy as np

import humano as H

DEDOS = ("index", "middle", "ring", "pinky"); CINCO = ("thumb", *DEDOS)
un = lambda a: np.asarray(a, float) / np.linalg.norm(a)
RAIO = 0.050                                                                # raio da caneta onde os dedos seguram (dm)


def giro(a, t):
    """Rotação de t radianos em torno do eixo unitário a."""
    x, y, z = a; c, s = math.cos(t), math.sin(t); d = 1 - c
    return np.array([[c + x * x * d, x * y * d - z * s, x * z * d + y * s], [y * x * d + z * s, c + y * y * d, y * z * d - x * s], [z * x * d - y * s, z * y * d + x * s, c + z * z * d]])


def giro3(r):
    t = np.linalg.norm(r); return giro(r / t, t) if t > 1e-9 else np.eye(3)


def em(o, R):
    """Gira em torno do ponto o (matriz 4×4)."""
    M = np.eye(4); M[:3, :3] = R; M[:3, 3] = o - R @ o; return M


ap = lambda M, v: v @ M[:3, :3].T + M[:3, 3]


class Mao:
    """A mão direita do corpo p: juntas, eixos de dobra, unhas, raios e pontos de contato medidos na malha."""

    def __init__(s, C, p):
        s.C, s.p = C, p; s.J = J = H.juntas(p); s.W = C.W; o = {k: i for i, k in enumerate(C.ossos)}; s.o = o; s.punho = J["hand_r"][0]
        nos = np.mean([J[f"{d}_01_r"][0] for d in DEDOS], 0); s.L = np.linalg.norm(nos - s.punho); s.F = un(nos - s.punho); X = J["index_01_r"][0] - J["pinky_01_r"][0]; s.X = un(X - s.F * (X @ s.F)); s.Y = np.cross(s.F, s.X)
        s.f = np.array([f for f, g in zip(C.f, C.g) if g == "body"]); q = p[s.f]; a = np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]); s.area = np.linalg.norm(a, axis=1); s.nf = a / np.maximum(s.area, 1e-12)[:, None]; s.cf = q.mean(1)
        s.n, s.a, s.r, s.unhas = {}, {}, {}, {}
        for d in CINCO:
            j = [J[f"{d}_0{i}_r"] for i in (1, 2, 3)]; P = [j[0][0], j[1][0], j[2][0], j[2][1]]; u = [un(P[i + 1] - P[i]) for i in range(3)]; w = s.W[:, o[f"{d}_03_r"]][s.f].min(1) > 0.5; t = (s.cf - P[2]) @ u[2] / np.linalg.norm(P[3] - P[2])
            n = s.Y if d != "thumb" else s.Y * 0.5 + s.X * 0.85
            for lim in (0.55, 0.75, 0.85):                                  # a unha: placas grandes do dorso da ponta
                n = un(n - u[2] * (n @ u[2])); m = w & (s.nf @ n > lim) & (t > 0.25) & (t < 1.05); m &= s.area > np.median(s.area[m]) * 0.8; n = (s.nf[m] * s.area[m, None]).sum(0)
            s.n[d] = un(n - u[2] * (n @ u[2])); s.unhas[d] = np.nonzero(m)[0]; s.a[d] = [un(np.cross(s.n[d], x)) for x in u]; s.r[d] = []
            for i in range(3):                                             # raio da carne em volta de cada falange
                v = p[(s.W[:, o[f"{d}_0{i + 1}_r"]] > 0.7) & (np.arange(len(p)) < 13380)] - P[i]; v = v - np.outer(v @ u[i], u[i]); s.r[d].append(np.median(np.linalg.norm(v, axis=1)))
        s.P = {d: [J[f"{d}_01_r"][0], J[f"{d}_02_r"][0], J[f"{d}_03_r"][0], J[f"{d}_03_r"][1]] for d in CINCO}
        s.toque = {"index": s._polpa("index", 3, -s.n["index"], 0.25, 0.75), "thumb": s._polpa("thumb", 3, -s.n["thumb"], 0.25, 0.75), "middle": s._polpa("middle", 3, un(s.a["middle"][2] - 0.35 * s.n["middle"]), 0.1, 0.7), "raiz": s._polpa("index", 1, un(s.a["index"][0] + 0.55 * s.n["index"]), -0.10, 0.25)}
        m = s.W[:, [o["hand_r"]] + [o[f"{d}_0{i}_r"] for d in CINCO for i in (1, 2, 3)]].sum(1) > 0.6; m[13380:] = False; s.mao = np.nonzero(m)[0]; q = (p[s.mao] - s.punho) @ np.stack([s.X, s.Y, s.F], 1) / s.L; k = (q[:, 2] > 0.10) & (q[:, 2] < 0.40); s.base = s.mao[k][np.argsort(q[k] @ [0.75, 0.65, 0])[:6]]
        s.amostra = s.mao[::5]

    def _polpa(s, d, i, dire, t0, t1):
        a, b = s.J[f"{d}_0{i}_r"]; L = np.linalg.norm(b - a); u = (b - a) / L; w = s.W[:, s.o[f"{d}_0{i}_r"]][s.f].min(1) > 0.4; t = (s.cf - a) @ u / L; m = w & (t > t0) & (t < t1) & (s.nf @ dire > 0.80); A = s.area[m, None]
        return f"{d}_0{i}_r", (s.cf[m] * A).sum(0) / A.sum(), un((s.nf[m] * A).sum(0))

    # x = [indicador, médio, anelar, mínimo: (dobra1, abre, dobra2, dobra3)] + polegar (3 giros, dobra2, dobra3) + caneta (ponta 3, direção 2) + mesa (2) + punho (estende, desvia)
    def ossos(s, x):
        M = {"hand_r": np.eye(4)}
        for i, d in enumerate(DEDOS):
            t = x[i * 4:i * 4 + 4]; M[f"{d}_01_r"] = em(s.P[d][0], giro(s.n[d], t[1]) @ giro(s.a[d][0], t[0])); M[f"{d}_02_r"] = M[f"{d}_01_r"] @ em(s.P[d][1], giro(s.a[d][1], t[2])); M[f"{d}_03_r"] = M[f"{d}_02_r"] @ em(s.P[d][2], giro(s.a[d][2], t[3]))
        t = x[16:21]; M["thumb_01_r"] = em(s.P["thumb"][0], giro3(t[:3])); M["thumb_02_r"] = M["thumb_01_r"] @ em(s.P["thumb"][1], giro(s.a["thumb"][1], t[3])); M["thumb_03_r"] = M["thumb_02_r"] @ em(s.P["thumb"][2], giro(s.a["thumb"][2], t[4]))
        M["lowerarm_r"] = em(s.punho, giro(s.X, x[28]) @ giro(s.Y, x[29])); return M

    def caneta(s, x):
        E = np.stack([s.X, s.Y, s.F], 1); a, b = x[24], x[25]; return s.punho + E @ x[21:24] * s.L, E @ np.array([math.sin(b), math.cos(b) * math.sin(a), -math.cos(b) * math.cos(a)])

    def mesa(s, x):
        a, b = x[26], x[27]; return np.stack([s.X, s.Y, s.F], 1) @ np.array([math.sin(a) * math.cos(b), math.cos(a) * math.cos(b), math.sin(b)])


GRAUS = math.pi / 180
#         dobra1  abre dobra2 dobra3
PADRAO = [38, 0, 42, 12, 44, 0, 52, 24, 52, 0, 62, 28, 54, 0, 60, 28]
PESO = [18, 6, 18, 14, 16, 5, 16, 14, 14, 5, 14, 14, 14, 6, 14, 14]


def distancia(p0, p1, q0, q1):
    """Menor distância entre dois segmentos."""
    d1, d2, r = p1 - p0, q1 - q0, p0 - q0; a, e, f = d1 @ d1, d2 @ d2, d2 @ r; c, b = d1 @ r, d1 @ d2; k = a * e - b * b; s = np.clip((b * f - c * e) / k, 0, 1) if k > 1e-12 else 0.0; t = (b * s + f) / e
    if t < 0:
        t, s = 0.0, np.clip(-c / a, 0, 1)
    elif t > 1:
        t, s = 1.0, np.clip((b - c) / a, 0, 1)
    return np.linalg.norm(p0 + d1 * s - q0 - d2 * t)


def residuos(m, x, ponta=None, fixo=None, onde=(0.36, 0.42, 0.27), aperto=1.0):
    """Tudo o que uma pega de verdade respeita, em unidades de tolerância. `ponta`: deslocamento pedido da pena, com a mão parada (fixo = solução de repouso)."""
    M = m.ossos(x); T, d = m.caneta(x); k = m.L / 0.915; r = []; n = m.mesa(x)
    for (qual, s0, raio, ps, pn) in (("index", onde[0], RAIO, 0.10, 0.30), ("thumb", onde[1], RAIO, 0.10, 0.30), ("middle", onde[2], RAIO * 0.92, 0.10, 0.40), ("raiz", None, RAIO * 1.20, 0, 1.2)):
        osso, P, N = m.toque[qual]; P = ap(M[osso], P); N = M[osso][:3, :3] @ N; v = P - T; s = v @ d; a = v - d * s; L = np.linalg.norm(a); r += [(L - raio * k) / (0.010 if qual != "raiz" else 0.02 + 0.2 * (1 - aperto)), *((a / L + N) / pn)]
        if s0:
            r.append((s - s0 * k) / ps)
    seg = {(q, i): (ap(M[f"{q}_0{i + 1}_r"], m.P[q][i]), ap(M[f"{q}_0{i + 1}_r"], m.P[q][i + 1])) for q in CINCO for i in range(3)}
    for a, b in (("index", "middle"), ("middle", "ring"), ("ring", "pinky"), ("thumb", "index"), ("thumb", "middle")):
        for i in range(3):
            for j in range(3):
                if a == "thumb" and i == 0:
                    continue
                r.append(max(0, (m.r[a][i] + m.r[b][j]) * 0.96 - distancia(*seg[a, i], *seg[b, j])) / 0.015)
    fim = T + d * 1.5 * k
    for (q, i) in (("index", 0), ("index", 1), ("middle", 0), ("middle", 1), ("thumb", 1), ("ring", 1), ("ring", 2)):
        r.append(max(0, m.r[q][i] + RAIO * k * 0.95 - distancia(T, fim, *seg[q, i])) / 0.02)
    if fixo is None:
        h = lambda P: (P - T) @ n
        r += [(h(seg["pinky", 2][0]) - m.r["pinky"][2]) / 0.02, (h(seg["pinky", 1][0]) - m.r["pinky"][1]) / 0.05, (h(m.p[m.base]).mean() - 0.02) / 0.05, (d @ n - math.sin(50 * GRAUS)) / 0.05]
        for q in ("ring", "middle"):
            r += [max(0, m.r[q][2] * 0.9 - h(seg[q, 2][1])) / 0.03, max(0, m.r[q][2] - h(seg[q, 2][0])) / 0.03]
        cot = ap(M["lowerarm_r"], m.J["lowerarm_r"][0]); ant = un(cot - m.punho); hd, ha = d - n * (d @ n), un(ant - n * (ant @ n))
        r += [(h(cot) - 0.62 * k) / 0.30, (x[28] / GRAUS + 24) / (8 + 8 * (1 - aperto)), x[29] / GRAUS / (6 + 14 * (1 - aperto)), max(0, 0.42 - hd @ ha) / (0.06 + 0.6 * (1 - aperto))]   # punho quase reto; a caneta deita para o ombro
        r += [(x[i] / GRAUS - PADRAO[i]) / PESO[i] for i in range(16)] + list(x[16:19] / 0.45) + [(x[19] / GRAUS - 14) / 16, (x[20] / GRAUS - 26) / 16]
    else:
        x0, T0, d0 = fixo; r += list((T - T0 - ponta) / 0.004) + list((d - d0) / 0.10) + list((x[:21] - x0[:21]) / 0.30) + list((x[26:] - x0[26:]) / 1e-3) + list((x[8:16] - x0[8:16]) / 0.05)
    return np.array(r)


def resolver(m):
    from scipy.optimize import least_squares
    melhor = None
    for polegar in ((7, 11, -26, 11, 8), (0, 25, -40, 10, 25), (10, 0, -10, 20, 30), (20, 20, -20, 10, 20)):   # várias partidas para o polegar: há mínimos com ele do lado errado da caneta
        x = np.zeros(30); x[:16] = np.array(PADRAO) * GRAUS; x[16:21] = np.array(polegar) * GRAUS; x[21:24] = [0.42, -0.42, 1.50]; x[24:26] = [45 * GRAUS, 5 * GRAUS]; x[26:28] = [42 * GRAUS, 10 * GRAUS]; x[28] = -24 * GRAUS
        for aperto in (0.0, 0.35, 0.7, 1.0):                               # primeiro os dedos acham a caneta; depois o punho endireita e a caneta deita
            r = least_squares(lambda y: residuos(m, y, aperto=aperto), x, loss="soft_l1", f_scale=2.0, max_nfev=40); x = r.x
        if melhor is None or r.cost < melhor.cost:
            melhor = r
    return melhor.x, melhor.cost


def mexer(m, x0, d):
    """Mesma mão, com a pena deslocada de d: só polegar, indicador e médio se ajeitam."""
    from scipy.optimize import least_squares
    T, dd = m.caneta(x0); return least_squares(lambda y: residuos(m, y, d, (x0, T, dd)), x0, max_nfev=60).x


# ───────────────────────── do corpo para a mesa ─────────────────────────
ALCANCE = 0.10                                                             # quanto os dedos levam a pena, sozinhos (em palmos)
ANTEBRACO = math.radians(62)                                               # direção do antebraço na mesa, a partir da direita da tela


class Mesa:
    """Referencial da cena: ponta da pena na origem, y para cima, unidade = palma da mão."""

    def __init__(s, m, x):
        s.T, d = m.caneta(x); y = m.mesa(x); M = m.ossos(x)["lowerarm_r"]; a = ap(M, m.J["lowerarm_r"][0]) - ap(M, m.punho); a = un(a - y * (a @ y)); q = np.cross(y, a)
        zz = a * math.sin(ANTEBRACO) + q * math.cos(ANTEBRACO); xx = np.cross(y, zz)
        if xx @ a < 0:
            zz = a * math.sin(ANTEBRACO) - q * math.cos(ANTEBRACO); xx = np.cross(y, zz)
        s.R, s.L = np.stack([xx, y, zz], 1), m.L

    def __call__(s, v):
        return (v - s.T) @ s.R / s.L

    def dire(s, d):
        return d @ s.R

    def volta(s, d):
        return s.R @ np.asarray(d, float) * s.L


def posar(m, x, v, w):
    """Deforma vértices do corpo (ou da roupa) com a pose x. O antebraço é alongado depois do punho: na tela ele sai pela borda."""
    M = m.ossos(x); k = list(M); W = w[:, [m.o[b] for b in k]]; W = W / np.maximum(W.sum(1), 1e-9)[:, None]; e = m.J["lowerarm_r"][0] - m.punho; L = np.linalg.norm(e); e = e / L; t = (v - m.punho) @ e / m.L; v = v + np.outer(np.maximum(t - 0.8, 0) * m.L * 1.7, e)
    return sum(W[:, i:i + 1] * ap(M[b], v) for i, b in enumerate(k)), W[:, k.index("lowerarm_r")]


def subdividir(vs, faces, uv, fuv, n=1):
    """Catmull-Clark na mesma malha em várias poses: devolve os vértices de cada pose, as faces e o UV por canto."""
    import bpy
    sai = []; us = np.unique(np.concatenate([np.asarray(f) for f in faces])); mp = {int(a): i for i, a in enumerate(us)}; F = [[mp[int(i)] for i in f] for f in faces]
    for v in vs:
        me = bpy.data.meshes.new("s"); me.from_pydata(v[us].tolist(), [], F); ul = me.uv_layers.new(name="UVMap"); ul.data.foreach_set("uv", np.concatenate([uv[np.asarray(t)] for t in fuv]).astype(np.float32).ravel()); o = bpy.data.objects.new("s", me); bpy.context.scene.collection.objects.link(o)
        s = o.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = n; bpy.context.view_layer.update(); r = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); q = np.empty(len(r.vertices) * 3, np.float32); r.vertices.foreach_get("co", q); sai.append(q.reshape(-1, 3).astype(float))
        if len(sai) == 1:
            f2 = [list(p.vertices) for p in r.polygons]; u2 = np.empty(len(r.loops) * 2, np.float32); r.uv_layers[0].data.foreach_get("uv", u2); u2 = u2.reshape(-1, 2); k = np.cumsum([0] + [len(f) for f in f2]); ft2 = [list(range(k[i], k[i + 1])) for i in range(len(f2))]
        bpy.data.objects.remove(o, do_unlink=True)
    return sai, f2, u2, ft2


def pesos_sub(v0, w0, v):
    """Peso do antebraço nos vértices novos: média dos três vértices antigos mais próximos."""
    from scipy.spatial import cKDTree
    d, i = cKDTree(v0).query(v, k=3); k = 1 / np.maximum(d, 1e-6); return (w0[i] * k).sum(1) / k.sum(1)


def textura_mao(cfg, C, m, faces, tmp):
    """Recorte em alta da pele da mão, com as unhas pintadas nas faces delas."""
    import bonecos as B
    import pintura as T
    from PIL import Image, ImageDraw
    from scipy.ndimage import gaussian_filter
    pc = {**cfg["pele"], "detalhe": 1.0}; t = T.pele(B.SYS / "skins" / pc["arq"], C, pc); N = t.shape[0]; uv = C.vt; k = np.unique(np.concatenate([C.ft[i] for i in faces])); lo, hi = uv[k].min(0) - 6 / N, uv[k].max(0) + 6 / N; idx = [i for i, g in enumerate(C.g) if g == "body"]
    px = lambda i: [(float(uv[j][0]) * N, (1 - float(uv[j][1])) * N) for j in C.ft[idx[i]]]; im = Image.new("L", (N, N), 0); D = ImageDraw.Draw(im)
    for u in m.unhas.values():
        for i in u:
            D.polygon(px(i), fill=255)
    a = gaussian_filter(np.asarray(im, np.float32) / 255, 0.8)[..., None]; tom = T.hexrgb(cfg["pele"]["tom"]); claro = np.clip(tom * 0.55 + np.array([0.98, 0.76, 0.72]) * 0.48, 0, 1); t = t * (1 - a * 0.80) + claro * a * 0.80
    x0, x1, y0, y1 = int(lo[0] * N), int(hi[0] * N) + 1, int((1 - hi[1]) * N), int((1 - lo[1]) * N) + 1; x0, y0 = max(0, x0), max(0, y0); rec = t[y0:y1, x0:x1]; h, w = rec.shape[:2]
    e = 2 if max(h, w) < 520 else 1; img = Image.fromarray(np.uint8(np.clip(rec, 0, 1) * 255)).resize((w * e, h * e), Image.LANCZOS); arq = f"{tmp}/mao.png"; img.save(arq); novo = uv.copy(); novo[:, 0] = (uv[:, 0] * N - x0) / w; novo[:, 1] = 1 - ((1 - uv[:, 1]) * N - y0) / h; return arq, novo


# ───────────────────────── caneta-tinteiro ─────────────────────────
def caneta(T, d, cima):
    """Peças da caneta, por material, da pena (em T) ao fim da tampa encaixada atrás. Unidade = palma da mão."""
    import adornos as A
    c = un(cima - d * (cima @ d)); l = np.cross(d, c); r = {}

    def por(mat, v, f):
        V, F = r.setdefault(mat, ([], [])); k = sum(len(x) for x in V); V.append(np.asarray(v, float)); F += [[i + k for i in q] for q in f]

    def giro_(mat, perfil, seg=40):
        a = np.arange(seg) / seg * 2 * math.pi; v = np.concatenate([T + d * h + rr * (np.cos(a)[:, None] * c + np.sin(a)[:, None] * l) for rr, h in perfil]); por(mat, v, [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(len(perfil) - 1) for j in range(seg)])
    # pena dourada, abaulada, sobre o alimentador preto
    hs = np.concatenate([np.linspace(0, 0.20, 15), [0.24, 0.28]]); ts = np.linspace(-1, 1, 9); lar = 0.050 * np.sin(np.clip(hs / 0.17, 0, 1) * math.pi / 2) ** 0.85 + 0.002; lar[-2:] = 0.036; alt = np.interp(hs, [0, 0.12, 0.28], [0.0, 0.022, 0.034])
    por("ouro", np.concatenate([T + d * h + c * (z - 0.55 * w_ * w_ / 0.05 * ts ** 2)[:, None] + l * (w_ * ts)[:, None] for h, w_, z in zip(hs, lar, alt)]), [[i * 9 + j, i * 9 + j + 1, (i + 1) * 9 + j + 1, (i + 1) * 9 + j] for i in range(len(hs) - 1) for j in range(8)])
    z = lambda h: np.interp(h, hs, alt) + 0.0012; f = [0.012, 0.05, 0.09, 0.13, 0.155]; por("tinta", np.concatenate([[T + d * h + c * z(h) + l * s * 0.0022] for h in f for s in (-1, 1)]), [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(4)]); a = np.arange(14) / 14 * 2 * math.pi
    por("tinta", np.concatenate([[T + d * 0.162 + c * z(0.162)], T + d * (0.162 + 0.009 * np.cos(a))[:, None] + c * z(0.162) + l * (0.009 * np.sin(a))[:, None]]), [[0, 1 + i, 1 + (i + 1) % 14] for i in range(14)]); giro_("tinta", [(0.0, 0.045), (0.010, 0.055), (0.020, 0.12), (0.030, 0.20), (0.034, 0.29)], 20)
    # punho, corpo, tampa encaixada, anéis e clipe
    giro_("laca", [(0.0, 0.245), (0.036, 0.245), (0.044, 0.252), (0.045, 0.262), (0.041, 0.285), (0.045, 0.36), (0.051, 0.50), (0.056, 0.64), (0.057, 0.665)]); giro_("ouro", [(0.054, 0.663), (0.061, 0.667), (0.062, 0.680), (0.061, 0.693), (0.054, 0.697)])
    giro_("laca", [(0.057, 0.695), (0.060, 0.72), (0.0635, 0.88), (0.064, 1.02), (0.063, 1.10)]); giro_("ouro", [(0.060, 1.078), (0.072, 1.080), (0.0735, 1.090), (0.0735, 1.135), (0.072, 1.145), (0.070, 1.147)]); giro_("ouro", [(0.069, 1.162), (0.0735, 1.165), (0.0735, 1.177), (0.069, 1.180)])
    giro_("laca", [(0.0705, 1.140), (0.0715, 1.25), (0.0710, 1.45), (0.0680, 1.62), (0.0640, 1.70), (0.0620, 1.715)]); giro_("ouro", [(0.058, 1.712), (0.064, 1.716), (0.064, 1.732), (0.058, 1.738)]); giro_("laca", [(0.058, 1.736), (0.056, 1.765), (0.044, 1.795), (0.024, 1.812), (0.0, 1.816)])
    h = np.linspace(0, 1, 16); eixo = [T + d * (1.725 - 0.46 * u) + c * (0.062 + 0.030 * math.sin(min(u * 5, 1) * math.pi / 2) - 0.010 * max(0, u - 0.6) / 0.4) for u in h]; v, f = A.tubo(np.array(eixo), np.interp(h, [0, 0.1, 0.9, 1], [0.012, 0.010, 0.014, 0.017]), 10, False); por("ouro", v, f); v, f = A.torno([(0.0, -0.017), (0.012, -0.013), (0.018, 0), (0.012, 0.013), (0.0, 0.017)], eixo[-1], d, 12); por("ouro", v, f)
    return {k: (np.concatenate(V), F) for k, (V, F) in r.items()}


def construir(nome, tmp):
    import bpy
    import bonecos as B
    import pintura as T
    b = {}; B.construir(nome, tmp, False, b); C, p, cfg = b["C"], b["p"], b["cfg"]; m = Mao(C, p); x, custo = resolver(m); mesa = Mesa(m, x); braco = np.array([math.cos(ANTEBRACO), 0, math.sin(ANTEBRACO)])
    xs = [x, mexer(m, x, mesa.volta(braco * ALCANCE)), mexer(m, x, mesa.volta(-braco * ALCANCE))]; bl = lambda v: np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)
    # dois ossos: a mão (com a caneta) e o antebraço, que gira no punho para seguir o cotovelo
    ad = bpy.data.armatures.new("mao"); arm = bpy.data.objects.new("mao", ad); bpy.context.scene.collection.objects.link(arm); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode="EDIT"); punho = bl(mesa(ap(m.ossos(x)["hand_r"], m.punho[None])))[0]
    e = ad.edit_bones.new("mao"); e.head = (0, 0, 0); e.tail = (0, 0.3, 0); e2 = ad.edit_bones.new("antebraco"); e2.head = punho; e2.tail = punho + np.array([0, 0.3, 0]); e2.parent = e; bpy.ops.object.mode_set(mode="OBJECT"); arm.data.pose_position = "REST"
    ossos = [C.ossos.index(k) for k in m.ossos(x)]; duro = lambda w: np.stack([1 - w, w], 1); partes = []

    def peca(rot, v, w, faces, uv, fuv, mat, n):
        ps = [posar(m, y, v, w) for y in xs]; vs, f2, u2, ft2 = subdividir([mesa(q) for q, _ in ps], faces, uv, fuv, n); us = np.unique(np.concatenate([np.asarray(f) for f in faces])); wa = pesos_sub(mesa(ps[0][0])[us], ps[0][1][us], vs[0]); wa[wa < 0.02] = 0; wa[wa > 0.98] = 1
        partes.append(H.malha(rot, bl(vs[0]), f2, u2, ft2, [mat], pesos=duro(wa), ossos=["mao", "antebraco"], morfos={"puxa": bl(vs[1]), "estica": bl(vs[2])}, arm=arm))
    corpo = [i for i, g in enumerate(C.g) if g == "body"]; vis = set(b["vis"]); mostra = lambda w, fs: [i for i, f in enumerate(fs) if w[np.asarray(f)][:, ossos].sum(1).min() > 0.5]
    fp = [i for i in mostra(C.W, C.f) if i in vis]; arq, uv = textura_mao(cfg, C, m, fp, tmp); peca("Pele", p, C.W, [C.f[i] for i in fp], uv, [C.ft[i] for i in fp], B.material("pele", rug=0.50, tex=arq), 1)
    for r in b["roupas"]:
        k = mostra(r["w"], r["f"])
        if k:
            peca(r["nome"].capitalize(), r["v"], r["w"], [r["f"][i] for i in k], r["vt"], [r["ft"][i] for i in k], r["mat"], 1)
    mats = {"laca": B.material("laca", T.hexrgb("#131527"), rug=0.10), "ouro": B.material("ouro", T.hexrgb("#e8b545"), rug=0.20, metal=1.0), "tinta": B.material("tinta", T.hexrgb("#0a0a10"), rug=0.35)}; mats["ouro"].use_backface_culling = False
    ps = [caneta(mesa(T_[None])[0], mesa.dire(d_), np.array([0, 1.0, 0])) for T_, d_ in (m.caneta(y) for y in xs)]
    for k, (v, f) in ps[0].items():
        partes.append(H.malha(f"Caneta_{k}", bl(v), f, None, None, [mats[k]], pesos=duro(np.zeros(len(v))), ossos=["mao", "antebraco"], morfos={"puxa": bl(ps[1][k][0]), "estica": bl(ps[2][k][0])}, arm=arm))
    d = mesa.dire(m.caneta(x)[1]); g = x / GRAUS; print(f"pega: custo {custo:.1f}, caneta a {math.degrees(math.asin(d[1])):.0f}°, punho {g[28]:.0f}°/{g[29]:.0f}°, pena vai de {mesa(m.caneta(xs[1])[0][None])[0].round(3)} a {mesa(m.caneta(xs[2])[0][None])[0].round(3)}"); return arm, partes


if __name__ == "__main__":
    ap_ = argparse.ArgumentParser(); ap_.add_argument("nome"); ap_.add_argument("--saida", default="."); a = ap_.parse_args()
    import bonecos as B
    with tempfile.TemporaryDirectory() as tmp:
        _, partes = construir(a.nome, tmp); s = Path(a.saida); s.mkdir(parents=True, exist_ok=True); B.exportar(s / f"mao-{a.nome}.glb"); B.finalizar(s / f"mao-{a.nome}.glb"); print("mão", a.nome, sum(len(o.data.polygons) for o in partes), "faces", (s / f"mao-{a.nome}.glb").stat().st_size // 1024, "KB")
