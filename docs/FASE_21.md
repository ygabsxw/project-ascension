# PROJECT ASCENSION — Fase 21
## Balanceamento, integração preparada, campanha survival e expansão do endgame
**Documento de execução para o Codex do Gabriel — 01/01/2027**

> Esta fase continua o Ascension Core da Fase 20. O objetivo é transformar a quantidade de conteúdo já implementada em uma campanha coerente, estável, desafiadora e divertida para 1–2 jogadores (eventualmente até 4), com máquinas, exploração, magia, progressão em eras, objetivos finais e quests que ensinam os mods. Não reiniciar o mod e não iniciar outra rodada geral de redesign.

## 0. Instruções principais

Leia os documentos existentes da Fase 20, especialmente FASE20_RESUMO.md, FASE_20_MATERIAIS.md, FASE_20_REFINAMENTO_V3.md, FASE20_CONTRACT.md, FASE20_INTEGRATION.md, VALIDATION.md e matrizes MATERIALS.csv, RECIPES.csv, EQUIPMENT.csv, MODULES.csv, conforme seus caminhos reais. Leia AGENTS.md e os contratos de ownership pertinentes. Inspecione código/registries/receitas reais, alterações locais e o estado do Git antes de agir.

A especificação abaixo é um briefing de **execução**, não pedido para gastar a sessão inteira em auditoria ou produzir apenas ideias. Trabalhe em lotes, priorizando lacunas reais e correções concretas. Aproveite os resultados anteriores. Agrupe testes relacionados e evite baterias longas repetidas a cada mudança. Não alegue gameplay validado sem evidência. Se uma parte depender da estabilização do Cauê, deixe-a como overlay inativo ou roteiro de validação, conclua as partes independentes e pare antes da integração ativa.

**Sem commit, push, merge, cherry-pick para branch compartilhada, deploy, publicação ou alteração no servidor hospedado.** Esta tarefa autoriza modificações locais apenas dentro dos limites definidos abaixo. Não usar reset/clean destrutivo, sobrescrever mudanças locais nem restaurar trabalho alheio. O Gabriel decide quando publicar e integrar.

### 0.1 Objetivos de produto

1. Fazer todos os minérios, ligas, componentes, módulos, máquinas e objetivos relevantes durante a campanha e até o endgame.
2. Garantir que exploração terrestre, oceânica, lunar, planetária e do End tenha recompensa importante e não imponha viagens repetitivas sem propósito.
3. Refinar as receitas OP, economia e combate de forma seletiva, sem grind artificial, softlocks ou anular itens poderosos.
4. Ensinar o novo conteúdo por meio de quests práticas e integração com a campanha existente.
5. Validar o comportamento dos equipamentos modulares e inquebráveis, automação, saves, times e multiplayer.
6. Preparar integração segura com a 0.9.1 sem interferir no Claude do Cauê.
7. Aprovar a direção visual das armaduras V2 e preservar a identidade do Ascension Core; corrigir somente defeitos concretos e lacunas de arte restantes, não redesenhar tudo novamente.

## 1. Baseline, evidências e lacunas atuais

### 1.1 Referências verificadas no GitHub em 01/01/2027 (não presumir que permaneceram atuais)

| Ref | Estado observado |
|---|---|
| main | 7b7886a; na consulta, apontava para o mesmo commit de integracao/atualizacao-0.9.1. Isso não significa que a 0.9.1 esteja aprovada, publicada ou que Cauê tenha terminado todas suas branches. |
| fase20-integration | ee7d32e, 20 commits próprios e 68 atrás da main na comparação anterior; base comum c135a3a. Módulo remoto identificado como 0.20.0-dev. |
| fase20-core, fase20-materials, fase20-minerals, fase20-equipment, fase20-machines, fase20-progression, fase20-quests | Ancestrais de fase20-integration, confirmado por comparação de refs. Não mesclar todas de novo. |
| fase20-quality-review | FASE20_RESUMO.md informa 0905644 (0.20.3-dev); branch e commit não foram encontrados no GitHub na última consulta. Procurar no checkout local. Não concluir que morreram ou não existem. |
| 0.9.1 / branches do Cauê | Consultar referências e alterações atuais, não fixar o estado de testes históricos como definitivo. |

A auditoria remota anterior encontrou ausência de interseção de caminhos com o diff disponível da main (limitado a 300 arquivos), mas isso não assegura ausência de conflitos. A versão V3 local não pôde ser inspecionada pelo ChatGPT. O Codex deve usar a **implementação local mais recente**, não a V1 remota como fonte de verdade. Se a V3 estiver apenas em outra worktree/branch local, localize-a sem substituir ou descartar mudanças. Não é obrigatório fazer push para começar a fase.

### 1.2 Conteúdo indicado no FASE20_RESUMO.md (confirmar no checkout real)

- Sete minérios naturais, fontes em dimensões específicas e prospecção.
- Funções de 12 ligas, incluindo equivalentes de mods existentes; refinados, blocos, amostras catalíticas e componentes.
- 206 registros com modelo de inventário; 238 rotas próprias (152 bancada, 9 Create, 77 industriais); os números são baseline relatado, não quota ou garantia atual.
- 40 ferramentas clássicas, 36 peças de armadura (nove sets), quatro ferramentas energizadas especiais, seis acessórios.
- Refinaria (17 processos), Montadora (26), Fabricador (34), Modification Station, peças estruturais, GUI, JEI, automação e animações.
- 31 módulos/variantes, modos e melhorias, gestão de FE e persistência.
- Ascension Star com oito domínios, insígnias e objetivo de endgame.
- 77 quests novas em cinco capítulos de overlay: 23 expedições, 17 metalurgia, 11 domínios, 15 oficina, 11 equipamento modular.
- 11 overrides de receitas externas e rota alternativa para Infinity; EMC zero/Replication e recompensas opcionais em Wither e Ignis.
- Testes locais relatados de 80 equipamentos, módulos, claims, reinício, geração e logística Mekanism. Não equivalem a validação survival integral nem a duas contas autenticadas.

### 1.3 Lacunas identificadas

| Tema | Estado a verificar / objetivo de fechamento |
|---|---|
| Arte V3 | Redesign solicitado e relatado; revisar catálogo final com o Gabriel. Preservar armaduras V2, acessórios e modelos aprovados; corrigir apenas defeitos reais. |
| Indestrutibilidade | Confirmar comportamento natural de Astral e Ascension, autorreparo de Interplanetary/Void, módulo tardio aplicável aos sets anteriores, estado sem FE e desgaste ao remover módulo. |
| Módulos | Confirmar os 31 módulos/variantes reais, capacidades por peça, compatibilidade de tiers, custos, exclusividade, efeitos, segurança e limites. |
| Exploração | Geração natural testada na revisão inicial; ainda falta viagem real, rendimento/raridade, retorno, adequação à navegação e sobrevivência com a base consolidada. |
| Indústria | Confirmar receitas e uso de todos os itens, automação externa Create/AE2 e outras redes além de Mekanism, persistência e sem duplicação. |
| Questbook | Revisar didática e integração com eras atuais; evitar conflito com capítulos e IDs do Cauê. |
| Economia e receitas OP | Ampliar seletivamente, investigar rotas alternativas que bypassam a progressão, ajustar EMC/replicação/agricultura/mineração automatizada. |
| Bosses | Recompensas opcionais já previstas; balanceamento de vida/dano não executado de forma ampla por falta de evidência de combate. |
| Star / pós-Star | Conferir custo real da primeira Star e das seguintes; melhorar objetivo final e recompensas tardias. |
| Release | Reconciliar 0.9.1, saves e multiplayer, comparar desempenho, instruções de rollback. Nada de publicação automática. |

## 2. CONTRATO DE NÃO INTERFERÊNCIA — obrigatório

Cauê e seu Claude continuam responsáveis por estruturas/terreno, cidades, hospital, laboratório, subúrbio, bunker, usina, geração/colisões/acesso, máquinas e loot de salas/barris, otimização/JEI/RAM, menu/interface/mapa/shaders, integração da 0.9.1, servidor/multiplayer e regressões de mundos antigos. Há trabalho paralelo e possível dependência semântica mesmo em branches distintas. O estado real deve ser consultado antes de cada entrega, não presumido com base em relatórios antigos.

### 2.1 Superfície autorizada de edição

- Trabalhar a partir da branch/worktree local mais atual do **Gabriel** com o Ascension Core, preservando alterações não commitadas. Inspecionar git status, diff, log, worktrees e arquivos não rastreados. Não trocar de branch com alterações locais sem procedimento seguro. Se necessário usar uma worktree de integração descartável e independente, sem commits, sem tocar na worktree do Cauê. Não criar branch remota.
- Editar exclusivamente o módulo próprio ascension-core/ (ou caminho real), os dados/receitas/GUI/assets próprios, phase20-integration/ (ou overlay real já adotado), uma área exclusiva F21 para documentos, propostas, scripts/testes e matrizes. Preferir um subdiretório próprio dentro dessa área se o contrato F20 permitir. Não duplicar namespaces/registries.
- **Não editar** pack/ ativo, KubeJS ou datapacks compartilhados, quests ativas, arquivos de mundo/estruturas/schematics, biomas/dimensões/spacing/geração de construções, loot de estruturas/barris, mapas de coordenadas, mods/configs/manifest/lock oficiais, menu/JourneyMap/shaders, configurações JVM/RAM/rede/Packet Fixer, patches JEI globais, build raiz, distribuição oficial, servidor hospedado, main e arquivos/documents do Cauê.
- Não acrescentar conteúdo aos schematics de player ou estruturas do mundo nesta fase. Novas máquinas próprias, quando justificadas, são montadas pelo jogador. Compartilhar lista de IDs posteriormente sem aplicar integração.
- ID estável, dados persistidos, receitas compatíveis, saves, itens modulares e registros V3 preservados. Legados com conversão/compatibilidade explícita, não remover registros arbitrariamente. Não copiar assets/código de mods terceiros; usar mecânicas e conteúdo próprios e integrações públicas suportadas.
- Caso uma alteração dependa de arquivo compartilhado, criar proposta/diff inativo no overlay exclusivo e registrar caminho, motivo, impacto, pré-condição e responsável. Não aplicar na base ativa, não fazer merge.
- Para consultar GitHub usar leitura; consultar referências locais e remotas conhecidas, sem publicar nada. Não usar credenciais/contas do Cauê.
- Não ativar overlay ou JAR no pack principal, não dar commit de qualquer arquivo, não dar push ou deploy. Trabalhar em perfil de teste descartável, com backup quando houver cópia de save.

### 2.2 Trilha A: trabalho que pode começar agora

Correções de código e balanceamento dos próprios equipamentos, módulos, conteúdo e máquinas; novos usos/receitas internas; preparação de auditoria de receitas externas, EMC e bosses em overlay inativo; quests próprias inativas, catálogo, testes em perfil separado e documentação. Ensaios com base conhecida e leitura comparativa dos arquivos consolidados mais atuais. Não depender de trabalho do Cauê para avançar nesses itens.

### 2.3 Trilha B: ensaio de integração independente

Preparar **cópia de teste** da base atual, após conferir versão e hashes, sobre a qual o JAR+overlay F20/F21 podem ser instalados mediante verificação de conflitos. Não instalar na worktree compartilhada, não alterar arquivos oficiais. Base atualizada apenas quando fornecida/validada; não assumir que a branch 0.9.1 está estável porque aponta para main.

Pode fazer ensaios de integração em cópia claramente descartável sem modificar o Cauê. Caso a base ainda esteja instável, registrar impedimentos encontrados e validar ambiente isolado anterior enquanto aguarda. Não introduzir hacks no Core para compensar bug de outro mod/estrutura sem contrato.

### 2.4 Gate C: integração oficial (não autorizado agora)

Somente depois de Gabriel e Cauê coordenarem a estabilização da 0.9.1, aprovar diferenças de receitas/loot/quests/eras, testar login, saves, mundo/estruturas, desempenho e rollback. Preparar o procedimento e os conflitos concretos; **não ativar, mesclar, promover, publicar ou alterar o servidor por conta própria**. A autorização desta fase não é autorização para efetuar Gate C.

| Área de interseção | Risco | Mitigação |
|---|---|---|
| Loot e equipamentos recuperáveis em estruturas | Acesso antecipado a itens que a F21 pretende dificultar | Auditar IDs/tier/recompensa por leitura; registrar incompatibilidades para Cauê. Não alterar loot dele. |
| Estruturas e minérios | Veios podem interferir com blocos do terreno em chunks novos | Comparar isoladamente com a base final; não editar placements, dimensões ou NBT do Cauê. |
| FTB Quests e eras | IDs duplicados, tarefas renomeadas, ordem diferente | Conferir grafo/IDs/certificação na base real e preparar capítulos exclusivos inativos. |
| Máquinas e automação | Blocos movidos por veículos, inventários persistentes, duplicação | Testar Core e capacidades próprias; não reescrever Sable/Create/veículos. |
| Mods de performance/interface/JEI | Custo de novos registros, menus e rede | Medir efeito incremental; melhorias estritamente no código próprio; sem ajustes globais. |
| Multiplayer e mundo antigo | Login, timeout, sync, migração, perda de dados | Dois clientes autenticados somente com autorização/ambiente de teste, sem manipular servidor real; procedimentos e regressões documentados. |

## 3. Fechamento do Ascension Core V3

### 3.1 Inventário rápido e critérios

Comparar código/registry efetivo com a especificação V3 e o relatório. Atualizar uma matriz de cobertura por família: ID, arte/modelo, receita, origem, família/set, atributos, efeito natural, módulos aceitos, capacidade, durabilidade/FE, ciclo de obtenção, uso e estado de teste. Não repetir auditoria anterior que já tenha evidência válida do mesmo commit. Conferir mudanças desde ela.

- 40 ferramentas clássicas, 36 peças de armadura, quatro energizadas, acessórios e especiais existentes. Não criar coleções duplicadas.
- Manter modelos vestidos aprovados e identidade visual, conferir inventário e estação. Correções de textura/formato restantes devem ser individualizadas e focadas em legibilidade, não redesenho por rotina. Se o Gabriel ainda não tiver avaliado a arte V3, entregar catálogo de aceitação e não assumir aprovação.
- Registros próprios e receitas com nomes PT-BR/en-US coerentes, JEI exibindo usos reais. Inventariar itens sem finalidade ou inacessíveis sem creative; corrigir cadeia própria e rotular dependência de overlay.
- Confirmar que o mod sozinho é testável, mas a campanha survival precisa do overlay de geração/certificação. Guia deixa claro JAR-only versus JAR+integração.

### 3.2 Modularidade e indestrutibilidade

Verificar e fechar os requisitos de FASE_20_REFINAMENTO_V3.md. Conferir classes/componentes de dados, capacidades, composição de atributos e dados por ItemStack. Não recriar a estação nem os módulos se a V3 já os implementou.

| Linha | Comportamento de durabilidade desejado | Pontos de capacidade total de referência |
|---|---|---:|
| Ascendium | Durabilidade alta | 4 (ao menos 1 por peça) |
| Abyssal | Durabilidade alta | 4 |
| Lunar | Durabilidade alta | 4 |
| Solar | Durabilidade muito alta | 5 |
| Cryogenic | Durabilidade muito alta | 5 |
| Interplanetary | Autorreparo energético | 6 |
| Void | Autorreparo energético | 7 |
| Astral | Inquebrável de fábrica | 8 |
| Ascension | Inquebrável de fábrica | 12 |

Os totais são valores de design V3; verificar implementação e calibrar com gameplay. Pontos por peça, não pool invisível. Módulo de indestrutibilidade tardio deve tornar equipamentos anteriores inquebráveis mesmo com FE zerada, ocupando apenas 1 ponto, sem tornar o jogador invulnerável. Astral/Ascension não precisam pagar por módulo redundante. Autorreparo usa FE real; módulos ativos como voo, escudo, cura e mobilidade precisam de energia/limites. Remover indestrutibilidade deve recuperar desgaste anterior ou regra de migração segura.

- Garantir instalar, retirar, alternar, carregar, evoluir e transferir módulos sem perda de item, duplicação ou alteração indevida de encantamentos. Compatibilidade por slot/tipo e tier, grupos incompatíveis, teto de stacking entre peças e Curios/Apotheosis.
- Testar proteção ambiental real nos sistemas espaciais e vanilla. Não tratar resistência vanilla ao fogo como proteção garantida de Vênus, nem fôlego como oxigênio na Lua. Se integração não suportar pneumática/temperatura/atmosfera, declarar e preservar rota nativa de Ad Astra.
- Testar escudo e dano residual, cura e cooldown, fome/consumo real de alimento, voo energizado (desligar quando sem FE, ao remover armadura ou em área proibida), mobilidade dimensional sem burlar gates/dimensões/claims, consumo de FE e reserva. Não deixar efeito persistente após morte/rejoin/troca de dimensão.
- Checar módulos de ferramentas: Fortune e Silk Touch mutuamente exclusivos respeitando encantamentos, fundição incompatível com Silk Touch, coleta sem inventário destruir drops, escavação correta por ferramenta, claims, proteção de containers, harvest tier, custo por bloco legítimo, sem empilhar Ultimine/Apotheosis Radial com 3×3 ou 5×5. Modo avançado só em tiers adequados.
- Comparar especializações e ferramentas base versus Netherite, Silent Gear, Mekanism/MekaSuit, Draconic e Avaritia nos itens reais do pack. O set final é forte e premiável, mas especializações anteriores continuam relevantes.
- Confirmar a Station consegue fabricar/configurar tudo conforme receitas e energia efetivas e que a primeira estação é útil antes do espaço. Aprimorar feedback e tooltips onde houver dúvida. Não inventar novo modelo se estética aprovada.

## 4. Exploração, raridade, obtenção e automação

A proposta central é que o jogador explore porque precisa de material, aprende algo e descobre conteúdo — não porque deve caçar um único veio por dezenas de horas.

| Minério | Destino de referência confirmado na F20 inicial | Era |
|---|---|---|
| Ascendium | Deepslate do Overworld | V |
| Abyssium | Sob quatro biomas oceânicos profundos | VI |
| Lunarium | Lua de Ad Astra e Lua física de Rocketnautics | VII |
| Solarite | Vênus | VIII |
| Cryonite | Glacio | VIII |
| Voidium | Ilhas exteriores do End | IX |
| Astralium | Fobos | IX |

Fobos é alternativa intencional à geração de asteroides em runtime. Não introduzir novo cinturão, terreno, dimensões ou asteroides nesta fase. Documentar ideia de mineração espacial real para futura expansão coordenada, sem bloquear agora.

### 4.1 Campanha survival guiada

Preparar uma rota jogável e uma checklist que Gabriel possa seguir em solo e coop. Evitar chamar teleporte administrativo ou /give de teste survival; usar comandos em QA técnico somente, com indicação explícita. Cada expedição deve compreender acesso por meios normais, proteção/traje/oxigênio, fonte, prospecção, ferramenta adequada, coleta, retorno, certificação e primeira produção.

- Mundo normal: o primeiro minério exótico deve ser raro mas encontrável pela sonda. Conferir mineração, estoque, acesso à primeira refinaria e alternativas.
- Oceanos: expedição com navegação/veículos/submarinos e recursos aquáticos já disponíveis, sem exigir Abyssium para construir o primeiro submarino ou sobreviver. Checar dificuldade para achar leito oceânico correto, nado/mineração e retorno. Cidades/ruínas aquáticas são trabalho de Cauê; não editar.
- Lua: primeiro foguete/traje deve estar disponível sem Lunarium; testar rota de acesso em base real e uso da proteção nativa. Verificar Lunar/Ad Astra e alternativa física somente se viáveis na base.
- Vênus e Glacio: combustível, traje, tier de viagem, proteção e obtenção independente de recurso do destino. Investigar se exigir ambos gera rota natural ou gargalo repetitivo.
- End: acesso às ilhas exteriores, Voidium, volta, sem bloquear primeiro Dragão.
- Fobos: confirmar rota de viagem válida, retorno, recursos/oxigênio e disponibilidade de Astralium; não exigir minério de Era IX para acessar o próprio destino. Certificação limita refino, não precisa impedir coleta precoce quando coerente.
- Sonda: descrição clara de direção, profundidade e alcance; sem gerar/forçar chunks ou revelar dimensões inacessíveis. Não criar novo mapa global.

### 4.2 Medir dificuldade sem transformar em experimento interminável

Usar evidências anteriores de geração natural (974 chunks amostrados no relatório inicial) como baseline, não como prova de raridade por hora. Fazer amostra representativa de chunks, rotas e tempos de uma expedição por ambiente quando possível, evitando repetir geração enorme. Em jogo real, coletar o suficiente para primeira aplicação/peça de equipamento após esforço razoável; não impor uma contagem fixa universal. Ajustar apenas dados de **minério próprio** no overlay inativo e justificar mudanças, sem editar terreno/estruturas ou aplicar retrogen.

- Propor fontes/raridades que não dependam de um único RNG sem alternativa. Não usar loot de construções de Cauê para compensar problema.
- Fazer medidas de rendimento, consumo, tempo, riscos e viabilidade de primeira peça/automação; distinguir velocidade com ferramenta normal, Fortune e automação.
- Após primeira certificação, permitir produção escalável utilizando a refinaria/fabricador ou rotas existentes. Verificar se requer suprimentos, energia, catalisador, quantidade e a era correta. Não permitir EMC ou automação criar recurso infinito antes de descobrir a rota.
- Certificação: conferir custo, primeira prova física, era, persistência por equipe, reemissão e reset; lembrar que amostra física pode ser compartilhada entre equipes por design. Revisar possibilidade de bypass em solo/co-op por comércio, automação e transferência. Não proibir presentear amigos sem motivo; se houver exploração de gate, corrigir no overlay e documentar a regra.

## 5. Economia, materiais e cadeias industriais

### 5.1 Cada material precisa ter propósito

Revisar todos os registros de F20/V3: minério, bruto, amostra, refinado, blocos, liga, billet, componentes, domínios, insígnia, Star, módulos, acessórios, máquinas. Para cada ID, identificar receita de obtenção e usos reais com dependências e consumidores, tecnologia/era, alternativas/custo, automação e status. Separar uso ativo no JAR de uso no overlay. Um bloco reversível não conta como uso industrial fora da própria forma. Evitar material sem aplicação, componentes decorativos anunciados como funcionalidade e cadeias circulares.

- Ascendium: primeira indústria exótica, ferramentas, velocidade/controle.
- Abyssium: exploração submarina, vedação/containment, módulos aquáticos, domínio industrial.
- Lunarium: especialização espacial, amortecimento/oxigênio com compatibilidade real, orbital.
- Solarite: energia/propulsão/temperatura, fundição automática, reatores de alto tier quando integrado.
- Cryonite: refrigeração, computação/energia, isolamento e eficiência.
- Voidium: mobilidade/estabilização, catalisadores dimensionais e armazenamento.
- Astralium: engenharia cósmica, indestrutibilidade, escudo, equipamentos e síntese avançada.
- Ligas compostas (Interplanetary, Quantum, Ascension) combinam ramos em vez de repetir materiais sem necessidade. Reutilizar ligas iniciais equivalentes quando presentes.

Meta de equilíbrio: recursos de cada rota permanecem relevantes para upgrades e Star. Automatizar produção após descoberta. Não exigir todos os mods da lista nem milhares de itens repetidos. Aproveitar alternativas reais de tech ou magia, sem obrigar GregTech/petróleo ou introduzir novo mod. Se item próprio não possuir uso, criar uso real ou registrar plano de compatibilidade/legado; não remover IDs sem migração.

### 5.2 Máquinas existentes e logística

| Sistema | Tarefa |
|---|---|
| Refinaria de Materiais Exóticos | Validar entradas, catalisador reutilizável, duas saídas/subproduto, recuperação térmica e consumo; garantir refino inicial alcançável. |
| Montadora de Precisão | Componentes e módulos de níveis iniciais/médios; lote duplo e cabeçote extra com custo/saída corretos. |
| Ascension Fabricator | Domínios, ligas finais, Star, módulos IV/V e produção renovável pós-descoberta; energia por ciclo, persistência e custos proporcionais. |
| Modification Station | Instalar/retirar/evoluir/configurar módulos, FE, capacidade, feedback e persistência sem duplicação. |

- Confirmar funcionamento real de formação/orientação, guias de montagem, portas e I/O, FE, progressão, módulos de eficiência, processamento paralelo, subprodutos, redstone, inventário cheio, interrupção e reinício. Não redesenhar as máquinas V2/V3 que já funcionam.
- Automatizar rotas representativas com Mekanism, Create, AE2 e outras redes quando instaladas e suportadas (por exemplo Refined Storage, MI, Oritech, Industrial Foregoing, Powah, Productive Metalworks). Testar interfaces/capacidades reais, preservando receitas e configurações nativas. Não prometer integração específica sem executar.
- Ensaiar uma pequena cadeia real: minério → amostra/certificação → refinaria → liga → montadora → módulo → station → equipamento; e uma cadeia automatizada de domínios → Star. Confirmar crafting externo, item/energia e sem loops que gerem valor.
- Movimentação por Sable/Create/caixa do Mekanism: respeitar restrições já implementadas, impedir duplicação de bloco e inventário, não modificar veículos do Cauê.
- Animações/sons e GUI devem representar operação real. Corrigir problemas concretos de legibilidade/estado. Nunca rodar scanner global por tick nem efeitos contínuos custosos.

Máquinas adicionais (fundição avançada, câmara criogênica, reator experimental, acelerador, sintetizador arcano) continuam **opcionais**. Só propor/implementar uma quando uma lacuna industrial existir, não duplicar tecnologia do pack, não aumentar catálogo de blocos sem função. Priorizar balanceamento e integração.

## 6. Receitas OP e progressão entre mods — estilo ATM, identidade própria

### 6.1 Baseline já criado

A F20 possui overrides inativos para Atomic Disassembler, Digital Miner, quatro peças MekaSuit, Meka-Tool, Nitro Crystal, componente 256M do MEGA Cells, Draconic Staff e Chaotic Bow, mais rota alternativa de Infinity Ingots. Verificar IDs, serializers, tags, recipe graph, custo líquido e preservação de características nativas (energia, data components, tiers, upgrade de item) na base atual. Não destruir funções, nem substituir receita de um item necessário à aquisição do minério que passa a exigir.

**A tarefa não é tornar todos os crafts difíceis.** Selecionar somente itens OP, atalhos desproporcionais e tecnologias-chave cujo acesso pode melhorar a campanha. Não nerfar máquinas básicas, primeiro foguete/traje, claim/Ultimine, decoração, storage inicial, primeiros veículos, exploração básica ou utilidade de mods.

### 6.2 Auditoria de candidatos

Criar matriz de receitas externas por mod/item real com: ID/serializer, era original/pretendida, função, custo atual, dependência com Eras/Chapters, material proposto, receita alternativa, fontes paralelas (loot, quests, comércio, recycling, conversion), impacto de solo/co-op, decisão e teste. Avaliar amostra ampla de candidatos (por exemplo 40–100 IDs de late-game, sem quota de mudanças). Implementar somente overrides que passem na análise e no ambiente descartável; manter no overlay inativo.

| Grupo de tecnologia | Possíveis alvos após verificar presença | Intenção |
|---|---|---|
| Mekanism | MekaSuit e Meka-Tool existentes, upgrades realmente poderosos, armazenamento/energia extremos, produção avançada de matéria | Interplanetary/Astral/Quantum conforme vantagem; não cortar infraestrutura necessária à própria liga. |
| Draconic Evolution | Wyvern/Draconic/Chaotic avançados e fusão, staff/arco, armazenamento energético extremo | Progressão de alto tier com Lunasteel/Interplanetary/Astral/Quantum; não exigir Chaos antes do primeiro Chaos Guardian. |
| Powah / energia | Nitro, fontes e baterias top-tier se registradas | Solar/Cryogenic/Quantum, preservar fontes de geração iniciais. |
| AE2 / MEGA Cells / Refined Storage | As maiores células, níveis extremos de crafting e armazenamento, não bloquear terminal/rede básica | Quantum/Cryogenic, conferir reuso e caminhos OR. |
| Industrial Foregoing / QuarryPlus / RFTools / demais mineradores | Laser/mineradores de escala extrema, quarries avançadas, multiplicadores e módulos ignorando requisitos | Acesso após descoberta e era apropriada, sem banir automação base. |
| Oritech / MI / IE / Productive Metalworks | Processos de topo, se realmente desproporcionais; rotas alternativas de metalurgia | Materiais próprios como integração, não transformar cada máquina em grind. |
| Just Dire Things / Silent Gear / Apotheosis / demais equipamentos | Tiers/afixos/upgrades avançados, aceleração temporal se existir, mineração radial e stacking extremos | Limitar bypass de tier, cooldown e abusos, preservar sistemas interessantes. |
| Avaritia e itens criativos | Infinity, componentes extremos e criativos específicos se houver rota válida | Ascension Alloy/Star ou domínio final para acesso após campanha, preservar rota legítima e evitar receitas circulares. |
| Magia (mods realmente instalados) | Itens de alto impacto ou catalisadores de topo, somente quando trazer conexão real | Void/Astral/Arcane Domain como rota alternativa ou contribuição ao endgame. |

Não inventar registro/versão/API nem instalar mods para cumprir tabela. A existência de uma ideia de integração não confirma suporte. Não alterar todos os alvos por tabela. Preferir poucas mudanças importantes, moderadas e ensinadas pela campanha.

### 6.3 Critérios de implementação

- Preservar serializers originais e IDs quando correto; testar carregamento, JEI e fabricação efetiva em cópia. Se receita for substituída, garantir que alternativas de produção/loot não invalidem a intenção. Não remover itens do pack.
- Não exigir materiais da era futura para acesso ao próprio destino ou máquina de produção desses materiais; checar grafo acíclico incluindo condições de estágios, fontes paralelas e primeira construção.
- Usar materiais em quantidades que façam diferença sem multiplicar centenas de crafts irrelevantes. Interplanetary não deve estar em todo craft. Dificuldade vem de cadeia produtiva, exploração, setup e automação.
- Rotas OR de indústria/magia onde razoável; manter caminhos nativos importantes. Não exigir cada jogador fazer todos os mods.
- Critério para item OP: vantagem sobre alternativas, velocidade/escala, energia, facilidade de aquisição e impacto na campanha. Se um item atravessa era ou torna outra cadeia irrelevante, ajustar acesso/custo de modo seletivo, não inutilizar.
- Toda alteração de terceiro em patch/overlay F20/F21 separado, nunca arquivos ativos do Cauê. Registrar pontos que precisam de reconciliação com máquinas/loot de salas, recompensas/quests e versões reais.

## 7. EMC, Replication e atalhos de economia

O ProjectE é uma mecânica desejada; manter divertido para recursos comuns e conveniência, evitando que mate toda a progressão. O sistema relatado atribui EMC zero aos 206 registros do Core e 12 resultados externos. Confirmar lista real após atualizações e se patcher/tagger inclui módulos, amostras, Star, upgrades, componentes e formas de armazenamento.

### 7.1 Investigar rotas de bypass

- ProjectE: atribuição direta e automática de EMC, transmutação, compactação, alchemical bags/chests, EMC gerado por conversão. Não eliminar EMC de todo o jogo. Diferenciar recursos comuns, componentes críticos e criativos.
- Replication: tags de cálculo/scan/desintegração, padrões anteriores em save existente, item com dados modulares, duplicação de módulos e energia.
- Mystical Agriculture (se presente), abelhas/produção renovável, Resourceful mods, quarries/laser drills/Digital Miner, mineradores por dimensão: garantir que não descubram/certifiquem material sem requisitos. Permitir automação legítima posterior.
- Hostile Neural Networks e farms de mobs: diferenciar loots normais de recompensas especiais de combate, impedir exploração de fragmentos especiais por simulador se esse for o design.
- Crafting/uncrafting, fundição, blocos de armazenamento, compressão, reciclagem, conversão entre tags e variantes, receitas cruzadas de Create e de máquinas nativas: verificar balanço de matéria/energia.
- Trading, loot de estruturas, máquinas recuperadas e recompensas FTB: somente leitura e registro de bypass para Cauê, sem editar fontes dele.
- Encantamentos, stack data, Mending, upgrade/removal de módulos, capacitores e energia negativa: impedir duplicação/valor infinito no Core próprio.

Criar/atualizar matriz ECONOMY_AUDIT_F21.md com antes/depois e prioridade. Corrigir implicações próprias; patches externos apenas inativos. Não classificar produção industrial renovável legítima como exploit só porque alcança alta escala depois de esforço e consumo.

## 8. Bosses e combate — ajustar existentes, sem novos mobs

Não criar boss, variante de boss, IA ou nova arena. O requisito é melhorar a dificuldade de encounters existentes que estejam desproporcionais ao equipamento de Ascension, sem transformar a aventura em sponge de HP.

### 8.1 Diagnóstico

Avaliar em jogo/teste representativo equipamentos disponíveis nas eras relevantes, incluindo combinações de armadura modular, escudo, cura, voo, atributos de Apotheosis, magia e armas endgame. Considerar solo e 2 jogadores. Medir de forma simples tempo de encontro, dano recebido, custo/consumo, interação de mecânicas e se o encontro exige estratégia. Se não for possível combater de forma real, deixar proposta, não aplicar buff arbitrário.

| Grupo de bosses (se presente) | Proposta de revisão |
|---|---|
| Wither e Ender Dragon | Preservar relevância das primeiras lutas; evitar bloquear acesso vanilla inicial e farms normais; verificar recompensa de fragmento onde já existe. |
| Cataclysm (Ignis e outros do pack) | Comparar lutas avançadas com gear real da era; possível ajuste moderado de vida/dano/recompensa se estiverem triviais. |
| Draconic Evolution (Chaos Guardian) | Preservar fases, invulnerabilidade condicional, shield/chaos mechanics e acesso; balancear combate final sem tornar impossível. |
| Twilight Forest / Aether / Deep Aether | Respeitar progressão nativa, arenas, gates e sequência; evitar buff em boss inicial por causa de gear cósmico. |
| Mowzie's Mobs / Ice and Fire / demais bosses registrados | Identificar encontros relevantes, comportamento e loot; mudanças somente nas lacunas comprovadas. |

### 8.2 Ajustes possíveis

- Preferir dificuldade por estratégia, interação, preparo, consumo de energia e recompensa; HP/dano apenas moderados e baseados em evidência (ex.: incrementos iniciais de 10–25%, não multiplicadores absurdos; calibrar/reverter conforme luta).
- Não modificar IA, arena, sequência, proteção por fase, imunidade, hitbox ou comportamento crítico de outros mods. Não fazer todo boss matar em um golpe ou exigir armadura final para primeira luta.
- Considerar que gear inquebrável mantém durabilidade, não impede dano. Se escudo/voo/cura tornam trivial, primeiro corrigir custo/limite do módulo próprio antes de inflar todos os bosses.
- Usar mecanismos suportados, configs/dados seletivos em overlay **inativo** para terceiros, não editar arquivos de configuração de Cauê. Sem intervenção no servidor.
- Recompensas: fragmento ancestral de Wither/Ignis como rota opcional arcana, outras contribuições raras se justificadas. Evitar prêmio exclusivo irrepetível, loot de estruturas alterado ou combate obrigatório para toda rota de Star. Ajustar drops sem invalidar progressão, preservando recompensas originais.
- Teste de loot simulado não equivale a luta real. Registrar bosses analisados, modificados, preservados, razões e dependências. Se só houver evidência para dois, não buffar os demais às cegas.

## 9. Ascension Star e expansão do pós-Star

A Star já reúne Domínios Industrial, Energético, Espacial, Quântico, Arcano, Biológico, Dimensional e Computacional, liga final e amostra X. A F20 inicial calculava cerca de 3,43 MFE internos para a rota industrial completa de referência, excluindo infraestrutura e insumos externos; a V3 informa 1.228.800 FE no lote final. Não confundir esses números. Conferir valores reais e custo total do grafo no checkout atual.

### 9.1 Revisar o objetivo final

- Medir/aproximar custo total de primeira Star (recursos, energia, setup produtivo, viagens, domínio de mods, tempo e dificuldade) e Star subsequente com estoque/automação. Usar uma cadeia real ou modelo de receita aritmético com suposições explícitas. Não declarar duração da campanha sem jogar.
- Cada domínio deve justificar seu nome e conexão com sistemas tecnológicos, espaciais, exploração e/ou magia. Evitar receitas artificiais que não ensinem nada ou dependam de um único mod obscuro. Oferecer rotas alternativas reais para magia/indústria e preservar caminhos existentes quando coerentes.
- Garantir captura das sete famílias minerais em ramos sem exigir cada intermediário repetidamente. A Star é um projeto final, não receita que elimina toda a campanha assim que desbloqueada.
- Verificar oito insígnias por Star e consumo pelas quatro peças e ferramentas finais; compatibilidade com as novas cinco ferramentas clássicas, multiferramenta e módulos. Não exigir duas Stars desnecessariamente por duplicação de itens ou insígnias que não bastem para um set previsto. O custo final pode exigir escolha, mas precisa ser explícito e razoável.
- Manter Ascension Core pré-existente separado da Star. Nunca exigir a própria Star para se qualificar à Era X ou fabricar seu primeiro caminho de obtenção.

### 9.2 Conteúdo pós-Star — priorizar qualidade, não quantidade

Propor e implementar **no próprio módulo**, quando útil e com custo real, um pequeno conjunto de recompensas pós-Star. Usar os itens e módulos já existentes primeiro; revisar a necessidade de novos registros. Sugestões autorais:

| Ideia | Implementação desejada |
|---|---|
| Set Ascension definitivo | Equipamentos inquebráveis, modularidade de alto tier, síntese de ramos e módulos configuráveis; manter escudo/voo/energia limitados. |
| Módulos de síntese e eficiência final | Melhorias seletivas e combinações possíveis, sem zerar custo energético ou permitir invulnerabilidade. |
| Multiferramenta final | Modos 1×1/3×3/5×5 quando compatíveis, filtros e capacidade, sem bypass de claims/Ultimine. |
| Expansão de capacidade | Upgrade final limitado por peça/tier, permite aproveitar set antigo sem igualar automaticamente toda capacidade final. Só se não existir equivalente V3. |
| Melhoria da fábrica | Upgrades de lote/eficiência/automação das máquinas próprias, produção de materiais raros pós-descoberta e armazenamento/catalisadores próprios. |
| Recompensas de conquista | Questline final, troféu/avanço, demonstração dos oito domínios e opcionais de automação, sem encher inventário de loot inútil. |
| Criativos selecionados | Candidatos a receitas de item criativo de mods existentes usando Star/Ascension Alloy, somente se registrados, coerentes e com patch inativo. Nunca liberar todos os criativos ou Infinity automaticamente. |

Se um conceito já estiver desenvolvido na V3, validar e melhorar, não duplicar. Não acrescentar novo minério/tier artificial após Ascension só para prolongar grind. Pós-Star deve permitir megaprojetos, liberdade e automação, respeitando experiência do jogador e recursos do servidor. Não prometer expansão infinita.

## 10. Quests e curva pedagógica

As 77 quests de F20/V3 são ponto de partida. O objetivo original do Project Ascension é ensinar mods para quem nunca jogou com eles. Não criar mais quests só por volume. Não alterar a campanha ativa ou capítulos do Cauê; produzir/ajustar exclusivamente capítulos próprios de overlay inativo, com IDs estáveis e pré-dependências reconciliáveis.

### 10.1 Revisar conteúdo e ordem

- Expedições/amostras: explicar a dimensão e o ambiente correto, meios de viagem antes do minério, proteção, prospecção, ferramenta, certificação por equipe e retorno; dicas úteis sem exigir cheat.
- Metalurgia/produção: revelar cadeia progressiva, qual máquina construir primeiro, guia de formação/energia/entrada/saída, ligas, alternativas Create e logística.
- Oficina: explicar como fabricar e usar equipamento, reparo, carga, modos, claims, habilidades/passivos, módulos com páginas curtas.
- Equipamentos modulares: construir estação, fabricar primeiro módulo, compatibilidade/pontos/tier, instalar/retirar/alternar, recarga, proteção ambiental, inquebrável vs autorreparo, mineração, escudo e voo com limites.
- Oito domínios: cada domínio uma conquista didática; alternativas e automação; Star e insígnias.
- Endgame: objetivos opcionais de fábrica, gear final e pós-Star, sem fazer todas as linhas obrigatórias.
- Integrar receitas OP relevantes por instrução própria e referências ao JEI; não duplicar capítulos enormes dos mods nativos. Ligar ao grafo por dependências reais após reconciliação. Evitar refs/IDs inválidos.

### 10.2 Qualidade das quests

Cada quest relevante deve responder: o que é, por que serve, como obter, como usar, como saber que funcionou e qual próximo passo. Texto PT-BR direto, sem burocracia, preferir poucas tarefas práticas e recompensa proporcional, localização conceitual que o jogador possa encontrar sozinho. Dicas de erros comuns: máquina não formada/sem energia/saída cheia, terreno errado, amostra não certificada, equipamento incompatível, FE zerada, módulo conflitante, nave/foguete/tier.

- Usar itens/máquinas reais e tarefas suportadas (verificar IDs e tipos de detecção). Posse de item não prova operação; quando tipo de tarefa permitir, usar crafting/avanço/ação real apropriada e sem modificar dados globais. Caso contrário explicar uso e distinguir objetivo de posse.
- Evitar dependências cíclicas ou capítulos impossíveis por falta de mod, worldgen ou API. Não obrigar item de recompensa para desbloquear a própria quest.
- Recompensas não devem pular eras, conceder Star/insígnias/módulos de tier avançado antes da dificuldade planejada ou invalidar exploração. Priorizar recursos pequenos, úteis, alternativas e conhecimento.
- FTB Teams: progresso coerente para solo e coop, reemissão e objetivos de equipe; ninguém fica preso porque colega coletou material. Evitar reescrever todo o livro atual. Auditar colisões com IDs reais do Cauê na base consolidada antes de ativar.

## 11. Integração, saves, multiplayer e orçamento de performance

### 11.1 Preparar integração segura

- Verificar o estado atual da 0.9.1, lock e mods efetivamente instalados. A mesma versão do JAR e overlay precisa estar nos lados cliente/servidor. Identificar perfis (core/visual/fallback) e addons opcionais; não misturar artefatos de teste e release. Guardar hash SHA-256 do JAR/ZIP e snapshot da base, IDs, versões de loader e execução.
- Comparar mudanças F21 com main + branches do Cauê por arquivos e semântica. Checar receitas, loot por sala, recompensas, máquinas recuperáveis, IDs de quests, era efetiva, normalizações de FTB e worldgen. Limite de lista do GitHub não é prova de ausência de interseção. Usar diff local completo quando disponível.
- Build e teste em instância/cópia descartável independente. Overlay não coloca dados em pack oficial; instalador verifica base, hashes, permissões e conflitos, aborta se arquivo divergir inesperadamente. Não instalar mod de sonda no pacote final.
- Preparar **checklist de handoff** para Cauê/Gabriel: quem deve resolver cada divergência, arquivo/ID, como testar, impacto e alternativa. Não editar a área de Cauê para “resolver de uma vez”.

### 11.2 Saves e mundos existentes

- Backup completo de mundo e instância de teste, com FTB Teams/Quests, entidades/itens, energia, máquinas, módulos, configs, datapacks, registries. Guardar base e versão do JAR. Testar em cópia antiga e mundo novo; nenhum retrogen automático.
- Chunks existentes continuam válidos; minérios novos aparecem apenas em chunks novos. Comparar regiões/markers representativos e registrar se estrutura ou bloco mudou; não reexecutar a bateria inteira de geração do Cauê se não afetada, mas testar interseção real em base conjunta com autorização.
- Abrir save F20 V3, confirmar itens antigos, armadura com módulo, carga, desgaste, estação, progresso e inventário de máquina, claims, certificação/quests, persistência após restart; no mundo novo verificar primeiros passos de campanha. Não abrir save modificado sem JAR/registries correspondentes. Rollback restaura backup completo, não só remove o JAR.
- Comparar com baseline sem Core/F21 quando aplicável. Capturar warnings novos atribuíveis ao Core e corrigir causas próprias.

### 11.3 Multiplayer

Fase 20 inicial testou jogadores simulados; isso não substitui dois clientes autenticados reais. Preparar roteiro para dois jogadores em cópia privada ou servidor de teste autorizado, sem tocar no servidor de produção, para Gabriel/Cauê executarem quando disponível.

1. Entrar, gerar região, acessar questbook, criar/entrar em equipe e claims, sair e reentrar.
2. Coop em primeira certificação/reemissão, compartilhamento de minério/amostra, montagem e automação. Certificar que outra equipe não herda descoberta por erro.
3. Instalação/remoção de módulos, energia, escudo, voo, mineração e claims com dois jogadores; conflito de interação/shift-click/rejoin e persistência.
4. Viagem e retorno de dimensão com equipe, rejoin após desconexão, inventário e player data corretos.
5. Fábrica ativa em chunks permitidos, parada/reinício, sem entidades ou duplicação. Simular saída cheia, falta de energia e chunk unload.
6. Conferir login e erro de terreno/timeout/packet no ambiente de teste. Se persistir problema de rede da 0.9.1, documentar logs para Cauê, não editar Packet Fixer/configs de rede ou atribuir causa sem evidência.

Não inventar duas contas, usar credenciais de terceiros ou simular e chamar de teste autenticado. Se dois clientes não estiverem disponíveis, entregar roteiro executável e status pendente. Validação real de release precisa de participação do Gabriel/Cauê.

### 11.4 Desempenho proporcional

O pack é grande e já teve consumo de memória e dificuldade de login. Não adicionar centenas de itens apenas por volume. Comparar mesmo cenário/perfil/seed razoável com/sem Core V3/F21 em cópia, separando cliente e dedicado: boot, JEI, pico e estável de RAM, FPS local, TPS/MSPT sob máquinas/coop, GC/pausas e tempo de entrada. Reportar contexto de hardware, número de jogadores, heap, render/simulation distance, duração e incerteza. Não confundir uma execução isolada com benchmark definitivo.

- Priorizar otimização do código próprio: cache por mudança, sem scan global por tick, limite de mineração em área, capacidade/menus com sync pequeno, modelos/partículas/efeitos leves, evitar force-load de chunks, evitar jobs duplicados. Receitas/catálogo grande com custo medido.
- Comparar impacto incremental de módulos/efeitos e multiblocos. Não sair alterando JVM, JEI global, configs de render, RAM, lock ou patches do Cauê. Se regressão for própria, corrigi-la; se depender da base, documentar.
- Não testar todas as combinações possíveis; cobrir riscos representativos e regressões críticas. Não desperdiçar cotas executando dezenas de boots idênticos.

## 12. Plano de execução e prioridades

Esta ordem permite trabalhar enquanto o Cauê continua. A fase não exige publicar a V3 antes nem aguardar a conclusão de tudo para avançar no módulo.

| Etapa | Prioridade / trilha | Entrega concreta |
|---|---|---|
| 21.0 Baseline e ownership | P0 / A | Localizar V3 real, registrar versão/commit/diff e limites. Lista curta do que já está pronto e dos bloqueios atuais. |
| 21.1 Core e modularidade | P0 / A | Fechar lacunas reais de indestrutibilidade, módulos, ferramentas, energia, proteção, persistência; preservar arte aprovada. |
| 21.2 Exploração e materiais | P0 / A+B | Rota survival, geração/raridade, certificação, fontes, automação, matriz de usos; ajustes próprios/inativos. |
| 21.3 Economia e receitas OP | P0 / A | Matriz de candidatos, ajustes seletivos e proteção de EMC/Replication/bypasses no overlay; testar dependências e custo. |
| 21.4 Indústria e combate | P1 / A+B | Automação e logística real, máquinas, usos, análise de bosses, ajustes próprios ou proposta de terceiros inativa. |
| 21.5 Star e pós-Star | P1 / A | Custo e grafo, recompensas finais e melhorias úteis; sem novo minério ou itens criativos indiscriminados. |
| 21.6 Quests didáticas | P1 / A | Capítulos próprios, rotas e explicações, IDs reais e dependências, sem tocar livro ativo. |
| 21.7 Ensaio de base conjunta | P0 de release / B | Cópias, compatibilidade, recipes/loot/quests, mundo novo/antigo, desempenho, rollback e multiplayer conforme disponibilidade. |
| 21.8 Handoff e gate oficial | P0 de release / C (bloqueado) | Relatório, JAR/ZIP, checklist, pendências concretas e pedido de coordenação. Não integrar de fato sem autorização posterior. |

P0 são requisitos de conclusão integral na área própria; P1 melhorias úteis e execução proporcional, não preencher lista às cegas. Se faltar ambiente/API ou aprovação de integração, complete o que é possível em Trilha A e marque a parte B/C pendente com razões e instruções executáveis. Não parar por uma área bloqueada, não fingir “100% pronto”.

### 12.1 Critérios de aceite mínimos

- Build do módulo e registro/receitas/assets sem erro próprio relevante. Cliente/dedicado isolados iniciam quando disponíveis.
- Estado real V3 preservado; arte das nove armaduras sem redesign; melhorias próprias de funcionalidade reais, não placeholders.
- Cadeia de obtenção/refino/módulo/Star verificável, sem ciclos conhecidos, usos próprios relevantes; fonte/viagem e automação documentadas e testadas quando possível.
- Indestrutibilidade, FE, autorreparo, escudo/voo/proteções, compatibilidade por peça, mineração e estação verificados por grupos; persistência dos equipamentos e máquinas.
- Overrides de terceiros somente no overlay, cada um com motivo, era, custo, serializer e teste; nenhuma mudança de loot/quest/config ativa. Bypasses de EMC e Replication auditados.
- Quests ensinam os sistemas e respeitam IDs/gates, recompensas proporcionais. Bosses ajustados apenas com justificativa, sem novos bosses e sem travar primeira progressão.
- JAR/ZIP e documentação atualizados, perfil de teste, hashes, rollback, lista de mudanças/exclusões, evidências e limitações.
- Git diff restrito às áreas F20/F21 exclusivas. Nenhum commit, push, merge ou deploy, nenhuma interferência no Claude/Cauê.
- **Integração oficial e release** só considerados prontos após aprovação coordenada, testes de mundo e multiplayer reais na base consolidada. Não contar como aprovados no fim desta tarefa se faltarem dois clientes/viagens/validação compartilhada.

## 13. Entregáveis finais

Manter tudo em área exclusiva da fase, com nomes adaptados à organização real; não alterar documentos globais do Cauê.

- PROGRESS_F21_GPT.md: estado, origem local, tarefas feitas, bloqueios, versão do JAR e próximos passos.
- F21_BALANCING.md: escolhas de atributos, módulos, economia e metas de gameplay; não inventar métricas.
- Matrizes de receitas OP, módulos, usos de materiais, economia/bypasses, bosses, Star e quests (atualizar/reutilizar as matrizes F20 existentes quando preferível, sem duplicação).
- F21_INTEGRATION_HANDOFF.md: base/head, caminhos/IDs de conflito, proprietário, teste necessário, proposta, sequência de instalação/rollback e gate de aprovação.
- F21_PLAYTEST.md: roteiro survival completo, roteiro coop e casos de saves/performance; evidências reais com status.
- JAR próprio e ZIP/overlay inativo verificáveis, hashes, changelog, instruções de instalação em cópia descartável. Não publicar/distribuir sem Gabriel.
- Catálogo visual apenas do que mudou e confirmação de preservação de design, não gerar repetidamente páginas enormes de estética já aprovada.
- Resumo final enxuto: o que foi implementado e validado; o que já existia; o que ainda está pendente; decisões de balanceamento; quais tarefas precisam de Cauê; arquivos modificados e garantia verificável de isolamento.

**Definição de pronto:** o Ascension Core permanece autoral, o jogador aprende e progride através de exploração e máquinas, cada material vale a pena, equipamentos OP são conquistáveis sem grind insano, Star tem significado, a economia não invalida as eras, a integração pode ser ensaiada com segurança e tudo que for de Cauê permanece intocado. A fase não termina com promessas de testes, mas também não deve fingir release aprovado quando depende da participação dos dois jogadores e da 0.9.1.

