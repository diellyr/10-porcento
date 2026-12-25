"""Nível 6 — Ministério da Saúde."""
from __future__ import annotations

import math

import artes as Q
import kit as K
import pecas as P

PI = math.pi


def gabinete_ministro(s):
    """Gabinete do Ministro: janela para a Esplanada, pastas do dia e uma agenda que começou sem você."""
    md, az = "nogueira", "#1f3f7a"
    K.casca(s, "espinha#d8b48a", "parede#f3eee2", md, "S", janelas=[("W", -1.35, 1.35, 1.70, 0.75), ("W", 1.55, 1.35, 1.70, 0.75), ("N", 3.10, 2.45, 1.60, 0.85)], barra=(0.72, "liso#e9e2d2~.45"), rodape=md, vista="federal", avanco=0.05)
    for z in (-1.35, 1.55):
        with s.parede("W", z):
            K.par_cortinas(s, 1.35, 2.70, f"tecido{az}", larg=0.40)
    with s.parede("N", 3.10):
        K.par_cortinas(s, 2.45, 2.70, f"tecido{az}", larg=0.46)
    K.tapete(s, 0.35, 0.35, 4.9, 3.4, liso=f"tecido{az}", borda="tecido#d9b86a")
    # painel de madeira com o emblema
    with s.parede("N", 0.35):
        s.caixa(md, (0, 0.10, 0.012), (2.75, 2.62, 0.024), 0.006, mapa=True)
        for i in range(4):
            s.caixa(md, (-1.03 + i * 0.687, 0.18, 0.030), (0.62, 2.40, 0.018), 0.010)
        with s.em(0, 2.05, 0.042):
            s.torno(K.OURO, (0, 0, 0), [(0, 0), (0.36, 0), (0.36, 0.018), (0.33, 0.030), (0.30, 0.018), (0, 0.018)], 40, eixo="z"); s.torno(f"liso{az}~.35", (0, 0, 0.018), [(0, 0), (0.295, 0), (0.295, 0.004), (0, 0.004)], 36, eixo="z")
            for w, h in ((0.36, 0.115), (0.115, 0.36)):
                s.caixa(K.OURO, (0, -h / 2, 0.030), (w, h, 0.016 if w > h else 0.0165), 0.004)
        with s.em(0, 1.50, 0.041):
            s.arte("ministerio", 2.2, 0.27, Q.placa("Ministério da Saúde", az, "daqui saem as portarias"), ppm=300)
    # a estante do estudo e a agenda
    K.estante(s, 2.05, 2.45, 0.38, 5, md, x=-3.52, z=-3.13, recheio="misto", cores=["#1f3f7a", "#d9b86a", "#efe9da", "#7a2f2a"])
    with s.parede("N", -1.72, 1.95):
        K.tv(s, "agenda", 1.28, 1.05, Q.agenda("AGENDA DO MINISTRO", [("08:00", "Coletiva", "começou", "#ff8a7a"), ("08:00", "Outra coletiva", "começou", "#ff8a7a"), ("08:15", "Reunião", "sem você", "#ffc05a"), ("08:30", "Café", "adiado", "#9fb4e0"), ("09:00", "Assinar", "atrasado", "#ff8a7a")], az))
    # a mesa
    K.mesa_executiva(s, 3.0, 1.22, x=0.35, z=-1.10, mat=md, couro="couro#1b3564~.4"); K.cadeira_giratoria(s, "couro#1d1f26~.40", alto=True, x=0.35, z=-2.22, base=K.CROMO)
    with s.em(0.35, 0.7815, -1.10):
        K.placa_mesa(s, "MINISTRO", "EM EXERCÍCIO, CANSADO", 0.0, 0, 0.44, w=0.46); K.papeis(s, 0.0, 0, -0.14, 3, 0.04, chave="doc3"); K.caneta_tinteiro(s, 0.0, 0, 0.12); K.luminaria_banqueiro(s, -1.22, 0, 0.12, vidro="liso#1f3f7a~.15!.10", forca=6); K.telefone(s, 1.22, 0, -0.24, PI - 0.3, "liso#c8323c~.35"); K.xicara(s, 0.36, 0, -0.30)
        for i, (d, c) in enumerate((("SEG", "#1f3f7a"), ("TER", "#3f8f5a"), ("QUA", "#e0a83a"), ("QUI", "#e2701c"), ("SEX", "#c8323c"))):
            K.pasta(s, -0.66 + 0.012 * (i % 2), i * 0.042, 0.10, 0.10 * (-1) ** i, c, f"PASTA DE {d}", 0.04)
        K.pasta(s, 0.80, 0, 0.12, -0.12, "#23262d", "CADERNO", 0.035); K.papeis(s, 0.82, 0.037, 0.10, 2, 0.06, chave="doc6")
    for x, r in ((-0.40, 0.22), (1.10, -0.22)):
        K.cadeira_fixa(s, f"tecido{az}", x, 0.42, PI + r, K.CROMO, True)
    # sala de estar
    s.modelo("sofa_capitone", -3.98, 0, 0.10, PI / 2, 1.0); s.modelo("poltrona_madeira", -2.55, 0, 1.75, PI - 0.35, 0.95); s.modelo("mesa_centro", -2.78, 0, 0.10, 0, 1.0)
    with s.em(-2.78, 0.395, 0.10):
        K.xicara(s, 0.05, 0, 0.22); s.modelo("suculenta", -0.05, 0, -0.18, 0, 0.8); K.papeis(s, 0.0, 0, 0.0, 2, 0.1, chave="doc1")
    K.bandeira(s, -0.70, -2.92, "brasil", 0.4); K.bandeira(s, 1.92, -2.92, "saude", -0.1)
    # campanha de vacinação: a seringa e os cartazes
    with s.em(3.95, 0, -0.35):
        K.pedestal(s, 0, 0, 0.62, 0.50, md)
        with s.em(0, 0.62, 0, 0.5, 0, 0.16):
            s.cil("liso#eef4f6~.10", (0, 0.24, 0), 0.105, 0.52, seg=24); s.cil("liso#5cc3e8~.12", (0, 0.245, 0), 0.098, 0.30, seg=24); s.cil("liso#f4f5f7~.3", (0, 0.76, 0), 0.030, 0.26, seg=14); s.cil("liso#f4f5f7~.3", (0, 1.02, 0), 0.085, 0.022, seg=22); s.cil("liso#f4f5f7~.3", (0, 0.76, 0), 0.150, 0.022, seg=24); s.torno("liso#f4f5f7~.3", (0, 0.12, 0), [(0.030, 0), (0.045, 0.05), (0.104, 0.12)], 20); s.cil("escovado#d8dde2~.2", (0, 0.0, 0), 0.008, 0.13, seg=8)
            for i in range(6):
                s.caixa("liso#1c2333~.5", (0, 0.32 + i * 0.065, 0.1035), (0.07 if i % 2 else 0.045, 0.006, 0.006), 0.001)
        with s.em(0, 0.33, 0.222):
            s.arte("vacina", 0.40, 0.28, Q.cartaz("Vacina<br>em dia", "syringe", "#17a493"), ppm=330)
    K.vaso(s, "pachira", 4.10, 2.80, 0.95); K.vaso(s, "samambaia", 3.95, -2.75, 0.95); K.lixeira(s, 2.15, -0.45, "liso#1d1f26~.5")
    with s.em(no="x_luxo"):                                                      # pedestal do troféu "Gestor do Ano"
        K.pedestal(s, -4.2, 1.75, 0.86, 0.46, "marmore#f4efe4", K.OURO)
    s.info["luxo"] = [[-4.2, 0.86, 1.75, 0.9], [-0.35, 0, 2.85, -0.35], [4.2, 0, 1.35, 0.3], [1.65, 0, 2.85, -0.4], [2.75, 0, 2.45, 0.3], [2.65, 0, -2.35, 0.0], [-1.65, 0, 0.35, 1.2]]
    s.info["pontos"] = {"estante": [-3.52, 1.75, -3.0], "pasta-dia": [-0.31, 1.20, -1.0], "caderno": [1.15, 1.05, -0.98], "mesa": [0.42, 1.30, -1.05]}
    s.info["pessoas"] = [[1.75, 1.55], [-0.75, 1.45], [0.55, 2.35], [2.85, 0.85]]; s.info["figurantes"] = [[-1.52, -1.75, 0.6]]; s.info["gestor"] = [-2.10, 2.55, 0.25]


def sala_crise(s):
    """Sala de crise: mapa do surto na mesa, estoque caindo na tela e as más notícias em ordem alfabética."""
    vm, ch = "liso#b3262f~.42", "#3a434e"
    K.casca(s, "carpete#4a5460", "parede#c3cad1", vm, "S", barra=(1.0, f"liso{ch}~.5"), rodape="liso#23282f~.5", roda=vm, vista="cidade", janelas=[("W", 2.60, 1.0, 1.15, 1.35)])
    criticos = ("AM", "PA", "MA", "PI", "BA", "SP", "RJ", "MG", "PR"); dest = {u: "#d8323c" for u in criticos}
    with s.parede("N", -1.05, 1.80):
        K.videowall(s, "surto", 5.1, 1.74, Q.tela("SURTO ZÉFIRO-9 · BOLETIM DO DIA", Q.pan("Casos (dobra a cada 6 dias)", Q.linha([[1.1, 2.2, 4.6, 9.2, 18.4]], cores=("#ff6a5a",))) + f'<div class="f c" style="min-width:0;min-height:0;overflow:hidden">{Q.mapa_brasil("escuro", 2, destaque=dest)}</div>' + '<div style="display:grid;grid-template-columns:1fr 1fr;gap:2cqh;min-height:0">' + "".join(f'<div class="f c col" style="background:rgba(130,150,190,.16);border-radius:2cqh"><div class="num" style="font-size:17cqh;color:{c}">{v}</div><b style="font-size:5cqh">{t}</b></div>' for v, t, c in (("9/27", "ESTADOS", "#ff8a7a"), ("18,4 mil", "CASOS", "#ffc05a"), ("78%", "UTI OCUPADA", "#ff8a7a"), ("1,8%", "LETALIDADE", "#cfe0ff"))) + "</div>", cor="#8a1f28", sub="ao vivo", cols="1fr .8fr 1.3fr"), 4, 2, ppm=185)
    with s.parede("N", 3.30, 1.88):
        K.tv(s, "estoque", 2.15, 1.26, Q.tela("ESTOQUE ESTRATÉGICO", Q.barras([25, 9], ["Ritmo normal", "Ritmo do surto"], destaque=1, corD="#ff6a5a", unid=" dias") + '<div class="b" style="font-size:6cqh;color:#ffb3a8">3 estados com menos de 5 dias</div>', cor="#8a1f28", rows="1fr auto"))
    with s.parede("W", 1.20, 1.96):
        K.tv(s, "onco", 1.45, 0.98, Q.tela("FILA DE ONCOLOGIA", Q.rosca(45, "45%", "#ff6a5a") + Q.lista([("Esperando", "4.200", ""), ("+ de 60 dias", "1.900", "#ff8a7a")], 9), cor="#8a1f28", cols="1fr 1.3fr"))
    with s.parede("W", 1.20, 2.62):
        K.quadro(s, "dia12", 1.45, 0.30, Q.digital("DIA 12", "#ff4a3c", "", "#0b0c10"), K.PRETO, 0.02, 0.05, brilho=0.35)
    # más notícias em ordem alfabética
    K.estante(s, 2.35, 1.62, 0.36, 4, "liso#dfe3e7~.45", x=-4.46, z=0.52, ry=PI / 2, recheio="az", cores=["#b3262f", "#3a434e", "#e0a83a", "#d6dade"], cornija=False)
    for j in range(4):
        for i, l in enumerate(("ABC", "DEF", "GHI", "JKL", "MNO", "PQR", "STU", "V–Z")[j * 2:j * 2 + 2]):
            with s.em(-4.274, 0.10 + (3 - j) * 0.378 + 0.018, 0.52 + 0.58 - i * 1.16, PI / 2):
                s.arte(f"let{j}{i}", 0.30, 0.075, Q.placa(l, "#b3262f"), ppm=330)
    K.cartaz(s, "W", -0.52, 1.92, 1.75, 0.30, "mas", Q.placa("Más notícias (de A a Z)", ch, "favor devolver na letra certa"))
    # a mesa do mapa
    mx, mz, w = 0.45, 0.0, 2.10
    s.caixa("liso#23282f~.45", (mx, 0, mz), (1.5, 0.10, 1.5), 0.02); s.caixa(f"liso{ch}~.42", (mx, 0.10, mz), (1.7, 0.62, 1.7), 0.03); s.caixa("liso#ff5a4a!.35", (mx, 0.722, mz), (w + 0.12, 0.016, w + 0.02), 0.004); s.caixa("liso#e9edf1~.35", (mx, 0.738, mz), (w + 0.26, 0.055, w + 0.16), 0.016)
    with s.em(mx, 0.7945, mz, rx=-PI / 2):
        s.arte("mapamesa", w, w * 0.985, f'<div class="f c" style="background:#dde5ea;padding:2cqh">{Q.mapa_brasil("azul", 8, destaque={u: "#e0525a" for u in criticos}, borda="#f4f8fb", esp=3)}</div>', ppm=360)
    cen = Q.centros_brasil(); lado = w * 0.985 * 0.96
    for u, h in zip(criticos, (0.10, 0.12, 0.16, 0.10, 0.20, 0.34, 0.24, 0.22, 0.14)):
        px, pz = mx + (cen[u][0] / 100 - 0.5) * lado * 1.0125, mz + (cen[u][1] / 100 - 0.5) * lado; s.cil("liso#c8323c~.3", (px, 0.795, pz), 0.034, h, seg=16); s.esfera("liso#ff6a5a!.25", (px, 0.795 + h + 0.022, pz), 0.030, 10)
    K.notebook(s, mx + 0.80, 0.794, mz + 0.72, 0.35, "matriz", Q.tela("MATRIZ DE PRIORIDADE", Q.lista([("Críticos", "16", "#ff8a7a"), ("No pacote", "5", "#6fe0a0"), ("Fora", "11", "#ff8a7a")], 11), cor="#8a1f28"))
    for x, z in ((-0.82, 0.74), (-0.62, 0.88), (-0.88, 0.94), (0.92, -0.86), (0.34, 0.92)):
        K.xicara(s, mx + x, 0.794, mz + z)
    for i in range(3):
        K.caixa_papelao(s, mx - 0.84, 0.794 + i * 0.042, mz - 0.74, 0.38, 0.04, 0.38, 0.12 * i, None, cor="#f2e6cf")
    for x, z, r in ((-0.45, -1.62, 0.0), (1.35, -1.62, 0.0), (-1.30, 0.55, PI / 2), (2.20, -0.35, -PI / 2)):
        K.cadeira_giratoria(s, "tecido#b3262f", x=x, z=z, ry=r)
    # café frio, modelo do vírus e a cama do plantão
    K.cafe(s, -3.95, -2.90, 0.0, 1.15, "liso#dfe3e7~.45", "liso#3a434e~.4")
    with s.em(-3.62, 1.32, -2.72, 0.15):
        s.caixa("liso#f7f4ea~.6", (0, -0.41, 0), (0.30, 0.15, 0.004), 0.001)
        with s.em(0, -0.335, 0.0025):
            s.arte("friocafe", 0.29, 0.14, Q.placa("Café (frio)", "#4a6a8a"), ppm=360)
    K.pedestal(s, 3.95, -1.35, 0.80, 0.46, "liso#dfe3e7~.45", K.CROMO); P.virus(s, 3.95, 1.16, -1.35, 0.24)
    with s.em(3.95, 0.46, -1.146):
        s.arte("zefiro", 0.38, 0.16, Q.placa("Zéfiro-9", "#b3262f", "modelo ampliado"), ppm=330)
    P.maca(s, 3.35, 2.55, PI / 2, "tecido#5a6a4a"); s.modelo("maleta_medica", 2.05, 0, 2.95, 0.3, 1.0)
    K.vaso(s, "samambaia", -4.05, 2.85, 0.95); K.lixeira(s, -1.55, 1.65, "liso#23282f~.5"); s.modelo("megafone", mx + 0.30, 0.794, mz - 0.92, 0.4, 0.8)
    s.info["pontos"] = {"painel-surto": [-1.05, 2.1, -3.2], "painel-estoque": [3.30, 2.05, -3.2], "mesa-dados": [1.25, 1.15, 0.72]}
    s.info["pessoas"] = [[-2.20, 0.10], [0.25, 1.85], [-1.95, 2.10], [2.55, 0.95]]; s.info["figurantes"] = [[-0.45, -1.60, 0.0, 0.49], [1.35, -1.60, 0.0, 0.49], [-2.75, -1.95, 0.5], [3.35, 2.55, PI / 2]]; s.info["gestor"] = [1.55, 2.35, 0.1]


def casa_governo(s):
    """Gabinete presidencial: sofás para conversa difícil, bandeira atrás da cadeira e o relógio que ninguém olha."""
    md, vd, br = "mogno", "#2f5d45", "liso#f7f1e2~.42"
    K.casca(s, "tabua#caa071", "parede#f3e9cf", br, "S", janelas=[("N", -1.55, 1.02, 2.05, 0.38), ("N", 0.35, 1.30, 2.05, 0.38), ("N", 2.25, 1.02, 2.05, 0.38), ("W", 1.75, 1.10, 1.70, 0.72)], barra=(0.86, br), rodape=br, roda="liso#e6cf8f~.4*.2", h_rodape=0.14, vista="palacio", avanco=0.05)
    for x, w in ((-1.55, 1.02), (0.35, 1.30), (2.25, 1.02)):
        with s.parede("N", x):
            K.par_cortinas(s, w, 2.74, "tecido#c9a03f", larg=0.27)
    with s.parede("W", 1.75):
        K.par_cortinas(s, 1.10, 2.74, "tecido#c9a03f", larg=0.30)
    # tapete redondo com estrela
    for r, dentro, c, h in ((2.05, 1.93, "tecido#b98f35", 0.008), (1.93, 1.52, f"tecido{vd}", 0.010), (1.52, 1.46, "tecido#efe3c3", 0.012), (1.46, 0.0, f"tecido{vd}", 0.014)):      # anéis: um disco por cima do outro deixaria a luz do meio no escuro
        s.torno(c, (0.55, 0.0, 0.75), [(r, 0.0005), (r, h), (dentro, h)], 64, mapa=True)
    s.prisma("tecido#d9b04a", [(0.55 + (0.92 if k % 2 == 0 else 0.38) * math.sin(k * PI / 5), 0.75 - (0.92 if k % 2 == 0 else 0.38) * math.cos(k * PI / 5)) for k in range(10)], 0.017, r=0.002, mapa=False)
    # a mesa, a cadeira e as bandeiras logo atrás
    K.mesa_executiva(s, 3.0, 1.22, x=0.35, z=-1.35, mat=md, couro="couro#1f4a35~.4"); K.cadeira_giratoria(s, "couro#4a1c18~.38", alto=True, x=0.35, z=-2.42, base=K.OURO)
    for x, b, r in ((-0.52, "brasil", 0.45), (1.22, "brasil", -0.25)):
        K.bandeira(s, x, -2.98, b, r, 2.45)
    with s.em(0.35, 0.7815, -1.35):
        K.placa_mesa(s, "PRESIDENTE AUGUSTO", "ESCUTA MUITO, PROMETE MAIS", 0.0, 0, 0.44, w=0.56); K.torre_papeis(s, -0.98, 0, 0.06, 0.34, 2, "doc1"); K.papeis(s, -0.42, 0, 0.10, 5, 0.12, chave="doc1"); K.papeis(s, 0.05, 0, -0.16, 2, 0.03, chave="doc3"); K.caneta_tinteiro(s, 0.05, 0, 0.10); K.telefone(s, 1.18, 0, -0.18, PI - 0.3, "liso#c8323c~.35"); K.luminaria_banqueiro(s, 0.88, 0, 0.18, forca=6); K.xicara(s, 0.46, 0, -0.26); K.pasta(s, 0.50, 0, 0.16, 0.12, vd, "EMENDAS: 38", 0.05)
    # os sofás da conversa difícil
    s.modelo("sofa_classico", -4.02, 0, 0.75, PI / 2, 1.08); s.modelo("sofa_classico", -1.95, 0, 0.75, -PI / 2, 1.08); K.mesinha_centro(s, -2.99, 0.75, 0.62, 1.15, 0.42, md, "marmore")
    with s.em(-2.99, 0.44, 0.75):
        s.modelo("xadrez_jogo", 0.0, 0, -0.18, 0.2, 0.9); K.xicara(s, 0.08, 0, 0.32); K.xicara(s, -0.12, 0, 0.40)
    # a paisagem sobre o sofá
    with s.parede("W", -0.75, 1.76):
        K.quadro(s, "paisagem", 2.35, 1.12, f'<div style="width:100%;height:100%;position:relative;overflow:hidden"><img src="{Q._vista("serra")}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;filter:sepia(.28) saturate(1.05) contrast(1.06)"></div>', K.OURO, 0.075, 0.045, ppm=230)
        with s.em(0, -0.70, 0.012):
            s.arte("legenda", 0.62, 0.085, Q.rotulo("O orçamento, visto de longe"), ppm=420)
    # o relógio, o quadro de recados e o aparador
    s.modelo("relogio_pendulo", 4.12, 0, -3.05, -0.05, 1.12)
    with s.parede("N", -3.38, 1.85):
        K.mural(s, 1.85, 1.32, [("cg1", 0.56, 0.76, -0.56, 0.12, Q.doc("CORTE UNIFORME", carimbo="3% PRA TODOS", semente=61)), ("cg2", 0.62, 0.44, 0.14, 0.30, Q.bilhete("16 votos.<br>É só isso que falta.", "#fff3a0")), ("cg3", 0.56, 0.42, 0.14, -0.26, Q.bilhete("Reunião difícil<br>às 15h (sofá)", "#cfe8ff", "#1d4fb0")), ("cg4", 0.34, 0.50, 0.68, 0.10, Q.santinho("goncalo", "GONÇALO", "10", "líder", Q.LARANJA, "#ffd34a"))], moldura=K.OURO, n=6)
    s.modelo("aparador", 4.28, 0, 0.55, -PI / 2, 0.92)
    for i, (q, e) in enumerate((("augusto", "feliz"), ("helena", "serio"), ("goncalo", "feliz"))):
        with s.em(4.26, 0.63, 0.02 + i * 0.50, -PI / 2 + 1.05, -0.18):
            K.quadro(s, f"foto{i}", 0.26, 0.32, Q.retrato(q, e, "#8a9a7a"), K.OURO, 0.02, 0.018, ppm=420)
    K.pedestal(s, 3.30, -3.02, 1.05, 0.36, br); s.modelo("busto", 3.30, 1.05, -3.02, 0.05, 1.05)
    K.vaso(s, "ficus", -4.18, -1.05, 1.15); K.vaso(s, "pachira", 4.10, 2.80, 0.95); K.vaso(s, "calathea", -4.12, 2.90, 1.0); K.lixeira(s, 2.25, -0.80, "liso#4a1c18~.5")
    K.cadeira_fixa(s, "couro#5a2a20~.42", 1.10, 0.10, PI - 0.25, K.LATAO, True)
    s.info["pontos"] = {"mural": [-3.38, 2.0, -3.2], "oficios": [-0.35, 1.25, -1.25]}
    s.info["pessoas"] = [[1.55, 1.10], [-0.25, 1.55]]; s.info["figurantes"] = [[-3.90, 0.42, PI / 2, 0.44], [-2.07, 1.08, -PI / 2, 0.44]]; s.info["gestor"] = [2.65, 1.95, 0.0]


def plenario(s):
    """Plenário do Congresso: uma luz para cada voto, fileiras curvas e microfones à espera."""
    md, az = "nogueira", "carpete#2f4f92"
    K.casca(s, az, "parede#efe8d8", md, "N", barra=(1.25, md), rodape=md, roda=md, vista="federal", cor_porta=md)
    K.ripado(s, 0.0, 6.6, 2.72, md, lado="W", friso=K.OURO)
    with s.parede("W", 0.0, 2.08, 0.055):
        K.videowall(s, "votos", 4.9, 1.30, Q.plenario513("ORÇAMENTO DA SAÚDE", 241, 257, 16, "#1f3f7a"), 5, 2, ppm=215)
    # mesa diretora em dois degraus
    s.caixa(md, (-3.85, 0, 0.0), (1.60, 0.40, 4.7), 0.01, mapa=False); s.caixa("carpete#3a5ea8", (-3.85, 0.40, 0.0), (1.56, 0.012, 4.66), 0.003, mapa=True); s.caixa(md, (-2.92, 0, 0.0), (0.32, 0.20, 3.2), 0.008, mapa=False); s.caixa("carpete#3a5ea8", (-2.92, 0.20, 0.0), (0.30, 0.012, 3.16), 0.003, mapa=False)
    with s.em(0, 0.41, 0):
        P.bancada(s, -3.42, 0.0, PI / 2, 3.7, 4, md, 0.56, 0.78, nomes=[("1ª SECRETARIA", "lê a ata"), ("RELATOR", "relata"), ("PRESIDÊNCIA", "manda aguardar"), ("2ª SECRETARIA", "lê também")])
        for i in range(4):
            K.cadeira_giratoria(s, "couro#4a2f1c~.42", x=-4.12, z=1.39 - i * 0.925, ry=PI / 2)
    P.tribuna(s, -2.05, 2.05, PI / 2 + 0.35, "tribuna", Q.cartaz("Pela<br>ordem!", "mic", "#1f3f7a", "3 minutos"), md, 0.80, 1.12, 2)
    # fileiras curvas: todos olham para a mesa
    cx, lug = -4.2, []
    for r, a0, a1, n, nv in ((4.35, -0.36, 0.66, 6, 0.0), (5.72, -0.37, 0.478, 7, 0.10), (7.05, -0.355, 0.392, 7, 0.20)):
        lug.append(P.fileira(s, cx, 0.0, r, a0, a1, n, md, carpete="carpete#36599f", nivel=nv))
    # relatório das emendas e bandeiras
    with s.parede("N", 3.30, 1.92):
        K.tv(s, "rastro", 2.15, 1.26, Q.tela("DÁ PARA RASTREAR?", Q.barras([88, 22], ["Com projeto", "Porteira fechada"], unid="%", destaque=1, corD="#ff6a5a"), cor="#1f3f7a", sub="emendas do ano passado"))
    K.mesa_escritorio(s, 1.05, 0.58, x=-1.15, z=0.15, tampo=md, pe=K.LATAO, saia=None, gav=0, ry=PI / 2)
    with s.em(-1.15, 0.74, 0.15, PI / 2):
        K.torre_papeis(s, -0.32, 0, 0.0, 0.26, 2, "doc5"); K.pasta(s, 0.08, 0, 0.02, 0.1, "#1f3f7a", "RELATÓRIO", 0.05); K.papeis(s, 0.36, 0, 0.0, 3, 0.1, chave="doc2")
    K.bandeira(s, -4.20, -2.82, "brasil", 0.9, 2.35); K.bandeira(s, -4.20, 2.80, "saude", 1.2, 2.35)
    with s.parede("N", -3.30, 2.02):
        K.quadro(s, "ordemdia", 1.95, 1.05, Q.tela("ORDEM DO DIA", Q.lista([("Orçamento da Saúde", "agora", Q.VERDE), ("Questões de ordem", "sempre", Q.LARANJA), ("Discursos", "87 inscritos", Q.VERMELHO)], 9), cor="#1f3f7a", claro=True), md, 0.045, 0.03)
    s.info["pontos"] = {"painel-votacao": [-4.45, 2.25, 0.0], "relatorios": [-1.15, 1.25, 0.15]}
    s.info["pessoas"] = [[-1.35, -1.15], [-1.10, 1.55]]; a, b, c = lug[0][1], lug[0][4], lug[1][3]; s.info["figurantes"] = [[round(p[0], 3), round(p[1], 3), round(p[2], 3), 0.49] for p in (a, b, c)]; s.info["gestor"] = [-0.35, -2.25, 0.3]


def fazenda(s):
    """Metas fiscais: tesoura na parede, calculadora que nunca desliga e cada real com dono e prazo."""
    md, vd = "carvalho#b98d5e", "#1f5a45"
    K.casca(s, "carpete#4f6a5c", "parede#ecefe4", f"liso{vd}~.42", "N", janelas=[("W", 2.45, 1.25, 1.55, 0.95)], barra=(1.0, "liso#d5dccd~.5"), rodape=f"liso{vd}~.45", roda=f"liso{vd}~.42", vista="federal")
    with s.parede("N", 3.28, 1.88):
        K.videowall(s, "meta", 2.45, 1.50, Q.tela("META FISCAL DO ANO", Q.linha([[0, -.08, -.14, -.22, -.31, -.38, -.45]], cores=("#ff6a5a",), meta=-.25) + '<div style="display:flex;justify-content:space-around;font-size:8cqh;font-weight:800"><span style="color:#ffd34a">meta −0,25%</span><span style="color:#ff8a7a">projeção −0,45%</span></div>', cor=vd, sub="% do PIB", rows="1fr auto"), 2, 2)
    with s.parede("N", -3.28, 1.90):
        K.quadro(s, "decreto", 2.25, 1.32, Q.tela("MINUTA DO DECRETO", Q.rosca(78, "78%", vd, "#e8b84a") + Q.lista([("Obrigatórias", "78%", vd), ("Discricionárias", "22%", "#b07a10"), ("Bloqueio de 15%", "3,3%", Q.VERMELHO)], 8.4), cor=vd, claro=True, cols="1fr 1.5fr"), "nogueira", 0.045, 0.03)
    # a tesoura do corte linear
    with s.parede("W", 0.0, 0):
        s.caixa("nogueira", (0, 0.98, 0.02), (1.55, 1.75, 0.04), 0.014); s.caixa(f"tecido{vd}", (0, 1.05, 0.034), (1.41, 1.61, 0.02), 0.004)
        with s.em(0, 1.92, 0.045):
            P.tesourao(s, 0.98)
        with s.em(0, 1.135, 0.046):
            s.arte("corte", 1.05, 0.17, Q.placa("Corte linear: 3%", "#c8323c", "em caso de meta, quebre o vidro"), ppm=300)
    # a mesa e a calculadora com quilômetros de fita
    K.mesa_escritorio(s, 2.7, 0.95, x=-0.55, z=-0.55, tampo=md, pe=K.GRAFITE, saia=md, gav=0, ry=0.0); K.cadeira_giratoria(s, f"couro{vd}~.42", alto=True, x=-0.55, z=-1.42, base=K.CROMO)
    with s.em(-0.55, 0.74, -0.55):
        K.monitor(s, "tela_mf", 0.60, Q.tela("PROJEÇÃO", Q.barras([97, 98, 99, 101], ["1º tri", "2º tri", "3º tri", "4º tri"], destaque=3, corD="#ff6a5a"), cor=vd), -0.92, 0, 0.12, PI + 0.3); K.teclado(s, -0.80, 0, -0.24, PI); K.pasta(s, 0.02, 0, 0.18, 0.08, "#c8323c", "CORTE 3%", 0.05); K.papeis(s, 0.02, 0, -0.22, 3, 0.05, chave="doc2"); K.xicara(s, 0.36, 0, -0.26); s.modelo("porta_lapis", 0.38, 0, 0.30, 0, 1.0)
        P.calculadora(s, 0.92, 0, 0.0, 0.30, 1.75, [(-0.05, 0.128, -0.135), (-0.05, 0.155, -0.06), (-0.05, 0.10, 0.10), (-0.05, 0.02, 0.24), (-0.04, -0.12, 0.30), (-0.02, -0.33, 0.33), (0.02, -0.416, 0.44), (0.12, -0.420, 0.70), (0.02, -0.417, 0.98), (-0.30, -0.419, 1.12), (-0.55, -0.416, 1.34), (-0.42, -0.419, 1.62), (-0.05, -0.417, 1.74)])
    # cofrinho, cofre e barras
    K.pedestal(s, 2.60, -0.35, 0.72, 0.62, "nogueira"); P.cofrinho(s, 2.60, 0.72, -0.35, -0.55, 1.35)
    with s.em(2.60, 0.40, -0.075):
        s.arte("reserva", 0.50, 0.24, Q.placa("Reserva", vd, "não balançar"), ppm=330)
    for i in range(16):
        a = i * 2.4; r = 0.16 + 0.018 * i; s.torno(K.OURO, (2.60 + r * math.cos(a) * 1.3, 0.0, 0.42 + r * math.sin(a) * 0.6), [(0, 0), (0.038, 0), (0.040, 0.004), (0.038, 0.009), (0, 0.009)], 14)
    # a balança: promessas de um lado, dinheiro do outro
    K.pedestal(s, -2.35, 2.62, 0.62, 0.50, "nogueira"); P.balanca_justica(s, -2.35, 0.62, 2.62, 0.35, 1.75, 0.24)
    with s.em(-2.35, 0.34, 2.843):
        s.arte("balanca", 0.40, 0.20, Q.placa("Promessas × caixa", vd), ppm=330)
    with s.em(-2.35, 0.62, 2.62, 0.35):
        px, py = 0.24 * 1.75 * math.cos(0.24), 1.75 * (0.525 - 0.24 * math.sin(0.24) - 0.262); K.pasta(s, -px, py, 0.0, 0.3, "#c8323c", "PROMESSAS", 0.05); K.pasta(s, -px, py + 0.05, 0.0, 0.1, "#e0a83a", "MAIS UMA", 0.04); s.torno(K.OURO, (px, 1.75 * (0.525 + 0.24 * math.sin(0.24) - 0.262), 0), [(0, 0), (0.035, 0), (0.035, 0.012), (0, 0.012)], 14)
    # arquivo de planilhas e a mesa da equipe
    K.estante(s, 2.0, 2.3, 0.36, 5, "nogueira", x=-4.46, z=2.15, ry=PI / 2, recheio="az", cores=[vd, "#d8b24a", "#d5dccd"])
    K.arquivo_aco(s, 4.28, -1.55, 0.0, "liso#8aa396~.42*.35", 4)
    K.mesa_escritorio(s, 2.3, 0.78, x=3.35, z=1.85, tampo=md, pe=K.GRAFITE, saia=None, gav=0, ry=PI)
    with s.em(3.35, 0.74, 1.85, PI):
        for i, px in enumerate((-0.55, 0.55)):
            K.monitor(s, f"eq{i}", 0.54, (Q.sistema("Planilhas", vd), Q.tela("QUEM PEDIU?", Q.tabela(["Pasta", "R$"], [["Obras", "4,0%"], ["Viagens", "1,5%"], ["Estudos", "1,0%"]], "9cqh"), cor=vd))[i], px, 0, 0.12, PI); K.teclado(s, px, 0, -0.18, PI)
        K.torre_papeis(s, 1.0, 0, 0.0, 0.24, 1, "doc2"); K.xicara(s, 0.0, 0, -0.10)
    for x in (2.80, 3.90):
        K.cadeira_giratoria(s, f"tecido{vd}", x=x, z=2.70, ry=PI)
    K.cartaz(s, "W", -2.15, 2.62, 1.9, 0.22, "dono", Q.placa("Cada real tem dono e prazo", vd)); K.vaso(s, "filodendro", 4.20, -2.95, 0.9); K.lixeira(s, 1.35, -1.05, f"liso{vd}~.5"); s.modelo("relogio_mesa", 4.28, 1.33, -1.55, 0.1, 1.0)
    s.info["pontos"] = {"painel-meta": [3.28, 2.05, -3.2], "quadro-decretos": [-3.28, 2.05, -3.2], "pasta-cortes": [-0.53, 1.15, -0.37]}
    s.info["pessoas"] = [[-2.05, 0.95]]; s.info["figurantes"] = [[2.80, 2.68, PI, 0.49], [-3.35, 1.45, -0.9]]; s.info["gestor"] = [0.95, 2.30, 0.0]


SALAS = {"gabinete-ministro": gabinete_ministro, "sala-crise": sala_crise, "casa-governo": casa_governo, "plenario": plenario, "fazenda": fazenda}
