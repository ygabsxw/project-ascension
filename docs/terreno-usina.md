# Usina nuclear: ajuste ao terreno (piloto para aprovação)

Só a usina nuclear recebeu o ajuste. Cauê aprovou o visual da A em 31/12 às 07h33. A aplicação em outras construções aguarda a validação na nuvem e um novo pedido. A primeira rodada em servidor está registrada abaixo.

## Terceira rodada · candidata para a nuvem

Em `663e67d` o filtro de 81 pontos exigia amplitude de até 12 blocos em 128 × 128. A rodada em `ae6dfd4:docs/teste-geracao-resultado-2.md` encontrou medianas de 49 e 51 e nenhum início nas duas áreas. O locate mais lento levou 104 s. Em `f2659a1` eram 15 inícios e máximo de 0,6 s. Estes números são históricos.

### Seleção e encaixe

- [spacing.py](../tools/f19/spacing.py) restabelece 79/35 chunks, sal 120201, exclusão de vilas de cinco chunks, pesos 3/2 e os mesmos biomas. A profundidade máxima no centro é dois. Quatro colunas cardeais a 24 blocos recusam diferença maior que 32 em relação à superfície central. Uma enseada lateral ou um penhasco entre sondas ainda podem passar.
- O [gerador](../tools/structures_p12/usina_terreno.py) mantém a contenção rígida e usa as faixas de terreno para dar alturas locais aos grupos. A passa de 22 para 23 peças, separando a subestação da turbina. B passa de uma para 16, com três compartimentos no canal e um patamar entre as bombas e o núcleo. O ônibus que cruzava uma divisa se desloca seis blocos. Não há aplainamento global. Patamares, escadas embutidas, taludes de um bloco por passo e arrimos acompanham os recortes. Ainda podem aparecer desníveis ou tubulações interrompidas em encostas fortes.
- A fundação ganhou 12 blocos de estacas e cortina sob a base antiga. Piso local em 22, encaixe central em 12 e início em −22 preservam a referência de superfície menos dez no filtro. A caixa continua no raio de 64 blocos em torno do encaixe. A altura real depende do centro da caixa inicial, que mudou na B.
- Só a usina usava essa grade relativa. Em `tools/f19/catalog.py` o observatório do Aether e os dois postos do End usam cinco mínimos absolutos para evitar o vazio. Nenhuma dessas regras foi alterada.

### Acesso e soterramento

O 46/47 da prévia contava até decoração. Era o barril sem loot em (48, +5, 101), bloqueado por caixas na administração A. O baú de loot que a simulação perde ao tratar a passarela fina como ar é o da ponte polar em (49, +18, 44) na A e (30, +16, 32) na B. As coordenadas usam o desenho original e Y relativo ao piso. O diagnóstico final da primeira rodada (`aabec42:docs/teste-geracao-resultado.md`, linhas 29–46) confirmou o baú da A em (9, 28, 10) no NBT antigo da contenção. A passarela explicava cinco dos nove casos. Nos dois inclinados com bloqueio real, a descontaminação estava quatro blocos acima ou cinco abaixo da porta sul. Em (−15768, −1000), dez dos vinte alvos eram fósseis. As 242, 249 e 94 colunas brutas dos três casos incluíam apenas 0, 7 e 5 de terreno sobre piso próprio, respectivamente.

Na revisão `f7ec616`, a ligação da descontaminação com a rua usa x=54, alinhada à porta. As escadas ocupam as duas faces da junta em z=70 e 71. Simulei também, nos NBT publicados da A, um degrau a partir de z=71 com as diferenças +4, −5, −14 e +6 observadas na nuvem. Todos os quatro casos alcançaram 10/10 recipientes e 28/28 portas. É uma reprodução da diferença de altura, sem recriar o terreno ou a decoração das seeds.

O Create Deco 2.2.0 define o topo do `CatwalkBlock` de 14/16 a 16/16. A forma tem altura 2/16 e tamanho médio 0,708, abaixo de 0,729 de `BlockStateBase.calculateSolid`. O medidor antigo dependia de `blocksMotion()`. Agora confere a colisão no topo e aceita escadas de mão. A B também tinha a casa diesel fechada em (15, +1, 59) e a tenda bloqueava a porta (78, +1, 50). Os dois vãos foram liberados.

O [medidor](../tests/geracao/Medicao.java) parte do NBT girado para identificar recipientes e portas próprios, inclusive trocas do Lootr. Registra peça, posição local e coordenada mundial de cada falha. Mede colunas brutas sobre piso escrito, base sem terreno e colunas com material natural novo. Só desconta o mesmo bloco na mesma coordenada. Terra nova numa coluna que já tinha um canteiro continua contando. O limite permanece 20.

### Cálculos locais, sem servidor

| Conferência | A | B |
|---|---:|---:|
| Colunas naturais do desenho antes e depois, pelas tags vanilla mais pedra e cascalho | 92 | 112 |
| Colunas de piso avaliáveis com cobertura explícita até o topo do NBT | 5.284 | 6.805 |
| Recipientes de loot a pé por cenário | 10/10 | 11/11 |
| Portas a pé por cenário | 28/28 | 31/31 |
| Cotas de piso na encosta diagonal de 48 blocos | 11 | 8 |

Comparação dos NBT com `663e67d`, sem diferença nas tabelas e posições dos 21 recipientes nem nas 118 metades de portas. A simulação local leu os encaixes e estimou o caminho desde a borda com o algoritmo da prévia. Foram sete relevos por variante, plano, rampa de cerca de oito blocos, quatro direções de subida de cerca de 48 a 50 e a encosta diagonal. O modelo simplifica colisões, não tem decoração posterior nem outras estruturas. As colunas avaliadas escrevem inclusive o ar até o topo, portanto o relevo simulado não acrescenta soterramento nelas. Nenhuma peça rígida escreve na última coluna externa. Os limites reais de 5% exigem comparar o mundo com o ruído natural.

O sorteio linear deixa 97 e 92 candidatos além da exclusão de vilas, antes de biomas e relevo, nos mesmos quadrados que davam 272 e 268 com o passo 46. A frequência final e os tempos de busca não podem ser inferidos dessa conta.

### Mesmos casos, antes de mudar os prédios

Leitura de `aabec42:docs/teste-geracao-resultado.md`, seed 19001918. As duas colunas de acesso usam os mesmos prédios antigos. A penúltima coluna é a classificação manual do relatório para material do terreno sobre piso próprio. O novo Java ainda precisa ser executado.

| x, z | Baús no teste antigo | Baús no diagnóstico corrigido | Soterradas antigas | Terreno sobre piso | Contorno acima de 2 |
|---|---:|---:|---:|---:|---:|
| 2840, −9528 | 9/10 | 9/10 | 242 | 0 | 2,6% |
| −8664, −11096 | 9/10 | 9/10 | 249 | 7 | 3,8% |
| −15768, −1000 | 9/20 | 10/10 | 94 | 5 | 8,9% |

A correção de medida sozinha deixaria os dois primeiros casos com a contenção inacessível e o terceiro com 45/506 degraus no contorno. Na borda leste do desenho (x=125), os NBT antigos escreviam 35 colunas da turbina, 36 da subestação, 24 dos tanques e 17 do diesel. O recorte novo deixa essas 112 colunas livres. Isso não permite prever o percentual no mundo.

Conferi as 59 portas inferiores no eixo de abertura, até três passos de cada lado. Sete chegam perto de uma junta. As outras 52 têm os três passos dentro da própria peça em ambas as direções.

| Variante e porta em x, z do desenho | Vizinho e ligação |
|---|---|
| A, contenção (54, 69) | Escadas em ambas as faces da descontaminação, z=70 e 71. |
| A, guarita (18, 97) e controle (83 e 84, 81) | Entrada e rua leste seguem o terreno. Nenhum prédio rígido começa na soleira. |
| B, núcleo (34, 53) | Corredor em z=54 e 55 até as escadas para a turbina em x=73. |
| B, bombas (54 e 55, 19) | Trilha norte e patamar preso diretamente às bombas, com escadas em x=56 até o núcleo. |

As escadas de junta têm 23 blocos verticais. Na B, simular +4 e −5 entre bombas e núcleo e depois entre núcleo e turbina deu 42/42 alvos em cada um dos quatro cenários. As simulações não cobrem qualquer abismo ou decoração posterior. A B continua no pool com peso 2/5. Seu maior corte histórico foi de 122.033 blocos em (−8792, 3144).

Os 19 baús e dois barris com loot nos NBT da usina usam tabelas `ascension:chests/p12_nuclear_*`. O teste identifica cada alvo por peça e posição, preservando a conferência mesmo quando o Lootr substitui um recipiente. A rodada `--usinas` compara as duas métricas nos mesmos chunks. Também sonda em série as quatro coordenadas acima, fora da frequência. Se o novo filtro recusar uma delas, o relatório registra ausência de comparação.

### Marcador marítimo, sem mudança no pack

Na seed 19001918, (−10184, 216) é o centro do chunk (−637, 13). Recalcular `random_spread` linear com passo 38, separação 19 e sal 2010458391 pelo algoritmo de `tests/geracao/teste_exclusao.py:candidato` produz exatamente esse chunk. O conjunto não tem exclusão de vila. As três variantes têm encaixe `ascension:centro` em (9,7,9), (7,17,7) e (8,14,10). O marcador aceita quatro biomas de oceano e tem veto de vizinhos por densidade e bioma. Há um candidato de quebra-gelo em (−638, 17), dentro dos quatro chunks de veto, mas ele exige oceano congelado ou praia de neve. O sorteio desse vizinho não prova o veto.

Em `aabec42:tests/geracao/Medicao.java`, o catálogo paraleliza `createStructures` em ProtoChunks com `createForFlat` restrito aos conjuntos Ascension. A geração real usa o estado completo. O relatório confirma variação de 1111 para 1099 inícios com a mesma seed. O chunk salvo não tem início, portanto o sumiço antecede a colocação dos blocos. A causa exata fica aberta. Para isolá-la, comparar no mesmo chunk as duas sondagens em série, com os conjuntos restritos e completos, registrar bioma e vetos e comparar com a passada paralela. Nenhum arquivo do marcador foi alterado.

### Reprodução

Em ambiente de desenvolvimento com Pillow, `python tools/previa_terreno.py --encosta` gera as duas vistas simuladas. Para os testes leves, use `python tests/geracao/teste_exclusao.py` e `python tests/geracao/teste_criterios_usina.py`.

Na nuvem, seguindo [o procedimento do teste](teste-geracao.md), rodar em ambiente descartável com Java 21 e Python 3.11 ou superior.

```console
python3 tests/geracao/teste_geracao.py --eula --usinas --minutos 60 --por-relevo-prioridade 10
```

Aprovar só com pelo menos dez inícios somados nas duas áreas, os seis tempos abaixo de cinco segundos, acessos e integridade completos, até 20 colunas novas, fora e contorno até 5% e regressão do aviário em (3224, 8) preservada. A aprovação visual da A não substitui o teste de geração. Não migrar chunks antigos.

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

## Para valer em um servidor

Ainda depende da nova rodada. Com backup e servidor parado, sincronizar a árvore gerada de `pack/kubejs/data/ascension/` da revisão aprovada, inclusive NBT e pools do piloto, `worldgen/structure`, `worldgen/structure_set`, `worldgen/density_function/espaco`, `lithostitched/worldgen_modifier` e as tags de estruturas e biomas. Não misturar grupos de revisões diferentes. O cliente multiplayer não precisa trocar arquivos para essa mudança de geração. Chunks já salvos não são reparados. Na divisa, inícios salvos podem continuar no lado novo e a distribuição nova não garante afastamento de uma construção antiga.
