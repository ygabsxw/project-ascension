# Sete bairros — validação de 31/12/2026

O piloto do subúrbio está em `c7868e3`. As seis cidades seguintes estão em `dev3/cidades`. As missões, os IDs e a âncora `ascension:centro` foram preservados. A metrópole e a galeria do laboratório não fazem parte das seis. A grade de sorteio do laboratório mudou para compensar as exclusões.

## Montagem e acesso

Cada cidade nova monta 11 peças. Uma avenida escolhe a variante do centro e serve seis lotes. Uma travessa serve mais dois, com sorteio no último. As ruas seguem a altura de cada coluna. Os edifícios ficam na altura de sua entrada, e as ligações por porta ficam na mesma peça. As três cidades da fase 12 mantêm a escolha entre duas histórias com pesos 3 e 2. Nas três vilas da fase 19, a ficha natural é a avenida. Os anexos usam as tabelas simples de despensa da respectiva fase. Os baús especiais permanecem no centro.

| Bairro | Partes em cotas próprias | Portas | Baús | Barris com tabela |
|---|---|---:|---:|---:|
| Hospital | Ambulâncias, farmácia, clínica e acampamento ao redor da torre ou da triagem | 33–43 | 9 | 4–5 |
| Shopping | Galeria ou cinema, feira, alimentação, estacionamento e doca | 9–10 | 5–7 | 6 |
| Estação | Plataformas e túneis unidos, largo com banca, táxi, bicicletário e manutenção | 20–41 | 4–5 | 5 |
| Quartel | Garagem e comando juntos, torre, heliponto e treino separados | 11 | 2 | 1 |
| Esportes | Arquibancada, quadra com placar, piscina e área de exercício | 6 | 2 | 2 |
| Mangue | Posto e escola ligados no núcleo, alojamento, pesca e mirante sobre estacas | 9 | 2 | 2 |

`python tests/geracao/teste_cidades.py` percorre os NBT publicados no plano, na inclinação e no relevo acidentado do piloto. Foram 54 montagens das seis cidades, cobrindo as combinações de variantes e lotes, sem esgotar todas as rotações. Em cada caso foram conferidos o caminho saindo da rua, as entradas dos lotes, as portas inferiores, a aproximação aos recipientes e o espaço para abrir a tampa dos baús. O teste roda primeiro sem chão externo e depois com terreno nas células que as peças não substituem. A segunda passagem revelou a falta de uma passarela seca até a cabine oeste na estação B, já corrigida. Nenhuma célula escrita diretamente fora das caixas. O teste usa uma aproximação dos blocos com colisão e não simula água corrente, árvores, entidades ou outras estruturas do mundo. O mangue plano tem água ilustrativa na prévia.

Para reproduzir as 12 imagens, use o mesmo comando com `--previas` e Pillow, com saída em `project-ascension-temporario/imagens` no PC de trabalho. Para o piloto use `python tests/geracao/teste_suburbio.py`.

## Reteste do subúrbio

**Para reteste, sem aprovação em jogo.** A base de comparação é `6d82e8d`. O relatório final `01c3322` reprovou o piloto `c7868e3`. Foram importados do relatório os três arquivos alterados de `tests/geracao`, sem alterar os limites da usina. O veredito específico do bairro é separado porque a saída automática de `--par` aprovou até o piloto com falhas.

### Frequência e vizinhança

`python tests/geracao/sorteio_bairro.py` reproduz os 30 pivôs antigos e os 16 do piloto com o sorteio linear e o quadrado de exclusão do Minecraft. A compensação pelo ganho de prioridade na estimativa anterior não se confirmou. Voltamos ao mesmo salt 120102 e à grade efetiva 48/20. Sobre os 30 pivôs, a exclusão quadrada de oito deixa apenas 15 + 8. Com sete e uma segunda verificação de distância radial maior que oito, ficam 17 + 10. Os quatro recuperados têm deslocamentos absolutos em chunks (6,8), (2,8), (5,8) e (8,1). A margem até a meta de 24 é de três bairros. Se a recusa de paredões custar um em 16, a expectativa cai de 27 para 25,31. A hipótese vem de um caso conhecido, sem amostra independente.

O cálculo não refaz o bioma, as cessões ou as alturas dos novos locais. O filtro anterior recusaria pelo menos o par de cotas publicado em (3776, 1088). Como os pivôs mudaram, não se pode usar a ausência desse bairro na próxima rodada para provar o filtro. O teste sintético lê os filtros publicados e cobre os dois sentidos, as quatro rotações e picos isolados.

`python tests/geracao/frequencia_cidades.py` usa os 27/30 do subúrbio e mantém a estimativa geométrica para as outras estruturas. A recomposição automática de espaçamentos altera dez grades vizinhas, inclusive três cidades, sem editar seus prédios. Estimativa conjunta de 97,57% e mínimo de 95,31% entre as outras 116, em `medieval_hamlet`. **O teste de estresse de terceiros falha** com 91,37% em `ae2:meteorite` em prado homogêneo. O cenário supõe todas as cidades compatíveis no mesmo bioma e não mede o mundo. Mantido o limite de 95%, com os raios de covis, cemitério e demais estruturas. O teste com `--so` não basta para aprovar a vizinhança. Comparar também o catálogo completo nas duas revisões antes de integrar as sete.

#### De onde veio o erro de 100,5% previsto contra 53% real

A estimativa supunha que o subúrbio da base perdia 47% dos candidatos cedendo lugar a outras estruturas (`perda` 0,634 em `6d82e8d`, fator 0,530) e que o piloto, com preferência maior, perderia só 12% (`perda` 0,13 em `c7868e3`, fator 0,878). Esse ganho de 1,66 vez não apareceu no jogo. Sem ele, a conta bate: grade (48/58)² = 0,685, vezes a exclusão de vilas 23/30 = 0,767, dá 15,8 bairros esperados; saíram 16. A hipótese que explica o medido é que o termo de cessão do modelo superestima muito a perda. Ele sustentava os 99,34% das seis, que ficam **descartados**. As projeções atuais do subúrbio, shopping, hospital e estação contam só a exclusão de vilas (perto de 90%). O efeito nas vizinhas usa o mesmo termo e deve ser pessimista, o que também não foi medido.

### Ruas e missão

`pack/kubejs/server_scripts/08_ascension_ruas.js` usa o evento de primeira carga de chunk do NeoForge e, por enquanto, **só atende o subúrbio**; as outras seis entram depois da aprovação na nuvem. Chunk sem referência de estrutura sai de imediato. O início do bairro é lido com `getChunkForLighting`, que nunca espera: se o chunk do início não estiver disponível, o trecho fica sem ligação. Essa consulta deve exigir o chunk do início já decorado, então a cobertura no jogo pode ser parcial (não medido). Não há varredura por tick nem escrita no vizinho.

Desnível de 2 ou 3 vira um lance de degraus de andesito, na largura do trecho, quando cabe no chunk. Desnível maior, ou lance que não cabe, recebe uma única escada de mão por trecho em cada chunk (rua em cima da divisa pode ganhar duas). Um erro no evento vai ao log uma vez: no reteste, qualquer `ascension_ruas` no log reprova. A caixa de rua de 24 nas outras seis continua. A missão na entrada de todos os lotes continua obrigatória.

`python tests/geracao/teste_suburbio.py` precisa de Node para executar o script real com chunks simulados. Passaram 24 montagens, o bloqueio com dez folhas (8 falhas sem subida auxiliar, zero com ela), 20 combinações das sondas e a encosta no estacionamento (38 colunas até +15 passaram a zero). Nas divisas simuladas de +2, −3, +5 e +17 blocos, as 5, 6, 5 e 6 conexões isoladas voltaram, com degraus nos dois primeiros e 2 e 4 escadas de mão nos outros. Em plano nenhuma escada foi adicionada. Os cortes simulam paredes sólidas e não replicam os mapas de altura da nuvem.

### Comando da nuvem

Com a EULA já aceita pelo responsável, rodar em mundos novos, uma seed por vez, a partir da raiz do commit de reteste. O último comando exige o conjunto completo dos pivôs medidos e sorteio estável, além dos critérios do bairro.

```bash
base="$HOME/suburbio-$(git rev-parse --short HEAD)"
for seed in 19001918 20261230; do
  python3 tests/geracao/teste_geracao.py --eula --seed "$seed" --quadrado 400 --so ascension:residential_suburb --por-relevo-prioridade 32 --minutos 90 --dir "$base-$seed" || exit 1
done
python3 tests/geracao/teste_geracao.py --par "$base-19001918" "$base-20261230"
python3 tests/geracao/resumo_suburbio.py "$base-19001918" "$base-20261230"
python3 tests/geracao/validar_suburbio.py "$base-19001918" "$base-20261230"
```

## Hospital no mesmo reteste

O hospital recebeu a mesma regra de sorteio do subúrbio: grade 53/23 da base (estava 60/26), quadrado 7 e raio > 8 das vilas. O cálculo da perda para as vilas dá 89,6% da base, sem bioma, cessão ou encosta; não há pivôs medidos do hospital. Com os dois assim, as outras 116 ficam em 95,1% ou mais, e o cenário teórico de terceiros cai para 88,8% (`dungeons_arise:ceryneian_hind` em prado). Depois de `ecc6e26`, shopping e estação receberam a mesma regra em commit separado (grades 52, cerca de 89,5% da base no cálculo). Com as quatro, a soma das sete fica em 94,75%, as outras 116 em 95,6% ou mais e o cenário teórico de terceiros cai para **82,1%** (`dungeons_arise:kisegi_sanctuary` em prado). Reverter esse commit se o reteste não confirmar a regra ou se a perda de terceiros não for aceita.

Comando dos dois juntos, da raiz do commit, com a base `6d82e8d` para a frequência do hospital:

```bash
novo="$HOME/bairros-$(git rev-parse --short HEAD)"
ids=ascension:residential_suburb,ascension:abandoned_hospital
for seed in 19001918 20261230; do
  python3 tests/geracao/teste_geracao.py --eula --seed "$seed" --quadrado 400 --so "$ids" --por-relevo-prioridade 32 --minutos 150 --limite-servidor 240 --dir "$novo-$seed" || exit 1
done
python3 tests/geracao/teste_geracao.py --par "$novo-19001918" "$novo-20261230"
python3 tests/geracao/validar_suburbio.py "$novo-19001918" "$novo-20261230"
python3 tests/geracao/validar_suburbio.py --id ascension:abandoned_hospital "$novo-19001918" "$novo-20261230"

git worktree add ../base-bairros 6d82e8d
cp tests/geracao/*.py tests/geracao/Medicao.java ../base-bairros/tests/geracao/
for seed in 19001918 20261230; do
  (cd ../base-bairros && python3 tests/geracao/teste_geracao.py --eula --seed "$seed" --quadrado 400 --so ascension:abandoned_hospital --por-relevo-prioridade 1 --minutos 10 --dir "$HOME/base-hospital-$seed") || exit 1
done
python3 -c 'import json,sys; print(sum(len(json.load(open(p+"/catalogo.json"))["sorteios_alvos"]["ascension:abandoned_hospital"]) for p in sys.argv[1:]))' "$HOME/base-hospital-19001918" "$HOME/base-hospital-20261230"
```

A última linha é o total do hospital na base; o segundo `validar` imprime o total novo.

Para ver os taludes do shopping e da estação na mesma rodada, acrescente `ascension:shopping_arcade,ascension:metro_station_ruin` a `ids`.

## Ruas das outras seis cidades

O script de ruas **não** atende estas seis por enquanto (os pisos delas estão em `4690168`). As 15 peças de rua das seis subiram a caixa de 6 para 24; em cada NBT descompactado só esse byte mudou. `python tests/geracao/teste_cidades.py` roda o script real com degraus de −3, +2, +5 e +17 nas divisas: onde uma rua cruza o degrau, nenhuma conexão, porta ou baú fica perdido. Nas três vilas o corte em x=16 não atravessa rua nesse sorteio. O `make.py` das vilas grava as peças e depois para na conferência, que pede `dist/p19/evidence.json` (índice dos JARs, ausente nesta cópia); essa conferência não rodou.

**Frequência das seis não medida.** As projeções da tabela abaixo usam o mesmo modelo de área que errou no subúrbio (previu 100,5%, saíram 53%). Tratar como sem prova até medir no servidor.

## Taludes nas encostas

Pedido depois das prévias: o shopping, o pátio da estação e o fundo do hospital abriam um corte retangular de paredes retas. Agora o corte sobe em patamares irregulares de 3 blocos, como na usina. Dentro da caixa do lote, as colunas que o molde não escrevia recebem o mesmo perfil. Atrás e dos lados entram peças soltas (`tools/structures_p12/talude.py`), com 12, 6 ou 3 blocos de fundura, a que couber. Nada é posto abaixo do piso, então a peça não é soterrada. O mangue fica fora.

- O raio de encaixe do subúrbio, shopping, hospital, estação, resgate e esportes passou para 80. Em 120 sorteios por cidade, ruas e lotes saíram idênticos; só o talude largo passou a caber. A grade continua reservando o raio antigo (`RAIO_OBRA`), e os 654 registros de espaçamento não mudaram.
- Por passar do raio reservado, a peça solta (`ascension:talude_fora`) só mexe em terreno natural, folha, tronco e planta. Tábua, tijolo, vidro e terracota de uma vizinha ficam. Pedra, terra e troncos de outra estrutura que esteja a até 80 blocos ainda podem ser cortados.
- O prédio central abre os taludes dele antes dos lotes pequenos. Nos lados fundos, se o talude inteiro não couber, entra um só na parte de trás.

Colunas com face de terreno exposta de 5 blocos ou mais e de 9 ou mais, média de 6 sorteios, em duas encostas simuladas (`5eea88f` → agora):

| Cidade | Encosta das prévias, ≥5 | ≥9 | Morro, ≥5 | ≥9 |
|---|---:|---:|---:|---:|
| Subúrbio | 117 → 42 | 34 → 2 | 220 → 96 | 87 → 6 |
| Hospital | 88 → 13 | 40 → 1 | 156 → 54 | 90 → 5 |
| Shopping | 82 → 26 | 43 → 12 | 134 → 71 | 79 → 21 |
| Estação | 83 → 34 | 0 → 5 | 153 → 92 | 0 → 21 |
| Resgate | 41 → 13 | 5 → 2 | 102 → 48 | 22 → 4 |
| Esportes | 55 → 48 | 1 → 0 | 126 → 88 | 25 → 13 |

**Não some tudo.** Ficam quinas e trechos retos onde o vizinho não deixa o talude entrar, mais visíveis na lateral do shopping. A estação ganhou algumas faces de 9 ou mais, que não tinha, e a face mais alta simulada ainda chega a 24 no morro. A medida é de simulação; falta ver no jogo.

**Custo.** O talude acrescenta de 48 a 60 mil posições escritas por cidade (obra: 99 a 163 mil), quase tudo ar, em 13 a 21 peças. O tempo de geração não foi medido. Como o corte sai da caixa dos lotes, o limite de 5% de terreno alterado fora deve ser excedido em encosta; o limite não foi mudado.

O gerador com `--only` calcula as grades antes de os biomas dos mods voltarem à etiqueta e regrava `spacing.json` e quatro grades com valores errados (comportamento anterior a esta mudança). Depois de gerar, devolva esses arquivos do Git e confirme com `python tools/f19/spacing.py`.

## Retorno da nuvem sobre o piloto (histórico de d65ebae)

O relatório final de `claude/teste-suburbio` em `01c3322`, seções 1 a 5, substitui o parcial. **O piloto reprovou** nas seeds 19001918 e 20261230. Foram 16 bairros contra 30 antigos. Dois perderam acesso e dois ultrapassaram 20 colunas soterradas. A simulação local de frequência abaixo não previu essa queda. A correção mantém as grades e exclusões de `3eb1f10` para retestar os mesmos pivôs. Não resolve a diferença de frequência.

### Vegetação e acesso

No sobrado de (2240, 3888), a rotação de 180° leva (x, y, z) do molde a (2214 − x, 60 + y, 3941 − z). A porta (10, 19, 5) e o baú (15, 23, 7) coincidem com os dois exemplos bloqueados. A folha em (2201, 79, 3928) caiu na varanda, em (13, 19, 13), onde o molde grava ar. Essa folha isolada não bloqueou o percurso local. O relatório registra 28 intrusões, mas só dá a posição de uma. Não há prova de que as folhas causaram todas as falhas.

Para reproduzir a vulnerabilidade, a partir da entrada (8, 15, 18), substituí por folhas de abeto o ar de x=10…13, y=15…19 e z=2 na primeira escada. Essas dez folhas simuladas bloquearam as mesmas sete portas superiores e um baú, incluindo os dois exemplos. Com a escada vertical em (15, 4), o mesmo ensaio deixou as 16 portas e os dois baús acessíveis. Ela substitui oito células de ar e duas tábuas, sem mover recipientes.

As sete cidades passam para `top_layer_modification`, depois de `vegetal_decoration` no mesmo chunk. A colocação tardia escreve o ar do molde sobre a vegetação. Verificados no bytecode local de 1.21.1 os métodos `ChunkGenerator.applyBiomeDecoration`, `GravityProcessor.processBlock`, `ProtoChunk.setBlockState` e a ordem de `GenerationStep.Decoration`. Em WorldGenRegion, as ruas leem WORLD_SURFACE_WG. A partir de CARVERS, as atualizações do chunk usam os mapas finais. Ainda é preciso testar árvores de chunks adjacentes, blocos alterados por outros mods e o relevo real.

### Paredão e estacionamento

O filtro consulta a altura da rua na saída para o lote, como `JigsawPlacement$Placer.tryPlacingChildren`. O Lithostitched 1.8.1 lê a posição de `GenerationStub` e compara o Y com `getFirstFreeHeight`. São quatro rotações. Só quando a primeira saída diverge pelo menos 42 blocos no subúrbio ou 40 nas demais cidades, o filtro consulta a calçada oposta. Rejeita se ela também diferir em mais de 35. São quatro consultas no caso normal e até oito no pior. Não há teste de planicidade.

Em (3776, 1088), as saídas da rua em (3734, 1083) e (3728, 1093) ficam 44 e 39 acima do pivô segundo as cotas informadas. O par reprova no cálculo. Conferi as posições dos encaixes nos NBT das sete cidades e as quatro rotações com os desníveis (44, 39), (−44, −39), (44, 2) e (36, 36). Só os dois primeiros pares reprovam. O desnível do relatório é P95 − P5 do fundo a cada oito blocos, não um limite para todas as alturas da rua. A permanência dos outros 15 bairros precisa de confirmação.

Em (3792, 5584), 38 colunas de `vagas` tinham terreno até 15 acima do piso. O novo molde grava até 16 nas 262 colunas que têm piso, com mais 1.048 células de ar. A mesma folga vale para ambulâncias, táxi, estacionamento, heliponto e viaturas. Os seis pátios mudaram só em ar. As ruas, seus degraus, as colunas na água e o medidor ficaram intactos.

Na nuvem, repetir os comandos da seção “Como rodar” do relatório final, com o medidor de `01c3322` e mundos novos. Conferir o pivô da árvore, a recusa do paredão, as 39 colunas do bairro com estacionamento e a lista completa de pivôs. Comparar também os lotes alcançáveis só pela rua, a missão e os tempos de locate. O resultado automático da usina não avalia esses critérios do bairro.

## Custo por ocorrência

Comparação dos NBT publicados com os originais de `c7868e3`, uma peça antes e 11 depois. Entradas incluem ar. Blocos excluem ar e vazios e consideram os estados finais dos encaixes. NBT conta entidades com dados explícitos, exceto jigsaws. A última coluna conta posições de blocos vanilla identificados como entidades, inclusive barris e metades das camas. As duas contagens se sobrepõem.

| Bairro | Entradas antes → depois | Blocos antes → depois | NBT antes → depois | Entidades vanilla antes → depois |
|---|---:|---:|---:|---:|
| Hospital | 82.944–87.480 → 51.194–65.044 | 20.287–26.767 → 19.932–24.042 | 10–11 → 13–14 | 115–152 → 117–149 |
| Shopping | 67.200–83.824 → 57.246–80.628 | 25.094–26.692 → 21.667–26.390 | 8–10 → 11–13 | 20–66 → 15–67 |
| Estação | 79.360–90.272 → 64.946–72.439 | 49.802–60.876 → 33.247–35.360 | 7–8 → 9–10 | 29–76 → 31–78 |
| Quartel | 88.730 → 80.903–81.043 | 17.710 → 19.335–19.351 | 2 → 3 | 21 → 22 |
| Esportes | 54.408 → 63.685 | 16.733 → 19.597–19.673 | 2 → 4 | 35 → 37 |
| Mangue | 8.819 → 15.079–15.175 | 7.173 → 9.078–9.166 | 2 → 4 | 22 → 27 |

O subúrbio tem 39.460–49.153 blocos em 15–17 peças. A estação continua a mais cara por peça das seis, até 3.215 blocos em média incluindo os túneis. O hospital concentra camas e barris. O total efetivamente carregado com entidades de mods depende do servidor.

## Frequência e vizinhas — projeção anterior ao filtro

O cálculo abaixo não considera o filtro de encosta e superestimou a geração real do piloto. Não usar como aprovação. Só voltar à grade de 48/20 também não restaura todos os 30 casos antigos. Ao repetir o sorteio de vilas vanilla 34/8 com salt 10387312, sete desses pivôs ficam a seis ou oito chunks de uma vila sorteada, dentro da atual exclusão de oito. As proteções foram mantidas.

`python tests/geracao/frequencia_cidades.py` compara com `6d82e8d`, antes do subúrbio. Usa a fração livre de vilas, os espaçamentos ao quadrado e a perda estimada pelo gerador. O comprimento das ruas das três vilas é fixo e o pivô é central. O limite do jigsaw inclui todos os lotes, inclusive os sorteados. As passarelas do mangue foram encurtadas para caber em 46 blocos de raio. Um chunk adicional na grade das três cidades da fase 12 reduz a disputa nos prados.

| Bairro | Grade em chunks | Frequência projetada em relação à original |
|---|---:|---:|
| Subúrbio | 48 → 58 | 100,48% |
| Hospital | 53 → 61 | 98,03% |
| Shopping | 52 → 62 | 96,22% |
| Estação | 52 → 59 | 97,02% |
| Quartel | 62 → 62 | 99,40% |
| Esportes | 91 → 89 | 100,95% |
| Mangue | 47 → 47 | 101,71% |

Antes do retorno à grade 48/20, as sete somavam 99,34% da taxa original no modelo (número descartado, ver acima). As outras 116 ficaram entre 95,98% e 102,90%. A maior perda foi em `p19_genesis_safari_lodge`. A simulação separada de terceiros estima o efeito direto das sete por bioma homogêneo usando os raios de proteção conhecidos, sem as galerias de minas com alturas especiais. A menor razão foi 95,17%. Ela inclui combinações teóricas de bioma e mod, sem a distribuição real, e não garante o limite em qualquer seed. O gerador ajustou a grade de 17 vizinhas para evitar perdas acumuladas. Não houve alteração no prédio do laboratório nem na cidade moderna.

## Validação em mundo novo

No ambiente de nuvem autorizado, com a EULA já aprovada pelo responsável, executar uma seed por vez e repetir na referência para comparar. A lista abaixo restringe a medição às sete. Para contar também as vizinhas, omitir `--so`. Guardar cada resultado em diretório próprio.

```bash
for seed in 19001918 20261230; do
  python3 tests/geracao/teste_geracao.py --eula --seed "$seed" --quadrado 400 --minutos 60 --por-relevo 3 --dir "$HOME/cidades-$(git rev-parse --short HEAD)-$seed" --so ascension:residential_suburb,ascension:abandoned_hospital,ascension:shopping_arcade,ascension:metro_station_ruin,ascension:p19_city_rescue_hq,ascension:p19_city_sports_ground,ascension:p19_city_mangrove_clinic || break
done
```

Conferir a borda e o terreno fora (limite de 5%), as saídas dos túneis, os fluidos no mangue, o percurso desde a rua e as missões aplicáveis. O teste local de acesso não mede o tempo de geração, a frequência real, o contorno do terreno ou o funcionamento das missões.
