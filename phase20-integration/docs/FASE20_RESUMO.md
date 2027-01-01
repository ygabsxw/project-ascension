# Fase 20 — Ascension Core e integração com o modpack

Este documento reúne a Fase 20 da criação do Ascension Core `0.20.0-dev` ao refinamento `0.20.3-dev`. A entrega está registrada na branch `fase20-quality-review` até o commit `0905644`, com base em `c135a3a`. O trabalho adicionou o mod, suas ferramentas de teste e um pacote de integração separado. Os arquivos ativos de `pack/`, a `main` e o servidor compartilhado continuam como estavam.

## O que cada instalação entrega

| Recurso | JAR do Ascension Core | Pacote de integração |
|---|---|---|
| Minérios e amostras | Registra os blocos, brutos, refinados, amostras, drops de mineração e a sonda. | Gera veios em chunks novos e habilita o comando que certifica as amostras por era e equipe. |
| Máquinas, Estrela e módulos | Inclui máquinas, receitas, animações e habilidades. As receitas aceitam as amostras como catalisadores reutilizáveis. | Fornece o caminho da campanha para descobrir os minérios e obter as amostras, inclusive a da Era X. |
| Ferramentas, armaduras e acessórios | Inclui a fabricação, os efeitos, a personalização e os modelos 3D. | Ensina a obter e usar os equipamentos nas quests próprias. |
| Interação com outros mods | Inclui compatibilidades nativas, como JEI, Curios, Ad Astra e receitas próprias que usam ingredientes da base. | Altera receitas selecionadas de outros mods e aplica as proteções do ProjectE e Replication. |
| Fragmento ancestral | Inclui o item e a receita arcana que o aceita. | O datapack opcional do ZIP acrescenta o fragmento ao loot de Wither e Ignis. |

**Com apenas o JAR**, dá para experimentar as máquinas e os equipamentos fornecendo os brutos e as amostras pelo criativo. Para obter esses insumos pela campanha de sobrevivência, é preciso aplicar a integração. O JAR foi desenvolvido para a base Project Ascension e algumas receitas exigem itens dos mods instalados nela.

## 1. O que já vem no mod

### Materiais, prospecção e Estrela

- Ascêndio, Abíssio, Lunário, Solarita, Crionita, Vóidio e Astrálio compõem as sete famílias naturais. Cada uma tem minério, bruto, amostra certificada e refinado. A Crionita refina em cristal. Os blocos de armazenamento têm rotas reversíveis de compactação onde previstas. As tabelas de mineração contemplam bruto, Fortuna e Toque Suave.
- O mod inclui Aço Lunar e as ligas de Ascêndio, Abissal, Solar, Criogênica, Interplanetária, do Vazio, Astral, Quântica e da Ascensão. As receitas reaproveitam materiais da base, como aço, chapa rígida e a liga de titânio do Rocketnautics. Há nove rotas condicionais de mistura no Create.
- Sonda de prospecção com alcance de 16 blocos em chunks carregados. Ela informa o minério exótico mais próximo, a direção aproximada e a profundidade relativa, com intervalo de cinco segundos.
- Os componentes de fabricação incluem Rotor de precisão, Célula térmica, Sensor orbital e Ressonador. A síntese reúne os Domínios Industrial, Energético, Espacial, Quântico, Arcano, Biológico, Dimensional e Computacional. Alguns Domínios têm receitas alternativas.
- A Estrela da Ascensão exige os oito Domínios, uma Liga da Ascensão e a amostra da Era X. O lote final custa 1.228.800 FE. Uma Estrela rende oito Insígnias da Ascensão usadas nos equipamentos finais. Nove Estrelas formam um bloco reversível. O Núcleo da Ascensão que já existia no modpack continua sendo outro item e serve de prova para a certificação final.
- Visual 3D original para as famílias minerais, incluindo veios em relevo na rocha de origem, brutos, amostras, refinados, ligas e blocos de armazenamento. Componentes, Domínios, fragmento ancestral, Estrela, Insígnia e bloco da Estrela ganharam formas próprias.

### Oficina, energia e automação

| Máquina | Função e mecânica | Animação no jogo |
|---|---|---|
| Refinaria de materiais exóticos | Refina um bruto em duas unidades, preserva a amostra e separa o subproduto numa segunda saída. Produz as primeiras ligas e tem rota de recuperação de quartzo. A retorta opcional reduz a taxa de consumo de FE em 25%. | Vapor, atividade nas retortas e raio superior aceso ao entregar o lote, com espaço livre acima. |
| Montadora de precisão | Faz os quatro componentes industriais, módulos I a III e peças em série. Um terceiro cabeçote permite lote duplo nas receitas compatíveis. | Prensas acionadas em sequência e luz verde subindo pelas grades inferiores. |
| Fabricador da Ascensão | Fabrica Domínios, liga final, Estrela e módulos IV e V. Também cultiva refinados com uma amostra já obtida e insumos alternativos. Acumula energia para todo o ciclo antes de iniciar. | Núcleo giratório, luz âmbar subindo pelas bobinas e torres, terminal da bobina baixa aceso ao fim da subida e luz das quinas convergindo ao centro nas carcaças ressonantes. |

- Três controladores e cinco peças estruturais com modelos próprios. As peças são Carcaça de precisão, Retorta selada, Cabeçote de montagem, Carcaça ressonante e Bobina de indução. Há receitas alternativas para produzir retortas, cabeçotes e carcaças em quantidade.
- Telas de operação e guias de montagem por camadas, diagnóstico de peça ausente ou orientação incorreta, receitas no JEI, faces de entrada e saída de itens e alimentação por Forge Energy (FE). Redstone, estrutura incompleta, falta de energia e saída cheia podem pausar o ciclo. O controlador salva carga, inventário e avanço. Estruturas antigas de teste podem precisar de peças extras ao atualizar.
- O JAR final contém 206 itens e blocos com modelo de inventário e 238 rotas próprias catalogadas. São 152 receitas de bancada, nove misturas do Create e 77 processos industriais. A Refinaria tem 17 processos, a Montadora 26 e o Fabricador 34.

### Equipamentos, estilos e acessórios

- As 40 ferramentas clássicas se dividem entre as famílias Ascêndio, Abissal, Lunar, Solar, Criogênica, Vazio, Astral e Ascensão. Cada família tem picareta, machado, enxada, pá e espada. As silhuetas continuam reconhecíveis, com materiais, cabos, gumes e encaixes próprios por família. Na última revisão, as cabeças de picaretas e enxadas ganharam espessura e a ponta da enxada ficou um pouco menos caída.
- 36 peças de armadura em nove trajes. O Interplanetário é a nona linha de armadura e tem broca e escavadeira próprias. Astral e Ascensão têm, além das cinco ferramentas clássicas de cada família, uma multiferramenta cada. Os modelos das peças usadas pelo personagem também aparecem no inventário e na estação. Os nove peitorais ficaram 22% mais compridos no tronco nessas duas exibições, com o tamanho vestido original.
- A sonda, a broca interplanetária, a escavadeira interplanetária, a multiferramenta astral e a multiferramenta da Ascensão ganharam modelos 3D. As quatro ferramentas energizadas mudam de forma ao alternar o modo de área. A quebra valida cada bloco, gasta FE e respeita alcance, dureza, permissões e claims.
- Anel energético, Amuleto orbital, Magnetizador, Núcleo vital, Estabilizador térmico e Anel dimensional ganharam modelos 3D. Eles cobrem transferência de FE, amortecimento de queda, coleta, vida máxima, proteção térmica e impulso de curta distância. O Magnetizador ligado mostra um arco entre os polos.
- As famílias têm especializações de mineração, combate, mobilidade ou ambiente. Entre os exemplos estão mineração em ardósia, escavação submersa, proteção planetária, alcance e campos energéticos. O traje lunar usa o tanque reconhecido pelo Ad Astra. O mod também inclui compatibilidade por slot com Curios, dois materiais para Silent Gear e regras próprias de compatibilidade com Ultimine, Apotheosis e estruturas móveis.

### Estação de modificação

- A estação aceita FE e permite instalar, alternar, recarregar, retirar e evoluir módulos. Os pontos, a carga e as melhorias ficam gravados em cada equipamento. A remoção da Indestrutibilidade recupera o valor de desgaste anterior. Fortuna e Toque Suave são incompatíveis entre si, e o Toque Suave também exclui Fundição. A seleção ativa do Ultimine impede a operação de área do mod.
- Os 31 módulos e variantes cobrem Reserva, Velocidade, Autorreparação, Indestrutibilidade, Eficiência, Regeneração, Respiração aquática, Suporte à vida, Proteção térmica, Isolamento criogênico, Salto dimensional, Escudo, Voo assistido, Voo orbital, Visão noturna, Alimentação, Síntese, Amortecimento, Fortuna, Toque Suave, Área 3×3 e 5×5, Coleta, Fundição, Magnetismo e Filtro de área. As versões superiores incluem Reserva II, Velocidade II, Eficiência II, Escudo II e Fortuna II. Cada módulo tem modelo 3D com símbolo e encaixes próprios.
- Em uma instalação ou evolução bem-sucedida, a tela mostra o módulo. O cartucho 3D desce até os quatro contatos e a ferramenta ou armadura fica apoiada na estação. Os apoios começam apagados e acendem por inteiro na cor do módulo, nas laterais e nas pontas também, até o equipamento emitir um pulso de brilho. A animação começa após a estação concluir a operação.

## 2. O que depende do pacote de integração

### Geração natural e certificação

O overlay acrescenta os veios apenas em chunks novos, com filtros de dimensão, bioma e rocha hospedeira. O JAR fornece os blocos e a implementação do filtro. Os dados que aplicam o filtro às dimensões vêm no overlay.

| Minério | Destino da campanha | Era da certificação |
|---|---|---|
| Ascêndio | Ardósia profunda do Mundo Normal | V |
| Abíssio | Sob o leito dos oceanos profundos do Mundo Normal | VI |
| Lunário | Lua do Ad Astra e Lua física do Rocketnautics | VII |
| Solarita | Vênus | VIII |
| Crionita | Glacio | VIII |
| Vóidio | Ilhas externas do End | IX |
| Astrálio | Fobos | IX |

O comando `/ascension_amostra <material>` lê a era existente da campanha e salva a descoberta na equipe efetiva do FTB Teams, inclusive em solo. A primeira emissão exige o bruto na mão e custa um fragmento de ametista. A emissão preserva o bruto e permite que a mesma equipe reponha a amostra sem reapresentar o minério. Na Era X, `/ascension_amostra ascension` usa o Núcleo da Ascensão como prova. A amostra física é reutilizável na máquina.

### Quests, receitas de terceiros e economia

- O FTB Quests recebe 77 objetivos em cinco capítulos. São 23 em Expedições e amostras, 17 em Metalurgia e produção, 11 em Os oito domínios, 15 em Oficina de expedição e 11 em Equipamento modular. Eles guiam desde a primeira coleta e o refino até a Estrela, a instalação e a evolução de módulos. As tarefas de item verificam a posse da peça.
- Onze receitas externas recebem novos custos. Os alvos são Atomic Disassembler, Digital Miner, quatro peças da MekaSuit e Meka-Tool (Mekanism), Nitro Crystal (Powah), componente de célula 256M (MEGA Cells), Draconic Staff e Chaotic Bow (Draconic Evolution). O pacote também acrescenta uma rota opcional de quatro Infinity Ingots no Re:Avaritia, preservando a receita original.
- O instalador aplica EMC zero no ProjectE para os 206 registros do mod e 12 resultados externos selecionados. O overlay também inclui as tags do Replication para bloquear cálculo automático, escaneamento e desintegração desses itens. As proteções do mod para Ultimine e Apotheosis estão no próprio JAR.
- O datapack de recompensas é opcional e instalado por mundo. Wither rende um fragmento ancestral e Ignis rende três quando a morte é creditada a um jogador. O fragmento é um ingrediente alternativo do Domínio Arcano. A rota industrial da Estrela pode ser concluída sem enfrentar esses chefes.
- O ZIP inclui o JAR próprio, o overlay de KubeJS e FTB Quests, o datapack opcional, o instalador, a documentação e um manifesto com hashes. O instalador confere a integridade e evita sobrepor arquivos divergentes nas cópias de teste. A opção `--core-only` instala só o JAR. A integração está desativada na distribuição oficial.

## 3. Galeria, testes e histórico

- A [galeria HTML offline](../../dist/f20/v3/revisao-visual.html) reúne os 206 registros, modelos giratórios, comparações com versões anteriores, receitas e animações interativas. Além das máquinas completas e da estação, permite animar cabeçote, carcaça de precisão, bobinas, retortas e carcaça ressonante individualmente. O visor mostra a bobina baixa com o topo acendendo e a sequência de encaixe dos módulos em equipamentos compatíveis. A galeria é uma ferramenta externa ao jogo.
- Os testes da Fase 20 passaram por cliente, servidor dedicado e navegador em cópias locais. As sondas cobriram lotes, subprodutos, retomada após reinício, energia e automação com Mekanism, os 80 equipamentos, persistência de módulos, claims e geração em chunks novos com o overlay. O último ajuste das animações foi conferido no cliente integrado e no HTML. O ZIP e o instalador foram verificados com hashes, repetição e detecção de conflitos.
- A integração com a 0.9.1 ainda precisa de reconciliação e teste em uma partida real com duas contas. Entre os pontos pendentes estão a campanha completa em sobrevivência, as viagens de ida e volta incluindo Fobos, a logística com outras redes e o balanceamento das rotas externas.

| Entrega | Trabalho acumulado |
|---|---|
| `0.20.0-dev` | Criação do mod, sete minérios, prospecção, primeiras máquinas e equipamentos, Estrela e pacote isolado de integração. |
| `0.20.1-dev` | Coleções de equipamento completas, refinamento de arte, três multiblocos com interfaces próprias, automação e guia de teste só com o JAR. |
| `0.20.2-dev` | Nove trajes redesenhados, ferramentas ajustadas, novos layouts industriais, rotas de produção em série e ensaios de migração. |
| `0.20.3-dev` | Estação e 31 módulos, subprodutos, revisão 3D de itens e blocos, animações no jogo e no HTML e capítulo modular no overlay. |

Os arquivos de referência continuam no repositório. Consulte as [matrizes de materiais](MATERIALS.csv), [receitas](RECIPES.csv), [equipamentos](EQUIPMENT.csv) e [módulos](MODULES.csv) para IDs, ingredientes e valores individuais. O [guia de instalação isolada](FASE20_INTEGRATION.md) e o [registro de validação](VALIDATION.md) detalham os ambientes e limites dos testes. O [JAR](../../dist/f20/v3/artifacts/ascension-core-0.20.3-dev.jar) e o [ZIP](../../dist/f20/v3/artifacts/phase20-0.20.3-dev.zip) são artefatos locais da revisão.

O primeiro comando lista os 152 arquivos entregues pela Fase 20 até o commit da V3. O segundo exibe as alterações linha por linha.

```sh
git diff --name-status c135a3a...0905644
git diff c135a3a...0905644
```
