# Fase 16 · Integração de estruturas, loot temático e recuperação tecnológica (`0.9.0`)

> **31/12/2026 — Revisóo das ruínas.** O levantamento abaixo registra a Fase 16 original. Para as peças e missões em uso, consulte [equipamentos por cenário](cenarios-tematicos.md) e o [inventário por variante](cenarios/inventario.md). As seis bases substituídas na Fase 19 mantêm a montagem manual.

A Fase 16 transforma as **43 estruturas naturais** (`168` templates, preservando os `36` schematics do Create) em instalações autênticas dos mods instalados, substituindo o banimento genérico de máquinas por uma **política seletiva de recuperação tecnológica**, enriquecendo **188 tabelas de loot** (`common`, `tech` e `vault`, compatíveis com Lootr) e expandindo o livro de quests para **71 capítulos / 610 missões**.

**Escopo preservado:** `pack/lock.json` permanece intacto com **`361` mods** (nenhum mod adicionado ou removido), `10` eras, `14` itens `ascension:*`, `46` receitas base + `8` Fase 14 + `3` datapack, `42` valores positivos de EMC / `97` exclusões, `601` quests anteriores (preservação validada contra `dist/p16/baseline_quest_ids.json`), `43` tipos de estrutura, `168` templates e `36` schematics.

---

## 1. Política seletiva de recuperação tecnológica

Implementada em [tools/audit_structures.py](../tools/audit_structures.py) e aplicada por [tools/structures_p12/tech_integration.py](../tools/structures_p12/tech_integration.py).

- **Permitido (equipamentos 1×1 desenergizados seguros e cascas incompletas):** máquinas e utilitários 1×1 seguros, blocos estruturais de reatores/turbinas (sem controlador/porta ativa), equipamentos genéticos e cercas do Jurassic Reborn, racks digitais (AE2/RS2/CC/Advanced Peripherals), componentes ferroviários/aeronáuticos/subaquáticos/espaciais e mobiliário/culinária/altares mágicos.
- **Estados explícitos para evitar inconsistência de worldgen:**
  - `ae2:crafting_unit` / `ae2:crafting_monitor` → `formed: false`
  - `ars_nouveau:source_jar` → `fill: 0`
  - `farm_and_charm:feeding_trough`, `bakery:cake_display`, `brewery:bar_counter` → `type: none`
  - Exclusão de blocos multiparte do posicionamento genérico 1×1 (`ad_astra:{steel,iron}_sliding_door`, `vinery:apple_press`, `lightmanscurrency:{vending_machine,atm}`, substituídos por `cash_register` e `display_case`).
- **Proibições rígidas (`audit_structures.py`):**
  - Blocos administrativos/perigosos (`FORBIDDEN_BLOCKS`): `spawner`, `trial_spawner`, `tnt`, blocos de comando, `structure_block`, chunk loaders (`create_power_loader:*`) e `computercraft:computer_command`.
  - Blocos criativos (`CREATIVE_BLOCK_RE`): qualquer ID com segmento `creative`.
  - Namespaces de exploit/endgame (`ENDGAME_EXPLOIT_NAMESPACES`): `projecte`, `draconicevolution`, `avaritia`, `replication`, `industrialforegoingsouls`, `fluxnetworks`, `quarryplus`, `create_power_loader`, `everyminingdimension`, `entangled`, `tesseract`.
  - Multiblocos ativos perigosos (`UNSAFE_MULTIBLOCK_ACTIVE`): `mekanismgenerators:fission_reactor_{port,logic_adapter}`, `mekanismgenerators:fusion_reactor_controller`, `mekanism:{sps_casing,sps_port,supercharged_coil}`, `bigreactors:{basic,reinforced}_reactorcontroller`.
  - Itens bloqueados por `gated_items` da **Era VI+** em `pack/progression/eras.json`.
  - NBT pré-carregado (`Items`, `inventory`, `ForgeCaps`, `Energy`, `Fluid`, `Fuel`, `mekData`, `tank`) fora de baús/jigsaw.
  - **Trava anti-duplicação ProjectE:** qualquer bloco recuperável com `emc > 0` em `pack/config/ProjectE/custom_emc.json` é barrado.

---

## 2. Registro real e integração nas 43 estruturas

[tools/block_states.py](../tools/block_states.py) passou a ler os JARs de `dist/p15/client/mods` **e JARs aninhados `META-INF/jarjar/*.jar`** (`aeronautics`, `offroad`, `simulated`), reconstruindo:

- `dist/p12/blockstates.json`: **`40.354` blocos** reais.
- `dist/p16/item_registry.json`: **`59.939` itens em `231` namespaces**.

Resultado em `pack/structures/manifest.json`: **`43/43` estruturas com equipamentos recuperáveis**, somando **`312` block IDs únicos** distribuídos em **`37` namespaces**:

| Categoria | Estruturas | Exemplos e blocos recuperáveis |
|---|---:|---|
| `terra` | 4 | `field_lab` (25), `industrial_bunker` (27), `aeronautics_hangar` (16), `rail_depot` (9) |
| `mar` | 8 | `abyssal_research_station` (21), `abandoned_port` (21), `ocean_platform` (22), `submerged_atlantis_district` (26), `cargo_shipwreck` (35), `research_vessel_wreck` (34), `crashed_submarine` (31), `coastal_lighthouse_drydock` (28) |
| `genesis` | 8 | `genesis_digsite_lab` (20), `genesis_research_paddock` (22), `genesis_island_complex` (72), `genesis_visitor_center` (56), `genesis_aviary_dome` (61), `genesis_aquatic_lagoon` (39), `genesis_monorail_quarantine` (37), `genesis_predator_isles` (32) |
| `espaco` | 10 | `lunar_crashed_probe` (28), `mars_colony_outpost` (28), `terrestrial_launch_center` (26), `lunar_mining_colony` (25), `venus_atmospheric_lab` (27), `mercury_solar_observatory` (29), `glacio_cryo_outpost` (27), `outer_planets_sanctuary` (26), `orbital_derelict` (28), `mars_biosphere` (28) |
| `urbano` | 7 | `abandoned_modern_city` (26), `residential_suburb` (23), `abandoned_hospital` (27), `shopping_arcade` (21), `metro_station_ruin` (18), `medieval_hamlet` (22), `industrial_village` (23) |
| `industrial` | 6 | `abandoned_nuclear_plant` (48), `oil_refinery_complex` (40), `automotive_factory` (31), `deep_mining_shaft` (41), `hydroelectric_dam` (40), `abandoned_data_center` (29) |

**Namespaces integrados (ocorrências em `recoverable_equipment`):** `jurassicreborn` (293), `immersiveengineering` (208), `ad_astra` (133), `mekanism` (75), `hybrid_aquatic` (70), `ae2` (69), `farmersdelight` (60), `create_submarine` (45), `computercraft` (37), `create_high_seas` (33), `pneumaticcraft` (30), `modern_industrialization` (27), `ad_astra_giselle_addon` (20), `bakery` (17), `oritech` (16), `railways` (15), `enderio` (14), `lightmanscurrency` (13), `productivebees` (11), `aeronautics` (10), `industrialforegoing` (10), `adastraplanets` (10), `ars_nouveau` (9), `bellsandwhistles` (9), `farm_and_charm` (8), `mekanismgenerators` (8), `refinedstorage` (7), `advancedperipherals` (5), `simulated` (5), `brewery` (5), `bigreactors` (5), `create_flight_control` (4), `botania` (3), `createpropulsion` (3), `simplylight` (3), `vinery` (3) e `offroad` (2).

Destaques arquitetônicos preservados: a integração posiciona equipamentos encostados em paredes internas cobertas (preservando baús, portas, escadas e blocos jigsaw), além de upgrades contextuais como cercas elétricas `jurassicreborn:{med,high}_security_fence_wire` em recintos paleontológicos e racks AE2/RS2/CC em centros de dados.

---

## 3. Loot temático estratificado

Implementado em [tools/structures_p12/loot_p16.py](../tools/structures_p12/loot_p16.py) e conectado a [tools/generate_structures.py](../tools/generate_structures.py).

- **Cobertura:** **`188` tabelas de loot enriquecidas** (`115` legadas + `73` da Fase 12) preservando todos os marcos, fósseis e `launch_pad` originais. Em `pack/kubejs/data/ascension/loot_table/chests/` existem **`192` JSONs** no total — os `4` arquivos adicionais são bônus legados (`mars_bonus`, `moon_bonus`, `ocean_bonus`, `ruins_bonus`).
- **Estratificação por camada (classificação sobre os 192 arquivos):** `common` (`121`: `86` legadas + `35` p12), `tech` (`44`: `26` legadas + `18` p12) e `vault` (`27`: `7` legadas + `20` p12).
- **Famílias temáticas:** `mar` (39), `genesis` (33), `urbano` (29), `espaco_fora` (28), `industrial` (27), `rail` (13), `nuclear` (6), `aero` (5), `magic_farm` (5), `datacenter` (4) e `espaco_terra` (3).
- **Segurança:** compatível com Lootr / multiplayer, sem itens de endgame extremo nem bypass dimensional.

---

## 4. Quests de recuperação tecnológica

- [tools/questbook_data/p12_expeditions.py](../tools/questbook_data/p12_expeditions.py): 4 pistas atualizadas (usina nuclear, data center, santuário de planetas externos e centro de visitantes Genesis) refletindo os equipamentos reais recuperáveis.
- [tools/questbook_data/p16_salvage_recovery.py](../tools/questbook_data/p16_salvage_recovery.py) → capítulo opcional `recuperacao_tecnologica.snbt` (`Expedições · Recuperação Tecnológica`) com **`9` quests PT-BR** (1 guia de desmontagem segura + 8 checklists opcionais cobrindo máquinas industriais, usinas nucleares, equipamentos genéticos, parque próprio, data centers/redes, transporte ferroviário/aéreo/espacial, salvamento subaquático e base integrada).
- **Totais do livro:** `9` grupos lógicos (`10` no runtime), **`71` capítulos**, **`610` quests acíclicas**, `14` `quest_links` e `7` tabelas de recompensa.

---

## 5. Validações executadas

### Auditorias offline e empacotamento
- `python3 tools/generate_structures.py`: `43` tipos, `168` templates, `36` schematics, `188` tabelas enriquecidas.
- `python3 tools/generate_questbook.py`: `9` grupos, `71` capítulos, `610` quests, `14` links, `7` tabelas.
- `python3 tools/audit_structures.py`: **`PASSED`** (`43/43` com equipamentos recuperáveis, `0` blocos proibidos, `0` tampas de baú bloqueadas, `0` erros).
- `python3 tools/audit_progression.py`: **`PASSED`** (`10` eras, `46 + 8 + 3` receitas, `71` capítulos, `610` quests acíclicas, `689` referências de item únicas, `97` exclusões EMC, `0` erros).
- `python3 tools/visualizador/build.py`: **`203` construções** em `dist/visualizador/index.html` (`1.124/1.162` texturas locais).
- `python3 tests/release.py`: **`OK`** (4 perfis reproduzíveis, separação cliente/servidor e backup).

### Servidor dedicado isolado (`dist/p16-hotfix/server`, `328` JARs, **Overworld normal** pós-hotfix)

> [!NOTE]
> Os dois runs iniciais da Fase 16 em Overworld normal falharam devido ao conflito pré-existente `Botania Revived 3.0.10` × `Productive Bees 13.13.0` (ver seção 6). Após o hotfix para **`productivebees-1.21.1-13.14.0.jar`** (CurseForge `377897`/`8987967`), toda a bateria foi reexecutada em **Overworld normal** (`level-type=minecraft:normal`, `spawn-animals=true`, `spawn-monsters=true`, sem desativar mobs).

- **`dist/p16-hotfix/server_overworld.log` (`exit 0`):**
  - `SERVER DONE in 70.5s!`
  - `Loaded 2/2 KubeJS startup scripts in 0.364 s with 0 errors and 0 warnings`
  - `Loaded 4/4 KubeJS server scripts in 0.021 s with 0 errors and 0 warnings`
  - `Added 55 recipes, removed 17 recipes, modified 14 recipes, with 0 failed recipes`
  - `Loaded 9 datapack stage definitions`
  - `FTB Quests: Loaded 10 chapter groups, 71 chapters, 610 quests, 7 reward tables`
  - **Polinização ativa em Overworld normal (`AscensionBeeTest` em jardim de vidro com flores vanilla + Botania + `beehive`):**
    - Aos `40s`: 1/4 abelhas em chunk `[0, 0]` travou `flower_pos: [I; 3, 180, -2]` (`botania:white_mystical_flower`).
    - Após o estresse de Chunky + 8 estruturas: **4/4 abelhas** travaram `flower_pos` em flores do Botania: `[I; -2, 180, 1]` (`botania:cyan_mystical_flower`), `[I; 2, 180, 1]` (`botania:endoflame`), `[I; -2, 180, 1]` (`botania:cyan_mystical_flower`) e `[I; 3, 180, -2]` (`botania:white_mystical_flower`), com **`0` `ClassCastException`**.
  - **Pré-geração Chunky (Overworld real):** `961 chunks` em `46s` (`Done=True`) com biomas e mobs/abelhas naturais ativos.
  - **8/8 `/loot spawn` concluídos:** `7, 8, 6, 10, 6, 7, 6, 7` itens (`p12_nuclear_scenic`, `p12_data_center`, `p12_genesis_genetics`, `p12_atlantis_sanctuary`, `p12_outer_sanctuary`, `structure_field_lab`, `structure_rail_depot`, `structure_aeronautics_hangar`).
  - **8/8 `/place structure` concluídos em Overworld normal:** `abandoned_nuclear_plant` `(0,80,0)`, `abandoned_data_center` `(160,80,0)`, `genesis_visitor_center` `(-160,80,0)`, `medieval_hamlet` `(0,80,160)`, `terrestrial_launch_center` `(0,80,-160)`, `rail_depot` `(140,80,140)`, `aeronautics_hangar` `(-140,80,140)` e `field_lab` `(128,80,-128)`.
  - **`spark tps`:** `*20.0, *20.0, 20.0, *20.0, *20.0` (CPU do processo: `8%`).
  - **`0`** erros pós-boot, `0` erros de `BlockEntity`, `LootDataType` para `ascension:*`, chunk, crash ou watchdog.
- **`dist/p16-hotfix/server_overworld_reopen.log` (`exit 0`):**
  - `SERVER DONE in 56.2s!`
  - `Loaded 2/2 KubeJS startup scripts` e `4/4 KubeJS server scripts` (`0` erros/warnings).
  - `Added 55 recipes, removed 17 recipes, modified 14 recipes, with 0 failed recipes`
  - `Loaded 9 datapack stage definitions`
  - `FTB Quests: Loaded 10 chapter groups, 71 chapters, 610 quests, 7 reward tables`
  - **`spark tps`:** `20.0, 20.0, 20.0, 20.0, 20.0` (CPU do processo: `18%`).
  - **`0`** erros pós-boot, `0` erros de `BlockEntity`/desserialização/recarga de chunks. *(Nota: na consulta imediata no mesmo segundo do `forceload add 0 0` do reopen, `execute if entity` retornou `Test failed`, seja por abelhas dentro da colmeia ou chunk ainda não tickado.)*

*(Logs anteriores em `minecraft:flat` descartável — `dist/p16/server_place.log` `54.9s` e `server_reopen.log` `55.7s` — também encerraram com `exit 0` e `20.0 TPS`.)*

---

## 6. Hotfix de compatibilidade Botania Revived × Productive Bees (RESOLVIDO)

> [!TIP]
> **Incidente original:** durante os testes iniciais da Fase 16 em Overworld normal (`dist/p16/server/crash-reports/crash-2026-12-29_20.32.23-server.txt` e `20.38.59-server.txt`), o servidor sofreu crash ao tickar uma abelha vanilla (`minecraft:bee`):
>
> `java.lang.ClassCastException: class net.minecraft.core.BlockPos$MutableBlockPos cannot be cast to class net.minecraft.world.level.block.state.BlockState`  
> em `Bee$BeePollinateGoal.findNearestBlock(Bee.java:1353)` → `Predicate.lambda$or$2`.
>
> **Causa raiz confirmada via bytecode (`javap`):**
> - `productivebees-1.21.1-13.13.0.jar` (`BeePollinateGoalMixin`) sobrescrevia o campo vanilla `VALID_POLLINATION_BLOCKS` (`Predicate<BlockState>`) com `Predicate<BlockPos>` e passava `MutableBlockPos` diretamente para ele.
> - `Botania-Revived-1.21.1-3.0.10-NeoForge.jar` (`PollinateGoalMixin`) encadeava `.or((BlockState b) -> b.is(BotaniaTags$Blocks.SPECIAL_FLOWERS))` em `VALID_POLLINATION_BLOCKS`, provocando o `ClassCastException`.
>
> **Solução permanente aplicada (prioridade 1 — atualização upstream):**
> - **`Productive Bees`** atualizado de `1.21.1-13.13.0` (Modrinth `jH6iiqkd`) para **`1.21.1-13.14.0`** (CurseForge `377897` / arquivo `8987967`, SHA-512 `5fe34453...135f3`).
> - Verificado via `javap`: a versão `13.14.0` renomeia o campo e o método para **`@Unique PB_VALID_POLLINATION_BLOCKS`** e **`@Unique productivebees$findNearestBlockByBlockPos`**, preservando intacto o `Predicate<BlockState> VALID_POLLINATION_BLOCKS` vanilla usado pelo Botania Revived.
> - Dependências (`productivelib [1.21.1-0.2.0,1.21.1-0.3.0)`, `neoforge [21.1.214,)`) inalteradas. **Ambos os mods preservados**, `361` mods mantidos e **nenhum JAR de terceiro modificado**.
> - Atualizados `pack/catalog.json`, `pack/lock.json` (incluindo dependência de `ModularBees-1.21.1-3.4-neoforge.jar` → `377897`), `docs/lista-de-mods.md` e bundles dos 4 perfis (`tests/release.py`: `OK`).

---

## 7. Verificações manuais pendentes no Minecraft

A validade dos arquivos NBT e a geração em servidor dedicado **não comprovam** o comportamento interativo das máquinas. Permanecem pendentes:

1. **Desmontagem e recuperação em sobrevivência:** quebrar/desmontar máquinas e blocos recuperáveis com a ferramenta apropriada de cada mod (`Create Wrench`, `Mekanism Configurator`, `Yeta Wrench`, `Engineer's Hammer`, etc.) e confirmar drops sem perda de bloco ou duplicação.
2. **Reinstalação e energização:** recolocar equipamentos recuperados na base, fornecer energia/rotação/fluidos e confirmar funcionamento normal em sobrevivência (incluindo blocos `formed: false`, `fill: 0` e cascas incompletas completadas manualmente).
3. **Lootr em multiplayer:** abrir baús `common`, `tech` e `vault` com 2+ contas reais e confirmar instâncias individuais de loot sem repetição/duplicação.
4. **Encaixe visual em terreno natural e ciclo completo de abelhas em sobrevivência:** validar visualmente no cliente gráfico a inserção das estruturas no terreno real, a coerência arquitetônica dos interiores e o ciclo completo de coleta de néctar/mel (`HasNectar: 1b` + retorno à colmeia) com abelhas vanilla e Productive Bees junto a flores do Botania.
5. **Inspeção gráfica do capítulo `Expedições · Recuperação Tecnológica`:** abrir o livro no FTB Quests e confirmar leitura, layout, pré-requisitos e checklists manuais.
