"""Paisagens das janelas: recortes de panoramas CC0 do Poly Haven, levemente desfocados (como fundo fora de foco).

    python -I tools/blender/salas/vistas.py <pasta com os panoramas .jpg>
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

Image.MAX_IMAGE_PIXELS = None
VISTAS = {  # nome: (panorama, rumo, inclinação, abertura, clareza)
    "jardim": ("suburban_garden", 118, 2, 58, 1.12), "bairro": ("suburban_garden", 172, 4, 62, 1.12), "cidade": ("green_point_park", 172, 5, 44, 1.30), "avenida": ("wide_street_01", 58, 7, 58, 1.16),
    "lago": ("docklands_02", 52, 5, 50, 1.18), "federal": ("modern_buildings_2", 196, 5, 66, 1.22), "serra": ("golden_gate_hills", 196, 4, 60, 1.16), "palacio": ("symmetrical_garden_02", 22, 3, 62, 1.12), "obra": ("construction_yard", 196, 6, 60, 1.18), "parque": ("pretoria_gardens", 62, 5, 60, 1.25),
}


def recorte(p, rumo, incl, fov, w, h):
    H, W = p.shape[:2]; f = w / 2 / np.tan(np.radians(fov) / 2); x, y = np.meshgrid(np.arange(w) - w / 2 + .5, np.arange(h) - h / 2 + .5); d = np.stack([x, -y, np.full_like(x, f)], -1); d /= np.linalg.norm(d, axis=-1, keepdims=True); a = np.radians(incl); c, s = np.cos(a), np.sin(a); d = np.stack([d[..., 0], d[..., 1] * c + d[..., 2] * s, -d[..., 1] * s + d[..., 2] * c], -1)
    u = ((np.arctan2(d[..., 0], d[..., 2]) + np.radians(rumo)) / (2 * np.pi) % 1) * W; v = (0.5 - np.arcsin(np.clip(d[..., 1], -1, 1)) / np.pi) * H; return p[np.clip(v.astype(int), 0, H - 1), u.astype(int) % W]


if __name__ == "__main__":
    ent, sai = Path(sys.argv[1]), Path(__file__).resolve().parent / "base" / "vistas"; sai.mkdir(parents=True, exist_ok=True)
    for nome, (pano, rumo, incl, fov, claro) in VISTAS.items():
        im = Image.open(ent / f"{pano}.jpg"); im.draft("RGB", (4096, 2048)); p = np.asarray(im.convert("RGB").resize((4096, 2048), Image.LANCZOS)); a = recorte(p, rumo, incl, fov, 960, 560); r = Image.fromarray(a).filter(ImageFilter.GaussianBlur(4.2)).resize((480, 280), Image.LANCZOS); q = np.asarray(r).astype(float) / 255; q = 1 - (1 - np.clip(q, 0, 1)) ** claro; Image.fromarray((q * 255).astype(np.uint8)).save(sai / f"{nome}.webp", quality=84, method=6); print(nome, (sai / f"{nome}.webp").stat().st_size)
