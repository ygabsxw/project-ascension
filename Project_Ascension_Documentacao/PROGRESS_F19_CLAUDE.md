# Fase 19 · Claude (19.1, 19.2, 19.3, 19.4, 19.6 e 19.8)

Branch `fase19-structures`, a partir de 18a4fb5, com `fase19-integracao` (6755e9b) mesclada. Regras e comandos em `tools/structures_p19/README.md`. Para retomar: leia "Próxima ação", depois `git log`, depois `dist/p19/LOTE_*.md` (lotes prontos das frentes, só locais).

## Próxima ação

Receber os lotes das quatro frentes (terra, mar e Genesis, espaço, schematics e veículos), revisar as fotos, commitar e atualizar a tabela de lotes. Às 05:00 de 30/12 fecha o último lote; depois entram integração e servidor.

## 19.1 · Vistoria do acervo (30/12/2026)

Fotografados 54 tipos naturais e 59 plantas no visualizador (`shots.py --legacy mundo|plantas`, pranchas em `dist/p19/acervo_*.jpg`).

| Situação | Peças | Decisão |
|---|---|---|
| Boas por fora, manter | field_lab, aeronautics_hangar, rail_depot, abandoned_port, ocean_platform, genesis_digsite_lab, lunar_crashed_probe, residential_suburb, abandoned_nuclear_plant, hydroelectric_dam, cargo_shipwreck, coastal_lighthouse_drydock, genesis_visitor_center, genesis_aviary_dome | Só recebem ligação e identidade |
| Mesmo prédio repetido | lunar_mining_colony, venus_atmospheric_lab, mercury_solar_observatory, glacio_cryo_outpost, mars_biosphere, orbital_derelict (o mesmo bloco de três andares com cúpula e tanques) | A frente de espaço cria peças de forma própria. A troca do prédio antigo fica proposta à integração |
| Caixas simples | orbital_relay_satellite, orbital_shipyard_berth, orbital_fuel_refinery, asteroid_mining_rig, deep_space_observatory, lunar_emergency_bunker | Idem |
| Pouca leitura | crashed_submarine (casco cinza em degraus), genesis_aquatic_lagoon (tanque sem ambiente), abandoned_data_center (dois blocos iguais) | Alternativas novas em mar e Genesis |
| Plantas em caixa | space_cargo_ship, mining_vessel, passenger_shuttle, módulos habitat, research, power e docking, orbital_station, comm_satellite, logistics_warehouse, research_lab, modular_factory, aquarium | Versões novas com prefixo `p19_`, sem apagar as antigas |
| Veículos só casco | offroad_truck, prop_plane, cargo_boat, exploration_submarine | Versões novas com cabine e componentes |

A vistoria foi externa; interiores antigos seguem cobertos só por `audit_structures.py`.

Lacunas: Aether Institute e Ascension Directorate sem sede, biomas frios quase vazios, Nether e End sem peça própria, nenhum helicóptero, locomotiva ou nave com forma própria.

## Base comum

- `registry.py`: índice local de 40.834 blocos, 56.276 itens, 394 biomas e 78 dimensões, com o nível de evidência de cada bloco (servidor, vanilla ou jar). Fora do índice: IDs que o servidor já negou e os `UNREGISTERED` de `tools/registry_index.py`.
- `base.py`: ficha, pool, loot e estado validado em um só decorador. Paletas das oito organizações conforme NARRATIVE.md.
- `check.py`: contrato, blocos proibidos, apoio, portas e camas inteiras, partes soltas, caminho até os baús, montagem jigsaw em três sementes. ERRO bloqueia; aviso pede olhar.
- `shots.py`: fotos no visualizador real, um processo pesado por vez, prioridade baixa.

Atenção: neste clone `dist/p19/registry.json` é índice de JAR, não registro de servidor. Troque pelos arquivos exportados no teste antes de tratar qualquer ID como confirmado.

## Decisões

- As instalações foram esvaziadas e arrumadas antes da partida (LORE.md): máquinas desligadas, portas destrancadas, desgaste só de tempo. Títulos e fichas sem revelação da história.
- Sem placas nem estandartes nos NBT (o contrato não aceita). A sinalização entra por `identity_p18.py`.
- Veículos são plantas estáticas. O manual de cada um lista a montagem; nada é declarado operado.

## Pontos para o integrador

1. `tools/f19/catalog.py --write` registra as peças novas. Rode só na integração; aqui existe apenas a prévia em `dist/p19/registro`.
2. Nether: os quatro modos do contrato usam mapa de altura e colocariam a peça sobre o teto de bedrock. Proposta: modo `fixed`, sem `project_start_to_heightmap`, `start_height` absoluto, `terrain_adaptation: none`. Até lá a peça do Nether é `kind: piece`.
3. `tools/structures_p12/identity_p18.py`: incluir os slugs `p19_` em `OWNER`, pela organização de cada ficha.
4. Visualizador: `farmersdelight:canvas_rug` aparece como cubo cheio; no modelo do JAR ele é fino.

## Lotes

| Lote | Peças | Validação | Commit |
|---|---|---|---|
| 0 | p19_survey_camp (posto de topografia, 25×15×23, Era I) | check sem erro nem aviso, foto revista | este |

## Pendente em jogo

Colocação natural, `/place`, recuperação das máquinas, Lootr, Schematicannon, montagem física dos veículos, pressão e oxigênio. Nada disso foi testado nesta etapa.
