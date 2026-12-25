"use client";
import type { GLTF, GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";

/**
 * Modelos guardados com gzip (.glbz). A hospedagem não comprime arquivo 3D ao enviar, e nas salas isso tira um terço do que se baixa.
 * A extensão é própria porque muita rede de empresa e de repartição bloqueia o download de arquivo compactado (.gz, .zip).
 * Navegador que não descomprime sozinho (Safari até 16.3, Firefox até 112) usa o que vem com o three.js, baixado só nesse caso.
 */
export async function descomprimir(b: Uint8Array<ArrayBuffer>): Promise<ArrayBuffer> {
  if (b[0] !== 0x1f || b[1] !== 0x8b) return b.slice().buffer;                    // o servidor já entregou aberto
  if (typeof DecompressionStream === "undefined") return (await import("three/examples/jsm/libs/fflate.module.js")).gunzipSync(b).slice().buffer as ArrayBuffer;
  return new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer();
}

export async function abrirGlbz(loader: GLTFLoader, url: string): Promise<GLTF> {
  const r = await fetch(url); if (!r.ok) throw new Error(`${url}: ${r.status}`);
  return loader.parseAsync(await descomprimir(new Uint8Array(await r.arrayBuffer())), "");
}
