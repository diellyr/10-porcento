"""Nível 7 — A Presidência."""
from __future__ import annotations

import math

import numpy as np

import artes as Q
import kit as K
import pecas as P
import plantas as V

PI = math.pi
AZUL, OURO = "#1a46d4", "#e8b84a"


def comite_campanha(s):
    """Comitê: paredes de santinho, café frio, relógio da eleição e as sacolas do Barão."""
    K.casca(s, "concreto#cfc8b8", "parede#f6f0df", f"liso{AZUL}~.42", "S", janelas=[("W", 2.35, 1.15, 1.35, 1.10)], rodape=f"liso{OURO}~.45", roda=f"liso{AZUL}~.42", vista="avenida")
    san = [Q.santinho("gestor", "GESTOR", "10", "presidente", AZUL, OURO), Q.santinho("gestor", "GESTOR", "10", "presidente", "#e0a83a", AZUL, "ironico", "BRASIL FELIZ JÁ!"), Q.santinho("gestor", "GESTOR", "10", "presidente", "#3f8f5a", OURO, "feliz", "É AGORA!")]
    g = np.random.default_rng(7); pri = True
    for lado, xs, ys in (("W", [-2.95 + i * 0.63 for i in range(7)], (0.58, 1.37, 2.16)), ("N", [-4.28 + i * 0.63 for i in range(4)], (0.58, 1.37, 2.16))):
        for i, x in enumerate(xs):
            for j, y in enumerate(ys):
                k = (i + 2 * j) % 3
                with s.parede(lado, x, y, 0.004 + 0.0012 * ((i + j) % 2)), s.em(rz=float(g.uniform(-0.05, 0.05))):
                    s.arte(f"san{k}", 0.58, 0.76, san[k], ppm=250, asp=0.6)
    # telão com o relógio e a faixa
    with s.parede("N", 0.35, 1.52):
        K.tv(s, "relogio", 2.70, 1.10, Q.digital("12 04:59", "#ffd34a", "DIAS E HORAS PARA A ELEIÇÃO", "#101a3c"))
    with s.parede("N", 0.35, 2.46, 0.085):
        P.faixa_pano(s, "feliz", 3.35, 0.56, Q.faixa("BRASIL FELIZ JÁ!", OURO, "#15307f", "e o como a gente vê depois"), 0.03, dupla=False)
    with s.parede("N", 3.20, 1.72):
        K.quadro_branco(s, "roteiro", 2.35, 1.42, Q.lousa("ROTEIRO DA VIVIAN", ["1. Sorrir", "2. Repetir o slogan", "3. Abraçar criança e pastel", "4. Se perguntarem COMO: sorrir"], cor="#1d4fb0"))
    # mesa do comitê
    for x in (-0.55, 1.20):
        K.mesa_escritorio(s, 1.74, 1.15, x=x, z=-0.75, tampo="liso#f4f2ec~.4", pe="liso#5b6068~.4*.4", saia=None, gav=0)
    s.caixa(f"tecido{AZUL}", (0.33, 0.7405, -0.75), (3.54, 0.006, 0.62), 0.002, mapa=False)
    with s.em(0.33, 0.7475, -0.75):
        for x, z, h in ((-1.45, -0.02, 0.24), (-1.16, 0.22, 0.14), (1.42, -0.16, 0.30)):
            K.torre_papeis(s, x, 0, z, h, 2, "doc6")
        for i in range(7):
            with s.em(-0.62 + 0.13 * i + 0.02 * (i % 2), 0.001 + 0.0015 * i, 0.30 - 0.03 * (i % 3), 0.3 * (i - 3), -PI / 2):
                s.arte(f"san{i % 3}", 0.16, 0.21, ppm=250)
        K.pasta(s, -0.40, 0, -0.10, 0.12, "#1a46d4", "O PLANO", 0.04); K.notebook(s, 0.45, 0, -0.12, PI - 0.15, "gasto", Q.tela("CONTAS", Q.lista([("Doações", "R$ 0,5 mi", ""), ("Fundo", "R$ 0,9 mi", ""), ("Gastos", "R$ 2,0 mi", ""), ("Falta", "R$ 0,6 mi", "#ff8a7a")], 9), cor="#1a46d4")); K.pasta(s, 0.92, 0, 0.12, -0.15, "#e8b84a", "REGRAS", 0.05); s.modelo("megafone", 1.28, 0, 0.26, 0.7, 1.0)
        for x, z in ((-0.86, -0.32), (0.02, 0.02), (0.72, 0.36), (1.10, -0.30), (-0.12, -0.38)):
            K.xicara(s, x, 0, z, pires=False)
        with s.em(-0.02, 0.0, -0.36, PI, 0.0):
            with s.em(0, 0.004, 0, rx=-PI / 2):
                s.arte("bilhete", 0.20, 0.15, Q.bilhete("Eu cubro o que<br>faltar. — Barão", "#f0e2ff", "#4a2f8a"), ppm=420)
    for x, z, r in ((-0.55, -1.72, 0.1), (1.05, -1.72, -0.1), (-1.72, -0.62, PI / 2), (-0.35, 0.32, PI + 0.2)):
        s.modelo("cadeira_plastica", x, 0, z, r, 1.0)
    # o canto do Barão
    s.modelo("poltrona_classica", 3.70, 0, 0.35, -PI / 2 + 0.75, 1.05)
    for x, z, r, c, t, ch in ((2.88, -0.35, 0.3, "#5a3a9a", "BARÃO", True), (3.18, -0.62, -0.1, "#3b2a6a", "10%", True), (3.55, -0.75, 0.15, "#5a3a9a", "BARÃO", True), (2.62, 0.02, 0.7, "#8a6a1a", "GRÁTIS", True), (3.02, 0.02, 0.2, "#3b2a6a", "10%", True)):
        P.sacola(s, x, 0, z, r, c, t, 1.12, ch)
    # caixas, telefones, balões e o candidato de papelão
    for x, z, y, t in ((-4.18, 0.35, 0, "CAMISETAS"), (-4.18, 0.35, 0.38, "BÓTONS"), (-4.15, 0.98, 0, "SANTINHOS"), (-3.62, 0.55, 0, "SANTINHOS")):
        K.caixa_papelao(s, x, y, z, 0.52, 0.38, 0.46, 0.08 * (x + 4), t, y > 0)
    K.mesa_escritorio(s, 1.55, 0.62, x=-4.18, z=-1.55, tampo="liso#f4f2ec~.4", pe="liso#5b6068~.4*.4", saia=None, gav=0, ry=-PI / 2)
    with s.em(-4.18, 0.74, -1.55, -PI / 2):
        for i in range(3):
            K.telefone(s, -0.50 + i * 0.50, 0, 0.02, PI, ("liso#c8323c~.35", K.GRAFITE, f"liso{AZUL}~.35")[i])
    s.modelo("cadeira_plastica", -3.42, 0, -1.55, -PI / 2, 1.0)
    P.totem_pessoa(s, -3.30, 2.35, 0.55, "totem", Q.santinho("gestor", "GESTOR", "10", "presidente", AZUL, OURO, "feliz", "VEM COMIGO!"), 1.70, 0.86, AZUL)
    P.baloes(s, -4.22, -3.02, 2.05, 10, (OURO, AZUL, "#3f8f5a", "#f4f3ee")); P.baloes(s, -4.15, 2.80, 1.95, 8, (AZUL, OURO, "#f4f3ee"), 5)
    K.caixa_papelao(s, 4.22, 0, 2.62, 0.54, 0.40, 0.48, 0.12, "KIT ABRAÇO"); K.caixa_papelao(s, 4.24, 0.40, 2.60, 0.46, 0.32, 0.42, -0.1, "PASTÉIS", True); K.caixa_papelao(s, 4.20, 0, 1.98, 0.50, 0.36, 0.44, -0.15, "BANDEIRAS")
    K.cafe(s, -1.55, -3.05, 0.0, 0.88, "liso#f4f2ec~.4", "liso#1a46d4~.35")
    for x, z in ((0.55, 2.95), (-0.35, 2.72), (-1.05, 3.05), (1.35, 2.45), (-0.9, 2.15), (0.25, 2.30), (3.35, 1.95), (-2.3, 0.35), (1.9, 3.1), (-1.75, 2.75)):          # santinho no chão: rua de eleição
        with s.em(x, 0.0035, z, float(g.uniform(-3, 3)), -PI / 2):
            s.arte(f"san{int(g.integers(3))}", 0.17, 0.22, ppm=250)
    K.lixeira(s, 2.35, -1.45, "liso#2c2f36~.5"); K.vaso(s, "samambaia", 2.35, -3.0, 0.8)
    with s.em(no="x_luxo"):                                                      # pedestal do troféu "Gestor do Ano"
        K.pedestal(s, -4.25, 1.62, 0.86, 0.46, "marmore#f4efe4", K.OURO)
    s.info["luxo"] = [[-4.25, 0.86, 1.62, 0.9], [-0.55, 0, 2.75, -0.35], [4.2, 0, -1.45, 0.3], [0.55, 0, 2.65, -0.4], [-1.75, 0, 2.75, 0.3], [3.95, 0, -2.35, -0.15], [-2.55, 0, 0.05, 1.2]]
    s.info["pontos"] = {"pasta-plano": [-0.07, 1.10, -0.80], "caderno-contas": [1.22, 1.10, -0.62], "bilhete": [0.32, 1.08, -1.05], "quadro": [3.20, 1.95, -3.2], "mesa": [0.78, 1.25, -0.80]}
    s.info["pessoas"] = [[0.75, 1.35], [2.55, 1.25], [-1.55, 1.35]]; s.info["figurantes"] = [[-0.55, -1.68, 0.1, 0.44], [1.05, -1.68, -0.1, 0.44]]; s.info["gestor"] = [2.35, 2.45, 0.0]


def estudio_debate(s):
    """Estúdio de TV: dois púlpitos, cronômetro enorme e um mediador que não se comove."""
    pt, ci = "liso#2b3142~.5", "#37c6ff"
    K.casca(s, "liso#1f2532~.16", "parede#4a5470", "liso#1b2030~.4", "S", rodape="liso#141824~.5", roda="liso#1b2030~.4", vista="noite", teto=(3, 2, 16, "dfe8ff"))
    # telão, cronômetro e colunas de luz
    with s.parede("N", 0.30, 1.28):
        K.videowall(s, "debate", 4.1, 1.72, '<div class="f c col" style="background:radial-gradient(circle at 50% 120%,#2f6bff 0,#132a7a 45%,#0a1236 100%);color:#fff"><div class="pd" style="font-size:44cqh;line-height:.9;letter-spacing:.02em">DEBATE</div><div class="b" style="font-size:10cqh;color:#ffd34a;margin-top:3cqh">Bloco 1: fila nacional e quem paga a conta</div></div>', 5, 2, brilho=0.26, ppm=200)
    with s.parede("N", 0.30, 2.50, 0.02):
        s.caixa(K.PRETO, (0, -0.34, 0.05), (2.35, 0.70, 0.12), 0.02)
        with s.em(0, 0.01, 0.1115):
            s.arte("crono", 2.22, 0.58, Q.digital("01:30", "#ff4a3c", "", "#0b0c10"), brilho=0.42, asp=0.25, ppm=260)
    for x in (-1.98, 2.58):
        with s.parede("N", x):
            s.caixa(pt, (0, 0, 0.09), (0.26, 2.80, 0.18), 0.01); s.caixa(f"liso{ci}!.7", (0, 0.10, 0.184), (0.07, 2.60, 0.012), 0.003)
    with s.parede("N", 3.72, 1.72):
        K.tv(s, "rejeicao", 1.72, 1.55, Q.tela("O QUE AFASTA O ELEITOR", Q.lista([("Não explicam como", "31%", "#ff8a7a"), ("Só atacam", "27%", "#ffb06a"), ("E o dinheiro?", "22%", "#ffc05a"), ("Tudo combinado", "12%", "#cfe0ff"), ("Outros", "8%", "#9fb4e0")], 7.2), cor="#132a7a"))
    with s.parede("N", -3.38, 1.66):
        K.quadro(s, "regras", 2.20, 1.40, '<div class="f c col" style="background:linear-gradient(160deg,#c8323c,#7a1822);color:#fff;gap:3cqh"><div class="pd" style="font-size:15cqh;line-height:1">SÓ VALE</div><div class="pd" style="font-size:19cqh;line-height:1;color:#ffe08a;white-space:nowrap">COM O “COMO”</div><div class="b" style="font-size:7cqh;line-height:1.25;text-align:center">resposta: 90 s<br>direito de resposta: 30 s</div></div>', K.PRETO, 0.03, 0.04, brilho=0.14)
    with s.parede("W", 1.95, 2.42):
        K.quadro(s, "noar", 1.20, 0.42, Q.digital("NO AR", "#ffffff", "", "#d8202c"), K.PRETO, 0.03, 0.06, brilho=0.45)
    # palco redondo
    cx, cz = 0.30, -1.00
    for r, m, y, h in ((2.62, "liso#141824~.3", 0, 0.05), (2.52, f"liso{ci}!.55", 0.05, 0.018), (2.50, "liso#2a3144~.14", 0.068, 0.05)):
        s.cil(m, (cx, y, cz), r, h, seg=60, bisel=0.004)
    s.cil(f"liso{ci}!.4", (cx, 0.118, cz), 1.62, 0.003, seg=54, bisel=0.001); s.cil("liso#2a3144~.14", (cx, 0.119, cz), 1.57, 0.003, seg=54, bisel=0.001)
    with s.em(0, 0.12, 0):
        P.pulpito(s, -0.85, -0.40, 0.42, AZUL, "pulA", Q.cartaz("Você", "mic", AZUL, "candidato 10")); P.pulpito(s, 1.45, -0.40, -0.22, "#e2701c", "pulB", Q.cartaz("O outro", "mic", "#c4551a", "também promete"))
        # bancada do mediador
        P.arco(s, "liso#e7ebf2~.25", cx, -3.35, 1.20, 1.25, 0.72, PI - 0.72, 0.0, 0.94, 16); P.arco(s, "liso#1d2029~.2", cx, -3.35, 0.92, 1.32, 0.70, PI - 0.70, 0.94, 0.985, 16); P.arco(s, f"liso{ci}!.6", cx, -3.35, 1.252, 1.262, 0.72, PI - 0.72, 0.10, 0.13, 16)
        with s.em(cx, 0.52, -2.094):
            s.arte("mediador", 0.92, 0.34, Q.placa("Mediador", "#132a7a", "não se comove"), ppm=300, brilho=0.1)
        K.papeis(s, cx + 0.14, 0.986, -2.24, 4, 0.05, chave="doc5"); K.garrafa_agua(s, cx - 0.36, 0.986, -2.22); P.microfone(s, cx - 0.05, 0.986, -2.22, 0.0, 0.26)
    # torres de luz
    for x, tz, a in ((-4.05, -0.55, (-0.85, 1.4, -0.4)), (4.32, 1.15, (1.45, 1.4, -0.4))):
        P.trelica(s, (x, 0.0, tz), (x, 2.72, tz), 0.26); s.caixa(K.GRAFITE, (x, 0, tz), (0.62, 0.04, 0.62), 0.008)
        for k, y in enumerate((2.62, 2.18)):
            P.refletor(s, x + (0.24 if x < 0 else -0.24), y, tz + 0.22 * k, a, ("fff0d6", "bfe4ff")[k], 90, 0.12)
    # câmeras, cabos e plateia
    for x, z, r, n in ((-1.75, 1.55, PI - 0.42, "1"), (0.45, 2.30, PI, "2"), (3.05, 1.45, PI + 0.55, "3")):
        P.camera_estudio(s, x, z, r, 1.35, n)
    for a in ([(-1.75, 0.01, 1.75), (-1.2, 0.01, 2.5), (-0.2, 0.01, 2.95), (1.6, 0.01, 3.15), (3.9, 0.01, 3.1)], [(0.45, 0.01, 2.55), (0.9, 0.01, 2.9), (2.2, 0.01, 2.75), (3.9, 0.01, 3.05)], [(3.05, 0.01, 1.7), (3.5, 0.01, 2.3), (3.95, 0.01, 3.0)]):
        K.fio(s, a, r=0.012)
    K.rack(s, 4.20, 2.85, -0.3, 1.05)
    s.caixa("carpete#3a4460", (-3.92, 0, 1.15), (1.30, 0.22, 2.75), 0.01, mapa=False)
    with s.em(0, 0.22, 0):
        K.poltrona_auditorio(s, "tecido#2a5be0", -4.00, 1.15, PI / 2, 4, 0.62, "liso#1d2029~.4")
    s.modelo("banqueta", 2.15, 0, 2.45, 0.2, 0.9)
    s.info["pontos"] = {"telao": [3.72, 1.95, -3.2], "pauta": [0.44, 1.45, -2.24]}
    s.info["pessoas"] = [[0.30, -2.85]]; s.info["figurantes"] = [[-3.96, 0.22, PI / 2, 0.69], [-3.96, 0.84, PI / 2, 0.69], [-3.96, 2.08, PI / 2, 0.69]]; s.info["gestor"] = [1.55, 0.85, 0.2]


def praca_comicio(s):
    """Praça: palco, caixas de som, bandeirolas, pipoca — e uma pergunta escrita à mão."""
    s.info["porta"] = "S"; s.ceu = 2.1; W, D = 9.6, 7.0
    v = [(-W / 2, 0, D / 2), (W / 2, 0, D / 2), (W / 2, 0, -D / 2), (-W / 2, 0, -D / 2)]; s.peca("calcada#ddd6c6", v, [[0, 1, 2, 3]], [[0, 1.0, 0]] * 4, uv=[((x + 4.8) / 2.2, (z + 3.5) / 2.2) for x, _, z in v], mapa=True); s.caixa("concreto#8d8a84", (0, -0.2, 0), (W, 0.195, D), 0.005, sem="tb", mapa=False)
    # canteiros em volta
    for lado, a, b in (("S", -4.66, -2.0), ("S", 2.0, 4.66), ("E", -3.5, 3.5), ("W", -3.5, 3.5), ("N", -4.66, 4.66)):
        with s.parede(lado), s.em(no="fixo"):
            s.caixa("pedra#cfc7b6", ((a + b) / 2, 0, -0.14), (b - a, 0.30, 0.30), 0.012, mapa=True); s.caixa("terra#a98a66", ((a + b) / 2, 0.30, -0.14), (b - a - 0.1, 0.012, 0.20), 0.003, mapa=False)
    for a, b in (((-4.55, 3.52), (-2.1, 3.52)), ((2.1, 3.52), (4.55, 3.52)), ((4.80, 3.2), (4.80, -3.3)), ((-4.80, 3.2), (-4.80, -3.3))):
        V.cerca_viva(s, a, b, 0.34, 0.24, 0.30, dens=125, tam=0.16)
    V.palmeira(s, -4.35, -2.95, 4.6, folhas=13, comp=1.5); V.palmeira(s, 4.40, -2.95, 4.3, folhas=13, comp=1.45)
    # palco
    px, pz, ph = 0.10, -2.25, 0.62
    s.caixa("tabua#a8805a", (px, ph - 0.05, pz), (6.3, 0.05, 2.3), 0.006, mapa=True); s.caixa("liso#17181c~.7", (px, 0, pz - 0.02), (6.22, ph - 0.05, 2.22), 0.004, mapa=False)
    with s.em(px, 0, pz + 1.13):
        s.cortina(f"tecido{AZUL}", -3.14, 3.14, 0.02, ph - 0.06, 30, 0.03, 1.0)
        for i in range(13):
            s.prisma(f"liso{OURO}~.6", [(-3.14 + i * 0.483, ph - 0.05), (-3.14 + (i + 1) * 0.483, ph - 0.05), (-3.14 + (i + 0.5) * 0.483, ph - 0.27)][::-1], 0.006, 0.035, plano="xy", r=0.001, mapa=False)
    for i in range(3):
        s.caixa("tabua#a8805a", (px + 2.35, 0, pz + 1.30 + 0.26 * (2 - i)), (1.1, 0.155 * (i + 1), 0.26), 0.006)
    for x in (px - 2.95, px + 2.95):
        P.trelica(s, (x, ph, pz - 0.92), (x, 2.95, pz - 0.92), 0.22)
    P.trelica(s, (px - 2.95, 2.95, pz - 0.92), (px + 2.95, 2.95, pz - 0.92), 0.22)
    with s.em(px - 0.55, 2.02, pz - 0.86):
        P.faixa_pano(s, "comicio", 4.45, 1.42, '<div class="f" style="position:relative;background:linear-gradient(170deg,#2a5bf0,#12309a);overflow:hidden"><div style="position:absolute;left:-10%;top:66%;width:120%;height:26%;background:#e8b84a;transform:rotate(-4deg)"></div><img src="' + Q._foto("gestor", "feliz") + '" style="position:absolute;height:104cqh;right:3cqw;bottom:-12cqh"><div class="pd" style="position:absolute;left:5cqw;top:13cqh;color:#fff;font-size:33cqh;line-height:.92">BRASIL<br>FELIZ JÁ!</div><div class="b" style="position:absolute;left:5cqw;bottom:9cqh;color:#15307f;font-size:10cqh">show, promessa e pastel</div></div>', 0.03, dupla=False, ppm=230)
    # a pesquisa, em placar
    with s.em(px + 2.32, 2.05, pz - 0.80):
        K.tv(s, "pesquisa", 1.12, 1.18, Q.tela("PESQUISA", Q.barras([44, 41, 15], ["Você", "Rival", "Indecisos"], unid="%", destaque=0, corD=OURO), cor=AZUL, sub="±2"))
    with s.em(0, ph, 0):
        for q in (-1, 1):
            for j in range(2 if q < 0 else 1):                                  # à direita uma só: a pesquisa aparece inteira
                P.caixa_som(s, px + q * 2.72, j * 0.80, pz + 0.55, -0.12 * q, 0.62, 0.80, 0.50, 2)
        P.caixa_som(s, px - 0.85, 0, pz + 0.92, PI, 0.55, 0.28, 0.34, 1); P.caixa_som(s, px + 0.85, 0, pz + 0.92, PI, 0.55, 0.28, 0.34, 1)
        P.bateria(s, px - 1.35, 0, pz - 0.30, 0.15, "#c8323c")
        s.cil(K.PRETO, (px, 0, pz + 0.55), 0.14, 0.02, seg=18); s.cil(K.CROMO, (px, 0.02, pz + 0.55), 0.011, 1.20, seg=8)
        with s.em(px, 1.22, pz + 0.55, 0, 0.5):
            s.cil(K.PRETO, (0, -0.02, 0), 0.018, 0.13, 0.022, 12); s.esfera("liso#8d939b~.4*.6", (0, 0.135, 0), 0.034, 12)
    P.imprensa(s, px, ph + 1.08, pz + 0.50, 0.0, 5, 0.34)
    # varais de bandeirolas sobre a praça
    for a, b in (((-4.55, 2.75, 2.95), (px - 2.95, 2.85, pz - 0.85)), ((4.55, 2.75, 2.95), (px + 2.95, 2.85, pz - 0.85))):
        P.bandeirolas(s, a, b, 20, 0.35)
    for x in (-4.55, 4.55):
        s.cil("liso#e9e7e1~.4", (x, 0, 2.95), 0.035, 2.80, 0.028, 12); s.esfera(K.OURO, (x, 2.84, 2.95), 0.05, 10)
    for x, z, t in ((-3.62, 0.15, "campanha"), (-2.95, -0.55, "campanha2")):
        P.mastro(s, x, z, 2.45, t, 0.35)
    # contenção, cartazes do povo e carrinho de pipoca
    for x in (-2.05, -0.10, 1.85):
        P.grade_publico(s, x, 0.28, 0.02 * x)
    for i, (x, t, c, k) in enumerate(((-2.10, "CADÊ O<br>COMO?", "#fffdf4", "#b3261e"), (-0.20, "QUERO<br>CONSULTA", "#fff3a0", "#1d4fb0"), (1.70, "PASTEL SIM,<br>MENTIRA NÃO", "#d8f0dc", "#1f5a3c"))):
        with s.em(x, 0.46, 0.355, 0.04 * (i - 1), -0.16, 0.05 * (i - 1)):
            s.caixa("papelao", (0, 0, -0.008), (0.72, 0.50, 0.012), 0.003)
            with s.em(0, 0.25, 0.001):
                s.arte(f"povo{i}", 0.70, 0.48, Q.bilhete(t, c, k), ppm=300)
    P.pipoca(s, -3.45, 1.72, 0.45)
    # tesouraria do comício
    K.mesa_escritorio(s, 1.65, 0.72, x=3.25, z=1.35, tampo="liso#f4f2ec~.4", pe="liso#5b6068~.4*.4", saia=None, gav=0, ry=0.0)
    with s.em(3.25, 0.74, 1.35):
        P.calculadora(s, 0.28, 0, 0.02, 0.2, 1.1, None, "2,6 mi"); K.papeis(s, -0.20, 0, 0.08, 4, 0.2, chave="doc2"); K.torre_papeis(s, -0.62, 0, 0.0, 0.18, 1, "doc4"); K.xicara(s, 0.62, 0, 0.16, pires=False)
        with s.em(-0.02, -0.34, 0.365):
            s.arte("tesouraria", 1.45, 0.42, Q.placa("Palco e som: R$ 1,4 mi", "#c8323c", "contratado 2,6 · declarado 2,0"), ppm=250)
    s.modelo("cadeira_plastica", 3.30, 0, 0.62, 0.1, 1.0)
    # confete
    g = np.random.default_rng(9); cs = ("#e8b84a", "#2a5be0", "#3f8f5a", "#c8323c", "#ffffff")
    for i in range(90):
        x, z, a = g.uniform(-3.2, 3.6), g.uniform(0.6, 3.2), g.uniform(0, PI)
        with s.em(x, 0.002, z, a):
            s.caixa(f"liso{cs[i % 5]}~.6", (0, 0, 0), (0.055, 0.003, 0.032), 0.0005, sem="b")
    s.info["pontos"] = {"faixa": [px + 2.32, 2.15, pz - 0.70], "planilha-palco": [3.35, 1.20, 1.40]}
    s.info["pessoas"] = [[1.05, 1.95]]; s.info["figurantes"] = [[-2.45, 1.05, PI + 0.1], [-1.25, 1.55, PI - 0.1], [0.35, 1.05, PI], [2.08, 0.95, PI + 0.15]]; s.info["gestor"] = [0.0, 2.55, 0.0]; s.info["aberta"] = 1; s.info["sonda"] = [0.4, 1.7, 1.6]


def palacio_presidencial(s):
    """Palácio: tapete que abafa passos, galeria de quem já sentou ali e uma cadeira maior que o orçamento."""
    md, vm, br = "mogno", "#8f1f2a", "liso#f8f2e4~.42"
    K.casca(s, "xadrez", "parede#f2e4c4", br, "N", janelas=[("N", -3.30, 1.45, 2.05, 0.38)], barra=(0.84, br), rodape=br, roda="liso#e3c678~.35*.3", h_rodape=0.14, vista="palacio", cor_porta=br, avanco=0.05)
    with s.parede("N", -3.30):
        K.par_cortinas(s, 1.45, 2.74, f"tecido{vm}", larg=0.42)
    # passadeira da porta até a mesa
    for a, b, c, d in ((-0.72, 0.72, -3.48, 2.95),):
        s.caixa("tecido#d8b45a", ((a + b) / 2 + 0.55, 0, (c + d) / 2), (b - a + 0.16, 0.008, d - c), 0.002, mapa=True); s.caixa(f"tecido{vm}", ((a + b) / 2 + 0.55, 0, (c + d) / 2), (b - a, 0.012, d - c - 0.12), 0.002, mapa=True)
    s.caixa("tecido#d8b45a", (-2.55, 0, 0.35), (3.95, 0.009, 3.75), 0.002, mapa=True); s.caixa(f"tecido{vm}", (-2.55, 0, 0.35), (3.79, 0.013, 3.59), 0.002, mapa=True); s.caixa("tecido#d8b45a", (-2.55, 0.012, 0.35), (3.45, 0.002, 3.25), 0.0005, mapa=False); s.caixa(f"tecido{vm}", (-2.55, 0.0135, 0.35), (3.37, 0.002, 3.17), 0.0005, mapa=False)
    # galeria: oito retratos e uma moldura à espera
    velho = lambda q, e, l: f'<div style="width:100%;height:100%;filter:sepia(.85) saturate(.7) contrast(.95) brightness(.95)">{Q.retrato(q, e, "#6a5a44", legenda=l)}</div>'
    gal = (("osvaldo", "serio", "Dr. Pompílio"), ("nelson", "ironico", "Cel. Anacleto"), ("marlene", "serio", "Dona Hermínia"), ("estevao", "serio", "Barão Eurico"), ("heitor", "serio", "Dr. Leôncio"), ("sonia", "serio", "Dona Quitéria"), ("cornelio", "serio", "Prof. Astolfo"))
    for i in range(8):                                                          # a vaga fica na frente, onde a cadeira não tapa
        with s.parede("W", -2.85 + (i % 4) * 0.98, 2.32 if i < 4 else 1.42):
            if i != 4:
                q, e, l = gal[i - (i > 4)]; K.quadro(s, f"ex{i}", 0.62, 0.70, velho(q, e, l), K.OURO, 0.055, 0.035, ppm=300)
            else:
                K.quadro(s, "vaga", 0.62, 0.70, '<div class="f c col" style="background:#2a2018;color:#e8c878"><div class="pd" style="font-size:24cqh;line-height:1">VOCÊ?</div><div class="b" style="font-size:9cqh;margin-top:3cqh">espaço reservado</div></div>', K.OURO, 0.055, 0.035, ppm=300)
    # a mesa e a cadeira grande
    K.mesa_executiva(s, 2.9, 1.20, x=-2.45, z=0.35, mat=md, couro="couro#6a1a22~.4", ry=PI / 2)
    s.caixa(md, (-3.92, 0, 0.35), (1.25, 0.14, 1.7), 0.012, mapa=False); s.caixa(f"tecido{vm}", (-3.92, 0.14, 0.35), (1.17, 0.010, 1.62), 0.002, mapa=False); s.modelo("cadeira_palacio", -3.80, 0.15, 0.35, PI / 2, 1.55)
    with s.em(-2.45, 0.7815, 0.35, PI / 2):
        K.placa_mesa(s, "PRESIDÊNCIA", "MANDATO COM PRAZO", 0.0, 0, 0.44, w=0.50); K.pasta(s, -0.42, 0, 0.12, 0.1, vm, "ESPAÇO FISCAL", 0.05); K.papeis(s, 0.02, 0, -0.10, 2, 0.03, chave="doc3"); K.caneta_tinteiro(s, 0.02, 0, 0.14); K.telefone(s, -1.10, 0, -0.18, PI + 0.3, "liso#c8323c~.35"); K.luminaria_banqueiro(s, -1.12, 0, 0.24, forca=6)
        K.caixa_papelao(s, 0.86, 0, 0.04, 0.50, 0.30, 0.40, -0.1, "9 PEDIDOS", True)
        g = np.random.default_rng(3)
        for i in range(9):
            with s.em(0.86 + g.uniform(-0.16, 0.16), 0.24 + 0.02 * i % 0.09, 0.04 + g.uniform(-0.10, 0.10), g.uniform(-1, 1), g.uniform(-0.5, 0.5), g.uniform(-0.5, 0.5)):
                s.caixa(("liso#f7f4ea~.7", "liso#f0e2c4~.7", "liso#e4ecf6~.7")[i % 3], (0, 0, 0), (0.20, 0.12, 0.004), 0.001); s.caixa("liso#c8323c~.4", (0.06, 0.07, 0.004), (0.03, 0.03, 0.002), 0.0005)
    for z in (-0.30, 1.00):
        s.modelo("cadeira_palacio", -1.20, 0.013, z, -PI / 2, 0.92)
    # colunas, tocheiros e cordão
    for x, z in ((-2.22, -3.12), (2.22, -3.12)):
        P.coluna(s, x, z)
    for x, z in ((-4.15, -1.75), (4.20, -2.55)):
        P.tocheiro(s, x, z)
    P.corda(s, [(1.62, -2.35), (1.62, -0.95), (1.62, 0.45)]); P.corda(s, [(-0.42, -2.35), (-0.42, -1.75)])
    # pacote de inaugurações
    with s.parede("N", 3.28, 1.90):
        K.quadro(s, "pacote", 1.62, 1.30, Q.tela("PACOTE DE INAUGURAÇÕES", Q.lista([("Previstas", "14", ""), ("Prontas", "5", Q.VERDE), ("A 70%, sem equipe", "9", Q.VERMELHO)], 10), cor="#8f1f2a", claro=True), K.OURO, 0.055, 0.035)
    # canto de audiência
    s.modelo("sofa_classico", 3.72, 0, 1.55, -PI / 2, 1.12); s.modelo("mesa_baixa", 2.62, 0, 1.55, 0, 0.62); s.modelo("xadrez_jogo", 2.62, 0.305, 1.55, 0.3, 0.8)
    K.pedestal(s, 4.05, -0.55, 0.95, 0.40, br); s.modelo("busto", 4.05, 0.95, -0.55, -0.35, 1.10)
    K.bandeira(s, -4.20, -0.95, "brasil", 1.2, 2.40); K.vaso(s, "ficus", 4.12, 2.92, 1.05)
    s.info["pontos"] = {"pasta-fiscal": [-2.33, 1.15, 0.77], "caixa-pedidos": [-2.41, 1.45, -0.51], "quadro-esplanada": [3.28, 2.05, -3.2]}
    s.info["pessoas"] = [[-0.35, 1.85], [1.05, 0.05], [1.35, 2.55]]; s.info["figurantes"] = [[2.55, -2.05, 0.2]]; s.info["gestor"] = [0.55, 1.15, 0.0]


def sala_situacao_nacional(s):
    """Sala de situação: o país em tela cheia, números que piscam e nenhum discurso."""
    ci, az = "#37d0ff", "liso#1b2f52~.42"
    K.casca(s, "carpete#3a4a6a", "parede#8d9fbe", az, "N", barra=(1.0, "liso#24365a~.5"), rodape="liso#151f36~.5", roda=f"liso{ci}!.35", vista="federal")
    fil = f'<div class="f c" style="min-width:0;min-height:0;overflow:hidden">{Q.mapa_brasil("calor", 12, pinos=[("DF", 3.4, "#37d0ff"), ("SP", 2.6, "#fff"), ("AM", 2.6, "#fff"), ("BA", 2.6, "#fff"), ("RS", 2.6, "#fff"), ("PA", 2.6, "#fff")])}</div>'
    with s.parede("W", 0.0, 1.72):
        K.videowall(s, "pais", 6.1, 2.02, Q.tela("FILA NACIONAL DE ESPERA", f'<div style="display:flex;flex-direction:column;justify-content:space-around;text-align:center"><div><div class="num" style="font-size:34cqh;color:#ffd34a">90</div><b style="font-size:6.4cqh">DIAS EM MÉDIA</b></div><div><div class="num" style="font-size:20cqh;color:#6fe0a0">60</div><b style="font-size:5.4cqh">META PROMETIDA</b></div></div>' + fil + Q.pan("Espera por especialidade (dias)", Q.barras([150, 140, 120], ["Oftalmo", "Ortopedia", "Cardio"], destaque=(0, 1, 2), corD="#ff8a5a")), cor="#1b2f52", sub="ao vivo", cols=".9fr 1.05fr 1.15fr"), 6, 2, ppm=170)
    with s.parede("N", 3.28, 1.98):
        K.tv(s, "meta", 2.20, 1.32, Q.tela("PROMETIDO × ENTREGUE", Q.lista([("Espera", "90 de 60 dias", "#ff8a7a"), ("Mutirões", "−12 dias", "#6fe0a0"), ("Telessaúde", "−6 dias", "#6fe0a0"), ("Hospitais", "2 de 10", "#ffc05a")], 8.6), cor="#1b2f52"))
    K.cartaz(s, "N", -2.62, 1.78, 0.92, 1.18, "silencio", Q.cartaz("Sem<br>discurso", "volume-x", "#c8323c", "aqui só dado"), K.CROMO)
    K.no_chao(s, "linha", 0.0, -2.62, 3.4, 0.40, f'<div class="f c pb" style="background:#0d1a33;color:{ci};font-size:34cqh;white-space:nowrap;border-top:7cqh solid {ci};border-bottom:7cqh solid {ci}">DISCURSO NÃO PASSA DESTA LINHA</div>', ppm=230)
    s.caixa(f"liso{ci}!.55", (-3.72, 0.0, 0.0), (0.035, 0.006, 6.2), 0.001); s.caixa(f"liso{ci}!.6", (-4.62, 0.62, 0.0), (0.02, 0.03, 6.1), 0.002)
    # duas filas de postos voltadas para o telão
    telas = [Q.tela("EXECUÇÃO", Q.barras([41, 38, 55, 12], ["Mutirão", "Tele", "Equipes", "Obras"], unid="%"), cor="#1b2f52"), Q.mapa_brasil("azul", 5).join(['<div class="f c" style="background:#0d1a33;padding:4cqh">', "</div>"]), Q.tela("RETORNO", Q.lista([("Mutirão", "−12 d", "#6fe0a0"), ("Tele", "−6 d", "#6fe0a0"), ("Obras", "em 4 anos", "#ff8a7a")], 10), cor="#1b2f52"), Q.sistema("Relatório final", "#1b2f52"), Q.tela("DADOS ABERTOS", Q.linha([[90, 84, 78, 72, 69, 66]], cores=("#37d0ff",)), cor="#1b2f52"), Q.tela("BALANÇO", Q.lista([("Cumpridas", "3", "#6fe0a0"), ("Parciais", "2", "#ffc05a"), ("Não", "2", "#ff8a7a")], 11), cor="#1b2f52")]
    for f, (x, z0) in enumerate(((-1.55, 0.35), (1.45, 0.55))):
        with s.em(x, 0, z0, -PI / 2):
            s.caixa("liso#e9edf3~.35", (0, 0.72, 0), (3.9, 0.035, 0.88), 0.010, mapa=False); s.caixa(az, (0, 0.0, 0.36), (3.8, 0.72, 0.05), 0.008); s.caixa(f"liso{ci}!.55", (0, 0.10, 0.388), (3.7, 0.018, 0.006), 0.002)
            for q in (-1, 0, 1):
                s.caixa(az, (q * 1.86, 0, 0), (0.05, 0.72, 0.80), 0.008)
        with s.em(x, 0.755, z0, -PI / 2):
            for i in range(3):
                px = -1.25 + i * 1.25
                for q in (-1, 1):
                    K.monitor(s, f"sit{(f * 3 + i + (q > 0)) % 6}", 0.50, telas[(f * 3 + i + (q > 0)) % 6], px + q * 0.27, 0, 0.16, PI - q * 0.16)
                K.teclado(s, px, 0, -0.18, PI)
            K.xicara(s, 0.62, 0, -0.14); K.papeis(s, -0.62, 0, -0.10, 3, 0.1, chave="doc2")
        for i in range(3):
            K.cadeira_giratoria(s, "tecido#2f6fc4", x=x + 0.92, z=z0 - 1.25 + i * 1.25, ry=-PI / 2 + 0.1 * (i - 1))
    with s.em(1.45, 0.756, -0.05, -PI / 2):
        K.pasta(s, 0.0, 0, -0.16, 0.1, "#c8323c", "MINUTA FINAL", 0.05)
    for i in range(3):
        K.rack(s, 4.28, -1.70 + i * 0.68, -PI / 2, 1.50)
    K.vaso(s, "pachira", 4.10, 2.90, 0.92); K.vaso(s, "filodendro", -4.10, -3.02, 0.8); K.lixeira(s, 0.30, 2.62, "liso#151f36~.5")
    s.info["pontos"] = {"painel-fila": [-4.45, 2.15, 0.0], "orcamento": [-1.60, 1.40, 0.35], "minuta": [1.50, 1.10, -0.05]}
    s.info["pessoas"] = [[-2.95, 1.85], [0.72, 3.05], [3.35, 0.95]]; s.info["figurantes"] = [[-0.65, -0.90, -PI / 2, 0.49], [2.70, -1.75, -0.4]]; s.info["gestor"] = [0.45, -1.80, 0.2]


SALAS = {"comite-campanha": comite_campanha, "estudio-debate": estudio_debate, "praca-comicio": praca_comicio, "palacio-presidencial": palacio_presidencial, "sala-situacao-nacional": sala_situacao_nacional}
