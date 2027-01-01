# PROJECT ASCENSION — Fase 20: Refinamento V2 do Ascension Core
## Briefing de execução para o Codex do Gabriel — 31/12/2026

### Missão

Continuar sobre a implementação atual do Ascension Core, não reiniciar o mod. A prioridade agora é elevar a qualidade artística, a diferenciação dos equipamentos, a funcionalidade industrial e a utilidade dos materiais até que pareçam conteúdo de um mod autoral completo, não uma coleção de recolorações ou de componentes intermediários sem finalidade.

Este é um refinamento da Fase 20, não uma nova fase de desenvolvimento global. Complementa FASE_20_MATERIAIS.md e FASE_20_REVISAO_ASCENSION_CORE.md. Nas decisões de arte, equipamentos e indústria abordadas aqui, prevalecem os requisitos deste documento. Preservar todas as demais regras de compatibilidade, progressão, isolamento e equilíbrio dos documentos anteriores.

**Execute as melhorias, não entregue apenas uma auditoria ou uma lista de ideias.** Use o contexto da sessão existente e os recursos disponíveis. Organize o trabalho em lotes coerentes. Não reexecute baterias completas de testes a cada textura, não interrompa o trabalho para pedir aprovação de cada sprite e não trate a quantidade de testes como objetivo do projeto. Valide os resultados importantes em jogo.

## 1. Estado observado nas capturas e decisões de produto

O Gabriel enviou uma folha de contato dos equipamentos e capturas no Minecraft com os modelos vestidos (frente, lateral e costas), equipamentos em primeira pessoa/inventário/chão, blocos minerais, três montagens industriais e interface de refinaria.

| Área | Observado nas imagens | Decisão |
|---|---|---|
| Equipamentos | 40 ferramentas clássicas e 32 peças de armadura em oito linhas (72 sprites), mais quatro peças Interplanetary (76 ao todo) | Preservar cobertura e IDs existentes; verificar registros e receitas em vez de recriar os 76 itens. Não adicionar quantidade apenas por adicionar. |
| Armaduras | Cores e detalhes variam, mas formato e distribuição das placas são repetitivos; Lunar sugere traje espacial | Redesign dos modelos vestidos com geometria e identidade distintas; aprimorar Lunar sem destruir o que funciona. |
| Ferramentas | Espada e picareta se leem melhor em primeira pessoa; machados arredondados, pás parecidas com cetros, enxadas próximas de picaretas; cabos pouco variados | Corrigir formas, ergonomia visual, modelos e textura. Manter a qualidade dos sprites já bons. |
| Blocos | Veios e superfícies já apresentam diferenças interessantes e relação com a rocha hospedeira | Preservar a maior parte do trabalho; refinar pontualmente, sem redesenho geral. |
| Acessórios | Gabriel aprovou o visual anterior | Preservar identidade, revisar apenas utilidade, clareza e falhas reais. |
| Máquinas | Três montagens pequenas de blocos; interface de refinaria com progresso, receita e energia | Reaproveitar lógica existente, elevar forma, montagem e função; avaliar se energia/produção são reais. |
| Interface | GUI industrial escura, legível e com estilo próprio | Usar este estilo como base, adicionar controles e indicadores relevantes. |

As imagens comprovam apresentação visual e existência de determinadas interfaces, não comprovam isoladamente registro de todos os sprites, crafting em survival, multiblocos, integração, bônus ambientais, armazenamento, automação ou equilíbrio. O método real de geração de arte também deve ser inspecionado; não presumir que a implementação usa um gerador de pixel art só pela semelhança visual.

## 2. Contrato obrigatório de isolamento — Cauê / atualização 0.9.1

Cauê usa Claude em branches próprias para a atualização 0.9.1, não necessariamente para a Fase 19. As frentes relatadas pelo Gabriel são: estruturas adaptadas ao terreno (laboratório, bunker, hospital, subúrbio, usina nuclear, aviário e outros), máquinas/loot de salas e progressão, desempenho/JEI/RAM, interface/mapa/menu/shaders, integração multiplayer e preservação de mundos existentes. Há pendências reportadas de sobreposições, acesso, barris Alex's Caves vazios, memória e conexão multiplayer. Não são tarefas deste documento.

O commit main c135a3a e os resultados históricos informados não constituem referência atual verificada; confira o checkout real e refs disponíveis antes de agir.

### 2.1. Fronteiras de escrita

- Trabalhar na branch do Gabriel já usada pelo Ascension Core ou worktree independente proveniente dela, preservando alterações locais não commitadas. Antes de editar, inspecionar git status, diff, log e a localização real do módulo. Não trocar de branch com mudanças locais, não usar reset/clean destrutivo, não fazer stash de trabalho alheio.
- Escrever apenas no módulo próprio da Fase 20 (ascension-core/ ou diretório efetivamente adotado para o módulo), na área de integração inativa exclusiva (phase20-integration/ ou equivalente confirmado) e nos documentos/testes exclusivos F20. Manter o namespace efetivamente escolhido. Não assumir caminhos/IDs antes de conferir.
- **Proibido editar** estruturas NBT, schematics de player, cidades, terreno, placement/spacing, asteroides/dimensões, loot de salas e barris, conteúdo gerado no mundo, receitas globais/KubeJS ativos, capítulos FTB Quests ativos, gates ativos, configurações compartilhadas, menu/mapa/JourneyMap, shaders, patches JEI globais, otimização de RAM/JVM, configs de rede, Packet Fixer, manifest/lock de mods, Gradle raiz, documentação global, release 0.9.1 ou servidor de produção.
- Não substituir texturas/modelos/recipes de outros mods nem realizar reestruturação de arquivos comuns. Usar o namespace próprio e IDs únicos. Integrações opcionais somente via capacidades, tags, APIs públicas suportadas ou overlay inativo.
- Máquinas desta revisão são equipamentos industriais montados pelo jogador; não construções geradas, salas de estruturas, schematics ou projetos arquitetônicos. Guia de layout pode ser tela interna ou diagrama de blocos, não arquivo de estrutura importado/editável pelo Cauê.
- Preservar IDs de itens, blocos e entidades de bloco, slots, inventários, NBT e dados persistidos. Se mudar formato de dados, implementar leitura compatível/migração explícita. Não remover blocos já usados em saves.
- Se alguma tarefa exigir alteração em área compartilhada, registrar dependência, proposta/diff fora da área ativa e seguir outras tarefas independentes. Não aplicar patch, cherry-pick, merge, commit, push, publicação ou deploy sem pedido do Gabriel. Não ativar a nova versão no pack principal enquanto 0.9.1 estiver em desenvolvimento.
- Antes de entregar, comparar a lista de arquivos modificados com o contrato FASE20_CONTRACT.md e com o ownership conhecido. Se surgir arquivo de Cauê, interromper a edição daquele arquivo, preservar mudanças e comunicar o conflito; não apagar/reverter conteúdo de terceiros.

| Interseção possível | Solução desta revisão |
|---|---|
| Máquinas novas vs máquinas encontradas nas construções | Nenhuma alteração em loot, geração ou equipamentos de salas. Documentar IDs, assinaturas, tier e impacto para integração posterior. |
| Receitas próprias vs progressão/loot existente | Implementar somente receitas próprias; mudanças nos itens nativos de outros mods em overlay inativo. Conferir após 0.9.1 se loot não permite bypass ou dependência circular. |
| Modelos/partículas vs otimização | Renderer cliente leve e restrito ao namespace próprio, sem edição de configurações de performance do pack. |
| JEI próprio vs patches globais de desempenho | Registrar categorias próprias pelo mecanismo suportado e medir custo incremental, sem tocar no JEI de Cauê. |
| Menus próprios vs menu/mapa do pack | Somente GUI das próprias máquinas/equipamentos e suas traduções. |
| Multiblocos vs saves/rede | Dados compatíveis, snapshots locais pequenos, testes em cópia isolada, sem intervenção no servidor hospedado. |
| Minérios e componentes vs estruturas | Ajustar apenas arte, itens e receitas próprias. Não alterar geração natural ativa ou terreno; fontes pendentes ficam documentadas. |

Não prometer que branches diferentes eliminam conflitos semânticos. A ativação e a reconciliação final com a 0.9.1 são outra tarefa, posterior e coordenada.

## 3. Direção artística — modelos vestíveis realmente distintos

Construir um estilo próprio, coeso com Minecraft e com a tecnologia do pack. O objetivo é que um jogador reconheça as oito famílias mesmo com cores removidas. Diferenças em formas, relevo, juntas, visores, ombros, proporções, superfícies e detalhes funcionais devem ser visíveis na frente, lateral e costas. Preservar as melhores paletas atuais.

| Família | Silhueta/modelo vestido | Detalhes de origem e acabamento | Função de gameplay a preservar/validar |
|---|---|---|---|
| Ascendium (Ascêndio) | Exoesqueleto de mineração, ombreiras angulares, braços reforçados | Trilhos de reforço escuros, suportes no dorso, cristais turquesa encaixados nas placas | mineração, durabilidade, resistência física |
| Abyssium (Abissal) | Traje hidrodinâmico de mergulho, visor redondo/largo, ombros arredondados | Pequenos cilindros de suporte, mangueiras/vedações, detalhes bioluminescentes em azul; não fazer simples traje lunar recolorido | mobilidade, respiração ou eficiência subaquática conforme integração real |
| Lunarium (Lunar) | Astronauta leve, capacete com visor, juntas de tecido/metal | Mochila de suporte à vida, conectores de pressurização, fechos e detalhes prata/lavanda; preservar boa leitura atual | exploração espacial, impactos e oxigênio se API real |
| Solarite (Solar) | Armadura térmica robusta, placas cerâmicas sobrepostas | Dissipadores, fendas quentes âmbar, visor resistente, nervuras refratárias | calor, fogo, energia |
| Cryonite (Criogênica) | Placas facetadas e ombros cristalinos, camadas isolantes | Cristais tridimensionais voxelizados, gelo localizado, branco/ciano, grelhas de isolamento | frio, congelamento, controle moderado |
| Voidium (Vazio) | Armadura exótica assimétrica, visor estreito, placas com recortes | Núcleo dimensional, anéis ou pequenos detalhes flutuantes opcionais, violeta/grafite, apenas efeitos baratos | mobilidade/utilidade dimensional sem burlar viagens |
| Astralium (Astral) | Carapaça meteórica angular e elegante, distinta de Voidium | Crosta de asteroide, facetas metálicas, trilhas estelares esparsas, índigo/prata | tecnologia cósmica, eficiência energética |
| Ascension Alloy (Ascensão) | Exoesqueleto supremo modular, geometria mais elaborada, núcleo central evidente | Branco/dourado/grafite, camadas distintas, detalhes seletivos dos ramos anteriores e acabamento refinado, sem arco-íris | síntese final de habilidades e alto tier conquistável |
| Interplanetary (Interplanetária) | Traje robusto de expedição multiambiente, diferente de Lunar e Ascension | Placas compostas, visor amplo, módulos térmicos intercambiáveis/indicadores, cobre/prata/teal conforme a arte atual | versatilidade e proteção ambiental verificável; não apagar os nichos Solar/Cryogenic |

### 3.1. Implementação visual

- Usar modelos voxel/low-poly próprios compatíveis com o renderer da versão existente (NeoForge 1.21.1/Java 21 se confirmado). Avaliar Blockbench para produzir/editar/revisar geometria, ou geração programática de modelos autorais diferenciados. Não exigir instalação de plugin/mod de cliente novo ou dependência global para concluir; usar a infraestrutura existente.
- A geometria deve gerar diferenças reais: exemplo, capacete de mergulho distinto de visor lunar, ombros cristalinos distintos de exoesqueleto industrial, dissipador solar distinto de núcleo dimensional. Mudar somente cor e dois pixels não atende ao requisito.
- Fazer pelo menos uma revisão individual de cada família, incluindo peitoral, capacete, calças e botas, observando sua interação. Sprites de inventário devem corresponder ao modelo vestido.
- Manter animações vanilla, pivôs e proporções do personagem, variantes de braços, agachar/correr/nadar, poses de ataque, montagem/veículos quando possível. Conferir clipping das placas, mochilas, elytra e Curios; efeitos que exigirem compatibilidade adicional são opcionais ou ficam registrados como pendência.
- Emissividade localizada, animações pequenas de núcleo ou indicadores, detalhes flutuantes no Voidium apenas se baratos e úteis; funcionamento visual em perfil sem shaders. Nenhuma partícula gigante constante, renderização complexa por osso sem necessidade ou emissividade que esconda a arte.
- Modelos completamente personalizados são prioritários nas armaduras. Se restrição real do renderer impedir algum detalhe, implementar a diferenciação de geometria possível e registrar limitação específica; não substituir todo o redesign por recoloração.

## 4. Ferramentas — proporção, função e progressão visual

Manter cinco ferramentas clássicas (picareta, machado, espada, pá, enxada) por material natural e linha final. A folha atual já parece cobrir 40 sprites; confirmar no registro e completar apenas o que realmente faltar.

| Tipo | Mudanças solicitadas |
|---|---|
| Picareta | Cabeça transversal legível, modelos tradicionais robustos, cristalinos ou técnicos em função da linha. Evitar ponta secundária excessiva e silhuetas idênticas. |
| Machado | Lâmina de corte reconhecível (não argola/chave/cajado); variantes cunha, crescente/compacta e tecnológica quando coerentes. |
| Espada | Preservar os melhores sprites; variar comprimento, largura, ponta, guarda e empunhadura, com lâmina bem legível em primeira pessoa. |
| Pá | Concha / lâmina larga reconhecível, com encaixe no cabo; evitar formas de colher pequena ou cetro mágico. |
| Enxada | Cabeça de capina/corte de perfil identificável, distinta de picareta incompleta. |
| Cabos | Variar aderência, reforços, isolantes, segmentos metálicos e incrustações conforme origem e função; evitar repetir um único padrão diagonal recolorido. |

- Ferramentas simples podem manter sprites 2D refinados. Reservar modelos 3D leves/voxelizados e pequenas animações para ferramentas especiais avançadas (brocas, martelos, multitools, armas cósmicas, Ascension), ajudando a indicar evolução visual. Não converter tudo para 3D pesado.
- Texturas limpas, contorno coerente, cores já aprovadas, iluminação consistente, escala/perspectiva e transparência correta. Manter 16x16/32x32 ou resolução coerente com assets existentes; usar maior somente com justificativa visual.
- Validar parent/modelos, transforms de mão principal e secundária, primeira/terceira pessoa, inventário, item em chão e moldura. Não corrigir erro de model transform redesenhando totalmente uma textura que já é boa.
- Efeitos de energia, brilho e animações somente quando coerentes com a habilidade/estado real. Não adicionar brilho permanente a tudo.
- Criar referências/conceitos autorais (ferramenta de imagem opcional ou desenho manual/procedural) e aplicar retoque individual. Sem copiar assets de ATM, outros mods ou jogos. Caso IA de imagem esteja indisponível, continuar com modelagem/textura própria.
- Armadura extra Interplanetary deve ser mantida. Não criar cinco ferramentas extras por obrigação: verificar se há nicho claro, priorizar as oito famílias completas e preservar itens especiais existentes.

## 5. Blocos, minérios, componentes e acessórios: preservar o melhor

Os blocos/minérios mostrados são uma das partes mais bem resolvidas visualmente. **Não redesenhar o catálogo inteiro.** Aproveitar as texturas atuais de veios e host blocks (incluindo a aparência diferente de rochas espaciais e End), aprimorar somente problemas pontuais.

- Refinados metálicos: superfícies usinadas, lâminas/encaixes claros, marcas de liga fabricada. Cristalinos: facetas, poros/inclusões e transparência seletiva quando suportada. Void/cósmicos: detalhes raros de brilho contido. Brutos: aparência de minério natural fragmentado, distinta de refinados.
- Conferir mosaico de lados, topo e continuidade de padrões, leitura sob iluminação vanilla e aparência em escala de inventário. Transparência exige render layer apropriada e checagem de culling; não usar translucidez indiscriminada.
- Diferenciar lingotes, cristais, fragmentos, pós, placas, chips, componentes de energia e mecanismos por silhueta/material, não apenas cor. Evitar excesso de variantes sem uso.
- Preservar acessórios aprovados, revisar receita, slot, tooltip, função, custo/cooldown, limites de stacking e integração Curios quando suportada. Não substituir estética aprovada sem motivo concreto. Verificar o funcionamento real antes de declarar habilidades prontas.
- Somente blocos próprios de material, armazenamento ou função industrial. Nenhuma linha de decoração arquitetônica, cascos/parede para construção de player ou assets de estruturas nesta revisão.

## 6. Profundidade da progressão e utilidade real

Não confundir sprite/registro/tooltip com conteúdo funcional. Inventariar todos os itens próprios, incluindo existentes: ID, origem real, era, receitas de obtenção e uso, máquina ou etapa, status funcional, automação, reparo/recarga, uso em outros mods (ativo ou overlay pendente). Fazer matriz de usos real, não apenas uma descrição em Markdown.

### 6.1. Set e habilidades

Cada uma das oito linhas completas tem cinco ferramentas + quatro armaduras; a linha Interplanetary tem as quatro peças exibidas. Usar a liga representativa quando aplicável, sem duplicar conjuntos equivalentes de minério bruto e liga. Meta mínima de cobertura preservada: 76 equipamentos representados nas imagens, sujeita à confirmação dos registros/IDs, sem contar acessórios, armas e ferramentas especiais.

- Especializações: Ascendium mineração; Abyssal mineração/nado submersos; Lunar expedições e espaço; Solar calor/fogo; Cryogenic frio e controle; Void utilidade dimensional; Astral tecnologia/energia; Interplanetary equilíbrio multiambiente; Ascension síntese de endgame. Bônus podem depender de peça/set ou modo quando fizer sentido, sem apagar escolhas dos ramos.
- Verificar valores reais de atributos e efeitos no código e em jogo. Exemplo: tooltip de enxada abissal exibe mineração submersa; confirmar que o cálculo realmente afeta a mineração e não cria bônus por apenas carregar o item. Armadura lunar não deve prometer oxigênio se o sistema não a reconhecer. Usar alternativa vanilla coerente quando API ambiental não existir; explicar claramente.
- Comparar com Netherite e equipamentos existentes do pack (Mekanism, Silent Gear, Draconic, Apotheosis, Just Dire Things, Avaritia quando registrados). Não tornar todos obsoletos; evitar invulnerabilidade, regen infinita, bônus acumuláveis sem limite, stunlock e teleportação que ignore eras/claims.
- Receitas alcançáveis conforme o acesso ao minério; reparo/recarga, enchantability, harvest tier, atributos e efeitos condizentes. Ferramentas de mineração em área respeitam proteção de claims, durabilidade/energia, loot/Fortune/Silk Touch e compatibilidade com Ultimine.

### 6.2. Materiais e ligas

Sete minérios naturais e funções de doze ligas já planejados, não adicionar mais minérios por enquanto. Todo minério deve ter conjunto próprio por meio do material representativo, ao menos uma aplicação industrial e outra aplicação fora do set (quando não houver integração ativa, relatar explicitamente). Cada liga deve ter função específica, idealmente dois usos úteis. Cada intermediário deve entrar em pelo menos uma receita real de produto relevante. Compactação/reversão não conta como finalidade de gameplay.

| Linha de liga | Papel industrial e exemplos próprios |
|---|---|
| Reinforced Steel | Casings mecânicos, engrenagem/motor pesado |
| Aerospace Alloy | Atuadores e componentes espaciais pré-Lua |
| Ascendium Alloy | Controladores, ferramentas e peças de indústria avançada |
| Abyssal Alloy | Vedação, câmaras de contenção, equipamento aquático |
| Lunasteel | Set lunar, módulos de precisão aeroespacial |
| Solar Alloy | Placas refratárias, módulos térmicos e propulsão |
| Cryogenic Alloy | Componentes de refrigeração, supercondutores e set frio |
| Interplanetary Alloy | Traje multiambiente e peças de máquinas avançadas |
| Void Alloy | Catalisadores dimensionais, componentes de transmutação |
| Astral Alloy | Núcleos cósmicos, equipamento e síntese |
| Quantum Alloy | Computação, memória, estabilizadores de alta energia |
| Ascension Alloy | Equipamento supremo e objetivo final Ascension Star |

Aproveitar equivalentes nativos e IDs reais; composição e era conforme FASE_20_MATERIAIS.md e implementação. Avaliar usos em MekaSuit/Meka-Tool/Digital Miner/Atomic Disassembler, Draconic, AE2 e máquinas espaciais somente como integração futura inativa se exigirem overrides compartilhados. Preservar ideias de exploração, automação após primeira descoberta, EMC balanceado e progressão sem circularidade. Fontes não validadas em survival (por exemplo Astralium em asteroides) não podem ser mascaradas por amostras gratuitas em produção. Não tocar worldgen ativo nem adicionar terreno/dimensões.

## 7. Indústria — máquinas multibloco com identidade própria

Inspecionar o que existe: controladores, blocos funcionais/casings, formação, máquinas legadas, receitas, energia, slots, automação, persistência, menus, JEI. Reaproveitar lógica e IDs sempre que possível. O objetivo não é trocar máquinas pequenas por uma pilha maior de blocos iguais, mas criar sistemas com função exclusiva e arquitetura reconhecível.

### 7.1. Sistemas prioritários e expansão proposta
As dimensões abaixo são referências de volume/forma (largura × altura × profundidade), não quotas nem blueprints obrigatórios. Dimensionar de acordo com função, acessibilidade, equilíbrio e custo de performance. Não preencher todos os espaços se uma câmara oca fizer mais sentido. Prioridade P0: concluir as três máquinas mostradas no estágio atual; P1/P2: avaliar lacunas, reaproveitar sistemas existentes ou propor expansão, implementar somente quando trouxer mecânica diferenciada e não duplicar o pack.

| Máquina | Volume sugerido | Identidade visual e construção pelo jogador | Função e produtos | Prioridade |
|---|---|---|---|---|
| Refinaria de Materiais Exóticos | 5×3×3 | Corpo alongado com câmara, tanques, tubos, visor e portas dedicadas | Refino/concentração de minérios exóticos, reagentes, catalisadores, subprodutos controlados, recuperação térmica real se já implementada | P0 |
| Montadora de Precisão | 5×3×3 | Linha com módulos de montagem, atuadores/braços voxelizados, trilhos/esteiras sugeridos e portas | Circuitos, núcleos, atuadores, motores, módulos de armadura/indústria; automatizar produção de peças necessárias | P0 |
| Ascension Fabricator | 7×7×7 | Megamáquina de endgame, núcleo central visível, estrutura/ramos de energia e câmaras de síntese | Consome componentes e ligas de vários domínios, produz materiais finais e componentes da Star. Não exigir a Star para fabricar a própria máquina | P0 — versão modular de tamanho viável |
| Fundição Avançada de Ligas | 3×3×3 | Câmara refratária, alimentação de materiais, reservatório/saída | Rotas de ligas próprias, fundição em lote; reutilizar máquinas existentes se já suficientes | P1 condicional |
| Câmara Criogênica | 3×3×3 | Isolamento, tanque de refrigerante, serpentinas, câmara clara | Resfriamento/estabilização de cristal e componentes térmicos, supercondutores ou catalisadores frios | P1 condicional |
| Reator de Fusão Experimental | 5×5×5 | Câmara de contenção, bobinas, núcleo energético | Energia e/ou processamento energético de alto tier com consumo e gargalos reais; justificar versus Mekanism/Powah/Draconic/MI/Oritech presentes | P2 condicional |
| Acelerador de Partículas | 7×3×7 | Anel/canal de aceleração, estações e núcleo | Catalisadores cósmicos/quânticos com custo coerente; não duplicar acelerador de outra tecnologia | P2 condicional |
| Sintetizador Arcano | Adaptar à função | Câmara híbrida tecnológica, símbolos originais contidos | Rota opcional de tecnologia + magia, sem forçar todos a dominar outro mod; reaproveitar se já existe | P2 condicional |

Não implementar reator, acelerador, fundição ou outras máquinas somente para cumprir contagem. Se a função for atendida por um mod existente, usar integração inativa ou transformar o conceito em um módulo útil das três máquinas prioritárias; preservar IDs já registrados e planejar migração/conversão de legados com segurança. Registrar decisão de cada máquina candidata (ativa / reaproveitada / módulo / pendente e motivo).

### 7.2. Formação e mecânicas industriais

- Controlador orientável, peças verificadas por padrão local, lista de blocos/componentes, montagem pelo jogador, identificação de blocos ausentes/incorretos na interface. Desativar formação se parte quebrar sem apagar inventário nem duplicar itens. Reconhecer controlador existente quando compatível e permitir migração do layout antigo.
- Entradas e saídas de itens, energia e fluidos quando a receita realmente precisar; separar input/output, aceitar automação normal, não criar produção gratuita. Diferenciar visualmente portas energéticas, portas de fluido, entradas e saídas de itens.
- Módulos de processamento/velocidade/eficiência configuráveis onde agreguem valor, com custos e trade-offs; processamento paralelo somente quando cada lote contabilizar insumos, energia e saídas individualmente. Sem upgrades infinitos ou loop de energia/reciclagem.
- Receita com entradas, catalisadores, quantidades, tempo, energia por operação e saídas, incluindo chance de subproduto se houver. Não prometer subproduto, refrigeração ou recuperação térmica apenas como texto.
- Se módulo opcional reduzir energia ou tempo, confirmar efeito real. Se tanque/fluido visível for apenas indicador, refletir estado real e não enganar sobre o armazenamento.
- Salvar inventários, fluido, energia, receita e progresso de forma segura; reinício, desmontagem, descarregamento de chunk, saída cheia e ausência de energia não podem gerar perdas silenciosas ou duplicação.
- Animações discretas de atividade: núcleo pulsando, luz de status, fluido/tanque, braço mecânico da montadora, indicadores de dissipação/refrigeração. Renderizar apenas o necessário, evitar animações em todos os casings, partículas contínuas excessivas e dependência de shaders. As geometrias devem ter leitura também quando a máquina desligar.
- Usar framework de multibloco existente (ex.: Modular Machinery Reborn se efetivamente instalado/suportado e adequado) ou lógica autônoma própria. Não alterar modlist ou adicionar dependências globais agora. Validar formação por evento/necessidade e cache local, não scan de todo espaço por tick; sem carregamento forçado de chunks.

### 7.3. Interface das máquinas — manter linguagem visual escura

A interface de refinaria mostrada tem estilo escuro com acentos teal. Aproveitar esse padrão, desenvolver variações coerentes de cor por máquina, não redesenhar menus do jogo ou do pack.

| Elemento | Comportamento esperado |
|---|---|
| Status de formação | Formada / parte ausente / orientação inválida / aguardando chunk, com indicação local clara |
| Estado operacional | Produzindo, pausada, sem energia, faltando insumo/reagente, receita inválida, saída cheia, etc. |
| Energia | Valor atual/capacidade, FE/t efetivo, consumo total por operação e efeitos dos upgrades |
| Progresso | Barra, lote, tempo restante calculado e receita/saída atual |
| Entradas/saídas | Configuração de faces onde suportada, identificação de slots e tanques, modo automação |
| Receitas | Acesso a categoria JEI própria ou guia útil; insumos, duração, custo, produtos/subprodutos reais |
| Upgrades | Slots, nível e descrição dos ganhos/custos; permitir consulta mesmo quando inativo |
| Eficiência | Mostrar recuperação térmica, refrigeração, velocidade e paralelismo somente se funcionais |
| Layout | Guia de montagem, lista de peças e visualização orientável simples quando viável, sem schematics externos |

Preservar tradução PT-BR/en-US, legibilidade em diferentes escalas de GUI, tooltips concisos, navegação previsível e foco em informação necessária. Sincronização cliente/servidor com dados autoritativos; não permitir criar energia/itens alterando visualmente um valor. Sem menus genéricos decorativos ou botões que não fazem nada.

### 7.4. Integração técnica com tecnologias do pack

A meta é permitir que as máquinas próprias encaixem em fábricas de verdade, não exigir que o jogador faça tudo manualmente.

- Mekanism: testar cabos de FE compatíveis, transporte de itens/fluidos se as capacidades reais permitirem; não alterar máquinas ou receitas Mekanism ativas.
- Create: testar transporte convencional de itens e/ou fluidos pelas interfaces disponíveis, sem exigir mudança na lógica de veículos ou geração. Receitas Create de terceiros permanecem inativas se forem override compartilhado.
- AE2: testar auto-crafting com os meios de importação/exportação e processamento externo que estiverem realmente disponíveis. Não adicionar sistemas paralelos de armazenamento nem modificar receitas AE2.
- Outros mods tech: aproveitar APIs e tags comprovadas (MI, Oritech, IE, Productive Metalworks, Powah etc. conforme registry) onde úteis. Nenhum suporte anunciado apenas por nome do mod.
- JEI: categorias/receitas próprias, inputs/outputs, energia/tempo/fluido, usos e subprodutos, layout ou link para guia de montagem quando integração suportar; não editar patches/mods JEI do Cauê.
- FTB Quests: preparar capítulos/quests de ensino só no overlay inativo e documentação própria neste momento. Ensinar montagem, orientação, energia, automação, upgrades, receita, obtenção e erros comuns. Não modificar as 1.336 missões ou qualquer hook ativo da atualização 0.9.1.

## 8. Ordem de execução (uma rodada contínua e incremental)

1. **Inspecionar e delimitar:** identificar branch/worktree, IDs, mudanças locais, contratos, design e assets reais. Tirar baseline do catálogo do projeto, screenshots existentes e estado de máquinas. Listar rapidamente as lacunas; não dedicar toda a sessão a relatório.
2. **Armaduras:** estabelecer direções específicas por família e modelar/remodelar geometria das nove linhas, preservando o Lunar e as paletas boas. Fazer um primeiro conjunto representativo de cada estilo e validar uso em jogo antes de finalizar lotes. Ajustar sprites de inventário.
3. **Ferramentas:** refinar formatos/proporções/cabos, corrigir modelos/transformações e concluir sprites existentes. Adotar 3D/animações seletivamente nas linhas avançadas. Conferir 72 básicas + Interplanetary e especiais existentes sem duplicar IDs.
4. **Materiais/acessórios:** refinar pontualmente, preservar blocos e acessórios aprovados; completar vínculos reais de receitas, habilidades e usos internos dos componentes. Classificar itens ativos vs integração futura. Eliminar redundância com conversão segura ou documentar legado.
5. **Máquinas P0:** verificar/aperfeiçoar/refazer layouts preservando dados, completar refinaria, montadora e fabricator ponta a ponta, ligar interfaces, automação e receitas próprias. Dar escala e personalidade, sem sacrificar desempenho. Avaliar P1/P2 somente após entregar o núcleo.
6. **Integração inativa:** preparar receitas OP/quests/EMC/compatibilidades exclusivamente em overlay próprio se necessárias. Documentar pontos que dependem do estado real da 0.9.1, não aplicar.
7. **Entrega e regressão:** rodar verificações agrupadas, corrigir resultados relevantes, produzir JAR independente e evidências. Não recomeçar fase ou passar automaticamente à publicação do pack.

## 9. Validação proporcional e critérios de aceite

### Visual e itens
- Folha de contato de ferramentas e peças, comparação antes/depois na mesma escala e fundo; incluir versão em escala de cinza para detectar recolorações.
- Capturas dos nove sets vestidos, frente/lateral/costas, iluminação normal sem shaders; alguns exemplos com movimento/poses e peças misturadas. Capturas de ferramentas em inventário, mãos e chão. Não usar render conceitual como prova de implementação.
- Confirmar registro/receita/uso dos equipamentos das oito famílias principais e quatro peças Interplanetary, além dos acessórios aprovados e especiais existentes. Fazer amostragem funcional das particularidades dos sets; confirmar efeitos ambientais de forma explícita quando prometidos.
- Materiais/ligas/componentes com matriz de uso e status. Se receita só existe no overlay pendente, não contar como uso ativo.

### Indústria
- Mostrar cada máquina P0 montada no jogo, GUI, entrada de energia/itens e saída do produto real. Demonstrar pelo menos uma receita útil por máquina; não apenas barra de progresso.
- Testar formação correta/incorreta, orientação, saída cheia, energia insuficiente, automação real, restart, desmontagem, sem duplicação. Verificar o efeito de upgrades e processamento paralelo caso implementados.
- Testar uma rota de automação com mods do pack no perfil isolado (Mekanism/Create/AE2 conforme viabilidade), registrar exatamente o que funcionou.
- Comparar receita/consumo/tempo/rendimento, formação e persistência. Evitar repetir baterias de testes idênticas em cada parâmetro.

### Compatibilidade
- Build do módulo, checagem de JSON/model/texture, registry e data/recipe sem erro relevante; iniciar cliente/servidor isolados quando disponíveis.
- Perfil de desenvolvimento/cópia de save com versão anterior do módulo: itens e máquinas existentes não desaparecem; mudança de layout explicado e dados preservados. Não retrogen automático.
- Verificar impacto incremental de modelos, emissivos, partículas e multiblocos sobre FPS, memória, JEI e MSPT; mesmo cenário antes/depois em perfil isolado, medição curta proporcional. Não reconfigurar o pack nem confundir resultados com benchmarks oficiais do Cauê.
- Se teste real não puder ser feito, indicar não testado e motivo. Não declarar gameplay validado só por build/boot ou screenshot.
- Git diff final limitado a áreas exclusivas. Qualquer proposta compartilhada fica inativa.

## 10. Entregáveis

- JAR atualizado do Ascension Core e instruções de instalação exclusivamente em perfil de teste; nenhum deploy, merge ou push automático.
- Assets/modelos e fontes autorais disponíveis para manutenção; IDs preservados, modelos 3D e texturas revisados.
- Catálogo com antes/depois do inventário, equipamentos vestidos e máquinas; screenshots do uso real, não apenas fotos conceituais.
- Lista objetiva de funcionalidades por máquina, guias de montagem, receitas/automação e indicação de cada expansão P1/P2 implementada, reutilizada ou adiada.
- Matriz de itens próprios e seu uso, cobertura de equipamentos, habilidades verificadas, custos, pendências de obtenção/integração.
- Changelog e relatório curto atualizado exclusivamente em docs F20 (PROGRESS_F20_GPT.md, FASE20_CONTRACT.md quando apropriado, FASE20_INTEGRATION.md ou equivalentes reais). Não editar documentos globais.
- Overlay inativo e lista de IDs/arquivos compartilhados a reconciliar depois que Cauê estabilizar a 0.9.1. Não alterar loot, construções, quests ou servidor dele durante esta rodada.
- Resumo final: o que estava implementado, o que mudou, evidências, limites, arquivos, efeitos sobre saves e decisões que dependem do Gabriel.

**Definição de pronto:** o jogador reconhece as famílias pela geometria e pela origem, tem vontade de conquistar equipamentos pela aparência e poder, consegue entender a função dos materiais, construir e automatizar máquinas que produzem recursos úteis, e a atualização paralela do Cauê permanece intocada. Se algo não for possível ou não estiver comprovado, declarar com clareza; não substituir uma funcionalidade real por um placeholder visual.
