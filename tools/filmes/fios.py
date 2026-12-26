"""Correntes e fitas de papel: pontos ligados uns aos outros, com gravidade, mesa e atrito.

A conta é feita uma vez, quando o plano é aberto, para todos os quadros dele; por isso cada quadro pode ser filmado sozinho, em qualquer ordem, e sai sempre igual.
"""
from __future__ import annotations

import numpy as np

from palco import FPS, Objeto, B


class Fio:
    """`caminho`: pontos do começo (o fio é repartido por igual ao longo deles); `presos(t)`: {índice do ponto: posição}, com −1 para o último; `piso(P)`: altura em que cada ponto encosta.

    `sai(t)`: metros que já saíram de uma boca (a do ponto −1 de `presos`); o resto do fio espera lá dentro. `solido(P)`: tira do lugar, na própria matriz, o que entrou em alguma coisa. `leva(P, t)`: velocidade de quem encosta no piso, como numa esteira."""

    def __init__(s, caminho, n, comp, de, ate, presos, piso=None, r=0.007, g=9.8, freia=0.6, atrito=0.55, dobra=0.0, antes=1.5, sub=10, voltas=30, vento=None, sai=None, solido=None, leva=None):
        c = np.asarray(caminho, float); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]); s.n, s.passo, s.de = n, comp / n, round(de * FPS); arco = np.arange(n + 1) * s.passo
        w = np.linspace(0, d[-1], n + 1) if sai is None else np.minimum(arco / max(sai(de), 1e-6), 1) * d[-1]; P = np.stack([np.interp(w, d, c[:, k]) for k in range(3)], 1); dt = 1 / FPS / sub
        ant = P.copy(); s.P = []; par, imp = np.arange(0, n, 2), np.arange(1, n, 2); quadros = range(s.de - round(antes * FPS), round(ate * FPS)); k0 = 1 - freia * dt; medida = {1: np.full(n, s.passo), 2: np.full(n - 1, 2 * s.passo)}

        def liga(i, passos, p, w, k=1.0, so_abre=False):
            v = p[i + passos] - p[i]; L = np.linalg.norm(v, axis=1); L = np.maximum(L, 1e-9); m = medida[passos][i]; e = (L - m) / L * k
            if so_abre:
                e = np.minimum(e, 0.0)
            q = w[i] + w[i + passos]; e = np.where(q > 0, e / np.maximum(q, 1e-9), 0)[:, None] * v; p[i] += e * w[i][:, None]; p[i + passos] -= e * w[i + passos][:, None]
        for f in quadros:
            a, b = presos(max(f, s.de) / FPS if f <= s.de else (f - 1) / FPS), presos(max(f, s.de) / FPS)
            for j in range(sub):
                u = (j + 1) / sub; w = np.ones(n + 1); v = (P - ant) * k0; ant = P.copy(); P = P + v; P[:, 1] -= g * dt * dt
                if vento is not None:
                    P += vento(P, f / FPS + j * dt) * dt * dt
                fixo = {i % (n + 1): np.asarray(a[i], float) * (1 - u) + np.asarray(b[i], float) * u for i in b}
                for i in fixo:
                    w[i] = 0.0
                if sai is not None:                                              # o que ainda está lá dentro fica na boca; o trecho que está saindo cresce aos poucos
                    E = sai(max(f - 1 + u, s.de) / FPS); dentro = np.where(arco >= E)[0]; w[dentro] = 0.0; P[dentro] = ant[dentro] = fixo[n]; medida[1] = np.clip(E - arco[:-1], 0, s.passo); medida[2] = np.clip(E - arco[:-2], 0, 2 * s.passo)
                for _ in range(voltas):
                    for i, p in fixo.items():
                        P[i] = p
                    liga(par, 1, P, w); liga(imp, 1, P, w)
                    if dobra:                                                   # papel não dobra em ponta: pontos alternados ficam afastados
                        t = np.arange(0, n - 1); [liga(t[h::3], 2, P, w, dobra, True) for h in range(3)]
                    if piso is not None:
                        P[:, 1] = np.maximum(P[:, 1], piso(P) + r)
                    if solido is not None:
                        solido(P)
                for i, p in fixo.items():
                    P[i] = p
                if solido is not None:                                           # quem encostou perde um pouco da velocidade
                    a_ = P.copy(); a_[:, 1] -= 1e-3; b_ = a_.copy(); solido(b_); toca = (abs(b_ - a_) > 1e-9).any(1); ant[toca] = P[toca] - (P[toca] - ant[toca]) * (1 - atrito)
                if piso is not None:
                    toca = P[:, 1] <= piso(P) + r + 1e-4; ant[toca] = P[toca] - (P[toca] - ant[toca]) * (1 - atrito) - (0 if leva is None else leva(P, f / FPS + j * dt)[toca] * dt * atrito); ant[toca, 1] = P[toca, 1]
            if f >= s.de:
                s.P.append(P.copy())
        s.P = np.array(s.P)

    def em(s, t):
        return s.P[int(np.clip(round(t * FPS) - s.de, 0, len(s.P) - 1))]


class Esteira:
    """Fita que corre sempre pelo mesmo caminho, como a de uma impressora. `caminho`: da boca até a ponta solta; `v`: metros por segundo; `volta`: comprimento em que o desenho se repete; `onda`: altura das ondinhas que andam com o papel."""

    def __init__(s, caminho, passo, v, volta, onda=0.0, comp=0.30):
        c = np.asarray(caminho, float); s.c, s.d = c, np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]); s.volta = round(volta / passo) * passo; s.n = int(np.ceil((s.d[-1] + s.volta) / passo)); s.passo, s.v, s.onda, s.comp = passo, v, onda, comp

    def em(s, t):
        a = (s.n - np.arange(s.n + 1)) * s.passo - s.volta + (s.v * t) % s.volta; k = np.clip(a, 0, s.d[-1]); P = np.stack([np.interp(k, s.d, s.c[:, i]) for i in range(3)], 1); u = np.clip(np.minimum(k - 0.25, s.d[-1] - 0.9 - k) / 0.30, 0, 1); P[:, 1] += s.onda * u * (1 - np.cos(2 * np.pi * (k - s.v * t) / s.comp)); return P


def eixos(P, cima=(0.0, 1.0, 0.0)):
    """Direção de cada trecho e um lado que acompanha a curva sem torcer."""
    d = P[1:] - P[:-1]; d = d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); n = np.empty_like(d); u = np.asarray(cima, float); u = u - (u @ d[0]) * d[0]
    if np.linalg.norm(u) < 1e-3:
        u = np.array([1.0, 0, 0]) - d[0][0] * d[0]
    n[0] = u / np.linalg.norm(u)
    for i in range(1, len(d)):
        u = n[i - 1] - (n[i - 1] @ d[i]) * d[i]; L = np.linalg.norm(u); n[i] = u / L if L > 1e-6 else n[i - 1]
    return d, n


class Corrente:
    """Elos de metal ao longo de um fio, cada um atravessado no anterior."""

    def __init__(s, sc, fio, arquivo, nome="elo", esc=1.0):
        s.fio, s.esc = fio, esc; m = Objeto(sc, nome, 1.0, arquivo).o[0]; s.o = [m]
        for _ in range(fio.n - 1):
            c = m.copy(); sc.collection.objects.link(c); s.o.append(c)
        for o in s.o:
            o.parent = None; o.rotation_mode = "QUATERNION"

    def em(s, t):
        from mathutils import Matrix
        P = s.fio.em(t); d, n = eixos(P); c = (P[1:] + P[:-1]) / 2
        for i, o in enumerate(s.o):
            x, z = B(d[i]), B(n[i]); y = np.cross(z, x); a = np.pi / 4 + np.pi / 2 * (i % 2); z = z * np.cos(a) + y * np.sin(a); y = np.cross(z, x); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = x * s.esc, y * s.esc, z * s.esc; M[:3, 3] = B(c[i]); o.matrix_world = Matrix(M.tolist())


class Fita:
    """Tira de bilhetes (senhas de fila) ao longo de um fio. A ponta 0 do fio é a que saiu primeiro; `nome`: objeto com os bilhetes lado a lado, de 20 em 20 cm; `por`: trechos do fio em cada bilhete."""

    def __init__(s, sc, fio, nome, larg, arquivo, lado=(1.0, 0.0, 0.0), por=2, folga=0.0008):
        import bpy
        m = Objeto(sc, nome, 1.0, arquivo).o[0]; me = m.data; uv = me.uv_layers.active.data; C = {}
        for l in me.loops:
            x, _, y = me.vertices[l.vertex_index].co; k = round(x / 0.2); C[k, bool(x > 0.2 * k), bool(y > 0)] = np.array(uv[l.index].uv)
        q = 1 + max(k for k, *_ in C); n = fio.n; s.fio, s.meia, s.lado, s.folga = fio, larg / 2, np.asarray(lado, float), folga; s.me = bpy.data.meshes.new("fita"); s.me.from_pydata([(0, 0, 0)] * (8 * n), [], [[8 * i + j for j in f] for i in range(n) for f in ((0, 1, 2, 3), (5, 4, 7, 6))]); s.me.materials.append(m.material_slots[0].material); u = s.me.uv_layers.new(name=me.uv_layers.active.name).data; L = []
        for i in range(n):                                                       # a frente mostra o bilhete; as costas são só papel
            k = (i // por) % q; a, b = (i % por) / por, (i % por + 1) / por; e = [C[k, d, False] + (C[k, d, True] - C[k, d, False]) * v for v, d in ((a, False), (a, True), (b, True), (b, False))]; L += e + [C[k, False, False] * 0.94 + C[k, True, True] * 0.06] * 4
        for k in ("cor", "asp", "met", "bri"):                                   # o material lê a cor e o brilho destes atributos: valem os do modelo
            de = me.attributes.get(k)
            if de:
                para = s.me.attributes.new(k, de.data_type, de.domain); c = "color" if "COLOR" in de.data_type else "value"; v = np.ravel(getattr(de.data[0], c)); para.data.foreach_set(c, np.tile(np.float32(v), len(para.data)))
        u = s.me.uv_layers[0].data; u.foreach_set("uv", np.array(L, dtype=np.float32).ravel()); s.o = bpy.data.objects.new("fita", s.me); sc.collection.objects.link(s.o); bpy.data.objects.remove(m)

    def em(s, t, lado=None):
        P = s.fio.em(t); n = s.fio.n; d = P[1:] - P[:-1]; d = d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); w = np.empty_like(d); u = s.lado if lado is None else np.asarray(lado, float)
        for i in range(n - 1, -1, -1):                                           # o lado vem da boca para a ponta solta, sem torcer
            v = u - (u @ d[i]) * d[i]; L = np.linalg.norm(v); u = v / L if L > 1e-6 else u; w[i] = u
        j = np.concatenate([w[:1], w[1:] + w[:-1], w[-1:]]); j = j / np.maximum(np.linalg.norm(j, axis=1, keepdims=True), 1e-9) * s.meia; f = np.cross(w, d) * s.folga; a, b = P[:-1], P[1:]; ja, jb = j[:-1], j[1:]
        c = np.stack([a - ja + f, a + ja + f, b + jb + f, b - jb + f, a - ja - f, a + ja - f, b + jb - f, b - jb - f], 1).reshape(-1, 3); s.me.vertices.foreach_set("co", np.stack([c[:, 0], -c[:, 2], c[:, 1]], 1).ravel()); s.me.update()


class Pano:
    """Bandeira que balança: um desenho só, esticado numa malha que ondula a partir do mastro."""

    def __init__(s, sc, nome, arquivo, larg=0.70, alt=0.46, nu=22, nv=8, vira=False):
        import bpy
        m = Objeto(sc, nome, 1.0, arquivo).o[0]; me = m.data; uv = me.uv_layers.active.data; C = {}
        for l in me.loops:
            x, _, y = me.vertices[l.vertex_index].co; C[bool(x > 0), bool(y > 0)] = np.array(uv[l.index].uv)
        s.larg, s.alt, s.nu, s.nv = larg, alt, nu, nv; u, v = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1)); s.u, s.v = u.ravel(), v.ravel(); k = lambda i, j: j * (nu + 1) + i
        s.me = bpy.data.meshes.new("pano"); s.me.from_pydata([(0, 0, 0)] * len(s.u), [], [(k(i, j), k(i + 1, j), k(i + 1, j + 1), k(i, j + 1)) for j in range(nv) for i in range(nu)]); s.me.materials.append(m.material_slots[0].material); a, b, c, d = C[False, False], C[True, False], C[True, True], C[False, True]
        if vira:                                                                 # o mastro fica à direita do desenho
            a, b, c, d = b, a, d, c
        U = np.array([(1 - s.u[l.vertex_index]) * (1 - s.v[l.vertex_index]) * a + s.u[l.vertex_index] * (1 - s.v[l.vertex_index]) * b + s.u[l.vertex_index] * s.v[l.vertex_index] * c + (1 - s.u[l.vertex_index]) * s.v[l.vertex_index] * d for l in s.me.loops], dtype=np.float32); lu = s.me.uv_layers.new(name=me.uv_layers.active.name)
        for q in ("cor", "asp", "met", "bri"):
            de = me.attributes.get(q)
            if de:
                para = s.me.attributes.new(q, de.data_type, de.domain); z = "color" if "COLOR" in de.data_type else "value"; w = np.ravel(getattr(de.data[0], z)); para.data.foreach_set(z, np.tile(np.float32(w), len(para.data)))
        s.me.uv_layers[0].data.foreach_set("uv", U.ravel()); s.me.polygons.foreach_set("use_smooth", [True] * len(s.me.polygons)); s.o = bpy.data.objects.new("pano", s.me); sc.collection.objects.link(s.o); bpy.data.objects.remove(m)

    def em(s, t, pe, eixo, lado, onda=0.055, cai=0.10, ritmo=1.25):
        """`pe`: ponto do mastro onde o pano começa; `eixo`: para cima ao longo dele; `lado`: para onde o vento leva."""
        e = np.asarray(eixo, float); e = e / np.linalg.norm(e); l = np.asarray(lado, float); l = l - (l @ e) * e; l = l / np.linalg.norm(l); n = np.cross(l, e); u, v = s.u, s.v; a = onda * u ** 0.75 * np.sin(2 * np.pi * (1.15 * u - ritmo * t) + 0.7 * v) + 0.35 * onda * u * np.sin(2 * np.pi * (2.1 * u - 1.7 * ritmo * t) + 1.9 * v)
        P = np.asarray(pe, float) + np.outer(v * s.alt, e) + np.outer(u * s.larg * (1 - 0.06 * u), l) + np.outer(a, n) + np.outer(-cai * s.larg * u ** 1.8, (0, 1, 0)); s.me.vertices.foreach_set("co", np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1).ravel()); s.me.update()
