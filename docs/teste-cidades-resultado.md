reprovado
PARCIAL

# Teste das cidades (revisão df8e118) — parcial da etapa 1

Subúrbio e hospital, seeds 19001918 e 20261230, 800 × 800 chunks, todos os sorteios medidos (35 e 17).
Faltam: base 6d82e8d, as outras cinco cidades, tempo do script, parada do servidor e terceiros antes/depois.

| | subúrbio | hospital |
|---|---|---|
| sorteios (19001918 + 20261230) | 21 + 14 = **35** (meta 24 de 30: passa) | 9 + 8 = 17 (base a medir) |
| portas a pé desde a rua | 3279/3337 | 690/691 |
| baús / barris a pé | 458/470 e 112/113 | 152/153 e 80/81 |
| casos com algo inacessível | **9 de 35** | **2 de 17** |
| casos com mais de 20 colunas soterradas | **1** (441 colunas) | 0 (máximo 1) |
| lotes ligados só pela rua / por qualquer chão | 442/456 e 453/456 | 145/153 e 152/153 |
| terreno alterado fora, acima de 5% | 2 casos (máx. 10,9%) | 2 casos (máx. 18,0%) |

Reprova: há portas e baús sem acesso e um bairro soterrado. Falhas, coordenadas e causas completas saem no relatório final.

- Subúrbio (−3696, 1184): `res_house_a` 199/226 e `res_town_b` 242/289 colunas soterradas, ex. (−3686, 63, 1224) e (−3647, 60, 1210). A rua desce até y 35–39 num buraco e leva os lotes junto.
- Árvore dentro de casa: 19 bairros de subúrbio e 11 hospitais. É a causa provável de quase todas as portas inacessíveis, ex. `res_town_b` em (−3012, 72, 3260).
- Exclusão: hospital (−384, 416) cruza `iceandfire:pixie_village` (protegida) e `ascension:abandoned_data_center_c`.
- Log: nenhuma linha de erro `ascension_ruas`. Não medido em jogo: cliente, missão com jogador, aparência.
