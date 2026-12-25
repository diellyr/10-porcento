"""Nível 5 — Agência Federal de Programas de Saúde."""
from __future__ import annotations

import math

import artes as Q
import kit as K
import pecas as P

PI = math.pi


def diretoria(s):
    """Gabinete da Agência: mesa grande, o país na parede e a torre de portarias esperando assinatura."""
    vd, md = "liso#1b6b4a~.42", "carvalho"
    K.casca(s, "marmore#e9eae4", "parede#eef1ea", vd, "S", janelas=[("W", -1.95, 1.45, 1.75, 0.72), ("W", 1.15, 1.45, 1.75, 0.72)], rodape="liso#f3f3ee~.45", vista="federal")
    K.tapete(s, 0.55, 0.25, 4.7, 3.2, liso="tecido#1f6a4b", borda="tecido#d9c58a"); K.ripado(s, 0.55, 3.7, 2.36, md, friso=K.OURO); K.placa_sala(s, "Agência Federal de Programas de Saúde", "#1b6b4a", 3.5, 0.34, "tudo passa por aqui — e às vezes para", 2.66, 0.55, 0.012)
    with s.parede("N", 0.55, 0.58, 0.05):
        s.caixa("liso#0f3d2b~.4", (0, 0, 0.012), (1.92, 1.76, 0.03), 0.012); s.caixa(K.OURO, (0, -0.02, 0.006), (1.98, 1.80, 0.02), 0.012)
        with s.em(0, 0.88, 0.0285):
            s.arte("pais", 1.86, 1.70, f'<div class="f c" style="background:#0f3d2b;padding:3cqh">{Q.mapa_brasil("regioes", 4, pinos=[("DF", 4.4, "#ffd34a"), ("PA", 3, "#ff6a5a"), ("MA", 3, "#ff6a5a"), ("AM", 3, "#ff6a5a"), ("SP", 2.6, "#ffffff"), ("RS", 2.6, "#ffffff"), ("BA", 2.6, "#ffffff"), ("MT", 2.6, "#ffffff")], borda="#0f3d2b", esp=3)}</div>', ppm=330, asp=0.5)
    with s.parede("N", -2.95, 1.88):
        K.quadro(s, "criterios", 1.95, 1.28, Q.tela("PROPOSTA DE CRITÉRIOS", Q.rosca(70, "70%", "#1b6b4a", "#e8b84a") + Q.lista([("Parcela fixa", "70%", "#1b6b4a"), ("Desempenho", "30%", "#b07a10"), ("Calendário", "publicado", ""), ("Pequenos", "a definir", Q.VERMELHO)], 7.6), cor="#1b6b4a", claro=True, cols="1fr 1.35fr"), md, 0.045, 0.03)
    K.estante(s, 1.85, 2.2, 0.36, 5, md, x=3.62, z=-3.15, recheio="misto", cores=["#1b6b4a", "#e8b84a", "#d9dcd2", "#3a5f8a"])
    # a mesa e a torre
    K.mesa_executiva(s, 3.0, 1.22, x=0.55, z=-1.05, mat=md, couro="couro#17553b~.4"); K.cadeira_giratoria(s, "couro#23302a~.42", alto=True, x=0.55, z=-2.18, base=K.CROMO)
    with s.em(0.55, 0.7815, -1.05):
        K.placa_mesa(s, "DIRETORIA", "ASSINA HOJE, LÊ AMANHÃ", 0.05, 0, 0.44, w=0.50); K.pasta(s, -0.62, 0, 0.12, 0.12, "#1b6b4a", "MINUTA", 0.05); K.pasta(s, -0.62, 0.05, 0.12, -0.10, "#e8b84a", "CONVÊNIO", 0.04); K.papeis(s, 0.02, 0, -0.16, 3, 0.04, chave="doc3"); K.caneta_tinteiro(s, 0.02, 0, 0.12); K.carimbo(s, 0.36, 0, 0.12); K.telefone(s, -1.14, 0, -0.22, PI + 0.35); K.luminaria_banqueiro(s, -1.18, 0, 0.22, forca=6)
        for x, z, h in ((0.86, 0.22, 0.34), (1.18, -0.06, 0.52), (0.88, -0.26, 0.22)):
            K.torre_papeis(s, x, 0, z, h, 2, "doc5")
    for x, z, h, t in ((2.70, -1.42, 1.34, 0.022), (3.10, -1.10, 0.96, -0.03), (2.78, -0.92, 0.58, 0.012), (3.42, -1.52, 0.40, 0.0)):
        with s.em(x, 0, z, 0.15 * x, 0, t):
            K.torre_papeis(s, 0, 0, 0, h, 3, "doc5")
    with s.em(2.70, 1.345, -1.42, 0.35, 0, 0.022):
        s.caixa("liso#f7f4ea~.6", (0, 0, 0), (0.42, 0.17, 0.006), 0.002)
        with s.em(0, 0.085, 0.0035):
            s.arte("assinar", 0.41, 0.16, Q.placa("Para assinar", "#c8323c", "desde ontem"), ppm=330)
    for x, r in ((-0.20, 0.22), (1.30, -0.22)):
        K.cadeira_fixa(s, "tecido#1f6a4b", x, 0.42, PI + r, K.CROMO, True)
    # sala de estar
    s.modelo("sofa_luxo", -3.92, 0, -0.10, PI / 2, 0.92); K.mesinha_centro(s, -2.62, -0.10, 0.62, 1.15, 0.38, md, "marmore")
    with s.em(-2.62, 0.40, -0.10):
        K.papeis(s, 0.02, 0, -0.22, 4, 0.2, chave="doc4"); K.xicara(s, 0.10, 0, 0.18); K.xicara(s, -0.12, 0, 0.32); s.modelo("suculenta", 0.0, 0, 0.0, 0, 0.8)
    for x, b, r in ((-1.62, "brasil", 0.35), (2.52, "saude", -0.15)):
        K.bandeira(s, x, -2.95, b, r)
    K.vaso(s, "pachira", -4.14, -2.80, 0.95); K.vaso(s, "filodendro", 4.10, 2.85, 1.0); K.vaso(s, "calathea", -4.10, 2.90, 1.0); K.lixeira(s, 2.35, -0.35, "liso#23302a~.5")
    with s.em(no="x_luxo"):                                                      # pedestal do troféu "Gestor do Ano"
        K.pedestal(s, -4.1, 1.75, 0.86, 0.46, "marmore#f4efe4", K.OURO)
    s.info["luxo"] = [[-4.1, 0.86, 1.75, 0.9], [0.55, 0, 2.65, -0.35], [3.9, 0, -0.25, 0.3], [-0.65, 0, 2.75, -0.4], [1.75, 0, 2.75, 0.3], [-2.45, 0, -2.5, 0.35], [-2.0, 0, 0.95, 1.2]]
    s.info["pontos"] = {"pasta": [-0.05, 1.18, -0.95], "quadro": [-2.95, 2.05, -3.2], "mesa": [1.15, 1.25, -0.95]}
    s.info["pessoas"] = [[-0.55, 1.45], [1.75, 1.35], [-2.35, 2.10], [3.30, 0.85]]; s.info["figurantes"] = [[-1.35, -1.55, 0.6]]; s.info["gestor"] = [3.05, 2.30, 0.10]


def sala_programas(s):
    """Sala de controle dos programas: telões, relógios do país e seis unidades móveis em miniatura (quatro prontas)."""
    az, md = "liso#2a4f9e~.42", "liso#e6e9ee~.42"
    K.casca(s, "carpete#46547a", "parede#a9b8d6", az, "S", barra=(0.98, "liso#32426a~.5"), rodape="liso#1d2740~.5", roda=az)
    met = [("Municípios aderidos", "412 / 400", "#6fe0a0"), ("Exame preventivo", "51% / 60%", "#ff8a7a"), ("Pré-natal 7+", "66% / 70%", "#ffc05a"), ("Mort. materna", "−3% / −10%", "#ff8a7a")]
    with s.parede("N", -0.55, 1.80):
        K.videowall(s, "telao", 4.7, 1.72, Q.tela("PROGRAMA SAÚDE DA MULHER · 1 ANO", Q.pan("Mortalidade materna (por 100 mil)", Q.barras([92, 78, 61, 44, 39], ["N", "NE", "CO", "SE", "S"], destaque=(0, 1), corD="#ff6a5a")) + f'<div class="f c" style="min-width:0;min-height:0;overflow:hidden">{Q.mapa_brasil("calor", 6)}</div>' + Q.pan("Resultado / meta", Q.lista(met, 5.6)), cor="#2a4f9e", sub="resultado / meta", cols="1fr .82fr 1.18fr"), 4, 2, ppm=190)
    with s.parede("N", 3.22, 1.86):
        K.tv(s, "exec", 1.95, 1.20, Q.tela("UNIDADES MÓVEIS", Q.rosca(67, "67%", "#4aa3ff") + Q.rosca(62, "62%", "#ffc05a") + '<div class="c b" style="font-size:7cqh;text-align:center">física</div><div class="c b" style="font-size:7cqh;text-align:center">financeira</div>', cor="#2a4f9e", cols="1fr 1fr", rows="1fr auto"))
    with s.parede("W", 1.95, 1.90):
        K.tv(s, "atraso", 1.70, 1.10, Q.tela("POR QUE ATRASA?", Q.barras([56, 31, 11, 2], ["Papelada", "Fila aqui", "Caixa", "Outros"], unid="%", destaque=1, corD="#ffc05a"), cor="#2a4f9e"))
    for i, (h, c) in enumerate((((8, 0), "RIO BRANCO"), ((9, 0), "MANAUS"), ((10, 0), "BRASÍLIA"), ((11, 0), "NORONHA"))):
        with s.parede("W", 0.62 - i * 0.62, 2.22):
            K.relogio(s, 0.185, h, K.GRAFITE)
        K.cartaz(s, "W", 0.62 - i * 0.62, 1.88, 0.44, 0.10, f"fuso{i}", Q.placa(c, "#1d2740"))
    K.cartaz(s, "W", -2.40, 1.92, 0.96, 1.28, "escuro", Q.cartaz("Sala sem janela", "eye", "#2a4f9e", "para ninguém ver a meta passar"))
    # console com três postos
    K.mesa_escritorio(s, 4.5, 0.86, x=-0.35, z=-0.95, tampo="liso#eceff3~.38", pe="liso#1d2740~.45", saia="liso#32426a~.5", gav=0, ry=PI)
    with s.em(-0.35, 0.74, -0.95, PI):
        for i, (px, t) in enumerate(((-1.55, Q.sistema("Convênios", "#2a4f9e")), (-0.92, Q.tela("SIMULAÇÃO DE COMPRA", Q.barras([100, 104, 107, 103, 109, 82], ["R1", "R2", "R3", "R4", "R5", "BR"], destaque=5, corD="#6fe0a0"), cor="#2a4f9e")), (0.02, Q.tela("REPASSES", Q.linha([[30, 34, 33, 45, 52, 61], [28, 30, 36, 38, 44, 47]]), cor="#2a4f9e")), (0.92, Q.tela("EXTRATO", Q.lista([("Aplicado", "71%", "#6fe0a0"), ("Sem comprovante", "14%", "#ff8a7a"), ("Parado", "15%", "#ffc05a")], 8.6), cor="#2a4f9e")), (1.55, Q.mapa_brasil("azul", 3).join(['<div class="f c" style="background:#0d1a33;padding:4cqh">', "</div>"])))):
            K.monitor(s, f"con{i}", 0.58, t, px, 0, 0.14, PI + 0.10 * px)
        for px in (-1.25, 0.02, 1.25):
            K.teclado(s, px, 0, -0.20, PI)
        K.xicara(s, 0.55, 0, -0.18); K.papeis(s, -0.60, 0, -0.16, 4, 0.12, chave="doc2"); K.telefone(s, 1.98, 0, -0.10, PI)
    for x in (-1.60, -0.35, 0.92):
        K.cadeira_giratoria(s, "tecido#2a4f9e", x=x, z=0.02, ry=PI + 0.12 * (x + 0.35))
    # as seis unidades móveis
    with s.em(-3.98, 0, 0.45):
        s.caixa("liso#32426a~.5", (0, 0, 0), (0.60, 0.72, 2.55), 0.02); s.caixa(md, (0, 0.72, 0), (0.78, 0.05, 2.75), 0.012)
        for i in range(6):
            P.mini_van(s, 0.02, 0.77, -1.10 + i * 0.44, 0.15, pronta=i < 4, cor="#f4f5f7" if i < 4 else "#9aa0a8")
        with s.em(0.302, 0.40, 0, PI / 2):
            s.arte("frota", 2.1, 0.34, Q.placa("6 previstas · 4 entregues", "#c0397a", "as outras duas estão no fornecedor (dizem)"), ppm=230)
    # quadro de tarefas sobre rodas
    with s.em(-3.35, 0, 2.72, 0.42):
        for q in (-1, 1):
            s.caixa(K.CROMO, (q * 0.80, 0.05, 0), (0.04, 1.75, 0.04), 0.006); s.caixa(K.CROMO, (q * 0.80, 0.06, 0), (0.05, 0.04, 0.56), 0.006)
            for k in (-1, 1):
                P.rodizio(s, q * 0.80, k * 0.25, 0.035)
        s.caixa("liso#f6f8fa~.18", (0, 0.78, 0), (1.56, 1.02, 0.03), 0.006)
        with s.em(0, 1.29, 0.0165):
            s.arte("tarefas", 1.50, 0.96, Q.lousa("META: SEM ATALHO", ["Linha de base  ✓", "Prazo de avaliação  ✓", "Nome do senador no programa"], cor="#2a4f9e", riscadas=(2,)), ppm=260)
    K.rack(s, 4.28, -1.35, -0.12, 1.75); K.vaso(s, "pachira", 4.12, 2.85, 0.92); K.vaso(s, "filodendro", 2.05, -3.0, 0.8); K.lixeira(s, 2.35, -0.75, "liso#1d2740~.5")
    s.info["pontos"] = {"painel": [-0.55, 2.15, -3.2], "planilha": [0.55, 1.42, -0.9]}
    s.info["pessoas"] = [[-1.95, 1.75], [0.20, 1.85], [2.55, 0.35], [2.05, 2.35]]; s.info["figurantes"] = [[-0.35, 0.0, PI, 0.49]]; s.info["gestor"] = [-0.85, 2.65, 0.0]


def comissao_congresso(s):
    """Comissão do Congresso: bancadas em U, microfones demais e um canto só para a foto."""
    md, ng = "carvalho", "nogueira"
    K.casca(s, "carpete#33704f", "parede#f1ebdc", ng, "S", janelas=[("W", 2.30, 1.2, 1.45, 1.20)], barra=(1.12, md), rodape=ng, roda=ng, vista="federal", avanco=0.05)
    with s.parede("W", 2.30):
        K.par_cortinas(s, 1.2, 2.72, "tecido#8a6a2a", base=1.05, larg=0.34)
    P.estrado(s, 0.30, -2.42, 4.4, 1.75, 0.20, ng, "carpete#3f835e")
    with s.em(0, 0.20, 0):
        P.bancada(s, 0.30, -2.08, 0.0, 3.7, 3, ng, 0.60, 0.80, nomes=[("RELATORIA", "Sen. Ramiro"), ("PRESIDÊNCIA", "sempre ao vivo"), ("SECRETARIA", "faz a ata")])
        for x in (-0.95, 0.30, 1.55):
            K.cadeira_giratoria(s, "couro#6b4a26~.42", alto=x == 0.30, x=x, z=-2.80)
    K.ripado(s, 0.30, 2.9, 2.55, ng, friso=K.OURO)
    with s.parede("N", 0.30, 2.05, 0.055):
        with s.em(0, 0.12):
            s.arte("letreiro", 2.35, 0.40, Q.placa("Congresso Nacional", "#1f5a3c", "comissão de saúde"), brilho=0.05, ppm=280)
        for q in (-1, 1):
            s.torno(K.OURO, (q * 1.28, 0.12, 0), [(0, 0), (0.09, 0), (0.09, 0.02), (0.05, 0.035), (0, 0.035)], 6, eixo="z")
    with s.parede("N", -3.05, 1.98):
        K.tv(s, "ordem", 2.10, 1.20, Q.tela("ORDEM DO DIA", Q.lista([("Emendas da saúde", "em discussão", "#ffc05a"), ("Foto oficial", "10h", "#6fe0a0"), ("Fala do relator", "sem limite", "#ff8a7a"), ("Votação", "se der tempo", "")], 7.4), cor="#1f5a3c", sub="ao vivo"))
    with s.parede("N", 3.25, 1.92):
        K.mural(s, 2.05, 1.26, [("cg1", 0.60, 0.44, -0.62, 0.30, Q.bilhete("Me liga antes<br>da pauta. — C.", "#fff3a0")), ("cg2", 0.54, 0.74, 0.02, 0.10, Q.doc("PAUTA", carimbo="ALTERADA", semente=41)), ("cg3", 0.54, 0.74, 0.64, 0.12, Q.doc("CONVOCAÇÃO", carimbo="AGORA", semente=42, cor="#1f5a3c")), ("cg4", 0.60, 0.42, -0.62, -0.24, Q.bilhete("Ordem da foto:<br>eu no meio", "#cfe8ff", "#1d4fb0"))], n=6)
    P.bancada(s, -2.90, 0.05, PI / 2 - 0.12, 2.75, 3, md, 0.58, 0.78, nomes=[("DEP. CORNÉLIO", "pela ordem!"), ("DEP. ZILDA", "oposição"), ("DEP. ARI", "dormindo")]); P.bancada(s, 3.05, 0.05, -PI / 2 + 0.12, 2.75, 3, md, 0.58, 0.78, nomes=[("SEN. RAMIRO", "base aliada"), ("SEN. OLGA", "independente"), ("SEN. PIO", "em trânsito")])
    for z in (-0.87, 0.05, 0.97):
        K.cadeira_giratoria(s, "couro#6b4a26~.42", x=-3.62 - 0.11 * z, z=z + 0.02, ry=PI / 2 - 0.12); K.cadeira_giratoria(s, "couro#6b4a26~.42", x=3.77 + 0.11 * z, z=z + 0.02, ry=-PI / 2 + 0.12)
    # a tribuna e a imprensa
    P.tribuna(s, 0.30, -0.35, 0.0, "tribuna", Q.cartaz("Fala<br>breve", "mic", "#1f5a3c", "(40 min)"), ng, 0.86, 1.10, 2); P.imprensa(s, 0.30, 1.06, -0.18, 0.0, 9, 0.74)
    for x, z, h, c in ((-0.62, 0.32, 1.16, 1), (-0.30, 0.55, 1.02, 4), (0.92, 0.42, 1.12, 2), (1.22, 0.18, 1.22, 7)):       # pedestais no chão
        s.cil(K.GRAFITE, (x, 0, z), 0.13, 0.02, seg=18); s.cil(K.CROMO, (x, 0.02, z), 0.011, h - 0.02, seg=8)
        with s.em(x, h, z, math.atan2(0.30 - x, -0.35 - z) + PI, -0.25):
            P.imprensa(s, 0, -0.16, 0.0, 0.0, 1, 0.1, c, c)
    # a mesa dos ofícios
    K.mesa_escritorio(s, 1.15, 0.62, x=1.92, z=-0.42, tampo=md, pe=K.GRAFITE, saia=None, gav=0, ry=0.0)
    with s.em(1.92, 0.74, -0.42):
        K.torre_papeis(s, -0.36, 0, 0.02, 0.30, 2, "doc1"); K.torre_papeis(s, 0.38, 0, -0.04, 0.46, 2, "doc1"); K.pasta(s, 0.0, 0, 0.08, 0.1, "#1f5a3c", "12 CIDADES", 0.05)
    # o canto da foto
    with s.parede("W", -2.10, 0, 0.0):
        s.caixa("liso#1f5a3c~.5", (0, 0.10, 0.03), (2.5, 2.35, 0.05), 0.012)
        with s.em(0, 1.30, 0.0565):
            s.arte("painelfoto", 2.42, 2.20, '<div class="f" style="background:#1f5a3c;display:grid;grid-template-columns:repeat(4,1fr);align-items:center;justify-items:center;color:#fff;padding:2cqh">' + "".join(f'<div class="pb" style="font-size:7.2cqh;line-height:.98;text-align:center;opacity:{1 if (i + i // 4) % 2 else .55}">{"SAÚDE É<br>PRIORIDADE" if (i + i // 4) % 2 else "NA FOTO<br>TAMBÉM"}</div>' for i in range(20)) + "</div>", ppm=230)
    for i, (w, h) in enumerate(((0.62, 0.42), (0.62, 0.21))):
        with s.em(-4.18 + i * 0.62, 0, 2.18):
            s.caixa("liso#2b2f36~.6", (0, 0, 0), (w, h, 2.1), 0.006); s.caixa("carpete#c8323c", (0, h, 0), (w, 0.012, 2.1), 0.004)
            for k, t in enumerate(("2", "1", "3")):
                with s.em(w / 2 + 0.0015, h / 2, -0.66 + k * 0.66, PI / 2):
                    s.arte(f"pos{i}{t}", 0.17, 0.15, Q.texto_simples(t if i else "★", "#2b2f36", "#e8b84a"), ppm=300)
    with s.em(-1.55, 0, 2.35, -PI / 2):
        for k in range(3):
            a = k * 2 * PI / 3 + 0.5; s.tubo(K.PRETO, [(0, 1.02, 0), (0.34 * math.cos(a), 0, 0.34 * math.sin(a))], 0.013, 6)
        s.cil(K.PRETO, (0, 1.0, 0), 0.03, 0.12, seg=10); s.caixa(K.PRETO, (0, 1.12, 0), (0.17, 0.13, 0.09), 0.014); s.cil(K.PRETO, (0, 1.185, 0.04), 0.045, 0.12, 0.05, 18, "z"); s.cil("liso#5b7fa8~.05", (0, 1.185, 0.161), 0.040, 0.003, seg=18, eixo="z"); s.caixa(K.PRETO, (0, 1.25, 0), (0.07, 0.05, 0.06), 0.008); s.caixa("liso#fff4dc!.7", (0, 1.31, 0.02), (0.13, 0.07, 0.04), 0.008)
    K.bandeira(s, -1.55, -2.92, "brasil", 0.4); K.bandeira(s, 2.12, -2.92, "saude", -0.1); K.vaso(s, "ficus", 4.15, 2.85, 1.0); K.lixeira(s, 2.55, 1.75, "liso#3a2a1a~.5")
    s.info["pontos"] = {"oficios": [1.92, 1.40, -0.38], "quadro-avisos": [3.25, 2.0, -3.2]}
    s.info["pessoas"] = [[1.55, 1.55], [-0.95, 1.55], [0.35, 2.45]]; s.info["figurantes"] = [[-3.52, -0.85, PI / 2 - 0.12, 0.49], [-3.62, 0.07, PI / 2 - 0.12, 0.49], [3.77, 0.07, -PI / 2 + 0.12, 0.49]]; s.info["gestor"] = [-1.75, 0.35, 0.3]


def controladoria(s):
    """Sala de auditoria: mesa redonda, caixas etiquetadas e uma nota fiscal lida como romance policial."""
    md, cz = "nogueira", "liso#46545f~.5"
    K.casca(s, "tabua#a8815c", "parede#d8dad0", md, "N", janelas=[("W", 2.35, 1.35, 1.45, 1.0)], barra=(1.02, cz), rodape=md, roda=md, vista="cidade", cor_porta=md)
    with s.parede("W", 2.35, 1.725):
        K.persiana(s, 1.35, 1.45, "liso#d8d2c2~.55", 0.12, 0.075)
    K.tapete(s, 0.55, 0.15, 3.7, 3.0, liso="tecido#5b2f2f", borda="tecido#b89a5a")
    # o quadro da investigação
    nota = lambda n, v, c="": Q.doc("NOTA FISCAL", carimbo=c or None, semente=n, tabela=True) if c else Q.doc("NOTA FISCAL", semente=n, tabela=True)
    with s.parede("W", -0.05, 1.86):
        K.investigacao(s, 2.75, 1.50, [("iv0", 0.40, 0.46, -1.05, 0.40, 0.05, Q.retrato("ramiro", "serio", "#8a7a5a", legenda="Quem indicou?")), ("iv1", 0.40, 0.46, -0.98, -0.33, -0.06, Q.bilhete("Quem recebeu<br>o caminhão?", "#ffd0d6", "#b3261e")), ("iv2", 0.42, 0.56, -0.34, 0.28, -0.03, nota(51, 1, "SEM DATA")), ("iv3", 0.42, 0.56, 0.24, -0.20, 0.05, nota(52, 1, "FRIA?")), ("iv4", 0.50, 0.36, 0.34, 0.44, 0.02, Q.bilhete("2 notas de ANTES<br>do convênio!", "#fff3a0")), ("iv5", 0.42, 0.50, 0.98, 0.30, -0.04, Q.mapa_regiao(41, ["", "", "", "", ""], ["#e8d9b0", "#dcc99a", "#e8d9b0", "#cdb98a", "#e3d3a8"], "papel", 360, 430, pinos=[(5, Q.VERMELHO)] + [(3, "#5b4a30")] * 4, tam=4)), ("iv6", 0.46, 0.34, 1.02, -0.36, 0.03, Q.bilhete("38% sem nota", "#ffffff", "#b3261e")), ("iv7", 0.40, 0.30, -0.36, -0.42, 0.04, Q.bilhete("Vila Aurora?", "#cfe8ff", "#1d4fb0"))], [(0, 2), (2, 4), (4, 5), (2, 3), (3, 6), (1, 7), (7, 3), (0, 1), (5, 6)], md)
    # caixas etiquetadas
    def caixas(s, a, b, y, z, i):
        x, k = a + 0.02, 0
        while x < b - 0.30:
            K.caixa_arquivo(s, x + 0.16, y, z, 0.0, ["#c9a878", "#b58f5c", "#c9a878", "#8f9aa3"][(i + k) % 4], f"NF {2012 + (i * 3 + k) % 13}", 0.30, 0.27, 0.34); x += 0.335; k += 1
    K.estante(s, 2.65, 2.25, 0.42, 5, md, x=-3.32, z=-3.12, recheio=caixas, cornija=False)
    with s.parede("N", 3.32, 1.92):
        K.quadro(s, "termo", 2.20, 1.32, Q.tela("CONVÊNIO ANTIGO", Q.rosca(71, "71%", "#3f8f5a", "#d8404a") + Q.lista([("Comprovado", "71%", Q.VERDE), ("Sem comprovante", "14%", Q.VERMELHO), ("Parado na conta", "15%", "#b07a10"), ("Situação", "não aprovada", Q.VERMELHO)], 7.6), cor="#46545f", claro=True, cols="1fr 1.5fr"), md, 0.045, 0.03)
    # mesa redonda
    mx, mz = 0.55, 0.05; K.mesa_redonda(s, mx, mz, 1.02, 0.75, md)
    for a, c in ((2.35, 0), (0.85, 0), (-0.55, 0), (-2.2, 0)):
        K.cadeira_fixa(s, "couro#4a2a1c~.45", mx + 1.40 * math.cos(a), mz - 1.40 * math.sin(a), math.atan2(-math.cos(a), math.sin(a)), K.LATAO, True)
    with s.em(mx, 0.75, mz):
        K.luminaria_banqueiro(s, -0.05, 0, -0.42, forca=8); K.pasta(s, 0.02, 0, 0.12, 0.08, "#8a3a30", "DOSSIÊ 33", 0.06); K.papeis(s, -0.42, 0, 0.18, 3, 0.12, chave="doc4"); K.lupa(s, -0.40, 0.012, 0.24, 0.6, 0.07); K.papeis(s, 0.50, 0, 0.02, 5, 0.25, chave="doc4"); K.xicara(s, 0.42, 0, 0.42); K.xicara(s, -0.72, 0, -0.10); s.modelo("porta_lapis", 0.36, 0, -0.44, 0, 1.0); K.caixa_arquivo(s, 0.66, 0, -0.32, -0.5, "#c9a878", "NF 2024", 0.30, 0.27, 0.34)
    K.estante(s, 2.35, 0.82, 0.38, 2, md, x=4.42, z=0.75, ry=-PI / 2, recheio=caixas, cornija=False)
    for i in range(4):
        K.caixa_arquivo(s, 4.40, 0.825, -0.12 + i * 0.50, PI / 2 + 0.08 * (i - 1.5), ["#c9a878", "#8f9aa3", "#c9a878", "#b58f5c"][i], f"NF {2021 + i}", 0.30, 0.27, 0.34)
    # pilhas no chão
    for x, z, r, w, h, d, t, ab in ((2.75, -1.55, 0.1, 0.52, 0.38, 0.40, "COM NOTA", False), (2.78, -1.52, -0.06, 0.48, 0.34, 0.38, "COM NOTA", False), (3.42, -1.62, -0.15, 0.52, 0.38, 0.40, "SEM NOTA", True), (4.10, -1.55, 0.08, 0.50, 0.38, 0.40, "38%", False), (4.12, -1.55, -0.1, 0.48, 0.34, 0.38, "CONFERIR", False)):
        y = 0.38 if (x, z) in ((2.78, -1.52), (4.12, -1.55)) else 0.0; K.caixa_papelao(s, x, y, z, w, h, d, r, t, ab)
    # o canto do romance policial
    s.modelo("poltrona_classica", -3.55, 0, 2.35, PI / 2 + 0.55, 1.0); s.modelo("mesa_lateral", -2.62, 0, 2.95, 0.2, 0.95)
    K.cabideiro(s, -4.25, 1.05, md, "tecido#c2a06c"); s.torno("tecido#7a6248", (-4.25, 1.735, 1.05), [(0, 0), (0.17, 0.0), (0.175, 0.008), (0.10, 0.02), (0.095, 0.11), (0.05, 0.125), (0, 0.115)], 24); s.torno("liso#2a1f18~.6", (-4.25, 1.757, 1.05), [(0.101, 0), (0.1015, 0.022), (0.098, 0.022)], 24)
    K.cartaz(s, "W", -2.35, 1.72, 0.66, 0.92, "filme", '<div class="f c col" style="background:linear-gradient(#141821,#33404a);color:#f3e7c4;padding:6cqh;text-align:center"><div class="pb" style="font-size:13cqh;line-height:.95;color:#e8b84a">O SUMIÇO<br>DA NOTA</div>' + Q.icone("search", "#f3e7c4", 2.0, "font-size:30cqh;margin:5cqh 0") + '<div class="b" style="font-size:6.4cqh">um caso da Controladoria</div></div>', md)
    s.modelo("mala", 3.65, 0, 2.85, 0.25, 0.9); K.vaso(s, "samambaia", 4.12, -3.02, 0.9); K.lixeira(s, 2.15, 1.55, "liso#2a1f18~.5")
    s.info["pontos"] = {"dossie": [0.57, 1.15, 0.17], "quadro-processos": [3.32, 2.05, -3.2]}
    s.info["pessoas"] = [[2.55, 0.65], [-1.55, 1.85]]; c = [(mx + 1.40 * math.cos(a), mz - 1.40 * math.sin(a), math.atan2(-math.cos(a), math.sin(a)), 0.45) for a in (2.35, 0.85)]; s.info["figurantes"] = [[round(v, 3) for v in p] for p in c]; s.info["gestor"] = [1.35, 2.45, 0.0]


def almoxarifado_nacional(s):
    """Depósito nacional: estantes até o teto, câmara fria zumbindo e cinco propostas para o mesmo produto."""
    az = "liso#1f7a8c~.42"
    K.casca(s, "concreto#c3c6c4", "parede#e2e9e8", az, "N", barra=(1.15, "liso#2f6472~.5"), rodape="liso#23333a~.5", roda=az, vista="avenida")
    cores = (("papelao", "INSUMOS", None), ("papelao", "VACINA B", "#2a5be0"), ("liso#e9eef2~.5", "VACINA A", "#17a493"), ("papelao", "KIT TESTE", "#e2701c"), ("papelao", "SERINGAS", None), ("liso#e9eef2~.5", "LUVAS", "#6a4fa8"))
    def cargas(s, i, j):
        m, r, f = cores[(i * 2 + j * 3) % 6]; P.carga(s, 0, 0, 0.0, 4, 2, 2, (0.37, 0.30, 0.38), m, r, f, falta=(0, 3, 0, 2, 5, 0, 1, 0, 4)[(i * 3 + j) % 9]) if not (i == 1 and j == 0) else P.palete(s, 0, 0, 0.0, 1.5, 0.8)
    P.porta_paletes(s, -4.08, -0.05, PI / 2, 3, 1.80, 0.95, (0.0, 0.98, 1.92), 2.72, cargas)
    with s.parede("N", -2.72, 1.92):
        K.tv(s, "estoque", 1.60, 1.10, Q.tela("COBERTURA DE ESTOQUE", Q.barras([18, 31, 20, 90], ["Vacina A", "Vacina B", "Diagn.", "Compra"], destaque=3, corD="#ff6a5a") + '<div class="b" style="font-size:6.4cqh;color:#ffb3a8">a compra leva 90 dias</div>', cor="#1f7a8c", sub="dias", rows="1fr auto"))
    s.modelo("quadro_luz", -2.05, 1.25, -3.30, 0, 0.8); K.bebedouro(s, -2.35, -3.15, 0)
    # câmara fria
    P.geladeira(s, 3.28, -2.92, 0.0, 2.55, 2.45, 0.86, "CÂMARA FRIA", "+4,6 °C", 0.92, "#1f7a8c", 3); K.cartaz(s, "N", 3.28, 2.66, 1.9, 0.22, "friotitulo", Q.placa("Fechou? Confira.", "#c8323c"))
    # pintura do piso
    for pts in ([(-3.25, -2.75), (-3.25, 2.75)], [(-3.25, 2.75), (1.55, 2.75)]):
        K.guia(s, pts, "#f0b41e", 0.09)
    K.no_chao(s, "vence", -2.35, -1.85, 1.15, 0.52, Q.placa("Vence primeiro, sai primeiro", "#1f7a8c"), 0.0, 0.004)
    # mesa das cinco propostas
    K.mesa_escritorio(s, 2.75, 0.80, x=0.10, z=-0.35, tampo="escovado#c9ced3~.35", pe=K.GRAFITE, saia=None, gav=0); s.caixa("escovado#b9bec4~.4", (0.10, 0.20, -0.35), (2.55, 0.03, 0.66), 0.004)
    with s.em(0.10, 0.74, -0.35):
        for i, v in enumerate((100, 104, 107, 103, 109)):
            x = -1.12 + i * 0.46; K.caixa_papelao(s, x, 0, -0.10, 0.36, 0.26, 0.30, (0.06, -0.05, 0.04, -0.03, 0.05)[i], f"REGIÃO {i + 1}")
            with s.em(x, 0.0, 0.18, 0, -0.30):
                s.caixa("liso#fff7d6~.6", (0, 0, 0), (0.22, 0.15, 0.004), 0.001)
                with s.em(0, 0.075, 0.0025):
                    s.arte(f"preco{i}", 0.215, 0.145, Q.placa(f"{v}", "#c8323c", "índice"), ppm=420)
        with s.em(1.16, 0, 0.02, -0.12):
            K.caixa_papelao(s, 0, 0, -0.10, 0.42, 0.34, 0.34, 0, "NACIONAL", cor="#ffd98a")
            with s.em(0, 0.0, 0.20, 0, -0.30):
                s.caixa("liso#fff7d6~.6", (0, 0, 0), (0.28, 0.19, 0.004), 0.001)
                with s.em(0, 0.095, 0.0025):
                    s.arte("preco82", 0.275, 0.185, Q.placa("82", "#3f8f5a", "4 lotes"), ppm=420)
    with s.em(0.10, 0.23, -0.35):
        for x in (-0.9, -0.35, 0.3, 0.85):
            K.caixa_papelao(s, x, 0, 0, 0.46, 0.30, 0.42, 0.03 * x, "LOTE")
    # empilhadeira com carga
    P.empilhadeira(s, 3.25, 0.55, PI + 0.10, garfo=0.13); P.carga(s, 2.10, 0.66, PI / 2 + 0.10, 2, 2, 3, (0.42, 0.30, 0.44), "liso#e9eef2~.5", "VACINA A", "#17a493", y=0.02)
    # o banco e a cama do vigia
    P.guarda_volumes(s, -1.15, 2.92 - 0.05, 0.0, 2.05, 0.62, 0.45, "papelao", "SERINGAS"); P.guarda_volumes(s, 3.30, 2.72, 0.0, 2.15, 0.96, 0.62, "papelao", "INSUMOS")
    P.cone(s, 1.62, 1.75, 0.46); P.cone(s, 4.25, 1.75, 0.46); s.modelo("carrinho_ind", -2.30, 0, 0.55, 0.35, 0.72); K.caixa_papelao(s, -2.42, 0.27, 0.52, 0.52, 0.34, 0.42, 0.35, "VACINA B")
    s.info["pontos"] = {"painel-estoque": [-2.72, 2.05, -3.2], "caixa-propostas": [0.10, 1.32, -0.30]}
    s.info["pessoas"] = [[-0.40, 0.80], [0.85, 0.70], [-2.75, -1.05], [1.05, 2.20]]; s.info["figurantes"] = [[-1.75, 2.85, PI, 0.45], [-0.55, 2.85, PI, 0.45], [1.60, -2.20, 0.5], [3.30, 2.72, -PI / 2]]; s.info["gestor"] = [2.25, -1.35, 0.2]


SALAS = {"diretoria": diretoria, "sala-programas": sala_programas, "comissao-congresso": comissao_congresso, "controladoria": controladoria, "almoxarifado-nacional": almoxarifado_nacional}
