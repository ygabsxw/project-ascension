# Diagnóstico de desempenho do cliente

Medido em 31/12/2026 no commit `778c156`, antes de qualquer mudança. O pack é o de `c135a3a`.

**Resumo.** Três bugs de mods explicam boa parte da espera, e nenhum tem relação com a placa de vídeo:

1. O Lightman's Currency gasta cerca de **35 s** da abertura (de ~195 s) procurando itens em uma lista sem índice.
2. O Farmer's Delight gasta **23 a 25 s** do JEI (de ~81 s) varrendo todos os itens do jogo a cada receita de tábua.
3. O Every Compat monta a lista completa dele para cada aba do criativo. Isso ocorre **duas vezes** na entrada: dentro do JEI e logo depois.

A tela não fica presa só durante o JEI. Aqui, foram ~81 s de JEI **mais ~28 s** depois dele.

## Como foi medido

- Máquina de nuvem: Linux, 4 núcleos, 16 GB de RAM, sem placa de vídeo. OpenGL por software (Mesa llvmpipe 25.2.8) em tela virtual (Xvfb), Java 21.0.13.
- Cliente `core` com 370 mods, mais uma [sonda de medição](../tests/desempenho/sonda) que fica fora do pacote. Modo offline.
- O perfil de CPU é do JFR. O resumo sai de `tests/desempenho/Perfil.java` e `tests/desempenho/resumo.py`.
- O JEI foi medido em um mundo local gerado pelo servidor do pack. Cliente e servidor juntos passaram de 16 GB e o sistema encerrou o cliente, duas vezes. O JEI faz o mesmo trabalho nos dois casos, mas em mundo local o servidor interno disputa CPU e memória.

**Limites.** Os segundos desta máquina não valem para o PC nem para o Mac. O que se aproveita é a causa e a proporção: no PC do dono, o JEI leva 51 a 57 s, com a mesma distribuição entre plugins. FPS, aparência e memória de vídeo **não foram medidos**. "Sem cache" quer dizer pasta nova; o sistema não foi reiniciado, então o disco pode estar em cache.

## Medições

| Medida | 1ª rodada | 2ª rodada |
|---|---:|---:|
| Até o menu, heap de 7 GB | 193,5 s (sem cache) | 202,5 s (com cache) |
| Recarga de recursos (F3+T) | 71,6 s | 72,7 s |
| Heap vivo no menu, após GC | 2.827 MiB | 2.826 MiB |
| Memória do processo no menu | 11,1 GB | 11,1 GB |
| Memória do processo após a recarga | 12,6 GB | 12,4 GB |
| JEI, em mundo local | 80,5 s | 81,4 s |
| Fim do JEI até o primeiro tick no mundo | 30,3 s | 28,3 s |
| Heap vivo no mundo, após GC | não medido | 5.738 MiB |
| Memória do processo no mundo | não medido | 12,6 GB |
| Abrir o inventário, 1ª e 2ª vez | não medido | 651 e 218 ms |

- A primeira rodada do menu usou o JFR ligado; a segunda, não. A diferença entre elas é ruído: **o cache do Every Compat não acelerou a segunda abertura** aqui.
- As rodadas do JEI usaram heap de 8 GB (com JFR) e 7 GB. Na de 8 GB o sistema encerrou o jogo no fim, por falta de memória, antes das outras medidas.
- O JEI mostrou 440.957 receitas em 607 categorias e 77.517 itens.

### JEI por plugin

| Fase | 1ª | 2ª | PC do dono |
|---|---:|---:|---:|
| Farmer's Delight | 23,3 s | 25,1 s | 14,7 a 16,3 s |
| Receitas `jei:minecraft` | 12,3 s | 11,7 s | 7,7 a 8,9 s |
| Ingredientes `jei:minecraft` | 11,5 s | 11,4 s | 7 a 7,7 s |
| `jei:internal` (receitas de tag) | 7,4 s | 7,6 s | 4 a 4,8 s |
| Just Enough Resources | 4,1 s | 3,3 s | 3 a 3,7 s |
| Interface e filtro de busca | 4,0 s | 4,6 s | cerca de 2 s |
| Create | 4,0 s | 3,4 s | 2,3 s |
| Twilight Forest | 2,6 s | 2,5 s | 1,9 s |

## Causas

### Abertura: Lightman's Currency, ~35 s

O ModernFix registra 45 a 48 s no evento que ajusta os modelos; 34,8 a 35,1 s são deste mod. A tela de carregamento espera por ele. O mesmo custo volta em cada recarga de recursos (23,7 s na recarga da primeira rodada).

`VariantProvider` guarda os itens e blocos sem variante em um `ArrayList` e chama `contains` a cada consulta. São mais de 100 mil entradas, então o custo cresce com o quadrado da quantidade. No perfil, 98,6% do tempo do mod está nesse método. Só 0,8% é carregar modelo. A mesma consulta roda também ao mostrar a dica de um item.

O mod ainda lê os modelos e estados de bloco de **todos** os mods para montar as próprias variantes, em segundo plano. Isso contraria os modelos sob demanda do ModernFix.

### JEI: Farmer's Delight, 23 a 25 s

A hipótese era "muitas receitas multiplicadas por ferramentas". **Não é isso.** As receitas de tábua que pedem uma habilidade ("machado", "pá") usam `ItemAbilityIngredient`, que cria uma pilha de cada item do jogo e testa a habilidade. Cada receita refaz a varredura, embora o resultado só dependa da habilidade.

### Ingredientes e abas: Every Compat, 63% da fase

O JEI monta todas as abas do criativo para listar os itens. Para **cada** aba, o Every Compat reúne os blocos de todos os módulos e madeiras, e só então descarta o que não é da aba dele. Em 436 de 691 amostras da fase, o tempo é dele.

### Depois do JEI: ~28 s

- **Copycats+**: ao receber a configuração do servidor, refaz todas as abas. Cerca de 13 s, e mais da metade é o mesmo custo do Every Compat.
- **MineColonies**: monta as receitas de trabalhadores para o JEI. Cerca de 8,5 s.

### Outros custos na entrada

- `jei:minecraft`: a maior parte são receitas de bigorna. O JEI simula a bigorna para cada par de item e encantamento. É trabalho real, não repetição.
- `jei:internal`: receitas de tag, 5.904 só de itens. Desligar esconderia receitas.
- Sophisticated Backpacks: ~6,5 s calculando as formas das mochilas na abertura.

### Memória e texturas

- O atlas de blocos tem 16384×8192 e ocupa ~714 MB com mipmaps. O de pinturas tem 8192×8192 e ocupa ~268 MB; quase tudo são pinturas do Jurassic Reborn. O jogo guarda outra cópia dos sprites na RAM. **No Mac a memória é compartilhada**, então as duas contam.
- O heap vivo no menu é de só 2,8 GB. O processo passa de 11 GB porque o Java ocupa o heap inteiro (7 GB aqui) e há ~4 GB fora dele. Dar mais heap aumenta o processo na mesma medida.
- Java: o cache de código compilado forçou coleta 5 vezes na primeira rodada e 2 na segunda. O limite padrão é de 240 MB.
- O jogo passou 36 s em pausas de GC na segunda rodada; 17 s foram as coletas forçadas pela sonda.

### Segundo plano e vídeo

- `Replication Calculator` recalcula o valor de ~70 mil itens em uma thread própria. No servidor de teste seguia rodando minutos depois do `Done`. No cliente só aparece em mundo local.
- Os padrões do pack já são contidos: 6 chunks, simulação 5, 60 FPS, dois trabalhadores do Sodium. Partículas, nuvens, mipmap e sombras de entidade seguem o padrão do jogo.
- Falling Leaves e Particular geram folhas caindo ao mesmo tempo.

## O que fazer

O ganho esperado é estimativa a partir das medições desta máquina. A Etapa 2 mede de novo.

| Problema | Evidência | Correção | Ganho esperado | Risco | Windows | Mac | Servidor |
|---|---|---|---|---|---|---|---|
| Lista do Lightman's Currency | 35 s de 45 s no evento de modelos | Script de cliente: mesma lista, com busca por hash | ~30 s por abertura e recarga | Médio: acessa um campo privado do mod; se falhar, segue o caminho lento | Sim | Sim | Não |
| Ferramentas do Farmer's Delight | 23 a 25 s; 100% das amostras na varredura | Script de cliente: uma lista por habilidade | ~22 s do JEI | Baixo: o campo é público pelo KubeJS | Sim | Sim | Não |
| Abas do Every Compat | 63% da fase de ingredientes e parte dos 28 s | Script de cliente: só monta na aba própria, só em multijogador | ~7 s no JEI e ~7 s depois | Médio | Sim | Sim | Não |
| Cache de código do Java | 5 coletas forçadas | `-XX:ReservedCodeCacheSize=400M` | A medir | Baixo | Sim | Sim | Não |
| Heap acima do necessário | 2,8 GB vivos no menu; 5,7 GB no mundo local | Ajuste por máquina | Memória do processo | Médio: heap curto aumenta as pausas | Sim | Sim | Não |
| Atlas de ~980 MB | Log do jogo | Mipmap menor como opção no Mac | Até ~180 MB por cópia do atlas de blocos | Baixo: distância fica mais granulada | Opcional | Sim | Não |
| Folhas em dobro | Configuração | Desligar no Particular, como opção | Não medido | Baixo | Opcional | Sim | Não |
| Receitas do MineColonies, Copycats+, bigorna, mochilas | 8,5 s, 13 s, ~8 s, 6,5 s | Só o autor do mod corrige | — | — | — | — | Proposta |
| Cálculo do Replication | Thread própria ocupada por minutos | Investigar no servidor | Não medido | — | — | — | Proposta |
