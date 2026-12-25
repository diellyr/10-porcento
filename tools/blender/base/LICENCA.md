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

## Salas, corredor, jardim e rua (36 salas, `tools/blender/salas/`)
A arquitetura e a maior parte dos móveis e objetos são modelagem nossa (`kit.py`, `pecas.py`, `plantas.py` e as fichas `n0.py` a `n7.py`): paredes, portas, janelas, balcões,
mesas, estantes, cadeiras de escritório, camas e equipamentos do hospital, plenários, estúdio de TV, veículos, obra, praça e árvores. Os cartazes, telas, placas e quadros são desenhados
por nós (`artes.py`); pessoas, cidades, partidos e números neles são fictícios. O que veio de fora:

| O quê | Origem | Licença |
|---|---|---|
| 11 texturas (reboco, concreto, madeiras, tijolo, asfalto, terra, OSB): `painted_plaster_wall`, `brushed_concrete`, `oak_veneer_01`, `walnut_veneer`, `rosewood_veneer1`, `wood_floor`, `herringbone_parquet`, `red_brick_03`, `clean_asphalt`, `red_laterite_soil_stones`, `oriented_strand_board` | [Poly Haven](https://polyhaven.com/license) | CC0 ("You can use our assets for any purpose, including commercial work. You do not need to give credit") |
| 14 texturas (granilite, pisos, carpete, tecido, couro, metal, papelão, mármores, grama, cortiça, pedra): `Terrazzo005`, `Tiles107`, `Tiles133A`, `Tiles074`, `Carpet012`, `Fabric061`, `Leather037`, `Metal009`, `Cardboard004`, `Marble012`, `Marble016`, `Grass004`, `Cork004`, `PavingStones136` | [ambientCG](https://docs.ambientcg.com/license/) | CC0 1.0 |
| 52 objetos avulsos, simplificados e com a cor passada para os vértices (`modelos.py`): `ArmChair_01`, `Barrel_01`, `binder_notebook`, `book_encyclopedia_set_01`, `calathea_orbifolia_01`, `chess_set`, `coffee_table_round_01`, `CoffeeCart_01`, `dining_chair_02`, `fern_02`, `GreenChair_01`, `hand_truck`, `industrial_storage_cart`, `korean_fire_extinguisher_01`, `ladder_sectioned_01`, `mantel_clock_01`, `marble_bust_01`, `medical_box`, `Megaphone_01`, `metal_office_desk`, `metal_stool_01`, `metal_toolbox`, `metal_trash_can`, `mid_century_lounge_chair`, `modern_arm_chair_01`, `modern_coffee_table_01`, `modern_wooden_cabinet`, `pachira_aquatica_01`, `plastic_crate_01`, `plastic_monobloc_chair_01`, `plastic_thermos`, `portable_generator`, `potted_plant_01`, `potted_plant_02`, `potted_plant_04`, `power_box_01`, `shrub_04`, `side_table_01`, `Sofa_01`, `sofa_02`, `sofa_03`, `stationery_supplies`, `street_lamp_01`, `tea_set_01`, `trashbag`, `vintage_cabinet_01`, `vintage_grandfather_clock_01`, `vintage_radio_transceiver`, `vintage_stapler`, `vintage_suitcase`, `WetFloorSign_01`, `wheelchair_01` | Poly Haven | CC0 |
| 9 panoramas, recortados e desfocados para a vista das janelas (`vistas.py`): `construction_yard`, `docklands_02`, `golden_gate_hills`, `green_point_park`, `modern_buildings_2`, `pretoria_gardens`, `suburban_garden`, `symmetrical_garden_02`, `wide_street_01` | Poly Haven | CC0 |
| Contorno dos estados do Brasil (`base/brasil.json`), 1:50 milhões | [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/) | domínio público |
| Fontes Archivo Black, Barlow Condensed, Caveat e Playfair Display (`base/fontes/`) | pacotes `@fontsource` 5.3.1 | SIL OFL 1.1 — autores e texto em `base/fontes/OFL.txt` |
| 110 ícones (`base/icones.json`) | pacote `lucide-static` 1.96.0 | ISC, e MIT para os que vieram do Feather — texto em `base/icones.LICENCA.txt` |

Os modelos e as texturas originais não ficam no repositório: `baixar_modelos.py` e `texturas.py` baixam dos endereços oficiais. No jogo só entram as malhas simplificadas, as folhas de textura
já montadas (`public/jogo/3d/salas/`) e, dentro das imagens, o desenho das letras e dos ícones; nenhum arquivo de fonte vai junto com o jogo. Os cenários do modo 2D (`public/jogo/cenas/`) são
fotos dessas mesmas salas.

## Cenários, objetos e letras
`cofre.py`, `tesouros.py` e `sala_trono.py` são modelagem nossa. O "10%" do papel de parede do trono é desenhado com a fonte
**DejaVu Serif Bold** (licença livre derivada da Bitstream Vera; permite uso comercial); letras em relevo usam a fonte embutida do Blender. Nenhum
arquivo de fonte vai junto com o jogo: só o desenho das letras, dentro da textura ou da malha.
