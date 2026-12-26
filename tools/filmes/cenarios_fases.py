"""Cenários dos vídeos de cada fase: a posse, no começo, e a festa, no fim.

    MEUS10_MODELOS=<modelos> MEUS10_FILMES=<pasta de trabalho> python tools/filmes/cenarios_fases.py posse1 festa1 objetos_fases

Duas piadas atravessam as sete fases: na posse, a caneta cresce junto com o cargo; na festa, falta no bolo uma fatia de exatos 10%.
"""
from __future__ import annotations

import math
import sys

import numpy as np

import cenarios as C  # noqa: E402
import artes as Q  # noqa: E402
import kit as K  # noqa: E402
import n1  # noqa: E402
import pecas as P  # noqa: E402
import plantas as V  # noqa: E402

PI = math.pi; TAU = 2 * PI; GRAU = PI / 180
FESTA = ("#e8b84a", "#2a5be0", "#3f8f5a", "#c8323c", "#f4f3ee")


# ───────────────────────── peças de posse e de festa ─────────────────────────
def mesa_toalha(s, w=1.6, d=0.62, h=0.80, pano="tecido#f4f1e8", faixa="tecido#2f9a5f", chave=None, html=None):
    """Mesa coberta até o chão, com um caminho colorido por cima e, na frente, o motivo da festa."""
    s.caixa(pano, (0, 0.015, 0), (w, h - 0.02, d), 0.03, mapa=False); s.almofada(pano, (0, h - 0.006, 0), (w + 0.03, 0.03, d + 0.03), (0.12, 0.6), 22, 6); g = np.random.default_rng(3)
    for lado, L, q in ((0, w, d / 2), (PI, w, d / 2), (PI / 2, d, w / 2), (-PI / 2, d, w / 2)):            # as dobras da toalha
        with s.em(ry=lado):
            for i in range(int(L / 0.105)):
                x = -L / 2 + (i + 0.5) * L / int(L / 0.105); s.torno(pano, (x + g.uniform(-.01, .01), 0.012, q - 0.006), [(0.030, 0), (0.022, h * 0.5), (0.010, h * 0.93), (0, h * 0.95)], 10)
    if faixa:
        s.caixa(faixa, (0, h + 0.0215, 0), (w * 0.42, 0.004, d + 0.05), 0.002, mapa=False); s.caixa(faixa, (0, h * 0.55, d / 2 + 0.030), (w * 0.42, h * 0.45, 0.008), 0.003, mapa=False)
    if chave:
        with s.em(0, h * 0.74, d / 2 + 0.036):
            s.arte(chave, w * 0.40, h * 0.34, html, ppm=420)
    return h + 0.0255


def bolo(s, x, y, z, texto, massa="#5a2f1c", cobre="#fdf6ea", cor="#2f9a5f", andares=((0.29, 0.135), (0.205, 0.120), (0.125, 0.105)), falta=60):
    """Bolo de três andares em que falta uma fatia de 36 graus: exatos 10% da roda. `falta`: para onde o corte está virado (graus; 90 = frente)."""
    a0, a1 = (falta + 18) * GRAU, (falta - 18 + 360) * GRAU
    with s.em(x, y, z):
        s.torno("liso#e9e4d6~.3", (0, 0, 0), [(0, 0), (0.12, 0), (0.10, 0.02), (0.36, 0.05), (0.365, 0.062), (0, 0.062)], 40); y0 = 0.062
        for n, (r, h) in enumerate(andares):
            c0, c1 = (a0, a1) if n == 0 else (a0, a1)
            for k in range(3):                                                   # massa, creme, massa: aparecem no corte
                p, q = (0, 0.40, 0.56)[k], (0.40, 0.56, 1.0)[k]; P.arco(s, f"liso{massa}~.95" if k != 1 else "liso#fff0cf~.7", 0, 0, 0.0015, r - 0.013, c0, c1, y0 + h * p, y0 + h * q, 40)
            P.arco(s, f"liso{cobre}~.42", 0, 0, r - 0.013, r, c0, c1, y0, y0 + h, 48); P.arco(s, f"liso{cobre}~.42", 0, 0, 0.0015, r + 0.004, c0, c1, y0 + h, y0 + h + 0.014, 48); m = int(TAU * r * 0.9 / 0.036)
            for i in range(m + 1):                                               # bolinhas de glacê nas bordas
                a = a0 + 0.05 + (a1 - a0 - 0.10) * i / m; s.esfera(f"liso{cor if i % 2 else cobre}~.4", (r * math.cos(a) * 0.985, y0 + h + 0.014, r * math.sin(a) * 0.985), 0.0155, 9); s.esfera(f"liso{cor}~.4", ((r + 0.004) * math.cos(a), y0 + 0.010, (r + 0.004) * math.sin(a)), 0.0135, 8)
            y0 += h + 0.014
        s.cil("liso#f4f1ea~.5", (0, y0 - 0.02, 0), 0.0035, 0.10, seg=8)            # plaquinha de cima
        with s.em(0, y0 + 0.115, 0.004):
            s.caixa("liso#f4f1ea~.5", (0, -0.052, -0.004), (0.172, 0.104, 0.004), 0.002); s.arte("topo_bolo", 0.166, 0.098, Q.placa(texto, cor, "com recheio e recibo"), ppm=1300)


def quitutes(s, w, y, z):
    """Brigadeiros, coxinhas e copos enfileirados."""
    g = np.random.default_rng(6)
    for x0, tipo in ((-w * 0.36, "brigadeiro"), (w * 0.33, "coxinha")):
        s.torno("escovado#d8dce0~.25*1", (x0, y, z), [(0, 0), (0.17, 0), (0.19, 0.012), (0.185, 0.014), (0, 0.006)], 32)
        for i in range(19):
            a, r = i * 2.4, 0.155 * math.sqrt((i + 0.3) / 19); px, pz = x0 + r * math.cos(a), z + r * math.sin(a)
            if tipo == "brigadeiro":
                s.torno("liso#e8b84a~.5", (px, y + 0.008, pz), [(0.012, 0), (0.021, 0.012), (0.019, 0.012), (0, 0.004)], 10); s.esfera("concreto#4a2415~.8", (px, y + 0.030, pz), 0.0185, 10)
            else:
                s.torno("liso#d98a2e~.7", (px, y + 0.008, pz), [(0, 0), (0.019, 0.003), (0.0245, 0.016), (0.019, 0.033), (0.007, 0.050), (0, 0.055)], 12)


def predios(s, z0, z1, semente=5, x0=-24.0, x1=24.0, vira=1):
    """A cidade ao longe, com janelas acesas. `vira`: 1 quando a fachada olha para +z."""
    g = np.random.default_rng(semente); x = x0
    while x < x1:
        w, h, z = g.uniform(2.6, 4.6), g.uniform(5, 13), g.uniform(z0, z1); s.caixa(("concreto#3a4152", "concreto#4a4450", "concreto#343c4a")[g.integers(3)], (x + w / 2, 0, z), (w - 0.2, h, 3), 0.01, mapa=False); f = z + vira * 1.51
        for i in range(int((w - 0.6) / 0.62)):
            for j in range(int((h - 1.0) / 0.95)):
                if g.random() < 0.5:
                    a, b = x + 0.42 + i * 0.62, 1.0 + j * 0.95; c = ("ffcf86", "ffe2b0", "ffbf6a", "cfe2ff")[g.integers(4)]; q = [(a, b, f), (a + .36, b, f), (a + .36, b + .56, f), (a, b + .56, f)]; s.quad(f"liso#{c}!{g.uniform(.10, .34):.2f}", *(q if vira > 0 else q[::-1]))
        x += w


def varal_de_luz(s, a, b, n, queda=0.45, no="luzinhas"):
    with s.em(no=no):
        a, b = np.array(a, float), np.array(b, float); u = np.linspace(0, 1, n); p = a + (b - a) * u[:, None]; p[:, 1] -= queda * 4 * u * (1 - u); s.tubo("liso#1d1f26~.7", p, 0.006, 4, tampa=False)
        for q in p[1:-1]:
            s.esfera("liso#ffd89a!.95", (q[0], q[1] - 0.045, q[2]), 0.034, 8)


# ───────────────────────── fase 1: UPA ─────────────────────────
def posse1(s):
    """A recepção da UPA enfeitada: mesa com o termo, faixa e balões. A senha chamada é a de quem toma posse."""
    n1.recepcao(s); C.teto(s, "parede#f7f3ea")
    with s.parede("N", -3.28, 2.03, 0.0665):
        s.arte("tv_posse", 2.2, 1.1, '<div class="f c col" style="background:linear-gradient(160deg,#0f3f8f,#0a1f52);color:#fff"><div class="b" style="font-size:9cqh;letter-spacing:.2em;opacity:.85">SENHA CHAMADA</div><div class="pb" style="font-size:44cqh;line-height:1;color:#ffd34a">0001</div><div class="pb" style="font-size:12cqh;line-height:1.1">POSSE · GUICHÊ ÚNICO</div></div>', brilho=0.16, ppm=260)
    with s.em(-0.25, 0, -0.62):
        y = mesa_toalha(s, 1.62, 0.62, 0.80, chave="mesa_posse", html=Q.placa("POSSE", "#1f7a45", "assina aqui, a fila é ali"))
        s.modelo("suculenta", -0.64, y - 0.003, -0.10, 0, 1.0); K.garrafa_agua(s, 0.66, y - 0.003, -0.14); K.copo(s, 0.54, y - 0.003, -0.10); K.carimbo(s, 0.40, y - 0.003, 0.06)
        s.info["termo"] = [-0.27, y + 0.002, -0.545]
        with s.em(-0.02, y + 0.002, 0.075, 0, -PI / 2), s.em(no="termo_mesa"):         # o termo, deitado, de frente para quem assina
            s.caixa("liso#fbfaf5~.8", (0, -0.17, -0.0015), (0.25, 0.34, 0.0015), 0.0004)
            with s.em(0, 0, 0.0008, 0, 0, PI):
                s.arte("termo", 0.25, 0.34, Q.doc("TERMO DE POSSE", 9, "#1f7a45", carimbo="UPA", corc=Q.VERDE, semente=8), ppm=1100)
    with s.em(-0.25, 2.30, -2.55):
        P.faixa_pano(s, "faixa_posse", 3.5, 0.60, Q.faixa("POSSE DA NOVA ADMINISTRAÇÃO", "#1f7a45", "#ffffff", "UPA Municipal · entrada franca, fila também"), 0.05)
        for q in (-1, 1):
            s.tubo("liso#e9e2d2~.7", [(q * 1.75, 0.28, 0), (q * 2.05, 0.75, 0)], 0.006, 5)
    with s.em(0, 0, -3.62), s.em(no="corredor"):                              # o que se vê pela porta: o corredor da enfermagem
        s.caixa("granilite", (0, -0.02, -1.4), (7.0, 0.02, 2.9), 0.002, mapa=False); s.caixa("parede#eef3ec", (0, 0, -2.75), (7.0, 2.8, 0.1), 0.004, mapa=False); s.caixa("azulejo#cfe9dc", (0, 0, -2.695), (7.0, 1.0, 0.012), 0.002, mapa=False); s.caixa("liso#17a493~.4", (0, 1.0, -2.69), (7.0, 0.06, 0.02), 0.004); s.caixa("liso#ffffff!.9", (0, 2.76, -1.4), (2.4, 0.03, 0.5), 0.004)
        for x in (-0.47, 0.47):
            s.caixa("liso#2f6fb0~.45", (x, 0, -2.68), (0.92, 2.1, 0.05), 0.006); s.caixa("liso#cfe3f2!.12", (x - 0.12 * (1 if x > 0 else -1), 1.30, -2.652), (0.24, 0.44, 0.01), 0.004); s.caixa(K.CROMO, (x - 0.36 * (1 if x > 0 else -1), 0.86, -2.645), (0.025, 0.34, 0.03), 0.006)
        with s.em(0, 2.32, -2.68):
            s.arte("corr_placa", 1.5, 0.24, Q.placa("Enfermagem", "#17a493", "acesso da equipe"), ppm=260)
    for a, b, n in (((-4.7, 2.72, -1.6), (4.7, 2.72, -1.6), 26), ((-4.7, 2.72, -3.1), (4.7, 2.72, -3.1), 26)):
        P.bandeirolas(s, a, b, n, 0.20, t=0.19)
    for x, z, h, sm in ((-2.35, -1.75, 1.95, 2), (1.75, -2.35, 2.05, 4), (-2.65, -2.55, 2.15, 7)):
        P.baloes(s, x, z, h, 9, semente=sm)


def festa1(s):
    """O pátio da UPA ao anoitecer: ambulância enfeitada, mesa do bolo, pipoca, caixa de som e varais de luz."""
    s.info["externo"] = 1; par = "parede#f1ece0"; verde = "liso#2f9a5f~.4"; Z = -3.6
    s.caixa("asfalto#7b7f88", (0, -0.05, 1.5), (30, 0.05, 12.6), 0.002, mapa=False); s.caixa("calcada#ded8ca", (0, 0, Z + 0.62), (16, 0.10, 1.24), 0.012, mapa=False); s.caixa("grama", (0, -0.06, -12), (60, 0.05, 15), 0.002, mapa=False)
    # frente do prédio: barra de azulejo, janelas acesas, porta de vidro, marquise e letreiro
    for x0, x1, y0, y1 in ((-8, -1.15, 0, 3.7), (1.15, 8, 0, 3.7), (-1.15, 1.15, 2.42, 3.7)):
        s.caixa(par, ((x0 + x1) / 2, y0, Z - 0.15), (x1 - x0, y1 - y0, 0.3), 0.004, mapa=False)
    for x0, x1 in ((-8, -1.15), (1.15, 8)):
        s.caixa("azulejo#cfe9dc", ((x0 + x1) / 2, 0.10, Z + 0.006), (x1 - x0, 0.92, 0.012), 0.003, mapa=False); s.caixa(verde, ((x0 + x1) / 2, 1.02, Z + 0.010), (x1 - x0, 0.05, 0.022), 0.004)
    s.caixa(verde, (0, 3.62, Z + 0.02), (16.2, 0.20, 0.34), 0.02); s.caixa("liso#fbfbf8~.5", (0, 2.44, Z + 0.55), (3.3, 0.14, 1.15), 0.02)
    for x in (-6.4, -4.6, -2.75, 2.75, 4.6, 6.4):
        w, h, y = 1.15, 1.02, 1.32; quem = "position:absolute;background:#d99a52;"
        with s.em(x, y + h / 2, Z + 0.012):                                     # luz de dentro, com alguém de plantão atrás da persiana
            s.arte(f"jan{'abc'[int(abs(x)) % 3]}", w, h, '<div class="f" style="background:linear-gradient(180deg,#ffe9bf,#ffce86);overflow:hidden">' + {4: f'<div style="{quem}left:30%;top:34%;width:15%;height:17%;border-radius:50%"></div><div style="{quem}left:22%;top:53%;width:31%;height:60%;border-radius:40% 40% 0 0"></div>', 6: f'<div style="{quem}left:64%;top:12%;width:2.4%;height:90%"></div><div style="{quem}left:59%;top:18%;width:12%;height:20%;border-radius:20%"></div>', 2: f'<div style="{quem}left:12%;top:58%;width:22%;height:50%;border-radius:50% 50% 8% 8%"></div>'}[int(abs(x))] + '</div>', brilho=0.15, ppm=120)
            with s.em(0, 0, 0.012):
                K.persiana(s, w, h, "liso#f3ead6~.6", 0.62, 0.052)
        for a, b, c, d in ((x - w / 2 - .03, y - .05, .06, h + .10), (x + w / 2 + .03, y - .05, .06, h + .10), (x, y - .05, w + .12, .06), (x, y + h, w + .12, .05), (x, y, .03, h)):
            s.caixa("liso#fbfbf8~.5", (a, b, Z + 0.03), (c, d, 0.05), 0.006)
    with s.em(no="porta_luz"):
        s.quad("liso#ffe4b4!.26", (-1.15, 0.10, Z - 0.05), (1.15, 0.10, Z - 0.05), (1.15, 2.42, Z - 0.05), (-1.15, 2.42, Z - 0.05))
    for x in (-1.13, 0, 1.13):
        s.caixa(verde, (x, 0.10, Z + 0.0), (0.055, 2.32, 0.07), 0.006)
    for q in (-1, 1):
        s.caixa(verde, (q * 0.565, 0.10, Z), (1.08, 0.20, 0.06), 0.006); s.caixa(K.CROMO, (q * 0.09, 0.92, Z + 0.05), (0.025, 0.5, 0.025), 0.008)
        with s.em(q * 0.565, 1.42, Z + 0.012):
            s.arte(f"porta{q}", 0.62, 0.30, Q.placa("Entrada" if q < 0 else "Saída", "#1f7a45" if q < 0 else "#c8323c", "com calma" if q < 0 else "volte melhor"), brilho=0.05, ppm=260)
    with s.em(0, 2.98, Z + 0.05):
        s.caixa("liso#2c2f36~.4", (0, -0.36, -0.03), (4.30, 0.72, 0.09), 0.02)
        with s.em(0, 0, 0.018):
            s.arte("letreiro_upa", 4.18, 0.62, '<div class="f c" style="background:linear-gradient(180deg,#ffffff,#eef3ee);gap:3cqw"><div class="f c" style="position:static;width:11cqw;height:78cqh;background:#c8323c;color:#fff;border-radius:2cqw"><div class="pb" style="font-size:80cqh;line-height:1">+</div></div><div class="pd" style="font-size:52cqh;color:#1f7a45;letter-spacing:.02em;white-space:nowrap">UPA MUNICIPAL</div><div class="pb" style="font-size:50cqh;color:#c8323c;white-space:nowrap">24H</div></div>', brilho=0.13, ppm=240)
    # ambulância estacionada, pipoca, som e balões
    P.furgao(s, -4.35, -0.85, -0.42); P.pipoca(s, 3.45, -1.35, -0.55); P.caixa_som(s, -2.35, 0.10, -2.75, 0.35); P.caixa_som(s, 2.45, 0.10, -2.85, -0.35)
    for x, z, h, sm in ((-1.55, -2.72, 2.0, 2), (1.55, -2.78, 2.05, 4), (4.55, -0.35, 2.1, 7)):
        P.baloes(s, x, z, h, 10, semente=sm, y=0.10 if z < -2.3 else 0)
    # mesa do bolo
    with s.em(1.72, 0, 0.62, -0.42):
        y = mesa_toalha(s, 1.70, 0.74, 0.80, chave="mesa_festa", html=Q.placa("Fim da fase 1", "#c8323c", "vaquinha com nota fiscal")) - 0.003; bolo(s, 0, y, 0.02, "Fase 1"); quitutes(s, 1.70, y, 0.06)
        for i in range(6):
            K.copo(s, -0.72 + 0.085 * (i % 3), y, -0.22 - 0.085 * (i // 3)); K.copo(s, 0.56 + 0.085 * (i % 3), y, -0.22 - 0.085 * (i // 3))
        for x, c in ((0.30, "#c8323c"), (0.42, "#2f7f3a")):
            s.torno(f"liso{c}~.12", (x, y, -0.27), [(0, 0), (0.038, 0), (0.040, 0.02), (0.040, 0.17), (0.016, 0.23), (0.014, 0.25), (0, 0.25)], 18)
        with s.em(-0.40, y, 0.27, 0.25, -0.28):
            s.caixa("liso#fbfaf5~.8", (0, 0, -0.003), (0.17, 0.23, 0.003), 0.0008)
            with s.em(0, 0.115, 0.0008):
                s.arte("nota_festa", 0.165, 0.225, Q.doc("NOTA FISCAL", 6, "#2a5be0", carimbo="PAGO", corc=Q.VERDE, tabela=True), ppm=1300)
    # varais de luz e de bandeirinhas, árvores e a cidade em volta
    for a, b, n in (((-6.2, 3.35, Z + 0.3), (-2.6, 3.5, 4.6), 22), ((6.2, 3.35, Z + 0.3), (2.6, 3.5, 4.6), 22), ((-6.0, 3.3, Z + 0.35), (2.6, 3.5, 4.6), 28), ((6.0, 3.3, Z + 0.35), (-2.6, 3.5, 4.6), 28)):
        varal_de_luz(s, a, b, n, 0.40)
    for a, b, n in (((-6.4, 3.85, -1.5), (6.4, 3.85, -1.5), 40), ((-6.4, 3.3, 0.6), (6.4, 3.3, 0.6), 40)):
        with s.em(no="bandeirolas"):
            P.bandeirolas(s, a, b, n, 0.32, FESTA, 0.20)
    for x, z, h in ((-7.4, -1.9, 4.6), (7.3, -2.2, 4.8), (-9.5, 2.5, 5.2), (9.6, 1.5, 5.0)):
        V.arvore(s, x, z, h, 1.5)
    for x in (-6.9, -5.6, 5.7, 6.9):
        V.arbusto(s, x, Z + 0.62, 0.30, 0.52, 0.10, flores=18)
    with s.em(no="cidade"):
        predios(s, -15, -10); predios(s, 17, 22, 8, vira=-1)


# ───────────────────────── o que passa de mão em mão ─────────────────────────
def objetos_fases(s):
    """Cada objeto é um nó com a origem no ponto em que é segurado. O nome não pode terminar em número (o número é o índice da peça)."""
    s.info["externo"] = 1
    with s.em(no="caneta_upa"):                                                # a caneta da UPA: esferográfica mordida, com a ponta em y = 0
        s.torno("liso#e8b84a~.3", (0, 0, 0), [(0, 0), (0.0012, 0.003), (0.0045, 0.018), (0.0048, 0.020)], 10); s.cil("liso#2350c8~.25", (0, 0.020, 0), 0.0055, 0.105, seg=10); s.cil("liso#17307a~.4", (0, 0.120, 0), 0.0062, 0.022, seg=10)
    with s.em(no="termo_mao"):                                              # o termo assinado, erguido: seguro pela borda de baixo
        s.caixa("liso#fbfaf5~.8", (0, -0.03, -0.0015), (0.25, 0.34, 0.0015), 0.0004)
        for r in (0, PI):
            with s.em(0, 0.14, 0.0008 if r == 0 else -0.0024, r):
                s.arte("termo_mao", 0.25, 0.34, Q.doc("TERMO DE POSSE", 9, "#1f7a45", carimbo="ASSINADO", corc=Q.VERDE, semente=8), ppm=1100)
    with s.em(no="fatia"):                                                  # os 10% que faltam no bolo, num pratinho
        s.torno("liso#f4f1ea~.35", (0, 0, 0), [(0, 0), (0.06, 0), (0.095, 0.012), (0.097, 0.014), (0.06, 0.004), (0, 0.004)], 28)
        with s.em(-0.10, 0.006, 0):
            r, a0, a1, y0 = 0.19, -18 * GRAU, 18 * GRAU, 0.0
            for p, q, m in ((0, .036, "liso#5a2f1c~.95"), (.036, .050, "liso#fff0cf~.7"), (.050, .090, "liso#5a2f1c~.95"), (.090, .102, "liso#fdf6ea~.42")):
                P.arco(s, m, 0, 0, 0.012, r, a0, a1, y0 + p, y0 + q, 8)
            P.arco(s, "liso#fdf6ea~.42", 0, 0, r, r + 0.010, a0, a1, 0, 0.102, 8); s.esfera("liso#2f9a5f~.4", (r - 0.02, 0.108, 0), 0.013, 9)
    for i, c in enumerate(("#c8323c", "#2a5be0", "#e8b84a")):
        with s.em(no="chapeu_" + "abc"[i]):                                         # chapeuzinho de festa, com a base em y = 0
            s.torno(f"liso{c}~.5", (0, 0, 0), [(0.078, 0), (0.080, 0.003), (0.004, 0.200), (0, 0.200)], 28); s.esfera("tecido#f4f3ee", (0, 0.205, 0), 0.022, 10)
            for k in range(3):
                h = 0.035 + 0.05 * k; s.torno("liso#f4f3ee~.5", (0, h, 0), [(0.078 * (1 - h / 0.205) + 0.0012, 0), (0.078 * (1 - (h + 0.014) / 0.205) + 0.0012, 0.014), (0.05 * (1 - h / 0.205), 0.007)], 28)


C.CENARIOS.update({"posse1": ("recepcao", posse1), "festa1": ("festa1", festa1), "objetos_fases": ("objetos_fases", objetos_fases)})

if __name__ == "__main__":
    for n in sys.argv[1:]:
        C.fazer_cenario(n)
