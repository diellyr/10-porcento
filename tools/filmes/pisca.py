"""Mede se um vídeo pisca rápido demais (luz piscando faz mal a quem é sensível). Rode em todo vídeo pronto, antes de publicar.

    python tools/filmes/pisca.py <video ou pasta de quadros>… [--juntos 2]

Divide a tela em 48 x 27 blocos, mede a claridade de cada um e conta idas e voltas de 10% ou mais. Diz duas coisas:
  - tela: piscadas por segundo quando mais de 25% da tela inteira clareia (ou escurece) junto. É o que a TV limita: no máximo 3. Acima disso, o programa termina com erro.
  - campo: o mesmo numa área de um terço por um terço da tela (critério mais rígido, parecido com o da WCAG 2.3.1). Passa de 3 em movimento rápido de câmera:
    por isso ninguém deve prometer que os vídeos cumprem a WCAG.
Não é só lâmpada que conta: faixas claras e escuras passando depressa pela tela também piscam."""
import argparse, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

L, A, BX, BY, FPS = 192, 108, 48, 27, 24


def claridade(p):
    """Claridade (luminância relativa, de 0 a 1) de cada bloco em cada quadro."""
    e = ["-framerate", str(FPS), "-i", f"{p}/%04d.png"] if Path(p).is_dir() else ["-i", str(p)]
    r = subprocess.run(["ffmpeg", "-v", "error", *e, "-vf", f"scale={L}:{A}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    q = np.frombuffer(r, np.uint8).reshape(-1, A, L, 3).astype(np.float32) / 255; Y = np.where(q <= .04045, q / 12.92, ((q + .055) / 1.055) ** 2.4) @ np.array([.2126, .7152, .0722], np.float32)
    return Y.reshape(len(Y), BY, A // BY, BX, L // BX).mean((2, 4))


def viradas(x, corte=.10):
    """Os instantes em que cada bloco mudou de direção (clareou ou escureceu) com amplitude de `corte` ou mais e o lado escuro abaixo de 0,80."""
    n, k = x.shape; mudou = np.zeros((n, k), bool); lo = x[0].copy(); hi = x[0].copy(); d = np.zeros(k, int)
    for t in range(1, n):
        v = x[t]; hi = np.where(d >= 0, np.maximum(hi, v), hi); lo = np.where(d <= 0, np.minimum(lo, v), lo)
        cai = (d >= 0) & (hi - v >= corte) & (v < .80); sobe = (d <= 0) & (v - lo >= corte) & (lo < .80) & ~cai
        mudou[t] = cai | sobe; d = np.where(cai, -1, np.where(sobe, 1, d)); lo = np.where(cai | sobe, v, lo); hi = np.where(cai | sobe, v, hi)
    return mudou


def ritmo(clareia, escurece):
    """Piscadas (ida e volta) no pior segundo, contando só quando mais de 25% da área muda junto no mesmo sentido, e quando esse segundo começa."""
    ev, ult = [], 0
    for u in range(len(clareia)):
        k = 1 if clareia[u] > .25 and clareia[u] >= escurece[u] else -1 if escurece[u] > .25 else 0
        if k and k != ult:
            ev.append(u); ult = k
    return max(((sum(1 for e in ev[i:] if e < u + FPS) / 2, u / FPS) for i, u in enumerate(ev)), key=lambda r: r[0], default=(0.0, 0.0))


def mede(p):
    b = claridade(p); n = len(b); m = viradas(b.reshape(n, -1)); sobe = np.diff(b.reshape(n, -1), axis=0, prepend=b[:1].reshape(1, -1)) > 0
    w, h = BX // 3, BY // 3; tela, campo = [], []
    for z in (m & sobe, m & ~sobe):                                     # quem muda em até 3 quadros conta como mudando junto
        z = z.reshape(n, BY, BX).astype(float); z = np.array([z[max(0, u - 2):u + 1].max(0) for u in range(n)]); i = np.pad(z.cumsum(1).cumsum(2), ((0, 0), (1, 0), (1, 0)))
        tela.append(z.mean((1, 2))); campo.append((i[:, h:, w:] - i[:, :-h, w:] - i[:, h:, :-w] + i[:, :-h, :-w]) / (w * h))
    pior = max((ritmo(campo[0][:, y, x], campo[1][:, y, x]) for y in range(0, campo[0].shape[1], 3) for x in range(0, campo[0].shape[2], 4)), key=lambda r: r[0])
    return n, ritmo(*tela), pior


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("videos", nargs="+"); a.add_argument("--juntos", type=int, default=2); a = a.parse_args(); ruim = 0
    with ProcessPoolExecutor(a.juntos) as ex:
        for p, (n, (tv, tt), (c, tc)) in zip(a.videos, ex.map(mede, a.videos)):
            ruim += tv > 3; print(f"{'/'.join(Path(p).parts[-2:]):28} {n:3} quadros · tela {tv:.1f}/s (limite 3, em {tt:.1f} s) · campo {c:.1f}/s (em {tc:.1f} s){'  PISCA DEMAIS' if tv > 3 else ''}", flush=True)
    sys.exit(1 if ruim else 0)
