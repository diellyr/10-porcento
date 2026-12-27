"""Atores dos filmes de encerramento: os mesmos bonecos do jogo, com os gestos que as cenas pedem.

    BASE_HUMANA=<base dos corpos> MEUS10_FILMES=<pasta de trabalho> python tools/filmes/atores.py <ator>…

Cada ator vira dois arquivos na pasta de trabalho: atores/<ator>.blend (malhas, materiais e expressões do rosto) e atores/<ator>.npz
(esqueleto em repouso e gestos quadro a quadro, 30 por segundo), que `palco.py` mistura na hora de filmar.
O corpo, o rosto e a roupa vêm de tools/blender (bonecos.py e elenco.py); aqui só entram os gestos, a faixa solta, o colete e o boné dos agentes.
"""
from __future__ import annotations

import math
import os
import sys
import tempfile
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent; sys.path.insert(0, str(AQUI.parent / "blender"))
import adornos as A  # noqa: E402
import bonecos as BO  # noqa: E402
import elenco as E  # noqa: E402
import gestos as G  # noqa: E402
import humano as H  # noqa: E402
import pecas as Q  # noqa: E402

PASTA = Path(os.environ.get("MEUS10_FILMES", ".")) / "atores"; FONTE = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
bl = G.bl

# bocas da fala: somam-se às expressões do jogo
BOCAS = {"boca_o": {"mouthFunnel": 0.85, "mouthPucker": 0.35, "jawOpen": 0.30}, "boca_e": {"mouthStretch*": 0.55, "jawOpen": 0.22, "mouthUpperUp*": 0.35, "mouthLowerDown*": 0.35},
         "boca_m": {"mouthPress*": 0.8, "mouthRollLower": 0.5, "mouthRollUpper": 0.4}}


# ───────────────────────── poses dos braços (mesma convenção de gestos.py: x = esquerda do personagem, y = cima, z = frente) ─────────────────────────
def poses(nome, P, B):
    C, p, k = P.C, P.p, P.k; J = H.juntas(p); S = {l: J[f"upperarm_{l}"][0] for l in "lr"}; y = lambda a: A.ret_alt(p, C.v, a); lados = (("l", 1), ("r", -1))
    um = lambda alvo, dedos, palma, polo, fecha=0.4, **o: dict(alvo=B(np.asarray(alvo, float)[None])[0], dedos=bl(dedos), palma=bl(palma), polo=bl(polo), fecha=fecha, **o)

    def fz(x, h, folga):
        q = [P.frente(x + d * k, h, 0) for d in (-0.35, 0, 0.35)]; q = [r[2] for r in q if r is not None]; return (max(q) if q else P.eixo[2] + 1.3 * k) + folga * k
    alto = lambda dx, dy, dz, fecha, dedos=(0, 1, 0.05), palma=(0, 0, 1), quais="lr": {l: um(S[l] + np.array([s * dx, dy, dz]) * k, (dedos[0] * s, dedos[1], dedos[2]), (palma[0] * s, palma[1], palma[2]), (s, -0.25, 0.1), fecha) for l, s in lados if l in quais}
    T = {
        "vitoria": lambda: alto(2.15, 4.7, 0.35, 0.95, (0.35, 0.93, 0)),                                          # braços em V, punhos fechados
        "vitoria2": lambda: alto(1.75, 2.6, 1.25, 0.95, (0.1, 0.97, 0.2)),                                        # os mesmos, recolhidos: entre os dois, comemora
        "aberto": lambda: alto(2.9, 3.4, 0.9, 0.12, (0.45, 0.85, 0.2), (-0.25, 0.1, 1)),                          # braços abertos para a multidão
        "aceno": lambda: alto(1.45, 3.1, 1.15, 0.10, (0.30, 0.95, 0.05), (0, 0, 1), "r"), "aceno2": lambda: alto(0.75, 3.15, 1.15, 0.10, (-0.35, 0.93, 0.05), (0, 0, 1), "r"),
        "rendido": lambda: alto(1.35, 1.75, 1.55, 0.06, (0.12, 0.98, 0.10), (-0.1, 0.05, 1)),                    # mãos ao alto, na altura da cabeça
        "torcida": lambda: alto(1.0, 4.9, 0.4, 0.95, (0.1, 0.98, 0)), "torcida2": lambda: alto(1.15, 3.0, 1.3, 0.95, (0.05, 0.97, 0.2)),
        "peito": lambda: {"r": um((0.45 * k, y(4.05), fz(0.45 * k, y(4.05), 0.42)), (0.88, 0.38, 0.05), (0.05, 0.05, -1), (-1, -0.55, 0.1), 0.12)},
        "palmas": lambda: {l: um((s * 0.20 * k, y(3.75), fz(0, y(3.75), 1.75)), (-0.05 * s, 0.80, 0.60), (-s, 0, 0.05), (s, -0.9, -0.1), 0.10) for l, s in lados},
        "palmas2": lambda: {l: um((s * 1.15 * k, y(3.65), fz(0, y(3.75), 1.65)), (0.10 * s, 0.75, 0.65), (-s, 0, 0.12), (s, -0.9, -0.1), 0.10) for l, s in lados},
        "algema": lambda: {l: um((s * 0.34 * k, y(1.95), fz(0, y(1.95), 0.62)), (-0.42 * s, -0.62, 0.66), (-0.55 * s, -0.25, -0.80), (s, -0.45, -0.45), 0.55) for l, s in lados},
        "entrega": lambda: {l: um((s * 0.78 * k, y(2.75), fz(0, y(2.75), 1.75)), (-0.22 * s, 0.10, 0.97), (-0.62 * s, 0.77, 0.05), (s, -0.8, -0.35), 0.30) for l, s in lados},     # segura uma marmita à frente
        "mandado": lambda: {"r": um(S["r"] + np.array([-0.15, -0.30, 3.6]) * k, (0.10, 0.90, 0.42), (0.25, -0.35, 0.90), (-0.6, -1, -0.1), 0.45, dedo={"thumb": 0.20})},
        "segura": lambda: {"l": um(S["l"] + np.array([2.45, -1.55, 1.05]) * k, (0.80, -0.05, 0.55), (0.35, 0.15, -0.90), (0.2, -1, -0.5), 0.50)},                                     # a mão que conduz: agente à direita de quem anda
        "segura2": lambda: {"r": um(S["r"] + np.array([-2.45, -1.55, 1.05]) * k, (-0.80, -0.05, 0.55), (-0.35, 0.15, -0.90), (-0.2, -1, -0.5), 0.50)},
        "trono": lambda: {l: um(S[l] + np.array([s * 0.95, -3.05, 2.35]) * k, (0.02 * s, -0.12, 0.99), (0, -1, -0.12), (s, -0.4, -0.75), 0.42) for l, s in lados},
        "radio": lambda: {"r": um((-0.95 * k, y(4.55), fz(-0.6 * k, y(4.3), 0.75)), (0.45, 0.85, 0.10), (0.75, 0.05, -0.60), (-1, -0.8, 0.0), 0.75)},
        "aponta": lambda: {"r": um(S["r"] + np.array([-0.9, 0.05, 4.4]) * k, (-0.15, 0.02, 0.98), (0.35, -0.9, 0.05), (-0.8, -0.8, 0), 0.92, dedo={"index": 0.03, "thumb": 0.55})},
    }
    r = {}
    for n in nome.split("+"):
        n, _, lado = n.partition(":"); r |= {a: b for a, b in T[n]().items() if not lado or a in lado}
    return r


# ───────────────────────── gestos de cada papel: (nome no filme, animação de base, pose dos braços, acertos) ─────────────────────────
EM_PE, ANDA, SENTA = "Idle_Loop", "Walk_Formal_Loop", "Sitting_Idle_Loop"
AVATAR = [("Vitoria", EM_PE, "vitoria"), ("Vitoria2", EM_PE, "vitoria2"), ("Aberto", EM_PE, "aberto"), ("Aceno", EM_PE, "aceno"), ("Aceno2", EM_PE, "aceno2"), ("Peito", EM_PE, "peito"), ("Rendido", EM_PE, "rendido"),
          ("Algemado", ANDA, "algema"), ("AlgemadoParado", EM_PE, "algema"), ("Andar", ANDA, None), ("Trono", SENTA, "trono"), ("TronoRendido", SENTA, "rendido"), ("Susto", "Hit_Head", None),
          ("Palmas", EM_PE, "palmas"), ("Palmas2", EM_PE, "palmas2"), ("Danca", "Dance_Loop", None)]
TORCIDA = [("Torcida", EM_PE, "torcida"), ("Torcida2", EM_PE, "torcida2"), ("Palmas", EM_PE, "palmas"), ("Palmas2", EM_PE, "palmas2"), ("Danca", "Dance_Loop", None)]
AGENTE = [("Andar", ANDA, None), ("Conduz", ANDA, "segura"), ("Conduz2", ANDA, "segura2"), ("ConduzParado", EM_PE, "segura"), ("ConduzParado2", EM_PE, "segura2"), ("Radio", EM_PE, "radio"), ("Aponta", EM_PE, "aponta"), ("Corre", "Jog_Fwd_Loop", None)]
AVATARES = {f"av{i}": dict(faixa=dict(medalha=False), _gestos=AVATAR) for i in range(1, 7)}
corpo, car, pele = E.corpo, E.car, E.pele
PF = dict(_pf=True, _gestos=AGENTE, anims=E.FALA, abre_bracos=8)
PAPEIS = {
    **AVATARES,
    "claudio": dict(_gestos=TORCIDA), "celia": dict(pose="livro", pose_fala="livro", objetos=[dict(tipo="livro", mao="l", cor=5)], _gestos=TORCIDA, anims=E.FALA),
    "augusto": dict(faixa=None, pose="frente", _gestos=[*TORCIDA, ("Solto", EM_PE, None)]),
    "pedro": dict(_gestos=[*TORCIDA, ("Mandado", EM_PE, "mandado"), ("Andar", ANDA, None)]),
    # quem festeja nas fases 2 a 7 deixa a prancheta, a pasta e o celular de lado, para bater palma e dançar; as fichas do jogo não mudam
    **{n: dict(pose=None, pose_fala=None, objetos=None, _gestos=TORCIDA) for n in ("lucia", "nelson", "rita", "edu", "sonia", "osvaldo", "heitor", "valdemar", "teodoro", "leandro", "cecilia", "ramiro", "helena", "goncalo", "vivian")},
    "iara": dict(_gestos=TORCIDA),
    "iara_solta": dict(_de="iara", pose=None, pose_fala=None, objetos=None, _gestos=TORCIDA),                    # sem a pasta de sempre: leva a bandeja dos recibos
    "celia_solta": dict(_de="celia", pose=None, pose_fala=None, objetos=None, _gestos=TORCIDA, anims=E.FALA),      # sem o caderno de sempre: leva outra coisa
    "toninho": dict(pose=None, pose_fala=None, objetos=None, _gestos=[*TORCIDA, ("Marmita", EM_PE, "entrega"), ("MarmitaAnda", ANDA, "entrega"), ("MarmitaFininho", "Crouch_Fwd_Loop", "entrega"), ("Rendido", EM_PE, "rendido")]),
    "juninho": dict(_gestos=TORCIDA), "joana": dict(pose=None, pose_fala=None, objetos=None, _gestos=TORCIDA), "guardiao": dict(_gestos=[]),
    **{f"fig_{n}": dict(_gestos=TORCIDA, anims=E.FIGURA) for n in ("enfermeira", "enfermeiro", "senhora", "senhor", "moca", "rapaz", "servidora", "servidor", "crianca", "operario")},
    # agentes: gente comum, de preto, com colete e boné; só o texto identifica, sem brasão
    "agente1": dict(PF, receita=corpo("m", 0.32, {"caucasian": 0.7, "african": 0.3}, 0.05, 0.65, head_square=0.5, chin_width_incr=0.6, chin_prominent_incr=0.3, nose_hump_incr=0.3, neck_scale_horiz_incr=0.4),
                    car=car(1.82, 1.52, (1.02, 1.0, 1.0), 1.28, 1.16, 0.84, 0.46, olhos=(1.24, 1.24), nariz=(1.14, 1.08, 1.18), extra=[E.queixo(-0.04, 0.08), E.arcada(-0.02, 0.05)]),
                    pele=pele("m", 0.32, "#c68d64", rubor=0.18, sombra=0.24), olho="#2d1c12", roupas=[E.camiseta("#16181d", "#22262e", "04")], **E.BOTA("#17171a"), cabelo="short01", cabelo_cor="#1d1510", cabelo_fica=E.sob_capacete, sobrancelha="eyebrow009", sobrancelha_cor="#1b130e",
                    barba=dict(estilo="curta"), barba_cor="#1f1712"),
    "agente2": dict(PF, receita=corpo("f", 0.28, {"caucasian": 0.5, "african": 0.5}, 0.0, 0.45, head_oval=0.4, lr_cheek_bones_incr=0.6, chin_prominent_incr=0.3), car=car(1.70, 1.56, (1.0, 1.01, 1.0), 1.18, 1.10, 0.84, 0.40, olhos=(1.32, 1.34), boca=(1.08, 1.08, 1.05)),
                    pele=pele("f", 0.28, "#a9724f", rubor=0.16, labios=("#94453f", 0.45)), olho="#2a1a10", roupas=[E.baby_look("#16181d", "#22262e")], **E.BOTA("#17171a"), cabelo="ponytail01", cabelo_cor="#1d140f", cabelo_fica=lambda c: (c[:, 1] < 7.70),
                    sobrancelha="eyebrow002", sobrancelha_cor="#17100c", cilios="eyelashes02"),
    "agente3": dict(PF, receita=corpo("m", 0.40, {"african": 1.0}, 0.10, 0.5, head_oval=0.4, chin_prominent_incr=0.3, lr_cheek_bones_incr=0.4, neck_scale_horiz_incr=0.3), car=car(1.79, 1.52, (1.0, 1.0, 1.0), 1.28, 1.14, 0.85, 0.46, olhos=(1.24, 1.26), nariz=(1.20, 1.08, 1.14)),
                    pele=pele("m", 0.40, "#74492f", escura=True, rubor=0.10), olho="#2a1a10", roupas=[E.camiseta("#16181d", "#22262e", "04")], **E.BOTA("#17171a"), raspado=("#17100c", 0.85), cabelo_cor="#17100c", sobrancelha="eyebrow009", sobrancelha_cor="#17100c"),
}


# ───────────────────────── colete e boné ─────────────────────────
def letreiro(texto, arq, w=1024, h=None, cor=(247, 201, 40), linhas=1):
    """Texto amarelo sobre fundo transparente, do tamanho da estampa."""
    from PIL import Image, ImageDraw, ImageFont
    h = h or w // 3; im = Image.new("RGBA", (w, h), (*cor, 0)); d = ImageDraw.Draw(im); ls = texto.split("|"); t = h // len(ls)
    for i, l in enumerate(ls):
        f = 10
        while True:
            a = ImageFont.truetype(FONTE, f + 2).getbbox(l)
            if a[2] - a[0] > w * 0.94 or a[3] - a[1] > t * 0.80:
                break
            f += 2
        fo = ImageFont.truetype(FONTE, f); a = fo.getbbox(l); d.text(((w - a[2] - a[0]) / 2, i * t + (t - a[3] - a[1]) / 2), l, font=fo, fill=(*cor, 255))
    im.save(arq); return arq


def estampa(ex, P, chave, x0, x1, y0, y1, frente, folga, n=(28, 10)):
    """Retalho com o letreiro, assentado sobre a roupa (raio a raio) na frente ou nas costas."""
    s = 1 if frente else -1; u = np.linspace(0, 1, n[0] + 1); w = np.linspace(0, 1, n[1] + 1); v, uv = [], []; b = ex.superficie
    for j in w:
        for i in u:
            x, h = x0 + (x1 - x0) * i, y0 + (y1 - y0) * j; q = Q.raio(b, np.array([x, h, 0.0]), (0, 0, s)); v.append([x, h, (q[2] if q is not None else np.nan)]); uv.append([i if frente else 1 - i, j])
    v = np.array(v); m = n[0] + 1; z = v[:, 2].reshape(-1, m); z = np.where(np.isnan(z), np.nanmedian(z), z)
    from scipy.ndimage import gaussian_filter, maximum_filter, minimum_filter
    z = gaussian_filter((maximum_filter if frente else minimum_filter)(z, 3), 1.0); v[:, 2] = z.ravel() + s * folga * P.k; f = [[j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i][::s] for j in range(n[1]) for i in range(n[0])]
    ex.por(chave, v, f, P.pesos(v), 0, np.array(uv))


def colete_pf(ex, P):
    """Colete preto fechado na frente, com POLÍCIA FEDERAL no peito e nas costas."""
    Q.colete(ex, P, 3, (), decote=0.0, fenda=-9.0, folga=0.10, mat="colete"); V, F, _, _ = ex.d["colete"]; ex.superficie = Q.bvh(np.concatenate(V), F); y = lambda a: A.ret_alt(P.p, P.C.v, a); k = P.k
    estampa(ex, P, "letreiro_frente", -1.12 * k, 1.12 * k, y(3.35), y(4.45), True, 0.022); estampa(ex, P, "letreiro_costas", -1.25 * k, 1.25 * k, y(3.45), y(4.95), False, 0.022)
    for s in (-1, 1):                                                      # bolsos de carregador, à frente e embaixo
        for x in (0.42, 0.98):
            q = Q.raio(ex.superficie, np.array([s * x * k, y(2.15), 0.0]), (0, 0, 1))
            if q is not None:
                n = np.array([s * x * 0.25, 0, 1.0]); n /= np.linalg.norm(n); u = np.cross([0, 1.0, 0], n); v, f = Q.caixa(q + n * 0.09 * k, u, np.array([0, 1.0, 0]), n, 0.22 * k, 0.40 * k, 0.12 * k, 0.05 * k); ex.por("colete", v, f, P.pesos(np.tile(q, (len(v), 1))), 3)


def bone(ex, p, C, k, so_cab, cor=3, tomba=-7):
    """Boné preto: copa em gomos, botão, aba curva para a frente e as letras PF."""
    m = (C.W[:13380, C.ossos.index("head")] > 0.9) & (C.v[:13380, 1] > 7.72); q = p[:13380][m]; lo, hi = q.min(0), q.max(0); c = np.array([0, lo[1] + 0.02 * k, (lo[2] + hi[2]) / 2]); rx, rz, h = (hi[0] - lo[0]) / 2 + 0.13 * k, (hi[2] - lo[2]) / 2 + 0.13 * k, hi[1] - c[1] + 0.15 * k
    t = math.radians(tomba); R = np.array([[1, 0, 0], [0, math.cos(t), -math.sin(t)], [0, math.sin(t), math.cos(t)]]); por = lambda mat, V, F, cc=cor, uv=None: ex.por(mat, c + (np.asarray(V) - c) @ R.T, F, np.repeat(so_cab, len(V), 0), cc, uv)
    N = 48; a = np.arange(N) / N * 2 * math.pi; s = np.linspace(0, math.pi / 2, 11); pf = [(0.985, -0.16), (1.0, -0.12)] + [(math.cos(x) ** 0.72, math.sin(x) ** 0.94) for x in s]; gomo = 1 - 0.018 * np.abs(np.cos(a * 3)) ** 12
    V = np.concatenate([np.stack([c[0] + r * rx * gomo * np.sin(a), np.full(N, c[1] + y * h), c[2] + r * rz * gomo * np.cos(a)], 1) for r, y in pf]); por("colete", V, [[i * N + j, i * N + (j + 1) % N, (i + 1) * N + (j + 1) % N, (i + 1) * N + j] for i in range(len(pf) - 1) for j in range(N)])
    v, f = Q.esfera(c + np.array([0, h * 1.01, 0]), 0.07 * k, 12, 6, 0.6); por("colete", v, f)
    b = np.linspace(-1.12, 1.12, 25); d = np.linspace(0, 1, 7); V = []                                             # aba
    for i in d:
        av = 1 + i * 0.62 * np.cos(b * 0.80) ** 0.9; V.append(np.stack([c[0] + rx * np.sin(b) * (1 + 0.05 * i), c[1] - 0.10 * h - 0.06 * k * i - 0.24 * k * (np.sin(b) ** 2) * i, c[2] + rz * np.cos(b) * av + 0.02 * k], 1))
    V = np.concatenate(V); m_ = len(b); F = [[i * m_ + j, (i + 1) * m_ + j, (i + 1) * m_ + j + 1, i * m_ + j + 1] for i in range(len(d) - 1) for j in range(m_ - 1)]; e = np.array([0, 0.035 * k, 0]); K = len(V)
    borda = [j for j in range(m_)] + [i * m_ + m_ - 1 for i in range(1, len(d))] + [(len(d) - 1) * m_ + j for j in range(m_ - 2, -1, -1)] + [i * m_ for i in range(len(d) - 2, 0, -1)]
    por("colete", np.concatenate([V + e, V - e]), F[:] + [[x + K for x in g[::-1]] for g in F] + [[borda[i], borda[(i + 1) % len(borda)], borda[(i + 1) % len(borda)] + K, borda[i] + K] for i in range(len(borda))])
    b = np.linspace(-0.44, 0.44, 13); ys = np.linspace(0.10, 0.62, 6); V = np.concatenate([np.stack([c[0] + rx * (math.cos(math.asin(min(1, z / 0.94 * 0.94))) ** 0.72) * 1.012 * np.sin(b), np.full(13, c[1] + z * h), c[2] + rz * (math.cos(math.asin(z)) ** 0.72) * 1.012 * np.cos(b)], 1) for z in ys])
    uv = np.array([[i / 12, j / 5] for j in range(6) for i in range(13)]); por("letreiro_bone", V, [[j * 13 + i, j * 13 + i + 1, (j + 1) * 13 + i + 1, (j + 1) * 13 + i] for j in range(5) for i in range(12)], 0, uv)


# ───────────────────────── ligação com a linha de produção do jogo ─────────────────────────
class Pares(dict):
    """Lista de (animação da biblioteca, gesto): a mesma animação pode dar vários gestos."""

    def __init__(s, pares):
        super().__init__(pares); s.pares = list(pares)

    def items(s):
        return s.pares


def curvas(ac):
    """Curvas de uma ação, no formato em camadas do Blender 5."""
    return [c for camada in ac.layers for t in camada.strips for g in t.channelbags for c in g.fcurves]


DEDOS = ("hand", "thumb", "index", "middle", "ring", "pinky")


def palmas(malhas):
    """A base de pele escura traz a palma num bege quase cinza, que na luz fria das cenas parece uma luva. Aqui ela ganha o tom das costas da mão, um pouco mais claro.
    Quem não tem esse bege fica como está. Devolve quanto da mão mudou de cor."""
    from PIL import Image, ImageDraw, ImageFilter
    for o in malhas:
        me = o.data; ks = [k for k, m in enumerate(me.materials) if m and m.name.startswith("pele")]; g = {v.index for v in o.vertex_groups if any(d in v.name.lower() for d in DEDOS)}
        if not ks or not g:
            continue
        img = next(n.image for n in me.materials[ks[0]].node_tree.nodes if n.type == "TEX_IMAGE"); W, H_ = img.size; px = np.empty(W * H_ * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(H_, W, 4); w = np.array([sum(e.weight for e in v.groups if e.group in g) for v in me.vertices]); me.calc_loop_triangles(); uv = me.uv_layers.active.data; m = Image.new("L", (W, H_)); d = ImageDraw.Draw(m)
        for t in me.loop_triangles:
            if t.material_index in ks and max(w[v] for v in t.vertices) > 0.02:
                d.polygon([(uv[k].uv[0] * W, uv[k].uv[1] * H_) for k in t.loops], fill=255)
        so = np.asarray(m) > 0; m = np.asarray(m.filter(ImageFilter.MaxFilter(7))) > 0; c = px[..., :3]; Y = c @ np.array([0.2126, 0.7152, 0.0722], np.float32); s = (c.max(2) - c.min(2)) / np.maximum(c.max(2), 1e-3); p20, p55, p75 = np.percentile(Y[so], (20, 55, 75)); palma, costas = so & (Y > p75), so & (Y > p20) & (Y < p55); S0 = float(np.median(s[costas]))
        if np.median(Y[costas]) > 0.50 or S0 - np.median(s[palma]) < 0.12:      # pele clara, ou palma que já tem a cor da pele
            return 0.0
        tom = np.median(c[costas], 0) * 1.20 + 0.035 * np.array([1.0, 0.55, 0.50]); k = np.clip((S0 - 0.02 - s) / 0.08, 0, 1) * m; k = np.asarray(Image.fromarray((k * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)), np.float32)[..., None] / 255 * m[..., None]
        nova = tom * (Y[..., None] / np.median(Y[palma])) ** 0.8; px[..., :3] = np.clip(c * (1 - k) + nova * k, 0, 1); img.pixels.foreach_set(px.ravel()); img.update(); img.file_format = "PNG"; img.pack(); return float(k.sum() / m.sum())
    return 0.0


def ler_gestos(arm):
    import bpy
    from collections import defaultdict
    ossos = [b.name for b in arm.data.bones]; r = dict(ossos=np.array(ossos), pai=np.array([ossos.index(b.parent.name) if b.parent else -1 for b in arm.data.bones]),
                                                      R=np.array([np.array(b.matrix_local.to_3x3()) for b in arm.data.bones]), H=np.array([np.array(b.head_local) for b in arm.data.bones]))
    for ac in bpy.data.actions:
        f1 = int(round(ac.frame_range[1])); q = np.zeros((f1, len(ossos), 4)); q[..., 0] = 1; l = np.zeros((f1, 3)); por = defaultdict(dict)
        for c in curvas(ac):
            por[c.data_path][c.array_index] = c
        for cam, cs in por.items():
            n = cam.split('"')[1]
            for i, c in cs.items():
                v = np.array([c.evaluate(x) for x in range(1, f1 + 1)])
                if cam.endswith("rotation_quaternion"):
                    q[:, ossos.index(n), i] = v
                elif n == "pelvis":
                    l[:, i] = v
        r[f"q_{ac.name}"] = (q / np.linalg.norm(q, axis=2, keepdims=True)).astype(np.float32); r[f"l_{ac.name}"] = l.astype(np.float32)
    return r


def montar(ator, tmp):
    import bpy
    papel = dict(PAPEIS[ator]); gestos = papel.pop("_gestos"); pf = papel.pop("_pf", False); base = papel if "receita" in papel else {**BO.ficha(papel.pop("_de", ator)), **papel}; cap = {}
    if not base.get("pose"):
        base["pose"] = "__nada__"
    orig = dict(ficha=BO.ficha, poses=G.poses, esq=H.esqueleto, mal=A.Extras.malhas, faixa=A.faixa, colete=Q.colete); BO.EXPR.update(BOCAS)

    def poses_(nome, P, B):
        cap.update(P=P, B=B); return {} if nome == "__nada__" else orig["poses"](nome, P, B)

    def esqueleto_(nome, p, chao, anims, malhas_v, abre=0.0, passo=1, ajustes=None, guarda=None):
        pares, aj = list(anims.items()), dict(ajustes or {}); reto = aj.get("Parado", {}).get("postura")
        for destino, origem, pose, *mais in gestos:
            pares.append((origem, destino)); a = {**({k: v for k, v in aj.get("Sentado", {}).items() if k != "maos_no_colo"} if origem == SENTA else {}), "fecha_mao": 0.40, **(mais[0] if mais else {})}
            if origem == EM_PE and reto:
                a["postura"] = reto
            if pose:
                a["pose"] = poses(pose, cap["P"], cap["B"])
            aj[destino] = a
        arm, ordem = orig["esq"](nome, p, chao, Pares(pares), malhas_v, abre, passo=1, ajustes=aj, guarda=guarda); return arm, ordem

    def malhas_(self, N, mats, B):
        novos = {}
        for k in self.d:
            if k in mats:
                continue
            if k.startswith("faixa_"):
                novos[k] = mats[k[6:]]
            elif k == "colete":
                novos[k] = BO.material("colete", BO.T.hexrgb("#101216"), rug=0.62)
            elif k.startswith("letreiro_"):
                texto, w, h = {"letreiro_frente": ("POLÍCIA|FEDERAL", 1024, 500), "letreiro_costas": ("POLÍCIA|FEDERAL", 1024, 610), "letreiro_bone": ("PF", 512, 320)}[k]; m = BO.material(k, rug=0.5, tex=letreiro(texto, f"{tmp}/{k}.png", w, h), alfa=True); novos[k] = m
        if pf and "colete" in self.d:
            mats["colete"] = novos.get("colete") or BO.material("colete", BO.T.hexrgb("#101216"), rug=0.62)
        mats.update(novos); return orig["mal"](self, N, mats, B)

    def faixa_(ex, *a, **k):                                               # a faixa sai em malhas próprias: aparece só nas cenas da posse
        por = ex.por; ex.por = lambda mat, *b, **c: por("faixa_" + mat, *b, **c)
        try:
            orig["faixa"](ex, *a, **k)
        finally:
            ex.por = por
    BO.ficha = lambda n: base; G.poses = poses_; H.esqueleto = esqueleto_; A.Extras.malhas = malhas_; A.faixa = faixa_
    if pf:                                                                 # o colete entra no lugar do colete comum; o boné, no do capacete
        base["colete"] = dict(cor=None); base["capacete"] = 3; capac = Q.capacete; Q.capacete = lambda ex, p, C, k, so_cab, cor: bone(ex, p, C, k, so_cab)

        def colete_(ex, P, cor=None, *a, **k):
            return colete_pf(ex, P) if cor is None else orig["colete"](ex, P, cor, *a, **k)
        Q.colete = colete_
    try:
        arm, partes = BO.construir(ator, tmp, True)
    finally:
        BO.ficha, G.poses, H.esqueleto, A.Extras.malhas, A.faixa, Q.colete = (orig[k] for k in ("ficha", "poses", "esq", "mal", "faixa", "colete"))
        if pf:
            Q.capacete = capac
    PASTA.mkdir(parents=True, exist_ok=True); np.savez_compressed(PASTA / f"{ator}.npz", **ler_gestos(arm)); arm.animation_data_clear()
    for ac in list(bpy.data.actions):
        bpy.data.actions.remove(ac)
    for m in bpy.data.materials:                                           # cabelo, barba e cachos: recorte seco, como no jogo
        if m.name.startswith(("cabelo", "barba", "cachos", "cilio")) and m.node_tree:
            b = m.node_tree.nodes.get("Principled BSDF"); l = b.inputs["Alpha"].links if b else ()
            if l:
                s = l[0].from_socket; f = m.node_tree.nodes.new("ShaderNodeMath"); f.operation = "GREATER_THAN"; f.inputs[1].default_value = 0.38; m.node_tree.links.new(s, f.inputs[0]); m.node_tree.links.new(f.outputs[0], b.inputs["Alpha"])
    arm.name = "Esqueleto"; bpy.ops.file.pack_all(); palmas(partes); bpy.ops.wm.save_as_mainfile(filepath=str(PASTA / f"{ator}.blend"), compress=True, check_existing=False)
    print("ator", ator, sum(len(o.data.polygons) for o in partes), "faces", (PASTA / f"{ator}.blend").stat().st_size // 1024, "KB", flush=True)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--palmas"]:                                          # só a cor das palmas, em atores já montados
        import bpy
        for nome in sys.argv[2:]:
            f = PASTA / f"{nome}.blend"; bpy.ops.wm.open_mainfile(filepath=str(f)); q = palmas([o for o in bpy.data.objects if o.type == "MESH"]); print("palmas", nome, f"{q:.0%}", flush=True)
            if q:
                bpy.ops.wm.save_as_mainfile(filepath=str(f), compress=True, check_existing=False)
        sys.exit()
    for nome in sys.argv[1:]:
        with tempfile.TemporaryDirectory() as pasta_tmp:
            montar(nome, pasta_tmp)
