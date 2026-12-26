"""Filma um plano: calcula os quadros que faltam e guarda em quadros/<plano>[-avatar]/NNNN.png (número do quadro no filme, 24 por segundo).

    MEUS10_FILMES=<pasta> python tools/filmes/filmar.py <plano> [--avatar av1] [--previa] [--amostras 2] [--tamanho 1280x720] [--so 7.0,8.5] [--saida pasta] [--inteiro]

Nos planos de câmera igual para todos (`fixa`), do avatar 2 em diante só é filmada a região em que quem joga aparece (`--inteiro` desliga): filme antes o av1.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import palco  # noqa: E402
import planos  # noqa: E402
import planos_fases  # noqa: E402, F401
import planos_fases2  # noqa: E402, F401

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("plano"); ap.add_argument("--avatar"); ap.add_argument("--previa", action="store_true"); ap.add_argument("--amostras", type=int, default=2); ap.add_argument("--so"); ap.add_argument("--saida"); ap.add_argument("--passo", type=int, default=1); ap.add_argument("--inteiro", action="store_true"); ap.add_argument("--parte", default="0/1"); ap.add_argument("--tamanho", default="1280x720"); a = ap.parse_args()
    p = planos.PLANOS[a.plano]
    if p["avatar"] != bool(a.avatar):
        sys.exit(f"{a.plano}: " + ("escolha --avatar" if p["avatar"] else "este plano não tem avatar"))
    de, ate = (round(p[k] * palco.FPS) for k in ("de", "ate")); ate = round(p["foto"] * palco.FPS) if p["foto"] else ate; base = palco.PASTA / "quadros" / f"{a.plano}-av1" if p["fixa"] and a.avatar != "av1" and not a.previa and not a.inteiro else None
    if base and not (base / "caixas.json").exists():
        sc, q = p["f"]("av1"); palco.configurar(sc); palco.medir(sc, q, de, ate, base / "caixas.json")
    sc, q = p["f"](a.avatar); nome = a.plano + (f"-{a.avatar}" if a.avatar else ""); pasta = Path(a.saida) / nome if a.saida else palco.PASTA / "quadros" / nome; palco.configurar(sc, *((480, 270, 3) if a.previa else (*(int(x) for x in a.tamanho.split("x")), a.amostras)), a.previa)
    if a.so:
        for t in a.so.split(","):
            palco.filmar(sc, q, round(float(t) * palco.FPS), round(float(t) * palco.FPS) + 1, pasta, base=base)
    else:
        i, n = (int(x) for x in a.parte.split("/")); k = (ate - de) / n; palco.filmar(sc, q, de + round(k * i), de + round(k * (i + 1)), pasta, a.passo, base)
