Reprovado

# Resultado do teste de geração, rodada 2

Revisão testada: `663e67d` (filtro de terreno da usina e exclusões). Máquina: Linux, 4 CPU, 15 GB, JDK 21, NeoForge 21.1.269. O medidor Java compilou e rodou sem alteração. Pack, tools, construções, testes e critério não mudaram.

**Por que reprovado**

1. O filtro praticamente apaga a usina. Em 800 × 800 chunks não nasceu nenhuma, A ou B, em nenhuma das duas seeds. Em `c135a3a` nasciam 9 e 6.
2. Nas duas usinas A achadas longe, em terreno inclinado, o critério do próprio teste reprova: 1 baú sem acesso a pé em cada e 105 e 280 colunas de pátio soterradas (limite 20).

Os dois comandos pedidos terminaram **INCONCLUSIVO** (código 2), porque não havia usina A para julgar. A reprovação vem das medições complementares abaixo. O teste não tem critério de frequência; o item 1 é um julgamento meu sobre o resultado.

## Os dois comandos pedidos

```console
python3 tests/geracao/teste_geracao.py --eula --seed 19001918 --quadrado 400 --so ascension:abandoned_nuclear_plant,ascension:genesis_aviary_dome --minutos 45
python3 tests/geracao/teste_geracao.py --eula --seed 20261230 --quadrado 400 --so ascension:abandoned_nuclear_plant,ascension:genesis_aviary_dome --minutos 45
```

| Seed | Saída | Usinas sorteadas | Casos medidos | Aviários com porta ou baú a menos |
|---|---|---:|---|---:|
| 19001918 | inconclusivo | 0 | 6 de 6 (aviários) | 0 |
| 20261230 | inconclusivo | 0 | 2 de 2 (aviários) | 0 |

## Usinas por área (800 × 800 chunks, 164 km²)

| Revisão | 19001918 A | 19001918 B | 20261230 A | 20261230 B | Total |
|---|---:|---:|---:|---:|---:|
| `c135a3a` (versão anterior) | 4 | 5 | 3 | 3 | 15 |
| `f2659a1` (usina em 22 peças, sem o filtro) | 3 | 4 | 4 | 4 | 15 |
| `663e67d` (atual) | 0 | 0 | 0 | 0 | 0 |

Procurando na revisão atual em 4000 × 4000 chunks (64 × 64 km, 25 vezes a área) nasceram 2 por seed: duas B na 19001918 e duas A na 20261230, entre 12 e 37 km da origem. São cerca de 1% da frequência de `f2659a1`.

### Onde os candidatos caem

| Etapa (800 × 800 chunks) | 19001918 | 20261230 |
|---|---:|---:|
| Sorteados pelo espaçamento | 306 | 304 |
| Fora da zona das vilas | 272 | 268 |
| Em bioma da usina | 24 | 27 |
| Centro seco | 20 | 25 |
| Aprovados na grade de 81 pontos | **0** | **0** |

- A previsão de 272 e 268 candidatos fora das vilas se confirmou. A hipótese de reter um terço não: o bioma sozinho já deixa passar 9 a 10%.
- Sob a grade de 128 × 128 blocos, a amplitude de altura do candidato mediano é de 51 e 49 blocos. A menor é 19 e 16. O filtro aceita no máximo 12.
- Num candidato mediano, reprovam 44 e 42 dos 81 pontos, e um só já recusa.
- Afrouxar só a tolerância não resolve: de ±6 para ±32 passariam 2 e 1 candidatos. Tirar a exigência de piso seco, mantendo ±6, não aprova nenhum.
- O bytecode do Lithostitched 1.8.1 calcula a altura relativa e percorre a grade como o gerador supõe. Não encontrei erro de sinal ou de referência.

## Relevo

Classificação do teste: desnível sob a caixa até 3 é plano, até 12 inclinado, acima disso acidentado.

| Usinas, as duas seeds | plano | inclinado | acidentado | água |
|---|---:|---:|---:|---:|
| `c135a3a` (15) | 0 | 1 | 10 | 4 |
| `f2659a1` (15) | 0 | 0 | 10 | 5 |
| atual, no quadrado (0) | 0 | 0 | 0 | 0 |
| atual, em 4000 × 4000 (4) | 0 | 4 | 0 | 0 |

O filtro acerta o relevo do que sobra, mas não apareceu nenhuma usina em terreno plano.

## Usina A: baús e portas a pé

**Plano:** nenhum caso em lugar nenhum. **Inclinado:** dois casos, só fora do quadrado, na seed 20261230.

| x, z | Bioma | Desnível | Peças | Baús a pé | Portas a pé | Soterradas (limite 20) | Fora alterado | Contorno >2 | Degrau máx. contorno / peças |
|---|---|---:|---:|---|---|---:|---:|---:|---|
| -11560, -1992 | `biomesoplenty:field` | 7 | 22 | 9 de 10 | 28 de 28 | **105** | 0,1% | 0,4% | 5 / 13 |
| 5992, 30264 | `biomesoplenty:scrubland` | 6 | 22 | 10 de 11 | 28 de 28 | **280** | 0,0% | 0,0% | 2 / 16 |

- No segundo caso há 11 baús e as peças da usina têm 10. O extra deve ser do fóssil que cruza a área; o teste não diz qual baú ficou sem acesso.
- Terreno em volta, contorno, montagem e integridade passaram.
- Referência, sem julgamento: as duas B da outra seed tiveram 9 de 11 baús e 30 de 31 portas a pé.

## Aviário, covil e cemitério

- **Regressão de (3224, 8), seed 19001918: passou.** Os seis blocos de porta e o baú estão no lugar.
- Dos 10 aviários do quadrado conferidos por caixas na revisão atual, nenhum tem cemitério cruzando nem centro de covil a até 32 blocos.
- Em `f2659a1`, 1 de 11 tinha os dois: justamente o de (3224, 8).
- O covil anuncia uma caixa minúscula, então cruzamento de peças não o detecta. Por isso a distância de 32 blocos. Só o aviário de (3224, 8) teve blocos conferidos um a um.

## Cruzamentos 3D com estruturas de outros mods

Nenhum dos 38 IDs protegidos cruzou uma usina ou um aviário na revisão atual.

| Recorte | `f2659a1` | Atual |
|---|---|---|
| Aviários no quadrado | 3 de 11 | 2 de 10 (`minecolonies:amazon_camp`, `mowziesmobs:umvuthana_grove`) |
| Usinas no quadrado | 6 de 15 | não há usina |
| Usinas em 4000 × 4000 | não medido | 3 de 4 (`mowziesmobs:wrought_chamber`, `botania:exploration_broken_tree`, `unusual_prehistory:plains_fossil`) |
| Casos gerados pelos dois comandos pedidos | não medido | 1 de 8 (o `amazon_camp`) |

O aviário do `amazon_camp` manteve todos os baús e portas.

## O filtro deixou mais lento?

**Geração: não deu para notar.** Etapa de inícios de estrutura, todos os conjuntos, uma thread, 36.864 chunks por seed:

| Seed | `f2659a1` | Atual | Diferença |
|---|---:|---:|---:|
| 19001918 | 482 s | 498 s | +3,4% |
| 20261230 | 461 s | 434 s | −5,9% |

Por região de 96 × 96 chunks a diferença foi de −7% a +8%, nos dois sentidos. Não mede a geração completa do chunk nem o TPS.

**Locate da usina: sim, muito.** Mundo novo, mesmo caminho do `/locate`, três origens em sequência: (0, 0), (4000, 4000) e (−4000, 4000).

| Seed | `f2659a1` | Atual | Distância achada, `f2659a1` | Distância achada, atual |
|---|---|---|---|---|
| 19001918 | 0,6 / 0,6 / 0,6 s | **104 / 37** / 0,1 s | 1,2 a 3,7 km | 20 a 27 km |
| 20261230 | 0,3 / 0,4 / 0,3 s | **23 / 16** / 0,02 s | 0,5 a 1,9 km | 10 a 17 km |

- O pack não define `max-tick-time`, então vale o padrão de 60 s. Uma busca de 104 s na thread do servidor deve derrubar um servidor real pelo watchdog. Isso é dedução: o servidor de teste usa `-1`.
- Aviário, covil de raio, cemitério e mina de pedra tiveram tempos parecidos nas duas revisões. Com o veto, a mina mais próxima às vezes fica mais longe.
- A missão "Visite: Usina Nuclear", em `atlas_expedicoes`, passa a pedir uma viagem de muitos quilômetros.

## Como foram feitas as medições complementares

Scripts temporários, fora do repositório, no mesmo servidor descartável:

- **Contagem, relevo, candidatos, cruzamentos, tempo e locate:** um mod de medição próprio, rodado em `663e67d`, `f2659a1` e `c135a3a`. Sorteia sem gerar terreno, classifica o relevo com a regra do teste e chama `findNearestMapStructure` com raio 100.
- **Usina em 4000 × 4000:** o `Medicao.java` oficial, trocando só a lista de chunks pelos candidatos da usina, com a avaliação de `teste_geracao.py`. A saída foi inconclusiva na 19001918 e reprovada na 20261230.
- A contagem de aviários oscila em um entre execuções com a mesma seed, como na primeira rodada.
- Nenhuma linha WARN ou ERROR dos dois testes pedidos cita `ascension:`.

## O que não foi medido

- Usina A em terreno plano.
- Geração completa de chunks, TPS, Nether, outras dimensões, cliente e aparência.
