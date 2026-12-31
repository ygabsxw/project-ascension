Reprovado

# Resultado do teste de geração (parcial)

**Parcial: a rodada complementar ainda está rodando.**

Há duas reprovações: a integridade de uma `genesis_aviary_dome` e a usina A em terreno inclinado (baú sem acesso nos 3 casos, colunas soterradas nos 3, degrau no contorno em 1). A análise de onde está cada defeito da usina vem quando a rodada terminar.

## Como rodou

- Rodada principal: `python3 tests/geracao/teste_geracao.py --eula`, seed 19001918, 800 × 800 chunks. 80 de 266 casos medidos em 60 min de medição; saída `REPROVADO`.
- Máquina: Linux, 4 CPU, 15 GB, JDK 21, NeoForge 21.1.269.
- Ajuste no teste (commit 7dcb439): o mod de medição calculava `getBaseHeight` numa thread só, levava 228 s por usina e 12 min para classificar o relevo. Passou a calcular em paralelo. O caso 1 deu números idênticos antes e depois (105 s). A primeira tentativa, sem o ajuste, foi interrompida com 1 caso. Critério, pack, tools e construções não mudaram.

## Usina A em plano e inclinado (julgada)

Rodada complementar (`--quadrado 1600 --minutos 90 --limite-servidor 180 --so <usina e as 50 não medidas>`). Nenhum caso em plano entre os sorteios classificados.

| x, z | Desnível | Baús a pé | Soterradas (limite 20) | Fora alterado (limite 5%) | Contorno >2 (limite 5%) |
|---|---|---|---|---|---|
| 2840, -9528 | 9 | 9/10 | 242 | 0,0% | 2,6% |
| -8664, -11096 | 10 | 9/10 | 249 | 0,0% | 3,8% |
| -15768, -1000 | 8 | 9/20 | 94 | 0,1% | 8,9% |

Atenção ao ler "soterradas": as peças publicadas já têm blocos que a métrica conta, sem terreno nenhum.

## Usina A em acidentado e água (referência, só a integridade vale)

| Rodada | Relevo | x, z | Desnível | Peças | Baús | Baús a pé | Portas a pé | Soterradas | Fora alterado | Contorno >2 | Degrau máx. contorno / peças | Blocos removidos |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| principal | acidentado | 3064, -632 | 34 | 22 | 10/10 | 8/10 | 24/28 | 138 | 0,0% | 13,8% | 11 / 21 | 19854 |
| principal | acidentado | -6280, 3064 | 55 | 22 | 10/10 | 9/10 | 28/28 | 159 | 0,0% | 6,7% | 11 / 41 | 21221 |
| principal | agua | -712, -968 | 19 | 22 | 10/10 | 9/10 | 28/28 | 269 | 0,0% | 4,2% | 12 / 14 | 11941 |

## Baú ou porta faltando

`genesis_aviary_dome` A (inclinado, desnível 12, x=3224 z=8): o teste contou portas 10 de 14 blocos. Conferindo posição por posição no mundo gerado, faltam **6 blocos de porta e 1 baú** (os baús 8/5 do relatório incluem os de outra estrutura e escondem a perda):

| Bloco que sumiu | Posição (x, y, z) | No lugar |
|---|---|---|
| `jurassicreborn:security_door` | 3215, 116, 20 e 3215, 116, 23 | terra e cascalho rachados do Ice and Fire |
| `mcwdoors:jungle_tropical_door` | 3214, 115–116, 26 e 3205, 116, 29–30 | idem |
| `minecraft:chest` | 3206, 120, 36 | `minecraft:dirt` |

Causa: `iceandfire:lightning_dragon_roost` (x 3198–3216, z 14–32) e `iceandfire:graveyard` (x 3193–3208, z 24–37) nasceram dentro do aviário. A terra rachada no lugar das portas é do covil.

A mesma conferência em 68 casos da rodada principal (12 não tinham o chunk salvo) achou 20 com estrutura de outro mod cruzando a nossa caixa. Só o aviário perdeu conteúdo. Em `genesis_research_paddock` (x=-3240 z=744), 2 baús viraram `lootr:lootr_chest`, o que é troca do Lootr e não perda.

## Piores construções por corte de terreno

Blocos removidos na caixa e até 8 blocos em volta, sem a usina A. Depende do relevo sorteado; não reprova.

| Construção | Maior corte (blocos) | Onde (relevo, desnível, x, z) | Mediana (casos) | Fora alterado nesse caso |
|---|---|---|---|---|
| abandoned_nuclear_plant B | 59246 | agua, 45, x=-632 z=3864 | 36154 (4) | 0,0% |
| field_lab | 28233 | agua, 35, x=-2968 z=-2248 | 12406 (9) | 19,3% |
| genesis_research_paddock | 23952 | inclinado, 9, x=-3240 z=744 | 23952 (1) | 12,1% |
| abandoned_hospital | 18587 | acidentado, 28, x=-5720 z=424 | 5292 (11) | 8,7% |
| genesis_digsite_lab | 12585 | inclinado, 10, x=680 z=1256 | 12585 (1) | 18,6% |
| residential_suburb | 10111 | acidentado, 16, x=-1880 z=1144 | 4201 (14) | 7,7% |
| genesis_monorail_quarantine | 9542 | inclinado, 12, x=-4760 z=3048 | 9542 (1) | 12,9% |
| aeronautics_hangar | 9205 | inclinado, 12, x=2648 z=-504 | 8322 (2) | 11,5% |
| oil_refinery_complex | 8724 | inclinado, 11, x=2792 z=360 | 8724 (1) | 18,8% |
| medieval_hamlet | 8073 | inclinado, 8, x=216 z=-2280 | 4151 (3) | 32,7% |
| p19_terra_roadside_stop | 7575 | plano, 3, x=1624 z=-5448 | 7575 (1) | 27,9% |
| genesis_aviary_dome | 6543 | inclinado, 6, x=-5496 z=6072 | 6148 (2) | 23,1% |
| abandoned_data_center | 5235 | inclinado, 5, x=-424 z=-4456 | 3931 (3) | 32,8% |
| metro_station_ruin | 4063 | inclinado, 5, x=1176 z=-3832 | 3746 (2) | 0,0% |
| p19_small_ranger_post | 3176 | plano, 3, x=-2312 z=-4216 | 2770 (2) | 26,1% |

## Erros do log (rodada principal)

- 291× Loot tables de mods que não carregam (maiores: dndecor (256), create_connected (16), beautify (11))
- 60× Receitas de mods que não carregam
- 32× `Cannot get config value before config is loaded` durante o carregamento
- 16× Blueprint: `Failed to encode Structure Repaletter Entry: Unknown registry element: END`
- 1× common.asm.RuntimeDistCleaner/DISTXFORM: Attempted to load class net/minecraft/client/gui/screens/inventory/AbstractContainerScreen for invalid dist DE
- 1× common.asm.RuntimeDistCleaner/DISTXFORM: Attempted to load class net/minecraft/client/gui/screens/Screen for invalid dist DEDICATED_SERVER
- 1× common.asm.RuntimeDistCleaner/DISTXFORM: Attempted to load class net/minecraft/client/player/AbstractClientPlayer for invalid dist DEDICATED_SERVER
- 1× common.asm.RuntimeDistCleaner/DISTXFORM: Attempted to load class net/minecraft/client/gui/components/Button$OnPress for invalid dist DEDICATED_SERVER
- 1× co.ia.ju.Jupiter: Failed to load config: ./config/jupiter.json
- 1× pneumaticcraft: Third party integration error: class: me.desht.pneumaticcraft.common.thirdparty.botania.Botania, phase: PostIn
- 1× minecraft/TagLoader: Couldn't load tag jurassicreborn:blueprint_variants as it is missing following references:
- 1× KubeJS: Couldn't load tag jurassicreborn:blueprint_variants as it is missing following references:
- 1× AlmostUnified: The following recipes were unified and threw exceptions when being loaded: [cataclysm_spellbooks:engineers_pow
- 1× minecraft/AdvancementTree: Couldn't load advancements: [minecraft:give_quest_trader_trade, minecraft:wander_add_map, dungeons_arise:find_
- 1× Curios API: example is not a registered slot type!
- Linhas WARN/ERROR/FATAL que citam `ascension:`: 0.

Nenhum erro veio da medição e nenhum caso terminou com erro.

## O que não rodou

- Usina A em plano (nenhum caso nas duas rodadas).
- 186 casos, incluindo 50 construções sorteadas e nunca medidas (lista no relatório local).
- Sem nenhum sorteio no quadrado: p19_desert_oasis, p19_directorate_site_zero, p19_helios_collider, p19_industry_oil_rail_terminal, p19_industry_recycling_yard, p19_link_genesis, p19_link_science, p19_small_radio_hut, p19_small_trail_shelter, p19_terra_deep_dish.
- Nether e outras dimensões, cliente, aparência.

## Observação sobre o sorteio

Com a mesma seed, duas rodadas sortearam 1111 e 1099 construções, com diferença de poucas unidades por tipo. O sorteio não se repete exatamente, então um caso pode não aparecer numa nova rodada.
