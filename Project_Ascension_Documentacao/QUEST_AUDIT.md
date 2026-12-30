# Auditoria das quests — Fase 18

Base: commit `0b51650` (fim da Fase 17). Todas as 702 quests foram lidas nos geradores e conferidas com os 374 JARs do lock. Cobertura atual por mod, capítulo e era: [docs/phase18-quest-coverage.md](../docs/phase18-quest-coverage.md).

## Estado encontrado

- 78 capítulos, 702 quests, 1.101 tarefas, 558 opcionais, 152 só com confirmação manual, 14 links, 870 recompensas, 7 tabelas, 9 grupos.
- IDs únicos, referências válidas, nenhum ciclo, nenhum item inexistente (737 referências).
- Os problemas são de conteúdo: repetição, filas sem motivo técnico, textos genéricos e tarefas que não provam o que o título diz.

## Problemas e correções

Prioridade: A alta, M média, B baixa.

| Nº | Prior. | Arquivo | ID | Quest | Evidência | Correção | Estado |
|---|---|---|---|---|---|---|---|
| M1 | A | `espaco_fundamentos` | `2BF36CBF4B3016E5` | Guia: Dois Caminhos para o Espaço | Primeira quest do capítulo exige um item avançado (hologram_block, ostrum_plate): o guia não abre para quem está começando. | Raiz vira leitura; o item vai para a quest certa. | corrigido |
| M1 | A | `espaco_exploracao_interplanetaria` | `6441E491E8C04272` | Além do Sistema Terra-Lua | idem | idem | corrigido |
| M2 | A | `espaco_primeiro_lancamento` | `4E76D2D4CB007763` | Primeira Alunissagem (Lua) | A alunissagem exige o caminho da nave física, embora o foguete Ad Astra baste. | Passa a depender do checklist; a nave física é ramo opcional. | corrigido |
| M3 | M | `espaco_fundamentos` | `17580A98C8EDC4FF` | Combustíveis Unificados | 91 parágrafos "Dica: opcional para a campanha..." e 81 "Consulte o JEI e o Ponder..." repetidos nos capítulos espaciais, sem informação da quest. | Texto próprio por quest, com função, uso, problema comum e próximo passo. | corrigido |
| M3 | M | `espaco_infraestrutura_orbital` | `4609B4E32709F68C` | Vidro de Quartzo Blindado | idem | idem | corrigido |
| M3 | M | `espaco_industria_espacial` | `5F8FAF040DE74C4C` | Processamento Industrial em Órbita | idem | idem | corrigido |
| M4 | A | `tech_mi_oritech_enderio` | `5F6CFAE508670589` | Modern Industrialization · Era do Vapor | A descrição cita máquinas que a tarefa não pede; a rota "Oritech / Ender IO / MI" só aceita o item do Oritech. | Tarefas alinhadas e tiers separados; rotas alternativas ligadas por "basta uma". | corrigido |
| M4 | A | `tech_mi_oritech_enderio` | `1522413D19C1EF25` | Modern Industrialization · Circuitos Eletrônicos e Digitais | idem | idem | corrigido |
| M4 | A | `tech_mi_oritech_enderio` | `14459E3C3D0B7B06` | Oritech · Máquinas Modulares e Addons | idem | idem | corrigido |
| M4 | A | `era_progression_mvp` | `608D4C8E39E1EECC` | Rota B/C (Era IV): Oritech / Ender IO / MI | idem | idem | corrigido |
| M5 | M | `espaco_fundamentos` | `3A0D474D2B034473` | Estabilizador Magnético | O mesmo item é pedido em duas quests espaciais. | Uma ensina o item; a outra passa a pedir a aplicação. | corrigido |
| M5 | M | `espaco_infraestrutura_orbital` | `6A80AF36FE9472FC` | Estabilidade da Estação | idem | idem | corrigido |
| M5 | M | `espaco_primeiro_lancamento` | `6289618108C96432` | Conexões de Fluidos e Âncoras | idem | idem | corrigido |
| M5 | M | `espaco_infraestrutura_orbital` | `4B19802863C633F7` | Âncoras de Acoplamento | idem | idem | corrigido |
| B1 | M | `era_progression_mvp` | `4227D9E3711D1A0B` | Era I — Pedra: Primeiras Ferramentas | A recompensa de era usa `/chapters add @p`. O comando roda como o jogador que resgata; a etapa do FTB Teams é por equipe. | Seletor passa a `@s`; reconexão e entrada tardia ficam com o `02_ascension_stage_sync.js`. | corrigido |
| B2 | B | `01_boas_vindas_ftb` | `19249034FC7A9E6B` | Bem-vindo ao Project Ascension | Contagens e versões antigas em textos. | Números retirados do texto do jogador. | corrigido |
| B3 | M | `recuperacao_tecnologica` | `2ADD84D511DF6802` | Recuperação de Máquinas Abandonadas | Quase tudo é confirmação manual, embora visita e item sejam detectáveis. | Visita à estrutura e item recuperado; manual só para construção. | corrigido |
| B3 | M | `recuperacao_tecnologica` | `1C424548680C0783` | Reaproveitamento Nuclear & Usinas | idem | idem | corrigido |
| B3 | M | `recuperacao_tecnologica` | `7998F7AEADD58D7D` | Recuperação de Equipamentos Genéticos | idem | idem | corrigido |
| B3 | M | `recuperacao_tecnologica` | `698483D856C3EBA4` | Restauração de Data Centers & Redes | idem | idem | corrigido |
| B3 | M | `recuperacao_tecnologica` | `3293B8E6AC480C25` | Tecnologia Ferroviária, Aérea & Espacial | idem | idem | corrigido |
| B3 | M | `recuperacao_tecnologica` | `1F508A2B61824C48` | Exploração & Salvamento Subaquático | idem | idem | corrigido |
| B4 | B | `era_progression_mvp` | `3C17F1CF0189ACE9` | Rota A (Era VI): Reator de Fissão Mekanism | A carcaça do reator é apresentada como prova de reator. | Título e texto falam em fabricação; operação e SCRAM são quests separadas. | corrigido |
| B4 | B | `tech_mekanism` | `1EA207873F347B01` | Reator de Fissão & Segurança Nuclear | idem | idem | corrigido |
| B5 | B | `exploracao_biomas_estruturas_guia` | `4B75C5048B644CC2` | Guia: As 11 Estruturas do Project Ascension | "11 estruturas", "43 estruturas" e "5 schematics" não batem com 49 e 48. | Texto sem contagem fixa. | corrigido |
| B5 | B | `create_cinetica_processamento` | `7E3F8AA7D16E9D77` | Schematicannon · Construção Automatizada & Blueprints | idem | idem | corrigido |
| B5 | B | `create_petroleo_energia_addons` | `57F31ED5D4995CFD` | Schematicannon & Schematic Table | idem | idem | corrigido |
| B7 | M | `espaco_industria_espacial` | `65F62A830751A25B` | Tanques & Tubulações Espaciais | Título promete mais do que a tarefa confere. | Tarefa ou título ajustados. | corrigido |
| B7 | M | `espaco_infraestrutura_orbital` | `75D510913C50625A` | Placas de Ferro & Aço | idem | idem | corrigido |
| B7 | M | `espaco_infraestrutura_orbital` | `18A8976F0DEB44F6` | Rede Digital Orbital (AE2) | idem | idem | corrigido |
| B7 | M | `espaco_primeiro_lancamento` | `5882CBAEEAA774D4` | Checklist Pré-Voo | idem | idem | corrigido |
| B8 | - | `espaco_fundamentos` | `17580A98C8EDC4FF` | Combustíveis Unificados | Suspeita de ID de combustível inexistente. | Não é erro: os fluidos do Diesel Generators estão em `c:diesel` e `c:gasoline`, aceitos por `rocketnautics:rocket_fuel` e `ad_astra:fuel`. | não é erro |
| C1 | A | `create_petroleo_energia_addons` | `5F20027588CDAA69` | TFMG · Coke Oven & Coal Coke | Petróleo, metalurgia, eletricidade e Schematicannon numa só fila: sem petróleo, o jogador não abre o Schematicannon. | Ramos independentes. | corrigido |
| C1 | A | `create_petroleo_energia_addons` | `1F953A5D6EE1FA6B` | Crafts & Additions · Alternator & Motor | idem | idem | corrigido |
| C1 | A | `create_petroleo_energia_addons` | `30E52724C1BF98F7` | Create: New Age · Bobinas & Ímãs | idem | idem | corrigido |
| C1 | A | `create_petroleo_energia_addons` | `57F31ED5D4995CFD` | Schematicannon & Schematic Table | idem | idem | corrigido |
| C2 | A | `magia_botania_ocultismo_guia` | `6814A45929C2BA30` | Occultism · Rituais, Espíritos & Iesnium | Capítulos de guia em fila única ligam mods sem relação. Com `progression_mode: linear`, a fila bloqueia de verdade. | Cada mod abre a partir do guia; só fica a dependência técnica real. | corrigido |
| C2 | A | `combate_bosses_dimensoes_guia` | `18113E2A4F64B0A3` | The Aether & Deep Aether | idem | idem | corrigido |
| C2 | A | `social_economia_qol_guia` | `37831C2336E83282` | Lightman's Currency · Economia & Lojas | idem | idem | corrigido |
| C2 | A | `tech_logistica_redes_guia` | `23AF1C2BA8D98ACA` | XNet · 8 Canais num Único Cabo | idem | idem | corrigido |
| C2 | A | `tech_computadores_mineracao_fundicao` | `1DAF60156380793C` | RFTools Builder & Utility | idem | idem | corrigido |
| C2 | A | `exploracao_biomas_estruturas_guia` | `2216E9492026BEB6` | Bunker Industrial Subterrâneo | idem | idem | corrigido |
| C3 | A | `espaco_exploracao_interplanetaria` | `2B25DECD81E2A28C` | Motor de Dobra (Warp Drive) | Motores e dobra sem era definida: dava para voar antes da Era VI. | Eras VI a IX definidas em `eras.json` (aprovado pelo Cauê) e citadas nas quests. | corrigido |
| C3 | A | `espaco_exploracao_interplanetaria` | `409432CC8AE9B463` | Motor Hiperespacial (Hyper Drive) | idem | idem | corrigido |
| C3 | A | `espaco_fundamentos` | `387F7B8ECF0D1440` | Propulsor de Foguete (Cosmonautics) | idem | idem | corrigido |
| C3 | A | `espaco_sistema_interior_guia` | `5757C6D7103FCF35` | Órbita Terrestre & Estação Espacial | idem | idem | corrigido |
| C4 | M | `mekanism_nuclear_antimateria` | `66DAB08C4F71F32B` | Fusão D-T · Reator Supremo | Dependência sem base técnica: fusão depois do SPS, autocrafting depois do P2P, wireless depois de tudo. | Dependências pela necessidade real. | corrigido |
| C4 | M | `ae2_guia_completo` | `7C04CE2BBEBCEBD8` | Crafting CPU & Pattern Providers | idem | idem | corrigido |
| C4 | M | `rs2_guia_completo` | `791EA03FF0F9D52C` | Autocrafting RS2 & Upgrades | idem | idem | corrigido |
| C5 | B | `endgame_megaprojetos_integracao` | `74D7D09979C97DBB` | Megaprojeto 1 · Megafábrica Automática | 68 linhas de dependência passam por cima de outras quests. | Posições recalculadas por ramo. | corrigido |
| C5 | B | `espaco_civilizacao_megaprojetos` | `1D9AF6B913CB051B` | Megaprojeto 1 · Estação Inicial | idem | idem | corrigido |
| A1 | M | `espaco_primeiro_lancamento` | `596F7FA999E6C639` | Schematic: Foguete Inicial | Schematics de foguete com boosters e pernas soltos do casco. | Peças ligadas no gerador; voo só no jogo. | corrigido |
| A3 | M | `espaco_satelites_automacao` | `75E4FBFAC41121EE` | Satélite de Relé Abandonado | Estruturas orbitais podem ser difíceis de alcançar (não comprovado sem o jogo). | Nenhuma história ou quest obrigatória depende só delas; teste prioritário no jogo. | corrigido |
| A3 | M | `espaco_industria_espacial` | `57CE5F5D5A10D771` | Refinaria Orbital de Propelente | idem | idem | corrigido |
| A3 | M | `espaco_industria_espacial` | `439AF5A022215477` | Complexo de Mineração de Asteroide | idem | idem | corrigido |
| A3 | M | `espaco_industria_espacial` | `7B99B264208EB5F0` | Estaleiro Orbital Abandonado | idem | idem | corrigido |

## D · Quests com a mesma tarefa (168 pares no início da fase)

Critério medido: todos os itens de uma das quests aparecem na outra. Os dois IDs foram mantidos em todos os casos.

Hoje, 153 pares pedem tarefas diferentes. Os outros 15 foram mantidos de propósito: são o marco da era e o guia dela, a primeira peça de um mod que aparece na entrada e no capítulo próprio, ou a mesma visita contada em dois lugares. Quem cumpre uma cumpre a outra, sem fabricar de novo.

| Introdutória | Repetida | Itens iguais no início | Hoje |
|---|---|---|---|
| `116F321E0308FEA9` Mochila Modular (Sophisticated Backpacks) | `2E3385D64B5E744A` Mochila Básica (Backpack) | `sophisticatedbackpacks:backpack` | separada |
| `206D619DC0ACCCD1` Armazenamento Inicial (Storage & Drawers) | `1EA82DE8DC2108AA` Gavetas (Functional Storage) | `functionalstorage:oak_1` | separada |
| `1D5FC10C54F75D0D` Bússolas de Biomas e Estruturas | `66BAC7EAE8FB2468` Regions Unexplored & Nullscape | `naturescompass:naturescompass` | mantida |
| `1D5FC10C54F75D0D` Bússolas de Biomas e Estruturas | `4B75C5048B644CC2` Guia: As 11 Estruturas do Project Ascension | `naturescompass:naturescompass` | separada |
| `79EF80493E78CFEA` Waystones · Viagem Rápida Após Explorar | `21E6CBF8AA1A6CFD` Waystones · Viagem Rápida | `waystones:waystone` | separada |
| `4286BD82B67E85A0` Rota A (Era II): Metalurgia Create | `1D3D8CB94C6BB841` Era do Latão: Brass Casing & Deployer | `create:brass_casing` | mantida |
| `4286BD82B67E85A0` Rota A (Era II): Metalurgia Create | `77E9060AC1C3F08E` Latão (Brass) & Brass Casing | `create:brass_casing` | separada |
| `1A60FD78FC0E9E9A` Rota A (Era III): Alternador Create | `6698487C0209989A` Eletricidade Create (Crafts & Additions) | `createaddition:alternator` | mantida |
| `1A60FD78FC0E9E9A` Rota A (Era III): Alternador Create | `1F953A5D6EE1FA6B` Crafts & Additions · Alternator & Motor | `createaddition:alternator` | separada |
| `7B697DE9E727991C` Rota B (Era III): Dínamo Industrial | `6F179AE8F1EE0535` Immersive Engineering · Dínamo e Fiação | `immersiveengineering:dynamo` | separada |
| `6BB38D085014FFE7` Era III — Mecânica: Núcleo Elétrico | `3A9747BD85449FA4` Era IV · Escolha sua Energia FE | `ascension:electrical_core` | mantida |
| `5772811411C96177` Rota A (Era IV): Circuito Avançado Mekanism | `2CAB8FEED96FC696` Circuitos, Ligas e Fábricas (Tier Installers) | `mekanism:advanced_control_circuit` | separada |
| `608D4C8E39E1EECC` Rota B/C (Era IV): Oritech / Ender IO / MI | `28CA17E987DAFC9B` Oritech · Atomic Forge e Acelerador de Partículas | `oritech:processing_unit` | separada |
| `300DE198A3E299CD` Era IV — Elétrica: Processador Digital | `2A0EE5B905A9F310` Era V · Cérebro Digital (AE2 vs RS2) | `ascension:digital_processor` | mantida |
| `4D19017A9015A734` Rota A (Era V): Controlador ME (AE2) | `35E96C2814EE009A` AE2 · Canais e ME Controller | `ae2:controller` | separada |
| `4D19017A9015A734` Rota A (Era V): Controlador ME (AE2) | `63538D2C3622782B` ME Controller & Canais | `ae2:controller` | separada |
| `3B8EC3F3BC0C468C` Rota B (Era V): Controlador Refined Storage | `72A54CDE2A1301D8` Refined Storage · Alternativa Sem Canais | `refinedstorage:controller` | separada |
| `3B8EC3F3BC0C468C` Rota B (Era V): Controlador Refined Storage | `2E2FFBAB7251FC09` Primeira Rede RS2 (Zero Canais!) | `refinedstorage:controller` | separada |
| `7AEEA41D43962C74` Era V — Digital: Controlador Industrial | `28672FCB1EE070C9` Era VI · Indústria Pesada & Nuclear | `ascension:industrial_controller` | mantida |
| `3C17F1CF0189ACE9` Rota A (Era VI): Reator de Fissão Mekanism | `1EA207873F347B01` Reator de Fissão & Segurança Nuclear | `mekanismgenerators:fission_reactor_casing` | separada |
| `3C17F1CF0189ACE9` Rota A (Era VI): Reator de Fissão Mekanism | `256E96D36EFD467D` Carcaça & Combustível (Fission Reactor) | `mekanismgenerators:fission_reactor_casing` | separada |
| `247E69F24B83DE9C` Rota B (Era VI): Extreme Reactors / Powah / PneumaticCraft | `4FFB3C0CCB373840` Extreme Reactors · Reator Seguro e Escalável | `bigreactors:basic_reactorcontroller` | separada |
| `247E69F24B83DE9C` Rota B (Era VI): Extreme Reactors / Powah / PneumaticCraft | `59F2A695D4DBC00F` Extreme Reactors · Reator Básico | `bigreactors:basic_reactorcontroller` | separada |
| `4E52762D6C3A5A5B` Era VII — Espacial: Farol Orbital | `42C3103B5584457D` Expedição com margem | `ad_astra:moon` | mantida |
| `4E52762D6C3A5A5B` Era VII — Espacial: Farol Orbital | `221A36C3F6842DE6` Lua · Desh & Amostra Lunar | `ad_astra:moon` | separada |
| `4E52762D6C3A5A5B` Era VII — Espacial: Farol Orbital | `7E9ED8CFF1E4E8E8` Guia: 14 Megaprojetos Orbitais (Opcionais) | `ascension:orbital_beacon` | separada |
| `7DA3CA95CF0B3699` Era IX — Cósmica: Matriz Cósmica | `31F4406B00DECF55` Era IX · Cósmica & Fusão Orbital | `ascension:cosmic_matrix` | mantida |
| `30839A1FA895E721` Era X — Ascensão: Núcleo da Ascensão | `2580194012337A11` Era X · Duas Rotas para a Ascensão | `ascension:ascension_core` | mantida |
| `701A139E887672E6` Chapas de Ferro e Latão (Create) | `23CC5AA7060F4454` Era III · Rotação & Logística Mecânica | `create:brass_ingot` | separada |
| `701A139E887672E6` Chapas de Ferro e Latão (Create) | `77E9060AC1C3F08E` Latão (Brass) & Brass Casing | `create:brass_ingot` | separada |
| `4E77F3BFF1D30A07` Martelo do Engenheiro e Forno de Coque | `2BF97628B46D2F6C` Guia: IE & PneumaticCraft | `immersiveengineering:hammer` | separada |
| `4096788F02BC82F6` Alquimia Desbloqueada: Pedra Filosofal | `352BA54839F3D309` Pedra Filosofal (Era IV) | `projecte:philosophers_stone` | separada |
| `4096788F02BC82F6` Alquimia Desbloqueada: Pedra Filosofal | `502BB82E28BBF394` Guia: Política ProjectE do Pack | `projecte:philosophers_stone` | separada |
| `1699C032F746CB46` Mesa de Transmutação (Era V) | `3A80D3B448E7091A` Política ProjectE (Sem Bypass) | `projecte:transmutation_table` | separada |
| `1699C032F746CB46` Mesa de Transmutação (Era V) | `7665BBCA4AB4BB3F` Mesa & Tablet de Transmutação (Era V) | `projecte:transmutation_table` | separada |
| `1699C032F746CB46` Mesa de Transmutação (Era V) | `63EFA9E8B98FC9A9` Transmutation Table & Tablet | `projecte:transmutation_table` | separada |
| `7730929E2AB6743E` Mesa da NASA (NASA Workbench) | `2C4E034D51AE44A2` Infraestrutura de Lançamento (100% Terrestre) | `ad_astra:nasa_workbench` | mantida |
| `3D7BCFF233FE2F59` Calorite · Vênus e Mercúrio | `6E44987F002A4461` Vênus, Mercúrio e Glacio · Calorite & Traje de Netherite | `ad_astra:calorite_ingot` | mantida |
| `2EE2923428B79D94` Despertar do Draconic: Wyvern Core | `75A40F7837DF9649` Draconic · Wyvern, Draconic & Chaotic Gear | `draconicevolution:wyvern_core` | separada |
| `5FCA7B663CB92370` Liga de Pressão Abissal | `3D9F92DAE4F9FD5E` Catalisador Abissal & Liga de Pressão | `ascension:pressure_alloy` | mantida |
| `23CC5AA7060F4454` Era III · Rotação & Logística Mecânica | `77E9060AC1C3F08E` Latão (Brass) & Brass Casing | `create:brass_ingot` | separada |
| `58F07DD64B91BDD3` Era VII · Lua, Marte & Retorno Seguro | `6F6F1AB400CBC6D3` Pousando na Lua · Desh, Vilas e Amostra Lunar | `ad_astra:desh_ingot` | separada |
| `25E1CE5DB6F86AB4` Era VIII · Interplanetária & Antimatéria | `5A435E047B2CA964` SPS · Síntese de Antimatéria (Era IX) | `mekanism:pellet_antimatter` | separada |
| `25E1CE5DB6F86AB4` Era VIII · Interplanetária & Antimatéria | `21A23D525AD76DB8` SPS · Supercritical Phase Shifter | `mekanism:pellet_antimatter` | separada |
| `3A80D3B448E7091A` Política ProjectE (Sem Bypass) | `7665BBCA4AB4BB3F` Mesa & Tablet de Transmutação (Era V) | `projecte:transmutation_table` | separada |
| `3A80D3B448E7091A` Política ProjectE (Sem Bypass) | `63EFA9E8B98FC9A9` Transmutation Table & Tablet | `projecte:transmutation_table` | separada |
| `3DB1872ADB4D2791` Liga de Andesito e Ferramentas | `7CCFCAB23BC897E7` Trilha Create · Mecânica & Automação | `create:goggles` | separada |
| `3DB1872ADB4D2791` Liga de Andesito e Ferramentas | `7B7DF22326BF11EB` Wrench · Ferramenta Obrigatória | `create:wrench` | separada |
| `3DB1872ADB4D2791` Liga de Andesito e Ferramentas | `25B62E2539C7E5F0` Guia: Kit de Desmontagem & Coleta Segura | `create:wrench` | separada |
| `1801DADFEF639B00` Energia Cinética: Roda d'Água (Water Wheel) | `6BA269F027B69800` Large Water Wheel & Torque | `create:large_water_wheel` | separada |
| `2DFDD276208E9CC9` Prensa Mecânica (Mechanical Press) | `489C58616023DAC0` Mechanical Press & Depot | `create:mechanical_press` | separada |
| `782726BEE159D9F7` Misturador Mecânico, Bacia e Blaze Burner | `7098AD55EC094F17` Mechanical Mixer & Basin | `create:basin`, `create:mechanical_mixer` | separada |
| `782726BEE159D9F7` Misturador Mecânico, Bacia e Blaze Burner | `446621AEAB2EEA4B` Blaze Burner · Aquecimento | `create:blaze_burner` | separada |
| `394350D2BE8A60BE` Rodas de Britagem (Crushing Wheels) | `2D4B82F2B9C9E5B6` Millstone & Crushing Wheels | `create:crushing_wheel` | separada |
| `190839DE9984490A` Turbina a Vapor (Steam Engine) | `1A11CA68F1B4A0F0` Steam Engine · Alta Potência | `create:steam_engine` | separada |
| `7E3F8AA7D16E9D77` Schematicannon · Construção Automatizada & Blueprints | `57F31ED5D4995CFD` Schematicannon & Schematic Table | `create:schematic_table`, `create:schematicannon` | separada |
| `49DE58ADD9364E36` Ferrovia Create & Steam 'n' Rails | `2286FC5A57E3B927` Guia: Rede Ferroviária | `create:track_station` | separada |
| `49DE58ADD9364E36` Ferrovia Create & Steam 'n' Rails | `57705D3E0F66767B` Trilhos (Train Track) | `create:track` | mantida |
| `49DE58ADD9364E36` Ferrovia Create & Steam 'n' Rails | `603C7661167E842F` Estação (Track Station) | `create:track_station` | separada |
| `49DE58ADD9364E36` Ferrovia Create & Steam 'n' Rails | `22A9B3A510DD0EB2` Train Controls & Assento | `create:controls` | separada |
| `6698487C0209989A` Eletricidade Create (Crafts & Additions) | `1F953A5D6EE1FA6B` Crafts & Additions · Alternator & Motor | `createaddition:alternator`, `createaddition:electric_motor` | separada |
| `418514CA80445209` Petróleo, Diesel & Indústria Pesada (Diesel Gen / TFMG) | `7336EC4BF110C897` Diesel Engines · Torque Pesado | `createdieselgenerators:diesel_engine` | separada |
| `3BEB9E7EB83779CD` Voo Ágil: Gyroscopic Propeller Bearing & Levitite | `5C8674483ED0EEF5` Estabilidade: Gyroscopic Bearing | `aeronautics:gyroscopic_propeller_bearing` | separada |
| `23D7EDAAF229877E` Offroad · Rodas, Suspensão e Veículos 4x4 | `41CF5DAB24A7CD1A` Offroad · Chassis, Eixos & Pneus | `offroad:tire`, `offroad:wheel_mount` | separada |
| `1DE6BC6ADFAA0EC7` High Seas · Seu Primeiro Barco a Vela ou Motor | `4D26BDB06C23168D` High Seas · Velas, Leme e Âncora | `create_high_seas:anchor`, `create_high_seas:rudder` | separada |
| `7B7DF22326BF11EB` Wrench · Ferramenta Obrigatória | `25B62E2539C7E5F0` Guia: Kit de Desmontagem & Coleta Segura | `create:wrench` | separada |
| `2DE555F43513C955` Serras, Furadeiras e Colheitadeiras | `2A06461448C56625` Carga e Descarga Automática | `create:portable_storage_interface` | separada |
| `2286FC5A57E3B927` Guia: Rede Ferroviária | `603C7661167E842F` Estação (Track Station) | `create:track_station` | separada |
| `67C7C2C8ECB00E48` Montagem com Super Glue | `2C119A4AA7E8533F` Pátio de testes | `create:super_glue` | separada |
| `42C3103B5584457D` Expedição com margem | `6F6F1AB400CBC6D3` Pousando na Lua · Desh, Vilas e Amostra Lunar | `ad_astra:moon` | mantida |
| `42C3103B5584457D` Expedição com margem | `221A36C3F6842DE6` Lua · Desh & Amostra Lunar | `ad_astra:moon` | separada |
| `15AC288C9B033C93` Powah · Geradores Compactos e Energizing Orb | `5CF2083C22A740B6` Powah · Energizing Orb & Rods | `powah:energizing_orb`, `powah:energizing_rod_basic` | separada |
| `4FFB3C0CCB373840` Extreme Reactors · Reator Seguro e Escalável | `59F2A695D4DBC00F` Extreme Reactors · Reator Básico | `bigreactors:basic_reactorcasing`, `bigreactors:basic_reactorcontroller`, `bigreactors:basic_reactorfuelrod` | separada |
| `426BB95D0EAECC6B` Metallurgic Infuser · A Porta do Mekanism | `5A26CA8EB749AB59` Metallurgic Infuser | `mekanism:metallurgic_infuser` | separada |
| `3C59DA37CAC4A8A1` Duplicação e Triplicação de Minérios | `7592C9467A2E78BB` Enrichment Chamber & Crusher (2x) | `mekanism:crusher`, `mekanism:enrichment_chamber` | separada |
| `3C59DA37CAC4A8A1` Duplicação e Triplicação de Minérios | `5F8FAF040DE74C4C` Processamento Industrial em Órbita | `mekanism:enrichment_chamber` | separada |
| `5BA205114DB70D7F` Digital Miner · Mineração Seletiva | `243F73FFA678C3EC` Digital Miner & Robit | `mekanism:digital_miner` | separada |
| `1EA207873F347B01` Reator de Fissão & Segurança Nuclear | `256E96D36EFD467D` Carcaça & Combustível (Fission Reactor) | `mekanismgenerators:fission_fuel_assembly`, `mekanismgenerators:fission_reactor_casing` | separada |
| `35714F333F7FF5B1` Polônio, Turbina Industrial & MekaSuit | `130E6A9710A630B2` Pellets de Polônio & Plutônio | `mekanism:pellet_polonium` | separada |
| `5A435E047B2CA964` SPS · Síntese de Antimatéria (Era IX) | `21A23D525AD76DB8` SPS · Supercritical Phase Shifter | `mekanism:pellet_antimatter`, `mekanism:sps_casing` | separada |
| `5F6CFAE508670589` Modern Industrialization · Era do Vapor | `7F6959AC9FF4B85E` Caldeira de Bronze (Bronze Boiler) | `modern_industrialization:bronze_boiler` | separada |
| `429F3A3244723395` Industrial Foregoing · Látex, Plástico & Ore Laser | `1D3666501CED02D1` IF · Látex & Plástico | `industrialforegoing:fluid_extractor`, `industrialforegoing:plastic` | separada |
| `1F7B41A8B129F9E1` AE2 · Certus Quartz, Charger e Inscriber | `1FEA1A92111F4810` Inscriber (ou Extended Inscriber) | `ae2:inscriber` | separada |
| `56F271A21906E31C` AE2 · Chega de Baús! (Primeira Rede ME) | `18A8976F0DEB44F6` Rede Digital Orbital (AE2) | `ae2:drive` | separada |
| `35E96C2814EE009A` AE2 · Canais e ME Controller | `63538D2C3622782B` ME Controller & Canais | `ae2:controller`, `ae2:fluix_smart_cable` | separada |
| `4C76B44352755654` AE2 · Import Bus e Export Bus | `39A34122783F926E` Storage Bus & Import/Export Buses | `ae2:export_bus`, `ae2:import_bus` | separada |
| `72A54CDE2A1301D8` Refined Storage · Alternativa Sem Canais | `2E2FFBAB7251FC09` Primeira Rede RS2 (Zero Canais!) | `refinedstorage:1k_storage_disk`, `refinedstorage:controller`, `refinedstorage:crafting_grid`, `refinedstorage:disk_drive` | separada |
| `6A808E6497D41AED` Pipez · Tubos Simples e Upgrades | `5916569DD7928FB7` Pipez · Cabos Simples & Rápidos | `pipez:universal_pipe` | separada |
| `60E9BF38813A197B` Modular Routers · Logística Sem Fios | `3BC2CD4DF48FA2F7` Modular Routers · Sem Fios | `modularrouters:modular_router` | separada |
| `1CB049A1C9B02E99` XNet · Redes de Cabos Inteligentes | `23AF1C2BA8D98ACA` XNet · 8 Canais num Único Cabo | `xnet:connector_blue`, `xnet:controller` | separada |
| `16E7073903D9D719` Super Factory Manager (SFM) · Logística Programável | `5C66AF1F43CC6D6D` Super Factory Manager (SFM) | `sfm:disk`, `sfm:labelgun`, `sfm:manager` | separada |
| `3941589425B9CE22` CC: Tweaked & Advanced Peripherals · Computadores Lua | `1A297638C02075B1` Computador Avançado (CC: Tweaked) | `computercraft:computer_advanced` | separada |
| `1F67F7A37107F08F` Hostile Neural Networks & RFTools Builder | `11B35C3FFB4E0947` Hostile Neural Networks (HNN) | `hostilenetworks:loot_fabricator`, `hostilenetworks:sim_chamber` | separada |
| `352BA54839F3D309` Pedra Filosofal (Era IV) | `502BB82E28BBF394` Guia: Política ProjectE do Pack | `projecte:philosophers_stone` | separada |
| `7665BBCA4AB4BB3F` Mesa & Tablet de Transmutação (Era V) | `63EFA9E8B98FC9A9` Transmutation Table & Tablet | `projecte:transmutation_table` | separada |
| `73638C722AC11376` Condensador de Energia & Coletor (Era VI) | `7B388B015FD05779` Alchemical Chest & Energy Condenser | `projecte:condenser_mk1` | separada |
| `675CF6C24380A3F3` Dark Matter (Era VII) & Red Matter (Era VIII) | `46CDD0E1F8BDC5A3` Dark Matter & Red Matter | `projecte:dark_matter`, `projecte:red_matter` | separada |
| `46A9E891FA14D8CA` Draconic Energy Core · Bateria Estelar | `1199CADC220F1FF9` Draconic · Energy Core Multibloco | `draconicevolution:energy_core` | separada |
| `29543949289DABFE` Re:Avaritia · Coletor de Nêutrons e Lingotes | `135C3CAEB4B69C8D` Re:Avaritia · Neutron Collector & Ingots | `avaritia:neutron_collector`, `avaritia:neutron_ingot` | separada |
| `34DA76D1619AD112` Flux Networks · Energia FE Sem Fio (Era IV) | `183D25D78B2863DF` Redes Sem Fio & Recarga Portátil | `fluxnetworks:flux_controller`, `fluxnetworks:flux_plug`, `fluxnetworks:flux_point` | separada |
| `22C914BC114917A6` LaserIO · Logística Total por Feixes | `11AE7A8A0679D37C` LaserIO · Logística por Lasers | `laserio:card_item`, `laserio:laser_node`, `laserio:laser_wrench` | separada |
| `4C917AB95909648C` Entangled & Tesseract · Acesso Remoto (Era V) | `11F033507CDAE944` Acesso Remoto: Entangled, Tesseract & Ender Storage | `entangled:block`, `tesseract:tesseract` | separada |
| `44C3568A1FC3D69A` Building Gadgets 2 · Construção de Megafábricas | `1EF0C37A830E9547` Guia: Liberdade Total para Construir | `buildinggadgets2:gadget_building` | separada |
| `1EAF3BF705751ABA` Advanced Generators Reforged · Turbinas Modulares | `16A98326C9C4BA43` Advanced Generators Reforged | `advgenerators:fuel_turbine_controller`, `advgenerators:turbine_tier1` | separada |
| `6732EFA20CCEB52B` Just Dire Things · Goo, Ligas & Automação | `14B5713871CCCF68` Just Dire Things · Máquinas & Goo | `justdirethings:ferricore_ingot`, `justdirethings:gooblock_tier1` | separada |
| `7592C9467A2E78BB` Enrichment Chamber & Crusher (2x) | `5F8FAF040DE74C4C` Processamento Industrial em Órbita | `mekanism:enrichment_chamber` | separada |
| `2D9FD42B604C34C1` CC: Tweaked & Advanced Peripherals | `1A297638C02075B1` Computador Avançado (CC: Tweaked) | `computercraft:computer_advanced` | separada |
| `1DE02C7DC09B7D63` Primeira Rede: Energy Acceptor + Drive + Terminal | `18A8976F0DEB44F6` Rede Digital Orbital (AE2) | `ae2:drive` | separada |
| `1C8C8C306BD9F488` Applied Mekanistics & Ars Énergistique | `15DFCBEB9577C81A` Ars Nouveau × Create × AE2 | `arseng:me_source_jar` | separada |
| `2C4E034D51AE44A2` Infraestrutura de Lançamento (100% Terrestre) | `5882CBAEEAA774D4` Checklist Pré-Voo | `ad_astra:launch_pad` | separada |
| `2C4E034D51AE44A2` Infraestrutura de Lançamento (100% Terrestre) | `5326AC640E32A1FF` Refinaria de Combustível | `ad_astra:fuel_refinery` | separada |
| `2C4E034D51AE44A2` Infraestrutura de Lançamento (100% Terrestre) | `5AD7F23658FF3DCF` Carregador de Oxigênio | `ad_astra:oxygen_loader` | separada |
| `6F6F1AB400CBC6D3` Pousando na Lua · Desh, Vilas e Amostra Lunar | `221A36C3F6842DE6` Lua · Desh & Amostra Lunar | `ad_astra:moon` | separada |
| `6473B120F6DED066` Base Lunar Pressurizada & Rover | `6C03F583A69A860E` Lua · Domo Pressurizado & Rover | `ad_astra:oxygen_distributor` | separada |
| `6473B120F6DED066` Base Lunar Pressurizada & Rover | `4B62BDE84DFAF2E6` Pressurização de Módulos | `ad_astra:oxygen_distributor` | separada |
| `7810F71BC56E4D43` Foguete Tier 2 · Marte e Ostrum | `479027E1946A002F` Marte · Ostrum & Amostra Marciana | `ad_astra:mars` | separada |
| `1063322864C8B6FE` Estruturas Ascension: Sonda Lunar & Posto Marciano | `58053D7CAB70E9D7` Nave Lunar Acidentada | `ascension:lunar_crashed_probe` | separada |
| `7020C88555E413F4` Tier 5 · Sistema de Júpiter (Europa, Calisto, Io, Ganímedes) | `2F0ACD3D714DC5D5` Calisto | `adastraplanets:callisto` | separada |
| `5B406B6ECB46D09F` Tier 6 · Sistema de Saturno (Titã, Encélado, Reia) | `5DB8CABB1738F1E1` Foguetes Tiers 5–6 (Ad Astra: Planets) | `adastraplanets:tier_6_rocket` | separada |
| `2845778BAA6B4022` Tiers 8–10 · Netuno, Tritão, Plutão e Éris (Era IX) | `7074CC1D59863AFE` Fronteira Final: Éris & Disnomia | `adastraplanets:eris` | separada |
| `374B3840721FCD66` Pesca Avançada (Aquaculture 2 & Hybrid Aquatic) | `1C3CAF4599270823` Aquaculture 2 · Pesca Avançada | `aquaculture:iron_fishing_rod` | separada |
| `31B60B604CC4B6D8` Estação de Pesquisa Abissal (Ascension) | `564E48E360B57E7A` Base de Pesquisa Abissal | `ascension:abyssal_research_station` | separada |
| `66BAC7EAE8FB2468` Regions Unexplored & Nullscape | `4B75C5048B644CC2` Guia: As 11 Estruturas do Project Ascension | `naturescompass:naturescompass` | separada |
| `5BF929CC731C7369` The Lost Cities · Como Entrar na Dimensão Urbana | `40F9AACF8B44C001` Lost Cities · Dimensão Urbana | `lostcities:lostcity` | separada |
| `6D7BDCD28ED0905C` Instalações do Project Ascension no Overworld | `2E215F33D494807D` Complexo de Pesquisa Abandonado | `ascension:field_lab` | separada |
| `4A91853C5244F67A` The Twilight Forest · A Floresta do Crepúsculo | `2C163182AB6CDCF1` Twilight Forest · Início (Naga & Lich) | `twilightforest:twilight_forest` | separada |
| `68C7C8F25ED7D59D` The Aether · Ilhas Celestiais | `18113E2A4F64B0A3` The Aether & Deep Aether | `aether:the_aether` | separada |
| `1814FFC6C4886D7A` L_Ender's Cataclysm · Chefes Épicos & Olhos Localizadores | `2CFD01B572EB1927` L'Ender's Cataclysm · Chefes de Elite | `cataclysm:flame_eye` | separada |
| `643AE2DD9821F053` Mowzie's Mobs, Apotheosis, Artifacts & Relics | `203D46B23D6B59E9` Apotheosis · Gemas, Afixos & Forja | `apotheosis:gem_cutting_table` | separada |
| `6C03F583A69A860E` Lua · Domo Pressurizado & Rover | `4B62BDE84DFAF2E6` Pressurização de Módulos | `ad_astra:oxygen_distributor` | separada |
| `57F48264FCA305EA` Jet Suit & Cryo Freezer | `7CFD8625CF5691D0` Cryo Fuel (Combustível Criogênico) | `ad_astra:cryo_freezer` | separada |
| `60128949AAA55BF1` Complexo Paleontológico (Genesis) | `4CE58CA1F06683A4` Sítio de Escavação Genesis (Ascension) | `ascension:genesis_digsite_lab` | mantida |
| `2BF36CBF4B3016E5` Guia: Dois Caminhos para o Espaço | `3EFAE8BA66B7071D` Mesa Holográfica | `rocketnautics:hologram_block` | separada |
| `3A0D474D2B034473` Estabilizador Magnético | `6A80AF36FE9472FC` Estabilidade da Estação | `rocketnautics:magnetic_stabilizer` | separada |
| `6289618108C96432` Conexões de Fluidos e Âncoras | `4B19802863C633F7` Âncoras de Acoplamento | `rocketnautics:hose_anchor` | separada |
| `62945DB693F68101` Ars Nouveau · Enchanting Apparatus & Tier 2 | `1AB0AD043CCB77FB` Ars · Imbuement & Enchanting Apparatus | `ars_nouveau:enchanting_apparatus` | separada |
| `3595E0A2966CB573` Iron's Spells 'n Spellbooks · Grimórios de Combate | `7701702B17996CFB` Iron's · Inscription Table, Scroll Forge & Anvil | `irons_spellbooks:inscription_table`, `irons_spellbooks:scroll_forge` | separada |
| `29FB6988814C5666` Forbidden and Arcanus · Forja de Hefesto | `2F49678D4297D266` Forbidden & Arcanus · Hephaestus Forge | `forbidden_arcanus:arcane_crystal`, `forbidden_arcanus:mundabitur_dust` | separada |
| `13A1323DB13921CF` Neo Vitae & EvilCraft · Alquimia Sanguínea | `660365410E9EC365` EvilCraft · Vassoura, Sangue & Clima | `evilcraft:blood_infuser`, `evilcraft:dark_gem` | separada |
| `7AA55D4D22F8F40F` 2. Laboratório: Cleaning Station & DNA Extractor | `2D5E0C31BD92DEAD` Cleaning Station · Limpeza de Fósseis | `jurassicreborn:cleaning_station` | separada |
| `7AA55D4D22F8F40F` 2. Laboratório: Cleaning Station & DNA Extractor | `728B8C6B3CCD5325` DNA Extractor · Extração de DNA | `jurassicreborn:dna_extractor` | separada |
| `1742FB60DEE4567D` 3. Sequenciamento e Síntese Genética | `1D44F722729900D8` DNA Sequencer · Sequenciamento | `jurassicreborn:dna_sequencer` | separada |
| `1742FB60DEE4567D` 3. Sequenciamento e Síntese Genética | `5D4F32341790D3E1` DNA Synthesizer · Síntese de Genoma | `jurassicreborn:dna_synthesizer` | separada |
| `230D160C6371C76C` 5. Contenção, Alimentação e Bem-Estar | `6DB3FDBA9B8D03C6` Feeders · Alimentação Automática | `jurassicreborn:feeder` | separada |
| `7C6604C834D1580E` Farmer's Delight & Let's Do · Cozinha Nutritiva | `2A5EBA53408F0039` Farmer's Delight · Panela, Fogão & Tábua | `farmersdelight:cooking_pot`, `farmersdelight:stove` | separada |
| `128DF4A5916644F8` Mystical Agriculture · Sementes de Recursos | `7D887DCF8607BB70` Mystical Agriculture · Altar de Infusão | `mysticalagriculture:infusion_altar`, `mysticalagriculture:infusion_pedestal` | separada |
| `56F04C6F6C3AC0CE` Chipped & Rechiseled · Milhares de Texturas | `487D70C4874CC82B` Variações: Chipped, Chisel Reborn & Rechiseled | `chipped:carpenters_table` | separada |
| `7AF9B6B7682CB78C` Construction Sticks, Macaw's & Mobília | `225859742DDDD556` Coleção Macaw's + Holidays | `mcwfurnitures:oak_chair` | separada |
| `2A271B7E739D0BE4` MineColonies · Sua Própria Vila Viva | `46EB1586EB3D2CDB` MineColonies · Fundação & Construtor | `minecolonies:blockhuttownhall`, `minecolonies:supplycampdeployer` | separada |
| `7BF3F456ECB70886` Serene Seasons · Estações sem Frustração | `5C66E2EED3826CA5` Guia: Cozinha, Estações & Lazer | `sereneseasons:calendar` | separada |
| `50545E1A631A0454` Padaria, Restaurante & Cervejaria | `2624E08CFBAEBE24` Let's Do: Vinery, Meadow, HerbalBrews & Brewery | `brewery:wooden_brewingstation` | separada |
| `1E9990737469F4F4` Acampamento & Praia (Camping / Beachparty) | `16365254A73E6A3D` Let's Do: Beachparty & Camping | `beachparty:beach_chair`, `camping:grill` | separada |
| `4D3B5377A2E69141` Culinária de Dimensões (Farmer's Delight Addons) | `2E7E5FCAD7339079` Culinária de Dimensões (FD Addons) | `ends_delight:chorus_cookie`, `mynethersdelight:blazier`, `oceansdelight:bowl_of_guardian_soup` | separada |
| `199BAAD3D16F2644` Cocho Automático & Manejo de Pets | `53C36A1D51628533` Fauna & Manejo (Ecologics, Friends&Foes, Critters) | `animal_feeding_trough:feeding_trough`, `redomesticate:collar_tag` | separada |
| `761FF21932BD0902` Ars Elemental & Cataclysm: Spellbooks | `111FEEF7BC862D7D` Cataclysm: Spellbooks (Era VI) | `cataclysm_spellbooks:abyss_spell_book` | separada |
| `43757A8C1E1FF03A` Botania Revived · Mana & Natureza | `1C80D785B65FA4A5` Botania · Pure Daisy & Mana Pool | `botania:lexicon`, `botania:mana_pool`, `botania:pure_daisy` | separada |
| `1C9F03235E46C39E` Botania: Terra Plate & Terrasteel | `327D50B69561385C` Botania · Runic Altar, Terra Plate & Terrasteel | `botania:terra_plate` | separada |
| `186EABF56F7F51A8` Nature's Aura · Alquimia Ambiental | `4B5B400EF4A2971D` Nature's Aura · Alquimia Ambiental | `naturesaura:gold_fiber`, `naturesaura:infused_iron`, `naturesaura:nature_altar` | separada |
| `77ACC334078C191A` Reliquary Reincarnations · Relíquias Úteis | `292F49D0993D562B` Mahou Tsukai & Reliquary | `reliquary:hero_medallion`, `reliquary:sojourner_staff` | separada |
| `1E5C7BAC8E417436` Ice and Fire CE · Dragões (Sem Griefing!) | `1C2A63D264DE34C4` Ice and Fire CE · Dragões (Griefing OFF!) | `iceandfire:bestiary`, `iceandfire:tide_trident` | separada |
| `3CD2F1C284E35337` The Bumblezone · Dimensão das Abelhas | `7CEE53CC262E75DF` The Bumblezone & The Undergarden | `the_bumblezone:honey_compass` | separada |
| `23262D953EF920A0` Sinalização & Cercas de Parques Originais | `108D25365E05BF81` Cercas, Portões & Contenção | `decorative_blocks:bar_panel` | separada |
| `23262D953EF920A0` Sinalização & Cercas de Parques Originais | `16CAF6E3231F8760` Recinto de Herbívoros & Paisagismo | `suppsquared:gold_plaque` | separada |
| `4FD993F102BD2F6A` Iluminação & Detalhes Arquitetônicos | `16CAF6E3231F8760` Recinto de Herbívoros & Paisagismo | `suppsquared:gold_plaque` | separada |
| `4FD993F102BD2F6A` Iluminação & Detalhes Arquitetônicos | `72A92DB04A08E264` Iluminação: Simply Light, Additional Lights & Decorative Blocks | `additional_lights:al_lamp_stone`, `decorative_blocks:chandelier`, `simplylight:illuminant_block` | separada |
| `75A4946704DDE65D` Lightman's Currency · Economia Opcional | `37831C2336E83282` Lightman's Currency · Economia & Lojas | `lightmanscurrency:atm`, `lightmanscurrency:vending_machine` | separada |
| `352E6200D666E0EC` Exposure · Fotografia & Álbuns | `3D0AC28E339E99A0` Exposure · Fotografia Realista | `exposure:album`, `exposure:camera` | separada |
| `1405AD068785265F` FTB Admin: Filter System, Ranks & Backups 2 | `4BAF44E99BD297AC` FTB Admin · Filter System, Ranks & Backups 2 | `ftbfiltersystem:smart_filter` | separada |
