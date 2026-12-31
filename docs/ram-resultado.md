# Redução de memória do cliente

31/12/2026, branch `claude/ram`. Início do trabalho com o Opus 5.6 (esforço médio); medidor, rodadas e este relatório com o Sonnet 5.6 (esforço alto). Do Opus é só o reconhecimento: leitura da branch e dos documentos, e o começo do `pack.py prepare`.

**Resumo.** No mundo, a soma de RAM residente e swap do cliente caiu de **13,6 para 10,8 GiB** em média, com duas rodadas por configuração a 9216 MiB. O RSS médio subiu de 8.327 para 9.023 MiB nesse ambiente com paginação.
Só os argumentos do G1 reduziram a soma em 2,3 GiB. O script contabilizou 221 MiB de pixels liberados, sem ganho isolado conclusivo entre rodadas.
O servidor continua igual. **Falta confirmar RAM residente, carregamento e fluidez em máquina real sem swap.**

## Como foi medido

- Nuvem: 4 núcleos, OpenGL por software, contêiner limitado a **13,35 GiB**, cliente `core` com 370 mods, servidor local em modo offline, distância 6. Ferramentas em [tests/desempenho/ram](../tests/desempenho/ram), todas as linhas em [resultados.csv](../tests/desempenho/ram/resultados.csv).
- **Processo** é RSS + swap, lido sem forçar coleta. Apesar do nome, `menu_rss` e `mundo_rss` no CSV já incluem swap. Subtraia `menu_swap` ou `mundo_swap` para obter o RSS. “Heap reservado” indica o heap comprometido pela JVM (`getCommitted()`). As pausas são as de GC registradas no log, sem as coletas da sonda.
- A sonda lê o menu após 30 s e o mundo após 60 s. Mede o heap vivo com coleta ao final de cada roteiro, depois da recarga no menu ou do trajeto de 150 s e de mais 90 s parado no mundo.
- **Cliente e servidor não cabem juntos.** O cliente de 9216 MB chega a 14 GiB e o servidor precisa de mais de 4. Nas rodadas de mundo, parte dos dois foi para o swap (no cliente, 2 a 6 GiB). A memória continua válida; **tempos e pausas de mundo não servem para comparar**. O pedido era só o servidor no swap; não deu.
- As rodadas de **menu** rodam sem servidor e quase sem swap, com uma recarga de recursos (F3+T). É delas que saem as pausas.
- Aqui as texturas de vídeo ficam dentro do processo (cerca de 1 GiB). Num PC com placa, ficam na memória da placa.

## Antes e depois

Limite de 9216 MB. As duas rodadas aparecem como `1ª / 2ª`, em MiB.

"Final" é o que ficou recomendado: razões 10/30 mais o script das pinturas.

| Mundo | Base | Razões 10/30 | Razões + coleta a cada 60 s | **Final** |
|---|---:|---:|---:|---:|
| Processo | 14.091 / 13.664 | 10.885 / 12.142 | 12.105 / 11.384 | **11.242 / 10.787** |
| RSS residente | 8.190 / 8.464 | 8.819 / 8.900 | 9.085 / 9.147 | **9.080 / 8.966** |
| Swap | 5.901 / 5.200 | 2.066 / 3.242 | 3.020 / 2.237 | **2.162 / 1.821** |
| Heap reservado | 9.216 / 9.184 | 6.112 / 7.408 | 7.408 / 6.568 | **6.680 / 6.136** |
| Heap vivo | 4.666 / 4.664 | 4.666 / 4.663 | 4.675 / 4.662 | **4.668 / 4.660** |
| Pico do processo | 14.293 / 14.203 | 12.168 / 12.395 | 12.340 / 11.712 | **11.506 / 10.913** |
| Pausa máxima no carregamento, ms (com swap) | 1.364 / 708 | 656 / 227 | 838 / 261 | 701 / 946 |
| Pausa máxima na entrada, ms (com swap) | 3.680 / 1.639 | 199 / 855 | 1.086 / 460 | 584 / 882 |
| Pausa máxima jogando, ms (com swap) | 576 / 636 | 218 / 328 | 464 / 199 | 319 / 285 |
| Até o menu, s (com swap) | 241,0 / 258,6 | 276,8 / 205,7 | 235,2 / 228,9 | 193,5 / 216,4 |
| Da conexão ao mundo pronto, s (com swap) | 255,9 / 265,3 | 154,1 / 176,0 | 213,9 / 175,0 | 136,6 / 144,5 |

A queda média de 3.559 MiB em swap veio acompanhada de 696 MiB a mais residentes no conjunto final. A paginação impede atribuir as diferenças de velocidade aos ajustes.

No menu sem servidor, houve duas rodadas de cada ajuste isolado a 9216 MiB. A combinação final só foi medida no roteiro de mundo. Na primeira leitura do menu, o swap era zero em todas as rodadas abaixo.

| Menu | Base | Razões 10/30 | Só pinturas |
|---|---:|---:|---:|
| Processo no menu | 11.764 / 12.826 | 10.319 / 11.134 | 12.156 / 12.061 |
| Heap reservado no menu | 6.776 / 7.832 | 5.376 / 6.200 | 7.376 / 7.304 |
| Processo depois do F3+T | 14.556 / 14.503 | 12.542 / 14.022 | 14.037 / 14.401 |
| Heap reservado depois do F3+T | 8.976 / 9.032 | 6.976 / 8.400 | 8.976 / 9.136 |
| Heap vivo | 2.954 / 2.957 | 2.956 / 2.953 | 2.958 / 2.957 |
| Pausa máxima no carregamento, ms | 220 / 331 | 297 / 254 | 463 / 303 |
| Pausa somada no carregamento, s | 7,3 / 8,5 | 10,3 / 9,8 | 8,6 / 7,6 |
| Até o menu, s | 148,2 / 197,2 | 204,5 / 186,1 | 163,6 / 144,8 |

Com as razões, o RSS médio do menu caiu 1,53 GiB. O Java registrou 261 e 178 pausas de GC contra 125 e 128 na base. A soma média aumentou de 7,94 para 10,03 s. O menu demorou 172,7 s na base e 195,3 s com as razões, em média. A diferença ficou dentro da variação da base. Ainda pode haver regressão.

**Variação.** Rodadas iguais diferiram em até 1,2 GiB no mundo e 1,4 GiB no menu. O ganho no mundo (2,8 GiB no Final, 2,3 só com as razões) passa disso. A diferença entre os dois não dá para atribuir: as pinturas são só 0,2 GiB. No menu depois do F3+T, o ganho é menor e não se repete bem.

**Coleta periódica:** não mostrou ganho além das razões. Ficou de fora.

## Limite de heap menor

Só no menu. Heap vivo de 2,9 GiB, nenhuma falta de memória.

| Limite | Rodadas | Processo no menu | Depois do F3+T | Pausa máxima / somada no carregamento |
|---|---:|---:|---:|---:|
| 9216 (base) | 2 | 11.764 / 12.826 | 14.556 / 14.503 | 220–331 ms / 7,3–8,5 s |
| 7168 | 1 | 11.544 | 12.806 | 292 ms / 8,7 s |
| 6144 | 2 | 11.101 / 11.139 | 11.575 / 11.884 | 266–336 ms / 8,3–8,5 s |
| 5120 | 1 | 10.040 | 10.774 | 260 ms / 8,8 s |

No mundo o heap vivo é de 4,6 GiB, e **nenhum limite menor foi testado no mundo**. Não recomendo 5120. Os ganhos acima não entram na conta do mundo.

## Pinturas

O script fecha os pixels das 394 pinturas paradas depois do envio para a placa.

- Medido dentro de uma rodada: o processo foi de 10.852 para 10.670 MiB (−182) em 7 s, com o heap ainda crescendo. O script conta 221 MiB.
- Comparando rodadas inteiras (duas com o script), o ganho **some na variação**.
- Capturas normais de pinturas, água, fogo, portal e fogueiras com o script ligado: na entrada, depois do F3+T e depois de trocar o mipmap. O log mostra o script rodando de novo a cada recarga, sem erro. Os pixels das pinturas não são lidos por Supplementaries, Hybrid Aquatic, Twilight Forest nem SuperMartijn642 Core, os mods que citam o atlas.
- Os atlas de blocos ficaram de fora: não auditei quem lê pixel depois.

## Do que é feito o que está fora do heap

Na rodada de diagnóstico com NMT, a diferença entre a soma de RSS e swap (13.565 MiB) e o heap comprometido (9.040 MiB) foi de **4.525 MiB**. É uma aproximação, pois o heap comprometido pode incluir páginas ainda sem uso. A sonda já havia solicitado o fechamento das cópias das pinturas no menu.

| Parte | MiB | Como sei |
|---|---:|---|
| Classes (metaspace e espaço de classes) | 1.067 | NMT |
| Símbolos | 261 | NMT |
| Coletor de lixo | 246 | NMT |
| Código compilado | 150 | NMT |
| Threads, NMT e outros da JVM | 102 | NMT |
| Texturas de vídeo por software | ~1.050 | **Estimado** pelos atlas (blocos 16384×8192, pinturas 8192×8192). Com placa, sai do processo |
| Cópias dos sprites na RAM | até ~900 | Estimativa. Os 221 MiB de pinturas foram contabilizados à parte antes da leitura do mundo |
| Sobra | ~750 ou mais | Depende das estimativas acima. Possíveis fontes incluem buffers do Sodium, bibliotecas nativas e áudio. O alocador do Linux segurava ~200 MiB livres |

O medidor do LWJGL (`DebugAllocator`), que detalharia a sobra, **derruba o jogo** com este pack e não foi usado.

## Configuração recomendada

Teste primeiro só os dois argumentos do G1 no launcher do cliente, com o limite atual. Depois compare com o script das pinturas. O LEIA-ME traz um perfil geral de 10.240 MiB para 32 GB e dois argumentos adicionais da etapa anterior. Essa combinação ficou fora da medição.

**PC de 32 GB** (limite atual do dono):

```
-Xmx9216m -Xms256m -XX:MinHeapFreeRatio=10 -XX:MaxHeapFreeRatio=30
```

**Mac de 16 GB** (proposta sem teste, com o limite de 8704 MiB do perfil existente):

```
-Xmx8704m -Xms256m -XX:MinHeapFreeRatio=10 -XX:MaxHeapFreeRatio=30
```

- Se o launcher já define a memória por controle deslizante, cole só `-XX:MinHeapFreeRatio=10 -XX:MaxHeapFreeRatio=30`.
- A memória mínima precisa ficar pequena. Se for igual à máxima, não há o que devolver.
- `-XX:+UseStringDeduplication -XX:ReservedCodeCacheSize=400M`, da [otimização anterior](otimizacao-resultado.md), podem continuar. O efeito delas na memória não foi medido.
- Com `-Xmx7168m`, uma rodada de menu na nuvem usou 12.806 MiB após a recarga. O efeito no Mac e no mundo ainda é desconhecido.

| Mudança | Onde | Como voltar atrás |
|---|---|---|
| Razões do heap | Argumentos do Java de cada jogador | Apagar os dois argumentos |
| Script das pinturas | Pacote do cliente, `kubejs/client_scripts/03_ascension_pinturas.js` | Apagar o arquivo |

## O que entrou no pack

Script das pinturas e texto do `ajustes/LEIA-ME.txt`, além de `PERFORMANCE.md`, `CHANGELOG.md` e `PROGRESS.md`. `python3 tests/release.py` e `pack.py check` nos quatro perfis passaram. O ZIP do servidor comparado com o de `4d5080f` só muda no `CHANGELOG.md`. O cliente medido entrou nesse servidor.

## Não ligados

| Opção | Por quê |
|---|---|
| `mixin.perf.clear_mixin_classinfo` (ModernFix) | O próprio mod avisa que pode quebrar mods |
| `useSmallThreadingDetector` (FerriteCore) | O autor avisa de travamentos raros |
| `compactFastMap` (FerriteCore) | O autor avisa que é mais lenta |

## Propostas (mods novos, nada aplicado nem testado)

| Mod | Versão para 1.21.1 NeoForge | Licença | O que traz | Ressalva |
|---|---|---|---|---|
| [Saturn](https://modrinth.com/mod/saturn) | `mc1.21.1-0.1.5` (30/01/2025) | LGPL-3.0 | Evita alocações pequenas (IA de mobs, sons de queda, espera de itens, DataFixer), um cache de temperatura de bioma e o detector de threads dos chunks | O detector de threads é a mesma área da opção do FerriteCore que não ligamos. Ganho provável pequeno |
| [Put A Plug In It!](https://modrinth.com/mod/put-a-plug-in-it) | `neoforge-1.21.1-1.4.2` (22/12/2026), exigido no cliente | LGPL-3.0 ou posterior | Corrige vazamentos (ao sair do mundo, em JEI, Jade, GeckoLib e dezenas de mods) e tem relatório `/papi leak report` | Mexe em muitos mods. Serve para sessões longas, que não medi |

Não encontrei incompatibilidade declarada com Sable, Sodium, Iris, Veil, ModernFix ou FerriteCore, mas não li os rastreadores de problemas dos dois projetos.

## Não testado

Windows, Mac, placa de vídeo real, FPS, travadinhas no mundo sem swap, sessão longa, servidor da equipe, limite menor no mundo, ZGC, `UseStringDeduplication`, `ReservedCodeCacheSize` e a cópia dos sprites de blocos. ZGC e as duas opções ficaram por último na ordem do dono, e não coube.

O teste usou um servidor local montado do código desta branch, cujos arquivos de servidor são os de `4d5080f`. Foram cerca de 6 horas de máquina, uma a mais que o alvo.

STATUS: PARCIAL, porque as razões e o script estão medidos e no lugar, mas as pausas de mundo foram medidas com swap (não dá para afirmar que as travadinhas não pioram), o limite menor só foi testado no menu, ZGC ficou de fora e nada foi testado em Windows, Mac ou placa real.
