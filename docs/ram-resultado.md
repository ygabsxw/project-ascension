# Redução de memória do cliente

Parcial. Rodadas em andamento; números em [tests/desempenho/ram/resultados.csv](../tests/desempenho/ram/resultados.csv).

Primeira rodada de cada, no mundo, limite de 9216 MB, processo = RSS + swap (MiB):

| Ajuste | Processo | Heap reservado | Heap vivo |
|---|---:|---:|---:|
| Base | 14.091 | 9.216 | 4.666 |
| `MinHeapFreeRatio=10` `MaxHeapFreeRatio=30` | 10.885 | 6.112 | 4.666 |
| As duas acima e `G1PeriodicGCInterval=60000` | 12.105 | 7.408 | 4.675 |

Uma rodada cada: ainda não é resultado.

STATUS: EM ANDAMENTO
