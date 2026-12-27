"""Equipamentos que só algumas salas têm: saúde, plenário, estúdio, obra, palco e garagem. Mesmas convenções de kit.py."""
from __future__ import annotations

import math

import numpy as np

import artes as Q
import kit as K
from kit import ACO, BRANCO, CINZA, CROMO, GELO, GRAFITE, PAPEL, PRETO, _bloco
from malha import TAU, curva

PI = math.pi
INOX = "escovado#c9ced3~.30"
LEITOSO = "liso#e7ebef~.32"
AMARELO, LARANJA_OBRA = "liso#f0b41e~.38", "liso#ee6a1c~.45"


def _ret(w, h, r=0.06, n=5, baixo=False):
    """Contorno de retângulo com cantos de cima (ou todos) redondos, apoiado em y=0."""
    a = np.linspace(0, PI / 2, n); c, d = np.cos(a) * r, np.sin(a) * r; p = [(w / 2 - r + x, h - r + y) for x, y in zip(c, d)] + [(-w / 2 + r - x, h - r + y) for x, y in zip(c[::-1], d[::-1])]
    return p + ([(-w / 2 + r - x, r - y) for x, y in zip(c, d)] + [(w / 2 - r + x, r - y) for x, y in zip(c[::-1], d[::-1])] if baixo else [(-w / 2, 0), (w / 2, 0)])


def rodizio(s, x, z, r=0.05, y=0):
    s.cil(PRETO, (x - 0.011, y + r, z), r, 0.022, seg=12, eixo="x"); s.caixa(CINZA, (x, y + r * 0.9, z), (0.034, r + 0.02, 0.028), 0.005)


# ───────────────────────── saúde ─────────────────────────
def cama(s, x=0, z=0, ry=0.0, lencol="tecido#e6eef2", cor="#5b8fd0", grades=True, manta=True, chapa="liso#dfe6ea~.35"):
    """Cama hospitalar: cabeceira em −z, colchão a 62 cm (a altura em que o jogo deita os pacientes)."""
    with s.em(x, 0, z, ry):
        s.caixa(LEITOSO, (0, 0.36, 0), (0.88, 0.075, 1.98), 0.018, mapa=False); s.caixa(CINZA, (0, 0.17, 0), (0.42, 0.05, 1.46), 0.01)
        for zz in (-0.66, 0.66):
            s.caixa(CINZA, (0, 0.20, zz * 0.75), (0.12, 0.17, 0.12), 0.012); s.caixa(CINZA, (0, 0.13, zz), (0.80, 0.045, 0.07), 0.012)
            for xx in (-0.37, 0.37):
                rodizio(s, xx, zz, 0.06)
        s.almofada(lencol, (0, 0.425, 0.0), (0.92, 0.195, 1.96), (0.12, 0.24), 28, 8); s.almofada("tecido#fbfcfd", (0, 0.60, -0.72), (0.64, 0.13, 0.38), (0.45, 0.62), 20, 8)
        if manta:
            s.almofada(f"tecido{cor}", (0, 0.42, 0.56), (0.945, 0.212, 0.80), (0.10, 0.20), 28, 8)
        for zz, h in ((-1.035, 0.60), (1.0, 0.36)):
            with s.em(0, 0.40, zz):
                s.prisma(chapa, _ret(0.92, h, 0.13), 0.034, 0, 0.010, plano="xy", mapa=False); s.prisma(f"liso{cor}~.4", _ret(0.70, h - 0.22, 0.07), 0.006, 0.034, 0.002, plano="xy", mapa=False)
        if grades:
            for q in (-1, 1):
                xx = q * 0.475; s.tubo(INOX, [(xx, 0.42, -0.80), (xx, 0.88, -0.80), (xx, 0.88, 0.02), (xx, 0.42, 0.02)], 0.013, 6, 0.09)
                for y in (0.60, 0.74):
                    s.tubo(INOX, [(xx, y, -0.80), (xx, y, 0.02)], 0.008, 6)


def maca(s, x=0, z=0, ry=0.0, colchao="couro#2f6f9c~.45", y=0.62, lencol=True):
    """Maca de rodas (cabeceira em −z)."""
    with s.em(x, 0, z, ry):
        for q in (-1, 1):
            s.tubo(INOX, [(q * 0.24, 0.12, -0.62), (q * 0.24, y - 0.14, 0.52)], 0.015, 6); s.tubo(INOX, [(q * 0.27, 0.12, 0.62), (q * 0.27, y - 0.14, -0.52)], 0.015, 6); s.tubo(INOX, [(q * 0.27, 0.12, -0.66), (q * 0.27, 0.12, 0.66)], 0.015, 6); s.tubo(INOX, [(q * 0.32, y - 0.12, -0.92), (q * 0.32, y - 0.12, 0.92)], 0.017, 6)
            s.tubo(INOX, [(q * 0.35, y - 0.10, -0.55), (q * 0.36, y + 0.16, -0.50), (q * 0.36, y + 0.16, 0.30), (q * 0.35, y - 0.10, 0.36)], 0.011, 6, 0.06); s.tubo(INOX, [(q * 0.36, y + 0.03, -0.53), (q * 0.36, y + 0.03, 0.33)], 0.008, 6)
            for zz in (-0.64, 0.64):
                rodizio(s, q * 0.27, zz, 0.055)
        for zz in (-0.92, 0.92, 0):
            s.tubo(INOX, [(-0.32, y - 0.12, zz), (0.32, y - 0.12, zz)], 0.015, 6)
        s.almofada(colchao, (0, y - 0.10, 0.16), (0.62, 0.10, 1.52), (0.14, 0.3), 24, 6)
        with s.em(0, y - 0.09, -0.56, rx=0.42):
            s.almofada(colchao, (0, 0, -0.24), (0.62, 0.10, 0.54), (0.2, 0.3), 20, 6); s.almofada("tecido#fbfcfd", (0, 0.09, -0.27), (0.48, 0.09, 0.30), (0.45, 0.62), 16, 6)
        if lencol:
            s.almofada("tecido#dce8ee", (0, y - 0.105, 0.42), (0.66, 0.118, 0.98), (0.10, 0.22), 24, 6)


def suporte_soro(s, x, z, ry=0.0, bolsas=1):
    with s.em(x, 0, z, ry):
        for i in range(5):
            a = i * TAU / 5 + 0.2; c, d = math.cos(a), math.sin(a); s.tubo(CROMO, [(c * 0.02, 0.085, d * 0.02), (c * 0.25, 0.065, d * 0.25)], 0.011, 6); s.cil(PRETO, (c * 0.25 - 0.01, 0.028, d * 0.25), 0.026, 0.02, seg=10, eixo="x")
        s.cil(CROMO, (0, 0.07, 0), 0.013, 1.86, 0.010, 8); s.tubo(CROMO, [(-0.13, 1.96, 0), (-0.13, 1.92, 0), (0, 1.90, 0), (0.13, 1.92, 0), (0.13, 1.96, 0)], 0.006, 6, 0.02)
        for i in range(bolsas):
            q = -1 if i else 1; s.almofada("liso#d6e6ec~.10", (q * 0.13, 1.64, 0), (0.125, 0.25, 0.055), (0.4, 0.4), 14, 8); s.caixa("liso#2a5be0~.5", (q * 0.13, 1.74, 0.027), (0.07, 0.05, 0.004), 0.001); s.cil("liso#eaf3f6~.1", (q * 0.13, 1.56, 0), 0.011, 0.07, seg=8)
            s.tubo("liso#dfeef4~.2", curva([(q * 0.13, 1.56, 0), (q * 0.14, 1.25, 0.03), (q * 0.05, 0.95, 0.08), (q * 0.16, 0.78, 0.14)], 12), 0.0032, 5, tampa=False)


def monitor_paciente(s, x, y, z, ry=0.0, chave="sinais", bpm=88, spo=97, pedestal=False):
    """Monitor de sinais vitais; `pedestal`: em coluna com rodas."""
    with s.em(x, y, z, ry):
        b = 0.0
        if pedestal:
            b = 1.12
            for a, d in ((0.24, 0.0), (-0.24, 0.0), (0.0, 0.24), (0.0, -0.24)):
                s.tubo(CINZA, [(0, 0.09, 0), (a, 0.075, d)], 0.016, 6); rodizio(s, a, d, 0.034)
            s.cil(CROMO, (0, 0.08, 0), 0.020, 1.06, seg=10); s.caixa(CINZA, (0, 0.72, 0.03), (0.30, 0.03, 0.22), 0.01)
        s.caixa(LEITOSO, (0, b, 0), (0.37, 0.29, 0.13), 0.022); s.caixa(PRETO, (0, b + 0.035, 0.060), (0.335, 0.235, 0.012), 0.005)
        with s.em(0, b + 0.152, 0.0668):
            s.arte(chave, 0.31, 0.21, Q.sinais(bpm, spo), brilho=0.22, asp=0.2, ppm=420)
        s.cil(CINZA, (0.15, b + 0.017, 0.062), 0.012, 0.02, seg=10, eixo="z"); s.tubo(CINZA, [(-0.12, b + 0.28, 0), (-0.12, b + 0.33, 0), (0.12, b + 0.33, 0), (0.12, b + 0.28, 0)], 0.010, 6, 0.03); s.tubo(PRETO, curva([(-0.18, b + 0.10, 0.02), (-0.26, b - 0.12, 0.06), (-0.22, b - 0.34, 0.03)], 10), 0.005, 5)


def painel_leito(s, w=1.4, cor="#5b8fd0"):
    """Régua de gases e tomadas acima da cama (dentro de s.parede)."""
    s.caixa(LEITOSO, (0, -0.08, 0.045), (w, 0.17, 0.09), 0.018); s.caixa(f"liso{cor}~.4", (0, -0.083, 0.0885), (w - 0.02, 0.018, 0.006), 0.002); s.caixa("liso#fff3da!.30", (0, 0.092, 0.05), (w - 0.10, 0.010, 0.05), 0.003)
    for i, c in enumerate(("#3f8f5a", "#e8b84a", "#e9e7e1", "#e9e7e1")):
        xx = -w / 2 + 0.16 + i * 0.15; s.cil(f"liso{c}~.4", (xx, 0.015, 0.088), 0.028, 0.018, seg=14, eixo="z")
        if i == 0:
            s.cil("liso#cfe6ea~.08", (xx, 0.02, 0.135), 0.018, 0.16, seg=10); s.cil(CROMO, (xx, 0.0, 0.10), 0.010, 0.045, seg=8, eixo="z"); s.esfera("liso#c8323c~.3", (xx, 0.085, 0.146), 0.007, 8)
    s.luz("area", 0, 0.12, 0.10, 6, "fff0d8", (w * 0.8, 0.06), alvo=(0, 1.2, 0.5))


REMEDIOS = [("#f4f3ee", "#2a5be0"), ("#f4f3ee", "#c8323c"), ("#eef4ee", "#3f8f5a"), ("#ffeab8", "#e2701c"), ("#e2f2f6", "#17a493"), ("#efe7f6", "#6a4fa8"), ("#f6efe2", "#8a5a1c")]


def remedios(s, x0, x1, y, z, h, d, cheio=0.92, cores=None, larg=(0.07, 0.16)):
    """Caixinhas de remédio empilhadas numa prateleira, com tarja colorida."""
    g, cs, x = s.g, cores or REMEDIOS, x0 + 0.01
    while x < x1 - larg[0]:
        w = min(float(g.uniform(*larg)), x1 - x)
        if g.random() < cheio:
            c, f = cs[int(g.integers(len(cs)))]; hh = float(g.uniform(0.06, 0.115)); n = max(1, int(h * float(g.uniform(0.40, 0.98)) / hh)); dz = float(g.uniform(0.75, 1.0)) * d
            _bloco(s, f"liso{c}~.55", (x + w / 2, y, z), (w - 0.005, hh * n - 0.002, dz), "ba")
            for k in range(n):                                                 # uma tarja por caixa: a pilha parece feita de unidades
                _faixinha(s, f, x + w / 2, y + k * hh, z, w - 0.005, hh, dz)
        x += w


def _faixinha(s, cor, x, y, z, w, h, d):
    zf = z + d / 2 + 0.0012; k = h * 0.42; s.quad(f"liso{cor}~.5", (x - w / 2, y + h * 0.16, zf), (x + w / 2, y + h * 0.16, zf), (x + w / 2, y + h * 0.16 + k, zf), (x - w / 2, y + h * 0.16 + k, zf)); s.quad("liso#2b2e35~.8", (x - w / 2, y - 0.0015, zf), (x + w / 2, y - 0.0015, zf), (x + w / 2, y + 0.0015, zf), (x - w / 2, y + 0.0015, zf))


def frascos(s, x0, x1, y, z, h=0.12, cores=("#8a4a18", "#e9e7e1", "#2a5be0", "#e8eef0"), passo=0.075):
    g, x = s.g, x0 + passo / 2
    while x < x1:
        c = cores[int(g.integers(len(cores)))]; r = passo * 0.36; hh = h * float(g.uniform(0.75, 1)); s.torno(f"liso{c}~.18", (x, y, z), [(0, 0), (r, 0), (r, hh * 0.62), (r * 0.45, hh * 0.76), (r * 0.45, hh * 0.84)], 10); s.cil("liso#f4f3ee~.4", (x, y + hh * 0.82, z), r * 0.55, hh * 0.18, seg=10); x += passo


def prateleira(s, w=1.8, h=2.2, d=0.46, n=5, mat="liso#9aa5b1~.38*.45", x=0, z=0, ry=0.0, recheio="remedios", y0=0.12, cheio=0.9, chapa=None):
    """Estante de aço aberta. `recheio`: "remedios" ou função(s, x0, x1, y, z, i)."""
    with s.em(x, 0, z, ry):
        for q in (-1, 1):
            for zz in (-d / 2 + 0.02, d / 2 - 0.02):
                s.caixa(mat, (q * (w / 2 - 0.02), 0, zz), (0.04, h, 0.04), 0.005)
        passo = (h - y0 - 0.04) / n
        for k in range(n + 1):
            y = y0 + k * passo; s.caixa(chapa or mat, (0, y - 0.03, 0), (w - 0.01, 0.03, d - 0.01), 0.004, mapa=False)
            if k == n:
                break
            if callable(recheio):
                recheio(s, -w / 2 + 0.05, w / 2 - 0.05, y + 0.001, 0, k)
            elif recheio == "remedios":
                remedios(s, -w / 2 + 0.05, w / 2 - 0.05, y + 0.001, 0, passo - 0.08, d - 0.10, cheio)


def geladeira(s, x, z, ry=0.0, w=0.88, h=1.98, d=0.66, titulo="VACINAS", temp="+4,2 °C", cheio=0.85, cor="#2a5be0", portas=1):
    """Geladeira de porta de vidro com termômetro digital."""
    with s.em(x, 0, z, ry):
        t = 0.05
        for q in (-1, 1):
            s.caixa(LEITOSO, (q * (w / 2 - t / 2), 0.06, 0), (t, h - 0.06, d), 0.012, mapa=False)
        s.caixa(LEITOSO, (0, 0.06, -d / 2 + 0.02), (w, h - 0.06, 0.04), 0.004, mapa=False); s.caixa(LEITOSO, (0, 0.06, 0), (w, 0.15, d), 0.012, mapa=False); s.caixa(LEITOSO, (0, h - 0.30, 0), (w, 0.30, d), 0.014, mapa=False); s.caixa(PRETO, (0, 0, 0), (w - 0.08, 0.06, d - 0.08), 0.002); s.caixa("liso#f2faff!.35", (0, h - 0.325, d / 2 - 0.10), (w - 0.14, 0.018, 0.03), 0.004); s.luz("area", 0, h - 0.33, d / 2 - 0.14, 7, "e6f4ff", (w - 0.2, 0.05), alvo=(0, 0.2, 0))
        n = 5; passo = (h - 0.30 - 0.23) / n
        for k in range(n):
            y = 0.215 + k * passo; s.caixa("liso#d5dbe0~.3*.5", (0, y - 0.012, -0.01), (w - 2 * t, 0.012, d - 0.12), 0.002); remedios(s, -w / 2 + t + 0.015, w / 2 - t - 0.015, y + 0.001, -0.03, passo - 0.07, d - 0.26, cheio, [("#f2f6fa", cor), ("#f2f6fa", "#17a493"), ("#ffffff", "#c8323c")])
        for i in range(portas):                                                # caixilho da porta de vidro
            lw = w / portas; xm = -w / 2 + lw * (i + 0.5)
            for q in (-1, 1):
                s.caixa(GRAFITE, (xm + q * (lw / 2 - 0.022), 0.20, d / 2 + 0.012), (0.044, h - 0.51, 0.026), 0.006)
            for y in (0.20, h - 0.355):
                s.caixa(GRAFITE, (xm, y, d / 2 + 0.012), (lw, 0.044, 0.026), 0.006)
            s.caixa(CROMO, (xm + (lw / 2 - 0.028) * (1 if i == 0 else -1), 0.80, d / 2 + 0.045), (0.018, 0.42, 0.026), 0.006)
        with s.em(-0.10 * w, h - 0.15, d / 2 + 0.0012):
            s.arte("gel_" + titulo[:8], w * 0.62, 0.17, Q.placa(titulo, cor), ppm=300)
        with s.em(0.34 * w, h - 0.15, d / 2 + 0.0012):
            s.arte("temp_" + temp[:6], w * 0.24, 0.11, Q.texto_simples(temp, "#0b1512", "#5dffa0", "mono b"), brilho=0.2, ppm=420)


def biombo(s, x, z, ry=0.0, n=3, w=0.62, h=1.72, pano="tecido#cfe3ea"):
    """Biombo em sanfona."""
    with s.em(x, 0, z, ry):
        xx, zz = -n * w * 0.46, 0.0
        for i in range(n):
            a = 0.42 if i % 2 else -0.42; dx, dz = w * math.cos(a), -w * math.sin(a)
            with s.em(xx + dx / 2, 0, zz + dz / 2, a):
                for q in (-1, 1):
                    s.tubo(INOX, [(q * w / 2 * 0.97, 0.06, 0), (q * w / 2 * 0.97, h, 0)], 0.013, 6)
                for y in (0.22, h - 0.02):
                    s.tubo(INOX, [(-w / 2, y, 0), (w / 2, y, 0)], 0.011, 6)
                s.cortina(pano, -w / 2 + 0.03, w / 2 - 0.03, 0.26, h - 0.05, 5, 0.012)
                rodizio(s, -w / 2 * 0.97, 0, 0.03)
            xx, zz = xx + dx, zz + dz


def pia(s, x, z, ry=0.0, w=1.1, corpo="liso#e9edf0~.35", tampo="granilite", espelho=False):
    """Bancada com cuba, torneira e sabonete; frente para +z."""
    with s.em(x, 0, z, ry):
        s.caixa(PRETO, (0, 0, -0.02), (w - 0.04, 0.09, 0.42), 0.003); s.caixa(corpo, (0, 0.09, 0), (w, 0.72, 0.48), 0.006); s.caixa(tampo, (0, 0.81, 0.01), (w + 0.03, 0.035, 0.53), 0.008, mapa=False); n = max(2, round(w / 0.5))
        for i in range(n):
            xp = -w / 2 + w * (i + 0.5) / n; s.caixa(corpo, (xp, 0.12, 0.245), (w / n - 0.02, 0.66, 0.018), 0.005); s.caixa(CROMO, (xp, 0.70, 0.262), (0.12, 0.014, 0.016), 0.004)
        s.torno(INOX, (0, 0.8455, 0.02), [(0.20, 0.004), (0.185, 0.004), (0.17, -0.004), (0.0, -0.006)], 24); s.tubo(CROMO, curva([(0, 0.845, -0.17), (0, 1.08, -0.17), (0, 1.13, -0.09), (0, 1.05, -0.02)], 10), 0.013, 8); s.cil(CROMO, (-0.09, 0.845, -0.17), 0.018, 0.05, seg=10)
        s.cil("liso#f0a7b4~.2", (w / 2 - 0.14, 0.845, -0.10), 0.032, 0.12, 0.028, 12); s.caixa(PRETO, (w / 2 - 0.14, 0.965, -0.085), (0.02, 0.03, 0.06), 0.004)
        if espelho:
            s.caixa("liso#aebfc7~.04*.9", (0, 1.25, -0.235), (w * 0.8, 0.62, 0.012), 0.004)


def lixeira_pedal(s, x, z, cor="liso#f3f4f3~.35", rot=None, ry=0.0):
    with s.em(x, 0, z, ry):
        s.caixa(cor, (0, 0.03, 0), (0.34, 0.50, 0.30), 0.03); s.almofada(cor, (0, 0.525, 0), (0.36, 0.08, 0.32), (0.3, 0.5), 16, 5); s.caixa(PRETO, (0, 0.015, 0.17), (0.12, 0.015, 0.06), 0.004)
        if rot:
            with s.em(0, 0.31, 0.1512):
                s.arte("lx_" + rot[:8], 0.2, 0.13, Q.placa(rot, Q.VERMELHO), ppm=300)


def gel(s):
    """Porta-álcool em gel (na parede)."""
    s.caixa(LEITOSO, (0, -0.12, 0.05), (0.12, 0.24, 0.10), 0.018); s.caixa("liso#2a5be0~.4", (0, -0.02, 0.099), (0.075, 0.06, 0.006), 0.002); s.caixa(CINZA, (0, -0.155, 0.055), (0.05, 0.035, 0.05), 0.006)


def totem_senha(s, x, z, ry=0.0, chave="senha", html=None, cor="#2a5be0"):
    """Totem que imprime senhas."""
    with s.em(x, 0, z, ry):
        s.caixa(GRAFITE, (0, 0, 0), (0.44, 0.03, 0.38), 0.01); s.caixa(LEITOSO, (0, 0.03, -0.03), (0.34, 1.05, 0.20), 0.025); s.caixa(f"liso{cor}~.35", (0, 0.03, 0.072), (0.30, 0.90, 0.012), 0.006)
        with s.em(0, 1.02, 0.02, rx=-0.32):
            s.caixa(GRAFITE, (0, 0, 0), (0.40, 0.46, 0.09), 0.02)
            with s.em(0, 0.23, 0.0465):
                s.arte(chave, 0.34, 0.38, html or Q.cartaz("Retire<br>sua senha", "receipt", cor, "e perca a esperança"), brilho=0.16, asp=0.22, ppm=330)
        s.caixa(PRETO, (0, 0.90, 0.082), (0.12, 0.018, 0.012), 0.003); s.caixa(PAPEL, (0.01, 0.83, 0.095), (0.075, 0.085, 0.002), 0.0006)


def carrinho(s, x, z, ry=0.0, cor="#c8323c", gavetas=5, w=0.62, topo=None):
    """Carrinho de emergência ou de medicação, com gavetas."""
    with s.em(x, 0, z, ry):
        for a in (-1, 1):
            for b in (-1, 1):
                rodizio(s, a * (w / 2 - 0.07), b * 0.17, 0.05)
        s.caixa(LEITOSO, (0, 0.12, 0), (w, 0.76, 0.46), 0.012); s.caixa(INOX, (0, 0.88, 0), (w + 0.04, 0.03, 0.50), 0.008); h = 0.72 / gavetas
        for i in range(gavetas):
            s.caixa(f"liso{cor}~.35", (0, 0.14 + i * h, 0.236), (w - 0.05, h - 0.016, 0.018), 0.005); s.caixa(INOX, (0, 0.14 + i * h + h * 0.55, 0.252), (w * 0.5, 0.014, 0.018), 0.004)
        for a in (-1, 1):
            s.tubo(INOX, [(a * (w / 2 + 0.01), 0.90, -0.23), (a * (w / 2 + 0.01), 1.00, -0.23), (a * (w / 2 + 0.01), 1.00, 0.2)], 0.009, 6, 0.04)
        if topo:
            topo(s, 0.911)


def balanca(s, x, z, ry=0.0):
    """Balança antropométrica."""
    with s.em(x, 0, z, ry):
        s.caixa(LEITOSO, (0, 0.03, 0.05), (0.40, 0.07, 0.52), 0.015); s.caixa(PRETO, (0, 0.10, 0.08), (0.34, 0.006, 0.38), 0.002); s.caixa(LEITOSO, (0, 0.05, -0.20), (0.10, 1.24, 0.07), 0.015); s.caixa(INOX, (0, 1.30, -0.17), (0.50, 0.035, 0.03), 0.006); s.caixa(INOX, (0, 1.36, -0.17), (0.50, 0.02, 0.02), 0.004)
        for a in (-0.12, 0.07):
            s.caixa(GRAFITE, (a, 1.28, -0.155), (0.05, 0.07, 0.05), 0.008)
        s.caixa(INOX, (0, 1.30, -0.225), (0.022, 0.72, 0.010), 0.003); s.caixa(INOX, (0, 1.96, -0.14), (0.05, 0.012, 0.18), 0.003)


def cilindro_o2(s, x, z, h=1.25, cor="#3f8f5a", carrinho_=True):
    s.torno(f"liso{cor}~.35", (x, 0.04, z), [(0, 0), (0.105, 0), (0.11, 0.02), (0.11, h * 0.82), (0.08, h * 0.93), (0.035, h * 0.98), (0.03, h)], 18); s.cil("escovado#c9a24c~.3", (x, 0.04 + h, z), 0.022, 0.08, seg=10); s.cil(INOX, (x, 0.09 + h, z + 0.02), 0.032, 0.03, seg=12, eixo="z"); s.caixa("liso#c8323c~.4", (x, 0.115 + h, z), (0.07, 0.015, 0.015), 0.004)
    if carrinho_:
        s.tubo(CINZA, [(x - 0.10, 0.03, z + 0.16), (x - 0.10, 0.03, z - 0.13), (x - 0.10, 1.10, z - 0.16), (x + 0.10, 1.10, z - 0.16), (x + 0.10, 0.03, z - 0.13), (x + 0.10, 0.03, z + 0.16)], 0.011, 6, 0.05)
        for q in (-1, 1):
            s.cil(PRETO, (x + q * 0.13 - 0.015, 0.08, z - 0.15), 0.08, 0.03, seg=14, eixo="x")


def prancheta(s, x, y, z, ry=0.0, chave="doc5"):
    with s.em(x, y, z, ry):
        s.caixa("osb#c98a4a~.5", (0, 0, 0), (0.23, 0.006, 0.32), 0.002); s.caixa(CROMO, (0, 0.006, -0.145), (0.10, 0.012, 0.03), 0.003); K.papeis(s, 0, 0.0065, 0.012, 2, 0.0, chave=chave)


def paleta(s, x, z, ry=0.0, w=1.2, d=1.0, y=0):
    """Estrado de madeira para carga."""
    with s.em(x, y, z, ry):
        for q in (-1, 0, 1):
            s.caixa("tabua#d9b382", (0, 0.02, q * (d / 2 - 0.05)), (w, 0.02, 0.10), 0.003); s.caixa("tabua#c9a272", (q * (w / 2 - 0.07), 0.04, 0), (0.12, 0.07, d - 0.02), 0.004)
        n = 6
        for i in range(n):
            s.caixa("tabua#e0bb8a", (0, 0.11, -d / 2 + 0.07 + (d - 0.14) * i / (n - 1)), (w, 0.02, 0.11), 0.003)


# ───────────────────────── plenário ─────────────────────────
def microfone(s, x, y, z, ry=0.0, h=0.34, aceso=True):
    """Microfone de haste, dobrado para quem fala (−z)."""
    with s.em(x, y, z, ry):
        s.caixa(PRETO, (0, 0, 0), (0.10, 0.028, 0.13), 0.009); s.caixa("liso#e5484d!.6" if aceso else CINZA, (0, 0.028, -0.035), (0.03, 0.004, 0.014), 0.001); s.tubo(GRAFITE, curva([(0, 0.02, 0.03), (0, h * 0.55, 0.055), (0, h * 0.92, 0.01), (0, h, -0.07)], 12), 0.0055, 6)
        with s.em(0, h, -0.07, rx=-1.25):
            s.cil("liso#ff4a3c!.8" if aceso else GRAFITE, (0, 0.004, 0), 0.0095, 0.010, seg=10); s.esfera("tecido#17181b", (0, 0.04, 0), 0.0165, 10, 1.7)


def bancada(s, x=0, z=0, ry=0.0, w=2.0, n=2, mat="nogueira", d=0.56, h=0.76, mic=True, nomes=(), papel=True, friso=K.OURO, frente=None):
    """Bancada de plenário: painel frontal alto com almofadas, microfone e placa por lugar; quem fala senta em −z."""
    with s.em(x, 0, z, ry):
        s.caixa(mat, (0, h - 0.04, -0.02), (w, 0.04, d), 0.01); s.caixa(mat, (0, 0.06, d / 2 - 0.03), (w, h + 0.06, 0.05), 0.008); s.caixa(mat, (0, h + 0.12, d / 2 - 0.03), (w + 0.04, 0.03, 0.13), 0.01); s.caixa(mat, (0, 0, d / 2 - 0.02), (w + 0.02, 0.07, 0.09), 0.008); s.caixa(friso, (0, h + 0.085, d / 2 + 0.0), (w, 0.014, 0.014), 0.003)
        for q in (-1, 1):
            s.caixa(mat, (q * (w / 2 - 0.02), 0, 0), (0.04, h - 0.04, d - 0.04), 0.008)
        for i in range(n):
            xc = -w / 2 + w * (i + 0.5) / n; lw = w / n; s.caixa(frente or mat, (xc, 0.15, d / 2 + 0.002), (lw - 0.14, h - 0.16, 0.022), 0.010)
            if mic:
                microfone(s, xc + lw * 0.22, h, 0.06, float(s.g.uniform(-.25, .25)), 0.32, aceso=i % 2 == 0)
            if papel:
                K.papeis(s, xc - 0.05, h, -0.10, 2 + i % 3, float(s.g.uniform(-.2, .2)), chave=("doc1", "doc5", "doc6")[i % 3])
            if i < len(nomes) and nomes[i]:
                K.placa_mesa(s, nomes[i][0], nomes[i][1], xc - 0.02, h + 0.15, d / 2 - 0.02, w=min(0.42, lw * 0.6))


def tribuna(s, x=0, z=0, ry=0.0, chave="brasao", html=None, mat="nogueira", w=0.74, h=1.10, mics=2, friso=K.OURO):
    """Púlpito de madeira com emblema, tampo inclinado e microfones."""
    with s.em(x, 0, z, ry):
        s.caixa(mat, (0, 0, 0), (w * 0.92, 0.09, 0.54), 0.014); s.caixa(mat, (0, 0.09, 0), (w * 0.76, h - 0.22, 0.42), 0.012); s.caixa(mat, (0, h - 0.20, 0), (w * 0.88, 0.05, 0.48), 0.014); s.caixa(friso, (0, h - 0.205, 0), (w * 0.80, 0.012, 0.44), 0.003)
        for q in (-1, 1):
            s.caixa(mat, (q * w * 0.33, 0.09, 0.215), (0.07, h - 0.30, 0.03), 0.010)
        s.caixa(mat, (0, 0.20, 0.212), (w * 0.50, h - 0.50, 0.014), 0.007)
        with s.em(0, 0.20 + (h - 0.50) / 2, 0.2225):
            s.arte(chave, w * 0.44, h - 0.56, html or Q.cartaz("Tribuna<br>do povo", "landmark", "#2c2f36", "fale em 10%"), ppm=330)
        with s.em(0, h - 0.14, -0.01, rx=0.24):
            s.caixa(mat, (0, 0, 0), (w, 0.045, 0.52), 0.012); s.caixa(mat, (0, 0.045, -0.24), (w, 0.022, 0.03), 0.006); K.papeis(s, 0, 0.046, 0.0, 3, 0.05, chave="doc1")
        for i in range(mics):
            microfone(s, (i - (mics - 1) / 2) * 0.22, h - 0.06, 0.20, 0.0, 0.34, True)


def estrado(s, x, z, w, d, h=0.18, mat="nogueira", topo="tecido#7a1f2e", degrau=True, friso=K.OURO):
    """Tablado com forração e um degrau na frente."""
    s.caixa(mat, (x, 0, z), (w, h, d), 0.01, sem="t", mapa=False); s.caixa(topo, (x, h - 0.01, z), (w - 0.06, 0.014, d - 0.06), 0.004); s.caixa(friso, (x, h - 0.022, z + d / 2 + 0.003), (w - 0.04, 0.012, 0.008), 0.002)
    if degrau:
        s.caixa(mat, (x, 0, z + d / 2 + 0.14), (min(w, 1.6), h / 2, 0.28), 0.008); s.caixa(topo, (x, h / 2, z + d / 2 + 0.14), (min(w, 1.6) - 0.06, 0.008, 0.24), 0.003)


# ───────────────────────── estúdio ─────────────────────────
def pulpito(s, x, z, ry=0.0, cor="#2a5be0", chave="pul", html=None, corpo="liso#1d2029~.22"):
    """Púlpito de debate, com painel aceso e filete de luz."""
    with s.em(x, 0, z, ry):
        s.caixa(PRETO, (0, 0, 0), (0.78, 0.04, 0.56), 0.012); a = [(-0.34, 0.24), (-0.18, 0.30), (0.18, 0.30), (0.34, 0.24), (0.30, -0.22), (-0.30, -0.22)]; s.prisma(corpo, a, 1.02, 0.04, 0.012, mapa=False); s.prisma(corpo, [(p * 1.18, q * 1.14) for p, q in a], 0.045, 1.06, 0.012, mapa=False)
        s.prisma(f"liso{cor}!.55", [(p * 1.14, q * 1.10) for p, q in a], 0.012, 1.048, 0.002, mapa=False)
        for q in (-1, 1):
            s.caixa(f"liso{cor}!.5", (q * 0.205, 0.10, 0.294), (0.014, 0.90, 0.014), 0.003)
        with s.em(0, 0.60, 0.3035):
            s.arte(chave, 0.35, 0.78, html or Q.cartaz("Debate", "mic", cor, "sem direito a verdade"), brilho=0.16, asp=0.25, ppm=330)
        microfone(s, -0.10, 1.105, 0.10, 0.1, 0.30); microfone(s, 0.10, 1.105, 0.10, -0.1, 0.30, False); K.papeis(s, 0.0, 1.105, -0.08, 2, 0.06, chave="doc5"); K.copo(s, 0.27, 1.105, 0.02)


def camera_estudio(s, x, z, ry=0.0, h=1.35, num="1"):
    """Câmera de estúdio em pedestal, com teleprompter; aponta para +z."""
    with s.em(x, 0, z, ry):
        for i in range(3):
            a = i * TAU / 3 + PI / 6; c, d = math.cos(a), math.sin(a); s.tubo(GRAFITE, [(0, 0.14, 0), (c * 0.30, 0.10, d * 0.30)], 0.035, 6); s.cil(PRETO, (c * 0.32 - 0.02, 0.06, d * 0.32), 0.06, 0.04, seg=12, eixo="x")
        s.cil(GRAFITE, (0, 0.10, 0), 0.075, h * 0.52, 0.065, 14); s.cil(CROMO, (0, h * 0.55, 0), 0.042, h * 0.36, seg=12); a = np.linspace(0, TAU, 24, endpoint=False); s.tubo(PRETO, np.stack([0.24 * np.cos(a), np.full(24, h * 0.62), 0.24 * np.sin(a)], 1), 0.013, 6, fecha=True)
        for i in range(3):
            b = i * TAU / 3; s.tubo(GRAFITE, [(0.05 * math.cos(b), h * 0.62, 0.05 * math.sin(b)), (0.24 * math.cos(b), h * 0.62, 0.24 * math.sin(b))], 0.008, 5)
        s.caixa(GRAFITE, (0, h - 0.10, 0), (0.18, 0.07, 0.20), 0.012); s.caixa("liso#24262c~.4", (0, h - 0.03, -0.06), (0.19, 0.25, 0.52), 0.02); s.caixa(PRETO, (0, h + 0.22, -0.10), (0.05, 0.05, 0.30), 0.015); s.cil(PRETO, (0, h + 0.09, 0.19), 0.080, 0.20, 0.095, 18, "z"); s.cil("liso#1c2c48~.04", (0, h + 0.09, 0.388), 0.078, 0.004, seg=18, eixo="z"); s.caixa("liso#ff3b30!.9", (0, h + 0.27, 0.03), (0.06, 0.024, 0.03), 0.006)
        s.caixa(PRETO, (0, h + 0.22, -0.34), (0.26, 0.17, 0.05), 0.01); s.tubo(GRAFITE, [(0.07, h - 0.02, -0.28), (0.17, h - 0.16, -0.52)], 0.012, 6); s.tubo(GRAFITE, [(-0.07, h - 0.02, -0.28), (-0.17, h - 0.16, -0.52)], 0.012, 6)
        with s.em(0.0965, h + 0.09, -0.08, PI / 2):
            s.arte("cam_" + num, 0.20, 0.14, Q.texto_simples("CAM " + num, "#1a46d4", "#fff", "pb"), ppm=300)


def refletor(s, x, y, z, alvo, cor="fff0d6", forca=160, r=0.13, mapa=True):
    """Refletor pendurado, com abas, apontado para `alvo` (coordenadas da sala)."""
    d = np.array(alvo, float) - (x, y, z); L = np.linalg.norm(d); d /= L; ry = math.atan2(d[0], d[2]); rx = -math.asin(d[1])
    s.caixa(GRAFITE, (x, y + 0.13, z), (0.05, 0.16, 0.05), 0.006)
    with s.em(x, y, z, ry):
        s.tubo(GRAFITE, [(-r - 0.03, 0, 0), (-r - 0.03, r + 0.02, 0), (r + 0.03, r + 0.02, 0), (r + 0.03, 0, 0)], 0.010, 6, 0.03)
        with s.em(rx=rx):
            s.cil(GRAFITE, (0, 0, -0.16), r * 0.82, 0.30, r, 18, "z"); s.cil(f"liso#{cor}!.9", (0, 0, 0.138), r * 0.88, 0.006, seg=18, eixo="z")
            for i in range(4):
                with s.em(rz=i * PI / 2):
                    with s.em(0, r, 0.14, rx=-0.55):
                        s.caixa(PRETO, (0, 0, 0.06), (r * 1.7, 0.004, 0.13), 0.001)
    if forca:
        p = np.array([x, y, z]) + d * 0.2; s.luz("foco", *p, forca, cor, (0.08, 48), alvo=tuple(alvo))


def trelica(s, a, b, q=0.24, mat="escovado#b9bfc6~.35", passo=0.32, r=0.014):
    """Treliça de alumínio entre dois pontos."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d /= L; u = np.cross(d, (0, 1.0, 0) if abs(d[1]) < 0.9 else (1.0, 0, 0)); u /= np.linalg.norm(u); w = np.cross(d, u); c = [(u * i + w * j) * q / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for k in c:
        s.tubo(mat, [a + k, b + k], r, 6)
    n = max(2, round(L / passo))
    for f in range(4):
        k0, k1 = c[f], c[(f + 1) % 4]; pts = [a + d * L * i / n + (k0 if i % 2 == 0 else k1) for i in range(n + 1)]
        for i in range(n):
            s.tubo(mat, [pts[i], pts[i + 1]], r * 0.5, 4, tampa=False)


def caixa_som(s, x, y, z, ry=0.0, w=0.52, h=0.92, d=0.46, cones=2):
    with s.em(x, y, z, ry):
        s.caixa("liso#1b1c20~.55", (0, 0, 0), (w, h, d), 0.018); s.caixa("tecido#141518", (0, 0.03, d / 2 + 0.003), (w - 0.06, h - 0.06, 0.012), 0.006); hc = (h - 0.12) / cones
        for i in range(cones):
            r = min(w * 0.36, hc * 0.42); yc = 0.06 + hc * (i + 0.5); s.torno("liso#3a3c42~.45", (0, yc, d / 2 + 0.009), [(r, 0), (r, 0.008), (r * 0.9, 0.010), (r * 0.86, 0.002), (r * 0.35, -0.004), (r * 0.30, 0.006), (0, 0.010)], 22, "z")
        for q in (-1, 1):
            s.caixa(CINZA, (q * w / 2, h * 0.62, 0), (0.012, 0.05, 0.16), 0.005)


# ───────────────────────── obra ─────────────────────────
def cone(s, x, z, h=0.52, y=0, ry=0.0):
    s.caixa("liso#d9561a~.55", (x, y, z), (0.32, 0.03, 0.32), 0.008); f = lambda k: 0.115 * (1 - k) + 0.024 * k
    for a, b, m in ((0, .36, LARANJA_OBRA), (.36, .56, "liso#f7f5ef~.4"), (.56, .72, LARANJA_OBRA), (.72, .84, "liso#f7f5ef~.4"), (.84, 1, LARANJA_OBRA)):
        s.torno(m, (x, y + 0.03, z), [(f(a), a * h), (f(b), b * h)] + ([(0, h)] if b == 1 else []), 16)


def barreira(s, x, z, ry=0.0, w=1.3):
    """Cavalete zebrado com luz de aviso."""
    with s.em(x, 0, z, ry):
        for q in (-1, 1):
            for k in (-1, 1):
                s.tubo("liso#e9e7e1~.4", [(q * (w / 2 - 0.10), 0, k * 0.24), (q * (w / 2 - 0.10), 0.92, k * 0.03)], 0.020, 6)
        s.artes.setdefault("zebra", dict(w=1.2, h=0.2, html='<div style="width:100%;height:100%;background:repeating-linear-gradient(-55deg,#ee6a1c 0 12cqh,#fbf7ec 12cqh 24cqh);background-size:auto"></div>'.replace("12cqh", "55cqh").replace("24cqh", "110cqh"), ppm=220))
        for y in (0.42, 0.72):
            s.caixa("liso#f3efe4~.5", (0, y, 0), (w, 0.20, 0.03), 0.006)
            for k in (0, PI):
                with s.em(0, y + 0.10, 0, k):
                    with s.em(z=0.0162):
                        s.arte("zebra", w - 0.02, 0.18)
        for q in (-1, 1):
            s.cil("liso#ffb020!.7", (q * (w / 2 - 0.14), 0.93, 0), 0.05, 0.09, 0.04, 12)


def pilar(s, x, z, h=2.55, l=0.36, ferro=0.42, ry=0.0):
    """Pilar de concreto esperando a laje (com os ferros de fora)."""
    with s.em(x, 0, z, ry):
        s.caixa("concreto#d8d4cb", (0, 0, 0), (l, h, l), 0.012, mapa=True)
        for y in (0.62, 1.24, 1.86):
            s.caixa("concreto#aaa69d", (0, y, 0), (l + 0.002, 0.006, l + 0.002), 0.001)
        for a in (-1, 0, 1):
            for b in (-1, 1):
                k = float(s.g.uniform(-.02, .02)); s.tubo("liso#8a4a2a~.8", [(a * l * 0.34, h - 0.02, b * l * 0.34), (a * l * 0.34 + k, h + ferro * float(s.g.uniform(.75, 1)), b * l * 0.34 - k)], 0.008, 5)
        s.tubo("liso#8a4a2a~.8", [(-l * .36, h + .12, -l * .36), (l * .36, h + .12, -l * .36), (l * .36, h + .12, l * .36), (-l * .36, h + .12, l * .36)], 0.005, 5, fecha=True)


def andaime(s, x, z, ry=0.0, w=1.9, d=0.85, h=2.35, niveis=(1.15,), cor="liso#e8a81c~.45", guarda=True):
    """Andaime tubular com pranchas."""
    with s.em(x, 0, z, ry):
        for a in (-1, 1):
            for b in (-1, 1):
                s.tubo(cor, [(a * w / 2, 0.03, b * d / 2), (a * w / 2, h, b * d / 2)], 0.021, 7); s.caixa(CINZA, (a * w / 2, 0, b * d / 2), (0.12, 0.03, 0.12), 0.006)
            for y in (0.35, *niveis, h - 0.06):
                s.tubo(cor, [(a * w / 2, y, -d / 2), (a * w / 2, y, d / 2)], 0.017, 6)
        for b in (-1, 1):
            for y in niveis:
                s.tubo(cor, [(-w / 2, y - 0.02, b * d / 2), (w / 2, y - 0.02, b * d / 2)], 0.017, 6)
            if guarda:
                for y in (h - 0.08, h - 0.55):
                    s.tubo(cor, [(-w / 2, y, b * d / 2), (w / 2, y, b * d / 2)], 0.015, 6)
        s.tubo(cor, [(-w / 2, 0.2, -d / 2), (w / 2, niveis[0], -d / 2)], 0.013, 6); s.tubo(cor, [(w / 2, 0.2, -d / 2 - 0.03), (-w / 2, niveis[0], -d / 2 - 0.03)], 0.013, 6)
        for y in niveis:
            for i in range(4):
                s.caixa("tabua#d8b27e", (0.03 * (i % 2), y, -d / 2 + 0.11 + i * 0.205), (w + 0.12, 0.035, 0.19), 0.005)


def tijolos(s, x, z, ry=0.0, w=1.0, h=0.62, d=0.55, soltos=6, base=True):
    """Pilha de tijolos com alguns caídos na frente."""
    with s.em(x, 0, z, ry):
        y0 = 0.13 if base else 0.0
        if base:
            paleta(s, 0, 0, 0, w + 0.1, d + 0.1)
        s.caixa("tijolo", (0, y0, 0), (w, h, d), 0.006, mapa=False); g = s.g
        for i in range(3):
            s.caixa("tijolo#d98f6a", (-w / 2 + 0.16 + i * 0.27, y0 + h, float(g.uniform(-.1, .1))), (0.22, 0.065, 0.10), 0.006)
        for i in range(soltos):
            with s.em(float(g.uniform(-w * .6, w * .6)), 0, d / 2 + float(g.uniform(.16, .42)), float(g.uniform(0, 3))):
                s.caixa("tijolo#d98f6a", (0, 0, 0), (0.22, 0.065, 0.10), 0.006)


def monte(s, x, z, r=0.75, h=0.5, mat="terra#ecd3a2", seg=26, sem_=3):
    """Monte de areia ou brita."""
    a = np.arange(seg) / seg * TAU; f = 1 + 0.10 * np.sin(a * 2 + sem_) + 0.05 * np.sin(a * 5 + sem_ * 2); K_ = np.linspace(0, 1, 8); P = [np.stack([x + r * k * f * np.cos(a), np.full(seg, h * (1 - k) ** 1.15 * (1 - 0.12 * (k < .12))) + 0.018 * np.sin(a * 7 + k * 21) * k * (1 - k) * 4, z - r * 0.86 * k * f * np.sin(a)], 1) for k in K_[::-1]]
    v = np.concatenate(P); f_ = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(len(K_) - 1) for j in range(seg)]; s.peca(mat, v, f_, ang=80)


def betoneira(s, x, z, ry=0.0, cor="#ee8a1c"):
    with s.em(x, 0, z, ry):
        for q in (-1, 1):
            s.tubo(GRAFITE, [(q * 0.28, 0.02, 0.42), (q * 0.20, 0.72, 0.02), (q * 0.28, 0.12, -0.42)], 0.024, 6, 0.05); s.cil(PRETO, (q * 0.36 - 0.04, 0.17, -0.42), 0.17, 0.08, seg=16, eixo="x"); s.cil(f"liso{cor}~.4", (q * 0.36 - 0.045, 0.17, -0.42), 0.08, 0.09, seg=12, eixo="x")
        s.tubo(GRAFITE, [(-0.28, 0.06, 0.42), (0.28, 0.06, 0.42)], 0.022, 6); s.tubo(GRAFITE, [(-0.36, 0.17, -0.42), (0.36, 0.17, -0.42)], 0.02, 6)
        with s.em(0, 0.78, 0.0, rx=0.62):
            s.torno(f"liso{cor}~.42", (0, -0.36, 0), [(0, 0), (0.17, 0), (0.31, 0.16), (0.33, 0.30), (0.31, 0.44), (0.20, 0.72), (0.215, 0.74), (0.19, 0.74), (0.18, 0.70), (0.28, 0.44), (0, 0.30)], 24); s.torno(GRAFITE, (0, -0.10, 0), [(0.325, 0), (0.355, 0.0), (0.355, 0.045), (0.325, 0.045)], 24)
        s.caixa(GRAFITE, (0.40, 0.50, 0.02), (0.20, 0.30, 0.30), 0.02); a = np.linspace(0, TAU, 18, endpoint=False); s.tubo(f"liso{cor}~.4", np.stack([np.full(18, -0.40), 0.72 + 0.20 * np.cos(a), 0.20 * np.sin(a)], 1), 0.013, 6, fecha=True)


def capacete(s, x, y, z, ry=0.0, cor="#f0b41e"):
    with s.em(x, y, z, ry, e=1.12):
        s.torno(f"liso{cor}~.28", (0, 0, 0), [(0.145, 0.0), (0.150, 0.008), (0.128, 0.018), (0.122, 0.06), (0.098, 0.115), (0.055, 0.146), (0, 0.155)], 22, raio=lambda a, h: 1 + 0.12 * np.clip(np.cos(a + PI / 2), -.35, 1) * (h < 0.03) + 0.10 * np.abs(np.sin(a)) * 0); s.almofada(f"liso{cor}~.28", (0, 0.062, 0), (0.035, 0.105, 0.24), (0.5, 0.6), 12, 6)


def tapume(s, x, z, ry=0.0, w=2.4, h=1.9, mat="osb#e6c79a", postes=True):
    n = max(1, round(w / 1.2))
    with s.em(x, 0, z, ry):
        for i in range(n):
            s.caixa(mat, (-w / 2 + w * (i + 0.5) / n, 0.04, 0), (w / n - 0.012, h - 0.04 - 0.03 * (i % 2), 0.022), 0.003)
        if postes:
            for i in range(n + 1):
                s.caixa("tabua#c9a272", (-w / 2 + w * i / n, 0, -0.045), (0.07, h + 0.05, 0.07), 0.005)


# ───────────────────────── palco e rua ─────────────────────────
def bandeirolas(s, a, b, n=14, queda=0.28, cores=("#e8b84a", "#2a5be0", "#3f8f5a", "#c8323c", "#f4f3ee"), t=0.17):
    """Varal de bandeirinhas entre dois pontos."""
    a, b = np.array(a, float), np.array(b, float); k = np.linspace(0, 1, n * 2 + 1); P = a + (b - a) * k[:, None]; P[:, 1] -= queda * 4 * k * (1 - k); s.tubo("liso#f4f3ee~.6", P, 0.005, 4, tampa=False); d = b - a; d[1] = 0; d /= np.linalg.norm(d)
    for i in range(n):
        p = P[2 * i + 1]; c = f"liso{cores[i % len(cores)]}~.7"; q = [p - d * t * .42, p + d * t * .42, p + d * t * .42 - (0, t * 1.15, 0), p - (0, t * .82, 0), p - d * t * .42 - (0, t * 1.15, 0)]; v = np.array(q); f = np.array([d[2], 0, -d[0]]) * 0.0025; s.peca(c, v - f, [[0, 3, 1], [1, 3, 2], [0, 4, 3]]); s.peca(c, v + f, [[0, 1, 3], [1, 2, 3], [0, 3, 4]])


def faixa_pano(s, chave, w, h, html, queda=0.05, dupla=True, ppm=220, brilho=0.0):
    """Faixa de pano esticada (centrada na origem local, frente +z), com leve barriga."""
    s.artes.setdefault(chave, dict(w=w, h=h, html=html, ppm=ppm)); u = np.linspace(0, 1, 19); L, UV = [], []
    for k in (0, 0.5, 1):
        L.append(np.stack([(u - .5) * w, (k - .5) * h - queda * 4 * u * (1 - u), 0.022 * np.sin(u * 11 + k * 2) + 0.012 * np.sin(u * 23)], 1)); UV.append(np.stack([u, np.full(19, 1 - k)], 1))
    P, UV = np.array(L), np.array(UV); s.grade("liso~.85", P, uv=UV, ang=80); s.p[-1].update(cam=255, arte=chave, cor=np.ones((len(s.p[-1]["v"]), 3)), bri=brilho)
    if dupla:
        s.grade("tecido#e9e2d2", P[:, ::-1] - (0, 0, 0.012), ang=80)


def mastro(s, x, z, h=2.6, tipo="campanha", ry=0.0, larg=1.05, alt=0.7, y=0, base=True):
    """Bandeira esticada ao vento."""
    with s.em(x, y, z, ry):
        if base:
            s.torno(GRAFITE, (0, 0, 0), [(0, 0), (0.18, 0), (0.18, 0.05), (0.04, 0.09), (0, 0.09)], 16)
        s.cil("liso#e9e7e1~.35", (0, 0.05, 0), 0.02, h, 0.014, 8); s.esfera(K.OURO, (0, h + 0.07, 0), 0.035, 10); s.artes.setdefault("bandeira_" + tipo, dict(w=0.9, h=0.63, html=Q.BANDEIRAS[tipo], ppm=230)); u = np.linspace(0, 1, 15); P, UV = [], []
        for k in np.linspace(0, 1, 5):
            P.append(np.stack([0.02 + u * larg * 0.95, h - alt + alt * k - 0.10 * u ** 2, 0.10 * np.sin(u * 8.5 + k * 1.1) * u], 1)); UV.append(np.stack([u, np.full(15, 1 - k)], 1))
        P, UV = np.array(P), np.array(UV)
        for q in (1, -1):
            s.grade("liso~.8", P if q > 0 else P[:, ::-1], uv=UV if q > 0 else UV[:, ::-1], ang=80); s.p[-1].update(cam=255, arte="bandeira_" + tipo, cor=np.ones((len(s.p[-1]["v"]), 3)))


def roda(s, x, y, z, r=0.33, l=0.20, lado=1, aro="liso#c3c8cd~.28*.8"):
    """Pneu com calota; `lado` = para onde a calota olha em z."""
    s.torno("liso#1a1b1e~.75", (x, y, z - l / 2), [(r * 0.62, 0), (r * 0.94, 0.0), (r, 0.03), (r, l - 0.03), (r * 0.94, l), (r * 0.62, l)], 26, "z"); zf = z + lado * (l / 2 - 0.035)
    with s.em(x, y, zf, 0 if lado > 0 else PI):
        s.torno(aro, (0, 0, 0), [(r * 0.64, 0.0), (r * 0.64, 0.022), (r * 0.54, 0.016), (r * 0.50, -0.02), (r * 0.18, 0.012), (r * 0.16, 0.03), (0, 0.034)], 22, "z")
        for i in range(6):
            a = i * TAU / 6; s.esfera("liso#5a6068~.4*.6", (r * 0.34 * math.cos(a), r * 0.34 * math.sin(a), 0.004), 0.018, 6)


def furgao(s, x, z, ry=0.0, cor="#f4f5f6", faixa="#c8323c", texto="AMBULÂNCIA", sub="UPA MUNICIPAL", luzes=True, comp=4.35, larg=1.78, alt=2.02, chave="amb", rodas=True):
    """Furgão (ambulância ou van de serviço), de frente para +x: casco contínuo, vidros, portas, rodas e giroflex."""
    L, y0 = comp, 0.30; zl = larg / 2; pint = f"liso{cor}~.14"
    # perfil da lataria: (posição, altura do teto naquele ponto, meia largura)
    P = [(-L / 2, alt * .70, .90), (-L / 2 + .03, alt * .93, .955), (-L / 2 + .12, alt * .985, .985), (-L / 2 + .5, alt, 1), (L * .16, alt, 1), (L * .215, alt * .985, 1), (L * .27, alt * .90, .985), (L * .345, alt * .70, .97), (L * .385, alt * .585, .965), (L * .44, alt * .535, .95), (L * .485, alt * .48, .92), (L / 2, alt * .39, .87)]
    px, ph, pw = (np.array(a) for a in zip(*P)); est = np.unique(np.concatenate([np.linspace(-L / 2, -L / 2 + .2, 5), np.linspace(-L / 2 + .3, L * .16, 6), np.linspace(L * .18, L / 2, 20)])); n = 30; a = np.arange(n) / n * TAU; q = lambda v, k: np.sign(v) * np.abs(v) ** k; anel = []
    topo = lambda xx: np.interp(xx, px, ph); meia = lambda xx: np.interp(xx, px, pw) * zl
    for xx in est:
        h, w = topo(xx) - y0, meia(xx); c, d = q(np.cos(a), .16), q(np.sin(a), .20); tomba = 1 - 0.07 * np.clip((d + 1) / 2, 0, 1) ** 3; anel.append(np.stack([np.full(n, xx), y0 + h * (d + 1) / 2, -w * c * tomba], 1))
    with s.em(x, 0, z, ry):
        G = np.array(anel); v = G.reshape(-1, 3); m = len(est); f = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(m - 1) for j in range(n)]; c0 = [j for j in range(n)]; c1 = [(m - 1) * n + j for j in range(n)]; tri = np.cross(v[f[40][1]] - v[f[40][0]], v[f[40][2]] - v[f[40][0]]); fora = tri @ (v[f[40]].mean(0) - np.array([v[f[40]].mean(0)[0], alt / 2, 0])) > 0
        f = f if fora else [k[::-1] for k in f]; nn = np.cross(v[c0[8]] - v[c0[0]], v[c0[16]] - v[c0[0]]); f.append(c0 if nn[0] < 0 else c0[::-1]); f.append(c1[::-1] if nn[0] < 0 else c1); s.peca(pint, v, f, ang=52, mapa=False)
        lado = lambda xx, yy: meia(xx) * (1 - 0.07 * np.clip((yy - y0) / (topo(xx) - y0), 0, 1) ** 3)
        def remendo(mat, pts, sg, fora_=0.004, **k):                           # painel colado na lateral
            r = [(xx, yy, sg * (lado(xx, yy) + fora_)) for xx, yy in pts]; r = r if sg > 0 else r[::-1]; s.quad(mat, *r, **k)
        for sg in (-1, 1):
            vid = "liso#16202a~.05"; remendo(vid, [(L * .178, alt * .56), (L * .335, alt * .56), (L * .262, alt * .885), (L * .178, alt * .90)], sg)
            for xa, xb in ((-L * .47, -L * .30), (-L * .27, -L * .02), (L * .0, L * .125)):
                remendo(vid if xa > -L * .1 else "liso#2a3a46~.08", [(xa, alt * .60), (xb, alt * .60), (xb, alt * .87), (xa, alt * .87)], sg)
            for mt, ya, yb in ((f"liso{faixa}~.3", .405, .50), ("liso#e8b84a~.35", .372, .395)):   # faixas pintadas, acompanhando a curva da lataria
                X = np.linspace(-L * .488, L * .435, 24); R = np.array([[(xx, alt * yy, sg * (lado(xx, alt * yy) + .003)) for xx in X] for yy in (ya, yb)]); s.grade(mt, R if sg > 0 else R[:, ::-1], ang=80)
            for xx in (-L * .285, L * .147, L * .005):                         # frestas das portas
                remendo("liso#5b626a~.7", [(xx, alt * .20), (xx + .010, alt * .20), (xx + .010, alt * .90), (xx, alt * .90)], sg, 0.0045)
            for xx in (L * .175, -L * .025):
                s.caixa(PRETO, (xx, alt * .52, sg * (zl + .012)), (0.15, 0.030, 0.026), 0.008)
            for xx in (-L * .30, L * .295):                                    # caixas de roda, pneus e para-choques
                k = 18; t = np.linspace(0, PI, k); arco = [(xx + .43 * math.cos(b), max(.30, .335 + .43 * math.sin(b))) for b in t]; pts = np.array([(px_, py_, sg * (lado(px_, py_) + .005)) for px_, py_ in arco]); cen = np.array([[xx, .30, sg * (lado(xx, .30) + .005)]]); vv = np.concatenate([cen, pts]); ff = [[0, i, i + 1] for i in range(1, k)]; s.peca("liso#0f1012~.8", vv, ff if sg > 0 else [r[::-1] for r in ff])
                if rodas:
                    roda(s, xx, .33, sg * (zl - .075), .33, .20, sg)
                else:                                                          # sem rodas, no cavalete de tijolo
                    for k in range(5):
                        s.caixa("tijolo#d98f6a", (xx, k * .062, sg * (zl - .16)), (.24 if k % 2 else .12, .060, .12 if k % 2 else .24), .005)
            s.caixa("liso#2a2c31~.6", (L * .02, .24, sg * (zl - .02)), (L * .40, .10, .06), 0.015)
            with s.em(L * .225, alt * .58, sg * (zl + .04), 0.35 * sg):
                s.almofada("liso#1b1c20~.35", (0, 0, sg * .08), (0.08, 0.27, 0.17), (0.4, 0.4), 12, 6)
            s.artes.setdefault(chave, dict(w=1.9, h=0.34, html=f'<div class="f c" style="background:{cor};color:{faixa};gap:3cqw">{Q.icone("cross", t=3.2, estilo="font-size:78cqh") if "AMB" in texto else ""}<div><div class="pb" style="font-size:{min(54, 640 / max(len(texto), 6)):.0f}cqh;line-height:1">{texto}</div><div class="b" style="font-size:26cqh;color:#2c2f36;margin-top:3cqh">{sub}</div></div></div>', ppm=250))
        for sg in (-1, 1):                                                     # nome na lateral, abaixo da faixa
            yy = alt * .285; zz = sg * (lado(-L * .06, yy) + .0045)
            with s.em(-L * .02, yy, zz, 0 if sg > 0 else PI):
                s.arte(chave, 1.42, 0.25)
        # para-brisa e capô
        def patch(mat, u0, u1, v0, v1, nu=6, nv=9, fora_=0.004):
            X = np.linspace(u0, u1, nu); V = np.linspace(v0, v1, nv); R = []
            for xx in X:
                h, w = topo(xx) - y0, meia(xx); R.append([(xx, topo(xx), -w * t) for t in V])
            R = np.array(R); du = np.gradient(R, axis=0); nr = np.stack([-du[..., 1], du[..., 0], np.zeros(du.shape[:2])], -1); nr /= np.linalg.norm(nr, axis=-1, keepdims=True); R = R + nr * fora_; s.grade(mat, R, ang=80); k = s.p[-1]
            if (k["n"][:, 1]).mean() < 0:
                k["t"] = k["t"][:, ::-1]; k["n"] = -k["n"]
        patch("liso#131c25~.05", L * .232, L * .372, -.80, .80)
        s.caixa("liso#24262b~.6", (L * .485, .28, 0), (.16, .26, larg * .90), 0.05); s.caixa("liso#24262b~.6", (-L / 2 + .02, .28, 0), (.14, .20, larg * .94), 0.04); s.caixa("liso#17181c~.5", (L * .494, .60, 0), (.05, .15, larg * .42), 0.02)
        for sg in (-1, 1):
            s.almofada("liso#24262b~.3", (L * .4925, .575, sg * larg * .315), (.08, .19, .36), (0.4, 0.45), 14, 6); s.almofada("liso#fff6e2~.08!.22", (L * .498, .595, sg * larg * .315), (.08, .15, .30), (0.4, 0.45), 14, 6); s.caixa("liso#c8202a~.2!.10", (-L / 2 + .012, .62, sg * larg * .42), (.03, .42, .09), 0.012); s.caixa("liso#ffb030~.2", (L * .47, .47, sg * larg * .36), (.06, .05, .16), 0.012)
        s.caixa("liso#fbfaf4~.5", (L / 2 + .028, .40, 0), (.012, .11, .36), 0.004)
        for zz in (0.0,):                                                      # portas traseiras
            s.caixa("liso#5b626a~.7", (-L / 2 - .001, .42, zz), (.008, alt * .62, .012), 0.002); s.caixa(PRETO, (-L / 2 - .012, .86, .10), (.03, .05, .13), 0.01)
            for sg in (-1, 1):
                s.caixa("liso#2a3a46~.08", (-L / 2 + .013, alt * .60, sg * larg * .215), (.012, alt * .25, larg * .30), 0.004)
        if luzes:
            s.caixa("liso#e9e7e1~.35", (L * .09, alt - .012, 0), (.26, .035, larg * .72), 0.012)
            for i, c in enumerate(("#ff3b30", "#ff3b30", "#f4f3ee", "#2a6cff", "#2a6cff")):
                s.almofada(f"liso{c}~.12!{.45 if i != 2 else .1}", (L * .09, alt + .015, (i - 2) * larg * .14), (.20, .10, larg * .135), (0.35, 0.4), 12, 6)
            s.almofada("liso#ff3b30~.12!.4", (-L * .44, alt - .01, 0), (.14, .08, larg * .5), (0.35, 0.4), 12, 6)
        s.caixa("liso#e2e5e8~.3", (-L * .20, alt - .015, 0), (.62, .07, .62), 0.03)


def sedan(s, x, z, ry=0.0, cor="#0f1013", aro="liso#e3b257~.24*1", placa="MEU·10%", chave="sedan"):
    """Carro de luxo de três volumes, de frente para +x: lataria e cabine contínuas, vidros escuros, cromados e rodas douradas."""
    pint, vid, y0, zl, n = f"liso{cor}~.09", "liso#1d2a38~.03", 0.25, 0.88, 40
    P = np.array([(-2.15, .68, .78), (-2.125, .79, .885), (-2.04, .86, .95), (-1.85, .885, .985), (-1.35, .885, 1), (-.4, .875, 1), (.5, .865, 1), (1.0, .85, 1), (1.4, .815, .985), (1.75, .765, .955), (1.98, .70, .905), (2.10, .62, .84), (2.15, .52, .76)])
    V = np.array([(-1.50, .84, .90), (-1.40, .90, .95), (-1.18, 1.06, .98), (-.92, 1.24, 1), (-.68, 1.345, 1), (-.35, 1.395, 1), (0, 1.405, 1), (.24, 1.385, 1), (.42, 1.335, 1), (.66, 1.19, .99), (.90, 1.02, .97), (1.08, .90, .94), (1.16, .84, .90)])
    q = lambda v, k: np.sign(v) * np.abs(v) ** k

    def superficie(T, base, larg, ec, ed, tomba):                              # ponto do casco: posição no comprimento e ângulo na volta (0 = lado +z, 90° = topo)
        def f(xx, a):
            xx, a = np.broadcast_arrays(np.asarray(xx, float), np.asarray(a, float)); top = np.interp(xx, T[:, 0], T[:, 1]); t = (q(np.sin(a), ed) + 1) / 2
            return np.stack([xx, base + (top - base) * t, np.interp(xx, T[:, 0], T[:, 2]) * larg * q(np.cos(a), ec) * tomba(t, base + (top - base) * t)], -1)
        return f
    corpo = superficie(P, y0, zl, .30, .36, lambda t, y: 1 - .09 * t ** 5 - .08 * (1 - t) ** 3); cabine = superficie(V, .74, .82, .34, .40, lambda t, y: 1 - .30 * np.clip((y - .80) / .60, 0, 1) ** 1.25)

    def casco(f, T, mat, m):
        xs = np.unique(np.concatenate([np.linspace(a, b, m) for a, b in zip(T[:-1, 0], T[1:, 0])])); a = np.arange(n) / n * TAU; G = f(xs[:, None], a[None]); v = G.reshape(-1, 3); k = len(xs); fs = [[i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n] for i in range(k - 1) for j in range(n)]
        s.peca(mat, v, [*fs, list(range(n)), [(k - 1) * n + j for j in range(n)][::-1]], ang=50)

    def pele(mat, f, X, A, fora_=0.005, sg=1):                                 # painel que acompanha o casco: X e A são grades de posição e ângulo
        G = f(X, A); d = 1e-3; nr = np.cross(f(X, A + d) - G, f(X + d, A) - G); nr /= np.maximum(np.linalg.norm(nr, axis=-1, keepdims=True), 1e-12); G = G + nr * fora_ * np.where((nr * (G - np.array([0, .6, 0]))).sum(-1, keepdims=True) > 0, 1, -1)
        if sg < 0:
            G = G * np.array([1, 1, -1])
        s.grade(mat, G, ang=80); k = s.p[-1]; return k

    def ang(T, base, ed, xx, yy):                                              # ângulo em que o casco passa por aquela altura
        top = np.interp(xx, T[:, 0], T[:, 1]); t = np.clip((yy - base) / (top - base), .5001, 1) * 2 - 1; return np.arcsin(np.clip(t, 0, 1) ** (1 / ed))
    with s.em(x, 0, z, ry):
        centro = (s.M @ np.array([0, .6, 0, 1]))[:3]; casco(corpo, P, pint, 4); casco(cabine, V, pint, 4); u = np.linspace(0, 1, 9)[None]; w = np.linspace(0, 1, 6)[:, None]
        def lateral(mat, xa, xb, xa2, xb2, ya, yb, sg, fora_=0.005):           # vidro lateral: base de xa a xb, topo de xa2 a xb2
            X = (xa + (xa2 - xa) * w) * (1 - u) + (xb + (xb2 - xb) * w) * u; pele(mat, cabine, X, ang(V, .74, .40, X, ya + (yb - ya) * w), fora_, sg); vira(s.p[-1], sg)

        def vira(k, sg):                                                       # face para fora
            c = k["n"].mean(0); alvo = k["v"].mean(0) - centro
            if c @ alvo < 0:
                k["t"] = k["t"][:, ::-1]; k["n"] = -k["n"]
        for sg in (-1, 1):
            lateral(vid, -.26, .80, -.26, .47, .925, 1.285, sg); lateral(vid, -1.06, -.32, -.80, -.32, .925, 1.285, sg); lateral(vid, -1.30, -1.12, -.90, -.86, .935, 1.23, sg)
        for a, b, abre in ((.47, 1.05, 36), (-1.40, -.80, 40)):               # para-brisa e vidro de trás, com o friso cromado em volta
            X, A = np.meshgrid(np.linspace(a, b, 9), np.radians(np.linspace(abre, 180 - abre, 13)), indexing="ij"); pele(vid, cabine, X, A, .005); vira(s.p[-1], 1); g_ = np.radians(abre); t_ = np.linspace(0, 1, 9)
            beira = np.concatenate([cabine(a + (b - a) * t_, np.full(9, g_)), cabine(np.full(9, b), g_ + (PI - 2 * g_) * t_)[1:], cabine(b + (a - b) * t_, np.full(9, PI - g_))[1:], cabine(np.full(9, a), PI - g_ - (PI - 2 * g_) * t_)[1:-1]]); s.tubo(CROMO, [tuple(p + np.array([0, .007, 0])) for p in beira], .0065, 5, fecha=True)
        alt = lambda xx, yy: ang(P, y0, .36, xx, yy)
        for sg in (-1, 1):
            X = np.linspace(-1.45, 1.10, 26); s.tubo(CROMO, [tuple(p * (1, 1, sg)) for p in cabine(X, ang(V, .74, .40, X, np.full(26, .905))) + np.array([0, 0, .006])], .009, 6)
            X = np.linspace(-1.98, 1.90, 28); s.tubo(CROMO, [tuple(p * (1, 1, sg)) for p in corpo(X, np.zeros(28)) + np.array([0, -.10, .004])], .010, 6)
            for xx in (-1.10, -.29, .82):                                      # frestas das portas
                X, A = np.meshgrid([xx, xx + .009], np.linspace(-.9, 1.12, 9), indexing="ij"); pele("liso#050506~.7", corpo, X, A, .003, sg); vira(s.p[-1], sg)
            for xx in (-.98, -.16):
                p = corpo(xx, .55); s.caixa(CROMO, (xx, p[1], sg * (p[2] + .016)), (.17, .022, .022), .008)
            for xx in (-1.36, 1.33):                                           # caixa de roda e roda dourada
                b = np.linspace(0, PI, 20); arco = np.stack([xx + .415 * np.cos(b), .335 + .415 * np.sin(b)], 1); pts = [(px_, py_, sg * (float(corpo(px_, float(np.arcsin(np.clip(abs(((py_ - y0) / (np.interp(px_, P[:, 0], P[:, 1]) - y0)) * 2 - 1), 0, .999) ** (1 / .36))) * (1 if (py_ - y0) / (np.interp(px_, P[:, 0], P[:, 1]) - y0) > .5 else -1))[2]) + .006)) for px_, py_ in arco]
                vv = np.array([(xx, .30, sg * (zl * .985))] + pts); ff = [[0, i, i + 1] for i in range(1, 20)]; s.peca("liso#060607~.85", vv, ff if sg > 0 else [r[::-1] for r in ff]); roda(s, xx, .335, sg * (zl - .085), .335, .22, sg, aro)
            s.caixa("liso#141518~.5", (0, .21, sg * (zl - .035)), (2.05, .10, .06), .015)
            with s.em(.80, .97, sg * (zl - .01), .25 * sg):                    # retrovisor
                s.almofada(pint, (0, 0, sg * .07), (.12, .13, .21), (.45, .45), 14, 7)
            s.almofada("liso#1a1c20~.12", (2.035, .640, sg * .585), (.15, .115, .40), (.4, .45), 16, 6); s.almofada("liso#fff3da~.06!.12", (2.062, .640, sg * .60), (.12, .052, .30), (.4, .45), 16, 6); s.almofada("liso#c4161f~.12!.22", (-2.115, .70, sg * .60), (.07, .10, .40), (.35, .4), 16, 6)
            s.tubo(CROMO, [(1.72, .74, sg * .70), (1.72, 1.04, sg * .70)], .007, 6); s.esfera(K.OURO, (1.72, 1.05, sg * .70), .014, 8)      # bandeirinhas, como carro de chefe de Estado
            s.artes.setdefault(chave + "_flamula", dict(w=.30, h=.17, html='<div class="f c pb" style="background:#1f7a46;color:#ffd84a;font-size:62cqh">10%</div>', ppm=260))
            for giro in (0, PI):
                with s.em(1.72 - .155, .945, sg * .70 + (.002 if giro == 0 else -.002), giro):
                    s.arte(chave + "_flamula", .30, .17)
        s.caixa(CROMO, (2.125, .40, 0), (.07, .25, .60), .03); s.caixa("liso#08090b~.4", (2.145, .422, 0), (.045, .205, .545), .018)
        for i in range(9):
            s.caixa(CROMO, (2.166, .43, -.24 + i * .06), (.010, .19, .010), .003)
        s.caixa("liso#17181b~.35", (2.09, .24, 0), (.14, .13, 1.45), .04); s.caixa("liso#17181b~.35", (-2.09, .26, 0), (.12, .15, 1.5), .04); s.caixa(CROMO, (-2.135, .60, 0), (.018, .03, .62), .006)
        s.artes.setdefault(chave, dict(w=.42, h=.14, html=f'<div class="f c col" style="background:#f7f7f2;color:#12131a"><div style="width:100%;height:24cqh;background:#20409a;flex:none"></div><div class="pb" style="flex:1;font-size:min(56cqh,{118 / max(len(placa), 6):.1f}cqw);line-height:1.25;white-space:nowrap">{placa}</div></div>', ppm=420))
        for xx, yy, giro in ((2.172, .30, PI / 2), (-2.158, .49, -PI / 2)):
            with s.em(xx, yy, 0, giro):
                s.arte(chave, .42, .14)
    return s


def saco(s, x, y, z, ry=0.0, texto="CIMENTO", cor="#d9cdb4", faixa="#3f8f5a", sub="CP II · 50 kg"):
    """Saco de cimento deitado (marca inventada)."""
    with s.em(x, y, z, ry):
        s.almofada(f"liso{cor}~.85", (0, 0, 0), (0.66, 0.15, 0.42), (0.30, 0.55), 20, 8)
        with s.em(0, 0.1515, 0, rx=-PI / 2):
            s.arte(f"saco_{texto[:6].lower()}", 0.40, 0.24, f'<div class="f c col" style="background:{faixa};color:#fff"><div class="pb" style="font-size:27cqh;line-height:1.1">{texto}</div><div style="font-weight:700;font-size:15cqh">{sub}</div></div>', ppm=300)
    return s


def balanca_justica(s, x, y, z, ry=0.0, e=1.0, torta=0.10):
    """Balança da justiça em latão; `torta` inclina o travessão."""
    with s.em(x, y, z, ry, e=e):
        s.torno(K.OURO, (0, 0, 0), [(0, 0), (0.13, 0), (0.135, 0.015), (0.10, 0.035), (0.035, 0.05), (0.018, 0.09), (0.014, 0.28), (0.022, 0.30), (0.014, 0.32), (0.012, 0.50), (0.024, 0.52), (0.016, 0.56), (0, 0.585)], 22)
        with s.em(0, 0.525, 0, rz=torta):
            s.tubo(K.OURO, K.curva([(-0.24, 0.0, 0), (-0.12, 0.022, 0), (0, 0.0, 0), (0.12, 0.022, 0), (0.24, 0.0, 0)], 14), 0.008, 8)
        for q in (-1, 1):
            px, py = q * 0.24 * math.cos(torta), 0.525 + q * 0.24 * math.sin(torta)
            for k in range(3):
                a = k * TAU / 3 + 0.5; s.tubo(K.LATAO, [(px, py, 0), (px + 0.075 * math.cos(a), py - 0.24, 0.075 * math.sin(a))], 0.0022, 4, tampa=False)
            s.torno(K.OURO, (px, py - 0.265, 0), [(0, 0), (0.05, 0.004), (0.082, 0.026), (0.080, 0.028), (0.048, 0.009), (0, 0.006)], 20)


def fichario(s, x, z, ry=0.0, col=5, lin=6, mat="nogueira", aberto=None, cor="#efe6cf"):
    """Fichário de gavetinhas (registro em fichas de papel)."""
    with s.em(x, 0, z, ry):
        w, h, d = col * 0.27 + 0.10, lin * 0.19 + 0.34, 0.46; s.caixa(mat, (0, 0, 0), (w, 0.12, d - 0.04), 0.006); s.caixa(mat, (0, 0.12, 0), (w, h - 0.12, d), 0.010); s.caixa(mat, (0, h, 0.01), (w + 0.05, 0.035, d + 0.05), 0.010)
        for i in range(col):
            for j in range(lin):
                gx, gy = (i - (col - 1) / 2) * 0.27, 0.19 + j * 0.19; ab = 0.24 if aberto == (i, j) else 0.0
                if ab:
                    s.caixa(mat, (gx, gy + 0.01, d / 2 + ab / 2), (0.235, 0.13, ab), 0.004); s.caixa(f"liso{cor}~.8", (gx, gy + 0.10, d / 2 + ab / 2 - 0.02), (0.205, 0.075, ab - 0.05), 0.002)
                s.caixa(mat, (gx, gy, d / 2 + ab + 0.008), (0.255, 0.175, 0.018), 0.006); s.caixa(f"liso{cor}~.8", (gx, gy + 0.085, d / 2 + ab + 0.0185), (0.11, 0.055, 0.003), 0.001); s.esfera(K.LATAO, (gx, gy + 0.045, d / 2 + ab + 0.026), 0.013, 8)


def colunas_mapa(s, y, cen, w, h, vals, cores, tam=0.15, esc=0.022, chave="cm"):
    """Barras de verdade sobre um mapa na mesa: `cen` em % do desenho (w × h, em metros); valor no topo."""
    for i, ((cx, cz), v, c) in enumerate(zip(cen, vals, cores)):
        px, pz, a = (cx / 100 - 0.5) * w, (cz / 100 - 0.5) * h, v * esc; s.caixa(f"liso{c}~.3", (px, y, pz), (tam, a, tam), 0.008)
        with s.em(px, y + a + 0.0015, pz, rx=-math.pi / 2):
            s.arte(f"{chave}{i}", tam * 0.86, tam * 0.86, f'<div class="f c pb" style="background:{c};color:#fff;font-size:{58 if len(str(v)) < 3 else 42}cqh">{v}</div>', ppm=520)


def palete(s, x, z, ry=0.0, w=1.15, d=0.95, y=0.0):
    with s.em(x, y, z, ry):
        for q in (-1, 0, 1):
            s.caixa("tabua#d9b98a", (0, 0, q * (d / 2 - 0.05)), (w, 0.09, 0.09), 0.004)
        for i in range(6):
            s.caixa("tabua#d9b98a", (-w / 2 + 0.08 + i * (w - 0.16) / 5, 0.09, 0), (0.13, 0.022, d), 0.003)


def carga(s, x, z, ry=0.0, nx=3, nz=2, ny=3, t=(0.38, 0.30, 0.44), cor="papelao", rot="INSUMOS", faixa=None, y=0.0, falta=0):
    """Palete com caixas empilhadas; `falta` tira caixas do topo."""
    w, d = nx * t[0], nz * t[2]; palete(s, x, z, ry, w + 0.04, d + 0.04, y); n = 0
    with s.em(x, y + 0.114, z, ry):
        for j in range(ny):
            for k in range(nz):
                for i in range(nx):
                    n += 1
                    if n > nx * nz * ny - falta:
                        continue
                    px, pz = (i - (nx - 1) / 2) * t[0], (k - (nz - 1) / 2) * t[2]; s.caixa(cor, (px, j * t[1], pz), (t[0] - 0.006, t[1] - 0.003, t[2] - 0.006), 0.008, mapa=False)
                    if faixa:
                        s.caixa(f"liso{faixa}~.5", (px, j * t[1] + t[1] * 0.34, pz), (t[0] - 0.003, t[1] * 0.30, t[2] - 0.003), 0.004, sem="tb")
                    if k == nz - 1 and (i + j) % 2 == 0:
                        with s.em(px, j * t[1] + t[1] * 0.5, pz + t[2] / 2 + 0.0005):
                            s.arte("carga_" + rot[:10], t[0] * 0.62, t[1] * 0.34, Q.rotulo(rot, True), ppm=330)


def empilhadeira(s, x, z, ry=0.0, cor="#e8a81c", garfo=0.12):
    """Empilhadeira elétrica, garfos para +x."""
    a, pt = f"liso{cor}~.35", "liso#23262d~.5"
    with s.em(x, 0, z, ry):
        s.caixa(a, (-0.18, 0.16, 0), (1.42, 0.46, 0.92), 0.06); s.almofada(a, (-0.78, 0.40, 0), (0.62, 0.66, 0.92), (0.3, 0.4), 18, 8); s.caixa(pt, (-0.10, 0.62, 0), (0.62, 0.05, 0.80), 0.01); s.almofada("couro#1f2126~.5", (-0.36, 0.66, 0), (0.50, 0.16, 0.52), (0.35, 0.6), 16, 6); s.almofada("couro#1f2126~.5", (-0.60, 0.74, 0), (0.15, 0.46, 0.50), (0.35, 0.6), 16, 6)
        for q in (-1, 1):
            for px, r in ((0.42, 0.22), (-0.76, 0.18)):
                s.torno(pt, (px, r, q * 0.40 - 0.09), [(0, 0), (r * 0.6, 0), (r, 0.02), (r, 0.16), (r * 0.6, 0.18), (0, 0.18)], 20, eixo="z"); s.torno("liso#d8dce0~.4", (px, r, q * 0.50 - (0.0 if q > 0 else 0.0) - 0.006), [(0, 0), (r * 0.5, 0), (r * 0.5, 0.012), (0, 0.012)], 14, eixo="z")
            s.tubo(pt, [(0.34, 0.60, q * 0.40), (0.24, 1.95, q * 0.40), (-0.80, 1.98, q * 0.40), (-0.92, 0.95, q * 0.40)], 0.028, 8, 0.10)
            s.caixa("liso#3a3d45~.4*.4", (0.66, 0.10, q * 0.26), (0.07, 1.98, 0.08), 0.008); s.caixa("liso#8d939b~.35*.8", (1.12, garfo, q * 0.20), (0.92, 0.035, 0.10), 0.008); s.caixa("liso#8d939b~.35*.8", (0.71, garfo, q * 0.20), (0.035, 0.46, 0.10), 0.006)
        for i in range(5):
            s.caixa(pt, (-0.72 + i * 0.22, 1.965, 0), (0.05, 0.03, 0.80), 0.006)
        s.caixa("liso#3a3d45~.4*.4", (0.66, 1.94, 0), (0.07, 0.08, 0.60), 0.008); s.caixa("liso#3a3d45~.4*.4", (0.70, garfo + 0.22, 0), (0.03, 0.10, 0.62), 0.006); s.tubo(pt, [(0.22, 0.64, 0), (0.06, 0.98, 0)], 0.022, 8); s.torno(pt, (0.05, 0.98, 0), [(0.13, 0), (0.15, 0.012), (0.13, 0.024), (0.12, 0.012), (0.13, 0)], 20); s.cil("liso#ff9a2a!.35", (-0.78, 2.0, 0.24), 0.05, 0.09, seg=14)


def porta_paletes(s, x, z, ry=0.0, vaos=3, vao=1.75, d=0.95, niveis=(0.0, 0.98, 1.92), h=2.62, cargas=None):
    """Estante de paletes até o teto; `cargas(s, i, j)` desenha a carga do vão i no nível j (origem no centro do vão, no piso do nível)."""
    az, lj, w = "liso#2a5be0~.42*.2", "liso#e2701c~.42*.2", vaos * vao
    with s.em(x, 0, z, ry):
        for i in range(vaos + 1):
            px = -w / 2 + i * vao
            for q in (-1, 1):
                s.caixa(az, (px, 0, q * (d / 2 - 0.04)), (0.075, h, 0.07), 0.006); s.caixa(az, (px, 0, q * (d / 2 - 0.04)), (0.14, 0.012, 0.13), 0.002)
            for k in range(4):
                y0, y1 = 0.12 + k * h * 0.235, 0.12 + (k + 1) * h * 0.235; q = 1 if k % 2 else -1; s.tubo(az, [(px, y0, -q * (d / 2 - 0.06)), (px, y1, q * (d / 2 - 0.06))], 0.014, 5)
        for j, y in enumerate(niveis):
            for i in range(vaos):
                px = -w / 2 + (i + 0.5) * vao
                if y > 0:
                    for q in (-1, 1):
                        s.caixa(lj, (px, y - 0.10, q * (d / 2 - 0.04)), (vao - 0.075, 0.10, 0.05), 0.006)
                    s.caixa("tabua#d9b98a", (px, y, 0), (vao - 0.09, 0.022, d - 0.05), 0.003)
                if cargas:
                    with s.em(px, y + (0.022 if y > 0 else 0), 0):
                        cargas(s, i, j)


def conteiner(s, x, z, ry=0.0, w=2.6, d=1.8, h=2.25, cor="#2f7f6a", titulo="ENGENHARIA", sub="volto já"):
    """Contêiner-escritório de obra, com porta, janela e placa."""
    m = f"liso{cor}~.45*.15"
    with s.em(x, 0, z, ry):
        s.caixa("liso#2c2f36~.6", (0, 0, 0), (w - 0.06, 0.12, d - 0.06), 0.006); s.caixa(m, (0, 0.10, 0), (w, h - 0.10, d), 0.02); s.caixa(m, (0, h, 0), (w + 0.05, 0.05, d + 0.05), 0.012)
        for i in range(int(w / 0.13)):
            px = -w / 2 + 0.09 + i * 0.13
            if not (-w / 2 + 0.18 < px < -w / 2 + 1.0 or 0.10 < px < w / 2 - 0.22):
                s.caixa(m, (px, 0.18, d / 2 + 0.008), (0.06, h - 0.30, 0.022), 0.006, mapa=False)
        for i in range(int(d / 0.13)):
            pz = -d / 2 + 0.09 + i * 0.13; s.caixa(m, (w / 2 + 0.008, 0.18, pz), (0.022, h - 0.30, 0.06), 0.006, mapa=False)
        px = -w / 2 + 0.60; s.caixa("liso#e9e7e1~.4", (px, 0.13, d / 2 + 0.012), (0.74, 1.90, 0.03), 0.008); s.caixa("liso#4f7f94~.12", (px, 1.25, d / 2 + 0.029), (0.40, 0.52, 0.006), 0.002); s.caixa(K.CROMO, (px + 0.29, 0.98, d / 2 + 0.045), (0.03, 0.12, 0.03), 0.005)
        px, ww = w / 2 - 0.68, 0.84; s.caixa("liso#e9e7e1~.4", (px, 1.02, d / 2 + 0.012), (ww, 0.72, 0.03), 0.008); s.caixa("liso#c9a766~.2!.045", (px, 1.07, d / 2 + 0.029), (ww - 0.10, 0.62, 0.006), 0.002)
        for i in range(5):
            s.caixa("liso#e9e7e1~.4", (px, 1.14 + i * 0.11, d / 2 + 0.036), (ww - 0.10, 0.012, 0.012), 0.002)
        with s.em(px, 1.95, d / 2 + 0.025):
            s.arte("cont", 1.05, 0.24, Q.placa(titulo, "#23262d", sub), ppm=330)


def cavaletes(s, x, z, ry=0.0, w=1.7, d=0.85, h=0.78):
    """Mesa de obra: chapa de OSB sobre dois cavaletes."""
    with s.em(x, 0, z, ry):
        s.caixa("osb#e6c79a", (0, h, 0), (w, 0.022, d), 0.003)
        for q in (-1, 1):
            s.caixa("tabua#c9a272", (q * (w / 2 - 0.28), h - 0.07, 0), (0.07, 0.07, d - 0.06), 0.004)
            for k in (-1, 1):
                for r in (-1, 1):
                    s.tubo("tabua#c9a272", [(q * (w / 2 - 0.28), h - 0.05, r * (d / 2 - 0.14)), (q * (w / 2 - 0.28) + k * 0.20, 0.0, r * (d / 2 - 0.10))], 0.022, 5)


def mini_van(s, x, y, z, ry=0.0, cor="#f4f5f7", faixa="#c0397a", pronta=True):
    """Miniatura de unidade móvel sobre base de madeira (frente em +x)."""
    c, v = f"liso{cor}~.35", "liso#2f4a5a~.12"
    with s.em(x, y, z, ry):
        s.caixa("nogueira", (0, 0, 0), (0.44, 0.022, 0.21), 0.006); y0 = 0.055
        if not pronta:
            for q in (-1, 1):
                s.caixa("tijolo", (q * 0.13, 0.022, 0), (0.05, 0.035, 0.12), 0.003, mapa=False)
        s.caixa(c, (-0.03, y0, 0), (0.33, 0.145, 0.145), 0.016, mapa=False); s.caixa(c, (0.145, y0, 0), (0.085, 0.085, 0.140), 0.016, mapa=False)
        if pronta:
            s.caixa(v, (0.121, y0 + 0.078, 0), (0.05, 0.052, 0.128), 0.010); s.caixa(f"liso{faixa}~.4", (-0.03, y0 + 0.035, 0), (0.331, 0.024, 0.1465), 0.004, sem="tb")
            for q in (-1, 1):
                s.caixa(v, (-0.05, y0 + 0.082, q * 0.0725), (0.19, 0.036, 0.003), 0.001); s.caixa(f"liso{faixa}~.4", (-0.11, y0 + 0.066, q * 0.0735), (0.012, 0.045, 0.003), 0.001); s.caixa(f"liso{faixa}~.4", (-0.11, y0 + 0.0825, q * 0.0735), (0.045, 0.012, 0.003), 0.001)
            s.caixa("liso#ffd98a!.4", (0.187, y0 + 0.03, 0), (0.004, 0.018, 0.11), 0.001)
        for px in (0.105, -0.115):
            for q in (-1, 1):
                if pronta:
                    s.cil(PRETO, (px, y0 - 0.002, q * 0.066 - 0.0125), 0.031, 0.025, seg=14, eixo="z")


def imprensa(s, x, y, z, ry=0.0, n=7, larg=0.62, semente=3, ini=0):
    """Ramalhete de microfones de emissoras (fictícias), virado para quem fala (−z)."""
    g = np.random.default_rng(semente); nomes = [("TV 1", "#2a5be0"), ("RÁDIO", "#c8323c"), ("CANAL 9", "#e2701c"), ("JORNAL", "#2c2f36"), ("BLOG", "#6a4fa8"), ("TV+", "#17a493"), ("FM", "#e0a83a"), ("NEWS", "#3f8f5a"), ("AO VIVO", "#b3261e")]
    with s.em(x, y, z, ry):
        for i in range(n):
            t, c = nomes[(i + ini) % len(nomes)]; px = (i - (n - 1) / 2) * larg / max(n - 1, 1); h = 0.20 + 0.07 * (i % 3) + 0.02 * g.random(); s.tubo(GRAFITE, [(px * 0.62, 0, 0.09 - 0.05 * (i % 2)), (px, h * 0.6, 0.05), (px, h, -0.02)], 0.009, 6)
            with s.em(px, h - 0.045, -0.012, 0.12 * (i - n / 2) / n, 0.32):
                s.caixa(f"liso{c}~.4", (0, 0, 0), (0.066, 0.05, 0.066), 0.008); s.esfera(f"tecido{c}", (0, 0.082, 0), 0.030, 12, 1.15)
                with s.em(0, 0.025, 0.0335):
                    s.arte("im_" + t, 0.056, 0.036, Q.texto_simples(t, c, "#ffffff", tam=f"min(62cqh,{118 / max(len(t), 4):.1f}cqw)"), ppm=500)


def guarda_volumes(s, x, z, ry=0.0, w=1.7, d=0.95, h=0.62, cor="papelao", rot="INSUMOS"):
    """Pilha baixa de caixas sobre palete, com o topo plano em `h`: serve de banco (ou de cama, no fim do turno)."""
    palete(s, x, z, ry, w + 0.04, d + 0.04); n, m = round(w / 0.42), round(d / 0.46); c = (h - 0.114) / 2
    with s.em(x, 0.114, z, ry):
        for j in range(2):
            for i in range(n):
                for k in range(m):
                    px, pz = (i + 0.5) * w / n - w / 2, (k + 0.5) * d / m - d / 2; s.caixa(cor, (px, j * c, pz), (w / n - 0.006, c - 0.003, d / m - 0.006), 0.008, mapa=False)
                    if k == m - 1 and (i + j) % 2 == 0:
                        with s.em(px, (j + 0.5) * c, pz + d / m / 2 - 0.0025):
                            s.arte("carga_" + rot[:10], w / n * 0.62, c * 0.40, Q.rotulo(rot, True), ppm=330)


def virus(s, x, y, z, r=0.16, cor="#c8323c", ponta="#ff9a4a", n=34):
    """Modelo didático de vírus (fictício), com pinos."""
    s.esfera(f"liso{cor}~.35", (x, y, z), r, 22)
    for i in range(n):
        k = 1 - 2 * (i + 0.5) / n; a = i * 2.39996; h = math.sqrt(1 - k * k); d = np.array([h * math.cos(a), k, h * math.sin(a)]); p = np.array([x, y, z]); s.tubo(f"liso{cor}~.4", [p + d * r * 0.95, p + d * r * 1.27], 0.012 * r / 0.16, 5, tampa=False); q = p + d * r * 1.31; s.esfera(f"liso{ponta}~.35", tuple(q), 0.030 * r / 0.16, 8)


def tesourao(s, e=1.0, aberta=0.30):
    """Tesoura gigante de parede (plano xy, sai em +z)."""
    with s.em(e=e):
        for q in (-1, 1):
            with s.em(0, 0, 0.035 + 0.016 * q, rz=q * aberta):
                s.prisma("escovado#d3d8dd~.22", [(-0.055, -0.10), (0.055, -0.10), (0.060, 0.20), (0.035, 0.62), (0.0, 0.86), (-0.035, 0.62), (-0.060, 0.20)], 0.014, plano="xy", r=0.004); s.caixa("liso#c8323c~.35", (0.0, -0.36, 0.007), (0.075, 0.30, 0.03), 0.012)
                a = np.linspace(0, TAU, 24, endpoint=False); s.tubo("liso#c8323c~.35", np.stack([-q * 0.06 + 0.115 * np.cos(a), -0.47 + 0.145 * np.sin(a), np.full(24, 0.007)], 1), 0.030, 8, fecha=True)
        s.torno(K.LATAO, (0, 0, 0.055), [(0, 0), (0.040, 0), (0.040, 0.012), (0.026, 0.022), (0, 0.024)], 18, eixo="z")


def cofrinho(s, x, y, z, ry=0.0, e=1.0, cor="#e79aa6"):
    """Porquinho de guardar moedas (frente em +x)."""
    c = f"liso{cor}~.28"
    with s.em(x, y, z, ry, e=e):
        s.almofada(c, (0, 0.07, 0), (0.40, 0.30, 0.30), (0.95, 0.95), 28, 16); s.cil(c, (0.185, 0.215, 0), 0.055, 0.06, 0.050, 18, "x"); s.caixa("liso#4a2a30~.6", (-0.01, 0.366, 0), (0.09, 0.006, 0.016), 0.001)
        for q in (-1, 1):
            s.cil("liso#8a4a56~.5", (0.243, 0.215, q * 0.018), 0.009, 0.004, seg=10, eixo="x"); s.esfera("liso#1c1a1d~.15", (0.155, 0.285, q * 0.085), 0.014, 10)
            with s.em(0.09, 0.325, q * 0.085, rx=q * 0.35, rz=-0.25):
                s.almofada(c, (0, 0, 0), (0.075, 0.085, 0.028), (0.7, 0.8), 14, 8)
            for px in (-0.10, 0.10):
                s.cil(c, (px, 0, q * 0.085), 0.036, 0.11, 0.042, 14)
        s.tubo(c, [(-0.19 - 0.012 * k, 0.22 + 0.022 * math.sin(k * 1.4), 0.022 * math.cos(k * 1.4)) for k in range(7)], 0.008, 6)


def calculadora(s, x, y, z, ry=0.0, e=1.0, fita=None, visor="−0,45%"):
    """Calculadora de mesa com bobina; `fita`: caminho [(x, y, z), …] do papel que sai dela (coordenadas da peça)."""
    with s.em(x, y, z, ry, e=e):
        s.caixa("liso#e3dfd3~.5", (0, 0, 0), (0.24, 0.035, 0.32), 0.010)
        with s.em(0, 0.035, 0.02, rx=0.16):
            s.caixa("liso#e3dfd3~.5", (0, -0.022, 0), (0.236, 0.045, 0.27), 0.010); s.caixa("liso#26302a~.3", (0.0, 0.020, -0.092), (0.20, 0.010, 0.055), 0.004)
            with s.em(0, 0.0308, -0.092, rx=-PI / 2):
                s.arte("visor_" + visor[:5], 0.185, 0.044, Q.texto_simples(visor, "#12301f", "#7dffb0", "mono b"), brilho=0.25, ppm=900)
            for i in range(5):
                for j in range(5):
                    s.caixa(("liso#f7f5ee~.45", "liso#f7f5ee~.45", "liso#f7f5ee~.45", "liso#5b6670~.45", "liso#c8323c~.45")[i] if (i, j) != (4, 4) else "liso#3f8f5a~.45", (-0.084 + i * 0.042, 0.022, -0.040 + j * 0.037), (0.033, 0.012, 0.028), 0.004)
        s.cil("liso#fbfaf5~.7", (-0.05, 0.085, -0.135), 0.042, 0.10, seg=20, eixo="x"); s.caixa("liso#c9c4b6~.5", (0, 0.03, -0.125), (0.13, 0.05, 0.05), 0.006)
        for q in (-1, 1):
            s.caixa("liso#c9c4b6~.5", (q * 0.060, 0.03, -0.135), (0.008, 0.075, 0.05), 0.003)
        if fita:
            P_ = curva(fita, 56); P_[:, 1] = np.maximum(P_[:, 1], min(q[1] for q in fita)); w = 0.045; d = np.gradient(P_, axis=0); l = [np.array([1.0, 0, 0])]
            for i in range(1, len(d)):                                          # a largura acompanha a curva sem torcer
                v = np.array([-d[i, 2], 0, d[i, 0]]); n = np.linalg.norm(v); v = v / n if n > 0.35 * np.linalg.norm(d[i]) else l[-1]; l.append(v if v @ l[-1] > 0 else -v)
            l = np.array(l)
            for q in (1, -1):
                s.grade("liso#fbfaf5~.75", np.stack([P_ - l * w, P_ + l * w], 0)[::q] + (0, 0.0012 * q, 0), ang=80)


def arco(s, mat, cx, cz, r0, r1, a0, a1, y0, y1, n=14, mapa=False):
    """Peça curva em planta: do raio r0 ao r1, do ângulo a0 ao a1 (0 = +x, cresce para +z)."""
    a = np.linspace(a0, a1, n + 1); c, d = np.cos(a), np.sin(a); f = lambda r, y: np.stack([cx + r * c, np.full(n + 1, y), cz + r * d], 1)
    A, B, C, D = f(r1, y0), f(r1, y1), f(r0, y1), f(r0, y0)
    for p, q in ((A, B), (B, C), (C, D)):
        s.grade(mat, np.stack([p, q], 0)[::-1], ang=30, mapa=mapa)
    for i in (0, n):
        s.quad(mat, *([A[i], B[i], C[i], D[i]] if i else [D[i], C[i], B[i], A[i]]))


def poltrona_plenario(s, x, z, ry=0.0, cor="couro#3a2a1c~.42", mat=K.GRAFITE):
    """Poltrona giratória simples, para as salas com muitos lugares."""
    with s.em(x, 0, z, ry):
        s.cil(mat, (0, 0, 0), 0.24, 0.03, 0.20, 16); s.cil(K.CROMO, (0, 0.03, 0), 0.035, 0.32, seg=10, oco=False); s.almofada(cor, (0, 0.35, 0.02), (0.54, 0.14, 0.52), (0.35, 0.6), 14, 6)
        with s.em(0, 0.42, -0.23, rx=-0.12):
            s.almofada(cor, (0, 0, 0), (0.52, 0.62, 0.13), (0.45, 0.45), 14, 7)
        for q in (-1, 1):
            s.almofada(cor, (q * 0.27, 0.42, -0.02), (0.09, 0.20, 0.40), (0.4, 0.6), 10, 5)


def fileira(s, cx, cz, r, a0, a1, n, mat="nogueira", cor="couro#3a2a1c~.42", friso=K.OURO, carpete=None, nivel=0.0, mic=True):
    """Fila curva de bancadas de plenário, com poltronas; todos olham para (cx, cz). Devolve [(x, z, giro)] dos lugares."""
    if nivel:
        arco(s, carpete, cx, cz, r - 0.16, r + 1.12, a0 - 0.02, a1 + 0.02, 0.0, nivel, 12, True)
    with s.em(0, nivel, 0):
        arco(s, mat, cx, cz, r, r + 0.045, a0, a1, 0.0, 0.70, 14); arco(s, mat, cx, cz, r - 0.03, r + 0.46, a0 - 0.006, a1 + 0.006, 0.70, 0.74, 14); arco(s, friso, cx, cz, r - 0.034, r - 0.030, a0, a1, 0.712, 0.726, 14); arco(s, mat, cx, cz, r + 0.0, r + 0.05, a0, a1, 0.74, 0.84, 14)
        for a in (a0, a1):
            with s.em(cx + (r + 0.22) * math.cos(a), 0, cz + (r + 0.22) * math.sin(a), -a):
                s.caixa(mat, (0, 0, 0), (0.44, 0.70, 0.035), 0.006)
        out = []
        for i in range(n):
            a = a0 + (a1 - a0) * (i + 0.5) / n; c, d = math.cos(a), math.sin(a); g = math.atan2(-c, -d); poltrona_plenario(s, cx + (r + 0.82) * c, cz + (r + 0.82) * d, g, cor); out.append((cx + (r + 0.80) * c, cz + (r + 0.80) * d, g))
            if mic:
                microfone(s, cx + (r + 0.16) * c, 0.74, cz + (r + 0.16) * d, g, 0.26, i % 3 != 1)
            with s.em(cx + (r + 0.30) * c, 0.742, cz + (r + 0.30) * d, g + PI):
                s.caixa("liso#fbfaf5~.8", (0, 0, 0), (0.17, 0.003, 0.24), 0.001) if i % 2 else s.caixa("liso#1c2333~.3", (0, 0, 0), (0.22, 0.010, 0.16), 0.003)
    return out


# ───────────────────────── campanha, praça e palácio ─────────────────────────
def sacola(s, x, y, z, ry=0.0, cor="#6a4fa8", texto="BARÃO", e=1.0, cheia=True):
    """Sacola de papel com alças de cordão."""
    c = f"liso{cor}~.55"
    with s.em(x, y, z, ry, e=e):
        w, h, d = 0.30, 0.38, 0.15; s.caixa(c, (0, 0, 0), (w, h, d), 0.004, mapa=False, sem="t")
        for q in (-1, 1):
            s.tubo(K.OURO, curva([(-0.07, h - 0.01, q * d / 2), (-0.055, h + 0.10, q * d * 0.36), (0.055, h + 0.10, q * d * 0.36), (0.07, h - 0.01, q * d / 2)], 10), 0.005, 5)
        if cheia:
            for i in range(5):
                with s.em(-0.10 + i * 0.05, h - 0.06, 0.02 * (-1) ** i, 0.5 * i, 0.3, 0.35 * (i - 2)):
                    s.caixa("liso#f6f1e2~.8", (0, 0, 0), (0.10, 0.12, 0.012), 0.004)
        else:
            s.caixa("liso#1c1a1d~.8", (0, h - 0.02, 0), (w - 0.01, 0.004, d - 0.01), 0.001)
        with s.em(0, h * 0.52, d / 2 + 0.0012):
            s.arte("sac_" + texto, 0.24, 0.17, f'<div class="f c pd" style="background:{cor};color:#ffe9a8;font-size:{min(56, 185 / max(len(texto), 3)):.0f}cqh">{texto}</div>', ppm=360)


def baloes(s, x, z, h=2.1, n=9, cores=("#e8b84a", "#2a5be0", "#3f8f5a", "#c8323c", "#f4f3ee"), semente=2, y=0.0):
    """Cacho de balões preso num peso."""
    g = np.random.default_rng(semente); s.caixa("liso#2c2f36~.4", (x, y, z), (0.14, 0.09, 0.14), 0.02)
    for i in range(n):
        a = i * 2.4; r = 0.30 * math.sqrt((i + 0.4) / n) * 1.25; px, pz, py = x + r * math.cos(a), z + r * math.sin(a), y + h + 0.26 * g.uniform(-1, 1); c = f"liso{cores[i % len(cores)]}~.18"
        s.torno(c, (px, py - 0.17, pz), [(0.010, 0), (0.014, 0.012), (0.050, 0.05), (0.110, 0.13), (0.132, 0.21), (0.112, 0.29), (0.055, 0.335), (0, 0.345)], 16); s.tubo("liso#e9e7e1~.6", [(px, py - 0.17, pz), (x, y + 0.09, z)], 0.0022, 3, tampa=False)


def totem_pessoa(s, x, z, ry, chave, html, h=1.62, w=0.72, base="#2a5be0"):
    """Figura de papelão em tamanho real."""
    with s.em(x, 0, z, ry, -0.05):
        p = [(-w / 2, 0), (w / 2, 0), (w / 2, h - 0.22), (w / 2 - 0.10, h - 0.05), (w * 0.18, h), (-w * 0.18, h), (-w / 2 + 0.10, h - 0.05), (-w / 2, h - 0.22)]; s.prisma("liso#f4f2ec~.6", p, 0.022, plano="xy", r=0.003)
        with s.em(0, h / 2 - 0.02, 0.0232):
            s.arte(chave, w - 0.06, h - 0.24, html, ppm=330)
        with s.em(0, 0, 0, rx=0.05):
            s.caixa(f"liso{base}~.5", (0, 0, 0.0), (w + 0.1, 0.03, 0.42), 0.008); s.caixa("liso#d9d4c6~.7", (0, 0.03, -0.12), (0.05, h * 0.55, 0.02), 0.003)


def pipoca(s, x, z, ry=0.0, cor="#c8323c"):
    """Carrinho de pipoca com toldo listrado."""
    v, br = f"liso{cor}~.35", "liso#f6f1e2~.45"
    with s.em(x, 0, z, ry):
        s.caixa(v, (0, 0.34, 0), (0.98, 0.52, 0.58), 0.02); s.caixa(K.OURO, (0, 0.85, 0), (1.02, 0.03, 0.62), 0.006)
        for q in (-1, 1):
            for r in (-1, 1):
                s.caixa(K.OURO, (q * 0.44, 0.88, r * 0.25), (0.028, 0.62, 0.028), 0.004)
            a = np.linspace(0, TAU, 20, endpoint=False); s.tubo(PRETO, np.stack([-0.26 + 0.26 * np.cos(a), 0.27 + 0.26 * np.sin(a), np.full(20, q * 0.33)], 1), 0.016, 6, fecha=True)
            for k in range(6):
                s.tubo(K.OURO, [(-0.26, 0.27, q * 0.33), (-0.26 + 0.25 * math.cos(k * TAU / 6), 0.27 + 0.25 * math.sin(k * TAU / 6), q * 0.33)], 0.006, 4)
        s.caixa(GRAFITE, (0.40, 0, 0), (0.05, 0.36, 0.40), 0.006); s.tubo(K.OURO, [(-0.49, 0.72, -0.24), (-0.78, 0.80, -0.24), (-0.78, 0.80, 0.24), (-0.49, 0.72, 0.24)], 0.014, 6, 0.04)
        g = np.random.default_rng(4); s.almofada("liso#f3dfa0~.9", (0, 0.86, 0), (0.78, 0.17, 0.42), (0.6, 0.8), 18, 6)
        for i in range(190):
            a, r = g.uniform(0, TAU), math.sqrt(g.random()); px, pz = 0.385 * r * math.cos(a), 0.205 * r * math.sin(a); s.esfera(("liso#fff6d8~.85", "liso#fbe9b4~.85", "liso#fffdf2~.85")[i % 3], (px, 0.945 + 0.105 * math.sqrt(max(0, 1 - r * r)) + g.uniform(-0.012, 0.022), pz), 0.020 + 0.014 * g.random(), 4)
        with s.em(0, 1.10, 0):
            s.torno("liso#b9bec4~.3*.6", (0.12, 0.12, 0), [(0.0, 0), (0.09, 0), (0.12, 0.05), (0.11, 0.15), (0, 0.16)], 18)
        for i in range(9):
            px = -0.56 + (i + 0.5) * 1.12 / 9; c = v if i % 2 == 0 else br
            for q in (-1, 1):
                s.quad(c, *([(px - 0.0625, 1.50, 0.40), (px + 0.0625, 1.50, 0.40), (px + 0.0625, 1.78, 0.0), (px - 0.0625, 1.78, 0.0)] if q > 0 else [(px + 0.0625, 1.50, -0.40), (px - 0.0625, 1.50, -0.40), (px - 0.0625, 1.78, 0.0), (px + 0.0625, 1.78, 0.0)]))
                s.caixa(c, (px, 1.41, q * 0.40), (0.122, 0.095, 0.006), 0.002)
        for q in (-1, 1):
            s.peca(br, [(q * 0.56, 1.50, q * 0.40), (q * 0.56, 1.50, -q * 0.40), (q * 0.56, 1.78, 0.0)], [[0, 1, 2]], [[q, 0, 0]] * 3)
        with s.em(0, 0.60, 0.2915):
            s.arte("pipoca", 0.80, 0.30, Q.placa("Pipoca", cor, "fiado só depois da eleição"), ppm=330)


def bateria(s, x, y, z, ry=0.0, cor="#c8323c"):
    """Bateria simples."""
    c, ouro, pele = f"liso{cor}~.2", "liso#d9b04a~.25*.8", "liso#f6f3ea~.5"
    with s.em(x, y, z, ry):
        s.cil(c, (0, 0.28, -0.05), 0.27, 0.38, seg=26, eixo="z"); s.cil(pele, (0, 0.28, 0.331), 0.25, 0.006, seg=26, eixo="z")
        for px, py, pz, r, h in ((-0.18, 0.62, 0.10, 0.14, 0.15), (0.18, 0.62, 0.10, 0.15, 0.16), (0.52, 0.30, -0.18, 0.20, 0.30), (-0.50, 0.48, -0.15, 0.17, 0.12)):
            s.cil(c, (px, py, pz), r, h, seg=20); s.cil(pele, (px, py + h, pz), r * 0.97, 0.005, seg=20)
            if py < 0.5:
                for k in range(3):
                    a = k * TAU / 3; s.tubo(K.CROMO, [(px + r * 0.9 * math.cos(a), py, pz + r * 0.9 * math.sin(a)), (px + r * 1.1 * math.cos(a), 0, pz + r * 1.1 * math.sin(a))], 0.009, 5)
        for px, pz, h, r in ((-0.62, 0.18, 1.05, 0.22), (0.66, 0.14, 1.15, 0.25)):
            s.cil(K.CROMO, (px, 0, pz), 0.011, h, seg=8)
            with s.em(px, h, pz, rx=0.18, rz=0.12 if px < 0 else -0.12):
                s.torno(ouro, (0, 0, 0), [(0, 0.004), (r * 0.98, -0.004), (r, 0), (0.04, 0.014), (0, 0.016)], 24)


def grade_publico(s, x, z, ry=0.0, w=1.9):
    """Gradil metálico de contenção."""
    m = "liso#c4c9ce~.32*.7"
    with s.em(x, 0, z, ry):
        s.tubo(m, [(-w / 2, 0.10, 0), (-w / 2, 1.0, 0), (w / 2, 1.0, 0), (w / 2, 0.10, 0)], 0.018, 7, 0.08); s.tubo(m, [(-w / 2, 0.22, 0), (w / 2, 0.22, 0)], 0.014, 6)
        for i in range(1, 11):
            px = -w / 2 + i * w / 11; s.cil(m, (px, 0.22, 0), 0.008, 0.77, seg=6)
        for q in (-1, 1):
            s.caixa(m, (q * (w / 2 - 0.12), 0, 0), (0.05, 0.10, 0.50), 0.008)


def corda(s, pts, cor="#a3202c"):
    """Postes dourados com cordão de veludo."""
    for x, z in pts:
        s.torno(K.OURO, (x, 0, z), [(0, 0), (0.15, 0), (0.15, 0.018), (0.05, 0.045), (0.022, 0.08), (0.019, 0.84), (0.032, 0.86), (0.036, 0.89), (0.022, 0.915), (0.036, 0.94), (0.030, 0.975), (0, 0.985)], 16)
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        u = np.linspace(0, 1, 11); s.tubo(f"tecido{cor}", np.stack([x0 + (x1 - x0) * u, 0.86 - 0.62 * u * (1 - u), z0 + (z1 - z0) * u], 1), 0.024, 7)


def tocheiro(s, x, z, h=1.62, forca=16):
    """Luminária de pé em latão com globo aceso."""
    s.torno(K.OURO, (x, 0, z), [(0, 0), (0.17, 0), (0.17, 0.03), (0.06, 0.08), (0.03, 0.16), (0.024, 0.60), (0.045, 0.66), (0.024, 0.72), (0.020, h - 0.22), (0.05, h - 0.18), (0.09, h - 0.14)], 18); s.esfera("liso#ffe9c0!.85", (x, h - 0.02, z), 0.125, 18); s.luz("ponto", x, h + 0.02, z, forca, "ffdfa8")


def coluna(s, x, z, h=2.78, r=0.17, mat="marmore#f4efe4", metal=K.OURO):
    """Coluna canelada com base e capitel dourados."""
    s.caixa(mat, (x, 0, z), (r * 2.9, 0.12, r * 2.9), 0.008, mapa=False); s.torno(mat, (x, 0.12, z), [(0, 0), (r * 1.35, 0), (r * 1.38, 0.03), (r * 1.2, 0.07), (r * 1.05, 0.09)], 26)
    s.torno(mat, (x, 0.21, z), [(r, 0), (r * 0.90, h - 0.62)], 48, raio=lambda a, y: 1 - 0.055 * (0.5 + 0.5 * np.cos(a * 12)), ang=60); s.torno(metal, (x, h - 0.42, z), [(r * 0.94, 0), (r * 1.02, 0.02), (r * 0.98, 0.06), (r * 1.30, 0.20), (r * 1.42, 0.25), (0, 0.25)], 26); s.caixa(mat, (x, h - 0.17, z), (r * 3.0, 0.17, r * 3.0), 0.010, mapa=False)
