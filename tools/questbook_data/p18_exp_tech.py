"""Fase 18.3: guias de tecnologia que faltavam (Mekanism, Modern Industrialization e Oritech).

Só entram máquinas e peças que o livro ainda não explicava. Quantidades lidas das receitas e dos manuais dos JARs do lock.
"""
from questbook_data.p18_common import N, tree_chapter


def _mek_workshop() -> list[dict]:
    return [
        N("p18te_mk01", "Os Metais do Mekanism", "Ósmio, estanho e chumbo",
          """Ósmio é o metal que define o ritmo do Mekanism. Ele entra nos circuitos básicos, na bomba, nas melhorias de velocidade e em várias armaduras. Traga uma boa quantidade na primeira viagem.
          Estanho faz bronze, e chumbo faz proteção contra radiação. Muitos mods do pack usam os mesmos lingotes, então não precisa separar por mod.
          Minério bruto rende mais na máquina que na fornalha. Se ainda não tem energia, funda só o necessário para a primeira máquina e guarde o resto.""",
          "mekanism:raw_osmium*32", "p11mk_00", "40;minecraft:torch*32"),
        N("p18te_mk02", "Aço na Infusão", "Duas passagens de carvão",
          """Aço sai do Metallurgic Infuser em duas etapas. O lingote de ferro recebe carbono e vira ferro enriquecido; ele recebe carbono de novo e vira pó de aço. O pó vai para a fornalha.
          Cada etapa gasta 10 de carbono. Um pó de carvão rende 10, carvão vegetal rende 20, e a versão enriquecida rende 80. Enriquecer o carvão antes economiza muito.
          Outros mods também fazem aço, em forno próprio. Use o que você já tem; o lingote é o mesmo nas receitas.""",
          "mekanism:enriched_iron*8;mekanism:dust_steel*8", "p11mk_03", "50;minecraft:coal*16"),
        N("p18te_mk04", "Velocidade com Energia", "Melhorias em pares",
          """A melhoria de velocidade faz a máquina trabalhar mais rápido e gastar bem mais. A de energia reduz esse gasto e aumenta a reserva interna. Instale quantidades parecidas das duas.
          Elas entram por um espaço próprio na aba de melhorias. Dá para tirar depois, sem perder.
          Existe também a melhoria química, que economiza gás, e a de abafamento, que diminui o barulho. A de abafamento é a que mais agrada quem mora ao lado da fábrica.""",
          "mekanism:upgrade_speed*2;mekanism:upgrade_energy*2", "p11mk_04", "60;mekanism:alloy_infused*4"),
        N("p18te_mk05", "Energy Cube", "A bateria que você leva na mão",
          """O cubo guarda energia entre o gerador e as máquinas. Quebre e carregue: ele mantém a carga. Assim ele também abastece um acampamento por um dia.
          Os lados vêm configuráveis. Uma face recebe e outra entrega; se o cubo enche e nada liga, a saída está fechada.
          Dentro da tela há espaço para carregar ferramentas. Subir de Basic para Advanced aumenta a reserva e a velocidade de entrega.""",
          "mekanism:energy_tablet*2;mekanism:basic_energy_cube", "p11mk_01 p11mk_03", "60;minecraft:redstone*16"),
        N("p18te_mk06", "Copiar Configuração", "Um cartão para vinte máquinas",
          """Ajuste uma máquina do jeito certo e copie com o Configuration Card: agache e clique nela. Depois clique nas outras, e lados, saída automática e filtros vão junto.
          Vale para máquinas do mesmo tipo e para muitas parecidas. Em uma sala de fábricas, isso poupa meia hora de cliques.
          Refaça a cópia quando mudar a primeira. O cartão guarda uma foto, não um vínculo.""",
          "mekanism:configuration_card;~A:mekanism:configuration_copying|Copie uma configuração para outra máquina", "p11mk_03", "50;mekanism:basic_control_circuit*2"),
        N("p18te_mk07", "Bins", "Muito de um item só",
          """Um Bin guarda um único tipo de item em grande quantidade. Clique para colocar a pilha e bata para tirar. Ele mantém o conteúdo quando você o quebra.
          Funciona bem na saída de uma máquina: o que enche o Bin não ocupa baú. Uma linha deles mostra o estoque sem abrir tela nenhuma.
          Esvazie antes de mudar o item. Se um resto ficou dentro, nada diferente entra.""",
          "mekanism:basic_bin*3;~A:mekanism:simple_mass_storage|Guarde itens em um Bin", "p11mk_03", "50;minecraft:iron_ingot*8"),
        N("p18te_mk08", "Tanque Portátil", "Um balde bem maior",
          """O Basic Fluid Tank guarda líquido no lugar e na mão. Quebre cheio, leve e coloque de novo. Ele também tem um modo de balde: com ele ligado, clique para encher ou despejar.
          Dois tanques empilhados se comportam como uma coluna. Para gás existe o Chemical Tank, que funciona do mesmo modo.
          Marque o que há dentro com uma placa ou deixe sempre no mesmo lugar. Tanque de lava confundido com o de água custa caro.""",
          "mekanism:basic_fluid_tank", "p11mk_03", "50;minecraft:bucket*2"),
        N("p18te_mk09", "Bomba Elétrica", "Água, lava e água pesada",
          """A Electric Pump puxa qualquer fluido que esteja embaixo dela. Coloque sobre o lago, dê energia e ligue um tubo na saída.
          Com a melhoria de filtro, ela tira água pesada da água comum. É dela que sai o deutério da fusão, mais tarde.
          Bombear lava do Nether por tanque é um bom combustível para geradores de calor. Longe da base, use um Energy Cube para alimentar.""",
          "mekanism:electric_pump;~mekanism:upgrade_filter", "p11mk_02 p11mk_03", "70;mekanism:basic_mechanical_pipe*8"),
        N("p18te_mk10", "Fabricar por Fórmula", "Formulaic Assemblicator",
          """Esta máquina é uma bancada que sabe repetir. Monte a receita, grave em uma Crafting Formula e deixe os ingredientes entrarem por tubo.
          Ela trabalha uma receita por vez, então serve para peças que você usa sempre: circuito básico, tocha, trilho.
          A receita dela pede um Crafter. Se a sua rede digital já fabrica, você pode pular; sem rede, ela resolve cedo.""",
          "mekanism:formulaic_assemblicator;mekanism:crafting_formula", "p18te_mk02", "70;minecraft:crafter", optional=True),
        N("p18te_mk11", "Serraria de Precisão", "Seis tábuas por tronco",
          """A Precision Sawmill tira seis tábuas de cada tronco, contra quatro na bancada, e ainda solta serragem. Ela também desmonta barcos, portas e cercas em madeira.
          Serragem vira papelão e outras peças simples. Quem constrói em madeira paga a máquina em poucas pilhas.
          Ligue na saída de uma fazenda de árvores. Se você só precisa de carvão vegetal, mande o tronco direto para o forno.""",
          "mekanism:precision_sawmill;mekanism:sawdust*16", "p18te_mk02", "60;minecraft:oak_log*32"),
        N("p18te_mk12", "Mudança em Caixa", "Cardboard Box",
          """Quatro serragens fazem uma caixa. Clique com ela em um bloco, e o bloco inteiro vai para dentro, com o conteúdo. Coloque a caixa em outro lugar e abra.
          Serve para mudar baú cheio, máquina configurada e muito mais. Alguns blocos são proibidos por segurança, e a caixa avisa não funcionando.
          Teste em um baú comum primeiro. Não use em estruturas montadas, como reatores: elas desmontam.""",
          "mekanism:cardboard_box*2;~A:mekanism:moving_blocks|Mova um bloco com a caixa", "p18te_mk11", "50;minecraft:paper*8"),
        N("p18te_mk13", "Jetpack", "Voo com hidrogênio",
          """O jetpack do Mekanism queima hidrogênio. Encha no Chemical Tank ou em qualquer máquina com espaço para tanque. O medidor aparece na tela.
          Troque o modo com a tecla de modo do mod: normal, pairar e desligado. Pairar é o que salva em obras altas.
          Existe a versão com placa de armadura. Sem combustível ele não segura a queda, então leve algo para amortecer.""",
          "mekanism:jetpack;~A:mekanism:hydrogen_powered_flight|Voe com hidrogênio", "p11mk_05 p18te_mk02", "80;minecraft:feather*4"),
        N("p18te_mk14", "Pés e Pulmões", "Free Runners e máscara de mergulho",
          """Free Runners são botas elétricas. Elas gastam carga para anular a queda e fazem você subir degraus de um bloco sem pular.
          A máscara e o Scuba Tank dão ar debaixo d’água. O tanque leva oxigênio, o mesmo gás que sobra do separador.
          São baratos perto do que evitam. Carregue as botas junto com as ferramentas, no cubo de energia.""",
          "mekanism:free_runners;mekanism:scuba_mask;mekanism:scuba_tank", "p18te_mk05", "70;T:kit_exploracao"),
        N("p18te_mk15", "Obsidiana Refinada", "O material das ligas atômicas",
          """Obsidiana moída vira quatro pós. Cada pó recebe 10 de infusão de diamante e vira obsidiana refinada em pó. O Osmium Compressor transforma o pó em lingote.
          O pó enriquecido também é a infusão da Atomic Alloy e dos circuitos Ultimate. Por isso a obsidiana some rápido: faça uma fonte automática.
          O compressor aceita ósmio pelo espaço de químico. Pó de glowstone na mesma máquina vira lingote de glowstone refinada.""",
          "mekanism:osmium_compressor;mekanism:ingot_refined_obsidian*4", "p11mk_08", "90;minecraft:obsidian*16"),
        N("p18te_mk16", "Atomic Alloy", "O degrau mais caro da liga",
          """Reinforced Alloy recebe 40 de obsidiana refinada e vira Atomic Alloy. Ela aparece no Robit, nos núcleos de teleporte e em peças da Era VII.
          O circuito Ultimate usa 240 dessa mesma infusão sobre um circuito Elite. Reserve obsidiana enriquecida, que rende oito vezes mais.
          Faça oito de cada vez. Se a máquina parar no meio, veja se a infusão certa está carregada.""",
          "mekanism:alloy_atomic*8", "p18te_mk15", "90;minecraft:diamond*4"),
        N("p18te_mk17", "Atomic Disassembler", "Uma ferramenta para tudo",
          """O Atomic Disassembler cava pedra, terra e madeira e também serve de arma. Ele usa energia em vez de se gastar.
          A tecla de modo muda a velocidade. O modo mais lento economiza, e o de veio quebra o grupo inteiro de minério ligado.
          Com a bateria vazia ele quase não cava. Leve um Energy Tablet no bolso para uma recarga de emergência.""",
          "mekanism:atomic_disassembler", "p18te_mk16", "100;mekanism:energy_tablet"),
        N("p18te_mk18", "Teleporte do Mekanism", "Um portal entre bases",
          """Monte uma moldura de Teleporter Frame com o Teleporter na base e escolha uma frequência. Outra moldura na mesma frequência é o destino. A distância muda só o gasto.
          A moldura pede lingotes de obsidiana e glowstone refinadas, e o centro pede um Teleportation Core. A versão portátil leva você até qualquer portal da lista.
          Deixe energia nos dois lados. Sem carga na volta, você precisa ir a pé.""",
          "mekanism:teleporter;mekanism:teleporter_frame*9;~A:mekanism:teleporter|Atravesse um teleporte", "p18te_mk16", "100;minecraft:ender_pearl*4"),
        N("p18te_mk19", "Quatro Painéis em Um", "Advanced Solar Generator",
          """Quatro geradores solares viram um grande. Ele ocupa mais espaço no alto, precisa de céu livre e só trabalha de dia.
          O solar rende pouco no início, mas não consome nada. Combine com vento: um cobre a hora fraca do outro.
          Em base espacial ou deserto, ele é o primeiro gerador a levar. Coloque a bateria antes de ligar as máquinas noturnas.""",
          "mekanismgenerators:advanced_solar_generator", "p18te_mk05", "80;minecraft:glass*16", optional=True),
        N("p18te_mk21", "Baú Pessoal", "54 espaços só seus",
          """O Personal Chest tem 54 espaços e abre também pela mão, sem colocar no chão. Ele é uma mochila simples no meio de uma viagem.
          Quase toda máquina do Mekanism tem um cadeado na tela: pública, confiável ou privada. Em servidor, escolha confiável e adicione sua equipe.
          O Security Desk reúne essas permissões em um só lugar. Ele pede um circuito Elite, então fica para depois.""",
          "mekanism:personal_chest;~mekanism:security_desk", "p11mk_03", "50;minecraft:chest*4", optional=True),
        N("p18te_mk22", "Ver o Subsolo", "Seismic Vibrator",
          """O Seismic Vibrator faz o chão tremer. Com ele ligado, clique com o Seismic Reader no chão do mesmo chunk e veja as camadas de blocos até o fundo.
          É ótimo para decidir onde abrir uma mina ou achar uma caverna. Ele mostra uma coluna por vez; ande e repita.
          O leitor gasta a própria carga. Leve carregado e não esqueça de tirar o vibrador da obra.""",
          "mekanism:seismic_vibrator;mekanism:seismic_reader;~A:mekanism:seismic_vibrations|Leia o subsolo com o leitor", "p18te_mk05", "70;minecraft:map*2", optional=True),
        N("p18te_mk23", "Comida em Pasta", "Uma refeição que não ocupa espaço",
          """O Nutritional Liquifier transforma comida em pasta. O cantil guarda a pasta, e você bebe quando tem fome. Comida ruim também serve, sem o efeito ruim.
          Use a sobra da fazenda: batata venenosa, carne podre e pão velho. A pasta também abastece um módulo da MekaSuit.
          Encha o cantil no próprio aparelho antes de uma viagem espacial.""",
          "mekanism:nutritional_liquifier;mekanism:canteen", "p18te_mk02", "60;minecraft:bread*16", optional=True),
        N("p18te_mk24", "Paxel", "Picareta, machado e pá juntos",
          """O paxel junta três ferramentas do mesmo metal em uma. Ele abre dois espaços na barra e gasta uma durabilidade só.
          O de aço é um bom começo. Os de obsidiana refinada e de ósmio são mais fortes, e todos aceitam encantamentos de picareta.
          Encante o paxel, não as peças: a união não guarda os encantamentos das três ferramentas.""",
          "mekanismtools:steel_paxel", "p18te_mk02", "60;minecraft:experience_bottle*4", optional=True),
        N("p18te_mk25", "Armadura Refinada", "Obsidiana para lutar, glowstone para o Nether",
          """A armadura de obsidiana refinada protege mais que a de netherita e serve até a MekaSuit chegar. Ela gasta muitos lingotes, então comece pelo peitoral.
          A de glowstone refinada brilha e acalma os piglins, como a de ouro. Uma peça já basta para passear no Nether.
          As duas usam bancada comum. Coloque Remendo assim que puder, porque reparar sai caro.""",
          "mekanismtools:refined_obsidian_chestplate;~mekanismtools:refined_glowstone_boots", "p18te_mk15", "90;minecraft:golden_apple*2", optional=True),
        N("p18te_mk27", "Rádio de Bolso", "Mekanism Additions",
          """O Walkie-Talkie leva sua voz a quem está no mesmo canal. Escolha o canal com o aparelho na mão e segure o botão de usar para falar.
          O mesmo mod traz balões, plásticos coloridos e painéis que brilham sem gastar energia. São bons para sinalizar corredor e pista de pouso.
          Os plásticos nascem do HDPE. Deixe a decoração para depois da primeira linha de plástico.""",
          "mekanismadditions:walkie_talkie*2", "p11mk_03", "50;T:pacote_decoracao", optional=True),
    ]


def _mek_chemistry() -> list[dict]:
    return [
        N("p18te_mq01", "Torre de Evaporação", "Sal e lítio com o calor do sol",
          """A Thermal Evaporation Plant é uma torre oca com um controlador e válvulas. Água entra, e o calor a transforma em salmoura: 10 de água para 1 de salmoura.
          Uma segunda torre repete o processo e tira lítio da salmoura, na mesma proporção. Sol, clima quente e aquecedores aceleram.
          Só pode haver um controlador por torre. Uma torre alta guarda mais e aquece melhor que uma larga e baixa.""",
          "mekanism:thermal_evaporation_controller;mekanism:thermal_evaporation_block*16;mekanism:thermal_evaporation_valve*2", "p11mk_08", "90;minecraft:copper_ingot*16"),
        N("p18te_mq02", "Cloro e Ácido", "O gás das quatro partes",
          """Passe salmoura no separador: 10 de salmoura dão 1 de sódio e 1 de cloro. No Chemical Infuser, cloro e hidrogênio formam cloreto de hidrogênio.
          Esse gás alimenta a Chemical Injection Chamber, que tira quatro fragmentos de cada bloco de minério. O caminho continua pela purificação.
          Para testar, coloque sal no espaço de químico: cada um rende 2 mB. Quem opera pouco pode ficar só com isso.""",
          "mekanism:chemical_infuser;mekanism:chemical_injection_chamber", "p18te_mq01 p11mk_06", "100;minecraft:redstone*32"),
        N("p18te_mq03", "Ácido Sulfúrico", "Três passos e bastante enxofre",
          """O Chemical Oxidizer queima enxofre e gera dióxido. O Chemical Infuser junta oxigênio e faz trióxido, depois junta vapor de água e faz ácido sulfúrico.
          O vapor de água sai do Rotary Condensentrator, que vira líquido em gás e gás em líquido. É ele também que liquefaz hidrogênio e etileno.
          O ácido serve à cadeia de cinco vezes e ao urânio. Enxofre cru no espaço de químico rende 2 mB, bom só para um teste.""",
          "mekanism:chemical_oxidizer;mekanism:rotary_condensentrator;mekanism:dust_sulfur*8", "p11mk_05", "100;minecraft:gunpowder*8"),
        N("p18te_mq04", "Chapa de HDPE", "Plástico duro, peça de armadura",
          """Um Substrate com 50 mB de etileno líquido e 10 mB de oxigênio vira uma pastilha de HDPE. A pastilha vira chapa e vareta.
          HDPE entra nos módulos, no ativador solar, no SPS e nas asas resistentes. O etileno precisa estar líquido, e isso é trabalho do Rotary Condensentrator.
          Erro comum: ligar o tubo de gás na câmara e não entender a parada. Este passo pede fluido.""",
          "mekanism:hdpe_sheet*4", "p11mk_07 p18te_mq03", "90;mekanism:substrate*4"),
        N("p18te_mq05", "Matriz de Indução", "Capacidade e vazão são coisas separadas",
          """A Induction Matrix é uma caixa que vira bateria. As células guardam energia; os provedores definem quanto entra e sai por tick.
          Muita célula com um só provedor vira um lago com torneira pequena. Comece com uma caixa pequena, uma célula e dois provedores.
          As duas peças pedem pó de lítio. Clique na porta com o Configurator para escolher entrada ou saída.""",
          "mekanism:induction_casing*16;mekanism:structural_glass*8", "p18te_mq01 p18te_mk05", "110;mekanism:energy_tablet*2"),
        N("p18te_mq06", "Tanque Dinâmico", "Um tanque do tamanho que você quiser",
          """O Dynamic Tank é uma caixa fechada de blocos próprios, com válvulas na parede. Ele guarda um líquido ou um gás, e cresce junto com o volume.
          Vidro estrutural pode substituir as faces, então dá para ver o nível. As arestas precisam ser do tanque.
          Use perto de reatores e refinarias. Antes de desmontar, esvazie: o conteúdo não cabe no seu bolso.""",
          "mekanism:dynamic_tank*16;mekanism:dynamic_valve*2", "p11mk_02 p18te_mk02", "80;minecraft:glass*16", optional=True),
        N("p18te_mq07", "Urânio até o Combustível", "A linha antes do reator",
          """Enriqueça o lingote de urânio para obter Yellow Cake e leve ao Chemical Oxidizer para virar óxido. Fluorita com ácido sulfúrico vira ácido fluorídrico. Os dois juntos formam hexafluoreto.
          A Isotopic Centrifuge transforma esse gás em combustível físsil. Guarde em um tanque longe do reator e ligue só quando for testar.
          A linha não irradia, mas o resíduo do reator, sim. Monte a parte do resíduo antes de entregar a primeira gota.""",
          "mekanism:yellow_cake_uranium*8;~A:mekanism:yellow_cake|Produza Yellow Cake", "p18te_mq03", "110;T:pecas_engenharia"),
        N("p18te_mq08", "Roupa de Proteção", "Antes de qualquer resíduo",
          """O traje Hazmat bloqueia a radiação quando as quatro peças estão no corpo. Falta uma, a proteção cai. É feito de chumbo e corante laranja, bem barato.
          O contador Geiger mede o lugar; o dosímetro mede você. Clique com cada um antes e depois de trabalhar.
          Guarde um traje ao lado do reator e outro na saída. No susto ninguém lembra em qual baú ficou.""",
          "mekanism:hazmat_mask;mekanism:hazmat_gown;mekanism:hazmat_pants;mekanism:hazmat_boots", "p11mk_00", "80;mekanism:ingot_lead*8"),
        N("p18te_mq09", "Caldeira e Sódio", "Para reatores que esquentam demais",
          """O sódio carrega mais calor que a água. O reator devolve sódio superaquecido, e a Thermoelectric Boiler usa esse calor para ferver água.
          A caldeira tem uma parte de água embaixo, com aquecedores, e uma de vapor em cima, separadas por dispersores. O sódio frio volta para o reator.
          Fica maior e mais cara que água direta. Vale quando você quer subir a taxa de queima com margem de segurança.""",
          "mekanism:boiler_casing*16;mekanism:boiler_valve*2;mekanism:superheating_element*2", "p11mn_01 p18te_mq02", "120;minecraft:iron_ingot*16", optional=True),
        N("p18te_mq10", "Bancada de Módulos", "Onde a armadura ganha funções",
          """A Modification Station põe e tira módulos da MekaSuit e da Meka-Tool. Sem ela, a armadura é só uma casca com bateria.
          Todo módulo parte de uma Module Base, feita de HDPE, estanho e bronze. Faça várias e decida depois.
          Um módulo pode ter níveis: colocar mais de um igual aumenta o efeito e o gasto. Comece por energia e recarga, e só depois velocidade.""",
          "mekanism:modification_station;mekanism:module_base*4", "p18te_mq04 mek_polonium", "120;mekanism:hdpe_sheet*2"),
        N("p18te_mq11", "QIO Ligado às Máquinas", "Importar, exportar e reagir",
          """O QIO Importer coloca no estoque o que está no bloco encostado. O Exporter tira, com filtro. Os dois precisam estar na mesma frequência do Drive Array.
          O adaptador de redstone acende quando um item passa da quantidade escolhida. Com ele você liga a mina quando o ferro baixa.
          Não ponha importador em uma máquina com ingredientes ainda dentro. Encoste na saída ou use filtro.""",
          "mekanism:qio_importer;mekanism:qio_exporter;~mekanism:qio_redstone_adapter", "p11mk_12", "110;minecraft:ender_pearl*4", optional=True),
    ]


def _mi_steam() -> list[dict]:
    return [
        N("p18te_mi01", "Argila Refratária", "Tijolo moído que aguenta o fogo",
          """Moa tijolos no Forge Hammer para fazer pó de tijolo. Na bancada, dois pós e duas bolas de argila rendem três de argila refratária. Asse, junte quatro tijolos e você tem um bloco.
          O processo fica mais barato com um martelo na mão ou com as máquinas a vapor. No misturador, a mesma mistura rende quatro em vez de três. Faça só o necessário no primeiro dia.
          Uma boa margem de rio tem argila de sobra. Leve uma pá com Fortuna se tiver.""",
          "modern_industrialization:fire_clay_bricks*8", "p11mi_00", "50;minecraft:clay_ball*32"),
        N("p18te_mi02", "Broca a Vapor", "Uma mina de 3×3 no começo do jogo",
          """A Steam Mining Drill abre um túnel de 3×3. Ela leva água e um combustível de fornalha, e o próprio aparelho faz o vapor.
          Pede três diamantes, então não é a primeira ferramenta. Em troca, limpa espaço para a fábrica em minutos.
          Leve um balde e uma pilha de carvão. Quando ficar lenta, está sem um dos dois.""",
          "modern_industrialization:steam_mining_drill", "p18te_mi01", "70;minecraft:coal*32", optional=True),
        N("p18te_mi03", "Barril e Tanque de Bronze", "Guardar sem baú",
          """O barril guarda muito de um item, e o tanque guarda um fluido. Os dois usam oito chapas de bronze e mantêm o conteúdo quando quebrados.
          Um tanque entre a caldeira e as máquinas aguenta os momentos de pico. Um barril na saída evita que a linha pare por falta de espaço.
          Cada metal melhor aumenta a capacidade. Comece com bronze onde o volume é pequeno.""",
          "modern_industrialization:bronze_barrel;modern_industrialization:bronze_tank", "p11mi_02", "50;minecraft:barrel*2"),
        N("p18te_mi04", "Melhoria de Aço", "Aproveite a máquina que já existe",
          """Clique com o Steel Upgrade em uma máquina de bronze e ela vira de aço. O que estava dentro e as saídas continuam iguais.
          A de aço trabalha no dobro da velocidade e aceita receitas de até 4 por tick, contra 2 da de bronze.
          Melhore primeiro a que forma fila: em geral o compressor. Mais máquinas de aço também pedem mais vapor, então olhe a caldeira.""",
          "modern_industrialization:steel_upgrade*2;~A:modern_industrialization:used_steel_upgrade|Use a melhoria em uma máquina", "p11mi_03", "70;modern_industrialization:steel_ingot*4"),
        N("p18te_mi05", "Empacotar e Separar", "Packer, moldes e cabos",
          """O Packer junta peças: nove pepitas em um lingote, dois lingotes em um lingote duplo. Um molde dentro dele decide o que sai.
          Ele também veste o fio com borracha para fazer cabo. O Unpacker faz o contrário e desmonta máquinas e portas.
          O molde não se gasta. Se a receita certa não sai, há dois resultados possíveis e falta o molde.""",
          "modern_industrialization:steel_packer;~modern_industrialization:steel_unpacker", "p11mi_03", "60;minecraft:iron_ingot*8"),
        N("p18te_mi06", "Lixeira", "Para o subproduto que ninguém quer",
          """A lixeira do Modern Industrialization apaga itens e fluidos que chegam por tubo. Leva oito chapas de aço e um balde de lava.
          Ela mantém a linha andando quando um subproduto não tem uso. Creosoto antes da química é um bom exemplo.
          Coloque um tanque antes dela e deixe só o excesso passar. Você vai querer aquele creosoto de volta quando precisar de lubrificante.""",
          "modern_industrialization:trash_can", "p11mi_03", "40;minecraft:lava_bucket", optional=True),
        N("p18te_mi07", "Caldeira Solar", "Vapor sem carvão",
          """A Solar Boiler, do Extended Industrialization, faz vapor com luz do sol. Ela rende metade da caldeira comum do mesmo metal e não consome combustível.
          Com água comum ela acumula calcário e perde até 33% do rendimento. Limpe com um machado ou use água destilada.
          Precisa de céu livre em cima e para à noite. Duas delas economizam o carvão que iria para uma máquina leve.""",
          "extended_industrialization:bronze_solar_boiler", "p11mi_01", "60;minecraft:glass*8", optional=True),
        N("p18te_mi08", "Dobradeira", "Chapas curvas e anéis",
          """A Bending Machine transforma uma chapa em chapa curva e uma vara em anel. As duas peças aparecem em rotores, tanques e canos.
          No martelo, uma chapa curva gasta mais metal ou desgasta a ferramenta. A máquina faz com uma chapa só.
          Ponha logo depois do compressor. Um tubo com filtro separa o que segue plano do que vai ser curvado.""",
          "extended_industrialization:bronze_bending_machine", "p11mi_02", "60;minecraft:copper_ingot*12"),
        N("p18te_mi09", "Fazendeiro a Vapor", "Uma lavoura em estrutura",
          """O Steam Farmer é uma estrutura com terra em volta. Ele ara, planta e colhe, e mantém a terra úmida quando recebe água. Gasta 32 por tick de vapor.
          Coloque sementes ou mudas na porta de entrada. Para árvores, desligue o arado e a água na configuração da forma.
          Trave as saídas em tronco e muda para descartar o resto. A versão elétrica gasta 64 e aceita fertilizante líquido.""",
          "extended_industrialization:steam_farmer;extended_industrialization:steel_combine", "p18te_mi04", "90;minecraft:wheat_seeds*32"),
        N("p18te_mi10", "Composto e Esterco", "O resto da fazenda vira adubo",
          """O Waste Collector fica embaixo dos animais e recolhe o esterco líquido. O Composter mistura isso com farinha de osso e outros restos e faz adubo.
          O adubo melhora a lavoura do Farmer elétrico e entra em fertilizantes mais fortes. É um bom uso para semente e folha em excesso.
          Coloque o coletor no piso do curral. Sem animais em cima, ele não trabalha.""",
          "extended_industrialization:bronze_composter;extended_industrialization:bronze_waste_collector", "p11mi_02", "60;minecraft:bone_meal*16", optional=True),
        N("p18te_mi11", "Comida Enlatada", "Latas para a viagem",
          """A Canning Machine coloca comida em latas de estanho. A lata empilha, não ocupa a mesa e serve para qualquer refeição que você tenha em excesso.
          Faça as latas com chapas curvas de estanho. A máquina também enche e esvazia recipientes de fluido.
          Uma pilha de latas na nave resolve a semana. Troque o item da linha conforme a colheita.""",
          "extended_industrialization:steel_canning_machine;extended_industrialization:tin_can*16", "p18te_mi08 p11mi_03", "60;T:kit_exploracao", optional=True),
        N("p18te_mi12", "Quatro Poções por Vez", "Brewery",
          """A Brewery faz as receitas do suporte de poções, sempre quatro por vez. Em vez de pó de blaze, ela usa Blazing Essence, um milibalde por rodada.
          Um cano com água e uma caixa de ingredientes já formam a linha. Cada etapa da poção é uma rodada, como no suporte comum.
          É a companheira do Electric Beacon, que consome poções. Para uso próprio, o suporte comum basta.""",
          "extended_industrialization:steel_brewery", "p11mi_03", "70;minecraft:blaze_powder*4", optional=True),
    ]


def _mi_electric() -> list[dict]:
    return [
        N("p18te_me01", "Borracha para Cabos", "O que falta entre o fio e a máquina",
          """Fio nu não vira cabo: ele precisa de seis folhas de borracha para cada três fios. A borracha sai do misturador, com papel e óleo sintético.
          O óleo sintético vem de pó de coque com água. Se você já tem petróleo ou látex de outro mod, veja no JEI qual rota é mais curta.
          Produza em lote grande. Cascos, transformadores e linhas novas comem borracha o tempo todo.""",
          "modern_industrialization:rubber_sheet*24", "p11mi_03", "60;minecraft:paper*32"),
        N("p18te_me02", "Tensões e Transformadores", "Cinco para um",
          """Cada cabo carrega uma tensão. Estanho, cobre e prata levam a baixa; Electrum e cuproníquel levam a média. Cabos de tensões diferentes não se ligam.
          O transformador muda de uma para outra na razão de cinco para um. Há um modelo que sobe e outro que desce, e o lado certo aparece na dica.
          Mande longe na tensão alta e baixe perto das máquinas. Isso evita uma parede de cabos grossos.""",
          "modern_industrialization:tin_cable*16;modern_industrialization:lv_mv_transformer", "p18te_me01 p11mi_05", "80;modern_industrialization:rubber_sheet*6"),
        N("p18te_me03", "Montadora", "A máquina que faz as outras",
          """A Assembler monta motores, circuitos, cascos e portas. Ela pede quatro braços robóticos e duas esteiras, e devolve o investimento na primeira semana.
          O guia do mod aconselha automatizar nesta ordem: motor, pistão, braço, esteira, circuito analógico e casco básico.
          Deixe uma montadora fixa por peça, com a saída travada. Trocar a receita na mão gasta mais do que uma segunda máquina.""",
          "modern_industrialization:assembler;modern_industrialization:robot_arm*4", "p18te_me02", "110;modern_industrialization:motor*2"),
        N("p18te_me04", "Fio Fino e Ímã", "Wiremill e Polarizer",
          """A Wiremill puxa chapa em fio e fio em fio fino. O Polarizer magnetiza varas e fios. As duas alimentam motores e bobinas.
          São pequenas e baratas, mas uma delas parada trava a montadora inteira. Encoste as duas na linha do motor.
          Quando a receita pedir uma peça “magnética”, é o Polarizer que falta.""",
          "modern_industrialization:electric_wiremill;modern_industrialization:polarizer", "p18te_me02", "80;minecraft:copper_ingot*16"),
        N("p18te_me05", "Baterias da Rede", "Guardar energia fixa e no bolso",
          """O LV Storage Unit fica no meio do cabo e guarda energia. Ele tem uma face de saída; gire com a chave se a energia não segue.
          A Portable Storage Unit leva carga com você, mas chega vazia. Clique nela com baterias para dar capacidade, depois clique em uma unidade fixa para carregar.
          Tirar uma bateria faz perder a carga que não cabe mais. Descarregue antes de reorganizar.""",
          "modern_industrialization:lv_storage_unit;~modern_industrialization:portable_storage_unit", "p18te_me02", "80;modern_industrialization:redstone_battery*2"),
        N("p18te_me06", "Lubrificante", "Aceleração comprada em balde",
          """Máquinas elétricas começam devagar e aceleram trabalhando. Vinte e cinco milibaldes de lubrificante adiantam um passo dessa aceleração.
          Ele sai de creosoto com redstone, e creosoto você já tem no Coke Oven. Clique na máquina com o recipiente na mão.
          Use em receita longa e única. Em linha contínua a máquina chega ao máximo sozinha. O limite é 32 por tick nas comuns e 128 nas estruturas.""",
          "modern_industrialization:lubricant_bucket", "p11mi_05", "70;minecraft:redstone*32"),
        N("p18te_me07", "Baú que Sabe Configurar", "Configurable Chest e cartão",
          """O Configurable Chest tem espaços travados e saída automática, como uma máquina. Serve de parada entre duas linhas, com cada item no seu lugar.
          O cartão de configuração copia as regras de um tubo para outro. Na mão secundária, ele já aplica tudo nos tubos que você coloca.
          O mesmo cartão disfarça tubo de outro bloco. Fica bonito em parede de fábrica.""",
          "modern_industrialization:configurable_chest;modern_industrialization:config_card", "p18te_me03", "70;minecraft:hopper*2", optional=True),
        N("p18te_me08", "Química de Bancada", "Centrífuga e Electrolyzer",
          """A Centrifuge separa pós e fluidos pelo peso, e o Electrolyzer separa com eletricidade. Boa parte da química do mod passa por uma das duas.
          As duas pedem um circuito eletrônico. Cada uma tem várias saídas; esvazie todas, até as que você não quer.
          Trave as saídas na tela, para um resto não ocupar o espaço errado. Uma lixeira por linha basta.""",
          "modern_industrialization:centrifuge;modern_industrialization:electrolyzer", "p11m2_01", "110;modern_industrialization:large_pump"),
        N("p18te_me09", "Alumínio", "Da bauxita ao casco avançado",
          """A bauxita vem da pedreira a vapor com broca de aço. No Electric Blast Furnace, cada bloco de bauxita vira um lingote, e cada pó vira uma pepita.
          São nove pós por lingote, então a conta cresce rápido. Broca da sonda de petróleo, tanques e ferramentas a diesel usam alumínio.
          Se a pedreira não entrega bauxita, confira a broca. A de bronze traz só os metais comuns.""",
          "modern_industrialization:aluminum_ingot*32", "p11m2_01", "110;T:pecas_engenharia"),
        N("p18te_me10", "Caldeira Grande", "256 de vapor por tick",
          """A Large Steam Boiler queima combustível oito vezes mais rápido e entrega 256 de vapor por tick quando quente. Combustível sólido rende o dobro nela.
          Vá sempre no máximo: se a demanda cai, 80% do calor que sobra se perde. Uma casa pequena não precisa dela.
          São uma camada de casco térmico e três de tijolo com bronze. As portas ficam só na camada de baixo.""",
          "modern_industrialization:large_steam_boiler", "p11m2_00", "100;minecraft:coal_block*4"),
        N("p18te_me11", "Tanque Grande", "64 baldes por bloco",
          """O Large Tank guarda 64 baldes por bloco da estrutura, contando as paredes. Você escolhe o tamanho pela tela do controlador.
          Só tubos entram nele, pelo controlador ou pelas portas próprias. Clique em uma porta para abrir a mesma tela.
          Nunca quebre o controlador com fluido dentro: tudo se perde. Marque-o com uma placa, porque isso acontece.""",
          "modern_industrialization:large_tank", "p18te_me03", "80;minecraft:oak_sign*4", optional=True),
        N("p18te_me12", "Ferramentas a Diesel", "Perfurar, cortar e voar",
          """A Diesel Mining Drill substitui picareta e pá. Quanto melhor o combustível, mais rápido ela cava. Agache e clique para trocar entre Toque de Seda e Fortuna III.
          O Diesel Jetpack segue a mesma regra e precisa ser ligado na tecla de voo. Sem combustível, você cai.
          As duas se abastecem em um tanque. Uma motosserra completa o conjunto para quem trabalha com madeira.""",
          "modern_industrialization:diesel_mining_drill;modern_industrialization:diesel_jetpack", "p18te_me09", "110;minecraft:slime_ball*4", optional=True),
        N("p18te_me13", "Módulos de Controle", "Manter aquecida ou parar no sinal",
          """O Overdrive Module mantém a máquina acelerada mesmo sem trabalho, gastando energia o tempo todo. Serve para uma receita que não pode esperar.
          O Redstone Control Module obedece a um sinal. Com ele, um comparador no barril para a linha quando já há estoque.
          O segundo economiza muito mais do que o primeiro. Ponha em toda linha que faz peça de uso raro.""",
          "modern_industrialization:redstone_control_module;~modern_industrialization:overdrive_module", "p18te_me03", "80;minecraft:comparator*2", optional=True),
        N("p18te_me14", "Painel Solar de Célula", "Sol com peça de reposição",
          """O painel do Extended Industrialization usa uma célula fotovoltaica. Ela se gasta ao sol e quebra, então a fábrica precisa fazer outras.
          Água destilada dobra a vida da célula. Uma célula leva vidro, prata e borracha.
          Compensa quando a montadora já faz células sozinha. Na mão, um gerador a vapor dá menos trabalho.""",
          "extended_industrialization:lv_solar_panel;extended_industrialization:lv_photovoltaic_cell*2", "p18te_me03", "80;minecraft:glass_pane*16", optional=True),
        N("p18te_me15", "Energia pelo Ar", "Bobina e receptor Tesla",
          """Uma Tesla Coil transmite e qualquer número de receptores recebe. A tensão precisa ser igual: casco avançado de um lado, casco avançado do outro.
          Agache e clique na bobina com o calibrador; depois clique em cada receptor. Fora do alcance, nada chega.
          Existe um gasto fixo enquanto ela está ligada. Para uma máquina a dez blocos, um cabo é melhor.""",
          "extended_industrialization:tesla_coil;extended_industrialization:tesla_receiver;extended_industrialization:tesla_calibrator", "p18te_me09", "110;modern_industrialization:silver_wire*4", optional=True),
        N("p18te_me16", "Farol Elétrico", "Uma poção para a base inteira",
          """O Electric Beacon bebe poções e dá o efeito a quem estiver perto. O gasto é de 256 por tick para cada efeito, e a poção dura metade do tempo.
          O alcance depende das camadas de baixo: 30 blocos com uma, até 90 com quatro. Poção com dois efeitos gasta em dobro.
          Ligue a Brewery nele para não parar. Pressa e regeneração são as que mais ajudam em obra.""",
          "extended_industrialization:electric_beacon", "p18te_me09", "100;minecraft:glistering_melon_slice*4", optional=True),
        N("p18te_me17", "Corrente de Máquinas", "Machine Chainer",
          """O Machine Chainer junta máquinas e baús em linha reta como se fossem um só estoque. Você abastece o Chainer e ele distribui item, fluido e energia.
          A linha vai até 64 blocos. Se há um vão no meio, o relé preenche o espaço. A energia só passa para máquinas da mesma tensão.
          Ele brilha em paredes de máquinas iguais. Para duas ou três, um tubo com filtro é mais claro.""",
          "extended_industrialization:machine_chainer", "p18te_me09", "90;modern_industrialization:conveyor*2", optional=True),
        N("p18te_me18", "Casco Turbo", "A base das estruturas de alta tensão",
          """O casco turbo é a base da torre de destilação, do trocador de calor e do pressurizador. Ele leva um circuito digital, duas baterias de sódio e um corpo próprio.
          As máquinas que o usam também pedem aço inox, que sai quente do forno e passa pelo Vacuum Freezer. Planeje essa volta antes do primeiro lote.
          Faça quatro. O jogo pede um para cada estrutura grande, e parar para refazer a linha é o que mais atrasa.""",
          "modern_industrialization:turbo_machine_hull*2", "p11m2_01 p18te_me09", "120;T:pecas_engenharia"),
        N("p18te_me19", "Vapor de Alta Pressão", "Oito vezes mais energia por balde",
          """O Pressurizer transforma água e vapor nas versões de alta pressão. Um milibalde desse vapor vale 8, contra 1 do comum.
          A turbina grande aceita os dois e passa de 16 mil por tick, mas não devolve a água. O trocador de calor recupera a água cara para outra volta.
          Isso conversa com o reator nuclear. Sem uma fonte de calor grande, fica só bonito.""",
          "modern_industrialization:pressurizer;modern_industrialization:heat_exchanger", "p18te_me18", "140;modern_industrialization:titanium_ingot*2", optional=True),
        N("p18te_me20", "Turbina de Plasma", "A saída da fusão",
          """O reator de fusão entrega plasma de hélio, e esta turbina transforma o plasma em energia: cerca de um milhão por tick, com cem mil por milibalde.
          Ela pede bobinas supercondutoras e circuito quântico. Prepare cabo e armazenamento antes, ou a energia não tem para onde ir.
          É o maior gerador da linha. Se a base inteira gasta um décimo disso, use o projeto como troféu e não como necessidade.""",
          "modern_industrialization:plasma_turbine", "p11m2_05", "160;T:pecas_engenharia", optional=True),
    ]


def _oritech() -> list[dict]:
    return [
        N("p18te_or01", "Níquel", "O metal que abre o Oritech",
          """O níquel nasce entre as camadas -65 e 40 e entra em bobina, motor, gerador e Adamant. Traga pelo menos duas pilhas do bruto.
          Pedras de minério espalhadas na superfície marcam um nó de recurso no fundo, perto da rocha-mãe. Marque no mapa: no fim do jogo um extrator trabalha ali.
          Outros mods também têm níquel, e as receitas aceitam os dois.""",
          "oritech:raw_nickel*32", "", "40;minecraft:torch*32"),
        N("p18te_or02", "Bobinas e Placas", "As duas peças que mais somem",
          """A bobina magnética junta aço e níquel; na montadora ela gasta menos. A placa de máquina leva aço, cobre e pedra na bancada e rende duas; na montadora, com plástico, rende oito. Ela é o corpo de quase todos os acessórios.
          Faça dezesseis de cada antes de começar uma máquina grande. Parar no meio para fazer uma bobina é o que torna o mod cansativo.
          Assim que a montadora ligar, a primeira linha automática deve ser esta.""",
          "oritech:magnetic_coil*8;oritech:machine_plating_block*8", "p18te_or01", "50;minecraft:iron_ingot*16"),
        N("p18te_or03", "Lenhador", "Árvore inteira de uma vez",
          """O Treefeller corta a árvore da frente e guarda a madeira. Ele não planta; um Placer ou outra máquina repõe a muda.
          Madeira vira biomassa para o gerador e para o plástico verde. Coloque longe de casa de madeira, porque ele não distingue.
          Uma árvore grande gasta mais energia. Uma fila de árvores comuns rende mais por minuto.""",
          "oritech:treefeller_block", "p18te_or02", "60;minecraft:spruce_sapling*8", optional=True),
        N("p18te_or04", "Gerador de Lava", "Um passo além do carvão",
          """O gerador de lava parte de um Basic Generator com Electrum e placas. Ele queima lava em vez de sólido, e uma bomba no Nether o mantém ligado.
          Existem outros: o de combustível queima nafta, diesel e óleo, e o a bio queima biomassa. O a bio pede um Flux Gate, então vem mais tarde.
          Escolha pelo que já sobra. Trocar de gerador é mais barato que forçar um combustível raro.""",
          "oritech:lava_generator_block", "p11or_02", "70;minecraft:lava_bucket", optional=True),
        N("p18te_or05", "Plástico Verde", "Trigo na refinaria, sem petróleo",
          """Trigo compactado passa duas vezes pela centrífuga com água e vira biopolímero. É a rota de plástico para quem tem fazenda e não tem poço.
          O mesmo biopolímero com ferro, na fundição, faz Biosteel. Divida a produção entre os dois.
          A rota do petróleo usa nafta com areia. Se você já refina, ela dá mais por minuto.""",
          "oritech:packed_wheat*16", "p11or_03", "70;minecraft:wheat*32"),
        N("p18te_or06", "Fluxite e Energite", "Cristal carregado",
          """Aponte um Laser Arm para um cristal de ametista crescido e colha Fluxite. O Energizing Orb do Powah também faz, a partir de ametista, com 12.000 FE.
          Fluxite com níquel, na fundição, vira Energite. Ela entra em baterias, supercondutores e barras de reator.
          Plante a ametista em volta do bloco que brota e nunca quebre esse bloco. Assim a colheita se repete no mesmo lugar.""",
          "oritech:fluxite*8;oritech:energite_ingot*4", "p11or_02", "80;minecraft:amethyst_shard*16"),
        N("p18te_or07", "Flux Gate", "A peça da segunda metade",
          """O Flux Gate leva uma Processing Unit, duas Fluxites e uma platina na montadora. Ele abre a forja atômica, o painel grande, o fragmentador e o supercondutor.
          Conte quantos vai precisar antes: só a forja atômica usa dois. Uma linha pequena, sempre ligada, resolve.
          Se falta platina, procure no End ou use a sobra do níquel.""",
          "oritech:flux_gate*4", "p18te_or06 alt_ori_adv", "100;minecraft:gold_ingot*8"),
        N("p18te_or08", "Fragment Forge", "Mais metal com ácido",
          """O Fragment Forge transforma o torrão de minério em gema. Seco, rende uma; com água, duas; com ácido sulfúrico, três. Duas gemas viram três lingotes na fundição.
          O ácido sai da refinaria, junto com nafta. O acessório de rendimento cabe aqui, mas só um.
          Compare antes: o Pulverizer sozinho já dobra. Esta linha vale para platina e níquel, que você sempre quer.""",
          "oritech:fragment_forge_block", "p18te_or07", "100;minecraft:raw_iron*32"),
        N("p18te_or09", "Rendimento e Reserva", "Acessórios depois da velocidade",
          """O acessório de rendimento aumenta o que sai em máquinas que aceitam. O laser e o destruidor aceitam até três; o fragmentador, um só.
          O de capacidade soma dois milhões de reserva. Ele segura uma máquina com vários acessórios de velocidade quando a rede oscila.
          Cada extensor abre mais lugares, e o núcleo limita quantas camadas cabem. Um núcleo fraco deixa os de fora desligados.""",
          "oritech:machine_yield_addon;oritech:machine_capacitor_addon;~oritech:machine_extender", "p11or_01 p18te_or06", "90;oritech:plastic_sheet*4"),
        N("p18te_or10", "Pórtico de Obra", "Colocar e quebrar por área",
          """Um retângulo de Machine Frame, vazio por dentro, vira um pórtico. Encoste nele um Placer, um Destroyer ou um fertilizador, e eles andam sobre a área.
          Vários podem dividir a mesma moldura. O Placer confere se o lugar serve, então muda e semente não se perdem.
          O trabalho acontece no nível logo abaixo. Para cavar, o Destroyer recebe o acessório de pedreira, que desce até 512 blocos.""",
          "oritech:machine_frame_block*16;oritech:placer_block", "alt_ori_adv", "90;minecraft:iron_bars*16"),
        N("p18te_or11", "Lavoura no Pórtico", "Água, lama mineral e filtro",
          """O fertilizador rega e acelera a plantação embaixo da moldura. Com água ele já ajuda; com Mineral Slurry, muito mais. Farinha de osso soma.
          O acessório de filtro de colheita faz o Destroyer pegar só planta madura. Sem ele, a lavoura inteira é arrancada na primeira passada.
          Um Placer com sementes completa o ciclo. Três máquinas, uma moldura, nenhuma visita.""",
          "oritech:fertilizer_block;oritech:crop_filter_addon", "p18te_or10", "90;minecraft:bone_meal*32"),
        N("p18te_or12", "Furadeira e Motosserra", "Ferramentas que não quebram",
          """A furadeira faz o papel de picareta e pá; a motosserra derruba a árvore toda se você agachar. As duas usam energia e nunca quebram.
          Sem carga elas ficam bem lentas. O Charger recarrega na base, e o peitoral do traje Exo recarrega no caminho.
          Inquebrável reduz o gasto por bloco. Eficiência e Fortuna também funcionam.""",
          "oritech:hand_drill;oritech:charger_block;~oritech:chainsaw", "p11or_04", "90;minecraft:experience_bottle*8"),
        N("p18te_or13", "Traje Exo", "Quatro peças, quatro ajudas",
          """O capacete dá visão noturna. O peitoral recarrega ferramentas no inventário. A calça aumenta a corrida, e a bota acaba com o dano de queda.
          Placas de máquina e uma bateria avançada fazem o conjunto. Comece pela bota e pelo capacete se você explora.
          Há uma versão do peitoral com jetpack. Todas aceitam encantamentos comuns.""",
          "oritech:exo_helmet;oritech:exo_boots;~oritech:exo_chestplate", "p11or_04", "90;T:kit_exploracao"),
        N("p18te_or14", "Tubos com Critério", "Filtro e reforço",
          """Clique na ponta de um tubo de item para ligar a extração. O Item Filter é um bloco: entra por cinco lados e sai só pela frente, com o que está na lista.
          O reforço aumenta o tubo para uma pilha por tick. O tubo de energia leva até 10.000 por tick, então divida linhas muito carregadas.
          Olhe para onde aponta a saída do filtro antes de culpar a lista. Ele não puxa nada sozinho.""",
          "oritech:item_filter_block;oritech:pipe_booster_block", "p11or_03", "70;oritech:item_pipe*16"),
        N("p18te_or15", "Peças de Computação", "Pastilha, motor e inteligência",
          """A forja atômica faz a pastilha de silício com fibra e silício. Uma Processing Unit e duas pastilhas viram o motor de computação avançado.
          Duratium e dois motores fazem o chip de inteligência. Ele abre drones, câmara extra e o Heisenberg Compensator.
          Todas dependem de laser bem alimentado. Aponte dois lasers para a mesma forja se ela demora demais.""",
          "oritech:advanced_computing_engine*2;oritech:super_ai_chip", "p11or_06 p18te_or07", "130;T:pecas_engenharia"),
        N("p18te_or16", "Reator do Oritech", "Barras, respiros e absorvedores",
          """A caixa usa paredes próprias, com o controlador na face. Dentro ficam barras com a porta de combustível em cima e respiros para tirar calor.
          Tubos de calor espalham, refletores aumentam o rendimento e absorvedores com gelo seguram o pico. Cada porta de energia entrega até 25.000 por tick.
          Este reator pode derreter. Comece com uma barra e muitos respiros, e observe a temperatura por alguns minutos antes de crescer.""",
          "oritech:reactor_controller;oritech:reactor_rod*2;oritech:reactor_vent*4;oritech:reactor_energy_port", "p18te_or06 alt_ori_adv", "140;oritech:reactor_wall*8", optional=True),
        N("p18te_or17", "Supercondutor e Painel Grande", "Energia do fim do Oritech",
          """O supercondutor junta Flux Gate, Electrum, recipiente duvidoso e Energite. Ele leva muito mais que o tubo comum e é peça do acelerador e dos drones.
          O Big Solar Panel é uma estrutura de 3×3 que abre de dia. Ele rende de 32 a 224 por tick, conforme os núcleos.
          O painel precisa de céu limpo. Não espere que substitua um reator; ele cobre a base enquanto você viaja.""",
          "oritech:superconductor*2;oritech:big_solar_panel_block", "p18te_or07", "130;minecraft:glass*32"),
        N("p18te_or18", "Entrega por Drones", "Duas portas e um designador",
          """Cada Drone Port tem um drone que leva itens até outra porta. Use o Target Designator para marcar o destino e instalar na origem.
          As portas precisam estar a pelo menos 50 blocos uma da outra. Um acessório de fluido permite levar líquido.
          É caro: supercondutor, motores de computação e chip. Entre dois prédios, um tubo é melhor. Entre duas ilhas, o drone ganha.""",
          "oritech:drone_port_block*2;oritech:target_designator", "p18te_or15", "150;minecraft:chest*4", optional=True),
        N("p18te_or19", "Corpo Melhorado", "Centro de aumento",
          """O Augmentation Center pesquisa melhorias para o seu corpo: vida, corrida, alcance, respiração. Ele aceita até três estações, e cada uma pesquisa um item por vez.
          Todo pedaço pede núcleos: três por estação. Pesquisar e instalar têm custos separados, e o que você instala não volta.
          Segure G para ligar e desligar um efeito. Se quebrar o centro, a pesquisa que ainda não foi aplicada se perde.""",
          "oritech:augment_application_block;oritech:simple_augment_station", "p11or_04 p18te_or07", "130;minecraft:golden_apple*2", optional=True),
        N("p18te_or20", "Encantar com Almas", "Escolha o encantamento",
          """O Stabilized Enchanter deixa você escolher o encantamento. Ele gasta energia e almas de catalisadores a até 16 blocos.
          O catalisador recolhe almas de quem morre perto e guarda 50. Com energia ele guarda mais; se a energia cai com ele cheio, explode em três segundos.
          Um nível alto pede mais catalisadores. Construa longe do estoque e mantenha uma bateria só para eles.""",
          "oritech:enchanter_block;oritech:enchantment_catalyst_block", "p18te_or15", "140;minecraft:lapis_lazuli*32", optional=True),
        N("p18te_or21", "Extrator de Nó", "Minério que não acaba",
          """O extrator trabalha em cima de um nó de recurso, aquele marcado pelas pedras da superfície. O nó não se esgota e entrega o minério do seu tipo.
          Ele pede Heisenberg Compensator, Duratium e um cristal sobrecarregado, então chega junto com a Era IX.
          Escolha bem o primeiro: platina e diamante valem mais a viagem que ferro. Leve energia, porque o lugar costuma ser fundo e isolado.""",
          "oritech:deep_drill_block", "p18te_or15", "160;T:pecas_engenharia", optional=True),
    ]


def build() -> list[dict]:
    return [
        tree_chapter("guia_mekanism_oficina", "Mekanism: oficina e equipamento",
                     "Metais, energia portátil, ferramentas e utilidades do dia a dia", "mekanism:configurator", _mek_workshop()),
        tree_chapter("guia_mekanism_quimica", "Mekanism: química e grandes estruturas",
                     "Ácidos, plástico, urânio, baterias e proteção", "mekanism:chemical_infuser", _mek_chemistry()),
        tree_chapter("guia_mi_vapor", "Modern Industrialization: vida a vapor",
                     "Peças, estoque e fazenda antes da eletricidade", "modern_industrialization:steel_upgrade", _mi_steam()),
        tree_chapter("guia_mi_eletrica", "Modern Industrialization: fábrica elétrica",
                     "Tensões, montagem automática, química e grandes geradores", "modern_industrialization:assembler", _mi_electric()),
        tree_chapter("guia_oritech_avancado", "Oritech: do níquel aos drones",
                     "Materiais, pórticos, ferramentas, computação e energia", "oritech:flux_gate", _oritech()),
    ]
