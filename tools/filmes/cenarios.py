"""Cenários dos filmes de encerramento, montados com as mesmas peças das salas do jogo (tools/blender/salas).

    MEUS10_MODELOS=<modelos> MEUS10_FILMES=<pasta de trabalho> python tools/filmes/cenarios.py <cenário>…

Cada cenário vira cenarios/<nome>.blend e <nome>.json (posições que as cenas usam). As paredes ficam em objetos separados (N, S, W, E): a que
estiver entre a câmera e a cena sai, como num estúdio. Pessoas, cargos e resultados são fictícios; nenhum brasão oficial aparece.
"""
from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent; SALAS = AQUI.parent / "blender" / "salas"; sys.path.insert(0, str(SALAS)); sys.path.insert(1, str(SALAS.parent))
import artes as Q  # noqa: E402
import fazer  # noqa: E402
import kit as K  # noqa: E402
import n7  # noqa: E402
import pecas as P  # noqa: E402
import plantas as V  # noqa: E402
import previa  # noqa: E402
from malha import H, Sala, W, D  # noqa: E402

PASTA = Path(os.environ.get("MEUS10_FILMES", ".")) / "cenarios"; PI = math.pi; BR = "liso#f8f2e4~.42"


def html(s, **novos):
    for k, h in novos.items():
        s.artes[k.replace("__", "-")]["html"] = h


def teto(s, mat, y=H, w=W, d=D, moldura=None):
    """Forro que aparece na câmera mas deixa passar a luz de cima (não faz sombra)."""
    with s.em(no="teto"):
        s.caixa(mat, (0, y, 0), (w + 0.4, 0.08, d + 0.4), 0.004, mapa=False); s.p[-1]["passa"] = True
        if moldura:
            for lado, L in (("N", w), ("S", w), ("W", d), ("E", d)):
                with s.parede(lado), s.em(no="teto"):
                    s.caixa(moldura, (0, y - 0.13, 0.05), (L - 0.3, 0.13, 0.10), 0.03, mapa=False); s.p[-1]["passa"] = True
                    s.caixa(moldura, (0, y - 0.20, 0.025), (L - 0.3, 0.07, 0.05), 0.015, mapa=False); s.p[-1]["passa"] = True


# ───────────────────────── vitória ─────────────────────────
def estudio(s):
    """Estúdio de TV na noite da apuração."""
    pul = P.pulpito; P.pulpito = lambda *a, **k: None
    try:
        n7.estudio_debate(s)
    finally:
        P.pulpito = pul
    ufs = [u for r in Q.REGIOES_BR.values() for u in r.split()]; g = np.random.default_rng(2); mapa = Q.mapa_brasil("escuro", 1, borda="#062a24", esp=2, destaque={u: ("#2fbf71", "#26a862", "#55d08a", "#f4c81e")[int(g.integers(4))] for u in ufs})
    numero = lambda n: f'<div class="pd" style="font-size:14.5cqh;line-height:1;letter-spacing:.02em">APURAÇÃO</div><div class="pb" style="font-size:27cqh;color:#ffd34a;line-height:1.1;white-space:nowrap">{n}</div><div class="b" style="font-size:9.5cqh">das urnas</div>'
    parede = lambda n: f'<div class="f" style="background:radial-gradient(circle at 50% 120%,#1f9a5a 0,#0d5a3a 42%,#062a24 100%);color:#fff"><div class="f c col" style="width:42%">{numero(n)}</div><div style="margin-left:auto;width:40%;height:86%;align-self:center">{mapa}</div></div>'
    html(s, debate=parede("100%"),
         crono=Q.digital("20:04", "#ffd34a", "", "#0b0c10"), regras='<div class="f c col" style="background:linear-gradient(160deg,#1a46d4,#0c1f6e);color:#fff;gap:3cqh"><div class="pd" style="font-size:19cqh;line-height:1">PLANTÃO</div><div class="pd" style="font-size:14cqh;line-height:1;color:#ffe08a;white-space:nowrap">DA APURAÇÃO</div></div>',
         mediador=Q.placa("Cláudio", "#132a7a", "a urna é que não se comove"), rejeicao=Q.tela("URNAS POR REGIÃO", Q.lista([("Norte", "100%", Q.VERDE), ("Nordeste", "100%", Q.VERDE), ("Centro-Oeste", "100%", Q.VERDE), ("Sudeste", "100%", Q.VERDE), ("Sul", "100%", Q.VERDE)], 7.2), cor="#0d5a3a"))
    with s.parede("N", 0.30, 1.28, 0.0), s.em(no="faltando"):                # até a última urna chegar
        with s.em(-1.19, 0, 0.125):
            s.arte("faltando", 1.72, 1.70, '<div class="f c col" style="background:#0b4a33;color:#fff">' + numero("99,9%") + '</div>', brilho=0.42, ppm=260)
    teto(s, "liso#0b0e17~.9")


def praca(s):
    """Praça da festa: o palco do comício com outra faixa, luzinhas e a cidade ao fundo, do outro lado."""
    n7.praca_comicio(s); s.info["externo"] = 1
    html(s, comicio='<div class="f c col" style="position:relative;background:linear-gradient(170deg,#12813f,#0a4d2a);overflow:hidden;color:#fff"><div style="position:absolute;left:-10%;top:74%;width:120%;height:34%;background:#f4c81e;transform:rotate(-3deg)"></div><div class="pd" style="position:relative;font-size:12.2cqw;line-height:1;margin-top:-13cqh;white-space:nowrap">VALEU, BRASIL!</div>'
         '<div class="b" style="position:relative;font-size:4.1cqw;color:#0a3a20;margin-top:15cqh;white-space:nowrap">promessa com fonte, prazo e conta aberta</div></div>',
         pesquisa=Q.tela("APURAÇÃO", '<div class="f c col"><div class="pb" style="font-size:27cqh;color:#ffd34a;line-height:1">100%</div><div class="b" style="font-size:9cqh">das urnas</div></div>', cor="#0d5a3a"), tesouraria=Q.placa("Prestação de contas", "#1f7a45", "palco e som: tudo declarado"),
         povo0=Q.bilhete("O COMO<br>VENCEU", "#fffdf4", "#1f7a45"), povo1=Q.bilhete("CONSULTA<br>JÁ!", "#fff3a0", "#1d4fb0"), povo2=Q.bilhete("PASTEL PRA<br>TODO MUNDO", "#d8f0dc", "#1f5a3c"))
    for k in ("bandeira_campanha", "bandeira_campanha2"):
        if k in s.artes:
            s.artes[k]["html"] = Q.BANDEIRAS["brasil"]
    with s.em(no="cidade"):                                                # o que a plateia tem às costas: calçadão, prédios com janelas acesas, árvores
        s.caixa("calcada#cfc8b8", (0, -0.02, 13.5), (44, 0.02, 20), 0.002, mapa=False); g = np.random.default_rng(5); x = -21.0
        while x < 21:
            w, h, z = g.uniform(2.6, 4.6), g.uniform(5, 14), g.uniform(19, 26); s.caixa(("concreto#3a4152", "concreto#4a4450", "concreto#343c4a")[g.integers(3)], (x + w / 2, 0, z), (w - 0.2, h, 3), 0.01, mapa=False)
            for i in range(int((w - 0.6) / 0.62)):
                for j in range(int((h - 1.0) / 0.95)):
                    if g.random() < 0.52:
                        a, b = x + 0.42 + i * 0.62, 1.0 + j * 0.95; c = ("ffcf86", "ffe2b0", "ffbf6a", "cfe2ff")[g.integers(4)]; s.quad(f"liso#{c}!{g.uniform(.10, .34):.2f}", (a + .36, b, z - 1.51), (a, b, z - 1.51), (a, b + .56, z - 1.51), (a + .36, b + .56, z - 1.51))
            x += w
    for x, z, h in ((-7.5, 8.5, 5.0), (7.8, 9.5, 4.6), (-12, 12, 5.4), (12.5, 13, 5.2), (-3.4, 14.5, 4.4), (4.6, 15.5, 4.8)):
        V.arvore(s, x, z, h, 1.5)
    # varais de lâmpadas: o da frente tem nome próprio, porque passa na altura de algumas câmeras
    for a, b, n in (((-4.55, 2.75, 2.95), (-2.85, 2.9, -3.1), 17), ((4.55, 2.75, 2.95), (3.05, 2.9, -3.1), 17), ((-4.55, 2.75, 2.95), (4.55, 2.75, 2.95), 26), ((-4.55, 2.75, 2.95), (-9, 3.3, 9), 15), ((4.55, 2.75, 2.95), (9, 3.3, 9), 15), ((-9, 3.3, 9), (9, 3.3, 9), 40)):
        with s.em(no="luzinhas_frente" if n == 26 else "luzinhas"):
            a, b = np.array(a), np.array(b); u = np.linspace(0, 1, n); p = a + (b - a) * u[:, None]; p[:, 1] -= 0.45 * 4 * u * (1 - u); s.tubo("liso#1d1f26~.7", p, 0.006, 4, tampa=False)
            for q in p[1:-1]:
                s.esfera("liso#ffd89a!.95", (q[0], q[1] - 0.045, q[2]), 0.034, 8)


def palacio(s):
    """Palácio de dia: a posse. O quadro das inaugurações vira o dos compromissos."""
    n7.palacio_presidencial(s); teto(s, "parede#f5efe0", moldura=BR)
    html(s, pacote=Q.tela("COMPROMISSOS", Q.lista([("Com fonte", "✔", Q.VERDE), ("Com prazo", "✔", Q.VERDE), ("Com conta aberta", "✔", Q.VERDE)], 10), cor="#1f7a45", claro=True))
    with s.em(0, 1.9, -6.4), s.em(no="fora_dia"):                            # o jardim que se vê pelas portas de vidro
        s.arte("fora_dia", 15.0, 5.2, Q.VISTAS["palacio"], brilho=0.32, ppm=70); s.p[-1]["passa"] = True
    with s.em(no="fora_noite"):                                              # a mesma vista de madrugada, para o filme da prisão
        s.quad("liso#1c2a55!.05", (-7.5, -0.7, -6.35), (7.5, -0.7, -6.35), (7.5, 4.5, -6.35), (-7.5, 4.5, -6.35)); s.p[-1]["passa"] = True
        with s.parede("N", -3.30, 1.405, -0.09), s.em(no="fora_noite"):
            s.quad("liso#1c2a55!.05", (-0.72, -1.02, 0), (0.72, -1.02, 0), (0.72, 1.02, 0), (-0.72, 1.02, 0)); s.p[-1]["passa"] = True


# ───────────────────────── prisão ─────────────────────────
def fachada(s):
    """Frente do palácio antes de o sol nascer, com as viaturas na praça."""
    s.info["externo"] = 1; par, pd = "parede#efe2c6", "pedra#cfc7b6"; PF_ = -3.0; ouro = K.OURO
    s.caixa("calcada#d6cfbf", (0, -0.05, 5.0), (40, 0.05, 15.0), 0.002, mapa=False); s.caixa("asfalto#8b8f98", (0, -0.12, 17), (60, 0.06, 12), 0.002, mapa=False); s.caixa("grama", (0, -0.10, -9), (60, 0.05, 14), 0.002, mapa=False)
    # corpo do prédio, alas e platibanda (o vão da porta fica livre)
    for x0, x1, y0, y1 in ((-10.0, -1.05, 0, 6.0), (1.05, 10.0, 0, 6.0), (-1.05, 1.05, 3.55, 6.0)):
        s.caixa(par, ((x0 + x1) / 2, y0, PF_ - 0.25), (x1 - x0, y1 - y0, 0.5), 0.004, mapa=False)
    s.caixa(pd, (0, 0, PF_ + 0.03), (20.1, 0.50, 0.10), 0.01, mapa=False); s.caixa(BR, (0, 5.45, PF_ + 0.08), (20.2, 0.20, 0.22), 0.02, mapa=False); s.caixa(BR, (0, 5.95, PF_ + 0.12), (20.4, 0.16, 0.34), 0.03, mapa=False); s.caixa(BR, (0, 6.5, PF_ - 0.1), (20.0, 0.10, 0.24), 0.01, mapa=False)
    for i in range(58):
        x = -9.85 + i * 0.345
        if abs(x) > 3.7:
            s.torno(BR, (x, 6.11, PF_ - 0.1), [(0.06, 0), (0.035, 0.08), (0.075, 0.20), (0.035, 0.33), (0.06, 0.39)], 8)
    for sg in (-1, 1):
        for i, x in enumerate((4.75, 6.5, 8.25)):
            x *= sg; aceso = (i + (sg > 0)) % 2 == 0; w, h, y = 0.95, 2.35, 1.25
            s.quad("liso#ffd294!.17" if aceso else "liso#1c2734~.06", (x - w / 2, y, PF_ + 0.012), (x + w / 2, y, PF_ + 0.012), (x + w / 2, y + h, PF_ + 0.012), (x - w / 2, y + h, PF_ + 0.012))
            for a, b, c, d in ((x - w / 2 - .07, y - .05, .12, h + .16), (x + w / 2 + .07, y - .05, .12, h + .16)):
                s.caixa(BR, (a, b, PF_ + 0.05), (c, d, 0.12), 0.012, mapa=False)
            s.caixa(BR, (x, y + h, PF_ + 0.07), (w + 0.42, 0.13, 0.18), 0.02, mapa=False); s.caixa(BR, (x, y - 0.12, PF_ + 0.09), (w + 0.34, 0.10, 0.22), 0.015, mapa=False); s.prisma(BR, [(x - w / 2 - .22, y + h + .13), (x + w / 2 + .22, y + h + .13), (x, y + h + .42)], 0.12, PF_, plano="xy", r=0.01, mapa=False)
            for k in (-0.16, 0.16):
                s.caixa(BR, (x + k, y, PF_ + 0.03), (0.035, h, 0.04), 0.005, mapa=False)
            for k in (0.33, 0.66):
                s.caixa(BR, (x, y + h * k, PF_ + 0.03), (w, 0.035, 0.04), 0.005, mapa=False)
    # escadaria e pórtico
    for i, (z1, h) in enumerate(((-0.35, 0.17), (-0.72, 0.34), (-1.09, 0.51))):
        s.caixa("marmore#e9e4d8", (0, h - 0.17, (PF_ + z1) / 2), (8.3 - i * 0.35, 0.17, z1 - PF_), 0.012, mapa=False)
    for x in (-3.15, -1.62, 1.62, 3.15):
        with s.em(0, 0.51, 0):
            P.coluna(s, x, -1.62, 3.85, 0.21)
    s.caixa(BR, (0, 4.36, -2.2), (7.5, 0.34, 1.75), 0.02, mapa=False); s.caixa(BR, (0, 4.70, -2.2), (7.8, 0.12, 1.95), 0.025, mapa=False); s.prisma(par, [(-3.72, 4.82), (3.72, 4.82), (0, 6.05)], 1.5, -2.95, plano="xy", r=0.02, mapa=False)
    for a, b in (((-3.95, 4.80), (0, 6.12)), ((3.95, 4.80), (0, 6.12))):
        d = math.atan2(b[1] - a[1], b[0] - a[0]); L = math.hypot(b[0] - a[0], b[1] - a[1])
        with s.em((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, -2.2, 0, 0, d):
            s.caixa(BR, (0, 0, 0), (L, 0.15, 1.95), 0.02, mapa=False)
    s.torno(ouro, (0, 5.32, -1.44), [(0, 0), (0.30, 0), (0.33, 0.03), (0.30, 0.06), (0.24, 0.05), (0, 0.07)], 36, eixo="z")
    with s.em(0, 4.53, -1.316):
        s.arte("fachada", 5.2, 0.24, '<div class="f c" style="background:#f8f2e4;color:#5a3d0a"><div class="pd" style="font-size:88cqh;font-weight:900;letter-spacing:.16em;white-space:nowrap">PALÁCIO PRESIDENCIAL</div></div>', ppm=220)
    # porta aberta, com a luz de dentro
    with s.em(no="porta_luz"):
        s.quad("liso#ffcf8a!.42", (-1.05, 0.51, PF_ - 0.9), (1.05, 0.51, PF_ - 0.9), (1.05, 3.55, PF_ - 0.9), (-1.05, 3.55, PF_ - 0.9))
    s.caixa("tecido#8f1f2a", (0, 0.505, -2.4), (1.5, 0.012, 2.4), 0.002, mapa=False); s.caixa("marmore#e9e4d8", (0, 0.40, PF_ - 0.5), (2.1, 0.11, 1.0), 0.004, mapa=False)
    for sg in (-1, 1):
        s.caixa(BR, (sg * 1.14, 0.51, PF_ + 0.06), (0.20, 3.14, 0.16), 0.02, mapa=False)
        with s.em(sg * 1.04, 0.51, PF_ - 0.02, sg * 1.25):
            s.caixa("mogno", (-sg * 0.50, 0, 0), (1.0, 3.0, 0.06), 0.01, mapa=False)
            for y, h in ((0.18, 1.0), (1.36, 1.42)):
                for q in (0.036, -0.036):
                    s.caixa("mogno#c9a080", (-sg * 0.50, y, q), (0.72, h, 0.014), 0.006, mapa=False)
            s.esfera(ouro, (-sg * 0.90, 1.25, 0.075), 0.045, 12)
    s.caixa(BR, (0, 3.62, PF_ + 0.08), (2.7, 0.16, 0.22), 0.02, mapa=False)
    # jardim, postes e bandeira
    for sg in (-1, 1):
        V.cerca_viva(s, (sg * 4.6, -1.75), (sg * 9.6, -1.75), 0.62, 0.5, 0.0, dens=120, tam=0.17); V.palmeira(s, sg * 8.9, 0.6, 5.6, folhas=13, comp=1.8); V.arbusto(s, sg * 4.35, -0.55, 0.42, 0.75)
        s.modelo("poste", sg * 4.7, 0, 1.0, 0, 1.0); s.info.setdefault("postes", []).append([sg * 4.7, 1.0])
    P.mastro(s, -6.6, 0.4, 5.6, "brasil", -0.12, 1.75, 1.2)
    # viaturas: furgões pretos com o nome escrito, sem brasão; as luzes piscam na filmagem
    s.info["viaturas"] = []
    for x, z, ry in ((-5.1, 3.3, -0.42), (5.5, 2.7, PI + 0.55), (-7.9, 6.4, -0.75)):
        P.furgao(s, x, z, ry, "#12141a", "#f7c928", "POLÍCIA FEDERAL", "BOM DIA", luzes=False, chave="pf"); c, n = math.cos(ry), math.sin(ry); L, alt, larg = 4.35, 2.02, 1.78; s.info["viaturas"].append([x, z, ry])
        with s.em(x, 0, z, ry):
            s.caixa("liso#24262c~.4", (L * .09, alt - .012, 0), (.30, .05, larg * .78), 0.012)
            for lado, nome, cor in ((-1, "sirene_v", "ff1a22"), (1, "sirene_a", "1c4dff")):
                with s.em(no=nome):
                    s.almofada(f"liso#{cor}~.12!1", (L * .09, alt + .075, lado * larg * .20), (.24, .13, larg * .34), (0.35, 0.4), 14, 8)
    with s.em(no="cones"):
        for x, z in ((-2.6, 4.9), (2.9, 4.6)):
            P.cone(s, x, z)


def trono(s):
    """O outro lado da sala do trono: a parede da entrada, com as portas escancaradas. O trono em si é o da coroação do jogo."""
    s.info["externo"] = 1; m, w, z0 = "parede#2b2340", 1.35, 8.2
    for x0, x1, y0, y1 in ((-9, -w, 0, 5.2), (w, 9, 0, 5.2), (-w, w, 3.6, 5.2)):
        s.caixa(m, ((x0 + x1) / 2, y0, z0 + 0.15), (x1 - x0, y1 - y0, 0.3), 0.004, mapa=False)
    for x in (-9.0, 9.0):
        s.caixa(m, (x, 0, 3.0), (0.3, 5.2, 11.0), 0.004, mapa=False)
    s.caixa("marmore#e4dccb", (0, 0, z0 - 0.02), (18, 0.22, 0.08), 0.01, mapa=False); s.caixa(K.OURO, (0, 0.22, z0 - 0.02), (18, 0.03, 0.06), 0.008, mapa=False); s.caixa(K.OURO, (0, 3.62, z0 - 0.06), (2 * w + 0.7, 0.16, 0.20), 0.02, mapa=False)
    for sg in (-1, 1):
        s.caixa("marmore#e4dccb", (sg * (w + 0.13), 0, z0 - 0.04), (0.26, 3.62, 0.16), 0.02, mapa=False)
        with s.em(sg * w, 0, z0, -sg * 1.15):
            s.caixa("mogno", (-sg * w / 2, 0.01, 0), (w - 0.02, 3.55, 0.07), 0.01, mapa=False)
            for y, h in ((0.2, 1.1), (1.5, 1.85)):
                for q in (0.042, -0.042):
                    s.caixa("mogno#c9a080", (-sg * w / 2, y, q), (w - 0.35, h, 0.016), 0.006, mapa=False)
        for x in (3.4, 6.2):
            with s.em(sg * x, 0, z0 - 0.35):
                P.coluna(s, 0, 0, 4.6, 0.24, "marmore#d8cdbd")
    s.caixa("marmore#b9b2c4", (0, -0.06, z0 + 3), (12, 0.05, 6.5), 0.002, mapa=False)
    s.caixa("liso#221b33~.35", (0, -0.03, 0), (26, 0.02, 30), 0.002, mapa=False); teto(s, "liso#1a1428~.8", 5.2, 19, 26)
    with s.em(no="fora"):                                                  # a madrugada lá fora
        s.quad("liso#8fb4ff!.10", (4, 0, z0 + 5.8), (-4, 0, z0 + 5.8), (-4, 5, z0 + 5.8), (4, 5, z0 + 5.8))


def com_o_trono(sc, s):
    """Junta a sala do trono (GLB da coroação) e os montes de moedas, nas mesmas posições do jogo."""
    import bpy
    bpy.ops.import_scene.gltf(filepath=str(PASTA.parent / "pecas" / "cenario-sala-trono.glb"))
    for o in bpy.data.objects:                                             # a coroa fica com quem a usa; vem de peças.blend
        if o.name.startswith("Coroa"):
            o.hide_render = True
    import tesouros
    antes = set(bpy.data.objects); limpar = tesouros.limpar; tesouros.limpar = lambda: None
    try:
        tesouros.moeda()
    finally:
        tesouros.limpar = limpar
    m = next(o for o in bpy.data.objects if o not in antes and o.type == "MESH"); me = m.data
    from mathutils import Matrix, Vector
    g = np.random.default_rng(4711); alto = 0.42; lugares = []

    def por(x, y, z, a, inc):
        n = Vector((math.cos(a) * inc + (g.random() - .5) * .5, -(math.sin(a) * inc + (g.random() - .5) * .5), 1)).normalized(); lugares.append(Matrix.Translation((x, -z, y)) @ n.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(g.random() * 6.28, 4, "Z"))
    for cx, cy, cz, r, h, k in ((-.88, alto, .02, .27, .17, 95), (.9, alto, -.02, .25, .14, 80), (-2.3, 0, 1.0, .6, .34, 230), (2.35, 0, .9, .55, .3, 200), (-3.5, 0, 2.3, .7, .30, 200), (3.6, 0, 2.2, .7, .32, 200)):
        for _ in range(k):
            a, p = g.random() * 6.283, math.sqrt(g.random()); por(cx + math.cos(a) * p * r, cy + h * (1 - p * p) + .006, cz + math.sin(a) * p * r, a, 1.6 * h * p / r)
    for _ in range(70):
        a, d = .15 + g.random() * 2.84, .7 + g.random() * 2.6; x, z = math.cos(a) * d, -.35 + math.sin(a) * d
        if abs(x) > .58 or d > 1.2:
            por(x, (alto if d < 1.18 else .28 if d < 1.58 else .14 if d < 1.98 else 0) + .006, z, a, .05)
    vs = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", vs); vs = vs.reshape(-1, 3) @ np.array(m.matrix_world.to_3x3()).T; vs -= (vs.min(0) + vs.max(0)) / 2; eixo = int(np.argmin(np.ptp(vs, 0))); vs = np.roll(vs, 2 - eixo, axis=1); f = [list(p.vertices) for p in me.polygons]; esc = 0.105 / np.ptp(vs[:, 0]); k = len(vs)
    todas = np.concatenate([(vs * esc) @ np.array(M.to_3x3()).T + np.array(M.translation) for M in lugares]); nova = bpy.data.meshes.new("Moedas"); nova.from_pydata(todas.tolist(), [], [[i + j * k for i in q] for j in range(len(lugares)) for q in f]); nova.polygons.foreach_set("use_smooth", [True] * len(nova.polygons))
    nova.materials.append(me.materials[0]); o = bpy.data.objects.new("Moedas", nova); sc.collection.objects.link(o); bpy.data.objects.remove(m, do_unlink=True)


# ───────────────────────── objetos de cena ─────────────────────────
def objetos(s):
    """O que passa de mão em mão: cada um é um nó com a origem no ponto em que é segurado."""
    s.info["externo"] = 1; nota = "liso#4f9a63~.75"
    with s.em(no="marmita"):                                               # a marmita do Toninho, com o recheio aparecendo
        s.caixa("escovado#d5dade~.28*.9", (0, 0, 0), (0.34, 0.115, 0.23), 0.045, mapa=False); s.caixa("liso#2a5be0~.35", (0, 0.118, 0), (0.352, 0.028, 0.242), 0.012); s.caixa("liso#2450c8~.35", (0, 0.146, 0), (0.29, 0.008, 0.18), 0.004)
        for x in (-0.178, 0.178):
            s.caixa("liso#f2f0ea~.35", (x, 0.085, 0), (0.014, 0.065, 0.075), 0.005)
        g = np.random.default_rng(8)
        for i in range(9):
            with s.em(-0.13 + i * 0.031, 0.108 + 0.004 * (i % 3), 0.118 - 0.02 * (i % 2), g.uniform(-.3, .3), g.uniform(-.2, .25), g.uniform(-.25, .25)):
                s.caixa(nota if i % 3 else "liso#6fae7c~.75", (0, 0, 0), (0.066, 0.002, 0.085), 0.0004)
        with s.em(0, 0.058, 0.1165):
            s.arte("marmita", 0.20, 0.075, Q.bilhete("MARMITA", "#fffdf4", "#1c2333"), ppm=700)
    with s.em(no="mandado"):
        s.caixa("liso#f7f5ec~.8", (0, -0.17, -0.002), (0.25, 0.34, 0.002), 0.0005)
        for r in (0, PI):
            with s.em(0, 0, 0.0008 if r == 0 else -0.0035, r):
                s.arte("mandado", 0.25, 0.34, Q.doc("MANDADO DE PRISÃO", 11, "#7a1822", carimbo="CUMPRA-SE", semente=4), ppm=1100)
    for l in ("l", "r"):
        with s.em(no=f"algema_{l}"):
            t = np.linspace(0, 2 * PI, 11); s.torno("escovado#d9dde2~.22*1", (0, 0, 0), [(0.056 + 0.0105 * math.cos(a), 0.0145 * math.sin(a)) for a in t], 30); s.caixa("escovado#c9ced4~.25*1", (0, -0.017, 0.062), (0.040, 0.034, 0.020), 0.005)
    with s.em(no="corrente"):                                              # comprimento 1 em x: estica entre os pulsos
        for i in range(5):
            a = np.linspace(0, 2 * PI, 16, endpoint=False); q = i % 2; p = np.stack([-0.5 + 0.1 + i * 0.2 + 0.125 * np.cos(a), (0.011 * np.sin(a)) * (1 - q), (0.011 * np.sin(a)) * q], 1); s.tubo("escovado#d9dde2~.22*1", p, 0.0036, 6, fecha=True)
    with s.em(no="livro"):                                                 # o livro de contas do Guardião, aberto para quem o segura
        for x in (-1, 1):
            with s.em(0, 0, 0, 0, -0.62, 0), s.em(x * 0.004, 0, 0, 0, 0, x * 0.16):
                s.caixa("couro#6a1a22~.4", (x * 0.145, -0.012, 0), (0.29, 0.012, 0.36), 0.004, mapa=False); s.caixa("liso#f3ead2~.8", (x * 0.138, 0.0, 0), (0.262, 0.026, 0.33), 0.010)
                for k in range(9):
                    s.caixa("liso#8a7a5c~.8", (x * 0.138, 0.0262, -0.125 + k * 0.031), (0.20, 0.0008, 0.0035), 0.0002)
                for sx in (0, 1):
                    for sz in (-1, 1):
                        s.caixa(K.OURO, (x * (0.274 if sx else 0.03), -0.0135, sz * 0.165), (0.03, 0.015, 0.03), 0.003, mapa=False)
    with s.em(no="bandeirinha"):
        s.cil("liso#f4f1ea~.5", (0, -0.12, 0), 0.007, 0.62, seg=8); u = np.linspace(0, 1, 13); L, UV = [], []
        for k in np.linspace(0, 1, 5):
            L.append(np.stack([0.006 + u * 0.36, 0.24 + 0.25 * k - 0.03 * u, 0.022 * np.sin(u * 7 + k) * u], 1)); UV.append(np.stack([u, np.full(13, 1 - k)], 1))
        L, UV = np.array(L), np.array(UV); s.artes["brasil"] = dict(w=0.5, h=0.35, html=Q.BANDEIRAS["brasil"], ppm=700)
        for q in (1, -1):
            s.grade("liso~.8", L if q > 0 else L[:, ::-1], uv=UV if q > 0 else UV[:, ::-1], ang=80); s.p[-1].update(cam=255, arte="brasil", cor=np.ones((len(s.p[-1]["v"]), 3)))
    with s.em(no="camera_foto"):
        s.caixa("liso#17181c~.45", (0, -0.06, 0), (0.17, 0.115, 0.075), 0.012); s.caixa("liso#17181c~.45", (0, 0.05, 0), (0.07, 0.035, 0.06), 0.008); s.cil("liso#101114~.3", (0, 0.0, 0.035), 0.046, 0.12, 0.052, 20, "z"); s.cil("liso#31507a~.05", (0, 0.0, 0.153), 0.044, 0.004, seg=20, eixo="z")
        s.caixa("liso#24262c~.4", (0, 0.085, 0.0), (0.09, 0.065, 0.055), 0.008); s.quad("liso#ffffff!.10", (-0.038, 0.092, 0.0285), (0.038, 0.092, 0.0285), (0.038, 0.142, 0.0285), (-0.038, 0.142, 0.0285))
    for i, t, c in (("a", "TV 1", "#2a5be0"), ("b", "RÁDIO", "#c8323c"), ("c", "CANAL 9", "#e2701c"), ("d", "JORNAL", "#2c2f36")):
        with s.em(no=f"mic_{i}"):
            s.cil("liso#17181c~.4", (0, -0.16, 0), 0.014, 0.20, 0.018, 12); s.caixa(f"liso{c}~.4", (0, 0.045, 0), (0.066, 0.05, 0.066), 0.008); s.esfera("tecido#1d1f26", (0, 0.125, 0), 0.034, 14, 1.15)
            for r in range(4):
                with s.em(ry=r * PI / 2):
                    with s.em(0, 0.07, 0.0335):
                        s.arte(f"mic_{i}", 0.058, 0.036, Q.texto_simples(t, c, "#ffffff"), ppm=700)


CENARIOS = {"estudio": ("estudio-debate", estudio), "praca": ("praca-comicio", praca), "palacio": ("palacio-presidencial", palacio), "fachada": ("fachada", fachada), "trono": ("trono", trono), "objetos": ("objetos", objetos)}


def fazer_cenario(nome):
    import bpy
    sala, f = CENARIOS[nome]; s = Sala(sala); f(s); pasta = PASTA / nome; pasta.mkdir(parents=True, exist_ok=True); folha, _ = fazer.graficos(s, pasta); sc, _ = previa.montar(s, folha, baixar=(), extras=["semcarrao"])
    if nome == "trono":
        com_o_trono(sc, s)
    if nome == "objetos":                                                  # a coroa da cerimônia vai junto com os outros objetos
        bpy.ops.import_scene.gltf(filepath=str(PASTA.parent / "pecas" / "cenario-sala-trono.glb"))
        for o in list(bpy.data.objects):
            if o.type != "LIGHT" and not o.name.startswith("Coroa") and o.name.split(".")[0] in ("Sala", "Trono", "Chamas", "Escabelo") or o.name.startswith(("Sala_", "Trono_", "Chamas_", "Escabelo_")):
                bpy.data.objects.remove(o, do_unlink=True)
    (PASTA / f"{nome}.json").write_text(json.dumps(s.info, default=float)); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=str(PASTA / f"{nome}.blend"), compress=True, check_existing=False)
    print("cenário", nome, len(bpy.data.objects), "objetos", sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"), "faces", (PASTA / f"{nome}.blend").stat().st_size // 1024, "KB", flush=True)


if __name__ == "__main__":
    for n in sys.argv[1:]:
        fazer_cenario(n)
