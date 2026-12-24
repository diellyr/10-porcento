"""Materiais compartilhados por todas as salas: 30 camadas que se repetem lado a lado, em duas folhas.

    python -I tools/blender/salas/texturas.py <pasta de downloads> public/jogo/3d/salas

  texturas-cor.webp     cor, 512 × 512 por camada (6 por linha)
  texturas-relevo.webp  para cada camada, três quadros cinza de 256 × 256: inclinação x, inclinação y e aspereza (9 por linha)
  texturas.json         cor média de cada camada (o Cycles usa na luz rebatida)

Fontes: Poly Haven e ambientCG, as duas CC0 (ver tools/blender/base/LICENCA.md). As camadas marcadas "neutra" perdem a cor própria: quem dá
a cor é a tinta de cada peça. Cinco são desenhadas aqui: liso, calçada portuguesa, folhas de papel, tapete e ramo (cacho de folhas de árvore; o
preto em volta das folhas é recortado pelo jogo).
"""
import io
import json
import math
import sys
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image

# nome: (fonte, id, neutra?, gira 90° (o veio da madeira corre em u), brilho, força do relevo)
CAMADAS = [
    ("liso", None, None, 1, 0, 1, 1), ("parede", "ph", "painted_plaster_wall", 1, 0, 1, 0.8), ("concreto", "ph", "brushed_concrete", 1, 0, 1, 1), ("carvalho", "ph", "oak_veneer_01", 0, 1, 1.12, 1),
    ("nogueira", "ph", "walnut_veneer", 0, 1, 1.0, 1), ("mogno", "ph", "rosewood_veneer1", 0, 1, 0.92, 1), ("tabua", "ph", "wood_floor", 0, 1, 1.0, 1), ("espinha", "ph", "herringbone_parquet", 0, 0, 1.0, 1),
    ("granilite", "acg", "Terrazzo005", 0, 0, 0.92, 0.4), ("porcelanato", "acg", "Tiles107", 1, 0, 1, 0.7), ("azulejo", "acg", "Tiles133A", 1, 0, 1, 0.8), ("carpete", "acg", "Carpet012", 1, 0, 1, 1),
    ("tecido", "acg", "Fabric061", 1, 0, 1, 1), ("couro", "acg", "Leather037", 1, 0, 1, 1), ("escovado", "acg", "Metal009", 1, 0, 1, 1), ("papelao", "acg", "Cardboard004", 0, 0, 0.9, 1),
    ("marmore", "acg", "Marble012", 0, 0, 0.95, 0.3), ("marmore_preto", "acg", "Marble016", 0, 0, 1.25, 0.3), ("tijolo", "ph", "red_brick_03", 0, 0, 1.25, 1), ("asfalto", "ph", "clean_asphalt", 1, 0, 1, 1),
    ("calcada", None, None, 0, 0, 1, 1), ("grama", "acg", "Grass004", 0, 0, 1.25, 1), ("terra", "ph", "red_laterite_soil_stones", 0, 0, 1.7, 1), ("osb", "ph", "oriented_strand_board", 0, 0, 1.1, 1),
    ("cortica", "acg", "Cork004", 0, 0, 0.9, 1), ("folhas", None, None, 0, 0, 1, 1), ("tapete", None, None, 0, 0, 1, 1), ("xadrez", "acg", "Tiles074", 0, 0, 1.0, 0.3), ("pedra", "acg", "PavingStones136", 1, 0, 1, 1),
    ("ramo", None, None, 1, 0, 1, 1),
]
# acerto de tom: (contraste, cor média desejada em luz linear)
TOM = {"parede": (0.34, None), "concreto": (0.8, None), "nogueira": (0.95, (0.150, 0.070, 0.036)), "mogno": (0.9, (0.155, 0.040, 0.018)), "carvalho": (0.85, (0.420, 0.262, 0.135)), "espinha": (0.8, (0.262, 0.138, 0.062)), "marmore": (0.75, (0.70, 0.69, 0.675)), "porcelanato": (0.7, None), "granilite": (0.9, (0.60, 0.575, 0.545)), "terra": (0.9, (0.25, 0.115, 0.065))}
N, R = 512, 256
UA = {"User-Agent": "salas-3d/1.0"}
lin = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
srgb = lambda c: np.where(c <= 0.0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - 0.055)


def baixar(url, arq):
    if not arq.exists():
        arq.parent.mkdir(parents=True, exist_ok=True); arq.write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read())
    return arq


def fonte(d, tipo, nome):
    """Cor, normal (OpenGL) e aspereza em 1K."""
    p = d / nome
    if tipo == "ph":
        j = json.loads(baixar(f"https://api.polyhaven.com/files/{nome}", p / "arquivos.json").read_text()); r = []
        for chave in ("Diffuse", "nor_gl", "Rough"):
            u = j[chave]["1k"]["jpg"]["url"]; r.append(Image.open(baixar(u, p / u.split("/")[-1])))
        return r
    z = zipfile.ZipFile(io.BytesIO(baixar(f"https://ambientcg.com/get?file={nome}_1K-JPG.zip", p / "1k.zip").read_bytes())); r = []
    for chave in ("Color", "NormalGL", "Roughness"):
        a = [n for n in z.namelist() if n.endswith(f"_{chave}.jpg")]; r.append(Image.open(io.BytesIO(z.read(a[0]))) if a else None)
    return r


def matriz(im, n, canais="RGB"):
    return np.asarray(im.convert(canais).resize((n, n), Image.LANCZOS), np.float32) / 255


def ruido(n, beta, seed):
    g = np.random.default_rng(seed); fy, fx = np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(n)[None]; f = np.hypot(fx, fy); f[0, 0] = 1; a = f ** (-beta / 2); a[0, 0] = 0
    z = np.fft.irfft2(a * np.exp(2j * math.pi * g.random(f.shape)), (n, n)); return (z - z.mean()) / z.std()


def inclinacao(h, forca):
    """Altura → (nx, ny) de uma superfície que se repete."""
    dx, dy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * forca, (np.roll(h, 1, 0) - np.roll(h, -1, 0)) * forca; k = 1 / np.sqrt(dx * dx + dy * dy + 1); return -dx * k, -dy * k


def ramo(n, semente=5):
    """Cacho de folhas visto de cima: tom de cada ponto (0 fora das folhas) e altura."""
    from PIL import ImageDraw, ImageFilter
    g = np.random.default_rng(semente); L = n * 3; tom, alt = Image.new("L", (L, L)), Image.new("L", (L, L)); d, h = ImageDraw.Draw(tom), ImageDraw.Draw(alt); t = np.linspace(0, 1, 18); larg = np.sin(np.pi * t ** 0.82) ** 0.85; folhas = []
    for anel, (k, raio, comp) in enumerate(((13, 0.250, 0.235), (12, 0.165, 0.245), (8, 0.080, 0.235), (5, 0.0, 0.185))):     # quatro coroas: as de fora primeiro
        for i in range(k):
            a = (i + g.uniform(-0.22, 0.22)) / k * 2 * math.pi + anel * 0.4; folhas.append((a, raio * g.uniform(0.86, 1.10), comp * g.uniform(0.86, 1.08), 0.255 + 0.02 * anel + g.uniform(-0.05, 0.05), g.uniform(-0.45, 0.45), anel))
    for a, r, c, w, torce, anel in folhas:
        e, q = np.array([math.cos(a), math.sin(a)]), np.array([math.cos(a + torce), math.sin(a + torce)]); lado = np.array([-q[1], q[0]]); eixo = 0.5 + e * r + np.outer(t * c, q); base = 0.74 + 0.05 * anel + g.uniform(-0.11, 0.11)
        for s_, claro in ((1, 1.0), (-1, 0.86)):                                    # as duas metades da folha pegam luz diferente
            p = np.concatenate([eixo, (eixo + lado * (larg * c * w * s_)[:, None])[::-1]]) * L
            d.polygon([tuple(x) for x in p], fill=int(255 * min(1, base * claro))); h.polygon([tuple(x) for x in p], fill=int(60 + 40 * anel + (25 if s_ > 0 else 0)))
        d.line([tuple(x * L) for x in eixo[:-2]], fill=int(255 * min(1, base * 1.10)), width=max(1, L // 420))
        borda = np.concatenate([eixo + lado * (larg * c * w)[:, None], (eixo - lado * (larg * c * w)[:, None])[::-1]]) * L; d.line([tuple(x) for x in (*borda, borda[0])], fill=int(255 * base * 0.62), width=max(1, L // 380))
    f = lambda im, r=0: np.asarray((im.filter(ImageFilter.GaussianBlur(r)) if r else im).resize((n, n), Image.LANCZOS), np.float32) / 255; return np.clip(f(tom), 0, 1), f(alt, L / 260)


def desenhada(nome):
    """(cor linear N×N×3, altura R×R, força, aspereza R×R)"""
    if nome == "liso":
        v = 0.8 * (1 + 0.012 * ruido(N, 1.2, 1)); return np.repeat(v[..., None], 3, 2), ruido(R, 1.0, 2), 0.012, np.full((R, R), 0.5) + 0.03 * ruido(R, 1.8, 3)
    if nome == "ramo":
        v, _ = ramo(N); return np.repeat(lin(v)[..., None], 3, 2), ramo(R)[1], 2.2, np.full((R, R), 0.5)
    if nome == "folhas":                                                       # borda de uma pilha de papel: linhas finas ao longo de u
        g = np.random.default_rng(4); l = 0.78 + 0.16 * g.random(N); l[g.random(N) < 0.12] *= 0.72; v = np.repeat(l[:, None], N, 1) * (1 + 0.02 * ruido(N, 1.0, 5))
        cor = v[..., None] * np.array([1.0, 0.975, 0.92]); a = np.asarray(Image.fromarray(np.float32(v)).resize((R, R), Image.BOX)); return cor, a, 1.4, np.full((R, R), 0.9)
    if nome == "calcada":                                                      # calçada portuguesa: pedrinhas em ondas pretas e brancas
        from scipy.spatial import cKDTree
        g = np.random.default_rng(8); m = 34; c = (np.stack(np.meshgrid(np.arange(m), np.arange(m)), -1).reshape(-1, 2) + 0.5 + (g.random((m * m, 2)) - 0.5) * 0.5) / m
        todos = np.concatenate([c + (i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)]); ids = np.tile(np.arange(m * m), 9); t = cKDTree(todos)
        def desenho(n):
            y, x = (np.mgrid[0:n, 0:n] + 0.5) / n; d, k = t.query(np.stack([x, y], -1).reshape(-1, 2), 2); junta = np.clip((d[:, 1] - d[:, 0]).reshape(n, n) * m / 0.16, 0, 1); return junta, ids[k[:, 0]].reshape(n, n)
        junta, qual = desenho(N); onda = np.sin(2 * math.pi * (c[:, 1] * 2 + 0.17 * np.sin(2 * math.pi * c[:, 0] * 1))) > 0
        tom = np.where(onda, 0.055, 0.62) * (0.82 + 0.36 * g.random(m * m)); cor = (tom[qual] * junta + 0.10 * (1 - junta))[..., None] * np.array([1, 0.98, 0.94]); jr, qr = desenho(R); return cor, np.sqrt(jr) + 0.25 * (g.random(m * m))[qr], 1.6, 0.86 - 0.22 * jr
    # tapete: um quarto do desenho (a peça espelha nos dois sentidos; a ponta de fora é o canto 0,0): barra, campo miúdo e medalhão
    y, x = (np.mgrid[0:N, 0:N] + 0.5) / N; C = lambda h: lin(np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])); campo, vinho, ouro, creme, azul, verde = map(C, ("#6f1c20", "#43101a", "#a98548", "#cdb98f", "#1c2a48", "#3b4a35")); k = lambda a, s=70: np.clip(a * s, 0, 1)[..., None]; mis = lambda a, b, t: a + (b - a) * t
    flor = lambda px, py, r, p=8, f=0.22: r * (1 + f * np.cos(p * np.arctan2(py, px))) - np.hypot(px, py); rep = lambda v, q: (v / q + 0.5) % 1 * q - q / 2; q = 0.084; cor = np.broadcast_to(campo, (N, N, 3)).copy()
    for dx, r1, c1, c2 in ((0, 0.021, ouro, vinho), (0.5, 0.017, creme, azul)):                                                     # florzinhas alternadas, ligadas por uma treliça fina
        u, v = rep(x + dx * q, q), rep(y + dx * q, q); cor = mis(cor, c1, 0.72 * k(flor(u, v, r1))); cor = mis(cor, c2, 0.9 * k(flor(u, v, r1 * 0.45, 4)))
    cor = mis(cor, vinho, 0.75 * k(0.0035 - np.abs(rep(x + y, q)) * 0.7)); cor = mis(cor, vinho, 0.75 * k(0.0035 - np.abs(rep(x - y, q)) * 0.7))
    an = np.arctan2(1 - y, 1 - x); r = np.hypot((1 - x) * 1.12, 1 - y); lob = 1 + 0.045 * np.abs(np.cos(an * 8)) ** 0.6
    for lim, c in ((0.44, ouro), (0.432, azul), (0.35, creme), (0.342, vinho), (0.235, ouro), (0.228, azul), (0.12, creme), (0.113, campo)):
        cor = mis(cor, c, k(lim * lob - r, 160))
    for raio, n, tam, c in ((0.392, 24, 0.020, ouro), (0.288, 16, 0.024, creme), (0.175, 12, 0.020, ouro), (0.058, 8, 0.018, ouro)):                    # coroas de flores no medalhão
        a = rep(an, 2 * math.pi / n); cor = mis(cor, c, 0.85 * k(flor(r / lob * np.cos(a) - raio, r / lob * np.sin(a), tam, 6)))
    b = np.minimum(x, y); ao = np.where(x < y, y, x)
    for lim, c in ((0.205, creme), (0.199, vinho), (0.186, ouro), (0.181, azul), (0.062, ouro), (0.057, vinho), (0.022, creme), (0.016, vinho)):
        cor = mis(cor, c, k(lim - b, 200))
    f = ((b > 0.066) & (b < 0.178))[..., None]; onda = 0.121 + 0.026 * np.sin(ao * 2 * math.pi / 0.168); cor = np.where(f, mis(cor, verde, 0.9 * k(0.0045 - np.abs(b - onda) * 0.8)), cor)
    for d, c, s in ((0, ouro, 0.026), (0.5, creme, 0.021)):
        u = rep(ao + d * 0.168 / 1, 0.168); w = b - (0.121 + (0.012 if d == 0 else -0.012)); cor = np.where(f, mis(cor, c, 0.9 * k(flor(u, w, s, 8, 0.25))), cor); cor = np.where(f, mis(cor, campo, k(flor(u, w, s * 0.42, 5))), cor)
    trama = 0.90 + 0.10 * np.sin(np.arange(N) * math.pi * 0.5)[None, :] * np.sin(np.arange(N) * math.pi * 0.5)[:, None]; cor = cor * trama[..., None] * (1 + 0.07 * ruido(N, 0.9, 11))[..., None] * (1 + 0.05 * ruido(N, 2.0, 13))[..., None]; return cor, ruido(R, 0.2, 12), 0.10, np.full((R, R), 0.95)


def main(baixados, saida):
    baixados, saida = Path(baixados), Path(saida); nc = len(CAMADAS); cols = 6; folha = np.zeros((-(-nc // cols) * N, cols * N, 3), np.float32); cr = 9; rel = np.zeros((-(-nc * 3 // cr) * R, cr * R), np.float32); medias = {}
    for i, (nome, tipo, ident, neutra, gira, brilho, forca) in enumerate(CAMADAS):
        if tipo is None:
            cor, h, f, asp = desenhada(nome); nx, ny = inclinacao(h, f)
        else:
            c, nm, r = fonte(baixados, tipo, ident)
            if gira:
                c, nm, r = (x.transpose(Image.ROTATE_90) if x is not None else None for x in (c, nm, r))
            cor = lin(matriz(c, N)); n = matriz(nm, R) * 2 - 1; nx, ny = n[..., 0] * forca, n[..., 1] * forca
            if gira:                                                           # girar a imagem gira também o vetor: (x, y) → (−y, x)
                nx, ny = -ny, nx
            asp = matriz(r, R, "L") if r is not None else np.full((R, R), 0.5, np.float32)
            if neutra:                                                         # só a variação de tom, com média 0,8
                lum = cor @ np.array([0.2126, 0.7152, 0.0722]); cor = cor / np.maximum(cor.mean((0, 1)), 1e-4); cinza = (lum / lum.mean())[..., None]; cor = 0.8 * (cinza * 0.75 + cor * 0.25)
        if nome == "ramo":                                                         # a média é só das folhas: 0,8, como nas outras neutras
            cheio = cor[..., 0] > 0.12; cor = cor * (0.8 / cor[cheio].mean())
        cont, alvo = TOM.get(nome, (1, None)); m = cor.mean((0, 1)); cor = m + (cor - m) * cont; cor = cor * (np.array(alvo) / m if alvo else brilho); asp = np.clip(asp * 0.5 / max(float(asp.mean()), 1e-3), 0, 1)          # aspereza média 0,5: quem manda é o vértice
        cor = np.clip(cor, 0, 1); y, x = divmod(i, cols); folha[y * N:(y + 1) * N, x * N:(x + 1) * N] = srgb(cor); medias[nome] = [round(float(v), 4) for v in (cor[cheio].mean(0) if nome == "ramo" else cor.mean((0, 1)))]
        for k, q in enumerate((nx * 0.5 + 0.5, ny * 0.5 + 0.5, asp)):
            y, x = divmod(i * 3 + k, cr); rel[y * R:(y + 1) * R, x * R:(x + 1) * R] = q
        print(nome, medias[nome], "aspereza", round(float(asp.mean()), 2), flush=True)
    saida.mkdir(parents=True, exist_ok=True); im = Image.fromarray(np.uint8(np.clip(folha, 0, 1) * 255 + 0.5)); im.save(saida / "texturas-cor.webp", quality=80, method=6); im.reduce(2).save(saida / "texturas-cor-p.webp", quality=80, method=6)          # a pequena é a do celular
    Image.fromarray(np.uint8(np.clip(rel, 0, 1) * 255 + 0.5)).convert("RGB").save(saida / "texturas-relevo.webp", quality=78, method=6)
    (Path(__file__).parent / "texturas.json").write_text(json.dumps({k: v for k, v in medias.items()}, separators=(",", ":")) + "\n"); print({p.name: f"{p.stat().st_size / 1024:.0f} KB" for p in saida.glob("texturas-*")})


if __name__ == "__main__":
    main(*sys.argv[1:3])
