# Bases usadas nos personagens: origem e licença

## Esqueleto e animações
`UAL1_Standard.glb` — **Universal Animation Library [Standard]**, por Quaternius (https://quaternius.com/packs/universalanimationlibrary.html).
Licença: **CC0 1.0 Universal** (domínio público; uso comercial permitido, sem atribuição obrigatória — creditamos por cortesia).
Obtido em 2026-11-23 pelo download gratuito oficial (itch.io, "pague quanto quiser", US$ 0). Contém o manequim (8.546 vértices,
65 ossos com dedos) e 43 animações; o elenco usa 9 delas (cada personagem leva só as que o jogo pede dele).

## Base humana (os 48 personagens do jogo e as 6 mãos da caneta)
Não fica no repositório: `python tools/blender/baixar_base.py` baixa dos endereços oficiais, confere o SHA-256 e extrai só as pastas usadas
em `tools/blender/base/makehuman/` (ignorado pelo Git). Obtida em 2026-12-23. As licenças abaixo foram lidas **no cabeçalho de cada arquivo usado**
(53 pastas), não só na página do pacote.

| Pacote | O que usamos | Licença declarada, e onde |
|---|---|---|
| MPFB 2.0.18 (extensão oficial do Blender) | malha `base.obj`, pesos do esqueleto | CC0, no cabeçalho dos arquivos |
| MPFB 2.0.18 | alvos de deformação (`data/targets`) | **sem licença própria**; a extensão é GPL-3.0 e a página oficial diz "what you make is yours, commercial work included" |
| makehuman_system_assets | 12 peles, dentes, língua, 8 cabelos (`bob01`, `bob02`, `braid01`, `long01`, `ponytail01`, `short01`, `short02`, `short04`), 8 sobrancelhas, 2 cílios, 7 roupas (`female_casualsuit01`, `female_elegantsuit01`, `male_casualsuit02` a `06`) e 4 sapatos (`shoes02`, `03`, `04`, `06`) | CC0 (liberado em setembro de 2020), no cabeçalho dos arquivos |
| suits01 | 8 ternos e conjuntos de `toigo` (autor MRT): `male_suit_3`, `male_suit_tie_and_jacket`, `male_double-breasted_suit`, `suit_with_dinner_jacket`, `suit_with_jacket_and_bowtie`, `female_suit`, `female_suit_2`, `female_double-breasted_suit` | CC0, no cabeçalho dos arquivos |
| faceunits01 | unidades de expressão facial | CC0, no manifesto do pacote |
| glasses01 | `toigo_round_glasses_leopard` (MRT) e `spamrakuen_sagerfrogs_glasses_01` (spamrakuen) | CC0, no cabeçalho dos arquivos |

- **Alvos de deformação**: servem só para gerar os personagens. Não copie esses arquivos para o repositório nem para o jogo.
- **Recusados por licença contraditória** (a página diz CC0, o cabeçalho do arquivo diz outra coisa ou não diz nada): as barbas do pacote bodyparts05
  (AGPL3) e os óculos `culturalibre_doc_ock_glasses`, `kwnet_at_optical_glasses`, `ews_3d_glasses` e `frankyaye_glasses_library_male`.
- **São nossos**: escultura caricata de cada personagem, todas as barbas e bigodes (`barba.py`), os cabelos feitos fio a fio (`cabelo.py`), os demais
  óculos, monóculo, coque, capacete, fone, estetoscópio, colete, suspensórios, gravatas, colares, crachás, broches, lenço (`pecas.py`), faixa, medalha,
  cachos, armadura, capa, volante e cifrões (`adornos.py`), as poses e gestos (`gestos.py`) e as texturas repintadas (`pintura.py`).

## Cenários, objetos e letras
`upa_recepcao.py`, `cofre.py`, `tesouros.py` e `sala_trono.py` são modelagem nossa. O "10%" do papel de parede do trono é desenhado com a fonte
**DejaVu Serif Bold** (licença livre derivada da Bitstream Vera; permite uso comercial); letras em relevo usam a fonte embutida do Blender. Nenhum
arquivo de fonte vai junto com o jogo: só o desenho das letras, dentro da textura ou da malha.
