reprovado
PARCIAL

# Teste da 0.9.2 no servidor (revisão c4b9e4e), seed 19001918

Servidor descartável em instalação limpa (NeoForge 21.1.269, Java 21, perfil `core` de `pack.py build`), um por vez, EULA autorizada pelo dono. `pack/`, `tools/` e construções não mudaram.

## Impede a 0.9.2

0. **`08` e `09` não fazem nada no jogo.** No Rhino do KubeJS, `const` declarado dentro de laço guarda o primeiro valor (script mínimo no servidor: `[0,0,0]` onde deveria sair `[0,10,20]`, em `for`, `while` e laço aninhado). O `08` tem 16 desses e o `09` tem 22. Efeito: o `09` só examina a primeira peça da estrutura (a central, sem máscara) e não tira nenhuma árvore; o `08` só indexa uma rotação, um vizinho, um item e um ponto. Com o pack entregue, **zero blocos escritos** em 5 bairros. Os tempos abaixo foram medidos antes dessa descoberta e serão substituídos.

1. **`08_ascension_ruas.js` não funciona.** `piso.is(ruaMateriais.POLISHED_TUFF)` (linha 50) é ambíguo no Rhino (`is(Block)` × `is(HolderSet)`): `InternalError` no primeiro ponto lido. Cada tick descarta um item da fila e **nenhuma escada é posta**. O erro aparece uma só vez no log (`ruaFalhou`). Correção provável: comparar o bloco de outro modo (ex.: `String(piso.getBlock())`, que funcionou na cópia de medição). Os mocks locais não pegam isso.

## Parte 1 — travadas

Servidor sobe com 3/3 scripts de inicialização e 10/10 de servidor, 0 erros e 0 avisos. O único erro de Rhino em execução é o acima. `09` rodou sem erro.

Tempo por chamada (ms), 10 pontos de cidade gerados chunk a chunk (12×12 cada). O `08` é uma cópia com a comparação corrigida (`perfil_bairros.py --corrigir-is`):

| Chamada | n | mediana | p95 | máximo | >50 ms |
|---|---:|---:|---:|---:|---:|
| 08 carga | 85 | 0,23 | 0,43 | 1,5 | 0 |
| 08 tick | 34 | 1,72 | 11,6 | 15,9 | 0 |
| 09 carga | 478 | 0,10 | 0,29 | 9,2 | 0 |
| 09 tick | 140 | 0,72 | 4,9 | 24,2 | 0 |

Base `df8e118` (relatório das cidades, ruas por chunk de bairro): mediana 0,33, p95 89, máximo 4500. A travada de 4,5 s sumiu.

- Reentrada: 0. Carga de chunk disparada de dentro das chamadas: 0. Vizinho indisponível (`getChunkForLighting` nulo): 0.
- Fila: 0 expirados sem trabalhar, 0 pela metade, 0 ignorados por fila cheia (`08` corrigido e `09`). No `08` original, todo item processado se perde na exceção.
- A carga foi de um `forceload` por comando. Um jogador voando rápido não foi simulado.

Paradas sem instrumentação, scripts originais (`forceload` de 14×14 chunks em bairro novo e `stop` em seguida): **7,4 s** (5760,4720) e **9,8 s** (-2160,2480); **6,6 s** (1792,-3760). (-2688,-2848) e (-5024,-2128), bairros no relatório anterior, não são bairros nesta rodada, e as paradas neles foram descartadas. Base `df8e118`: 5,9, 3,0 e 2,8 s (a área usada lá não foi registrada). Nenhuma travou.

## Medidor (só `tests/`)

- `perfil_bairros.py` não rodava no jogo: `const` dentro do ouvinte dá `redeclaration of var` no Rhino. Troquei por `var` e acrescentei mediana, >50 ms, contadores de fila/reentrada e `--corrigir-is` (só altera a cópia).
- Novos: `tests/integracao/roteiros/teste092.py`, `tests/integracao/Verifica.java`. Trazidos: `tests/integracao` (472b3d5), `Medicao.java`, `teste_geracao.py`, `teste_ruas_parada.py` (25b9a91, junção sem conflito).

## Ainda não medido

Partes 2 a 5.
