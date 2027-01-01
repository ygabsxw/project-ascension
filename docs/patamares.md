# Piloto de encostas em Genesis e na biosfera de Marte

**O teste real reprovou o ajuste de terreno após a geração.** O piloto agora recusa o início inteiro quando o desnível medido é excessivo. Recomendo testar esta opção na nuvem antes de integrar. O principal risco é a perda de locais para a ilha. Para levar apenas os acessos sobre `c1e8ef2`, use `git cherry-pick 1cf429a`. O patch foi conferido em índice isolado. Os quatro NBT são idênticos aos de `2ac9732`.

## Por que retirar o evento

No [servidor com 3a5a289](https://github.com/ygabsxw/project-ascension/blob/472b3d5/docs/teste-patamares-resultado.md), escrever blocos pelo evento de carga acionou o Sable, que pediu vizinhos e disparou até 59 chamadas aninhadas. O pior tempo chegou a 35,6 s. A vegetação e as caixas protegidas deixavam colunas intactas junto a aterros altos. Genesis chegou a 90 blocos e 3.027 colunas de 9 ou mais. A biosfera caiu para 13, mas conservou o desenho quadrado. O servidor também encontrou 53 grupos de troncos suspensos nas 16 estruturas.

O commit `19a18ce` retirou o evento, a configuração e a troca para `none`. O piloto mantém a adaptação nativa `beard_thin` de `c1e8ef2`. Os 14 locais restantes voltaram ao controle, inclusive o centro de dados. As pioras anteriores desses locais continuam pendentes. Não há escrita adicional de blocos, aterro próprio nem alteração de seções, luz ou mapas de altura. Estes continuam sob responsabilidade do gerador normal. Mundos já gerados mantêm as mudanças anteriores.

Um patamar dinâmico por coluna exigiria uma integração com a geração que o pack não expõe hoje nos scripts. Escrever na seção do chunk por fora do Sable também exigiria reproduzir a manutenção da luz e dos mapas. Não alterei código Java, o núcleo, os mods, as caixas ou o espaçamento.

## Como funciona o filtro

Em `tools/f19/spacing.py`, depois das exclusões existentes, o Lithostitched 1.8.1 compara o Y da origem com o chão obtido por `getFirstFreeHeight` em `OCEAN_FLOOR_WG`. A origem é projetada sobre `WORLD_SURFACE_WG`, com altura inicial e encaixe em zero. O teste usa a altura do gerador antes da vegetação. Não procura blocos em chunks prontos. Conferi o sentido da subtração no bytecode de `HeightFilterPlacementCondition.test`.

| Local | Sondas incluindo o centro | Posições relativas em blocos, repetidas nas quatro rotações | Queda máxima | Subida máxima |
|---|---:|---|---:|---:|
| Genesis | 13 | (96, 0), (44, ±20) | 10 | 16 |
| Biosfera | 17 | (28, 0), (28, 28), (36, ±20) | 12 | 16 |

As sondas cobrem as pontas das alas e os lados da biosfera, inclusive a transição externa. Os limites são inclusivos. No modelo, liberar 12 de queda na ilha já deixa passar uma rampa de 12% que piora de 8 para 11. O filtro admite terreno mais alto porque o corte e a queda não têm o mesmo efeito na simulação. As sondas não cobrem todas as colunas. Uma depressão estreita entre elas pode passar, como mostra o controle negativo do teste. Uma ala ausente ainda pode provocar uma recusa.

## Custo em locais possíveis

Amostra da seed 19001918 em seis cópias de teste, sem repetir coordenadas por dimensão. Para cada origem de chunk com bioma compatível, exigi todos os pontos disponíveis. As colunas mostram quantas passariam com cada limite de queda, mantendo a subida em 16.

| Local | Origens | 8 | 10 | 12 | 16 | 20 | Perda no piloto |
|---|---:|---:|---:|---:|---:|---:|---:|
| Genesis | 56 | 9 | **10** | 12 | 18 | 18 | 46/56 (82,1%) |
| Biosfera | 661 | 307 | 345 | **381** | 434 | 480 | 280/661 (42,4%) |

**Isto estima a rejeição de terreno.** As origens não foram sorteadas pelo jogo. As cópias cobrem áreas de testes anteriores, próximas entre si. Elas usam os mapas de geração salvos quando disponíveis e, em chunks completos, `MOTION_BLOCKING_NO_LEAVES` e `OCEAN_FLOOR`. Vegetação, água, obras e versões distintas podem enviesar os valores. Não ajustar a raridade a partir desta amostra. A frequência real exige contagem pareada na mesma área e nas mesmas seeds.

## Regressões locais e teste na nuvem

Nos 11 perfis por montagem, só comparamos máximos nos casos aceitos. Foram 16 aceitos de 44, sem piora nesses 16 frente a `7b7886a`. As 28 recusas não contam como paredes resolvidas. A métrica é o maior aumento de desnível entre colunas externas adjacentes, descontado o terreno natural.

| Montagem | Aceitos | Máximo anterior → piloto nos aceitos |
|---|---:|---:|
| Genesis simples | 2/11 | 7 → 6 |
| Genesis com 21 peças | 2/11 | 7 → 6 |
| Biosfera A | 6/11 | 6 → 6 |
| Biosfera B | 6/11 | 6 → 6 |

O percurso nos 14 casos aceitos pelo montador simples chegou a 514/514 alvos, somados os cenários. Na ilha de 21 peças só foram medidas as paredes. Também passaram os 19 casos anteriores e os três auditores, com 211 moldes, 2.017 barris ativos com loot e 201 NBT de cenários. Os 658 registros de espaçamento foram conferidos.

O controle com o script antigo reproduziu oito casos de coluna pulada e uma chamada aninhada simulada por caso. Inclui brotos, capim, arbusto, violeta, tapete de musgo, neve fofa, copa com ar embaixo e uma caixa de mina de Y −45 a 320. A versão atual não instala esse evento. O teste de altura confere todos os limites e duas depressões sintéticas próximas aos pontos críticos do relatório. Não são as grades brutas do mundo.

```sh
python tools/f19/spacing.py
python tests/phase19/encostas.py
node tests/phase19/encostas_evento.js
python tests/phase19/amostra_encostas.py MUNDO_1 MUNDO_2
python tests/phase19/acessos_ilha_mercurio.py
python tests/phase19/acessos.py
python tools/audit_structures.py
python tools/audit_structure_progression.py --check-all
python tools/audit_scenarios.py
```

A amostra local usou, em ordem, os mundos de teste `novo-286f921-20261230-2143`, `novo-c49a99d-20261230-204819`, `srv-antigo-antigo-20261230-163042`, `srv-novo-novo-20261230-173454`, `srv-novo-novo-20261230-174346` e `srv-novo-novo-20261230-174821`. Os testes históricos requerem os commits indicados no Git.

Para a nuvem, substituir a pasta de scripts na cópia descartável para evitar que sobre o arquivo removido. O instrumentador de `472b3d5` procura esse arquivo e não serve sem adaptação. Medir os inícios com `tests/phase19/spacing.py medir` nas mesmas áreas e seeds de controle e piloto. Usar `python tests/phase19/spacing.py comparar SAIDA_PILOTO SAIDA_CONTROLE`. Separar o quadrado contínuo da lista de locais conhecidos. Na seed 19001918, registrar aceitação ou recusa em (2920, −840) e (−840, −776). Para locais novos, gerar os controles nas mesmas posições antes de comparar. Validar também os acessos em uma ilha aceita e o barril do observatório em (280, 152).

Ainda sem medição real nesta revisão de frequência, paredes, acessos, tempo máximo de 50 ms por chunk, pedidos de vizinhos, árvores suspensas, iluminação ou contorno. Conferir de cima se a adaptação nativa ainda marca um quadrado. O critério vale por local coincidente, sem misturar mudanças de variante ou rotação.

## Controle de servidor da seed 19001918

O [item 4 do teste real em 5d9fbe8](https://github.com/ygabsxw/project-ascension/blob/5d9fbe8/docs/teste-acesso-2-resultado.md#4-paredes-externas) é a referência para repetir a medição. O servidor comparou **duas versões anteriores**. Nenhuma das duas continha estes patamares. Em 35 casos coincidentes o máximo subiu em 20, caiu em 11 e empatou em 4. As colunas de 9 ou mais passaram de 1.231 para 1.443 e as de 20 ou mais de 436 para 448. Houve 42 nascimentos em cada rodada.

Na tabela, cada trio mostra o máximo, as colunas de pelo menos 9 e as de pelo menos 20. Das 16 construções do primeiro teste, 13 admitem comparação. Siderúrgica, térmica e acampamento mudaram de início, variante ou rotação. Os sete casos marcados com asterisco no relatório original ficaram fora das comparações.

| Construção | X,Z em c1e8ef2 | 7b7886a | c1e8ef2 |
|---|---|---:|---:|
| `genesis_island_complex` | 2920,-840 | 67/326/215 | 70/300/213 |
| `p19_terra_deep_dish` | 10648,10280 | 33/105/5 | 40/143/54 |
| `p19_helios_wind_ridge` | -1432,-3224 | 41/53/38 | 47/61/23 |
| `mars_biosphere` | -840,-776 | 42/10/8 | 45/13/7 |
| `glacio_cryo_outpost` | 8,344 | 30/181/11 | 33/198/23 |
| `industrial_village` | 456,1032 | 23/21/12 | 26/26/20 |
| `abandoned_data_center` | -1416,232 | 19/55/0 | 22/59/14 |
| `p19_genesis_valley_reserve` | 2088,184 | 31/90/41 | 33/92/22 |
| `p19_small_radio_hut` | 12424,-1704 | 30/15/14 | 33/22/13 |
| `p19_terra_roadside_stop` | 3704,1128 | 26/18/5 | 31/21/7 |
| `p19_industry_recycling_yard` | 6520,-5288 | 23/16/15 | 25/30/10 |
| `terrestrial_launch_center` | -2568,440 | 21/54/18 | 23/54/21 |
| `p19_link_industrial` | 88,-2440 | 22/35/21 | 22/58/21 |

O rebaixo de pelo menos dois blocos perto da obra aumentou na colônia lunar (596 → 897 colunas, até 9 blocos), no extrator de Titã (292 → 680, até 8) e no aeródromo (595 → 688, até 8). Na universidade, a depressão fechada cresceu de 175 para 272, até 9. Nenhum desses quatro recebeu intervenção aqui.

## Dez pontos que faltaram na nuvem

Em `c1e8ef2`, o medidor alcançou 495/503 portas, 178/179 baús e 513/514 barris. A mina, o veículo de Mercúrio, a fábrica e os outros quatro locais da primeira parte passaram no servidor. Os oito rolos e o baú da ilha já falhavam em `7b7886a`. Os resultados abaixo vêm dos **moldes isolados em terreno plano**, antes e depois deste complemento.

| Molde e posição local | Diagnóstico e correção | Acesso local |
|---|---|---:|
| `genesis_ops_hub` (17,3,30–32) | Três rolos abertos a três blocos do piso. O vão já permitia passar, mas não havia onde ficar a até uma célula dos rolos. Duas escadas laterais presas aos pilares e um degrau central do lado interno. | 47/50 → 50/50 |
| `genesis_wing_maintenance` (11,6,13–17) | Cinco rolos quatro blocos acima do piso. Uma passarela de aço com escada e apoios nas pontas deixa três colunas centrais livres por baixo. | 13/18 → 18/18 |
| `genesis_wing_herbivore` (23,9,17) | Entre a escada e a frente do baú havia tapete de musgo nos pés e placa na cabeça em (24,9–10,17). Retirei o tapete e subi a placa um bloco no mesmo suporte, preservando o texto. | 2/2 → 2/2 no modelo simples |
| `mercury_solar_observatory_f19a` (20,1,31) | Duas paredes e duas estantes com barris fechavam o canto. Só havia ar em cima, condição para o delta substituir o barril por magma. O barril passou para (23,1,31), na ponta da fileira com ar lateral. Tijolos do Nether cobrem o antigo ponto. | 22/23 → 23/23 |

A simulação inicial de `3a5a289` só contava portas com `half=lower`. A garagem usa `part=top` sem `half`. O teste atualizado segue o critério do medidor de excluir só `half=upper`. A torre é o único caso cuja falha não se reproduziu no modelo simples. Tratar as duas células ocupadas como sólidas reproduziu a perda do baú. Há agora dois blocos de ar explícito, mas a contribuição exata da colisão, da vegetação ou do mundo real permanece sem confirmação.

No observatório, o único alvo sem rota no molde antigo, mesmo sem magma, coincide com o barril perdido em (270,104,135). O teste inclui a camada y=1 no cálculo de fontes do delta. Nem a nova posição nem o preenchimento da antiga são candidatos à troca. O barril conserva a tabela `ascension:barrels/space_deep`. O ensaio planetário com delta encontrou rotas para os 19 recipientes das duas variantes. Ele começa acima do piso, por isso conferi y=1 separadamente. Não há regra global de lava. Os quatro moldes conservam dimensões, posições ocupadas e todas as tags, com deslocamento só da placa e do barril. Repetir a medição na ilha (2920,−840) e no observatório (280,152), registrando os blocos da escada e do desembarque caso a torre ainda falhe.

## Histórico

A [simulação do evento removido](https://github.com/ygabsxw/project-ascension/blob/2ac9732/docs/patamares.md) omitia efeitos reproduzidos no servidor. Seus 286 pares não validam a geração real. O teste de servidor de `472b3d5` usou `3a5a289`, sem os acessos de `2ac9732`.
