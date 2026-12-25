"use client";
import * as THREE from "three";
import { GLTFLoader, type GLTF } from "three/examples/jsm/loaders/GLTFLoader.js";
import { lerLeves, sombraLeve, usarLeve } from "./leve";
import { MeshoptJS } from "./meshopt";
import { clone as clonarComEsqueleto } from "three/examples/jsm/utils/SkeletonUtils.js";
import FICHAS from "./elenco.json";

/**
 * Elenco em 3D: os personagens produzidos no Blender (tools/blender/bonecos.py → versoes.mjs), em duas versões leves.
 *  - sala:  corpo inteiro, uma malha e um material; é o que aparece no mapa e nas salas
 *  - busto: do quadril para cima, com todas as expressões; é o que aparece nas conversas
 * Cada arquivo é baixado uma vez, só quando alguém precisa dele, e cada uso recebe um clone com esqueleto próprio.
 */
export interface Ficha { alt: number; cabeca: number; /** muda quando o arquivo muda (evita cache antigo) */ v: string; /** altura do assento e profundidade do encosto na pose sentada */ sentado?: number[] }
export const ELENCO = FICHAS as Readonly<Record<string, Ficha | undefined>>;
export interface ModeloElenco { cena: THREE.Group; clipes: THREE.AnimationClip[]; ficha: Ficha }

/** As salas são um pouco maiores que a vida real (tampo a 0,82 m, pé-direito de 2,9 m): o elenco acompanha. */
export const ESCALA_SALA = 1.15;
/** Altura do assento das cadeiras das salas na direção realista. */
export const ASSENTO = 0.44;

const BASE = "/jogo/3d/elenco/";
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptJS);
const cache = new Map<string, Promise<ModeloElenco>>();
/** Corpos usados nas salas: todos trocam juntos entre a malha inteira e a leve. */
const corpos = new Set<THREE.BufferGeometry>(); let leves = false;
export function elencoLeve(sim: boolean) { if (sim === leves) return; leves = sim; for (const f of corpos) usarLeve(f, sim); }

// ── fila de download: poucos por vez, primeiro quem está na sala que o jogador vê
interface Pedido { url: string; prio: () => number; ok: (g: GLTF) => void; erro: (e: unknown) => void }
const fila: Pedido[] = []; let ativos = 0, marcado = false, dono: object | null = null; const SIMULTANEOS = 4;
/** Só escolhe depois que a sala inteira fez os pedidos: senão os primeiros da lista passariam na frente de quem importa. */
function agendar() { if (marcado) return; marcado = true; queueMicrotask(() => { marcado = false; girar(); }); }
function girar() {
  while (ativos < SIMULTANEOS && fila.length) {
    let k = 0; for (let i = 1; i < fila.length; i++) if (fila[i]!.prio() < fila[k]!.prio()) k = i;
    if (dono && fila[k]!.prio() >= 10) return;
    const p = fila.splice(k, 1)[0]!; ativos++;
    loader.loadAsync(p.url).then(async (g) => { await lerLeves(g); p.ok(g); }).catch(p.erro).finally(() => { ativos--; girar(); });
  }
}
/** Enquanto a sala do jogador baixa, só vem quem está nela (prioridade abaixo de 10). Só a cena que segurou por último solta: uma cena já descartada não mexe na fila da nova. */
export const segurarElenco = (cena: object) => { dono = cena; }, soltarElenco = (cena: object) => { if (dono === cena) { dono = null; agendar(); } };

export function carregarElenco(id: string, versao: "sala" | "busto", prio: () => number = () => 0): Promise<ModeloElenco> {
  const ficha = ELENCO[id]; if (!ficha) return Promise.reject(new Error(`sem modelo 3D: ${id}`));
  const chave = `${id}-${versao}`; let p = cache.get(chave);
  if (!p) {
    p = new Promise<ModeloElenco>((ok, erro) => {
      fila.push({ url: `${BASE}${chave}.glb?v=${ficha.v}`, prio, erro, ok: (g) => {
        g.scene.traverse((o) => {
          o.userData.keep = true; const m = o as THREE.SkinnedMesh; if (!m.isSkinnedMesh) return;
          if (versao === "sala") { corpos.add(m.geometry); usarLeve(m.geometry, leves); }
          m.castShadow = m.receiveShadow = true; m.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, ficha.alt / 2, 0), ficha.alt * 0.8);   // vale para qualquer pose: dispensa recalcular
        });
        ok({ cena: g.scene, clipes: g.animations, ficha });
      } }); agendar();
    });
    p.catch(() => cache.delete(chave)); cache.set(chave, p);
  }
  return p;
}
export const clonarElenco = (m: ModeloElenco) => clonarComEsqueleto(m.cena) as THREE.Group;

let discoMat: THREE.MeshBasicMaterial | null = null; let discoGeo: THREE.PlaneGeometry | null = null;
/** Sombra de contato sob os pés (uma textura só para todo mundo). */
function disco(l: number, p: number) {
  if (!discoMat) {
    const c = document.createElement("canvas"); c.width = c.height = 128; const g = c.getContext("2d")!, r = g.createRadialGradient(64, 64, 4, 64, 64, 64);
    r.addColorStop(0, "rgba(0,0,0,.5)"); r.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = r; g.fillRect(0, 0, 128, 128);
    discoMat = new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false }); discoGeo = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2);
  }
  const m = new THREE.Mesh(discoGeo!, discoMat); m.scale.set(l, 1, p); m.position.y = 0.004; m.renderOrder = 1; return m;
}

/** Lençol sobre quem está deitado: plano que sobe no corpo e cai dos lados. */
function lencol(comp: number, larg: number) {
  const g = new THREE.PlaneGeometry(larg, comp, 20, 14).rotateX(-Math.PI / 2), p = g.attributes.position!;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), u = Math.abs(x) / 0.30; p.setY(i, 0.30 * Math.exp(-(u ** 4)) + 0.012 * Math.sin(z * 17 + x * 9) - (Math.abs(x) > larg / 2 - 0.06 ? 0.10 : 0)); }
  g.computeVertexNormals(); const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: "#dcebf2", roughness: 0.92, side: THREE.DoubleSide })); m.castShadow = m.receiveShadow = true; m.userData.own = true; return m;
}

export type Pose = "sentado" | "deitado" | "andando";
export interface Vivente {
  /** o modelo (ou o de reserva) já está em cena */ pronto: () => boolean;
  grupo: THREE.Group;
  /** troca a animação com transição; `uma`: toca uma vez e volta à anterior */
  tocar: (clipe: string, uma?: boolean) => void;
  atualizar: (dt: number) => void;
  soltar: () => void;
}

/**
 * Alguém do elenco numa sala. O lugar fica reservado de imediato; o modelo entra quando o arquivo chega.
 * Se o arquivo falhar ou demorar demais, entra `reserva` (se houver); se chegar depois, o modelo assume.
 */
export function vivente(id: string, o: { pose?: Pose; /** altura do assento */ assento?: number; fase?: number; prio?: () => number; reserva?: () => THREE.Object3D } = {}): Vivente {
  const grupo = new THREE.Group(); grupo.name = `elenco-${id}`; grupo.userData.cache = true;
  const fase = o.fase ?? 0; let mixer: THREE.AnimationMixer | null = null, atual: THREE.AnimationAction | null = null, clipes: THREE.AnimationClip[] = [], solto = false, reserva: THREE.Object3D | null = null;
  let base = o.pose === "sentado" ? "Sentado" : o.pose === "andando" ? "Andar" : "Parado"; let olhos: THREE.Mesh | null = null, tempo = 0, proxima = 0.8 + fase * 3.5;
  const tocar = (nome: string, uma = false) => {
    if (!uma) base = nome; if (!mixer) return; const c = clipes.find((x) => x.name === nome); if (!c) return;
    const a = mixer.clipAction(c); if (a === atual && !uma) return;
    a.reset(); a.setLoop(uma ? THREE.LoopOnce : THREE.LoopRepeat, uma ? 1 : Infinity); a.clampWhenFinished = uma; if (atual && atual !== a) a.crossFadeFrom(atual, 0.35, false); a.play(); atual = a;
  };
  const socorro = () => { if (solto || mixer || reserva || !o.reserva) return; reserva = o.reserva(); grupo.add(reserva); };
  const relogio = setTimeout(socorro, 15000);
  carregarElenco(id, "sala", o.prio).then((m) => {
    clearTimeout(relogio); if (solto) return; if (reserva) { grupo.remove(reserva); reserva = null; }
    const c = clonarElenco(m), e = ESCALA_SALA; c.scale.setScalar(e);
    if (o.pose === "sentado" && m.ficha.sentado) c.position.set(0, Math.max(-0.03, (o.assento ?? ASSENTO) - m.ficha.sentado[0]! * e), Math.max(0, -0.24 - m.ficha.sentado[1]! * e));
    if (o.pose === "deitado") { c.rotation.x = -Math.PI / 2; c.position.set(0, 0.78, m.ficha.alt * e * 0.88 - 0.7); const l = lencol(1.3, 0.94); l.position.set(0, 0.64, 0.40); grupo.add(l); }
    else grupo.add(disco(0.95, 0.75));
    c.traverse((x) => { const k = x as THREE.Mesh; if (!k.isMesh) return; sombraLeve(k); if (k.morphTargetDictionary?.piscar !== undefined) olhos = k; });
    grupo.add(c); clipes = m.clipes; mixer = new THREE.AnimationMixer(c); mixer.addEventListener("finished", () => tocar(base)); tocar(base); mixer.update(fase * 2.4);
  }).catch(() => { clearTimeout(relogio); socorro(); });
  return {
    grupo, tocar, pronto: () => !!mixer || !!reserva,
    atualizar: (dt) => {
      mixer?.update(dt); if (!olhos) return; tempo += dt; const t = tempo - proxima; if (t < 0) return;
      olhos.morphTargetInfluences![olhos.morphTargetDictionary!.piscar!] = t < 0.07 ? t / 0.07 : t < 0.12 ? 1 : Math.max(0, 1 - (t - 0.12) / 0.1);
      if (t > 0.22) { olhos.morphTargetInfluences![olhos.morphTargetDictionary!.piscar!] = 0; tempo = 0; proxima = 2.2 + ((proxima * 7.3) % 1) * 3.4; }
    },
    soltar: () => { solto = true; clearTimeout(relogio); mixer?.stopAllAction(); },
  };
}
