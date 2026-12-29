# Fase 4 — Arquitetura da Progressão MVP (`0.4.0`)

Documentação técnica da progressão implementada na fase 4 do **Project Ascension** (`1.21.1` / NeoForge `21.1.269`), cobrindo as 10 eras, rotas alternativas, sincronização `Chapters` + `FTB Quests` / `FTB Teams`, política de EMC do `ProjectE` e integração aditiva de loot.

## 1. Fonte única de verdade e geradores

- **Especificação canônica:** [pack/progression/eras.json](../pack/progression/eras.json) — define as 10 eras, estágios `ascension:era_2`..`ascension:era_10`, itens bloqueados por era, rotas alternativas e 53 exclusões de EMC.
- **Gerador determinístico:** [tools/generate_progression.py](../tools/generate_progression.py) — produz:
  - 9 definições de estágio do **Chapters 1.8** em `pack/kubejs/data/ascension/chapters/stages/era_2.json` .. `era_10.json`.
  - Capítulo MVP do **FTB Quests 2101.1.42** (`20` quests, IDs determinísticos de 16 caracteres hexadecimais, `verify_on_load: true`) em `pack/config/ftbquests/quests/`.
  - Política de exclusão de EMC em `pack/config/ProjectE/custom_emc.json` (schema oficial `PE1.1.0`: `{"id": "...", "emc": 0}`).
  - 4 Global Loot Modifiers aditivos (`neoforge:add_table`) e 4 loot tables bônus em `pack/kubejs/data/`.
- **Gerador de assets originais:** [tools/generate_ascension_assets.py](../tools/generate_ascension_assets.py) — gera 14 texturas PNG 16×16 e 14 modelos de item em `pack/kubejs/assets/ascension/`.
- **Auditoria estática (DAG + integridade):** [tools/audit_progression.py](../tools/audit_progression.py) — valida:
  - Todos os IDs reais contra `docs/phase2-registry-summary.json` / `docs/phase3-registry-summary.json` e o registro dos 14 itens `ascension:*`.
  - Mínimo de 2 rotas alternativas distintas para todo marco das Eras II–X.
  - Ausência de softlock na Era VI (todos os insumos de `ascension:aerospace_controller` e `ad_astra:nasa_workbench` 100% obteníveis na Terra).
  - Aciclicidade do grafo de dependências das 20 quests FTB e paridade de estágios entre `eras.json`, `Chapters` e `FTB Quests`.
  - Paridade de exclusões em `ProjectE/custom_emc.json` e desativação dos 4 auto-mappers do Re:Avaritia em `ProjectE/mapping.toml`.

## 2. Mapa das 10 eras e rotas alternativas (`>= 2` rotas por marco)

| Era | Estágio exigido | Marco (`ascension:*` / item) | Desbloqueia | Rotas alternativas (OR) |
|---|---|---|---|---|
| **I — Pedra** | — | `minecraft:iron_pickaxe` (`#ascension:era1_metal_pickaxes`) | `ascension:era_2` | Mineração e fundição vanilla |
| **II — Metais** | `ascension:era_2` | `ascension:mechanical_assembly` | `ascension:era_3` | **A:** Create (`brass_casing` + `andesite_alloy` + `brass_ingot`) · **B:** Metalurgia Industrial (`#c:ingots/steel`, `#c:ingots/bronze`, `#c:gears/iron`, `immersiveengineering:component_iron`) |
| **III — Mecânica** | `ascension:era_3` | `ascension:electrical_core` | `ascension:era_4` | **A:** Create Crafts & Additions (`alternator` + `copper_spool` + `electron_tube`) · **B:** Immersive Engineering / Powah (`dynamo` + `coil_lv` + `dielectric_casing`) |
| **IV — Elétrica** | `ascension:era_4` | `ascension:digital_processor` | `ascension:era_5` | **A:** Mekanism (`advanced_control_circuit`) · **B:** Modern Industrialization (`electronic_circuit`) · **C:** Oritech + Ender IO (`processing_unit` + `double_layer_capacitor`) |
| **V — Digital** | `ascension:era_5` | `ascension:industrial_controller` | `ascension:era_6` | **A:** Applied Energistics 2 (`ae2:controller`) · **B:** Refined Storage (`refinedstorage:controller`) |
| **VI — Nuclear** | `ascension:era_6` | `ascension:aerospace_controller` | `ascension:era_7` | **A:** Mekanism Fissão (`fission_reactor_casing` + `elite_control_circuit`) · **B:** Extreme Reactors / Powah / PneumaticCraft (`basic_reactorcontroller` + `crystal_niotic` + `printed_circuit_board`) |
| **VII — Espacial** | `ascension:era_7` | `ascension:orbital_beacon` (+ visita `ad_astra:moon`) | `ascension:era_8` | **A:** Expedição Lunar (`ad_astra:desh_ingot` + `ascension:lunar_sample` + `powah:crystal_spirited`) · **B:** Expedição Marciana (`ad_astra:ostrum_ingot` + `ascension:martian_sample` + `mekanism:alloy_atomic`) |
| **VIII — Interplanetária** | `ascension:era_8` | `ascension:quantum_core` | `ascension:era_9` | **A:** Mekanism Ultimate + Draconic Wyvern + Calorite · **B:** Modern Industrialization `digital_circuit` + Draconic Wyvern + Calorite |
| **IX — Cósmica** | `ascension:era_9` | `ascension:cosmic_matrix` | `ascension:era_10` | **A:** Mekanism `pellet_antimatter` + Draconic Awakened + Red Matter · **B:** Oritech `heisenberg_compensator` + Draconic Awakened + Red Matter |
| **X — Ascensão** | `ascension:era_10` | `ascension:ascension_core` | Fim da jornada | **A:** Draconic `chaotic_core` + `avaritia:crystal_matrix_ingot` + `ascension:pressure_alloy` · **B:** Re:Avaritia `neutron_ingot` + `infinity_catalyst` + `ascension:pressure_alloy` |

### Garantias de anti-softlock e anti-frustração

- **Primeiro foguete 100% terrestre:** `ad_astra:nasa_workbench` exige `ascension:aerospace_controller`, aço e redstone — zero ingredientes espaciais antes da Era VII.
- **Automação pós-descoberta:** após coletar `ascension:lunar_sample` ou `ascension:martian_sample` (craftáveis no planeta correspondente ou encontrados via loot), receitas com `keepIngredient` permitem sintetizar `4x ad_astra:desh_ingot` e `4x ad_astra:ostrum_ingot` na base sem obrigar viagens repetitivas.
- **Fallback craftável para exploração oceânica:** `ascension:abyssal_catalyst` (base de `ascension:pressure_alloy`) aparece em loot oceânico e também pode ser fabricado com `create_submarine:oxygene_diffuser`, `heart_of_the_sea`, `nautilus_shell` e `prismarine_crystals`.
- **Restrições suaves no Chapters:** todos os 9 estágios usam `preventPickup: false`, `dropFromInventory: false`, `hideInJei: false`, `preventCraft: true`, `preventStationCraft: true`, `preventUse: true` — nada é deletado nem jogado fora do inventário, e todas as receitas continuam visíveis no JEI.

## 3. Sincronização `Chapters` + `FTB Quests` + `FTB Teams`

- `pack/config/chapters-common.toml` ativa `syncWithFtbTeams = true` e `lockMachinesByOwner = true`.
- Durante a validação em servidor real, observou-se que o `FTB XMod Compat` sobrescreve o stage provider do `FTB Library` de `Chapters` para `KubeJS Stages` (`stage_selector` aceita apenas `default/vanilla/kubejs/gamestages`).
- Para garantir que toda recompensa de marco atualize **ambos** os sistemas de forma autoritativa por equipe:
  1. Cada quest de transição de era no FTB Quests emite a recompensa `gamestage` (`team_reward: true`, `auto: "invisible"`) **e** um comando elevado silencioso `/chapters add @p ascension:era_X` (`elevate_perms: true`, `silent: true`, `team_reward: true`, `auto: "invisible"`).
  2. [pack/kubejs/server_scripts/02_ascension_stage_sync.js](../pack/kubejs/server_scripts/02_ascension_stage_sync.js) reconcilia `player.stages` (KubeJS) com `PlayerStages.of(player).get()` (estágios efetivos por equipe no Chapters) em `PlayerEvents.loggedIn`, `PlayerEvents.respawned`, `ChaptersEvents.stageAdded` e `ChaptersEvents.stageRemoved`, removendo também estágios residuais caso o jogador saia de uma equipe.

## 4. Política de EMC (`ProjectE PE1.1.0`)

- `pack/config/ProjectE/custom_emc.json` zera (`"emc": 0`) os **53 itens** definidos em `eras.json`: todos os 14 itens `ascension:*`, todos os lingotes espaciais (`desh`, `ostrum`, `calorite` e 21 lingotes de `Ad Astra: Planets`), linha `Draconic Evolution`, `pellet_polonium`/`pellet_plutonium`/`pellet_antimatter` do Mekanism, linha `Re:Avaritia` e `projecte:tome`.
- `pack/config/ProjectE/mapping.toml` mantém `logFoundExploits = true` e desativa os 4 auto-mappers do Re:Avaritia (`Avaritia-Extreme`, `Avaritia-Extreme-Smithing`, `Avaritia-Compressor`, `avaritia_emc_mapper = false`).
- `projecte:philosophers_stone` (Era IV) integra `ascension:electrical_core` e `projecte:transmutation_table` (Era V) integra `ascension:digital_processor`, mantendo a progressão do ProjectE alinhada às eras.

## 5. Integração aditiva de loot (`neoforge:add_table`)

Quatro Global Loot Modifiers em `pack/kubejs/data/neoforge/loot_modifiers/global_loot_modifiers.json` adicionam itens de progressão/atalho sem sobrescrever loot tables originais:

- `ascension:ocean_exploration_loot` → `ascension:abyssal_catalyst` (55%) em `minecraft:chests/shipwreck_treasure`, `minecraft:chests/buried_treasure`, `minecraft:chests/underwater_ruin_big`.
- `ascension:moon_exploration_loot` → `ascension:lunar_sample` (65%) em `ad_astra:chests/village/moon/house`, `ad_astra:chests/village/moon/blacksmith`, `ad_astra:chests/dungeon/moon/dungeon_chest`.
- `ascension:mars_exploration_loot` → `ascension:martian_sample` (65%) em `ad_astra:chests/temple/mars/temple`.
- `ascension:ancient_ruins_loot` → `ascension:ancient_telemetry_chip` (65%, receita de atalho para `2x ascension:digital_processor`) em `minecraft:chests/ancient_city`, `minecraft:chests/stronghold_corridor`, `ad_astra:chests/dungeon/moon/dungeon_chest`.
