# Descoberta, economia e combate

O overlay usa os marcos `ascension:era_5` a `ascension:era_10` já concedidos pela campanha. A base consultada foi `c135a3a`, com Minecraft 1.21.1, NeoForge 21.1.269 e Java 21. As fontes operacionais foram o lock, os JARs locais, o registro de itens de `dist/p19/registry.json` e as receitas e estágios do overlay atual. A seleção de receitas abaixo vem dos JSONs dos mods instalados. O valor de cada ajuste durante uma partida cooperativa ainda depende de playtest.

## Certificação

| Comando | Marco do Chapters | Prova na mão principal para o primeiro registro |
|---|---|---|
| `/ascension_amostra ascendium` | V | `ascensioncore:raw_ascendium` |
| `/ascension_amostra abyssium` | VI | `ascensioncore:raw_abyssium` |
| `/ascension_amostra lunarium` | VII | `ascensioncore:raw_lunarium` |
| `/ascension_amostra solarite` | VIII | `ascensioncore:raw_solarite` |
| `/ascension_amostra cryonite` | VIII | `ascensioncore:raw_cryonite` |
| `/ascension_amostra voidium` | IX | `ascensioncore:raw_voidium` |
| `/ascension_amostra astralium` | IX | `ascensioncore:raw_astralium` |
| `/ascension_amostra ascension` | X | `ascension:ascension_core` |

Cada emissão custa um Fragmento de Ametista. A prova inicial permanece com o jogador. A emissão lê a era efetiva do Chapters 1.8, resolve a equipe atual pelo FTB Teams 2101.1.12 e grava a descoberta nos dados persistentes da equipe. A equipe solo usa o mesmo caminho. Na criação de um grupo pelo líder solo, o FTB Teams copia os dados extras da equipe pessoal para o novo grupo. A troca para uma equipe existente usa os dados da equipe de destino.

Um membro na era correspondente pode repor a amostra perdida mesmo sem a prova anterior na mão. A certificação autoriza produzir uma amostra física reutilizável na máquina. O comércio e a logística podem movimentar amostras já emitidas entre equipes. A posse da amostra não transfere o direito de registrá-la nem dá acesso às receitas protegidas pelos estágios existentes. A verificação da posse do bruto aceita mineração, mineração automatizada e comércio. Se a automação trouxer material cedo, a equipe poderá guardá-lo até a era correspondente.

## Receitas alteradas

O script modifica receitas pelos IDs originais. A alteração confere resultado e os campos usados como ponto de inserção. Divergências na base são relatadas no log e precisam ser reconciliadas antes da integração. A quantidade, o tipo e os campos nativos de energia e fabricação foram preservados nas substituições.

Esses ajustes são exclusivos do overlay inativo. O V2 inclui no próprio Core duas alternativas de bancada para expandir fábricas. Uma liga abissal, uma carcaça de precisão, um vidro e um cobre rendem duas retortas. Uma liga de titânio do Rocketnautics, uma liga de Ascêndio, uma carcaça de precisão, um pistão e um observador rendem quatro cabeçotes. As duas receitas originais continuam disponíveis para a oficina inicial. A receita do cabeçote aeroespacial e a mistura Create do Aço Lunar só carregam se o item de liga de titânio estiver registrado.

| Receita | Mudança e custo incremental | Acesso e efeitos |
|---|---|---|
| `mekanism:atomic_disassembler` | 2 Ascendium Alloy no lugar de 1 liga infundida e 1 espaço vazio | V. Mantém o tablet energético, a liga atômica e a obsidiana refinada. O tipo `mekanism:mek_data` conserva a lógica de carga. |
| `mekanism:digital_miner` | Troca 1 de 2 ligas atômicas por 1 Ascendium Alloy | V. Robit, sorters e núcleos de teleporte continuam necessários. Mineração manual e outras rotas independentes seguem disponíveis. |
| `mekanism:mekasuit_helmet`, `mekanism:mekasuit_bodyarmor`, `mekanism:mekasuit_pants`, `mekanism:mekasuit_boots` | 2 Interplanetary Alloy substituem 2 chapas HDPE por peça, 8 ligas no conjunto | VIII. Cada peça mantém equipamento Netherite, polônio, circuito e célula. Trajes Ad Astra têm a própria rota. |
| `mekanism:meka_tool` | 1 Astral Alloy substitui 1 circuito Ultimate | Acesso material na IX com a restrição original da VIII preservada. A ferramenta ainda exige Atomic Disassembler, polônio e célula. |
| `powah:energizing/nitro_crystal` | 1 Solar Alloy entra como quinto ingrediente do Orb por lote de 16 cristais | VIII. Mantém 20 MFE, a Nether Star, 2 blocos de redstone e 1 bloco Blazing. Compactação permanece reversível. O cultivo de Nitro requer cristais para a primeira infusão das sementes. |
| `megacells:cells/cell_component_256m` | 1 Quantum Alloy e 1 Cryogenic Alloy substituem 2 Matter Balls | IX. Preserva os três componentes de 64M, o processador e o vidro. A mudança chega a células e armazenamento de crafting de 256M pelo componente comum. |
| `draconicevolution:tools/draconic_staff` | 1 Astral Alloy substitui 1 lingote de dracônio desperto | IX. Preserva ferramentas dracônicas, núcleo e 256 MFE no processo de fusão. |
| `draconicevolution:tools/chaotic_bow` | 1 Quantum Alloy substitui 1 lingote de dracônio desperto | X pelo marco existente. Preserva arco Draconic, núcleos caóticos e 128 MFE. |
| `ascensioncore:infinity_batch` | Alternativa de 4 Infinity Ingots, com 4 lingotes de nêutrons, 2 Crystal Matrix, 2 Ascension Alloy e Núcleo da Ascensão reutilizável | X, após a rota de liga final. A receita existente de 8 lingotes com Infinity Catalyst continua válida. O Núcleo da Ascensão não exige a Star, a liga final nem um Infinity Ingot. |

### Sistemas preservados e riscos de integração

| Sistema | IDs e dependências inspecionados | Decisão |
|---|---|---|
| Primeiros foguetes e sobrevivência | `ad_astra:nasa_workbench`, `tier_1_rocket`, `space_suit`, `oxygen_loader`, `fuel_refinery` | A campanha já ensina viagem com materiais da Terra. As receitas permanecem disponíveis sem Lunarium. |
| Energia nuclear e química | `mekanismgenerators:fission_reactor_casing`, `fusion_reactor_controller`, `turbine_casing`, `mekanism:supercharged_coil`, `pellet_antimatter`, `module_gravitational_modulating_unit` | Preserva fissão, fusão e primeira antimateria. A Matriz Cósmica mantém as rotas Mekanism e Oritech existentes. |
| Powah e armazenamento | `powah:crystal_niotic`, `thermo_generator_blazing`, `reactor_nitro`, `energy_cell_nitro`, `ae2:controller`, `drive`, `crafting_unit`, `megacells:cell_component_64m`, `item_storage_cell_256m`, `256m_crafting_storage` | Energia básica, rede e autocrafting ficam acessíveis cedo. Intervenção só nas dependências do Nitro e 256M. |
| Draconic e Re:Avaritia | `draconicevolution:wyvern_core`, `awakened_core`, `chaotic_core`, `energy_core`, `chaotic_energy_core`, `avaritia:extreme_crafting_table`, `neutron_ingot`, `infinity_catalyst`, `infinity_helmet`, `ascension:ascension_core_chaotic`, `ascension:ascension_core_infinity` | Preserva o marco anterior, a progressão de fusão e a rota da mesa extrema. As novas ligas entram em equipamentos específicos e na rota extra de lingotes. |
| ProjectE | `projecte:philosophers_stone`, `transmutation_table`, `transmutation_tablet`, `collector_mk1`, `condenser_mk2`, `dark_matter`, `red_matter`, `watch_of_flowing_time`, `tome` | Preserva as eras e os materiais comuns da whitelist. O bloqueio existente do Tome continua. Manter o limite já adotado de aceleração até medir o custo real das máquinas da Fase 20. |
| Extração e produção de raros | `quarryplus:quarry`, `adv_quarry`, `rftoolsbuilder:builder`, `shape_card_quarry`, `industrialforegoing:laser_drill`, `ore_laser_base`, `infinity_drill`, `infinity_saw`, `infinity_hammer` | Permite obter bruto cedo por uma máquina compatível. O primeiro refino precisa de uma amostra certificada. Não há entrada nova de laser, abelha ou semente para os sete materiais no overlay. |
| Equipamentos e magia | `justdirethings:celestigem`, `eclipsealloy_ingot`, `time_wand`, `template_eclipsealloy`, capítulos de Silent Gear, Apotheosis e Mahou Tsukai | Conserva desbloqueios e custos atuais. Empilhamento de atributos, encantamentos e mineração em área dependem de ensaio no cliente. |

Os JARs da base têm receitas de Nitro por descompactação e agricultura. A primeira é reversível e a segunda depende de cristais para criar as sementes. As onze substituições mantêm os IDs de entrada originais em JEI, quando o serializer nativo é exibido pela integração instalada. Ao atualizar para 0.9.1, verificar se caixas, barris, máquinas recuperáveis, recompensas e variantes novas oferecem esses resultados antes da era planejada. Achados desse tipo devem ser tratados no overlay ou em coordenação com o responsável da 0.9.1.

## EMC e Replication

O perfil 0.9.0 usa o mapper `Custom-EMC-Mapper` e mantém o `Crafting-Mapper` desligado. O patcher `protect_projecte.py <perfil> <jar>` aplica EMC 0 explicitamente aos itens modelados no JAR, inclusive blocos em forma de item, e aos onze resultados alterados mais Infinity Ingot. As outras entradas do arquivo são preservadas. A configuração base `usePregenerated = false` faz o servidor calcular os valores da configuração aplicada. Executar o patcher no servidor isolado antes do primeiro boot com o overlay.

Para Replication 1.2.8, as tags do overlay classificam os itens do namespace e as mesmas saídas nas tags `replication:skip_calculation`, `replication:cant_be_scanned` e `replication:cant_be_disintegrated`. Os nomes e o ponto de leitura foram verificados no JAR. A primeira tag bloqueia o cálculo recursivo. As outras protegem as entradas de identificação e desintegração. O Core não fornece atribuições diretas de matéria em `replication:matter_value`. Confirmar no perfil isolado as interfaces de reconhecimento, replicação e transmutação. Em cópia de save, checar padrões já registrados para os resultados externos antes da atualização.

A certificação precede a automação da refinaria. A amostra é catalítica, não vira matéria nem substitui a entrada mineral. Recompensas próprias, blocos compactados, peças, armas e acessórios participam das mesmas proteções do namespace.

## Combate opcional

O datapack `boss-rewards` é adicional e vem separado do overlay. Instalar no diretório `datapacks` de um mundo descartável para habilitar dois modificadores NeoForge. `replace: false` mantém os modificadores que o pacote já usa. Os alvos foram verificados em `loot_table/entities` de Minecraft 1.21.1 e Cataclysm 3.33.

| Chefe | Condição | Recompensa do encontro |
|---|---|---|
| Wither | Morte creditada a um jogador | 1 `ascensioncore:ancestral_shard` |
| Ignis | Morte creditada a um jogador | 3 `ascensioncore:ancestral_shard` |

O drop fica disponível para divisão no grupo. Chefes repetíveis evitam prêmio único irrecuperável. A Star tem rota industrial que dispensa esses fragmentos. O modelo Wither no Hostile Neural Networks 6.6.0 produz apenas Nether Star e não recebe o loot adicional. Dragon, Twilight Forest, Aether, Mowzie's Mobs, Ice and Fire e Chaos Guardian conservam atributos e recompensas originais. Ajustes de vida ou dano exigiriam evidência de combate real com o equipamento atual do pacote.

## Verificação

- O grafo estático do V2 alcança refinaria, montadora e primeiro rotor na Era V, Fabricador na IX e Estrela com a amostra da Era X. Para uma primeira Estrela pelos lotes-base, o cálculo usa 3.052.800 FE e pelo menos um bruto de cada minério, com dois brutos de Vóidio. Esse total inclui os oito domínios e a liga final. Infraestrutura, viagens, geração de energia e equipamento ficam fora da soma.
- `node --test phase20-integration/tests/progression.test.cjs` verifica permissões da certificação, custos, escopo de equipe, reemissão, inventário cheio e tags do Replication com APIs simuladas.
- Antes de integrar, confirmar no mundo de teste a emissão pelo jogador sem permissões administrativas, outra equipe com a mesma era, reemissão após reinício, tentativa sem ametista e primeira certificação da Era X.
- Comparar os 11 IDs substituídos no RecipeManager e no JEI. Fabricar um item do Mekanism que use `mekanism:mek_data`, energizar Nitro no Orb e abrir uma receita de fusão Draconic em perfil isolado.
- Testar a geração do loot do Wither e do Ignis com atribuição de jogador e sem atribuição. Verificar presença das recompensas nativas e dos modificadores de exploração que já existiam.
- Verificar EMC 0 no próprio jogo e testar scanner e blueprint do Replication. Para o primeiro bloco de minério, comparar refino sem amostra, refino após certificação e automação. Em versão consolidada, repetir contra os barris e as recompensas reais da 0.9.1.
