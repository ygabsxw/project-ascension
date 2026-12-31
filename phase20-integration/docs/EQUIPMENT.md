# Equipamentos do Ascension Core

Os equipamentos usam o namespace `ascensioncore`. O reparo usa a liga da linha no sistema vanilla. Receitas, modelos de inventário, texturas vestidas e traduções PT-BR e en-US são geradas por `ascension-core/generate/gear.py`.

| Linha | Equipamentos e vantagem |
|---|---|
| Ascendium · V | Picareta, machado, pá, enxada, espada e armadura. Picareta com nível de coleta de netherita, velocidade 10,5 e 2.420 pontos de durabilidade. |
| Abissal · VI | Picareta com bônus de mineração submersa. Capacete dá mais fôlego, peitoral acelera mineração aquática e as pernas melhoram o deslocamento na água. |
| Lunar · VII | Picareta, pá e traje de expedição. Com Ad Astra 1.16.26, o peitoral usa tanque nativo de 2.400 mB reabastecido no Oxygen Loader. A proteção de atmosfera usa as regras do conjunto de Ad Astra. Botas elevam a distância de queda segura em dois blocos. |
| Interplanetária · VIII | Broca de rocha e escavadeira de terra 3×3. O peitoral reduz o tempo em chamas e as botas amortecem quedas curtas. |
| Astral · IX | Multiferramenta para pedra, terra e madeira e espada com três pontos de dano adicional contra enderman, endermite, shulker e dragão. Botas dão 10% da velocidade base em terra. |
| Ascensão · X | Multiferramenta de menor consumo, lâmina de alto dano e conjunto de defesa superior. Botas dão 15% da velocidade base em terra. Uma Estrela fornece oito insígnias consumíveis. As quatro peças e as duas ferramentas finais usam uma insígnia cada. |

O traje lunar tem proteção contra congelamento vanilla. As rotas de temperatura extrema do Ad Astra seguem a cadeia nativa de trajes. O traje de sobrevivência inicial do Ad Astra continua disponível antes de Lunasteel.

## Operação

- Carregue broca, escavadeira, multiferramentas e anéis com uma estação FE compatível. A recarga usa a capacidade `Capabilities.EnergyStorage.ITEM` de NeoForge. A carga e o modo persistem na pilha de itens.
- Com uma ferramenta carregada na mão principal, agache e clique com o botão direito para alternar entre mineração individual e 3×3. No modo 3×3, clique com o botão direito no centro da face que quer escavar. A orientação segue a face selecionada. Escavar nove blocos custa até 2.880 FE na broca, 2.304 FE na escavadeira, 2.160 FE na multiferramenta astral e 1.728 FE na de Ascensão. O clique de mineração normal funciona com durabilidade.
- A escavação em área verifica distância, dimensão, proteção de terreno, linha de visão dos vizinhos, dureza e nível da ferramenta por bloco. Ela usa a quebra do servidor de Minecraft, que no NeoForge publica `BlockEvent.BreakEvent` e usa a pilha empunhada para aplicar durabilidade, Fortuna e Toque Suave. Blocos com entidade de bloco, portas, camas, trilhos e geradores ficam fora da área. Um acionamento tem até nove quebras. Pausas variam com o número de blocos e a dureza.
- Anel energético armazena 256.000 FE e envia até 1.024 FE/s à ferramenta da fase ou ao anel dimensional na mão principal. Amuleto orbital acrescenta dois blocos de queda segura. Núcleo vital concede dois corações de vida máxima. Estabilizador térmico reduz em 25% o tempo em chamas e dano de congelamento vanilla.
- Magnetizador inicia desligado. Alterne com agachar e clicar enquanto segura o item. Equipe para recolher itens visíveis a quatro blocos. A coleta respeita permissão do claim, atraso de coleta e regras normais do item no chão. O tag `ascensioncore:magnetizer_excluded` permite ampliar a exclusão, incluindo de fábrica as amostras certificadas e a estrela.
- O anel dimensional avança até quatro blocos em solo livre da dimensão atual com agachar e clicar, usando 8.000 FE e pausa de 20 s. O servidor verifica terreno, borda, líquidos, obstáculos e claims no caminho.
- Acessórios passivos funcionam na mão secundária ou nos slots anel, colar e amuleto do Curios. Um efeito por tipo é aplicado, mesmo com cópias equipadas. O anel dimensional usa ação na mão.

## Compatibilidade e validação

- Compilação local com `javac --release 21`, NeoForge 21.1.269 instalado, Curios 9.6.1, FTB Chunks 2101.1.25, Ad Astra 1.16.26 e Common Storage Lib 0.0.10.
- FTB Ultimine exclui somente as quatro ferramentas energizadas, cujas áreas têm orçamento próprio. O mapa de dados do Apotheosis também exclui essas quatro de afixos para evitar que Radial amplie o alcance e drible o custo energético. As outras ferramentas e armaduras seguem a classificação e as regras normais de encantamentos e afixos.
- Silent Gear 4.2.9 recebe Ascendium e Astral como materiais de cabeças e armaduras, com nível de coleta igual a netherita e reciclagem de material desativada. Os materiais entram após conseguir a liga de mesmo nome.
- Validar em jogo a recarga FE externa e pelo anel, o Oxygen Loader, comutação e área nas três orientações, borda de claim com dois jogadores, coleta, efeitos de acessórios, encantamentos, modelos vestidos, receitas JEI e persistência após reinício e reconexão.
