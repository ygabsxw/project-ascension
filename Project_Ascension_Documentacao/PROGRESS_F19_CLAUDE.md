# Fase 19 · Claude (19.1, 19.2, 19.3, 19.4, 19.6 e 19.8)

Branch `fase19-structures`, a partir de 18a4fb5, com `fase19-integracao` (6755e9b) mesclada. Regras e comandos em `tools/structures_p19/README.md`. Para retomar: leia "Próxima ação", depois `git log`, depois `dist/p19/LOTE_*.md` (lotes prontos das frentes, só locais).

## Próxima ação

As seis bases espaciais antigas ganharam forma própria no branch `bases-espaciais` (seção "Bases espaciais com forma própria"). Falta o teste em jogo delas.

Produção encerrada às 03:40 de 30/12. Todas as metas da FASE_19.md estão na faixa e nada ficou sem revisão. Branch com `fase19-integracao` c79a1bc mesclada.

Falta: (1) o integrador registrar as seis naturais do ponto 7; (2) teste no servidor, lista em "Pendente em jogo"; (3) corrigir aqui as peças que falharem lá. A fase só fecha depois do teste em jogo.

Para corrigir uma peça: edite o módulo dela em `tools/structures_p19`, rode `make.py <slug>`, `shots.py <slug>` e `check.py <slug>`. Os scripts de `dist/p19` (`lote.py`, `prancha.py`) são só locais.

## Conferência final (03:33 a 03:40)

| Checagem | Resultado |
|---|---|
| `check.py` em todos os modelos | 196 de 196 aprovados (69 naturais, 50 subpeças, 77 plantas), 0 erro |
| `real.py` contra o registro exportado do servidor | 196 fichas, 0 divergência |
| Referências de pool, loot e modelo | 0 sem arquivo |
| Portas, camas e blocos de duas metades | 0 órfã |
| `registration()` da integração | 74 naturais aceitas (69 desta frente e 5 `p19_link_*`), 0 diferença nas já registradas |
| Fotos | todas vistas; 119 modelos regravados depois da foto foram refotografados às 03:53 e a vista externa é a mesma que foi aprovada. Os cortes internos desses só foram comparados onde o enquadramento era igual (77 das 125 fotos) |

## 19.1 · Vistoria do acervo (30/12/2026)

Fotografados 54 tipos naturais e 59 plantas no visualizador (`shots.py --legacy mundo|plantas`, pranchas em `dist/p19/acervo_*.jpg`).

| Situação | Peças | Decisão |
|---|---|---|
| Boas por fora, manter | field_lab, aeronautics_hangar, rail_depot, abandoned_port, ocean_platform, genesis_digsite_lab, lunar_crashed_probe, residential_suburb, abandoned_nuclear_plant, hydroelectric_dam, cargo_shipwreck, coastal_lighthouse_drydock, genesis_visitor_center, genesis_aviary_dome | Só recebem ligação e identidade |
| Mesmo prédio repetido | lunar_mining_colony, venus_atmospheric_lab, mercury_solar_observatory, glacio_cryo_outpost, mars_biosphere, orbital_derelict (o mesmo bloco de três andares com cúpula e tanques) | Trocadas em 30/12 por 13 modelos de forma própria (seção "Bases espaciais com forma própria") |
| Caixas simples | orbital_relay_satellite, orbital_shipyard_berth, orbital_fuel_refinery, asteroid_mining_rig, deep_space_observatory, lunar_emergency_bunker | Idem |
| Pouca leitura | crashed_submarine (casco cinza em degraus), genesis_aquatic_lagoon (tanque sem ambiente), abandoned_data_center (dois blocos iguais) | Alternativas novas em mar e Genesis |
| Plantas em caixa | space_cargo_ship, mining_vessel, passenger_shuttle, módulos habitat, research, power e docking, orbital_station, comm_satellite, logistics_warehouse, research_lab, modular_factory, aquarium | Versões novas com prefixo `p19_`, sem apagar as antigas |
| Veículos só casco | offroad_truck, prop_plane, cargo_boat, exploration_submarine | Versões novas com cabine e componentes |

A vistoria foi externa; interiores antigos seguem cobertos só por `audit_structures.py`.

Lacunas: Aether Institute e Ascension Directorate sem sede, biomas frios quase vazios, Nether e End sem peça própria, nenhum helicóptero, locomotiva ou nave com forma própria.

## Bases espaciais com forma própria (30/12/2026)

Branch `bases-espaciais`, a partir de bb4c325. Mesmos IDs, conjuntos, salts, espaçamento, biomas, eras, loot e quantidade de baús. Só mudam os moldes, os seis pools e o manifesto.

| Construção | Modelos novos | Antes (X×Y×Z, altura ocupada) | Depois |
|---|---|---|---|
| `lunar_mining_colony` | `_f19a` escavadeira de roda de caçambas; `_f19b` catapulta eletromagnética; `_f19c` pórtico e fornos de sinterização | 59×30×49 (21/18/16) | 59×30×59 (29/30/30) |
| `venus_atmospheric_lab` | `_f19a` balão ancorado; `_f19b` dirigível no mastro | 59×30×49 (27/27) | 59×30×59 (30/30) |
| `mercury_solar_observatory` | `_f19a` telescópio solar inclinado; `_f19b` coronógrafo em meia-lua | 59×30×49 (22/22) | 59×30×59 (30/30) |
| `glacio_cryo_outpost` | `_f19a` comboio sobre pernas; `_f19b` cristal de três braços | 59×30×49 (23/23) | 59×30×59 (28/27) |
| `mars_biosphere` | `_f19a` pirâmide de vidro; `_f19b` estufa na encosta | 59×30×49 (23/23) | 59×30×59 (30/30) |
| `orbital_derelict` | `orbital_derelict_station_f19` libélula; `orbital_derelict_freighter_f19` casco duplo | 75×31×55 (20/31) | 75×31×75 (31) e 75×31×49 (31) |

- Mundos antigos: os 13 `.nbt` antigos saíram dos pools, mas continuam no pack sem alteração (`legacy_templates` no manifesto, exigidos por `audit_structures.py`). Uma construção gerada pela metade termina com o molde antigo. **Não apague esses arquivos.**
- Alcance do espaçamento igual (29 na superfície, 37 em órbita): X não mudou e Z cabe no mesmo raio. O encaixe `ascension:centro` continua no centro, em Y=0 no chão e Y=10 em órbita.
- Código: `tools/structures_p19/bases.py` (limites, montagem, conferidor) e um `bases_<lugar>.py` por família. `structures_p12/space.py` só declara as fichas.
- Para corrigir: edite o módulo, rode `python tools/structures_p19/bases.py <nome> --shots`, depois `python tools/generate_structures.py --only <id>` e `python tools/structures_p19/bases.py <nome> --pack`.
- Avisos aceitos: topos sem acesso a pé na roda e no pórtico da Lua e em copas de árvore de Marte (a).

| Conferência (30/12, refeita à tarde após a revisão) | Resultado |
|---|---|
| `bases.py --pack` | 13 de 13 com a lista de portas; sem ela, 4 de 32 baús acessíveis |
| `check.py` | 196 de 196 com a lista de portas |
| `real.py` (inclui os 13 `_f19`) | 209 modelos, 0 divergência |
| `catalog.py` e `spacing.py` | aceitos, 621 registros sem mudança |
| `audit_structures.py` completo (4 partes) | 0 erro |
| `audit_progression.py` e `tests/release.py` | aprovados |
| Referências contra bb4c325 | 0 arquivo removido; 444 `.nbt` idênticos; 325 referências de pool, 0 sem arquivo |

- `block_states.py` ganhou `SERVER_PROPS`: propriedades que o registro exportado do servidor tem e os JARs omitem. Só vale para os blocos listados.
- `generate_structures.py` completo leva uns 7 minutos e deixa o espaçamento de construções da Terra num estado intermediário. Rode `python tools/f19/spacing.py --write` em seguida; com isso a árvore volta idêntica à gravada. Com `--only <id>` isso não acontece.

### Correções após a revisão (30/12, tarde)

- **Cargueiro:** os contêineres eram 3.109 `create:item_vault`. Agora são cascas ocas de `dndecor:<cor>_sheet_metal`, bloco estático, com 20 cofres no total (o modelo antigo tinha 570). As outras 12 bases novas não têm cofre. Silhueta igual.
- **Portas de ferro:** `mcwdoors:metal_*`, `minecraft:iron_door` e `jurassicreborn:security_door` não abrem na mão. `structures_p12/portas.py` trata porta de ferro fechada e sem acionador como parede. A exceção é o ID que estiver em `pack/kubejs/config/ascension_portas.json`, lista que o script de KubeJS também lê. O dono do arquivo é o Dev Minecraft. `ASCENSION_PORTAS=<caminho>` testa outra lista. **Sem esse arquivo, `bases.py --pack` e `check.py` reprovam de propósito.** Nenhuma porta foi trocada.
- **`real.py`:** divergência agora devolve código 1, e o registro anterior à poda é recusado. `--registro PASTA` lê os `f19_*.json` de outra pasta. Referência atual: 56.124 blocos.
- **`structures_p12/percurso.py`:** percurso mais rígido até os baús (linha de visão, queda máxima de 12, terreno fora do molde, peças montadas em três sementes). `python tools/structures_p12/percurso.py [filtro]`; sem filtro, uns 10 minutos.

Percurso rígido nas 13 bases e nas 74 `p19_` naturais, sem a lista: 314 baús, 111 fechados só por porta de ferro e 10 por outro motivo. Nas 13 bases, nenhum por outro motivo.

Dois defeitos da fase 19 corrigidos em seguida (molde gerado por `make.py` e depois `centralizar()` de `tools/f19/spacing.py`, porque `make.py` sozinho apaga o encaixe `ascension:centro`):

| Construção | Correção | Blocos |
|---|---|---|
| `p19_directorate_site_zero` | O entulho fechava o topo da escada. Vão livre em x 13–14, y 29–31, z 13–17; o resto do entulho ficou. 10 de 10 baús com rota | 30 viraram ar |
| `p19_city_steel_mill` | A escada cobria a porta do vestiário em (65,7,46). A mesma porta passou para (65,7,48), no lugar de um armário. 4 de 4 baús com rota | 6 |

### Entradas das construções antigas (branch `entradas-antigas`, para a atualização seguinte)

`tools/structures_p12/entradas.py` acerta o molde já pronto, no fim do gerador. Mexer nos construtores reembaralha os sorteios (testado: 96 blocos mudaram na doca por causa de uma corrente). Depois de `generate_structures.py --only`, restaure `pack/structures/spacing.json`: o modo parcial regrava só a métrica `perda`.

| Molde | Entrada ou acerto | Blocos |
|---|---|---|
| `asteroid_mining_rig` | porta em (8,11,10), lado oeste, patamar x 5–7, z 9–11 | 16 |
| `deep_space_observatory` | porta em (9,5,19), lado sul, patamar x 8–10, z 20–22 | 16 |
| `orbital_relay_satellite` | porta em (11,4,6), lado norte, patamar x 10–12, z 3–5 | 16 |
| `orbital_shipyard_berth` | porta em (9,6,12), no fim da passarela | 7 |
| `coastal_lighthouse_drydock_b` | sai a corrente de (9,12,23) | 1 |
| `city_dt_gallery` | sai a lixeira de (10,5,5) | 1 |

Degrau de 1 bloco para baixo na borda do terreno (assentamento do `JigsawPlacement`, sem adaptação de terreno), **nada mudado**: `deep_mining_shaft`, `industrial_bunker`, `p19_aether_rift_observatory`, `p19_directorate_site_zero`, `p19_end_containment`, `p19_genesis_secret_bunker`, `p19_helios_collider`, `p19_industry_quarry`, `p19_nexus_archive_library`, `p19_polar_seed_vault`, `p19_space_europa_drill`, `p19_space_glacio_shaft`, `p19_space_lunar_farside`, `p19_space_mars_ice_mine`, `p19_space_venus_vault`. Nenhum baú perde a rota por isso. Com `beard_thin` o desnível depende do relevo e não sai do molde.

## Base comum

- `registry.py`: índice local de 40.834 blocos, 56.276 itens, 394 biomas e 78 dimensões, com o nível de evidência de cada bloco (servidor, vanilla ou jar). Fora do índice: IDs que o servidor já negou e os `UNREGISTERED` de `tools/registry_index.py`.
- `base.py`: ficha, pool, loot e estado validado em um só decorador. Paletas das oito organizações conforme NARRATIVE.md.
- `check.py`: contrato, blocos proibidos, apoio, portas e camas inteiras, partes soltas, caminho até os baús, montagem jigsaw em três sementes. ERRO bloqueia; aviso pede olhar.
- `dist/p19/PAUSA`: enquanto existir, `shots.py` recusa rodar (servidor de teste de outro Dev no ar).
- `shots.py`: fotos no visualizador real, um processo pesado por vez, prioridade baixa.

Registro real (30/12): os arquivos exportados pelo servidor (82.360 blocos) foram copiados para `dist/p19/real` e viraram o índice (`real.py --adopt`). Cada bloco, propriedade, item de loot e bioma das peças é comparado com ele por `real.py`. Na primeira comparação, 107 modelos tinham só dois blocos inexistentes, já em troca: `bellsandwhistles:sliding_metro_door` e `createaddition:accumulator`.

## Decisões

- As instalações foram esvaziadas e arrumadas antes da partida (LORE.md): máquinas desligadas, portas destrancadas, desgaste só de tempo. Títulos e fichas sem revelação da história.
- Sem placas nem estandartes nos NBT (o contrato não aceita). A sinalização entra por `identity_p18.py`.
- Veículos são plantas estáticas. O manual de cada um lista a montagem; nada é declarado operado.

## Pontos para o integrador

1. `tools/f19/catalog.py --write` registra as peças novas. Rode só na integração; aqui existe apenas a prévia em `dist/p19/registro`.
2. Nether: resolvido pelo modo `fixed` da integração; `p19_nether_geothermal` e `p19_nether_basalt_relay` já são aceitas por `registration()`.
3. `tools/structures_p12/identity_p18.py`: incluir os slugs `p19_` em `OWNER`, pela organização de cada ficha.
4. Visualizador: `farmersdelight:canvas_rug` aparece como cubo cheio; no modelo do JAR ele é fino.
5. Feito na integração (a8cfb7b): `coast` e `seabed` gravam `ignore_waterlogging`.
6. Feito na integração (a8cfb7b): piso a 10 blocos ou mais da base sai com `terrain_adaptation: none`. Falta ver no terreno.
7. Naturais ainda sem registro global (6): `p19_industry_recycling_yard`, `p19_city_sports_ground`, `p19_nexus_archive_library`, `p19_sea_abyssal_ruins`, `p19_sea_passenger_ferry` e `p19_helios_thermal_plant`. Falta rodar `catalog.py --write`.
8. Jurassic Reborn 1.4.2: `cleaning_station`, `dna_extractor`, `dna_sequencer`, `dna_synthesizer`, `embryonic_machine` e `embryo_calcification_machine` parecem só kits sem função (leitura do JAR). As peças novas usam a linha atual, de `fossil_cleaner` a `incubator`. Conferir quests e receitas que citem as antigas.

9. Biomas: a planície já estava cheia. As naturais novas evitam `minecraft:plains`, `minecraft:savanna`, `biomesoplenty:grassland`, `biomesoplenty:pasture` e `regions_unexplored:prairie`. Ainda usam algum deles: `p19_terra_rural_airfield` e `p19_genesis_safari_lodge`.

## Cobertura

Comando: `python tools/structures_p19/coverage.py` (conta só o que está no Git). Situação final:

| Categoria | Meta | Antes | Fase 19 | Total | Situação |
|---|---:|---:|---:|---:|---|
| Casas e edifícios | 15–25 | 12 | 4 | 16 | na faixa |
| Fábricas e galpões | 15–20 | 12 | 4 | 16 | na faixa |
| Veículos terrestres | 10–15 | 1 | 9 | 10 | na faixa |
| Aviões e helicópteros | 10–15 | 2 | 8 | 10 | na faixa |
| Navios e submarinos | 10–15 | 4 | 7 | 11 | na faixa |
| Trens e vagões | 10–15 | 1 | 11 | 12 | na faixa |
| Genesis | 10–15 | 3 | 7 | 10 | na faixa |
| Foguetes e naves | 10–20 | 7 | 7 | 14 | na faixa |
| Estações espaciais | 10–15 | 7 | 7 | 14 | na faixa |
| Energia | 10–15 | 2 | 9 | 11 | na faixa |
| Laboratórios | 5–10 | 4 | 3 | 7 | na faixa |
| Vias, pista e cais (sem meta) | — | 1 | 4 | 5 | — |
| **Tipos naturais** | 80–120 | | | 123 | na faixa (117 registrados, 6 aguardam registro) |
| **Templates naturais** | 300–500 | | | 308 | na faixa (arquivos NBT de mundo) |
| **Plantas** | 115–180 | | | 136 | na faixa (56 antigas, 80 da fase 19) |

## Lotes

| Lote | Peças | Validação | Commit |
|---|---|---|---|
| 0 | p19_survey_camp (posto de topografia, 25×15×23, Era I) | check sem erro nem aviso, foto revista | este |
| 1 | `p19_space_europa_drill` (Estação subglacial de Europa, era 8); `p19_space_lunar_heritage` (Sítio do primeiro pouso, era 7); `p19_space_orbit_ring` (Colônia orbital em anel, era 9); `p19_space_plan_heavy_lifter` (Foguete pesado de dois estágios, era 7); `p19_space_plan_crew_shuttle` (Ônibus espacial tripulado, era 7); `p19_space_plan_station_core` (Núcleo de estação, era 8); `p19_space_plan_station_habitat` (Módulo inflável de habitação, era 8) | check sem erro, registro real, foto revista | espaço, primeira amostra |
| 2 | `p19_space_titan_extractor` (Extrator de metano de Titã, era 8); `p19_space_lunar_farside` (Radiobservatório da face oculta, era 7); `p19_space_mars_spaceport` (Porto espacial de Marte, era 8); `p19_space_mars_ice_mine` (Mina de gelo polar, era 8); `p19_space_plan_lander` (Módulo de pouso Pioneiro, era 6); `p19_space_plan_station_lab` (Módulo de laboratório, era 8); `p19_space_plan_station_greenhouse` (Módulo de estufa, era 8); `p19_space_plan_station_truss` (Treliça solar da estação, era 8) | check sem erro, registro real, foto revista | espaço, Titã, Lua, porto de Marte e módulos |
| 3 | `p19_vehicle_dump_truck` (Caminhão fora de estrada, era 6); `p19_vehicle_tanker_truck` (Caminhão-tanque, era 5); `p19_vehicle_container_ship` (Porta-contêineres, era 6); `p19_vehicle_tugboat` (Rebocador de porto, era 5); `p19_vehicle_steam_locomotive` (Locomotiva a vapor 2-4-0, era 4); `p19_vehicle_metro_unit` (Unidade de metrô, era 6) | check sem erro, registro real, foto revista | veículos, primeiro lote |
| 4 | `p19_sea_icebreaker` (Quebra-gelo preso na banquisa, era 4); `p19_sea_abyssal_lab` (Laboratório abissal modular, era 6) | check sem erro, registro real, foto revista | mar, quebra-gelo e laboratório abissal |
| 5 | `p19_vehicle_cargo_plane` (Cargueiro quadrimotor, era 7); `p19_vehicle_heavy_helicopter` (Helicóptero pesado, era 7); `p19_plan_wind_farm` (Parque eólico de três torres, era 4); `p19_plan_nuclear_island` (Ilha nuclear, era 8) | check sem erro, registro real, foto revista | aeronaves e energia |
| 6 | `p19_directorate_site_zero` (Sítio Zero, era 9); `p19_polar_seed_vault` (Silo polar de sementes, era 5) | check sem erro, registro real, foto revista | Sítio Zero e cofre polar |
| 7 | `p19_aether_rift_observatory` (Observatório Arcano da Fenda, era 5); `p19_vehicle_fishing_trawler` (Traineira de pesca, era 4); `p19_vehicle_research_ship` (Navio de pesquisa oceânica, era 6); `p19_vehicle_sailboat` (Veleiro de cruzeiro, era 2) | check sem erro, registro real, foto revista | Observatório Arcano e barcos |
| 8 | `p19_aether_sky_observatory` (Observatório das Ilhas, era 5); `p19_end_containment` (Santuário do Anel Aberto, era 8); `p19_nether_geothermal` (Posto geotérmico Fornalha Baixa, era 4); `p19_genesis_coast_labs` (Laboratórios costeiros Genesis, era 6); `p19_sea_nodule_mine` (Mina de nódulos, era 5) | check sem erro, registro real, foto revista | Nether, End, céu do Aether, nódulos e biologia marinha |
| 9 | `p19_vehicle_box_truck` (Caminhão baú, era 4); `p19_vehicle_bus` (Ônibus rodoviário, era 4); `p19_vehicle_cargo_submarine` (Submarino cargueiro, era 7); `p19_vehicle_crane_truck` (Caminhão guindaste, era 6); `p19_vehicle_diesel_locomotive` (Locomotiva diesel de linha, era 6); `p19_vehicle_micro_submersible` (Submersível de observação, era 5); `p19_vehicle_mobile_lab` (Laboratório móvel, era 5); `p19_vehicle_pickup` (Picape de serviço, era 4); `p19_vehicle_safari_jeep` (Jipe de safári, era 4); `p19_vehicle_scout_car` (Carro batedor, era 3); `p19_genesis_safari_lodge` (Hospedaria Safári Genesis, era 5) | check sem erro, registro real, foto revista | carros, caminhões, submarinos e hospedagem de safári |
| 10 | `p19_space_io_forge` (Posto geotérmico de Io, era 8); `p19_space_orbit_debris` (Destroços do cargueiro Rota 9, era 7); `p19_space_orbit_solar_array` (Usina solar orbital Hélio-2, era 7); `p19_space_phobos_outpost` (Garimpo ancorado de Fobos, era 8); `p19_space_plan_launch_pad` (Plataforma de lançamento terrestre, era 6); `p19_space_plan_mining_tug` (Rebocador minerador Cinzel, era 8); `p19_space_plan_orbital_freighter` (Cargueiro orbital de espinha, era 8); `p19_space_plan_orbital_shipyard` (Estaleiro orbital, era 9); `p19_space_plan_planet_base` (Base planetária pressurizada, era 7); `p19_space_plan_weather_satellite` (Satélite meteorológico, era 6) | check sem erro, registro real, foto revista | espaço completo: Io, Fobos, órbita, naves e base |
| 11 | `p19_terra_deep_dish` (Radiotelescópio Cume Branco, era 5); `p19_nexus_automation_foundry` (Fundição de automação Nexus, era 5); `p19_genesis_plan_vet_center` (Centro veterinário Genesis, era 5) | check sem erro, registro real, foto revista | antena, fundição Nexus e centro veterinário |
| 12 | `p19_helios_collider` (Colisor Hélios, era 6); `p19_helios_ring` (Anel do colisor, era 6); `p19_helios_injector` (Injetor linear, era 6); `p19_sea_tanker_wreck` (Petroleiro partido, era 4); `p19_genesis_plan_incubation` (Centro de incubação Genesis, era 5); `p19_plan_battery_bank` (Banco de baterias, era 7); `p19_plan_diesel_powerhouse` (Casa de motores diesel, era 6); `p19_plan_geothermal` (Usina geotérmica, era 6); `p19_plan_solar_field` (Campo solar com seguidores, era 6); `p19_plan_steam_turbine_hall` (Salão de máquinas a vapor, era 5) | check sem erro, registro real, foto revista | colisor Helios, petroleiro, incubação e cinco usinas |
| 13 | `p19_helios_wind_ridge` (Usina de crista Helios, era 4); `p19_industry_oil_rail_terminal` (Terminal ferroviário de combustíveis, era 4); `p19_industry_quarry` (Pedreira escalonada, era 3); `p19_terra_rural_airfield` (Aeródromo rural, era 4); `p19_terra_alpine_village` (Vila alpina, era 3); `p19_terra_alpine_village_b` (Vila alpina, planta B, era 3); `p19_sea_shipyard` (Estaleiro da carreira única, era 4); `p19_genesis_plan_marine_lagoon` (Laguna marinha Genesis, era 6); `p19_genesis_plan_paddock_module` (Módulo de cerca de recinto Genesis, era 5); `p19_genesis_plan_safari_gate` (Portão de safári com eclusa Genesis, era 5) | check sem erro, registro real, foto revista | aeródromo, pedreira, terminal de óleo, crista eólica, vila alpina, estaleiro e recintos Genesis |
| 14 | `p19_plan_hydro_turbine` (Hidrelétrica em arco, era 5); `p19_vehicle_scout_airship` (Dirigível de reconhecimento, era 5); `p19_vehicle_flat_wagon` (Vagão prancha, era 4); `p19_vehicle_hopper_wagon` (Vagão tremonha, era 5); `p19_vehicle_passenger_car` (Carro de passageiros, era 4); `p19_vehicle_shunter` (Locomotiva manobreira, era 5); `p19_vehicle_tank_wagon` (Vagão-tanque, era 5); `p19_vehicle_bush_plane` (Avião de mato, era 4); `p19_vehicle_utility_helicopter` (Helicóptero utilitário, era 5) | check sem erro, registro real, foto revista | trens, aeronaves leves e hidrelétrica |
| 15 | `p19_vehicle_biplane` (Biplano de acrobacia, era 3); `p19_vehicle_seaplane` (Hidroavião bimotor, era 5); `p19_vehicle_vtol_transport` (Transporte VTOL, era 8) | check sem erro, registro real, foto revista | biplano, hidroavião e transporte VTOL |
| 16 | `p19_terra_university` (Campus universitário, era 4); `p19_university_labs` (Laboratórios do campus, era 4); `p19_university_hall` (Auditório do campus, era 4); `p19_university_housing` (Moradia estudantil, era 4); `p19_terra_weather_station` (Posto meteorológico Vento Norte, era 3); `p19_sea_marina` (Marina do Clube Náutico, era 3); `p19_sea_reef_station` (Posto do recife, era 3); `p19_genesis_plan_feeding_station` (Estação de alimentação Genesis, era 5); `p19_vehicle_railcar` (Automotriz aerodinâmica, era 5); `p19_vehicle_sleeper_car` (Carro-leito, era 5) | check sem erro, registro real, foto revista | universidade, estação meteorológica, marina, estação de recife e trens |
| 17 | `p19_genesis_valley_reserve` (Reserva do vale Genesis, era 5); `p19_genesis_secret_bunker` (Bunker de genética Genesis, era 7); `p19_sea_dome_settlement` (Assentamento das cúpulas, era 6); `p19_genesis_plan_hatchery_dome` (Cúpula aviário e berçário Genesis, era 6); `p19_terra_roadside_stop` (Parada Quilômetro Zero, era 3); `p19_vehicle_snowplow` (Carro limpa-neve, era 4) | check sem erro, registro real, foto revista | reserva do vale, bunker, cúpulas submersas, berçário, parada de estrada e limpa-neve |
| 18 | `p19_city_steel_mill` (Siderúrgica Pedra Rubra, era 4); `p19_city_rail_viaduct` (Viaduto do Vale Fundo, era 3); `p19_city_viaduct_station` (Estação Vale Fundo, era 3); `p19_city_viaduct_signal` (Casa do sinaleiro, era 3); `p19_fab_battery_plant` (Montadora de baterias Célula, era 5); `p19_fab_glassworks` (Vidraria do Cone, era 4); `p19_fab_sawmill` (Serraria de três lâminas, era 4); `p19_lab_climate_house` (Casa de climas, era 4); `p19_lab_materials` (Laboratório de ensaio de materiais, era 4) | check sem erro, registro real, foto revista | siderúrgica, viaduto ferroviário, três fábricas e dois laboratórios |
| 19 | `p19_home_cliff` (Casa em balanço na encosta, era 5); `p19_home_courtyard` (Casa-pátio de barro, era 2); `p19_home_lake` (Palafita do lago, era 2); `p19_nether_basalt_relay` (Relé da Travessia de Basalto, era 5); `p19_end_outpost` (Posto Avançado Haste Pálida, era 8); `p19_desert_oasis` (Oásis de Pesquisa Hídrica, era 4) | check sem erro, registro real, foto revista | três casas, relé do Nether, posto do End e oásis |
| 20 | `p19_city_mangrove_clinic` (Posto do Mangue, era 3); `p19_city_rescue_hq` (Quartel Alvorada, era 4) | check sem erro, registro real, foto revista | clínica no mangue e base de resgate |
| 21 | `p19_space_venus_vault` (Casa-forte de Vênus, era 8); `p19_space_mercury_crawler` (Usina Terminador, era 8); `p19_space_glacio_shaft` (Poço Aurora Branca, era 9) | check sem erro, registro real, foto revista | Vênus, Mercúrio e Glacio com forma própria |
| 22 | `p19_small_ranger_post` (Posto de guarda-florestal: cabana, era 3); `p19_small_ranger_post_b` (Posto de guarda-florestal: torre de vigia, era 3); `p19_small_ranger_post_c` (Posto de guarda-florestal: abrigo semienterrado, era 3); `p19_small_radio_hut` (Posto de rádio: repetidora, era 4); `p19_small_radio_hut_b` (Posto de rádio: cabana com mastro, era 4); `p19_small_radio_hut_c` (Posto de rádio: bunker com antena, era 4); `p19_small_water_works` (Obra de água: caixa-d'água, era 3); `p19_small_water_works_b` (Obra de água: poço com bomba, era 3); `p19_small_water_works_c` (Obra de água: casa de filtros, era 3); `p19_small_trail_shelter` (Abrigo de trilha: iglu técnico, era 4); `p19_small_trail_shelter_b` (Abrigo de trilha: contêineres cruzados, era 4); `p19_small_trail_shelter_c` (Abrigo de trilha: refúgio triangular, era 4); `p19_small_prospect_mine` (Lavra de prospecção: boca de mina, era 3); `p19_small_prospect_mine_b` (Lavra de prospecção: silo e esteira, era 3); `p19_small_prospect_mine_c` (Lavra de prospecção: acampamento de sondagem, era 3) | check sem erro, registro real, foto revista | pequenas de terra em três versões |
| 23 | `p19_small_fishing_pier` (Píer de pesca, era 1); `p19_small_fishing_pier_b` (Rampa de pesca, era 1); `p19_small_fishing_pier_c` (Plataforma da rede, era 1); `p19_small_sea_marker` (Boia-laboratório, era 3); `p19_small_sea_marker_b` (Farolete de estacas, era 3); `p19_small_sea_marker_c` (Balsa de medição, era 3); `p19_small_diver_cache` (Sino de mergulho, era 3); `p19_small_diver_cache_b` (Contêineres afundados, era 3); `p19_small_diver_cache_c` (Minissubmersível encalhado, era 3); `p19_small_genesis_hide` (Esconderijo de observação, era 4); `p19_small_genesis_hide_b` (Torre de armadilha fotográfica, era 4); `p19_small_genesis_hide_c` (Posto de amostras, era 4) | check sem erro, registro real, foto revista | pequenas de mar e Genesis em três versões |
| 24 | `p19_small_downed_aircraft` (Aeronave pousada de emergência, era 3); `p19_small_downed_aircraft_b` (Helicóptero na clareira, era 3); `p19_small_downed_aircraft_c` (Planador preso nas árvores, era 3); `p19_small_stranded_convoy` (Comboio parado, era 4); `p19_small_stranded_convoy_b` (Jipes e acampamento, era 4); `p19_small_stranded_convoy_c` (Carreta-tanque tombada, era 4); `p19_small_rail_halt` (Parada de ramal, era 3); `p19_small_rail_halt_b` (Desvio com vagão abandonado, era 3); `p19_small_rail_halt_c` (Caixa-d'água de linha, era 3) | check sem erro, registro real, foto revista | achados com veículos em três versões |
| 25 | `p19_industry_recycling_yard` (Pátio de Reciclagem Volta, era 4); `p19_sea_abyssal_ruins` (Ruínas do leito abissal, era 6) | check sem erro, registro real, foto revista | pátio de reciclagem e ruínas abissais |
| 26 | `p19_helios_thermal_plant` (Termelétrica Helios, era 5) | check sem erro, registro real, foto revista | usina térmica Helios |
| 27 | `p19_sea_passenger_ferry` (Ferry encalhado, era 4); `p19_city_sports_ground` (Praça de Esportes do Vale, era 5) | check sem erro, registro real, foto revista | ferry encalhado e complexo esportivo |
| 28 | `p19_nexus_archive_library` (Biblioteca e Arquivo da Rotunda, era 5) | check sem erro, registro real, foto revista | arquivo histórico Nexus |
| 29 | `p19_plan_fusion_hall` (Salão de fusão, era 8) | check sem erro, registro real, foto revista | salão de fusão |
| 30 | `p19_plan_data_center` (Data center Duas Naves, era 6); `p19_fab_chemical_plant` (Planta química Coluna Leste, era 6); `p19_plan_airfield_module` (Módulo de aeródromo, era 5); `p19_plan_container_quay` (Cais de contêineres, era 6) | check sem erro, registro real, foto revista | data center, planta química, aeródromo e cais modulares |

## Lava em Vênus e Mercúrio, e percurso com gravidade (branch `entradas-antigas`)

- **Causa:** `minecraft:delta` roda depois da construção e troca por lava o piso fechado por baixo e pelos lados, com ar só em cima. Existe no bioma infernal de Vênus e em `ad_astra:mercury_deltas`. Em Vênus, `ad_astra:infernal_spire_column` também ergue colunas dentro da base.
- **Vênus a e b:** o caminho até os baús virou tijolo do Nether, que os dois deixam em paz (`TRILHAS` e `DEGRAUS` em `structures_p12/entradas.py`). São 17 blocos trocados em `_f19a` e 66 em `_f19b`, onde a escada também sobe dois blocos além do terraço. Nenhum baú mudou de lugar.
- **Mercúrio, `p19_space_mercury_crawler`:** mesma trilha em 4 pisos do habitáculo, (14, 17, 31), (15, 17, 31), (16, 17, 31) e (18, 17, 31), em `structures_p19/espaco_interno.py`. O resto do corredor tem vão embaixo e o delta não age. Os outros 96.749 blocos do molde são idênticos. A trilha resiste, mas o baú (47, 18, 31) ficou sem rota no jogo; corrigido depois, ver "Lava pelo teto", abaixo.
- **`percurso.py`:** o pulo segue a gravidade do planeta (tabela `GRAVIDADE`), aceita vão de até três blocos e, nos planetas, parte do chão 2 blocos abaixo do piso. `--delta` testa o pior caso de lava e colunas nos andares de cima.

| Conferência (30/12, 20:16 a 20:45, moldes finais) | Resultado |
|---|---|
| `percurso.py --delta`, refeito às 21:21 com a lava escorrendo | 4 construções, 12 de 12 baús com rota; ver abaixo |
| `percurso.py --todas` | 123 construções, 762 baús; sem rota só os 6 já conhecidos: 3 por porta de ferro (`genesis_wing_bunker` 2, `metro_station_ruin_b` 1) e 3 em `abandoned_nuclear_plant` |
| `structures_p19/check.py` | 196 de 196 |
| `real.py`, `catalog.py`, `spacing.py` | 209 modelos sem divergência; 695 e 621 registros sem mudança |
| `audit_structures.py` completo e `structures_p19/bases.py --pack` | 0 erro; 13 de 13 |
| As 7 bases sem entrada, com a gravidade (`lunar_mining_colony` a/b/c, `mercury_solar_observatory` a/b, `mars_biosphere` a/b) | pulo de 1 bloco: 0 de 17 baús; pulo do planeta: 17 de 17 |
| Terra em mundo salvo (39 construções de 19 tipos, com a volta inteira gerada) | 162 de 168 baús com rota |

Os 6 baús da Terra sem rota no mundo salvo corrigem a conta anterior, que dava todos com rota. Nenhum vem do molde:

| Construção e mundo | Baús | Causa |
|---|---|---|
| `p19_helios_collider`, `teste/server/world`, x 1670 z -10750 | 2 | pedra natural dentro do corredor, ao lado de um lago de petróleo do Oritech; sem ela, 2 de 2 |
| `p19_sea_abyssal_ruins`, mesmo mundo, x -2798 z 2530 | 1 | relevo: a encosta soterrou metade da ruína |
| `ocean_platform`, mesmo mundo, x 5579 z 1971 | 2 | o teste pôs uma `p19_city_steel_mill` em cima com `/place` às 11:37; um dos baús é dela |
| `p19_aether_rift_observatory`, mundo `20261230-050034`, x 3888 z 2100 | 1 | cruzou com `p19_genesis_valley_reserve`, em mundo gerado antes do ajuste de espaçamento |

Os três primeiros baús podem acontecer num mundo de verdade; dá para abrir caminho quebrando pedra. Nada foi mudado por isso.

### Verificador corrigido (30/12, 21:00)

- **Defeito, achado na revisão:** `pior_caso` marcava a lava com três barreiras, e `alcance` aceitava a barreira como chão. A rota andava por cima da lava. O resultado anterior do `--delta`, 12 de 12, não valia.
- **Agora:** a lava ocupa só a célula do piso. Lava, outros líquidos perigosos e colunas não servem de apoio. Os dois blocos acima da lava ficam vedados ao corpo, mesmo pulando; a mira passa.
- **Regressão:** `python tests/phase19/percurso_delta.py`, 12 de 12 na época. O corredor com nove pisos de lava reprova; a versão de c49a99d o aprovava.
- **`--todas` não foi repetido:** nenhum dos 321 moldes cita lava, barreira ou outro bloco tratado pela regra nova, então a rota sem `--delta` é a mesma.

### Lava pelo teto (30/12, 21:20, corrigida nos moldes, falta conferir no servidor)

No mundo do servidor de teste com c49a99d, a Usina Terminador nasceu em x 352 z -1099 e em x 399 z 70. Nos dois lugares o baú (47, 18, 31) ficou sem rota: o `delta` trocou por lava a chapa em cima das luminárias, a lava derrubou a luminária, desceu e inundou os cômodos.

- **`--delta` agora calcula a lava escorrendo** (`escorre` em `percurso.py`): ela cai enquanto houver vão ou bloco que ela derruba, e anda três blocos onde para, como em Vênus e Mercúrio. Caindo, também anda para os lados se tiver três fontes vizinhas, como no jogo (regra acrescentada na revisão). É mais rígido que o jogo: supõe toda fonte possível acesa ao mesmo tempo e lava para todos os lados.
- **Regressão:** 20 de 20. O molde inteiro da usina em c49a99d, lido do git, reprova os dois baús; só com o telhado antigo, reprova o mesmo baú do servidor; o atual passa.
- **Moldes:** 24 blocos viraram tijolo do Nether, em `CELULAS` (`structures_p12/entradas.py`) e `structures_p19/espaco_interno.py`. Tamanho, baús, loot, encaixes e os demais blocos são idênticos.

| Molde | Blocos | Posições | Baús sem rota no pior caso, antes | Depois |
|---|---|---|---|---|
| `p19_space_mercury_crawler` | 6 | (21, 26, 31, 36 e 46; 25; 31) e (16, 14, 28) | (22, 15, 25) e (47, 18, 31) | nenhum |
| `mercury_solar_observatory_f19a` | 3 | (39, 7, 21), (40, 7, 38) e (40, 7, 40) | (22, 16, 30) e (40, 3, 19) | nenhum |
| `mercury_solar_observatory_f19b` | 11 | (38, 7, 18), (38, 7, 40), (52, 6, 28), (40, 6, 24 e 34) e (42, 6, 24 a 34, de 2 em 2) | (35, 3, 15) e (46, 7, 34) | nenhum |
| `venus_atmospheric_lab_f19a` | 1 | (23, 10, 15), era um frasco decorativo | (26, 9, 12) | nenhum |
| `venus_atmospheric_lab_f19b` | 3 | (25, 8, 37), (31, 8, 40) e (34, 8, 40) | (20, 2, 42) e (38, 9, 18) | nenhum |
| `p19_space_venus_vault` | 0 | | nenhum | nenhum |

A garantia é só da rota até os baús. Outros cômodos ainda podem ter lava. Mundos já gerados não mudam.

### Altura de cerca e muro no percurso (30/12, 22:25, **parcial, varredura não rodada**)

- **Defeito confirmado:** `percurso.py` contava cerca e muro como 1 bloco e media o pulo em blocos inteiros. A colisão deles é de 1,5. No servidor, o jogador simulado parou 6 vezes por isso em Vênus e na usina.
- **Regra nova:** degrau medido da altura real do chão (laje de baixo 0,5; cerca, sebe e muro 1,5) contra o pulo medido no servidor: Terra 1,25, Vênus 1,41, Marte e Glacio 3,37, Mercúrio 3,39, Lua 6,83. Vale para todo degrau: de laje para um bloco um andar acima são 1,5.
- **Feito:** código e 12 casos em `alturas()` de `tests/phase19/percurso_delta.py`.
- **Parado aqui**, a pedido do Cauê, para liberar o PC. Falta, nesta ordem: `python tests/phase19/percurso_delta.py` inteiro; `percurso.py --delta`; `percurso.py --todas`; lista de baús que passam a reprovar; corrigir Vênus em commit separado, se reprovar. As contagens de baús com rota das seções acima são da regra antiga.
- `vistoria.walk_check` tem a mesma conta de 1 bloco e não foi mudado.

### Cano trocado em Vênus b

Em `venus_atmospheric_lab_f19b`, o `tfmg:brass_pipe` de (22, 2, 38) virou degrau de tijolo do Nether. É um corte decorativo no cano, mantido de propósito.

## Pendente em jogo

Nada desta frente foi testado no jogo. Ordem sugerida:

1. Boot com as naturais registradas, sem erro de pool, bioma ou loot.
2. `/place structure` de uma por ambiente: `p19_helios_thermal_plant` (3 peças), `p19_nexus_archive_library` (subsolo), `p19_sea_dome_settlement` e `p19_sea_abyssal_ruins` (interior seco), `p19_sea_passenger_ferry` (praia), `p19_nether_geothermal`, `p19_end_containment`, `p19_space_mars_spaceport` e `p19_space_orbit_ring`.
3. `/locate` e chunks novos: encaixe no terreno, encosta e árvores altas junto das peças largas (usina, campus, colisor); amarras e estacas de `p19_small_sea_marker` onde o mar é fundo.
4. Areia e cascalho de `p19_sea_tanker_wreck` e do ferry podem assentar.
5. Baús pelo Lootr; recuperar e reinstalar máquinas com a ferramenta certa.
6. Schematicannon: uma casa, uma fábrica, um veículo e `p19_plan_data_center` (canais AE2 pela ponte de células de energia).
7. `p19_plan_fusion_hall`: trocar o marcador pelo controlador e ver se o reator forma. `p19_fab_chemical_plant`: lado de energia da bomba.
8. `p19_plan_airfield_module` e `p19_plan_container_quay`: colar duas cópias e ver se as bordas casam.
9. Veículos: montagem, massa, flutuação, controle e persistência. Hoje são plantas estáticas.
10. Pressão e oxigênio nas bases espaciais e submarinas.
11. As 13 bases novas em chunk novo: encaixe no terreno, luz azul acesa, camas de duas metades, água de Marte contida, areia da Lua e de Marte parada, baús pelo Lootr.
12. Mundo criado em bb4c325: abrir, visitar uma base antiga já gerada e uma cortada na borda dos chunks gerados.

Proposta à integração: decidir se o teto de 64 equipamentos por ficha sobe (o data center tem 70 drives, fora da lista).
