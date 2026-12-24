"""Baixa e confere a base humana usada por `bonecos.py` (não vai para o repositório: são ~375 MB).

    python tools/blender/baixar_base.py                     # baixa, confere o SHA-256 e extrai só o que os bonecos usam
    python tools/blender/baixar_base.py --zips <pasta>      # usa pacotes já baixados (mesmos nomes de arquivo), sem internet

O destino é tools/blender/base/makehuman (ignorado pelo Git) ou a pasta da variável BASE_HUMANA.
Licenças e origem de cada pacote: tools/blender/base/LICENCA.md.
"""
import argparse
import hashlib
import os
import shutil
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

DESTINO = Path(os.environ.get("BASE_HUMANA", Path(__file__).parent / "base" / "makehuman"))
MH = "https://files.makehumancommunity.org"
# pasta de destino, endereço, SHA-256 e os trechos do pacote que os bonecos usam
PACOTES = [
    ("mpfb", "https://extensions.blender.org/download/sha256:c075b3e9b94b8e5556a5f03f4653602d02ea306de08126e8f55ed6dee28a2dad/add-on-mpfb-v2.0.18.zip",
     "c075b3e9b94b8e5556a5f03f4653602d02ea306de08126e8f55ed6dee28a2dad", ("data/targets/", "data/3dobjs/base.obj", "data/rigs/standard/")),
    ("sys", f"{MH}/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip", "b542127a8e25547c7c29c19f2d1d2adb9a664c80396ecd694095dbc8028a0107",
     ("skins/middleage_caucasian_male/", "skins/old_african_female/", "skins/old_caucasian_male/", "clothes/shoes03/", "clothes/shoes04/", "clothes/female_elegantsuit01/",
      "hair/short04/", "eyebrows/eyebrow003/", "eyebrows/eyebrow009/", "teeth/teeth_base/", "tongue/tongue01/")),
    ("suits01", f"{MH}/asset_packs/suits01/suits01_cc0.zip", "2b1d8676f3863b188e9eea98c1d8f234543d54c440e791d92b819f8ee1861f19", ("clothes/toigo_male_suit_3/",)),
    ("face", f"{MH}/functional/faceunits01.zip", "d113107bd7eb59f3af4df6fc0ec29bfcc593f496d0b336aec14f086a80ce7146", ("targets/",)),
    ("oculos", f"{MH}/asset_packs/glasses01/glasses01_cc0.zip", "f215c58e09e31b7ee568c814067cb47704cee6da1f6fc01cffb8e9fca37bafdd",
     ("clothes/toigo_round_glasses_leopard/", "clothes/spamrakuen_sagerfrogs_glasses_01/")),
]


def sha(arq):
    h = hashlib.sha256()
    with open(arq, "rb") as f:
        while b := f.read(1 << 20):
            h.update(b)
    return h.hexdigest()


def baixar(url, arq):
    with urllib.request.urlopen(url, timeout=60) as r, open(arq, "wb") as f:
        shutil.copyfileobj(r, f, 1 << 20)


def extrair(arq, destino, trechos):
    with zipfile.ZipFile(arq) as z:
        nomes = [n for n in z.namelist() if n.startswith(trechos) and not n.endswith("/")]
        if faltam := [t for t in trechos if not any(n.startswith(t) for n in nomes)]:
            sys.exit(f"pacote sem {', '.join(faltam)}")
        z.extractall(destino, nomes)
    return len(nomes)


def main():
    p = argparse.ArgumentParser(); p.add_argument("--zips", type=Path, help="pasta com os pacotes já baixados"); a = p.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        for pasta, url, esperado, trechos in PACOTES:
            nome = url.rsplit("/", 1)[1]; arq = (a.zips or Path(tmp)) / nome
            if not a.zips:
                print("baixando", nome, flush=True); baixar(url, arq)
            if (obtido := sha(arq)) != esperado:
                sys.exit(f"{nome}: SHA-256 diferente do conferido ({obtido}). Nada foi extraído deste pacote.")
            print(f"{nome}: conferido, {extrair(arq, DESTINO / pasta, trechos)} arquivos em {DESTINO / pasta}", flush=True)
            if not a.zips:
                arq.unlink()


if __name__ == "__main__":
    main()
