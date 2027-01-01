reprovado
PARCIAL

# Teste da 0.9.2 no servidor (revisão c4b9e4e), seed 19001918

Servidor descartável em instalação limpa (NeoForge 21.1.269, Java 21, `pack.py build`), um por vez, EULA autorizada pelo dono. `pack/`, `tools/` e construções não mudaram.

## Impede a 0.9.2

**Os scripts de ruas (`08`) e de cômodos (`09`) não funcionam no jogo.** Com o pack entregue: zero blocos escritos em 5 bairros. Quatro defeitos, cada um bastando para quebrar (confirmados no servidor; os mocks locais não os pegam):

| # | Script | Defeito | Correção provável |
|---|---|---|---|
| 1 | 08 (16 casos), 09 (22) | Rhino: `const` dentro de laço guarda o primeiro valor (script mínimo: `[0,0,0]` em vez de `[0,10,20]`). O `09` só vê a primeira peça (central, sem máscara); o `08` só uma rotação, um vizinho, um ponto | `let` (testado: certo em `for` e `while`) |
| 2 | 08 linha 50 | `piso.is(Block)` ambíguo com `is(HolderSet)`: `InternalError` | `String(piso.getBlock())` |
| 3 | 09 `comodosVegetal` | `estado.is(TagKey)` ambíguo com `is(HolderSet)` | `estado.getTags()` |
| 4 | 09 máscaras | `JsonIO.read` vira número o texto só de dígitos (`1.01e+31`): 15 dos 335 setores, `Cannot convert NaN to int` | `JsonIO.readJson` |

## Parte 1 — travadas

Servidor sobe com 3/3 scripts de inicialização e 10/10 de servidor, 0 erros e 0 avisos. Erros de Rhino em execução: os da tabela.

**Os tempos do pack entregue não valem** (os scripts quase não trabalham). Abaixo, cópias de medição com os quatro contornos (`perfil_bairros.py --corrigir`), 10 pontos de cidade gerados chunk a chunk (12×12 cada), em ms:

| Chamada | n | mediana | p95 | máximo | >50 ms |
|---|---:|---:|---:|---:|---:|
| 08 carga | 240 | 0,20 | 0,52 | 5,9 | 0 |
| 08 tick | 691 | 1,01 | 2,1 | 13,8 | 0 |
| 09 carga | 544 | 0,09 | 0,36 | 3,9 | 0 |
| 09 tick | 597 | 1,48 | 3,1 | 117 | 2 |

Base `df8e118` (ruas por chunk de bairro): mediana 0,33, p95 89, máximo 4500. A travada de segundos não voltou.

- Reentrada: 0. Carga de chunk disparada de dentro das chamadas: 0.
- Fila expirada **sem trabalhar: 0** nos dois. Pela metade: 86 no `08` (esperando vizinho por 160 ticks; a amostra inclui as bordas da área carregada), 0 no `09`. Fila cheia: 0.
- `08` pediu vizinho ainda indisponível 13 451 vezes (`getChunkForLighting`, sem carregar; conta cada nova tentativa).
- O contorno 3 usa texto de tags e é mais lento que o `is` nativo. Carga por `forceload` chunk a chunk, não por jogador voando.

Paradas sem instrumentação, **pack entregue** (`forceload` de 14×14 chunks em bairro novo e `stop`): **7,4 s** (5760,4720), **9,8 s** (-2160,2480), **6,6 s** (1792,-3760). Base `df8e118`: 5,9, 3,0 e 2,8 s (área lá não registrada). Nenhuma travou. (-2688,-2848) e (-5024,-2128), bairros no relatório anterior, não são bairros nesta rodada.

## Medidor (só `tests/`)

- `perfil_bairros.py` não rodava no jogo (`const` no ouvinte: `redeclaration of var`). Corrigido; acrescentei mediana, >50 ms, contadores e `--corrigir` (só altera a cópia).
- Novos: `tests/integracao/roteiros/teste092.py`, `tests/integracao/Verifica.java`. `Medicao.java` ganhou `forcar` (mede pontos antigos). Trazidos `tests/integracao` (472b3d5) e os medidores de 25b9a91.

## Ainda não medido

Partes 2 a 5.
