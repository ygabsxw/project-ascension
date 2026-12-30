# Project Ascension — Fase 17
## Recuperação de conteúdo, integração espacial e expansão orbital

Continue autonomamente o desenvolvimento da versão 0.9.0 para Minecraft 1.21.1, NeoForge e Java 21. Leia AGENTS.md, EXPANSION.md, PROGRESS.md, MODLIST.md, COMPATIBILITY.md, PROGRESSION.md, QUESTS.md, STRUCTURES.md, ROADMAP.md, pack/catalog.json, pack/lock.json e relatórios relevantes. Inspecione o estado real do repositório antes de editar.

Preserve as fases 0–16, incluindo o hotfix Botania Revived × Productive Bees, os 361 mods externos, 610 quests, 71 capítulos, 10 eras, 43 tipos de estruturas, 168 templates, 36 schematics, 188 tabelas de loot enriquecidas e 312 IDs de blocos recuperáveis. Preserve IDs, saves e progresso dos jogadores. Se o estado real tiver avançado, preserve também essas alterações.

## 1. Filosofia

O pack deve oferecer variedade semelhante a All the Mods, com identidade própria: tecnologia, magia, natureza, construção, automação e exploração terrestre, marítima, aérea e espacial. Não descarte mods apenas por temática semelhante: diferentes mecânicas e caminhos são desejáveis. Rejeite por incompatibilidade demonstrada, ausência de versão compatível, instabilidade, custo de desempenho ou duplicação sem benefício real. Pesquise Modrinth, CurseForge, GitHub e fontes oficiais. Não altere Minecraft ou loader. Não persiga contagem arbitrária de mods.

## 2. Cosmonautics e integração espacial — prioridade máxima

### 2.1 Coexistência

Reutilize o laboratório Cosmonautics de 21 mods e investigue Create Cosmonautics, Create Aeronautics, Sable, Deep Seas, Ad Astra, Ad Astra: Planets e Giselle Addon. Verifique versões, dependências, dimensões, física, renderização, receitas, registries e networking. Integre Cosmonautics aos perfis principais de cliente e servidor se seguro, mesmo que a ponte dimensional completa ainda não exista. Preserve o laboratório para diagnóstico. Não altere JARs de terceiros.

### 2.2 Ad Astranautics antes de desenvolver uma ponte própria

Investigue https://www.curseforge.com/minecraft/mc-mods/ad-astranautics como candidato, não como dependência já validada. Confirme suporte a NeoForge 1.21.1, versões de Create/Sable/Aeronautics, coexistência com Cosmonautics, Ad Astra: Planets e Giselle, lançamento, órbitas, pouso, acoplamento, persistência, multiplayer e desempenho. Priorize reutilizar uma integração existente se ela realmente resolver o problema. Não substitua Cosmonautics automaticamente: preserve suas mecânicas exclusivas quando possível.

### 2.3 Ponte dimensional

Objetivo: foguetes personalizados e convencionais acessarem os mesmos destinos, incluindo Lua, Marte, Vênus, Mercúrio, planetas e luas adicionais, estações, espaço profundo e retorno ao Overworld, conforme dimensões reais disponíveis. Se necessário, desenvolva mod próprio Java/NeoForge usando APIs e eventos reais. Investigue serialização e transferência de sublevels Sable. Preserve geometria, block entities, inventários, passageiros, propulsão, combustível, orientação, posição, propriedade e permissões. Implemente transferência segura, com recuperação em caso de falha, sem duplicar nem destruir a nave de origem antes de confirmar destino. Teste salvar/reabrir. Não finja integração teleportando apenas o jogador. Se a ponte não for viável, mantenha ambos os sistemas no pack principal se coexistirem com segurança, conectando suas dimensões próprias à progressão. Documente bloqueios concretos.

### 2.4 Integração tecnológica

Conecte Create e addons, Mekanism, MI, Oritech, PneumaticCraft, AE2, CC:Tweaked, Advanced Peripherals, energia, combustíveis e Ad Astra. Preserve dois caminhos legítimos: foguetes convencionais simples e veículos personalizados avançados. Receitas coerentes, alternativas e sem bypass de eras ou EMC. Atualize centros de lançamento, hangares, bases lunares e estações com equipamentos recuperáveis e loot temático.

### 2.5 Navegação orbital livre

O espaço deve ser um ambiente de gameplay permanente, não apenas menu de seleção de planetas. Investigue e implemente conforme suporte real: navegação livre, órbitas, trajetórias, manobras, lançamento, transferência orbital, viagens interplanetárias, acoplamento/desacoplamento, passageiros e cargas, mineração de asteroides, reabastecimento, construção orbital e retorno seguro. Integre oxigênio, temperatura, energia, combustível e suporte à vida sem burocracia excessiva. Distinga órbitas físicas simuladas de dimensões orbitais estáticas. Não prometa funcionalidades nativas sem confirmação.

### 2.6 Satélites e sondas

Investigue Sputnik e programação Lua do Cosmonautics, se presentes na versão real, e integração com CC:Tweaked e Advanced Peripherals. Possibilite satélites artificiais, sondas não tripuladas e interplanetárias, comunicação, navegação/GPS, meteorologia, observação planetária, telescópios, monitoramento de bases e constelações. Dê utilidade prática: transmissão de dados, comunicação entre computadores, coordenadas, localização de veículos e estações, monitoramento de recursos, telemetria e automação de missões. Separe funções nativas, integrações possíveis e desenvolvimento próprio. Não invente APIs. Se inviável, ofereça alternativas funcionais claramente identificadas.

### 2.7 Megaprojetos orbitais

Crie trilha opcional de infraestrutura progressiva:

| Projeto | Finalidade |
|---|---|
| Estação inicial | Primeira base habitável |
| Estação internacional | Base modular cooperativa |
| Estaleiro orbital | Construção e manutenção de naves |
| Refinaria orbital | Processamento de recursos |
| Estação de abastecimento | Combustível e logística |
| Estação de mineração | Recursos de asteroides |
| Laboratório e observatório | Pesquisa e exploração |
| Centro de controle | Telemetria e missões |
| Colônia espacial | Habitação permanente |
| Nave cargueira | Logística interplanetária |
| Nave de exploração | Expedições distantes |
| Constelação de satélites | Comunicação e monitoramento |
| Estação turística | Construção e decoração |
| Megacomplexo industrial | Automação avançada |

Permita fábricas em órbita com Create, Mekanism, MI, Oritech, AE2, Refined Storage, Powah, Extreme Reactors, PneumaticCraft, CC:Tweaked, Advanced Peripherals e mods espaciais aprovados. Integre energia, armazenamento, processamento, automação e logística conforme suporte real. Diferencie bases estáticas de estruturas móveis: não presuma que toda máquina funciona em sublevels físicos.

### 2.8 Estruturas espaciais naturais

Crie pontos de interesse em órbitas e dimensões reais, não apenas na Terra: estações abandonadas, satélites danificados/desativados, sondas perdidas, destroços de foguetes e cargueiros, estaleiros, refinarias, laboratórios, observatórios, postos de abastecimento, colônias, instalações militares fictícias, complexos de mineração de asteroides, ruínas extraterrestres, campos de destroços, cápsulas de emergência e centros de comunicação.

Preserve a qualidade das fases 12 e 16: identidade arquitetônica, interiores mobiliados, comando, dormitórios, laboratórios, corredores pressurizados, manutenção, armazenamento, máquinas, painéis solares, antenas, acoplamento, hangares, iluminação e deterioração coerente com storytelling ambiental. Use blocos e equipamentos reais dos mods, não caixas genéricas vanilla.

Loot e recuperação: painéis solares, oxigênio, computadores, antenas, eletrônicos, motores, navegação, tanques, máquinas, armazenamento, equipamentos científicos, componentes de foguetes, materiais extraterrestres, decoração e peças de satélites. Permita desmontagem e reutilização legítimas, com equipamentos seguros, vazios e desenergizados; controle raridade, localização, dificuldade, EMC e eras. Preserve Lootr. Não gere veículos físicos complexos automaticamente sem comprovar estabilidade e persistência; use instalações estáticas ou schematics como alternativa. Evite carregamento permanente excessivo.

### 2.9 Schematics espaciais

Expanda biblioteca com foguetes inicial, explorador e cargueiro; naves interplanetária, mineradora e de passageiros; satélite simples e de comunicação; sonda; módulos habitacional, pesquisa, armazenamento, energia e acoplamento; estação inicial e modular; estaleiro; refinaria; centro de lançamento; base de abastecimento; colônia. Priorize modularidade e sistemas de schematics realmente suportados. Valide montagem e componentes operacionais; geometria correta não prova funcionamento. Atualize visualizador e documentação.

### 2.10 Programa Espacial Ascension — quests PT-BR

Crie aproximadamente 80–150 quests espaciais adicionais, ajustadas ao conteúdo efetivo, sem inflar números. Ensine montagem, funcionamento, energia, automação, navegação e integração, com nomes de itens reconhecíveis e recompensas equilibradas.

1. Fundamentos: propulsão, combustível, massa, empuxo, controle e equipamentos.
2. Primeiro lançamento: foguete, plataforma, preparação, lançamento, órbita e retorno.
3. Infraestrutura orbital: estação, energia, oxigênio, armazenamento, expansão e acoplamento.
4. Satélites e automação: sondas, Lua (linguagem), telemetria, comunicação e monitoramento.
5. Indústria espacial: asteroides, processamento, automação, refinarias, abastecimento e cargas.
6. Exploração interplanetária: missões, planetas, bases, órbitas distantes, recuperação tecnológica e logística.
7. Civilização espacial: estaleiros, grandes naves, colônias, constelações, indústria e megaprojetos.

Preserve a possibilidade de concluir a campanha com foguetes convencionais. Megaprojetos opcionais, não grind obrigatório.

### 2.11 Eras espaciais

Era VI Nuclear: energia e preparação; VII Espacial: primeiros foguetes, órbita terrestre, satélites e estações; VIII Interplanetária: viagens avançadas, mineração, estaleiros e logística; IX Cósmica: grandes instalações e destinos distantes; X Ascensão: colônias e megacomplexos. Não bloqueie artificialmente atividades iniciais nem altere as dez eras.

### 2.12 Persistência, multiplayer e desempenho espacial

Verifique naves, satélites, inventários, passageiros, salvar/reabrir, reconexão em órbita, recuperação de jogadores, propriedade compartilhada, FTB Teams/Chunks, AeroClaims, prevenção de duplicação e perda de veículos, carregamento sob demanda e limites de chunks. Considere grandes estruturas físicas, DH, SSRD, Sodium, Iris, Sable, Apple Silicon e Windows. Não mantenha toda a infraestrutura simulada permanentemente sem necessidade.

## 3. Biomas, natureza e worldgen

Preserve Regions Unexplored, Deeper Oceans e Nullscape se presentes. Reavalie Biomes O' Plenty, Let's Do BloomingNature, Terralith e Incendium. Verifique TerraBlender, datapacks, biome modifiers e distribuição real dos biomas. Busque florestas, árvores, flores, madeiras, montanhas, cânions, vales, ilhas tropicais para Genesis, oceanos navegáveis e Nether variado. Valorize exploração aérea e DH. Atualize biomas elegíveis de cidades, aeroportos, portos, fábricas, parques, ruínas e bases submarinas. Evite estruturas flutuantes ou enterradas indevidamente. Preserve saves; documente efeitos em chunks novos e recomendação de novo mundo. Não empilhe geradores incompatíveis à força.

## 4. Magia

Reavalie Blood Magic mantendo Neo Vitae e Botania Revived. Temática semelhante não significa equivalência: altares, rituais, essência vital, equipamentos e automação podem oferecer caminhos distintos. Avalie addons mágicos relevantes. Integre quests, estruturas, loot, receitas, EMC e eras. Preserve hotfix Productive Bees.

## 5. Exploração e dimensões

Reavalie Blue Skies, Aether: Lost Content, Incendium e addons de Aether, Twilight Forest, Cataclysm e outras dimensões. Preserve Deep Aether. Blue Skies e Lost Content não são substitutos integrais dos mods existentes. Integre quests, loot e estruturas; não torne todas as dimensões obrigatórias.

## 6. Fauna e pré-história

Reavalie Better Animals Plus, Unusual Prehistory 2, Jurassic Revived, Hammond's Legacy e addons reais de Jurassic Reborn. Preserve Jurassic Reborn, Alex's Mobs, Naturalist, Hybrid Aquatic e Aquaculture. Amplie fauna terrestre, aquática e aérea, zoológicos, reservas, aquários e parques. Priorize cercas, veículos, equipamentos, sinalização e decoração Jurassic Park. Evite duplicações problemáticas de espécies e genética. Integre blocos e loot recuperável ao Projeto Genesis.

## 7. Tecnologia e veículos

Reavalie Thermal Expansion e família Thermal, Advanced Generators original, Advanced Mining Dimension, AllTheOres, Advanced Rocketry Beyond, Create Aeronauten e addons relevantes de Aeronautics, Sable, Offroad, Simulated, Deep Seas e Cosmonautics. Preserve substitutos existentes quando úteis. Não introduza um terceiro sistema espacial sem benefício concreto. Priorize carros, caminhões, helicópteros, aviões, trens, navios, submarinos, foguetes, veículos industriais, controle, cargas e automação móvel. GregTech permanece fora por decisão de design.

## 8. Arquitetura e decoração

Reavalie ArchitectureCraft, BlockCarpentry, Decorative Blocks, LittleTiles, Chisels & Bits e novos mods de mobiliário. Preserve FramedBlocks, Domum Ornamentum, Copycats+, Chipped, Rechiseled, Macaw's e demais existentes. Priorize arcos, curvas, formatos personalizados, decoração industrial, urbana, hospitalar, científica, espacial e temática. Considere custo de block entities. Melhore estruturas existentes sem destruir o trabalho das fases 12 e 16.

## 9. Shaders e otimização

Reavalie Iris, Lithium, ImmediatelyFast, C2ME, Noisium, ServerCore, Connectivity, More Culling, Alternate Current, FastSuite, FastWorkbench, FastFurnace, Krypton, Debugify, Memory Leak Fix, Smooth Boot Reloaded, LazyDFU, Let Me Despawn e Observable. Verifique versões e conflitos reais; não instale indiscriminadamente. Não substitua Sodium por OptiFine, Embeddium ou Rubidium sem justificativa excepcional. Priorize compatibilidade Iris/Sodium/DH/Flywheel/Sable, veículos com shaders, RAM, chunks, voos, fábricas, cidades e multiplayer. Preserve perfis de desempenho e qualidade; DH e shaders opcionais. Considere máquinas de 16 GB, Apple M5 e Windows com GPU dedicada. Não resolva tudo aumentando heap.

## 10. Auditoria de candidatos descartados

Inspecione todo pack/catalog.json e relatórios 0–16, inclusive candidatos não nomeados aqui. Para cada candidato relevante, registre funcionalidade, versão e fonte, diferença frente ao substituto, possibilidade de coexistência, conflito concreto, solução razoável e decisão. Aceite novos mods que agreguem conteúdo real. Ausência no Modrinth não basta para rejeitar. Não invente versões, IDs ou compatibilidade.

## 11. Integração transversal e balanceamento

Para mods aprovados, atualize conforme aplicável quests PT-BR, eras, receitas, unificação de minérios, fluidos, combustíveis, EMC, loot, estruturas, equipamentos recuperáveis, schematics, visualizador, multiplayer, catálogo, lock e perfis. Preserve IDs e progresso. Mantenha semi-expert divertido, caminhos alternativos e projetos opcionais. Evite grind artificial, bypass de eras, duplicação EMC, loops infinitos, acesso indevido a recursos extraterrestres e trivialização do endgame. Preserve a política seletiva de recuperação tecnológica da fase 16.

## 12. Execução no Antigravity

Use Orchestrator Gemini Neon High se disponível; delegue implementação repetitiva ao executor (Gemini Helium se configurável). Planejador revisa arquitetura, integração dimensional, qualidade e balanceamento. Trabalhe autonomamente, em lotes incrementais, sem reiniciar fases, reconstruir sistemas funcionais ou criar planejamento excessivo. Não transforme desenvolvimento em experimento científico: faça testes essenciais, sem ciclos redundantes. Não faça commit/push automático nem inicie outra fase. Priorize espaço antes de expansões opcionais.

Ordem: (1) coexistência Cosmonautics e investigação Ad Astranautics; (2) ponte espacial, órbitas, satélites e infraestrutura; (3) biomas; (4) shaders e otimização; (5) magia; (6) dimensões; (7) fauna/Genesis; (8) tecnologia, decoração e demais candidatos. Se houver bloqueio comprovado, registre e prossiga com tarefas independentes.

## 13. Validação essencial

Verifique boot cliente/servidor, mods, Mixins, geração real, estruturas, receitas, quests, block entities, EMC, persistência, transições dimensionais, renderização e memória. Para integração espacial, teste lançamento, órbita, pouso, retorno, inventários e passageiros, salvar/reabrir e falhas de transferência quando possível. Boot não prova gameplay. Teste recuperação e reutilização de equipamentos e schematics funcionais. Distinga testes offline, testes reais Minecraft e pendências manuais (incluindo duas contas reais, Windows e shaders quando indisponíveis). Não declare sucesso sem evidência.

## 14. Persistência e critérios de conclusão

Atualize PROGRESS.md incrementalmente: decisões, fontes, versões, mods adicionados/rejeitados, conflitos, arquivos, integrações, estado Cosmonautics/Ad Astra/Ad Astranautics, quests, estruturas, worldgen, desempenho, testes e próximas ações. Outra IA deve conseguir retomar exatamente do ponto interrompido. Atualize documentação, catálogo, lock, changelog e perfis.

Classifique cada funcionalidade como implementada e validada; implementada com teste manual pendente; parcial; ou bloqueada por limitação comprovada. Entregue a melhor integração espacial segura possível, foguetes convencionais e personalizados, navegação orbital, estações, satélites, sondas, indústria espacial, estruturas exploráveis, equipamentos recuperáveis, schematics, quests, integração com eras e multiplayer, além da reavaliação completa dos candidatos e expansões aprovadas. Não apresente objetivos conceituais como recursos existentes. Preserve estabilidade e funcionalidades anteriores.

Comece imediatamente pelo estado real do repositório e pela integração espacial. O objetivo final é permitir desenvolver uma civilização multiplanetária, com engenharia, construção, automação, exploração e logística entre Terra, Lua, Marte e demais destinos disponíveis.
