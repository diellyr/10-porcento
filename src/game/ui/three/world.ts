import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { NIVEIS } from "../../content/niveis";
import type { CharId, LocationId } from "../../engine/types";
import { assetEstatico, cofreBlender, pilhaDeDinheiro, type AssetAnimado } from "./blender";
import { ELENCO, ESCALA_SALA, elencoLeve, segurarElenco, soltarElenco, vivente, type Pose, type Vivente } from "./elenco3d";
import { TELA_ESPERA, desenharEspera } from "../telaEspera";
import { SALAS3D } from "./fichas";
import { LUGAR_DO_GESTOR, figurantesDoNivel } from "./figurantes";
import { personagemRealista } from "./realismo";
import { enquantoAnda } from "./carga";
import { DESCE, comumNovo, externo, guardarSo, montarSala, progressoDaSala, type Comum, type SalaPronta } from "./salas3d";
import type { Quality } from "./support";
import { ANCHORS, ROOM_D, ROOM_W, ROOMS, WALL_H, WALL_T, roomsDoNivel, type RoomDef } from "./world-data";

/**
 * O prédio em corte (casa de bonecas): cinco ou seis salas em volta de um corredor, com paredes que descem quando ficam entre a
 * câmera e o interior. Salas, corredor, jardim e rua vêm prontos do Blender (salas3d.ts); aqui eles são postos no lugar,
 * povoados e atualizados conforme o jogo anda.
 */
export interface WorldDyn { filaNivel: number; estoqueNivel: number; melhoria: number; luxo: number; degradacao: number; /** 0 a 2: quanta gente trabalha no posto de enfermagem */ equipe: number; /** a sala de observação do pátio foi entregue */ obra: boolean; filaMin: number; people: Array<{ room: LocationId; hotspotId: string; char: CharId; label: string }> }
export interface World {
  root: THREE.Group;
  center: (id: LocationId) => THREE.Vector3;
  anchor: (room: LocationId, hotspotId: string) => THREE.Vector3;
  /** altura de quem está no ponto (para o marcador ficar acima da cabeça) */
  altura: (hotspotId: string) => number;
  /** chão (x, z) e topo da cabeça de todos os que estão na sala, com fala ou não: nenhum botão é desenhado sobre um rosto */
  cabecas: (sala: LocationId, usar: (x: number, topo: number, z: number) => void) => void;
  setDynamic: (d: WorldDyn) => void;
  updateWalls: (cam: THREE.Vector3, dt: number) => void;
  /** vida: respiração e balanço de todos; quem está falando (hotspot) se mexe conforme o nível da voz */
  animate: (t: number, speaking: string | null, level: number) => void;
  /** sala em que a câmera está (null = mapa geral): dispara as animações de cada sala, como a porta do cofre */
  setSala: (sala: LocationId | null, reduzir: boolean) => void;
  /** o aparelho não acompanha: malhas leves em tudo, daqui em diante */ economizar: () => void;
  /** valores comuns às salas (luz ambiente e mapa de sombras da parte fixa) */ comum: Comum;
  /** o que se mexe ou muda durante o jogo: fica de fora do mapa de sombras da parte fixa */ vivos: () => THREE.Object3D[];
  /** muda quando uma sala termina de carregar */ versao: () => number;
  /** a sala já chegou? (antes disso ela é só piso e paredes lisas) */ pronta: (id: LocationId) => boolean;
  /** o que ainda falta chegar: salas e lado de fora */ faltam: () => number;
  /** quanto já chegou, de 0 a 1: de uma sala ou, sem dizer qual, do mapa todo */ progresso: (id?: LocationId) => number;
  /** quantas pessoas e versões de sala ainda estão a caminho */ chegando: () => number;
  /** avança animações de assets (sempre, mesmo com movimento reduzido: aí elas só saltam para o estado final) */
  tick: (dt: number) => void;
  dispose: () => void;
}
interface Wall { g: THREE.Object3D; nx: number; nz: number; sala: LocationId; /** 1 no lugar … 0 toda embaixo */ k: number; /** quanto sobra quando sai da frente */ resto: number; /** quantos metros desce (sem isso, encolhe) */ desce?: number }

/** Sala de trabalho do jogador em cada nível (onde fica a mesa de decisão). */
export function gabineteDoNivel(nivel: number): LocationId | null {
  if (nivel <= 1) return "administracao";
  if (nivel === 2) return "secretaria";
  return (NIVEIS[nivel]?.locais.find((l) => l.mesa)?.id as LocationId | undefined) ?? null;
}

const LADOS = { N: [0, -1], S: [0, 1], W: [-1, 0], E: [1, 0] } as const; type Lado = keyof typeof LADOS;
const bloco = (w: number, h: number, d: number, x: number, y: number, z: number) => new THREE.BoxGeometry(w, h, d).translate(x, y + h / 2, z);
const malha = (partes: THREE.BufferGeometry[], cor: string) => { const g = mergeGeometries(partes)!; partes.forEach((p) => p.dispose()); const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: cor, roughness: 0.9 })); m.castShadow = m.receiveShadow = true; return m; };

/** Enquanto a sala não chega: piso e paredes lisas, no mesmo lugar e com o mesmo vão da porta (na sala aberta, só uma mureta). Tapam a laje, a borda do corredor e a face de fora da parede vizinha, que não têm luz. */
function provisoria(r: RoomDef) {
  const grupo = new THREE.Group(), paredes = {} as Partial<Record<Lado, THREE.Mesh>>, aberta = SALAS3D[r.id]?.aberta; grupo.add(malha([bloco(ROOM_W + 0.4, 0.2, ROOM_D + 0.3, 0, -0.195, 0)], "#cbbfa9"));
  for (const lado of Object.keys(LADOS) as Lado[]) {
    if (aberta && lado === r.door) continue;
    const [nx, nz] = LADOS[lado], c = (nx ? ROOM_D : ROOM_W) / 2, trecho = (a: number, b: number, y0: number, h: number) => (nx ? bloco(WALL_T, h, b - a, 0, y0, (a + b) / 2) : bloco(b - a, h, WALL_T, (a + b) / 2, y0, 0));
    const m = malha(lado === r.door ? [trecho(-c, -1.9, 0, WALL_H), trecho(1.9, c, 0, WALL_H), trecho(-1.9, 1.9, 2.35, WALL_H - 2.35)] : [trecho(-c, c, 0, aberta ? 0.38 : WALL_H)], "#e6dece");
    m.position.set(nx * ROOM_W / 2, 0, nz * ROOM_D / 2); grupo.add(m); if (!aberta) paredes[lado] = m;
  }
  return { grupo, paredes };
}
/** Enquanto o lado de fora não chega: grama, calçada e corredor lisos. */
const terreno = () => { const g = new THREE.Group(); g.add(malha([bloco(70, 0.1, 48, 0, -0.32, -1)], "#7f9558"), malha([bloco(33, 0.12, 20.6, 0, -0.25, 0)], "#cfc6b4"), malha([bloco(31.4, 0.2, 2.1, 0, -0.2, 0)], "#d8cfbd")); return g; };
const liberar = (g: THREE.Object3D) => { g.removeFromParent(); g.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh) { m.geometry.dispose(); (m.material as THREE.Material).dispose(); } }); };
const pausa = (ms: number) => new Promise<void>((ok) => { setTimeout(ok, ms); });

export function buildWorld(q: Quality, nivel = 1): World {
  const SALAS = roomsDoNivel(nivel), root = new THREE.Group(), dynG = new THREE.Group(), genteG = new THREE.Group(); root.add(dynG, genteG);
  const comum = comumNovo(), prontas = new Map<string, SalaPronta>(), grupos = new Map<string, THREE.Group>(), espera = new Map<string, THREE.Group>(); let walls: Wall[] = [];
  let vivo = true, versao = 0, trocas = 0, obra = false, ultimo: WorldDyn | null = null, salaAtual: LocationId | null = null, reduzirMov = false, cofre: AssetAnimado | null = null;
  const fora = externo(SALAS.length); guardarSo([fora, ...SALAS.flatMap((r) => [r.id, `${r.id}-pronto`])]);

  for (const r of SALAS) {
    const g = new THREE.Group(), p = provisoria(r); g.position.set(r.cx, 0, r.cz); g.add(p.grupo); root.add(g); grupos.set(r.id, g); espera.set(r.id, p.grupo);
    for (const [lado, m] of Object.entries(p.paredes)) walls.push({ g: m, nx: LADOS[lado as Lado][0], nz: LADOS[lado as Lado][1], sala: r.id, k: 1, resto: 0.13 });
  }
  const chao = terreno(); root.add(chao);

  /* ───────── salas e lado de fora: chegam aos poucos ───────── */
  /** Tenta até conseguir (a rede do celular falha): espera 1,5 s e vai dobrando, até 20 s. */
  const insistir = async (id: string, centro: THREE.Vector3) => {
    for (let ms = 1500; vivo; ms = Math.min(20_000, ms * 2)) {
      try { const s = await montarSala(id, q, comum, centro); if (vivo) return s; s.soltar(); }
      catch (e) { if (vivo) console.warn(`Sala 3D ${id}: nova tentativa em ${ms / 1000} s`, e); await pausa(ms); }
    }
    return null;
  };
  /** Malha inteira só onde faz diferença: na alta, em tudo; na média, na sala vista e no que está em volta dela; na baixa (ou se o aparelho não acompanha), em nada. */
  let economia = q === "baixa"; const detalhar = () => { const mapa = salaAtual === null; elencoLeve(economia || (q === "media" && mapa)); for (const [id, s] of prontas) s.leve(economia || (q === "media" && (mapa || (id !== salaAtual && id !== fora)))); }; detalhar();
  const chegou = (id: string, s: SalaPronta) => { prontas.set(id, s); versao++; detalhar(); if (ultimo) setDynamic(ultimo); };
  /** O pátio tem duas versões: com a sala de observação em obra e com ela entregue. */
  const arquivo = (id: string) => (id === "patio" && obra ? "patio-pronto" : id), instalada = new Map<string, string>();
  const carregar = async (r: RoomDef) => {
    const g = grupos.get(r.id)!, arq = arquivo(r.id), s = await insistir(arq, g.position); if (!s) return; if (arq !== arquivo(r.id)) { s.soltar(); return carregar(r); }   // a obra foi entregue enquanto o arquivo vinha
    const antes = new Map(walls.filter((w) => w.sala === r.id).map((w) => [`${w.nx},${w.nz}`, w.k])); walls = walls.filter((w) => w.sala !== r.id); const e = espera.get(r.id); if (e) { liberar(e); espera.delete(r.id); } prontas.get(r.id)?.soltar(); g.add(s.grupo); instalada.set(r.id, arq);
    for (const [parte, m] of Object.entries(s.partes)) { const porta = parte === "porta", [nx, nz] = LADOS[porta ? r.door : (parte as Lado)]; walls.push({ g: m, nx, nz, sala: r.id, k: antes.get(`${nx},${nz}`) ?? 1, resto: porta ? 0 : 0.13, desce: porta ? DESCE + 0.3 : DESCE }); }
    if (r.id === "cofre") { cofre = cofreBlender(1.15, () => reduzirMov); cofre.grupo.position.set(3.0, 0, -2.55); cofre.grupo.rotation.y = -0.18; g.add(cofre.grupo); cofre.tocar(salaAtual === "cofre"); }   // o cofre animado: abre quando o jogador entra
    chegou(r.id, s);
  };
  const carregarFora = async () => { const s = await insistir(fora, new THREE.Vector3()); if (!s) return; liberar(chao); root.add(s.grupo); chegou(fora, s); };
  /** Primeiro a sala em que o jogador está; depois o lado de fora e as outras. Em internet lenta, baixar tudo junto atrasa a sala que ele quer ver: a fila só anda quando a sala chega, quando o download trava (ele continua sozinho) ou quando o jogador entra numa que ainda falta. */
  const buscar = async (fila: RoomDef[]) => {
    const proxima = () => fila.splice(Math.max(0, fila.findIndex((r) => r.id === salaAtual)), 1)[0];
    const uma = (r: RoomDef, ms: number) => enquantoAnda(carregar(r), () => progressoDaSala(arquivo(r.id), q), ms, () => !vivo || fila.some((x) => x.id === salaAtual));
    if (salaAtual) segurarElenco(root);
    await uma(proxima()!, 8000).finally(() => soltarElenco(root));
    await Promise.all([carregarFora(), (async () => { for (let r = proxima(); vivo && r; r = proxima()) await uma(r, 15_000); })()]);
  };
  void Promise.resolve().then(() => buscar([...SALAS]));                        // depois que a cena disser em que sala o jogador está

  const local = (room: LocationId, x: number, y: number, z: number) => new THREE.Vector3(ROOMS[room].cx + x, y, ROOMS[room].cz + z);

  /* ───────── pessoas: elenco do Blender em qualquer qualidade; continuam as mesmas quando o estado muda ───────── */
  interface Gente { v: Vivente; topo: number; sala: LocationId | null; hotspot?: string; de?: number; ate?: number; ido: number; volta: boolean; parado: boolean; fica: boolean; deitado: boolean }
  const gente = new Map<string, Gente>(), alturas = new Map<string, number>(); let quadro = 0, ultimaFala = -9;
  const chamar = (chave: string, id: string, sala: LocationId | null, pos: THREE.Vector3, yaw: number, o: { pose?: Pose; assento?: number; hotspot?: string; ate?: number; reserva?: () => THREE.Object3D } = {}) => {
    let g = gente.get(chave);
    if (!g) {
      const v = vivente(id, { pose: o.pose, assento: o.assento, reserva: o.reserva, fase: (gente.size * 0.37) % 1, prio: () => (sala === salaAtual ? 0 : 10) + (id.startsWith("fig_") ? 1 : 0) });
      v.grupo.position.copy(pos); v.grupo.rotation.y = yaw; genteG.add(v.grupo); g = { v, topo: (ELENCO[id]?.alt ?? 1.75) * ESCALA_SALA * (o.pose === "sentado" ? 0.8 : o.pose === "deitado" ? 0.55 : 1), sala, hotspot: o.hotspot, de: o.ate === undefined ? undefined : pos.x, ate: o.ate, ido: 0, volta: false, parado: false, fica: true, deitado: o.pose === "deitado" }; gente.set(chave, g);
    }
    g.fica = true; g.v.grupo.visible = !sala || prontas.has(sala) || o.pose === undefined;   // sentado ou deitado, só depois que a cadeira chega
  };
  const povoar = (d: WorldDyn) => {
    for (const g of gente.values()) g.fica = false;
    for (const f of figurantesDoNivel(nivel, SALAS.map((r) => r.id), d.filaNivel, d.equipe)) chamar(`f|${f.id}|${f.sala}|${f.x}|${f.z}`, f.id, f.sala, f.sala ? local(f.sala, f.x, 0, f.z) : new THREE.Vector3(f.x, 0, f.z), f.pose === "andando" ? Math.PI / 2 : f.yaw, { pose: f.pose, assento: f.assento, ate: f.ate });
    for (const pe of d.people) {
      const a = ANCHORS[pe.hotspotId]; if (!a || !grupos.has(pe.room)) continue;
      alturas.set(pe.hotspotId, (ELENCO[pe.char]?.alt ?? 1.75) * ESCALA_SALA);
      chamar(`p|${pe.hotspotId}|${pe.char}`, pe.char, pe.room, local(pe.room, a[0], 0, a[2]), 0.45 - a[0] * 0.1, { hotspot: pe.hotspotId, reserva: () => personagemRealista(pe.char, q !== "alta") });
    }
    const meu = gabineteDoNivel(nivel);                                         // o Gestor (o jogador) na própria sala
    if (meu) { const [x, z, giro] = LUGAR_DO_GESTOR(nivel, meu); chamar("gestor", "gestor", meu, local(meu, x, 0, z), giro); }
    for (const [k, g] of gente) if (!g.fica) { g.v.soltar(); genteG.remove(g.v.grupo); gente.delete(k); }
  };
  /** Quem está na sala vista anima todo quadro; os outros, a cada três (a cada seis na qualidade baixa). */
  const animarGente = (dt: number) => {
    let i = 0; quadro++; const longe = q === "baixa" ? 6 : 3;
    for (const g of gente.values()) {
      if (g.de !== undefined && g.parado !== reduzirMov) { g.parado = reduzirMov; g.v.tocar(reduzirMov ? "Parado" : "Andar"); if (reduzirMov) g.v.atualizar(1); }
      const passo = salaAtual === null || g.sala === salaAtual || g.sala === null ? 1 : longe; if (reduzirMov || (quadro + i++) % passo) continue;
      g.v.atualizar(dt * passo); if (g.de === undefined) continue;
      const o = g.v.grupo, comp = g.ate! - g.de; g.ido += dt * passo * 0.66 * (g.volta ? -1 : 1); if (g.ido > comp) { g.ido = comp; g.volta = true; } else if (g.ido < 0) { g.ido = 0; g.volta = false; }
      o.position.x = g.de + g.ido; o.rotation.y += ((g.volta ? -Math.PI / 2 : Math.PI / 2) - o.rotation.y) * (1 - Math.exp(-dt * passo * 7));
    }
  };

  /* ───────── parte dinâmica: refeita quando o estado muda ───────── */
  const telaDeEspera = (minutos: number) => {
    const [x = 0, y = 0, z = 0, w = 1, h = 1] = SALAS3D.recepcao!.tv!, c = document.createElement("canvas"); c.width = TELA_ESPERA.w; c.height = TELA_ESPERA.h; desenharEspera(c.getContext("2d")!, minutos);
    const mapa = new THREE.CanvasTexture(c); mapa.colorSpace = THREE.SRGBColorSpace; const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: mapa })); m.position.copy(local("recepcao", x, y, z)); m.userData.proprio = true; return m;
  };
  /** Ostentação (sátira): o gabinete do jogador acumula objetos conforme o patrimônio fictício cresce. */
  const ostentacao = (sala: LocationId, luxo: number) => {
    const g = new THREE.Group(), L = SALAS3D[sala]?.luxo ?? []; g.position.set(ROOMS[sala].cx, 0, ROOMS[sala].cz);
    const por = (i: number, o: () => THREE.Object3D) => { const l = L[i]; if (!l) return; const m = o(); m.position.set(l[0]!, l[1]!, l[2]!); m.rotation.y = l[3] ?? 0; g.add(m); };
    por(0, () => assetEstatico("trofeu", 1.5)); por(1, () => assetEstatico("maleta", 1.6, true));   // o troféu "Gestor do Ano" e a maleta aberta, cheia
    if (luxo > 1) { por(2, () => pilhaDeDinheiro(16, 1, 2.4)); por(3, () => pilhaDeDinheiro(10, 2, 2.4)); por(4, () => assetEstatico("maleta", 1.6, true)); }
    if (luxo > 2) { por(5, () => assetEstatico("trono", 1.3)); por(6, () => pilhaDeDinheiro(21, 3, 2.4)); }
    return g;
  };
  const setDynamic = (d: WorldDyn) => {
    ultimo = d; obra = d.obra; povoar(d);
    for (const r of SALAS) if (prontas.has(r.id) && instalada.get(r.id) !== arquivo(r.id)) { instalada.set(r.id, arquivo(r.id)); trocas++; void carregar(r).finally(() => { trocas--; }); }
    for (const o of [...dynG.children] as THREE.Mesh[]) {                       // os objetos do Blender são cópias: a forma e o material continuam guardados
      o.removeFromParent(); o.traverse((x) => { if ((x as THREE.InstancedMesh).isInstancedMesh) (x as THREE.InstancedMesh).dispose(); });
      if (o.userData.proprio) { o.geometry.dispose(); const m = o.material as THREE.MeshBasicMaterial; m.map?.dispose(); m.dispose(); }
    }
    const mostra: Record<string, boolean> = { melhoria: d.melhoria > 0, degradado: d.degradacao > 1, falta: d.estoqueNivel <= 1, estoque: d.estoqueNivel > 1, luxo: d.luxo > 0, carrao: d.luxo > 1, semcarrao: d.luxo <= 1 };
    for (const s of prontas.values()) for (const [nome, m] of s.extras) m.visible = !!mostra[nome];
    if (prontas.has("recepcao")) dynG.add(telaDeEspera(d.filaMin));
    const meu = gabineteDoNivel(nivel); if (d.luxo > 0 && meu && prontas.has(meu)) dynG.add(ostentacao(meu, d.luxo));
  };

  const updateWalls = (cam: THREE.Vector3, dt: number) => {
    for (const w of walls) {
      const r = ROOMS[w.sala], dx = cam.x - r.cx, dz = cam.z - r.cz, naFrente = (w.nx * dx + w.nz * dz) / (Math.hypot(dx, dz) || 1) > 0.18;
      w.k += ((naFrente ? w.resto : 1) - w.k) * (1 - Math.exp(-dt * 7)); if (w.desce) w.g.position.y = (w.k - 1) * w.desce; else w.g.scale.y = Math.max(0.01, w.k);
      if (w.desce && w.nx < 0) { const f = prontas.get(w.sala)?.feixes; if (f) f.visible = w.k > 0.75; }
    }
  };
  const animate = (t: number, speaking: string | null, level: number) => {
    if (level > 0.02) ultimaFala = t;
    for (const g of gente.values()) if (g.hotspot) g.v.tocar(g.hotspot === speaking && t - ultimaFala < 0.8 ? "Falando" : "Parado");
  };

  return {
    root, comum, vivos: () => [dynG, genteG, ...[...prontas.values()].flatMap((s) => [...s.extras.values()])], versao: () => versao, pronta: (id) => prontas.has(id), faltam: () => SALAS.length + 1 - prontas.size, progresso: (id) => (id ? progressoDaSala(arquivo(id), q) : prontas.size / (SALAS.length + 1)), chegando: () => trocas + [...gente.values()].filter((g) => !g.v.pronto()).length, setDynamic, updateWalls, animate,
    center: (id) => new THREE.Vector3(ROOMS[id].cx, 0, ROOMS[id].cz), anchor: (room, hs) => { const a = ANCHORS[hs] ?? [0, 1, 0]; return local(room, a[0], a[1], a[2]); },
    altura: (hs) => alturas.get(hs) ?? 1.98, cabecas: (sala, usar) => { for (const g of gente.values()) if (g.sala === sala) { const { position: o, rotation: { y: giro } } = g.v.grupo, d = g.deitado ? 0.85 : 0; usar(o.x - Math.sin(giro) * d, g.topo, o.z - Math.cos(giro) * d); } },   // deitado: a cabeça fica no travesseiro
    economizar: () => { economia = true; detalhar(); },
    setSala: (sala, reduzir) => { reduzirMov = reduzir; if (sala !== salaAtual) { salaAtual = sala; detalhar(); } cofre?.tocar(sala === "cofre"); },
    tick: (dt) => { cofre?.atualizar(dt); animarGente(dt); },
    dispose: () => { vivo = false; for (const s of prontas.values()) s.soltar(); for (const g of gente.values()) g.v.soltar(); },
  };
}
