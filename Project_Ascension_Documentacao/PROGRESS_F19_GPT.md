# Fase 19 · Codex

## 19.0 · Retomada e contrato

Branch fase19-core-worldgen a partir de 0b51650. Apenas os três briefs estavam fora do índice. Fase 18 em andamento, sem consolidar PROGRESS.md. FASE19_CONTRACT.md v1 disponível para o responsável humano. Base de 49 tipos, 174 arquivos naturais e 48 plantas. Quatro perfis passaram em pack.py check, audit_progression.py passou com 78 capítulos, 702 quests e 106 exclusões. Nove recompensas de era usam @p, revisar contexto de execução com a equipe da fase 18. Verificar registros reais no dedicado isolado, em seguida gerar regiões, catálogo e visualizador.

## 19.0 · Evidências e ferramentas

Servidor Core descartável em dist/p19, seed 190519. Primeiro bind bloqueado pelo ambiente. Reexecução local autorizada chegou a Done em 51,628 s. tests/phase19/registry.js exportou 82.360 blocos, 96.130 itens, 808 fluidos, 393 biomas, 688 estruturas, 356 conjuntos e 76 dimensões. dist/p19/registry.log contém 30 erros de leitura de receitas preexistentes, encaminhar à fase 18. Cache renovado com cliente de 369 JARs, audit_structures.py passou nos 174 templates e 48 plantas. Removido teto legado de 60, mantidos mínimos e controle por composição. tools/f19/catalog.py --inventory gerou dist/p19/blocks.json com funções, itens e propriedades disponíveis. Novos kits em tools/f19/kit.py. Próximo passo é validar as fichas e regiões com conteúdo real.

## 19.5 · Malha local

tools/f19/regions.py gerou cinco eixos rígidos e 14 destinos reutilizáveis, 14 tabelas simples, dois módulos Create e suas fichas. Catálogo montou quatro lotes em cada eixo, sem encaixes pendentes. tools/f19/landscapes.py estende oito habitats por tags de estruturas antigas sem alterar IDs, marcos ou salt. Jigsaw preview gira trilhos retos, curvas e rampas vanilla e retas Create. Próximo passo é conferir geração natural no servidor e inspecionar a prévia.

## 19.5 · Geração natural verificada

dist/p19/world.log, Core 338 mods, Done em 18,003 s, mais cinco registros e cinco conjuntos. /locate encontrou ramal rural em 2128 −2624 e industrial em 3056 96. Chunky gerou 225 chunks ao redor do primeiro em 44 s, sem /place. Após save-all flush, tests/phase19/save.py encontrou cinco peças, 89 trilhos retos contíguos com apoio e vão livre, quatro referências de loot e 133 entidades de bloco, inclusive 68 temporárias de Supplementaries. Spark após geração marcou 20 TPS no último minuto, p95 13 ms e pico 152,5 ms. Pendente conferir reabertura e persistência depois dos ticks. Prévia industrial em dist/p19/industrial.png, 145/145 blocos com textura local na amostra nova.

## 19.7 · Registros, operação e visualizador

- Reabertura em 19,355 s. Os 42 chunks da amostra foram carregados temporariamente, depois liberados. O save preservou as peças e a via, com 65 entidades de bloco restantes e 4 lootr:lootr_chest. Pausa máxima de 12.467,7 ms no minuto do carregamento em lote. Últimos dez segundos a 20 TPS e p95 11,7 ms. Sem jogadores. Evitar pré-carga concorrente.
- Recolhidos todos os estados e mapeamentos de itens reais. O exportador de diagnóstico provoca avisos de classes cliente durante reflexão no dedicado e fica fora do pacote. O catálogo agora verifica propriedades exatas. dndecor:navy_display_board só existia nos assets, corrigido para blue_display_board nas duas variantes legadas do metrô e em urban.py. nbt_lib.py omite waterlogged sem suporte nas famílias confirmadas. Preservados NBT antigos com atributos inócuos.
- Kit de sete bancadas, detecção de colisões e rotação. Vistoria anterior importava regras removidas, corrigida. Adicionados filtros, inspeção de estados, materiais/itens, cortes, destaques e prévia com seed. Carregamento das texturas aninhadas e superfícies de renderizadores especiais. Vistoria de corte motivou revisão da triagem de fósseis, escola e britagem. Terceira planta para desnível. Próximo passo é fechar auditoria, guia de distribuição e validação das revisões.

## 19.0, 19.5, 19.7 e preparação de 19.9 · encerramento do trabalho independente

29/12/2026. PROJECT_AUDIT.md registra a matriz histórica e os achados para a fase 18. WORLDGEN.md contém distribuição, comandos de reprodução, limitações e medições. FASE19_CONTRACT.md e dist/p19/kit-claude.zip disponíveis para compartilhamento humano. O ZIP foi verificado localmente, sem envio. O guia Ascension - Ramais.txt acompanha os clientes principais. Nada foi consolidado no PROGRESS.md comum.

- tests/phase19/audit.py conferiu os hashes de todos os arquivos do Core instalado no teste, 54 salts distintos, tags e referências de fluidos. Detectou a diferença entre o bloco cultivator_bottom e o item cultivator_black no ícone opcional. Encaminhar isso, os nove seletores @p e dist/p19/recipe-errors.txt ao responsável da fase 18.
- A base tem 170 arquivos NBT naturais distintos, com 174 referências por reutilização de quatro peças. Com os 19 arquivos adicionais, há 189 arquivos naturais, 54 tipos, 51 plantas e 218 tabelas. O visualizador dist/visualizador/index.html tem 243 entradas e 1.205 IDs com superfícies locais, incluindo aproximações para renderizadores especiais. Corte revisado em dist/p19/lab.png. Os 49 tipos legados continuam no manifesto original, fichas novas separadas.
- tests/phase19/check.py passou após as revisões. 14 lotes com acesso aproximado aos baús, cinco composições com 25.706–27.130 blocos não ar, três plantas e sete bancadas nas quatro orientações. Registros, itens, estados e restrições verificados. Logs em dist/p19/check.log, audit.log, structures.log, progression.log, viewer.log, world.log e reopen.log. Servidor de teste encerrado. git diff --check limpo.
- Pendente 19.9 após as duas entregas humanas. Conferir os arquivos recebidos contra as fichas e registros atualizados, resolver colisões com autorização dos responsáveis, integrar no atlas e revisar economia e progressão. Só então validar o pacote combinado em mundos novos e cópia de save, cliente e servidor, duas equipes, veículos físicos, recuperação, Schematicannon, pressão, órbita, renderização e carga. Sem commit, push ou merge. Nenhuma etapa seguinte iniciada.
