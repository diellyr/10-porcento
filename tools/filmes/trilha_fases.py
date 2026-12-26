"""Trilha dos vídeos de cada fase: bandinha de coreto na posse e baião na festa, com os efeitos de cada cena.

    python tools/filmes/trilha_fases.py [--filme posse-1 festa-1] [--saida public/jogo/filmes]

Mesmo processo de trilha.py: partitura própria tocada pelo FluidSynth e efeitos calculados. A cada fase a banda cresce: a posse 1 tem
corneta, clarinete e tuba; a 7 tem a orquestra. Os cortes das cenas caem no tempo forte (planos_fases.BATIDA).
"""
from __future__ import annotations

import argparse
import math

import numpy as np

from trilha import (AGOGO, AGOGO2, BUMBO, CAIXA, CHIMBAL, DUR, GANZA, PANDEIRO, PRATO, SR, SURDO, SURDO_ABAFADO, TRIANGULO, Partitura, RAIZ, envelope, filtro, maquina, mixar, palmas, plateia, por, sala, tempo)

Q = 1 / 2.16; TRIANGULO_PRESO = 80; ARO, TOM_GRAVE = 37, 41
DUR.update({**{f"posse-{n}": 247 / 24 for n in range(1, 8)}, **{f"festa-{n}": 378 / 24 for n in range(1, 8)}})


# ───────────────────────── posse ─────────────────────────
def musica_posse(fase=1):
    """Marchinha em fá: a chamada, o suspense da assinatura (com rufo) e a entrada da banda inteira."""
    p = Partitura(); T = 0.10; b = lambda k: T + k * Q
    cornetim, clarinete, trombone, tuba = p.canal(56, 108, 70), p.canal(71, 104, 50), p.canal(57, 96, 44), p.canal(58, 112, 62); flautim, pizz, sinos = p.canal(72, 74, 82), p.canal(45, 104, 58), p.canal(9, 78, 80)
    corpo = [p.canal(60, 92, 48)] if fase >= 3 else []; cordas = p.canal(48, 88, 60) if fase >= 5 else None; timpano = p.canal(47, 108, 64) if fase >= 3 else None

    def marcha(k0, n, harm, v=1.0):
        """Oom-pá: tuba no tempo, trombone e clarinete no contratempo, caixa e prato."""
        for i in range(n):
            bx, ac = harm[i % len(harm)]; t = b(k0 + i); p.n(tuba, t, bx, Q * 0.55, 100 * v); p.n(trombone, t + Q / 2, ac, Q * 0.28, 78 * v); p.bate(t, BUMBO, 92 * v); p.bate(t + Q / 2, CAIXA, 74 * v); p.bate(t + Q / 2, PRATO if i % 4 == 3 else CHIMBAL, 44 * v)
            for x in corpo:
                p.n(x, t, ac, Q * 0.9, 62 * v)
            if cordas is not None:
                p.n(cordas, t, ac, Q * 0.98, 60 * v)
            for k, w in ((0.25, 26), (0.75, 30), (0.875, 24)):
                p.bate(t + k * Q, CAIXA, w * v)

    def canto(k0, mel, v=100, oitava=0):
        for a, n_, d in mel:
            p.n(cornetim, b(k0 + a), n_ + oitava, d * Q * 0.88, v); p.n(clarinete, b(k0 + a), n_ - 3 - (1 if n_ % 12 in (5, 0, 7) else 0) + oitava, d * Q * 0.88, v * 0.72)
    FA, DO7, SIB, RE = (41, (57, 60, 65)), (36, (58, 60, 64)), (46, (58, 62, 65)), (38, (57, 62, 65))
    # 0 a 3,3 s: a chamada
    for i in range(10):
        p.bate(b(-0.2) + i * 0.028, CAIXA, 34 + 4 * i)
    marcha(0, 7, [FA, DO7, FA, FA, SIB, DO7, DO7], 0.86)
    canto(0, [(0, 72, 0.75), (0.75, 72, 0.25), (1, 72, 0.5), (1.5, 76, 0.5), (2, 77, 1), (3, 81, 0.5), (3.5, 79, 0.5), (4, 77, 0.75), (4.75, 74, 0.25), (5, 74, 0.5), (5.5, 77, 0.5), (6, 76, 0.5), (6.5, 72, 0.5)], 104)
    # 3,3 a 5,7 s: a assinatura. A banda prende a respiração
    for i, n_ in enumerate((53, 60, 57, 60, 54, 60, 57, 60, 55, 61, 58, 61)[:10]):
        p.n(pizz, b(7) + i * Q / 2, (n_, n_ + 12), 0.10, 78 + 2 * i)
    for i, n_ in enumerate((72, 73, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81)):
        p.n(clarinete, b(9.6) + i * 0.092, n_ - 5, 0.07, 48 + 4 * i)
    for i in range(int(4.7 * Q / 0.040)):
        p.bate(b(7.25) + i * 0.040, CAIXA, 13 + 0.95 * i)
    # 5,66 s: assinou, tcham! E três tempos de subida
    p.bate(b(12), PRATO, 104, 1.0); p.bate(b(12), BUMBO, 104); p.n(tuba, b(12), (29, 41), Q * 0.7, 108); p.n(cornetim, b(12), (72, 77), Q * 0.7, 108); p.n(trombone, b(12), (57, 60, 65), Q * 0.7, 96); p.n(clarinete, b(12), 81, Q * 0.7, 92)
    for i, n_ in enumerate((72, 74, 76, 77, 79, 81, 82, 84)):
        p.n(clarinete, b(13) + i * Q / 4, n_, Q / 4 * 0.9, 74 + 4 * i); p.n(flautim, b(13) + i * Q / 4, n_ + 12, Q / 4 * 0.9, 50 + 4 * i)
    for i in range(8):
        p.bate(b(13) + i * Q / 4, CAIXA, 44 + 8 * i)
    # 7,0 s em diante: a banda inteira
    p.bate(b(15), PRATO, 118, 1.6); marcha(15, 5, [FA, RE, SIB, DO7, DO7], 1.0)
    canto(15, [(0, 77, 0.5), (0.5, 77, 0.25), (0.75, 79, 0.25), (1, 81, 0.75), (1.75, 77, 0.25), (2, 82, 0.5), (2.5, 81, 0.25), (2.75, 79, 0.25), (3, 79, 0.5), (3.5, 76, 0.25), (3.75, 77, 0.25), (4, 79, 0.5), (4.5, 76, 0.5)], 114)
    for a, n_, d in ((0, 89, 0.5), (0.5, 93, 0.5), (1, 96, 1), (2, 94, 0.5), (2.5, 93, 0.5), (3, 91, 1), (4, 88, 0.5), (4.5, 91, 0.5)):
        p.n(flautim, b(15 + a), n_, d * Q * 0.85, 72)
    f = b(20); p.bate(f, PRATO, 116, 1.6); p.bate(f, BUMBO, 112); p.n(tuba, f, (29, 41), 0.8, 108); p.n(trombone, f, (57, 60, 65), 0.8, 100); p.n(cornetim, f, (77, 81, 84), 0.8, 112); p.n(clarinete, f, (81, 89), 0.8, 90); p.n(sinos, f, (89, 93, 96), 1.0, 70)
    if timpano is not None:
        for k in (0, 2, 4, 12, 15, 17, 20):
            p.n(timpano, b(k), 41 if k % 2 == 0 else 36, 0.5, 96)
    if cordas is not None:
        p.n(cordas, f, (53, 60, 65, 69, 77), 0.9, 92)
    return p.som(DUR["posse-1"])


def efeitos_posse(fase=1):
    y = np.zeros((int(DUR["posse-1"] * SR), 2)); gente = 9 + 3 * fase
    por(y, envelope(palmas(3.9, gente, 4.3, 21), [(0, .5), (0.5, 1), (2.7, .9), (3.3, .35), (3.9, 0)]), 0.0, 0.17)
    g = np.random.default_rng(31); t = tempo(2.05); risco = filtro(g.normal(size=len(t)), [(0, 0), (1200, .2), (3800, 1), (7500, .5), (22050, 0)]) * (0.35 + 0.65 * np.abs(np.sin(2 * math.pi * 3.2 * t))) * np.minimum(1, (2.05 - t) * 12); por(y, risco / np.abs(risco).max(), 3.55, 0.085, 0.1)      # a caneta no papel: mesmo ritmo do traço (6,5 voltas)
    for i, (a, l) in enumerate(((7.06, -.5), (7.16, .6))):                  # dois canudos de confete
        t = tempo(0.5); x = filtro(g.normal(size=len(t)), [(0, .2), (300, 1), (2500, .6), (9000, .15), (22050, 0)]) * np.exp(-t * 26) + np.sin(2 * math.pi * np.cumsum(120 + 260 * np.exp(-t * 60)) / SR) * np.exp(-t * 30); por(y, sala(x / np.abs(x).max(), 0.8, 0.3), a, 0.34, l)
    por(y, envelope(palmas(3.3, gente + 6, 4.6, 22), [(0, 0), (0.15, 1), (2.6, .9), (3.3, .2)]), 7.0, 0.20); por(y, envelope(plateia(3.3, 16 + 8 * fase, 1.0, 23), [(0, 0), (0.12, 1), (1.6, .8), (3.2, .1)]), 7.0, 0.20); return y


# ───────────────────────── festa ─────────────────────────
def musica_festa(fase=1):
    """Baião em ré: sai da caixa de som, para quando pegam o Toninho com a fatia, volta com tudo na dança e fecha na foto."""
    p = Partitura(); T = 0.25; b = lambda k: T + k * Q
    sanfona, baixo, viola, cavaco = p.canal(21, 108, 60), p.canal(33, 108, 64), p.canal(24, 84, 40), p.canal(25, 80, 88); pife, pizz = p.canal(72, 76, 76), p.canal(45, 110, 60); metais = p.canal(61, 84, 54) if fase >= 4 else None

    def base(k0, n, v=1.0, cheio=True):
        """Zabumba (tum … tum … tá), triângulo e agogô, dois tempos por volta."""
        for i in range(0, n, 2):
            t = b(k0 + i); s_ = Q / 4
            for a, w in ((0, 112), (3, 96), (6, 58 if (i // 2) % 2 else 40)):
                if a < 4 * min(2, n - i):
                    p.bate(t + a * s_, BUMBO, w * v); p.bate(t + a * s_, SURDO if a else SURDO_ABAFADO, w * 0.7 * v, 0.2)
            for a in range(4 * min(2, n - i)):
                p.bate(t + a * s_, TRIANGULO if a % 4 == 2 else TRIANGULO_PRESO, (76 if a % 4 == 2 else 40 + 14 * (a % 4 == 0)) * v); p.bate(t + a * s_, GANZA, (46 if a % 2 else 28) * v)
                if a in (2, 5, 7):
                    p.bate(t + a * s_, ARO, 66 * v)
                if cheio and a in (0, 2, 3, 5, 6):
                    p.bate(t + a * s_, AGOGO if a in (0, 3, 6) else AGOGO2, 48 * v)

    def acorde(k0, n, harm, v=1.0):
        for i in range(0, n, 2):
            bx, ac = harm[(i // 2) % len(harm)]; t = b(k0 + i); s_ = Q / 4; m = 4 * min(2, n - i)
            for a, n_, d in ((0, bx, 2.6), (3, bx + 7, 2.4), (6, bx + 12, 1.6)):
                if a < m:
                    p.n(baixo, t + a * s_, n_, d * s_, 98 * v)
            for a in (1, 2, 4, 5, 7):
                if a < m:
                    p.n(cavaco, t + a * s_, [x + 12 for x in ac], s_ * 0.7, 62 * v); p.n(viola, t + a * s_, ac, s_ * 0.8, 54 * v)
            for a in (2, 6):
                if a < m:
                    p.n(sanfona, t + a * s_, ac, s_ * 1.3, 58 * v)

    def canto(k0, mel, v=96):
        for a, n_, d in mel:
            p.n(sanfona, b(k0 + a), (n_, n_ - 3 if n_ % 12 in (2, 9, 6, 4) else n_ - 4), d * Q * 0.92, v); p.n(pife, b(k0 + a), n_ + 12, d * Q * 0.85, v * 0.55)
            if metais is not None:
                p.n(metais, b(k0 + a), n_ - 12, d * Q * 0.8, v * 0.7)
    RE, SOL, DO, LA = (38, (57, 62, 66)), (43, (55, 59, 62)), (36, (55, 60, 64)), (33, (57, 61, 64))
    # 0 a 3,9 s: a música da caixa de som, com o bolo em primeiro plano
    base(0, 8, 0.66, False); acorde(0, 8, [RE, DO, SOL, RE], 0.66); canto(0, [(0.5, 74, 0.25), (0.75, 76, 0.25), (1, 78, 0.5), (1.5, 80, 0.25), (1.75, 81, 0.5), (2.25, 79, 0.25), (2.5, 76, 0.5), (3, 72, 0.5), (3.5, 76, 0.5), (4, 79, 0.5), (4.5, 78, 0.25), (4.75, 76, 0.25), (5, 74, 0.5), (5.5, 71, 0.5), (6, 78, 0.25), (6.25, 76, 0.25), (6.5, 74, 0.5), (7.25, 74, 0.25), (7.5, 76, 0.25), (7.75, 77, 0.25)], 74)
    # 3,9 s: flagrante! Silêncio, um pizzicato sem graça e o triângulo sozinho
    p.n(pizz, b(8), (50, 56, 62), 0.16, 112); p.n(pizz, b(8.5), (49, 55), 0.12, 70)
    for k in (9, 10, 11):
        p.bate(b(k), TRIANGULO_PRESO, 40); p.bate(b(k + 0.5), TRIANGULO, 34)
    for i in range(7):
        p.bate(b(11.1) + i * Q / 8, CAIXA, 40 + 9 * i); p.bate(b(11.1) + i * Q / 8, TOM_GRAVE, 36 + 9 * i)
    # 5,8 a 8,6 s: todo mundo dançando
    p.bate(b(12), PRATO, 112, 1.2); base(12, 6, 1.0); acorde(12, 6, [RE, SOL, DO], 1.0)
    canto(12, [(0, 74, 0.25), (0.25, 78, 0.25), (0.5, 81, 0.75), (1.25, 80, 0.25), (1.5, 81, 0.25), (1.75, 84, 0.25), (2, 83, 0.5), (2.5, 81, 0.25), (2.75, 79, 0.5), (3.25, 78, 0.25), (3.5, 76, 0.5), (4, 79, 0.25), (4.25, 78, 0.25), (4.5, 76, 0.25), (4.75, 74, 0.25), (5, 72, 0.5), (5.5, 73, 0.5)], 108)
    # 8,6 a 10,4 s: "todo mundo junto…" quatro batidas que sobem
    base(18, 4, 0.8, False)
    for i, (bx, ac) in enumerate((RE, SOL, LA, LA)):
        t = b(18 + i); p.n(baixo, t, bx, Q * 0.5, 104); p.n(sanfona, t, [x + 12 for x in ac], Q * 0.45, 88 + 6 * i); p.n(cavaco, t, [x + 12 for x in ac], Q * 0.4, 84); p.bate(t, PANDEIRO, 90)
    for i, n_ in enumerate((69, 71, 73, 74, 76, 78, 79, 81)):
        p.n(pife, b(20) + i * Q / 4, n_ + 12, Q / 4 * 0.9, 60 + 5 * i)
    # 10,4 s: a foto. Pá! … pam-pam
    f = b(22); p.bate(f, PRATO, 116, 1.8); p.bate(f, BUMBO, 116); p.n(baixo, f, (26, 38), 0.6, 112); p.n(sanfona, f, (62, 66, 69, 74, 78), 0.7, 110); p.n(cavaco, f, (74, 78, 81), 0.6, 96); p.n(viola, f, (50, 57, 62, 66), 0.9, 84)
    if metais is not None:
        p.n(metais, f, (62, 66, 69), 0.6, 96)
    for k, n_ in ((1.5, 81), (1.75, 80), (2.0, 81)):
        p.n(sanfona, f + k * Q, (n_, n_ - 3), Q * 0.22, 92)
    for k in (2.5, 3.0):
        p.n(sanfona, f + k * Q, (57, 62, 66, 74), Q * 0.4, 104); p.n(baixo, f + k * Q, 38 if k == 3 else 33, Q * 0.4, 106); p.bate(f + k * Q, BUMBO, 104); p.bate(f + k * Q, PANDEIRO, 92)
    # a foto na parede: a sanfona se despede sozinha, enquanto dá para ler o letreiro
    for k, ac, d in ((4, (50, 57, 62, 66), 2), (6, (43, 55, 59, 62), 1), (7, (45, 57, 61, 64), 1), (8, (50, 57, 62, 66), 3.4)):
        p.n(sanfona, f + k * Q, ac[:3], d * Q * 0.96, 50); p.n(viola, f + k * Q, ac, d * Q * 0.96, 52); p.bate(f + (k + 0.5) * Q, TRIANGULO, 44)
    for k, n_, d in ((4, 78, 0.5), (4.5, 76, 0.25), (4.75, 74, 0.5), (5.5, 69, 0.25), (5.75, 74, 0.25), (6, 71, 0.5), (6.5, 74, 0.5), (7, 76, 0.5), (7.5, 73, 0.5), (8, 74, 0.75), (9, 78, 0.25), (9.25, 76, 0.25), (9.5, 74, 1.6)):
        p.n(pife, f + k * Q, n_, d * Q * 0.95, 66)
    return p.som(DUR["festa-1"])


def efeitos_festa(fase=1):
    n = 14 + 6 * fase; y = np.zeros((int(DUR["festa-1"] * SR), 2)); por(y, envelope(filtro(plateia(4.3, n, 0.9, 41), [(0, .3), (300, 1), (1400, .5), (3000, .08), (22050, 0)]), [(0, .8), (3.62, .8), (3.94, 0)]), 0.0, 0.09)
    por(y, envelope(palmas(3.92, 7, 2.16, 42), [(0, .7), (3.72, .7), (3.92, 0)]), 0.02, 0.07); g = np.random.default_rng(43); D = 22 / 24      # D: dois tempos a mais até o flagrante (planos_fases.ANTES)
    for k in range(5):                                                       # mastigando, no ritmo da boca (2,3 vezes por segundo)
        t = tempo(0.07); por(y, filtro(g.normal(size=len(t)), [(0, 0), (500, 1), (1500, .4), (4000, .05), (22050, 0)]) * np.hanning(len(t)), 2.05 + k / 2.3, 0.10, 0.25)
    por(y, envelope(plateia(4.7, n + 14, 1.0, 44), [(0, 0), (0.15, 1), (2.6, .75), (3.4, .7), (4.6, .3), (4.7, 0)]), 4.85 + D, 0.22); por(y, envelope(palmas(2.8, 12 + 2 * fase, 4.32, 45), [(0, 0), (0.1, 1), (2.6, .9), (2.8, 0)]), 4.9 + D, 0.14)
    por(y, maquina(77), 9.47 + D, 0.55, 0.0); por(y, maquina(78), 9.62 + D, 0.16, -0.5); por(y, envelope(plateia(3.3, n + 10, 1.05, 46), [(0, 0), (0.12, 1), (0.9, .6), (1.8, .3), (3.25, 0)]), 9.6 + D, 0.22); por(y, envelope(palmas(1.7, 12, 4.6, 47), [(0, 0), (0.2, 1), (1.3, .6), (1.7, 0)]), 9.65 + D, 0.12); return y


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--filme", nargs="*", default=[f"{t}-{n}" for n in range(1, 8) for t in ("posse", "festa")]); ap.add_argument("--saida", default=str(RAIZ / "public/jogo/filmes")); a = ap.parse_args()
    for f in a.filme:
        t, n = f.split("-"); mixar(f, *((musica_posse, efeitos_posse) if t == "posse" else (musica_festa, efeitos_festa)), a.saida, int(n), abaixa=(7.0, 10.0 if t == "posse" else 5.0), folga=(8.5, 13.0), vao=7.0)       # aqui se fala quase o tempo todo: baixar menos, para a festa não sumir. Na posse são as palmas que encobrem as consoantes ("UPA" virava "UFA")
