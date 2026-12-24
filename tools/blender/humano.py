"""Gerador de personagens caricatos sobre a base humana CC0 da MakeHuman (malha hm08).

Fluxo: malha base + alvos de deformação -> caricatura (cabeça, mãos, pernas) -> roupas/olhos/dentes/cabelo
ajustados ao corpo -> expressões faciais -> esqueleto e animações da biblioteca CC0 já usada no jogo.

Os arquivos de origem não ficam no repositório: `baixar_base.py` os obtém do site oficial e confere o SHA-256.
Toda a conta é feita em numpy no sistema da MakeHuman (Y para cima, frente +Z, decímetros); só no fim vira Blender.
"""
import gzip
import json
import math
import os
import re
from functools import lru_cache
from pathlib import Path

import numpy as np

AQUI = Path(__file__).parent
BASE = Path(os.environ.get("BASE_HUMANA", AQUI / "base" / "makehuman"))
UAL = AQUI / "base" / "UAL1_Standard.glb"


# ───────────────────────── leitura ─────────────────────────
def ler_obj(arq):
    v, vt, f, ft, g, grupos, cur = [], [], [], [], [], [], ""
    for l in open(arq, encoding="utf-8", errors="ignore"):
        if l.startswith("v "):
            v.append([float(x) for x in l.split()[1:4]])
        elif l.startswith("vt "):
            vt.append([float(x) for x in l.split()[1:3]])
        elif l.startswith("g "):
            cur = l[2:].strip()
        elif l.startswith("f "):
            t = [p.split("/") for p in l.split()[1:]]
            f.append([int(p[0]) - 1 for p in t]); ft.append([int(p[1]) - 1 if len(p) > 1 and p[1] else 0 for p in t]); g.append(cur)
    return np.array(v, np.float64), np.array(vt or [[0, 0]], np.float64), f, ft, g


class Corpo:
    def __init__(self):
        d = BASE / "mpfb" / "data"
        self.v, self.vt, self.f, self.ft, self.g = ler_obj(d / "3dobjs" / "base.obj")
        self.grupo = {}
        for face, nome in zip(self.f, self.g):
            self.grupo.setdefault(nome, set()).update(face)
        self.grupo = {k: np.array(sorted(s)) for k, s in self.grupo.items()}
        w = json.load(open(d / "rigs" / "standard" / "weights.game_engine.json"))["weights"]
        self.rig = json.load(open(d / "rigs" / "standard" / "rig.game_engine.json"))
        self.ossos = list(w)
        self.W = np.zeros((len(self.v), len(self.ossos)))
        for k, o in enumerate(self.ossos):
            for i, x in w[o]:
                self.W[i, k] = x
        self.arq = {}
        for raiz in (d / "targets", BASE / "face" / "targets"):
            for p in raiz.rglob("*.target*"):
                self.arq[p.name.replace(".target.gz", "").replace(".target", "")] = p

    def peso(self, *nomes):
        return self.W[:, [self.ossos.index(n) for n in nomes]].sum(1)

    @lru_cache(maxsize=None)
    def alvo(self, nome):
        p = self.arq[nome]
        t = (gzip.open(p, "rt") if p.suffix == ".gz" else open(p)).read()
        a = np.array([l.split() for l in t.splitlines() if l and l[0] != "#"], dtype=np.float64).reshape(-1, 4)          # há alvos vazios (a própria forma neutra)
        return a[:, 0].astype(int), a[:, 1:4]

    def somar(self, p, receita):
        for nome, w in receita.items():
            nomes = [nome.replace("lr:", "l-"), nome.replace("lr:", "r-")] if nome.startswith("lr:") else \
                    [nome.replace("*", "Left"), nome.replace("*", "Right")] if "*" in nome else [nome]
            for n in nomes:
                i, d = self.alvo(n); p[i] += w * d
        return p


@lru_cache(maxsize=None)
def corpo():
    return Corpo()


# ───────────────────────── caricatura ─────────────────────────
def suave(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def esculpir(p, ops, v0=None):
    """Escultura caricata: cada operação age numa região suave do rosto neutro (vale para qualquer personagem e expressão).

    ("escala", centro, raio, fator) ou ("mover", centro, raio, vetor); centro com x > 0 é espelhado.
    """
    v0 = corpo().v if v0 is None else v0
    for op, c, r, q in ops:
        for s in ((1, -1) if abs(c[0]) > 1e-6 else (1,)):
            cc = np.array([c[0] * s, c[1], c[2]], float); m = np.exp(-(((v0 - cc) / np.asarray(r, float)) ** 2).sum(1))[:, None]
            if op == "mover":
                p = p + m * np.array([q[0] * s, q[1], q[2]])
            else:
                piv = (p * m).sum(0) / m.sum(); p = p + (p - piv) * (np.asarray(q, float) - 1) * m
    return p


def forma(receita, car, unidades=None):
    """Posições finais da malha base (com os auxiliares que guiam roupas, olhos e dentes), na estatura pedida em metros."""
    p = _forma(receita, car, unidades)
    if "altura" in car:
        n = _forma(receita, car)[:13380, 1]; p = p * (car["altura"] * 10 / (n.max() - n.min()))
    return p


def _forma(receita, car, unidades=None):
    C = corpo(); p = C.somar(C.v.copy(), receita)
    if unidades:
        p = C.somar(p, unidades)
    p = esculpir(p, car.get("escultura", ()))
    neutro = C.somar(C.v.copy(), receita)                          # pivôs não podem mexer com a expressão
    j = lambda q, n: q[C.grupo[n]].mean(0)
    # cabeça grande: cresce a partir da base do crânio; o pescoço acompanha em parte
    k = car.get("cabeca", 1.0); m = np.clip(C.peso("head") + car.get("pescoco", 0.35) * C.peso("neck_01"), 0, 1)
    piv = j(neutro, "joint-head") + np.array([0, -0.15, 0.1]); e = np.array(car.get("cabeca_eixos", (1, 1, 1)))
    f = 1 + (k * e - 1)[None, :] * m[:, None]; p = piv + (p - piv) * f
    # mãos e pés
    for lado in ("l", "r"):
        dedos = [f"{d}_0{n}_{lado}" for d in ("thumb", "index", "middle", "ring", "pinky") for n in (1, 2, 3)]
        m = C.peso(f"hand_{lado}", *dedos); piv = j(neutro, f"joint-{lado}-hand"); p = piv + (p - piv) * (1 + (car.get("mao", 1) - 1) * m[:, None])
        m = C.peso(f"foot_{lado}", f"ball_{lado}"); piv = j(neutro, f"joint-{lado}-ankle"); p = piv + (p - piv) * (1 + (car.get("pe", 1) - 1) * m[:, None])
    # pernas mais curtas (figura atarracada): comprime só abaixo do quadril
    yq = j(neutro, "joint-pelvis")[1]; kq = car.get("perna", 1.0)
    abaixo = np.minimum(p[:, 1] - yq, 0); p[:, 1] = p[:, 1] - abaixo + abaixo * kq
    return p


def juntas(p):
    """Cabeça e ponta de cada osso, em coordenadas da MakeHuman."""
    C = corpo(); r = {}

    def ponto(d):
        if d.get("strategy") == "CUBE":
            return p[C.grupo[d["cube_name"]]].mean(0)
        if d.get("vertex_indices"):
            return p[d["vertex_indices"]].mean(0)
        if "vertex_index" in d:
            return p[d["vertex_index"]]
        x, y, z = d["default_position"]; return np.array([x, z, -y]) * 10
    for n, b in C.rig.items():
        r[n] = (ponto(b["head"]), ponto(b["tail"]))
    return r


# ───────────────────────── peças ajustadas ao corpo (.mhclo) ─────────────────────────
class Peca:
    """Roupa, cabelo, dentes… presos à malha base: seguem qualquer deformação do corpo."""

    def __init__(self, mhclo):
        self.arq = Path(mhclo); self.idx, self.w, self.d, self.esc, self.apagar = [], [], [], {}, []
        obj = None; modo = ""
        for l in open(self.arq, encoding="utf-8", errors="ignore"):
            t = l.split()
            if not t or t[0].startswith("#"):
                continue
            if t[0] == "obj_file":
                obj = self.arq.parent / t[1]
            elif t[0] in ("x_scale", "y_scale", "z_scale"):
                self.esc["xyz".index(t[0][0])] = (int(t[1]), int(t[2]), float(t[3]))
            elif t[0] == "verts":
                modo = "v"
            elif t[0] == "delete_verts":
                modo = "d"
            elif modo == "v" and re.fullmatch(r"\d+", t[0]):
                if len(t) == 1:
                    self.idx.append([int(t[0])] * 3); self.w.append([1, 0, 0]); self.d.append([0, 0, 0])
                else:
                    self.idx.append([int(x) for x in t[:3]]); self.w.append([float(x) for x in t[3:6]]); self.d.append([float(x) for x in t[6:9]] if len(t) > 8 else [0, 0, 0])
            elif modo == "d" and re.fullmatch(r"\d+", t[0]):
                i = 0
                while i < len(t):
                    if i + 2 < len(t) and t[i + 1] == "-":
                        self.apagar += range(int(t[i]), int(t[i + 2]) + 1); i += 3
                    else:
                        self.apagar.append(int(t[i])); i += 1
            elif t[0] == "weights":
                modo = ""
        self.idx, self.w, self.d = np.array(self.idx), np.array(self.w, float), np.array(self.d, float)
        self.v0, self.vt, self.f, self.ft, self.g = ler_obj(obj)
        n = len(self.v0); self.idx, self.w, self.d = self.idx[:n], self.w[:n], self.d[:n]

    def ajustar(self, p):
        e = np.ones(3)
        for k, (a, b, den) in self.esc.items():
            e[k] = abs(p[a, k] - p[b, k]) / den
        return (p[self.idx] * self.w[:, :, None]).sum(1) + self.d * e

    def pesos(self):
        w = (corpo().W[self.idx] * self.w[:, :, None]).sum(1); w = np.clip(w, 0, None); return w / np.maximum(w.sum(1, keepdims=True), 1e-9)


def alisar(x, faces, m, voltas, f=0.6):
    """Suaviza posições ou pesos pela vizinhança da malha, só onde a máscara m (0..1) manda."""
    from scipy.sparse import coo_matrix
    a = np.concatenate([[q[i], q[(i + 1) % len(q)]] for q in faces for i in range(len(q))]).reshape(-1, 2); i, j = np.concatenate([a, a[:, ::-1]]).T
    A = coo_matrix((np.ones(len(i)), (i, j)), shape=(len(x), len(x))).tocsr(); A.data[:] = 1; g = np.maximum(np.asarray(A.sum(1)).ravel(), 1); k = (m * f)[:, None]
    for _ in range(voltas):
        x = x + k * ((A @ x) / g[:, None] - x)
    return x


def paleto(peca, v, W, ilhas):
    """Barra do paletó: cai do quadril (não rasga entre as pernas) e barriga sem vinco. Botões acompanham."""
    from scipy.spatial import cKDTree
    C = corpo(); n0 = peca.ajustar(C.v); k = np.bincount(ilhas).argmax(); fs = [f for f, i in zip(peca.f, ilhas) if i == k]; vj = np.unique(np.concatenate(fs)); no = np.zeros(len(v), bool); no[vj] = True
    W = W.copy(); ip = C.ossos.index("pelvis")
    for o in ("thigh_l", "thigh_r"):
        t = W[no, C.ossos.index(o)].copy(); W[no, C.ossos.index(o)] = t * 0.45; W[no, ip] += t * 0.55
    baixo = suave(-n0[:, 1], -1.9, -0.9) * no; W = alisar(W, fs, baixo, 24)
    frente = suave(n0[:, 2], 0.2, 0.9) * suave(-n0[:, 1], -3.2, -2.2) * suave(-np.abs(n0[:, 0]), -1.9, -1.2) * no; meio = suave(-n0[:, 1], -0.9, 0.1) * suave(-np.abs(n0[:, 0]), -1.2, -0.4) * no
    u = alisar(v, fs, np.maximum(frente * 0.8, meio), 10); d = u - v
    miudos = [i for i in range(ilhas.max() + 1) if i != k and (ilhas == i).sum() <= 60]
    for i in miudos:                                                       # botões: deslocam junto com o pano embaixo
        q = np.unique(np.concatenate([f for f, a in zip(peca.f, ilhas) if a == i])); _, j = cKDTree(v[vj]).query(v[q].mean(0)); c = v[q].mean(0); u[q] += d[vj[j]] + (np.array([c[0], 0, c[2]]) / max(np.hypot(c[0], c[2]), 1e-6) * 0.045 if c[2] > 0.9 and abs(c[0]) < 1.2 else 0); W[q] = W[vj[j]]
    return u, W / np.maximum(W.sum(1, keepdims=True), 1e-9)


def saia(peca, v, W, ilhas, k):
    """Saia reta: barra na mesma altura em toda a volta e pano esticado (envoltória convexa) em vez de colado entre as pernas."""
    from scipy.spatial import ConvexHull
    C = corpo(); n0 = peca.ajustar(C.v); fs = [f for f, i in zip(peca.f, ilhas) if i == k]; vj = np.unique(np.concatenate(fs)); q = n0[vj]; v = v.copy(); W = W.copy(); x = v[vj]
    m = suave(-q[:, 1], -0.9, 0.3); ys = np.linspace(q[:, 1].min(), q[:, 1].max(), 26); lat = np.abs(q[:, 0]) > 0.9 * np.abs(q[:, 0]).max() * 0.6
    med = np.array([np.median(x[lat & (np.abs(q[:, 1] - y) < 0.24), 1]) for y in ys]); x[:, 1] = x[:, 1] * (1 - m) + np.interp(q[:, 1], ys, med) * m; topo = np.interp(-0.2, ys, med); x[:, 1] = np.where(x[:, 1] < topo, topo + (x[:, 1] - topo) * 1.20, x[:, 1])          # barra no joelho
    novo = x.copy(); c = np.array([0.0, np.median(x[:, 2])])
    for i in np.nonzero(m > 0)[0]:
        b = x[np.abs(x[:, 1] - x[i, 1]) < 0.22][:, [0, 2]] - c; h = ConvexHull(b); d = x[i, [0, 2]] - c; d = d / max(np.linalg.norm(d), 1e-6); a = h.equations[:, :2] @ d; r = np.min(-h.equations[a > 1e-6, 2] / a[a > 1e-6]); e = c + d * r * 1.01; novo[i, [0, 2]] = x[i, [0, 2]] * (1 - m[i]) + e * m[i]
    v[vj] = novo; md = np.zeros(len(v)); md[vj] = m; v = alisar(v, fs, md * 0.8, 4)
    for vs, y0, y1, d in ((vj, -0.70, -0.95, -0.09), (np.setdiff1d(np.arange(len(v)), vj), 1.7, 1.1, 0.05)):   # sob a barra da blusa a saia entra e a blusa afasta: sentada, uma não fura a outra
        r = v[vs][:, [0, 2]] - c; w = suave(-n0[vs, 1], -y0, -y1) if d > 0 else suave(n0[vs, 1], -y0, -y1); w = w * suave(-n0[vs, 2], -0.6, -0.1)
        v[np.ix_(vs, [0, 2])] += r / np.maximum(np.linalg.norm(r, axis=1, keepdims=True), 1e-6) * (d * w)[:, None]
    # pesos: os da pele logo abaixo (a perna nunca fura o pano); no meio, as duas coxas se misturam aos poucos
    from scipy.spatial import cKDTree
    co = np.nonzero((C.v[:13380, 1] < 1.6) & (C.v[:13380, 1] > -3.9))[0]; il, ir, ip = (C.ossos.index(o) for o in ("thigh_l", "thigh_r", "pelvis"))
    ref = np.stack([np.abs(q[:, 0]).clip(0.9), q[:, 1], np.sign(q[:, 2] - 0.1) * 1.0], 1); _, j = cKDTree(np.stack([np.abs(C.v[co, 0]), C.v[co, 1], np.sign(C.v[co, 2] - 0.1) * 1.0], 1)).query(ref, k=6); t = (C.W[co][:, il] + C.W[co][:, ir] + C.W[co][:, C.ossos.index("calf_l")] + C.W[co][:, C.ossos.index("calf_r")])[j].mean(1)
    l = suave(q[:, 0], -0.75, 0.75); alvo = np.zeros((len(vj), len(C.ossos))); alvo[:, il], alvo[:, ir], alvo[:, ip] = t * l, t * (1 - l), 1 - t; mw = suave(-q[:, 1], -1.2, -0.4)[:, None]
    W[vj] = W[vj] * (1 - mw) + alvo * mw; W = alisar(W, fs, md * 0.5, 3); return v, W / np.maximum(W.sum(1, keepdims=True), 1e-9)


# ───────────────────────── Blender ─────────────────────────
def para_blender(p, chao):
    """MakeHuman (Y cima, frente +Z, dm) -> Blender (Z cima, frente −Y, m), com a sola no zero."""
    q = np.empty_like(p); q[:, 0] = p[:, 0]; q[:, 1] = -p[:, 2]; q[:, 2] = p[:, 1] - chao; return q * 0.1


def malha(nome, v, faces, uv=None, fuv=None, mats=(), mat_face=None, pesos=None, ossos=None, morfos=None, arm=None):
    import bpy
    usados = np.unique(np.concatenate([np.asarray(f) for f in faces])); mapa = -np.ones(len(v), int); mapa[usados] = np.arange(len(usados))
    me = bpy.data.meshes.new(nome); me.from_pydata(v[usados].tolist(), [], [[int(mapa[i]) for i in f] for f in faces])
    for m in mats:
        me.materials.append(m)
    if uv is not None:
        ul = me.uv_layers.new(name="UVMap"); ul.data.foreach_set("uv", np.concatenate([uv[np.asarray(t)] for t in fuv]).astype(np.float32).ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if mat_face is not None:
        me.polygons.foreach_set("material_index", np.asarray(mat_face, np.int32))
    o = bpy.data.objects.new(nome, me); bpy.context.scene.collection.objects.link(o)
    if pesos is not None:
        P = pesos[usados].copy(); corte = np.sort(P, 1)[:, -4][:, None] if P.shape[1] > 4 else 0
        P[P < corte] = 0; P[P < 0.004] = 0; P /= np.maximum(P.sum(1, keepdims=True), 1e-9)
        for k in np.nonzero(P.any(0))[0]:
            g = o.vertex_groups.new(name=ossos[k])
            for i in np.nonzero(P[:, k])[0]:
                g.add([int(i)], float(P[i, k]), "REPLACE")
    if morfos:
        o.shape_key_add(name="Basis", from_mix=False)
        for mn, mv in morfos.items():
            kb = o.shape_key_add(name=mn, from_mix=False); kb.data.foreach_set("co", mv[usados].astype(np.float32).ravel()); kb.value = 0
    if arm is not None:
        o.parent = arm; md = o.modifiers.new("Esqueleto", "ARMATURE"); md.object = arm
    me.update(); return o


# ───────────────────────── esqueleto e animações ─────────────────────────
RENOMEAR = {"Root": "root", "head": "Head"}
SEGUINTE = {"upperarm": "lowerarm", "lowerarm": "hand", "hand": "middle_01", "thigh": "calf", "calf": "foot"}
for _d in ("thumb", "index", "middle", "ring", "pinky"):
    SEGUINTE[f"{_d}_01"] = f"{_d}_02"; SEGUINTE[f"{_d}_02"] = f"{_d}_03"


def rot_entre(a, b):
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b); c = np.cross(a, b); d = float(a @ b)
    if d < -0.99999:
        return np.eye(3)
    K = np.array([[0, -c[2], c[1]], [c[2], 0, -c[0]], [-c[1], c[0], 0]]); return np.eye(3) + K + K @ K / (1 + d)


def girar_parcial(R, f):
    """Fração f de uma rotação (0 = nenhuma, 1 = inteira)."""
    from mathutils import Matrix, Quaternion
    q = Matrix(R.tolist()).to_quaternion(); q = q if q.w >= 0 else -q; return np.array(Quaternion((1, 0, 0, 0)).slerp(q, f).to_matrix())


def girar_z(a):
    return np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])


def esqueleto(nome, p, chao, anims, malhas_v, abre_bracos=0.0, passo=1, ajustes=None):
    """Cria a armadura nas proporções do corpo e copia as animações da biblioteca (rotações no espaço do mundo).

    anims: {ação da biblioteca: nome no jogo}; malhas_v: (vértices, pesos) usados para manter o personagem no chão.
    """
    import bpy
    from mathutils import Matrix, Vector
    C = corpo(); J = {RENOMEAR.get(k, k): (para_blender(a[None], chao)[0], para_blender(b[None], chao)[0]) for k, (a, b) in juntas(p).items()}
    antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(UAL)); novos = [o for o in bpy.data.objects if o not in antes]
    fonte = next(o for o in novos if o.type == "ARMATURE")
    ordem = [b.name for b in fonte.data.bones if b.name in J]; pai = {b.name: (b.parent.name if b.parent else None) for b in fonte.data.bones}
    Rf = {b.name: np.array(b.matrix_local.to_3x3()) for b in fonte.data.bones}; Hf = {b.name: np.array(b.head_local) for b in fonte.data.bones}
    lado = lambda n: n[-2:] if n[-2:] in ("_l", "_r") else ""
    # repouso do alvo: mesma convenção de eixos da fonte, só que apontando para o membro deste corpo
    Rt = {}
    for n in ordem:
        raiz = n[:-2] if lado(n) else n; s = SEGUINTE.get(raiz)
        if s:
            s += lado(n); Q = rot_entre(Hf[s] - Hf[n], J[s][0] - J[n][0])
        elif raiz.endswith("_03") and raiz != "spine_03":
            Q = Rt[pai[n]] @ Rf[pai[n]].T
        else:
            Q = np.eye(3)
        Rt[n] = Q @ Rf[n]
    ad = bpy.data.armatures.new(nome); arm = bpy.data.objects.new(nome, ad); bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode="EDIT")
    for n in ordem:
        b = ad.edit_bones.new(n); L = max(0.02, float(np.linalg.norm(J[n][1] - J[n][0]))) if n != "root" else 0.3
        b.head = (0, 0, 0); b.tail = (0, L, 0); M = Matrix(Rt[n].tolist()).to_4x4(); M.translation = Vector(J[n][0] if n != "root" else (0, 0, 0)); b.matrix = M
        if pai[n]:
            b.parent = ad.edit_bones[pai[n]]
    bpy.ops.object.mode_set(mode="OBJECT")
    Rt = {b.name: np.array(b.matrix_local.to_3x3()) for b in ad.bones}; Ht = {b.name: np.array(b.head_local) for b in ad.bones}
    kz = Ht["pelvis"][2] / Hf["pelvis"][2]; sc = bpy.context.scene
    V = np.concatenate([a for a, _ in malhas_v])[::7]; W = np.concatenate([b for _, b in malhas_v])[::7]
    col = [ordem.index(RENOMEAR.get(o, o)) for o in C.ossos]
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
    arm.animation_data_create(); fonte.animation_data_create()
    a = math.radians(abre_bracos)
    for origem, destino in anims.items():
        ac = bpy.data.actions[origem]; fonte.animation_data.action = ac
        if ac.slots:
            fonte.animation_data.action_slot = ac.slots[0]
        f0, f1 = (int(round(x)) for x in ac.frame_range); quadros = list(range(f0, f1 + 1, passo)); quadros += [f1] if quadros[-1] != f1 else []
        aj = (ajustes or {}).get(destino, {}); abre = math.radians(aj["abre_bracos"]) if "abre_bracos" in aj else a; fecha = aj.get("fecha_mao", 1.0)
        nova = bpy.data.actions.new(destino + "__novo"); arm.animation_data.action = nova; ant = {}
        for q in quadros:
            sc.frame_set(q); Mw = {n: np.array(fonte.pose.bones[n].matrix) for n in ordem}
            Rw, Tw = {}, {}
            for n in ordem:
                R = Mw[n][:3, :3]; R = R / np.linalg.norm(R, axis=0)
                base = n[:-2] if lado(n) else n
                if abre and lado(n) and (base in ("upperarm", "lowerarm", "hand") or base[:-3] in ("thumb", "index", "middle", "ring", "pinky")):
                    s = -abre if lado(n) == "_l" else abre
                    R = np.array([[math.cos(s), 0, math.sin(s)], [0, 1, 0], [-math.sin(s), 0, math.cos(s)]]) @ R
                if "joelhos" in aj and base in ("thigh", "calf", "foot", "ball"):                             # sentada de saia: joelhos juntos (meia distância entre eles, em metros)
                    x = J["thigh" + lado(n)][0]; c = J["calf" + lado(n)][0]; d = Mw["calf" + lado(n)][:3, 3] - Mw["thigh" + lado(n)][:3, 3]
                    R = girar_z(math.asin(np.clip((aj["joelhos"] - abs(x[0])) / np.linalg.norm(c - x), -0.9, 0.9)) * (1 if x[0] > 0 else -1) - math.atan2(d[0], -d[1])) @ R
                if "maos_no_colo" in aj and lado(n) and base in ("lowerarm", "hand"):                         # antebraços para dentro (graus) e um pouco para cima
                    b = math.radians(-9); R = girar_z(math.radians(aj["maos_no_colo"]) * (-1 if lado(n) == "_l" else 1)) @ np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]]) @ R
                if fecha < 1 and lado(n) and base[:-3] in ("thumb", "index", "middle", "ring", "pinky"):     # mão relaxada: só parte do fechamento
                    pp = pai[n]; rep = Rf[pp].T @ Rf[n]; loc = np.array(Mw[pp][:3, :3]).T @ np.array(Mw[n][:3, :3]); R = Rw[pp] @ rep @ girar_parcial(rep.T @ loc, fecha)
                Rw[n] = R
                if n == "root":
                    Tw[n] = np.zeros(3)
                elif n == "pelvis":
                    d = Mw[n][:3, 3] - Hf[n]; Tw[n] = Ht[n] + d * kz
                else:
                    pp = pai[n]; Tw[n] = Tw[pp] + Rw[pp] @ (Rt[pp].T @ (Ht[n] - Ht[pp]))
            # ninguém afunda nem flutua: o ponto mais baixo do corpo deformado encosta no chão
            z = np.zeros(len(V))
            for k, i in enumerate(col):
                w = W[:, k]
                if w.any():
                    n = ordem[i]; D = Rw[n] @ Rt[n].T; z += w * ((V - Ht[n]) @ D.T + Tw[n])[:, 2]
            dz = -z.min()
            for n in ordem:
                if n != "root":
                    Tw[n] = Tw[n] + np.array([0, 0, dz])
            for n in ordem:
                pb = arm.pose.bones[n]; pp = pai[n]
                Rl = (Rt[pp].T @ Rt[n]).T @ (Rw[pp].T @ Rw[n]) if pp else Rt[n].T @ Rw[n]
                qt = Matrix(Rl.tolist()).to_quaternion()
                if n in ant and ant[n].dot(qt) < 0:
                    qt.negate()
                ant[n] = qt; pb.rotation_quaternion = qt; pb.keyframe_insert("rotation_quaternion", frame=q - f0 + 1)
                if n == "pelvis":
                    pb.location = Vector((Rt[n].T @ (Tw[n] - Ht[n])).tolist()); pb.keyframe_insert("location", frame=q - f0 + 1)
    arm.animation_data.action = None
    for o in novos:
        bpy.data.objects.remove(o, do_unlink=True)
    for ac in list(bpy.data.actions):
        if not ac.name.endswith("__novo"):
            bpy.data.actions.remove(ac)
    for ac in bpy.data.actions:
        ac.name = ac.name[:-6]; ac.use_fake_user = True
    return arm, ordem
