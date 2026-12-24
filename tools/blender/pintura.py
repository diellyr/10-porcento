"""Texturas dos personagens: pele estilizada, olhos e tecidos. Tudo em numpy/Pillow, a partir de mapas CC0.

A pele é pintada com a posição 3D de cada ponto do rosto (na malha neutra), então o mesmo corado de bochecha,
nariz, orelha ou barba por fazer serve para qualquer personagem.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.interpolate import LinearNDInterpolator
from scipy.ndimage import gaussian_filter, label


def hexrgb(h):
    h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float) / 255


def abrir(arq, lado=None, modo="RGB"):
    im = Image.open(arq).convert(modo)
    if lado and im.width != lado:
        im = im.resize((lado, lado), Image.LANCZOS)
    return np.asarray(im, np.float32) / 255


def salvar(a, arq, q=88):
    im = Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + 0.5))
    im.save(arq, quality=q, subsampling=0) if str(arq).endswith(".jpg") else im.save(arq, optimize=True)
    return str(arq)


def cartas(faces_uv):
    """Ilhas de UV: índice da ilha de cada face."""
    pai = {}

    def r(x):
        while pai[x] != x:
            pai[x] = pai[pai[x]]; x = pai[x]
        return x
    for f in faces_uv:
        for t in f:
            pai.setdefault(t, t)
        a = r(f[0])
        for t in f[1:]:
            pai[r(t)] = a
    ids = {}; return np.array([ids.setdefault(r(f[0]), len(ids)) for f in faces_uv])


def atlas(img, vt, faces_uv, lado, escala_ilha, folga=6):
    """Recorta só as ilhas visíveis e as arruma num quadrado `lado`; devolve (imagem, novo vt)."""
    H, W = img.shape[:2]; ilha = cartas(faces_uv); itens = []
    for k in range(ilha.max() + 1):
        ts = np.unique(np.concatenate([np.asarray(f) for f, i in zip(faces_uv, ilha) if i == k])); u = vt[ts]
        lo, hi = u.min(0), u.max(0); itens.append([k, ts, lo, hi, escala_ilha(ts, lo, hi)])
    fator = 1.0
    while True:                                                   # reduz tudo junto até caber
        pos, x, y, linha, ok = {}, folga, folga, 0, True
        for it in sorted(itens, key=lambda t: -(t[3][1] - t[2][1]) * t[4]):
            w, h = ((it[3] - it[2]) * [W, H] * it[4] * fator).astype(int) + 1
            if x + w + folga > lado:
                x, y, linha = folga, y + linha + folga * 2, 0
            if x + w + folga > lado or y + h + folga > lado:
                ok = False; break
            pos[it[0]] = (x, y, w, h); x += w + folga * 2; linha = max(linha, h)
        if ok:
            break
        fator *= 0.97
    fundo = img.reshape(-1, 3).mean(0) if img.ndim == 3 else img.mean()
    out = np.ones((lado, lado, 3), np.float32) * fundo; novo = vt.copy()
    for k, ts, lo, hi, e in itens:
        x, y, w, h = pos[k]; e2 = np.array([w, h]) / np.maximum((hi - lo) * [W, H], 1e-6)
        m = folga / e2; x0, x1 = lo[0] * W - m[0], hi[0] * W + m[0]; y0, y1 = (1 - hi[1]) * H - m[1], (1 - lo[1]) * H + m[1]
        rec = Image.fromarray(np.uint8(np.clip(img, 0, 1) * 255)).resize((w + 2 * folga, h + 2 * folga), Image.LANCZOS, box=(max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)))
        out[y - folga:y + h + folga, x - folga:x + w + folga] = np.asarray(rec, np.float32) / 255
        novo[ts, 0] = (x + (vt[ts, 0] - lo[0]) * W * e2[0]) / lado
        novo[ts, 1] = 1 - (y + (hi[1] - vt[ts, 1]) * H * e2[1]) / lado
    return out, novo


def mapa_pos(vt, faces, faces_uv, v, lado):
    """Posição 3D (malha neutra) de cada pixel de uma ilha; NaN fora dela."""
    uv, xyz, vis = [], [], set()
    for f, t in zip(faces, faces_uv):
        for a, b in zip(f, t):
            if b not in vis:
                vis.add(b); uv.append(vt[b]); xyz.append(v[a])
    uv = np.array(uv); lo, hi = uv.min(0), uv.max(0)
    xs = np.arange(int(lo[0] * lado), int(hi[0] * lado) + 2); ys = np.arange(int((1 - hi[1]) * lado), int((1 - lo[1]) * lado) + 2)
    X, Y = np.meshgrid(xs, ys); P = LinearNDInterpolator(uv, np.array(xyz))(np.stack([(X + 0.5) / lado, 1 - (Y + 0.5) / lado], -1))
    return P, ys[0], xs[0]


def mancha(P, c, r):
    """Mancha suave (gaussiana 3D) em volta do ponto c, com raios r."""
    d = (P - np.asarray(c)) / np.asarray(r); return np.exp(-(d ** 2).sum(-1))


def mapa_valor(vt, faces, faces_uv, valor, lado, Y0, X0, forma):
    """Valor por vértice da malha levado para os pixels da textura (0 fora da ilha)."""
    uv, x, vis = [], [], set()
    for f, t in zip(faces, faces_uv):
        for a, b in zip(f, t):
            if b not in vis:
                vis.add(b); uv.append(vt[b]); x.append(valor[a])
    X, Y = np.meshgrid(np.arange(X0, X0 + forma[1]), np.arange(Y0, Y0 + forma[0])); return np.nan_to_num(LinearNDInterpolator(np.array(uv), np.array(x))(np.stack([(X + 0.5) / lado, 1 - (Y + 0.5) / lado], -1)))


def mascara_labios(C):
    """Quanto cada vértice é lábio: onde os alvos de volume dos lábios deslocam a malha."""
    r = np.zeros(len(C.v))
    for n in ("mouth-upperlip-volume-incr", "mouth-lowerlip-volume-incr"):
        i, d = C.alvo(n); m = np.linalg.norm(d, axis=1); r[i] = np.maximum(r[i], np.clip(m / np.percentile(m[m > 0], 90), 0, 1))
    return r


def pele(arq, C, cfg, cabelo=None, raspado=None):
    """Textura 2048² da pele: detalhe suavizado, tom do personagem e pintura do rosto."""
    from scipy.ndimage import median_filter
    t = abrir(arq); L = 2048
    liso = np.stack([median_filter(t[::2, ::2, k], 5) for k in range(3)], -1)
    liso = np.asarray(Image.fromarray(np.uint8(liso * 255)).resize((L, L), Image.BICUBIC).filter(ImageFilter.GaussianBlur(2)), np.float32) / 255
    d = cfg.get("detalhe", 0.55); t = liso + (t - liso) * d
    # leva o tom médio do rosto ao tom pedido, preservando as variações
    cab = [i for i, g in enumerate(C.g) if g == "body" and C.W[C.f[i], C.ossos.index("head")].min() > 0.6]
    P, y0, x0 = mapa_pos(C.vt, [C.f[i] for i in cab], [C.ft[i] for i in cab], C.v, L)
    h, w = P.shape[:2]; ok = ~np.isnan(P[..., 0]); P = np.nan_to_num(P, nan=-99)
    reg = t[y0:y0 + h, x0:x0 + w]; frente = ok[:reg.shape[0], :reg.shape[1]] & (P[:reg.shape[0], :reg.shape[1], 2] > 0.75); P = P[:reg.shape[0], :reg.shape[1]]
    media = np.median(reg[frente], 0); alvo = hexrgb(cfg["tom"]); t = t * (alvo / media) ** cfg.get("forca_tom", 1.0)
    if "teto" in cfg:                                              # palmas e solas: mais claras que o resto, mas sem estourar
        lum = t.mean(-1, keepdims=True); lim = alvo.mean() * cfg["teto"]; t = t * np.where(lum > lim, (lim + (lum - lim) * 0.25) / np.maximum(lum, 1e-3), 1)
    reg = t[y0:y0 + h, x0:x0 + w]; S = np.abs(P[..., :1])
    Q = np.concatenate([S, P[..., 1:]], -1)                        # simétrico
    for (c, r, cor, f) in cfg.get("tintas", []):
        a = (mancha(Q, c, r) * f)[..., None]; reg[:] = reg * (1 - a) + reg * hexrgb(cor) * 1.6 * a
    if cfg.get("labios"):                                          # batom ou lábio mais vivo, na forma exata da boca
        cor, f = cfg["labios"]; a = mapa_valor(C.vt, [C.f[i] for i in cab], [C.ft[i] for i in cab], mascara_labios(C), L, y0, x0, reg.shape[:2]); a = gaussian_filter(np.clip((a - 0.22) / 0.30, 0, 1), 2.2)[..., None] * f
        lum = reg.mean(-1, keepdims=True) / max(float(np.median(reg[frente].mean(-1))), 1e-3); reg[:] = reg * (1 - a) + hexrgb(cor) * np.clip(lum, 0.55, 1.5) * a
    if raspado is not None:                                        # cabelo raspado ou aparado rente: pintado no couro cabeludo, com a linha da testa marcada
        import adornos
        cor, f = raspado; q = P.reshape(-1, 3); alto = (q[:, 1] - adornos.linha_cabelo(q)).reshape(P.shape[:2]); a = np.clip(alto / 0.10, 0, 1) * ok[:P.shape[0], :P.shape[1]] * (1 - np.clip(mancha(Q, (0.90, 7.05, 0.2), (0.20, 0.42, 0.42)) * 2, 0, 1)); g = gaussian_filter(np.random.default_rng(9).standard_normal(a.shape), 0.8); g /= g.std()
        a = gaussian_filter(a, 3)[..., None] * f; reg[:] = reg * (1 - a) + (hexrgb(cor) * np.clip(1 + 0.16 * g, 0.5, 1.6)[..., None]) * a
    # fundo da boca escuro: de longe, a boca aberta lê como boca (faces que olham para dentro da cavidade)
    c0 = np.array([0, 6.66, 1.25]); na_boca = []
    for i in cab:
        f = C.f[i]; m = C.v[f].mean(0)
        if abs(m[0]) < 0.45 and 6.2 < m[1] < 6.99 and m[2] < (1.55 if m[1] < 6.88 else 1.42) and np.cross(C.v[f[1]] - C.v[f[0]], C.v[f[2]] - C.v[f[0]]) @ (c0 - m) > 0:
            na_boca.append(i)
    masc = Image.new("L", (L, L), 0); D = ImageDraw.Draw(masc)      # pinta só essas faces: o contorno delas na textura envolve a bochecha
    for i in na_boca:
        D.polygon([(float(C.vt[k][0]) * L, (1 - float(C.vt[k][1])) * L) for k in C.ft[i]], fill=int(255 * np.clip((1.53 - C.v[C.f[i]][:, 2].mean()) / 0.14, 0, 1)))
    a = gaussian_filter(np.asarray(masc, np.float32) / 255, 2)[..., None] * 0.94; t[:] = t * (1 - a) + hexrgb("#2c0b0e") * a
    if cabelo is not None:                                         # couro cabeludo da cor do cabelo: as falhas entre mechas somem
        from scipy.ndimage import distance_transform_edt
        from scipy.spatial import cKDTree
        dentro = ok[:P.shape[0], :P.shape[1]]; ds, _ = cKDTree(cabelo[0]).query(np.where(dentro[..., None], P, 1e3).reshape(-1, 3), workers=-1)
        fundo = distance_transform_edt((ds.reshape(P.shape[:2]) < 0.12) | ~dentro)                      # px para dentro da borda (≈ 40 px são a própria tolerância)
        a = np.clip((fundo - 62) / 26, 0, 1) * dentro * (1 - np.clip(mancha(Q, (0.90, 7.05, 0.2), (0.20, 0.42, 0.42)) * 2, 0, 1)); a = gaussian_filter(a, 5)[..., None] * 0.9
        reg[:] = reg * (1 - a) + hexrgb(cabelo[1]) * 0.9 * a
    return np.clip(t, 0, 1)


def olho(cor, lado=512, theta_iris=0.50, vermelho=0.35):
    """Olho em projeção polar: centro = pupila, borda = fundo do globo (θ = π)."""
    y, x = np.mgrid[0:lado, 0:lado]; X, Y = (x + 0.5) / lado * 2 - 1, (y + 0.5) / lado * 2 - 1
    r = np.hypot(X, Y) * np.pi; a = np.arctan2(Y, X); g = np.random.default_rng(7); n = 512
    fio = gaussian_filter(g.random(n), 1.2, mode="wrap"); fio = (fio - fio.min()) / (fio.max() - fio.min()); F = np.interp((a + np.pi) / (2 * np.pi) * n, np.arange(n), fio)
    esc = np.array([0.93, 0.905, 0.875])[None, None] * np.ones((lado, lado, 3)); rosa = np.clip((r - 0.75) / 0.9, 0, 1)[..., None] * vermelho; esc = esc * (1 - rosa) + np.array([0.86, 0.50, 0.44]) * rosa
    c = hexrgb(cor); t = np.clip(r / theta_iris, 0, 1)
    iris = c * (0.55 + 0.75 * F[..., None]) * (0.65 + 0.75 * np.clip(1 - np.abs(t - 0.55) / 0.5, 0, 1))[..., None] * 1.1
    lim = np.clip((t - 0.80) / 0.2, 0, 1)[..., None]; iris = iris * (1 - 0.82 * lim)
    m = lambda x0, l: 1 / (1 + np.exp(-(r - x0) / l))
    pup = m(theta_iris * 0.42, 0.012)[..., None]; iris = iris * pup + 0.012 * (1 - pup)
    fora = m(theta_iris, 0.016)[..., None]; o = iris * (1 - fora) + esc * fora
    for (t0, ang, raio, f) in ((0.27, 2.25, 0.105, 0.95), (0.30, -0.85, 0.05, 0.45)):              # brilho do olhar (acima, à esquerda de quem vê)
        px, py = t0 * np.cos(ang) / np.pi, -t0 * np.sin(ang) / np.pi; b = (1 / (1 + np.exp((np.hypot(X - px, Y - py) * np.pi - raio) / 0.012)) * f)[..., None]; o = o * (1 - b) + b
    return np.clip(o, 0, 1).astype(np.float32)


def tecido(t, modo):
    """Recolore o terno: 'escuro' = grafite‑azulado; (h, s, v) multiplica o tecido azul‑marinho; o resto (camisa, gravata) fica."""
    if not modo:
        return t
    mx, mn = t.max(-1), t.min(-1); marinho = (t[..., 2] >= t[..., 0]) & (mx < 0.45); a = gaussian_filter(marinho.astype(np.float32), 0.8)[..., None]
    lum = t.mean(-1, keepdims=True); med = np.median(lum[marinho]); alvo = hexrgb("#1b1e2b") if modo == "escuro" else hexrgb(modo)
    pano = alvo * (0.35 + 0.65 * lum / med); r = t * (1 - a) + pano * a
    verm = (t[..., 0] > 0.45) & (t[..., 0] > t[..., 1] * 1.6); b = gaussian_filter(verm.astype(np.float32), 0.8)[..., None]
    return np.clip(r * (1 - b) + (r * [0.86, 0.45, 0.45]) * b, 0, 1)


def fios(t, tinta, contraste=1.0, piso=None):
    """Cabelo/barba: recolore mantendo as mechas da textura e deriva o relevo dos fios (mapa normal). `piso`: quanto a mecha mais escura guarda da cor (cabelo branco com 0,25 parece sujo)."""
    ped, _ = label(t[..., 3] > 0.1); area = np.bincount(ped.ravel()); t = t.copy(); t[..., 3][(area[ped] < 150) & (ped > 0)] = 0   # restos de fio soltos viram pontinhos na testa
    op = t[..., 3] > 0.5; lum = t[..., :3].mean(-1); med = float(np.median(lum[op])) if op.any() else 0
    rel = np.where(op, lum / med, 1.0) if med > 0.02 else np.ones_like(lum); rel = np.clip(1 + (rel - 1) * 1.7 * contraste, piso or (0.25 if contraste >= 0.3 else 0.86), 3.2 if contraste >= 1 else 1 + 2.2 * contraste ** 2)
    cor = hexrgb(tinta) * rel[..., None]; h = gaussian_filter(rel.astype(np.float32), 0.7); gy, gx = np.gradient(h); k = 1.35
    n = np.stack([-gx * k, gy * k, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return np.concatenate([np.clip(cor, 0, 1), t[..., 3:]], -1), n * 0.5 + 0.5


def mascara_ilhas(peca, ilhas, quais, lado, folga=3):
    """Máscara (0..1) da área ocupada por algumas ilhas de UV de uma peça; a folga não invade as ilhas vizinhas."""
    def pintar(vale):
        im = Image.new("L", (lado, lado), 0); d = ImageDraw.Draw(im)
        for t, i in zip(peca.ft, ilhas):
            if vale(i):
                d.polygon([(peca.vt[k][0] * lado, (1 - peca.vt[k][1]) * lado) for k in t], fill=255, outline=255)
        return im
    a = pintar(lambda i: i in quais); outras = np.asarray(pintar(lambda i: i not in quais), np.float32) / 255; larga = np.asarray(a.filter(ImageFilter.MaxFilter(2 * folga + 1)), np.float32) / 255
    return np.maximum(np.asarray(a, np.float32) / 255, larga * (1 - outras))


def recolorir(t, m, cor, listra=None):
    """Troca a cor de uma parte da roupa mantendo a trama; `listra` recebe o desenho mais claro do tecido."""
    lum = t.mean(-1); den = m > 0.5; lo, med, hi = np.percentile(lum[den], [30, 50, 97]); a = m[..., None]
    if listra:
        k = np.clip((lum - lo - 0.46 * (hi - lo)) / (0.34 * (hi - lo)), 0, 1)[..., None]; novo = hexrgb(cor) * np.clip(0.86 + 0.14 * lum / max(lo, 0.02), 0.6, 1.12)[..., None] * (1 - k) + hexrgb(listra) * k
    else:
        novo = hexrgb(cor) * np.clip(0.55 + 0.45 * lum / max(med, 0.02), 0.5, 1.25)[..., None]
    return np.clip(t * (1 - a) + novo * a, 0, 1).astype(np.float32)


def parte_roupa(td, tn, m, s, ao=None):
    """Pinta uma parte da roupa. s: cor, (cor, listra) ou dict(cor, listra, lisa, contraste, xadrez, risca, trico, bolinha)."""
    s = dict(cor=s) if isinstance(s, str) else dict(cor=s[0], listra=s[1]) if isinstance(s, tuple) else s; a = m[..., None]; L = td.shape[0]; y, x = np.mgrid[0:L, 0:L].astype(np.float32); c = hexrgb(s["cor"])
    if s.get("lisa"):                                              # apaga a estampa de origem: fica a cor, a trama e a sombra das dobras
        g = gaussian_filter(np.random.default_rng(4).standard_normal((L, L)), 0.7); novo = c * (1 + 0.035 * g / g.std())[..., None]
        if ao is not None:
            novo = novo * (1 - s.get("ao", 0.75) + s.get("ao", 0.75) * ao[..., None])
        td = td * (1 - a) + novo * a
    else:
        if "contraste" in s:                                       # tecido menos marcado que o de origem (jeans vira sarja)
            med = np.median(td[m > 0.5], 0); td = td * (1 - a) + (med + (td - med) * s["contraste"]) * a
        if "so_claro" in s:                                        # peça de duas cores: a parte escura (lapela de cetim) recebe outra tinta
            esc = np.clip((s["so_claro"] - td.mean(-1)) / 0.06 + 0.5, 0, 1) * m; td = recolorir(td, m * (1 - esc), s["cor"]); td = td * (1 - esc[..., None]) + hexrgb(s["escuro"]) * esc[..., None]
        else:
            td = recolorir(td, m, s["cor"], s.get("listra"))
    por = lambda t, k, cor: t * (1 - k[..., None] * a) + hexrgb(cor) * (t.mean(-1, keepdims=True) / max(float(c.mean()), 0.03)).clip(0.6, 1.3) * k[..., None] * a
    if "xadrez" in s:
        cor2, p, w = s["xadrez"]; fx, fy = ((x % p) < w).astype(np.float32), ((y % p) < w).astype(np.float32); td = por(td, np.clip(fx * 0.45 + fy * 0.45, 0, 1), cor2); fino = (((x + p / 2) % p) < 2) | (((y + p / 2) % p) < 2); td = por(td, fino * 0.5, s.get("fio", cor2))
    if "risca" in s:
        cor2, p = s["risca"]; td = por(td, gaussian_filter(((x % p) < 1.6).astype(np.float32), 0.5) * 0.7, cor2)
    if "bolinha" in s:
        cor2, p, r = s["bolinha"]; i = np.floor(y / p); d = np.hypot((x + (i % 2) * p / 2) % p - p / 2, y % p - p / 2); td = por(td, np.clip(r - d + 0.5, 0, 1), cor2)
    if "trico" in s:                                               # malha de tricô: canelado com ponto em V
        p = s["trico"]; h = np.abs(np.sin(np.pi * x / p)) ** 0.7 * p * 0.16 + np.sin(2 * np.pi * (y / (p * 0.75) + np.abs(((x / p) % 1) - 0.5) * 1.1)) * p * 0.05; r = relevo(h.astype(np.float32), 1.0); n = np.stack([tn[..., 0] + r[..., 0] - 0.5, tn[..., 1] + r[..., 1] - 0.5, tn[..., 2]], -1) * 2 - 1; n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6)
        tn = tn * (1 - a) + (n * 0.5 + 0.5) * a; td = td * (1 - 0.18 * a * (1 - np.abs(np.sin(np.pi * x / p)) ** 0.6)[..., None])
    return np.clip(td, 0, 1).astype(np.float32), tn


def relevo(h, k):
    """Mapa normal (sem emenda) a partir de um mapa de altura."""
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2; gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2; n = np.stack([-gx * k, gy * k, np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True) * 0.5 + 0.5


def acolchoado(lado=256):
    y, x = np.mgrid[0:lado, 0:lado] / lado; h = (np.abs(np.sin(np.pi * (x + y) * 2)) * np.abs(np.sin(np.pi * (x - y) * 2))) ** 0.45; return relevo(h * lado * 0.05, 1.0)


def trama(lado=256, n=48):
    y, x = np.mgrid[0:lado, 0:lado] / lado; h = np.sin(2 * np.pi * n * x) * 0.5 + np.sin(2 * np.pi * n * y) * 0.5; return relevo(h, 0.35)


def gravata(cor, listra=None, lado=128):
    """Seda da gravata, lisa ou com listras diagonais."""
    y, x = np.mgrid[0:lado, 0:lado] / lado; t = np.ones((lado, lado, 1)) * hexrgb(cor); k = ((x + y) * 3 % 1 < 0.34)[..., None] if listra else 0; t = t * (1 - k) + hexrgb(listra or cor) * k; return np.clip(t * (1 + 0.05 * np.sin(2 * np.pi * 32 * (x - y)))[..., None], 0, 1)


FAIXAS_MECHA = 6


def mechas(cor, contraste=1.0, lado=1024, semente=5):
    """Mechas cacheadas com recorte: seis faixas (raiz à esquerda, ponta à direita) e, embaixo, a base escura do couro cabeludo (linha do cabelo no pé). Devolve cor+recorte e relevo."""
    g = np.random.default_rng(semente); E = 2; L = lado * E; A = L // 8; tom = np.zeros((L, L), np.float32); op = np.zeros((L, L), np.float32); col = np.arange(L); x = col / (L - 1); forma = np.interp(x, np.linspace(0, 1, 60), gaussian_filter(np.interp(np.linspace(0, 1, 60), [0, 0.12, 0.45, 0.8, 1], [0.60, 0.84, 1.0, 0.80, 0.30]), 4, mode="nearest"))

    def fio(y, w, lum, ate=1.0):                                           # um fio ao longo de x, com brilho no meio da espessura
        m = x < ate; w = w * np.clip((ate - x) / 0.10, 0.35, 1); r = int(np.ceil(np.max(w) / 2)) + 1
        for o in range(-r, r + 1):
            yi = np.floor(y).astype(int) + o; dist = np.abs(yi + 0.5 - y) / (w / 2); k = m & (dist < 1) & (yi >= 0) & (yi < L); tom[yi[k], col[k]] = (lum * (1.12 - 0.50 * dist ** 2))[k]; op[yi[k], col[k]] = 1
    for k in range(FAIXAS_MECHA):
        cy = A * (k + 0.5)
        for n in range(150):                                               # primeiro o miolo escuro, depois os fios claros por cima
            miolo = n < 55; o = g.uniform(-0.60, 0.60) if miolo else np.clip(g.normal(0, 0.46), -1, 1); y = cy + A * 0.43 * (o * forma + (0.04 if miolo else 0.06) * np.sin(2 * np.pi * (g.uniform(0.5, 1.6) * x + g.uniform())) + (0 if miolo else 0.12 * g.normal()) * x ** 2)
            fio(y, g.uniform(5, 8) if miolo else g.uniform(2.4, 5.0), (g.uniform(0.34, 0.52) if miolo else np.clip(g.normal(0.98, 0.20), 0.55, 1.45)) * (0.42 + 0.58 * np.clip(x / 0.38, 0, 1) ** 0.8), g.uniform(0.80, 1.0))
    im = Image.fromarray(np.uint8(np.clip(tom / 1.6, 0, 1) * 255)); al = Image.fromarray(np.uint8(op * 255)); d, da = ImageDraw.Draw(im), ImageDraw.Draw(al); y0, y1 = A * FAIXAS_MECHA + 10, L; caixa_ = [0, y0, L, int(y1 - A * 0.55)]; d.rectangle(caixa_, fill=int(0.27 * 159)); da.rectangle(caixa_, fill=255)
    for n in range(5200):                                                  # base: escura e crespa; na linha do cabelo os fios rareiam
        a, b, r, t0, e = g.uniform(0, L), g.uniform(y0, y1 - A * 0.10), g.uniform(0.05, 0.16) * A, g.uniform(0, 360), int(g.integers(2, 4)); cx = [a - r, b - r, a + r, b + r]; t1 = t0 + g.uniform(90, 250)
        if b - r > y0:
            d.arc(cx, t0, t1, fill=int(g.uniform(0.18, 0.60) * 159), width=e); da.arc(cx, t0, t1, fill=255, width=e)
    red = lambda i: np.asarray(i.resize((lado, lado), Image.BOX), np.float32) / 255; a = red(al); m = red(Image.fromarray(np.uint8(np.asarray(im, np.float32) * (np.asarray(al) > 0)))) / np.maximum(a, 1e-3) * 1.6; m = np.where(a > 0.05, m, 0)
    for s in (2, 8, 30):                                                   # a cor escorre para fora do recorte: sem halo na borda dos fios
        q = gaussian_filter((m > 0).astype(np.float32), s); m = np.where((m <= 0) & (q > 1e-3), gaussian_filter(m, s) / np.maximum(q, 1e-3), m)
    rel = np.clip(1 + (m - 1) * contraste, 0.18, 1.6); n = relevo(gaussian_filter(m, 0.6), 2.2); return np.concatenate([np.clip(hexrgb(cor) * rel[..., None], 0, 1), a[..., None]], -1), n
