"""As cenas dos dois filmes de encerramento: cenário, luz, câmera e atuação de cada plano, em segundos do filme.

`vitoria`: apuração na TV, festa na praça e posse no palácio. `prisao`: viaturas na madrugada, a Polícia Federal na sala do trono e a coroa no chão.
Os planos com `avatar=True` são filmados com cada um dos seis personagens que a pessoa pode escolher; os outros servem para todos.
As luzes das viaturas e dos fotógrafos piscam menos de três vezes por segundo (limite de segurança para quem tem fotossensibilidade).
"""
from __future__ import annotations

import math

import bpy
import numpy as np

from palco import (Ator, B, CABECA, Coroa, ESCALA, Objeto, Voz, abrir, camera, ceu, enquadrar, gira, lim, linear, luz, mix, na_mao, pulso, suave, tirar)

PLANOS, PI = {}, math.pi
TOTAL = {"vitoria": 28.6, "prisao": 27.0}
NOITE = [(-1, "#0a0d18"), (0, "#34386a"), (0.22, "#171e42"), (1, "#070a18")]
MADRUGADA = [(-1, "#1a1d2a"), (0, "#f0a27a"), (0.16, "#8a80b0"), (0.5, "#2c3c78"), (1, "#121a40")]


def plano(filme, de, ate, avatar=False, fixa=False, foto=None):
    """`fixa`: a câmera e tudo o que não está em `quem` são iguais para todos os avatares; do segundo em diante, só essa região é filmada.
    `foto`: instante em que a imagem para e vira retrato; dali em diante não há o que filmar (montar.py faz a moldura)."""
    def r(f):
        PLANOS[f.__name__] = dict(filme=filme, de=de, ate=ate, avatar=avatar, fixa=fixa, foto=foto, f=f); return f
    return r


# ───────────────────────── ajudantes ─────────────────────────
def apagar(k, ceu_=None):
    """Baixa as luzes que vieram com o cenário (k = quanto sobra)."""
    for o in bpy.data.objects:
        if o.type == "LIGHT":
            o.data.energy *= k
    for n in bpy.context.scene.world.node_tree.nodes:
        if n.type == "BACKGROUND":
            n.inputs[1].default_value *= k if ceu_ is None else ceu_


def material(nome, cor, luz_=0.0, rug=0.6):
    m = bpy.data.materials.new(nome); m.use_nodes = True; p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); c = (*linear(cor), 1); p.inputs["Base Color"].default_value = c; p.inputs["Roughness"].default_value = rug; p.inputs["Emission Color"].default_value = c; p.inputs["Emission Strength"].default_value = luz_; m["luz"] = luz_; return m


def brilho(m, k):
    next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = k


class Papel:
    """Muitos pedacinhos (confete, fagulhas) numa malha só, com posição calculada a cada quadro."""

    def __init__(s, sc, nome, n, cores, luz_, semente):
        s.g = np.random.default_rng(semente); s.n = n; s.me = bpy.data.meshes.new(nome); s.me.from_pydata([(0, 0, 0)] * (4 * n), [], [[4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3] for i in range(n)]); s.mats = [material(f"{nome}{i}", c, luz_) for i, c in enumerate(cores)]
        for m in s.mats:
            s.me.materials.append(m)
        s.me.polygons.foreach_set("material_index", s.g.integers(len(cores), size=n)); s.o = bpy.data.objects.new(nome, s.me); sc.collection.objects.link(s.o)

    def por(s, P, U, V):
        c = np.stack([P - U - V, P + U - V, P + U + V, P - U + V], 1).reshape(-1, 3); c = np.stack([c[:, 0], -c[:, 2], c[:, 1]], 1); s.me.vertices.foreach_set("co", c.ravel()); s.me.update()


class Confete(Papel):
    """Chuva de papel picado numa caixa (x0, x1, y0, y1, z0, z1), que recomeça em cima quando chega embaixo."""

    def __init__(s, sc, n, caixa, semente=3, cores=("#ffd34a", "#1fae5a", "#2a6bff", "#ffffff", "#f4c81e", "#23c06a"), tam=0.020, luz_=0.10):
        super().__init__(sc, "confete", n, cores, luz_, semente); g = s.g; s.c = caixa; s.p = g.random((n, 3)); s.v = g.uniform(0.55, 1.05, n); s.w = g.uniform(1.0, 3.4, (n, 2)) * g.choice([-1, 1], (n, 2)); s.f = g.random((n, 3)) * 6.28; s.t = g.uniform(0.7, 1.3, n) * tam

    def onde(s, t):
        x0, x1, y0, y1, z0, z1 = s.c; H = y1 - y0; y = y1 - (s.p[:, 1] * H + s.v * (t + 8)) % H; x = x0 + s.p[:, 0] * (x1 - x0) + 0.16 * np.sin(1.7 * t + s.f[:, 0]); z = z0 + s.p[:, 2] * (z1 - z0) + 0.13 * np.cos(1.4 * t + s.f[:, 1]); return np.stack([x, y, z], 1)

    def livrar(s, t, de, rostos, raio=0.21):
        """Para a imagem que vai ficar parada na tela: some do plano inteiro o papel que, no instante `t`, passaria na frente de um rosto visto de `de`. `rostos`: (centro, folga para cima e para baixo)."""
        P = s.onde(t) - de
        for c, alto in rostos:
            r = np.asarray(c, float) - de; L = np.linalg.norm(r); k = P @ (r / L); Q = P * (L / np.maximum(k, 1e-3))[:, None] - r; s.t[(k > 0) & (k < L + 0.1) & (np.hypot(Q[:, 0], np.maximum(np.abs(Q[:, 1]) - alto, 0)) < raio)] = 0

    def em(s, t):
        a, b = s.w[:, 0] * t * 1.6 + s.f[:, 1], s.w[:, 1] * t * 1.3 + s.f[:, 2]
        U = np.stack([np.cos(a), np.zeros(s.n), np.sin(a)], 1) * s.t[:, None]; V = np.stack([-np.sin(a) * np.sin(b), np.cos(b), np.cos(a) * np.sin(b)], 1) * s.t[:, None] * 0.62; s.por(s.onde(t), U, V)


class Fogos(Papel):
    """Fogos de artifício distantes: cada estouro abre, cai um pouco e some."""

    def __init__(s, sc, estouros, semente=9, n=90):
        s.e = estouros; s.k = n; super().__init__(sc, "fogos", n * len(estouros), [e[2] for e in estouros], 9.0, semente); g = s.g; s.me.polygons.foreach_set("material_index", np.repeat(np.arange(len(estouros)), n)); d = g.normal(size=(n * len(estouros), 3)); s.d = d / np.linalg.norm(d, axis=1, keepdims=True) * g.uniform(0.72, 1.0, (len(d), 1))

    def em(s, t):
        P, T = np.zeros((s.n, 3)), np.zeros(s.n)
        for i, (t0, p, _, r) in enumerate(s.e):
            q = slice(i * s.k, (i + 1) * s.k); u = t - t0; vivo = 0 < u < 1.9; abre = 1 - math.exp(-3.4 * max(u, 0)); P[q] = np.array(p) + s.d[q] * r * abre - np.array([0, 0.55 * max(u, 0) ** 2 * r * 0.35, 0]); T[q] = 0.030 * r * (1 - lim((u - 0.5) / 1.4)) if vivo else 0
            brilho(s.mats[i], 13.0 * (1 - lim((u - 0.7) / 1.2)) if vivo else 0)
        d = s.d * [1, 1, 0]; d = d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6); s.por(P, d * T[:, None] * 3.4, np.stack([-d[:, 1], d[:, 0], d[:, 2]], 1) * T[:, None] * 0.55)


class Sirenes:
    """Giroflex: vermelho e azul em ondas suaves e alternadas (pouco menos de uma volta por segundo)."""

    def __init__(s, sc, lugares, forca=260, domos=True):
        s.v, s.a = material("sirene_v", "#ff1420"), material("sirene_a", "#1746ff"); s.l = []
        for i, (x, y, z) in enumerate(lugares):
            s.l.append((luz(sc, "ponto", (x - 0.25, y, z), 0, "#ff1a26", tam=0.18), luz(sc, "ponto", (x + 0.25, y, z), 0, "#2250ff", tam=0.18), i * 0.21, forca))
        if domos:
            for o in bpy.data.objects:
                for n, m in (("sirene_v", s.v), ("sirene_a", s.a)):
                    if o.type == "MESH" and o.name.startswith(n):
                        o.data.materials.clear(); o.data.materials.append(m)

    onda = staticmethod(lambda t, f: max(0.0, math.sin(2 * PI * (t * 0.95 + f))) ** 1.6)

    def em(s, t, k=1.0):
        brilho(s.v, 0.5 + 16 * s.onda(t, 0) * k); brilho(s.a, 0.5 + 16 * s.onda(t, 0.5) * k)
        for v, a, f, e in s.l:
            v.data.energy = e * s.onda(t, f) * k; a.data.energy = e * 1.25 * s.onda(t, f + 0.5) * k


def festeja(a, t, modo="braços", fase=0.0, pulo=0.06):
    """Gente comemorando: pula, bate palma, dança ou balança bandeira, cada um no seu ritmo."""
    b = getattr(a, "base", None) or (a.pos.copy(), a.ry); a.base = b; r = 2 * PI * (t * 1.08 + fase); u = 0.5 + 0.5 * math.sin(r); a.limpo(); y = 0.0
    if modo == "braços":
        a.gesto("Torcida", t + fase); a.gesto("Torcida2", t + fase, u); y = pulo * abs(math.sin(r / 2 + 0.6))
    elif modo == "palmas":
        v = 0.5 + 0.5 * math.sin(2 * PI * (t * 2.1 + fase)); a.gesto("Palmas", t + fase); a.gesto("Palmas2", t + fase, v ** 0.8); y = pulo * 0.4 * abs(math.sin(r / 2))
    elif modo == "bandeira":
        a.gesto("Torcida2", t + fase, 1, ["tronco", "pernas"]); a.gesto("Torcida", t + fase, 1, "braço_r"); a.gesto("Torcida2", t + fase, 0.25 + 0.5 * u, "braço_r"); a.gesto("Torcida2", t + fase, 0.0, "braço_l"); y = pulo * 0.7 * abs(math.sin(r / 2))
    elif modo == "dança":
        a.gesto("Danca", t + fase)
    a.girar("spine_02", (0, 0, 1), 3.0 * math.sin(r / 2)); a.girar("neck_01", (1, 0, 0), -5 + 4 * math.sin(r / 2 + 1)); a.rosto(sorriso=0.85, boca_aberta=0.22 + 0.30 * u, sobrancelha_surpresa=0.35); a.lugar(b[0][0], b[0][2], b[1], b[0][1] + y); return a


def palma(a, l):
    """Meio da palma da mão, no mundo."""
    a.fk(); return a.no_mundo(a.T[a.i[f"hand_{l}"]] * 0.35 + a.T[a.i[f"middle_01_{l}"]] * 0.65)


def bandeira(o, a, t, fase, l="r"):
    o.em(palma(a, l), a.ry + 0.35 * math.sin(2 * PI * (t * 0.9 + fase)) + PI, 0.12, 0.45 * math.sin(2 * PI * (t * 0.9 + fase)))


olho = lambda a, y=0.0: a.no_mundo(a.T[a.i["Head"]] + a.W[a.i["Head"]] @ a.R0[a.i["Head"]].T @ np.array([0, -0.09, 0.09 + y]))
alto = lambda nome: CABECA[nome] * ESCALA                                      # altura do alto da cabeça, em metros


# ───────────────────────── VITÓRIA ─────────────────────────
@plano("vitoria", 0.0, 6.9)
def v1(_):
    """Estúdio de TV: a última urna chega e o Cláudio anuncia."""
    sc, info = abrir("estudio"); tirar("S"); apagar(0.75); a = Ator(sc, "claudio", 0.42, -2.78, 0.16, 0.12); voz = Voz("filme-vitoria.n1", 0.5); cam = camera(sc, 33, 2.2)
    luz(sc, "area", (2.6, 2.7, 0.2), 120, "#ffe9cf", (0.42, 1.55, -2.78), 0.9); luz(sc, "area", (-1.6, 2.4, -0.4), 45, "#cfe0ff", (0.42, 1.5, -2.78), 0.9); luz(sc, "foco", (0.0, 2.85, -3.6), 130, "#bfe8ff", (0.42, 1.6, -2.78), 0.10, 60)
    faltando = [o for o in bpy.data.objects if o.name.startswith("faltando")]

    def q(t):
        a.limpo(); f = voz.falando(t); a.gesto("Parado", t); a.gesto("Falando", t * 0.9 + 0.4, f); p = mix((1.62, 1.66, 0.95), (1.05, 1.60, -0.35), suave(t, -1.0, 7.4)) + na_mao(t, 0.25)
        a.girar("spine_03", (1, 0, 0), 2.0); a.olhar(p, 0.85); a.fala(voz, t); a.rosto(sorriso=0.22 + 0.45 * suave(t, 4.2, 5.4), sobrancelha_surpresa=0.35 * pulso(t, 1.6, 2.1, 3.0, 3.6) + 0.45 * suave(t, 4.0, 4.8)); a.aplicar(t)
        for o in faltando:
            o.hide_render = t >= 1.75
        enquadrar(cam, p, mix((0.16, 1.52, -2.9), (0.26, 1.56, -2.9), suave(t, 0, 7)), olho(a), 34)
    return sc, q


PLATEIA = (("fig_moca", -1.62, 1.25, "bandeira"), ("fig_operario", -0.78, 1.75, "braços"), ("fig_senhora", 1.30, 1.20, "palmas"), ("fig_rapaz", 2.05, 1.55, "bandeira"), ("juninho", -2.35, 0.95, "braços"), ("fig_enfermeira", 0.42, 0.62, "palmas"))


@plano("vitoria", 6.9, 10.9, True)
def v2(av):
    """Festa na praça: quem venceu, no palco, de braços erguidos."""
    sc, info = abrir("praca"); tirar("luzinhas_frente"); ceu(sc, NOITE, 0.55); apagar(0.10, 1.0); X, Z, Y = 0.72, -1.78, 0.62; a = Ator(sc, av, X, Z, -0.10, Y); h = alto(av); cam = camera(sc, 31, 1.6)
    luz(sc, "foco", (-2.6, 4.6, 2.6), 600, "#ffe2b4", (X, 1.9, Z), 0.25, 34); luz(sc, "foco", (3.2, 4.2, -3.4), 700, "#ffd08a", (X, 2.0, Z), 0.15, 40); luz(sc, "foco", (-2.6, 3.4, -3.2), 420, "#7fe0a0", (X, 1.8, Z), 0.15, 46); luz(sc, "area", (-0.4, 3.0, -1.0), 90, "#fff0d8", (0.0, 2.0, -3.1), (3.4, 0.4)); luz(sc, "area", (0, 4.2, 3.6), 70, "#8fa8ff", (0, 1.4, 1.2), 2.5)
    povo = [(Ator(sc, n, x, z, PI + 0.12 * (i % 3 - 1), -0.12), m, i * 0.37) for i, (n, x, z, m) in enumerate(PLATEIA)]; bs = [Objeto(sc, "bandeirinha") if m == "bandeira" else None for _, m, _ in povo]; papel = Confete(sc, 420, (-3.2, 3.6, -0.2, 4.2, -3.2, 2.4))
    fogos = Fogos(sc, [(6.7, (-2.2, 5.5, -12), "#ffd34a", 1.7), (7.6, (4.3, 5.7, -13), "#4be08a", 1.8), (8.5, (0.6, 5.9, -13), "#7fb0ff", 1.9), (9.4, (5.2, 5.4, -12), "#ff8a5a", 1.7), (9.9, (-1.6, 5.8, -12), "#ffd34a", 1.7)])

    def q(t):
        a.limpo(); u = 0.5 + 0.5 * math.sin(2 * PI * 1.05 * (t - 6.9) - 0.6); k = suave(t, 9.3, 9.9); a.gesto("Vitoria", t); a.gesto("Vitoria2", t, u * (1 - 0.5 * k)); a.gesto("Aberto", t, k); a.gesto("Aceno2", t, k * (0.5 + 0.5 * math.sin(2 * PI * 1.5 * t)), "braço_r"); a.gesto("Aceno", t, k * 0.55, "braço_r")
        a.girar("spine_02", (0, 1, 0), 9 * math.sin(1.5 * (t - 6.9))); a.girar("neck_01", (1, 0, 0), -4); a.lugar(X, Z, -0.10, Y + 0.035 * abs(math.sin(PI * 1.05 * (t - 6.9))) * (1 - k)); p = mix((-1.15, 2.16, 3.75), (-0.35, 2.10, 2.65), suave(t, 6.2, 11.6)) + na_mao(t, 1.2)
        a.olhar(mix((-2.2, 1.7, 3.5), (0.9, 1.7, 4.0), 0.5 + 0.5 * math.sin(1.1 * t)), 0.6); a.rosto(sorriso=1.0, boca_aberta=0.40 + 0.18 * u, sobrancelha_surpresa=0.45); a.aplicar(t)
        for (o, m, f), b in zip(povo, bs):
            festeja(o, t, m, f); o.aplicar(t)
            if b:
                bandeira(b, o, t, f)
        papel.em(t); fogos.em(t); enquadrar(cam, p, mix((X - 0.62, Y + h * 0.80, Z), (X - 0.40, Y + h * 0.80, Z), suave(t, 7, 11)), olho(a), 31)
    return sc, q


TURMA = (("celia", 0.10, 1.95, "palmas"), ("toninho", -0.92, 2.10, "braços"), ("juninho", 1.12, 2.05, "braços"), ("joana", 2.10, 2.30, "palmas"), ("fig_senhora", -1.98, 2.25, "bandeira"), ("fig_enfermeira", -1.40, 3.10, "braços"), ("fig_rapaz", 0.60, 3.05, "bandeira"), ("fig_moca", 1.68, 3.25, "bandeira"), ("fig_servidor", -0.40, 3.20, "palmas"), ("fig_senhor", 2.75, 3.20, "braços"), ("fig_enfermeiro", -2.60, 3.35, "braços"))


@plano("vitoria", 10.9, 14.3)
def v3(_):
    """O outro lado da festa: a equipe e o povo, com a cidade acesa ao fundo."""
    sc, info = abrir("praca"); ceu(sc, NOITE, 0.55); apagar(0.10, 1.0); cam = camera(sc, 38, 2.0); g = np.random.default_rng(4)
    luz(sc, "foco", (-1.8, 4.4, -2.6), 1300, "#ffe2b4", (-0.4, 1.3, 2.5), 0.3, 62); luz(sc, "foco", (3.0, 4.0, -1.6), 620, "#a8f0c0", (0.8, 1.2, 2.6), 0.3, 58); luz(sc, "area", (-3.2, 3.2, 6.4), 260, "#ffb870", (0, 1.4, 2.6), 1.2); luz(sc, "area", (3.4, 3.2, 6.2), 220, "#8fa8ff", (0, 1.4, 2.6), 1.2)
    povo = [(Ator(sc, n, x, z, PI + 0.0 - 0.10 * x, 0), m, float(g.random())) for n, x, z, m in TURMA]; bs = [Objeto(sc, "bandeirinha") if m == "bandeira" else None for _, m, _ in povo]; papel = Confete(sc, 460, (-3.4, 3.4, 0.0, 4.0, -0.2, 5.0), 11)

    def q(t):
        p = mix((-0.75, 2.02, -1.35), (0.60, 1.86, -1.05), suave(t, 10.2, 15.0)) + na_mao(t, 1.2)
        for (o, m, f), b in zip(povo, bs):
            festeja(o, t, m, f, 0.08); o.olhar((0.6 * math.sin(t + 6 * f), 2.3, -2.0), 0.7); o.aplicar(t)
            if b:
                bandeira(b, o, t, f)
        papel.em(t); enquadrar(cam, p, mix((-0.15, 1.34, 2.4), (0.25, 1.36, 2.4), suave(t, 10.2, 15.0)), (0, 1.5, 2.05), 38)
    return sc, q


def dia_no_palacio(sc):
    tirar("S", "fora_noite"); luz(sc, "area", (-3.2, 2.3, 2.0), 90, "#fff2dd", (0, 1.4, -1.0), 1.4); luz(sc, "area", (2.8, 2.5, 1.6), 55, "#dfeaff", (0, 1.4, -1.0), 1.4)


@plano("vitoria", 14.3, 18.0, True, fixa=True)
def v4(av):
    """Palácio, de dia: o ex-presidente ajeita a faixa em quem acaba de tomar posse."""
    sc, info = abrir("palacio"); dia_no_palacio(sc); a = Ator(sc, av, 0.62, -1.25, -0.30, faixa=True); g = Ator(sc, "augusto", -0.16, -1.12, 1.02); voz = Voz("filme-vitoria.n3", 14.6); cam = camera(sc, 30, 2.0); h = alto(av)
    luz(sc, "foco", (1.6, 2.7, -3.0), 200, "#ffe6bd", (0.4, 1.5, -1.2), 0.2, 60); atras = [(Ator(sc, n, x, z, r), f) for n, x, z, r, f in (("joana", 1.72, -2.55, -0.45, 0.1), ("juninho", -1.35, -2.75, 0.55, 0.45), ("fig_senhora", 2.45, -2.05, -0.75, 0.7))]

    def q(t):
        k = suave(t, 16.35, 16.95); a.limpo(); a.gesto("Parado", t); a.gesto("Peito", t, 0.95 * suave(t, 16.7, 17.3)); a.girar("neck_01", (1, 0, 0), 5 * (1 - k)); a.fk(); a.olhar(olho(g_fk(g)), 0.55 * (1 - 0.7 * k)); a.rosto(sorriso=0.45 + 0.4 * k); a.aplicar(t)
        ombro, peito = a.no_mundo(a.T[a.i["upperarm_r"]] + np.array([0.075, -0.075, 0.045])), a.no_mundo(a.T[a.i["spine_03"]] + np.array([-0.055, -0.185, 0.02])); g.limpo(); g.lugar(-0.16 - 0.30 * suave(t, 16.15, 17.0), -1.12, 1.02 - 0.20 * k); g.gesto("Solto", t); v = 0.5 + 0.5 * math.sin(2 * PI * 2.0 * t); g.gesto("Palmas", t, k, "braços"); g.gesto("Palmas2", t, k * v ** 0.8, "braços"); g.girar("spine_01", (1, 0, 0), 5 * (1 - k))
        puxa = 0.02 * math.sin(2 * PI * 0.9 * t); g.mao("r", peito + np.array([0, puxa, 0.03]), (-0.5, -1, 0.5), 1 - k, (0.75, 0.55, -0.25), (0.25, -0.2, -0.95)); g.mao("l", ombro + np.array([0, 0.03, 0.02]), (-0.6, -0.8, -0.4), 1 - k, (0.85, 0.15, 0.1), (0.1, -0.95, 0.1))
        g.fk(); g.olhar(mix(peito, olho(a), suave(t, 15.2, 15.9)), 0.9); g.fala(voz, t); g.rosto(sorriso=0.30 + 0.25 * k); g.aplicar(t)
        for o, f in atras:
            festeja(o, t, "palmas", f, 0.0); o.olhar((0.3, 1.6, -1.2), 0.8); o.aplicar(t)
        p = mix((0.86, 1.60, 2.15), (0.58, 1.58, 1.85), suave(t, 13.6, 18.6)) + na_mao(t, 0.35); enquadrar(cam, p, (0.22, 1.36, -1.2), olho(a), 31)
    q.quem = (a, g); return sc, q


def g_fk(a):
    a.fk(); return a


@plano("vitoria", 18.0, 21.6)
def v5(_):
    """O conselho do Augusto, de perto."""
    sc, info = abrir("palacio"); dia_no_palacio(sc); g = Ator(sc, "augusto", -0.16, -1.12, 0.72); voz = Voz("filme-vitoria.n3", 14.6); cam = camera(sc, 25, 1.8); luz(sc, "foco", (-1.6, 2.7, -3.0), 210, "#ffe6bd", (-0.16, 1.6, -1.1), 0.2, 60)
    atras = [(Ator(sc, n, x, z, r), f) for n, x, z, r, f in (("juninho", -1.35, -2.75, 0.55, 0.45), ("fig_moca", 0.75, -2.95, -0.1, 0.2))]

    def q(t):
        g.limpo(); g.gesto("Solto", t); g.gesto("Falando", t * 0.85, 0.8 * voz.falando(t), "braços"); g.girar("neck_01", (0, 1, 0), 3 * math.sin(0.9 * t)); g.fk(); g.olhar((1.15, 1.70, 0.35), 0.95); g.fala(voz, t); g.rosto(sorriso=0.28 + 0.45 * suave(t, 20.4, 21.2), sobrancelha_surpresa=0.4 * pulso(t, 18.8, 19.2, 20.0, 20.5)); g.aplicar(t)
        for o, f in atras:
            festeja(o, t, "palmas", f, 0.0); o.aplicar(t)
        p = mix((0.74, 1.66, 1.25), (0.58, 1.65, 0.98), suave(t, 17.4, 22.2)) + na_mao(t, 0.4); enquadrar(cam, p, (-0.08, alto("augusto") * 0.93, -1.12), olho(g), 25)
    return sc, q


@plano("vitoria", 21.6, 24.4)
def v6(_):
    """A Célia, de caderno na mão, continua de olho."""
    sc, info = abrir("palacio"); dia_no_palacio(sc); c = Ator(sc, "celia", 1.35, -1.55, -0.42); voz = Voz("filme-vitoria.n4", 22.0); cam = camera(sc, 26, 1.8); luz(sc, "foco", (2.8, 2.7, -2.9), 200, "#ffe6bd", (1.35, 1.4, -1.5), 0.2, 60); a = Ator(sc, "joana", 2.35, -2.35, -0.55)

    def q(t):
        c.limpo(); c.gesto("Parado", t); c.gesto("Falando", t * 0.95, 0.75 * voz.falando(t)); c.fk(); c.olhar((0.30, 1.42, 0.7), 0.95); c.fala(voz, t); c.rosto(sorriso=0.75, sobrancelha_surpresa=0.30 + 0.25 * math.sin(2.2 * t)); c.aplicar(t, 0.0); festeja(a, t, "palmas", 0.3, 0.0); a.aplicar(t)
        p = mix((0.42, 1.48, 1.02), (0.55, 1.47, 0.80), suave(t, 21.0, 25.0)) + na_mao(t, 0.4); enquadrar(cam, p, (1.32, alto("celia") * 0.90, -1.55), olho(c), 26)
    return sc, q


@plano("vitoria", 24.4, 28.6, True)
def v7(av):
    """Retrato da posse: a faixa, a bandeira e o sorriso. Com os dois mais altos a câmera para antes, para a mão do aceno caber no quadro."""
    sc, info = abrir("palacio"); dia_no_palacio(sc); a = Ator(sc, av, -0.55, -1.75, 0.10, faixa=True); h = alto(av); longe, acima = {"av1": (0.26, 0.05), "av5": (0.42, 0.05)}.get(av, (0.0, 0.0)); cam = camera(sc, 30, 1.8); luz(sc, "foco", (0.9, 2.75, -3.1), 260, "#ffe0ae", (-0.55, 1.5, -1.75), 0.2, 60); luz(sc, "foco", (-2.6, 2.7, -2.9), 160, "#ffe6bd", (-0.55, 1.4, -1.75), 0.2, 60); papel = Confete(sc, 90, (-1.9, 1.1, 0.0, 3.0, -2.6, -0.6), 21, luz_=0.03)

    def q(t):
        k = suave(t, 25.6, 26.3) * (1 - 0.0); a.limpo(); a.gesto("Parado", t); a.gesto("Aceno", t, k, "braço_r"); a.gesto("Aceno2", t, k * (0.5 + 0.5 * math.sin(2 * PI * 1.15 * (t - 25.6) - PI / 2)), "braço_r"); p = mix((0.16, 1.54, 1.75), (-0.16, h * 0.90, 0.92 + longe), suave(t, 23.8, 29.4)) + na_mao(t, 0.35)
        a.girar("neck_01", (0, 0, 1), 3); a.fk(); a.olhar(p, 0.9); a.rosto(sorriso=0.75 + 0.25 * k, sobrancelha_surpresa=0.18); a.aplicar(t); papel.em(t); enquadrar(cam, p, mix((-0.55, h * 0.74 + acima, -1.75), (-0.60, h * 0.83 + acima, -1.75), suave(t, 23.8, 29.4)), olho(a), 30)
    return sc, q


# ───────────────────────── PRISÃO ─────────────────────────
def fachada_de_madrugada(sc, info, forca=420):
    ceu(sc, MADRUGADA, 0.42); apagar(0.0, 1.0); luz(sc, "sol", (-14, 3.2, 6), 0.55, "#ffb48a", (0, 1, 0), 0.10); luz(sc, "area", (0, 2.6, -3.3), 160, "#ffc98a", (0, 0.6, 2.5), (1.9, 2.8))
    for x, z in info["postes"]:
        luz(sc, "ponto", (x, 3.05, z), 60, "#ffd6a0", tam=0.12)
    for x in (-2.4, 2.4):
        luz(sc, "foco", (x, 0.75, -0.7), 90, "#ffd9a8", (x * 0.7, 4.6, -2.4), 0.12, 70)
    return Sirenes(sc, [(x + 0.4 * math.cos(r), 2.35, z - 0.4 * math.sin(r)) for x, z, r in info["viaturas"]], forca)


@plano("prisao", 0.0, 6.7)
def p1(_):
    """Madrugada: as viaturas na frente do palácio e os agentes subindo."""
    sc, info = abrir("fachada"); tirar("cones"); sir = fachada_de_madrugada(sc, info); cam = camera(sc, 40, 4.0); grupo = [Ator(sc, n, x, z, PI) for n, x, z in (("pedro", 0.15, 8.9), ("agente1", -0.95, 9.5), ("agente2", 1.25, 9.6), ("agente3", 0.35, 10.6))]; v = grupo[1].velocidade("Andar"); vs = [o.velocidade("Andar") for o in grupo]; fs = (0.0, 0.31, 0.62, 0.17); z0 = [o.pos[2] for o in grupo]; x0 = [o.pos[0] for o in grupo]
    luz(sc, "area", (3.4, 2.8, 12.5), 130, "#a9bcff", (0, 1.0, 5.5), 1.6)

    def q(t):
        for o, f, w, z, x in zip(grupo, fs, vs, z0, x0):
            o.limpo(); o.gesto("Andar", t * v / w + f); o.lugar(x * (1 - 0.35 * suave(t, 0, 7)), z - v * t, PI); o.fk(); o.aplicar(t)
        sir.em(t); p = mix((2.9, 2.35, 13.2), (1.25, 1.75, 10.9), suave(t, -0.8, 7.6)) + na_mao(t, 0.8); enquadrar(cam, p, mix((0.35, 2.35, 0), (0.0, 1.95, 0), suave(t, 0, 7)), mix((0.2, 1.4, 8.0), (0, 1.4, 0.5), suave(t, 0, 6)), 40)
    return sc, q


ESTRADO, ASSENTO = 0.42, 0.56


def no_trono(sc, av):
    """Quem reina, sentado: mesma conta da coroação do jogo (Coroacao.tsx)."""
    a = Ator(sc, av, 0, 0.03, 0); a.limpo(); a.gesto("Trono", 0); a.fk(); quadril = float(a.T[a.i["pelvis"]][2]); a.Y = ESTRADO + max(0.03, ASSENTO - 0.02 - (quadril - 0.11)); a.lugar(0, 0.03, 0, a.Y); a.fk(); a.topo = float(olho(a)[1]); return a


def luz_do_trono(sc):
    ceu(sc, [(-1, "#2a2438"), (0, "#5a4c74"), (1, "#7a6a94")], 0.20); apagar(0.0, 1.0); luz(sc, "foco", (-2.2, 4.4, 4.2), 820, "#ffdca8", (0, 1.5, 0), 0.3, 46); luz(sc, "foco", (2.4, 4.4, -1.2), 260, "#ffc880", (0, 1.6, 0.2), 0.2, 60)
    for s in (-1, 1):
        luz(sc, "ponto", (s * 1.72, 1.86, 0.32), 26, "#ff8a3a", tam=0.08); luz(sc, "ponto", (s * 2.3, 2.6, -1.4), 26, "#a07aff", tam=0.3)


@plano("prisao", 6.7, 9.3, True)
def p2(av):
    """No trono, de coroa: até alguém bater à porta."""
    sc, info = abrir("trono"); luz_do_trono(sc); a = no_trono(sc, av); coroa = Coroa(sc, a); sir = Sirenes(sc, [(2.6, 2.4, 6.0)], 300, False); fria = luz(sc, "foco", (0.4, 2.0, 8.0), 0, "#bcd2ff", (0, 1.7, 0), 0.4, 40); cam = camera(sc, 31, 2.4)

    def q(t):
        k = suave(t, 7.15, 7.5); a.limpo(); a.gesto("Trono", t); a.girar("spine_02", (1, 0, 0), -4 + 9 * k); a.girar("neck_01", (0, 0, 1), 7 * (1 - k)); a.fk(); a.olhar(mix((-1.2, 1.9, 4.0), (0.15, 1.75, 7.5), k), 0.85); a.rosto(sorriso=0.75 * (1 - k), olhos_abertos=0.95 * k, sobrancelha_surpresa=0.9 * k, boca_o=0.75 * pulso(t, 7.2, 7.45, 8.7, 9.2), boca_triste=0.35 * suave(t, 8.5, 9.0)); a.aplicar(t, 0.55 * (1 - k), 1 - k); coroa.na_cabeca(0.0, 0.10 * pulso(t, 7.2, 7.35, 7.5, 7.8))
        sir.em(t, suave(t, 6.9, 7.3)); fria.data.energy = 900 * suave(t, 7.0, 7.4); p = mix((0.95, 1.95, 4.15), (0.42, 1.90, 2.95), suave(t, 6.4, 9.6)) + na_mao(t, 0.5); enquadrar(cam, p, mix((0, 1.62, 0.1), (0, a.topo - 0.10, 0.2), suave(t, 6.6, 9.0)), olho(a), 31)
    return sc, q


@plano("prisao", 9.3, 11.4)
def p3(_):
    """A porta se abriu: o Pedro mostra o mandado, com os agentes atrás."""
    sc, info = abrir("trono"); ceu(sc, [(-1, "#2a2438"), (0, "#5a4c74"), (1, "#7a6a94")], 0.22); apagar(0.0, 1.0); voz = Voz("filme-prisao.n2", 7.55); cam = camera(sc, 33, 2.4); sir = Sirenes(sc, [(-0.8, 2.6, 11.5)], 520, False)
    luz(sc, "area", (0, 2.3, 10.4), 520, "#a9c4ff", (0, 1.0, 4.0), (2.4, 3.0)); luz(sc, "area", (-1.8, 2.8, 1.6), 95, "#ffd9a8", (0.2, 1.4, 5.0), 1.0); luz(sc, "area", (2.4, 2.4, 2.6), 45, "#c9d8ff", (0.2, 1.4, 5.0), 1.0)
    pe = Ator(sc, "pedro", 0.05, 4.75, PI); ag = [(Ator(sc, n, x, z, PI + r), f) for n, x, z, r, f in (("agente1", 1.02, 5.75, 0.05, 0.0), ("agente2", -0.98, 5.85, -0.05, 0.4), ("agente3", 0.30, 6.75, 0.0, 0.7))]; papel = Objeto(sc, "mandado", 1.15)

    def q(t):
        pe.limpo(); pe.gesto("Parado", t); pe.gesto("Mandado", t, suave(t, 8.9, 9.6)); pe.fk(); pe.olhar((0.0, 2.0, 0.3), 0.9); pe.fala(voz, t); pe.rosto(sobrancelha_raiva=0.25); pe.aplicar(t); m = palma(pe, "r"); papel.em(m + np.array([0.02, 0.02, -0.02]), PI - 0.10, 0.10, 0.03 * math.sin(3 * t))
        for o, f in ag:
            o.limpo(); o.gesto("Parado", t + f); o.fk(); o.olhar((0.0, 1.9, 0.3), 0.8); o.aplicar(t)
        sir.em(t); p = mix((-0.55, 1.62, 1.55), (-0.38, 1.60, 1.90), suave(t, 8.8, 11.8)) + na_mao(t, 0.7); enquadrar(cam, p, (0.06, 1.40, 4.75), olho(pe), 33)
    return sc, q


@plano("prisao", 11.4, 13.4, True)
def p4(av):
    """Mãos ao alto, e a coroa cai."""
    sc, info = abrir("trono"); luz_do_trono(sc); a = no_trono(sc, av); coroa = Coroa(sc, a); sir = Sirenes(sc, [(2.6, 2.4, 6.0), (-2.8, 2.4, 5.0)], 300, False); luz(sc, "foco", (0.4, 2.0, 8.0), 900, "#bcd2ff", (0, 1.7, 0), 0.4, 40); cam = camera(sc, 30, 2.4); solta = []

    def q(t):
        k = suave(t, 11.45, 11.85); a.limpo(); a.gesto("Trono", t); a.gesto("TronoRendido", t, k); a.girar("spine_02", (1, 0, 0), 3 - 5 * k); a.girar("neck_01", (0, 0, 1), -9 * pulso(t, 11.6, 11.8, 12.3, 12.8)); a.fk(); a.olhar((0.1, 1.72, 6.0), 0.8); a.rosto(olhos_abertos=1.0, sobrancelha_medo=0.9, boca_triste=0.6, boca_aberta=0.25 * pulso(t, 11.5, 11.7, 12.3, 12.7)); a.aplicar(t, 0.0, 0.0)
        T0 = 11.72; G = coroa.na_cabeca(0.0, 0.42 * suave(t, 11.5, T0))
        if t > T0:                                                               # escorrega, tomba e quica no degrau
            if not solta:
                solta.append(G)
            u = t - T0; M = solta[0].copy(); P = M[:3, 3].copy(); chao = 0.42 + 0.17; vx, vz, vy = 0.62, 0.95, 0.55; y0 = P[2]; tq = (vy + math.sqrt(vy * vy + 2 * 9.8 * (y0 - chao))) / 9.8
            if u < tq:
                y = y0 + vy * u - 4.9 * u * u
            else:
                w = u - tq; vq = 1.7; tq2 = 2 * vq / 9.8; y = chao + vq * w - 4.9 * w * w if w < tq2 else 0.14 + 0.17
            M[:3, :3] = gira((0.55, 0.0, -0.84), 0) @ gira((0.84, 0.54, 0.0), 5.2 * u) @ M[:3, :3]; M[:3, 3] = (P[0] + vx * u, P[1] - vz * u, y); coroa.ob.matriz(M)
        sir.em(t); p = mix((-0.62, 1.78, 3.05), (-0.45, 1.80, 2.75), suave(t, 11.0, 13.8)) + na_mao(t, 0.8); enquadrar(cam, p, (0.06, a.topo - 0.16, 0.15), olho(a), 31)
    return sc, q


@plano("prisao", 13.4, 17.0)
def p5(_):
    """O Toninho tenta sair de fininho, com a marmita."""
    sc, info = abrir("palacio"); tirar("S", "fora_dia"); apagar(0.03); ceu(sc, [(-1, "#0d1226"), (0, "#26305a"), (1, "#121a3a")], 0.35); n = Ator(sc, "toninho", -2.0, -0.6, PI / 2); voz = Voz("filme-prisao.n3", 13.6); caixa = Objeto(sc, "marmita", 1.05); sir = Sirenes(sc, [(0.6, 1.9, -4.6), (-3.3, 1.8, -4.2)], 420, False); cam = camera(sc, 32, 2.4)
    luz(sc, "foco", (1.9, 2.75, 1.9), 270, "#ffd9a0", (0.1, 1.15, -0.6), 0.25, 50); luz(sc, "area", (0.4, 2.2, -4.2), 60, "#7f9cff", (0, 1.0, 0), (3.0, 2.0)); v = n.velocidade("MarmitaFininho"); nota = Papel(sc, "nota", 1, ["#5fae78"], 0.02, 1); PARA = 14.35

    def q(t):
        k = suave(t, PARA - 0.15, PARA + 0.35); d = max(0.2, v) * 1.5; x = -1.25 + d * (min(t, PARA) - 13.4) + (0.12 * suave(t, PARA, PARA + 0.3)); sai = suave(t, 16.55, 17.1); x += 0.35 * sai; n.limpo(); n.gesto("MarmitaFininho", t * 1.5); n.gesto("Marmita", t, k * (1 - 0.7 * sai)); n.lugar(x, -0.6, PI / 2 - 1.12 * k * (1 - sai)); p = mix((0.55, 1.36, 2.55), (0.45, 1.40, 2.15), suave(t, 13.0, 17.4)) + na_mao(t, 0.8)
        n.girar("spine_03", (1, 0, 0), 5 * k); n.fk(); n.olhar(mix((3.0, 1.2, -0.6), p, k * (1 - sai)), 0.95); n.fala(voz, t); n.rosto(olhos_abertos=0.55 * k, sobrancelha_surpresa=0.75 * k, sobrancelha_medo=0.35, sorriso=0.45 * suave(t, 15.6, 16.4)); n.aplicar(t); n.fk(); e, r = palma(n, "l"), palma(n, "r"); d_ = e - r; caixa.em((e + r) / 2 + np.array([0, -0.045, 0]), math.atan2(-d_[2], d_[0]), 0.05)
        u = max(0.0, t - 14.75); c = (e + r) / 2 * 0 + np.array([0.28, 1.02, -0.30]); y = max(0.012, c[1] - 0.42 * u); w = 1.0 if y > 0.02 else 0.0; P = np.array([[c[0] + 0.12 * math.sin(3.4 * u) * w, y, c[2] + 0.05 * u * w]]); an = 0.9 * math.sin(3.4 * u + 0.6) * w; esc = 1.0 if u > 0 else 0.0
        nota.por(P, np.array([[math.cos(an), math.sin(an), 0]]) * 0.075 * esc, np.array([[0, 0, 1.0]]) * 0.034 * esc); sir.em(t, 0.9); enquadrar(cam, p, mix((-0.35, 1.12, -0.6), (0.12, 1.22, -0.6), suave(t, 13.4, 15.0)), olho(n), 32)
    return sc, q


@plano("prisao", 17.0, 22.0, True)
def p6(av):
    """Da coroa à viatura: algemas, agentes e a imprensa."""
    sc, info = abrir("fachada"); tirar("cones"); sir = fachada_de_madrugada(sc, info, 380); a = Ator(sc, av, 0, 0.6, 0); h = alto(av); e, d = Ator(sc, "agente1", -0.72, 0.5, 0.05), Ator(sc, "agente2", 0.72, 0.45, -0.05); atras = Ator(sc, "agente3", 0.55, -0.9, 0); cam = camera(sc, 31, 2.2); v = 0.86 * a.velocidade("Algemado"); ve, vd, vt = e.velocidade("Conduz"), d.velocidade("Conduz2"), atras.velocidade("Andar"); va = a.velocidade("Algemado")
    al, ar, co = Objeto(sc, "algema_l", 1.1), Objeto(sc, "algema_r", 1.1), Objeto(sc, "corrente"); chave = luz(sc, "area", (1.0, 2.6, 5.0), 85, "#ffe4c4", (0, 1.3, 0), 1.0); fl = [luz(sc, "ponto", (x, 1.65, 0), 0, "#f4f8ff", tam=0.06) for x in (-1.35, 1.45)]; disparos = ((17.35, 0), (18.0, 1), (18.75, 0), (19.4, 1), (20.05, 1), (20.8, 0), (21.45, 1))
    mics = [Objeto(sc, f"mic_{k}", 1.35) for k in "abcd"]

    def q(t):
        u = t - 17.0; z = 0.55 + v * u; a.limpo(); a.gesto("Algemado", u * v / va + 0.1); a.girar("spine_03", (1, 0, 0), 7); a.girar("neck_01", (1, 0, 0), 5); a.lugar(0, z, 0); a.fk(); p = np.array([0.42 - 0.10 * u, 1.64 - 0.02 * u, z + 4.0 - 0.10 * u]) + na_mao(t, 2.0); levanta = pulso(t, 18.9, 19.5, 20.9, 21.5); a.olhar(mix((0.5, 0.2, z + 1.6), p, levanta), 0.75); a.rosto(boca_triste=0.95, sobrancelha_medo=0.75, olhos_abertos=0.25 * levanta); a.aplicar(t, 0.22 * (1 - levanta))
        be, bd = a.onde("upperarm_r", (0, 0, 0)) * 0.42 + a.onde("lowerarm_r") * 0.58, a.onde("upperarm_l") * 0.42 + a.onde("lowerarm_l") * 0.58
        for o, x, gs, w, l, alvo, f in ((e, -0.70, "Conduz", ve, "l", be, 0.35), (d, 0.70, "Conduz2", vd, "r", bd, 0.62)):
            o.limpo(); o.gesto(gs, u * v / w + f); o.lugar(x, z - 0.10, 0.10 if x < 0 else -0.10); s = -1 if l == "l" else 1; o.fk(); o.mao(l, alvo + np.array([s * 0.085, 0.0, 0.03]), (0.25 * -s, -1, -0.3), 1.0, (-s * 0.55, 0.10, 0.80), (-s * 0.80, 0.0, -0.55)); o.fk(); o.olhar((0.3 * x, 1.45, z + 4.0), 0.7); o.aplicar(t)
        atras.limpo(); atras.gesto("Andar", u * v / vt); atras.lugar(0.62, z - 1.5, 0); atras.aplicar(t)
        for l, ob in (("l", al), ("r", ar)):                                      # argola em volta do pulso
            k, c = a.i[f"hand_{l}"], a.i[f"lowerarm_{l}"]; eixo = a.H0[k] - a.H0[c]; eixo /= np.linalg.norm(eixo); M = np.eye(4); M[:3, :3] = _para(eixo) * 1.06 / 1.0; M[:3, 3] = a.H0[k] - eixo * 0.012; ob.matriz(a.matriz(f"lowerarm_{l}", M))
        a.fk(); pe_, pd_ = a.onde("hand_l"), a.onde("hand_r"); m, di = (pe_ + pd_) / 2, pd_ - pe_; L = float(np.linalg.norm(di)); C = np.eye(4); x_ = B(di) / L; y_ = np.cross([0, 0, 1.0], x_); y_ /= np.linalg.norm(y_); C[:3, :3] = np.stack([x_ * L * 0.9, y_, np.cross(x_, y_)], 1); C[:3, 3] = B(m + np.array([0, -0.025, 0.05])); co.matriz(C)
        for i, l in enumerate(fl):                                               # os fotógrafos ficam fora do quadro: só o clarão aparece
            l.location = B((-1.5 if i == 0 else 1.55, 1.72, z + 2.7)); l.data.energy = 0
        for t0, i in disparos:
            w = t - t0
            if 0 <= w < 0.16:
                fl[i].data.energy = 150 * (1 - w / 0.16)
        for i, m_ in enumerate(mics):
            s = (-1, 1, -1, 1)[i]; m_.em((0.18 * s + s * (0.24 + 0.12 * (i // 2)), 0.98 + 0.05 * math.sin(2.2 * t + i), z + 1.85 + 0.12 * i), PI + 0.4 * s, 0.75, 0.0)
        chave.location = B((1.2, 2.5, z + 4.2)); sir.em(t); enquadrar(cam, p, (0.0, 1.21, z), olho(a), 31)
    return sc, q


def _para(eixo):
    """Rotação que leva o eixo vertical do objeto (y do jogo, z do Blender) para `eixo`."""
    from palco import entre
    return entre(np.array([0, 0, 1.0]), eixo)


def bamboleio(u, C, esc, dura=1.7):
    """A coroa que acabou de cair roda bamba sobre a borda, cada vez mais depressa e mais rente ao chão, até assentar (como uma moeda).
    As voltas são 2u + 0,9u²; `trilha.py` usa a mesma conta para os tinidos."""
    k = lim(1 - u / dura); a = 0.60 * k ** 1.15; f = 2 * PI * (2.0 * u + 0.9 * u * u) if u < dura else 0.0; M = np.eye(4); M[:3, :3] = gira((math.cos(f), math.sin(f), 0), a) @ gira((0, 0, 1), 0.35 + 0.5 * min(u, dura)) * esc; M[:3, 3] = B((C[0], C[1] + 0.17 * esc * math.sin(a), C[2])); return M


@plano("prisao", 22.0, 27.0)
def p7(_):
    """A coroa no chão; ao fundo, o Guardião e o livro de contas."""
    sc, info = abrir("trono"); ceu(sc, [(-1, "#2a2438"), (0, "#5a4c74"), (1, "#7a6a94")], 0.20); apagar(0.0, 1.0); G = (-0.42, 0.28, 1.45); C = (0.30, 0.012, 4.45)
    luz(sc, "foco", (-1.0, 3.4, 6.4), 560, "#ffdca8", C, 0.12, 26); luz(sc, "area", (1.5, 1.1, 6.0), 9, "#ffe2b4", C, 0.5); luz(sc, "foco", (2.0, 3.6, 5.0), 1100, "#ffe9cf", (G[0], 1.9, G[2]), 0.25, 34); luz(sc, "area", (-2.3, 2.9, 3.9), 170, "#ffe0b8", (G[0], 1.6, G[2]), 1.8); luz(sc, "foco", (-2.6, 4.2, -0.6), 520, "#ffc880", (G[0], 1.7, G[2]), 0.2, 40); luz(sc, "foco", (2.6, 4.2, -0.8), 420, "#a9c4ff", (G[0], 1.7, G[2]), 0.2, 40)
    for s in (-1, 1):
        luz(sc, "ponto", (s * 1.72, 1.86, 0.32), 26, "#ff8a3a", tam=0.08)
    g = Ator(sc, "guardiao", G[0], G[2], 0.16, G[1]); voz = Voz("filme-prisao.n5", 22.0); sir = Sirenes(sc, [(3.4, 1.6, 7.4), (-3.4, 1.8, 7.0)], 300, False); coroa = Objeto(sc, "coroa", 1.12); livro = Objeto(sc, "livro", 1.0); cam = camera(sc, 36, 1.4)

    def q(t):
        g.limpo(); g.gesto("Parado", t); k = suave(t, 23.7, 25.5); p = mix(mix((0.62, 0.35, 6.35), (0.56, 0.37, 6.15), suave(t, 21.4, 24.4)), (0.50, 1.20, 5.85), suave(t, 23.6, 27.2)); g.fk(); peito = g.onde("spine_03", (0, 0.02, 0)); f = np.array([math.sin(0.16), 0, math.cos(0.16)]); lat = np.array([math.cos(0.16), 0, -math.sin(0.16)]); c = peito + f * 0.40 + np.array([0, -0.10 + 0.05 * k, 0])
        for l, s in (("l", 1), ("r", -1)):
            g.mao(l, c + lat * 0.19 * s - f * 0.05 + np.array([0, -0.10, 0]), lat * s + np.array([0, -1.0, 0]), 1.0, f * 0.75 + np.array([0, 0.35, 0]) - lat * 0.45 * s, np.array([0, 0.95, 0]) - lat * 0.3 * s)
        livro.em(c, 0.16, 0.0); g.fk(); g.olhar(mix(C, p, suave(t, 23.7, 24.4)), 0.85); g.fala(voz, t); g.aplicar(t); coroa.matriz(bamboleio(t - 22.0, C, 1.12)); sir.em(t)
        enquadrar(cam, p, mix((0.17, 0.83, 1.8), (-0.32, 1.98, 1.55), k), mix((C[0], 0.14, C[2]), olho(g), suave(t, 23.8, 24.7)), 44 - 19 * k)
    return sc, q
