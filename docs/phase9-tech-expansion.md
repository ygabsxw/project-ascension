# Fase 9 — Expansão Tecnológica (`0.9.0`)

Documento de referência da implementação da **Fase 9** de [EXPANSION.md](../Project_Ascension_Documentacao/EXPANSION.md) sobre a base `0.8.0` do **Project Ascension** (`Minecraft 1.21.1` · `NeoForge 21.1.269` · `Java 21`).

> **Escopo:** Todos os `226` mods, `10` eras, `14` itens `ascension:*`, `37` receitas originais da Fase 7, `42` valores explícitos de EMC (`53` exclusões originais), `185` quests originais e `16` modelos estruturais (`11` estruturas + `5` schematics) da `0.8.0` foram preservados integralmente. Nenhum commit automático foi realizado e a Fase 10 não foi iniciada.

---

## 1. Matriz de decisão dos candidatos (`EXPANSION.md` §3)

Foram avaliados todos os candidatos da Fase 9 em fontes oficiais (**Modrinth** e **CurseForge**), com validação de `META-INF/neoforge.mods.toml`, ausência de colisão de `modId` e resolução completa de dependências obrigatórias:

- **Integrados:** **37 novos JARs** (`24` Modrinth + `13` CurseForge) → lock passou de `226` para **`263`** mods.
- **Rejeitados / substituídos:** **7 candidatos** registrados em [pack/catalog.json](../pack/catalog.json).

### 1.1 Mods integrados (37 JARs)

| Mod | Prioridade | Fonte | Project ID | File/Version ID | Versão | Licença | Papel na Fase 9 |
|---|---|---|---|---|---|---|---|
| Flux Networks | P0 | curseforge | `248020` | `6089446` | `8.0.0` | LicenseRef-All-Rights-Reserved | Rede FE sem fio (plugs, points, controller); Era IV |
| LaserIO | P0 | curseforge | `626839` | `5730007` | `1.9.11` | MIT | Logística de itens, fluidos, energia e redstone via lasers |
| Just Dire Things | P0 | curseforge | `1002348` | `7463040` | `1.5.7` | MIT | Máquinas, ferramentas e automação moderna; Era V/VIII |
| Advanced Generators Reforged | P0 | curseforge | `1770293` | `9839313` | `1.7.0.4-mc1.21.1` | MIT | Substituto 1.21.1 NeoForge para Advanced Generators (turbinas/combustíveis) |
| Productive Metalworks | P0 | curseforge | `1184570` | `8558526` | `1.21.1-1.15.1` | LicenseRef-All-Rights-Reserved | Fundição multibloco, ligas e moldes integrados |
| Mekanism: More Machine | P0 | modrinth | `qDJXZJTz` | `ae1a2a65` | `1.21.1-1.4.3` | MIT | Máquinas e linhas avançadas de processamento para Mekanism |
| Applied Mekanistics | P0 | modrinth | `IiATswDj` | `bec4a472` | `1.6.3` | LGPL-3.0-only | Armazenamento e autocrafting químico Mekanism no AE2 |
| Building Gadgets 2 | P0 | curseforge | `298187` | `9310471` | `21.1.1` | MIT | Construção em escala para megafábricas; Copy-Paste em Era IV |
| QuarryPlus | P1 | curseforge | `282837` | `9863029` | `21.1.171` | LGPL-3.0-only | Mineração automatizada (Additional Enchanted Miner); Era V/VI |
| ScalableCatsForce | P1 | curseforge | `320926` | `6737240` | `3.7.1-build-11-with-library` | LGPL-2.1-only | Dependência Scala/Cats obrigatória do QuarryPlus |
| More Mekanism Processing | P1 | modrinth | `fVa04tKz` | `9ceb1b59` | `6.4` | MIT | Processamento estendido de minérios de outros mods no Mekanism |
| Entangled | P1 | modrinth | `rylMOguI` | `15a4b009` | `1.4.1-neoforge-mc1.21` | LicenseRef-All-Rights-Reserved | Acesso remoto a blocos/máquinas respeitando claims; Era V |
| Industrial Foregoing: Souls | P1 | modrinth | `R6YQjhwo` | `ff5def0f` | `1.21-1.10.7` | MIT | Aceleração por almas (beta), limitada por config; Era VI |
| Wireless Chargers | P1 | modrinth | `nCk7Sfz8` | `4decea3c` | `1.1.0-neoforge-mc1.21` | LicenseRef-All-Rights-Reserved | Recarga sem fio de ferramentas e armaduras |
| RFTools Utility | P1 | modrinth | `7n3HbHSE` | `71007ba5` | `1.21-7.0.17` | MIT | Utilidades, teletransporte de Era V+, controle e automação (beta) |
| Modular Force Field System | P1 | modrinth | `Ir9eTVLd` | `2a1b3dfd` | `5.4.44` | LicenseRef-All-Rights-Reserved | Campos de força modulares e contenção; Era VI |
| Tesseract | P1 | modrinth | `OUhp5O2m` | `205f3188` | `1.0.41-neoforge-mc1.21` | LicenseRef-All-Rights-Reserved | Transporte remoto de itens/fluidos/energia (distinto da Tesseract API); Era V |
| Ender Storage | P1 | modrinth | `BbrHg80P` | `5b5fc717` | `2.13.0.191` | MIT | Baús e tanques interdimensionais por canais de cor |
| AE2 Wireless Terminals | P1 | modrinth | `pNabrMMw` | `2c6950e7` | `19.6.1` | MIT | Terminais sem fio unificados para AE2 |
| ME Requester | P1 | modrinth | `E6BFl96N` | `e3a7fdb4` | `1.21.1-1.5.1+neoforge` | LGPL-3.0-only | Manutenção automática de estoque via autocrafting AE2 |
| AE2 Import Export Card | P1 | modrinth | `qelfSMnn` | `1b4fdfe0` | `1.21.1-1.9.1` | MIT | Cartões de importação/exportação para terminais AE2 |
| AE2 Network Analyser | P1 | curseforge | `961856` | `9845453` | `1.21-2.1.6-neoforge` | MIT | Diagnóstico visual de redes e canais AE2 |
| MEGA Cells | P1 | modrinth | `jjuIRIVr` | `ba6fe208` | `4.11.0` | LGPL-3.0-only | Células de armazenamento de alta capacidade para AE2; 256M em Era VIII |
| AE2 Things | P1 | curseforge | `609977` | `5637783` | `1.4.2-beta` | MIT | Células DISK adicionais para AE2 (beta) |
| Refined Storage - Curios Integration | P1 | modrinth | `s6zjL86N` | `c3f92aed` | `1.0.0` | MIT | Integração de grades portáteis RS2 nos slots de Curios |
| Refined Storage - JEI Integration | P1 | modrinth | `VzR5wiLo` | `80872650` | `1.1.0` | MIT | Transferência de receitas JEI no Refined Storage 2 |
| Universal Grid | P1 | curseforge | `536160` | `9574527` | `1.21.1-0.3.3` | MIT | Grade universal sem fio para Refined Storage 2 |
| Refined Types | P1 | modrinth | `WvQIise1` | `ce942174` | `1.21.1-0.3.2` | MIT | Tipos adicionais (energia/souls) para Refined Storage 2 |
| Every Mining Dimension | P1 | modrinth | `CbHJ6nd4` | `9e58659f` | `2.0.0-neoforge-1.21.1` | LicenseRef-All-Rights-Reserved | Substituto 1.21.1 NeoForge para Advanced Mining Dimension; Era V |
| Modular Machinery Reborn | P1 | modrinth | `oPdlqv8D` | `20f7c7aa` | `1.21.1-3.0.27` | LGPL-3.0-only | Base de multiblocos customizados para engenharia e endgame |
| ExperienceLib | P1 | modrinth | `SglcIh0L` | `82a964a6` | `1.21.1-1.2.1` | GPL-3.0-only | Dependência obrigatória de Modular Machinery Reborn |
| Cable Tiers | P2 | modrinth | `UsLNxQgK` | `46cf0423` | `1.21.1-0.7.1` | MIT | Cabos e importadores/exportadores de tier superior para RS2 |
| Modular Bees | P2 | curseforge | `1350380` | `8705124` | `1.21.1-3.4-neoforge` | LGPL-3.0-only | Colmeias multibloco modulares para Productive Bees (também resolveu erro de receita `honeycomb_imperial`) |
| Energy Meter | P2 | modrinth | `MbejSZ2E` | `9bc13968` | `1.21.1-0.6.0+neoforge` | LicenseRef-All-Rights-Reserved | Diagnóstico visual de fluxo FE |
| Trash Cans | P2 | modrinth | `4QrnfueM` | `a44b9b60` | `1.1.3-neoforge-mc1.21` | LicenseRef-All-Rights-Reserved | Descarte compacto de itens, fluidos e energia |
| TrashSlot | P2 | modrinth | `vRYk0bv7` | `ce09d012` | `21.1.11+neoforge-1.21.1` | LicenseRef-All-Rights-Reserved | Slot rápido de descarte no inventário |
| Compact Machines | P2 | curseforge | `224218` | `7621553` | `7.0.81` | MIT | Salas compactas dimensionais para automação |

> **Nota técnica — `Advanced Generators Reforged`:** Foi selecionada a release oficial **`1.7.0.4`** (`file_id 9839313`, 7 dígitos, MIT) em vez de `1.7.0.5` (`10285238`, 8 dígitos), porque [tools/pack.py](../tools/pack.py) formata URLs da CDN do CurseForge como `files/{fid[:4]}/{int(fid[4:])}/` (padrão de 7 dígitos). Essa escolha manteve `tools/pack.py` inalterado e garantiu reprodutibilidade offline/online dos três perfis.

### 1.2 Candidatos rejeitados ou substituídos (7 novos na Fase 9)

| Candidato | Status | Motivo / Substituto |
|---|---|---|
| Mining Gadgets | Rejeitado | Sem release oficial 1.21.1 NeoForge (apenas port Fabric de terceiros). Substituído por `Just Dire Things`, `Meka-Tool` e `QuarryPlus`. |
| Advanced Mining Dimension | Substituído | Sem release oficial 1.21.1 NeoForge. Substituído por `Every Mining Dimension 2.0.0`. |
| Advanced Generators (original bdew) | Substituído | Sem release 1.21.1 NeoForge no repositório original. Substituído por `Advanced Generators Reforged 1.7.0.4`. |
| Construction Wand | Rejeitado | Redundante com `Construction Sticks 1.5.1` já presente e `Building Gadgets 2` adicionado na Fase 9. |
| Modular Powersuits | Rejeitado | Redundante com `MekaSuit`, armaduras `Draconic Evolution`, `Create Jetpack` e `Ad Astra Jet Suit`. |
| Simply Jetpacks 2 | Rejeitado | Redundante com `Create Jetpack 5.2.1`, `MekaSuit` e `Ad Astra Jet Suit`. |
| Expanded AE | Rejeitado | Sobreposição funcional com `ExtendedAE 2.2.41`, `AdvancedAE 1.6.12` e `MEGA Cells 4.11.0`. |

*(Os demais 15 candidatos rejeitados das fases anteriores e o sandbox `Create Cosmonautics` permanecem registrados em [docs/lista-de-mods.md](lista-de-mods.md).)*

---

## 2. Integração de progressão, EMC, receitas, configs e quests

### 2.1 Gates de Era (`pack/progression/eras.json`) — `+20` itens

- **Era IV (`+4`):** `fluxnetworks:flux_plug`, `fluxnetworks:flux_point`, `fluxnetworks:flux_controller`, `buildinggadgets2:gadget_copy_paste`
- **Era V (`+9`):** `entangled:block`, `tesseract:tesseract`, `quarryplus:quarry`, `rftoolsutility:matter_transmitter`, `rftoolsutility:matter_receiver`, `justdirethings:celestigem`, `everyminingdimension:teleport_overworld_mining_dimension`, `everyminingdimension:teleport_nether_mining_dimension`, `everyminingdimension:teleport_end_mining_dimension`
- **Era VI (`+4`):** `industrialforegoingsouls:soul_laser_base`, `industrialforegoingsouls:soul_surge`, `mffs:projector`, `quarryplus:adv_quarry`
- **Era VIII (`+3`):** `justdirethings:eclipsealloy_ingot`, `justdirethings:time_wand`, `megacells:item_storage_cell_256m`

### 2.2 Política de ProjectE / EMC

- Preservação integral da whitelist de **`42` valores explícitos** (`PECore: Registered 42 EMC values.`), sem inferência recursiva e sem vazamento de EMC.
- Exclusões explícitas ampliadas de `53` para **`73`** (`+20` correspondentes aos novos itens gateados da Fase 9) em [pack/config/ProjectE/custom_emc.json](../pack/config/ProjectE/custom_emc.json) (`115` entradas totais).

### 2.3 Receitas interoperáveis KubeJS (`+5` → `42` receitas de progressão)

Todas as `37` receitas da Fase 7 foram preservadas em [01_ascension_progression.js](../pack/kubejs/server_scripts/01_ascension_progression.js). Adicionadas `5` receitas conectando os novos sistemas aos núcleos de era (`ascension:*`):

1. `ascension:flux_controller_p9` → `fluxnetworks:flux_controller` (exige `ascension:electrical_core`)
2. `ascension:entangled_block_p9` → `entangled:block` (exige `ascension:digital_processor`)
3. `ascension:tesseract_p9` → `tesseract:tesseract` (exige `ascension:digital_processor`)
4. `ascension:soul_laser_base_p9` → `industrialforegoingsouls:soul_laser_base` (exige `ascension:industrial_controller`)
5. `ascension:quarryplus_quarry_p9` → `quarryplus:quarry` (exige `ascension:digital_processor`)

### 2.4 Configurações de balanceamento e TPS

- [pack/config/fluxnetworks-server.toml](../pack/config/fluxnetworks-server.toml): `enableChunkLoading = false`, `maximumPerPlayer = 5`.
- [pack/config/industrialforegoingsouls/industrialforegoing-souls-machines.toml](../pack/config/industrialforegoingsouls/industrialforegoing-souls-machines.toml): `ACCELERATION_TICK = 2`, `ENTITIES_ACCELERATION_TICK = 2`, `BLOCK_ACCELERATION_TICK = 2` (reduzidos do padrão `4`), `KILL_WARDEN = false`.
- [pack/config/justdirethings-server.toml](../pack/config/justdirethings-server.toml): `minimum_machine_tick_speed = 4` (aumentado do padrão `1`).

### 2.5 Trilhas didáticas de quests (PT-BR)

As `185` quests originais e seus IDs 64-bit foram preservados em `tools/questbook_data/`. Em [group_04_tech.py](../tools/questbook_data/group_04_tech.py) foram adicionados **2 novos capítulos (`+17` quests)** → **`7` grupos, `30` capítulos, `202` quests, `14` links e `4` reward tables**:

- `tech_p9_redes_logistica` (`9` quests) — *Plugs, Points e recarga sem fio em qualquer dimensão* (Flux Networks, LaserIO, Entangled, Tesseract, Ender Storage, Wireless Chargers, Trash Cans/TrashSlot, Energy Meter, Building Gadgets 2).
- `tech_p9_industria_ae_rs` (`8` quests) — *Derreta minérios, faça ligas e molhe peças em moldes* (Productive Metalworks, Advanced Generators Reforged, Mekanism addons, Applied Mekanistics, AE2/RS2 extensões, QuarryPlus, Every Mining Dimension, IF Souls, MFFS, Compact Machines, Modular Machinery Reborn, Modular Bees).

*(As IDs de itens utilizadas foram conferidas contra `2.233` IDs reais extraídos de `34` namespaces em `dist/p9/dumps/p9_items.json` e validadas por `tools/audit_progression.py`.)*

---

## 3. Comparativo quantitativo: Baseline `0.8.0` vs Fase 9 (`0.9.0`)

Hardware: **Mac Apple M5 (16 GB RAM, ARM64)** · Java `21.0.13.1+2-LTS` · NeoForge `21.1.269` · Minecraft `1.21.1`.

| Métrica | Baseline `0.8.0` | Fase 9 (`0.9.0`) | Observação |
|---|---:|---:|---|
| JARs no lock | `226` | **`263`** (`+37`) | 24 Modrinth + 13 CurseForge |
| Perfil `core` (cliente / servidor) | `225 / 217` | **`262 / 254`** | Exclui Distant Horizons |
| Perfil `visual` (cliente / servidor) | `226 / 217` | **`263 / 254`** | Inclui Distant Horizons |
| Perfil `fallback` (cliente / servidor) | `224 / 216` | **`261 / 253`** | Exclui DH e SSRD |
| Capítulos / Quests FTB | `28 / 185` | **`30 / 202`** (`+2 / +17`) | 7 grupos, 4 reward tables |
| Exclusões explícitas de EMC | `53` | **`73`** (`+20`) | Whitelist de **`42`** valores preservada |
| Receitas `KubeJS` encontradas / adicionadas | `59.259 / 38` | **`62.533 / 43`** | `0` falhas KubeJS em servidor e cliente |
| Receitas carregadas (`RecipeManager`) | `60.031` | **`63.310`** (`+3.279`) | Inclui novos mods + 5 receitas P9 |
| Boot servidor dedicado (`Done`) | `14.149 s` | `14.868 s` (final) / `11.716 s` (reabertura) | `server_boot.log`: `14.277 s` |
| `TPS` servidor dedicado (spark) | `20.0` | **`*20.0, *20.0`** (5s/10s) | 1m `14.6` durante reload; 15m `19.52` |
| `MSPT` servidor dedicado (min/med/p95/max) | — | **`4.6 / 7.5 / 10.8 / 25.6 ms`** (10s) | CPU processo: `6%` (10s), `15%` (1m) |
| Cliente M5 — Menu (`SoundEngine`) | `~64 s` frio / `~42 s` quente | **`~85 s`** (`dist/p9/client_core.log`) | Instância isolada `0.9.0-core`, `-Xms2G -Xmx9G -XX:+UseStringDeduplication` |
| Cliente M5 — Entrada no mundo (`logged in`) | `~146 s` frio / `~124 s` quente | **`~178 s`** (`14:02:34`) | `PECore: 42 EMC values (39 ms)` |
| Cliente M5 — Indexação JEI | `1.487 min` (`~89 s`) | **`1.202 min` (`~72 s`)** | `0` OOM, `0` crashes, `0` erros mixin |

### Validações executadas

- **Servidor dedicado (`dist/p9/server_final.log` e `dist/p9/server_reopen.log`):**
  - `10/10` blocos novos da Fase 9 colocados e persistidos (`Changed the block at` → `Test passed` na reabertura).
  - Erro pré-existente `productivebees:centrifuge/modularbees/honeycomb_imperial` **resolvido** com a adição de `Modular Bees`.
  - Dimensões novas `everyminingdimension:*` e `compactmachines:compact_world` inicializadas e salvas normalmente.
- **Cliente gráfico isolado Apple M5 (`dist/p9/client_core.log`):**
  - `GL info: Apple M5 GL version 4.1 Metal - 91.7, Apple`.
  - `KubeJS Startup` (`2/2`), `Client` (`2/2`) e `Server` (`3/3`): `0 errors, 0 warnings`.
  - `Modular Machinery Reborn` (`AthenaFactoryManagerMixin`) carregou sem erro de mixin no cliente.
  - `0` ocorrências de `OutOfMemoryError`, `CrashReport`, `FATAL`, `MixinApplyError` ou `InvalidInjectionException`.

---

## 4. Limitações conhecidas e testes manuais pendentes

- **Avisos de terceiros não bloqueantes observados nos logs:**
  - `quarryplus:textures/models/armor/elecArmor_layer_1.png` (caminho com maiúscula no JAR do QuarryPlus, ignorado pelo carregador de recursos).
  - `ccl__enderstorage:shaders/core/shaders/core/starfield.{vsh,fsh}` (aviso do scanner de shaders do Veil).
  - `moremekanismprocessing`: avisos de receitas opcionais para minérios ausentes no pack.
  - Erros pré-existentes de `garnished`/`create` e `Sable`/`Copycats` mantidos da `0.8.0`.
- **Loot tables pré-existentes das revisões pós-0.8.0 (fora do escopo da Fase 9):** `client_core.log` e `server_final.log` registraram erros de parse em `ascension:chests/{dig_horn,dig_neck,park_giants,park_swamp,park_canyon,park_raptors}` (ex.: `jurassicreborn:triceratops_horn_fossil` desconhecido). Fase 9 não alterou estruturas nem loot tables; corrigir na revisão de estruturas / Fase 12.
- **Verificações interativas manuais pendentes em jogo:**
  - Interface visual e vinculação de canais de **Flux Networks**, **Ender Storage**, **Tesseract** e **AE2/RS2 Wireless Terminals**.
  - Teleporte e renderização interna de salas do **Compact Machines**.
  - Pré-visualização de colagem e uso de **Building Gadgets 2**.
  - Aceleração real e consumo de almas de **Industrial Foregoing: Souls** e **Just Dire Things** em base industrial com carga sustentada.
  - Teste cooperativo real (dois jogadores) e testes em Windows / importação gráfica no Prism.
