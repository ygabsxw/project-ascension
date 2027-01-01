# Project Ascension — Fase 20: Ascension Core, Materials & Endgame Progression

**Revisão de isolamento — 31/12/2026. Documento de execução para o Codex do Gabriel.** Consolida materiais, ligas, equipamentos, receitas, máquinas, automação e combate. Cauê está conduzindo a atualização 0.9.1, em branches de desenvolvimento distintas, com construções e terreno, máquinas/loot e progressão, desempenho, memória, interface, mapa e integração multiplayer/saves. A fase 20 do Gabriel é um trabalho independente; não confundir a atualização 0.9.1 com a atualização 0.9.1. Esta fase será executada em paralelo, em módulo isolado, sem depender da conclusão da 0.9.1. Não é código implementado.

## 1. Objetivo e limites

Desenvolver um mod próprio do Project Ascension, chamado provisoriamente **Ascension Core**, para Minecraft 1.21.1, NeoForge e Java 21. Sua função é dar identidade própria ao modpack, integrar os mods instalados e criar uma progressão industrial e de exploração comparável em espírito à de grandes modpacks como ATM, sem copiar seus itens, texturas, receitas ou marca.

O jogador deve começar com ferramentas comuns, construir indústrias, explorar oceanos, visitar planetas, descobrir recursos raros, automatizar a produção e fabricar equipamentos muito poderosos e um objetivo final. A dificuldade vem de engenharia, exploração e domínio de sistemas, não de quantidades absurdas de itens, espera artificial ou obrigatoriedade de dominar todos os mods.

Diretrizes inegociáveis:
- Manter as dez eras, rotas tecnológicas alternativas, liberdade de construção, exploração, genética, magia e multiplayer. Sem GregTech.
- Não bloquear os primeiros veículos, submarinos, foguetes, trajes de sobrevivência, energia, armazenamento, decoração, Ultimine, máquinas básicas ou progressão vanilla atrás de materiais encontrados nos próprios destinos.
- Criar minérios e ligas com funções distintas. Minérios representam exploração; ligas representam industrialização. Não criar intermediários sem utilidade.
- Manter os equipamentos OP interessantes. Aumentar o custo ou deslocar seu acesso de maneira seletiva, não destruir suas funcionalidades.
- **Não criar novos bosses, entidades, IA, modelos de chefes, variantes inéditas de bosses ou dimensões inteiramente novas nesta fase.** É permitido revisar seletivamente bosses existentes e suas recompensas, conforme seção 11. Qualquer addon novo de asteroides, alteração de dimensões ou geração de asteroides como terreno fica adiado até a integração coordenada com a atualização 0.9.1.
- Não introduzir sistemas completos de energia, armazenamento, magia, física veicular ou geração mundial paralelos aos mods existentes.
- Petróleo, pesquisas científicas e narrativa da fase 18 continuam opcionais. A montagem de uma base e o avanço normal pelas eras não devem depender da construção de todos os multiblocos, visita a todas as dimensões ou combate a todos os bosses.
- Não modificar servidor em produção, fazer commits, pushes, merges ou deploys sem autorização. Preservar mundos em uso. Objetivo de hardware: clientes com 16 GB RAM e servidor cooperativo pequeno, inicialmente dois jogadores.

## 1.1. Fronteira de trabalho obrigatória — evitar conflitos com o Claude

**Esta seção prevalece sobre qualquer outra instrução do documento.** Cauê e seu Claude estão preparando a atualização 0.9.1; não são responsáveis pela fase 19 neste momento. As quatro frentes de construção, loot/progressão, desempenho e apresentação, bem como a integração e os problemas já em investigação, ficam sob responsabilidade deles. Separar branches não resolve conflitos de dados/registry, receitas, worldgen, loot, quests ou dependências. A fase 20 deve ser portável e isolada; não antecipar alterações compartilhadas nem presumir que uma integração Git sem conflitos textuais seja segura.

| Pode implementar agora (Codex) | Fora do escopo / responsabilidade do Claude ou integração futura |
|---|---|
| Módulo NeoForge próprio, com Gradle e fontes autônomas, namespace de registros novos não ocupado, itens, minérios, lingotes/cristais, ligas e componentes | Cidades, parques, laboratórios, instalações terrestres/marítimas/espaciais, estradas, ferrovias, regiões, interiores, arquitetura e todos os modelos de construções |
| Texturas originais dos itens, minérios, blocos de armazenamento e componentes funcionais necessários às máquinas próprias | Blocos decorativos arquitetônicos, schematics, projetos de base e veículos, visualizador, templates NBT, geradores, metadados, catálogos e ferramentas de construção |
| Feições exclusivamente minerais em recursos novos do namespace próprio, que não alterem worldgen preexistente, somente após confirmar pontos seguros de inserção em biomas/dimensões já existentes; testar isoladamente | Biome/structure overrides, jigsaw pools, structure sets, processors, estruturas, loot de estruturas, geração de terreno/asteroides, novos addons e alterações de dimensões |
| Equipamentos, acessórios, máquinas/multiblocos próprios como mecânicas (receitas, componentes, lógica e layout técnico independente) | Pré-construções, schematics ou inclusão de máquinas em mapas/estruturas; modificações nos mecanismos de veículos |
| Receitas próprias que produzem novos IDs; implementar receitas OP, upgrades, integrações de EMC, estágios e bosses existentes em overlay de fase 20 desativado no pack principal, com testes em perfil isolado | Aplicar overrides no pack principal enquanto o Claude trabalha; alterar scripts comuns, configs globais, loot comum, recipes existentes, IDs/estágios/quest groups atuais |
| Capítulos próprios de quests e assets de tradução, ID reservado/verificado e arquivos independentes; preparar integração posterior | Editar livro existente, capítulo compartilhado, chapter_groups, recompensas antigas, Atlas, narrativa ou revisões da fase 18 |
| Documentação exclusiva, relatório de compatibilidade, JAR próprio e pacote de integração a ser aplicado posteriormente | Editar PROGRESS.md, ROADMAP.md, MODLIST.md, catálogo/lock, build principal, manifest, release, scripts de empacotamento ou documentação compartilhada sem coordenação |

Protocolo de execução:
1. Confirmar o commit-base e o working tree. Ler arquivos compartilhados somente para entender interfaces. Não descartar, formatar, renomear, regenerar ou sobrescrever arquivos existentes das outras fases. Não procurar corrigir problemas fora do escopo. Não fazer merge/rebase/commit/push automaticamente.
2. Criar um diretório novo e exclusivo para a fase 20 (ex.: módulo autônomo `ascension-core/` se livre, e `phase20-integration/` ou equivalente; adaptar ao repositório sem colidir). Não editar build raiz/subprojetos existentes para ativar o módulo; preparar instruções/patch separado se necessário. Inventariar quais caminhos o Codex controla e registrar os IDs e namespaces em `FASE20_CONTRACT.md` dentro da área exclusiva. Não registrar novamente IDs usados pelo KubeJS/Claude.
3. Separar o núcleo do pacote opcional de integração. Novos arquivos exclusivos podem conter receitas, tags e loot dos próprios minérios; receitas substitutas de mods, configurações de bosses, mappers de EMC, gates de eras, alterações do catálogo/lock e ligação de capítulos ficam em arquivos/patches independentes NÃO ativados no perfil principal. Preparar implementação real e testar em cópia local descartável do pack; não editar arquivos compartilhados no working tree. Não apenas listar sugestões.
4. Feições minerais podem ser implementadas e testadas somente em recursos aditivos independentes e em dimensões já verificadas, sem modificar geradores, listas compartilhadas de features, definições de biomas ou outros arquivos da atualização 0.9.1. Se a inserção exigir mudança compartilhada, desenvolver recursos próprios e deixar conexão pendente para integração. Não gerar novos asteroides nesta etapa. Não introduzir addon novo para resolver ausência de asteroides.
5. Manter `PROGRESS_F20_GPT.md` e `FASE20_INTEGRATION.md` (ou nome equivalente dentro da área exclusiva): lista de arquivos novos, IDs, impactos semânticos, receitas substituídas propostas, configurações, patches de ativação, dependências e testes ainda pendentes. Não editar documentação comum. Se Cauê mudar base/interface, não incorporar essas alterações sozinho.
6. Validar a diferença de arquivos contra a base e garantir ausência de mudanças em qualquer caminho preexistente sob responsabilidade externa ou global. Registrar eventual necessidade de alteração em patch de integração separado. Testar build, JAR e conteúdo num perfil de desenvolvimento isolado; nenhum deploy no servidor real.
7. Entrega agora = artefatos autônomos, testes locais, integração pronta porém não aplicada na distribuição principal. Após a atualização 0.9.1 estar integrada e Cauê liberar a base, os humanos revisam os dois conjuntos de alterações juntos, verificam IDs, receitas, loot, estágios, worldgen, perfis e dependências e autorizam a integração. Não prometer zero conflito sem essa validação conjunta. Não marcar a integração global concluída prematuramente.

## 1.2. Contrato de não interferência específico para a atualização 0.9.1 do Cauê

### Snapshot informado pelo Gabriel — referência, não auditoria independente do Git

- Main informada em `c135a3a`; as branches mais recentes da 0.9.1 estão adiante e ainda dependem de integração. O resumo veio de referências locais, portanto pode estar desatualizado. Confirmar apenas por leitura do estado real; não assumir que `c135a3a` continua HEAD.
- Construções: laboratório de campo modularizado, bunker mobiliado/corrigido, hospital com ruas/lotes/patamares, subúrbio com geração parcial. Usina nuclear, colisões com covis e cemitérios e testes em inclinação ainda pendentes.
- Máquinas/loot/progressão: equipamentos por sala, barris temáticos por etapa, 1.336 quests preservadas no teste. Relatados 60 barris Alex’s Caves vazios, problemas de acesso/sobreposição (incluindo nove de 99 casos terrestres e uma colônia lunar, conforme relatório fornecido).
- Desempenho: branches modificam JEI, pinturas, carregamento e investigam RAM. Core registrou 33,6 FPS médios perto do farol versus 16,7 na referência visual; processo ~13,3 GiB e pausas longas. São medições de contexto específico fornecidas pelo usuário, não benchmark universal.
- Apresentação: migração Xaero → JourneyMap, interface, menu inicial/telas de carregamento, shaders opcionais.
- Multiplayer/saves: Packet Fixer removeu erro de tamanho observado; desconexão em carregamento de terreno ainda não solucionada; timeout é hipótese. Integração relatou inicialização/receitas/quests, parada/reabertura e preservação de 437 chunks comparados. Não tratar a 0.9.1 como já publicada ou aprovada.

### Matriz de colisão e decisão

| Frente 0.9.1 | Risco de interferência da fase 20 | Obrigação da fase 20 isolada |
|---|---|---|
| Construções e terreno | Minério novo ou feature aditiva pode alterar ordem de geração, sobrepor rocha/estrutura ou influenciar colisões | Não modificar definições, ordem de features, seeds, salt, geradores, jigsaw, NBT, tags globais de worldgen ou testes de Cauê. Desenvolver apenas feições minerais próprias DESATIVADAS na 0.9.1/distribuição; testar no ambiente isolado. Não criar asteroides. |
| Equipamentos de salas e loot por era | Novas receitas OP/gates podem tornar recompensa de barril cedo demais, inacessível ou mudar o valor de máquinas recuperáveis. Tier/loot de boss e EMC também afetam economia | Não alterar nenhum loot existente, barril, tabelas de terceiros, item nativo, receitas ativas, estágios ou recompensas da 0.9.1. Receitas de itens próprios podem ser implementadas. Overrides de receitas OP/loot de boss/EMC/progressão devem permanecer em overlay separado, testado localmente e não ativado. Catalogar dependências dos IDs impactados para reconciliação pós-0.9.1. |
| Quests e barris | Novos IDs/grupos/condições podem duplicar objetivos ou invalidar as 1.336 quests atuais e os desbloqueios | Não editar quests existentes ou arquivos de grupos; preparar capítulos novos isolados, com IDs exclusivos. Não corrigir os 60 barris ou a acessibilidade do mapa por conta própria. |
| RAM, JEI, carregamento, rendering | Centenas de registros, receitas, modelos, eventos, redes e máquinas podem ampliar memória, tempo de login ou MSPT mesmo sem editar o mesmo código | Não editar configurações de memória/JVM, mixins, mods de otimização, listas de pinturas, renderização ou patches JEI do Cauê. Medir custo incremental do próprio JAR em perfil isolado, mesma base e cenário, sem redefinir benchmark oficial. Manter implementações leves, sem varreduras/ticking massivo, sem texturas infladas, sem carregamento de chunks não necessário. |
| JourneyMap, HUD, menu e shaders | Novas telas, overlays, keybinds ou dependência específica de Xaero podem quebrar a UI e a migração | Não editar menus, mapas, shaderpacks, opções ou overlays globais; não depender de Xaero ou JourneyMap para prospecção. GUI própria de máquina/tooltips e keybinds exclusivamente locais, apenas se necessários e sem sobrepor controles comuns. |
| Multiplayer, Packet Fixer e saves | JAR/registries/datapacks diferentes podem ampliar sincronização de dados, afetar login, exigir atualização de cliente ou dificultar rollback | Não alterar Packet Fixer, timeout, handshake, rede global, scripts de hospedagem, configurações cliente/servidor, mundo real, perfis ou manifest da 0.9.1. Usar somente cliente/servidor de teste com os mesmos arquivos; registrar compatibilidade ainda pendente com a base final. |

### Base e entrega

- O usuário informou main em `c135a3a`. Verificar `git status`, `git rev-parse HEAD` e refs locais somente para leitura; identificar a base real do desenvolvimento e caminhos/IDs já ocupados. Não fazer checkout de branches do Cauê, reset, stash, fetch/merge/rebase por iniciativa própria nem regenerar o repositório principal. Se já houver alterações locais, preservar todas e usar área/worktree de desenvolvimento explícita aprovada pelo usuário. Não alegar que o commit informado foi verificado sem acesso real.
- Escrever somente arquivos novos sob diretórios exclusivos da fase 20. Patches que mencionam arquivos globais são entregáveis inativos; sem aplicar à main, à branch 0.9.1 ou à instância de produção. Fazer teste de diferença (incluindo arquivos untracked): nenhuma alteração fora das áreas autorizadas. Não modificar os relatórios de geração/integração, PROGRESS.md, lock/manifest, os perfis visual/core/fallback ou a pasta de config compartilhada.
- Não exigir a conclusão da 0.9.1 para produzir o JAR, liga, item, equipamento ou máquina independente. Porém, ativação de receitas/gates, drops, geração de minérios em distribuição real, registro do JAR no pack e inclusão de quests devem aguardar uma base 0.9.1 consolidada e autorização. Isso vale mesmo se os arquivos não tiverem conflito textual.
- Testes pequenos e representativos de regressão no perfil próprio (quando disponíveis): boot/JEI, memória real do processo e carregamento, funcionamento de receitas, cliente/servidor dedicados, ida/volta de dimensões se aplicável, salvamento e reinício. Comparar mesma base com/sem novo JAR. Evitar testes extensos das construções e experimentos repetitivos; não resolver os bugs da 0.9.1 nesta frente.
- Depois da 0.9.1, revisar a mudança de recipes/gates contra máquinas realmente presentes em loot/salas, recompensas de quests e estágios existentes; preservar integridade e acesso a mundos antigos (sem retrogen automático), medir impacto incremental em RAM/JEI/tempo de conexão; checar o novo sistema de mapas e modpack cliente/servidor. Repetir os testes críticos da 0.9.1 somente se a integração os afetar. Se uma receita nova quebrar loot/progressão antiga, adaptar a receita/gate da fase 20, não reescrever as construções do Cauê.

## 2. Fontes, auditoria inicial e estado real

Antes da implementação, ler AGENTS.md, README.md, PROGRESS.md, ROADMAP.md, EXPANSION.md, GAME_DESIGN.md, PROGRESSION.md, BALANCING.md, MODLIST.md, COMPATIBILITY.md, RECIPES.md, QUESTS.md, STRUCTURES.md, EXPLORATION.md, MULTIPLAYER.md, PERFORMANCE.md e fases 17–19, quando existentes. Localizar equivalentes e verificar working tree. Não considerar a atualização 0.9.1 nem fases anteriores concluídas apenas pela documentação. Ler o status e relatórios da 0.9.1 exclusivamente para identificar interfaces e riscos, sem assumir sua manutenção.

A lista fornecida pelo usuário, `lista-de-mods(3).md`, descreve Project Ascension 0.9.0 / fase 17, Minecraft 1.21.1, NeoForge 21.1.269, Java 21, 375 JARs externos no lock e hotfix Packet Fixer. É uma referência histórica, não a comprovação do estado atual da instalação. A fonte operacional é o catálogo/lock, registros, configurações, receitas finais carregadas, perfis e datapacks do repositório atual.

### Ecossistema identificado nessa lista

| Domínio | Mods confirmados na lista (não implica integração validada) |
|---|---|
| Industrial | Create e addons, Mekanism/Generators/Tools/More Machine/More Mekanism Processing, Modern/Extended Industrialization, Immersive Engineering, Oritech, Ender IO, Industrial Foregoing/Souls, Actually Additions, PneumaticCraft, Productive Metalworks |
| Máquinas personalizadas | Modular Machinery Reborn 3.0.27; KubeJS, KubeJS Create, KubeJS Mekanism |
| Equipamentos | Silent Gear, Apotheosis e módulos Apothic, Just Dire Things, Curios, Artifacts, Relics, Mahou Tsukai, Mekanism Tools, Draconic Evolution, Re:Avaritia |
| Espaço e transporte | Ad Astra 1.16.26, Ad Astra: Planets 1.0.0, Giselle Addon, Ad Astranautics 0.2.1-beta, Create Cosmonautics, Cosmonautics: Warp Drive, Sable, Aeronautics, Deep Seas, Flight Control e Propulsion |
| Automação de recursos | Productive Bees, Modular Bees, Mystical Agriculture/Agradditions, Replication, ProjectE, Occultism, QuarryPlus, RFTools Builder, Industrial Foregoing, Hostile Neural Networks, FTB Ultimine |
| Energia e redes | Powah, Extreme Reactors, Advanced Generators Reforged, Flux Networks, AE2/AdvancedAE/ExtendedAE/MEGA Cells, Refined Storage e addons, CC: Tweaked/Advanced Peripherals, LaserIO, XNet |
| Magia e exploração | Ars Nouveau/addons, Botania Revived, Occultism, Neo Vitae, Iron's Spells, Forbidden and Arcanus, Nature's Aura, Jurassic Reborn, Twilight Forest, Aether/Deep Aether, Cataclysm, Ice and Fire CE, Mowzie's Mobs, Alex's Caves/Mobs, Deeper and Darker, The Bumblezone, Undergarden |
| Progressão e controle | Chapters, FTB Quests/Teams/Chunks/Ranks, Lootr, JEI/JER, Almost Unified, Patchouli, GuideME, spark |

**Correções de interpretação:** Jupiter, Uranus e Titanium aparecem como nomes de JARs na lista, mas isso não prova a existência de planetas exploráveis ou de um minério de titânio disponibilizado por esses JARs. Confirmar dimensões, blocos, itens e tags reais. Não foi identificado na lista um addon explicitamente chamado Ad Astra: Asteroid Belt ou Galactic Legacy. Não pressupor que plataformas espaciais NBT sejam asteroides naturais.

Inventariar: materiais vanilla e modded já existentes, namespace e todos os IDs próprios atuais; fontes de cada recurso, dimensões acessíveis, afinidades de ferramentas, receitas atuais, itens OP, pré-requisitos das eras, EMC, loot de estruturas, produção automatizada, máquinas e dependências. Criar `MATERIAL_AUDIT.md` na área exclusiva da fase 20 com evidências e decisão (reutilizar, integrar, criar, substituir proposta ou bloquear). Em seguida implementar: não terminar apenas com auditoria. Não usar URLs de mods ou documentação antigas como garantia de compatibilidade.

## 3. Sete materiais naturais exclusivos

| Material | Era de acesso pretendida | Fonte/localização proposta | Identidade visual original | Função distinta |
|---|---|---|---|---|
| Ascendium | V — Digital | Profundezas do Overworld | Turquesa metálico em rocha escura | Primeira tecnologia de materiais exóticos, ferramentas além da Netherite, automação e máquinas avançadas |
| Abyssium | VI — Nuclear | Rochas sob o leito de oceanos profundos/abismos | Azul marinho e detalhes azul-claro | Contenção, equipamentos aquáticos e ligas de casco resistentes |
| Lunarium | VII — Espacial | Lua, na rocha lunar efetivamente registrada | Prata/lavanda | Metalurgia aeroespacial, equipamentos espaciais melhorados, componentes de foguetes posteriores |
| Solarite | VIII — Interplanetária | Planeta quente acessível, de preferência superfície rochosa apropriada | Laranja/dourado | Materiais refratários, reatores de alto desempenho, energia e propulsão avançada |
| Cryonite | VIII — Interplanetária | Planeta ou lua fria acessível | Ciano/branco cristalino | Cristais, refrigeração, supercondutividade e processamento energético/digital |
| Voidium | IX — Cósmica | End, preferencialmente ilhas exteriores, sem alterar progressão vanilla | Preto/roxo | Manipulação dimensional, armazenamento extremo, alquimia avançada e catalisadores |
| Astralium | IX — Cósmica | Asteroides naturais ou corpos rochosos espaciais acessíveis | Azul-índigo/cósmico com pontos minerais luminosos | Tecnologia cósmica, equipamento avançado e finalização do objetivo de endgame |

A tabela é design, não resultado de testes. Nomes/paletas são propostas do projeto. Propriedades térmicas, resistência à pressão, radiação, gravidade e oxigênio são efeitos reais somente quando implementados e comprovados na mecânica do mod correspondente. Não prometer proteção funcional por um tooltip.

Não adicionar um minério novo para cada planeta: Ad Astra e seus addons já podem fornecer recursos variados. Usar também os materiais nativos desses mods. Para cada material exclusivo, identificar pelo menos duas aplicações úteis, uma rota de processamento e uma forma de obtenção posterior renovável ou escalável quando apropriado.

### 3.1 Geração por ambiente e prospecção

| Material | Raridade qualitativa | Ferramenta mínima conceitual | Prospecção e fonte |
|---|---|---|---|
| Ascendium | Muito raro | Netherite ou equivalente | Deepslate/rochas subterrâneas adequadas; pistas iniciais e pequenos depósitos |
| Abyssium | Raro e regional | Ascendium ou equivalente | Leito profundo e rocha submarina, depósitos localizados; mapas/relatórios oceanográficos |
| Lunarium | Raro e regional | Ascendium ou equivalente | Veios distribuídos em regiões lunares acessíveis |
| Solarite | Muito raro | Lunarium ou equivalente | Rochas de ambiente quente e amostras de prospecção |
| Cryonite | Muito raro | Lunarium ou equivalente | Regiões frias com rocha/gelo adequado; cristal em vez de lingote por padrão |
| Voidium | Extremamente raro | Material interplanetário ou equivalente | Ilhas exteriores do End, sem prender acesso ao End ou primeiro dragão |
| Astralium | Extremamente raro | Material interplanetário ou equivalente | Núcleos/de depósitos cósmicos em asteroides, com radar/mapas se houver suporte |

Definir dimensões, host blocks, biome tags, altura real, frequência, tamanho de veios e exposição ao ar/água após auditoria. Não usar profundidade fixa inválida em uma dimensão. Não gerar minérios em qualquer planeta só para simplificar. Usar tags explícitas de blocos válidos e evitar substituir estruturas NBT.

A descoberta inicial deve ser memorável, mas sem exigir horas de mineração aleatória. Alvo de design: uma expedição planejada deve render amostras suficientes para começar o processamento; a primeira peça de equipamento pode exigir mais de uma expedição ou automação inicial. Não exigir coordenadas fixas, caça a um único veio ou dependência de RNG sem alternativa. Integrar mapas/pistas/compassos existentes e uma quest de prospecção por material, com descrição de dimensão, ambiente e obtenção. Evitar scanners que gerem chunks em massa.

### 3.2 Asteroides e planetas (auditoria e minérios independentes; não criar terreno)

1. Verificar ID real e acesso normal a Lua, Marte, planetas quentes/frios, órbitas, asteroides e corpos do sistema exterior. Atenção: Júpiter e outros gigantes gasosos podem não ter superfície explorável. Não inventar IDs.
2. Avaliar geração existente de asteroides nas dimensões espaciais. Estrutura de mineração estática não comprova terreno natural.
3. Se asteroides naturais já existirem e forem acessíveis, avaliar colocação de Astralium somente como feição mineral aditiva própria, sem editar os asteroides ou seu gerador. Não criar novos asteroides, corpos, estruturas, dimensões ou estações neste momento.
4. Se necessário, documentar como candidatos futuros Ad Astra: Asteroid Belt ou Ad Astra: Galactic Legacy, com requisitos de compatibilidade; não instalar ou alterar lock/configurações agora. A escolha e a ativação de um addon pertencem à integração posterior com a atualização 0.9.1.
5. Não alterar a física, a navegação ou a lógica de viagens dos mods; validar acessibilidade via rota já suportada de foguete/nave, em ambiente de testes. Registrar limitações.
6. Se não houver asteroides adequados, testar como alternativa uma feição mineral rara em rocha de corpo espacial já acessível, sem modificar terreno, biomas ou estruturas. Se não houver fonte segura mesmo assim, manter o registro, as ligas e as receitas do Astralium, usar amostra exclusivamente no perfil de desenvolvimento e marcar a obtenção survival como pendente de integração. Não inserir minério em loot de estruturas, não liberar material gratuitamente no perfil principal e não fingir progressão validada.
7. Deixar o plano de mineração espacial e todas as estruturas de prospecção para coordenação futura com o Claude. O restante do mod não deve parar por isso.

## 4. Doze ligas artificiais

As duas primeiras são candidatas à reutilização de materiais preexistentes. Se houver aço reforçado, liga aeroespacial/titânio-alumínio ou equivalente real, integrar o material por tags/receitas em vez de duplicá-lo. Portanto, são doze **funções de liga**, com doze nomes propostos; número efetivamente registrado pode ser menor por deduplicação justificável.

| # | Liga | Era | Composição conceitual (não é receita final) | Aplicações principais | Paleta |
|---:|---|---|---|---|---|
| 1 | Reinforced Steel | III — Mecânica | Aço + carbono | Estruturas e componentes mecânicos reforçados, indústria intermediária | Cinza grafite |
| 2 | Aerospace Alloy | IV — Elétrica | Titânio/alumínio/aço ou metais equivalentes realmente disponíveis | Veículos avançados, motores, primeira base aeroespacial sem material lunar | Prata fosca |
| 3 | Ascendium Alloy | V — Digital | Ascendium + Netherite ou intermediário industrial equivalente | Atomic Disassembler, Digital Miner e ferramentas avançadas | Verde-turquesa |
| 4 | Abyssal Alloy | VI — Nuclear | Abyssium + Ascendium/Ascendium Alloy | Contenção e equipamentos subaquáticos avançados, casco, indústria | Azul profundo |
| 5 | Lunasteel | VII — Espacial | Lunarium + titânio ou equivalente | Trajes e foguetes melhorados, sistemas espaciais posteriores ao primeiro pouso | Prata-lavanda |
| 6 | Solar Alloy | VIII — Interplanetária | Solarite + Lunarium/material refratário | Reatores de alto tier, Powah Nitro, propulsores e energia | Bronze-laranja |
| 7 | Cryogenic Alloy | VIII — Interplanetária | Cryonite + metal condutor como cobre/prata, conforme registro | Supercondutores, refrigeração, acumuladores e processadores | Azul gelo |
| 8 | Interplanetary Alloy | VIII — Interplanetária | Solar Alloy + Cryogenic Alloy + Lunasteel (ou componentes equivalentes de cada ramo) | MekaSuit, equipamento interplanetário avançado | Prata e laranja |
| 9 | Void Alloy | IX — Cósmica | Voidium + Ascendium/Ascendium Alloy | Teletransporte avançado, transmutação e manipulação dimensional | Roxo escuro |
| 10 | Astral Alloy | IX — Cósmica | Astralium + Interplanetary Alloy | Meka-Tool, equipamento cósmico, Draconic avançado | Índigo/azul estelar |
| 11 | Quantum Alloy | IX — Cósmica | Voidium + Astralium + Cryonite (preferencialmente usando intermediários existentes quando útil) | Computação, armazenamento de altíssimo tier e energia cósmica | Violeta/ciano |
| 12 | Ascension Alloy | X — Ascensão | Ramos principais avançados, incluindo contribuição abissal, lunar, solar, criogênica, dimensional e astral; catalisador final industrial/energético | Equipamento supremo, Ascension Star e itens criativos selecionados | Branco-dourado iridescente |

Ascension Alloy deve efetivamente representar os sete materiais através de ligas intermediárias, mas não exigir cada liga redundante novamente se seu material já estiver representado. Exemplo de composição acíclica: Abyssal Alloy + Astral Alloy + Quantum Alloy + intermediário final (Astral Alloy já inclui a rota interplanetária, que por sua vez inclui os ramos lunar, solar e criogênico). Não exigir a própria Star/Ascension Alloy na fabricação de componentes que antecedem a Star.

### 4.1 Processo industrial e alternativas

- Reinforced Steel e Aerospace Alloy: Create aquecido, Productive Metalworks, IE, MI ou rota de metalurgia existente; verificar entradas e máquinas disponíveis na era.
- Ascendium e Abyssal: processamento e liga em Mekanism, MI, Oritech, IE, fundição ou Create quando tecnicamente aceitos.
- Lunasteel, Solar e Cryogenic: processamento de recursos espaciais e fusão/refino avançado; composição sem depender da máquina que a liga destrava.
- Interplanetary, Void, Astral e Quantum: combinação de ramos em máquinas existentes ou Montadora de Precisão/Refinaria de Materiais Exóticos, se forem realmente necessárias.
- Ascension Alloy: síntese final no Ascension Fabricator, fusão Draconic ou outra rota avançada compatível. Avaritia continua caminho próprio, sem depender circularmente de equipamento Infinity que exige a liga.
- Oferecer alternativas OR de tecnologia nas principais ligas. Não tornar MI, Mekanism, Create ou magia individualmente obrigatórios para todos os jogadores. Não forçar petróleo.
- Confirmar tipos de receita e serializers registrados da versão instalada; KubeJS Create/KubeJS Mekanism onde disponíveis, JSON de receitas e suporte de addons quando comprovado. Não fingir compatibilidade de APIs de mods.
- Definir rendimento coerente. Exemplo de partida em sistemas que aceitam ligas: duas a quatro unidades de material refinado por lote, com saída proporcional e energia/tempo conforme tier; calibrar após observar receitas reais. Evitar cadeias de compactação, reciclagem, reconstituição, fusão e transmutação que criam material líquido ou EMC infinitos.

### 4.2 Grafo conceitual das dependências

```mermaid
graph TD
  N[Netherite e industria anterior] --> A[Ascendium]
  A --> AA[Ascendium Alloy]
  AA --> AB[Abyssal Alloy]
  BY[Abyssium] --> AB
  AA --> L[Lunasteel]
  LU[Lunarium] --> L
  L --> S[Solar Alloy]
  SO[Solarite] --> S
  CR[Cryonite] --> C[Cryogenic Alloy]
  L --> I[Interplanetary Alloy]
  S --> I
  C --> I
  I --> AT[Astral Alloy]
  AS[Astralium] --> AT
  VO[Voidium] --> V[Void Alloy]
  AA --> V
  VO --> Q[Quantum Alloy]
  AS --> Q
  C --> Q
  AB --> F[Ascension Alloy]
  AT --> F
  Q --> F
  F --> E[Ascension Star]
```

Diagrama de evolução conceitual. Netherite não exige minério novo. Abyssium e Lunarium são fontes paralelas; Solarite/Cryonite não devem depender um do outro para descoberta. Void Alloy tem usos independentes, mesmo que a liga final já receba Voidium por Quantum Alloy. Primeiros trajes/foguetes e submarinos precedem o recurso encontrado no destino. Construção de uma máquina básica não pode exigir sua própria saída. Validar grafo completo de receitas+eras+dimensões, não apenas este diagrama.

## 5. Catálogo de componentes e formas de materiais

Criar variantes funcionais por material, não por simples multiplicação de quantidade: bloco de minério para host blocks reais, bruto quando apropriado, bloco bruto, lingote ou cristal, pepita se útil, pó, bloco de armazenamento, placa, engrenagem, haste e material enriquecido conforme receitas. Cryonite é cristal e pode ter pó/cristal estabilizado, sem lingote/engrenagem arbitrários. Ligas não geram minério natural. Sem novo bloco de minério para uma liga artificial.

Componentes candidatos (nomes conceituais; reutilizar existentes, inclusive os marcos `mechanical_assembly`, `electrical_core`, `digital_processor`, `industrial_controller`, `aerospace_controller`, `orbital_beacon`, `quantum_core`, `cosmic_matrix`, `ascension_core` se existirem):

| Família | Exemplos | Uso |
|---|---|---|
| Mecânica | Placa reforçada, engrenagem de precisão, rolamento, pistão, motor pesado | Máquinas avançadas, não toda máquina comum |
| Eletrônica | Circuito avançado, placa de sinal, processador fotônico, processador quântico | Computação, redes e automação de alto tier |
| Energia | Célula energética, capacitor, supercondutor, núcleo energético, cápsula de antimatéria | MekaSuit, reatores, energia e dispositivos finais |
| Aeroespacial | Componente de casco, sensor orbital, módulo de navegação, atuador, isolante térmico | Naves, ferramentas espaciais e equipamentos avançados |
| Abissal | Módulo de contenção, vedação, componente de sonar/pressão quando suportado | Exploração e instalações marítimas avançadas |
| Exótico | Catalisador dimensional, cristal estabilizado, matriz de matéria, núcleo gravitacional | Void/Astral/Quantum; não prometer gravidade real sem integração |
| Híbrido | Catalisador arcano, matriz bioativa, estabilizador | Receitas opcionais/recompensas e caminho de síntese final |
| Endgame | Núcleos de domínio e estrutura da Star | Progresso final e megaprojetos |

Meta de planejamento: cerca de 25–40 componentes distintos úteis, contando os equivalentes já existentes. Não criar um circuito novo para cada mod nem exigir componentes exclusivos em receitas comuns. Cada componente próprio deve ter pelo menos uma aplicação real e descrição no JEI/quest. Reutilizar tags de metais comuns; titânio/aço/alumínio apenas se registrados. Evitar nomes/IDs duplicados e variantes cosméticas sem uso.

## 6. Equipamentos, ferramentas e armaduras

Foco em especializações e escolhas, não apenas escalada infinita de dano. Atributos definidos após comparar vanilla, Silent Gear, Mekanism Tools, Just Dire Things, Draconic, Apotheosis e Avaritia nas versões do pack. Não tornar todos obsoletos.

| Linha / era | Função | Itens candidatos | Limites |
|---|---|---|---|
| Ascendium V–VI | Ferramenta superior à Netherite, combate/mineração geral | Picareta, machado, pá, enxada, espada, armadura completa; martelo opcional | Bom reparo e durabilidade, sem invulnerabilidade ou alcance excessivo |
| Abyssal VI | Exploração marítima | Traje/armadura abissal, ferramenta de salvamento, arpão/apetrecho utilitário apenas se houver integração adequada | Melhorar mobilidade aquática e exploração; não obrigar para primeiro submarino |
| Lunar VII | Mineração e ambientes espaciais | Ferramentas de Lunasteel, traje lunar especializado e melhorias de oxigênio quando disponíveis | Não substituir o traje básico de Ad Astra; proteção efetiva verificada |
| Interplanetary VIII | Trabalho em ambientes extremos/indústria | Broca industrial, ferramenta em área, armadura de expedição | Energia/durabilidade e habilidades configuráveis; Solar/Cryogenic podem ser módulos em vez de sets redundantes |
| Astral IX | Mineração de alto tier e combate cósmico | Multitool energética, espada astral, armadura modular | Competir com Draconic/MekaSuit, não superá-los em todas as métricas |
| Ascension X | Equipamentos finais | Multitool, espada ou ferramenta final e conjunto supremo | Alto poder conquistável após Star/objetivo final; não exigir outra peça final para fabricar a primeira |

Meta flexível: 4–6 famílias de ferramentas e 4–6 linhas de armaduras, sem obrigação de criar set completo para cada liga. Abyssal e Lunar podem ser especializados; Solar, Cryogenic, Void e Quantum podem alimentar módulos, componentes e acessórios em vez de repetirem as mesmas ferramentas.

### 6.1 Ferramentas com funcionalidades

- Martelo industrial 3×3, escavadeira em área, motosserra, broca quântica e multitool: avaliar lacunas frente a Ultimine, Silent Gear, JDT e Meka-Tool. Não recriar uma ferramenta existente idêntica; oferecer utilidade de energia, seletor de modo, especialização, velocidade controlada ou ergonomia.
- Ferramenta de construção e chave universal são ideias opcionais: só implementar se agregarem função além de Building Gadgets/Construction Sticks/chaves nativas. Compatibilidade de máquinas individualmente verificada.
- Recuperação de spawner, se houver recurso equivalente já presente, manter o mod original e balancear acesso, sem novo item que ignore proteção.
- Armas especiais: espada astral ou arma híbrida avançada usando mecânicas reais; não criar uma nova IA ou sistema de combate inteiro. Meta inicial pequena (2–4 armas distintas), ampliar apenas quando úteis.
- Suporte a reparo, encantamentos, atributos vanilla, tooltips e configurações por modo. Limites explícitos de área e blocos por operação; respeito a claims, permissões, harvest tier, loot, Silk Touch, Fortune, durabilidade e energia. Não quebrar entidades/blocos protegidos nem contornar FTB Chunks com mineração automática/área.
- Integrar Silent Gear via seus mecanismos suportados de materiais/traits, garantindo que mistura de materiais e aprimoramento não contornem tier. Apotheosis: afixos, sockets, encantamentos e bônus devem combinar sem criar dano/defesa ilimitados. Verificar especialmente combinações com Mahou Tsukai/JDT e acessórios.

## 7. Acessórios e recompensas especiais

Usar Curios para acessórios quando compatível; conferir Artifacts/Relics, evitando duplicar habilidades existentes. Priorizar poucos acessórios úteis e configuráveis.

| Acessório proposto | Benefício | Restrições |
|---|---|---|
| Anel energético | Auxilia recarga de equipamentos | Consome energia de fonte real, não gera FE infinita |
| Amuleto orbital | Utilidade em expedições espaciais | Integrar proteção/mobilidade apenas se API real; sem substituir primeiro traje |
| Magnetizador | Coleta de itens com filtro/toggle | Respeitar claims e distância; evitar conflito com magnetos existentes |
| Núcleo vital | Bônus moderado de vida máxima | Limitar stacking com atributos e afixos |
| Estabilizador térmico | Auxílio ambiental quando suportado | Não prometer proteção universal nem exigir Solarite para a primeira viagem quente |
| Anel dimensional | Mobilidade ou retorno avançado | Custo/cooldown e permissões; não teleportar para dimensões ainda inacessíveis |

Até 6 acessórios iniciais; 10–15 somente se houver nichos reais. Usar receitas, recompensas opcionais ou loot temático balanceado. Acessórios e drops críticos sem EMC por padrão. Não fazer equipamentos de sorte extremamente rara obrigatórios.

## 8. Máquinas próprias e processamento

A lista possui Modular Machinery Reborn, Productive Metalworks, Create, Oritech, MI, Mekanism e vários sistemas de produção. Aproveitar as máquinas existentes primeiro. O mod Java deve criar capacidades novas somente onde necessário; multiblocos via sistema já instalado quando suportado, com receitas JEI, documentação, integração de automação e modelos próprios.

| Candidato | Era | Função exclusiva a validar | Prioridade |
|---|---|---|---|
| Fundição Avançada de Ligas | V–VI | Fundição em lote/rota alternativa das ligas próprias, sem duplicar fundições existentes | Condicional; reutilizar fundições se suficientes |
| Refinaria de Materiais Exóticos | VII–VIII | Processar/concentrar minérios espaciais, separar subprodutos de forma controlada | Alta se oferecer cadeia própria |
| Montadora de Precisão | V–VIII | Componentes de precisão e módulos, automatizáveis sem receitas circulares | Alta se houver lacuna real |
| Acelerador de Partículas | VIII–IX | Produção de catalisadores cósmicos/quânticos não cobertos por Oritech/Mekanism/MI | Condicional (há aceleradores existentes) |
| Sintetizador Arcano | VIII–IX | Rota opcional para híbridos de tecnologia e magia | Condicional, não obrigar todo jogador a magia |
| Ascension Fabricator | IX–X | Síntese final de núcleos e liga/objetivo de Ascensão; pré-requisitos anteriores | Alta para identidade de endgame |

Meta de entrega: preferir 2–3 multiblocos realmente exclusivos e completos; 4–6 é teto de expansão, não quota. Cada máquina deve justificar o custo de construção, possuir layout compreensível, entradas/saídas e energia, progresso persistente, cancelamento seguro, proteção de inventários e automação por mods existentes. Não destruir a mesma função de máquinas de outros mods. Aceitar infraestrutura equivalente em rotas alternativas quando fizer sentido. Evitar entidades/gráficos intensivos, geração de estruturas massiva e processamento global por tick.

## 9. Rebalanceamento seletivo dos itens OP

As eras abaixo são sugestões de acesso, não diagnóstico das receitas atuais. Conferir as restrições já implementadas e **preservar as políticas existentes** quando coerentes. Documentos iniciais já propõem Philosopher's Stone na Era IV, Transmutation Table na V e matéria escura/vermelha na VII–VIII; não atrasar todo ProjectE automaticamente só porque este documento introduziu Voidium.

| Sistema | Itens a auditar | Material/era candidata | Regra de design |
|---|---|---|---|
| Mekanism | Atomic Disassembler, Digital Miner | Ascendium Alloy, V–VI | Acesso após indústria básica, sem travar mineração comum ou recursos iniciais |
| Mekanism | MekaSuit, Meka-Tool e módulos poderosos | Interplanetary Alloy VIII para MekaSuit; Astral Alloy IX para Meka-Tool/mais fortes | Peças e módulos escalonados; preservar funcionalidades, atalhos e trajes básicos |
| Mekanism Generators | Fissão, fusão, SPS/antimatéria | Solar Alloy para upgrades de fusão após VIII; Quantum/Astral para aplicações finais | Não prender energia necessária para o primeiro foguete ou primeira antimatéria à própria tecnologia |
| Powah / energia | Nitro, reatores/células extremos; Flux Networks, Extreme Reactors, Advanced Generators | Solar/Cryogenic/Quantum onde adequado | Tiers iniciais/alternativas antes de viagem espacial; não bloquear energia FE ou rede usual |
| AE2 e RS/addons | Tiers enormes, processadores e armazenamento avançado (MEGA Cells, AdvancedAE, ExtendedAE, Cable Tiers etc.) | Cryogenic/Quantum, VIII–IX | Controladores, drives, canais e autocrafting básico antes do espaço |
| Draconic Evolution | Wyvern, Draconic, Chaotic, energia e equipamentos | Lunasteel VII, Interplanetary Alloy VIII, Astral Alloy IX, Quantum IX–X | Não usar material de Era IX para equipamento necessário antes dela; Wyvern precisa de rota alcançável |
| Re:Avaritia | Cosmic/Infinity e crafts finais | Ascension Alloy, X | Preservar Avaritia como rota de equipamento supremo; receita acíclica e não exagerada |
| ProjectE | Transmutação, Dark/Red Matter, condensadores, coletores, equipamento, aceleração de tempo | Ascendium ou componentes anteriores para melhorias intermediárias; Void Alloy IX somente upgrades finais | EMC continua útil, manter rota básica; impedir EMC de raros e itens-chave; Watch of Flowing Time avaliar TPS |
| Industrial Foregoing/Souls | Infinity Tools, laser drill e aceleração | Interplanetary/Astral conforme tier | Não trancar o básico; limitar bypass e aceleração excessiva |
| Just Dire Things / Silent Gear | Tiers avançados, upgrades e mineração em área | Ascendium/Lunar/Interplanetary/Astral conforme poder | Evitar atalhos para minério bloqueado, sem remover diversidade de equipamentos |
| Apotheosis / Mahou Tsukai | Afixos, gemas, encantamentos, Morgan e ganhos extremos se presentes | Ajustes de config/progressão, não liga em toda receita | Revisar stacking e crescimento de atributos; preservar magia inicial |
| Mystical Agriculture / Productive Bees / Replication / Occultism | Recursos raros, sementes, abelhas, transmutação/replicação | Marco de descoberta de cada recurso e sua tecnologia | Automação após descoberta, sem exclusividade arbitrária |
| QuarryPlus / RFTools Builder | Mineração massiva e construção | Revisão por tier, não penalizar Builder de construção básica | Respeitar minérios raros e gates; sem bloqueio indiscriminado |
| Veículos / espaço | Propulsão extrema, warp drive, foguetes avançados | Aerospace/Lunar/Solar/Astral conforme acesso | Primeiro carro, avião, barco, submarino e voo à Lua continuam possíveis sem minério do destino |

Exemplo da MekaSuit (conceitual, não JSON): manter principais ingredientes nativos; acrescentar quantidade moderada de Interplanetary Alloy, núcleo energético e processador avançado previamente disponíveis; exemplo inicial para peitoral: 4 placas de liga, 2 módulos energéticos, 1 circuito apropriado e componentes nativos relevantes. Revisar custo total do conjunto e caminho de fabricação de cada módulo. Não exigir antimatéria se a produção segura depender da MekaSuit; testar alternativa de traje/infraestrutura anterior. Não fazer quatro peças exigirem quatro viagens distintas.

Auditar de 40 a 100 receitas/sistemas relevantes como meta de cobertura, não quantidade obrigatória de crafts modificados. Para cada mudança registrar ID real, original, nova rota, justificativa, custo total, era, alternativas e efeito sobre downstream. Preparar remoção/substituição de variantes conflitantes no overlay de integração, nunca ativá-las no pack principal agora; verificar no JEI em perfil isolado, receitas por máquina, loot e desmontagem. A dificuldade deve ser aumentar qualidade da indústria, não aumentar stack count sem fim.

## 10. Descoberta, automação e EMC

Progressão desejada: explorar → obter uma amostra legítima → processar/refinar → desbloquear fabricação → automatizar → escalar. A primeira descoberta é um marco de equipe (solo como equipe individual), não uma exigência repetida a cada membro ou lingote.

| Recurso | Acesso inicial | Automação candidata posterior |
|---|---|---|
| Ascendium | Mineração profunda e processamento de era V | Processamento com Create/Mekanism/MI; mineração industrial permitida após etapa e requisitos; bees/seeds mais tarde |
| Abyssium | Expedição marítima ou recuperação controlada | Extração de depósito profundo; reprodução/produção renovável após conquista, se suportada |
| Lunarium | Pouso lunar e amostra | Processamento lunar e transporte; bees/seeds ou mineração automática posterior |
| Solarite/Cryonite | Expedições paralelas a destinos acessíveis | Refino industrial, reprodução ou cultivo após descoberta e etapa VIII–IX |
| Voidium | Exploração do End compatível com Era IX | Produção escalável tardia por sistema compatível |
| Astralium | Expedição cósmica/depósito alternativo legítimo | Mineração espacial e automação tardia; Era X pode desbloquear rota renovável, sem tornar vôos inúteis |
| Ascension Alloy | Síntese industrial | Autocrafting de ligas e síntese final; nunca minério natural |

### 10.1 Implementar gates com segurança

- Auditar o sistema existente Chapters + FTB Teams/Quests e IDs reais. Não confiar somente em visibilidade no JEI, recompensa manual ou comando `@p`. Descoberta verificável por coleta/posse legítima com pré-requisitos da era; usar eventos reais ou item de amostra/receita de qualificação. Não usar checkpoint manual como segurança de receita.
- Tiers de mineração e tags de ferramenta precisam funcionar com vanilla, Silent Gear, Mekanism Tools, Ultimine, ferramentas de área, explosões, Silk Touch, Fortune e mineração automática. Não presumir que todos os mineradores obedecem às tags vanilla. Aplicar exclusões ou requisitos específicos somente após confirmação de suporte. Se não houver integração segura, permitir obter bruto mas bloquear refino/utilização avançada com ingrediente/rota de etapa; não apagar minério encontrado cedo.
- Para automação sem dono individual confiável, preferir gate material na receita/setup/upgrade da máquina em vez de verificação de jogador por tick. Se registrar estágio compartilhado, persistir no servidor, idempotência em rejoin/restart, novos membros e permissões. Tratar comércio/co-op e materiais encontrados cedo de forma consistente com política existente; não criar bypass por troca de equipe nem penalizar colaboração legítima.
- Productive Bees, Modular Bees, Mystical Agriculture/Agradditions: criar dados de abelhas/sementes apenas se a versão suportar, requerer amostra + material de era e infraestrutura. Não permitir que mutação, conversão de comb, breeding ou reciclagem obtenha minério antes da descoberta. Não adicionar todas as formas renováveis simultaneamente; oferecer pelo menos uma rota escalável válida para materiais críticos.
- Mekanism/More Mekanism Processing, MI, Oritech, Occultism, Create e Productive Metalworks: coeficientes coerentes; não duplicar minério ao combinar bruto, lingote, pó, gases, fundição e reciclagem. Multiplicação intencional de minério após descoberta é válida.
- Auditar Digital Miner, QuarryPlus, RFTools Builder, laser drills, quarries Sable quando disponíveis, Replication, ProjectE, Hostile Neural Networks, loot, quests, schematics, recuperação de máquinas, conversão de itens, tags unificadas, blocos de armazenamento e receitas reversíveis.
- EMC: manter materiais próprios exóticos, ligas críticas, amostras, núcleos, catalisadores e Star **sem EMC por padrão (inclusive variantes)**. Não aceitar EMC calculado recursivamente via receitas e compactação. Ligas iniciais comuns podem ter EMC balanceado apenas se não criarem loop/atalho. Transmutation Tablet/condensadores/mappers/Tome of Knowledge não podem desbloquear raros. Replication e demais duplicadores devem seguir regra equivalente, usando mecanismos realmente suportados. Não inventar config.
- Limitar o uso de máquinas/energias apenas onde realmente necessário. O objetivo é transformar minério raro em produção industrial, não proibir automação permanentemente. A Star é uma conquista de cadeia produtiva, não um prêmio que elimina todos os desafios automaticamente.

## 11. Combate: somente bosses existentes

O pack já inclui L_Ender's Cataclysm, Mowzie's Mobs, Ice and Fire CE, Twilight Forest, Aether/Deep Aether, Draconic Evolution, Apotheosis, Iron's Spells, Alex's Caves e outras fontes de aventura. **Nenhum boss novo, mob novo, variante inédita ou mudança de IA nesta fase.** Primeiro auditar a dificuldade real e equipamentos disponíveis. Ajustar seletivamente atributos/configurações suportados, sem quebrar fases, invulnerabilidade, arenas ou progressão de dimensões.

| Grupo | Faixa inicial de multiplicador, apenas após auditoria | Orientação |
|---|---|---|
| Ender Dragon / Wither | Vida 1,25–2×; dano 1,0–1,4× | Não empurrar combate inicial para Era IX; preservar poderes e retorno |
| Twilight Forest / Aether e Deep Aether | Vida 1–1,5×; dano 1–1,25× | Respeitar a progressão nativa e equipamentos de acesso |
| Cataclysm / Mowzie's Mobs | 1–1,25×, podendo manter original | Já possuem combate elaborado; evitar esponjas de vida |
| Dragões Ice and Fire | Conforme estágio e local | Não aplicar bônus uniforme em filhotes ou mobs comuns |
| Chaos Guardian / bosses finais | Manter inicialmente, avaliar equipamento real | Evitar aumento sem razão: desafio final já pode ser alto |

Valores são teto/partida de design, não mudanças obrigatórias. Não aumentar todos os mobs indiscriminadamente. Não escalar automaticamente pelo gear de quem estiver por perto sem suporte. Não tornar boss de caminho opcional exigência universal. Preparar, exclusivamente em overlay próprio e não ativado, drops extras originais de bosses existentes (fragmento dracônico, essência abissal, catalisador arcano/dimensional, núcleo ancestral) em acessórios, receitas poderosas e objetivos opcionais. Loot por equipe deve não punir cooperativos; evitar drops únicos irrecuperáveis, grind de chefões, farming passivo inadequado e duplicação por HNN/EMC. Um drop crítico deve possuir rota repetível/alternativa industrial equivalente quando necessário ao progresso.

## 12. Objetivo final: Ascension Star

Criar um objetivo final próprio, distinto da ATM Star. Verificar o item existente Ascension Core e a transição Era IX→X; preservar IDs e marcos anteriores e definir claramente: **Ascension Core = item de progressão existente; Ascension Star = conquista pós-desbloqueio da Era X** (caso atual seja diferente, adaptar e documentar sem migração destrutiva).

Candidatos a oito domínios de síntese:
- Industrial: ligas, automação, componentes de precisão.
- Energético: marco de geração/armazenamento avançado com escolha de fonte.
- Espacial: Lunarium/interplanetário, amostra/projeto de expedição validado.
- Quântico: computação/catalisadores e materiais avançados.
- Arcano: domínio mágico opcional ou rota industrial de síntese equivalente.
- Biológico: pesquisa genética, agricultura ou alternativa de produção biotecnológica/industrial; não obrigar coleção de dinossauros.
- Dimensional: Voidium e exploração ou recurso industrial equivalente.
- Computacional: automação AE2/RS/CC ou sistema equivalente.

Usar núcleos realmente distintos e reutilizar os marcos já existentes. Ter contribuição temática de diferentes sistemas, não exigir aprender todos individualmente. Ascension Alloy e núcleos finais integram cadeias industriais acíclicas. A primeira Star deve ser fabricável com infraestrutura disponível na Era X; o Ascension Fabricator não pode exigir Star para sua própria construção.

Aplicações: equipamento próprio supremo, itens criativos selecionados com receitas específicas (energia/armazenamento se realmente presentes e seguros), projetos exclusivos, troféu e cosméticos. Não liberar recursos administrativos/creative motor indiscriminadamente nem gerar Star de volta a partir de recompensa. Star Block de 9 estrelas é **pós-endgame opcional**, não requisito de conclusão ou de equipamento inicial. Automação da Star por autocrafting e multiblocos é um objetivo avançado desejável, mas deve continuar alcançável sem centena de horas de repetição manual. Não atribuir EMC nem replicação à Star, suas variantes ou recompensas críticas.

## 13. Assets dos materiais, itens e componentes funcionais

Criar identidade visual original somente para conteúdo próprio desta fase: pixel art coerente com Minecraft, paleta distinta por minério/liga, texturas de minério adaptadas ao host real, bruto, lingote/cristal, ligas, bloco de armazenamento, componentes industriais, ferramentas, armaduras vestidas, acessórios e máquinas próprias quando necessárias. Modelos e blockstates sem texturas faltantes; PT-BR e en-US, abas/agrupamento e tooltips úteis. Não copiar assets do ATM ou de outros mods.

Blocos de armazenamento de minérios/ligas e casings/controladores funcionais necessários às máquinas próprias permanecem no escopo. Não desenvolver blocos decorativos destinados a arquitetura, cascos de construção, fachadas, móveis, pisos, sinalização ou painéis meramente decorativos.

Não adicionar os novos blocos a estruturas, schematics, loot de construções, visualizador ou geradores. Entregar ao final uma lista de IDs e materiais funcionalmente utilizáveis para o Claude considerar futuramente, sem editar seus arquivos. Não implementar a integração arquitetônica agora.

## 14. Arquitetura do mod e responsabilidades técnicas

Verificar primeiro se já existe módulo Java próprio e quais itens `ascension:` são registrados no KubeJS. **Ascension Core é nome de mod e possivelmente de um item atual; não colidir namespace/IDs.** Se KubeJS já registrar um resource location, manter registro original ou planejar migração explícita, compatível e testada, sem registro duplicado. Preferir namespace próprio novo e estável para novos registros se isso evitar colisões; não renomear IDs atuais. Documentar decisão em `ASCENSION_CORE_DESIGN.md`.

Estrutura proposta, adaptar ao repositório:
```text
ascension-core/
  build.gradle
  src/main/java/.../  # registros, materiais, equipamentos, acessórios, integração
  src/main/resources/
    assets/<namespace>/ # texturas, modelos, lang, blockstates
    data/<namespace>/   # tags, recipes, loot, worldgen, advancements
phase20-integration/   # overlay de receitas, quests, configurações e patches NÃO ativos
  kubejs/
  config/
  quests/
  pack-patches/
  docs/                # documentação exclusiva, progresso e contrato
```

| Camada | Responsabilidade |
|---|---|
| Java 21 + NeoForge 1.21.1 | Registro de itens/blocos, equipamentos e habilidades que exigem Java, capacidades e eventos de servidor |
| KubeJS + addons | Alteração de receitas, integração e compatibilidade com tipos reais; preservar scripts anteriores |
| Datapack / mecanismo de worldgen efetivamente suportado | Tags, loot, feições minerais e biomas/dimensões adequados, receitas data-driven |
| Modular Machinery Reborn e máquinas existentes | Multiblocos apenas onde há necessidade comprovada |
| Silent Gear / Curios / Apotheosis / APIs dos mods | Integração de equipamento, quando suportada pelas versões travadas |
| FTB Quests/Teams + Chapters | Ensino, progressão compartilhada e descoberta; enforcement no servidor |
| JEI/JER | Exibir receitas, usos e geração quando integração for suportada; tooltips/quests em caso contrário |

Modularizar por domínio, usar dados/configuração em vez de duplicar centenas de classes, evitar mixins invasivos e dependências desnecessárias. Compatibilidade opcional não deve carregar classes de mod ausente. Separar código de renderização cliente e lógica de servidor. Usar Gradle/Java já adotados, reprodutibilidade, mod metadata e versionamento, com build do módulo autônomo (não atualizar loader nem build raiz). Gerar JAR próprio, checksum e instruções de instalação em perfil separado; preparar patch de manifest/lock, build e empacotamento sem alterar os arquivos globais. Ativação nos perfis visual, core, fallback, laboratório e servidor de produção somente na integração posterior. Não contar automaticamente JAR no lock se não distribuído. Licença e assets originais documentados.

## 15. Quests, ensino e experiência

Preparar capítulos independentes de materiais, com mapa de evolução e ramos industriais, oceânicos, espaciais e endgame. Usar IDs únicos e arquivos novos no overlay; não editar chapter_groups, Atlas, quests/estágios existentes ou narrativa. Registrar referências futuras às eras em patch de ativação. Preservar IDs de quests/recompensas antigos. Testar os capítulos no perfil isolado, não no livro principal.

Para cada minério: explicar localização, viagem segura, equipamento mínimo, prospecção, extração, processamento, uso, obtenção renovável e alternativa se bloco/dimensão estiver ausente. Para cada liga: entradas, máquina, energia, sequência, saída, rota equivalente e usos (JEI para receita efetiva). Para equipamentos: função, recarga/reparo, modos, limitações e troubleshooting. Multiblocos: layout, montagem e configuração reais. Star: visão dos domínios e rotas alternativas. Bosses: dicas de preparo e recompensas sem repetir toda quest de combate.

Usar tarefas de item/avanço/dimensão/evento realmente suportadas. Para operação complexa não detectável, confirmação manual pode ser didática, mas não prova desbloqueio de segurança. Recompensas úteis e moderadas: componentes comuns e suprimentos, sem item que burle estágio. Não criar recompensas de schematics ou alterar loot de estrutura. Quests em PT-BR, linguagem de iniciante, organização visual clara, dependências acíclicas OR quando possível. Meta ~50–100 quests/atividades novas ou reaproveitadas, podendo ser menor se os capítulos existentes já cobrirem funcionalidades. Priorizar qualidade, não números.

## 16. Compatibilidade com mundos existentes e hospedagem

O mundo da EnxadaHost pode já estar em uso e conter chunks pré-gerados. Não criar alterações destrutivas nem exigir reset automático. Minérios normalmente aparecem em chunks novos; fornecer instruções para explorar novas regiões e mapear possíveis chunks já gerados. A pré-geração pode exigir exploração de chunks mais distantes; documentar a limitação e as fontes minerais naturais já acessíveis. Não adicionar loot/amostras às estruturas nem editar terreno já gerado nesta fase. Retrogen e eventuais alternativas associadas a construções ficam para integração posterior. Não usar geração global a cada tick.

Manter saves, IDs, inventários, claims, veículos, estágios e schematics. Atualizar clientes e servidor juntos com JARs iguais, configs e scripts compatíveis; fornecer JAR separado, overlay, instruções de instalação em perfil de desenvolvimento e roteiro de futura atualização/rollback, sem gerar release oficial ou executar deploy. Backup completo e ensaio em cópia do mundo antes de atualização real. Documentar novos chunks e limitações de mundos antigos.

Desempenho: orçamento de entidades e block entities, loops por evento e tarefas limitadas, sem scanning global, sem chunks forçados automaticamente, modos de ferramenta limitados, receitas de processamento sem custo por tick desnecessário. Usar spark para diagnóstico se houver problema real; não aumentar RAM como única solução. Duas contas reais quando disponíveis para testes de coop; caso contrário registrar validação pendente. Não declarar compatibilidade sem evidência.

## 17. Metas de conteúdo e prioridades

| Conteúdo | Meta de design (flexível, contar equivalentes existentes) |
|---|---:|
| Materiais naturais | 7 |
| Funções de ligas | 12 (incluindo Ascension; deduplicar duas iniciais se apropriado) |
| Variantes de materiais e ligas | ~100–140, incluindo bruto, blocos, lingotes/cristais e componentes estruturais conforme utilidade |
| Componentes especiais | ~25–40 |
| Conjuntos de ferramentas/armaduras | 4–6 famílias de cada |
| Armas próprias | 2–4 iniciais |
| Acessórios | 6 iniciais |
| Multiblocos exclusivos | 2–3 prioritários; 4–6 apenas se úteis |
| Blocos decorativos arquitetônicos | 0 nesta fase; somente blocos de materiais e componentes funcionais |
| Receitas/sistemas OP auditados | ~40–100, modificar somente os necessários |
| Bosses novos | 0 |
| Quests novas ou enriquecidas | ~50–100 |

Estimativa de centenas de itens/blocos após contar variantes e equipamentos, não requisito. Contar registros únicos, não duplicar blocos/item forms, nem contar cada alternativa de receita como novo item. Evitar implementação de tudo apenas para preencher metas. Prioridade: materiais+ligas completos → processamento+integrações → equipamento próprio/rebalanceamento → objetivo final → complementos úteis. Não deixar funcionalidades essenciais parciais para bater quantidade.

## 18. Ordem de execução, entregas e validação

| Etapa | Responsabilidade | Resultado esperado |
|---|---|---|
| 20.0 | Auditoria técnica e isolamento | MATERIAL_AUDIT.md, FASE20_CONTRACT.md, catálogo real, decisão de namespace, ownership, locais, materiais equivalentes, gates e impacto |
| 20.1 | Fundação do módulo NeoForge | Projeto autônomo, JAR buildável, registros iniciais, assets e pacote de integração separado |
| 20.2 | Minérios, feições minerais isoladas, ligas e componentes | Sete materiais, funções de 12 ligas, fontes validadas quando possível, respectivas receitas; geração/ativação compartilhada pendente se necessária |
| 20.3 | Ferramentas, armaduras, acessórios | Equipamentos especializados, integrações verificadas e proteção de área |
| 20.4 | Cadeias industriais e multiblocos | Processamento e máquinas necessárias com receitas acessíveis |
| 20.5 | Receitas OP e rotas de eras | Custo moderado, exclusão de ciclos e rotas básicas; overrides e gates em overlay separado |
| 20.6 | Bosses existentes | Revisão seletiva e recompensas em overlay separado; sem novo boss |
| 20.7 | Ascension Alloy/Star e endgame | Objetivo alcançável e automação final; preservar Ascension Core e etapas anteriores |
| 20.8 | Automação, EMC e proteção de progressão | Produção escalável pós-descoberta, sem duplicação/atalho crítico |
| 20.9 | Assets dos itens e máquinas próprias | Identidade visual dos materiais, equipamentos e componentes funcionais; sem arquitetura ou schematics |
| 20.10 | Quests independentes e entrega isolada | Capítulos no overlay, JAR, patches, documentação, validação local e roteiro de integração após a 0.9.1 |

Trabalhar incrementalmente, não esperar uma validação de horas para cada JSON. Agrupar verificações próximas e evitar ciclos repetitivos de testes. Critérios mínimos proporcionais:
- Build Java e parsing dos dados; IDs, assets, tags e receitas reais; cliente e servidor iniciam e registram o mesmo conteúdo.
- Geração natural comprovada por amostras de chunks novos nos ambientes corretos, não somente /place ou /give; confirmar ida e volta a cada destino necessário, primeira extração e refino. Caso não seja possível checar todos, registrar precisamente o que falta.
- Grafo dos materiais/eras/receitas sem ciclos ou softlocks conhecidos. Caminhos alternativos concretos. Exemplo: foguete e traje obtidos antes de Lunarium, energia suficiente antes de Solarite, mineração espacial anterior a Astral Alloy. Validar custo acumulado de um equipamento avançado e primeira Star como amostra.
- Confirmar uma rota industrial por liga e alternativa quando definida, uma automação controlada de minério e estado pré/pós-descoberta, ausência de EMC em materiais críticos, receitas reversíveis sem lucro infinito, loot/recuperação, claims, ferramentas e acessórios.
- Testar energia e modos dos equipamentos, JEI, quests e estágios, reinício/rejoin e progresso de equipe conforme viabilidade, instalação de servidor e cópia de save existente. Não declarar gameplay validado só por boot.
- Comparar experiência com mods atuais e corrigir conflitos relevantes ao escopo. Se integração bloqueada, usar equivalente real sem quebrar projeto ou sinalizar decisão de design pendente. Não prometer suporte de API não verificado.
- Priorizar uma entrega estável utilizável; não iniciar uma fase posterior automaticamente.

Documentos de entrega, todos em área exclusiva: PROGRESS_F20_GPT.md, FASE20_CONTRACT.md, FASE20_INTEGRATION.md, MATERIAL_AUDIT.md, ASCENSION_CORE_DESIGN.md, MATERIALS.md (fontes, receitas e IDs), matrizes específicas de receitas OP, EMC/combate, progressão, quests e compatibilidade, mais instruções do perfil de desenvolvimento. Não editar PROGRESS.md, ROADMAP.md, RECIPES.md, BALANCING.md, PROGRESSION.md, QUESTS.md, STRUCTURES/SCHEMATICS.md, COMPATIBILITY.md nem outros documentos globais agora; registrar as mudanças necessárias para consolidação futura. Registrar arquivos, evidências, decisões, limitações, validações e próximos passos.

## 19. Continuidade e integração posterior, sem conflitos com o trabalho simultâneo

O Codex do Gabriel é o único responsável pela execução desta fase 20 isolada. Cauê e seu Claude continuam responsáveis pela atualização 0.9.1, incluindo todas as quatro frentes relatadas, não apenas construções. O Claude não deve receber tarefas de receitas, quests, itens, minérios ou máquinas da fase 20 agora. Não depender de tarefas ainda em execução nas outras branches.

Ao terminar, entregar a implementação do Ascension Core e os arquivos independentes de integração, conferir a lista de arquivos alterados e documentar qualquer interseção de IDs e efeitos de gameplay. Se acabar o limite de uso, retomar por PROGRESS_F20_GPT.md sem repetir auditoria.

A fase 20 independente pode concluir desenvolvimento e testes isolados, mas a ativação no pack principal e validação conjunta aguardam a integração da atualização 0.9.1 e autorização do usuário. A integração futura deve incluir revisão de receitas/loot/estágios, worldgen de minérios versus estruturas, JARs/perfis e saves. Integração e implementação não são a mesma coisa.

**Instrução final ao Codex:** compreender o estado real e implementar efetivamente o conteúdo da fase 20 em áreas próprias, sem tocar nos arquivos compartilhados ou de construções. As seções 1.1 e 1.2 são as regras de maior prioridade de escopo. Não instalar dependências novas, alterar worldgen de construções, integrar schematics, modificar loot de estruturas, fazer merge ou deploy. Preparar alterações de sistemas existentes como overlay/patches separados, testados em perfil isolado. Decisões rotineiras dentro do módulo são autônomas; mudanças de escopo ou compartilhadas aguardam autorização. Priorizar qualidade, liberdade, indústria e diversão.
