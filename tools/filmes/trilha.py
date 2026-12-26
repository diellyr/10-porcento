"""Trilha dos filmes: música original e efeitos, em dois arquivos por filme (a pessoa controla os dois volumes nas configurações do jogo).

    python tools/filmes/trilha.py [--saida public/jogo/filmes]     # grava <filme>/musica.mp3 e <filme>/efeitos.mp3

Tudo é composto e sintetizado aqui. A música é escrita nota por nota (MIDI) e tocada pelo FluidSynth com os instrumentos do FluidR3 GM
(Frank Wen, licença MIT; pacote `fluid-soundfont-gm` do Ubuntu). Plateia, palmas, fogos, sirene, passos, coroa e máquinas fotográficas são
calculados com numpy. Nenhuma gravação de terceiros entra no jogo. O volume da música já baixa sozinho enquanto alguém fala.
"""
from __future__ import annotations

import argparse
import math
import re
import struct
import subprocess
import tempfile
from pathlib import Path

import numpy as np

SR = 44100; FONTE = "/usr/share/sounds/sf2/FluidR3_GM.sf2"; RAIZ = Path(__file__).resolve().parents[2]
DUR = {"vitoria": 28.6, "prisao": 27.0}


# ───────────────────────── partitura ─────────────────────────
class Partitura:
    """Notas em segundos; cada parte é um canal com o seu instrumento. O canal 9 é a percussão."""

    def __init__(s):
        s.ev, s.canais = [], {}

    def canal(s, prog, vol=100, pan=64, eco=50):
        c = len(s.canais) + (1 if len(s.canais) >= 9 else 0); s.canais[c] = prog; s.ev += [(0, 0, bytes([0xC0 | c, prog])), (0, 1, bytes([0xB0 | c, 7, vol])), (0, 1, bytes([0xB0 | c, 10, pan])), (0, 1, bytes([0xB0 | c, 91, eco]))]; return c

    def n(s, c, t, nota, d, v=90):
        for q in (nota if hasattr(nota, "__iter__") else [nota]):
            s.ev += [(t, 3, bytes([0x90 | c, int(q), int(max(1, min(127, v)))])), (t + d, 2, bytes([0x80 | c, int(q), 0]))]

    def bate(s, t, peca, v=90, d=0.12):
        s.n(9, t, peca, d, v)

    def curva(s, c, t, valor):
        """Dobra o tom: −1 a 1 = dois semitons para baixo ou para cima."""
        x = int(8192 + 8191 * valor); s.ev.append((t, 1, bytes([0xE0 | c, x & 127, x >> 7])))

    def forca(s, c, t, valor):
        s.ev.append((t, 1, bytes([0xB0 | c, 11, int(max(0, min(127, valor)))])))

    def som(s, dur):
        ms = 1000; b = bytearray(); ant = 0
        for t, _, m in sorted(s.ev, key=lambda e: (round(e[0] * ms), e[1])):
            k = max(0, round(t * ms)); v = k - ant; ant = k; r = [v & 127]; v >>= 7
            while v:
                r.append(128 | v & 127); v >>= 7
            b += bytes(reversed(r)) + m
        b += b"\x00\xff\x2f\x00"; mid = b"MThd" + struct.pack(">IHHH", 6, 0, 1, 500) + b"MTrk" + struct.pack(">I", len(b) + 7) + b"\x00\xff\x51\x03" + struct.pack(">I", 500000)[1:] + bytes(b)      # 500 tiques por batida de 0,5 s = 1 tique por milésimo
        with tempfile.TemporaryDirectory() as d:
            p = Path(d); (p / "m.mid").write_bytes(mid); subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.6", "-r", str(SR), "-o", "synth.reverb.room-size=0.55", "-o", "synth.reverb.level=0.6", "-F", str(p / "m.wav"), "-T", "wav", "-O", "float", FONTE, str(p / "m.mid")], check=True, capture_output=True)
            r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p / "m.wav"), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], check=True, capture_output=True).stdout
        x = np.frombuffer(r, np.float32).reshape(-1, 2).astype(float); n = int(dur * SR); return np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]


BUMBO, CAIXA, CHIMBAL, PRATO, PANDEIRO, AGOGO, AGOGO2, GANZA, SURDO, SURDO_ABAFADO, REPIQUE, TRIANGULO, APITO = 36, 38, 42, 49, 54, 67, 68, 70, 87, 86, 65, 81, 71


def musica_vitoria():
    p = Partitura(); cordas, trem, metais, trompa = p.canal(48, 92, 54), p.canal(44, 78, 74), p.canal(61, 104, 64), p.canal(60, 100, 50); trompete, trombone, tuba, timpano = p.canal(56, 104, 72), p.canal(57, 100, 44), p.canal(58, 104, 60), p.canal(47, 112, 64)
    p.canais[99] = 0; del p.canais[99]; piano, sinos, flauta, viola = p.canal(0, 84, 58), p.canal(9, 74, 84), p.canal(73, 84, 78), p.canal(25, 72, 38)
    # 0 a 6,9 s: plantão. Um motivo repicado de teclas e cordas, que sobe até a notícia
    b = 0.46
    for i in range(15):
        t = 0.05 + i * b; ac = ((43, (62, 67, 70)), (43, (62, 67, 70)), (39, (63, 67, 70)), (41, (60, 65, 69)))[min(3, i // 4)]
        for k in range(4):
            p.n(piano, t + k * b / 4, ac[1][(k * 2 + i) % 3] + 12, b / 4, 66 + 12 * (k == 0) + i)
        p.n(tuba, t, ac[0], b * 0.8, 62 + i); p.n(timpano, t, ac[0], b, 58 + 2 * i)
        if i % 4 == 0:
            p.n(cordas, t, ac[1], b * 4 * 0.98, 70 + 2 * i)
        p.bate(t + b / 2, CHIMBAL, 46 + i)
    for i in range(34):                                                      # rufo que entrega a festa
        p.bate(5.55 + i * 0.040, CAIXA, 24 + 2.4 * i); p.n(timpano, 5.55 + i * 0.040, 41, 0.05, 30 + 2 * i)
    p.n(trem, 4.65, (65, 69, 72, 77), 2.2, 84)
    # 6,9 a 14,3 s: a festa. Metais em si bemol e bateria de samba
    q = 7.4 / 16; s_ = q / 4; T = 6.9; p.bate(T, PRATO, 118, 1.5); p.bate(T, BUMBO, 118)
    mel = [[(0, 77, 2), (2, 77, 1), (3, 79, 3), (6, 77, 2), (8, 74, 2), (10, 77, 2), (12, 82, 4)], [(0, 79, 3), (3, 82, 3), (6, 81, 2), (8, 81, 2), (10, 79, 2), (12, 77, 4)], [(0, 74, 2), (2, 77, 1), (3, 82, 3), (6, 81, 2), (8, 79, 3), (11, 77, 1), (12, 74, 4)], [(0, 75, 3), (3, 79, 3), (6, 77, 2), (8, 75, 2), (10, 72, 2), (12, 77, 4)]]
    segunda = {77: 74, 79: 75, 82: 77, 81: 77, 74: 70, 75: 72, 72: 69}; harm = [((46, 62, 65, 70), (46, 62, 65, 70)), ((51, 63, 67, 70), (41, 60, 65, 69)), ((46, 62, 65, 70), (43, 62, 67, 70)), ((48, 60, 63, 67), (41, 60, 63, 69))]
    for c in range(4):
        t0 = T + c * 4 * q
        for a, n_, d in mel[c]:
            p.n(trompete, t0 + a * s_, n_, d * s_ * 0.86, 108); p.n(metais, t0 + a * s_, segunda[n_], d * s_ * 0.86, 88)
        for h in range(2):
            baixo, *ac = harm[c][h]; t1 = t0 + h * 2 * q
            for a, d in ((0, 3), (3, 1), (4, 3), (7, 1)):
                p.n(tuba, t1 + a * s_, baixo - (5 if a >= 4 and baixo > 44 else 0) + (0 if a < 4 else 0), d * s_ * 0.8, 96)
            for a in (2, 5, 7):
                p.n(trombone, t1 + a * s_, ac, s_ * 0.8, 84)
            for a in (0, 2, 3, 5, 6):
                p.n(viola, t1 + a * s_, [x + 12 for x in ac], s_ * 0.9, 74 + 14 * (a in (0, 3)))
            p.n(cordas, t1, ac, 2 * q * 0.98, 62)
        for k in range(16):
            t = t0 + k * s_; p.bate(t, GANZA, 78 if k % 4 in (0, 3) else 48)
            if "x.x.xx.x.x.xx.x."[k] == "x":
                p.bate(t, REPIQUE, 70 + 12 * (k % 4 == 0))
            if "..x...x...x...xx"[k] == "x":
                p.bate(t, CAIXA, 74)
            if "x..x..x...x.x..."[k] == "x":
                p.bate(t, AGOGO if k % 3 else AGOGO2, 62)
            p.bate(t, PANDEIRO, 40 + 22 * (k % 4 == 2))
        for k in range(4):
            p.bate(t0 + k * q, SURDO if k % 2 else SURDO_ABAFADO, 118 if k % 2 else 86, 0.3)
    for t in (6.98, 7.22, 8.75, 10.6, 12.44):
        p.bate(t, APITO, 58, 0.14)
    # 14,3 a 21,6 s: a posse. Trompa e cordas, com calma, para o conselho aparecer
    T, q = 14.3, 7.3 / 12; p.bate(T, PRATO, 74, 2.0)
    for i, (bx, ac) in enumerate(((39, (58, 63, 67)), (38, (58, 62, 65)), (36, (58, 60, 63)), (41, (57, 60, 65)), (46, (58, 62, 65)), (41, (57, 60, 63)))):
        p.n(cordas, T + i * 2 * q, ac, 2 * q * 1.02, 66); p.n(tuba, T + i * 2 * q, bx, 2 * q * 0.95, 58); p.n(viola, T + i * 2 * q, [bx + 12, *ac], 2 * q, 50)
    for a, n_, d in ((0, 67, 2), (2, 65, 1), (3, 63, 1), (4, 62, 2), (6, 65, 2), (8, 70, 1.5), (9.5, 69, 0.5), (10, 65, 2)):
        p.n(trompa, T + a * q, n_, d * q * 0.97, 78)
    # 21,6 a 28,6 s: fecho. A melodia da festa volta mansa e termina inteira
    T, q = 21.6, 7.0 / 12
    for a, bx, ac, d in ((0, 46, (62, 65, 70), 2), (2, 51, (63, 67, 70), 2), (4, 43, (62, 67, 70), 2), (6, 41, (60, 65, 69), 2)):
        p.n(cordas, T + a * q, ac, d * q * 1.0, 70); p.n(tuba, T + a * q, bx, d * q * 0.95, 66)
        for k in range(4):
            p.n(viola, T + (a + k / 2) * q, [bx + 12, *ac][k % 4] + (12 if k == 3 else 0), q * 0.6, 60)
    for a, n_, d in ((0, 77, 0.5), (0.5, 77, 0.5), (1, 79, 1), (2, 82, 1), (3, 79, 0.5), (3.5, 77, 0.5), (4, 74, 1), (5, 77, 1), (6, 75, 0.5), (6.5, 77, 0.5), (7, 81, 1)):
        p.n(flauta, T + a * q, n_ + (0 if a < 6 else 0), d * q * 0.95, 74); p.n(sinos, T + a * q, n_ + 12, d * q, 50)
    for i in range(int(1.9 * q / 0.045)):
        p.n(timpano, T + 6 * q + i * 0.045, 41, 0.06, 28 + 2.4 * i); p.bate(T + 6.6 * q + i * 0.045 * 0.7, CAIXA, 14 + 2 * i)
    f = T + 8 * q; p.bate(f, PRATO, 116, 2.4); p.bate(f, BUMBO, 112); p.n(timpano, f, 46, 1.0, 112); p.n(tuba, f, (34, 46), 2.0, 100); p.n(trombone, f, (53, 58, 62), 2.0, 96); p.n(metais, f, (65, 70, 74), 2.0, 98); p.n(trompete, f, (77, 82), 2.0, 100); p.n(cordas, f, (58, 65, 70, 74, 82), 2.2, 92)
    for i, n_ in enumerate((70, 74, 77, 82, 86, 89, 94)):
        p.n(sinos, f + 0.10 + i * 0.09, n_, 1.2, 66)
    p.n(timpano, f + 1.5 * q, 41, 0.3, 80); p.n(timpano, f + 2 * q, 46, 0.6, 104)
    return p.som(DUR["vitoria"])


def musica_prisao():
    p = Partitura(); cordas, trem, pizz, baixo = p.canal(48, 100, 56), p.canal(44, 88, 72), p.canal(45, 112, 66), p.canal(43, 112, 60); metais, trombone, tuba, timpano = p.canal(61, 104, 64), p.canal(57, 110, 48), p.canal(58, 108, 60), p.canal(47, 118, 64); cravo, fagote, clarinete, coro, sino = p.canal(6, 92, 52), p.canal(70, 112, 50), p.canal(71, 100, 78), p.canal(52, 84, 64), p.canal(14, 84, 64)
    # 0 a 6,7 s: madrugada. Pulso grave em ré menor, cordas em trêmulo que apertam de meio em meio tom
    b = 0.42
    for i in range(16):
        t = 0.06 + i * b; p.n(baixo, t, 38 if i % 8 < 6 else 37, b * 0.5, 80 + 2 * i); p.n(baixo, t + b / 2, 38, b * 0.35, 58 + 2 * i); p.bate(t, BUMBO, 54 + 2 * i)
        if i % 4 == 2:
            p.n(timpano, t, 38, 0.4, 66 + 2 * i)
        for k, v in ((0, 40), (1, 22), (2, 30), (3, 24)):                    # marcha da caixa, baixinho: são os passos dos agentes
            p.bate(t + k * b / 4, CAIXA, v + i)
    p.n(cordas, 0.0, (50, 57), 6.6, 74)
    for i, n_ in enumerate(((69, 74), (70, 74), (70, 75), (71, 77))):
        p.n(trem, 0.4 + i * 1.6, n_, 1.62, 58 + 8 * i)
    p.n(trombone, 3.4, (50, 53), 1.5, 72); p.n(trombone, 5.0, (49, 55), 1.6, 82)
    # 6,7 a 9,3 s: três notas de corte real… e a porta se abre
    for i, (n_, a) in enumerate((((62, 66, 69), 0.0), ((66, 69, 74), 0.15), ((69, 74, 78), 0.30))):
        p.n(cravo, 6.72 + a, n_, 0.14, 88)
    for t, v in ((7.16, 122), (7.42, 104)):
        p.n(timpano, t, (38, 45), 0.8, v); p.n(tuba, t, (26, 38), 0.24, v); p.n(trombone, t, (50, 56), 0.24, v); p.n(baixo, t, (26, 38), 0.4, v); p.bate(t, BUMBO, v)
    p.n(trem, 7.7, (62, 68, 74), 3.6, 66); p.n(baixo, 7.7, 38, 3.5, 74)
    for i in range(9):
        p.n(pizz, 7.9 + i * 0.42, (50, 53, 56, 53)[i % 4], 0.2, 66)
    # 11,4 a 13,4 s: a coroa escorrega (o trombone também)
    p.n(cordas, 11.42, (56, 62, 65, 71), 0.30, 104); p.bate(11.42, PRATO, 72, 0.5); gl = 11.80
    p.n(trombone, gl, 58, 1.05, 104)
    for i in range(30):
        p.curva(trombone, gl + 0.12 + i * 0.028, -1.0 * (i / 29) ** 1.4)
    p.curva(trombone, 12.95, 0); p.n(tuba, 12.98, 34, 0.35, 96); p.n(timpano, 12.98, 41, 0.5, 92)
    # 13,4 a 17 s: de fininho. Pizzicato, fagote e clarineta na ponta dos pés
    b = 0.24
    for i, n_ in enumerate((50, None, 53, None, 56, 57)):
        if n_:
            p.n(pizz, 13.42 + i * b * 0.66, (n_, n_ + 12), 0.14, 92); p.n(fagote, 13.42 + i * b * 0.66, n_ - 12, 0.12, 88)
    p.bate(14.42, TRIANGULO, 86, 0.6)
    for i, n_ in enumerate((50, None, 57, None, 49, None, 57, None, 50)):
        if n_:
            p.n(pizz, 14.62 + i * b, n_, 0.12, 64); p.n(fagote, 14.62 + i * b, n_ - 12, 0.10, 58)
    for i, n_ in enumerate((74, 73, 72, 71, 70, 69)):
        p.n(clarinete, 16.42 + i * 0.075, n_, 0.07, 84)
    p.n(pizz, 16.87, (38, 50, 62), 0.2, 104)
    # 17 a 22 s: marcha até a viatura
    b = 5.0 / 10
    for i in range(10):
        t = 17.0 + i * b; ac = ((50, 53, 57), (50, 53, 57), (46, 50, 53), (45, 49, 52), (50, 53, 57))[i // 2]; p.n(tuba, t, ac[0] - 12, b * 0.6, 92); p.n(pizz, t + b / 2, ac, 0.14, 74); p.bate(t, BUMBO, 84); p.bate(t + b / 2, CAIXA, 58)
        for k in (0.25, 0.375, 0.75, 0.875):
            p.bate(t + k * b, CAIXA, 34)
        p.n(cordas, t, ac, b, 52)
    for a, n_, d in ((0, 62, 1.5), (1.5, 64, 0.5), (2, 65, 1), (3, 64, 1), (4, 62, 1), (5, 58, 1), (6, 61, 1.5), (7.5, 64, 0.5), (8, 62, 2)):
        p.n(metais, 17.0 + a * b, n_, d * b * 0.92, 74); p.n(fagote, 17.0 + a * b, n_ - 12, d * b * 0.92, 70)
    # 22 a 27 s: a conta. Cordas graves, coro e um sino
    p.n(cordas, 22.0, (38, 45, 50, 53), 2.1, 70); p.n(cordas, 24.0, (34, 46, 50, 53), 1.1, 72); p.n(cordas, 25.0, (33, 45, 49, 52), 1.0, 76); p.n(cordas, 26.0, (26, 38, 45, 50, 54), 1.0, 90); p.n(coro, 23.9, (50, 53, 57), 1.1, 62); p.n(coro, 25.0, (49, 52, 57), 1.0, 66); p.n(coro, 26.0, (50, 54, 57, 62), 1.0, 78)
    p.n(sino, 22.05, 62, 2.0, 60); p.n(sino, 26.0, 50, 1.0, 92); p.n(timpano, 26.0, (26 + 12, 45), 0.9, 108); p.n(tuba, 26.0, (26, 38), 0.9, 90); p.bate(26.0, BUMBO, 100)
    return p.som(DUR["prisao"])


# ───────────────────────── efeitos ─────────────────────────
G = np.random.default_rng(1010)


def filtro(x, faixas):
    """Filtro por faixas de frequência: [(Hz, ganho)…], com transição suave."""
    F = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR); g = np.interp(np.log(f + 1), [math.log(a + 1) for a, _ in faixas], [b for _, b in faixas]); return np.fft.irfft(F * (g[:, None] if x.ndim > 1 else g), len(x), axis=0)


def sala(x, seg=0.9, mistura=0.35, semente=5):
    """Reverberação: ruído que decai, diferente em cada ouvido."""
    g = np.random.default_rng(semente); n = int(seg * SR); h = g.normal(size=(n, 2)) * np.exp(-6.2 * np.linspace(0, 1, n))[:, None]; h /= np.sqrt((h ** 2).sum(0)); x2 = x if x.ndim > 1 else np.stack([x, x], 1); N = len(x2) + n; m = 1 << (N - 1).bit_length(); y = np.fft.irfft(np.fft.rfft(x2, m, axis=0) * np.fft.rfft(filtro(h, [(0, .3), (300, 1), (3500, .7), (9000, .1)]), m, axis=0), m, axis=0)[:len(x2)]; return x2 * (1 - mistura) + y * mistura


def por(tela, x, t, ganho=1.0, lado=0.0):
    x = x if x.ndim > 1 else np.stack([x * math.cos((lado + 1) * math.pi / 4), x * math.sin((lado + 1) * math.pi / 4)], 1) * 1.414; i = int(t * SR)
    if i < 0:
        x, i = x[-i:], 0
    k = min(len(x), len(tela) - i)
    if k > 0:
        tela[i:i + k] += x[:k] * ganho


tempo = lambda d: np.arange(int(d * SR)) / SR


def plateia(d, n=70, animo=1.0, semente=3):
    """Multidão comemorando: dezenas de vozes, cada uma com a sua altura, a sua vogal e o seu fôlego, mais o sopro de muita gente junta."""
    g = np.random.default_rng(semente); t = tempo(d); N = len(t); y = np.zeros((N, 2)); f = np.fft.rfftfreq(N, 1 / SR); vog = (((730, 90), (1200, 120), (2500, 180)), ((530, 80), (1840, 130), (2480, 180)), ((570, 80), (900, 110), (2410, 180)), ((400, 70), (2100, 140), (2700, 180)))
    grupos = [np.zeros(N) for _ in range(8)]
    for i in range(n):
        f0 = float(np.exp(g.uniform(math.log(150), math.log(460)))) * animo; ini = 0.0; e = np.zeros(N)
        while ini < d:                                                       # gritos de 0,6 a 2 s, com respiração no meio
            L = g.uniform(0.6, 2.0); a, b = int(ini * SR), min(N, int((ini + L) * SR)); k = np.linspace(0, 1, max(1, b - a)); e[a:b] = np.minimum(1, k * 9) * (1 - k) ** 0.6 * g.uniform(0.5, 1); ini += L + g.uniform(0.05, 0.6)
        w = 1 + 0.10 * np.sin(2 * math.pi * g.uniform(0.25, 0.7) * t + g.uniform(0, 6)) + 0.012 * np.sin(2 * math.pi * g.uniform(4.5, 6.5) * t); fase = np.cumsum(f0 * w) / SR; grupos[i % 8] += (2 * (fase % 1) - 1) * e * g.uniform(0.4, 1)
    for i, x in enumerate(grupos):
        r = sum(q / (1 + ((f - c) / b) ** 2) for (c, b), q in zip(vog[i % 4], (1.0, 0.7, 0.35))); v = np.fft.irfft(np.fft.rfft(x) * r, N); l = (i / 7) * 1.6 - 0.8; y += np.stack([v * math.cos((l + 1) * math.pi / 4), v * math.sin((l + 1) * math.pi / 4)], 1)
    y /= np.abs(y).max(); s = filtro(g.normal(size=(N, 2)), [(0, 0), (300, .1), (700, 1), (1800, .8), (4000, .25), (9000, .05), (22050, 0)]); s /= np.abs(s).max(); s *= (0.8 + 0.2 * np.sin(2 * math.pi * 0.6 * t + 1))[:, None]; return sala(y * 0.8 + s * 0.55, 1.4, 0.45)


def palmas(d, gente=14, ritmo=4.2, semente=7):
    """Palmas: cada pessoa bate no seu ritmo e com o seu som."""
    g = np.random.default_rng(semente); y = np.zeros((int(d * SR), 2))
    for _ in range(gente):
        r = ritmo * g.uniform(0.82, 1.18); t = g.uniform(0, 0.25); c = g.uniform(900, 2100); n = int(0.045 * SR); lado = g.uniform(-0.9, 0.9); u = np.arange(n) / SR
        while t < d:
            x = g.normal(size=n) * np.exp(-u * 150); x = filtro(np.pad(x, (0, 600)), [(0, 0), (c * 0.45, .15), (c, 1), (c * 1.9, .5), (9000, .12), (22050, 0)]); por(y, x / (np.abs(x).max() + 1e-9), t, g.uniform(0.35, 1), lado); t += 1 / r * g.uniform(0.92, 1.08)
    return sala(y / np.abs(y).max(), 0.9, 0.35)


def fogo(semente):
    """Um estouro no céu: o baque e a chuva de estalinhos."""
    g = np.random.default_rng(semente); t = tempo(1.9); x = np.sin(2 * math.pi * np.cumsum(38 + 70 * np.exp(-t * 16)) / SR) * np.exp(-t * 7) * 1.2 + filtro(g.normal(size=len(t)), [(0, 0), (60, 1), (500, .5), (2500, .1), (22050, 0)]) * np.exp(-t * 8) * 0.8
    for _ in range(60):
        k = int(g.uniform(0.15, 1.5) * SR); n = int(0.006 * SR); x[k:k + n] += g.normal(size=n) * np.exp(-np.arange(n) / n * 4) * g.uniform(0.05, 0.22)
    return sala(x / np.abs(x).max(), 1.2, 0.4)


def passo(semente, peso=1.0):
    g = np.random.default_rng(semente); t = tempo(0.16); x = np.sin(2 * math.pi * (62 + 50 * np.exp(-t * 60)) * t) * np.exp(-t * 34) * peso; x += filtro(g.normal(size=len(t)), [(0, 0), (500, .3), (1600, 1), (5000, .3), (22050, 0)]) * np.exp(-t * 70) * 0.35; return x / np.abs(x).max()


def metal(d, f0, parciais, brilho=6.0, semente=0):
    """Pancada em metal: parciais que não são múltiplas umas das outras, e as agudas morrem primeiro."""
    g = np.random.default_rng(semente); t = tempo(d); x = sum(np.sin(2 * math.pi * f0 * r * t + g.uniform(0, 6)) * np.exp(-t * brilho * (0.6 + 0.35 * r)) / (1 + 0.35 * i) for i, r in enumerate(parciais)); x[:60] *= np.linspace(0, 1, 60); return x / np.abs(x).max()


COROA = (1.0, 1.51, 2.27, 2.89, 3.64, 4.41, 5.83, 7.12)


def maquina(semente):
    """Obturador de máquina fotográfica: dois estalos e o motorzinho."""
    g = np.random.default_rng(semente); y = np.zeros(int(0.30 * SR)); t = tempo(0.02)
    for a, v in ((0.0, 1.0), (0.055, 0.8), (0.09, 0.35)):
        x = filtro(np.pad(g.normal(size=len(t)) * np.exp(-t * 330), (0, 400)), [(0, 0), (900, .3), (3200, 1), (7000, .7), (22050, 0)]); k = int(a * SR); y[k:k + len(x)] += x / np.abs(x).max() * v
    u = tempo(0.13); y[int(0.10 * SR):int(0.10 * SR) + len(u)] += np.sin(2 * math.pi * 410 * u + 2 * np.sin(2 * math.pi * 90 * u)) * np.hanning(len(u)) * 0.06; return y / np.abs(y).max()


def sirene(d, semente=0):
    """Sirene ao longe: sobe e desce devagar, abafada pela distância."""
    t = tempo(d); f = 720 + 330 * np.sin(2 * math.pi * 0.42 * t - 1.2); x = np.sin(2 * math.pi * np.cumsum(f) / SR); x = np.tanh(2.0 * x); x = filtro(x, [(0, 0), (400, .8), (1200, 1), (2200, .25), (5000, .02), (22050, 0)]); return sala(x / np.abs(x).max(), 1.8, 0.7)


def envelope(x, pontos):
    t = np.arange(len(x)) / SR; g = np.interp(t, [a for a, _ in pontos], [b for _, b in pontos]); return x * (g[:, None] if x.ndim > 1 else g)


def efeitos_vitoria():
    y = np.zeros((int(DUR["vitoria"] * SR), 2)); por(y, envelope(plateia(8.6, 90), [(0, 0), (0.35, 1), (4.0, .8), (4.5, 1), (7.2, .8), (8.5, 0)]), 6.75, 0.34)
    for i, (t, v) in enumerate(((6.85, 1), (7.75, .8), (8.65, .9), (9.55, .8), (10.05, .7), (11.6, .45), (12.9, .4))):
        por(y, fogo(40 + i), t, 0.30 * v, (-0.5, 0.6, 0.1, 0.7, -0.4, 0.4, -0.6)[i])
    por(y, envelope(palmas(7.6, 26, 4.6, 5), [(0, 0), (0.2, 1), (7, .8), (7.6, 0)]), 6.9, 0.16); por(y, envelope(palmas(7.2, 7, 4.0, 8), [(0, 0), (0.4, .8), (2.0, .5), (2.6, 1), (3.6, .5), (7.0, .35), (7.2, 0)]), 14.4, 0.15)
    por(y, envelope(palmas(5.6, 12, 4.4, 9), [(0, 0), (1.2, .4), (3.2, .6), (4.0, 1), (5.0, .8), (5.6, 0)]), 22.6, 0.20); por(y, envelope(plateia(3.2, 40, 1.05, 12), [(0, 0), (0.5, 1), (2.0, .7), (3.1, 0)]), 25.6, 0.17); return y


def efeitos_prisao():
    y = np.zeros((int(DUR["prisao"] * SR), 2)); por(y, envelope(sirene(7.6), [(0, .3), (1.5, .8), (4.5, 1), (6.6, .7), (6.75, .25), (7.6, 0)]), 0.0, 0.13)
    for k in range(4):                                                       # quatro pares de botas, quase juntos
        for i in range(13):
            t = 0.12 + 0.035 * k + i * 0.52 + G.uniform(-0.02, 0.02)
            if t < 6.6:
                por(y, passo(100 + 17 * k + i), t, 0.15 * (1 - 0.55 * t / 6.7), (-0.4, 0.1, 0.4, -0.1)[k])
    # a porta: baque, rangido curto e eco de salão
    t = tempo(1.3); bq = np.sin(2 * math.pi * np.cumsum(46 + 60 * np.exp(-t * 26)) / SR) * np.exp(-t * 6) + filtro(G.normal(size=len(t)), [(0, 0), (120, 1), (900, .5), (3000, .1), (22050, 0)]) * np.exp(-t * 13) * 0.7; por(y, sala(bq / np.abs(bq).max(), 1.7, 0.45), 7.10, 0.62)
    for i in range(6):
        por(y, passo(300 + i, 1.2), 7.75 + i * 0.27, 0.12 * (0.5 + i / 8), 0.2)
    # a coroa: escorrega, bate no degrau, quica e rola (os tempos vêm da cena p4 de planos.py)
    for i, (a, v) in enumerate(((12.33, 1.0), (12.68, .62), (12.90, .42), (13.05, .30), (13.16, .22), (13.25, .16), (13.33, .10))):
        por(y, sala(metal(0.95, 860 + 40 * (i % 3), COROA, 5.0, i), 1.5, 0.35), a, 0.36 * v, 0.35 + 0.05 * i)
    for i in range(3):                                                       # sapatos de borracha na ponta dos pés
        u = tempo(0.11); por(y, np.sin(2 * math.pi * np.cumsum(760 + 420 * np.sin(math.pi * u / 0.11)) / SR) * np.hanning(len(u)), 13.52 + i * 0.30, 0.045, -0.5 + 0.35 * i)
    r = tempo(1.5); por(y, filtro(G.normal(size=len(r)), [(0, 0), (1500, .1), (4200, 1), (9000, .5), (22050, 0)]) * (0.5 + 0.5 * np.sin(2 * math.pi * 6.5 * r)) * np.exp(-r * 1.5), 14.8, 0.018, 0.2)
    por(y, envelope(filtro(plateia(5.2, 46, 0.62, 31), [(0, .2), (250, 1), (1500, .7), (3500, .1), (22050, 0)]), [(0, 0), (0.25, 1), (4.6, .9), (5.1, 0)]), 16.95, 0.12)
    for i, (t, l) in enumerate(((17.35, -.7), (17.62, .5), (18.0, .7), (18.21, -.3), (18.75, -.7), (19.05, .2), (19.4, .7), (19.71, -.5), (20.05, .7), (20.33, -.2), (20.8, -.7), (21.12, .4), (21.45, .7))):
        por(y, maquina(60 + i), t, 0.20 if abs(l) == .7 else 0.11, l)
    for i in range(10):
        por(y, passo(500 + i), 17.1 + i * 0.5, 0.10, -0.15 if i % 2 else 0.15); por(y, metal(0.16, 2900 + 130 * (i % 4), (1, 1.37, 1.92, 2.6), 26, 90 + i), 17.24 + i * 0.5, 0.035)
    for i in range(12):                                                      # a coroa roda bamba até assentar: um tinido por meia volta, e as voltas são 2u + 0,9u² (igual a planos.bamboleio)
        u = (math.sqrt(4 + 1.8 * i) - 2) / 1.8; por(y, metal(0.42, 930 + 45 * (i % 2), COROA, 10.0, 20 + i), 22.0 + u, 0.15 * (1 - u / 1.72) ** 1.1 + 0.012, 0.15 if i % 2 else 0.4)
    t = tempo(1.0); b = np.sin(2 * math.pi * np.cumsum(40 + 34 * np.exp(-t * 22)) / SR) * np.exp(-t * 6); por(y, sala(b / np.abs(b).max(), 1.6, 0.4), 26.0, 0.40); return y


# ───────────────────────── mesa de som ─────────────────────────
def volume(x):
    """Volume percebido (LUFS, EBU R128), medido pelo ffmpeg."""
    r = subprocess.run(["ffmpeg", "-v", "info", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", "-af", "ebur128", "-f", "null", "-"], input=x.astype(np.float32).tobytes(), capture_output=True).stderr.decode(); return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])


def falas(filme):
    """Quando alguém fala e com que força (dB), tirado de src/game/content/filmes*.ts e de cada gravação (64 kbit/s: 8.000 bytes por segundo)."""
    r = []
    for arq in sorted((RAIZ / "src/game/content").glob("filmes*.ts")):
        t = arq.read_text(); m = re.search(rf'^  "?{re.escape(filme)}"?: \{{(.*?)^  \}},', t, re.S | re.M)
        for i, a in re.findall(r'id: "(n\d[a-z]?)", t: ([\d.]+)', m[1] if m else ""):
            v = RAIZ / f"public/audio/vozes/filme-{filme}.{i}.mp3"
            if v.exists():
                y = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32); r.append((float(a), float(a) + v.stat().st_size / 8000, forca(y)))
            else:
                print(f"{filme}: a fala {i} ainda não foi gravada")
    return r


def forca(y):
    """Força média de um som, em dB."""
    return 20 * np.log10(np.sqrt(np.mean(np.square(y))) + 1e-9)


def abaixar(x, fs, db, folga=0.0, vao=0.0):
    """Baixa `db` enquanto alguém fala, com 0,25 s para descer e 0,45 s para voltar. Se for pouco (música no auge, voz mais fraca), baixa o que faltar para a voz ficar `folga` dB acima.
    `vao`: quantos dB a mais tirar só da faixa das consoantes (1,2 a 5 kHz), que é onde o fundo encobre a fala."""
    t = np.arange(len(x)) / SR; g = np.zeros(len(x)); w = np.zeros(len(x))
    for a, b, v in fs:
        r = np.clip(np.minimum((t - a + 0.25) / 0.25, (b + 0.45 - t) / 0.45), 0, 1); w = np.maximum(w, r); g = np.maximum(g, max(db, folga + forca(x[int(a * SR):int(b * SR)].mean(1)) - v) * r)
    if vao:
        k = 10 ** (-vao / 20); x = x + (filtro(x, [(0, 1), (800, 1), (1200, k), (5000, k), (7500, 1), (22050, 1)]) - x) * w[:, None]
    return x * (10 ** (-g / 20))[:, None]


def limitar(x, teto=0.86):
    """Limitador simples: segura os picos sem estalar."""
    from numpy.lib.stride_tricks import sliding_window_view
    p = np.abs(x).max(1); n = 441; g = np.minimum(1, teto / np.maximum(sliding_window_view(np.pad(p, (n, n), mode="edge"), 2 * n + 1).max(1), 1e-9)); g = np.convolve(np.pad(g, (n // 2, n // 2), mode="edge"), np.ones(n) / n, "valid")[:len(x)]; return np.clip(x * g[:, None], -teto, teto)


def gravar(x, arq, kbps):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", "-c:a", "libmp3lame", "-b:a", f"{kbps}k", "-map_metadata", "-1", str(arq)], input=x.astype(np.float32).tobytes(), check=True)


def mixar(filme, musica, efeitos, saida, *fase, abaixa=(9.0, 6.0), folga=(0.0, 0.0), vao=0.0):
    """Os dois arquivos de um filme: acerta o volume, abaixa (`abaixa`, `folga` e `vao`, em dB) enquanto alguém fala, segura os picos e termina junto com a imagem."""
    fs = falas(filme); fim = [(0, 1), (DUR[filme] - 0.5, 1), (DUR[filme] - 0.02, 0)]
    for nome, x, alvo, db, fo, k in (("musica", musica(*fase), -16.5, abaixa[0], folga[0], 96), ("efeitos", efeitos(*fase), -22.0, abaixa[1], folga[1], 64)):
        x = envelope(x, fim); x = x * 10 ** ((alvo - volume(x)) / 20); x = limitar(abaixar(x, fs, db, fo, vao)); arq = Path(saida) / filme / f"{nome}.mp3"; arq.parent.mkdir(parents=True, exist_ok=True); gravar(x, arq, k); print(f"{filme}/{arq.name}: {len(x) / SR:.1f} s, {volume(x):.1f} LUFS, pico {np.abs(x).max():.2f}, {arq.stat().st_size // 1024} KB")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--saida", default=str(RAIZ / "public/jogo/filmes")); ap.add_argument("--filme", nargs="*", default=["vitoria", "prisao"]); a = ap.parse_args()
    for f in a.filme:
        mixar(f, *{"vitoria": (musica_vitoria, efeitos_vitoria), "prisao": (musica_prisao, efeitos_prisao)}[f], a.saida)
