"""Nível 3 — Consórcio de municípios."""
from __future__ import annotations

import math

import artes as Q
import kit as K
import pecas as P

PI = math.pi
CIDADES = ["Vila Serena", "Pedra Alta", "Santa Aurora", "Rio das<br>Cotias", "Monte Claro", "Porto Claro", "Rio Manso", "Vila Serrana"]
CORES8 = ["#f0cf8a", "#e08a78", "#a8d5b8", "#a9c8ea", "#d3b8e4", "#f3c3a0", "#c9dc9a", "#b8c4d4"]
OITO = ["m1", "pedraalta", "m2", "m3", "m4", "m5", "m6", "municipio"]


def consorcio(s):
    """Sede do Consórcio: um painel de rateio, muitas atas e a cafeteira que atende oito municípios."""
    rx, md = "liso#6a4fa8~.42", "carvalho"
    K.casca(s, "carvalho", "parede#efebf5", rx, "S", janelas=[("W", -2.35, 1.35, 1.40, 0.95), ("W", 2.35, 1.35, 1.40, 0.95)], rodape="liso#f3f0f8~.45", vista="avenida")
    K.tapete(s, 0.4, 0.35, 4.6, 3.2, liso="tecido#6a4fa8", borda="tecido#e8d9a8")
    K.ripado(s, 0.4, 2.7, 2.58, "nogueira", friso=K.OURO)
    with s.parede("N", 0.4, 1.98, 0.055):
        with s.em(0, 0.16):
            s.arte("letreiro", 2.35, 0.52, Q.placa("Consórcio de Saúde", "#5a4196", "oito municípios, uma cafeteira"), brilho=0.05, ppm=280)
        for i in range(8):
            with s.em(-1.05 + i * 0.30, -0.30, 0.0):
                s.torno(f"liso{CORES8[i]}~.35", (0, 0, 0), [(0, 0), (0.10, 0), (0.10, 0.02), (0.085, 0.03), (0, 0.03)], 20, eixo="z")
    with s.parede("N", -2.75, 1.86):
        K.tv(s, "rateio", 2.25, 1.32, Q.tela("RATEIO POR MUNICÍPIO", Q.barras([28, 21, 14, 12, 9, 16], ["V. Serena", "Pedra Alta", "S. Aurora", "R. Cotias", "M. Claro", "Outros"], cor="#9d84e0", unid="%", destaque=1, corD="#ff6a5a") + f'<div style="font-size:6cqh;font-weight:800;color:#ff9a8c">{Q.icone("circle-alert")} Pedra Alta: 4 parcelas atrasadas</div>', cor="#6a4fa8", rows="1fr auto"))
    with s.parede("N", 3.25, 1.88):
        K.quadro(s, "mapa8", 1.95, 1.22, Q.mapa_regiao(77, CIDADES, CORES8, "papel", 640, 400, pinos=[(5, Q.VERMELHO)] + [(4, Q.ROXO)] * 7, tam=5.0) .replace("<div style=\"position:relative", '<div class="f c" style="background:#e9f1f4"><div style="position:relative', 1) + "</div>", "nogueira", 0.045, 0.035)
    # estante baixa: uma caixa por município
    K.estante(s, 2.05, 0.92, 0.38, 2, md, x=3.25, z=-3.14, recheio="az", cores=["#6a4fa8", "#e8b84a", "#d8d4e4"], cornija=False)
    for i in range(6):
        K.caixa_arquivo(s, 2.42 + i * 0.22, 0.925, -3.14, 0.0, ["#e0a83a", "#c8323c", "#3f8f5a", "#2f7fb5", "#6a4fa8", "#e2701c"][i], ["V. SERENA", "PEDRA ALTA", "S. AURORA", "R. COTIAS", "M. CLARO", "OUTROS"][i], w=0.19)
    K.mesa_executiva(s, 2.7, 1.15, x=0.4, z=-0.95, mat="nogueira", couro="couro#3d2f66~.4", metal=K.OURO); K.cadeira_giratoria(s, "couro#2a2338~.42", alto=True, x=0.4, z=-2.08, base=K.CROMO)
    with s.em(0.4, 0.7815, -0.95):
        K.monitor(s, "tela_ata", 0.56, Q.sistema("Atas e contratos", "#6a4fa8"), 0.98, 0, 0.0, PI - 0.35); K.teclado(s, 0.80, 0, -0.32, PI - 0.2); K.pasta(s, -0.52, 0, -0.02, 0.15, "#6a4fa8", "RATEIO", 0.05); K.pasta(s, -0.52, 0.05, -0.02, -0.08, "#c8323c", "PRORROGAÇÃO", 0.04); K.pasta(s, 0.22, 0, 0.02, -0.12, "#e8b84a", "AMBULÂNCIAS", 0.05); K.papeis(s, -0.12, 0, -0.24, 3, 0.05, chave="doc3"); K.caneta_tinteiro(s, 0.0, 0, 0.20); K.placa_mesa(s, "SECRETARIA-EXECUTIVA", "8 PATRÕES, 1 CAFÉ", 0.0, 0, 0.43, w=0.54); K.telefone(s, -1.12, 0, -0.18, PI + 0.3); K.torre_papeis(s, -1.12, 0, 0.24, 0.26); K.bandeirinhas_mesa(s, 0.74, 0, 0.36, OITO, passo=0.075)
    for x, r in ((-0.42, 0.22), (1.22, -0.22)):
        K.cadeira_fixa(s, "tecido#6a4fa8", x, 0.52, PI + r, K.CROMO, True)
    # a cafeteira e as oito canecas
    K.cafe(s, -4.38, 0.0, PI / 2, 2.35, "nogueira"); K.cartaz(s, "W", 0.0, 2.02, 1.35, 0.46, "cafe8", Q.placa("Café do Consórcio", "#6b3f1c", "atende 8 municípios · não aceita rateio", "coffee"))
    with s.parede("W", 0.0, 1.52):
        s.caixa("nogueira", (0, -0.04, 0.012), (1.9, 0.08, 0.024), 0.006)
        for i in range(8):
            x = -0.84 + i * 0.24; s.tubo(K.OURO, [(x, 0, 0.02), (x, -0.01, 0.055), (x, 0.015, 0.065)], 0.004, 5); c = f"liso{['#e0a83a', '#c8323c', '#3f8f5a', '#2f7fb5', '#6a4fa8', '#e2701c', '#17a493', '#f2efe8'][i]}~.3"
            s.torno(c, (x, -0.135, 0.075), [(0, 0), (0.034, 0), (0.038, 0.01), (0.040, 0.085), (0.036, 0.085), (0.034, 0.012), (0, 0.012)], 14); s.tubo(c, [(x, -0.065, 0.113), (x, -0.07, 0.143), (x, -0.105, 0.143), (x, -0.112, 0.113)], 0.006, 6)
    # conversa
    s.modelo("poltrona_concha", 3.95, 0, 1.55, -PI / 2 + 0.25, 0.80); s.modelo("poltrona_concha", 3.05, 0, 2.72, PI - 0.3, 0.80); K.mesinha_centro(s, 3.05, 1.65, 0.72, 0.72, 0.42, "nogueira")
    with s.em(3.05, 0.43, 1.65):
        K.papeis(s, -0.08, 0, 0.0, 4, 0.2, chave="doc5"); K.xicara(s, 0.2, 0, 0.16)
    for i, (x, z, h) in enumerate(((2.30, -1.95, 0.42), (2.62, -1.80, 0.64), (2.36, -1.55, 0.24))):
        K.torre_papeis(s, x, 0, z, h, 3)
    K.bandeira(s, -1.35, -2.95, "consorcio", 0.4)
    K.vaso(s, "pachira", -4.10, -2.75, 0.95); K.vaso(s, "filodendro", -4.12, 2.90, 1.0); K.lixeira(s, 2.0, -0.55, "liso#3d2f66~.5")
    with s.em(no="x_luxo"):                                                      # pedestal do troféu "Gestor do Ano"
        K.pedestal(s, -4.2, 1.85, 0.86, 0.46, "marmore#f4efe4", K.OURO)
    s.info["luxo"] = [[-4.2, 0.86, 1.85, 0.9], [0.95, 0, 2.75, -0.3], [-3.3, 0, -0.35, 0.6], [1.95, 0, 2.72, -0.4], [-0.35, 0, 2.95, 0.3], [-2.2, 0, -2.7, 0.3], [3.4, 0, -0.4, 1.2]]
    s.info["pontos"] = {"painel-rateio": [-2.75, 2.0, -3.2], "pasta-contratos": [-0.15, 1.12, -0.9], "pasta-propostas": [0.75, 1.12, -0.85], "mesa": [1.45, 1.25, -0.85]}
    s.info["pessoas"] = [[0.4, 1.75], [-2.95, 0.65], [-1.55, 2.25]]; s.info["figurantes"] = [[-3.15, -1.35, 0.6]]; s.info["gestor"] = [1.95, 1.15, 0.2]


def cir(s):
    """Comissão Intergestores: a mesa comprida dos oito secretários."""
    md = "nogueira"
    K.casca(s, "carpete#7c6a4e", "parede#f3e7cf", md, "S", janelas=[("W", 0.0, 2.0, 1.35, 1.00)], barra=(0.92, "carvalho"), rodape=md, roda=md, vista="serra")
    # mesa para oito
    K.mesa_reuniao(s, 5.3, 1.55, x=0.15, z=-0.25, mat=md, base="liso#2c2a28~.45", canto=0.55)
    lug = [(-1.65, -1.42, 0.0), (0.15, -1.42, 0.0), (1.95, -1.42, 0.0), (-1.65, 0.92, PI), (0.15, 0.92, PI), (1.95, 0.92, PI), (-3.02, -0.25, PI / 2), (3.32, -0.25, -PI / 2)]
    for i, (x, z, r) in enumerate(lug):
        K.cadeira_giratoria(s, ["couro#7a4a28~.45", "couro#5a3620~.45"][i % 2], x=x, z=z, ry=r + (0.12 if i % 3 == 0 else -0.08), base=K.CROMO)
    with s.em(0.15, 0.7515, -0.25):
        nm = ["VILA SERENA", "PEDRA ALTA", "SANTA AURORA", "RIO DAS COTIAS", "MONTE CLARO", "PORTO CLARO", "RIO MANSO", "VILA SERRANA"]; sb = ["em dia", "deve 4 parcelas", "em dia", "em dia", "em dia", "discorda", "abstém-se", "chegou atrasada"]
        for i, (x, z, r) in enumerate(((-1.8, -0.36, 0), (0, -0.36, 0), (1.8, -0.36, 0), (-1.8, 0.40, PI), (0, 0.40, PI), (1.8, 0.40, PI), (-2.28, 0, PI / 2), (2.28, 0, -PI / 2))):
            c, d = math.cos(r), math.sin(r); K.placa_mesa(s, nm[i], sb[i].upper(), x, 0, z, r, 0.40); K.garrafa_agua(s, x + 0.34 * c, 0, z - 0.34 * d); K.papeis(s, x - 0.30 * c - 0.10 * d, 0, z + 0.30 * d - 0.10 * c, 2 + i % 3, r + 0.1, chave=f"doc{1 + i % 6}")
        s.modelo("caderno", 0.70, 0, 0.14, 0.3, 1.25); K.caneta(s, 0.95, 0.0, 0.16, 0.6); K.bandeirinhas_mesa(s, 0.0, 0, 0.02, OITO, passo=0.11); K.torre_papeis(s, -0.95, 0, 0.05, 0.16); P.microfone(s, 0.42, 0, -0.10, 0.4, 0.26, True); s.modelo("cha", -0.55, 0, 0.12, 0.4, 0.9)
    with s.parede("N", -2.70, 1.88):
        K.tv(s, "fluxo", 2.35, 1.36, Q.tela("FLUXO × COTA PACTUADA", Q.cotas([("Pedra Alta", 412, 150), ("Vila Serena", 380, 400), ("Santa Aurora", 190, 200), ("R. das Cotias", 150, 160), ("Demais", 208, 260)]), cor="#8a5528", sub="ortopedia e cardiologia"))
    with s.parede("N", 0.12, 2.18):
        K.relogio(s, 0.24, (11, 50), K.OURO)
    K.cartaz(s, "N", 0.12, 1.55, 1.35, 0.42, "lema", Q.placa("Aqui se pactua", "#7a4a28", "e se discorda com educação", "handshake"))
    with s.parede("N", 2.72, 1.88):
        K.mural(s, 2.15, 1.32, [("at1", 0.52, 0.72, -0.72, 0.10, Q.doc("ATA Nº 118", carimbo="APROVADA", corc=Q.VERDE, semente=8)), ("at2", 0.52, 0.72, -0.14, 0.06, Q.doc("PACTUAÇÃO", carimbo="HÁ 3 ANOS", semente=9)), ("at3", 0.52, 0.72, 0.44, 0.11, Q.doc("ATA Nº 119", carimbo="ADIADA", semente=11)), ("at4", 0.32, 0.30, 0.89, 0.36, Q.bilhete("Quem trouxe<br>o bolo?", "#fff3a0")), ("at5", 0.62, 0.26, -0.55, -0.46, Q.bilhete("2 de 3 revistas", "#d8f3cf")), ("at6", 0.62, 0.26, 0.30, -0.48, Q.bilhete("falta Pedra Alta<br>concordar", "#ffd0d6", "#b3261e"))], n=5)
    # oito bandeiras, quatro de cada lado da janela
    for i, t in enumerate(OITO):
        K.bandeira(s, -4.32, (-3.02 + i * 0.52) if i < 4 else (1.46 + (i - 4) * 0.52), t, PI / 2 + 0.25, 1.95)
    s.modelo("carrinho_cafe", 3.95, 0, 1.95, -PI / 2 + 0.2, 1.0, sem=(-1.2, 0.165, -0.7, -0.285, 0.665, 0.046)); K.vaso(s, "pachira", 4.12, -2.80, 0.95)
    s.modelo("poltrona_madeira", -3.55, 0, 2.62, PI - 0.45, 0.9)
    K.caixa_papelao(s, 3.95, 0, -1.78, 0.46, 0.32, 0.36, 0.2, "ATAS 1–117"); K.caixa_papelao(s, 3.97, 0.32, -1.76, 0.42, 0.28, 0.34, -0.12, "ACORDOS"); K.lixeira(s, -2.85, 1.05, "liso#5a3a22~.5")
    s.info["pontos"] = {"painel-fluxo": [-2.70, 2.0, -3.2], "quadro-atas": [2.72, 2.0, -3.2], "caderno": [0.88, 1.08, -0.10]}
    s.info["pessoas"] = [[-1.05, 2.05], [1.05, 2.25]]; s.info["figurantes"] = [[-1.65, -1.40, 0.0, 0.49], [1.95, -1.40, 0.0, 0.49]]; s.info["gestor"] = [2.75, 2.0, 0.1]


def hospregional(s):
    """Hospital Regional: leitos cheios e a maca que mora no corredor."""
    pt, lj = "liso#1f7a86~.42", "#e2701c"
    K.casca(s, "granilite#e8e4d8", "parede#eef4f2", pt, "S", janelas=[("W", 2.05, 1.5, 1.20, 1.15)], barra=(1.05, "liso#bfe0e0~.45"), rodape="granilite#c4c0b2", roda=pt, vista="cidade")
    # mural da triagem e metas
    with s.parede("N", -3.35, 1.84):
        K.mural(s, 2.15, 1.22, [("tr1", 0.60, 0.44, -0.66, 0.26, Q.bilhete("9 da ortopedia<br>SEM GUIA", "#ffd0d6", "#b3261e")), ("tr2", 0.60, 0.44, -0.66, -0.26, Q.bilhete("14 altas sem<br>para onde voltar", "#fff3a0")), ("tr3", 0.52, 0.72, 0.0, 0.05, Q.cartaz("Triagem", "list-checks", "#1f7a86", "quem grita não passa")), ("tr4", 0.66, 0.50, 0.68, 0.24, Q.bilhete("Maca no corredor<br>de novo", "#fff3a0", "#b3261e")), ("tr5", 0.60, 0.32, 0.68, -0.28, Q.bilhete("Cadê o contrato?", "#cfeaff"))], n=5)
    with s.parede("N", -0.98, 1.88):
        K.tv(s, "metas", 1.62, 1.05, Q.tela("METAS DO CONTRATO", Q.lista([("Cirurgias (meta 320)", "268", "#ffb03a"), ("Ocupação (meta 85%)", "92%", "#ff6a5a"), ("Permanência (5 dias)", "6,3 d", "#ff6a5a"), ("Satisfação (90%)", "81%", "#ffb03a"), ("Relatórios em dia", "2 de 4", "#ff6a5a")], 7.0), cor="#1f7a86"))
    # leitos
    for i, x in enumerate((1.15, 3.65)):
        with s.parede("N", x, 1.52):
            P.painel_leito(s, 1.5, "#1f7a86")
        P.cama(s, x, -2.12, 0.0, "tecido#e6eef2", "#1f7a86", manta=True); P.suporte_soro(s, x + 0.72, -2.85, 0.2, 1 + i); P.monitor_paciente(s, x - 0.70, 0, -2.92, 0.15, f"sin{i}", (96, 72)[i], (93, 97)[i], pedestal=True)
    for x in (2.42,):                                                           # cortina corrida entre os leitos
        s.tubo(K.CROMO, [(x, 2.30, -3.33), (x, 2.30, -1.05)], 0.014)
        for z in (-3.30, -1.08):
            s.tubo(K.CROMO, [(x, 2.30, z), (x, 2.86, z)], 0.008)
        with s.em(x, 0, -2.75, PI / 2):
            s.cortina("tecido#7fc4c9", -0.55, 0.52, 0.25, 2.27, 7, 0.05, 0.94)
    # posto com o relatório que ninguém quer abrir
    K.balcao(s, 2.6, 0.66, 1.04, "liso#f4f5f1~.38", "marmore", -2.35, -1.15, 0.0, frisos=False, led="liso#7fe6ee!.35")
    for q in range(5):
        s.caixa(("liso#1f7a86~.42", "liso#e2701c~.42")[q % 2], (-3.37 + q * 0.51, 0.14, -0.812), (0.46, 0.78, 0.02), 0.008)
    with s.em(-2.35, 0, -1.15):
        K.computador(s, -0.35, 0.75, -0.48, "tela_custo", Q.tela("REPASSES × CUSTOS", Q.linha([[60, 62, 61, 64, 63, 66], [58, 63, 68, 74, 81, 90]], cores=("#4be08a", "#ff6a5a")), cor="#e2701c"), ry=0.0); K.telefone(s, 0.45, 0.75, -0.46); K.placa_mesa(s, "HOSPITAL REGIONAL", "LOTAÇÃO: SIM", 0.0, 1.04, 0.20, w=0.58); K.pasta(s, -0.75, 1.04, 0.02, 0.1, "#e2701c", "CUSTOS", 0.06); K.torre_papeis(s, 0.95, 1.04, 0.0, 0.22); K.xicara(s, 0.42, 1.04, 0.05)
    K.cadeira_giratoria(s, "tecido#1f7a86", x=-2.65, z=-2.05, ry=0.0)
    # espera junto à janela
    K.longarina(s, 4, "liso#1f8a96~.42", 0.62, -4.28, 1.15, PI / 2, 0.46); P.lixeira_pedal(s, -4.32, -0.42, "liso#c8323c~.4", "INFECTANTE", PI / 2)
    # a maca do corredor
    P.maca(s, -0.35, 2.35, PI / 2 + 0.05); P.suporte_soro(s, -1.62, 2.72, 0.4, 1)
    with s.em(1.02, 0, 2.62, 0.15):
        s.caixa("liso#f3f4f0~.4", (0, 0, 0), (0.50, 0.96, 0.03), 0.008); [s.caixa("liso#f3f4f0~.4", (0, 0, 0.16 * q), (0.50, 0.03, 0.30), 0.006) for q in (1,)]
        with s.em(0, 0.60, 0.018):
            s.arte("provis", 0.44, 0.62, Q.cartaz("Leito<br>provisório", "bed", Q.LARANJA, "desde 2016"), ppm=260)
    P.carrinho(s, 2.35, -0.62, 0.0, "#c8323c", 5); s.modelo("cadeira_rodas", 3.85, 0, 1.85, -0.9, 1.0); P.cilindro_o2(s, 4.32, -0.65, 1.35, "#3f8f5a", True); K.vaso(s, "samambaia", -4.15, 2.95, 1.0)
    K.guia(s, [(-1.45, 3.45), (-1.45, 0.55), (-2.35, 0.55)], "#1f7a86"); K.guia(s, [(1.62, 3.45), (1.62, -0.75)], lj); K.no_chao(s, "leitos", 1.62, 0.55, 0.62, 0.34, y=0.005, html=f'<div class="f c pb" style="background:{lj};color:#fff;font-size:34cqh">LEITOS</div>')
    s.info["pontos"] = {"mural-triagem": [-3.35, 1.95, -3.2], "relatorio-financeiro": [-2.70, 1.35, -1.05]}
    s.info["pessoas"] = [[-0.45, 0.75], [2.55, 0.55]]; s.info["figurantes"] = [[-4.20, 0.84, PI / 2, 0.46], [-4.20, 1.46, PI / 2, 0.46], [-2.65, -2.03, 0.0, 0.49], [-0.35, 2.35, PI / 2 + 0.05]]; s.info["gestor"] = [0.95, 0.15, 0.1]


def vizinho(s):
    """Gabinete de Pedra Alta: pedras fundamentais, fotos de inauguração e a maquete do hospital que não existe."""
    vd, md = "liso#2f6b45~.42", "mogno"
    K.casca(s, "tabua", "parede#f2dfb6", vd, "N", janelas=[("W", 0.1, 1.7, 1.45, 0.95)], barra=(0.92, "pedra#d8c39c"), rodape="pedra#a88f6a", roda=md, vista="serra", cor_porta=vd)
    with s.parede("N", 0.0, 2.62, 0.075):
        P.faixa_pano(s, "faixa", 4.1, 0.44, Q.faixa("PEDRA ALTA MERECE!", "#2f6b45", "#ffe39a", ""), 0.02, dupla=False)
    # mesa do prefeito, de costas para a janela
    K.tapete(s, -2.35, 0.1, 2.5, 3.6)
    K.mesa_executiva(s, 2.3, 1.05, x=-2.75, z=-0.05, mat=md, couro="couro#2f4a35~.42", ry=PI / 2); K.cadeira_giratoria(s, "couro#6a3a1c~.45", alto=True, x=-3.78, z=-0.05, ry=PI / 2, base=K.CROMO)
    with s.em(-2.75, 0.7815, -0.05, PI / 2):
        K.papeis(s, 0.0, 0, -0.18, 2, 0.05, chave="doc6"); K.placa_mesa(s, "PREFEITO OSVALDO", "PEDRA ALTA EM PRIMEIRO", 0.0, 0, 0.38, w=0.50); K.caneta_tinteiro(s, 0.02, 0, 0.16); K.telefone(s, 0.80, 0, -0.12, PI - 0.3, "liso#2f6b45~.3"); s.modelo("radio", -0.80, 0, -0.08, 0.3, 1.0); K.xicara(s, 0.36, 0, 0.0); K.pasta(s, -0.42, 0, 0.0, 0.15, "#2f6b45", "DESCONTO 30%", 0.05); s.modelo("xadrez_jogo", 0.74, 0, 0.26, 0.2, 0.75)
    for z in (-0.72, 0.68):
        s.modelo("cadeira_jantar", -1.55, 0, z, -PI / 2 + (0.15 if z < 0 else -0.15), 1.0)
    # três pedras fundamentais da mesma obra
    for i, (z, v, a) in enumerate(((-2.35, "obra", "2009"), (-1.55, "serra", "2015"), (2.05, "parque", "2021"))):
        K.cartaz(s, "W", -z, 1.78, 0.66, 0.50, f"pf{i}", Q.foto_evento(("osvaldo", "goncalo") if i else ("osvaldo",), v, f"1ª PEDRA {a}", "#2f6b45"), K.OURO)
    K.cartaz(s, "W", -2.85, 1.78, 0.62, 0.50, "pf3", Q.foto_evento(("osvaldo", "juninho"), "jardim", "ELEVADOR", "#c8323c"), K.OURO)
    K.bandeira(s, -4.25, -1.14, "pedraalta", PI / 2 + 0.2); K.bandeira(s, -4.25, 1.12, "brasil", PI / 2 - 0.1)
    # retrato e estante
    with s.parede("N", -3.95, 1.86):
        K.quadro(s, "osv", 0.92, 1.18, Q.retrato("osvaldo", "feliz", "#7a8a4a", legenda="Osvaldo Reis · Prefeito"), K.OURO, 0.075, 0.05)
    s.modelo("cristaleira", -2.45, 0, -3.05, 0, 0.92)
    # carta-oferta do terreno
    with s.parede("N", 3.38, 1.86):
        K.quadro(s, "terreno", 1.95, 1.24, f'<div class="f" style="background:#f7f0dc;padding:4cqh 3cqw;gap:3cqw"><div style="width:56%;height:100%">{Q.mapa_regiao(8, ["TERRENO<br>DOADO", "Brejo", "Morro", "Estrada<br>de terra"], ["#f0cf6a", "#9cc7a0", "#c9a27a", "#d8cdb4"], "papel", 420, 380, pinos=[(8, Q.VERMELHO), (0.1, "#000"), (0.1, "#000"), (0.1, "#000")], tam=6)}</div><div style="flex:1;display:flex;flex-direction:column;justify-content:center;gap:4cqh;color:#3a2a14"><div class="pd" style="font-size:12cqh;font-weight:800;line-height:1">Carta-oferta</div><div class="mao" style="font-size:9.4cqh;line-height:1.02;color:#24407a">“Doamos o terreno.<br>Pedra Alta merece<br>o centro!”</div><div style="font-size:6cqh;font-weight:800;color:{Q.VERMELHO}">90 min da cidade mais próxima</div></div></div>', md, 0.05, 0.035)
    # maquete
    blocos = [(-0.35, -0.12, 0.50, 0.40, 0.26, "#f4f3ee"), (0.12, -0.12, 0.42, 0.24, 0.30, "#f4f3ee"), (0.52, -0.10, 0.34, 0.15, 0.34, "#e9e4d4"), (-0.35, 0.24, 0.26, 0.11, 0.18, "#e9e4d4")]
    def topo(s, y):
        s.caixa("liso#c8323c~.4", (-0.35, y + 0.42, 0.02), (0.11, 0.035, 0.02), 0.002); s.caixa("liso#c8323c~.4", (-0.35, y + 0.382, 0.02), (0.035, 0.11, 0.0215), 0.002); s.cil("liso#3a3d44~.5", (0.52, y + 0.15, -0.10), 0.13, 0.006, seg=24); s.caixa("liso#f4c63a~.4", (0.52, y + 0.156, -0.10), (0.02, 0.003, 0.12), 0.001); s.caixa("liso#f4c63a~.4", (0.52, y + 0.1565, -0.10), (0.09, 0.003, 0.02), 0.001); s.caixa("asfalto", (0.10, y, 0.36), (1.75, 0.004, 0.10), 0.001)
        with s.em(0.42, y, 0.22, -0.2):
            s.caixa("liso#f6f4ee~.4", (0, 0.10, 0), (0.30, 0.15, 0.008), 0.002); [s.caixa("nogueira", (q * 0.12, 0, 0), (0.012, 0.12, 0.012), 0.002) for q in (-1, 1)]
            with s.em(0, 0.175, 0.006):
                s.arte("breve", 0.285, 0.135, Q.placa("Em breve", Q.VERMELHO, "desde 2009"), ppm=500)
    K.maquete(s, 2.55, 0.75, 0.0, 2.05, 1.10, blocos, ("mq", Q.placa("Hospital de Pedra Alta", "#2f6b45", "maquete em tamanho real do orçamento")), md, extra=topo)
    # a pedra fundamental de verdade, com a pá dourada
    with s.em(4.02, 0, -1.55, -0.2):
        s.caixa("concreto", (0, 0, 0), (0.80, 0.34, 0.62), 0.03); s.almofada("pedra#cbb48c", (0, 0.32, 0), (0.62, 0.42, 0.46), (0.6, 0.7), 16, 8)
        with s.em(0, 0.52, 0.232):
            s.arte("pedra", 0.34, 0.20, Q.nome("PEDRA FUNDAMENTAL", "usada 3 vezes"), ppm=420)
        s.tubo(K.OURO, [(0.50, 0.55, 0.02), (0.56, 1.42, -0.18)], 0.016, 8); s.tubo(K.OURO, [(0.46, 1.42, -0.18), (0.66, 1.42, -0.18)], 0.014, 8); s.caixa(K.OURO, (0.485, 0.24, 0.09), (0.22, 0.32, 0.018), 0.008)
    # canto da roça
    s.modelo("engradado_v", -3.95, 0, 2.70, 0.2, 1.0); s.modelo("poltrona_madeira", -2.55, 0, 2.65, PI - 0.35, 0.92); K.vaso(s, "pachira", 2.20, -2.95, 0.80); K.lixeira(s, -1.75, -1.45, "liso#4a2a1c~.45"); K.cabideiro(s, 4.30, 2.75)
    s.info["pontos"] = {"maquete": [2.55, 1.55, 0.75], "oficio-prefeito": [-2.70, 1.10, 0.0]}
    s.info["pessoas"] = [[-0.55, 1.35]]; s.info["figurantes"] = [[-0.95, -1.75, 0.3]]; s.info["gestor"] = [0.75, 1.75, 0.0]


def transporte(s):
    """Central de Transporte: o mapa das rotas, o rádio ligado e as viagens que voltam vazias."""
    lj = "liso#e2701c~.42"
    K.casca(s, "concreto#c4c2bb", "parede#e8edf3", lj, "N", janelas=[("W", -2.55, 1.2, 1.15, 1.20)], barra=(0.55, "liso#3a4152~.5"), rodape="liso#2a303d~.5", vista="avenida", cor_porta=lj, teto=None)
    for x, f in ((-3.1, 26), (-0.75, 28), (0.95, 9)):                            # as luminárias ficam longe da ambulância: logo acima do teto dela, estourava
        for z in (-1.5, 1.5):
            s.luz("area", x, 2.86, z, f, "ffeeda", (1.3, 0.35), alvo=(x, 0, z))
    # mapa de rotas na parede oeste
    rotas = [(20, 30, 50, 52), (80, 24, 50, 52), (30, 78, 50, 52), (76, 74, 50, 52), (50, 52, 58, 16)]; sv = "".join(f'<path d="M{a} {b}Q{(a + c) / 2 + 6} {(b + d) / 2 - 8} {c} {d}" fill="none" stroke="{k}" stroke-width="1.5" stroke-dasharray="{t}"/>' for (a, b, c, d), k, t in zip(rotas, ("#c8323c", "#2a5be0", "#3f8f5a", "#e2701c", "#6a4fa8"), ("0", "3 2", "0", "3 2", "3 2")))
    with s.parede("W", 0.55, 1.72):
        K.quadro(s, "rotas", 3.05, 1.72, Q.tela("ROTAS DO DIA", f'<div style="position:relative;height:100%">{Q.mapa_regiao(77, CIDADES, ["#f4ead0", "#f3d6cf", "#dcefe2", "#dbe8f6", "#eadff2", "#f8e2d2", "#e8f0d2", "#e2e7ee"], "papel", 760, 400, tam=5.4)}<svg viewBox="0 0 100 100" preserveAspectRatio="none" style="position:absolute;inset:0;width:100%;height:100%">{sv}</svg></div>', cor="#e2701c", claro=True, sub="tracejado: volta vazia"), "liso#2a303d~.4", 0.04, 0.03, ppm=300)
    with s.parede("N", -3.35, 1.80):
        K.tv(s, "frota", 2.25, 1.34, Q.tela("FROTA DA REGIÃO", Q.kpi("14", "ambulâncias") + Q.kpi("1.260", "viagens por mês") + Q.kpi("38%", "ocupação", "#ffb03a") + Q.kpi("62%", "voltam vazias", "#ff6a5a") + Q.kpi("3", "esperando peça", "#ff6a5a") + Q.kpi("30 h", "até transferir", "#ffb03a"), cor="#e2701c", cols="1fr 1fr 1fr", sub="ao vivo"))
    with s.parede("N", 3.30, 1.82):
        K.quadro_branco(s, "viagens", 2.10, 1.28, Q.lousa("VIAGENS DE HOJE", ["06h Pedra Alta → Hospital", "10h Hospital → VAZIA", "11h Vila Serena → Hospital", "15h Hospital → VAZIA (de novo)"], riscadas=()))
    # mesa do rádio (de costas para nós, telas à vista)
    K.mesa_escritorio(s, 2.5, 0.85, x=-2.65, z=-0.95, tampo="liso#eceae4~.4", saia="liso#3a4152~.5", gav=1, ry=PI)
    with s.em(-2.65, 0.74, -0.95, PI):
        K.monitor(s, "tela_viag", 0.64, Q.tela("CUSTO POR VIAGEM", Q.barras([410, 285], ["Avulsa", "Regulada"], destaque=0, unid=""), cor="#e2701c", sub="em reais"), 0.42, 0, 0.10, PI + 0.12); K.monitor(s, "tela_mapa", 0.64, Q.tela("RASTREADOR", Q.mapa_regiao(77, [""] * 8, ["#223a66", "#294673", "#30527f"] * 3, "escuro", 420, 200, pinos=[(7, "#ffb03a")] * 8), cor="#23304a"), -0.34, 0, 0.10, PI - 0.12); K.teclado(s, 0.05, 0, -0.22, PI)
        s.caixa("liso#23262d~.45", (-0.98, 0, 0.05), (0.34, 0.16, 0.28), 0.012); s.caixa("liso#7dff9a!.45", (-0.92, 0.09, -0.092), (0.12, 0.035, 0.004), 0.001); [s.cil(K.PRATA, (-1.06 + i * 0.05, 0.045, -0.092), 0.012, 0.012, seg=10, eixo="z") for i in range(3)]; s.tubo(K.PRETO, [(-0.98, 0.16, 0.14), (-0.98, 0.62, 0.16)], 0.005, 5); P.microfone(s, -0.74, 0, -0.20, 0.3, 0.30, True)
        K.xicara(s, 0.88, 0, -0.10); K.papeis(s, 0.98, 0, 0.12, 5, 0.1, chave="doc2")
    K.cadeira_giratoria(s, "tecido#e2701c", x=-2.65, z=0.02, ry=PI)
    # quadro de chaves e peças
    with s.parede("W", 2.62, 1.80):
        s.caixa("liso#3a4152~.45", (0, -0.42, 0.03), (0.86, 0.84, 0.06), 0.01)
        with s.em(0, 0.32, 0.062):
            s.arte("chaves", 0.80, 0.14, Q.placa("Chaves", "#e2701c"), ppm=360)
        for i in range(12):
            x, y = -0.32 + (i % 4) * 0.21, 0.16 - (i // 4) * 0.20; s.tubo(K.PRATA, [(x, y, 0.06), (x, y - 0.005, 0.09), (x, y + 0.01, 0.095)], 0.004, 5)
            if i not in (2, 5, 7):
                s.caixa(("liso#e8b84a~.4", "liso#c8323c~.4", "liso#2a5be0~.4", "liso#3f8f5a~.4")[i % 4], (x, y - 0.115, 0.088), (0.045, 0.06, 0.012), 0.004); s.tubo(K.PRATA, [(x, y - 0.0, 0.09), (x, y - 0.06, 0.09)], 0.003, 4)
    def pecas(s, a, b, y, z, i):
        if i == 1:
            with s.em((a + b) / 2, y + 0.11, 0.18):
                s.arte("verba", min(0.8, b - a - 0.1), 0.19, Q.placa("Peças", Q.VERMELHO, "aguardando verba"), ppm=330)
        elif i in (0, 4):
            s.torno("liso#1d1e22~.8", ((a + b) / 2 - 0.2, y + 0.002, z), [(0.10, 0), (0.17, 0.01), (0.18, 0.06), (0.17, 0.11), (0.10, 0.12), (0.10, 0)], 20); s.modelo("ferramentas", (a + b) / 2 + 0.22, y, z, 0.2, 0.9)
        elif i == 3:
            K.caixa_papelao(s, (a + b) / 2 - 0.12, y, z, 0.34, 0.20, 0.28, 0.1, "FILTRO")
    P.prateleira(s, 1.75, 1.05, 0.42, 3, "liso#8f98a5~.4*.45", x=-3.70, z=-3.08, recheio=pecas)
    # ambulância na vaga
    P.furgao(s, 3.10, 0.55, -PI / 2, "#f4f5f6", "#e2701c", "TRANSPORTE", "8 MUNICÍPIOS")
    for x in (1.95, 4.25):
        s.quad("liso#f0c02a~.55", (x - 0.05, 0.002, 3.1), (x + 0.05, 0.002, 3.1), (x + 0.05, 0.002, -1.95), (x - 0.05, 0.002, -1.95))
    s.quad("liso#f0c02a~.55", (1.95, 0.0022, -1.90), (4.25, 0.0022, -1.90), (4.25, 0.0022, -2.0), (1.95, 0.0022, -2.0))
    K.no_chao(s, "vaga", 1.32, 2.55, 0.95, 0.42, f'<div class="f c pb" style="background:#f0c02a;color:#2a2410;font-size:40cqh">VAGA 1</div>')
    for i in range(3):
        s.torno("liso#1b1c20~.85", (4.28, i * 0.20, -2.80), [(0.17, 0), (0.29, 0.0), (0.33, 0.04), (0.33, 0.15), (0.29, 0.19), (0.17, 0.19), (0.15, 0.15), (0.15, 0.04), (0.17, 0)], 26)
    P.cone(s, 1.55, -2.35, 0.55); P.cilindro_o2(s, 1.97, -2.95, 1.25, "#3f8f5a", True)
    # descanso dos motoristas
    K.banco_madeira(s, 1.7, -4.18, 2.05, PI / 2, "carvalho"); K.bebedouro(s, -1.75, -3.02, 0.0); K.lixeira(s, -1.12, -0.85, "liso#e2701c~.5")
    s.info["pontos"] = {"painel-frota": [-3.35, 1.95, -3.2], "planilha-viagens": [-3.05, 1.30, -0.95]}
    s.info["pessoas"] = [[-0.30, 1.60]]; s.info["figurantes"] = [[-2.65, 0.0, PI, 0.49], [-4.08, 2.05, PI / 2, 0.45]]; s.info["gestor"] = [0.95, 0.55, 0.0]


SALAS = {"consorcio": consorcio, "cir": cir, "hospregional": hospregional, "vizinho": vizinho, "transporte": transporte}
