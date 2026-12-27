"""Nível 1 — UPA Municipal."""
from __future__ import annotations

import math

import numpy as np

import artes as Q
import kit as K
import pecas as P
import plantas as V

PI = math.pi


def recepcao(s):
    """A fila começa aqui: cadeiras cheias, senha, triagem e um painel que insiste em marcar o tempo de espera."""
    am = "liso#e7a23a~.42"
    K.casca(s, "granilite", "parede#f6ecd6", am, "N", janelas=[("W", -0.95, 1.7, 1.25, 1.05), ("W", 1.55, 1.7, 1.25, 1.05)], barra=(1.0, "azulejo#eaf0e6"), roda=am, rodape="granilite#c9c4ba", vista="bairro", cor_porta="liso#e7a23a~.4")
    # televisão da espera (a tela é desenhada pelo jogo) e o posto de triagem embaixo dela
    with s.parede("N", -3.28, 2.03):
        s.caixa(K.PRETO, (0, -0.60, 0.035), (2.30, 1.20, 0.06), 0.012); s.caixa("liso#6ff0a6!.4", (1.05, -0.585, 0.0655), (0.03, 0.008, 0.002), 0.001)
    s.info["tv"] = [-3.28, 2.03, -3.292, 2.2, 1.1]
    K.mesa_escritorio(s, 1.7, 0.70, x=-3.45, z=-2.15, saia="liso#e7a23a~.45", tampo="carvalho", gav=-1); K.cadeira_giratoria(s, "tecido#3a6fa8", x=-3.0, z=-2.85, ry=0.3)
    with s.em(-3.45, 0.74, -2.15):
        K.computador(s, 0.45, 0, -0.02, "tela_sis", Q.tela("CLASSIFICAÇÃO DE RISCO", Q.tabela(["Senha", "Cor", "Espera"], [["B-041", Q.chip("vermelho", Q.VERMELHO), "já!"], ["B-042", Q.chip("amarelo", "#c98a1e"), "1h20"], ["B-043", Q.chip("verde", Q.VERDE), "3h"], ["B-044", Q.chip("azul", Q.AZUL), "2027"]], "8.4cqh"), cor="#c98a1e"), ry=0.35)
        P.prancheta(s, -0.45, 0, 0.05, 0.2); K.placa_mesa(s, "TRIAGEM", "UM DE CADA VEZ", -0.05, 0, 0.27, w=0.36)
        s.caixa("liso#2c4f7a~.4", (-0.15, 0, -0.12), (0.17, 0.09, 0.13), 0.02); s.tubo(K.PRETO, [(-0.15, 0.05, -0.05), (-0.02, 0.02, 0.05), (-0.18, 0.02, 0.12), (-0.28, 0.03, 0.02)], 0.006, 6, 0.04)
    K.cadeira_fixa(s, "tecido#c98a2e", -4.0, -1.25, PI - 0.3); P.balanca(s, -2.25, -2.95, 0.0)
    # balcão da recepção, de lado para a porta: quem atende fica à direita
    K.balcao(s, 3.3, 0.72, 1.08, "carvalho", "marmore", 2.45, -0.85, -PI / 2, led="liso#ffd9a0!.35")
    with s.em(2.45, 0, -0.85, -PI / 2):
        K.computador(s, 0.55, 0.75, -0.50, "tela_fila", Q.tela("FILA DE HOJE", Q.barras([38, 52, 61, 77, 94], ["8h", "10h", "12h", "14h", "16h"], destaque=4), cor="#e2701c", sub="só piora"), w=0.56, torre=-0.9); K.telefone(s, -0.25, 0.75, -0.50); K.papeis(s, -0.62, 0.75, -0.52, 6, 0.2, chave="doc1"); K.xicara(s, 1.05, 0.75, -0.45)
        K.torre_papeis(s, 1.35, 1.08, 0.0, 0.26); K.placa_mesa(s, "INFORMAÇÕES", "VOLTAMOS JÁ (DESDE CEDO)", 0.35, 1.08, 0.22, w=0.52); K.carimbo(s, -0.45, 1.08, 0.05); K.bandeja_docs(s, -0.95, 1.08, 0.02, 3); s.modelo("suculenta", -1.4, 1.08, 0.08, 0, 1.0)
    K.cadeira_giratoria(s, "tecido#3a6fa8", x=3.95, z=-0.25, ry=-PI / 2 + 0.5)
    # prontuários e avisos atrás do balcão
    K.estante(s, 1.55, 2.15, 0.36, 5, "liso#d8d2c4~.5", x=3.82, z=-3.16, recheio="az", cores=["#e7a23a", "#d9d2bf", "#c8623a", "#3a6fa8", "#d9d2bf"], cornija=False); K.arquivo_aco(s, 2.62, -3.03, mat="liso#a9a392~.45*.25", cheio=2); K.caixa_papelao(s, 2.62, 1.34, -3.05, 0.42, 0.26, 0.38, 0.1, "FICHAS 2019")
    K.cartaz(s, "N", 2.45, 2.22, 0.62, 0.86, "silencio", Q.cartaz("Silêncio", "volume-x", Q.VERMELHO, "a fila está pensando"))
    with s.parede("N", -1.98, 1.35):
        P.gel(s)
    # espera
    for x, n in ((-3.10, 4), (0.12, 4)):
        K.longarina(s, n, "liso#e08a2a~.42", 0.68, x, 2.36, PI, 0.46)
    K.longarina(s, 3, "liso#e08a2a~.42", 0.68, -3.42, 1.02, PI, 0.46)
    P.totem_senha(s, 1.62, 1.15, -0.35, "senha", Q.cartaz("Retire<br>sua senha", "receipt", "#c98a1e", "a de ontem também vale"), "#e7a23a")
    K.no_chao(s, "linha", 1.32, -0.85, 0.34, 2.9, f'<div class="f c" style="background:{Q.OURO}"><div class="pb" style="writing-mode:vertical-rl;transform:rotate(180deg);font-size:48cqw;color:#3a2408;white-space:nowrap">AGUARDE ATRÁS DA LINHA</div></div>')
    K.guia(s, [(0.0, -3.3), (0.0, -0.10), (-1.75, -0.10)], "#e7a23a"); K.guia(s, [(0.2, -3.3), (0.2, 1.15), (1.05, 1.15)], "#3a6fa8")
    # paredes, água, cadeira de rodas
    K.cartaz(s, "W", 0.30, 1.72, 0.62, 0.86, "maos", Q.cartaz("Lave<br>as mãos", "droplets", Q.TEAL, "depois de assinar também")); K.cartaz(s, "W", -2.55, 1.72, 0.70, 0.94, "paciencia", Q.cartaz("Tenha<br>paciência", "clock", Q.LARANJA, "paciente nós já temos")); K.cartaz(s, "W", 2.85, 1.72, 0.56, 0.80, "vacina", Q.cartaz("Vacine-se", "syringe", Q.AZUL, "quando chegar"))
    K.bebedouro(s, -4.36, -0.32, PI / 2); s.modelo("cadeira_rodas", 3.75, 0, 1.75, -2.2, 1.0); K.ventilador_pe(s, 2.55, 2.55, PI + 0.6); K.lixeira(s, -1.62, 1.35, "liso#5d6670~.5"); K.vaso(s, "filodendro", -4.15, 2.95 - 0.1, 0.9)
    with s.em(no="x_melhoria"):
        K.vaso(s, "pachira", 4.22, -1.75, 0.95); K.vaso(s, "calathea", -1.62, -2.92, 1.1); K.vaso(s, "samambaia", 4.25, 0.95, 1.0)
    with s.em(no="x_degradado"):
        s.modelo("saco_lixo", 3.05, 0, 2.75, 0.4, 1.0); s.modelo("saco_lixo", 3.55, 0, 2.85, 2.0, 0.8); s.modelo("piso_molhado", -1.55, 0, -0.55, 0.5, 1.0); s.torno("liso#5a7fb0~.4", (-1.05, 0, -1.35), [(0, 0), (0.12, 0), (0.155, 0.26), (0.165, 0.265), (0.15, 0.27), (0.13, 0.05), (0, 0.05)], 18); s.cil("liso#8fb4c4~.05", (-1.05, 0.16, -1.35), 0.138, 0.004, seg=18)
        for i, (x, z, r) in enumerate(((-1.5, -1.0, 0.36), (-1.05, -0.7, 0.24), (-1.85, -0.75, 0.2))):
            s.cil("liso#a9bcc2~.05", (x, 0.001, z), r, 0.0025, seg=22, bisel=0.001)
    s.info["pontos"] = {"quadro": [-3.28, 2.05, -3.2], "pc-balcao": [3.0, 1.25, -0.30], "p-patio": [-0.9, 1.5, -3.2], "p-enfermagem": [0.9, 1.5, -3.2]}
    s.info["pessoas"] = [[-2.35, 0.05]]
    s.info["figurantes"] = [[-4.1, 0.35, 0.9], [-3.72, -2.92, 0.15]] + [[x, 2.34, PI, 0.46] for x in (-4.12, -2.76, -0.90, 0.46, -3.44, 1.14)]


def farmacia(s):
    """Prateleiras de caixas, etiquetas coloridas e uma planilha que ninguém atualiza."""
    vd = "liso#4fb596~.42"
    K.casca(s, "porcelanato#e6ece8", "parede#e9f4ee", vd, "S", janelas=[("W", -1.35, 1.7, 1.2, 1.1)], barra=(1.0, "azulejo#d9ece3"), roda=vd, vista="bairro")
    aco = "liso#b9c3bf~.4*.35"
    # três estantes: o conteúdo muda com o estoque do jogo
    lugares = ((-3.55, -3.08, 0.0, 2.05), (-1.42, -3.08, 0.0, 2.05), (-4.38, -1.35, PI / 2, 1.9))
    for x, z, r, w in lugares:
        P.prateleira(s, w, 2.25, 0.46, 5, aco, x, z, r, recheio=lambda *a: None)
    passo = (2.25 - 0.12 - 0.04) / 5
    for no, cheio in (("x_estoque", 0.94), ("x_falta", 0.14)):
        for j, (x, z, r, w) in enumerate(lugares):
            with s.em(x, 0, z, r, no=no):
                for k in range(5):
                    P.remedios(s, -w / 2 + 0.06, w / 2 - 0.06, 0.122 + k * passo, 0, passo - 0.09, 0.34, cheio, larg=(0.08, 0.18))
                if no == "x_falta":
                    with s.em(0.0, 1.12 + 0.08 * j, 0.245, rz=(-0.05, 0.04, 0.03)[j]):
                        s.caixa("liso#f3f0e8~.8", (0, -0.175, -0.004), (0.92, 0.35, 0.006), 0.001); s.arte("falta", 0.90, 0.33, Q.placa("Em falta", Q.VERMELHO, "volte com a sua receita e o remédio"), ppm=260)
    P.geladeira(s, 3.98, -2.98, 0.0, 0.92, 1.98, 0.68, "INSULINA", "+4,2 °C", 0.6, "#17a493")
    with s.parede("N", 1.62, 1.80):
        K.mural(s, 1.95, 1.12, [("mur1", 0.52, 0.68, -0.62, 0.08, Q.cartaz("Não tem<br>dipirona", "pill", Q.VERMELHO, "nem adianta pedir")), ("mur2", 0.62, 0.50, 0.02, 0.18, Q.tela("CONSUMO DO MÊS", Q.barras([40, 44, 41, 90], ["set", "out", "nov", "dez"], cor="#4fb596", destaque=3, corD=Q.VERMELHO, claro=True), cor="#4fb596", claro=True)), ("mur3", 0.40, 0.52, 0.66, 0.10, Q.DOCS["doc4"]), ("mur4", 0.44, 0.24, 0.02, -0.34, Q.bilhete("Validade:<br>olhar depois", "#ffd0d6"))], n=9)
    K.armario(s, 1.9, 0.92, 0.46, "liso#e6e3da~.45", x=1.62, z=-3.08, portas=4, vent=False)
    with s.em(1.62, 0.92, -3.08):
        s.caixa("granilite", (0, 0, 0.01), (1.96, 0.03, 0.52), 0.006); P.frascos(s, -0.85, -0.25, 0.031, -0.05, 0.16); K.impressora(s, 0.55, 0.03, 0.0); K.caixa_papelao(s, 0.02, 0.03, -0.02, 0.36, 0.26, 0.30, 0.1, "AMOSTRA")
    # mesa do consumo, com a tela virada para quem senta (e para quem visita)
    K.mesa_escritorio(s, 1.75, 0.78, x=0.35, z=0.85, ry=PI, tampo="carvalho", saia="liso#4fb596~.45", gav=-1); K.cadeira_giratoria(s, "tecido#2f7f68", x=0.45, z=1.62, ry=PI)
    with s.em(0.35, 0.74, 0.85):
        K.monitor(s, "tela_cons", 0.64, Q.tela("CONSUMO DE REMÉDIOS", Q.linha([[30, 32, 31, 35, 34, 78, 96], [30, 31, 31, 33, 33, 34, 35]]) + '<div style="display:flex;gap:4cqw;font-size:6.4cqh;font-weight:800"><span style="color:#4aa3ff">● comprado</span><span style="color:#ff9d4a">● entregue</span></div>', cor="#17a493", sub="não atualizar", rows="1fr auto"), -0.05, 0, -0.14, 0.0); K.teclado(s, -0.05, 0, 0.18, 0.0); K.papeis(s, 0.62, 0, 0.08, 7, 0.15, chave="doc2"); K.papeis(s, -0.64, 0, 0.10, 4, -0.1, chave="doc4"); K.xicara(s, 0.40, 0, -0.20); s.modelo("grampeador", -0.55, 0, -0.22, 0.6, 1.0)
    # conferência de lotes
    s.modelo("mesa_aco", 2.72, 0, -0.55, 0, 0.98)
    with s.em(2.72, 0.775, -0.55):
        K.caixa_papelao(s, -0.60, 0, -0.12, 0.46, 0.27, 0.36, 0.15, "LOTE 10%", aberta=True); K.caixa_papelao(s, -0.02, 0, -0.20, 0.36, 0.22, 0.30, -0.1, "SORO"); P.remedios(s, 0.22, 0.88, 0.001, -0.22, 0.30, 0.20, 1.0); P.prancheta(s, 0.18, 0, 0.20, 0.15, "doc4"); K.carimbo(s, 0.48, 0, 0.15); P.frascos(s, 0.60, 0.92, 0.001, 0.18, 0.13); K.pasta(s, -0.42, 0, 0.25, -0.2, "#4fb596", "CONFERIR")
    # chegada de caixas
    P.paleta(s, 3.85, 1.35, 0.06, 1.35, 1.10)
    with s.em(3.85, 0.13, 1.35, 0.06):
        for i, (x, y, z, r, t) in enumerate(((-0.33, 0, -0.27, 0.02, "SORO"), (0.33, 0, -0.27, -0.03, "GAZE"), (-0.33, 0, 0.27, 0.0, "DIPIRONA"), (0.33, 0, 0.27, 0.04, "LOTE 10%"), (-0.30, 0.40, -0.24, 0.1, "SERINGAS"), (0.30, 0.40, 0.18, -0.12, "SORO"))):
            K.caixa_papelao(s, x, y, z, 0.62, 0.40, 0.50, r, t, cor=("", "#f2dcc0", "#e9c9a0")[i % 3])
    # balcão de entrega
    K.balcao(s, 2.5, 0.62, 1.05, "liso#f3f4f1~.35", "marmore", -2.75, 0.95, 0.0, frisos=False, led="liso#8ff0cf!.35", trab=False)
    for q in (-1, 0, 1):
        s.caixa(vd, (-2.75 + q * 0.80, 0.14, 1.235), (0.72, 0.80, 0.02), 0.008)
    with s.em(-2.75, 1.05, 0.95):
        for q in (-1, 1):
            s.cil(K.CROMO, (q * 1.18, 0, -0.05), 0.014, 0.72, seg=8)
        s.caixa(vd, (0, 0.70, -0.05), (2.46, 0.24, 0.05), 0.01)
        with s.em(0, 0.82, -0.0235):
            s.arte("disp", 2.2, 0.20, Q.placa("Entrega de remédios", "#2f8f72", "hoje: receita médica e fé"), ppm=260)
        K.bandeja_docs(s, -0.85, 0, 0.02, 2); K.papeis(s, -0.35, 0, 0.05, 5, 0.1, chave="doc5"); P.remedios(s, 0.30, 0.72, 0.001, 0.0, 0.2, 0.22, 1.0); K.placa_mesa(s, "SENHA 0412", "ATENDENDO: 0007", 0.0, 0, 0.18, w=0.40); s.modelo("suculenta", 1.02, 0, 0.10, 0, 0.9)
    s.modelo("banqueta", -2.6, 0, 0.05, 0.4, 1.0); K.lixeira(s, 1.55, 1.25); P.lixeira_pedal(s, -4.40, 2.55, rot="VENCIDOS", ry=PI / 2)
    K.cartaz(s, "W", 0.95, 1.72, 0.60, 0.84, "receita", Q.cartaz("Letra de<br>médico?", "file-text", Q.AZUL, "aqui só o doutor entende")); K.cartaz(s, "W", -2.85, 1.72, 0.56, 0.80, "generico", Q.cartaz("Genérico<br>é igual", "pill", "#2f8f72", "a falta também"))
    s.modelo("escada", -2.42, 0, -2.45, 0.35, 0.92)
    with s.em(no="x_degradado"):
        s.modelo("saco_lixo", -0.85, 0, 2.75, 0.4, 0.95); K.caixa_papelao(s, -1.45, 0, 2.62, 0.5, 0.3, 0.4, 0.5, "VENCIDO", aberta=True); K.caixa_papelao(s, 1.75, 0, 2.55, 0.45, 0.3, 0.36, -0.3, "VENCIDO")
    s.info["pontos"] = {"estante": [-3.3, 1.45, -2.75], "pc-consumo": [0.30, 1.25, 0.72], "mural": [1.62, 1.95, -3.2], "caixas": [3.85, 1.10, 1.35], "mesa-conf": [2.72, 1.12, -0.55]}
    s.info["pessoas"] = [[2.55, 0.75]]; s.info["figurantes"] = [[-1.75, -1.95, 2.9], [0.45, 1.60, PI, 0.49]]


def enfermagem(s):
    """Macas, monitores antigos e o quadro de escala com mais riscos do que nomes."""
    az = "liso#5b8fd0~.42"
    K.casca(s, "porcelanato#dfe7ee", "parede#e8f0f8", az, "S", janelas=[("W", 0.05, 1.5, 1.2, 1.15), ("N", 3.62, 1.2, 1.1, 1.2)], barra=(1.05, "azulejo#d6e4f2"), roda=az, vista="jardim")
    # leitos com cortina
    for i, z in enumerate((-1.70, 0.62, 2.30)):
        if i < 2:
            P.cama(s, -3.60, z, PI / 2, cor="#5b8fd0")
        with s.parede("W", -z, 1.42):
            if i < 2:
                P.painel_leito(s, 1.5, "#5b8fd0")
    P.suporte_soro(s, -4.30, -0.92, 0.3, 2); P.monitor_paciente(s, -3.35, 0, -0.55, 0.75, "sinais", 88, 97, pedestal=True); P.suporte_soro(s, -4.35, 1.45, 0.3, 1)
    s.tubo(K.CROMO, [(-4.62, 2.42, -0.62), (-2.45, 2.42, -0.62), (-2.45, 2.42, 1.55), (-4.62, 2.42, 1.55)], 0.013, 6, 0.25)
    for a, b, z in ((-4.55, -3.95, 1.55),):
        with s.em(0, 0, z):
            s.cortina("tecido#a9cbe6", a, b, 0.35, 2.40, 6, 0.045, 0.94)
    with s.em(-2.45, 0, 1.18, PI / 2):
        s.cortina("tecido#a9cbe6", -0.30, 0.30, 0.35, 2.40, 6, 0.045, 0.94)
    P.maca(s, -3.55, 2.62, PI / 2)
    s.modelo("cadeira_plastica", -2.62, 0, -2.75, 0.4, 1.0)
    # escala
    with s.parede("N", -1.85, 1.86):
        K.quadro_branco(s, "escala", 2.15, 1.25, Q.escala(), 0.0)
    K.armario(s, 1.9, 0.86, 0.44, "liso#dfe5ea~.4", x=-1.85, z=-3.10, portas=4, vent=False)
    with s.em(-1.85, 0.86, -3.10):
        s.caixa("granilite", (0, 0, 0.01), (1.95, 0.03, 0.48), 0.006); P.frascos(s, -0.88, -0.38, 0.031, -0.02, 0.15); K.caixa_papelao(s, 0.02, 0.03, 0, 0.34, 0.20, 0.26, 0.1, "LUVAS"); K.caixa_papelao(s, 0.44, 0.03, 0.0, 0.34, 0.24, 0.26, -0.1, "GAZE"); s.modelo("maleta_medica", 0.78, 0.03, 0.02, 0.2, 0.8)
    # posto de enfermagem
    K.balcao(s, 3.3, 0.66, 1.05, "carvalho", "marmore", 2.35, -0.72, 0.0, led="liso#9fd0ff!.35")
    with s.em(2.35, 0, -0.72):
        K.computador(s, -0.05, 0.75, -0.48, "tela_sis", Q.tela("LEITOS", Q.tabela(["Leito", "Situação"], [["01", Q.chip("ocupado", Q.VERMELHO)], ["02", Q.chip("reservado", "#c98a1e")], ["03", "é a maca"]], "9cqh"), cor=Q.AZUL), ry=0.0); K.telefone(s, 0.72, 0.75, -0.46); K.papeis(s, -0.72, 0.75, -0.46, 6, 0.1, chave="doc5"); K.placa_mesa(s, "POSTO DE ENFERMAGEM", "2 POR ANDAR, 1 DE FÉRIAS", 0.0, 1.05, 0.20, w=0.62); P.prancheta(s, 1.12, 1.05, 0.02, 0.2); P.prancheta(s, -1.05, 1.05, 0.02, -0.15, "doc2"); K.xicara(s, 0.72, 1.05, 0.02); s.modelo("suculenta", -1.45, 1.05, 0.05, 0, 1.0)
        with s.em(1.35, 1.05, -0.05):
            s.torno("liso#e8b84a~.4", (0, 0, 0), [(0, 0), (0.03, 0), (0.034, 0.10), (0.03, 0.10), (0.028, 0.01), (0, 0.01)], 12); [s.tubo(f"liso{c}~.4", [(0.005 * i, 0.02, 0), (0.02 * (i - 1), 0.17, 0.01 * i)], 0.004, 5) for i, c in enumerate(("#c8323c", "#2a5be0", "#17181c"))]
    K.cadeira_giratoria(s, "tecido#2f5f9a", x=2.30, z=-1.60, ry=0.0); K.cadeira_giratoria(s, "tecido#2f5f9a", x=3.55, z=-1.75, ry=0.5)
    # remédios, pia e parede do posto
    P.prateleira(s, 1.55, 2.0, 0.42, 5, "liso#c3ccd4~.38*.4", 0.62, -3.10, 0.0, cheio=0.72); P.pia(s, 2.15, -3.08, 0.0, 1.15); P.carrinho(s, 3.45, -3.02, 0.0, "#c8323c")
    with s.em(3.45, 0.911, -3.02):
        s.modelo("maleta_medica", -0.05, 0, 0, 0.1, 0.8)
    K.cartaz(s, "N", 2.15, 1.72, 0.56, 0.78, "maos", Q.cartaz("Lave<br>as mãos", "droplets", Q.TEAL, "e não a consciência"))
    with s.parede("N", 1.62 - 0.05, 2.35):
        K.relogio(s, 0.17, (11, 52), "liso#5b8fd0~.4")
    with s.parede("N", 2.72, 1.42):
        P.gel(s)
    K.cartaz(s, "W", -2.45, 2.05, 0.60, 0.84, "greve", Q.cartaz("Procura-se<br>plantonista", "search", Q.VERMELHO, "viu, avise a Joana")); K.cartaz(s, "W", 2.95, 2.05, 0.56, 0.80, "silencio", Q.cartaz("Silêncio", "volume-x", Q.AZUL, "tem gente trabalhando dobrado"))
    K.guia(s, [(-0.35, 3.3), (-0.35, 0.15), (0.75, 0.15)], "#5b8fd0"); K.guia(s, [(-0.55, 3.3), (-0.55, 0.62), (-2.05, 0.62)], "#c8323c")
    P.cilindro_o2(s, 4.25, 0.85); s.modelo("cadeira_rodas", 3.6, 0, 2.35, -2.5, 1.0); P.lixeira_pedal(s, 0.35, -0.75, rot="INFECTANTE"); K.lixeira(s, 4.25, -1.25)
    with s.em(no="x_melhoria"):
        K.vaso(s, "ficus", -1.95, 2.85, 0.95); K.vaso(s, "samambaia", 1.95, 2.85, 1.1)
        P.monitor_paciente(s, -4.45, 1.62, 1.30, PI / 2 - 0.3, "sinais2", 72, 99)
    with s.em(no="x_degradado"):
        s.modelo("saco_lixo", -1.0, 0, 2.80, 0.4, 0.95); s.modelo("piso_molhado", 0.35, 0, 1.55, 0.4, 1.0); s.cil("liso#a9bcc2~.05", (0.9, 0.001, 1.7), 0.42, 0.0025, seg=22, bisel=0.001)
    s.info["pontos"] = {"escala": [-1.85, 1.95, -3.2], "monitor": [-3.35, 1.45, -0.55], "leitos": [-3.6, 1.0, 0.62]}
    s.info["pessoas"] = [[1.55, 0.62]]; s.info["figurantes"] = [[-2.15, 0.35, -1.5], [2.30, -1.58, 0.0, 0.49], [-3.60, -1.70, PI / 2]]


def administracao(s):
    """Sua mesa, sua caneta e uma pilha de papéis que se reproduz durante a noite."""
    par = "parede#f1dcbc"
    K.casca(s, "tabua", par, "mogno", "S", janelas=[("W", -1.05, 1.45, 1.35, 1.0), ("W", 1.45, 1.45, 1.35, 1.0)], barra=(0.92, "carvalho"), rodape="mogno", roda="mogno", vista="bairro")
    K.tapete(s, 0.35, 0.55, 3.9, 2.7, liso="tecido#8a3230", borda="tecido#d0a85c")
    for z in (-1.05, 1.45):
        with s.parede("W", z, 1.675, 0.03):
            K.persiana(s, 1.5, 1.40, "liso#efe6d0~.55", 0.55)
    # mesa em L: a pilha de papel já passou do monitor
    K.mesa_escritorio(s, 2.5, 0.95, x=0.45, z=-0.62, tampo="carvalho", pe="liso#6d5a48~.4*.2", saia="carvalho", gav=1); K.mesa_escritorio(s, 1.35, 0.58, x=-1.02, z=-1.72, ry=PI / 2, tampo="carvalho", pe="liso#6d5a48~.4*.2", saia="carvalho", gav=0)
    K.cadeira_giratoria(s, "couro#5a2f1c~.45", alto=True, x=0.15, z=-1.72, ry=0.15)
    with s.em(-1.02, 0.74, -1.72):
        K.monitor(s, "tela_sis", 0.58, Q.tela("NOTAS PARA ASSINAR", Q.tabela(["Fornecedor", "Valor"], [["Soro & Filhos", Q.chip("+ 10%", Q.VERMELHO)], ["Primo Obras", Q.chip("+ 10%", Q.VERMELHO)], ["Tinta Boa", Q.chip("+ 10%", Q.VERMELHO)], ["Buffet da Posse", Q.chip("+ 10%", Q.VERMELHO)]], "8.4cqh"), cor="#8a5528", sub="1.284 pendentes"), -0.12, 0, 0.12, PI / 2 - 0.1); K.teclado(s, 0.14, 0, 0.12, PI / 2); K.torre_papeis(s, -0.08, 0, -0.45, 0.34)
    with s.em(0.45, 0.74, -0.62):
        K.caneta_tinteiro(s, -0.12, 0, 0.14); K.papeis(s, -0.10, 0, -0.18, 4, 0.05, chave="doc3"); K.papeis(s, 0.24, 0, -0.14, 6, -0.12, chave="doc6"); K.telefone(s, -0.95, 0, -0.10, PI + 0.3); K.xicara(s, -0.55, 0, 0.16); K.torre_papeis(s, 1.02, 0, 0.12, 0.52); K.torre_papeis(s, 0.70, 0, 0.16, 0.30); K.pasta(s, 0.62, 0, -0.24, 0.2, "#c98a3a", "PASTA 10", 0.06); K.pasta(s, 0.62, 0.06, -0.24, -0.1, "#a8443a", "PRIMO LTDA", 0.04); K.placa_mesa(s, "GESTOR DA UPA", "ASSINA EM 3 VIAS", 0.02, 0, 0.36, w=0.50); K.luminaria_banqueiro(s, -0.98, 0, 0.28, forca=5); K.carimbo(s, 0.35, 0, 0.18)
    for x, z, h in ((2.05, -1.05, 0.62), (2.42, -0.80, 0.42), (2.10, -1.48, 0.86), (-1.70, -0.95, 0.38)):
        K.torre_papeis(s, x, 0, z, h, 3)
    for x, r in ((-0.35, 0.18), (1.20, -0.18)):
        K.cadeira_fixa(s, "couro#8a5a2a~.5", x, 0.72, PI + r, K.CROMO, True)
    # parede do fundo
    for i, x in enumerate((-4.32, -3.82, -3.32)):
        K.arquivo_aco(s, x, -3.03, mat="liso#8b8f78~.45*.25", cheio=(None, 2, None)[i])
    K.caixa_papelao(s, -4.28, 1.34, -3.05, 0.44, 0.28, 0.38, 0.06, "PARA ONTEM"); K.caixa_papelao(s, -3.55, 1.34, -3.05, 0.46, 0.32, 0.38, -0.08, "2021", aberta=True)
    with s.parede("N", -1.95, 1.86):
        K.mural(s, 1.55, 1.05, [("rec1", 0.44, 0.34, -0.48, 0.24, Q.bilhete("Assinar tudo<br>hoje!", "#fff3a0")), ("rec2", 0.40, 0.54, 0.04, 0.10, Q.cartaz("Funcionário<br>do mês", "crown", "#c98a1e", "o primo")), ("rec3", 0.40, 0.30, 0.52, 0.26, Q.bilhete("Ligar p/<br>Deputado", "#cfeaff")), ("rec4", 0.42, 0.30, 0.50, -0.20, Q.bilhete("10% = ?", "#ffd0d6", "#b3261e")), ("rec5", 0.42, 0.28, -0.46, -0.24, Q.bilhete("Roberto passou", "#d8f3cf"))], n=6)
    with s.parede("N", 0.12, 1.98):
        K.quadro(s, "prefeita", 0.80, 1.02, Q.retrato("lucia", "feliz", "#5a7aa8", legenda="Prefeita Lúcia Andrade"), "mogno", 0.06, 0.04)
    with s.parede("N", 1.78, 1.86):
        K.quadro_branco(s, "memo", 1.45, 1.02, Q.lousa("MEMORANDO Nº 10", ["1. Economizar papel", "2. Imprimir o memorando", "3. Em três vias", "4. Guardar tudo até 2090"], riscadas=(0,)))
    K.estante(s, 1.75, 2.30, 0.36, 5, "mogno", x=3.72, z=-3.15, recheio="misto", cores=["#8a2430", "#c98a1e", "#2f6b45", "#2a4a8a", "#d8d4c8"])
    with s.parede("N", 1.0, 2.62):
        K.ar_split(s)
    # sob as janelas: café e troféus
    K.armario(s, 2.6, 0.84, 0.44, "carvalho", x=-4.40, z=1.30, ry=PI / 2, portas=5, puxador=K.LATAO, vent=False)
    with s.em(-4.40, 0.84, 1.30, PI / 2):
        s.caixa("mogno", (0, 0, 0.005), (2.66, 0.03, 0.48), 0.008); K.cafeteira(s, 0.95, 0.03, 0.0); K.xicara(s, 0.62, 0.03, 0.08); K.xicara(s, 0.48, 0.03, -0.05); s.modelo("radio", 0.02, 0.03, -0.02, 0.15, 0.9)
    s.modelo("sofa_classico", 4.12, 0, 1.55, -PI / 2, 0.98); s.modelo("mesa_lateral", 4.10, 0, 0.42, 0, 0.9); K.vaso(s, "samambaia", 4.10, 0.42, 0.62, y=0.46)
    K.bandeira(s, 2.62, -2.98, "municipio", 0.2); K.ventilador_pe(s, -2.55, -2.35, 0.7); K.lixeira(s, 1.98, -0.12); K.cabideiro(s, -2.55, 2.85); K.vaso(s, "ficus", -4.15, -2.05, 0.95)
    s.info["luxo"] = [[-4.38, 0.87, 0.35, 1.2], [1.05, 0.014, 2.30, -0.35], [3.75, 0, -1.15, 0.3], [-0.95, 0, 2.62, -0.4], [2.35, 0, 2.55, 0.3], [-2.05, 0, -2.62, 0.25], [-3.05, 0, -0.75, 1.2]]
    s.info["pontos"] = {"mesa": [0.35, 1.15, -0.55], "recado": [-1.95, 1.95, -3.2], "memo": [1.78, 1.95, -3.2], "pc-adm": [-1.0, 1.25, -1.66], "pasta": [1.10, 1.15, -0.62]}
    s.info["pessoas"] = [[-2.75, 1.25], [3.05, 1.55], [2.95, -1.75], [-1.35, 2.30]]; s.info["figurantes"] = [[-0.35, 0.74, PI + 0.18, 0.47]]; s.info["gestor"] = [1.6, 1.8, 0.15]


def cofre(s):
    """Tesouraria: cofre antigo, livro-caixa aberto e gavetas de aluguel com dono discreto."""
    vd = "liso#4b6d5c~.4"
    K.casca(s, "xadrez", "parede#dfe7df", vd, "N", janelas=[("W", 1.75, 1.3, 0.62, 1.88), ("W", -1.75, 1.3, 0.62, 1.88)], barra=(1.05, "mogno"), rodape="mogno", roda="mogno", vista="bairro", cor_porta="liso#3d5a4c~.4")
    for z in (1.75, -1.75):                                                     # grades nas janelas altas
        with s.parede("W", z, 2.19, 0.02):
            for i in range(7):
                s.cil(K.GRAFITE, (-0.57 + i * 0.19, -0.31, 0), 0.013, 0.62, seg=8)
            s.caixa(K.GRAFITE, (0, -0.015, 0), (1.3, 0.03, 0.012), 0.003)
    # parede de gavetas de aluguel
    with s.em(-4.42, 0, -1.10, PI / 2):
        s.caixa("liso#4d565c~.4*.5", (0, 0, 0), (3.3, 1.78, 0.44), 0.012); s.caixa("liso#2c3236~.4*.5", (0, 0, 0.01), (3.34, 0.08, 0.46), 0.006); s.caixa(K.OURO, (0, 1.78, 0.0), (3.34, 0.03, 0.47), 0.008)
        for i in range(11):
            for k in range(8):
                x, y = -1.65 + 0.15 + i * 0.30, 0.11 + k * 0.208; ab = (i, k) in ((7, 4), (3, 5)); s.caixa("escovado#aeb6ba~.34", (x, y, 0.222 + (0.13 if ab else 0)), (0.286, 0.194, 0.016), 0.005); s.cil(K.OURO, (x + 0.085, y + 0.097, 0.230 + (0.13 if ab else 0)), 0.017, 0.010, seg=10, eixo="z"); s.caixa(K.OURO, (x - 0.05, y + 0.125, 0.2305 + (0.13 if ab else 0)), (0.09, 0.034, 0.003), 0.001)
                if ab:
                    s.caixa("escovado#8b9398~.4", (x, y, 0.29), (0.27, 0.012, 0.13), 0.002); s.caixa("liso#7fae7a~.8", (x, y + 0.012, 0.29), (0.20, 0.10, 0.10), 0.004)
    # mesa da tesouraria
    K.mesa_executiva(s, 2.7, 1.05, x=0.35, z=0.55, ry=PI, mat="mogno", couro="couro#1f4d3a~.4", prof_ped=0.88); K.cadeira_giratoria(s, "couro#2f4a3e~.45", x=0.35, z=1.72, ry=PI, base=K.CROMO)
    with s.em(0.35, 0.7815, 0.55):
        K.luminaria_banqueiro(s, -1.05, 0, -0.18, 0.0, forca=7); K.papeis(s, 0.05, 0, 0.18, 4, 0.05, chave="doc2"); K.placa_mesa(s, "TESOURARIA", "TROCO: 10%", 0.0, 0, -0.42, PI, w=0.46); K.placa_mesa(s, "TESOURARIA", "TROCO: 10%", 0.0, 0, -0.34, 0.0, w=0.46); K.caneta(s, 0.30, 0, 0.12, 0.3)
        with s.em(0.62, 0, 0.12, 0.0):                                          # calculadora de fita
            s.caixa("liso#d9d2bd~.45", (0, 0, 0), (0.26, 0.05, 0.32), 0.014); s.caixa("liso#26302c~.2", (0, 0.05, -0.09), (0.20, 0.022, 0.06), 0.004); s.quad(K.PAPEL, (-0.045, 0.075, -0.14), (0.045, 0.075, -0.14), (0.045, 0.26, -0.20), (-0.045, 0.26, -0.20))
            for i in range(4):
                for k in range(4):
                    s.caixa("liso#f3f0e8~.5" if i < 3 else "liso#c8623a~.5", (-0.075 + i * 0.05, 0.05, -0.02 + k * 0.042), (0.038, 0.014, 0.030), 0.004)
        for i, (x, z, n) in enumerate(((-0.60, -0.02, 9), (-0.50, 0.08, 14), (-0.66, 0.10, 6), (-0.42, -0.04, 11), (-0.55, 0.19, 4))):
            for k in range(n):
                s.cil("escovado#e0ac4c~.26", (x + 0.003 * ((k * 7) % 3 - 1), k * 0.0075, z), 0.021, 0.0068, seg=12, bisel=0.001)
        for i in range(3):
            s.caixa("liso#86b07a~.8", (-0.20 + i * 0.005, i * 0.022, 0.32), (0.16, 0.021, 0.075), 0.002); s.caixa(K.PAPEL, (-0.20 + i * 0.005, i * 0.022 + 0.0005, 0.32), (0.035, 0.0215, 0.077), 0.001)
    # livro-caixa num pedestal
    with s.em(-2.35, 0, 1.15, 0.45):
        s.torno("mogno", (0, 0, 0), [(0, 0), (0.24, 0), (0.24, 0.05), (0.08, 0.10), (0.055, 0.20), (0.045, 0.80), (0.09, 0.90), (0, 0.92)], 20); s.luz("ponto", 0, 1.75, 0.25, 3, "ffdca8", (0.08, 0.08))
        with s.em(0, 0.92, 0, rx=0.42):
            s.caixa("mogno", (0, 0, 0), (0.78, 0.03, 0.56), 0.008); s.caixa("mogno", (0, 0.03, 0.27), (0.78, 0.035, 0.02), 0.005); s.caixa("couro#6a1f1f~.5", (0, 0.03, 0), (0.70, 0.012, 0.48), 0.003)
            for q in (-1, 1):
                pag = Q.tela("", Q.tabela(["Dia", "Entrou", "Saiu"], [["02", "R$ 100", "R$ 90"], ["05", "R$ 200", "R$ 180"], ["09", "R$ 300", "R$ 270"], ["12", "R$ 400", "R$ 360"], ["18", "R$ 500", "R$ 450"], ["23", "R$ 900", "R$ 810"]], "6.2cqh"), claro=True).replace('class="top"', 'class="top" hidden style="display:none"') if q < 0 else '<div class="f c col mao" style="background:#f7f1de;color:#24407a;font-size:15cqh;line-height:1.1;padding:5cqw"><div>E os outros<br><b style="color:#b3261e">10%</b><br>cadê?</div></div>'
                s.caixa("folhas", (q * 0.168, 0.042, 0), (0.33, 0.030, 0.45), 0.004)
                with s.em(q * 0.168, 0.0735, 0, rx=-PI / 2):
                    s.arte("livro_e" if q < 0 else "livro_d", 0.32, 0.44, pag, ppm=420)
            s.quad("liso#c8323c~.7", (-0.012, 0.076, 0.25), (0.012, 0.076, 0.25), (0.012, 0.076, -0.22), (-0.012, 0.076, -0.22))
    # malotes, barras e carrinho
    s.modelo("carrinho_ind", -2.75, 0, 2.62, PI / 2 + 0.2, 0.62)
    def malote(x, y, z, r=0.0, e=1.0, txt=True):
        with s.em(x, y, z, r, e=e):
            s.torno("tecido#c9b48a", (0, 0, 0), [(0, 0), (0.15, 0.0), (0.19, 0.06), (0.195, 0.18), (0.15, 0.30), (0.06, 0.37), (0.055, 0.40), (0.10, 0.45), (0, 0.44)], 18, raio=lambda a, h: 1 + 0.035 * np.sin(a * 5 + h * 22)); s.torno("liso#8a5a2a~.8", (0, 0.365, 0), [(0.058, 0), (0.066, 0.01), (0.058, 0.022)], 14)
            if txt:
                with s.em(0, 0.17, 0.199):
                    s.arte("cifra", 0.17, 0.17, Q.texto_simples("R$", "#c9b48a", "#2f4a3e", "pb"), ppm=280)
    with s.em(-2.75, 0, 2.62, PI / 2 + 0.2):                                      # tampo do carrinho a 80,5 cm, prateleira do meio a 48,5 cm
        for x, y, z, r, e in ((-0.24, 0.806, 0.01, -0.95, 0.95), (0.24, 0.806, -0.02, -1.35, 0.88), (-0.23, 0.487, 0.0, -1.2, 0.62), (0.21, 0.487, 0.0, -0.9, 0.62)):
            malote(x, y, z, r, e)
    malote(1.92, 0, -2.75, 0.3, 1.1); malote(4.05, 0, -1.30, -0.3, 1.2)
    s.caixa("mogno", (4.05, 0, 0.55), (0.72, 0.42, 1.15), 0.014)
    for k in range(4):
        for i in range(5 - k):
            s.caixa("escovado#e8b040~.22", (4.05, 0.42 + k * 0.052, 0.55 + (i - (4 - k) / 2) * 0.105), (0.25, 0.050, 0.092), 0.010)
    with s.em(4.05, 0.21, 1.1265):
        s.arte("lastro", 0.56, 0.22, Q.placa("Lastro moral", "#3d5a4c", "em falta desde 1500"), ppm=300)
    # fundo: arquivo morto e relógio parado
    K.estante(s, 1.45, 2.20, 0.40, 5, "mogno", x=-3.02, z=-3.14, recheio=lambda s, a, b, y, z, i: [K.caixa_arquivo(s, a + 0.075 + k * 0.15, y, z, 0.0, ("#2f5a4a", "#7a3b2a", "#3a4a6a", "#8a6a2a")[(i + k) % 4], ("CAIXA 2", "1987", "RESTOS", "NÃO ABRIR", "2020", "RECIBOS")[(i * 3 + k) % 6]) for k in range(int((b - a) / 0.15))])
    K.cartaz(s, "W", 3.02, 1.62, 0.56, 0.80, "contar", Q.cartaz("Conte<br>até 10", "hand-coins", "#3d5a4c", "e separe um"), "mogno")
    with s.parede("W", 0.0, 2.25):
        K.relogio(s, 0.20, (10, 10), K.OURO)
    K.vaso(s, "filodendro", 4.20, 2.75, 0.95); K.lixeira(s, 1.62, 1.55, "liso#2f4a3e~.5")
    # volume do cofre animado (o jogo desenha o cofre; aqui ele só tapa e rebate a luz)
    with s.em(3.0, 0, -2.55, -0.18, e=1.15, no="fantasma"):
        g = "liso#2a2d33~.5"; s.caixa(g, (0, 0, -0.45), (1.5, 1.98, 0.08), 0.004, mapa=False); s.caixa(g, (0, 0, 0), (1.5, 0.20, 1.0), 0.004, mapa=False); s.caixa(g, (0, 1.86, 0), (1.5, 0.12, 1.0), 0.004, mapa=False)
        for q in (-1, 1):
            s.caixa(g, (q * 0.69, 0, 0), (0.12, 1.98, 1.0), 0.004, mapa=False)
        with s.em(-0.73, 0, 0.59, -1.75):
            s.caixa(g, (0.72, 0.10, 0.0), (1.44, 1.84, 0.14), 0.004, mapa=False)
    s.info["pontos"] = {"livro": [-2.35, 1.32, 1.15], "cofre-porta": [3.0, 1.6, -2.1], "mesa-cofre": [0.35, 1.18, 0.55]}
    s.info["pessoas"] = [[0.35, -0.95], [-3.35, 0.95]]; s.info["figurantes"] = [[0.35, 1.70, PI, 0.49], [-1.75, -1.95, 0.6]]


def observacao(s, cx, cz):
    """A sala de observação entregue: paredes, vidro, telhado e, desta vez, leitos dentro."""
    par, verde, w, d, h, b = "parede#f5f8f3", "liso#2f9a5f~.4", 3.24, 2.98, 2.50, 0.13; fz, fx = cz + d / 2, cx + w / 2
    s.caixa(par, (cx, b, cz), (w, h, d), 0.012, mapa=True, sem="b"); s.caixa("azulejo#cfe9dc", (cx, b, cz), (w + 0.02, 0.62, d + 0.02), 0.004, mapa=True, sem="tb")
    s.caixa(verde, (cx, b + 0.62, cz), (w + 0.035, 0.05, d + 0.035), 0.006); s.caixa("liso#fbfbf8~.5", (cx, b + h, cz), (w + 0.34, 0.12, d + 0.34), 0.012, mapa=True); s.caixa(verde, (cx, b + h + 0.12, cz), (w + 0.24, 0.20, d + 0.24), 0.012); s.caixa("concreto#d9d8d0", (cx, b + h + 0.27, cz), (w + 0.10, 0.055, d + 0.10), 0.004, mapa=True)
    # telhado: caixa-d'água e ar-condicionado
    s.torno("liso#2f6fb0~.45", (cx - 0.95, b + h + 0.32, cz - 0.75), [(0, 0), (0.40, 0), (0.46, 0.50), (0.48, 0.52), (0.48, 0.56), (0.30, 0.66), (0.09, 0.68), (0.09, 0.71), (0, 0.71)], 26)
    s.caixa("liso#e4e7e8~.4", (cx + 0.75, b + h + 0.36, cz - 0.55), (0.86, 0.58, 0.36), 0.02)
    with s.em(cx + 0.60, b + h + 0.65, cz - 0.368):
        s.torno("liso#2a2d31~.6", (0, 0, 0), [(0.22, 0), (0.22, 0.012), (0.20, 0.012), (0.20, 0.002), (0, 0.002)], 24, "z")
        for i in range(5):
            s.caixa("liso#c9cdd0~.4", (0, -0.17 + i * 0.085, 0.012), (0.42 - 0.16 * abs(i - 2) / 2, 0.012, 0.006), 0.002)
    leito = lambda n, cor: f'<div class="f" style="background:linear-gradient(180deg,#fdf3dc 0 62%,#d9e6df 62%);position:relative;overflow:hidden"><div style="position:absolute;left:0;top:0;width:20%;height:100%;background:repeating-linear-gradient(90deg,{cor} 0 5cqw,#fff3 5cqw 8cqw),{cor}"></div><div style="position:absolute;left:26%;bottom:17%;width:66%;height:17%;background:#fff;border-radius:3cqw 1cqw 0 0"></div><div style="position:absolute;left:28%;bottom:31%;width:17%;height:9%;background:#e9f3ff;border-radius:2cqw"></div><div style="position:absolute;left:45%;bottom:24%;width:47%;height:13%;background:{cor};border-radius:1cqw"></div><div style="position:absolute;left:25%;bottom:10%;width:2%;height:34%;background:#8f9aa3"></div><div style="position:absolute;left:92%;bottom:10%;width:2%;height:24%;background:#8f9aa3"></div><div style="position:absolute;right:7%;top:14%;width:24%;height:20%;background:#12303a;border-radius:1cqw;color:#6ff0a6;font-weight:800;font-size:11cqh;text-align:center;line-height:20cqh">{n}</div></div>'
    def janela(x, y, larg, alt, chave, html):                                  # caixilho com a cena de dentro
        for q, (xx, yy, ww, hh) in enumerate(((x, y - alt / 2 - 0.05, larg + 0.16, 0.05), (x, y + alt / 2, larg + 0.10, 0.05), (x - larg / 2 - 0.025, y - alt / 2, 0.05, alt), (x + larg / 2 + 0.025, y - alt / 2, 0.05, alt), (x, y - alt / 2, 0.028, alt))):
            s.caixa(verde if q else "marmore", (xx, yy, 0.03 if q else 0.05), (ww, hh, 0.09 if q else 0.14), 0.006)
        with s.em(x, y, 0.004):
            s.arte(chave, larg, alt, html, brilho=0.085, asp=0.06, ppm=150)
    with s.em(cx, b, fz):                                                      # frente: porta de vidro, janela, marquise e letreiro
        for xx in (-1.29, 0.07):
            s.caixa(verde, (xx, 0, 0.03), (0.06, 2.06, 0.09), 0.006)
        s.caixa(verde, (-0.61, 2.0, 0.03), (1.42, 0.06, 0.09), 0.006); s.caixa(verde, (-0.61, 0, 0.032), (0.035, 2.0, 0.05), 0.004)
        with s.em(-0.61, 1.0, 0.005):
            s.arte("dentro", 1.30, 2.0, '<div class="f" style="background:linear-gradient(180deg,#fff7e4 0 70%,#cfd9d2 70%);position:relative"><div style="position:absolute;inset:12% 14% 30% 14%;background:#fff;border-radius:2cqw"></div><div class="f c pb" style="position:absolute;left:0;top:18%;height:14%;color:#2f9a5f;font-size:9.6cqw">OBSERVAÇÃO</div><div style="position:absolute;left:20%;bottom:22%;width:60%;height:13%;background:#2f9a5f"></div><div style="position:absolute;left:18%;bottom:34%;width:64%;height:3%;background:#c9b48a"></div></div>', brilho=0.08, asp=0.06, ppm=110)
        for q in (-1, 1):
            s.caixa(K.CROMO, (-0.61 + q * 0.075, 0.80, 0.062), (0.022, 0.52, 0.022), 0.008)
        janela(0.86, 1.36, 1.10, 1.02, "leito1", leito("72", "#5fb48a")); s.caixa("liso#fbfbf8~.5", (-0.61, 2.16, 0.30), (1.62, 0.07, 0.62), 0.012)
        for q in (-1, 1):
            s.tubo(K.ACO, [(-0.61 + q * 0.70, 2.46, 0.02), (-0.61 + q * 0.70, 2.23, 0.52)], 0.010, 6)
    with s.em(cx, b + h + 0.22, fz + 0.125):
        s.arte("letreiro", 2.55, 0.185, '<div class="f c pb" style="background:#2f9a5f;color:#fff;font-size:78cqh;letter-spacing:.03em">SALA DE OBSERVAÇÃO</div>', ppm=220)
    with s.em(cx + 0.88, b + 2.21, fz + 0.050):
        P.faixa_pano(s, "aberta", 1.34, 0.40, Q.faixa("ABERTA", "#e8b84a", "#2c1a06", "com leito, lençol e tudo"), 0.02)
    with s.em(fx, b, cz, PI / 2):                                              # lado: duas janelas
        janela(-0.72, 1.36, 0.98, 0.94, "leito2", leito("80", "#5b8fd0")); janela(0.72, 1.36, 0.98, 0.94, "leito3", leito("68", "#d9a34a"))
    # rampa com corrimão, canteiro na porta
    s.peca("concreto#cfcac0", [(cx - 1.31, b, fz), (cx + 0.09, b, fz), (cx + 0.09, 0.004, fz + 0.92), (cx - 1.31, 0.004, fz + 0.92), (cx - 1.31, 0, fz), (cx + 0.09, 0, fz)], [[3, 2, 1, 0], [0, 4, 3], [2, 5, 1]], mapa=True)
    for q in (-1.27, 0.05):
        s.tubo(K.ACO, [(cx + q, b, fz + 0.06), (cx + q, b + 0.86, fz + 0.06), (cx + q, 0.90, fz + 0.86), (cx + q, 0.02, fz + 0.86)], 0.018, 8, 0.10)
    s.caixa("tijolo", (cx + 0.88, 0, fz + 0.34), (1.26, 0.26, 0.46), 0.01); s.caixa("terra#8a7a6a", (cx + 0.88, 0.25, fz + 0.34), (1.16, 0.02, 0.36), 0.004); V.arbusto(s, cx + 0.56, fz + 0.34, 0.20, 0.34, 0.25, flores=16); V.arbusto(s, cx + 1.18, fz + 0.34, 0.20, 0.34, 0.25, flores=16)


def patio(s, pronta=False):
    """Ambulâncias (uma anda) e a sala de observação: em obra, já com a faixa de inauguração, ou entregue de verdade (`pronta`)."""
    s.info["porta"] = "N"; s.ceu = 2.1; muro, W, D = "parede#e9e4d8", 9.6, 7.0
    v = [(-W / 2, 0, D / 2), (W / 2, 0, D / 2), (W / 2, 0, -D / 2), (-W / 2, 0, -D / 2)]; s.peca("asfalto#7b7e84", v, [[0, 1, 2, 3]], [[0, 1.0, 0]] * 4, uv=[((x + 4.8) / 2.6, (z + 3.5) / 2.6) for x, _, z in v], mapa=True); s.caixa("concreto#8d8a84", (0, -0.2, 0), (W, 0.195, D), 0.005, sem="tb", mapa=False)
    s.caixa("calcada#e9e4da", (0, 0, -2.86), (W - 0.56, 0.09, 1.0), 0.012, mapa=True)
    for lado, a, b in (("N", -4.66, -1.95), ("N", 1.95, 4.66), ("S", -4.66, 4.66), ("W", -3.5, 3.5), ("E", -3.5, 3.5)):
        with s.parede(lado):
            with s.em(no="fixo"):
                s.caixa(muro, ((a + b) / 2, 0, -0.14), (b - a, 0.50, 0.28), 0.01, mapa=True); s.caixa("liso#f2b134~.42", ((a + b) / 2, 0.50, -0.14), (b - a + 0.02, 0.07, 0.34), 0.014)
    for x in (-2.05, 2.05):                                                     # portal de entrada
        s.caixa("liso#f2b134~.42", (x, 0, -3.5), (0.18, 2.62, 0.18), 0.014)
    s.caixa("liso#2c2f36~.4", (0, 2.28, -3.5), (4.28, 0.46, 0.14), 0.014)
    with s.em(0, 2.51, -3.428):
        s.arte("entrada", 3.9, 0.36, Q.placa("Entrada de ambulâncias", "#c8323c", "devagar: a fila é logo ali"), ppm=230)
    # vagas
    for x in (-4.62, -2.70, -0.62):
        K.no_chao(s, "faixa_b", x, -0.55, 0.10, 3.5, '<div style="width:100%;height:100%;background:#efece2"></div>', ppm=40)
    K.no_chao(s, "vaga", -3.66, 2.18, 1.6, 0.42, f'<div class="f c pb" style="background:#6d7076;color:#f3efe2;font-size:46cqh">AMBULÂNCIA</div>', ppm=170)
    P.furgao(s, -3.66, -0.52, -PI / 2); K.no_chao(s, "vaga", -1.66, 2.18, 1.6, 0.42, None)
    # na segunda vaga: a ambulância parada desde março ou, quando o gestor enriquece, o carro dele. O volume comum aos dois tapa a luz do chão.
    with s.em(-1.66, 0, -0.72, -PI / 2 + 0.05):
        with s.em(no="fantasma"):
            s.caixa("liso#6d6f74", (0, 0.24, 0), (4.10, 0.62, 1.66), 0.02); s.caixa("liso#6d6f74", (-0.45, 0.86, 0), (2.60, 0.50, 1.50), 0.02)
            for xx, zz in ((-1.3, -0.72), (-1.3, 0.72), (1.3, -0.72), (1.3, 0.72)):
                s.caixa("liso#2a2b2e", (xx, 0.003, zz), (0.40, 0.24, 0.20), 0.004)
    with s.em(no="x_semcarrao"):
        P.furgao(s, -1.66, -0.72, -PI / 2 + 0.05, cor="#ddd8c9", faixa="#a8443a", sub="AGUARDA PEÇA DESDE MARÇO", chave="amb2", rodas=False)
    with s.em(no="x_carrao"):
        P.sedan(s, -1.66, -0.66, -PI / 2 + 0.03)
    s.modelo("ferramentas", -0.42, 0, 0.35, 0.5, 1.0) ; P.cone(s, -2.45, 1.95); P.cone(s, -0.85, 1.62, 0.46); s.modelo("tambor", -0.35, 0, -1.95, 0, 0.9)
    # a obra
    cx, cz = 3.05, -1.62; s.caixa("concreto#cfcac0", (cx, 0, cz), (3.25, 0.13, 3.0), 0.01, mapa=True)
    if pronta:
        observacao(s, cx, cz); s.caixa("tijolo", (3.55, 0, 1.52), (1.5, 0.28, 0.62), 0.01); s.caixa("terra#8a7a6a", (3.55, 0.27, 1.52), (1.40, 0.02, 0.52), 0.004); V.arbusto(s, 3.15, 1.52, 0.26, 0.46, 0.27, flores=24); V.arbusto(s, 3.95, 1.52, 0.26, 0.46, 0.27, flores=24)
    else:
        def parede_t(x0, x1, z, hs, giro=0):                                        # alvenaria subindo em degraus
            n = len(hs)
            for i, h in enumerate(hs):
                xa = x0 + (x1 - x0) * i / n; xb = x0 + (x1 - x0) * (i + 1) / n
                with s.em(cx, 0.13, cz, giro):
                    s.caixa("tijolo", ((xa + xb) / 2, 0, z), (abs(xb - xa), h, 0.15), 0.004, mapa=True, sem="b")
        parede_t(-1.40, 1.40, -1.30, (1.75, 1.75, 1.35, 1.35, 1.75, 1.95)); parede_t(-1.25, 1.10, 1.42, (1.95, 1.35, 0.95, 0.62), -PI / 2)
        for x, z in ((-1.42, -1.30), (1.42, -1.30), (-1.42, 1.22), (1.42, 1.22)):
            with s.em(0, 0.13, 0):
                P.pilar(s, cx + x, cz + z, 2.15, 0.26, 0.36)
        P.andaime(s, 2.35, -2.12, 0.0, 1.55, 0.72, 2.25, (1.10,)); K.caixa_papelao(s, 2.05, 1.27, -2.12, 0.3, 0.2, 0.25, 0.2, "TINTA"); P.capacete(s, 2.62, 1.27, -2.05, 0.6)
        with s.em(cx, 2.02, cz + 1.37):
            P.faixa_pano(s, "inaug", 2.72, 0.52, Q.faixa("INAUGURAÇÃO", Q.VERMELHO, "#ffffff", "Sala de Observação · falta só a sala"), 0.04)
        s.tubo("liso#c8323c~.35", [(cx - 1.35, 0.98, cz + 1.40), (cx - 0.6, 0.90, cz + 1.41), (cx + 0.1, 0.87, cz + 1.41), (cx + 0.7, 0.90, cz + 1.41), (cx + 1.35, 0.98, cz + 1.40)], 0.022, 6)
        for q in (-1, 1):
            s.almofada("liso#c8323c~.35", (cx + 0.02 + q * 0.13, 0.80, cz + 1.44), (0.22, 0.15, 0.06), (0.5, 0.6), 14, 6)
        P.betoneira(s, 0.95, -2.05, 0.5); P.monte(s, 3.95, 1.32, 0.62, 0.42, "asfalto#e6cb96"); s.modelo("carrinho_mao", 2.62, 0, 1.74, 2.4, 0.95); P.saco(s, 1.62, 0, 0.98, 0.4); P.saco(s, 1.66, 0.145, 0.99, 0.62); P.saco(s, 1.58, 0.29, 0.96, 0.25); P.tijolos(s, 0.98, -0.62, PI / 2, 0.85, 0.50, 0.50, 3)
    # placa da obra, na frente
    with s.em(0.42, 0, 1.22, 0.28):
        for q in (-1, 1):
            s.caixa("tabua#c9a272", (q * 0.62, 0, -0.03), (0.07, 1.72, 0.05), 0.005)
        s.caixa("liso#f3f0e8~.5", (0, 0.78, 0.0), (1.52, 0.98, 0.03), 0.006)
        with s.em(0, 1.27, 0.0165):
            s.arte("placaobra", 1.48, 0.94, Q.placa_obra("SALA DE OBSERVAÇÃO", [("Obra", "100%"), ("Leitos", "8"), ("Aditivos", "chega!"), ("Goteiras", "0")], Q.VERDE, "OBRA ENTREGUE") if pronta else Q.placa_obra("SALA DE OBSERVAÇÃO", [("Início", "2019"), ("Entrega", "em breve"), ("Aditivos", "10"), ("Leitos", "0")], Q.AZUL), ppm=300)
    # canteiros, banco, lixeira
    for x, z, e in ((-4.15, 2.98, 0.9), (4.25, 2.85, 0.9)):
        s.caixa("tijolo", (x, 0, z), (0.72, 0.30, 0.66), 0.01); s.caixa("terra#8a7a6a", (x, 0.29, z), (0.62, 0.02, 0.56), 0.004); V.arbusto(s, x, z, 0.36, 0.62, 0.28, flores=26)
    K.banco_madeira(s, 1.5, 2.95, 2.88, PI); s.modelo("lata_lixo", 1.85, 0, 2.92, 0.3, 0.9)
    s.info["pontos"] = {"obra": [3.05, 1.5, -0.9], "placa": [0.42, 1.45, 1.22]}; s.info["pessoas"] = [[-0.55, 2.35]]; s.info["figurantes"] = [[-4.05, 2.16, 0.9], [2.25, 0.42, -0.6]]; s.info["aberta"] = 1; s.info["sonda"] = [0.2, 1.7, 1.6]
    if pronta:                                                                  # outra versão da mesma sala: os lugares são os da ficha do pátio
        s.info["pontos"] = s.info["pessoas"] = s.info["figurantes"] = None


SALAS = {"recepcao": recepcao, "farmacia": farmacia, "enfermagem": enfermagem, "administracao": administracao, "cofre": cofre, "patio": patio, "patio-pronto": lambda s: patio(s, True)}
