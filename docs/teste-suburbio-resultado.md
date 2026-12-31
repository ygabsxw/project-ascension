reprovado
PARCIAL

# Teste do subúrbio (piloto, revisão c7868e3): parcial da seed 19001918

Ainda faltam a seed 20261230, a comparação com `6d82e8d` e a junção com `--par`.

A saída automática do teste foi **APROVADO** (8 de 8 casos, sem perda de blocos com loot nem de portas), mas ela só cobra acesso e soterramento da usina. O veredito acima aplica ao bairro os mesmos limites:

- (2240, 3888), `res_town_b`: 89/96 portas e 14/15 baús a pé. 7 portas e 1 baú sem acesso, ex. (2204, 79, 3936) e (2199, 83, 3934). Há 28 blocos de tronco ou folha sob o teto da peça, em (2201, 79, 3928): árvore dentro da casa é a causa provável.
- (3776, 1088), `res_town_a` e `vagas`: 93/103 portas e 15/17 baús. Os dois lotes não se ligam à rua, entradas (3734, 109, 1082) e (3728, 104, 1094), em encosta de desnível 64.
- (3776, 1088): 109 colunas soterradas (limite 20), sendo 52 no centro `c` em (3767, 69, 1072) e 57 em `res_house_a` em (3726, 83, 1124).

**Ressalva desta versão:** em coluna com água o medidor tomava o fundo como chão da rua. Os degraus de 9, 7 e 3 blocos em lotes ligados e a coluna "na água" estão errados. Portas, baús, soterramento e terreno não usam essa altura para os alvos. A correção e a repetição desta seed vêm a seguir.

## Comando

```console
python3 tests/geracao/teste_geracao.py --eula --seed 19001918 --so ascension:residential_suburb --por-relevo-prioridade 10 --minutos 60 --dir ~/asc-sub-19001918
```

## Mudanças no medidor (só `tests/geracao`; nenhum limite alterado)

O comando como estava não media parte do pedido: o locate só existia para a usina, o acesso partia da borda da área e o soterramento das outras construções saía fixo em 0. Acrescentei essas medições em `Medicao.java` e o resumidor `resumo_suburbio.py`.

## Números

### Seed 19001918: 8 bairros em 640000 chunks, 8 medidos

Relevo (caixa da própria construção): plano 0, inclinado 0, acidentado 6, agua 2
Relevo (janela de 121 × 121 no pivô): plano 0, inclinado 0, acidentado 6, agua 2
Peças por sorteio: 15 peças × 4, 17 peças × 4
Sorteios (pivô x, z; modelo; peças; relevo e desnível): (-4160, 3248) avenida_a 17 acidentado 14; (-2432, 5056) avenida_a 17 agua 16; (1392, 1072) avenida_a 17 acidentado 31; (1408, -3664) avenida_a 15 agua 14; (2064, -1760) avenida_a 17 acidentado 33; (2240, 3888) avenida_b 15 acidentado 23; (2832, -5488) avenida_c 15 acidentado 23; (3776, 1088) avenida_c 15 acidentado 64
Locate: de (0,0) 0.711 s → 1392, 0, 1072; de (4000,4000) 0.530 s → 2240, 0, 3888; de (-4000,4000) 0.409 s → -4160, 0, 3248

Terreno e cruzamentos

| pivô x, z | modelo | relevo | peças | fora alterado | contorno >2 | degrau máx. contorno / peças | cruzamentos |
|---|---|---|---|---|---|---|---|
| 1392, 1072 | avenida_a | acidentado 31 | 17 | 1.1% | 1.4% | 12 / 20 | 0 |
| 2064, -1760 | avenida_a | acidentado 33 | 17 | 0.0% | 1.1% | 28 / 28 | 1 |
| -4160, 3248 | avenida_a | acidentado 14 | 17 | 0.8% | 2.1% | 25 / 35 | 0 |
| 1408, -3664 | avenida_a | agua 14 | 15 | 0.8% | 2.5% | 26 / 28 | 1 |
| -2432, 5056 | avenida_a | agua 16 | 17 | 1.3% | 2.5% | 14 / 28 | 0 |
| 2240, 3888 | avenida_b | acidentado 23 | 15 | 0.0% | 1.6% | 38 / 38 | 0 |
| 3776, 1088 | avenida_c | acidentado 64 | 15 | 0.0% | 0.9% | 7 / 30 | 0 |
| 2832, -5488 | avenida_c | acidentado 23 | 15 | 0.9% | 0.2% | 4 / 24 | 0 |

Acesso a partir do asfalto no pivô: a pé ida e volta (só por cima das peças · aceitando queda de 3)

| pivô x, z | portas | baús/barris | baús tampados | colunas soterradas | lotes ligados | ligados sem sair das peças | maior degrau rua→lote | encaixes sem lote | árvore/água/terra sob teto (blocos) |
|---|---|---|---|---|---|---|---|---|---|
| 1392, 1072 | 107/107 (107 · 107) | 18/18 (18 · 18) | 0 | 2 | 14/14 | 14/14 | 0 | 0 | 0/0/0 |
| 2064, -1760 | 95/95 (95 · 95) | 18/18 (18 · 18) | 0 | 7 | 14/14 | 14/14 | 0 | 0 | 6/0/0 |
| -4160, 3248 | 102/102 (102 · 102) | 17/17 (17 · 17) | 0 | 3 | 14/14 | 14/14 | 9 | 0 | 2/0/0 |
| 1408, -3664 | 95/95 (48 · 95) | 17/17 (10 · 17) | 0 | 6 | 12/12 | 6/12 | 0 | 0 | 0/0/0 |
| -2432, 5056 | 109/109 (109 · 109) | 16/16 (16 · 16) | 0 | 3 | 14/14 | 14/14 | 3 | 0 | 0/0/0 |
| 2240, 3888 | 89/96 (89 · 89) | 14/15 (14 · 14) | 0 | 3 | 12/12 | 12/12 | 0 | 0 | 31/0/0 |
| 3776, 1088 | 93/103 (93 · 93) | 15/17 (15 · 15) | 0 | 109 | 10/12 | 10/12 | 7 | 0 | 2/0/0 |
| 2832, -5488 | 110/110 (110 · 110) | 16/16 (16 · 16) | 0 | 0 | 12/12 | 12/12 | 0 | 0 | 5/0/0 |

Ruas e missão (colunas)

| pivô x, z | colunas de rua | com chão | alcançáveis do pivô | completam a missão | na água | entradas de lote que completam | exemplos sem missão (x, y, z) |
|---|---|---|---|---|---|---|---|
| 1392, 1072 | 2321 | 2318 | 98.7% | 606 (26.1%) | 48 | 14/14 | (1332, 66, 1067); (1341, 78, 1068); (1350, 79, 1069) |
| 2064, -1760 | 2321 | 2318 | 98.7% | 939 (40.5%) | 0 | 14/14 | (2004, 64, -1765); (2013, 64, -1764); (2022, 64, -1762) |
| -4160, 3248 | 2321 | 2319 | 98.4% | 1335 (57.6%) | 280 | 14/14 | (-4220, 63, 3244); (-4210, 63, 3249); (-4201, 63, 3251) |
| 1408, -3664 | 2177 | 2174 | 98.9% | 1421 (65.4%) | 196 | 12/12 | (1348, 63, -3669); (1428, 49, -3659); (1441, 59, -3664) |
| -2432, 5056 | 2321 | 2321 | 99.6% | 1302 (56.1%) | 434 | 14/14 | (-2492, 63, 5051); (-2483, 53, 5052); (-2424, 65, 5057) |
| 2240, 3888 | 2177 | 2162 | 99.4% | 1103 (51.0%) | 0 | 12/12 | (2235, 79, 3829); (2236, 89, 3871); (2237, 77, 3904) |
| 3776, 1088 | 2177 | 2174 | 80.6% | 576 (26.5%) | 435 | 12/12 | (3716, 116, 1083); (3725, 111, 1084); (3734, 108, 1085) |
| 2832, -5488 | 2177 | 2177 | 99.4% | 1205 (55.4%) | 0 | 12/12 | (2772, 70, -5493); (2781, 72, -5492); (2834, 82, -5491) |

Custo

| pivô x, z | montagem do jigsaw (ms) | gerar os chunks da área (s) | chunks | só escrever as peças (ms) | entidades de bloco (molde) | entidades de bloco (caixas) |
|---|---|---|---|---|---|---|
| 1392, 1072 | 329 | 22.6 | 120 | 229 | 423 | 405 |
| 2064, -1760 | 250 | 28.1 | 120 | 93 | 380 | 362 |
| -4160, 3248 | 225 | 42.1 | 120 | 95 | 447 | 427 |
| 1408, -3664 | 194 | 37.7 | 120 | 73 | 375 | 358 |
| -2432, 5056 | 137 | 43.4 | 120 | 69 | 507 | 486 |
| 2240, 3888 | 210 | 26.7 | 120 | 67 | 464 | 444 |
| 3776, 1088 | 138 | 23.6 | 132 | 75 | 414 | 405 |
| 2832, -5488 | 315 | 34.6 | 132 | 98 | 482 | 467 |

Medianas: montagem 217 ms; geração 31.3 s; 248 ms por chunk; escrita 84 ms; entidades de bloco nas caixas 416.

Ocorrências

- (1392, 1072): `a` 2 de 778 colunas soterradas, ex. (1401, 92, 1047)
- (2064, -1760): `a` sob teto: árvore 6, água 0, terra 0, ex. (2042, 71, -1776)
- (2064, -1760): `res_playground` 1 de 69 colunas soterradas, ex. (2089, 100, -1701)
- (2064, -1760): `praca` 6 de 113 colunas soterradas, ex. (2054, 77, -1707)
- (-4160, 3248): `a` sob teto: árvore 2, água 0, terra 0, ex. (-4185, 77, 3272)
- (-4160, 3248): `res_house_b` 3 de 177 colunas soterradas, ex. (-4177, 66, 3215)
- (1408, -3664): `mercearia` entrada (1456, 63, -3658), rua y=63, degrau 0; a pé True, só peças False, com queda True
- (1408, -3664): `res_house_a` entrada (1450, 63, -3670), rua y=63, degrau 0; a pé True, só peças False, com queda True
- (1408, -3664): `res_house_a` 6 de 199 colunas soterradas, ex. (1457, 78, -3677)
- (1408, -3664): `res_town_b` entrada (1443, 63, -3630), rua y=63, degrau 0; a pé True, só peças False, com queda True
- (1408, -3664): `res_house_a` entrada (1433, 63, -3630), rua y=63, degrau 0; a pé True, só peças False, com queda True
- (1408, -3664): `lot_vacant` entrada (1373, 63, -3613), rua y=63, degrau 0; a pé True, só peças False, com queda True
- (1408, -3664): `praca` entrada (1383, 63, -3613), rua y=63, degrau 0; a pé True, só peças False, com queda True
- (-2432, 5056): `a` 3 de 778 colunas soterradas, ex. (-2425, 71, 5036)
- (2240, 3888): `res_house_b` 3 de 177 colunas soterradas, ex. (2260, 74, 3927)
- (2240, 3888): `res_house_b` sob teto: árvore 3, água 0, terra 0, ex. (2207, 77, 3896)
- (2240, 3888): `res_town_b` sob teto: árvore 28, água 0, terra 0, ex. (2201, 79, 3928)
- (2240, 3888): `res_town_b` 7 portas sem acesso a pé, ex. (2204, 79, 3936)
- (2240, 3888): `res_town_b` 1 baus sem acesso a pé, ex. (2199, 83, 3934)
- (3776, 1088): `res_town_a` entrada (3734, 109, 1082), rua y=109, degrau 0; a pé False, só peças False, com queda False
- (3776, 1088): `vagas` entrada (3728, 104, 1094), rua y=104, degrau 0; a pé False, só peças False, com queda False
- (3776, 1088): `c` 52 de 719 colunas soterradas, ex. (3767, 69, 1072)
- (3776, 1088): `c` sob teto: árvore 2, água 0, terra 0, ex. (3779, 66, 1073)
- (3776, 1088): `res_house_a` 57 de 199 colunas soterradas, ex. (3726, 83, 1124)
- (3776, 1088): `res_town_a` 10 portas sem acesso a pé, ex. (3730, 109, 1072)
- (3776, 1088): `res_town_a` 2 baus sem acesso a pé, ex. (3729, 113, 1073)
- (2832, -5488): `c` sob teto: árvore 2, água 0, terra 0, ex. (2826, 87, -5532)
- (2832, -5488): `res_house_b` sob teto: árvore 3, água 0, terra 0, ex. (2842, 82, -5447)
- (2064, -1760) cruza com: evilcraft:dark_temple@129,-107
- (1408, -3664) cruza com: irons_spellbooks:evoker_fort@92,-230

