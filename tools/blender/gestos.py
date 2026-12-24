"""Poses dos braços e objetos de mão do elenco.

Cada pose diz onde a mão fica (medida sobre o corpo e a roupa deste personagem), para onde apontam os dedos e a palma, e para que lado
o cotovelo dobra; `humano.esqueleto` resolve o braço e o prende ao peito, então a respiração e a fala da animação continuam por baixo.
Os vetores usam os eixos da MakeHuman (x = esquerda do personagem, y = cima, z = frente); (m) espelha para o outro lado.
"""
import math

import numpy as np

import adornos as A
import humano as H
import pecas as Q

bl = lambda v: np.array([v[0], -v[2], v[1]], float)                        # MakeHuman -> Blender (direções)


def poses(nome, P, B):
    """Pose pronta para `ajustes[...]['pose']`: alvos em metros, no espaço do Blender. P = pecas.Pano; B = conversor de posições."""
    C, p, k = P.C, P.p, P.k; J = H.juntas(p); S = {l: J[f"upperarm_{l}"][0] for l in "lr"}; y = lambda a: A.ret_alt(p, C.v, a)

    def fz(x, h, folga):
        q = P.frente(x, h, 0); viz = [r for d in (-0.35, 0, 0.35) for r in [P.frente(x + d * k, h, 0)] if r is not None]; return (max(r[2] for r in viz) if viz else p[C.grupo["joint-pelvis"]].mean(0)[2] + 1.2 * k if q is None else q[2]) + folga * k

    def lado(h, s, folga):
        q = P.em(np.array([0, h, P.eixo[2]]), (s, 0, 0), folga); return q[0] if q is not None else s * 1.5 * k
    qx = p[np.argmin(np.linalg.norm(C.v[:13380] - np.array([0, 6.18, 1.35]), axis=1))]
    um = lambda alvo, dedos, palma, polo, fecha=0.4, **o: dict(alvo=B(np.asarray(alvo, float)[None])[0], dedos=bl(dedos), palma=bl(palma), polo=bl(polo), fecha=fecha, **o)
    esp = lambda t: tuple(np.array(v) * [-1, 1, 1] for v in t)

    def prancheta():
        h = y(2.45); return {"l": um((0.62 * k, h, fz(0.5 * k, h, 0.62)), (-0.86, 0.05, 0.42), (0.05, 0.93, 0.05), (1, -0.55, -0.55), 0.30)}

    def livro(alt=3.0):
        h = y(alt); return {"l": um((0.62 * k, h, fz(0.45 * k, h, 0.52)), (-0.90, 0.36, 0.10), (0.05, 0.0, -1), (1, -0.8, -0.25), 0.22)}

    def cafe(s=-1):
        h = y(3.05); x = s * 1.05 * k; return {"r" if s < 0 else "l": um((x, h, fz(x, h, 0.95)), (0.42 * -s, 0.20, 0.88), (-s * 0.93, 0.05, -0.36), (s, -0.95, -0.25), 0.72)}

    def celular():
        h = y(3.75); x = -0.80 * k; return {"r": um((x, h, fz(x, h, 1.25)), (0.22, 0.90, 0.32), (0.18, 0.30, -0.93), (-0.9, -1, 0.0), 0.42)}

    def microfone():
        x = -0.42 * k; h = qx[1] - 1.05 * k; return {"r": um((x, h, max(fz(x, h, 0.75), qx[2] + 0.10 * k)), (0.90, 0.22, 0.28), (0.20, 0.20, -0.95), (-1, -0.9, 0.1), 0.95)}

    def cintura(quais="lr"):
        h = y(1.55); return {l: um((lado(h, s, 0.10), h, P.eixo[2] + 0.30 * k), (-0.42 * s, -0.42, 0.80), (-0.93 * s, -0.15, -0.30), (s, 0.05, -0.60), 0.45) for l, s in (("l", 1), ("r", -1)) if l in quais}

    def atras():
        h = y(1.85); zc = (lambda q: q[2] if q is not None else -1.2 * k)(P.em(np.array([0, h, P.eixo[2]]), (0, 0, -1), 0)); return {l: um((s * 0.42 * k, h + (0.12 if s < 0 else 0) * k, zc - (0.42 if s < 0 else 0.30) * k), (-0.90 * s, -0.30, -0.05), (0, 0.10, -1), (s, -0.10, -0.75), 0.55) for l, s in (("l", 1), ("r", -1))}

    def lapela():
        h = y(4.05); x = -0.66 * k; return {"r": um((x, h, fz(x, h, 0.30)), (0.72, 0.62, 0.12), (0.10, 0.05, -1), (-1, -0.55, -0.15), 0.62)}

    def discurso():
        s = S["r"]; return {"r": um((s[0] - 0.55 * k, s[1] + 0.35 * k, s[2] + 2.35 * k), (0.05, 0.93, 0.28), (0.62, -0.12, 0.78), (-0.75, -1, -0.15), 0.85, dedo={"index": 0.02, "thumb": 0.55})}

    def palma():
        s = S["r"]; return {"r": um((s[0] - 0.75 * k, s[1] - 1.15 * k, s[2] + 2.30 * k), (-0.35, 0.30, 0.88), (0.15, 0.95, -0.15), (-0.8, -1, -0.2), 0.14)}

    def queixo():
        h = y(3.05); return {"r": um((qx[0] - 0.34 * k, qx[1] - 0.72 * k, qx[2] + 0.12 * k), (0.32, 0.92, 0.05), (0.60, 0.15, -0.78), (-0.55, -1, 0.35), 0.62, dedo={"index": 0.12, "thumb": 0.10}), "l": um((-0.42 * k, h, fz(-0.2 * k, h, 0.50)), (-0.95, 0.12, 0.10), (0.05, 0.25, -0.96), (1, -0.8, 0.1), 0.40)}

    def alisa_barba():                                                     # barba comprida: a mão vai na frente dela (por trás, os dedos a atravessavam)
        r = queixo(); r["r"] = um((qx[0] - 0.40 * k, qx[1] - 1.30 * k, qx[2] + 0.80 * k), (0.46, 0.86, 0.02), (0.30, 0.10, -0.95), (-0.55, -1, 0.35), 0.50, dedo={"thumb": 0.12}); return r

    def bengala():
        h = y(1.70); x = -1.55 * k; return {"r": um((x, h, P.eixo[2] + 1.75 * k), (0.12, -0.28, 0.95), (0.05, -0.96, -0.25), (-1, -0.2, -0.65), 0.55)}

    def moeda():
        h = y(3.35); x = -1.0 * k; return {"r": um((x, h, fz(x, h, 1.15)), (0.30, 0.42, 0.86), (0.25, 0.90, -0.35), (-0.95, -1, -0.2), 0.70, dedo={"thumb": 0.10})}
    def bolso():
        h = y(0.55); return {l: um((lado(h, s, -0.12), h, P.eixo[2] + 0.85 * k), (-0.20 * s, -0.90, 0.40), (-0.95 * s, 0.0, -0.30), (s, -0.1, -0.70), 0.35) for l, s in (("l", 1), ("r", -1))}

    def frente():
        h = y(1.75); return {l: um((s * 0.40 * k, h - (0.10 if s < 0 else 0) * k, fz(s * 0.2 * k, h, 0.30 if s < 0 else 0.46)), (-0.90 * s, -0.36, 0.10), (0, 0.10, -1), (s, -0.45, -0.30), 0.38) for l, s in (("l", 1), ("r", -1))}
    tab = dict(bolso=bolso, frente=frente, prancheta=prancheta, livro=livro, pasta=livro, cafe=cafe, celular=celular, microfone=microfone, cintura=cintura, atras=atras, lapela=lapela, discurso=discurso, palma=palma, queixo=queixo, alisa_barba=alisa_barba, bengala=bengala, moeda=moeda); r = {}
    for n in nome.split("+"):                                              # "prancheta+discurso": uma mão de cada
        n, _, q = n.partition(":"); r |= tab[n](q) if q else tab[n]()
    return r


def objeto(tipo, ex, mao, guarda, k, C, cor=None, chao=0.0):
    """Objeto preso à mão. `guarda` = transformação da mão no 1º quadro de 'Parado'; k em metros por dm de corpo (escala × 0,1)."""
    D, T, H0 = guarda[f"hand_{mao}"]; rest = lambda v: H0 + (np.asarray(v) - T) @ D; w1 = lambda n: ex.rigido(f"hand_{mao}", n); por = lambda mat, vf, c=0, uv=None: ex.por(mat, rest(vf[0]), vf[1], w1(len(vf[0])), c, uv)
    d, n = ex.maos[mao]; d, n = D @ d, D @ n; b = np.cross(d, n); c = T + d * 0.78 * k; cima = np.array([0, 0, 1.0]); fr = np.array([0, -1.0, 0])           # d = dedos, n = palma, c = meio da palma

    def base(z, x):
        """Eixos (u, w, n) de um plano com normal z e o lado de cima perto de x."""
        z = z / np.linalg.norm(z); w = x - (x @ z) * z; w /= np.linalg.norm(w); return np.cross(w, z), w, z
    if tipo == "prancheta":
        z = np.array([0, 0.62, 0.78]); u, w, z = base(z, fr * 1.0 + cima * 0.5); o = c + n * 0.20 * k + w * 0.75 * k - u * 0.15 * k
        por("paleta", Q.caixa(o, u, w, z, 1.06 * k, 1.42 * k, 0.035 * k, 0.10 * k), 13 if cor is None else cor); por("paleta", Q.caixa(o + z * 0.05 * k - w * 0.06 * k, u, w, z, 0.94 * k, 1.24 * k, 0.020 * k), 8); por("prata", Q.caixa(o + z * 0.09 * k + w * 1.24 * k, u, w, z, 0.34 * k, 0.15 * k, 0.06 * k, 0.05 * k))
        for i in range(6):
            por("paleta", Q.caixa(o + z * 0.075 * k + w * (0.80 - 0.30 * i) * k - u * (0.08 if i % 2 else 0) * k, u, w, z, (0.70 if i % 2 == 0 else 0.62) * k, 0.028 * k, 0.004 * k), 17)
    elif tipo in ("livro", "pasta"):
        z = -n; u, w, z = base(z, cima * 1.0 + np.array([0.18, 0, 0])); e = (0.17 if tipo == "livro" else 0.05) * k; o = c + n * (0.20 * k + e) + w * 0.30 * k; hx, hy = (0.88, 1.22) if tipo == "livro" else (1.12, 1.48)
        por("paleta", Q.caixa(o + z * e, u, w, z, hx * k, hy * k, 0.03 * k, 0.05 * k), cor or 5); por("paleta", Q.caixa(o - z * e, u, w, z, hx * k, hy * k, 0.03 * k, 0.05 * k), cor or 5); por("paleta", Q.caixa(o - u * 0.03 * k, u, w, z, (hx - 0.06) * k, (hy - 0.06) * k, e * 0.92), 4 if tipo == "livro" else 8)
        if tipo == "livro":
            por("paleta", Q.caixa(o + u * hx * 0.985 * k, u, w, z, 0.03 * k, hy * k, e), cor or 5); por("ouro", Q.caixa(o + z * (e + 0.034 * k) + w * 0.35 * k, u, w, z, 0.52 * k, 0.06 * k, 0.006 * k)); por("ouro", Q.caixa(o + z * (e + 0.034 * k) + w * 0.12 * k, u, w, z, 0.36 * k, 0.04 * k, 0.006 * k))
        else:
            por("paleta", Q.caixa(o + z * (e + 0.034 * k) + w * 0.55 * k, u, w, z, 0.55 * k, 0.22 * k, 0.006 * k), 8); por("paleta", Q.caixa(o + z * (e + 0.040 * k) + w * 0.55 * k, u, w, z, 0.40 * k, 0.04 * k, 0.005 * k), 17)
    elif tipo == "cafe":
        o = c + n * 0.42 * k + d * 0.10 * k - cima * 0.38 * k; pf = [(0.001, 0), (0.27, 0), (0.33, 0.10), (0.37, 0.62), (0.375, 0.66), (0.335, 0.66), (0.325, 0.56), (0.001, 0.56)]; por("louca", A.torno([(r * k, h * k) for r, h in pf[:7]], o, cima, 24), 8 if cor is None else cor); por("paleta", A.torno([(0.328 * k, 0.55 * k), (0.001, 0.55 * k)], o, cima, 20), 13)
        s = -n; pts = np.array([o + cima * (0.36 + 0.21 * math.cos(a)) * k + s * (0.34 + 0.20 * math.sin(a)) * k for a in np.linspace(0, math.pi, 9)]); por("louca", A.tubo(pts, 0.045 * k, 7, False), 8 if cor is None else cor)
        por("paleta", A.torno([(0.376 * k, 0.24 * k), (0.380 * k, 0.40 * k)], o, cima, 24), 10)
    elif tipo == "celular":
        u, w, z = base(n, d); o = c + n * 0.16 * k + w * 0.30 * k; por("paleta", Q.caixa(o, u, w, z, 0.37 * k, 0.76 * k, 0.045 * k, 0.09 * k), 3 if cor is None else cor); por("tela", Q.caixa(o + z * 0.047 * k, u, w, z, 0.33 * k, 0.70 * k, 0.004 * k, 0.06 * k), 14); por("prata", Q.caixa(o - z * 0.05 * k + w * 0.52 * k - u * 0.18 * k, u, w, z, 0.13 * k, 0.15 * k, 0.02 * k, 0.05 * k))
    elif tipo == "microfone":
        e = np.cross(d, n); e = e if e[2] > 0 else -e; e = e + np.array([0.10, 0.25, 0.0]); e /= np.linalg.norm(e); o = c + n * 0.20 * k; por("paleta", A.torno([(0.001, -0.62 * k), (0.10 * k, -0.60 * k), (0.13 * k, 0.55 * k), (0.15 * k, 0.62 * k)], o, e, 18), 3); por("prata", Q.esfera(o + e * 0.82 * k, 0.24 * k, 18, 10, 1.1, e)); por("paleta", A.aro(o + e * 0.66 * k, e, 0.17 * k, 0.035 * k, 20, 6), 7)
        u, w, _ = A.eixo_para(e); por("paleta", Q.caixa(o + e * 0.40 * k, u, w, e, 0.24 * k, 0.24 * k, 0.17 * k, 0.03 * k), 9 if cor is None else cor)
        for s in (1, -1):                                                  # canopla da emissora fictícia
            por("paleta", A.texto("10%", o + e * 0.40 * k + fr * 0 + w * s * 0.243 * k, np.cross(e, w * s) * 1.0, e, w * s, 0.20 * k, 0.006 * k), 8)
    elif tipo == "bengala":
        o = c + n * 0.18 * k; por("ouro", Q.esfera(o, 0.20 * k, 18, 10, 0.92, cima)); por("ouro", A.torno([(0.10 * k, -0.30 * k), (0.13 * k, -0.24 * k), (0.10 * k, -0.16 * k)], o, cima, 16)); L = o[2] - chao; por("paleta", A.torno([(0.062 * k, -0.25 * k), (0.052 * k, -L + 0.16 * k)], o, cima, 12), 3); por("ouro", A.torno([(0.062 * k, -L + 0.18 * k), (0.058 * k, -L + 0.005 * k), (0.001, -L + 0.003 * k)], o, cima, 12))
    elif tipo == "moeda":
        o = c + n * 0.42 * k + d * 0.42 * k + cima * 0.05 * k; e = np.array([0.35, -0.90, 0.25]); por("ouro", A.torno([(0.001, -0.035 * k), (0.34 * k, -0.035 * k), (0.36 * k, 0), (0.34 * k, 0.035 * k), (0.28 * k, 0.030 * k), (0.27 * k, 0.018 * k), (0.001, 0.018 * k)], o, e, 32)); u, w, z = base(e, cima); por("ouro", A.texto("$", o + z * 0.03 * k, u, w, z, 0.50 * k, 0.008 * k))
    else:
        raise SystemExit(f"objeto de mão desconhecido: {tipo}")
