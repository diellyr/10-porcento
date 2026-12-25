"""Cena no Blender para o cálculo da luz (assar.py) e para a prévia (previa.py): malhas, luzes, céu e câmera do jogo."""
from __future__ import annotations

import math

import numpy as np

from malha import MEDIAS, hexa, lin

SOL = np.array([-14, 15, 10], float) / np.linalg.norm([-14, 15, 10])                # mesma direção da luz principal do jogo (World3D.tsx)
COR_SOL, FORCA_SOL = np.array([1.0, 0.80, 0.58]), 0.86                              # radiância de uma superfície branca de frente para ela
B = lambda a: np.stack([a[..., 0], -a[..., 2], a[..., 1]], -1)                      # jogo → Blender
_T = np.array(list(MEDIAS.values()))
CAMPOS = ("v", "t", "n", "uv", "cor", "asp", "met", "cam", "bri", "inset", "med", "passa", "fixa")


def para_dentro(v, t, n, maximo=0.02, parte=0.3):
    """Ponto onde se mede a luz de cada vértice: um pouco para dentro das faces dele, sem sair da superfície (na quina, a peça vizinha taparia tudo)."""
    c = v[t].mean(1); s, k = np.zeros_like(v), np.zeros(len(v))
    for i in range(3):
        np.add.at(s, t[:, i], c); np.add.at(k, t[:, i], 1)
    d = (s / np.maximum(k, 1)[:, None] - v) * (k > 0)[:, None]; d -= n * (d * n).sum(1, keepdims=True); r = np.linalg.norm(d, axis=1, keepdims=True); return v + d * np.minimum(parte, maximo / np.maximum(r, 1e-9))


def juntar(partes, medias_arte=None):
    """Lista de peças → um conjunto de vetores; `med` é a cor média de cada vértice, para a luz rebatida; `fixa` é (luz, chave) dada à mão, ou −1."""
    base, r = 0, {k: [] for k in CAMPOS}
    for p in partes:
        k = len(p["v"]); m = _T[p["cam"]] * p["cor"] if p["cam"] < len(_T) else np.broadcast_to((medias_arte or {}).get(p.get("arte"), np.full(3, 0.4)), (k, 3))
        for c in ("v", "n", "uv", "cor", "asp", "met"):
            r[c].append(p[c])
        r["t"].append(p["t"] + base); r["cam"].append(np.full(k, p["cam"])); r["bri"].append(np.full(k, p["bri"])); r["inset"].append(para_dentro(p["v"], p["t"], p["n"])); r["med"].append(m); r["passa"].append(np.full(k, bool(p.get("passa")))); r["fixa"].append(np.tile(np.array(p.get("fixa", (-1, -1)), float), (k, 1))); base += k
    return {k: np.concatenate(a) for k, a in r.items()}


def objeto(bpy, nome, v, t, mats, col):
    me = bpy.data.meshes.new(nome); me.vertices.add(len(v)); me.vertices.foreach_set("co", B(v).astype(np.float32).ravel()); me.loops.add(len(t) * 3); me.loops.foreach_set("vertex_index", t.astype(np.int32).ravel()); me.polygons.add(len(t)); me.polygons.foreach_set("loop_start", (np.arange(len(t)) * 3).astype(np.int32)); me.update(calc_edges=True)
    for m in mats:
        me.materials.append(m)
    o = bpy.data.objects.new(nome, me); col.objects.link(o); return o


def atributo(me, nome, dado):
    if dado.ndim == 1:
        a = me.attributes.new(nome, "FLOAT", "POINT"); a.data.foreach_set("value", dado.astype(np.float32)); return
    a = me.attributes.new(nome, "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.c_[dado, np.ones(len(dado))].astype(np.float32).ravel())


def nova(bpy):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.use_adaptive_sampling = False; sc.render.use_persistent_data = True; sc.cycles.max_bounces = 5; sc.cycles.diffuse_bounces = 5; sc.cycles.sample_clamp_indirect = 4.0; return sc


def luzes(bpy, sala, col):
    """Sol, céu e luminárias da sala. Devolve (sol, fundo, lista de luminárias)."""
    from mathutils import Vector
    sc = bpy.context.scene; mundo = bpy.data.worlds.new("ceu"); mundo.use_nodes = True; sc.world = mundo; bg = mundo.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.70, 0.80, 1.0, 1)
    sol = bpy.data.lights.new("sol", "SUN"); sol.angle = math.radians(5); sol.color = COR_SOL; o = bpy.data.objects.new("sol", sol); o.rotation_euler = Vector(B(SOL)).to_track_quat("Z", "Y").to_euler(); col.objects.link(o); lamp = []
    for l in sala.luzes:
        d = bpy.data.lights.new("l", {"ponto": "POINT", "area": "AREA", "foco": "SPOT"}[l["tipo"]]); d.color = l["cor"]; d.energy = l["forca"]; o = bpy.data.objects.new("l", d); o.location = B(np.array(l["p"])); col.objects.link(o); lamp.append(o); o.visible_camera = False
        if l["tipo"] == "area":
            d.shape = "RECTANGLE"; d.size, d.size_y = l["tam"]
        else:
            d.shadow_soft_size = l["tam"][0]
        if l["tipo"] == "foco":
            d.spot_size = math.radians(l["tam"][1] if l["tam"][1] > 2 else 70); d.spot_blend = 0.6
        if l["alvo"]:
            o.rotation_euler = Vector(B(np.array(l["p"]) - np.array(l["alvo"]))).to_track_quat("Z", "Y").to_euler()
    return sol, bg, lamp


def camera(bpy, col, dist=15.5, pol=0.95, az=0.62, alvo=(0, 0.7, 0), fov=32, w=1200, h=860, nome="cam"):
    from mathutils import Vector
    p = np.array(alvo) + dist * np.array([math.sin(pol) * math.sin(az), math.cos(pol), math.sin(pol) * math.cos(az)]); c = bpy.data.cameras.new(nome); c.sensor_fit = "VERTICAL"; c.angle = math.radians(fov); o = bpy.data.objects.new(nome, c); o.location = B(p); o.rotation_euler = Vector(B(p - np.array(alvo))).to_track_quat("Z", "Y").to_euler(); col.objects.link(o); sc = bpy.context.scene; sc.camera = o; sc.render.resolution_x, sc.render.resolution_y = w, h; return o


__all__ = ["B", "CAMPOS", "COR_SOL", "FORCA_SOL", "SOL", "atributo", "camera", "hexa", "juntar", "lin", "luzes", "nova", "objeto"]
