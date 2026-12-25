"""Carrega o Chatterbox em português do Brasil (pesos .safetensors, sem abrir pickle)."""
import torch, sys, os
from pathlib import Path
from safetensors.torch import load_file
from chatterbox.mtl_tts import ChatterboxMultilingualTTS, T3, T3Config, S3Gen, VoiceEncoder, MTLTokenizer
D=Path(os.environ.get("VOZ_DIR","voz"))/"modelos/chatter-ptbr"
def carregar():
    ve=VoiceEncoder(); ve.load_state_dict(load_file(D/"ve.safetensors")); ve.eval()
    t3=T3(T3Config.multilingual()); s=load_file(D/"t3_pt_br.safetensors"); s=s.get("model",[s])[0] if "model" in s else s; print("t3",t3.load_state_dict(s,strict=False)); t3.eval()
    g=S3Gen(); print("s3gen",str(g.load_state_dict(load_file(D/"s3gen_v3.safetensors"),strict=False))[:300]); g.eval()
    return ChatterboxMultilingualTTS(t3,g,ve,MTLTokenizer(str(D/"grapheme_mtl_merged_expanded_v1.json")),"cpu")
