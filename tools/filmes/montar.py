"""Monta os filmes: junta os quadros de cada plano, comprime (sem som) em WebM/VP9 e MP4/H.264, faz o cartaz e atualiza a lista do jogo.

    MEUS10_FILMES=<pasta> python tools/filmes/montar.py [--filme vitoria prisao] [--avatar av1 av2] [--saida public/jogo/filmes]
    python tools/filmes/montar.py --lista            # só refaz src/game/content/filmes.json com os arquivos que já estão na pasta

O WebM é o que quase todo navegador toca; o MP4 é o do iPhone e do Safari. A narração, a trilha e os textos são do jogo (src/game/ui/Filme.tsx).
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]; FPS = 24
CARTAZ = {"vitoria": 2.3, "prisao": 3.4}                                         # instante do filme que vira a imagem de espera
COR = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv"]


def rodar(*c):
    r = subprocess.run([str(x) for x in c], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"{c[0]}: {r.stderr[-900:]}")
    return r.stdout


def quadros(planos, pasta, filme, avatar):
    """Os quadros do filme inteiro, na ordem; para se faltar algum."""
    L = []
    for nome, p in planos.PLANOS.items():
        if p["filme"] == filme:
            L += [pasta / (nome + (f"-{avatar}" if p["avatar"] else "")) / f"{k:04d}.png" for k in range(round(p["de"] * FPS), round(p["ate"] * FPS))]
    falta = [q for q in L if not q.exists()]
    if falta:
        sys.exit(f"{filme} {avatar}: faltam {len(falta)} quadros, o primeiro é {falta[0]}")
    return L


def comprimir(L, dura, sai, threads):
    """Um arquivo por formato. Começa e termina no preto; os cortes entre os planos são secos."""
    with tempfile.TemporaryDirectory() as d:
        for i, q in enumerate(L):
            os.symlink(q.resolve(), Path(d) / f"{i:04d}.png")
        ent = ["ffmpeg", "-v", "error", "-y", "-threads", threads, "-framerate", FPS, "-i", Path(d) / "%04d.png", "-an", "-map_metadata", "-1", "-vf", f"fade=t=in:d=0.35,fade=t=out:st={dura - 0.5:.2f}:d=0.5,scale=1280:720:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p", *COR]
        if sai.suffix == ".mp4":
            rodar(*ent, "-c:v", "libx264", "-preset", "slow", "-crf", 24, "-maxrate", "2200k", "-bufsize", "4400k", "-profile:v", "high", "-level", "3.1", "-g", 96, "-movflags", "+faststart", sai)
        else:
            v = ["-c:v", "libvpx-vp9", "-crf", 35, "-b:v", "1500k", "-g", 192, "-row-mt", 1, "-tile-columns", 1, "-passlogfile", Path(d) / "passo"]; rodar(*ent, *v, "-pass", 1, "-deadline", "good", "-cpu-used", 4, "-f", "null", "/dev/null"); rodar(*ent, *v, "-pass", 2, "-deadline", "good", "-cpu-used", 1, sai)
    t = float(rodar("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", sai)); assert abs(t - dura) < 0.06, f"{sai.name}: {t} s em vez de {dura}"
    print(f"{sai.parent.name}/{sai.name}: {t:.2f} s, {sai.stat().st_size / 1e6:.2f} MB", flush=True)


def lista(saida):
    """Versão (impressão do conteúdo) e tamanho de cada arquivo: vão no endereço e na barra de carregamento."""
    r = {f.name: {a.name: [hashlib.sha256(a.read_bytes()).hexdigest()[:8], a.stat().st_size] for a in sorted(f.iterdir()) if a.suffix in (".webm", ".mp4", ".mp3", ".webp")} for f in sorted(saida.iterdir(), reverse=True) if f.is_dir()}
    linhas = [f'  "{f}": {{\n' + ",\n".join(f'    "{n}": {json.dumps(v)}' for n, v in a.items()) + "\n  }" for f, a in r.items()]; (RAIZ / "src/game/content/filmes.json").write_text("{\n" + ",\n".join(linhas) + "\n}\n"); print("lista:", {f: len(a) for f, a in r.items()}, f"{sum(v[1] for a in r.values() for v in a.values()) / 1e6:.1f} MB")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--filme", nargs="*", default=["vitoria", "prisao"]); ap.add_argument("--avatar", nargs="*", default=[f"av{i}" for i in range(1, 7)]); ap.add_argument("--saida", default=str(RAIZ / "public/jogo/filmes")); ap.add_argument("--juntos", type=int, default=2); ap.add_argument("--threads", type=int, default=2); ap.add_argument("--lista", action="store_true"); a = ap.parse_args(); saida = Path(a.saida)
    if not a.lista:
        sys.path.insert(0, str(Path(__file__).resolve().parent)); import palco, planos  # noqa: E401, E402
        T = []
        for f in a.filme:
            (saida / f).mkdir(parents=True, exist_ok=True)
            for i, av in enumerate(a.avatar):
                L = quadros(planos, palco.PASTA / "quadros", f, av); T += [(L, planos.TOTAL[f], saida / f / f"{av}.{x}", a.threads) for x in ("webm", "mp4")]
                if i == 0:
                    rodar("ffmpeg", "-v", "error", "-y", "-i", L[round(CARTAZ[f] * FPS)], "-c:v", "libwebp", "-quality", 80, saida / f / "cartaz.webp")
        with ThreadPoolExecutor(a.juntos) as ex:
            list(ex.map(lambda x: comprimir(*x), T))
        subprocess.run([sys.executable, str(Path(__file__).with_name("trilha.py")), "--saida", str(saida)], check=True)
    lista(saida)
