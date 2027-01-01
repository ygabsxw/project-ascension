# Oficina do Ascension Core · 0.21.1-dev

Monte as peças com o painel voltado para você. Nos diagramas, o fundo fica na primeira linha e a frente na última. O piso está um bloco abaixo do painel. Pontos são posições livres, inclusive para cabos e logística. A configuração usa itens sólidos e FE.

| Símbolo | Bloco |
|---|---|
| P | Controlador da máquina |
| C | Carcaça de precisão |
| R | Retorta selada |
| H | Cabeçote de montagem |
| A | Carcaça ressonante |
| B | Bobina de indução |
| * | Posição do módulo opcional |

## Refinaria de materiais exóticos

```text
Piso     Painel   Acima
CCC      R*R      R.R
CRC      .P.      ...
.C.      ...      ...
```

A Refinaria exige seis carcaças de precisão e cinco retortas seladas. O painel de aço usa dutos externos, com uma base central e duas colunas de retortas. A retorta opcional atrás do painel recupera calor e reduz a taxa de consumo em 25%. Pode ser instalada durante um ciclo. As retortas são câmaras de processamento de sólidos, sem capacidade de fluido.

Um bruto e sua amostra certificada produzem duas unidades refinadas, com devolução da amostra. Um bruto de Ascêndio custa 64 FE/t durante 100 ticks. Com recuperação térmica durante o ciclo inteiro, a taxa cai para 48 FE/t, totalizando 4.800 FE. As receitas também incluem nove ligas, com a rota paralela de misturas no Create. A receita com Liga Abissal rende duas retortas seladas para expandir a oficina após o primeiro refino.

## Montadora de precisão

```text
Piso     Painel
CCC      H..
.C.      .*.
CCC      .H.
.C.      .P.
```

A Montadora exige oito carcaças de precisão e dois cabeçotes. Seu chassi azul termina em uma linha de estações com guias de aço, pistões protegidos e bandejas para os insumos. O terceiro cabeçote, na posição marcada, habilita lote duplo quando há insumos e capacidade de saída para as duas unidades.

Faça a primeira Liga de Ascêndio na Refinaria. Para a Montadora e seus cabeçotes, separe liga, processador digital, bancada, pistão, observador e carcaças. A receita alternativa com Liga Aeroespacial prepara quatro cabeçotes de uma vez. Nenhuma dessas receitas exige um rotor.

A receita de rotor usa uma Liga de Ascêndio e um pistão a 256 FE/t durante 120 ticks. Com o terceiro cabeçote, insira dois de cada ingrediente para produzir dois rotores a 512 FE/t no mesmo tempo. Acrescentar insumos após iniciar um lote simples conserva a quantidade daquele lote. Retirar o cabeçote opcional pausa o lote duplo em andamento. Retirar ingredientes necessários encerra o avanço do lote duplo e mantém os itens restantes.

A linha também monta célula térmica, sensor orbital e ressonador. O ressonador aceita duas receitas com custos diferentes no JEI, com estrela do Nether ou controlador industrial.

## Fabricador da Ascensão

```text
Piso     Painel   Acima    Cobertura
.AAA.    .B.B.    .B.B.    .AAA.
AA.AA    ..P..    .....    .....
.AAA.    .B.B.    .....    .....
```

O Fabricador exige treze carcaças ressonantes e seis bobinas. As duas torres traseiras têm duas bobinas cada e sustentam uma ponte sobre a área aberta ao redor do núcleo. O núcleo central pulsa durante os ticks pagos. As faces laterais imediatas do painel ficam livres para cabos e transporte de itens.

Cada par de bobinas pede uma carcaça ressonante, uma Liga Quântica, um bloco de cobre e um bloco de redstone. Faça o rotor, a célula e o sensor na Montadora antes de fabricar o painel.

O Fabricador acumula o custo do ciclo inteiro antes de iniciar e debita FE a cada tick em operação. A Estrela usa 1.228.800 FE, a 2.048 FE/t durante 600 ticks. Exige Liga da Ascensão, os oito domínios e amostra da Ascensão. O Fabricador também produz domínios, liga final e cultivos com amostra, fonte externa, diamante e ametista. O cultivo exige a amostra da descoberta.

## Produção modular

A Refinaria separa um subproduto para cada bruto. Ascêndio rende pedregulho de ardósia, Abíssio rende fragmento de prismarinho, Lunário rende calcita, Solarita rende terracota, Crionita rende bola de neve, Vóidio rende pedra do End e Astrálio rende basalto. O lote só avança com espaço para os dois produtos. Misture calcita e fragmento de ametista com a amostra de Ascêndio para recuperar dois quartzos para a bateria.

A Montadora produz módulos I–III e oferece alternativas industriais para quatro carcaças de precisão e dois cabeçotes. O Fabricador produz módulos IV–V. Cada módulo superior consome o anterior quando indicado na [matriz modular](MODULES.csv). A estação executa a mesma evolução diretamente na peça, consumindo o custo de um lote de base e o insumo extra, em operação imediata. A fabricação de módulos em série usa os controladores. A instalação exige interação do jogador.

A Estação de modificação usa carcaça de precisão, bancada de ferraria, comparador e bloco de cobre. Aceita FE em qualquer face, até 8.192 FE por transferência e 256.000 FE no reservatório. A bancada comum também fabrica Reserva com bloco de cobre, bloco de redstone, quartzo e repetidor.

## Operação e migração de mundos

- Use a mão vazia para abrir o painel. Passe o cursor sobre o título para ver a montagem por camadas, a frente e a contagem de blocos. Agache com a mão vazia para consultar as instruções e o diagnóstico em texto. O painel identifica a primeira peça ausente e a orientação esperada quando encontra o layout completo virado para outro lado. Se o chunk necessário estiver descarregado, a máquina aguarda o carregamento normal.
- De frente para o painel, insira itens pela esquerda, retire pela direita e conecte FE acima, atrás ou embaixo. As amostras saem pelo menu. O inventário tem dez posições de insumo e uma saída principal. A Refinaria também tem saída de resíduo. A capacidade é 2.000.000 FE, com até 8.192 FE por chamada.
- Consulte os insumos com R sobre o produto no JEI. A primeira combinação completa na ordem do catálogo é selecionada. Um lote pago mantém a receita enquanto os insumos e o catalisador continuarem válidos. Inserir materiais de uma receita prioritária não transfere o progresso. A tela mostra a taxa aplicada, o tempo de trabalho restante, o próximo produto e a situação do módulo. O total do lote na interface assume a taxa atual. O JEI mostra a taxa básica e o efeito de cada módulo.
- Redstone, FE insuficiente, saída sem espaço para o lote e estrutura incompleta suspendem a operação. Os insumos permanecem no controlador até o último tick pago. Quebrar o controlador derruba o estoque e perde a energia e o avanço. Remover as peças passivas conserva estoque, FE e avanço.
- Em um mundo da versão 0.20.1, mantenha o painel e complete o novo layout à sua volta. A Refinaria ganha os dois cantos baixos e as colunas. A Montadora ganha a extensão do piso, suportes laterais e estação no fundo. Seu cabeçote antigo da terceira posição passa a ser opcional. O Fabricador ganha dois pés laterais e duas torres traseiras. Os IDs, as faces, o bloco de entidade, as receitas industriais e as chaves de persistência são os mesmos.

## Expansões industriais

| Candidata | Decisão para o V2 |
|---|---|
| Fundição Avançada de Ligas | A Refinaria cobre as ligas de descoberta e o Create oferece rota paralela. O perfil já contém Productive Metalworks para outras cadeias de fundição. |
| Câmara Criogênica | A célula térmica usa as ligas Solar e Criogênica na Montadora. Uma câmara própria fica adiada até haver um processo de refrigeração com utilidade distinta. |
| Reator de Fusão Experimental | A geração avançada já tem Mekanism Generators e Powah no perfil. A síntese consome FE das redes existentes. |
| Acelerador de Partículas | O Fabricador usa domínios e bobinas para síntese. O perfil também contém Oritech. Uma máquina adicional fica adiada. |
| Sintetizador Arcano | O domínio Arcano tem caminhos próprios na síntese. Rotas que modificam a progressão de Botania, Ars Nouveau ou Occultism ficam para integração posterior. |

## Ensaio em perfil isolado

O catálogo `ascensioncore/processes.json` é fornecido pelo JAR ao servidor e às três categorias JEI. A disponibilidade depende dos insumos registrados. As tabelas de lotes estão em [MATERIALS.md](MATERIALS.md). Para ensaio criativo sem o overlay, forneça os brutos e as amostras pelo inventário criativo.

No dedicado descartável marcado com `F20_DISPOSABLE`, a sonda `local-test-only` oferece comandos que substituem os blocos na área de X/Z 6 a 12 e Y 219 a 232 do Overworld.

- `f20test industry` injeta insumos e FE, acelera ticks e confere lotes, rotação, redstone, peças ausentes, reserva, processamento paralelo, suspensão, recuperação, saída cheia e transferências. Depois de `F20 industry reopen=false`, salve com `save-all flush`, pare e reabra a cópia. Execute `f20test resume` para conferir o refino pendente e o retorno único do bruto ao quebrar o painel.
- `f20test automation` carrega um cubo básico do Mekanism que alimenta a Refinaria por um cabo universal básico. Um funil lateral fornece o minério. A sonda insere apenas a amostra e aguarda até 260 ticks do mundo. A saída é medida na porta do painel. Os resultados da execução devem constar no registro de validação.

## Produção em série

No Fabricador, ponha a insígnia no espaço da amostra. Ela volta a servir no lote seguinte. A linha de carcaças usa carcaça de precisão, Liga Interplanetária, pérola do End e bloco de ferro. A de bobinas usa carcaça ressonante, Liga Quântica e blocos de cobre e redstone. Cada ciclo de 240 ticks a 1.024 FE/t entrega quatro unidades. Veja [o custo da síntese](F21_BALANCING.md).
