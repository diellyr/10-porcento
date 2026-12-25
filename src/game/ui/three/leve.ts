import * as THREE from "three";
import type { GLTF } from "three/examples/jsm/loaders/GLTFLoader.js";

/**
 * Versão leve de uma malha: uma segunda lista de triângulos sobre os mesmos vértices (tools/blender/leve.mjs), com até 9 mm de
 * diferença nas salas e 6 mm nas pessoas. Serve para a qualidade baixa, para o que está longe e para as sombras.
 */
interface Listas { cheia: THREE.BufferAttribute; leve: THREE.BufferAttribute }
const listas = new WeakMap<THREE.BufferGeometry, Listas>();

/** Guarda a lista leve de cada malha do arquivo (se ele tiver). */
export async function lerLeves(g: GLTF): Promise<void> {
  const formas = new Set<THREE.BufferGeometry>(); g.scene.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh) formas.add(m.geometry); });
  await Promise.all([...formas].map(async (f) => { const i = f.userData.leve as number | undefined; if (i !== undefined && f.index) listas.set(f, { cheia: f.index, leve: (await g.parser.getDependency("accessor", i)) as THREE.BufferAttribute }); }));
}

export function usarLeve(f: THREE.BufferGeometry, leve: boolean) { const l = listas.get(f); if (l) f.index = leve ? l.leve : l.cheia; }

/** A sombra é desenhada com a lista leve; em seguida volta a que estava em uso. `antes`: o que mais a malha faz antes da própria sombra. */
export function sombraLeve(m: THREE.Mesh, antes?: THREE.Object3D["onBeforeShadow"]) {
  let usada: THREE.BufferAttribute | null = null;
  m.onBeforeShadow = (...a) => { const f = m.geometry, l = listas.get(f); usada = f.index; if (l) f.index = l.leve; antes?.apply(m, a); };
  m.onAfterShadow = () => { m.geometry.index = usada; };
}
