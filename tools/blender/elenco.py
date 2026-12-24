"""Fichas do elenco do MEUS 10%: personagens dos 7 níveis, avatares do jogador e figurantes.

Cada ficha traduz para o corpo o que o jogo já diz do personagem (`src/game/content/characters.ts`): sexo, idade, tom de pele, cabelo,
óculos, barba, tipo e cor da roupa. O exagero (nariz, queixo, barriga, orelhas) e o objeto de mão saem da personalidade descrita lá.
"""
import numpy as np

import humano as H
import pintura as T

SYS, TERNOS = H.BASE / "sys", H.BASE / "suits01" / "clothes"


# ───────────────────────── corpo e rosto ─────────────────────────
def corpo(sexo, idade, etnia, peso=0.0, musculo=0.0, crianca=0.0, **rosto):
    """Receita de deformação: idade 0 (jovem) a 1 (idoso); crianca de 0 a 1 puxa para os alvos infantis; peso e músculo de −1 a 1. Nos nomes dos alvos, _ vira - e lr_ vira os dois lados."""
    s = {"m": "male", "f": "female"}[sexo]; r = {}
    f = lambda x, n: {"max" if x > 0 else "min": abs(x), "average": 1 - abs(x)} if x else {"average": 1.0}
    for i, a in (("old", idade), ("young", 1 - idade - crianca), ("child", crianca)):
        for e, k in etnia.items():
            r[f"{e}-{s}-{i}"] = a * k
        for m, x in f(musculo, "m").items():
            for g, y in f(peso, "g").items():
                r[f"universal-{s}-{i}-{m}muscle-{g}weight"] = a * x * y
    r |= {("lr:" + k[3:] if k.startswith("lr_") else k).replace("_", "-"): v for k, v in rosto.items()}; return {k: v for k, v in r.items() if abs(v) > 1e-6}


def car(altura, cabeca, eixos=(1.03, 0.98, 1.0), mao=1.24, pe=1.12, perna=0.80, pescoco=0.5, olhos=(1.34, 1.42), nariz=None, boca=None, extra=()):
    e = [("escala", (0.31, 7.28, 1.25), (0.30, 0.26, 0.45), (*olhos, 1.25))]
    if nariz:
        e.append(("escala", (0, 6.93, 1.55), (0.26, 0.24, 0.35), nariz))
    if boca:
        e.append(("escala", (0, 6.68, 1.40), (0.46, 0.24, 0.50), boca))
    return dict(altura=altura, cabeca=cabeca, cabeca_eixos=eixos, pescoco=pescoco, mao=mao, pe=pe, perna=perna, escultura=e + list(extra))


queixo = lambda dy, dz, r=0.42: ("mover", (0, 6.22, 1.35), (r, 0.26, 0.40), (0, dy, dz))
papada = lambda dx, dy=0.0, dz=0.03: ("mover", (0.62, 6.62, 0.95), (0.34, 0.42, 0.50), (dx, dy, dz))
mandibula = lambda dx, dy=0.0: ("mover", (0.56, 6.42, 0.80), (0.30, 0.26, 0.42), (dx, dy, 0))
testa = lambda dy, dz=0.0: ("mover", (0, 8.45, 0.40), (0.95, 0.60, 1.10), (0, dy, dz))
arcada = lambda dy, dz: ("mover", (0.34, 7.50, 1.42), (0.30, 0.14, 0.25), (0, dy, dz))
maca = lambda dx, dy=0.03, dz=0.06: ("mover", (0.60, 6.88, 1.05), (0.30, 0.30, 0.45), (dx, dy, dz))
nariz_ponta = lambda dy, dz: ("mover", (0, 6.90, 1.74), (0.17, 0.17, 0.26), (0, dy, dz))
orelha = lambda f: ("escala", (0.86, 7.10, 0.46), (0.17, 0.34, 0.28), (f, f, f))
topo = lambda dy: ("mover", (0, 8.60, 0.10), (0.9, 0.55, 1.0), (0, dy, 0))


def pele(sexo, idade, tom, escura=False, asia=False, rubor=0.24, sombra=0.0, detalhe=0.5, labios=None, extra=(), arq=None):
    """Textura CC0 mais próxima da idade, levada ao tom da ficha; rubor nas bochechas, no nariz e na orelha; sombra = barba por fazer."""
    fx = "young" if idade < 0.28 else "middleage" if idade < 0.70 else "old"; e = "african" if escura else "asian" if asia else "caucasian"; s = {"m": "male", "f": "female"}[sexo]
    p = SYS / "skins" / (arq or f"{fx}_{e}_{s}"); q = sorted(p.glob("*diffuse*.png"))[0]; c = "#8e3526" if escura else "#b2412f"
    t = [((0.52, 6.94, 1.25), (0.25, 0.20, 0.4), c, rubor), ((0, 6.92, 1.65), (0.19, 0.16, 0.3), c, rubor * 0.95), ((0.88, 7.0, 0.2), (0.2, 0.35, 0.4), c, rubor)]
    if sombra:
        t += [((0, 6.45, 1.35), (0.62, 0.22, 0.6), "#5d4f4c", sombra), ((0, 6.80, 1.55), (0.30, 0.06, 0.2), "#5d4f4c", sombra * 0.75), ((0.55, 6.50, 0.85), (0.30, 0.26, 0.4), "#5d4f4c", sombra * 0.7)]
    r = dict(arq=str(q.relative_to(SYS / "skins")), tom=tom, detalhe=detalhe, tintas=t + list(extra))
    if escura:
        r["teto"] = 1.22
    if labios:
        r["labios"] = labios
    return r


sombra_olho = lambda cor, f=0.45: ((0.33, 7.40, 1.40), (0.24, 0.085, 0.25), cor, f)
olheira = lambda f=0.30: ((0.30, 7.10, 1.40), (0.20, 0.07, 0.25), "#5a4058", f)


# ───────────────────────── roupas ─────────────────────────
def _b(t, *n):
    return dict(arq=(TERNOS if t.startswith("toigo") else SYS / "clothes") / t / f"{t}.mhclo", tex=n)


liso = lambda cor, **k: dict(cor=cor, contraste=0.45, **k)


def terno(cor, gravata="#7a1f2a", camisa="#f1f0ec", calca=None, modelo="3", fecho=None, risca=None, sem_gravata=False, botao="#1a1a20", **k):
    """Terno masculino. Modelos: 3 (dois botões), classico, trespassado, borboleta."""
    m = {"3": (_b("toigo_male_suit_3", "NewSuit3.png", "NewSuit3-norm.png"), 8, 12, (7, 13, 14), (6,)), "classico": (_b("toigo_male_suit_tie_and_jacket", "Suit-tie-Jacket-diff.png", "Suit-tie-Jacket-bump.png"), 6, 0, (3,), (2, 1)),
         "trespassado": (_b("toigo_male_double-breasted_suit", "DB-suit.png", "DB-suit-norm.png"), 11, 0, (14, 13, 15, 16), (12,)), "borboleta": (_b("toigo_suit_with_jacket_and_bowtie", "SuitBowtie-diff2.png", "SuitBowtie-bump.png"), 5, 0, (1,), (15, 14, 13))}[modelo]
    b, pj, pc, pm, pg = m; pano = dict(cor=cor, **({"risca": risca} if risca else {})); return dict(b, paleto=pj, partes={pj: pano, pc: dict(cor=calca) if calca else pano, pm: dict(cor=camisa, contraste=0.5), **({} if sem_gravata else {pg: gravata if isinstance(gravata, dict) else dict(cor=gravata)})}, tirar=pg if sem_gravata else (), **k)


def smoking(cor, lapela="#17131a", calca="#1b1820", borboleta="#17131a", camisa="#f7f5ee"):
    b = _b("toigo_suit_with_dinner_jacket", "SuitDinnerJacket.png", "SuitDinnerJacket-norm.png"); return dict(b, paleto=15, partes={15: dict(cor=cor, so_claro=0.30, escuro=lapela), 13: dict(cor=calca), 12: dict(cor=camisa), (10, 9, 8): dict(cor=borboleta)})


def tailleur(cor, camisa="#f4f1ea", calca=None, modelo="calca", saia=None, lenco=None, **k):
    """Terninho feminino: calca (um botão), saia, trespassado."""
    if modelo == "saia":
        return dict(_b("toigo_female_suit", "MHSuitsFem-diff.png", "MHSuitsFem-bump.png"), paleto=5, partes={5: dict(cor=cor), 1: dict(cor=saia or cor), 2: dict(cor=camisa)}, tirar=(0,), **k)
    if modelo == "trespassado":
        return dict(_b("toigo_female_double-breasted_suit", "DB-suit-Fem.png", "DB-suit-Fem-norm.png"), paleto=11, partes={11: dict(cor=cor), 6: dict(cor=calca or cor), (14, 13, 15, 16): dict(cor=camisa)}, tirar=(12,), **k)
    return dict(_b("toigo_female_suit_2", "Fsuit2.png", "Fsuit2-norm.png"), paleto=8, partes={8: dict(cor=cor), 12: dict(cor=calca or cor), (7, 13, 14): dict(cor=camisa), **({6: dict(cor=lenco)} if lenco else {})}, tirar=() if lenco else (6,), **k)


def camisa(cor, calca="#3b3f4c", listra=None, **k):
    return dict(_b("male_casualsuit03", "male_casualsuit03_diffuse.png", "male_casualsuit03_normal.png"), partes={0: dict(cor=cor, **({"listra": listra} if listra else {"lisa": True}), **k), 1: dict(cor=calca, contraste=0.30)})


def jaqueta(cor, camisa="#f4f4f2", calca="#4f6e92", contraste=0.45):
    return dict(_b("male_casualsuit05", "male_casualsuit05_diffuse.png", "male_casualsuit05_normal.png"), partes={1: dict(cor=cor), (2, 0): dict(cor=camisa, lisa=True), 3: dict(cor=calca, contraste=contraste)})


def malha(cor, calca="#4a4238", **k):
    return dict(_b("male_casualsuit02", "male_casualsuit02_diffuse.png", "male_casualsuit02_normal.png"), partes={1: dict(cor=cor, lisa=True, **k), 0: dict(cor=calca, contraste=0.30)})


def camiseta(cor, calca, modelo="04", contraste=0.25, **k):
    return dict(_b(f"male_casualsuit{modelo}", f"male_casualsuit{modelo}_diffuse.png", f"male_casualsuit{modelo}_normal.png"), partes={0: dict(cor=cor, lisa=True, **k), 1: dict(cor=calca, contraste=contraste)})


def baby_look(cor, calca, contraste=0.25, **k):
    return dict(_b("female_casualsuit01", "female_casualsuit01_diffuse.png", "female_casualsuit01_normal.png"), partes={0: dict(cor=cor, lisa=True, **k), 1: dict(cor=calca, contraste=contraste)})


BLUSA = _b("female_elegantsuit01", "female_elegantsuit01_diffuse.png", "female_elegantsuit01_normal.png")


def blusa(cor, saia="#2f2a3a", listra=None, calca=None):
    """Blusa feminina com saia; com `calca`, a saia dá lugar à calça de alfaiataria."""
    p = {1: dict(cor=cor, **({"listra": listra} if listra else {"lisa": True}))}
    if calca is None:
        return [dict(BLUSA, saia=0, partes={**p, 0: dict(cor=saia)})]
    return [dict(BLUSA, partes=p, tirar=(0,), cobre=(1.15, 9)), dict(_b("toigo_female_suit_2", "Fsuit2.png", "Fsuit2-norm.png"), partes={12: dict(cor=calca)}, tirar=tuple(i for i in range(15) if i != 12), cobre=(-9, 1.30))]


SOCIAL = lambda couro="#221d1f", meia="#26262e": dict(sapato="shoes03", sapato_partes={"couro": couro, "meia": meia, "rug": 0.24})
BAIXO = lambda couro="#2a1f22", meia="#c99a7c": dict(sapato="shoes04", sapato_partes={"couro": couro, "meia": meia, "rug": 0.28})
TENIS = lambda cor="#f1f1ee", sola="#d9d9d6", meia="#e9e9e6": dict(sapato="shoes06", sapato_partes={"couro": cor, "sola": sola, "meia": meia, "rug": 0.6})
BOTA = lambda cor="#7a5230": dict(sapato="shoes02", sapato_partes={"couro": cor, "sola": "#2a2422", "meia": "#5a5248", "rug": 0.7})

FALA = ("Parado", "Falando")
FIGURA = ("Parado", "Sentado", "Andar")
TRONO = FALA + ("Sentado",)                                                # avatares: a coroação final é no trono
ralo = lambda c: (c[:, 1] < 7.98) & ((c[:, 2] < 0.62) & (np.abs(c[:, 0]) > 0.50) | (c[:, 2] < -0.35)) & (c[:, 1] < 8.05)          # calvície: sobra a coroa dos lados e da nuca
sob_capacete = lambda c: c[:, 1] < 7.70
sem_rabo = lambda c: ~(((c[:, 2] < -0.55) & (c[:, 1] < 7.62) & (np.abs(c[:, 0]) < 0.40)) | (c[:, 2] < -0.95) | (c[:, 1] < 6.35))

ELENCO = {
    # ───────── nível 1: a UPA ─────────
    "joana": dict(                                                         # enfermeira-chefe: firme, cansada, não desiste
        receita=corpo("f", 0.30, {"african": 0.45, "caucasian": 0.55}, 0.12, 0.25, head_oval=0.5, lr_cheek_bones_incr=0.6, chin_prominent_incr=0.3, lr_eye_bag_incr=0.35, nose_point_width_incr=0.4, mouth_scale_horiz_incr=0.2),
        car=car(1.66, 1.60, (1.0, 1.02, 1.0), 1.20, 1.10, 0.80, 0.42, boca=(1.10, 1.08, 1.05), extra=[queixo(-0.03, 0.05, 0.34), maca(0.05)]),
        pele=pele("f", 0.30, "#b9835c", labios=("#a8483f", 0.55), extra=[olheira(0.25)]), olho="#3a2418", roupas=[baby_look("#2bb3a3", "#239487")], **TENIS("#f3f3f0", "#2bb3a3"),
        cabelo="ponytail01", cabelo_cor="#231813", cabelo_fica=sem_rabo, coque=dict(onde=(0, 8.10, -0.70), raio_=0.64), sobrancelha="eyebrow002", sobrancelha_cor="#1f1612", cilios="eyelashes02",
        estetoscopio=True, cracha="JOANA|ENFERMAGEM", pose="prancheta", pose_fala="prancheta", objetos=[dict(tipo="prancheta", mao="l", cor=12)], abre_bracos=4, anims=FALA),
    "toninho": dict(                                                       # assessor que conhece todo mundo: magro, orelhudo, narigudo e sorridente
        receita=corpo("m", 0.40, {"caucasian": 0.75, "african": 0.25}, -0.35, 0.0, head_oval=0.6, head_scale_vert_incr=0.4, lr_ear_wing_incr=1.0, lr_ear_scale_incr=1.0, nose_scale_vert_incr=0.4, nose_hump_incr=0.6, mouth_scale_horiz_incr=0.9, mouth_laugh_lines_out=0.7, mouth_dimples_in=0.6, chin_prominent_incr=0.3, chin_width_decr=0.4),
        car=car(1.66, 1.66, (0.95, 1.07, 1.0), 1.32, 1.22, 0.80, 0.38, olhos=(1.34, 1.36), nariz=(1.25, 1.22, 1.42), boca=(1.20, 1.10, 1.05), extra=[nariz_ponta(-0.05, 0.14), orelha(1.22), queixo(-0.06, 0.06, 0.28)]),
        pele=pele("m", 0.40, "#c68d64", rubor=0.28, sombra=0.20), olho="#2b1b12", roupas=[camisa("#f2b705", "#3d3a44")], **SOCIAL("#5a3520", "#3d3a44"),
        cabelo="short04", cabelo_cor="#1b120d", sobrancelha="eyebrow012", sobrancelha_esc=(1.05, 1.25, 1.0), cracha="TONINHO|GABINETE", cracha_cor=11, relogio=True, pose="cafe", pose_fala="cafe", objetos=[dict(tipo="cafe", mao="r")], abre_bracos=4, anims=FALA),
    "juninho": dict(                                                       # primo empreendedor: topete loiro, corrente e dentes à mostra
        receita=corpo("m", 0.05, {"caucasian": 1.0}, 0.05, 0.25, head_square=0.4, chin_cleft_incr=0.9, chin_width_incr=0.6, mouth_scale_horiz_incr=1.0, mouth_laugh_lines_out=0.4, lr_cheek_bones_incr=0.5, nose_point_up=0.6, lr_ear_wing_incr=0.4),
        car=car(1.80, 1.58, (1.0, 1.0, 1.0), 1.28, 1.28, 0.84, 0.42, olhos=(1.34, 1.44), nariz=(1.12, 1.06, 1.20), boca=(1.30, 1.18, 1.08), extra=[queixo(-0.07, 0.10, 0.36), mandibula(0.06)]),
        pele=pele("m", 0.05, "#ecc8a8", rubor=0.30), olho="#4d6b82", roupas=[jaqueta("#d9363e", "#fbfaf6", "#39465e")], **TENIS("#f4f4f1", "#d9363e"),
        cabelo="short04", cabelo_cor="#c98f35", contraste_fios=0.55, cabelo_esc=[("mover", (0, 8.35, 1.00), (0.80, 0.50, 0.55), (0, 0.34, 0.26)), ("mover", (0, 8.6, 0.2), (0.75, 0.5, 0.8), (0, 0.16, 0))], sobrancelha="eyebrow001", sobrancelha_cor="#94692a", sobrancelha_esc=(1.05, 1.35, 1.0),
        colar="ouro", relogio=True, anel=True, pose="celular", pose_fala="celular", objetos=[dict(tipo="celular", mao="r", cor=11)], abre_bracos=5, anims=FALA),
    "roberto": dict(                                                       # fiscal de contratos: metódico, quadrado, confere tudo
        receita=corpo("m", 0.45, {"african": 1.0}, 0.30, 0.45, head_square=0.8, chin_width_incr=0.8, chin_jaw_drop_incr=0.3, lr_cheek_volume_incr=0.4, nose_volume_incr=0.4, eyebrows_trans_down=0.4, lr_eye_bag_incr=0.4, mouth_angles_down=0.15, neck_scale_horiz_incr=0.5),
        car=car(1.76, 1.55, (1.06, 0.95, 1.0), 1.30, 1.16, 0.80, 0.55, olhos=(1.26, 1.30), nariz=(1.22, 1.12, 1.18), boca=(1.12, 1.08, 1.05), extra=[mandibula(0.10, -0.02), arcada(-0.02, 0.06), queixo(-0.03, 0.06)]),
        pele=pele("m", 0.45, "#8d5b3d", escura=True, rubor=0.14), olho="#2a1a10", roupas=[camisa("#3d7cc4", "#2c3140")], **SOCIAL("#2a1c18", "#2c3140"),
        cabelo="short01", cabelo_cor="#8e8a85", contraste_fios=0.45, sobrancelha="eyebrow009", sobrancelha_cor="#5a5652", sobrancelha_esc=(1.0, 1.2, 1.0), gravata=dict(cor="#8c1f2c", listra="#d9b44a"), cracha="ROBERTO|CONTRATOS", cracha_cor=9, relogio=True, pose="prancheta", pose_fala="prancheta", objetos=[dict(tipo="prancheta", mao="l")], abre_bracos=6, anims=FALA),
    "ana": dict(                                                           # auditora: precisa, serena, nada fora do lugar
        receita=corpo("f", 0.25, {"asian": 0.75, "caucasian": 0.25}, -0.25, 0.0, head_oval=0.7, chin_triangle=0.4, mouth_scale_horiz_decr=0.4, nose_scale_horiz_decr=0.3, lr_cheek_bones_incr=0.4, neck_scale_vert_incr=0.4),
        car=car(1.65, 1.62, (0.98, 1.02, 1.0), 1.14, 1.04, 0.82, 0.34, olhos=(1.30, 1.30), boca=(1.0, 1.06, 1.05), extra=[queixo(-0.03, 0.02, 0.28)]),
        pele=pele("f", 0.25, "#dcb48e", asia=True, rubor=0.20, labios=("#b04a52", 0.60)), olho="#2a1c14", roupas=[tailleur("#6b5bb5", "#f6f4ef")], **BAIXO("#2b2340", "#e0b898"),
        cabelo="bob01", cabelo_cor="#1c1512", contraste_fios=0.8, cortina=dict(), sobrancelha="eyebrow006", sobrancelha_cor="#17110f", sobrancelha_esc=(1.0, 1.5, 1.0), cilios="eyelashes02", oculos=dict(forma="gatinho", raio=0.285, armacao="#2b2340", esp=0.024),
        pose="pasta", pose_fala="pasta", objetos=[dict(tipo="pasta", mao="l", cor=18)], abre_bracos=3, anims=FALA),
    "bento": dict(                                                         # professor e mentor: barba branca, bochechas rosadas, suéter e livro
        receita=corpo("m", 0.80, {"caucasian": 1.0}, 0.55, -0.1, stomach_pregnant_incr=0.45, head_round=0.8, head_fat_incr=0.4, lr_cheek_volume_incr=0.7, nose_volume_incr=0.6, nose_point_up=0.4, lr_eye_bag_incr=0.4, mouth_angles_up=0.4, lr_ear_scale_incr=0.6),
        car=car(1.68, 1.68, (1.05, 0.98, 1.0), 1.28, 1.16, 0.76, 0.50, nariz=(1.38, 1.22, 1.30), boca=(1.08, 1.05, 1.05), extra=[maca(0.08, 0.05, 0.07)]),
        pele=pele("m", 0.80, "#efc9ac", rubor=0.38), olho="#4d4030", roupas=[malha("#8a5a2b", "#4b4036", trico=16)], **SOCIAL("#4a2c1c", "#8a5a2b"),
        cabelo="short02", cabelo_cor="#e9e6df", contraste_fios=0.7, sobrancelha="eyebrow009", sobrancelha_cor="#e6e2da", sobrancelha_esc=(1.05, 1.7, 1.0), barba=dict(volume=0.95), barba_cor="#ece9e2", oculos=dict(forma="redondo", raio=0.27, armacao="#c79a3a", metal=1.0, esp=0.020),
        lenco=None, broches=(), pose="livro", pose_fala="livro", objetos=[dict(tipo="livro", mao="l", cor=19)], abre_bracos=7, anims=FALA),
    "cornelio": dict(                                                      # deputado: peito estufado, bigode e voz de rádio
        receita=corpo("m", 0.55, {"caucasian": 0.9, "african": 0.1}, 0.55, 0.35, stomach_pregnant_incr=0.45, measure_shoulder_dist_incr=0.5, head_rectangular=0.7, chin_width_incr=1.0, chin_prominent_incr=0.8, chin_cleft_incr=0.6, neck_double_incr=0.7, nose_hump_incr=0.7, nose_volume_incr=0.4, lr_eye_bag_incr=0.5, mouth_scale_horiz_incr=0.5, lr_ear_scale_incr=0.4),
        car=car(1.78, 1.62, (1.02, 1.03, 1.0), 1.34, 1.16, 0.78, 0.60, olhos=(1.26, 1.30), nariz=(1.28, 1.18, 1.36), boca=(1.16, 1.10, 1.06), extra=[queixo(-0.10, 0.16), mandibula(0.10), arcada(0, 0.06), papada(0.06)]),
        pele=pele("m", 0.55, "#d9a981", rubor=0.32, sombra=0.18), olho="#33241a", roupas=[terno("#1d2f5a", dict(cor="#c9a227"), modelo="classico")], **SOCIAL(),
        cabelo="short04", cabelo_cor="#2a2321", cabelo_esc=[("mover", (0, 8.5, 0.3), (0.8, 0.5, 0.8), (0, 0.08, 0))], sobrancelha="eyebrow009", sobrancelha_esc=(1.08, 1.35, 1.0), barba=dict(estilo="bigode"), barba_cor="#3d2f29", broches=[(0.86, 1.05, 0, 0.15)], anel=True, pose="lapela", abre_bracos=8, anims=FALA),
    # ───────── nível 2: a Secretaria ─────────
    "marlene": dict(                                                       # articuladora: diplomática e calorosa, pérolas e rosa
        receita=corpo("f", 0.45, {"caucasian": 0.75, "african": 0.25}, 0.45, 0.0, head_round=0.4, lr_cheek_volume_incr=0.5, lr_cheek_bones_incr=0.5, mouth_scale_horiz_incr=0.6, mouth_upperlip_volume_incr=0.4, mouth_lowerlip_volume_incr=0.5, mouth_angles_up=0.4, nose_point_up=0.3, neck_double_incr=0.2),
        car=car(1.64, 1.62, (1.02, 1.0, 1.0), 1.18, 1.04, 0.80, 0.42, olhos=(1.36, 1.44), boca=(1.16, 1.12, 1.06), extra=[maca(0.07, 0.04, 0.06)]),
        pele=pele("f", 0.45, "#d2a07a", rubor=0.32, labios=("#b8274f", 0.80), extra=[sombra_olho("#a8506e", 0.30)]), olho="#2c1c12", roupas=[tailleur("#b4457e", "#fbeef4", modelo="saia")], **BAIXO("#7c2a55", "#cb9771"),
        cabelo="long01", cabelo_cor="#4d3125", contraste_fios=0.58, sobrancelha="eyebrow002", sobrancelha_cor="#3b2a22", cilios="eyelashes02", brincos=True, colar="perola", anel=True, pose="cintura:l", abre_bracos=5, anims=FALA),
    "valdemar": dict(                                                      # consultor de termos difíceis: testa enorme, cavanhaque, gravata-borboleta
        receita=corpo("m", 0.70, {"caucasian": 1.0}, -0.15, -0.3, head_scale_vert_incr=0.25, head_oval=0.3, forehead_scale_vert_incr=0.3, nose_hump_incr=0.9, nose_scale_vert_incr=0.5, nose_point_down=0.3, mouth_scale_horiz_decr=0.3, mouth_angles_down=0.2, lr_eye_bag_incr=0.5, lr_cheek_inner_incr=0.5, lr_ear_scale_incr=0.6, neck_scale_vert_incr=0.4),
        car=car(1.80, 1.60, (0.96, 1.10, 1.0), 1.24, 1.14, 0.86, 0.40, olhos=(1.24, 1.24), nariz=(1.16, 1.22, 1.46), extra=[nariz_ponta(-0.06, 0.10), testa(0.05, 0.06), queixo(-0.05, 0.08, 0.28)]),
        pele=pele("m", 0.70, "#e8c7a6", rubor=0.26), olho="#4a3a2c", roupas=[terno("#5c7434", dict(cor="#7a1f2a", bolinha=("#e2c15a", 26, 5)), "#f3f1e6", modelo="borboleta")], **SOCIAL("#3a2418", "#5c7434"),
        cabelo=dict(estilo="coroa", volume=0.7), cabelo_cor="#a9a49b", contraste_fios=0.7, sobrancelha="eyebrow012", sobrancelha_cor="#9c968c", sobrancelha_esc=(1.05, 1.4, 1.0), barba=dict(estilo="cavanhaque", queda=1.5), barba_cor="#c3beb5", oculos=dict(forma="quadrado", raio=0.30, armacao="#2a1c14", esp=0.034), pose="alisa_barba", abre_bracos=4, anims=FALA),
    "lucia": dict(                                                         # prefeita: preside a sala, sorri com a voz e cobra prazo
        receita=corpo("f", 0.52, {"caucasian": 0.6, "african": 0.4}, 0.25, 0.15, head_square=0.3, lr_cheek_bones_incr=0.8, chin_prominent_incr=0.5, chin_width_incr=0.2, mouth_scale_horiz_incr=0.5, mouth_laugh_lines_out=0.4, nose_hump_incr=0.3, measure_shoulder_dist_incr=0.4),
        car=car(1.67, 1.60, (1.03, 1.0, 1.0), 1.18, 1.04, 0.81, 0.45, olhos=(1.30, 1.34), boca=(1.14, 1.08, 1.05), extra=[queixo(-0.05, 0.07, 0.36), maca(0.06)]),
        pele=pele("f", 0.52, "#c98f6b", rubor=0.24, labios=("#a8323a", 0.75), extra=[sombra_olho("#4c5f6a", 0.25)]), olho="#2d1c12", roupas=[tailleur("#0f7d8c", "#f2f7f6", modelo="trespassado")], **BAIXO("#17323a", "#c08a66"),
        cabelo="bob02", cabelo_cor="#38231a", contraste_fios=0.7, cortina=dict(), sobrancelha="eyebrow003", sobrancelha_cor="#2b1d16", cilios="eyelashes01", brincos=True, colar="ouro", broches=[(0.80, 1.0, 1, 0.13)], pose="cintura", abre_bracos=4, anims=FALA),
    "nelson": dict(                                                        # vereador: barrigudo, simpático, suspensórios e aperto de mão pronto
        receita=corpo("m", 0.45, {"caucasian": 1.0}, 0.75, -0.1, stomach_pregnant_incr=0.75, head_round=0.7, head_fat_incr=0.7, lr_cheek_volume_incr=0.9, neck_double_incr=0.8, nose_volume_incr=0.9, nose_point_width_incr=0.8, mouth_scale_horiz_incr=0.8, mouth_dimples_in=0.7, mouth_laugh_lines_out=0.7, lr_ear_scale_incr=0.4),
        car=car(1.69, 1.68, (1.08, 0.95, 1.0), 1.32, 1.18, 0.76, 0.55, nariz=(1.50, 1.28, 1.34), boca=(1.24, 1.12, 1.08), extra=[papada(0.12, -0.02), maca(0.08, 0.04, 0.06)]),
        pele=pele("m", 0.45, "#e1b48c", rubor=0.40, sombra=0.14), olho="#3a2a1c", roupas=[camisa("#dd7236", "#4a3a30")], **SOCIAL("#4a2c1c", "#4a3a30"),
        cabelo=dict(estilo="risca", risca=0.44, topete=0.10), cabelo_cor="#4a3324", sobrancelha="eyebrow001", sobrancelha_cor="#3a2a20", sobrancelha_esc=(1.05, 1.5, 1.0), suspensorios=17, relogio=True, pose="palma", abre_bracos=9, anims=FALA),
    "rita": dict(                                                          # regulação: técnica, humor seco, fone no ouvido
        receita=corpo("f", 0.25, {"african": 0.9, "caucasian": 0.1}, 0.15, 0.1, head_oval=0.4, lr_cheek_bones_incr=0.6, chin_width_incr=0.2, mouth_angles_down=0.15, mouth_lowerlip_volume_incr=0.3),
        car=car(1.64, 1.62, (1.0, 1.0, 1.0), 1.18, 1.08, 0.80, 0.42, olhos=(1.30, 1.28), boca=(1.08, 1.06, 1.05), extra=[arcada(-0.01, 0.03)]),
        pele=pele("f", 0.25, "#a8714f", escura=True, rubor=0.16, labios=("#8e3a44", 0.55)), olho="#2a1a10", roupas=blusa("#6b5bb5", calca="#2c2838"), **BAIXO("#241f30", "#2c2838"),
        cachos=dict(passo=0.20, semente=8), cabelo_cor="#241914", sobrancelha="eyebrow003", sobrancelha_cor="#1a120e", sobrancelha_esc=(1.0, 1.2, 1.0), cilios="eyelashes01", oculos=dict(forma="quadrado", raio=0.30, armacao="#c5262e", esp=0.030), cracha="RITA|REGULAÇÃO", cracha_cor=18, pose="cintura:r", abre_bracos=5, anims=FALA),
    "edu": dict(                                                           # gerente da UBS: enfermeiro acolhedor e cansado, barba curta
        receita=corpo("m", 0.15, {"african": 0.4, "caucasian": 0.6}, 0.15, 0.15, head_oval=0.4, lr_eye_bag_incr=0.6, nose_volume_incr=0.4, mouth_angles_up=0.2, eyebrows_angle_up=0.2, lr_cheek_volume_incr=0.2),
        car=car(1.75, 1.58, (1.0, 1.0, 1.0), 1.26, 1.18, 0.82, 0.45, nariz=(1.20, 1.10, 1.18), boca=(1.10, 1.08, 1.05), extra=[queixo(-0.02, 0.05)]),
        pele=pele("m", 0.15, "#b98562", rubor=0.22, extra=[olheira(0.30)]), olho="#2b1b12", roupas=[camiseta("#2e8a7a", "#27766a", "06")], **TENIS("#e9ecec", "#2e8a7a"),
        cabelo="short01", cabelo_cor="#1d1510", sobrancelha="eyebrow001", sobrancelha_esc=(0.96, 1.25, 1.0), barba=dict(estilo="curta"), barba_cor="#3a2a20", estetoscopio=True, cracha="EDU|UBS", cracha_cor=12, abre_bracos=6, anims=FALA),
    # ───────── nível 3: o consórcio regional ─────────
    "heitor": dict(                                                        # diretor do hospital: alto, olheiras, meia-lua na ponta do nariz
        receita=corpo("m", 0.75, {"caucasian": 1.0}, -0.20, -0.1, head_rectangular=0.7, head_scale_vert_incr=0.4, nose_scale_vert_incr=0.6, nose_hump_incr=0.6, lr_eye_bag_incr=1.0, mouth_angles_down=0.4, lr_cheek_inner_incr=0.4, lr_cheek_trans_down=0.5, chin_height_incr=0.4, lr_ear_scale_incr=0.5),
        car=car(1.84, 1.56, (0.95, 1.08, 1.0), 1.26, 1.16, 0.88, 0.42, olhos=(1.28, 1.28), nariz=(1.24, 1.26, 1.36), extra=[queixo(-0.10, 0.06, 0.34), nariz_ponta(-0.04, 0.06)]),
        pele=pele("m", 0.75, "#d9ab87", rubor=0.22, extra=[olheira(0.42)]), olho="#3a2a1c", roupas=[terno("#f3f5f6", "#2a6fb0", "#cfe0f2", "#3b4a5e", jaleco=(8, 2.5))], **SOCIAL("#2a2320", "#3b4a5e"),
        cabelo="short02", cabelo_cor="#d3d1cc", contraste_fios=0.8, piso_fios=0.62, sobrancelha="eyebrow009", sobrancelha_cor="#b5b1aa", sobrancelha_esc=(1.0, 1.35, 1.0), oculos=dict(forma="meia-lua", raio=0.25, desce=-0.13, armacao="#c79a3a", metal=1.0, esp=0.018, entra=0.02), estetoscopio=True, pose="bolso", abre_bracos=5, anims=FALA),
    "osvaldo": dict(                                                       # prefeito vizinho: teimoso, queimado de sol, polegar no cinto
        receita=corpo("m", 0.55, {"african": 0.5, "caucasian": 0.5}, 0.65, 0.4, stomach_pregnant_incr=0.70, head_square=0.7, head_fat_incr=0.4, chin_width_incr=0.8, neck_double_incr=0.6, nose_volume_incr=0.7, nose_point_width_incr=0.6, lr_cheek_volume_incr=0.6, mouth_scale_horiz_incr=0.5, neck_scale_horiz_incr=0.6),
        car=car(1.71, 1.64, (1.07, 0.96, 1.0), 1.38, 1.22, 0.76, 0.60, olhos=(1.26, 1.28), nariz=(1.42, 1.22, 1.28), boca=(1.16, 1.08, 1.05), extra=[mandibula(0.11), arcada(-0.02, 0.07), queixo(-0.04, 0.08)]),
        pele=pele("m", 0.55, "#a9724f", rubor=0.30, sombra=0.16), olho="#2d1c12", roupas=[camisa("#a35a2a", "#3f5674", xadrez=("#f0d8b8", 52, 15))], **BOTA("#6b4226"),
        cabelo="short04", cabelo_cor="#2b1d16", cabelo_esc=[("mover", (0, 8.35, 0.95), (0.75, 0.55, 0.60), (0, 0.18, 0.12))], sobrancelha="eyebrow009", sobrancelha_esc=(1.12, 1.5, 1.0), barba=dict(estilo="bigode", volume=1.2), barba_cor="#43301f", lenco=11, pose="cintura", abre_bracos=9, anims=FALA),
    "sonia": dict(                                                         # secretária-executiva: precisa e paciente, óculos e rabo de cavalo
        receita=corpo("f", 0.35, {"caucasian": 1.0}, -0.20, -0.1, head_oval=0.6, lr_cheek_bones_incr=0.4, nose_scale_vert_incr=0.4, nose_point_up=0.2, chin_prominent_incr=0.2, neck_scale_vert_incr=0.3, mouth_scale_horiz_incr=0.2),
        car=car(1.70, 1.58, (0.97, 1.04, 1.0), 1.14, 1.04, 0.85, 0.36, olhos=(1.32, 1.36), nariz=(1.05, 1.10, 1.18), extra=[queixo(-0.04, 0.04, 0.28)]),
        pele=pele("f", 0.35, "#e0b48f", rubor=0.26, labios=("#a83e4c", 0.65)), olho="#3a2418", roupas=[tailleur("#7a4fa8", "#f3ecf8", calca="#2f2a3c")], **BAIXO("#2f2a3c", "#2f2a3c"),
        cabelo="ponytail01", cabelo_cor="#6a4029", contraste_fios=0.70, sobrancelha="eyebrow006", sobrancelha_cor="#4a2a1a", sobrancelha_esc=(1.0, 1.6, 1.0), cilios="eyelashes02", oculos=dict(forma="quadrado", raio=0.29, armacao="#3a2418", esp=0.026), pose="pasta", pose_fala="pasta", objetos=[dict(tipo="pasta", mao="l", cor=21)], abre_bracos=3, anims=FALA),
    # ───────── nível 4: o governo do estado ─────────
    "teodoro": dict(                                                       # governador: queixo de estátua, mãos para trás
        receita=corpo("m", 0.55, {"caucasian": 0.75, "african": 0.25}, 0.10, 0.45, measure_shoulder_dist_incr=0.8, head_rectangular=0.8, chin_width_incr=1.0, chin_prominent_incr=1.0, chin_cleft_incr=0.7, chin_height_incr=0.5, nose_hump_incr=0.6, lr_cheek_bones_incr=0.8, eyebrows_trans_down=0.3, lr_eye_bag_incr=0.3),
        car=car(1.84, 1.52, (1.0, 1.04, 1.0), 1.28, 1.14, 0.84, 0.55, olhos=(1.22, 1.24), nariz=(1.12, 1.12, 1.28), boca=(1.10, 1.06, 1.05), extra=[queixo(-0.12, 0.18, 0.46), mandibula(0.10), arcada(0, 0.07)]),
        pele=pele("m", 0.55, "#c68d64", rubor=0.20, sombra=0.20), olho="#2d1c12", roupas=[terno("#1d5fa8", dict(cor="#e9e4d8"), "#f7f7f4")], **SOCIAL(),
        cabelo="short02", cabelo_cor="#4a4847", sobrancelha="eyebrow008", sobrancelha_cor="#2e2c2b", sobrancelha_esc=(1.08, 1.3, 1.0), broches=[(0.86, 1.05, 1, 0.14)], relogio=True, pose="atras", abre_bracos=6, anims=FALA),
    "leandro": dict(                                                       # engenheiro fiscal de obras: capacete, colete e prancheta
        receita=corpo("m", 0.25, {"african": 1.0}, 0.10, 0.70, measure_shoulder_dist_incr=0.6, head_square=0.5, chin_width_incr=0.6, lr_cheek_bones_incr=0.4, nose_volume_incr=0.3, neck_scale_horiz_incr=0.6),
        car=car(1.80, 1.52, (1.02, 0.98, 1.0), 1.38, 1.26, 0.82, 0.55, olhos=(1.26, 1.30), nariz=(1.18, 1.08, 1.15), boca=(1.14, 1.08, 1.05), extra=[mandibula(0.08), queixo(-0.03, 0.06)]),
        pele=pele("m", 0.25, "#8d5b3d", escura=True, rubor=0.12), olho="#2a1a10", roupas=[camisa("#dfe6ec", "#3f5674")], **BOTA("#a9742f"), raspado=("#1a120d", 0.85), cabelo_cor="#1f1612", sobrancelha="eyebrow009", sobrancelha_cor="#17100c", sobrancelha_esc=(1.0, 1.15, 1.0),
        capacete=20, colete=dict(cor=10, faixas=[(2.15, 2.55, None), (0.95, 1.35, None)]), cracha="LEANDRO|OBRAS", cracha_cor=9, barba=dict(estilo="curta"), barba_cor="#2b201a", pose="prancheta", pose_fala="prancheta", objetos=[dict(tipo="prancheta", mao="l", cor=9)], abre_bracos=8, anims=FALA),
    "iara": dict(                                                          # conselheira do Tribunal de Contas: serena e implacável
        receita=corpo("f", 0.62, {"african": 0.45, "caucasian": 0.55}, -0.10, 0.0, head_oval=0.4, lr_cheek_bones_incr=1.0, chin_prominent_incr=0.4, mouth_scale_horiz_decr=0.2, mouth_angles_down=0.25, nose_hump_incr=0.4, lr_eye_bag_incr=0.3, neck_scale_vert_incr=0.3),
        car=car(1.68, 1.58, (0.99, 1.04, 1.0), 1.16, 1.04, 0.84, 0.38, olhos=(1.28, 1.24), nariz=(1.10, 1.10, 1.20), extra=[maca(0.05, 0.05, 0.07), queixo(-0.05, 0.05, 0.30)]),
        pele=pele("f", 0.62, "#b9835c", rubor=0.16, labios=("#7c2c38", 0.70)), olho="#2d1c12", roupas=[tailleur("#4a2f68", "#efe9f4", modelo="saia")], **BAIXO("#2a1b3a", "#a9764f"),
        cabelo="bob01", cabelo_cor="#b9b6b1", contraste_fios=0.38, cortina=dict(), sobrancelha="eyebrow003", sobrancelha_cor="#6a625c", sobrancelha_esc=(1.0, 1.15, 1.0), cilios="eyelashes01", brincos=True, oculos=dict(forma="redondo", raio=0.28, armacao="#17141c", esp=0.026), pose="livro", pose_fala="livro", objetos=[dict(tipo="livro", mao="l", cor=5)], abre_bracos=4, anims=FALA),
    # ───────── nível 5: o Ministério ─────────
    "cecilia": dict(                                                       # programas federais: organizada, animada, cachos soltos
        receita=corpo("f", 0.25, {"caucasian": 0.6, "african": 0.4}, 0.20, 0.0, head_round=0.6, lr_cheek_volume_incr=0.6, mouth_scale_horiz_incr=0.7, mouth_dimples_in=0.8, mouth_angles_up=0.5, nose_point_up=0.5, nose_scale_vert_decr=0.3),
        car=car(1.62, 1.66, (1.04, 0.97, 1.0), 1.18, 1.08, 0.79, 0.42, olhos=(1.40, 1.50), nariz=(1.10, 1.0, 1.12), boca=(1.18, 1.14, 1.06), extra=[maca(0.07, 0.04, 0.06)]),
        pele=pele("f", 0.25, "#c98f6b", rubor=0.32, labios=("#b8474a", 0.60)), olho="#2d1c12", roupas=blusa("#0f8c6a", calca="#e4dccb"), **BAIXO("#8a5a2b", "#c08a66"),
        cachos=dict(passo=0.235, semente=5), cabelo_cor="#3a261b", sobrancelha="eyebrow001", sobrancelha_cor="#2b1d16", sobrancelha_esc=(1.0, 1.1, 1.0), cilios="eyelashes02", brincos=True, colar=True, pose="prancheta", pose_fala="prancheta", objetos=[dict(tipo="prancheta", mao="l", cor=20)], abre_bracos=5, anims=FALA),
    "ramiro": dict(                                                        # senador: papada, trespassado vinho, elogia antes de cobrar
        receita=corpo("m", 0.80, {"caucasian": 1.0}, 0.70, 0.0, stomach_pregnant_incr=0.75, head_square=0.4, head_fat_incr=0.7, neck_double_incr=1.0, lr_cheek_volume_incr=0.6, lr_cheek_trans_down=0.8, nose_volume_incr=1.0, nose_point_width_incr=1.0, lr_eye_bag_incr=0.9, mouth_angles_down=0.2, mouth_lowerlip_volume_incr=0.5, lr_ear_scale_incr=0.8),
        car=car(1.72, 1.66, (1.08, 0.98, 1.0), 1.30, 1.14, 0.76, 0.62, olhos=(1.24, 1.22), nariz=(1.55, 1.30, 1.34), boca=(1.16, 1.06, 1.06), extra=[papada(0.16, -0.05, 0.05), queixo(-0.02, 0.05), arcada(0.02, 0.05)]),
        pele=pele("m", 0.80, "#d9a484", rubor=0.46), olho="#3a2a1c", roupas=[terno("#7c2a2c", dict(cor="#24324f", bolinha=("#e2c15a", 24, 4)), "#f6efe8", modelo="trespassado")], **SOCIAL("#2a1618", "#7c2a2c"),
        cabelo="short04", cabelo_cor="#a7a39c", contraste_fios=0.85, sobrancelha="eyebrow009", sobrancelha_cor="#8a857c", sobrancelha_esc=(1.15, 1.9, 1.0), anel=True, broches=[(0.92, 1.15, 7, 0.14)], pose="lapela", abre_bracos=10, anims=FALA),
    "pedro": dict(                                                         # auditor da Controladoria: seco, educado, não pisca
        receita=corpo("m", 0.18, {"caucasian": 1.0}, -0.45, -0.2, head_oval=0.5, head_scale_vert_incr=0.3, lr_cheek_inner_incr=0.3, nose_scale_vert_incr=0.5, nose_scale_horiz_decr=0.2, mouth_scale_horiz_decr=0.4, chin_width_decr=0.4, neck_scale_vert_incr=0.6, lr_ear_wing_incr=0.7),
        car=car(1.77, 1.56, (0.95, 1.05, 1.0), 1.22, 1.16, 0.88, 0.32, olhos=(1.34, 1.38), nariz=(1.05, 1.16, 1.26), extra=[orelha(1.12), queixo(-0.02, 0.0, 0.28)]),
        pele=pele("m", 0.18, "#e0b48f", rubor=0.22, sombra=0.10), olho="#2d1c12", roupas=[camisa("#7fa9cf", "#2b2f3c")], **SOCIAL("#1e1a1c", "#2b2f3c"),
        cabelo="short01", cabelo_cor="#38261c", sobrancelha="eyebrow001", sobrancelha_cor="#2b1d16", sobrancelha_esc=(1.0, 1.25, 1.0), oculos=dict(forma="quadrado", raio=0.31, armacao="#111318", esp=0.036), gravata=dict(cor="#24324f"), cracha="PEDRO|AUDITORIA", cracha_cor=9, pose="prancheta", pose_fala="prancheta", objetos=[dict(tipo="prancheta", mao="l", cor=17)], abre_bracos=3, anims=FALA),
    # ───────── nível 6: o Planalto ─────────
    "augusto": dict(                                                       # presidente (simulado): calmo, faixa atravessada, mãos à frente
        receita=corpo("m", 0.72, {"african": 0.55, "caucasian": 0.45}, 0.20, 0.25, measure_shoulder_dist_incr=0.5, head_oval=0.4, chin_width_incr=0.4, chin_prominent_incr=0.5, lr_cheek_bones_incr=0.7, nose_volume_incr=0.4, mouth_laugh_lines_out=0.7, lr_eye_bag_incr=0.5, mouth_angles_up=0.2),
        car=car(1.78, 1.56, (1.0, 1.03, 1.0), 1.26, 1.12, 0.82, 0.50, olhos=(1.24, 1.26), nariz=(1.24, 1.14, 1.20), boca=(1.12, 1.06, 1.05), extra=[queixo(-0.06, 0.08), arcada(0.01, 0.05)]),
        pele=pele("m", 0.72, "#b9835c", rubor=0.18), olho="#2d1c12", roupas=[terno("#14603e", dict(cor="#c9a227"), "#f7f7f4")], **SOCIAL(),
        cabelo="short01", cabelo_cor="#d6d4d0", contraste_fios=0.7, piso_fios=0.62, sobrancelha="eyebrow008", sobrancelha_cor="#98938b", sobrancelha_esc=(1.05, 1.3, 1.0), faixa=dict(medalha=False), pose="frente", abre_bracos=6, anims=FALA),
    "helena": dict(                                                        # ministra da Fazenda: seca, rápida, a conta fecha
        receita=corpo("f", 0.45, {"caucasian": 1.0}, -0.40, -0.1, head_oval=0.5, head_scale_vert_incr=0.2, chin_triangle=0.5, nose_scale_vert_incr=0.5, nose_hump_incr=0.5, nose_scale_horiz_decr=0.3, mouth_scale_horiz_decr=0.2, mouth_upperlip_volume_decr=0.3, lr_cheek_bones_incr=0.7, lr_cheek_inner_incr=0.3, neck_scale_vert_incr=0.4),
        car=car(1.69, 1.56, (0.95, 1.06, 1.0), 1.14, 1.02, 0.87, 0.34, olhos=(1.26, 1.26), nariz=(1.0, 1.18, 1.36), extra=[nariz_ponta(-0.02, 0.07), queixo(-0.05, 0.05, 0.26)]),
        pele=pele("f", 0.45, "#e0b48f", rubor=0.18, labios=("#9c2f34", 0.78)), olho="#3a2418", roupas=[tailleur("#a8821f", "#faf5e4", modelo="trespassado", calca="#2f2a20")], **BAIXO("#241f18", "#2f2a20"),
        cabelo="bob02", cabelo_cor="#4a2e1e", contraste_fios=0.6, cortina=dict(), sobrancelha="eyebrow011", sobrancelha_cor="#3a2418", sobrancelha_esc=(1.0, 1.5, 1.0), cilios="eyelashes01", brincos=True, oculos=dict(forma="meia-lua", raio=0.25, desce=-0.10, armacao="#7a1f2a", esp=0.022, entra=0.02), pose="pasta+cintura:r", pose_fala="pasta", objetos=[dict(tipo="pasta", mao="l", cor=5)], abre_bracos=3, anims=FALA),
    "goncalo": dict(                                                       # líder do governo: macio, bronzeado, vende acordo como seguro
        receita=corpo("m", 0.40, {"african": 0.4, "caucasian": 0.6}, 0.05, 0.25, head_triangular=0.3, head_oval=0.4, lr_cheek_bones_incr=0.7, chin_cleft_incr=0.5, chin_prominent_incr=0.5, mouth_scale_horiz_incr=1.0, mouth_angles_up=0.5, mouth_dimples_in=0.6, nose_hump_incr=0.4, eyebrows_angle_up=0.4),
        car=car(1.79, 1.56, (0.99, 1.02, 1.0), 1.28, 1.14, 0.84, 0.42, olhos=(1.28, 1.24), nariz=(1.12, 1.10, 1.24), boca=(1.26, 1.12, 1.06), extra=[queixo(-0.07, 0.10, 0.34)]),
        pele=pele("m", 0.40, "#a9724f", rubor=0.20, sombra=0.14), olho="#2d1c12", roupas=[terno("#d8cdb8", None, "#d86a30", "#d8cdb8", sem_gravata=True)], **SOCIAL("#6b3f22", "#d8cdb8"),
        cabelo="short04", cabelo_cor="#231711", cabelo_esc=[("mover", (0, 8.35, 0.95), (0.75, 0.55, 0.60), (0, 0.26, 0.18)), ("mover", (0, 8.5, 0.2), (0.8, 0.5, 0.8), (0, 0.10, 0))], sobrancelha="eyebrow002", sobrancelha_cor="#231711", sobrancelha_esc=(1.05, 1.25, 1.0), relogio=True, anel=True, colar="ouro", pose="palma", abre_bracos=5, anims=FALA),
    # ───────── nível 7: a campanha ─────────
    "vivian": dict(                                                        # campanha: elétrica, cabelo rosa, celular na mão
        receita=corpo("f", 0.06, {"caucasian": 0.85, "asian": 0.15}, -0.20, 0.1, head_oval=0.4, head_triangular=0.2, lr_cheek_bones_incr=0.7, mouth_scale_horiz_incr=0.5, mouth_upperlip_volume_incr=0.5, mouth_lowerlip_volume_incr=0.5, mouth_angles_up=0.4, nose_point_up=0.7, nose_scale_vert_decr=0.2, lr_eye_corner1_up=0.6),
        car=car(1.68, 1.62, (1.0, 1.0, 1.0), 1.16, 1.16, 0.84, 0.36, olhos=(1.46, 1.54), nariz=(0.98, 0.96, 1.10), boca=(1.14, 1.16, 1.06), extra=[queixo(-0.02, 0.04, 0.26), maca(0.04, 0.05, 0.05)]),
        pele=pele("f", 0.06, "#d9ab87", rubor=0.34, labios=("#d42d74", 0.85), extra=[sombra_olho("#c43c86", 0.50)]), olho="#3d2414", roupas=[jaqueta("#d94a8c", "#fdf6fa", "#f0ece8", 0.25)], **TENIS("#fbf7f9", "#d94a8c"),
        cabelo="braid01", cabelo_cor="#cf3f82", contraste_fios=0.18, cortina=dict(abre=40, abre2=30, alto=8.12, baixo=7.45), sobrancelha="eyebrow002", sobrancelha_cor="#7a2c50", cilios="eyelashes02", brincos=True, pose="celular", pose_fala="celular", objetos=[dict(tipo="celular", mao="r", cor=15)], abre_bracos=4, anims=FALA),
    "claudio": dict(                                                       # jornalista e mediador: neutro, firme, microfone na mão
        receita=corpo("m", 0.40, {"caucasian": 0.85, "african": 0.15}, 0.0, 0.1, head_rectangular=0.5, chin_width_incr=0.5, lr_cheek_bones_incr=0.4, nose_hump_incr=0.3, mouth_laugh_lines_out=0.5, lr_eye_bag_incr=0.4),
        car=car(1.77, 1.56, (1.0, 1.02, 1.0), 1.24, 1.12, 0.83, 0.45, olhos=(1.28, 1.30), nariz=(1.14, 1.10, 1.22), boca=(1.10, 1.06, 1.05), extra=[queixo(-0.05, 0.08), arcada(0.01, 0.03)]),
        pele=pele("m", 0.40, "#c68d64", rubor=0.20, sombra=0.16), olho="#2d1c12", roupas=[terno("#444b5a", dict(cor="#2f6fb5"), "#f4f5f7", risca=("#7d8698", 16))], **SOCIAL(),
        cabelo=dict(estilo="risca", risca=0.40, topete=0.05, volume=0.9, entradas=0.05), cabelo_cor="#3a2a20", sobrancelha="eyebrow001", sobrancelha_cor="#2b1d16", sobrancelha_esc=(1.0, 1.4, 1.0), pose="microfone", pose_fala="microfone", objetos=[dict(tipo="microfone", mao="r")], abre_bracos=5, anims=FALA),
    "estevao": dict(                                                       # o Barão: untuoso, dourado, monóculo e bengala
        receita=corpo("m", 0.88, {"caucasian": 1.0}, 0.80, -0.3, stomach_pregnant_incr=1.0, head_round=0.6, head_fat_incr=0.7, neck_double_incr=1.0, lr_cheek_volume_incr=1.0, nose_volume_incr=0.6, nose_hump_incr=0.6, mouth_scale_horiz_incr=0.9, mouth_angles_up=0.6, mouth_laugh_lines_out=0.8, lr_eye_bag_incr=0.8, lr_ear_scale_incr=0.7),
        car=car(1.66, 1.72, (1.10, 0.96, 1.0), 1.28, 1.14, 0.72, 0.60, olhos=(1.24, 1.18), nariz=(1.34, 1.20, 1.44), boca=(1.28, 1.08, 1.07), extra=[papada(0.17, -0.04, 0.05), maca(0.08, 0.05, 0.07), topo(0.05)]),
        pele=pele("m", 0.88, "#e6b796", rubor=0.46), olho="#3a2a1c", roupas=[smoking("#c4922a")], **SOCIAL("#17131a", "#1b1820"),
        cabelo=dict(estilo="coroa", volume=1.0), cabelo_cor="#c9c5bd", contraste_fios=0.8, sobrancelha="eyebrow009", sobrancelha_cor="#b9b4aa", sobrancelha_esc=(1.05, 1.5, 1.0), barba=dict(estilo="cavanhaque", queda=0.9), barba_cor="#d6d2ca", monoculo=True, anel=True, pose="bengala", pose_fala="bengala", objetos=[dict(tipo="bengala", mao="r")], abre_bracos=11, anims=FALA),
    # ───────── avatares do jogador (av1 a av6): do peito para cima; de corpo inteiro, só no trono da coroação final ─────────
    "av1": dict(                                                           # camisa azul
        receita=corpo("m", 0.12, {"caucasian": 0.6, "african": 0.4}, -0.05, 0.2, head_oval=0.4, chin_prominent_incr=0.3, chin_width_incr=0.3, mouth_scale_horiz_incr=0.5, mouth_angles_up=0.3, lr_ear_wing_incr=0.4),
        car=car(1.76, 1.58, (1.0, 1.01, 1.0), 1.26, 1.14, 0.83, 0.42, olhos=(1.34, 1.40), nariz=(1.12, 1.06, 1.18), boca=(1.14, 1.10, 1.05), extra=[queixo(-0.04, 0.07, 0.36)]),
        pele=pele("m", 0.12, "#c68d64", rubor=0.24, sombra=0.06), olho="#2d1c12", roupas=[camisa("#1a46d4", "#2b3140")], **SOCIAL("#2a1c18", "#2b3140"),
        cabelo="short04", cabelo_cor="#241a14", cabelo_esc=[("mover", (0, 8.35, 0.95), (0.75, 0.55, 0.60), (0, 0.18, 0.14))], sobrancelha="eyebrow001", sobrancelha_cor="#1f1610", sobrancelha_esc=(1.0, 1.35, 1.0), relogio=True, abre_bracos=5, anims=TRONO),
    "av2": dict(                                                           # coque e jaleco
        receita=corpo("f", 0.15, {"african": 0.85, "caucasian": 0.15}, 0.05, 0.1, head_oval=0.5, lr_cheek_bones_incr=0.6, mouth_scale_horiz_incr=0.4, mouth_lowerlip_volume_incr=0.3, mouth_angles_up=0.3, neck_scale_vert_incr=0.2),
        car=car(1.67, 1.60, (1.0, 1.01, 1.0), 1.18, 1.06, 0.82, 0.40, olhos=(1.36, 1.40), boca=(1.12, 1.10, 1.05), extra=[queixo(-0.03, 0.04, 0.32), maca(0.05)]),
        pele=pele("f", 0.15, "#8d5b3d", escura=True, rubor=0.16, labios=("#8e3a40", 0.55)), olho="#2a1a10", roupas=[tailleur("#eef4f4", "#2bb3a3", calca="#2bb3a3")], **TENIS("#f3f3f0", "#2bb3a3"),
        cabelo="ponytail01", cabelo_cor="#1b130f", cabelo_fica=sem_rabo, coque=dict(onde=(0, 8.42, -0.38), raio_=0.60), sobrancelha="eyebrow002", sobrancelha_cor="#17110d", cilios="eyelashes02", brincos=True, estetoscopio=True, abre_bracos=4, anims=TRONO),
    "av3": dict(                                                           # cachos
        receita=corpo("f", 0.12, {"african": 1.0}, 0.20, 0.1, head_round=0.4, lr_cheek_volume_incr=0.3, lr_cheek_bones_incr=0.4, mouth_scale_horiz_incr=0.5, mouth_dimples_in=0.5, mouth_angles_up=0.4, nose_point_up=0.2),
        car=car(1.65, 1.62, (1.02, 0.99, 1.0), 1.18, 1.06, 0.80, 0.42, olhos=(1.36, 1.44), boca=(1.14, 1.12, 1.05), extra=[maca(0.06, 0.04, 0.06)]),
        pele=pele("f", 0.12, "#74492f", escura=True, rubor=0.14, labios=("#8a3238", 0.60)), olho="#2a1a10", roupas=blusa("#e2701c", calca="#33284a"), **BAIXO("#33284a", "#33284a"),
        cachos=dict(passo=0.225, semente=11), cabelo_cor="#1d140f", sobrancelha="eyebrow003", sobrancelha_cor="#17100c", sobrancelha_esc=(1.0, 1.15, 1.0), cilios="eyelashes02", brincos=True, colar=True, abre_bracos=5, anims=TRONO),
    "av4": dict(                                                           # bob e blazer
        receita=corpo("f", 0.22, {"caucasian": 1.0}, 0.0, 0.0, head_oval=0.5, lr_cheek_bones_incr=0.5, chin_prominent_incr=0.2, mouth_scale_horiz_incr=0.3, nose_point_up=0.3, mouth_angles_up=0.3),
        car=car(1.68, 1.58, (0.99, 1.02, 1.0), 1.16, 1.04, 0.84, 0.38, olhos=(1.34, 1.40), nariz=(1.02, 1.02, 1.14), boca=(1.08, 1.10, 1.05), extra=[queixo(-0.03, 0.05, 0.30)]),
        pele=pele("f", 0.22, "#dcb18c", rubor=0.28, labios=("#b34550", 0.65)), olho="#4a5d3a", roupas=[tailleur("#6b5bb5", "#f6f4ef", modelo="trespassado")], **BAIXO("#2b2340", "#2b2340"),
        cabelo="bob02", cabelo_cor="#6b3a1f", contraste_fios=0.65, cortina=dict(), sobrancelha="eyebrow006", sobrancelha_cor="#4a2a18", sobrancelha_esc=(1.0, 1.4, 1.0), cilios="eyelashes02", brincos=True, abre_bracos=4, anims=TRONO),
    "av5": dict(                                                           # barba e colete
        receita=corpo("m", 0.25, {"caucasian": 1.0}, 0.15, 0.3, head_square=0.4, chin_width_incr=0.4, lr_cheek_volume_incr=0.2, nose_volume_incr=0.3, mouth_scale_horiz_incr=0.4, mouth_angles_up=0.3, neck_scale_horiz_incr=0.3),
        car=car(1.77, 1.58, (1.03, 0.99, 1.0), 1.28, 1.16, 0.81, 0.48, olhos=(1.32, 1.36), nariz=(1.22, 1.10, 1.20), boca=(1.10, 1.08, 1.05), extra=[mandibula(0.05), queixo(-0.03, 0.05)]),
        pele=pele("m", 0.25, "#d8a67f", rubor=0.28), olho="#3a4a3a", roupas=[camisa("#f0ede4", "#3b4038")], colete=dict(cor=24, faixas=()), **SOCIAL("#4a2c1c", "#3b4038"),
        cabelo="short01", cabelo_cor="#2a1c14", sobrancelha="eyebrow009", sobrancelha_cor="#241811", sobrancelha_esc=(1.0, 1.2, 1.0), barba=dict(estilo="curta"), barba_cor="#35241a", relogio=True, abre_bracos=6, anims=TRONO),
    "av6": dict(                                                           # cabelo liso
        receita=corpo("f", 0.10, {"asian": 0.8, "caucasian": 0.2}, -0.20, 0.0, head_oval=0.6, chin_triangle=0.2, lr_cheek_bones_incr=0.4, mouth_angles_up=0.4, nose_scale_horiz_decr=0.2),
        car=car(1.66, 1.60, (0.98, 1.02, 1.0), 1.14, 1.04, 0.83, 0.36, olhos=(1.34, 1.36), boca=(1.06, 1.10, 1.05), extra=[queixo(-0.02, 0.03, 0.28)]),
        pele=pele("f", 0.10, "#dfb893", asia=True, rubor=0.26, labios=("#c0404a", 0.60)), olho="#2a1c14", roupas=blusa("#d9363e", calca="#2f2a3a"), **BAIXO("#2b2023", "#2f2a3a"),
        cabelo="long01", cabelo_cor="#1b1411", contraste_fios=0.75, sobrancelha="eyebrow006", sobrancelha_cor="#17110f", sobrancelha_esc=(1.0, 1.4, 1.0), cilios="eyelashes02", brincos=True, abre_bracos=4, anims=TRONO),
    # ───────── figurantes: enchem as salas, não têm fala ─────────
    "fig_enfermeira": dict(
        receita=corpo("f", 0.30, {"caucasian": 0.6, "african": 0.4}, 0.25, 0.1, head_round=0.4, mouth_scale_horiz_incr=0.3, mouth_angles_up=0.3),
        car=car(1.64, 1.60, mao=1.18, pe=1.08), pele=pele("f", 0.30, "#c4895e", labios=("#a8483f", 0.45)), olho="#3a2418", roupas=[baby_look("#5b8fd0", "#4d7dba")], **TENIS("#f3f3f0", "#5b8fd0"),
        cabelo="ponytail01", cabelo_cor="#3a2418", cabelo_fica=sem_rabo, coque=dict(onde=(0, 8.10, -0.70), raio_=0.60), sobrancelha="eyebrow002", sobrancelha_cor="#2b1a12", cracha="ENFERMAGEM|UPA", cracha_cor=9, abre_bracos=5, anims=FIGURA),
    "fig_enfermeiro": dict(
        receita=corpo("m", 0.18, {"african": 1.0}, -0.10, 0.2, head_oval=0.4, chin_prominent_incr=0.3, mouth_scale_horiz_incr=0.4),
        car=car(1.76, 1.54, mao=1.26, pe=1.14, perna=0.83, nariz=(1.18, 1.08, 1.14)), pele=pele("m", 0.18, "#7f5136", escura=True, rubor=0.12), olho="#2a1a10", roupas=[camiseta("#2bb3a3", "#259a8c", "06")], **TENIS("#f0f2f1", "#2bb3a3"),
        raspado=("#17100c", 0.85), cabelo_cor="#17100c", sobrancelha="eyebrow009", sobrancelha_cor="#17100c", cracha="ENFERMAGEM|UPA", cracha_cor=12, abre_bracos=6, anims=FIGURA),
    "fig_senhora": dict(
        receita=corpo("f", 0.95, {"caucasian": 0.8, "african": 0.2}, 0.55, -0.3, head_round=0.6, lr_eye_bag_incr=0.5, lr_cheek_volume_incr=0.4, neck_double_incr=0.4, mouth_laugh_lines_out=0.5),
        car=car(1.54, 1.66, (1.03, 0.98, 1.0), 1.20, 1.08, 0.76, 0.42, nariz=(1.20, 1.10, 1.16)), pele=pele("f", 0.95, "#d9ab87", rubor=0.34), olho="#4d4030", roupas=blusa("#c9577a", saia="#4a3a52"), **BAIXO("#4a2c2c", "#cfa07c"),
        cabelo="ponytail01", cabelo_cor="#cbc7c0", contraste_fios=0.7, cabelo_fica=sem_rabo, coque=dict(onde=(0, 8.05, -0.74), raio_=0.58), sobrancelha="eyebrow003", sobrancelha_cor="#9a948b", oculos=dict(forma="redondo", raio=0.27, armacao="#7a2f3d", esp=0.022), colar="perola", abre_bracos=6, anims=FIGURA),
    "fig_senhor": dict(
        receita=corpo("m", 0.95, {"african": 0.6, "caucasian": 0.4}, 0.20, -0.4, head_oval=0.4, lr_eye_bag_incr=0.6, lr_ear_scale_incr=0.7, nose_volume_incr=0.6, lr_cheek_inner_incr=0.3),
        car=car(1.67, 1.60, (1.0, 1.02, 1.0), 1.26, 1.14, 0.80, 0.45, olhos=(1.24, 1.24), nariz=(1.34, 1.18, 1.24)), pele=pele("m", 0.95, "#a9724f", rubor=0.22), olho="#3a2a1c", roupas=[malha("#4f8f6f", "#4a4238")], **SOCIAL("#4a2c1c", "#4a4238"),
        cabelo=dict(estilo="coroa", volume=0.8), cabelo_cor="#d6d3cd", contraste_fios=0.7, sobrancelha="eyebrow009", sobrancelha_cor="#bdb8b0", sobrancelha_esc=(1.0, 1.4, 1.0), barba=dict(estilo="bigode"), barba_cor="#d2cec7", abre_bracos=7, anims=FIGURA),
    "fig_moca": dict(
        receita=corpo("f", 0.05, {"african": 0.7, "caucasian": 0.3}, 0.05, 0.1, head_oval=0.4, mouth_scale_horiz_incr=0.3, lr_cheek_bones_incr=0.4),
        car=car(1.66, 1.58, mao=1.16, pe=1.08, perna=0.83, olhos=(1.34, 1.38)), pele=pele("f", 0.05, "#9a6544", escura=True, rubor=0.16, labios=("#94404a", 0.45)), olho="#2a1a10", roupas=[baby_look("#d9a335", "#4a6a92", 0.45)], **TENIS("#f4f4f1", "#d9a335"),
        cachos=dict(passo=0.27, semente=21), cabelo_cor="#1f1611", sobrancelha="eyebrow002", sobrancelha_cor="#17100c", brincos=True, abre_bracos=5, anims=FIGURA),
    "fig_rapaz": dict(
        receita=corpo("m", 0.05, {"caucasian": 1.0}, -0.15, 0.1, head_oval=0.4, lr_ear_wing_incr=0.5, chin_width_decr=0.2, mouth_scale_horiz_incr=0.3),
        car=car(1.77, 1.56, mao=1.24, pe=1.18, perna=0.85, nariz=(1.10, 1.06, 1.18)), pele=pele("m", 0.05, "#e0b48f", rubor=0.28), olho="#4d5a3a", roupas=[jaqueta("#cc5a4a", "#f1efe8", "#46618a")], **TENIS("#f1f1ee", "#2f3a4a"),
        cabelo="short04", cabelo_cor="#5a3a22", sobrancelha="eyebrow001", sobrancelha_cor="#4a2f1c", abre_bracos=5, anims=FIGURA),
    "fig_servidora": dict(
        receita=corpo("f", 0.40, {"caucasian": 0.7, "african": 0.3}, 0.35, 0.0, head_round=0.4, lr_cheek_volume_incr=0.3, mouth_scale_horiz_incr=0.3),
        car=car(1.65, 1.60, mao=1.16, pe=1.06), pele=pele("f", 0.40, "#d2a07a", rubor=0.26, labios=("#a83e4c", 0.60)), olho="#3a2418", roupas=[tailleur("#17897c", "#f4f1ea", modelo="saia", saia="#2a3440")], **BAIXO("#1f2630", "#c99a7c"),
        cabelo="bob02", cabelo_cor="#8a5230", contraste_fios=0.6, cortina=dict(), sobrancelha="eyebrow002", sobrancelha_cor="#5a3620", brincos=True, cracha="SERVIDORA|PÚBLICA", cracha_cor=12, abre_bracos=5, anims=FIGURA),
    "fig_servidor": dict(
        receita=corpo("m", 0.35, {"asian": 0.7, "caucasian": 0.3}, 0.25, 0.0, head_round=0.4, lr_cheek_volume_incr=0.3, mouth_scale_horiz_incr=0.2),
        car=car(1.72, 1.58, mao=1.24, pe=1.12), pele=pele("m", 0.35, "#dcb087", asia=True, rubor=0.20), olho="#2a1c14", roupas=[camisa("#cfdcec", "#2f3a4e")], **SOCIAL("#2a1c18", "#2f3a4e"),
        cabelo="short04", cabelo_cor="#1b1512", sobrancelha="eyebrow001", sobrancelha_cor="#17110f", gravata=dict(cor="#8a5528"), oculos=dict(forma="quadrado", raio=0.28, armacao="#1b1b22", esp=0.024), cracha="SERVIDOR|PÚBLICO", cracha_cor=9, abre_bracos=6, anims=FIGURA),
    "fig_crianca": dict(
        receita=corpo("m", 0.0, {"african": 0.5, "caucasian": 0.5}, 0.10, 0.0, crianca=0.85, head_round=0.5, lr_cheek_volume_incr=0.4),
        car=car(1.22, 1.42, (1.03, 0.98, 1.0), 1.10, 1.14, 0.88, 0.30, olhos=(1.36, 1.44)), pele=pele("m", 0.0, "#c88a62", rubor=0.34), olho="#2d1c12", roupas=[camiseta("#e2701c", "#3f5f94", contraste=0.45)], **TENIS("#f4f4f1", "#c5262e"),
        cabelo="short04", cabelo_cor="#2b1c14", sobrancelha="eyebrow001", sobrancelha_cor="#241710", abre_bracos=5, anims=FIGURA),
    "fig_operario": dict(
        receita=corpo("m", 0.35, {"african": 0.5, "caucasian": 0.5}, 0.20, 0.6, head_square=0.4, chin_width_incr=0.5, nose_volume_incr=0.4, neck_scale_horiz_incr=0.4),
        car=car(1.75, 1.54, mao=1.36, pe=1.24, nariz=(1.24, 1.10, 1.16)), pele=pele("m", 0.35, "#a9724f", rubor=0.22, sombra=0.16), olho="#2d1c12", roupas=[camisa("#d9b13b", "#3f5674")], colete=dict(cor=10, faixas=[(2.15, 2.55, None), (0.95, 1.35, None)]), **BOTA("#7a5230"),
        raspado=("#1a120d", 0.75), capacete=8, cabelo_cor="#1f1612", sobrancelha="eyebrow009", sobrancelha_cor="#1f1612", barba=dict(estilo="bigode"), barba_cor="#2b1f18", abre_bracos=8, anims=FIGURA),
    "fig_paciente": dict(
        receita=corpo("m", 0.70, {"caucasian": 1.0}, 0.30, -0.3, head_oval=0.3, lr_eye_bag_incr=0.8, nose_volume_incr=0.4, mouth_angles_down=0.3),
        car=car(1.70, 1.58, mao=1.24, pe=1.12, nariz=(1.24, 1.12, 1.20)), pele=pele("m", 0.70, "#dcb394", rubor=0.18, extra=[olheira(0.40)]), olho="#4a4a3a", roupas=[camiseta("#cfe3ea", "#c3d8e0", "06")], **TENIS("#e9ecec", "#cfe3ea"),
        cabelo="short02", cabelo_cor="#8f8a84", contraste_fios=0.7, sobrancelha="eyebrow009", sobrancelha_cor="#7a756e", abre_bracos=3, anims=FIGURA),
}
