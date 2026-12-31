reprovado
FINAL

# Teste de acesso: A = `d86262d` (`terreno/acesso`) · B = `pack/kubejs` de `878008a` (`terreno/field-lab`)

**A: reprovado. B: reprovado.** A correção abre o acesso em quase todos os casos que falhavam, mas sobram falhas de acesso, peças cobertas por lava e paredes retas no terreno.
Servidor 0.9.1 descartável (336 mods, NeoForge 21.1.269, Java 21), seed 19001918, um mundo por parte, EULA autorizada pelo dono. `pack/`, `tools/` e construções não mudaram.

## A — reprovado
1. **`p19_small_prospect_mine` -1144, -1640: 0/5, como antes.** Peça `_c`: barris -1158,175,-1649 · -1158,175,-1648 · -1149,175,-1644 · -1147,175,-1650; baú -1146,175,-1650. Precisa de degrau 4. Causa provável: platô em pico, com quedas de 16 a 40 em volta; o `beard_thin` não faz rampa (crista sul, perto de -1144,-1635).
2. **`p19_space_mercury_crawler` 440, 104 (Mercúrio): 0/11** (portas 451/447/437/430/423,116,92). Por dentro são 11/11; a chegada exige degrau 2. O ponto exato do degrau não foi isolado.
3. **Lava e magma sobre peças de Mercúrio:** 396 blocos no `mercury_solar_observatory` (barril 270,104,135 virou magma: único recipiente ausente) e 568 no `crawler`. Causa provável: lava do planeta gerada por cima; não comparado com a revisão anterior.
4. **Parede reta:** 40 de 42 casos têm degrau novo de 3+ fora das peças; 16 chegam a 20+ (ilha genesis 70 em 2858,127,-888; wind_ridge 47; biosfera de Marte 45; deep_dish 40 em 10627,127,10240). Nos dois conferidos por mapa de alturas (ilha e deep_dish) é desnível real. Causa provável: piso fixado numa altura em relevo íngreme.
5. **Parciais por altura interna** (não se alcançam nem das portas; prateleira, sótão ou andar): `automotive_factory` 86/132 (ex.: barris 232,70,1428), ilha genesis 8 portas e 1 baú (`genesis_ops_hub`, 2918,130,-857), `mars_biosphere` 5 barris (-860,108,-798), `mars_colony_outpost` 4 (131,107,172), `alpine_village` 4 (-3818,80,-1603), `rail_depot` 2 (-1524,67,260).

Presença: portas 502/502, baús 178/178, barris 513/514. Colunas soterradas acima de 20: `link_science` 148 (cruza `unusual_prehistory:plains_fossil`) e `helios_thermal_plant` 32 (`ars_additions:ruined_portal`, igual ao anterior).

**Contra o relatório anterior** (posições p·b·br): aço, deep_dish, estação, água e colônia lunar foram de nada a tudo (aço e colônia em outro início); a fábrica, de 0/132 a 86/132; a mina não mudou. Das 35 outras, 28 já tinham sido medidas e o acesso é **equivalente**: já eram acessíveis no servidor, ao contrário do "antes" da simulação.

`*` = não nasceu na coordenada anterior (ou pedida); medido no início mais perto. "Contorno" = % de colunas com degrau > 2 na borda da caixa / máximo (definição de `Medicao.java`). "Cavado" = até 4 colunas das peças, 2+ abaixo do relevo do gerador. "Buraco" = depressão fechada nova, até 8 colunas. Formato n/máx. "Sot." = colunas soterradas. ¹ altura interna, não terreno.

| Construção (A) | x, z | A pé p·b·br | Antes | Degrau | Contorno | Cavado | Buraco | Parede | Sot. |
|---|---|---|---|---|---|---|---|---|---|
| p19_city_steel_mill | -2120, -7160* | 5/5·3/3·3/3 | 0/5·0/3·0/3 | 1 | 5%/17 | 302/21 | 52/12 | 339/32 | 0 |
| p19_terra_deep_dish | 10648, 10280 | 7/7·3/3·2/2 | 0/7·0/3·0/2 | 1 | 1%/3 | 21/3 | 9/2 | 233/40 | 0 |
| p19_terra_weather_station | -3800, -1112 | 5/5·3/3·1/1 | 0/5·0/3·0/1 | 1 | 0%/2 | 371/7 | 0/0 | 35/4 | 0 |
| p19_small_water_works | 3064, -904 | 1/1·1/1·2/2 | 0/1·0/1·0/2 | 1 | 0%/1 | 60/5 | 0/0 | 14/4 | 0 |
| automotive_factory | 248, 1416 | 26/26·3/4·57/102 | 0/26·0/4·0/102 | 3¹ | 1%/16 | 159/14 | 18/8 | 326/18 | 0 |
| p19_small_prospect_mine | -1144, -1640 | 0·0/1·0/4 | 0·0/1·0/4 | 4 | 29%/36 | 0/0 | 7/8 | 128/27 | 0 |
| lunar_mining_colony | 72, 328* | 10/10·3/3·0 | 0/13 (total) | 1 | 0%/1 | 897/9 | 470/2 | 107/7 | 0 |
| abandoned_data_center | -1416, 232 | 30/30·3/3·11/11 | igual | 1 | 1%/8 | 0/0 | 0/0 | 83/22 | 0 |
| aeronautics_hangar | -2584, 648 | 0·5/5·4/4 | igual | 1 | 1%/9 | 473/5 | 0/0 | 42/9 | 0 |
| genesis_island_complex | 2920, -840 | 109/117·29/30·74/74 | 106/114·28/30·74/74 | interno | 5%/32 | 223/9 | 467/5 | 582/70 | 0 |
| genesis_monorail_quarantine | 2536, -584 | 16/16·2/2·12/12 | igual | 1 | 36%/23 | 106/7 | 1/3 | 152/10 | 0 |
| genesis_research_paddock | 2392, -568 | 0·12/12·11/11 | igual | 1 | 7%/12 | 365/9 | 2/2 | 184/10 | 11 |
| genesis_visitor_center | -1480, -2680 | 11/11·7/7·8/8 | igual | 1 | 10%/25 | 270/8 | 0/0 | 74/9 | 0 |
| glacio_cryo_outpost | 8, 344 | 9/9·2/2·0 | n/m | 1 | 6%/11 | 279/14 | 62/2 | 805/33 | 0 |
| industrial_village | 456, 1032 | 26/26·3/3·26/26 | igual | 1 | 9%/16 | 305/8 | 39/3 | 127/26 | 0 |
| mars_biosphere | -840, -776 | 12/12·2/2·15/20 | n/m | interno | 0%/1 | 1/2 | 32/6 | 77/45 | 0 |
| mars_colony_outpost | 136, 184 | 2/2·12/12·21/25 | n/m | interno | 0%/0 | 158/4 | 6/3 | 17/5 | 0 |
| medieval_hamlet | 360, 968 | 26/26·3/3·36/36 | igual | 1 | 13%/13 | 284/9 | 4/5 | 135/12 | 0 |
| mercury_solar_observatory ² | 280, 152 | 10/10·2/2·10/11 | n/m | — | 4%/4 | 89/2 | 0/0 | 0/0 | 0 |
| oil_refinery_complex | 1576, -2024 | 13/13·4/4·11/11 | igual | 1 | 3%/26 | 628/8 | 7/3 | 167/10 | 0 |
| outer_planets_sanctuary | 168, 8 | 6/6·1/1·12/12 | n/m | 1 | 0%/0 | 27/2 | 0/0 | 0/0 | 0 |
| p19_genesis_safari_lodge | 4568, -536 | 16/16·3/3·9/9 | igual | 1 | 2%/8 | 380/8 | 0/0 | 164/8 | 0 |
| p19_genesis_valley_reserve | 2088, 184 | 11/11·5/5·5/5 | igual | 1 | 11%/42 | 101/8 | 7/2 | 250/33 | 0 |
| p19_helios_thermal_plant | 760, 616 | 3/3·2/2·3/3 | igual | 1 | 10%/31 | 785/6 | 41/4 | 166/28 | 32 |
| p19_helios_wind_ridge | -1432, -3224 | 6/6·3/3·1/1 | igual | 1 | 16%/39 | 228/8 | 2/8 | 133/47 | 0 |
| p19_industry_recycling_yard | 6520, -5288 | 3/3·2/2·12/12 | igual | 1 | 32%/29 | 182/22 | 81/17 | 235/25 | 0 |
| p19_link_industrial | 88, -2440 | 0·4/4·3/3 | igual | 1 | 8%/20 | 402/7 | 4/12 | 310/22 | 0 |
| p19_link_science | -8296, 1560* | 0·4/4·0 | igual | 1 | 15%/13 | 523/9 | 130/3 | 349/17 | 148 |
| p19_nexus_automation_foundry | -2152, 1112 | 5/5·6/6·4/4 | igual | 1 | 19%/15 | 106/6 | 16/10 | 109/18 | 0 |
| p19_small_genesis_hide | -1192, -2280 | 0·1/1·2/2 | igual | 1 | 19%/14 | 9/5 | 12/3 | 119/14 | 0 |
| p19_small_radio_hut | 12424, -1704 | 1/1·1/1·1/1 | igual | 1 | 3%/11 | 130/5 | 0/0 | 48/33 | 0 |
| p19_small_ranger_post | 40, -3032 | 1/1·1/1·2/2 | igual | 1 | 14%/25 | 264/9 | 2/5 | 49/14 | 0 |
| p19_small_trail_shelter | -8616, 11480 | 1/1·1/1·2/2 | igual | 1 | 0%/1 | 0/0 | 8/2 | 58/5 | 0 |
| p19_space_mercury_crawler | 440, 104 | 0/5·0/2·0/4 | n/m | 2 | 2%/9 | 260/8 | 56/9 | 79/9 | 0 |
| p19_space_titan_extractor | 424, 408 | 4/4·2/2·4/4 | n/m | 1 | 2%/7 | 680/8 | 0/0 | 65/7 | 0 |
| p19_survey_camp | 1784, 24 | 0·1/1·1/1 | igual | 1 | 27%/23 | 0/0 | 0/0 | 40/22 | 0 |
| p19_terra_alpine_village | -3832, -1592 | 25/25·6/6·16/20 | igual | 12¹ | 3%/12 | 336/8 | 0/0 | 27/7 | 0 |
| p19_terra_roadside_stop | 3704, 1128 | 5/5·2/2·4/4 | igual | 1 | 44%/47 | 160/9 | 13/7 | 118/31 | 0 |
| p19_terra_rural_airfield | -424, -792 | 9/9·5/5·4/4 | igual | 1 | 0%/2 | 688/8 | 19/4 | 79/17 | 0 |
| p19_terra_university | -4728, 2680 | 61/61·11/11·11/11 | igual | 1 | 7%/16 | 215/6 | 272/9 | 321/13 | 0 |
| rail_depot | -1496, 280 | 0·8/8·44/46 | igual | 3¹ | 2%/4 | 50/5 | 111/9 | 103/10 | 0 |
| terrestrial_launch_center | -2568, 440 | 14/14·2/2·1/1 | igual | 1 | 19%/16 | 171/20 | 0/0 | 142/23 | 0 |

**Fosso e buraco:** não há critério do projeto para estas colunas e não foram vistos em jogo. A colônia lunar está numa clareira rebaixada (897 de 1.008 colunas junto, até 9; depressão de 2 em 470). Depressões grandes também em `terra_university` (272, até 9), ilha genesis (467, até 5) e `rail_depot` (111, até 9).

## B — reprovado
Os dois casos do fosso, (2104, -472) e (1064, -3432), passaram de 0/32 a **32/32**; com `terrain_adaptation: none` as peças não mexem no terreno de fora. Reprovam:

1. **(-792, -792): 3 baús sem acesso a pé** (eram 14/14): `field_lab_camaras` em -774,97,-823 · -783,97,-838 · -792,97,-839; degrau 3. Causa provável: a escada/rampa da `rua_leste` não liga o patamar das câmaras neste relevo.
2. **(1064, -3432): contorno 7% > 5%** (limite da usina, usado como referência; máx. 39). Causa provável: arrimo do próprio campus e cavidade natural na borda norte (1029,58,-3487).
3. **(-2776, -776): 151 colunas soterradas e 2 baús substituídos** (-2797,63,-780 e -2804,63,-747), por `minecolonies:medieval_dark_oak_colony` cruzando o campus.

(2104, -472) cruza 26 `alexscaves:ocean_trench`: cavado e parede de 119 vêm daí (2048,61,-484), sem perda de porta, baú ou barril.

| x, z (B) | A pé p·b·br | Degrau | Fora | Contorno | Cavado | Buraco | Parede | Sot. |
|---|---|---|---|---|---|---|---|---|
| 2104, -472 | 1/1·14/14·17/17 | 1 | 0% | 3%/120 | 90/119 | 80/107 | 298/119 | 0 |
| 1064, -3432 | 1/1·14/14·17/17 | 1 | 0% | 7%/39 | 8/12 | 9/12 | 47/12 | 5 |
| -792, -792 | 1/1·11/14·17/17 | 3 | 1% | 1%/8 | 25/8 | 8/6 | 37/8 | 0 |
| 2104, -472 (pedido 1720 -216) | 1/1·14/14·17/17 | 1 | 0% | 3%/120 | 90/119 | 80/107 | 298/119 | 0 |
| -2776, -776 (pedido -2376 520) | 1/1·9/11·17/17 | 1 | 2% | 5%/24 | 154/23 | 34/21 | 265/31 | 151 |
| 1240, -2216 | 1/1·14/14·17/17 | 1 | 0% | 0%/1 | 1/2 | 80/4 | 13/36 | 0 |
| 1112, -1976 (pedido 1240 -2216) | 1/1·14/14·17/17 | 1 | 0% | 0%/5 | 8/5 | 7/5 | 33/5 | 0 |

"Fora" = colunas alteradas perto das peças menos o controle longe (limite da usina: 5%). (1720, -216) não nasce mais e caiu no mesmo início de (2104, -472). (-2376, 520) também não nasce. (1240, -2216) nasceu na 1ª rodada e não na 2ª (linha 1112, -1976). Antes: (-792), (1720), (-2376) e (1240) tinham acesso completo.

## Instabilidade entre rodadas
Mesma seed e revisão, mundo novo: `steel_mill` caiu em 4456,-9464 e depois em -2120,-7160 (nunca em 1320,-5112); `research_paddock`, `oil_refinery` e `survey_camp` nasceram nas coordenadas antigas numa rodada e não na outra (a tabela usa as antigas, e o acesso foi completo nos dois locais); `field_lab` (1240,-2216) nasceu numa rodada e não na seguinte. **Causa não investigada.** Uma coordenada isolada não prova ausência.

## Medidor (só `tests/integracao/`)
- Comandos `casos` (coordenada ou início mais perto), degrau mínimo e terreno em volta; roteiro `roteiros/acesso.py a|b`.
- Correção: placa de pressão contava como parede (bloqueava as portas de ferro de Marte). Os 9 casos com falha em A e a parte B foram medidos de novo; nenhum critério foi afrouxado.
- Peças `terrain_matching` (ruas, sem porta nem baú) saíram da conferência por posição.

## Não medido
Cliente e aparência; entrada de jogador; terreno e paredes da revisão anterior (não dá para atribuir as paredes, a lava ou os buracos à correção); mais de uma amostra por construção (fora `field_lab`) e outras seeds; Lootr e conteúdo do loot; causa da instabilidade; usina e subúrbio.
