"use client";
import * as THREE from "three";
import type { Emotion } from "../../engine/types";
import { suavizarCabelo } from "./blender";
import { carregarElenco, clonarElenco } from "./elenco3d";
import { ambienteHDRI } from "./realismo";

/**
 * Retrato 3D: o busto do personagem, a luz e a câmera de uma conversa.
 * A mesma montagem gera as imagens dos retratos (tools/blender/retratos.mjs), por isso a troca da imagem pelo 3D não "pula".
 */

/** Janela do retrato (largura ÷ altura): a mesma dos retratos desenhados, 200 × 250. */
export const JANELA = 0.8;
/** Altura da janela em metros para quem não cabe no quadro calculado pela cabeça. */
const QUADRO: Readonly<Record<string, number>> = { guardiao: 1.42, gestor: 1.1 };
const GIRO = 0.2;                 // o corpo aponta de leve para o texto da conversa; a cabeça volta para quem joga

const MORFOS = ["piscar", "olhos_abertos", "sorriso", "boca_aberta", "boca_triste", "sobrancelha_raiva", "sobrancelha_surpresa", "sobrancelha_medo"] as const;
type Morfo = (typeof MORFOS)[number];
export type Pesos = Readonly<Partial<Record<Morfo, number>>>;
/** Emoção das falas → peso de cada expressão modelada no rosto. (Sem "piscar" parcial: a meio caminho, a pálpebra corta a íris.) */
export const PESOS: Readonly<Record<Emotion, Pesos>> = {
  neutro: { sorriso: 0.22, sobrancelha_surpresa: 0.15 },
  feliz: { sorriso: 0.95, sobrancelha_surpresa: 0.4 },
  serio: { sobrancelha_raiva: 0.12, boca_triste: 0.1 },
  irritado: { sobrancelha_raiva: 0.7, boca_triste: 0.6 },
  surpreso: { sobrancelha_surpresa: 1, olhos_abertos: 0.85, boca_aberta: 0.38 },
  triste: { sobrancelha_medo: 1.8, boca_triste: 0.85 },
  irônico: { sorriso: 0.6, sobrancelha_raiva: 0.3 },
  preocupado: { sobrancelha_medo: 1.35, boca_triste: 0.4, olhos_abertos: 0.3 },
};
/** Pesos com a boca aberta pela fala (0–1): sorrindo, a boca abre menos — as duas formas somadas esconderiam os dentes da frente. */
export function pesosDe(emocao: Emotion, boca: number): Record<Morfo, number> {
  const p = PESOS[emocao], r = {} as Record<Morfo, number>; for (const k of MORFOS) r[k] = p[k] ?? 0;
  r.boca_aberta = Math.max(r.boca_aberta, Math.min(1, boca) * (0.6 - 0.25 * r.sorriso)); r.boca_triste *= 1 - 0.4 * Math.min(1, boca); return r;
}

export interface EstadoRetrato { emocao: Emotion; falando: boolean; /** volume da voz (0–1) */ nivel: number; /** ponteiro (−1..1) */ olhar: { x: number; y: number }; reduzir: boolean }
export interface Retrato {
  cena: THREE.Scene;
  enquadrar: (largura: number, altura: number) => void;
  atualizar: (e: EstadoRetrato, dt: number) => void;
  /** pose e expressão exatas, sem transição (para gerar as imagens) */
  congelar: (pesos: Pesos) => void;
  desenhar: () => void;
  soltar: () => void;
}

const eixoY = new THREE.Vector3(0, 1, 0), eixoX = new THREE.Vector3(1, 0, 0);

export async function montarRetrato(id: string, renderer: THREE.WebGLRenderer, sombra: number): Promise<Retrato> {
  const scene = new THREE.Scene(); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.04;
  const [m, semAmbiente] = await Promise.all([carregarElenco(id, "busto"), ambienteHDRI(renderer, scene, 0.5)]);
  const { alt, cabeca } = m.ficha, corpo = clonarElenco(m); suavizarCabelo(corpo); corpo.rotation.y = GIRO; scene.add(corpo);

  // quadro: o topo do cabelo fica a 13% da borda de cima, com a cabeça ocupando perto de metade da altura
  const H = QUADRO[id] ?? (alt - cabeca) * 3.05, DIST = 2.3, meio = alt + H * 0.13 - H / 2;
  const cam = new THREE.PerspectiveCamera(20, JANELA, 0.3, 8); cam.position.set(0, meio + 0.03, DIST); cam.lookAt(0, meio, 0);

  // três luzes de estúdio sobre o ambiente: principal quente, preenchimento frio e contorno por trás
  scene.add(new THREE.HemisphereLight(0xfff3e4, 0x8f9cc4, 0.45));
  const luz = (cor: number, forca: number, x: number, y: number, z: number) => { const l = new THREE.DirectionalLight(cor, forca); l.position.set(x, cabeca + y, z); l.target.position.set(0, cabeca - 0.1, 0); scene.add(l, l.target); return l; };
  const principal = luz(0xffe9d0, 2.5, -1.5, 1.35, 2.1); luz(0xc4d4ff, 0.75, 2, 0.1, 1.7); luz(0xffe2b8, 2.2, 1.3, 1.1, -1.8);
  if (sombra) { principal.castShadow = true; principal.shadow.mapSize.set(sombra, sombra); principal.shadow.radius = 5; principal.shadow.bias = -0.0004; principal.shadow.normalBias = 0.02; const s = principal.shadow.camera; s.left = s.bottom = -0.8; s.right = s.top = 0.8; s.near = 0.5; s.far = 6; }

  const mixer = new THREE.AnimationMixer(corpo), acoes = new Map(m.clipes.map((c) => [c.name, mixer.clipAction(c)] as const));
  let atual = acoes.get("Parado")?.play();
  const rostos: THREE.Mesh[] = []; corpo.traverse((o) => { const k = o as THREE.Mesh; if (k.isMesh && k.morphTargetDictionary) { rostos.push(k); k.frustumCulled = false; } });
  const cab = corpo.getObjectByName("Head") ?? null, base = new THREE.Quaternion(), pq = new THREE.Quaternion(), r = new THREE.Quaternion(), r2 = new THREE.Quaternion();
  if (cab) base.copy(cab.quaternion);

  const v = pesosDe("neutro", 0);
  const por = () => { for (const f of rostos) for (const k of MORFOS) { const i = f.morphTargetDictionary![k]; if (i !== undefined) f.morphTargetInfluences![i] = v[k]; } };
  const gx = { v: 0 }, gy = { v: 0 };
  const cabeca3 = (yaw: number, pitch: number) => {
    if (!cab?.parent) return; corpo.updateMatrixWorld(true); cab.parent.getWorldQuaternion(pq);
    r.setFromAxisAngle(eixoY, yaw).multiply(r2.setFromAxisAngle(eixoX, pitch)); cab.quaternion.copy(base).premultiply(pq.clone().invert().multiply(r).multiply(pq));
  };
  /** o misturador só escreve no osso quando o valor muda: a pose da animação é guardada antes de somar o olhar */
  const passo = (dt: number) => { if (cab) cab.quaternion.copy(base); mixer.update(dt); if (cab) base.copy(cab.quaternion); };
  let boca = 0, piscada = 0, proxima = 1.6; passo(0); cabeca3(-GIRO * 0.8, 0); por();

  return {
    cena: scene,
    enquadrar: (l, a) => {   // a janela cabe inteira e encosta embaixo; o espaço que sobra mostra mais cena, como no retrato 2D
      const asp = l / a, h = (H / 2) * Math.max(1, JANELA / asp), y = meio - H / 2 + h; cam.aspect = asp; cam.fov = THREE.MathUtils.radToDeg(2 * Math.atan(h / DIST)); cam.position.y = y + 0.03; cam.lookAt(0, y, 0); cam.updateProjectionMatrix();
    },
    atualizar: (e, dt) => {
      const nome = e.falando ? "Falando" : "Parado", a = acoes.get(nome);
      if (a && a !== atual) { a.reset(); a.play(); if (atual) a.crossFadeFrom(atual, 0.4, false); atual = a; }
      passo(e.reduzir ? 0 : dt);
      const abre = e.falando ? Math.min(1, e.nivel * 2) : 0; boca += (abre - boca) * Math.min(1, dt * (abre > boca ? 26 : 16));
      const k = 1 - Math.exp(-dt * 9), alvo = pesosDe(e.emocao, boca);
      for (const n of MORFOS) v[n] += (alvo[n] - v[n]) * (n === "boca_aberta" ? 1 : k);
      piscada += dt; const t = piscada - proxima; const fechado = t < 0 ? 0 : t < 0.07 ? t / 0.07 : t < 0.12 ? 1 : Math.max(0, 1 - (t - 0.12) / 0.1); if (t > 0.22) { piscada = 0; proxima = 2 + ((proxima * 7.3) % 1) * 3.2; }
      const p0 = v.piscar, o0 = v.olhos_abertos; v.piscar = Math.max(p0, fechado); v.olhos_abertos = o0 * (1 - fechado); por(); v.piscar = p0; v.olhos_abertos = o0;
      const q = 1 - Math.exp(-dt * 5), ox = e.reduzir ? 0 : e.olhar.x, oy = e.reduzir ? 0 : e.olhar.y; gx.v += (ox - gx.v) * q; gy.v += (oy - gy.v) * q;
      cabeca3(-GIRO * 0.8 + gx.v * 0.2, -gy.v * 0.1);
    },
    congelar: (pesos) => { atual?.stop(); atual = acoes.get("Parado")?.reset().play(); mixer.setTime(0); if (cab) base.copy(cab.quaternion); for (const k of MORFOS) v[k] = pesos[k] ?? 0; por(); cabeca3(-GIRO * 0.8, 0); },
    desenhar: () => renderer.render(scene, cam),
    soltar: () => { mixer.stopAllAction(); mixer.uncacheRoot(corpo); semAmbiente(); principal.shadow.map?.dispose(); },
  };
}
