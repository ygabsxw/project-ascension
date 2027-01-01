reprovado
FINAL

# Teste das cidades (revisão df8e118) — 01/01/2027
Servidor descartável, 800 × 800 chunks, seeds 19001918 (S19) e 20261230 (S20), base 6d82e8d nas mesmas seeds.
Subúrbio e hospital: todos os sorteios medidos nas duas seeds (52). Outras cinco: só S19, até 3 casos por modelo e relevo (30).
Pack, tools, construções e limites não mudaram. Nenhuma linha de erro `ascension_ruas` no log.
Vereditos automáticos: S19 aprovado (só cobre a usina), S20 reprovado (exclusão do hospital), `--par` e `validar_suburbio` reprovados, etapa 2 aprovada.

| Cidade | Veredito | Motivo principal |
|---|---|---|
| Subúrbio | **reprovado** | 9 de 35 com porta ou baú inacessível; 1 soterrado; script de ruas deixa trechos sem subida |
| Hospital | **reprovado** | 2 de 17 com item inacessível; 1 lote sem caminho; cruza estrutura protegida |
| Shopping | **reprovado** | 1 soterrado (577 colunas); 2 lotes sem caminho; portão da doca inalcançável |
| Metrô | **reprovado** | nascem 79% da base; vagão da estação A sem ida e volta; 3 soterrados |
| Quartel | **reprovado** | 1 de 7 com porta e 2 lotes sem caminho (encosta de 69 blocos) |
| Esportes | **inconclusivo** | nenhum sorteio na S19 (a base tinha 1); nada medido |
| Mangue | **reprovado** | o único caso tem 43 colunas soterradas |
## 1. Quantos nascem
| Cidade | base 6d82e8d | df8e118 | % | meta |
|---|---:|---:|---:|---|
| Subúrbio (S19+S20) | 18+15 = 33 | 21+14 = **35** | 106 | 24 de 30: passa |
| Hospital (S19+S20) | 10+6 = 16 | 9+8 = 17 | 106 | 85%: passa |
| Shopping / Metrô (S19) | 13 / 14 | 18 / 11 | 138 / **79** | passa / **falha** |
| Quartel / Esportes / Mangue (S19) | 7 / 1 / 1 | 7 / 0 / 1 | 100 / 0 / 100 | amostras pequenas |

**O sorteio varia entre inicializações.** Sem o mod de medição, a mesma S19 só tinha 16 dos 21 subúrbios do catálogo: faltaram
(−5040, 2528), (−5024, −2128), (−3584, −5184), (−1888, 1136) e (4224, −1952). Uma tentativa abortada também somou 32 subúrbios + hospitais, contra 30.
A base do subúrbio deu 33 hoje e 30 no relatório anterior. Causa não investigada; diferenças de poucas unidades não significam nada.
## 2. Por caso
p = portas, b = baús, t = barris a pé (ida e volta) desde o asfalto do pivô; s = colunas soterradas; L = lotes ligados só pela rua; d = maior degrau rua→lote.
S = subúrbio, H = hospital, C = shopping, M = metrô, Q = quartel, G = mangue.
```
S19 (5760,4720) p107/107 b14/14 t3/3 s0 L12/12 d0 | (-2160,2480) p105/107 b14/14 t3/3 s0 L12/12 d0 | (-2688,-2848) p85/85 b12/12 t4/4 s1 L14/14 d0 | (1792,-3760) p78/78 b13/13 t4/4 s0 L14/14 d1
S19 (4224,-1952) p95/95 b14/14 t3/3 s0 L12/12 d0 | (2672,3952) p114/114 b13/13 t4/4 s0 L14/14 d0 | (-5024,-2128) p90/90 b13/13 t4/4 s0 L14/14 d0 | (5696,416) p82/90 b10/13 t4/4 s0 L14/14 d0
S19 (48,-5728) p102/102 b13/13 t3/3 s0 L12/12 d0 | (-3696,1184) p73/107 b10/14 t3/3 s441 L10/12 d1 | (-1328,-3776) p90/90 b13/13 t3/3 s0 L12/12 d0 | (-752,-4352) p102/102 b13/13 t3/3 s12 L12/12 d2
S19 (-5040,2528) p78/78 b13/13 t3/3 s0 L12/12 d0 | (5808,2464) p86/90 b12/13 t3/3 s0 L12/12 d0 | (-2720,-656) p77/77 b14/14 t3/3 s0 L14/14 d0 | (-3584,-5184) p96/96 b13/13 t2/2 s0 L12/12 d0
S19 (-1200,4128) p106/106 b15/15 t2/2 s0 L12/12 d0 | (2672,-4496) p112/113 b13/14 t2/2 s0 L12/12 d0 | (5472,1184) p94/94 b15/15 t3/3 s0 L14/14 d0 | (-1984,4736) p93/93 b12/12 t3/4 s19 L13/14 d0
S19 (-1888,1136) p81/81 b12/12 t3/3 s0 L9/12 d0
H19 (5552,4496) p43/43 b9/9 t5/5 s0 L9/9 d0 | (2576,-3136) p43/43 b9/9 t5/5 s0 L7/9 d0 | (-6352,4704) p43/43 b9/9 t5/5 s0 L9/9 d0 | (-1584,1872) p43/43 b9/9 t5/5 s0 L6/9 d9
H19 (-3808,3472) p43/43 b9/9 t5/5 s0 L9/9 d0 | (-4000,-3808) p43/43 b9/9 t5/5 s0 L9/9 d0 | (6272,-5904) p43/43 b8/9 t5/5 s0 L9/9 d0 | (-2368,-656) p33/33 b9/9 t4/4 s0 L9/9 d0
H19 (3792,1120) p33/33 b9/9 t4/4 s0 L9/9 d0
S20 (-528,960) p106/107 b14/14 t4/4 s0 L14/14 d0 | (3376,48) p107/107 b14/14 t4/4 s0 L14/14 d0 | (-3824,-3760) p114/114 b13/13 t4/4 s0 L14/14 d1 | (960,3936) p119/119 b14/14 t3/3 s0 L12/12 d3
S20 (-1280,5712) p109/109 b12/12 t4/4 s0 L14/14 d2 | (-6048,4848) p83/83 b14/14 t3/3 s1 L12/12 d0 | (-4432,-2656) p98/101 b13/14 t3/3 s0 L10/14 d0 | (-3536,5568) p99/99 b16/16 t3/3 s0 L14/14 d0
S20 (-3792,-576) p82/82 b15/15 t3/3 s0 L14/14 d1 | (224,-4336) p99/99 b16/16 t3/3 s0 L14/14 d0 | (-2976,3280) p79/84 b11/13 t2/2 s0 L12/12 d0 | (976,-4208) p64/64 b11/11 t4/4 s0 L14/14 d2
S20 (-5184,4272) p88/88 b11/11 t3/3 s0 L12/12 d0 | (5632,784) p86/86 b13/13 t4/4 s0 L10/14 d1
H20 (-848,-4192) p43/43 b9/9 t5/5 s1 L8/9 d16 | (1280,4624) p43/43 b9/9 t5/5 s0 L9/9 d0 | (-2368,5168) p43/43 b9/9 t5/5 s0 L9/9 d0 | (2672,5152) p43/43 b9/9 t5/5 s0 L9/9 d0
H20 (5168,-544) p43/43 b9/9 t5/5 s0 L9/9 d0 | (-3376,6016) p43/43 b9/9 t5/5 s0 L9/9 d0 | (-384,416) p32/33 b9/9 t3/4 s0 L8/9 d0 | (5984,240) p33/33 b9/9 t4/4 s0 L8/9 d3
M19 (4528,2064) p33/41 b4/5 t5/5 s0 L7/9 d0 | (-3744,3632) p20/20 b4/4 t5/5 s0 L9/9 d0 | (-2288,5248) p20/20 b4/4 t5/5 s0 L9/9 d1 | (-1584,-3168) p33/41 b4/5 t5/5 s1012 L7/9 d0
M19 (-480,-3840) p33/41 b4/5 t5/5 s30 L9/9 d0 | (-2912,-5616) p33/41 b4/5 t5/5 s0 L9/9 d0 | (1856,-592) p20/20 b4/4 t5/5 s0 L9/9 d0 | (160,-3216) p20/20 b4/4 t5/5 s5 L9/9 d0
M19 (-4528,4192) p20/20 b4/4 t5/5 s91 L7/9 d0 | (-4160,-2960) p20/20 b4/4 t5/5 s0 L9/9 d0
Q19 (-3552,-3808) p11/11 b2/2 t1/1 s0 L9/9 d0 | (-4512,2976) p11/11 b2/2 t1/1 s0 L9/9 d0 | (-784,-1888) p11/11 b2/2 t1/1 s0 L9/9 d0 | (-1728,-2848) p10/11 b2/2 t1/1 s0 L5/9 d0
Q19 (-4496,2400) p11/11 b2/2 t1/1 s0 L9/9 d0 | (-2560,-3584) p11/11 b2/2 t1/1 s0 L9/9 d0 | (6016,-1776) p11/11 b2/2 t1/1 s0 L9/9 d0
C19 (-432,-2128) p15/16 b7/7 t6/6 s0 L9/9 d0 | (-4128,3344) p10/16 b7/7 t6/6 s0 L9/9 d0 | (-1328,-3216) p15/16 b7/7 t6/6 s0 L9/9 d0 | (2592,-3920) p15/16 b7/7 t6/6 s0 L9/9 d1
C19 (-4640,4416) p10/16 b7/7 t6/6 s577 L2/9 d0 | (1232,-2080) p12/12 b5/5 t6/6 s0 L9/9 d0 | (864,3776) p12/12 b5/5 t6/6 s0 L6/9 d0 | (-4576,1056) p12/12 b5/5 t6/6 s0 L9/9 d0
C19 (3344,960) p15/16 b7/7 t6/6 s0 L9/9 d0 | (-2880,-2448) p15/16 b7/7 t6/6 s0 L9/9 d0 | (-608,-4128) p10/16 b7/7 t6/6 s0 L9/9 d1 | (-5600,-2880) p12/12 b5/5 t6/6 s0 L9/9 d0
G19 (-5248,-1504) p9/9 b2/2 t2/2 s43 L9/9 d0
```
Totais: S p3279/3337 b458/470 t112/113, L442/456 (453 por qualquer chão); H p690/691 b152/153 t80/81, L145/153 (152);
C p153/176 b76/76 t72/72, L98/108 (106); M p252/284 b40/44 t50/50, L84/90 (88); Q p76/77 b14/14 t7/7, L59/63 (61); G completo.
As seis cidades sem script de ruas perdem a ligação "pela rua" onde há degrau; isso era esperado.
## Falhas: onde, peça, causa provável
| Bairro (pivô) | Peça e posição | Falha | Causa provável |
|---|---|---|---|
| S (−3696, 1184) | res_house_a (−3682,39,1222), res_town_b (−3651,36,1214) | 34 portas, 4 baús; 199/226 e 242/289 colunas soterradas, ex. (−3686,63,1224); lotes sem caminho | a rua desce ~25 blocos num buraco e leva os lotes; o filtro de paredão não pega |
| S (5696, 416) | a (5682,80,399), (5680,84,409) | 8 portas, 2 baús | não determinada (sem folha no ar do molde em `a`) |
| S (5696, 416) | res_house_b (5679,76,377) | 1 baú | árvore dentro da casa |
| S (−2976, 3280) | b (−2989,70,3265), res_town_b (−3012,72,3268), res_house_b (−3024,76,3319) | 5 portas, 2 baús | árvore (21, 37 e 6 blocos) |
| S (−4432, −2656) | res_house_b (−4470,69,−2703) | 3 portas, 1 baú | árvore |
| S (5808, 2464) | res_town_b (5853,67,2492) | 4 portas, 1 baú | árvore |
| S (−2160, 2480) / (−528, 960) | res_house_a (−2126,63,2526) / (−490,71,1006) | 2 / 1 portas | árvore |
| S (2672, −4496) | b (2659,70,−4511) | 1 porta, 1 baú | árvore |
| S (−1984, 4736) | res_playground (−2030,61,4758) | 1 barril, lote sem caminho, 18/106 soterradas | lote cortado na encosta |
| S (−1888, 1136), (−4432, −2656), (5632, 784) | lotes em (−1939,79,1111), (−4466,65,−2691), (5597,64,750) | 3, 4 e 4 lotes fora da rua | corte na rua sem escada (ver 5) |
| H (−384, 416) | hospital_b (−390,71,441), (−384,71,431) | 1 porta, 1 barril | árvore (só 2 blocos; pouco certa) |
| H (−384, 416) | capela, travessa, visitas e taludes | cruza `iceandfire:pixie_village` (protegida) e `abandoned_data_center_c` | exclusão não cobre |
| H (6272, −5904) | hospital_a (6299,72,−5897) | 1 baú | árvore (43 blocos) |
| H (−848, −4192) | campanha (−843,79,−4210), rua em y 63 | lote sem caminho, degrau 16 | `alexscaves:ocean_trench` cruza o bairro |
| C, 8 casos | shopping_arcade_a: (−467,72,−2151), (−1305,70,−3251), (2615,78,−3955), (3367,66,925), (−2845,65,−2425) 1 cada; (−4163,72,3321), (−4663,81,4451), (−631,66,−4093) 6 cada | 23 segmentos de `garage_gray_door` | portão da doca no alto: o próprio molde não tem caminho até ele; não é porta de cômodo |
| C (−4640, 4416) | shopping_arcade_a (−4618,103,4453) | 577/1962 soterradas | encosta atrás do prédio (desnível 33) |
| C (−4640, 4416) | floricultura (−4636,76,4383), quiosque (−4644,72,4383) | sem caminho | paredão na rua, sem script |
| M, 4 de 4 estações A | (4550,51,2026), (−1546,27,−3146), (−442,50,−3818), (−2934,51,−5578) | 8 portas de trem e 1 baú em cada | vagão fechado dos lados; só se entra pela escada de mão (molde x58 z8), com 2 de desnível na boca: com queda de 3 tudo é alcançado, a volta não |
| M (−1584, −3168) | station_ruin_a (−1546,71,−3200) | 1012/1338 soterradas; 772 blocos de água sob teto em (−1565,47,−3151) | prédio enterrado na encosta e inundado |
| M (−480, −3840) / (−4528, 4192) | a (−442,94,−3872) / b (−4503,95,4243) | 30 / 91 soterradas | igual, encosta |
| M (4528, 2064) | manutencao (4524,56,2097), jardim (4532,53,2097) | sem caminho | corte na rua, sem script |
| Q (−1728, −2848) | torre (−1735,63,−2808), heliporto (−1723,91,−2810) | 1 porta; 2 lotes sem caminho | rua em encosta, sem script |
| G (−5248, −1504) | clinic_a (−5258,65,−1489), lavanderia (−5263,66,−1540) | 40/150 e 3/7 soterradas | terreno acima do piso; cruza `bloomingnature:swamp_ruin_3` |
## 3. Terreno
Parede reta = face de terreno com 9+ a mais que o natural, 3+ colunas em linha, com o pé perto do piso do lote (buracos naturais descartados).
Em S e H o medidor ainda podia contar fachada com topo de pedra; nas outras cinco já exige o lado alto não elevado.

| Cidade | casos com parede / trechos | maiores: altura (x, y, z) |
|---|---|---|
| Subúrbio | 12 de 35 / 30 | 27 (−3675,39,1220); 26 (90,97,−5781); 23 (−504,64,905); 21 (−1358,76,−3812) |
| Hospital | 7 de 17 / 13 | 22 (1287,99,4650); 18 (2533,83,−3154); 16 (6014,70,259) |
| Shopping | 6 de 12 / 30 | 29 (−4638,80,4438); 16 (2567,63,−3901); 16 (−4665,73,4397) |
| Metrô | 4 de 10 / 27 | 29 (−1549,47,−3164); 27 (−4549,71,4244); 24 (120,82,−3198) |
| Quartel / Mangue | 1 de 7 / 1; 0 | 25 (−1721,97,−2819) |

Fora alterado acima de 5% (peça de talude contada como peça / como terreno de fora):
S (−5024,−2128) 8,0/10,3; (−752,−4352) 10,9/8,7; (−3696,1184) 4,8/6,0. H (−848,−4192) 18,0/18,8; (2672,5152) 10,9/8,7; (−6352,4704) 0,2/6,6.
M (−1584,−3168) 0,9/7,4; (−4528,4192) 2,3/9,5. C (−4640,4416) 0/8,0; (864,3776) 0,8/8,9; (−4576,1056) 0,4/5,2. Q (−2560,−3584) 5,4/8,5.
Contorno da caixa com degrau >2 acima de 5%: M (−4528,4192) 5,1; C (−1328,−3216) 6,1; (−4640,4416) 5,3; (864,3776) 8,7; (−4576,1056) 8,7; (−5600,−2880) 7,3.
## 4. Árvore e água dentro
Blocos onde o molde grava ar, sob teto (inclui beirais e varandas, nem todos são cômodo):

| Cidade | casos / blocos | pior exemplo |
|---|---|---|
| Subúrbio | 19 de 35 / 291 | 37 em (−3012,72,3260) |
| Hospital | 11 de 17 / 120 | 43 em (6302,69,−5884) |
| Shopping | 4 de 12 / 110 | 91 em (899,122,3774) |
| Quartel | 3 de 7 / 169 | 85 em (−1754,122,−2833) |
| Metrô / Mangue | 1 de 10 / 10; 0 | (−2897,68,−5628) |

Água: só a estação (−1584,−3168), em células que o molde não escreve. Abaixo da cota da entrada não foi contada.
## 5. Script de ruas (só atende o subúrbio)
- **`getChunkForLighting` devolve nulo, e depende da ordem de carga.** Em 4 bairros, carregando de um canto: 36 e 40 de 90 chunks sem ler o início; carregando o pivô primeiro: 0 e 0. Na medição (21 bairros S19, carga em linhas): 210 de 562 chunks de rua (37%).
- **Sobra desnível sem subida.** No teste dos 4 bairros, o script achou 164 trechos para escada de mão e pôs 131; 33 ficaram sem (20%), ex. (−2692,82,−2832), 14 de altura, e (−3656,67,1180). Isso sem contar os chunks pulados. Na medição, ao menos 465 de 865 trechos com desnível ficaram sem escada; 18 dos 21 bairros têm algum.
- **Divisa de chunk: sim, ganha duas.** 8 pares no teste, ex. (−2721,113,−640), (−2716,100,−643), (−3670,36,1217).
- **Quantidade:** 957 blocos de escada de mão e 301 degraus em 21 bairros; no teste de 4, 54 lances. Nenhuma escada solta. Não isolei se algum degrau bloqueia a rua; há 205 pares de colunas com 2+ de desnível ao lado de um lance.
- **Log:** nenhuma linha `ascension_ruas` do pack.
- **Tempo por chunk novo** (cópia instrumentada no servidor de teste):

| chunk | amostras | mediana | média | p95 | máximo |
|---|---:|---:|---:|---:|---:|
| sem referência | 492 | 0,016 ms | 0,03 ms | 0,06 ms | 4 ms |
| outra estrutura | 265 | 0,031 ms | 0,09 ms | 0,13 ms | 5 ms |
| com subúrbio | 350 | 0,33 ms | **87 ms** | 89 ms | **4,5 s** |

13 dos 350 chunks de bairro passaram de 0,5 s (30 s somados em 350): travadas perceptíveis. Causa interna não investigada.
## 6. Parada
Bairro novo conferido com `locate`, gerado por `forceload` e `stop` em seguida: **5,9 s, 3,0 s e 2,8 s** até o processo fechar (sem gerar nada: 1,7 s). Não travou.
## 7. Terceiros, 800 × 800 (inícios sorteados)
| | S19 antes → depois | S20 antes → depois | soma |
|---|---|---|---|
| `ae2:meteorite` | 157 → 157 (100%) | 167 → 171 (102%) | 101% |
| `dungeons_arise` (todas) | 301 → 302 (100%) | 319 → 310 (97%) | 98,7% |

No total não há perda. Por tipo (27 com 5+ na base, somando as seeds), 9 ficam abaixo de 95%: os piores são `illager_windmill` 6 → 2 e `mining_complex` 11 → 5; depois, 80% a 86%.
## Medidor (só `tests/`)
Acrescentados: barris, paredes, fora sem talude, água no ar do molde, ligações do script, contagem de terceiros (`--terceiros`) e `teste_ruas_parada.py`.
Corrigidos: peça de talude entrava como lote sem entrada (quebrava `resumo`/`validar`); o despejo cortava os túneis.
Erros meus, corrigidos antes dos números acima: escadas contadas abaixo delas (S20 ficou sem dado de ruas); no teste de ruas, espera errada, classe barrada pelo KubeJS e resposta do `locate` deslocada.
Dois servidores juntos estouraram a memória; a S19 foi refeita sozinha.
## Não medido
- Jogar no cliente, completar missão, aparência; se um jogador real sai do vagão pela escada.
- As cinco cidades na S20; esportes (sem sorteio); queda do metrô não conferida em outra seed.
- Terceiros só pelo sorteio, sem gerar nem repetir. Tempos de geração e de `locate` não foram comparados.
- Causa da variação entre inicializações e das travadas do script.
