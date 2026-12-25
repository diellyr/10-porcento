"""Estrutura das salas e mobília de repartição. Convenção: origem no centro da base, frente para +z; numa mesa, quem trabalha senta em −z."""
from __future__ import annotations

import math

import numpy as np

from malha import D, E, H, MEDIAS, TAU, W, XI, ZI, Material, curva
import artes as Q

PI = math.pi
OURO, LATAO, CROMO, ACO, PRATA = "escovado#e0ac4c~.24", "escovado#b98d3e~.32", "liso#c9ced4~.14*1", "escovado#aeb4bb~.36", "liso#8d939b~.35*.8"
PRETO, GRAFITE, CINZA, BRANCO, CREME, GELO = "liso#17181c~.4", "liso#2c2f36~.45", "liso#8a9099~.5", "liso#e9e7e1~.4", "liso#e2d8c0~.5", "liso#dfe5ea~.35"
VIDRO, PAPEL = "liso#9fc4cf~.06", "liso#f3f0e8~.9"
LIVROS = ["#6e2a24", "#2c3e5a", "#4a5e3a", "#8a6a2a", "#3a2a3e", "#9a7a4a", "#1f3a3a", "#7a3b1e", "#23344d", "#c9b48a"]
AZ = ["#2a4a8a", "#1f1f24", "#8a2430", "#2f6b45", "#c98a1e", "#5a4a8a", "#d8d4c8"]


# ───────────────────────── estrutura ─────────────────────────
def parede_lisa(s, lado, mat, mat_fora, topo, buracos=(), barra=None, y1=H):
    """Parede inteira com recortes [(x0, x1, y0, y1)]. `barra`: (altura, material) na parte de baixo, por dentro. A verga da porta vai para o nó "porta"."""
    L = (W if lado in "NS" else D) / 2; li = XI if lado in "NS" else ZI
    xs = sorted({-li, li, *(round(b[0], 4) for b in buracos), *(round(b[1], 4) for b in buracos)}); ys = sorted({0.0, y1, *([barra[0]] if barra else []), *(round(max(b[2], 0), 4) for b in buracos), *(round(min(b[3], y1), 4) for b in buracos)})
    furo = lambda x, y: any(b[0] - 1e-6 < x < b[1] + 1e-6 and b[2] - 1e-6 < y < b[3] + 1e-6 for b in buracos); portas = [b for b in buracos if b[2] <= 0]; verga = lambda x: any(b[0] < x < b[1] for b in portas)
    with s.parede(lado):
        for m, lo, hi in ([(barra[1], 0, barra[0]), (mat, barra[0], y1)] if barra else [(mat, 0, y1)]):
            v, f, ids = [], [], {}
            def p(x, y):
                return ids.setdefault((x, y), (v.append((x, y, 0)), len(v) - 1)[1])
            for x0, x1 in zip(xs, xs[1:]):
                for a, b in zip(ys, ys[1:]):
                    if lo - 1e-6 <= a and b <= hi + 1e-6 and not furo((x0 + x1) / 2, (a + b) / 2) and not verga((x0 + x1) / 2):
                        f.append([p(x0, a), p(x1, a), p(x1, b), p(x0, b)])
            s.peca(m, v, f, np.tile([0, 0, 1.0], (len(v), 1)), mapa=True, desloca=False)
        for a, _, b, h in [(q[0], 0, q[1], q[3]) for q in portas]:
            with s.em(no="porta"):
                s.quad(mat, (a, h, 0), (b, h, 0), (b, y1, 0), (a, y1, 0), mapa=True, uv=[(x / Material(mat).escala, y / Material(mat).escala) for x, y in ((a, h), (b, h), (b, y1), (a, y1))], desloca=False); s.quad(mat_fora, (b, h, -E), (a, h, -E), (a, y1, -E), (b, y1, -E)); s.caixa(topo, ((a + b) / 2, y1 - 0.01, -E / 2), (b - a, 0.05, E + 0.02), 0.012, sem="b", mapa=False)
        for a, b, c, d in buracos:                                             # espessura da parede em volta do vão (na porta, a ombreira sobe até o topo)
            t = y1 if c <= 0 else d
            for i, q in enumerate(([(a, c, 0), (a, c, -E), (a, t, -E), (a, t, 0)], [(b, c, -E), (b, c, 0), (b, t, 0), (b, t, -E)], [(a, d, 0), (a, d, -E), (b, d, -E), (b, d, 0)], [(a, c, -E), (a, c, 0), (b, c, 0), (b, c, -E)])):
                if not (c <= 0 and i == 3):
                    with s.em(no="porta" if c <= 0 and i == 2 else None):
                        s.quad(mat, *q)
        F = L if lado in "NS" else li; passo = np.linspace(-F, F, 9 if lado in "NS" else 7)                                       # as paredes N e S levam os cantos; W e E encaixam entre elas
        for x, sg in ((-F, -1), (F, 1)):
            q = [(x, 0, -E), (x, 0, 0), (x, y1, 0), (x, y1, -E)]; s.quad(mat_fora, *(q if sg < 0 else q[::-1]))
        if F > li:
            for sg in (-1, 1):                                                 # canto: a face de dentro da espessura, atrás da parede vizinha
                q = [(sg * li, 0, 0), (sg * F, 0, 0), (sg * F, y1, 0), (sg * li, y1, 0)]; s.quad(mat_fora, *(q if sg > 0 else q[::-1])); s.p[-1]["fixa"] = (0.50, 0.9)       # só aparece com a parede vizinha rebaixada, já no claro
        xf = sorted({*np.round(passo, 4), *(round(b[0], 4) for b in buracos), *(round(b[1], 4) for b in buracos)}); yf = sorted({0.0, round(y1 / 2, 3), y1, *(round(max(b[2], 0), 4) for b in buracos), *(round(min(b[3], y1), 4) for b in buracos)}); v, f = [], []
        for x0, x1 in zip(xf, xf[1:]):                                         # lado de fora, em quadros menores (luz nos vértices)
            for a, b in zip(yf, yf[1:]):
                if not furo((x0 + x1) / 2, (a + b) / 2) and not verga((x0 + x1) / 2):
                    k = len(v); v += [(x1, a, -E), (x0, a, -E), (x0, b, -E), (x1, b, -E)]; f.append([k, k + 1, k + 2, k + 3])
        s.peca(mat_fora, v, f, np.tile([0, 0, -1.0], (len(v), 1)), desloca=False)
        for a, b in _trechos(-F, F, [b for b in buracos if b[3] >= y1 - 1e-6 or b[2] <= 0]):
            s.caixa(topo, ((a + b) / 2, y1 - 0.01, -E / 2), (b - a, 0.05, E + 0.02), 0.012, sem="b", mapa=False)


def _trechos(a, b, buracos):
    r, x = [], a
    for q in sorted(buracos):
        if q[0] > x:
            r.append((x, q[0]))
        x = max(x, q[1])
    return r + ([(x, b)] if x < b else [])


def casca(s, piso, parede, topo, porta="S", janelas=(), barra=None, rodape="liso#efece4~.45", fora=None, vista="jardim", teto=(3, 2, 26, "ffeeda"), roda=None, vao=3.8, altura_vao=2.35, h_rodape=0.09, portal=True, nome=None, cor_porta=None, avanco=0.19):
    """Piso, quatro paredes, rodapé, janelas e o portal para o corredor. `janelas`: [(lado, x, largura, altura, peitoril)]; `avanco`: quanto a pedra do peitoril entra na sala (5 cm onde há cortina)."""
    fora = fora or "parede#dcd6c8"; v = [(-W / 2, 0, D / 2), (W / 2, 0, D / 2), (W / 2, 0, -D / 2), (-W / 2, 0, -D / 2)]; m = Material(piso)
    s.peca(piso, v, [[0, 1, 2, 3]], np.tile([0, 1.0, 0], (4, 1)), uv=[((x + W / 2) / m.escala, (z + D / 2) / m.escala) for x, _, z in v], mapa=True)
    s.caixa("concreto#8d8a84", (0, -0.2, 0), (W, 0.195, D), 0.005, sem="tb", mapa=False)
    for lado in "NSWE":
        bs = [(x - w / 2, x + w / 2, y, y + h) for l, x, w, h, y in janelas if l == lado]
        if lado == porta:
            bs.append((-vao / 2, vao / 2, 0, altura_vao))
        parede_lisa(s, lado, parede, fora, topo, bs, barra); L = XI if lado in "NS" else ZI
        with s.parede(lado):
            for a, b in _trechos(-L, L, [q for q in bs if q[2] <= 0]):
                s.caixa(rodape, ((a + b) / 2, 0, 0.009), (b - a, h_rodape, 0.018), 0.006, sem="ba", mapa=False)
                if roda and barra:
                    s.caixa(roda, ((a + b) / 2, barra[0] - 0.03, 0.012), (b - a, 0.06, 0.024), 0.008, sem="a", mapa=False)
            if roda and not barra:                                              # sem meia-parede, o friso vira rodateto
                s.caixa(roda, (0, H - 0.11, 0.016), (2 * L, 0.09, 0.032), 0.010, sem="a", mapa=False)
    for l, x, w, h, y in janelas:
        with s.parede(l, x, y + h / 2, 0):
            janela(s, w, h, vista, avanco=avanco)
    s.info["porta"] = porta; m = Material(parede); s.info["feixe"] = round(float(np.clip(0.35 + 4.4 * (0.8 - (m.tinta * MEDIAS[m.nome]) @ (0.2126, 0.7152, 0.0722)), 0.3, 1)), 2); s.info["sol"] = [[-x, w, h, y] for l, x, w, h, y in janelas if l == "W"]                                   # janelas por onde o sol entra: [z, largura, altura, peitoril]
    if portal:
        with s.parede(porta), s.em(no="porta"):
            portal_vidro(s, vao, altura_vao, cor_porta or topo)
    if teto:
        nx, nz, forca, cor = teto
        for i in range(nx):
            for k in range(nz):
                s.luz("area", (i + 0.5) / nx * 8.4 - 4.2, 2.86, (k + 0.5) / nz * 6 - 3, forca, cor, (1.3, 0.35), alvo=((i + 0.5) / nx * 8.4 - 4.2, 0, (k + 0.5) / nz * 6 - 3))


def janela(s, w, h, vista="jardim", mat="liso#f1eee6~.4", folhas=None, luz=34, avanco=0.19):
    """Caixilho com vidro claro (a paisagem é um quadro desfocado e aceso) e peitoril; o céu entra por ela no cálculo da luz."""
    n = folhas or max(1, round(w / 0.75)); z = -0.12; e = 0.05
    with s.em(z=z - 0.02):
        s.arte("vista_" + vista, w, h, Q.VISTAS[vista], brilho=0.30, ppm=120); s.p[-1]["passa"] = True
    for y in (-h / 2 + e / 2, h / 2 - e / 2):
        s.caixa(mat, (0, y - e / 2 + (0.004 if y < 0 else -0.003), z), (w - 0.004, e, 0.07), 0.008)
    for i in range(n + 1):
        s.caixa(mat, (-w / 2 + e / 2 + (w - e) * i / n, -h / 2 + 0.003, z), (e, h - 0.006, 0.07), 0.008)
    s.caixa(mat, (0, h * 0.18, z), (w, 0.03, 0.05), 0.006); s.caixa("marmore", (0, -h / 2 - 0.026, avanco / 2 - 0.075), (w + 0.12, 0.031, avanco + 0.15), 0.008, mapa=False); s.luz("area", 0, 0, 0.02, luz * w * h, "dbe9ff", (w * 0.9, h * 0.9), alvo=(0, -0.55, 1.4))
    with s.em(z=-E - 0.002, ry=PI):
        s.quad("liso#31424c~.08", (-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)); s.p[-1]["passa"] = True


def persiana(s, w, h, mat="liso#e9e4d6~.55", abre=0.35, passo=0.05):
    """Persiana horizontal recolhida até `abre` (fração da altura que fica livre embaixo)."""
    s.caixa(mat, (0, h / 2, 0.02), (w + 0.04, 0.05, 0.05), 0.006); y = h / 2 - 0.02
    while y > -h / 2 + h * abre:
        with s.em(0, y, 0.025, rx=0.5):
            s.caixa(mat, (0, 0, 0), (w, 0.004, 0.045), 0.001)
        y -= passo
    s.caixa(mat, (0, y - 0.01, 0.025), (w, 0.02, 0.05), 0.004)


def par_cortinas(s, w, h, mat, base=0.0, varao=OURO, franze=0.8, larg=0.55):
    """Cortinas abertas dos dois lados, do varão até o chão; origem no piso, no meio da janela."""
    s.tubo(varao, [(-w / 2 - 0.3, h, 0.10), (w / 2 + 0.3, h, 0.10)], 0.016)
    for q in (-1, 1):
        s.esfera(varao, (q * (w / 2 + 0.32), h, 0.10), 0.034, 10); a, b = sorted((q * (w / 2 + 0.27), q * (w / 2 + 0.27 - larg)))
        with s.em(z=0.10):
            s.cortina(mat, a, b, base + 0.02, h - 0.02, 5, 0.045, franze)


def portal_vidro(s, vao, h, cor, abertura=1.7):
    """Fachada para o corredor: caixilho, bandeira de vidro fixo dos lados e duas folhas abertas."""
    z = -E / 2; q = 0.05
    for x in (-vao / 2 + q / 2, -abertura / 2 - q / 2, abertura / 2 + q / 2, vao / 2 - q / 2):
        s.caixa(cor, (x, 0, z), (q, h, 0.09), 0.008)
    s.caixa(cor, (0, h - q, z), (vao, q, 0.09), 0.008); lado = (vao - abertura) / 2 - 2 * q
    for sg in (-1, 1):
        xm = sg * (abertura / 2 + q + lado / 2); s.caixa(cor, (xm, 0, z), (lado, 0.10, 0.07), 0.006); s.caixa(cor, (xm, 1.0, z), (lado, 0.04, 0.06), 0.006)
        for x, w in ((xm, 0.02),):                                             # vidro fixo: só um reflexo fino nas bordas (sem transparência)
            s.caixa(VIDRO, (x - lado / 2 + 0.012, 0.1, z), (w, h - 0.15, 0.012), 0.003); s.caixa(VIDRO, (x + lado / 2 - 0.012, 0.1, z), (w, h - 0.15, 0.012), 0.003)
        s.caixa(CROMO, (sg * (abertura / 2 + 0.10), 0.85, z + 0.05), (0.02, 0.4, 0.02), 0.006)


def placa_sala(s, texto, cor="#17a493", w=2.4, h=0.36, sub="", y=2.62, x=0.0, z=0.012, lado="N"):
    with s.parede(lado, x, y, z):
        s.caixa("liso#23262d~.4", (0, -h / 2 - 0.012, -0.008), (w + 0.024, h + 0.024, 0.02), 0.006)
        with s.em(z=0.0135):
            s.arte("placa_" + texto[:14], w, h, Q.placa(texto, cor, sub), brilho=0.05, ppm=230)


def ar_split(s, mat="liso#f0efeb~.35"):
    s.almofada(mat, (0, -0.14, 0.11), (0.86, 0.28, 0.21), (0.16, 0.35), 24, 8); s.caixa("liso#50565e~.6", (0, -0.115, 0.17), (0.74, 0.012, 0.06), 0.002); s.caixa("liso#6ff0a6!.5", (0.34, -0.03, 0.214), (0.03, 0.006, 0.004), 0.001)


def interruptor(s):
    s.caixa(BRANCO, (0, -0.06, 0.004), (0.075, 0.12, 0.008), 0.003); s.caixa("liso#f7f6f2~.3", (0, -0.03, 0.009), (0.03, 0.06, 0.008), 0.002)


def quadro(s, chave, w, h, html=None, moldura="nogueira", m=0.05, prof=0.035, passe=0.0, ppm=260, asp=0.35, brilho=0.0):
    """Quadro emoldurado na parede, centrado na origem local."""
    for sg in (-1, 1):
        s.caixa(moldura, (0, sg * (h / 2 + m / 2) - m / 2, prof / 2), (w + 2 * m, m, prof), 0.01); s.caixa(moldura, (sg * (w / 2 + m / 2), -h / 2, prof / 2), (m, h, prof), 0.01)
    if passe:
        s.caixa(PAPEL, (0, -h / 2, 0.004), (w, h, 0.008), 0.001, mapa=False)
    with s.em(z=0.012):
        s.arte(chave, w - 2 * passe, h - 2 * passe, html, ppm=ppm, asp=asp, brilho=brilho)


def tapete(s, x, z, w, d, ry=0.0, liso=None, borda=None):
    """Tapete ornamental (um quarto do desenho espelhado) ou liso com barra."""
    with s.em(x, 0, z, ry):
        s.caixa(borda or "tecido#c9b28a", (0, 0.0, 0), (w, 0.012, d), 0.004, sem="tb", mapa=False); y = 0.0125
        if liso:
            a, b = w / 2 - 0.12, d / 2 - 0.12; s.quad(borda or liso, (-w / 2, y - 0.0005, d / 2), (w / 2, y - 0.0005, d / 2), (w / 2, y - 0.0005, -d / 2), (-w / 2, y - 0.0005, -d / 2), mapa=True); s.quad(liso, (-a, y + 0.002, b), (a, y + 0.002, b), (a, y + 0.002, -b), (-a, y + 0.002, -b), mapa=True); return
        v = [(x_, y, z_) for z_ in (d / 2, 0, -d / 2) for x_ in (-w / 2, 0, w / 2)]; uv = [(u, t) for t in (0, 1, 0) for u in (0, 1, 0)]
        s.peca("tapete", v, [[0, 1, 4, 3], [1, 2, 5, 4], [3, 4, 7, 6], [4, 5, 8, 7]], np.tile([0, 1.0, 0], (9, 1)), uv=np.clip(np.array(uv, float), 0.004, 0.996), mapa=True)
        for sg in (-1, 1):                                                     # franja
            for i in range(int(d / 0.05)):
                x0, z0 = sg * (w / 2 - 0.004), -d / 2 + 0.025 + i * 0.05; x1 = x0 + sg * 0.055; f = [(x0, 0.008, z0 + 0.012), (x1, 0.004, z0 + 0.012), (x1, 0.004, z0 - 0.012), (x0, 0.008, z0 - 0.012)]; s.quad("tecido#e9dfc4", *(f if sg > 0 else f[::-1]))


# ───────────────────────── assentos ─────────────────────────
def _concha(s, mat, w, perfil, esp=0.012, fundo=0.02, n=9, afina=0.0):
    """Assento e encosto numa casca só: `perfil` (z, y) da frente do assento até o topo do encosto."""
    c = curva(perfil, 16); t = np.gradient(c, axis=0); nn = np.stack([t[:, 1], -t[:, 0]], 1); nn /= np.linalg.norm(nn, axis=1, keepdims=True); u = np.linspace(-1, 1, n); k = np.linspace(0, 1, len(c)); lar = w / 2 * (1 - afina * np.clip((k - 0.6) / 0.4, 0, 1) ** 2) * (1 - 0.06 * np.clip(1 - k / 0.08, 0, 1)); F = []
    for lado in (0, 1):
        P = np.zeros((len(c), n, 3))
        for i in range(len(c)):
            curvo = fundo * u ** 2; z = c[i, 0] - nn[i, 0] * (curvo - lado * esp); y = c[i, 1] - nn[i, 1] * (curvo - lado * esp); P[i] = np.stack([u * lar[i], y, z], 1)
        F.append(P)
    a, b = F; g = np.arange(len(c) * n).reshape(len(c), n); q = [[g[i, j], g[i, j + 1], g[i + 1, j + 1], g[i + 1, j]] for i in range(len(c) - 1) for j in range(n - 1)]; o = len(c) * n; borda = [*g[0, :], *g[1:, -1], *g[-1, -2::-1], *g[-2:0:-1, 0]]; f = q + [[x + o for x in r[::-1]] for r in q] + [[borda[i], borda[i - 1], borda[i - 1] + o, borda[i] + o] for i in range(len(borda))]
    v = np.concatenate([a.reshape(-1, 3), b.reshape(-1, 3)]); m = np.cross(v[q[len(q) // 3][1]] - v[q[len(q) // 3][0]], v[q[len(q) // 3][2]] - v[q[len(q) // 3][0]]); s.peca(mat, v, f if m[1] < 0 else [x[::-1] for x in f], ang=50)                 # a primeira face é a de baixo


def cadeira_giratoria(s, mat="tecido#2b2f38", alto=False, bracos=True, base=PRETO, ry=0.0, x=0, z=0, y=0):
    with s.em(x, y, z, ry):
        for i in range(5):
            a = i * TAU / 5 + 0.3; c, d = math.cos(a), math.sin(a); s.tubo(base, [(c * 0.03, 0.115, d * 0.03), (c * 0.17, 0.10, d * 0.17), (c * 0.30, 0.075, d * 0.30)], [0.026, 0.021, 0.015], 6); s.cil(PRETO, (c * 0.30 - 0.0, 0.030, d * 0.30 - 0.02), 0.028, 0.045, eixo="z", seg=10)
        s.cil(base, (0, 0.09, 0), 0.032, 0.14, 0.028, 10); s.cil(CROMO, (0, 0.2, 0), 0.015, 0.20, seg=10); s.caixa(PRETO, (0, 0.385, 0), (0.24, 0.04, 0.24), 0.01); s.almofada(mat, (0, 0.40, 0.015), (0.52, 0.105, 0.50), (0.42, 0.5), 20, 8)
        h = 0.80 if alto else 0.52; y0 = 0.56 if not alto else 0.52
        with s.em(0, y0, -0.235, rx=-0.14):
            s.almofada(mat, (0, 0, 0), (0.48 if not alto else 0.54, h, 0.10), (0.5, 0.42), 20, 10); s.caixa(PRETO, (0, 0.02, -0.055), (0.10, h * 0.6, 0.03), 0.008)
            if alto:
                s.almofada(mat, (0, h * 0.72, 0.05), (0.34, 0.17, 0.09), (0.5, 0.6), 16, 6)
        s.tubo(PRETO, [(0, 0.39, -0.10), (0, 0.41, -0.27), (0, 0.62, -0.30)], 0.02, 6, 0.06)
        if bracos:
            for q in (-1, 1):
                s.tubo(base, [(q * 0.20, 0.40, 0.0), (q * 0.30, 0.42, 0.0), (q * 0.30, 0.66, 0.0)], 0.014, 6, 0.05); s.almofada(PRETO, (q * 0.30, 0.655, 0.01), (0.07, 0.035, 0.27), (0.5, 0.6), 12, 4)


def cadeira_fixa(s, mat="tecido#2f4a78", x=0, z=0, ry=0.0, tubo=CROMO, bracos=False, assento=0.44):
    """Cadeira de visita, de balanço (tubo contínuo)."""
    with s.em(x, assento - 0.44, z, ry):
        for q in (-1, 1):
            p = [(q * 0.235, 0.40, -0.20), (q * 0.235, 0.40, 0.21), (q * 0.235, 0.0125, 0.23), (q * 0.235, 0.0125, -0.24)]; s.tubo(tubo, p, 0.0125, 8, 0.07); s.tubo(tubo, [(q * 0.235, 0.40, -0.19), (q * 0.225, 0.86, -0.30)], 0.0115, 8)
            if bracos:
                s.tubo(tubo, [(q * 0.235, 0.40, 0.20), (q * 0.27, 0.64, 0.17), (q * 0.27, 0.66, -0.20), (q * 0.228, 0.70, -0.265)], 0.011, 8, 0.06); s.almofada(PRETO, (q * 0.27, 0.655, -0.02), (0.05, 0.03, 0.26), (0.5, 0.6), 10, 4)
        s.tubo(tubo, [(-0.235, 0.0125, -0.24), (0.235, 0.0125, -0.24)], 0.0125, 8); s.almofada(mat, (0, 0.375, 0.0), (0.48, 0.085, 0.47), (0.32, 0.5), 20, 6)
        with s.em(0, 0.55, -0.245, rx=-0.2):
            s.almofada(mat, (0, 0, 0), (0.46, 0.36, 0.06), (0.36, 0.45), 20, 8)


def longarina(s, n=4, mat="liso#2a5be0~.42", passo=0.60, x=0, z=0, ry=0.0, assento=0.46):
    """Cadeiras de espera presas a uma viga."""
    L = n * passo
    with s.em(x, 0, z, ry):
        s.caixa("liso#5b626c~.4*.6", (0, 0.33, -0.02), (L - 0.1, 0.05, 0.05), 0.008)
        for q in (-1, 1):
            xp = q * (L / 2 - 0.34); s.caixa("liso#5b626c~.4*.6", (xp, 0.03, -0.02), (0.05, 0.31, 0.05), 0.008); s.tubo("liso#5b626c~.4*.6", [(xp, 0.02, -0.28), (xp, 0.045, -0.02), (xp, 0.02, 0.24)], 0.022, 6, 0.05)
        for i in range(n):
            with s.em(-L / 2 + passo * (i + 0.5), 0, 0):
                s.caixa(PRETO, (0, 0.375, -0.02), (0.18, 0.04, 0.22), 0.008); _concha(s, mat, 0.50, [(0.235, assento - 0.055), (0.20, assento - 0.028), (0.02, assento - 0.045), (-0.15, assento - 0.03), (-0.215, assento + 0.06), (-0.25, assento + 0.24), (-0.29, assento + 0.42)], afina=0.18)


def poltrona_auditorio(s, mat="tecido#7a1f2e", x=0, z=0, ry=0.0, n=1, passo=0.58, madeira="nogueira"):
    """Fila de poltronas com braço de madeira."""
    with s.em(x, 0, z, ry):
        L = n * passo
        for i in range(n + 1):
            xb = -L / 2 + i * passo; s.caixa(madeira, (xb, 0.0, 0.0), (0.045, 0.60, 0.44), 0.01); s.caixa(madeira, (xb, 0.60, 0.03), (0.075, 0.03, 0.40), 0.01)
        for i in range(n):
            xc = -L / 2 + (i + 0.5) * passo; s.almofada(mat, (xc, 0.32, 0.05), (0.50, 0.14, 0.48), (0.3, 0.5), 18, 6)
            with s.em(xc, 0.40, -0.19, rx=-0.16):
                s.almofada(mat, (0, 0, 0), (0.50, 0.58, 0.13), (0.34, 0.4), 18, 8); s.caixa(madeira, (0, 0.03, -0.075), (0.48, 0.52, 0.02), 0.01, mapa=False)


def banco_madeira(s, w=1.8, x=0, z=0, ry=0.0, mat="nogueira", encosto=True):
    with s.em(x, 0, z, ry):
        for i in range(3):
            s.caixa(mat, (0, 0.42, -0.16 + i * 0.16), (w, 0.03, 0.14), 0.008)
        for q in (-1, 1):
            xp = q * (w / 2 - 0.18); s.tubo(GRAFITE, [(xp, 0, 0.20), (xp, 0.41, 0.18), (xp, 0.41, -0.18), (xp, 0, -0.24)], 0.018, 6, 0.05)
            if encosto:
                s.tubo(GRAFITE, [(xp, 0.40, -0.18), (xp, 0.84, -0.29)], 0.016, 6)
        if encosto:
            for i in range(2):
                with s.em(0, 0.56 + i * 0.16, -0.215 - i * 0.04, rx=-0.24):
                    s.caixa(mat, (0, 0, 0), (w, 0.12, 0.028), 0.008)


# ───────────────────────── mesas ─────────────────────────
def gaveteiro(s, x, z, w=0.40, h=0.62, d=0.50, mat=GRAFITE, frente=None, n=3, puxador=CROMO, vira=1, y=0.04):
    """Gavetas do lado de quem senta (vira=1 → −z)."""
    s.caixa(mat, (x, y, z), (w, h, d), 0.006, mapa=False); hg = (h - 0.03) / n
    for i in range(n):
        s.caixa(frente or mat, (x, y + 0.015 + i * hg, z - vira * (d / 2 + 0.008)), (w - 0.015, hg - 0.01, 0.018), 0.004); s.caixa(puxador, (x, y + 0.015 + i * hg + hg * 0.66, z - vira * (d / 2 + 0.028)), (w * 0.36, 0.014, 0.018), 0.004)


def mesa_escritorio(s, w=1.6, d=0.75, h=0.74, tampo="carvalho", pe="liso#d9dce0~.35*.3", saia="liso#e4e2dc~.5", gav=1, x=0, z=0, ry=0.0, y=0):
    """Mesa de trabalho com pés em quadro de aço, saia e gaveteiro."""
    with s.em(x, y, z, ry):
        s.caixa(tampo, (0, h - 0.028, 0), (w, 0.028, d), 0.006)
        for q in (-1, 1):
            xp = q * (w / 2 - 0.05)
            for zz in (-d / 2 + 0.05, d / 2 - 0.05):
                s.caixa(pe, (xp, 0, zz), (0.045, h - 0.028, 0.045), 0.006)
            s.caixa(pe, (xp, h - 0.075, 0), (0.04, 0.045, d - 0.14), 0.005)
        if saia:
            s.caixa(saia, (0, h - 0.40, d / 2 - 0.10), (w - 0.14, 0.34, 0.016), 0.004)
        if gav:
            gaveteiro(s, gav * (w / 2 - 0.30), -d / 2 + 0.34, frente=saia or pe, mat=pe)


def mesa_executiva(s, w=3.0, d=1.3, h=0.78, mat="nogueira", couro="couro#3a1712~.4", metal=OURO, x=0, z=0, ry=0.0, prof_ped=1.05):
    """Mesa de chefe: dois pedestais com gavetas, painel frontal almofadado e tampo com couro."""
    with s.em(x, 0, z, ry):
        s.caixa(mat, (0, h - 0.07, 0), (w, 0.07, d), 0.02); s.caixa(mat, (0, h - 0.10, 0), (w - 0.10, 0.03, d - 0.10), 0.008); a, b = w * 0.33, d * 0.36
        s.quad(couro, (-a, h + 0.0015, b), (a, h + 0.0015, b), (a, h + 0.0015, -b), (-a, h + 0.0015, -b), mapa=True)
        for q in (-1, 1):                                                      # filete dourado em volta do couro
            s.caixa(metal, (0, h, q * b), (2 * a, 0.0025, 0.012), 0.001, sem="b"); s.caixa(metal, (q * a, h, 0), (0.012, 0.0025, 2 * b), 0.001, sem="b"); xp = q * (w / 2 - 0.40); s.caixa(mat, (xp, 0.08, 0), (0.62, h - 0.18, prof_ped), 0.012); s.caixa(mat, (xp, 0, 0), (0.66, 0.08, prof_ped + 0.04), 0.012)
            for i in range(3):
                s.caixa(mat, (xp, 0.12 + i * 0.19, -prof_ped / 2 - 0.008), (0.54, 0.175, 0.02), 0.006); s.tubo(metal, [(xp - 0.07, 0.215 + i * 0.19, -prof_ped / 2 - 0.018), (xp - 0.07, 0.205 + i * 0.19, -prof_ped / 2 - 0.045), (xp + 0.07, 0.205 + i * 0.19, -prof_ped / 2 - 0.045), (xp + 0.07, 0.215 + i * 0.19, -prof_ped / 2 - 0.018)], 0.006, 6, 0.012)
        zf = prof_ped / 2 - 0.01; s.caixa(mat, (0, 0.08, zf), (w - 0.3, h - 0.18, 0.03), 0.008); n = max(3, round(w / 0.85))
        for i in range(n):                                                     # almofadas do painel da frente
            xm = -w / 2 + 0.12 + (w - 0.24) * (i + 0.5) / n; lw = (w - 0.24) / n - 0.08; s.caixa(mat, (xm, 0.15, zf + 0.022), (lw, h - 0.32, 0.022), 0.012); s.caixa(mat, (xm, 0.20, zf + 0.036), (lw - 0.10, h - 0.42, 0.018), 0.012)


def mesa_reuniao(s, w=4.6, d=1.5, h=0.75, mat="nogueira", x=0, z=0, ry=0.0, base=None, faixa=None, canto=0.32):
    """Tampo de cantos redondos sobre painéis; faixa central com tomadas."""
    with s.em(x, 0, z, ry):
        a = np.linspace(0, PI / 2, 7); q = [(w / 2 - canto + canto * math.cos(t), d / 2 - canto + canto * math.sin(t)) for t in a]; p = [(c, e) for c, e in q] + [(-c, e) for c, e in q[::-1]] + [(-c, -e) for c, e in q] + [(c, -e) for c, e in q[::-1]]
        s.prisma(mat, p, 0.045, h - 0.045, 0.012); base = base or mat
        for k in (-1, 1) if w < 5 else (-1, 0, 1):
            s.caixa(base, (k * (w / 2 - 0.75), 0, 0), (0.09, h - 0.045, d * 0.62), 0.01); s.caixa(base, (k * (w / 2 - 0.75), 0, 0), (0.34, 0.05, d * 0.68), 0.012)
        s.caixa(base, (0, 0.30, 0), (w - 1.5, 0.26, 0.04), 0.006)
        if faixa:
            s.caixa(faixa, (0, h - 0.002, 0), (w * 0.62, 0.006, 0.14), 0.002)
            for i in (-1, 0, 1):
                s.caixa(PRETO, (i * w * 0.2, h + 0.003, 0), (0.22, 0.004, 0.07), 0.001)


def balcao(s, w=3.0, d=0.7, h=1.08, corpo="carvalho", tampo="marmore", x=0, z=0, ry=0.0, frisos=True, led=None, rodape=GRAFITE, trab=True):
    """Balcão de atendimento: frente ripada, tampo de pedra e bancada baixa atrás."""
    with s.em(x, 0, z, ry):
        s.caixa(rodape, (0, 0, -0.03), (w - 0.06, 0.09, d - 0.12), 0.004); s.caixa(corpo, (0, 0.09, 0.0), (w, h - 0.13, d - 0.08), 0.008); s.caixa(tampo, (0, h - 0.04, 0.02), (w + 0.06, 0.04, d + 0.04), 0.01)
        if frisos:
            n = int(w / 0.09)
            for i in range(n):
                s.caixa(corpo, (-w / 2 + w * (i + 0.5) / n, 0.12, d / 2 - 0.03), (0.042, h - 0.20, 0.022), 0.007, sem="ab")
        if led:
            s.caixa(led, (0, h - 0.052, d / 2 - 0.005), (w - 0.04, 0.012, 0.012), 0.003)
        if trab:
            s.caixa("liso#dcd8ce~.45", (0, 0.72, -d / 2 - 0.16), (w - 0.1, 0.03, 0.42), 0.006)
            for q in (-1, 1):
                s.caixa(corpo, (q * (w / 2 - 0.08), 0, -d / 2 - 0.16), (0.03, 0.72, 0.40), 0.005)


# ───────────────────────── sobre a mesa ─────────────────────────
def monitor(s, chave="tela_sis", w=0.54, html=None, x=0, y=0, z=0, ry=PI, brilho=0.16, cor=PRETO, pe=True):
    """Monitor com a tela virada para quem senta (ry=π) ou para a câmera (ry=0)."""
    h = w * 0.5625
    with s.em(x, y, z, ry):
        b = 0.12 if pe else -h / 2
        if pe:
            s.caixa(cor, (0, 0, -0.03), (w * 0.42, 0.010, 0.17), 0.004); s.caixa(cor, (0, 0.01, -0.055), (0.05, 0.22, 0.018), 0.005)
        s.caixa(cor, (0, b, 0), (w + 0.018, h + 0.022, 0.024), 0.006); s.almofada(cor, (0, b + h * 0.2, -0.018), (w * 0.6, h * 0.6, 0.045), (0.3, 0.5), 12, 4)
        with s.em(0, b + 0.013 + h / 2, 0.0128):
            s.arte(chave, w, h, html if html is not None else (None if chave in s.artes else Q.sistema()), brilho=brilho, asp=0.25, ppm=330)


def teclado(s, x=0, y=0, z=0, ry=PI, cor=PRETO, mouse=1):
    with s.em(x, y, z, ry):
        s.caixa(cor, (0, 0, 0), (0.43, 0.016, 0.135), 0.004)
        for k in range(4):
            s.caixa("liso#3a3d45~.5" if cor == PRETO else "liso#fbfaf6~.5", (0, 0.016, -0.045 + k * 0.03), (0.405, 0.004, 0.023), 0.0015, sem="b")
        if mouse:
            s.almofada(cor, (0.30 * mouse, 0, 0.01), (0.062, 0.034, 0.105), (0.6, 0.6), 12, 5)


def computador(s, x=0, y=0.74, z=0, chave="tela_sis", html=None, w=0.54, torre=None, ry=0.0):
    """Posto completo na mesa: monitor de costas para a visita, teclado e mouse; gabinete no chão (torre = x)."""
    with s.em(x, y, z, ry):
        monitor(s, chave, w, html, z=0.12); teclado(s, z=-0.17)
        if torre is not None:
            s.caixa(PRETO, (torre, -y + 0.005, 0.0), (0.19, 0.42, 0.42), 0.008); s.caixa("liso#59b7ff!.5", (torre, -y + 0.36, -0.212), (0.02, 0.006, 0.004), 0.001)


def telefone(s, x=0, y=0, z=0, ry=PI, cor=GRAFITE):
    with s.em(x, y, z, ry):
        with s.em(rx=0.16, y=0.012):
            s.caixa(cor, (0, 0, 0), (0.20, 0.035, 0.19), 0.008); s.caixa("liso#a9c4b4~.3!.05", (0.045, 0.035, -0.06), (0.09, 0.003, 0.035), 0.001)
            for i in range(3):
                for k in range(4):
                    s.caixa("liso#c9ccd2~.5", (0.018 + i * 0.027, 0.035, -0.02 + k * 0.023), (0.019, 0.005, 0.014), 0.0015, sem="b")
            s.tubo(cor, [(-0.062, 0.06, -0.085), (-0.062, 0.078, -0.05), (-0.062, 0.078, 0.05), (-0.062, 0.06, 0.085)], [0.024, 0.017, 0.017, 0.024], 8); s.cil(cor, (-0.062, 0.036, -0.08), 0.025, 0.026, seg=10); s.cil(cor, (-0.062, 0.036, 0.08), 0.025, 0.026, seg=10)


def papeis(s, x=0, y=0, z=0, n=5, ry=0.0, espalha=0.05, chave="doc1", h=None):
    """Pilha de folhas (borda de papel) com o documento de cima desenhado."""
    with s.em(x, y, z, ry):
        g = s.g; t = 0.0; alt = h if h else n * 0.004; m = max(1, min(6, round(alt / 0.035)))
        for i in range(m):
            q = alt / m; a = g.uniform(-1, 1) * 0.10 * min(1, espalha * 12)
            with s.em(g.uniform(-1, 1) * espalha * 0.3, t, g.uniform(-1, 1) * espalha * 0.3, a):
                s.caixa("folhas", (0, 0, 0), (0.215, q, 0.30), 0.0008, sem="b", mapa=False)
                if i == m - 1:
                    with s.em(0, q + 0.0006, 0, rx=-PI / 2):
                        s.arte(chave, 0.21, 0.297, None if chave in s.artes else Q.DOCS.get(chave, Q.DOCS["doc1"]), ppm=230)
            t += q


def torre_papeis(s, x, y, z, h=0.35, n=2, chave="doc1"):
    """Pilha alta e meio torta, com capas coloridas no meio."""
    t = 0.0; g = s.g
    while t < h:
        q = float(g.uniform(0.025, 0.07))
        with s.em(x + g.uniform(-.012, .012), y + t, z + g.uniform(-.012, .012), g.uniform(-.16, .16)):
            if g.random() < 0.45:
                s.caixa(f"papelao{['#e8c98a', '#c98a5a', '#8ab0a0', '#d9a0a0', '#b9b0d0'][int(g.integers(5))]}~.8", (0, 0, 0), (0.235, 0.005, 0.325), 0.0015); s.caixa("folhas", (0, 0.005, 0), (0.212, q - 0.01, 0.30), 0.0008); s.caixa("papelao#e8c98a~.8", (0, q - 0.005, 0), (0.235, 0.004, 0.325), 0.0015)
            else:
                s.caixa("folhas", (0, 0, 0), (0.212, q, 0.30), 0.0008)
        t += q
    papeis(s, x, y + t, z, 2, g.uniform(-.2, .2), chave=chave)


def pasta(s, x=0, y=0, z=0, ry=0.0, cor="#c98a3a", rotulo=None, grossa=0.03):
    """Pasta de processo fechada, com etiqueta."""
    with s.em(x, y, z, ry):
        s.caixa(f"papelao{cor}~.7", (0, 0, 0), (0.25, 0.003, 0.335), 0.001); s.caixa("folhas", (0.004, 0.003, 0), (0.232, grossa - 0.006, 0.31), 0.001); s.caixa(f"papelao{cor}~.7", (0, grossa - 0.003, 0), (0.25, 0.003, 0.335), 0.001); s.caixa(f"papelao{cor}~.7", (-0.125, 0, 0), (0.004, grossa, 0.335), 0.001)
        with s.em(0, grossa + 0.0006, -0.02, rx=-PI / 2):
            s.arte("rot_" + (rotulo or "PROCESSO")[:10], 0.15, 0.085, Q.rotulo(rotulo or "PROCESSO"), ppm=420)


def caneta(s, x, y, z, ry=0.0, cor=PRETO, metal=OURO):
    with s.em(x, y + 0.006, z, ry):
        s.tubo(cor, [(-0.07, 0, 0), (0.045, 0, 0)], 0.0055, 6); s.tubo(metal, [(0.045, 0, 0), (0.07, 0, 0)], [0.0055, 0.001], 6); s.tubo(metal, [(-0.012, 0, 0), (-0.004, 0, 0)], 0.0062, 6)


def caneta_tinteiro(s, x, y, z, ry=0.0):
    """Base de mármore com a caneta da assinatura (a estrela do jogo)."""
    with s.em(x, y, z, ry):
        s.caixa("marmore_preto", (0, 0, 0), (0.24, 0.022, 0.11), 0.005); s.cil(OURO, (0.05, 0.022, 0), 0.014, 0.03, 0.018, 12)
        with s.em(0.05, 0.045, 0, rz=-0.6, rx=-0.25):
            s.torno(PRETO, (0, 0, 0), [(0, 0), (0.004, 0.004), (0.009, 0.05), (0.0095, 0.12), (0.006, 0.175), (0, 0.18)], 10); s.cil(OURO, (0, 0.052, 0), 0.0105, 0.012, seg=10)


def xicara(s, x, y, z, cor="liso#f2f0ea~.15", cafe=True, pires=True, ry=0.0):
    with s.em(x, y, z, ry):
        if pires:
            s.torno(cor, (0, 0, 0), [(0, 0.002), (0.035, 0.0), (0.068, 0.012), (0.066, 0.015), (0.03, 0.006), (0, 0.006)], 12)
        s.torno(cor, (0, 0.006, 0), [(0, 0), (0.022, 0), (0.034, 0.02), (0.040, 0.055), (0.0375, 0.055), (0.031, 0.022), (0, 0.012)], 12)
        if cafe:
            s.cil("liso#2a140a~.12", (0, 0.046, 0), 0.036, 0.002, seg=14, bisel=0.0002)
        s.tubo(cor, [(0.036, 0.05, 0), (0.060, 0.047, 0), (0.058, 0.026, 0), (0.030, 0.02, 0)], 0.004, 6, 0.015)


def placa_mesa(s, texto, sub="", x=0, y=0, z=0, ry=0.0, w=0.34, metal=OURO):
    """Prisma com o nome de quem manda, virado para a visita (+z)."""
    with s.em(x, y, z, ry):
        with s.em(0, 0, 0, ry=PI / 2):
            s.prisma(metal, [(-0.035, 0), (0.035, 0), (0.0, 0.078)], w, -w / 2, 0.002, mapa=False, plano="xy")
        with s.em(0, 0.039, 0.0195, rx=-0.422):
            s.arte("nome_" + texto[:12], w - 0.02, 0.072, Q.nome(texto, sub), ppm=520, asp=0.3)


def luminaria_banqueiro(s, x, y, z, ry=0.0, vidro="liso#1f6b45~.15!.10", forca=9):
    """Luminária de latão com cúpula verde."""
    with s.em(x, y, z, ry):
        s.torno(LATAO, (0, 0, 0), [(0, 0), (0.085, 0), (0.085, 0.012), (0.03, 0.026), (0.012, 0.04), (0.010, 0.30), (0, 0.30)], 18); s.tubo(LATAO, [(0, 0.29, 0), (0, 0.345, 0.0)], 0.007, 6)
        with s.em(0, 0.33, 0.02):
            a = np.linspace(-0.15, PI + 0.15, 9); P = np.array([[(x_, 0.065 * math.sin(t), 0.085 * math.cos(t)) for x_ in (-0.14, -0.13, 0.13, 0.14)] for t in a]); s.grade(vidro, P, ang=70); s.grade("liso#fff3d6!.55", P * (0.97, 0.94, 0.94), ang=70); s.p[-1]["t"] = s.p[-1]["t"][:, ::-1]; s.p[-1]["n"] = -s.p[-1]["n"]
        s.luz("ponto", 0, 0.33, 0.02, forca, "ffd9a0", (0.05, 0))


def garrafa_agua(s, x, y, z):
    s.torno("liso#bfe0ea~.08", (x, y, z), [(0, 0), (0.032, 0), (0.033, 0.02), (0.033, 0.13), (0.014, 0.175), (0.014, 0.19), (0, 0.19)], 12); s.cil("liso#2a5be0~.4", (x, y + 0.188, z), 0.016, 0.016, seg=10); s.cil("liso#f4f6f8~.5", (x, y + 0.055, z), 0.0338, 0.05, seg=12)


def copo(s, x, y, z):
    s.torno("liso#cfe6ec~.08", (x, y, z), [(0, 0), (0.028, 0), (0.034, 0.10), (0.032, 0.10), (0.027, 0.006), (0, 0.006)], 12)


def bandeja_docs(s, x, y, z, n=3, ry=0.0, mat=GRAFITE):
    with s.em(x, y, z, ry):
        for i in range(n):
            yy = i * 0.075; s.caixa(mat, (0, yy, 0), (0.26, 0.004, 0.33), 0.001); s.caixa(mat, (-0.129, yy, 0), (0.004, 0.035, 0.33), 0.001); s.caixa(mat, (0.129, yy, 0), (0.004, 0.035, 0.33), 0.001); s.caixa(mat, (0, yy, -0.164), (0.26, 0.035, 0.004), 0.001); s.caixa("folhas", (0, yy + 0.004, 0.0), (0.21, 0.018 + 0.006 * ((i * 2) % 3), 0.297), 0.001)
            for a in (-1, 1):
                for b in (-1, 1):
                    if i < n - 1:
                        s.caixa(CROMO, (a * 0.127, yy, b * 0.15), (0.006, 0.08, 0.006), 0.001)


def carimbo(s, x, y, z):
    s.cil("mogno", (x, y + 0.02, z), 0.013, 0.05, 0.02, 10); s.caixa("mogno", (x, y, z), (0.05, 0.02, 0.035), 0.004); s.caixa("liso#5a1020~.6", (x + 0.09, y, z), (0.09, 0.012, 0.06), 0.003); s.caixa("liso#17181c~.3*.6", (x + 0.09, y + 0.012, z - 0.034), (0.09, 0.055, 0.005), 0.002)


def notebook(s, x, y, z, ry=PI, chave="tela_sis", html=None, brilho=0.16):
    with s.em(x, y, z, ry):
        s.caixa("liso#a9adb4~.35*.7", (0, 0, 0), (0.34, 0.014, 0.235), 0.004); s.caixa(PRETO, (0, 0.014, 0.02 - 0.05), (0.29, 0.0015, 0.11), 0.0005, sem="b"); s.caixa("liso#8d9299~.4*.6", (0, 0.014, 0.075), (0.10, 0.001, 0.06), 0.0004, sem="b")
        with s.em(0, 0.012, -0.117, rx=-0.32):
            s.caixa("liso#a9adb4~.35*.7", (0, 0, -0.004), (0.34, 0.225, 0.007), 0.003)
            with s.em(0, 0.115, 0.0004):
                s.arte(chave, 0.315, 0.195, html if html is not None else (None if chave in s.artes else Q.sistema()), brilho=brilho, asp=0.2, ppm=360)


def impressora(s, x, y, z, ry=0.0, grande=False):
    """Multifuncional; `grande`: a de chão, que atende o andar inteiro (quando quer)."""
    with s.em(x, y, z, ry, e=1.0 if not grande else 1.55):
        b = 0.32 if grande else 0.0
        if grande:
            s.caixa(GELO, (0, 0.03, 0), (0.40, 0.29, 0.40), 0.01)
            for i in range(2):
                s.caixa("liso#c9ced4~.45", (0, 0.05 + i * 0.13, 0.205), (0.37, 0.115, 0.012), 0.004); s.caixa(GRAFITE, (0, 0.135 + i * 0.13, 0.213), (0.12, 0.014, 0.006), 0.002)
        s.caixa(GELO, (0, b, 0), (0.42, 0.14, 0.38), 0.014); s.caixa(GRAFITE, (0, b + 0.14, -0.01), (0.40, 0.055, 0.34), 0.01); s.caixa(GELO, (0, b + 0.195, -0.02), (0.42, 0.075, 0.36), 0.016); s.caixa("folhas", (0.02, b + 0.148, 0.10), (0.21, 0.008, 0.22), 0.001); s.caixa(PRETO, (-0.10, b + 0.19, 0.175), (0.16, 0.05, 0.02), 0.006); s.caixa("liso#5fb0e8!.3", (-0.10, b + 0.20, 0.186), (0.08, 0.03, 0.003), 0.001); s.caixa("liso#6ff0a6!.6", (0.0, b + 0.21, 0.186), (0.012, 0.012, 0.003), 0.001)


# ───────────────────────── guarda ─────────────────────────
def _bloco(s, mat, c, t, sem="b"):
    """Caixa sem chanfro (livros e miudezas em série)."""
    x, y, z = c; w, h, d = t[0] / 2, t[1], t[2] / 2; F = {"f": [(-w, 0, d), (w, 0, d), (w, h, d), (-w, h, d)], "a": [(w, 0, -d), (-w, 0, -d), (-w, h, -d), (w, h, -d)], "t": [(-w, h, d), (w, h, d), (w, h, -d), (-w, h, -d)], "e": [(-w, 0, -d), (-w, 0, d), (-w, h, d), (-w, h, -d)], "d": [(w, 0, d), (w, 0, -d), (w, h, -d), (w, h, d)], "b": [(-w, 0, -d), (w, 0, -d), (w, 0, d), (-w, 0, d)]}; N = {"f": (0, 0, 1), "a": (0, 0, -1), "t": (0, 1, 0), "e": (-1, 0, 0), "d": (1, 0, 0), "b": (0, -1, 0)}; v, n, f = [], [], []
    for k in F:
        if k not in sem:
            f.append([len(v) + i for i in range(4)]); v += F[k]; n += [N[k]] * 4
    s.peca(mat, np.array(v, float) + (x, y, z), f, np.array(n, float))


def livros(s, x0, x1, y, z, h=0.28, d=0.20, cores=LIVROS, cheio=0.92, deita=0.10):
    """Fileira de livros entre x0 e x1, com alturas e cores variadas; alguns deitados."""
    g = s.g; x = x0 + 0.01
    while x < x1 - 0.05:
        if g.random() > cheio:
            x += float(g.uniform(0.04, 0.12)); continue
        c = cores[int(g.integers(len(cores)))]
        if g.random() < deita and x < x1 - 0.30:
            t = 0.0
            for _ in range(int(g.integers(2, 4))):
                q = float(g.uniform(0.022, 0.045)); _bloco(s, f"couro{cores[int(g.integers(len(cores)))]}~.6", (x + 0.12, y + t, z), (0.23, q, d * 0.9), ""); t += q
            x += 0.26; continue
        w, hh, p = float(g.uniform(0.022, 0.055)), h * float(g.uniform(0.74, 1.0)), d * float(g.uniform(0.82, 1.0)); _bloco(s, f"couro{c}~.6", (x + w / 2, y, z + (d - p) / 2 * 0.5), (w, hh, p), "ba")
        if w > 0.032:
            for k in (0.14, 0.80):
                _bloco(s, "liso#d9b15a~.4*.7", (x + w / 2, y + hh * k, z + (d - p) / 2 * 0.5 + p / 2 + 0.0006), (w * 0.98, 0.006, 0.0008), "abted")
        x += w + 0.002


def pastas_az(s, x0, x1, y, z, cores=AZ, h=0.315, cheio=0.95, d=0.28):
    """Fileira de pastas A–Z com etiqueta e furo na lombada."""
    g = s.g; x = x0 + 0.005
    while x < x1 - 0.075:
        w = 0.078 if g.random() < 0.75 else 0.05
        if g.random() < cheio:
            _bloco(s, f"liso{cores[int(g.integers(len(cores)))]}~.55", (x + w / 2, y, z), (w - 0.002, h, d), "ba"); _bloco(s, PAPEL, (x + w / 2, y + 0.15, z + d / 2 + 0.0006), (w * 0.72, 0.10, 0.0008), "abted"); _bloco(s, "liso#0f1013~.4", (x + w / 2, y + 0.045, z + d / 2 + 0.0006), (0.02, 0.02, 0.0008), "abted")
        x += w


def estante(s, w=2.0, h=2.2, d=0.34, n=5, mat="nogueira", x=0, z=0, ry=0.0, recheio="livros", divs=None, base=0.10, cornija=True, cheio=0.92, cores=None):
    """Estante de madeira encostada (fundo em z=−d/2). `recheio`: livros, az, misto ou função(s, x0, x1, y, z, i)."""
    with s.em(x, 0, z, ry):
        divs = divs or max(1, round(w / 0.95)); s.caixa(mat, (0, base, -d / 2 + 0.008), (w, h - base, 0.014), 0.002); s.caixa(mat, (0, 0, 0.0), (w - 0.02, base, d - 0.05), 0.004)
        for i in range(divs + 1):
            s.caixa(mat, (-w / 2 + 0.013 + (w - 0.026) * i / divs, base, 0), (0.026, h - base, d), 0.004)
        passo = (h - base - 0.03) / n
        for k in range(n + 1):
            s.caixa(mat, (0, base + k * passo, 0), (w, 0.028, d), 0.004)
        if cornija:
            s.caixa(mat, (0, h - 0.002, 0.012), (w + 0.06, 0.05, d + 0.05), 0.014)
        for k in range(n):
            for i in range(divs):
                a, b = -w / 2 + 0.03 + (w - 0.026) * i / divs, -w / 2 - 0.004 + (w - 0.026) * (i + 1) / divs; y = base + k * passo + 0.028
                if callable(recheio):
                    recheio(s, a, b, y, 0.01, k * divs + i)
                elif recheio == "az" or (recheio == "misto" and (k + i) % 3 != 1):
                    pastas_az(s, a, b, y, 0.0, cores or AZ, min(0.315, passo - 0.05), cheio, min(0.27, d - 0.06))
                else:
                    livros(s, a, b, y, 0.01, min(0.30, passo - 0.06), min(0.24, d - 0.08), cores or LIVROS, cheio)


def arquivo_aco(s, x=0, z=0, ry=0.0, mat="liso#8f98a3~.42*.35", n=4, cheio=None):
    """Arquivo de aço com gavetas, porta-etiqueta e puxador."""
    with s.em(x, 0, z, ry):
        s.caixa(mat, (0, 0.03, 0), (0.47, 1.31, 0.60), 0.008, mapa=False); s.caixa(PRETO, (0, 0, 0), (0.44, 0.03, 0.56), 0.002); hg = 1.27 / n
        for i in range(n):
            y = 0.05 + i * hg; av = 0.30 if cheio == i else 0.0; s.caixa(mat, (0, y, 0.302 + av), (0.445, hg - 0.015, 0.02), 0.006); s.caixa(CROMO, (0, y + hg * 0.42, 0.322 + av), (0.13, 0.02, 0.022), 0.006); s.caixa(PAPEL, (0, y + hg * 0.68, 0.3125 + av), (0.10, 0.045, 0.003), 0.001); s.caixa(CROMO, (0.17, y + hg * 0.75, 0.312 + av), (0.018, 0.018, 0.008), 0.003)
            if av:
                s.caixa(mat, (0, y, 0.15 + av / 2), (0.42, hg - 0.08, 0.01 + av), 0.003); s.caixa("folhas", (0, y + 0.05, 0.17 + av / 2), (0.36, hg - 0.05, av - 0.03), 0.004)


def armario(s, w=0.9, h=1.9, d=0.42, mat="liso#c9ccd0~.42*.2", x=0, z=0, ry=0.0, portas=2, puxador=CROMO, frente=None, vent=True):
    """Armário fechado de duas portas."""
    with s.em(x, 0, z, ry):
        s.caixa(mat, (0, 0.05, 0), (w, h - 0.05, d), 0.008); s.caixa(PRETO, (0, 0, 0), (w - 0.04, 0.05, d - 0.04), 0.002); lp = (w - 0.02) / portas
        for i in range(portas):
            xp = -w / 2 + 0.01 + lp * (i + 0.5); s.caixa(frente or mat, (xp, 0.07, d / 2 + 0.006), (lp - 0.008, h - 0.09, 0.016), 0.005); q = 1 if i < portas / 2 else -1; s.caixa(puxador, (xp + q * (lp / 2 - 0.05), h * 0.48, d / 2 + 0.03), (0.014, 0.16, 0.02), 0.005)
            if vent:
                for k in range(4):
                    s.caixa("liso#5a6069~.6", (xp, h - 0.16 - k * 0.025, d / 2 + 0.0145), (lp * 0.42, 0.007, 0.002), 0.0005)


def caixa_arquivo(s, x, y, z, ry=0.0, cor="#2a5be0", rot="ARQUIVO", w=0.14, h=0.25, d=0.35):
    """Caixa-arquivo de plástico corrugado, deitada na prateleira com o rótulo para fora."""
    with s.em(x, y, z, ry):
        s.caixa(f"liso{cor}~.6", (0, 0, 0), (w - 0.004, h, d), 0.004, mapa=False)
        with s.em(0, h * 0.62, d / 2 + 0.0008):
            s.arte("cx_" + rot[:10], w * 0.78, h * 0.42, Q.rotulo(rot, True), ppm=300)


def caixa_papelao(s, x, y, z, w=0.45, h=0.35, d=0.35, ry=0.0, rot=None, aberta=False, cor=""):
    """Caixa de papelão com fita e etiqueta."""
    m = f"papelao{cor}"
    with s.em(x, y, z, ry):
        s.caixa(m, (0, 0, 0), (w, h, d), 0.004, sem="t" if aberta else "", mapa=False)
        if aberta:
            for q in (-1, 1):
                with s.em(0, h, q * d / 2, rx=q * 0.7):
                    s.caixa(m, (0, 0, q * d * 0.22), (w, 0.004, d * 0.44), 0.001)
                with s.em(q * w / 2, h, 0, rz=-q * 0.5):
                    s.caixa(m, (q * w * 0.18, 0, 0), (w * 0.36, 0.004, d), 0.001)
            s.caixa("folhas", (0, h * 0.4, 0), (w - 0.02, h * 0.5, d - 0.02), 0.002)
        else:
            s.caixa("liso#c9a56a~.3", (0, h, 0), (w * 0.998, 0.0015, 0.05), 0.0004, sem="b")
        if rot:
            with s.em(0, h * 0.55, d / 2 + 0.0012):
                s.arte("cx_" + rot[:10], min(0.22, w * 0.6), min(0.12, h * 0.42), Q.rotulo(rot, True), ppm=300)


# ───────────────────────── painéis ─────────────────────────
def mural(s, w=1.2, h=0.85, papeis_=(), moldura="carvalho", fundo="cortica", n=7):
    """Mural de cortiça com avisos presos (os primeiros são desenhos próprios; o resto, recados coloridos)."""
    s.caixa(fundo, (0, -h / 2, 0.012), (w, h, 0.02), 0.002)
    for q in (-1, 1):
        s.caixa(moldura, (0, q * (h / 2 + 0.02) - 0.02, 0.018), (w + 0.08, 0.04, 0.036), 0.008); s.caixa(moldura, (q * (w / 2 + 0.02), -h / 2, 0.018), (0.04, h, 0.036), 0.008)
    g = s.g
    for i, p in enumerate(papeis_):
        k, pw, ph, px, py, html = p
        with s.em(px, py, 0.0235, rz=float(g.uniform(-.06, .06))):
            s.arte(k, pw, ph, html, ppm=330); s.esfera(["liso#c8323c~.3", "liso#2a5be0~.3", "liso#3f8f5a~.3", "liso#e8b84a~.3"][i % 4], (0, ph / 2 - 0.015, 0.004), 0.009, 8)
    for i in range(n):
        px, py = float(g.uniform(-w / 2 + 0.08, w / 2 - 0.08)), float(g.uniform(-h / 2 + 0.08, h / 2 - 0.08))
        if any(abs(px - q[3]) < q[1] / 2 + 0.05 and abs(py - q[4]) < q[2] / 2 + 0.05 for q in papeis_):
            continue
        with s.em(px, py, 0.0232, rz=float(g.uniform(-.2, .2))):
            c = ["#fff3a8", "#ffd0d6", "#cfeaff", "#d8f3cf", "#fbfaf5"][i % 5]; s.quad(f"liso{c}~.9", (-0.04, -0.04, 0.004), (0.04, -0.04, 0.006), (0.04, 0.04, 0), (-0.04, 0.04, 0)); s.esfera("liso#c8323c~.3", (0, 0.032, 0.003), 0.008, 8)


def quadro_branco(s, chave, w, h, html, brilho=0.0):
    """Lousa branca com moldura de alumínio, calha e canetões."""
    with s.em(z=0.012):
        s.arte(chave, w, h, html, ppm=260, asp=0.22, brilho=brilho)
    for q in (-1, 1):
        s.caixa(ACO, (0, q * (h / 2 + 0.010) - 0.012, 0.012), (w + 0.045, 0.024, 0.024), 0.006); s.caixa(ACO, (q * (w / 2 + 0.010), -h / 2, 0.012), (0.024, h, 0.024), 0.006)
    s.caixa(ACO, (0, -h / 2 - 0.03, 0.045), (w * 0.6, 0.012, 0.07), 0.004)
    for i, c in enumerate(("#c8323c", "#2a5be0", "#17181c")):
        s.tubo(f"liso{c}~.4", [(-0.12 + i * 0.15, -h / 2 - 0.009, 0.045), (0.0 + i * 0.15, -h / 2 - 0.009, 0.045)], 0.009, 6)


def tv(s, chave, w, h, html, brilho=0.20, cor=PRETO, ppm=260, prof=0.05, asp=0.22):
    """Tela de parede com imagem acesa."""
    s.caixa(cor, (0, -h / 2 - 0.018, prof / 2 + 0.01), (w + 0.03, h + 0.036, prof), 0.008); s.caixa("liso#e5484d!.5", (w / 2 - 0.03, -h / 2 - 0.012, prof + 0.0105), (0.008, 0.004, 0.002), 0.0005)
    with s.em(z=prof + 0.0108):
        s.arte(chave, w, h, html, brilho=brilho, ppm=ppm, asp=asp)


def videowall(s, chave, w, h, html, nx=3, ny=2, brilho=0.20, ppm=210):
    """Parede de telas com emendas finas."""
    s.caixa(PRETO, (0, -h / 2 - 0.02, 0.05), (w + 0.05, h + 0.05, 0.10), 0.008)
    with s.em(z=0.1012):
        s.arte(chave, w, h, html, brilho=brilho, ppm=ppm, asp=0.25)
    for i in range(1, nx):
        s.caixa(PRETO, (-w / 2 + w * i / nx, -h / 2, 0.102), (0.010, h, 0.004), 0.001)
    for i in range(1, ny):
        s.caixa(PRETO, (0, -h / 2 + h * i / ny - 0.005, 0.102), (w, 0.010, 0.004), 0.001)


def relogio(s, r=0.17, hora=(10, 10), aro=GRAFITE):
    """Relógio de parede; a hora certa da repartição é sempre quase meio-dia."""
    s.torno(aro, (0, 0, 0.0), [(0, 0), (r, 0), (r + 0.012, 0.012), (r + 0.010, 0.04), (r - 0.006, 0.044), (r - 0.012, 0.03), (0, 0.03)], 28, "z")
    with s.em(z=0.0305):
        n = 28; a = np.arange(n) / n * TAU; q = r - 0.012; v = np.stack([q * np.cos(a), q * np.sin(a), np.zeros(n)], 1); s.artes.setdefault("relogio", dict(w=0.34, h=0.34, html=Q.RELOGIO, ppm=330)); s.peca("liso~.4", v, [list(range(n))], np.tile([0, 0, 1.0], (n, 1)), uv=np.stack([0.5 + 0.5 * np.cos(a), 0.5 - 0.5 * np.sin(a)], 1)); s.p[-1].update(cam=255, arte="relogio", cor=np.ones((n, 3)))
    h, m = hora
    for ang, comp, l, z in ((TAU * ((h % 12) + m / 60) / 12, r * 0.48, 0.012, 0.034), (TAU * m / 60, r * 0.72, 0.008, 0.037)):
        with s.em(0, 0, z, rz=-ang):
            s.caixa(PRETO, (0, -0.015, 0), (l, comp, 0.002), 0.0008)
    s.cil(PRETO, (0, 0, 0.031), 0.009, 0.009, seg=10, eixo="z")


# ───────────────────────── objetos de sala ─────────────────────────
def bandeira(s, x, z, tipo="brasil", ry=0.35, h=2.25, base=OURO):
    """Mastro de gabinete com a bandeira pendendo em pregas."""
    with s.em(x, 0, z, ry):
        s.torno(base, (0, 0, 0), [(0, 0), (0.15, 0), (0.15, 0.02), (0.05, 0.05), (0.03, 0.10), (0, 0.10)], 20); s.cil("mogno", (0, 0.05, 0), 0.016, h - 0.05, 0.014, 10); s.torno(base, (0, h, 0), [(0, 0), (0.022, 0), (0.012, 0.02), (0.030, 0.06), (0, 0.14)], 10)
        n, m = 26, 9; u = np.linspace(0, 1, n); P, UV = [], []
        for k in np.linspace(0, 1, m):                                         # de cima (preso no mastro) para baixo: abre e forma pregas
            ab = 0.10 + 0.34 * k ** 0.8; x_ = 0.016 + ab * u; z_ = 0.055 * np.sin(u * 4.5 * PI + 0.5 * k) * (0.35 + 0.65 * u) * (0.6 + 0.4 * k); y = h - 0.06 - 1.18 * k - 0.30 * u * (1 - 0.35 * k); P.append(np.stack([x_, y, z_], 1)); UV.append(np.stack([u, np.full(n, k)], 1))
        s.artes.setdefault("bandeira_" + tipo, dict(w=0.9, h=0.63, html=Q.BANDEIRAS[tipo], ppm=230)); P, UV = np.array(P)[::-1], np.array(UV)[::-1]
        for q in (1, -1):
            s.grade("liso~.85", P if q > 0 else P[:, ::-1], uv=UV if q > 0 else UV[:, ::-1], ang=70); k = len(s.p[-1]["v"]); s.p[-1].update(cam=255, arte="bandeira_" + tipo, cor=np.ones((k, 3)))


def bebedouro(s, x, z, ry=0.0):
    with s.em(x, 0, z, ry):
        s.caixa(GELO, (0, 0.02, 0), (0.32, 0.93, 0.32), 0.02); s.caixa(GRAFITE, (0, 0.62, 0.155), (0.24, 0.20, 0.02), 0.008); s.caixa("liso#c9ced4~.4", (0, 0.60, 0.19), (0.22, 0.02, 0.09), 0.005)
        for q, c in ((-0.05, "liso#2a5be0~.35"), (0.05, "liso#c8323c~.35")):
            s.cil(c, (q, 0.755, 0.175), 0.013, 0.035, seg=8)
        s.cil(GELO, (0, 0.95, 0), 0.09, 0.03, 0.07, 18); s.torno("liso#7fc3e6~.07", (0, 0.975, 0), [(0.045, 0), (0.05, 0.03), (0.13, 0.08), (0.135, 0.12), (0.130, 0.135), (0.135, 0.15), (0.135, 0.25), (0.130, 0.265), (0.135, 0.28), (0.13, 0.36), (0.06, 0.385), (0, 0.385)], 20)
        s.cil("liso#eef2f5~.6", (0.215, 0.75, 0.02), 0.036, 0.26, seg=12)


def cafeteira(s, x, y, z, ry=0.0):
    """Cafeteira elétrica com a jarra pela metade."""
    with s.em(x, y, z, ry):
        s.caixa(PRETO, (0, 0, 0), (0.21, 0.03, 0.25), 0.008); s.caixa(PRETO, (0, 0.03, -0.085), (0.21, 0.27, 0.08), 0.012); s.caixa(PRETO, (0, 0.25, 0.0), (0.21, 0.08, 0.25), 0.014); s.torno("liso#3a1c0e~.08", (0, 0.034, 0.03), [(0, 0), (0.06, 0), (0.073, 0.03), (0.07, 0.08), (0, 0.08)], 16); s.torno("liso#a9c2c9~.06", (0, 0.114, 0.03), [(0.07, 0), (0.062, 0.05), (0.052, 0.075), (0.055, 0.09), (0, 0.09)], 16); s.tubo(PRETO, [(0.066, 0.17, 0.03), (0.115, 0.17, 0.03), (0.115, 0.07, 0.03), (0.075, 0.06, 0.03)], 0.009, 6, 0.02); s.caixa("liso#e5484d!.5", (0.07, 0.275, 0.126), (0.02, 0.012, 0.004), 0.001)


def lixeira(s, x, z, cor=GRAFITE, papel=True, r=0.15, h=0.34):
    s.torno(cor, (x, 0, z), [(0, 0), (r * 0.8, 0), (r, h), (r + 0.008, h), (r + 0.008, h + 0.01), (r - 0.012, h + 0.01), (r * 0.8 - 0.004, 0.02), (0, 0.02)], 18)
    if papel:
        for i in range(5):
            s.esfera("liso#f3f0e8~.95", (x + (i % 3 - 1) * r * 0.42, h - 0.03 + (i % 2) * 0.035, z + (i // 3 - 0.4) * r * 0.6), 0.045, 7, raio=lambda a, hh, k=i: 1 + 0.18 * np.sin(a * 3 + k * 2 + hh * 60))


def cabideiro(s, x, z, mat="nogueira", paleto="tecido#3a3f4a"):
    s.torno(mat, (x, 0, z), [(0, 0), (0.17, 0), (0.17, 0.02), (0.04, 0.05), (0.022, 0.10), (0.020, 1.66), (0.034, 1.69), (0.02, 1.73), (0, 1.74)], 14)
    for i in range(6):
        a = i * TAU / 6; c, d = math.cos(a), math.sin(a); s.tubo(LATAO, [(x + c * 0.018, 1.60, z + d * 0.018), (x + c * 0.09, 1.57, z + d * 0.09), (x + c * 0.13, 1.64, z + d * 0.13)], 0.007, 6, 0.03)
    if paleto:
        with s.em(x + 0.10, 0.80, z + 0.03, ry=0.3):
            s.cortina(paleto, -0.20, 0.20, 0, 0.80, 2, 0.05, 1.0)


def ventilador_pe(s, x, z, ry=0.0):
    with s.em(x, 0, z, ry):
        s.torno(GRAFITE, (0, 0, 0), [(0, 0), (0.20, 0), (0.20, 0.02), (0.05, 0.05), (0, 0.05)], 20); s.cil(CROMO, (0, 0.04, 0), 0.014, 1.12, seg=8)
        with s.em(0, 1.20, 0.05, rx=-0.05):
            s.cil(GRAFITE, (0, 0, -0.14), 0.055, 0.12, 0.05, 14, "z")
            for r, z_ in ((0.215, 0.0), (0.215, 0.07), (0.15, 0.085), (0.08, 0.09), (0.15, -0.015)):
                a = np.linspace(0, TAU, 24, endpoint=False); s.tubo(CROMO, np.stack([r * np.cos(a), r * np.sin(a), np.full(24, z_)], 1), 0.0035, 4, fecha=True)
            for i in range(16):
                a = i * TAU / 16; c, d = math.cos(a), math.sin(a); s.tubo(CROMO, [(c * 0.03, d * 0.03, 0.092), (c * 0.15, d * 0.15, 0.085), (c * 0.217, d * 0.217, 0.05), (c * 0.217, d * 0.217, 0.0)], 0.0022, 4, tampa=False)
            for i in range(3):
                with s.em(0, 0, 0.03, rz=i * TAU / 3):
                    s.grade("liso#8fb7d9~.25", [[(-0.02, 0.03, 0.012), (0.03, 0.03, -0.012)], [(-0.05, 0.12, 0.022), (0.07, 0.11, -0.022)], [(-0.04, 0.19, 0.022), (0.05, 0.195, -0.018)]], dupla=True)
            s.cil(GRAFITE, (0, 0, 0.02), 0.03, 0.075, 0.02, 12, "z")


def vaso(s, tipo="ficus", x=0, z=0, e=1.0, ry=0.0, y=0, pote=None):
    """Planta de verdade (modelo CC0); `pote` põe um cachepô nas que vêm sem vaso."""
    alt = 0.0
    if tipo in ("pachira", "pachira_p", "calathea", "samambaia", "arbusto2"):
        r, alt = {"pachira": (0.23, 0.42), "pachira_p": (0.20, 0.38), "calathea": (0.15, 0.24), "samambaia": (0.17, 0.26), "arbusto2": (0.2, 0.3)}[tipo]; r *= e; alt *= e; s.torno(pote or "liso#e6e1d6~.35", (x, y, z), [(0, 0), (r * 0.72, 0), (r * 0.78, 0.01), (r, alt - 0.02), (r, alt), (r - 0.02, alt), (r - 0.025, alt - 0.05), (0, alt - 0.05)], 24); s.cil("terra#8a7a6a", (x, y + alt - 0.055, z), r - 0.022, 0.012, seg=16); alt -= 0.05
    s.modelo(tipo, x, y + alt, z, ry, e)


def mesinha_centro(s, x, z, w=1.1, d=0.6, h=0.40, mat="nogueira", tampo=None, ry=0.0):
    with s.em(x, 0, z, ry):
        s.caixa(tampo or mat, (0, h - 0.035, 0), (w, 0.035, d), 0.01); s.caixa(mat, (0, 0.12, 0), (w - 0.10, 0.02, d - 0.10), 0.006)
        for a in (-1, 1):
            for b in (-1, 1):
                s.caixa(mat, (a * (w / 2 - 0.05), 0, b * (d / 2 - 0.05)), (0.05, h - 0.035, 0.05), 0.008)


def camera_cupula(s, x, y, z):
    s.cil(BRANCO, (x, y, z), 0.05, 0.03, 0.055, 14); s.esfera("liso#15161a~.08", (x, y, z), 0.045, 12, de=-90, ate=0)


def fio(s, pts, cor=PRETO, r=0.004):
    s.tubo(cor, curva(pts, 14), r, 5, tampa=False)


# ───────────────────────── avisos, pintura de piso e conjuntos ─────────────────────────
def no_chao(s, chave, x, z, w, d, html, ry=0.0, y=0.0025, asp=0.5, ppm=200):
    """Pintura ou adesivo no piso, para ler da frente da sala."""
    with s.em(x, y, z, ry):
        with s.em(rx=-PI / 2):
            s.arte(chave, w, d, html, asp=asp, ppm=ppm)


def guia(s, pts, cor, larg=0.11):
    """Faixa pintada no piso, acompanhando um caminho reto [(x, z), …]."""
    m = f"liso{cor}~.4"
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        a, b, c, d = min(x0, x1) - larg / 2, max(x0, x1) + larg / 2, min(z0, z1) - larg / 2, max(z0, z1) + larg / 2; y = 0.002 if abs(x1 - x0) > abs(z1 - z0) else 0.0025; s.quad(m, (a, y, d), (b, y, d), (b, y, c), (a, y, c))


def cartaz(s, lado, x, y, w, h, chave, html, moldura=None):
    """Cartaz colado na parede (ou emoldurado)."""
    with s.parede(lado, x, y, 0.004):
        if moldura:
            quadro(s, chave, w, h, html, moldura, 0.025, 0.02)
        else:
            s.arte(chave, w, h, html, ppm=300, asp=0.7)


def ripado(s, x, w, h=2.55, mat="carvalho", passo=0.11, fundo=None, lado="N", friso=None):
    """Painel de ripas verticais na parede."""
    with s.parede(lado, x):
        s.caixa(fundo or "liso#3a2f26~.7", (0, 0.10, 0.008), (w, h - 0.10, 0.014), 0.002); n = round(w / passo)
        for i in range(n):
            s.caixa(mat, (-w / 2 + (i + 0.5) * w / n, 0.10, 0.032), (w / n * 0.62, h - 0.10, 0.034), 0.005, sem="a", mapa=False)
        if friso:
            s.caixa(friso, (0, h, 0.03), (w + 0.03, 0.025, 0.06), 0.005)


def pedestal(s, x, z, h=0.86, w=0.44, mat="nogueira", metal=OURO, y=0.0):
    """Base para troféu, busto ou coroa."""
    s.caixa(mat, (x, y, z), (w * 1.14, 0.07, w * 1.14), 0.01); s.caixa(mat, (x, y + 0.07, z), (w * 0.88, h - 0.14, w * 0.88), 0.01, mapa=False); s.caixa(metal, (x, y + h - 0.082, z), (w * 0.92, 0.014, w * 0.92), 0.003); s.caixa(mat, (x, y + h - 0.07, z), (w * 1.1, 0.07, w * 1.1), 0.012)


def fita_inaugural(s, x, z, w=1.7, ry=0.0, cor="liso#c8323c~.35", tesoura=True):
    """Fita entre dois postes dourados, com laço e a tesoura cerimonial na almofada."""
    with s.em(x, 0, z, ry):
        for q in (-1, 1):
            s.torno(OURO, (q * w / 2, 0, 0), [(0, 0), (0.15, 0), (0.15, 0.015), (0.05, 0.04), (0.02, 0.07), (0.017, 0.90), (0.035, 0.92), (0.04, 0.95), (0.02, 0.985), (0, 0.99)], 18)
        s.tubo(cor, curva([(-w / 2, 0.88, 0), (-w * 0.25, 0.80, 0), (0, 0.775, 0), (w * 0.25, 0.80, 0), (w / 2, 0.88, 0)], 14), 0.026, 6)
        for q in (-1, 1):
            s.almofada(cor, (q * 0.13, 0.70, 0.035), (0.23, 0.15, 0.07), (0.5, 0.6), 14, 6); s.tubo(cor, [(q * 0.03, 0.76, 0.05), (q * 0.09, 0.60, 0.06), (q * 0.07, 0.47, 0.05)], [0.022, 0.026, 0.012], 5)
        s.esfera(cor, (0, 0.775, 0.045), 0.045, 10)
    if tesoura:
        with s.em(x, 0, z, ry):
            pedestal(s, 0.0, 0.62, 0.62, 0.36); s.almofada("tecido#7a1f2e", (0, 0.62, 0.62), (0.34, 0.09, 0.34), (0.3, 0.6), 16, 6)
            for q in (-1, 1):
                with s.em(0, 0.715, 0.62, q * 0.16 + 0.5):
                    s.caixa("escovado#e8d9b0~.2", (0.0, 0, -0.10), (0.022, 0.006, 0.20), 0.002); s.tubo(OURO, [(q * -0.012 + 0.04 * math.cos(a), 0.004, 0.055 + 0.045 * math.sin(a)) for a in np.linspace(0, TAU, 13)[:-1]], 0.007, 6, fecha=True)


def cafe(s, x, z, ry=0.0, w=1.5, mat="carvalho", tampo="marmore", placa_=None, y=0.0):
    """Aparador do café: máquina, garrafa, xícaras e o aviso."""
    armario(s, w, 0.88, 0.46, mat, x=x, z=z, ry=ry, portas=max(2, round(w / 0.5)), vent=False)
    with s.em(x, 0.88, z, ry):
        s.caixa(tampo, (0, 0, 0.01), (w + 0.05, 0.03, 0.50), 0.006); cafeteira(s, -w * 0.28, 0.03, -0.02); s.modelo("garrafa_termica", w * 0.02, 0.03, -0.06, 0.4, 1.0)
        for i in range(4):
            xicara(s, w * 0.14 + (i % 2) * 0.11, 0.03, 0.06 + (i // 2) * 0.11 - 0.06, cafe=i != 2)
        s.torno("liso#8a5a2a~.6", (w * 0.38, 0.03, -0.03), [(0, 0), (0.09, 0), (0.13, 0.05), (0.125, 0.052), (0.085, 0.01), (0, 0.01)], 16)
        for i in range(6):
            s.torno("liso#c9924a~.7", (w * 0.38 + 0.05 * math.cos(i * 1.2), 0.05 + 0.014 * (i % 2), -0.03 + 0.05 * math.sin(i * 1.2)), [(0, 0), (0.028, 0.004), (0.028, 0.014), (0, 0.018)], 10)


def rack(s, x, z, ry=0.0, h=1.95):
    """Armário de servidores com luzes."""
    with s.em(x, 0, z, ry):
        s.caixa("liso#16181d~.4", (0, 0, 0), (0.62, h, 0.62), 0.012); n = int((h - 0.2) / 0.11)
        for k in range(n):
            y = 0.10 + k * 0.11; s.caixa("liso#2b2f38~.35*.3", (0, y, 0.312), (0.54, 0.095, 0.012), 0.003)
            for i in range(5):
                s.caixa(("liso#4dff9a!.5", "liso#ffb03a!.5", "liso#4aa3ff!.5")[(i * k + i) % 3], (-0.22 + i * 0.035, y + 0.055, 0.3195), (0.012, 0.012, 0.003), 0.001)
            s.caixa("liso#0b0c0f~.7", (0.12, y + 0.02, 0.319), (0.24, 0.05, 0.003), 0.001)


def maquete(s, x, z, ry=0.0, w=1.9, d=1.05, blocos=(), placa_=None, base="nogueira", chao="grama", h=0.80, vidro=True, arvores=10, extra=None):
    """Mesa com maquete. `blocos`: [(x, z, largura, altura, fundo, cor)]; `extra(s, y)` acrescenta detalhes sobre o terreno."""
    with s.em(x, 0, z, ry):
        s.caixa(base, (0, 0, 0), (w - 0.10, h - 0.04, d - 0.10), 0.012); s.caixa(base, (0, h - 0.04, 0), (w, 0.05, d), 0.012); y = h + 0.012; s.caixa(chao, (0, y, 0), (w - 0.08, 0.02, d - 0.08), 0.004, mapa=False); y += 0.02; g = np.random.default_rng(5)
        for bx, bz, bw, bh, bd, cor in blocos:
            s.caixa(f"liso{cor}~.45", (bx, y, bz), (bw, bh, bd), 0.004, mapa=False)
            for k in range(max(1, int(bh / 0.055))):
                s.caixa("liso#4f7f94~.12", (bx, y + 0.022 + k * 0.055, bz + bd / 2), (bw * 0.9, 0.026, 0.004), 0.001); s.caixa("liso#4f7f94~.12", (bx + bw / 2, y + 0.022 + k * 0.055, bz), (0.004, 0.026, bd * 0.86), 0.001)
        for i in range(arvores):
            a = i * 2.4; px, pz = (w / 2 - 0.11) * math.cos(a) * (0.86 + 0.14 * g.random()), (d / 2 - 0.10) * math.sin(a) * (0.9 + 0.1 * g.random())
            if all(abs(px - b[0]) > b[2] / 2 + 0.05 or abs(pz - b[1]) > b[4] / 2 + 0.05 for b in blocos):
                s.cil("nogueira", (px, y, pz), 0.006, 0.05, seg=6, oco=False); s.esfera("grama#b8e08a", (px, y + 0.075, pz), 0.036 + 0.010 * g.random(), 8)
        if extra:
            extra(s, y)
        if placa_:
            with s.em(0, h * 0.52, d / 2 - 0.045):
                s.arte(placa_[0], w * 0.62, 0.20, placa_[1], ppm=300)
        if vidro:
            for q in (-1, 1):
                for r in (-1, 1):
                    s.caixa(CROMO, (q * (w / 2 - 0.02), h + 0.01, r * (d / 2 - 0.02)), (0.014, 0.46, 0.014), 0.002)
                s.caixa(CROMO, (0, h + 0.465, q * (d / 2 - 0.02)), (w - 0.03, 0.014, 0.014), 0.002); s.caixa(CROMO, (q * (w / 2 - 0.02), h + 0.465, 0), (0.014, 0.014, d - 0.03), 0.002)


def bandeirinhas_mesa(s, x, y, z, tipos, ry=0.0, passo=0.085):
    """Base de madeira com uma fileira de bandeirinhas."""
    with s.em(x, y, z, ry):
        n = len(tipos); s.caixa("nogueira", (0, 0, 0), (n * passo + 0.05, 0.025, 0.07), 0.006)
        for i, t in enumerate(tipos):
            px = (i - (n - 1) / 2) * passo; s.tubo(OURO, [(px, 0.02, 0), (px, 0.27, 0)], 0.0028, 5)
            with s.em(px + 0.036, 0.225, 0.0, 0.25):
                s.arte("bm_" + t, 0.075, 0.053, Q.BANDEIRAS[t], ppm=600, dupla=True)


def mesa_redonda(s, x, z, r=0.85, h=0.75, mat="nogueira", metal=OURO):
    """Mesa redonda de reunião com coluna torneada. O tampo usa o mapa de luz: nos vértices, a sombra do que está em cima correria em raios do centro para a borda."""
    s.torno(mat, (x, h - 0.045, z), [(0, 0), (r - 0.05, 0), (r - 0.01, 0.012), (r, 0.026), (r - 0.012, 0.045)], 44); s.torno(mat, (x, h, z), [(r - 0.012, 0), (0, 0)], 44, mapa=True); s.torno(mat, (x, 0, z), [(0, 0), (r * 0.52, 0), (r * 0.52, 0.03), (r * 0.40, 0.055), (0.10, 0.10), (0.075, 0.20), (0.095, 0.40), (0.075, 0.56), (0.13, 0.66), (r * 0.42, h - 0.045)], 28); s.torno(metal, (x, 0.098, z), [(0.102, 0), (0.108, 0.010), (0.102, 0.020)], 28)


def lupa(s, x, y, z, ry=0.0, r=0.055):
    with s.em(x, y, z, ry):
        a = np.linspace(0, TAU, 26, endpoint=False); s.tubo(OURO, np.stack([r * np.cos(a), np.full(26, 0.012), r * np.sin(a)], 1), 0.006, 6, fecha=True); s.torno("liso#cfe6ee~.05", (0, 0.009, 0), [(0, 0), (r * 0.9, 0), (r * 0.7, 0.006), (0, 0.009)], 24); s.tubo(PRETO, [(0, 0.012, r + 0.004), (0, 0.012, r + 0.11)], [0.008, 0.011], 8)


def investigacao(s, w, h, itens, fios, moldura="nogueira"):
    """Quadro de cortiça com fotos e notas ligadas por barbante vermelho. `itens`: [(chave, w, h, x, y, giro, html)]; `fios`: pares de índices."""
    s.caixa(moldura, (0, -h / 2 - 0.045, 0.016), (w + 0.09, h + 0.09, 0.032), 0.010); s.caixa("cortica", (0, -h / 2, 0.030), (w, h, 0.010), 0.002); P = []
    for k, (chave, pw, ph, px, py, g, html) in enumerate(itens):
        with s.em(px, py, 0.0385 + 0.0012 * (k % 3), rz=g):
            s.arte(chave, pw, ph, html, ppm=330, asp=0.7)
        cx, cy = px - math.sin(g) * ph * 0.42, py + math.cos(g) * ph * 0.42; P.append((cx, cy)); s.esfera("liso#e2323c~.3", (cx, cy, 0.056), 0.013, 8)
    for a, b in fios:
        (x0, y0), (x1, y1) = P[a], P[b]; s.tubo("liso#d3202c~.6", [(x0, y0, 0.056), ((x0 + x1) / 2, (y0 + y1) / 2 - 0.03, 0.062), (x1, y1, 0.056)], 0.0045, 5, tampa=False)
