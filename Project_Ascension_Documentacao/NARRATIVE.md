# NARRATIVE — O legado perdido

Guia da campanha narrativa da fase 18. Este arquivo mostra onde as pistas estão, mas não conta o que aconteceu. A história completa, com spoilers, fica em `LORE.md`.

- **Tamanho:** 49 documentos, 7 capítulos e 89 quests, no grupo "O legado perdido".
- **Opcional:** nenhuma quest da campanha principal depende dela. As recompensas não incluem item essencial ou travado.
- **Qualquer ordem:** cada documento faz sentido sozinho, e cada investigação tem mais de uma entrada.

## 1. Organizações

O prefixo do código diz quem escreveu o documento. GEN-047, por exemplo, é o relatório 047 da Genesis.

| Código | Organização | Símbolo | Paleta | Sinalização |
|---|---|---|---|---|
| IND | Ascension Industries | Engrenagem de oito dentes | Concreto, tufo, tijolo e chapa metálica clara; detalhe amarelo | Faixa amarela em área de máquina, número da linha na entrada |
| HEL | Helios Energy | Sol cortado por uma linha | Concreto comum e com chumbo, concreto branco, vidro azul-claro | Laranja para calor, ciano para água, placa de limite antes de cada porta |
| ABY | Abyssal Research | Três ondas, uma dentro da outra | Prismarinho escuro, ardósia polida, chapa de aço, vidro ciano | Lanterna do mar no caminho de volta, profundidade escrita na escotilha |
| GEN | Genesis Corporation | Ovo com uma folha | Arenito, terracota laranja, madeira de araucária, aço corrugado | Porte do animal no portão, seta verde para a saída |
| ATL | Atlas Aerospace | Seta para cima dentro de um arco | Andesito, concreto branco, placa de ferro, vidro azul-claro | Listra branca na pista, luz azul nas eclusas |
| NEX | Nexus Technologies | Sete pontos ligados em anel | Concreto cinza, andesito polido, chapa de aço, detalhe amarelo | Nome da máquina em cada gabinete, cor do cabo igual à do setor |
| AET | Aether Institute | Círculo traçado em um só gesto | Na vila: reboco, abeto e pedra. No mar: prismarinho escuro e quartzo | Sem placas: desenho no chão e lanternas |
| ASC | Ascension Directorate | Porta entreaberta | Tijolo de ardósia, andesito polido, faixas ciano, laranja e amarela | Faixa colorida por setor, número da sala, lanterna do mar |

A paleta parte dos blocos mais usados nas estruturas.

**No mundo:** perto das arcas há placas com o nome da organização, a sala e uma regra da casa, e estandartes com o símbolo. O Instituto Aether tem só o estandarte. São poucos por estrutura (até 8 placas e 4 estandartes) e não trocam parede, máquina nem arca. O desenho no estandarte é uma versão simples do símbolo, feita com os padrões do jogo.

Placas e estandartes aparecem só em chunks novos. Para mudar textos ou cores, edite `tools/structures_p12/identity_p18.py` e gere as estruturas de novo. Nenhuma placa pode contar o final.

### Estruturas de cada organização

| Código | Estruturas |
|---|---|
| IND | `automotive_factory`, `industrial_village`, `rail_depot`, `oil_refinery_complex`, `ocean_platform`, `deep_mining_shaft` |
| HEL | `abandoned_nuclear_plant`, `hydroelectric_dam`, `mercury_solar_observatory` |
| ABY | `abyssal_research_station`, `crashed_submarine`, `research_vessel_wreck`, `cargo_shipwreck`, `coastal_lighthouse_drydock`, `abandoned_port` |
| GEN | `genesis_visitor_center`, `genesis_research_paddock`, `genesis_digsite_lab`, `genesis_island_complex`, `genesis_aquatic_lagoon`, `genesis_aviary_dome`, `genesis_predator_isles`, `genesis_monorail_quarantine` |
| ATL | `terrestrial_launch_center`, `aeronautics_hangar`, `orbital_relay_satellite`, `lunar_crashed_probe`, `lunar_mining_colony`, `mars_colony_outpost`, `mars_biosphere`, `orbital_derelict`, `orbital_shipyard_berth` |
| NEX | `abandoned_data_center`; terminais em vários lugares |
| AET | `medieval_hamlet`, `submerged_atlantis_district`, `outer_planets_sanctuary` |
| ASC | `industrial_bunker`, `lunar_emergency_bunker`, `deep_space_observatory` |

Cidade, subúrbio, metrô, shopping, hospital e `field_lab` são lugares comuns, com documentos de várias organizações.

## 2. Mapa de pistas

**Onde achar** lista as estruturas cujas arcas podem trazer o documento. São sorteios: uma arca pode vir sem livro. **Próxima pista** é para onde o texto aponta.

Os nomes são os da Explorer's Compass. A busca só enxerga a dimensão em que o jogador está.

### Ascension Industries (IND)

| Documento | Onde achar | Próxima pista |
|---|---|---|
| **IND-004** Aviso aos turnos | `abandoned_data_center`, `automotive_factory`, `industrial_village`, `field_lab`, `abandoned_modern_city`, `rail_depot` | `industrial_bunker` (IND-061, ASC-001) |
| **IND-009** Rota de carga 9 | `rail_depot`, `abandoned_port`, `metro_station_ruin` | porto e centro de lançamento (ATL-019) |
| **IND-023** Relatório da refinaria | `oil_refinery_complex`, `ocean_platform` | usina de Helios (HEL-017) |
| **IND-038** Mina profunda, frente 7 | `deep_mining_shaft`, `industrial_bunker` | `deep_mining_shaft`; depois HEL-033 |
| **IND-061** Bilhete no quadro de luz | `industrial_bunker`, `automotive_factory`, `deep_mining_shaft`, `industrial_village` | HEL-061 |

### Helios Energy (HEL)

| Documento | Onde achar | Próxima pista |
|---|---|---|
| **HEL-011** Procedimento de partida | `abandoned_nuclear_plant`, `abandoned_modern_city`, `hydroelectric_dam`, `industrial_bunker` | `abandoned_nuclear_plant` (HEL-017) |
| **HEL-017** Memorando 17 | `abandoned_nuclear_plant`, `abandoned_data_center`, `industrial_bunker` | barragem (HEL-026) e ABYSS-03 (ABY-022) |
| **HEL-026** Barragem: turno da noite | `hydroelectric_dam`, `field_lab` | `hydroelectric_dam`; som grave: ABY-015 |
| **HEL-033** Conversor D: ficha técnica | `abandoned_nuclear_plant`, `industrial_bunker`, `mercury_solar_observatory` | origem do cristal: ASC-013 |
| **HEL-044** Ordem de desligamento | `abandoned_nuclear_plant`, `abandoned_modern_city`, `hydroelectric_dam`, `industrial_bunker` | data da ordem: ASC-020 |
| **HEL-061** Etiqueta do último disjuntor | `abandoned_nuclear_plant`, `hydroelectric_dam`, `industrial_bunker`, `abandoned_modern_city` | ABY-061 |

### Abyssal Research (ABY)

| Documento | Onde achar | Próxima pista |
|---|---|---|
| **ABY-008** Manual do mergulhador | `abandoned_port`, `abyssal_research_station`, `coastal_lighthouse_drydock`, `ocean_platform` | `abandoned_port`, depois `abyssal_research_station` |
| **ABY-015** Diário de bordo, navio 2 | `research_vessel_wreck`, `cargo_shipwreck`, `abandoned_port`, `coastal_lighthouse_drydock` | ABYSS-03 (ABY-022) |
| **ABY-022** ABYSS-03: medições | `abyssal_research_station`, `crashed_submarine`, `research_vessel_wreck`, `submerged_atlantis_district` | `submerged_atlantis_district` (AET-010) |
| **ABY-029** Transferência GEN/ABY | `abyssal_research_station`, `genesis_aquatic_lagoon` | `genesis_aquatic_lagoon` (GEN-047) |
| **ABY-034** Submarino 7: último registro | `crashed_submarine`, `abyssal_research_station`, `research_vessel_wreck` | `legado caixapreta ABY-034`; a resposta está em GEN-047 |
| **ABY-061** Placa do medidor | `abyssal_research_station`, `crashed_submarine`, `research_vessel_wreck`, `submerged_atlantis_district`, `coastal_lighthouse_drydock` | GEN-061 |

### Genesis Corporation (GEN)

| Documento | Onde achar | Próxima pista |
|---|---|---|
| **GEN-012** Guia do visitante | `genesis_aquatic_lagoon`, `genesis_island_complex`, `genesis_visitor_center`, `genesis_research_paddock`, `abandoned_modern_city`, `shopping_arcade`, `abandoned_port` | `genesis_visitor_center` |
| **GEN-019** Caderno de campo, vala 4 | `genesis_digsite_lab`, `genesis_island_complex`, `genesis_visitor_center` | `genesis_digsite_lab` |
| **GEN-028** Ficha: recinto dos grandes | `genesis_research_paddock`, `genesis_aviary_dome`, `genesis_island_complex` | comparar com HEL-017 |
| **GEN-047** Relatório 047 | `genesis_island_complex`, `genesis_predator_isles`, `genesis_visitor_center`, `genesis_digsite_lab`, `genesis_aquatic_lagoon`, `genesis_monorail_quarantine` | ABYSS-03 (ABY-029) e relé de Atlas (ATL-035) |
| **GEN-053** Quarentena: motivo | `genesis_monorail_quarantine`, `genesis_aviary_dome`, `genesis_island_complex`, `genesis_predator_isles`, `genesis_visitor_center`, `abandoned_hospital` | `genesis_predator_isles` (GEN-058) |
| **GEN-058** Chaves dos recintos | `genesis_research_paddock`, `genesis_aviary_dome`, `genesis_island_complex`, `genesis_predator_isles` | recintos do parque; ASC-040 |
| **GEN-061** Etiqueta de incubadora | `genesis_island_complex`, `genesis_predator_isles`, `genesis_visitor_center`, `genesis_digsite_lab`, `genesis_aquatic_lagoon`, `genesis_research_paddock` | ATL-061 |

### Atlas Aerospace (ATL)

| Documento | Onde achar | Próxima pista |
|---|---|---|
| **ATL-019** Lista antes do voo | `terrestrial_launch_center`, `aeronautics_hangar`, `abandoned_modern_city` | `terrestrial_launch_center` (ATL-027) |
| **ATL-027** Contagem de assentos | `terrestrial_launch_center`, `aeronautics_hangar`, `abandoned_data_center` | abrigo lunar (ATL-042) |
| **ATL-035** Relé: diário de turno | `orbital_relay_satellite`, `orbital_derelict`, `terrestrial_launch_center`, `lunar_crashed_probe` | `legado caixapreta ATL-035`; comparar com GEN-047 |
| **ATL-042** Caixa-preta da nave 3 | `lunar_crashed_probe`, `lunar_emergency_bunker`, `terrestrial_launch_center` | `lunar_emergency_bunker` (ATL-048) |
| **ATL-048** Abrigo lunar: rotina | `lunar_emergency_bunker`, `lunar_mining_colony`, `lunar_crashed_probe`, `mars_colony_outpost` | colônias de Marte (ATL-055) |
| **ATL-055** Marte: carta sem envelope | `mars_colony_outpost`, `mars_biosphere` | `mars_biosphere` |
| **ATL-061** Fita do último contato | `terrestrial_launch_center`, `aeronautics_hangar`, `lunar_emergency_bunker`, `lunar_crashed_probe` | NEX-061 |

### Nexus Technologies (NEX)

| Documento | Onde achar | Próxima pista |
|---|---|---|
| **NEX-007** Rede: guia do técnico | `abandoned_data_center`, `automotive_factory`, `abandoned_modern_city`, `field_lab`, `industrial_bunker` | `abandoned_data_center` e comando `legado` |
| **NEX-016** ARCA: pedido de compra | `abandoned_data_center`, `automotive_factory`, `abandoned_modern_city`, `deep_space_observatory` | NEX-024 |
| **NEX-024** Previsão 24 | `abandoned_data_center`, `abandoned_modern_city`, `industrial_bunker`, `orbital_relay_satellite` | ABYSS-03 (ABY-022) e ASC-020 |
| **NEX-032** Terminais da colônia | `abandoned_data_center`, `lunar_mining_colony`, `mars_colony_outpost`, `lunar_crashed_probe`, `abandoned_modern_city`, `field_lab` | terminal: `legado arquivo` |
| **NEX-045** Teste de sincronia | `abandoned_data_center`, `industrial_bunker`, `abandoned_modern_city`, `deep_space_observatory` | ordem usada em `legado convergencia` |
| **NEX-061** Comentário no código | `abandoned_data_center`, `automotive_factory`, `industrial_bunker`, `orbital_relay_satellite`, `abandoned_modern_city` | AET-061 |

### Aether Institute (AET)

| Documento | Onde achar | Próxima pista |
|---|---|---|
| **AET-003** Cartilha de ritos simples | `medieval_hamlet`, `field_lab`, `submerged_atlantis_district`, `abandoned_modern_city`, `residential_suburb` | `medieval_hamlet` (AET-018) |
| **AET-010** O templo que respondeu | `submerged_atlantis_district`, `crashed_submarine`, `research_vessel_wreck`, `medieval_hamlet` | `submerged_atlantis_district` |
| **AET-018** Tradução dos selos, parte 1 | `submerged_atlantis_district`, `crashed_submarine`, `research_vessel_wreck`, `medieval_hamlet`, `field_lab` | AET-026 e AET-037 |
| **AET-026** O jardim das camadas | `medieval_hamlet`, `submerged_atlantis_district`, `outer_planets_sanctuary`, `field_lab` | uma dimensão de magia, à escolha |
| **AET-037** Santuário externo | `outer_planets_sanctuary`, `terrestrial_launch_center`, `medieval_hamlet`, `deep_space_observatory` | `outer_planets_sanctuary` |
| **AET-061** Folha dobrada em quatro | `medieval_hamlet`, `submerged_atlantis_district`, `outer_planets_sanctuary`, `crashed_submarine`, `research_vessel_wreck` | `legado convergencia` |

### Ascension Directorate (ASC)

| Documento | Onde achar | Próxima pista |
|---|---|---|
| **ASC-001** Carta de abertura | `industrial_bunker`, `abandoned_modern_city`, `abandoned_data_center`, `field_lab` | `industrial_bunker` e `abandoned_data_center` |
| **ASC-013** Incidente 3: resumo | `industrial_bunker`, `abandoned_data_center`, `abandoned_modern_city`, `deep_space_observatory` | HEL-033 e o End |
| **ASC-020** Ata da reunião sem ata | `industrial_bunker`, `abandoned_data_center`, `abandoned_modern_city`, `lunar_emergency_bunker` | HEL-017, ABY-022, AET-018 e NEX-024 |
| **ASC-027** Comunicado geral | `abandoned_modern_city`, `residential_suburb`, `metro_station_ruin`, `rail_depot`, `abandoned_hospital` | cidades; ATL-027 |
| **ASC-034** Lista das oito assinaturas | `industrial_bunker`, `lunar_emergency_bunker`, `deep_space_observatory`, `abandoned_data_center` | os sete documentos de número 061 |
| **ASC-040** Para quem abrir a porta | `industrial_bunker`, `abandoned_modern_city`, `abandoned_data_center`, `deep_space_observatory` | `legado convergencia` |

## 3. Perdi uma pista. E agora?

1. **Leia pelo código.** Em um computador do CC: Tweaked, digite `legado arquivo GEN-012`. Vale para os 49 documentos, mesmo os que você nunca achou.
2. **Procure em outro lugar.** Todo documento está em pelo menos duas estruturas. Com o Lootr, cada jogador abre a própria versão da arca.
3. **Copie a primeira pista.** Livro com pena no cortador de pedra faz a cópia de IND-004, HEL-011, ABY-008, GEN-012, ATL-019, NEX-007, AET-003 e ASC-001. A cópia conta nas quests.
4. **Siga por outro ramo.** Onde a quest diz "basta uma", o livro, a visita ou a leitura no terminal servem.

As estruturas em órbita são só um atalho: tudo o que está nelas também aparece em outro lugar e no terminal.

## 4. Terminais

O programa já vem em qualquer computador do CC: Tweaked. Não usa internet, modem nem combustível.

| Comando | O que faz |
|---|---|
| `legado` | Abre o menu |
| `legado arquivo` | Lista o que aquele computador já leu |
| `legado arquivo CÓDIGO` | Abre um documento |
| `legado telemetria` | Mostra os últimos dias (simulação da história, com aviso na tela) e, à parte, dados reais do computador |
| `legado caixapreta` | Ouve os gravadores; um deles tem uma pergunta curta |
| `legado convergencia` | Recebe a frase das sete casas |

- A frase não precisa de acento. Se errar, o programa diz quantas palavras estão no lugar certo.
- A lista de lidos fica em cada computador. Outro computador começa vazio, mas abre os mesmos códigos.
- `help legado` mostra os comandos dentro do jogo.

## 5. Como mudar um texto

1. Leia as regras de escrita em `LORE.md`, seção 11.
2. Edite `tools/questbook_data/p18_documents.py`. Não mude o código de um documento já publicado: quests e livros guardados dependem dele.
3. Rode `python3 tools/questbook_data/p18_documents.py`. Ele confere tamanhos e fontes e regrava os dados do terminal e as receitas de cópia.
4. Rode os geradores de estruturas e do livro de quests, para atualizar arcas e tarefas.
5. Se mudou lugar ou pista, atualize a seção 2 deste arquivo.

| Parte | Arquivo |
|---|---|
| Documentos | `tools/questbook_data/p18_documents.py` |
| Placas e estandartes | `tools/structures_p12/identity_p18.py` |
| Sorteio nas arcas | `tools/structures_p12/loot_p18_docs.py` |
| Quests | `tools/questbook_data/p18_narrative.py` |
| Terminal | `pack/kubejs/data/computercraft/lua/rom/` |
| Cópias | `pack/kubejs/data/ascension/recipe/p18_doc_*.json` |

## 6. Limites

- **Falta testar no jogo:** placas e estandartes, livros nas arcas, tarefas de documento, cópia no cortador de pedra e o programa no computador. O Lua só foi testado fora do jogo, em um ambiente que imita o CC: Tweaked.
- **Mundos existentes:** arcas que o jogador já abriu não ganham documentos. As fechadas devem usar a tabela nova.
- **Livros já guardados** mantêm o texto antigo depois de uma edição. As quests conferem só o código, então continuam aceitando.
- **Quests manuais:** visitas, leituras no terminal e construções são confirmadas pelo jogador, sem checagem automática.
- **Telemetria antiga** é ficção. Ela não lê reatores nem redes do mundo.
