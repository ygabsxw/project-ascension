# Fase 22 · Desempenho e estabilidade

**Composição para teste privado.** Fase 22 sobre `88e33ff`, Core 0.21.1-dev, lock 0.9.1, Minecraft 1.21.1, NeoForge 21.1.269 e Java 21. O Core é distribuído por um overlay opcional. Não usar o mundo principal ou o servidor hospedado. [Perfis e shaders](f22-cliente.md) · [Memória e Windows](f22-memoria.md) · [Indústria](f22-core.md).

O kit consolidado inclui as correções de equipamentos e missão arcana de `77b9120` e a revisão de receitas de `88e33ff`. Use a base e o delta do mesmo kit em instâncias novas. Os ensaios no M5 abaixo mediram o overlay anterior à revisão de receitas. Nos ensaios abaixo, a otimização experimental do Replication estava ativa. O kit consolidado `dist/fase22-main-testes.zip` usa um JAR diferente com a opção desligada por padrão.

## Instalação isolada

1. Em pasta nova, confira `SHA256SUMS` conforme o `LEIA-ME.txt` do kit. Importe um dos três MRPACK no Prism ou prepare o cliente pelo repositório com `python3 tools/pack.py --profile core prepare client`. O ZIP de servidor core serve para os três perfis. Extraia-o em outra pasta e siga o SERVIDOR.md incluído. Use apenas cópias novas e fechadas. Nunca sobreponha um ZIP a uma instalação usada. Preserve os saves, teclas, configurações, catálogo Neo Vitae, subníveis e dados FTB antigos.
2. Para o ensaio conjunto, extraia `fase22-core-overlay.zip` à parte. Execute a partir da pasta extraída. Crie um arquivo vazio `F21_DISPOSABLE` na raiz de cada instância de teste. Use `touch F21_DISPOSABLE` no macOS ou `New-Item F21_DISPOSABLE -ItemType File` no PowerShell, dentro da cópia. Execute `python3 install_test.py "/caminho/da/copia"` para cada lado antes da primeira abertura. No Windows, use `py -3`. O instalador verifica os JARs, as quests e os scripts da base. As verificações normais da base devem ser feitas antes de adicionar o Core. O conteúdo opcional de chefes usa `--world world` no dedicado ou `--world saves/Nome` no solo, com `--bosses-only` para uma cópia já preparada e fechada.
3. O delta usa o formato e a versão de desenvolvimento da F21. O SHA-256 do JAR do kit consolidado nos dois lados deve ser `569f5b6bcfb26ec7ee9b29439408ae6cb5334bc12b6c6c1a4785bbefb087dcdf`. Não misture com o JAR anterior de mesmo nome. No Windows use `Get-FileHash`, no Mac `shasum -a 256`. O delta não contém a sonda nem JARs de terceiros. Para voltar, use o backup completo anterior ao teste. Remover o mod de um mundo que já o usou pode destruir itens e blocos.
4. O instalador do dedicado e o verificador de perfis da base recusam catálogos Neo Vitae divergentes. A descoberta na primeira entrada era exclusiva do solo. O catálogo inicial comum de 12 materiais evita o desvio em instalações novas. Um catálogo personalizado requer reconciliação dos mundos antes da migração. O Spark continua disponível via `spark tps`. A coleta contínua fica desligada pelo histórico de falha no profiler nativo no Mac.

## O que mudou no Core

- Os controladores compartilham o índice dos lotes e comparam capacidade e componentes sem construir novas pilhas a cada tick. A efetivação ainda usa cópias, valida a estrutura e consome FE no servidor.
- No Replication 1.21.1-1.2.8, duas cópias de conjuntos por ingrediente recursivo concentravam 56,9% das amostras de CPU da thread. A otimização permanece desligada por padrão. Em cópia isolada, o parâmetro `-Dascensioncore.experimentalReplicationPaths=true` habilita o teste. O patch usa `ObjectArraySet` em duas cópias dos conjuntos de visita e mantém os ramos independentes. A equivalência dos valores de matéria ainda precisa de validação.
- O Packet Fixer 3.3.1 substitui os 15 s do keepalive pelos 120 s usados também no login. O patch limita a espera para emitir a próxima pergunta a 15 s, preservando o prazo da resposta pendente, o login e a validação de rede. Verifique `AscensionCompat ... applied` na saída da JVM. Aumentar readTimeout continua sendo apenas uma mitigação para a base.
- O cliente protege o acesso GLFW do Flight Control 0.9.1 fora da thread de renderização e agrupa pedidos de atualização do Copycats+ 3.0.11 durante o mesmo sync. A atualização lê as duas configurações finais. Mantidos os atalhos existentes de Lightman's Currency, Farmer's Delight e Every Compat. Nada foi removido do JEI.
- Os mixins exigem as versões do lock e alvos compatíveis. Os dois ajustes no bytecode verificam a sequência antes de escrever. Para diagnóstico, reinicie a cópia com `-Dascensioncore.disableCompat=true` para desligar todos os ajustes de compatibilidade, inclusive a proteção GLFW. Use esse controle com cautela no Mac.

## A/B do Core 0.21.1-dev no Mac M5

Referência `77b9120` e candidato F22 com o mesmo overlay de conteúdo, as mesmas opções da base core e cópias do mesmo mundo. macOS no M5 de 16 GB, Temurin 21.0.13.1 ARM64, G1 de 2.048 a 8.704 MiB, JFR e NMT. OpenGL 4.1 Metal, 2120×1360, VSync de 60 Hz, renderização de 6 chunks, simulação de 5, shaders e DH desligados. A sonda amostrou foco a cada tick e quadro. O roteiro aqueceu por 15 s após a entrada, mediu 25 s no Farol e voou 30 s em direção ao oeste. A primeira referência perdeu foco nas duas cenas e foi repetida. A tabela usa apenas cenas com zero ticks e quadros sem foco.

| Métrica | Referência 0.21.1-dev, repetição | F22 0.21.1-dev | F22 com reserva G1 de 20% |
|---|---:|---:|---:|
| Pico RSS da rodada | 5.146 MiB | 5.143 MiB | 5.234 MiB |
| Pico de footprint da rodada | 14.570 MiB | 14.799 MiB | 14.699 MiB |
| NMT comprometido fora do heap, após voo | 2.531 MiB | 2.533 MiB | 2.517 MiB |
| Replication, alocações cumulativas estimadas | 37.523 MiB | 12.379 MiB | 12.346 MiB |
| JEI | 42,07 s | 35,94 s | 36,92 s |
| Farol, FPS médio / 1% low | 54,8 / 11,67 | 54,9 / 10,91 | 53,8 / 10,99 |
| Voo, FPS médio / 1% low | 52,4 / 6,36 | 45,1 / 2,23 | 50,9 / 7,03 |
| Voo, quadro p95 / p99 | 27,56 / 60,44 ms | 26,59 / 94,20 ms | 28,55 / 82,19 ms |
| Voo, pior quadro | 424 ms | 4.243 ms | 339 ms |
| Full GC, duração e fase | 4.018 ms, JEI | 3.691 ms, voo | 0 |

### Diagnóstico

- **Memória.** As duas referências variaram entre 4.749 e 5.146 MiB de pico de RSS. Os 5.143 MiB da F22 ficaram dentro dessa faixa. O footprint foi de 14.557 e 14.570 MiB nas referências, ante 14.799 MiB na F22. O kernel atribuiu mais memória ao processo do que as páginas residentes naquele instante. Depois do voo, ambas as JVMs mantinham 8.704 MiB de heap comprometidos. O NMT registrou 2.504 e 2.533 MiB comprometidos fora do heap, respectivamente. Antes de entrar no mundo, os dois JARs criaram o atlas de blocos de 16.384×8.192 com nível 4 de mipmap e o de pinturas de 8.192×8.192. Perto da criação do atlas de blocos, a F22 tinha cerca de 1.582 MiB a mais em RSS e 71 MiB a mais em footprint. Os dados não isolam o custo de cada atlas. NMT, footprint, RSS e swap global medem coisas diferentes. A coleta curta sem troca de mundo não caracteriza vazamento.
- **Quadros mais lentos.** A primeira F22 reportou 10,91 FPS no 1% low no Farol e 2,23 no voo. Durante o voo, 13 dos 14 quadros mais lentos sobrepuseram pausas do GC. O pior quadro levou 4.243 ms e incluiu 3.691 ms de Full GC após falhas de evacuação. Esse quadro representou 67,5% do tempo total dos 14 quadros usados no 1% low. O heap passou de 8.702 para 5.028 MiB. As duas referências também tiveram um Full GC cada, durante o JEI. O momento da coleta afeta o andamento do jogador e a região percorrida nos 30 s.
- **Reserva do G1 em 20%.** O ensaio preservou o heap e manteve foco do início ao fim das cenas. O máximo de pausa da rodada caiu de 3.691 para 376 ms. No voo, o 1% low subiu de 2,23 para 7,03 FPS, com 27 quadros acima de 50 ms ante 19 na F22 padrão, e 318 pausas de GC na rodada ante 233. A referência fez 6,36 FPS no 1% low do voo. O ajuste é optativo no gerador. Uma rodada não estabelece estabilidade em sessões longas. [Como reproduzir](f22-memoria.md#experimento-no-m5-com-a-reserva-do-g1)
- **Origem das alocações.** O Replication terminou antes do JEI, em 25,19 s na referência e 20,16 s na F22. A estimativa acumulada de alocação da thread caiu de 37.265 para 12.379 MiB. No voo, os maiores volumes estimados vieram do servidor integrado e seus workers. As pilhas incluem busca de biomas de Biolith/TerraBlender, leitura de NBT, DataFixerUpper, regras de superfície de Alex's Caves e processamento de fluidos. O perfil separa esse trabalho da otimização do Replication.
- **Integridade.** As quatro rodadas encerraram com código zero e registraram 79.026 ingredientes no JEI, 1.418 quests e 76.623 receitas no mundo. O JEI durou 41,90 s na referência descartada por foco. O resultado do Replication oscilou de 27.993 para 28.012 valores, uma variação já vista em outras execuções. A verificação por ID da composição mais recente aparece na seção de integração.

Evidências privadas em `dist/f22/focus-up`, `focus-f22`, `focus2-up` e `focus2-f22` da árvore original. As gravações JFR, logs de GC, CSVs de quadros e memória e capturas das cenas ficam fora do kit.

## Ensaio prolongado do G1 no M5

O Core 0.21.1-dev da F22 rodou em duas cópias descartáveis do mesmo mundo. Mesmo Java 21 ARM64, sonda, G1, heap de 2.048/8.704 MiB e framebuffer 2120×1360. A reserva de 20% rodou antes da referência de 10%. Cada sessão mediu seis ciclos de 60 s no Farol e 60 s de voo, alternando três rotas e revisitando cada uma. As 24 janelas terminaram com zero ticks e quadros sem foco e todas as rotas foram percorridas. As duas JVMs encerraram com código zero.

| Métrica nos 12 minutos medidos por configuração | G1 padrão | Reserva de 20% |
|---|---:|---:|
| RSS mediano / pico | 2.643 / 4.830 MiB | 1.839 / 6.352 MiB |
| Footprint mediano / pico | 14.904 / 15.020 MiB | 14.650 / 14.781 MiB |
| Swap global mediano | 6.979 MiB | 9.697 MiB |
| Pausas de GC / tempo total | 224 / 18,93 s | 581 / 44,40 s |
| Pausa de GC p95 / máxima | 174 / 4.094 ms | 245 / 1.857 ms |
| Falhas de evacuação / Full GCs | 5 / 1 | 0 / 0 |
| Farol, FPS médio / 1% low | 56,39 / 16,52 | 46,89 / 4,49 |
| Voo, FPS médio / 1% low | 55,06 / 10,17 | 49,33 / 4,55 |
| Quadros acima de 50 ms | 201 | 690 |
| Pior quadro | 4.547 ms no voo | 2.194 ms no Farol |

O 1% low usa o inverso do tempo médio do 1% mais lento de todos os quadros da mesma cena. As pausas da tabela são as que sobrepuseram as janelas de captura. No padrão, o maior travamento coincidiu com uma compactação completa após falhas de evacuação, com o heap de 8.704 para 5.591 MiB. Na reserva de 20%, a maior pausa foi de remark. O NMT final mostrou 2.583 e 2.532 MiB comprometidos fora do heap, respectivamente.

**Decisão.** Manter o G1 padrão. A sessão de 20% teve o menor travamento máximo e zero Full GCs, com mais pausas e piores 1% lows no agregado. O swap global mais alto durante a rodada de 20% limita a atribuição da diferença de fluidez ao G1. O RSS mediano menor veio junto de um pico maior, e a diferença de footprint foi pequena. A reserva permanece optativa para diagnóstico de Full GC por falha de evacuação, com o mesmo heap. [Guia de memória](f22-memoria.md#experimento-no-m5-com-a-reserva-do-g1)

As tentativas preliminares ficaram fora do comparativo. Uma travou antes do menu num bloqueio entre KubeJS e TFMG. A outra perdeu foco e os trechos de voo ficaram parados com uma tela sobreposta. Os resultados válidos estão em `dist/f22/qa-long/comparativo-g1-m5.json`. CSVs, JFRs e logs privados em `dist/f22/long-g1-10b` e `dist/f22/long-g1-20b` da árvore original.

## Histórico do Core 0.21.0-dev no dedicado

Temurin 21.0.13.1 ARM64, G1 2–8 GiB, NMT e JFR profile, loopback, whitelist e autenticação. Uma referência F21 com 337 JARs e duas execuções F22 com a sonda adicional, sobre a mesma cópia evolutiva do mundo V3. A referência tinha o profiler automático do Spark. O cache, os comandos e a carga externa variaram entre sessões. Tempos globais e memória são observações de cada execução.

| Medida | F21 | F22 | F22 após salvar e reabrir |
|---|---:|---:|---:|
| Início do ModLauncher até Done | ~73 s | ~49 s | ~108 s |
| Replication, 70.100 itens | 31,93 s | 20,60 s | 21,77 s |
| Valores resolvidos | 28.012 | 28.012 | 27.993 |
| Alocação cumulativa estimada na thread Replication | 37.719 MiB | 12.363 MiB | 12.287 MiB |
| Amostras de alocação JFR dessa thread | 5.628 | 2.325 | 2.495 |
| GC p95 / máximo | 176 / 746 ms | 119 / 477 ms | 257 / 452 ms |
| Pico de RSS pelo time do macOS | 3,52 GiB | 5,18 GiB | 7,00 GiB |
| Pico de footprint pelo time do macOS | 8,67 GiB | 7,33 GiB | 8,36 GiB |

O JFR estima cerca de 67% menos bytes alocados ao longo do cálculo, incluindo objetos já descartados. O RSS aumentou. Não há evidência de queda de RAM física total. No primeiro dedicado, `jcmd` mediu 3.955 MiB de heap usado, 6.200 MiB comprometidos, 803 MiB de metaspace usado e ~1.767 MiB de memória comprometida rastreada fora do heap. Na reabertura, durante o arranque, 3.716, 6.568, 761 e ~1.582 MiB respectivamente. Esses instantes são diferentes. O NMT não cobre toda a memória do processo. Não houve Full GC nos três dedicados.

- Os três carregaram 76.295 receitas e 1.418 quests. A referência e o candidato apresentaram os mesmos 30 IDs externos com erro de parsing. Na rodada de indústria os dez scripts KubeJS do servidor carregaram sem erros ou avisos. Há variação nos valores do Replication desde a F21 (28.001 a 28.020 em sondas anteriores). A contagem igual na primeira comparação não garante equivalência de matéria por item. Comparar o mapa sincronizado por ID antes da promoção.
- A sonda da F22 recebeu e respondeu a uma pergunta de keepalive 14,03 s após a preparação do jogador incorporado ao servidor. Sem `readTimeout` adicional. Falta uma sessão com rede real e JEI bloqueado. Durante a automação, o Spark registrou 20 TPS e ticks de 17,4 ms na mediana e 45,7 ms no p95 da janela de 10 s antes do teste das equipes. A entrada simulada causou picos, com máximo de 2.680 ms na janela longa.
- Máquina interrompida no meio do lote retomou e entregou uma vez. Picareta com desgaste 33, Toque Suave e 8.192 FE preservados. A equipe e o isolamento de terceiro passaram antes e depois do reinício. O trenó de massa 10 com motor Create e hélice Aeronautics moveu-se de X 47,069 a 59,068 e reabriu na mesma posição com o mesmo UUID. Rapier inicializou no M5.
- A referência carregou 4 chunks em `ad_astra:moon` e 16 novos no Overworld a partir de 16000,16000. O comando síncrono atrasou 779 ticks. A pilha mostrou espera em `ServerChunkCache.getChunk` e um worker em `RuleProcessor.processBlock`. Houve progresso e a parada concluiu. A F22 recarregou os quatro chunks lunares e confirmou flush e parada. As três execuções encerraram com código zero. Não houve viagem tripulada.

## Histórico do Core 0.21.0-dev no cliente solo

Java 21 ARM64, G1 de 2.048 a 8.704 MiB, deduplicação de strings, cache de código de 400 MiB, JFR e NMT. Perfil core com 370 mods, Core e sonda separada. As duas versões do JAR usaram as configurações novas do catálogo, Spark e folhas. OpenGL 4.1 da Apple, janela Retina de 2120×1360, VSync a 60 FPS, 6 chunks de renderização e 5 de simulação, sem DH ou shaders. Cada rodada abriu uma cópia do mesmo mundo no Farol. A sonda aqueceu por 15 s após o primeiro tick observado com JEI pronto, mediu 25 s parada em X 517,5, Y 70 e Z 1491,5 e voou por 30 s como espectador a partir de Y 106 rumo a oeste.

O FPS médio é o inverso do intervalo médio entre eventos de fim de quadro. O 1% low usa a média do 1% mais lento. O tempo de entrada vai da identificação do menu até o início do aquecimento. A sonda abriu o mundo automaticamente. As leituras de RSS foram espaçadas em cerca de dois segundos.

| Medida | Core F21 | Core F22, repetição |
|---|---:|---:|
| JVM até o menu | ~178 s | 73,3 s |
| Menu até o primeiro tick após JEI | ~121 s | 109,7 s |
| JEI total | 41,84 s | 38,78 s |
| Ingredientes / receitas do plugin jei:minecraft | 7,14 / 10,93 s | 7,61 / 8,96 s |
| Replication | 29,35 s | 21,88 s |
| Valores resolvidos | 28.012 | 27.993 |
| Alocação estimada na thread Replication | 36.998 MiB | 12.376 MiB |
| Pico de RSS amostrado | 4.661 MiB | 5.140 MiB |
| Pausa de GC p95 / máxima | 262 / 4.479 ms | 267 / 631 ms |
| Full GC | 1 | 0 |
| Farol, FPS médio / 1% low | 55,4 / 15,96 | 54,1 / 10,63 |
| Farol, quadro p95 / p99 | 26,61 / 29,81 ms | 26,94 / 36,10 ms |
| Voo, FPS médio / 1% low | 52,6 / 6,82 | 50,8 / 5,16 |
| Voo, quadro p95 / p99 | 29,00 / 64,21 ms | 27,89 / 111,62 ms |
| Tick integrado p95 no Farol / voo | 61,79 / 87,72 ms | 52,09 / 71,26 ms |

**A fluidez continua pendente.** A referência terminou as duas cenas em foco e a repetição da F22 terminou ambas sem foco. As duas chegaram ao mesmo X 196,34 no voo. Na repetição, a captura mostrou água, margem, vegetação e casas, com corte visível no terreno adiante. Houve 27 quadros acima de 50 ms no voo contra 20 na referência. Os piores quadros ficaram mais lentos. As diferenças de foco, carga externa, swap e cache impedem atribuir ao Core as mudanças de fluidez e de tempo de entrada. As três sessões solo encerraram com código zero.

A primeira F22 chegou ao menu em 190 s e ao aquecimento em 420 s. O JEI levou 87,54 s, com 16,43 s nos ingredientes ante 7,14 s da F21. A consolidação do Copycats+ apareceu no log depois dessa etapa. O Replication levou 40,37 s, com alocação estimada de 12.331 MiB ante 36.998 MiB da F21. O RSS atingiu 5.432 MiB. A pausa p95 foi 350 ms e a maior foi 2.724 ms, sem Full GC. O swap global observado no arranque chegou a 9.709 MiB, ante 8.621 MiB da referência. Havia outro processo Java concorrente. As duas janelas de medição terminaram sem foco, com médias de 10,5 e 12,8 FPS. Dynamic FPS estava ativo. A captura ao fim do voo mostra o minimapa sobre o oceano e o céu, sem superfície distinguível. Essa execução foi excluída da comparação de fluidez.

As três aberturas carregaram 76.623 receitas no solo, 1.418 quests e 79.026 ingredientes no JEI. O Every Compat registrou 15.294 itens e exibiu 15.293 nas abas próprias nas três execuções. Persistem dois erros de plugins do JEI encontrados desde a referência. Garnished registra `garnished:freezing` duas vezes e o UnderGarden fornece `ItemInfusingRecipe` a uma categoria que exige `InfuserConversionRecipe`. A igualdade do total de ingredientes não garante que essas categorias exibam todas as receitas. Validar a interface dessas duas categorias em cópia isolada antes de considerar qualquer adaptação. O catálogo Neo Vitae em disco coincidiu com o dedicado e com as três distribuições de cliente.

O JFR dessa primeira F22 encontrou 288 amostras com `ClientBackpackShapeProvider.rebuildShapes` do Sophisticated Backpacks na pilha, sobretudo nas uniões de formas, e 839 com o filtro `minecolonies.*[Jj][Ee][Ii]`. O plugin Jurassic Reborn registrou receitas em 518 ms nessa rodada e em 145 ms na referência. Não houve evidência suficiente para pular a reconstrução de colisões, reter modelos entre recargas ou reduzir o catálogo do JEI.

O atlas de pinturas foi de 8192×8192. A dimensão por si só não mede a memória recuperável. No segundo arranque da F22, durante a entrada, o heap usava 5.001 MiB de 8.184 MiB comprometidos, o metaspace usava 976 MiB e o NMT rastreou cerca de 2.249 MiB comprometidos fora do heap. O swap global estava em 5.708 MiB. O ensaio de G1 10/30 e ZGC geracional foi sintético. Mantivemos G1 sem coletas periódicas. A referência teve uma pausa completa de 4,48 s com o heap em 8.701 MiB antes da coleta e 4.356 MiB depois, razão para não reduzir o máximo nesta máquina.

## Integração e pendências

O G1 padrão é o perfil escolhido para o M5. A reserva de 20% fica optativa para investigar Full GC por falha de evacuação. Reduzir o heap ou alterar atlas, worldgen e fluidos exigiria um ensaio com a mesma pressão de memória e a mesma rota de chunks. As pilhas de Biolith/TerraBlender, leitura de NBT e fluidos são os alvos mais úteis para o próximo perfil em exploração.

A integração aplicada sobre `88e33ff` preservou as receitas e proteções da Fase 21. Três dedicados descartáveis, com o mesmo overlay, registraram os mesmos 27.992 IDs de matéria. A referência e a execução com o patch experimental divergiram em 865 valores. As duas execuções com o cálculo original divergiram em 866, o que confirma variação entre execuções sem o patch. Os tempos observados foram de 18,44 s na referência, 48,82 s com o patch ativo e 16,16 s na configuração integrada. Essa série não isola o efeito sobre os valores nem comprova ganho de tempo. A configuração integrada conserva o cálculo original.

O dedicado final passou nos nove crafts de oficina, na preservação dos oito gabaritos, no lote de energização, nos 81 lotes industriais e na transferência AE2 → refinaria → Create. O keepalive recebeu resposta em 12,51 s pelo canal incorporado. Compilação Java 21, testes dos mixins, perfis, empacotamento reproduzível, instalação do delta de 48 arquivos e grafo de 1.418 quests com 236 IDs legados passaram. O teste do keepalive usou um canal simulado. A validação em rede real continua pendente.

- O lock e os sistemas de terreno, estruturas e loot ficaram intactos. Para Cauê, proposta isolada de repetir em cópias da mesma seed a geração acima com JFR por etapa e identificar a peça e o processador antes de intervir. A pilha não identifica o dono da estrutura. Não acumular grandes lotes de forceload no servidor em uso. Manter a orientação de saída da Lua no SERVIDOR.md. As referências `claude/teste-final` cca1981 e `teste-integracao` 9155e64 cobrem mundos anteriores. O acesso 5d9fbe8 ainda reprova alvos em Genesis/Mercúrio e as cidades 25b9a91 não estão homologadas.
- O Sable desativa mixins do Lithium para acesso a chunks, ticking e agendamento. BadOptimizations desativa o cache de renderizadores com Twilight Forest. Preservados esses bloqueios, o ModernFix dinâmico e o FerriteCore. ServerCore fica sem alterações automáticas de simulação. Nada de SSRD, mudanças de produção, carregamento forçado adicional ou mods novos.
- Antes de adotar o patch experimental, separar a variação entre execuções do efeito sobre os valores de matéria por ID. Antes de publicar o overlay, testar duas contas autenticadas incluindo reconexão após viagem e medir bases sob exploração simultânea com até quatro contas. Executar a matriz Windows, DH, oceano, cidades e veículos com cada shader. Ainda faltam sessão longa, retenção após trocas de mundo e validação visual de peças móveis, água e entidades com shaders.

## Reproduzir as verificações no repositório

Na árvore F22 com Python 3.11+, Node e JDK com destino 21, use o caminho de uma instalação **descartável**, sem dados pessoais. `build_local.py` espera os JARs do servidor em `mods`, bibliotecas geradas pelo instalador em `libraries` e as bibliotecas de cliente no formato do CurseForge. Se necessário, passe `--client` com a pasta de bibliotecas. O teste de IDs legados consulta o commit local 0905644.

```sh
python3 tests/release.py
python3 tests/desempenho/test_perfis.py
python3 tests/test_f22_memory.py
python3 phase20-integration/tools/build_local.py --server /copia/servidor --probe
python3 phase20-integration/tools/bundle.py
python3 phase20-integration/tests/install.py
python3 phase20-integration/tests/quests_f21.py
F20_BASE_MODS=/copia/servidor/mods node --test phase20-integration/tests/progression.test.cjs
java tests/desempenho/Alocacoes.java Replication antes.jfr depois.jfr
java tests/desempenho/Perfil.java depois.jfr Replication . 10
```

O build do delta mantém o nome interno `dist/f21/artifacts/phase21-0.21.1-dev.zip`, renomeado no kit. Todos os testes acima passaram, incluindo as seis verificações Node com JARs, doze de perfis e memória e a instalação do delta consolidado de 48 arquivos. Para o teste industrial, use o JAR `local-test-only` gerado à parte **somente em cópia descartável** com marcador `F20_DISPOSABLE`. A sonda altera blocos e inventários de QA. No console após Done, rode `f20test`, `f20test industry`, `f20test automation`, `f20test heartbeat` e, após a resposta, `f20test teams`. Use o datapack de chefes para testar as recompensas. Após a conclusão, faça flush e stop, reabra, rode `f20test resume` e `f20test rejoin`. As contas são simuladas em memória.
