reprovado
FINAL

# Teste do subúrbio (piloto, revisão c7868e3) contra a construção antiga (6d82e8d)

Seeds 19001918 e 20261230, 800 × 800 chunks cada, todos os bairros sorteados medidos no jogo (16 no piloto, 28 na antiga).

**Por que reprovado.** A saída automática de `teste_geracao.py` e do `--par` foi APROVADO, mas ela só cobra acesso e soterramento da usina. Este veredito usa a meta de 10% que você deu e aplica ao bairro os limites da usina, sem afrouxar nenhum:

| Item | Limite | Resultado |
|---|---|---|
| Quantidade de bairros | diferença até 10% | **16 contra 30 (−47%)** |
| Portas e baús a pé | todos | **1597/1614 e 262/265; falha em 2 de 16 bairros** |
| Colunas soterradas | até 20 | **109 e 39 em 2 de 16 bairros** |
| Terreno alterado fora | até 5% | passa (máximo 4,2%) |
| Contorno com degrau >2 | até 5% | passa (máximo 4,0%) |
| Lotes ligados à rua | todos | **18 de 206 só saindo das ruas; 2 sem caminho algum** |

## 1. Quantos bairros nascem

| seed | antiga 6d82e8d | piloto c7868e3 | diferença |
|---|---|---|---|
| 19001918 | 17 | 11 | −35% |
| 20261230 | 13 | 5 | −62% |
| soma | 30 | 16 | **−47%** |

A antiga teve 30 sorteios e o teste mediu 28 casos (limite de 3 por relevo e modelo); os 16 do piloto foram todos medidos.

Relevo, na mesma janela de 121 × 121 blocos em volta do pivô (comparável entre as duas):

| | plano | inclinado | acidentado | água |
|---|---|---|---|---|
| antiga | 0 | 3 | 13 | 14 |
| piloto | 0 | 2 | 8 | 6 |

Pela caixa da própria construção, que é a classificação usual do teste: antiga 2 / 12 / 10 / 6 e piloto 0 / 1 / 9 / 6.

Causa provável da queda: a grade passou de 48/20 para 58/24 (só isso daria cerca de −31%) e a zona sem bairro perto de vilas subiu de 5 para 8 chunks. A projeção de 100,5% em `plano-cidades.md` não se confirma. Não isolei a parte de cada mudança.

## 2. Locate do bairro (segundos)

| origem | antiga 19001918 | piloto 19001918 | antiga 20261230 | piloto 20261230 |
|---|---|---|---|---|
| 0, 0 | 0,27 | 0,71 → (1392, 1072) | 0,37 | 0,55 → (−752, 960) |
| 4000, 4000 | 0,43 | 0,43 → (2240, 3888) | 0,38 | 0,40 → (2000, 3008) |
| −4000, 4000 | 0,27 | 0,41 → (−4160, 3248) | 0,47 | 0,35 → (−3584, 5568) |

Todos abaixo de 1 s.

## 3. Por caso

"A pé" parte do asfalto no pivô, com 2 blocos de altura, subida e descida de 1 (ida e volta), escadas, portas abertas e nado. Portas são folhas inferiores mais segmentos de portão de garagem.

| seed | pivô x, z | relevo (desnível) | portas a pé | baús a pé | soterradas | fora alterado | contorno >2 | degrau máx. contorno / peças |
|---|---|---|---|---|---|---|---|---|
| 19001918 | 1392, 1072 | acidentado (31) | 107/107 | 18/18 | 2 | 1,1% | 1,4% | 12 / 20 |
| 19001918 | 2064, -1760 | acidentado (33) | 95/95 | 18/18 | 7 | 0,0% | 1,1% | 28 / 28 |
| 19001918 | -4160, 3248 | acidentado (14) | 102/102 | 17/17 | 3 | 0,8% | 2,1% | 25 / 35 |
| 19001918 | 3904, -6352 | acidentado (36) | 102/102 | 16/16 | 11 | 0,8% | 1,1% | 51 / 60 |
| 19001918 | 1408, -3664 | agua (14) | 95/95 | 17/17 | 6 | 0,8% | 2,5% | 26 / 28 |
| 19001918 | -2432, 5056 | agua (16) | 109/109 | 16/16 | 3 | 1,3% | 2,5% | 14 / 28 |
| 19001918 | 2240, 3888 | acidentado (23) | **89/96** | **14/15** | 3 | 0,0% | 1,6% | 38 / 38 |
| 19001918 | 3792, 5584 | acidentado (29) | 106/106 | 18/18 | **39** | 4,2% | 0,2% | 14 / 44 |
| 19001918 | 352, -5408 | agua (18) | 113/113 | 16/16 | 0 | 0,7% | 4,0% | 13 / 28 |
| 19001918 | 3776, 1088 | acidentado (64) | **93/103** | **15/17** | **109** | 0,0% | 0,9% | 7 / 30 |
| 19001918 | 2832, -5488 | acidentado (23) | 110/110 | 16/16 | 0 | 0,9% | 0,2% | 4 / 24 |
| 20261230 | -3584, 5568 | inclinado (4) | 114/114 | 16/16 | 1 | 0,0% | 2,3% | 14 / 18 |
| 20261230 | 2016, 480 | agua (21) | 97/97 | 16/16 | 3 | 0,0% | 2,5% | 8 / 21 |
| 20261230 | 2016, -6288 | agua (22) | 90/90 | 16/16 | 1 | 0,0% | 3,2% | 18 / 29 |
| 20261230 | -752, 960 | acidentado (13) | 94/94 | 18/18 | 0 | 0,0% | 0,5% | 10 / 17 |
| 20261230 | 2000, 3008 | agua (11) | 81/81 | 15/15 | 2 | 0,0% | 0,9% | 12 / 18 |

### Falhas, peça e causa

| Onde | Peça | O que falha | Causa provável |
|---|---|---|---|
| (2204, 79, 3936) e (2199, 83, 3934) | `res_town_b` de (2240, 3888) | 7 portas e 1 baú sem acesso, lado oeste da casa | abeto nasceu dentro dela: folhas onde o molde grava ar, ex. (2201, 79, 3928). Num percurso refeito fora do servidor, mais permissivo (reproduz 2 das 8 falhas), tirar a vegetação zera as que ele reproduz |
| (3734, 109, 1082) | `res_town_a` de (3776, 1088) | 10 portas e 2 baús; lote sem caminho | a rua segue um paredão: do pivô (y 65) até a entrada (y 109) são 44 blocos de subida em 42 na horizontal |
| (3728, 104, 1094) | `vagas` de (3776, 1088) | lote sem caminho | o mesmo paredão |
| (3767, 69, 1072) | `c` de (3776, 1088) | 52 colunas soterradas | lote cortado na encosta: o terreno sobra acima do teto da peça, até 24 blocos acima do piso |
| (3726, 83, 1124) | `res_house_a` de (3776, 1088) | 57 de 199 colunas soterradas | igual, até 23 blocos acima do piso |
| (3770, 105, 5538) | `vagas` de (3792, 5584) | 38 de 258 colunas soterradas | igual, até 15 blocos acima do piso |

Nas três peças soterradas, a contagem refeita a partir dos blocos despejados bate com a do servidor, e o que sobra está acima do molde (uma coluna de `c` é bloco trocado). A peça usa `terrain_adaptation: none` e só limpa a própria caixa.

## 4. Ruas e lotes

Todos os encaixes receberam lote (15 ou 17 peças em todos os sorteios). Entrada do lote e rua ficam na mesma altura em todos os 206 lotes.

Pelas ruas, sem sair das peças, ligam 188 de 206. Com o terreno em volta, 204. As quebras são em relevo real, onde a rua `terrain_matching` acompanha o chão coluna a coluna e cria degrau de 2 ou mais:

| Bairro | Lotes fora das ruas | Cortes que atravessam a rua (pares de colunas com degrau) |
|---|---|---|
| (3904, −6352) | 8 de 12 | entre z = −6335 e −6334, x 3905–3908, y 79, sobe 14 a 17; entre z = −6346 e −6345, x 3901–3904, y 75, desce 3 a 6; entre x = 3908 e 3909 |
| (1408, −3664) | 6 de 12 | entre z = −3628 e −3627, x 1374–1382, y 68–71, desce 2 ou 3; entre z = −3667 e −3666, x 1432–1437, y 65, desce 2 |
| (3792, 5584) | 2 de 14 | entre x = 3736 e 3737, z 5550–5558, y 105–106, desce 2 a 5; entre z = 5543 e 5544, x 3787–3791, y 104 |
| (3776, 1088) | 2 de 12 (sem caminho algum) | entre z = 1087 e 1088, x 3748–3760, y 72–80, sobe 2 ou 3; entre x = 3762 e 3763, z 1083–1086, y 71–73, sobe 3 ou 4 |

São os primeiros cortes a partir do pivô; pode haver outros adiante.

## 5. Cruzamentos, árvores e água

Nenhuma das 38 estruturas protegidas cruzou. Cruzaram outras, em 4 de 16 bairros (na antiga, 3 de 28):

- (2064, −1760): `evilcraft:dark_temple` em (2064–2072, 95–103, −1712 a −1704) dentro da caixa de `res_playground`.
- (1408, −3664): `irons_spellbooks:evoker_fort`, na superfície (y 63–74), sobre a avenida, `res_house_a` e `mercearia`, x 1448–1481, z −3685 a −3646.
- (−752, 960): `unusual_prehistory:plains_fossil` em (−803 a −793, 70–72, 969–977), caixas de `res_house_a` e `res_playground`.
- (2000, 3008): `mowziesmobs:wrought_chamber` e `nova_structures:underground_house` abaixo do centro `c` (y 41–51).

Água sob teto: 0 blocos nos 16. Árvore sob teto, em posições onde o molde grava ar: 58 blocos em 6 bairros. Inclui beirais e varandas, então nem todo bloco está num cômodo; só o `res_town_b` acima perdeu acesso.

| Peça e bairro | blocos | exemplo |
|---|---|---|
| `res_town_b`, (2240, 3888) | 28 | (2201, 79, 3928) |
| `res_house_b`, (2240, 3888) | 3 | (2207, 77, 3896) |
| `a`, (2016, 480) | 9 | (2051, 69, 462) |
| `res_house_b`, (2016, 480) | 1 | (1976, 69, 500) |
| `a`, (2064, −1760) | 6 | (2042, 71, −1776) |
| `a`, (−4160, 3248) | 2 | (−4185, 77, 3272) |
| `c` e `res_house_b`, (2832, −5488) | 2 e 3 | (2826, 87, −5532), (2842, 82, −5447) |
| `res_house_b`, `res_town_a`, (3904, −6352) | 3 e 1 | (3885, 77, −6388), (3930, 86, −6340) |

## 6. Custo (medianas; antiga 28 casos, piloto 16)

| | antiga | piloto | razão |
|---|---|---|---|
| Gerar os chunks da área (caixa + 24 blocos) | 12,4 s (48 chunks) | 27,8 s (120 chunks) | 2,2 × |
| Por chunk | 272 ms | 232 ms | — |
| Montar o jigsaw, sem escrever blocos | 113 ms | 203 ms | 1,8 × |
| Escrever só as peças (repetindo a colocação no mundo pronto) | 67 ms | 101 ms | 1,5 × |
| Entidades de bloco carregadas nas caixas | 115 (114–163) | 434 (358–1117) | 3,8 × |

Os tempos são desta máquina (4 CPU). Montar e escrever as peças somam menos de meio segundo na mediana; o resto é a geração dos chunks com o pack inteiro, e a área do piloto é 2,5 vezes maior. A escrita das peças é uma aproximação, feita com o mundo ligado. O máximo de 1117 entidades é o bairro (3792, 5584); a provável causa é neve sobre lajes, que o Snow! Real Magic guarda como entidade de bloco.

## 7. Quando a missão completa

FTB Quests 2101.1.42, `StructureTask.canSubmit`: chama `getStructureWithPieceAt` com a posição do jogador, a cada 20 ticks. A missão em `atlas_expedicoes.snbt` usa o ID `ascension:residential_suburb`. Vale estar **dentro da caixa 3D de qualquer peça**, rua ou lote, sem precisar do prédio central.

- Chegar à entrada de um lote completa: 206/206.
- Chegar à rua **nem sempre**: 21.147 de 35.646 colunas de rua com chão completam (59%), de 22% a 100% conforme o bairro.

A rua segue o relevo, mas a caixa dela (6 blocos de altura) fica numa altura fixa. Onde a rua sobe ou desce para fora da caixa, o jogador anda no asfalto e não conta. Exemplos em (1392, 1072): (1332, 66, 1067), (1341, 78, 1068), (1350, 79, 1069), com o pivô em y 87. Em (3904, −6352) só 22% completam; em (2000, 3008), 100%.

## Como rodar e o que mudou no medidor

```console
python3 tests/geracao/teste_geracao.py --eula --seed 19001918 --so ascension:residential_suburb --por-relevo-prioridade 10 --minutos 60 --dir ~/asc-sub-19001918
python3 tests/geracao/teste_geracao.py --eula --seed 20261230 --so ascension:residential_suburb --por-relevo-prioridade 10 --minutos 60 --dir ~/asc-sub-20261230
python3 tests/geracao/teste_geracao.py --par PASTA_19001918 PASTA_20261230
python3 tests/geracao/resumo_suburbio.py PASTA_19001918 PASTA_20261230
```

A antiga rodou numa cópia de 6d82e8d com o mesmo medidor e `--por-relevo-prioridade 3`. Só arquivos de `tests/geracao` mudaram; pack, tools e construções não, e nenhum limite foi alterado.

Três erros do medidor, corrigidos:

1. **Sorteio em várias threads não repetia.** A mesma seed 19001918 deu 8, 10 e 11 bairros, e a 20261230 teve um sorteio que não existia no jogo. Com `--so` sem a usina, agora sorteia em uma thread e repete em ordem inversa: 0 diferenças nas quatro rodadas finais. **O caminho da usina não mudou e ainda sorteia em paralelo**, então as contagens de usina de rodadas anteriores merecem conferência.
2. **`--par` recusava rodadas sem usina.** Agora junta sem cobrar a frequência de usina, que continua igual quando há usina.
3. **Chão da rua em água.** Minha primeira versão tomava o fundo do lago como rua.

Medições novas, porque o comando não as tinha para o subúrbio: locate, relevo de todos os sorteios, percurso desde o pivô, ligação por lote, soterramento (antes fixo em 0), árvore e água sob teto, checagem do FTB, entidades de bloco e tempos.

O parcial do commit 6c9a1cc (8 bairros) está **superado** por este relatório.

Não testado: jogar no cliente, completar a missão com um jogador real e a aparência. `teste_criterios_usina.py`, `teste_exclusao.py` e `teste_suburbio.py` passam (o último usa terreno sintético e não pega árvores nem paredões).

## Anexo: saída do resumidor

### Seed 19001918: 11 bairros em 640000 chunks, 11 medidos

Sorteio repetido em ordem inversa: 0 diferenças
Relevo (caixa da própria construção): plano 0, inclinado 0, acidentado 8, agua 3
Relevo (janela de 121 × 121 no pivô): plano 0, inclinado 0, acidentado 8, agua 3
Peças por sorteio: 15 peças × 6, 17 peças × 5
Sorteios (pivô x, z; modelo; peças; relevo e desnível): (-4160, 3248) avenida_a 17 acidentado 14; (-2432, 5056) avenida_a 17 agua 16; (352, -5408) avenida_b 15 agua 18; (1392, 1072) avenida_a 17 acidentado 31; (1408, -3664) avenida_a 15 agua 14; (2064, -1760) avenida_a 17 acidentado 33; (2240, 3888) avenida_b 15 acidentado 23; (2832, -5488) avenida_c 15 acidentado 23; (3776, 1088) avenida_c 15 acidentado 64; (3792, 5584) avenida_b 17 acidentado 29; (3904, -6352) avenida_a 15 acidentado 36
Locate: de (0,0) 0.708 s → 1392, 0, 1072; de (4000,4000) 0.434 s → 2240, 0, 3888; de (-4000,4000) 0.410 s → -4160, 0, 3248

Terreno e cruzamentos

| pivô x, z | modelo | relevo | peças | fora alterado | contorno >2 | degrau máx. contorno / peças | cruzamentos |
|---|---|---|---|---|---|---|---|
| 1392, 1072 | avenida_a | acidentado 31 | 17 | 1.1% | 1.4% | 12 / 20 | 0 |
| 2064, -1760 | avenida_a | acidentado 33 | 17 | 0.0% | 1.1% | 28 / 28 | 1 |
| -4160, 3248 | avenida_a | acidentado 14 | 17 | 0.8% | 2.1% | 25 / 35 | 0 |
| 3904, -6352 | avenida_a | acidentado 36 | 15 | 0.8% | 1.1% | 51 / 60 | 0 |
| 1408, -3664 | avenida_a | agua 14 | 15 | 0.8% | 2.5% | 26 / 28 | 1 |
| -2432, 5056 | avenida_a | agua 16 | 17 | 1.3% | 2.5% | 14 / 28 | 0 |
| 2240, 3888 | avenida_b | acidentado 23 | 15 | 0.0% | 1.6% | 38 / 38 | 0 |
| 3792, 5584 | avenida_b | acidentado 29 | 17 | 4.2% | 0.2% | 14 / 44 | 0 |
| 352, -5408 | avenida_b | agua 18 | 15 | 0.7% | 4.0% | 13 / 28 | 0 |
| 3776, 1088 | avenida_c | acidentado 64 | 15 | 0.0% | 0.9% | 7 / 30 | 0 |
| 2832, -5488 | avenida_c | acidentado 23 | 15 | 0.9% | 0.2% | 4 / 24 | 0 |

Acesso a partir do asfalto no pivô: a pé ida e volta (só por cima das peças · aceitando queda de 3)

| pivô x, z | portas | baús/barris | baús tampados | colunas soterradas | lotes ligados | ligados sem sair das peças | maior degrau rua→lote | encaixes sem lote | árvore/água/terra sob teto (blocos) |
|---|---|---|---|---|---|---|---|---|---|
| 1392, 1072 | 107/107 (107 · 107) | 18/18 (18 · 18) | 0 | 2 | 14/14 | 14/14 | 0 | 0 | 0/0/0 |
| 2064, -1760 | 95/95 (95 · 95) | 18/18 (18 · 18) | 0 | 7 | 14/14 | 14/14 | 0 | 0 | 6/0/0 |
| -4160, 3248 | 102/102 (102 · 102) | 17/17 (17 · 17) | 0 | 3 | 14/14 | 14/14 | 0 | 0 | 2/0/0 |
| 3904, -6352 | 102/102 (29 · 102) | 16/16 (7 · 16) | 0 | 11 | 12/12 | 4/12 | 0 | 0 | 4/0/0 |
| 1408, -3664 | 95/95 (48 · 95) | 17/17 (10 · 17) | 0 | 6 | 12/12 | 6/12 | 0 | 0 | 0/0/0 |
| -2432, 5056 | 109/109 (109 · 109) | 16/16 (16 · 16) | 0 | 3 | 14/14 | 14/14 | 0 | 0 | 0/0/0 |
| 2240, 3888 | 89/96 (89 · 89) | 14/15 (14 · 14) | 0 | 3 | 12/12 | 12/12 | 0 | 0 | 31/0/0 |
| 3792, 5584 | 106/106 (84 · 106) | 18/18 (16 · 18) | 0 | 39 | 14/14 | 12/14 | 0 | 0 | 0/0/0 |
| 352, -5408 | 113/113 (113 · 113) | 16/16 (16 · 16) | 0 | 0 | 12/12 | 12/12 | 0 | 0 | 0/0/0 |
| 3776, 1088 | 93/103 (93 · 93) | 15/17 (15 · 15) | 0 | 109 | 10/12 | 10/12 | 0 | 0 | 0/0/0 |
| 2832, -5488 | 110/110 (110 · 110) | 16/16 (16 · 16) | 0 | 0 | 12/12 | 12/12 | 0 | 0 | 5/0/0 |

Ruas e missão (colunas)

| pivô x, z | colunas de rua | com chão | alcançáveis do pivô | completam a missão | na água | entradas de lote que completam | exemplos sem missão (x, y, z) |
|---|---|---|---|---|---|---|---|
| 1392, 1072 | 2321 | 2318 | 98.8% | 606 (26.1%) | 18 | 14/14 | (1332, 66, 1067); (1341, 78, 1068); (1350, 79, 1069) |
| 2064, -1760 | 2321 | 2318 | 98.7% | 939 (40.5%) | 0 | 14/14 | (2004, 64, -1765); (2013, 64, -1764); (2022, 64, -1762) |
| -4160, 3248 | 2321 | 2319 | 98.4% | 1406 (60.6%) | 28 | 14/14 | (-4220, 63, 3244); (-4210, 63, 3249); (-4201, 63, 3251) |
| 3904, -6352 | 2177 | 2047 | 97.3% | 456 (22.3%) | 2 | 12/12 | (3899, 72, -6412); (3899, 99, -6296); (3900, 101, -6301) |
| 1408, -3664 | 2177 | 2174 | 99.1% | 1462 (67.2%) | 49 | 12/12 | (1348, 63, -3669); (1428, 63, -3659); (1441, 63, -3664) |
| -2432, 5056 | 2321 | 2321 | 99.6% | 1366 (58.9%) | 58 | 14/14 | (-2492, 63, 5051); (-2483, 63, 5052); (-2424, 65, 5057) |
| 2240, 3888 | 2177 | 2162 | 99.4% | 1103 (51.0%) | 0 | 12/12 | (2235, 79, 3829); (2236, 89, 3871); (2237, 77, 3904) |
| 3792, 5584 | 2321 | 2321 | 90.3% | 1125 (48.5%) | 0 | 14/14 | (3787, 66, 5524); (3788, 103, 5625); (3790, 100, 5543) |
| 352, -5408 | 2177 | 2177 | 99.5% | 1415 (65.0%) | 71 | 12/12 | (292, 66, -5413); (335, 65, -5403); (348, 64, -5412) |
| 3776, 1088 | 2177 | 2175 | 80.6% | 845 (38.9%) | 22 | 12/12 | (3716, 116, 1083); (3725, 111, 1084); (3734, 108, 1085) |
| 2832, -5488 | 2177 | 2177 | 99.4% | 1205 (55.4%) | 0 | 12/12 | (2772, 70, -5493); (2781, 72, -5492); (2834, 82, -5491) |

Custo

| pivô x, z | montagem do jigsaw (ms) | gerar os chunks da área (s) | chunks | só escrever as peças (ms) | entidades de bloco (molde) | entidades de bloco (caixas) |
|---|---|---|---|---|---|---|
| 1392, 1072 | 332 | 23.0 | 120 | 309 | 423 | 405 |
| 2064, -1760 | 255 | 28.7 | 120 | 137 | 380 | 362 |
| -4160, 3248 | 227 | 42.6 | 120 | 92 | 447 | 427 |
| 3904, -6352 | 228 | 39.0 | 120 | 92 | 652 | 634 |
| 1408, -3664 | 195 | 30.5 | 120 | 73 | 375 | 358 |
| -2432, 5056 | 137 | 44.7 | 120 | 70 | 507 | 486 |
| 2240, 3888 | 212 | 26.9 | 120 | 52 | 464 | 444 |
| 3792, 5584 | 336 | 21.1 | 120 | 111 | 1126 | 1117 |
| 352, -5408 | 164 | 22.2 | 120 | 111 | 489 | 473 |
| 3776, 1088 | 139 | 23.8 | 132 | 151 | 414 | 405 |
| 2832, -5488 | 334 | 34.7 | 132 | 119 | 482 | 467 |

Medianas: montagem 227 ms; geração 28.7 s; 239 ms por chunk; escrita 111 ms; entidades de bloco nas caixas 444.

Ocorrências

- (1392, 1072): `a` 2 de 778 colunas soterradas, ex. (1401, 92, 1047)
- (2064, -1760): `a` sob teto: árvore 6, água 0, terra 0 (árvore em ar do molde 6), ex. (2042, 71, -1776)
- (2064, -1760): `res_playground` 1 de 69 colunas soterradas, ex. (2089, 100, -1701)
- (2064, -1760): `praca` 6 de 113 colunas soterradas, ex. (2054, 77, -1707)
- (-4160, 3248): `a` sob teto: árvore 2, água 0, terra 0 (árvore em ar do molde 2), ex. (-4185, 77, 3272)
- (-4160, 3248): `res_house_b` 3 de 177 colunas soterradas, ex. (-4177, 66, 3215)
- (3904, -6352): `res_town_b` entrada (3898, 102, -6310), rua y=102, degrau 0; a pé True, só peças False, com queda True
- (3904, -6352): `res_house_b` sob teto: árvore 3, água 0, terra 0 (árvore em ar do molde 3), ex. (3885, 77, -6388)
- (3904, -6352): `vagas` entrada (3910, 100, -6304), rua y=100, degrau 0; a pé True, só peças False, com queda True
- (3904, -6352): `res_town_b` entrada (3938, 71, -6387), rua y=71, degrau 0; a pé True, só peças False, com queda True
- (3904, -6352): `res_house_b` entrada (3938, 70, -6377), rua y=70, degrau 0; a pé True, só peças False, com queda True
- (3904, -6352): `res_house_b` 1 de 177 colunas soterradas, ex. (3941, 77, -6369)
- (3904, -6352): `res_town_a` entrada (3938, 85, -6327), rua y=85, degrau 0; a pé True, só peças False, com queda True
- (3904, -6352): `res_town_a` sob teto: árvore 1, água 0, terra 0 (árvore em ar do molde 1), ex. (3930, 86, -6340)
- (3904, -6352): `res_house_a` entrada (3938, 86, -6317), rua y=86, degrau 0; a pé True, só peças False, com queda True
- (3904, -6352): `lot_vacant` entrada (3955, 72, -6317), rua y=72, degrau 0; a pé True, só peças False, com queda True
- (3904, -6352): `lot_vacant` 10 de 34 colunas soterradas, ex. (3951, 79, -6316)
- (3904, -6352): `praca` entrada (3955, 77, -6327), rua y=77, degrau 0; a pé True, só peças False, com queda True
- (3904, -6352): rua interrompida em 54 pares de colunas, ex. (3900, 79, -6332) → (3901, 95, -6332); (3911, 70, -6384) → (3912, 62, -6384); (3912, 70, -6385) → (3912, 62, -6384); (3908, 79, -6335) → (3908, 96, -6334); (3909, 71, -6412) → (3909, 67, -6411); (3901, 75, -6346) → (3901, 72, -6345)
- (1408, -3664): `mercearia` entrada (1456, 63, -3658), rua y=63, degrau 0; a pé True, só peças False, com queda True
- (1408, -3664): `res_house_a` entrada (1450, 63, -3670), rua y=63, degrau 0; a pé True, só peças False, com queda True
- (1408, -3664): `res_house_a` 6 de 199 colunas soterradas, ex. (1457, 78, -3677)
- (1408, -3664): `res_town_b` entrada (1443, 63, -3630), rua y=63, degrau 0; a pé True, só peças False, com queda True
- (1408, -3664): `res_house_a` entrada (1433, 63, -3630), rua y=63, degrau 0; a pé True, só peças False, com queda True
- (1408, -3664): `lot_vacant` entrada (1373, 63, -3613), rua y=63, degrau 0; a pé True, só peças False, com queda True
- (1408, -3664): `praca` entrada (1383, 63, -3613), rua y=63, degrau 0; a pé True, só peças False, com queda True
- (1408, -3664): rua interrompida em 56 pares de colunas, ex. (1362, 64, -3669) → (1362, 67, -3668); (1382, 70, -3628) → (1382, 68, -3627); (1430, 65, -3663) → (1431, 63, -3663); (1431, 65, -3666) → (1432, 63, -3666); (1381, 69, -3650) → (1381, 72, -3651); (1419, 66, -3668) → (1420, 69, -3668)
- (-2432, 5056): `a` 3 de 778 colunas soterradas, ex. (-2425, 71, 5036)
- (2240, 3888): `res_house_b` 3 de 177 colunas soterradas, ex. (2260, 74, 3927)
- (2240, 3888): `res_house_b` sob teto: árvore 3, água 0, terra 0 (árvore em ar do molde 3), ex. (2207, 77, 3896)
- (2240, 3888): `res_town_b` sob teto: árvore 28, água 0, terra 0 (árvore em ar do molde 28), ex. (2201, 79, 3928)
- (2240, 3888): `res_town_b` 7 portas sem acesso a pé, ex. (2204, 79, 3936)
- (2240, 3888): `res_town_b` 1 baus sem acesso a pé, ex. (2199, 83, 3934)
- (3792, 5584): `res_town_b` entrada (3798, 91, 5542), rua y=91, degrau 0; a pé True, só peças False, com queda True
- (3792, 5584): `vagas` entrada (3786, 93, 5536), rua y=93, degrau 0; a pé True, só peças False, com queda True
- (3792, 5584): `vagas` 38 de 258 colunas soterradas, ex. (3770, 105, 5538)
- (3792, 5584): `res_house_b` 1 de 177 colunas soterradas, ex. (3755, 114, 5541)
- (3792, 5584): rua interrompida em 72 pares de colunas, ex. (3737, 106, 5551) → (3736, 102, 5551); (3788, 100, 5624) → (3788, 103, 5625); (3740, 107, 5557) → (3739, 109, 5557); (3764, 110, 5611) → (3765, 113, 5611); (3796, 104, 5597) → (3796, 107, 5596); (3778, 108, 5617) → (3779, 110, 5617)
- (3776, 1088): `res_town_a` entrada (3734, 109, 1082), rua y=109, degrau 0; a pé False, só peças False, com queda False
- (3776, 1088): `vagas` entrada (3728, 104, 1094), rua y=104, degrau 0; a pé False, só peças False, com queda False
- (3776, 1088): `c` 52 de 719 colunas soterradas, ex. (3767, 69, 1072)
- (3776, 1088): `res_house_a` 57 de 199 colunas soterradas, ex. (3726, 83, 1124)
- (3776, 1088): `res_town_a` 10 portas sem acesso a pé, ex. (3730, 109, 1072)
- (3776, 1088): `res_town_a` 2 baus sem acesso a pé, ex. (3729, 113, 1073)
- (3776, 1088): rua interrompida em 62 pares de colunas, ex. (3763, 72, 1085) → (3762, 75, 1085); (3757, 77, 1088) → (3757, 79, 1087); (3749, 67, 1140) → (3749, 70, 1141); (3817, 63, 1091) → (3817, 66, 1092); (3759, 70, 1092) → (3758, 73, 1092); (3742, 71, 1115) → (3743, 73, 1115)
- (2832, -5488): `c` sob teto: árvore 2, água 0, terra 0 (árvore em ar do molde 2), ex. (2826, 87, -5532)
- (2832, -5488): `res_house_b` sob teto: árvore 3, água 0, terra 0 (árvore em ar do molde 3), ex. (2842, 82, -5447)
- (2064, -1760) cruza com: evilcraft:dark_temple@129,-107
-   evilcraft:dark_temple Piece BoundingBox{minX=2064, minY=95, minZ=-1712, maxX=2072, maxY=103, maxZ=-1704} X Single[Left[ascension:residential_suburb_res_playground]] BoundingBox{minX=2071, minY=76, minZ=-1717, maxX=2089, maxY=99, maxZ=-1701}
- (1408, -3664) cruza com: irons_spellbooks:evoker_fort@92,-230
-   irons_spellbooks:evoker_fort Single[Left[irons_spellbooks:evoker_fort/camp_north]] BoundingBox{minX=1448, minY=63, minZ=-3680, maxX=1453, maxY=74, maxZ=-3662} X Single[Left[ascension:residential_suburb_avenida_a]] BoundingBox{minX=1348, minY=64, minZ=-3669, maxX=1468, maxY=69, maxZ=-3659}
-   irons_spellbooks:evoker_fort Single[Left[irons_spellbooks:evoker_fort/camp_north]] BoundingBox{minX=1448, minY=63, minZ=-3680, maxX=1453, maxY=74, maxZ=-3662} X Single[Left[ascension:residential_suburb_res_house_a]] BoundingBox{minX=1442, minY=48, minZ=-3688, maxX=1458, maxY=77, maxZ=-3670}
-   irons_spellbooks:evoker_fort Single[Left[irons_spellbooks:evoker_fort/decorations/shack]] BoundingBox{minX=1457, minY=63, minZ=-3685, maxX=1461, maxY=67, maxZ=-3681} X Single[Left[ascension:residential_suburb_res_house_a]] BoundingBox{minX=1442, minY=48, minZ=-3688, maxX=1458, maxY=77, maxZ=-3670}
-   irons_spellbooks:evoker_fort Single[Left[irons_spellbooks:evoker_fort/decorations/tower]] BoundingBox{minX=1458, minY=63, minZ=-3658, maxX=1462, maxY=70, maxZ=-3654} X Single[Left[ascension:residential_suburb_mercearia]] BoundingBox{minX=1448, minY=48, minZ=-3658, maxX=1464, maxY=74, maxZ=-3640}
-   irons_spellbooks:evoker_fort Single[Left[irons_spellbooks:evoker_fort/halves/medium_decorations]] BoundingBox{minX=1452, minY=63, minZ=-3661, maxX=1481, maxY=70, maxZ=-3646} X Single[Left[ascension:residential_suburb_avenida_a]] BoundingBox{minX=1348, minY=64, minZ=-3669, maxX=1468, maxY=69, maxZ=-3659}
-   irons_spellbooks:evoker_fort Single[Left[irons_spellbooks:evoker_fort/halves/medium_decorations]] BoundingBox{minX=1452, minY=63, minZ=-3661, maxX=1481, maxY=70, maxZ=-3646} X Single[Left[ascension:residential_suburb_mercearia]] BoundingBox{minX=1448, minY=48, minZ=-3658, maxX=1464, maxY=74, maxZ=-3640}

### Seed 20261230: 5 bairros em 640000 chunks, 5 medidos

Sorteio repetido em ordem inversa: 0 diferenças
Relevo (caixa da própria construção): plano 0, inclinado 1, acidentado 1, agua 3
Relevo (janela de 121 × 121 no pivô): plano 0, inclinado 2, acidentado 0, agua 3
Peças por sorteio: 15 peças × 3, 17 peças × 2
Sorteios (pivô x, z; modelo; peças; relevo e desnível): (-3584, 5568) avenida_a 15 inclinado 4; (-752, 960) avenida_b 17 acidentado 13; (2000, 3008) avenida_c 15 agua 11; (2016, -6288) avenida_a 15 agua 22; (2016, 480) avenida_a 17 agua 21
Locate: de (0,0) 0.548 s → -752, 0, 960; de (4000,4000) 0.401 s → 2000, 0, 3008; de (-4000,4000) 0.354 s → -3584, 0, 5568

Terreno e cruzamentos

| pivô x, z | modelo | relevo | peças | fora alterado | contorno >2 | degrau máx. contorno / peças | cruzamentos |
|---|---|---|---|---|---|---|---|
| -3584, 5568 | avenida_a | inclinado 4 | 15 | 0.0% | 2.3% | 14 / 18 | 0 |
| 2016, 480 | avenida_a | agua 21 | 17 | 0.0% | 2.5% | 8 / 21 | 0 |
| 2016, -6288 | avenida_a | agua 22 | 15 | 0.0% | 3.2% | 18 / 29 | 0 |
| -752, 960 | avenida_b | acidentado 13 | 17 | 0.0% | 0.5% | 10 / 17 | 1 |
| 2000, 3008 | avenida_c | agua 11 | 15 | 0.0% | 0.9% | 12 / 18 | 2 |

Acesso a partir do asfalto no pivô: a pé ida e volta (só por cima das peças · aceitando queda de 3)

| pivô x, z | portas | baús/barris | baús tampados | colunas soterradas | lotes ligados | ligados sem sair das peças | maior degrau rua→lote | encaixes sem lote | árvore/água/terra sob teto (blocos) |
|---|---|---|---|---|---|---|---|---|---|
| -3584, 5568 | 114/114 (114 · 114) | 16/16 (16 · 16) | 0 | 1 | 12/12 | 12/12 | 0 | 0 | 0/0/0 |
| 2016, 480 | 97/97 (97 · 97) | 16/16 (16 · 16) | 0 | 3 | 14/14 | 14/14 | 0 | 0 | 10/0/0 |
| 2016, -6288 | 90/90 (90 · 90) | 16/16 (16 · 16) | 0 | 1 | 12/12 | 12/12 | 0 | 0 | 0/0/0 |
| -752, 960 | 94/94 (94 · 94) | 18/18 (18 · 18) | 0 | 0 | 14/14 | 14/14 | 0 | 0 | 0/0/0 |
| 2000, 3008 | 81/81 (81 · 81) | 15/15 (15 · 15) | 0 | 2 | 12/12 | 12/12 | 0 | 0 | 0/0/0 |

Ruas e missão (colunas)

| pivô x, z | colunas de rua | com chão | alcançáveis do pivô | completam a missão | na água | entradas de lote que completam | exemplos sem missão (x, y, z) |
|---|---|---|---|---|---|---|---|
| -3584, 5568 | 2177 | 2177 | 97.6% | 2103 (96.6%) | 0 | 12/12 | (-3589, 57, 5511); (-3585, 57, 5513); (-3581, 57, 5518) |
| 2016, 480 | 2321 | 2289 | 99.0% | 1073 (46.9%) | 75 | 14/14 | (2011, 74, 420); (2012, 73, 515); (2014, 73, 503) |
| 2016, -6288 | 2177 | 2177 | 97.4% | 2120 (97.4%) | 88 | 12/12 | (2011, 105, -6264); (2013, 106, -6260); (2016, 109, -6265) |
| -752, 960 | 2321 | 2317 | 99.4% | 1747 (75.4%) | 1 | 14/14 | (-757, 65, 900); (-755, 63, 914); (-753, 63, 918) |
| 2000, 3008 | 2177 | 2177 | 99.5% | 2176 (100.0%) | 51 | 12/12 | (1973, 68, 3061) |

Custo

| pivô x, z | montagem do jigsaw (ms) | gerar os chunks da área (s) | chunks | só escrever as peças (ms) | entidades de bloco (molde) | entidades de bloco (caixas) |
|---|---|---|---|---|---|---|
| -3584, 5568 | 160 | 22.1 | 120 | 182 | 486 | 467 |
| 2016, 480 | 152 | 39.6 | 120 | 158 | 463 | 441 |
| 2016, -6288 | 191 | 20.4 | 120 | 74 | 395 | 375 |
| -752, 960 | 215 | 28.9 | 120 | 70 | 384 | 372 |
| 2000, 3008 | 187 | 15.8 | 132 | 75 | 411 | 393 |

Medianas: montagem 187 ms; geração 22.1 s; 184 ms por chunk; escrita 75 ms; entidades de bloco nas caixas 393.

Ocorrências

- (-3584, 5568): `res_house_b` 1 de 177 colunas soterradas, ex. (-3604, 66, 5529)
- (2016, 480): `res_house_b` 1 de 177 colunas soterradas, ex. (2031, 79, 519)
- (2016, 480): `a` 2 de 778 colunas soterradas, ex. (2041, 73, 489)
- (2016, 480): `a` sob teto: árvore 9, água 0, terra 0 (árvore em ar do molde 9), ex. (2051, 69, 462)
- (2016, 480): `res_house_b` sob teto: árvore 1, água 0, terra 0 (árvore em ar do molde 1), ex. (1976, 69, 500)
- (2016, -6288): `res_town_b` 1 de 265 colunas soterradas, ex. (2034, 74, -6337)
- (2000, 3008): `res_house_b` 2 de 177 colunas soterradas, ex. (2014, 66, 3046)
- (-752, 960) cruza com: unusual_prehistory:plains_fossil@-50,60
-   unusual_prehistory:plains_fossil PlainsFossilStructurePiece BoundingBox{minX=-803, minY=70, minZ=969, maxX=-793, maxY=72, maxZ=977} X Single[Left[ascension:residential_suburb_res_house_a]] BoundingBox{minX=-794, minY=56, minZ=967, maxX=-778, maxY=85, maxZ=985}
-   unusual_prehistory:plains_fossil PlainsFossilStructurePiece BoundingBox{minX=-803, minY=70, minZ=969, maxX=-793, maxY=72, maxZ=977} X Single[Left[ascension:residential_suburb_res_playground]] BoundingBox{minX=-811, minY=55, minZ=967, maxX=-795, maxY=78, maxZ=985}
- (2000, 3008) cruza com: mowziesmobs:wrought_chamber@125,186, nova_structures:underground_house@124,188
-   mowziesmobs:wrought_chamber Piece BoundingBox{minX=1991, minY=45, minZ=2961, maxX=2009, maxY=51, maxZ=2979} X Single[Left[ascension:residential_suburb_c]] BoundingBox{minX=1975, minY=48, minZ=2959, maxX=2018, maxY=78, maxZ=3002}
-   nova_structures:underground_house Single[Left[nova_structures:underground_house/underground_house_trap_5]] BoundingBox{minX=1973, minY=41, minZ=2997, maxX=1984, maxY=49, maxZ=3008} X Single[Left[ascension:residential_suburb_c]] BoundingBox{minX=1975, minY=48, minZ=2959, maxX=2018, maxY=78, maxZ=3002}

## Anexo: sorteios da construção antiga

### Seed 19001918: 17 bairros em 640000 chunks, 15 medidos

Sorteio repetido em ordem inversa: 0 diferenças
Relevo (caixa da própria construção): plano 2, inclinado 5, acidentado 7, agua 3
Relevo (janela de 121 × 121 no pivô): plano 0, inclinado 2, acidentado 9, agua 6
Peças por sorteio: 1 peças × 17
Sorteios (pivô x, z; modelo; peças; relevo e desnível): (-5040, 2528) a 1 agua 17; (-2720, -656) b 1 acidentado 23; (-2688, -2848) a 1 acidentado 20; (-2160, 2480) a 1 inclinado 10; (-1984, 4736) c 1 inclinado 4; (-1328, -3776) a 1 acidentado 13; (-1200, 3104) b 1 plano 3; (-1200, 4128) b 1 inclinado 7; (-752, -4352) a 1 acidentado 14; (-608, 1792) b 1 inclinado 5; (48, -5728) a 1 acidentado 28; (1200, -1888) b 1 acidentado 25; (1792, -3760) a 1 agua 12; (5696, 416) a 1 acidentado 18; (5760, 4720) a 1 inclinado 4; (5808, 2464) a 1 agua 11; (6176, 1152) b 1 plano 3
Locate: de (0,0) 0.270 s → -608, 0, 1792; de (4000,4000) 0.431 s → 5808, 0, 2464; de (-4000,4000) 0.275 s → -5040, 0, 2528

### Seed 20261230: 13 bairros em 640000 chunks, 13 medidos

Sorteio repetido em ordem inversa: 0 diferenças
Relevo (caixa da própria construção): plano 0, inclinado 7, acidentado 3, agua 3
Relevo (janela de 121 × 121 no pivô): plano 0, inclinado 1, acidentado 4, agua 8
Peças por sorteio: 1 peças × 13
Sorteios (pivô x, z; modelo; peças; relevo e desnível): (-6048, 4848) a 1 agua 8; (-5936, 3120) c 1 inclinado 6; (-4256, 5472) a 1 acidentado 19; (-3824, -3760) a 1 inclinado 5; (-3792, -576) b 1 agua 10; (-3536, 5568) b 1 inclinado 4; (-2976, 3280) b 1 inclinado 9; (-1280, 5712) a 1 acidentado 16; (-528, 960) a 1 inclinado 11; (144, -2112) a 1 agua 17; (960, 3936) a 1 inclinado 6; (3376, 48) a 1 acidentado 17; (5632, 784) c 1 inclinado 11
Locate: de (0,0) 0.368 s → -528, 0, 960; de (4000,4000) 0.382 s → 960, 0, 3936; de (-4000,4000) 0.468 s → -5936, 0, 3120
