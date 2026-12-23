"""Bonecos do MEUS 10% (2ª geração), gerados por `humano.py` + `pintura.py`.

    python tools/blender/bonecos.py <nome> [--saida pasta] [--sem-anim]

Exporta <nome>.glb com malha, texturas, 9 expressões faciais e as 9 animações usadas no jogo.
"""
import argparse
import math
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import numpy as np  # noqa: E402

import humano as H  # noqa: E402
import pintura as T  # noqa: E402

SYS, TERNOS, BARBAS = H.BASE / "sys", H.BASE / "suits01" / "clothes", H.BASE / "barbas" / "clothes"
ANIMS = {"Idle_Loop": "Parado", "Idle_Talking_Loop": "Falando", "Dance_Loop": "Comemorar", "Death01": "Derrota", "Walk_Formal_Loop": "Andar",
         "PickUp_Table": "Coletar", "Sitting_Idle_Loop": "Sentado", "Hit_Head": "Susto", "Interact": "Interagir"}

# a biblioteca anima o punho fechado; aqui a mão fica relaxada, menos quando precisa segurar algo ou comemorar
FECHA = {"Parado": 0.38, "Sentado": 0.38, "Andar": 0.42, "Falando": 0.22, "Derrota": 0.25, "Susto": 0.10, "Comemorar": 0.9, "Coletar": 0.8, "Interagir": 0.6}

# expressões: mesmas chaves que o jogo já usa, compostas com as unidades faciais CC0
EXPR = {
    "piscar": {"eyeBlink*": 1.0},
    "olhos_abertos": {"eyeWide*": 1.0, "browOuterUp*": 0.15},
    "sorriso": {"mouthSmile*": 1.0, "cheekSquint*": 0.55, "mouthUpperUp*": 0.95, "mouthLowerDown*": 0.6, "mouthDimple*": 0.3},
    "boca_aberta": {"jawOpen": 0.62, "mouthUpperUp*": 0.25, "mouthLowerDown*": 0.3},
    "boca_triste": {"mouthFrown*": 1.0, "mouthShrugLower": 0.5, "browInnerUp": 0.2},
    "sobrancelha_raiva": {"browDown*": 1.0, "noseSneer*": 0.6, "eyeSquint*": 0.45},
    "sobrancelha_surpresa": {"browInnerUp": 0.9, "browOuterUp*": 1.0},
    "sobrancelha_medo": {"browInnerUp": 1.3, "mouthStretch*": 0.35},
    "iris_grande": {},
}

BONECOS = {
    "gestor": dict(
        receita={
            "caucasian-male-old": 0.5, "caucasian-male-young": 0.5,
            "universal-male-old-averagemuscle-maxweight": 0.5, "universal-male-young-averagemuscle-maxweight": 0.5,
            "stomach-pregnant-incr": 0.95, "measure-shoulder-dist-incr": 0.7, "head-fat-incr": 0.8, "head-square": 0.3, "lr:cheek-volume-incr": 0.9, "lr:cheek-bones-incr": 0.5,
            "chin-width-incr": 1.0, "chin-prominent-incr": 0.8, "chin-height-incr": 0.5, "chin-cleft-incr": 0.8, "neck-double-incr": 1.0,
            "nose-volume-incr": 0.8, "nose-point-width-incr": 0.8, "nose-point-up": 0.4, "mouth-scale-horiz-incr": 0.7, "mouth-lowerlip-volume-incr": 0.5,
            "lr:eye-bag-incr": 0.7, "lr:ear-scale-incr": 0.5, "lr:ear-wing-incr": 0.6, "mouth-laugh-lines-out": 0.6,
        },
        car=dict(altura=1.72, cabeca=1.72, cabeca_eixos=(1.05, 0.96, 1.0), pescoco=0.55, mao=1.34, pe=1.18, perna=0.74, escultura=[
            ("escala", (0.31, 7.28, 1.25), (0.30, 0.26, 0.45), (1.34, 1.42, 1.25)),         # olhos grandes
            ("escala", (0, 6.93, 1.55), (0.26, 0.24, 0.35), (1.55, 1.35, 1.45)),             # nariz de batata
            ("escala", (0, 6.68, 1.40), (0.46, 0.24, 0.50), (1.22, 1.15, 1.08)),             # bocão
            ("mover", (0, 6.22, 1.35), (0.42, 0.26, 0.40), (0, -0.10, 0.20)),                # queixo projetado
            ("mover", (0.62, 6.62, 0.95), (0.34, 0.42, 0.50), (0.17, -0.02, 0.05)),          # papada e bochecha
            ("mover", (0, 8.45, 0.40), (0.95, 0.60, 1.10), (0, -0.20, 0)),                   # testa mais baixa
            ("mover", (0.34, 7.50, 1.42), (0.30, 0.14, 0.25), (0, 0.02, 0.07)),              # arcada
        ]),
        pele=dict(arq="middleage_caucasian_male/middleage_lightskinned_male_diffuse.png", tom="#dca183", detalhe=0.5, tintas=[
            ((0.52, 6.92, 1.25), (0.26, 0.22, 0.4), "#b2412f", 0.30), ((0, 6.92, 1.65), (0.20, 0.17, 0.3), "#b83c2c", 0.36), ((0.88, 7.0, 0.2), (0.2, 0.35, 0.4), "#b5402f", 0.35),
            ((0, 6.45, 1.35), (0.62, 0.22, 0.6), "#6d5a55", 0.30), ((0, 6.80, 1.55), (0.30, 0.06, 0.2), "#6d5a55", 0.22)]),
        olho="#38200f", roupa=TERNOS / "toigo_male_suit_3" / "toigo_male_suit_3.mhclo", roupa_tex=("NewSuit3.png", "NewSuit3-norm.png"), roupa_cor="#2b3049",
        sapato="shoes03", cabelo="short04", cabelo_cor="#1d130f", cabelo_esc=[("mover", (0, 8.35, 0.95), (0.75, 0.55, 0.60), (0, 0.34, 0.22)), ("mover", (0, 8.5, 0.2), (0.8, 0.5, 0.8), (0, 0.16, 0))],
        sobrancelha="eyebrow009", sobrancelha_esc=(1.12, 1.45, 1.0), abre_bracos=6, paleto=True, faixa=True, cifrao=True, anel=True, relogio=True,
    ),
}


def material(nome, cor=(0.8, 0.8, 0.8), rug=0.6, metal=0.0, tex=None, normal=None, alfa=False, forca_normal=1.0):
    import bpy
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*[((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else c / 12.92 for c in cor], 1); b.inputs["Roughness"].default_value = rug; b.inputs["Metallic"].default_value = metal
    if tex:
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(tex); nt.links.new(n.outputs["Color"], b.inputs["Base Color"])
        if alfa:
            nt.links.new(n.outputs["Alpha"], b.inputs["Alpha"])
    if normal:
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(normal); n.image.colorspace_settings.name = "Non-Color"
        k = nt.nodes.new("ShaderNodeNormalMap"); k.inputs["Strength"].default_value = forca_normal; nt.links.new(n.outputs["Color"], k.inputs["Color"]); nt.links.new(k.outputs["Normal"], b.inputs["Normal"])
    return m


def globo(centro, raio, frente, n=28):
    """Globo ocular com polo na pupila; o UV polar deixa a íris crescer só movendo os anéis."""
    th = np.array([0, .07, .14, .21, .28, .36, .44, .50, .56, .66, .80, 1.0, 1.3, 1.7, 2.2, 2.7, math.pi])
    f = frente / np.linalg.norm(frente); u = np.cross([0, 1, 0], f); u /= np.linalg.norm(u); w = np.cross(f, u); a = np.arange(n) / n * 2 * math.pi

    def pos(t):
        return np.concatenate([centro + raio * (math.cos(k) * f + math.sin(k) * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w)) for k in t])
    uv = np.concatenate([np.stack([0.5 + k / math.pi * 0.5 * np.cos(a), 0.5 + k / math.pi * 0.5 * np.sin(a)], 1) for k in th])
    faces = [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(len(th) - 1) for k in range(n)]
    grande = th * (1 + 0.42 * np.exp(-(th / 0.75) ** 2)); return pos(th), pos(np.minimum(grande, math.pi)), uv, faces


PALETA = ["#0f7a3d", "#f4c81e", "#0b5c2d", "#1b1b22", "#e9e4d8", "#7a1f2a", "#2b2350", "#c9a227"]


class Extras:
    """Adereços rígidos ou de tecido, reunidos em duas malhas: 'ouro' (metal) e 'paleta' (cores chapadas)."""

    def __init__(self, ossos):
        self.OS, self.d = ossos, {"ouro": [[], [], [], []], "paleta": [[], [], [], []]}

    def por(self, mat, v, f, pesos, cor=0):
        V, F, U, P = self.d[mat]; k = sum(len(x) for x in V); V.append(np.asarray(v, float)); F += [[i + k for i in q] for q in f]
        U.append(np.tile([(cor + 0.5) / len(PALETA), 0.5], (len(v), 1))); P.append(pesos)

    def rigido(self, osso, n):
        w = np.zeros((n, len(self.OS))); w[:, self.OS.index(osso)] = 1; return w

    def malhas(self, N, mats, B):
        r = []
        for k, (V, F, U, P) in self.d.items():
            if V:
                r.append(H.malha(f"{k.capitalize()}_{N}", B(np.concatenate(V)), F, np.concatenate(U), F, [mats[k]], pesos=np.concatenate(P), ossos=self.OS))
        return r


def eixo_para(n):
    n = np.asarray(n, float) / np.linalg.norm(n); a = np.array([0, 1.0, 0]) if abs(n[1]) < 0.9 else np.array([1.0, 0, 0]); u = np.cross(a, n); u /= np.linalg.norm(u); return u, np.cross(n, u), n


def torno(perfil, c, n, seg=28, onda=None):
    """Sólido de revolução: perfil [(raio, altura)…] em volta do eixo n; `onda` deixa a borda recortada."""
    u, w, n = eixo_para(n); a = np.arange(seg) / seg * 2 * math.pi; vs = []
    for r, h in perfil:
        rr = r * (1 + (onda[0] * np.cos(a * onda[1]) if onda and r > onda[2] else 0)); vs.append(c + (rr * np.cos(a))[:, None] * u + (rr * np.sin(a))[:, None] * w + h * n)
    f = [[i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k] for i in range(len(perfil) - 1) for k in range(seg)]; return np.concatenate(vs), f


def aro(c, n, R, r, seg=24, m=10):
    a = np.arange(m + 1) / m * 2 * math.pi; return torno([(R + r * math.cos(t), r * math.sin(t)) for t in a], c, n, seg)


def texto(t, c, u, w, n, tam, prof):
    """Texto em relevo (fonte embutida do Blender) no plano (u, w)."""
    import bpy
    cv = bpy.data.curves.new("txt", "FONT"); cv.body = t; cv.size = tam; cv.extrude = prof; cv.align_x = "CENTER"; cv.align_y = "CENTER"; cv.resolution_u = 2; cv.offset = tam * 0.025
    o = bpy.data.objects.new("txt", cv); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    v = np.array([p.co[:] for p in me.vertices]); f = [list(p.vertices) for p in me.polygons]; bpy.data.objects.remove(o, do_unlink=True); return c + v[:, :1] * u + v[:, 1:2] * w + v[:, 2:] * n, f


def faixa(ex, vr, fr, wr, p, C, k0=1.0):
    """Faixa do ombro direito ao quadril esquerdo, assentada sobre o paletó, com a medalha dos 10%."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from scipy.ndimage import gaussian_filter1d, maximum_filter1d
    braco = sum(wr[:, C.ossos.index(o)] for o in C.ossos if o[:-2] in ("upperarm", "lowerarm", "hand") or "0" in o and "spine" not in o and "neck" not in o); perna = sum(wr[:, C.ossos.index(o)] for o in ("calf_l", "calf_r", "foot_l", "foot_r"))
    ok = (braco < 0.55) & (perna < 0.3); fs = [f for f in fr if ok[f].all()]; bvh = BVHTree.FromPolygons([Vector(q) for q in vr], fs)
    J = lambda n: p[C.grupo[n]].mean(0)
    om, pe = J("joint-r-shoulder"), J("joint-pelvis"); esp = J("joint-spine-2") if "joint-spine-2" in C.grupo else (om + pe) / 2
    S = np.array([om[0] * 0.80, om[1] + 0.55 * k0, 0]); Q = np.array([-om[0] * 0.95, pe[1] + 0.72 * k0, 0]); d = (Q - S) / np.linalg.norm(Q - S); z = np.array([0, 0, 1.0]); nn = np.cross(d, z); O = (S + Q) / 2; O[2] = esp[2]
    th = np.linspace(0, 2 * math.pi, 96, endpoint=False); larg = 0.56 * k0; col = np.array([-0.5, -0.47, -0.40, -0.17, 0.17, 0.40, 0.47, 0.5]) * larg; R = np.zeros((len(col), len(th)))
    for i, k in enumerate(col):
        for j, t in enumerate(th):
            di = math.cos(t) * d + math.sin(t) * z; h = bvh.ray_cast(Vector(O + k * nn + di * 12), Vector(-di)); R[i, j] = 12 - h[3] if h[0] else np.nan
    m = np.nanmedian(R); R = np.where(np.isnan(R), m, R); R = np.stack([gaussian_filter1d(maximum_filter1d(r, 5, mode="wrap"), 1.6, mode="wrap") for r in R]); R = gaussian_filter1d(R, 0.8, axis=0, mode="nearest")
    alt = np.array([-0.02, 0.045, 0.055, 0.06, 0.06, 0.055, 0.045, -0.02]) * k0; V = np.array([[O + k * nn + (math.cos(t) * d + math.sin(t) * z) * (R[i, j] + alt[i]) for j, t in enumerate(th)] for i, k in enumerate(col)]); n = len(th)
    from scipy.spatial import cKDTree
    ids = np.nonzero(ok)[0]; ds, vi = cKDTree(vr[ids]).query(V.reshape(-1, 3), k=6); pw = 1 / (ds + 0.05); W = (wr[ids][vi] * pw[..., None]).sum(1) / pw.sum(1)[:, None]
    for a in range(len(col) - 1):                                        # verde com miolo amarelo e friso dourado
        ma, cor = ("ouro", 0) if a in (0, 1, 5, 6) else ("paleta", 1 if a == 3 else 0); vs = np.concatenate([V[a], V[a + 1]]); w2 = np.concatenate([W[a * n:(a + 1) * n], W[(a + 1) * n:(a + 2) * n]])
        ex.por(ma, vs, [[k, (k + 1) % n, n + (k + 1) % n, n + k] for k in range(n)], w2, cor)
    # medalha na frente, abaixo do peito
    fr_ = [j for j, t in enumerate(th) if math.sin(t) > 0.2]; j = min(fr_, key=lambda j: abs(V[3:5, j].mean(0)[0] - (-om[0]) * 0.42)); c = V[3:5, j].mean(0); c0 = c; tj = V[4, j] - V[3, j]; tl = V[3, (j + 1) % n] - V[3, j - 1]; nm = np.cross(tl, tj); nm /= np.linalg.norm(nm); nm = nm if nm[2] > 0 else -nm
    u = np.array([1.0, 0, 0]); u = u - (u @ nm) * nm; u /= np.linalg.norm(u); w = np.cross(nm, u); c = c0 + nm * 0.07 * k0; wm = lambda q: np.tile(W[3 * n + j], (q, 1)); r = 0.46 * k0
    v, f = torno([(r * 1.05, -0.03), (r * 1.18, 0.05), (r * 1.06, 0.09), (r * 0.94, 0.075), (r * 0.90, 0.10), (r * 0.84, 0.10), (r * 0.82, 0.07)], c, nm, 48, (0.045, 12, r * 1.0)); ex.por("ouro", v, f, wm(len(v)))
    v, f = torno([(r * 0.83, 0.07), (0.001, 0.075)], c, nm, 48); ex.por("paleta", v, f, wm(len(v)), 2)                 # esmalte verde
    v, f = texto("10%", c + nm * 0.09, u, w, nm, r * 0.98, 0.05); ex.por("ouro", v, f, wm(len(v)))


def construir(nome, tmp, com_anim=True):
    import bpy
    C = H.corpo(); cfg = BONECOS[nome]; rec, car = cfg["receita"], cfg["car"]; N = nome.capitalize()
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30
    p = H.forma(rec, car); EX = {k: (H.forma(rec, car, u) if u else p) for k, u in EXPR.items()}
    roupa = H.Peca(cfg["roupa"]); sap = H.Peca(SYS / "clothes" / cfg["sapato"] / f"{cfg['sapato']}.mhclo"); vs = sap.ajustar(p); chao = vs[:, 1].min()
    B = lambda q: H.para_blender(q, chao)
    # ── pele visível (o que a roupa cobre sai da malha)
    fora = set(roupa.apagar) | set(sap.apagar)
    vis = [i for i, g in enumerate(C.g) if g == "body" and not all(k in fora for k in C.f[i])]
    ih = C.ossos.index("head"); rosto = [i for i in vis if C.W[C.f[i], ih].max() > 0.02 or C.W[C.f[i], C.ossos.index("neck_01")].max() > 0.3]; resto = [i for i in vis if i not in set(rosto)]
    pc = cfg["pele"]; hc = H.Peca(SYS / f"hair/{cfg['cabelo']}/{cfg['cabelo']}.mhclo") if cfg.get("cabelo") else None
    if hc is not None:                                                     # pontos do cabelo na cabeça neutra (vértices e centros das faces)
        q = hc.ajustar(C.v); hc = (np.concatenate([q] + [np.array([q[f].mean(0) for f in hc.f])]), cfg["cabelo_cor"])
    tx = T.pele(SYS / "skins" / pc["arq"], C, pc, hc)
    img, vt = T.atlas(tx, C.vt, [C.ft[i] for i in vis], 1024, lambda ts, lo, hi: 1.0 if hi[0] > 0.9 and lo[0] > 0.6 and hi[1] - lo[1] > 0.4 else 0.55)
    mp = material("pele", rug=0.52, tex=T.salvar(img, f"{tmp}/pele.jpg", 90)); partes = []; corpo_v = []
    cab = H.malha(f"Cabeca_{N}", B(p), [C.f[i] for i in rosto], vt, [C.ft[i] for i in rosto], [mp], pesos=C.W, ossos=[H.RENOMEAR.get(o, o) for o in C.ossos], morfos=so_o_que_mexe(B(p), {k: B(q) for k, q in EX.items() if k != "iris_grande"}))
    partes.append(cab); OS = [H.RENOMEAR.get(o, o) for o in C.ossos]
    if resto:
        partes.append(H.malha(f"Pele_{N}", B(p), [C.f[i] for i in resto], vt, [C.ft[i] for i in resto], [mp], pesos=C.W, ossos=OS))
    # ── terno e sapatos
    pasta = Path(cfg["roupa"]).parent; vr = roupa.ajustar(p); wr = roupa.pesos()
    if cfg.get("paleto"):
        vr, wr = H.paleto(roupa, vr, wr, T.cartas(roupa.f))
    td = T.tecido(T.abrir(pasta / cfg["roupa_tex"][0], 1024), cfg.get("roupa_cor")); tn = T.abrir(pasta / cfg["roupa_tex"][1], 1024)
    mr = material("terno", rug=0.82, tex=T.salvar(td, f"{tmp}/terno.jpg", 86), normal=T.salvar(tn, f"{tmp}/terno_n.jpg", 90))
    partes.append(H.malha(f"Terno_{N}", B(vr), roupa.f, roupa.vt, roupa.ft, [mr], pesos=wr, ossos=OS)); corpo_v.append((B(vr), wr))
    ms = material("sapato", (0.035, 0.03, 0.035), rug=0.22); partes.append(H.malha(f"Sapatos_{N}", B(vs), sap.f, None, None, [ms], pesos=sap.pesos(), ossos=OS)); corpo_v.append((B(vs), sap.pesos()))
    # ── olhos
    so_cab = np.zeros((1, len(OS))); so_cab[0, OS.index("Head")] = 1
    vo, vg, uo, fo = [], [], [], []
    for g in ("helper-l-eye", "helper-r-eye"):
        e = p[C.grupo[g]]; c = (e.min(0) + e.max(0)) / 2; r = np.linalg.norm(e - c, axis=1).max(); a, b, uv, fs = globo(c, r * 0.995, np.array([0, -0.13, 1.0]))
        k = len(vo) * len(a); vo.append(a); vg.append(b); uo.append(uv); fo += [[i + k for i in f] for f in fs]
    vo, vg, uo = np.concatenate(vo), np.concatenate(vg), np.concatenate(uo)
    mo = material("olho", rug=0.08, tex=T.salvar(T.olho(cfg["olho"]), f"{tmp}/olho.jpg", 92))
    partes.append(H.malha(f"Olhos_{N}", B(vo), fo, uo, fo, [mo], pesos=np.repeat(so_cab, len(vo), 0), ossos=OS, morfos={"iris_grande": B(vg)}))
    if cfg.get("cifrao"):                                                  # "Ganância": cifrões que nascem de dentro da pupila
        va, vb, fc = [], [], []
        for g in ("helper-l-eye", "helper-r-eye"):
            e = p[C.grupo[g]]; c = (e.min(0) + e.max(0)) / 2; r = np.linalg.norm(e - c, axis=1).max(); fz = np.array([0, -0.13, 1.0]); fz /= np.linalg.norm(fz); u = np.array([1.0, 0, 0]); w = np.cross(fz, u)
            q, f = texto("$", c, u, w, fz, r * 1.35, r * 0.05); loc = q - c; pl = loc - np.outer(loc @ fz, fz); h = loc @ fz; dist = np.minimum(np.linalg.norm(pl, axis=1), r * 0.98)
            b = c + pl + np.outer(np.sqrt(r * r - dist ** 2) + r * 0.045 + h, fz); k = sum(len(x) for x in va); va.append(np.repeat((c + fz * r * 0.4)[None], len(b), 0) + (b - c) * 0.004); vb.append(b); fc += [[i + k for i in q2] for q2 in f]
        va, vb = np.concatenate(va), np.concatenate(vb); mc = material("cifrao", T.hexrgb("#f2c230"), rug=0.3, metal=0.75)
        partes.append(H.malha(f"Cifrao_{N}", B(va), fc, None, None, [mc], pesos=np.repeat(so_cab, len(va), 0), ossos=OS, morfos={"cifrao": B(vb)}))
    # ── dentes, língua, sobrancelhas e cabelo
    for (rot, arq, tex, lado, rug, alfa, tinta) in (("Dentes", SYS / "teeth/teeth_base/teeth_base.mhclo", SYS / "teeth/teeth_base/teeth.png", 512, 0.18, False, None),
                                                    ("Lingua", SYS / "tongue/tongue01/tongue01.mhclo", None, 0, 0.35, False, (0.62, 0.22, 0.22)),
                                                    ("Sobrancelhas", SYS / f"eyebrows/{cfg['sobrancelha']}/{cfg['sobrancelha']}.mhclo", "auto", 512, 0.6, True, cfg["cabelo_cor"]),
                                                    ("Cabelo", SYS / f"hair/{cfg['cabelo']}/{cfg['cabelo']}.mhclo", "auto", 1024, 0.48, True, cfg["cabelo_cor"])):
        pe = H.Peca(arq); neutra = pe.ajustar(C.v)

        def ajuste(q, pe=pe, rot=rot, neutra=neutra):
            v = pe.ajustar(q)
            if rot == "Cabelo":
                v = H.esculpir(v, [(o, c, r, np.asarray(z) * car["cabeca"] if o == "mover" else z) for o, c, r, z in cfg.get("cabelo_esc", ())], neutra)
            if rot == "Sobrancelhas" and "sobrancelha_esc" in cfg:                 # engrossa cada sobrancelha em torno do próprio centro
                for s in (1, -1):
                    m = neutra[:, 0] * s > 0; c = v[m].mean(0); v[m] = c + (v[m] - c) * cfg["sobrancelha_esc"] + [0, 0, 0.03]
            return v
        v = ajuste(p)
        if tex == "auto":
            tex = next(q for q in Path(arq).parent.glob("*.png") if "norm" not in q.name)
        if tex:
            t = T.abrir(tex, lado, "RGBA" if alfa else "RGB")
            if rot == "Dentes":                                            # dentes claros, gengiva viva
                b = np.clip((t[..., 1:2] / np.maximum(t[..., :1], 0.05) - 0.62) / 0.2, 0, 1); t = t * (1 - b) + np.clip(t * 1.5, 0, 1) * [1.0, 0.985, 0.93] * b
            nm = None
            if alfa:
                t, n = T.fios(t, tinta, cfg.get("contraste_fios", 1.0)); nm = T.salvar(n, f"{tmp}/{rot.lower()}_n.jpg", 90) if rot in ("Cabelo", "Barba") else None
            m = material(rot.lower(), rug=rug, tex=T.salvar(t, f"{tmp}/{rot.lower()}.{'png' if alfa else 'jpg'}"), alfa=alfa, normal=nm)
        else:
            m = material(rot.lower(), tinta, rug)
        mf = {k: B(ajuste(q)) for k, q in EX.items() if k != "iris_grande"} if rot != "Cabelo" else None
        partes.append(H.malha(f"{rot}_{N}", B(v), pe.f, pe.vt, pe.ft, [m], pesos=np.repeat(so_cab, len(v), 0) if rot != "Cabelo" else pe.pesos(), ossos=OS, morfos=so_o_que_mexe(B(v), mf)))
    # ── adereços
    ex = Extras(OS); J = H.juntas(p)
    if cfg.get("faixa"):
        faixa(ex, vr, roupa.f, wr, p, C, np.ptp(p[:13380, 1]) / 14.6)
    if cfg.get("anel"):
        a, b = J["ring_01_r"][0], J["ring_02_r"][0]; n = b - a; c = a + n * 0.45; dd = p[(C.peso("ring_01_r") > 0.85) & (np.arange(len(p)) < 13380)]; q = dd - c; q = q - np.outer(q @ (n / np.linalg.norm(n)), n / np.linalg.norm(n)); R = np.percentile(np.linalg.norm(q, axis=1), 80)
        v, f = aro(c, n, R * 1.06, R * 0.24); ex.por("ouro", v, f, ex.rigido("ring_01_r", len(v)))
    if cfg.get("relogio"):
        a, b = J["lowerarm_l"][0], J["hand_l"][0]; n = (b - a) / np.linalg.norm(b - a); c = b - n * 0.10; dd = p[(C.peso("hand_l") > 0.3) & (C.peso("lowerarm_l") > 0.3) & (np.arange(len(p)) < 13380)]; q = dd - c; q = q - np.outer(q @ n, n); R = np.percentile(np.linalg.norm(q, axis=1), 85)
        v, f = aro(c, n, R * 1.08, R * 0.16, 28); ex.por("ouro", v, f, ex.rigido("hand_l", len(v)))
    mats = {"ouro": material("ouro", T.hexrgb("#e2b13c"), rug=0.24, metal=1.0), "paleta": material("paleta", rug=0.55, tex=T.salvar(np.repeat(np.repeat(np.array([[T.hexrgb(c) for c in PALETA]]), 16, 0), 16, 1), f"{tmp}/paleta.png"))}
    partes += ex.malhas(N, mats, B)
    arm = None
    if com_anim:
        arm, _ = H.esqueleto(N, p, chao, ANIMS, corpo_v, cfg.get("abre_bracos", 0), ajustes={k: {"fecha_mao": f, **cfg.get("ajustes", {}).get(k, {})} for k, f in FECHA.items()})
        for o in partes:
            o.parent = arm; md = o.modifiers.new("Esqueleto", "ARMATURE"); md.object = arm
    return arm, partes


def so_o_que_mexe(v, morfos):
    """Descarta deslocamentos imperceptíveis (< 0,12 mm) e expressões que não mexem nesta peça."""
    r = {}
    for k, q in (morfos or {}).items():
        d = q - v; d[np.linalg.norm(d, axis=1) < 1.2e-4] = 0
        if np.abs(d).max() > 4e-4:
            r[k] = v + d
    return r or None


def finalizar(arq):
    """Transparência recortada no cabelo e compactação do arquivo."""
    import json
    import struct
    import otimizar_glb as O
    j, b = O.ler(arq)
    for m in j["materials"]:
        if m["name"].startswith(("cabelo", "barba")):
            m["alphaMode"] = "MASK"; m["alphaCutoff"] = 0.38; m["doubleSided"] = True
    t = json.dumps(j, separators=(",", ":")).encode(); t += b" " * (-len(t) % 4); b = bytes(b) + b"\0" * (-len(b) % 4)
    open(arq, "wb").write(struct.pack("<III", 0x46546C67, 2, 28 + len(t) + len(b)) + struct.pack("<II", len(t), 0x4E4F534A) + t + struct.pack("<II", len(b), 0x004E4942) + b); O.otimizar(str(arq), str(arq))


def exportar(arq):
    import bpy
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(filepath=str(arq), export_format="GLB", use_selection=True, export_yup=True, export_apply=False, export_animations=True, export_animation_mode="ACTIONS",
                              export_skins=True, export_morph=True, export_morph_normal=False, export_image_format="AUTO", export_cameras=False, export_lights=False)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("nome"); ap.add_argument("--saida", default="."); ap.add_argument("--sem-anim", action="store_true"); a = ap.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        construir(a.nome, tmp, not a.sem_anim); s = Path(a.saida); s.mkdir(parents=True, exist_ok=True); exportar(s / f"{a.nome}.glb"); finalizar(s / f"{a.nome}.glb")
        import bpy
        print("boneco", a.nome, sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"), "faces", (s / f"{a.nome}.glb").stat().st_size // 1024, "KB")
