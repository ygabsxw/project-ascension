# Equipamentos do Ascension Core

Oito famílias têm cinco ferramentas clássicas e quatro peças de armadura. Todos os IDs ficam em `ascensioncore`. O prefixo da picareta abissal continua sendo `abyssal_salvage_pick`. As quatro peças interplanetárias e as quatro ferramentas energizadas complementam a coleção de 72 peças. As tabelas de [equipamentos](EQUIPMENT.csv) e [receitas](RECIPES.csv) listam os registros individuais.

Na guia **Ferramentas e trajes** do catálogo offline, escolha uma família, selecione uma peça e arraste o modelo para girá-lo. Use **Frente** para comparar os gumes e **Perfil** para conferir a espessura. Em **Todos os itens**, abra a ficha da ferramenta e use **Ver em 3D**. Use **Atual** e **3D anterior** para comparar as duas geometrias na mesma posição. O canto do visor conserva o desenho 2D anterior.

## Personalização da V3

Abra a Estação de modificação com a mão vazia. Coloque o equipamento à esquerda e o módulo no centro. A instalação custa 1.000 FE. Selecione um módulo da lista para alternar, retirar ou evoluir. Retirar exige a saída direita livre. Para evoluir, coloque no centro o material mostrado na tela. A estação consome o módulo anterior e o material. Veja os [31 módulos e variantes](MODULES.csv) e as [rotas de produção](INDUSTRY.md).

| Linha | Capacete / peitoral / calças / botas | Pontos por ferramenta | Especial |
|---|---|---:|---:|
| Ascêndio, Abissal, Lunar | 1 / 1 / 1 / 1 | 2 | — |
| Solar, Criogênica | 1 / 2 / 1 / 1 | 3 | — |
| Interplanetária | 1 / 2 / 2 / 1 | — | 5 |
| Vazio | 2 / 2 / 2 / 1 | 4 | — |
| Astral | 2 / 3 / 2 / 1 | 4 | 6 |
| Ascensão | 3 / 3 / 3 / 3 | 6 | 8 |

- Pontos e carga pertencem à peça. Alternar preserva o custo em pontos. Remover ou desligar Reserva limita a energia ao novo teto e descarta o excedente. Carregar transfere até 8.192 FE por clique. A síntese do peitoral final redistribui até 512 FE/s para cada outra peça vestida.
- Vazio e Interplanetária reparam um ponto por segundo por 240 FE. O módulo de reparo oferece a mesma opção nas peças anteriores. Astral e Ascensão já são inquebráveis. Indestrutibilidade custa um ponto nas demais linhas e preserva o dano anterior. As habilidades pagas dependem da carga. A proteção física funciona com a célula vazia.
- O escudo recupera um ponto a cada 40 ticks. O consumo é arredondado para cima por ponto absorvido. Queda, fogo e escudo usam a primeira proteção modular aplicável ao golpe. A visão noturna, a recuperação de ar, a cura e a remoção de congelamento usam verificações periódicas. A alimentação prioriza a primeira comida simples elegível do inventário, sem efeitos ou recipiente.
- Voo no mundo normal exige permissão de voo do servidor, corrida no ar e olhar pelo menos 20° para cima. A assistência termina após 20 ou 120 ticks pagos e reinicia ao tocar o chão. O salto dimensional usa agachar e saltar no mundo normal. O intervalo é compartilhado com o anel. O regulador lunar economiza uma unidade de oxigênio por 96 FE em ciclos alternados no vácuo com traje completo.
- Nas clássicas o corte usa clique direito no bloco. Para voltar ao uso normal, desligue Área na estação. As especiais preservam o modo de área nativo e o seletor. Com Filtro ativo, coloque um bloco no centro e use Filtro para incluir. Repita com o mesmo bloco para excluir. Filtro vazio bloqueia o corte. O filtro ocupa um ponto. O conjunto com Área exige pelo menos três pontos nas clássicas.
- A seleção ativa de Ultimine impede a operação de área. As ferramentas calculam Fortuna e Toque suave pelo evento de encantamento. O nível de Fortuna aplica o maior valor. Toque suave exclui fundição e Fortuna. Fundição usa receitas de forno para itens simples cujo resultado cabe em uma pilha. Coleta preserva excedentes no chão. O magnetizador de Curios tem prioridade sobre o pulso da ferramenta.

## Fabricação e atributos

As ferramentas clássicas têm nível de coleta de netherita. A liga da linha permite reparar peças com desgaste na bigorna. Os valores de durabilidade das linhas inquebráveis são os dados-base herdados. Ao obter a liga, o livro de receitas mostra a coleção. A linha final também exige a insígnia. O JEI mostra custos e usos. Os materiais e o acesso a cada era seguem as rotas de descoberta da Fase 20.

| Linha | Era | Liga de fabricação e reparo | Durabilidade de ferramenta | Velocidade base | Encantabilidade | Armadura total / tenacidade por peça | Durabilidade de armadura C/P/G/B |
|---|---|---|---:|---:|---:|---:|---|
| Ascêndio | V | Liga de Ascêndio | 2.560 | 9,5 | 14 | 20 / 3,4 | 440/640/600/520 |
| Abissal | VI | Liga Abissal | 2.280 | 9 | 17 | 18 / 2,4 | 407/592/555/481 |
| Lunar | VII | Aço Lunar | 4.500 | 8,5 | 16 | 19 / 3 | 550/800/750/650 |
| Solar | VIII | Liga Solar | 2.360 | 9,2 | 14 | 19 / 2,8 | 440/640/600/520 |
| Criogênica | VIII | Liga Criogênica | 2.040 | 8,5 | 17 | 19 / 2,6 | 429/624/585/507 |
| Vazio | IX | Liga do Vazio | 2.460 | 9,5 | 15 | 19 / 2,8 | 462/672/630/546 |
| Astral | IX | Liga Astral | 3.300 | 12 | 16 | 20 / 3,8 | 572/832/780/676 |
| Ascensão | X | Liga da Ascensão | 4.200 | 13,5 | 18 | 23 / 4,5 | 671/976/915/793 |
| Interplanetária | VIII | Liga Interplanetária | 2.900 nas ferramentas energizadas | 12,5 nas ferramentas energizadas | 14 | 20 / 3,5 | 506/736/690/598 |

C/P/G/B correspondem a capacete, peitoral, grevas e botas. O dano efetivo inclui os valores do tipo de ferramenta e os efeitos condicionais. Um traje comum usa 21 ligas da sua família. O traje da Ascensão usa 16 ligas da Ascensão, 3 ligas astrais, 2 membranas e 4 insígnias. Uma Estrela rende oito insígnias, o suficiente para um conjunto de armadura e quatro ferramentas. Duas Estrelas cobrem as 9 peças clássicas e a multiferramenta.

Referências do perfil isolado. A netherita vanilla oferece 2.031 de durabilidade e velocidade 9. A obsidiana refinada do Mekanism Tools 10.7.20.86 oferece 4.096 de durabilidade, velocidade 12 e 31 de armadura com 5 de tenacidade por peça, conforme `Mekanism/tools-materials-startup.toml`. O paxel dessa linha tem 8.192 de durabilidade. O Atomic Disassembler registra bônus de ataque de 4 a 20 conforme a energia, e a MekaSuit oferece absorção energética modular. As linhas do Ascension Core competem com atributos situacionais, reparo por liga e custo explícito de FE.

| Referência instalada | Diferença que orientou o equilíbrio |
|---|---|
| Silent Gear 4.2.9 | O material principal Azure Electrum registra velocidade 29 e tenacidade 8. A montagem e o resultado dependem das partes. O Core oferece conjuntos com atributos fixos e duas ligas próprias cadastradas para fabricação modular. |
| Draconic Evolution 3.1.4.633 | O perfil lista a velocidade de coleta padrão 50 para o tier Chaotic. O JAR inclui módulos de área, carga e escudo. A linha Ascensão fixa a velocidade clássica em 13,5, a área natural em 3×3 e a ampliada em 5×5 na multiferramenta e o campo em até quatro pontos de dano por ativação. |
| Apotheosis 8.9.1 | O afixo aquático do JAR melhora a velocidade de nado de botas compatíveis. As clássicas podem receber afixos conforme as categorias da instalação. As quatro ferramentas energizadas usam a exclusão do próprio Core para preservar o limite da quebra em área. |
| Just Dire Things 1.5.7 | O JAR contém upgrades Eclipse Alloy para respirar na água, negar dano de queda e escavar instantaneamente. Abissal aumenta a duração do fôlego, Lunar amplia a distância segura de queda e a broca do Core gasta FE por bloco. |
| Re:Avaritia 1.4.6.r3 | O perfil configura alcance 32 para o ataque em área da espada Infinity e faixa 8 para as ferramentas Infinity de escavação. O equipamento da Ascensão ocupa uma etapa anterior em poder e permanece sujeito a durabilidade, recarga e permissões de quebra. |

Esses dados vêm do perfil descartável ou dos recursos dos respectivos JARs. Dano efetivo, afixos escolhidos, rendimento por hora e sobrevivência em combate ainda dependem de testes comparativos.

## Especializações

| Linha | Ferramentas | Armadura |
|---|---|---|
| Ascêndio | Picareta ganha 25% de velocidade em ardósia, tufos e minérios das profundezas. | Carcaça resistente a recuo. Peitoral acrescenta 1 de eficiência de mineração. |
| Abissal | +0,24 no multiplicador de velocidade de mineração submersa com uma ferramenta abissal na mão principal. A espada causa 2 de dano extra com o atacante submerso. | Capacete prolonga o fôlego. Peitoral acrescenta +0,12 ao multiplicador de mineração submersa e as peças inferiores ajudam no deslocamento aquático. |
| Lunar | Maior durabilidade da coleção e ciclos de ataque mais curtos com pá e picareta. | Botas acrescentam dois blocos de queda segura. Com Ad Astra, o peitoral possui um tanque de 2.400 mB e segue a verificação nativa do traje completo. |
| Solar | Picareta ganha 25% em rochas quentes, incluindo basalto, obsidiana e netherrack. A espada causa 2 de dano extra a alvos em chamas. | Peitoral reduz dano de fogo em 20% e tempo em chamas em 25%. O conjunto completo dá proteção contra calor planetário do Ad Astra. |
| Criogênica | Picareta e pá ganham 40% onde são adequadas para gelo ou neve, respectivamente. A espada desacelera criaturas suscetíveis por 2,5 s, com pausa de 6 s por jogador. Chefes e jogadores ficam fora do efeito. | Peitoral e botas evitam congelamento na neve fofa. Botas permitem caminhar sobre ela. O conjunto completo dá proteção contra o frio planetário do Ad Astra. |
| Vazio | Alcance de blocos aumentado em meio bloco. A espada aumenta alcance de entidades em um quarto de bloco. | Grevas aceleram a caminhada agachada. Botas atenuam a lentidão do terreno. |
| Astral | A espada causa 3 de dano extra a endermans, endermites, shulkers e dragão. Ferramentas carregam até 64.000 FE. Inquebráveis de fábrica. | Botas acrescentam 10% da velocidade base terrestre. Peitoral guarda 80.000 FE e reduz em 20% até 4 pontos de dano de explosão por 400 FE por ponto, com pausa de 2 s. |
| Ascensão | Velocidade 13,5 e dureza de netherita. Ferramentas armazenam até 96.000 FE. Segurar e agachar recupera 2 pontos de durabilidade por segundo por 480 FE por ponto. | Peitoral melhora a mineração e, com até 120.000 FE, reduz em 20% até 4 pontos de dano de fogo, congelamento ou explosão. Custa 800 FE por ponto e pausa 3 s entre ativações. As botas acrescentam um bloco de queda segura. |
| Interplanetária | Broca e escavadeira interplanetárias, com FE para o modo de área. | Peitoral reduz o tempo em chamas e o dano de congelamento em 15%. As botas acrescentam um bloco de queda segura. |

Os campos energéticos atuam sobre o dano restante e cobram somente quando há carga para a absorção completa calculada. Os temporizadores de 2 e 3 s são por jogador e por tipo de peitoral. No congelamento, o Estabilizador Térmico tem precedência sobre o campo da Ascensão e sobre o isolamento interplanetário.

O traje básico do Ad Astra continua disponível antes do Lunário. Com as quatro peças pressurizadas reconhecidas pelo mod e o tanque lunar carregado, o peitoral fornece oxigênio em atmosferas sem ar a 1 mB a cada 12 ticks. Em ambiente respirável ou com o conjunto incompleto, o tanque fica fechado. Reabasteça no Oxygen Loader. Para usar um conjunto Solar ou Criogênico em uma atmosfera sem ar, providencie oxigênio por outra fonte, como uma área pressurizada com Oxygen Distributor.

## Ferramentas especiais e acessórios

| Item | Uso | Limites |
|---|---|---|
| Sonda de prospecção | Clique com o botão direito para procurar o minério exótico mais próximo. | Raio de 16 blocos em regiões carregadas, intervalo de 5 s e modo único. |
| Broca interplanetária | Escavação de pedra em até 3×3. | 160.000 FE, 320 FE por bloco. |
| Escavadeira interplanetária | Escavação de terra e similares em até 3×3. | 160.000 FE, 256 FE por bloco. |
| Multiferramenta astral | Escavação de pedra, terra e madeira em até 3×3. | 384.000 FE, 240 FE por bloco. |
| Multiferramenta da Ascensão | Escavação de pedra, terra e madeira em até 3×3. | 640.000 FE, 192 FE por bloco e uma insígnia na fabricação. |
| Anel energético | Curios anel ou mão secundária. Transfere até 1.024 FE/s ao equipamento compatível na mão principal. | 256.000 FE. Duas cópias mantêm a mesma taxa máxima. |
| Amuleto orbital | Curios colar ou mão secundária. Acrescenta dois blocos de queda segura. | Efeito único por jogador. |
| Magnetizador | Curios amuleto ou mão secundária. Agache e clique com o item em mãos para ligar ou desligar. Um arco dourado entre os polos indica que o ímã está ligado. | Até oito entidades por busca, raio de quatro blocos, a cada dez ticks. Exige visibilidade, permissão de claim e regras vanilla de coleta. |
| Núcleo vital | Curios amuleto ou mão secundária. Concede dois corações de vida máxima. | Efeito único por jogador. |
| Estabilizador térmico | Curios amuleto ou mão secundária. Reduz em 25% o tempo em chamas e dano de congelamento vanilla. | Efeito único por jogador. |
| Anel dimensional | Agache e clique com o anel na mão para avançar até quatro blocos. O slot de anel serve para armazenamento. | 128.000 FE, 8.000 FE por uso e pausa de 20 s. Valida os cantos do jogador nos claims, colisão, líquidos, borda e chão. |

Carregue equipamentos em uma estação FE compatível. Para alternar a escavação em área, segure a ferramenta energizada na mão principal, agache e clique com o botão direito. O modo de área abre os cortadores da broca, estende a caçamba da escavadeira, afasta as pontas da Astral e abre as garras da Ascensão. A forma indica o modo selecionado mesmo quando a carga está vazia. Após soltar o agachamento, use o botão direito no bloco central da face desejada. O servidor usa a quebra de blocos de Minecraft para aplicar desgaste, Fortuna e Toque Suave. Cada alvo passa por verificações de alcance, permissão, dureza, linha de visão, tipo de ferramenta e harvest tier. Blocos com entidade de bloco, portas, camas, trilhos, geradores e cofres ficam fora da área. O modo individual segue a regra de desgaste da peça.

As quatro ferramentas energizadas ficam excluídas da mineração em área do Ultimine e dos afixos do Apotheosis. As ferramentas clássicas e as 36 peças de traje seguem os encantamentos e reparos de Minecraft. Silent Gear 4.2.9 recebe materiais Ascêndio e Astral com reciclagem desativada. Os efeitos passivos de Curios usam apenas slots funcionais ativos. O Magnetizador respeita a prioridade de coleta devolvida pelo próprio item derrubado.

## Evidência

A compilação usa Minecraft 1.21.1, NeoForge 21.1.269 e bytecode Java 21. O perfil testável contém Curios 9.6.1, FTB Chunks 2101.1.25, Ad Astra 1.16.26 e Common Storage Lib 0.0.10. Na 0.20.1, a sonda `GearCheck` fabricou 72 itens e exercitou atributos, carga, reparo e efeitos com jogador simulado. Na V2 a sonda verifica as 36 peças de armadura, 40 ferramentas clássicas, 4 ferramentas energizadas e a fabricação dos 6 acessórios. Também cobre o cálculo de mineração submersa, o tanque equipado na dimensão lunar, as tags planetárias e a ativação por slots do Curios. O histórico está em VALIDATION.md no repositório. Veja os [resultados e limites da F21](F21_PLAYTEST.md). O abastecimento manual no Oxygen Loader, as expedições e o equilíbrio em combate prolongado pedem ensaio em jogo.
