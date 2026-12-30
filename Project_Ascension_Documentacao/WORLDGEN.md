# Geração regional · fase 19

## Onde procurar

Use chunks novos e faça backup antes de testar. A distribuição não reescreve áreas visitadas. Em mundo descartável, a sintaxe é `/locate structure ascension:p19_link_rural`. Cada conjunto tem seu próprio salt e separação de metade do espaçamento. A distância real depende da seed e dos biomas elegíveis.

| Região | Sufixo de p19_link_ | Espaçamento em chunks | Destinos conectados |
|---|---|---:|---|
| Linha dos Celeiros | rural | 60 | Casa, moinho, horta e silos |
| Cais do Canal | coast | 76 | Casa, terminal de barcaças, farolete e dique |
| Corredor das Fundições | industrial | 78 | Britagem, subestação, casa e terminal |
| Campus da Serra | science | 86 | Escola, radioastronomia, triagem e heliponto |
| Ramal da Reserva | genesis | 96 | Manejo, laboratório, heliponto e embarque |

São núcleos compactos de demonstração e exploração, abertos à substituição de lotes mediante acordo. Não equivalem aos grandes complexos da branch de conteúdo. As duas paradas de carga de cada eixo atendem a uma via reta de 89 trilhos de vagonete. O jogador fornece vagonetes e tração. Pista contínua de nove blocos, travessias em nível, iluminação, canal com apoios ou galeria ferroviária coberta. Sem busca de vizinhos, ticket, teleporte imposto, geração de entidade móvel ou tarefa permanente por tick. O layout é local. Não há ligação automática de cidades distantes.

## Relevo e distribuição

Os terrenos existentes vêm do gerador já integrado. Foram encontrados 78 biomas Regions Unexplored, 69 Biomes O’ Plenty e 16 BloomingNature. Biolith descartou relações cíclicas na ordenação de vegetação do BloomingNature com outros recursos. Não há garantia de que toda planta apareça. Deeper Oceans, Hybrid Aquatic, estruturas oceânicas, cavernas vanilla e Alex’s Caves foram mantidos. Nullscape continua no End. Terralith permanece excluído por relevo abrupto e diluição de superfícies planas e Incendium pela avaliação anterior de versão alpha. Não foi instalado outro gerador.

tools/f19/landscapes.py amplia as tags de 12 estruturas em oito grupos. Campos e pradarias recebem hangares e estações, vales recebem vilas, bordas de cânions e terrenos vulcânicos recebem mineração, geotermia e tundra recebem ciência, rios recebem barragens e florestas altas recebem bunkers. Litorais e trópicos têm distribuições próprias. Conservados os geradores de montanhas, gelo, arquipélagos, cavernas e oceanos. Mantidas as regras originais de fundo oceânico e alturas orbitais. Um registro de bioma não comprova a frequência observada.

As regiões novas usam jigsaw rígido, profundidade 2 e raio 64. Ancoragem por WORLD_SURFACE_WG, piso da peça central na camada 4, deslocamento −5, adaptação beard_thin e fundação. Encaixes nivelados em quatro lados de lote, com volumes disjuntos e vão livre. Exclusão de oito chunks de aldeias nas quatro famílias continentais. Na costa a âncora é de praia. Os tanques e diques locais não garantem canal navegável até o oceano. Uma tag verifica o ponto de partida, não a declividade de toda a área. Não há teste global de colisão contra construções de outros mods. Em falésias, vegetação alta ou fronteiras de rio, verificar cortes, contato dos apoios e acessos. Não usar /place como evidência de habitat natural.

## Registro e manutenção

1. Ler FASE19_CONTRACT.md. Os dados físicos vivem em pack/kubejs/data/ascension. As fichas de pack/structures/f19 complementam o manifesto legado. Tags em disco são a fonte para distribuição. O gerador legado reaplica as extensões durante futura regeneração. Não o executar sobre produção paralela.
2. Depois de importar os registros locais, `python3 tools/f19/regions.py` recompila somente os modelos p19_link e aciona o registro global das fichas disponíveis. `python3 tools/f19/landscapes.py` adiciona biomas de forma idempotente. `python3 tools/f19/catalog.py --write` integra modelos entregues sem recriar seus NBT. Sem --write a ferramenta exige correspondência do registro existente. A lista de materiais e o índice ficam em dist/p19/catalog.json.
3. Rodar `python3 tests/phase19/check.py`, `python3 tests/phase19/audit.py` e `python3 tools/visualizador/build.py`. O visualizador lê também as fichas novas. A imagem local de cada face é uma aproximação. As superfícies especiais usam os próprios arquivos do mod, inclusive JARs internos. Forma real, luz, animação e orientação final exigem cliente.
4. Depois de salvar a amostra natural, conferir com `python3 tests/phase19/save.py dist/p19/server/regions19 2128 -2624 ascension:p19_link_rural`. O leitor é para estes ramais em chunks Anvil zlib completos da versão alvo. Em outra seed usar as coordenadas do novo início. O teste lê o disco e não gera terreno.

## Evidência e limites de desempenho

Core de teste em dist/p19/server, porta local aleatória, Java 21 ARM64 e heap de 2 a 7 GiB, seed 190519. O servidor com os cinco registros iniciou em 18,003 s após o mundo base. A consulta rural levou 415 ms e a industrial 225 ms. Nenhum comando de colocação foi usado. Chunky gerou 225 chunks em 44 s ao redor de 2128 −2624. Cinco peças completas, piso absoluto 68 e trilhos em 69. Região industrial localizada em 3056 96, sem confirmar a montagem em disco. As demais foram verificadas no catálogo e montagem offline.

Na reabertura de 19,355 s, foram temporariamente ativados e liberados 42 chunks da área. Permaneceram os quatro baús Lootr com as referências originais, 89 trilhos contínuos, dois moinhos e oito depósitos Create. Entidades de bloco passaram de 133 para 65 após resolver temporários. O pico no minuto do carregamento em lote foi 12.467,7 ms, com 16,57 TPS no minuto. Nos dez segundos finais houve 20 TPS, p95 11,7 ms e máximo 17,3 ms. A amostra inclui inicialização de outros mods e diagnóstico. Não atribuir a pausa exclusivamente aos modelos. Evitar ativação em massa, geração distante simultânea e testes de cliente mais servidor na mesma máquina de 16 GB. Não aumentamos heap nem limites de claims.

A confirmação natural vale para o ramal rural. Os últimos ajustes de mobiliário nos outros lotes, a rampa e a normalização de propriedades foram verificados offline. Faltam viagens em veículo, montagem automática, duas contas, ensaio de voo com DH, amostra costeira e medições com o conteúdo integrado.
