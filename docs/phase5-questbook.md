# Fase 5 — Livro de Quests PT-BR (`0.5.0`)

Documentação técnica e índice editorial do livro de missões didático em português brasileiro do **Project Ascension** (`1.21.1` / NeoForge `21.1.269`, `FTB Quests 2101.1.42`).

## 1. Princípios de projeto e pipeline determinístico

- **Identidade original em PT-BR:** textos originais redigidos do zero em português brasileiro, mantendo nomes de itens pesquisáveis em inglês entre parênteses (para pesquisa direta no JEI).
- **Foco didático:** cada missão explica **objetivo explícito**, **por quê / como montar**, **dica de JEI / diagnóstico** e **próximo passo**, permitindo aprender `Create`, `Aeronautics`, `Deep Seas`, `AE2/RS`, `Mekanism`, `Ad Astra`, `Draconic`, `ProjectE` e `Jurassic Reborn` sem depender de guias externos.
- **IDs determinísticos compatíveis com `Long.parseLong(..., 16)`:** todos os IDs hexadecimais de 16 dígitos gerados por [tools/questbook_lib.py](../tools/questbook_lib.py) mantêm o primeiro nibble em `1..7` (`0x1000...`–`0x7FFF...`), garantindo conversão sem overflow em inteiros `long` 64-bit com sinal (exigido por `QuestObjectBase.parseCodeString`, `QuestLink.readData` e `RandomReward.readData` no `FTB Quests 2101.1.42`).
- **Segurança de progressão:** nenhuma recompensa ou tabela de recompensa concede itens bloqueados pelo `Chapters` ou excluídos do `ProjectE` (`custom_emc.json`). Capítulos opcionais nunca travam a progressão de eras.
- **Como regenerar e auditar:**
  ```sh
  python3 tools/generate_progression.py   # regenera Chapters, ProjectE, Loot Modifiers e Livro de Quests
  python3 tools/audit_progression.py      # valida IDs, DAG global, QuestLinks, RewardTables e referências
  ```

## 2. Estrutura do livro (6 grupos · 28 capítulos · 181 missões · 14 quest links · 4 tabelas)

### Grupo 1 · Guia & Primeiros Passos (2 capítulos)
1. `01_boas_vindas_ftb` — **Bem-vindo, FTB & Sobrevivência** (`10` quests): proposta das 10 eras, FTB Teams, FTB Chunks (claims/force-load), FTB Ultimine, JEI/Jade/Polymorph, Mochilas (`Sophisticated Backpacks`), armazenamento inicial (`Functional Storage`), `Nature's Compass`, `Waystones`, `Corpse`/`JourneyMap`/`SecurityCraft`.
2. `02_glossario_sistemas` — **Glossário Técnico & Performance** (`8` quests): `FE`, `SU & RPM`, pressão (`bar`), canais `AE2` vs `RS`, unificação (`Almost Unified`), diferença de oxigênio `Deep Seas` vs `Ad Astra`, performance/`Sodium`/`SSRD`/`Distant Horizons` (LOD) e política de Eras/EMC.

### Grupo 2 · Campanha Principal — Dez Eras (6 capítulos + 14 quest links)
3. `era_progression_mvp` — **Mapa Geral das Dez Eras** (`20` quests): linha principal completa com os 10 marcos de era (recompensa dupla `gamestage` + `/chapters add @p ascension:era_X` por equipe) e 10 ramos de rotas alternativas OR.
4. `era_01_02_pedra_metais` — **Eras I–II · Pedra e Metais** (`6` quests + `2` links)
5. `era_03_04_mecanica_eletrica` — **Eras III–IV · Mecânica e Elétrica** (`4` quests + `3` links)
6. `era_05_06_digital_nuclear` — **Eras V–VI · Digital e Nuclear** (`4` quests + `3` links)
7. `era_07_08_espacial_interplanetaria` — **Eras VII–VIII · Espaço e Interplanetária** (`4` quests + `3` links)
8. `era_09_10_cosmica_ascensao` — **Eras IX–X · Cósmica e Ascensão** (`4` quests + `3` links)

### Grupo 3 · Engenharia Create & Veículos (4 capítulos)
9. `create_cinetica_processamento` — **Create · Cinética, Stress & Processamento** (`9` quests)
10. `create_logistica_trens_energia` — **Create · Logística, Trens, Petróleo & FE** (`6` quests)
11. `create_aeronautics_offroad` — **Aeronautics & Offroad · Aviação e Veículos** (`7` quests)
12. `create_deep_seas` — **Deep Seas & High Seas · Navios e Submarinos** (`5` quests)

### Grupo 4 · Tecnologia, Automação & Endgame (7 capítulos)
13. `tech_energia_reatores` — **Energia · IE, Powah & Extreme Reactors** (`6` quests)
14. `tech_mekanism` — **Mekanism · Do Básico à Antimatéria** (`8` quests)
15. `tech_mi_oritech_enderio` — **Indústria · MI, Oritech, Ender IO, PNC & IF** (`8` quests)
16. `tech_redes_ae2_rs` — **Redes Digitais · AE2 & Refined Storage** (`7` quests)
17. `tech_automacao_logistica_cc` — **Logística, Controle & Computadores** (`6` quests)
18. `tech_projecte` — **ProjectE · Alquimia Balanceada** (`5` quests)
19. `tech_endgame_draconic_avaritia` — **Endgame · Draconic Evolution & Re:Avaritia** (`8` quests)

### Grupo 5 · Espaço & Exploração (5 capítulos)
20. `espaco_ad_astra` — **Ad Astra · Primeiro Foguete, Lua e Marte** (`7` quests)
21. `espaco_planets_exterior` — **Ad Astra: Planets · Sistema Solar Exterior** (`5` quests)
22. `exploracao_oceanos` — **Oceanos · Profundezas, Recifes & Ruínas** (`4` quests)
23. `exploracao_mundo_cidades` — **Mundo, Biomas, Lost Cities & Dungeons** (`4` quests)
24. `exploracao_dimensoes_bosses` — **Dimensões & Chefes · Aventura e Combate** (`6` quests)

### Grupo 6 · Magia, Genesis & Projetos (4 capítulos)
25. `magia_arcana` — **Artes Arcanas · Magia em Paralelo** (`6` quests)
26. `projeto_genesis` — **Projeto Genesis · Fósseis, DNA e Parque** (`6` quests)
27. `fazenda_abelhas_cultivos` — **Fazenda, Culinária, Abelhas & Cultivos** (`4` quests)
28. `arquitetura_megaprojetos` — **Arquitetura, Decoração & Megaprojetos** (`4` quests)

## 3. Tabelas de recompensa (suporte sem pular marcos)

- `suprimentos_basicos` — **Suprimentos de Sobrevivência** (tochas, comida, carvão, ferro, cobre, troncos)
- `pecas_engenharia` — **Peças de Engenharia** (Andesite Alloy, Shafts, Cogwheels, Redstone, Quartzo, Universal Pipes, Ósmio)
- `kit_exploracao` — **Kit de Exploração** (Maçãs Douradas, Ender Pearls, tochas, comida, vidro, andaimes)
- `pacote_decoracao` — **Pacote de Arquitetura & Decoração** (Framed Cubes, concreto, pedra lisa, lanternas, vidro, madeira)
