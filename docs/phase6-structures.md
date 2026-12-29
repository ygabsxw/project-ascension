# Fase 6 — Estruturas Próprias & Schematics (`0.6.0`)

Documentação técnica, catálogo de licenças/autoria e guia de schematics da fase 6 do **Project Ascension** (`1.21.1` / NeoForge `21.1.269`, `DataVersion 3955`).

## 1. Autoria, licenças e reprodutibilidade

- **Autoria e licença:** todos os `15` arquivos `.nbt` (`10` estruturas de worldgen + `5` blueprints de jogador) são **100% originais**, gerados programaticamente em Python puro por [tools/nbt_lib.py](../tools/nbt_lib.py) e [tools/generate_structures.py](../tools/generate_structures.py), sob licença **`CC0-1.0`** (sem importação ou cópia de mapas/franquias de terceiros).
- **Manifesto legível por máquina:** [pack/structures/manifest.json](../pack/structures/manifest.json) registra IDs, categorias, dimensões (`X×Y×Z`), contagem de blocos, lista de materiais dos schematics, biomas, loot tables e licença.
- **Regras de segurança e estabilidade:** zero spawners sem limite, zero TNT, zero command blocks, zero chunk loaders ativos, zero energia ou EMC grátis em estruturas. Todos os baús usam `minecraft:chest` com tag `LootTable` (`ascension:chests/structure_*`), compatíveis tanto com singleplayer vanilla quanto com `Lootr` em co-op.
- **Comandos de regeneração e auditoria:**
  ```sh
  python3 tools/generate_structures.py   # regenera 10 estruturas worldgen, 10 loot tables, 5 schematics e manifest.json
  python3 tools/audit_structures.py      # parseia round-trip todos os 15 NBTs, valida bounds, blocos, biomas e loot
  ```

## 2. Catálogo MVP de estruturas de worldgen (`10` estruturas)

Todas registradas via datapack global em `pack/kubejs/data/ascension/` (`structure/*.nbt`, `worldgen/structure/*.json`, `worldgen/structure_set/*.json`, `worldgen/template_pool/*.json`, `tags/worldgen/biome/has_structure/*.json` e `loot_table/chests/structure_*.json`):

| Categoria | ID | Nome PT-BR | Tamanho | Altura / Biomas | Loot & Destaque |
|---|---|---|---|---|---|
| **Terra** | `ascension:field_lab` | Laboratório de Campo | 11×7×9 | `WORLD_SURFACE_WG` · Overworld (planícies/florestas/Regions Unexplored) | Suprimentos básicos + 25% `ancient_telemetry_chip` |
| **Terra** | `ascension:industrial_bunker` | Bunker Industrial | 13×8×13 | `WORLD_SURFACE_WG` (`-3`, semi-enterrado) · Overworld | Aço, ósmio, peças Create/Pipez + 30% `ancient_telemetry_chip` |
| **Terra** | `ascension:aeronautics_hangar` | Hangar de Aeronaves | 15×9×15 | `WORLD_SURFACE_WG` · Overworld | Pista frontal aberta, Andesite/Brass, envelopes Aeronautics |
| **Terra** | `ascension:rail_depot` | Estação Ferroviária Antiga | 15×8×11 | `WORLD_SURFACE_WG` · Overworld | Plataforma elevada com trilhos, Create Tracks e provisões |
| **Mar** | `ascension:abyssal_research_station` | Estação de Pesquisa Abissal | 13×8×13 | `OCEAN_FLOOR_WG` · Oceanos/Oceanos Profundos | Interior **seco** com prismarinho/vidro ciano + 45% `abyssal_catalyst` |
| **Mar** | `ascension:ocean_platform` | Plataforma Oceânica de Sondagem | 13×11×13 | `WORLD_SURFACE_WG` (`-4`) · Oceanos | Pilares sobre a água, abrigo com cama, velas High Seas |
| **Genesis** | `ascension:genesis_digsite_lab` | Sítio de Escavação & Laboratório Genesis | 15×7×13 | `WORLD_SURFACE_WG` (`-1`) · Selvas/Desertos/Savanas/Planícies | Trincheira com `bone_block` + `jurassicreborn:amber_ore` + tenda |
| **Genesis** | `ascension:genesis_research_paddock` | Recinto de Pesquisa Genesis | 15×8×15 | `WORLD_SURFACE_WG` · Selvas/Desertos/Savanas/Planícies | Cercado perimetral reforçado + torre de observação com escada |
| **Espaço** | `ascension:lunar_crashed_probe` | Sonda Lunar Caída | 11×6×11 | `WORLD_SURFACE_WG` (`-1`) · `ad_astra:lunar_wastelands` | Cratera lunar, painéis solares + 55% `lunar_sample` / Desh |
| **Espaço** | `ascension:mars_colony_outpost` | Posto Colonial Marciano | 13×8×13 | `WORLD_SURFACE_WG` · Biomas `ad_astra:martian_*` | Câmara de ar dupla, estufa interna + 60% `martian_sample` / Ostrum |

## 3. Schematics originais para Create Schematicannon (`5` blueprints)

Instalados automaticamente em `schematics/` no perfil do cliente (`overrides/schematics/` no `.mrpack` e `dist/{core,visual,fallback}/client/schematics/`). Contêm **apenas blocos estáticos seguros** (sem máquinas com NBT complexo ou contraptions):

| Arquivo (`pack/schematics/`) | Título | Dimensões | Blocos | Uso recomendado |
|---|---|---|---:|---|
| `ascension_starter_house.nbt` | Casa Starter (Era I) | 9×7×9 | 272 | Abrigo inicial 100% vanilla com cama, bancada, fornalha e baú |
| `ascension_workshop_hall.nbt` | Galpão Industrial | 15×8×13 | 557 | Vão livre com claraboia e portão largo para linhas Create/Mekanism/AE2 |
| `ascension_airship_hangar.nbt` | Hangar de Aeronaves | 17×10×15 | 879 | Hangar com piso de pista e teto em arco para Aeronautics/Offroad |
| `ascension_coastal_dock.nbt` | Doca Costeira | 15×6×11 | 334 | Píer com armazém e amarração para High Seas / Deep Seas |
| `ascension_research_lab.nbt` | Laboratório Científico | 13×7×11 | 440 | Laboratório limpo e iluminado para Projeto Genesis ou química |

> Nota: a lista exata de materiais bloco a bloco de cada schematic fica registrada em [pack/structures/manifest.json](../pack/structures/manifest.json) e também é exibida diretamente pela **Schematic Table / Schematicannon** do Create dentro do jogo.
