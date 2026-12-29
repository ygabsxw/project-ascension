# Rejeições, substituições e adiamentos — Fase 2 (Tech e mundo básico)

Data: 29/12/2026 · Base preservada: Minecraft `1.21.1`, NeoForge `21.1.269`, Java `21`, lock `0.2.0-core`.

## Rejeições técnicas e de escopo

| Candidato | Origem | Decisão | Motivo técnico / design | Alternativa adotada |
|---|---|---|---|---|
| `GregTech CEu Modern` | Modrinth (`gregtechceu-modern`) | Rejeitado | Exclusão explícita de design (`AGENTS.md` / `MODLIST.md`): complexidade redundante. | Modern Industrialization + Extended Industrialization + Mekanism + Oritech |
| `Thermal Expansion` | CurseForge (`thermal-expansion`) | Rejeitado | Sem release oficial identificada para Minecraft 1.21.1 NeoForge. | Mekanism, Ender IO, Immersive Engineering, Oritech |
| `Botania` / `Botania Revived` | CurseForge (`botania-revived`) | Rejeitado | `Botania` original sem versão 1.21.1; `Botania Revived` não está disponível no Modrinth e é port comunitário fora da fonte automática. | Ars Nouveau, Iron's Spells, Occultism, Forbidden & Arcanus, EvilCraft, Neo Vitae |
| `Lithium` (`gvQqBUqZ`) | Modrinth | Rejeitado | Altera simulação/colisão de entidades e chunks; alto risco de regressão com Sable/Rapier. | FerriteCore + ModernFix + Entity Culling (client) |
| `ImmediatelyFast` (`5ZwdcRci`) | Modrinth | Rejeitado | Histórico de conflito com Flywheel/Distant Horizons e Metal/Apple Silicon; priorizada estabilidade gráfica. | Sodium 0.8.15 + Entity Culling (client) |
| `Biomes O' Plenty` (`HXF82T3G`) | Modrinth | Rejeitado | Evitar sobreposição de 3 geradores de biomas simultâneos no Overworld (`MODLIST.md`). | `Regions Unexplored` (78 biomas validados) |
| `Terralith` (`8oi3bsk5`) | Modrinth | Rejeitado | Evitar conflito de worldgen e sobrecarga de geração com `Regions Unexplored`. | `Regions Unexplored` (Overworld) + `Nullscape` (The End) |
| `Incendium` (`q9hZRo4d`) | Modrinth | Rejeitado | Sem build NeoForge 1.21.1 na API do Modrinth. | Nether vanilla na Fase 2 (reavaliar em Fases futuras) |
| `[Let's Do] BloomingNature` (`4Vno77MY`) | Modrinth | Rejeitado | Duplicação de biomas do Overworld com `Regions Unexplored`. | `Regions Unexplored` + Vinery + Meadow + HerbalBrews |
| `Decorative Blocks` (`t6BIRVZn`) | Modrinth | Rejeitado | Sem build NeoForge 1.21.1 na API do Modrinth. | Handcrafted, Another Furniture, Supplementaries, Macaw's, Chipped, FramedBlocks, Rechiseled |
| `AllTheOres` | — | Rejeitado | Ausente no Modrinth e redundante com estratégia Almost Unified + geração nativa dos mods tech. | Almost Unified (`1.5.1`) + Almost Unified IE (`1.0.1`) |
| `Create: The Factory Must Grow` (original CurseForge) | CurseForge (`693815`) | Substituído | Substituído por **Create: TFMG Community Edition** (`hC1xYvnS`, `1.3.3a`, Modrinth) compatível com Create `6.0.10`. | `tfmg-community-edition` `1.3.3a` |

## Adiados para a Fase 3 (não incluídos na Fase 2)

- Espaço: `Ad Astra`, `Ad Astra: Planets`, `Create Cosmonautics` (sandbox separado).
- Oceanos e estruturas: `Hybrid Aquatic`, `Aquaculture 2`, `Upgrade Aquatic`, `Deeper Oceans`, `Underwater Village`, `When Dungeons Arise` / `Seven Seas`, `YUNG's Better ...`, `The Lost Cities`.
- Genética / Projeto Genesis: `Jurassic Reborn`.
- Dimensões de aventura adicionais: `Twilight Forest`, `Aether`, `L'Ender's Cataclysm`, `Mowzie's Mobs`, `Deeper and Darker`, `Alex's Caves`.

## Avisos benignos observados nos logs do servidor (`batch2.log` / `smoke_test.log`)

Estes avisos **não** impediram boot (`Done (9.410s)`), exportação (`218` mods, `50.369` receitas) nem persistência (`19.99 TPS`), mas ficam registrados para acompanhamento no Codex:

1. **Every Compat (`1.21-2.11.66`):** registrou `19.746` blocos de compatibilidade (`39,26%` do total de `50.294` blocos). Maior contribuinte: `Macaw's Furniture` (`2.440` blocos). Se tempo de boot/RAM no cliente ficar alto, ajustar `pack/config/everycomp-entries.toml` em iteração posterior.
2. **RuntimeDistCleaner (2 linhas):** `relics.mixins.json:ScreenMixin` e `mixins.create_sa.json:AbstractClientPlayerMixin` tentam referenciar classes cliente no servidor dedicado e são ignoradas com segurança pelo Mixin.
3. **Create Jetpack (`5.2.1`):** erro isolado durante `ModConfigEvent$Reloading` no `FileWatcher` (tentativa de envio de payload cliente em boot). Não impediu inicialização; monitorar no teste de cliente.
4. **Loot tables / receitas opcionais sem mod alvo instalado:**
   - `dndecor` (`256` loot tables de variantes desativadas), `create_connected` (`16` dye_depot), `beautify` (`11` hanging_pot), `createdieselgenerators` (`andesite_girder_strut`), `create_sa` (`propeller_render_prop`), `extendedae` (`ex_emc_interface`), `sfm` (`buffer`).
   - Receitas opcionais ignoradas: `advanced_ae` (`4`, exige `ae2wtlib`), `productivebees` (`1`, exige `modularbees`), `factory_blocks` (`1`, exige `chipped:mason_table`), `farmersdelight` (`1`, `silentgear/cutting/netherwood`).
5. **Sable (`2.0.7`):** aviso repetido `Unknown block: copycats:copycat_catwalk` ao aplicar propriedades de física por tag (não afetou montagem nem física de sublevels).
6. **Curios API (`9.6.1`):** `example is not a registered slot type` (definição de slot de exemplo).
