# Project Ascension — Fase 20: revisão de qualidade do Ascension Core
## Briefing para continuar a implementação da Fase 20 no Codex

Este documento complementa e corrige os critérios de equipamentos, materiais, máquinas e assets da Fase 20 original. Trabalhe sobre o estado atual da implementação; não recomece o mod e não descarte código funcional. Esta é uma revisão de qualidade, não uma nova etapa da ordem original de execução.

### 1. Feedback do Gabriel, requisitos que prevalecem sobre o planejamento anterior

O jogador já examinou itens no jogo e observou:
- Itens e armaduras demasiado parecidos. As armaduras devem incorporar características do lugar onde o material é encontrado, e não apenas cores diferentes.
- Ferramentas com designs individuais interessantes, mas texturas visualmente estranhas/erradas. Corrigir o acabamento sem voltar a uma única silhueta recolorida.
- Certos minérios não possuem espada, picareta, machado e outras ferramentas básicas, ou armadura. O jogador quer coleções completas por minério.
- Os acessórios existentes agradaram: preservá-los visualmente, revisar apenas funcionamento, utilidade e equilíbrio.
- Máquinas aparentam ser somente um bloco: explicar e implementar seu papel industrial, com interfaces e multiblocos quando apropriados.
- Blocos de materiais têm textura agradável, porém muito semelhantes. Manter a qualidade atual e diversificar sua construção visual.
- Materiais e demais componentes parecem repetidos ou sem destino evidente; melhorar aparência, receitas, usos e propósito.

Não presumir que um bloco de máquina é funcional ou que uma textura está tecnicamente corrompida apenas por este relato. Inspecionar o que de fato foi implementado. A revisão externa consultou o planejamento e as branches remotas visíveis, mas não teve acesso aos assets/runtime locais desta implementação; portanto, o Codex deve comprovar os problemas e inventariar o material real antes de corrigi-los.

### 2. Limites de colaboração (obrigatórios)

Cauê está preparando a atualização 0.9.1 em outras branches: estruturas/terreno, máquinas/loot de salas, desempenho, UI/mapa, integração multiplayer e mundos existentes. Não tocar nessas áreas. Trabalhar apenas no módulo Java próprio existente da Fase 20 e na sua área exclusiva de integração inativa, conforme FASE20_CONTRACT.md. Não editar recipes/loot/quests/configs globais, schematics, estruturas, worldgen de terceiros, shaders, menu, mapa, otimizações, manifests compartilhados, servidor de produção ou arquivos de documentação globais. Não ativar overlays nem mesclar branches. Novos registros próprios e receitas internas podem ser testados em perfil isolado. Toda mudança de progressão compartilhada permanece como proposta/patch inativo até integração consensual pós-0.9.1. Manter IDs existentes e compatibilidade; não renomear/remover itens já registrados sem plano de migração. Não criar bosses, mobs ou novas dimensões.

## 3. Direção artística: uma coleção por origem, uma linguagem comum do mod

Identidade: pixel art original fiel ao jogo, materiais reconhecíveis, aparência trabalhada de mod premium. Todos os assets devem conversar entre si, mas cada família deve ser reconhecida por silhueta, padrão de superfície, contorno e detalhe funcional, mesmo em escala de cinza. Não copiar texturas de outros mods. Não usar recolor do mesmo template como execução final.

| Minério/linha | Conceito visual | Ferramentas | Armadura vestida | Bloco de armazenamento e matéria-prima |
|---|---|---|---|---|
| Ascendium | Metal monumental das profundezas, teal/grafite | Arestas robustas, cristais facetados em encaixes escuros, cabo industrial | Placas angulares reforçadas, encaixes cristalinos e peitoral de minerador tecnológico | Ladrilhos metálicos densos com veios turquesa irregulares; bruto de rocha angular |
| Abyssium | Engenharia abissal, azul profundo, acentos bioluminescentes | Cabeças arqueadas, curvas hidrodinâmicas, sulcos luminosos, cabo aderente | Visor de mergulho, segmentos de vedação, ombros arredondados e detalhes de nadadeiras sem comprometer leitura do equipamento | Camadas onduladas/estratificadas, junções de contenção; bruto azul escuro mineral com inclusões |
| Lunarium | Tecnologia lunar limpa, cinza/prata/lavanda | Cabeças reforçadas de instrumento espacial, geometrias segmentadas e juntas de precisão | Capacete astronauta com visor, fechos de pressurização, juntas e placas leves | Faces usinadas, poros/listras minerais e textura lunar fosca; amostras prateadas facetadas |
| Solarite | Forja de ambiente quente, cobre/dourado/âmbar | Cabeças com nervuras refratárias, arestas quentes, ranhuras de dissipação | Cerâmica refratária, placas sobrepostas, grelhas térmicas, visor âmbar | Metal e cerâmica escura com juntas quentes, não uma textura inteiramente laranja; mineral vitrificado |
| Cryonite | Frio, cristal, branco/ciano/azul | Gumes cristalinos facetados, cabos isolados, pontas claras | Isolamento em camadas, viseira cristalina, placas geométricas e detalhes congelados | Cristal translúcido na aparência, facetas irregulares e inclusões; bruto cristalino assimétrico |
| Voidium | End, obsidiana/violeta, rarefação espacial | Lâminas com vazios/entalhes controlados, cabo firme e detalhes de contenção | Placas escuras assimétricas, contornos invertidos, visor estreito e núcleo dimensional | Cavidades/padrões de pedra exótica, detalhes violeta contidos; fragmento escuro irregular |
| Astralium | Matéria de asteroides, índigo/prata, brilho cósmico | Arcos e lâminas estelares de contorno nítido, incrustações metálicas pontuais | Carapaça meteórica de placas metálicas, trilhas estelares e visor celeste | Faces meteóricas facetadas, inclusões brilhantes raras; fragmento meteorítico com crosta quebrada |
| Ascension Alloy | Síntese de todas as linhas, branco/dourado/grafite | Formas refinadas, anéis/encaixes com pequenos acentos dos ramos | Armadura final modular, motivos combinados com hierarquia visual, sem arco-íris caótico | Núcleo central e faces de metal de alta precisão, detalhes de síntese |

Conceitos propostos, não assets já implementados nem promessa de efeitos ambientais. Pode refiná-los mantendo diferenciação e tema. Aplicar também às ligas: distinguir chapa laminada, liga fundida, liga cristalina, compósito, pastilha eletrônica, cristal e catalisador. O bloco de uma liga artificial deve parecer fabricado; não aparentar minério natural. Cada liga deve ter padrão próprio ou um híbrido legível dos materiais que a compõem.

### 3.1. Ferramentas: corrigir o problema observado, sem matar a criatividade
- Cada tipo precisa ser reconhecível pela função: picareta com cabeça transversal/pontas, machado com lâmina de corte, espada com guarda e empunhadura, pá com concha, enxada com cabeça específica. Não basta aumentar o sprite ou girar a figura.
- Conferir transparência, alinhamento, proporção, espessura, contorno, sombras consistentes, contraste, recorte de pixels, bordas e pixels soltos. Evitar gradientes borrados, serrilhados artificiais, ruído, sombras que tornam o cabo invisível e uso indiscriminado de emissividade.
- Usar resolução coerente com os assets do próprio pack. 16×16 ou 32×32 bem resolvidos são preferíveis a uma coleção de imagens enormes. Tamanhos especiais justificáveis por modelos realmente diferenciados. Não aplicar upscale automático ou converter ilustrações grandes em sprites sem retoque.
- Validar modelo/parent, texturas, transformações de primeira e terceira pessoa, inventário, mão principal/secundária e item dropado. Conferir alinhamento com a mão, orientação da lâmina e escala em combate; corrigir a causa técnica, se houver. Modelos especiais/3D apenas se a leitura e custo forem bons.
- Fazer um protótipo completo de cada família, gerar uma folha de contato e verificar no jogo antes de replicar em todos os itens. Depois concluir toda a coleção na mesma execução, sem aguardar um ping a cada item. Se houver uma decisão estética realmente bloqueante, apresentar opções em conjunto.

### 3.2. Armaduras: item no inventário e aparência vestida são entregas distintas
- Cada uma das sete linhas deve ter capacete, peitoral, calças e botas visualmente coerentes. O sprite de inventário precisa representar a peça vestida.
- Alterar detalhes de geometria e distribuição das placas, não apenas a paleta. Usar modelos/recursos suportados pela versão do loader; respeitar animações vanilla, braços e pernas, perspective e clipping. Se modelos customizados completos forem impraticáveis, variar textura, visor, camadas, recortes e silhuetas suportadas primeiro.
- Usar brilho/overlays somente quando agregarem reconhecimento; sem emissividade exagerada ou dependência de shaders para aparência correta.
- Capturar frente, costas e lateral de todos os sets em boneco/jogador real. Testar peças misturadas, encantadas e acessórios relevantes. Manter compatibilidade com o servidor e evitar renderer pesado.

## 4. Catálogo de equipamentos — requisito de cobertura

A exigência atual substitui a meta anterior de 4–6 famílias incompletas. Cada minério natural deve originar um set completo e acessível quando a linha for desbloqueada. Pode usar sua matéria refinada ou liga representativa (ex.: Lunarium → Lunasteel) sem duplicar conjuntos equivalentes para minério bruto e sua liga. A tabela abaixo expressa coleções, não exige IDs específicos; preservar os IDs já criados e mapear o que falta.

| Linha | Picareta | Machado | Espada | Pá | Enxada | Capacete | Peitoral | Calças | Botas |
|---|---|---|---|---|---|---|---|---|---|
| Ascendium | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Abyssium | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Lunarium | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Solarite | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Cryonite | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Voidium | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Astralium | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Ascension Alloy (final) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |

São 63 peças básicas nas sete famílias e 9 na final, total de 72 incluindo as que já existam. As demais ligas artificiais não precisam de nove itens repetidos: devem ter uso funcional claro em equipamentos, upgrades, máquinas, energia ou componentes. Se houver sets adicionais já funcionais, preservar e avaliar se têm nicho em vez de removê-los. Protótipos de martelo, brocas, multitools, armas especiais e equipamentos já existentes são adicionais, não substitutos das cinco ferramentas clássicas.

### 4.1. Identidade mecânica e equilíbrio
Uma linha não deve ser universalmente melhor que a anterior. As especializações a seguir são propostas prioritárias; implementar com mecânica real e verificada, não apenas lore. Preferir bônus simples e úteis usando atributos/eventos compatíveis. Se integração ambiental não for suportada, entregar uma habilidade vanilla coerente e explicar a limitação.

| Linha | Especialidade | Exemplos de mecânicas a avaliar |
|---|---|---|
| Ascendium | Mineração/domínio industrial geral | Alta durabilidade e velocidade em rocha; armadura robusta sem invulnerabilidade |
| Abyssium | Oceanos | Mineração subaquática eficiente, mobilidade de nado/respiração controlada e utilidade de combate aquático; não tornar submarino inútil |
| Lunarium | Expedicionário espacial | Menor custo de desgaste em trabalho prolongado; mobilidade e resistência de impacto; oxigênio apenas com integração funcional |
| Solarite | Calor/energia | Resistência parcial a fogo/calor quando suportada, combate com efeito térmico moderado, ferramenta para ambientes quentes |
| Cryonite | Frio/controle | Resistência a congelamento, controle breve e moderado de inimigos, mineração eficiente de gelo; evitar stun infinito |
| Voidium | Mobilidade/utilidade dimensional | Modo de retorno curto ou proteção de queda com custo/cooldown, sem burlar dimensões/claims; reparo adequado |
| Astralium | Engenharia cósmica | Boa eficiência energética, bônus de mineração/ataque de alto tier, modos avançados limitados por energia e permissões |
| Ascension | Síntese final | Seleção limitada de habilidades dos ramos, alto poder conquistado, custo de operação e limites explícitos |

Definir estatísticas reais comparadas ao equipamento existente do pack, não números inventados como se fossem finais. Cada peça deve ter receita, reparo/recarga, durabilidade/energia, enchantability, tier, tooltip e efeitos reais. Bônus de set completo opcionais, sem acumular invulnerabilidade ou abusar de Curios/Apotheosis. Ferramentas de área respeitam Silk Touch/Fortune, harvest tier, claims, desgaste e limites; comparar com Ultimine. Recursos de mineração/viagem não podem exigir a ferramenta feita com o próprio minério inacessível. Trajes básicos permanecem disponíveis antes da primeira expedição.

## 5. Materiais, ligas, blocos e componentes: acabar com itens sem propósito

Inventariar TODOS os registros próprios: minérios naturais, bruto/pó/cristal/lingote, blocos, ligas, placas, hastes, engrenagens, intermediários, componentes raros, acessórios e máquinas. Para cada ID, registrar nome, categoria, origem, era, usos reais (IDs de receitas), processamento, quantidade consumida, automação, reciclagem, status e textura. Classificar: utilizável agora / aguardando integração compartilhada / incompleto / redundante / legado. Não contar compactação/descompactação como aplicação de gameplay. Não inventar usos inexistentes. A tarefa inclui implementar as lacunas próprias, não apenas documentá-las.

Metas:
- Cada minério natural: conjunto completo, pelo menos uma aplicação industrial relevante e uma aplicação cruzada duradoura fora do próprio set.
- Cada liga: aplicação principal e outra aplicação útil (preferencialmente consumidora, não ciclo); alvos que dependem de overrides 0.9.1 ficam em overlay inativo e claramente distintos de usos ativos.
- Cada componente intermediário: pelo menos uma receita alcançável de produto útil; para componentes comuns, preferir reutilização em mais de uma cadeia. Se for redundante com item equivalente do pack, reaproveitar ou descontinuar de modo seguro em vez de adicionar filler. Legados já registrados continuam íntegros e têm rota de conversão se apropriado.
- Cada bloco de armazenamento: compactação/reversão honesta, textura original própria, dureza/harvest/drop adequados, comportamento físico coerente. Não usar blocos novos apenas para inflar catálogo; não adicionar famílias arquitetônicas nesta revisão.
- Cryonite pode ser cristal, Voidium fragmento e Astralium compósito, em vez de sete lingotes idênticos. Manter formas metalúrgicas onde fazem sentido; diferenciar as matérias por faceta, crosta, inclusão, porosidade e acabamento.
- Nomenclatura PT-BR/en-US consistente, abas lógicas (materiais, ligas, equipamentos, máquinas, componentes, acessórios), tooltips curtos sobre obtenção e uso. JEI deve encontrar receitas e usos; tooltips/quests isoladas complementam, não substituem a implementação.

### 5.1. Funções propostas para as ligas (adaptar aos IDs e máquinas reais)
| Liga | Uso próprio sugerido | Integrações futuras (condicionais; não alterar pack ativo) |
|---|---|---|
| Reinforced Steel | carcaça reforçada/engrenagem pesada | maquinário industrial intermediário |
| Aerospace Alloy | atuadores/isolamento de casco | componentes de nave após auditoria |
| Ascendium Alloy | ferramentas e controlador industrial | Atomic Disassembler, Digital Miner |
| Abyssal Alloy | armadura/equipamento abissal, câmara selada | máquinas submarinas e contenção |
| Lunasteel | linha lunar e núcleo aeroespacial | trajes/foguetes posteriores ao pouso inicial |
| Solar Alloy | equipamento térmico e câmara refratária | reatores/propulsão, Powah alto tier |
| Cryogenic Alloy | equipamento frio e módulo de refrigeração | supercondutores/processadores e energia |
| Interplanetary Alloy | componentes industriais de ambientes extremos, montagens | MekaSuit avançada, upgrades espaciais |
| Void Alloy | set dimensional/catalisador de transmutação | teletransporte e armazenamento avançados |
| Astral Alloy | set cósmico e núcleo de síntese | Meka-Tool, Draconic avançado |
| Quantum Alloy | processador quântico e módulos de síntese | armazenamento/energia de endgame |
| Ascension Alloy | set final, domínio final e síntese | Star e receitas finais seletivas |

O sistema não pode ficar dependente de um recurso sem obtenção survival validada (Astralium, por exemplo). Não criar atalho gratuito para fingir que essa cadeia está pronta. Descrever a fonte pendente e manter seu ensaio em perfil de desenvolvimento.

## 6. Máquinas: transformar controladores/blocos em sistemas industriais reais

Antes de decidir, inspecionar cada bloco já registrado: model/blockstate, block entity, menu, recipe type, recipe serializer, lógica server-side, armazenamento, energia/capacidades, automation, JEI, persistência. Distinguir controlador, casing, bloco funcional de máquina e item decorativo. Um controlador de multibloco pode perfeitamente ser um único bloco; o problema é se não tiver estrutura/relação industrial funcional.

Priorizar três máquinas com funções e silhuetas diferentes, aproveitando o que já foi escrito e os recursos da versão instalada. Não duplicar máquina existente de outro mod apenas por estética. Os layouts abaixo são objetivos de gameplay, não dimensões obrigatórias nem estruturas geradas no mapa:

| Sistema | Layout construído pelo jogador | Entradas/processo/saídas | Por que existe |
|---|---|---|---|
| Refinaria de Materiais Exóticos | Corpo de 3–5 blocos de largura, câmara central, entradas, saídas, energia, módulos opcionais | Amostra/pó exótico + reagente/catalisador + energia → material refinado/porção de subproduto balanceado | Processamento e concentração dos recursos planetários; automação depois da descoberta |
| Montadora de Precisão | Linha de montagem alongada com controlador, módulos de processamento e portas I/O | Placas/ligas + circuito/componente + energia → atuadores, módulos e componentes de engenharia | Fabricação automatizada de componentes realmente usados por ferramentas e máquinas |
| Ascension Fabricator | Montagem final de câmara central, núcleos periféricos e módulos de energia/controle | Ligas avançadas e núcleos de domínio + energia → liga/síntese final, componentes da Star | Objetivo industrial de endgame que reúne os ramos da aventura e tecnologia |

Fundição avançada, acelerador de partículas, sintetizador arcano e demais registros existentes: verificar lacunas versus mods atuais; se possuírem função distinta, concluir. Se forem duplicações, reaproveitar como módulo, controlador ou integração futura de modo compatível; jamais apresentar como máquina pronta um bloco sem funcionalidade. Não criar mais controladores vazios. Não exigir máquina para fabricar o componente que desbloqueia sua própria primeira construção.

Requisitos técnicos de cada máquina ativa:
- Forma/blueprint orientável e lista de blocos para multibloco, validação de formação e mensagem de erro indicando parte ausente, sem templates do mundo ou schematics externos. Permitir montagem pelo jogador. Cores, portas e perfis visuais específicos (refinaria com tanques/câmara; montadora com mecanismos de precisão; fabricator com núcleo e estrutura de síntese).
- Interface mostrando energia armazenada, slots/fluido quando necessário, progresso, receita, falta de entrada/energia/espaço de saída, condição de formação. Não criar GUI só decorativa.
- Receitas reais, JEI exibindo insumos/tempo/energia/saídas, pelo menos um caminho normal de obtenção dos blocos. Usar máquinas instaladas como alternativa onde fizer sentido.
- Automação de entrada e saída, consumo real de itens/energia, persistência de inventários e progresso no restart, sem duplicação quando desmontado/quebrado, bloqueio em saída cheia, sem perda silenciosa.
- Usar APIs e framework já presentes quando apropriado, incluindo Modular Machinery Reborn se suportar o necessário; não alterar dependências globais nem inventar APIs. Lógica server-side, renderização leve, sem scan global por tick, sem force-load de chunks, sem partículas contínuas pesadas.

## 7. Acessórios e itens especiais
Manter a estética dos acessórios aprovados. Para cada acessório e item especial, informar slot, efeito, passivo/ativo, acionamento, cooldown/energia/durabilidade, obtenção, receita e exemplo de uso. Verificar Curios e stacking, duplicações com mods existentes e casos de abuso. Melhorar apenas os sprites cuja leitura esteja ruim. Não multiplicar acessórios sem necessidade. Nenhum texto deve afirmar habilidade não implementada.

## 8. Execução, evidências e entrega
1. Revisar o checkout real do Codex (inclusive mudanças não commitadas). Comparar contra o briefing da Fase 20 e este. Listar arquivos/hashes, estado de implementação e divergências; não sobrescrever trabalho alheio. Criar checklist objetivo dos itens faltantes e assets problemáticos na documentação exclusiva.
2. Arte: construir referências originais internas, preservar os melhores sprites atuais, produzir folhas de contato antes/depois organizadas por família e categoria. Conferir tamanho de inventário e equipamento vestido no jogo. Se o problema for de JSON/modelo em vez de arte, corrigir a causa. Validar em iluminação normal e sem shaders.
3. Completar sets dos sete minérios + final, receitas, atributos e especializações. Completar/revisar ligas, materiais, blocos e componentes com propósito verificável. Priorizar equipamentos e materiais existentes antes de inventar adicionais.
4. Implementar/concluir as máquinas prioritárias de ponta a ponta. Se alguma depender de integração compartilhada, deixar patch inativo, testar no perfil isolado e sinalizar limitação com precisão. Não deixar a tarefa terminar com placeholders apresentados como conteúdo funcional.
5. Entregar relatório de antes/depois com contagem de registros e recursos completos por família, matriz de usos de itens, screenshots de equipamentos e máquinas, instruções de montagem/uso e captura de receitas reais. Atualizar apenas docs exclusivas F20.
6. Build do JAR próprio e testes agrupados proporcionais: registry/assets/receitas sem erro; inventário e arma em mão; armaduras vestidas; funcionamento básico de cada linha; fabricação e automação de máquina; persistência e prevenção de duplicação; teste cliente/servidor em ambiente isolado, se disponível. Não trocar metade do projeto para otimizar testes nem repetir a mesma bateria a cada sprite. Reportar "não testado" onde não foi executado.
7. Preparar JAR revisado, changelog, pacote de integração inativo e caminho para revisão do Gabriel. Preservar as branches do Cauê, não publicar/mesclar/deployar sem solicitação. Não declarar toda a Fase 20 finalizada caso fontes, receitas, integração ou gameplay real ainda estejam pendentes.

### Definição de pronto
- O jogador distingue as famílias à primeira vista e reconhece todas as ferramentas por função.
- Cada uma das sete linhas de minério e a linha final apresenta cinco ferramentas clássicas e quatro peças de armadura, com receitas e atributos reais; possíveis bloqueios de obtenção são declarados.
- Blocos e materiais têm identidade de forma/superfície e não apenas mudança de cor.
- Todos os itens próprios têm uma função implementada ou dependência/estado pendente explícito; nenhum item de produção é mostrado como útil apenas porque possui um nome e tooltip.
- Máquinas ativas cumprem as funções anunciadas, e seus controladores fazem sentido no sistema de montagem.
- Os acessórios aprovados foram preservados e a atualização 0.9.1 do Cauê continua intocada.
