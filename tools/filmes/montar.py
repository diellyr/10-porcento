"""Monta os filmes: junta os quadros de cada plano, comprime em MP4 (sem som), faz o cartaz e a trilha e atualiza a lista do jogo.

    MEUS10_FILMES=<pasta> python tools/filmes/montar.py [--filme vitoria prisao posse-1] [--avatar av1 av2] [--saida public/jogo/filmes]
    python tools/filmes/montar.py --lista            # só refaz src/game/content/filmes.json com os arquivos que já estão na pasta

O MP4 (H.264) toca em quase todo aparelho. O primeiro avatar também sai em WebM (VP9), para o navegador que não tem H.264: na mesma qualidade os
dois pesam quase o mesmo, então repetir os outros só dobraria o projeto. Narração, trilha e textos entram no jogo (src/game/ui/Filme.tsx).
"""
import argparse
import hashlib
import json
import math
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]; FPS = 24
CARTAZ = {"vitoria": 2.3, "prisao": 3.4, "posse": 2.9, "festa": 1.2}             # instante do filme que vira a imagem de espera
VIAS = {"festa-5": ("#ffe88a", "#ffbfd0")}                                      # na Agência, até a foto sai em três vias
COR = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv"]


def rodar(*c):
    r = subprocess.run([str(x) for x in c], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"{c[0]}: {r.stderr[-900:]}")
    return r.stdout


def retrato(q, n, pasta, vias=()):
    """A foto que fecha a festa: um clarão curto e o último quadro vira fotografia, com margem branca, que assenta de leve sobre o fundo desfocado e
    continua chegando perto, bem devagar, enquanto alguém comenta. O encaixe é em fração de ponto, para o movimento lento não tremer.
    `vias`: cor do papel das outras cópias, que escorregam para fora por baixo da primeira."""
    from PIL import Image, ImageChops, ImageEnhance, ImageFilter
    pasta.mkdir(parents=True, exist_ok=True); im = Image.open(q).convert("RGB"); W, H = im.size; m = round(H * 0.030); fundo = ImageEnhance.Brightness(im.filter(ImageFilter.GaussianBlur(H / 26))).enhance(0.42).convert("RGBA"); e = 0.715 if vias else 0.80; L = []
    foto = Image.new("RGBA", (W + 2 * m, H + 2 * m), "#fdfcf7"); foto.paste(im, (m, m)); b = round(H * 0.07); sombra = Image.new("RGBA", (foto.width + 2 * b, foto.height + 2 * b)); sombra.paste((0, 0, 0, 150), (b, b, b + foto.width, b + foto.height)); sombra = sombra.filter(ImageFilter.GaussianBlur(H / 60))
    menor = foto.resize((round(foto.width * e * 1.03), round(foto.height * e * 1.03)), Image.LANCZOS); copias = []
    for c in vias:                                                              # a cópia carbono: quase sem cor, no papel da via
        x = Image.new("RGB", foto.size, c); x.paste(ImageChops.multiply(ImageEnhance.Brightness(ImageEnhance.Color(im).enhance(0.25)).enhance(1.12), Image.new("RGB", im.size, c)), (m, m)); copias.append(x.convert("RGBA").resize(menor.size, Image.LANCZOS))

    def posta(x, k, a, cx, cy):
        """`x` com tamanho `k` e giro `a` (graus), centrado em (cx, cy)."""
        c, s = math.cos(math.radians(a)) / k, math.sin(math.radians(a)) / k; return x.transform((W, H), Image.AFFINE, (c, -s, x.width / 2 - c * cx + s * cy, s, c, x.height / 2 - s * cx - c * cy), Image.BICUBIC)
    for i in range(n):
        u = 1 - (1 - min(1, i / 12)) ** 3; v = i / max(1, n - 1); k = (1.0 + (e - 1.0) * u) * (1 + 0.03 * v); a = 2.2 * u - 0.7 * v; cx, cy = W / 2, H / 2 - H * 0.035 * u; x, r = (foto, k) if k > e * 1.06 else (menor, k * foto.width / menor.width)
        o = fundo
        for j in reversed(range(len(copias))):
            s = 1 - (1 - min(1, max(0, (i - 9 - 5 * j) / 11))) ** 3; q_ = (1, -1)[j % 2]; ax, X, Y = a + q_ * 7.0 * s, cx + q_ * W * 0.052 * s, cy + H * 0.012 * s
            if s > 0:
                o = Image.alpha_composite(Image.alpha_composite(o, posta(sombra, k, ax, X + H * .006, Y + H * .010)), posta(copias[j], k * foto.width / menor.width, ax, X, Y))
        o = Image.alpha_composite(Image.alpha_composite(o, posta(sombra, k, a, cx + H * .008, cy + H * .014)), posta(x, r, a, cx, cy)).convert("RGB")
        claro = 0.92 * max(0.0, 1 - i / 7) ** 1.5; o = Image.blend(o, Image.new("RGB", o.size, "white"), claro) if claro > 0 else o; L.append(pasta / f"{i:04d}.png"); o.save(L[-1], compress_level=1)
    return L


def quadros(planos, pasta, filme, avatar, tmp=None):
    """Os quadros do filme inteiro, na ordem; para se faltar algum."""
    L = []
    for nome, p in planos.PLANOS.items():
        if p["filme"] == filme:
            onde = pasta / (nome + (f"-{avatar}" if p["avatar"] else "")); de, ate = round(p["de"] * FPS), round(p["ate"] * FPS); fim = round(p["foto"] * FPS) if p["foto"] else ate; L += [onde / f"{k:04d}.png" for k in range(de, fim)]
            if fim < ate and L[-1].exists():
                L += retrato(L[-1], ate - fim, Path(tmp) / f"{nome}-{avatar}", VIAS.get(filme, ()))
    falta = [q for q in L if not q.exists()]
    if falta:
        sys.exit(f"{filme} {avatar}: faltam {len(falta)} quadros, o primeiro é {falta[0]}")
    return L


def comprimir(L, dura, sai, threads):
    """Um arquivo. Começa e termina no preto; os cortes entre os planos são secos. Os vídeos das fases são muitos e curtos: um degrau a mais de compressão."""
    fase = "-" in sai.parent.name
    with tempfile.TemporaryDirectory() as d:
        for i, q in enumerate(L):
            os.symlink(q.resolve(), Path(d) / f"{i:04d}.png")
        cod = ["libx264", "-preset", "slow", "-crf", 30 if fase else 28, "-profile:v", "high", "-level", "3.1", "-g", 96, "-movflags", "+faststart"] if sai.suffix == ".mp4" else ["libvpx-vp9", "-crf", 44 if fase else 41, "-b:v", 0, "-g", 192, "-row-mt", 1, "-deadline", "good", "-cpu-used", 2]
        rodar("ffmpeg", "-v", "error", "-y", "-threads", threads, "-framerate", FPS, "-i", Path(d) / "%04d.png", "-an", "-map_metadata", "-1",
              "-vf", f"fade=t=in:d=0.35,fade=t=out:st={dura - 0.5:.2f}:d=0.5,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", *COR, "-c:v", *cod, "-threads", threads, sai)
    t = float(rodar("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", sai)); assert abs(t - dura) < 0.06, f"{sai.name}: {t} s em vez de {dura}"
    print(f"{sai.parent.name}/{sai.name}: {t:.2f} s, {sai.stat().st_size / 1e6:.2f} MB", flush=True)


def lista(saida):
    """Versão (impressão do conteúdo) e tamanho de cada arquivo: vão no endereço e na barra de carregamento."""
    r = {f.name: {a.name: [hashlib.sha256(a.read_bytes()).hexdigest()[:8], a.stat().st_size] for a in sorted(f.iterdir()) if a.suffix in (".webm", ".mp4", ".mp3", ".webp")} for f in sorted(saida.iterdir(), reverse=True) if f.is_dir()}
    linhas = [f'  "{f}": {{\n' + ",\n".join(f'    "{n}": {json.dumps(v)}' for n, v in a.items()) + "\n  }" for f, a in r.items()]; (RAIZ / "src/game/content/filmes.json").write_text("{\n" + ",\n".join(linhas) + "\n}\n"); print("lista:", {f: len(a) for f, a in r.items()}, f"{sum(v[1] for a in r.values() for v in a.values()) / 1e6:.1f} MB")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--filme", nargs="*", default=["vitoria", "prisao"]); ap.add_argument("--avatar", nargs="*", default=[f"av{i}" for i in range(1, 7)]); ap.add_argument("--saida", default=str(RAIZ / "public/jogo/filmes")); ap.add_argument("--juntos", type=int, default=2); ap.add_argument("--threads", type=int, default=2); ap.add_argument("--lista", action="store_true"); a = ap.parse_args(); saida = Path(a.saida)
    if not a.lista:
        sys.path.insert(0, str(Path(__file__).resolve().parent)); import palco, planos, planos_fases, planos_fases2  # noqa: E401, E402, F401
        with tempfile.TemporaryDirectory() as tmp:
            T = []
            for f in a.filme:
                (saida / f).mkdir(parents=True, exist_ok=True)
                for i, av in enumerate(a.avatar):
                    L = quadros(planos, palco.PASTA / "quadros", f, av, tmp); T += [(L, planos.TOTAL[f], saida / f / f"{av}.{x}", a.threads) for x in ("mp4", "webm")[:2 if av == "av1" else 1]]
                    if i == 0:
                        rodar("ffmpeg", "-v", "error", "-y", "-i", L[round(CARTAZ[f.split("-")[0]] * FPS)], "-c:v", "libwebp", "-quality", 80, saida / f / "cartaz.webp")
            with ThreadPoolExecutor(a.juntos) as ex:
                list(ex.map(lambda x: comprimir(*x), T))
        for prog, fs in (("trilha.py", [f for f in a.filme if "-" not in f]), ("trilha_fases.py", [f for f in a.filme if "-" in f])):
            if fs:
                subprocess.run([sys.executable, str(Path(__file__).with_name(prog)), "--saida", str(saida), "--filme", *fs], check=True)
    if saida.resolve() == RAIZ / "public/jogo/filmes":                            # um ensaio em outra pasta não mexe na lista do jogo
        lista(saida)
