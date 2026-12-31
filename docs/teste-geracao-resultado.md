Reprovado

# Resultado do teste de geração

O teste completo saiu `REPROVADO` nas duas rodadas. São três motivos, em ordem de importância:

1. **Usina A em terreno inclinado:** em 2 dos 3 casos, as duas portas sul da contenção ficam tapadas ou suspensas, e o jogador não chega ao baú de dentro. No 3º caso, o degrau no contorno passa do limite.
2. **`genesis_aviary_dome`:** um covil de dragão do Ice and Fire nasceu dentro dele e apagou 6 blocos de porta e 1 baú.
3. **`p19_small_sea_marker`:** um caso sorteado não nasceu na geração real.

Parte das falhas que o script lista na usina A é **erro de medição**, separado abaixo. Não mudei nenhuma métrica: os números da tabela são os do teste.

## Usina A no plano e no inclinado

**Plano: nenhum caso.** Entre os 80 sorteios classificados (de 99), nenhum caiu em terreno plano.

**Inclinado: 3 casos, todos reprovados pelo script.** Todos têm 22 peças. "Terreno fora" é o terreno fora das peças alterado em mais de 2 blocos.

O teste conta portas a pé sobre as 28 da usina; portas de outra estrutura na caixa podem entrar na conta.

| x, z | Desnível | Terreno fora (até 5%) | Contorno >2 (até 5%) | Baús a pé (teste) | Portas a pé (teste) | Soterradas (teste, até 20) | Degrau máx. contorno / peças | Blocos removidos |
|---|---|---|---|---|---|---|---|---|
| 2840, -9528 | 9 | 0,0% | 2,6% | **9/10** | 27 | **242** | 19 / 19 | 2906 |
| -8664, -11096 | 10 | 0,0% | 3,8% | **9/10** | 26 | **249** | 31 / 31 | 4367 |
| -15768, -1000 | 8 | 0,1% | **8,9%** | **9/20** | 28 | **94** | 11 / 22 | 318 |

O que sobra depois de descontar os erros de medição:

| x, z | Defeito real | Altura das peças | Coordenadas |
|---|---|---|---|
| 2840, -9528 | Porta sul da contenção **tapada** pela fundação da descontaminação. Interior e baú da passarela sem acesso (9/10). | descontaminação 4 blocos **acima** | portas 2845 e 2848, 67, -9529; baú 2823, 84, -9524 |
| -8664, -11096 | Porta sul da contenção **suspensa**, sem como subir. Mesmo baú sem acesso (9/10). | descontaminação 5 blocos **abaixo** | portas -8665, 72, -11120 e -11117; baú -8660, 89, -11095 |
| -15768, -1000 | Degrau criado acima de 2 blocos em 8,9% do contorno (45 de 506 colunas, máximo 11). Os baús estão todos acessíveis (10/10). | diferença de 1 bloco | a maior parte na borda leste, x=-15712, z de -1033 a -958, junto de diesel, tanques e turbina (localização aproximada) |

A contenção e a descontaminação são peças rígidas e cada uma ganha a própria altura. A porta sul da contenção abre para a área da descontaminação. O mesmo defeito apareceu fora do critério de terreno: x=3064 z=-632 (acidentado, 14 blocos abaixo, 8/10 baús) e x=2536 z=-7016 (água, 6 blocos acima, 7/10). A regra não é estrita: em x=-6280 z=3064 a diferença é de 20 blocos e o baú continua acessível.

## Onde o teste mede errado

Conferi com um mod de diagnóstico temporário, fora do repositório, que repete o percurso do teste nos 9 casos da usina A.

- **Passarela vista como vazio.** `createdeco:industrial_iron_catwalk` tem colisão no topo do bloco, mas `blocksMotion` falso. O percurso acha que o jogador cai através dela. Por isso o baú da passarela (posição 9, 28, 10 da peça da contenção) aparece sem acesso nos 9 casos. Contando a passarela como piso, 5 dos 9 casos têm 10/10 baús.
- **Fósseis contados como baús.** Em x=-15768, 10 dos "20 baús" são blocos `unusual_prehistory:dirt_matrix` enterrados em y 62 a 64.
- **"Soterradas" conta o próprio desenho.** As peças publicadas já somam 92 colunas pela mesma conta, sem terreno nenhum, então o limite de 20 não passa nem no plano. Colunas sem piso da usina, onde o chão é rocha de mod, também entram. Separação (leitura dos blocos no mundo salvo):

| x, z | Total | Do desenho | Terreno sem piso da peça | Terreno sobre o piso |
|---|---|---|---|---|
| 2840, -9528 | 242 | 90 | 152 | 0 |
| -8664, -11096 | 249 | 91 | 151 | 7 |
| -15768, -1000 | 94 | 89 | 0 | 5 |

Sugestões para `tests/geracao/Medicao.java`, para você decidir: tratar como piso o que tem colisão larga; contar só recipientes com loot table `ascension:` (conferir antes os NBT); e descontar de "soterradas" os blocos que a própria peça coloca. Não apliquei: mudariam o resultado depois de visto, na maior parte reduzindo falhas, e isso é decisão sua.

## Usina A em acidentado e água (referência, só a integridade vale)

Nenhum baú ou porta a menos. Os números de acesso têm o erro da passarela.

| Rodada | Relevo | x, z | Desnível | Peças | Baús | Baús a pé | Portas a pé | Soterradas | Fora alterado | Contorno >2 | Degrau máx. contorno / peças | Blocos removidos |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| principal | acidentado | 3064, -632 | 34 | 22 | 10/10 | 8/10 | 24/28 | 138 | 0,0% | 13,8% | 11 / 21 | 19854 |
| principal | acidentado | -6280, 3064 | 55 | 22 | 10/10 | 9/10 | 28/28 | 159 | 0,0% | 6,7% | 11 / 41 | 21221 |
| principal | agua | -712, -968 | 19 | 22 | 10/10 | 9/10 | 28/28 | 269 | 0,0% | 4,2% | 12 / 14 | 11941 |
| complementar | acidentado | -3480, -7528 | 18 | 22 | 10/10 | 9/10 | 28/28 | 277 | 0,0% | 15,0% | 47 / 47 | 13502 |
| complementar | agua | 2536, -7016 | 59 | 22 | 10/10 | 7/10 | 24/28 | 138 | 6,4% | 41,5% | 40 / 53 | 33996 |
| complementar | agua | 6936, 6344 | 28 | 22 | 10/10 | 9/10 | 28/28 | 122 | 0,0% | 27,9% | 17 / 26 | 7784 |

## Baú ou porta faltando

Só um caso: `genesis_aviary_dome` A (inclinado, desnível 12, x=3224 z=8). O teste contou portas 10 de 14 blocos. Posição por posição, faltam **6 blocos de porta e 1 baú** (os "8/5 baús" do relatório incluem os de outra estrutura e escondem a perda):

| Bloco que sumiu | Posição (x, y, z) | No lugar |
|---|---|---|
| `jurassicreborn:security_door` | 3215, 116, 20 e 3215, 116, 23 | terra e cascalho rachados |
| `mcwdoors:jungle_tropical_door` | 3214, 115 e 116, 26; 3205, 116, 29 e 30 | idem |
| `minecraft:chest` | 3206, 120, 36 | `minecraft:dirt` |

`iceandfire:lightning_dragon_roost` (x 3198 a 3216, z 14 a 32) e `iceandfire:graveyard` (x 3193 a 3208, z 24 a 37) cruzam o aviário. A terra rachada é do covil.

A mesma conferência em 145 casos com o chunk salvo (68 da rodada principal, 77 da complementar) achou 44 com estrutura de outro mod cruzando a caixa. Só o aviário perdeu conteúdo. Em `genesis_research_paddock` (x=-3240 z=744), 2 baús viraram `lootr:lootr_chest`, o que é troca do Lootr.

O total por caso pode esconder perdas sempre que outra estrutura traz baús ou portas para dentro da caixa.

## Sorteio que não nasceu

`p19_small_sea_marker` (inclinado, x=-10184 z=216). Gerei a área de novo e o chunk não tem o início da estrutura. A causa não foi investigada.

## Piores construções por corte de terreno

Blocos removidos na caixa e até 8 blocos em volta, somando as duas rodadas, sem a usina A. Depende do relevo sorteado e não reprova.

| Construção | Maior corte (blocos) | Onde (relevo, desnível, x, z) | Mediana (casos) | Fora alterado nesse caso |
|---|---|---|---|---|
| abandoned_nuclear_plant B | 122033 | agua, 64, x=-8792 z=3144 | 15443 (10) | 0,0% |
| abandoned_modern_city | 73748 | acidentado, 35, x=1400 z=-5096 | 73748 (1) | 16,4% |
| p19_genesis_coast_labs | 63791 | plano, 1, x=-11352 z=-15176 | 9361 (3) | 2,6% |
| genesis_island_complex | 48510 | inclinado, 9, x=10456 z=5736 | 32429 (2) | 3,4% |
| p19_genesis_valley_reserve | 37305 | inclinado, 12, x=-920 z=6632 | 29456 (2) | 6,3% |
| p19_terra_university | 31039 | inclinado, 7, x=-5608 z=9768 | 31039 (1) | 9,8% |
| field_lab | 28233 | agua, 35, x=-2968 z=-2248 | 12406 (9) | 19,3% |
| genesis_research_paddock | 23952 | inclinado, 9, x=-3240 z=744 | 23952 (1) | 12,1% |
| abandoned_hospital | 18587 | acidentado, 28, x=-5720 z=424 | 5292 (11) | 8,7% |
| shopping_arcade | 17877 | inclinado, 10, x=-3784 z=-3032 | 4274 (3) | 0,0% |
| p19_link_rural | 17844 | inclinado, 11, x=-4440 z=4568 | 16373 (2) | 17,3% |
| p19_industry_quarry | 15849 | inclinado, 12, x=120 z=3272 | 15849 (1) | 0,0% |
| p19_helios_thermal_plant | 14460 | acidentado, 25, x=760 z=616 | 11671 (2) | 10,2% |
| p19_terra_rural_airfield | 13139 | inclinado, 5, x=-424 z=-792 | 13139 (1) | 23,4% |
| genesis_digsite_lab | 12585 | inclinado, 10, x=680 z=1256 | 12585 (1) | 18,6% |

## Erros do log

Rodada principal:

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

A rodada complementar repete os mesmos grupos. Nenhuma linha de erro cita `ascension:`, e o único caso com erro foi o do `sea_marker`.

## Como rodou

| Rodada | Comando (`python3 tests/geracao/teste_geracao.py` +) | Área | Casos | Saída |
|---|---|---|---|---|
| principal | `--eula` (o do documento) | 800 × 800 chunks | 80 de 266 | `REPROVADO` (aviário) |
| complementar | `--eula --quadrado 1600 --minutos 90 --limite-servidor 180 --so <usina A e B e as 50 não medidas>` | 3200 × 3200 chunks | 94 de 176 | `REPROVADO` (usina A e `sea_marker`) |

- Seed 19001918, Linux, 4 CPU, 15 GB, JDK 21, NeoForge 21.1.269. Todas as origens de download responderam.
- A complementar existe porque os 3 sorteios da usina A na principal caíram em acidentado e água.
- **Correção no teste** (commit 7dcb439): o mod calculava `getBaseHeight` numa thread só, levava 228 s por usina e os casos não caberiam. Passou a calcular em paralelo, com números idênticos no caso conferido. A primeira tentativa, sem a correção, foi interrompida com 1 caso.
- O mundo não é salvo por inteiro quando o teste encerra o servidor. Para a análise, gerei de novo as áreas que faltavam, a partir da seed.
- Com a mesma seed, o sorteio de 800 × 800 deu 1111 e 1099 construções em duas execuções. Um caso pode não se repetir.
- Pack, tools, construções e critério não mudaram.

## O que não rodou

- Usina A em terreno plano.
- 186 casos da principal e 82 da complementar não couberam no tempo.
- 63 das 123 construções foram medidas. Ficaram sem medição 34 de outras dimensões (o teste só cobre o Overworld) e 26 do Overworld:
  - sem sorteio na principal e fora da complementar: p19_desert_oasis, p19_directorate_site_zero, p19_helios_collider, p19_industry_oil_rail_terminal, p19_industry_recycling_yard, p19_link_genesis, p19_link_science, p19_small_radio_hut, p19_small_trail_shelter, p19_terra_deep_dish;
  - sorteadas e não medidas, quase todas de água: abandoned_port, abyssal_research_station, cargo_shipwreck, crashed_submarine, genesis_predator_isles, ocean_platform, p19_sea_abyssal_lab, p19_sea_abyssal_ruins, p19_sea_dome_settlement, p19_sea_icebreaker, p19_sea_nodule_mine, p19_sea_reef_station, p19_sea_tanker_wreck, research_vessel_wreck, submerged_atlantis_district;
  - com erro: p19_small_sea_marker.
- Cliente, aparência, conferência dos defeitos dentro do jogo e multiplayer.
