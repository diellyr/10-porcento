import * as THREE from "three";
import { HDRLoader } from "three/examples/jsm/loaders/HDRLoader.js";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { CHARACTERS } from "../../content/characters";
import type { CharId } from "../../engine/types";
import { buildPersonagem, contato } from "./estudo/personagem";

/**
 * Luz do ambiente, tampo da mesa da caneta e a pessoa de reserva (montada por código). Recursos em /public/jogo/3d:
 *  - venice_sunset_1k.hdr — Poly Haven (CC0), via exemplos do three.js
 *  - hardwood2_*.jpg — exemplos do three.js (madeira PBR)
 */
const A = "/jogo/3d/";
let hdrPromise: Promise<THREE.DataTexture> | null = null;
const tl = new THREE.TextureLoader();
const madeiraTex = (() => {
  let p: Promise<{ map: THREE.Texture; rough: THREE.Texture; bump: THREE.Texture }> | null = null;
  return () => (p ??= Promise.all(["hardwood2_diffuse.jpg", "hardwood2_roughness.jpg", "hardwood2_bump.jpg"].map((f) => tl.loadAsync(A + f))).then(([map, rough, bump]) => {
    for (const t of [map!, rough!, bump!]) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; }
    map!.colorSpace = THREE.SRGBColorSpace; return { map: map!, rough: rough!, bump: bump! };
  }));
})();

/** Iluminação por imagem (HDRI real). Devolve a função de descarte. */
export async function ambienteHDRI(renderer: THREE.WebGLRenderer, scene: THREE.Scene, intensidade: number): Promise<() => void> {
  const hdr = await (hdrPromise ??= new HDRLoader().loadAsync(A + "venice_sunset_1k.hdr"));
  hdr.mapping = THREE.EquirectangularReflectionMapping;
  const pm = new THREE.PMREMGenerator(renderer); const rt = pm.fromEquirectangular(hdr);
  scene.environment = rt.texture; scene.environmentIntensity = intensidade; scene.environmentRotation.set(0, 1.2, 0);
  return () => { rt.dispose(); pm.dispose(); };
}

/** Tampo de mesa envernizado, com a mesma madeira. */
export async function tampoMadeira(rep: [number, number]): Promise<THREE.Material> {
  const t = await madeiraTex(), [map, rough, bump] = [t.map, t.rough, t.bump].map((x) => { const c = x.clone(); c.repeat.set(rep[0], rep[1]); c.needsUpdate = true; return c; });
  return new THREE.MeshPhysicalMaterial({ map: map!, roughnessMap: rough!, bumpMap: bump!, bumpScale: 0.35, roughness: 0.75, color: "#7d5138", clearcoat: 0.55, clearcoatRoughness: 0.28 });
}

const keep = (o: THREE.Object3D) => { o.traverse((c) => { c.userData.keep = true; const m = c as THREE.Mesh; if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } }); return o; };

const vcMats = new Map<string, THREE.MeshStandardMaterial>();
/** Material com cor por vértice: milhares de peças de cores diferentes viram poucas chamadas de desenho. */
function vcMaterial(src: THREE.MeshStandardMaterial): { key: string; mat: THREE.MeshStandardMaterial; colored: boolean } {
  const emissive = src.emissiveIntensity > 0 && src.emissive.getHex() !== 0;
  const key = `${src.roughness}|${src.metalness}|${src.flatShading}|${src.transparent ? src.opacity : 1}|${emissive ? src.color.getHexString() + src.emissive.getHexString() : ""}|${src.side}`;
  let m = vcMats.get(key);
  if (!m) { m = new THREE.MeshStandardMaterial({ color: emissive ? src.color : "#ffffff", vertexColors: !emissive, roughness: src.roughness, metalness: src.metalness, flatShading: src.flatShading, transparent: src.transparent, opacity: src.opacity, side: src.side, ...(emissive ? { emissive: src.emissive, emissiveIntensity: src.emissiveIntensity } : {}) }); vcMats.set(key, m); }
  return { key, mat: m, colored: !emissive };
}

/** Junta as malhas de um grupo: uma malha por tipo de material. */
function unirMalhas(group: THREE.Object3D) {
  group.updateMatrixWorld(true); const inv = new THREE.Matrix4().copy(group.matrixWorld).invert(); const mm = new THREE.Matrix4();
  const buckets = new Map<string, { mat: THREE.MeshStandardMaterial; list: THREE.BufferGeometry[] }>(); const gone: THREE.Mesh[] = [];
  const visit = (o: THREE.Object3D) => {
    const m = o as THREE.Mesh;
    if (m.isMesh && m.material instanceof THREE.MeshStandardMaterial && !m.material.map && !m.userData.keep) {
      const g = (m.geometry.index ? m.geometry.toNonIndexed() : m.geometry.clone()) as THREE.BufferGeometry;
      // só posição + normal: materiais assados não usam textura, e atributos diferentes impedem a junção
      for (const n of Object.keys(g.attributes)) if (n !== "position" && n !== "normal") g.deleteAttribute(n);
      if (!g.attributes.normal) g.computeVertexNormals();
      g.morphAttributes = {};
      g.applyMatrix4(mm.multiplyMatrices(inv, m.matrixWorld));
      const v = vcMaterial(m.material);
      if (v.colored) { const n = g.attributes.position!.count, c = new Float32Array(n * 3), col = m.material.color; for (let i = 0; i < n; i++) { c[i * 3] = col.r; c[i * 3 + 1] = col.g; c[i * 3 + 2] = col.b; } g.setAttribute("color", new THREE.BufferAttribute(c, 3)); }
      else g.setAttribute("color", new THREE.BufferAttribute(new Float32Array(g.attributes.position!.count * 3).fill(1), 3));
      (buckets.get(v.key) ?? buckets.set(v.key, { mat: v.mat, list: [] }).get(v.key)!).list.push(g); gone.push(m);
    }
    for (const c of [...o.children]) visit(c);
  };
  visit(group);
  for (const m of gone) m.parent?.remove(m);
  for (const { mat: material, list } of buckets.values()) {
    const merged = mergeGeometries(list, false); list.forEach((x) => x.dispose()); if (!merged) continue;
    const mesh = new THREE.Mesh(merged, material); mesh.castShadow = true; mesh.receiveShadow = true; mesh.userData.own = true; group.add(mesh);
  }
}

/** Pose de cada personagem nomeado no mundo (os demais ficam de pé, parados). */
const POSE: Partial<Record<CharId, "discurso" | "parado" | "cafezinho" | "prancheta">> = { cornelio: "discurso", toninho: "cafezinho", joana: "prancheta", ana: "prancheta", roberto: "prancheta", nelson: "discurso", ramiro: "discurso", goncalo: "discurso", vivian: "prancheta", cecilia: "prancheta" };
const cache = new Map<string, THREE.Group>();

/** Personagem montado por código: hoje é só a reserva, para quando o arquivo do elenco (elenco3d.ts) não carrega. */
export function personagemRealista(id: CharId, unir = false): THREE.Group {
  const k = `${id}|${unir}`; let g = cache.get(k);
  if (!g) {
    const p = buildPersonagem(CHARACTERS[id].look, "b", POSE[id] ?? "parado", { medio: true }); g = new THREE.Group(); p.root.scale.set(1.3, 1.2, 1.3); g.add(p.root);
    if (unir) unirMalhas(p.root);
    g.add(contato(0.9, 0.6)); keep(g); g.userData.cache = true; cache.set(k, g);
  }
  return g;
}
