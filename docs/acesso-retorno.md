# Acesso e paredes após a 0.9.1

O assentamento abriu os acessos, mas **piorou a altura máxima das paredes em parte dos relevos simulados**. Não há medição de controle no servidor. As mudanças de acesso em `f8e17c8`, `c886c75` e `f005d1d` aguardam uma nova rodada da seed 19001918.

## Resultados dos acessos

| Local | Mudança | Simulação |
|---|---|---|
| Lavra de prospecção | Quatro escadas nas faces, com 42 blocos de apoio sob o piso, sem adaptação do terreno | Na C, de 0/5 a 5/5 com queda de 16 ou 40 junto à borda. A e B chegam a 4/4 e 5/5. |
| Usina Terminador | Patamar sul até a base e acesso oeste separado | 11/11 com uma rota bloqueada de cada vez. O ponto do degrau real não foi localizado. |
| Fábrica A e B | Passarelas de estoque e subida ao escritório na B | 52/74 → 74/74 e 86/132 → 132/132 |
| Biosfera A e B | Degrau no depósito da B | 33/33 mantidos na A e 29/34 → 34/34 na B |
| Posto de Marte | Fileira central descarregada ao lado do veículo, com degrau até o corredor | 35/39 → 39/39 |
| Vila alpina A e B | Barris do sótão mais próximos da cumeeira | 47/51 → 51/51 e 46/50 → 50/50 |
| Estação ferroviária | Dois degraus junto à carga | 52/54 → 54/54 |

A contagem soma portas, baús e barris. Os interiores foram comparados em terreno plano. Os sete moldes com ajustes internos conservaram as tags de loot. O teste de acesso verifica proximidade a pé, sem abrir o inventário. Não garante que uma trilha natural alcance a escada da mina se a quebra do relevo ficar longe da peça.

Os 19 casos de `tests/phase19/acessos.py` passaram. Os três auditores passaram em sequência, com 211 moldes em `audit_structures`, 2.017/2.017 barris ativos com loot em `audit_structure_progression --check-all` e 201 moldes em `audit_scenarios`.

## Paredes externas

Na tabela A de `c0c4fc6` contei **17 de 42** com máximo de pelo menos 20 blocos. O resumo cita 16. A tabela abaixo está em ordem de prioridade para estudar patamares. A mina já teve a adaptação desligada, portanto restam **16 locais** acima do corte histórico para avaliar primeiro. Começar pela ilha Genesis, serra eólica, biosfera e antena. Repetir a mina antes de decidir se precisa de patamares.

Comparei 74 variantes iniciais em 11 relevos cada, totalizando 814 pares. De `7b7886a` para `d86262d`, o máximo aumentou em 332 pares e o pior caso de 32 das 42 construções cresceu. A soma de arestas com aumento de pelo menos três blocos caiu de 60.852 para 57.597. Paredes menos frequentes no agregado podem ser mais altas. Na revisão atual, só a mina mudou a adaptação desde `d86262d`. Com a nova mina, o total cai para 56.486 e o máximo piora em 319 pares frente à 0.9.1.

O modelo compara a diferença de altura entre duas colunas externas vizinhas menos o desnível natural desse par, até 16 blocos da peça. Usa o mesmo cálculo de densidade de `previa_acesso.py`. As duas revisões usam exatamente o mesmo relevo, com plano, rampas de 12% e 65% nos quatro sentidos, ondulação e pico radial. O piso é ancorado no centro. O modelo usa a primeira opção de cada encaixe secundário, sem cavernas, vegetação, fluidos, outras construções ou a topografia da seed real. As alturas simuladas não são previsões para aquelas coordenadas.

A coluna real vem de uma amostra por construção em `d86262d`. As duas colunas seguintes mostram o máximo simulado entre variantes e relevos. A última conta os pares em que o máximo subiu com o assentamento original.

| Construção | Real A | 0.9.1 | d86262d | Pares com piora |
|---|---:|---:|---:|---:|
| `genesis_island_complex` | 70 | 57 | 60 | 6/11 |
| `p19_helios_wind_ridge` | 47 | 25 | 31 | 5/11 |
| `mars_biosphere` | 45 | 29 | 31 | 10/22 |
| `p19_terra_deep_dish` | 40 | 25 | 31 | 5/11 |
| `glacio_cryo_outpost` | 33 | 29 | 31 | 10/22 |
| `p19_genesis_valley_reserve` | 33 | 31 | 31 | 4/11 |
| `p19_small_radio_hut` | 33 | 8 | 11 | 7/33 |
| `p19_city_steel_mill` | 32 | 31 | 31 | 4/11 |
| `p19_terra_roadside_stop` | 31 | 27 | 31 | 5/11 |
| `p19_helios_thermal_plant` | 28 | 31 | 33 | 5/11 |
| `p19_small_prospect_mine` | 27 | 8 | 11 | 13/33 |
| `industrial_village` | 26 | 26 | 29 | 15/33 |
| `p19_industry_recycling_yard` | 25 | 26 | 30 | 6/11 |
| `terrestrial_launch_center` | 23 | 30 | 31 | 10/22 |
| `abandoned_data_center` | 22 | 26 | 29 | 15/33 |
| `p19_link_industrial` | 22 | 31 | 36 | 5/11 |
| `p19_survey_camp` | 22 | 10 | 14 | 5/11 |
| `automotive_factory` | 18 | 31 | 31 | 8/22 |
| `p19_nexus_automation_foundry` | 18 | 27 | 31 | 5/11 |
| `p19_link_science` | 17 | 31 | 36 | 5/11 |
| `p19_terra_rural_airfield` | 17 | 31 | 31 | 4/11 |
| `p19_small_genesis_hide` | 14 | 9 | 12 | 15/33 |
| `p19_small_ranger_post` | 14 | 7 | 11 | 9/33 |
| `p19_terra_university` | 13 | 34 | 39 | 6/11 |
| `medieval_hamlet` | 12 | 26 | 29 | 15/33 |
| `genesis_monorail_quarantine` | 10 | 28 | 31 | 10/22 |
| `genesis_research_paddock` | 10 | 31 | 31 | 4/11 |
| `oil_refinery_complex` | 10 | 31 | 31 | 12/33 |
| `rail_depot` | 10 | 31 | 31 | 4/11 |
| `aeronautics_hangar` | 9 | 30 | 31 | 5/11 |
| `genesis_visitor_center` | 9 | 27 | 30 | 11/22 |
| `p19_space_mercury_crawler` | 9 | 28 | 31 | 5/11 |
| `p19_genesis_safari_lodge` | 8 | 31 | 31 | 4/11 |
| `lunar_mining_colony` | 7 | 29 | 31 | 15/33 |
| `p19_space_titan_extractor` | 7 | 31 | 31 | 4/11 |
| `p19_terra_alpine_village` | 7 | 27 | 31 | 10/22 |
| `mars_colony_outpost` | 5 | 31 | 31 | 4/11 |
| `p19_small_trail_shelter` | 5 | 8 | 11 | 7/33 |
| `p19_small_water_works` | 4 | 9 | 11 | 10/33 |
| `p19_terra_weather_station` | 4 | 23 | 27 | 5/11 |
| `mercury_solar_observatory` | 0 | 29 | 31 | 10/22 |
| `outer_planets_sanctuary` | 0 | 26 | 29 | 15/33 |

Na mina, o novo máximo externo simulado é zero nos 33 casos porque o molde deixa de modificar a densidade de fora. Isso não mede a queda natural ao lado dos pilares.

## Mercúrio e próximo teste

O bioma `ad_astra:mercury_deltas` tem a geração `minecraft:delta` depois das estruturas. O modelo local em `tools/structures_p12/percurso.py` identifica superfícies com ar acima e os outros cinco lados fechados. É uma explicação provável para lava e magma em cima dos moldes. Os tijolos e escadas de tijolo do Nether usados nas chegadas estão na lista de exceções. Os seis recipientes do veículo tiveram rota na simulação com delta. Não se provou qual geração atingiu o barril do observatório. Não houve ajuste global de lava nem reconstrução dos patamares.

Para reproduzir localmente com Python e numpy, a partir da raiz do repositório, com as revisões disponíveis no Git, execute

```bash
python tests/phase19/acessos.py
python tools/previa_paredes.py 7b7886a d86262d
python tools/previa_paredes.py 7b7886a f005d1d p19_small_prospect_mine
```

Só na nuvem, com o pacote desta branch em um servidor descartável e o medidor de `c0c4fc6`, use o comando abaixo. O roteiro recria o mundo de teste `w_a` e os registros de `itest`. Preserve os resultados anteriores antes de repetir. Para validar as paredes, repetir a parte A completa sem filtros nas duas versões e comparar apenas inícios, variantes e rotações coincidentes.

```bash
python3 tests/integracao/roteiros/acesso.py a p19_small_prospect_mine p19_space_mercury_crawler automotive_factory mars_biosphere mars_colony_outpost p19_terra_alpine_village rail_depot
```
