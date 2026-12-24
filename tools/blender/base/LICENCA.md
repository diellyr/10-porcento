# Bases usadas nos personagens: origem e licença

## Esqueleto e animações
`UAL1_Standard.glb` — **Universal Animation Library [Standard]**, por Quaternius (https://quaternius.com/packs/universalanimationlibrary.html).
Licença: **CC0 1.0 Universal** (domínio público; uso comercial permitido, sem atribuição obrigatória — creditamos por cortesia).
Obtido em 2026-11-23 pelo download gratuito oficial (itch.io, "pague quanto quiser", US$ 0). Contém o manequim (8.546 vértices,
65 ossos com dedos) e 43 animações; o piloto usa 9 delas.

## Base humana (2ª geração: `gestor-v2`, `celia-v2`, `guardiao-v2`)
Não fica no repositório: `python tools/blender/baixar_base.py` baixa dos endereços oficiais, confere o SHA-256 e extrai só o que é usado
em `tools/blender/base/makehuman/` (ignorado pelo Git). Obtida em 2026-12-23.

| Pacote | O que usamos | Licença declarada, e onde |
|---|---|---|
| MPFB 2.0.18 (extensão oficial do Blender) | malha `base.obj`, pesos do esqueleto | CC0, no cabeçalho dos arquivos |
| MPFB 2.0.18 | alvos de deformação (`data/targets`) | **sem licença própria**; a extensão é GPL-3.0 e a página oficial diz "what you make is yours, commercial work included" |
| makehuman_system_assets | pele, dentes, língua, cabelo `short04`, sobrancelhas, sapatos, conjunto feminino | CC0, no cabeçalho dos arquivos |
| suits01 | terno `toigo_male_suit_3` (autor MRT) | CC0, no cabeçalho dos arquivos |
| faceunits01 | unidades de expressão facial | CC0, no manifesto do pacote |
| glasses01 | `toigo_round_glasses_leopard` (MRT) e `spamrakuen_sagerfrogs_glasses_01` (spamrakuen) | CC0, no cabeçalho dos arquivos |

- **Alvos de deformação**: servem só para gerar os personagens. Não copie esses arquivos para o repositório nem para o jogo.
- **Recusado por licença contraditória**: a barba `grinsegold_beard_sigmund_wip` (pacote bodyparts05). A página e o manifesto dizem CC0, mas o
  cabeçalho dos arquivos diz AGPL3. A barba do Guardião é **modelada por nós** (`barba.py`), sobre a malha base CC0.
- São nossos: escultura caricata, barba, cachos, faixa, medalha, armadura, capa, colar, crachá, cifrões e as texturas repintadas.
