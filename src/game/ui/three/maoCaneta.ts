import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";
import { clone as clonarComEsqueleto } from "three/examples/jsm/utils/SkeletonUtils.js";
import MAOS from "./maos.json";

/**
 * Mão do jogador com a caneta (tools/blender/mao.py): pele, manga e proporções são as do avatar escolhido.
 * No arquivo, a ponta da pena está na origem, a mesa é y = 0, o antebraço sai para a direita e para baixo da tela, e a medida é o palmo da mão.
 * A pega já vem resolvida; as formas "puxa" e "estica" levam a pena para perto ou para longe do punho só com os dedos.
 */
const ANGULO = THREE.MathUtils.degToRad(62), ALCANCE = 0.1;   // os mesmos de mao.py: direção do antebraço na mesa e curso dos dedos
const EIXO = new THREE.Vector3(Math.cos(ANGULO), 0, Math.sin(ANGULO)), TOMBA = new THREE.Vector3(EIXO.z, 0, -EIXO.x), CIMA = new THREE.Vector3(0, 1, 0);

export interface MaoCaneta {
  raiz: THREE.Group;
  /** Leva a pena a `ponta`. `calma` é o caminho suavizado: a mão segue por ele e os dedos fazem a diferença, como quem escreve. */
  posar: (ponta: THREE.Vector3, calma: THREE.Vector3) => void;
}

const cache = new Map<string, Promise<THREE.Group>>();
/** Baixa a mão do avatar (uma vez só). Chamado também quando as opções da decisão aparecem, para a cena abrir pronta. */
export function carregarMao(avatar: string): Promise<THREE.Group> {
  const id = avatar in MAOS ? avatar : "av1", v = (MAOS as Record<string, { v: string }>)[id]!.v; let p = cache.get(id);
  if (!p) { p = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(`/jogo/3d/maos/${id}.glb?v=${v}`).then((g) => g.scene); p.catch(() => cache.delete(id)); cache.set(id, p); }
  return p;
}

export async function maoCaneta(avatar: string, cotovelo = new THREE.Vector3(2.5, 0, 5.3)): Promise<MaoCaneta> {
  const raiz = clonarComEsqueleto(await carregarMao(avatar)) as THREE.Group, malhas: THREE.SkinnedMesh[] = []; let braco: THREE.Object3D | null = null;
  raiz.traverse((o) => { o.userData.keep = true; if (o.name === "antebraco") braco = o; const m = o as THREE.SkinnedMesh; if (m.isSkinnedMesh) { m.castShadow = m.receiveShadow = true; m.frustumCulled = false; malhas.push(m); } });
  raiz.updateMatrixWorld(true); const b = braco as THREE.Object3D | null, pai = new THREE.Quaternion(), repouso = new THREE.Quaternion(), punho = new THREE.Vector3(); b?.parent?.getWorldQuaternion(pai); b?.getWorldQuaternion(repouso); b?.getWorldPosition(punho); pai.invert();
  const q1 = new THREE.Quaternion(), q2 = new THREE.Quaternion(), v = new THREE.Vector3();
  const gira = (alvo: THREE.Quaternion, desvio: number, tomba: number) => alvo.setFromAxisAngle(CIMA, desvio).multiply(q2.setFromAxisAngle(TOMBA, tomba));
  return {
    raiz,
    posar: (ponta, calma) => {
      const dedos = THREE.MathUtils.clamp((ponta.x - calma.x) * EIXO.x + (ponta.z - calma.z) * EIXO.z, -ALCANCE, ALCANCE);
      for (const m of malhas) { const d = m.morphTargetDictionary, w = m.morphTargetInfluences; if (!d || !w) continue; w[d.puxa!] = Math.max(0, dedos) / ALCANCE; w[d.estica!] = Math.max(0, -dedos) / ALCANCE; }
      // o cotovelo fica na mesa: a mão gira um pouco com ele e o punho faz o resto; ao levantar a mão, o antebraço inclina
      const x = calma.x + punho.x, z = calma.z + punho.z, desvio = THREE.MathUtils.clamp(ANGULO - Math.atan2(cotovelo.z - z, cotovelo.x - x), -0.45, 0.45), sobe = Math.atan2(ponta.y, 3.2);
      gira(raiz.quaternion, desvio * 0.55, sobe * 0.65); raiz.position.copy(ponta).sub(v.copy(EIXO).multiplyScalar(dedos).applyQuaternion(raiz.quaternion));
      if (b) b.quaternion.copy(pai).multiply(gira(q1, desvio * 0.45, sobe * 0.35)).multiply(repouso);
    },
  };
}
