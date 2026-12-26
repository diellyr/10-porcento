"""Prévia por ray tracing com a câmera do jogo, texturas e gráficos: serve para acertar a composição antes de calcular os mapas de luz."""
from __future__ import annotations

import math
import os
from pathlib import Path

import numpy as np

import cena
from malha import CAMADAS, srgb

PUB = Path(__file__).resolve().parents[3] / "public" / "jogo" / "3d" / "salas"


def montar(sala, folha, ceu=1.0, baixar=("S", "E"), extras=None):
    """Sala inteira numa cena nova do Blender: peças, materiais, luzes e céu. Devolve (cena, coleção)."""
    import bpy
    extras = extras or os.environ.get("MEUS10_EXTRAS", "estoque,semcarrao").split(",")
    sc = cena.nova(bpy); col = sc.collection; cor = bpy.data.images.load(str(PUB / "texturas-cor.webp")); nx = 6; ny = -(-len(CAMADAS) // nx); px = np.empty(cor.size[0] * cor.size[1] * 4, np.float32); cor.pixels.foreach_get(px); px = px.reshape(cor.size[1], cor.size[0], 4)[::-1]; L = cor.size[0] // nx; mats = {}

    def material(cam, aceso):
        if (cam, aceso) in mats:
            return mats[cam, aceso]
        m = bpy.data.materials.new(f"m{cam}"); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); at = {}
        for k in ("cor", "asp", "met", "bri"):
            at[k] = nt.nodes.new("ShaderNodeAttribute"); at[k].attribute_name = k
        t = nt.nodes.new("ShaderNodeTexImage"); uv = nt.nodes.new("ShaderNodeUVMap"); uv.uv_map = "uv"; nt.links.new(uv.outputs[0], t.inputs[0]); x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1
        if cam == 255:
            t.image = bpy.data.images.load(str(folha)); t.extension = "EXTEND"
        else:
            im = bpy.data.images.new(f"t{cam}", L, L); r, c = cam // nx, cam % nx; im.pixels.foreach_set(px[r * L:(r + 1) * L, c * L:(c + 1) * L][::-1].astype(np.float32).ravel()); im.update(); im.pack(); t.image = im
        nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(at["cor"].outputs["Color"], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Base Color"]); nt.links.new(at["asp"].outputs["Fac"], b.inputs["Roughness"]); nt.links.new(at["met"].outputs["Fac"], b.inputs["Metallic"])
        if cam == CAMADAS.index("ramo"):                                            # o preto em volta das folhas é recortado, como no jogo
            f = nt.nodes.new("ShaderNodeMath"); f.operation = "GREATER_THAN"; f.inputs[1].default_value = 0.10; nt.links.new(t.outputs[0], f.inputs[0]); nt.links.new(f.outputs[0], b.inputs["Alpha"])
        if aceso:
            f = nt.nodes.new("ShaderNodeMath"); f.operation = "MULTIPLY"; f.inputs[1].default_value = 8; nt.links.new(at["bri"].outputs["Fac"], f.inputs[0]); nt.links.new(x.outputs[2], b.inputs["Emission Color"]); nt.links.new(f.outputs[0], b.inputs["Emission Strength"])
        mats[cam, aceso] = m; return m
    grupos = {}
    for p in sala.p:
        if p["no"].startswith("x_") and p["no"][2:] not in extras or p["no"] == "fantasma" and any(x["no"] == "x_carrao" for x in sala.p):
            continue
        grupos.setdefault((p["no"], p["cam"], p["bri"] > 0, bool(p.get("passa"))), []).append(p)
    for (no, cam, aceso, passa), ps in grupos.items():
        m = cena.juntar(ps); v = m["v"].copy(); porta = sala.info.get("porta", "S")
        if no in baixar:
            v[:, 1] -= 2.52
        elif no == "porta" and porta in baixar:
            v[:, 1] -= 3.2
        o = cena.objeto(bpy, f"{no}{cam}", v, m["t"], [material(cam, aceso)], col); o.visible_shadow = not passa; me = o.data; me.normals_split_custom_set_from_vertices(cena.B(m["n"]).tolist()); ul = me.uv_layers.new(name="uv"); q = m["uv"][m["t"].ravel()].copy(); q[:, 1] = 1 - q[:, 1]; ul.data.foreach_set("uv", q.astype(np.float32).ravel())
        for k in ("cor", "asp", "met", "bri"):
            cena.atributo(me, k, m[k])
    sol, bg, _ = cena.luzes(bpy, sala, col); sol.energy = cena.FORCA_SOL * math.pi; bg.inputs[1].default_value = 0.42 * sala.ceu * ceu
    for v, t in () if sala.info.get("externo") else (([(-60, -.21, 60), (60, -.21, 60), (60, -.21, -60), (-60, -.21, -60)], [[0, 1, 2], [0, 2, 3]]),):
        g = cena.objeto(bpy, "chao", np.array(v, float), np.array(t), [], col); mg = bpy.data.materials.new("g"); mg.use_nodes = True; mg.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.16, .16, .18, 1); g.data.materials.append(mg)
    return sc, col


def previa(sala, folha, saida, amostras=40, w=1200, h=860, vista="sala", ceu=1.0, baixar=("S", "E"), extras=None):
    """`folha`: caminho da folha de gráficos desta sala (ou None). `extras`: peças de estado que aparecem (MEUS10_EXTRAS=carrao,degradado…)."""
    import bpy
    sc, col = montar(sala, folha, ceu, baixar, extras)
    V = {"sala": {}, "perto": dict(dist=7.2, pol=1.12, az=0.5, alvo=(-0.6, 0.95, -1.0)), "esq": dict(dist=7.0, pol=1.12, az=0.95, alvo=(-2.6, 1.0, 0.0)), "dir": dict(dist=7.0, pol=1.10, az=0.3, alvo=(2.4, 0.95, -0.8)),
         "mapa": dict(dist=32, alvo=(0, 0, 0)), "corredor": dict(dist=10.5, alvo=(-5.5, 0.4, 0.0)), "praca": dict(dist=11.5, alvo=(0, 0.5, 4.8)), "canto": dict(dist=15.5, alvo=(-10, 0.7, 4.5)), "fundo": dict(dist=15.5, alvo=(-10, 0.7, -4.5)), "gira": dict(dist=15.5, az=-2.3, alvo=(10, 0.7, 4.5))}
    cena.camera(bpy, col, w=w, h=h, **V[vista]); sc.cycles.samples = amostras; sc.cycles.use_denoising = True; sc.view_settings.view_transform = "Standard"; sc.view_settings.exposure = 0.0; sc.render.film_transparent = False; sc.render.image_settings.file_format = "OPEN_EXR"; exr = Path(saida).with_suffix(".exr"); sc.render.filepath = str(exr); bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(str(exr)); a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); a = aces(a.reshape(h, w, 4)[::-1, :, :3] * 0.98); from PIL import Image; Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(saida, quality=90); exr.unlink()


def aces(c):
    """Mesmo mapa de tons do jogo (ACES da three.js)."""
    a = np.array([[.59719, .35458, .04823], [.07600, .90834, .01566], [.02840, .13383, .83777]]); b = np.array([[1.60475, -.53108, -.07367], [-.10208, 1.10813, -.00605], [-.00327, -.07276, 1.07602]]); c = np.maximum(c, 0) / 0.6 @ a.T; c = (c * (c + .0245786) - .000090537) / (c * (.983729 * c + .4329510) + .238081); c = np.clip(c @ b.T, 0, 1); return srgb(c)
