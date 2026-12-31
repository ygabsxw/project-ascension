Reprovado
FINAL

# Resultado do teste de geração, rodada 3

Revisão `36bba9a`. Linux, 4 CPU, 15 GB, JDK 21. O medidor Java compilou e rodou **sem nenhuma correção**. Pack, tools, construções e limites não mudaram.

```console
python3 tests/geracao/teste_geracao.py --eula --usinas --minutos 60 --por-relevo-prioridade 10
```

Todos os casos sorteados foram medidos (12 na seed 19001918, 6 na 20261230). A seed 19001918 sozinha saiu aprovada; a 20261230 reprovou em 2 das suas 4 usinas. Nenhuma linha WARN ou ERROR do log cita `ascension:`.

**Por que reprovado**

1. Usina A em (5656, 3112), seed 20261230: 36 colunas soterradas (limite 20). A `ars_additions:nexus_tower` nasceu dentro da turbina e também apagou 2.040 blocos dela, o que o teste não acusa.
2. Usina A em (−1992, 4440), seed 20261230: uma porta substituída por um fóssil.

**Ressalvas:** a frequência passou exatamente no mínimo (10) e **nenhuma usina caiu em terreno plano ou inclinado** nas duas áreas.

## 1. Frequência: 10 usinas (mínimo 10; antes da mudança, 15)

| Seed | A acidentado | A água | B acidentado | B água | Total |
|---|---:|---:|---:|---:|---:|
| 19001918 | 1 | 1 | 2 | 2 | 6 |
| 20261230 | 2 | 1 | 1 | 0 | 4 |
| Soma | 3 | 2 | 3 | 2 | **10** |

Plano: 0. Inclinado: 0.

## 2. Locate (limite 5 s): os seis passaram

| Seed | (0, 0) | (4000, 4000) | (−4000, 4000) |
|---|---|---|---|
| 19001918 | 1,19 s, a 1,2 km | 1,26 s, a 3,9 km | 1,24 s, a 4,9 km |
| 20261230 | **3,89 s**, a 3,1 km | 0,88 s, a 1,9 km | 0,93 s, a 2,0 km |

Cada origem foi medida uma vez, em mundo novo.

## 3. Por caso

Baús e portas são só os da própria usina. Os limites de acesso, soterramento, terreno e contorno valem em acidentado; em água, só a integridade. "Degrau máx." é contorno / entre peças (o segundo não reprova).

| Seed | V | x, z | Relevo (desnível) | Baús a pé | Portas a pé | Soterradas (≤ 20) | Fora alterado (≤ 5%) | Contorno >2 (≤ 5%) | Degrau máx. |
|---|---|---|---|---|---|---:|---:|---:|---|
| 19001918 | A | 3064, −632 | acidentado (34) | 10/10 | 28/28 | 3 | 0,0% | 0,4% | 10 / 37 |
| 19001918 | A | −712, −968 | água (19) | 10/10 | 28/28 | 1 | 0,0% | 0,4% | 11 / 29 |
| 19001918 | B | −4632, −3384 | acidentado (25) | 11/11 | 31/31 | 8 | 0,1% | 2,4% | 10 / 25 |
| 19001918 | B | −5832, 440 | acidentado (47) | 11/11 | 31/31 | 6 | 0,2% | 0,8% | 17 / 33 |
| 19001918 | B | −1896, 568 | água (13) | 11/11 | 31/31 | 2 | 4,2% | 1,2% | 5 / 22 |
| 19001918 | B | 4328, −664 | água (39) | 11/11 | 31/31 | 1 | 0,0% | 3,4% | 6 / 25 |
| 20261230 | A | −1032, −2296 | acidentado (39) | 10/10 | 28/28 | 5 | 0,0% | 1,0% | 9 / 33 |
| 20261230 | A | 5656, 3112 | acidentado (15) | 10/10 | 28/28 | **36** | 0,0% | 0,2% | 3 / 33 |
| 20261230 | A | −1992, 4440 | água (37) | 10/10 | **27/28** | 9 | 0,0% | 2,2% | 26 / 33 |
| 20261230 | B | −2248, −2104 | acidentado (58) | 11/11 | 31/31 | 0 | 0,0% | 1,0% | 8 / 47 |

Montagem: todas as A com 23 peças e todas as B com 16.

## Reprovações

| Onde | Peça | O que houve | Causa provável |
|---|---|---|---|
| A, 5656, 3112 (seed 20261230) | `a_turbina`: 35 colunas em x 5620–5630, z 3106–3115, pedra entre y 78 e 98, piso em y 76. `a_diesel`: 1 coluna, cascalho em (5605, 78, 3077) | 36 colunas soterradas | `ars_additions:nexus_tower` (x 5616–5634, z 3101–3120) dentro da turbina. Os 2.040 blocos do molde da turbina que viraram ar estão todos dentro dessa área, em y 76–97 |
| A, −1992, 4440 (seed 20261230) | `a_administracao`, posição local (16, 23–24, 5), mundo (−1982, 81–82, 4390) | porta substituída por `fossilized_bone_row` e `mossy_cobblestone`; a "contagem divergente" do relatório é a mesma porta | `unusual_prehistory:plains_fossil` (x −1985 a −1977, z 4387–4394) sobre o prédio |

Nenhuma das duas estruturas está entre os 38 IDs protegidos.

## 4. Aviário em (3224, 8), seed 19001918: passou

Os seis blocos de porta e o baú estão nas sete posições conferidas. No total, 5/5 baús e 14/14 blocos de porta; os 5 baús e as 7 portas são alcançáveis a pé. Nenhum cruzamento, covil ou cemitério por perto.

## 5. Cruzamentos

- **Covil e cemitério:** nenhum início a até 48 blocos das 10 usinas e dos 8 aviários. Conferido pela distância, porque o covil anuncia uma caixa de um bloco.
- **38 IDs protegidos:** nenhum cruzamento.
- **Outras estruturas** (peças cruzando em 3D), 5 de 18 casos:

| Caso | Estrutura | Dano visto |
|---|---|---|
| A, 3064, −632 | `botania:exploration_broken_tree` | nenhum baú ou porta |
| B, −4632, −3384 | `bloomingnature:tree_stump` | nenhum baú ou porta |
| A, 5656, 3112 | `ars_additions:nexus_tower` | turbina aberta e soterrada |
| A, −1992, 4440 | `nexus_tower` e `unusual_prehistory:plains_fossil` | uma porta perdida |
| Aviário B, −1752, −2520 | `minecolonies:amazon_camp` | nenhum baú ou porta |

## Métrica nova contra a antiga

Apliquei o código de `f2659a1` e o novo aos mesmos mundos, gerados de novo a partir da seed por um mod temporário, fora do repositório. Os números novos dele bateram com os oficiais nos 18 casos. "Antigo" conta recipientes da caixa inteira; "novo", os do molde. Os valores antigos podem variar um pouco entre gerações (110 e 106 soterradas no último caso).

| Usina A | Baús a pé, antigo → novo | Soterradas, antigo → novo |
|---|---|---|
| 3064, −632 | 9/10 → 10/10 | 140 → 3 |
| −712, −968 | 9/10 → 10/10 | 217 → 1 |
| −1032, −2296 | 9/11 → 10/10 | 97 → 5 |
| 5656, 3112 | 9/12 → 10/10 | 176 → 36 |
| −1992, 4440 | 19/22 → 10/10 | 110 → 9 |

A métrica antiga de soterradas não media a B.

### Alguma falha real pode estar escondida?

**Pela mudança em si, não achei.** Nas 10 usinas, o único baú próprio que o método antigo dava como inalcançável era o que está sobre a passarela `createdeco:industrial_iron_catwalk`; os outros "sem acesso" eram recipientes alheios. Nenhum baú próprio tem a tampa bloqueada. Não conferi dentro do jogo.

**Por pontos cegos que continuam na métrica nova, sim:**

- **Integridade só olha baús e portas.** Em (5656, 3112), 2.040 blocos da turbina sumiram sem aparecer no relatório.
- **Soterramento só conta terra, areia, `stone` e cascalho.** No mesmo caso, 246 colunas com piso têm blocos cheios acima de dois blocos onde o molde não põe nada, principalmente tijolos da torre. Se a torre não trouxesse pedra, a usina poderia passar.
- Deepslate, andesito e pedregulho também não contam. À altura do jogador, há blocos alheios ao molde em 39 colunas em (5656, 3112), 18 em (−1992, 4440) e 8 em (−1896, 568). No último, somar as 8 às 2 contadas não passaria do limite; o primeiro já reprovou e o segundo é água.
- Ruas e trilhas seguem o terreno e não entram no soterramento, nem antes nem agora. Colunas sem piso escrito também não.

## O que não foi medido

- Usina em terreno plano ou inclinado (nenhuma nasceu).
- Cliente, aparência, multiplayer, outras dimensões e TPS.
- Os aviários em relevo servem de referência; borda e corte deles não são julgados.
