# Fase 14 — Integração de receitas, eras e balanceamento (`0.9.0`)

## Resumo e preservação

A Fase 14 integra as cadeias cruzadas entre tecnologia, combustíveis, químicos, genética, magia e exploração pós-descoberta sem remover mods, sem alterar hashes do `pack/lock.json` (`352/353/351` nos perfis principais + `cosmonautics`) e preservando integralmente:

- As **10 eras** e IDs em `pack/progression/eras.json` (atualizado para `version: "0.9.0"`).
- Os **14 itens originais** `ascension:*`, as **46 receitas base** em `pack/kubejs/server_scripts/01_ascension_progression.js`, `pack/kubejs/data/ascension/recipe/orbital_fusion.json` e todas as correções da Fase 13 (`garnished`, `copycats`, `create_ultimate_factory`, `create_mechanical_extruder`).
- Os **42 valores positivos explícitos** de EMC em `pack/config/ProjectE/custom_emc.json` (sem alterar nenhum valor existente).
- As **43 estruturas**, **36 schematics**, os **69 capítulos / 592 quests / 14 links / 7 tabelas** anteriores (snapshot salvo em `dist/p14/baseline/` e `dist/p14/baseline_quest_ids.json`).

## Política de Eras, EMC e Unificação

- **`pack/progression/eras.json`:**
  - `ad_astra_giselle_addon:gravity_normalizer` adicionado a `gated_items` da **Era VIII — Interplanetária** (utilidade espacial avançada; veículos e equipamentos básicos permanecem livres).
  - **+4 exclusões explícitas de EMC** (`93 → 97` exclusões; `139` entradas totais em `pack/config/ProjectE/custom_emc.json`):
    - `ad_astra_giselle_addon:gravity_normalizer`
    - `create_mechanical_extruder:mechanical_extruder`
    - `create_mechanical_extruder:mechanical_brass_extruder`
    - `createbigcannons:nethersteel_ingot`
- **`pack/config/almostunified/unification/materials.json`:** preservadas as 10 prioridades originais e acrescentadas ao final `ad_astra` e `bigreactors`.

## Auditoria de Compatibilidade e Anti-Exploit

| Sistema | Achado | Ação |
|---|---|---|
| `adastraplanets` (`laser_drill_ore`) | 23/23 receitas restringem `dimension_filter.whitelist` ao planeta real (`0` no Overworld/vazio). | Mantido sem alterações. |
| `adastraplanets` (`productivebees`) | 23/23 conversões exigem `c:storage_blocks/<metal>` do planeta (não pulam primeira visita). | Mantido sem alterações. |
| `projecte:tome` | 4 receitas nativas existem, mas já estão desabilitadas via `craftableTome = false` em `pack/config/ProjectE/common.toml` e em `emc_exclusions`. | Trava dupla adicionada via `event.remove({ output: "projecte:tome" })`. |
| `reliquary:alkahestry_tome` | **3 loops críticos encontrados:** `diamond` (`64` redstone → `+1` diamante, `+100%` EMC positivo), `emerald` (`32` redstone → `+1` esmeralda, `+700%` EMC positivo) e `nether_star` (`256` redstone → `+1` boss drop). | Removidas em `03_ascension_phase14_integration.js` por ID (`reliquary:alkahestry/crafting/{diamond,emerald,nether_star}`). |
| `ProjectE` mappers e aceleração | `Custom-Conversion-Mapper`, `Crafting-Mapper`, `Tag-Mapper` e `avaritia_emc_mapper` continuam `false`; `timePedBonus = 2`; `justdirethings` `minimum_machine_tick_speed = 4`; `industrialforegoingsouls` `ACCELERATION_TICK = 2`. | Preservados; `IceAndFireDragonForgeMapper` adicionado pelo `Ice and Fire CE` fica inativo enquanto `Crafting-Mapper = false`. |

## Cadeias Cruzadas Implementadas

Script modular: `pack/kubejs/server_scripts/03_ascension_phase14_integration.js` (`8` receitas `ascension:p14_*` + tags de fluido) e 2 receitas JSON `ad_astra:refining` em `pack/kubejs/data/ascension/recipe/`:

- **Combustíveis e petróleo (1:1 sem duplicação):**
  - Tag `ad_astra:oil` inclui `oritech:still_oil`, `modern_industrialization:crude_oil`, `pneumaticcraft:oil`, `tfmg:crude_oil` e `createdieselgenerators:crude_oil`.
  - Tag `ad_astra:fuel` inclui `tfmg:kerosene`, `pneumaticcraft:kerosene`, `modern_industrialization:boosted_diesel` e `oritech:still_fuel`.
  - Receitas `p14_refine_diesel_to_fuel.json` (`#c:diesel` → `ad_astra:fuel`, `5 mB → 5 mB`, `30 FE`) e `p14_refine_gasoline_to_fuel.json` (`#c:gasoline` → `ad_astra:fuel`, `5 mB → 5 mB`, `30 FE`).
- **Químicos e logística (AE2 ↔ Mekanism ↔ Create):** `ascension:p14_appmek_chemical_cell_4k_alt` e `ascension:p14_precision_digital_bridge`.
- **Genética industrial (`Jurassic Reborn` ↔ Create/Mekanism):** `ascension:p14_jr_plaster_batch` (`8x`), `ascension:p14_jr_syringe_batch` (`6x`) e `ascension:p14_jr_dna_extractor_industrial`.
- **Magia como alternativa opcional (nunca obrigatória):** `ascension:p14_abyssal_catalyst_magic` (`ars_nouveau:source_gem` + `botania:mana_pearl`) e `ascension:p14_telemetry_chip_research` (fallback pesquisável na Era V para eliminar bloqueio por RNG em baús).
- **Automação pós-descoberta (Era VIII):** `ascension:p14_automate_calorite_from_core` (`4x ad_astra:calorite_ingot` mantendo `ascension:quantum_core`, que já exige Calorite real).

## Duas Rotas Finais e Megaprojetos Opcionais

- Mantidas as duas rotas finais (`ascension:ascension_core_chaotic` e `ascension:ascension_core_infinity`), `orbital_fusion.json` (`8.000.000 FE`, `wyvern`, `2x awakened_core`) e `infinity_batch` (`8x infinity_ingot` preservando `ascension:ascension_core`).
- Novo capítulo opcional PT-BR: `tools/questbook_data/p14_endgame_integration.py` → `endgame_megaprojetos_integracao.snbt` (`9` quests com `[Checklist manual]` honesto e recompensas utilitárias de tabelas existentes): guia de integração Fase 14 + os 8 megaprojetos opcionais (`Megafábrica Automática`, `Parque Genesis Completo`, `Cidade Habitada`, `Rede Ferroviária Intercontinental`, `Frota Aérea e Naval`, `Base Abissal Pressurizada`, `Colônia Espacial Autossustentável`, `Desafio Cósmico`).
- `tools/audit_progression.py` atualizado para auditar `03_ascension_phase14_integration.js`, validar os JSONs em `pack/kubejs/data/ascension/recipe/*.json` e conferir preservação dos baselines `dist/p11/baseline_quest_ids.json` e `dist/p14/baseline_quest_ids.json`.

## Evidências de Validação

- **`python3 tools/generate_progression.py`:** `9` arquivos Chapters 1.8, `139` entradas em `custom_emc.json` (`42` positivas / `97` exclusões), `4` loot modifiers.
- **`python3 tools/audit_progression.py`:** `PASSED` — `10` eras, `46` receitas base + `8` receitas Fase 14 + `3` JSONs datapack, `9` grupos, `70` capítulos, `601` quests acíclicas, `14` links, `7` tabelas, `689` refs de itens verificadas, `97` exclusões EMC, `0` erros.
- **`python3 tools/audit_structures.py`:** `PASSED` — `43` tipos, `168` templates, `36` schematics, `0` erros.
- **`python3 tests/release.py`:** `OK` — perfis `core`, `visual`, `fallback` e `cosmonautics` reproduzíveis, separação cliente/servidor e backup.
- **Servidor dedicado isolado (`dist/p14/server_final.log`, `exit 0`):** `Done (41.683s)`, `Loaded 4/4 KubeJS server scripts in 0.022 s with 0 errors and 0 warnings`, `Added 55 recipes, removed 17 recipes, modified 14 recipes, with 0 failed recipes`, `Loaded 9 datapack stage definitions`, `FTB Quests: Loaded 10 chapter groups, 70 chapters, 601 quests, 7 reward tables`, `spark tps`: `20.0, 20.0, 20.0, 20.0, 20.0` (CPU processo `16%`).
- **Reabertura (`dist/p14/server_reopen.log`, `exit 0`):** `Done (14.752s)`, `4/4` scripts KubeJS com `0` erros/warnings, `55` adicionadas / `17` removidas / `0` falhas, `70` capítulos / `601` quests, `spark tps`: `20.0, 20.0, 20.0, 20.0, 20.0` (CPU processo `19%`).

## Pendências para Teste Manual (In-Game)

- Testar em sobrevivência a Fusão Orbital real (`8M FE` + 8 injetores) e o autocrafting com itens reutilizáveis (`keepIngredient`: amostras lunar/marciana, `quantum_core`, `ascension_core`).
- Conferir no JEI e em máquinas reais: conversão de diesel/gasolina na `ad_astra:fuel_refinery`, novas receitas `p14_*` e remoção das 3 duplicações do `reliquary:alkahestry_tome`.
- Inspeção visual em cliente gráfico do capítulo `Endgame · Integração & Megaprojetos Opcionais` e campanha cooperativa com duas contas (fora do escopo automatizado desta rodada; encaminhado à Fase 15).
