"""Renderiza no Blender (Cycles) um personagem JÁ EXPORTADO — o mesmo GLB que o jogo carrega.

Assim o render nunca mostra algo diferente do que vai para o navegador.

    python tools/blender/renderizar.py <arquivo.glb> <pasta-saida> <prefixo> [vista ...]
        [--amostras 48] [--res 720x900] [--anim Parado] [--quadro 1] [--morfo sorriso=0.6 ...] [--aperto 1.4]

Vistas: frente, tres (3/4), lado, costas, rosto, rosto3, busto, maos. A câmera se ajusta à altura do personagem.
"""
import argparse
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector


def limpar():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def carregar(arq):
    bpy.ops.import_scene.gltf(filepath=str(arq))
    arm = next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)
    # o importador cria uma forma-guia para os ossos; ela não faz parte do personagem
    malhas = [o for o in bpy.data.objects if o.type == "MESH" and (o.parent is not None or arm is None)]
    for o in list(bpy.data.objects):
        if o.type == "MESH" and o not in malhas:
            bpy.data.objects.remove(o, do_unlink=True)
    return arm, malhas


def posar(arm, malhas, anim, quadro, morfos):
    if arm is not None and anim:
        ac = bpy.data.actions.get(anim)
        if ac is None:
            raise SystemExit(f"animação {anim!r} não existe; há: {[a.name for a in bpy.data.actions]}")
        arm.animation_data_create()
        arm.animation_data.action = ac
        if hasattr(arm.animation_data, "action_slot") and ac.slots:
            arm.animation_data.action_slot = ac.slots[0]
    bpy.context.scene.frame_set(quadro)
    for m in malhas:
        if m.data.shape_keys:
            for kb in m.data.shape_keys.key_blocks[1:]:
                kb.value = morfos.get(kb.name, 0.0)
    bpy.context.view_layer.update()


def limites(malhas):
    dg = bpy.context.evaluated_depsgraph_get()
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for m in malhas:
        ev = m.evaluated_get(dg); me = ev.to_mesh()
        for v in me.vertices:
            p = ev.matrix_world @ v.co
            for i in range(3):
                lo[i] = min(lo[i], p[i]); hi[i] = max(hi[i], p[i])
        ev.to_mesh_clear()
    return lo, hi


def estudio(alt, fundo=(0.105, 0.085, 0.16)):
    """Estúdio de personagem: chave quente grande, preenchimento frio, dois recortes e fundo roxo escuro (paleta do jogo)."""
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 8
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    w = bpy.data.worlds.new("mundo"); sc.world = w
    try:
        w.use_nodes = True
    except Exception:
        pass
    bg = w.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (*fundo, 1); bg.inputs[1].default_value = 0.9
    # piso em curva (sem linha de horizonte)
    n, L = 24, alt * 5
    vs, fs = [], []
    for i in range(n + 1):
        t = i / n
        if t < 0.5:
            y, z = -L * 0.6 + (L * 1.0) * (t / 0.5), 0.0
        else:
            a = (t - 0.5) / 0.5 * math.pi / 2; r = L * 0.35
            y, z = L * 0.4 + r * math.sin(a), r - r * math.cos(a)
        vs += [(-L * 1.4, y, z), (L * 1.4, y, z)]
        if i:
            k = 2 * i; fs.append((k - 2, k - 1, k + 1, k))
    vs += [(-L * 1.4, L * 0.75, L * 2), (L * 1.4, L * 0.75, L * 2)]; k = len(vs) - 2; fs.append((k - 2, k - 1, k + 1, k))
    me = bpy.data.meshes.new("fundo"); me.from_pydata(vs, [], fs); o = bpy.data.objects.new("fundo", me); sc.collection.objects.link(o)
    for p in me.polygons:
        p.use_smooth = True
    m = bpy.data.materials.new("fundo"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*[c * 1.15 for c in fundo], 1); b.inputs["Roughness"].default_value = 0.55
    me.materials.append(m)
    return o


def luzes(alvo, alt, giro):
    """Luzes presas à câmera (giro em radianos): o personagem é bem iluminado em qualquer vista."""
    sc = bpy.context.scene
    for o in [o for o in sc.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(o, do_unlink=True)
    e = (alt / 1.8) ** 2
    for nome, (x, y, z), en, cor, tam in (
        ("chave", (-1.5, -2.2, 1.35), 210, (1.0, 0.88, 0.76), 1.5),
        ("preenche", (2.1, -1.7, 0.35), 60, (0.72, 0.80, 1.0), 2.4),
        ("recorte_q", (1.35, 1.7, 1.35), 260, (1.0, 0.80, 0.52), 0.9),
        ("recorte_f", (-1.7, 1.45, 0.9), 150, (0.62, 0.60, 1.0), 1.0),
    ):
        c, s = math.cos(giro), math.sin(giro)
        p = Vector((x * c - y * s, x * s + y * c, z)) * alt * 0.62 + alvo
        ld = bpy.data.lights.new(nome, "AREA"); ld.energy = en * e; ld.color = cor; ld.size = tam * alt * 0.55
        lo = bpy.data.objects.new(nome, ld); lo.location = p; sc.collection.objects.link(lo)
        lo.rotation_euler = (alvo - p).to_track_quat("-Z", "Y").to_euler()


def camera(alvo, dist, giro, elev, lente):
    sc = bpy.context.scene
    cam = bpy.data.objects.get("cam")
    if cam is None:
        cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
    p = alvo + Vector((math.sin(giro) * math.cos(elev), -math.cos(giro) * math.cos(elev), math.sin(elev))) * dist
    cam.location = p; cam.data.lens = lente
    cam.rotation_euler = (alvo - p).to_track_quat("-Z", "Y").to_euler()


def osso(arm, nome):
    b = arm.pose.bones.get(nome) if arm else None
    return arm.matrix_world @ b.head if b else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("glb"); ap.add_argument("saida"); ap.add_argument("prefixo"); ap.add_argument("vistas", nargs="*")
    ap.add_argument("--amostras", type=int, default=48); ap.add_argument("--res", default="720x900")
    ap.add_argument("--anim", default="Parado"); ap.add_argument("--quadro", type=int, default=1)
    ap.add_argument("--morfo", nargs="*", default=[]); ap.add_argument("--aperto", type=float, default=1.0, help="aproxima a câmera (1.4 = 40%% mais perto)")
    ap.add_argument("--livre", help="x,y,z,distancia,giro_graus,elevacao_graus,lente: câmera livre, em metros (vista 'livre')")
    a = ap.parse_args()
    vistas = a.vistas or ["frente", "tres", "lado", "costas", "rosto", "rosto3"]
    morfos = {k: float(v) for k, v in (m.split("=") for m in a.morfo)}
    limpar(); arm, malhas = carregar(a.glb); posar(arm, malhas, a.anim if arm else None, a.quadro, morfos)
    lo, hi = limites(malhas); alt = hi.z - lo.z; meio = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, 0))
    estudio(alt); sc = bpy.context.scene; sc.cycles.samples = a.amostras
    W, H = (int(v) for v in a.res.split("x"))
    cab = osso(arm, "Head") or Vector((0, 0, hi.z - alt * 0.15)); topo = hi.z
    tam = (topo - cab.z) * 1.42; rosto = Vector((cab.x, cab.y, topo - tam * 0.52))
    Path(a.saida).mkdir(parents=True, exist_ok=True)
    corpo = Vector((meio.x, meio.y, lo.z + alt * 0.5))
    V = {
        "frente": (corpo, alt * 2.55, 0.0, 0.05, 50, (W, H)), "tres": (corpo, alt * 2.55, 0.62, 0.10, 50, (W, H)),
        "lado": (corpo, alt * 2.55, math.pi / 2, 0.05, 50, (W, H)), "costas": (corpo, alt * 2.55, math.pi, 0.05, 50, (W, H)),
        "rosto": (rosto, tam * 4.4, 0.0, 0.02, 85, (H, H)), "rosto3": (rosto, tam * 4.4, 0.55, 0.05, 85, (H, H)),
        "busto": (rosto - Vector((0, 0, tam * 0.45)), tam * 6.2, 0.35, 0.03, 75, (H, H)),
        "maos": (Vector((meio.x, meio.y, lo.z + alt * 0.45)), alt * 1.35, 0.45, 0.05, 55, (H, H)),
    }
    if a.livre:
        x, y, z, d, g, e, l = (float(t) for t in a.livre.split(",")); V["livre"] = (Vector((x, y, z)), d, math.radians(g), math.radians(e), l, (H, H))
    for v in vistas:
        alvo, dist, giro, elev, lente, (rw, rh) = V[v]
        camera(alvo, dist / a.aperto, giro, elev, lente); luzes(alvo, alt if v in ("frente", "tres", "lado", "costas", "maos") else tam * 2.4, giro)
        sc.render.resolution_x, sc.render.resolution_y = rw, rh
        sc.render.filepath = str(Path(a.saida) / f"{a.prefixo}-{v}.png")
        bpy.ops.render.render(write_still=True)
        print("render", sc.render.filepath, flush=True)


if __name__ == "__main__":
    sys.exit(main())
