reprovado
FINAL

# Teste da 0.9.2 no servidor (revisão c4b9e4e), seed 19001918

Servidor descartável em instalação limpa (NeoForge 21.1.269, Java 21, `pack.py build`), um por vez, EULA autorizada pelo dono. `pack/`, `tools/` e construções não mudaram; nenhum limite foi afrouxado.

## Impede a 0.9.2

1. **Os scripts de ruas (`08`) e de cômodos (`09`) não funcionam no jogo** (zero blocos escritos em 5 bairros). Quatro defeitos, cada um bastando para quebrar; os mocks locais não os pegam:

| # | Script | Defeito | Correção provável |
|---|---|---|---|
| a | 08 (16 casos), 09 (22) | Rhino: `const` dentro de laço guarda o primeiro valor (script mínimo: `[0,0,0]` em vez de `[0,10,20]`) | `let` (testado: certo em `for` e `while`) |
| b | 08 linha 50 | `piso.is(Block)` ambíguo com `is(HolderSet)`: `InternalError` | `String(piso.getBlock())` |
| c | 09 `comodosVegetal` | `estado.is(TagKey)` ambíguo com `is(HolderSet)` | `estado.getTags()` |
| d | 09 máscaras | `JsonIO.read` vira número o texto só de dígitos (15 dos 335 setores): `Cannot convert NaN to int` | `JsonIO.readJson` |

2. **Metrô: 60% de `7b7886a`** (82% de `df8e118`; meta 85%).
3. **Ilha Genesis: 40% dos inícios de `1cf429a`** (2 de 5; meta 60%; amostra muito pequena).
4. **Acesso das cidades abaixo de 100%:** bairro (−3696,1184) enterrado, hospital (−480,−3792) inundado, um barril sem acesso em todo `shopping_arcade_a`, e árvores dentro de casas (esperado sair com o item 1, não verificado).

## Pode ficar para depois

- Colisão desatualizada do Sable quando um veículo já está perto durante a escrita (volta ao recarregar). Só passa a existir depois de corrigido o item 1.
- Paredes da ilha aceita: mais colunas ≥9 que em `7b7886a`, com o mesmo máximo.
- Um baú em `medieval_hamlet` e porta + baú em `outer_planets_sanctuary`, em inícios novos.
- `pixie_village` 37 → 30 e algumas construções do pack mais raras (Parte 5).

## Parte 1 — travadas

Servidor sobe com 3/3 scripts de inicialização e 10/10 de servidor, 0 erros e 0 avisos. Erros de Rhino em execução: os da tabela.

**Os tempos do pack entregue não valem** (os scripts quase não trabalham). Abaixo, cópias de medição com os quatro contornos (`perfil_bairros.py --corrigir`), 10 pontos de cidade gerados chunk a chunk (12×12 cada), em ms:

| Chamada | n | mediana | p95 | máximo | >50 ms |
|---|---:|---:|---:|---:|---:|
| 08 carga | 240 | 0,20 | 0,52 | 5,9 | 0 |
| 08 tick | 691 | 1,01 | 2,1 | 13,8 | 0 |
| 09 carga | 544 | 0,09 | 0,36 | 3,9 | 0 |
| 09 tick | 597 | 1,48 | 3,1 | 117 | 2 |

Base `df8e118` (ruas por chunk de bairro): mediana 0,33, p95 89, máximo 4500. A travada de segundos não voltou.

- Reentrada: 0. Carga de chunk disparada de dentro das chamadas: 0.
- Fila expirada **sem trabalhar: 0** nos dois. Pela metade: 86 no `08` (esperando vizinho por 160 ticks; a amostra inclui as bordas da área carregada), 0 no `09`. Fila cheia: 0.
- `08` pediu vizinho ainda indisponível 13 451 vezes (`getChunkForLighting`, sem carregar; conta cada nova tentativa).
- O contorno 3 usa texto de tags e é mais lento que o `is` nativo. Carga por `forceload` chunk a chunk, não por jogador voando.

Paradas sem instrumentação, **pack entregue** (`forceload` de 14×14 chunks em bairro novo e `stop`): **7,4 s** (5760,4720), **9,8 s** (-2160,2480), **6,6 s** (1792,-3760). Base `df8e118`: 5,9, 3,0 e 2,8 s (área lá não registrada). Nenhuma travou. (-2688,-2848) e (-5024,-2128), bairros no relatório anterior, não são bairros nesta rodada.

## Parte 2 — escrita direta na seção

Com o pack entregue não há o que conferir (nada é escrito). Com as cópias corrigidas, 47 blocos em 9 cidades (24 `cave_air`, 17 escadas de mão, 4 degraus, 2 andesitos):

- Persistência: 47/47 iguais antes e depois de salvar e reiniciar; nada reescrito na volta.
- Mapas de altura (os 4, em 32 colunas): 0 errados antes e depois.
- Luz (215 células, regra de propagação; formas parciais e vizinhas fora da conta): 0 erradas antes e depois.
- **Colisão do Sable, sem cliente** (cubos `sable spawn block` soltos sobre degraus; 2 alvos):
  - Cubo criado depois da escrita: colide. Igual depois de reiniciar.
  - Corpo já parado a 3 blocos **antes** da escrita, em (1746,65,-3758): a sonda **atravessou o degrau e o andesito de baixo** (parou em y 64,5; no controle rola sobre o degrau). Depois de recarregar, colide de novo. No outro alvo o corpo vizinho caiu numa caverna antes da escrita e a colisão saiu certa.
  - Pelo JAR 2.0.7: `PhysicsChunkTicketManager.addTicket` copia a seção (`handleChunkSectionAddition`) quando um corpo chega perto; depois só `handleBlockChange` (via `LevelChunk.setBlockState`) atualiza a cópia, e a escrita direta não passa por ele. Vale também para folhas retiradas (colisão fantasma; não medido).
- Parada das sessões com escrita e cubos: 4 a 24 s.

## Parte 3 — cidades (pack entregue)

Sorteio em 800×800 chunks, seed 19001918. `7b7886a` foi sorteada agora; `df8e118` vem do relatório das cidades. Gerados 49 casos (todos os subúrbios e hospitais, até 3 por modelo e relevo nas outras).

| Tipo | `7b7886a` | `df8e118` | 0.9.2 | Acesso a pé: portas; recipientes; destes, barris | Casos com falha de acesso |
|---|---:|---:|---:|---|---|
| Subúrbio | 20 | 21 | 15 | 1438/1486; 533/556; 337/351 | 6 de 15 |
| Hospital | 11 | 9 | 10 | 396/400; 457/470; 368/380 | 1 de 10 |
| Shopping | 12 | 18 | 12 | 118/118; 308/315; 239/246 | 7 de 11 |
| Metrô | 15 | 11 | **9** | 285/285; 218/218; 177/177 | 0 de 9 |
| Quartel | 6 | 7 | 4 | 44/44; 32/32; 24/24 | 0 de 4 |
| Mangue | 1 | 1 | **0** | — | — |
| Esportes | 0 | 0 | 0 | — | — |
| Total | 65 | 67 | 50 | | |

**Metrô: 60% de `7b7886a` e 82% de `df8e118`. Meta de 85% não atingida.** Mangue e quartel são amostras pequenas. O relatório anterior viu variação de sorteio entre inicializações; dentro desta, o sorteio repetido deu 0 diferenças.

Acesso (meta 100%: **não atingida** em subúrbio, hospital e shopping):

| Onde (pivô) | Peça e posição | Falha | Causa provável |
|---|---|---|---|
| S (−3696,1184), ponto antigo | res_house_a (−3671,39,1218), res_town_b (−3661,36,1218) | 34 portas, 13 recipientes (9 barris); 441 colunas soterradas; paredão de 27 em (−3675,39,1220); 2 lotes sem caminho | rua desce num buraco; o filtro de relevo não pega |
| S (5696,416) | a (5690,79,416); res_house_b (5690,72,374) | 8 portas, 2 recipientes; 1 recipiente | `a`: não determinada; house_b: árvore |
| S (−2160,2480), (5808,2464) | res_house_a (−2126,63,2515); res_town_b (5843,63,2498) e res_house_b (5833,63,2498) | 2 portas, 2 recipientes; 4 portas, 3 recipientes | árvore dentro (`09` inativo) |
| S (−752,−4352), (−1984,4736) | a (−752,65,−4358); res_playground (−2035,61,4761) | 1 recipiente; 1 barril, lote sem caminho | não determinada; corte na encosta |
| H (−480,−3792) | hospital_a: x −491..−475, y 60–61, z −3763..−3753 | 4 portas, 13 recipientes (12 barris) | **térreo inundado** (água em y 60–62 dentro da peça) |
| Shopping, 7 de 7 casos com shopping_arcade_a | (−470,72,−2117), (−1339,70,−3254), (−6325,101,−4618), (−5659,65,−5686), (3333,66,922), (−2842,65,−2459), (−597,66,−4090) | 1 barril em cada | mesmo ponto do molde: barril sem acesso (defeito do NBT) |

- **Pontos antigos:** shopping (−4640,4416), metrô (−1584,−3168), (−480,−3840), (−4528,4192) e mangue (−5248,−1504) **não são mais inícios** (forçados na medição, não nasceram). S (−3696,1184) continua e continua ruim.
- **Soterrado:** 1 de 49 casos (o de cima). **Alagado:** só o hospital (−480,−3792), abaixo da entrada; água no ar do molde acima dela: 0.
- **Paredões** (9+ além do natural, 3+ colunas): S 1/15; H 4/10, pior 39 em (−1595,33,1857), campanha; M 4/9, pior 59 em (−1389,40,4135), bicicletas, 13 colunas; C 4/11, até 15; Q 1/4, 19.
- **Árvore dentro do ar do molde:** S 7 casos (75 blocos), H 3 (12), M 2 (10), Q 2 (52), C 3 (18). Esperado com o `09` inativo.
- **Ruas cortadas** (lote sem ligação só pela rua): S 7/194, H 3/90, M 2/81, C 1/99, Q 0/36; sem caminho por chão nenhum: 3 lotes, só em S. Sem escadas, porque o `08` está inativo.
- **Sobreposição:** 12 casos cruzam estruturas de outros mods (`ae2:meteorite`, templos de `dungeons_arise` e `evilcraft`, santuários `nova_structures` etc.). **Nenhum cruza fenda oceânica, vila das fadas ou centro de dados**, nem outra construção do pack.

## Parte 4 — ilha Genesis e biosfera

Inícios reais (`spacing.py`, quadrado: 1000×1000 chunks na Terra, 400×400 em Marte), `1cf429a` contra a atual (`retencao_encostas.py`):

| Construção | `1cf429a` | 0.9.2 | Retenção (meta 60%) |
|---|---:|---:|---|
| genesis_island_complex | 5 | 2 | **40%: reprovado** (amostra muito pequena; não repeti nas seeds 20261230 e 777) |
| mars_biosphere | 19 | 12 | 63%: passa |

Retenção nos mesmos inícios; nenhum mudou de lugar. A ilha antiga (2920,−840) é recusada. `locate` de (0,0): ilha (−2416,4272), **4907 blocos, 25,1 s** (antes do filtro: 3033); biosfera (−1088,272), 1121 blocos, 0,2 s (antes: 794).

Paredes (máximo / colunas ≥9 / ≥20) nos mesmos inícios, e acesso (portas; baús; barris):

| Local | `7b7886a` paredes | 0.9.2 paredes | `7b7886a` acesso | 0.9.2 acesso |
|---|---|---|---|---|
| Ilha aceita (−2416,4272) | 39/89/6 | **39/188/4** (pior em −2480,70,4317) | 144/147; 35/36; 135/135 | **147/147; 36/36; 135/135** |
| Biosfera (−1840,368) | 6/0/0 | 6/0/0 | 0/16; 0/2; 0/15 | 16/16; 2/2; 15/15 |

Garagens, torre e baú do herbívoro da ilha: acessíveis. Observatório de Mercúrio (280,152): 10/10; 2/2; **11/11** (era 10/11). Ilha antiga em `7b7886a`, para referência: 67/326/215.

## Parte 5 — o resto

- **Geração:** as 123 construções têm início nas amostras ou no `locate` (esportes: (3520,11984); `directorate_site_zero`: (4592,−9088); `nether_geothermal`: (−1216,−592); `aether_sky_observatory`: (1296,−2608)).
- **Acesso** (42 de `teste-acesso-2` mais o laboratório; `/itest casos`): portas 554/555, baús 183/185, barris 510/510. Base `c1e8ef2` nas 42: 495/503, 178/179, 513/514. 23 posições antigas já não são inícios (medidas no mais próximo), então os totais não são par a par. As outras 74 construções não tiveram o acesso medido (sem base).

| Falha | Posição | Causa provável |
|---|---|---|
| `medieval_hamlet` (1192,−600), 1 baú | `medieval_hamlet_b` local 5,11,5 em (1203,78,−630) | não determinada (início novo; o antigo tinha 3/3) |
| `outer_planets_sanctuary` (−520,−1128), 1 porta e 1 baú | porta virou ar em (−547,69,−1126); baú (−550,69,−1123) | cruza `adastraplanets:titan/alien_ruin` |

- **Laboratório (−792,−792):** não é mais início. No mais próximo, (−760,−824): 14/14 baús, 17/17 barris, 1/1 porta. Os 3 baús de `field_lab_camaras` não puderam ser repetidos no mesmo relevo.
- **Terceiros** (área de 30/12, contra `7b7886a`): 1943 × 1941. Dos 72 tipos com 5+, 11 abaixo de 95%: `pixie_village` 37 → 30, naufrágio encalhado 7 → 5, caverna do dragão de fogo 8 → 6; os demais perdem 1 ou 2.
- **Nossas** (quadrado): 2059 × 2046. Abaixo de 85%: parada de estrada 8 → 3, ilha Genesis 5 → 2, centro de dados 24 → 16, **metrô 19 → 12 (63%)**, biosfera 19 → 12, fundição Nexus 14 → 10, entre outras menores. Pares sobrepostos entre nossas: 7 × 7; com terceiros na área de 30/12: 13 → 8.
- **Log:** nas contagens de mesmo procedimento, 0 mensagens ERROR/FATAL novas (363 × 362). Nas gerações, além do erro do `08`, só `POI data mismatch` e `Blueprint Repaletter` (sem base de mesmo procedimento).

## Medidor (só `tests/`)

- `perfil_bairros.py` não rodava no jogo (`const` no ouvinte: `redeclaration of var`). Corrigido; ganhou mediana, >50 ms, contadores e `--corrigir` (só altera a cópia).
- `spacing.py` só ligava o servidor no Windows (`win_args.txt`).
- `Medicao.java` ganhou `forcar` (pontos antigos). Novos `roteiros/teste092.py` e `Verifica.java`. Trazidos `tests/integracao` (472b3d5) e os medidores de 25b9a91.

## Não medido

Cliente e aparência; jogador carregando o mundo voando; escadas, ruas cortadas e árvores com `08`/`09` corrigidos no pack; 3 paradas com os scripts funcionando (nas sessões da Parte 2 foram de 4 a 24 s); colisão fantasma de folhas retiradas; seeds 20261230 e 777; caso de esportes (sem sorteio em 800×800); acesso das outras 74 construções; abertura de recipiente e loot.
