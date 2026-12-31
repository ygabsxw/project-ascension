Reprovado
FINAL

# Resultado do teste de geração, rodada 4

Revisão `ec8750f`. Linux, 4 CPU, 15 GB, JDK 21. O medidor Java compilou e rodou **sem correção**. Pack, tools, construções e limites não mudaram.

```console
python3 tests/geracao/teste_geracao.py --eula --usinas --minutos 60 --por-relevo-prioridade 10
```

Saída 1. Todos os casos escolhidos foram medidos (15 na seed 19001918, 6 na 20261230). As comparações e sondagens que vão além do comando usaram um mod temporário, fora do repositório, em lançamentos separados; os números delas podem diferir um pouco dos oficiais (ver item 6).

## Resumo

1. **Reprovado** por três motivos: as 13 usinas medidas passam muito do limite de 50 blocos perdidos; um barril de loot foi substituído por um casulo; um locate levou 5,02 s.
2. A correção de colisão funcionou nos dois casos da rodada 3.
3. O limite de 50 **não** separa dano de variação normal.
4. **Achado mais sério, anterior à correção:** com a mesma seed, o mapa de biomas muda de um lançamento do servidor para outro, e com ele as usinas que existem.

## 1. Quantas usinas, sorteio em uma thread

| Seed | A acidentado | A água | B acidentado | B água | Total | Diferenças na ordem inversa |
|---|---:|---:|---:|---:|---:|---:|
| 19001918 | 1 | 1 | 2 | 2 | 6 | 0 |
| 20261230 | 2 | 1 | 1 | 0 | 4 | 0 |
| Soma | 3 | 2 | 3 | 2 | **10** | 0 |

Mínimo 10: passou sem folga. Plano 0, inclinado 0. Em outros lançamentos a seed 19001918 deu 6 ou 7 e a 20261230 tem 4 ou 5 (item 6).

## 2. Seed 20261230: os dois casos da rodada 3

As duas usinas continuam nascendo, e **as duas estruturas saíram de cima**.

| | (5656, 3112), rodada 3 → 4 | (−1992, 4440), rodada 3 → 4 |
|---|---|---|
| `nexus_tower` / `plains_fossil` em cima | torre → nenhuma | fóssil e torre → nenhum |
| Blocos do molde perdidos (oficial) | não contado → 19.908 | não contado → 16.620 |
| Portas | 28/28 → 28/28 | 27/28 → 28/28 |
| Baús | 10/10 → 29/29 | 10/10 → 29/29 |
| Colunas soterradas (≤ 20) | 36 → 1 | 9 → 1 |

Com o mesmo contador em `c8d083b` e `ec8750f`, em (5656, 3112) a torre (x 5616–5634, y 75–122, z 3101–3120) apagava 2.898 blocos, 2.150 deles visíveis acima do piso; agora são 0. Em (−1992, 4440), o fóssil e a torre tiravam 31 blocos (incluindo a porta); agora 0.

O total de baús subiu porque a usina ganhou barris com loot depois da rodada 3 (`1310960`).

## 3. Por caso

Em água, só a integridade é julgada. Baús e portas são os da própria usina.

| Seed | V | x, z | Relevo (desnível) | Perdidos / molde | Baús | Portas | Soterradas (≤ 20) | Fora alterado (≤ 5%) | Contorno >2 (≤ 5%) |
|---|---|---|---|---|---|---|---:|---:|---:|
| 19001918 | A | 3064, −632 | acidentado (34) | 7.016 / 197.239 | 29/29 | 28/28 | 3 | 0,0% | 0,4% |
| 19001918 | A | −712, −968 | água (19) | 22.110 / 197.239 | 29/29 | 28/28 | 1 | 0,0% | 0,4% |
| 19001918 | B | −4632, −3384 | acidentado (25) | 9.023 / 216.900 | 27/27 | 31/31 | 8 | 0,1% | 2,4% |
| 19001918 | B | −5832, 440 | acidentado (47) | 10.927 / 216.900 | 27/27 | 31/31 | 6 | 0,2% | 0,8% |
| 19001918 | B | −1896, 568 | água (13) | 26.473 / 216.900 | 27/27 | 31/31 | 2 | 4,2% | 3,6% |
| 19001918 | B | 4328, −664 | água (39) | 14.398 / 216.900 | **26/27** | 31/31 | 1 | 0,0% | 3,2% |
| 19001918 | A (ref.) | −8664, −11096 | inclinado (10) | 19.173 / 197.239 | 29/29 | 28/28 | 7 | 0,0% | 0,2% |
| 19001918 | A (ref.) | −15768, −1000 | inclinado (8) | 22.771 / 197.239 | 29/29 | 28/28 | 5 | 0,1% | 3,0% |
| 19001918 | B (ref.) | −8792, 3144 | água (64) | 17.494 / 216.900 | 27/27 | 31/31 | 1 | 0,0% | 1,4% |
| 20261230 | A | −1032, −2296 | acidentado (39) | 11.010 / 197.239 | 29/29 | 28/28 | 5 | 0,0% | 1,0% |
| 20261230 | A | 5656, 3112 | acidentado (15) | 19.908 / 197.239 | 29/29 | 28/28 | 1 | 0,0% | 0,2% |
| 20261230 | A | −1992, 4440 | água (37) | 16.620 / 197.239 | 29/29 | 28/28 | 1 | 0,0% | 0,8% |
| 20261230 | B | −2248, −2104 | acidentado (58) | 23.144 / 216.900 | 27/27 | 31/31 | 0 | 0,0% | 1,0% |

"ref." são as três referências fora da área; não entram na frequência. O aviário em (3224, 8) passou nas sete posições. Nenhum cruzamento com os 38 IDs protegidos.

### O limite de 50 separa dano de variação normal?

**Não.** A menor usina perdeu 7.016 blocos, 140 vezes o limite, sem nenhum dano aparente nas outras medidas. Classificando bloco a bloco (lançamento separado):

| x, z | Total | Rua e trilha | Terreno natural trocado | Outra estrutura | Construído ou ar | Visíveis acima do piso |
|---|---:|---:|---:|---:|---:|---:|
| 3064, −632 | 7.023 | 868 | 6.153 | 2 | 0 | 0 |
| −712, −968 | 22.277 | 453 | 21.815 | 0 | 9 | 0 |
| −4632, −3384 | 9.009 | 116 | 8.667 | **225** | 1 | **39** |
| −5832, 440 | 10.914 | 115 | 10.762 | 0 | 37 | 0 |
| −1896, 568 | 26.328 | 120 | 26.170 | 0 | 38 | 3 |
| 4328, −664 | 17.102 | 56 | 17.045 | 0 | 1 | 1 |
| −8664, −11096 | 18.854 | 579 | 18.275 | 0 | 0 | 0 |
| −15768, −1000 | 22.778 | 481 | 22.268 | 0 | 29 | 3 |
| −8792, 3144 | 17.630 | 100 | 17.464 | 0 | 66 | 0 |
| −1032, −2296 | 10.956 | 626 | 10.274 | 0 | 56 | 0 |
| 5656, 3112 | 19.790 | 724 | 19.060 | 0 | 6 | 4 |
| −1992, 4440 | 16.530 | 801 | 15.715 | 0 | 14 | 1 |
| −2248, −2104 | 21.481 | 98 | 21.371 | 0 | 12 | 2 |

- **Terreno natural trocado:** veios de minério, terra, cascalho, granito e pedras de mods entram depois das estruturas e substituem pedra e andesito do molde. Parte fica à mostra (minério e terra em paredes), mas acontece em todo mundo. A categoria inclui trocas em `cobblestone` e `mossy_cobblestone`, então pode esconder dano nesses dois.
- **Rua e trilha:** **erro do medidor.** Essas peças são `terrain_matching`, acompanham o relevo, e `conferirBlocos` compara na posição rígida. O `tfmg:asphalt` "virando ar" é quase todo isso. Não foram conferidas de outra forma.
- "Visíveis acima do piso": peças rígidas, expostos ao ar, sem terreno natural nem água. Depois da correção vai de 0 a 39; com a torre em cima era cerca de 2.150. É uma métrica candidata, **não aplicada**. Ela sozinha não pegaria o fóssil (25) nem o barril (1), que as checagens de porta e baú pegam.

## 4. Locate da usina (limite 5 s)

| Seed | (0, 0) | (4000, 4000) | (−4000, 4000) |
|---|---|---|---|
| 19001918 | 1,31 s, (−720, −976) | 1,60 s, (7648, 5248) | 1,58 s, (−8800, 3136) |
| 20261230 | **5,02 s**, (−2256, −2112) | 1,33 s, (5648, 3104) | 1,11 s, (−2000, 4432) |

Repetições de (0, 0) na seed 20261230, em mundos novos: 3,74 e 4,12 s quando o destino é (−2256, −2112); 1,32 a 1,89 s (cinco vezes) quando é (432, 192). O tempo depende de a usina próxima existir naquele lançamento.

## 5. Antes (`c8d083b`) e depois (`ec8750f`)

Mesma área (800 × 800 chunks), mesmo contador, sorteio em uma thread. Cada valor é um lançamento.

| Seed | Estrutura | Antes | Depois | Removidos em todos os lançamentos | Controle (só "depois") |
|---|---|---|---|---:|---:|
| 19001918 | `nexus_tower` | 97, 94, 95 | 95, 95, 94 | 1 | 0 |
| 19001918 | `plains_fossil` | 296, 296, 297 | 294, 296, 291 | 5 | 1 |
| 19001918 | `cliff_fossil` | 26, 26, 26 | 26, 26, 26 | 0 | 0 |
| 20261230 | `nexus_tower` | 93, 93 | 91, 90 | 4 | 1 |
| 20261230 | `plains_fossil` | 322, 325 | 313, 311 | 12 | 0 |
| 20261230 | `cliff_fossil` | 20, 20 | 19, 19 | 1 | 0 |

A correção tira de 0% a 5% dos inícios. A missão do `plains_fossil` não fica prejudicada em quantidade.

**Locate do `plains_fossil`**, três mundos por revisão (mínimo–máximo, em segundos):

| Seed | Origem | Antes | Depois |
|---|---|---|---|
| 19001918 | (0, 0) | 0,30–0,33 | 0,31–0,39 |
| 19001918 | (4000, 4000) | 0,10 | 0,11–0,12 |
| 19001918 | (−4000, 4000) | 0,06–0,08 | 0,07–0,09 |
| 20261230 | (0, 0) | 0,04–0,08 | 0,04 |
| 20261230 | (4000, 4000) | 0,09–0,14 | 0,10–0,13 |
| 20261230 | (−4000, 4000) | 0,07–0,08 | 0,07–0,09 |

Os destinos são os mesmos antes e depois.

## 6. Paralelo contra uma thread, e a variação entre lançamentos

**Paralelo não muda a contagem.** No mesmo processo, quatro sorteios da usina em 3 threads (dois só com os conjuntos medidos, dois com todos os `ascension`) deram a mesma lista do sorteio em uma thread: 7 = 7 e 4 = 4.

**Mas a contagem muda entre lançamentos, e isso afeta o jogo real.**

- Sem nenhum mod de teste, só com `locate structure` a partir de (0, 0) na seed 20261230, quatro mundos novos deram 3.090, 472, 472 e 3.090 blocos.
- No chunk (27, 12) o bioma é `minecraft:plains` em uns lançamentos (a usina nasce) e `bloomingnature:cypress_fields` em outros (não nasce): 4 de 4 sondagens bateram, no sorteio e no mundo real.
- Na seed 19001918, o mesmo ocorre no chunk (194, 250), a usina em (3104, 4000).
- Amostrando 40.000 pontos, lançamentos diferentes divergem em 448 a 1.622 (seed 19001918) e 827 (um par, seed 20261230). As alturas amostradas são idênticas. Das 1.917 posições que variaram em quatro lançamentos da 19001918, **todas** envolvem um bioma do Let's Do Blooming Nature.
- Acontece também em `c8d083b`; não vem da correção de colisão.

**Causa provável, não provada:** o Blooming Nature registra biomas pelo Biolith (`replaceOverworld` e `addSubOverworld`), e o Biolith guarda os pedidos em `HashMap` com chave `ResourceKey`, sem ordem fixa entre execuções da JVM.

**Consequência inferida, não testada:** um mundo existente, depois de reiniciar o servidor, pode gerar chunks novos com outro mapa de biomas (emendas de terreno e estruturas diferentes). Vale investigar antes de publicar.

À parte, em um lançamento um `plains_fossil` (chunk −301, −137) apareceu no sorteio em uma ordem e não na inversa. Causa não apurada.

## Falhas

| Onde | Peça | O que houve | Causa |
|---|---|---|---|
| B, (4328, −664), seed 19001918 | `b_turbina`, local (48, 23, 6), mundo (4325, 63, −661) | barril de loot virou `crittersandcompanions:silk_cocoon` (visto em dois lançamentos) | provável: a definição do casulo no mod só recusa água e grava um bloco abaixo de um ponto de ar, sobre o que houver |
| (0, 0), seed 20261230 | — | locate em 5,02 s | a usina de (432, 192) não nasceu nesse lançamento (bioma), e a busca foi a 3,1 km |
| As 13 usinas do item 3 | várias | mais de 50 blocos perdidos | terreno natural e erro do medidor nas ruas (item 3) |

**Dano visto que nenhuma checagem separa:** em (−4632, −3384), um `bloomingnature:tree_stump` (x −4608 a −4600, y 76 a 85, z −3416 a −3408) nasce sobre a `b_bombas` e troca 225 blocos, 39 visíveis acima do piso. Não está entre os 38 IDs protegidos.

## O que não foi medido

- Usina em terreno plano ou inclinado dentro da área (nenhuma no lançamento oficial; só as duas referências).
- Relevo e integridade das usinas de (3104, 4000) e (432, 192), que só existem em alguns lançamentos.
- Ruas e trilhas bloco a bloco.
- Reinício de um mundo já salvo, e o efeito de desligar os biomas do Blooming Nature.
- Frequência dos outros tipos de construção, outras dimensões, cliente, aparência, multiplayer e TPS.
