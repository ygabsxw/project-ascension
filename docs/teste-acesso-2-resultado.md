reprovado
FINAL

# Teste de acesso 2: `c1e8ef2` contra `7b7886a`, seed 19001918

Reprovado pela meta de 100%: faltam 8 portas e 1 baú na ilha Genesis e 1 barril no observatório. As outras 40 construções têm 100%.
Servidor 0.9.1 descartável (mods do lock, NeoForge 21.1.269, Java 21), um mundo novo por rodada, EULA autorizada pelo dono. Entre as revisões só `kubejs/` foi trocado. `pack/`, `tools/` e construções não mudaram; nenhum limite foi afrouxado.

## 1. Acesso a pé (portas·baús·barris)

| Total das 42 | Portas | Baús | Barris |
|---|---|---|---|
| `d86262d` (docs de `claude/teste-acesso`) | 489/502 | 173/178 | 445/514 |
| `7b7886a` | 417/502 | 141/178 | 325/514 |
| `c1e8ef2` | 495/503 | 178/179 | 513/514 |

As sete da Parte 1 estão em 100%, e repetiram os números na rodada completa: mina, veículo de Mercúrio, fábrica, biosfera, posto de Marte, vila alpina e estação. Detalhe por caso na tabela do item 4.

### Falhas em `c1e8ef2`

| Coordenada | Peça (local do molde) | Causa provável |
|---|---|---|
| portas 2918,130,-855 a -857 | `genesis_ops_hub` (17,3,30 a 32) | interior do molde: nem degrau de 12 alcança |
| portas 2933 a 2937,131,-903 | `genesis_wing_maintenance` (11,6,13 a 17) | idem, porta de garagem em andar alto |
| baú 2859,134,-823 | `genesis_wing_herbivore` (23,9,17) | idem, baú em andar alto |
| barril 270,104,135 | `mercury_solar_observatory_f19a` (20,1,31) | virou magma; provável lava do delta de Mercúrio |

Em `7b7886a` as mesmas portas da ilha e o mesmo baú já falhavam (com outro y), além de um segundo baú (2887,133,-781), agora alcançado. Não vieram da mudança de assentamento. A causa no molde não foi confirmada.

## 2. Mina (`p19_small_prospect_mine`, -1144, -1640)

As quatro escadas encostam no terreno natural; pé em y=132, topo em y=174. Todos os pés são alcançados a pé.

| Lado | Escada (x, z) | Chão vizinho (y) | Desnível até o desembarque (y=175) | Vão sob a escada | Vão sob o pilar |
|---|---|---|---|---|---|
| norte | -1154, -1657 | 160 | 15 | 0 | 0 (pedra) |
| oeste | -1162, -1652 | 152 | 23 | 0 | 0 (pedra) |
| leste | -1142, -1642 | 147 | 28 | 0 | 0 (pedra) |
| sul | -1156, -1639 | 159 | 16 | 0 | 0 (cascalho) |

Sobram **0 blocos de queda** sem escada e **nenhum pilar solto**. O desnível continua, mas a escada o cobre inteiro. Acesso 5/5 (antes 0/5).

## 3. Lava e magma em Mercúrio

- **Veículo** (440,104): 2036 blocos de lava e 490 de magma na caixa da construção mais 2 blocos; nenhum junto a porta ou recipiente. Acesso 11/11 com e sem eles: não bloqueiam.
- **Observatório** (280,152): 1586 de lava e 345 de magma. Nenhum junto a porta. O barril 270,104,135 foi **substituído por `minecraft:magma_block`** (acima dele há ar). Há lava em 274,104,135, ao lado do barril 273,104,135, que continua acessível.
- Ao devolver os blocos do molde, o medidor continuou em 22 de 23 alvos. Não registrei qual falta; pode ser esse barril, cercado no molde por parede e móveis. Confirmar antes de atribuir só ao magma.

## 4. Paredes externas

Formato: altura máxima / colunas ≥9 / colunas ≥20. Parede = diferença entre colunas vizinhas fora das peças, menos o desnível natural do par, até 16 blocos. A coluna é a mais alta do par. "Ctrl9" = colunas ≥9 entre 17 e 23 blocos, fora da área contada (ruído do terreno). `*` = início, variante ou rotação diferente entre as rodadas: **não comparar**.

Nos **35 casos coincidentes**: máximo subiu em 20 e caiu em 11; colunas ≥9 subiram em 21 e caíram em 6 (total 1231 → 1443); colunas ≥20 subiram em 6 e caíram em 9 (total 436 → 448). Casos com máximo ≥20: 15 → 13. Nos 42, sem comparar: ≥9 1457 → 1788, ≥20 492 → 581.

Piores em `c1e8ef2`: `link_science` 79* (-2314,73,-4882), ilha Genesis 70 (2858,127,-888), `wind_ridge` 47 (-1468,108,-3215), biosfera 45 (-864,105,-819), `deep_dish` 40 (10627,127,10240), `glacio` 33 (5,102,369). Maiores altas de ≥20: `deep_dish` 5 → 54, `abandoned_data_center` 0 → 14, `industrial_village` 12 → 20. Causa provável: piso preso a uma altura em relevo íngreme.

| Construção | x, z em `c1e8ef2` | `d86262d` | `7b7886a` | `c1e8ef2` | Parede `7b7886a` | Parede `c1e8ef2` | Pior ponto `c1e8ef2` | Ctrl9 |
|---|---|---|---|---|---|---|---|---|
| abandoned_data_center | -1416,232 | 30/30·3/3·11/11 | 30/30·3/3·11/11 | 30/30·3/3·11/11 | 19/55/0 | 22/59/14 | -1452,63,199 | 4 |
| aeronautics_hangar | -2584,648 | 0·5/5·4/4 | 0·5/5·4/4 | 0·5/5·4/4 | 7/0/0 | 9/1/0 | -2568,61,640 | 0 |
| automotive_factory | 248,1416 | 26/26·3/4·57/102 | 0/26·0/4·0/102 | 26/26·4/4·102/102 | 15/102/0 | 18/165/0 | 289,67,1453 | 31 |
| genesis_island_complex | 2920,-840 | 109/117·29/30·74/74 | 109/117·28/30·74/74 | 109/117·29/30·74/74 | 67/326/215 | 70/300/213 | 2858,127,-888 | 75 |
| genesis_monorail_quarantine | 2536,-584 | 16/16·2/2·12/12 | 16/16·2/2·12/12 | 16/16·2/2·12/12 | 7/0/0 | 10/45/0 | 2509,146,-619 | 0 |
| genesis_research_paddock * | 2792,-408 | 0·12/12·11/11 | 0·12/12·11/11 | 0·12/12·11/11 | 10/2/0 | 9/1/0 | 2728,91,-444 | 4 |
| genesis_visitor_center | -1480,-2680 | 11/11·7/7·8/8 | 11/11·7/7·8/8 | 11/11·7/7·8/8 | 8/0/0 | 9/4/0 | -1458,64,-2715 | 0 |
| glacio_cryo_outpost | 8,344 | 9/9·2/2·0 | 9/9·2/2·0 | 9/9·2/2·0 | 30/181/11 | 33/198/23 | 5,102,369 | 113 |
| industrial_village | 456,1032 | 26/26·3/3·26/26 | 26/26·3/3·26/26 | 26/26·3/3·26/26 | 23/21/12 | 26/26/20 | 417,67,1044 | 9 |
| lunar_mining_colony | 72,328 | 10/10·3/3·0 | 10/10·3/3·0 | 10/10·3/3·0 | 9/19/0 | 7/0/0 | 31,109,290 | 0 |
| mars_biosphere | -840,-776 | 12/12·2/2·15/20 | 0/12·0/2·0/20 | 12/12·2/2·20/20 | 42/10/8 | 45/13/7 | -864,105,-819 | 0 |
| mars_colony_outpost | 136,184 | 2/2·12/12·21/25 | 0/2·0/12·0/25 | 2/2·12/12·25/25 | 6/0/0 | 5/0/0 | 85,103,174 | 0 |
| medieval_hamlet | 360,968 | 26/26·3/3·36/36 | 26/26·3/3·36/36 | 26/26·3/3·36/36 | 35/7/1 | 12/14/0 | 367,57,990 | 1 |
| mercury_solar_observatory | 280,152 | 10/10·2/2·10/11 | 0/10·0/2·0/11 | 10/10·2/2·10/11 | 3/0/0 | 0/0/0 | - | 0 |
| oil_refinery_complex * | 2376,-2984 | 13/13·4/4·11/11 | 13/13·4/4·11/11 | 14/14·5/5·13/13 | 10/9/0 | 16/44/0 | 2388,69,-2948 | 0 |
| outer_planets_sanctuary * | -280,-392 | 6/6·1/1·12/12 | 0/6·0/1·0/12 | 6/6·1/1·10/10 | 0/0/0 | 7/0/0 | -315,77,-414 | 0 |
| p19_city_steel_mill * | -2120,-7160 | 5/5·3/3·3/3 | 0/5·0/3·0/3 | 5/5·3/3·3/3 | 7/0/0 | 32/162/61 | -2160,86,-7118 | 12 |
| p19_genesis_safari_lodge | 4568,-536 | 16/16·3/3·9/9 | 16/16·3/3·9/9 | 16/16·3/3·9/9 | 8/0/0 | 8/0/0 | 4527,78,-517 | 0 |
| p19_genesis_valley_reserve | 2088,184 | 11/11·5/5·5/5 | 11/11·5/5·5/5 | 11/11·5/5·5/5 | 31/90/41 | 33/92/22 | 1998,88,182 | 1 |
| p19_helios_thermal_plant * | 760,616 | 3/3·2/2·3/3 | 3/3·2/2·3/3 | 3/3·2/2·3/3 | 25/115/23 | 28/111/65 | 807,67,574 | 0 |
| p19_helios_wind_ridge | -1432,-3224 | 6/6·3/3·1/1 | 6/6·3/3·1/1 | 6/6·3/3·1/1 | 41/53/38 | 47/61/23 | -1468,108,-3215 | 0 |
| p19_industry_recycling_yard | 6520,-5288 | 3/3·2/2·12/12 | 3/3·2/2·12/12 | 3/3·2/2·12/12 | 23/16/15 | 25/30/10 | 6545,83,-5302 | 10 |
| p19_link_industrial | 88,-2440 | 0·4/4·3/3 | 0·4/4·3/3 | 0·4/4·3/3 | 22/35/21 | 22/58/21 | 40,93,-2499 | 5 |
| p19_link_science * | -2296,-4856 | 0·4/4·0 | 0·4/4·0 | 0·4/4·0 | 28/76/9 | 79/26/7 | -2314,73,-4882 | 0 |
| p19_nexus_automation_foundry | -2152,1112 | 5/5·6/6·4/4 | 5/5·6/6·4/4 | 5/5·6/6·4/4 | 15/19/0 | 18/23/0 | -2149,62,1069 | 4 |
| p19_small_genesis_hide | -1192,-2280 | 0·1/1·2/2 | 0·1/1·2/2 | 0·1/1·2/2 | 11/21/0 | 14/30/0 | -1210,66,-2275 | 48 |
| p19_small_prospect_mine | -1144,-1640 | 0·0/1·0/4 | 0·0/1·0/4 | 0·1/1·4/4 | 24/53/24 | 8/0/0 | -1135,123,-1658 | 0 |
| p19_small_radio_hut | 12424,-1704 | 1/1·1/1·1/1 | 1/1·1/1·1/1 | 1/1·1/1·1/1 | 30/15/14 | 33/22/13 | 12420,127,-1724 | 0 |
| p19_small_ranger_post | 40,-3032 | 1/1·1/1·2/2 | 1/1·1/1·2/2 | 1/1·1/1·2/2 | 17/5/0 | 14/7/0 | 21,96,-3028 | 4 |
| p19_small_trail_shelter | -8616,11480 | 1/1·1/1·2/2 | 1/1·1/1·2/2 | 1/1·1/1·2/2 | 4/0/0 | 5/0/0 | -8634,110,11484 | 0 |
| p19_small_water_works | 3064,-904 | 1/1·1/1·2/2 | 0/1·0/1·0/2 | 1/1·1/1·2/2 | 6/0/0 | 4/0/0 | 3065,101,-901 | 0 |
| p19_space_mercury_crawler | 440,104 | 0/5·0/2·0/4 | 5/5·2/2·4/4 | 5/5·2/2·4/4 | 10/9/0 | 9/6/0 | 471,103,104 | 25 |
| p19_space_titan_extractor | 424,408 | 4/4·2/2·4/4 | 4/4·2/2·4/4 | 4/4·2/2·4/4 | 7/0/0 | 7/0/0 | 428,75,364 | 0 |
| p19_survey_camp * | 2728,696 | 0·1/1·1/1 | 0·1/1·1/1 | 0·1/1·1/1 | 22/24/24 | 9/1/0 | 2702,77,680 | 0 |
| p19_terra_alpine_village | -3832,-1592 | 25/25·6/6·16/20 | 25/25·6/6·16/20 | 25/25·6/6·20/20 | 8/0/0 | 7/0/0 | -3821,73,-1632 | 0 |
| p19_terra_deep_dish | 10648,10280 | 7/7·3/3·2/2 | 0/7·0/3·0/2 | 7/7·3/3·2/2 | 33/105/5 | 40/143/54 | 10627,127,10240 | 4 |
| p19_terra_roadside_stop | 3704,1128 | 5/5·2/2·4/4 | 5/5·2/2·4/4 | 5/5·2/2·4/4 | 26/18/5 | 31/21/7 | 3669,103,1135 | 0 |
| p19_terra_rural_airfield | -424,-792 | 9/9·5/5·4/4 | 9/9·5/5·4/4 | 9/9·5/5·4/4 | 36/13/8 | 17/1/0 | -478,64,-793 | 0 |
| p19_terra_university | -4728,2680 | 61/61·11/11·11/11 | 58/61·8/11·10/11 | 61/61·11/11·11/11 | 13/1/0 | 13/57/0 | -4660,68,2704 | 8 |
| p19_terra_weather_station | -3800,-1112 | 5/5·3/3·1/1 | 0/5·0/3·0/1 | 5/5·3/3·1/1 | 9/1/0 | 4/0/0 | -3846,76,-1102 | 0 |
| rail_depot | -1496,280 | 0·8/8·44/46 | 0·8/8·44/46 | 0·8/8·46/46 | 9/2/0 | 10/13/0 | -1491,61,297 | 0 |
| terrestrial_launch_center | -2568,440 | 14/14·2/2·1/1 | 14/14·2/2·1/1 | 14/14·2/2·1/1 | 21/54/18 | 23/54/21 | -2609,68,404 | 14 |

Pior ponto em `7b7886a` dos casos `*`: aço 1300,64,-5069 · pesquisa 2421,126,-627 · refinaria 1618,65,-2083 · santuário sem parede · térmica 810,62,574 · `link_science` -876,63,-14456 · acampamento 1769,85,-1.

## 5. Nascimentos e fosso

- Nascem **42 de 42** nas duas revisões. Fora da coordenada pedida (medidas no início mais perto): 2 em `7b7886a` (colônia lunar, `link_science`) e 5 em `c1e8ef2` (aço, colônia lunar, pesquisa, refinaria, acampamento).
- **Nenhuma voltou a ter fosso que impeça a entrada.** Colunas rebaixadas 2+ a até 4 blocos, nos coincidentes: 13227 → 8059.
- Ainda há rebaixo maior que em `7b7886a` na colônia lunar (596 → 897 de 1008 colunas, até 9), no extrator de Titã (292 → 680, até 8) e no aeródromo (595 → 688, até 8). Depressão fechada em `terra_university` 175 → 272 (até 9). Não há critério do projeto para isso e não foi visto em jogo.

## 6. Log

Nenhum tipo novo de erro. Linhas ERROR/FATAL: 405 em `7b7886a`, 403 em `c1e8ef2`, as mesmas 359 mensagens distintas (ignorando números). Nenhum `ITEST ERRO`. O servidor parou normalmente nas três rodadas (6,8 a 8,8 s).

## Medidor (só `tests/integracao/`)

Trazidos de `c0c4fc6`: `Integracao.java`, `servidor.py`, `roteiros/acesso.py`. Não houve falha a corrigir. Acrescentei rotação das peças, colunas ≥9/≥20 com controle, escadas da mina e lava/magma de Mercúrio. Esta última troca os blocos quentes pelos do molde no mundo descartável, depois de medir o acesso.

Reproduzir: `python3 tests/integracao/roteiros/acesso.py a` com o servidor em `/root/t/srv-091`, trocando o `kubejs/` entre as revisões e copiando `/root/t/a.jsonl` antes de repetir.

## Não medido

Cliente e aparência; entrada de jogador; abertura de recipiente, Lootr e loot; outras seeds ou mais de uma amostra por construção; parte B (`field_lab`) e usina; quanto de cada parede vem de outra geração (lava, cavernas, outras estruturas); por que alguns inícios mudam de lugar entre rodadas.
