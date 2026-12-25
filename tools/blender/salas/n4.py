"""Nível 4 — Estado."""
from __future__ import annotations

import math

import artes as Q
import kit as K
import pecas as P

PI = math.pi
REGIOES, CORES5 = ["Litoral", "Vale", "Serra", "Metropolitana", "Sertão"], ["#9cc7a0", "#e6c27a", "#d99a7a", "#8fb3d9", "#c7a6d1"]


def gabinete_estadual(s):
    """Gabinete da Secretaria Estadual: mapa das obras atrás da mesa, janelas altas e pastas que não param de chegar."""
    par, trim, vel = "parede#efe9dc", "nogueira", "tecido#0f6e64"
    K.casca(s, "espinha", par, trim, "S", janelas=[("W", -1.15, 1.45, 1.55, 0.85), ("W", 1.35, 1.45, 1.55, 0.85), ("N", 3.55, 1.35, 1.45, 0.95)], barra=(0.86, "nogueira"), rodape="nogueira", roda="nogueira", vista="cidade", avanco=0.05)
    K.tapete(s, 0.4, 0.15, 5.0, 3.5)
    with s.parede("W", -1.15):
        K.par_cortinas(s, 1.45, 2.62, vel)
    with s.parede("W", 1.35):
        K.par_cortinas(s, 1.45, 2.62, vel)
    with s.parede("N", 3.55):
        K.par_cortinas(s, 1.35, 2.62, vel, larg=0.42)
    # painel de madeira com o mapa das obras do estado
    with s.parede("N", 0.4):
        for i in range(5):
            s.caixa("nogueira", (-1.56 + i * 0.78, 0.0, 0.03), (0.765, 2.66, 0.05), 0.01)
        s.caixa(K.OURO, (0, 2.62, 0.05), (3.92, 0.02, 0.03), 0.004)
    with s.parede("N", 0.4, 1.80, 0.058):
        K.quadro(s, "mapa_obras", 1.95, 1.22, Q.tela("OBRAS DO ESTADO", f'<div style="display:flex;gap:2cqw;min-height:0">{Q.mapa_regiao(41, REGIOES, CORES5, "papel", 620, 430, pinos=[(5, Q.VERMELHO), (4, Q.OURO), (4, Q.VERMELHO), (6, Q.VERDE), (5, Q.VERMELHO)], tam=5.4)}<div style="width:30%;font-size:5cqh;font-weight:700;line-height:1.35;display:flex;flex-direction:column;justify-content:center;gap:2.6cqh"><div><b style="color:{Q.VERDE}">●</b> pronta: 1</div><div><b style="color:{Q.OURO}">●</b> andando: 1</div><div><b style="color:{Q.VERMELHO}">●</b> “em breve”: 47</div><div class="mao" style="font-size:8cqh;color:{Q.VERMELHO};line-height:1">falta só o<br>10º aditivo!</div></div></div>', cor="#0f6e64", claro=True), moldura=K.OURO, m=0.045, prof=0.05, ppm=330)
    K.estante(s, 2.15, 2.42, 0.34, 5, x=-3.42, z=-3.17, recheio=lambda s, a, b, y, z, i: (K.pastas_az(s, a, b, y, 0, ["#0f6e64", "#c8323c", "#d8d4c8", "#c98a1e"], 0.315) if i in (2, 3, 6, 7) else K.livros(s, a, b, y, z, 0.31, 0.24)))
    # mesa
    K.mesa_executiva(s, 2.9, 1.2, x=0.4, z=-0.95, couro="couro#123a35~.4"); K.cadeira_giratoria(s, "couro#2a1a14~.4", alto=True, x=0.4, z=-2.05, base=K.CROMO)
    t = 0.7815
    with s.em(0.4, t, -0.95):
        K.monitor(s, "tela_sis", 0.58, Q.tela("PEDIDO DE ADITIVO", Q.tabela(["Obra", "Nº", "Valor"], [["Hospital", "10º", Q.chip("+ 10%", Q.VERMELHO)], ["Ala B", "7º", Q.chip("+ 10%", Q.VERMELHO)], ["Rampa", "4º", Q.chip("+ 10%", Q.VERMELHO)]], "8cqh"), cor="#0f6e64"), x=0.95, z=0.02, ry=PI - 0.35); K.teclado(s, 0.78, 0, -0.32, ry=PI - 0.2); K.telefone(s, -1.18, 0, -0.22, ry=PI + 0.3); K.luminaria_banqueiro(s, -0.98, 0, 0.30, forca=6)
        K.caneta_tinteiro(s, 0.0, 0, 0.16); K.papeis(s, 0.0, 0, -0.22, 3, 0.04, chave="doc3"); K.papeis(s, 0.30, 0, -0.18, 5, -0.12, chave="doc1"); K.pasta(s, -0.52, 0, 0.12, 0.18, "#c98a3a", "OBRA 047", 0.05); K.pasta(s, -0.50, 0.05, 0.13, -0.08, "#0f6e64", "ADITIVO 10", 0.035); K.xicara(s, 0.42, 0, 0.20); K.placa_mesa(s, "SECRETARIA DE ESTADO", "DA SAÚDE (E DAS OBRAS)", 0.0, 0, 0.42, w=0.52); K.torre_papeis(s, -1.17, 0, 0.18, 0.20)
    for x, r in ((-0.42, 0.22), (1.22, -0.22)):
        s.modelo("poltrona_madeira", x, 0, 0.62, PI + r, 0.95)
    K.bandeira(s, -1.62, -2.95, "brasil", 0.5); K.bandeira(s, 2.38, -2.95, "estado", 0.15)
    # estar
    s.modelo("sofa_capitone", -4.1, 0, 1.38, PI / 2, 1.0); s.modelo("mesa_centro", -3.02, 0, 1.38, 0, 0.92); s.modelo("poltrona_classica", -3.1, 0, 2.72, PI + 0.25, 0.92)
    with s.em(-3.02, 0.358, 1.38):
        K.xicara(s, 0.08, 0, 0.2); K.xicara(s, -0.1, 0, -0.08); s.modelo("garrafa_termica", 0.1, 0, -0.34); s.modelo("suculenta", -0.12, 0, 0.42, 0, 1.0)
    with s.em(-4.36, 0, -1.55, PI / 2):
        s.modelo("aparador", 0, 0, 0, 0, 0.92); y = 0.625
        s.modelo("busto", -0.78, y, 0, 0.1, 1.0); s.modelo("relogio_mesa", 0.1, y, 0, 0, 1.0); s.modelo("enciclopedia", 0.72, y, 0, 0, 0.9)
    # maquete do hospital prometido
    with s.em(3.72, 0, -1.15, -PI / 2):
        s.caixa("nogueira", (0, 0, 0), (1.5, 0.80, 0.74), 0.012); s.caixa(K.OURO, (0, 0.74, 0), (1.52, 0.02, 0.76), 0.004); s.caixa("grama", (0, 0.80, 0), (1.40, 0.02, 0.64), 0.004, mapa=False)
        for x, w, h, d in ((-0.28, 0.42, 0.30, 0.22), (0.12, 0.34, 0.17, 0.26), (0.42, 0.24, 0.12, 0.20)):
            s.caixa("liso#f4f3ee~.45", (x, 0.82, -0.04), (w, h, d), 0.004, mapa=False)
            for k in range(int(h / 0.055)):
                s.caixa("liso#4f7f94~.12", (x, 0.84 + k * 0.055, -0.04 + d / 2), (w * 0.9, 0.026, 0.004), 0.001)
        s.caixa("liso#c8323c~.4", (-0.28, 1.12, -0.03), (0.10, 0.03, 0.03), 0.002); s.caixa("liso#c8323c~.4", (-0.28, 1.085, -0.03), (0.03, 0.10, 0.03), 0.002); s.caixa("asfalto", (0.05, 0.82, 0.20), (1.2, 0.004, 0.12), 0.001)
        for i in range(9):
            s.esfera("grama", (-0.6 + (i * 0.37) % 1.25, 0.86 + 0.01 * (i % 3), 0.27 if i % 2 else -0.25), 0.035 + 0.008 * (i % 3), 8)
        with s.em(0, 0.62, 0.376):
            s.arte("mq", 0.9, 0.17, Q.placa("Hospital Estadual", "#0f6e64", "maquete aprovada · obra em breve"), ppm=300)
        for x in (-0.74, 0.74):
            for z in (-0.36, 0.36):
                s.caixa(K.CROMO, (x, 0.80, z), (0.012, 0.46, 0.012), 0.002)
        for z in (-0.36, 0.36):
            s.caixa(K.CROMO, (0, 1.25, z), (1.49, 0.012, 0.012), 0.002)
        for x in (-0.74, 0.74):
            s.caixa(K.CROMO, (x, 1.25, 0), (0.012, 0.012, 0.73), 0.002)
    # pastas que não couberam
    for i, (x, z, r) in enumerate(((2.32, -2.35, 0.2), (2.72, -2.2, -0.3), (2.5, -1.92, 0.5))):
        K.caixa_papelao(s, x, 0, z, 0.42, 0.30, 0.33, r, ["ADITIVOS", "OBRAS 24", "OBRAS 25"][i], aberta=i == 1)
    K.caixa_papelao(s, 2.42, 0.30, -2.3, 0.42, 0.28, 0.33, -0.15, "URGENTE")
    K.vaso(s, "pachira", 4.15, -2.75, 1.0); K.vaso(s, "ficus", -4.15, 2.75, 0.92); K.lixeira(s, 2.12, -0.55)
    with s.em(no="x_luxo"):                                                      # pedestal do troféu "Gestor do Ano"
        K.pedestal(s, 4.2, 1.55, 0.86, 0.46, "marmore#f4efe4", K.OURO)
    s.info["luxo"] = [[4.2, 0.86, 1.55, -0.5], [1.65, 0, 2.6, -0.35], [3.85, 0, 0.45, 0.3], [2.55, 0, 2.75, -0.4], [3.45, 0, 2.35, 0.3], [-1.55, 0, -2.65, 0.25], [-2.6, 0, -0.55, 1.2]]
    s.info["pontos"] = {"pasta-obras": [0.4, 1.95, -3.2], "computador": [1.35, 1.25, -0.95], "mesa": [0.4, 1.12, -0.80]}
    s.info["pessoas"] = [[0.4, 1.9], [-1.75, 1.0], [-1.1, 2.6]]; s.info["figurantes"] = [[-3.0, -2.2]]; s.info["gestor"] = [2.75, 0.35]


def painel_regioes(s):
    """Sala de situação do estado: as cinco regiões em cima da mesa, em barras que ninguém costuma ler."""
    az = "liso#0e5a78~.42"
    K.casca(s, "carpete#52687a", "parede#e4ecf1", az, "S", janelas=[("W", 2.45, 1.3, 1.25, 1.10)], barra=(0.98, "liso#c9dae3~.5"), rodape="liso#23333f~.5", roda=az, vista="cidade")
    mapa = lambda nomes, cores, **k: Q.mapa_regiao(41, nomes, cores, "papel", 640, 400, **k)
    with s.parede("N", -2.60, 1.80):
        K.videowall(s, "leitos", 3.15, 1.66, Q.tela("LEITOS SUS POR 10 MIL HABITANTES", f'<div style="min-height:0;min-width:0;overflow:hidden">{mapa(REGIOES, ["#8fcfa8", "#e0604a", "#f0a05a", "#3f9f6a", "#c8323c"], tam=6)}</div>' + Q.lista([("Metropolitana", "26", "#6fe0a0"), ("Litoral", "17", "#a8e08a"), ("Serra", "12", "#ffc05a"), ("Vale", "8", "#ff8a5a"), ("Sertão", "7", "#ff6a5a")], 7.4), cor="#0e5a78", cols="56% 1fr", sub="ao vivo"), 3, 2)
    with s.parede("N", 2.95, 1.84):
        K.tv(s, "viagens", 2.25, 1.32, Q.tela("VIAJAM MAIS DE 150 KM PARA OPERAR", Q.barras([2, 18, 34, 52, 61], ["Metrop.", "Litoral", "Serra", "Vale", "Sertão"], unid="%", destaque=(3, 4), corD="#ff6a5a"), cor="#0e5a78"))
    with s.parede("N", 0.52, 2.25):
        K.relogio(s, 0.22, (9, 40), az)
    K.cartaz(s, "N", 0.52, 1.52, 0.86, 0.98, "criterio", Q.cartaz("Critério<br>primeiro", "scale", "#0e5a78", "palanque depois"))
    # mesa-mapa com as barras das cinco regiões
    cen = Q.centros(41, 5, CORES5, w=640, h=400); mx, mz, mw, md = 0.55, -0.25, 2.75, 1.72
    with s.em(mx, 0, mz):
        s.caixa("liso#1d2a35~.45", (0, 0, 0), (mw - 0.7, 0.10, md - 0.6), 0.02); s.caixa("liso#2b3d4b~.42", (0, 0.10, 0), (mw - 0.5, 0.66, md - 0.4), 0.03); s.caixa("carvalho", (0, 0.76, 0), (mw + 0.14, 0.07, md + 0.14), 0.02); s.caixa("liso#7fd6f0!.30", (0, 0.742, 0), (mw + 0.02, 0.018, md + 0.02), 0.004)
        with s.em(0, 0.8315, 0, rx=-PI / 2):
            s.arte("mesamapa", mw, md, f'<div class="f c" style="background:#dfe9ee"><div style="width:100%;height:100%">{mapa(REGIOES, CORES5, tam=5.6)}</div></div>', ppm=300)
        P.colunas_mapa(s, 0.832, [(x, y - 11) for x, y in cen], 1.6 * md, md, (17, 8, 12, 26, 7), ("#3f8f5a", "#c8323c", "#e2701c", "#2a5be0", "#a01f2a"), 0.16, 0.020)
        K.notebook(s, 1.02, 0.832, 0.52, 0.3, "custos", Q.tela("CUSTO POR LEITO", Q.barras([100, 118], ["Direta", "Instituto"], destaque=1, corD="#ff6a5a"), cor="#0e5a78")); K.papeis(s, -1.05, 0.832, 0.58, 4, 0.2, chave="doc2"); K.xicara(s, -1.18, 0.832, -0.62); K.xicara(s, 1.22, 0.832, -0.10)
    # bancada dos analistas, virada para a parede
    K.mesa_escritorio(s, 3.4, 0.78, x=-4.12, z=0.05, tampo="liso#eceae4~.4", pe="liso#23333f~.45", saia=None, gav=0, ry=-PI / 2)
    with s.em(-4.12, 0.74, 0.05, -PI / 2):
        for i, (px, t) in enumerate(((-1.12, Q.sistema("Regulação", "#0e5a78")), (0.0, Q.tela("REPASSES", Q.linha([[40, 44, 43, 52, 58, 57]], cores=("#4be08a",)), cor="#0e5a78")), (1.12, Q.tela("CRITÉRIOS", Q.tabela(["Município", "R$ mi"], [["Porto Claro", "0,31"], ["Rio Manso", "0,24"], ["V. Serrana", "0,16"], ["Pedra Alta", "0,12"]], "8.6cqh"), cor="#0e5a78")))):
            K.monitor(s, f"est{i}", 0.62, t, px, 0, 0.12, PI); K.teclado(s, px, 0, -0.20, PI)
        K.xicara(s, 0.52, 0, -0.10); K.papeis(s, -0.55, 0, -0.08, 4, 0.1, chave="doc5"); K.telefone(s, 1.55, 0, 0.10, PI)
    for z in (-1.07, 0.05, 1.17):
        K.cadeira_giratoria(s, "tecido#0e7a94", x=-3.22, z=z, ry=-PI / 2 + 0.1 * z)
    with s.parede("W", -0.95, 1.88):
        K.quadro_branco(s, "falta", 1.55, 1.05, Q.lousa("ANTES DE PEDIR HOSPITAL", ["1. Olhar o mapa", "2. Olhar de novo", "3. Conferir o custeio"], cor="#0e5a78"))
    with s.parede("W", 0.85, 1.88):
        K.quadro(s, "precos", 1.35, 1.0, Q.tela("PREÇO DE REFERÊNCIA", Q.lista([("Bloco B", "R$ 2,3 mi", Q.VERDE), ("Proposta", "R$ 3,0 mi", Q.VERMELHO), ("Diferença", "R$ 0,7 mi", Q.VERMELHO)], 9.5), cor="#0e5a78", claro=True), "liso#23333f~.4", 0.03, 0.025)
    K.rack(s, 4.24, 0.45); K.vaso(s, "pachira", 4.12, 2.85, 0.92); K.vaso(s, "filodendro", 1.72, -2.95, 0.9); K.lixeira(s, -2.55, 2.0, "liso#23333f~.5")
    s.modelo("poltrona_concha", -3.75, 0, 2.72, 2.5, 0.78)
    s.info["pontos"] = {"mapa-leitos": [-2.60, 1.95, -3.15], "mapa-viagens": [2.95, 1.95, -3.2], "painel-custos": [1.57, 1.25, 0.25]}
    s.info["pessoas"] = [[-0.55, 1.55], [2.85, 0.35], [1.25, 2.05]]; s.info["figurantes"] = [[-3.20, 0.05, -PI / 2, 0.49]]; s.info["gestor"] = [2.75, 1.95, 0.0]


def assembleia(s):
    """Comissão da Assembleia: ofícios em pilhas e um leito que virou palanque."""
    md, vn = "mogno", "carpete#7d3038"
    K.casca(s, vn, "parede#f3eadb", md, "S", janelas=[("W", -1.55, 1.25, 1.45, 1.20), ("W", 1.25, 1.25, 1.45, 1.20)], barra=(1.16, md), rodape=md, roda=md, vista="avenida", avanco=0.05)
    for z in (-1.55, 1.25):
        with s.parede("W", z):
            K.par_cortinas(s, 1.25, 2.72, "tecido#2f5a45", base=1.05, larg=0.36)
    # mesa diretora
    P.estrado(s, 0, -2.42, 4.3, 1.75, 0.20, md, "carpete#8d3a42")
    with s.em(0, 0.20, 0):
        P.bancada(s, 0, -2.08, 0.0, 3.6, 3, md, 0.60, 0.80, nomes=[("RELATORIA", "sem pressa"), ("PRESIDÊNCIA", "com pressa"), ("SECRETARIA", "com sono")])
        for x in (-1.2, 0.0, 1.2):
            K.cadeira_giratoria(s, "couro#3a1c1e~.42", alto=x == 0, x=x, z=-2.80)
    with s.parede("N", 0.0, 1.95):
        s.caixa(md, (0, -0.70, 0.02), (2.2, 1.55, 0.04), 0.02)
        with s.em(0, 0.12, 0.045):
            s.arte("brasao", 0.92, 0.64, Q.BANDEIRAS["estado"], ppm=300)
            for q in (-1, 1):
                s.caixa(K.OURO, (0, q * 0.345 - 0.0125, 0), (1.0, 0.025, 0.02), 0.004); s.caixa(K.OURO, (q * 0.487, -0.345, 0), (0.025, 0.69, 0.0205), 0.004)
        with s.em(0, -0.46, 0.042):
            s.arte("alerj", 1.9, 0.24, Q.placa("Assembleia Legislativa", "#6a1f26", "comissão de saúde"), ppm=300)
    with s.parede("N", -3.30, 1.96):
        K.tv(s, "voto", 2.25, 1.26, Q.votacao("COMISSÃO DE SAÚDE", [("Cornélio", "s"), ("Nelson", "s"), ("Zilda", "n"), ("Tito", "a"), ("Marta", "s"), ("Leão", "n"), ("Ivo", ""), ("Rosa", "s")], 4, 2, "#8a2430"))
    with s.parede("N", 3.30, 1.92):
        K.mural(s, 2.05, 1.26, [("co1", 0.54, 0.74, -0.66, 0.06, Q.doc("CONVOCAÇÃO", carimbo="AMANHÃ 8H", semente=21)), ("co2", 0.54, 0.74, -0.06, 0.08, Q.doc("OFÍCIO", carimbo="LIBERA!", semente=22, cor="#8a2430")), ("co3", 0.60, 0.42, 0.62, 0.30, Q.bilhete("Liberar o repasse<br>de Pedra Alta?", "#fff3a0")), ("co4", 0.60, 0.42, 0.62, -0.24, Q.bilhete("Leito não é<br>palanque!!", "#ffd0d6", "#b3261e"))], n=6)
    for x, b, r in ((-2.35, "estado", 0.4), (2.05, "brasil", -0.1)):
        K.bandeira(s, x, -2.75, b, r)
    # bancadas dos deputados
    P.bancada(s, -2.80, 0.10, PI / 2 - 0.12, 2.75, 3, md, 0.58, 0.78, nomes=[("DEP. NELSON", "aliado"), ("DEP. ZILDA", "oposição"), ("DEP. TITO", "talvez")]); P.bancada(s, 2.80, 0.10, -PI / 2 + 0.12, 2.75, 3, md, 0.58, 0.78, nomes=[("DEP. CORNÉLIO", "sempre fala"), ("DEP. MARTA", "aliada"), ("DEP. LEÃO", "ausente")])
    for z in (-0.82, 0.10, 1.02):
        K.cadeira_giratoria(s, "couro#3a1c1e~.42", x=-3.52 - 0.11 * z, z=z + 0.02, ry=PI / 2 - 0.12); K.cadeira_giratoria(s, "couro#3a1c1e~.42", x=3.52 + 0.11 * z, z=z + 0.02, ry=-PI / 2 + 0.12)
    # a mesa dos ofícios
    K.mesa_reuniao(s, 1.9, 0.85, x=0.0, z=0.15, mat=md, base=md, canto=0.08)
    with s.em(0.0, 0.7515, 0.15):
        for x, z, h in ((-0.72, -0.10, 0.52), (-0.42, 0.14, 0.30), (0.46, -0.12, 0.40), (0.74, 0.10, 0.62)):
            K.torre_papeis(s, x, 0, z, h, 3)
        K.papeis(s, 0.02, 0, 0.12, 3, 0.05, chave="doc1"); K.carimbo(s, 0.18, 0, 0.26); K.bandeja_docs(s, 0.02, 0, -0.20, 5)
    # o leito-palanque
    P.cama(s, -3.15, 2.62, PI / 2, "tecido#f1ece0", "#c8323c", manta=False)
    with s.em(-2.95, 0.66, 2.62):
        s.caixa(md, (0, 0, 0), (0.50, 0.72, 0.34), 0.012); s.caixa(md, (0, 0.72, 0.0), (0.58, 0.04, 0.42), 0.01)
        with s.em(0, 0.38, 0.172):
            s.arte("palanque", 0.42, 0.44, Q.cartaz("Leito<br>é voto", "megaphone", "#c8323c"), ppm=320)
        P.microfone(s, -0.10, 0.76, 0.05, PI, 0.24, True); P.microfone(s, 0.10, 0.76, 0.05, PI, 0.22, True); s.modelo("megafone", 0.62, 0.0, 0.10, 0.5, 0.8)
    with s.em(-3.15, 0.40, 3.10):
        P.faixa_pano(s, "leitao", 1.75, 0.34, Q.faixa("LEITO PARA TODOS!", "#e8b84a", "#7a1f10", "os meus primeiro"), 0.02, dupla=False)
    P.bandeirolas(s, (-4.35, 2.05, 2.62), (-1.95, 2.05, 2.62), 12, 0.22)
    for x in (-4.35, -1.95):
        s.cil(K.PRATA, (x, 0, 2.62), 0.02, 2.08, seg=10)
        s.cil(K.GRAFITE, (x, 0, 2.62), 0.14, 0.03, seg=18)
    # plateia
    K.poltrona_auditorio(s, "tecido#8a2f3a", 2.85, 2.70, PI, 5, 0.62, md); K.lixeira(s, 1.42, 1.05, "liso#4a1f22~.5")
    s.info["pontos"] = {"mural": [3.30, 2.0, -3.2], "oficios": [0.0, 1.32, 0.20]}
    s.info["pessoas"] = [[1.35, 1.75], [-1.45, 1.45], [0.05, 1.70]]; s.info["figurantes"] = [[1.61, 2.72, PI, 0.47], [2.85, 2.72, PI, 0.47], [4.09, 2.72, PI, 0.47]]; s.info["gestor"] = [-1.25, -0.85, 0.2]


def canteiro(s):
    """O esqueleto do Hospital Estadual: 62% feito, 71% pago e três placas de "em breve"."""
    s.info["porta"] = "N"; s.ceu = 2.1; W, D, cin = 9.6, 7.0, "concreto#c9c4ba"
    v = [(-W / 2, 0, D / 2), (W / 2, 0, D / 2), (W / 2, 0, -D / 2), (-W / 2, 0, -D / 2)]; s.peca("asfalto#c39b72", v, [[0, 1, 2, 3]], [[0, 1.0, 0]] * 4, uv=[((x + 4.8) / 2.4, (z + 3.5) / 2.4) for x, _, z in v], mapa=True); s.caixa("concreto#8d8a84", (0, -0.2, 0), (W, 0.195, D), 0.005, sem="tb", mapa=False)
    for lado, a, b in (("S", -4.66, 4.66), ("E", -3.5, 3.5)):
        with s.parede(lado), s.em(no="fixo"):
            s.caixa("concreto#b9b4a8", ((a + b) / 2, 0, -0.14), (b - a, 0.34, 0.28), 0.01, mapa=True)
            for i in range(int((b - a) / 0.6)):
                s.caixa(("liso#f0b41e~.45", "liso#26282d~.5")[i % 2], (a + 0.3 + i * 0.6, 0.34, -0.14), (0.6, 0.06, 0.30), 0.006)
    # tapumes do fundo, com as promessas desbotadas
    for lado, cx, w in (("N", -3.32, 2.68), ("N", 3.32, 2.68), ("W", 0.0, 6.9)):
        with s.parede(lado), s.em(cx, 0, -0.14, no="fixo"):
            n = round(w / 1.15)
            for i in range(n):
                s.caixa("osb#e6c79a", (-w / 2 + (i + 0.5) * w / n, 0.05, 0), (w / n - 0.012, 1.95, 0.03), 0.004, mapa=True)
            for i in range(n + 1):
                s.caixa("tabua#c9a272", (-w / 2 + i * w / n, 0, -0.05), (0.07, 2.10, 0.07), 0.004)
    for x in (-2.0, 2.0):
        s.caixa("tabua#c9a272", (x, 0, -3.5), (0.12, 2.6, 0.12), 0.006)
    with s.em(0, 2.42, -3.5):
        s.caixa("osb#e6c79a", (0, -0.26, 0), (4.12, 0.52, 0.04), 0.005)
        with s.em(z=0.0215):
            s.arte("portico", 3.9, 0.42, Q.placa("Hospital Estadual", "#0f6e64", "obra em andamento (devagar)"), ppm=230)
    # a estrutura
    cx, cz = -2.95, -0.75; s.caixa(cin, (cx, 0, cz), (3.35, 0.16, 5.1), 0.012, mapa=True); PX, PZ = (-1.45, 1.45), (-2.30, 0.05, 2.35)
    for x in PX:
        for z in PZ:
            with s.em(0, 0.16, 0):
                P.pilar(s, cx + x, cz + z, 2.45, 0.30, 0.42)
    for x in PX:
        s.caixa(cin, (cx + x, 2.32, cz + 0.02), (0.24, 0.26, 4.95), 0.01, mapa=False)
    for z in PZ:
        s.caixa(cin, (cx, 2.34, cz + z), (3.05, 0.24, 0.24), 0.01, mapa=False)
    for q, hs in ((-1, (1.9, 1.9, 1.55, 1.1, 0.75)), (1, (0.55, 0.55, 0.35, 0.2, 0.2))):
        z0, z1 = (PZ[0], PZ[1]) if q < 0 else (PZ[1], PZ[2]); n = len(hs)
        for i, h in enumerate(hs):
            za, zb = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n; s.caixa("tijolo", (cx + PX[0], 0.16, cz + (za + zb) / 2), (0.15, h, zb - za), 0.004, mapa=True, sem="b")
    for i, h in enumerate((1.95, 1.95, 1.6, 1.25, 0.9, 0.5)):
        s.caixa("tijolo", (cx - 1.45 + 0.24 + i * 0.46, 0.16, cz + PZ[0]), (0.46, h, 0.15), 0.004, mapa=True, sem="b")
    for i in range(5):                                                          # escoras de madeira
        s.cil("tabua#c9a272", (cx - 0.95 + (i % 3) * 0.95, 0.16, cz - 1.25 + (i // 3) * 2.4), 0.035, 2.18, seg=8)
    P.andaime(s, -2.75, 2.42, 0.0, 1.8, 0.75, 2.2, (1.10,)); P.capacete(s, -2.35, 1.27, 2.42, 0.4, "#f0b41e")
    # três promessas, uma por eleição, penduradas na viga
    desb = lambda t, sub, c, k: f'<div style="width:100%;height:100%;filter:saturate({k}) brightness({1.34 - .3 * k:.2f}) contrast({.55 + .4 * k:.2f})">{Q.cartaz(t, "hospital", c, sub)}</div>'
    for z, k, t, sb, c, f in ((-1.72, "br1", "Em<br>breve", "entrega: 2019", "#2a5be0", 0.35), (-0.62, "br2", "Em breve<br>mesmo", "entrega: 2021", "#3f8f5a", 0.65), (1.22, "br3", "Agora<br>vai!", "entrega: 2023", "#e2701c", 1.0)):
        with s.em(cx + 1.45 + 0.135, 1.70, cz + z, PI / 2, 0, (0.03, -0.04, 0.02)[int(k[2]) - 1]):
            s.caixa("tabua#c9a272", (0, -0.52, -0.012), (0.90, 1.04, 0.016), 0.003)
            s.arte(k, 0.88, 1.02, desb(t, sb, c, f), ppm=280, asp=0.8)
            for q in (-1, 1):
                s.tubo("liso#d8c39a~.8", [(q * 0.34, 0.50, -0.01), (q * 0.34, 0.68, -0.02)], 0.007, 5)
    # laudo pregado no pilar
    with s.em(cx + 1.45 + 0.155, 1.55, cz + 0.05, PI / 2):
        s.arte("laudo", 0.40, 0.54, Q.doc("LAUDO", carimbo="ÍNTEGRA", corc=Q.VERDE, semente=31), ppm=360, asp=0.8)
    # contêiner da engenharia e mesa do boletim
    P.conteiner(s, 3.28, -2.42, 0.0, 2.55, 1.70, 2.20, "#2f7f6a", "Engenharia", "volto já (desde março)"); P.cavaletes(s, 1.15, -0.35, 0.12, 1.75, 0.90)
    with s.em(1.15, 0.803, -0.35, 0.12):
        with s.em(-0.18, 0.004, 0.0, rx=-PI / 2):
            s.arte("planta", 1.05, 0.70, f'<div class="f" style="background:#1f4f8a;padding:5cqh"><svg viewBox="0 0 200 130" style="width:100%;height:100%" fill="none" stroke="#dbe9ff" stroke-width="1.6"><rect x="8" y="10" width="184" height="104"/><path d="M8 62H192M70 10V62M120 10V62M50 62V114M100 62V114M150 62V114"/><path d="M70 40a16 16 0 0 1 16 16M120 40a16 16 0 0 0-16 16M100 84a14 14 0 0 0-14 14"/><circle cx="160" cy="36" r="13"/><path d="M160 27v18M151 36h18"/><path d="M8 122H192M8 118v8M192 118v8" stroke-width="1"/></svg></div>', ppm=300, asp=0.8)
        P.capacete(s, 0.62, 0.0, -0.22, 0.4, "#f4f3ee"); P.capacete(s, 0.60, 0.0, 0.18, -0.5, "#e2701c"); K.papeis(s, 0.36, 0, 0.26, 4, 0.2, chave="doc2"); s.modelo("ferramentas", -0.74, 0, -0.28, 0.3, 0.7); s.modelo("garrafa_termica", 0.34, 0, -0.30, 0, 1.0)
    # placa oficial da obra, com os números do boletim
    with s.em(3.40, 0, 1.55, 0.12):
        for q in (-1, 1):
            s.caixa("tabua#c9a272", (q * 0.92, 0, -0.04), (0.09, 1.95, 0.06), 0.005)
        s.caixa("liso#f3f0e8~.5", (0, 0.72, 0.0), (2.16, 1.32, 0.03), 0.006, mapa=False)
        with s.em(0, 1.38, 0.0165):
            s.arte("placaobra", 2.10, 1.26, Q.placa_obra("HOSPITAL ESTADUAL", [("Início", "2015"), ("Entrega", "em breve"), ("Executado", "62%"), ("Pago", "71%"), ("Aditivos", "9 (vem o 10º)")], "#0f6e64", "GOVERNO QUE FAZ (E REFAZ)"), ppm=270)
    # materiais
    P.betoneira(s, 1.45, -2.35, 0.5); P.monte(s, 3.55, 0.05, 0.72, 0.48, "asfalto#e6cb96"); P.monte(s, 4.15, -0.62, 0.46, 0.32, "pedra#b9b4aa"); s.modelo("carrinho_mao", 2.35, 0, 0.32, 2.2, 0.95); s.modelo("tambor", 0.02, 0, -2.75, 0.2, 0.9); s.modelo("gerador", 1.35, 0, 2.85, 0.4, 1.0)
    for i in range(6):
        P.saco(s, 0.15 + 0.03 * (i % 2), 0.145 * (i // 2), 2.55 + 0.36 * (i % 2) - 0.18, (0.1, 0.25, -0.1)[i // 2])
    P.tijolos(s, -0.55, -1.55, PI / 2, 0.95, 0.60, 0.50, 4); P.barreira(s, -0.35, 3.0, 0.05, 1.2); P.cone(s, 0.95, 1.35, 0.5); P.cone(s, 2.05, 2.55, 0.46)
    s.info["pontos"] = {"estrutura": [-1.30, 1.75, -0.70], "boletim": [1.15, 1.25, -0.30]}
    s.info["pessoas"] = [[-0.60, 0.75], [1.35, 0.95], [2.55, 2.15]]; s.info["figurantes"] = [[-2.85, -0.75, 0.9]]; s.info["gestor"] = [0.25, 1.75, 0.0]; s.info["aberta"] = 1; s.info["sonda"] = [0.4, 1.7, 1.2]


def tribunal(s):
    """Gabinete da Conselheira Iara: pilhas em ordem, relógio na parede e o café que não perdoa."""
    md, vd = "nogueira", "#1f5a46"
    K.casca(s, "marmore#e4e0d6", "parede#ebece2", md, "N", janelas=[("W", -2.30, 1.25, 1.60, 0.85)], barra=(1.0, md), rodape=md, roda=md, vista="parque", cor_porta=md, avanco=0.05)
    with s.parede("W", -2.30):
        K.par_cortinas(s, 1.25, 2.70, f"tecido{vd}", larg=0.40)
    K.tapete(s, -2.95, -0.75, 3.0, 2.7, liso=f"tecido{vd}", borda="tecido#cbb684")
    with s.parede("N", 0.0, 2.62):
        K.relogio(s, 0.22, (4, 55), K.OURO)
    # escudo do tribunal sobre a mesa da conselheira
    with s.parede("N", -3.30, 1.95):
        s.caixa(f"liso{vd}~.4", (0, -0.52, 0.02), (2.3, 1.12, 0.04), 0.02)
        with s.em(0, 0.16, 0.043):
            s.torno(K.OURO, (0, 0, 0), [(0, 0), (0.32, 0), (0.32, 0.02), (0.28, 0.03), (0, 0.03)], 32, eixo="z")
            with s.em(0, 0, 0.032):
                s.arte("escudo", 0.36, 0.36, f'<div class="f c" style="background:{vd};color:#ffe08a">{Q.icone("scale", t=1.9, estilo="font-size:84cqh")}</div>', ppm=360)
        with s.em(0, -0.36, 0.042):
            s.arte("tce", 2.1, 0.24, Q.placa("Tribunal de Contas", vd, "do estado — e do seu recibo"), ppm=300)
    K.mesa_executiva(s, 2.25, 1.0, x=-3.05, z=-1.30, mat=md, couro="couro#173f33~.4"); K.cadeira_giratoria(s, "couro#2a1a12~.42", alto=True, x=-3.55, z=-2.38, ry=0.35, base=K.CROMO)
    with s.em(-3.05, 0.7815, -1.30):
        K.placa_mesa(s, "CONS. IARA NOGUEIRA", "LÊ ATÉ O RODAPÉ", 0.0, 0, 0.36, w=0.52); K.luminaria_banqueiro(s, -0.86, 0, 0.10, forca=6); K.papeis(s, 0.05, 0, -0.16, 2, 0.02, chave="doc5"); K.caneta_tinteiro(s, 0.05, 0, 0.14); K.carimbo(s, 0.42, 0, 0.18); K.torre_papeis(s, 0.86, 0, -0.10, 0.22, 1); K.telefone(s, -0.80, 0, -0.26, PI + 0.3)
    # pilhas em ordem decrescente, numeradas
    K.mesa_reuniao(s, 3.55, 0.95, x=0.55, z=0.15, mat=md, base=md, canto=0.06)
    with s.em(0.55, 0.7515, 0.15):
        for i in range(7):
            x, h = -1.48 + i * 0.49, 0.66 - i * 0.088; K.torre_papeis(s, x, 0, -0.10, h, 1)
            with s.em(x, 0.0, 0.26, 0, -0.35):
                s.caixa("liso#f7f4ea~.6", (0, 0, 0), (0.15, 0.12, 0.004), 0.001)
                with s.em(0, 0.06, 0.0025):
                    s.arte(f"n{i}", 0.145, 0.115, f'<div class="f c pb" style="background:#f7f4ea;color:{vd};font-size:72cqh">{i + 1}</div>', ppm=420)
    # estantes de autos
    def autos(s, a, b, y, z, i):
        x = a + 0.03
        while x < b - 0.10:
            s.caixa(f"liso{['#1f5a46', '#c9a45a', '#3a4a6a', '#8a3a30', '#e4dcc6'][(i * 2 + int(x * 7)) % 5]}~.6", (x + 0.04, y, z), (0.075, 0.27 + 0.03 * ((i + int(x * 11)) % 2), 0.23), 0.005); x += 0.083
    K.estante(s, 3.35, 2.42, 0.36, 6, md, x=-4.46, z=0.85, ry=PI / 2, recheio=autos)
    # registro de dirigentes: o fichário
    P.fichario(s, 3.40, -3.10, 0.0, 7, 4, md, aberto=(4, 2))
    with s.parede("N", 3.40, 2.06):
        K.quadro(s, "registro", 2.15, 1.02, Q.tela("REGISTRO DE DIRIGENTES", Q.lista([("Porto Claro", "em dia", Q.VERDE), ("Rio Manso", "em dia", Q.VERDE), ("Vila Serrana", "pendência sanada", Q.LARANJA), ("Pedra Alta", "2 relatórios atrasados", Q.VERMELHO)], 9.0), cor=vd, claro=True), md, 0.045, 0.03)
    with s.em(2.90, 1.135, -3.06):
        P.balanca_justica(s, 0, 0, 0, 0.1, 0.62)
    s.modelo("busto", 4.12, 1.135, -3.08, -0.1, 0.95)
    # café na chapa, sempre ligado
    s.cil(md, (-1.42, 0, -1.55), 0.20, 0.03, seg=24); s.cil(md, (-1.42, 0.03, -1.55), 0.035, 0.64, seg=14); s.cil("marmore", (-1.42, 0.67, -1.55), 0.34, 0.03, seg=30)
    s.cil("liso#23262d~.4", (-1.42, 0.70, -1.55), 0.15, 0.035, seg=24); s.cil("liso#ff4a2a!.5", (-1.42, 0.735, -1.55), 0.115, 0.004, seg=24)
    s.torno("escovado#cfd4d9~.22", (-1.42, 0.74, -1.55), [(0, 0), (0.095, 0), (0.105, 0.02), (0.085, 0.13), (0.055, 0.18), (0.062, 0.19), (0.05, 0.205), (0.012, 0.225), (0.016, 0.245), (0, 0.252)], 22); s.tubo("escovado#cfd4d9~.22", [(-1.33, 0.80, -1.55), (-1.25, 0.84, -1.55), (-1.21, 0.92, -1.55)], [0.020, 0.014, 0.010], 8); s.tubo(K.PRETO, [(-1.50, 0.90, -1.55), (-1.58, 0.89, -1.55), (-1.58, 0.80, -1.55), (-1.52, 0.78, -1.55)], 0.010, 7, 0.03); K.xicara(s, -1.22, 0.70, -1.40)
    # auxiliar e banco de espera
    K.mesa_escritorio(s, 1.45, 0.70, x=3.55, z=1.05, tampo="carvalho", saia=None, gav=0, ry=-PI / 2); K.cadeira_giratoria(s, f"tecido{vd}", x=4.22, z=1.05, ry=-PI / 2)
    with s.em(3.55, 0.74, 1.05, -PI / 2):
        K.monitor(s, "tela_tc", 0.56, Q.sistema("Processos", vd), -0.28, 0, 0.10, PI); K.teclado(s, -0.28, 0, -0.18, PI); K.torre_papeis(s, 0.48, 0, 0.05, 0.30, 1); K.xicara(s, 0.15, 0, -0.05)
    K.banco_madeira(s, 1.9, -2.65, 2.85, PI, md); K.cartaz(s, "W", 2.55, 1.75, 0.70, 0.92, "prazo", Q.cartaz("Prazo:<br>15 dias", "alarm-clock", Q.VERMELHO, "sem choro"))
    K.bandeira(s, 2.02, -2.85, "estado", 0.2); K.vaso(s, "pachira", 4.15, -0.75, 0.9); K.lixeira(s, -1.62, -0.55, "liso#2a1a12~.5")
    s.info["pontos"] = {"autos": [0.55, 1.35, 0.15], "registro": [3.40, 2.10, -3.2]}
    s.info["pessoas"] = [[-2.75, -2.25], [1.05, 1.85]]; s.info["figurantes"] = [[-2.95, 2.83, PI, 0.45], [4.20, 1.05, -PI / 2, 0.49]]; s.info["gestor"] = [-0.75, 1.55, 0.1]


SALAS = {"gabinete-estadual": gabinete_estadual, "painel-regioes": painel_regioes, "assembleia": assembleia, "canteiro": canteiro, "tribunal": tribunal}
