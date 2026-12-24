"""Modelos CC0 (Poly Haven) → peças leves para as salas: malha simplificada no Blender e cor, aspereza e metal passados da textura para os vértices.

    python tools/blender/salas/modelos.py <pasta baixada> <pasta de saída> [nome…]

Assim uma poltrona de catálogo entra no mesmo material e na mesma chamada de desenho do resto da sala, sem textura própria.
"""
import re
import sys
from pathlib import Path

import bpy
import numpy as np

# saída: (modelo, só estes objetos, menos estes, triângulos)
TABELA = {
    "ficus": ("potted_plant_01", "", "pebbles", 3380), "filodendro": ("potted_plant_02", "", "dirt", 2700), "suculenta": ("potted_plant_04", "", "ground", 1200), "pachira": ("pachira_aquatica_01", "_d$", "", 3600), "pachira_p": ("pachira_aquatica_01", "_c$", "", 2250),
    "calathea": ("calathea_orbifolia_01", "_a$", "", 1770), "samambaia": ("fern_02", "_b$", "", 1380), "floreira": ("planter_box_01", "", "", 760),
    "poltrona_classica": ("ArmChair_01", "", "", 1980), "poltrona_madeira": ("modern_arm_chair_01", "", "", 1660), "poltrona_concha": ("mid_century_lounge_chair", "", "", 1770), "cadeira_palacio": ("GreenChair_01", "", "", 1660), "sofa_classico": ("Sofa_01", "", "", 1770),
    "sofa_capitone": ("sofa_02", "", "", 1560), "sofa_luxo": ("sofa_03", "", "", 2340), "pufe": ("Ottoman_01", "", "", 1260), "cadeira_jantar": ("dining_chair_02", "", "", 1560), "cadeira_escola": ("SchoolChair_01", "", "", 1200), "cadeira_plastica": ("plastic_monobloc_chair_01", "", "", 1320),
    "banqueta": ("metal_stool_01", "", "", 1120), "mesa_aco": ("metal_office_desk", "", "", 1560), "mesa_centro": ("modern_coffee_table_01", "", "", 980), "mesa_baixa": ("coffee_table_round_01", "", "", 980), "mesa_lateral": ("side_table_01", "", "", 760), "mesa_redonda": ("round_wooden_table_01", "", "bolts", 1560),
    "aparador": ("modern_wooden_cabinet", "", "", 2250), "cristaleira": ("vintage_cabinet_01", "", "", 3150), "notebook": ("classic_laptop", "", "", 1560), "tv_tubo": ("Television_01", "", "", 1120), "carrinho_cafe": ("CoffeeCart_01", "", "", 3600), "luminaria": ("desk_lamp_arm_01", "", "", 1560),
    "poste": ("street_lamp_01", "", "", 1870), "relogio_parede": ("wall_clock", "", "", 910), "relogio_mesa": ("mantel_clock_01", "", "glass", 1320), "relogio_pendulo": ("vintage_grandfather_clock_01", "", "", 2180), "busto": ("marble_bust_01", "", "", 2340),
    "moldura": ("fancy_picture_frame_02", "", "canvas", 2340), "prancheta": ("clipboard", "", "", 600), "porta_lapis": ("stationery_supplies", "pencilcup", "", 420), "canetas": ("stationery_supplies", "pen_|pencil_", "cup", 760), "grampeador": ("vintage_stapler", "top|base", "", 600),
    "caderno": ("binder_notebook", "^binder_notebook$", "", 600), "caderno_f": ("binder_notebook", "closed", "", 510), "enciclopedia": ("book_encyclopedia_set_01", "", "", 1870), "garrafa_termica": ("plastic_thermos", "", "", 910), "cha": ("tea_set_01", "", "", 2340), "xicara": ("tea_set_01", "cup_small_01|saucer_circular_03", "", 600),
    "tela_projecao": ("projector_screen", "", "", 1120), "cavalete": ("standing_chalkboard_01", "", "", 910), "camera_seg": ("security_camera_01", "", "", 1050), "extintor": ("korean_fire_extinguisher_01", "", "", 1560), "piso_molhado": ("WetFloorSign_01", "", "", 190), "saco_lixo": ("trashbag", "", "", 1120),
    "lata_lixo": ("metal_trash_can", "", "rust|lid", 1200), "vassoura": ("plastic_broom", "", "", 1120), "quadro_luz": ("power_box_01", "", "", 1260), "condensadora": ("exterior_aircon_unit", "^exterior_aircon_unit$", "", 1560), "cadeira_rodas": ("wheelchair_01", "", "", 3150), "muletas": ("vintage_crutches_01", "", "", 1120),
    "maleta_medica": ("medical_box", "", "", 840), "megafone": ("Megaphone_01", "", "", 1560), "som": ("boombox", "", "", 1560), "radio": ("vintage_radio_transceiver", "", "cable", 2700), "caixa_papelao": ("cardboard_box_01", "", "", 760), "caixote": ("wooden_crate_01", "", "", 1050),
    "engradado": ("plastic_crate_02", "", "", 1560), "engradado_v": ("plastic_crate_01", "", "", 1560), "carrinho_mao": ("hand_truck", "", "", 1560), "carrinho_ind": ("industrial_storage_cart", "", "", 2180), "saco_cimento": ("cement_bag", "", "", 680), "barreira": ("concrete_road_barrier", "", "", 980),
    "escada": ("ladder_sectioned_01", "section", "", 1660), "gerador": ("portable_generator", "", "", 2340), "pa": ("rusted_spade_01", "", "", 760), "ferramentas": ("metal_toolbox", "", "", 1440), "tambor": ("Barrel_01", "", "", 1050), "botijao": ("propane_tank", "", "", 1120),
    "mala": ("vintage_suitcase", "_01_", "", 1190), "mala2": ("vintage_suitcase", "_02_", "", 1190), "xadrez_jogo": ("chess_set", "", "", 2920), "arbusto": ("shrub_01", "_a$", "", 2700), "arbusto2": ("shrub_04", "", "", 1820), "bau": ("treasure_chest", "", "", 2340), "lustre": ("Chandelier_02", "", "", 2340),
}
lin = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def pixels(im, cache={}):
    if im is None:
        return None
    if im.name not in cache:
        a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(im.size[1], im.size[0], 4); cache[im.name] = a
    return cache[im.name]


def ler(a, uv, c):
    h, w = a.shape[:2]; return a[np.floor((uv[:, 1] % 1) * h).astype(int) % h, np.floor((uv[:, 0] % 1) * w).astype(int) % w][:, c]


def entrada(mat, nome):
    """Imagem (e canal) ligada a uma entrada do material, ou o valor fixo."""
    n = next((x for x in mat.node_tree.nodes if x.type == "BSDF_PRINCIPLED"), None)
    if n is None:
        return None, None, None
    s = n.inputs[nome]; canal = None; k = s
    while k.is_linked:
        l = k.links[0]; f = l.from_node
        if f.type == "TEX_IMAGE":
            return f.image, (3 if l.from_socket.name == "Alpha" else canal), None
        if f.type in ("SEPARATE_COLOR", "SEPRGB"):
            canal = {"Red": 0, "Green": 1, "Blue": 2, "R": 0, "G": 1, "B": 2}[l.from_socket.name]
        prox = [i for i in f.inputs if i.is_linked]
        if not prox:
            break
        k = prox[0]
    return None, None, s.default_value


def converter(raiz, nome, saida):
    asset, so, menos, alvo = TABELA[nome]; bpy.ops.wm.read_factory_settings(use_empty=True); pixels.__defaults__[0].clear(); bpy.ops.import_scene.gltf(filepath=str(raiz / asset / "modelo.gltf")); obs = [o for o in bpy.data.objects if o.type == "MESH" and re.search(so, re.sub(r"\.\d+$", "", o.name)) and not (menos and re.search(menos, o.name))]
    if not obs:
        raise RuntimeError(f"{nome}: nenhum objeto em {[o.name for o in bpy.data.objects]}")
    import bmesh
    from scipy.spatial import cKDTree
    g = np.random.default_rng(1); total = 0; altas = []
    for o in obs:                                                              # malha alta: posições no mundo, faces, material e UV por canto
        me = o.data; me.calc_loop_triangles(); T = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", T); L = np.empty(len(T), np.int32); me.loop_triangles.foreach_get("loops", L); mi = np.empty(len(T) // 3, np.int32); me.loop_triangles.foreach_get("material_index", mi)
        v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); M = np.array(o.matrix_world); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; uv = np.zeros((len(me.loops), 2), np.float32)
        if me.uv_layers.active:
            u = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get("uv", u); uv = u.reshape(-1, 2)
        T, uvt = T.reshape(-1, 3), uv[L].reshape(-1, 3, 2); fica = np.ones(len(T), bool); mats = [s.material for s in o.material_slots]
        for k, m in enumerate(mats):                                           # folha recortada por transparência: ficam só os triângulos cheios
            im, c, _ = entrada(m, "Alpha") if m else (None, None, None); a = pixels(im)
            if a is not None and float(a[..., 3 if c is None else c].min()) < 0.5:
                q = np.flatnonzero(mi == k); w = np.array([[1 / 3, 1 / 3, 1 / 3], [.6, .2, .2], [.2, .6, .2], [.2, .2, .6]]); al = np.mean([ler(a, (uvt[q] * x[None, :, None]).sum(1), 3 if c is None else c) for x in w], 0); fica[q[al < 0.45]] = False
        T, uvt, mi = T[fica], uvt[fica], mi[fica]; altas.append((v, T, uvt, mi, mats)); total += len(T)
    V, F, N, C, A, K, base = [], [], [], [], [], [], 0; sys.path.insert(0, str(Path(__file__).resolve().parent)); from malha import normais
    for v, T, uvt, mi, mats in altas:
        n_alvo = max(24, int(alvo * len(T) / total)); area = np.linalg.norm(np.cross(v[T[:, 1]] - v[T[:, 0]], v[T[:, 2]] - v[T[:, 0]]), axis=1)
        ns = 90000; k = g.choice(len(T), ns, p=area / area.sum()); r = np.sqrt(g.random(ns)); s = g.random(ns); w = np.stack([1 - r, r * (1 - s), r * s], 1); P = (v[T[k]] * w[..., None]).sum(1); Q = (uvt[k] * w[..., None]).sum(1); fn = np.cross(v[T[:, 1]] - v[T[:, 0]], v[T[:, 2]] - v[T[:, 0]]); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)
        cor, asp, met = np.full((ns, 3), 0.8), np.full(ns, 0.5), np.zeros(ns)
        for j, m in enumerate(mats):
            q = mi[k] == j
            if not q.any() or m is None:
                continue
            im, _, val = entrada(m, "Base Color"); cor[q] = lin(ler(pixels(im), Q[q], slice(0, 3))) if im else np.array(val[:3])
            for dest, chave, pad in ((asp, "Roughness", 0.5), (met, "Metallic", 0.0)):
                im, c, val = entrada(m, chave); dest[q] = ler(pixels(im), Q[q], 0 if c is None else c) if im else (pad if val is None else val)
        me = bpy.data.meshes.new("x"); me.from_pydata(v.tolist(), [], T.tolist()); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=float(np.ptp(v, 0).max()) * 2e-5); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("x", me); bpy.context.scene.collection.objects.link(o)
        if len(T) > n_alvo:
            d = o.modifiers.new("d", "DECIMATE"); d.ratio = n_alvo / max(1, len(me.polygons)); d.use_collapse_triangulate = True
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); t = np.empty(len(e.loop_triangles) * 3, np.int32); e.loop_triangles.foreach_get("vertices", t); lv = np.empty(len(e.vertices) * 3, np.float32); e.vertices.foreach_get("co", lv); lv = lv.reshape(-1, 3).astype(float); t = t.reshape(-1, 3)
        lv, t, nn, _ = normais(lv, t, 55); arv = cKDTree(P); d, viz = arv.query(lv, 14); peso = ((fn[mi_k := k][viz] * nn[:, None]).sum(2) > 0.2) * 1.0 + 1e-3; peso /= peso.sum(1, keepdims=True); mist = lambda a: (a[viz] * (peso[..., None] if a.ndim > 1 else peso)).sum(1)
        V.append(lv); F.append(t + base); N.append(nn); C.append(mist(cor)); A.append(mist(asp)); K.append(mist(met)); base += len(lv)
    v, n = np.concatenate(V), np.concatenate(N); q = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1); v, n = q(v), q(n); v -= ((v[:, 0].min() + v[:, 0].max()) / 2, v[:, 1].min(), (v[:, 2].min() + v[:, 2].max()) / 2); f = np.concatenate(F)
    np.savez_compressed(saida / f"{nome}.npz", v=v.astype(np.float32), t=f.astype(np.int32), n=n.astype(np.float32), cor=np.concatenate(C).astype(np.float32), asp=np.concatenate(A).astype(np.float32), met=np.concatenate(K).astype(np.float32))
    print(f"{nome:18s} {len(f):6d} tri {len(v):6d} vért  {'x'.join(f'{x:.2f}' for x in np.ptp(v, 0))} m", flush=True)


if __name__ == "__main__":
    raiz, saida, *nomes = sys.argv[1:]; Path(saida).mkdir(parents=True, exist_ok=True)
    for nome in nomes or TABELA:
        try:
            converter(Path(raiz), nome, Path(saida))
        except Exception as e:                                                 # noqa: BLE001
            print("FALHOU", nome, repr(e)[:200], flush=True)
