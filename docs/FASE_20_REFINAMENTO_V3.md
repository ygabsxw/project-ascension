# PROJECT ASCENSION — Fase 20: Refinamento V3
## Redesign de ferramentas e materiais + sistema de equipamentos modulares e inquebráveis
**Briefing de execução para o Codex do Gabriel — 31/12/2026**

## 0. Missão, contexto e prioridade

Continuar a partir do Ascension Core atualmente desenvolvido (as últimas capturas mostram a versão 0.20.2-dev). Não reiniciar o mod, não descartar trabalho funcional e não refazer a V2 inteira. Esta revisão complementa FASE_20_MATERIAIS.md, FASE_20_REVISAO_ASCENSION_CORE.md e FASE_20_REFINAMENTO_V2.md. Em caso de divergência visual, prevalece a aprovação/reprovação mais recente do Gabriel registrada aqui. O isolamento da atualização 0.9.1 permanece obrigatório.

A V2 melhorou drasticamente os modelos vestidos, os sprites de armadura e as três montagens industriais. O Gabriel aprovou as armaduras atuais e pediu para **não alterar sua aparência**. Ainda desaprovou o desenho de várias ferramentas convencionais (algumas difíceis de reconhecer), os minérios muito semelhantes, os blocos de minério/armazenamento e os lingotes. Além disso, aprovou a ideia de um sistema de armaduras e ferramentas modulares e inquebráveis, com evolução comparável em importância à de equipamentos avançados de modpacks tecnológicos, porém com implementação, visual e mecânicas autorais.

As capturas são evidência da apresentação visual, não comprovam registros, receitas, habilidades, fontes naturais, segurança de saves, integração ou execução das máquinas. O Codex deve conferir a implementação real local, inclusive alterações não commitadas, antes de modificar.

**Execute de fato.** Não entregar apenas um plano, relatório, catálogo de itens fictícios ou uma demonstração visual vazia. Implementar em lotes coerentes, priorizar resultados jogáveis, testar proporcionalmente e reutilizar o que já funciona. Evitar verificações repetitivas de horas para cada sprite. Não pedir autorização individual para cada asset; decisões de design não bloqueantes podem ser tomadas dentro desta especificação. Se faltar API ou houver conflito compartilhado, entregar o restante e indicar a limitação exata.

### 0.1. Escopo visual congelado e mudanças prioritárias

| Área | Decisão V3 |
|---|---|
| Nove armaduras V2, incluindo Interplanetary | **Congelar aparência**, modelos vestidos, geometria e texturas de inventário aprovadas. Só corrigir defeito técnico concreto sem descaracterizar. Novas funcionalidades não implicam novo design. |
| Acessórios existentes | Preservar a estética aprovada; validar função e equilíbrio. |
| Três máquinas V2 (Refinaria, Montadora, Fabricator) | Preservar a direção visual e aproveitar os modelos e layouts; aprofundar função/automação e animações pontuais. |
| Broca e multiferramenta 3D | Preservar a identidade e o modelo em modos simples/3×3; ampliar mecânicas de forma coerente. |
| 40 ferramentas convencionais | **Redesign individual das que não atingirem a qualidade esperada, revisando todas.** Reconhecimento funcional acima de formas exóticas. |
| Minérios, blocos brutos e refinados | Redesign individual. Não limitar a recoloração dos padrões antigos. |
| Lingotes/refinados, ligas, billets e componentes | Redesign prioritário e revisão de utilidade. |
| Amostras | Preservar recipiente padronizado quando for realmente a mesma categoria; diferenciar conteúdo/amostra e leitura do item. |
| Progressão funcional | Implementar módulos, indestrutibilidade, sistema de energia, estação de modificação, usos de materiais e integração própria. |

Não adicionar novas linhas de minério, novos bosses, mobs ou dimensões, nem multiplicar coleções só por quantidade. Manter os sete materiais naturais (Ascendium, Abyssium, Lunarium, Solarite, Cryonite, Voidium e Astralium) e as funções de ligas já planejadas. A imagem V2 mostra 40 ferramentas clássicas, 32 peças das oito linhas de set e quatro peças Interplanetary (76 sprites); conferir a cobertura no código. Itens especiais e acessórios são adicionais.

## 1. Contrato de não interferência — atualização 0.9.1 do Cauê

Cauê usa Claude nas branches da atualização 0.9.1. As frentes relatadas pelo Gabriel incluem terreno e estruturas modulares, geração e acesso de construções, máquinas e loot em salas/barris, progressão compartilhada, desempenho de RAM/JEI, menu/mapa/JourneyMap/shaders, multiplayer e preservação de mundos existentes. Não confundir com a Fase 19 e não presumir que um commit antigo ainda seja o head atual. A V3 não é tarefa do Cauê.

### 1.1. Regras obrigatórias

- Começar verificando git status, branch/worktree, diff e contrato de ownership real. Trabalhar na branch existente do Gabriel, ou worktree independente derivada dela, com alterações locais intactas. Não trocar de branch à força, resetar, limpar ou sobrescrever trabalho de terceiro.
- Escrever **somente** no módulo Java próprio Ascension Core (ascension-core/ ou caminho efetivo confirmado), seus assets/data/receitas próprias, área exclusiva de testes/documentação F20 e overlay inativo de integração (phase20-integration/ ou equivalente confirmado).
- **Proibido modificar** estruturas NBT, schematics de players/veículos, catálogos de construções, cidades, terreno, geração/spacing/biomas/dimensões/asteroides ativos, loot de estruturas e barris, receitas globais/KubeJS ativos, FTB Quests e gates ativos, patches de boss/EMC ativos, manifests/locks/configs compartilhados, otimização de RAM/JVM, patches JEI globais, menu/mapa/shaders, configs de rede/Packet Fixer, Gradle raiz, servidor hospedado, documentação global e release 0.9.1.
- A estação de modificação e as máquinas aqui são blocos funcionais próprios, montados pelo jogador. Não incluir em mapas, loot de salas, worldgen, schematics ou projetos arquitetônicos. Uma galeria artística/local de teste não deve virar estrutura distribuída nem arquivo de geração.
- Não alterar arquivos ou comportamento nativo de mod terceiro. Integrar via API/capacidade pública compatível já instalada, tags próprias e configuração exclusiva; caso contrário, preparar proposta em overlay inativo. Não instalar novas dependências no pack ativo.
- Preservar resource locations, IDs, inventários, item stacks, encantamentos, dados persistidos, capacidades e registros anteriores. Redesign visual nunca exige renomear item/bloco. Migração de componentes/dados deve preservar os itens existentes.
- Não mesclar, publicar, empurrar commits, fazer deploy, ativar overlays ou distribuir nova versão no server/pack principal automaticamente. Entregar artefato de teste independente. Não depender do fim da 0.9.1 para implementar as partes próprias.
- Antes de concluir, checar git diff contra allowlist e alterações locais preexistentes. Se surgir interseção, parar apenas a edição conflitante, preservar trabalho do Cauê e registrar proposta fora da área ativa.

### 1.2. Riscos de integração e mitigação

| Risco | Decisão agora |
|---|---|
| Novos módulos/receitas mudam valor de loot e equipamentos de salas | Não editar loot/receitas/quests/gates existentes. Inventariar quais itens seriam afetados e reconciliar depois da 0.9.1. |
| Indestrutibilidade e módulos tornam equipamentos de outros mods obsoletos | Aplicar sistema apenas aos equipamentos próprios. Compatibilidade seletiva de receitas OP em overlay, não alterar equipamentos nativos. |
| Voo, teletransporte, mineração em área contornam eras, claims ou dimensões | Lógica autoritativa, respeitar permissões, gates e fontes reais, integração condicional; não liberar um bypass por falta de API. |
| Modelos/efeitos, categorias JEI, energia por tick e sync aumentam custo | Reutilização/cache, render leve, dados pequenos, eventos locais e validações específicas. Não mudar otimizações/configurações do Cauê. |
| Dados modulares afetam saves/clientes | Versionar dados, migração compatível e ensaio em perfil isolado/cópia de save; não acessar mundo real. |
| Receitas dependentes de Astralium ou outro minério sem fonte survival comprovada | Marcar obtenção pendente e testar em ambiente de dev. Sem gerar terreno novo, loot atalho ou material gratuito no pack principal. |

Branches distintas reduzem colisão de arquivos, mas **não garantem ausência de conflito de gameplay**. Entregar lista de IDs, receitas, efeitos, dependências, custo incremental e decisões pendentes para integração consensual pós-0.9.1.

## 2. Redesign artístico — ferramentas convencionais

O problema mais importante de ferramentas é a legibilidade. Algumas parecem chaves, cetros ou objetos indefinidos. Evitar forçar identidade a ponto de deixar a ferramenta irreconhecível. Usar convenções visuais do Minecraft como referência de função, sem copiar sprites de outros mods ou reproduzir seus assets.

### 2.1. Formas que precisam funcionar em escala de inventário

| Tipo | Critério de desenho e correção |
|---|---|
| Picareta | Cabeça transversal com pontas e haste evidente; sem cabeças arredondadas que pareçam machado ou forma de foice excessiva. Variar corpo robusto, gume refinado, junta e encaixe mineral. |
| Machado | Lâmina de corte real, com gume, nuca e cabo. Evitar argola, chave, lâmina redonda sem face de corte ou formato de cetro. Solar e Abyssal merecem revisão especial. |
| Espada | Lâmina, empunhadura, guarda e ponta reconhecíveis. Preservar bom acabamento das existentes, variando comprimento, largura, guarda, contrapeso e material. |
| Pá | Concha larga/placa de escavação com ombros e encaixe; não colher fina, joia na ponta ou lança. |
| Enxada | Cabeça curta transversal, gume definido e forma de capina distinta de picareta; não copiar a cabeça do machado. |
| Cabos | Variar empunhadura, isolante, reforços, segmentos, juntas, contorno e comprimento. Evitar o mesmo cabo diagonal recolorido. |

### 2.2. Direção de cada coleção (sem mudar as armaduras)

| Linha | Instrução visual individual |
|---|---|
| Ascendium | Ferramentas robustas de mineração, metal grafite e veios turquesa, juntas mecânicas bem desenhadas. |
| Abyssal | Perfis compactos e hidrodinâmicos sem perder o formato funcional, empunhadura aderente, azul profundo e sulcos claros discretos. |
| Lunar | Instrumentos de exploração espacial, metal prata/lavanda, encaixes usinados e cabo de alta precisão. |
| Solar | Lâminas refratárias, nervuras térmicas e metal cobre/âmbar; machado com corte nítido, não argola incandescente. |
| Cryogenic | Gumes facetados de cristal presa a um cabo isolado; cristais não podem ocultar a forma da ferramenta. |
| Void | Entalhes, recortes e gumes escuros com pequenos detalhes de contenção; evitar silhueta de objeto amorfo. |
| Astral | Material meteórico, detalhes estelares contidos, estruturas cristal-metálicas elegantes. |
| Ascension | Forma final mais refinada e tecnológica, branco/dourado/grafite, núcleo localizado e melhor acabamento. |

### 2.3. Método de produção

1. Fazer inventário dos 40 sprites/modelos clássicos e separar aprovados, corrigíveis ou inadequados. Trabalhar **asset por asset**, em lotes organizados por família ou tipo, não aplicar um template geométrico único e recolorir 40 itens.
2. Construir primeiro uma silhueta legível em preto e branco, definir cabeça/gume/cabo, depois aplicar detalhes próprios da família. Conferir contraste, luz, contorno e pixels transparentes; evitar ruído, gradientes borrados, sombras escuras que escondam a função e excesso de emissividade.
3. Preferir pixel art tradicional em 16×16 ou 32×32 conforme padrão do mod; outro tamanho apenas com justificativa. Usar desenho/modelagem autoral (Blockbench se já disponível, scripts específicos ou edição de pixel art). IA de imagem pode servir de referência se disponível e autorizada, com retoque individual; não depender dela.
4. Conferir sprites na escala real do inventário, folha comparativa colorida e cinza, primeira/terceira pessoa e ambas as mãos, item solto e moldura. Corrigir transformações e clipping sem destruir texturas boas. Um jogador deve reconhecer picareta, machado, espada, pá e enxada sem ler o nome.
5. Preservar modelos especiais 3D aprovados da broca e multiferramenta. Ferramentas clássicas podem ficar 2D. Modelos/estados diferenciados e animações de operação fazem sentido em itens tecnológicos de alto tier; evitar converter tudo para 3D pesado.

Concluir todas as famílias na mesma rodada conforme prioridade, mantendo os IDs originais. Antes/depois deve demonstrar melhoria real de desenho, não apenas mais cores ou elementos decorativos.

## 3. Redesign artístico — materiais, minérios e blocos

A folha V2 exibe sete linhas com minério, bruto, amostra, refinado, bloco bruto, bloco refinado, liga e billet, e linhas adicionais de liga/billet. As várias formas precisam ser distinguíveis e coerentes com a propriedade física fictícia do material. **A opinião mais recente do Gabriel sobre blocos e lingotes substitui a aprovação parcial anterior.** Preservar a cobertura/registro, mas melhorar radicalmente o visual onde necessário.

### 3.1. Identidade de cada minério

Não mudar blocos hospedeiros, regras de geração ou dimensão nesta rodada. Textura base deve casar com o host real já usado. Inspirar-se em formações minerais da natureza (veio, drusa, inclusão metálica, fissura, crosta, estratificação), sem copiar imagens ou texturas.

| Material | Minério na rocha / bruto | Refinado (lingote, cristal ou equivalente) | Bloco refinado de armazenamento |
|---|---|---|---|
| Ascendium | Depósitos metálicos angulares turquesa em rocha escura; bruto irregular com metal exposto | Lingote robusto industrial com bisel definido e canais sutis | Metal grafite/teal usinado, junções discretas, acabamento limpo |
| Abyssium | Veios sinuosos e inclusões azul profundo; bruto com estratos/crosta | Metal laminado, escuro com pequenas inclusões azuis | Placas densas em camadas, leves sulcos hidrodinâmicos, sem símbolos grandes |
| Lunarium | Fragmentos prateados em rocha lunar, poros/inclusões irregulares | Lingote prata/lavanda de alta pureza, acabamento fosco realista para pixel art | Painel metálico claro, arestas precisas, junta discreta |
| Solarite | Inclusões de cristal âmbar/metal vitrificado na rocha apropriada; bruto irregular | Lingote refratário cobre/dourado com traços de vitrificação | Faces de metal/cerâmica refratária, juntas térmicas apagadas e acentos localizados |
| Cryonite | Crescimento de cristais pontiagudos, facetas e veios frios | Cristal refinado prismático; não precisa ter forma de lingote | Bloco cristalino com facetas e profundidade controladas, sem mosaico caótico |
| Voidium | Fissuras escuras, cavidades e inclusões violetas em host existente | Fragmento dimensional estabilizado, invólucro ou metal exótico bem legível | Obsidiana/metal exótico polido, fissuras discretas ou junção de contenção |
| Astralium | Inclusões meteóricas, pontos minerais pequenos em crosta de corpo celeste existente | Lingote/compósito meteorítico, pequenas inclusões metálicas/estelares | Metal índigo facetado com acabamento cósmico sutil, sem textura de galáxia repetitiva |
| Ascension Alloy | Liga artificial; sem minério natural novo | Lingote branco/dourado refinado com detalhe próprio de síntese | Metal de alta precisão, branco/grafite/dourado com encaixes elegantes |

### 3.2. Blocos brutos, refinados, de liga e billets

- Bloco bruto: agregação de material irregular, fragmentos/diferentes facetas; não parecer placa fabricada. Bloco refinado: forma de armazenamento de material puro/compactado ou metal usinado/cristal estável. Billet/forma industrial existente: indicar produto de metalurgia/compactação, não ficha misteriosa. Manter IDs, receitas reversíveis corretas e funções anteriores.
- O jogador deve ter vontade de usar o **bloco refinado** na própria base quando tiver material sobrando. Priorizar superfícies limpas, contraste moderado, acabamento premium e textura que se repete bem. Evitar símbolos geométricos gigantes em todas as faces, listras enormes, mosaicos aleatórios, ruído de pixels e brilho exagerado.
- Usar top/side/bottom quando fizer sentido para um bloco fabricado; avaliar continuidade e repetição. Não é necessário que todos tenham a mesma borda ou o mesmo padrão de painel. Para cristal, transparência parcial só se suportada sem custo visual ou técnico alto; não tornar tudo translúcido.
- Fazer galeria exclusivamente local de arte: cubos individuais, parede 5×5, piso 5×5, combinação com blocos vanilla e de tecnologia já disponíveis em perfil de desenvolvimento. Verificar sem shaders, em diferentes luzes e escala de inventário. As galerias são cenas de verificação temporárias, não schematics/estruturas do pack.
- Não adicionar famílias arquitetônicas de paredes, portas, pisos, cascos ou conteúdo decorativo alheio à Fase 20. Aqui é melhoria de blocos de armazenamento e materiais funcionais existentes, não uma tarefa de construção.

### 3.3. Lingotes e ligas

Dar prioridade a sprites reconhecíveis com boa perspectiva, volume, arestas e espessura. Metal deve parecer metal, não ficha circular/pedra opaca; cristal pode permanecer cristal. Não transformar sete famílias no mesmo lingote recolorido.

| Liga planejada (usar IDs reais) | Direção de forma e função visual |
|---|---|
| Reinforced Steel | Barra grafite robusta, estrias/reforço discreto, metal estrutural |
| Aerospace Alloy | Barra leve usinada, prata, canais/recortes de precisão |
| Ascendium Alloy | Lingote composto metal-teal com encaixe reforçado |
| Abyssal Alloy | Placa laminada de contenção, bordas escuras e sulcos |
| Lunasteel | Metal prateado/íris lavanda, faces retas e limpas |
| Solar Alloy | Lingote refratário de liga cobre/âmbar, acabamento térmico |
| Cryogenic Alloy | Compósito metálico com inclusões/elementos cristalinos estáveis |
| Interplanetary Alloy | Barra composta de camadas metálicas visíveis, cobre e prata/teal |
| Void Alloy | Compósito escuro estabilizado, pequenas inclusões e recorte dimensional |
| Astral Alloy | Metal meteórico refinado, facetas e detalhes índigo/prata |
| Quantum Alloy | Pastilha/lingote de material de alta precisão, microdetalhe tecnológico |
| Ascension Alloy | Lingote supremo branco/dourado, síntese visual discreta dos ramos |

Refazer sprites próprios que efetivamente existirem; respeitar equivalentes nativos e decisões de deduplicação. Diferenciar refinado de liga e billet. Aparência de alto tier não depende de brilho excessivo.

### 3.4. Amostras, componentes e utilidade

- Se todos os recipientes forem a mesma cápsula de prospecção, preservar forma padronizada e diferenciar o conteúdo visível (cristal, fragmento, pó ou metal), pequenos marcadores e transparência/contraste. Se forem funções distintas, desenhar formas correspondentes.
- Circuitos/processadores devem lembrar eletrônica; capacitores, baterias e núcleos devem sugerir energia; engrenagens/atuadores/motores devem ter silhueta mecânica; placas, catalisadores, cristais e módulos devem ser reconhecíveis. Evitar sete recolorações de cada componente.
- Inventariar todos os registros próprios com origem, era, receita de obtenção, usos reais (IDs), automação, reparo/energia e status. Todo componente tem pelo menos um uso útil e alcançável, cada minério tem set e aplicações industriais duradouras, e cada liga tem um papel exclusivo claro. Compactação/descompactação não conta como uso fora da própria forma. Integrar receitas dos módulos para dar utilidade aos materiais.
- Não criar dezenas de intermediários artificiais apenas para fabricar os módulos. Reutilizar circuitos, núcleos, ligas e máquinas atuais. Se um item legado for redundante, preservar ID e planejar conversão segura. Não inventar usos em tooltip que o jogo não executa.

## 4. Sistema modular próprio: armaduras e ferramentas

### 4.1. Filosofia

Equipamentos devem evoluir sem obrigar o jogador a abandonar a armadura cujo visual ou especialização prefere. As famílias continuam possuindo propriedades naturais próprias. Módulos acrescentam especialização e conveniência, em vez de tornar todas iguais. Equipamentos topo de linha podem combinar ramos, mas continuam pagando energia em habilidades poderosas. **Inquebrável não significa invulnerável, energia infinita, voo gratuito, mineração sem custo ou resistência absoluta.**

O sistema deve funcionar nos equipamentos próprios existentes, preservando as armaduras V2 visualmente. Não copiar interface, assets ou código de MekaSuit, Draconic Evolution ou ATM. Inspirar-se apenas no conceito genérico de progressão modular e indestrutibilidade.

### 4.2. Capacidade e distribuição — proposta inicial calibrável

Capacidade é medida em **pontos de módulo**, não confundir com quantidade de slots físicos. Nas armaduras, cada peça possui sua própria capacidade e seus módulos; o total do set é a soma. Não guardar os mesmos módulos em quatro peças nem usar uma pool global invisível que se expande ao vestir uma peça avulsa. Proposta:

| Família | Capacete | Peitoral | Calças | Botas | Total | Cada ferramenta clássica |
|---|---:|---:|---:|---:|---:|---:|
| Ascendium | 1 | 1 | 1 | 1 | 4 | 2 |
| Abyssal | 1 | 1 | 1 | 1 | 4 | 2 |
| Lunar | 1 | 1 | 1 | 1 | 4 | 2 |
| Solar | 1 | 2 | 1 | 1 | 5 | 3 |
| Cryogenic | 1 | 2 | 1 | 1 | 5 | 3 |
| Interplanetary | 1 | 2 | 2 | 1 | 6 | Não exigir nova coleção; usar se ferramenta própria já existir |
| Void | 2 | 2 | 2 | 1 | 7 | 4 |
| Astral | 2 | 3 | 2 | 1 | 8 | 4 |
| Ascension | 3 | 3 | 3 | 3 | 12 | 6 |

Os números preservam os totais propostos na conversa, com uma decisão de design: Ascendium começa com 4 pontos de set em vez de 3, para que nenhuma peça fique sem capacidade modular. Ajustar distribuição se impedir função importante, mantendo pelo menos 1 ponto por peça; registrar alterações e exibir valores na GUI.

- Módulos comuns consomem 1 ponto, fortes 2, excepcionais 3 conforme tier. Cada módulo tem compatibilidade de slot/peça e tipo de ferramenta. Não permitir instalar um módulo em peça sem sua capacidade, nem somar pontos livres de outra peça por baixo dos panos.
- Capacidade/tier independentes de encantamentos. Módulo repetido só acumula se explicitamente permitido, com teto global. Bônus de atributos jamais acumulados sem limite. Peças mistas: efeitos válidos de cada peça e limite de grupo por jogador, não ativar bônus de set sem ter as peças correspondentes.
- Ferramentas especiais (broca, martelo, multiferramenta) têm capacidade própria a calibrar (ex.: 4–6 intermediárias, 8 no topo). Não exigir novas ferramentas Interplanetary apenas por tabela. Expansões de capacidade, se úteis, devem ter limite por tier e não elevar qualquer conjunto ao teto final sem custo/trade-off.
- Efeitos básicos naturais gratuitos podem permanecer como já implementados. Módulos equivalentes não duplicam o mesmo benefício. Ascension comporta diversidade/tier máximo e possui sinergia real sem concentrar todos os módulos ao mesmo tempo.

### 4.3. Tiers de módulos e balanceamento

| Tier | Desbloqueio conceitual | Proposta |
|---|---|---|
| I — Básico | Indústria/digital com materiais iniciais | Pequenos ganhos e conveniência; construir a primeira estação com recursos acessíveis |
| II — Avançado | Ascendium/Abyssal e indústria avançada | Ganhos moderados, módulos ambientais/automação quando acessíveis |
| III — Interplanetário | Lunar, Solar, Cryogenic e ligas correspondentes | Maior energia/eficiência, mobilidade e especialização avançada |
| IV — Cósmico | Voidium/Astralium/Quantum | Indestrutibilidade, escudos avançados e efeitos potentes controlados |
| V — Ascensão | Liga e cadeias finais | Versões finais seletivas e sinergias de alto tier |

Não obrigar cada tipo de módulo a ter cinco variantes. Priorizar versões que mudam gameplay: blindagem, escudo, recarga, eficiência e bateria podem ter tiers distintos; Silk Touch, indestrutibilidade e alguns toggles podem ser binários. Upgrade deve partir de módulo anterior ou rota equivalente, sem gerar cópias gratuitas. Receitas exigem materiais e máquinas realmente disponíveis naquele momento.

### 4.4. Módulos de armadura — catálogo a implementar

Efeitos, pontos e materiais abaixo são decisões iniciais de design, não resultados verificados. Cada módulo ativo deve ter receita, descrição, estado, compatibilidade, efeito real, custo, cooldown quando apropriado e condição de ativação. Não prometer efeito ambiental não reconhecido pelo mod instalado.

| Módulo | Material/rota principal | Peça preferencial / pontos | Mecânica e limites |
|---|---|---|---|
| Indestrutibilidade | Astralium/Astral Alloy, tier IV | Qualquer peça, 1 | Remove desgaste normal da peça; não reduz dano recebido. Custo de fabricação tardio, mas ocupa apenas 1 ponto para funcionar inclusive em peças iniciais. |
| Regeneração | Ascendium Alloy + componente bioenergético existente | Peitoral, 1–2 | Cura moderada com custo real e intervalo; não ressuscita nem acumula regen infinita. |
| Exploração aquática | Abyssium/Abyssal Alloy | Capacete/botas, 1 | Respiração/mobilidade aquática conforme efeito real; bônus distintos se dividido em dois módulos. |
| Suporte à vida | Lunarium/Lunasteel | Capacete/peitoral, 1–2 | Oxigênio/pressurização somente com API espacial suportada; não exigir Lunarium para primeira viagem lunar. |
| Proteção térmica | Solar Alloy | Peitoral, 1–2 | Resistência a fogo/calor suportado; não confundir resistência vanilla com proteção planetária. |
| Isolamento criogênico | Cryogenic Alloy | Peitoral/calças, 1 | Resistência a congelamento/frio suportado, não imunidade universal. |
| Mobilidade dimensional | Void Alloy | Botas, 2 | Salto/retorno curto com custo/cooldown e validação de destino, apenas em dimensão liberada; não cruzar claims/gates nem teleportar arbitrariamente entre dimensões. |
| Escudo energético | Astral Alloy + bateria/capacitor | Peitoral, 2–3 | Absorção finita de dano com pool, custo FE e tempo de recarga; não anular dano inevitável nem tornar PvE trivial. |
| Voo | Interplanetary Alloy, sistema de propulsão | Peitoral, 2–3 | Voo assistido limitado inicialmente, modo avançado de endgame com FE elevado/condições; sem creative flight gratuito. Bloquear onde voo é proibido. |
| Eficiência | Quantum Alloy | Peitoral ou peça compatível, 1–2 | Redução limitada de gasto; multiplicador com piso, nunca zero. |
| Visão noturna | Abyssal Alloy | Capacete, 1 | Alternável, efeito limpo sem flicker; custo moderado se energético. |
| Alimentação automática | Ascendium Alloy | Peitoral, 1 | Consome comida real de inventário/slot dedicado, respeitar condições, não inventar saturação infinita. |
| Síntese | Ascension Alloy | Peitoral final, 3 | Amplificação limitada ou compartilhamento seletivo de capacidades; não multiplicar escudos, voo ou regen sem teto, nem liberar módulos incompatíveis. |
| Bateria/Reserva | Liga condutora + capacitores existentes | Peitoral/peça energética, 1 | Aumenta reserva FE com teto; não fornece energia por si só. |
| Amortecimento | Lunasteel/Aerospace Alloy | Botas, 1 | Redução de queda/impactos, com custo ou limite conforme tier. |
| Autorreparação | Interplanetary/Void Alloy | Qualquer peça, 1 | Recupera desgaste progressivamente consumindo FE; não criar material reparando/reciclando infinitamente. |

Prioridade de implementação: núcleo (indestrutibilidade, eficiência, reserva, autorreparo, regeneração, visão, amortecimento), módulos ambientais por API disponível, escudo/voo/mobilidade avançados, síntese final. Integrar módulos restantes e ampliar tiers úteis. **Não apresentar placeholders como funcionais.** Se API espacial não estiver acessível, proteção ambiental específica fica pendente e o módulo pode oferecer um efeito vanilla honestamente descrito, sem alegar oxigênio real. Sem edição de API/arquivos do mod terceiro.

### 4.5. Indestrutibilidade, desgaste e energia

| Linha | Comportamento natural proposto (sem módulo extra) |
|---|---|
| Ascendium, Abyssal, Lunar | Durabilidade alta e reparo convencional ou energético por módulo |
| Solar, Cryogenic | Durabilidade muito alta, nicho ambiental próprio |
| Interplanetary, Void | Autorreparação energética, com consumo FE real (desgaste quando sem energia) |
| Astral | Inquebrável de fábrica, poderes ativos dependem de energia |
| Ascension | Inquebrável de fábrica, alto tier, poderes avançados dependem de energia e limites |

Aplicar aos equipamentos próprios pertinentes (armaduras e ferramentas clássicas, especiais conforme tier). **Permitir que famílias anteriores se tornem permanentemente inquebráveis por meio do módulo de indestrutibilidade tardio** para que o jogador continue usando seu visual favorito. Implementar modo equivalente dentro do sistema suportado pela versão real: não confiar somente em lore ou em um encantamento falso. Indestrutibilidade base/módulo remove dano de durabilidade de uso normal, não impede perder item por morte, lava, void, descarte ou servidor conforme regras existentes; não confundir com efeito de entidade dropada invulnerável.

- Um equipamento pode ser totalmente inquebrável mesmo sem FE: atributos físicos básicos permanecem coerentes, habilidades energizadas desativam ou reduzem até recarregar. Não reduzir proteção/velocidade arbitrariamente a zero sem aviso; definir modo de falha no tooltip. Para autorreparo, só reparar com energia e nunca gastar ou fabricar FE em loop.
- Indestrutibilidade instalada exige custo tardio, não pode ser copiada por crafting de reparo, grindstone, smithing, encantamento, EMC ou clonagem de stack. Remoção do módulo restaura a regra natural da peça sem quebrá-la imediatamente, sem restaurar durabilidade grátis; preservar desgaste anterior ao instalar/remover ou definir migração segura explícita.
- Ferramentas/armaduras inquebráveis de fábrica não precisam ocupar ponto com módulo redundante. Atributos de Mending/Unbreaking não devem produzir efeito ou loot/energia indevida; preservar encantamentos existentes mas indicar quando são redundantes.
- Checar desgaste vindo de combate, mineração normal/área, espinhos, mods de encantamentos e ação de reparo. Usar mecanismo suportado no servidor, com item stack data real e compatível; não introduzir mixin global que altere todos os itens do pack.
- Carregamento por FE via interfaces públicas compatíveis; testar estação/slot de carga e pelo menos um carregador existente em ambiente isolado quando disponível. FE por item ou reservatório compartilhado controlado e explícito; preferir energia ligada à peça que executa o módulo. Se optar por bateria do peitoral como hub, transações autoritativas e sem dupla cobrança/duplo fornecimento. Teto de gasto/regen/escudo por jogador.
- Salvar carga, capacidade e estado habilitado. Desativar efeitos energizados ao remover a peça, faltar energia, trocar dimensão ou morrer conforme o efeito; não deixar voo, atributos temporários ou proteção ativos por engano.

### 4.6. Módulos de ferramentas

| Módulo | Ferramenta/efeito | Material/custo inicial |
|---|---|---|
| Indestrutibilidade | Qualquer ferramenta própria compatível; sem desgaste | Astral Alloy, tier IV, 1 ponto |
| Velocidade | Picareta, machado, pá, enxada, broca; mineração compatível | Ascendium Alloy, 1–2 pontos |
| Fortune | Ferramentas aptas; nível limitado, não duplicar encantamento | Lunarium/Astral conforme tier, 1–2 |
| Silk Touch | Ferramentas adequadas; incompatível com Fortune ativo | Void Alloy, 1 |
| Área 3×3 | Broca, martelo/multitool e ferramentas pertinentes | Interplanetary Alloy, 2 |
| Área 5×5 | Equipamentos avançados adequados, Astral/Ascension ou equivalente | Astral/Ascension, 3 |
| Coleta automática | Entrega drops elegíveis ao inventário, respeitar capacidade | Abyssal/Ascendium Alloy, 1 |
| Fundição automática | Processa drops elegíveis por receita real, respeitando Silk/Fortune | Solar Alloy, 1–2 |
| Magnetismo | Atrai itens com filtro e alcance limitado, compatível com Curios | Quantum/Astral, 1 |
| Eficiência | Menor energia por operação dentro de piso mínimo | Quantum Alloy, 1 |
| Destruição seletiva | Filtra tipos de bloco, blacklist/whitelist para evitar acidentes | Interplanetary/Void, 1 |
| Autorreparo/Reserva | Recuperação ou carga maior quando aplicável | Interplanetary/Void e capacitor, 1 |

- Integrar ferramentas especiais existentes à arquitetura, conservar seus modos simples/3×3 e modelo aprovado. Adicionar modo 5×5 somente como upgrade de alto tier e com custo por área realmente processada. Permitir desligar módulos e selecionar modos. Se já existir modo natural 3×3, não retirar sem compensação, nem cobrar duas vezes a habilidade.
- Preservar função convencional do item: picareta para rocha apropriada, machado madeira, pá terra, enxada capina/cultivo, espada combate. Módulos de mineração não se aplicam à espada. Armas podem receber indestrutibilidade, energia e módulos de combate específicos já planejados quando úteis; não criar armas/bosses novos apenas por esta revisão.
- Fortune e Silk Touch: aplicar regra mutuamente exclusiva na coleta; verificar encantamentos, efeitos e incompatibilidades; não duplicar drops. Usar a pipeline legítima de loot do bloco, respeitar harvest tier, tool correctness e XP. Fundição automática não duplica output e não smelta blocos de Silk Touch. Coleta não destrói itens se inventário estiver cheio.
- Mineração em área usa origem/face e padrão claramente indicado; bloquear bedrock, blocos de entidade/container quando apropriado, blocos protegidos, blocos que não podem ser minerados pela ferramenta, claims e permissões por bloco, com limites de número de operações/tick. Sem carregamento de chunks, sem destruir estruturas via bypass. Coordenar com Ultimine para não multiplicar 5×5 por vein mining involuntariamente. Definir compatibilidade ou exclusividade de modos se integração não suportada.
- Animação de broca em operação, alteração visual de lâminas/modos, indicador de energia e som original discreto são melhorias desejadas. Reutilizar modelo V2, sons locais próprios/autorizados e render leve. Não usar efeitos contínuos dispendiosos nem redesenhar arma já aprovada.

## 5. Ascension Modification Station

Implementar uma estação funcional própria, com identidade industrial coerente com as máquinas V2. Ela será o centro de instalação, upgrade, retirada e configuração dos módulos. Não copiar UI de mod existente.

### 5.1. Progressão e fabricação

- Primeira estação disponível em era digital/industrial quando módulos iniciais estiverem disponíveis, com materiais acessíveis antes das linhas espaciais/cósmicas. Não exigir Astralium para instalar visão noturna inicial.
- Upgrades de estação/níveis de acesso opcionais: instalação inicial, calibração interplanetária e síntese final. Reaproveitar máquina base com componentes/módulos onde possível; evitar mais uma família de máquinas só para mudar cor.
- Montadora de Precisão produz componentes, chassis e módulos; Refinaria processa insumos e ligas; Fabricator sintetiza módulos finais/indestrutibilidade e componentes de Ascensão quando adequado ao grafo de progressão. Não exigir a estação para produzir sua primeira versão nem exigir um módulo da mesma tier para obter o material que o fabrica.
- Permitir montar/instalar o primeiro módulo com recursos alcançáveis em survival na fase prevista. Módulos devem ser caros pela integração de materiais e tecnologias, não por centenas de stacks ou horas de espera sem gameplay.

### 5.2. Interface de configuração

Estilo escuro industrial da própria F20 preservado, localizado PT-BR/en-US.

| Área | Função |
|---|---|
| Equipamento | Slot para uma peça/ferramenta válida, nome, família, tier e preview |
| Módulos instalados | Lista/slots de módulos ativos, pontos usados/disponíveis, tier, grupo e compatibilidade |
| Instalar/remover | Inserir módulo real, confirmação de custo quando aplicável, devolver módulo real em slot de saída; não perder item em inventário cheio |
| Evoluir | Receita do upgrade, insumos, custo/tempo, exibir próximo nível; sem geração de módulo duplicado |
| Configuração | Toggles e modos realmente suportados, whitelist/blacklist, prioridade do efeito quando relevante |
| Energia | Carga do equipamento e da estação, custo de operação, consumo estimado e limites |
| Estatísticas | Comparação antes/depois de atributos, efeitos naturais e módulos, indicação de conflito/limite/motivo de inatividade |
| Ajuda | Tooltip curto, atalhos e link/categoria JEI ou guia interno de obtenção e efeito |

- Permitir remover e reutilizar módulo (consumir custo de serviço razoável, se escolhido) sem destruir equipamento/encantamentos. Transferência de módulos entre peças ocorre por extração e instalação transacional, preservando tier/dados; não copiar configuração com módulos gratuitos. Exportar configuração pode guardar apenas preferências/modos, não valor econômico.
- Menu simples e efetivo, nada de botões sem ação ou números fictícios. Configurações de combate/mineração e módulo ativo podem usar keybind/GUI próprio com servidor validando o pedido e teclas sem conflito; não editar keybinds globais.
- Permitir carregar equipamento em estação se esse for o papel real dela; não fornecer FE infinita. Automatizar componentes/módulos intermediários pelas máquinas existentes, evitar permitir instalação automática irrestrita com entrada de equipamento que resulta em perda/dup.
- Máquina própria dentro do módulo F20; sem inclusão em salas, loot, estruturas do Cauê ou edição do pack ativo.

## 6. Arquitetura técnica, segurança de dados e desempenho

Conferir versão do jogo/loader (planejado NeoForge 1.21.1 e Java 21), capacidades, eventos e implementação de itens existentes. Usar mecanismos de data components/serialização suportados pela versão real; não inventar métodos, dependências ou classes de terceiros. Preferir catálogo de definições baseado em dados reutilizável em vez de uma classe/event handler por combinação de item e tier.

- Definição do módulo: ID, tier, materiais/receita, tipos e slots permitidos, custo em pontos, parâmetros base, requerimento energético, atributos/efeitos, grupos incompatíveis, regra de stacking, condições de ativação, custo por ação/tempo, cooldown e versão.
- Estado por ItemStack: módulos instalados (IDs/tier/dados), modos, flags de ativação, carga, desgaste anterior quando necessário, versão de schema. Definições são do servidor; estado não contém atributos arbitrários confiados ao cliente. Não usar lista infinita ou NBT enorme; validar limites ao ler/sincronizar.
- Servidor autoritativo para instalar/retirar, custo, receitas, energia, efeitos de equipamento, escudo/voo, área e destino. Operações transacionais: verificar input, capacidade, compatibilidade, saída, jogador/distância/menu, consumo e resultado antes de concluir; invalidar/recalcular se stack mudou. Repetição de pacote, clique rápido, shift-click, desconexão ou saída cheia não podem duplicar materiais.
- Modificadores de atributo estáveis e versionados; remover corretamente quando peça sai, troca de modo/dimensão, morte ou energia insuficiente. Não duplicar UUID/resource ID de modificadores nem aplicar novamente a cada tick sem necessidade. Controle global de grupos por jogador para stacks de armadura e Curios.
- Compatibilidade de dados: abrir stacks V2 sem metadados como equipamentos base, preservando encantamentos, nome, desgaste/carga e modos já existentes; inicializar somente o necessário, não conceder upgrade gratuito que não faça parte de regra natural. Item com módulo desconhecido/persistido não deve sumir ou travar carregamento; preservar dado desconhecido como inativo ou rota de recuperação segura.
- Receitas de reparo/upgrade, crafting, smithing, grindstone, EMC/replicação e armazenamento devem respeitar valor dos módulos. Não permitir copiar módulo de stack com receita reversível ou conversão de categoria. Alterações de ProjectE/EMC compartilhadas permanecem em overlay; no próprio namespace, evitar valores de EMC que permitam bypass e registrar exceções como pendentes se dependem de config global.
- Manter integração de claims/progressão por capacidades/eventos legítimos. Sem mixin global invasivo, hook universal de invulnerabilidade, cancelamento indiscriminado de dano ou edição de outros mods.
- Usar cache/atualização por mudança de equipamento ou evento, intervalos apropriados para efeitos passivos, limites de operações de área, pequenos deltas de rede para GUI/estado. Animações/partículas do lado cliente com modelos aprovados, sem carregar chunks nem fazer scan global por tick. Dedicated server não deve carregar classes exclusivamente de render.
- Sincronização/rejoin coerente, modo e carga visíveis na mão/tooltip sem lotar rede. Preservar desempenho do pack e medir custo incremental restrito ao módulo, sem editar patches de Cauê.

## 7. Integração industrial e progressão de longo prazo

### 7.1. Três sistemas V2 — concluir e aprofundar, não refazer o visual

- Refinaria de Materiais Exóticos: concentração/refino de recursos exóticos, catalisadores e subprodutos reais; verificar recuperação térmica, energia, slots, automação. Indicadores e fluidos nas colunas só quando coerentes com estado.
- Montadora de Precisão: fabricação real de chassis, circuitos, atuadores, módulos de energia e equipamento, com receitas e automação. Animação leve de cabeçote/braço durante operação, preservando layout aprovado.
- Ascension Fabricator: síntese de materiais finais, catalisador de indestrutibilidade, módulos finais e Ascension Star; núcleo pulsando durante atividade, indicação de energia/progresso. Preservar modelo V2; ampliar mecânica e escala só quando necessário, não reconstruir por estética.
- Garantir formação, portas de I/O, energia, armazenamento/saída cheia, reinício, desmontagem e receita JEI próprios. Usar controles GUI escuros atuais; melhorar informação de custo/upgrade/status quando útil.

Máquinas adicionais planejadas no V2 (fundição, câmara criogênica, reator experimental, acelerador, sintetizador arcano) permanecem condicionais a lacuna real e recursos; não são bloqueadores da V3. Aproveitar sistemas existentes e priorizar a estação de modificação e as três próprias funcionais. Não aumentar catálogo de máquinas vazias.

### 7.2. Uso real de materiais através dos módulos

Manter o grafo de descoberta e indústria da Fase 20. Exemplos de cadeias (ajustar IDs e receitas reais):

- Ascendium Alloy + eletrônica existente → módulo de velocidade/regeneração/alimentação → estação.
- Abyssal Alloy + vedação/circuito → módulo aquático/visão → equipamento de exploração.
- Lunasteel + atuador/bateria → suporte à vida/amortecimento → preparar expedições posteriores, não primeira Lua.
- Solar Alloy + componente térmico → proteção térmica/fundição automática; Cryogenic Alloy + peça isolante → proteção contra frio/supercondutor.
- Interplanetary Alloy + componente de propulsão → voo assistido/área 3×3; Void Alloy + catalisador → módulo dimensional/Silk Touch/autorreparo.
- Astral/Quantum e componentes da síntese avançada → indestrutibilidade, escudo, eficiência, área avançada; Ascension Alloy → síntese final.

A intenção é que os recursos raros voltem a ser consumidos em equipamentos e upgrades de várias eras. Custo proporcional: materiais de diferentes ramos, componentes reais, energia e domínio de produção, sem quantidades absurdas. Não obrigar todos a usar todos os mods, nem bloquear primeiro acesso ambiental atrás do recurso do próprio destino. Módulos menos poderosos e formas normais de viajar continuam acessíveis.

### 7.3. Integrações condicionais

- Mekanism, Create, AE2 e outros tech efetivamente instalados: testar transporte de itens/fluido/energia e autocrafting externo por interfaces públicas e receitas próprias. Não mudar item nativo ou patches globais. JEI exibe receitas, usos, tiers, pontos, matéria-prima, energia e condições reais; se integração específica não suportada, guia interno/tooltip sem alegar suporte fictício.
- Curios/Apotheosis/Silent Gear/Ultimine e mods espaciais: verificar efeitos e stacking, evitar duplicação e respeitar progressão. Não copiar renderers/UI, não modificar dependências compartilhadas.
- FTB Quests: preparar **somente no overlay inativo** um capítulo de ensino modular coerente (estação → módulo básico → instalar → energia → configurar → remover → evoluir → especialização → indestrutibilidade → módulos cósmicos). Explicar modo/desgaste, pontos, exclusões, fontes reais, automação e solução de erros. Não editar capítulos atuais/IDs do Cauê ou as missões ativas.
- Receitas OP, gates e balanceamento de outros mods ficam no overlay inativo para reconciliação após 0.9.1. Não criar boss novo, não mexer em loot ativo e não prometer que integração final está concluída.

## 8. Ordem de execução e entrega (sem reiniciar a V2)

1. **Baseline/ownership:** conferir checkout, namespace, registros, arquivos de arte e lógica modular/energia já existente. Congelar os assets das nove armaduras V2 (registrar lista e hashes locais), acessórios e melhores modelos. Classificar lacunas observadas. Não gastar a sessão inteira em auditoria.
2. **Arte de ferramentas:** revisar todas as formas clássicas, priorizar machados/pás/enxadas ilegíveis, trabalhar individualmente, produzir folha colorida/cinza e verificar lote no jogo. Preservar especiais 3D e ajustar transforms quando necessário.
3. **Arte de materiais:** refinar/reesenhar minério, bruto, refinado, bloco bruto, bloco refinado, ligas, billets, amostras e componentes conforme o catálogo. Renderizar galeria local 5×5, selecionar acabamento de alta qualidade, manter IDs. Fazer inventário de usos e completar lacunas próprias.
4. **Fundação modular:** sistema data-driven, estado persistido, compatibilidade V2, pontos, regras por peça/ferramenta, energia/reparo e indestrutibilidade. Implementar estação e fluxo de instalar/retirar/upgrade/toggle. Entregar caminho jogável primeiro.
5. **Módulos:** concluir núcleo e catálogos, habilidades ambientais verificáveis e avançadas condicionais, modos de mineração e sinergia final. Rebalancear os efeitos naturais já existentes, sem alteração visual de armaduras. Dar função a materiais/ligas/peças.
6. **Indústria:** receitas de módulos nas três máquinas existentes, energia, automação, GUI/JEI, animações discretas da broca/multiferramenta/máquinas e infraestrutura de estação. Priorizar o que efetivamente melhora gameplay. Não editar integração ativa do pack.
7. **Integração inativa e entrega:** capítulos de ensino e candidatos a receitas/gates no overlay, não ativar. Testar em perfil separado e relatório de alterações. JAR próprio de desenvolvimento e instruções de instalação/teste. Não promover versão automaticamente nem declarar pack finalizado.

## 9. Validação proporcional, orientada ao jogador

Fazer verificações agrupadas por sistema e regressão final. Não transformar este documento num experimento científico nem repetir boot/render/testes completos por cada PNG. Corrigir erros relevantes; indicar sem rodeios o que não foi possível checar.

| Área | Critério mínimo de aceite |
|---|---|
| Arte | Nenhuma armadura aprovada sofreu redesign; comparar hashes/arquivos e capturas representativas. Folha nova de ferramentas e materiais, reconhecimento sem nome e em cinza, visão no jogo, galeria de blocos 5×5 em piso e parede. |
| Equipamentos | 40 ferramentas clássicas + 36 peças de armadura (ou cobertura real superior) preservadas; IDs/receitas e especiais válidos. Funções e propriedades reais, não somente lore. |
| Estação | Instalar, retirar, evoluir e configurar módulo nas peças corretas; bloquear capacidade excedida, incompatibilidade/tier inválido; inventário cheio, shift-click e fechamento sem perda/dup. |
| Persistência | Abrir item V2 em save de teste, manter dados, adicionar módulo, recarregar e reiniciar, trocar dimensão/rejoin/morte/remover peça; efeitos limpos e módulos/carga persistidos. |
| Inquebrável | Equipamento natural Astral/Ascension e linha antiga com módulo não perdem durabilidade em uso; remover módulo restaura regra anterior sem exploit; autorreparo gasta FE, energia zerada desliga efeitos ativos sem quebrar item inquebrável. |
| Módulos | Exercitar os grupos de cura/proteção, bateria/eficiência/escudo, ambiental/locomoção e visão/comida. Verificar consumo e limites de stacking; teste específico para cada efeito ambiental alegado e declará-lo pendente se não houver compatibilidade. |
| Mineração | Modo normal, 3×3 e 5×5 quando desbloqueado; Fortune/Silk Touch incompatíveis, fundição/coleta sem duplicar, energia insuficiente, claim negado, ferramenta inadequada, interação Ultimine. Nenhum chunk force-load. |
| Indústria | Receita de módulo/produto real em cada máquina relevante, energia e automação, formação, falta de insumo/saída cheia, reinício e desmontagem. Animações mostram estado real, não só decoration. |
| Compatibilidade | Build, registry/data/assets/receitas, cliente e servidor dedicado isolados quando viáveis, migração save cópia, performance incremental sem reconfigurar pack. Sem erro de render/GUI ou spam de logs. |
| Isolamento | Diff restrito a F20. Nenhum arquivo de Cauê tocado; overlay e docs separados, não promover a 0.9.1. |

Não confundir ver imagem da GUI com execução de receita, tooltip com efeito em jogo, boot com campanha completa, nem JAR buildável com compatibilidade com o servidor hospedado. Marcar status: implementado e ensaiado / implementado não ensaiado / integração futura / bloqueio comprovado e alternativa. Não usar amostras creative como prova de obtenção survival.

## 10. Entregáveis e definição de pronto

- JAR V3 independente para perfil de desenvolvimento, instruções para instalar/testar sem modificar o servidor ou pack ativo.
- Texturas/modelos/sprites originais e fontes de arte editáveis quando disponíveis, catálogo antes/depois, screenshots em jogo, galeria dos blocos e ferramentas, lista dos assets das armaduras preservados.
- Matriz real de itens, módulos e receitas: ID, fonte, tier/capacidade, peça compatível, pontos, grupo do efeito, custo/energia/cooldown, conflitos, usos e status. Guia da estação, recarga, instalação/retirada, upgrades e diferenças de desgaste.
- Evidência visual/funcional da estação, efeitos e máquinas, modos de ferramentas e automação própria. Resumo de testes agrupados e limitações.
- Changelog, PROGRESS_F20_GPT.md, FASE20_CONTRACT.md, FASE20_INTEGRATION.md ou equivalentes exclusivos: alterações, decisão de capacidade/tier/desempenho, migração, lista de arquivos/IDs e contrato pós-0.9.1. Não mudar docs globais.
- Overlay inativo com integrações futuras e questões concretas para reconciliar com Cauê, sem commit/push/merge/deploy automático.

**Pronto significa**: ferramentas que o jogador reconhece e gosta de usar; minérios e lingotes distintos; blocos bonitos mesmo quando repetidos; armaduras V2 intactas visualmente e agora personalizáveis; equipamentos anteriores que podem se tornar inquebráveis no endgame; funcionalidades modulares reais, com energia e limites; materiais reaproveitados em cadeias relevantes; máquinas e estação úteis em survival; e atualização 0.9.1 do Cauê preservada. Se houver dependência de integração ainda não liberada, entregá-la inativa e declarar o estado, sem criar solução fictícia nem conflito.
