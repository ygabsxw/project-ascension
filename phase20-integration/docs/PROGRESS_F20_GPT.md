# Execução da Fase 20

Base inicial c135a3a, origem atualizada. A integração da 0.9.1 em c92c23f estava 64 commits à frente da main. Trabalho local autorizado pelo pedido da fase. Contrato em FASE20_CONTRACT.md.

* Conferidos lock e 339 hashes de servidor. Perfil de ensaio independente em dist/f20/server, NeoForge 21.1.269, Minecraft 1.21.1, Java 21. Build local contra bibliotecas remapeadas pelo instalador.
* Não promover à main sem a consolidação externa e os testes conjuntos.

## Integração interna

* 1cdb2f5 compila o núcleo. 299b105 reúne catálogo e custos. 3415451 implementa máquinas. 97a3cc6 e ef8891b ligam prospecção, loot e geração. 0d79204 e aadb729 trazem certificação e economia. 0773268 gera 66 quests. dc69a70 e 0183eb7 integram os equipamentos. ee33466 fornece um mod de teste opt-in.
* Base sem Core iniciou no dedicado com 1.336 quests. A cópia reabriu com o primeiro JAR e preservou o marcador em 0 160 0. O ensaio natural em chunks novos detectou todos os minérios nas dimensões alvo. Um lote de Ascêndio foi salvo com 50 de 100 ticks e zero FE.
* O revisor identificou risco de duplicação na montagem pelo Sable. Os controladores entram na tag de remoção silenciosa. A investigação da caixa do Mekanism mostrou que a caixa já suprime drops durante a captura. Mesmo assim, controladores fixos não aceitam movimentação nessa caixa.
* A validação do JAR integrado passou em 43 processos industriais e 1.402 quests carregadas. Os ensaios com equipes simuladas passaram no dedicado e após a reabertura. Artefatos de QA e logs locais em dist/f20/. Não usar o mod local-test-only em uma distribuição.

## Histórico da integração 0.20.0-dev

* 403ca2a protege a remoção pelo Sable. 0a5c532 alinha o guia de ligas e o anel. 1d6bd7d substitui a enumeração incompleta do Replication por tags geradas. 8509724 verifica tarefas no FTB, equipes e drops. O JAR final é o mesmo no dedicado e no Quick Play. Ver VALIDATION.md para limites e FASE20_INTEGRATION.md para instalar a cópia.
* As branches fase20-core, fase20-materials, fase20-minerals, fase20-machines, fase20-equipment, fase20-progression e fase20-quests foram incorporadas em fase20-integration local. A especificação não rastreada permaneceu fora dos commits. O ZIP próprio, o JAR, a galeria, o lock incremental e os hashes ficam em dist/f20/artifacts.
* A 0.9.1 continua separada da main. Próximos passos são conferir a base efetivamente consolidada, revisar os conflitos semânticos descritos em VALIDATION.md e testar com dois clientes autenticados. Ainda faltam viagens survival, inspeção gráfica das telas e trajes, ensaio com logística de mods externos e regressões de construções e desempenho da base conjunta. Não há autorização de publicação ou deploy.
* b015409 prepara o pacote local. O servidor frio com o delta, sem a sonda, criou um novo mundo, carregou 76.245 receitas e salvou normalmente. O plugin JEI iniciou no cliente e as duas categorias foram registradas. O hash do JAR nos ambientes de teste foi 754c164a7063ee1e741e24e03b3dc390633ea1dcbd0717336891b363dfc28f03.

## Revisão qualitativa em fase20-quality-review

Partida em ee7d32e de fase20-integration. As linhas anteriores já estavam integradas ali. 0.9.1 de Cauê em 7b7886a fica separada. Os dois briefs locais permanecem fora do Git. SHA-256 do JAR de referência 754c164a7063ee1e741e24e03b3dc390633ea1dcbd0717336891b363dfc28f03.

- [x] Inventariar o JAR original e conferir a galeria. Eram 128 modelos de item, 7 minérios, 10 ligas próprias, 27 blocos de compactação, 4 peças industriais, 8 domínios, 6 acessórios, 14 ferramentas/armas e 24 peças vestíveis. As duas máquinas já processavam 43 lotes com FE, caixa e JEI, mas dependiam de clique e mensagem. As bases só verificavam carcaças.
- [x] Distinguir as famílias nos ícones e UV. Corrigir cabos finos, gumes sem volume, blocos, ligas e matérias brutas de silhueta repetida. Manter os acessórios.
- [x] Completar os nove equipamentos por linha, revisar efeitos, recarga, custos, reparo e travas. Preservar o traje interplanetário.
- [x] Separar a montagem do refino, adicionar interfaces e estruturas orientadas, verificar automação e interrupções.
- [x] Gerar matrizes, folhas e pacote inativo. Registrar ensaios reais e pendências, inclusive obtenção dos certificados e viagem a Fobos.

### Registro da revisão

| Commits locais | Entrega |
|---|---|
| `21b4871`, `a42f136` | Build 0.20.1, inventário e pixel art das famílias. |
| `76df17d`, `9214bed` | Três multiblocos com portas e JEI, 72 itens básicos e oito adicionais. |
| `990de52`, `3902a86` | Matrizes dos 174 itens e 200 rotas, patch inativo, instalador de teste com `--core-only`. |
| `e088204`, `32449be`, `f665ccc` | Correções dos capacetes e painéis vistas no jogo, enquadramento em primeira pessoa e quatro receitas condicionais. |
| `739fc80` | Testes de servidor, validação de recursos e galeria visual com a sonda de cliente. |

Para a lista completa com a entrega documental, use `git log --oneline ee7d32e..fase20-quality-review`. O JAR, o ZIP com patches inativos, o lock e os hashes ficam em `dist/f20/quality/artifacts/`. A galeria local `dist/f20/quality/revisao-visual.html` contém oito folhas e 17 imagens do jogo.

O painel da montadora assume cinco processos antigos. Em uma cópia de mundo anterior, esvazie a refinaria e confira as alterações em [INDUSTRY.md](INDUSTRY.md). O design usa as articulações vanilla para os nove trajes e diferencia os recortes das placas, viseiras e laterais. Os seis acessórios preservam os PNGs de origem.

### Próxima integração autorizada

Reconciliar a base consolidada com as 66 quests e os 11 ajustes de receitas inativos. Conferir certificação por equipe, viagens de ida e volta incluindo Fobos, logística externa e jogo com duas contas. Os testes com mundo descartável e as falhas observadas estão em [VALIDATION.md](VALIDATION.md). Usar o [guia de teste](FASE20_INTEGRATION.md) para experimentar somente o Core. Manter separados o perfil distribuído, a 0.9.1 e a produção.

## Refinamento V2 em fase20-quality-review

Partida local em `f72145c`. O contrato da Fase 20 mantém a 0.9.1 isolada e os três briefs locais fora do diff. Os ensaios usam somente cópias marcadas em `dist/f20/v2-*`, sem overlay. As saídas novas ficam em `dist/f20/v2/`.

- `63e8a2f` separa o build 0.20.2 e a direção artística. `5f54b99` modela os nove trajes e os 36 ícones. `2f13f6b` corrige as especializações e o peitoral lunar. As primeiras fotos mostraram conflito com o registro gráfico do Ad Astra e sobreposição no regulador de mergulho. A sonda passou a equipar a pilha devolvida pela capacidade de fluido.
- `retry.log` confirmou 80 equipamentos, consumo de oxigênio na Lua e 43 processos. `reopen.log` confirmou retomada em 50/100 ticks e o ensaio de funil e cabo universal do Mekanism. A sonda precisou aplicar ao cubo a configuração de faces que vem no item. `legacy.log` registrou os três painéis com estoque e FE no mundo gerado pelo JAR anterior.

- `ce0ca86` refina as ferramentas e os dispositivos. `1e3cdc6` entrega as três máquinas, telas, peças, persistência e ensaios industriais. `46db07f` atualiza as matrizes, as alternativas de fabricação e os dois capítulos inativos. `f1e15a7` registra as sondas de comparação e proteção de terreno.
- O cliente final produziu lingotes, rotores e Estrela. O dedicado confirmou os 43 processos, a automação, o reinício e a proteção da broca. A [validação da V2](VALIDATION.md) registra custos, memória, falhas corrigidas e restrições. Consulte o [guia de montagem](INDUSTRY.md) antes de abrir uma cópia com painéis antigos.
- Para localizar a entrega completa, use `git log --oneline f72145c..fase20-quality-review`. O JAR e o delta inativo ficam em `dist/f20/v2/artifacts/`. A galeria independente fica em `dist/f20/v2/revisao-visual.html`.
- Próxima etapa sujeita à autorização de integração após a estabilização da 0.9.1. Reconciliar os 11 IDs em [PROGRESSION.md](PROGRESSION.md), os capítulos, EMC, Replication e os gates de descoberta. Validar as viagens, o perfil visual completo e as redes externas antes de promover a versão.

## Refinamento V3 em fase20-quality-review

Base local `87a8057`. Arte-base congelada a partir do JAR 0.20.2-dev. A V3 mantém os IDs de equipamento. O componente de encaixes pertence à peça e o mecanismo vanilla de indestrutibilidade preserva o valor de dano. O painel da Refinaria guarda o resíduo na posição 11 e mantém a saída anterior na posição 10.

Primeira rodada em cópias locais. Passaram os 77 lotes, a alimentação Mekanism, os 80 equipamentos, os efeitos passivos e o corte de 25 minérios com fundição e coleta. A primeira asserção de Toque suave lia apenas os encantamentos persistidos. A sonda passou a consultar o nível efetivo e a testar os drops com o módulo instalado.

O JAR 0.20.3-dev e o delta inativo ficam em `dist/f20/v3/artifacts/`. O catálogo offline em `dist/f20/v3/revisao-visual.html` começa nos minérios e lingotes. Os 25 ambientes de armazenamento, a estação e a matriz de 206 registros foram revisados. A execução final do dedicado confirmou os 77 processos, o menu, a retomada da máquina, a conservação da pilha modular, o corte com permissão e os nove drops com Toque suave. O cliente integrado ensaiou o limite do impulso inicial.

Revisão visual das ferramentas. O conjunto de Ascêndio serviu de prova para as cinco silhuetas, conferidas na vertical e na diagonal de inventário. Cada família recebeu os próprios gumes, encaixes e empunhaduras. O teste em ambas as mãos levou ao ajuste da escala e da posição das picaretas em primeira pessoa. A guia Ferramentas e trajes compara as duas versões da V3 quando o JAR anterior está em `dist/f20/v3/pre-tools/` e preserva a comparação com a V2.

As 40 ferramentas passaram para modelos 3D nativos em `generate/tool_models.py`. Cada família usa um atlas próprio. A primeira captura mostrou que o cliente já espelha a rotação da mão secundária. A correção usa a mesma pose de entrada para as duas mãos. O visor do catálogo lê o modelo do JAR e mantém a arte anterior como referência.

Estilos das oito famílias. Cada conjunto retoma elementos do capacete e do peitoral. As picaretas ganharam braços e pontas próprios. A cabeça das enxadas tem um único gume rebaixado e alargado. O catálogo exibe os ícones do traje e alterna entre a base 3D e a revisão. As outras peças, a lógica e os dados de jogo continuam intactos.

O ajuste seguinte engrossou somente as cabeças das oito picaretas e das oito enxadas e reduziu ligeiramente a queda da ponta das enxadas. A comparação está em `dist/f20/v3/cabecas.png`.

A aba Especiais reúne cinco itens com modelos 3D próprios. O registro do cliente agora acompanha a seleção de área dos quatro equipamentos energizados. A sonda mantém o uso individual. As 40 peças clássicas ficaram intactas.

Os seis acessórios ganharam modelos próprios em `generate/accessory_models.py` e uma aba no visor. O magnetizador exibe o estado sincronizado do item. A comparação das peças fica em `dist/f20/v3/comparativo-acessorios.png`.

Os sete minérios agora usam texturas e relevo próprios em `generate/veins.py`. Os 32 modelos de materiais ficam em `generate/mineral_models.py`. A aba Minérios e lingotes mostra a cadeia de cada família e os locais planejados na campanha. A prancha de comparação fica em `dist/f20/v3/minerios-3d.png`.

O gerador `generate/star_models.py` cria os itens da cadeia da Estrela e a textura do bloco. A aba Estrela e componentes permite girar as peças e consultar a relação entre os oito Domínios e a Estrela. A comparação está em `dist/f20/v3/estrela-3d.png`.

O gerador `generate/module_models.py` usa os ícones originais dos 31 módulos e dá relevo aos símbolos, contatos e encaixes. A aba Módulos permite girar as peças e consultar as receitas. A comparação está em `dist/f20/v3/modulos-3d.png`.

Os modelos da oficina estão em `generate/industrial_art.py`. O visor da aba Máquinas usa os encaixes registrados pelo cliente de teste e as geometrias do JAR. A prancha está em `dist/f20/v3/maquinas-3d.png`.

A oficina animada usa o estado sincronizado de operação dos controladores. O renderizador `WorkshopRenderer` move os cabeçotes, as garras e o núcleo e ilumina as grades e as torres. A luz sobe pelas bobinas baixas e pelas torres do Fabricador. Os cantos da carcaça ressonante convergem no núcleo. As retortas borbulham e o raio da Refinaria acende ao receber a confirmação de produção do servidor. O terminal da bobina baixa acende ao fim da subida. O HTML permite comparar uma ou duas unidades de retorta e bobina e animar individualmente o cabeçote e a carcaça de precisão. A prévia fica em `dist/f20/v3/pecas-em-operacao.gif`.

A aba Estação mostra o módulo 3D descendo até os quatro contatos e o equipamento deitado entre os apoios. O seletor filtra 80 equipamentos conforme o módulo escolhido e inclui os quatro modos de área. Ao encaixar, as duas lentes escuras acendem por inteiro na cor do módulo e o equipamento brilha. A prévia conjunta fica em `dist/f20/v3/luzes-da-oficina.gif`.

As 36 peças de armadura usam a geometria de `Suits` também no inventário e na bancada. Os nove peitorais de inventário ganharam 22% de comprimento no tronco, mantendo ombreiras e armaduras vestidas. O visor de ferramentas inclui os nove trajes. A aba Todos os itens usa miniaturas das mesmas peças.

A próxima integração depende da reconciliação da 0.9.1. [Validação e pendências](VALIDATION.md) · [Contrato](FASE20_CONTRACT.md) · [Instalação em cópia](FASE20_INTEGRATION.md).
