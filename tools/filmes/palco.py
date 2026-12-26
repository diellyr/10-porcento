"""Palco dos filmes: abre o cenário, põe os atores em cena e, a cada quadro, mistura gestos, expressões, falas, câmera e luz no Blender.

Medidas em metros no referencial do jogo (x direita, y para cima, z para a câmera); o ator com giro 0 olha para +z.
"""
from __future__ import annotations

import json
import math
import os
import subprocess
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

AQUI = Path(__file__).resolve().parent; PASTA = Path(os.environ.get("MEUS10_FILMES", ".")); VOZES = AQUI.parents[1] / "public" / "audio" / "vozes"
FPS, GESTOS_FPS, ESCALA = 24, 30, 1.15                                      # as salas do jogo são 15% maiores que a vida real: o elenco acompanha (elenco3d.ts)
CABECA = {k: v["cabeca"] for k, v in json.loads((AQUI.parents[1] / "src/game/ui/three/elenco.json").read_text()).items()}
COROA = {"av1": (0.172, 0.022, 1.1, -0.1), "av2": (0.16, -0.005, 0.96, -0.1), "av3": (0.205, 0.004, 1.14, -0.1), "av4": (0.178, 0.014, 1.1, -0.1), "av5": (0.165, 0.006, 0.99, -0.1), "av6": (0.172, 0.012, 1.08, -0.1)}      # Coroacao.tsx
PB = np.array([[1.0, 0, 0], [0, 0, -1.0], [0, 1.0, 0]])                     # jogo → Blender
B = lambda p: PB @ np.asarray(p, float)
J = lambda p: PB.T @ np.asarray(p, float)

lim = lambda x, a=0.0, b=1.0: min(b, max(a, x))
suave = lambda t, a, b: (lambda x: x * x * (3 - 2 * x))(lim((t - a) / (b - a)))           # 0 antes de a, 1 depois de b
pulso = lambda t, a, b, c, d: suave(t, a, b) * (1 - suave(t, c, d))
mix = lambda a, b, k: np.asarray(a, float) * (1 - k) + np.asarray(b, float) * k


# ───────────────────────── rotações em lote (w, x, y, z) ─────────────────────────
def slerp(a, b, k):
    d = (a * b).sum(-1, keepdims=True); b = np.where(d < 0, -b, b); d = np.clip(np.abs(d), 0, 1); t = np.arccos(d); s = np.sin(t); perto = s < 1e-4; s = np.where(perto, 1, s); k = np.asarray(k)[..., None] if np.ndim(k) else k
    r = np.where(perto, a * (1 - k) + b * k, (np.sin((1 - k) * t) * a + np.sin(k * t) * b) / s); return r / np.linalg.norm(r, axis=-1, keepdims=True)


def mat(q):
    w, x, y, z = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


quat = lambda R: np.array(Matrix(R.tolist()).to_quaternion())
gira = lambda eixo, a: mat(np.array([math.cos(a / 2), *(np.asarray(eixo, float) / np.linalg.norm(eixo) * math.sin(a / 2))]))


def entre(a, b):
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b); c = np.cross(a, b); d = float(a @ b)
    if d < -0.9999:
        return gira(np.cross(a, [1, 0, 0]) if abs(a[0]) < 0.9 else np.cross(a, [0, 1, 0]), math.pi)
    X = np.array([[0, -c[2], c[1]], [c[2], 0, -c[0]], [-c[1], c[0], 0]]); return np.eye(3) + X + X @ X / (1 + d)


def base(d, n):
    d = np.asarray(d, float) / np.linalg.norm(d); n = np.asarray(n, float); n = n - (n @ d) * d; n /= np.linalg.norm(n); return np.stack([d, n, np.cross(d, n)], 1)


# ───────────────────────── cenário ─────────────────────────
def abrir(cenario):
    bpy.ops.wm.open_mainfile(filepath=str(PASTA / "cenarios" / f"{cenario}.blend")); sc = bpy.context.scene; info = json.loads((PASTA / "cenarios" / f"{cenario}.json").read_text())
    for o in list(bpy.data.objects):
        if o.type == "CAMERA":
            bpy.data.objects.remove(o, do_unlink=True)
    return sc, info


def tirar(*nomes):
    """Some com partes do cenário pelo nome do nó (parede entre a câmera e a cena, por exemplo)."""
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.rstrip("0123456789.") in nomes:
            o.hide_render = True


def ceu(sc, cores, forca=1.0):
    """Céu em degradê: [(altura −1 a 1, cor em sRGB)…] do chão ao alto."""
    m = bpy.data.worlds.new("ceu"); sc.world = m; m.use_nodes = True; nt = m.node_tree; bg = next(n for n in nt.nodes if n.type == "BACKGROUND"); g = nt.nodes.new("ShaderNodeTexCoord"); x = nt.nodes.new("ShaderNodeSeparateXYZ"); r = nt.nodes.new("ShaderNodeValToRGB"); k = nt.nodes.new("ShaderNodeMapRange")
    nt.links.new(g.outputs["Generated"], x.inputs[0]); nt.links.new(x.outputs[2], k.inputs[0]); k.inputs[1].default_value = -1; k.inputs[2].default_value = 1; nt.links.new(k.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = forca; e = r.color_ramp.elements
    while len(e) < len(cores):
        e.new(0.5)
    for q, (h, c) in zip(e, cores):
        q.position = (h + 1) / 2; q.color = (*linear(c), 1)
    return bg


def linear(c):
    v = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in v]


def luz(sc, tipo, p, forca, cor="#fff1dc", alvo=None, tam=0.3, abre=60, mole=0.6):
    d = bpy.data.lights.new("filme", {"ponto": "POINT", "foco": "SPOT", "area": "AREA", "sol": "SUN"}[tipo]); d.energy = forca; d.color = linear(cor); o = bpy.data.objects.new("filme", d); sc.collection.objects.link(o); o.location = B(p)
    if tipo == "area":
        d.shape = "RECTANGLE"; d.size, d.size_y = (tam, tam) if np.ndim(tam) == 0 else tam
    elif tipo == "sol":
        d.angle = tam
    else:
        d.shadow_soft_size = tam
    if tipo == "foco":
        d.spot_size = math.radians(abre); d.spot_blend = mole
    if alvo is not None:
        mirar(o, p, alvo)
    return o


def mirar(o, p, alvo, eixo="Z"):
    o.location = B(p); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector(B(p) - B(alvo)).to_track_quat(eixo, "Y")


def camera(sc, fov=36, abertura=2.8):
    c = bpy.data.cameras.new("filme"); c.sensor_fit = "VERTICAL"; c.angle = math.radians(fov); c.clip_start = 0.05; c.clip_end = 200; o = bpy.data.objects.new("filme", c); sc.collection.objects.link(o); sc.camera = o; c.dof.use_dof = abertura > 0; c.dof.aperture_fstop = max(abertura, 0.1); return o


def na_mao(t, f=1.0, s=0.0):
    """Balanço leve de câmera na mão: três senos sem relação entre si."""
    k = lambda a, b: math.sin(t * a + s) * 0.6 + math.sin(t * b + s * 2.3 + 1.7) * 0.4; return np.array([k(0.9, 2.1), k(1.1, 2.7) * 0.8, k(0.7, 1.9) * 0.4]) * 0.012 * f


def enquadrar(o, p, alvo, foco=None, fov=None, gira_=0.0):
    p, alvo = np.asarray(p, float), np.asarray(alvo, float); mirar(o, p, alvo)
    if gira_:
        o.rotation_quaternion = o.rotation_quaternion @ Quaternion((0, 0, 1), gira_)
    o.data.dof.focus_distance = float(np.linalg.norm((alvo if foco is None else np.asarray(foco, float)) - p))
    if fov:
        o.data.angle = math.radians(fov)


# ───────────────────────── objetos de cena ─────────────────────────
class Objeto:
    """Objeto de peças.blend (nó inteiro), posto na cena por matriz a cada quadro."""

    def __init__(s, sc, nome, esc=1.0, arquivo="objetos"):
        s.esc = esc
        with bpy.data.libraries.load(str(PASTA / "cenarios" / f"{arquivo}.blend"), link=False) as (de, para):
            para.objects = [n for n in de.objects if (n.startswith("Coroa_") if nome == "coroa" else n.rstrip("0123456789.") == nome or n[:-3] == nome)]
        s.o = [o for o in para.objects if o is not None]; s.raiz = bpy.data.objects.new(nome, None); sc.collection.objects.link(s.raiz)
        for o in s.o:
            sc.collection.objects.link(o); o.hide_render = False; o.parent = s.raiz; o.matrix_parent_inverse = Matrix(); o.location = (0, 0, 0)
            if nome != "coroa":
                o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, 0)

    def matriz(s, M):
        s.raiz.matrix_world = Matrix(np.asarray(M).tolist())

    def em(s, p, ry=0.0, rx=0.0, rz=0.0, esc=None):
        e = s.esc if esc is None else esc; R = gira((0, 0, 1), ry) @ gira((1, 0, 0), rx) @ gira((0, -1, 0), rz); M = np.eye(4); M[:3, :3] = R * e; M[:3, 3] = B(p); s.matriz(M)

    def some(s, sim=True):
        for o in s.o:
            o.hide_render = sim


# ───────────────────────── ator ─────────────────────────
BRACO = {l: [f"{o}_{l}" for o in ("clavicle", "upperarm", "lowerarm", "hand")] + [f"{d}_0{n}_{l}" for d in ("thumb", "index", "middle", "ring", "pinky") for n in (1, 2, 3)] for l in "lr"}
PARTES = {"braços": BRACO["l"] + BRACO["r"], "braço_l": BRACO["l"], "braço_r": BRACO["r"], "pernas": [f"{o}_{l}" for o in ("thigh", "calf", "foot", "ball") for l in "lr"], "tronco": ["spine_01", "spine_02", "spine_03", "neck_01", "Head"], "cabeça": ["neck_01", "Head"]}


class Ator:
    def __init__(s, sc, nome, x=0.0, z=0.0, ry=0.0, y=0.0, esc=ESCALA, faixa=False, semente=None):
        with bpy.data.libraries.load(str(PASTA / "atores" / f"{nome}.blend"), link=False) as (de, para):
            para.objects = list(de.objects)
        os_ = [o for o in para.objects if o is not None]; s.nome = nome; s.arm = next(o for o in os_ if o.type == "ARMATURE"); s.malhas = [o for o in os_ if o.type == "MESH"]; s.raiz = bpy.data.objects.new(nome, None); sc.collection.objects.link(s.raiz); s.esc = esc
        for o in os_:
            sc.collection.objects.link(o)
        s.arm.parent = s.raiz; s.arm.matrix_parent_inverse = Matrix(); s.arm.location = (0, 0, 0)
        d = np.load(PASTA / "atores" / f"{nome}.npz"); s.d = {k: d[k] for k in d.files}; s.n = [str(o) for o in s.d["ossos"]]; s.i = {o: k for k, o in enumerate(s.n)}; s.pai = s.d["pai"]; s.R0, s.H0 = s.d["R"], s.d["H"]; s.pb = [s.arm.pose.bones[o] for o in s.n]
        for p in s.pb:
            p.rotation_mode = "QUATERNION"
        s.L = np.array([s.R0[s.pai[k]].T @ s.R0[k] if s.pai[k] >= 0 else s.R0[k] for k in range(len(s.n))]); s.D = np.array([s.R0[s.pai[k]].T @ (s.H0[k] - s.H0[s.pai[k]]) if s.pai[k] >= 0 else s.H0[k] for k in range(len(s.n))])
        s.chaves = [o.data.shape_keys.key_blocks for o in s.malhas if o.data.shape_keys]; s.faixa(faixa); s.lugar(x, z, ry, y); s.sem = zlib_crc(nome) if semente is None else semente; s.pisca = piscadas(s.sem); s.limpo()

    def limpo(s):
        s.q = np.tile([1.0, 0, 0, 0], (len(s.n), 1)); s.l = np.zeros(3); s.f = {}

    def faixa(s, aparece):
        for o in s.malhas:
            if o.name.startswith("Faixa_"):
                o.hide_render = not aparece

    def lugar(s, x, z, ry=0.0, y=0.0):
        s.pos, s.ry = np.array([x, y, z], float), ry; s.Rr = gira((0, 0, 1), ry); s.Tr = B(s.pos); s.raiz.location = s.Tr; s.raiz.rotation_euler = (0, 0, ry); s.raiz.scale = (s.esc,) * 3

    # ── gestos ──
    def tempo(s, gesto):
        return (len(s.d["q_" + gesto]) - 1) / GESTOS_FPS

    def amostra(s, gesto, t, laco=True):
        q, l = s.d["q_" + gesto], s.d["l_" + gesto]; n = len(q) - 1; f = max(0.0, t * GESTOS_FPS); f = f % n if laco else min(f, n - 1e-6); i = int(f); k = f - i; return slerp(q[i].astype(float), q[i + 1].astype(float), k), l[i] * (1 - k) + l[i + 1] * k

    def gesto(s, nome, t, peso=1.0, partes=None, laco=True):
        """Mistura um gesto sobre a pose atual; `partes` limita aos ossos daquele grupo."""
        if peso <= 0:
            return s
        q, l = s.amostra(nome, t, laco); m = np.ones(len(s.n)) * peso
        if partes:
            quais = set(sum((PARTES[p] for p in ([partes] if isinstance(partes, str) else partes)), [])); m = m * np.array([o in quais for o in s.n])
        s.q = slerp(s.q, q, m); s.l = s.l if partes else s.l * (1 - peso) + l * peso; return s

    def velocidade(s, gesto):
        """Metros por segundo em que os pés não escorregam: a velocidade do pé apoiado, tirada da própria animação."""
        v, ant = [], None; g = (s.q, s.l)
        for k in range(len(s.d["q_" + gesto]) - 1):
            s.q, s.l = s.d["q_" + gesto][k].astype(float), s.d["l_" + gesto][k]; s.fk(); p = [s.T[s.i[f"ball_{l}"]].copy() for l in "lr"]
            if ant is not None:
                a = min((0, 1), key=lambda i: p[i][2]); v.append((p[a] - ant[a])[1] * GESTOS_FPS)
            ant = p
        s.q, s.l = g; return float(np.median(v)) * s.esc

    # ── esqueleto no espaço da armadura ──
    def fk(s):
        n = len(s.n); s.W, s.T = np.empty((n, 3, 3)), np.empty((n, 3)); s.ordem = getattr(s, "ordem", None) or sorted(range(n), key=lambda k: s.prof(k))
        for k in s.ordem:
            p = s.pai[k]; R = mat(s.q[k]); d = R0l = s.R0[k] @ s.l if s.n[k] == "pelvis" else 0
            if p < 0:
                s.W[k], s.T[k] = s.R0[k] @ R, s.H0[k] + d
            else:
                s.W[k], s.T[k] = s.W[p] @ s.L[k] @ R, s.T[p] + s.W[p] @ s.D[k] + (s.W[p] @ s.R0[p].T @ d if s.n[k] == "pelvis" else 0)
        del R0l; return s

    def prof(s, k):
        r = 0
        while s.pai[k] >= 0:
            k = s.pai[k]; r += 1
        return r

    def volta(s, k, W):
        """Guarda a rotação local do osso k para que a rotação dele no corpo seja W (com o pai como está em s.W)."""
        p = s.pai[k]; s.q[k] = quat((s.W[p] @ s.L[k]).T @ W if p >= 0 else s.R0[k].T @ W)

    no_corpo = lambda s, p: s.Rr.T @ (B(p) - s.Tr) / s.esc
    no_mundo = lambda s, v: J(s.Tr + s.Rr @ (np.asarray(v) * s.esc))

    def onde(s, osso, desloca=(0, 0, 0)):
        """Posição (no referencial do jogo) de um ponto preso ao osso; `desloca` em metros nos eixos do corpo em repouso."""
        k = s.i[osso]; return s.no_mundo(s.T[k] + s.W[k] @ s.R0[k].T @ B(desloca))

    def matriz(s, osso, M0):
        """Matriz no mundo do Blender de algo cuja posição no corpo em repouso é M0 (4×4, armadura)."""
        k = s.i[osso]; A = np.eye(4); A[:3, :3] = s.W[k] @ s.R0[k].T; A[:3, 3] = s.T[k] - A[:3, :3] @ s.H0[k]; G = np.eye(4); G[:3, :3] = s.Rr * s.esc; G[:3, 3] = s.Tr; return G @ A @ M0

    def girar(s, osso, eixo, graus):
        """Gira um osso (e o que vem depois dele) em torno de um eixo do corpo: x lateral, y vertical, z para a frente."""
        s.fk(); k = s.i[osso]; s.volta(k, gira(B(eixo), math.radians(graus)) @ s.W[k]); return s

    def membro(s, ossos, alvo, polo=None, peso=1.0, ponta=None, estica=0.992):
        """Cinemática inversa de dois ossos até um ponto do mundo. `ponta`: rotação da mão ou do pé no mundo do jogo (3×3), ou None para manter."""
        if peso <= 0:
            return s
        s.fk(); a, b, c = (s.i[o] for o in ossos); S, E0, M0 = s.T[a], s.T[b], s.T[c]; T = s.no_corpo(alvo); L1, L2 = np.linalg.norm(E0 - S), np.linalg.norm(M0 - E0); d = T - S; L = np.linalg.norm(d); u = d / L; L = min(L, (L1 + L2) * estica)
        x = (L1 ** 2 - L2 ** 2 + L * L) / (2 * L); h = math.sqrt(max(L1 ** 2 - x * x, 1e-8)); p = (E0 - S) if polo is None else s.Rr.T @ B(polo); p = p - (p @ u) * u; p = p / max(np.linalg.norm(p), 1e-9); E = S + u * x + p * h; M = S + u * L
        g = [s.q[k].copy() for k in (a, b, c)]; D1 = entre(E0 - S, E - S); W1 = D1 @ s.W[a]; D2 = entre(D1 @ (M0 - E0), M - E) @ D1; W2 = D2 @ s.W[b]; W3 = D2 @ s.W[c] if ponta is None else ponta(s, c); s.volta(a, W1); s.W[a] = W1; s.volta(b, W2); s.W[b] = W2; s.volta(c, W3)
        for k, q in zip((a, b, c), g):
            s.q[k] = slerp(q, s.q[k], peso)
        return s

    def mao(s, l, alvo, polo=None, peso=1.0, dedos=None, palma=None):
        """Leva o pulso ao ponto; `dedos` e `palma`: direções no mundo do jogo."""
        def ponta(a, k):
            f = a.H0[a.i[f"middle_01_{l}"]] - a.H0[k]; u, w = a.H0[a.i[f"index_01_{l}"]] - a.H0[k], a.H0[a.i[f"pinky_01_{l}"]] - a.H0[k]; n = np.cross(u, w) * (-1 if l == "l" else 1); return a.Rr.T @ base(B(dedos), B(palma)) @ base(f, n).T @ a.R0[k]
        return s.membro((f"upperarm_{l}", f"lowerarm_{l}", f"hand_{l}"), alvo, polo, peso, ponta if dedos is not None else None)

    def pe(s, l, alvo, polo=(0, 0, 1), peso=1.0, plano=True):
        def ponta(a, k):
            return a.R0[k]
        r = s.membro((f"thigh_{l}", f"calf_{l}", f"foot_{l}"), alvo, s.Rr_jogo(polo), peso, ponta if plano else None); return r

    Rr_jogo = lambda s, v: J(s.Rr @ B(v))

    def fechar_mao(s, l, k, dedos=("index", "middle", "ring", "pinky")):
        """Fecha (k de 0 a 1) os dedos além do que o gesto já fecha, dobrando cada falange em torno do eixo da mão."""
        s.fk(); h = s.i[f"hand_{l}"]; e = s.W[h] @ s.R0[h].T @ (s.H0[s.i[f"index_01_{l}"]] - s.H0[s.i[f"pinky_01_{l}"]]); e /= np.linalg.norm(e)
        for d in dedos:
            for n, g in ((1, 55), (2, 70), (3, 45)):
                s.fk(); o = s.i[f"{d}_0{n}_{l}"]; s.volta(o, gira(e, math.radians(g * k) * (1 if l == "l" else -1)) @ s.W[o])
        return s

    def olhar(s, ponto, peso=1.0, giro=62, sobe=28):
        """Vira pescoço e cabeça para um ponto do mundo, dentro do que um pescoço alcança."""
        if peso <= 0:
            return s
        s.fk(); h, p = s.i["Head"], s.i["neck_01"]; f = s.W[h] @ s.R0[h].T @ np.array([0, -1.0, 0]); d = s.no_corpo(ponto) - (s.T[h] + s.W[h] @ s.R0[h].T @ np.array([0, -0.08, 0.09])); d /= np.linalg.norm(d); c = s.W[s.i["spine_03"]] @ s.R0[s.i["spine_03"]].T @ np.array([0, -1.0, 0])
        yaw = lambda v: math.atan2(v[0], -v[1]); pit = lambda v: math.asin(lim(v[2], -1, 1)); dif = lambda a: (a + math.pi) % (2 * math.pi) - math.pi; alvo_y = lim(dif(yaw(d) - yaw(c)), -math.radians(giro), math.radians(giro)) + yaw(c); alvo_p = lim(pit(d), -math.radians(sobe), math.radians(sobe))
        dy, dp = dif(alvo_y - yaw(f)) * peso, (alvo_p - pit(f)) * peso; W0 = s.W.copy()
        for k, q in ((p, 0.4), (h, 1.0)):
            a = yaw(f) + dy * q; lat = np.array([math.cos(a), math.sin(a), 0]); s.fk(); s.volta(k, gira(lat, -dp * q) @ gira((0, 0, 1), dy * q) @ W0[k])
        return s

    # ── rosto ──
    def rosto(s, **k):
        for n, v in k.items():
            s.f[n] = max(s.f.get(n, 0.0), v)
        return s

    def fala(s, voz, t):
        """Boca acompanhando a gravação: `voz` vem de `Voz`."""
        a, o, e, m = voz(t); return s.rosto(boca_aberta=a, boca_o=o, boca_e=e, boca_m=m)

    def aplicar(s, t, fechado=0.0, pisca=1.0):
        s.fk(); p = max(fechado, s.pisca(t) * pisca)
        for b, q in zip(s.pb, s.q):
            b.rotation_quaternion = q
        s.pb[s.i["pelvis"]].location = s.l; v = {**s.f}; v["piscar"] = max(v.get("piscar", 0), p); v["olhos_abertos"] = v.get("olhos_abertos", 0) * (1 - v["piscar"])
        for ks in s.chaves:
            for kb in ks:
                if kb.name != "Basis":
                    kb.value = lim(v.get(kb.name, 0.0), 0, kb.slider_max)
        return s


def zlib_crc(t):
    import zlib
    return zlib.crc32(t.encode()) % 100000


def piscadas(semente):
    """Pisca a cada 2 a 5 segundos, sempre nos mesmos instantes para a mesma semente."""
    g = np.random.default_rng(semente); ts, t = [], g.uniform(0.6, 2.5)
    while t < 60:
        ts.append(t); t += g.uniform(1.9, 4.8)
    ts = np.array(ts)

    def f(t):
        d = t - ts; d = d[(d >= 0) & (d < 0.24)]; return 0.0 if not len(d) else float(min(1, d[0] / 0.07) if d[0] < 0.11 else max(0, 1 - (d[0] - 0.11) / 0.13))
    return f


class Voz:
    """Abertura da boca tirada da gravação da fala: volume para abrir, brilho do som para arredondar (o, u) ou esticar (e, i)."""

    def __init__(s, fala, inicio):
        s.ini = inicio; r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(VOZES / f"{fala}.mp3"), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout; x = np.frombuffer(r, np.float32); passo = 160; n = 512; s.dur = len(x) / 16000
        k = max(1, (len(x) - n) // passo); q = np.stack([x[i * passo:i * passo + n] for i in range(k)]) * np.hanning(n); e = np.sqrt((q ** 2).mean(1)); F = np.abs(np.fft.rfft(q, axis=1)); fr = np.fft.rfftfreq(n, 1 / 16000); voz = (fr > 250) & (fr < 3600); c = (F[:, voz] * fr[voz]).sum(1) / np.maximum(F[:, voz].sum(1), 1e-9)
        alto = np.percentile(e, 92); v = np.clip((e / max(alto, 1e-9) - 0.06) / 0.80, 0, 1) ** 0.75; a = np.zeros(k)                          # abre depressa, fecha um pouco mais devagar
        for i in range(k):
            ant = a[i - 1] if i else 0; a[i] = ant + (v[i] - ant) * (0.42 if v[i] > ant else 0.24)
        s.a = a; s.c = np.convolve(np.pad(np.clip((c - 900) / 900, -1, 1), 4, mode="edge"), np.ones(9) / 9, "valid")

    def __call__(s, t):
        f = (t - s.ini) * 100
        if f < 0 or f >= len(s.a) - 1:
            return 0.0, 0.0, 0.0, 0.0
        i = int(f); k = f - i; a = s.a[i] * (1 - k) + s.a[i + 1] * k; c = s.c[i] * (1 - k) + s.c[i + 1] * k; return 0.62 * a * (1 - 0.35 * abs(c)), 0.75 * a * max(0, -c), 0.70 * a * max(0, c), 0.55 * max(0, 1 - a * 6)

    falando = lambda s, t: pulso(t, s.ini - 0.15, s.ini + 0.1, s.ini + s.dur - 0.1, s.ini + s.dur + 0.3)


class Coroa:
    """A coroa da cerimônia, assentada em cada avatar como em Coroacao.tsx, ou solta no ar e no chão."""

    def __init__(s, sc, ator):
        s.ob = Objeto(sc, "coroa"); s.a = ator; ay, az, ae, inc = COROA[ator.nome]; M = np.eye(4); M[:3, :3] = gira((1, 0, 0), inc) * ae; M[:3, 3] = B((0, CABECA[ator.nome] + ay, az)); s.M0 = M

    def na_cabeca(s, sobe=0.0, torta=0.0):
        G = s.a.matriz("Head", s.M0 @ np.block([[gira((0, 1, 0), torta), np.zeros((3, 1))], [np.zeros((1, 3)), np.ones((1, 1))]])); G = G.copy(); G[2, 3] += sobe; s.ob.matriz(G); return G


# ───────────────────────── filmagem ─────────────────────────
def configurar(sc, larg=1280, alt=720, amostras=2, previa=False):
    r = sc.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y = larg, alt; r.resolution_percentage = 100; r.use_persistent_data = True; r.film_transparent = False; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.image_settings.compression = 30; r.fps = FPS
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; c = sc.cycles; c.device = "CPU"; c.samples = amostras; c.use_adaptive_sampling = False; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_input_passes = "RGB_ALBEDO_NORMAL"; c.denoising_quality = "FAST" if previa else "HIGH"
    c.max_bounces = 3; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 2; c.transparent_max_bounces = 8; c.sample_clamp_indirect = 3.0; c.sample_clamp_direct = 0.0; c.caustics_reflective = c.caustics_refractive = False; c.seed = 7; c.use_animated_seed = False; c.use_light_tree = True
    c.use_fast_gi = True; c.ao_bounces_render = 1                            # do segundo rebatimento em diante, sombra de contato: metade do tempo, sem diferença visível


def caixa(sc, coisas):
    """Retângulo da tela (x0, y0, x1, y1, de 0 a 1 a partir de baixo) que os atores e objetos ocupam neste quadro."""
    dg = bpy.context.evaluated_depsgraph_get(); c = sc.camera; V = np.array(c.calc_matrix_camera(dg, x=sc.render.resolution_x, y=sc.render.resolution_y)) @ np.array(c.matrix_world.inverted()); L = []
    for o in sum((x.malhas if isinstance(x, Ator) else [m for m in x.o if m.type == "MESH"] if isinstance(x, Objeto) else [x] for x in coisas), []):
        if not o.hide_render:
            e = o.evaluated_get(dg); v = np.empty(len(e.data.vertices) * 3, np.float32); e.data.vertices.foreach_get("co", v); v = np.c_[v.reshape(-1, 3), np.ones(len(v) // 3)] @ (V @ np.array(e.matrix_world)).T; v = v[v[:, 3] > 0.01]; L.append(v[:, :2] / v[:, 3:] * 0.5 + 0.5)
    p = np.concatenate(L); return [float(x) for x in np.clip([*p.min(0), *p.max(0)], 0, 1)]


def medir(sc, quadro, de, ate, arq):
    """Guarda as caixas de um plano inteiro (sem filmar nada): é com elas que os outros avatares sabem onde o primeiro estava."""
    r = {}
    for k in range(de, ate):
        quadro(k / FPS); r[k] = caixa(sc, quadro.quem)
    arq.parent.mkdir(parents=True, exist_ok=True); tmp = arq.with_name(f".{os.getpid()}.json"); tmp.write_text(json.dumps(r)); tmp.replace(arq)


def colar(base, novo, c, sai, margem):
    """Põe a região filmada por cima do quadro do primeiro avatar, com a borda esfumada."""
    from PIL import Image
    a, b = (np.asarray(Image.open(x).convert("RGB"), np.float32) for x in (base, novo)); h, w = a.shape[:2]; x = (np.arange(w) + 0.5) / w; y = 1 - (np.arange(h) + 0.5) / h; m = margem * 0.8
    rampa = lambda v, i, f: np.clip(np.minimum((v - i) / m if i > 0 else 1.0, (f - v) / m if f < 1 else 1.0), 0, 1) * np.ones_like(v)
    k = (rampa(x, c[0], c[2])[None, :] * rampa(y, c[1], c[3])[:, None])[..., None]; k = k * k * (3 - 2 * k); Image.fromarray((a * (1 - k) + b * k + 0.5).astype(np.uint8)).save(sai, compress_level=3)


def filmar(sc, quadro, de, ate, pasta, passo=1, base=None, margem=0.05):
    """Calcula os quadros que ainda não existem: se a máquina parar, recomeça de onde estava.
    Com `base` (pasta do primeiro avatar, já filmada), só a região em que quem joga aparece é refeita: o resto da imagem é igual."""
    import time
    pasta = Path(pasta); pasta.mkdir(parents=True, exist_ok=True); t0 = time.time(); n = 0; falta = [k for k in range(de, ate, passo) if not (pasta / f"{k:04d}.png").exists()]; r = sc.render
    caixas = json.loads((base / "caixas.json").read_text()) if base else None
    for k in falta:
        quadro(k / FPS); tmp = pasta / f".{k:04d}.png"; r.filepath = str(tmp); c = None
        if base:
            p, q = caixa(sc, quadro.quem), caixas[str(k)]; c = [max(0, min(p[0], q[0]) - margem), max(0, min(p[1], q[1]) - margem), min(1, max(p[2], q[2]) + margem), min(1, max(p[3], q[3]) + margem)]; r.use_border = True; r.use_crop_to_border = False; r.border_min_x, r.border_min_y, r.border_max_x, r.border_max_y = c
        bpy.ops.render.render(write_still=True)
        if c:
            colar(base / f"{k:04d}.png", tmp, c, tmp, margem)
        tmp.replace(pasta / f"{k:04d}.png"); n += 1
        if n in (1, 5) or n % 25 == 0:
            print(f"{pasta.name}: {n} de {len(falta)} quadros, {(time.time() - t0) / n:.1f} s cada", flush=True)
    print(f"{pasta.name}: pronto, {len(falta)} quadros em {time.time() - t0:.0f} s", flush=True)
