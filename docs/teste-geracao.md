# Teste de geração em servidor descartável

Feito para uma sessão na nuvem (Linux, 4 CPU, 15 GB de RAM). Precisa de Python 3.11 ou mais novo, JDK 21 (`java` e `javac`) e uns 10 GB livres.

```console
git switch construcoes-tematicas && git pull --ff-only
nohup python3 tests/geracao/teste_geracao.py --eula > teste.log 2>&1 &
tail -f teste.log
```

Sem JDK: `sudo apt-get install -y openjdk-21-jdk-headless`. `--eula` aceita a EULA do Minecraft para este servidor de teste (autorizado pelo Cauê).

## O que faz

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
| Montagem | 22 peças | usina A |
| Terreno fora das peças | até 5% das colunas mudam mais de 2 blocos, já descontado o ruído do gerador | usina A, plano e inclinado |
| Contorno da caixa | degrau criado acima de 2 blocos em até 5% do contorno | usina A, plano e inclinado |

As outras construções ainda não foram adaptadas. Os números delas servem de referência e de fila de trabalho.

Os limites de 5% são propostos: na simulação, a usina nova marcou 0% nos dois e o modelo anterior alterou 72% do terreno em volta no inclinado. Nenhum número veio do jogo. O degrau entre peças aparece na tabela, mas não reprova, porque inclui paredes encostadas na divisa. Só o Overworld é medido. A aparência continua sendo aprovada pelo Cauê.

## O que já foi conferido

O mod compila contra um servidor NeoForge 21.1.269 com os JARs do pack. A avaliação, a montagem do pacote, a configuração e o acesso às origens foram testados no PC. **A rodada completa nunca foi executada**: espere ajustes na primeira.
