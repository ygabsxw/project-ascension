# Usina nuclear: ajuste ao terreno (piloto para aprovação)

Só a usina nuclear recebeu o ajuste. O estilo da variante A precisa ser aprovado antes de ir para outras construções. A primeira rodada em servidor está registrada abaixo.

## O que mudou

- `terrain_adaptation` saiu de `beard_thin` para `none`. O beard aplaina o terreno no retângulo da caixa. A altura de início passou de -3 para -10, por causa das oito camadas de fundação.
- A variante A é o mesmo desenho de antes, [repartido em 22 peças](../tools/structures_p12/usina_terreno.py). A contenção é a raiz. Ruas e trilhas são `terrain_matching`. Torres, turbina, captação, controle, diesel, tanques, administração, guarita, estacionamento e descontaminação ganham a altura do terreno no ponto de ligação. Combustível acompanha a contenção e a subestação acompanha a turbina, por causa dos tubos e da fiação.
- Fora dos prédios a peça não coloca nem apaga blocos. Cada prédio tem piso de borda irregular, fundação própria e talude.
- A cerca externa saiu. Ficaram o portão e trechos soltos na subestação. O canal virou uma bacia fechada com comportas. As pontas das ruas se desfazem em cascalho e terra.
- Ônibus e caminhão saíram da rua para pátios, para o relevo não os entortar.
- A variante B divide a mesma configuração. Recebeu o mínimo para não piorar sem o beard: peça única com fundação, rio fechado e cerca aberta. Ela ainda não está no estilo novo.

Os 19 baús e 2 barris com loot das duas variantes, com as mesmas tabelas, as portas, as placas, os estandartes e as carcaças de turbina foram preservados, com contagem comparada ao modelo anterior. O encaixe de centro segue na mesma coluna. A geração falha se o recorte perder um baú ou uma porta. O desenho inicial preservou a distribuição. A revisão de terreno abaixo ajusta o espaçamento e a separação da usina.

## Medidas da prévia (simulação)

| Medida | Plano antes → depois | Inclinado antes → depois |
|---|---|---|
| Maior degrau visível no chão | 1 → 1 | 2 → 5 |
| Terreno natural removido (blocos) | 33.854 → 81 | 75.179 → 2.512 |
| Portas com menos de dois lados livres, de 28 | 2 → 1 | 2 → 1 |
| Terreno acima do piso, no lado alto | | até 10 no depois |

O relevo é sintético e o `beard_thin` do "antes" é uma aproximação. O inclinado sobe cerca de 20 blocos de um lado ao outro. Nele, o lado alto dos prédios grandes fica encostado ou enterrado no morro. Tubos entre peças de alturas diferentes ficam desencontrados, como se tivessem rompido.

```console
python tools/generate_structures.py --only abandoned_nuclear_plant
python tools/previa_terreno.py
python tools/audit_scenarios.py
python tools/audit_structures.py
```

As imagens vão para `project-ascension-temporario/imagens`, fora do repositório.

## Seleção do terreno e conflitos de geração em 31/12

A [rodada parcial da nuvem](teste-geracao-resultado.md) é anterior a estes filtros. Na seed 19001918, as três usinas A medidas caíram em água ou terreno acidentado. Com desníveis de 19, 34 e 55, ficaram 138 a 269 colunas soterradas, 8 ou 9 de 10 baús acessíveis e 24 a 28 de 28 portas acessíveis. O maior degrau entre peças foi 41. Nenhuma das três alterou o terreno externo segundo a métrica da rodada. As outras quatro usinas eram B. O resultado real depois da mudança ainda depende da nuvem.

### Como a usina escolhe o lugar

As duas variantes compartilham o conjunto. O [gerador de espaçamento](../tools/f19/spacing.py) usa o Lithostitched 1.8.1 já instalado. O ponto avaliado é o centro da peça inicial. Pelo código de `JigsawPlacement.addPieces` e `DelegatingStructure.isValid`, seu Y é a superfície menos 10, pois o encaixe fica na camada zero. `HeightFilterPlacementCondition.test` subtrai a altura consultada do Y desse ponto no modo `heightmap_relative`.

- No centro, `WORLD_SURFACE_WG` e `OCEAN_FLOOR_WG` precisam coincidir. A primeira posição livre acima do piso precisa estar no nível 63 ou acima dele.
- A grade de 9 × 9 pontos, a cada 16 blocos até ±64, exige piso seco pelo nível do mar e diferença de até 6 para o centro. A faixa relativa vai de −16 a −4, portanto a amplitude máxima entre amostras é 12. A busca para no primeiro ponto inválido.
- A grade não enxerga cada coluna. Lagos acima do nível do mar fora do centro, valas estreitas e as pontas que passam da malha podem escapar. O classificador da nuvem usa outra malha, de 8 em 8, sobre a caixa completa. Ele reprova usina em água ou relevo acidentado. Medir também o custo das consultas de altura antes de adotar.

**Raridade provisória.** O espaçamento efetivo passou de 79 para 46 chunks e a separação de 35 para 20. Sal 120201, exclusão de vilas de cinco chunks, biomas e pesos A/B de 3/2 foram mantidos. A hipótese inicial é que um terço dos locais passe. Por área grande, há 2,95 vezes mais candidatos, o que daria 98,3% da frequência anterior nessa hipótese. A retenção real é desconhecida.

| Seed, grade de 800 × 800 chunks | Sorteios antes → agora | Após excluir vilas, antes → agora |
|---|---:|---:|
| 19001918 | 103 → 306 | 97 → 272 |
| 20261230 | 101 → 304 | 92 → 268 |

Contagem determinística do sorteio linear no [teste offline](../tests/geracao/teste_exclusao.py), antes de bioma, vizinhos e relevo. Nestas duas grades, manter 189 de 540 candidatos equivale a 35%. Com retenção de 25%, 35% e 50%, a frequência projetada é 71%, 100% e 143% da antiga. Comparar inícios efetivos A+B por área na nuvem. Para recalibrar, multiplicar 46 pela raiz quadrada da razão entre frequência observada e desejada. Aumentar candidatos também pode reservar espaço para uma usina que acabará recusada por relevo.

### Por que o aviário perdeu portas e um baú

O aprendizado de `spacing.py` só incluía conjuntos com pelo menos 2% de cruzamentos na amostra. Nas listas antigas do Overworld antes do ajuste, houve 0/66 para covis e 0/21 para cemitérios. O Ice and Fire CE 2.2.4 anuncia o covil como uma caixa de um bloco em `DragonRoostStructure.findGenerationPoint`. O método `DragonRoostPiece.postProcess` usa raio inicial de 12 a 19 e chega a 32 na decoração. Aprender apenas pela caixa inicial subestima a área. Na seed 19001918 o aviário foi sorteado no chunk (201, 0), o covil e o cemitério no (200, 1). Os dois estavam fora das regras antigas.

A lista complementar protege contra **38 IDs** em conjuntos completos, incluindo os três covis, cemitério, templos, minas, pirâmide, navios e vulcão. No aviário, os raios para covil e cemitério são cinco e quatro chunks. A regra preserva o veto ao covil de gelo no End por bioma, pois o wrapper muda a classe vista por `StructureManagerMixin`. A caverna de gelo continua intacta. As galerias usam o alcance observado por altura. Uma proteção horizontal uniforme retirava 16 de 35 minas da amostra. Com a altura, retira sete.

### Projeção geométrica, sem gerar mundo

Reaplicação dos raios aos inícios já salvos em `espaco-depois`, 58.271 chunks por seed (19001918 e 20261230). Para a vizinhança, a lista foi complementada pela grade das nossas estruturas. Os pares 3D usam só as caixas da lista. O teste congela as posições antigas, sem reproduzir a leitura de bioma, a ordem de geração, as novas posições da usina ou a substituição de variantes.

| Recorte | Antes | Com veto projetado | Variação |
|---|---:|---:|---:|
| Pares 3D com os 38 IDs | 15 | 0 | −15 pares |
| Todos os inícios externos, inclusive vanilla | 3.864 | 3.815 | −1,3% |
| Só os 38 IDs | 398 | 349 | −12,3% |
| Ice and Fire | 258 | 236 | −8,5% |
| Covis | 66 | 59 | −10,6% |
| Cemitérios | 22 | 22 | 0% |
| Minas do conjunto terrestre do Repurposed Structures | 35 | 28 | −20% |

Essas amostras diferem dos 20/68 casos da nuvem. Não projetar zero cruzamentos no pack inteiro. O veto usa uma aproximação por distância e bioma. Estruturas ausentes das regras, decoração fora das caixas e alcances maiores que os observados ainda podem cruzar. A queda nas minas merece confirmação em área maior.

### Verificação e próxima rodada

```console
python tests/geracao/teste_exclusao.py
python tests/geracao/teste_exclusao.py --amostra CAMINHO/espaco-depois
python tools/f19/spacing.py
python tools/audit_progression.py
```

A segunda linha é opcional e usa os registros antigos de `tests/phase19/spacing.py`. Os testes locais de cenários, estruturas e progressão passaram com 185 NBT distintos, 195 templates e 1.336 missões. A conferência de espaçamento validou 654 registros. Seis casos sintéticos verificaram os filtros de altura. Dez casos sintéticos verificaram o veredito do relatório, incluindo as trocas do Lootr. O catálogo da fase 19 passou com 218 fichas e 728 registros globais. O medidor Java atualizado ainda não foi compilado nem executado.

Na nuvem, em cópia descartável, rodar primeiro a regressão dirigida. A seed 19001918 prioriza o aviário afetado dentro de sua variante.

```console
python3 tests/geracao/teste_geracao.py --eula --seed 19001918 --quadrado 400 --so ascension:abandoned_nuclear_plant,ascension:genesis_aviary_dome --minutos 45
```

O campo `aviario` de `resultados.jsonl` guarda os blocos nas seis posições de porta e no baú do relatório original. O teste verifica os sete IDs e aceita a substituição do baú pelo Lootr. Contagem total de baús pode mascarar troca de origem. Se o caso faltar, a regressão desse ponto é inconclusiva. A medição agora lista interseções 3D por peça e reprova cruzamentos com os 38 IDs. Repetir com 20261230 e comparar o total de usinas em `catalogo.json` antes do limite por relevo. Para a frequência dos demais mods, repetir a medição de `tests/phase19/spacing.py` na mesma área com todos os conjuntos. O catálogo do teste dirigido só sorteia os nossos.

## Para valer em um servidor

Ainda depende de aprovação visual e da nova rodada. Com backup e servidor parado, sincronizar a árvore gerada de `pack/kubejs/data/ascension/` da revisão aprovada, inclusive NBT e pools do piloto, `worldgen/structure`, `worldgen/structure_set`, `worldgen/density_function/espaco`, `lithostitched/worldgen_modifier` e as tags de estruturas e biomas. Não misturar grupos de revisões diferentes. O cliente multiplayer não precisa trocar arquivos para essa mudança de geração. Chunks já salvos não são reparados. Na divisa, inícios salvos podem continuar no lado novo e a distribuição nova não garante afastamento de uma construção antiga.
