"""Do lado de fora das salas: corredor, calçadas, jardim, praça e rua. Uma versão para o prédio de seis salas (nível 1) e outra
para os de cinco (níveis 2 a 7), com a praça da pedra fundamental no lugar vago. Coordenadas do terreno, não de uma sala."""
from __future__ import annotations

import math

import numpy as np

import artes as Q
import kit as K
import pecas as P
import plantas as V
from malha import Material

PI, TAU = math.pi, 2 * math.pi
SALAS_N = ((-10, -4.5, "S"), (0, -4.5, "S"), (10, -4.5, "S")); SALAS_S = ((-10, 4.5, "N"), (0, 4.5, "N"), (10, 4.5, "N"))
Y_CALCADA, Y_GRAMA, Y_RUA = -0.13, -0.20, -0.27


def plano(s, mat, x0, x1, z0, z1, y, passo=None, varia=0.0, mapa=True, semente=1, gira=False):
    """Chão liso; `passo` divide em quadros e `varia` muda um pouco o tom de cada ponto, para a textura não se repetir à vista."""
    m = Material(mat); nx, nz = (max(1, round((x1 - x0) / passo)), max(1, round((z1 - z0) / passo))) if passo else (1, 1); X, Z = np.linspace(x0, x1, nx + 1), np.linspace(z0, z1, nz + 1); v = np.array([(x, y, z) for z in Z for x in X]); f = [[j * (nx + 1) + i, (j + 1) * (nx + 1) + i, (j + 1) * (nx + 1) + i + 1, j * (nx + 1) + i + 1] for j in range(nz) for i in range(nx)]
    uv = v[:, (0, 2)] / m.escala; uv = uv[:, ::-1] if gira else uv; k = np.sin(v[:, 0] * 0.41 + semente) * np.cos(v[:, 2] * 0.53 + semente * 2) + 0.6 * np.sin(v[:, 0] * 1.13 - v[:, 2] * 0.87 + semente); c = 1 - varia * (0.5 + 0.5 * np.clip(k / 1.2, -1, 1)); return s.peca(mat, v, f, np.tile([0, 1.0, 0], (len(v), 1)), uv=uv, cor=np.repeat(c[:, None], 3, 1), mapa=mapa)


def predio(s, vagas):
    """O volume das salas, só para a luz: paredes do fundo e da esquerda em pé, as da frente rebaixadas (como o jogo mostra)."""
    with s.em(no="fantasma"):
        for x, z, porta in vagas:
            m = "liso#e4dccb~.9"; s.caixa(m, (x, -0.2, z), (9.6, 0.19, 7.0), 0.004, mapa=False); s.caixa(m, (x - 4.80, 0, z), (0.28, 2.9, 6.72), 0.004, mapa=False); s.caixa(m, (x + 4.80, 0, z), (0.28, 0.38, 6.72), 0.004, mapa=False)
            for a, b, y in (((-4.8, -1.905, 0), (1.905, 4.8, 0), (-1.9, 1.9, 2.35)) if porta == "N" else ((-4.8, 4.8, 0),)):
                s.caixa(m, (x + (a + b) / 2, y, z - 3.50), (b - a, 2.9 - y, 0.275), 0.004, mapa=False)
            for a, b in ((-4.8, -1.9), (1.9, 4.8)) if porta == "S" else ((-4.8, 4.8),):
                s.caixa(m, (x + (a + b) / 2, 0, z + 3.50), (b - a, 0.38, 0.275), 0.004, mapa=False)


def terreno(s):
    # calçada em volta do prédio, com guia de pedra
    for x0, x1, z0, z1 in ((-16.5, 16.5, -10.3, -7.9), (-16.5, 16.5, 7.9, 10.3), (-16.5, -14.7, -7.9, 7.9), (14.7, 16.5, -7.9, 7.9)):
        plano(s, "pedra#efe7d6", x0, x1, z0, z1, Y_CALCADA, 2.4, 0.10)
    s.caixa("concreto#8d8a84", (0, -0.36, 0), (32.8, 0.20, 20.4), 0.01, sem="b", mapa=False)
    for x, z, w, d in ((0, 10.42, 33.5, 0.24), (0, -10.42, 33.5, 0.24), (16.62, 0, 0.24, 20.6), (-16.62, 0, 0.24, 20.6)):
        s.caixa("pedra#d9d2c2", (x, -0.36, z), (w, 0.25, d), 0.012, mapa=True)
    # gramado
    gr = "grama#f2f6df@2.7"
    for x0, x1, z0, z1, k in ((-35, 35, -24, -10.5, 1), (-35, -16.7, -10.5, 10.5, 2), (16.7, 35, -10.5, 10.5, 3), (-35, 35, 10.5, 13.4, 4)):
        plano(s, gr, x0, x1, z0, z1, Y_GRAMA, 2.3, 0.34, semente=k)
    # passeio, guia e rua
    plano(s, "calcada#ded6c5@2.3", -35, 35, 13.6, 15.6, Y_CALCADA, 2.4, 0.12); s.caixa("pedra#cfc8b8@2.4", (0, -0.36, 13.5), (70, 0.25, 0.22), 0.012, mapa=True); s.caixa("pedra#cfc8b8@2.4", (0, -0.36, 15.72), (70, 0.24, 0.24), 0.012, mapa=True)
    plano(s, "asfalto#7b7e84@3.4", -35, 35, 15.84, 22.4, Y_RUA, 3.2, 0.14); s.caixa("pedra#cfc8b8@2.4", (0, -0.36, 22.5), (70, 0.24, 0.24), 0.012, mapa=True); plano(s, "calcada#ded6c5@2.3", -35, 35, 22.6, 24.4, Y_CALCADA, 2.4, 0.12)
    for i in range(-5, 6):
        s.quad("liso#efece2~.7", (i * 6 - 1.1, Y_RUA + 0.004, 19.2), (i * 6 + 1.1, Y_RUA + 0.004, 19.2), (i * 6 + 1.1, Y_RUA + 0.004, 19.04), (i * 6 - 1.1, Y_RUA + 0.004, 19.04))
    for i in range(7):                                                          # faixa de pedestres diante da entrada
        s.quad("liso#efece2~.7", (-7.4, Y_RUA + 0.005, 16.35 + i * 0.86), (-4.0, Y_RUA + 0.005, 16.35 + i * 0.86), (-4.0, Y_RUA + 0.005, 15.93 + i * 0.86), (-7.4, Y_RUA + 0.005, 15.93 + i * 0.86))
    # para lá do terreno: só grama, sem mapa, para a vista não acabar num vazio
    for x0, x1, z0, z1, k in ((-95, -35, -85, 24.4, 5), (35, 95, -85, 24.4, 6), (-35, 35, -85, -24, 7), (-95, 95, 24.4, 85, 8)):
        for a in np.arange(x0, x1 - 1, 32):
            for b in np.arange(z0, z1 - 1, 32):
                plano(s, "grama#e4ecc9@4", a, min(a + 32, x1), b, min(b + 32, z1), Y_GRAMA - 0.02, 8, 0.30, mapa=False, semente=k)
    for x0, x1 in ((-95, -35), (35, 95)):
        plano(s, "asfalto#7b7e84@6", x0, x1, 15.84, 22.4, Y_RUA + 0.055, 6.6, 0.1, mapa=False)


def frestas(s, vagas):
    """Entre duas salas vizinhas sobra um vão: uma soleira de pedra na altura das paredes rebaixadas."""
    c = {(x, z) for x, z, _ in vagas}
    for x, z in sorted(c):
        for q in (-1, 1):
            if (x + 10 * q, z) in c:
                if q > 0:
                    s.caixa("pedra#e9e2d3~.8", (x + 5, 0.27, z), (0.396, 0.10, 7.0), 0.004, sem="b", mapa=False)
            elif abs(x + 10 * q) < 11:                                         # do lado da praça: guia rente ao piso
                s.caixa("pedra#d9d2c2", (x + 4.955 * q, -0.2, z), (0.306, 0.206, 7.0), 0.004, sem="b", mapa=False)


def corredor(s):
    """O corredor central: granilite, faixa tátil, bancos entre as portas e avisos no chão."""
    s.caixa("concreto#b9b2a2", (0, -0.2, 0), (31.4, 0.194, 2.1), 0.006, sem="tb", mapa=False); plano(s, "granilite#efe7d6", -15.7, 15.7, -1.05, 1.05, 0.0, 2.1, 0.06)
    for z in (-0.985, 0.985):
        s.caixa("marmore_preto", (0, 0.0005, z), (31.3, 0.002, 0.085), 0.0005, sem="b", mapa=False)
    for x0, x1 in ((-15.2, -8.86), (-7.94, -3.21), (-2.29, 10.49), (11.41, 15.2)):      # piso tátil: faixa amarela com relevo
        s.caixa("liso#e9b92c~.62", ((x0 + x1) / 2, 0.0005, 0.0), (x1 - x0, 0.006, 0.24), 0.002, sem="b", mapa=False)
        for k in (-0.078, -0.026, 0.026, 0.078):
            s.caixa("liso#d8a51e~.62", ((x0 + x1) / 2, 0.006, k), (x1 - x0 - 0.04, 0.005, 0.022), 0.002, sem="b", mapa=False)
    for x in (-8.4, -2.75, 10.95):                                              # quadros de alerta diante das portas
        s.caixa("liso#d8a51e~.62", (x, 0.0005, 0.0), (0.92, 0.006, 0.40), 0.002, sem="b", mapa=False)
        K.no_chao(s, "alerta", x, 0.0, 0.90, 0.39, '<div style="width:100%;height:100%;background:radial-gradient(circle at 42% 38%,#ffe08a 0 22%,#b98a12 40%,#e0ac22 52%) 0 0/11.11% 25%"></div>', y=0.0072, ppm=200)
    for x, w, t in ((-10.9, 2.7, "MANTENHA A ESPERANÇA"), (-1.0, 2.5, "FALTA POUCO HÁ 12 ANOS"), (9.1, 2.9, "SAÍDA: PELA OUTRA ENTRADA")):
        K.no_chao(s, "piso" + t[:5], x, 0.62, w, 0.27, f'<div class="f c pb" style="background:#24407c;color:#fff;font-size:{min(62, 118 * w / 0.27 / len(t)):.0f}cqh;white-space:nowrap;letter-spacing:.02em">{t}</div>', y=0.0028, ppm=170)
    for x in (-13.35, -6.6, 3.5, 13.35):
        K.banco_madeira(s, 1.75, x, -0.70, 0.0)
    for x, t, e in ((-4.35, "ficus", 0.95), (6.35, "pachira", 0.80)):
        K.vaso(s, t, x, -0.66, e)
    for x, t in ((-7.45, "calathea"), (7.45, "samambaia")):                    # folha nenhuma pode atravessar a parede (face de fora em z = 0,86)
        K.vaso(s, t, x, 0.62, 0.8)
    K.bebedouro(s, 4.95, -0.80); K.lixeira(s, -5.35, -0.80, "liso#3f8f5a~.45"); K.lixeira(s, 5.45, -0.80, "liso#2a5be0~.45"); s.modelo("extintor", 2.35, 0, -0.86, 0, 1.0)
    for q, t, sub in ((-1, "ENTRADA", "pegue a senha e a paciência"), (1, "ENTRADA", "a saída fica do outro lado")):      # capachos e rampas
        with s.em(q * 16.35, Y_CALCADA, 0):
            s.prisma("concreto#c9c2b2", [(-0.65 * q, 0.0), (0.65 * q, 0.0), (-0.65 * q, 0.127)][::q], 2.1, -1.05, plano="xy", r=0.004)
        K.no_chao(s, f"capacho{q}", q * 14.55, 0.0, 1.35, 0.78, f'<div class="f c col" style="background:#2d3a2f;color:#e9e2c8;border:5cqh solid #b9a25a"><div class="pb" style="font-size:27cqh;line-height:1.1">{t}</div><div class="b" style="font-size:12.5cqh">{sub}</div></div>', ry=0.0, y=0.0125, ppm=200); s.caixa("carpete#2d3a2f", (q * 14.55, 0.0008, 0.0), (1.39, 0.011, 0.82), 0.003, sem="b", mapa=False)


def fundamental(s):
    """A praça no lugar da sala que falta: a pedra fundamental, lançada muitas vezes."""
    with s.em(0, 0, 4.5):
        s.caixa("pedra#cfc7b6", (0, -0.2, 0), (9.6, 0.194, 7.0), 0.01, sem="tb", mapa=False); plano(s, "calcada#efe9dc@1.9", -4.8, 4.8, -3.5, 3.5, 0.0, 2.4, 0.08)
        s.cil("pedra#e6dcc8", (0, 0.0, 0.1), 2.55, 0.008, seg=60, bisel=0.002); P.arco(s, "pedra#8a7660", 0, 0.1, 2.38, 2.55, 0, TAU, 0.008, 0.012, 60); P.arco(s, "pedra#8a7660", 0, 0.1, 1.72, 1.80, 0, TAU, 0.008, 0.012, 48)
        # espelho d'água
        P.arco(s, "marmore#f4eee2", 0, 0.1, 1.02, 1.26, 0, TAU, 0.0, 0.40, 48); s.cil("liso#3d6f7c~.04", (0, 0.27, 0.1), 1.03, 0.004, seg=48, bisel=0.001)
        s.caixa("pedra#b5a68f", (0, 0.20, 0.1), (0.98, 0.42, 0.82), 0.05, mapa=False); s.caixa("pedra#c4b59c", (0, 0.62, 0.1), (0.78, 0.34, 0.62), 0.06, mapa=False)
        with s.em(0, 0.42, 0.515, 0, -0.03):
            s.arte("fundamental", 0.88, 0.36, '<div class="f c col" style="background:linear-gradient(160deg,#c9a24a,#8f6a22);color:#2a1a08"><div class="pd" style="font-size:25cqh;line-height:1">PEDRA FUNDAMENTAL</div><div class="b" style="font-size:14.5cqh;margin-top:5cqh">lançada em 1987, 1998, 2006, 2014 e ontem</div></div>', ppm=330, asp=0.3)
        with s.em(0.06, 0.90, 0.08, 0.5, -0.16, 0.10):                          # a pá dourada, cravada
            s.cil(K.OURO, (0, 0.18, 0), 0.026, 1.05, seg=12); s.tubo(K.OURO, [(0, 1.21, 0), (-0.11, 1.30, 0), (-0.11, 1.42, 0), (0.11, 1.42, 0), (0.11, 1.30, 0), (0, 1.21, 0)], 0.020, 8, 0.03); s.prisma(K.OURO, [(-0.15, 0.30), (-0.16, 0.02), (-0.09, -0.12), (0.0, -0.18), (0.09, -0.12), (0.16, 0.02), (0.15, 0.30), (0.05, 0.34), (-0.05, 0.34)], 0.022, -0.011, plano="xy", r=0.006, mapa=False)
        for a in range(12):                                                     # jatos
            t = np.linspace(0, 1, 7); d = np.array([math.cos(a * TAU / 12 + 0.2), 0, math.sin(a * TAU / 12 + 0.2)]); s.tubo("liso#e8f6fa~.08!.10", np.array([0, 0.27, 0.1]) + d * (0.98 - 0.36 * t[:, None]) + np.outer(0.52 * 4 * t * (1 - t) * 0.62, (0, 1, 0)), 0.0075 * (1 - 0.5 * t), 5)
        # canteiros nos quatro cantos, bancos entre eles
        for q in (-1, 1):
            for r in (-1, 1):
                cx, cz = q * 3.55, r * 2.42 + 0.0; s.caixa("pedra#cfc7b6", (cx, 0, cz), (2.10, 0.24, 1.75), 0.02, mapa=False); s.caixa("terra#9a7a58", (cx, 0.24, cz), (1.90, 0.012, 1.55), 0.004, mapa=False)
                V.cerca_viva(s, (cx - 0.92, cz + r * 0.62), (cx + 0.92, cz + r * 0.62), 0.42, 0.26, 0.24, dens=95, tam=0.19); V.cerca_viva(s, (cx + q * 0.82, cz - 0.55), (cx + q * 0.82, cz + 0.55), 0.42, 0.26, 0.24, dens=95, tam=0.19)
                for k in range(3):
                    V.arbusto(s, cx - q * (0.55 - 0.48 * k), cz - r * (0.32 - 0.10 * (k % 2)), 0.24, 0.40, 0.24, flores=20, n=60, tam=0.18)
        for x, z, r in ((-3.1, 0.10, PI / 2), (3.1, 0.10, -PI / 2)):
            K.banco_madeira(s, 1.7, x, z, r)
        for x in (-1.75, 1.75):
            K.lixeira(s, x * 1.02, 3.05, "liso#3f8f5a~.45", r=0.17, h=0.5)


def jardim(s, seis):
    """Árvores, cercas vivas, postes, bancos e placas em volta."""
    for x, z, h, c, cor in ((-18.9, -9.6, 4.4, 1.55, V.VERDES), (-20.6, -3.2, 4.0, 1.4, V.IPE), (-18.6, 3.0, 3.7, 1.25, V.VERDES), (-20.4, 9.2, 4.3, 1.5, V.VERDES), (-12.6, -13.0, 4.5, 1.6, V.IPE), (-4.8, -12.4, 4.1, 1.45, V.VERDES), (4.4, -13.2, 4.5, 1.6, V.VERDES), (13.0, -12.6, 4.0, 1.4, V.ROXO), (19.4, -9.0, 4.4, 1.55, V.VERDES), (20.2, -0.6, 3.9, 1.35, V.IPE), (19.2, 8.4, 4.1, 1.45, V.VERDES), (-14.4, 12.2, 3.8, 1.3, V.VERDES), (13.6, 12.2, 3.8, 1.3, V.IPE)):
        with s.em(0, Y_GRAMA, 0):
            V.arvore(s, x, z, h, c, cor, 860, 0.37, massas=6); P.arco(s, "pedra#cfc7b6", x, z, 0.52, 0.62, 0, TAU, 0.0, 0.10, 18); s.cil("terra#9a7a58", (x, 0.0, z), 0.53, 0.05, seg=16, bisel=0.004)
    # cerca viva no limite da calçada, com aberturas
    for a, b in (((-16.0, 9.95), (-8.6, 9.95)), ((-6.9, 9.95), (-1.2, 9.95)), ((1.2, 9.95), (8.0, 9.95)), ((9.8, 9.95), (16.0, 9.95)), ((16.1, 9.4), (16.1, 1.8)), ((16.1, -1.8), (16.1, -9.8)), ((-16.1, 9.4), (-16.1, 1.8)), ((-16.1, -1.8), (-16.1, -9.8))):
        V.cerca_viva(s, a, b, 0.46, 0.34, Y_CALCADA, dens=72, tam=0.21)
    for x, z, w, d in ((0, -17.0, 50.0, 0.20), (-25.0, -2.0, 0.20, 30.0), (25.0, -2.0, 0.20, 30.0)):          # muro baixo do terreno
        s.caixa("parede#efe6d2", (x, Y_GRAMA, z), (w, 0.86, d), 0.01, sem="b", mapa=True); s.caixa("pedra#d9d2c2", (x, Y_GRAMA + 0.86, z), (w + 0.12, 0.07, d + 0.12), 0.012, sem="b", mapa=False)
        for k in np.arange(-w / 2, w / 2 + 0.1, 5.0) if w > d else np.arange(-d / 2, d / 2 + 0.1, 5.0):
            s.caixa("pedra#e6dfcf", (x + (k if w > d else 0), Y_GRAMA, z + (0 if w > d else k)), (0.42, 1.08, 0.42), 0.012, sem="b", mapa=False)
    # canteiros de flores na grama
    for x, z in ((-18.2, 6.4), (-18.6, 0.2), (-17.9, -6.4), (-2.2, 12.0), (3.2, 12.2), (10.4, 12.0), (18.3, 4.6), (-9.0, -12.2), (0.2, -12.0), (9.0, -12.4)):
        for k in range(3):
            V.arbusto(s, x + 0.62 * (k - 1), z + 0.30 * math.sin(k * 2.3 + x), 0.32, 0.50, Y_GRAMA, flores=14, n=66, tam=0.21)
    # postes, bancos e lixeiras na calçada
    for x, z, r in ((-15.9, 10.0, PI / 2), (0.0, 10.9, PI / 2), (15.9, 10.0, PI / 2), (-17.2, -10.9, 0.0), (17.2, -10.9, PI)):
        s.modelo("poste", x, Y_CALCADA - 0.03, z, r, 1.0)
    for x in (-12.0, 12.2):
        with s.em(0, Y_CALCADA, 0):
            K.banco_madeira(s, 1.7, x, 9.30, PI)
    # três mastros e a placa da obra
    for i, b in enumerate(("municipio", "brasil", "estado")):
        P.mastro(s, -8.9 + i * 1.15, 12.4, (3.5, 3.9, 3.5)[i], b, 0.35, 1.15, 0.80, Y_GRAMA, False)
    s.caixa("pedra#cfc7b6", (-7.75, Y_GRAMA, 12.4), (3.2, 0.16, 0.7), 0.02, mapa=False)
    with s.em(7.6, Y_GRAMA, 12.5, 0.12):
        for q in (-1, 1):
            s.caixa("nogueira", (q * 1.0, 0, -0.05), (0.09, 2.05, 0.07), 0.006)
        s.caixa("liso#f4f2ec~.5", (0, 0.72, 0), (2.5, 1.38, 0.05), 0.008, mapa=False)
        with s.em(0, 1.41, 0.0265):
            s.arte("obra", 2.42, 1.30, Q.placa_obra("Jardim já entregue", [("Investimento", "R$ 10 (dez)"), ("Custo final", "consulte o 10%"), ("Prazo", "o próximo")], "#3f8f5a", "GOVERNO QUE PLANTA"), ppm=200)


def externo(seis):
    def monta(s):
        s.ceu = 2.1; s.info["externo"] = 1; s.info["porta"] = "S"; s.info["sonda"] = [-3.0, 4.2, 9.2]; s.info["caixa"] = [60, 40, 60]
        V.LEVE = True; vagas = SALAS_N + (SALAS_S if seis else (SALAS_S[0], SALAS_S[2])); predio(s, vagas); frestas(s, vagas); terreno(s); corredor(s); jardim(s, seis)
        if not seis:
            fundamental(s)
        for p in s.p:                                                           # setores do terreno: o jogo só desenha os que a câmera alcança
            lo, hi = p["v"].min(0), p["v"].max(0)
            if p["no"] == "fixo" and max(hi[0] - lo[0], hi[2] - lo[2]) < 14:
                c = (lo + hi) / 2; p["no"] = "q" + "abcd"[int(np.clip((c[0] + 20) // 10, 0, 3))] + ("n" if c[2] < -1.2 else "s" if c[2] > 7.6 else "m")
        V.LEVE = False
    return monta


SALAS = {"externo-5": externo(False), "externo-6": externo(True)}
