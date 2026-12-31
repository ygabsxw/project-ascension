# Redução de memória do cliente

31/12/2026, branch `claude/ram`. Início do trabalho com o Opus 5.6 (esforço médio); medidor, rodadas e este relatório com o Sonnet 5.6 (esforço alto). Do Opus é só o reconhecimento: leitura da branch e dos documentos, e o começo do `pack.py prepare`.

**Resumo.** No mundo, o processo do cliente caiu de **13,6 para 10,8 GiB** (médias de duas rodadas, limite de 9216 MB), sem tirar nada do jogo.
Quase tudo vem de dois argumentos do Java que fazem o cliente devolver memória; um script ainda libera a cópia das pinturas na RAM (221 MiB).
Nada muda no servidor, e **nada foi testado em Windows, Mac ou placa de vídeo real**.

## Como foi medido

- Nuvem: 4 núcleos, OpenGL por software, contêiner limitado a **13,35 GiB**, cliente `core` com 370 mods, servidor local em modo offline, distância 6. Ferramentas em [tests/desempenho/ram](../tests/desempenho/ram), todas as linhas em [resultados.csv](../tests/desempenho/ram/resultados.csv).
- **Processo** é RSS + swap, lido sem forçar coleta. O heap vivo é lido depois, com coleta.
- **Cliente e servidor não cabem juntos.** O cliente de 9216 MB chega a 14 GiB e o servidor precisa de mais de 4. Nas rodadas de mundo, parte dos dois foi para o swap (no cliente, 2 a 6 GiB). A memória continua válida; **tempos e pausas de mundo não servem para comparar**. O pedido era só o servidor no swap; não deu.
- As rodadas de **menu** rodam sem servidor e quase sem swap, com uma recarga de recursos (F3+T). É delas que saem as pausas.
- Aqui as texturas de vídeo ficam dentro do processo (cerca de 1 GiB). Num PC com placa, ficam na memória da placa.

## Antes e depois

Limite de 9216 MB. As duas rodadas aparecem como `1ª / 2ª`, em MiB.

"Final" é o que ficou recomendado: razões 10/30 mais o script das pinturas.

| Mundo | Base | Razões 10/30 | Razões + coleta a cada 60 s | **Final** |
|---|---:|---:|---:|---:|
| Processo | 14.091 / 13.664 | 10.885 / 12.142 | 12.105 / 11.384 | **11.242 / 10.787** |
| Heap reservado | 9.216 / 9.184 | 6.112 / 7.408 | 7.408 / 6.568 | **6.680 / 6.136** |
| Heap vivo | 4.666 / 4.664 | 4.666 / 4.663 | 4.675 / 4.662 | **4.668 / 4.660** |
| Pico do processo | 14.293 / 14.203 | 12.168 / 12.395 | 12.340 / 11.712 | **11.506 / 10.913** |
| Pausa máxima no carregamento, ms (com swap) | 1.364 / 708 | 656 / 227 | 838 / 261 | 701 / 946 |
| Pausa máxima na entrada, ms (com swap) | 3.680 / 1.639 | 199 / 855 | 1.086 / 460 | 584 / 882 |
| Pausa máxima jogando, ms (com swap) | 576 / 636 | 218 / 328 | 464 / 199 | 319 / 285 |
| Até o menu, s (com swap) | 241 / 259 | 277 / 206 | 235 / 229 | 194 / 216 |
| Da conexão ao mundo pronto, s (com swap) | 256 / 265 | 154 / 176 | 214 / 175 | 137 / 145 |

A base paginou mais (5 a 6 GiB, contra 2 a 3), e isso explica as pausas e a entrada piores nela. **Não conte como ganho de velocidade.**

No menu, só a base e as razões foram medidas:

| Menu | Base | Razões 10/30 |
|---|---:|---:|
| Processo no menu | 11.764 / 12.826 | 10.319 / 11.134 |
| Processo depois do F3+T | 14.556 / 14.503 | 12.542 / 14.022 |
| Heap reservado depois do F3+T | 8.976 / 9.032 | 6.976 / 8.400 |
| Heap vivo | 2.954 / 2.957 | 2.956 / 2.953 |
| Pausa máxima no carregamento, ms | 220 / 331 | 297 / 254 |
| Pausa somada no carregamento, s | 7,3 / 8,5 | 10,3 / 9,8 |
| Até o menu, s | 148 / 197 | 204 / 186 |

**O que ficou pior:** com as razões, o Java coleta mais no carregamento (no menu, 261 e 178 coletas, contra 125 e 128) e soma 1 a 3 s a mais de pausa. O tempo até o menu variou demais entre rodadas iguais para dizer se mudou.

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

Uma rodada de diagnóstico no mundo, com NMT. Processo de 13.565 MiB, heap reservado de 9.040: **4.525 MiB fora do heap**.

| Parte | MiB | Como sei |
|---|---:|---|
| Classes (metaspace e espaço de classes) | 1.067 | NMT |
| Símbolos | 261 | NMT |
| Coletor de lixo | 246 | NMT |
| Código compilado | 150 | NMT |
| Threads, NMT e outros da JVM | 102 | NMT |
| Texturas de vídeo por software | ~1.050 | **Estimado** pelos atlas (blocos 16384×8192, pinturas 8192×8192). Com placa, sai do processo |
| Cópias dos sprites na RAM | até ~900 | **Estimado**; das pinturas, 221 medidos |
| Sobra | ~750 | Buffers do Sodium, bibliotecas nativas, áudio. O alocador do Linux segurava ~200 MiB livres |

O medidor do LWJGL (`DebugAllocator`), que detalharia a sobra, **derruba o jogo** com este pack e não foi usado.

## Configuração recomendada

Só mudam argumentos no launcher do cliente.

**PC de 32 GB** (limite atual do dono):

```
-Xmx9216m -Xms256m -XX:MinHeapFreeRatio=10 -XX:MaxHeapFreeRatio=30
```

**Mac de 16 GB:**

```
-Xmx8704m -Xms256m -XX:MinHeapFreeRatio=10 -XX:MaxHeapFreeRatio=30
```

- Se o launcher já define a memória por controle deslizante, cole só `-XX:MinHeapFreeRatio=10 -XX:MaxHeapFreeRatio=30`.
- A memória mínima precisa ficar pequena. Se for igual à máxima, não há o que devolver.
- `-XX:+UseStringDeduplication -XX:ReservedCodeCacheSize=400M`, da [otimização anterior](otimizacao-resultado.md), podem continuar. O efeito delas na memória não foi medido.
- No Mac, se faltar memória, `-Xmx7168m` baixa o pico da recarga. **Testado só no menu.**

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
