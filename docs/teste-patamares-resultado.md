reprovado
FINAL

# Patamares (`3a5a289`) no servidor, seed 19001918

**Reprovado.** Paredes pioraram em parte das 16 (ilha Genesis: 90 de altura, 3027 colunas ≥9), o script trava o servidor por até 36 s num chunk e o acesso da ilha segue abaixo de 100%.
Servidor 0.9.1 descartável (NeoForge 21.1.269, Java 21, mods do lock), EULA autorizada pelo dono. Nada em `pack/` ou `tools/` mudou. Nenhuma base foi repetida: `7b7886a` e `c1e8ef2` vêm de `teste-acesso-2`.

## Causas (as três primeiras explicam quase tudo)

1. **Reentrância pelo Sable.** `chunk.setBlockState` do script passa por `SableCommonEvents.handleBlockChange` → `RapierPhysicsPipeline` → `VoxelNeighborhoodState.getState` → `Level.getChunk` do vizinho, que espera a geração dele e roda o script de novo **dentro** do primeiro (até 59 níveis). O "não pede chunks" não vale no jogo.
2. **Colunas puladas por vegetação de mod.** `patPlanta` só conhece plantas `minecraft:`. Topo `regions_unexplored:grass_sprouts`/`windswept_grass`, `biomesoplenty:bush`/`violet`/`wildflower`, `moss_carpet`, `powder_snow` etc. faz a coluna ficar como está.
3. **Colunas puladas sob copa.** O laço desce por folhas e para no primeiro ar abaixo delas; `pele` = ar, que não é solo, e a coluna é recusada.
4. **Proteção por caixa de estrutura alheia inteira.** Uma `bettermineshafts:mineshaft_dripstone` (y -45..320) e uma `nova_structures:remnant_big_remnant_2` deixam o pátio de reciclagem sem ajuste (1 coluna mudou; 3958 protegidas). No `link_industrial`: `alexscaves:forlorn_canyon` e `apotheosis:tower_main` (4583+ protegidas).

Resultado de 2 e 3: coluna aterrada até o piso ao lado de coluna intocada vira pilar ou buraco. Não há limite de altura do aterro abaixo de 128.

## 1. Paredes: altura máxima / colunas ≥9 / colunas ≥20 (ordem linhas)

| Construção | `7b7886a` | `c1e8ef2` | agora | pior x,y,z agora | causa provável no pior grupo |
|---|---|---|---|---|---|
| genesis_island_complex | 67/326/215 | 70/300/213 | 90/3027/1751 | 2869,128,-871 | aterro de y 38 a 128 ao lado de coluna pulada (brotos, arbusto) |
| p19_helios_wind_ridge | 41/53/38 | 47/61/23 | 35/198/58 | -1420,104,-3199 | brotos e violetas |
| mars_biosphere | 42/10/8 | 45/13/7 | 13/2/0 | -867,104,-819 | melhorou |
| p19_terra_deep_dish (antena) | 33/105/5 | 40/143/54 | 33/346/9 | 10624,120,10239 | brotos |
| glacio_cryo_outpost | 30/181/11 | 33/198/23 | 19/162/0 | -30,108,374 | `powder_snow` |
| p19_genesis_valley_reserve | 31/90/41 | 33/92/22 | 30/570/163 | 2137,119,150 | copa (ar), brotos |
| p19_small_radio_hut | 30/15/14 | 33/22/13 | 27/31/16 | 12419,123,-1723 | copa de sequoia |
| p19_city_steel_mill * | 7/0/0 | não comparável | 9/2/0 em 1320 | 1297,72,-5071 | taboa e água |
| p19_terra_roadside_stop | 26/18/5 | 31/21/7 | 39/534/260 | 3717,103,1152 | `windswept_grass`, brotos |
| p19_helios_thermal_plant * | não comparável | 28/111/65 | 9/2/0 | 753,58,573 | água |
| industrial_village | 23/21/12 | 26/26/20 | 16/63/0 | 476,84,1003 | brotos; corte recusado |
| p19_industry_recycling_yard | 23/16/15 | 25/30/10 | 25/15/15 | 6547,83,-5305 | protegido (causa 4): quase nada feito |
| terrestrial_launch_center | 21/54/18 | 23/54/21 | 21/238/13 | -2617,69,409 | plantas de mod |
| abandoned_data_center | 19/55/0 | 22/59/14 | 11/1/0 | -1380,74,199 | melhorou |
| p19_link_industrial | 22/35/21 | 22/58/21 | 22/21/21 | 40,93,-2499 | protegido; `spruce_slab` no topo |
| p19_survey_camp * | não comparável | 9/1/0 | 7/0/0 | 2704,75,680 | melhorou |

`*` só se compara início igual. A usina de aço nasce em lugares diferentes entre rodadas (em -5016,-8328 deu 25/45/9; em 1320 é o lugar de `7b7886a`).
Outras ordens: centro e jogador repetem a tabela, com variação na reserva (498 a 570 ≥9) e no posto de estrada (jogador: 47/538/283).
**Parte 2 (outras 26):** 25 com os mesmos números de `c1e8ef2`; `link_science` nasceu em -920,-14472 (posição de `7b7886a`: 28/76/9 → 28/90/10). Nada piorou de forma atribuível.

## 2. Ação do script nos chunks de construção (16; 694 chunks a até 16 blocos das peças)

| Ordem | agiu | rodou sem mudar | sem referência | sem origem | divisas com degrau ≥3 por desistência | pares de colunas ≥3 em divisas (qualquer causa) |
|---|---:|---:|---:|---:|---:|---:|
| linhas | 491 | 203 | 0 | 0 | 0 | 931 |
| a partir do centro | 491 | 203 | 0 | 0 | 0 | 970 |
| jogador andando (raio 8) | 484 | 210 | 0 | 0 | 0 | 938 |

A ordem não muda o resultado. Os degraus nas divisas vêm das colunas puladas. No modo jogador a usina de aço não foi pré-carregada andando.

## 3. Tempo do script por chunk novo (ms: mediana / média / p95 / máximo; >50; >500)

| Ordem | sem construção | com construção, próprio | com construção, incluindo vizinhos puxados |
|---|---|---|---|
| linhas | 0,5/0,9/2/40; 0; 0 (n=370) | 14/146/425/26786; 351; 34 | 15/1808/10990/31738; 427; 315 |
| centro | 0,3/0,9/2,4/51; 1; 0 (n=368) | 11/178/523/24387; 287; 54 | 12/2344/18575/30608; 413; 310 |
| jogador | 0,3/0,4/0,6/68; 1; 0 (n=6697) | 13/162/457/29737; 316; 42 | 15/2526/17146/35617; 416; 321 |

n com construção = 965. "Próprio" desconta as chamadas aninhadas do script, não a geração de vizinho forçada. Travadas reais (chamada de fora) acima de 500 ms: 20, 20 e 21; a maior 32, 31 e 36 s.
**Onde gasta:** a escrita de blocos em `patColuna` (`setBlockState`, via Sable) é ~99% do total e ~94% do próprio (~0,45 ms por bloco, ~345 mil blocos). `patPeso` 4 a 5 ms, referências 0,7, `patMontar` 0,5, trilhas 0,06.

## 4. Portas, baús e barris a pé (meta 100%)

Nas 42: portas 495/503, baús 178/179, barris 513/514, iguais a `c1e8ef2`. Nas 16, 15 têm 100% nas três ordens.

| Coordenada | Peça (local do molde) | Causa provável |
|---|---|---|
| portas 2918,130,-855 a -857 | `genesis_ops_hub` (17,3,30 a 32) | interior do molde, nem degrau de 12 alcança |
| portas 2933 a 2937,131,-903 | `genesis_wing_maintenance` (11,6,13 a 17) | porta de garagem em andar alto |
| baú 2859,134,-823 | `genesis_wing_herbivore` (23,9,17) | baú em andar alto |
| barril 270,104,135 (Parte 2) | `mercury_solar_observatory_f19a` (20,1,31) | virou magma (já em `c1e8ef2`) |

## 5. Estrago (16, ordem linhas; contado pela diferença de blocos antes e depois do script)

- Blocos dentro de peças de **outras** construções: 0.
- Árvores: 53 grupos de tronco flutuando (reserva 24, ilha 14, térmica 6, reciclagem 5, antena 4; ex. 2887,108,-869 e 2160,121,142); 2 cortadas ainda apoiadas (2102,87,255); ~170 copas sem tronco (ex. 2887,116,-857).
- Água exposta: 2 (2931,138,-805 e 2935,146,-768). Lava: 0.
- Ar coberto aberto para o corte ("cavernas"): ~4800 blocos (ilha 3761, reserva 676, posto 181); inclui vãos sob saliências, não separei.
- Minério exposto: ~1500 blocos (ilha 987, reserva 264; ex. 2953,135,-813).
- Escadas: 266 postas, 0 soltas.

## 6. Forma

Mapas em [genesis](patamares-mapas/genesis.png), [biosfera](patamares-mapas/biosfera.png) e [antena](patamares-mapas/antena.png): relevo natural | final (peças em azul) | mexido (laranja aterrado, roxo cortado, grade de chunks).

| Local | contorno em divisa de chunk | em retas ≥12 | maior reta | leitura |
|---|---:|---:|---:|---|
| ilha Genesis | 6% | 2% | 28 | segue a cruz das alas, quinas redondas; não parece quadrado |
| biosfera | 2% | 22% | 50 | **parece um quadrado arredondado** (planta quadrada) |
| antena | 7% | 1% | 12 | retângulo arredondado, salpicado de colunas puladas |

## 7 a 9. Nascimento, parada e log

- Nascem 16/16 e 42/42. Fora do lugar pedido: usina de aço e `link_science`.

Parada com o script original e sem o mod de medição, mundo novo, `forceload` de 15×15 chunks sobre uma ilha Genesis nova e `stop` em seguida:

| Ilha | gerar (s) | stop até o processo sair (s) |
|---|---:|---:|
| 2912,-848 | 70,2 | 5,2 |
| -10816,-10880 | 80,0 | 5,0 |
| 7632,5472 | 65,2 | 5,4 |

A parada é normal. O `forceload` gera em um único tick, então o servidor fica parado durante os 65 a 80 s de geração (não separei quanto é do script).

- Log: nenhuma linha de erro `ascension_patamares` e nenhum `PAT_ERRO`, `ITEST ERRO` ou `StackOverflow`. ERROR/FATAL: 407 linhas (364 distintas) nas 42, contra 403 (359) em `c1e8ef2`; sem o log antigo não dá para dizer quais são novas. Nas sessões de parada e linhas há um "Can't keep up" por sessão (3 a 6 s); os maiores das ordens centro e jogador (até 117 s) coincidem com a medição síncrona do próprio medidor e não servem para julgar o script.

## Medidor (só `tests/integracao/`)

Trazido de `teste-acesso-2`, sem falhas. Acrescentei: diferença de blocos por chunk, ordens de carga, grade de alturas, estrago, topo das colunas puladas e `roteiros/patamares.py` (instrumenta só a cópia do script). A primeira instrumentação usava registro global e a reentrância trocava os chunks; corrigi e repeti a ordem linhas.
Reproduzir: `python3 tests/integracao/roteiros/patamares.py SERVIDOR SAIDA linhas|centro|jogador|parada`.

## Não medido

Cliente e aparência em jogo; jogador de verdade; iluminação; abertura de recipiente e loot; outras seeds; `ilha21`; tempo sem o Sable; risco de estouro de pilha além dos 59 níveis vistos; caminhabilidade das faces; causa da usina de aço mudar de lugar; paredes além de 16 blocos.
