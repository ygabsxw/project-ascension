# Execução da Fase 20

Base inicial c135a3a, origem atualizada. A integração da 0.9.1 em c92c23f estava 64 commits à frente da main. Trabalho local autorizado pelo pedido da fase. Contrato em FASE20_CONTRACT.md.

* Conferidos lock e 339 hashes de servidor. Perfil de ensaio independente em dist/f20/server, NeoForge 21.1.269, Minecraft 1.21.1, Java 21. Build local contra bibliotecas remapeadas pelo instalador.
* Não promover à main sem a consolidação externa e os testes conjuntos.

## Integração interna

* 1cdb2f5 compila o núcleo. 299b105 reúne catálogo e custos. 3415451 implementa máquinas. 97a3cc6 e ef8891b ligam prospecção, loot e geração. 0d79204 e aadb729 trazem certificação e economia. 0773268 gera 66 quests. dc69a70 e 0183eb7 integram os equipamentos. ee33466 fornece um mod de teste opt-in.
* Base sem Core iniciou no dedicado com 1.336 quests. A cópia reabriu com o primeiro JAR e preservou o marcador em 0 160 0. O ensaio natural em chunks novos detectou todos os minérios nas dimensões alvo. Um lote de Ascêndio foi salvo com 50 de 100 ticks e zero FE.
* O revisor identificou risco de duplicação na montagem pelo Sable. Os controladores entram na tag de remoção silenciosa. A investigação da caixa do Mekanism mostrou que a caixa já suprime drops durante a captura. Mesmo assim, controladores fixos não aceitam movimentação nessa caixa.
* A validação do JAR integrado passou em 43 processos industriais e 1.402 quests carregadas. Os ensaios com equipes simuladas passaram no dedicado e após a reabertura. Artefatos de QA e logs locais em dist/f20/. Não usar o mod local-test-only em uma distribuição.

## Estado para retomada

* 403ca2a protege a remoção pelo Sable. 0a5c532 alinha o guia de ligas e o anel. 1d6bd7d substitui a enumeração incompleta do Replication por tags geradas. 8509724 verifica tarefas no FTB, equipes e drops. O JAR final é o mesmo no dedicado e no Quick Play. Ver VALIDATION.md para limites e FASE20_INTEGRATION.md para instalar a cópia.
* As branches fase20-core, fase20-materials, fase20-minerals, fase20-machines, fase20-equipment, fase20-progression e fase20-quests foram incorporadas em fase20-integration local. A especificação não rastreada permaneceu fora dos commits. O ZIP próprio, o JAR, a galeria, o lock incremental e os hashes ficam em dist/f20/artifacts.
* A 0.9.1 continua separada da main. Próximos passos são conferir a base efetivamente consolidada, revisar os conflitos semânticos descritos em VALIDATION.md e testar com dois clientes autenticados. Ainda faltam viagens survival, inspeção gráfica das telas e trajes, ensaio com logística de mods externos e regressões de construções e desempenho da base conjunta. Não há autorização de publicação ou deploy.
* b015409 prepara o pacote local. O servidor frio com o delta, sem a sonda, criou um novo mundo, carregou 76.245 receitas e salvou normalmente. O plugin JEI iniciou no cliente e as duas categorias foram registradas. O hash do JAR nos ambientes de teste foi 754c164a7063ee1e741e24e03b3dc390633ea1dcbd0717336891b363dfc28f03.
