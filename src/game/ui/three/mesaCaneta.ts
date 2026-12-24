import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { grain } from "./estudo/tex";
import { tampoMadeira } from "./realismo";

/** Mesa onde o jogador assina: documento, risque-rabisque, plaqueta, xícara e carimbo. Medidas em palmos da mão. */
export const PW = 2.7, PH = 3.5;                                  // folha
export const CW = 1024, CH = Math.round(CW * (PH / PW));          // folha em pixels

const cor = (m: THREE.MeshPhysicalMaterialParameters) => new THREE.MeshPhysicalMaterial(m);
const giro = (perfil: Array<[number, number]>, mat: THREE.Material, seg = 48) => new THREE.Mesh(new THREE.LatheGeometry(perfil.map(([r, y]) => new THREE.Vector2(r, y)), seg), mat);

/** Desenho do documento. A tinta da caneta é riscada por cima, no mesmo quadro. */
export function folha(papel: string, nome: string) {
  const c = document.createElement("canvas"); c.width = CW; c.height = CH; const g = c.getContext("2d")!;
  g.fillStyle = "#fbf7ec"; g.fillRect(0, 0, CW, CH); g.textBaseline = "alphabetic";
  const paragrafo = (texto: string, x: number, y: number, larg: number, passo: number) => { let linha = ""; for (const p of texto.split(" ")) { const t = linha ? `${linha} ${p}` : p; if (linha && g.measureText(t).width > larg) { g.fillText(linha, x, y); y += passo; linha = p; } else linha = t; } g.fillText(linha, x, y); return y + passo; };
  // timbre
  g.strokeStyle = "#1f6b4a"; g.lineWidth = 6; g.beginPath(); g.arc(128, 122, 46, 0, 7); g.stroke(); g.lineWidth = 2; g.beginPath(); g.arc(128, 122, 37, 0, 7); g.stroke();
  g.fillStyle = "#1f6b4a"; g.textAlign = "center"; g.font = "800 27px 'Fredoka Variable', 'Nunito Variable', sans-serif"; g.fillText("10%", 128, 132); g.textAlign = "left";
  g.font = "700 28px 'Fredoka Variable', 'Nunito Variable', sans-serif"; g.fillText("MEUS 10%", 196, 116); g.fillStyle = "#6b6350"; g.font = "600 21px 'Nunito Variable', sans-serif"; g.fillText("Documento fictício do jogo, sem validade", 196, 146);
  g.fillStyle = "#1f6b4a"; g.fillRect(80, 192, CW - 160, 3);
  // título e texto
  g.fillStyle = "#1d2338"; g.font = "700 40px 'Fredoka Variable', 'Nunito Variable', sans-serif"; let y = paragrafo(papel.replace(/\s+—\s+documento fict[ií]cio.*$/i, ""), 80, 262, CW - 160, 48) + 14;
  g.fillStyle = "#2b2a26"; g.font = "600 25px 'Nunito Variable', sans-serif";
  for (const t of [`Este documento registra a decisão de ${nome} na partida em andamento.`, "As pessoas, os órgãos, as empresas e os valores citados são inventados. Qualquer semelhança com a vida real é coincidência ou sátira.", "A escolha e as consequências ficam no histórico da partida. Quem assina responde pelo que assinou."]) y = paragrafo(t, 80, y, CW - 160, 36) + 16;
  const fimTexto = (y - 52 + 14) / CH;
  // campo da assinatura
  g.strokeStyle = "#7d745c"; g.lineWidth = 2.5; g.beginPath(); g.moveTo(150, CH * 0.8); g.lineTo(CW - 150, CH * 0.8); g.stroke();
  g.fillStyle = "#6b6350"; g.font = "600 25px 'Nunito Variable', sans-serif"; g.textAlign = "center"; g.fillText(nome, CW / 2, CH * 0.8 + 62); g.textAlign = "left";
  g.lineCap = "round"; g.lineJoin = "round";
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  let ult: { x: number; y: number } | null = null, larg = 3.5;
  return {
    tex,
    /** onde termina o texto, de 0 (topo da folha) a 1 */
    fimTexto,
    /** risca do ponto anterior até (x, z), em palmos; o traço engrossa conforme a direção, como numa pena */
    riscar: (x: number, z: number, encostada: boolean, peso = 1) => {
      const a = ult, b = { x: (x / PW + 0.5) * CW, y: (z / PH + 0.5) * CH }; ult = encostada ? b : null; if (!encostada || !a) return;
      const d = Math.hypot(b.x - a.x, b.y - a.y); if (d < 0.01) return; larg += (peso * (2.6 + 3.6 * Math.abs(((b.x - a.x) * 0.5 + (b.y - a.y) * 0.87) / d)) - larg) * Math.min(1, d / 9);
      g.strokeStyle = "#16338f"; g.lineWidth = larg; g.beginPath(); g.moveTo(a.x, a.y); g.lineTo(b.x, b.y); g.stroke(); tex.needsUpdate = true;
    },
    carimbar: () => {
      g.save(); g.translate(CW * CARIMBO.u, CH * CARIMBO.v); g.rotate(-CARIMBO.giro); g.globalAlpha = 0.86; g.strokeStyle = g.fillStyle = "#2a49b8"; g.lineWidth = 8; g.beginPath(); g.roundRect(-160, -52, 320, 104, 12); g.stroke(); g.lineWidth = 2.5; g.beginPath(); g.roundRect(-149, -41, 298, 82, 7); g.stroke();
      g.font = "800 54px 'Fredoka Variable', sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("PARECER", 0, 4); g.restore(); tex.needsUpdate = true;
    },
  };
}
const CARIMBO = { u: 0.66, v: 0.62, giro: 0.16 };

function plaqueta(nome: string) {
  const c = document.createElement("canvas"); c.width = 512; c.height = 112; const g = c.getContext("2d")!, r = g.createLinearGradient(0, 0, 512, 112); r.addColorStop(0, "#e9c36a"); r.addColorStop(0.45, "#f8e3a4"); r.addColorStop(1, "#c99a37"); g.fillStyle = r; g.fillRect(0, 0, 512, 112);
  g.strokeStyle = "#7a5414"; g.lineWidth = 3; g.strokeRect(9, 9, 494, 94); g.fillStyle = "#4a3009"; g.textAlign = "center"; g.textBaseline = "middle"; let k = 50; do { g.font = `700 ${k}px 'Fredoka Variable', 'Nunito Variable', sans-serif`; k -= 3; } while (g.measureText(nome.toUpperCase()).width > 450 && k > 18); g.fillText(nome.toUpperCase(), 256, 59);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}

function carimbo() {
  const o = new THREE.Group(), madeira = cor({ color: "#7c3f1c", roughness: 0.34, clearcoat: 0.7, clearcoatRoughness: 0.22 }), ouro = cor({ color: "#e0ae49", metalness: 1, roughness: 0.24 });
  const base = new THREE.Mesh(new RoundedBoxGeometry(0.9, 0.17, 0.36, 3, 0.04), madeira); base.position.y = 0.125; const borracha = new THREE.Mesh(new RoundedBoxGeometry(0.84, 0.05, 0.3, 2, 0.015), cor({ color: "#8d2f2b", roughness: 0.8 })); borracha.position.y = 0.025;
  const cabo = giro([[0, 1.02], [0.1, 1.0], [0.165, 0.92], [0.18, 0.82], [0.15, 0.7], [0.095, 0.58], [0.075, 0.46], [0.09, 0.34], [0.13, 0.26], [0.14, 0.2]], madeira), anel = giro([[0.075, 0.5], [0.096, 0.49], [0.1, 0.46], [0.096, 0.43], [0.075, 0.42]], ouro, 32); o.add(base, borracha, cabo, anel); return o;
}

function xicara() {
  const o = new THREE.Group(), louca = cor({ color: "#f3f1ea", roughness: 0.18, clearcoat: 1, clearcoatRoughness: 0.08, side: THREE.DoubleSide }), friso = cor({ color: "#e0ae49", metalness: 1, roughness: 0.22 });
  const pires = giro([[0, 0.035], [0.3, 0.035], [0.36, 0.05], [0.62, 0.115], [0.635, 0.105], [0.38, 0.02], [0.32, 0], [0, 0]], louca, 56), copo = giro([[0, 0.06], [0.2, 0.06], [0.22, 0.08], [0.3, 0.2], [0.37, 0.4], [0.395, 0.58], [0.375, 0.58], [0.35, 0.4], [0.28, 0.21], [0.18, 0.11], [0, 0.1]], louca, 56);
  const cafe = new THREE.Mesh(new THREE.CircleGeometry(0.365, 48), cor({ color: "#3a1c0d", roughness: 0.12, envMapIntensity: 0.35 })); cafe.rotation.x = -Math.PI / 2; cafe.position.y = 0.5; const aro = new THREE.Mesh(new THREE.TorusGeometry(0.385, 0.011, 10, 64), friso); aro.rotation.x = Math.PI / 2; aro.position.y = 0.581;
  const asa = new THREE.Mesh(new THREE.TorusGeometry(0.135, 0.032, 14, 40, Math.PI * 1.25), louca); asa.position.set(0.37, 0.34, 0); asa.rotation.z = -Math.PI * 0.62; o.add(pires, copo, cafe, aro, asa); return o;
}

export interface MesaCaneta { folha: ReturnType<typeof folha>; /** k de 0 (fora do quadro) a 1 (encostado no papel) */ carimbo: (k: number) => void }

export async function montarMesa(scene: THREE.Scene, papel: string, nome: string, comCarimbo: boolean): Promise<MesaCaneta> {
  const g = new THREE.Group(); scene.add(g);
  const por = (o: THREE.Object3D, x: number, y: number, z: number, giroY = 0) => { o.position.set(x, y, z); o.rotation.y = giroY; o.traverse((m) => { m.castShadow = m.receiveShadow = true; }); g.add(o); return o; };
  const tampo = new THREE.Mesh(new THREE.PlaneGeometry(24, 18), await tampoMadeira([3.4, 2.5])); tampo.rotation.x = -Math.PI / 2; tampo.position.y = -0.05; tampo.receiveShadow = true; g.add(tampo);
  // risque-rabisque de couro com cantoneiras douradas
  const couro = cor({ color: "#123d31", roughness: 0.5, clearcoat: 0.35, clearcoatRoughness: 0.4, bumpMap: grain(), bumpScale: 0.5 }), ouro = cor({ color: "#dba945", metalness: 1, roughness: 0.27 }), LB = 4.9, PB = 4.3; por(new THREE.Mesh(new RoundedBoxGeometry(LB, 0.05, PB, 3, 0.024), couro), 0, -0.025, 0.05);
  const canto = new THREE.Shape(); canto.moveTo(0, 0); canto.lineTo(0.42, 0); canto.lineTo(0, 0.42); const geoCanto = new THREE.ExtrudeGeometry(canto, { depth: 0.012, bevelEnabled: true, bevelSize: 0.008, bevelThickness: 0.006, bevelSegments: 2 });
  for (const [sx, sz, r] of [[-1, -1, 0], [1, -1, -1], [1, 1, 2], [-1, 1, 1]] as const) { const m = new THREE.Mesh(geoCanto, ouro), eixo = new THREE.Group(); m.rotation.x = Math.PI / 2; eixo.add(m); por(eixo, sx * (LB / 2 + 0.006), 0.016, 0.05 + sz * (PB / 2 + 0.006), (r * Math.PI) / 2); }
  // documento por cima de duas folhas levemente desencontradas, com um canto erguido
  const f = folha(papel, nome), branco = cor({ color: "#efe9da", roughness: 0.95 });
  for (const [x, z, r, y] of [[0.05, -0.05, 0.035, 0.003], [-0.045, 0.03, -0.022, 0.007]] as const) { const m = new THREE.Mesh(new THREE.PlaneGeometry(PW, PH), branco); m.rotation.set(-Math.PI / 2, 0, r); m.position.set(x, y, z); m.receiveShadow = true; g.add(m); }
  const geo = new THREE.PlaneGeometry(PW, PH, 27, 35), p = geo.attributes.position!; for (let i = 0; i < p.count; i++) { const d = Math.max(0, 0.62 - Math.hypot(p.getX(i) + PW / 2, p.getY(i) - PH / 2)); p.setZ(i, d * d * 0.45); } geo.computeVertexNormals();
  const doc = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: f.tex, roughness: 0.93, side: THREE.DoubleSide })); doc.rotation.x = -Math.PI / 2; doc.position.y = 0.012; doc.receiveShadow = doc.castShadow = true; g.add(doc);
  // objetos em volta
  const placa = new THREE.Group(), pe = new THREE.Mesh(new RoundedBoxGeometry(2.1, 0.42, 0.3, 3, 0.05), cor({ color: "#4a2412", roughness: 0.35, clearcoat: 0.8, clearcoatRoughness: 0.2 })), chapa = new THREE.Mesh(new THREE.PlaneGeometry(1.86, 0.4), cor({ map: plaqueta(nome), metalness: 0.75, roughness: 0.32 })); pe.position.y = 0.2; pe.rotation.x = -0.5; chapa.position.set(0, 0.275, 0.135); chapa.rotation.x = -0.5; placa.add(pe, chapa); por(placa, -0.9, -0.05, -2.75, 0.1);
  por(xicara(), -3.25, -0.05, -0.75, 2.5); const k = carimbo(); if (comCarimbo) por(k, 0, 9, 0); else por(k, 3.0, -0.05, -0.95, 0.5);
  const alvo = new THREE.Vector3((CARIMBO.u - 0.5) * PW, 0.013, (CARIMBO.v - 0.5) * PH);
  return { folha: f, carimbo: (v) => { if (!comCarimbo) return; k.visible = v > 0; k.position.set(alvo.x + (1 - v) * 0.5, alvo.y + (1 - v) * 4.6, alvo.z - (1 - v) * 1.4); k.rotation.set((1 - v) * 0.35, CARIMBO.giro, 0); } };
}
