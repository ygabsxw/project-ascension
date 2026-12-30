# Project Ascension — Fase 19: Auditoria geral e expansão do mundo

## 1. Contexto e objetivo
Modpack Minecraft 1.21.1 NeoForge, Java 21, inspirado em ATM, semi-expert, com dez eras da Pedra à Ascensão, tecnologia, magia, genética, exploração, veículos e colonização espacial. Quests em português brasileiro. Singleplayer e multiplayer cooperativo, computadores de 16 GB de RAM. Preservar liberdade, rotas alternativas e evitar grinding artificial. Petróleo, pesquisa e narrativa da fase 18 são opcionais. Não alterar Minecraft/modloader nem introduzir GregTech.

A fase 19 deve auditar o projeto inteiro desde a fase 0, corrigir problemas relevantes e implementar um mundo rico em infraestrutura, paisagens e construções úteis. Não entregar somente relatórios. O mundo deve justificar o uso dos mods e veículos.

## 2. Organização do trabalho
- GPT/Codex: aproximadamente 30% do esforço: auditoria geral, contrato técnico, worldgen, conexões regionais, ferramentas, visualizador, compatibilidade e integração final.
- Claude: aproximadamente 70%: auditoria arquitetônica, estruturas terrestres, marítimas, Genesis e espaciais, interiores, loot, schematics, veículos e validação do conteúdo.
- Ambos partem do mesmo commit estável, em branches `fase19-core-worldgen` e `fase19-structures`. Se fase 18 estiver em andamento, preservar sua branch e alterações; não duplicar seu trabalho de quests, petróleo, ciência e narrativa.
- Codex estabelece `FASE19_CONTRACT.md` antes da produção em massa. O responsável humano compartilha o contrato com Claude. Claude pode inventariar e revisar modelos enquanto aguarda, mas não consolidar novos formatos incompatíveis.
- Contrato: caminhos, namespaces, IDs, NBT, schematics, metadados, conectores jigsaw, dimensões/biomas, regras de loot e recuperação, orçamento de desempenho, interface de registro e visualizador. Definir propriedade de arquivos compartilhados e procedimento de integração. Não mudar unilateralmente.
- Claude entrega templates, pools locais e metadados de conteúdo em arquivos independentes; Codex controla registro global, distribuição, conexões, ferramentas compartilhadas e integração. Alterações transversais devem ser propostas no relatório de progresso, não sobrescritas.
- Progresso separado: `PROGRESS_F19_GPT.md` e `PROGRESS_F19_CLAUDE.md`. Consolidar `PROGRESS.md` na integração. Não fazer commits, pushes, merges ou descartar alterações automaticamente. Os humanos realizam as operações Git.

## 3. Compreensão e auditoria histórica (19.0 — GPT)
Ler AGENTS.md, README, PROGRESS, ROADMAP, EXPANSION, GAME_DESIGN, MODLIST, COMPATIBILITY, PROGRESSION, QUESTS, RECIPES, BALANCING, STRUCTURES, EXPLORATION, PERFORMANCE, MULTIPLAYER, SOURCES, FASE_17, FASE_18, PETROCHEMISTRY, RESEARCH, LORE e NARRATIVE, quando existentes; localizar equivalentes. Inspecionar working tree, catálogo/lock, scripts KubeJS, datapacks, FTB Quests, NBT, geradores, visualizador, perfis cliente/servidor. Documentação não prova implementação.

Criar PROJECT_AUDIT.md com funcionalidade, fase de origem, arquivos, estado, evidência, prioridade e ação. Classificar: validada, implementada com teste manual pendente, parcial, ausente, substituída, bloqueada ou removida justificadamente. Recuperar ideias esquecidas relevantes; não reintroduzir incompatibilidades comprovadas.

### Auditoria técnica
- Mods: versões, dependências, duplicatas, registros, distribuição real, cliente/servidor, recursos desativados, perfis experimentais, funcionalidades subutilizadas. Revisar Create/addons, Sable, Aeronautics, Offroad, Deep Seas, Cosmonautics, Ad Astra/Planets/Giselle/Ad Astranautics se disponível, Jurassic Reborn, Mekanism, MI, Oritech, IE, IF, AE2, RS, ProjectE, Draconic, Re:Avaritia, MineColonies, magia, fauna, biomas, decoração e otimização. Novos mods apenas com benefício concreto e compatibilidade verificada.
- Integrações: minérios, tags, fluidos, combustíveis, FE, energia mecânica, química, armazenamento, automação, transporte, veículos, espaço, recuperação, EMC, receitas alternativas. Não obrigar uso de todos os mods.
- Progressão I–X: ciclos, receitas inacessíveis, itens antecipados, rotas incompletas, desbloqueios, bypass, loot e EMC. Corrigir problemas críticos no escopo; coordenar mudanças compartilhadas com fase 18.
- Quests: IDs, referências, dependências, recompensas e cobertura de exploração/veículos/estruturas. Revisão didática integral pertence à fase 18; adicionar capítulos independentes quando necessário, preservar IDs e progresso.
- Multiplayer: FTB Teams/Chunks/Quests, estágios de equipe (inclusive comandos @p), Lootr, claims, chunk loading, permissões, passageiros, inventários, veículos, reconexão, persistência, transferência dimensional, voz. Não declarar teste com dois jogadores se não realizado.

## 4. Auditoria estrutural (19.1 — Claude)
Inventariar todos os templates NBT, jigsaw pools, structure sets, processors, loot, biome tags, schematics, geradores e estruturas de mods externos, distinguindo conteúdo próprio. Registrar ID, categoria, dimensão, biomas, tamanho, variantes, frequência, equipamentos, loot, qualidade e problemas. Usar ferramentas existentes para inspeção visual, interiores, cortes e composições. Avaliar proporções, fachada, silhueta, telhados, materiais, janelas, iluminação, paisagismo, circulação, escadas, salas, mobiliário, acessibilidade e identidade. Corrigir caixas genéricas, salas vazias, orientações e modelos problemáticos; preservar os bons.

## 5. Regra obrigatória: aproveitar os mods em TODAS as categorias
A arquitetura, decoração, infraestrutura e funcionalidade devem aproveitar o ecossistema real de mods desde a concepção, tanto em estruturas naturais quanto em schematics dos jogadores. Não produzir mapas vanilla com máquinas inseridas depois. Vanilla é permitido quando adequado; não impor porcentagem artificial. Inventariar registros reais, blockstates, assets e itens por função: fachadas, telhados, janelas, portas, pisos, iluminação, móveis, máquinas, energia, logística, computação, genética, veículos, espaço, agricultura, segurança, magia e pesquisa. Não inventar IDs/APIs. Investigar também mods menores.

Usar quando instalados e adequados: Chipped, Rechiseled, FramedBlocks, Copycats+, Macaw’s, Create Deco/Design n Decor, Supplementaries, Handcrafted, MrCrayfish’s Furniture, Domum Ornamentum; painéis, grades, tubulações, passarelas, iluminação industrial e mobiliário real.

| Categoria | Equipamentos e elementos reais a aproveitar |
|---|---|
| Fábricas | Create, Mekanism, MI, Oritech, IE, IF, Ender IO, Actually Additions, PneumaticCraft; máquinas, esteiras, tanques, cabos, armazenamento |
| Data centers | AE2, RS, CC:Tweaked, Advanced Peripherals; terminais, monitores, redes, energia |
| Aeroportos | Aeronautics, Flight Control, Propulsion, Create, Sable; componentes, oficinas, controle, abastecimento |
| Ferrovias | Create, Steam ’n’ Rails; trilhos, sinais, carga, tanques, logística |
| Marítimas | Deep Seas; propulsão, lastro, sonar se existente, mergulho, pesquisa |
| Genesis | Jurassic Reborn; cercas, portões, DNA, incubadoras, recintos, alimentação, decorações e contenção reais |
| Espaço | Ad Astra, Planets, Cosmonautics, Ad Astranautics se disponível; suporte à vida, tanques, foguetes, acoplamento, comunicação, energia |
| Energia | Mekanism Generators, Powah, Extreme Reactors, Advanced Generators, New Age, IE, Oritech |
| Residências/comércio | Cozinhas, eletrodomésticos, móveis, camas, armários, iluminação, portas e janelas |

### Estruturas naturais versus schematics
Naturais: instalações exploráveis, equipamentos reais recuperáveis, desenergizados, inventários vazios/controlados, loot contextual, sinalização e história; multiblocos avançados incompletos quando necessário. Preservar regras da fase 16: sem blocos criativos, NBT perigoso, energia/combustível gratuito excessivo, duplicação, EMC explorável ou bypass crítico de era. Não substituir tudo por decoração falsa. Verificar recuperação com ferramenta correta e reinstalação quando possível.

Schematics: versões intactas, equipadas com máquinas reais, conexões coerentes, manutenção, materiais e instruções de montagem/configuração. Projetos devem ser utilizáveis, não cascas vazias. Oferecer variantes arquitetônica, equipada ou modular quando úteis. O jogador fornece materiais e energia; não copiar inventários, energia armazenada ou NBT explorável. Verificar Schematicannon, orientação, multipartes, block entities, multiblocos, computadores, trilhos e componentes de veículos. Se colocação automática não suportada, incluir marcação, lista de materiais e instruções manuais. Não declarar funcionalidade sem validação.

Exemplos funcionais: refinaria com entrada, tanques, processamento, saídas, distribuição e energia; Genesis com fósseis, DNA, incubação, contenção e alimentação; data center com controladores, armazenamento, terminais e expansão; estação espacial com habitação, energia, suporte à vida, comunicação e acoplamento; fábrica com entrada, processamento, automação, saída e manutenção.

Metadados por modelo: ID, categoria, função, organização, mods, equipamentos, decoração, dimensões, materiais, era, biomas/dimensão, loot, recuperação, montagem manual, compatibilidade e estado de validação. Alimentar catálogo e visualizador.

## 6. Expansão terrestre (19.2 — Claude)
- Cidades: casas, mansões, apartamentos, arranha-céus, bairros, vilas rurais; lojas, mercados, restaurantes, hotéis, shoppings, escritórios, bancos, postos, oficinas; hospitais, clínicas, escolas, universidades, bibliotecas, delegacias, bombeiros, administração, esportes e parques; metrô, estações, rodoviárias, garagens, pontes, túneis, viadutos, praças, iluminação e subestações. Estilos industrial, costeiro, montanhoso, rural, moderno, científico, histórico e degradado. Cidades raras e variadas, não saturar o Overworld.
- Indústrias: siderúrgicas, refinarias, veículos, eletrônicos, máquinas, minérios, minas, pedreiras, armazéns, logística, química, reciclagem, alimentos, combustíveis. Distribuição coerente de recebimento, processamento, produção, controle, manutenção, expedição e energia.
- Energia: hidrelétricas, barragens, eólicas, solares, térmicas, nucleares, fusão, subestações, distribuição, armazenamento e laboratórios. Naturais sem produção gratuita desbalanceada; schematics funcionais com recursos do jogador.
- Aeroportos: pistas dimensionadas para veículos suportados, taxiways, terminais, torres, hangares, helipontos, manutenção, combustível, carga. Aeródromos rurais, regionais, internacionais, científicos, remotos, bases fictícias e centros de lançamento.
- Ferrovias: estações pequenas/centrais, carga, pátios, oficinas, depósitos, metrô, pontes, túneis, monotrilho, abastecimento. Diferenciar trilhos decorativos e utilizáveis; permitir restauração.
- Ciência: observatórios, radiotelescópios, física, química, robótica, computação, data centers, meteorologia, biologia, pesquisa dimensional, bunkers, controle e comunicação.

## 7. Oceanos e Genesis (19.3 — Claude)
Superfície: portos comerciais/industriais, marinas, estaleiros, faróis, plataformas petrolíferas, estações oceanográficas, cargueiros, petroleiros, navios científicos e grandes embarcações abandonadas. Submersas: naufrágios, submarinos, laboratórios, indústrias, cidades submersas, ruínas abissais, instalações secretas, mineração e comunicação. Interiores exploráveis com compartimentos, salas técnicas, depósitos e equipamentos. Distribuir por costa, superfície, águas rasas, profundas, abismos e cavernas; ajustar recompensas à progressão. Deep Seas: verificar lastro, sonar, propulsão, controle, carga, energia, acoplamento e persistência reais. Submarinos úteis, não obrigatórios.

Genesis: ilhas turísticas (visitantes, hotéis, recintos, monotrilho), científicas (DNA, incubação, contenção, heliponto), reservas naturais (observação e monitoramento), abandonadas (recintos danificados e laboratórios evacuados), marítimas (lagunas, aquários, biologia) e confidenciais (bunkers, data centers). Usar equipamentos Jurassic Reborn reais. Investigar geração controlada de dinossauros por bioma/estrutura, animais aquáticos/voadores, reprodução, predadores e contenção. Evitar excesso de entidades e preservar importância da genética. Schematics de recintos, aviários, lagunas, centros veterinários, alimentação, safari, segurança e parques modulares. Identidade original Genesis, não copiar mapas ou assets de terceiros sem autorização.

## 8. Espaço (19.4 — Claude)
Auditar resultados reais da fase 17: planetas, luas, órbitas, foguetes convencionais/personalizados, transferências, acoplamento, satélites, mineração, suporte à vida, combustível, multiplayer e persistência. Não pressupor ponte Ad Astra/Cosmonautics concluída.

Órbitas: estações pequenas/grandes, satélites, sondas, telescópios, comunicação, estaleiros, refinarias, depósitos, mineração, laboratórios, colônias, cargueiros abandonados, destroços e cápsulas. Interiores de habitação, energia, pesquisa, armazenamento, controle, acoplamento e manutenção. Estações naturais estáticas por padrão; estruturas físicas móveis apenas quando seguras e justificadas.

Planetas: Lua com mineração, observatórios e missões antigas; Marte com colônias, indústria, fazendas protegidas, processamento e lançamento; outros corpos com identidade própria, minas, laboratórios, bases automatizadas, comunicação e ruínas. Adaptar ao ambiente real; não apenas recolorir modelos. Schematics de foguetes, naves de carga/passageiros/mineração, sondas, satélites, módulos, estações, estaleiros, refinarias e colônias.

## 9. Worldgen e regiões conectadas (19.5 — GPT)
Auditar biomas, sobreposição, raridade, oceanos, cavernas, altitude, rios, ilhas, dimensões, desempenho e estruturas. Revisar resultados reais de Regions Unexplored, BOP, Terralith, BloomingNature, Deeper Oceans, Incendium, Nullscape e alternativas. Priorizar compatibilidade, não escrever gerador inteiro sem necessidade.

Paisagens: cadeias montanhosas, vales, florestas gigantes, arquipélagos, cânions, rios, planícies para cidades/aeroportos/agricultura, geleiras, vulcões, geotermia, cavernas e oceanos profundos. Considerar Distant Horizons e voo.

Regiões modulares conectadas: industrial (cidade, fábrica, usina, estação, porto); científica (universidade, observatório, laboratório, aeroporto); rural (vila, fazendas, silos, estação); costeira (cidade, porto, estaleiro, farol, plataforma); Genesis (parque, laboratório, aeroporto, porto, reserva). Usar jigsaw ou mecanismos existentes. Começar por conexões locais determinísticas, evitar buscas globais e geração forçada de chunks.

Estradas urbanas/rurais, rodovias, pontes, viadutos, túneis, ferrovias e acessos: considerar inclinação, altitude, rios, água, obstáculos, chunks, terreno e colisões. Evitar vias suspensas sem suporte, trilhos interrompidos e túneis bloqueados. Se redes continentais forem inviáveis, entregar regiões locais funcionais e módulos para o jogador conectar. Incentivar carros, caminhões, trens, aviões, helicópteros, navios, submarinos e foguetes pelo transporte de carga, exploração e logística, sem bloquear teletransporte ou alternativas.

## 10. Schematics e veículos (19.6 — Claude)
Metas flexíveis de cobertura total, incluindo modelos existentes:

| Categoria | Total sugerido |
|---|---:|
| Casas e edifícios | 15–25 |
| Fábricas e galpões | 15–20 |
| Veículos terrestres | 10–15 |
| Aviões e helicópteros | 10–15 |
| Navios e submarinos | 10–15 |
| Trens e vagões | 10–15 |
| Genesis | 10–15 |
| Foguetes e naves | 10–20 |
| Estações espaciais | 10–15 |
| Energia | 10–15 |
| Laboratórios | 5–10 |

Veículos: carros, offroad, caminhões/tanque/safari, locomotivas/vagões, aviões leves/carga, helicópteros, barcos, cargueiros, petroleiros, submarinos, foguetes e naves. Verificar montagem, controle, propulsão, energia, combustível, massa, flutuação, estabilidade, colisão, inventário, passageiros, desmontagem e persistência. Modelo não operado em jogo = validação funcional pendente. Megaprojetos modulares: cidade, aeroporto, porto, petroquímica, nuclear/fusão, Genesis, cidade submarina, pesquisa, ferrovia, centro espacial, estação orbital e colônia.

## 11. Narrativa e identidade (Claude, coordenado com fase 18)
Usar história e organizações efetivamente definidas: Ascension Industries, Genesis Corporation, Atlas Aerospace, Abyssal Research, Helios Energy, Nexus Technologies, Aether Institute, Ascension Directorate. Identidade visual, arquitetura, paletas, equipamentos, sinalização, documentos, terminais e pistas coerentes. Não contradizer a narrativa nem duplicar quests. Se fase 18 incompleta, preparar pontos de integração independentes. Estados de conservação distintos: preservada, abandono recente/antigo, destruída parcialmente, submersa, vegetação e danos narrativos. Storytelling por salas evacuadas, áreas interditadas, manutenção, contenção e registros. Narrativa opcional.

## 12. Visualizador e ferramentas (19.7 — GPT)
Expandir visualizador existente: texturas, orientações, escala, navegação, filtros por categoria/dimensão/bioma/organização/mod, pesquisa, andares, cortes, ocultar água/telhados/paredes, destacar equipamentos recuperáveis, máquinas e baús, loot, dimensões, blocos, materiais, variantes, cidades compostas, regiões, veículos, schematics e estado de validação. Interface responsiva e simples. Aprimorar bibliotecas de salas/fachadas/móveis, kits, geração modular, posicionamento de máquinas, validação de IDs/NBT/referências, prévias jigsaw e catálogo. Evitar variações superficiais em massa.

## 13. Balanceamento, desempenho e saves (ambos)
Frequência por tamanho, raridade, era, bioma, dimensão, loot e narrativa. Pequenas estruturas mais comuns; grandes cidades, Genesis, indústrias, instalações secretas e órbitas avançadas equilibradas. Loot temático e compatível com Lootr, sem bypass. Preservar IDs, registros, inventários, veículos e saves; sem retrogen destrutivo. Documentar mudanças para novos chunks ou novos mundos.

Hardware alvo 16 GB: avaliar inicialização, heap, chunks, geração, block entities, entidades, templates, TPS, salvamento, DH, Sodium, Sable, shaders e estruturas móveis. Evitar máquinas abandonadas ativas, chunk loading permanente, entidades excessivas, buscas globais, processamento por tick e megaconstruções frequentes. Não resolver apenas aumentando heap.

Metas totais flexíveis: 80–120 tipos próprios naturais, 300–500 templates/variantes, 115–180 schematics; verificar inventário atual antes de definir adições. Qualidade e desempenho acima de contagem. As faixas por categoria são orientativas, não cotas cumulativas rígidas.

## 14. Validação de conteúdo (19.8 — Claude) e integração final (19.9 — GPT)
Validar proporcionalmente: IDs/NBT, datapacks, registro, geração natural em biomas/dimensões adequados, posicionamento, jigsaw, interiores, loot, recuperação, Schematicannon, montagem e operação, salvamento/reabertura, eras, multiplayer e impacto relevante no desempenho. Colocação manual não prova geração natural; boot não prova gameplay. Agrupar testes, evitar repetições e experimentos científicos desnecessários. Registrar evidências, bloqueios e testes manuais pendentes. Codex integra após entrega humana das branches, resolve interfaces, valida cliente/servidor e consolida documentação. Não executar merge automaticamente.

## 15. Entregas e autonomia
Atualizar progressos separados a cada etapa: arquivos, decisões, problemas, correções, modelos, integrações, evidências, pendências e próxima ação. Criar/atualizar PROJECT_AUDIT.md, FASE19_CONTRACT.md, WORLDGEN.md, STRUCTURES.md, STRUCTURE_CATALOG.md, SCHEMATICS.md, VEHICLES.md, EXPLORATION.md, PERFORMANCE.md e COMPATIBILITY.md conforme necessidade. Não reinventar sistemas existentes, inventar IDs ou resultados, solicitar aprovação para decisões rotineiras ou iniciar fase seguinte. Preservar trabalho não commitado. Se limite acabar, outra IA deve conseguir continuar.

Conclusão: auditoria abrangente, correções relevantes, estruturas revisadas e expandidas, paisagens, infraestrutura regional quando viável, schematics equipados, veículos quando suportados, visualizador, loot, recuperação, liberdade de gameplay, compatibilidade com fase 18 e desempenho considerado. Distinguir concluído de pendente. Começar pela inspeção real do repositório e implementar efetivamente.
