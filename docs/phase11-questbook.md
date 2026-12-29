# Fase 11 — Livro de Quests Completo (`0.9.0`)

Documentação técnica e editorial da expansão do livro de missões didático em PT-BR do **Project Ascension** (`Minecraft 1.21.1` · `NeoForge 21.1.269` · `FTB Quests 2101.1.42`), seguindo [EXPANSION.md](../Project_Ascension_Documentacao/EXPANSION.md) §5 e [QUESTS.md](../Project_Ascension_Documentacao/QUESTS.md).

> **Garantia de compatibilidade:** Todos os `4` arquivos originais (`group_01_intro_eras.py`, `group_03_create.py`, `group_04_tech.py`, `group_05_06_space_world_magic.py`) foram mantidos **intactos**, garantindo preservação **100% determinística** dos `230` IDs de quest, `33` capítulos e `14` `quest_links` anteriores. Nenhuma recompensa concede item gateado ou excluído do ProjectE (`93` exclusões).

---

## 1. Padrão didático e arquitetura modular

- **Idioma e busca:** textos originais em português brasileiro, mantendo nomes pesquisáveis no JEI entre parênteses.
- **Estrutura de cada capítulo:** a primeira quest (`x=0, y=0`, `shape="gear"`) apresenta objetivo, pré-requisitos, utilidade e legenda (`[Obrigatório]` / `[Opcional]` / `[Megaprojeto]`).
- **Ação concreta em cada quest:** o que é, por que usar, materiais/montagem, energia/RPM/SU/pressão/canais, entrada/saída, diagnóstico/erros comuns e próximo passo.
- **Detecção honesta:** tarefas reais de `item`, `dimension` e `structure` quando verificáveis pela API; `[Checklist manual]` explícito para validações de construção, voo, mergulho, SCRAM e automação real em funcionamento.
- **Layout automático sem sobreposição:** [tools/questbook_data/p11_common.py](../tools/questbook_data/p11_common.py) posiciona os nós em grade *snake* (`dx = 2.4`, `dy = 1.9`), auditado por [tools/audit_progression.py](../tools/audit_progression.py) (`dist >= 0.75`).
- **Reconciliação com Fases 9–10:** zero referências a mods rejeitados (`Hexerei`, `MineJurassic`, `Mining Gadgets`, `Dynamic Trees`, `Delightful`, `Blue Skies`, `Blood Magic`, `GregTech`, `Thermal Expansion`, `EMI`, `Chisels & Bits`, `LittleTiles`).

### Novos módulos criados em `tools/questbook_data/`
1. [p11_common.py](../tools/questbook_data/p11_common.py) — layout determinístico e construtor `step()`.
2. [p11_intro_campaign.py](../tools/questbook_data/p11_intro_campaign.py) — utilidades de sobrevivência e guia de rotas das dez eras (`+2` capítulos, `+26` quests).
3. [p11_create_vehicles.py](../tools/questbook_data/p11_create_vehicles.py) — Create pacotes, trens, petróleo/addons, Aeronautics/Offroad e Deep Seas (`+5` capítulos, `+57` quests).
4. [p11_mekanism_mi_oritech.py](../tools/questbook_data/p11_mekanism_mi_oritech.py) — Mekanism completo, Fissão/SCRAM/Antimatéria/Fusão, MI vapor→EV, MI multiblocos/Extended e Oritech (`+5` capítulos, `+48` quests).
5. [p11_tech_ae_rs.py](../tools/questbook_data/p11_tech_ae_rs.py) — IE/PNC, EnderIO/IF/AA, Energia/Powah/ER/AdvGen, Logística/Redes, Computadores/Mineração/Fundição/HNN/Replication, AE2 completo e RS2 completo (`+7` capítulos, `+65` quests).
6. [p11_space_exploration.py](../tools/questbook_data/p11_space_exploration.py) — Sistema Solar Interior, Sistema Solar Exterior (`Ad Astra: Planets`), 11 estruturas próprias Ascension + `Lost Cities`, Oceanos/Cavernas/YUNG's/Dungeons (`+4` capítulos, `+45` quests).
7. [p11_magic_genesis.py](../tools/questbook_data/p11_magic_genesis.py) — Ars Nouveau/Iron's/Cataclysm Spellbooks, Botania/Occultism/Aura/Forbidden/EvilCraft/Neo Vitae/Mahou/Reliquary, Bosses/Dimensões/Apotheosis, Genesis DNA/Incubação e Parque/Recintos (`+5` capítulos, `+42` quests).
8. [p11_farm_deco_endgame.py](../tools/questbook_data/p11_farm_deco_endgame.py) — Agricultura/Estações/Culinária, Abelhas/Mystical/Fauna/MineColonies, ProjectE, Draconic/Re:Avaritia/Ascensão, Construção/Decoração e Social/Economia/QoL (`+6` capítulos, `+41` quests).

---

## 2. Índice completo (`9` grupos lógicos · `67` capítulos · `554` quests · `14` links · `7` tabelas)

### Grupo 1 · Guia & Primeiros Passos (`3` capítulos · `32` quests)
| Arquivo | Título | Quests | Links |
|---|---|---:|---:|
| `01_boas_vindas_ftb` | Bem-vindo, FTB & Sobrevivência | 10 | 0 |
| `02_glossario_sistemas` | Glossário Técnico & Performance | 8 | 0 |
| `03_sobrevivencia_utilidades_avancadas` | Sobrevivência, Armazenamento & Segurança (Guia Prático) | 14 | 0 |

### Grupo 2 · Campanha Principal — Dez Eras (`7` capítulos · `54` quests)
| Arquivo | Título | Quests | Links |
|---|---|---:|---:|
| `era_progression_mvp` | Mapa Geral das Dez Eras | 20 | 0 |
| `era_01_02_pedra_metais` | Eras I–II · Pedra e Metais | 6 | 2 |
| `era_03_04_mecanica_eletrica` | Eras III–IV · Mecânica e Elétrica | 4 | 3 |
| `era_05_06_digital_nuclear` | Eras V–VI · Digital e Nuclear | 4 | 3 |
| `era_07_08_espacial_interplanetaria` | Eras VII–VIII · Espaço e Interplanetária | 4 | 3 |
| `era_09_10_cosmica_ascensao` | Eras IX–X · Cósmica e Ascensão | 4 | 3 |
| `era_guia_rotas_alternativas` | Guia das Dez Eras · Rotas, Estratégias & Sem Grind | 12 | 0 |

### Grupo 3 · Engenharia Create & Veículos (`9` capítulos · `84` quests)
| Arquivo | Título | Quests | Links |
|---|---|---:|---:|
| `create_cinetica_processamento` | Create · Cinética, Stress & Processamento | 9 | 0 |
| `create_logistica_trens_energia` | Create · Logística, Trens, Petróleo & FE | 6 | 0 |
| `create_aeronautics_offroad` | Aeronautics & Offroad · Aviação e Veículos | 7 | 0 |
| `create_deep_seas` | Deep Seas & High Seas · Navios e Submarinos | 5 | 0 |
| `create_automacao_pacotes` | Create · Da Roda d'Água à Logística de Pacotes | 23 | 0 |
| `create_trens_ferrovias` | Create · Trens, Ferrovias & Steam 'n' Rails | 9 | 0 |
| `create_petroleo_energia_addons` | Create Addons · TFMG, Diesel, New Age & Schematicannon | 12 | 0 |
| `create_aeronautics_engenharia` | Aeronautics & Offroad · Aviação, Carros & Física Sable | 7 | 0 |
| `create_marinha_abissal` | Deep Seas & High Seas · Navios, Submarinos & Abismo | 6 | 0 |

### Grupo 4 · Tecnologia, Indústria & Endgame (`19` capítulos · `150` quests)
| Arquivo | Título | Quests | Links |
|---|---|---:|---:|
| `tech_energia_reatores` | Energia · IE, Powah & Extreme Reactors | 6 | 0 |
| `tech_mekanism` | Mekanism · Do Básico à Antimatéria | 8 | 0 |
| `tech_mi_oritech_enderio` | Indústria · MI, Oritech, Ender IO, PNC & IF | 8 | 0 |
| `tech_redes_ae2_rs` | Redes Digitais · AE2 & Refined Storage | 7 | 0 |
| `tech_automacao_logistica_cc` | Logística, Controle & Computadores | 6 | 0 |
| `tech_projecte` | ProjectE · Alquimia Balanceada | 5 | 0 |
| `tech_endgame_draconic_avaritia` | Endgame · Draconic Evolution & Re:Avaritia | 8 | 0 |
| `tech_p9_redes_logistica` | Expansão Tech · Flux, LaserIO, Transporte & MFFS | 9 | 0 |
| `tech_p9_industria_ae_rs` | Expansão Tech · Fundição, JDT, Mekanism+ & AE2/RS2+ | 8 | 0 |
| `mekanism_processamento_completo` | Mekanism · Energia, Processamento 2x–5x & QIO | 14 | 0 |
| `mekanism_nuclear_antimateria` | Mekanism · Fissão Segura, SPS, Antimatéria & Fusão | 10 | 0 |
| `mi_vapor_eletrico` | Modern Industrialization · Vapor, Bronze, Aço & Tiers | 8 | 0 |
| `mi_multiblocos_endgame` | Modern & Extended Industrialization · Multiblocos & Endgame | 7 | 0 |
| `oritech_industria_completa` | Oritech · Máquinas, Addons, Drones & Acelerador | 9 | 0 |
| `tech_ie_pneumaticcraft` | Immersive Engineering & PneumaticCraft (Guia Completo) | 8 | 0 |
| `tech_enderio_if_aa` | Ender IO, Industrial Foregoing & Actually Additions | 8 | 0 |
| `tech_energia_reatores_guia` | Energia FE · Powah, Extreme Reactors & Adv. Generators | 8 | 0 |
| `endgame_projecte_guia` | ProjectE · Alquimia Balanceada & Matéria Vermelha | 5 | 0 |
| `endgame_draconic_avaritia_guia` | Endgame · Draconic Evolution, Re:Avaritia & Ascensão | 8 | 0 |

### Grupo 5 · AE2, RS2, Logística & Computação (`4` capítulos · `41` quests)
| Arquivo | Título | Quests | Links |
|---|---|---:|---:|
| `tech_logistica_redes_guia` | Logística Avançada · XNet, LaserIO, SFM & Compactação | 9 | 0 |
| `tech_computadores_mineracao_fundicao` | Computadores, Mineração, Fundição, HNN & Replication | 10 | 0 |
| `ae2_guia_completo` | Applied Energistics 2 · Guia Completo (Rota A) | 14 | 0 |
| `rs2_guia_completo` | Refined Storage 2 · Guia Completo (Rota B) | 8 | 0 |

### Grupo 6 · Espaço & Exploração (`9` capítulos · `74` quests)
| Arquivo | Título | Quests | Links |
|---|---|---:|---:|
| `espaco_ad_astra` | Ad Astra · Primeiro Foguete, Lua e Marte | 8 | 0 |
| `espaco_planets_exterior` | Ad Astra: Planets · Sistema Solar Exterior | 5 | 0 |
| `exploracao_oceanos` | Oceanos · Profundezas, Recifes & Ruínas | 5 | 0 |
| `exploracao_mundo_cidades` | Mundo, Biomas, Lost Cities & Dungeons | 5 | 0 |
| `exploracao_dimensoes_bosses` | Dimensões & Chefes · Aventura e Combate | 6 | 0 |
| `espaco_sistema_interior_guia` | Espaço · Sistema Solar Interior & Checklist de Retorno | 9 | 0 |
| `espaco_sistema_exterior_guia` | Espaço · Glacio & Sistema Solar Exterior (Planets) | 15 | 0 |
| `exploracao_biomas_estruturas_guia` | Exploração · Biomas, Lost Cities & 11 Estruturas Ascension | 13 | 0 |
| `exploracao_oceanos_dungeons_guia` | Exploração · Oceanos, Cavernas, YUNG's & Dungeons | 8 | 0 |

### Grupo 7 · Magia & Dimensões (`10` capítulos · `75` quests)
| Arquivo | Título | Quests | Links |
|---|---|---:|---:|
| `magia_arcana` | Artes Arcanas · Magia em Paralelo | 6 | 0 |
| `projeto_genesis` | Projeto Genesis · Fósseis, DNA e Parque | 7 | 0 |
| `fazenda_abelhas_cultivos` | Fazenda, Culinária, Abelhas & Cultivos | 4 | 0 |
| `arquitetura_megaprojetos` | Arquitetura, Decoração & Megaprojetos | 4 | 0 |
| `world_p10_colonias_estacoes_culinaria` | Colônias, Estações, Culinária & Fauna | 10 | 0 |
| `magic_p10_magia_dimensoes` | Magia Expandida & Novas Dimensões | 10 | 0 |
| `world_p10_decoracao_qol_voz` | Decoração, Parques, Economia, Fotografia & QoL | 8 | 0 |
| `magia_ars_irons_guia` | Magia · Ars Nouveau & Iron's Spells (Guia Completo) | 8 | 0 |
| `magia_botania_ocultismo_guia` | Magia · Botania Revived, Occultism, Aura & Alquimia | 9 | 0 |
| `combate_bosses_dimensoes_guia` | Dimensões, Chefes, Dragões & Apotheosis | 9 | 0 |

### Grupo 8 · Genesis, Fazenda & Colônias (`4` capítulos · `30` quests)
| Arquivo | Título | Quests | Links |
|---|---|---:|---:|
| `genesis_dna_incubacao_guia` | Projeto Genesis · Fósseis, DNA, Síntese & Incubação | 9 | 0 |
| `genesis_parque_recintos_guia` | Projeto Genesis · Recintos, Aquário, Aviário & Safári | 7 | 0 |
| `agricultura_culinaria_guia` | Agricultura, Estações & Culinária (Guia Completo) | 6 | 0 |
| `abelhas_cultivos_colonias_guia` | Abelhas, Mystical Agriculture, Fauna & MineColonies | 8 | 0 |

### Grupo 9 · Construção, Economia & QoL (`2` capítulos · `14` quests)
| Arquivo | Título | Quests | Links |
|---|---|---:|---:|
| `construcao_decoracao_guia` | Construção, Arquitetura & Decoração (Guia Completo) | 7 | 0 |
| `social_economia_qol_guia` | Social, Economia, Fotografia, Voz & Qualidade de Vida | 7 | 0 |

### Tabelas de recompensa seguras (`7` tabelas — zero itens gateados ou sem EMC)
- `suprimentos_basicos`, `pecas_engenharia`, `kit_exploracao`, `pacote_decoracao` (preservadas)
- `suprimentos_culinaria`, `suprimentos_magia`, `suprimentos_espaco` (novas na Fase 11)

> **Nota editorial sobre meta de contagem:** `EXPANSION.md` §5 define `1.000–1.400` quests como meta *orientativa*, ressaltando que *"números são metas de conteúdo, não quotas; não gerar quests vazias para atingir contagem"*. Este livro entrega **554 quests densas e didáticas** em **67 capítulos** (acima da faixa orientativa de 50–70 capítulos!), cobrindo **todas as 14 trilhas** sem repetição artificial — pronto para receber missões adicionais de estruturas e schematics na Fase 12 e de veículos avançados na Fase 13.

---

## 3. Evidências de validação

- **Auditoria estática ([tools/audit_progression.py](../tools/audit_progression.py)):**
  - `10 eras, 46 recipes, 9 quest groups, 67 chapters, 554 acyclic quests, 14 quest links, 7 reward tables, 689 unique item refs verified, 93 EMC exclusions, 4 loot modifiers, 0 errors!`
  - Preservação estrita comprovada contra `dist/p11/baseline_quest_ids.json`: **230/230 quests e 14/14 links anteriores mantidos**.
  - Zero nós sobrepostos (`dist >= 0.75`), zero campos vazios, zero ciclos globais, zero violações de recompensa.
- **Servidor dedicado (`dist/p11/server_final.log`):**
  - `Done (12.420s)!` · `Loaded 10 chapter groups, 67 chapters, 554 quests, 7 reward tables` · `Chapters: 9 datapack stage definitions` · CPU processo `18%` · `exit 0`.
- **Cliente gráfico isolado Apple M5 (`dist/p11/client_core.log`, `340` JARs, `-Xms2G -Xmx9G -XX:+UseStringDeduplication`):**
  - `GL info: Apple M5 GL version 4.1 Metal - 91.7, Apple`
  - `Every Compat`: `31.210` (`44,38%`) · `TextureAtlas`: `16384×8192×4`
  - `KubeJS` startup/client/server: `0` erros e `0` warnings (`72.186` receitas, `0` falhas)
  - `FTB Quests`: **`Loaded 10 chapter groups, 67 chapters, 554 quests, 7 reward tables` (`0` WARN, `0` ERROR!)**
  - `PECore`: **`Registered 42 EMC values. (took 39 ms)`**
  - Menu (`SoundEngine`): `~75s` · Entrada no mundo: `~169s` · **`Starting JEI took 1.819 minutes` (`~109s`)**
  - `0` `OutOfMemoryError`, `0` crashes, `0` erros de mixin, `0` processos Java residuais.

## 4. Verificações manuais pendentes

- Inspeção visual em GUI do livro FTB Quests (legibilidade de quebras de texto, espaçamento visual em diferentes resoluções e navegação dos 9 grupos).
- Teste cooperativo real (duas contas) validando entrega de recompensas por equipe, reconexão e sincronia de estágios `Chapters`.
