# Execução da Fase 20

Base inicial c135a3a, origem atualizada. A integração da 0.9.1 em c92c23f estava 64 commits à frente da main. Trabalho local autorizado pelo pedido da fase. Contrato em FASE20_CONTRACT.md.

* Conferidos lock e 339 hashes de servidor. Perfil de ensaio independente em dist/f20/server, NeoForge 21.1.269, Minecraft 1.21.1, Java 21. Build local contra bibliotecas remapeadas pelo instalador.
* Próximo marco inclui catálogo, rotas industriais, equipamentos, overlay e validações integradas. Não promover à main sem a consolidação externa e os testes conjuntos.

## Integração interna

* 1cdb2f5 compila o núcleo. 299b105 reúne catálogo e custos. 3415451 implementa máquinas. 97a3cc6 e ef8891b ligam prospecção, loot e geração. 0d79204 e aadb729 trazem certificação e economia. 0773268 gera 66 quests. dc69a70 e 0183eb7 integram os equipamentos. ee33466 fornece um mod de teste opt-in.
* Base sem Core iniciou no dedicado com 1.336 quests. A cópia reabriu com o primeiro JAR e preservou o marcador em 0 160 0. O ensaio natural em chunks novos detectou todos os minérios nas dimensões alvo. Um lote de Ascêndio foi salvo com 50 de 100 ticks e zero FE.
* O revisor identificou risco de duplicação na montagem pelo Sable. Os controladores entram na tag de remoção silenciosa. A investigação da caixa do Mekanism mostrou que a caixa já suprime drops durante a captura. Mesmo assim, controladores fixos não aceitam movimentação nessa caixa.
* Próxima verificação inclui o JAR integrado, 43 processos industriais, equipes simuladas e 1.402 quests. Artefatos de QA e logs locais em dist/f20/. Não usar o mod local-test-only em uma distribuição.
