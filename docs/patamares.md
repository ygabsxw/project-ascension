# Patamares externos em 16 construções

**O maior paredão adicional caiu em todos os 286 pares simulados.** O pior passou de 59 blocos na 0.9.1 e 62 na revisão de acesso para 8 com os patamares. Os 7.898 alvos contados ao longo dos ensaios ficaram acessíveis. Falta medir no mundo e verificar o custo de geração.

## Como ler a tabela

Cada par usa a mesma montagem e o mesmo relevo nas três comparações. As alturas são máximos do desnível adicional entre colunas vizinhas fora das caixas, descontada a diferença natural, até 16 blocos de distância. A coluna **Base** usa `7b7886a`, **Acesso** usa `c1e8ef2` e **Nova** usa os patamares. Os números da nuvem para outros terrenos estão [no relatório anterior](acesso-retorno.md).

**Alvos** soma os resultados de proximidade a pé a portas, baús e barris, com onze repetições por montagem. A **planta** é o máximo de colunas ocupadas pelo molde, incluído o ar explícito. Não mudou. As três últimas colunas medem a pegada adicional em colunas externas à planta cuja altura mudou. Cada máximo pode vir de um relevo diferente. A linha `ilha21` é uma montagem adicional da ilha com 21 peças.

| Local | Pares | Base | Acesso | Nova | Alvos (100%) | Planta | Entorno base | Entorno acesso | Entorno novo |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `genesis_island_complex` | 11 | 57 | 60 | 7 | 517 | 3655 | 1904 | 1934 | 6066 |
| `ilha21` | 11 | 59 | 62 | 8 | 1364 | 16441 | 6328 | 5367 | 15942 |
| `p19_helios_wind_ridge` | 11 | 25 | 31 | 4 | 121 | 2726 | 1431 | 1678 | 4232 |
| `mars_biosphere` | 22 | 29 | 31 | 4 | 737 | 2877 | 1973 | 1973 | 4038 |
| `p19_terra_deep_dish` | 11 | 25 | 31 | 4 | 143 | 2424 | 1257 | 1953 | 4137 |
| `glacio_cryo_outpost` | 22 | 29 | 31 | 3 | 275 | 2725 | 2318 | 2316 | 3972 |
| `p19_genesis_valley_reserve` | 11 | 31 | 31 | 6 | 231 | 8572 | 3772 | 4156 | 9128 |
| `p19_small_radio_hut` | 33 | 8 | 11 | 2 | 99 | 264 | 495 | 401 | 1707 |
| `p19_city_steel_mill` | 11 | 31 | 31 | 5 | 132 | 5930 | 2066 | 3081 | 5529 |
| `p19_terra_roadside_stop` | 11 | 27 | 31 | 3 | 132 | 2863 | 1456 | 1680 | 4153 |
| `p19_helios_thermal_plant` | 11 | 31 | 33 | 6 | 88 | 7665 | 2427 | 2851 | 6641 |
| `industrial_village` | 33 | 26 | 29 | 3 | 1991 | 2695 | 1116 | 1111 | 3852 |
| `p19_industry_recycling_yard` | 11 | 26 | 30 | 3 | 187 | 2421 | 1537 | 1514 | 3961 |
| `terrestrial_launch_center` | 22 | 30 | 31 | 4 | 440 | 3551 | 1276 | 1285 | 4231 |
| `abandoned_data_center` | 33 | 26 | 29 | 3 | 1375 | 2695 | 1116 | 1111 | 3852 |
| `p19_link_industrial` | 11 | 31 | 36 | 5 | 44 | 3675 | 1436 | 1831 | 5736 |
| `p19_survey_camp` | 11 | 10 | 14 | 2 | 22 | 418 | 705 | 617 | 2014 |

## O que muda no terreno

- O protótipo da ilha reduziu o máximo de 57 para 7 na montagem simples e de 59 para 8 na maior. A última escada precisou de apoio até a primeira coluna natural. A verificação final posiciona a âncora `ascension:centro` no canto do chunk. A expansão cobre os outros 15 locais com pelo menos 20 blocos na amostra histórica, sem a mina.
- De `tools/structures_p12/talude.py` em `origin/dev3/cidades`, aproveitei o perfil irregular a partir das colunas ocupadas e o cuidado com a vizinhança. As peças extras dos bairros só cortam até 24 blocos acima da cota. Aqui também há vales sob o piso e peças no limite do raio do jigsaw. Acrescentar encaixes poderia disputar espaço com as alas.
- O gerador conserva tamanho, altura inicial, pools, espaçamento, biomas e condições de geração. Desliga `beard_thin` nos 16 registros e extrai 47 plantas. No primeiro carregamento de um chunk novo, `09_ascension_patamares.js` procura referências locais e nos oito vizinhos disponíveis. Só escreve no chunk atual. Não pede chunks, não espera carregamento e não tenta de novo se a origem faltar.
- O contorno segue a planta girada, com quinas arredondadas e transição ondulada de até 16 blocos. Nos eixos do núcleo, escadas de mão apoiam subidas de 2 a 10 blocos dentro do mesmo chunk. O solo conserva o bloco de superfície elegível sobre pedra da dimensão, inclusive areia marciana e permafrost em Glacio. As outras caixas referenciadas na faixa vertical de intervenção ficam protegidas. Líquidos, blocos com entidade e materiais fora da lista interrompem a coluna. Em cortes, o novo piso precisa de apoio imediato.
- No centro de dados A, um barril e sua caixa de papelão ficaram presos entre estante e paredes mesmo no plano, com 47 de 48 alvos alcançados. O gerador desloca a pilha de (19, 6, 31) para (18, 6, 33). A regeneração isolada reproduziu o molde. Tamanho, conjunto de posições, estados e tags completos conferidos contra `c1e8ef2`. Os demais NBT permanecem iguais.

## Custo e limites

O sorteio não ganhou área de exclusão. **O terreno efetivamente alterado aumentou em 260 de 286 pares** frente à base. No pico da ilha grande, 15.942 colunas mudaram de nível, com 541.221 blocos de diferença acumulada de altura. Essa soma não mede chamadas de escrita nem tempo de CPU. No plano, o ajuste do solo foi zero.

A queda ficou distribuída entre mais degraus. O total de arestas com aumento de pelo menos três blocos passou de 26.347 na base e 23.506 em Acesso para 80.831. Houve aumento frente à base em 38 pares. O máximo menor não garante que todas as faces sejam caminháveis. O acesso exige pelo menos uma rota para cada alvo.

A simulação usa os moldes e as funções JavaScript de perfil e trilhas em terreno seco e contínuo. Testa plano, rampas de 12% e 65% nas quatro direções, ondulação e pico radial. Usa as primeiras opções dos encaixes secundários e uma montagem adicional da ilha com semente 1 do montador local. Não cobre todas as posições, rotações, combinações, cavernas, terreno residual dentro do molde, árvores, líquidos, minérios, vizinhos ou a ordem real de carregamento. O percurso não abre inventários. O teste do evento usa objetos simulados.

**Pendente na nuvem** em mundo novo com os scripts da branch e as mesmas seeds de controle, comparar locais e variantes coincidentes, medir frequência, outras construções, custo por chunk, iluminação, cortes, acessos e trechos nas divisas. Conferir o log por `ascension_patamares` e inspecionar do alto se surge anel quadrado. A presença de materiais protegidos ou a ausência de referências pode deixar colunas sem ajuste. Não houve servidor, cliente, Actions ou medição visual nesta etapa.

## Reprodução local

Na raiz, com Python, NumPy, Node e as duas revisões locais. Depois de regenerar moldes e registros, use `python tools/f19/patamares.py --write` para atualizar as plantas. Sem a opção de escrita, o comando só confere.

```sh
python tools/f19/patamares.py
python tools/f19/spacing.py
node tests/phase19/patamares_evento.js
python tests/phase19/patamares.py
python tests/phase19/acessos.py
python tools/audit_structures.py
python tools/audit_structure_progression.py --check-all
python tools/audit_scenarios.py
```

Passaram a conferência dos 658 registros, o teste simulado de evento, os 286 pares, os 19 casos anteriores e os três auditores. Foram 211 moldes no primeiro, 2.017/2.017 barris ativos com loot e registro validado no segundo e 201 NBT distintos no terceiro.
