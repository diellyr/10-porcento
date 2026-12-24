"""Bonecos do MEUS 10% (2ª geração), gerados por `humano.py` + `pintura.py`. As fichas do elenco ficam em `elenco.py`.

    python tools/blender/bonecos.py <nome> [--saida pasta] [--sem-anim]

Exporta <nome>.glb com malha, texturas, 9 expressões faciais e as animações da ficha. As versões que o jogo carrega — <nome>-sala.glb (leve, para as
salas) e <nome>-busto.glb (para as conversas) — saem desse arquivo: `node tools/blender/versoes.mjs <pasta dos completos> public/jogo/3d/elenco <nome>…`.
"""
import argparse
import math
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import numpy as np  # noqa: E402

import adornos as A  # noqa: E402
import barba as F  # noqa: E402
import cabelo as K  # noqa: E402
import gestos as G  # noqa: E402
import humano as H  # noqa: E402
import pecas as Q  # noqa: E402
import pintura as T  # noqa: E402

SYS, TERNOS, OCULOS = H.BASE / "sys", H.BASE / "suits01" / "clothes", H.BASE / "oculos" / "clothes"
ANIMS = {"Idle_Loop": "Parado", "Idle_Talking_Loop": "Falando", "Dance_Loop": "Comemorar", "Death01": "Derrota", "Walk_Formal_Loop": "Andar",
         "PickUp_Table": "Coletar", "Sitting_Idle_Loop": "Sentado", "Hit_Head": "Susto", "Interact": "Interagir"}

# a biblioteca anima o punho fechado; aqui a mão fica relaxada, menos quando precisa segurar algo ou comemorar
FECHA = {"Parado": 0.38, "Sentado": 0.38, "Andar": 0.42, "Falando": 0.22, "Derrota": 0.25, "Susto": 0.10, "Comemorar": 0.9, "Coletar": 0.8, "Interagir": 0.6}

LABIO = 523                                                                # ponto mais alto do lábio de baixo na malha base
# expressões: mesmas chaves que o jogo já usa, compostas com as unidades faciais CC0
EXPR = {
    "piscar": {"eyeBlink*": 1.0},
    "olhos_abertos": {"eyeWide*": 1.0, "browOuterUp*": 0.15},
    "sorriso": {"mouthSmile*": 1.0, "cheekSquint*": 0.55, "mouthUpperUp*": 0.95, "mouthLowerDown*": 0.6, "mouthDimple*": 0.3},
    "boca_aberta": {"jawOpen": 0.78, "mouthFunnel": 0.10, "mouthUpperUp*": 0.35},
    "boca_triste": {"mouthFrown*": 1.5, "mouthShrugLower": 0.6, "browInnerUp": 0.2},
    "sobrancelha_raiva": {"browDown*": 1.6, "noseSneer*": 1.0, "eyeSquint*": 0.6},
    "sobrancelha_surpresa": {"browInnerUp": 2.0, "browOuterUp*": 0.95},
    "sobrancelha_medo": {"browInnerUp": 1.3, "mouthStretch*": 0.35},
    "iris_grande": {},
}

BONECOS = {
    "gestor": dict(
        receita={
            "caucasian-male-old": 0.5, "caucasian-male-young": 0.5,
            "universal-male-old-averagemuscle-maxweight": 0.5, "universal-male-young-averagemuscle-maxweight": 0.5,
            "stomach-pregnant-incr": 0.95, "measure-shoulder-dist-incr": 0.7, "head-fat-incr": 0.8, "head-square": 0.3, "lr:cheek-volume-incr": 0.9, "lr:cheek-bones-incr": 0.5,
            "chin-width-incr": 1.0, "chin-prominent-incr": 0.8, "chin-height-incr": 0.5, "chin-cleft-incr": 0.8, "neck-double-incr": 1.0,
            "nose-volume-incr": 0.8, "nose-point-width-incr": 0.8, "nose-point-up": 0.4, "mouth-scale-horiz-incr": 0.7, "mouth-lowerlip-volume-incr": 0.5,
            "lr:eye-bag-incr": 0.7, "lr:ear-scale-incr": 0.5, "lr:ear-wing-incr": 0.6, "mouth-laugh-lines-out": 0.6,
        },
        car=dict(altura=1.72, cabeca=1.72, cabeca_eixos=(1.05, 0.96, 1.0), pescoco=0.55, mao=1.34, pe=1.18, perna=0.74, escultura=[
            ("escala", (0.31, 7.28, 1.25), (0.30, 0.26, 0.45), (1.34, 1.42, 1.25)),         # olhos grandes
            ("escala", (0, 6.93, 1.55), (0.26, 0.24, 0.35), (1.55, 1.35, 1.45)),             # nariz de batata
            ("escala", (0, 6.68, 1.40), (0.46, 0.24, 0.50), (1.22, 1.15, 1.08)),             # bocão
            ("mover", (0, 6.22, 1.35), (0.42, 0.26, 0.40), (0, -0.10, 0.20)),                # queixo projetado
            ("mover", (0.62, 6.62, 0.95), (0.34, 0.42, 0.50), (0.17, -0.02, 0.05)),          # papada e bochecha
            ("mover", (0, 8.45, 0.40), (0.95, 0.60, 1.10), (0, -0.20, 0)),                   # testa mais baixa
            ("mover", (0.34, 7.50, 1.42), (0.30, 0.14, 0.25), (0, 0.02, 0.07)),              # arcada
        ]),
        pele=dict(arq="middleage_caucasian_male/middleage_lightskinned_male_diffuse.png", tom="#dca183", detalhe=0.5, tintas=[
            ((0.52, 6.92, 1.25), (0.26, 0.22, 0.4), "#b2412f", 0.30), ((0, 6.92, 1.65), (0.20, 0.17, 0.3), "#b83c2c", 0.36), ((0.88, 7.0, 0.2), (0.2, 0.35, 0.4), "#b5402f", 0.35),
            ((0, 6.45, 1.35), (0.62, 0.22, 0.6), "#6d5a55", 0.30), ((0, 6.80, 1.55), (0.30, 0.06, 0.2), "#6d5a55", 0.22)]),
        olho="#38200f", roupa=TERNOS / "toigo_male_suit_3" / "toigo_male_suit_3.mhclo", roupa_tex=("NewSuit3.png", "NewSuit3-norm.png"), roupa_cor="#2b3049",
        sapato="shoes03", cabelo="short04", cabelo_cor="#1d130f", cabelo_esc=[("mover", (0, 8.35, 0.95), (0.75, 0.55, 0.60), (0, 0.34, 0.22)), ("mover", (0, 8.5, 0.2), (0.8, 0.5, 0.8), (0, 0.16, 0))],
        sobrancelha="eyebrow009", sobrancelha_esc=(1.12, 1.45, 1.0), abre_bracos=6, paleto=True, calca=12, faixa=True, cifrao=True, anel=True, relogio=True,
    ),
    "celia": dict(                                                       # Dona Célia: cabelo cacheado grisalho, óculos redondos, blusa laranja (ficha do jogo)
        receita={
            "african-female-old": 0.55, "african-female-young": 0.45,
            "universal-female-old-averagemuscle-maxweight": 0.62, "universal-female-young-averagemuscle-maxweight": 0.30, "universal-female-old-averagemuscle-averageweight": 0.08,
            "head-round": 0.5, "head-fat-incr": 0.45, "lr:cheek-volume-incr": 0.5, "lr:cheek-bones-incr": 0.6, "chin-prominent-incr": 0.35, "neck-double-incr": 0.35,
            "lr:eye-bag-incr": 0.35, "mouth-laugh-lines-out": 0.45, "mouth-angles-up": 0.35, "head-age-incr": 0.35,
        },
        car=dict(altura=1.60, cabeca=1.62, cabeca_eixos=(1.03, 0.97, 1.0), pescoco=0.5, mao=1.22, pe=1.12, perna=0.80, escultura=[
            ("escala", (0.31, 7.28, 1.25), (0.30, 0.26, 0.45), (1.36, 1.42, 1.25)),         # olhos grandes atrás das lentes
            ("escala", (0, 6.68, 1.40), (0.42, 0.22, 0.45), (1.14, 1.06, 1.05)),             # boca larga e afetuosa
            ("mover", (0.60, 6.85, 1.05), (0.32, 0.34, 0.45), (0.08, 0.03, 0.06)),           # maçãs do rosto altas
            ("mover", (0, 6.28, 1.30), (0.34, 0.24, 0.40), (0, -0.02, 0.10)),                # queixo firme
        ]),
        pele=dict(arq="old_african_female/old_darkskinned_female_diffuse.png", tom="#93614a", detalhe=0.6, teto=1.22, tintas=[
            ((0.52, 6.95, 1.25), (0.25, 0.20, 0.4), "#a2402f", 0.24), ((0, 6.62, 1.55), (0.27, 0.085, 0.3), "#8e2f30", 0.42), ((0, 6.93, 1.65), (0.16, 0.13, 0.3), "#9a4231", 0.15)]),
        olho="#2f1b10", roupa=SYS / "clothes/female_elegantsuit01/female_elegantsuit01.mhclo", roupa_tex=("female_elegantsuit01_diffuse.png", "female_elegantsuit01_normal.png"),
        roupa_partes={1: ("#d85c08", "#ffe9d2"), 0: ("#33284a", None)}, saia=0, sapato="shoes04", sapato_partes={"meia": None, "couro": "#5a2a22"},
        cachos=dict(passo=0.215), cabelo_cor="#a9a59e", sobrancelha="eyebrow003", sobrancelha_cor="#4a423d", sobrancelha_esc=(1.05, 1.25, 1.0),
        sem_anims=("Derrota",), ajustes={"Sentado": {"joelhos": 0.062, "maos_no_colo": 26}}, oculos=dict(arq="toigo_round_glasses_leopard", lentes=(13, 23), armacao="#7a2f1d", lente="#9fb3bd", alfa=0.04, escala=1.10), abre_bracos=5, brincos=True, colar=True, cracha="CONSELHO DE SAÚDE",
    ),
    "guardiao": dict(                                                    # Guardião do Cofre: arte conceitual do usuário (2,10 m, barba branca, óculos escuros, armadura preta e dourada, capa roxa)
        receita={
            "caucasian-male-old": 0.75, "caucasian-male-young": 0.25, "universal-male-old-maxmuscle-maxweight": 0.65, "universal-male-old-maxmuscle-averageweight": 0.35,
            "measure-shoulder-dist-incr": 1.0, "head-square": 0.7, "head-fat-incr": 0.3, "lr:cheek-bones-incr": 0.8, "chin-width-incr": 0.8, "chin-prominent-incr": 0.6, "neck-double-incr": 0.3,
            "nose-volume-incr": 0.6, "nose-hump-incr": 0.5, "mouth-angles-down": 0.5, "eyebrows-trans-down": 0.5, "lr:ear-scale-incr": 0.4, "lr:eye-bag-incr": 0.6, "head-age-incr": 0.5,
        },
        car=dict(altura=2.10, cabeca=1.42, cabeca_eixos=(1.04, 0.98, 1.0), pescoco=0.6, mao=1.42, pe=1.30, perna=0.80, escultura=[
            ("escala", (0, 6.95, 1.55), (0.24, 0.26, 0.35), (1.45, 1.30, 1.40)),             # nariz grande
            ("mover", (0, 6.25, 1.32), (0.44, 0.28, 0.42), (0, -0.06, 0.14)),                # queixo largo sob a barba
            ("mover", (0.34, 7.48, 1.42), (0.34, 0.14, 0.25), (0, -0.04, 0.12)),             # arcada pesada
            ("mover", (0.62, 6.70, 0.95), (0.34, 0.36, 0.50), (0.10, 0, 0.03)),
        ]),
        pele=dict(arq="old_caucasian_male/old_lightskinned_male_diffuse.png", tom="#cf977a", detalhe=0.6, tintas=[
            ((0.52, 6.98, 1.25), (0.26, 0.20, 0.4), "#a83a2a", 0.26), ((0, 6.95, 1.65), (0.20, 0.17, 0.3), "#ad3627", 0.30), ((0.88, 7.0, 0.2), (0.2, 0.35, 0.4), "#a83a2a", 0.28)]),
        olho="#4a3a2c", sapato="shoes03", cabelo="short04", cabelo_cor="#8f8b86", contraste_fios=0.9, sobrancelha="eyebrow009", sobrancelha_cor="#d9d4cc", sobrancelha_esc=(1.18, 3.0, 1.0), sobrancelha_mover=(0, 0.15, 0.07),
        barba=dict(volume=1.0), barba_cor="#cfcac2",
        oculos=dict(arq="spamrakuen_sagerfrogs_glasses_01", lentes=(0, 1), armacao="#17141c", lente="#08070b", alfa=0.96, escala=1.14, rug=0.22, mover=(0, -0.025, 0.17)),
        armadura=dict(metal="#1b1722", couro="#1d1618", malha="#241d30"), capa="#54208a", abre_bracos=14,
    ),
}


def ficha(nome):
    """Ficha do personagem no formato atual: roupas em lista (os três primeiros bonecos têm uma só, em chaves soltas)."""
    import elenco
    c = dict(BONECOS.get(nome) or elenco.ELENCO[nome])
    if "roupas" not in c:
        c["roupas"] = [dict(arq=c["roupa"], tex=c["roupa_tex"], cor=c.get("roupa_cor"), partes=c.get("roupa_partes", {}), **({"paleto": True} if c.get("paleto") else {}), **({"saia": c["saia"]} if "saia" in c else {}), **({"calca": c["calca"]} if "calca" in c else {}))] if c.get("roupa") else []
    return c


def envolver(v, faces, il, ilha, onde, folga):
    """A peça de fora (ilha) passa sempre por fora da de dentro: a barra do paletó ou do jaleco nunca é furada pela calça."""
    from mathutils import Vector
    f1, f0 = [f for f, i in zip(faces, il) if i == ilha], [f for f, i in zip(faces, il) if i != ilha]; vj = np.unique(np.concatenate(f1)); vj = vj[onde[vj]]; b = Q.bvh(v, f0); v = v.copy(); c = np.array([0, np.median(v[vj, 2])]); d = v[vj][:, [0, 2]] - c; r = np.linalg.norm(d, axis=1); d /= np.maximum(r[:, None], 1e-6); falta = np.zeros(len(v))
    for i, u, a in zip(vj, d, r):
        for dy in (-0.12, 0, 0.12):
            h = b.ray_cast(Vector((c[0] + u[0] * 9, v[i, 1] + dy, c[1] + u[1] * 9)), Vector((-u[0], 0, -u[1])))[0]
            if h is not None:
                falta[i] = max(falta[i], (h.x - c[0]) * u[0] + (h.z - c[1]) * u[1] + folga - a)
    m = np.zeros(len(v)); m[vj] = 1; liso = H.alisar(falta[:, None], f1, m, 8)[:, 0]; k = np.maximum(liso, falta)[vj]; v[vj, 0] += d[:, 0] * k; v[vj, 2] += d[:, 1] * k; return v


CASAS = {"toigo_male_suit_3": (range(8515, 8527), (3347, 8514, 3355, 3354, 8513, 3362))}      # casa de botão aberta na lapela esquerda: de perto parecia um rasgo


def vestir(r, p, C, n, tmp):
    """Uma roupa no corpo: ajusta, corrige o caimento, repinta as partes e tira as que esta ficha não usa."""
    pe = H.Peca(r["arq"]); pasta = Path(r["arq"]).parent
    if Path(r["arq"]).stem in CASAS:
        pe.tapar(*CASAS[Path(r["arq"]).stem])
    il = T.cartas(pe.f); v, w = pe.ajustar(p), pe.pesos(); q = pe.ajustar(C.v)
    if r.get("paleto") is not None and r["paleto"] is not False:
        v, w = H.paleto(pe, v, w, il, None if r["paleto"] is True else r["paleto"])
    if type(r.get("paleto")) is int or r.get("paleto") is True:            # lapela, beira da frente e axila: o ajuste ao corpo embaralha as camadas finas
        k = np.bincount(il).argmax() if r["paleto"] is True else r["paleto"]; fs = [f for f, i in zip(pe.f, il) if i == k]; ax = np.abs(q[:, 0]); axila = H.suave(ax, 1.0, 1.3) * H.suave(-ax, -2.9, -2.4) * H.suave(q[:, 1], 2.9, 3.4) * H.suave(-q[:, 1], -5.2, -4.7)
        v = H.molde(pe, v, fs, np.maximum(axila, H.suave(q[:, 2], 0.35, 0.7) * H.suave(-ax, -1.8, -1.4) * H.suave(q[:, 1], 0.6, 1.4)))
        no = np.zeros(len(v)); no[np.unique(np.concatenate(fs))] = 1; w = H.alisar(w, fs, axila * no, 10); w /= np.maximum(w.sum(1, keepdims=True), 1e-9)
    if r.get("calca") is not None:
        v = H.calca(pe, v, il, r["calca"])
    if r.get("jaleco") is not None:
        v, w = H.jaleco(pe, v, w, il, *r["jaleco"]); v = envolver(v, pe.f, il, r["jaleco"][0], q[:, 1] < 1.3, 0.10 * np.ptp(p[:13380, 1]) / 14.6); vj = np.unique(np.concatenate([f for f, i in zip(pe.f, il) if i == r["jaleco"][0]])); r["sob"] = np.percentile(v[vj, 1], 2) + 0.75 * np.ptp(p[:13380, 1]) / 14.6
    elif n == 0 and r.get("paleto") not in (None, True, False):
        v = envolver(v, pe.f, il, r["paleto"], q[:, 1] < 1.3, 0.035 * np.ptp(p[:13380, 1]) / 14.6)
    if r.get("paleto") is not None and r["paleto"] is not False:
        v = H.botoes(pe, v, il, None if r["paleto"] is True else r["paleto"])
    if "toigo_female_suit_2" in str(r["arq"]):                              # esta calça desce até o peito do pé: a barra é alisada e segue a canela
        m = H.suave(-q[:, 1], 6.0, 6.7); v = H.alisar(v, pe.f, m, 14)
        for l in ("l", "r"):
            for o in ("foot", "ball"):
                a = w[:, C.ossos.index(f"{o}_{l}")] * m * 0.7; w[:, C.ossos.index(f"{o}_{l}")] -= a; w[:, C.ossos.index(f"calf_{l}")] += a
        w = H.alisar(w, pe.f, m, 6)
    if "saia" in r:
        v, w = H.saia(pe, v, w, il, r["saia"])
    fora = set(pe.apagar)
    if "cobre" in r:                                                       # só a faixa de altura que a parte usada realmente cobre
        fora = {i for i in fora if r["cobre"][0] <= C.v[i, 1] <= r["cobre"][1]}
    if "female_double-breasted" in str(r["arq"]) and 12 in r.get("tirar", ()):   # sem a gravata, o vão entre as pontas do colarinho mostra o pescoço (e não o forro do paletó)
        fora = {i for i in fora if not (abs(C.v[i, 0]) < 0.5 and 5.0 < C.v[i, 1] < 6.0 and C.v[i, 2] > 0.4)}
    if "saia" in r:                                                        # a coxa só começa um palmo acima da barra da saia
        b = q[np.unique(np.concatenate([f for f, i in zip(pe.f, il) if i == r["saia"]])), 1].min(); fora |= set(np.nonzero((C.v[:13380, 1] > b + 0.45) & (C.v[:13380, 1] < 0.8))[0].tolist())
    if r.get("solta"):                                                     # afasta a peça do corpo (dm), para vestir por cima de outra
        nn = A.normais(v, pe.f); v = v + nn * r["solta"] * np.ptp(p[:13380, 1]) / 14.6
    if r.get("cai"):                                                       # barra mais comprida: desce a parte de baixo desta ilha
        for k, (y0, d) in r["cai"].items():
            vj = np.unique(np.concatenate([f for f, i in zip(pe.f, il) if i == k])); v[vj, 1] -= d * np.clip((y0 - q[vj, 1]) / (y0 - q[vj, 1].min()), 0, 1) * np.ptp(p[:13380, 1]) / 14.6
    td = T.tecido(T.abrir(pasta / r["tex"][0], 1024), r.get("cor")); tn = T.relevo(T.abrir(pasta / r["tex"][1], 1024, "L") * 5, 1.0) if "bump" in r["tex"][1] else T.abrir(pasta / r["tex"][1], 1024);   # alguns ternos trazem altura em vez de normal
    ao = next(iter(pasta.glob("*_ao.png")), None); ao = T.abrir(ao, 1024, "L") if ao else None
    for k, parte in r.get("partes", {}).items():
        m = T.mascara_ilhas(pe, il, [k] if isinstance(k, int) else list(k), 1024)
        td, tn = (T.recolorir(td, m, *parte), tn) if isinstance(parte, tuple) else T.parte_roupa(td, tn, m, parte, ao)
    nome = "terno" if n == 0 else f"roupa{n + 1}"; fica = [i for i, k in enumerate(il) if k not in r.get("tirar", ()) and not ("sob" in r and k != r["jaleco"][0] and q[pe.f[i], 1].max() < 1.0 and np.abs(q[pe.f[i], 0]).max() < 2.6 and v[pe.f[i], 1].min() > r["sob"])]
    mat = material(nome, rug=r.get("rug", 0.82), tex=T.salvar(td, f"{tmp}/{nome}.jpg", 86), normal=T.salvar(tn, f"{tmp}/{nome}_n.jpg", 90), forca_normal=r.get("relevo", 1.0))
    return dict(nome=nome, v=v, w=w, f=[pe.f[i] for i in fica], ft=[pe.ft[i] for i in fica], vt=pe.vt, mat=mat, fora=fora)


def pele_coberta(p, C, roupas, alcance=0.45):
    """Vértices do corpo escondidos pela roupa (menos os da borda): saem da malha, então nunca furam o tecido na animação."""
    from mathutils import Vector
    fs = [f for f, g in zip(C.f, C.g) if g == "body"]; n = A.normais(p[:13380], fs); k = np.ptp(p[:13380, 1]) / 14.6; b = Q.bvh(np.concatenate([r["v"] for r in roupas]), [[j + d for j in f] for r, d in zip(roupas, np.cumsum([0] + [len(r["v"]) for r in roupas])) for f in r["f"]]); ih = C.ossos.index("head"); cob = np.zeros(13380, bool)
    for i in np.nonzero((C.W[:13380, ih] < 0.05) & (C.v[:13380, 1] < 6.2))[0]:
        if abs(C.v[i, 0]) > 4.6 and C.W[i, C.ossos.index("lowerarm_l")] + C.W[i, C.ossos.index("lowerarm_r")] < 0.9:
            continue                                                       # mãos ficam sempre
        cob[i] = b.ray_cast(Vector(p[i] - n[i] * 0.20 * k), Vector(n[i]), (0.20 + alcance) * k)[0] is not None
    r = cob.copy()
    for f in fs:                                                           # sobra um anel de pele por baixo da borda da roupa
        if not cob[f].all():
            r[f] = False
    return set(np.nonzero(r)[0].tolist())


def material(nome, cor=(0.8, 0.8, 0.8), rug=0.6, metal=0.0, tex=None, normal=None, alfa=False, forca_normal=1.0, espec=None):
    import bpy
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*[((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else c / 12.92 for c in cor], 1); b.inputs["Roughness"].default_value = rug; b.inputs["Metallic"].default_value = metal
    if espec is not None:                                                  # fio não brilha como verniz: sem isto a luz de lado deixa o cabelo marrom no navegador
        b.inputs["Specular IOR Level"].default_value = 0.5 * espec
    if tex:
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(tex); nt.links.new(n.outputs["Color"], b.inputs["Base Color"])
        if alfa:
            nt.links.new(n.outputs["Alpha"], b.inputs["Alpha"])
    if normal:
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(normal); n.image.colorspace_settings.name = "Non-Color"
        k = nt.nodes.new("ShaderNodeNormalMap"); k.inputs["Strength"].default_value = forca_normal; nt.links.new(n.outputs["Color"], k.inputs["Color"]); nt.links.new(k.outputs["Normal"], b.inputs["Normal"])
    return m


def globo(centro, raio, frente, n=28):
    """Globo ocular com polo na pupila; o UV polar deixa a íris crescer só movendo os anéis."""
    th = np.array([0, .07, .14, .21, .28, .36, .44, .50, .56, .66, .80, 1.0, 1.3, 1.7, 2.2, 2.7, math.pi])
    f = frente / np.linalg.norm(frente); u = np.cross([0, 1, 0], f); u /= np.linalg.norm(u); w = np.cross(f, u); a = np.arange(n) / n * 2 * math.pi

    def pos(t):
        return np.concatenate([centro + raio * (math.cos(k) * f + math.sin(k) * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w)) for k in t])
    uv = np.concatenate([np.stack([0.5 + k / math.pi * 0.5 * np.cos(a), 0.5 + k / math.pi * 0.5 * np.sin(a)], 1) for k in th])
    faces = [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(len(th) - 1) for k in range(n)]
    grande = th * (1 + 0.42 * np.exp(-(th / 0.75) ** 2)); return pos(th), pos(np.minimum(grande, math.pi)), uv, faces


def construir(nome, tmp, com_anim=True, base=None):
    """Monta o personagem na cena do Blender. Com `base` (dicionário), só veste o corpo e devolve nele o que `mao.py` precisa."""
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    C = H.corpo(); cfg = ficha(nome); rec, car = cfg["receita"], cfg["car"]; N = nome.capitalize()
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30
    p0 = H.forma(rec, car); p = H.arrumar(p0, p0); EX = {k: (H.arrumar(p0, H.forma(rec, car, u)) if u else p) for k, u in EXPR.items()}
    roupas = [vestir(r, p, C, i, tmp) for i, r in enumerate(cfg["roupas"])]; sap = H.Peca(SYS / "clothes" / cfg["sapato"] / f"{cfg['sapato']}.mhclo"); vs = sap.ajustar(p); chao = vs[:, 1].min()
    B = lambda q: H.para_blender(q, chao)
    # ── pele visível (o que a roupa cobre sai da malha)
    fora = (set().union(*(r["fora"] for r in roupas)) if roupas else set(np.nonzero(C.v[:, 1] < 5.45)[0].tolist())) | {i for i in sap.apagar if C.v[i, 1] < -7.5 or cfg.get("sapato_partes", {}).get("meia", 1) is not None}
    if nome not in BONECOS and roupas:
        fora |= pele_coberta(p, C, roupas)
    vis = [i for i, g in enumerate(C.g) if g == "body" and not all(k in fora for k in C.f[i])]; k_ = np.ptp(p[:13380, 1]) / 14.6
    if base is not None:
        base.update(C=C, p=p, vis=vis, roupas=roupas, cfg=cfg); return None, []
    ih = C.ossos.index("head"); rosto = [i for i in vis if C.W[C.f[i], ih].max() > 0.02 or C.W[C.f[i], C.ossos.index("neck_01")].max() > 0.3]; resto = [i for i in vis if i not in set(rosto)]
    pc = cfg["pele"]; meu = isinstance(cfg.get("cabelo"), dict); cab_arq = None if meu or not cfg.get("cabelo") else SYS / f"hair/{cfg['cabelo']}/{cfg['cabelo']}.mhclo"; meu = K.Cabelo(escala=k_ * car["cabeca"], **cfg["cabelo"]) if meu else None; hc = meu or (H.Peca(cab_arq) if cab_arq else None)
    if hc is not None:                                                     # pontos do cabelo na cabeça neutra (vértices e centros das faces)
        q = hc.ajustar(C.v)[:len(meu.P)] if meu else hc.ajustar(C.v); hc.f, hc.ft = (hc.f0, hc.f0) if meu else aparar(hc, q, cfg); q = Q.cortina(q, q, 1.0, **cfg["cortina"]) if cfg.get("cortina") is not None else q; usa = np.unique(np.concatenate(hc.f)); hc = (np.concatenate([q[usa]] + [np.array([q[f].mean(0) for f in hc.f])]), cfg["cabelo_cor"])
    tx = T.pele(SYS / "skins" / pc["arq"], C, pc, hc, cfg.get("raspado"))
    img, vt = T.atlas(tx, C.vt, [C.ft[i] for i in vis], 1024, lambda ts, lo, hi: 1.0 if hi[0] > 0.9 and lo[0] > 0.6 and hi[1] - lo[1] > 0.4 else 0.55)
    mp = material("pele", rug=0.52, tex=T.salvar(img, f"{tmp}/pele.jpg", 90)); partes = []; corpo_v = []
    cab = H.malha(f"Cabeca_{N}", B(p), [C.f[i] for i in rosto], vt, [C.ft[i] for i in rosto], [mp], pesos=C.W, ossos=[H.RENOMEAR.get(o, o) for o in C.ossos], morfos=so_o_que_mexe(B(p), {k: B(q) for k, q in EX.items() if k != "iris_grande"}))
    partes.append(cab); OS = [H.RENOMEAR.get(o, o) for o in C.ossos]
    if resto:
        partes.append(H.malha(f"Pele_{N}", B(p), [C.f[i] for i in resto], vt, [C.ft[i] for i in resto], [mp], pesos=C.W, ossos=OS))
    # ── roupas e sapatos
    vr = wr = None; fr = []
    for r in roupas:
        partes.append(H.malha(f"{r['nome'].capitalize()}_{N}", B(r["v"]), r["f"], r["vt"], r["ft"], [r["mat"]], pesos=r["w"], ossos=OS)); us = np.unique(np.concatenate(r["f"])); corpo_v.append((B(r["v"][us]), r["w"][us]))
    if roupas:                                                             # superfície única para assentar os adereços
        k = np.cumsum([0] + [len(r["v"]) for r in roupas]); vr, wr = np.concatenate([r["v"] for r in roupas]), np.concatenate([r["w"] for r in roupas]); fr = [[j + int(k[i]) for j in f] for i, r in enumerate(roupas) for f in r["f"]]
    if "sapato_partes" in cfg:                                             # meia da cor da pele (ou de outra cor) e couro separados pela altura
        q = sap.ajustar(C.v); ws = sap.pesos(); isl = T.cartas(sap.f); alto = [k for k in range(isl.max() + 1) if q[np.unique(np.concatenate([f for f, i in zip(sap.f, isl) if i == k])), 1].max() > -6.9]
        ms = [material("sapato", T.hexrgb(cfg["sapato_partes"]["couro"]), rug=cfg["sapato_partes"].get("rug", 0.3)), material("meia", T.hexrgb(cfg["sapato_partes"]["meia"] or "#7f523d"), rug=0.6)]; mf = [1 if i in alto else 0 for i in isl]
        if cfg["sapato_partes"]["meia"] is None:                           # sem meia: a perna entra direto no sapato
            sap.f, mf = [f for f, a in zip(sap.f, mf) if a == 0], [0] * mf.count(0); ms = ms[:1]
        if "sola" in cfg["sapato_partes"]:                                 # tênis: solado claro
            sl = cfg["sapato_partes"]["sola"]; ms += [material("sola", T.hexrgb(sl), rug=0.7), material("cadarco", T.hexrgb(cfg["sapato_partes"].get("cadarco", sl)), rug=0.8)]
            vs, q, ws, sap.f, mf = Q.tenis(vs, q, ws, sap.f, mf, k_)
    else:
        ms, mf, ws = [material("sapato", (0.035, 0.03, 0.035), rug=0.22)], None, sap.pesos()
    if nome not in BONECOS and roupas and mf and 1 in mf:                  # meia: fica só o pedaço que aparece, um pouco mais justa que a barra da calça
        from mathutils import Vector as V3
        br = Q.bvh(vr, fr); nn = A.normais(vs, sap.f); m = np.unique(np.concatenate([f for f, a in zip(sap.f, mf) if a == 1])); cob = np.zeros(len(vs), bool); vs = vs.copy()
        for i in m:
            cob[i] = br.ray_cast(V3(vs[i] - nn[i] * 0.25 * k_), V3(nn[i]), 0.9 * k_)[0] is not None
        fica = [not (a == 1 and cob[f].mean() >= 0.5) for f, a in zip(sap.f, mf)]; vs[m] -= nn[m] * 0.07 * k_ * np.clip((vs[m, 1:2] - vs[m, 1].min()) / (0.3 * k_), 0, 1); sap.f, mf = [f for f, k in zip(sap.f, fica) if k], [a for a, k in zip(mf, fica) if k]
    partes.append(H.malha(f"Sapatos_{N}", B(vs), sap.f, None, None, ms, mf, pesos=ws, ossos=OS)); corpo_v.append((B(vs), ws))
    # ── olhos
    so_cab = np.zeros((1, len(OS))); so_cab[0, OS.index("Head")] = 1
    vo, vg, uo, fo = [], [], [], []
    for g in ("helper-l-eye", "helper-r-eye"):
        e = p[C.grupo[g]]; c = (e.min(0) + e.max(0)) / 2; r = np.linalg.norm(e - c, axis=1).max(); a, b, uv, fs = globo(c, r * 0.995, np.array([0, -0.13, 1.0]))
        k = len(vo) * len(a); vo.append(a); vg.append(b); uo.append(uv); fo += [[i + k for i in f] for f in fs]
    vo, vg, uo = np.concatenate(vo), np.concatenate(vg), np.concatenate(uo)
    mo = material("olho", rug=0.08, tex=T.salvar(T.olho(cfg["olho"]), f"{tmp}/olho.jpg", 92))
    partes.append(H.malha(f"Olhos_{N}", B(vo), fo, uo, fo, [mo], pesos=np.repeat(so_cab, len(vo), 0), ossos=OS, morfos={"iris_grande": B(vg)}))
    if cfg.get("cifrao"):                                                  # "Ganância": cifrões que nascem de dentro da pupila
        va, vb, fc = [], [], []
        for g in ("helper-l-eye", "helper-r-eye"):
            e = p[C.grupo[g]]; c = (e.min(0) + e.max(0)) / 2; r = np.linalg.norm(e - c, axis=1).max(); fz = np.array([0, -0.13, 1.0]); fz /= np.linalg.norm(fz); u = np.array([1.0, 0, 0]); w = np.cross(fz, u)
            q, f = A.texto("$", c, u, w, fz, r * 1.35, r * 0.05); loc = q - c; pl = loc - np.outer(loc @ fz, fz); h = loc @ fz; dist = np.minimum(np.linalg.norm(pl, axis=1), r * 0.98)
            b = c + pl + np.outer(np.sqrt(r * r - dist ** 2) + r * 0.045 + h, fz); k = sum(len(x) for x in va); va.append(np.repeat((c + fz * r * 0.4)[None], len(b), 0) + (b - c) * 0.004); vb.append(b); fc += [[i + k for i in q2] for q2 in f]
        va, vb = np.concatenate(va), np.concatenate(vb); mc = material("cifrao", T.hexrgb("#f7cc3a"), rug=0.35, metal=0.35)
        partes.append(H.malha(f"Cifrao_{N}", B(va), fc, None, None, [mc], pesos=np.repeat(so_cab, len(va), 0), ossos=OS, morfos={"cifrao": B(vb)}))
    # ── dentes, língua, sobrancelhas e cabelo
    for (rot, arq, tex, lado, rug, alfa, tinta) in (("Dentes", SYS / "teeth/teeth_base/teeth_base.mhclo", SYS / "teeth/teeth_base/teeth.png", 512, 0.18, False, None),
                                                    ("Lingua", SYS / "tongue/tongue01/tongue01.mhclo", None, 0, 0.85, False, (0.52, 0.15, 0.17)),
                                                    ("Sobrancelhas", SYS / f"eyebrows/{cfg['sobrancelha']}/{cfg['sobrancelha']}.mhclo", "auto", 512, 0.6, True, cfg.get("sobrancelha_cor", cfg["cabelo_cor"])),
                                                    *([("Cabelo", cab_arq, "propria" if meu else "auto", 1024, 0.40, True, cfg["cabelo_cor"])] if cfg.get("cabelo") else []),
                                                    *([("Cilios", SYS / f"eyelashes/{cfg['cilios']}/{cfg['cilios']}.mhclo", "auto", 256, 0.6, True, "#0d0908")] if cfg.get("cilios") else []),
                                                    *([("Barba", None, "propria", 1024, 0.62, True, cfg.get("barba_cor", cfg["cabelo_cor"]))] if cfg.get("barba") else [])):
        pe = H.Peca(arq) if arq else K.Cabelo(escala=k_ * car["cabeca"], **cfg["cabelo"]) if rot == "Cabelo" else F.Barba(escala=k_ * car["cabeca"], **cfg["barba"]); neutra = pe.ajustar(C.v)
        if rot == "Cabelo" and arq:
            pe.f, pe.ft = aparar(pe, neutra, cfg)

        def assentar(v, q):                                                # encosta a peça na pele daquela expressão: a ponta não fica no ar
            bv = BVHTree.FromPolygons([Vector(x) for x in q[:13380]], [C.f[i] for i in rosto]); r = [bv.find_nearest(Vector(x)) for x in v]
            return np.array([np.array(lc) + np.array(nn) * 0.035 * k_ * car["cabeca"] for lc, nn, _, _ in r])

        def ajuste(q, pe=pe, rot=rot, neutra=neutra):
            v = pe.ajustar(q)
            if rot == "Cabelo":
                v = H.esculpir(v, [(o, c, r, np.asarray(z) * car["cabeca"] if o == "mover" else z) for o, c, r, z in cfg.get("cabelo_esc", ())], neutra)
                if cfg.get("cortina") is not None:
                    v = Q.cortina(v, neutra, k_ * car["cabeca"], **cfg["cortina"])
                if cfg.get("franja"):
                    v = Q.levanta_franja(v, neutra, p, C, k_ * car["cabeca"], **cfg["franja"])
            if rot == "Sobrancelhas" and "sobrancelha_esc" in cfg:                 # engrossa cada sobrancelha em torno do próprio centro
                v0 = pe.ajustar(p); d = v - v0; v = v0.copy()
                for s in (1, -1):
                    m = neutra[:, 0] * s > 0; x = neutra[m, 0]; w = np.exp(-((x[:, None] - x[None]) / (0.12 * np.ptp(x))) ** 2)   # na expressão ela se move
                    c = v[m].mean(0); v[m] = c + (v[m] - c) * cfg["sobrancelha_esc"] + [0, 0, 0.03] + np.array(cfg.get("sobrancelha_mover", (0, 0, 0))) * k_ * car["cabeca"] + (w / w.sum(1, keepdims=True)) @ d[m]   # inteira na altura: não estica
                v = assentar(v, q)
            return v
        v = ajuste(p)
        if tex == "auto":
            tex = next(q for q in sorted(Path(arq).parent.glob("*.png")) if "norm" not in q.name)
        if tex:
            t = pe.textura(lado) if tex == "propria" else T.abrir(tex, lado, "RGBA" if alfa else "RGB")
            if rot == "Dentes":                                            # dentes claros, gengiva viva
                b = np.clip((t[..., 1:2] / np.maximum(t[..., :1], 0.05) - 0.62) / 0.2, 0, 1); t = t * (1 - b) + np.clip(t * 1.5, 0, 1) * [1.0, 0.985, 0.93] * b
            nm = None
            if alfa:
                t, n = T.fios(t, tinta, {"Sobrancelhas": 0.35, "Barba": 0.6, "Cilios": 0.1}.get(rot, cfg.get("contraste_fios", 1.0)), cfg.get("piso_fios") if rot == "Cabelo" else None); nm = T.salvar(n, f"{tmp}/{rot.lower()}_n.jpg", 90) if rot in ("Cabelo", "Barba") else None
            m = material(rot.lower(), rug=rug, tex=T.salvar(t, f"{tmp}/{rot.lower()}.{'png' if alfa else 'jpg'}"), alfa=alfa, normal=nm, espec=0.35 if rot in ("Cabelo", "Barba") else None)
            if rot == "Dentes":                                            # um pouco de luz própria: a boca fica na sombra do nariz e dos lábios
                nt = m.node_tree; b = nt.nodes["Principled BSDF"]; nt.links.new(next(n for n in nt.nodes if n.type == "TEX_IMAGE").outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 0.28
        else:
            m = material(rot.lower(), tinta, rug)
        mf = {k: ajuste(q) for k, q in EX.items() if k != "iris_grande"} if rot != "Cabelo" else None
        if rot == "Sobrancelhas":                                          # raiva: as pontas de dentro descem e as de fora sobem, em V
            q = EX["sobrancelha_raiva"]; d = pe.ajustar(q) - pe.ajustar(p); bv = BVHTree.FromPolygons([Vector(x) for x in q[:13380]], [C.f[i] for i in rosto]); r = v.copy(); e_ = k_ * car["cabeca"]
            for s in (1, -1):                                              # a tira guarda a própria forma e avança por colunas até ficar à frente da pele franzida
                ld = neutra[:, 0] * s > 0; x = np.abs(neutra[ld, 0]); L = np.ptp(x); dx = np.abs(x[:, None] - x[None]); w = np.exp(-(dx / (0.12 * L)) ** 2); w /= w.sum(1, keepdims=True)
                t = v[ld] + (w @ d[ld]) * [0, 1, 1]; t[:, 1] += (x - x.mean()) / L * 2 * 0.065 * e_
                h = [bv.ray_cast(Vector((a[0], a[1], a[2] + 3)), Vector((0, 0, -1)))[0] for a in t]; pen = np.array([(k.z + 0.03 * e_ - a[2]) if k is not None else -9.0 for k, a in zip(h, t)])
                t[:, 2] += w @ np.where(dx < 0.10 * L, pen[None], -9.0).max(1); r[ld] = t
            mf["sobrancelha_raiva"] = r
        if rot == "Barba":                                                 # a ponta da barba apoia no peito: quando o queixo desce, ela avança em vez de entrar na couraça
            w = np.tile(pe.baixo, len(pe.camadas))
            for k, q in mf.items():
                cai = np.minimum(q[:, 1] - v[:, 1], 0) * w; q[:, 1] -= 0.60 * cai; q[:, 2] -= 0.55 * cai
        if rot == "Lingua":                                                # a língua desce com o queixo e fica atrás dos dentes de baixo
            for k in mf:
                d = EX[k][LABIO] - p[LABIO]; mf[k] = v + [0, d[1] - (0.05 * k_ * car["cabeca"] if k == "boca_aberta" else 0), min(d[2], 0)]
        if rot == "Dentes":                                                # a arcada de baixo acompanha o lábio de baixo em toda expressão: nunca sobe na frente da boca
            ilha = np.asarray(T.cartas(pe.f)); baixo = np.zeros(len(v), bool); mordida = lambda q: 6.614 + (1.44 - q[..., 2]) * 0.26   # o plano de mordida sobe para o fundo
            for n in range(ilha.max() + 1):                                # cada dente vai inteiro para uma arcada; a gengiva é uma peça só e se divide no plano
                vv = np.unique(np.concatenate([np.asarray(f) for f, m_ in zip(pe.f, ilha) if m_ == n])); q = neutra[vv]
                baixo[vv] = q[:, 1] < mordida(q) if len(vv) > 200 else q[:, 1].mean() < mordida(q.mean(0))
            e_ = k_ * car["cabeca"]; topo = v[baixo & (neutra[:, 2] > 1.36), 1].max()
            for k, q in mf.items():
                d = EX[k][LABIO] - p[LABIO]; q[baixo] = v[baixo] + [0, d[1], min(d[2], 0)]
            q = mf["boca_aberta"]; q[baixo, 1] += p[LABIO, 1] - topo + 0.03 * e_                       # boca aberta: aparece só a ponta dos dentes de baixo
            fundo = H.suave(1.44 - neutra[:, 2], 0.0, 0.30); q[:, 0] *= 1 - 0.26 * fundo                 # e os do lado entram: a bochecha fecha por dentro e eles a furavam
            yb = q[baixo, 1].min(); q[baixo, 1] = yb + (q[baixo, 1] - yb) * (1 - 0.8 * fundo[baixo])      # no fundo a arcada de baixo achata atrás do lábio, com a base parada: não liga uma à outra nem fura o queixo
        mf = {k: B(q) for k, q in mf.items()} if mf else None
        partes.append(H.malha(f"{rot}_{N}", B(v), pe.f, pe.vt, pe.ft, [m], pesos=np.repeat(so_cab, len(v), 0) if rot != "Cabelo" else pe.pesos(), ossos=OS, morfos=so_o_que_mexe(B(v), mf)))
    if cfg.get("oculos") and "arq" in cfg["oculos"]:
        oc = cfg["oculos"]; pe = H.Peca(OCULOS / oc["arq"] / f"{oc['arq']}.mhclo"); v = pe.ajustar(p); isl = T.cartas(pe.f); q = pe.ajustar(C.v); frente = q[:, 2] > 1.2; c = v[frente].mean(0)
        if oc.get("escala"):                                               # aumenta a parte da frente; as hastes acompanham sem sair da orelha
            k = np.clip((q[:, 2] - 0.3) / 1.1, 0, 1)[:, None]; v = v + (v - c) * (np.array([oc["escala"], oc["escala"], 1.0]) - 1) * k + np.array(oc.get("mover", (0, 0, 0))) * k_ * k
        ma, ml = material("armacao", T.hexrgb(oc["armacao"]), rug=oc.get("rug", 0.28), metal=oc.get("metal", 0.0)), material("lente", T.hexrgb(oc["lente"]), rug=0.04)
        ml.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = oc["alfa"]
        partes.append(H.malha(f"Oculos_{N}", B(v), pe.f, None, None, [ma, ml], [1 if i in oc["lentes"] else 0 for i in isl], pesos=np.repeat(so_cab, len(v), 0), ossos=OS))
    # ── adereços
    ex = A.Extras(OS); J = H.juntas(p)
    if cfg.get("brincos"):                                                 # argola pendurada no lóbulo de cada orelha
        for s in (1, -1):
            i = np.nonzero((np.abs(C.v[:13380, 0] - 0.80 * s) < 0.10) & (C.v[:13380, 1] > 6.72) & (C.v[:13380, 1] < 6.92) & (C.W[:13380, ih] > 0.9))[0]; lb = p[i[np.argmin(p[i, 1])]]; R = 0.17
            v, f = A.aro(lb + np.array([0.02 * s, -R * 0.9, 0]), np.array([1.0, 0, 0.35 * s]), R, 0.032); ex.por("ouro", v, f, ex.rigido("Head", len(v)))
    kc = k_ * car["cabeca"]; pano = Q.Pano(vr, fr, wr, p, C) if roupas else None
    if cfg.get("colete"):
        Q.colete(ex, pano, **cfg["colete"])
    if cfg.get("gravata"):
        Q.gravata(ex, pano, 0, **{k: v for k, v in cfg["gravata"].items() if k in ("comp", "larg")})
    if cfg.get("suspensorios") is not None:
        Q.suspensorios(ex, pano, cfg["suspensorios"])
    if nome in BONECOS and (cfg.get("colar") or cfg.get("cracha")):
        A.adereco_pescoco(ex, vr, fr, wr, p, C, cfg)
    if nome not in BONECOS and cfg.get("colar"):
        Q.colar(ex, pano, cfg["colar"], cfg.get("pingente"))
    if nome not in BONECOS and cfg.get("cracha"):
        Q.cracha(ex, pano, cfg["cracha"], cfg.get("cracha_cor", 0))
    if cfg.get("faixa"):
        A.faixa(ex, vr, fr, wr, p, C, k_, **(cfg["faixa"] if isinstance(cfg["faixa"], dict) else {}))
    if cfg.get("estetoscopio"):
        Q.estetoscopio(ex, pano)
    if cfg.get("lenco") is not None:
        Q.lenco(ex, pano, cfg["lenco"])
    for b in cfg.get("broches", ()):
        Q.broche(ex, pano, *b)
    if cfg.get("oculos") and "forma" in cfg["oculos"]:
        Q.oculos(ex, p, C, kc, cfg["oculos"], so_cab)
    if cfg.get("monoculo"):
        Q.monoculo(ex, p, C, kc, so_cab, wr, vr, EX["sorriso"])
    if cfg.get("coque") is not None:
        Q.coque(ex, p, C, kc, so_cab, **cfg["coque"])
    if cfg.get("capacete") is not None:
        Q.capacete(ex, p, C, kc, so_cab, cfg["capacete"])
    if cfg.get("fone") is not None:
        Q.fone(ex, p, C, kc, so_cab, cfg["fone"])
    def volta(osso, ini, fim, onde):                                       # centro e raio do dedo (ou punho) naquele corte: o osso não passa pelo meio da carne
        a, b = J[ini][0], J[fim][0]; L = np.linalg.norm(b - a); n = (b - a) / L; q = p[(sum(C.peso(o) for o in osso) > 0.6) & (np.arange(len(p)) < 13380)] - a; t = q @ n / L; q = (q - np.outer(q @ n, n))[np.abs(t - onde) < 0.2]
        m = (q.min(0) + q.max(0)) / 2; return a + n * L * onde + m, n, np.percentile(np.linalg.norm(q - m, axis=1), 85)
    if cfg.get("anel"):
        c, n, R = volta(["ring_01_r"], "ring_01_r", "ring_02_r", 0.45); v, f = A.aro(c, n, R * 1.03, R * 0.26); ex.por("ouro", v, f, ex.rigido("ring_01_r", len(v)))
    if cfg.get("relogio"):
        a, b = J["lowerarm_l"][0], J["hand_l"][0]; L = np.linalg.norm(b - a); c, n, R = volta(["lowerarm_l", "hand_l"], "lowerarm_l", "hand_l", 1 - 0.10 / L)
        v, f = A.aro(c, n, R * 1.08, R * 0.16, 28); ex.por("ouro", v, f, ex.rigido("hand_l", len(v)))
    if cfg.get("cachos"):
        A.cachos(ex, p, C, k_ * car["cabeca"], so_cab=so_cab, **cfg["cachos"])
    if cfg.get("armadura"):
        A.armadura(ex, p, C, k_, C.W); corpo_v.append((B(np.concatenate(ex.d["malha"][0])), np.concatenate(ex.d["malha"][3])))
    if cfg.get("capa"):
        A.capa(ex, p, C, k_, C.W)
    pal = T.salvar(np.repeat(np.repeat(np.array([[T.hexrgb(c) for c in A.PALETA]]), 16, 0), 16, 1), f"{tmp}/paleta.png"); oc = cfg.get("oculos") or {}; gr = cfg.get("gravata") or dict(cor="#333333")
    mats = {"ouro": material("ouro", T.hexrgb("#e2b13c"), rug=0.24, metal=1.0), "paleta": material("paleta", rug=0.55, tex=pal), "prata": material("prata", T.hexrgb("#c3c8d0"), rug=0.28, metal=1.0), "plastico": material("plastico", rug=0.30, tex=pal), "louca": material("louca", rug=0.22, tex=pal), "colete": material("colete", rug=0.82, tex=pal),
            "refletivo": material("refletivo", T.hexrgb("#e6ecc6"), rug=0.38), "tela": material("tela", rug=0.3, tex=pal), "armacao": material("armacao", T.hexrgb(oc.get("armacao", "#17141c")), rug=oc.get("rug", 0.28), metal=oc.get("metal", 0.0)), "lente": material("lente", T.hexrgb(oc.get("lente", "#a9bcc6")), rug=0.04),
            "gravata": material("gravata", rug=0.42, tex=T.salvar(T.gravata(gr["cor"], gr.get("listra")), f"{tmp}/gravata.png"))}
    mats["lente"].node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = oc.get("alfa", 0.07); nt = mats["tela"].node_tree; b = nt.nodes["Principled BSDF"]; nt.links.new(next(n for n in nt.nodes if n.type == "TEX_IMAGE").outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 0.8
    if "cachos" in ex.d:
        t, n = T.mechas(cfg["cabelo_cor"], cfg.get("contraste_fios", 1.0)); mats["cachos"] = material("cachos", rug=0.62, tex=T.salvar(t, f"{tmp}/cachos.png"), normal=T.salvar(n, f"{tmp}/cachos_n.jpg", 90), alfa=True)
    if "malha" in ex.d:
        mats |= {"metal": material("metal", T.hexrgb(cfg["armadura"]["metal"]), rug=0.34, metal=0.85), "couro": material("couro", T.hexrgb(cfg["armadura"]["couro"]), rug=0.55),
                 "malha": material("malha", T.hexrgb(cfg["armadura"]["malha"]), rug=0.72, normal=T.salvar(T.acolchoado(), f"{tmp}/acolchoado.jpg", 92))}
    if "capa" in ex.d:
        mats |= {"capa": material("capa", T.hexrgb(cfg["capa"]), rug=0.68, normal=T.salvar(T.trama(), f"{tmp}/trama.jpg", 92))}; mats["capa"].use_backface_culling = False
    print("faces por material:", {k: len(v[1]) for k, v in ex.d.items()}); partes += ex.malhas(N, mats, B)
    arm = None
    if com_anim:
        clipes = {k: a for k, a in ANIMS.items() if a not in cfg.get("sem_anims", ()) and a in cfg.get("anims", ANIMS.values())}; aj = {k: {"fecha_mao": f, **cfg.get("ajustes", {}).get(k, {})} for k, f in FECHA.items()}; guarda = {}
        if cfg.get("parado"):                                              # outra animação de base para o "Parado"
            clipes = {(cfg["parado"] if a == "Parado" else k): a for k, a in clipes.items()}
        for clipe in ("Parado", "Falando"):                                # em pé de verdade, não em posição de jogo de ação
            aj[clipe] = {"postura": dict(abre=0.80, quadril=-0.012, tomba=3.0, giro=12) if "female" in "".join(rec) and not any("-male-" in x for x in rec) else dict(abre=1.02, quadril=-0.006, tomba=1.2, giro=16), **aj.get(clipe, {})}
            aj[clipe]["postura"] = aj[clipe]["postura"] and {**aj[clipe]["postura"], **cfg.get("postura", {})}
        for clipe, chave in (("Parado", "pose"), ("Falando", "pose_fala")):
            if cfg.get(chave):
                aj[clipe]["pose"] = G.poses(cfg[chave], pano, B)
        arm, _ = H.esqueleto(N, p, chao, clipes, corpo_v, cfg.get("abre_bracos", 0), ajustes=aj, guarda=guarda)
        if cfg.get("objetos"):                                             # o que ele segura, preso à mão no lugar em que a pose a deixou
            mao = A.Extras(OS); mao.maos = guarda["maos"]
            for o in cfg["objetos"]:
                G.objeto(o["tipo"], mao, o["mao"], guarda["Parado"], k_ * 0.1 * o.get("escala", 1.0), C, o.get("cor"))
            partes += mao.malhas(f"mao_{N}", mats, lambda v: v)
        for o in partes:
            o.parent = arm; md = o.modifiers.new("Esqueleto", "ARMATURE"); md.object = arm
    return arm, partes


def aparar(pe, neutra, cfg):
    """Corta mechas do cabelo pela posição na cabeça neutra (calvície, capacete, rabo de cavalo que vira coque)."""
    if not cfg.get("cabelo_fica"):
        return pe.f, pe.ft
    m = cfg["cabelo_fica"](np.array([neutra[f].mean(0) for f in pe.f])); return [f for f, k in zip(pe.f, m) if k], [f for f, k in zip(pe.ft, m) if k]


def so_o_que_mexe(v, morfos):
    """Descarta deslocamentos imperceptíveis (< 0,12 mm) e expressões que não mexem nesta peça."""
    r = {}
    for k, q in (morfos or {}).items():
        d = q - v; d[np.linalg.norm(d, axis=1) < 1.2e-4] = 0
        if np.abs(d).max() > 4e-4:
            r[k] = v + d
    return r or None


def finalizar(arq):
    """Transparência recortada no cabelo e compactação do arquivo."""
    import json
    import struct
    import otimizar_glb as O
    j, b = O.ler(arq)
    for m in j["materials"]:
        if m["name"].startswith(("cabelo", "barba", "cachos")):
            m["alphaMode"] = "MASK"; m["alphaCutoff"] = 0.38; m["doubleSided"] = True
    t = json.dumps(j, separators=(",", ":")).encode(); t += b" " * (-len(t) % 4); b = bytes(b) + b"\0" * (-len(b) % 4)
    open(arq, "wb").write(struct.pack("<III", 0x46546C67, 2, 28 + len(t) + len(b)) + struct.pack("<II", len(t), 0x4E4F534A) + t + struct.pack("<II", len(b), 0x004E4942) + b); O.otimizar(str(arq), str(arq))


def exportar(arq):
    import bpy
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(filepath=str(arq), export_format="GLB", use_selection=True, export_yup=True, export_apply=False, export_animations=True, export_animation_mode="ACTIONS",
                              export_skins=True, export_morph=True, export_morph_normal=False, export_image_format="AUTO", export_cameras=False, export_lights=False)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("nome"); ap.add_argument("--saida", default="."); ap.add_argument("--sem-anim", action="store_true"); a = ap.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        construir(a.nome, tmp, not a.sem_anim); s = Path(a.saida); s.mkdir(parents=True, exist_ok=True); exportar(s / f"{a.nome}.glb"); finalizar(s / f"{a.nome}.glb")
        import bpy
        print("boneco", a.nome, sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"), "faces", (s / f"{a.nome}.glb").stat().st_size // 1024, "KB")
