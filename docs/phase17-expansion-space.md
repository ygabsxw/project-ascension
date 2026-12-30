# Fase 17 — Recuperação de conteúdo, integração espacial e expansão orbital (`0.9.0`)

**Data:** 29/12/2026 · **Plataforma:** Minecraft `1.21.1` · NeoForge `21.1.269` · Java `21` · macOS Apple M5 (16 GB ARM64)  
**Base preservada:** Fases 0–16 + hotfix `Botania Revived 3.0.10 × Productive Bees 1.21.1-13.14.0` (`dist/p17/baseline_quest_ids.json`: `71` capítulos, `610` quests, `14` links).  
**Totais finais:** **`374` mods externos** (`+13`), **`425` entradas no catálogo** (`374` resolvidas, `51` rejeitadas/adiadas), **`49` estruturas naturais** (`174` templates), **`48` schematics Create**, **`204` tabelas de loot de estruturas**, **`78` capítulos / `702` quests PT-BR**, **`221` construções no visualizador**, **`106` exclusões EMC (`42` positivos)**.  
**Perfis (cliente / servidor / índice `.mrpack`):** `core` (`369/338/371`) · `visual` (`372/338/374`) · `fallback` (`368/337/370`) · `cosmonautics` lab (`21/19/21`).

---

## 1. Matriz de status por seção do [FASE_17.md](../Project_Ascension_Documentacao/FASE_17.md)

| Seção | Tema | Classificação | Evidência / Observação |
|---|---|---|---|
| **2.1** | Coexistência Cosmonautics + Aeronautics + Sable + Ad Astra | **Implementada e validada** | `test_both.log` (`exit 0`, `Done 94.2s`), `server_p17_final.log` (`exit 0`), `client_core.log` (`129.5s`, Apple M5); laboratório de `21` mods preservado. |
| **2.2** | Avaliação e integração `Ad Astranautics` | **Implementada com teste manual pendente** | `ad_astranautics-0.2.1-beta.jar` (CF `1837667`/`10117337`) ativo com biblioteca nativa ARM64 Rapier f64 e compat mixins Sodium/ImmediatelyFast. Voo físico real/acoplamento pendente de jogador. |
| **2.3** | Ponte dimensional entre foguetes convencionais e físicos | **Parcial (com teste manual pendente)** | `Ad Astranautics` sobrescreve `data/ad_astra/planets/*.json` apontando órbitas para `ad_astranautics:space` e todas `6/6` dimensões testadas respondem. Transferência de sublevels com inventários/passageiros entre planetas não foi pilotada manualmente em cliente. |
| **2.4** | Integração tecnológica espacial (KubeJS, tags, EMC) | **Implementada e validada** | [04_ascension_phase17_space.js](../pack/kubejs/server_scripts/04_ascension_phase17_space.js): tags unificadas `rocketnautics:rocket_fuel`/`oxidizer`, `8` receitas `ascension:p17_*` (`0` falhas em `server_p17_final.log`), `+9` exclusões `emc: 0` (`106` total). |
| **2.5** | Navegação orbital livre | **Implementada com teste manual pendente** | Dimensão contínua `ad_astranautics:space`, `Cosmonautics: Warp Drive 1.2.1-beta.1` (`hyperspace`/`hyperspace_deep`), `/orbit speed` e `ad_astranautics-server.toml`. Manobras, reabastecimento e retorno exigem teste interativo. |
| **2.6** | Satélites e sondas (`Sputnik` + Lua) | **Implementada com teste manual pendente** | APIs reais inspecionadas (`SputnikPeripheral` e `ThrusterMethods`) e documentadas em quests PT-BR. Execução real de scripts CC:Tweaked em órbita pendente. |
| **2.7** | Megaprojetos orbitais (14 projetos) | **Implementada com teste manual pendente** | Trilha opcional completa no Programa Espacial Ascension + schematics modulares. |
| **2.8** | Estruturas espaciais naturais e loot | **Implementada e validada** | `+6` estruturas (`orbital_relay_satellite`, `orbital_shipyard_berth`, `orbital_fuel_refinery`, `asteroid_mining_rig`, `deep_space_observatory`, `lunar_emergency_bunker`) em `ad_astra:orbit`/Lua + `+12` loot tables; `6/6 /place structure` e `6/6 /loot spawn` (`0` erros `LootrAPI`/`Watchdog`). |
| **2.9** | Schematics espaciais | **Implementada e validada (offline)** | `+12` schematics em [space_schematics_p17.py](../tools/structures_p12/space_schematics_p17.py) (`48` total), `221` construções no visualizador. Montagem prática com Schematicannon pendente. |
| **2.10** | Programa Espacial Ascension (quests PT-BR) | **Implementada e validada** | `+7` capítulos / `+92` quests (`78` capítulos / `702` quests acíclicas), `audit_progression.py` `PASSED`, `rocketnautics:fluid_hose` corrigido para `rocketnautics:hose_anchor`. |
| **2.11** | Eras espaciais (VI–X) | **Implementada e validada** | 10 eras preservadas sem bloqueio artificial inicial e sem bypass EMC. |
| **2.12** | Persistência, multiplayer e desempenho espacial | **Parcial (teste multiplayer/Windows pendente)** | `save-all`/reabertura validada (`20.0 TPS`). 2 contas reais, AeroClaims em órbita, reconexão e Windows 16 GB pendentes. |
| **3** | Biomas, natureza e worldgen | **Implementada e validada** | `+` `Biomes O' Plenty 21.1.0.15`, `[Let's Do] BloomingNature 1.1.15` e `Biolith 3.0.14` (`client+server` com `side_override_reason`); `TerraBlender` + `Biolith` inicializados; Chunky `289` chunks reais em `16s`. |
| **4** | Magia (`Blood Magic`) | **Auditada e mantida** | Sem release oficial WayofTime 1.21.1 NeoForge; `Neo Vitae` + `Botania Revived` (hotfix preservado). |
| **5** | Exploração e dimensões (`Blue Skies`, `Incendium`, `Lost Content`) | **Auditada e mantida** | `Blue Skies` estacionado em 1.20.x; `Incendium 5.4.4` em alpha; `Deep Aether` preservado. |
| **6** | Fauna e pré-história (`UP2`, `Hammond's Legacy`) | **Implementada e validada** | `+` `Unusual Prehistory 2 2.0.0-beta4` + `Sinew 1.5.0`; `Hammond's Legacy` mantido rejeitado (`355,02 MB` / texturas `526×526`). |
| **7** | Tecnologia e veículos (`Thermal`, `AllTheOres`) | **Auditada e mantida** | Sem release oficial TeamCoFH 1.21.1 NeoForge; GregTech permanece fora por design. |
| **8** | Arquitetura e decoração | **Auditada e preservada** | `Decorative Blocks Reborn 6.0.3` já estava `resolved` no lock; `FramedBlocks`/`Copycats+`/`Chipped`/`Domum Ornamentum` preservados. |
| **9** | Shaders e otimização | **Implementada e validada (`core`) / teste visual pendente (`Iris`)** | `+` `Lithium 0.15.4` (overrides nativos do Sable), `ImmediatelyFast 1.6.16` (safe no Apple M5 + compat Ad Astranautics), `ServerCore 1.5.19` (`server-only`); `Iris 1.8.14-beta.1` + `Iris Flywheel Compat 2.4.0` exclusivos de `visual` (ainda sem sessão gráfica `visual`). |
| **10** | Auditoria completa de `pack/catalog.json` | **Implementada e validada** | `425` entradas auditadas (`374` resolvidas, `51` rejeitadas/adiadas — tabela abaixo). |

---

## 2. Arquitetura espacial e correções aplicadas

### 2.1 Mods espaciais integrados (Lotes 1–2)

| Mod | Versão | Fonte / ID | Licença | Papel |
|---|---|---|---|---|
| Create Cosmonautics | `26.12.310` | Modrinth `micg1iTH` / `ra9FEsE4` | GPL-3.0-or-later | Foguetes físicos (`rocketnautics`), `dimensional_sable 1.0.5`, `SputnikPeripheral`, `ThrusterMethods`, Lua/CC:Tweaked |
| Ad Astranautics | `0.2.1-beta` | CurseForge `1837667` / `10117337` | Mixed | Ponte física Ad Astra + Aeronautics + Sable, Rapier f64 nativo ARM64/x64, `ad_astranautics:space`, `Steel Engine`, compat mixins Sodium/ImmediatelyFast |
| Cosmonautics: Warp Drive | `1.2.1-beta.1` | Modrinth `hS575ieU` / `ZvosD2qK` | MIT | `warp_drive`, `hyper_drive`, `crystal_driver`, dimensões `hyperspace` / `hyperspace_deep`, suporte opcional CC:Tweaked |

- **Decisão crítica (`ad_astranautics:space` × `Lootr`):** `ad_astranautics:space` usa gerador `minecraft:flat` void com `ChunkMapMixin` (`smartSpaceChunkSave`), gerando erros `ILootrBlockEntity` em baús Lootr e Watchdog durante `save-all` quando muitos chunks são forçados. Por isso as estruturas orbitais naturais usam **`ORBITAL_BIOMES = ["ad_astra:orbit"]`**, mantendo `ad_astranautics:space` limpo para voo físico contínuo.
- **Correção `rocketnautics:fluid_hose`:** o item possui `lang`/modelo no JAR `cosmonautics-26.12.310.jar`, mas não é registrado no registry de itens em runtime (`Tried to load invalid item`). Substituído por `rocketnautics:hose_anchor` em [p17_space_program.py](../tools/questbook_data/p17_space_program.py) e [space_p17.py](../tools/structures_p12/space_p17.py) (`0` ocorrências restantes em `pack/` e `tools/`).
- **Correção `Biolith 3.0.14` (`client+server`):** metadados da Modrinth declaravam `client_side: "unsupported"`, mas `[Let's Do] BloomingNature 1.1.15` carrega `BiolithSurfaceBuilder` em `WorldgenRegistry.init()` durante `commonSetup` no cliente (`NoClassDefFoundError` no primeiro boot gráfico). Adicionado `side_override_reason` no [pack/lock.json](../pack/lock.json) mantendo `Biolith` nos dois lados.

### 2.2 APIs reais inspecionadas (Cosmonautics `26.12.310`)

- **`SputnikPeripheral`:** `getBiomeInfo`, `getBiomeName`, `getBiomeColor`, `getGlobalPos`, `getGlobalBiomeName`, `getGlobalBiomeColor`, `getPhysics`, `getDeepSpaceData`.
- **`ThrusterMethods`:** `isActive`, `setActive`, `getThrust`, `setThrust`, `getData`, `getFuelThrottle`, `getGimbal`, `setGimbal`.

### 2.3 Integração KubeJS, EMC, estruturas, schematics e quests

- **KubeJS ([04_ascension_phase17_space.js](../pack/kubejs/server_scripts/04_ascension_phase17_space.js)):** tags `rocketnautics:rocket_fuel` / `rocketnautics:oxidizer` e `8` receitas `ascension:p17_*` (`63` adicionadas, `17` removidas, `14` modificadas, `0` falhas em runtime).
- **ProjectE (`eras.json` → `custom_emc.json`):** `+9` exclusões `emc: 0` (`ad_astranautics:steel_engine`, `rocketnautics:{sputnik,rocket_thruster,booster_thruster,vector_thruster,magnetic_stabilizer,titanium_alloy}`, `cosmowarp:{warp_drive,hyper_drive}`) → `148` entradas (`106` exclusões, `42` positivos).
- **Estruturas naturais ([space_p17.py](../tools/structures_p12/space_p17.py)):** `+6` estruturas (`orbital_relay_satellite`, `orbital_shipyard_berth`, `orbital_fuel_refinery`, `asteroid_mining_rig`, `deep_space_observatory`, `lunar_emergency_bunker`) e `+12` tabelas de loot estratificadas → **`49` tipos, `174` templates, `204` loot tables** (`audit_structures.py`: `PASSED`, `49/49` recuperáveis, `0` erros).
- **Schematics ([space_schematics_p17.py](../tools/structures_p12/space_schematics_p17.py)):** `+12` schematics espaciais modulares (`48` total); visualizador reconstruído com **`221` construções** (`1.138/1.196` texturas locais).
- **Quests PT-BR ([p17_space_program.py](../tools/questbook_data/p17_space_program.py)):** `+7` capítulos / `+92` quests (cobrindo fundamentos, primeiro lançamento, infraestrutura orbital, satélites/Lua, indústria espacial, exploração interplanetária e 14 megaprojetos orbitais) → **`9` grupos (`10` runtime), `78` capítulos, `702` quests acíclicas, `737` referências de itens verificadas** (`audit_progression.py`: `PASSED`, `0` erros).

---

## 3. Adições do Lote 3 (`+10` JARs)

| Mod | Versão | Fonte / ID | Lado | Perfis | Observação |
|---|---|---|---|---|---|
| [Let's Do] BloomingNature | `1.1.15` | Modrinth `4Vno77MY` | Ambos | todos | Biomas, florestas e flores do ecossistema `[Let's Do]` |
| Biolith | `3.0.14` | Modrinth `iGEl6Crx` | Ambos* | todos | `*side_override_reason` (exigido por `BloomingNature` em `commonSetup` no cliente) |
| Biomes O' Plenty | `21.1.0.15` | Modrinth `HXF82T3G` | Ambos | todos | Regiões Overworld (3) e Nether (2) via TerraBlender |
| Unusual Prehistory 2 | `2.0.0-beta4` | Modrinth `KwCqEdeN` | Ambos | todos | Trilha pré-histórica complementar ao `Jurassic Reborn` |
| Sinew | `1.5.0` | Modrinth `iBgzSrdT` | Ambos | todos | Dependência obrigatória de `Unusual Prehistory 2` |
| Lithium | `mc1.21.1-0.15.4-neoforge` | Modrinth `gvQqBUqZ` | Ambos | todos | `Sable` aplica overrides nativos desabilitando mixins conflitantes (`unpushable_cramming`, `chunk_access`, `chunk_ticking`, `tick_scheduler`) |
| ImmediatelyFast | `1.6.16+1.21.1-neoforge` | Modrinth `5ZwdcRci` | Cliente | todos | Compat mixin nativo do `Ad Astranautics`; desativa `fast buffer upload` em GPU Apple automaticamente |
| ServerCore | `1.5.19+1.21.1` | Modrinth `4WWQxlQP` | Servidor | todos | Otimizações de ativação/spawn/tick de servidor |
| Iris Shaders | `1.8.14-beta.1+1.21.1-neoforge` | Modrinth `YL57xq9U` | Cliente | `visual` | Shaders opcionais com Sodium `0.8.15` (fora de `core`/`fallback`) |
| Iris & Oculus Flywheel Compat | `1.21.1+2.4.0-release` | Modrinth `ndHYMY2K` | Cliente | `visual` | Compatibilidade Flywheel/Create com Iris (fora de `core`/`fallback`) |

---

## 4. Evidências reais de execução

| Teste | Log | Resultado |
|---|---|---|
| Coexistência Lote 1 (`Cosmonautics` + `Ad Astranautics` + reabertura) | `dist/p17/space-test/test_both.log`, `test_both_reopen.log` | `exit 0`, `Done 94.2s` / `63.0s`, ARM64 Rapier f64, `6/6` dimensões, `20.0 TPS`, `0` erros |
| Lote 2 (`6/6` estruturas espaciais + `6/6` loot + reabertura) | `dist/p17/space-test/server_lote2.log`, `server_lote2_reopen.log` | `exit 0`, `Done 84.6s` / `57.4s`, `6/6 /loot spawn`, `6/6 /place structure`, `*20.0` / `20.0 TPS`, `0` erros `LootrAPI`/`Watchdog`/`BlockEntity` |
| Servidor final combinado (`338` JARs, Overworld normal) | `dist/p17/final/server_p17_final.log` | `exit 0`, `Done 100.9s`, `Biolith`+`TerraBlender` (`overworld`/`nether`/`aether`), Chunky **`289` chunks em `16s`**, **`4/4` abelhas `AscensionBeeTest`** travaram `flower_pos` `[7, 181, 4]` sem `ClassCastException`, `5/5` KubeJS `0` erros (`63` add / `0` fail), `78` cap. / `702` quests, `20.0, 20.0, *20.0, *20.0, *20.0 TPS` |
| Reabertura servidor final | `dist/p17/final/server_p17_reopen.log` | `exit 0`, `Done 64.9s`, `20.0 TPS`, `0` erros pós-boot |
| Cliente gráfico Apple M5 (`core`, `369` JARs, `9 GiB`) | `dist/p17/final/client_core.log` | `exit 0`, `GL info: Apple M5 GL version 4.1 Metal - 91.7`, `2/2` KubeJS startup + `2/2` client `0` erros, `Biolith`/`Lithium`/`ImmediatelyFast`/`Cosmonautics`/`Ad Astranautics`/`Cosmowarp`/`BOP`/`BloomingNature`/`UP2`/`Sinew` carregados, `Sound engine started` em **`129.5s`**, `alive_after_10s=True`, `0` `FATAL`/`OutOfMemoryError`/`CrashReport`/`MixinApplyError`/`fluid_hose` |
| Validações offline | CLI | `pack.py check` (4 perfis), `audit_progression.py` (`PASSED`), `audit_structures.py` (`PASSED`), `tests/release.py` (`OK`) |

**Observações menores upstream (não bloqueadoras):**
- `unusual_prehistory:blocks/leedsichthys_chunk`: erro de codec de loot table upstream do beta `2.0.0-beta4` no carregamento de datapacks.
- `pneumaticcraft@8.2.24` (`ThirdPartyManager.postInit`): sonda opcional `vazkii/botania/api/BotaniaAPI` não fatal (o pack usa `Botania Revived`).
- `iron431-patreon-service`: timeout HTTP de rede externa no servidor (não afeta gameplay).

---

## 5. Pendências manuais antes de release estável

1. **Voo espacial físico completo em cliente:** lançamento de foguete `Cosmonautics`/`Ad Astranautics`, travessia atmosférica para `ad_astranautics:space`, acoplamento/desacoplamento, pouso na Lua/Marte e retorno preservando geometria, inventários e passageiros.
2. **Salto de dobra (`Cosmowarp`)** e execução real de scripts **Lua (`SputnikPeripheral` / `ThrusterMethods`)** com `CC:Tweaked`.
3. **Montagem de schematics espaciais** via Schematicannon e verificação visual das 6 estruturas em `ad_astra:earth_orbit` e Lua.
4. **Perfil `visual` com shaders (`Iris` + `Iris Flywheel Compat` + `Distant Horizons`)** no Apple M5 e validação de **veículos em movimento com shaders**.
5. **Multiplayer real (2+ contas):** FTB Teams/Chunks, AeroClaims em órbita, Lootr, Simple Voice Chat e reconexão em órbita.
6. **Windows 16 GB (x64 / GPU dedicada)** e importação gráfica do `.mrpack` no **Prism Launcher**.

---

## 6. Auditoria de candidatos rejeitados/adiados (`pack/catalog.json`, `51` entradas)

| Mod | ID | Fonte | Motivo / Decisão |
|---|---|---|---|
| GregTech CEu Modern | `gregtechceu-modern` | modrinth | Exclusão explícita de design (complexidade/redundância). |
| Thermal Expansion | `69163` | curseforge | Fase 17: reavaliado. Sem release oficial TeamCoFH para 1.21.1 NeoForge; papel técnico coberto por Mekanism, Modern Industrialization, Oritech, Ender IO e Industrial Foregoing. |
| Terralith | `8oi3bsk5` | modrinth | Fase 17: reavaliado (v2.6.2 release). Mantido fora porque altera drasticamente relevo/elevação (penhascos e transições abruptas) e dilui Regions Unexplored + Biomes O' Plenty, prejudicando encaixe de estruturas planas, aeroportos e cidades. |
| Incendium | `q9hZRo4d` | modrinth | Fase 17: reavaliado (Modrinth Incendium Legacy ZVzW5oNS v5.4.4 está em alpha após 5.4.3 UNSUPPORTED_PORT). Nether já diversificado por Regions Unexplored + Biomes O' Plenty sem risco de alpha. |
| Decorative Blocks | `t6BIRVZn` | modrinth | Sem arquivo NeoForge 1.21.1 disponível no Modrinth. |
| AllTheOres | `alltheores` | curseforge | Ausente no Modrinth e redundante com Almost Unified + geração nativa dos mods tech. |
| Jurassic Revived | `o8XByMF0` | modrinth | Reserva; não duplicar sistema genético com Jurassic Reborn 1.4.2. |
| Mining Gadgets | `352039` | curseforge | Fase 9: sem release oficial 1.21.1 NeoForge (apenas port Fabric de terceiros). Substituído por Just Dire Things, Meka-Tool e QuarryPlus. |
| Advanced Mining Dimension | `407757` | curseforge | Fase 9: sem release 1.21.1 NeoForge oficial (autor henkelmax manteve em versões antigas). Substituído por Every Mining Dimension 2.0.0. |
| Advanced Generators (original bdew) | `223622` | curseforge | Fase 9: repositório original bdew sem release 1.21.1 NeoForge. Substituído por Advanced Generators Reforged 1.7.0.4. |
| Construction Wand | `construction-wand-rejected-p9` | modrinth | Fase 9: redundante com Construction Sticks 1.5.1 já presente no lock e Building Gadgets 2 adicionado nesta fase. |
| Modular Powersuits | `mBO0J08x` | modrinth | Fase 9: redundante com MekaSuit, armaduras Draconic Evolution, Create Jetpack e Ad Astra Jet Suit já integrados. |
| Simply Jetpacks 2 | `ny77zKza` | modrinth | Fase 9: redundante com Create Jetpack 5.2.1, MekaSuit e Ad Astra Jet Suit. |
| Expanded AE | `ayN3DZKb` | modrinth | Fase 9: sobreposição funcional com ExtendedAE 2.2.41, AdvancedAE 1.6.12 e MEGA Cells 4.11.0 já presentes. |
| MineJurassic: Hammond's Legacy | `pOLWb5Z9` | modrinth | Fase 17: reavaliado (v1.1.0 ainda com 355,02 MB). Mantido rejeitado por bloat extremo, texturas 526x526 não-potência-de-2 degradando mipmaps (2->1) e empurrando atlas Metal para 16384x16384. |
| Hexerei | `IQSOHVhI` | modrinth | Fase 10: removido após ServerHangWatchdog (>60s) em WoodcutterRecipes.createRecipes() com 82.785 receitas no servidor dedicado; sem opção de desativar na config nem release 1.21.1 mais recente. |
| Dynamic Trees | `vdjF5PL5` | modrinth | Fase 10: omitido para evitar risco de conflito de worldgen com Regions Unexplored e custo extra de chunks/LOD no Apple M5. |
| Delightful | `637529` | curseforge | Fase 10: sem arquivo oficial 1.21.1 NeoForge disponível; culinária coberta por Farmer's Delight + My Nether's/End's/Ocean's Delight + coleção Let's Do. |
| Untamed Wilds | `cpzGS4Om` | modrinth | Fase 10: apenas port não oficial inicial; fauna coberta por Naturalist, Alex's Mobs, Ecologics, Critters and Companions e Friends&Foes. |
| Better Animals Plus | `betteranimalsplus-p10` | curseforge | Fase 10: sem release oficial 1.21.1 NeoForge. |
| Domestication Innovation | `591149` | curseforge | Fase 10: sem release oficial 1.21.1 NeoForge; substituído por Redomesticate 3.0.0. |
| Blood Magic | `224791` | curseforge | Fase 17: reavaliado. Sem release oficial WayofTime para 1.21.1 NeoForge (apenas ports comunitários não oficiais); essência vital e rituais cobertos por Neo Vitae já presente no lock. |
| Blue Skies | `312918` | curseforge | Fase 17: reavaliado. Sem release oficial 1.21.1 NeoForge da equipe ModdingLegacy (estacionado em 1.20.1/1.20.4). |
| Aether: Lost Content | `318602` | curseforge | Fase 10: sem release oficial 1.21.1 NeoForge; substituído por Deep Aether 1.1.5.1. |
| YUNG's Better Caves | `Dfu00ggU` | modrinth | Fase 10: omitido para preservar o gerador de cavernas vanilla/Alex's Caves/Deeper & Darker sem risco de alteração drástica de worldgen. |
| LittleTiles | `RCRxC1tD` | modrinth | Fase 10: beta com risco de memória/física em veículos Sable; substituído por FramedBlocks e Copycats+ já integrados. |
| Chisels & Bits | `231095` | curseforge | Fase 10: omitido para evitar explosão de memória de modelos/microblocos e conflitos com Sable/Copycats+; coberto por FramedBlocks e Chipped. |
| BlockCarpentry | `401658` | curseforge | Fase 10: sem release oficial 1.21.1 NeoForge; coberto por FramedBlocks. |
| ArchitectureCraft | `242001` | curseforge | Fase 10: sem release oficial 1.21.1 NeoForge; coberto por Domum Ornamentum e FramedBlocks. |
| Camera Mod | `oiuNWinn` | modrinth | Fase 10: redundante com Exposure 1.9.21 (fotografia realista com câmeras, filmes e álbuns). |
| Effective | `effective-p10` | modrinth | Fase 10: sem release oficial 1.21.1 NeoForge; substituído por Particular Reforged 1.6.3 e Visuality: Reforged 3.0.0. |
| EMI | `fRiHVvU7` | modrinth | Fase 10: omitido para evitar duplicar indexação de receitas junto ao JEI já padronizado no pack. |
| Better Loading Screen | `MEB9vQLj` | modrinth | Fase 10: omitido para evitar conflito com janela inicial NeoForge/FancyMenu. |
| Embeddium | `p15-eval-embeddium` | modrinth/eval | Fase 15: Não empilhar com Sodium 0.8.15 (exigido por Create Deep Seas e SSRD). |
| OptiFine | `p15-eval-optifine` | modrinth/eval | Fase 15: Proprietário e incompatível com Sodium, Flywheel, Sable e Distant Horizons. |
| Rubidium | `p15-eval-rubidium` | modrinth/eval | Fase 15: Descontinuado e incompatível com Sodium 0.8.15. |
| C2ME | `p15-eval-c2me` | modrinth/eval | Fase 15: Experimental; risco de concorrência em worldgen com Sable/estruturas modulares/Ad Astra. |
| More Culling | `p15-eval-more-culling` | modrinth/eval | Fase 15: Adiado: risco de artefatos de oclusão com Copycats+, FramedBlocks, veículos Sable e vidros. |
| Alternate Current | `p15-eval-alternate-current` | modrinth/eval | Fase 15: Adiado: pode alterar ordem de redstone em máquinas Create/contraptions. |
| FastSuite | `p15-eval-fastsuite` | modrinth/eval | Fase 15: Adiado: redundante/risco de conflito com cache de receitas ModernFix + KubeJS. |
| FastWorkbench | `p15-eval-fastworkbench` | modrinth/eval | Fase 15: Adiado: risco de conflito com ModernFix + KubeJS + receitas customizadas. |
| FastFurnace | `p15-eval-fastfurnace` | modrinth/eval | Fase 15: Adiado: benefício marginal sobre ModernFix com risco de edge cases em recipes modded. |
| Noisium | `p15-eval-noisium` | modrinth/eval | Fase 15: Adiado: otimizações de ruído de worldgen podem interferir em dimensões Ad Astra Planets/Undergarden. |
| Observable | `p15-eval-observable` | modrinth/eval | Fase 15: Adiado: spark já cobre profiling de servidor e cliente sem adicionar dependência Kotlin extra. |
| Krypton | `p15-eval-krypton` | modrinth/eval | Fase 15: Sem release oficial NeoForge 1.21.1; KryptonFNP existe como port não oficial omitido. |
| Connectivity | `p15-eval-connectivity` | modrinth/eval | Fase 15: Indisponível na Modrinth para 1.21.1 NeoForge; pode mascarar erros reais de rede. |
| Debugify | `p15-eval-debugify` | modrinth/eval | Fase 15: Sem release oficial NeoForge 1.21.1 na Modrinth. |
| Memory Leak Fix | `p15-eval-memory-leak-fix` | modrinth/eval | Fase 15: Sem release oficial NeoForge 1.21.1 na Modrinth; ModernFix cobre parte dos caches. |
| Smooth Boot Reloaded | `p15-eval-smooth-boot-reloaded` | modrinth/eval | Fase 15: Omitido: desnecessário com JVM Java 21 moderna e ModernFix. |
| LazyDFU | `p15-eval-lazydfu` | modrinth/eval | Fase 15: Obsoleto em 1.21.1 (vanilla já faz compilação lazy de DFU). |
| Let Me Despawn | `p15-eval-let-me-despawn` | modrinth/eval | Fase 15: Adiado: exige lista manual estrita para não remover pets, dinossauros, NPCs e veículos. |
