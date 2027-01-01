# Teste de geração em servidor descartável

Feito para uma sessão na nuvem (Linux, 4 CPU, 15 GB de RAM). Precisa de Python 3.11 ou mais novo, JDK 21 (`java` e `javac`) e uns 10 GB livres.

```console
git switch construcoes-tematicas && git pull --ff-only
python3 tests/geracao/teste_geracao.py --eula --usinas --minutos 60 --por-relevo-prioridade 10
```

Sem JDK: `sudo apt-get install -y openjdk-21-jdk-headless`. `--eula` aceita a EULA do Minecraft para este servidor de teste (autorizado pelo Cauê).

O comando acima roda a regressão da usina e do aviário nas seeds 19001918 e 20261230, em sequência e com mundos separados. Reutiliza a instalação. Cada seed tem um subdiretório próprio em resultados e recebe também `FREQUENCIA.md`. Para reavaliar juntos, use `--par PASTA_19001918 PASTA_20261230`. Uma rodada isolada com usina pode reprovar, mas fica inconclusiva para aprovação até a comparação das duas áreas.

Em `--usinas`, o catálogo sonda também os três inclinados da A e a B de maior corte da [primeira rodada](terreno-usina.md), todos fora do quadrado da seed 19001918. Eles não aumentam a frequência. Os que tiverem início entram na fila e passam pelos mesmos critérios. `RELATORIO.md` identifica os pontos sem início e compara, nos mesmos chunks, a contagem antiga da caixa e o percurso corrigido com posições do NBT. A métrica antiga não avaliava soterramento na B. Só a nova decide o resultado.

## O que faz por padrão, sem --usinas

1. Confere Java e o acesso às origens de download. Uma origem bloqueada aparece pelo nome e o teste para ali.
2. Monta o pacote do servidor (`tools/pack.py build`), extrai em `~/ascension-teste/servidor` e baixa os mods pelo lock (`tools/install_server.py`, com conferência de hash).
3. Compila [o mod de medição](../tests/geracao/Medicao.java) contra o próprio servidor.
4. Sobe o servidor só em `127.0.0.1`, com a seed 19001918. Sorteia as nossas construções em 800 × 800 chunks, separa por relevo (plano, inclinado, acidentado, água) e gera os chunks de verdade. Usina A, subúrbio, hospital e laboratório vão primeiro, com até 3 casos por relevo. As demais têm 1.
5. Grava `RELATORIO.md`, `resultados.jsonl`, `catalogo.json` e `console.log` em `~/ascension-teste/resultados/<data-hora>/`.

Limites: 40 min para download e instalação, 5 min para compilar, 30 min para o servidor carregar, 60 min de medição e 150 min de servidor no total. O que não couber na medição sai listado no relatório; aumente com `--minutos`. Rodar de novo reaproveita os JARs já baixados.

## Critério de aprovação

A saída é 0 para aprovado, 1 para reprovado e 2 quando não deu para concluir.

| Item | Aprova quando | Vale para |
|---|---|---|
| Execução | todo caso escolhido nasce e é medido sem erro | todas |
| Integridade | nenhum recipiente com loot nem porta a menos que nos NBT das peças | todas |
| Exclusão | nenhuma interseção de peças com os 38 IDs de proteção adicional | todas |
| Sorteio | em uma thread e igual nas duas ordens; em paralelo a contagem não vale | `--usinas` e `--so` |
| Blocos do molde | até 50 perdidos dentro das peças (limite proposto, sem rodada limpa para calibrar) | usinas; nas outras o relatório só lista |
| Frequência | pelo menos 10 inícios A+B somando as duas áreas de 800 × 800 chunks, antes da amostragem | duas seeds |
| Locate | encontra a usina em menos de 5 s em cada origem, raio 100, antes do catálogo | (0, 0), (4000, 4000), (−4000, 4000) em cada seed |
| Montagem | A com 23 peças e B com 16 | usinas |
| Acesso | todas as portas e recipientes com loot do molde alcançáveis a pé | usinas em plano, inclinado e acidentado |
| Soterramento | até 20 colunas novas sobre piso escrito, conferidas por posição e bloco | mesmos relevos |
| Terreno fora das peças | até 5% das colunas mudam mais de 2 blocos, descontado o controle | mesmos relevos |
| Contorno da caixa | degrau criado acima de 2 blocos em até 5% do contorno | mesmos relevos |

O teste gira os alvos dos NBT para a posição de cada peça. Um recipiente alheio não compensa a perda de um próprio. As duas metades das portas entram na integridade. Para acesso basta chegar à folha inferior. A conferência por posição também registra falhas de acesso em água. A classificação de água indica mais de 20% das amostras molhadas em toda a caixa, mesmo com centro seco.

As outras construções ainda não foram adaptadas. Os números delas servem de referência e de fila de trabalho.

Os limites de 5% são propostos: na simulação, a usina nova marcou 0% nos dois e o modelo anterior alterou 72% do terreno em volta no inclinado. Esses limites são da simulação. A primeira medição real está no [relatório parcial](teste-geracao-resultado.md). O degrau entre peças aparece na tabela, mas não reprova, porque inclui paredes encostadas na divisa. Só o Overworld é medido. A aparência continua sendo aprovada pelo Cauê.

## O que já foi conferido

Os resultados de `663e67d` estão em `ae6dfd4:docs/teste-geracao-resultado-2.md`. A nova medição ainda precisa ser compilada e executada na nuvem. Veja [método e limites da simulação](terreno-usina.md). Os cruzamentos usam as caixas das peças e não detectam todo dano causado por decoração externa.
