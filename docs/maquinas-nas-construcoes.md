# Auditoria de Máquinas, Blocos Funcionais e Loot nas Construções

Auditoria completa das construções naturais e tabelas de loot do **Project Ascension** (Minecraft 1.21.1 / NeoForge), baseada no commit `6d9d8e9` da branch `construcoes-tematicas`.

> **Escopo desta entrega:** somente diagnóstico, classificação, substitutos confirmados no registro travado do pack e verificador automático em `tools/`. **Nenhum arquivo `.nbt`, gerador de estrutura, tabela de loot, quest ou mod foi alterado.**

---

## 1. Resumo Executivo e Cobertura

| Indicador | Valor verificado |
|---|---|
| Estruturas de worldgen registradas (`data/ascension/worldgen/structure/`) | **123** |
| Arquivos `.nbt` de worldgen lidos (`data/ascension/structure/`) | **321** (100% lidos; **0** de fora) |
| — Templates ativos em pools/jigsaws | **307** |
| — Templates legados fora de pool ativo (listados no `manifest.json`) | **13** (reportados à parte; `--include-legacy`) |
| — Templates órfãos (`city_sewer_sink.nbt`) | **1** (contém só pedra/asfalto/tubo decorativo — 0 máquinas) |
| Schematics de jogador (`pack/schematics/*.nbt`) | **136** (não nascem no worldgen; excluídos das violações) |
| Tabelas de loot escaneadas (`data/ascension/loot_table/`) | **339** (495 itens únicos) |
| Block Entities (máquinas/tanques/baterias) com itens, energia ou fluido pré-carregados | **0** (verificado nos 321 NBTs) |
| Blocos funcionais / máquinas / componentes caros / armazenamento avaliados | **252** IDs únicos |
| — Classificação **`TROCAR`** (viola etapa ou estoque máximo; substituto validado no lock) | **152** blocos únicos (**17.460** unidades em **93** estruturas) |
| — Classificação **`TIRAR`** (bloco solto acima da etapa) | **1** bloco único (**1** unidade) |
| — Classificação **`MANTER`** (compatível com a etapa de acesso ou apenas em legado espacial) | **99** blocos únicos |
| — Itens marcados como **`[DÚVIDA]`** (dependem de decisão de balanceamento) | **15** em `TROCAR` + **13** em `MANTER` = **28** blocos (+ 1 item de loot) |
| Violações em baús (tabelas de loot acima da etapa de acesso) | **407** ocorrências (**52** itens únicos) — somente propostas |

### Principal achado estrutural (ponto cego do `equipamentos.csv`)

O inventário `equipamentos.csv` e o `tools/structures_p12/tech_integration.py` cobrem apenas as **37 famílias legadas**. Porém, a Fase 19 (`pack/structures/f19/*.json`, prefixo `p19_*`) introduziu dezenas de construções novas no **Overworld sem trava de etapa** — embora o JSON de metadados da F19 traga um campo `"era"` (ex.: `p19_nexus_automation_foundry` = Era 5, `p19_helios_collider` = Era 6, `p19_directorate_site_zero` = Era 9), **o jogador consegue chegar andando no Dia 1 (Era I)** e quebrar controladores de AE2/RS, máquinas Ultimate do Mekanism, painéis solares do MI/Powah e máquinas endgame do Oritech.

### Entidades de bloco (Block Entities) — itens, energia e fluidos guardados

Todos os 321 NBTs foram inspecionados bloco a bloco para tags `nbt` em Block Entities (`Items`, `Energy`, `Fluid`, `mekData`, `ForgeCaps`, `mana`, `source`, `chemicals`, etc.):

- **0 máquinas, tanques, baterias, geradores ou blocos de armazenamento possuem itens, energia (FE/AE), fluido ou químicos pré-carregados.**
- As únicas Block Entities presentes nos 321 NBTs são: **715 baús** (`minecraft:chest`) e **86 barris** (`minecraft:barrel`) com `LootTable`, **458 jigsaws**, **234 placas** (`*_sign`) e **155 estandartes** (`*_banner`).
- O verificador `tools/audit_structure_progression.py` bloqueia automaticamente qualquer Block Entity futura que venha com essas chaves preenchidas.

---

## 2. Metodologia de Etapas (Acesso Real vs. Etapa do Item)

As etapas foram cruzadas entre `docs/phase4-progression.md`, `docs/phase14-progression-balancing.md`, `pack/progression/eras.json`, os scripts `pack/kubejs/server_scripts/01..07_*.js`, os capítulos em `config/ftbquests/` e as receitas reais extraídas dos **370 JARs** do pack (369 mods + Minecraft 1.21.1).

| Dimensão / Bioma da Estrutura | Etapa real de acesso | Justificativa |
|---|---|---|
| **Overworld** (superfície, subsolo, oceano, costa) | **Era I** (`1.0`) | Acesso imediato no Dia 1; o campo `era` em `pack/structures/f19/*.json` não bloqueia entrada nem quebra de bloco. |
| **Nether**, **Aether** e **The End** | **Era II** (`2.0`) | Dimensões acessíveis sem travamento espacial (End avaliado de forma conservadora como Era II; ver Dúvida #7). |
| **Órbita (`ad_astra:orbit` / `earth_orbit`) e Lua** | **Era VII — Tier 1** (`7.0`) | Alcançáveis com o 1º foguete (Tier 1, após `ascension:aerospace_controller` na Era VI). **Atenção:** o bioma `ad_astra:orbit` gera em `earth_orbit` (Tier 1), logo máquinas de Marte (Ostrum, Tier 2) ou itens da Era VIII em órbita pulam etapa. |
| **Marte e Fobos** | **Era VII — Tier 2** (`7.2`) | Exigem foguete Tier 2 (Desh da Lua); fonte de **Ostrum**. |
| **Vênus e Mercúrio** | **Era VII — Tier 3** (`7.4`) | Exigem foguete Tier 3 (Ostrum de Marte); Vênus é fonte de **Calorite**. |
| **Glacio** | **Era VII — Tier 4** (`7.6`) | Exige foguete Tier 4 (Calorite de Vênus). |
| **Io e Europa** | **Era VIII — Tier 5** (`8.0`) | Luas de Júpiter (Tier 5), pós-marco Era VII (`ascension:interplanetary_core`). |
| **Titã** | **Era VIII — Tier 6** (`8.5`) | Lua de Saturno (Tier 6). |
| **Planetas Externos** (`outer_planets_sanctuary`) | **Era VIII+** (`8.0+`) | Biomas de `adastraplanets` (Europa, Ganimedes, Calisto, Titã, Encélado, Tritão, Plutão, Éris). |

---

## 3. Avaliação dos 8 Pontos Solicitados pelo Líder da Equipe

| # | Item avaliado | Onde aparece (ativos) | Etapa do item vs. Acesso | Dropa? | Veredicto e Substituto | Observação / Impacto em Quests |
|---|---|---|---|---|---|---|
| 1 | **`ae2:drive`** | **17 no Overworld:** `p19_nexus_automation_foundry` (8), `p19_directorate_site_zero` (4), `abandoned_data_center` (3), `p19_sea_abyssal_lab` (1), `p19_terra_deep_dish` (1). **3 em Órbita:** `asteroid_mining_rig` (1), `deep_space_observatory` (1), `orbital_relay_satellite` (1). (+8 legados espaciais) | **Era V** vs. **Era I** (Overworld) / **Era VII** (Órbita) | Sim (próprio bloco) | **TROCAR no Overworld** → `factory_blocks:megacell` · **MANTER em Órbita** | **Suspeita confirmada.** Exige `ae2:engineering_processor` + cabo Fluix (Era V). No `abandoned_data_center` e em mais 4 estruturas F19 do Overworld pula 4 eras. Citado na quest opcional `recuperacao_tecnologica` (*Servidores Abandonados*) e em `audit_scenarios.py`. |
| 2 | **`jurassicreborn:dna_processor`** | **12 no Overworld:** `genesis_island_complex` (4), `genesis_visitor_center` (4), `genesis_digsite_lab` (2), `p19_genesis_secret_bunker` (2) | **Era III** (cadeia intermediária Genesis) vs. **Era I** | Sim (próprio bloco) | **TROCAR `[DÚVIDA]`** → `factory_blocks:gcircuit` | **Suspeita confirmada com ressalva.** Pula o início da cadeia Genesis (`Fossil Cleaner → Grinder → Digitizer`), embora a quest `recuperacao_tecnologica` e `projeto_genesis` incentivem visitar o parque para recuperar equipamento. Outras 9 máquinas Genesis avançadas (`egg_processor`, `incubator`, `dna_storage`, `dna_digitizer`, `dna_assembler`, `dna_sequencer`, `dna_synthesizer`, `embryonic_machine`, `dna_extractor`) também aparecem em estruturas F19/seed vault. |
| 3 | **`tfmg:steel_distillation_controller`** e **`pneumaticcraft:refinery`** | `steel_distillation_controller`: **4 no Overworld** (`oil_refinery_complex` 3, `p19_industry_oil_rail_terminal` 1). `pneumaticcraft:refinery`: **3 no Overworld** (`oil_refinery_complex` 3, +2 legados Vênus) | **Era III–IV** (Petróleo / Plástico / cadeia do PCB Era VI) vs. **Era I** | Sim (próprio bloco) | **TROCAR ambos** → `factory_blocks:piping` | **Suspeita confirmada.** `steel_distillation_controller` exige `Heavy Machinery Casing + Steel Mechanism + Electron Tube`; `pneumaticcraft:refinery` abre plástico e a rota do PCB da Era VI. Ambos pulam aço + alto-forno + cadeia petrolífera no Dia 1. Citados em `recuperacao_tecnologica` e `audit_scenarios.py`. |
| 4 | **`immersiveengineering:heavy_engineering`** | **5 no Overworld:** `industrial_village` (3), `automotive_factory` (1), `industrial_bunker` (1) | **Era III–IV** (Aço + Electrum + `component_steel`) vs. **Era I** | Sim (próprio bloco) | **TROCAR `[DÚVIDA]`** → `factory_blocks:engineer` | **Suspeita confirmada com ressalva.** Bloco-chave dos multiblocos pesados do IE (Crusher, Excavator, Arc Furnace, Diesel Generator). Em `industrial_village` (3 unid.) está exposto já na Era I. Citado diretamente na quest `recuperacao_tecnologica` (*Blocos de Engenharia*). |
| 5 | **`mekanism:crusher`** e **`mekanism:enrichment_chamber`** | `crusher`: **4 no Overworld** (`deep_mining_shaft` 2, `industrial_bunker` 1, `p19_link_industrial` 1) + **6 no Espaço** (Lua 3, Marte 2, Órbita 1). `enrichment_chamber`: **3 no Overworld** (`deep_mining_shaft` 2, `industrial_bunker` 1) + **5 no Espaço** (Lua 2, Órbita 2, Marte 1) | **Era IV** (Rota A — `Steel Casing` + `Basic Control Circuit`) vs. **Era I** (Overworld) / **Era VII** (Espaço) | Sim (próprio bloco) | **TROCAR no Overworld** → `factory_blocks:grinder` (`crusher`) e `factory_blocks:factory` (`enrichment_chamber`) · **MANTER no Espaço** | **Suspeita confirmada.** No Overworld, entregam duplicação/trituração elétrica do Mekanism 3 eras antes (`Steel Casing` exige Ósmio + Aço + Infuser). Em Lua/Marte/Órbita (Era VII) são justas. Citados em `recuperacao_tecnologica` e `audit_scenarios.py`. |
| 6 | **`bigreactors:reinforced_turbinecasing`** | **8 no Overworld:** `abandoned_nuclear_plant` (4), `hydroelectric_dam` (4) | **Era VI** (Nuclear — receita exige **Cyanite**, subproduto de reator nuclear!) vs. **Era I** | Sim (próprio bloco) | **TROCAR `[DÚVIDA]`** → `factory_blocks:fan_side` | **Suspeita confirmada.** Mesmo sendo bloco estrutural (não gera energia sozinho), sua receita exige **Cyanite** (Era VI) — entrega 8 blocos de turbina nuclear de graça no Overworld. Citado em `recuperacao_tecnologica` (*Turbina sem Dono*) e `audit_scenarios.py`. |
| 7 | **`modern_industrialization:steel_compressor`** | **2 no Overworld:** `automotive_factory` (2) | **Era III–IV** (`Bronze Compressor + Steel Upgrade`, porta de entrada do MI de aço) vs. **Era I** | Sim (próprio bloco) | **TROCAR** → `factory_blocks:sturdy` | **Suspeita confirmada.** Pula toda a fase de bronze/vapor do Modern Industrialization e já entrega compressor de aço na Era I. Citado em `recuperacao_tecnologica` e `audit_scenarios.py`. |

---

## 4. Top 10 Casos Mais Graves

Estes são os casos que **quebram diretamente marcos de Era, entregam máquinas de Era V–VIII no Dia 1 ou despejam milhares de lingotes de aço/metais avançados**:

| # | Item(ns) | Onde (acesso real) | Por que pula etapa | Substituto verificado no lock |
|---|---|---|---|---|
| **1** | **`ae2:controller`** (x2) e **`refinedstorage:controller`** (x1) — além de rede completa (8 `ae2:drive`, 8 `refinedstorage:disk_drive`, 4 `ae2:dense_energy_cell`, `molecular_assembler`, `pattern_provider`, `crafting_unit`, `crafting_grid`, `wireless_access_point`) | `p19_nexus_automation_foundry` (**Overworld, Era I**) | São **ingredientes literais do marco da Era V** (`ascension:industrial_controller`, Rotas A e B), pulando 4 eras inteiras e entregando um datacenter ME/RS pronto no Dia 1. | `factory_blocks:bcircuit` (`ae2:controller`), `factory_blocks:gcircuit` (`rs:controller`), `factory_blocks:megacell` (drives) |
| **2** | **`mekanism:chemical_crystallizer`** (x1) e **`mekanism:chemical_dissolution_chamber`** (x1) *(+ `chemical_washer` em Vênus)* | `p19_sea_abyssal_lab` (**Overworld, Era I**) e `venus_atmospheric_lab` (Vênus, Era VII T3) | Receitas exigem **Ultimate Control Circuit (Era VIII)** + Refined Obsidian + Steel Casing — máquinas de processamento 5x de minério da Era VIII acessíveis no Dia 1. | `factory_blocks:factory` |
| **3** | **`oritech:drone_port_block`** (x2), **`oritech:laser_arm_block`** (x2), **`oritech:machine_extender`** (x3), `assembler_block`, `foundry_block`, `pulverizer_block`, `charger_block` | `p19_nexus_automation_foundry` (**Overworld, Era I**) | `drone_port_block` exige **Superconductor + Advanced Computing Engine + Unholy Intelligence (Era VI+ endgame do Oritech)**; demais máquinas são Era IV–V no Overworld. | `factory_blocks:engineer` (`drone_port`/`laser_arm`), `factory_blocks:sturdy` (`extender`), `factory_blocks:factory` (`assembler`) |
| **4** | **`extended_industrialization:lv_solar_panel`** (x30 em 7 estruturas) + **`powah:solar_panel_starter`** (x42) + **`powah:solar_panel_basic`** (x6) | `p19_helios_wind_ridge` (42 Powah), `p19_city_rescue_hq` (6 Powah + 4 MI), `p19_helios_collider` (8 MI), `p19_terra_deep_dish` (4 MI), etc. (**Overworld, Era I**) | **78 painéis solares elétricos grátis no Dia 1**: `lv_solar_panel` exige Analog Circuit + Basic Machine Hull + Motor (Era IV); Powah exige `dielectric_casing` (Era III). Energia FE infinita antes mesmo do moinho d'água. | `immersiveengineering:slab_sheetmetal_colored_blue` (`type=bottom`) |
| **5** | **`createaddition:alternator`** (x8 em 5 estruturas) e **`immersiveengineering:coil_lv`** (x3) | `p19_helios_thermal_plant` (2), `p19_industry_oil_rail_terminal` (2), `p19_nexus_automation_foundry` (1), `p19_helios_wind_ridge` (1), `p19_helios_collider` (3 `coil_lv`) (**Overworld, Era I**; +2 alternadores no Nether) | São **ingredientes literais do marco da Era III** (`ascension:electrical_core`, Rotas A e B). Quebrar 1 bloco pula a progressão da Era II→III. | `factory_blocks:gears` (`alternator`), `create:copper_casing` (`coil_lv`) |
| **6** | **`jurassicreborn:steel_block`** (x1.683 = **15.147 lingotes de aço**), **`immersiveengineering:storage_aluminum`** (x2.772 = **24.948 lingotes**), **`rocketnautics:titanium_block`** (x248 = **2.232 lingotes**), **`create:brass_block`** (x200) | 7 estruturas Genesis no Overworld (`steel_block`), `p19_space_orbit_solar_array` (`storage_aluminum`), `orbital_fuel_refinery` (`titanium_block`), `p19_aether_sky_observatory` + Overworld (`brass_block`) | Todos **descompactam em 9 lingotes** na bancada. Só nas estruturas Genesis no Overworld há mais de 15 mil lingotes de aço (Era III) grátis; `brass_block` entrega 1.800 lingotes de latão (marco Era II) sem Blaze Burner. | `jurassicreborn:corrugated_steel`, `immersiveengineering:sheetmetal_aluminum`, `ad_astra:steel_plating`, `minecraft:cut_copper` |
| **7** | **`ae2:drive`** (x17 no Overworld) e **`bigreactors:reinforced_turbinecasing`** (x8 no Overworld) | `p19_nexus_automation_foundry` (8), `p19_directorate_site_zero` (4), `abandoned_data_center` (3), `p19_sea_abyssal_lab` (1), `p19_terra_deep_dish` (1); `abandoned_nuclear_plant` (4) e `hydroelectric_dam` (4) | `ae2:drive` é núcleo da Era V; `reinforced_turbinecasing` exige **Cyanite** (subproduto nuclear da Era VI), ambos acessíveis a pé no Dia 1. | `factory_blocks:megacell` (`ae2:drive`), `factory_blocks:fan_side` (`reinforced_turbinecasing`) |
| **8** | **`immersiveengineering:cokebrick`** (x1.839), **`blastbrick`** (x742), **`blastbrick_reinforced`** (x150) e **`tfmg:coal_coke_block`** (x89 = 801 coques) | `p19_city_steel_mill` (**Overworld, Era I**) | Entrega **68 fornos de coque, 27 altos-fornos, 5 altos-fornos reforçados de aço e 801 carvões coque prontos** numa única estrutura de superfície, anulando a Era II–III do IE/TFMG. | `immersiveengineering:clinker_brick` (`cokebrick`/`blastbrick_reinforced`), `minecraft:nether_bricks` (`blastbrick`), `minecraft:blackstone` (`coal_coke_block`) |
| **9** | **`ad_astra:energizer`** (x9), **`ad_astra:cryo_freezer`** (x3), **`ad_astra:oxygen_sensor`** (x2) e **`ad_astra:gravity_normalizer`** (x1) em Órbita/Lua Tier 1 | `lunar_mining_colony` (4), `p19_space_lunar_heritage` (1), `orbital_derelict` (2+2+2+1), `orbital_fuel_refinery` (2+1) (**Lua / Órbita Tier 1, Era VII**) | `energizer`, `cryo_freezer` e `oxygen_sensor` exigem **Ostrum (Marte, Tier 2)**; `gravity_normalizer` equivale a tecnologia de Era VIII (`ad_astra_giselle_addon`). Pulam Marte usando apenas o foguete Tier 1. | `ad_astra:steel_factory_block` (`energizer`/`cryo_freezer`/`gravity_normalizer`), `ad_astra:iron_panel` (`oxygen_sensor`) |
| **10** | **Baús com ingredientes diretos de marcos de Era IV–VIII:** `pneumaticcraft:printed_circuit_board` (9 tabelas Overworld), `mekanism:advanced_control_circuit` (10), `oritech:biosteel_ingot` (16), `enderio:double_layer_capacitor` (6), `mekanism:basic_energy_cube` (3), `ad_astra:ostrum_ingot` (Lua/Órbita T1), `adastraplanets:{abyssium,albedon,aurorium}_nugget` (Órbita T1), `cosmowarp:warp_crystal` (Órbita T1) | 339 tabelas de loot escaneadas (**407 violações**) | Jogador abre baús na Era I e já coleta componentes diretos do **Processador Digital (Era IV)** e do **Controlador Aeroespacial (Era VI)**, além de máquinas prontas e metais de Marte/Europa/Era VIII em Órbita Tier 1. | Proposta na **Seção 6** (`TIRAR` das tabelas abaixo da etapa — sem alterar loot nesta PR) |

---

## 5. Inventário Completo de Blocos nas Construções

### 5.1 Blocos acima da etapa ou acima do limite de recurso (`TROCAR` e `TIRAR`)

Total: **153 blocos únicos** (152 `TROCAR` + 1 `TIRAR`), somando **359 ocorrências** (17.461 blocos) em **93 estruturas ativas**. Todos os substitutos abaixo foram validados em `minecraft:block` e `minecraft:item` do registro travado do pack. **Block Entity:** nenhum carrega item, energia ou fluido.

| ID do Bloco | Qtd (viol. / total ativo+leg.) | Construções com violação | Dimensão | Dropa? | Etapa do item | Acesso | Classificação | Substituto confirmado |
|---|---|---|---|---|---|---|---|---|
| `mekanism:chemical_crystallizer` | 4 | `glacio_cryo_outpost` (2), `p19_sea_abyssal_lab` (1), `venus_atmospheric_lab` (1) | Glacio, Overworld, Vênus | Sim (próprio bloco) | Era VIII (T5) | Era I / Era VII (T3) / Era VII (T4) | **TROCAR** | `factory_blocks:factory` |
| `mekanism:chemical_dissolution_chamber` | 2 | `p19_sea_abyssal_lab` (1), `venus_atmospheric_lab` (1) | Overworld, Vênus | Sim (próprio bloco) | Era VIII (T5) | Era I / Era VII (T3) | **TROCAR** | `factory_blocks:factory` |
| `bigreactors:reinforced_turbinecasing` | 8 | `abandoned_nuclear_plant` (4), `hydroelectric_dam` (4) | Overworld | Sim (próprio bloco) | Era VI | Era I | **TROCAR** `[DÚVIDA]` | `factory_blocks:fan_side` |
| `oritech:drone_port_block` | 2 | `p19_nexus_automation_foundry` (2) | Overworld | Sim (próprio bloco) | Era VI | Era I | **TROCAR** | `factory_blocks:engineer` |
| `refinedstorage:machine_casing` | 23 | `p19_nexus_automation_foundry` (12), `p19_helios_collider` (8), `abandoned_data_center` (3) | Overworld | Sim (próprio bloco) | Era V | Era I | **TROCAR** `[DÚVIDA]` | `factory_blocks:metalbox` |
| `ae2:drive` | 17 (tot 20+8 leg.) | `p19_nexus_automation_foundry` (8), `p19_directorate_site_zero` (4), `abandoned_data_center` (3) (+2 estr.) | Overworld | Sim (próprio bloco) | Era V | Era I | **TROCAR** | `factory_blocks:megacell` |
| `refinedstorage:disk_drive` | 8 (tot 8+2 leg.) | `p19_nexus_automation_foundry` (8) | Overworld | Sim (próprio bloco) | Era V | Era I | **TROCAR** | `factory_blocks:megacell` |
| `ae2:dense_energy_cell` | 4 | `p19_nexus_automation_foundry` (4) | Overworld | Sim (próprio bloco) | Era V | Era I | **TROCAR** | `factory_blocks:bcircuit` |
| `ae2:controller` | 2 | `p19_nexus_automation_foundry` (2) | Overworld | Sim (próprio bloco) | Era V | Era I | **TROCAR** | `factory_blocks:bcircuit` |
| `ae2:crafting_unit` | 2 (tot 4+4 leg.) | `p19_nexus_automation_foundry` (2) | Overworld | Sim (próprio bloco) | Era V | Era I | **TROCAR** | `factory_blocks:megacell` |
| `ae2:molecular_assembler` | 2 (tot 2+4 leg.) | `p19_nexus_automation_foundry` (2) | Overworld | Sim (próprio bloco) | Era V | Era I | **TROCAR** | `factory_blocks:gcircuit` |
| `ae2:energy_acceptor` | 1 (tot 1+4 leg.) | `p19_nexus_automation_foundry` (1) | Overworld | Sim (próprio bloco) | Era V | Era I | **TROCAR** | `factory_blocks:metalbox` |
| `ae2:inscriber` | 1 (tot 1+4 leg.) | `p19_nexus_automation_foundry` (1) | Overworld | Sim (próprio bloco) | Era V | Era I | **TROCAR** | `factory_blocks:factory` |
| `ae2:pattern_provider` | 1 | `p19_nexus_automation_foundry` (1) | Overworld | Sim (próprio bloco) | Era V | Era I | **TROCAR** | `factory_blocks:gcircuit` |
| `ae2:wireless_access_point` | 1 | `p19_nexus_automation_foundry` (1) | Overworld | Sim (próprio bloco) | Era V | Era I | **TROCAR** | `factory_blocks:cables` |
| `refinedstorage:controller` | 1 | `p19_nexus_automation_foundry` (1) | Overworld | Sim (próprio bloco) | Era V | Era I | **TROCAR** | `factory_blocks:gcircuit` |
| `refinedstorage:crafting_grid` | 1 | `p19_nexus_automation_foundry` (1) | Overworld | Sim (próprio bloco) | Era V | Era I | **TROCAR** | `factory_blocks:bcircuit` |
| `refinedstorage:grid` | 1 | `p19_nexus_automation_foundry` (1) | Overworld | Sim (próprio bloco) | Era V | Era I | **TROCAR** | `factory_blocks:bcircuit` |
| `industrialforegoing:conveyor` | 94 | `p19_industry_quarry` (51), `p19_nexus_automation_foundry` (43) | Overworld | Sim (próprio bloco) | Era IV | Era I | **TROCAR** | `factory_blocks:grate` |
| `extended_industrialization:lv_solar_panel` | 30 | `p19_terra_weather_station` (6), `p19_desert_oasis` (4), `p19_industry_recycling_yard` (4) (+5 estr.) | Overworld, The End | Sim (próprio bloco) | Era IV | Era I / Era II | **TROCAR** | `minecraft:daylight_detector` |
| `mekanism:basic_fluid_tank` | 28 (tot 66+0 leg.) | `p19_genesis_coast_labs` (6), `p19_genesis_secret_bunker` (4), `p19_small_diver_cache` (3) (+8 estr.) | Overworld | Sim (próprio bloco) | Era IV | Era I | **TROCAR** | `factory_blocks:metalbox` |
| `oritech:machine_core_1` | 16 | `p19_nexus_automation_foundry` (16) | Overworld | Sim (próprio bloco) | Era IV | Era I | **TROCAR** | `factory_blocks:metalbox` |
| `oritech:machine_plating_block` | 12 | `p19_nexus_automation_foundry` (12) | Overworld | Sim (próprio bloco) | Era IV | Era I | **TROCAR** | `factory_blocks:large_plating` |
| `immersiveengineering:capacitor_mv` | 11 (tot 37+0 leg.) | `p19_helios_wind_ridge` (6), `p19_helios_thermal_plant` (3), `p19_genesis_secret_bunker` (1), `p19_sea_shipyard` (1) | Overworld | Sim (`immersiveengineering:tile_drop`, preserva bloco) | Era IV | Era I | **TROCAR** | `factory_blocks:metalbox` |
| `immersiveengineering:coil_hv` | 10 | `p19_helios_collider` (6), `p19_helios_wind_ridge` (4) | Overworld | Sim (próprio bloco) | Era IV | Era I | **TROCAR** | `factory_blocks:cables` |
| `mekanism:basic_energy_cube` | 8 (tot 21+3 leg.) | `p19_genesis_secret_bunker` (3), `p19_sea_abyssal_lab` (3), `p19_sea_icebreaker` (2) | Overworld | Sim (próprio bloco) | Era IV | Era I | **TROCAR** | `factory_blocks:bcircuit` |
| `mekanism:electric_pump` | 5 (tot 28+0 leg.) | `p19_genesis_coast_labs` (2), `p19_sea_abyssal_ruins` (1), `p19_sea_dome_settlement` (1), `p19_sea_passenger_ferry` (1) | Overworld | Sim (próprio bloco) | Era IV | Era I | **TROCAR** | `factory_blocks:large_pipes` |
| `mekanism:crusher` | 4 (tot 10+3 leg.) | `deep_mining_shaft` (2), `industrial_bunker` (1), `p19_link_industrial` (1) | Overworld | Sim (próprio bloco) | Era IV | Era I | **TROCAR** | `factory_blocks:grinder` |
| `mekanism:basic_chemical_tank` | 3 (tot 20+13 leg.) | `p19_sea_abyssal_lab` (3) | Overworld | Sim (próprio bloco) | Era IV | Era I | **TROCAR** | `factory_blocks:metalbox` |
| `mekanism:electrolytic_separator` | 3 (tot 19+0 leg.) | `p19_sea_abyssal_lab` (3) | Overworld | Sim (próprio bloco) | Era IV | Era I | **TROCAR** | `factory_blocks:piping` |
| `mekanism:enrichment_chamber` | 3 (tot 8+5 leg.) | `deep_mining_shaft` (2), `industrial_bunker` (1) | Overworld | Sim (próprio bloco) | Era IV | Era I | **TROCAR** | `factory_blocks:factory` |
| `oritech:machine_extender` | 3 | `p19_nexus_automation_foundry` (3) | Overworld | Sim (próprio bloco) | Era IV | Era I | **TROCAR** | `factory_blocks:sturdy` |
| `modern_industrialization:steel_compressor` | 2 | `automotive_factory` (2) | Overworld | Sim (próprio bloco) | Era IV | Era I | **TROCAR** | `factory_blocks:sturdy` |
| `oritech:laser_arm_block` | 2 | `p19_nexus_automation_foundry` (2) | Overworld | Sim (próprio bloco) | Era IV | Era I | **TROCAR** | `factory_blocks:engineer` |
| `mekanism:chemical_infuser` | 1 (tot 6+0 leg.) | `p19_sea_abyssal_lab` (1) | Overworld | Sim (próprio bloco) | Era IV | Era I | **TROCAR** | `factory_blocks:piping` |
| `mekanism:energized_smelter` | 1 (tot 3+2 leg.) | `p19_sea_abyssal_lab` (1) | Overworld | Sim (próprio bloco) | Era IV | Era I | **TROCAR** | `factory_blocks:exhaust` |
| `oritech:assembler_block` | 1 | `p19_nexus_automation_foundry` (1) | Overworld | Sim (próprio bloco) | Era IV | Era I | **TROCAR** | `factory_blocks:factory` |
| `oritech:charger_block` | 1 | `p19_nexus_automation_foundry` (1) | Overworld | Sim (próprio bloco) | Era IV | Era I | **TROCAR** | `factory_blocks:bcircuit` |
| `oritech:foundry_block` | 1 | `p19_nexus_automation_foundry` (1) | Overworld | Sim (próprio bloco) | Era IV | Era I | **TROCAR** | `factory_blocks:exhaust` |
| `oritech:pulverizer_block` | 1 | `p19_nexus_automation_foundry` (1) | Overworld | Sim (próprio bloco) | Era IV | Era I | **TROCAR** | `factory_blocks:grinder` |
| `tfmg:steel_pipe` | 260 | `p19_industry_oil_rail_terminal` (176), `p19_nether_geothermal` (53), `p19_polar_seed_vault` (25), `p19_terra_deep_dish` (6) | Nether, Overworld | Sim (próprio bloco) | Era III | Era I / Era II | **TROCAR** | `tfmg:industrial_pipe` |
| `immersiveengineering:blastbrick_reinforced` | 150 (tot 200+0 leg.) | `p19_city_steel_mill` (150) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `immersiveengineering:clinker_brick` |
| `create:railway_casing` | 103 | `p19_industry_oil_rail_terminal` (55), `p19_helios_thermal_plant` (24), `p19_small_rail_halt` (24) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `create:industrial_iron_block` |
| `tfmg:heavy_machinery_casing` | 87 (tot 1023+0 leg.) | `automotive_factory` (60), `p19_nether_geothermal` (27) | Nether, Overworld | Sim (próprio bloco) | Era III | Era I / Era II | **TROCAR** | `create:industrial_iron_block` |
| `immersiveengineering:capacitor_lv` | 51 (tot 52+0 leg.) | `p19_directorate_site_zero` (5), `p19_small_radio_hut` (5), `p19_helios_wind_ridge` (3) (+19 estr.) | Nether, Overworld, The End | Sim (`immersiveengineering:tile_drop`, preserva bloco) | Era III | Era I / Era II | **TROCAR** | `factory_blocks:metalbox` |
| `powah:solar_panel_starter` | 42 | `p19_helios_wind_ridge` (42) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `minecraft:daylight_detector` |
| `immersiveengineering:radiator` | 35 | `p19_sea_abyssal_lab` (35) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:old_vents` |
| `computercraft:monitor_advanced` | 24 (tot 32+0 leg.) | `p19_directorate_site_zero` (16), `p19_genesis_secret_bunker` (5), `p19_nexus_automation_foundry` (3) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `computercraft:monitor_normal` |
| `tfmg:steel_fluid_tank` | 24 | `p19_polar_seed_vault` (12), `p19_terra_deep_dish` (12) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `immersiveengineering:sheetmetal_steel` |
| `createdieselgenerators:large_diesel_engine` | 18 | `p19_sea_icebreaker` (12), `p19_sea_shipyard` (6) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:exhaust` |
| `computercraft:wireless_modem_advanced` | 16 (tot 17+0 leg.) | `p19_small_radio_hut` (3), `p19_small_ranger_post` (3), `p19_small_trail_shelter` (3) (+5 estr.) | Nether, Overworld | Sim (próprio bloco) | Era III | Era I / Era II | **TROCAR** | `factory_blocks:cables` |
| `create_submarine:sonar` | 13 | `p19_sea_abyssal_lab` (3), `crashed_submarine` (2), `abyssal_research_station` (1) (+7 estr.) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** `[DÚVIDA]` | `factory_blocks:gcircuit` |
| `jurassicreborn:dna_processor` | 12 | `genesis_island_complex` (4), `genesis_visitor_center` (4), `genesis_digsite_lab` (2), `p19_genesis_secret_bunker` (2) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** `[DÚVIDA]` | `factory_blocks:gcircuit` |
| `railways:doubleaxle_bogey` | 12 | `p19_industry_oil_rail_terminal` (12) | Overworld | Sim (dropa `create:railway_casing`) | Era III | Era I | **TROCAR** | `create:industrial_iron_block` |
| `jurassicreborn:dna_storage` | 10 | `p19_polar_seed_vault` (6), `p19_genesis_coast_labs` (2), `p19_genesis_secret_bunker` (2) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:megacell` |
| `jurassicreborn:incubator` | 10 | `p19_genesis_coast_labs` (6), `p19_genesis_secret_bunker` (3), `p19_polar_seed_vault` (1) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:metalbox` |
| `create:mechanical_crafter` | 9 (tot 10+0 leg.) | `p19_nexus_automation_foundry` (9) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:gears` |
| `immersiveengineering:connector_hv_relay` | 9 | `p19_helios_wind_ridge` (9) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:cables` |
| `railways:semaphore` | 9 | `genesis_monorail_quarantine` (2), `metro_station_ruin` (2), `p19_city_rail_viaduct` (2) (+2 estr.) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** `[DÚVIDA]` | `factory_blocks:cables` |
| `createaddition:alternator` | 8 | `p19_helios_thermal_plant` (2), `p19_helios_wind_ridge` (2), `p19_sea_tanker_wreck` (2) (+2 estr.) | Nether, Overworld | Sim (próprio bloco) | Era III | Era I / Era II | **TROCAR** | `factory_blocks:gears` |
| `immersiveengineering:coil_mv` | 8 | `p19_helios_collider` (8) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:cables` |
| `computercraft:computer_advanced` | 6 (tot 15+0 leg.) | `p19_directorate_site_zero` (2), `p19_nexus_automation_foundry` (2), `p19_genesis_secret_bunker` (1), `p19_sea_abyssal_lab` (1) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `computercraft:computer_normal` |
| `create:track_signal` | 6 | `genesis_monorail_quarantine` (2), `metro_station_ruin` (2), `p19_small_rail_halt` (1), `rail_depot` (1) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** `[DÚVIDA]` | `create:andesite_casing` |
| `immersiveengineering:connector_hv` | 6 | `p19_helios_wind_ridge` (6) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:cables` |
| `powah:solar_panel_basic` | 6 | `p19_city_rescue_hq` (6) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `minecraft:daylight_detector` |
| `tfmg:steel_mechanical_pump` | 6 | `p19_industry_oil_rail_terminal` (3), `p19_nether_geothermal` (3) | Nether, Overworld | Sim (próprio bloco) | Era III | Era I / Era II | **TROCAR** | `factory_blocks:large_pipes` |
| `immersiveengineering:heavy_engineering` | 5 | `industrial_village` (3), `automotive_factory` (1), `industrial_bunker` (1) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** `[DÚVIDA]` | `factory_blocks:engineer` |
| `pneumaticcraft:air_compressor` | 5 (tot 5+2 leg.) | `p19_sea_abyssal_lab` (1), `p19_sea_abyssal_ruins` (1), `p19_sea_dome_settlement` (1) (+2 estr.) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:exhaust` |
| `create:contraption_controls` | 4 | `p19_directorate_site_zero` (4) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `create:andesite_casing` |
| `create:deployer` | 4 | `p19_nexus_automation_foundry` (3), `p19_terra_rural_airfield` (1) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:gears` |
| `create:mechanical_arm` | 4 | `p19_nexus_automation_foundry` (4) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:gears` |
| `create_submarine:oxygene_diffuser` | 4 | `p19_sea_abyssal_lab` (2), `abyssal_research_station` (1), `p19_sea_nodule_mine` (1) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** `[DÚVIDA]` | `factory_blocks:vent` |
| `create_submarine:pump_controller` | 4 | `genesis_aquatic_lagoon` (2), `p19_sea_abyssal_lab` (2) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:piping` |
| `mekanismgenerators:heat_generator` | 4 (tot 6+0 leg.) | `p19_sea_abyssal_lab` (3), `p19_link_industrial` (1) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:exhaust` |
| `tfmg:freezer` | 4 | `p19_polar_seed_vault` (4) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:metalbox` |
| `tfmg:steel_distillation_controller` | 4 | `oil_refinery_complex` (3), `p19_industry_oil_rail_terminal` (1) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:piping` |
| `createaddition:electric_motor` | 3 (tot 4+0 leg.) | `p19_sea_nodule_mine` (2), `p19_sea_shipyard` (1) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:gears` |
| `createdieselgenerators:diesel_engine` | 3 | `oil_refinery_complex` (3) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:exhaust` |
| `immersiveengineering:coil_lv` | 3 | `p19_helios_collider` (3) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `create:copper_casing` |
| `immersiveengineering:light_engineering` | 3 | `industrial_village` (2), `industrial_bunker` (1) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:metalbox` |
| `pneumaticcraft:refinery` | 3 (tot 3+2 leg.) | `oil_refinery_complex` (3) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:piping` |
| `pneumaticcraft:small_tank` | 3 (tot 3+2 leg.) | `oil_refinery_complex` (3) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:metalbox` |
| `tfmg:steel_fluid_valve` | 3 | `p19_industry_oil_rail_terminal` (3) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `tfmg:industrial_pipe` |
| `tfmg:surface_scanner` | 3 | `oil_refinery_complex` (3) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:gcircuit` |
| `advancedperipherals:geo_scanner` | 2 (tot 3+0 leg.) | `p19_small_prospect_mine` (2) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:gcircuit` |
| `create:crushing_wheel` | 2 | `p19_industry_quarry` (2) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:grinder` |
| `jurassicreborn:egg_processor` | 2 | `p19_genesis_coast_labs` (1), `p19_genesis_secret_bunker` (1) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:gcircuit` |
| `powah:energy_cell_basic` | 2 (tot 4+0 leg.) | `p19_genesis_safari_lodge` (1), `p19_genesis_valley_reserve` (1) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:bcircuit` |
| `simulated:navigation_table` | 2 (tot 5+0 leg.) | `p19_sea_icebreaker` (1), `p19_small_stranded_convoy` (1) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `minecraft:cartography_table` |
| `simulated:yellow_portable_engine` | 2 | `p19_small_downed_aircraft` (1), `p19_small_stranded_convoy` (1) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:exhaust` |
| `tfmg:regular_engine` | 2 (tot 3+0 leg.) | `p19_industry_oil_rail_terminal` (1), `p19_terra_deep_dish` (1) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:exhaust` |
| `aeronautics:gyroscopic_propeller_bearing` | 1 | `aeronautics_hangar` (1) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** `[DÚVIDA]` | `create:andesite_casing` |
| `computercraft:turtle_normal` | 1 | `p19_nexus_automation_foundry` (1) | Overworld | Sim (próprio bloco) | Era III | Era I | **TIRAR** | — *(remover)* |
| `create:track_station` | 1 | `p19_small_rail_halt` (1) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `create:andesite_casing` |
| `create_submarine:electrolyzer` | 1 | `p19_sea_abyssal_lab` (1) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:piping` |
| `createdieselgenerators:pumpjack_bearing` | 1 | `ocean_platform` (1) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `create:industrial_iron_block` |
| `immersiveengineering:charging_station` | 1 | `p19_genesis_safari_lodge` (1) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:bcircuit` |
| `jurassicreborn:dna_assembler` | 1 | `p19_genesis_secret_bunker` (1) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:gcircuit` |
| `jurassicreborn:dna_digitizer` | 1 | `p19_genesis_secret_bunker` (1) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `refurbished_furniture:computer` |
| `jurassicreborn:dna_extractor` | 1 | `p19_polar_seed_vault` (1) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** `[DÚVIDA]` | `factory_blocks:gcircuit` |
| `jurassicreborn:dna_sequencer` | 1 | `p19_polar_seed_vault` (1) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:gcircuit` |
| `jurassicreborn:dna_synthesizer` | 1 | `p19_polar_seed_vault` (1) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:gcircuit` |
| `jurassicreborn:embryonic_machine` | 1 | `p19_polar_seed_vault` (1) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:gcircuit` |
| `simulated:brown_portable_engine` | 1 | `p19_small_stranded_convoy` (1) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:exhaust` |
| `simulated:docking_connector` | 1 | `p19_sea_abyssal_lab` (1) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `create:industrial_iron_block` |
| `simulated:green_portable_engine` | 1 | `p19_small_stranded_convoy` (1) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:exhaust` |
| `simulated:light_blue_portable_engine` | 1 | `p19_small_stranded_convoy` (1) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:exhaust` |
| `simulated:red_portable_engine` | 1 | `p19_small_downed_aircraft` (1) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:exhaust` |
| `tfmg:electric_motor` | 1 (tot 5+0 leg.) | `p19_sea_icebreaker` (1) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:gears` |
| `tfmg:generator` | 1 (tot 5+0 leg.) | `p19_terra_deep_dish` (1) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:gears` |
| `tfmg:pumpjack_base` | 1 | `ocean_platform` (1) | Overworld | Sim (próprio bloco) | Era III | Era I | **TROCAR** | `factory_blocks:sturdy` |
| `immersiveengineering:cokebrick` | 1839 | `p19_city_steel_mill` (1839) | Overworld | Sim (próprio bloco) | Era II | Era I | **TROCAR** | `immersiveengineering:clinker_brick` |
| `immersiveengineering:blastbrick` | 742 (tot 1119+0 leg.) | `p19_city_steel_mill` (742) | Overworld | Sim (próprio bloco) | Era II | Era I | **TROCAR** | `minecraft:nether_bricks` |
| `create:brass_casing` | 35 (tot 37+0 leg.) | `p19_nexus_automation_foundry` (32), `abyssal_research_station` (1), `aeronautics_hangar` (1), `p19_aether_rift_observatory` (1) | Overworld | Sim (próprio bloco) | Era II | Era I | **TROCAR** | `create:andesite_casing` |
| `create:item_vault` | 8 | `p19_nexus_automation_foundry` (7), `p19_sea_shipyard` (1) | Overworld | Sim (próprio bloco) | Era II | Era I | **TROCAR** | `createdeco:industrial_iron_hull` |
| `create:blaze_burner` | 4 | `p19_helios_thermal_plant` (4) | Overworld | Dropa ['create:blaze_burner', 'create:empty_blaze_burner'] | Era II | Era I | **TROCAR** | `minecraft:blast_furnace` |
| `createaddition:rolling_mill` | 3 | `p19_sea_shipyard` (3) | Overworld | Sim (próprio bloco) | Era II | Era I | **TROCAR** `[DÚVIDA]` | `factory_blocks:grinder` |
| `powah:thermo_generator_basic` | 3 | `p19_nether_geothermal` (3) | Nether | Sim (próprio bloco) | Era III | Era II | **TROCAR** | `factory_blocks:exhaust` |
| `simulated:throttle_lever` | 3 (tot 8+0 leg.) | `p19_small_stranded_convoy` (2), `p19_small_downed_aircraft` (1) | Overworld | Sim (próprio bloco) | Era II | Era I | **TROCAR** | `minecraft:lever` |
| `ad_astra:gravity_normalizer` | 1 | `orbital_derelict` (1) | Órbita | Sim (próprio bloco) | Era VIII (T5) | Era VII (T1) | **TROCAR** `[DÚVIDA]` | `ad_astra:steel_factory_block` |
| `create:flywheel` | 1 (tot 2+0 leg.) | `p19_helios_thermal_plant` (1) | Overworld | Sim (próprio bloco) | Era II | Era I | **TROCAR** | `create:large_cogwheel` |
| `minecraft:lodestone` | 1 (tot 2+0 leg.) | `p19_nexus_archive_library` (1) | Overworld | Sim (próprio bloco) | Era II | Era I | **TROCAR** | `minecraft:chiseled_stone_bricks` |
| `mekanism:chemical_washer` | 1 | `venus_atmospheric_lab` (1) | Vênus | Sim (próprio bloco) | Era VIII (T5) | Era VII (T3) | **TROCAR** | `factory_blocks:factory` |
| `ad_astra:energizer` | 10 (tot 24+13 leg.) | `lunar_mining_colony` (4), `lunar_emergency_bunker` (1), `orbital_derelict` (1) (+4 estr.) | Lua, Órbita | Sim (próprio bloco) | Era VII (T2) | Era VII (T1) | **TROCAR** | `ad_astra:steel_factory_block` |
| `ad_astra:cryo_freezer` | 3 (tot 21+13 leg.) | `orbital_derelict` (2), `orbital_fuel_refinery` (1) | Órbita | Sim (próprio bloco) | Era VII (T2) | Era VII (T1) | **TROCAR** | `ad_astra:steel_factory_block` |
| `ad_astra:oxygen_sensor` | 1 (tot 6+0 leg.) | `orbital_derelict` (1) | Órbita | Sim (próprio bloco) | Era VII (T2) | Era VII (T1) | **TROCAR** | `ad_astra:iron_panel` |
| `minecraft:iron_block` | 1932 (tot 1940+0 leg.) | `glacio_cryo_outpost` (1440), `mercury_solar_observatory` (220), `automotive_factory` (87) (+7 estr.) | Glacio, Mercúrio, Overworld | Sim (próprio bloco) | Era I (estoque ≤4) | Era I / Era VII (T3) / Era VII (T4) | **TROCAR** | `create:industrial_iron_block` |
| `jurassicreborn:steel_block` | 1683 | `genesis_aviary_dome` (671), `genesis_predator_isles` (350), `genesis_island_complex` (217) (+4 estr.) | Overworld | Sim (próprio bloco) | Era I (estoque ≤0) | Era I | **TROCAR** | `jurassicreborn:corrugated_steel` |
| `createdeco:blue_shipping_container` | 855 (tot 871+570 leg.) | `cargo_shipwreck` (195), `p19_space_orbit_debris` (124), `abandoned_data_center` (84) (+9 estr.) | Overworld, Órbita | Sim (próprio bloco) | Era I (estoque ≤16) | Era I / Era VII (T1) | **TROCAR** | `immersiveengineering:sheetmetal_colored_blue` |
| `createdeco:green_shipping_container` | 566 | `cargo_shipwreck` (226), `abandoned_hospital` (104), `abandoned_nuclear_plant` (84) (+4 estr.) | Overworld, Órbita | Sim (próprio bloco) | Era I (estoque ≤16) | Era I / Era VII (T1) | **TROCAR** | `immersiveengineering:sheetmetal_colored_green` |
| `minecraft:raw_copper_block` | 549 | `cargo_shipwreck` (344), `deep_mining_shaft` (205) | Overworld | Sim (próprio bloco) | Era I (estoque ≤8) | Era I | **TROCAR** | `minecraft:cut_copper` |
| `createdeco:gray_shipping_container` | 491 | `p19_space_orbit_debris` (224), `cargo_shipwreck` (159), `automotive_factory` (56), `p19_nexus_automation_foundry` (52) | Overworld, Órbita | Sim (próprio bloco) | Era I (estoque ≤16) | Era I / Era VII (T1) | **TROCAR** | `immersiveengineering:sheetmetal_colored_gray` |
| `minecraft:coal_block` | 491 (tot 501+0 leg.) | `cargo_shipwreck` (335), `p19_city_steel_mill` (86), `oil_refinery_complex` (33) (+2 estr.) | Fobos, Overworld | Sim (próprio bloco) | Era I (estoque ≤16) | Era I / Era VII (T2) | **TROCAR** | `minecraft:basalt` |
| `minecraft:raw_iron_block` | 474 | `cargo_shipwreck` (306), `deep_mining_shaft` (155), `p19_city_steel_mill` (13) | Overworld | Sim (próprio bloco) | Era I (estoque ≤8) | Era I | **TROCAR** | `minecraft:tuff` |
| `createdeco:yellow_shipping_container` | 415 | `cargo_shipwreck` (367), `p19_industry_oil_rail_terminal` (24), `p19_nexus_automation_foundry` (24) | Overworld | Sim (próprio bloco) | Era I (estoque ≤16) | Era I | **TROCAR** | `immersiveengineering:sheetmetal_colored_yellow` |
| `createdeco:white_shipping_container` | 408 | `cargo_shipwreck` (229), `research_vessel_wreck` (99), `abandoned_hospital` (28) (+2 estr.) | Overworld | Sim (próprio bloco) | Era I (estoque ≤16) | Era I | **TROCAR** | `immersiveengineering:sheetmetal_colored_white` |
| `createdeco:orange_shipping_container` | 395 | `cargo_shipwreck` (301), `automotive_factory` (48), `genesis_visitor_center` (28), `p19_sea_icebreaker` (18) | Overworld | Sim (próprio bloco) | Era I (estoque ≤16) | Era I | **TROCAR** | `immersiveengineering:sheetmetal_colored_orange` |
| `minecraft:waxed_copper_block` | 380 (tot 407+0 leg.) | `p19_sea_reef_station` (172), `venus_atmospheric_lab` (134), `p19_small_diver_cache` (74) | Overworld, Vênus | Sim (próprio bloco) | Era I (estoque ≤8) | Era I / Era VII (T3) | **TROCAR** | `minecraft:waxed_cut_copper` |
| `createdeco:brown_shipping_container` | 349 (tot 356+0 leg.) | `cargo_shipwreck` (189), `p19_space_orbit_debris` (136), `p19_space_mars_spaceport` (24) | Marte, Overworld, Órbita | Sim (próprio bloco) | Era I (estoque ≤16) | Era I / Era VII (T1) / Era VII (T2) | **TROCAR** | `immersiveengineering:sheetmetal_colored_brown` |
| `createdeco:red_shipping_container` | 314 (tot 324+0 leg.) | `cargo_shipwreck` (132), `abandoned_modern_city` (56), `oil_refinery_complex` (28) (+4 estr.) | Overworld | Sim (próprio bloco) | Era I (estoque ≤16) | Era I | **TROCAR** | `immersiveengineering:sheetmetal_colored_red` |
| `rocketnautics:titanium_block` | 248 | `orbital_fuel_refinery` (248) | Órbita | Sim (próprio bloco) | Era VII (T1) (estoque ≤0) | Era VII (T1) | **TROCAR** | `ad_astra:steel_plating` |
| `createdeco:cyan_shipping_container` | 239 (tot 245+0 leg.) | `cargo_shipwreck` (135), `p19_space_orbit_debris` (104) | Overworld, Órbita | Sim (próprio bloco) | Era I (estoque ≤16) | Era I / Era VII (T1) | **TROCAR** | `immersiveengineering:sheetmetal_colored_cyan` |
| `create:brass_block` | 200 | `p19_aether_sky_observatory` (159), `venus_atmospheric_lab` (26), `p19_aether_rift_observatory` (15) | Aether, Overworld, Vênus | Sim (próprio bloco) | Era I (estoque ≤0) | Era I / Era II / Era VII (T3) | **TROCAR** | `minecraft:cut_copper` |
| `createdeco:light_blue_shipping_container` | 176 | `cargo_shipwreck` (176) | Overworld | Sim (próprio bloco) | Era I (estoque ≤16) | Era I | **TROCAR** | `immersiveengineering:sheetmetal_colored_light_blue` |
| `minecraft:copper_block` | 103 (tot 109+0 leg.) | `p19_space_io_forge` (40), `research_vessel_wreck` (33), `p19_city_steel_mill` (30) | Io, Overworld | Sim (próprio bloco) | Era I (estoque ≤8) | Era I / Era VIII (T5) | **TROCAR** | `minecraft:cut_copper` |
| `tfmg:coal_coke_block` | 89 | `p19_city_steel_mill` (89) | Overworld | Sim (próprio bloco) | Era I (estoque ≤0) | Era I | **TROCAR** | `minecraft:blackstone` |
| `ad_astra:moon_desh_ore` | 44 (tot 48+0 leg.) | `asteroid_mining_rig` (44) | Órbita | Sim (['ad_astra:moon_desh_ore', 'ad_astra:raw_desh']; minério com Silk Touch) | Era VII (T1) (estoque ≤8) | Era VII (T1) | **TROCAR** `[DÚVIDA]` | `ad_astra:moon_stone` |
| `rocketnautics:titanium_ore` | 43 | `asteroid_mining_rig` (43) | Órbita | Sim (['rocketnautics:raw_titanium', 'rocketnautics:titanium_ore']; minério com Silk Touch) | Era VII (T1) (estoque ≤8) | Era VII (T1) | **TROCAR** `[DÚVIDA]` | `ad_astra:moon_stone` |
| `cosmowarp:moon_crystal_ore` | 30 | `asteroid_mining_rig` (30) | Órbita | Sim (['cosmowarp:moon_crystal_ore', 'cosmowarp:raw_moon_crystal']; minério com Silk Touch) | Era VII (T1) (estoque ≤0) | Era VII (T1) | **TROCAR** `[DÚVIDA]` | `ad_astra:moon_stone` |
| `minecraft:gold_block` | 29 (tot 30+0 leg.) | `submerged_atlantis_district` (29) | Overworld | Sim (próprio bloco) | Era I (estoque ≤2) | Era I | **TROCAR** | `minecraft:yellow_terracotta` |
| `aether:zanite_block` | 25 | `p19_aether_sky_observatory` (25) | Aether | Sim (próprio bloco) | Era II (estoque ≤2) | Era II | **TROCAR** | `aether:carved_stone` |
| `ad_astra:steel_block` | 145 (tot 167+0 leg.) | `mars_colony_outpost` (145) | Marte | Sim (próprio bloco) | Era VII (T1) (estoque ≤16) | Era VII (T2) | **TROCAR** | `ad_astra:steel_plating` |
| `immersiveengineering:storage_aluminum` | 2772 | `p19_space_orbit_solar_array` (2772) | Órbita | Sim (próprio bloco) | Era I (estoque ≤0) | Era VII (T1) | **TROCAR** | `immersiveengineering:sheetmetal_aluminum` |

### 5.2 Blocos funcionais, máquinas e recursos compatíveis com a etapa (`MANTER`)

Total: **99 blocos únicos** encontrados nos 321 NBTs que são compatíveis com a dimensão/etapa onde aparecem hoje (ou existem apenas em templates legados inativos). Blocos de tecnologia mais alta que hoje só aparecem no espaço (ex.: `mekanismgenerators:turbine_casing`, `ad_astranautics:steel_engine`, máquinas Mekanism na Lua/Órbita) **já estão protegidos no verificador** caso sejam colocados na Terra no futuro.

| ID do Bloco | Qtd (ativos / legados) | Construções principais | Dimensão | Dropa? | Etapa do item | Classificação | Motivo / Observação |
|---|---|---|---|---|---|---|---|
| `actuallyadditions:coffee_machine` | 2 | `p19_terra_roadside_stop` (1), `p19_terra_university` (1) | Overworld | Sim (próprio bloco) | Era II–III (café) | **MANTER** `[DÚVIDA]` | Apenas faz café (sem salto de progressão). |
| `ad_astra:coal_generator` | 1 (+13 leg.) | `p19_space_europa_drill` (1) | Glacio, Lua, Marte, Mercúrio... | Sim (próprio bloco) | Era VI–VII | **MANTER** | Só aparece ativo em Europa (Era VIII); justo no espaço. |
| `ad_astra:compressor` | 4 (+13 leg.) | `orbital_derelict` (1), `p19_space_europa_drill` (1), `p19_space_titan_extractor` (1) (+1 estr.) | Glacio, Lua, Marte, Mercúrio... | Sim (próprio bloco) | Era VI–VII | **MANTER** | Só aparece em Órbita/Vênus/Europa/Titã (Era VII–VIII); justo. |
| `ad_astra:etrionic_blast_furnace` | 3 | `lunar_mining_colony` (2), `p19_space_venus_vault` (1) | Lua, Vênus | Sim (próprio bloco) | Era VI–VII | **MANTER** | Só aparece na Lua e em Vênus (Era VII); justo. |
| `ad_astra:fuel_refinery` | 2 (+13 leg.) | `orbital_fuel_refinery` (1), `p19_space_mars_spaceport` (1) | Glacio, Lua, Marte, Mercúrio... | Sim (próprio bloco) | Era VI–VII | **MANTER** | Só aparece em Órbita e Marte (Era VII); justo. |
| `ad_astra:oxygen_distributor` | 38 (+13 leg.) | `lunar_mining_colony` (6), `mars_biosphere` (5), `p19_space_mars_spaceport` (3) (+21 estr.) | Glacio, Lua, Marte, Mercúrio... | Sim (próprio bloco) | Era VII (T1 — Desh) | **MANTER** | Exige Desh (Tier 1); só aparece em estruturas espaciais Era VII–VIII. |
| `ad_astra:oxygen_loader` | 34 (+13 leg.) | `lunar_mining_colony` (5), `glacio_cryo_outpost` (3), `mars_biosphere` (3) (+19 estr.) | Glacio, Lua, Marte, Mercúrio... | Sim (próprio bloco) | Era VI–VII | **MANTER** | Só aparece em estruturas espaciais Era VII–VIII; justo. |
| `ad_astra:water_pump` | 13 (+13 leg.) | `mars_biosphere` (2), `mercury_solar_observatory` (2), `orbital_derelict` (2) (+6 estr.) | Glacio, Lua, Marte, Mercúrio... | Sim (próprio bloco) | Era VII (T1 — Desh) | **MANTER** | Só aparece em estruturas espaciais Era VII–VIII; justo. |
| `ad_astra_giselle_addon:fuel_loader` | 2 (+13 leg.) | `lunar_emergency_bunker` (1), `orbital_fuel_refinery` (1) | Glacio, Lua, Marte, Mercúrio... | Sim (próprio bloco) | Era VI–VII | **MANTER** | Só aparece na Lua e Órbita (Era VII); justo. |
| `ad_astranautics:steel_engine` | 2 | `lunar_emergency_bunker` (1), `orbital_shipyard_berth` (1) | Lua, Órbita | Sim (próprio bloco) | Era VI (travado eras.json) | **MANTER** | Só aparece na Lua (Era VII); justo no espaço. Regra TIRAR se aparecer na Terra. |
| `advancedperipherals:environment_detector` | 2 (+2 leg.) | `lunar_mining_colony` (1), `p19_space_lunar_heritage` (1) | Glacio, Lua | Sim (próprio bloco) | Era III–IV | **MANTER** | Só aparece na Lua (Era VII); justo. |
| `ae2:charger` | 0 (+6 leg.) | *Apenas legado* (6 NBTs) | Glacio, Mercúrio, Órbita | Sim (próprio bloco) | Era V | **MANTER** | Apenas em 6 templates legados espaciais (inativos); 0 ativos. |
| `ae2:crafting_monitor` | 0 (+4 leg.) | *Apenas legado* (4 NBTs) | Mercúrio, Órbita | Sim (próprio bloco) | Era V | **MANTER** | Apenas em 4 templates legados espaciais (inativos); 0 ativos. |
| `aether:altar` | 1 | `p19_aether_sky_observatory` (1) | Aether | Sim (próprio bloco) | Era II (Aether) | **MANTER** | Só aparece em p19_aether_sky_observatory no Aether (Era II); justo. |
| `ars_nouveau:arcane_pedestal` | 17 | `p19_aether_rift_observatory` (9), `p19_end_containment` (4), `outer_planets_sanctuary` (3) (+1 estr.) | Planetas Externos, Overworld, The End | Sim (próprio bloco) | Era I–II (Magia) | **MANTER** | Mod de magia paralelo sem bloqueio em eras.json. |
| `ars_nouveau:imbuement_chamber` | 1 | `p19_aether_rift_observatory` (1) | Overworld | Sim (próprio bloco) | Era I–II (Magia) | **MANTER** `[DÚVIDA]` | Sem bloqueio em eras.json; poupa 1º passo do Ars Nouveau. |
| `ars_nouveau:ritual_brazier` | 1 | `p19_end_containment` (1) | The End | Sim (próprio bloco) | Era II (Magia) | **MANTER** | Só aparece no The End (acesso Era II+); justo. |
| `ars_nouveau:scribes_table` | 2 | `p19_aether_rift_observatory` (1), `p19_end_containment` (1) | Overworld, The End | Sim (próprio bloco) | Era I–II (Magia) | **MANTER** | Bancada de glifos do Ars Nouveau; sem salto de era. |
| `ars_nouveau:source_jar` | 8 | `outer_planets_sanctuary` (3), `p19_aether_rift_observatory` (2), `p19_aether_sky_observatory` (2) (+1 estr.) | Planetas Externos, Aether, Overworld | Sim (próprio bloco) | Era I–II (Magia) | **MANTER** | Jarra de Source vazia (0 source armazenado); justo. |
| `botania:mana_pool` | 1 | `p19_aether_rift_observatory` (1) | Overworld | Sim (próprio bloco) | Era I–II (Magia) | **MANTER** `[DÚVIDA]` | Sem bloqueio em eras.json; poupa 1º passo do Botania (0 mana). |
| `botania:mana_spreader` | 1 | `p19_aether_rift_observatory` (1) | Overworld | Sim (próprio bloco) | Era I–II (Magia) | **MANTER** `[DÚVIDA]` | Sem bloqueio em eras.json; poupa 1º passo do Botania. |
| `computercraft:computer_normal` | 173 (+4 leg.) | `lunar_mining_colony` (13), `glacio_cryo_outpost` (10), `mercury_solar_observatory` (10) (+57 estr.) | Glacio, Lua, Marte, Mercúrio... | Sim (próprio bloco) | Era I (pedra+redstone) | **MANTER** | Computador comum de pedra/redstone; sem salto de etapa. |
| `computercraft:disk_drive` | 4 | `mercury_solar_observatory` (2), `orbital_derelict` (1), `orbital_relay_satellite` (1) | Mercúrio, Órbita | Sim (próprio bloco) | Era I | **MANTER** | Só aparece em Mercúrio/Órbita (Era VII); justo. |
| `computercraft:monitor_normal` | 127 (+14 leg.) | `glacio_cryo_outpost` (26), `mercury_solar_observatory` (11), `orbital_derelict` (11) (+27 estr.) | Glacio, Lua, Marte, Mercúrio... | Sim (próprio bloco) | Era I (pedra+vidro) | **MANTER** | Monitor monocromático básico; justo. |
| `computercraft:printer` | 8 | `venus_atmospheric_lab` (4), `mercury_solar_observatory` (2), `orbital_derelict` (2) | Mercúrio, Vênus, Órbita | Sim (próprio bloco) | Era I | **MANTER** | Só aparece em Mercúrio/Vênus/Órbita (Era VII); justo. |
| `computercraft:speaker` | 4 | `p19_terra_alpine_village` (2), `orbital_derelict` (1), `p19_terra_rural_airfield` (1) | Overworld, Órbita | Sim (próprio bloco) | Era I | **MANTER** | Caixa de som CC:Tweaked; justo. |
| `cosmowarp:crystal_driver` | 1 | `deep_space_observatory` (1) | Órbita | Sim (próprio bloco) | Era VII–VIII | **MANTER** `[DÚVIDA]` | Quest espacial diz que pode ser feito antes da Era VIII; aparece em Órbita T1. |
| `create:andesite_casing` | 141 | `p19_small_stranded_convoy` (33), `p19_industry_quarry` (28), `industrial_bunker` (14) (+13 estr.) | Nether, Overworld | Sim (próprio bloco) | Era I–II | **MANTER** | Carcaça básica de andesito; não é ingrediente travado. |
| `create:copper_backtank` | 11 | `p19_sea_abyssal_lab` (3), `p19_sea_nodule_mine` (3), `venus_atmospheric_lab` (3) (+1 estr.) | Overworld, Vênus | Sim (próprio bloco) | Era I–II | **MANTER** | Tanque de mergulho de cobre (sem ar pré-carregado); justo. |
| `create:copper_casing` | 370 | `p19_helios_collider` (359), `industrial_bunker` (8), `p19_small_stranded_convoy` (2) (+1 estr.) | Overworld | Sim (próprio bloco) | Era I–II | **MANTER** | Carcaça básica de cobre; usada como revestimento industrial. |
| `create:factory_gauge` | 1 | `venus_atmospheric_lab` (1) | Vênus | Sim (próprio bloco) | Era II–III | **MANTER** | Só aparece em Vênus (Era VII T3); justo. |
| `create:mechanical_drill` | 12 | `p19_space_mars_ice_mine` (6), `p19_small_prospect_mine` (2), `asteroid_mining_rig` (1) (+3 estr.) | Marte, Overworld, Phobos, Órbita | Sim (próprio bloco) | Era II (Andesito) | **MANTER** `[DÚVIDA]` | Receita usa só ferro + andesito; 4 unidades no Overworld. |
| `create:mechanical_mixer` | 3 | `mars_biosphere` (2), `p19_sea_dome_settlement` (1) | Marte, Overworld | Sim (próprio bloco) | Era II (Andesito) | **MANTER** `[DÚVIDA]` | Receita usa só ferro + andesito; 1 unidade no Overworld. |
| `create:mechanical_press` | 12 | `p19_nexus_automation_foundry` (2), `p19_sea_shipyard` (2), `lunar_mining_colony` (1) (+7 estr.) | Lua, Overworld, Vênus | Sim (próprio bloco) | Era II (Andesito) | **MANTER** `[DÚVIDA]` | Receita usa 1 bloco de ferro + andesito; 9 no Overworld. |
| `create:mechanical_pump` | 27 | `p19_helios_collider` (4), `p19_sea_tanker_wreck` (3), `p19_small_water_works` (3) (+16 estr.) | Overworld | Sim (próprio bloco) | Era I–II | **MANTER** | Bomba básica de cobre/andesito; sem salto de era. |
| `create:mechanical_saw` | 6 | `p19_sea_shipyard` (3), `p19_industry_oil_rail_terminal` (1), `p19_sea_marina` (1) (+1 estr.) | Overworld | Sim (próprio bloco) | Era II (Andesito) | **MANTER** `[DÚVIDA]` | Receita usa ferro + andesito; 6 no Overworld. |
| `create:millstone` | 12 (+3 leg.) | `p19_industry_quarry` (2), `p19_link_rural` (2), `asteroid_mining_rig` (1) (+7 estr.) | Lua, Marte, Overworld, Órbita | Sim (próprio bloco) | Era II (Andesito) | **MANTER** `[DÚVIDA]` | Receita usa pedra + andesito; 8 no Overworld. |
| `create:rotation_speed_controller` | 1 | `lunar_mining_colony` (1) | Lua | Sim (próprio bloco) | Era III | **MANTER** | Só aparece na Lua (Era VII); justo. Regra TROCAR se aparecer na Terra. |
| `create:steam_engine` | 2 | `p19_nether_geothermal` (2) | Nether | Sim (próprio bloco) | Era II | **MANTER** | Só aparece em p19_nether_geothermal no Nether (Era II); justo. |
| `create:steam_whistle` | 1 | `p19_nether_geothermal` (1) | Nether | Sim (próprio bloco) | Era II | **MANTER** | Só aparece no Nether (Era II); justo. |
| `create_submarine:ballast_tank` | 12 | `p19_sea_icebreaker` (6), `crashed_submarine` (2), `p19_sea_abyssal_lab` (2) (+2 estr.) | Overworld | Sim (próprio bloco) | Era II | **MANTER** | Tanque de lastro (ferro+andesito); citado em recuperacao_tecnologica. |
| `create_submarine:barometer` | 11 | `venus_atmospheric_lab` (6), `p19_small_diver_cache` (2), `p19_small_sea_marker` (2) (+1 estr.) | Overworld, Vênus | Sim (próprio bloco) | Era II | **MANTER** | Instrumento de pressão (ferro industrial+vidro); justo. |
| `create_submarine:copper_pressurizer` | 1 | `venus_atmospheric_lab` (1) | Vênus | Sim (próprio bloco) | Era II | **MANTER** | Só aparece em Vênus (Era VII T3); justo. |
| `create_submarine:decompression_chamber` | 1 | `p19_sea_abyssal_lab` (1) | Overworld | Sim (próprio bloco) | Era II | **MANTER** | Câmara de cobre/vidro em p19_sea_abyssal_lab; sem salto de marco. |
| `create_submarine:iron_pressurizer` | 5 | `p19_sea_abyssal_lab` (1), `p19_sea_abyssal_ruins` (1), `p19_sea_dome_settlement` (1) (+2 estr.) | Overworld | Sim (próprio bloco) | Era II | **MANTER** | Pressurizador simples (ferro industrial+vidro); justo. |
| `create_submarine:water_thruster` | 6 | `p19_sea_abyssal_lab` (2), `p19_sea_nodule_mine` (2), `p19_small_diver_cache` (2) | Overworld | Sim (próprio bloco) | Era II | **MANTER** | Propulsor aquático (cobre+bomba+hélice de ferro); sem salto de marco. |
| `enderio:alloy_smelter` | 0 (+2 leg.) | *Apenas legado* (2 NBTs) | Glacio | Sim (próprio bloco) | Era IV | **MANTER** | Apenas em 2 templates legados de Glacio (inativos); 0 ativos. |
| `farmersdelight:cooking_pot` | 7 (+2 leg.) | `residential_suburb` (3), `medieval_hamlet` (2), `abandoned_modern_city` (1) (+1 estr.) | Marte, Overworld | Sim (próprio bloco) | Era I | **MANTER** | Utensílio básico de culinária; justo. |
| `farmersdelight:stove` | 8 (+2 leg.) | `residential_suburb` (3), `mars_biosphere` (2), `medieval_hamlet` (2) (+1 estr.) | Marte, Overworld | Sim (próprio bloco) | Era I | **MANTER** | Fogão básico de culinária; justo. |
| `functionalstorage:birch_4` | 12 | `p19_polar_seed_vault` (12) | Overworld | Sim (drop via código do mod) | Era I | **MANTER** | Gaveta de madeira (sem upgrades); justo. |
| `functionalstorage:oak_1` | 14 | `p19_nexus_automation_foundry` (14) | Overworld | Sim (drop via código do mod) | Era I | **MANTER** | Gaveta de madeira (sem upgrades); justo. |
| `hybrid_aquatic:bell_buoy` | 7 | `cargo_shipwreck` (2), `coastal_lighthouse_drydock` (2), `research_vessel_wreck` (2) (+1 estr.) | Overworld | Sim (próprio bloco) | Era I | **MANTER** | Boia decorativa (madeira+ouro); citado em recuperacao_tecnologica. |
| `immersiveengineering:capacitor_hv` | 11 | `lunar_mining_colony` (8), `orbital_derelict` (3) | Lua, Órbita | Sim (`immersiveengineering:tile_drop`, preserva bloco) | Era IV | **MANTER** | Só aparece na Lua (Era VII); justo. Regra TROCAR se aparecer na Terra. |
| `immersiveengineering:cloche` | 10 | `mars_biosphere` (10) | Marte | Sim (próprio bloco) | Era III | **MANTER** | Só aparece em Marte (Era VII T2); justo. |
| `immersiveengineering:furnace_heater` | 6 | `lunar_mining_colony` (4), `p19_space_glacio_shaft` (2) | Glacio, Lua | Sim (próprio bloco) | Era III | **MANTER** | Só aparece na Lua e Glacio (Era VII); justo. |
| `immersiveengineering:logic_unit` | 1 | `orbital_derelict` (1) | Órbita | Sim (`immersiveengineering:tile_drop`) | Era III | **MANTER** | Só aparece em Órbita (Era VII); justo. |
| `industrialforegoing:fluid_extractor` | 0 (+2 leg.) | *Apenas legado* (2 NBTs) | Vênus | Sim (próprio bloco) | Era IV | **MANTER** | Apenas em 2 templates legados de Vênus (inativos); 0 ativos. |
| `jurassicreborn:cleaning_station` | 2 | `p19_link_genesis` (1), `p19_link_science` (1), `p19_polar_seed_vault` (1) | Overworld | Sim (próprio bloco) | Era I–II (Genesis) | **MANTER** | Estação inicial de fósseis; 2–3 unidades no Overworld. |
| `jurassicreborn:fossil_cleaner` | 19 | `genesis_island_complex` (4), `genesis_digsite_lab` (2), `genesis_research_paddock` (2) (+7 estr.) | Overworld | Sim (próprio bloco) | Era I–II (Genesis) | **MANTER** `[DÚVIDA]` | Máquina de entrada do Genesis (ferro+redstone); citado em recuperacao_tecnologica. Aparece em 3 estruturas fora do Genesis. |
| `jurassicreborn:fossil_grinder` | 2 | `p19_genesis_secret_bunker` (1), `p19_small_genesis_hide` (1) | Overworld | Sim (próprio bloco) | Era I–II (Genesis) | **MANTER** | 2º passo inicial do Genesis (pedra reforçada+ferro); 2 unidades. |
| `lightmanscurrency:display_case` | 4 | `abandoned_modern_city` (2), `shopping_arcade` (2) | Overworld | Sim (drop via código do mod) | Era I | **MANTER** | Vitrine decorativa de loja (vazia); justo. |
| `mekanism:chemical_oxidizer` | 2 | `orbital_derelict` (1), `venus_atmospheric_lab` (1) | Vênus, Órbita | Sim (próprio bloco) | Era IV | **MANTER** | Só aparece em Órbita/Vênus (Era VII); justo. Regra TROCAR na Terra. |
| `mekanism:formulaic_assemblicator` | 1 | `orbital_derelict` (1) | Órbita | Sim (próprio bloco) | Era IV | **MANTER** | Só aparece em Órbita (Era VII); justo. Regra TROCAR na Terra. |
| `mekanism:isotopic_centrifuge` | 2 | `glacio_cryo_outpost` (2) | Glacio | Sim (próprio bloco) | Era VIII (Ultimate) | **MANTER** `[DÚVIDA]` | Só aparece em Glacio (Era VII T4, pós-Nuclear/Calorite); receita exige Ultimate Circuit. |
| `mekanism:metallurgic_infuser` | 1 | `orbital_shipyard_berth` (1) | Órbita | Sim (próprio bloco) | Era IV | **MANTER** | Só aparece em Órbita (Era VII); justo. Regra TROCAR na Terra. |
| `mekanism:precision_sawmill` | 1 | `orbital_derelict` (1) | Órbita | Sim (próprio bloco) | Era IV | **MANTER** | Só aparece em Órbita (Era VII); justo. Regra TROCAR na Terra. |
| `mekanism:pressurized_reaction_chamber` | 2 | `p19_space_mars_spaceport` (1), `p19_space_titan_extractor` (1) | Marte, Titan | Sim (próprio bloco) | Era IV–VI | **MANTER** | Só aparece em Marte/Titã (Era VII–VIII); justo. Regra TROCAR na Terra. |
| `mekanism:resistive_heater` | 3 | `glacio_cryo_outpost` (3) | Glacio | Sim (próprio bloco) | Era IV | **MANTER** | Só aparece em Glacio (Era VII T4); justo. Regra TROCAR na Terra. |
| `mekanism:rotary_condensentrator` | 3 | `mercury_solar_observatory` (1), `orbital_derelict` (1), `venus_atmospheric_lab` (1) | Mercúrio, Vênus, Órbita | Sim (próprio bloco) | Era IV | **MANTER** | Só aparece em Órbita/Vênus/Mercúrio (Era VII); justo. Regra TROCAR na Terra. |
| `mekanismgenerators:turbine_casing` | 204 | `p19_space_io_forge` (132), `p19_space_orbit_solar_array` (72) | Io, Órbita Terra | Sim (próprio bloco) | Era VI (Nuclear) | **MANTER** | Só aparece em Órbita Terra (Era VII) e Io (Era VIII); justo. Regra TROCAR < Era VI. |
| `mekanismgenerators:turbine_vent` | 48 | `p19_space_io_forge` (32), `p19_space_orbit_solar_array` (16) | Io, Órbita Terra | Sim (próprio bloco) | Era VI (Nuclear) | **MANTER** | Só aparece em Órbita Terra (Era VII) e Io (Era VIII); justo. Regra TROCAR < Era VI. |
| `minecraft:anvil` | 59 (+10 leg.) | `industrial_village` (12), `abandoned_modern_city` (7), `abandoned_nuclear_plant` (6) (+25 estr.) | Lua, Marte, Mercúrio, Overworld... | Sim (próprio bloco) | Era I | **MANTER** | Bancada vanilla; sem salto de era. |
| `minecraft:blast_furnace` | 15 | `industrial_bunker` (12), `ocean_platform` (2), `p19_space_glacio_shaft` (1) | Glacio, Overworld | Sim (próprio bloco) | Era I | **MANTER** | Fornalha vanilla; sem salto de era. |
| `minecraft:brewing_stand` | 101 (+34 leg.) | `oil_refinery_complex` (13), `abandoned_modern_city` (8), `p19_terra_university` (7) (+34 estr.) | Planetas Externos, Glacio, Lua, Marte... | Sim (próprio bloco) | Era II (Blaze Rod) | **MANTER** `[DÚVIDA]` | 101 ativos (muitos no Overworld, ex.: 13 em oil_refinery_complex); vanilla já gera em vilas/iglus, mas em menor escala. |
| `minecraft:cartography_table` | 87 (+10 leg.) | `abyssal_research_station` (5), `industrial_village` (5), `genesis_digsite_lab` (4) (+50 estr.) | Lua, Marte, Nether, Overworld... | Sim (próprio bloco) | Era I | **MANTER** | Bancada vanilla; justo. |
| `minecraft:daylight_detector` | 54 | `p19_genesis_coast_labs` (26), `abandoned_modern_city` (22), `p19_small_sea_marker` (4) (+1 estr.) | Overworld | Sim (próprio bloco) | Era I–II (Quartzo) | **MANTER** | Sensor de luz usado como teto/painel decorativo; não descompacta em quartzo. |
| `minecraft:end_rod` | 228 | `abandoned_nuclear_plant` (86), `automotive_factory` (66), `hydroelectric_dam` (30) (+14 estr.) | Lua, Overworld, The End, Órbita | Sim (próprio bloco) | Era II (End) | **MANTER** | 228 ativos usados como luminária de teto; não descompacta em blaze/chorus. |
| `minecraft:furnace` | 10 | `abyssal_research_station` (4), `ocean_platform` (3), `field_lab` (1) (+2 estr.) | Overworld | Sim (próprio bloco) | Era I | **MANTER** | Fornalha vanilla; justo. |
| `minecraft:grindstone` | 50 (+10 leg.) | `industrial_village` (9), `abandoned_nuclear_plant` (6), `abandoned_modern_city` (5) (+25 estr.) | Lua, Marte, Mercúrio, Nether... | Sim (próprio bloco) | Era I | **MANTER** | Bancada vanilla; justo. |
| `minecraft:hopper` | 22 | `deep_mining_shaft` (10), `p19_helios_thermal_plant` (6), `p19_small_rail_halt` (4) (+2 estr.) | Overworld | Sim (próprio bloco) | Era I | **MANTER** | Funil vanilla (22 ativos no Overworld); justo. |
| `minecraft:lectern` | 53 | `field_lab` (9), `p19_nexus_archive_library` (7), `submerged_atlantis_district` (5) (+19 estr.) | Aether, Mercúrio, Overworld, The End... | Sim (próprio bloco) | Era I | **MANTER** | Bancada vanilla (sem livros com loot especial); justo. |
| `minecraft:loom` | 3 | `p19_nexus_archive_library` (1), `p19_sea_dome_settlement` (1), `p19_small_fishing_pier` (1) | Overworld | Sim (próprio bloco) | Era I | **MANTER** | Bancada vanilla; justo. |
| `minecraft:observer` | 3 | `p19_space_lunar_heritage` (2), `p19_helios_thermal_plant` (1) | Lua, Overworld | Sim (próprio bloco) | Era II (Quartzo) | **MANTER** | Apenas 1 no Overworld e 2 na Lua; impacto mínimo. |
| `minecraft:repeater` | 1 | `lunar_crashed_probe` (1) | Lua | Sim (próprio bloco) | Era I | **MANTER** | Só 1 na Lua; justo. |
| `minecraft:smithing_table` | 59 (+10 leg.) | `industrial_village` (9), `abandoned_nuclear_plant` (6), `coastal_lighthouse_drydock` (3) (+33 estr.) | Lua, Marte, Overworld, Vênus... | Sim (próprio bloco) | Era I | **MANTER** | Bancada vanilla; justo. |
| `minecraft:smoker` | 29 | `field_lab` (5), `industrial_bunker` (5), `p19_small_trail_shelter` (3) (+13 estr.) | Aether, Nether, Overworld, The End... | Sim (próprio bloco) | Era I | **MANTER** | Defumador vanilla; justo. |
| `minecraft:stonecutter` | 4 | `lunar_mining_colony` (2), `orbital_derelict` (1), `p19_sea_shipyard` (1) | Lua, Overworld, Órbita | Sim (próprio bloco) | Era I | **MANTER** | Cortador vanilla; justo. |
| `modern_industrialization:bronze_macerator` | 0 (+3 leg.) | *Apenas legado* (3 NBTs) | Lua | Sim (próprio bloco) | Era III–IV | **MANTER** | Apenas em 3 templates legados lunares (inativos); 0 ativos. |
| `modular_machinery_reborn:weather_sensor` | 2 | `venus_atmospheric_lab` (2) | Vênus | Sim (próprio bloco) | Era IV+ | **MANTER** | Só aparece em Vênus (Era VII T3); justo. |
| `pneumaticcraft:pressure_chamber_wall` | 0 (+2 leg.) | *Apenas legado* (2 NBTs) | Vênus | Sim (próprio bloco) | Era III–IV | **MANTER** | Apenas em 2 templates legados de Vênus (inativos); 0 ativos. |
| `pneumaticcraft:refinery_output` | 0 (+2 leg.) | *Apenas legado* (2 NBTs) | Vênus | Sim (próprio bloco) | Era III–IV | **MANTER** | Apenas em 2 templates legados de Vênus (inativos); 0 ativos. |
| `pneumaticcraft:thermopneumatic_processing_plant` | 1 (+2 leg.) | `glacio_cryo_outpost` (1) | Glacio, Vênus | Sim (próprio bloco) | Era IV | **MANTER** | Só aparece ativo em Glacio (Era VII T4); justo. Regra TROCAR < Era IV. |
| `rocketnautics:booster_thruster` | 1 | `lunar_emergency_bunker` (1) | Lua | Sim (próprio bloco) | Era VI (travado eras.json) | **MANTER** | Só aparece na Lua (Era VII); justo no espaço. Regra TIRAR se aparecer na Terra. |
| `rocketnautics:magnetic_stabilizer` | 3 | `deep_space_observatory` (1), `orbital_fuel_refinery` (1), `orbital_relay_satellite` (1) | Órbita | Sim (próprio bloco) | Era VI–VII | **MANTER** | Só aparece em Órbita (Era VII); justo. |
| `rocketnautics:rcs_thruster` | 7 | `orbital_relay_satellite` (3), `asteroid_mining_rig` (2), `orbital_derelict` (1) (+1 estr.) | Órbita | Sim (próprio bloco) | Era VI (travado eras.json) | **MANTER** | Só aparece em Órbita (Era VII); justo no espaço. Regra TIRAR se aparecer na Terra. |
| `rocketnautics:rocket_thruster` | 1 | `orbital_shipyard_berth` (1) | Órbita | Sim (próprio bloco) | Era VI (travado eras.json) | **MANTER** | Só aparece em Órbita (Era VII); justo no espaço. Regra TIRAR se aparecer na Terra. |
| `simulated:laser_sensor` | 1 | `venus_atmospheric_lab` (1) | Vênus | Sim (próprio bloco) | Era III | **MANTER** | Só aparece em Vênus (Era VII T3); justo. |
| `simulated:optical_sensor` | 1 | `venus_atmospheric_lab` (1) | Vênus | Sim (próprio bloco) | Era III | **MANTER** | Só aparece em Vênus (Era VII T3); justo. |
| `tfmg:accumulator` | 2 | `lunar_mining_colony` (2) | Lua | Sim (próprio bloco) | Era III | **MANTER** | Só aparece na Lua (Era VII); justo. |

### 5.3 Templates legados fora de pool ativo (13 NBTs)

Os 13 arquivos listados em `legacy_templates` no `pack/structures/manifest.json` não são mais sorteados no worldgen, mas continuam no repositório. Ao rodar o verificador com `--include-legacy`, aparecem **+11 violações adicionais** (todas em `LEGACY:lunar_mining_colony` e `LEGACY:orbital_derelict`): `ad_astra:cryo_freezer` (x5), `ad_astra:energizer` (x5) e `createdeco:blue_shipping_container` (x570). Recomenda-se ignorá-los ou removê-los quando a limpeza da Fase 19 for consolidada.

---

## 6. Auditoria de Baús — Tabelas de Loot Acima da Etapa (Somente Propostas)

Das **339 tabelas de loot** em `pack/kubejs/data/ascension/loot_table/`, o verificador identificou **407 ocorrências** acima da etapa de acesso, envolvendo **52 itens únicos**. **Nenhuma tabela foi editada** — abaixo seguem apenas as propostas para aplicação posterior.

| Item no baú | Etapa do item | Acesso mínimo da tabela | Qtd tabelas | Dimensões afetadas | Exemplos de tabelas | Proposta |
|---|---|---|---|---|---|---|
| `pneumaticcraft:printed_circuit_board` | Era VI | Era I | 9 | Overworld | `chests/bunker_archive`, `chests/p12_hydro_control`, `chests/p12_hydro_core`, `chests/p12_mine_core` (+5) | TIRAR das 9 tabelas do Overworld (ingrediente direto do marco Era VI aerospace_controller); manter apenas em p17_observatory_vault (Órbita). |
| `ad_astra_giselle_addon:rocket_sensor` | Era VI | Era I | 1 | Overworld | `chests/airport_tower` | TIRAR de airport_tower (Overworld, item espacial Era VI+). |
| `ae2:logic_processor` | Era V | Era I | 11 | Overworld | `chests/field_archive`, `chests/p12_auto_core`, `chests/p12_city_admin`, `chests/p12_city_vault` (+7) | TIRAR das 11 tabelas do Overworld (Era V); manter em p17_observatory_tech (Órbita). |
| `refinedstorage:basic_processor` | Era V | Era I | 7 | Overworld | `chests/field_archive`, `chests/p12_auto_core`, `chests/p12_city_admin`, `chests/p12_city_vault` (+3) | TIRAR das 7 tabelas do Overworld (processador RS Era V). |
| `ae2:certus_quartz_crystal` | Era V | Era I | 4 | Overworld | `chests/field_radio`, `chests/p12_data_center`, `chests/p19_nexus_data`, `chests/park_radio` | Avaliar/TIRAR das 4 tabelas do Overworld (dispensa busca de meteorito AE2). |
| `ae2:calculation_processor` | Era V | Era I | 3 | Overworld, The End | `chests/p19_end_containment_log`, `chests/p19_nexus_data`, `chests/p19_site_zero_council` | TIRAR de p19_nexus_data, p19_site_zero_council e p19_end_containment_log (Era V no Overworld/End). |
| `ae2:fluix_crystal` | Era V | Era I | 3 | Overworld | `chests/field_radio`, `chests/p12_data_center`, `chests/park_radio` | TIRAR das 3 tabelas do Overworld (ingrediente direto do marco Era V); manter em mars_comms. |
| `refinedstorage:quartz_enriched_iron` | Era V | Era I | 3 | Overworld | `chests/field_radio`, `chests/p12_data_center`, `chests/park_radio` | TIRAR das 3 tabelas do Overworld (ingrediente direto do marco Era V). |
| `ae2:cell_component_1k` | Era V | Era I | 1 | Overworld | `chests/p19_nexus_data` | TIRAR de p19_nexus_data (Overworld, célula de armazenamento ME Era V). |
| `ae2:printed_silicon` | Era V | Era I | 1 | Overworld | `chests/p12_nuclear_control` | TIRAR de abandoned_nuclear_plant (Overworld). |
| `industrialforegoing:plastic` | Era IV | Era I | 25 | Overworld | `chests/bunker_archive`, `chests/bunker_power`, `chests/bunker_pumps`, `chests/bunker_workshop` (+21) | TIRAR das 25 tabelas do Overworld (pula cadeia de látex/plástico Era IV). |
| `ascension:ancient_telemetry_chip` | Era IV | Era I | 24 | Overworld | `chests/p12_atlantis_archive`, `chests/p12_atlantis_berth`, `chests/p12_atlantis_sanctuary`, `chests/p12_auto_core` (+20) | DÚVIDA: Phase 4 previa só em Ancient City/Stronghold/Lua, mas hoje está em 25+ tabelas de superfície do Overworld (atalho para 2x digital_processor). |
| `mekanism:alloy_infused` | Era IV | Era I | 21 | Overworld | `chests/bunker_archive`, `chests/bunker_power`, `chests/bunker_pumps`, `chests/bunker_workshop` (+17) | TIRAR das tabelas do Overworld (20 tabelas, componente Era IV); manter nas tabelas espaciais (Era VII+). |
| `oritech:biosteel_ingot` | Era IV | Era I | 16 | Overworld | `chests/bunker_archive`, `chests/bunker_power`, `chests/bunker_pumps`, `chests/bunker_workshop` (+12) | TIRAR das 16 tabelas do Overworld (ingrediente direto do marco Era IV digital_processor). |
| `mekanism:basic_control_circuit` | Era IV | Era I | 15 | Overworld | `chests/field_archive`, `chests/p12_auto_core`, `chests/p12_city_admin`, `chests/p12_city_vault` (+11) | TIRAR das 15 tabelas do Overworld (componente Era IV); manter em p17_shipyard_vault (Órbita). |
| `enderio:basic_capacitor` | Era IV | Era I | 11 | Overworld | `chests/field_archive`, `chests/p12_auto_core`, `chests/p12_city_admin`, `chests/p12_city_vault` (+7) | TIRAR das 11 tabelas do Overworld (componente Era IV). |
| `mekanism:advanced_control_circuit` | Era IV | Era I | 10 | Overworld | `chests/airport_tower`, `chests/bunker_archive`, `chests/p12_hydro_control`, `chests/p12_hydro_core` (+6) | TIRAR das 10 tabelas do Overworld (ingrediente direto do marco Era IV digital_processor). |
| `enderio:double_layer_capacitor` | Era IV | Era I | 6 | Overworld | `chests/bunker_archive`, `chests/p12_hydro_control`, `chests/p12_hydro_core`, `chests/p12_mine_core` (+2) | TIRAR das 6 tabelas do Overworld (ingrediente direto do marco Era IV digital_processor). |
| `modern_industrialization:analog_circuit` | Era IV | Era I | 6 | Overworld | `chests/bunker_archive`, `chests/p12_hydro_control`, `chests/p12_hydro_core`, `chests/p12_mine_core` (+2) | TIRAR das 6 tabelas do Overworld (circuito elétrico MI Era IV). |
| `oritech:motor` | Era IV | Era I | 6 | Overworld | `chests/bunker_archive`, `chests/p12_hydro_control`, `chests/p12_hydro_core`, `chests/p12_mine_core` (+2) | TIRAR das 6 tabelas do Overworld (componente chave das máquinas Oritech Era IV). |
| `enderio:dark_steel_ingot` | Era IV | Era I | 3 | Overworld | `chests/p12_nuclear_admin`, `chests/p12_nuclear_control`, `chests/p12_nuclear_core` | TIRAR das 3 tabelas de abandoned_nuclear_plant (Overworld). |
| `mekanism:basic_energy_cube` | Era IV | Era I | 3 | Overworld | `chests/p12_nuclear_admin`, `chests/p12_nuclear_control`, `chests/p12_nuclear_core` | TIRAR máquina pronta das 3 tabelas de abandoned_nuclear_plant (Overworld). |
| `immersiveengineering:component_electronic_adv` | Era IV | Era I | 2 | Overworld | `chests/p12_nuclear_core`, `chests/p19_helios_source` | TIRAR de p12_nuclear_core e p19_helios_source (Overworld, Era IV). |
| `mekanism:alloy_reinforced` | Era IV | Era I | 1 | Overworld | `chests/p12_nuclear_core` | TIRAR de p12_nuclear_core (Overworld, ingrediente direto Era IV); manter em p17_refinery_vault (Órbita). |
| `mekanism:hdpe_sheet` | Era IV | Era I | 1 | Overworld | `chests/p12_nuclear_core` | TIRAR de p12_nuclear_core (Overworld); manter em p19_space_europa_dock (Europa). |
| `create:precision_mechanism` | Era III | Era I | 19 | Overworld | `chests/abyss_archive`, `chests/airport_tower`, `chests/p12_atlantis_archive`, `chests/p12_atlantis_sanctuary` (+15) | TIRAR das 19 tabelas do Overworld (componente caro Era III). |
| `immersiveengineering:coil_lv` | Era III | Era I | 16 | Overworld | `chests/bunker_archive`, `chests/bunker_power`, `chests/bunker_pumps`, `chests/bunker_workshop` (+12) | TIRAR das 16 tabelas do Overworld (ingrediente direto do marco Era III electrical_core). |
| `pneumaticcraft:ingot_iron_compressed` | Era III | Era I | 16 | Overworld | `chests/bunker_archive`, `chests/bunker_power`, `chests/bunker_pumps`, `chests/bunker_workshop` (+12) | TIRAR das 16 tabelas do Overworld (pula entrada do PneumaticCraft). |
| `create:electron_tube` | Era III | Era I | 15 | Overworld | `chests/airport_workshop`, `chests/p12_auto_core`, `chests/p12_city_rooftop`, `chests/p12_hydro_control` (+11) | TIRAR das 15 tabelas do Overworld (ingrediente direto do marco Era III). |
| `tfmg:plastic_sheet` | Era III | Era I | 10 | Overworld | `chests/p12_oil_refinery`, `chests/p12_refinery_control`, `chests/p12_refinery_core`, `chests/p12_refinery_lab` (+6) | TIRAR das 10 tabelas do Overworld (unificado com #c:plastics, pula refino Era III–IV). |
| `immersiveengineering:component_electronic` | Era III | Era I | 9 | Overworld | `chests/p12_city_rooftop`, `chests/p12_hydro_control`, `chests/p12_nuclear_control`, `chests/p12_refinery_control` (+5) | TIRAR das 9 tabelas do Overworld (Era III–IV). |
| `immersiveengineering:component_steel` | Era III | Era I | 9 | Nether, Overworld | `chests/p12_auto_core`, `chests/p12_hydro_core`, `chests/p12_nuclear_admin`, `chests/p12_nuclear_control` (+5) | TIRAR das tabelas do Overworld (Era III). |
| `create_submarine:oxygene_diffuser` | Era III | Era I | 6 | Overworld | `chests/abyss_archive`, `chests/p12_atlantis_archive`, `chests/p12_atlantis_sanctuary`, `chests/port_captain` (+2) | TIRAR das 6 tabelas do Overworld (máquina Era III e ingrediente direto de abyssal_catalyst). |
| `create_submarine:sonar` | Era III | Era I | 6 | Overworld | `chests/abyss_archive`, `chests/p12_atlantis_archive`, `chests/p12_atlantis_sanctuary`, `chests/port_captain` (+2) | TIRAR das 6 tabelas do Overworld (máquina Era III com Precision Mechanism). |
| `tfmg:steel_mechanism` | Era III | Era I | 5 | Overworld | `chests/p12_auto_core`, `chests/p12_refinery_control`, `chests/p12_refinery_core`, `chests/p12_refinery_lab` (+1) | TIRAR das 5 tabelas do Overworld (componente Era III). |
| `createdieselgenerators:distillation_controller` | Era III | Era I | 3 | Overworld | `chests/p12_refinery_control`, `chests/p12_refinery_lab`, `chests/rig_control` | TIRAR das 3 tabelas do Overworld (controlador de torre de destilação Era III). |
| `tfmg:surface_scanner` | Era III | Era I | 3 | Overworld | `chests/p12_refinery_control`, `chests/p12_refinery_lab`, `chests/rig_control` | TIRAR das 3 tabelas do Overworld (máquina TFMG Era III). |
| `create:railway_casing` | Era III | Era I | 2 | Overworld | `chests/p19_industry_oil_office`, `chests/p19_small_rail_halt` | TIRAR das 2 tabelas do Overworld (exige Brass Casing + Sturdy Sheet). |
| `minecraft:enchanted_golden_apple` | Era III | Era I | 1 | Overworld | `chests/p12_hospital_vault` | Avaliar/TIRAR de p12_hospital_vault (Overworld Era I). |
| `minecraft:totem_of_undying` | Era III | Era I | 1 | Overworld | `chests/p12_hospital_vault` | Avaliar/TIRAR de p12_hospital_vault (Overworld Era I, item de Woodland Mansion/Raid). |
| `tfmg:circuit_board` | Era III | Era I | 1 | Overworld | `chests/p12_refinery_control` | TIRAR de p12_refinery_control (Overworld). |
| `create:brass_ingot` | Era II | Era I | 49 | Overworld | `chests/airport_cargo`, `chests/airport_luggage`, `chests/airport_workshop`, `chests/bunker_archive` (+45) | Avaliar/TIRAR das 49 tabelas do Overworld (ingrediente direto do marco Era II, pula Blaze Burner). |
| `immersiveengineering:component_iron` | Era II | Era I | 31 | Overworld | `chests/bunker_archive`, `chests/bunker_cooling`, `chests/bunker_crew`, `chests/bunker_dispatch` (+27) | Avaliar/reduzir nas 31 tabelas do Overworld (ingrediente direto do marco Era II mechanical_assembly, Rota B). |
| `cosmowarp:warp_crystal` | Era VIII (T5) | Era VII (T1) | 2 | Órbita | `chests/p17_asteroid_vault`, `chests/p17_observatory_vault` | TIRAR de p17_asteroid_vault e p17_observatory_vault (Órbita Tier 1, Era VII — componente do Warp Drive Era VIII). |
| `adastraplanets:abyssium_nugget` | Era VIII (T5) | Era VII (T1) | 1 | Órbita | `chests/p12_orbital` | TIRAR de p12_orbital (Órbita Tier 1, Era VII) — Abyssium é metal de Europa (Tier 5, Era VIII). |
| `adastraplanets:albedon_nugget` | Era VIII (T5) | Era VII (T1) | 1 | Órbita | `chests/p12_orbital` | TIRAR de p12_orbital (Órbita Tier 1, Era VII) — metal de planeta externo (Era VIII+). |
| `adastraplanets:aurorium_nugget` | Era VIII (T5) | Era VII (T1) | 1 | Órbita | `chests/p12_orbital` | TIRAR de p12_orbital (Órbita Tier 1, Era VII) — Aurorium é metal de Ganimedes (Tier 5, Era VIII). |
| `minecraft:diamond_pickaxe` | Era II | Era I | 1 | Overworld | `chests/p12_mine_core` | Avaliar/TIRAR de p12_mine_core (Overworld Era I, pula a picareta de ferro da Era I). |
| `ad_astra:ostrum_ingot` | Era VII (T2) | Era VII (T1) | 2 | Lua, Órbita | `chests/lunar_parts`, `chests/p12_orbital` | TIRAR de lunar_parts (Lua) e p12_orbital (Órbita Tier 1) — Ostrum é metal exclusivo de Marte (Tier 2) e ingrediente do marco Era VII. |
| `ad_astra:ostrum_plate` | Era VII (T2) | Era VII (T1) | 2 | Órbita | `chests/p17_observatory_vault`, `chests/p17_refinery_vault` | TIRAR de p17_observatory_vault e p17_refinery_vault (Órbita Tier 1, antes de Marte). |
| `ad_astra:cryo_freezer` | Era VII (T2) | Era VII (T1) | 1 | Órbita | `chests/p17_refinery_vault` | TIRAR máquina pronta de p17_refinery_vault (Órbita Tier 1, receita exige Ostrum de Marte). |
| `ad_astra:energizer` | Era VII (T2) | Era VII (T1) | 1 | Órbita | `chests/p17_refinery_vault` | TIRAR máquina pronta de p17_refinery_vault (Órbita Tier 1, receita exige Ostrum de Marte). |

---

## 7. Dúvidas que Exigem Decisão de Balanceamento

Nos pontos abaixo, os documentos atuais do pack têm conflito direto (por exemplo, quests que pedem para saquear a máquina vs. regra de não pular etapa) ou não definem explicitamente a etapa do item:

1. **Conflito com a quest `recuperacao_tecnologica.snbt` e `tools/audit_scenarios.py`:** O capítulo *Recuperação Tecnológica* (e a lista `REQUIRED` de `audit_scenarios.py`) foi escrito para incentivar o jogador a encontrar exatamente `immersiveengineering:heavy_engineering`, `bigreactors:reinforced_turbinecasing`, `refinedstorage:machine_casing`, `ae2:drive`, `jurassicreborn:dna_processor`, `jurassicreborn:fossil_cleaner`, `tfmg:surface_scanner`, `tfmg:steel_distillation_controller`, `createdieselgenerators:diesel_engine`, `pneumaticcraft:refinery`, `modern_industrialization:steel_compressor`, `mekanism:crusher`, `mekanism:enrichment_chamber`, `create_submarine:{sonar,oxygene_diffuser,ballast_tank}`, `aeronautics:gyroscopic_propeller_bearing`, `create:track_signal` e `railways:semaphore`. **Decisão:** trocar tudo por blocos decorativos e depois adaptar essa quest (para exploração/loot justo ou para estruturas espaciais), ou manter alguns itens de baixa gravidade como `heavy_engineering` / `machine_casing` / `reinforced_turbinecasing` (carcaças estruturais que não funcionam sozinhas)?
2. **Cadeia do Projeto Genesis (`jurassicreborn`):** `dna_processor` (12 unid.) pula a etapa inicial do Genesis, enquanto `fossil_cleaner` (19 unid., sendo 3 fora do parque Genesis — `p19_sea_abyssal_lab`, `p19_sea_icebreaker`, `p19_link_science`) é a máquina de entrada (receita de ferro+redstone). Além disso, `jurassicreborn:dna_extractor` em `p19_polar_seed_vault` tem nota em `docs/phase18` indicando possível uso puramente decorativo no JR 1.4.2. **Decisão:** manter só o `fossil_cleaner` nas estruturas Genesis e trocar todo o resto, ou trocar até o `fossil_cleaner`?
3. **`ascension:ancient_telemetry_chip` em baús de superfície:** `docs/phase4-progression.md` previa o chip só em Ancient City, Stronghold e masmorras lunares, mas hoje ele aparece em **25+ tabelas de superfície do Overworld** (onde 2 chips + 2 circuits rendem um atalho para `ascension:digital_processor` da Era IV). **Decisão:** restringir de volta a estruturas raras/subterrâneas e Lua, ou manter na superfície?
4. **Bioma `ad_astra:orbit` em `earth_orbit` (Tier 1) + minérios em `asteroid_mining_rig`:** Estruturas marcadas com o bioma `ad_astra:orbit` nascem também em Órbita da Terra (foguete Tier 1). Em `asteroid_mining_rig` há **44 `ad_astra:moon_desh_ore`**, **43 `rocketnautics:titanium_ore`** e **30 `cosmowarp:moon_crystal_ore`**, e em `deep_space_observatory` há 1 `cosmowarp:crystal_driver`. **Decisão:** limitar esses minérios a um pequeno adorno (`≤8`) / trocar `moon_crystal_ore`, ou considerar justo pois Órbita e Lua dividem o Tier 1?
5. **`ad_astra:gravity_normalizer` vs. `ad_astra_giselle_addon:gravity_normalizer`:** O `pack/progression/eras.json` trava `ad_astra_giselle_addon:gravity_normalizer` na Era VIII, mas `orbital_derelict` (Órbita Tier 1, Era VII) contém `ad_astra:gravity_normalizer` (do mod base). **Decisão:** trocar o bloco em `orbital_derelict` para respeitar a Era VIII, ou manter?
6. **`mekanism:isotopic_centrifuge` em Glacio (Tier 4, Era VII):** A receita usa `Ultimate Control Circuit` (Era VIII), mas só aparece em `glacio_cryo_outpost` (x2, fim da Era VII). **Decisão:** manter como recompensa de Glacio ou trocar por `factory_blocks:fan_side`?
7. **Etapa de acesso do The End (`p19_end_outpost`, `p19_end_containment`):** Assumimos acesso conservador na Era II (igual ao vanilla), o que reprova `extended_industrialization:lv_solar_panel` (x4) em `p19_end_outpost` e `ae2:calculation_processor` em `p19_end_containment_log`. **Decisão:** o acesso esperado ao The End é mesmo Era II–III (mantendo a reprovação) ou Era V+?
8. **Máquinas básicas de Andesito do Create no Overworld:** `mechanical_press` (9 no Overworld), `mechanical_drill` (4), `mechanical_saw` (6), `millstone` (8), `mechanical_mixer` (1) e `createaddition:rolling_mill` (2). Hoje estão como `MANTER [DÚVIDA]` (exceto `rolling_mill`, marcado `TROCAR [DÚVIDA]`), pois usam só ferro e andesito. **Decisão:** manter como peças básicas ou exigir que o jogador fabrique até a primeira prensa/moinho?
9. **Contêineres `createdeco:*_shipping_container` em massa:** Eles herdam o comportamento funcional do `create:item_vault` e aparecem em volumes enormes (ex.: 570 em um template legado, 104 em `abandoned_hospital`, 112 em `abandoned_modern_city`). Colocamos limite de `16` por estrutura (trocando excesso por `immersiveengineering:sheetmetal_colored_*`). **Decisão:** limite de 16 está bom ou prefere trocar 100% (limite `0`)?
10. **Blocos secundários de magia e vanilla no Overworld:** `minecraft:brewing_stand` (101 ativos, ex.: 13 em `oil_refinery_complex` — receita exige Blaze Rod), `ars_nouveau:imbuement_chamber` (1), `botania:mana_pool` (1) e `botania:mana_spreader` (1) em `p19_aether_rift_observatory`, e `actuallyadditions:coffee_machine` (2). **Decisão:** manter como estão ou trocar `brewing_stand` excessivos e as 3 peças iniciais de magia?
11. **`ad_astra:calorite_ingot` em `p12_mercury_obs` (Mercúrio):** Mercúrio e Vênus usam ambos foguete Tier 3 (`7.4`), mas Calorite é nativo de Vênus. **Decisão:** manter Calorite no baú de Mercúrio ou deixar exclusivo de Vênus/Glacio?

---

## 8. Verificador Automático e Resultado no Estado Atual

O verificador foi criado em dois arquivos fáceis de manter:

- **Script:** `tools/audit_structure_progression.py` (lê todos os `.nbt` em paralelo via `ProcessPoolExecutor` usando `tools/nbt_lib.py`, valida etapa mínima, limite de blocos de armazenamento, Block Entities pré-carregadas e, opcionalmente, tabelas de loot).
- **Regras editáveis:** `tools/structure_progression_rules.json` (seções `dimension_access_tier`, `structure_access_overrides`, `namespace_defaults`, `decorative_allowlist`, `block_rules` e `loot_rules`).

### Como executar

```bash
# Checagem padrão (todos os 307 NBTs ativos em 123 estruturas + Block Entities)
python tools/audit_structure_progression.py

# Incluir auditoria das tabelas de loot referenciadas
python tools/audit_structure_progression.py --check-loot

# Incluir também os 13 templates legados fora de pool ativo
python tools/audit_structure_progression.py --include-legacy --check-loot

# Exportar relatório completo em JSON
python tools/audit_structure_progression.py --check-loot --json dist/auditoria_progressao.json
```

### Resultado contra o estado atual (`6d9d8e9`)

- **Comando:** `python tools/audit_structure_progression.py --check-loot`
- **Exit code:** `1` *(falha esperada — existem violações ativas)*
- **Resumo impresso:**

```text
Estruturas: 123 | NBTs lidos: 321 (ativos=307, legados=13, órfãos=1)
Violações de blocos: 359 ocorrências (153 blocos únicos em 93 estruturas) | BlockEntities com carga: 0 | Violações de loot: 407
```

- Com `--include-legacy --check-loot`:

```text
Estruturas: 123 | NBTs lidos: 321 (ativos=307, legados=13, órfãos=1)
Violações de blocos: 370 ocorrências (153 blocos únicos em 95 estruturas) | BlockEntities com carga: 0 | Violações de loot: 407
```

---

## 9. Aplicação Automática das Trocas (Passo Pós-Gerador)

As decisões conservadoras de blocos foram consolidadas em `tools/structure_progression_rules.json` e aplicadas automaticamente por `tools/apply_structure_progression.py`:

- **Idempotente e determinístico:** lê `tools/structure_progression_rules.json`, substitui blocos acima da etapa ou acima de `max_count_per_structure`, preserva propriedades válidas de orientação (`facing`, `axis`, `waterlogged`, etc.), remove o BlockEntity (`nbt`) da máquina trocada e mantém intactos baús, barris, `LootTable`, portas, jigsaws, `size`, `DataVersion` e a contagem total de blocos. Também mantém sincronizados `pack/structures/manifest.json` e `pack/structures/f19/*.json`.
- **Reaplicação após geradores:** basta rodar `python tools/apply_structure_progression.py` depois de `tools/generate_structures.py` ou `tools/structures_p19/make.py` (na segunda execução, o resultado é `0 NBTs alterados / 0 blocos trocados`).
- **Resultado da aplicação:** **162 NBTs alterados**, **16.127 blocos trocados** (**155 IDs únicos**), `manifest.json` atualizado e **75 fichas F19** atualizadas (`218/218` aprovadas em `catalog.inspect`, 0 erros).
- **Exceções ferroviárias com limite (`allowed_structure_caps`):** `railways:semaphore` e `create:track_signal` permanecem permitidos (até `4` por construção) nas 6 estruturas ferroviárias (`metro_station_ruin`, `rail_depot`, `genesis_monorail_quarantine`, `p19_small_rail_halt`, `p19_city_rail_viaduct`, `p19_industry_oil_rail_terminal`); fora delas ou acima do limite, a troca continua ativa.
- **Painéis solares:** substituídos por `immersiveengineering:slab_sheetmetal_colored_blue` (`type=bottom, waterlogged=false`), laje metálica azul escura e baixa que preserva o visual de painel solar sem gerar energia nem desmontar em recurso caro.
- **Exceções temporárias visíveis no verificador e no aplicador:**
  - `abandoned_nuclear_plant` (`abandoned_nuclear_plant_a`, `abandoned_nuclear_plant_b`) — em reconstrução em paralelo; será incluída na integração.
  - `orbital_fuel_refinery` (`orbital_fuel_refinery`) — em ajuste em outra branch; será incluída na integração.
- **Verificador após a aplicação:** `python tools/audit_structure_progression.py` passa com **exit 0** (`0` violações de blocos fora das 2 exceções temporárias visíveis; `0` BlockEntities com carga). `audit_scenarios.py`, `audit_structures.py` e `audit_progression.py` passam com **0 erros**.

---

## 10. Missões Afetadas em `recuperacao_tecnologica.snbt` (Somente Proposta — Arquivo Não Editado)

| Missão (ID) | Situação atual | Proposta de ajuste (tarefa + texto) |
|---|---|---|
| **Kit de Desmontagem** (`25B62E2539C7E5F0`) | **Texto errado:** promete máquinas desmontáveis de Mekanism, IE, PneumaticCraft e Ender IO nas ruínas do Overworld. | **Tarefa:** manter checkmark. **Texto proposto:** *"As ruínas guardam peças básicas, blocos industriais e equipamentos compatíveis com cada região. Leve Wrench do Create, picareta de ferro, baú portátil e comida. Máquinas de eras avançadas foram preservadas apenas em instalações espaciais, quando você já tiver tecnologia para chegar até lá."* |
| **Blocos de Engenharia** (`2ADD84D511DF6802`) | **Impossível por saque + texto errado:** pede `immersiveengineering:heavy_engineering` (trocado por `factory_blocks:engineer`) e cita compressor na fábrica e crusher/enrichment na mina (trocados). | **Tarefa proposta:** trocar item para `factory_blocks:engineer` (ou `create:industrial_iron_block` / checkmark de exploração). **Texto proposto:** *"O bunker industrial, a fábrica automotiva e a mina profunda preservam estruturas metálicas e painéis de engenharia pesada reaproveitáveis na sua oficina. Procure a sala técnica no andar de faixa laranja e leve os blocos industriais decorativos; os baús continuam com suprimentos individuais pelo Lootr."* |
| **Turbina sem Dono** (`1C424548680C0783`) | **Impossível por saque na hidrelétrica (e na usina nuclear após integração) + texto errado:** pede `bigreactors:reinforced_turbinecasing` (trocado por `factory_blocks:fan_side`). | **Tarefa proposta:** trocar item para `factory_blocks:fan_side` (ou mover a missão de carcaça de turbina para instalações espaciais da Era VII+). **Texto proposto:** *"A hidrelétrica e a usina abandonada ainda exibem grandes dutos e painéis de ventilação da casa de máquinas. O maquinário nuclear útil já foi desmontado antes do abandono, mas você pode aproveitar os painéis industriais e os baús da sala de controle."* |
| **Laboratório de Fósseis** (`7998F7AEADD58D7D`) | **Tarefa OK** (`jurassicreborn:fossil_cleaner` mantido nas estruturas Genesis), **texto parcialmente errado:** cita o `DNA Processor` ao lado (trocado por `factory_blocks:gcircuit`). | **Tarefa:** manter `jurassicreborn:fossil_cleaner`. **Texto proposto:** *"Procure o Fossil Cleaner no laboratório da escavação, no parque ou no núcleo de operações das ilhas Genesis. Ele lava fósseis para iniciar sua linha genética; os demais equipamentos de DNA terão de ser fabricados na sua base conforme a progressão."* |
| **Servidores Abandonados** (`698483D856C3EBA4`) | **Impossível por saque + texto errado:** pede `refinedstorage:machine_casing` e cita `ae2:drive` no centro de dados (trocados por `factory_blocks:metalbox` e `factory_blocks:megacell`). | **Tarefa proposta:** trocar item para `computercraft:computer_normal` (mantido no centro de dados) ou `factory_blocks:megacell`. **Texto proposto:** *"O centro de dados ainda mantém terminais do CC: Tweaked e racks industriais antigos. Os núcleos de rede digital não sobreviveram ao abandono, mas os computadores comuns podem ser retirados e programados na sua base."* |
| **Semáforos e Trilhos** (`3293B8E6AC480C25`) | **OK (volta a funcionar):** `railways:semaphore` e `create:track_signal` mantidos nas construções ferroviárias com exceção por construção (`≤4`). | **Manter tarefa e texto atuais** (sem alteração necessária). |
| **Boias e Sinais do Mar** (`1F508A2B61824C48`) | **Tarefa OK** (`hybrid_aquatic:bell_buoy` mantido), **texto parcialmente errado:** cita `sonar` e `oxygene_diffuser` na base abissal e no submarino (trocados por `factory_blocks:gcircuit` e `factory_blocks:vent`). | **Tarefa:** manter `hybrid_aquatic:bell_buoy`. **Texto proposto:** *"Procure o par de boias no armazém do porto, nos cargueiros ou navios de pesquisa naufragados e na doca do farol e leve a que tem sino. A base abissal e o submarino acidentado ainda preservam tanques de lastro e hélices básicas; deixe uma rota de subida livre antes de descer."* |
| **Parque com Peças Antigas** (`32E073DAE2C9DC91`) e **Base de Segunda Mão** (`303066B8BE5B9DFA`) | **Sem quebra direta** (cercas, aço corrugado e móveis mantidos; `Base de Segunda Mão` apenas depende de `Blocos de Engenharia`). | Manter textos atuais após atualizar `Blocos de Engenharia`. |

---

## 11. Proposta Curta para os Baús (Aguardando Decisão — Nenhum Loot Alterado)

- **Regra única por etapa:** nenhum baú pode sortear item cuja `min_tier` seja maior que a etapa de acesso da estrutura (`Overworld = Era I`, `Nether/Aether/End = Era II`, `Órbita/Lua = Era VII T1`, `Marte/Fobos = T2`, `Vênus/Mercúrio = T3`, `Glacio = T4`, `Luas externas = Era VIII+`).
- **Volume atingido:** saem **52 itens únicos** em **419 entradas de pool** distribuídas por **117 tabelas** (407 pares item-tabela).
- **O que entra no lugar (por etapa):**
  - *Overworld (Era I):* materiais de progressão inicial e exploração úteis sem pular era — lingotes/pepitas de ferro, cobre e zinco, `create:andesite_alloy`, `minecraft:redstone`, carvão, `immersiveengineering:treated_wood_horizontal`, cabos/arames simples de cobre, ferramentas de ferro, comida/kits médicos, lanternas, livros e mapas.
  - *Órbita e Lua (Era VII T1):* lingotes/chapas de aço e `ad_astra:desh_ingot` / `desh_plate`, `ad_astra:ice_shard`, combustível/latas de oxigênio, `create:electron_tube` e peças até Era VI (sem Ostrum de Marte, Calorite de Vênus ou metais da Era VIII).
- **Algum baú ficaria sem graça?** Das 117 tabelas afetadas, **0 ficariam com 2 ou menos itens no total**, porém **3 pools secundários ficariam completamente vazios** se apenas removêssemos os itens sem reposição: `chests/p19_helios_control` (pool 1), `chests/p19_nexus_data` (pool 1) e `chests/p19_site_zero_council` (pool 1). Com a reposição temática acima, todos os baús mantêm variedade e utilidade real sem entregar atalhos de Era.
