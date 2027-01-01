# Construções sem chegada a pé

Branch `terreno/acesso`, a partir de `integracao/atualizacao-0.9.1` (`ae263e0`). Validação só por simulação e auditores: nenhum servidor, jogo ou build.

## Causa

O `beard_thin` do jogo 1.21.1 toma a base do molde (`minY + 1`) como nível do chão, não o piso. Conferido no bytecode de `Beardifier`. Com o piso *g* camadas acima da base, o terreno em volta é cavado até a base: um fosso de *g* blocos.

O simulador `tools/previa_acesso.py` usa a mesma fórmula. Antes da correção, o degrau dele nas peças do teste de integração ficou igual ou acima do medido no servidor.

## Correção

`tools/assentar.py` corta, no gerador, as camadas de aterro sob o piso. O molde passa a começar no piso e nasce com `start_height` 0: o piso fica no nível do terreno. No plano nada é cavado; em encosta, o `beard_thin` alisa a borda na altura do piso, sem fosso. O encaixe `ascension:centro` mantém a coluna, então alcance e espaçamento não mudam (a frequência é a mesma). Só mundos ou chunks novos mudam.

## Peças pedidas

Alvos (portas, baús e barris) alcançados a pé nos relevos plano · inclinado · acidentado, pior caso de cada um, degrau máximo 1.

| Peça | Causa | Correção | Degrau no teste na nuvem | Antes (simulação) | Depois (simulação) |
|---|---|---|---:|---|---|
| `p19_city_steel_mill` | piso 6 acima da base | Poço de carga 4 blocos abaixo do pátio; fica com 1 bloco, e 5 camadas saem | 6 | 0/12 · 12/12 · 12/12 | 12/12 · 12/12 · 12/12 |
| `p19_terra_deep_dish` | piso 6 acima da base | 6 camadas | 3 | 0/13 · 13/13 · 0/13 | 13/13 · 13/13 · 13/13 |
| `p19_terra_weather_station` | piso 4 acima da base | 4 camadas | 2 | 0/9 · 0/9 · 0/9 | 9/9 · 9/9 · 9/9 |
| `p19_small_water_works` | piso 2 acima da base | 1 camada (há uma cisterna sob o piso) | 2 | 0/4 · 0/4 · 0/4 | 4/4 · 4/4 · 4/4 |
| `automotive_factory` | piso 2 acima da base | 2 camadas | 2 | 0/132 · 86/132 · 86/132 | 86/132 · 86/132 · 86/132 |
| `p19_small_prospect_mine` | piso 3 acima da base | 3 camadas | não medido | 0/5 · 0/5 · 0/5 | 5/5 · 5/5 · 5/5 |
| `lunar_mining_colony` | piso 2 acima da base | 2 camadas | 2 | 0/13 · 13/13 · 0/13 | 13/13 · 13/13 · 13/13 |

`p19_city_rescue_hq` saiu desta branch: o Dev Minecraft 3 o refez como cidade em `dev3/cidades` (`1575509`). `field_lab` é do Dev Minecraft 2.

Na fábrica automotiva todas as portas são alcançadas. Os 46 alvos restantes da pior variante (barris e um baú) ficam em estantes altas; a mesma contagem aparece antes da correção quando o terreno já encostava na porta.

## Outras construções com o mesmo risco, corrigidas

| Peça | Camadas | Degrau antes | Degrau depois | Antes | Depois |
|---|---:|---:|---:|---|---|
| `abandoned_data_center` | 2 | >6 | >6 | 0/44 · 47/48 · 0/44 | 47/48 · 47/48 · 47/48 |
| `aeronautics_hangar` | 2 | 2 | 1 | 0/9 · 9/9 · 0/9 | 9/9 · 9/9 · 9/9 |
| `genesis_island_complex` | 2 | 2 | 1 | 0/47 · 47/47 · 0/47 | 47/47 · 47/47 · 47/47 |
| `genesis_monorail_quarantine` | 2 | 2 | 1 | 0/30 · 30/30 · 0/30 | 30/30 · 30/30 · 30/30 |
| `genesis_research_paddock` | 2 | 3 | 1 | 0/23 · 0/23 · 0/23 | 23/23 · 23/23 · 23/23 |
| `genesis_visitor_center` | 1 | 2 | 1 | 0/21 · 21/21 · 0/21 | 21/21 · 21/21 · 21/21 |
| `glacio_cryo_outpost` | 2 | 1 | 1 | 11/11 · 11/11 · 11/11 | 11/11 · 11/11 · 11/11 |
| `industrial_village` | 2 | 2 | 1 | 0/61 · 61/61 · 0/61 | 61/61 · 61/61 · 61/61 |
| `mars_biosphere` | 2 | >6 | >6 | 0/34 · 0/33 · 0/34 | 29/34 · 29/34 · 29/34 |
| `mars_colony_outpost` | 3 | >6 | >6 | 0/39 · 0/39 · 0/39 | 35/39 · 35/39 · 35/39 |
| `medieval_hamlet` | 2 | >6 | >6 | 0/63 · 61/63 · 0/63 | 61/63 · 61/63 · 61/63 |
| `mercury_solar_observatory` | 2 | >6 | >6 | 0/16 · 0/16 · 0/16 | 22/23 · 22/23 · 22/23 |
| `oil_refinery_complex` | 2 | >6 | 1 | 0/43 · 43/43 · 16/33 | 43/43 · 43/43 · 43/43 |
| `outer_planets_sanctuary` | 2 | 2 | 1 | 0/18 · 18/18 · 0/18 | 18/18 · 18/18 · 18/18 |
| `p19_genesis_safari_lodge` | 2 | 3 | 1 | 0/29 · 0/29 · 0/29 | 29/29 · 29/29 · 29/29 |
| `p19_genesis_valley_reserve` | 4 | 4 | 1 | 0/21 · 21/21 · 0/21 | 21/21 · 21/21 · 21/21 |
| `p19_helios_thermal_plant` | 4 | 4 | 1 | 0/8 · 0/8 · 0/8 | 8/8 · 8/8 · 8/8 |
| `p19_helios_wind_ridge` | 5 | 4 | 1 | 0/11 · 11/11 · 0/11 | 11/11 · 11/11 · 11/11 |
| `p19_industry_recycling_yard` | 3 | 3 | 1 | 0/17 · 17/17 · 0/17 | 17/17 · 17/17 · 17/17 |
| `p19_link_industrial` | 4 | 3 | 1 | 4/4 · 4/4 · 0/4 | 4/4 · 4/4 · 4/4 |
| `p19_link_science` | 4 | 4 | 1 | 0/2 · 0/2 · 0/2 | 2/2 · 2/2 · 2/2 |
| `p19_nexus_automation_foundry` | 4 | 4 | 1 | 0/15 · 0/15 · 0/15 | 15/15 · 15/15 · 15/15 |
| `p19_small_genesis_hide` | 3 | 3 | 1 | 0/3 · 0/3 · 0/3 | 3/3 · 3/3 · 3/3 |
| `p19_small_radio_hut` | 2 | 2 | 1 | 0/3 · 0/3 · 0/3 | 3/3 · 3/3 · 3/3 |
| `p19_small_ranger_post` | 2 | 3 | 1 | 0/3 · 0/3 · 0/3 | 3/3 · 3/3 · 3/3 |
| `p19_small_trail_shelter` | 2 | 2 | 1 | 0/3 · 0/3 · 0/3 | 3/3 · 3/3 · 3/3 |
| `p19_space_mercury_crawler` | 4 | 3 | 1 | 0/11 · 11/11 · 0/11 | 11/11 · 11/11 · 11/11 |
| `p19_space_titan_extractor` | 5 | 5 | 1 | 0/11 · 11/11 · 0/11 | 11/11 · 11/11 · 11/11 |
| `p19_survey_camp` | 2 | 3 | 1 | 0/2 · 0/2 · 0/2 | 2/2 · 2/2 · 2/2 |
| `p19_terra_alpine_village` | 6 | >6 | >6 | 0/50 · 46/50 · 0/50 | 46/50 · 46/50 · 46/50 |
| `p19_terra_roadside_stop` | 4 | 4 | 1 | 0/12 · 0/12 · 0/12 | 12/12 · 12/12 · 12/12 |
| `p19_terra_rural_airfield` | 4 | 4 | 1 | 0/19 · 0/19 · 0/19 | 19/19 · 19/19 · 19/19 |
| `p19_terra_university` | 4 | 4 | 1 | 0/84 · 0/84 · 0/84 | 84/84 · 84/84 · 84/84 |
| `rail_depot` | 2 | 3 | 3 | 0/54 · 52/54 · 0/54 | 52/54 · 52/54 · 52/54 |
| `terrestrial_launch_center` | 2 | 2 | 1 | 0/23 · 23/23 · 0/23 | 23/23 · 23/23 · 23/23 |

Onde o degrau depois continua acima de 1 (`abandoned_data_center`, `mars_biosphere`, `mars_colony_outpost`, `medieval_hamlet`, `p19_terra_alpine_village`, `rail_depot`), as portas são alcançadas e o que falta são barris empilhados, em prateleira ou no sótão. O mesmo vale para o único alvo que falta em `mercury_solar_observatory`.

## Mesmo risco, sem correção

O corte perderia água, escavação, canal, cratera ou piso exposto. Precisam de mudança de desenho.

| Peça | Por que o corte não serve | Simulação: plano · inclinado · acidentado |
|---|---|---|
| `genesis_aviary_dome` | tanque de 2 blocos | 0/14 · 0/14 · 0/14 |
| `genesis_digsite_lab` | escavação | 0/41 · 40/41 · 40/41 |
| `lunar_crashed_probe` | cratera | 22/28 · 22/28 · 22/28 |
| `p19_desert_oasis` | lagoa | 0/12 · 12/12 · 0/12 |
| `p19_industry_oil_rail_terminal` | concreto aparente sob o piso | 0/22 · 22/22 · 0/22 |
| `p19_link_rural` | canal | 0/5 · 0/5 · 0/5 |
| `p19_space_lunar_heritage` | depressões no solo lunar | 0/7 · 7/7 · 0/7 |
| `p19_space_mars_spaceport` | basalto aparente sob o piso | 0/23 · 13/23 · 0/23 |
| `p19_space_phobos_outpost` | rocha aparente sob o piso | 0/4 · 4/4 · 0/4 |

Também têm água ou rocha sob o piso, mas a simulação alcança tudo: `genesis_aquatic_lagoon`, `p19_link_genesis`, `p19_space_io_forge`. `p19_link_coast` usa o mesmo canal e não foi simulada.

Fora do escopo ou sem critério a pé: construções em mar e costa, as ilhas flutuantes (`p19_aether_sky_observatory`, `p19_end_outpost`), a estação de metrô (subterrânea), e hospital, shopping, esportes, metrô, quartel e subúrbio (Dev Minecraft 3).

## Prévias (terreno plano, antes e depois)

![Posto meteorológico](acesso/p19_terra_weather_station.png)

![Fábrica automotiva](acesso/automotive_factory.png)

![Obra de água](acesso/p19_small_water_works.png)

## Reproduzir

```bash
python tools/previa_acesso.py automotive_factory --antes ae263e0      # precisa de numpy
python tools/previa_acesso.py automotive_factory --antes ae263e0 --previa saida  # e Pillow
```

Depois de mexer nos geradores: `structures_p19.make`, `f19/regions.py` (ligações), `generate_structures.py --only`, `apply_structure_progression.py`, `apply_loot_progression.py`, `f19/spacing.py --write`. O `--only` reordena tabelas de loot: descartar as mudanças em `loot_table/`.

## Teste na nuvem

Com o servidor 0.9.1 instalado em `/root/t/srv-091` como no teste de integração, copiando o `kubejs/` desta branch:

```bash
git fetch origin && git checkout terreno/acesso && git checkout origin/claude/teste-integracao -- tests/integracao
rm -rf /root/t/srv-091/kubejs && cp -r pack/kubejs /root/t/srv-091/kubejs
python3 tests/integracao/roteiros/fase345.py
```

## Pendências e avisos

- Sem servidor nem jogo. O relevo é sintético e o simulador não trata cavernas, água corrente nem vegetação.
- `structures_p19/check.py` reprova 35 moldes por `barrels/*` e tampas. São os mesmos erros da base `ae263e0`, só com a altura deslocada.
- `f19/regions.py` para em `compile_records` (`p19_aether_sky_observatory`), falha já existente; por isso só as duas ligações foram regeradas.
- `dev3/cidades` mexe em `generate_structures.py`, `f19/catalog.py`, `manifest.json` e `spacing.json`. No merge, regerar esses dois JSON.
