"""Luz das salas calculada no Cycles e guardada em mapas e vértices.

Três cálculos, com a cena inteira presente:
  ambiente   céu, luminárias, janelas e telas (direta + rebatida)
  rebatida   o que a luz principal do jogo devolve depois de bater nas coisas
  chave      quanto da luz principal chega em cada ponto (0 a 1); no jogo ela é ligada de verdade, para as pessoas fazerem sombra
As superfícies grandes guardam isso num mapa (segundo UV, montado pelo xatlas); as peças pequenas, nos próprios vértices.
Também fotografa a sala em 360° do meio do ar, para os reflexos do piso, dos vidros e dos metais.
"""
from __future__ import annotations

import math
import os
import tempfile
import time

import numpy as np

import cena
from cena import B, COR_SOL, FORCA_SOL, SOL
from malha import CAMADAS

MAX_LUZ, MAX_REFLEXO = 3.0, 6.0                                                     # os mapas guardam raiz(luz / máximo)
SONDA = (0.0, 1.45, 0.0)
RAMO = CAMADAS.index("ramo")


def desdobrar(malhas, lado):
    """Segundo UV (sem sobreposição) para as malhas grandes; devolve novas malhas e o tamanho do mapa."""
    import xatlas
    at = xatlas.Atlas(); ch, pk = xatlas.ChartOptions(), xatlas.PackOptions(); ch.max_iterations = 1; ch.normal_deviation_weight = 1.0; ch.max_cost = 3.0; pk.resolution = lado; pk.padding = 2; pk.bilinear = True; pk.blockAlign = False
    for m in malhas:
        at.add_mesh(m["v"].astype(np.float32), m["t"].astype(np.uint32), m["n"].astype(np.float32))
    at.generate(ch, pk); out = []
    if at.atlas_count > 1:                                                          # não coube numa folha: deixa o xatlas escolher a densidade
        pk.resolution = 0; pk.texels_per_unit = at.texels_per_unit * 0.86; return _de_novo(xatlas, malhas, ch, pk, lado)
    for i, m in enumerate(malhas):
        vm, idx, uv = at[i]; q = {k: a[vm] for k, a in m.items() if k != "t"}; q["t"] = idx.astype(np.int64); q["uv2"] = uv.astype(float); out.append(q)
    return out, (at.width, at.height)


def _de_novo(xatlas, malhas, ch, pk, lado):
    for _ in range(8):
        at = xatlas.Atlas()
        for m in malhas:
            at.add_mesh(m["v"].astype(np.float32), m["t"].astype(np.uint32), m["n"].astype(np.float32))
        at.generate(ch, pk)
        if max(at.width, at.height) <= lado * 1.06:
            break
        pk.texels_per_unit *= 0.9
    out = []
    for i, m in enumerate(malhas):
        vm, idx, uv = at[i]; q = {k: a[vm] for k, a in m.items() if k != "t"}; q["t"] = idx.astype(np.int64); q["uv2"] = uv.astype(float); out.append(q)
    return out, (at.width, at.height)


def dilatar(img, cheio, passos=6):
    img, cheio = img.copy(), cheio.copy()
    for _ in range(passos):
        soma, n = np.zeros_like(img), np.zeros(cheio.shape, np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            c = np.roll(cheio, (dy, dx), (0, 1)); soma += np.roll(img, (dy, dx), (0, 1)) * c[..., None]; n += c
        novo = ~cheio & (n > 0); img[novo] = soma[novo] / n[novo][:, None]; cheio |= novo
    return img


def sem_ruido(bpy, a):
    """Redutor de ruído (OIDN) pelo compositor, no processador."""
    h, w = a.shape[:2]; sc = bpy.data.scenes.new("ruido"); sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100; im = bpy.data.images.new("e", w, h, float_buffer=True, alpha=False); im.colorspace_settings.name = "Non-Color"; px = np.ones((h, w, 4), np.float32); px[..., :3] = a[::-1]; im.pixels.foreach_set(px.ravel()); im.update()
    g = bpy.data.node_groups.new("c", "CompositorNodeTree"); sc.compositing_node_group = g; ni = g.nodes.new("CompositorNodeImage"); ni.image = im; nd = g.nodes.new("CompositorNodeDenoise"); g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor"); no = g.nodes.new("NodeGroupOutput"); g.links.new(ni.outputs[0], nd.inputs[0]); g.links.new(nd.outputs[0], no.inputs[0])
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; sc.render.engine = "CYCLES"; sc.cycles.samples = 1; sc.render.compositor_device = "CPU"; b = _render(bpy, sc, w, h); bpy.data.images.remove(im); bpy.data.scenes.remove(sc); return b


def _render(bpy, sc, w, h):
    sc.view_settings.view_transform = "Raw"; sc.render.image_settings.file_format = "OPEN_EXR"
    with tempfile.TemporaryDirectory() as d:
        sc.render.filepath = os.path.join(d, "s.exr"); bpy.ops.render.render(write_still=True, scene=sc.name); r = bpy.data.images.load(sc.render.filepath); b = np.empty(w * h * 4, np.float32); r.pixels.foreach_get(b); bpy.data.images.remove(r)
    return b.reshape(h, w, 4)[::-1, :, :3].copy()


def _cobertura(uv, t, w, h):
    from PIL import Image, ImageDraw
    im = Image.new("1", (w, h)); d = ImageDraw.Draw(im)
    for q in uv[t]:
        d.polygon([tuple(p - 0.5) for p in q], fill=1, outline=1)
    return np.asarray(im)


def sondas(sala, mp):
    """Onde medir a luz de cada vértice das peças pequenas. Se o ponto cai dentro de outra peça (a ponta da prateleira dentro da
    coluna de aço), procura outro mais para o meio da face: preto ali escureceria a face inteira."""
    from mathutils.bvhtree import BVHTree
    s = [p for p in sala.p if not p["no"].startswith("x_")]; b = np.cumsum([0] + [len(p["v"]) for p in s]); V = np.concatenate([p["v"] for p in s]); T = np.concatenate([p["t"] + k for p, k in zip(s, b)]); fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); ok = np.linalg.norm(fn, axis=1) > 1e-10; T, fn = T[ok], fn[ok]; arv = BVHTree.FromPolygons(V.tolist(), T.tolist())

    def dentro(c, n):
        u = np.cross(n, (0.0, 1.0, 0.0) if abs(n[1]) < 0.9 else (1.0, 0.0, 0.0)); u /= np.linalg.norm(u)
        for d in (n, (n + u) * 0.7071, (n - u) * 0.7071):
            _, _, i, dist = arv.ray_cast(c.tolist(), d.tolist(), 0.6)
            if i is not None and fn[i] @ d > 0:                                    # bateu no avesso de uma face: está dentro de alguma coisa
                return True
        return False
    P = np.concatenate([m["inset"] for m in mp]); N = np.concatenate([m["n"] for m in mp]); ruins = [i for i in range(len(P)) if dentro(P[i] + N[i] * 0.004, N[i])]; n0 = len(ruins)
    for maximo, parte in ((0.055, 0.5), (0.12, 0.7), (0.4, 0.9), (3.0, 1.0)):
        if not ruins:
            break
        Q = np.concatenate([cena.para_dentro(m["v"], m["t"], m["n"], maximo, parte) for m in mp]); resto = []
        for i in ruins:
            if dentro(Q[i] + N[i] * 0.004, N[i]):
                resto.append(i)
            else:
                P[i] = Q[i]
        ruins = resto
    return P, N, n0, len(ruins)


def assar(sala, medias_arte=None, rapido=False, diz=print):
    """Devolve (malhas por nó, com mapa e sem mapa, mapa de luz, mapa da chave, panorama)."""
    import bpy
    t0 = time.time(); lado, am = (512, (24, 16, 8)) if rapido else (1024, (160, 80, 48)); sombras = [p for p in sala.p if p["no"] == "fantasma"]
    for p in sala.p:                                                                # peças que o jogo mostra ou esconde guardam a luz só nos vértices
        p["mapa"] = p["mapa"] and not p["no"].startswith("x_")
    nos = sorted({p["no"] for p in sala.p} - {"fantasma"}); tem = lambda n, q: any(bool(p["mapa"]) == q and p["no"] == n for p in sala.p); grandes = [n for n in nos if tem(n, True)]; pequenas = [n for n in nos if tem(n, False)]; mg = [cena.juntar([p for p in sala.p if p["no"] == n and p["mapa"]], medias_arte) for n in grandes]; mp = [cena.juntar([p for p in sala.p if p["no"] == n and not p["mapa"]], medias_arte) for n in pequenas]; mg, tam = desdobrar(mg, lado)
    diz(f"  {time.time() - t0:5.1f}s mapa {tam[0]}×{tam[1]}, vértices: {sum(len(m['v']) for m in mg)} com mapa + {sum(len(m['v']) for m in mp)}"); sc = cena.nova(bpy); col = sc.collection; brilho = []

    def material(nome, emite=False, sol=False, ramo=False):
        m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); out = nt.nodes.new("ShaderNodeOutputMaterial"); at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "alb"
        if emite:
            e = nt.nodes.new("ShaderNodeEmission"); nt.links.new(at.outputs["Color"], e.inputs[0]); brilho.append(e.inputs[1]); nt.links.new(e.outputs[0], out.inputs[0])
        else:
            d = nt.nodes.new("ShaderNodeBsdfDiffuse"); nt.links.new(at.outputs["Color"], d.inputs[0]); nt.links.new(d.outputs[0], out.inputs[0])
            if ramo:                                                                # cacho de folhas: metade do quadrado é vazia
                x, y = nt.nodes.new("ShaderNodeMixShader"), nt.nodes.new("ShaderNodeBsdfTransparent"); x.inputs[0].default_value = 0.5; nt.links.new(y.outputs[0], x.inputs[1]); nt.links.new(d.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], out.inputs[0])
            if sol:                                                                 # normal virada para a luz: o resultado é só "chega ou não chega"
                c = nt.nodes.new("ShaderNodeCombineXYZ")
                for i, x in enumerate(B(SOL)):
                    c.inputs[i].default_value = float(x)
                nt.links.new(c.outputs[0], d.inputs["Normal"])
        t = nt.nodes.new("ShaderNodeTexImage"); nt.nodes.active = t; m["alvo"] = t.name; return m
    M, ML, ME, MR = material("fosco"), material("sol", sol=True), material("aceso", emite=True), material("ramo", ramo=True); objs = []; baixas = {"S", "E", "porta"} if sala.info.get("porta", "S") in "SE" else {"S", "E"}
    for pre, ns, ms in (("g_", grandes, mg), ("p_", pequenas, mp)):
        for n, m in zip(ns, ms):
            ac = m["bri"][m["t"][:, 0]] > 0; a = np.clip(m["med"] * (1 - 0.35 * m["met"][:, None]), 0, 0.9)
            ps = m["passa"][m["t"][:, 0]]; ra = m["cam"][m["t"][:, 0]] == RAMO
            for suf, q, mt in (("", ~ac & ~ps & ~ra, M), ("r", ra, MR), ("*", ac & ~ps, ME), ("*v", ac & ps, ME), ("v", ~ac & ps, M)):
                if q.any():
                    o = cena.objeto(bpy, pre + n + suf, m["v"], m["t"][q], [mt], col); cena.atributo(o.data, "alb", a * (m["bri"][:, None] * 8 if "*" in suf else 1)); o["baixa"] = n in baixas or "v" in suf; o["some"] = n.startswith("x_"); objs.append(o)
    if sombras:                                                                     # volume de um objeto animado que o próprio jogo desenha (o cofre): só tapa e rebate luz
        m = cena.juntar(sombras); o = cena.objeto(bpy, "fantasma", m["v"], m["t"], [M], col); cena.atributo(o.data, "alb", np.clip(m["med"], 0, 0.9)); o["baixa"] = o["some"] = False; objs.append(o)
    for o in objs:                                                                  # o que pode não estar em cena não tapa luz de ninguém
        if o["some"]:
            o.visible_diffuse = o.visible_glossy = o.visible_shadow = o.visible_transmission = o.visible_camera = False
    # alvo 1: superfícies grandes, com o segundo UV; alvo 2: uma sonda minúscula por vértice das peças pequenas (um ponto da imagem para cada)
    base = np.cumsum([0] + [len(m["v"]) for m in mg]); gv, guv, gn = (np.concatenate([m[k] for m in mg]) for k in ("v", "uv2", "n")); gt = np.concatenate([m["t"] + b for m, b in zip(mg, base)]); og = cena.objeto(bpy, "alvo_mapa", gv + gn * 0.0015, gt, [M], col); cena.atributo(og.data, "alb", np.full((len(gv), 3), 0.5)); ul = og.data.uv_layers.new(name="luz"); q = guv[gt.ravel()].copy(); q[:, 1] = 1 - q[:, 1]; ul.data.foreach_set("uv", q.astype(np.float32).ravel())
    P, N, ruins, escondidas = sondas(sala, mp); k = len(P); diz(f"  {time.time() - t0:5.1f}s sondas: {ruins} dentro de outra peça, {escondidas} sem saída"); ls = int(math.ceil(math.sqrt(k))); u = np.cross(N, np.where(np.abs(N[:, 1:2]) < 0.9, [[0, 1.0, 0]], [[1.0, 0, 0]])); u /= np.maximum(np.linalg.norm(u, axis=1, keepdims=True), 1e-9); w = np.cross(N, u); c = P + N * 0.004; e = 0.0015; sv = np.stack([c - u * e - w * e, c + u * e - w * e, c + w * e], 1).reshape(-1, 3); os_ = cena.objeto(bpy, "alvo_vertices", sv, np.arange(k * 3).reshape(-1, 3), [M], col); cena.atributo(os_.data, "alb", np.full((k * 3, 3), 0.5))
    i, j = np.arange(k) % ls, np.arange(k) // ls; suv = np.stack([np.stack([i + .02, j + .02], 1), np.stack([i + 1.9, j + .02], 1), np.stack([i + .02, j + 1.9], 1)], 1).reshape(-1, 2) / ls; ul = os_.data.uv_layers.new(name="luz"); ul.data.foreach_set("uv", suv.astype(np.float32).ravel())
    for o in (og, os_):
        o.visible_diffuse = o.visible_glossy = o.visible_shadow = o.visible_transmission = o.visible_camera = False
    sol, bg, lamp = cena.luzes(bpy, sala, col); imgs = {o.name: bpy.data.images.new(o.name, *(tam if o is og else (ls, ls)), float_buffer=True, alpha=False) for o in (og, os_)}

    def acende(ceu, chave):
        bg.inputs[1].default_value = ceu * 0.42 * sala.ceu; sol.energy = FORCA_SOL * math.pi if chave else 0
        for b in brilho:
            b.default_value = 1.0 if ceu else 0.0
        for x in lamp:
            x.hide_render = not ceu
        for x in objs:
            x.visible_shadow = not x["some"] and not (x["baixa"] and chave)                           # paredes do lado da câmera somem no jogo, e o sol entra pela janela

    def calcula(o, filtro, n, ceu, chave, mat):
        o.data.materials.clear(); o.data.materials.append(mat); t = mat.node_tree.nodes[mat["alvo"]]; t.image = imgs[o.name]; mat.node_tree.nodes.active = t; acende(ceu, chave); sc.cycles.samples = n
        for x in bpy.context.selected_objects:
            x.select_set(False)
        o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type="DIFFUSE", pass_filter=filtro, margin=0, use_clear=True); im = imgs[o.name]; a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); return a.reshape(im.size[1], im.size[0], 4)[::-1, :, :3].copy()
    r = {}
    for o, f in ((og, 1), (os_, 1.4)):
        amb = calcula(o, {"DIRECT", "INDIRECT"}, int(am[0] * f), 1, 0, M); ind = calcula(o, {"INDIRECT"}, int(am[1] * f), 0, 1, M); vis = calcula(o, {"DIRECT"}, int(am[2] * f), 0, 1, ML); r[o.name] = (amb + ind, vis.max(2, keepdims=True) / (FORCA_SOL * COR_SOL.max())); diz(f"  {time.time() - t0:5.1f}s luz em {o.name}")
    og.hide_render = os_.hide_render = True; pano = _panorama(bpy, sc, col, acende, sala, 24 if rapido else 96); diz(f"  {time.time() - t0:5.1f}s panorama")
    luz, vis = r["alvo_mapa"]; h, w_ = luz.shape[:2]; cheio = _cobertura(guv * (w_, h), gt, w_, h); luz, vis = dilatar(luz, cheio), dilatar(vis, cheio); luz = np.maximum(sem_ruido(bpy, luz), 0); vis = np.clip(sem_ruido(bpy, np.repeat(vis, 3, 2))[..., :1], 0, 1)
    lv, vv = r["alvo_vertices"]; lv = lv[::-1].reshape(-1, 3)[:k]; vv = np.clip(vv[::-1].reshape(-1)[:k], 0, 1); o = 0
    for m in mp:
        n = len(m["v"]); fx = m["fixa"]; m["luz"], m["vis"] = np.where(fx[:, :1] >= 0, fx[:, :1], lv[o:o + n]), np.where(fx[:, 1] >= 0, fx[:, 1], vv[o:o + n]); o += n
    diz(f"  {time.time() - t0:5.1f}s pronto; luz média {luz[cheio].mean():.2f}"); sala.info["feixe"] = round(min(float(np.clip((0.60 - luz[cheio].mean()) / 0.25, 0.12, 1)), sala.info.get("feixe", 1)), 2); return dict(zip(grandes, mg)), dict(zip(pequenas, mp)), luz, vis, pano


def _panorama(bpy, sc, col, acende, sala, n):
    """Vista de 360° do centro da sala (equirretangular 512×256)."""
    c = bpy.data.cameras.new("pano"); c.type = "PANO"; c.panorama_type = "EQUIRECTANGULAR"; o = bpy.data.objects.new("pano", c); o.location = B(np.array(sala.info.get("sonda", SONDA), float)); o.rotation_euler = (math.pi / 2, 0, 0); col.objects.link(o); sc.camera = o; sc.render.resolution_x, sc.render.resolution_y = 512, 256; acende(1, 1); sc.cycles.samples = n; sc.cycles.use_denoising = True; a = _render(bpy, sc, 512, 256); sc.cycles.use_denoising = False; return np.maximum(a, 0)
