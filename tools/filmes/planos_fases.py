"""As cenas dos vídeos de cada fase: `posse-N`, quando a fase começa, e `festa-N`, quando termina.

Na posse, a equipe espera, quem joga assina o termo (com uma caneta que cresce junto com o cargo) e ergue o papel. Na festa, falta uma fatia de 10% no bolo,
a câmera acha quem pegou, todo mundo dança e a equipe posa para a foto. Os planos com quem joga têm câmera igual para todos os avatares (`fixa`):
do segundo avatar em diante, só a região em que a pessoa aparece é filmada.
"""
from __future__ import annotations

import math
import os

import bpy
import numpy as np

from palco import VOZES, Ator, B, Objeto, Voz, abrir, camera, ceu, enquadrar, gira, lim, luz, mix, na_mao, pulso, suave, tirar
from planos import PLANOS, TOTAL, Confete, Papel, apagar, festeja, olho, palma, plano  # noqa: F401

PI = math.pi; BATIDA = 1 / 2.16                                                     # um tempo da música: quem pula ou dança leva dois tempos em cada ida e volta (planos.festeja)
q_ = lambda k: k / 24                                                            # os cortes caem num quadro inteiro, no tempo forte da música
POSSE = dict(a=(0.0, q_(80)), b=(q_(80), q_(169)), c=(q_(169), q_(247))); FESTA_ = dict(a=(0.0, q_(139)), b=(q_(139), q_(206)), c=(q_(206), q_(378)), foto=q_(250))
ANTES = q_(22)                                                                   # dois tempos a mais até o flagrante, para a fala do bolo caber; a dança e a foto contam o tempo a partir daí
TOTAL.update({"posse-1": POSSE["c"][1], "festa-1": FESTA_["c"][1]})
ENTARDECER = [(-1, "#2a2230"), (0, "#f0a070"), (0.18, "#9a6a94"), (0.5, "#3c3f78"), (1, "#1a2250")]
FESTA = ("#ffd34a", "#1fae5a", "#2a6bff", "#ffffff", "#e8483c", "#f4c81e")


# ───────────────────────── ajudantes ─────────────────────────
class Chapeu:
    """Chapeuzinho de festa, assentado no alto da cabeça e um pouco torto."""

    def __init__(s, sc, a, cor=0, torto=0.16, desce=0.035, tras=-0.02, esc=1.0):
        v = np.concatenate([np.array([w.co for w in o.data.vertices]) for o in a.malhas]); alto = v[:, 2].max()
        s.o = Objeto(sc, "chapeu_" + "abc"[cor], arquivo="objetos_fases"); s.a = a; M = np.eye(4); M[:3, :3] = gira((0, 1, 0), torto) @ gira((1, 0, 0), 0.10) * esc; M[:3, 3] = B((0.035 * (1 if torto > 0 else -1), alto - desce, tras)); s.M = M

    def em(s):
        s.o.matriz(s.a.matriz("Head", s.M))


def assinando(a, ponta, livre):
    """Quem assina: tronco inclinado, a mão direita com a ponta da caneta no ponto `ponta` do papel e a esquerda apoiada em `livre`."""
    a.mao("l", livre, (1, -0.35, -0.5), 1.0, (-0.45, -0.10, 0.88), (0.05, -1, 0.05)); a.mao("r", np.asarray(ponta) + np.array([-0.075, 0.085, -0.125]), (-1, -0.25, -0.35), 1.0, (0.42, -0.42, 0.80), (0.70, -0.70, 0.10)); a.fechar_mao("r", 0.35, ("index", "middle", "ring", "pinky")); return a


def caneta_na_mao(o, a, ponta, esc=1.0):
    """A caneta sai do papel e passa entre o polegar e o indicador."""
    a.fk(); g = a.no_mundo(a.T[a.i["index_01_r"]] * 0.62 + a.T[a.i["thumb_02_r"]] * 0.38) + np.array([0, 0.018, 0]); e = B(g) - B(ponta); e = e / np.linalg.norm(e); z = np.array([0, 0, 1.0]); c = np.cross(z, e); s = np.linalg.norm(c); M = np.eye(4); M[:3, :3] = gira(c / max(s, 1e-6), math.atan2(s, float(z @ e))) * esc; M[:3, 3] = B(ponta); o.matriz(M)


class Assinatura(Papel):
    """O traço de tinta que aparece no papel conforme a caneta anda. `rumo`: −1 quando quem assina está de frente para a câmera."""

    def __init__(s, sc, centro, larg=0.135, rumo=-1, cor="#1b2f8a", n=150):
        super().__init__(sc, "tinta", n, [cor], 0.0, 2); u = np.linspace(0, 1, n + 1); x = (u - 0.5) * larg * 0.96 + 0.0075 * np.sin(2 * PI * 6.5 * u); z = 0.0125 * np.sin(2 * PI * 6.5 * u + 1.2) * (1 - 0.55 * u) + 0.004 * np.sin(2 * PI * 2.1 * u); s.L = np.stack([centro[0] + rumo * x, np.full(n + 1, centro[1] + 0.0012), centro[2] + rumo * z], 1)

    def ponto(s, k):
        f = lim(k) * s.n; i = min(int(f), s.n - 1); return mix(s.L[i], s.L[i + 1], f - i)

    def em(s, k):
        d = s.L[1:] - s.L[:-1]; p = (s.L[1:] + s.L[:-1]) / 2; vivo = (np.arange(s.n) < lim(k) * s.n)[:, None]; u = d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); v = np.stack([-u[:, 2], u[:, 1] * 0, u[:, 0]], 1); s.por(p, d * 0.62 * vivo, v * 0.0011 * vivo)


def turma(sc, L):
    """Lista (nome, x, z, giro, jeito, ritmo[, cor do chapéu]) → atores com o que cada um faz."""
    r = []
    for nome, x, z, ry, jeito, fase, *ch in L:
        a = Ator(sc, nome, x, z, ry); r.append((a, jeito, fase, Chapeu(sc, a, ch[0], 0.18 if len(r) % 2 else -0.15) if ch else None))
    return r


def gravada(fala, inicio):
    """A voz de quem fala em cena, para a boca acompanhar. Sem a gravação na pasta, a filmagem para: a boca parada só apareceria no vídeo pronto.
    Para uma prévia antes de gravar, `SEM_VOZ=1`: a pessoa só sorri."""
    if (VOZES / f"{fala}.mp3").exists():
        return Voz(fala, inicio)
    if os.environ.get("SEM_VOZ"):
        return None
    raise SystemExit(f"falta a gravação public/audio/vozes/{fala}.mp3 (para uma prévia sem voz, SEM_VOZ=1)")


def animar(gente, t, olhando=None, pulo=0.05, forca=0.75, vozes=()):
    """`vozes`: pares (nome, voz) de quem fala enquanto comemora. O jeito pode ser um objeto com `antes` (a pose) e `depois` (o que está na mão), para quem não festeja como os outros."""
    for a, jeito, f, ch in gente:
        (jeito.antes(a, t, f) if hasattr(jeito, "antes") else festeja(a, t, jeito, f, pulo)); v = dict(vozes).get(a.nome)
        if v is not None:
            k = v.falando(t); a.f["boca_aberta"] = a.f.get("boca_aberta", 0.0) * (1 - k); a.f["sorriso"] = a.f.get("sorriso", 0.0) * (1 - 0.2 * k); a.fala(v, t)
        if jeito == "dança":                                                   # o passo de dança inteiro cabe em dois tempos da música
            a.gesto("Danca", t * 1.0333 / (2 * BATIDA) + f, 1.0, "pernas"); a.gesto("Danca", t * 1.0333 / (2 * BATIDA) + f, 1.0, "braços")
        alvo = getattr(jeito, "olha", None); alvo = olhando if alvo is None else alvo
        if alvo is not None:
            a.fk(); a.olhar(alvo, forca)
        a.aplicar(t, getattr(jeito, "olhos", lambda t: 0.0)(t))
        if hasattr(jeito, "depois"):
            jeito.depois(a, t)
        if ch:
            ch.em()


def rostos_livres(q, papel, gente, t, de, quem_joga=None, atraso=0.0):
    """Na imagem que fica parada na tela (a foto da festa e o cartaz de espera), nenhum papel picado cobre um rosto. `t` é o instante no filme; `atraso`, o que o plano desconta dele.
    A folga de quem joga vale para as seis alturas: a chuva tem de ser a mesma em todos os avatares."""
    q(t); papel.livrar(t - atraso, np.asarray(de, float), [(olho(g[0]), 0.05) for g in gente] + ([(quem_joga, 0.14)] if quem_joga else []))


def maquiar(gente, nome, valor, viva):
    """A luz branca de dentro lava a pele muito clara: aqui ela escurece um pouco e ganha cor, até ficar como no jogo."""
    for ob in next(g[0] for g in gente if g[0].nome == nome).malhas:
        for m in ob.data.materials:
            if m and m.name.startswith("pele") and not m.get("maquiada"):
                T = m.node_tree; e = next(n for n in T.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"]; h = T.nodes.new("ShaderNodeHueSaturation"); h.inputs["Value"].default_value, h.inputs["Saturation"].default_value = valor, viva
                if e.links:
                    T.links.new(e.links[0].from_socket, h.inputs["Color"])
                else:
                    h.inputs["Color"].default_value = e.default_value
                T.links.new(h.outputs["Color"], e); m["maquiada"] = True


# ───────────────────────── fase 1: a UPA ─────────────────────────
MESA1 = np.array([-0.27, 0.8275, -0.545]); QUEM1 = (-0.25, -1.13)                 # centro do termo na mesa e lugar de quem toma posse
POSSE1 = (("joana", -1.18, -1.42, 0.35, "palmas", 0.0), ("toninho", 0.72, -1.62, -0.25, "palmas", 0.35), ("celia", -1.92, -1.25, 0.55, "palmas", 0.6), ("juninho", 1.42, -1.25, -0.50, "braços", 0.2),
          ("fig_enfermeiro", -0.82, -2.35, 0.15, "palmas", 0.8), ("fig_enfermeira", 0.18, -2.45, -0.05, "palmas", 0.15), ("fig_senhora", -1.62, -2.30, 0.30, "palmas", 0.45), ("fig_operario", 1.12, -2.35, -0.30, "palmas", 0.7))


def luz_da_upa(sc):
    tirar("S"); apagar(0.62); luz(sc, "area", (-2.2, 2.45, 1.6), 95, "#fff1dc", (-0.2, 1.2, -1.2), 1.4); luz(sc, "area", (2.6, 2.4, 1.0), 26, "#ffe9d2", (-0.2, 1.2, -1.2), 1.2); luz(sc, "foco", (1.4, 2.62, -3.0), 130, "#ffe9c8", (-0.2, 1.5, -1.2), 0.2, 64); luz(sc, "area", (0, 1.9, -1.0), 26, "#fff6e6", (0, 2.75, -1.0), 2.6)


@plano("posse-1", *POSSE["a"])
def posse1a(_):
    """A senha chamada é a da posse; a equipe já está batendo palmas."""
    sc, info = abrir("posse1"); luz_da_upa(sc); gente = turma(sc, POSSE1); cam = camera(sc, 40, 2.4); papel = Confete(sc, 160, (-2.6, 2.2, 0.0, 2.7, -2.7, 0.4), 5, FESTA, luz_=0.03); diz = [("joana", gravada("filme-posse-1.n1", 0.5))]; maquiar(gente, "juninho", 0.82, 1.2)

    def q(t):
        k = suave(t, 0.55, 2.35); animar(gente, t, mix((-0.6, 1.5, 3.4), (-0.3, 1.5, 3.4), k), 0.03, vozes=diz); papel.em(t); p = mix((-2.05, 1.86, 0.35), (-0.55, 1.62, 2.75), k) + na_mao(t, 0.7)
        enquadrar(cam, p, mix((-3.22, 1.96, -3.4), (-0.20, 1.36, -1.6), k), mix((-3.22, 1.96, -3.4), (-0.4, 1.4, -1.4), suave(t, 0.7, 1.7)), 42 - 4 * k)
    rostos_livres(q, papel, gente, 2.9, (-0.55, 1.62, 2.75)); return sc, q                  # 2,9 s: o cartaz (CARTAZ em montar.py)


@plano("posse-1", *POSSE["b"], True, fixa=True)
def posse1b(av):
    """Assinar é a primeira obrigação do cargo."""
    sc, info = abrir("posse1"); luz_da_upa(sc); a = Ator(sc, av, *QUEM1, 0.0); gente = turma(sc, [g for g in POSSE1 if g[0] not in ("fig_enfermeira", "juninho")]); cam = camera(sc, 33, 2.0); cn = Objeto(sc, "caneta_upa", 1.5, "objetos_fases"); tinta = Assinatura(sc, MESA1 + np.array([0.0, 0.0, -0.105]))
    luz(sc, "area", (0.9, 2.2, 0.9), 34, "#fff1dc", (-0.25, 1.3, -1.0), 0.7); diz = [("joana", gravada("filme-posse-1.n1", 0.5)), ("celia", gravada("filme-posse-1.n2", 5.85))]

    def q(t):
        k = lim((t - 3.55) / 2.05); fim = suave(t, 5.62, 6.10); tinta.em(k); pt = tinta.ponto(k) + np.array([0, 0.004 * abs(math.sin(9 * t)) * (0 < k < 1), 0]); pt = mix(pt, MESA1 + np.array([-0.17, 0.10, -0.10]), fim)
        a.limpo(); a.gesto("Parado", t); inc = 1 - 0.62 * fim; a.girar("spine_01", (1, 0, 0), 13 * inc); a.girar("spine_03", (1, 0, 0), 12 * inc); a.fk(); assinando(a, pt, MESA1 + np.array([0.24, 0.022, -0.085])); a.olhar(mix(pt, (0.42, 1.60, 1.5), fim), 0.92, 40, 46)
        a.rosto(sorriso=0.25 + 0.65 * fim, sobrancelha_surpresa=0.30 * fim, boca_m=0.35 * (1 - fim)); a.aplicar(t); caneta_na_mao(cn, a, pt, 1.5); animar(gente, t, MESA1 if t < 5.65 else olho(a), 0.0, vozes=diz)
        enquadrar(cam, mix((0.72, 1.78, 1.22), (0.60, 1.72, 1.66), suave(t, 4.6, 6.2)) + na_mao(t, 0.3), mix((-0.24, 1.24, -0.95), (-0.24, 1.38, -0.95), suave(t, 4.6, 5.9)), mix(MESA1, olho(a), suave(t, 5.5, 6.1)), 34)
    q.quem = (a, cn, tinta.o); return sc, q


@plano("posse-1", *POSSE["c"], True, fixa=True)
def posse1c(av):
    """O termo assinado, lá no alto."""
    sc, info = abrir("posse1"); tirar("termo_mesa"); luz_da_upa(sc); a = Ator(sc, av, *QUEM1, 0.0); gente = turma(sc, POSSE1); cam = camera(sc, 35, 2.2); termo = Objeto(sc, "termo_mao", 1.12, "objetos_fases"); papel = Confete(sc, 520, (-2.6, 2.2, 0.0, 3.2, -2.7, 0.9), 8, FESTA, luz_=0.04); diz = [("celia", gravada("filme-posse-1.n2", 5.85))]; maquiar(gente, "juninho", 0.82, 1.2)

    def q(t):
        k = suave(t, 6.8, 7.35); u = 0.5 + 0.5 * math.sin(2 * PI * 1.08 * (t - 7.3)); a.limpo(); a.gesto("Parado", t); a.gesto("Aceno", t, k, "braço_r"); a.gesto("Aceno2", t, k * 0.40 * u, "braço_r"); a.gesto("Aberto", t, 0.55 * suave(t, 7.5, 8.2), "braço_l"); a.girar("spine_02", (0, 0, 1), 3 * math.sin(2 * PI * 0.55 * t)); a.girar("neck_01", (1, 0, 0), -3)
        a.fk(); a.fechar_mao("r", 0.62); a.olhar((0.1, 1.62, 3.0), 0.85); a.rosto(sorriso=1.0, boca_aberta=0.24 + 0.14 * u, sobrancelha_surpresa=0.35); a.aplicar(t); a.fk(); termo.em(palma(a, "r") + np.array([0.0, 0.01, 0.018]), 0.10, -0.06, 0.10 * math.sin(2 * PI * 1.08 * t)); animar(gente, t, olho(a), 0.05, 0.6, diz); papel.em(t)
        enquadrar(cam, mix((-0.95, 1.58, 2.15), (-0.62, 1.60, 2.55), suave(t, 6.5, 10.9)) + na_mao(t, 0.8), (-0.22, 1.42, -1.1), (-0.25, 1.5, -1.1), 36)
    q.quem = (a, termo); return sc, q


DANCA1 = (("joana", -1.05, -0.30, 0.30, "dança", 0.4), ("juninho", 1.24, -0.62, -0.25, "braços", 0.1, 0), ("celia", -1.95, -0.75, 0.45, "palmas", 0.3), ("fig_enfermeiro", 0.35, -1.35, -0.05, "dança", 1.3, 1),
          ("fig_moca", -0.62, -1.42, 0.10, "braços", 0.6), ("fig_rapaz", 0.62, -1.62, -0.10, "dança", 2.1, 2), ("fig_senhora", -1.55, -1.75, 0.25, "palmas", 0.8), ("fig_enfermeira", 2.55, -0.65, -0.55, "palmas", 0.5))


def luz_da_festa(sc):
    ceu(sc, ENTARDECER, 0.62); apagar(0.55, 0.62); luz(sc, "foco", (-2.8, 3.9, 3.6), 620, "#ffd9a4", (0, 1.1, 0), 0.35, 52); luz(sc, "area", (3.0, 2.6, 3.4), 85, "#ffcf9a", (0.4, 1.1, 0), 1.3); luz(sc, "foco", (2.8, 3.8, -3.0), 420, "#ffb870", (0, 1.4, 0), 0.25, 60); luz(sc, "foco", (-3.0, 3.6, -3.1), 300, "#8fb0ff", (0, 1.4, 0), 0.25, 60); luz(sc, "area", (0, 1.9, -3.2), 60, "#fff0d0", (0, 0.4, -0.4), (2.0, 1.6))


@plano("festa-1", *FESTA_["a"])
def festa1a(_):
    """Do bolo com 10% a menos para quem está com a fatia."""
    sc, info = abrir("festa1"); luz_da_festa(sc); n = Ator(sc, "toninho", 2.32, -0.18, -0.42); ch = Chapeu(sc, n, 1, -0.2); prato = Objeto(sc, "fatia", 1.1, "objetos_fases"); gente = turma(sc, [("juninho", 0.55, -1.05, -0.20, "braços", 0.1, 0) if g[0] == "juninho" else g for g in DANCA1[:7] if g[0] != "fig_rapaz"]); cam = camera(sc, 34, 1.8); papel = Confete(sc, 260, (-2.8, 3.2, 0.0, 3.4, -2.6, 2.0), 6, FESTA, luz_=0.05)
    luz(sc, "area", (0.7, 1.9, 2.0), 20, "#ffe2b8", (1.8, 1.1, 0.3), 0.6); voz = gravada("filme-festa-1.n2", 4.12)

    def q(t):
        animar(gente, t, None, 0.06); pego = suave(t, 3.88, 4.13); masca = (1 - pego) * (0.5 + 0.5 * math.sin(2 * PI * 2.3 * t)); p = mix((1.05, 1.42, 1.92), (1.42, 1.52, 2.02), suave(t, 0.2, 5.3)) + na_mao(t, 0.4); k = suave(t, 1.70, 2.90)
        n.limpo(); n.gesto("Marmita", t); n.girar("spine_02", (0, 0, 1), 2.5 * math.sin(2 * PI * 0.5 * t) * (1 - pego)); n.fk(); n.olhar(mix((1.9, 1.05, 0.6), p, pego), 0.92); n.rosto(boca_m=0.55 * (1 - masca) * (1 - pego), boca_aberta=0.20 * masca, sorriso=0.35 + 0.40 * suave(t, 4.28, 4.55) * (1 - 0.6 * (voz.falando(t) if voz else 0)), olhos_abertos=0.75 * pego, sobrancelha_surpresa=0.85 * pego); voz and n.fala(voz, t); n.aplicar(t, 0.45 * (1 - pego), 1 - pego); ch.em(); n.fk(); prato.em((palma(n, "l") + palma(n, "r")) / 2 + np.array([0, 0.012, 0.01]), -0.42 + 2.35, 0.0)
        papel.em(t); enquadrar(cam, p, mix((1.70, 1.02, 0.62), (2.14, 1.50, 0.0), k), mix((1.72, 1.05, 0.72), olho(n), suave(t, 2.05, 2.85)), 34)
    return sc, q


@plano("festa-1", *FESTA_["b"], True, fixa=True)
def festa1b(av):
    """Todo mundo na pista, com quem comandou a fase no meio."""
    sc, info = abrir("festa1"); luz_da_festa(sc); a = Ator(sc, av, 0.0, 0.30, 0.05); gente = turma(sc, DANCA1); cam = camera(sc, 36, 2.2); papel = Confete(sc, 560, (-3.0, 3.0, 0.0, 3.6, -2.6, 2.2), 7, FESTA, luz_=0.05); diz = [("joana", gravada("filme-festa-1.n3", 7.7 - ANTES))]

    def q(t):
        t = t - ANTES; u = 0.5 + 0.5 * math.sin(2 * PI * 1.08 * t); k = pulso(t, 6.1, 6.55, 9, 10); a.limpo(); a.gesto("Danca", (t - 4.875) * 1.0333 / (2 * BATIDA)); a.gesto("Vitoria", t, 0.92 * k, "braços"); a.gesto("Vitoria2", t, 0.92 * k * u * 0.8, "braços"); a.fk(); a.olhar(mix((-0.8, 1.5, 3.6), (0.5, 1.5, 3.6), 0.5 + 0.5 * math.sin(1.3 * t)), 0.7); a.rosto(sorriso=1.0, boca_aberta=0.22 + 0.26 * u * (0.5 + 0.5 * k), sobrancelha_surpresa=0.35); a.lugar(0.0, 0.30, 0.05, 0.05 * k * abs(math.sin(PI * 1.08 * t))); a.aplicar(t)
        animar(gente, t, None, 0.07, vozes=diz); papel.em(t); enquadrar(cam, mix((-1.20, 1.62, 3.55), (-0.45, 1.52, 3.42), suave(t, 4.2, 8.2)) + na_mao(t, 1.0), (0.02, 1.16 + 0.10 * suave(t, 5.6, 6.5), 0.0), (0, 1.4, 0.35), 36)
    q.quem = (a,); return sc, q


FOTO1 = (("joana", -0.78, 0.18, 0.12, "palmas", 0.4), ("juninho", 0.82, 0.12, -0.12, "braços", 0.1, 0), ("celia", -1.55, 0.02, 0.22, "palmas", 0.3), ("toninho", 1.62, 0.0, -0.22, "palmas", 0.7, 1), ("fig_enfermeiro", 0.40, -0.72, -0.05, "braços", 1.3, 1), ("fig_moca", -0.42, -0.75, 0.05, "braços", 0.6), ("fig_rapaz", 1.22, -0.78, -0.12, "braços", 2.1, 2), ("fig_senhora", -1.20, -0.75, 0.12, "palmas", 0.8), ("fig_enfermeira", 2.05, -0.72, -0.2, "palmas", 0.5), ("fig_operario", -2.0, -0.72, 0.2, "braços", 0.2))


@plano("festa-1", *FESTA_["c"], True, fixa=True, foto=FESTA_["foto"])
def festa1c(av):
    """Olha a foto! Depois do clarão, a imagem para e vira retrato."""
    sc, info = abrir("festa1"); luz_da_festa(sc); a = Ator(sc, av, 0.0, 0.62, 0.0); gente = turma(sc, FOTO1); cam = camera(sc, 34, 3.2); papel = Confete(sc, 420, (-3.0, 3.0, 0.0, 3.6, -2.6, 1.6), 9, FESTA, luz_=0.05); diz = [("joana", gravada("filme-festa-1.n3", 7.7 - ANTES))]

    def q(t):
        t = t - ANTES; k = suave(t, 7.75, 8.35); u = 0.5 + 0.5 * math.sin(2 * PI * 1.08 * t); p = np.array([0.0, 1.52, 4.45]); a.limpo(); a.gesto("Parado", t); a.girar("spine_02", (0, 0, 1), 2.2 * math.sin(2.2 * t)); a.girar("neck_01", (0, 0, 1), 3 * math.sin(2.2 * t)); a.fk()
        a.mao("l", (0.70, 1.27 + 0.01 * u, 0.20), (0.7, -0.75, 0.2), k); a.mao("r", (-0.68, 1.21 + 0.01 * u, 0.24), (-0.7, -0.75, 0.2), k); a.fk(); a.olhar(p, 0.95); a.rosto(sorriso=1.0, boca_aberta=0.18, sobrancelha_surpresa=0.3); a.aplicar(t, 0, 0)
        animar(gente, t, p, 0.05, 0.95, diz); papel.em(t); enquadrar(cam, p + na_mao(t, 0.5), (0.0, 1.20, 0.0), (0, 1.4, 0.5), 33)
    q.quem = (a,); rostos_livres(q, papel, gente, FESTA_["foto"] - 1 / 24, (0.0, 1.52, 4.45), (-0.06, 1.77, 0.83), ANTES); return sc, q
