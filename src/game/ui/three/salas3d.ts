"use client";
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { baixar, quantoChegou } from "./carga";
import { abrirGlbz } from "./glbz";
import { lerLeves, sombraLeve, usarLeve } from "./leve";
import { MeshoptJS } from "./meshopt";
import type { Quality } from "./support";
import { SALAS3D } from "./fichas";

/**
 * Salas produzidas por tools/blender/salas (fazer.py → public/jogo/3d/salas/<sala>.glbz).
 * A luz ambiente e a rebatida vêm calculadas do Blender (mapa de luz nas superfícies grandes, vértices nas peças pequenas).
 * A luz principal é a do jogo: a sala traz só o quanto dela chega em cada ponto, e as pessoas fazem sombra de verdade por cima.
 * Um material só para a sala inteira: madeira, tecido, metal e vidro saem de uma pilha de texturas comum a todas as salas.
 * O corredor, a praça, o jardim e a rua (externo-5 e externo-6) são feitos do mesmo jeito.
 */
const BASE = "/jogo/3d/salas/", CAMADAS = 30, RAMO = 29, UV = 16, BRILHO = 8;
/** Versão (crc32) de cada folha de texturas: muda com o arquivo, para o navegador não ficar com a antiga. */
export const FOLHAS = { "texturas-cor.webp": "d969cb82", "texturas-cor-p.webp": "84e86384", "texturas-relevo.webp": "db4f2d85" };
/** Paredes que somem do lado da câmera: não fazem sombra (a luz calculada também não conta com elas). */
const SEM_SOMBRA = new Set(["S", "E"]);
/** Quanto a parede desce para liberar a vista: sobra um rodapé de 38 cm. */
export const DESCE = 2.9;

const loader = new GLTFLoader().setMeshoptDecoder(MeshoptJS);

// ───────── texturas comuns ─────────
interface Texturas { cor: THREE.DataArrayTexture; relevo: THREE.DataArrayTexture | null }
const texturas = new Map<string, Promise<Texturas>>();

const endFolha = (arquivo: keyof typeof FOLHAS) => `${BASE}${arquivo}?v=${FOLHAS[arquivo]}`, endSala = (id: string) => `${BASE}${id}.glbz?v=${SALAS3D[id]?.v ?? 0}`;
const folhaCor = (q: Quality) => (q === "alta" ? "texturas-cor.webp" : "texturas-cor-p.webp");
/** Quanto da sala já foi baixado, de 0 a 1, com as texturas que ela divide com as outras. */
export const progressoDaSala = (id: string, q: Quality) => quantoChegou([endSala(id), endFolha(folhaCor(q)), ...(q === "baixa" ? [] : [endFolha("texturas-relevo.webp")])]);

/** Lê uma folha de ladrilhos e entrega os pontos de cada um. */
async function ladrilhos(arquivo: keyof typeof FOLHAS, colunas: number, total: number, usar: (px: Uint8ClampedArray, largura: number, x0: number, lado: number, i: number) => void) {
  const im = await createImageBitmap(new Blob([await baixar(endFolha(arquivo))], { type: "image/webp" }), { premultiplyAlpha: "none", colorSpaceConversion: "none" });
  const lado = im.width / colunas, c = document.createElement("canvas"); c.width = im.width; c.height = lado; const g = c.getContext("2d", { willReadFrequently: true })!;
  for (let l = 0; l * colunas < total; l++) {
    g.drawImage(im, 0, -l * lado); const px = g.getImageData(0, 0, c.width, lado).data;
    for (let k = 0; k < colunas && l * colunas + k < total; k++) usar(px, c.width, k * lado, lado, l * colunas + k);
  }
  im.close();
}

function pilha(dados: Uint8Array, lado: number, srgb: boolean, aniso: number) {
  const t = new THREE.DataArrayTexture(dados, lado, lado, CAMADAS); t.format = THREE.RGBAFormat; t.type = THREE.UnsignedByteType; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = aniso; t.needsUpdate = true; return t;
}

/** Pilha de texturas da qualidade pedida: 512 no computador, 256 no celular; o relevo não entra na qualidade baixa. */
function carregarTexturas(q: Quality): Promise<Texturas> {
  const grande = q === "alta", chave = q === "baixa" ? "p" : grande ? "g" : "m"; let p = texturas.get(chave);
  if (!p) {
    p = (async () => {
      const aniso = grande ? 8 : q === "media" ? 4 : 1; let cor: Uint8Array | null = null, rel: Uint8Array | null = null, lc = 0, lr = 0;
      await Promise.all([
        ladrilhos(folhaCor(q), 6, CAMADAS, (px, w, x0, n, i) => {
          cor ??= new Uint8Array(n * n * 4 * CAMADAS); lc = n;
          for (let y = 0; y < n; y++) cor.set(px.subarray((y * w + x0) * 4, (y * w + x0 + n) * 4), (i * n + y) * n * 4);
          if (i === RAMO) for (let a = i * n * n * 4, fim = a + n * n * 4; a < fim; a += 4) { const l = cor[a]!; cor[a] = cor[a + 1] = cor[a + 2] = Math.max(l, 150); cor[a + 3] = Math.max(0, Math.min(255, (l - 40) * 3)); }   // cacho de folhas: o preto em volta é vazio
        }),
        q === "baixa" ? null : ladrilhos("texturas-relevo.webp", 9, CAMADAS * 3, (px, w, x0, n, i) => {
          rel ??= new Uint8Array(n * n * 4 * CAMADAS).fill(255); lr = n; const canal = i % 3, base = Math.floor(i / 3) * n * n * 4;
          for (let y = 0; y < n; y++) for (let x = 0, a = (y * w + x0) * 4, b = base + y * n * 4 + canal; x < n; x++, a += 4, b += 4) rel[b] = px[a]!;
        }),
      ]);
      return { cor: pilha(cor!, lc, true, aniso), relevo: rel ? pilha(rel, lr, false, aniso) : null };
    })();
    p.catch(() => texturas.delete(chave)); texturas.set(chave, p);
  }
  return p;
}

// ───────── material ─────────
const VERTICE = /* glsl */ `
#include <common>
#include <fog_pars_vertex>
#include <shadowmap_pars_vertex>
attribute vec2 uv1; attribute vec4 color; attribute vec4 _mat; attribute vec4 _luz;
varying vec2 vUv; centroid varying vec2 vMapa; varying vec3 vPos; varying vec3 vNor; centroid varying vec4 vCor; centroid varying vec4 vLuz; flat varying vec4 vMat;
void main() {
  vMat = _mat; vMapa = uv1; vUv = uv * ( _mat.x > 254.5 ? 1.0 : ${UV.toFixed(1)} ); vLuz = _luz;
  vCor = vec4( mix( pow( ( color.rgb + 0.055 ) / 1.055, vec3( 2.4 ) ), color.rgb / 12.92, vec3( lessThanEqual( color.rgb, vec3( 0.04045 ) ) ) ), color.a );
  vec4 p = modelMatrix * vec4( position, 1.0 ); vPos = p.xyz; vNor = normalize( mat3( modelMatrix ) * normal );
  vec4 mvPosition = viewMatrix * p; gl_Position = projectionMatrix * mvPosition;
  #if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
    vDirectionalShadowCoord[ 0 ] = directionalShadowMatrix[ 0 ] * vec4( p.xyz + vNor * directionalLightShadows[ 0 ].shadowNormalBias, 1.0 );
  #endif
  #include <fog_vertex>
}`;

const FRAGMENTO = /* glsl */ `
#include <common>
#include <fog_pars_fragment>
#include <lights_pars_begin>
#include <shadowmap_pars_fragment>
uniform sampler2DArray uCores; uniform sampler2DArray uRelevo; uniform sampler2D uArte; uniform sampler2D uMapa; uniform sampler2D uChave; uniform sampler2D uReflexo;
uniform vec3 uAmbiente; uniform vec3 uCentro; uniform vec3 uCaixa; uniform vec3 uSonda;
#if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
  uniform sampler2DShadow uSombraFixa;
#endif
varying vec2 vUv; centroid varying vec2 vMapa; varying vec3 vPos; varying vec3 vNor; centroid varying vec4 vCor; centroid varying vec4 vLuz; flat varying vec4 vMat;

/** o que o lugar reflete, visto do ponto (foto de 360° tirada em uSonda, corrigida pela caixa das paredes) */
vec3 reflexo( vec3 p, vec3 r, float asp ) {
  vec3 q = p - uCentro, t = ( mix( vec3( - uCaixa.x, 0.0, - uCaixa.z ), uCaixa, step( 0.0, r ) ) - q ) / ( abs( r ) + 1e-4 ) * sign( r + 1e-9 );
  float d = max( min( t.x, min( t.y, t.z ) ), 0.0 ); vec3 v = normalize( q + r * d - uSonda );
  vec3 c = textureLod( uReflexo, vec2( 0.5 + atan( v.x, - v.z ) * RECIPROCAL_PI2, acos( clamp( v.y, -1.0, 1.0 ) ) * RECIPROCAL_PI ), max( 0.0, 7.35 + 2.0 * log2( asp ) ) ).rgb; return 6.0 * c * c;
}

#if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
  /** sombra só do que se mexe: a diferença entre o mapa com todos e o mapa só da sala */
  float sombraViva() {
    vec3 c = vDirectionalShadowCoord[ 0 ].xyz / vDirectionalShadowCoord[ 0 ].w; c.z += directionalLightShadows[ 0 ].shadowBias;
    if ( c.x < 0.0 || c.x > 1.0 || c.y < 0.0 || c.y > 1.0 || c.z > 1.0 ) return 0.0;
    float raio = directionalLightShadows[ 0 ].shadowRadius / directionalLightShadows[ 0 ].shadowMapSize.x, fi = interleavedGradientNoise( gl_FragCoord.xy ) * PI2, s = 0.0;
    for ( int i = 0; i < AMOSTRAS; i ++ ) { vec3 k = vec3( c.xy + vogelDiskSample( i, AMOSTRAS, fi ) * raio, c.z ); s += max( texture( uSombraFixa, k ) - texture( directionalShadowMap[ 0 ], k ), 0.0 ); }
    return s / float( AMOSTRAS );
  }
#endif

void main() {
  vec3 N = normalize( vNor ), V = normalize( cameraPosition - vPos ), n = N; vec2 dx = dFdx( vUv ), dy = dFdy( vUv );
  vec3 alb; float asp = vCor.a, metal = vMat.y / 255.0, cobre = 1.0;
  if ( vMat.x > 254.5 ) alb = textureGrad( uArte, vUv, dx, dy ).rgb;
  else {
    vec3 k = vec3( vUv, vMat.x ); vec4 tx = textureGrad( uCores, k, dx, dy ); alb = tx.rgb; cobre = tx.a;
    #ifdef RELEVO
      vec3 r = textureGrad( uRelevo, k, dx, dy ).rgb; asp *= r.b * 2.0; r.xy = r.xy * 2.0 - 1.0;
      vec3 a = dFdx( vPos ), b = dFdy( vPos ), pa = cross( N, a ), pb = cross( b, N ), T = pb * dx.x + pa * dy.x, B = pb * dx.y + pa * dy.y; float e = inversesqrt( max( max( dot( T, T ), dot( B, B ) ), 1e-20 ) );
      n = normalize( ( T * r.x - B * r.y ) * e + N * sqrt( max( 1.0 - dot( r.xy, r.xy ), 0.05 ) ) );
    #endif
  }
  #ifdef FOLHAGEM
    cobre = clamp( ( cobre - 0.4 ) / max( fwidth( cobre ), 0.04 ) + 0.5, 0.0, 1.0 ); if ( cobre < 0.25 ) discard;   // borda da folha: quem suaviza é o MSAA
  #else
    cobre = 1.0;
  #endif
  alb *= vCor.rgb; vec3 g = max( abs( dFdx( N ) ), abs( dFdy( N ) ) ); asp = clamp( asp + max( g.x, max( g.y, g.z ) ), 0.05, 1.0 );   // quina mais fina que um ponto: brilho espalhado, sem pontilhado
  float usa = mod( vMat.w, 2.0 ); vec3 l = usa > 0.5 ? textureLod( uMapa, vMapa, 0.0 ).rgb : vLuz.rgb; float vis = usa > 0.5 ? textureLod( uChave, vMapa, 0.0 ).r : vLuz.a; l = 3.0 * l * l; l /= 1.0 + 0.4 * max( l - vec3( 0.85 ), vec3( 0.0 ) );   // perto das janelas a luz passa do que a tela mostra: comprimida, a parede não vira uma mancha branca
  float nv = clamp( dot( n, V ), 0.001, 1.0 ); vec3 dif = alb * ( 1.0 - 0.7 * metal ), f0 = mix( vec3( 0.04 ), alb, metal );
  vec3 cor = dif * l * uAmbiente * ( 1.0 + 0.7 * ( n.y - N.y ) );
  // reflexo da sala
  vec4 k = asp * vec4( -1.0, -0.0275, -0.572, 0.022 ) + vec4( 1.0, 0.0425, 1.04, -0.04 ); float a4 = min( k.x * k.x, exp2( -9.28 * nv ) ) * k.x + k.y; vec2 ab = vec2( -1.04, 1.04 ) * a4 + k.zw;
  cor += reflexo( vPos, reflect( - V, n ), asp ) * uAmbiente * ( f0 * ab.x + ab.y ) * clamp( dot( l, vec3( 1.3 ) ) + 0.12, 0.0, 1.0 );
  #if NUM_DIR_LIGHTS > 0
    vec3 L = inverseTransformDirection( directionalLights[ 0 ].direction, viewMatrix ), K = directionalLights[ 0 ].color * RECIPROCAL_PI; float nl = dot( n, L );
    if ( nl > 0.0 && vis > 0.004 ) {
      #if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
        vis = max( vis - sombraViva(), 0.0 );
      #endif
      vec3 H = normalize( L + V ); float nh = clamp( dot( n, H ), 0.0, 1.0 ), lh = clamp( dot( L, H ), 0.0, 1.0 ), a2 = asp * asp * asp * asp + 1e-4, d = nh * nh * ( a2 - 1.0 ) + 1.0;
      cor += K * nl * vis * ( dif + f0 * min( a2 / ( d * d * max( 0.1, lh * lh ) * ( asp * 4.0 + 2.0 ) ), 12.0 ) );
    }
  #endif
  #if NUM_POINT_LIGHTS > 0
    vec3 pv = ( viewMatrix * vec4( vPos, 1.0 ) ).xyz, nn = normalize( mat3( viewMatrix ) * n );
    for ( int i = 0; i < NUM_POINT_LIGHTS; i ++ ) { vec3 r = pointLights[ i ].position - pv; float d = length( r ); cor += dif * RECIPROCAL_PI * pointLights[ i ].color * max( dot( nn, r / d ), 0.0 ) * getDistanceAttenuation( d, pointLights[ i ].distance, pointLights[ i ].decay ); }
  #endif
  vec3 aceso = alb * vMat.z * ${(BRILHO / 255).toFixed(6)}; cor += vMat.w > 1.5 ? aceso * 0.5 / ( 1.0 + 0.4 * aceso ) : aceso;   // vista da janela: ilumina a sala por inteiro no cálculo, mas aqui não pode estourar
  gl_FragColor = vec4( min( cor, vec3( 20.0 ) ), cobre );
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  #include <fog_fragment>
}`;

/** Valores comuns a todas as salas em cena; mudar aqui muda em todas. */
export interface Comum { uAmbiente: { value: THREE.Color }; uSombraFixa: { value: THREE.Texture | null }; uCores: { value: THREE.Texture | null }; uRelevo: { value: THREE.Texture | null } }
const vazia = () => { const t = new THREE.DataTexture(new Uint8Array([128, 128, 128, 255]), 1, 1); t.needsUpdate = true; return t; };

function material(q: Quality, comum: Comum, folhas: boolean, x: { arte: THREE.Texture; mapa: THREE.Texture; chave: THREE.Texture; reflexo: THREE.Texture; centro: THREE.Vector3; caixa: THREE.Vector3; sonda: THREE.Vector3 }) {
  const m = new THREE.ShaderMaterial({
    name: folhas ? "folhagem" : "sala", vertexShader: VERTICE, fragmentShader: FRAGMENTO, lights: true, fog: true, alphaToCoverage: folhas, defines: { AMOSTRAS: q === "alta" ? 6 : 3, ...(q === "baixa" ? {} : { RELEVO: "" }), ...(folhas ? { FOLHAGEM: "" } : {}) },
    uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.lights), ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), uArte: { value: x.arte }, uMapa: { value: x.mapa }, uChave: { value: x.chave }, uReflexo: { value: x.reflexo }, uCentro: { value: x.centro }, uCaixa: { value: x.caixa }, uSonda: { value: x.sonda } },
    ...(folhas ? { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.ZeroFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneFactor } : {}),   // a cobertura vai no canal alfa: a imagem continua opaca
  });
  Object.assign(m.uniforms, comum); return m;
}

/** Profundidade para a sombra: a vista das janelas deixa o sol passar. */
const fundo = new THREE.MeshDepthMaterial();
fundo.onBeforeCompile = (s) => { s.vertexShader = `attribute vec4 _mat;\n${s.vertexShader.replace("#include <project_vertex>", "#include <project_vertex>\n if ( _mat.w > 1.5 ) gl_Position = vec4( 2.0, 2.0, 2.0, 1.0 );")}`; };

// ───────── salas ─────────
interface Pronta { nos: Map<string, THREE.BufferGeometry>; escala: number; arte: THREE.Texture; mapa: THREE.Texture; chave: THREE.Texture; reflexo: THREE.Texture; caixa: THREE.Vector3; sonda: THREE.Vector3 }
const prontas = new Map<string, Promise<Pronta>>();

function abrir(id: string, q: Quality): Promise<Pronta> {
  const ficha = SALAS3D[id]; if (!ficha) return Promise.reject(new Error(`sem sala 3D: ${id}`));
  let p = prontas.get(id);
  if (!p) {
    p = abrirGlbz(loader, endSala(id)).then(async (g) => {
      await lerLeves(g);
      const nos = new Map<string, THREE.BufferGeometry>(); let escala = 1, mat: THREE.MeshStandardMaterial | null = null;
      g.scene.traverse((o) => { const m = o as THREE.Mesh; if (!m.isMesh) return; nos.set(m.name, m.geometry); escala = m.scale.x; mat = m.material as THREE.MeshStandardMaterial; });
      const { map, normalMap, aoMap, emissiveMap } = mat!, ex = g.scene.userData as { caixa?: [number, number, number]; sonda?: [number, number, number] };
      const cru = (t: THREE.Texture, mips: boolean) => { t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = mips; t.minFilter = mips ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter; t.magFilter = THREE.LinearFilter; t.wrapS = mips ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping; t.wrapT = THREE.ClampToEdgeWrapping; t.needsUpdate = true; return t; };
      const arte = map ?? vazia(); if (map) { map.colorSpace = THREE.SRGBColorSpace; map.generateMipmaps = true; map.minFilter = THREE.LinearMipmapLinearFilter; map.anisotropy = q === "alta" ? 8 : 4; map.needsUpdate = true; }
      return { nos, escala, arte, mapa: cru(emissiveMap!, false), chave: cru(aoMap!, false), reflexo: cru(normalMap!, true), caixa: new THREE.Vector3(...(ex.caixa ?? [4.66, 2.9, 3.36])), sonda: new THREE.Vector3(...(ex.sonda ?? [0, 1.45, 0])) };
    });
    p.catch(() => prontas.delete(id)); prontas.set(id, p);
  }
  return p;
}

const soltar = (p: Pronta) => { for (const g of p.nos.values()) g.dispose(); for (const t of [p.arte, p.mapa, p.chave, p.reflexo]) { t.dispose(); (t.image as Partial<ImageBitmap> | null)?.close?.(); } };
/** Fica só com as salas do nível em uso; o resto sai da memória. */
export function guardarSo(ids: readonly string[]) { for (const [id, p] of prontas) if (!ids.includes(id)) { prontas.delete(id); p.then(soltar, () => undefined); } }

export interface SalaPronta {
  grupo: THREE.Group;
  /** partes que descem quando ficam na frente da câmera */ partes: Partial<Record<"N" | "S" | "W" | "E" | "porta", THREE.Mesh>>;
  /** peças que aparecem conforme o estado do jogo (melhoria, falta de remédio, lixo…) */ extras: Map<string, THREE.Mesh>;
  /** feixes de sol das janelas (somem com a parede oeste) */ feixes: THREE.Object3D | null;
  /** troca entre a malha inteira e a leve */ leve: (sim: boolean) => void;
  soltar: () => void;
}

/** Só a malha com cachos de folhas recorta o desenho: recortar custa caro no celular. */
const temFolha = (g: THREE.BufferGeometry) => { const a = g.getAttribute("_mat"); for (let i = 0; i < a.count; i++) if (a.getX(i) === RAMO) return true; return false; };

/** O lado de fora do prédio: no nível 1 são seis salas; nos outros, cinco e a praça no lugar vago. */
export const externo = (salas: number) => (salas > 5 ? "externo-6" : "externo-5");

/** Monta a sala (ou o lado de fora): uma malha por parte móvel ou setor do terreno, todas com o mesmo material. */
export async function montarSala(id: string, q: Quality, comum: Comum, centro: THREE.Vector3): Promise<SalaPronta> {
  const [tx, s] = await Promise.all([carregarTexturas(q), abrir(id, q)]); comum.uCores.value = tx.cor; comum.uRelevo.value = tx.relevo;
  const ficha = SALAS3D[id]!, grupo = new THREE.Group(); grupo.name = `sala-${id}`; const mats = new Map<boolean, THREE.ShaderMaterial>(), daParte = (g: THREE.BufferGeometry) => { const f = temFolha(g); return mats.get(f) ?? mats.set(f, material(q, comum, f, { ...s, centro })).get(f)!; }, partes: SalaPronta["partes"] = {}, extras: SalaPronta["extras"] = new Map(), porta = ficha.porta ?? "S", fora = id.startsWith("externo");
  for (const [nome, g] of s.nos) {
    const m = new THREE.Mesh(g, daParte(g)); m.name = nome; m.scale.setScalar(s.escala); m.receiveShadow = true; m.customDepthMaterial = fundo; m.castShadow = !fora && !SEM_SOMBRA.has(nome === "porta" ? porta : nome); grupo.add(m); sombraLeve(m); if (fora || nome === "fixo") continue;   // árvore e poste não fazem sombra em ninguém: a deles no chão já vem calculada
    if (nome.startsWith("x_")) { extras.set(nome.slice(2), m); m.visible = false; continue; }
    partes[nome as "N"] = m; const em = new THREE.Matrix4();   // a sombra é a da parede no lugar, mesmo quando ela desceu
    sombraLeve(m, (_r, o, _c, sc) => { em.copy(o.matrixWorld); em.elements[13]! -= o.position.y; o.modelViewMatrix.multiplyMatrices(sc.matrixWorldInverse, em); });
  }
  const f = q === "baixa" || !ficha.sol?.length ? null : feixesDeSol(ficha.sol, ficha.feixe ?? 1); if (f) grupo.add(f);
  return { grupo, partes, extras, feixes: f, leve: (sim) => { for (const g of s.nos.values()) usarLeve(g, sim); }, soltar: () => { for (const m of mats.values()) m.dispose(); f?.geometry.dispose(); grupo.removeFromParent(); grupo.clear(); } };
}

/** Direção da luz principal (World3D) dentro da sala: entra pelas janelas da parede oeste. */
export const DIRECAO_SOL = new THREE.Vector3(14, -15, -10).normalize();
const luzNoAr = new THREE.ShaderMaterial({
  name: "feixe", transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { cor: { value: new THREE.Color("#ffcf96") } },
  vertexShader: "attribute float forca; varying vec3 k; void main() { k = vec3( uv, forca ); gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 ); }",
  fragmentShader: "uniform vec3 cor; varying vec3 k; void main() { float b = smoothstep( 0.0, 0.16, k.y ) * ( 1.0 - smoothstep( 0.84, 1.0, k.y ) ); gl_FragColor = vec4( cor * b * k.z * mix( 0.019, 0.006, sqrt( clamp( k.x, 0.0, 1.0 ) ) ), 1.0 ); }",
});
/** Luz visível no ar: fatias paralelas ao sol, da janela até o chão. */
function feixesDeSol(sol: number[][], forca: number): THREE.Mesh {
  const pos: number[] = [], uv: number[] = [], i: number[] = [], d = DIRECAO_SOL, N = 5;
  for (const [z = 0, w = 1, h = 1, y = 1] of sol) for (let n = 0; n < N; n++) {
    const zi = z + w * ((n + 0.5) / N - 0.5), a = pos.length / 3;
    for (const [py, v] of [[y, 0], [y + h, 1]] as const) for (const u of [0, 1]) { const t = (u * py) / -d.y; pos.push(-4.6 + d.x * t, py + d.y * t + 0.01, zi + d.z * t); uv.push(u, v); }
    i.push(a, a + 1, a + 3, a, a + 3, a + 2);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute("forca", new THREE.BufferAttribute(new Float32Array(pos.length / 3).fill(forca), 1)); g.setIndex(i);
  const m = new THREE.Mesh(g, luzNoAr); m.renderOrder = 3; m.name = "feixes"; return m;
}

export const comumNovo = (): Comum => ({ uAmbiente: { value: new THREE.Color(1, 1, 1) }, uSombraFixa: { value: null }, uCores: { value: null }, uRelevo: { value: null } });
