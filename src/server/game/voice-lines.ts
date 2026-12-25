import { CHARACTERS } from "@/game/content/characters";
import { falasDoJogo } from "@/game/audio/falas";
import { speechText } from "@/game/audio/speech";

export interface VoiceLine { id: string; personagem: string; nome: string; texto: string }

/** Falas dos personagens, com o texto já normalizado para a fala. */
export const staticVoiceLines = (): VoiceLine[] => falasDoJogo().map((f) => ({ id: f.id, personagem: f.quem, nome: CHARACTERS[f.quem].nome, texto: speechText(f.texto) }));
