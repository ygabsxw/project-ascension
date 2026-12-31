aprovado
FINAL

# Teste de integração 0.9.1 (`c8d083b` contra a main `c135a3a`)

**Aprovado pelos critérios do projeto, com ressalvas que afetam o jogador.** O servidor sobe, não há ERROR nem WARN novo, todas as portas, baús e barris medidos nascem, nenhuma tabela de barril sai vazia, o servidor para em segundos, o mundo reabre e o mundo antigo atualiza sem perder nada nos 437 chunks comparados.

Ressalvas (detalhes em [Falhas e achados](#falhas-e-achados)):

1. **9 dos 99 casos do Overworld e a colônia mineradora lunar não dão acesso a pé a nada** (inclui 2 dos 6 `field_lab`). O [critério de acesso](teste-geracao.md) do projeto só vale para a usina; para as demais é referência, por isso não reprova aqui. Se você exigir acesso em todas, o resultado é reprovado.
2. **60 barris do Alex's Caves abrem vazios** (usina, `deep_mining_shaft`, `hydroelectric_dam`). Os barris vanilla estão todos preenchidos.
3. Um `industrial_bunker` teve uma torre de outro mod por cima (400 blocos trocados, 3 barris sem acesso).

Ambiente: Linux, 4 CPU, 15 GB, Java 21.0.13, NeoForge 21.1.269, `-Xms2G -Xmx8G`, seed 19001918, servidor descartável em `127.0.0.1`, EULA autorizada pelo dono para teste. Usina nuclear e subúrbio não foram gerados nem julgados (outra sessão). `pack/`, `tools/` e construções não mudaram.

| Item | Resultado |
|---|---|
| 1. Sobe com 336 mods | sim; `Done` em 176,7 s; nenhum ERROR/WARN novo |
| 2. KubeJS, receitas, missões | 0 erros de script; 76.132 receitas e 1.336 missões nas duas |
| 3. Construções do Overworld | 87 famílias, 99 casos, todos nascem; integridade 100%; acesso falha em parte |
| 4. Órbita e Lua | 14 de 14 achadas em menos de 0,1 s; portas, baús e barris 100% |
| 5. Loot de barris | 55 tabelas, 500 sorteios cada, 0 vazios, 0 máquinas avançadas |
| 6. Parada | 4,2 a 5,2 s nas cinco rodadas; nenhum jstack foi necessário |
| 7. Rearranque | carrega sem erro novo |
| 8. Mundo antigo | abre; 437 chunks idênticos; 2.251 entidades de bloco preservadas |

## 1. O servidor sobe

Sim. Um arranque limpo de cada revisão, em mundo novo, sem mod de medição.

| | main `c135a3a` | 0.9.1 `c8d083b` |
|---|---|---|
| Mods (conferidos pelo `install_server.py --verify`) | 339 | 336 |
| Tempo até `Done`, relógio | 185,2 s | 176,7 s |
| Tempo que o próprio servidor informa no `Done` | 71,4 s | 69,0 s |
| RSS 90 s após o `Done` (pico igual) | 7.079 MB | 7.971 MB |
| Heap usado após GC forçado | 2.672 MB | 2.672 MB |
| Metaspace | 807 MB | 805 MB |
| `stop` até o processo sair (sem jogador) | 1,8 s | 1,8 s |
| Linhas WARN / ERROR no `latest.log` | 1.371 / 394 | 1.366 / 394 |

O RSS é uma amostra por revisão com heap de 2 a 8 GB. O G1 decide quanto reservar, e o heap vivo é o mesmo. Não dá para afirmar que a 0.9.1 gasta mais.

**ERROR e WARN novos: nenhum de verdade.** A comparação (`tests/integracao/comparar_logs.py`, por mensagem sem números) aponta 2 linhas "novas", e as duas têm par na main com outro texto variável:

- `mixin`: o aviso `maxShiftBy` do `crittersandcompanions` muda só o sufixo gerado do nome do método.
- `biolith`: `Feature order cycle found` cita `bloomingnature:cypress_fields` na 0.9.1 e `bloomingnature:aspen_forest` na main, uma linha em cada.

Sumiram 7: os 4 avisos de `refmap` do Xaero, a correção de `config/ssrd-common.toml` e os pares das duas linhas acima.

| Termo citado (linha ou pilha) | main | 0.9.1 | novos |
|---|---|---|---|
| `ascension` | 0 | 0 | 0 |
| `kubejs` | 386 (385 WARN, 1 ERROR) | 386 (385 WARN, 1 ERROR) | 0 |
| `lootr` | 1 WARN | 1 WARN | 0 |
| `ftbquests` | 0 | 0 | 0 |
| `lithostitched` | 0 | 0 | 0 |

Já existentes nas duas: o ERROR do KubeJS é `Couldn't load tag jurassicreborn:blueprint_variants`; o WARN que cita `loot` é uma opção ausente do Lightman's Currency; 291 ERROR de loot tables e 60 de receitas de mods ausentes.

## 2. KubeJS, receitas e missões

| | main | 0.9.1 |
|---|---|---|
| Scripts de startup | 2/2, 0 erros, 0 avisos | 2/2, 0 erros, 0 avisos |
| Scripts de servidor | 8/8, 0 erros, 0 avisos | 8/8, 0 erros, 0 avisos |
| Receitas carregadas | 76.132 | 76.132 |
| Receitas lidas pelo KubeJS (ignoradas) | 75.206 (4.668) | 75.206 (4.668) |
| KubeJS: adicionadas / removidas / modificadas / falhas | 70 / 17 / 14 / 0 | 70 / 17 / 14 / 0 |
| FTB Quests: grupos / capítulos / missões / recompensas | 16 / 121 / 1.336 / 7 | 16 / 121 / 1.336 / 7 |

Os WARN do KubeJS (`Failed to parse recipe ... Falling back to vanilla`) são receitas de outros mods e têm a mesma contagem nas duas. Não foi conferido em jogo se cada missão ajustada se completa.

## 3. Construções do Overworld

Sorteio em 800 × 800 chunks; de cada família foi gerado o caso mais perto da origem. `industrial_bunker` e `field_lab` primeiro, com até 2 casos por relevo (8 e 6). Nove famílias não tiveram sorteio no quadrado e foram achadas pelo locate (1,1 a 7,7 s): `p19_desert_oasis`, `p19_directorate_site_zero`, `p19_helios_collider`, `p19_industry_oil_rail_terminal`, `p19_industry_recycling_yard`, `p19_link_genesis`, `p19_small_radio_hut`, `p19_small_trail_shelter`, `p19_terra_deep_dish`.

A conferência é por posição: cada porta, baú e barril do NBT girado é procurado no mundo (troca pelo Lootr conta como presente).

| Medida (99 casos) | Resultado |
|---|---|
| Nascem | 99/99 |
| Portas presentes | 1.051/1.051 |
| Baús presentes e com `LootTable` | 595/595 |
| Barris presentes e com `LootTable` | 1.640/1.640 |
| Cruzamento com os 38 IDs protegidos | nenhum |
| Acesso a pé completo / parcial / nenhum | 71 / 19 / 9 casos |
| Portas / baús / barris a pé | 965/1.038 · 539/597 · 1.424/1.654 |
| Colunas com ar interno preenchido por terreno | 314 de 292.475; 5 casos acima de 20 |

Os totais de acesso vêm, nos casos com falha, da recontagem no mundo (inclui recipientes de estruturas que cruzam a caixa), por isso os denominadores diferem um pouco.

**`industrial_bunker` e `field_lab` (mobília nova).** Nos 14 casos, 100% de portas, baús e barris presentes (14 baús e 48 barris por bunker; 14 e 17 por laboratório). Bunker: acesso completo em 7 de 8. Laboratório: completo em 4 de 6, nenhum em 2. `tests/geracao/teste_mobilia.py` passa (11/181 e 3/116 setores sem mobília).

## 4. Órbita e Lua

O tempo é o da busca usada pelo `/locate` (`findNearestMapStructure`, raio 100, a partir de 0, 0), sem o custo do comando. Foram 260 buscas, contando todas as dimensões que têm o bioma (28 de órbita e 2 lunares), todas com resultado, máximo 0,079 s. A geração foi conferida em `earth_orbit` e `moon`.

| Construção | Dimensão | locate (s) | x, z | Blocos presentes | Portas | Baús | Barris |
|---|---|---|---|---|---|---|---|
| asteroid_mining_rig | ad_astra:earth_orbit | 0.004 | 56, 184 | 2047/2047 | 2/2 | 2/2 | 1/1 |
| deep_space_observatory | ad_astra:earth_orbit | 0.000 | 8, 280 | 2156/2156 | 2/2 | 2/2 | 3/3 |
| orbital_derelict | ad_astra:earth_orbit | 0.020 | 504, 520 | 17010/17010 | 33/33 | 3/3 | 17/17 |
| orbital_fuel_refinery | ad_astra:earth_orbit | 0.000 | 88, 40 | 3246/3246 | 2/2 | 2/2 | 3/3 |
| orbital_relay_satellite | ad_astra:earth_orbit | 0.000 | 8, 40 | 922/922 | 2/2 | 2/2 | 1/1 |
| orbital_shipyard_berth | ad_astra:earth_orbit | 0.000 | 232, 120 | 2602/2602 | 3/3 | 2/2 | 3/3 |
| p19_space_orbit_debris | ad_astra:earth_orbit | 0.000 | 552, 296 | 4043/4043 | 1/1 | 3/3 | 0/0 |
| p19_space_orbit_ring | ad_astra:earth_orbit | 0.000 | 392, 392 | 8794/8794 | 14/14 | 4/4 | 5/5 |
| p19_space_orbit_solar_array | ad_astra:earth_orbit | 0.008 | 56, 568 | 7879/7879 | 3/3 | 3/3 | 1/1 |
| lunar_crashed_probe | ad_astra:moon | 0.079 | 8, 200 | 48821/50046 | 0/0 | 10/10 | 18/18 |
| lunar_emergency_bunker | ad_astra:moon | 0.000 | 8, 56 | 2557/2557 | 2/2 | 2/2 | 3/3 |
| lunar_mining_colony | ad_astra:moon | 0.000 | 136, 264 | 17233/17239 | 10/10 | 3/3 | 0/0 |
| p19_space_lunar_heritage | ad_astra:moon | 0.031 | 376, 568 | 18607/18960 | 2/2 | 2/2 | 3/3 |
| p19_space_lunar_farside | ad_astra:moon | 0.000 | 216, 72 | 48774/51221 | 6/6 | 2/2 | 3/3 |

As nove de órbita nascem com 100% dos blocos. Na Lua, portas, baús e barris estão todos lá; a diferença de blocos é pedra lunar trocada por `soul_soil`, minério de queijo e, na sonda, `desh_plating` de uma vila lunariana que cruza a caixa. Acesso a pé não foi julgado em órbita. Na Lua: bunker de emergência, herança e face oculta completos; sonda com 12 de 18 barris; colônia mineradora com 0 de 13.

## 5. Loot dos barris

500 sorteios por tabela com o carregamento real (inclui modificadores globais de loot): as 10 de `loot_table/barrels` e as 45 tabelas de baú que também são usadas em barris.

- Vazios: **0 em 27.500 sorteios**. `scraps` e `space_scraps` dão em média 1,5 pilha; as demais, de 3 a 9.
- Máquina avançada: **nenhuma**. Os únicos itens que são blocos com block entity são peças básicas (`create:cogwheel`, `shaft`, `fluid_pipe`, `track`, `copper_valve_handle`, `ad_astra:steel_cable`, `computercraft:cable`). `tools/audit_structure_progression.py --check-loot` dá 0 violações.
- Barris vanilla vazios em peças usadas: 1.838 na main, **0 na 0.9.1** (contagem nos NBT). Restam 107 sem tabela em moldes que nenhum pool usa.
- `immersiveengineering:wooden_barrel` e `metal_barrel` e o `createdieselgenerators:oil_barrel` são tanques de fluido, sem inventário de itens.
- `alexscaves:metal_barrel` e `rusty_barrel` têm inventário e estão sem tabela: 60 nas peças (usina A/B 22, `deep_mining_shaft` 22, `hydroelectric_dam` 16). Abrem vazios.

## 6. Parada após gerar Lua e órbita

Só os 336 mods. Em cada rodada: `forceload` de 256 chunks na Lua e 256 em `earth_orbit`, em coordenadas nunca geradas; `forceload remove all` e `stop` em seguida.

| Rodada | x = z (blocos) | Geração | `stop` até sair | `Saving worlds` até salvo |
|---|---|---|---|---|
| 1 | 16000 | 15,0 s | 4,2 s | 2,6 s |
| 2 | 32000 | 17,6 s | 5,2 s | 2,4 s |
| 3 | 48000 | 14,1 s | 4,6 s | 2,9 s |
| 4 | 64000 | 15,3 s | 4,4 s | 3,2 s |
| 5 | 80000 | 15,2 s | 4,4 s | 3,0 s |

As rodadas usaram o mesmo mundo em sequência, cada uma em área nova. Sem jogadores conectados.

## 7. Rearranque

O mesmo mundo foi reaberto, os 2.560 chunks das cinco rodadas recarregados em 17 s, parado em 1,6 s e reaberto de novo (3,8 s para parar). Contra o primeiro arranque da 0.9.1, a única linha nova é um `Can't keep up!` durante a recarga. Nenhuma falha de leitura de chunk.

## 8. Mundo antigo

Mundo criado na `c135a3a` com Xaero e SSRD (339 mods): 8 construções naturais, uma na Lua e uma em órbita, além de um baú e um barril com itens, um baú com tabela de loot e blocos do Create, Mekanism, Ad Astra e IE. A atualização seguiu [o guia](atualizacao-0.9.1.md): apagar os 3 JARs e `config/ssrd-common.toml`, copiar `config/`, `kubejs/`, `tools/` e `server-lock.json`, `install_server.py --verify` (336 mods, sem sobra).

- Abre sem pergunta nem erro.
- 11 regiões, **437 chunks, todos com o mesmo hash de blocos** antes e depois.
- **2.251 entidades de bloco antes e depois**, nenhuma perdida ou alterada; 294 recipientes com tabela e 15 com itens; 25 inícios de estrutura preservados.
- Avisos de registro ausente: **nenhum** bloco, item ou entidade. Só um WARN do NeoForge, `The following mods have version differences that were not resolved`: `ssrd`, `xaerolib`, `xaerominimap` e `xaeroworldmap` `-> MISSING`. É esperado.
- Cinco `Configuration file ... is not correct. Correcting` (`everycomp-entries`, `everycomp-hazardous`, `createpropulsion-common`, `aeroclaims-server`, `createbigcannons-server`) aparecem também no arranque limpo.
- O passo de backup (`tools/backup.py save`) funcionou numa cópia com `level-name=world`; a ferramenta só aceita esse nome.

Mundo pequeno e sem dados de jogador (inventário, pontos de mapa, máquinas em funcionamento).

## Falhas e achados

### Sem acesso a pé

"Degrau" é a menor subida por passo, medida no servidor, que dá acesso a tudo; o jogo permite 1. Partindo das próprias portas, a circulação interna alcança 100% dos alvos nos casos com porta: o problema é chegar de fora.

| Peça | x, z | Porta ou alvo sem acesso | A pé | Degrau |
|---|---|---|---|---|
| `field_lab` | 2104, -472 | 2096, 66, -452 | 0/32 | 2 |
| `field_lab` | 1064, -3432 | 1028, 68, -3440 | 0/32 | 3 |
| `p19_city_rescue_hq` | -776, -1880 | -780, 75, -1900 | 0/17 | 4 |
| `p19_city_steel_mill` | 1320, -5112 | 1301, 71, -5102 | 0/11 | 6 |
| `p19_terra_deep_dish` | 10648, 10280 | 10640, 127, 10264 | 0/12 | 3 |
| `p19_terra_weather_station` | -3800, -1112 | -3825, 73, -1130 | 0/9 | 2 |
| `p19_small_water_works` | 3064, -904 | 3056, 94, -914 | 0/4 | 2 |
| `automotive_factory` (em água) | 248, 1416 | 263, 66, 1368 | 0/132 | 2 |
| `p19_small_prospect_mine` (pico, sem porta) | -1144, -1640 | -1147, 174, -1650 | 0/5 | não medido |
| `lunar_mining_colony` (f19c) | 136, 264 (Lua) | 112, 113, 244 | 0/13 | 2 |

**Causa provável:** terreno em volta mais baixo que a soleira. No `field_lab` de 1064, -3432 isso foi conferido bloco a bloco: há um fosso em volta da plataforma, com o chão em y≈65 entre o terreno (y≈69) e o piso do prédio (y≈67). Essas peças têm `beard_thin`, `start_height` de -3 a -7 e piso vários blocos acima da base do molde; a hipótese é que a adaptação de terreno toma a base como nível do chão. Nos outros casos só o degrau foi medido. `start_height`, `terrain_adaptation` e a altura do piso não mudaram na 0.9.1, então deve existir na main, **o que não foi testado**.

### Acesso parcial (19 casos)

| Peça | x, z | A pé | Observação |
|---|---|---|---|
| `industrial_bunker` | -2536, -840 | 68/78 | torre do pyromancer |
| `abandoned_modern_city` | -680, 1960 | 328/333 | água |
| `abandoned_port` | 296, 312 | 54/70 | água |
| `cargo_shipwreck` | 2024, 2840 | 8/11 | submerso |
| `coastal_lighthouse_drydock` | 504, 1496 | 16/18 | água |
| `deep_mining_shaft` | 984, -552 | 13/19 | — |
| `genesis_digsite_lab` | 680, 1256 | 40/41 | — |
| `genesis_island_complex` | 2920, -840 | 208/218 | — |
| `hydroelectric_dam` | -488, 376 | 6/10 | água |
| `p19_city_rail_viaduct` | 72, 568 | 27/28 | — |
| `p19_industry_quarry` | -1928, -1896 | 5/8 | — |
| `p19_nexus_archive_library` | -1240, 4728 | 94/118 | — |
| `p19_sea_abyssal_ruins` | -2760, 2568 | 3/12 | submerso |
| `p19_sea_shipyard` | 3336, -952 | 15/16 | — |
| `p19_small_stranded_convoy` | 2808, -1096 | 6/9 | — |
| `p19_terra_alpine_village` | -3832, -1592 | 47/51 | — |
| `rail_depot` | -1496, 280 | 53/55 | água |
| `research_vessel_wreck` | -2264, -1400 | 11/12 | submerso |
| `shopping_arcade` | -2872, -2440 | 48/50 | água |

Fora o bunker, as causas não foram investigadas; vários estão em água, onde o critério "a pé" é fraco.

### Soterramento e cruzamentos (casos acima de 20 colunas)

| Peça | x, z | Colunas | Causa provável |
|---|---|---|---|
| `field_lab` | -792, -792 | 81 | terra grossa dentro do prédio; `unusual_prehistory:plains_fossil` cruza a caixa |
| `p19_helios_collider` | 1704, -10712 | 69 (e 206 blocos de ar com água) | não investigada |
| `industrial_bunker` | -2536, -840 | 61 | `irons_spellbooks:pyromancer_tower` cruza a caixa |
| `p19_helios_thermal_plant` | 760, 616 | 32 | `ars_additions:ruined_portal` cruza a caixa |
| `industrial_bunker` | -376, 1752 | 21 | terra na altura da entrada (local y 28-29), relevo |

- `industrial_bunker` em -2536, -840: 175 `deepslate_bricks` viraram ar e outros blocos viraram os da torre; 3 barris em -2567, 56, -870/-876/-880 ficam sem acesso. Portas, baús e barris continuam lá.
- `p19_sea_abyssal_lab` em -2680, 3064: 427 blocos de pedra do molde estão como água. Causa não investigada.
- 16 casos têm peça de outra estrutura cruzando a caixa (a maioria `alexscaves:ocean_trench`); nenhum perdeu porta, baú ou barril.
- Muitas diferenças de blocos nos moldes são pedra e terra virando minério ou variantes de pedra, efeito normal da geração.

## Correções no medidor

Só em `tests/integracao/`:

- O sorteio de loot usava uma origem diferente a cada vez e um modificador do Immersive Engineering gerava um chunk por sorteio. Passou a usar origem fixa.
- O percurso descartava posições abaixo da caixa da estrutura; no mar e em montanha a partida não saía do lugar. O limite passou a ser o do mundo, e os 32 casos com falha foram refeitos. `tests/geracao/Medicao.java` tem o mesmo limite e **não foi alterado**.
- O percurso passou a atravessar portão de cerca.

## O que não foi medido

- Cliente: JourneyMap, botões, minimapa, água, shaders, aparência, entrada de jogador.
- Usina nuclear e subúrbio.
- Nether, End, Aether, Marte e demais planetas.
- Mais de uma seed, e mais de uma amostra por família (fora bunker e laboratório). O resultado de acesso depende do relevo sorteado.
- Acesso e soterramento das mesmas construções na main.
- Abrir baús e barris como jogador (Lootr, conteúdo por pessoa).
- Conclusão das missões ajustadas.
- Parada com jogadores conectados ou com máquinas funcionando.
- Terreno alterado fora das peças e degrau no contorno (só valem para a usina).
- Memória: uma amostra de RSS por revisão.

## Como reproduzir

`tests/integracao/`: `Integracao.java` (mod de medição, só em servidor descartável), `servidor.py`, `comparar_logs.py`, `regiao.py` e, em `roteiros/`, os scripts usados. Os roteiros esperam os dois servidores já instalados em `/root/t/`.

## Anexo: casos do Overworld

"A pé" é porta · baú · barril.

| Construção | Relevo | x, z | Portas | Baús | Barris | A pé (p/b/br) | Colunas soterradas |
|---|---|---|---|---|---|---|---|
| industrial_bunker | acidentado | 280, 1272 | 1/1 | 14/14 | 48/48 | 1/1 · 14/14 · 48/48 | 0 |
| industrial_bunker | plano | -376, 1752 | 1/1 | 14/14 | 48/48 | 1/1 · 14/14 · 48/48 | 21 |
| industrial_bunker | acidentado | -1512, 1816 | 1/1 | 14/14 | 48/48 | 1/1 · 14/14 · 48/48 | 0 |
| industrial_bunker | agua | -2536, -840 | 1/1 | 14/14 | 48/48 | 2/2 · 14/14 · 52/62 | 61 |
| industrial_bunker | agua | 1272, -2552 | 1/1 | 14/14 | 48/48 | 1/1 · 14/14 · 48/48 | 0 |
| industrial_bunker | inclinado | 2280, -2168 | 1/1 | 14/14 | 48/48 | 1/1 · 14/14 · 48/48 | 0 |
| industrial_bunker | inclinado | -2664, 1720 | 1/1 | 14/14 | 48/48 | 1/1 · 14/14 · 48/48 | 1 |
| industrial_bunker | plano | 1304, 5096 | 1/1 | 14/14 | 48/48 | 1/1 · 14/14 · 48/48 | 0 |
| field_lab | acidentado | -792, -792 | 1/1 | 14/14 | 17/17 | 1/1 · 14/14 · 17/17 | 81 |
| field_lab | inclinado | 1720, -216 | 1/1 | 14/14 | 17/17 | 1/1 · 14/14 · 17/17 | 1 |
| field_lab | acidentado | 2104, -472 | 1/1 | 14/14 | 17/17 | 0/1 · 0/14 · 0/17 | 0 |
| field_lab | agua | -2376, 520 | 1/1 | 14/14 | 17/17 | 1/1 · 14/14 · 17/17 | 17 |
| field_lab | agua | 1240, -2216 | 1/1 | 14/14 | 17/17 | 1/1 · 14/14 · 17/17 | 0 |
| field_lab | inclinado | 1064, -3432 | 1/1 | 14/14 | 17/17 | 0/1 · 0/14 · 0/17 | 0 |
| abandoned_data_center | agua | -1416, 232 | 30/30 | 3/3 | 11/11 | 30/30 · 3/3 · 11/11 | 0 |
| abandoned_hospital | agua | -2360, -648 | 29/29 | 9/9 | 22/22 | 29/29 · 9/9 · 22/22 | 0 |
| abandoned_modern_city | agua | -680, 1960 | 216/216 | 41/41 | 87/87 | 205/205 · 37/41 · 86/87 | 0 |
| abandoned_port | agua | 296, 312 | 0/0 | 10/10 | 60/60 | 0/0 · 10/10 · 44/60 | 0 |
| abyssal_research_station | agua | -1032, -360 | 4/4 | 10/10 | 22/22 | 4/4 · 10/10 · 22/22 | 0 |
| aeronautics_hangar | agua | -2584, 648 | 0/0 | 5/5 | 4/4 | 0/0 · 5/5 · 4/4 | 0 |
| automotive_factory | agua | 248, 1416 | 26/26 | 4/4 | 102/102 | 0/26 · 0/4 · 0/102 | 0 |
| cargo_shipwreck | agua | 2024, 2840 | 2/2 | 3/3 | 5/5 | 2/2 · 4/4 · 2/5 | 0 |
| coastal_lighthouse_drydock | agua | 504, 1496 | 9/9 | 3/3 | 6/6 | 9/9 · 2/3 · 5/6 | 0 |
| crashed_submarine | agua | -1288, -344 | 4/4 | 2/2 | 6/6 | 4/4 · 2/2 · 6/6 | 0 |
| deep_mining_shaft | acidentado | 984, -552 | 12/12 | 5/5 | 2/2 | 10/12 · 3/5 · 0/2 | 0 |
| genesis_aquatic_lagoon | acidentado | 1112, 2712 | 8/8 | 1/1 | 6/6 | 8/8 · 1/1 · 6/6 | 0 |
| genesis_aviary_dome | acidentado | 2408, -1512 | 7/7 | 4/4 | 13/13 | 7/7 · 4/4 · 13/13 | 2 |
| genesis_digsite_lab | inclinado | 680, 1256 | 0/0 | 11/11 | 30/30 | 0/0 · 11/11 · 29/30 | 6 |
| genesis_island_complex | acidentado | 2920, -840 | 117/117 | 30/30 | 74/74 | 106/114 · 28/30 · 74/74 | 0 |
| genesis_monorail_quarantine | acidentado | 2536, -584 | 16/16 | 2/2 | 12/12 | 16/16 · 2/2 · 12/12 | 0 |
| genesis_predator_isles | agua | 3256, 1672 | 14/14 | 1/1 | 12/12 | 14/14 · 1/1 · 12/12 | 0 |
| genesis_research_paddock | acidentado | 2392, -568 | 0/0 | 12/12 | 11/11 | 0/0 · 12/12 · 11/11 | 11 |
| genesis_visitor_center | acidentado | -1480, -2680 | 11/11 | 7/7 | 8/8 | 11/11 · 7/7 · 8/8 | 0 |
| hydroelectric_dam | agua | -488, 376 | 6/6 | 4/4 | 0/0 | 4/6 · 2/4 · 0/0 | 0 |
| industrial_village | acidentado | 456, 1032 | 26/26 | 3/3 | 26/26 | 26/26 · 3/3 · 26/26 | 0 |
| medieval_hamlet | agua | 360, 968 | 26/26 | 3/3 | 36/36 | 26/26 · 3/3 · 36/36 | 0 |
| metro_station_ruin | acidentado | 248, 3496 | 41/41 | 5/5 | 23/23 | 41/41 · 5/5 · 23/23 | 0 |
| ocean_platform | agua | 312, 56 | 1/1 | 10/10 | 28/28 | 1/1 · 10/10 · 28/28 | 0 |
| oil_refinery_complex | agua | 1576, -2024 | 13/13 | 4/4 | 11/11 | 13/13 · 4/4 · 11/11 | 0 |
| p19_aether_rift_observatory | agua | 1000, 1128 | 4/4 | 3/3 | 1/1 | 4/4 · 3/3 · 1/1 | 0 |
| p19_city_mangrove_clinic | agua | -5240, -1496 | 9/9 | 2/2 | 5/5 | 9/9 · 2/2 · 5/5 | 0 |
| p19_city_rail_viaduct | inclinado | 72, 568 | 14/14 | 3/3 | 11/11 | 14/14 · 3/3 · 10/11 | 0 |
| p19_city_rescue_hq | acidentado | -776, -1880 | 10/10 | 2/2 | 5/5 | 0/10 · 0/2 · 0/5 | 0 |
| p19_city_sports_ground | acidentado | -824, 4552 | 5/5 | 2/2 | 31/31 | 5/5 · 2/2 · 31/31 | 0 |
| p19_city_steel_mill | inclinado | 1320, -5112 | 5/5 | 3/3 | 3/3 | 0/5 · 0/3 · 0/3 | 0 |
| p19_desert_oasis | locate | 6664, 5896 | 2/2 | 2/2 | 8/8 | 2/2 · 2/2 · 8/8 | 5 |
| p19_directorate_site_zero | locate | 4600, -9080 | 8/8 | 10/10 | 9/9 | 8/8 · 10/10 · 9/9 | 0 |
| p19_genesis_coast_labs | agua | -3608, 3096 | 7/7 | 3/3 | 4/4 | 7/7 · 3/3 · 4/4 | 0 |
| p19_genesis_safari_lodge | inclinado | 4568, -536 | 16/16 | 3/3 | 9/9 | 16/16 · 3/3 · 9/9 | 0 |
| p19_genesis_secret_bunker | inclinado | -1160, -3096 | 9/9 | 4/4 | 2/2 | 9/9 · 4/4 · 2/2 | 0 |
| p19_genesis_valley_reserve | acidentado | 2088, 184 | 11/11 | 5/5 | 5/5 | 11/11 · 5/5 · 5/5 | 0 |
| p19_helios_collider | locate | 1704, -10712 | 1/1 | 6/6 | 2/2 | 1/1 · 6/6 · 2/2 | 69 |
| p19_helios_thermal_plant | acidentado | 760, 616 | 3/3 | 2/2 | 3/3 | 3/3 · 2/2 · 3/3 | 32 |
| p19_helios_wind_ridge | acidentado | -1432, -3224 | 6/6 | 3/3 | 1/1 | 6/6 · 3/3 · 1/1 | 0 |
| p19_industry_oil_rail_terminal | locate | -4408, -7688 | 6/6 | 4/4 | 3/3 | 6/6 · 4/4 · 3/3 | 0 |
| p19_industry_quarry | acidentado | -1928, -1896 | 3/3 | 2/2 | 3/3 | 1/3 · 1/2 · 3/3 | 0 |
| p19_industry_recycling_yard | locate | 6520, -5288 | 3/3 | 2/2 | 12/12 | 3/3 · 2/2 · 12/12 | 0 |
| p19_link_coast | agua | -3112, 344 | 0/0 | 4/4 | 3/3 | 0/0 · 4/4 · 3/3 | 0 |
| p19_link_genesis | locate | -7512, 5768 | 0/0 | 4/4 | 2/2 | 0/0 · 4/4 · 2/2 | 0 |
| p19_link_industrial | acidentado | 88, -2440 | 0/0 | 4/4 | 3/3 | 0/0 · 4/4 · 3/3 | 0 |
| p19_link_rural | acidentado | -1144, -1384 | 0/0 | 4/4 | 16/16 | 0/0 · 4/4 · 16/16 | 0 |
| p19_link_science | acidentado | -2296, -4856 | 0/0 | 4/4 | 0/0 | 0/0 · 4/4 · 0/0 | 0 |
| p19_nexus_archive_library | acidentado | -1240, 4728 | 6/6 | 3/3 | 109/109 | 6/6 · 3/3 · 85/109 | 0 |
| p19_nexus_automation_foundry | agua | -2152, 1112 | 5/5 | 6/6 | 4/4 | 5/5 · 6/6 · 4/4 | 0 |
| p19_polar_seed_vault | inclinado | -4504, -1224 | 12/12 | 4/4 | 20/20 | 12/12 · 4/4 · 20/20 | 0 |
| p19_sea_abyssal_lab | agua | -2680, 3064 | 19/19 | 11/11 | 9/9 | 19/19 · 11/11 · 9/9 | 0 |
| p19_sea_abyssal_ruins | agua | -2760, 2568 | 4/4 | 2/2 | 6/6 | 2/4 · 1/2 · 0/6 | 0 |
| p19_sea_dome_settlement | agua | 2696, 1624 | 20/20 | 5/5 | 52/52 | 20/20 · 5/5 · 52/52 | 0 |
| p19_sea_icebreaker | agua | 3672, -4968 | 25/25 | 5/5 | 15/15 | 25/25 · 5/5 · 15/15 | 0 |
| p19_sea_marina | agua | -840, 1976 | 10/10 | 2/2 | 4/4 | 10/10 · 2/2 · 4/4 | 0 |
| p19_sea_nodule_mine | agua | -1528, 2536 | 4/4 | 3/3 | 5/5 | 4/4 · 3/3 · 5/5 | 1 |
| p19_sea_passenger_ferry | agua | -600, -600 | 15/15 | 2/2 | 3/3 | 15/15 · 2/2 · 3/3 | 0 |
| p19_sea_reef_station | agua | 4616, -1912 | 3/3 | 2/2 | 0/0 | 3/3 · 2/2 · 0/0 | 0 |
| p19_sea_shipyard | acidentado | 3336, -952 | 5/5 | 2/2 | 9/9 | 5/5 · 2/2 · 8/9 | 0 |
| p19_sea_tanker_wreck | agua | 424, 88 | 5/5 | 4/4 | 9/9 | 5/5 · 4/4 · 9/9 | 0 |
| p19_small_diver_cache | agua | 200, 280 | 0/0 | 1/1 | 0/0 | 0/0 · 1/1 · 0/0 | 0 |
| p19_small_downed_aircraft | inclinado | -936, -3048 | 0/0 | 1/1 | 1/1 | 0/0 · 1/1 · 1/1 | 0 |
| p19_small_fishing_pier | inclinado | -2184, 1368 | 1/1 | 1/1 | 1/1 | 1/1 · 1/1 · 1/1 | 0 |
| p19_small_genesis_hide | inclinado | -1192, -2280 | 0/0 | 1/1 | 2/2 | 0/0 · 1/1 · 2/2 | 0 |
| p19_small_prospect_mine | acidentado | -1144, -1640 | 0/0 | 1/1 | 4/4 | 0/0 · 0/1 · 0/4 | 0 |
| p19_small_radio_hut | locate | 12424, -1704 | 1/1 | 1/1 | 1/1 | 1/1 · 1/1 · 1/1 | 0 |
| p19_small_rail_halt | inclinado | 200, -552 | 0/0 | 1/1 | 0/0 | 0/0 · 1/1 · 0/0 | 0 |
| p19_small_ranger_post | inclinado | 40, -3032 | 1/1 | 1/1 | 2/2 | 1/1 · 1/1 · 2/2 | 0 |
| p19_small_sea_marker | agua | 232, 40 | 0/0 | 1/1 | 0/0 | 0/0 · 1/1 · 0/0 | 0 |
| p19_small_stranded_convoy | acidentado | 2808, -1096 | 0/0 | 1/1 | 8/8 | 0/0 · 1/1 · 5/8 | 0 |
| p19_small_trail_shelter | locate | -8616, 11480 | 1/1 | 1/1 | 2/2 | 1/1 · 1/1 · 2/2 | 0 |
| p19_small_water_works | plano | 3064, -904 | 1/1 | 1/1 | 2/2 | 0/1 · 0/1 · 0/2 | 0 |
| p19_survey_camp | agua | 1784, 24 | 0/0 | 1/1 | 1/1 | 0/0 · 1/1 · 1/1 | 1 |
| p19_terra_alpine_village | inclinado | -3832, -1592 | 25/25 | 6/6 | 20/20 | 25/25 · 6/6 · 16/20 | 0 |
| p19_terra_deep_dish | locate | 10648, 10280 | 7/7 | 3/3 | 2/2 | 0/7 · 0/3 · 0/2 | 0 |
| p19_terra_roadside_stop | acidentado | 3704, 1128 | 5/5 | 2/2 | 4/4 | 5/5 · 2/2 · 4/4 | 0 |
| p19_terra_rural_airfield | inclinado | -424, -792 | 9/9 | 5/5 | 4/4 | 9/9 · 5/5 · 4/4 | 0 |
| p19_terra_university | acidentado | -4728, 2680 | 61/61 | 11/11 | 11/11 | 61/61 · 11/11 · 11/11 | 0 |
| p19_terra_weather_station | inclinado | -3800, -1112 | 5/5 | 3/3 | 1/1 | 0/5 · 0/3 · 0/1 | 0 |
| rail_depot | agua | -1496, 280 | 0/0 | 8/8 | 46/46 | 0/0 · 9/9 · 44/46 | 0 |
| research_vessel_wreck | agua | -2264, -1400 | 3/3 | 2/2 | 7/7 | 3/3 · 2/2 · 6/7 | 0 |
| shopping_arcade | agua | -2872, -2440 | 14/14 | 7/7 | 29/29 | 13/14 · 7/7 · 28/29 | 0 |
| submerged_atlantis_district | agua | -2072, 1736 | 16/16 | 13/13 | 2/2 | 16/16 · 13/13 · 2/2 | 5 |
| terrestrial_launch_center | inclinado | -2568, 440 | 14/14 | 2/2 | 1/1 | 14/14 · 2/2 · 1/1 | 0 |
