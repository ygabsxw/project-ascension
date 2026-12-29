# Veículos e espaço na versão 0.9.0

## Oficina e rotas

Abra **Engenharia Create & Veículos → Oficina de veículos**. As seis missões são opcionais e ficam ao lado dos tutoriais detalhados de aerodinâmica, trens, barcos e submarinos. Em cada rota, teste primeiro com veículo leve, depois acrescente carga. Use o Ponder das peças e confirme o consumo e os fluidos no JEI. As plantas de fase 12 oferecem caminhonete, avião, cargueiro e submarino. A oficina acrescenta vagão de minério, catamarã de resgate e dirigível cargueiro. A biblioteca `Ascension - Plantas.txt` acompanha o cliente com materiais, montagem e recuperação. Cada casco precisa dos seus controles, propulsão e montagem no jogo.

- **Terra e ferrovia.** Use Offroad entre a mina e o terminal. Faça o percurso de ida e volta antes de carregar. No pátio, descarregue num depósito e use horários do Create entre terminais para o transporte recorrente.
- **Costa e abismo.** Leve suprimentos pelo High Seas e deixe uma embarcação com âncora na superfície. Teste o lastro do Deep Seas em pares, encha a reserva de oxigênio e defina um ponto de emersão. Se perder energia no mergulho, emerja e procure o ponto de encontro com o traje de reserva.
- **Aéreo.** Comece com hélices do Aeronautics e pista livre. O Propulsion: Simulated acrescenta motores a fluido e controle de atitude. Flight Control acrescenta controle por mouse, orientação e altitude. Teste RPM, sentido e simetria com margem de combustível. Anote a última posição e desmonte depois de parar. Se um veículo desaparecer à distância, confira a última posição antes de montar outro.
- **Órbita e planetas.** A campanha usa os foguetes por tier de Ad Astra. Giselle acrescenta equipamentos como Fuel Loader e Oxygen Can. Leve traje, plataforma, combustível de volta e reservas de oxigênio. Confira permissões antes de pousar ou alterar terreno. Em caso de resgate, use rota já descoberta e uma base segura da equipe. A estação abandonada da fase 12 exige meios de chegada e saída próprios.
- **Proteção e desempenho.** AeroClaims usa FTB Teams e FTB Chunks. Preserve o limite inicial de 12 chunks ativos por equipe. Monte, ligue motores e desmonte em área de teste própria. Big Cannons é atividade opcional e vem configurado sem destruição de terreno por projéteis. Os propulsores têm limite de velocidade configurado em 30. Para visualizar veículos a distância, compare o mesmo trajeto em Visual com DH e SSRD, em Core com SSRD, e em Fallback com cliente e servidor correspondentes.

## Laboratório Cosmonautics

Importe `project-ascension-0.9.0-cosmonautics.mrpack` numa instância separada ou use o servidor do mesmo perfil. O laboratório inclui Create, Aeronautics, Sable, Cosmonautics, componentes básicos e um capítulo próprio com montagem de foguete físico, espaço profundo e Lua. Comece em um mundo novo. O arquivo de servidor aponta para `cosmonautics-lab`. Para recriar os arquivos de distribuição, execute `python3 tools/pack.py --profile cosmonautics build`.

A análise da versão 26.12.310 encontrou dimensões próprias e o método público `SubLevelWarper.WarpSubLevel`. O código salva a planta, cria outro sublevel, remapeia identificadores de entidades e remove a origem. A assinatura e o fluxo analisado não oferecem transação persistente nem contrato de reversão para uma troca de dimensão entre dois mods. A configuração `universe_planets` permite ligar dimensões, mas isso não aplica os tiers, a lógica de pouso, o oxigênio ou o combustível de Ad Astra. O laboratório mantém as viagens nativas do Cosmonautics. Uma ponte para a campanha teria de garantir destinação livre, autorização de claims, retomada após desconexão e integridade de passageiros, inventários e orientação antes de substituir essa separação.

## Seleção de mods

Os arquivos integrados usam a plataforma 1.21.1, NeoForge 21.1.269 e Java 21. O lock registra arquivos fixados, lados, dependências do catálogo e hashes, e o catálogo registra a licença de cada projeto. A verificação incluiu as faixas obrigatórias relevantes nos JARs. Os 226 JARs da base 0.8.0 permanecem com os hashes originais.

| Decisão | Projeto | Motivo |
|---|---|---|
| Integrado | [Big Cannons 5.11.7 + Ritchie's Projectile Library 2.1.2](https://modrinth.com/mod/create-big-cannons) | Defesa opcional. Proteção de terreno configurada e sem requisito de PvP. |
| Integrado | [Ultimate Factory 2.2.4](https://modrinth.com/mod/create-ultimate-factory) | Processos de pedra, corais, calcita e outros materiais. O pacote desabilita as rotas automáticas que competem com exploração ou progressão, como netherita da trituração de tijolos, tufos em massa, recursos do End, redstone adicional e compactação de rochas que retornam metal na trituração. |
| Integrado | [Mechanical Extruder 2.2.2 + Mechanicals Lib 1.1.6](https://modrinth.com/mod/create-mechanical-extruder) | Geração de blocos comuns. Desativados asurine, crimsite, ochrum, veridium e rotas de netherrack, obsidiana e end stone para não criar ciclos de minério ou atalhos de dimensão. |
| Integrado | [Central Kitchen 2.6.2](https://modrinth.com/mod/create-central-kitchen) e [Bitterballen 1.1.2](https://modrinth.com/mod/create-bitterballen) | Automação alimentar com Farmer’s Delight, Dragons Plus e Create. |
| Integrado | [Bells & Whistles 0.4.7](https://modrinth.com/mod/bellsandwhistles) e [Interiors 0.6.1](https://modrinth.com/mod/interiors) | Acabamento ferroviário e assentos de passageiros. |
| Integrado | [Propulsion: Simulated 2.1](https://modrinth.com/mod/create-propulsion-simulated) e [Flight Control 0.9.1](https://modrinth.com/mod/create-flight-control) | Port para Sable e controles no mesmo motor físico. Offroad e Simulated já vêm dentro de Aeronautics. Synaxis e Sable Schematic API são opcionais no JAR do Flight Control. |
| Integrado | [Ad Astra: Giselle Addon 8.1](https://modrinth.com/mod/ad-astra-giselle-addon) | Usa Ad Astra, Common Storage Lib e Resourceful Config presentes. |
| Experimental | [Cosmonautics 26.12.310](https://modrinth.com/mod/micg1iTH/version/ra9FEsE4) | Perfil isolado com dimensões Rocketnautics e Dimensional Sable 1.0.5. Licença GPL v3 no manifesto do projeto. |
| Substituído | [Numismatics 1.1.0](https://modrinth.com/mod/numismatics) | Tem arquivo alvo. Lightman's Currency já cobre comércio e moeda, sem exigir uma segunda economia. |
| Substituído | [Dreams & Desires 2.3a](https://modrinth.com/mod/JmybsfWs) | Beta tem faixa Create 6.0.9–6.1.0 e sobrepõe ventiladores, geração mineral e linhas de processamento à combinação de Create, TFMG, Extruder e Ultimate Factory. O pacote mantém a seleção de processos revisada. |
| Incompatível no alvo verificado | [Ad Astra: Extra Additions](https://modrinth.com/mod/ad-astra-extra-additions) | A API oficial não apresentou versão 1.21.1 NeoForge. Giselle e Ad Astra: Planets cobrem equipamentos e exploração adicional. |
| Adiado | [Immersive Aircraft 1.8.0](https://modrinth.com/mod/immersive-aircraft) e [Man of Many Planes 0.2.3](https://modrinth.com/mod/man-of-many-planes) | Há releases alvo. Aeronautics com as plantas iniciais cobre a opção de transporte e mantém a montagem física como parte do gameplay. |
| Adiado | [Advanced Rocketry: Beyond 1.3.2](https://www.curseforge.com/minecraft/mc-mods/advanced-rocketry-beyond/files/all) | Rota independente NeoForge para foguetes e estações. Repetiria os destinos e a progressão espacial já cobertos. |
| Incompatível com o laboratório fixado | [Aeronauten 0.2.0-alpha6c](https://modrinth.com/mod/create-aeronauten) | Requer Dimensional Sable 1.1.0 ou superior. Cosmonautics integra 1.0.5. |
| Incompatível com a pilha fixa | [Interactive e Valkyrien Skies](https://valkyrienskies.org/wiki/How_to_install_addons) | A trilha documentada do Interactive requer Create 0.5.1.j com VS2. O projeto não precisa de um segundo motor físico para as rotas desta fase. |
| Referência | Create Astral | Modpack para 1.18.2 Fabric. |

## Correções de compatibilidade

- **Garnished.** Oito sequências no namespace original preservam o produto, os passos, as quantidades e o ID. O ingrediente fluido mudou para os formatos `neoforge:single` e `neoforge:tag` usados pelo Create bloqueado. São elas champion omelette, cookie de macadâmia, ender dragon egg, mistura de caju fermentada, muesli, nutty melody, sanduíche de amendoim e cinder, e tophet brew.
- **Sable e Copycats+.** O seletor direto de `copycats:copycat_catwalk` foi substituído por uma tag de bloco opcional. A versão instalada não registra esse bloco e a tag fica vazia. Preserva as propriedades declaradas caso o bloco apareça numa atualização futura. Os outros Copycats preservam as propriedades próprias.
