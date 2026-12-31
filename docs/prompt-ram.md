# Prompt: reduzir a memória do cliente sem tirar mods

## Ajuste do dono (vale sobre o resto deste documento)
Por causa da cota, o trabalho começou no Opus 5.6 (esforço médio) e segue no Sonnet 5.6 (esforço alto). Uma sessão só, mesmo alvo de medição. Ordem de prioridade:
1. G1 devolvendo memória com o limite atual (9216m): `MinHeapFreeRatio`/`MaxHeapFreeRatio` e coleta periódica.
2. Limite de heap menor.
3. O que ocupa os ~4 GB fora do heap.
4. Cópia das pinturas na RAM.
5. `UseStringDeduplication` e `ReservedCodeCacheSize`, só se sobrar cota.
6. ZGC por último, só se sobrar cota.

**Não ligar** `mixin.perf.clear_mixin_classinfo`, `useSmallThreadingDetector` nem `compactFastMap`: entram só como nota no relatório. O `docs/ram-resultado.md` diz qual modelo fez cada parte.

Você trabalha sozinho na nuvem, em português, só na branch `claude/ram`. Pedido do dono: "veja como melhorar o consumo de RAM sem tirar mods". Leia antes `docs/otimizacao-diagnostico.md`, `docs/otimizacao-resultado.md` e `Project_Ascension_Documentacao/PERFORMANCE.md`. Não refaça o que já está lá.

## Objetivo
Reduzir a memória do **processo** do cliente (não só o heap), sem remover mod, item, receita, missão ou textura, e sem piorar travadinhas nem carregamento. Quem joga entra em **servidor**: o caso principal é multijogador, sem servidor interno.

- PC do dono: 32 GB, RTX 5060 Ti de 16 GB (confirmado). Hoje roda com `-Xmx9216m -Xms256m` e mais nada.
- Mac Apple Silicon de 16 GB, memória dividida com o vídeo.

## Limites
1. Nunca altere `main` nem `integracao/atualizacao-0.9.1`. Sem PR, sem GitHub Actions, sem force push. Não mude rede nem ambiente.
2. O cliente precisa continuar entrando no servidor que está no ar, sem mudar nada nele.
3. Mod novo é só proposta. Pode medir em cópia separada, sem pôr no pack.
4. Não invente opção nem ganho. Separe medido, estimado e não testado. Diferença menor que a variação entre rodadas não é ganho.
5. **Cota curta.** Sem subagentes. Leia só o necessário. Um script roda a fila inteira em segundo plano; espere com checagens espaçadas e leia só o resumo, nunca o log inteiro. Commit e push a cada etapa. Alvo: até 5 horas de máquina. Se faltar tempo, corte pela ordem do fim da tabela e diga o que cortou.

## Já conferido (não pesquise de novo)
Lido em `-XX:+PrintFlagsFinal` do Java que o CurseForge usa (Microsoft OpenJDK 21.0.13.1):
- `UseCompactObjectHeaders` **não existe** no Java 21. Cabeçalho compacto fica fora.
- `MinHeapFreeRatio` 40, `MaxHeapFreeRatio` 70, `G1PeriodicGCInterval` 0 (desligado). Com 70%, 5,5 GB vivos permitem um heap de 18 GB: o G1 nunca devolve. É a hipótese a testar.
- `SoftMaxHeapSize` existe, mas no Java 21 o G1 a ignora; vale para o ZGC.
- O ZGC desliga `UseCompressedOops`. O heap vivo deve **crescer**; confirme com número.
- `ReservedCodeCacheSize` padrão 240 MB; `UseStringDeduplication` desligado.
- ModernFix 5.29.2: das opções de memória, só `mixin.perf.clear_mixin_classinfo` está desligada ("pode quebrar mods"). `dynamic_resources` já está ligada, e as demais já vêm ligadas.
- FerriteCore 7.0.3: desligadas `compactFastMap` (mais lenta) e `useSmallThreadingDetector` (o autor avisa de travamentos raros: meça se sobrar tempo, não recomende).
- Every Compat no cliente já usa `CACHED` (disco), que evita guardar as texturas geradas na RAM.

## Etapa 1: medidor
Reaproveite a sonda e o `resumo.py`. Grave em `tests/desempenho/ram/` um script que recebe nome, argumentos de Java e mudanças de config, roda o cliente e escreve uma linha de resultado em CSV.
- **Cuidado:** o passo `memoria` da sonda chama `System.gc()` antes de ler o processo, e isso muda o tamanho do heap. Crie um passo que lê o processo **sem** GC. Leia primeiro o natural, depois o heap vivo.
- Por rodada: tempo até o menu; tempo da entrada ao mundo estável; processo no menu e no mundo (parado 60 s, sem GC); pico; heap reservado e heap vivo; pausa máxima, soma e quantidade, sem as coletas da sonda, por `-Xlog:gc*,safepoint`. No ZGC, conte também `Allocation Stall`.
- Meça as pausas em fases: carregamento, entrada e **jogando**. Para "jogando", mova o jogador pelo console do servidor por 2 a 3 minutos, no mesmo trajeto em todas as rodadas.
- Aqui o OpenGL é por software: **as texturas de vídeo ficam dentro do processo**. Estime essa parcela (atlas nos logs, `smaps`) e separe do que existe também num PC com placa.
- Cliente e servidor dividem 16 GB. Suba o servidor com pouco heap, distância mínima e mundo já gerado. Se o ambiente deixar, use swap só para o servidor. Se 9216 MB não couber junto, meça essa configuração no menu e use a maior que couber como base no mundo, dizendo isso. Não esconda texturas nas rodadas da tabela.
- Prove o medidor com duas rodadas iguais e registre a variação antes de comparar.

## Etapa 2: do que são os ~4 GB fora do heap
Uma rodada só de diagnóstico, fora da tabela: `-XX:NativeMemoryTracking=summary` com `jcmd VM.native_memory` no menu e no mundo. O NMT **não vê** o que o LWJGL aloca (sprites, buffers do Sodium): use `-Dorg.lwjgl.util.DebugAllocator=true` com `MemoryUtil.memReport` na sonda, em outra rodada. Feche a conta: heap, classes, código, threads, GC, sprites, buffers, vídeo por software e o que sobrar sem explicação.

## Etapa 3: uma mudança por vez, duas rodadas cada
| Ordem | Mudança |
|---|---|
| 1 | Base: `-Xmx9216m -Xms256m` |
| 2 | Limite menor: 7168, 6144 e 5120. Ache onde as pausas pioram |
| 3 | No melhor limite: `-XX:MinHeapFreeRatio=10 -XX:MaxHeapFreeRatio=30`, depois com `-XX:G1PeriodicGCInterval=60000` |
| 4 | Cópia dos sprites (abaixo) |
| 5 | `-XX:+UseStringDeduplication` e `-XX:ReservedCodeCacheSize=400M`, separados |
| 6 | `mixin.perf.clear_mixin_classinfo=true` |
| 7 | ZGC: `-XX:+UseZGC -XX:+ZGenerational`, com e sem `SoftMaxHeapSize` |
| 8 | `compactFastMap=true` |
| Final | Melhor conjunto, duas rodadas, contra a base |

**Sprites.** Depois de subir o atlas para a placa, `SpriteContents` guarda os pixels na RAM. O atlas de pinturas tem 8192×8192, até ~256 MB. Verifique no código da versão se dá para fechar só as imagens **sem animação** após o envio, por script KubeJS de cliente no estilo de `02_ascension_desempenho.js` (com reserva: se falhar, o jogo segue normal). Comece **só pelas pinturas**. Para os blocos, procure antes nos JARs quem lê pixel depois (`getPixelRGBA`, `getOriginalImage`, partículas, Sodium, Create, JEI, Iris); se alguém ler, deixe os blocos de fora. Prove com recarga de recursos, troca de mipmap e capturas de pinturas e blocos animados que nada sumiu nem caiu.

**Mods, só proposta.** Veja no código e na página oficial: `saturn` e `put-a-plug-in-it` (Modrinth). Dê versão exata para 1.21.1 NeoForge, licença, o que faz que já não temos e conflito conhecido com Sable, Sodium, Iris, Veil, ModernFix e FerriteCore.

## Etapa 4: entrega
- O que provou ganho e vale só no cliente entra no pack desta branch: script, config, `ajustes/LEIA-ME.txt`, `PERFORMANCE.md`, `CHANGELOG.md` e `PROGRESS.md`. Rode `python3 tests/release.py` e `pack.py check` nos perfis. Confirme que o cliente entra em um servidor montado de `4d5080f` e que os arquivos do servidor não mudaram.
- `docs/ram-resultado.md`, curto, com: resumo em três linhas; tabela antes e depois (processo, heap reservado, heap vivo, pausa máxima, carregamento, as duas rodadas visíveis), menu e mundo; de que são feitos os ~4 GB; configuração recomendada para PC de 32 GB e para Mac de 16 GB, com a linha de argumentos pronta para colar; o que cada mudança exige (só cliente ou servidor); como voltar atrás; propostas; o que não foi testado, incluindo Windows, Mac e placa real.
- Diga o que ficou pior ou não ajudou, com número.
- Última linha: `STATUS: PRONTO` ou `STATUS: PARCIAL`, com o motivo. Antes disso, publique parciais com `STATUS: EM ANDAMENTO`.
