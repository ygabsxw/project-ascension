# Fase 10 — Natureza, Magia, Decoração e Qualidade de Vida (`0.9.0`)

Documento de referência da implementação da **Fase 10** de [EXPANSION.md](../Project_Ascension_Documentacao/EXPANSION.md) sobre a base `0.9.0` (Fase 9) do **Project Ascension** (`Minecraft 1.21.1` · `NeoForge 21.1.269` · `Java 21`).

> **Escopo:** Todos os `226` mods da `0.8.0`, os `37` mods da Fase 9, as `10` eras, os `14` itens `ascension:*`, as `42` receitas de progressão anteriores, os `42` valores explícitos de EMC (`73` exclusões anteriores), as `202` quests anteriores e os `16` modelos estruturais (`11` estruturas + `5` schematics) foram preservados integralmente. Nenhum commit automático foi realizado e a Fase 11 não foi iniciada.

---

## 1. Matriz de decisão dos candidatos (`EXPANSION.md` §4)

- **Integrados:** **78 novos JARs** (`59` servidor+cliente / `19` cliente-only) → lock passou de `263` para **`341` mods** (`core`: `340/313`, `visual`: `341/313`, `fallback`: `339/312`).
- **Infraestrutura atualizada:** [tools/pack.py](../tools/pack.py) atualizado para formatar URLs CDN do CurseForge com `fid[:-3]/int(fid[-3:])`, suportando tanto IDs de 7 quanto de 8 dígitos.
- **Rejeitados / substituídos na Fase 10:** **19 candidatos** (incluindo **`Hexerei 0.5.0.3`** por travamento `ServerHangWatchdog` e **`MineJurassic: Hammond's Legacy 1.1.0`** por bloat de `355 MB` e atlas `16384×16384`). Total acumulado no catálogo: `38` rejeitados e `1` sandbox (`Create Cosmonautics`).

### 1.1 Mods integrados (78 JARs)

| Mod | Prioridade | Fonte | Project ID | File/Version ID | Versão | Lado | Licença |
|---|---|---|---|---|---|---|---|
| Serene Seasons | P0 | modrinth | `e0bNACJD` | `6b98eb4e` | `10.1.0.9` | Ambos | LicenseRef-All-Rights-Reserved |
| GlitchCore | P0 | modrinth | `s3dmwKy5` | `e3d4bb80` | `2.1.0.2` | Ambos | LicenseRef-All-Rights-Reserved |
| [Let's Do] Farm & Charm | P1 | modrinth | `HJetCzWo` | `116d6984` | `1.1.32` | Ambos | LicenseRef-Custom |
| [Let's Do] Bakery | P1 | modrinth | `oNB5jhlA` | `6eb1920c` | `2.1.12` | Ambos | LicenseRef-Custom |
| [Let's Do] Candlelight | P1 | modrinth | `qwbArkQk` | `a390938d` | `2.1.17` | Ambos | LicenseRef-Custom |
| [Let's Do] Beachparty | P1 | modrinth | `GyKzAh3l` | `6218123d` | `2.1.7` | Ambos | LicenseRef-custom |
| [Let's Do] Brewery | P1 | modrinth | `b7NV2plI` | `6803e920` | `2.1.15` | Ambos | LicenseRef-Custom |
| [Let's Do] Camping | P1 | modrinth | `uJXTNuf0` | `083a1324` | `2.1.7` | Ambos | LicenseRef-All-Rights-Reserved |
| My Nether's Delight | P1 | modrinth | `O53VhQoZ` | `9c54439d` | `1.10.4.1` | Ambos | LicenseRef-All-Rights-Reserved |
| End's Delight | P1 | modrinth | `yHN0njMr` | `0613a535` | `2.6.1+neoforge.1.21.1` | Ambos | MIT |
| Ocean's Delight | P1 | modrinth | `DGiq4ZSW` | `2246edd8` | `1.0.4` | Ambos | MIT |
| Ecologics | P1 | modrinth | `NCKpPR0Z` | `b3ad6855` | `2.3.12-NeoForge` | Ambos | LicenseRef-Multiple |
| Friends&Foes | P1 | modrinth | `BOCJKD49` | `5d032f01` | `neoforge-5.0.9+mc1.21.1` | Ambos | CC-BY-NC-ND-4.0 |
| Critters and Companions | P1 | modrinth | `Yd4wb5wZ` | `ee830e3e` | `2.7.1` | Ambos | LicenseRef-All-Rights-Reserved |
| YetAnotherConfigLib (YACL) | P1 | modrinth | `1eAoo2KR` | `fe270c9f` | `3.8.2+1.21.1-neoforge` | Ambos | LGPL-3.0-or-later |
| Animal Feeding Trough | P2 | modrinth | `bRFWnJ87` | `6c29bbea` | `1.1.2+1.21(.1)-neoforge` | Ambos | MIT |
| Redomesticate | P2 | modrinth | `4QTKALKe` | `9b9186c9` | `3.0.0+1.21.1-neoforge` | Ambos | GPL-3.0-only |
| Ars Creo | P1 | modrinth | `fZ324GMc` | `22a6afd4` | `5.4.0` | Ambos | LicenseRef-All-Rights-Reserved |
| Ars Énergistique | P1 | modrinth | `IJI3QuK8` | `e46e7cf5` | `2.1.1-beta` | Ambos | LGPL-3.0-only |
| Ars Additions | P1 | modrinth | `GYK6Gk8R` | `ce2440b6` | `21.3.0` | Ambos | LGPL-3.0-only |
| Cataclysm: Spellbooks | P1 | modrinth | `3FEg0A8D` | `0ebfb1fe` | `1.1.11-1.21` | Ambos | LGPL-2.1-only |
| Ace's Spell Utils | P1 | modrinth | `7Jy4rK9m` | `1890b948` | `1.2.7.5-1.21.1` | Ambos | MIT |
| AzureLib | P1 | modrinth | `7zlUOZvb` | `2347eee9` | `3.2.17` | Ambos | MIT |
| Reliquary Reincarnations | P1 | modrinth | `fQO83PId` | `d4d78e69` | `1.21.1-2.0.88.1619` | Ambos | LicenseRef-All-Rights-Reserved |
| Nature's Aura | P1 | modrinth | `4cJkN3aF` | `58e4f9a0` | `41.10` | Ambos | MIT |
| The Bumblezone | P1 | modrinth | `38tpSycf` | `6c1b166e` | `7.20.5+1.21.1-neoforge` | Ambos | LicenseRef-All-Rights-Reserved |
| The Undergarden | P1 | modrinth | `Ejfl5qDL` | `394e6cde` | `0.9.7` | Ambos | LicenseRef-All-Rights-Reserved |
| Deep Aether | P1 | modrinth | `gcHIih5B` | `2cffdb08` | `1.21.1-1.1.5.1` | Ambos | LGPL-3.0-only |
| YUNG's Bridges | P1 | modrinth | `Ht4BfYp6` | `18099c2d` | `1.21.1-NeoForge-5.1.1` | Ambos | LGPL-3.0-only |
| YUNG's Extras | P1 | modrinth | `ZYgyPyfq` | `62833733` | `1.21.1-NeoForge-5.1.1` | Ambos | LGPL-3.0-only |
| Macaw's Holidays | P1 | modrinth | `rH20L2Lp` | `fbe2d223` | `1.1.2` | Ambos | LicenseRef-All-Rights-Reserved |
| Decorative Blocks Reborn | P1 | modrinth | `hNxmWV9g` | `6e409028` | `6.0.3` | Ambos | MIT |
| Supplementaries Squared | P1 | modrinth | `dCCkNFwE` | `0bb8aa05` | `1.21-1.2.19` | Ambos | LicenseRef-All-Rights-Reserved |
| Lightman's Currency | P1 | modrinth | `wvMc8AJt` | `bb16d428` | `1.21-2.3.0.6` | Ambos | Apache-2.0 |
| Exposure | P1 | modrinth | `hB899VmG` | `6964c32c` | `1.9.21` | Ambos | MIT |
| AmbientSounds | P1 | modrinth | `fM515JnW` | `79d620ef` | `6.4.1` | Cliente | LGPL-3.0-only |
| CreativeCore | P1 | modrinth | `OsZiaDHq` | `55c1844b` | `2.13.59` | Cliente | LGPL-3.0-only |
| Sound Physics Remastered | P1 | modrinth | `qyVF9oeo` | `e6e44dad` | `neoforge-1.21.1-1.5.5` | Cliente | GPL-3.0-only |
| Falling Leaves (NeoForge) | P1 | modrinth | `2JAUNCL4` | `c1ae4a2c` | `1.21.1-2.6.0` | Cliente | LGPL-3.0-only |
| Particular Reforged | P1 | modrinth | `pYFUU6cq` | `969f2110` | `1.6.3` | Cliente | LGPL-3.0-only |
| Visuality: Reforged | P1 | modrinth | `z13R7Et1` | `9786f023` | `3.0.0` | Cliente | MIT |
| Snow! Real Magic! | P2 | modrinth | `iJNje1E8` | `f43fad54` | `12.2.11+neoforge` | Ambos | MIT |
| Kiwi | P2 | modrinth | `ufdDoWPd` | `493b8007` | `15.8.9+neoforge` | Ambos | MIT |
| Simple Voice Chat | P0 | modrinth | `9eGKb6K1` | `3b2001d8` | `neoforge-1.21.1-2.6.22` | Ambos | LicenseRef-All-Rights-Reserved |
| Better Advancements | P1 | modrinth | `Q2OqKxDG` | `870521cf` | `0.4.3.21` | Cliente | LicenseRef-Dont-Be-a-Jerk |
| Advancement Plaques | P1 | modrinth | `9NM0dXub` | `829d33e7` | `1.6.8` | Cliente | CC-BY-NC-ND-4.0 |
| Iceberg | P1 | modrinth | `5faXoLqX` | `684ec83e` | `1.3.3` | Ambos | CC-BY-NC-ND-4.0 |
| Prism | P1 | modrinth | `1OE8wbN0` | `1ae6f7be` | `1.0.11` | Cliente | CC-BY-NC-ND-4.0 |
| BetterF3 | P1 | modrinth | `8shC1gFX` | `8fa17df2` | `11.0.3` | Cliente | MIT |
| Inventory Profiles Next | P1 | modrinth | `O7RBXm3n` | `b09d7c08` | `neoforge-1.21.1-2.2.5` | Cliente | AGPL-3.0-or-later |
| libIPN | P1 | modrinth | `onSQdWhM` | `baab9e8c` | `neoforge-1.21.1-6.6.3` | Cliente | AGPL-3.0-or-later |
| Crafting Tweaks | P1 | modrinth | `DMu0oBKf` | `b6252039` | `21.1.11+neoforge-1.21.1` | Ambos | LicenseRef-All-Rights-Reserved |
| Shulker Box Tooltip | P1 | modrinth | `2M01OLQq` | `bddbccd6` | `5.1.9+1.21.1-neoforge` | Cliente | MIT |
| Just Enough Resources (JER) | P1 | modrinth | `uEfK2CXF` | `f1826764` | `1.6.0.57` | Cliente | LicenseRef-Dont-Be-a-Jerk |
| Just Enough Professions (JEP) | P1 | modrinth | `kB56GtWA` | `b97a7420` | `4.0.5` | Ambos | MIT |
| Just Enough Breeding (JEBr) | P1 | modrinth | `9Pk89J3g` | `f75b1bc6` | `3.3.1` | Cliente | MIT |
| JEI Integration: Reborn | P1 | modrinth | `hh0hqGM2` | `56b0d130` | `1.0.2` | Cliente | MIT |
| FancyMenu | P2 | modrinth | `Wq5SjeWM` | `9433f75f` | `3.11.2-1.21.1-neoforge` | Cliente | LicenseRef-DSMSLv3.1 |
| Konkrete | P2 | modrinth | `J81TRJWm` | `97771eb2` | `1.9.9-1.21-neoforge` | Cliente | Apache-2.0 |
| Melody | P2 | modrinth | `CVT4pFB2` | `e83052a9` | `1.0.10-1.21-neoforge` | Cliente | MIT |
| MineColonies | P0 | curseforge | `245506` | `10564905` | `minecolonies-1.1.1457-1.21.1-snapshot` | Ambos | GPL-3.0-only |
| Structurize | P0 | curseforge | `298744` | `10458531` | `structurize-1.0.840-1.21.1` | Ambos | GPL-3.0-only |
| Domum Ornamentum | P0 | curseforge | `527361` | `9394376` | `domum-ornamentum-1.0.237-snapshot-main` | Ambos | LGPL-3.0-only |
| BlockUI | P0 | curseforge | `522992` | `9137005` | `blockui-1.0.212-1.21.1-snapshot` | Ambos | LGPL-3.0-only |
| Multi-Piston | P0 | curseforge | `303278` | `7097877` | `multipiston-1.2.58-1.21.1` | Ambos | LGPL-3.0-only |
| MrCrayfish's Furniture: Refurbished | P0 | curseforge | `897116` | `7473565` | `refurbished_furniture-neoforge-1.21.1-1.0.22` | Ambos | MIT |
| Framework | P0 | curseforge | `549225` | `7530361` | `framework-neoforge-1.21.1-0.13.11` | Ambos | LGPL-2.1-only |
| Ars Elemental | P1 | curseforge | `561470` | `10384458` | `ars_elemental-1.21.1-0.7.12.4` | Ambos | LGPL-3.0-only |
| Ice and Fire Community Edition | P1 | curseforge | `1040076` | `10680262` | `IceAndFireCE-1.21.1-neoforge-2.2.4` | Ambos | LGPL-3.0-only |
| Uranus | P1 | curseforge | `1010827` | `10400162` | `uranus-3.0-1.21.1-neoforge` | Ambos | LGPL-3.0-only |
| Jupiter | P1 | curseforge | `1072905` | `7738312` | `jupiter-2.3.7-1.21.1-neoforge` | Ambos | LGPL-3.0-only |
| Botania Revived | P1 | curseforge | `1725641` | `10586591` | `Botania-Revived-1.21.1-3.0.10-NeoForge` | Ambos | LicenseRef-Botania-License |
| Simply Light | P1 | curseforge | `300331` | `6219029` | `simplylight-1.5.3+1.21.1-b4` | Ambos | MIT |
| Additional Lights | P1 | curseforge | `384991` | `6841545` | `additional_lights-neoforge-1.21-2.1.10` | Ambos | MIT |
| FTB Backups 2 | P1 | curseforge | `622737` | `5501351` | `ftbbackups2-neoforge-1.21-1.0.28` | Ambos | LicenseRef-All-Rights-Reserved |
| FTB Filter System | P1 | ftb-maven | `ftb-filter-system-neoforge` | `dev.ftb.mods:ftb-filter-system-neoforge:21.1.5` | `21.1.5` | Ambos | All Rights Reserved |
| FTB Ranks | P1 | ftb-maven | `ftb-ranks-neoforge` | `dev.ftb.mods:ftb-ranks-neoforge:2101.1.5` | `2101.1.5` | Ambos | All Rights Reserved |
| PolyLib | P1 | modrinth | `6lvkzFFj` | `960ae5cf` | `2100.0.3-build.160` | Ambos | BSD-4-Clause |

### 1.2 Candidatos rejeitados ou substituídos na Fase 10 (19 novos)

| Candidato | Status | Motivo técnico / Substituto |
|---|---|---|
| Hexerei (`0.5.0.3`) | Rejeitado | Travou o servidor dedicado por >60s (`ServerHangWatchdog`) em `WoodcutterRecipes.createRecipes()` ao iterar sobre as `82.785` receitas. Não há opção de config nem versão 1.21.1 mais recente. |
| MineJurassic: Hammond's Legacy (`1.1.0`) | Rejeitado | Bloat de `355 MB`, texturas `526×526` não-potência-de-2 degradando mipmaps (`2 → 1`), caminhos inválidos com maiúsculas/espaço (personagens de franquia protegida) e pressão para atlas Metal `16384×16384`. Decoração de parques coberta nativamente por `Jurassic Reborn`, `Domum Ornamentum`, `FramedBlocks`, `Decorative Blocks Reborn`, `Supplementaries²` e `Simply Light`. |
| Dynamic Trees | Rejeitado | Risco de conflito de worldgen com `Regions Unexplored` e custo extra de chunks/LOD no Apple M5. |
| Delightful | Rejeitado | Sem release oficial 1.21.1 NeoForge; culinária coberta por `Farmer's Delight` + addons + coleção `Let's Do`. |
| Untamed Wilds | Rejeitado | Apenas port não oficial inicial; fauna coberta por `Naturalist`, `Alex's Mobs`, `Ecologics`, `Critters` e `Friends&Foes`. |
| Better Animals Plus | Rejeitado | Sem release oficial 1.21.1 NeoForge. |
| Domestication Innovation | Substituído | Sem release oficial 1.21.1 NeoForge; substituído por `Redomesticate 3.0.0`. |
| Blood Magic | Rejeitado | Sem release oficial 1.21.1 NeoForge; coberto por `Neo Vitae` já presente. |
| Blue Skies | Rejeitado | Sem release oficial 1.21.1 NeoForge. |
| Aether: Lost Content | Substituído | Sem release oficial 1.21.1 NeoForge; substituído por `Deep Aether 1.1.5.1`. |
| YUNG's Better Caves | Rejeitado | Omitido para preservar cavernas vanilla / `Alex's Caves` / `Deeper & Darker`. |
| LittleTiles | Rejeitado | Beta com risco de memória/física em veículos `Sable`; coberto por `FramedBlocks` e `Copycats+`. |
| Chisels & Bits | Rejeitado | Risco de explosão de memória de modelos/microblocos e conflitos com `Sable`/`Copycats+`. |
| BlockCarpentry | Rejeitado | Sem release oficial 1.21.1 NeoForge; coberto por `FramedBlocks`. |
| ArchitectureCraft | Rejeitado | Sem release oficial 1.21.1 NeoForge; coberto por `Domum Ornamentum` e `FramedBlocks`. |
| Camera Mod | Rejeitado | Redundante com `Exposure 1.9.21`. |
| Effective | Substituído | Sem release oficial 1.21.1 NeoForge; substituído por `Particular Reforged` e `Visuality: Reforged`. |
| EMI | Rejeitado | Evitada duplicação de indexação junto ao `JEI` padronizado no pack. |
| Better Loading Screen | Rejeitado | Evitado conflito com a janela inicial NeoForge / `FancyMenu`. |

*(Também permanecem rejeitados da `0.8.0` / Fase 9: `Biomes O' Plenty`, `Terralith`, `Incendium`, `[Let's Do] BloomingNature`, `Decorative Blocks` original substituído por `Decorative Blocks Reborn`, e os 7 rejeitados da Fase 9. Lista completa em [docs/lista-de-mods.md](lista-de-mods.md).)*

---

## 2. Configs, otimização de atlas, progressão, EMC, receitas e quests

### 2.1 Poda seletiva do Every Compat (preservando 100% de `0.8.0` / Fase 9)

Sem poda, os novos tipos de madeira, folhas e móveis da Fase 10 elevaram o `Every Compat` de `31.210` (`47,37%`) para **`53.327` blocos compat (`57,55%`)**, dobrando `minecraft:textures/atlas/blocks.png-atlas` para **`16384×16384×4`** e inflando o cache para `2,0 GB`.

- **[pack/config/everycomp-hazardous.toml](../pack/config/everycomp-hazardous.toml):** blacklist pré-registro apenas para tipos/módulos cruzados introduzidos na Fase 10 (`beachparty`, `botania`, `deep_aether`, `domum_ornamentum`, `ecologics`, `iceandfire`, `mynethersdelight`, `naturesaura`, `undergarden`, `ars_elemental`, `mcwholidays`, `ars_additions`, `candlelight`, `suppsquared` e módulos `decorative_blocks`, `friendsandfoes`, `lightmanscurrency`, `refurbished_furniture`). Cada mod continua oferecendo 100% de seus blocos nativos!
- **[pack/config/everycomp-entries.toml](../pack/config/everycomp-entries.toml):** desativa `142` entradas dinâmicas correspondentes (`27/27` seções da Fase 10), enxugando também receitas redundantes (`81.489` → **`71.259`** no servidor).
- **Resultado real medido:** blocos compat voltaram exatamente a **`31.210` (`44,38%`)**, atlas voltou para **`16384×8192×4`** e cache caiu de `2,0 GB` para **`1,2 GB`**.

### 2.2 Configs de anti-frustração, privacidade e segurança

- **[pack/config/sereneseasons/fertility.toml](../pack/config/sereneseasons/fertility.toml):** `seasonal_crops = true`, `out_of_season_crop_behavior = 0` (crescem devagar, nunca morrem/quebram!), `underground_fertility_level = 64`, `crop_tooltips = true`.
- **[pack/config/voicechat/voicechat-server.properties](../pack/config/voicechat/voicechat-server.properties):** `port=24454` (UDP), `bind_address=` (herda `server-ip`), `force_voice_chat=false`, `allow_recording=false`, `spectator_interaction=false`.
- **[pack/config/iceandfire/iaf-common.json](../pack/config/iceandfire/iaf-common.json):** `dragon.griefing = false`, `softBlockGriefing = false`, `tamedGriefing = false`, `explosiveBreath = false`, `destroyBoats = false`, `cyclops.griefing = false`, `seaSerpent.griefing = false`, `worldgen.dangerousDistanceLimit = 1500.0`.
- **[pack/config/ftbbackups2.json](../pack/config/ftbbackups2.json):** `enabled = true`, `backup_cron = "0 0 */2 * * ?"`, `max_backups = 3`, `only_if_players_been_online = true`, `minimum_free_space = 2048`, `preview_dimension = "none"`, `notify_op_only = true`.

### 2.3 Gates opcionais de Era, EMC e receitas KubeJS

- **`pack/progression/eras.json` (`+16` itens opcionais de magia/boss/dimensão; decoração, comida, colônias, voz e QoL livres):**
  - **Era IV (`+2`):** `ars_elemental:mark_of_mastery`, `naturesaura:sky_ingot`
  - **Era V (`+5`):** `botania:terrasteel_ingot`, `botania:alfheim_portal`, `reliquary:alkahestry_tome`, `undergarden:forgotten_ingot`, `deep_aether:stratus_ingot`
  - **Era VI (`+5`):** `naturesaura:depth_ingot`, `reliquary:phoenix_down`, `reliquary:angelic_feather`, `cataclysm_spellbooks:abyss_spell_book`, `cataclysm_spellbooks:ignis_spell_book`
  - **Era VIII (`+4`):** `botania:gaia_ingot`, `iceandfire:dragonsteel_fire_ingot`, `iceandfire:dragonsteel_ice_ingot`, `iceandfire:dragonsteel_lightning_ingot`
- **ProjectE / EMC:** `+20` exclusões explícitas (16 gateados + `lightmanscurrency:coin_{gold,emerald,diamond,netherite}`) → **`93` exclusões** e **`42` valores permitidos** (`135` entradas em `custom_emc.json`), confirmados em runtime (`PECore: Registered 42 EMC values.`).
- **KubeJS (`+4` receitas opcionais interoperáveis → `46` receitas de progressão):** `ascension:starbuncle_wheel_p10`, `ascension:me_source_jar_p10`, `ascension:botania_terra_plate_p10`, `ascension:reliquary_alkahestry_tome_p10`.

### 2.4 Novos capítulos didáticos PT-BR (`+3` capítulos, `+28` quests)

Adicionados em [group_05_06_space_world_magic.py](../tools/questbook_data/group_05_06_space_world_magic.py) → **`6` grupos lógicos (`7` no runtime FTB), `33` capítulos, `230` quests acíclicas, `14` links e `4` reward tables**:

- `world_p10_colonias_estacoes_culinaria` (`10` quests) — MineColonies, Domum Ornamentum, Serene Seasons, Let's Do, Farmer's Delight addons, Ecologics, Friends&Foes, Critters, Animal Feeding Trough, Redomesticate e YUNG's Bridges/Extras.
- `magic_p10_magia_dimensoes` (`10` quests) — Ars Creo/Énergistique/Additions/Elemental, Cataclysm: Spellbooks, Botania Revived, Nature's Aura, Reliquary, Ice and Fire CE (sem griefing), The Bumblezone, The Undergarden e Deep Aether.
- `world_p10_decoracao_qol_voz` (`8` quests) — Sinalização/cercas originais para parques, MrCrayfish Refurbished, iluminação/detalhes, Lightman's Currency, Exposure, Simple Voice Chat, QoL (IPN/Crafting Tweaks/JER/JEP/JEBr) e FTB Admin.

---

## 3. Comparativo quantitativo: Baseline `0.8.0` vs Fase 9 vs Fase 10 (`0.9.0`)

Hardware: **Mac Apple M5 (16 GB RAM, ARM64)** · Java `21.0.13.1+2-LTS` · NeoForge `21.1.269` · Minecraft `1.21.1`.

| Métrica | Baseline `0.8.0` | Fase 9 (`0.9.0`) | Fase 10 (`0.9.0` podado) |
|---|---:|---:|---:|
| JARs no lock | `226` | `263` (`+37`) | **`341`** (`+78`) |
| `core` (cliente / servidor) | `225 / 217` | `262 / 254` | **`340 / 313`** |
| `visual` (cliente / servidor) | `226 / 217` | `263 / 254` | **`341 / 313`** |
| `fallback` (cliente / servidor) | `224 / 216` | `261 / 253` | **`339 / 312`** |
| Capítulos / Quests FTB | `28 / 185` | `30 / 202` | **`33 / 230`** |
| Exclusões explícitas EMC / Valores EMC | `53 / 42` | `73 / 42` | **`93 / 42`** |
| Blocos `Every Compat` | — | `31.210` (`47,37%`) | **`31.210` (`44,38%`)** *(sem poda: `53.327`)* |
| Atlas `blocks.png-atlas` (M5) | — | `16384×8192×4` | **`16384×8192×4`** *(sem poda: `16384×16384×4`)* |
| Cache `dynamic-resource-pack-cache` | — | — | **`1,2 GB`** *(sem poda: `2,0 GB`)* |
| Receitas `RecipeManager` (servidor) | `60.031` | `63.310` | **`71.259`** *(cliente: `72.186`; sem poda: `81.489`)* |
| Boot servidor dedicado (`Done`) | `14,149 s` | `14,868 s` | **`12,239 s`** (`server_pruned2.log`) |
| `TPS` servidor dedicado (`spark`) | `20.0` | `*20.0, *20.0` | **`20.0, 20.0, 20.0, 20.0, 20.0`** (`server_final.log`) |
| CPU processo servidor (10s) | — | `6%` | **`19%`** (sem poda: `31%`) |
| Cliente M5 — Menu (`SoundEngine`) | `~64s` frio / `~42s` quente | `~85s` | **`~103s`** (`14:41:06`) |
| Cliente M5 — Entrada no mundo (`logged in`) | `~146s` frio / `~124s` quente | `~178s` | **`~206s`** (`14:42:49`) |
| Cliente M5 — Indexação JEI | `1,487 min` (`~89s`) | `1,202 min` (`~72s`) | **`1,920 min` (`~115s`)** |
| OOM / Crash / Erros Mixin (M5 `-Xmx9G`) | `0` | `0` | **`0`** (`17/17` mods P10 chave verificados) |

---

## 4. Limitações conhecidas e testes manuais pendentes

- **Avisos de terceiros não bloqueantes observados nos logs:**
  - `PneumaticCraft`: erro de integração opcional PostInit com `Botania Revived` (`me.desht.pneumaticcraft.common.thirdparty.botania.Botania`).
  - `Re:Avaritia`: 2 receitas opcionais de compatibilidade Botania (`botania_creative_pool`, `botania_mana_tablet`) ignoradas por diferença de ID/schema no port Revived.
  - `Just Enough Breeding`: 1 receita opcional com typo (`iceandfire:dragonegg_amythest`).
  - `MineColonies` / `Inventory Profiles Next` / `BetterF3`: avisos menores de caminho de arquivo/sprite (`cartographer_hutblock`, `LICENSE`, `README.md`, `mod icon.png`).
  - `justdirethings`: avisos no startup (`Cannot get config value before config is loaded` quando `BaseHelmet` é consultado cedo).
  - Pré-existentes de fases anteriores: `garnished`/`create`, `Sable`/`Copycats`, `quarryplus`, `Veil`/`EnderStorage` e loot tables `ascension:chests/{dig_horn,dig_neck,park_giants,park_swamp,park_canyon,park_raptors}` (referências `jurassicreborn:*` pós-0.8.0).
- **Testes interativos manuais pendentes em jogo:**
  - Fundação e construção ativa de colônia no **MineColonies** (Supply Camp, Town Hall, builder e caminhos).
  - Microfone, grupos e porta **UDP `24454`** no **Simple Voice Chat** entre duas contas reais.
  - Fotografia, revelação e molduras no **Exposure**.
  - Layout visual do **FancyMenu**, lojas do **Lightman's Currency**, móveis **MrCrayfish Refurbished**, progressão em **Botania Revived**, **Ice and Fire CE**, **The Bumblezone**, **The Undergarden** e **Deep Aether**.
  - Teste em **Windows** e importação gráfica no **Prism Launcher**.
