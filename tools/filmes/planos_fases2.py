"""As cenas das fases 2 a 7, na mesma ordem e no mesmo tempo da fase 1 (planos_fases.py): posse (a espera, a assinatura, o termo no alto) e festa (o bolo e o flagrante,
a dança, a foto). O que muda de uma para a outra é a piada de cada cargo: a caneta cada vez maior, o lugar em que o Toninho se esconde e quem chama para a foto.
"""
from __future__ import annotations

import math

import bmesh
import bpy
import numpy as np
from mathutils import Matrix

from palco import Ator, B, J, Objeto, abrir, camera, ceu, enquadrar, entre, gira, lim, luz, mix, na_mao, pulso, suave, tirar
from fios import Corrente, Esteira, Fio, Fita, Pano
from planos import NOITE, TOTAL, Confete, Papel, alto, apagar, material, olho, palma, plano
from cenarios_fases2 import VOLANTE
from planos_fases import ANTES, BATIDA, FESTA, FESTA_, POSSE, Assinatura, Chapeu, animar, assinando, caneta_na_mao, gravada, maquiar, rostos_livres, turma  # noqa: F401

PI = math.pi; CARGOS = "objetos_cargos"; COMPASSO = 2 * PI * 1.08                       # uma volta a cada dois tempos da música
TOTAL.update({f"{t}-{n}": c["c"][1] for n in range(2, 8) for t, c in (("posse", POSSE), ("festa", FESTA_))})


# ───────────────────────── ajudantes ─────────────────────────
def vira(a, v):
    """Direção do corpo (x para a esquerda da pessoa, y para cima, z para a frente) no mundo."""
    c, s = math.cos(a.ry), math.sin(a.ry); return np.array([v[0] * c + v[2] * s, v[1], -v[0] * s + v[2] * c])


frente = lambda a, x, y, z: a.pos + vira(a, (x, y, z))                             # ponto em volta da pessoa, em metros


def ao_longo(o, ponta, rumo, esc=1.0, giro=0.0):
    """Põe um objeto comprido (caneta) com a ponta em `ponta` e o corpo na direção `rumo`."""
    e = B(rumo); e = e / np.linalg.norm(e); z = np.array([0, 0, 1.0]); c = np.cross(z, e); s = np.linalg.norm(c); M = np.eye(4); M[:3, :3] = gira(c / s if s > 1e-6 else (1, 0, 0), math.atan2(s, float(z @ e))) @ gira((0, 0, 1), giro) * esc; M[:3, 3] = B(ponta); o.matriz(M)


class Segura:
    """Quem leva um objeto com as duas mãos enquanto os outros batem palma. `onde`: meio do objeto, em volta da pessoa; `meia`: metade da largura; `modo`: "bandeja" (por baixo) ou "lados"."""

    def __init__(s, sc, nome, onde, meia, modo="bandeja", gira_=(0.0, 0.0, 0.0), arquivo=CARGOS, esc=1.0, olha=None, recuo=0.070):
        s.olha = olha; s.recuo = recuo; s.o = Objeto(sc, nome, esc, arquivo) if nome else None; s.onde, s.meia, s.modo, s.g = np.array(onde, float), meia, modo, gira_

    def antes(s, a, t, f):
        a.limpo(); a.gesto("Parado", t + f); a.girar("spine_02", (0, 0, 1), 1.4 * math.sin(COMPASSO / 2 * t + f)); a.girar("neck_01", (0, 0, 1), 2.0 * math.sin(COMPASSO / 2 * t + f + 0.6)); a.fk(); s.c = s.onde + np.array([0, 0.006 * math.sin(COMPASSO * t + f), 0]); x, y, z = s.c
        for l, q in (("l", 1), ("r", -1)):
            if s.modo == "bandeja":
                a.mao(l, frente(a, x + q * s.meia * 0.70, y - 0.040, z - 0.085), vira(a, (q, -0.8, -0.5)), 1.0, vira(a, (-0.15 * q, 0.04, 1)), vira(a, (0, 1, 0.02)))
            else:
                a.mao(l, frente(a, x + q * (s.meia + 0.030), y - 0.05, z - s.recuo), vira(a, (q, -0.9, -0.3)), 1.0, vira(a, (-0.10 * q, 0.20, 1)), vira(a, (-q, 0, 0.10)))
        a.rosto(sorriso=0.75, sobrancelha_surpresa=0.25)

    def depois(s, a, t):
        if s.o:
            s.o.em(frente(a, *s.c), a.ry + s.g[0], s.g[1], s.g[2])


class Veste:
    """Quem festeja com alguma coisa em volta do corpo (um pneu na cintura): o objeto acompanha o quadril."""

    def __init__(s, sc, jeito, nome, desloca=(0.0, 0.0, 0.0), osso="pelvis", arquivo=CARGOS, esc=1.0):
        s.o = Objeto(sc, nome, esc, arquivo); s.jeito, s.d, s.osso = jeito, np.array(desloca, float), osso; from planos import festeja; s.f = festeja

    def antes(s, a, t, f):
        s.f(a, t, s.jeito, f, 0.05)

    def depois(s, a, t):
        a.fk(); p = a.no_mundo(a.T[a.i[s.osso]]); s.o.em(p + s.d, a.ry, 0.05 * math.sin(COMPASSO / 2 * t), 0.06 * math.sin(COMPASSO / 2 * t + 1))


class Pisca:
    """Quem fecha o olho bem na hora da foto."""

    def __init__(s, jeito, quando):
        s.jeito, s.t = jeito, quando; from planos import festeja; s.f = festeja

    def antes(s, a, t, f):
        s.f(a, t, s.jeito, f, 0.05)

    def olhos(s, t):
        return suave(t, s.t - 0.16, s.t - 0.06)


def abraco(a, esq, dir_, k=1.0, sobe=0.085):
    """Na foto, quem joga põe as mãos nos ombros de quem está ao lado (`esq` e `dir_`: atores à esquerda e à direita de quem joga), com os braços por trás."""
    for l, q, o in (("l", 1, esq), ("r", -1, dir_)):
        o.fk(); p = o.no_mundo(o.T[o.i["upperarm_r" if q > 0 else "upperarm_l"]]); a.mao(l, p + np.array([q * 0.015, sobe, -0.060]), (q * 0.35, -0.85, -0.45), k, (q * 0.50, -0.42, 0.76), (q * 0.05, -0.90, -0.42)); a.fechar_mao(l, 0.18 * k)
    return a


def erguendo(a, t, k, u):
    """Quem tomou posse ergue os dois braços: o termo na direita, a caneta na esquerda."""
    a.limpo(); a.gesto("Parado", t); a.gesto("Aceno", t, k, "braço_r"); a.gesto("Aceno2", t, k * 0.40 * u, "braço_r"); a.gesto("Vitoria", t, 0.95 * suave(t, 6.9, 7.5), "braço_l"); a.girar("spine_02", (0, 0, 1), 3 * math.sin(COMPASSO / 2 * t)); a.girar("neck_01", (1, 0, 0), -3)
    a.fk(); a.fechar_mao("r", 0.62); a.fechar_mao("l", 0.85); a.rosto(sorriso=1.0, boca_aberta=0.24 + 0.14 * u, sobrancelha_surpresa=0.35)


def dancando(a, t, x, z, ry):
    """Quem comandou a fase no meio da pista: o passo de dança e, no fim, os braços para o alto."""
    u = 0.5 + 0.5 * math.sin(COMPASSO * t); k = pulso(t, 6.1, 6.55, 9, 10); a.limpo(); a.gesto("Danca", (t - 4.875) * 1.0333 / (2 * BATIDA)); a.gesto("Vitoria", t, 0.92 * k, "braços"); a.gesto("Vitoria2", t, 0.92 * k * u * 0.8, "braços"); a.fk(); a.olhar(mix((0.8, 1.5, 3.6), (-0.5, 1.5, 3.6), 0.5 + 0.5 * math.sin(1.3 * t)), 0.7)
    a.rosto(sorriso=1.0, boca_aberta=0.22 + 0.26 * u * (0.5 + 0.5 * k), sobrancelha_surpresa=0.35); a.lugar(x, z, ry, 0.05 * k * abs(math.sin(COMPASSO / 2 * t))); a.aplicar(t)


def posando(a, t, p, esq, dir_):
    """A foto: quem joga, no meio, com as mãos nos ombros de quem está ao lado."""
    a.limpo(); a.gesto("Parado", t); a.girar("spine_02", (0, 0, 1), 2.2 * math.sin(2.2 * t)); a.girar("neck_01", (0, 0, 1), 3 * math.sin(2.2 * t)); a.fk(); abraco(a, esq, dir_, suave(t, 7.75, 8.35)); a.fk(); a.olhar(p, 0.95); a.rosto(sorriso=1.0, boca_aberta=0.18, sobrancelha_surpresa=0.3); a.aplicar(t, 0, 0)


def empunha(a, o, ponta, rumo, d=(0.34, 0.50), esc=1.0, giro=0.0, raio=0.022, fecha=0.72):
    """Caneta do tamanho de um remo: as duas mãos no corpo dela, uma em cima da outra. `d`: distância da ponta até a mão direita e até a esquerda; `raio`: da caneta."""
    e = np.asarray(rumo, float); e = e / np.linalg.norm(e); ao_longo(o, ponta, e, esc, giro)
    for l, q, k in (("r", -1, d[0]), ("l", 1, d[1])):
        dedos, palma_ = vira(a, (-0.30 * q, 0.05, 0.95)), vira(a, (-0.95 * q, 0.0, -0.30)); a.mao(l, np.asarray(ponta) + e * k * esc - 0.090 * dedos - (0.020 + raio) * palma_, vira(a, (q, -0.75, -0.35)), 1.0, dedos, palma_); a.fechar_mao(l, -fecha)      # negativo fecha; positivo estica
    return a


def curva(pts, n):
    """Curva suave pelos pontos (x, z), com n + 1 amostras à mesma distância umas das outras."""
    p = np.array(pts, float); p = np.concatenate([[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]]); L = []
    for i in range(1, len(p) - 2):
        u = np.linspace(0, 1, 40, endpoint=False)[:, None]; a, b, c, d = p[i - 1], p[i], p[i + 1], p[i + 2]; L.append(0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3))
    L = np.concatenate([*L, p[-2][None]]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]); w = np.linspace(0, s[-1], n + 1); return np.stack([np.interp(w, s, L[:, k]) for k in range(L.shape[1])], 1)


class Transborda(Assinatura):
    """A assinatura que não coube no papel: começa nele e segue pela mesa. `fora`: pontos (x, z) depois do papel; `y1`: altura da mesa; `parte`: fração do traço que fica no papel."""

    def __init__(s, sc, centro, larg, fora, y1, cor="#1b2f8a", n=420, parte=0.42, luz_=0.0, grosso=(0.0013, 0.0085), so_fora=False):
        super().__init__(sc, centro, larg, cor=cor, n=round(n * parte)); m = s.n; dentro = s.L; f = curva([dentro[-3, [0, 2]], dentro[-1, [0, 2]], *fora], n - m)[1:]; bpy.data.objects.remove(s.o); Papel.__init__(s, sc, "tinta", n, [cor], luz_, 2)
        s.L = np.concatenate([dentro, np.stack([f[:, 0], np.full(len(f), y1 + 0.0012), f[:, 1]], 1)]); s.L = s.L[: n + 1]; s.so = m if so_fora else 0; u = np.clip((np.arange(n) - m) / (0.35 * (n - m)), 0, 1); s.w = (grosso[0] + (grosso[1] - grosso[0]) * u)[:, None]

    def em(s, k):
        i = np.arange(s.n); d = s.L[1:] - s.L[:-1]; p = (s.L[1:] + s.L[:-1]) / 2; vivo = ((i < lim(k) * s.n) & (i >= s.so))[:, None]; u = d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); v = np.stack([-u[:, 2], u[:, 1] * 0, u[:, 0]], 1); s.por(p, d * 0.70 * vivo, v * s.w * vivo)


def em_cima(gente, nome, y):
    """Põe alguém da turma mais alto (num andaime, num palco)."""
    for a, *_ in gente:
        if a.nome == nome:
            a.lugar(a.pos[0], a.pos[2], a.ry, y); a.base = (a.pos.copy(), a.ry)
    return gente


# ───────────────────────── fase 2: Secretaria Municipal ─────────────────────────
QUEM2, MESA2 = (0.40, -1.49), np.array([0.38, 0.7850, -0.905])
POSSE2 = (("celia", -0.50, -1.66, 0.30, "palmas", 0.6), ("edu", 1.06, -1.74, -0.28, "palmas", 0.35), ("rita", 1.72, -1.60, -0.42, "palmas", 0.1), ("toninho", -1.26, -1.40, 0.50, "palmas", 0.8), ("nelson", 1.76, -2.46, -0.25, "palmas", 0.5),
          ("fig_servidora", -0.16, -2.36, 0.08, "palmas", 0.15), ("fig_servidor", 0.80, -2.46, -0.08, "palmas", 0.7), ("juninho", -1.16, -2.36, 0.22, "braços", 0.2))


def luz_da_prefeitura(sc):
    tirar("S"); apagar(0.60); luz(sc, "area", (-1.5, 2.45, 1.4), 98, "#fff1dc", (0.4, 1.2, -1.5), 1.4); luz(sc, "area", (3.0, 2.4, 0.9), 30, "#ffe3c4", (0.4, 1.2, -1.5), 1.2); luz(sc, "foco", (2.0, 2.66, -3.1), 140, "#ffe0b0", (0.4, 1.5, -1.5), 0.2, 64); luz(sc, "area", (0.4, 1.9, -1.2), 24, "#fff2dc", (0.4, 2.85, -1.2), 2.6)


def lente_livre(sc, q, papel, ate, maior=0.07):
    """Papel picado colado na lente vira um borrão que dura dois quadros. Some do plano inteiro o papel que, em algum quadro até `ate`, ocuparia mais que `maior` da largura da tela."""
    for k in range(round(ate * 24)):
        q(k / 24); bpy.context.view_layer.update(); P = papel.onde(k / 24); X = np.stack([P[:, 0], -P[:, 2], P[:, 1], np.ones(len(P))], 1) @ np.array(sc.camera.matrix_world.inverted()).T; z = np.maximum(-X[:, 2], 1e-3); h = z * math.tan(sc.camera.data.angle_x / 2); w = papel.t / h
        papel.t[(X[:, 2] < -0.02) & (w > maior) & (np.abs(X[:, 0]) < h * (1 + w)) & (np.abs(X[:, 1]) < h * 9 / 16 * (1 + 2 * w))] = 0


@plano("posse-2", *POSSE["a"])
def posse2a(_):
    """A caneta da Secretaria chega numa almofada. Ao lado dela, a verba."""
    sc, info = abrir("posse2"); luz_da_prefeitura(sc); leva = Segura(sc, "almofada", (0.0, 1.03, 0.37), 0.25); gente = turma(sc, [("lucia", 0.25, -1.50, 0.04, leva, 0.0), *POSSE2]); cam = camera(sc, 34, 2.0); cn, moeda = Objeto(sc, "caneta_b", 1.0, CARGOS), Objeto(sc, "moeda", 1.0, CARGOS); papel = Confete(sc, 150, (-2.0, 2.8, 0.0, 2.7, -3.0, 0.2), 5, FESTA, luz_=0.03); diz = [("lucia", gravada("filme-posse-2.n1", 0.5))]; maquiar(gente, "juninho", 0.80, 1.2)

    def q(t):
        k = suave(t, 1.05, 2.35); animar(gente, t, mix((0.5, 1.45, 0.6), (0.15, 1.55, 3.2), k), 0.03, vozes=diz); l = gente[0][0]; c = frente(l, *leva.c); ao_longo(cn, c + np.array([-0.205, 0.090, -0.030]), (1, 0.0, 0.04), giro=0.5); moeda.em(c + np.array([0.135, 0.069, 0.068]), 0, 0.10, -0.06); papel.em(t)
        p = mix((0.62, 1.50, -0.30), (0.06, 1.62, 1.62), k) + na_mao(t, 0.5); enquadrar(cam, p, mix((0.27, 1.10, -1.12), (0.32, 1.36, -1.6), k), mix(c + np.array([0, 0.08, 0.02]), olho(l), suave(t, 1.3, 2.0)), 30 + 9 * k)
    rostos_livres(q, papel, gente, 2.9, (0.06, 1.62, 1.62)); return sc, q


@plano("posse-2", *POSSE["b"], True, fixa=True)
def posse2b(av):
    """A caneta é maior do que a mão; a assinatura também tenta ser."""
    sc, info = abrir("posse2"); luz_da_prefeitura(sc); a = Ator(sc, av, *QUEM2, 0.0); gente = turma(sc, [("lucia", -0.66, -1.62, 0.42, "palmas", 0.0), ("celia_solta", 1.30, -1.66, -0.40, Segura(sc, "cadernao", (0.0, 1.04, 0.27), 0.125, "lados", (0.0, -0.10, 0.0)), 0.6), *[g for g in POSSE2 if g[0] in ("fig_servidor", "juninho", "nelson")]]); cam = camera(sc, 33, 2.0); cn = Objeto(sc, "caneta_b", 1.0, CARGOS); tinta = Assinatura(sc, MESA2 + np.array([0.0, 0.0, -0.105]), 0.165)
    luz(sc, "area", (1.5, 2.2, 0.6), 34, "#fff1dc", (0.4, 1.3, -1.3), 0.7); diz = [("lucia", gravada("filme-posse-2.n1", 0.5)), ("celia_solta", gravada("filme-posse-2.n2", 5.85))]; maquiar(gente, "juninho", 0.80, 1.2)

    def q(t):
        k = lim((t - 3.55) / 2.05); fim = suave(t, 5.62, 6.10); tinta.em(k); pt = tinta.ponto(k) + np.array([0, 0.004 * abs(math.sin(9 * t)) * (0 < k < 1), 0]); pt = mix(pt, MESA2 + np.array([-0.17, 0.12, -0.10]), fim)
        a.limpo(); a.gesto("Parado", t); inc = 1 - 0.62 * fim; a.girar("spine_01", (1, 0, 0), 15 * inc); a.girar("spine_03", (1, 0, 0), 13 * inc); a.fk(); assinando(a, pt, MESA2 + np.array([0.24, 0.022, -0.085])); a.olhar(mix(pt, (1.1, 1.60, 1.1), fim), 0.92, 40, 46)
        a.rosto(sorriso=0.25 + 0.65 * fim, sobrancelha_surpresa=0.30 * fim, boca_m=0.35 * (1 - fim)); a.aplicar(t); caneta_na_mao(cn, a, pt, 1.0); animar(gente, t, MESA2 if t < 5.65 else olho(a), 0.0, vozes=diz)
        enquadrar(cam, mix((1.34, 1.74, 0.86), (1.20, 1.68, 1.30), suave(t, 4.6, 6.2)) + na_mao(t, 0.3), mix((0.42, 1.20, -1.31), (0.46, 1.36, -1.31), suave(t, 4.6, 5.9)), mix(MESA2, olho(a), suave(t, 5.5, 6.1)), 35)
    q.quem = (a, cn, tinta.o); return sc, q


@plano("posse-2", *POSSE["c"], True, fixa=True)
def posse2c(av):
    """O termo numa mão, a caneta na outra, e a Célia com o volume dois."""
    sc, info = abrir("posse2"); tirar("termo_mesa"); luz_da_prefeitura(sc); a = Ator(sc, av, *QUEM2, 0.0); gente = turma(sc, [("celia_solta", -0.44, -1.42, 0.12, Segura(sc, "cadernao", (0.0, 1.04, 0.27), 0.125, "lados", (0.0, -0.10, 0.0), olha=(0.15, 1.50, 1.0)), 0.6), ("lucia", 1.16, -1.66, -0.28, "palmas", 0.0), ("edu", 1.86, -1.62, -0.42, "palmas", 0.35), ("rita", 0.62, -2.40, -0.05, "palmas", 0.1), ("toninho", -1.24, -1.42, 0.50, "palmas", 0.8), ("nelson", 1.74, -2.50, -0.25, "palmas", 0.5), ("juninho", -1.04, -2.40, 0.22, "braços", 0.2)]); cam = camera(sc, 35, 2.2); cn, termo = Objeto(sc, "caneta_b", 1.0, CARGOS), Objeto(sc, "termo_b", 1.12, CARGOS); papel = Confete(sc, 520, (-2.0, 2.8, 0.0, 3.2, -3.0, 0.7), 8, FESTA, luz_=0.04); diz = [("celia_solta", gravada("filme-posse-2.n2", 5.85))]; maquiar(gente, "juninho", 0.80, 1.2)

    def q(t):
        k = suave(t, 6.8, 7.35); u = 0.5 + 0.5 * math.sin(COMPASSO * (t - 7.3)); erguendo(a, t, k, u); a.olhar((0.75, 1.62, 2.6), 0.85); a.aplicar(t); a.fk(); termo.em(palma(a, "r") + np.array([0.0, 0.01, 0.018]), 0.10, -0.06, 0.10 * math.sin(COMPASSO * t)); e = np.array([0.42 + 0.10 * math.sin(COMPASSO * t), 0.90, 0.10]); ao_longo(cn, palma(a, "l") - 0.15 * e / np.linalg.norm(e), e)
        animar(gente, t, olho(a), 0.05, 0.6, diz); papel.em(t); enquadrar(cam, mix((-0.25, 1.50, 1.50), (0.06, 1.56, 2.24), suave(t, 6.6, 9.8)) + na_mao(t, 0.8), mix((0.10, 1.44, -1.45), (0.36, 1.50, -1.45), suave(t, 6.6, 9.2)), (0.0, 1.45, -1.40), 38)
    q.quem = (a, termo, cn); return sc, q


DANCA2 = (("edu", -1.02, -0.32, 0.30, "dança", 0.4, 0), ("lucia", 1.20, -0.42, -0.28, "palmas", 0.1, 2), ("celia", 1.98, -0.80, -0.45, "palmas", 0.3), ("rita", -1.62, -1.02, 0.40, "dança", 1.3, 1), ("fig_enfermeira", 0.42, -1.32, -0.05, "dança", 0.9),
          ("fig_senhor", -0.58, -1.46, 0.10, "braços", 0.6, 1), ("nelson", 0.98, -1.72, -0.15, "braços", 2.1), ("fig_senhora", -1.42, -1.86, 0.25, "palmas", 0.8), ("juninho", 2.62, -1.42, -0.50, "braços", 0.5, 0))
TARDE = [(-1, "#6a5a4a"), (0, "#ffdcae"), (0.16, "#f4c39a"), (0.42, "#9dbde0"), (1, "#5a8fd0")]


def luz_do_quintal(sc):
    ceu(sc, TARDE, 0.72); apagar(0.42, 0.72); luz(sc, "sol", (6.5, 4.2, 5.5), 2.3, "#ffd09a", (0, 0.8, -1.0), 0.03); luz(sc, "area", (-3.0, 2.5, 3.4), 62, "#e4ecff", (-0.4, 1.1, 0), 1.6); luz(sc, "foco", (-1.6, 2.5, -3.0), 170, "#ffc880", (0.4, 1.4, 0), 0.25, 60)
    for x in (-3.6, 0.0, 3.6):                                                  # a varanda acesa, para a parede menta não ficar no escuro
        luz(sc, "area", (x, 2.35, -2.3), 26, "#ffe3b8", (x, 1.2, -3.6), (2.6, 0.4))


@plano("festa-2", *FESTA_["a"])
def festa2a(_):
    """No varal da UBS há um jaleco que come bolo."""
    sc, info = abrir("festa2"); luz_do_quintal(sc); X, Z = -3.12, -1.30; n = Ator(sc, "toninho", X, Z, 0.30); ch = Chapeu(sc, n, 1, -0.2); prato = Objeto(sc, "fatia_b", 1.1, CARGOS); gente = turma(sc, [g for g in DANCA2 if g[0] not in ("rita", "juninho", "nelson")]); cam = camera(sc, 34, 1.8); papel = Confete(sc, 200, (-4.2, 2.0, 0.0, 3.4, -2.6, 2.0), 6, FESTA, luz_=0.04); voz = gravada("filme-festa-2.n2", 4.12); luz(sc, "area", (-1.5, 1.8, 1.0), 24, "#ffe6c4", (-2.9, 1.4, -1.0), 0.6)

    def q(t):
        animar(gente, t, None, 0.06); pego = suave(t, 3.84, 4.16); masca = (1 - pego) * (0.5 + 0.5 * math.sin(2 * PI * 2.3 * t)); k = suave(t, 1.60, 2.85); p = mix((-1.02, 1.42, 1.92), (-2.02, 1.46, 1.55), k) + na_mao(t, 0.4)
        n.limpo(); n.gesto("Marmita", t); n.lugar(X + 0.20 * pego, Z, 0.30); n.girar("spine_01", (0, 0, 1), -17 * pego); n.girar("spine_03", (0, 0, 1), -9 * pego); n.girar("neck_01", (0, 0, 1), 12 * pego); n.fk(); n.olhar(p, 0.92); n.rosto(boca_m=0.55 * (1 - masca) * (1 - pego), boca_aberta=0.20 * masca, sorriso=0.35 + 0.40 * suave(t, 4.28, 4.55) * (1 - 0.6 * (voz.falando(t) if voz else 0)), olhos_abertos=0.75 * pego, sobrancelha_surpresa=0.85 * pego)
        if voz:
            n.fala(voz, t)
        n.aplicar(t, 0.0, 1 - pego); ch.em(); n.fk(); prato.em((palma(n, "l") + palma(n, "r")) / 2 + np.array([0, 0.012 + 0.02 * masca * (t > 2.0), 0.01]), 0.30 + 2.35, 0.0); papel.em(t)
        enquadrar(cam, p, mix((-1.70, 1.02, 0.60), (-2.86, 1.42, -0.95), k), mix((-1.72, 1.05, 0.70), (-2.9, 1.4, -0.8), suave(t, 1.95, 2.75)), 34)
    return sc, q


@plano("festa-2", *FESTA_["b"], True, fixa=True)
def festa2b(av):
    """O quintal inteiro na dança."""
    sc, info = abrir("festa2"); luz_do_quintal(sc); a = Ator(sc, av, 0.05, 0.34, -0.05); gente = turma(sc, DANCA2); cam = camera(sc, 36, 2.2); papel = Confete(sc, 520, (-3.0, 3.0, 0.0, 3.6, -2.6, 2.2), 7, FESTA, luz_=0.05); diz = [("edu", gravada("filme-festa-2.n3", 7.7 - ANTES))]

    def q(t):
        t = t - ANTES; dancando(a, t, 0.05, 0.34, -0.05)
        animar(gente, t, None, 0.07, vozes=diz); papel.em(t); enquadrar(cam, mix((1.45, 1.30, 3.50), (0.55, 1.48, 3.62), suave(t, 4.2, 8.2)) + na_mao(t, 1.0), (0.02, 1.16 + 0.16 * suave(t, 5.6, 6.5), 0.0), (0, 1.4, 0.35), 37)
    q.quem = (a,); return sc, q


FOTO2 = (("edu", -0.72, 0.34, 0.12, "palmas", 0.4, 0), ("lucia", 0.70, 0.36, -0.12, "palmas", 0.1, 2), ("celia", 1.42, 0.10, -0.22, "palmas", 0.3), ("toninho", -1.50, 0.06, 0.22, "PISCA", 0.7, 1), ("rita", -1.16, -0.72, 0.12, "palmas", 1.3, 1), ("fig_enfermeira", -0.38, -0.74, 0.05, "braços", 0.6),
         ("nelson", 0.42, -0.76, -0.05, "braços", 0.2), ("juninho", 1.18, -0.78, -0.12, "braços", 1.0, 0), ("fig_senhora", 1.98, -0.70, -0.2, "palmas", 0.8), ("fig_senhor", -1.98, -0.74, 0.2, "braços", 0.5, 1))


@plano("festa-2", *FESTA_["c"], True, fixa=True, foto=FESTA_["foto"])
def festa2c(av):
    """Quem piscar volta pra fila. Alguém pisca."""
    sc, info = abrir("festa2"); luz_do_quintal(sc); a = Ator(sc, av, 0.0, 0.62, 0.0); gente = turma(sc, [(*g[:4], Pisca("palmas", FESTA_["foto"] - ANTES) if g[4] == "PISCA" else g[4], *g[5:]) for g in FOTO2]); cam = camera(sc, 34, 3.2); papel = Confete(sc, 400, (-3.0, 3.0, 0.0, 3.6, -2.6, 1.6), 9, FESTA, luz_=0.05); diz = [("edu", gravada("filme-festa-2.n3", 7.7 - ANTES))]; quem = {g[0].nome: g[0] for g in gente}

    def q(t):
        t = t - ANTES; p = np.array([0.0, 1.50, 4.45]); animar(gente, t, p, 0.05, 0.95, diz); posando(a, t, p, quem["lucia"], quem["edu"])
        papel.em(t); enquadrar(cam, p + na_mao(t, 0.5), (0.0, 1.18, 0.0), (0, 1.4, 0.5), 33)
    q.quem = (a,); rostos_livres(q, papel, gente, FESTA_["foto"] - 1 / 24, (0.0, 1.50, 4.45), (-0.06, 1.77, 0.83), ANTES); return sc, q


# ───────────────────────── fase 3: Consórcio Regional ─────────────────────────
MESA3 = np.array([0.38, 0.7872, -0.905])
POSSE3 = (("osvaldo", 1.10, -1.66, -0.30, "palmas", 0.35), ("lucia", -1.30, -1.42, 0.46, "palmas", 0.8), ("fig_senhor", 1.86, -1.46, -0.46, "palmas", 0.1), ("celia", -0.06, -2.40, 0.08, "palmas", 0.6), ("toninho", 0.80, -2.46, -0.08, "palmas", 0.5), ("heitor", -0.94, -2.40, 0.20, "palmas", 0.2), ("fig_servidora", 1.84, -2.42, -0.28, "palmas", 0.7))


def luz_do_consorcio(sc):
    tirar("S"); apagar(0.60); luz(sc, "area", (-1.5, 2.45, 1.4), 98, "#fff3e2", (0.4, 1.2, -1.5), 1.4); luz(sc, "area", (3.0, 2.4, 0.9), 34, "#f3e6ff", (0.4, 1.2, -1.5), 1.2); luz(sc, "foco", (2.0, 2.66, -3.1), 140, "#ffe0b0", (0.4, 1.5, -1.5), 0.2, 64); luz(sc, "area", (0.4, 1.9, -1.2), 24, "#fff2dc", (0.4, 2.85, -1.2), 2.6)


def roda_a_mesa(o, graus):
    """A ambulância de brinquedo anda em volta das bandeirinhas (90° é a frente da mesa)."""
    a = math.radians(graus); o.em((0.40 + 0.665 * math.cos(a), 0.784, -0.25 + 0.665 * math.sin(a)), PI / 2 - a)


@plano("posse-3", *POSSE["a"])
def posse3a(_):
    """Uma ambulância passa pelas bandeirinhas de três cidades, cada uma querendo que ela pare ali."""
    sc, info = abrir("posse3"); luz_do_consorcio(sc); gente = turma(sc, [("sonia", 0.40, -1.52, 0.0, "palmas", 0.0), *POSSE3]); cam = camera(sc, 34, 2.0); amb = Objeto(sc, "ambulancia", 1.0, CARGOS); papel = Confete(sc, 150, (-2.0, 2.8, 0.0, 2.7, -3.0, -0.6), 5, FESTA, luz_=0.03); diz = [("sonia", gravada("filme-posse-3.n1", 0.5))]
    luz(sc, "area", (0.9, 1.9, 1.5), 16, "#fff1dc", (0.4, 0.8, 0.2), 0.6)

    def q(t):
        k = suave(t, 1.10, 2.40); onde = 142 - 34 * suave(t, -0.3, 0.45) - 26 * suave(t, 0.60, 1.10) - 30 * suave(t, 1.25, 1.85) + 0.5 * math.sin(38 * t) * (t < 1.85); roda_a_mesa(amb, onde); animar(gente, t, mix((0.4, 0.85, 0.35), (0.10, 1.55, 3.2), k), 0.03, vozes=diz); papel.em(t)
        a = math.radians(onde); v = np.array([0.40 + 0.665 * math.cos(a), 0.87, -0.25 + 0.665 * math.sin(a)]); p = mix((0.62, 1.06, 1.22), (0.10, 1.62, 1.98), k) + na_mao(t, 0.5); enquadrar(cam, p, mix(mix(v, (0.36, 0.93, 0.15), 0.6), (0.34, 1.33, -1.5), k), mix(v, olho(gente[0][0]), suave(t, 1.4, 2.1)), 34 + 6 * k)
    rostos_livres(q, papel, gente, 2.9, (0.10, 1.62, 1.98)); return sc, q


@plano("posse-3", *POSSE["b"], True, fixa=True)
def posse3b(av):
    """Assinatura com caneta de três cintas: uma para cada cidade."""
    sc, info = abrir("posse3"); luz_do_consorcio(sc); a = Ator(sc, av, 0.40, -1.49, 0.0); gente = turma(sc, [("sonia", -0.52, -1.72, 0.36, "palmas", 0.0), *[g for g in POSSE3 if g[0] in ("osvaldo", "fig_senhor", "toninho", "fig_servidora", "celia")]]); cam = camera(sc, 33, 2.0); cn, amb = Objeto(sc, "caneta_c", 1.0, CARGOS), Objeto(sc, "ambulancia", 1.0, CARGOS); tinta = Assinatura(sc, MESA3 + np.array([0.0, 0.0, -0.105]), 0.170); roda_a_mesa(amb, 52)
    luz(sc, "area", (-0.7, 2.2, 0.7), 34, "#fff1dc", (0.4, 1.3, -1.3), 0.7); diz = [("sonia", gravada("filme-posse-3.n1", 0.5)), ("osvaldo", gravada("filme-posse-3.n2", 5.85))]

    def q(t):
        k = lim((t - 3.55) / 2.05); fim = suave(t, 5.62, 6.10); tinta.em(k); pt = tinta.ponto(k) + np.array([0, 0.004 * abs(math.sin(9 * t)) * (0 < k < 1), 0]); pt = mix(pt, MESA3 + np.array([-0.17, 0.12, -0.10]), fim)
        a.limpo(); a.gesto("Parado", t); inc = 1 - 0.62 * fim; a.girar("spine_01", (1, 0, 0), 15 * inc); a.girar("spine_03", (1, 0, 0), 13 * inc); a.fk(); assinando(a, pt, MESA3 + np.array([0.24, 0.022, -0.085])); a.olhar(mix(pt, (0.9, 1.62, 1.2), fim), 0.92, 40, 46)
        a.rosto(sorriso=0.25 + 0.65 * fim, sobrancelha_surpresa=0.30 * fim, boca_m=0.35 * (1 - fim)); a.aplicar(t); caneta_na_mao(cn, a, pt, 1.0); animar(gente, t, MESA3 if t < 5.65 else olho(a), 0.0, vozes=diz)
        enquadrar(cam, mix((-0.60, 1.76, 0.98), (-0.40, 1.68, 1.44), suave(t, 4.6, 6.2)) + na_mao(t, 0.3), mix((0.42, 1.18, -1.31), (0.46, 1.34, -1.31), suave(t, 4.6, 5.9)), mix(MESA3, olho(a), suave(t, 5.5, 6.1)), 35)
    q.quem = (a, cn, tinta.o); return sc, q


@plano("posse-3", *POSSE["c"], True, fixa=True)
def posse3c(av):
    """Termo no alto, caneta no alto, e a ambulância já indo embora."""
    sc, info = abrir("posse3"); tirar("termo_mesa"); luz_do_consorcio(sc); a = Ator(sc, av, 0.40, -1.49, 0.0); gente = turma(sc, [("sonia", -0.54, -1.60, 0.30, "palmas", 0.0), ("osvaldo", 1.24, -1.52, -0.22, "palmas", 0.35), ("lucia", -1.36, -1.46, 0.46, "palmas", 0.8), ("fig_senhor", 1.98, -1.50, -0.46, "palmas", 0.1), ("celia", 0.86, -2.42, -0.05, "palmas", 0.6), ("toninho", 1.88, -2.42, -0.20, "braços", 0.5), ("heitor", -1.32, -2.42, 0.26, "braços", 0.2)]); cam = camera(sc, 35, 2.2); cn, termo, amb = Objeto(sc, "caneta_c", 1.0, CARGOS), Objeto(sc, "termo_c", 1.12, CARGOS), Objeto(sc, "ambulancia", 1.0, CARGOS)
    papel = Confete(sc, 520, (-2.0, 2.8, 0.0, 3.2, -3.0, 0.7), 8, FESTA, luz_=0.04); diz = [("osvaldo", gravada("filme-posse-3.n2", 5.85))]

    def q(t):
        k = suave(t, 6.8, 7.35); u = 0.5 + 0.5 * math.sin(COMPASSO * (t - 7.3)); erguendo(a, t, k, u); a.olhar((0.75, 1.62, 2.6), 0.85); a.aplicar(t); a.fk(); termo.em(palma(a, "r") + np.array([0.0, 0.01, 0.018]), 0.10, -0.06, 0.10 * math.sin(COMPASSO * t)); e = np.array([0.42 + 0.10 * math.sin(COMPASSO * t), 0.90, 0.10]); ao_longo(cn, palma(a, "l") - 0.18 * e / np.linalg.norm(e), e)
        roda_a_mesa(amb, 52 + 62 * suave(t, 8.0, 10.0)); animar(gente, t, olho(a), 0.05, 0.6, diz); papel.em(t); enquadrar(cam, mix((0.95, 1.50, 1.55), (0.62, 1.58, 2.30), suave(t, 6.6, 9.8)) + na_mao(t, 0.8), mix((0.56, 1.44, -1.45), (0.36, 1.46, -1.45), suave(t, 6.6, 9.2)), (0.4, 1.45, -1.40), 38)
    q.quem = (a, termo, cn); return sc, q


DANCA3 = (("heitor", -1.02, -0.30, 0.30, "palmas", 0.4, 0), ("sonia", 1.06, -0.44, -0.28, "palmas", 0.1, 2), ("celia", -2.05, -0.55, 0.45, "palmas", 0.3), ("osvaldo", -0.50, -1.06, 0.05, "dança", 0.9), ("lucia", 0.76, -1.06, -0.10, "palmas", 0.6, 1), ("fig_senhor", -1.72, -1.12, 0.25, "braços", 0.5, 1), ("fig_operario", 1.86, -1.14, -0.35, "braços", 0.2))
PILHA = (2.62, -0.92)


def luz_da_garagem(sc):
    tirar("S"); ceu(sc, [(-1, "#20242e"), (0, "#e8a06a"), (0.2, "#7a6a9a"), (1, "#26305a")], 0.50); apagar(0.34, 0.5); luz(sc, "foco", (-2.8, 2.7, 3.4), 520, "#ffdcae", (0, 1.1, 0), 0.35, 54); luz(sc, "area", (3.0, 2.5, 3.2), 74, "#ffd2a2", (0.6, 1.1, 0), 1.3); luz(sc, "foco", (3.6, 2.7, -1.4), 170, "#c9a8ff", (0, 1.3, 0), 0.25, 60); luz(sc, "foco", (-3.4, 2.7, -1.2), 190, "#ffb870", (0, 1.3, 0), 0.25, 60)
    for x in (-1.6, 1.0):                                                      # lava a lateral da ambulância
        luz(sc, "area", (x, 2.68, -0.9), 26, "#fff0d8", (x, 0.9, -2.2), (1.6, 0.4))


@plano("festa-3", *FESTA_["a"])
def festa3a(_):
    """Uma pilha de pneus com chapéu de festa. Debaixo do chapéu, dez por cento."""
    sc, info = abrir("festa3"); luz_da_garagem(sc); n = Ator(sc, "toninho", *PILHA, -0.10); ch = Chapeu(sc, n, 1, -0.2); prato = Objeto(sc, "fatia_c", 1.1, CARGOS); gente = turma(sc, [g for g in DANCA3 if g[0] not in ("fig_operario",)]); cam = camera(sc, 34, 1.8); papel = Confete(sc, 200, (-2.0, 3.6, 0.0, 3.0, -1.2, 2.0), 6, FESTA, luz_=0.04); voz = gravada("filme-festa-3.n2", 4.12); luz(sc, "area", (1.5, 1.9, 1.2), 24, "#ffe6c4", (2.6, 1.2, -0.9), 0.6)

    def q(t):
        animar(gente, t, None, 0.06); pego = suave(t, 3.84, 4.06); pula = pego + 0.10 * math.exp(-5.5 * max(0.0, t - 4.02)) * math.sin(17 * max(0.0, t - 4.02)); masca = (1 - pego) * (0.5 + 0.5 * math.sin(2 * PI * 2.3 * t)); k = suave(t, 1.45, 2.85); p = mix((1.02, 1.42, 1.96), (2.42, 1.52, 1.74), k) + na_mao(t, 0.4)
        n.limpo(); n.gesto("Marmita", t); n.lugar(*PILHA, -0.10, -0.93 * (1 - pula) + 0.022 * masca); n.girar("spine_02", (0, 0, 1), 5 * math.sin(2 * PI * 1.15 * t) * (1 - pego)); n.fk(); n.olhar(p, 0.92); n.rosto(sorriso=0.35 + 0.40 * suave(t, 4.28, 4.55) * (1 - 0.6 * (voz.falando(t) if voz else 0)), olhos_abertos=0.75 * pego, sobrancelha_surpresa=0.85 * pego)
        if voz:
            n.fala(voz, t)
        n.aplicar(t, 0.0, 1 - pego); ch.em(); n.fk(); prato.em((palma(n, "l") + palma(n, "r")) / 2 + np.array([0, 0.012, 0.01]), -0.10 + 2.35, 0.0); papel.em(t)
        enquadrar(cam, p, mix((1.80, 1.02, 0.62), (2.50, 1.00 + 0.32 * suave(t, 3.86, 4.35), -0.88), k), mix((1.84, 1.05, 0.72), (2.62, 1.1, -0.92), suave(t, 1.85, 2.70)), 34)
    return sc, q


@plano("festa-3", *FESTA_["b"], True, fixa=True)
def festa3b(av):
    """Três cidades na mesma dança, com um dançarino que não saiu da pilha."""
    sc, info = abrir("festa3"); luz_da_garagem(sc); a = Ator(sc, av, 0.0, 0.32, 0.05); gente = turma(sc, [*DANCA3, ("toninho", *PILHA, -0.36, "braços", 0.7, 1)]); cam = camera(sc, 36, 2.2); papel = Confete(sc, 520, (-3.0, 3.0, 0.0, 3.0, -1.2, 2.2), 7, FESTA, luz_=0.05); diz = [("heitor", gravada("filme-festa-3.n3", 7.7 - ANTES))]

    def q(t):
        t = t - ANTES; dancando(a, t, 0.0, 0.32, 0.05); animar(gente, t, None, 0.07, vozes=diz); papel.em(t); enquadrar(cam, mix((-1.30, 1.34, 3.52), (-0.42, 1.50, 3.62), suave(t, 4.2, 8.2)) + na_mao(t, 1.0), (0.02, 1.16 + 0.14 * suave(t, 5.6, 6.5), 0.0), (0, 1.4, 0.35), 37)
    q.quem = (a,); return sc, q


FOTO3 = (("heitor", -0.72, 0.34, 0.12, "palmas", 0.4, 0), ("sonia", 0.72, 0.36, -0.12, "palmas", 0.1, 2), ("toninho", -1.50, 0.10, 0.22, "PNEU", 0.7, 1), ("celia", 1.46, 0.02, -0.22, "palmas", 0.3), ("osvaldo", 0.42, -0.76, -0.05, "palmas", 0.6), ("lucia", -0.40, -0.76, 0.05, "palmas", 0.2, 1), ("fig_senhor", -1.18, -0.78, 0.12, "palmas", 0.5, 0), ("fig_operario", 1.22, -0.76, -0.12, "palmas", 1.0), ("fig_servidora", 2.08, -0.66, -0.20, "braços", 0.8))


@plano("festa-3", *FESTA_["c"], True, fixa=True, foto=FESTA_["foto"])
def festa3c(av):
    """Foto rápida, que tem plantão. O pneu veio junto."""
    sc, info = abrir("festa3"); tirar("pilha"); luz_da_garagem(sc); a = Ator(sc, av, 0.0, 0.62, 0.0); gente = turma(sc, [(*g[:4], Veste(sc, "braços", "boia", (0, -0.02, 0)) if g[4] == "PNEU" else g[4], *g[5:]) for g in FOTO3]); cam = camera(sc, 34, 3.2); papel = Confete(sc, 400, (-3.0, 3.0, 0.0, 3.0, -1.2, 1.6), 9, FESTA, luz_=0.05); diz = [("heitor", gravada("filme-festa-3.n3", 7.7 - ANTES))]; quem = {g[0].nome: g[0] for g in gente}

    def q(t):
        t = t - ANTES; p = np.array([0.0, 1.50, 4.45]); animar(gente, t, p, 0.05, 0.95, diz); posando(a, t, p, quem["sonia"], quem["heitor"]); papel.em(t); enquadrar(cam, p + na_mao(t, 0.5), (0.0, 1.18, 0.0), (0, 1.4, 0.5), 33)
    q.quem = (a,); rostos_livres(q, papel, gente, FESTA_["foto"] - 1 / 24, (0.0, 1.50, 4.45), (-0.06, 1.77, 0.83), ANTES); return sc, q


# ───────────────────────── fase 4: Secretaria Estadual ─────────────────────────
MESA4 = np.array([0.38, 0.7862, -1.065]); TINTA4 = "#14b88c"
FORA4 = [(0.2, -1.18), (0.08, -1.06), (0.02, -0.88), (-0.08, -0.86), (-0.1, -1.04), (-0.18, -1.21), (-0.29, -1.13), (-0.31, -0.92), (-0.41, -0.84), (-0.49, -1.0), (-0.53, -1.18), (-0.66, -1.14), (-0.72, -0.96), (-0.66, -0.84), (-0.56, -0.9), (-0.58, -1.04), (-0.7, -1.06)]
POSSE4 = (("iara", -1.15, -1.66, 0.42, "palmas", 0.4), ("leandro", 1.35, -1.82, -0.32, "palmas", 0.1), ("celia", -0.22, -2.52, 0.06, "palmas", 0.6), ("toninho", 0.92, -2.56, -0.08, "palmas", 0.5), ("fig_servidora", -0.84, -2.50, 0.20, "palmas", 0.7), ("fig_servidor", 2.08, -2.52, -0.30, "palmas", 0.2))


def luz_do_estado(sc):
    tirar("S"); apagar(0.60); luz(sc, "area", (-1.5, 2.45, 1.4), 98, "#fff1dc", (0.4, 1.2, -1.5), 1.4); luz(sc, "area", (3.0, 2.4, 0.9), 34, "#dff3ea", (0.4, 1.2, -1.5), 1.2); luz(sc, "foco", (2.0, 2.66, -3.1), 140, "#ffe0b0", (0.4, 1.5, -1.5), 0.2, 64); luz(sc, "area", (0.4, 1.9, -1.2), 24, "#fff2dc", (0.4, 2.85, -1.2), 2.6)


def caneta_na_base(sc, nome, p):
    o = Objeto(sc, nome, 1.0, CARGOS); ao_longo(o, p, (0.05, 1.0, 0.04), giro=0.6); return o


@plano("posse-4", *POSSE["a"])
def posse4a(_):
    """A caneta do Estado tem base de pedra, como estátua. A câmera sobe por ela até o governador."""
    sc, info = abrir("posse4"); luz_do_estado(sc); gente = turma(sc, [("teodoro", 0.40, -1.72, 0.0, "palmas", 0.0), *POSSE4]); cam = camera(sc, 34, 2.0); caneta_na_base(sc, "caneta_d", (1.14, 0.838, -0.80)); papel = Confete(sc, 150, (-2.0, 2.8, 0.0, 2.7, -3.0, -0.2), 5, FESTA, luz_=0.03); diz = [("teodoro", gravada("filme-posse-4.n1", 0.5))]
    luz(sc, "area", (1.9, 1.7, 0.6), 18, "#fff1dc", (1.14, 1.1, -0.8), 0.5)

    def q(t):
        k = suave(t, 1.30, 2.45); s = suave(t, 0.25, 1.65); animar(gente, t, mix((1.14, 1.35, -0.8), (0.10, 1.60, 3.2), k), 0.03, vozes=diz); papel.em(t)
        p = mix(mix((1.20, 0.93, -0.22), (1.30, 1.02, 0.02), s), (0.10, 1.62, 1.98), k) + na_mao(t, 0.5); enquadrar(cam, p, mix(mix((1.14, 0.885, -0.80), (1.14, 1.44, -0.86), s), (0.34, 1.33, -1.6), k), mix((1.14, 1.0, -0.76), olho(gente[0][0]), suave(t, 1.5, 2.2)), 30 + 11.6 * k)
    rostos_livres(q, papel, gente, 2.9, (0.10, 1.62, 1.98)); return sc, q


def recibos(sc, olha=None):
    return Segura(sc, "bandeja", (0.0, 1.02, 0.34), 0.20, olha=olha)


@plano("posse-4", *POSSE["b"], True, fixa=True)
def posse4b(av):
    """Cuidado pra não assinar a mesa. Tarde demais."""
    sc, info = abrir("posse4"); luz_do_estado(sc); a = Ator(sc, av, 0.40, -1.66, 0.0); gente = turma(sc, [("teodoro", 1.34, -1.79, -0.36, "palmas", 0.0), ("iara_solta", -1.34, -1.63, 0.46, recibos(sc), 0.4), ("leandro", 0.92, -2.56, -0.12, "palmas", 0.1), ("celia", -0.72, -2.54, 0.14, "palmas", 0.6), ("toninho", 1.96, -2.54, -0.30, "palmas", 0.5), ("fig_servidora", 0.10, -2.58, 0.0, "palmas", 0.7)]); cam = camera(sc, 34, 2.0); cn = Objeto(sc, "caneta_d", 1.0, CARGOS)
    tinta = Transborda(sc, MESA4 + np.array([0.0, 0.0, -0.105]), 0.165, FORA4, 0.7815, TINTA4, luz_=0.06); luz(sc, "area", (0.0, 2.4, 0.6), 30, "#fff1dc", (0.2, 1.2, -1.3), 0.8); diz = [("teodoro", gravada("filme-posse-4.n1", 0.5)), ("iara_solta", gravada("filme-posse-4.n2", 5.85))]

    def q(t):
        k = 0.42 * lim((t - 3.42) / 0.58) + 0.58 * lim((t - 4.0) / 1.70); fim = suave(t, 5.72, 6.16); tinta.em(k); pt = tinta.ponto(k); foge = suave(t, 3.95, 4.50); x = 0.40 + 0.72 * min(0.0, float(pt[0]) - 0.30); ponta = mix(pt + np.array([0, 0.004 * abs(math.sin(9 * t)) * (0 < k < 1), 0]), pt + np.array([0.10, 0.16, -0.16]), fim)
        a.limpo(); a.gesto("Parado", t); a.lugar(x, -1.66, 0.0, 0.018 * abs(math.sin(9 * t)) * foge * (1 - fim)); inc = 1 - 0.75 * fim; a.girar("spine_01", (1, 0, 0), 13 * inc); a.girar("spine_03", (1, 0, 0), 11 * inc); a.girar("spine_02", (0, 0, 1), -9 * foge * (1 - fim)); a.fk(); empunha(a, cn, ponta, (0.16 * foge * (1 - fim) - 0.10, 0.88, -0.40)); a.fk()
        a.olhar(mix(pt, (-0.10, 1.75, 1.6), fim), 0.92, 40, 46); a.rosto(sorriso=0.25 + 0.60 * fim - 0.25 * foge * (1 - fim), sobrancelha_surpresa=0.95 * foge * (1 - 0.55 * fim), olhos_abertos=0.7 * foge * (1 - fim), boca_m=0.35 * (1 - foge), boca_aberta=0.42 * foge * (1 - fim)); a.aplicar(t)
        animar(gente, t, pt if t < 5.75 else olho(a), 0.0, vozes=diz); s = suave(t, 4.0, 5.5); enquadrar(cam, mix((0.64, 1.86, 0.42), (-0.02, 1.98, 1.26), s) + na_mao(t, 0.3), mix((0.38, 1.14, -1.32), (0.0, 1.20, -1.46), s), mix(MESA4, mix(pt, olho(a), suave(t, 5.5, 6.0)), s), 36 + 5 * s)
    q.quem = (a, cn, tinta.o); return sc, q


@plano("posse-4", *POSSE["c"], True, fixa=True)
def posse4c(av):
    """O termo no alto, a caneta no alto. A mesa ficou assinada."""
    sc, info = abrir("posse4"); tirar("termo_mesa"); luz_do_estado(sc); a = Ator(sc, av, 0.10, -1.66, 0.0); gente = turma(sc, [("teodoro", 1.10, -1.77, -0.24, "palmas", 0.0), ("iara_solta", -1.10, -1.63, 0.40, recibos(sc), 0.4), ("leandro", 1.92, -1.83, -0.42, "palmas", 0.1), ("celia", -0.52, -2.54, 0.14, "palmas", 0.6), ("toninho", 1.62, -2.58, -0.22, "braços", 0.5), ("fig_servidora", 0.62, -2.58, 0.0, "palmas", 0.7), ("fig_servidor", -1.62, -2.48, 0.30, "braços", 0.2)]); cam = camera(sc, 35, 2.2); cn, termo = Objeto(sc, "caneta_d", 1.0, CARGOS), Objeto(sc, "termo_d", 1.12, CARGOS)
    papel = Confete(sc, 480, (-2.0, 2.8, 0.0, 3.2, -3.0, 0.7), 8, FESTA, luz_=0.04); diz = [("iara_solta", gravada("filme-posse-4.n2", 5.85))]; tinta = Transborda(sc, MESA4 + np.array([0.0, 0.0, -0.105]), 0.165, FORA4, 0.7815, TINTA4, luz_=0.06, so_fora=True); tinta.em(1.0)

    def q(t):
        k = suave(t, 6.8, 7.35); u = 0.5 + 0.5 * math.sin(COMPASSO * (t - 7.3)); erguendo(a, t, k, u); a.olhar((0.55, 1.66, 2.6), 0.85); a.aplicar(t); a.fk(); termo.em(palma(a, "r") + np.array([0.0, 0.01, 0.018]), 0.10, -0.06, 0.10 * math.sin(COMPASSO * t)); e = np.array([0.46 + 0.10 * math.sin(COMPASSO * t), 0.88, 0.10]); ao_longo(cn, palma(a, "l") - 0.24 * e / np.linalg.norm(e), e)
        animar(gente, t, olho(a), 0.05, 0.6, diz); papel.em(t); enquadrar(cam, mix((-0.60, 1.86, 1.56), (-0.16, 1.92, 2.36), suave(t, 6.6, 9.8)) + na_mao(t, 0.8), mix((0.08, 1.46, -1.61), (0.18, 1.44, -1.61), suave(t, 6.6, 9.2)), (0.1, 1.45, -1.57), 40)
    q.quem = (a, termo, cn); return sc, q


DANCA4 = (("leandro", -1.02, -0.30, 0.30, "palmas", 0.4, 0), ("iara", 1.06, -0.40, -0.28, "palmas", 0.1, 2), ("teodoro", -0.50, -1.12, 0.05, "dança", 0.9), ("fig_operario", 0.78, -1.18, -0.10, "palmas", 0.6))
ANDAIME = (2.30, -1.08, 1.137); HORA_AZUL = [(-1, "#171821"), (0, "#f0a062"), (0.07, "#d9776a"), (0.20, "#7a5a94"), (0.42, "#33488c"), (1, "#121d52")]


def luz_do_canteiro(sc):
    tirar("S"); ceu(sc, HORA_AZUL, 0.75); apagar(0.45, 0.75); luz(sc, "foco", (-4.2, 2.6, 3.0), 640, "#ffdba8", (0, 1.1, 0), 0.35, 56); luz(sc, "area", (3.4, 2.9, 3.4), 90, "#ffd6a6", (0.4, 1.1, 0), 1.3); luz(sc, "foco", (3.4, 4.2, -3.2), 420, "#7f9dff", (0, 1.4, 0), 0.25, 60); luz(sc, "foco", (-3.6, 4.0, -3.4), 420, "#ffb06a", (0, 1.4, 0), 0.25, 60); luz(sc, "area", (0, 3.9, -2.2), 40, "#fff0d0", (0, 3.0, -3.3), (3.4, 0.4))
    luz(sc, "area", (-0.6, 2.9, 5.4), 230, "#ffe9cf", (0.1, 1.3, 0.0), 1.8)                                    # o refletor da frente: sem ele, a hora azul apaga os rostos


class Almoca:
    """O Toninho com a colher de pedreiro nas duas mãos: a fatia vai junto."""

    def __init__(s, sc, jeito="Marmita"):
        s.o = Objeto(sc, "colher", 1.0, CARGOS); s.jeito = jeito

    def antes(s, a, t, f):
        a.limpo(); a.gesto(s.jeito, t + f); a.girar("spine_02", (0, 0, 1), 3.0 * math.sin(COMPASSO / 2 * t)); a.rosto(sorriso=0.85, sobrancelha_surpresa=0.3); a.fk()

    def depois(s, a, t):
        a.fk(); p = (palma(a, "l") + palma(a, "r")) / 2; s.o.em(p + vira(a, (0.0, 0.035, 0.035)), a.ry, 0.0, 0.05 * math.sin(COMPASSO / 2 * t))


@plano("festa-4", *FESTA_["a"])
def festa4a(_):
    """Do prédio de bolo ao andaime: a reserva técnica está sendo comida com colher de pedreiro."""
    sc, info = abrir("festa4"); luz_do_canteiro(sc); X, Z, Y = ANDAIME; n = Ator(sc, "toninho", X, Z, -0.22, Y); ch = Chapeu(sc, n, 1, -0.2); colher = Objeto(sc, "colher", 1.0, CARGOS); gente = turma(sc, [g for g in DANCA4 if g[0] in ("leandro", "teodoro")]); cam = camera(sc, 34, 1.8); papel = Confete(sc, 220, (-2.6, 3.6, 0.0, 3.8, -2.0, 2.0), 6, FESTA, luz_=0.04); voz = gravada("filme-festa-4.n2", 4.12); luz(sc, "area", (1.2, 2.7, 1.1), 40, "#ffe6c4", (X, Y + 1.3, Z), 0.6)

    def q(t):
        animar(gente, t, None, 0.06); pego = suave(t, 3.88, 4.13); masca = (1 - pego) * (0.5 + 0.5 * math.sin(2 * PI * 2.3 * t)); k = suave(t, 1.55, 3.35); p = mix((1.06, 1.46, 2.02), (1.52, 1.72, 1.92), k) + na_mao(t, 0.4)
        n.limpo(); n.gesto("Marmita", t); n.girar("spine_02", (0, 0, 1), 3.0 * math.sin(2 * PI * 0.55 * t) * (1 - pego)); n.girar("neck_01", (1, 0, 0), 8 * pego); n.fk(); n.olhar(mix((1.6, Y + 1.0, 0.8), p, pego), 0.92); n.rosto(boca_m=0.55 * (1 - masca) * (1 - pego), boca_aberta=0.20 * masca, sorriso=0.35 + 0.40 * suave(t, 4.28, 4.55) * (1 - 0.6 * (voz.falando(t) if voz else 0)), olhos_abertos=0.75 * pego, sobrancelha_surpresa=0.85 * pego)
        if voz:
            n.fala(voz, t)
        n.aplicar(t, 0.45 * (1 - pego), 1 - pego); ch.em(); n.fk(); colher.em((palma(n, "l") + palma(n, "r")) / 2 + vira(n, (0.0, 0.035, 0.035)), n.ry); papel.em(t)
        sobe = suave(t, 1.55, 2.60); alvo = mix((1.80, 1.145, 0.62), mix((2.20, Y + 0.35, Z), (2.22, Y + 1.34, Z), suave(t, 2.35, 3.60)), sobe); enquadrar(cam, p, alvo, mix((1.84, 1.10, 0.72), (X, Y + 1.2, Z), suave(t, 1.8, 2.7)), 36 - 2 * sobe)
    return sc, q


@plano("festa-4", *FESTA_["b"], True, fixa=True)
def festa4b(av):
    """Dança em cima da laje que ainda não secou."""
    sc, info = abrir("festa4"); luz_do_canteiro(sc); X, Z, Y = ANDAIME; a = Ator(sc, av, 0.0, 0.32, 0.05); gente = em_cima(turma(sc, [*DANCA4, ("toninho", X, Z, -0.36, "braços", 0.7, 1)]), "toninho", Y); cam = camera(sc, 36, 2.2); papel = Confete(sc, 520, (-3.0, 3.0, 0.0, 3.8, -2.0, 2.2), 7, FESTA, luz_=0.05); diz = [("leandro", gravada("filme-festa-4.n3", 7.7 - ANTES))]

    def q(t):
        t = t - ANTES; dancando(a, t, 0.0, 0.32, 0.05); animar(gente, t, None, 0.07, vozes=diz); papel.em(t); enquadrar(cam, mix((-0.70, 0.62, 3.40), (-0.36, 1.86, 3.95), suave(t, 4.2, 8.0)) + na_mao(t, 1.0), mix((0.16, 1.34, 0.0), (0.26, 1.36, -0.2), suave(t, 4.2, 7.6)), (0, 1.4, 0.35), 39)
    q.quem = (a,); return sc, q


FOTO4 = (("leandro", -0.68, 0.34, 0.12, "palmas", 0.4, 0), ("iara", 0.72, 0.36, -0.12, "palmas", 0.1, 2), ("toninho", -1.17, 0.10, 0.20, "COLHER", 0.7, 1), ("celia", 1.44, 0.02, -0.22, "palmas", 0.3), ("teodoro", 0.42, -0.78, -0.05, "palmas", 0.6), ("fig_operario", -0.42, -0.76, 0.05, "palmas", 0.2), ("fig_servidora", 1.32, -0.80, -0.12, "palmas", 1.0))


@plano("festa-4", *FESTA_["c"], True, fixa=True, foto=FESTA_["foto"])
def festa4c(av):
    """Foto! Cuidado com o cimento fresco. Ninguém teve."""
    sc, info = abrir("festa4"); luz_do_canteiro(sc); a = Ator(sc, av, 0.0, 0.62, 0.0); gente = turma(sc, [(*g[:4], Almoca(sc) if g[4] == "COLHER" else g[4], *g[5:]) for g in FOTO4]); cam = camera(sc, 34, 3.2); papel = Confete(sc, 400, (-3.0, 3.0, 0.0, 3.8, -2.0, 1.6), 9, FESTA, luz_=0.05); diz = [("leandro", gravada("filme-festa-4.n3", 7.7 - ANTES))]; quem = {g[0].nome: g[0] for g in gente}

    def q(t):
        t = t - ANTES; p = np.array([0.0, 1.50, 4.45]); animar(gente, t, p, 0.05, 0.95, diz); posando(a, t, p, quem["iara"], quem["leandro"]); papel.em(t); enquadrar(cam, p + na_mao(t, 0.5), (0.0, 1.20, 0.0), (0, 1.4, 0.5), 34)
    q.quem = (a,); rostos_livres(q, papel, gente, FESTA_["foto"] - 1 / 24, (0.0, 1.50, 4.45), (-0.06, 1.77, 0.83), ANTES); return sc, q


# ───────────────────────── fase 5: Agência Federal ─────────────────────────
Y5 = 0.7815; ARGOLA5 = np.array([-0.658, 0.9775, -0.90]); VIAS5_X = (0.84, 0.55, 0.26, -0.10); RUMO5 = np.array([-0.24, 0.94, -0.20]); RUMO5 = RUMO5 / np.linalg.norm(RUMO5)
POSSE5 = (("pedro", -0.42, -1.92, 0.26, "palmas", 0.4), ("celia", 1.42, -1.94, -0.26, "palmas", 0.6), ("fig_servidora", 0.02, -2.46, 0.05, "palmas", 0.7), ("fig_servidor", 1.02, -2.48, -0.05, "palmas", 0.2), ("fig_moca", -1.02, -2.42, 0.20, "palmas", 0.9))


def luz_da_agencia(sc):
    tirar("S"); apagar(0.60); luz(sc, "area", (-1.35, 2.45, 1.3), 100, "#fff3e0", (0.55, 1.2, -1.6), 1.4); luz(sc, "area", (3.1, 2.4, 0.8), 36, "#ffe4ee", (0.55, 1.2, -1.6), 1.2); luz(sc, "foco", (2.1, 2.66, -3.1), 140, "#ffe0b0", (0.55, 1.5, -1.6), 0.2, 64); luz(sc, "area", (0.55, 1.9, -1.3), 24, "#fff2dc", (0.55, 2.85, -1.3), 2.6)


def piso5(P):
    """Altura em que a corrente encosta: a base da bola de ferro, a mesa ou o chão."""
    x, z = P[:, 0], P[:, 2]; return np.where((abs(x + 0.58) < 0.155) & (abs(z + 0.76) < 0.11), Y5 + 0.066, np.where((x > -0.95) & (x < 2.05) & (z > -1.66) & (z < -0.44), Y5 + 0.002, 0.0))


def agarra(a, l, p, raio=0.027, fecha=0.72, abre=0.30, sobe=0.05):
    """A mão fechada em volta de uma haste em pé que passa pelo ponto `p`."""
    q = 1 if l == "l" else -1; dedos, palma_ = vira(a, (-abre * q, sobe, 0.95)), vira(a, (-0.95 * q, 0.0, -abre)); a.mao(l, np.asarray(p) - 0.090 * dedos - (0.020 + raio) * palma_, vira(a, (q, -0.75, -0.35)), 1.0, dedos, palma_); a.fechar_mao(l, -fecha); return a


class Carimba:
    """A Cecília com um carimbo enorme em cada mão. `bate(t)`: 0 no alto, 1 no papel; `alvos`: em que ponto do papel cada um cai; `onde(t)`: (x, z, giro) dela, para quando ela muda de lugar."""

    def __init__(s, sc, alvos=None, bate=None, onde=None, olha=None):
        s.o = {l: Objeto(sc, "carimbo_e", 1.0, CARGOS) for l in "lr"}; s.alvos, s.bate, s.onde, s.olha, s.p = alvos, bate or (lambda t: 0.0), onde, olha, {}

    def antes(s, a, t, f):
        k = s.bate(t); c = lim(k); a.limpo(); a.gesto("Parado", t + f)
        if s.onde:
            a.lugar(*s.onde(t))
        a.girar("spine_01", (1, 0, 0), 15 * c); a.girar("spine_03", (1, 0, 0), 14 * c); a.girar("spine_02", (0, 0, 1), 2.0 * math.sin(COMPASSO / 2 * t + f) * (1 - c)); a.fk()
        for l, q in (("l", 1), ("r", -1)):
            p = frente(a, q * 0.33, 1.34 + 0.050 * math.sin(COMPASSO * t + (PI if q > 0 else 0)) * (1 - c) - 0.16 * min(k, 0.0), 0.25)
            if s.alvos and k > 0:
                p = mix(p, np.asarray(s.alvos[l], float) + np.array([0, 0.2325, 0]), c)
            agarra(a, l, p); s.p[l] = p
        a.rosto(sorriso=0.80 - 0.3 * c, sobrancelha_surpresa=0.30, boca_m=0.5 * c)

    def depois(s, a, t):
        for l, q in (("l", 1), ("r", -1)):
            s.o[l].em(s.p[l], a.ry, 0.0, 0.0)


class Risco(Transborda):
    """Traço contínuo por uma lista de pontos (x, z), todo na mesma altura."""

    def __init__(s, sc, pts, y, cor="#1b2f8a", n=520, larg=0.0019, luz_=0.0):
        f = curva(pts, n); Papel.__init__(s, sc, "tinta", n, [cor], luz_, 2); s.L = np.stack([f[:, 0], np.full(n + 1, y), f[:, 1]], 1); s.so = 0; s.w = np.full((n, 1), larg)


def de_uma_vez(z=-1.265):
    """As três vias e o protocolo num traço só: assina, pula a mesa e assina de novo."""
    L = []
    for i, x in enumerate(VIAS5_X):
        for k in range(17):
            u = k / 16; L.append((x + 0.080 - 0.160 * u + 0.012 * math.sin(2 * PI * 4 * u), z + 0.022 * math.sin(2 * PI * 4 * u + 1.2) * (1 - 0.5 * u)))
        if i < 3:
            L.append(((x + VIAS5_X[i + 1]) / 2, z + 0.030 * (-1) ** i))
    return L + [(-0.225, z + 0.02), (-0.235, z - 0.02)]


def caneta_no_descanso(sc):
    """A caneta deitada na mesa e a corrente em curvas até a bola de ferro."""
    cn = Objeto(sc, "caneta_e", 1.0, CARGOS); ao_longo(cn, (1.02, 0.827, -0.74), (-1, 0.0, 0.0), giro=PI / 2); fim = np.array([0.036, 0.827, -0.74]); s = curva([(-0.658, -0.90), (-0.47, -0.76), (-0.40, -1.04), (-0.30, -1.02), (-0.27, -0.70), (-0.17, -0.68), (-0.13, -0.94), (-0.03, -0.92), (0.036, -0.74)], 60)
    c = np.stack([s[:, 0], np.full(61, Y5 + 0.03), s[:, 1]], 1); c[0], c[-1] = ARGOLA5, fim; co = Corrente(sc, Fio(c, 50, 1.9, 0, 1 / 24, lambda t: {0: ARGOLA5, -1: fim}, piso5, antes=2.0), CARGOS); co.em(0); return cn, co


@plano("posse-5", *POSSE["a"])
def posse5a(_):
    """A caneta do patrimônio não sai da mesa. A câmera segue a corrente até ela e encontra os dois carimbos."""
    sc, info = abrir("posse5"); luz_da_agencia(sc); gente = turma(sc, [("cecilia", 0.55, -1.84, 0.0, Carimba(sc), 0.0), *POSSE5]); cam = camera(sc, 34, 2.0); caneta_no_descanso(sc); papel = Confete(sc, 150, (-1.8, 3.0, 0.0, 2.7, -3.0, -0.4), 5, FESTA, luz_=0.03); diz = [("cecilia", gravada("filme-posse-5.n1", 0.5))]
    luz(sc, "area", (-0.2, 1.9, 0.9), 15, "#fff1dc", (0.0, 0.9, -0.7), 0.6)

    def q(t):
        s, k = suave(t, 0.20, 1.45), suave(t, 1.40, 2.50); animar(gente, t, mix((0.6, 1.0, -0.6), (0.25, 1.60, 3.2), k), 0.03, vozes=diz); papel.em(t)
        p = mix(mix((-0.46, 1.03, -0.12), (0.62, 1.10, -0.04), s), (0.25, 1.62, 1.82), k) + na_mao(t, 0.5); alvo = mix(mix((-0.56, 0.865, -0.82), (0.58, 0.83, -0.76), s), (0.49, 1.33, -1.7), k); enquadrar(cam, p, alvo, mix(mix((-0.56, 0.86, -0.80), (0.55, 0.83, -0.74), s), olho(gente[0][0]), suave(t, 1.6, 2.3)), 31 + 11 * k)
    rostos_livres(q, papel, gente, 2.9, (0.25, 1.62, 1.82)); return sc, q


@plano("posse-5", *POSSE["b"], True, fixa=True)
def posse5b(av):
    """Três vias e um protocolo num traço só. Atrás vem a Cecília, com um carimbo em cada mão."""
    sc, info = abrir("posse5"); luz_da_agencia(sc); T = 5.66; desce = lambda t: lim((t - 5.36) / (T - 5.36)) ** 1.5; bate = lambda t: -0.8 * suave(t, 5.00, 5.32) * (1 - desce(t)) + desce(t) - 0.92 * suave(t, 6.02, 6.55); y = Y5 + 0.0017; anda = lambda t: (mix(1.52, 0.55, suave(t, 4.55, 5.42)), -1.86, -0.55 * pulso(t, 4.5, 4.8, 5.1, 5.42) - 0.10 * (1 - suave(t, 4.5, 5.4)), 0.022 * abs(math.sin(13 * t)) * pulso(t, 4.55, 4.75, 5.2, 5.42))
    a = Ator(sc, av, 0.98, -1.76, 0.0); gente = turma(sc, [("cecilia", 1.52, -1.86, -0.1, Carimba(sc, {"l": (0.84, y, -1.105), "r": (0.26, y, -1.105)}, bate, anda), 0.0), ("pedro", -0.98, -1.92, 0.36, "palmas", 0.4), ("fig_servidora", 0.16, -2.46, 0.05, "palmas", 0.7), ("fig_servidor", 1.06, -2.48, -0.05, "palmas", 0.2), ("fig_moca", -0.62, -2.46, 0.12, "palmas", 0.9)])
    cam = camera(sc, 34, 2.0); cn = Objeto(sc, "caneta_e", 1.0, CARGOS); marcas = Objeto(sc, "marca_branca", 1.0, CARGOS), Objeto(sc, "marca_rosa", 1.0, CARGOS); tinta = Risco(sc, de_uma_vez(), Y5 + 0.0030); luz(sc, "area", (0.2, 2.4, 0.5), 30, "#fff1dc", (0.4, 1.2, -1.3), 0.8); diz = [("cecilia", gravada("filme-posse-5.n1", 0.5)), ("pedro", gravada("filme-posse-5.n2", 5.85))]
    marcas[0].em((0.84, y + 0.0004, -1.105)); marcas[1].em((0.26, y + 0.0004, -1.105)); fim = lambda t: suave(t, 5.62, 6.10); ponta = lambda t: mix(tinta.ponto(lim((t - 3.55) / 2.05)) + np.array([0, 0.003, 0]), np.array([-0.24, Y5 + 0.17, -1.34]), fim(t))
    f0 = ponta(0) + RUMO5 * 0.984; co = Corrente(sc, Fio([ARGOLA5, (0.0, 0.95, -1.24), f0], 50, 1.9, *POSSE["b"], lambda t: {0: ARGOLA5, -1: ponta(t) + RUMO5 * 0.984}, piso5), CARGOS)

    def q(t):
        k = lim((t - 3.55) / 2.05); f = fim(t); pt = ponta(t); tinta.em(k); corre = pulso(t, 3.6, 3.8, 5.4, 5.6); susto = pulso(t, T - 0.02, T + 0.05, T + 0.25, T + 0.65); treme = 0.013 * math.exp(-8 * max(0.0, t - T)) * math.sin(55 * max(0.0, t - T))
        for m in marcas:
            m.some(t < T)
        a.limpo(); a.gesto("Parado", t); a.lugar(float(tinta.ponto(k)[0]) + 0.07 + 0.03 * f, -1.76, 0.0, 0.020 * abs(math.sin(9 * t)) * corre + 0.03 * susto); inc = 1 - 0.75 * f; a.girar("spine_01", (1, 0, 0), 9 * inc); a.girar("spine_03", (1, 0, 0), 8 * inc); a.girar("spine_02", (0, 0, 1), -6 * corre); a.fk(); empunha(a, cn, pt, RUMO5, (0.36, 0.54), raio=0.026); a.fk()
        a.olhar(mix(pt, (0.40, 1.05, -1.04), suave(t, T - 0.05, T + 0.12)), 0.92, 46, 46); a.rosto(sorriso=0.25 + 0.55 * suave(t, 6.1, 6.6), sobrancelha_surpresa=0.95 * susto, olhos_abertos=0.8 * susto, boca_m=0.35 * (1 - f), boca_aberta=0.40 * susto); a.aplicar(t)
        animar(gente, t, pt if t < T else mix((0.5, 0.9, -1.09), olho(a), suave(t, 6.0, 6.5)), 0.0, vozes=diz); co.em(t); s = suave(t, 3.7, 5.5); enquadrar(cam, mix((1.02, 1.84, 0.42), (0.02, 1.88, 1.16), s) + na_mao(t, 0.3) + np.array([0, treme, 0]), mix((0.78, 1.20, -1.38), (0.02, 1.18, -1.54), s), mix(pt, (0.1, 1.2, -1.60), suave(t, 5.0, 5.6)), 36 + 5 * s)
    q.quem = (a, cn, tinta.o); return sc, q


def tres_vias(a, t, k, u):
    """As três vias abertas em leque na mão esquerda; na direita, a caneta em pé como uma espada, presa pela corrente."""
    a.limpo(); a.gesto("Parado", t); a.gesto("Vitoria", t, 0.95 * k, "braço_l"); a.gesto("Vitoria2", t, 0.45 * k + 0.20 * k * u, "braço_l"); a.gesto("Vitoria2", t, 0.95 * k, "braço_r"); a.gesto("Vitoria", t, 0.30 * k * u, "braço_r"); a.girar("spine_02", (0, 0, 1), 3 * math.sin(COMPASSO / 2 * t)); a.girar("neck_01", (1, 0, 0), -3)
    a.fk(); a.rosto(sorriso=1.0, boca_aberta=0.24 + 0.14 * u, sobrancelha_surpresa=0.35)


@plano("posse-5", *POSSE["c"], True, fixa=True)
def posse5c(av):
    """As três vias no alto, a caneta também, até onde a corrente deixa. E o Toninho com a próxima pilha."""
    sc, info = abrir("posse5"); tirar("via_a", "via_b", "via_c", "protocolo"); luz_da_agencia(sc); a = Ator(sc, av, 0.28, -1.76, 0.0); pilha = Segura(sc, "pilha_e", (0.0, 0.98, 0.33), 0.12, olha=(0.2, 1.6, 0.4)); chega = lambda t: mix(3.40, 2.04, suave(t, 7.2, 9.0))
    gente = turma(sc, [("cecilia", 1.22, -1.86, -0.24, Carimba(sc), 0.0), ("pedro", -0.52, -1.92, 0.24, "palmas", 0.4), ("toninho", 2.04, -1.98, -0.36, pilha, 0.3), ("celia", -1.20, -2.05, 0.34, "palmas", 0.6), ("fig_servidora", 0.80, -2.48, 0.0, "palmas", 0.7), ("fig_moca", -0.12, -2.50, 0.05, "braços", 0.9), ("fig_servidor", 2.42, -2.52, -0.28, "braços", 0.2)]); cam = camera(sc, 35, 2.2); cn, vias = Objeto(sc, "caneta_e", 1.0, CARGOS), Objeto(sc, "vias_e", 1.10, CARGOS); quem = {g[0].nome: g[0] for g in gente}
    papel = Confete(sc, 480, (-1.8, 3.0, 0.0, 3.2, -3.0, 0.5), 8, FESTA, luz_=0.04); diz = [("pedro", gravada("filme-posse-5.n2", 5.85))]; de = POSSE["c"][0]

    def pose(t):
        k = suave(t, 6.8, 7.35); u = 0.5 + 0.5 * math.sin(COMPASSO * (t - 7.3)); ve = pulso(t, 8.75, 9.05, 11, 12); tres_vias(a, t, k, u); a.olhar(mix((0.45, 1.66, 2.6), (2.00, 1.25, -1.4), ve), 0.85); a.rosto(olhos_abertos=0.55 * ve); a.fk(); e = np.array([0.34 + 0.08 * math.sin(COMPASSO / 2 * t), -0.92, -0.12]); e = e / np.linalg.norm(e); m = palma(a, "r"); return m - 0.66 * e, e
    co = Corrente(sc, Fio([ARGOLA5, (-0.5, 0.80, -1.34), (lambda p: p[0] + p[1] * 0.984)(pose(de))], 50, 1.9, *POSSE["c"], lambda t: {0: ARGOLA5, -1: (lambda p: p[0] + p[1] * 0.984)(pose(t))}, piso5), CARGOS)

    def q(t):
        pt, e = pose(t); a.fechar_mao("r", 0.62); a.fechar_mao("l", 0.62); a.aplicar(t); a.fk(); ao_longo(cn, pt, e); vias.em(palma(a, "l") + np.array([0.0, 0.01, 0.018]), -0.08, -0.06, 0.10 * math.sin(COMPASSO * t)); b = quem["toninho"]; b.lugar(chega(t), -1.98, -0.36, 0.020 * abs(math.sin(11 * t)) * (1 - suave(t, 8.7, 9.0)))
        animar(gente, t, olho(a), 0.05, 0.6, diz); co.em(t); papel.em(t); enquadrar(cam, mix((-0.42, 1.52, 1.62), (0.12, 1.66, 2.42), suave(t, 6.6, 9.4)) + na_mao(t, 0.8), mix((0.10, 1.50, -1.65), (0.52, 1.48, -1.65), suave(t, 6.6, 9.2)), (0.28, 1.45, -1.62), 39)
    q.quem = (a, vias, cn, *co.o); return sc, q


class Empilhadeira:
    """A máquina e o garfo, que sobe e desce. O garfo aponta para +x quando o giro é zero."""

    def __init__(s, sc):
        s.m, s.g = Objeto(sc, "empilhadeira_e", 1.0, CARGOS), Objeto(sc, "garfo_e", 1.0, CARGOS)

    def poe(s, x, z, ry, alto_):
        s.x, s.z, s.ry, s.y = x, z, ry, alto_; s.m.em((x, 0, z), ry); s.g.em((x, alto_, z), ry); return s

    def ponto(s, lx, ly, lz=0.0):
        c, n = math.cos(s.ry), math.sin(s.ry); return np.array([s.x + lx * c + lz * n, ly, s.z - lx * n + lz * c])

    def palete(s):
        """Onde pisa quem está em cima do palete do garfo."""
        return s.ponto(1.20, s.y + 0.147)

    def ao_volante(s, a, t, solta=0.0):
        """Senta no banco, com os pés no assoalho e as mãos no volante. `solta`: a mão esquerda larga o volante."""
        b = s.ponto(-0.33, 0.0); a.lugar(b[0], b[2], s.ry + PI / 2, 0.835 - 0.535 * alto(a.nome)); a.girar("spine_01", (1, 0, 0), -4); a.fk(); m, n, v, r = VOLANTE; d = lambda u: s.ponto(*u) - s.ponto(0, 0)
        for l, q in (("l", 1), ("r", -1)):
            a.pe(l, s.ponto(0.40, 0.760, -q * 0.15), (0.30 * q, 1.0, 0.35)); g = 0.30 * math.sin(2.1 * t) + q * (PI / 2 - 0.55); e = m + r * (math.cos(g) * v + math.sin(g) * np.array([0, 0, -1.0])); tg = d(-math.sin(g) * v + math.cos(g) * np.array([0, 0, -1.0])); ax = d(n)
            dd = d(v) - (d(v) @ tg) * tg; dd = dd / np.linalg.norm(dd); w = 1.0 - (solta if l == "l" else 0.0); a.mao(l, s.ponto(*e) - 0.088 * dd + 0.030 * ax, vira(a, (q, -0.9, -0.2)), w, dd - 0.25 * ax, -ax); a.fechar_mao(l, -0.62 * w)
        return a


class Reflexos(Papel):
    """Os pontinhos de luz que o globo espelhado espalha pelo chão, girando devagar."""

    def __init__(s, sc, centro, n=110, gira_=0.55, semente=4):
        super().__init__(sc, "reflexo", n, ["#fff4d8", "#bfe4ff", "#ffc4da"], 2.6, semente); s.c, s.v = np.asarray(centro, float), gira_; s.f, s.a = s.g.uniform(0.25, 1.12, n), s.g.uniform(0, 2 * PI, n)

    def em(s, t):
        a = s.a + s.v * t; r = (s.c[1] - 0.004) * np.tan(s.f); e = np.stack([np.cos(a), 0 * a, np.sin(a)], 1); p = s.c + e * r[:, None]; p[:, 1] = 0.006; dentro = ((abs(p[:, 0]) < 4.5) & (abs(p[:, 2]) < 3.2))[:, None]; h = 0.020 / np.cos(s.f)[:, None]; s.por(p, e * h * 1.5 / np.cos(s.f)[:, None] * dentro, np.stack([-e[:, 2], 0 * a, e[:, 0]], 1) * h * 1.3 * dentro)


GLOBO5 = (0.15, 2.58, -0.55); MAQUINA5 = (3.42, -0.80, PI); PALCO5 = (-2.75, -0.66, 0.0)
DANCA5 = (("pedro", -1.00, -0.26, 0.30, "palmas", 0.4, 0), ("cecilia", 1.04, -0.36, -0.28, "palmas", 0.1, 2), ("celia", 1.74, -1.02, -0.36, "palmas", 0.3), ("fig_servidora", 0.66, -1.12, -0.08, "braços", 0.6, 1), ("fig_operario", -0.46, -1.12, 0.05, "dança", 0.9))


def luz_do_almoxarifado(sc, t=None):
    tirar("S"); apagar(0.42); luz(sc, "foco", (-3.0, 2.7, 3.3), 470, "#ffe0b4", (0, 1.1, 0), 0.35, 56); luz(sc, "area", (3.0, 2.6, 3.2), 84, "#ffd6b0", (0.5, 1.1, 0), 1.3); luz(sc, "foco", (3.5, 2.7, -1.7), 240, "#ff8fc0", (0, 1.3, 0), 0.25, 62); luz(sc, "foco", (-3.4, 2.7, -1.7), 260, "#6fc4ff", (0, 1.3, 0), 0.25, 62); luz(sc, "area", (-0.3, 2.75, 4.6), 120, "#ffeed8", (0.1, 1.2, 0.0), 1.8); luz(sc, "area", (0.1, 2.72, -1.5), 30, "#fff0d8", (0.1, 1.7, -2.5), (3.4, 0.4))


@plano("festa-5", *FESTA_["a"])
def festa5a(_):
    """Bolo em três vias. Os dez por cento já estavam na empilhadeira."""
    sc, info = abrir("festa5"); luz_do_almoxarifado(sc); n = Ator(sc, "toninho", 3.7, -0.8, -PI / 2); ch = Chapeu(sc, n, 1, -0.2); m = Empilhadeira(sc); prato = Objeto(sc, "fatia_e", 1.0, CARGOS); gente = turma(sc, [g for g in DANCA5 if g[0] in ("pedro", "fig_operario")]); cam = camera(sc, 34, 1.8); papel = Confete(sc, 200, (-2.0, 4.4, 0.0, 3.0, -1.6, 2.0), 6, FESTA, luz_=0.04); voz = gravada("filme-festa-5.n2", 4.12); globo, brilho = Objeto(sc, "globo", 0.7, CARGOS), Reflexos(sc, GLOBO5)
    luz(sc, "area", (2.5, 2.3, 1.6), 46, "#ffe6c4", (3.6, 1.3, -0.8), 0.6); pisca = luz(sc, "ponto", (4.2, 2.16, -0.6), 0.0, "#ff9a2a", tam=0.05)

    def q(t):
        animar(gente, t, None, 0.06); pego = suave(t, 3.84, 4.06); foge = suave(t, 5.15, 6.3); x, z, g = MAQUINA5; m.poe(x + 0.012 * math.sin(9 * t) * (1 - pego) + 0.42 * foge, z, g, 0.80); prato.em(m.palete(), g + PI / 2); k = suave(t, 1.50, 3.10); p = mix((1.52, 1.50, 2.12), (2.34, 1.56, 1.62), k) + na_mao(t, 0.4); globo.em(GLOBO5, 0.55 * t); brilho.em(t)
        n.limpo(); n.gesto("Parado", t); m.ao_volante(n, t * (1 - pego) + 3.9 * pego); n.girar("neck_01", (0, 0, 1), 6 * math.sin(COMPASSO / 2 * t) * (1 - pego)); n.girar("spine_03", (0, 1, 0), 16 * pego); n.fk(); n.olhar(mix((2.6, 1.1, -0.7), p, pego), 0.95, 72, 30); n.rosto(boca_o=0.55 * (1 - pego), sorriso=0.40 * suave(t, 4.28, 4.55) * (1 - 0.6 * (voz.falando(t) if voz else 0)), olhos_abertos=0.75 * pego, sobrancelha_surpresa=0.85 * pego)
        if voz:
            n.fala(voz, t)
        n.aplicar(t, 0.0, 1 - pego); ch.em(); papel.em(t); pisca.data.energy = 26 * max(0.0, math.sin(2 * PI * 0.95 * t)) ** 2; pisca.location = B(m.ponto(-0.78, 2.14, 0.24))
        enquadrar(cam, p, mix((1.98, 1.04, 0.72), (3.12, 1.22, -0.80), k), mix((2.0, 1.05, 0.80), (3.6, 1.4, -0.75), suave(t, 1.8, 2.7)), 34 + 2 * k)
    return sc, q


@plano("festa-5", *FESTA_["b"], True, fixa=True)
def festa5b(av):
    """Do globo de espelhos para a pista. A empilhadeira sobe com o passageiro."""
    sc, info = abrir("festa5"); luz_do_almoxarifado(sc); a = Ator(sc, av, 0.0, 0.32, 0.05); m = Empilhadeira(sc); gente = turma(sc, [*DANCA5, ("toninho", -1.55, -0.66, 0.20, "braços", 0.7, 1)]); cam = camera(sc, 36, 2.2); papel = Confete(sc, 520, (-3.0, 3.0, 0.0, 3.0, -1.6, 2.2), 7, FESTA, luz_=0.05); diz = [("cecilia", gravada("filme-festa-5.n3", 7.7 - ANTES))]; globo, brilho = Objeto(sc, "globo", 0.7, CARGOS), Reflexos(sc, GLOBO5); quem = {g[0].nome: g[0] for g in gente}

    def q(t):
        t = t - ANTES; dancando(a, t, 0.0, 0.32, 0.05); m.poe(*PALCO5, 0.06 + 0.42 * suave(t, 4.9, 7.4)); p = m.palete(); quem["toninho"].base = (p, 0.20); animar(gente, t, None, 0.07, vozes=diz); papel.em(t); globo.em(GLOBO5, 0.55 * t); brilho.em(t); k = suave(t, 4.95, 6.0)
        enquadrar(cam, mix((0.62, 1.42, 3.30), (0.22, 1.56, 3.86), suave(t, 4.7, 7.8)) + na_mao(t, 1.0), mix((0.10, 1.98, -0.55), (-0.02, 1.36, 0.0), k), mix(GLOBO5, (0, 1.4, 0.35), k), 37)
    q.quem = (a,); return sc, q


class Leva:
    """Quem posa com um objeto apoiado nas duas mãos."""

    def __init__(s, sc, nome, jeito="Marmita", d=(0.0, 0.035, 0.035), esc=1.0):
        s.o = Objeto(sc, nome, esc, CARGOS); s.jeito, s.d = jeito, d

    def antes(s, a, t, f):
        a.limpo(); a.gesto(s.jeito, t + f); a.girar("spine_02", (0, 0, 1), 3.0 * math.sin(COMPASSO / 2 * t)); a.rosto(sorriso=0.85, sobrancelha_surpresa=0.3); a.fk()

    def depois(s, a, t):
        a.fk(); s.o.em((palma(a, "l") + palma(a, "r")) / 2 + vira(a, s.d), a.ry, 0.0, 0.05 * math.sin(COMPASSO / 2 * t))


def prato_na_mao(a, q, k=1.0):
    """As duas mãos por baixo da borda do prato, com o centro dele em `q`."""
    for l, s in (("l", 1), ("r", -1)):
        a.mao(l, q + vira(a, (0.105 * s, -0.02, -0.075)), vira(a, (s, -0.7, -0.4)), k, vira(a, (-0.35 * s, 0.05, 0.93)), vira(a, (-0.25 * s, 0.95, 0.0)))


class NoPrato(Leva):
    """Como quem leva, mas com o prato na altura do peito: o rosto fica livre."""

    def antes(s, a, t, f):
        super().antes(a, t, f); s.q = frente(a, 0.0, 0.97 + 0.02 * math.sin(COMPASSO * t), 0.37); prato_na_mao(a, s.q)

    def depois(s, a, t):
        s.o.em(s.q + np.array([0, 0.012, 0]), a.ry, 0.0, 0.05 * math.sin(COMPASSO / 2 * t))


FOTO5 = (("pedro", -0.70, 0.34, 0.12, "palmas", 0.4, 0), ("cecilia", 0.68, 0.36, -0.12, "palmas", 0.1, 2), ("celia", 1.42, 0.04, -0.22, "palmas", 0.3), ("fig_servidora", 0.40, -0.78, -0.05, "palmas", 0.6, 1), ("fig_operario", -0.42, -0.76, 0.05, "palmas", 0.2), ("fig_rapaz", 1.24, -0.80, -0.12, "braços", 1.0, 0))


@plano("festa-5", *FESTA_["c"], True, fixa=True, foto=FESTA_["foto"])
def festa5c(av):
    """Foto, em três vias, com o Toninho no alto do garfo."""
    sc, info = abrir("festa5"); luz_do_almoxarifado(sc); a = Ator(sc, av, 0.0, 0.62, 0.0); m = Empilhadeira(sc).poe(*PALCO5, 0.48); p5 = m.palete(); gente = turma(sc, [*FOTO5, ("toninho", p5[0], p5[2], 0.22, NoPrato(sc, "paletinho"), 0.7, 1)]); cam = camera(sc, 34, 3.2); papel = Confete(sc, 400, (-3.0, 3.0, 0.0, 3.0, -1.6, 1.6), 9, FESTA, luz_=0.05); diz = [("cecilia", gravada("filme-festa-5.n3", 7.7 - ANTES))]; quem = {g[0].nome: g[0] for g in gente}; quem["toninho"].lugar(p5[0], p5[2], 0.22, p5[1]); globo, brilho = Objeto(sc, "globo", 0.7, CARGOS), Reflexos(sc, GLOBO5)

    def q(t):
        t = t - ANTES; p = np.array([0.0, 1.50, 4.45]); animar(gente, t, p, 0.05, 0.95, diz); posando(a, t, p, quem["cecilia"], quem["pedro"]); papel.em(t); globo.em(GLOBO5, 0.55 * t); brilho.em(t); enquadrar(cam, p + na_mao(t, 0.5), (-0.10, 1.26, 0.0), (0, 1.4, 0.5), 35)
    q.quem = (a,); rostos_livres(q, papel, gente, FESTA_["foto"] - 1 / 24, (0.0, 1.50, 4.45), (-0.06, 1.77, 0.83), ANTES); return sc, q


# ───────────────────────── fase 6: Ministério ─────────────────────────
Y6 = 0.7815; MESA6 = np.array([0.35, 0.7862, -1.23]); RUMO6 = np.array([-0.24, 0.94, -0.20]); RUMO6 = RUMO6 / np.linalg.norm(RUMO6); SENHA = (0.110, 0.0453)          # largura da fila de senhas e meio bilhete
POSSE6 = (("goncalo", 1.56, -1.98, -0.36, "palmas", 0.1), ("celia", -0.34, -2.54, 0.06, "palmas", 0.6), ("toninho", 1.02, -2.58, -0.08, "palmas", 0.5), ("fig_servidor", -1.74, -2.52, 0.26, "palmas", 0.7), ("fig_servidora", 2.44, -2.54, -0.30, "palmas", 0.2))


def luz_do_ministerio(sc):
    tirar("S"); apagar(0.60); luz(sc, "area", (-1.5, 2.45, 1.4), 98, "#fff1dc", (0.35, 1.2, -1.6), 1.4); luz(sc, "area", (3.0, 2.4, 0.9), 34, "#e2ecff", (0.35, 1.2, -1.6), 1.2); luz(sc, "foco", (2.0, 2.66, -3.1), 140, "#ffe0b0", (0.35, 1.5, -1.6), 0.2, 64); luz(sc, "area", (0.35, 1.9, -1.3), 24, "#fff2dc", (0.35, 2.85, -1.3), 2.6)


def sem_luz(quem, *luzes):
    """Bandeira de cinema: a luz continua na cena, mas não bate em `quem` (um ou mais nomes, separados por espaço). Cabelo liso com luz por trás ficava cinza dos lados."""
    c = bpy.data.collections.new(f"sem_{quem}"); [c.objects.link(o) for o in bpy.data.objects if o.type == "MESH" and any(k in o.name.lower() for k in quem.split())]
    for k in c.collection_objects:
        k.light_linking.link_state = "EXCLUDE"
    for n in luzes:
        bpy.data.objects[n].light_linking.receiver_collection = c


def luz_colada(sc, peca, *luzes):
    """Dá a `peca` cópias só dela dessas luzes, para andarem junto. A placa da promessa voa até a lente, cruza as luzes da frente, estourava de branco e apagava no último quadro."""
    sem_luz(peca, *luzes); so = bpy.data.collections.new(f"so_{peca}"); [so.objects.link(o) for o in bpy.data.objects if o.type == "MESH" and peca in o.name.lower()]; L = []
    for n in luzes:
        o = bpy.data.objects[n].copy(); o.data = o.data.copy(); o.light_linking.receiver_collection = o.light_linking.blocker_collection = so; sc.collection.objects.link(o); L.append((o, np.array(o.location)))
    return L


def preso(o, p, v, ry=0.0, rx=0.0, rz=0.0):
    """Põe o objeto de modo que o ponto `v` dele (nos eixos dele) caia em `p`. Devolve a função que leva qualquer ponto do objeto para a cena."""
    R = gira((0, 0, 1), ry) @ gira((1, 0, 0), rx) @ gira((0, -1, 0), rz); c = np.asarray(p, float) - J(R @ B(v)) * o.esc; o.em(c, ry, rx, rz); return lambda u: c + J(R @ B(u)) * o.esc


def agarra_em(a, l, p, rumo, raio=0.034, fecha=0.72, abre=0.30):
    """A mão fechada em volta de uma haste inclinada que passa por `p`, com os dedos atravessados nela."""
    q = 1 if l == "l" else -1; e = np.asarray(rumo, float); e = e / np.linalg.norm(e); d = vira(a, (-abre * q, 0.05, 0.95)); d = d - (d @ e) * e; d = d / np.linalg.norm(d); n = vira(a, (-0.95 * q, 0.0, -abre)); n = n - (n @ e) * e - (n @ d) * d; n = n / np.linalg.norm(n)
    a.mao(l, np.asarray(p) - 0.090 * d - (0.020 + raio) * n, vira(a, (q, -0.75, -0.35)), 1.0, d, n); a.fechar_mao(l, -fecha); return a


def polegar(a, l, rumo):
    """Estica o polegar na direção `rumo` do mundo: joinha."""
    alvo = a.Rr.T @ B(np.asarray(rumo, float))
    for n in (1, 2, 3):
        a.fk(); k = a.i[f"thumb_0{n}_{l}"]; d = a.T[a.i[f"thumb_0{n + 1}_{l}"]] - a.T[k] if n < 3 else a.T[k] - a.T[a.i[f"thumb_02_{l}"]]; a.volta(k, entre(d, alvo) @ a.W[k])
    return a


class Abraca:
    """A Helena com o cofre da Fazenda no colo: uma mão por baixo e a outra pela frente. `aperta(t)`: de 0 a 1, o abraço que ela dá quando ouve falar em verba."""

    def __init__(s, sc, aperta=None, olha=None):
        s.o = Objeto(sc, "cofre_f", 1.0, CARGOS); s.aperta, s.olha = aperta or (lambda t: 0.0), olha

    def antes(s, a, t, f):
        k = s.aperta(t); a.limpo(); a.gesto("Parado", t + f); a.girar("spine_02", (0, 0, 1), 1.6 * math.sin(COMPASSO / 2 * t + f)); a.girar("spine_03", (1, 0, 0), 5 * k); a.girar("neck_01", (0, 0, 1), 2.0 * math.sin(COMPASSO / 2 * t + f + 0.6) + 8 * k); a.fk()
        s.c = np.array([0.0, 1.10 + 0.006 * math.sin(COMPASSO * t + f) + 0.02 * k, 0.285 - 0.02 * k]); x, y, z = s.c
        a.mao("r", frente(a, x - 0.125, y - 0.172, z - 0.03), vira(a, (-1, -0.8, -0.4)), 1.0, vira(a, (0.90, 0.0, 0.30)), vira(a, (0.0, 1, 0.0))); a.mao("l", frente(a, x + 0.165, y + 0.055, z + 0.120), vira(a, (1, -0.7, -0.2)), 1.0, vira(a, (-0.97, 0.10, 0.16)), vira(a, (-0.12, 0.0, -1))); a.fechar_mao("l", -0.12)
        a.rosto(sorriso=0.55 + 0.35 * k, sobrancelha_surpresa=0.20 + 0.25 * k)

    def depois(s, a, t):
        s.o.em(frente(a, *s.c), a.ry, 0.0, 0.0)


def piso6(P):
    """Altura em que a fila encosta: o tampo ou o chão. Cada trecho fica um fio acima do anterior, para um papel não atravessar o outro."""
    x, z = P[:, 0], P[:, 2]; return np.where((x > -1.15) & (x < 1.85) & (z > -1.71) & (z < -0.49), Y6 + 0.002, 0.0) + 0.00025 * np.arange(len(P))


def frente6(P):
    """Quem já caiu da mesa não volta para dentro dela."""
    m = (P[:, 1] < Y6 - 0.004) & (P[:, 2] < -0.462) & (P[:, 2] > -0.80) & (abs(P[:, 0] - 0.35) < 1.5); P[m, 2] = -0.462


@plano("posse-6", *POSSE["a"])
def posse6a(_):
    """A pasta da Saúde, de perto. No meio da fala, a fila começa a cair de dentro dela."""
    sc, info = abrir("posse6"); luz_do_ministerio(sc); pasta = Segura(sc, "pasta_f", (0.0, 1.17, 0.35), 0.23, "lados", recuo=0.110); gente = turma(sc, [("augusto", 0.35, -1.88, 0.0, pasta, 0.0), ("helena", -0.92, -1.94, 0.34, Abraca(sc), 0.4), *POSSE6]); cam = camera(sc, 34, 2.0); ao_longo(Objeto(sc, "caneta_f", 1.0, CARGOS), (2.12, 0.02, -1.62), (0.05, 1.0, 0.03), giro=0.5); papel = Confete(sc, 150, (-2.0, 2.8, 0.0, 2.7, -3.0, -0.4), 5, FESTA, luz_=0.03); diz = [("augusto", gravada("filme-posse-6.n1", 0.5))]
    luz(sc, "area", (0.9, 1.6, 0.04), 15, "#fff1dc", (0.35, 1.1, -1.46), 0.5); v, sai0 = 1.5, 1.98; boca = lambda t: np.array([0.35, 1.17 - 0.172 + 0.006 * math.sin(COMPASSO * t), -1.53])
    fila = Fita(sc, Fio([boca(0) - np.array([0, 0.01, 0]), boca(0)], 60, 60 * SENHA[1], *POSSE["a"], lambda t: {-1: boca(t)}, piso6, r=0.001, freia=1.2, atrito=0.25, dobra=0.6, antes=0.2, sai=lambda t: v * max(0.0, t - sai0), solido=frente6, leva=lambda P, t: np.tile([0, 0, v * 1.06], (len(P), 1))), "senhas_f", SENHA[0], CARGOS)

    def q(t):
        s, k = suave(t, 0.10, 1.10), suave(t, 0.95, 2.05); cai = suave(t, 1.95, 2.9); animar(gente, t, mix((0.6, 1.4, -0.4), (0.12, 1.60, 3.2), k), 0.03, vozes=diz); papel.em(t); fila.em(t); a = gente[0][0]
        p = mix(mix((0.66, 1.26, -0.82), (0.52, 1.30, -0.66), s), (0.10, 1.66, 1.56), k) + na_mao(t, 0.5); enquadrar(cam, p, mix(mix((0.36, 1.150, -1.52), (0.35, 1.17, -1.52), s), mix((0.33, 1.36, -1.71), (0.33, 1.27, -1.46), cai), k), mix((0.35, 1.16, -1.49), olho(a), suave(t, 1.2, 1.8)), 31 + 12 * k)
    rostos_livres(q, papel, gente, 2.9, (0.10, 1.66, 1.56)); return sc, q


@plano("posse-6", *POSSE["b"], True, fixa=True)
def posse6b(av):
    """Assina com a caneta do tamanho de um remo enquanto a fila passa na frente. A Fazenda aperta o cofre."""
    sc, info = abrir("posse6"); luz_do_ministerio(sc); a = Ator(sc, av, 0.35, -1.82, 0.0); aperta = lambda t: pulso(t, 5.95, 6.25, 6.75, 7.3); pasta = Segura(sc, "pasta_f", (0.0, 1.12, 0.35), 0.23, "lados", recuo=0.110)
    gente = turma(sc, [("augusto", 1.26, -1.96, -0.30, pasta, 0.0), ("helena", -0.74, -1.88, 0.42, Abraca(sc, aperta), 0.4), ("goncalo", 2.08, -2.42, -0.42, "palmas", 0.1), ("celia", -0.46, -2.60, 0.10, "palmas", 0.6), ("toninho", 0.86, -2.64, -0.06, "palmas", 0.5), ("fig_servidor", -1.62, -2.54, 0.30, "palmas", 0.7)]); cam = camera(sc, 34, 2.0); cn = Objeto(sc, "caneta_f", 1.0, CARGOS); tinta = Assinatura(sc, MESA6 + np.array([0.0, 0.0, -0.105]), 0.165)
    sem_luz("toninho", "l.002"); luz(sc, "area", (0.0, 2.4, 0.5), 30, "#fff1dc", (0.2, 1.2, -1.4), 0.8); diz = [("augusto", gravada("filme-posse-6.n1", 0.5)), ("helena", gravada("filme-posse-6.n2", 5.85))]; g = gente[0][0]; b = frente(g, 0, 1.12 - 0.172, 0.35); y = Y6 + 0.003
    chao = curva([(b[0], b[2] + 0.13), (1.06, -1.27), (0.90, -1.00), (0.58, -0.855), (0.20, -0.815), (-0.20, -0.805), (-0.50, -0.705), (-0.60, -0.46)], 120); desce = [(b[0] * (1 - u) + chao[0][0] * u, b[1] + (y - b[1]) * (1 - (1 - u) ** 2) ** 0.8, b[2] * (1 - u) + chao[0][1] * u) for u in np.linspace(0, 1, 12)[:-1]]
    fila = Fita(sc, Esteira([*desce, *[(x, y, z) for x, z in chao], (-0.612, y - 0.02, -0.445), (-0.618, 0.55, -0.435), (-0.622, 0.02, -0.430)], SENHA[1], 0.85, 16 * SENHA[1], 0.004), "senhas_f", SENHA[0], CARGOS, vira(g, (1, 0, 0)))
    animar(gente, 5.7, MESA6, 0.0, vozes=diz)   # quem joga olha para a Helena antes de ela se mexer no quadro: assim dá para filmar a partir de qualquer quadro

    def q(t):
        k = lim((t - 3.55) / 2.05); fim = suave(t, 5.62, 6.10); tinta.em(k); pt = tinta.ponto(k) + np.array([0, 0.004 * abs(math.sin(9 * t)) * (0 < k < 1), 0]); pt = mix(pt, MESA6 + np.array([-0.12, 0.17, -0.12]), fim); rema = (1 - fim) * (0 < k < 1)
        a.limpo(); a.gesto("Parado", t); a.lugar(0.35 + 0.030 * math.sin(9 * t) * rema, -1.82, 0.0); inc = 1 - 0.75 * fim; a.girar("spine_01", (1, 0, 0), 9 * inc); a.girar("spine_03", (1, 0, 0), 8 * inc); a.girar("spine_02", (0, 0, 1), 3 * math.sin(9 * t) * rema); a.fk(); empunha(a, cn, pt, RUMO6 + np.array([0.05 * math.sin(9 * t) * rema, 0, 0]), (0.40, 0.60), raio=0.032); a.fk()
        a.olhar(mix(pt, olho(gente[1][0]) if t > 5.7 else (0.3, 1.0, -0.8), fim), 0.92, 46, 46); a.rosto(sorriso=0.25 + 0.55 * fim, sobrancelha_surpresa=0.55 * suave(t, 6.3, 6.7), boca_m=0.35 * (1 - fim)); a.aplicar(t)
        animar(gente, t, pt if t < 5.65 else olho(a), 0.0, vozes=diz); fila.em(t); s = suave(t, 4.0, 5.6); enquadrar(cam, mix((0.62, 1.98, 0.58), (0.06, 1.92, 1.14), s) + na_mao(t, 0.3), mix((0.34, 1.20, -1.36), (0.10, 1.20, -1.52), s), mix(MESA6, mix(pt, olho(a), suave(t, 5.5, 6.0)), s), 39 + 2 * s)
    q.quem = (a, cn, tinta.o); return sc, q


@plano("posse-6", *POSSE["c"], True, fixa=True)
def posse6c(av):
    """A pasta no alto, com a fila pendurada; a caneta vai no ombro, como quem parte para a missão."""
    sc, info = abrir("posse6"); luz_do_ministerio(sc); a = Ator(sc, av, 0.18, -1.82, 0.0); aperta = lambda t: pulso(t, 7.5, 7.9, 8.8, 9.3); gente = turma(sc, [("helena", -1.10, -1.93, 0.36, Abraca(sc, aperta), 0.4), ("augusto", 1.20, -1.93, -0.26, "palmas", 0.0), ("goncalo", 1.98, -2.06, -0.42, "palmas", 0.1), ("celia", -0.86, -2.62, 0.14, "palmas", 0.6), ("toninho", 0.90, -2.64, -0.06, "palmas", 0.5), ("fig_servidor", -1.72, -2.58, 0.30, "braços", 0.7), ("fig_servidora", 1.62, -2.70, -0.20, "palmas", 0.2)])
    sem_luz("toninho", "l.002"); cam = camera(sc, 35, 2.2); cn, pasta = Objeto(sc, "caneta_f", 1.0, CARGOS), Objeto(sc, "pasta_f", 1.0, CARGOS); tinta = Assinatura(sc, MESA6 + np.array([0.0, 0.0, -0.105]), 0.165); tinta.em(1.0); papel = Confete(sc, 480, (-2.0, 2.8, 0.0, 3.2, -3.0, 0.5), 8, FESTA, luz_=0.04); diz = [("helena", gravada("filme-posse-6.n2", 5.85))]; de, ate = POSSE["c"]

    def pose(t):
        """Corpo, caneta no ombro e pasta erguida; devolve de onde sai a fila."""
        k = suave(t, 6.62, 7.16); u = 0.5 + 0.5 * math.sin(COMPASSO * (t - 7.3)); a.limpo(); a.gesto("Parado", t); a.gesto("Aceno", t, k, "braço_r"); a.gesto("Aceno2", t, k * 0.40 * u, "braço_r"); a.girar("spine_02", (0, 0, 1), 3 * math.sin(COMPASSO / 2 * t)); a.girar("neck_01", (1, 0, 0), -3); a.fk()
        o = a.no_mundo(a.T[a.i["upperarm_l"]]) + np.array([-0.015, 0.105, 0.0]); m = frente(a, 0.225, 1.06 + 0.012 * u, 0.265); e = o - m; e = e / np.linalg.norm(e); ao_longo(cn, m - 0.30 * e, e, giro=0.4); agarra_em(a, "l", m, e, 0.032); a.fechar_mao("r", 0.62); ve = pulso(t, 7.9, 8.2, 9.2, 9.5); a.rosto(sorriso=1.0 - 0.25 * ve, boca_aberta=(0.24 + 0.14 * u) * (1 - 0.6 * ve), sobrancelha_surpresa=0.35 + 0.4 * ve); a.olhar(mix((0.45, 1.66, 2.6), (-0.95, 1.35, -1.3), 0.8 * ve), 0.85); a.fk()
        return preso(pasta, palma(a, "r") + np.array([0.0, 0.0, 0.052]), (0.03, -0.120, 0.0), 0.08, -0.05, 0.10 * math.sin(COMPASSO * t))((-0.150, -0.172, 0.0))
    b0 = pose(de); fila = Fita(sc, Fio([(b0[0] - 0.10, Y6 + 0.01, b0[2] + 0.62), (b0[0] - 0.02, Y6 + 0.01, b0[2] + 0.10), b0], 50, 50 * SENHA[1], de, ate, lambda t: {-1: pose(t)}, piso6, r=0.001, freia=1.4, atrito=0.05, dobra=0.5, antes=1.2, solido=frente6), "senhas_f", SENHA[0], CARGOS)

    def q(t):
        pose(t); a.aplicar(t); a.fk(); animar(gente, t, olho(a), 0.05, 0.6, diz); papel.em(t); fila.em(t); enquadrar(cam, mix((-0.42, 1.58, 1.29), (-0.10, 1.66, 2.00), suave(t, 6.6, 9.6)) + na_mao(t, 0.8), mix((0.0, 1.49, -1.72), (0.10, 1.47, -1.72), suave(t, 6.6, 9.2)), (0.18, 1.45, -1.72), 39)
    q.quem = (a, pasta, cn, fila.o); return sc, q


DANCA6 = (("goncalo", -1.04, -0.28, 0.30, "dança", 0.4), ("helena", 1.06, -0.40, -0.28, "palmas", 0.1), ("augusto", -0.48, -1.12, 0.05, "dança", 0.9), ("celia", 1.78, -0.98, -0.36, "palmas", 0.3), ("fig_servidora", -1.66, -1.16, 0.34, "palmas", 0.6))
CORTINA6 = (0.35, -2.56, 2.293, 0.875)                                              # x, z, altura do varão e tamanho


def luz_da_gala(sc):
    tirar("S"); apagar(0.40); luz(sc, "foco", (-3.0, 2.72, 3.3), 450, "#ffdca6", (0, 1.1, 0), 0.35, 56); luz(sc, "area", (3.2, 2.6, 3.2), 84, "#ffd9b0", (0.5, 1.1, 0), 1.3); luz(sc, "foco", (3.4, 2.66, -2.5), 230, "#8fb0ff", (0, 1.3, -0.3), 0.25, 62); luz(sc, "foco", (-3.6, 2.66, -2.6), 230, "#ffc070", (0, 1.3, -0.3), 0.25, 62); luz(sc, "area", (-0.3, 2.78, 4.6), 125, "#ffeed8", (0.1, 1.2, 0.0), 1.8); luz(sc, "area", (0.35, 2.80, -1.5), 26, "#fff0d8", (0.35, 1.9, -2.5), (3.4, 0.4))
    for x, z in ((-1.95, -0.85), (2.20, -0.85)):                                # os lustres
        luz(sc, "ponto", (x, 2.18, z), 34, "#ffd9a0", tam=0.30)


def cortina_cai(o, t, quando):
    """A cortina despenca com varão e tudo: o pano que chega ao chão se amontoa. Devolve a altura do varão."""
    x, z, y0, e = CORTINA6; h = max(0.10, y0 - 4.9 * max(0.0, t - quando) ** 2); k = lim(h / y0); M = np.diag([e * (1 + 0.07 * (1 - k)), e * (1 + 2.8 * (1 - k) ** 1.6), e * k, 1.0]); M[:3, 3] = B((x, h, z + 0.05 * (1 - k))); o.matriz(M); return h


@plano("festa-6", *FESTA_["a"])
def festa6a(_):
    """O bolo veio de caminhão, com caminhão e tudo. Embaixo da cortina, dois sapatos."""
    sc, info = abrir("festa6"); luz_da_gala(sc); bpy.data.lights["l.001"].energy *= 0.14; X, Z = 0.35, -2.98; n = Ator(sc, "toninho", X, Z, -0.06); ch = Chapeu(sc, n, 1, -0.2); prato = Objeto(sc, "fatia_f", 0.86, CARGOS); pano = Objeto(sc, "cortina_f", 1.0, CARGOS); gente = turma(sc, [("fig_servidora", -1.06, -2.14, 0.30, "palmas", 0.6), ("helena", 1.86, -2.02, -0.60, "palmas", 0.1)]); cam = camera(sc, 34, 1.8); papel = Confete(sc, 200, (-3.6, 2.4, 0.0, 3.0, -2.4, 1.0), 6, FESTA, luz_=0.04); voz = gravada("filme-festa-6.n2", 4.12); T = 3.50
    luz(sc, "area", (-1.0, 1.9, 0.6), 26, "#ffe6c4", (-2.6, 1.1, -1.2), 0.6); luz(sc, "area", (0.9, 2.2, -0.2), 30, "#ffe6c4", (0.35, 1.3, -2.8), 0.6)

    def q(t):
        animar(gente, t, None, 0.06); pego = suave(t, 3.86, 4.08); masca = (1 - pego) * (0.5 + 0.5 * math.sin(2 * PI * 2.3 * t)); a, b, c, d = suave(t, 0.0, 1.5), suave(t, 1.35, 2.30), suave(t, 2.72, 3.42), suave(t, 3.45, 4.30); h = cortina_cai(pano, t, T)
        p = mix(mix(mix((-1.42, 1.02, -0.12), (-1.62, 1.04, 0.06), a), (-1.80, 1.62, 0.42), b), mix((0.02, 1.30, 0.72), (0.12, 1.46, -0.42), d), c) + na_mao(t, 0.4)
        n.limpo(); n.gesto("Marmita", t); n.girar("spine_02", (0, 0, 1), 3.0 * math.sin(2 * PI * 0.55 * t) * (1 - pego)); n.girar("neck_01", (1, 0, 0), 8 * pego); n.fk(); n.olhar(mix((0.5, 0.9, -2.2), p, pego), 0.92); n.rosto(boca_m=0.55 * (1 - masca) * (1 - pego), boca_aberta=0.20 * masca, sorriso=0.35 + 0.40 * suave(t, 4.28, 4.55) * (1 - 0.6 * (voz.falando(t) if voz else 0)), olhos_abertos=0.75 * pego, sobrancelha_surpresa=0.85 * pego)
        if voz:
            n.fala(voz, t)
        n.aplicar(t, 0.45 * (1 - pego), 1 - pego); ch.em(); n.fk(); prato.em((palma(n, "l") + palma(n, "r")) / 2 + vira(n, (0.0, 0.040, 0.130)), n.ry); papel.em(t)
        alvo = mix(mix(mix((-2.16, 1.02, -1.10), (-2.50, 1.05, -1.12), a), (-2.72, 1.26, -1.22), b), mix((0.33, 1.02, -2.60), (0.34, 1.30, -2.85), d), c); enquadrar(cam, p, alvo, mix(mix((-2.2, 0.95, -1.0), (-2.65, 1.25, -1.0), b), mix((X, 1.0, CORTINA6[1]), (X, 1.4, Z + 0.1), suave(t, 3.6, 3.9)), c), 34 + 2 * c)
    lente_livre(sc, q, papel, 5.8)
    return sc, q


@plano("festa-6", *FESTA_["b"], True, fixa=True)
def festa6b(av):
    """Dos sapatos para o salão: a cortina virou capa."""
    sc, info = abrir("festa6"); luz_da_gala(sc); a = Ator(sc, av, 0.0, 0.32, 0.05); sem_luz(f"cabelo_{av}", "filme.002", "filme.003", "l.001", "l.002"); gente = turma(sc, [*DANCA6, ("toninho", 0.62, -1.18, -0.12, Veste(sc, "braços", "capa_f", (0.0, 0.0, 0.0), "neck_01"), 0.7, 1)]); cam = camera(sc, 36, 2.2); papel = Confete(sc, 520, (-3.0, 3.0, 0.0, 3.0, -1.6, 2.2), 7, FESTA, luz_=0.05); diz = [("goncalo", gravada("filme-festa-6.n3", 7.7 - ANTES))]

    def q(t):
        t = t - ANTES; dancando(a, t, 0.0, 0.32, 0.05); animar(gente, t, None, 0.07, vozes=diz); papel.em(t); k = suave(t, 4.95, 6.3); enquadrar(cam, mix((0.72, 0.42, 2.70), (0.24, 1.58, 3.92), k) + na_mao(t, 1.0), mix((0.02, 0.30, 0.20), (-0.02, 1.34, -0.1), k), (0, 1.2, 0.35), 37)
    q.quem = (a,); return sc, q


class NaFrente:
    """A base aliada sai na frente: entra no primeiro plano da foto e faz joinha. `chega`: instante em que para."""

    def __init__(s, chega, de=(2.45, 1.90), ate=(1.00, 1.92)):
        s.c, s.de, s.ate = chega, np.array(de), np.array(ate)

    def antes(s, a, t, f):
        k = suave(t, s.c - 0.75, s.c); x, z = mix(s.de, s.ate, k); a.lugar(x, z, -0.30, 0.030 * abs(math.sin(14 * t)) * (1 - k)); a.limpo(); a.gesto("Parado", t + f); a.girar("spine_01", (0, 1, 0), 7); a.girar("spine_02", (0, 0, 1), -6 - 1.5 * math.sin(COMPASSO / 2 * t)); a.girar("neck_01", (0, 0, 1), -5 + 2 * math.sin(COMPASSO / 2 * t)); a.fk()
        j = suave(t, s.c - 0.35, s.c + 0.05); a.mao("r", frente(a, -0.235, 1.22 + 0.10 * j, 0.300), vira(a, (-1, -0.8, -0.2)), j, vira(a, (0.95, 0.20, 0.20)), vira(a, (0.20, 0.0, -1))); a.fechar_mao("r", -1.0 * j); polegar(a, "r", vira(a, (0.10, 1.0, 0.12))) if j > 0.5 else None; a.rosto(sorriso=1.0, sobrancelha_surpresa=0.45)


FOTO6 = (("augusto", -0.72, 0.34, 0.12, "palmas", 0.4), ("helena", 0.70, 0.36, -0.12, "palmas", 0.1), ("toninho", -1.42, 0.06, 0.24, "BANDEJA", 0.7, 1), ("celia", -2.08, -0.10, 0.34, "palmas", 0.3), ("fig_servidora", 0.42, -0.80, -0.05, "palmas", 0.6), ("fig_servidor", -0.40, -0.78, 0.05, "palmas", 0.2))


@plano("festa-6", *FESTA_["c"], True, fixa=True, foto=FESTA_["foto"])
def festa6c(av):
    """Foto! A base aliada sai na frente. Literalmente."""
    sc, info = abrir("festa6"); luz_da_gala(sc); a = Ator(sc, av, 0.0, 0.62, 0.0); sem_luz(f"cabelo_{av}", "filme.002", "filme.003", "l.001", "l.002"); capa = Objeto(sc, "capa_f", 1.0, CARGOS); gente = turma(sc, [(*g[:4], Leva(sc, "fatia_f", d=(0.0, 0.040, 0.100), esc=0.86) if g[4] == "BANDEJA" else g[4], *g[5:]) for g in FOTO6] + [("goncalo", 1.00, 1.92, -0.30, NaFrente(8.45), 0.2)]); cam = camera(sc, 34, 5.0); papel = Confete(sc, 400, (-3.0, 3.0, 0.0, 3.0, -1.6, 1.6), 9, FESTA, luz_=0.05); diz = [("goncalo", gravada("filme-festa-6.n3", 7.7 - ANTES))]; quem = {g[0].nome: g[0] for g in gente}

    def q(t):
        t = t - ANTES; p = np.array([0.0, 1.50, 4.45]); animar(gente, t, p, 0.05, 0.95, diz); posando(a, t, p, quem["helena"], quem["augusto"]); n = quem["toninho"]; n.fk(); capa.em(n.no_mundo(n.T[n.i["neck_01"]]), n.ry); papel.em(t); enquadrar(cam, p + na_mao(t, 0.5), (0.0, 1.20, 0.0), (0, 1.4, 0.9), 34)
    q.quem = (a,); rostos_livres(q, papel, gente, FESTA_["foto"] - 1 / 24, (0.0, 1.50, 4.45), (-0.06, 1.77, 0.83), ANTES); return sc, q


# ───────────────────────── fase 7: Presidência ─────────────────────────
VIDRO = np.array([0.25, 1.50, 1.55]); Q7 = 0.26                                    # meio do painel de vidro; quem joga fica atrás dele


def vidro(sc):
    """O painel em que o compromisso é assinado: o vidro deixa passar tudo, e as faixas claras do desenho viram um reflexo fraco por cima."""
    m, v = Objeto(sc, "painel_g", 1.0, CARGOS), Objeto(sc, "vidro_g", 1.0, CARGOS); m.em(VIDRO); v.em(VIDRO + np.array([0.0, 0.035, 0.0]))
    for ob in v.o:
        ob.visible_shadow = False
        for f in ob.material_slots:
            x = f.material = f.material.copy(); nt = x.node_tree; img = next(n for n in nt.nodes if n.type == "TEX_IMAGE"); sai = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); k = nt.nodes.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = 0.80; t, e, mi = (nt.nodes.new(n) for n in ("ShaderNodeBsdfTransparent", "ShaderNodeEmission", "ShaderNodeMixShader"))
            e.inputs[0].default_value = (0.80, 0.90, 1.0, 1); e.inputs[1].default_value = 0.9; nt.links.new(img.outputs[0], k.inputs[0]); nt.links.new(k.outputs[0], mi.inputs[0]); nt.links.new(t.outputs[0], mi.inputs[1]); nt.links.new(e.outputs[0], mi.inputs[2]); nt.links.new(mi.outputs[0], sai.inputs[0])
    return m, v


class NoVidro(Assinatura):
    """Assinatura grande num painel em pé, lida por quem está na frente: letras em laço e um traço por baixo para arrematar."""

    LETRAS = ((0.02, -0.2), (0.10, 1.25), (0.175, 0.95), (0.09, -0.2), (0.045, -0.95), (0.12, -1.0), (0.215, 0.1), (0.275, 0.55), (0.245, -0.35), (0.305, -0.5), (0.375, 0.35), (0.355, -0.45), (0.43, -0.5), (0.525, 0.85), (0.485, 1.10), (0.465, -0.35), (0.54, -0.5), (0.615, 0.30), (0.595, -0.42), (0.67, -0.46), (0.75, 0.24), (0.735, -0.40), (0.84, -0.36), (0.98, 0.18), (1.055, -0.25), (0.80, -1.12), (0.42, -1.38), (0.06, -1.16))

    def __init__(s, sc, x0=0.14, y=1.175, z=1.546, larg=0.86, cor="#ffd21f", n=420, grosso=0.0062):
        Papel.__init__(s, sc, "tinta", n, [cor], 0.9, 2); L = curva([(x0 + larg * a, y + 0.098 * b) for a, b in s.LETRAS], n); s.L = np.stack([L[:, 0], L[:, 1], np.full(n + 1, z)], 1); s.w = grosso
        next(k for k in s.mats[0].node_tree.nodes if k.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (0, 0, 0, 1)      # só cor própria: tinta no vidro não faz sombra nela mesma

    def em(s, k):
        d = s.L[1:] - s.L[:-1]; p = (s.L[1:] + s.L[:-1]) / 2; vivo = (np.arange(s.n) < lim(k) * s.n)[:, None]; u = d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); v = np.stack([-u[:, 1], u[:, 0], u[:, 2] * 0], 1); s.por(p, (d * 0.5 + u * 0.0022) * vivo, v * s.w * vivo)


def lanca(a, o, ponta, cauda, dr, dl, raio=0.040, fecha=0.72):
    """Caneta comprida como uma lança: a mão direita atrás, ao lado do quadril, e a esquerda na frente, por baixo. `dr`, `dl`: distância da ponta até cada mão."""
    e = np.asarray(cauda, float) - np.asarray(ponta, float); e = e / np.linalg.norm(e); ao_longo(o, ponta, e, giro=0.5)
    for l, k, d, n, polo in (("r", dr, (0.10, -0.95, 0.28), (1.0, 0.0, 0.0), (-0.75, -0.10, -0.80)), ("l", dl, (-0.90, 0.10, 0.42), (0.0, 1.0, 0.0), (0.75, -0.90, 0.0))):
        d = vira(a, d); d = d - (d @ e) * e; d = d / np.linalg.norm(d); n = vira(a, n); n = n - (n @ e) * e - (n @ d) * d; n = n / np.linalg.norm(n); a.mao(l, np.asarray(ponta) + e * k - 0.090 * d - (0.018 + raio) * n, vira(a, polo), 1.0, d, n); a.fechar_mao(l, -fecha)
    return e


def anda(a, s, rumo, passo=0.46, alto_=0.11, peso=1.0):
    """Pernas de quem anda em linha reta: `s` é a distância já andada, `rumo` a direção no mundo. O pé que está no chão não escorrega."""
    r = np.asarray(rumo, float); lado = np.array([r[2], 0.0, -r[0]])                # à esquerda de quem vai para `rumo`
    for l, q, f in (("l", 1, 0.0), ("r", -1, 0.5)):
        u = s / (2 * passo) + f; w = u - math.floor(u); y = a.no_mundo(a.T[a.i[f"foot_{l}"]])[1]
        if w < 0.5:
            d, h = passo * (0.5 - 2 * w), 0.0
        else:
            k = (w - 0.5) / 0.5; d, h = passo * (-0.5 + k * k * (3 - 2 * k)), alto_ * math.sin(PI * k)
        a.pe(l, a.pos * (1, 0, 1) + r * d + lado * q * 0.105 + np.array([0, y - a.pos[1] + h, 0]), r + np.array([0, 0.15, 0]), peso)
    return a


GAVETAS = (("gaveta_como", 1.010), ("gaveta_quanto", 0.647), ("gaveta_quem", 0.284))


class Empurra:
    """O Cláudio chega empurrando o arquivo de perguntas do telejornal e para ao lado de quem joga. `abre`: quando cada gaveta dispara, de cima para baixo."""

    def __init__(s, sc, de, ate, z, t0, t1, abre=(99, 99, 99), giro=-0.10):
        s.a = Objeto(sc, "arquivo_g", 1.0, CARGOS); s.g = [Objeto(sc, n, 1.0, CARGOS) for n, _ in GAVETAS]; s.de, s.ate, s.z, s.t, s.abre, s.giro = de, ate, z, (t0, t1), abre, giro

    def antes(s, a, t, f):
        t0, t1 = s.t; k = lim((t - t0) / (t1 - t0)); k = 1 - (1 - k) ** 1.7; x = s.de + (s.ate - s.de) * k; anda_ = abs(x - s.de); vira_ = suave(t, t1 - 0.10, t1 + 0.40); s.x = x; s.k = vira_; ry = -PI / 2 + (PI / 2 - 0.30) * vira_; a.lugar(x + 0.62 + 0.02 * vira_, s.z - 0.02, ry, 0.016 * abs(math.sin(PI * anda_ / 0.46)) * (1 - vira_)); a.limpo(); a.gesto("Parado", t + f); a.girar("spine_01", (1, 0, 0), 9 * (1 - vira_)); a.girar("spine_02", (0, 0, 1), 1.5 * math.sin(COMPASSO / 2 * t)); a.girar("neck_01", (0, 0, 1), 3 * math.sin(COMPASSO / 2 * t + 1) * vira_); a.fk()
        if vira_ < 1:
            anda(a, anda_, (-1.0, 0.0, 0.0), peso=1 - vira_)
        a.rosto(sorriso=0.45, sobrancelha_surpresa=0.35 * vira_)

    def depois(s, a, t):
        c, q = math.cos(s.giro), math.sin(s.giro); treme = 0.012 * sum(math.exp(-9 * (t - b)) * math.sin(60 * (t - b)) for b in s.abre if t > b); p = np.array([s.x, 0.0, s.z + treme]); s.a.em(p, s.giro)
        for o, (n, y), b in zip(s.g, GAVETAS, s.abre):
            u = max(0.0, t - b); d = 0.254 + 0.36 * (1 - math.exp(-10 * u) * math.cos(15 * u)); o.em(p + np.array([q * d, y, c * d]), s.giro)


class Fichas(Papel):
    """Fichas de pergunta que saltam de cada gaveta quando ela dispara. `bocas`: (instante, ponto de onde saem)."""

    def __init__(s, sc, bocas, cada=16, semente=4):
        super().__init__(sc, "ficha", cada * len(bocas), ["#fbf6e6", "#fffdf4", "#ffe9a8"], 0.03, semente); g = s.g; n = s.n; s.t0 = np.repeat([b[0] for b in bocas], cada) + g.uniform(0, 0.10, n); s.p0 = np.repeat([b[1] for b in bocas], cada, 0) + g.uniform((-0.18, 0, -0.10), (0.18, 0.02, 0.10), (n, 3)); s.v = np.stack([g.normal(0, 0.55, n), g.uniform(1.7, 3.3, n), g.uniform(0.15, 1.25, n)], 1); s.w = g.uniform(2, 7, (n, 2)) * g.choice([-1, 1], (n, 2)); s.f = g.random((n, 2)) * 6.28

    def em(s, t):
        u = np.maximum(t - s.t0, 0.0); q = (1 - np.exp(-1.9 * u)) / 1.9; P = s.p0 + s.v * q[:, None]; P[:, 1] -= 9.8 / 1.9 * (u - q); chao = P[:, 1] < 0.012; P[chao, 1] = 0.012 + 0.0006 * np.arange(s.n)[chao]; a, b = np.where(chao, s.f[:, 0], s.w[:, 0] * u + s.f[:, 0]), np.where(chao, PI / 2, s.w[:, 1] * u + s.f[:, 1]); vivo = (t > s.t0)[:, None]
        U = np.stack([np.cos(a), 0 * a, np.sin(a)], 1) * 0.062; V = np.stack([-np.sin(a) * np.sin(b), np.cos(b), np.cos(a) * np.sin(b)], 1) * 0.040; s.por(P, U * vivo, V * vivo)


def luz_do_comite(sc):
    tirar("S", "x_luxo"); apagar(0.42); luz(sc, "area", (-2.0, 2.55, 3.0), 120, "#ffeed4", (0.1, 1.3, 0.2), 1.3); luz(sc, "area", (2.9, 2.5, 2.7), 62, "#dbe6ff", (0.4, 1.3, 0.1), 1.2); luz(sc, "foco", (2.6, 2.72, -2.9), 210, "#ffd59a", (0.2, 1.5, 0.2), 0.2, 62); luz(sc, "foco", (-2.8, 2.72, -2.9), 170, "#9fc0ff", (0.2, 1.5, 0.2), 0.2, 62); luz(sc, "area", (0.35, 2.76, -1.7), 46, "#fff2dc", (0.35, 1.9, -3.2), (3.6, 0.4)); luz(sc, "area", (0.2, 2.05, 0.2), 30, "#fff0dc", (0.2, 2.9, 0.2), 2.4)


TORCIDA7 = (("celia", 0.72, -1.80, -0.04, "palmas", 0.6), ("toninho", 1.42, -1.86, -0.12, "braços", 0.5), ("fig_rapaz", 2.12, -1.72, -0.24, "palmas", 0.2), ("fig_moca", 0.08, -1.92, 0.04, "braços", 0.8), ("fig_senhora", -0.58, -1.88, 0.10, "palmas", 0.35))


class Placa:
    """A Vivian mostra a promessa sem fonte e joga para fora, por cima da câmera. `vira_`, `joga`: instantes."""

    def __init__(s, sc, gira_=1.86, joga=3.10):
        s.o = Objeto(sc, "placa_g", 1.0, CARGOS); s.g, s.j = gira_, joga; s.olha = None; s.voo = np.zeros(3)

    def antes(s, a, t, f):
        j = s.j; atras, solta = pulso(t, j - 0.17, j - 0.06, j - 0.05, j + 0.03), suave(t, j - 0.05, j + 0.05); a.limpo(); a.gesto("Parado", t + f); e = pulso(t, 0.30, 0.62, 1.62, 2.05); a.gesto("Torcida", t, 0.95 * e, "braço_r"); a.girar("spine_02", (0, 0, 1), 2.0 * math.sin(COMPASSO / 2 * t) - 5 * atras); a.girar("spine_02", (0, 1, 0), 16 * atras - 14 * solta); a.girar("neck_01", (0, 0, 1), 4 * math.sin(COMPASSO / 2 * t + 0.5)); a.fk()
        q = mix(mix((0.50, 1.02 + 0.012 * math.sin(COMPASSO * t), 0.31), (0.50, 1.46, -0.04), atras), (0.34, 1.50, 0.62), solta); s.p = frente(a, *q); s.r = -0.55 * atras + 0.75 * solta; rumo = vira(a, (0.0, math.cos(s.r), math.sin(s.r))); agarra_em(a, "l", s.p, rumo, 0.0135); a.rosto(sorriso=0.85, sobrancelha_surpresa=0.25 + 0.45 * suave(t, s.g, s.g + 0.4))
        aponta = suave(t, s.g + 0.10, s.g + 0.42) * (1 - atras) * (1 - solta); a.mao("r", frente(a, -0.02, 1.13, 0.335), vira(a, (-1, -0.8, 0.1)), aponta, vira(a, (0.96, 0.22, 0.12)), vira(a, (0.0, -0.25, 1.0)))

    def depois(s, a, t):
        g = PI * (1 - suave(t, s.g, s.g + 0.30)); u = t - s.j
        if u < 0:
            s.o.em(s.p, a.ry * 0.5 + g, s.r); s.v = s.p.copy(); s.voo = np.zeros(3)
        else:
            k = u / 0.235; p0 = getattr(s, "v", s.p); p = mix(p0, (0.16, 0.98, 3.02), k) + np.array([0, 0.30 * k * (1 - k), 0]); s.voo = p - p0; s.o.em(p, 0.35 * k, 0.75 - 0.70 * k, 1.1 * k * (1 - 0.6 * k))


@plano("posse-7", *POSSE["a"])
def posse7a(_):
    """No ar! A Vivian mostra uma promessa sem fonte e joga para fora."""
    sc, info = abrir("posse7"); luz_do_comite(sc); placa = Placa(sc); gente = turma(sc, [("vivian", -0.98, 0.42, 0.16, placa, 0.0), *TORCIDA7]); cam = camera(sc, 36, 2.2); aceso, apagado = Objeto(sc, "noar_aceso", 1.0, CARGOS), Objeto(sc, "noar_apagado", 1.0, CARGOS); n = (-0.66, 2.20, 0.30)
    aceso.em(n); apagado.em(n); papel = Confete(sc, 170, (-2.4, 2.8, 0.0, 2.7, -3.0, 0.2), 5, FESTA, luz_=0.03); diz = [("vivian", gravada("filme-posse-7.n1", 0.5))]; sem_luz("toninho", "filme.002"); cheia = luz(sc, "area", (-0.3, 1.75, 2.6), 26, "#fff0dc", (-0.9, 1.4, 0.4), 0.6); coladas = luz_colada(sc, "placa_g", "filme", "filme.001", cheia.name); verm = luz(sc, "area", (-0.66, 2.16, 0.42), 1.0, "#ff3a34", (-0.8, 1.2, 1.2), (0.6, 0.2))

    def q(t):
        on = t >= 0.46; aceso.some(not on); apagado.some(on); verm.data.energy = 26.0 if on else 0.0; k = suave(t, 0.62, 1.72); p = mix((-0.30, 1.86, 1.62), (0.06, 1.45, 3.02), k) + na_mao(t, 0.5); placa.olha = p; animar(gente, t, p, 0.05, vozes=diz); papel.em(t); [setattr(o, "location", p0 + B(placa.voo)) for o, p0 in coladas]
        enquadrar(cam, p, mix((-0.60, 2.17, 0.32), (0.02, 1.545, 0.3), k), mix(n, olho(gente[0][0]), k), 33 + 3 * k)
    rostos_livres(q, papel, gente, 2.9, (0.06, 1.45, 3.02)); return sc, q


@plano("posse-7", *POSSE["b"], True, fixa=True)
def posse7b(av):
    """O compromisso é transparente: quem se candidata assina no vidro, de frente para todo mundo, com uma caneta que mais parece uma lança."""
    sc, info = abrir("posse7"); luz_do_comite(sc); tirar("faixa_lancamento"); a = Ator(sc, av, -0.40, Q7, 0.2); chega = Empurra(sc, 3.55, 1.12, 0.02, 4.55, 5.95); gente = turma(sc, [("claudio", 4.2, 0.0, -1.5, chega, 0.0), ("vivian", -1.34, 0.12, 0.42, "palmas", 0.0), *TORCIDA7[:2], ("fig_rapaz", 3.05, -1.62, -0.36, "palmas", 0.2), *TORCIDA7[3:]]); cam = camera(sc, 34, 2.0); vidro(sc); cn = Objeto(sc, "caneta_g", 1.0, CARGOS); tinta = NoVidro(sc)
    diz = [("vivian", gravada("filme-posse-7.n1", 0.5)), ("claudio", gravada("filme-posse-7.n2", 5.85))]; sem_luz("toninho", "filme.002"); luz(sc, "area", (0.1, 2.3, 2.9), 34, "#fff0dc", (0.0, 1.3, 0.3), 0.8)

    def q(t):
        k = lim((t - 3.50) / 2.10); fim = suave(t, 5.66, 6.15); tinta.em(k); pt = tinta.ponto(k) - np.array([0, 0, 0.012]); pt = mix(pt, (0.62, 1.60, 0.98), fim); bx = -0.46 + 0.62 * suave(k, 0.0, 0.82) - 0.16 * suave(k, 0.80, 1.0); ry = math.atan2(pt[0] - bx, pt[2] - Q7) * 0.55 * (1 - 0.6 * fim); passo = math.sin(2 * PI * 6 * lim(k / 0.8)) * (k < 0.8) * (k > 0)
        a.limpo(); a.gesto("Parado", t); a.lugar(bx, Q7, ry, 0.010 * abs(passo)); a.girar("spine_01", (1, 0, 0), 7 * (1 - fim)); a.girar("spine_02", (0, 1, 0), 10 * (1 - fim) + 2.5 * passo); a.girar("spine_03", (0, 0, 1), 2.5 * passo); a.fk(); H = frente(a, -0.30, 1.03 + 0.04 * fim, 0.02); lanca(a, cn, pt, H, float(np.linalg.norm(H - pt)), 0.86); a.fk()
        a.olhar(mix(pt, (1.74, 1.62, 0.0), fim), 0.90, 50, 40); a.rosto(sorriso=0.40 + 0.40 * fim, boca_m=0.30 * (1 - fim) * (k > 0), sobrancelha_surpresa=0.45 * fim); a.aplicar(t); animar(gente, t, pt if t < 5.6 else olho(a), 0.03, vozes=diz)
        s = suave(t, 4.05, 5.45); enquadrar(cam, mix((-0.10, 1.40, 2.62), (0.27, 1.50, 4.30), s) + na_mao(t, 0.35), mix((0.28, 1.36, 1.2), (0.27, 1.45, 0.3), s), mix(pt, olho(a), suave(t, 4.1, 4.9)), 37 - s)
    q.quem = (a, cn, tinta.o); return sc, q


@plano("posse-7", *POSSE["c"], True, fixa=True)
def posse7c(av):
    """A caneta vira mastro, e as gavetas de perguntas começam a abrir sozinhas."""
    sc, info = abrir("posse7"); luz_do_comite(sc); a = Ator(sc, av, 0.0, Q7, 0.0); ab = (7.52, 8.06, 8.60); chega = Empurra(sc, 1.18, 1.18, 0.04, 0.0, 1.0, ab); gente = turma(sc, [("claudio", 1.8, 0.0, -0.3, chega, 0.0), ("vivian", -1.50, 0.06, 0.42, "palmas", 0.0), *TORCIDA7[:2], ("fig_rapaz", 3.05, -1.62, -0.36, "palmas", 0.2), *TORCIDA7[3:]]); cam = camera(sc, 35, 2.2); cn = Objeto(sc, "caneta_g", 1.0, CARGOS); pano = Pano(sc, "flamula_g", CARGOS, 0.72, 0.47, vira=True); papel = Confete(sc, 520, (-2.4, 2.8, 0.0, 3.0, -2.8, 2.2), 8, FESTA, luz_=0.04)
    fichas = Fichas(sc, [(b + 0.05, np.array([1.18 - 0.10 * 0.45, y + 0.10, 0.04 + 0.45])) for b, (_, y) in zip(ab, GAVETAS)]); diz = [("claudio", gravada("filme-posse-7.n2", 5.85))]; sem_luz(f"toninho cabelo_{av}", "filme.002"); sem_luz(f"cabelo_{av}", "filme.003"); luz(sc, "area", (0.1, 2.3, 3.2), 34, "#fff0dc", (0.0, 1.3, 0.3), 0.8)

    def q(t):
        u = math.sin(COMPASSO / 2 * (t - 7.04)); w = 0.5 + 0.5 * math.sin(COMPASSO * (t - 7.04)); ve = pulso(t, 7.62, 7.95, 9.0, 9.35); k = 0.30 + 0.17 * u; e = np.array([math.sin(k), -math.cos(k), 0.10]); e = e / np.linalg.norm(e); a.limpo(); a.gesto("Parado", t); a.lugar(0.0, Q7, 0.0, 0.022 * w); a.girar("spine_02", (0, 0, 1), -4 * u); a.girar("neck_01", (1, 0, 0), -3); a.fk(); m = frente(a, -0.245, 1.36, 0.27); pt = m - 1.12 * e; empunha(a, cn, pt, e, (1.12, 1.52), raio=0.038); a.fk()
        a.olhar(mix((0.40, 1.62, 3.9), (1.18, 1.0, 0.6), 0.9 * ve), 0.88, 50, 40); a.rosto(sorriso=1.0 - 0.35 * ve, boca_aberta=(0.24 + 0.14 * w) * (1 - 0.3 * ve), sobrancelha_surpresa=0.35 + 0.55 * ve); a.aplicar(t); pano.em(t, pt + 0.64 * e, -e, (-1.0, 0.0, 0.10)); animar(gente, t, olho(a), 0.05, 0.6, diz); papel.em(t); fichas.em(t)
        enquadrar(cam, mix((0.72, 1.46, 3.55), (0.40, 1.59, 4.08), suave(t, 6.6, 9.8)) + na_mao(t, 0.8), mix((0.42, 1.36, 0.0), (0.20, 1.46, -0.2), suave(t, 6.6, 9.4)), (0.1, 1.5, Q7), 38)
    q.quem = (a, cn, pano.o); return sc, q


PALCO = 0.62; URNA = np.array([1.05, PALCO + 0.40, -1.72]); BOLO_G = np.array([-1.45, 0.919, -1.66])


def luz_da_praca(sc, palco=False):
    """`palco`: a luz para quem está em cima dele; sem isso, para a pista na frente."""
    tirar("luzinhas_frente", "cidade"); ceu(sc, NOITE, 0.55); apagar(0.10, 1.0); luz(sc, "area", (-0.4, 3.0, -1.0), 90, "#fff0d8", (0.0, 2.0, -3.1), (3.4, 0.4))
    if palco:
        luz(sc, "foco", (-3.0, 4.4, 2.6), 520, "#ffe2b4", (-0.6, 1.6, -1.7), 0.25, 44); luz(sc, "foco", (3.4, 4.2, 2.2), 420, "#ffe6c8", (0.9, 1.6, -1.7), 0.25, 40); luz(sc, "foco", (3.0, 4.0, -3.4), 420, "#ffc878", (0.2, 1.7, -1.7), 0.15, 52); luz(sc, "foco", (-3.0, 3.8, -3.4), 360, "#8fb0ff", (-0.2, 1.7, -1.7), 0.15, 52); return
    luz(sc, "foco", (-3.2, 4.4, 4.6), 760, "#ffe2b4", (0.0, 1.2, 0.9), 0.3, 50); luz(sc, "area", (3.0, 3.2, 5.0), 190, "#ffe0bc", (0.2, 1.2, 0.9), 1.3); luz(sc, "foco", (3.4, 4.0, -2.4), 620, "#ffc070", (0.1, 1.3, 0.8), 0.2, 56); luz(sc, "foco", (-3.4, 4.0, -2.4), 520, "#8fb0ff", (0.0, 1.3, 0.8), 0.2, 56); luz(sc, "area", (0.0, 3.3, 5.8), 120, "#fff0dc", (0.0, 1.3, 0.8), 1.6)


@plano("festa-7", *FESTA_["a"])
def festa7a(_):
    """O bolo da carreira: sete andares, um por fase. Ele gira, e falta a fatia de cima a baixo. A tampa da urna está mastigando.
    A câmera sobe devagar e de longe: de perto e depressa, as faixas claras e escuras do bolo passavam pela tela como um pisca-pisca."""
    sc, info = abrir("festa7"); luz_da_praca(sc, True); bolo, urna, tampa, prato = (Objeto(sc, n, 1.0, CARGOS) for n in ("bolo_g", "urna_g", "tampa_g", "fatia_g")); X, Z = float(URNA[0]), float(URNA[2]) - 0.06; n = Ator(sc, "toninho", X, Z, -0.10, PALCO); ch = Chapeu(sc, n, 1, -0.2); creme = Creme(sc, n); cam = camera(sc, 32, 1.6); papel = Confete(sc, 260, (-3.4, 3.2, 0.5, 4.2, -3.0, 0.6), 6, FESTA, luz_=0.05); voz = gravada("filme-festa-7.n2", 4.12); T = 3.84; urna.em(URNA, -0.08)
    luz(sc, "area", (-0.6, 2.2, 0.4), 34, "#ffe9cc", (-1.45, 1.6, -1.66), 0.7); luz(sc, "area", (0.7, 2.3, 0.3), 30, "#ffe9cc", (X, 1.8, Z), 0.6)

    def q(t):
        sobe = suave(t, 0.0, 2.0); abre, gira_, vai = suave(t, 1.75, 2.35), suave(t, 1.98, 2.98), suave(t, 3.02, 3.58); perto = suave(t, 3.70, 4.02); u = max(0.0, t - T); pula = 1 - math.exp(-9.5 * u) * math.cos(12 * u) if t > T else 0.0; pego = suave(t, T, T + 0.16); masca = (1 - pego) * (0.5 + 0.5 * math.sin(2 * PI * 2.3 * t)); bolo.em(BOLO_G, 0.22 + (PI - 0.10) * gira_); papel.em(t)
        p = mix(mix(mix((-0.92, 1.50, 0.62), (-0.98, 1.96, 0.62), sobe), (-0.92, 1.72, 1.42), abre), mix((0.84, 1.62, 0.92), (0.90, 1.86, 0.30), perto), vai) + na_mao(t, 0.4); y = PALCO - 1.62 + 1.44 * pula; n.lugar(X, Z, -0.10, y); n.limpo(); n.gesto("Marmita", t); n.girar("spine_02", (0, 0, 1), 3.0 * math.sin(2 * PI * 0.55 * t) * pego); n.fk(); sai = suave(t, T + 0.12, T + 0.38); prato_na_mao(n, frente(n, -0.15 * sai, 1.16 + 0.05 * sai, 0.17 + 0.19 * sai)); n.fk(); n.olhar(p, 0.92); n.rosto(boca_m=0.0, boca_aberta=0.10 * (1 - pego), sorriso=0.30 + 0.60 * suave(t, 4.30, 4.75) * (1 - 0.5 * (voz.falando(t) if voz else 0)), olhos_abertos=0.75 * pego * (1 - 0.7 * suave(t, 4.4, 4.9)), sobrancelha_surpresa=0.85 * pego * (1 - 0.65 * suave(t, 4.4, 4.9)))
        if voz:
            n.fala(voz, t)
        n.aplicar(t, 0.0, pego); ch.em(); creme.em(); n.fk(); prato.em(frente(n, -0.15 * sai, 1.172 + 0.05 * sai, 0.17 + 0.19 * sai), n.ry - 0.80); prato.some(t < T + 0.07); tampa.em(URNA + np.array([0.0, 0.402, -0.270]), -0.08, -(0.03 + 0.10 * masca + 2.05 * min(1.12, pula)))
        alvo = mix(mix(mix((-1.45, 1.44, -1.61), (-1.45, 1.82, -1.62), sobe), (-1.36, 1.60, -1.66), abre), mix((X, 1.42, Z + 0.2), (X, 1.80, Z), perto), vai); enquadrar(cam, p, alvo, mix(mix((-1.45, 1.1, -1.2), (-1.45, 1.6, -1.3), abre), (X, 1.7, Z + 0.15), vai), 31 + 5 * abre - 2 * vai)
    lente_livre(sc, q, papel, 5.8)
    return sc, q


class Creme:
    """Creme de bolo no nariz, na bochecha e no queixo: bolinhas presas à cabeça, no lugar certo do rosto de cada um."""

    def __init__(s, sc, a, cor="#fffaf0"):
        s.a = a; M = material("creme", cor, 0.05, 0.55); s.o = []; k = a.i["Head"]; s.h = a.H0[k]; dg = bpy.context.evaluated_depsgraph_get(); P = []
        for ob in a.malhas:
            if not ob.name.startswith("Faixa_"):
                b = ob.data.shape_keys.key_blocks[0].data if ob.data.shape_keys else ob.data.vertices; v = np.empty(len(b) * 3, np.float32); b.foreach_get("co", v); P.append(v.reshape(-1, 3))
        P = np.concatenate(P); s.P = P[(np.abs(P[:, 0]) < 0.13) & (P[:, 2] > s.h[2] - 0.12)]
        for (x, z), r in (((0.004, None), 0.0150), ((-0.062, -0.016), 0.0110), ((-0.071, -0.034), 0.0065), ((0.018, -0.092), 0.0105)):
            Q = s.P[np.abs(s.P[:, 0] - x) < 0.012]; n = Q[np.argmin(Q[:, 1])] if z is None else None
            if z is None:
                s.n = n; p = n + np.array([0.0, 0.004, 0.006])
            else:
                W = Q[np.abs(Q[:, 2] - (s.n[2] + z)) < 0.010]; p = W[np.argmin(W[:, 1])] + np.array([0.0, 0.003, 0.0])
            me = bpy.data.meshes.new("creme"); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=9, radius=r); bm.to_mesh(me); bm.free(); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.materials.append(M); ob = bpy.data.objects.new("creme", me); sc.collection.objects.link(ob); T = np.eye(4); T[:3, 3] = p; T[:3, :3] = np.diag((1.15, 0.7, 0.95)); s.o.append((ob, T))

    def em(s):
        for ob, T in s.o:
            ob.matrix_world = Matrix(s.a.matriz("Head", T).tolist())

    def some(s, sim=True):
        for ob, _ in s.o:
            ob.hide_render = sim


class Urna(Veste):
    """O Toninho vestido de urna, com suspensório e tudo."""

    def __init__(s, sc, jeito, prato=None, onde=(0.15, 1.37, 0.36)):
        super().__init__(sc, jeito, "urna_g", (0.0, -0.02, 0.02)); s.onde_ = onde; s.al = Objeto(sc, "alcas_g", 1.0, CARGOS); s.pr = Objeto(sc, prato, 1.0, CARGOS) if prato else None

    def antes(s, a, t, f):
        if s.pr is None:
            s.f(a, t, s.jeito, f, 0.04)
        else:
            a.limpo(); a.gesto("Marmita", t + f); a.girar("spine_02", (0, 0, 1), 3.0 * math.sin(COMPASSO / 2 * t)); a.rosto(sorriso=0.9, sobrancelha_surpresa=0.3); a.fk(); q = frente(a, *s.onde_); prato_na_mao(a, q)
            s.q = q

    def depois(s, a, t):
        a.fk(); p = a.no_mundo(a.T[a.i[s.osso]]) + vira(a, s.d); b = 0.05 * math.sin(COMPASSO / 2 * t); c = 0.05 * math.sin(COMPASSO / 2 * t + 1); s.o.em(p, a.ry, b, c); s.al.em(p, a.ry, b, c)
        if s.pr:
            s.pr.em(s.q + np.array([0, 0.012, 0]), a.ry - 0.55, 0.0, 0.04 * math.sin(COMPASSO / 2 * t))


DANCA7 = (("vivian", -1.06, 0.92, 0.28, "dança", 0.4), ("joana", 1.02, 0.90, -0.26, "dança", 0.1), ("leandro", -0.54, 0.02, 0.05, "braços", 0.9), ("lucia", 0.58, -0.02, -0.06, "palmas", 0.3), ("celia", -1.92, 0.30, 0.36, "palmas", 0.6), ("helena", 2.66, 0.10, -0.42, "palmas", 0.75))


@plano("festa-7", *FESTA_["b"], True, fixa=True)
def festa7b(av):
    """A praça inteira, vista do alto; a câmera desce até a pista. O Toninho dança vestido de urna."""
    sc, info = abrir("festa7"); luz_da_praca(sc); bolo = Objeto(sc, "bolo_g", 1.0, CARGOS); bolo.em(BOLO_G, 0.12 + PI); a = Ator(sc, av, 0.0, 1.48, 0.05); gente = turma(sc, [*DANCA7, ("toninho", 1.74, 0.20, -0.24, Urna(sc, "braços"), 0.7, 1)]); cam = camera(sc, 36, 2.2); papel = Confete(sc, 560, (-3.4, 3.6, 0.0, 4.4, -3.0, 3.6), 7, FESTA, luz_=0.06); diz = [("vivian", gravada("filme-festa-7.n3", 7.7 - ANTES))]

    def q(t):
        t = t - ANTES; dancando(a, t, 0.0, 1.48, 0.05); animar(gente, t, None, 0.07, vozes=diz); papel.em(t); k = suave(t, 4.70, 6.35); enquadrar(cam, mix((2.9, 3.75, 5.3), (0.42, 1.62, 5.10), k) + na_mao(t, 1.0), mix((0.0, 1.0, -0.4), (0.04, 1.36, 0.6), k), (0, 1.2, 1.5), 40 - 3 * k)
    q.quem = (a,); return sc, q


class Selfie:
    """A Vivian tira a última foto da campanha: o celular é a própria câmera, na ponta do pau."""

    def __init__(s, sc, lente):
        s.o = Objeto(sc, "pau_g", 1.36, CARGOS); s.p = np.array(lente, float)

    def antes(s, a, t, f):
        a.limpo(); a.gesto("Parado", t + f); a.girar("spine_02", (0, 0, 1), 2.0 * math.sin(COMPASSO / 2 * t)); a.girar("neck_01", (0, 0, 1), -6 + 3 * math.sin(COMPASSO / 2 * t)); a.fk(); s.m = frente(a, 0.235, 1.33, 0.46); s.e = s.p - s.m; s.e = s.e / np.linalg.norm(s.e); agarra_em(a, "l", s.m, s.e, 0.0215); k = suave(t, 8.0, 8.5); a.mao("r", frente(a, -0.36, 1.50, 0.22), vira(a, (-1, -0.9, -0.1)), k, vira(a, (0.02, 1.0, 0.06)), vira(a, (0.10, 0.0, 1.0))); a.fechar_mao("r", -1.0 * k, ("ring", "pinky")); a.fechar_mao("r", 0.35 * k, ("index", "middle")); a.rosto(sorriso=1.0, sobrancelha_surpresa=0.35)

    def depois(s, a, t):
        ao_longo(s.o, s.m, s.e, 1.36)


FOTO7 = (("celia", -0.76, 1.34, 0.12, "palmas", 0.3), ("joana", 0.74, 1.36, -0.12, "palmas", 0.1), ("leandro", -0.40, 0.52, 0.04, "palmas", 0.9), ("lucia", 0.40, 0.52, -0.04, "palmas", 0.5), ("cecilia", 1.30, 0.62, -0.16, "palmas", 0.7), ("helena", -1.26, 0.60, 0.16, "palmas", 0.2), ("sonia", 1.66, 0.36, -0.20, "Parado", 0.4), ("claudio", -2.02, 0.72, 0.26, "Parado", 0.0))


@plano("festa-7", *FESTA_["c"], True, fixa=True, foto=FESTA_["foto"])
def festa7c(av):
    """Última foto da campanha: uma selfie com gente de todas as fases."""
    lente = (0.06, 1.98, 4.42); sc, info = abrir("festa7"); luz_da_praca(sc); bolo = Objeto(sc, "bolo_g", 1.0, CARGOS); bolo.em(BOLO_G, 0.12 + PI); a = Ator(sc, av, 0.0, 1.58, 0.0); gente = turma(sc, [("vivian", -1.08, 2.42, 0.34, Selfie(sc, np.array(lente) - (0.0, 0.25, 0.26)), 0.0), *[g for g in FOTO7 if g[0] != "claudio"], ("toninho", 1.36, 1.66, -0.22, Urna(sc, "braços", "fatia_g", (0.13, 1.37, 0.36)), 0.7, 1)]); cam = camera(sc, 42, 5.0); papel = Confete(sc, 420, (-3.4, 3.4, 0.0, 3.8, -2.6, 2.6), 9, FESTA, luz_=0.06); diz = [("vivian", gravada("filme-festa-7.n3", 7.7 - ANTES))]; quem = {g[0].nome: g[0] for g in gente}

    def q(t):
        t = t - ANTES; p = np.array(lente); animar(gente, t, p, 0.05, 0.95, diz); posando(a, t, p, quem["joana"], quem["celia"]); papel.em(t); enquadrar(cam, p + na_mao(t, 0.8), (0.0, 1.30, 1.4), (0, 1.5, 1.7), 42)
    q.quem = (a,); rostos_livres(q, papel, gente, FESTA_["foto"] - 1 / 24, lente, (0.0, 1.70, 1.62), ANTES); return sc, q
