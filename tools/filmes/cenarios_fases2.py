"""Cenários dos vídeos das fases 2 a 7, com as salas do jogo enfeitadas para a posse e para a festa.

    MEUS10_MODELOS=<modelos> MEUS10_FILMES=<pasta de trabalho> python tools/filmes/cenarios_fases2.py posse2 festa2 objetos_cargos …

A caneta cresce com o cargo: 42 cm na Secretaria, 1,75 m na campanha para a Presidência. As mesas, bolos e varais vêm de cenarios_fases.py.
"""
from __future__ import annotations

import math
import sys

import numpy as np

import cenarios as C  # noqa: E402
import artes as Q  # noqa: E402
import kit as K  # noqa: E402
import n2  # noqa: E402
import n3  # noqa: E402
import n4  # noqa: E402
import n5  # noqa: E402
import n6  # noqa: E402
import n7  # noqa: E402
import pecas as P  # noqa: E402
import plantas as V  # noqa: E402
from cenarios_fases import FESTA, GRAU, PI, TAU, bolo, mesa_toalha, quitutes, varal_de_luz  # noqa: E402

VINHO, CREME = "#7a1f2e", "#f3e6cc"


# ───────────────────────── ajudantes ─────────────────────────
def tira(s, *caixas):
    """Tira do cenário as peças que ficam inteiras dentro de uma caixa (x0, x1, y0, y1, z0, z1): a cadeira atrás da mesa, os papéis de cima dela."""
    s.p[:] = [p for p in s.p if not any((p["v"] >= (c[0], c[2], c[4])).all() and (p["v"] <= (c[1], c[3], c[5])).all() for c in caixas)]


def termo_na_mesa(s, x, y, z, html, w=0.25, h=0.34, chave="termo", no="termo_mesa"):
    """O termo deitado na mesa, de frente para quem assina."""
    with s.em(x, y, z, 0, -PI / 2), s.em(no=no):
        s.caixa("liso#fbfaf5~.8", (0, -h / 2, -0.0015), (w, h, 0.0015), 0.0004)
        with s.em(0, 0, 0.0008, 0, 0, PI):
            s.arte(chave, w, h, html, ppm=1100 if w < 0.3 else 700)


def pano_da_mesa(s, x, y, z, w, h, chave, html, pano="tecido#7a1f2e", franja="liso#c99a3c~.4*.6"):
    """Pano pendurado na frente da mesa, com o motivo da cerimônia."""
    s.caixa(pano, (x, y - h, z), (w, h, 0.012), 0.004, mapa=False); s.caixa(franja, (x, y - h - 0.022, z), (w, 0.024, 0.014), 0.004, mapa=False)
    with s.em(x, y - h * 0.48, z + 0.0075):
        s.arte(chave, w * 0.80, h * 0.66, html, ppm=420)


def caneta(s, L, r, corpo, metal=K.OURO, pega="liso#17181c~.25", aneis=()):
    """Caneta-tinteiro de cerimônia, com a ponta em y = 0. `aneis`: cintas coloridas (altura de 0 a 1, cor)."""
    t = lambda m, p, n=22: s.torno(m, (0, 0, 0), [(a * r, b * L) for a, b in p], n)
    t(metal, [(0, 0), (.10, .004), (.42, .055), (.62, .100), (.62, .122)], 16); s.caixa("liso#2a1c08~.6", (0, 0.045 * L, r * 0.50), (r * 0.07, 0.055 * L, r * 0.10), r * 0.02); t(pega, [(.62, .112), (.70, .135), (.74, .20), (.92, .262)]); t(metal, [(.92, .258), (1.04, .262), (1.04, .280), (.96, .284)])
    t(corpo, [(.96, .28), (1.0, .34), (1.0, .66), (.97, .70)]); t(metal, [(.97, .695), (1.09, .70), (1.09, .724), (.97, .728)]); t(corpo, [(.97, .726), (1.05, .745), (1.03, .93), (.82, .975)]); t(metal, [(.82, .972), (.87, .980), (.52, .996), (0, 1.0)], 18)
    s.caixa(metal, (0, 0.755 * L, r * 1.17), (r * 0.40, 0.175 * L, r * 0.15), r * 0.06); s.caixa(metal, (0, 0.905 * L, r * 0.95), (r * 0.40, 0.025 * L, r * 0.5), r * 0.06); s.esfera(metal, (0, 0.762 * L, r * 1.15), r * 0.24, 10)
    for a, c in aneis:
        t(c, [(1.0, a - .014), (1.05, a - .012), (1.05, a + .012), (1.0, a + .014)])


def laco(s, y, r, cor="tecido#c8323c", e=1.0):
    """Laço de fita em volta da caneta: na prefeitura tudo se inaugura."""
    s.torno(cor, (0, y - 0.011 * e, 0), [(r * 1.0, 0), (r * 1.16, 0.003 * e), (r * 1.16, 0.019 * e), (r * 1.0, 0.022 * e)], 18); z = r * 1.25; s.esfera(cor, (0, y, z), 0.0095 * e, 10)
    for q in (-1, 1):
        a = np.linspace(0, TAU, 22, endpoint=False); s.tubo(cor, np.stack([q * (0.036 - 0.030 * np.cos(a)) * e, y + (0.018 * np.sin(a) * (1.2 - 0.7 * np.cos(a)) + 0.006) * e, np.full(22, z) + 0.006 * e * np.sin(a)], 1), 0.0052 * e, 7, fecha=True)
        p = np.array([(0, 0, 0), (0.012, -0.030, 0.004), (0.020, -0.062, 0.000), (0.034, -0.094, 0.005)]) * e * (q, 1, 1) + (0, y, z); s.tubo(cor, p, 0.0058 * e, 6)


def termo_erguido(s, html, chave, w=0.25, h=0.34, cor="#fbfaf5"):
    """O termo assinado, seguro pela borda de baixo."""
    s.caixa(f"liso{cor}~.8", (0, -0.03, -0.0015), (w, h, 0.0015), 0.0004)
    for r in (0, PI):
        with s.em(0, h / 2 - 0.03, 0.0008 if r == 0 else -0.0024, r):
            s.arte(chave, w, h, html, ppm=1100 if w < 0.3 else 700)


def fatia(s, massa, cobre, cor, r=0.19):
    """A fatia que falta, num pratinho: a mesma massa, o mesmo creme e a mesma cobertura do bolo da fase."""
    s.torno("liso#f4f1ea~.35", (0, 0, 0), [(0, 0), (0.06, 0), (0.095, 0.012), (0.097, 0.014), (0.06, 0.004), (0, 0.004)], 28)
    with s.em(-0.10, 0.006, 0):
        a0, a1 = -18 * GRAU, 18 * GRAU
        for p, q, m in ((0, .036, f"liso{massa}~.95"), (.036, .050, "liso#fff0cf~.7"), (.050, .090, f"liso{massa}~.95"), (.090, .102, f"liso{cobre}~.42")):
            P.arco(s, m, 0, 0, 0.012, r, a0, a1, p, q, 8)
        P.arco(s, f"liso{cobre}~.42", 0, 0, r, r + 0.010, a0, a1, 0, 0.102, 8); s.esfera(f"liso{cor}~.4", (r - 0.02, 0.108, 0), 0.013, 9)


# ───────────────────────── fase 2: Secretaria Municipal ─────────────────────────
BOLO2 = dict(massa="#e2b877", cobre="#f7fbfb", cor="#2f8fb5")


def posse2(s):
    """Gabinete da prefeitura em dia de inauguração: hoje a fita é da caneta."""
    n2.prefeitura(s); C.teto(s, "parede#f3e6cc", moldura="mogno")
    tira(s, (-0.6, 1.5, 0, 2.0, -3.05, -1.75), (-1.2, 2.2, 0, 1.6, 0.25, 1.6), (-0.98, 1.10, 0.70, 1.4, -1.3, -0.26), (2.2, 4.6, 0, 1.6, 0.9, 2.7))
    pano_da_mesa(s, 0.40, 0.80, -0.022, 1.50, 0.50, "mesa_posse2", Q.placa("Inauguração", VINHO, "da caneta nova · a obra vem depois")); termo_na_mesa(s, 0.38, 0.7835, -0.905, Q.doc("TERMO DE POSSE", 9, VINHO, carimbo="SECRETARIA", corc=Q.VERDE, semente=8))
    s.caixa("couro#4a1a1c~.4", (0.38, 0.7805, -0.905), (0.40, 0.002, 0.46), 0.001, mapa=False); K.carimbo(s, 0.86, 0.7815, -0.95)
    with s.em(0.40, 2.52, -2.62):
        P.faixa_pano(s, "faixa_posse2", 3.9, 0.52, Q.faixa("POSSE NA SECRETARIA DE SAÚDE", VINHO, "#ffe9b8", "Prefeitura Municipal · com fita, foto e café"), 0.05)
    for x in (-1, 1):                                                          # bandeirinhas dos lados, sem cobrir a faixa
        P.bandeirolas(s, (x * 2.05, 2.72, -2.60), (x * 4.60, 2.74, -2.2), 9, 0.14, ("#7a1f2e", "#e8b84a", "#f4f3ee", "#2f6fb0"), 0.18)
    for x, z, h, sm in ((-1.95, -2.55, 2.0, 2), (2.65, -2.45, 2.05, 4)):
        P.baloes(s, x, z, h, 9, ("#7a1f2e", "#e8b84a", "#f4f3ee"), sm)


def casinhas(s, z0, camadas=3, semente=4, x0=-22.0, x1=22.0, sobe=1.5):
    """O bairro no morro: casas simples e coloridas em degraus, com caixa-d'água e janela acesa."""
    g = np.random.default_rng(semente); cores = ("#d98a5a", "#7fb0a4", "#e0b45c", "#b9705c", "#8fa6c8", "#e6d3b0", "#9a8fb8", "#c9d2c0")
    for k in range(camadas):
        x, z, y = x0 - k, z0 - k * 3.2, 0.3 + k * sobe; s.caixa("grama", (0, -0.6, z - 1.2), (60, y + 0.6, 3.4), 0.002, mapa=False)
        while x < x1 + k:
            w, h, d = g.uniform(2.1, 3.4), g.uniform(1.9, 2.9) * (1 if g.random() < .65 else 1.75), 2.4; c = cores[g.integers(len(cores))]; cx = x + w / 2; yy = y + g.uniform(-.25, .25); s.caixa(f"parede{c}", (cx, yy, z), (w - 0.08, h, d), 0.01, mapa=False)
            if g.random() < .6:                                                  # telhado de duas águas; as outras têm laje com caixa-d'água
                telhado(s, cx, yy + h, z, w + 0.16, d + 0.3, 0.55)
            else:
                s.caixa("concreto#b9b2a4~.9", (cx, yy + h, z), (w, 0.10, d + 0.1), 0.01, mapa=False); s.torno("liso#3f7fc0~.5", (cx + w * 0.2, yy + h + 0.10, z), [(0.34, 0), (0.40, 0.42), (0.42, 0.44), (0.30, 0.55), (0, 0.57)], 16)
            for i in range(int((w - 0.5) / 0.95)):
                for j in range(int(h / 1.55)):
                    a, b, f = x + 0.42 + i * 0.95, yy + 0.75 + j * 1.45, z + d / 2 + 0.012; ac = g.random() < 0.55; s.quad(f"liso#{'ffd08a' if ac else '5f7488'}" + ("!.16" if ac else "~.3"), (a, b, f), (a + .46, b, f), (a + .46, b + .58, f), (a, b + .58, f))
            x += w + g.uniform(0.0, 0.5)


def telhado(s, x, y, z, w, d, h, mat="concreto#a8583c~.85"):
    """Telhado de duas águas com a cumeeira paralela à fachada."""
    with s.em(x, y, z):
        s.quad(mat, (-w / 2, -0.04, d / 2 + .12), (w / 2, -0.04, d / 2 + .12), (w / 2, h, 0), (-w / 2, h, 0)); s.quad(mat, (w / 2, -0.04, -d / 2 - .12), (-w / 2, -0.04, -d / 2 - .12), (-w / 2, h, 0), (w / 2, h, 0))
        for q in (-1, 1):
            t = [(q * w / 2 * 0.98, 0, d / 2), (q * w / 2 * 0.98, 0, -d / 2), (q * w / 2 * 0.98, h, 0)]; s.peca("parede#e6d3b0", np.array(t if q > 0 else t[::-1], float), [[0, 1, 2]])


def telhas(s, x0, x1, z0, z1, y0, y1, cor="#b9603f"):
    """Beiral de telha colonial: fileiras de canudos do alto (z0, y1) até a ponta (z1, y0)."""
    n = int((x1 - x0) / 0.19); L = math.hypot(z1 - z0, y1 - y0); inc = math.atan2(y1 - y0, z1 - z0)
    for i in range(n):
        x = x0 + (i + 0.5) * (x1 - x0) / n
        with s.em(x, y1, z0, 0, PI / 2 + inc):
            for k in range(int(L / 0.34) + 1):
                s.torno(f"concreto{cor}~.85", (0, min(k * 0.34, L - 0.36), 0), [(0.098, 0), (0.088, 0.36)], 10, arco=PI)
    s.quad(f"concreto{cor}~.9", (x0, y0 - 0.02, z1), (x1, y0 - 0.02, z1), (x1, y1 - 0.02, z0), (x0, y1 - 0.02, z0)); s.quad("tabua#8a5a3a", (x0, y1 - 0.05, z0), (x1, y1 - 0.05, z0), (x1, y0 - 0.05, z1), (x0, y0 - 0.05, z1))


def jaleco(s, x, y, z, cor="liso#f4f5f2~.9", ry=0.0):
    """Jaleco secando no varal."""
    with s.em(x, y, z, ry):
        for q in (1, -1):
            v = np.array([(-.17, 0, 0), (.17, 0, 0), (.36, -.30, 0), (.28, -.36, 0), (.19, -.20, 0), (.21, -.74, 0), (-.21, -.74, 0), (-.19, -.20, 0), (-.28, -.36, 0), (-.36, -.30, 0)], float); v[:, 2] = 0.03 * np.sin(v[:, 0] * 14 + v[:, 1] * 6) + q * 0.016; f = [[0, 7, 1], [1, 7, 4], [7, 6, 4], [6, 5, 4], [1, 4, 3], [1, 3, 2], [0, 9, 8], [0, 8, 7]]; s.peca(cor, v, f if q > 0 else [t[::-1] for t in f])
        s.caixa("liso#2f8f72~.5", (0.09, -0.36, 0.045), (0.085, 0.075, 0.004), 0.001); s.caixa("liso#e8b84a~.5", (-.12, -.015, 0), (.02, .05, .02), .003); s.caixa("liso#e8b84a~.5", (.12, -.015, 0), (.02, .05, .02), .003)


def churrasqueira(s, x, z, ry=0.0):
    """Meio tambor com brasa e espetinhos: a festa é da equipe, a carne é da vaquinha."""
    with s.em(x, 0, z, ry):
        for q in (-1, 1):
            for k in (-1, 1):
                s.tubo(K.GRAFITE, [(q * 0.42, 0, k * 0.24), (q * 0.34, 0.62, k * 0.14)], 0.014, 6)
        with s.em(0, 0.86, 0, 0, 0, PI / 2):
            s.torno("escovado#5a4a44~.55*.7", (0, -0.46, 0), [(0, 0), (0.27, 0), (0.27, 0.92), (0, 0.92)], 22, arco=PI, mapa=False)
        s.caixa("liso#ff6a2a!.55", (0, 0.80, 0), (0.86, 0.02, 0.46), 0.004)
        for i in range(12):
            s.cil("escovado#b9bfc6~.4", (-0.40 + i * 0.073, 0.90, 0), 0.004, 0.52, seg=5, eixo="z")
        for i in range(7):
            px = -0.33 + i * 0.11; s.cil("liso#d9b98a~.7", (px, 0.925, 0.05), 0.004, 0.62, seg=5, eixo="z")
            for k in range(4):
                s.caixa(("liso#7a3a1c~.6", "liso#c8323c~.5", "liso#6a2f18~.6", "liso#4f8f3a~.5")[k], (px, 0.906, -0.14 + k * 0.085), (0.042, 0.040, 0.058), 0.010)


def festa2(s):
    """O quintal da UBS Esperança no fim da tarde: varal com jalecos, churrasquinho, horta e o bairro no morro."""
    s.info["externo"] = 1; menta, verde, Z = "parede#cfe9dc", "liso#2f8f72~.42", -3.6
    s.caixa("grama", (0, -0.05, 1.0), (40, 0.05, 16), 0.002, mapa=False); s.caixa("calcada#e2dccb", (0, -0.035, -0.1), (6.6, 0.05, 5.6), 0.02, mapa=False); s.caixa("calcada#d6cfbd", (0, 0, Z + 0.55), (13, 0.12, 1.3), 0.014, mapa=False)
    # a casa: parede menta com barrado, janelas de veneziana, porta aberta e beiral de telha sobre postes de madeira
    for x0, x1, y0, y1 in ((-6.5, -0.62, 0, 2.95), (0.62, 6.5, 0, 2.95), (-0.62, 0.62, 2.22, 2.95)):
        s.caixa(menta, ((x0 + x1) / 2, y0, Z - 0.12), (x1 - x0, y1 - y0, 0.24), 0.004, mapa=False)
    for x0, x1 in ((-6.5, -0.62), (0.62, 6.5)):
        s.caixa("liso#4fb596~.5", ((x0 + x1) / 2, 0.12, Z + 0.006), (x1 - x0, 0.72, 0.012), 0.003, mapa=False); s.caixa("liso#fbfbf8~.5", ((x0 + x1) / 2, 0.84, Z + 0.010), (x1 - x0, 0.05, 0.02), 0.004)
    with s.em(no="porta_luz"):
        s.quad("liso#ffd9a0!.13", (-0.62, 0.12, Z - 0.10), (0.62, 0.12, Z - 0.10), (0.62, 2.22, Z - 0.10), (-0.62, 2.22, Z - 0.10))
    for a, b, c, d in ((-.65, .12, .08, 2.12), (.65, .12, .08, 2.12), (0, 2.20, 1.38, .08)):
        s.caixa("liso#fbfbf8~.5", (a, b, Z + 0.02), (c, d, 0.07), 0.008)
    with s.em(-0.98, 0.12, Z + 0.34, 1.15):
        s.caixa(verde, (0, 0, 0), (0.62, 2.04, 0.045), 0.006)
        for q in (0.30, 1.15):
            s.caixa("liso#26775e~.45", (0, q, 0.024), (0.44, 0.66, 0.012), 0.006)
    for x in (-4.6, -2.7, 2.7, 4.6):
        with s.em(x, 1.60, Z + 0.004):
            s.arte(f"jan_ubs{int(abs(x))}", 0.90, 0.94, '<div class="f" style="background:linear-gradient(180deg,#ffe2ac,#f2b873);overflow:hidden">' + {2: '<div style="position:absolute;left:8%;top:18%;width:36%;height:44%;background:#c98a52;border-radius:3%"></div><div style="position:absolute;left:12%;top:24%;width:28%;height:12%;background:#f7e6c4"></div><div style="position:absolute;left:12%;top:42%;width:28%;height:12%;background:#f7e6c4"></div>', 4: '<div style="position:absolute;left:56%;top:38%;width:34%;height:62%;background:#b9784a;border-radius:40% 40% 0 0"></div>'}[int(abs(x))] + '<div style="position:absolute;left:0;top:0;width:17%;height:100%;background:#4fb596"></div><div style="position:absolute;right:0;top:0;width:17%;height:100%;background:#4fb596"></div><div style="position:absolute;left:0;top:0;width:100%;height:9%;background:#3a9c80"></div></div>', brilho=0.10, ppm=180)
        for a, b, c, d in ((x, 1.12, 1.0, .06), (x, 2.08, 1.0, .06), (x - .46, 1.12, .06, 1.0), (x + .46, 1.12, .06, 1.0), (x, 1.12, .04, 1.0)):
            s.caixa("liso#fbfbf8~.5", (a, b, Z + 0.02), (c, d, 0.05), 0.006)
        for q in (-1, 1):                                                       # venezianas abertas
            with s.em(x + q * 0.72, 1.14, Z + 0.05, q * -0.18):
                s.caixa(verde, (0, 0, 0), (0.46, 0.98, 0.03), 0.005)
                for k in range(11):
                    s.caixa("liso#3aa386~.42", (0, 0.07 + k * 0.078, 0.018), (0.38, 0.05, 0.012), 0.004)
    telhas(s, -6.7, 6.7, Z - 0.1, Z + 1.55, 2.62, 3.22)
    for x in (-5.6, -3.7, -1.75, 1.75, 3.7, 5.6):
        s.cil("tabua#8a5a3a", (x, 0.10, Z + 1.32), 0.055, 2.62, seg=10); s.torno("calcada#c9c2ae", (x, 0.10, Z + 1.32), [(0.12, 0), (0.12, 0.10), (0.07, 0.16), (0, 0.16)], 12)
    s.caixa("tabua#7a4e30", (0, 2.60, Z + 1.32), (13, 0.12, 0.10), 0.01, mapa=False)
    with s.em(0, 2.63, Z + 1.66):                                              # acima das cabeças: na foto dá para ler inteira
        s.caixa("tabua#6a4228", (0, -0.24, -0.02), (3.10, 0.48, 0.04), 0.01)
        with s.em(0, 0, 0.004):
            s.arte("letreiro_ubs", 3.0, 0.42, '<div class="f c" style="background:linear-gradient(180deg,#fdfaf0,#eee6d2);gap:3cqw"><div class="pd" style="font-size:62cqh;color:#2f8f72;white-space:nowrap">UBS ESPERANÇA</div><div class="b" style="font-size:26cqh;color:#a8583c;white-space:nowrap;line-height:1.05">quintal da<br>comunidade</div></div>', brilho=0.04, ppm=300)
    # varal com os jalecos, churrasquinho, mesa de plástico, horta
    for x in (-2.42, -5.3):
        s.cil("tabua#8a5a3a", (x, 0, -0.85), 0.04, 2.05, seg=8); s.caixa("tabua#8a5a3a", (x, 1.96, -0.85), (0.05, 0.05, 0.46), 0.008)
    s.tubo("liso#e9e7e1~.6", [(-2.42, 1.98, -0.85), (-3.86, 1.90, -0.85), (-5.3, 1.98, -0.85)], 0.005, 4)
    for i, (x, c) in enumerate(((-2.98, "liso#f6f6f2~.9"), (-3.86, "liso#cfe6df~.9"), (-4.70, "liso#f6f6f2~.9"))):       # atrás do primeiro esconde-se o Toninho
        jaleco(s, x, 1.93 - 0.02 * i, -0.85, c, 0.05 * (i - 1))
    churrasqueira(s, 3.35, -0.55, -0.55); s.modelo("mesa_redonda", 4.6, 0, -1.6, 0, 0.9)
    for x, z, r in ((4.0, -2.3, 0.5), (5.3, -2.2, -0.7), (5.25, -0.95, -2.4)):
        s.modelo("cadeira_plastica", x, 0, z, r, 1.0)
    for i in range(3):
        s.caixa("tabua#8a5a3a", (-6.4, 0, 0.2 + i * 1.0), (1.5, 0.22, 0.62), 0.01); s.caixa("terra#6a4a30", (-6.4, 0.20, 0.2 + i * 1.0), (1.4, 0.03, 0.52), 0.004)
        for k in range(5):
            V.moita(s, (-6.95 + k * 0.28, 0.30, 0.2 + i * 1.0), (0.12, 0.11, 0.12), 40, 0.09)
    with s.em(-5.35, 0.62, 0.55, 0.35):
        s.caixa("tabua#8a5a3a", (0, -0.62, -0.012), (0.05, 0.66, 0.03), 0.004); s.arte("placa_horta", 0.72, 0.34, Q.placa("Horta", "#3f7f3a", "chá não substitui consulta"), ppm=420)
    # mesa do bolo
    with s.em(-1.74, 0, 0.60, 0.42):
        y = mesa_toalha(s, 1.70, 0.74, 0.80, pano="tecido#fbfaf4", faixa="tecido#2f8fb5", chave="mesa_festa2", html=Q.placa("Fim da fase 2", "#2f8fb5", "cada um trouxe um prato")) - 0.003; bolo(s, 0, y, 0.02, "Fase 2", falta=120, **BOLO2); quitutes(s, 1.70, y, 0.06)
        for i in range(6):
            K.copo(s, -0.72 + 0.085 * (i % 3), y, -0.22 - 0.085 * (i // 3)); K.copo(s, 0.56 + 0.085 * (i % 3), y, -0.22 - 0.085 * (i // 3))
        for x, c in ((-0.42, "#2f7f3a"), (-0.30, "#e2701c")):
            s.torno(f"liso{c}~.12", (x, y, -0.27), [(0, 0), (0.038, 0), (0.040, 0.02), (0.040, 0.17), (0.016, 0.23), (0.014, 0.25), (0, 0.25)], 18)
    # varais, balões, árvores, o bairro
    for a, b, n in (((-6.2, 2.75, Z + 1.4), (-2.4, 3.3, 4.6), 22), ((6.2, 2.75, Z + 1.4), (2.4, 3.3, 4.6), 22), ((-5.6, 2.75, Z + 1.4), (3.4, 3.2, 2.6), 26), ((5.6, 2.75, Z + 1.4), (-3.4, 3.2, 2.6), 26)):
        varal_de_luz(s, a, b, n, 0.34)
    with s.em(no="bandeirolas"):
        P.bandeirolas(s, (-6.4, 3.05, -0.6), (6.4, 3.05, -0.6), 40, 0.30, ("#2f8fb5", "#e8b84a", "#4fb596", "#e2701c", "#f4f3ee"), 0.20)
    for x, z, h, sm in ((1.35, -2.35, 2.0, 5), (-2.75, -2.35, 1.95, 6)):
        P.baloes(s, x, z, h, 9, ("#2f8fb5", "#e8b84a", "#4fb596", "#f4f3ee"), sm)
    for x, z, h in ((6.9, -1.2, 4.6), (-8.2, -2.6, 5.0), (8.6, 2.6, 4.8)):
        V.arvore(s, x, z, h, 1.6)
    for x in (-5.0, -3.3, 3.2, 5.1):
        V.arbusto(s, x, Z + 0.95, 0.24, 0.40, 0.12, flores=16)
    with s.em(no="bairro"):
        casinhas(s, -11.5)


# ───────────────────────── fase 3: Consórcio Regional ─────────────────────────
ROXO, LARANJA = "#5a4196", "#e2701c"
BOLO3 = dict(massa="#6a3f22", cobre="#ffb45e", cor="#6a4fa8")


def bandeirinhas(s, y, pontos, h=0.36):
    """Bandeirinhas de mesa, uma por cidade: (tipo, x, z, giro)."""
    for tipo, x, z, ry in pontos:
        with s.em(x, y, z, ry):
            s.torno("nogueira", (0, 0, 0), [(0, 0), (0.050, 0), (0.050, 0.010), (0.018, 0.022), (0.007, 0.030), (0, 0.030)], 22); s.tubo(K.OURO, [(0, 0.02, 0), (0, h, 0)], 0.0038, 7); s.esfera(K.OURO, (0, h + 0.004, 0), 0.0085, 10)
            with s.em(0.086, h - 0.066, 0, 0.12):
                s.arte("bm_" + tipo, 0.170, 0.116, Q.BANDEIRAS[tipo], ppm=700, dupla=True)


def posse3(s):
    """Sede do consórcio: mesa redonda, três cidades e uma ambulância (de brinquedo) para dividir."""
    n3.consorcio(s); C.teto(s, "parede#efebf5", moldura="nogueira"); y = 0.7815
    tira(s, (-1.30, 1.95, 0.02, 1.9, -2.80, 1.15), (1.70, 2.95, 0, 1.6, -2.25, -0.2)); K.mesa_redonda(s, 0.40, -0.25, 0.95, y)
    s.torno("tecido#5a4196", (0.40, y + 0.0004, -0.25), [(0.62, 0), (0.62, 0.0012), (0, 0.0012)], 40); s.torno("liso#e8b84a~.4*.5", (0.40, y + 0.0006, -0.25), [(0.632, 0), (0.632, 0.0012), (0.612, 0.0012), (0.612, 0)], 40)
    s.caixa("couro#2f2550~.4", (0.38, y + 0.0014, -0.905), (0.38, 0.002, 0.42), 0.001, mapa=False); termo_na_mesa(s, 0.38, y + 0.0050, -0.905, Q.doc("TERMO DE POSSE", 9, ROXO, carimbo="CONSÓRCIO", corc=Q.VERDE, semente=9)); bandeirinhas(s, y + 0.002, (("m1", -0.16, -0.02, 0.30), ("pedraalta", 0.30, 0.20, 0.0), ("m4", 0.78, -0.02, -0.30)))
    with s.em(0.40, 2.57, -2.62):
        P.faixa_pano(s, "faixa_posse3", 3.9, 0.52, Q.faixa("POSSE NO CONSÓRCIO REGIONAL", ROXO, "#fff3d0", "três cidades · uma ambulância · muita reunião"), 0.05)
    for x in (-1, 1):
        P.bandeirolas(s, (x * 2.05, 2.72, -2.60), (x * 4.60, 2.74, -2.2), 9, 0.14, (ROXO, "#e8b84a", "#f4f3ee", LARANJA), 0.18)
    for x, z, h, sm in ((-2.30, -2.55, 2.0, 3), (2.85, -2.45, 2.05, 5)):
        P.baloes(s, x, z, h, 9, ("#6a4fa8", "#e8b84a", "#f4f3ee", "#e2701c"), sm)


def pneu(s, x, y, z, r0=0.17, r1=0.33, h=0.19, ry=0.0):
    b = h * 0.21; s.torno("liso#1d1e22~.82", (x, y, z), [(r0, 0), (r1 - b, 0), (r1, b), (r1, h - b), (r1 - b, h), (r0, h), (r0 - b * 0.4, h - b), (r0 - b * 0.4, b), (r0, 0)], 30)
    for yy, sg in ((h, 1), (0, -1)):                                           # a faixa branca da lateral: sem ela, de longe, parece um disco
        a, c = r1 - b * 1.35, r1 - b * 2.05; s.torno("liso#e6e2d6~.6", (x, y + yy, z), [(a, 0), (a, sg * 0.0015), (c, sg * 0.0015), (c, 0)][::sg], 34)
    for i in range(16):                                                        # sulcos da banda de rodagem
        a = ry + i / 16 * TAU; s.caixa("liso#121317~.9", (x + math.cos(a) * (r1 - 0.004), y + h * 0.22, z + math.sin(a) * (r1 - 0.004)), (0.030, h * 0.56, 0.030), 0.004)


def chapeu_de_cone(s, x, y, z, cor, h=0.22):
    s.torno(f"liso{cor}~.45", (x, y, z), [(0.075, 0), (0.0, h)], 20); s.esfera("tecido#f7f5ef", (x, y + h, z), 0.022, 10)


def festa3(s):
    """A garagem do transporte em festa: a ambulância vira palco, os cones ganham chapéu e uma pilha de pneus come bolo."""
    fur = P.furgao; P.furgao = lambda *a, **k: None
    try:
        n3.transporte(s)
    finally:
        P.furgao = fur
    C.teto(s, "concreto#8b9098"); tira(s, (-4.0, -1.25, 0, 1.75, -1.75, 0.75), (1.0, 4.7, 0, 1.5, -3.36, -2.0), (1.8, 4.4, -0.01, 0.02, -2.2, 3.2))
    P.furgao(s, -0.35, -2.22, 0.0, "#f6f6f3", LARANJA, "AMBULÂNCIA", "1 PARA 3 CIDADES")
    with s.em(-0.55, 2.60, -1.72):
        P.faixa_pano(s, "faixa_festa3", 3.7, 0.46, Q.faixa("3 CIDADES, 1 FESTA", ROXO, "#fff3d0", "combustível por conta da vaquinha"), 0.05)
    # pneus: a pilha da direita esconde o Toninho
    with s.em(no="pilha"):
        for i in range(4):
            pneu(s, 2.62 + 0.012 * (-1) ** i, i * 0.205, -0.92 + 0.010 * (-1) ** i, 0.305, 0.49, 0.200, i * 0.13)
    for i in range(3):
        pneu(s, 3.62, i * 0.19, -1.55, ry=i * 0.2)
    pneu(s, 3.72, 0, -0.62, ry=0.1); chapeu_de_cone(s, 3.72, 0.19, -0.62, "#6a4fa8")
    for x, z, c in ((-3.0, -1.0, "#2a5be0"), (3.30, 0.55, "#c8323c"), (-3.35, 0.75, "#3f8f5a")):
        P.cone(s, x, z, 0.55); chapeu_de_cone(s, x, 0.50, z, c, 0.20)
    with s.em(1.86, 0, 0.62, -0.42):
        y = mesa_toalha(s, 1.70, 0.74, 0.80, pano="tecido#fbfaf4", faixa="tecido#6a4fa8", chave="mesa_festa3", html=Q.placa("Fim da fase 3", ROXO, "cada cidade pagou um terço")) - 0.003; bolo(s, 0, y, 0.02, "Fase 3", falta=60, **BOLO3); quitutes(s, 1.70, y, 0.06)
        for i in range(6):
            K.copo(s, -0.72 + 0.085 * (i % 3), y, -0.22 - 0.085 * (i // 3)); K.copo(s, 0.56 + 0.085 * (i % 3), y, -0.22 - 0.085 * (i // 3))
        for x, c in ((0.42, "#6a2a8a"), (0.30, "#e2701c")):
            s.torno(f"liso{c}~.12", (x, y, -0.27), [(0, 0), (0.038, 0), (0.040, 0.02), (0.040, 0.17), (0.016, 0.23), (0.014, 0.25), (0, 0.25)], 18)
    for a, b, n in (((-4.6, 2.80, -3.0), (4.6, 2.80, -3.0), 34), ((-4.6, 2.82, 0.6), (4.6, 2.82, 0.6), 34), ((-4.6, 2.78, 2.2), (4.6, 2.78, 2.2), 34)):
        varal_de_luz(s, a, b, n, 0.20)
    with s.em(no="bandeirolas"):                                            # dos dois lados da faixa, sem passar na frente dela
        for a, b, n in (((-4.6, 2.78, -1.4), (-2.44, 2.76, -1.7), 8), ((1.34, 2.76, -1.7), (4.6, 2.78, -1.4), 12)):
            P.bandeirolas(s, a, b, n, 0.12, (ROXO, "#e8b84a", LARANJA, "#f4f3ee"), 0.20)
    for x, z, h, sm in ((-2.95, -1.75, 2.1, 5), (2.35, -2.35, 2.1, 6)):
        P.baloes(s, x, z, h, 9, ("#6a4fa8", "#e8b84a", "#e2701c", "#f4f3ee"), sm)


# ───────────────────────── fase 4: Secretaria Estadual ─────────────────────────
VERDE4 = "#0f6e64"
BOLO4 = dict(massa="#8a5a34", cobre="#e6e1d6", cor=VERDE4)


def posse4(s):
    """Gabinete estadual: a mesa é enorme, a caneta também, e a assinatura não vai caber no papel."""
    n4.gabinete_estadual(s); C.teto(s, "parede#f4eee0", moldura="nogueira"); y = 0.7815
    tira(s, (-1.10, 1.90, 0.7765, 1.75, -1.62, -0.28), (-0.35, 1.15, 0, 1.75, -2.75, -1.52), (-1.10, 1.95, 0, 1.35, 0.05, 1.25))
    pano_da_mesa(s, 0.40, 0.80, -0.327, 1.50, 0.50, "mesa_posse4", Q.placa("Posse", VERDE4, "única entrega do ano no prazo"), pano="tecido#0f6e64")
    s.caixa("couro#123a35~.4", (0.38, y - 0.0005, -1.065), (0.40, 0.002, 0.46), 0.001, mapa=False); termo_na_mesa(s, 0.38, y + 0.0030, -1.065, Q.doc("TERMO DE POSSE", 9, VERDE4, carimbo="ESTADO", corc=Q.VERDE, semente=12))
    with s.em(1.14, y, -0.80):                                                  # a base da caneta: pedra, metal e uma plaquinha
        s.caixa("marmore#2b3a36", (0, 0, 0), (0.24, 0.045, 0.17), 0.012, mapa=False); s.torno(K.OURO, (0, 0.045, 0), [(0.050, 0), (0.046, 0.010), (0.036, 0.016), (0.034, 0.075), (0.040, 0.085), (0.029, 0.085), (0.027, 0.010), (0, 0.010)], 26)
        with s.em(0, 0.0225, 0.0855):
            s.arte("base_caneta", 0.19, 0.030, '<div class="f c" style="background:#e8c46a;color:#1c2724"><div class="pb" style="font-size:50cqh;line-height:1;white-space:nowrap">CANETA DO ESTADO</div></div>', ppm=1600)
    with s.em(0.40, 2.57, -2.62):
        P.faixa_pano(s, "faixa_posse4", 3.9, 0.52, Q.faixa("POSSE NA SECRETARIA ESTADUAL", VERDE4, "#fff3d0", "cerimônia sem aditivo (até agora)"), 0.05)
    for x in (-1, 1):
        P.bandeirolas(s, (x * 2.05, 2.72, -2.60), (x * 4.60, 2.74, -2.2), 9, 0.14, (VERDE4, "#e8b84a", "#f4f3ee", "#1d5fa8"), 0.18)
    for x, z, h, sm in ((-2.30, -2.55, 2.0, 3), (2.95, -2.75, 2.05, 5)):
        P.baloes(s, x, z, h, 9, (VERDE4, "#e8b84a", "#f4f3ee", "#1d5fa8"), sm)


def bolo_predio(s, y, texto, massa, cobre, cor, w=0.60, d=0.42, andares=5, h=0.112):
    """Bolo em forma de prédio em obra, com janelas de glacê acesas. Falta uma prumada inteira: 0,25 da frente vezes 0,40 do lado, exatos 10%."""
    a, b, c = w * 0.25, d * 0.40, f"liso{cobre}~.45"; s.caixa("escovado#d8dce0~.25*1", (0, y, 0), (w + 0.15, 0.014, d + 0.15), 0.006, mapa=False); y0 = y + 0.014; X0, X1, Z0, Z1 = -w / 2, w / 2, -d / 2, d / 2

    def bloco(m, x0, x1, yy, hh, z0, z1, r=0.0015):
        s.caixa(m, ((x0 + x1) / 2, yy, (z0 + z1) / 2), (x1 - x0, hh, z1 - z0), r, mapa=False)
    for n in range(andares):
        for p, q, m in ((0, .40, f"liso{massa}~.95"), (.40, .56, "liso#fff0cf~.7"), (.56, 1.0, f"liso{massa}~.95")):     # massa, creme, massa: aparecem no corte
            bloco(m, X0 + .008, X1 - a - .0004, y0 + h * p, h * (q - p), Z0 + .008, Z1 - .008); bloco(m, X1 - a - .001, X1 - .008, y0 + h * p, h * (q - p), Z0 + .008, Z1 - b - .0004)
        for x0, x1, z0, z1 in ((X0, X1, Z0, Z0 + .010), (X0, X0 + .010, Z0, Z1), (X0, X1 - a, Z1 - .010, Z1), (X1 - .010, X1, Z0, Z1 - b)):   # as paredes de cobertura: só do lado de fora
            bloco(c, x0, x1, y0, h, z0, z1)
        for x0, x1, z0, z1 in ((X0 - .010, X1 - a, Z0 - .010, Z1 + .010), (X1 - a - .001, X1 + .010, Z0 - .010, Z1 - b)):   # a laje
            bloco(f"liso{cor}~.42" if n == andares - 1 else c, x0, x1, y0 + h, .014, z0, z1, 0.004)
        for i in range(4):                                                       # janelas da frente e do lado
            x = X0 + 0.060 + i * 0.108
            if x < X1 - a - 0.04:
                s.caixa("liso#ffd98a~.3!.45" if (i * 5 + n * 3) % 7 < 4 else "liso#3c5a66~.2", (x, y0 + 0.030, Z1 + 0.0005), (0.062, 0.056, 0.004), 0.002, mapa=False)
        for i in range(2):
            z = Z0 + 0.065 + i * 0.105
            for x, k in ((X0 - 0.0005, 1), (X1 + 0.0005, 2)):
                s.caixa("liso#ffd98a~.3!.45" if (i + n * k) % 3 else "liso#3c5a66~.2", (x, y0 + 0.030, z), (0.004, 0.056, 0.062), 0.002, mapa=False)
        y0 += h + 0.014
    for i in range(3):                                                          # a obra não acabou: ferros de biscoito
        for j in range(2):
            s.cil("liso#c98a4a~.8", (X0 + 0.07 + i * 0.19 - (0.05 if i == 2 else 0), y0, Z0 + 0.07 + j * 0.27 - (0.13 if i == 2 and j else 0)), 0.007, 0.075 + 0.012 * ((i + j) % 2), seg=8)
    s.cil("liso#f4f1ea~.5", (-0.02, y0, 0), 0.0035, 0.10, seg=8)
    with s.em(-0.02, y0 + 0.135, 0.004):
        s.caixa("liso#f4f1ea~.5", (0, -0.052, -0.004), (0.172, 0.104, 0.004), 0.002); s.arte("topo_bolo", 0.166, 0.098, Q.placa(texto, cor, "bolo entregue no prazo"), ppm=1300)


def predios(s, z0, semente=5, x0=-30.0, x1=30.0, camadas=2):
    """A cidade ao longe, com janelas acesas."""
    g = np.random.default_rng(semente)
    for k in range(camadas):
        x, z = x0 - k * 2, z0 - k * 6.0
        while x < x1:
            w, h = g.uniform(2.2, 4.2), g.uniform(2.6, 6.2) + k * 2.2; c = ("#2b3350", "#333a58", "#272d47", "#3b3f5c")[g.integers(4)]; s.caixa(f"liso{c}~.9", (x + w / 2, -0.5, z), (w - 0.12, h, 2.0), 0.01, mapa=False)
            for i in range(int((w - 0.4) / 0.52)):
                for j in range(int((h - 0.8) / 0.62)):
                    if g.random() < 0.42:
                        a, b, f = x + 0.28 + i * 0.52, 0.1 + j * 0.62, z + 1.012; s.quad(("liso#ffd08a!.55", "liso#ffe6b8!.45", "liso#ffb66a!.5")[g.integers(3)], (a, b, f), (a + .26, b, f), (a + .26, b + .32, f), (a, b + .32, f))
            x += w


def grua(s, x, z, h=6.4, lanca=9.0, lado=-1):
    """Grua ao fundo, com lâmpadas na lança."""
    m = "liso#e8a81c~.5"; P.trelica(s, (x, 0, z), (x, h, z), 0.44, m, 0.55, 0.030); P.trelica(s, (x - lado * 2.2, h - 0.5, z), (x + lado * lanca, h - 0.5, z), 0.36, m, 0.50, 0.026); s.caixa(m, (x + lado * 0.45, h - 1.35, z + 0.15), (0.75, 0.80, 0.70), 0.02, mapa=False); s.caixa("concreto#8d8a84", (x - lado * 2.1, h - 1.15, z), (0.8, 0.62, 0.5), 0.01, mapa=False)
    s.tubo("liso#2a2c31~.6", [(x, h + 0.55, z), (x + lado * lanca * 0.72, h - 0.36, z)], 0.018, 5); s.tubo("liso#2a2c31~.6", [(x, h + 0.55, z), (x - lado * 2.1, h - 0.36, z)], 0.018, 5); P.trelica(s, (x, h - 0.4, z), (x, h + 0.6, z), 0.30, m, 0.4, 0.024)
    s.tubo("liso#2a2c31~.6", [(x + lado * lanca * 0.62, h - 0.7, z), (x + lado * lanca * 0.62, h - 2.0, z)], 0.012, 5)
    for i in range(12):
        s.esfera("liso#ffd89a!.95", (x + lado * (0.9 + i * (lanca - 1.2) / 11), h - 0.80, z + 0.1), 0.055, 8)
    s.esfera("liso#ff5a4a!.8", (x, h + 0.68, z), 0.08, 10)


def festa4(s):
    """O canteiro na hora azul: o hospital ainda é esqueleto, mas já tem luzinha, cimento fresco e um bolo em forma de prédio."""
    n4.canteiro(s)
    tira(s, (0.05, 2.25, 0.0, 1.35, -0.95, 0.25), (-0.35, 0.65, 0, 0.7, 2.1, 3.0), (0.85, 1.90, 0, 1.2, 2.3, 3.4), (2.15, 4.70, 0, 2.2, 1.15, 2.0), (2.60, 4.75, 0, 0.75, -1.3, 1.0), (1.75, 2.95, 0, 1.0, -0.25, 0.95), (0.6, 1.3, 0, 0.7, 1.0, 1.7), (1.75, 2.35, 0, 0.7, 2.2, 2.9), (-1.25, 0.15, 0, 1.0, -2.3, -0.8), (-1.05, 0.35, 0, 1.2, 2.7, 3.3), (-0.4, 0.45, 0, 1.0, -3.1, -2.4))
    predios(s, -15.0); grua(s, 5.4, -10.5)
    # a festa da cumeeira: tradição de quando a obra chega ao telhado. A do bolo chegou primeiro
    for x in (-2.32, 2.32):
        s.cil("tabua#c9a272", (x, 0, -3.36), 0.045, 3.76, seg=10)
    with s.em(0, 3.06, -3.33):
        P.faixa_pano(s, "faixa_festa4", 4.55, 0.60, Q.faixa("FESTA DA CUMEEIRA", VERDE4, "#fff3d0", "a do bolo · a da obra, em breve"), 0.05)
    # a laje molhada, com a fôrma de madeira em volta e a placa que ninguém leu
    s.caixa("liso#a3a6a5~.16", (-0.05, 0, -0.10), (5.1, 0.030, 2.75), 0.004, mapa=False)
    for x, z, w, d in ((-0.05, 1.30, 5.26, 0.05), (-0.05, -1.50, 5.26, 0.05), (-2.63, -0.10, 0.05, 2.85), (2.53, -0.10, 0.05, 2.85)):
        s.caixa("tabua#c9a272", (x, 0, z), (w, 0.085, d), 0.004, mapa=False)
    with s.em(-2.16, 0, 0.72, 0.30, 0, 0.05):
        s.caixa("tabua#c9a272", (0, 0, -0.02), (0.05, 0.62, 0.03), 0.004, mapa=False); s.caixa("liso#f0b41e~.5", (0, 0.40, 0), (0.62, 0.36, 0.018), 0.006, mapa=False)
        with s.em(0, 0.58, 0.0095):
            s.arte("cimento", 0.58, 0.32, Q.placa("Cimento fresco", "#26282d", "não pisar (tarde demais)"), ppm=520)
    # o andaime em que o Toninho almoça
    with s.em(no="andaime"):
        P.andaime(s, 2.38, -1.12, 0.0, 1.70, 0.72, 2.25, (1.10,)); P.capacete(s, 3.02, 1.14, -0.95, 0.5, "#e2701c")
    with s.em(1.86, 0, 0.62, -0.42):
        P.cavaletes(s, 0, 0, 0, 1.75, 0.80); y = 0.803; s.caixa("tecido#0f6e64", (0, y, 0), (0.78, 0.004, 0.84), 0.002, mapa=False); s.caixa("tecido#0f6e64", (0, y - 0.46, 0.408), (0.78, 0.464, 0.010), 0.003, mapa=False)
        with s.em(0, y - 0.24, 0.4145):
            s.arte("mesa_festa4", 0.72, 0.30, Q.placa("Fim da fase 4", VERDE4, "obra em breve · bolo agora"), ppm=420)
        bolo_predio(s, y + 0.004, "Fase 4", **BOLO4); quitutes(s, 1.72, y, 0.08)
        for i in range(6):
            K.copo(s, -0.74 + 0.085 * (i % 3), y, -0.22 - 0.085 * (i // 3))
    for a, b, n, q in (((-2.32, 3.72, -3.36), (2.32, 3.72, -3.36), 20, 0.10), ((-4.4, 2.62, 1.6), (-2.32, 3.72, -3.36), 20, 0.30), ((2.32, 3.72, -3.36), (4.6, 2.9, 2.4), 24, 0.35), ((-4.4, 2.62, 1.6), (4.6, 3.05, 2.4), 34, 0.30)):
        varal_de_luz(s, a, b, n, q)
    for x, z, h, sm in ((-1.05, -2.75, 2.1, 5), (1.30, -2.95, 2.1, 6)):
        P.baloes(s, x, z, h, 9, (VERDE4, "#e8b84a", "#f4f3ee", "#1d5fa8"), sm)
    for x, z, alvo in ((-4.3, 2.6, (0, 1.0, 0)), (4.45, 2.2, (0, 1.0, 0))):       # refletores de obra, no tripé
        for a in range(3):
            s.tubo("liso#e8a81c~.45", [(x, 1.5, z), (x + 0.42 * math.cos(a * TAU / 3), 0.0, z + 0.42 * math.sin(a * TAU / 3))], 0.014, 6)
        s.caixa("liso#2a2c31~.5", (x, 1.5, z), (0.36, 0.26, 0.12), 0.02, mapa=False)


# ───────────────────────── fase 5: Agência Federal ─────────────────────────
AZUL5, VIAS5 = "#1c5f86", ("#fbfaf5", "#ffe68a", "#f7b9c6")                       # as três vias de todo formulário: branca, amarela e rosa


def posse5(s):
    """Diretoria da Agência: três vias na mesa, dois carimbos no ar e uma caneta acorrentada ao patrimônio da União."""
    n5.diretoria(s); C.teto(s, "parede#eef1ea", moldura="carvalho"); y = 0.7815
    tira(s, (-0.96, 2.06, 0.7765, 1.75, -1.68, -0.42), (-0.10, 1.20, 0, 1.75, -2.85, -1.69), (-0.80, 1.90, 0, 1.35, 0.02, 1.00), (2.45, 3.70, 1.33, 1.75, -1.75, -1.0))
    pano_da_mesa(s, 0.55, 0.80, -0.437, 1.50, 0.50, "mesa_posse5", Q.placa("Posse", AZUL5, "em três vias de igual teor"), pano=f"tecido{AZUL5}")
    for i, x in enumerate((0.84, 0.55, 0.26)):                                  # a primeira via é a da esquerda de quem assina
        termo_na_mesa(s, x, y + 0.0015, -1.16, Q.doc("TERMO DE POSSE", 8, AZUL5, carimbo=f"{i + 1}ª VIA", corc="#7a4a8a", semente=14, papel=VIAS5[i]), 0.21, 0.30, f"via{i}", f"via_{'abc'[i]}")
    termo_na_mesa(s, -0.10, y + 0.0015, -1.16, Q.doc("PROTOCOLO", 7, "#a3202c", semente=15), 0.21, 0.30, "protocolo", "protocolo")
    for x in (0.24, 0.80):                                                      # o descanso da caneta
        s.caixa(K.OURO, (x, y, -0.74), (0.030, 0.016, 0.100), 0.004, mapa=False)
        for q in (-1, 1):
            s.caixa(K.OURO, (x, y + 0.012, -0.74 + q * 0.040), (0.022, 0.040, 0.010), 0.003, mapa=False)
    with s.em(-0.58, y, -0.90):                                                 # a bola de ferro: a caneta anterior foi para casa com alguém
        s.caixa("marmore#e9e4d8", (0, 0, 0), (0.30, 0.066, 0.21), 0.010, mapa=False); s.esfera("liso#2b2e35~.38*.7", (0.02, 0.145, 0), 0.088, 26); a = np.linspace(0, TAU, 18, endpoint=False); s.tubo("liso#9aa2ac~.28*1", np.stack([-0.078 + 0.020 * np.cos(a), 0.196 + 0.020 * np.sin(a), 0 * a], 1), 0.0045, 7, fecha=True)
        with s.em(0, 0.033, 0.1058):
            s.arte("patrimonio", 0.27, 0.050, '<div class="f c" style="background:#e8c46a;color:#1c2724;flex-direction:column;gap:1cqh"><div class="pb" style="font-size:36cqh;line-height:1;white-space:nowrap">PATRIMÔNIO DA UNIÃO</div><div class="b" style="font-size:27cqh;line-height:1;white-space:nowrap">caneta nº 000.001 · não sai da mesa</div></div>', ppm=1500)
    with s.em(0.55, 2.57, -2.62):
        P.faixa_pano(s, "faixa_posse5", 3.9, 0.52, Q.faixa("POSSE NA AGÊNCIA FEDERAL", AZUL5, "#fff3d0", "assinar, carimbar, protocolar e repetir"), 0.05)
    cores = (AZUL5, "#ffd95a", "#f4f3ee", "#f08aa0")
    for x in (-1, 1):
        P.bandeirolas(s, (0.55 + x * 2.05, 2.72, -2.60), (0.2 + x * 4.40, 2.74, -2.2), 9, 0.14, cores, 0.18)
    for x, z, h, sm in ((-2.30, -2.45, 2.0, 3), (3.35, -2.35, 2.05, 5)):
        P.baloes(s, x, z, h, 9, cores, sm)


VOLANTE = (lambda n: (np.array([0.115, 1.235, 0.0]), n, np.array([n[1], -n[0], 0.0]), 0.165))(np.array([-0.42, 0.9075, 0.0]))      # meio, eixo, para a frente, raio


def bolo_vias(s, y, w=0.70, d=0.46, h=0.115, massa="#8a5a34"):
    """Bolo em três vias: branca, amarela e rosa, com a nota de empenho em cima. Falta 0,25 da frente vezes 0,40 do lado: exatos 10% de cada via."""
    a, b = w * 0.25, d * 0.40; X0, X1, Z0, Z1 = -w / 2, w / 2, -d / 2, d / 2; s.caixa("escovado#d8dce0~.25*1", (0, y, 0), (w + 0.14, 0.014, d + 0.14), 0.006, mapa=False); y0 = y + 0.014

    def bloco(m, x0, x1, yy, hh, z0, z1, r=0.0015):
        s.caixa(m, ((x0 + x1) / 2, yy, (z0 + z1) / 2), (x1 - x0, hh, z1 - z0), r, mapa=False)
    for n, (cor, para) in enumerate(((VIAS5[2], "3ª via · Toninho"), (VIAS5[1], "2ª via · arquivo"), (VIAS5[0], "1ª via · quem pediu"))):
        c = f"liso{cor}~.45"
        for p, q, m in ((0, .42, f"liso{massa}~.95"), (.42, .56, "liso#fff0cf~.7"), (.56, 1.0, f"liso{massa}~.95")):
            bloco(m, X0 + .008, X1 - a - .0004, y0 + h * p, h * (q - p), Z0 + .008, Z1 - .008); bloco(m, X1 - a - .001, X1 - .008, y0 + h * p, h * (q - p), Z0 + .008, Z1 - b - .0004)
        for x0, x1, z0, z1 in ((X0, X1, Z0, Z0 + .010), (X0, X0 + .010, Z0, Z1), (X0, X1 - a, Z1 - .010, Z1), (X1 - .010, X1, Z0, Z1 - b)):
            bloco(c, x0, x1, y0, h, z0, z1)
        for x0, x1, z0, z1 in ((X0 - .010, X1 - a, Z0 - .010, Z1 + .010), (X1 - a - .001, X1 + .010, Z0 - .010, Z1 - b)):
            bloco(c, x0, x1, y0 + h, .014, z0, z1, 0.004)
        with s.em((X0 + X1 - a) / 2, y0 + h * 0.52, Z1 + 0.0012):
            s.arte(f"bolo_via{n}", w * 0.75 - 0.03, h * 0.72, f'<div class="f c" style="background:{cor};color:{AZUL5}"><div class="pb" style="font-size:54cqh;line-height:1;white-space:nowrap">{para}</div></div>', ppm=900)
        y0 += h + 0.014
    for i in range(9):                                                          # os furinhos do formulário contínuo
        s.cil("liso#6b7a86~.6", (X0 + 0.024, y0 - 0.0006, Z0 + 0.03 + i * (d - 0.06) / 8), 0.0065, 0.0016, seg=12)
    with s.em(-0.075, y0 + 0.0009, 0.0, 0, -PI / 2):
        s.arte("bolo_empenho", 0.44, 0.40, Q.doc("NOTA DE EMPENHO", 6, AZUL5, carimbo="EMPENHADO", corc="#c8323c", semente=21), ppm=700)
    s.cil("liso#f4f1ea~.5", (-0.05, y0, -0.17), 0.0035, 0.10, seg=8)
    with s.em(-0.05, y0 + 0.135, -0.166):
        s.caixa("liso#f4f1ea~.5", (0, -0.052, -0.004), (0.256, 0.104, 0.004), 0.002); s.arte("topo_bolo", 0.250, 0.098, f'<div class="f c" style="background:{AZUL5};color:#fff"><div class="pb" style="font-size:60cqh;line-height:1;white-space:nowrap">FASE 5</div></div>', ppm=1000)   # grande: na foto, de longe, o 5 parecia 6


def fatia_vias(s, y=0.0, w=0.70, d=0.46, h=0.115, massa="#8a5a34"):
    """O pedaço que falta: as três vias, uma em cima da outra."""
    a, b = w * 0.25, d * 0.40
    for n, cor in enumerate((VIAS5[2], VIAS5[1], VIAS5[0])):
        for p, q, m in ((0, .42, f"liso{massa}~.95"), (.42, .56, "liso#fff0cf~.7"), (.56, 1.0, f"liso{massa}~.95")):
            s.caixa(m, (-0.004, y + h * p, -0.004), (a - 0.010, h * (q - p), b - 0.010), 0.0015, mapa=False)
        c = f"liso{cor}~.45"; s.caixa(c, (a / 2 - 0.005, y, 0), (0.010, h, b), 0.0015, mapa=False); s.caixa(c, (0, y, b / 2 - 0.005), (a, h, 0.010), 0.0015, mapa=False); s.caixa(c, (0.003, y + h, 0.003), (a + 0.006, 0.014, b + 0.006), 0.004, mapa=False); y += h + 0.014
    return y


def globo(s, r=0.24):
    """Globo de espelhos: quadradinhos de metal em volta de uma esfera."""
    s.esfera("liso#5c6470~.4*.6", (0, 0, 0), r * 0.985, 24)
    for i in range(1, 14):
        f = i * PI / 14; n = max(3, round(28 * math.sin(f)))
        for k in range(n):
            with s.em(0, 0, 0, TAU * (k + 0.5 * (i % 2)) / n, f - PI / 2):
                s.caixa("escovado#eef3f8~.06*1", (0, -0.024, r), (0.046, 0.048, 0.004), 0.0008, mapa=False)
    s.cil("liso#8d939b~.3*1", (0, r * 0.98, 0), 0.030, 0.045, seg=14); s.cil("liso#8d939b~.3*1", (0, r, 0), 0.0035, 1.2, seg=6)


def festa5(s):
    """O almoxarifado nacional vira pista de dança: globo no gancho, bolo em três vias e a fatia já na empilhadeira."""
    n5.almoxarifado_nacional(s); C.teto(s, "concreto#8f979c")
    tira(s, (-1.45, 1.70, 0, 1.40, -0.85, 0.20), (2.05, 4.70, 0, 2.30, -0.15, 1.35), (1.40, 2.75, 0, 1.70, 0.0, 1.40), (-2.45, 0.10, 0, 1.10, 2.35, 3.34), (2.10, 4.50, 0, 1.40, 2.20, 3.34), (1.35, 4.60, 0, 0.60, 1.45, 2.05), (-3.0, -1.70, 0, 0.90, 0.10, 1.05))
    cores = (("papelao", "INSUMOS", None), ("liso#e9eef2~.5", "VACINA A", "#17a493"), ("papelao", "SERINGAS", None), ("papelao", "VACINA B", "#2a5be0"), ("liso#e9eef2~.5", "LUVAS", "#6a4fa8"))
    def cargas(s, i, j):
        m, r, f = cores[(i * 2 + j) % 5]; P.carga(s, 0, 0, 0.0, 4, 2, 2, (0.37, 0.30, 0.38), m, r, f, falta=(0, 2, 1, 0, 3, 0)[(i * 3 + j) % 6])
    P.porta_paletes(s, 0.30, -2.86, 0.0, 2, 1.70, 0.88, (0.0, 0.98), 1.72, cargas)
    with s.em(0.10, 2.52, -2.38):
        P.faixa_pano(s, "faixa_festa5", 4.4, 0.58, Q.faixa("FESTA DO EMPENHO", AZUL5, "#fff3d0", "reservada, liquidada e quase toda servida"), 0.05)
    with s.em(1.86, 0, 0.62, -0.42):                                            # a mesa é uma pilha de paletes
        for i in range(7):
            P.palete(s, 0.012 * (-1) ** i, 0.008 * (-1) ** (i // 2), 0.0, 1.62, 0.78, i * 0.112)
        y = 7 * 0.112; s.caixa("tecido#fbfaf4", (0, y, 0), (1.10, 0.004, 0.80), 0.002, mapa=False); s.caixa(f"tecido{AZUL5}", (0, y + 0.004, 0), (0.80, 0.004, 0.84), 0.002, mapa=False); s.caixa(f"tecido{AZUL5}", (0, y - 0.44, 0.412), (0.80, 0.448, 0.010), 0.003, mapa=False)
        with s.em(0, y - 0.225, 0.4185):
            s.arte("mesa_festa5", 0.74, 0.30, Q.placa("Fim da fase 5", AZUL5, "servir em três vias"), ppm=420)
        bolo_vias(s, y + 0.008)
        quitutes(s, 1.62, y + 0.004, 0.06)
    for a, b, n in (((-4.6, 2.80, -2.0), (4.6, 2.80, -2.0), 34), ((-4.6, 2.82, 0.8), (4.6, 2.82, 0.8), 34), ((-4.6, 2.78, 2.4), (4.6, 2.78, 2.4), 34)):
        varal_de_luz(s, a, b, n, 0.16)
    for x, z, h, sm in ((-1.62, -2.30, 2.15, 5), (2.30, -2.20, 2.15, 6)):
        P.baloes(s, x, z, h, 9, (AZUL5, "#ffd95a", "#f4f3ee", "#f08aa0"), sm)
    for x, z, c in ((-2.75, 0.95, "#f08aa0"), (4.20, 0.55, "#ffd95a"), (-0.95, -1.95, "#2a9ad0")):
        P.cone(s, x, z, 0.55); chapeu_de_cone(s, x, 0.50, z, c, 0.20)


# ───────────────────────── fase 6: Ministério ─────────────────────────
AZUL6, OURO6 = "#1f3f7a", "#d9b86a"; BOLO6 = dict(massa="#6b3a22", cobre="#fbf3e2", cor=AZUL6)


def posse6(s):
    """Gabinete do ministério: a pasta tem emblema, cantoneira dourada e uma fila inteira dentro."""
    n6.gabinete_ministro(s); C.teto(s, "parede#f4f0e6", moldura="nogueira"); y = 0.7815
    tira(s, (-1.20, 1.90, 0.7765, 1.75, -1.72, -0.48), (-0.45, 1.15, 0, 1.75, -2.90, -1.72), (-0.95, 1.65, 0, 1.35, 0.00, 0.95))
    pano_da_mesa(s, 0.35, 0.80, -0.487, 1.50, 0.50, "mesa_posse6", Q.placa("Posse", AZUL6, "a pasta veio cheia"), pano="tecido#23488c")
    s.caixa("couro#7a2f2a~.4", (0.35, y - 0.0005, -1.23), (0.40, 0.002, 0.46), 0.001, mapa=False); termo_na_mesa(s, 0.35, y + 0.0030, -1.23, Q.doc("TERMO DE POSSE", 9, AZUL6, carimbo="MINISTÉRIO", corc=Q.VERDE, semente=16))
    with s.em(2.12, 0, -1.62):                                                  # a caneta já é tão grande que tem pé de bandeira
        s.torno(K.OURO, (0, 0, 0), [(0, 0), (0.17, 0), (0.17, 0.018), (0.12, 0.040), (0.062, 0.075), (0.052, 0.200), (0.062, 0.215), (0.045, 0.215), (0.045, 0.050), (0, 0.050)], 30)
        with s.em(0, 0.125, 0.062):
            s.arte("base_caneta6", 0.075, 0.075, '<div class="f c" style="background:#1f3f7a;color:#ffe9ae"><div class="pb" style="font-size:60cqh;line-height:1">6</div></div>', ppm=1200)
    with s.em(0.35, 2.53, -2.62):
        P.faixa_pano(s, "faixa_posse6", 3.6, 0.46, Q.faixa("POSSE NO MINISTÉRIO", AZUL6, "#fff3d0", "a pasta é uma só, a fila é que são muitas"), 0.05)
    cores = ("#2a5be0", "#e8b84a", "#f4f3ee", "#17a493")
    for x in (-1, 1):
        P.bandeirolas(s, (0.35 + x * 1.90, 2.74, -2.60), (0.1 + x * 4.45, 2.76, -2.2), 9, 0.14, cores, 0.18)
    for x, z, h, sm in ((-2.35, -2.45, 2.0, 3), (3.20, -2.45, 2.05, 5)):
        P.baloes(s, x, z, h, 9, cores, sm)


def lustre(s, x, y, z, e=1.0):
    """Lustre de duas rodas, com lâmpadas de vela e pingentes. `y`: altura do teto."""
    with s.em(x, y, z, e=e):
        s.torno(K.OURO, (0, -0.050, 0), [(0, 0), (0.060, 0.004), (0.105, 0.030), (0.110, 0.050), (0, 0.050)], 24); s.cil(K.OURO, (0, -0.60, 0), 0.012, 0.56, seg=8); s.esfera(K.OURO, (0, -0.62, 0), 0.052, 14); s.torno(K.OURO, (0, -0.42, 0), [(0.012, 0), (0.046, 0.030), (0.030, 0.060), (0.012, 0.080)], 16); s.torno("liso#e8f4ff~.05", (0, -0.735, 0), [(0, 0), (0.022, 0.030), (0, 0.075)], 8)
        for r, h, n in ((0.48, -0.48, 10), (0.27, -0.26, 6)):
            a = np.linspace(0, TAU, 40, endpoint=False); s.tubo(K.OURO, np.stack([r * np.cos(a), np.full(40, h), r * np.sin(a)], 1), 0.010, 6, fecha=True)
            for i in range(n):
                b = TAU * (i + 0.5 * (n == 6)) / n; px, pz = r * math.cos(b), r * math.sin(b); s.tubo(K.OURO, [(0, h - 0.06, 0), (px * 0.5, h - 0.10, pz * 0.5), (px, h, pz)], 0.007, 5); s.torno(K.OURO, (px, h, pz), [(0.008, 0), (0.026, 0.012), (0.024, 0.016), (0, 0.010)], 12)
                s.cil("liso#f6efdc~.5", (px, h + 0.010, pz), 0.0105, 0.070, seg=8); s.torno("liso#ffd98f!.95", (px, h + 0.080, pz), [(0, 0), (0.017, 0.020), (0.012, 0.045), (0, 0.068)], 8); s.torno("liso#e8f4ff~.05", (px, h - 0.080, pz), [(0, 0), (0.013, 0.024), (0, 0.060)], 6)
                c = b + PI / n; s.torno("liso#e8f4ff~.05", (r * math.cos(c), h - 0.062, r * math.sin(c)), [(0, 0), (0.010, 0.018), (0, 0.046)], 6)


def torre_de_tacas(s, x, y, z, base=4):
    """Taças empilhadas, servidas de guaraná."""
    with s.em(x, y, z):
        s.torno("escovado#e3e7ea~.16*1", (0, 0, 0), [(0, 0), (0.28, 0), (0.30, 0.012), (0.285, 0.014), (0, 0.006)], 36); y0, p = 0.010, 0.098
        for k in range(base, 0, -1):
            for i in range(k):
                for j in range(k - i):
                    a, b = (i + j / 2 - (k - 1) / 3 - (k - 1) / 6) * p, (j * 0.866 - (k - 1) * 0.2887) * p
                    s.torno("liso#eef6f8~.06", (a, y0, b), [(0, 0), (0.026, 0.001), (0.004, 0.006), (0.004, 0.050), (0.010, 0.054), (0, 0.054)], 14); s.torno("liso#e39a2c~.07!.10", (a, y0, b), [(0.004, 0.050), (0.022, 0.060), (0.045, 0.084), (0, 0.084)], 14); s.torno("liso#f4fafb~.06", (a, y0, b), [(0.0445, 0.083), (0.0475, 0.088), (0.0435, 0.088), (0.0435, 0.084)], 14)
            y0 += 0.0875


def bolo_caminhao(s, y, texto, cor=AZUL6):
    """O bolo de cinco andares em cima do caminhão que o trouxe, que também é de bolo. A frente do caminhão é +x."""
    choc, creme, az = "liso#3a2013~.55", "liso#fbf3e2~.45", f"liso{cor}~.32"; s.caixa("escovado#d8dce0~.25*1", (0, y, 0), (1.66, 0.014, 0.66), 0.006, mapa=False); y0 = y + 0.014
    for x, r in ((-0.66, 0.064), (-0.50, 0.064), (0.50, 0.088)):                 # rodas de biscoito recheado
        for q in (-1, 1):
            s.cil(choc, (x, y0 + r, q * 0.225 - 0.036), r, 0.072, seg=24, eixo="z"); s.cil(creme, (x, y0 + r, q * 0.225 - 0.040), r * 0.57, 0.080, seg=18, eixo="z"); s.cil(az, (x, y0 + r, q * 0.225 - 0.044), r * 0.23, 0.088, seg=12, eixo="z")
    s.caixa(choc, (-0.08, y0 + 0.088, 0), (1.48, 0.045, 0.32), 0.010, mapa=False); s.caixa(creme, (-0.27, y0 + 0.133, 0), (1.06, 0.030, 0.54), 0.012, mapa=False)
    for q in (-1, 1):
        with s.em(-0.27, y0 + 0.095, q * 0.262, 0 if q > 0 else PI):
            s.caixa(az, (0.05, -0.036, 0.014), (0.70, 0.072, 0.010), 0.003, mapa=False)
        with s.em(-0.27 + (0.05 if q > 0 else -0.05), y0 + 0.095, q * 0.2825, 0 if q > 0 else PI):
            s.arte("carga6", 0.68, 0.062, '<div class="f c" style="background:#1f3f7a;color:#ffe9ae"><div class="pb" style="font-size:min(62cqh,5.6cqw);line-height:1;white-space:nowrap">CARGA FRÁGIL · CHEGOU 90%</div></div>', ppm=900, dupla=False)
    with s.em(0.53, y0 + 0.105, 0):                                             # a cabine
        s.caixa(az, (0, 0, 0), (0.38, 0.20, 0.50), 0.045, mapa=False); s.caixa(az, (-0.03, 0.15, 0), (0.31, 0.21, 0.46), 0.055, mapa=False); s.caixa("liso#cfeaf4~.10", (0.126, 0.205, 0), (0.008, 0.105, 0.36), 0.004, mapa=False); s.caixa(creme, (0.186, 0.035, 0), (0.012, 0.060, 0.34), 0.004, mapa=False); s.caixa(choc, (0.196, -0.045, 0), (0.030, 0.050, 0.52), 0.010, mapa=False)
        for q in (-1, 1):
            s.esfera("liso#ffd95a~.3!.25", (0.186, 0.125, q * 0.175), 0.030, 14); s.caixa("liso#cfeaf4~.10", (-0.02, 0.205, q * 0.2305), (0.17, 0.095, 0.006), 0.003, mapa=False)
        with s.em(0.1945, 0.065, 0, PI / 2):
            s.arte("placa6", 0.20, 0.050, '<div class="f c" style="background:#f4f3ee;color:#16294d;border:4cqh solid #16294d"><div class="pb" style="font-size:70cqh;line-height:1;white-space:nowrap">FASE 6</div></div>', ppm=1100)
    bolo(s, -0.27, y0 + 0.163, 0, texto, falta=62, andares=((0.30, 0.135), (0.235, 0.125), (0.175, 0.115), (0.122, 0.105), (0.074, 0.095)), **BOLO6)


def festa6(s):
    """Noite de gala na casa do governo: lustres acesos, cortina de ouro e um bolo que veio de caminhão, com caminhão e tudo."""
    n6.casa_governo(s); C.teto(s, "parede#f6efdc", moldura="liso#e6cf8f~.4*.2")
    C.html(s, vista_palacio='<div style="width:100%;height:100%;position:relative;overflow:hidden;background:#0a1230"><div style="position:absolute;inset:0;filter:brightness(.34) saturate(.75) contrast(1.1)">' + Q.VISTAS["palacio"] + '</div><div style="position:absolute;inset:0;background:linear-gradient(180deg,#0a1450cc,#1c2c7a88 70%,#40305a66)"></div></div>')
    tira(s, (-1.30, 2.05, 0, 1.75, -2.88, -0.68), (2.00, 2.55, 0, 0.60, -1.10, -0.50), (0.60, 1.65, 0, 1.40, -0.45, 0.60), (-3.40, -1.30, 0, 1.30, -0.50, 2.05), (-4.62, -3.70, 0, 1.80, -1.60, -0.55), (2.95, 3.70, 0, 2.30, -3.34, -2.66))
    with s.em(-2.62, 0, -1.22, 0.36):
        mesa_toalha(s, 1.86, 0.84, 0.76, pano="tecido#f7f2e4", faixa="tecido#23488c", chave="mesa_festa6", html=Q.placa("Fim da fase 6", AZUL6, "entrega feita, menos dez por cento")); bolo_caminhao(s, 0.775, "FASE 6")
    with s.em(2.62, 0, -1.55, -0.30):                                           # a torre de taças
        s.torno("tecido#f7f2e4", (0, 0, 0), [(0, 0.012), (0.50, 0.012), (0.455, 0.40), (0.440, 0.77), (0, 0.775)], 40, raio=lambda a, h: 1 + 0.045 * (1 - h / 0.80) * np.sin(14 * a)); s.torno("tecido#23488c", (0, 0.775, 0), [(0, 0), (0.455, 0), (0.458, 0.004), (0, 0.005)], 40); torre_de_tacas(s, 0, 0.780, 0)
        with s.em(0, 0.52, 0.452, 0, -0.05):
            s.arte("guarana", 0.34, 0.15, Q.placa("Guaraná", "#1f7a45", "brinde sem aditivo"), ppm=700)
    with s.em(0.35, 2.56, -2.46):
        P.faixa_pano(s, "faixa_festa6", 3.5, 0.50, Q.faixa("BAILE DO MINISTÉRIO", AZUL6, "#fff3d0", "traje a rigor, gasto dentro do teto"), 0.05)
    for x, z in ((-1.95, -0.85), (2.20, -0.85)):
        lustre(s, x, 2.90, z)
    cores = ("#2a5be0", "#e8b84a", "#f4f3ee", "#e8b84a")
    for x, z, h, sm in ((-1.42, -2.62, 2.10, 5), (3.62, -2.35, 2.15, 6)):
        P.baloes(s, x, z, h, 9, cores, sm)


# ───────────────────────── fase 7: Presidência ─────────────────────────
AZUL7, OURO7, VERDE7 = "#1a46d4", "#e8b84a", "#12813f"; BOLO7 = dict(massa="#6b3a1e", cobre="#fdf6ea")
CARREIRA = (("UPA", "#2f9a5f"), ("SECRETARIA", "#b5384a"), ("CONSÓRCIO", "#7a55c0"), ("ESTADO", "#2f86c4"), ("AGÊNCIA", "#17a08f"), ("MINISTÉRIO", "#27498f"), ("PRESIDÊNCIA", "#d99a1c"))      # um andar do bolo para cada fase


def santinho_sem_rosto(lema, cor, cor2):
    """Cartaz só com o número: a candidatura é de quem estiver jogando."""
    return (f'<div style="width:100%;height:100%;position:relative;overflow:hidden;background:{cor};color:#fff"><div style="position:absolute;left:-10%;top:64%;width:120%;height:22%;background:{cor2};transform:rotate(-7deg)"></div>'
            f'<div class="pd" style="position:absolute;left:0;right:0;top:6cqh;text-align:center;font-size:56cqh;line-height:1">10</div><div class="pb" style="position:absolute;left:0;right:0;bottom:3.5cqh;text-align:center;font-size:min(12cqh,{128 / max(len(lema), 6):.1f}cqw);line-height:1;white-space:nowrap">{lema}</div></div>')


def posse7(s):
    """Comitê de campanha na noite do lançamento: cartazes sem rosto, relógio da eleição e um compromisso assinado em vidro."""
    n7.comite_campanha(s); C.teto(s, "parede#f4f0e2")
    C.html(s, san0=santinho_sem_rosto("COM FONTE", AZUL7, OURO7), san1=santinho_sem_rosto("COM PRAZO", "#d99a1c", AZUL7), san2=santinho_sem_rosto("CONTA ABERTA", "#1f8a4d", OURO7), bilhete=Q.bilhete("Doação?<br>Só com recibo.", "#fff3a0", "#1d4fb0"))
    tira(s, (-0.95, 0.24, 0, 1.15, -0.16, 0.85), (-1.00, -0.10, 0, 1.05, -2.15, -1.36), (0.60, 1.50, 0, 1.05, -2.15, -1.36), (-2.35, -1.405, 0, 1.15, -1.20, -0.05), (2.30, 4.55, 0, 1.35, -1.10, 1.05), (-4.00, -2.60, 0, 1.95, 1.70, 3.00), (-1.45, 2.15, 2.10, 2.85, -3.40, -3.05))
    with s.em(no="faixa_lancamento"), s.em(0.35, 2.49, -3.24):
        P.faixa_pano(s, "faixa_posse7", 4.3, 0.56, Q.faixa("LANÇAMENTO DA CANDIDATURA", OURO7, "#15307f", "promessa, aqui, só com fonte, prazo e conta aberta"), 0.05)
    cores = (AZUL7, OURO7, "#1f8a4d", "#f4f3ee")
    for x in (-1, 1):
        P.bandeirolas(s, (0.35 + x * 2.25, 2.78, -3.20), (x * 4.55, 2.72, -2.2), 8, 0.14, cores, 0.18)
    for x, z, h, sm in ((-2.25, -2.62, 2.05, 3), (4.05, -2.35, 2.10, 5)):
        P.baloes(s, x, z, h, 9, cores, sm)


def predios_ao_fundo(s, x0, x1, z0, z1, semente=8, alto=(4.0, 12.0)):
    """Prédios com janelas acesas atrás do palco."""
    g = np.random.default_rng(semente); x = x0
    while x < x1:
        w, h, z = g.uniform(2.4, 4.4), g.uniform(*alto), g.uniform(z0, z1); s.caixa(("concreto#2c3448", "concreto#3a3546", "concreto#283044")[g.integers(3)], (x + w / 2, 0, z), (w - 0.2, h, 3), 0.01, mapa=False)
        for i in range(int((w - 0.6) / 0.62)):
            for j in range(int((h - 1.0) / 0.95)):
                if g.random() < 0.50:
                    a, b = x + 0.42 + i * 0.62, 1.0 + j * 0.95; c = ("ffcf86", "ffe2b0", "ffbf6a", "cfe2ff")[g.integers(4)]; s.quad(f"liso#{c}!{g.uniform(.10, .34):.2f}", (a, b, z + 1.51), (a + .36, b, z + 1.51), (a + .36, b + .56, z + 1.51), (a, b + .56, z + 1.51))
        x += w


def festa7(s):
    """Noite na praça, fim de campanha: o bolo da carreira no palco e a urna do bolo ao lado."""
    C.praca(s); s.info["externo"] = 1
    C.html(s, comicio='<div class="f c col" style="position:relative;background:linear-gradient(170deg,#2a5bf0,#12309a);overflow:hidden;color:#fff"><div style="position:absolute;left:-10%;top:64%;width:120%;height:56%;background:#e8b84a;transform:rotate(-3deg)"></div><div class="pd" style="position:absolute;left:0;width:100%;top:15cqh;font-size:9.6cqw;line-height:1;white-space:nowrap">FIM DE CAMPANHA</div>'
           '<div class="b" style="position:absolute;left:0;width:100%;top:76cqh;font-size:4.5cqw;line-height:1;color:#15307f;white-space:nowrap">o bolo é do povo, a conta é aberta</div></div>',
           pesquisa=Q.tela("BOCA DE BOLO", Q.barras([90, 10], ["No bolo", "Sumiu"], unid="%", destaque=1, corD=OURO7), cor=AZUL7, sub="±1 fatia"), tesouraria=Q.placa("Prestação de contas", "#1f7a45", "palco, som e bolo: tudo declarado"))
    for k, a in s.artes.items():                                            # o nome em cada microfone, com folga dos dois lados
        if k.startswith("im_"):
            a["html"] = Q.texto_simples(k[3:], a["html"].split("background:")[1].split(";")[0], "#ffffff", tam=f"{118 / max(len(k) - 3, 4):.1f}cqw")
    tira(s, (-3.25, 3.05, 0, 1.45, -0.05, 0.66), (-1.98, -0.45, 0.60, 2.20, -3.08, -1.98), (-1.15, 1.35, 0.60, 1.05, -1.62, -1.05))
    with s.em(-1.45, 0.62, -1.66):                                              # a mesinha do bolo
        s.torno("tecido#f7f2e4", (0, 0, 0), [(0, 0.004), (0.58, 0.004), (0.545, 0.16), (0.530, 0.29), (0, 0.295)], 44, raio=lambda a, h: 1 + 0.040 * (1 - h / 0.31) * np.sin(16 * a)); s.torno(f"tecido{AZUL7}", (0, 0.295, 0), [(0, 0), (0.545, 0), (0.548, 0.004), (0, 0.005)], 44)
    cores = (AZUL7, OURO7, "#1f8a4d", "#f4f3ee")
    for x, z, h, sm in ((-3.05, -1.35, 2.75, 3), (3.30, -1.35, 2.75, 5)):
        P.baloes(s, x, z, h, 10, cores, sm)
    with s.em(no="cidade_norte"):
        predios_ao_fundo(s, -19.0, 19.0, -20.0, -15.0)


def bolo_carreira(s):
    """O bolo de sete andares, um para cada fase, com a fatia de 36 graus faltando de cima a baixo (nas costas: o prato gira). A origem é o meio da base."""
    a0, a1 = (270 + 18) * GRAU, (270 - 18 + 360) * GRAU; s.torno("escovado#e0ac4c~.24", (0, 0, 0), [(0, 0), (0.50, 0), (0.505, 0.010), (0.49, 0.022), (0, 0.022)], 48); y0, h = 0.022, 0.150
    for n, (nome, cor) in enumerate(CARREIRA):
        r = 0.445 - 0.057 * n; c = f"liso{BOLO7['cobre']}~.42"
        for p, q, m in ((0, .40, f"liso{BOLO7['massa']}~.95"), (.40, .56, "liso#fff0cf~.7"), (.56, 1.0, f"liso{BOLO7['massa']}~.95")):
            P.arco(s, m, 0, 0, 0.0015, r - 0.013, a0, a1, y0 + h * p, y0 + h * q, 40)
        P.arco(s, c, 0, 0, r - 0.013, r, a0, a1, y0, y0 + h, 48); P.arco(s, c, 0, 0, 0.0015, r + 0.004, a0, a1, y0 + h, y0 + h + 0.014, 48); P.arco(s, f"liso{cor}~.40", 0, 0, r, r + 0.0035, a0 + 0.02, a1 - 0.02, y0 + 0.030, y0 + 0.112, 48); m = int(TAU * r * 0.9 / 0.038)
        for i in range(m + 1):
            a = a0 + 0.05 + (a1 - a0 - 0.10) * i / m; s.esfera(f"liso{cor if i % 2 else BOLO7['cobre']}~.4", (r * math.cos(a) * 0.985, y0 + h + 0.014, r * math.sin(a) * 0.985), 0.0150, 9); s.esfera(c, ((r + 0.004) * math.cos(a), y0 + 0.010, (r + 0.004) * math.sin(a)), 0.0125, 8)
        w = min(0.36, 1.72 * r)
        with s.em(0, y0 + 0.071, r + 0.010):
            s.caixa(f"liso{cor}~.40", (0, -0.036, -0.012), (w, 0.072, 0.012), 0.003, mapa=False); s.arte(f"andar_{'abcdefg'[n]}", w - 0.012, 0.062, f'<div class="f c" style="background:{cor};color:#fff"><div class="bc" style="font-size:min(82cqh,{178 / (len(nome) + 3):.1f}cqw);line-height:1;letter-spacing:.02em;white-space:nowrap">{n + 1} · {nome}</div></div>', ppm=1250)
        y0 += h + 0.014
    s.cil("liso#f4f1ea~.5", (0, y0 - 0.02, 0), 0.0045, 0.075, seg=8); a = np.linspace(0, TAU, 11)[:-1] + PI / 2; k = np.where(np.arange(10) % 2 == 0, 0.078, 0.034)
    with s.em(0, y0 + 0.110, 0):
        s.prisma("liso#f0b52e~.25*.6", np.stack([k * np.cos(a), k * np.sin(a)], 1).tolist(), 0.020, -0.010, 0.002, plano="xy", mapa=False)


def fatia_carreira(s):
    """A fatia que falta, com os sete andares: vira uma torrezinha no prato."""
    s.torno("liso#f4f1ea~.35", (0, 0, 0), [(0, 0), (0.07, 0), (0.118, 0.014), (0.120, 0.016), (0.07, 0.005), (0, 0.005)], 30); y0 = 0.007
    with s.em(-0.075, 0, 0.0):
        for n, (_, cor) in enumerate(CARREIRA):
            r, h, w = 0.185 - 0.0215 * n, 0.052, 20 * GRAU
            for p, q, m in ((0, .40, f"liso{BOLO7['massa']}~.95"), (.40, .56, "liso#fff0cf~.7"), (.56, 1.0, f"liso{BOLO7['massa']}~.95")):
                P.arco(s, m, 0, 0, 0.006, r - 0.006, -w, w, y0 + h * p, y0 + h * q, 8)
            P.arco(s, f"liso{cor}~.42", 0, 0, r - 0.006, r, -w, w, y0, y0 + h, 8); P.arco(s, f"liso{BOLO7['cobre']}~.42", 0, 0, 0.006, r + 0.002, -w, w, y0 + h, y0 + h + 0.006, 8); y0 += h + 0.006
        s.esfera("liso#c8323c~.3", (0.032, y0 + 0.010, 0), 0.015, 12)


def urna_do_bolo(s, w=0.76, h=0.80, d=0.54):
    """Urna de papelão pintado, sem fundo e sem tampa: quem se esconde nela depois sai vestido com ela. A origem é o meio."""
    for q in (-1, 1):
        s.caixa(f"liso{AZUL7}~.5", (0, -h / 2, q * (d / 2 - 0.010)), (w, h, 0.020), 0.004, mapa=False); s.caixa(f"liso{AZUL7}~.5", (q * (w / 2 - 0.010), -h / 2, 0), (0.020, h, d - 0.02), 0.004, mapa=False)
        for y in (-h / 2, h / 2 - 0.035):
            s.caixa(f"liso{OURO7}~.4", (0, y, q * (d / 2 + 0.003)), (w + 0.014, 0.035, 0.012), 0.004, mapa=False); s.caixa(f"liso{OURO7}~.4", (q * (w / 2 + 0.003), y, 0), (0.012, 0.035, d + 0.014), 0.004, mapa=False)
        with s.em(0, 0.0, q * (d / 2 + 0.0015), 0 if q > 0 else PI):
            s.arte("urna7", w - 0.03, h - 0.09, f'<div class="f c col" style="background:linear-gradient(170deg,#2a5bf0,#12309a);color:#fff"><div class="pb" style="font-size:27cqh;line-height:.95;text-align:center">URNA<br>DO BOLO</div><div class="b" style="font-size:8.6cqh;color:#ffe08a;margin-top:5cqh;white-space:nowrap">uma fatia por voto</div></div>', ppm=700)


# ───────────────────────── o que cada cargo tem na mão ─────────────────────────
def objetos_cargos(s):
    """Cada objeto é um nó com a origem no ponto em que é segurado. O nome não pode terminar em número. As letras seguem as fases: b = 2, c = 3…"""
    s.info["externo"] = 1
    with s.em(no="caneta_b"):
        caneta(s, 0.42, 0.0170, "liso#6a1626~.18"); laco(s, 0.362, 0.0178, e=1.15)
    with s.em(no="termo_b"):
        termo_erguido(s, Q.doc("TERMO DE POSSE", 9, VINHO, carimbo="ASSINADO", corc=Q.VERDE, semente=8), "termo_b")
    with s.em(no="caneta_c"):                                               # três cintas: uma para cada cidade
        caneta(s, 0.50, 0.0195, "liso#4a3590~.18", aneis=((0.40, "liso#2f7fb5~.3"), (0.50, "liso#a35a2a~.3"), (0.60, "liso#e2701c~.3")))
    with s.em(no="termo_c"):
        termo_erguido(s, Q.doc("TERMO DE POSSE", 9, ROXO, carimbo="ASSINADO", corc=Q.VERDE, semente=9), "termo_c")
    with s.em(no="caneta_d"):
        caneta(s, 0.70, 0.0240, "liso#f3ecd9~.16", aneis=((0.44, f"liso{VERDE4}~.3"), (0.56, "liso#1d5fa8~.3")))
    with s.em(no="termo_d"):
        termo_erguido(s, Q.doc("TERMO DE POSSE", 9, VERDE4, carimbo="ASSINADO", corc=Q.VERDE, semente=12), "termo_d")
    with s.em(no="bandeja"):                                                # a bandeja dos recibos, vazia: a origem é o meio da face de baixo
        s.caixa("nogueira", (0, 0, 0), (0.40, 0.012, 0.28), 0.004, mapa=False)
        for x, z, w, d in ((0, 0.134, 0.40, 0.012), (0, -0.134, 0.40, 0.012), (0.194, 0, 0.012, 0.28), (-0.194, 0, 0.012, 0.28)):
            s.caixa("nogueira", (x, 0, z), (w, 0.085 if z <= 0 else 0.070, d), 0.004, mapa=False)
        with s.em(0, 0.037, 0.1408):
            s.arte("recibos", 0.36, 0.064, '<div class="f c" style="background:#fbf6e6;color:#a3202c;border:.6cqw solid #a3202c"><div class="pb" style="font-size:66cqh;line-height:1;white-space:nowrap;letter-spacing:.04em">RECIBOS</div></div>', ppm=1200)
    with s.em(no="colher"):                                                 # colher de pedreiro com a prumada que falta: a origem é o meio da fatia
        s.prisma("escovado#c9ced4~.3*1", [(-0.150, -0.085), (-0.150, 0.085), (0.150, 0.020), (0.165, 0.0), (0.150, -0.020)], 0.004, -0.004, 0.001, mapa=False); s.tubo("liso#3a3d44~.4*.8", [(-0.148, 0, 0), (-0.185, 0.004, 0), (-0.200, 0.040, 0), (-0.225, 0.046, 0)], 0.007, 8); s.tubo("tabua#b9844e", [(-0.222, 0.046, 0), (-0.335, 0.046, 0)], 0.0145, 12)
        for p, q, m in ((0, .045, f"liso{BOLO4['massa']}~.95"), (.045, .063, "liso#fff0cf~.7"), (.063, .112, f"liso{BOLO4['massa']}~.95"), (.112, .126, f"liso{VERDE4}~.42")):
            s.caixa(m, (-0.015, p, 0), (0.150, q - p, 0.120), 0.002, mapa=False)
        s.caixa(f"liso{BOLO4['cobre']}~.45", (0.062, 0, 0), (0.008, 0.112, 0.122), 0.002, mapa=False); s.caixa(f"liso{BOLO4['cobre']}~.45", (-0.015, 0, 0.062), (0.150, 0.112, 0.008), 0.002, mapa=False)
        for x in (-0.050, 0.025):
            s.caixa("liso#ffd98a~.3!.45", (x, 0.030, 0.0665), (0.045, 0.050, 0.003), 0.002, mapa=False)
    with s.em(no="ambulancia", e=0.078):                                    # a de brinquedo, de frente para +x
        P.furgao(s, 0, 0, 0, "#f6f6f3", "#c8323c", "AMBULÂNCIA", "8 MUNICÍPIOS")
    with s.em(no="boia"):                                                  # um pneu na cintura: a origem é o meio dele
        pneu(s, 0, -0.10, 0, 0.250, 0.430, 0.200)
    for l, b in (("b", BOLO2), ("c", BOLO3)):
        with s.em(no=f"fatia_{l}"):
            fatia(s, **b)
    with s.em(no="almofada"):                                               # almofada de cerimônia: a origem é o meio da face de baixo
        s.almofada("tecido#8a1f30", (0, 0, 0), (0.50, 0.075, 0.27), (0.35, 0.6), 22, 10)
        for x in (-1, 1):
            for z in (-1, 1):
                s.torno("liso#d9a83a~.4*.5", (x * 0.212, -0.012, z * 0.112), [(0, 0), (0.014, 0.004), (0.010, 0.036), (0.006, 0.046), (0.011, 0.054), (0, 0.064)], 10)
    # fase 5: caneta de 95 cm com corrente, dois carimbos, as três vias e a empilhadeira
    with s.em(no="caneta_e"):
        caneta(s, 0.95, 0.0280, "liso#16324a~.14", aneis=tuple((a, f"liso{c}~.3") for a, c in zip((0.42, 0.50, 0.58), VIAS5))); a = np.linspace(0, TAU, 16, endpoint=False); s.tubo("liso#9aa2ac~.28*1", np.stack([0.018 * np.cos(a), 0.966 + 0.018 * np.sin(a), 0 * a], 1), 0.0042, 7, fecha=True)
    with s.em(no="elo"):
        a = np.linspace(0, TAU, 16, endpoint=False); s.tubo("liso#aab2bc~.25*1", np.stack([np.sign(np.cos(a)) * 0.0105 + 0.0125 * np.cos(a), 0.0125 * np.sin(a), 0 * a], 1), 0.0042, 6, fecha=True)
    with s.em(no="carimbo_e"):                                              # a origem é onde a mão segura; a borracha fica 23 cm abaixo
        s.caixa("liso#8a1f2c~.7", (0, -0.232, 0), (0.215, 0.014, 0.150), 0.004, mapa=False); s.caixa("mogno", (0, -0.220, 0), (0.240, 0.070, 0.175), 0.014, mapa=False); s.torno("mogno", (0, 0, 0), [(0, -0.150), (0.060, -0.150), (0.042, -0.128), (0.027, -0.090), (0.027, -0.050), (0.031, 0.0), (0.028, 0.045), (0.022, 0.056)], 24); s.esfera("mogno", (0, 0.090, 0), 0.044, 18); s.torno(K.OURO, (0, -0.108, 0), [(0.030, 0), (0.037, 0.004), (0.037, 0.012), (0.030, 0.016)], 24)
    for no, cor in (("marca_rosa", VIAS5[2]), ("marca_branca", "#fbfaf5")):       # o carimbo no papel, de frente para quem assina
        with s.em(no=no), s.em(0, 0, 0, 0, -PI / 2), s.em(0, 0, 0.0, 0, 0, PI):
            s.arte(no, 0.190, 0.105, f'<div class="f c" style="background:{cor}"><div class="bc" style="border:5cqh solid #b3202c;border-radius:8cqh;color:#b3202c;font-size:42cqh;line-height:1;padding:5cqh 4cqw 7cqh;white-space:nowrap;transform:rotate(-4deg)">DEFERIDO</div></div>', ppm=900)
    with s.em(no="vias_e"):
        for i, (cor, g) in enumerate(((VIAS5[2], -17), (VIAS5[1], 0), (VIAS5[0], 17))):
            with s.em(0, 0, -0.005 + 0.005 * i, 0, 0, g * GRAU):
                termo_erguido(s, Q.doc("TERMO DE POSSE", 9, AZUL5, carimbo="DEFERIDO", corc="#b3202c", semente=14, papel=cor), f"via_e{i}", 0.23, 0.32, cor)
    with s.em(no="pilha_e"):                                                # o que o Toninho traz para assinar: a origem é o meio da face de baixo
        K.torre_papeis(s, 0, 0, 0, 0.44, 2, "doc5")
    with s.em(no="empilhadeira_e"):                                         # a máquina e o garfo são duas peças: o garfo sobe, com a fatia ou com o Toninho
        n = len(s.p); P.empilhadeira(s, 0, 0, 0, garfo=0.5); s.p[n:] = [p for p in s.p[n:] if p["v"][:, 0].min() < 0.68 and not (p["v"][:, 0].min() > -0.12 and p["v"][:, 0].max() < 0.26 and abs(p["v"][:, 2]).max() < 0.17 and p["v"][:, 1].max() > 0.9)]
        a = np.linspace(0, TAU, 28, endpoint=False); f, v = np.array([0.0, 0.0, 1.0]), VOLANTE[2]; r = VOLANTE[0] + VOLANTE[3] * (np.cos(a)[:, None] * f + np.sin(a)[:, None] * v); s.tubo("couro#1b1d22~.45", r, 0.0135, 9, fecha=True); m = VOLANTE[0] - 0.045 * VOLANTE[1]; s.esfera("liso#e8a81c~.35", tuple(m), 0.036, 14)      # volante alto: quem dirige tem perna comprida
        for g in (0.5, 0.5 + TAU / 3, 0.5 + 2 * TAU / 3):
            s.tubo("liso#3a3d45~.4*.4", [m, VOLANTE[0] + (VOLANTE[3] - 0.004) * (math.cos(g) * f + math.sin(g) * v)], 0.0085, 7)
        s.tubo("liso#23262d~.5", [(0.40, 0.62, 0), tuple(m)], 0.026, 9)
        with s.em(-0.10, 0.40, 0.4615):
            s.arte("placa_empilha", 0.70, 0.16, Q.placa("RETENÇÃO", "#23262d", "dez por cento na fonte"), ppm=700)
        with s.em(-0.10, 0.40, -0.4615, PI):
            s.arte("placa_empilha", 0.70, 0.16)
    with s.em(no="garfo_e"):                                                # a origem é a mesma da máquina, na altura do garfo
        for q in (-1, 1):
            s.caixa("liso#8d939b~.35*.8", (1.12, 0, q * 0.20), (0.92, 0.035, 0.10), 0.008); s.caixa("liso#8d939b~.35*.8", (0.71, 0, q * 0.20), (0.035, 0.46, 0.10), 0.006)
        s.caixa("liso#3a3d45~.4*.4", (0.70, 0.22, 0), (0.03, 0.10, 0.62), 0.006); P.palete(s, 1.20, 0, 0, 0.92, 0.86, 0.035)
    with s.em(no="fatia_e"):                                                # os 10% das três vias: a origem é o meio da face de baixo
        fatia_vias(s)
    with s.em(no="paletinho"):                                              # palete de bolso, com a fatia: a origem é o meio da face de baixo
        P.palete(s, 0, 0, 0, 0.30, 0.24, 0.0); fatia_vias(s, 0.112, 0.52, 0.36, 0.062)
    with s.em(no="globo"):
        globo(s)
    # fase 6: caneta de 1,25 m, a pasta com a fila dentro, o cofre da Fazenda e a cortina
    with s.em(no="caneta_f"):
        caneta(s, 1.25, 0.0340, "liso#152a5e~.14", aneis=((0.42, K.OURO), (0.50, "liso#f4f3ee~.3"), (0.58, K.OURO)))
    with s.em(no="pasta_f"):                                                # a origem é o meio da pasta; a fila sai pela borda de baixo
        for q in (-1, 1):
            s.caixa("couro#23488c~.38", (0, -0.17, q * 0.026), (0.46, 0.34, 0.009), 0.004, mapa=False)
        s.caixa("liso#f3ead2~.9", (0, -0.160, 0), (0.440, 0.325, 0.040), 0.003, mapa=False); s.caixa("couro#1a3870~.38", (0, 0.163, 0), (0.46, 0.012, 0.060), 0.005, mapa=False)
        for x in (-1, 1):
            for y in (-1, 1):
                s.prisma(K.OURO, [(x * 0.2315, y * 0.1715), (x * 0.170, y * 0.1715), (x * 0.2315, y * 0.110)], 0.005, 0.030, 0.0015, mapa=False, plano="xy")
        with s.em(0, 0.045, 0.0306):
            s.torno(K.OURO, (0, 0, 0), [(0, 0), (0.078, 0), (0.078, 0.004), (0.070, 0.008), (0.064, 0.004), (0, 0.004)], 36, eixo="z"); s.torno("liso#1f3f7a~.3", (0, 0, 0.0042), [(0, 0), (0.063, 0), (0.063, 0.001), (0, 0.001)], 32, eixo="z")
            for w, h in ((0.082, 0.027), (0.027, 0.082)):
                s.caixa(K.OURO, (0, -h / 2, 0.0072), (w, h, 0.004 if w > h else 0.0041), 0.0015, mapa=False)
        with s.em(0, -0.090, 0.0312):
            s.arte("pasta6", 0.33, 0.085, '<div class="f c col" style="background:#23488c;color:#ffe2a0;gap:5cqh"><div class="pb" style="font-size:50cqh;line-height:1;white-space:nowrap">SAÚDE</div><div class="b" style="font-size:24cqh;line-height:1;white-space:nowrap">pasta nº 6 · contém fila</div></div>', ppm=1300)
    with s.em(no="senhas_f"):                                               # oito senhas de fila, lado a lado de 20 em 20 cm: a tira repete a sequência
        for i in range(8):
            with s.em(0.2 * i, 0, 0):
                s.arte(f"senha{i}", 0.085, 0.070, f'<div class="f c col" style="background:#fffdf4;color:#1f3f7a;border-top:2.4cqh dashed #b9ae94;gap:1cqh"><div class="b" style="font-size:19cqh;line-height:1;letter-spacing:.08em">SENHA</div><div class="pb" style="font-size:33cqh;line-height:1;color:#b3202c;white-space:nowrap">{48215 + i}</div><div class="b" style="font-size:12cqh;line-height:1;white-space:nowrap">aguarde a sua vez</div></div>', ppm=1500)
    with s.em(no="cofre_f"):                                                # o cofre da Fazenda, de colo: a origem é o meio dele
        vd = "liso#2f5a4a~.32*.35"; s.caixa(vd, (0, -0.130, 0), (0.280, 0.270, 0.235), 0.018, mapa=False); s.caixa("liso#3a6a58~.30*.35", (0, -0.108, 0.114), (0.232, 0.226, 0.014), 0.008, mapa=False)
        for x in (-1, 1):
            for z in (-1, 1):
                s.cil(K.GRAFITE, (x * 0.105, -0.142, z * 0.080), 0.018, 0.014, seg=12)
        for y in (-0.062, 0.062):
            s.cil(K.OURO, (-0.122, y - 0.018, 0.122), 0.009, 0.036, seg=10)
        s.torno(K.OURO, (0.040, 0.030, 0.128), [(0, 0), (0.036, 0), (0.036, 0.006), (0.024, 0.014), (0.012, 0.018), (0, 0.018)], 26, eixo="z"); a = np.linspace(0, TAU, 24, endpoint=False); s.tubo(K.OURO, np.stack([-0.048 + 0.034 * np.cos(a), -0.010 + 0.034 * np.sin(a), 0 * a + 0.142], 1), 0.0048, 7, fecha=True)
        for k in range(3):
            b = k * TAU / 3 + 0.3; s.tubo(K.OURO, [(-0.048, -0.010, 0.142), (-0.048 + 0.034 * math.cos(b), -0.010 + 0.034 * math.sin(b), 0.142)], 0.0036, 6)
        with s.em(0, -0.080, 0.1216):
            s.arte("cofre6", 0.180, 0.036, '<div class="f c" style="background:#e8c46a;color:#1c2f28"><div class="pb" style="font-size:66cqh;line-height:1;white-space:nowrap;letter-spacing:.06em">FAZENDA</div></div>', ppm=1500)
    with s.em(no="fatia_f"):                                                # a fatia na bandeja de prata: a origem é o meio da face de baixo
        s.torno("escovado#e3e7ea~.14*1", (0, 0, 0), [(0, 0), (0.120, 0), (0.168, 0.010), (0.190, 0.024), (0.183, 0.026), (0.120, 0.008), (0, 0.008)], 40)
        for q in (-1, 1):
            a = np.linspace(0, PI, 10); s.tubo("escovado#e3e7ea~.14*1", np.stack([q * (0.183 + 0.034 * np.sin(a)), np.full(10, 0.024), 0.045 * np.cos(a)], 1), 0.0055, 7)
        with s.em(0.0, 0.008, 0, -0.50):
            fatia(s, r=0.20, **BOLO6)
    with s.em(no="cortina_f"):                                              # a cortina que cai: a origem é o meio do varão
        s.tubo(K.OURO, [(-0.74, 0, 0), (0.74, 0, 0)], 0.020, 10)
        for q in (-1, 1):
            s.esfera(K.OURO, (q * 0.76, 0, 0), 0.042, 14)
        for i in range(10):
            a = np.linspace(0, TAU, 14, endpoint=False); s.tubo(K.OURO, np.stack([np.full(14, -0.585 + i * 0.13), 0.030 * np.cos(a) - 0.006, 0.030 * np.sin(a)], 1), 0.0045, 6, fecha=True)
        u = np.linspace(0, 1, 43)                                           # duas folhas; no meio, uma fresta por onde sai a bandeja
        for q in (-1, 1):
            def folha(y0, y1, n, folga=0.0):
                L = []
                for y in np.linspace(y0, y1, n):
                    a = 0.225 * math.exp(-((y + 1.33) / 0.15) ** 2); L.append(np.stack([q * (0.004 + 0.640 * u + a * (1 - u) ** 1.6), np.full(43, y), (0.050 + folga) * np.sin(u * 5 * TAU + 0.5 * q + 0.6 * math.sin(2.2 * y) * np.sin(7 * u)) * (0.60 + 0.16 * -y) + 0.5 * a * (1 - u) ** 2], 1))
                return L[::q]
            s.grade("tecido#d2a43c", folha(-2.38, -0.035, 34), dupla=True, ang=80); s.grade("tecido#23488c", folha(-2.47, -2.37, 3, 0.005), dupla=True, ang=80)
    with s.em(no="capa_f"):                                                 # a cortina, promovida a capa: a origem é a nuca
        L = []; u = np.linspace(-1, 1, 57)
        for k in np.linspace(0, 1, 11):
            r, g = 0.225 + 0.170 * k ** 0.8, math.radians(98 - 26 * k); p = 0.020 * np.sin(u * 10 * PI) * (0.25 + 0.75 * k); L.append(np.stack([(r + p) * np.sin(u * g), np.full(57, 0.035 * (k == 0) - 1.16 * k) - 0.055 * (1 - k) ** 6 * np.abs(u) ** 2, -(0.78 * r + p) * np.cos(u * g) + 0.020 - 0.05 * k], 1))
        s.grade("tecido#d2a43c", L, dupla=True, ang=80); s.grade("tecido#23488c", [L[-1], L[-1] + np.array([0, -0.075, 0])], dupla=True, ang=80); s.tubo(K.OURO, [L[0][0] + (0.02, 0.0, 0.0), (-0.10, -0.075, 0.150), (0.0, -0.105, 0.168), (0.10, -0.075, 0.150), L[0][-1] - (0.02, 0.0, 0.0)], 0.0085, 8)
    # fase 7: caneta de 1,75 m, placa da promessa, letreiro, painel de vidro, arquivo de perguntas; na praça, bolo, fatia, urna e pau de selfie
    with s.em(no="caneta_g"):
        caneta(s, 1.75, 0.0400, "liso#12813f~.16", aneis=((0.42, f"liso{OURO7}~.3"), (0.50, f"liso{AZUL7}~.3"), (0.58, f"liso{OURO7}~.3")))
    with s.em(no="flamula_g"):                                              # o desenho da bandeira que vai na caneta
        s.arte("flamula7", 0.70, 0.46, f'<div style="width:100%;height:100%;position:relative;overflow:hidden;background:{AZUL7};color:#fff"><div style="position:absolute;left:-10%;top:66%;width:120%;height:50%;background:{OURO7};transform:rotate(-5deg)"></div><div class="pd" style="position:absolute;left:0;right:0;top:2cqh;text-align:center;font-size:62cqh;line-height:1">10</div><div class="pb" style="position:absolute;left:0;right:0;bottom:6cqh;text-align:center;font-size:17cqh;line-height:1;color:#15307f;white-space:nowrap">COM FONTE</div></div>', ppm=700)
    with s.em(no="placa_g"):                                                # a promessa sem fonte: a origem é onde a mão segura o cabo
        s.cil("tabua#c79a5e", (0, -0.17, 0), 0.0135, 0.50, seg=12)
        with s.em(0, 0.475, 0):
            s.caixa("papelao", (0, -0.215, 0.015), (0.70, 0.43, 0.010), 0.003, mapa=False)
            with s.em(0, 0, 0.0262):
                s.arte("promessa7", 0.68, 0.41, '<div class="f c col mao" style="background:#fffdf4;color:#1d4fb0"><div style="font-size:33cqh;line-height:1.06;text-align:center;white-space:nowrap">PRAIA EM<br>BRASÍLIA</div><div style="font-size:18cqh;line-height:1;color:#b3261e;margin-top:1cqh;white-space:nowrap">fonte: confia</div></div>', ppm=900)
            with s.em(0, 0, 0.0088, PI):
                s.arte("promessa7v", 0.68, 0.41, '<div class="f c col mao" style="background:#d2b283;color:#5a3a1a"><div style="font-size:30cqh;line-height:1;text-align:center;white-space:nowrap">PROMESSA</div><div style="font-size:24cqh;line-height:1;white-space:nowrap">8 de 12</div></div>', ppm=700)
    for no, fundo, tinta, b in (("noar_aceso", "#c4000e", "#ffffff", 0.13), ("noar_apagado", "#3a1518", "#8a6a6a", 0.0)):      # pendurado no teto: a origem é o meio da caixa
        with s.em(no=no):
            s.caixa(K.PRETO, (0, -0.150, -0.045), (0.72, 0.300, 0.085), 0.012, mapa=False)
            for x in (-0.26, 0.26):
                s.cil(K.PRETO, (x, 0.145, 0), 0.007, 0.70, seg=6)
            with s.em(0, 0, 0.0412):
                s.arte(no, 0.68, 0.26, f'<div class="f c" style="background:{fundo};color:{tinta}"><div class="pb" style="font-size:62cqh;line-height:1;letter-spacing:.02em;white-space:nowrap">NO AR</div></div>', brilho=b, ppm=700)
    with s.em(no="painel_g"):                                               # a moldura do vidro: a origem é o meio do vidro, a 1,50 m do chão
        for x in (-1.24, 1.24):
            s.cil(K.CROMO, (x, -1.49, 0), 0.017, 2.28, seg=14); s.caixa(K.CROMO, (x, -1.50, 0), (0.05, 0.022, 0.52), 0.006, mapa=False); s.esfera(K.CROMO, (x, 0.80, 0), 0.026, 12)
        for y in (-0.70, 0.775):
            s.tubo(K.CROMO, [(-1.24, y, 0), (1.24, y, 0)], 0.010, 10)
        with s.em(0, 0.585, 0.004):
            s.caixa(f"liso{AZUL7}~.4", (0, -0.175, -0.010), (2.42, 0.350, 0.008), 0.002, mapa=False); s.arte("compromisso7", 2.42, 0.350, '<div class="f c col" style="background:#1a46d4;color:#fff"><div class="pb" style="font-size:36cqh;line-height:1;white-space:nowrap">COMPROMISSO TRANSPARENTE</div><div class="b" style="font-size:23cqh;line-height:1;color:#ffe08a;margin-top:7cqh;white-space:nowrap">toda promessa com fonte, prazo e conta aberta</div></div>', ppm=620)
        s.caixa("liso#f7f7f4~.4", (0.42, -0.480, 0.002), (1.14, 0.006, 0.002), 0.0005, mapa=False)
        with s.em(-0.265, -0.395, 0.004, 0, 0, 0.05):
            s.arte("assine7", 0.17, 0.125, '<div class="f c col mao" style="background:#ffe45c;color:#b3261e"><div style="font-size:36cqh;line-height:.95;text-align:center">assine<br>aqui ›</div></div>', ppm=1100)
    with s.em(no="vidro_g"):                                                # só o brilho do vidro: o material dele é trocado na filmagem
        s.arte("vidro7", 2.44, 1.46, '<div style="width:100%;height:100%;background:linear-gradient(112deg,#000 0 9%,#6a6a6a 9% 15%,#000 15% 18%,#4c4c4c 18% 20%,#000 20% 71%,#5c5c5c 71% 80%,#000 80% 83%,#444 83% 84.5%,#000 84.5%)"></div>', ppm=220)
    with s.em(no="arquivo_g"):                                              # o arquivo de perguntas do telejornal: a origem é no chão
        m = "liso#34466f~.34*.25"; W, H, L = 0.56, 1.13, 0.50
        for q in (-1, 1):
            s.caixa(m, (q * (W / 2 - 0.009), 0.085, 0), (0.018, H, L), 0.004, mapa=False)
            for z in (-0.19, 0.19):
                s.esfera(K.PRETO, (q * 0.22, 0.036, z), 0.036, 12); s.cil(K.CROMO, (q * 0.22, 0.060, z), 0.012, 0.030, seg=8)
        s.caixa(m, (0, 0.085 + H - 0.018, 0), (W, 0.018, L), 0.004, mapa=False); s.caixa(m, (0, 0.085, 0), (W, 0.018, L), 0.004, mapa=False); s.caixa(m, (0, 0.085, -L / 2 + 0.009), (W, H, 0.018), 0.004, mapa=False); s.caixa("liso#11151f~.8", (0, 0.100, -0.10), (W - 0.04, H - 0.03, 0.26), 0.002, mapa=False)
        with s.em(0, 0.085 + H, 0.0):                                       # plaquinha de mesa em cima
            s.caixa(K.OURO, (0, 0, 0.10), (0.44, 0.012, 0.07), 0.003, mapa=False)
            with s.em(0, 0.072, 0.115, 0, -0.10):
                s.caixa(K.OURO, (0, -0.062, -0.010), (0.44, 0.124, 0.010), 0.003, mapa=False); s.arte("perguntas7", 0.425, 0.112, '<div class="f c" style="background:#c8323c;color:#fff"><div class="pb" style="font-size:54cqh;line-height:1;white-space:nowrap">PERGUNTAS</div></div>', ppm=1000)
    g = np.random.default_rng(12)
    for no, t in (("gaveta_como", "COMO?"), ("gaveta_quanto", "QUANTO CUSTA?"), ("gaveta_quem", "QUEM PAGA?")):       # a origem é o meio da frente; as fichas ficam atrás dela
        with s.em(no=no):
            s.caixa("liso#4a5f94~.30*.25", (0, -0.176, -0.020), (0.516, 0.352, 0.020), 0.006, mapa=False); s.caixa(K.CROMO, (0, -0.135, 0.022), (0.20, 0.018, 0.012), 0.005, mapa=False)
            for x in (-0.085, 0.085):
                s.caixa(K.CROMO, (x, -0.133, 0.010), (0.012, 0.014, 0.022), 0.003, mapa=False)
            with s.em(0, 0.030, 0.0012):
                s.caixa(K.CROMO, (0, -0.090, -0.001), (0.450, 0.180, 0.006), 0.004, mapa=False)
                with s.em(0, 0, 0.0056):
                    s.arte(no, 0.430, 0.160, f'<div class="f c" style="background:#fbf6e6;color:#a3202c"><div class="pb" style="font-size:min(74cqh,{128 / max(len(t), 5.8):.1f}cqw);line-height:1;white-space:nowrap">{t}</div></div>', ppm=900)
            for q in (-1, 1):
                s.caixa("liso#4a5f94~.30*.25", (q * 0.246, -0.165, -0.235), (0.010, 0.20, 0.43), 0.002, mapa=False)
            s.caixa("liso#4a5f94~.30*.25", (0, -0.168, -0.235), (0.50, 0.010, 0.43), 0.002, mapa=False)
            for i in range(19):                                             # fichas em pé, com orelhas coloridas
                z = -0.040 - 0.0205 * i; al = 0.235 + float(g.uniform(-.012, .016)); s.caixa(("liso#fbf6e6~.9", "liso#f3ead2~.9", "liso#fffdf4~.9")[i % 3], (0, -0.156, z), (0.455, al, 0.0035), 0.001, mapa=False)
                s.caixa(f"liso{('#c8323c', '#2a5be0', '#e8b84a', '#3f8f5a', '#e2701c')[i % 5]}~.6", (-0.165 + 0.082 * (i % 5), -0.158 + al, z), (0.070, 0.030, 0.0035), 0.001, mapa=False)
    with s.em(no="bolo_g"):
        bolo_carreira(s)
    with s.em(no="fatia_g"):
        fatia_carreira(s)
    with s.em(no="urna_g"):
        urna_do_bolo(s)
    with s.em(no="alcas_g"):                                                # suspensórios da urna, na mesma origem
        for x in (-0.155, 0.155):
            s.tubo("tecido#e8b84a", [(x * 1.35, 0.375, 0.245), (x * 1.12, 0.600, 0.205), (x, 0.725, 0.050), (x * 1.05, 0.640, -0.150), (x * 1.35, 0.375, -0.245)], 0.0135, 8)
    with s.em(no="tampa_g"):                                                # a tampa: a origem é a dobradiça, na borda de trás
        s.caixa(f"liso{AZUL7}~.5", (0, 0, 0.275), (0.79, 0.022, 0.575), 0.005, mapa=False); s.caixa(f"liso{OURO7}~.4", (0, -0.030, 0.565), (0.79, 0.052, 0.012), 0.004, mapa=False); s.caixa("liso#0b0f1e~.9", (0, 0.0215, 0.275), (0.40, 0.0015, 0.055), 0.0004, mapa=False)
        for q in (-1, 1):
            s.caixa(f"liso{OURO7}~.4", (0, 0.022, 0.275 + q * 0.036), (0.44, 0.006, 0.012), 0.002, mapa=False)
    with s.em(no="pau_g"):                                                  # pau de selfie: a origem é o punho; o corpo sobe por y
        s.cil(K.PRETO, (0, -0.10, 0), 0.0165, 0.20, 0.0150, 12); s.cil(K.CROMO, (0, 0.10, 0), 0.0080, 0.55, seg=10); s.cil(K.CROMO, (0, 0.62, 0), 0.0055, 0.85, seg=8); s.cil(f"liso{AZUL7}~.3", (0, 0.095, 0), 0.0175, 0.022, seg=12)
    with s.em(no="moeda"):                                                  # a verba
        s.torno("escovado#e8b84a~.25*1", (0, 0, 0), [(0, 0), (0.0165, 0), (0.0175, 0.001), (0.0175, 0.003), (0.0165, 0.004), (0.0140, 0.0033), (0, 0.0033)], 26)
    with s.em(no="cadernao"):                                               # o caderno da Célia, volume dois: a origem é o meio do livro, com a capa para +z
        s.caixa("couro#7a4a2a~.45", (0, -0.17, 0.062), (0.25, 0.34, 0.010), 0.005); s.caixa("couro#7a4a2a~.45", (0, -0.17, -0.062), (0.25, 0.34, 0.010), 0.005); s.caixa("couro#6a3d20~.45", (-0.124, -0.17, 0), (0.012, 0.34, 0.134), 0.005); s.caixa("liso#f3ead2~.9", (0.004, -0.162, 0), (0.232, 0.324, 0.114), 0.004)
        for k in range(16):
            s.caixa("liso#cdbf9c~.9", (0.1205, -0.160, -0.050 + k * 0.0066), (0.0016, 0.320, 0.0012), 0.0003)
        for k, c in enumerate(("#c8323c", "#2a5be0", "#e8b84a", "#3f8f5a", "#e2701c", "#c8323c", "#6a4fa8")):       # marcadores: cada um é uma pergunta
            s.caixa(f"liso{c}~.6", (0.130, 0.110 - k * 0.042, -0.040 + 0.013 * (k * 3 % 7)), (0.034, 0.022, 0.0016), 0.0004)
        with s.em(0.004, 0.066, 0.0676):
            s.arte("cadernao", 0.19, 0.155, Q.texto_simples("TUDO<br>ANOTADO", "#fbf6e6", "#5a2f14", tam="16cqw"), ppm=900)
        with s.em(0.004, -0.115, 0.0676):
            s.arte("cadernao2", 0.12, 0.05, Q.texto_simples("volume 2", "#fbf6e6", "#a3202c"), ppm=900)


C.CENARIOS.update({"posse2": ("prefeitura", posse2), "festa2": ("festa2", festa2), "posse3": ("consorcio", posse3), "festa3": ("transporte", festa3), "posse4": ("gabinete_estadual", posse4), "festa4": ("canteiro", festa4), "posse5": ("diretoria", posse5), "festa5": ("almoxarifado_nacional", festa5), "posse6": ("gabinete_ministro", posse6), "festa6": ("casa_governo", festa6), "posse7": ("comite_campanha", posse7), "festa7": ("praca_comicio", festa7), "objetos_cargos": ("objetos_cargos", objetos_cargos)})

if __name__ == "__main__":
    for n in sys.argv[1:]:
        C.fazer_cenario(n)
