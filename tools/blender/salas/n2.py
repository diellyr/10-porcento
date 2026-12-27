"""Nível 2 — Secretaria Municipal."""
from __future__ import annotations

import math

import artes as Q
import kit as K
import pecas as P

PI = math.pi
BAIRROS = ["Centro", "Vila Nova", "Morro do Sol", "Jardim das<br>Flores", "Zona rural"]


def secretaria(s):
    """Mesa nova, ofícios em pilhas e um telefone que não para de tocar."""
    tl, par = "liso#17a493~.42", "parede#f3efe2"
    K.casca(s, "carpete#7d9a95", par, "carvalho", "S", janelas=[("W", -1.35, 1.5, 1.45, 0.95), ("W", 1.35, 1.5, 1.45, 0.95)], rodape="carvalho", vista="bairro")
    for z in (-1.35, 1.35):
        with s.parede("W", z, 1.675, 0.03):
            K.persiana(s, 1.55, 1.50, "liso#d9efe9~.55", 0.62)
    K.ripado(s, 0.4, 3.0, 2.60, "carvalho", friso=tl)
    with s.parede("N", 0.4, 2.02, 0.052):
        s.caixa("liso#17a493~.35", (-1.02, -0.27, 0), (0.54, 0.54, 0.03), 0.08); s.caixa(K.BRANCO, (-1.02, -0.17, 0.015), (0.11, 0.34, 0.02), 0.01); s.caixa(K.BRANCO, (-1.02, -0.055, 0.0155), (0.34, 0.11, 0.0215), 0.01)
        with s.em(0.30, 0, 0.002):
            s.arte("letreiro", 1.95, 0.52, Q.placa("Secretaria de Saúde", "#128a7b", "município que cuida (do protocolo)"), brilho=0.05, ppm=280)
    # mesa nova
    K.mesa_executiva(s, 2.7, 1.15, x=0.4, z=-0.85, mat="carvalho", couro="couro#1f6e64~.4", metal=K.CROMO); K.cadeira_giratoria(s, "couro#20242c~.42", alto=True, x=0.25, z=-2.0, ry=0.12, base=K.CROMO)
    with s.em(0.4, 0.7815, -0.85):
        K.telefone(s, 0.62, 0, 0.14, PI - 0.25, "liso#c8323c~.3"); s.caixa("liso#ffd23a!.8", (0.69, 0.075, 0.25), (0.02, 0.012, 0.02), 0.004)
        for i, r in enumerate((0.11, 0.155, 0.20)):                             # toca, toca, toca
            for q in (-1, 1):
                s.tubo("liso#ffb03a!.35", [(0.62 + q * (0.05 + r * math.cos(a)), 0.16 + r * math.sin(a) * 0.8, 0.14) for a in (-0.45, -0.15, 0.15, 0.45)], 0.0045, 5)
        K.torre_papeis(s, 1.10, 0, -0.08, 0.55); K.torre_papeis(s, 0.98, 0, 0.30, 0.24); K.torre_papeis(s, -1.12, 0, 0.12, 0.38); K.papeis(s, -0.05, 0, -0.20, 5, 0.05, chave="doc1"); K.papeis(s, -0.42, 0, 0.12, 4, 0.2, chave="doc1"); K.caneta_tinteiro(s, 0.02, 0, 0.16); K.placa_mesa(s, "GESTOR DA SAÚDE", "DESDE ONTEM", 0.02, 0, 0.42, w=0.50); K.pasta(s, 0.32, 0, -0.18, -0.15, "#17a493", "EMENDA 10%", 0.05); K.pasta(s, 0.32, 0.05, -0.18, 0.1, "#c98a3a", "DISPENSAS", 0.04); K.xicara(s, -0.62, 0, -0.22)
    for x, r in ((-0.45, 0.2), (1.30, -0.2)):
        K.cadeira_fixa(s, "tecido#17877a", x, 0.62, PI + r, K.CROMO, True)
    # computador da compras, no aparador do fundo
    K.armario(s, 2.0, 0.74, 0.50, "carvalho", x=3.35, z=-3.08, portas=4, puxador=K.CROMO, vent=False)
    with s.em(3.35, 0.74, -3.08):
        s.caixa(K.BRANCO, (0, 0, 0.005), (2.06, 0.03, 0.54), 0.006); K.monitor(s, "tela_ata", 0.66, Q.tela("CENTRAL DE COMPRAS", Q.tabela(["Item", "Na ata", "Última"], [["Seringa", Q.chip("R$ 0,41", Q.VERDE), "R$ 0,50"], ["Luva", Q.chip("R$ 29", Q.VERDE), "R$ 36"], ["Curativo", Q.chip("R$ 3,10", Q.VERDE), "R$ 3,80"]], "8.4cqh"), cor="#17a493", sub="1 nova mensagem"), -0.35, 0.03, -0.10, 0.15); K.teclado(s, -0.32, 0.03, 0.15, 0.1); K.impressora(s, 0.55, 0.03, 0.0)
    K.cadeira_giratoria(s, "tecido#17877a", x=2.75, z=-2.15, ry=PI + 0.5)
    with s.parede("N", 3.35, 1.86):
        K.quadro(s, "rede", 1.75, 1.12, Q.tela("REDE MUNICIPAL DE SAÚDE", Q.mapa_regiao(23, BAIRROS, ["#bfe0d6", "#f0dcae", "#d8c3e3", "#bcd3ee", "#d5d9dc"], "papel", 640, 380, pinos=[(5, Q.TEAL), (5, Q.VERMELHO), (5, Q.VERMELHO), (5, Q.TEAL), (4, Q.OURO)], tam=6), cor="#17a493", claro=True, sub="pino vermelho: falta médico"), K.CROMO, 0.03, 0.03)
    with s.parede("N", -2.35, 1.86):
        K.mural(s, 1.50, 1.05, [("in1", 0.46, 0.62, -0.44, 0.10, Q.bilhete("INDICADOS<br>do vereador:<br>1. Cunhado<br>2. Sobrinho<br>3. Genro", "#fff3a0")), ("in2", 0.40, 0.54, 0.08, 0.12, Q.cartaz("Protocolo<br>já!", "stamp", Q.TEAL, "o elevador não")), ("in3", 0.42, 0.30, 0.50, 0.24, Q.bilhete("Ligar p/ Lúcia", "#cfeaff")), ("in4", 0.40, 0.28, 0.48, -0.20, Q.bilhete("Quem é 10%?", "#ffd0d6", "#b3261e"))], n=6)
    K.arquivo_aco(s, -4.30, -3.03, mat="liso#c3cbc8~.42*.3"); K.arquivo_aco(s, -3.80, -3.03, mat="liso#c3cbc8~.42*.3", cheio=1); K.vaso(s, "ficus", -3.35, -2.95, 0.9)
    # ofícios que chegaram hoje (até as 10h)
    for x, z, h in ((2.02, -1.55, 0.72), (2.38, -1.22, 0.46), (-1.38, -1.35, 0.55), (-1.70, -1.02, 0.30)):
        K.torre_papeis(s, x, 0, z, h, 3)
    K.caixa_papelao(s, -3.95, 0, -0.62, 0.50, 0.34, 0.40, PI / 2 + 0.1, "OFÍCIOS", aberta=True); K.caixa_papelao(s, -3.98, 0, 0.0, 0.50, 0.34, 0.40, PI / 2 - 0.05, "OFÍCIOS"); K.caixa_papelao(s, -3.98, 0.34, 0.0, 0.46, 0.30, 0.38, PI / 2 + 0.12, "RE: OFÍCIOS")
    # espera
    s.modelo("sofa_classico", -4.05, 0, 1.85, PI / 2, 1.0); K.mesinha_centro(s, 3.55, 1.95, 0.95, 0.60, 0.40, "carvalho")
    for x, z, r in ((3.0, 2.72, PI - 0.15), (4.05, 2.72, PI + 0.2)):
        K.cadeira_fixa(s, "tecido#17877a", x, z, r, K.CROMO, True)
    with s.em(3.55, 0.41, 1.95):
        s.modelo("suculenta", 0.22, 0, 0.05, 0, 1.0); K.papeis(s, -0.18, 0, 0.0, 3, 0.2, chave="doc6")
    K.vaso(s, "pachira", 4.10, -0.60, 0.92); K.lixeira(s, 2.05, -0.35); K.cabideiro(s, -4.20, 2.97)
    s.info["luxo"] = [[3.62, 0.44, 1.92, 0.3], [-0.9, 0, 2.55, 0.3], [2.35, 0, 2.70, -0.3], [4.15, 0, 0.55, -0.4], [-2.35, 0, 2.75, 0.2], [-2.35, 0, -2.55, 0.2], [-2.95, 0, -0.55, 0.8]]
    with s.em(no="x_melhoria"):
        K.vaso(s, "ficus", 4.25, -2.15, 1.0); K.vaso(s, "samambaia", -1.55, -2.95, 1.05)
    s.info["pontos"] = {"n2-mesa": [0.35, 1.12, -0.75], "n2-pc": [3.0, 1.30, -2.95], "n2-pasta": [0.95, 1.15, -0.9], "n2-recado": [-2.35, 1.95, -3.2]}
    s.info["pessoas"] = [[-2.55, 0.95], [1.05, 1.95], [-1.85, 1.75]]; s.info["figurantes"] = [[-0.45, 0.64, PI + 0.2, 0.47]]; s.info["gestor"] = [2.45, 0.40, 0.3]


def planejamento(s):
    """Mapas, painéis de filas e uma cafeteira em três turnos."""
    az = "liso#2a5be0~.42"
    K.casca(s, "carpete#6a7790", "parede#e6ecf5", az, "S", janelas=[("W", 1.95, 1.4, 1.30, 1.05)], rodape="liso#3a4a68~.45", vista="cidade")
    with s.parede("N", -2.35, 1.86):
        K.quadro(s, "mapa_cob", 2.65, 1.62, Q.tela("COBERTURA DA ATENÇÃO PRIMÁRIA", Q.mapa_regiao(23, [f"{b}<br>{c}" for b, c in zip(BAIRROS, ("83%", "27%", "33%", "86%", ""))], ["#8fcfa8", "#e0604a", "#f0a05a", "#79c3a0", "#d5d9dc"], "papel", 700, 400, tam=6.4), cor=Q.AZUL, claro=True), "liso#2c3a55~.4", 0.035, 0.03, ppm=300)
    with s.parede("N", 0.55, 1.90):
        K.tv(s, "fila", 1.95, 1.18, Q.tela("FILA POR ESPECIALIDADE", Q.barras([2300, 1840, 1250, 900], ["Dermato", "Cardio", "Ortopedia", "Oftalmo"], destaque=(0, 1)), cor=Q.AZUL, sub="ao vivo, infelizmente"))
    with s.parede("N", 2.72, 1.84):
        K.quadro_branco(s, "metas", 1.62, 1.22, Q.lousa("METAS DO ANO", ["Zerar a fila", "Diminuir a fila", "Entender a fila", "Comprar cadeira p/ a fila"], riscadas=(0, 1)))
    K.rack(s, 4.20, -2.98)
    K.armario(s, 2.6, 0.74, 0.44, "liso#eef1f5~.4", x=-2.35, z=-3.10, portas=5, vent=False); K.impressora(s, -3.2, 0.74, -3.10); K.caixa_arquivo(s, -1.35, 0.74, -3.10, 0.0, "#2a5be0", "PAS"); K.caixa_arquivo(s, -1.52, 0.74, -3.10, 0.0, "#e8b84a", "LOA"); K.caixa_arquivo(s, -1.69, 0.74, -3.10, 0.0, "#c8323c", "PPA")
    # bancada de dados: um lado trabalha, o outro mostra
    K.mesa_reuniao(s, 3.9, 1.55, x=0.15, z=-0.28, mat="carvalho", base="liso#2c3a55~.4", canto=0.10)
    with s.em(0.15, 0.7515, -0.28):
        K.monitor(s, "tela_l", 0.60, Q.sistema("Regulação", "#2a5be0"), 0.05, 0, -0.28, PI); K.teclado(s, 0.05, 0, -0.56, PI)
        K.monitor(s, "tela_a", 0.62, Q.tela("INSUMOS DA REDE", Q.linha([[60, 58, 51, 44, 36, 22, 9]], meta=30), cor="#c8323c", sub="abaixo da linha"), -1.15, 0, 0.02, 0.12); K.teclado(s, -1.12, 0, 0.36, 0.1)
        K.monitor(s, "tela_b", 0.62, Q.tela("VAGAS ABERTAS", Q.tabela(["Cargo", "Vagas"], [["Médico", Q.chip("14", Q.VERMELHO)], ["Enfermeira", Q.chip("22", Q.VERMELHO)], ["Assessor", Q.chip("0", Q.VERDE)]], "9cqh"), cor=Q.AZUL), 1.20, 0, 0.02, -0.12); K.teclado(s, 1.17, 0, 0.36, -0.1)
        K.papeis(s, 0.05, 0, 0.30, 6, 0.15, chave="doc2"); K.papeis(s, -0.50, 0, 0.48, 3, -0.2, chave="doc5"); K.xicara(s, 0.62, 0, 0.42); K.xicara(s, -0.62, 0, -0.42); K.xicara(s, 0.78, 0, -0.12); s.modelo("porta_lapis", 0.42, 0, 0.12, 0, 1.0); K.telefone(s, -1.62, 0, -0.35, PI); K.garrafa_agua(s, 1.72, 0, -0.38)
    K.cadeira_giratoria(s, "tecido#2a4fa8", x=0.20, z=-1.50, ry=0.0); K.cadeira_giratoria(s, "tecido#2a4fa8", x=-1.0, z=1.12, ry=PI + 0.1); K.cadeira_giratoria(s, "tecido#2a4fa8", x=1.42, z=1.12, ry=PI - 0.2)
    # café em três turnos
    K.cafe(s, -4.38, 0.55, PI / 2, 1.9, "liso#eef1f5~.4")
    K.cartaz(s, "W", -0.55, 1.62, 0.92, 0.62, "cafe3", Q.placa("Café 24 horas", "#6b3f1c", "3 turnos · sem hora extra", "coffee")); K.cartaz(s, "W", -1.75, 1.72, 0.60, 0.86, "dengue", Q.cartaz("Água<br>parada?", "bug", Q.VERMELHO, "fila também"))
    with s.parede("W", 0.45, 2.10):
        K.relogio(s, 0.18, (3, 0), az)
    with s.parede("W", -2.75, 1.70):
        K.quadro_branco(s, "turnos", 0.95, 0.80, Q.lousa("TURNOS DO CAFÉ", ["1º coar", "2º requentar", "3º culpar o 2º"]))
    # mapas enrolados, mapoteca e caixas
    with s.em(3.80, 0, 0.62, 0.0):
        s.caixa("liso#5f7392~.42*.25", (0, 0, 0), (1.35, 0.86, 0.72), 0.012)
        for k in range(6):
            s.caixa("liso#7389ab~.4*.25", (0, 0.05 + k * 0.132, 0.362), (1.28, 0.122, 0.012), 0.004); [s.caixa(K.CROMO, (q * 0.35, 0.10 + k * 0.132, 0.372), (0.16, 0.014, 0.012), 0.004) for q in (-1, 1)]
        with s.em(-0.02, 0.8615, 0.0, rx=-PI / 2):
            s.arte("planta", 1.05, 0.60, Q.mapa_regiao(23, BAIRROS, ["#cfe0f2"] * 5, "papel", 640, 366, tam=5), ppm=260)
        for i, (x, r) in enumerate(((-0.42, 0.2), (0.15, -0.3))):
            with s.em(x, 0.895, 0.12 + 0.1 * i, r):
                s.cil("liso#f3f0e6~.8", (-0.38, 0, 0), 0.030, 0.76, seg=12, eixo="x", oco=False)
    s.torno("liso#3a4a68~.5", (3.95, 0, 2.15), [(0, 0), (0.17, 0), (0.19, 0.46), (0.175, 0.46), (0.155, 0.02), (0, 0.02)], 18)
    for i in range(7):
        a = i * 0.9; s.tubo(("liso#f3f0e6~.8", "liso#dfe8f4~.8", "liso#f0e2c4~.8")[i % 3], [(3.95 + 0.06 * math.cos(a), 0.03, 2.15 + 0.06 * math.sin(a)), (3.95 + 0.15 * math.cos(a), 0.82 + 0.05 * (i % 3), 2.15 + 0.15 * math.sin(a))], 0.030, 10)
    for i, (x, y, z, t) in enumerate(((3.95, 0, -1.05, "FILA 2022"), (3.95, 0.32, -1.05, "FILA 2023"), (3.92, 0.64, -1.02, "FILA 2024"), (3.55, 0, -1.55, "FILA 2025"))):
        K.caixa_papelao(s, x, y, z, 0.46, 0.32, 0.36, (0.05, -0.1, 0.12, 0.4)[i], t)
    K.vaso(s, "filodendro", -4.15, -2.35, 1.0); K.vaso(s, "samambaia", -4.15, 2.85, 1.1); K.lixeira(s, -2.25, -0.35); K.bebedouro(s, -4.36, 1.95, PI / 2)
    s.info["pontos"] = {"n2-painel-mapa": [-2.35, 1.95, -3.2], "n2-painel-fila": [0.55, 2.0, -3.2], "n2-mesa-dados": [0.15, 1.12, -0.05], "n2-quadro-metas": [2.72, 1.95, -3.2]}
    s.info["pessoas"] = [[2.64, 0.62]]; s.info["figurantes"] = [[0.20, -1.48, 0.0, 0.49], [-3.05, 1.55, -1.9]]


def prefeitura(s):
    """Bandeiras, retrato oficial e uma agenda cheia de inaugurações."""
    par, md = "parede#ead9b8", "mogno"
    K.casca(s, "espinha", par, md, "S", janelas=[("W", -1.25, 1.35, 1.65, 0.80), ("W", 1.35, 1.35, 1.65, 0.80)], barra=(0.90, md), rodape=md, roda=md, vista="parque", avanco=0.05)
    for z in (-1.25, 1.35):
        with s.parede("W", z):
            K.par_cortinas(s, 1.35, 2.66, "tecido#7a1f2e", larg=0.46)
    K.tapete(s, 0.4, 0.05, 4.7, 3.3)
    with s.parede("N", 0.4, 1.88):
        K.quadro(s, "lucia", 1.05, 1.34, Q.retrato("lucia", "feliz", "#8a6a4a", legenda="Lúcia Andrade · Prefeita"), K.OURO, 0.085, 0.06)
    for x, b, r in ((-0.95, "municipio", 0.35), (1.60, "brasil", 0.2), (2.05, "estado", 0.1)):
        K.bandeira(s, x, -2.98, b, r)
    with s.parede("N", -2.72, 1.80):
        K.quadro(s, "agenda", 1.72, 1.30, Q.calendario("INAUGURAÇÕES", (1, 2, 3, 5, 6, 8, 9, 10, 12, 13, 15, 16, 17, 19, 20, 22, 23, 24, 26, 27, 29, 30), "FITA", Q.VERMELHO), md, 0.05, 0.035)
    K.estante(s, 1.75, 2.42, 0.36, 5, md, x=3.62, z=-3.15, recheio="livros")
    K.mesa_executiva(s, 2.8, 1.15, x=0.4, z=-0.62, mat=md, couro="couro#4a1a1c~.4"); K.cadeira_giratoria(s, "couro#5a1f20~.42", alto=True, x=0.4, z=-2.42, base=K.CROMO)
    with s.em(0.4, 0.7815, -0.62):
        K.papeis(s, 0.0, 0, -0.22, 3, 0.04, chave="doc6"); K.pasta(s, -0.45, 0, -0.10, 0.12, "#8a2430", "COOPERATIVA", 0.05); K.pasta(s, -0.45, 0.05, -0.10, -0.1, "#c98a3a", "OBRAS PARADAS", 0.05); K.caneta_tinteiro(s, 0.05, 0, 0.15); K.telefone(s, 1.08, 0, -0.15, PI - 0.3, "liso#efe6cf~.35"); K.luminaria_banqueiro(s, -1.10, 0, 0.18, forca=6); K.placa_mesa(s, "PREFEITA", "CORTA FITA EM 3 SEGUNDOS", 0.0, 0, 0.40, w=0.50); K.xicara(s, 0.45, 0, -0.12); s.modelo("relogio_mesa", 0.78, 0, 0.22, 0.2, 0.8)
    for x, r in ((-0.45, 0.2), (1.28, -0.2)):
        s.modelo("cadeira_palacio", x, 0, 0.82, PI + r, 1.0)
    # sofá e chapas de inauguração
    s.modelo("sofa_capitone", -4.08, 0, 0.05, PI / 2, 1.0); s.modelo("mesa_centro", -3.10, 0, 0.05, 0, 0.88)
    with s.em(-3.10, 0.343, 0.05):
        K.xicara(s, 0.05, 0, -0.25); K.xicara(s, -0.08, 0, 0.18)
    s.modelo("aparador", -4.36, 0, -2.42, PI / 2, 0.66)
    with s.em(-4.36, 0.449, -2.42, PI / 2):
        s.modelo("busto", -0.42, 0, 0, 0.1, 0.9); s.modelo("enciclopedia", 0.35, 0, 0, 0, 0.8)
    for i, (z, k, fx, qm) in enumerate(((0.05, "fo1", "PONTE Nº 1", ("lucia", "nelson")), (-2.60, "fo2", "CHAFARIZ", ("lucia", "cornelio")), (2.75, "fo3", "RAMPA", ("lucia", "osvaldo")))):
        K.cartaz(s, "W", z, 1.72, 0.74, 0.54, k, Q.foto_evento(qm, "parque", fx), K.OURO)
    # placas prontas, só falta a obra
    with s.em(3.62, 0, -0.95, 0.12):
        for i, (t, sub) in enumerate((("CRECHE", "inaugurada pela 3ª vez"), ("PONTE", "falta o rio"), ("UBS", "falta o médico"))):
            with s.em(-0.52 + i * 0.52, 0.0, 0.0, 0, -0.16):
                s.caixa("escovado#c9a03a~.3", (0, 0, 0), (0.47, 0.62, 0.03), 0.01)
                with s.em(0, 0.31, 0.0165):
                    s.arte(f"chapa{i}", 0.42, 0.56, f'<div class="f c col pd" style="background:linear-gradient(135deg,#d9b04a,#b98a2a);color:#3a2408;padding:5cqw;gap:4cqh"><div style="font-size:15cqw;font-weight:800">{t}</div><div style="font-size:8.4cqw;line-height:1.1">{sub}</div><div style="font-size:7cqw">Lúcia Andrade</div></div>', ppm=280)
        s.caixa(md, (0, -0.001, -0.02), (1.75, 0.05, 0.30), 0.006)
    K.fita_inaugural(s, 3.35, 1.75, 1.65, -0.12)
    s.modelo("relogio_pendulo", -1.62, 0, -3.10, 0, 0.92); K.vaso(s, "pachira", -4.05, 2.85, 0.9); K.lixeira(s, 2.02, -0.25, "liso#4a2a1c~.45")
    s.info["pontos"] = {"n2-mesa-pref": [0.15, 1.12, -0.6]}; s.info["pessoas"] = [[0.4, -1.60], [-2.75, 1.35]]; s.info["figurantes"] = [[1.28, 0.84, PI - 0.2, 0.47]]


def camara(s):
    """Comissão de Saúde da Câmara: bancadas, microfones e plateia."""
    md, tec = "nogueira", "tecido#5a3f8a"
    K.casca(s, "carpete#5d4a78", "parede#ece5f1", md, "N", janelas=[("W", -1.55, 1.2, 1.15, 1.35), ("W", 1.05, 1.2, 1.15, 1.35)], barra=(1.12, md), rodape=md, roda=md, vista="cidade", cor_porta=md)
    # mesa diretora no estrado
    P.estrado(s, 0, -0.78, 3.5, 1.55, 0.16, md, "carpete#7a68a0"); 
    with s.em(0, 0.16, 0):
        P.bancada(s, 0, -0.42, 0.0, 3.0, 3, md, 0.60, 0.78, nomes=[("1ª SECRETARIA", "anota tudo"), ("PRESIDÊNCIA", "dorme pouco"), ("VICE", "espera")])
        for x in (-1.0, 0.0, 1.0):
            K.cadeira_giratoria(s, "couro#3a2a52~.42", alto=x == 0, x=x, z=-1.05, ry=0.0)
        s.modelo("relogio_mesa", 0.48, 0.79, -0.42, 0.1, 0.7); s.cil("nogueira", (0.28, 0.79, -0.28), 0.05, 0.02, seg=16)
        with s.em(0.28, 0.83, -0.28, 0.6):                                     # martelo
            s.cil("nogueira", (-0.05, 0, 0), 0.022, 0.10, seg=12, eixo="x"); s.tubo("nogueira", [(0, 0, 0), (0.0, 0.0, 0.18)], 0.008, 8)
    # bancadas dos vereadores
    for q, nm in ((-1, [("VER. NELSON", "bloco do cafezinho"), ("VEREADORA", "ausente")]), (1, [("CONVIDADO", "fala por 10 min"), ("VEREADOR", "aliado")])):
        P.bancada(s, q * 3.0, 0.62, -q * 0.30, 2.35, 2, md, 0.56, 0.78, nomes=nm)
        for i in (-1, 1):
            c, d = math.cos(-q * 0.30), math.sin(-q * 0.30); lx, lz = i * 0.62, -0.72; K.cadeira_giratoria(s, "couro#3a2a52~.42", x=q * 3.0 + lx * c + lz * d, z=0.62 - lx * d + lz * c, ry=-q * 0.30) if i == q else None
    P.tribuna(s, 0, 0.98, 0.0, "tribuna", Q.nome("TRIBUNA LIVRE", "tempo: 3 min (de verdade)"), md)
    # plateia
    K.poltrona_auditorio(s, tec, -2.65, 2.42, PI, 6, 0.62, md); K.poltrona_auditorio(s, tec, 2.65, 2.42, PI, 6, 0.62, md)
    # painel de votação, brasão e bandeiras
    with s.parede("N", -3.30, 1.98):
        K.tv(s, "voto", 2.15, 1.18, Q.votacao("COMISSÃO DE SAÚDE", [("Nelson", "s"), ("Tião", "s"), ("Dalva", "n"), ("Ciro", "a"), ("Bete", "s"), ("Lino", "")], 3, 1), prof=0.05)
    with s.parede("N", 3.38, 2.02):
        s.caixa(md, (0, -0.42, 0.02), (1.05, 0.98, 0.04), 0.02)
        with s.em(0, 0.08, 0.045):
            s.torno("escovado#d9a83a~.3", (0, 0, 0), [(0, 0), (0.33, 0), (0.33, 0.02), (0.29, 0.034), (0, 0.034)], 32, eixo="z") ; s.caixa("liso#6a4fa8~.35", (0, -0.13, 0.03), (0.26, 0.26, 0.02), 0.05)
            with s.em(0, 0, 0.053):
                s.arte("brasao", 0.24, 0.24, f'<div class="f c" style="background:{Q.ROXO};color:#ffe08a">{Q.icone("landmark", t=2.2, estilo="font-size:78cqh")}</div>', ppm=360)
        with s.em(0, -0.35, 0.042):
            s.arte("casa", 0.95, 0.13, Q.placa("Câmara Municipal", "#4a3578"), ppm=360)
    for x, b in ((2.45, "municipio"), (4.28, "brasil")):
        K.bandeira(s, x, -2.95, b, 0.2)
    for i, (z, qm, l) in enumerate(((2.55, "valdemar", "1998"), (-0.25, "toninho", "2006"), (-2.80, "nelson", "hoje"))):
        K.cartaz(s, "W", z, 1.86, 0.50, 0.64, f"pres{i}", Q.retrato(qm, "serio", "#6a5a80", legenda=l), K.OURO)
    K.armario(s, 1.3, 0.80, 0.42, md, x=-4.40, z=-1.05, ry=PI / 2, portas=3, puxador=K.OURO, vent=False)
    with s.em(-4.40, 0.80, -1.05, PI / 2):
        s.modelo("garrafa_termica", -0.30, 0, 0, 0, 1.0); [K.xicara(s, 0.0 + i * 0.12, 0, 0.04 * (i % 2)) for i in range(3)]; K.torre_papeis(s, 0.45, 0, 0, 0.18)
    K.vaso(s, "filodendro", -4.15, -2.85, 1.0); K.lixeira(s, 1.75, 1.35, "liso#3a2a52~.5")
    s.info["pontos"] = {"n2-mesa-cam": [-0.35, 1.25, -0.35]}
    s.info["pessoas"] = [[-2.62, -0.27], [2.62, -0.27], [-2.62, -0.27], [2.62, -0.27]]; s.info["figurantes"] = [[-3.58, 2.44, PI, 0.47], [2.96, 2.44, PI, 0.47], [-2.34, 2.44, PI, 0.47]]


def ubs(s):
    """UBS Esperança: espera cheia, agentes com pranchetas e a geladeira que ninguém desliga."""
    vd = "liso#4fb596~.42"
    K.casca(s, "granilite#dfeadf", "parede#eaf5ee", vd, "N", janelas=[("W", 0.15, 1.9, 1.25, 1.10)], barra=(1.0, "liso#8fd0b4~.45"), rodape="granilite#b9c4b6", roda=vd, vista="jardim", cor_porta=vd)
    # recepção à esquerda da porta
    K.balcao(s, 2.7, 0.66, 1.06, "liso#f4f5f1~.38", "granilite", -2.95, -1.35, 0.0, frisos=False, led="liso#8ff0cf!.35")
    for q in (-1, 0, 1):
        s.caixa((vd, "liso#e8b84a~.42", "liso#4f9fd0~.42")[q + 1], (-2.95 + q * 0.86, 0.14, -1.012), (0.78, 0.80, 0.02), 0.008)
    with s.em(-2.95, 0, -1.35):
        K.computador(s, 0.05, 0.75, -0.48, "tela_reg", Q.tela("ATENDIMENTOS POR BAIRRO", Q.barras([38, 21, 17, 9, 15], ["V. Nova", "M. do Sol", "Centro", "Flores", "Outros"], unid="%", destaque=0), cor="#2f8f72"), ry=0.0); K.telefone(s, 0.80, 0.75, -0.46); K.placa_mesa(s, "ACOLHIMENTO", "SENTE QUE LÁ VEM FILA", 0.0, 1.06, 0.20, w=0.56); K.pasta(s, -0.62, 1.06, 0.02, 0.15, "#4fb596", "REGISTRO", 0.05); K.papeis(s, 0.65, 1.06, 0.03, 6, -0.1, chave="doc2"); s.modelo("suculenta", 1.12, 1.06, 0.05, 0, 1.0); P.prancheta(s, -1.05, 1.06, 0.03, 0.2)
    K.cadeira_giratoria(s, "tecido#2f8f72", x=-2.90, z=-2.22, ry=0.0)
    K.estante(s, 1.75, 2.05, 0.34, 5, "liso#eef2ee~.45", x=-3.70, z=-3.16, recheio="az", cores=["#4fb596", "#e8b84a", "#4f9fd0", "#e9ece6"], cornija=False)
    with s.parede("N", -2.35, 1.80):
        K.quadro_branco(s, "visitas", 0.86, 1.10, Q.lousa("VISITAS DE HOJE", ["Dona Zefa", "Seu Raimundo", "Rua 7 inteira", "Cachorro bravo ✗"], riscadas=(3,), tam=11))
    # vacinas
    P.geladeira(s, 2.62, -2.98, 0.0, 0.92, 2.0, 0.68, "VACINAS", "+4,0 °C", 0.92, "#2f8f72"); P.geladeira(s, 3.62, -2.98, 0.0, 0.92, 2.0, 0.68, "NÃO DESLIGUE", "+4,1 °C", 0.75, "#c8323c")
    s.tubo("liso#e8852a~.5", [(4.10, 0.35, -3.30), (4.24, 0.02, -3.05), (4.28, 0.015, -2.4), (4.52, 0.015, -2.1), (4.62, 0.30, -1.9)], 0.010, 6, 0.10)
    K.cartaz(s, "N", 4.36, 1.62, 0.42, 0.58, "tomada", Q.cartaz("Não<br>puxe!", "zap", Q.VERMELHO, "é sério"))
    # espera
    for z, n, x in ((2.42, 5, -2.75), (1.10, 5, -2.75)):
        K.longarina(s, n, "liso#3fa585~.42", 0.64, x, z, PI, 0.46)
    P.totem_senha(s, -0.72, 1.55, -0.3, "senha", Q.cartaz("Senha", "receipt", "#2f8f72", "acabou às 7h"), "#4fb596")
    # cantinho das crianças
    s.torno("liso#f2c84a~.45", (3.35, 0, 2.0), [(0.95, 0.0005), (0.95, 0.009), (0.944, 0.012), (0, 0.012)], 48, mapa=True); s.cil("liso#f4f5f1~.4", (3.35, 0.44, 2.0), 0.42, 0.035, seg=28); s.cil(vd, (3.35, 0.012, 2.0), 0.05, 0.43, seg=12)
    for i, c in enumerate(("#c8323c", "#2a5be0", "#e2701c")):
        a = i * 2.1 + 0.4; s.torno(f"liso{c}~.42", (3.35 + 0.68 * math.cos(a), 0.012, 2.0 + 0.68 * math.sin(a)), [(0, 0), (0.13, 0), (0.12, 0.25), (0.15, 0.26), (0.15, 0.29), (0, 0.29)], 16)
    for i, (x, z, c) in enumerate(((3.22, 1.92, "#c8323c"), (3.32, 1.90, "#2a5be0"), (3.27, 1.91, "#e8b84a"), (3.50, 2.12, "#3f8f5a"))):
        s.caixa(f"liso{c}~.45", (x, 0.475 + (0.08 if i == 2 else 0), z), (0.08, 0.08, 0.08), 0.008)
    # mesa dos agentes comunitários
    K.mesa_escritorio(s, 1.5, 0.70, x=1.55, z=-0.62, tampo="carvalho", saia=vd, gav=0)
    with s.em(1.55, 0.74, -0.62):
        for i in range(3):
            P.prancheta(s, -0.48 + i * 0.34, 0, 0.05 - 0.04 * i, 0.15 * (i - 1), ("doc2", "doc5", "doc1")[i])
        s.modelo("megafone", 0.52, 0, -0.05, 0.6, 0.8); K.caneta(s, 0.05, 0, 0.27, 0.5)
    for i, c in enumerate(("#4fb596", "#e8b84a")):                              # mochilas da visita
        with s.em(0.62, 0, -0.35 - i * 0.55, 0.3 + i):
            s.almofada(f"tecido{c}", (0, 0, 0), (0.34, 0.42, 0.22), (0.4, 0.5), 16, 8); s.almofada(f"tecido{c}", (0, 0.05, 0.11), (0.26, 0.20, 0.08), (0.4, 0.5), 12, 6); s.tubo(K.GRAFITE, [(-0.05, 0.42, 0), (0, 0.48, 0), (0.05, 0.42, 0)], 0.010, 6)
    # paredes
    with s.parede("W", 2.35, 1.72):
        K.mural(s, 1.35, 0.95, [("ub1", 0.42, 0.56, -0.40, 0.05, Q.cartaz("Vacina<br>é amor", "syringe", "#2f8f72", "e agulha")), ("ub2", 0.40, 0.54, 0.06, 0.06, Q.cartaz("Dengue<br>não", "bug", Q.VERMELHO, "vire a garrafa")), ("ub3", 0.36, 0.28, 0.46, 0.18, Q.bilhete("Falta médico<br>2ª a 6ª", "#fff3a0")), ("ub4", 0.36, 0.26, 0.46, -0.20, Q.bilhete("Grupo de<br>caminhada", "#d8f3cf"))], n=5)
    K.cartaz(s, "W", -1.65, 1.74, 0.62, 0.88, "crianca", Q.cartaz("Pesagem<br>do bebê", "baby", "#4f9fd0", "quinta, com fé")); K.cartaz(s, "W", -2.60, 1.74, 0.62, 0.88, "idoso", Q.cartaz("Pressão<br>12 por 8", "heart-pulse", Q.LARANJA, "a sua, não a do SUS"))
    P.balanca(s, 4.15, -1.05, -PI / 2); K.bebedouro(s, -4.36, -0.30, PI / 2); K.vaso(s, "samambaia", -4.2, 2.85, 1.0); K.vaso(s, "pachira", 4.15, 0.55, 0.85); K.ventilador_pe(s, -0.55, 2.72, PI + 0.7); K.lixeira(s, -0.95, 0.55, "liso#2f8f72~.5")
    with s.em(no="x_melhoria"):
        K.vaso(s, "pachira", 0.2, 3.0, 0.95); K.vaso(s, "samambaia", 1.75, 3.0, 1.05); P.baloes(s, -4.25, 0.15, 1.75, 5, ("#4fb596", "#e8b84a", "#2a5be0"), 5)
    s.info["pontos"] = {"n2-balcao": [-3.2, 1.35, -1.25]}; s.info["pessoas"] = [[1.55, 0.62]]; s.info["figurantes"] = [[-3.39, 2.44, PI, 0.46], [-2.11, 2.44, PI, 0.46], [2.75, 0.05, -1.3], [-2.90, -2.20, 0.0, 0.49]]


SALAS = {"secretaria": secretaria, "planejamento": planejamento, "prefeitura": prefeitura, "camara": camara, "ubs": ubs}
