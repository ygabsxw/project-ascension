# Fase 22 · Memória, GC e diagnóstico

Use Minecraft 1.21.1, NeoForge 21.1.269 e Java 21 da arquitetura da máquina. Confirme `os.arch=aarch64` no M5 e `os.arch=amd64` nos PCs listados com `java -XshowSettings:properties -version`. O JDK fornece `jcmd` para as leituras opcionais da JVM. O launcher pode continuar usando o runtime Java 21 apropriado.

## Perfis de memória

| Alvo | Perfil no gerador | Heap inicial / máximo | Coletor |
|---|---|---:|---|
| Mac M5 · 16 GB unificados | `mac-m5-16` | 2.048 / 8.704 MiB | G1 |
| Legion i9/RTX 4070 Laptop · 16 GB | `legion-4070-16` | 2.048 / 8.704 MiB | G1 |
| Desktop GTX 1650 Super · 16 GB | `desktop-1650s-16` | 2.048 / 8.704 MiB | G1 |
| Desktop RTX 5060 · 32 GB | `desktop-5060-32` | 2.048 / 9.216 MiB | G1 |
| Dedicado · 2 jogadores | `servidor-2` | 2.048 / 8.192 MiB | G1 |
| Dedicado · até 4 jogadores | `servidor-4` | 2.048 / 9.216 MiB | G1 |

São pontos de partida. Em 16 GB, reproduzem o heap da 0.9.1. A referência de dois jogadores usa o heap do teste dedicado de `7b7886a`. Quatro jogadores simultâneos ainda precisam de ensaio. No Mac, a GPU usa a mesma memória do Java e do sistema. No Windows, monitore também a memória dedicada da GPU no Gerenciador de Tarefas, especialmente na GTX 1650 Super de 4 GB. Use o mesmo perfil de memória ao alternar presets gráficos durante um teste de vídeo. Evite executar cliente e dedicado juntos numa máquina de 16 GB durante o A/B.

O cliente conserva as opções `UseStringDeduplication` e `ReservedCodeCacheSize=400M` da otimização anterior. O dedicado começa com G1 e heap configurado. O gerador só imprime argumentos. No Prism, mantenha `-Xms` e `-Xmx` nos controles de memória da instância e cole o resultado de `--launcher` nos argumentos adicionais de Java. Em outros launchers com controle único, configure o máximo e mantenha o mínimo gerenciado pelo launcher. No dedicado descartável, ajuste as linhas correspondentes em `user_jvm_args.txt`. Preserve os outros parâmetros do ambiente e mantenha uma única seleção de coletor e uma única configuração de heap.

```sh
python3 tools/f22_memory.py args mac-m5-16 --launcher --recording gc --json
python3 tools/f22_memory.py args legion-4070-16 --launcher --recording gc
python3 tools/f22_memory.py args servidor-2 --recording gc
```

No Windows, use `py -3` no lugar de `python3`, se necessário. `--json` informa os valores de heap destinados aos controles do launcher. Sem `--recording`, a saída traz só os argumentos de operação. O log rotativo `f22-gc.log` fica no diretório de trabalho da JVM. Separe os arquivos por rodada após encerrar normalmente e confira se a primeira parte continua disponível antes de calcular resultados do arranque.

### Experimento no M5 com a reserva do G1

Com Core 0.21.1-dev, testamos o mesmo heap de 8.704 MiB com a reserva do G1 em 20%. O G1 usa essa reserva no cálculo adaptativo de quando começar o trabalho de recuperação. [Guia de G1 do Java 21](https://docs.oracle.com/en/java/javase/21/gctuning/garbage-first-garbage-collector-tuning.html)

No ensaio curto em foco, a execução terminou sem Full GC. O 1% low do voo foi de 2,23 para 7,03 FPS, com mais pausas curtas e mais quadros acima de 50 ms. O pico de footprint ficou em 14.699 MiB ante 14.799 MiB, e o pico de RSS subiu de 5.143 para 5.234 MiB. O ensaio prolongado de 12 minutos por configuração confirmou a ausência de Full GC com a reserva de 20%, ante uma coleta completa de 4,09 s no padrão. Registrou mais pausas acumuladas e piores 1% lows, sob mais swap do sistema. Mantivemos o G1 padrão e a opção experimental para investigar Full GC por falhas de evacuação. [Relatório do ensaio prolongado](FASE_22.md#ensaio-prolongado-do-g1-no-m5)

```sh
python3 tools/f22_memory.py args mac-m5-16 --launcher --collector g1-reserva-20 --recording gc
```

## Roteiro curto para A/B no macOS e no Windows

1. Use duas instâncias descartáveis com a mesma revisão do lock/overlay, Java 21, shader, resolução, perfil DH, estado de cache, seed, cópia de mundo e mesmas opções gráficas. Anote configuração, hora, GPU e pressão global antes do teste. Em ambos, aqueça a mesma cena pelo mesmo tempo.
2. Comece com G1. Compare, com o mesmo máximo, `--collector g1-10-30`. Mantenha os argumentos adicionais do launcher iguais. Agende uma rodada ZGC com `--collector zgc-geracional` só depois de ter um G1 estável, com cenário e limite iguais. O ZGC geracional troca trabalho por pausas curtas. Compare CPU, pressão total e frame times. A contagem de fases de pausa do ZGC e a contagem de pausas G1 têm semânticas diferentes. Compare também os bloqueios de alocação do ZGC na coluna `zgc_allocation_stall_ms`.
3. Se precisar reduzir o heap, faça um ensaio separado de `--heap-gib 8`. Trate 7 e 6 GiB como degraus experimentais dentro do mundo, começando por 7 GiB apenas se 8 estiver estável e com folga de GC. Experimente `--heap-gib 9` se G1 indicar falta de heap e ainda houver folga de memória do sistema. Em launchers com controles próprios, mude também o máximo conforme a saída `--launcher --json`.
4. Cronometre JVM → menu e Clique em Entrar → mundo interativo. Guarde a linha `Starting JEI took`. Faça amostras no menu, após JEI, após exploração, ao voltar de outra dimensão, após sair do mundo e após entrar novamente. Repita a troca e o retorno com o mesmo intervalo e observe a tendência. Compare a base estática, cidade, veículo e exploração de chunks separadamente. Repita somente as rodadas que mudariam a escolha ou que tiveram anomalias de foco, cache ou pressão.
5. No dedicado, use as mesmas cópias do mundo e meça sem jogadores, com dois nas bases e explorando em regiões distintas, depois com quatro quando disponíveis. Anote Spark TPS/MSPT com os jogadores em ação e o tempo de conclusão de `save-all flush` e `stop`. No macOS, prefira JFR para amostragem de pilhas. O Spark nativo causou um SIGSEGV local anterior em `ThreadFilter::accept` dentro de `libasyncProfiler`. A coleta de TPS/MSPT e a amostragem nativa usam caminhos diferentes.
6. Interrompa o ensaio de heap reduzido diante de OOM, Full GC repetido durante gameplay, piora persistente de frame times ou pressão elevada do sistema. Use a configuração estável anterior ao reabrir a cópia. No Mac, registre a cor de pressão e o uso do swap no Monitor de Atividade. Registre a diferença entre início e fim. No Windows, registre memória em uso, disponível, comprometida e uso da GPU. Um pico de heap de curta duração pode ocorrer sem regressão de fluidez.

### Comandos de diagnóstico

```sh
python3 tools/f22_memory.py snapshot PID
python3 tools/f22_memory.py snapshot PID --jcmd /caminho/do/jdk-21/bin/jcmd
python3 tools/f22_memory.py summary --gc f22-gc.log.0 f22-gc.log --game-log logs/latest.log
python3 tools/f22_memory.py summary --gc f22-gc.log --since 300 --until 600
python3 tools/f22_memory.py summary --frames captura.csv
```

Substitua `PID` pelo PID Java da instância descartável. No Windows, passe o caminho para `jcmd.exe` entre aspas. Forneça somente os segmentos GC de uma rodada. A janela de uptime é inclusiva no início e exclusiva no fim. Os limites do comando são em segundos e aceitam logs com as colunas JVM `uptime` ou `uptimemillis`. `snapshot` apresenta RSS em macOS/Linux e working set, bytes privados e paginação total do sistema no Windows. No macOS, o coletor também lê o footprint físico e a contagem acumulada de page-ins quando disponíveis. O footprint é a carga de memória atribuída pelo kernel ao processo. Pode incluir memória comprimida e difere da quantidade de páginas atualmente residentes. O RSS do processo e o swap de todo o sistema têm escopos diferentes. Seu somatório atribuiria a paginação de outras aplicações ao jogo. Heap comprometido pode conter páginas ainda sem residência. Heap usado pós-pausa do G1 é uma aproximação dependente da fase do coletor. Para retenção, olhe a tendência após ciclos completos em estados equivalentes, sem inserir coletas forçadas nas rodadas.

Os tempos de safepoint e de GC podem se sobrepor. Compare as colunas separadamente. O `Done` interno do servidor e o tempo de parede desde a criação do processo são medidas diferentes. Para frames, use um CSV `frame_ms` com o intervalo entre quadros do mesmo ponto de coleta. No Windows, um CSV PresentMon com `MsBetweenPresents` e `ProcessID` exige `--frame-pid PID`. Restrinja o CSV à cadeia de apresentação da janela do jogo. Se a captura OpenGL estiver vazia, use uma fonte que meça cada quadro do jogo e registre qual fonte usou. O 1% low é o inverso do tempo médio do 1% de quadros mais lentos. Compare amostras de duração equivalente e preserve a resolução física, inclusive a escala Retina.

Faça uma rodada separada de diagnóstico com `--recording diagnostico`, que acrescenta NMT e JFR a GC/safepoint. Use uma pasta de trabalho por rodada. NMT cobre categorias internas da JVM como heap, classes, compilador, threads e código. Alocações de bibliotecas externas e uso da GPU exigem métricas próprias. JFR estima alocações e amostra execução. Um método que aloca bastante pode liberar tudo após a operação. Use os nomes no perfil para localizar o ponto de trabalho antes de alterar mods, caches ou scripts. NMT, JFR e a coleta de frames também geram carga.

```sh
jfr summary f22.jfr
jfr view allocation-by-class f22.jfr
jfr view allocation-by-site f22.jfr
jfr view hot-methods f22.jfr
jfr view native-memory-committed f22.jfr
jcmd PID VM.native_memory baseline
jcmd PID VM.native_memory summary.diff scale=MB
```

Encerre normalmente para finalizar o JFR. Se a JVM ainda estiver viva mas o jogo travado, tente `jcmd PID Thread.print -l` e `jcmd PID JFR.dump filename=f22-trava.jfr` em outro terminal. Guarde os artefatos localmente. Logs de falha nativa e JFR podem conter argumentos de execução, caminhos e detalhes da máquina.

## Evidência reaproveitada e limites

- A otimização de Lightman's Currency, Farmer's Delight e Every Compat consta da base `1511090` no script `02_ascension_desempenho.js`. No Linux com OpenGL por software, a etapa JEI do cenário local caiu de 80–91 para 50–54 s. O teste preservou as listas comparadas de itens e categorias, com as variações documentadas de poção e reciclagem. [Resultado da otimização](otimizacao-resultado.md)
- No Linux da `origin/claude/ram`, a média de RSS + swap no mundo caiu de 13,6 para 10,8 GiB com G1 10/30 e liberação de pinturas. O RSS subiu de 8.327 para 9.023 MiB e havia paginação intensa. No menu sem swap, G1 10/30 reduziu RSS médio em cerca de 1,53 GiB, com mais pausas. A variação entre rodadas ocultou a contribuição isolada das pinturas. A Fase 22 expõe as razões para A/B e mantém o script de pinturas fora da instalação. Limites de 6 e 7 GiB só chegaram ao menu na rodada histórica. Consulte `git show origin/claude/ram:docs/ram-resultado.md`.
- Os registros locais do M5 de 30/12 em `dist/perf-mac/benchmark` mostram footprint de 13,6 e 13,3 GiB e swap de sistema de 3.432,50 e 2.291,38 MiB após JEI. As duas rodadas tiveram 25 Full GCs cada. A etapa JEI levou 121,38 e 86,94 s, com mudanças além do heap. Foco, rota, paginação e encerramento diferiram. Os frame times gravados em 2120×1360 não sustentam uma comparação de performance. Uma cópia de `profile.jfr` terminou truncada no crash e a outra tem zero bytes. As gravações parciais `loading.jfr` e `boot-only.jfr` abriram com o `jfr` do Temurin 21. Na gravação de arranque original, `ArrayList.indexOfRange` concentrou 15,00% das amostras Java e `byte[]` concentrou 20,74% da pressão de alocação estimada. Das 1.569 amostras de `ArrayList.indexOfRange`, 1.568 têm `VariantProvider.get` do Lightman’s Currency na pilha. É o ponto que já recebeu o atalho da 0.9.1. A retenção exige acompanhar o tamanho do heap ao longo de uma sessão.
- No relatório `hs_err_pid21935.log` dessa rodada, a pilha e os comentários do código compilado ligam `Worker-Main-9` → indexação de tooltips da aba criativa → `FlightCompatTooltipHandler.onItemTooltip:67` → consulta GLFW de Shift via `glfwGetKey`. O JAR no lock, Create: Flight Control `0.9.1`, faz uma única chamada a `Screen.hasShiftDown` nesse handler. O mixin cliente permite a consulta só na thread de renderização. No worker, usa a apresentação normal sem Shift. O cliente ainda precisa exercitar duas entradas consecutivas na mesma JVM no mundo e conferir a dica expandida de um item compatível com Shift pressionado. O crash foi no caminho de tooltip. Falhas de Rapier exigem uma reprodução separada. [Correção do cliente](../ascension-core/src/main/java/br/ascension/core/compat/FlightTooltipMixin.java)
- Saturn e Put A Plug In It! ficaram de fora desta rodada. Há versões para NeoForge 1.21.1 de [Saturn](https://www.curseforge.com/minecraft/mc-mods/saturn) e [Put A Plug In It!](https://www.curseforge.com/minecraft/mc-mods/put-a-plug-in-it/files/all). Nenhuma rodada local demonstrou que acrescentar outro conjunto de mixins resolve um vazamento do pack. Primeiro localize retenção reproduzível após mudar de mundo e confirme o alvo que justifica o mixin adicional. Os resultados históricos não estabeleceram compatibilidade com Windows, Apple Silicon e Ascension Core em conjunto.
- O gerador e os parsers passaram em sete testes. G1, G1 10/30 e ZGC geracional produziram logs GC e gravações JFR legíveis numa carga sintética de alocação em Temurin 21.0.13.1 ARM64. A coleta RSS/swap do macOS foi verificada no shell de teste. O mixin compilou isoladamente para Java 21 contra as classes cliente de NeoForge 21.1.269 e Sponge Mixin 0.8.7. A carga sintética confirma os formatos e a disponibilidade de flags e coletores. O efeito no FPS, GC e estabilidade da campanha em Windows e macOS depende do teste em jogo.
