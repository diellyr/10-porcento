"use client";
import { useEffect, useRef, useState } from "react";
import * as THREE from "three";
import { carregarAsset, suavizarCabelo } from "./blender";
import { clamp01, disposeTree, ease } from "./common";
import { ESCALA_SALA, carregarElenco, clonarElenco } from "./elenco3d";
import { ambienteHDRI } from "./realismo";
import { pixelRatioFor, type Quality } from "./support";

/** Medidas de tools/blender/sala_trono.py: topo do estrado, altura do assento acima dele e altura nominal do escabelo. */
const ESTRADO = 0.42, ASSENTO = 0.56, ESCABELO = 0.1;
/** Onde a coroa assenta em cada avatar, a partir da base do crânio na pose neutra: altura, profundidade, escala e inclinação para trás (varia com o cabelo). */
const COROA: Record<string, [number, number, number, number]> = { av1: [0.172, 0.022, 1.1, -0.1], av2: [0.16, -0.005, 0.96, -0.1], av3: [0.205, 0.004, 1.14, -0.1], av4: [0.178, 0.014, 1.1, -0.1], av5: [0.165, 0.006, 0.99, -0.1], av6: [0.172, 0.012, 1.08, -0.1] };
/** Expressões da cerimônia: sorriso na coroa, susto na auditoria. */
const FESTA: Record<string, number> = { sorriso: 0.9 }, SUSTO: Record<string, number> = { sobrancelha_medo: 1.5, olhos_abertos: 0.7, boca_triste: 0.7 };
/** Tempos da cena, em segundos: a coroa começa a descer, pousa, a auditoria chega. */
const DESCE = 0.9, POUSA = 3.5, AUDITORIA = 4.9, FIM = 9;

const sorteio = (s: number) => () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646;
/** Moedas em montes ao lado do trono e no piso, e algumas rolando pelos degraus. */
function posicoesDasMoedas() {
  const r = sorteio(4711), out: THREE.Matrix4[] = [], cima = new THREE.Vector3(0, 1, 0), n = new THREE.Vector3(), q = new THREE.Quaternion(), g = new THREE.Quaternion(), um = new THREE.Vector3();
  const por = (x: number, y: number, z: number, ang: number, inclina: number) => { n.set(Math.cos(ang) * inclina + (r() - 0.5) * 0.5, 1, Math.sin(ang) * inclina + (r() - 0.5) * 0.5).normalize(); q.setFromUnitVectors(cima, n).multiply(g.setFromAxisAngle(cima, r() * 6.28)); out.push(new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), q, um.setScalar(1.05 + r() * 0.15))); };
  for (const [cx, cy, cz, raio, alt, qtd] of [[-0.88, ESTRADO, 0.02, 0.27, 0.17, 95], [0.9, ESTRADO, -0.02, 0.25, 0.14, 80], [-2.3, 0, 1.0, 0.6, 0.34, 210], [2.35, 0, 0.9, 0.55, 0.3, 180]] as const)
    for (let i = 0; i < qtd; i++) { const a = r() * 6.283, p = Math.sqrt(r()); por(cx + Math.cos(a) * p * raio, cy + alt * (1 - p * p) + 0.006, cz + Math.sin(a) * p * raio, a, (1.6 * alt * p) / raio); }
  for (let i = 0; i < 70; i++) { const a = 0.15 + r() * 2.84, d = 0.7 + r() * 2.6, x = Math.cos(a) * d, z = -0.35 + Math.sin(a) * d; if (Math.abs(x) < 0.58 && d < 1.2) continue; const h = d < 1.18 ? ESTRADO : d < 1.58 ? 0.28 : d < 1.98 ? 0.14 : 0; if ([1.22, 1.62, 2.02].some((k) => Math.abs(d - k) < 0.05)) continue; out.push(new THREE.Matrix4().makeRotationY(r() * 6).setPosition(x, h + (Math.abs(x) < 0.52 ? 0.016 : 0.001), z)); }
  return out;
}
function textura(l: number, a: number, desenho: (g: CanvasRenderingContext2D) => void) { const c = document.createElement("canvas"); c.width = l; c.height = a; desenho(c.getContext("2d")!); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }
const halo = () => textura(128, 128, (g) => { const r = g.createRadialGradient(64, 64, 2, 64, 64, 64); r.addColorStop(0, "rgba(255,255,255,1)"); r.addColorStop(0.25, "rgba(255,225,160,.55)"); r.addColorStop(1, "rgba(255,170,60,0)"); g.fillStyle = r; g.fillRect(0, 0, 128, 128); });
/** Fita de interdição da auditoria, com uma leve barriga. */
function fita(mapa: THREE.Texture, a: THREE.Vector3, b: THREE.Vector3) {
  const comp = a.distanceTo(b), geo = new THREE.PlaneGeometry(1, 0.17, 48, 1), p = geo.attributes.position!, v = new THREE.Vector3(); mapa.repeat.x = comp / 2.1;
  for (let i = 0; i < p.count; i++) { const u = p.getX(i) + 0.5, y = p.getY(i); v.lerpVectors(a, b, u); p.setXYZ(i, v.x, v.y + y - 0.13 * 4 * u * (1 - u), v.z + 0.03 * Math.sin(u * 19) + y * 0.12 * Math.sin(u * 13)); }
  geo.computeVertexNormals(); const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: mapa, roughness: 0.45, side: THREE.DoubleSide })); m.castShadow = true; return m;
}
const CHAMA = {
  vertexShader: "uniform float t; varying vec2 vU; varying float vB; void main(){ vU = uv; vec4 w = modelMatrix * vec4(position, 1.0); float k = uv.y * uv.y; w.x += k * .07 * sin(t * 7.3 + w.y * 9.0 + w.x * 4.0); w.z += k * .05 * sin(t * 5.9 + w.y * 7.0); w.y += k * .05 * sin(t * 9.1 + w.x * 3.0); vec3 n = normalize(mat3(modelMatrix) * normal), o = normalize(cameraPosition - w.xyz); vB = abs(dot(n, o)); gl_Position = projectionMatrix * viewMatrix * w; }",
  fragmentShader: "uniform float forca; varying vec2 vU; varying float vB; void main(){ float a = pow(vB, 1.4) * (1.0 - pow(vU.y, 2.2)) * smoothstep(0.0, .12, vU.y + .06); vec3 c = mix(vec3(1.0, .80, .38), vec3(1.0, .30, .04), smoothstep(.1, .95, vU.y + (1.0 - vB) * .45)); gl_FragColor = vec4(c * forca * 1.5, a);\n#include <colorspace_fragment>\n}",
};

/**
 * Final "Imperador": coroação aparente. O avatar do jogador, na sala do trono, recebe a coroa que desce do alto;
 * então a auditoria corta a cerimônia (como no texto do final). Só ilustra o desfecho já calculado pelo motor.
 */
export default function Coroacao({ avatar, qualidade, reduzir }: { avatar: string; qualidade: Quality; reduzir: boolean }) {
  const host = useRef<HTMLDivElement>(null);
  const [etapa, setEtapa] = useState<"prepara" | "coroa" | "auditoria" | "falhou">("prepara");
  useEffect(() => {
    const el = host.current; if (!el) return;
    let vivo = true, raf = 0, semAmbiente = () => {}; let renderer: THREE.WebGLRenderer;
    try { renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: "default" }); } catch { setEtapa("falhou"); return; }
    renderer.setPixelRatio(pixelRatioFor(qualidade)); renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
    const lado = qualidade === "alta" ? 2048 : qualidade === "media" ? 1024 : 0; renderer.shadowMap.enabled = lado > 0; renderer.shadowMap.type = THREE.PCFShadowMap;
    el.appendChild(renderer.domElement); Object.assign(renderer.domElement.style, { width: "100%", height: "100%", display: "block" });
    const scene = new THREE.Scene(); scene.background = new THREE.Color(0x120b1e);
    const cam = new THREE.PerspectiveCamera(32, 1, 0.1, 40);

    // luz: principal quente de cima, contorno por trás, fogo dos tocheiros e, depois, o vermelho da auditoria
    const foco = new THREE.SpotLight(0xffdfb0, 98, 16, 0.5, 0.75, 1.5); foco.position.set(-2.2, 5.4, 4.4); foco.target.position.set(0, 1.2, 0); if (lado) { foco.castShadow = true; foco.shadow.mapSize.set(lado, lado); foco.shadow.bias = -0.0004; foco.shadow.normalBias = 0.015; foco.shadow.radius = 4; foco.shadow.camera.near = 2; foco.shadow.camera.far = 12; } scene.add(foco, foco.target);
    const frio = new THREE.DirectionalLight(0xb9a6ff, 0.8); frio.position.set(3.5, 2.2, 3); scene.add(frio); const contorno = new THREE.DirectionalLight(0xffc98a, 1.3); contorno.position.set(0.6, 4, -2.2); contorno.target.position.set(0, 1.4, 0.4); scene.add(contorno, contorno.target);
    const tochas = [-1, 1].map((s) => { const l = new THREE.PointLight(0xff8a3a, 3.2, 5.5, 1.7); l.position.set(s * 1.72, 1.86, -0.3); scene.add(l); return l; });
    const alarmes = [-1, 1].map((s) => { const l = new THREE.PointLight(0xff1626, 0, 9, 1.3); l.position.set(s * 2.4, 2.5, 2.2); scene.add(l); return l; });
    const mapaHalo = halo(), brilho = (cor: number, esc: number, x: number, y: number, z: number) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: mapaHalo, color: cor, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: 0.55 })); s.scale.setScalar(esc); s.position.set(x, y, z); scene.add(s); return s; };
    const auras = [-1, 1].map((s) => brilho(0xff9a4a, 1.0, s * 1.72, 1.74, -0.33)), luzCoroa = brilho(0xffd98a, 1.3, 0, 3, 0);
    const uChama = { t: { value: 0 }, forca: { value: 1 } };

    let cena: { coroa: THREE.Object3D; topo: (alvo: THREE.Matrix4) => void; animar: (t: number, dt: number, susto: number) => void; fitas: THREE.Mesh[]; po: THREE.Points } | null = null;
    Promise.all([carregarAsset("sala-trono"), carregarAsset("moeda"), carregarElenco(avatar, "sala"), ambienteHDRI(renderer, scene, 0.42)]).then(([sala, moeda, m, fim]) => {
      if (!vivo) { fim(); return; } semAmbiente = fim;
      const s = sala.cena.clone(true); s.traverse((o) => { const k = o as THREE.Mesh; if (!k.isMesh) return; const nome = (k.material as THREE.Material).name; k.castShadow = !["parede", "piso", "tapete"].includes(nome); k.receiveShadow = true; if (nome === "ouro") { const o2 = k.material as THREE.MeshStandardMaterial; o2.envMap = scene.environment; o2.envMapIntensity = 0.85; o2.envMapRotation.copy(scene.environmentRotation); } if (nome === "fogo") { k.material = new THREE.ShaderMaterial({ ...CHAMA, uniforms: uChama, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide }); k.castShadow = false; k.renderOrder = 2; } }); scene.add(s);
      const coroa = s.getObjectByName("Coroa")!, escabelo = s.getObjectByName("Escabelo")!; scene.add(coroa);

      // o avatar no trono: o quadril encontra a almofada e o escabelo sobe até os pés dele
      const c = clonarElenco(m), e = ESCALA_SALA, mixer = new THREE.AnimationMixer(c), clipe = m.clipes.find((k) => k.name === "Sentado"), cabeca = c.getObjectByName("Head"), [ay, az, ae, inc] = COROA[avatar] ?? COROA.av1!; c.updateMatrixWorld(true);
      // lugar da coroa em relação ao osso da cabeça, tirado da pose neutra (antes de sentar)
      const assenta = cabeca?.matrixWorld.clone().invert().multiply(new THREE.Matrix4().compose(new THREE.Vector3(0, m.ficha.cabeca + ay, az), new THREE.Quaternion().setFromEuler(new THREE.Euler(inc, 0, 0)), new THREE.Vector3(ae, ae, ae))); c.scale.setScalar(e); if (clipe) mixer.clipAction(clipe).play(); mixer.update(0);
      const rostos: THREE.SkinnedMesh[] = []; c.traverse((o) => { const k = o as THREE.SkinnedMesh; if (!k.isSkinnedMesh) return; k.frustumCulled = false; if (k.morphTargetDictionary) rostos.push(k); }); suavizarCabelo(c); const quadril = c.getObjectByName("pelvis"), v = new THREE.Vector3();
      c.updateMatrixWorld(true); quadril?.getWorldPosition(v); const pes = Math.max(0.03, ASSENTO - 0.02 - ((quadril ? v.y : 0.55) - 0.11)); c.position.set(0, ESTRADO + pes, 0.03); scene.add(c); escabelo.position.y = ESTRADO; escabelo.scale.y = pes / ESCABELO;
      const partes: Array<[THREE.BufferGeometry, THREE.Material, THREE.Matrix4]> = []; moeda.cena.updateMatrixWorld(true); moeda.cena.traverse((o) => { const k = o as THREE.Mesh; if (k.isMesh) partes.push([k.geometry, k.material as THREE.Material, k.matrixWorld]); });
      const lugar = posicoesDasMoedas(), mm = new THREE.Matrix4(); for (const [g, mat, base] of partes) { const im = new THREE.InstancedMesh(g, mat, lugar.length); lugar.forEach((p, k) => im.setMatrixAt(k, mm.multiplyMatrices(p, base))); im.castShadow = im.receiveShadow = true; scene.add(im); }
      const mapaFita = textura(1024, 84, (g) => { g.fillStyle = "#d3202e"; g.fillRect(0, 0, 1024, 84); g.fillStyle = "#fff"; g.fillRect(0, 6, 1024, 5); g.fillRect(0, 73, 1024, 5); g.font = "800 50px 'Fredoka Variable', 'Nunito Variable', sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("AUDITORIA  •  NÃO ULTRAPASSE", 512, 45); }); mapaFita.wrapS = THREE.RepeatWrapping;
      const f1 = fita(mapaFita, new THREE.Vector3(-2.5, 1.62, 0.95), new THREE.Vector3(2.5, 0.66, 1.0)), f2 = fita(mapaFita.clone(), new THREE.Vector3(-2.5, 0.62, 1.08), new THREE.Vector3(2.5, 1.5, 1.04)); f1.visible = f2.visible = false; scene.add(f1, f2);
      const r = sorteio(99), pp = new Float32Array(90 * 3); for (let k = 0; k < 90; k++) pp.set([(r() - 0.5) * 3.4, 0.6 + r() * 3, -0.6 + r() * 1.9], k * 3); const gp = new THREE.BufferGeometry(); gp.setAttribute("position", new THREE.BufferAttribute(pp, 3)); const po = new THREE.Points(gp, new THREE.PointsMaterial({ map: mapaHalo, size: 0.05, color: 0xffd27a, transparent: true, opacity: 0.8, depthWrite: false, blending: THREE.AdditiveBlending })); scene.add(po);

      cena = {
        coroa, fitas: [f1, f2], po,
        topo: (alvo) => { if (cabeca && assenta) alvo.multiplyMatrices(cabeca.matrixWorld, assenta); },
        animar: (t, dt, susto) => {
          mixer.update(dt); const pisca = Math.max(0, 1 - Math.abs((t % 3.7) - 3.5) / 0.09) * (1 - susto), alegria = 0.35 + 0.65 * ease(clamp01((t - POUSA + 0.3) / 0.6));
          for (const f of rostos) for (const [k, n] of Object.entries(f.morphTargetDictionary!)) f.morphTargetInfluences![n] = k === "piscar" ? pisca : (FESTA[k] ?? 0) * alegria * (1 - susto) + (SUSTO[k] ?? 0) * susto;
        },
      };
      t0 = performance.now(); setEtapa(reduzir ? "auditoria" : "coroa"); el.dataset.pronto = "1";
    }).catch(() => { if (vivo) setEtapa("falhou"); });

    const tam = () => { const w = el.clientWidth, h = Math.max(1, el.clientHeight); renderer.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); };
    tam(); const ro = new ResizeObserver(tam); ro.observe(el);
    let t0 = performance.now(), antes = t0, aud = reduzir; const topo = new THREE.Matrix4(), pos = new THREE.Vector3(), giro = new THREE.Quaternion(), tam3 = new THREE.Vector3(), torto = new THREE.Quaternion();
    const dev = new URLSearchParams(location.search), fixo = Number(dev.get("t") ?? NaN), lupa = Number(dev.get("z") ?? 0);   // instante e lupa na coroa: só na galeria de desenvolvimento
    const quadro = (agora: number) => {
      if (!vivo) return; raf = requestAnimationFrame(quadro); if (!cena) return;
      const t = Number.isFinite(fixo) ? fixo : reduzir ? FIM : Math.max(0, agora - t0) / 1000, dt = reduzir ? 0 : Math.min(0.1, Math.max(0, agora - antes) / 1000); antes = agora;
      const susto = clamp01((t - AUDITORIA) / 0.35), festa = 1 - susto; cena.animar(t, dt, susto);
      // câmera: do salão inteiro ao plano do trono
      const k = ease(clamp01(t / 4.6)), estreita = cam.aspect < 1 ? 0.55 : 0; cam.position.set(1.5 - k * 1.1, 2.75 - k * 0.55, 7.3 - k * 2.9 + estreita); cam.lookAt(0, 1.95 - k * 0.08, 0);
      // coroa: desce girando, pousa e, no susto, escorrega para o lado
      const kc = clamp01((t - DESCE) / (POUSA - DESCE)), ec = 1 - Math.pow(1 - kc, 2.2), torta = ease(clamp01((t - AUDITORIA - 0.1) / 0.45));
      scene.updateMatrixWorld(true); cena.topo(topo); topo.decompose(pos, giro, tam3); cena.coroa.position.copy(pos); cena.coroa.position.y += (1 - ec) * 1.9; cena.coroa.quaternion.copy(giro).multiply(torto.setFromAxisAngle(pos.set(0, 0, 1), -0.28 * torta)); cena.coroa.scale.copy(tam3); cena.coroa.rotateY((1 - ec) * 4);
      const pouso = Math.exp(-Math.pow((t - POUSA) / 0.28, 2)); luzCoroa.position.copy(cena.coroa.position); luzCoroa.position.y += 0.08; luzCoroa.position.z -= 0.25; luzCoroa.scale.setScalar(1.1 + pouso * 2.2); (luzCoroa.material as THREE.SpriteMaterial).opacity = (0.34 * festa + pouso * 0.5) * clamp01((t - 0.3) / 0.6);
      // fogo, poeira dourada e a virada para o vermelho
      uChama.t.value = t; tochas.forEach((l, n) => { const f = 0.86 + 0.14 * Math.sin(t * 11 + n * 2) * Math.sin(t * 6.3 + n); l.intensity = 3.2 * f * (1 - 0.35 * susto); auras[n]!.scale.setScalar(0.95 + f * 0.14); });
      const pm = cena.po.material as THREE.PointsMaterial; pm.opacity = 0.75 * festa; cena.po.position.y = -((t * 0.09) % 0.6); cena.po.rotation.y = Math.sin(t * 0.2) * 0.1;
      if (susto > 0 && !aud) { aud = true; setEtapa("auditoria"); } const pulso = (n: number) => (reduzir ? 0.65 : Math.pow(0.5 + 0.5 * Math.sin(t * 7.5 + n * Math.PI), 1.6)); alarmes.forEach((l, n) => { l.intensity = 26 * susto * pulso(n); });
      foco.intensity = 98 * (1 - 0.35 * susto); contorno.intensity = 1.3 * (1 - 0.4 * susto); cena.fitas.forEach((f, n) => { const kf = ease(clamp01((t - AUDITORIA - 0.25 - n * 0.22) / 0.4)); f.visible = kf > 0; f.scale.x = kf; f.position.x = (n ? 1 : -1) * 2.5 * (1 - kf); });
      if (lupa) { cam.fov = 32 / lupa; cam.updateProjectionMatrix(); cam.position.x = Number(dev.get("x") ?? cam.position.x); cam.lookAt(cena.coroa.position.x, cena.coroa.position.y - 0.12, cena.coroa.position.z); }
      renderer.render(scene, cam);
    };
    raf = requestAnimationFrame(quadro);
    return () => { vivo = false; cancelAnimationFrame(raf); ro.disconnect(); disposeTree(scene); mapaHalo.dispose(); semAmbiente(); renderer.dispose(); renderer.forceContextLoss(); renderer.domElement.remove(); };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  if (etapa === "falhou") return null;   // sem 3D ou sem os arquivos, o final fica só com o texto
  const [selo, cor] = { prepara: ["👑 Preparando a cerimônia…", "bg-[#3a2a5c] text-white"], coroa: ["👑 Coroação aparente", "bg-[#ffe28a] text-[#3a2a08]"], auditoria: ["🚨 Auditoria em andamento", "bg-[#c8323c] text-white"] }[etapa] as [string, string];
  return (
    <div className="relative mx-auto aspect-[4/5] max-h-[78dvh] w-full max-w-4xl overflow-hidden rounded-2xl bg-[#120b1e] sm:aspect-[16/9]">
      <div ref={host} className="absolute inset-0" role="img" aria-label="Coroação aparente: você no trono recebe a coroa, até a auditoria interromper a cerimônia." />
      <p className={`pointer-events-none absolute left-1/2 top-3 -translate-x-1/2 whitespace-nowrap rounded-full px-4 py-1.5 text-sm font-extrabold shadow-lg ${cor}`} role="status">{selo}</p>
    </div>
  );
}
