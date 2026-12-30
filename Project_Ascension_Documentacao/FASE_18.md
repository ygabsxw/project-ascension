# Project Ascension — Fase 18
## Indústria petroquímica, descobertas científicas, narrativa e revisão completa das quests

**Documento de execução para Claude / Antigravity / Codex.** Implemente no repositório existente, não apenas proponha um plano. Esta fase consolida os três sistemas discutidos e incorpora a auditoria corretiva e expansão didática anteriormente prevista para a fase 19.

## 1. Contexto, preservação e método

Leia AGENTS.md, PROGRESS.md, FASE_17.md, EXPANSION.md, GAME_DESIGN.md, PROGRESSION.md, QUESTS.md, STRUCTURES.md, EXPLORATION.md, BALANCING.md, RECIPES.md, COMPATIBILITY.md, PERFORMANCE.md, ROADMAP.md, catálogo e lock de mods, quando existentes. Inspecione o working tree, inclusive alterações não commitadas. Considere o estado real após a fase 17, não uma versão presumida. Preserve Minecraft 1.21.1/NeoForge, mods funcionais, dez eras, receitas, mundos, estruturas, schematics, visualizador, IDs e progresso existente. Não reinicie fases anteriores.

O objetivo é permitir que um iniciante aprenda os mods pelo livro de quests e evolua de ferramentas de pedra a uma civilização industrial multiplanetária. O pack continua semi-expert e sandbox, solo ou cooperativo. Petróleo, ciência e narrativa são especializações opcionais: é possível ignorar todos e concluir a Era X pelo caminho convencional. Não transforme vantagens opcionais em obrigações econômicas disfarçadas. Preserve rotas alternativas, exploração livre e projetos pessoais.

Use sistemas existentes (FTB Quests, KubeJS, datapacks, CC: Tweaked, gerador de estruturas) antes de criar código Java ou adicionar mods. Não invente IDs, APIs, tarefas ou capacidades. Verifique versões e registries locais. Trabalhe por etapas, atualize PROGRESS.md incrementalmente, não faça commits/pushes automáticos, não inicie outra fase. Evite planejamento interminável e testes repetitivos; valide o necessário, sem declarar sucesso não observado.

## 2. Indústria petrolífera e petroquímica

### 2.1 Auditoria e integração

Inspecione os sistemas de petróleo e fluidos de Create e addons (incluindo TFMG e Diesel Generators), Immersive Engineering, Mekanism, MI, Oritech, Ad Astra e veículos efetivamente instalados. Identifique petróleo bruto, reservas, diesel, gasolina, querosene, biocombustíveis, hidrogênio, gases, lubrificantes, plásticos, polímeros e outros derivados realmente existentes. Unifique tags e receitas quando apropriado; preserve semântica, quantidades e compatibilidade. Preserve a integração diesel/gasolina → combustível Ad Astra da fase 14, se ainda presente. Não duplique sistemas nativos.

### 2.2 Cadeia opcional completa

- Extração terrestre e marítima: scanner, poços, bombas, pumpjacks, tanques e plataformas; avalie reservas marítimas compatíveis se ausentes, sem simulação geológica desnecessária.
- Transporte: tubulações, vagões-tanque, caminhões, navios, veículos Create e sistemas convencionais/instantâneos. Transporte físico nunca obrigatório. Verifique persistência de fluidos em montagem, movimentação, desmontagem e reload de veículos quando suportados.
- Refino: destilação, diesel, gasolina, querosene, gases e subprodutos conforme receitas reais.
- Química: caminhos alternativos para plásticos, polímeros, borracha, solventes, lubrificantes, materiais industriais e componentes, apenas onde coerentes. Evite intermediários artificiais.
- Aplicações: geradores, máquinas, veículos terrestres, trens, navios, submarinos, aeronaves, foguetes convencionais e personalizados, abastecimento terrestre/orbital, somente se os sistemas realmente suportarem os combustíveis. Não imponha consumo de petróleo a veículos elétricos/mecânicos.

### 2.3 Liberdade e balanceamento

Mantenha receitas originais e alternativas viáveis (biomassa, solar, eólica, nuclear, fusão, hidrogênio, combustível convencional Ad Astra). Nenhum milestone principal deve exigir a indústria petrolífera. Dependências nativas de mods específicos podem permanecer, sem propagação artificial a outros mods. O jogador pode começar ou abandonar a indústria em qualquer momento. Vantagens: escala, eficiência moderada, subprodutos e abastecimento de frotas. Não permita loops de energia/EMC, duplicação de fluidos ou produção desproporcional. Compare custos e disponibilidade das rotas.

### 2.4 Quests e construções

Aprofunde o capítulo existente `create_petroleo_energia_addons.snbt` após verificar seu estado. Separe petróleo/refino, TFMG/metalurgia, New Age/Crafts & Additions/energia e Schematicannon em ramos independentes quando não houver dependência técnica real. Ensine localização, extração, tanques, refino, configuração de máquinas, transporte, distribuição, aplicações e automação. Inclua projetos opcionais de plataforma, refinaria, porto, terminal, navio petroleiro e abastecimento espacial. Reutilize estruturas existentes e schematics; acrescente equipamentos reais recuperáveis, loot temático e sinalização, conforme fase 16. Não reconstrua estruturas boas sem motivo.

## 3. Descobertas científicas — opções A + C

Reconheça conquistas reais e ofereça benefícios opcionais. Não crie uma segunda árvore obrigatória de desbloqueios, moeda de pesquisa, temporizadores artificiais ou grinding. Reutilize quests já concluídas como requisitos; não exija fabricar novamente equipamentos ou repetir viagens sem propósito.

### 3.1 Áreas e progressão

Agrupe engenharia mecânica/elétrica, automação, computação/robótica, química, materiais, física nuclear/de partículas, genética/paleontologia, biologia/agricultura/marinha, engenharia naval/aeronáutica, astronáutica/física orbital/astronomia, fenômenos dimensionais/mágicos e tecnologia cósmica. Eras I–II fundamentos; III mecânica; IV eletricidade/química; V computação/genética; VI nuclear; VII espaço/orbita; VIII interplanetária; IX cósmica; X megaprojetos. Ajuste às eras reais.

### 3.2 Atividades e benefícios

| Descoberta | Atividade | Benefício opcional |
|---|---|---|
| Mecânica | Operar sistema Create | Schematic de fábrica |
| Eletricidade | Gerar, armazenar e distribuir FE | Projeto de rede elétrica |
| Química | Processar fluidos/compostos | Receita alternativa equilibrada |
| Genética | Extrair DNA, incubar organismo | Projeto de laboratório/parque |
| Computação | Executar programa Lua | Biblioteca de programas |
| Naval | Operar veículo ou explorar instalação | Schematic de submarino |
| Nuclear | Operar reator com segurança | Projeto de usina |
| Astronáutica | Lançar e retornar | Projeto de foguete |
| Física orbital | Alcançar órbita/estação, se suportado | Módulo orbital |
| Materiais | Produzir liga avançada | Rota alternativa de fabricação |
| Cósmica | Operar tecnologia de endgame | Projeto científico especial |

Use tarefas nativas confiáveis, eventos disponíveis ou confirmações manuais explícitas para ações não detectáveis. Posse de carcaça não prova reator operacional. Não invente detectores ou use polling permanente. Cada descoberta explica conceito, aplicação no jogo, mods, atividade e benefício. Recompensas: schematics, programas Lua, documentos, projetos, equipamentos temáticos, mapas, decorações e receitas alternativas não essenciais. Se desbloqueio individual/por equipe não for confiável, use recompensa equivalente. Não permita bypass de eras, EMC ou duplicação. Itens científicos personalizados somente quando úteis, com nomes/texturas originais. Crie arquivo de descobertas no livro de quests.

## 4. Campanha narrativa — O legado da civilização perdida

### 4.1 História central

Uma civilização avançada dominou automação, genética, energia nuclear, computação, exploração marítima e espacial. Suas organizações investigaram fenômenos dimensionais e fontes de energia desconhecidas, culminando no Projeto Ascension: superar limites tecnológicos e tornar-se multiplanetária. Algo ocorreu: cidades abandonadas, contenção de dinossauros perdida, laboratórios evacuados, estações silenciosas e colônias isoladas. O jogador encontra vestígios e pode reconstruir, investigar e superar aquela civilização.

Defina em LORE.md a cronologia completa, causa do desaparecimento, motivações, relações entre organizações, pistas e revelação final antes de escrever documentos. Desenvolva uma verdade original e consistente, conectada a fenômenos dimensionais, tecnologias dracônicas e endgame, sem reduzir tudo a um acidente nuclear genérico. Preserve mistério e espaço para interpretação. Não exponha spoilers em títulos de quests ou documentação pública.

### 4.2 Organizações

| Organização | Especialidade e instalações |
|---|---|
| Ascension Industries | Indústria, mineração, fábricas, refinarias e logística |
| Genesis Corporation | Genética, fósseis, parques, ilhas e contenção |
| Atlas Aerospace | Aeroportos, hangares, foguetes, satélites e colônias |
| Abyssal Research | Oceanografia, laboratórios abissais e plataformas |
| Helios Energy | Nuclear, fusão, usinas, bunkers e física |
| Nexus Technologies | Computação, robótica, comunicação e centros de dados |
| Aether Institute | Magia, dimensões, artefatos, templos e observatórios |
| Ascension Directorate | Coordenação do projeto final, instalações raras |

Crie identidades originais: símbolos, paletas, sinalização, documentos, cartões, estilos arquitetônicos e terminais. Aplique a construções existentes sem destruir sua qualidade. Não copie marcas reais.

### 4.3 Arco por eras

I–II vestígios e registros fragmentados; III fábricas e revolução industrial; IV–V auge e organizações; VI anomalias e bunkers; VII silêncio orbital; VIII colônias e verdade interplanetária; IX experimento final e tecnologia cósmica; X conclusão narrativa complementar. A história pode ser descoberta fora de ordem: documentos devem fazer sentido isoladamente e revelar conexões gradualmente.

### 4.4 História no mundo

Enriqueça cidades, fábricas, parques Genesis, instalações submarinas, bunkers, centros de lançamento, satélites, estações e bases planetárias com storytelling ambiental: evacuação, equipamentos interrompidos, salas secretas, contenção, sinalização e danos coerentes. Varie conservação; não transforme tudo em ruínas idênticas. Preserve equipamentos reais recuperáveis e regras da fase 16.

Crie relatórios, diários, ordens, incidentes, manutenção, mapas, projetos, caixas-pretas, registros de satélites e comunicações, arquivos de evacuação e missões. Use livros escritos, itens KubeJS, loot e terminais CC: Tweaked. Documentos devem ter identificadores estáveis e informações úteis. Exemplo: relatório Genesis 047 menciona transferência de amostras para ABYSS-03 e perda de contato com estação Atlas. A pista deve conduzir a investigação real, não apenas texto decorativo.

Terminais Lua locais: arquivos científicos, segurança, telemetria, comunicações, IA fictícia e caixas-pretas. Quando viável, restauração de energia/reparo ou puzzle curto; não presuma que CC exige FE ou possui APIs não verificadas. Sem internet, serviços pagos ou código remoto. Evite preloaded NBT perigoso; preserve política de salvamento. Identifique claramente simulação narrativa versus telemetria real.

### 4.5 Investigações e recompensas

- Genesis: parque → documentos → instalação submarina → amostras → projetos de genética e parque próprio.
- Atlas: centro de lançamento → estação orbital → caixa-preta → colônia planetária → projeto espacial.
- Helios: usina → bunker → pesquisa energética → projeto de engenharia e pistas do experimento.
- Nexus: data center → comunicações → terminais → programas de automação e últimas transmissões.
- Abyssal: registros oceanográficos → exploração marítima → laboratório abissal → amostras e anomalias.
- Aether: artefatos → dimensões → laboratório → conexão entre magia e energia cósmica.
- Directorate: convergência opcional das pistas e revelação final, com projeto especial de endgame.

Permita múltiplas entradas, recuperação de pistas perdidas e alternativas se uma estrutura estiver distante/ausente. Use mapas, compassos existentes, mecanismos de localização de estruturas ou coordenadas calculadas para o mundo real. Nunca coordenadas fixas fictícias. Limite custo de busca e geração de chunks. Não exija retrogen em mundos antigos; ofereça caminhos alternativos. Integre Atlas, recuperação tecnológica e quests de exploração para não repetir viagens.

Recompensas: schematics exclusivos, programas Lua, projetos industriais, equipamentos temáticos, artefatos, receitas alternativas, pistas, decorações e objetivos opcionais. Não bloqueie máquinas essenciais, minérios, energia, espaço convencional ou Era X. Não force cutscenes. Crie arquivo de documentos, organizações, investigações, projetos e mistérios no FTB Quests, ocultando spoilers. Narrativa deve ter consequências práticas, mas permanecer ignorável.

## 5. Revisão completa e expansão didática das quests

### 5.1 Escopo e auditoria inicial

A versão anterior à fase 17 foi relatada como 610 quests em 71 capítulos, 1.009 tarefas, 466 opcionais e sete tabelas de recompensas. Esses números são referência histórica, não garantia do estado atual. A auditoria externa anterior foi estrutural e semântica por amostragem, não revisão textual exaustiva. Recalcule tudo a partir dos SNBT reais; não assuma que os problemas persistem. Inspecione todas as quests individualmente, incluindo novas da fase 17. Cruze catálogo/lock, registries, receitas KubeJS, eras, configurações e dependências.

Produza inventário de cobertura por mod, capítulo e era, distinguindo mods de gameplay, bibliotecas, otimização e client-only. Não crie tutoriais para bibliotecas sem gameplay. Identifique funcionalidades principais e avançadas de cada mod jogável, lacunas, redundâncias, tarefas incorretas, recompensas, IDs, dependências, layout e requisitos de era. Registre cada problema com arquivo, ID, título, evidência, prioridade e correção em QUEST_AUDIT.md. Corrija efetivamente os problemas, não apenas documente.

### 5.2 Problemas concretos a verificar e corrigir

| Arquivo/quest (referência da auditoria anterior) | Ação |
|---|---|
| `tech_mi_oritech_enderio.snbt` — Modern Industrialization · Era do Vapor | Descrição menciona Forge Hammer, Bronze Boiler e Bronze Macerator; conferir tarefa ausente e ensinar circuito de vapor. |
| Mesmo arquivo — Circuitos Eletrônicos e Digitais | Conferir se Electronic Circuit é a única tarefa apesar de mencionar Advanced Machine Hull e Digital Circuit; separar tiers. |
| Mesmo arquivo — introdução Oritech | Foundry/Assembler não demonstram addons, extensores ou drones; aprofundar no capítulo específico. |
| Rotas alternativas — Oritech / Ender IO / MI | Conferir requisito exclusivo `oritech:processing_unit`; representar alternativas reais sem exigir todos os mods. |
| Rota A — Reator de Fissão Mekanism | Carcaça isolada não comprova operação; separar fabricação, montagem, segurança e funcionamento. |
| `era_progression_mvp.snbt` | Revisar recompensas gamestage e comandos `/chapters add @p ...`; verificar contexto, idempotência e sincronização FTB Teams. Não substituir cegamente por @a. |
| `recuperacao_tecnologica.snbt` | Confirmações manuais em excesso; combinar visitas, documentos e equipamentos quando detectáveis, preservar manual para construções. |
| `magia_botania_ocultismo_guia` / `magic_p10_magia_dimensoes` | Investigar duplicação Nature's Aura · Alquimia Ambiental e tarefas iguais. |
| `social_economia_qol_guia` / `world_p10_decoracao_qol_voz` | Investigar duplicação Simple Voice Chat · Voz por Proximidade. |
| `create_petroleo_energia_addons.snbt` | Separar petróleo de eletricidade, metalurgia e Schematicannon. |

Revise também pares de capítulos Aeronautics/Offroad, Deep Seas/Marinha Abissal, ProjectE/guia, Draconic/Avaritia/guia, espaço exterior e oceanos/dungeons. Diferencie introdutório e avançado; preserve IDs e progresso. Capítulos independentes do Atlas podem permanecer livres; tutoriais técnicos devem ter sequência pedagógica, sem gates artificiais. Não trate ausência de dependência como erro automaticamente.

### 5.3 Padrão didático obrigatório

Cada quest relevante deve explicar em PT-BR natural: o que é, para que serve, quando usar, como fabricar (JEI para receita dinâmica), como montar/configurar, entradas e saídas, energia/fluido/rotação/pressão quando aplicável, automação, problemas comuns e próximo passo. Use nomes de itens reconhecíveis no JEI. Divida conceitos complexos em etapas; evite paredes de texto e traduções literais. Não use números de produção ou capacidades sem verificar a versão/configuração real.

Exemplo Mekanism Electrolytic Separator: ensinar alimentação FE, água, saídas químicas, Pressurized Tubes, armazenamento, descarte seguro de excedentes e aplicação em processamento. Tarefas de obter máquina/tubos são introdutórias; produção efetiva de gases é outra atividade, com detector real ou confirmação manual explícita. Não afirme que a posse comprova funcionamento.

Prefira tarefas nativas de item, dimensão, estrutura, avanço ou evento realmente suportado. Confirmação manual é aceitável para construções, operação de veículos e automação não detectáveis. Não crie monitoramento pesado por tick. Descrição e tarefas devem corresponder; se uma atividade é sugestão opcional, indique. Evite exigir consumo de itens raros sem motivo. Ensine também recuperação de falhas e segurança de reatores.

### 5.4 Cobertura e profundidade

Priorize Create e addons (cinética, stress, processamento, logística, trens, veículos terrestres/aéreos/marítimos, montagem e schematics); Mekanism (energia, upgrades, químicos, processamento, fissão, fusão, resíduos, antimatéria); MI (vapor, bronze, eletricidade, tiers, multiblocos); Oritech (máquinas, addons, automação, drones); IE, PneumaticCraft, Industrial Foregoing, Ender IO, Actually Additions, Powah, reatores e demais tecnologias presentes. AE2 e RS: armazenamento, canais quando aplicável, energia, autocrafting, padrões, interfaces, redes, troubleshooting. CC: Tweaked/AP: Lua inicial, periféricos, monitores, automação e programas prontos seguros. Logística: Pipez, LaserIO, XNet, SFM, Integrated Dynamics, roteadores e alternativas reais.

Aprofunde espaço (Ad Astra, Planets, Giselle, Cosmonautics/Ad Astranautics se integrados na fase 17): preparação, combustível, oxigênio, lançamento, retorno, órbita, estações, satélites, docking e viagens conforme capacidade comprovada. Jurassic Reborn: fósseis, DNA, incubação, alimentação, contenção, aviários, aquáticos e parques. Magia: Ars, Iron's Spells, Occultism, Botania, Neo Vitae/Blood Magic e demais instalados. Natureza/agricultura: fauna, abelhas, cultivos, culinária, MineColonies, biomas e dimensões. ProjectE: EMC, limites e progressão; Draconic/Avaritia: tiers, energia, crafting, bosses e Ascensão. Decoração, construção, social, voz e fotografia: guias curtos úteis. Não presuma presença de mods candidatos rejeitados.

Metas flexíveis de cobertura total por sistema (incluindo existentes, sem somar duplicatas): Create/veículos ~170, Mekanism ~65, AE2 ~40, RS ~25, MI ~45, Oritech ~30, espaço ~110, Genesis ~55, magia ~85, ProjectE ~20, Draconic/Avaritia ~40. Para novos pilares: petróleo 30–60, ciência 60–120, narrativa 80–150 quests ou atividades integradas. Meta global indicativa 1.200–1.500 quests de qualidade após a revisão, podendo ser menor ou maior conforme cobertura real; não infle contagem. Reutilize conteúdo, não replique objetivos.

### 5.5 Dependências, progressão e recompensas

Verifique IDs únicos, referências válidas, ciclos, dependências AND/OR, tarefas opcionais, grupos, tabelas de recompensas, compatibilidade com receitas/eras e caminhos alternativos. Não crie softlocks: nenhum requisito deve depender de receita bloqueada pela própria quest. Preserve IDs de quests, tarefas e recompensas sempre que possível; se migração inevitável, documente impacto e estratégia de compatibilidade. Valide solo e equipes; recompensas de era devem atingir os jogadores corretos, inclusive reconexão/entrada tardia, sem conceder a equipes alheias. Não dependa de @p sem verificar contexto.

Revise XP e recompensas repetitivas. Use componentes, suprimentos, schematics, programas, mapas, documentos, projetos e decorações temáticas. Não entregue a própria solução de uma etapa avançada prematuramente. Verifique EMC, loot, loops, duplicação, recompensas compartilhadas e economia. Recompensas opcionais não podem tornar rota principal inviável por comparação.

### 5.6 Layout e organização

Organize grupos: Comece aqui; Progressão principal; Engenharia mecânica; Indústria; Computação/logística; Natureza/agricultura; Genesis; Magia; Atlas; Programa espacial; Descobertas científicas; O legado perdido; Megaprojetos; Ascensão. Adapte ao layout existente, preserve navegação e IDs. Use ícones reais, títulos curtos, espaçamento adequado ao tamanho dos nós, linhas legíveis, hierarquia visual, ramos opcionais claros e links entre capítulos quando suportados. Não basta verificar coordenadas idênticas: confira sobreposição de ícones e linhas, zoom e navegação no cliente quando possível. Não revele spoilers em ícones/títulos. Não confunda progresso compartilhado com tutorial obrigatório.

## 6. Integração, multiplayer e desempenho

Conecte os três pilares às quests existentes: refinaria abandonada → pesquisa química; Genesis → ciência genética; Atlas → engenharia orbital; Helios → nuclear; Nexus → Lua; Abyssal → submarino. Cada sistema funciona isoladamente. Preserve loot contextualizado, equipamentos recuperáveis, arquitetura, schematics e visualizador. Atualize geradores e templates quando necessário, sem reconstrução massiva. Não altere estruturas já geradas automaticamente.

Considere FTB Teams, Lootr, claims, permissões, progresso compartilhado, recompensas individuais, jogadores com interesses diferentes, reconexão e persistência. Evite duplicação e bloqueios por documento único. Não exija todos os jogadores na mesma missão. Preserve perfil de 16 GB RAM; evite block entities excessivas, chunks permanentemente ativos, buscas ilimitadas e monitoramento por tick. Não aumente heap como solução padrão.

## 7. Execução e critérios de aceite

1. **18.0 — Auditoria atual:** inventário completo, grafo, cobertura, problemas e prioridades; registrar baseline real.
2. **18.1 — Petróleo:** integrar rotas, preservar alternativas, corrigir capítulo, estruturas e schematics relevantes.
3. **18.2 — Ciência:** reaproveitar quests, descobertas e benefícios opcionais, itens/projetos úteis.
4. **18.3 — Fundação narrativa:** cronologia, organizações, verdade central, mapa de pistas e recompensas.
5. **18.4 — Narrativa no mundo:** documentos, Lua, loot, estruturas, investigações e final complementar.
6. **18.5 — Revisão e expansão didática:** corrigir todos os problemas confirmados, revisar individualmente quests antigas e novas, preencher lacunas, reorganizar layout e recompensas.
7. **18.6 — Integração e validação:** parse SNBT, IDs, referências, ciclos, registries, receitas, estágios, recompensas, loot e scripts; boot cliente/servidor quando disponível; amostra representativa de gameplay e persistência. Verificar caminho convencional até Era X sem depender dos novos pilares por análise de dependências/receitas e testes proporcionais. Validar equipe com duas contas reais se disponíveis; caso contrário registrar pendência. Testar localização de estruturas, documentos, terminais, fluidos e recuperação quando aplicável. Não alegar playtest completo se apenas boot ou análise estática.

Critérios: petróleo funcional e opcional; ciência com benefícios não essenciais; história coerente incorporada ao mundo, com investigações e final complementar; quests didáticas para principais funcionalidades dos mods, sem erros estruturais conhecidos, sem redundâncias injustificadas e sem softlocks identificados; compatibilidade e liberdade preservadas. Não use contagem como único critério.

Atualize PROGRESS.md a cada etapa com arquivos, decisões, números reais, testes, limitações e próximo passo. Mantenha QUEST_AUDIT.md, QUESTS.md, PETROCHEMISTRY.md, RESEARCH.md, LORE.md, NARRATIVE.md, ROADMAP.md e outros documentos relevantes coerentes. Separe spoilers. Marque cada funcionalidade como implementada e validada, implementada com validação manual pendente, parcial ou bloqueada (com evidência). Se limite de uso acabar, outra IA deve conseguir retomar sem repetir trabalho. Se trabalhar com subagentes, divida tarefas por arquivos/domínios sem edições concorrentes e revise centralmente IDs, narrativa e balanceamento. Pare ao concluir esta fase.
