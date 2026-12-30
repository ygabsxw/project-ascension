# Histórico do Project Ascension

## 0.9.0 · 29/12/2026 · Candidata local (Fases 9–16)

- **Expansão de mods (`226 → 361` no lock):** `core` `359/328`, `visual` `360/328`, `fallback` `358/327`, mais laboratório espacial `cosmonautics` (`21/19`).
- **Fase 9 (Tecnologia):** `+37` mods (Flux Networks, LaserIO, Just Dire Things, Advanced Generators Reforged, Productive Metalworks, Mekanism: More Machine, Applied Mekanistics, Building Gadgets 2, QuarryPlus, Entangled, Tesseract, IF Souls, MFFS, Compact Machines, Modular Machinery Reborn e addons AE2/RS2).
- **Fase 10 (Natureza, magia, decoração e QoL):** `+78` mods (MineColonies, Serene Seasons, Let's Do, FD Addons, Ars addons, Botania Revived, Ice and Fire CE, The Bumblezone, The Undergarden, Deep Aether, MrCrayfish Furniture Refurbished, Simple Voice Chat, Exposure, Lightman's Currency, JER/JEP/JEBr, FancyMenu, FTB Backups 2/Filter System/Ranks), poda cirúrgica do Every Compat (`31.210` blocos) e configs de segurança.
- **Fase 11 (Livro de quests):** expandido para `67` capítulos e `554` quests didáticas PT-BR (`7` tabelas de recompensa).
- **Fase 12 (Cidades, estruturas e schematics):** `43` tipos naturais (`168` templates / `164` NBTs distintos) nas famílias Urbano, Industrial, Mar, Genesis e Espaço, correção dos `6` IDs `jurassicreborn:bones/*`, `33` schematics Create e capítulo Atlas de expedições.
- **Fase 13 (Veículos e espaço):** `+12` mods (Big Cannons, Ultimate Factory, Mechanical Extruder, Central Kitchen, Bitterballen, Bells & Whistles, Interiors, Propulsion: Simulated, Flight Control, Ad Astra Giselle), correções Garnished e Sable/Copycats, `+3` plantas de veículos (`36` schematics), `6` quests na Oficina de veículos e perfil experimental `cosmonautics`.
- **Fase 14 (Integração, eras e balanceamento):** unificação de combustíveis `ad_astra:oil`/`ad_astra:fuel` (`2` receitas `ad_astra:refining` 1:1), `8` receitas `ascension:p14_*`, remoção de `3` loops do `reliquary:alkahestry_tome`, trava dupla em `projecte:tome`, `+4` exclusões EMC (`42` positivas / `97` exclusões), gate de `gravity_normalizer` (Era VIII) e capítulo de `8` megaprojetos opcionais (`70` capítulos / `601` quests).
- **Fase 15 (Otimização, QA e release):** `+8` mods verificados (`Clumps`, `Chunky`, `AI Improvements` server-only, `Dynamic FPS`, `BadOptimizations`, `Fast IP Ping`, `Sodium Extra` e `Reese's Sodium Options` exatos para Sodium `0.8.15`), silenciamento do aviso `ProjectE/mapping.toml` (`IceAndFireDragonForgeMapper = false`), validação real de `backup.py save`/`restore` + boot restaurado (`20.0 TPS`) e boot gráfico no Apple M5 (`359` JARs, `9 GiB`, `0` OOM/crash).
- **Fase 16 (Estruturas, loot temático e recuperação tecnológica):** política seletiva de recuperação em `tools/audit_structures.py` (permitindo equipamentos 1×1 desenergizados seguros e cascas incompletas de reator/turbina, barrando criativos, namespaces exploit, controladores/portas ativos, itens de Era VI+, NBT pré-carregado e equipamentos com EMC positivo), integração real em **43/43 estruturas** (`312` blocos recuperáveis únicos em `37` namespaces, incluindo `aeronautics`/`offroad`/`simulated` via Jar-in-Jar), enriquecimento estratificado (`common`/`tech`/`vault`, compatível com Lootr) em **188 tabelas de loot** (das `192` em disco), atualização de pistas em `Atlas de expedições` e novo capítulo opcional `recuperacao_tecnologica` (`+9` quests → `71` capítulos / `610` quests).
- **Hotfix pós-Fase 16 (Botania Revived × Productive Bees):** `Productive Bees` atualizado de `1.21.1-13.13.0` (Modrinth) para `1.21.1-13.14.0` (CurseForge `377897`/`8987967`), resolvendo o `ClassCastException: MutableBlockPos cannot be cast to BlockState` em `Bee$BeePollinateGoal.findNearestBlock` (a `13.14.0` isola `PB_VALID_POLLINATION_BLOCKS` com `@Unique`, preservando ambos os mods e os `361` mods do pack). Validado em Overworld normal com polinização ativa em flores Botania (`white_mystical_flower`, `cyan_mystical_flower`, `endoflame`), Chunky `961` chunks reais, `8/8 /loot spawn` e `8/8 /place structure`. Ver [docs/phase16-structure-recovery.md](docs/phase16-structure-recovery.md).
- **Guia de migração e pendências:** ver [docs/phase15-qa-release.md](docs/phase15-qa-release.md) e [docs/phase16-structure-recovery.md](docs/phase16-structure-recovery.md).

## 0.8.0 · 29/12/2026 · Candidata local

- Pacotes importáveis de cliente e instaláveis de servidor para core, visual e fallback. Lista de versões por perfil, hashes SHA-256, conferência offline e backup com restauração em diretório novo.
- Servidor local para até quatro jogadores com whitelist obrigatória e PvP desligado. Perfil visual inicia com 64 chunks de LOD e geração distante desativada.
- Modelos sob demanda pelo ModernFix e cache do Every Compat no cliente. Consulte o README para os parâmetros de memória do teste solo.
- Mesmos mods, receitas, missões e geração de mundo da 0.7.0. Faça backup antes de migrar. As limitações de teste estão na matriz de QA do projeto.

## 0.7.0 · Balanceamento

EMC explícito, fusão orbital, equipamentos por era, duas rotas para a Ascensão e núcleo reutilizável.

## 0.4.0 a 0.6.0 · Progressão e exploração

Dez eras, 185 missões em português, dez estruturas originais e cinco schematics do Create.

## 0.1.0 a 0.3.0 · Base

Perfis de física e renderização, tecnologia, oceanos, espaço e Projeto Genesis.
