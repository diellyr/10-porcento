"""Desenhos das salas (placas, telas, mapas, documentos, cartazes, bandeiras). HTML com medidas no próprio quadro: cqw e cqh.

Tudo em português; pessoas, cidades, partidos e números são fictícios. O único mapa de verdade é o contorno dos estados (Natural Earth, domínio público).
"""
from __future__ import annotations

import base64
import io
import json
import math
import re
from functools import lru_cache
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
BASE = AQUI / "base"
RETRATOS = AQUI.parents[2] / "public" / "jogo" / "retratos"
ICONES = json.loads((BASE / "icones.json").read_text())
AZUL, VERDE, VERMELHO, OURO, LARANJA, ROXO, TEAL, GRAFITE = "#2a5be0", "#3f8f5a", "#c8323c", "#e8b84a", "#e2701c", "#6a4fa8", "#17a493", "#2c2f36"

CSS = """
.f{width:100%;height:100%;display:flex}.c{align-items:center;justify-content:center;text-align:center}.col{flex-direction:column}.g{display:grid}
.pb{font-family:'Archivo Black',Inter,sans-serif}.bc{font-family:'Barlow Condensed',Inter,sans-serif}.pd{font-family:'Playfair Display',serif}.mao{font-family:Caveat,cursive}.mono{font-family:'JetBrains Mono',monospace}
.b{font-weight:800}.ic{width:1em;height:1em;display:inline-block;vertical-align:-.14em;flex:none}
.tela{background:linear-gradient(180deg,#101a30,#0a1120);color:#eaf1ff;padding:0 2.6cqw 3cqh;gap:2.4cqh}
.tela.claro{background:#f7f5ef;color:#1c2333}
.top{display:flex;align-items:center;gap:1.4cqw;height:15cqh;margin:0 -2.6cqw;padding:0 2.6cqw;font-weight:800;font-size:6.6cqh;letter-spacing:.01em;background:var(--c);color:#fff;flex:none;white-space:nowrap;overflow:hidden}
.top small{margin-left:auto;font-weight:600;font-size:.67em;opacity:.92}
.corpo{flex:1;min-height:0;display:grid;gap:2.2cqh 1.8cqw}
.pan{background:rgba(255,255,255,.055);border-radius:1.6cqh;padding:2.4cqh 1.6cqw;min-width:0;min-height:0;display:flex;flex-direction:column;overflow:hidden}
.claro .pan{background:#fff;box-shadow:0 0 0 .3cqh #dcd8cc}
.pan h4{font-size:4.3cqh;font-weight:700;opacity:.82;margin-bottom:1.2cqh;white-space:nowrap}
.num{font-weight:900;font-size:16cqh;line-height:1;letter-spacing:-.02em}
.tab{width:100%;border-collapse:collapse;font-size:5cqh}.tab th{font-size:.82em;text-align:left;opacity:.72;font-weight:700;padding:.35em .4em}.tab td{padding:.42em .4em;border-top:.35cqh solid rgba(140,160,200,.25);font-weight:600;white-space:nowrap}
.chip{display:inline-block;border-radius:1em;padding:.05em .55em;font-size:.86em;font-weight:800;color:#fff}
"""


def icone(nome, cor="currentColor", t=2.2, estilo=""):
    return f'<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="{cor}" stroke-width="{t}" stroke-linecap="round" stroke-linejoin="round" style="{estilo}">{ICONES[nome]}</svg>'


def _uri(b, mime):
    return f"data:{mime};base64,{base64.b64encode(b).decode()}"


@lru_cache(None)
def _foto(quem, emo):
    return _uri((RETRATOS / f"{quem}-{emo}.webp").read_bytes(), "image/webp")


@lru_cache(None)
def _vista(nome):
    return _uri((BASE / "vistas" / f"{nome}.webp").read_bytes(), "image/webp")


VISTAS = {f.stem: f'<img src="{_vista(f.stem)}" style="width:100%;height:100%;object-fit:cover;display:block">' for f in sorted((BASE / "vistas").glob("*.webp"))}
VISTAS["noite"] = '<div style="width:100%;height:100%;background:linear-gradient(180deg,#0a1230,#1b2a5a 60%,#3a3a5a)">' + "".join(f'<i style="position:absolute;width:{3 + i % 3}cqh;height:{3 + i % 3}cqh;border-radius:50%;filter:blur(.8cqh);background:{["#ffd98a", "#ffb35a", "#9ad0ff", "#fff2cf"][i % 4]};left:{(i * 37) % 100}%;top:{58 + (i * 23) % 38}%"></i>' for i in range(46)) + "</div>"


# ───────────────────────── placas e rótulos ─────────────────────────
def _esc(cor, k):
    c = np.array([int(cor[i:i + 2], 16) for i in (1, 3, 5)], float); c = c * k if k <= 1 else 255 - (255 - c) * (2 - k); return "#" + "".join(f"{int(np.clip(x, 0, 255)):02x}" for x in c)


def placa(texto, cor=TEAL, sub="", ic=None):
    tam = 46 if sub else 60; n = len(texto); return f'<div class="f c" style="background:linear-gradient(180deg,{_esc(cor, 1.12)},{_esc(cor, .86)});color:#fff;gap:2.2cqw;padding:0 3cqw">{icone(ic, t=2.4, estilo=f"font-size:min({tam * 1.1}cqh,22cqw)") if ic else ""}<div><div class="bc" style="font-size:min({tam}cqh,{(148 if ic else 185) / max(n, 6):.1f}cqw);line-height:1;letter-spacing:.02em;text-transform:uppercase;white-space:nowrap">{texto}</div>{f"""<div style="font-size:min(23cqh,{(130 if ic else 150) / max(len(sub), 8):.1f}cqw);font-weight:600;margin-top:4cqh;opacity:.95;white-space:nowrap">{sub}</div>""" if sub else ""}</div></div>'


def rotulo(texto, caixa=False, cor="#1c2333"):
    return f'<div class="f c col" style="background:#fbfaf4;border:2.5cqh solid {cor};padding:3cqh 3cqw;gap:3cqh"><div class="bc" style="font-size:min(44cqh,{170 / max(len(texto), 5):.1f}cqw);line-height:.95;text-transform:uppercase">{texto}</div>' + (f'<div style="height:13cqh;width:78cqw;background:repeating-linear-gradient(90deg,#1c2333 0 1.2cqw,transparent 1.2cqw 2cqw,#1c2333 2cqw 2.6cqw,transparent 2.6cqw 4.2cqw)"></div>' if caixa else "") + "</div>"


def nome(texto, sub=""):
    return f'<div class="f c col" style="background:linear-gradient(180deg,#26262b,#121216);color:#f0cf7e;border:3cqh solid #c99a3c"><div class="pd" style="font-size:min({44 if sub else 56}cqh,{160 / max(len(texto), 5):.1f}cqw);line-height:1;white-space:nowrap">{texto}</div>' + (f'<div style="font-size:min(20cqh,{150 / max(len(sub), 8):.1f}cqw);font-weight:600;letter-spacing:.06em;margin-top:5cqh;color:#e9ddc0;white-space:nowrap">{sub}</div>' if sub else "") + "</div>"


def texto_simples(t, fundo="#ffffff", cor="#1c2333", fonte="pb", tam=None, extra=""):
    n = max(len(x) for x in t.split("<br>")); return f'<div class="f c {fonte}" style="background:{fundo};color:{cor};font-size:{tam or f"min({62 / (t.count("<br>") + 1):.0f}cqh,{150 / max(n, 4):.1f}cqw)"};line-height:1.02;{extra}"><div>{t}</div></div>'


# ───────────────────────── documentos ─────────────────────────
def _barras_texto(n, semente=1, h=1.9, gap=1.5, cor="#8b8f99"):
    g = np.random.default_rng(semente); return "".join(f'<div style="height:{h}cqh;width:{(58 + 40 * g.random()) if (i + 1) % 4 else (28 + 30 * g.random()):.0f}%;background:{cor};opacity:.62;margin-bottom:{gap if (i + 1) % 4 else gap * 2.2}cqh;border-radius:.4cqh"></div>' for i in range(n))


def doc(titulo, linhas=13, cor="#1d3b6e", carimbo=None, corc=VERMELHO, semente=1, tabela=False, marca=False, papel="#fbfaf5"):
    meio = _barras_texto(linhas, semente) if not tabela else '<div style="display:grid;grid-template-columns:3fr 1fr 1fr;gap:.8cqh 1cqw">' + "".join(f'<div style="height:3.1cqh;background:{"#d9e2f2" if i < 3 else "#a9adb6" if i % 3 == 0 else "#c9ccd3"};opacity:{1 if i < 3 else .7}"></div>' for i in range(42)) + "</div>"
    return f'<div class="f col" style="background:{papel};padding:6cqh 9cqw;color:#222"><div style="display:flex;align-items:center;gap:3cqw;margin-bottom:3cqh"><div style="width:11cqw;height:11cqw;border-radius:50%;border:1cqw solid {cor}"></div><div style="flex:1"><div style="height:2cqh;background:{cor};width:80%;margin-bottom:1cqh"></div><div style="height:1.5cqh;background:{cor};opacity:.5;width:56%"></div></div></div><div class="b" style="font-size:min(6.4cqh,{118 / max(len(titulo), 6):.1f}cqw);margin-bottom:3cqh;color:{cor};text-align:center">{titulo}</div>{meio}' + ('<div style="position:absolute;left:8cqw;right:20cqw;top:42cqh;height:7cqh;background:#ffe45a;mix-blend-mode:multiply"></div>' if marca else "") + f'<svg viewBox="0 0 100 30" style="position:absolute;left:30%;bottom:6cqh;width:42cqw"><path d="M4 22C14 4 18 30 27 14S40 4 44 20s10-14 18-4 14 8 32-4" fill="none" stroke="#1d3b9e" stroke-width="1.8"/><path d="M0 28H100" stroke="#555" stroke-width=".8"/></svg>' + (f'<div class="b" style="position:absolute;right:4cqw;top:26cqh;transform:rotate(-16deg);border:1.2cqw solid {corc};color:{corc};font-size:{min(11, 62 / max(len(carimbo), 4)):.1f}cqw;padding:.6cqh 2cqw;border-radius:1cqw;opacity:.85">{carimbo}</div>' if carimbo else "") + "</div>"


DOCS = {"doc1": doc("OFÍCIO", semente=1), "doc2": doc("PLANILHA", tabela=True), "doc3": doc("CONTRATO", carimbo="URGENTE", semente=3), "doc4": doc("NOTA FISCAL", tabela=True, carimbo="PAGO?", corc="#2a5be0"), "doc5": doc("PARECER", semente=5, marca=True), "doc6": doc("PROPOSTA", semente=6, carimbo="10%", cor="#8a5a1c")}


def bilhete(t, cor="#fff3a0", tinta="#24407a", tam=None):
    n = max(len(x) for x in t.split("<br>")); return f'<div class="f c mao" style="background:linear-gradient(160deg,{cor},{_esc(cor, .93)});color:{tinta};font-size:{tam or f"min({74 / (t.count("<br>") + 1):.0f}cqh,{190 / max(n, 4):.1f}cqw)"};line-height:.98;padding:4cqw"><div>{t}</div></div>'


# ───────────────────────── gráficos ─────────────────────────
def barras(vals, rots=None, cor="#4aa3ff", destaque=None, corD="#ff9d4a", unid="", claro=False, valores=True, meta=None):
    m = max(max(vals), meta or 0) * 1.12; r = "".join(f'<div style="flex:1;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;height:100%;min-width:0">{f"""<span style="font-size:4.1cqh;font-weight:800;margin-bottom:.6cqh">{v}{unid}</span>""" if valores else ""}<div style="width:64%;height:{v / m * 100:.1f}%;background:{corD if i == destaque or (isinstance(destaque, (list, tuple)) and i in destaque) else cor};border-radius:.9cqh .9cqh 0 0"></div></div>' for i, v in enumerate(vals))
    return f'<div style="flex:1;min-height:0;display:flex;flex-direction:column"><div style="flex:1;min-height:0;display:flex;align-items:flex-end;gap:.6cqw;border-bottom:.4cqh solid {"#8b8f99" if claro else "#5a6b90"};position:relative">{r}{f"""<div style="position:absolute;left:0;right:0;bottom:{meta / m * 100:.1f}%;border-top:.6cqh dashed #ff6b6b"></div>""" if meta else ""}</div>' + (f'<div style="display:flex;gap:.6cqw;margin-top:.8cqh">{"".join(f"""<span style="flex:1;text-align:center;font-size:3.7cqh;font-weight:600;opacity:.85;white-space:nowrap;overflow:hidden">{x}</span>""" for x in rots)}</div>' if rots else "") + "</div>"


def linha(series, cores=("#4aa3ff", "#ff9d4a"), area=True, meta=None, claro=False, w=300, h=110):
    todos = [v for s in series for v in s]; a, b = min(min(todos), meta if meta is not None else 1e9), max(max(todos), meta if meta is not None else -1e9); d = (b - a) or 1; a -= d * .12; b += d * .12; X = lambda i, n: 4 + i * (w - 8) / (n - 1); Y = lambda v: h - 6 - (v - a) / (b - a) * (h - 12); o = "".join(f'<path d="M0 {h * k / 4:.0f}H{w}" stroke="{"#d5d2c8" if claro else "#2b3a5c"}" stroke-width="1"/>' for k in range(1, 4))
    for s, c in zip(series, cores):
        p = " L".join(f"{X(i, len(s)):.1f} {Y(v):.1f}" for i, v in enumerate(s)); o += (f'<path d="M{p} L{w - 4} {h} L4 {h}Z" fill="{c}" opacity=".18"/>' if area else "") + f'<path d="M{p}" fill="none" stroke="{c}" stroke-width="3.4" stroke-linejoin="round" stroke-linecap="round"/><circle cx="{X(len(s) - 1, len(s)):.1f}" cy="{Y(s[-1]):.1f}" r="5" fill="{c}"/>'
    if meta is not None:
        o += f'<path d="M0 {Y(meta):.1f}H{w}" stroke="#ff6b6b" stroke-width="2.4" stroke-dasharray="8 6"/>'
    return f'<svg viewBox="0 0 {w} {h}" preserveAspectRatio="none" style="flex:1;min-height:0;width:100%">{o}</svg>'


def rosca(pct, centro=None, cor="#36c28f", fundo="#26365a", tam="34cqh"):
    c = 2 * math.pi * 38; return f'<div style="position:relative;width:{tam};height:{tam};margin:auto"><svg viewBox="0 0 100 100" style="width:100%;height:100%;transform:rotate(-90deg)"><circle cx="50" cy="50" r="38" fill="none" stroke="{fundo}" stroke-width="14"/><circle cx="50" cy="50" r="38" fill="none" stroke="{cor}" stroke-width="14" stroke-linecap="round" stroke-dasharray="{c * pct / 100:.1f} {c:.1f}"/></svg><div class="f c b" style="position:absolute;inset:0;font-size:calc({tam}*.25)">{centro or f"{pct}%"}</div></div>'


def kpi(valor, rot, cor="inherit", tam=None):
    return f'<div class="pan" style="justify-content:center"><div class="num" style="color:{cor};{f"font-size:{tam}" if tam else ""}">{valor}</div><div style="font-size:4.6cqh;font-weight:600;opacity:.86;margin-top:1.4cqh">{rot}</div></div>'


def pan(titulo, corpo, estilo=""):
    return f'<div class="pan" style="{estilo}"><h4>{titulo}</h4>{corpo}</div>'


def tabela(cab, linhas, tam=None):
    return f'<table class="tab" style="{f"font-size:{tam}" if tam else ""}"><tr>{"".join(f"<th>{c}</th>" for c in cab)}</tr>{"".join("<tr>" + "".join(f"<td>{c}</td>" for c in l) + "</tr>" for l in linhas)}</table>'


def chip(t, cor=VERDE):
    return f'<span class="chip" style="background:{cor}">{t}</span>'


def tela(titulo, corpo, cor=AZUL, sub="", claro=False, cols="1fr", ic=None, rows=None):
    k = 92 / (0.68 * len(titulo) + 0.40 * len(re.sub("<[^>]+>|&[a-z]+;", "", sub)) + (4.5 if sub else 2) + (1.5 if ic else 0)); return f'<div class="f col tela{" claro" if claro else ""}" style="--c:{cor}"><div class="top" style="font-size:min(6.6cqh,{k:.2f}cqw)">{icone(ic) if ic else ""}<span>{titulo}</span><small>{sub}</small></div><div class="corpo" style="grid-template-columns:{cols};{f"grid-template-rows:{rows}" if rows else ""}">{corpo}</div></div>'


def sistema(titulo="Sistema de Protocolo", cor="#2a5be0", n=6):
    # as telas brancas saem 30% mais escuras: acesas, um branco cheio estourava
    st = [("#3f8f5a", "OK"), ("#e8a13a", "PENDENTE"), ("#c8323c", "ATRASADO")]; l = "".join(f'<div style="display:flex;gap:2cqw;align-items:center;height:9.4cqh;border-top:.5cqh solid #dfe4ee"><i style="width:{22 + (i * 13) % 20}%;height:3cqh;background:#8a94a8"></i><i style="width:{14 + (i * 7) % 16}%;height:3cqh;background:#b9c1d0"></i><i style="margin-left:auto;width:20%;height:5.4cqh;border-radius:3cqh;background:{st[(i * 2 + i // 3) % 3][0]}"></i></div>' for i in range(n))
    return f'<div class="f col" style="background:#f4f6fb;color:#24304a;filter:brightness(.7)"><div style="height:15cqh;background:{cor};color:#fff;font-weight:800;font-size:8cqh;display:flex;align-items:center;padding:0 4cqw">{titulo}</div><div style="flex:1;display:flex"><div style="width:21%;background:#24304a;padding:4cqh 2cqw">{"".join(f"""<i style="display:block;height:3.4cqh;background:#6f82ad;margin-bottom:4.4cqh;width:{60 + (i * 17) % 34}%"></i>""" for i in range(6))}</div><div style="flex:1;padding:3cqh 3cqw"><div style="display:flex;gap:2cqw;margin-bottom:3cqh">{"".join(f"""<div style="flex:1;height:15cqh;background:#fff;border-left:1.2cqw solid {c}"></div>""" for c in (AZUL, OURO, VERMELHO))}</div>{l}</div></div></div>'


def email(titulo="Caixa de entrada (1.284)", assuntos=("URGENTE: assinar hoje", "Só mais um termo aditivo", "Convite: inauguração", "Re: Re: Re: 10%")):
    l = "".join(f'<div style="display:flex;align-items:center;gap:2cqw;height:14cqh;border-top:.5cqh solid #dfe4ee;padding:0 3cqw;font-size:6.6cqh;font-weight:{800 if i < 2 else 500};background:{"#fff" if i < 2 else "#f2f4f9"};white-space:nowrap;overflow:hidden"><i style="width:7cqh;height:7cqh;border-radius:50%;background:{[VERMELHO, LARANJA, TEAL, ROXO][i % 4]};flex:none"></i>{a}</div>' for i, a in enumerate(assuntos)); return f'<div class="f col" style="background:#eef1f7;color:#22304c;filter:brightness(.7)"><div style="height:16cqh;background:#22304c;color:#fff;display:flex;align-items:center;gap:2cqw;padding:0 3cqw;font-weight:800;font-size:7.4cqh">{icone("mail")}{titulo}</div>{l}</div>'


# ───────────────────────── mapas ─────────────────────────
def _png(a):
    from PIL import Image
    b = io.BytesIO(); Image.fromarray(a).save(b, "PNG", optimize=True); return _uri(b.getvalue(), "image/png")


def _rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def _ruido(g, h, w, esc):
    from scipy.ndimage import gaussian_filter
    r = gaussian_filter(g.standard_normal((h, w)), esc, mode="wrap"); return r / np.abs(r).max()


@lru_cache(None)
def _mapa_brasil(cores, agua, borda, esp, w=1000):
    from PIL import Image, ImageDraw
    d = json.loads((BASE / "brasil.json").read_text()); lon0, lon1, lat0, lat1 = -74.5, -34.0, -34.2, 5.8; k = 2; W = w * k; H = int(W * (lat1 - lat0) / (lon1 - lon0)); im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); q = ImageDraw.Draw(im); P = lambda p: [((x - lon0) / (lon1 - lon0) * W, (lat1 - y) / (lat1 - lat0) * H) for x, y in p]; cores = dict(cores)
    for uf, partes in d.items():
        for p in partes:
            q.polygon(P(p), fill=tuple(int(x) for x in _rgb(cores.get(uf, "#7f8ba3"))) + (255,))
    for partes in d.values():
        for p in partes:
            q.line(P(p + p[:1]), fill=tuple(int(x) for x in _rgb(borda)) + (255,), width=esp * k, joint="curve")
    return _png(np.asarray(im.resize((w, H // k), Image.LANCZOS))), {uf: (float(np.mean([a for a, _ in P(max(ps, key=len))]) / W * 100), float(np.mean([b for _, b in P(max(ps, key=len))]) / H * 100)) for uf, ps in d.items()}


REGIOES_BR = {"Norte": "AC RO RR AM PA AP TO", "Nordeste": "MA PI CE RN PB PE AL SE BA", "Centro-Oeste": "MT MS GO DF", "Sudeste": "SP RJ MG ES", "Sul": "PR SC RS"}


def mapa_brasil(estilo="calor", semente=1, pinos=(), borda="#0d1526", esp=2, destaque=None, cores_regiao=("#4c9f70", "#e08a3c", "#d9b23c", "#5b7fd0", "#8a5fb5")):
    """Mapa do Brasil por estado: `calor` (uma cor, clara → escura), `regioes` (político) ou `escuro`."""
    g = np.random.default_rng(semente); ufs = [u for r in REGIOES_BR.values() for u in r.split()]
    if estilo == "calor":
        a, b = _rgb("#ffe3b8"), _rgb("#b3261e"); v = {u: float(np.clip(g.beta(2, 2.2), 0, 1)) for u in ufs}; cores = {u: "#" + "".join(f"{int(x):02x}" for x in a + (b - a) * v[u]) for u in ufs}
    elif estilo == "azul":
        a, b = _rgb("#cfe4ff"), _rgb("#1c4fb8"); cores = {u: "#" + "".join(f"{int(x):02x}" for x in a + (b - a) * float(g.random())) for u in ufs}
    elif estilo == "escuro":
        cores = {u: ["#223a66", "#294673", "#30527f"][int(g.integers(3))] for u in ufs}
    else:
        cores = {u: _esc(cores_regiao[i], float(g.uniform(.86, 1.14))) for i, r in enumerate(REGIOES_BR.values()) for u in r.split()}
    if destaque:
        cores.update(destaque)
    uri, cen = _mapa_brasil(tuple(sorted(cores.items())), None, borda, esp); return f'<div style="position:relative;height:100%;aspect-ratio:1.0125;margin:auto"><img src="{uri}" style="width:100%;height:100%;display:block">{"".join(f"""<i style="position:absolute;left:{cen[u][0]:.1f}%;top:{cen[u][1]:.1f}%;width:{t}cqh;height:{t}cqh;margin:-{t / 2}cqh;border-radius:50%;background:{c};box-shadow:0 0 0 {t * .22:.1f}cqh rgba(255,255,255,.35)"></i>""" for u, t, c in pinos)}</div>'


@lru_cache(None)
def _regiao(semente, n, cores, estilo, w, h, rio, agua):
    from scipy.ndimage import binary_erosion, gaussian_filter
    g = np.random.default_rng(semente); k = 2; H, W = h * k, w * k; y, x = np.mgrid[0:H, 0:W].astype(float); u, v = x / H, y / H; asp = W / H; u2, v2 = u + _ruido(g, H, W, H / 14) * .055 + _ruido(g, H, W, H / 40) * .016, v + _ruido(g, H, W, H / 14) * .055 + _ruido(g, H, W, H / 40) * .016; cx, cy = asp / 2, .5; an = np.arctan2((v2 - cy), (u2 - cx) / asp); r = np.hypot((u2 - cx) / asp, v2 - cy); f = g.uniform(0, 6.28, 4); lim = .435 + .035 * np.sin(2 * an + f[0]) + .028 * np.sin(3 * an + f[1]) + .018 * np.sin(5 * an + f[2]); dentro = r < lim; S = []
    while len(S) < n:                                                          # sementes bem espalhadas
        c = [(g.uniform(.1, .9) * asp, g.uniform(.1, .9)) for _ in range(60)]; c = [p for p in c if np.hypot((p[0] - cx) / asp, p[1] - cy) < .37]; S.append(max(c, key=lambda p: min([np.hypot(p[0] - q[0], p[1] - q[1]) for q in S] or [np.hypot(p[0] - cx, p[1] - cy)])))
    S = np.array(S); d = np.hypot(u2[..., None] - S[:, 0], v2[..., None] - S[:, 1]); L = d.argmin(-1); C = np.array([_rgb(c) for c in cores]); im = C[L % len(C)]; rel = _ruido(g, H, W, H / 60) * 9 + (gaussian_filter(_ruido(g, H, W, H / 26), 3) * 16 if estilo == "papel" else 0); im = im + rel[..., None]; e = np.zeros((H, W), bool); e[:, 1:] |= L[:, 1:] != L[:, :-1]; e[1:] |= L[1:] != L[:-1]
    from scipy.ndimage import binary_dilation
    e = binary_dilation(e, iterations=2) & dentro; im[e] = _rgb("#ffffff" if estilo == "papel" else "#0d1526"); b = dentro & ~binary_erosion(dentro, iterations=5); im[b] = _rgb("#5a4a3a" if estilo == "papel" else "#8fb4ff")
    if rio:
        t = np.linspace(0, 1, 500); a0 = g.uniform(0, 6.28); px = cx + (t - .5) * asp * 1.05 * np.cos(a0 * .2) + .05 * np.sin(t * 9 + a0); py = cy + (t - .5) * .7 * np.sin(a0) + .06 * np.sin(t * 13 + a0 * 2); m = np.zeros((H, W)); m[np.clip((py * H).astype(int), 0, H - 1), np.clip((px * H).astype(int), 0, W - 1)] = 1; m = gaussian_filter(m, 5) > .004; im[m & dentro] = _rgb(agua)
    al = dentro * 255.0; im = np.dstack([np.clip(im, 0, 255), al]).reshape(h, k, w, k, 4).mean((1, 3)).astype(np.uint8); cen = [(float((x[(L == i) & dentro]).mean() / W * 100), float((y[(L == i) & dentro]).mean() / H * 100)) if ((L == i) & dentro).any() else (50, 50) for i in range(n)]; return _png(im), cen


def centros(semente, n, cores, estilo="papel", w=640, h=420, rio=True, agua="#6fb0d8"):
    """Onde fica cada região do mapa, em % da largura e da altura do desenho."""
    return _regiao(semente, n, tuple(cores), estilo, w, h, rio, agua)[1]


def mapa_regiao(semente, nomes, cores, estilo="papel", w=640, h=420, rio=True, pinos=None, tam=5.2, corT=None, agua="#6fb0d8"):
    """Mapa de uma região inventada; um nome por município ou bairro."""
    uri, cen = _regiao(semente, len(nomes), tuple(cores), estilo, w, h, rio, agua); tc = corT or ("#2a2620" if estilo == "papel" else "#fff"); s = "#fffdf5" if estilo == "papel" else "#0d1526"
    return f'<div style="position:relative;height:100%;aspect-ratio:{w / h:.3f};margin:auto;max-width:100%"><img src="{uri}" style="width:100%;height:100%;display:block">' + "".join(f'<div style="position:absolute;left:{cen[i][0]:.1f}%;top:{cen[i][1]:.1f}%;transform:translate(-50%,-50%);text-align:center;font-weight:800;font-size:{tam}cqh;line-height:1.02;color:{tc};text-shadow:0 0 .6cqh {s},0 0 .6cqh {s},0 0 1cqh {s}">{f"""<div style="width:{pinos[i][0]}cqh;height:{pinos[i][0]}cqh;border-radius:50%;background:{pinos[i][1]};margin:0 auto .6cqh;border:.5cqh solid #fff"></div>""" if pinos and pinos[i] else ""}{n}</div>' for i, n in enumerate(nomes)) + "</div>"


# ───────────────────────── fotos e retratos ─────────────────────────
def retrato(quem, emo="neutro", fundo="#7d8aa0", faixa=None, legenda=None, zoom=1.0):
    """Retrato oficial: o personagem do jogo sobre fundo de estúdio."""
    return f'<div style="width:100%;height:100%;position:relative;background:radial-gradient(circle at 50% 38%,{_esc(fundo, 1.35)},{_esc(fundo, .72)});overflow:hidden"><img src="{_foto(quem, emo)}" style="position:absolute;left:50%;bottom:{12 if legenda else 0}cqh;height:{96 * zoom:.0f}cqh;transform:translateX(-50%)">' + (f'<div class="f c pd" style="position:absolute;left:0;right:0;bottom:0;height:14cqh;background:#f4ecd8;color:#2a2018;font-size:min(8cqh,{150 / max(len(legenda), 8):.1f}cqw)">{legenda}</div>' if legenda else "") + "</div>"


def foto_evento(quem, vista="jardim", faixa="INAUGURAÇÃO", cor=VERMELHO, emo="feliz", emo2=None):
    """Foto de inauguração: autoridades, faixa e fita."""
    e = emo2 or [emo] * len(quem); n = len(quem); return f'<div style="width:100%;height:100%;position:relative;overflow:hidden"><img src="{_vista(vista)}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;filter:brightness(1.08)">' + (f'<div class="f c pb" style="position:absolute;left:8%;right:8%;top:5cqh;height:17cqh;background:{cor};color:#fff;font-size:min(12cqh,{120 / max(len(faixa), 5):.1f}cqw)">{faixa}</div>' if faixa else "") + "".join(f'<img src="{_foto(q, m)}" style="position:absolute;height:88cqh;bottom:-6cqh;left:{(i + .5) / n * 100:.0f}%;transform:translateX(-50%)">' for i, (q, m) in enumerate(zip(quem, e))) + f'<div style="position:absolute;left:0;right:0;bottom:12cqh;height:8cqh;background:linear-gradient(180deg,#f04a52,#b81f2a)"></div></div>'


def santinho(quem, nome_, numero, cargo, cor=AZUL, cor2=OURO, emo="feliz", lema="AGORA VAI!"):
    """Cartaz de campanha (candidatos e números fictícios)."""
    return f'<div style="width:100%;height:100%;position:relative;overflow:hidden;background:linear-gradient(165deg,{_esc(cor, 1.25)},{_esc(cor, .8)})"><div style="position:absolute;left:-10%;top:58%;width:120%;height:26%;background:{cor2};transform:rotate(-7deg)"></div><img src="{_foto(quem, emo)}" style="position:absolute;height:66cqh;left:50%;top:9cqh;transform:translateX(-50%)"><div class="pb" style="position:absolute;top:2.5cqh;left:0;right:0;text-align:center;color:#fff;font-size:min(9cqh,{120 / max(len(lema), 4):.1f}cqw)">{lema}</div><div style="position:absolute;left:0;right:0;bottom:0;height:29cqh;background:#fff;text-align:center;padding-top:1.6cqh"><div class="pb" style="font-size:min(10cqh,{128 / max(len(nome_), 4):.1f}cqw);line-height:1;color:{cor}">{nome_}</div><div class="pb" style="font-size:11.6cqh;line-height:1.05;color:{VERMELHO}">{numero}</div><div style="font-size:4cqh;line-height:1;font-weight:700;color:#444">{cargo}</div></div></div>'


# ───────────────────────── cartazes ─────────────────────────
def cartaz(titulo, ic="cross", cor=TEAL, sub="", fundo=None, corT="#fff"):
    n = max(len(x) for x in titulo.split("<br>")); return f'<div class="f c col" style="background:linear-gradient(180deg,{fundo or _esc(cor, 1.18)},{fundo or _esc(cor, .84)});color:{corT};padding:5cqh 5cqw;gap:3cqh"><div style="font-size:min(36cqh,54cqw);line-height:1">{icone(ic, t=1.9)}</div><div class="pb" style="font-size:min({38 / (titulo.count("<br>") + 1):.0f}cqh,{116 / max(n, 4):.1f}cqw);line-height:1.02;text-transform:uppercase">{titulo}</div>' + (f'<div style="font-size:min(6.4cqh,{160 / max(len(sub), 10):.1f}cqw);font-weight:700">{sub}</div>' if sub else "") + "</div>"


def faixa(t, cor=OURO, corT="#3a1c0a", sub="", ic=None):
    return f'<div class="f c col" style="background:repeating-linear-gradient(92deg,rgba(0,0,0,.05) 0 6cqw,transparent 6cqw 13cqw),{cor};color:{corT}"><div class="pb" style="font-size:min({52 if sub else 66}cqh,{124 / max(len(t), 6):.1f}cqw);line-height:1;white-space:nowrap">{t}</div>' + (f'<div class="b" style="font-size:min(24cqh,{170 / max(len(sub), 12):.1f}cqw);margin-top:3cqh;white-space:nowrap">{sub}</div>' if sub else "") + "</div>"


def placa_obra(titulo, linhas_, cor=AZUL, topo="GOVERNO QUE FAZ (E REFAZ)"):
    return f'<div class="f col" style="background:#f6f4ee;color:#1c2333"><div class="f c pb" style="height:20cqh;flex:none;background:{cor};color:#fff;font-size:min(10cqh,{120 / max(len(topo), 8):.1f}cqw)">{topo}</div><div style="padding:4cqh 4cqw;flex:1;display:flex;flex-direction:column;justify-content:space-between"><div class="pb" style="font-size:min(11cqh,{118 / max(len(titulo), 8):.1f}cqw);line-height:1.05">{titulo}</div>{"".join(f"""<div style="display:flex;justify-content:space-between;font-size:6.6cqh;font-weight:700;border-top:.5cqh solid #c9c4b6;padding-top:1.2cqh"><span>{a}</span><span>{b}</span></div>""" for a, b in linhas_)}</div></div>'


def lousa(titulo, linhas_, cor="#1d4fb0", riscadas=(), tam=None):
    """Quadro branco escrito à mão."""
    t = tam or min(13, 78 / max(len(linhas_), 1)); cs = ["#1d4fb0", "#1f7a45", "#b3261e", "#2a2a30"]; return f'<div class="f col mao" style="background:#fdfdfb;padding:4cqh 4cqw;color:{cor}"><div style="font-size:min(17cqh,{170 / max(len(titulo), 6):.1f}cqw);line-height:1;border-bottom:.8cqh solid {VERMELHO};padding-bottom:1cqh;margin-bottom:2.4cqh;color:#b3261e">{titulo}</div>{"".join(f"""<div style="font-size:{t}cqh;line-height:1.08;color:{cs[i % 4] if not isinstance(l, tuple) else l[1]};{"text-decoration:line-through;" if i in riscadas else ""}white-space:nowrap">{l if not isinstance(l, tuple) else l[0]}</div>""" for i, l in enumerate(linhas_))}</div>'


def escala(titulo="ESCALA DE PLANTÃO", nomes=("Joana", "Marcos", "Cida", "Rui", "???", "Joana"), dias=("SEG", "TER", "QUA", "QUI", "SEX", "SÁB", "DOM")):
    g = np.random.default_rng(4); l = "".join(f'<tr><td class="mao" style="font-size:9.4cqh;color:#1d4fb0;{"text-decoration:line-through;color:#b3261e;" if i in (1, 3) else ""}padding:0 1cqw">{n}</td>{"".join((lambda r: f"""<td style="border:.4cqh solid #b9bfca;text-align:center;font-size:7cqh;font-weight:800;background:{"#cfe8d6" if r < .42 else "#ffe3a8" if r < .62 else "#f7c4c4" if r < .8 else "#fff"};color:#33415c">{"D" if r < .42 else "N" if r < .62 else "X" if r < .8 else ""}</td>""")(g.random()) for _ in dias)}</tr>' for i, n in enumerate(nomes)); return f'<div class="f col" style="background:#fdfdfb;color:#1c2333"><div class="f c pb" style="height:18cqh;flex:none;background:{TEAL};color:#fff;font-size:min(11cqh,6cqw)">{titulo}</div><table style="flex:1;width:100%;border-collapse:collapse;table-layout:fixed"><tr style="height:9cqh"><td style="width:26%"></td>{"".join(f"""<td style="text-align:center;font-weight:800;font-size:5.4cqh;color:#55607a">{d}</td>""" for d in dias)}</tr>{l}</table></div>'


def calendario(mes="DEZEMBRO", marcas=(3, 7, 12, 15, 18, 21, 26), nota="INAUGURAÇÃO", cor=VERMELHO):
    return f'<div class="f col" style="background:#fff;color:#1c2333"><div class="f c pb" style="height:17cqh;flex:none;background:{cor};color:#fff;font-size:min(11cqh,9cqw)">{mes}</div><div style="flex:1;display:grid;grid-template-columns:repeat(7,1fr);gap:.5cqh;padding:1.6cqh 2cqw;background:#e6e3da">{"".join(f"""<div style="background:{OURO if d in marcas else "#fff"};font-size:6cqh;font-weight:800;padding:.6cqh 1cqw;line-height:1">{d if 1 <= d <= 31 else ""}{f"<div style='font-size:2.6cqh;color:#7a1f10;margin-top:1cqh'>{nota[:7]}</div>" if d in marcas else ""}</div>""" for d in range(-1, 34))}</div></div>'


def organograma(titulo, cor=ROXO):
    cx = lambda x, y, t, c, w=22: f'<g><rect x="{x - w / 2}" y="{y}" width="{w}" height="9" rx="1.6" fill="{c}"/><text x="{x}" y="{y + 6}" text-anchor="middle" font-size="4" font-weight="800" fill="#fff" font-family="Inter">{t}</text></g>'; return f'<div class="f col" style="background:#fbfaf6;color:#1c2333"><div class="f c pb" style="height:17cqh;flex:none;background:{cor};color:#fff;font-size:min(10cqh,6.4cqw)">{titulo}</div><svg viewBox="0 0 120 60" style="flex:1;min-height:0"><path d="M60 11V20M24 28V20H96V28M60 20V28M24 37V44H10V48M24 44H38V48M96 37V44H82V48M96 44H110V48M60 37V48" fill="none" stroke="#8b8f99" stroke-width="1"/>{cx(60, 3, "O CHEFE", VERMELHO, 28)}{cx(24, 28, "AMIGO", AZUL)}{cx(60, 28, "PRIMO", LARANJA)}{cx(96, 28, "CUNHADO", AZUL, 25)}{cx(10, 48, "PRIMA", TEAL, 17)}{cx(38, 48, "SOBRINHO", TEAL, 25)}{cx(82, 48, "VAGO", "#9aa0ac", 17)}{cx(110, 48, "VAGO", "#9aa0ac", 17)}{cx(60, 48, "TÉCNICO", VERDE, 19)}</svg></div>'


# ───────────────────────── saúde, votação, relógio de estúdio ─────────────────────────
def sinais(bpm=88, spo=97, pa="12/8"):
    """Monitor de sinais vitais."""
    ecg = "M0 26" + "".join(f"h10l2 -4l3 4h4l2 3l3 -22l3 26l2 -7h5l3 -5l4 5h9" for _ in range(4)); ond = "M0 14" + "".join("q6 -16 12 0t12 0" for _ in range(9)); res = "M0 12" + "".join("q14 -14 28 0t28 0" for _ in range(4))
    return f'<div class="f" style="background:#05080c;color:#fff;font-family:Inter;padding:4cqh 3cqw;gap:2cqw"><div style="flex:1;display:flex;flex-direction:column;justify-content:space-around"><svg viewBox="0 0 200 40" preserveAspectRatio="none" style="height:36%;width:100%"><path d="{ecg}" fill="none" stroke="#38f08a" stroke-width="2.6"/></svg><svg viewBox="0 0 200 28" preserveAspectRatio="none" style="height:26%;width:100%"><path d="{ond}" fill="none" stroke="#39c6ff" stroke-width="2.6"/></svg><svg viewBox="0 0 200 24" preserveAspectRatio="none" style="height:20%;width:100%"><path d="{res}" fill="none" stroke="#ffd84a" stroke-width="2.6"/></svg></div><div style="width:33%;display:flex;flex-direction:column;justify-content:space-around;font-weight:900;line-height:1"><div style="color:#38f08a;font-size:25cqh">{bpm}</div><div style="color:#39c6ff;font-size:18cqh">{spo}%</div><div style="color:#ffd84a;font-size:16cqh">{pa}</div></div></div>'


def cotas(linhas_, unid="", rot=("enviados", "cota"), corA=VERMELHO, cor="#4aa3ff"):
    """Barras deitadas com a marca do combinado; passou da marca, fica vermelha. `linhas_`: [(nome, valor, cota)]."""
    m = max(max(v, c) for _, v, c in linhas_) * 1.18; return "<div style='display:flex;flex-direction:column;justify-content:space-around;min-height:0'>" + "".join(f'<div style="display:flex;align-items:center;gap:1.4cqw;font-size:6cqh;font-weight:700;white-space:nowrap"><span style="width:25cqw;text-align:right">{n}</span><div style="flex:1;height:7.4cqh;position:relative;background:rgba(130,150,190,.18);border-radius:1cqh"><i style="position:absolute;left:0;top:0;bottom:0;width:{v / m * 100:.1f}%;border-radius:1cqh;background:{corA if v > c * 1.05 else cor}"></i><i style="position:absolute;left:{c / m * 100:.1f}%;top:-1.2cqh;bottom:-1.2cqh;width:.7cqh;background:#e8b84a"></i></div><b style="width:15cqw">{v}{unid}</b></div>' for n, v, c in linhas_) + f'<div style="font-size:4.4cqh;font-weight:600;opacity:.8;text-align:right">barra: {rot[0]} · risco dourado: {rot[1]}</div></div>'


def lista(itens, tam=6.4, cor="inherit"):
    """Linhas "rótulo … valor" para telas e quadros; `itens`: [(rótulo, valor, cor)]."""
    return "<div style='display:flex;flex-direction:column;justify-content:space-around;min-height:0'>" + "".join(f'<div style="display:flex;justify-content:space-between;gap:2cqw;align-items:baseline;font-size:{tam}cqh;font-weight:600;white-space:nowrap;border-bottom:.35cqh solid rgba(140,160,200,.28);padding-bottom:.6cqh;color:{cor}"><span>{a}</span><b style="font-weight:900;font-size:1.18em;color:{c or "inherit"}">{b}</b></div>' for a, b, c in itens) + "</div>"


def votacao(titulo, nomes, sim, nao, cor=ROXO, sub="VOTAÇÃO ABERTA"):
    """Painel eletrônico do plenário; `nomes`: [(nome, "s"|"n"|"a"|"")]."""
    cs = {"s": "#2fae62", "n": "#d8404a", "a": "#e8b84a", "": "#4a5678"}; k = 9 if len(nomes) <= 6 else 6.4 if len(nomes) <= 14 else 4.8; l = "".join(f'<div style="display:flex;align-items:center;gap:1cqw;font-size:{k}cqh;font-weight:700;white-space:nowrap;overflow:hidden"><i style="width:.78em;height:.78em;border-radius:.2em;background:{cs[v]};flex:none"></i>{n}</div>' for n, v in nomes)
    return tela(titulo, f'<div style="display:grid;grid-template-columns:repeat({2 if len(nomes) <= 14 else 3},1fr);gap:1cqh 1.6cqw;align-content:space-around">{l}</div><div style="display:flex;flex-direction:column;justify-content:space-around;text-align:center"><div><div class="num" style="color:#4be08a;font-size:22cqh">{sim}</div><b style="font-size:6cqh">SIM</b></div><div><div class="num" style="color:#ff6a72;font-size:22cqh">{nao}</div><b style="font-size:6cqh">NÃO</b></div></div>', cor, sub, cols="3.4fr 1fr")


def digital(t, cor="#ff4a3c", sub="", fundo="#0b0c10"):
    """Relógio digital grande."""
    return f'<div class="f c col" style="background:{fundo};color:{cor}"><div class="mono b" style="font-size:min({62 if sub else 80}cqh,{150 / max(len(t), 4):.1f}cqw);line-height:1;letter-spacing:.02em">{t}</div>' + (f'<div class="b" style="font-size:min(16cqh,{150 / max(len(sub), 8):.1f}cqw);color:#e9e7e1;margin-top:4cqh;white-space:nowrap">{sub}</div>' if sub else "") + "</div>"


# ───────────────────────── relógio e bandeiras ─────────────────────────
RELOGIO = '<svg viewBox="0 0 100 100" style="width:100%;height:100%;display:block;background:#fbfaf6"><circle cx="50" cy="50" r="49" fill="#fbfaf6"/>' + "".join(f'<path d="M50 {4}V{12 if i % 5 == 0 else 8}" stroke="#1c2333" stroke-width="{2.4 if i % 5 == 0 else .9}" transform="rotate({i * 6} 50 50)"/>' for i in range(60)) + "".join(f'<text x="{50 + 34 * math.sin(i * math.pi / 6):.1f}" y="{50 - 34 * math.cos(i * math.pi / 6) + 4.4:.1f}" font-size="12" font-weight="800" text-anchor="middle" fill="#1c2333" font-family="Inter">{i}</text>' for i in range(1, 13)) + "</svg>"
_ESTRELA = lambda x, y, r, c: f'<path d="M{" L".join(f"{x + (r if k % 2 == 0 else r * .4) * math.sin(k * math.pi / 5):.2f} {y - (r if k % 2 == 0 else r * .4) * math.cos(k * math.pi / 5):.2f}" for k in range(10))}Z" fill="{c}"/>'
_B = lambda dentro, vb="0 0 200 140": f'<svg viewBox="{vb}" preserveAspectRatio="none" style="width:100%;height:100%;display:block">{dentro}</svg>'
BANDEIRAS = {
    "brasil": _B('<defs><clipPath id="g"><circle cx="100" cy="70" r="35"/></clipPath></defs><rect width="200" height="140" fill="#009440"/><path d="M17 70L100 17L183 70L100 123Z" fill="#ffcb00"/><circle cx="100" cy="70" r="35" fill="#302681"/><g clip-path="url(#g)"><path d="M58 65C82 50 122 56 144 88" fill="none" stroke="#fff" stroke-width="7"/></g>' + "".join(_ESTRELA(x, y, r, "#fff") for x, y, r in ((82, 78, 2.6), (90, 88, 2.2), (100, 84, 2.4), (110, 90, 2.6), (104, 97, 2), (92, 98, 1.8), (118, 82, 1.8), (78, 86, 1.6), (112, 56, 2)))),
    "municipio": _B(f'<rect width="200" height="140" fill="#ffffff"/><rect width="200" height="46" fill="#0f7d8c"/><rect y="94" width="200" height="46" fill="#e8b84a"/><circle cx="100" cy="70" r="31" fill="#fff" stroke="#0f7d8c" stroke-width="5"/><path d="M93 52H107V63H118V77H107V88H93V77H82V63H93Z" fill="#c8323c"/>'),
    "estado": _B('<rect width="200" height="140" fill="#1d5fa8"/><path d="M0 0H200L0 140Z" fill="#f4f1e6"/>' + "".join(_ESTRELA(62 + 21 * math.cos(a), 46 + 21 * math.sin(a), 8, "#d9822b") for a in np.arange(5) / 5 * 2 * math.pi - 1.57) + '<circle cx="62" cy="46" r="8" fill="#1d5fa8"/>'),
    "pedraalta": _B('<rect width="200" height="140" fill="#f3e3c0"/><path d="M0 140L58 52L88 92L122 34L200 140Z" fill="#a35a2a"/><path d="M122 34L108 58L121 66L134 56Z" fill="#fff"/><rect width="200" height="16" fill="#2f6b45"/><circle cx="40" cy="38" r="13" fill="#e8b84a"/>'),
    "saude": _B('<rect width="200" height="140" fill="#fff"/><rect width="200" height="22" fill="#2a5be0"/><rect y="118" width="200" height="22" fill="#2a5be0"/><path d="M86 36H114V56H134V84H114V104H86V84H66V56H86Z" fill="#17a493"/>'),
    "consorcio": _B('<rect width="200" height="140" fill="#6a4fa8"/><circle cx="100" cy="70" r="46" fill="#f7f3ff"/>' + "".join(_ESTRELA(100 + 32 * math.cos(a), 70 + 32 * math.sin(a), 9, "#e8a020") for a in np.arange(8) / 8 * 2 * math.pi) + '<circle cx="100" cy="70" r="12" fill="#6a4fa8"/>'),
    "m1": _B('<rect width="200" height="140" fill="#2f7fb5"/><rect y="52" width="200" height="36" fill="#fff"/><circle cx="100" cy="70" r="26" fill="#e8b84a"/>'),
    "m2": _B('<rect width="200" height="140" fill="#fff"/><rect width="66" height="140" fill="#c8323c"/><rect x="134" width="66" height="140" fill="#c8323c"/>' + _ESTRELA(100, 70, 24, "#c8323c")),
    "m3": _B('<rect width="200" height="140" fill="#3f8f5a"/><path d="M0 140C50 90 90 120 200 60V140Z" fill="#fff"/><path d="M0 140C60 104 110 134 200 92V140Z" fill="#2f7fb5"/><circle cx="58" cy="42" r="20" fill="#e8b84a"/>'),
    "m4": _B('<rect width="200" height="140" fill="#e2701c"/><path d="M80 0H120V140H80Z M0 50H200V90H0Z" fill="#fff"/>'),
    "m5": _B('<rect width="200" height="140" fill="#17a493"/><path d="M0 0L90 70L0 140Z" fill="#23304a"/>' + _ESTRELA(34, 70, 20, "#fff")),
    "m6": _B('<rect width="200" height="140" fill="#23304a"/><rect y="46" width="200" height="14" fill="#e8b84a"/><rect y="80" width="200" height="14" fill="#e8b84a"/><circle cx="100" cy="70" r="28" fill="#fff"/><circle cx="100" cy="70" r="17" fill="#c8323c"/>'),
    "campanha": _B('<rect width="200" height="140" fill="#1a46d4"/><path d="M0 104C60 78 140 132 200 92V140H0Z" fill="#e8b84a"/><text x="100" y="84" font-size="58" font-weight="900" text-anchor="middle" fill="#fff" font-family="Archivo Black">45⅒</text>'.replace("45⅒", "VAI!")),
    "campanha2": _B('<rect width="200" height="140" fill="#e8b84a"/><path d="M0 0H200V44C140 78 60 14 0 52Z" fill="#c8323c"/><text x="100" y="112" font-size="50" font-weight="900" text-anchor="middle" fill="#1a2a6a" font-family="Archivo Black">10%</text>'),
}


# ───────────────────────── níveis 6 e 7 ─────────────────────────
def centros_brasil():
    """Centro de cada estado no desenho de `mapa_brasil`, em % da largura e da altura."""
    return _mapa_brasil((), None, "#000000", 2)[1]


def plenario513(titulo, sim, preciso, faltam, cor=AZUL, sub="VOTAÇÃO ABERTA"):
    """Painel do plenário: uma luz para cada cadeira."""
    g = np.random.default_rng(6); c = ["#2fae62"] * sim + ["#d8404a"] * 198 + ["#e8b84a"] * 22 + ["#33415f"] * (513 - sim - 220); g.shuffle(c)
    luz = "".join(f'<i style="background:{x};border-radius:.12em"></i>' for x in c)
    return tela(titulo, f'<div style="display:grid;grid-template-columns:repeat(38,1fr);grid-auto-rows:1fr;gap:.5cqh;font-size:3cqh;min-height:0">{luz}</div><div style="display:flex;flex-direction:column;justify-content:space-around;text-align:center"><div><div class="num" style="color:#4be08a;font-size:25cqh">{sim}</div><b style="font-size:6.4cqh">GARANTIDOS</b></div><div><div class="num" style="font-size:19cqh">{preciso}</div><b style="font-size:6.4cqh">NECESSÁRIOS</b></div></div><div class="f c col" style="background:rgba(232,184,74,.16);border-radius:3cqh;text-align:center"><div class="num" style="color:#ffd34a;font-size:34cqh">{faltam}</div><b style="font-size:7cqh">FALTAM</b></div>', cor, sub, cols="3.2fr 1fr .8fr")


def agenda(titulo, itens, cor=AZUL, sub=""):
    """Agenda do dia; `itens`: [(hora, compromisso, estado, cor)]."""
    return tela(titulo, "<div style='display:flex;flex-direction:column;justify-content:space-around;min-height:0'>" + "".join(f'<div style="display:grid;grid-template-columns:17cqw 1fr auto;gap:2cqw;align-items:center;font-size:7cqh;font-weight:600;white-space:nowrap;border-bottom:.35cqh solid rgba(140,160,200,.28);padding-bottom:.6cqh"><b class="mono">{h}</b><span>{t}</span><b style="color:{c}">{e}</b></div>' for h, t, e, c in itens) + "</div>", cor, sub)
