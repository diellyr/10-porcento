/**
 * Troca as vozes gravadas do jogo por vozes do ElevenLabs (opcional). As gravações que já vêm no projeto são do Chatterbox pt-BR,
 * feitas com tools/vozes/ e sem custo; este script serve para quem quiser outra voz, de um ou de todos os personagens.
 * Grava public/audio/vozes/<conversa>.<fala>.mp3 e atualiza src/game/audio/vozes.json.
 *
 * Uso (no seu computador, na raiz do projeto):
 *   npm run game:voices -- --dry --force                     só lista o que seria gerado (não precisa de chave)
 *   ELEVENLABS_API_KEY=... TTS_VOICE_CELIA=... npm run game:voices -- --who celia --force
 *   npm run game:voices -- --only guardiao-corte,abertura    só estas conversas
 * Sem --force, gera apenas falas sem gravação ou com a legenda alterada.
 */
import { createHash } from "node:crypto";
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { falasDoJogo } from "../src/game/audio/falas";
import { impressao, type Gravadas } from "../src/game/audio/gravadas";
import { speechText } from "../src/game/audio/speech";
import { CHARACTERS } from "../src/game/content/characters";

const args = process.argv.slice(2);
const dry = args.includes("--dry"), force = args.includes("--force");
const lista = (nome: string) => { const v = args.find((_, i) => args[i - 1] === nome); return v ? new Set(v.split(",")) : null; };
const only = lista("--only"), who = lista("--who");
const dir = resolve(import.meta.dirname, "../public/audio/vozes"), indice = resolve(import.meta.dirname, "../src/game/audio/vozes.json");
mkdirSync(dir, { recursive: true });
const gravadas = JSON.parse(readFileSync(indice, "utf8")) as Gravadas;

const falas = falasDoJogo().filter((f) => (!only || only.has(f.id.split(".")[0]!)) && (!who || who.has(f.quem)));
const pendentes = falas.filter((f) => force || gravadas[f.id]?.[0] !== impressao(f.texto) || !existsSync(join(dir, `${f.id}.mp3`))).map((f) => ({ ...f, nome: CHARACTERS[f.quem].nome, envVar: CHARACTERS[f.quem].voz.envVar, lido: speechText(f.texto) }));
const porPersonagem = new Map<string, number>();
for (const f of pendentes) porPersonagem.set(f.nome, (porPersonagem.get(f.nome) ?? 0) + 1);
console.log(`${falas.length} falas; ${pendentes.length} a gerar.`);
for (const [nome, n] of porPersonagem) console.log(`  ${nome}: ${n}`);
console.log(`  ≈ ${pendentes.reduce((s, f) => s + f.lido.length, 0)} caracteres (a maioria dos planos do ElevenLabs conta por caractere).`);
if (dry || !pendentes.length) process.exit(0);

const key = process.env.ELEVENLABS_API_KEY;
if (!key) { console.error("Defina ELEVENLABS_API_KEY."); process.exit(1); }
const faltando = [...new Set(pendentes.filter((f) => !process.env[f.envVar]).map((f) => f.envVar))];
if (faltando.length) { console.error(`Defina o ID da voz de cada personagem: ${faltando.join(", ")}`); process.exit(1); }

let feitos = 0;
for (const f of pendentes) {
  const r = await fetch(`https://api.elevenlabs.io/v1/text-to-speech/${process.env[f.envVar]}?output_format=mp3_44100_64`, {
    method: "POST", headers: { "xi-api-key": key, "Content-Type": "application/json", Accept: "audio/mpeg" },
    body: JSON.stringify({ text: f.lido, model_id: process.env.TTS_MODEL ?? "eleven_multilingual_v2", language_code: "pt", voice_settings: { stability: 0.45, similarity_boost: 0.8, style: 0.35 } }),
  });
  if (!r.ok) { console.error(`✘ ${f.id} (${f.nome}): HTTP ${r.status} ${(await r.text()).slice(0, 160)}`); continue; }
  const mp3 = Buffer.from(await r.arrayBuffer());
  writeFileSync(join(dir, `${f.id}.mp3`), mp3);
  gravadas[f.id] = [impressao(f.texto), createHash("sha256").update(mp3).digest("hex").slice(0, 8)];
  writeFileSync(indice, `{\n${Object.keys(gravadas).sort().map((k) => `  ${JSON.stringify(k)}: ${JSON.stringify(gravadas[k])}`).join(",\n")}\n}\n`);
  feitos++; console.log(`✔ ${f.id} (${f.nome})`);
}
console.log(`Concluído: ${feitos} de ${pendentes.length}. Confira ouvindo, faça commit de public/audio/vozes/ e src/game/audio/vozes.json e publique.`);
process.exit(feitos === pendentes.length ? 0 : 2);
