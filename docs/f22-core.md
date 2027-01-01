# Fase 22 · Ascension Core

O controlador industrial constrói o índice compartilhado de receitas uma vez após o registro dos itens. O índice mantém apenas itens do registro, metadados dos lotes e pilhas usadas como modelos. Aceitação e seleção operam diretamente sobre os itens registrados. Outro item entrar pelos dutos continua preservando o lote em andamento enquanto seus insumos estiverem presentes.

| Operação | Fase 21 | Fase 22 |
|---|---|---|
| Construir um controlador | Filtrava o catálogo completo, resolvia IDs e montava o conjunto de insumos para cada controlador | Reutiliza o índice da máquina |
| Consultar capacidade no tick | Criava duas pilhas para o produto, uma para o resíduo quando aplicável e possivelmente outra para a sobra da simulação | Compara item, componentes e espaço livre com os modelos do índice |
| Extrair produto ou resíduo | Marcava inventário para refazer a seleção do lote | Persiste a mudança e consulta a capacidade atual no próximo tick |
| Concluir lote | Inserção real pelo `ItemStackHandler` | Mesmo handler, com cópias independentes dos modelos |

As contagens descrevem o caminho executado pelo código. O ganho de tempo e as alocações efetivas dependem do JIT, da quantidade de máquinas ativas e da frequência de sincronização dos menus. Os testes de formação, carregamento de chunks, redstone, FE, insumos, catalisador e capacidade permanecem no caminho crítico. A confirmação de estrutura no tick de conclusão continua obrigatória. O NBT mantém os mesmos campos e os mesmos slots.

A revisão de retenção local encontrou `Abilities.VISION` com chaves fracas e limpeza explícita em logout e mudança de dimensão. A leitura do código não substitui uma captura de heap após uma sessão longa. O cache novo não mantém mundos, jogadores, entidades de bloco ou inventários.

## Verificação

- `python3 phase20-integration/tools/build_local.py --server ../../f21/baseline --probe`, a partir da worktree F22, compilou com `javac --release 21` contra NeoForge 21.1.269 e passou a validação do catálogo de 119 entradas e 81 lotes. O JAR da sonda é separado do JAR jogável.
- Antes dos mixins, a comparação binária com a entrega local da Fase 21 confirmou 1.000 entradas de recursos idênticas, incluindo dados, assets e metadados do mod. As diferenças de classes se restringem ao controlador e ao descritor do campo de inventário referenciado pelo menu.
- A sonda industrial verifica a rejeição de saída renomeada, espaço insuficiente por uma unidade, resíduo incompatível e retomada com espaço exato. O roteiro existente cobre os 81 lotes, AE2 → refinaria → Create, cabeçote adicional e restauração de progresso a partir de NBT.
- No dedicado do M5, a sonda passou pelos 81 lotes, pela matriz de 861 encaixes, pelo conflito Radial, por vácuo lunar, transferência AE2 e Create, cabo de FE do Mekanism e funil real. Falta medir uma base com muitas máquinas e contas autenticadas.

Os JARs locais mantêm a versão `0.21.1-dev` da base `77b9120`. Confira o hash do candidato em ambos os lados antes do ensaio. O JAR final inclui as compatibilidades da [Fase 22](FASE_22.md). A otimização das cópias no Replication fica optativa em cópias de teste. Use o SHA-256 do pacote final.
