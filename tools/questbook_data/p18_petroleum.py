"""Fase 18.1: indústria petrolífera e petroquímica (opcional).

Três capítulos com ramos independentes por mod. Quantidades citadas foram lidas das receitas dos JARs do lock.
"""
from questbook_data.p18_common import N, tree_chapter


def _extraction() -> list[dict]:
    return [
        N("p18oil_00", "Petróleo: vale a pena?", "Um caminho opcional, do poço ao tanque",
          """Petróleo é um líquido que as refinarias separam em combustíveis e matéria-prima de plástico, borracha e lubrificante. Ele rende bem quando você já tem motores, veículos ou máquinas que gastam muito.
          Nada aqui é obrigatório. As dez eras fecham com energia solar, eólica, nuclear, biomassa ou combustível de foguete comum. Você pode começar tarde, parar no meio ou nunca furar um poço.
          Cada ramo deste capítulo usa um mod. Escolha um só para começar: Diesel Generators é o mais simples, TFMG tem mais subprodutos, PneumaticCraft usa pressão, e Modern Industrialization e Oritech usam eletricidade.""",
          "?Escolhi se quero investir em petróleo e por qual mod começar.", "", "30"),

        # Diesel Generators
        N("p18oil_cd1", "Chunk com petróleo", "Diesel Generators: leia antes de furar",
          """O petróleo do Diesel Generators não aparece como bloco. Ele fica guardado no chunk, e cada chunk tem uma quantidade própria. O Oil Scanner mostra esse valor quando você clica com o botão direito.
          Procure em savana, deserto, badlands, planície e em qualquer oceano. Esses biomas estão na lista de petróleo do mod. Ande um chunk por vez (F3+G mostra as bordas) e anote o melhor resultado.
          Se o valor for baixo em toda a região, mude de bioma em vez de insistir. Marque o ponto no mapa e proteja o chunk com FTB Chunks antes de construir.""",
          "?Achei e marquei um chunk com petróleo usando o Oil Scanner.", "p11ca_01", "40;minecraft:map*2", icon="minecraft:spyglass"),
        N("p18oil_cd2", "Furo até a rocha-mãe", "O tubo precisa ser reto",
          """Cave um poço vertical de um bloco e desça uma coluna de tubos até encostar na rocha-mãe. No topo da coluna entra o Pumpjack Hole, que recebe o óleo e o entrega para a sua tubulação.
          Um desvio no meio do caminho ou um tubo faltando deixa o poço sem produção. Fluid Pipe do Create e Industrial Pipe do TFMG servem para a coluna.
          O projeto ascension_oil_well, disponível na Schematic Table, já traz a base, o furo marcado, a bomba e o tanque.""",
          "createdieselgenerators:pumpjack_hole;create:fluid_pipe*16", "p18oil_cd1", "50;create:fluid_pipe*16"),
        N("p18oil_cd3", "A viga que balança", "Rolamentos, cabeça, manivela e cola",
          """O pumpjack é uma estrutura móvel do Create. Um Pumpjack Bearing sustenta a viga, a Pumpjack Head fica sobre o furo e outro rolamento liga a viga à Pumpjack Crank, que recebe rotação.
          Cole todas as partes da viga com Super Glue antes de montar. Clique no rolamento de apoio para transformar tudo em estrutura móvel e use uma Mechanical Pump para puxar o óleo do furo.
          Se a viga quebra ou fica parada, confira nesta ordem: cola, rotação chegando à manivela, coluna reta até a rocha-mãe e óleo restante no chunk.""",
          "createdieselgenerators:pumpjack_bearing*2;create:super_glue;?O pumpjack está enchendo um tanque.", "p18oil_cd2", "80;T:pecas_engenharia"),
        N("p18oil_cd4", "Diesel e gasolina em partes iguais", "Torre de destilação do Diesel Generators",
          """Empilhe um Fluid Tank do Create com pelo menos 3 blocos de altura e aplique o Distillation Controller nele. O óleo entra pelo andar de baixo; cada produto sai por um andar acima.
          O calor vem de baixo. Com Blaze Burner aceso, 100 mB de óleo viram 50 mB de diesel e 50 mB de gasolina.
          Uma torre cheia de um produto para de trabalhar. Tire os dois ao mesmo tempo, mesmo que só um interesse, e guarde o outro para gerador, troca ou química.""",
          "createdieselgenerators:diesel_bucket;createdieselgenerators:gasoline_bucket", "p18oil_cd3", "80;create:fluid_tank*4"),
        N("p18oil_cd5", "Fogo azul, mais rendimento", "Destilação superaquecida",
          """O Blaze Burner entra em superaquecimento quando recebe Blaze Cake. Nesse modo, os mesmos 100 mB de óleo rendem 75 mB de diesel e 75 mB de gasolina, e o ciclo fica mais curto.
          O bolo leva ovo, açúcar e Cinder Flour, prensados, e depois um banho de 250 mB de lava. Automatize a entrega com um Deployer ou um Mechanical Arm e compare o custo com o ganho: em poço grande compensa, em poço pequeno talvez não.""",
          "create:blaze_cake*4;?Rodei a torre com fogo superaquecido.", "p18oil_cd4", "80;minecraft:sugar*16"),

        # Mar
        N("p18oil_mar", "Petróleo no mar", "Poços que já nascem no fundo do oceano",
          """O Ad Astra gera poços de petróleo no oceano. São tanques naturais com o fluido Oil, que você retira com balde, Hose Pulley do Create ou uma bomba de outro mod.
          Explorer’s Compass encontra o poço se você procurar por oil_well. Leve ar para mergulho e marque a posição: o poço é finito e fica fácil de perder.
          Os chunks de oceano também têm reserva para o Oil Scanner e podem ter depósito do TFMG. Uma plataforma pode reunir as três fontes.""",
          "S:ad_astra:oil_well|Poço de petróleo no oceano;ad_astra:oil_bucket", "p18oil_00", "80;T:kit_exploracao", icon="ad_astra:oil_bucket"),

        # TFMG
        N("p18oil_tf1", "Radar de depósitos", "TFMG: um mapa de 25 chunks",
          """No TFMG o petróleo existe como bloco: o Oil Deposit fica encostado na rocha-mãe. O Surface Scanner desenha os 25 chunks em volta dele, e os quadrados que brilham têm depósito.
          Coloque uma Machine Input embaixo do scanner e leve rotação até ela. Se nada brilhar depois de alguns segundos, a área está vazia. Desmonte e tente outro lugar.
          Desertos às vezes têm poços expostos, com óleo na superfície. Eles são raros, mas dispensam o scanner.""",
          "tfmg:surface_scanner;tfmg:machine_input", "p18oil_00", "60;T:pecas_engenharia"),
        N("p18oil_tf2", "Pumpjack de aço", "Suba o óleo do depósito",
          """Construa uma coluna de Industrial Pipe do depósito até a superfície e ponha a Pumpjack Base no topo. Atrás dela vai o Pumpjack Hammer Holder, que sustenta o martelo.
          O martelo tem cabeça, partes e conector. A cabeça fica sobre a base e o conector sobre a manivela, que recebe força de uma Machine Input. Cole tudo com Super Glue.
          Aço é a matéria-prima principal. Se ainda não tem, faça uma leva em qualquer forno de aço do pack; o TFMG não exige que o aço seja dele.""",
          "tfmg:pumpjack_base;tfmg:pumpjack_hammer;tfmg:pumpjack_crank;tfmg:industrial_pipe*16", "p18oil_tf1", "80;tfmg:steel_ingot*4"),
        N("p18oil_tf3", "Torre de seis saídas", "A refinaria do TFMG",
          """A base é feita de Steel Fluid Tanks, com o Steel Distillation Controller encostado. Suba alternando Distillation Output e Industrial Pipe, com até seis saídas. O óleo entra pelo controlador.
          Coloque a fonte de calor sob os tanques. O mostrador do controlador indica a força da torre.
          Cada saída tem uma regra para quando enche: parar o processo ou descartar o excesso. Deixe em parar enquanto aprende, para não perder produto sem notar.""",
          "tfmg:steel_distillation_controller;tfmg:steel_distillation_output*6;tfmg:steel_fluid_tank*4", "p18oil_tf2", "100;tfmg:industrial_pipe*8"),
        N("p18oil_tf4", "O que sai de cada andar", "Frações do óleo cru",
          """Com seis saídas, 340 mB de óleo cru dão 120 mB de óleo pesado, 60 de diesel, 30 de querosene, 10 de nafta, 60 de gasolina e 60 de GLP. A soma é a mesma: refinar separa, não multiplica.
          Torres menores usam uma receita leve, que entrega quase só óleo pesado e diesel. Se faltar nafta ou GLP, o motivo costuma ser o número de saídas.
          Encha um balde de cada para confirmar. Guarde as frações em tanques separados, com placa.""",
          "tfmg:kerosene_bucket;tfmg:naphtha_bucket;~tfmg:lpg_bucket", "p18oil_tf3", "80;minecraft:bucket*3"),
        N("p18oil_tf5", "Queima segura do excesso", "Flarestack, a válvula de escape",
          """Uma refinaria para quando qualquer tanque enche. O Flarestack recebe fluido inflamável por baixo e o destrói com uma chama. Ele serve para o produto que você não usa.
          Ponha uma válvula antes dele. Assim, você decide quando queimar e não perde diesel por engano. Afaste a chama de madeira e telhados.
          Antes de instalar um, veja se o excedente serve para algo: óleo pesado vira asfalto e borracha, GLP vira plástico e gasolina move motores.""",
          "tfmg:flarestack;create:fluid_valve", "p18oil_tf3", "50;create:fluid_valve*2"),
        N("p18oil_tf6", "Segunda passada", "Óleo pesado ainda vale muito",
          """Volte o óleo pesado para a torre. Cada 200 mB devolvem 100 mB de óleo pesado, 50 de diesel, 25 de lubrificante, 20 de querosene e 5 de nafta. Repita até sobrar pouco.
          Uma segunda torre, só para óleo pesado, evita trocar a entrada a toda hora. Ligue a saída de óleo pesado dela à própria entrada.
          O óleo pesado do Oritech também entra aqui.""",
          "tfmg:lubrication_oil_bucket;tfmg:heavy_oil_bucket", "p18oil_tf4", "80;tfmg:steel_pipe*8"),

        # PneumaticCraft
        N("p18oil_pn1", "Elevador a ar comprimido", "PneumaticCraft: Gas Lift",
          """O PneumaticCraft cria lagos de óleo na superfície e no subsolo. O Gas Lift desce seus próprios Drill Pipes até tocar no líquido e traz o fluido para cima usando ar comprimido.
          Coloque tubos na máquina e ligue uma linha de pressão. Quanto mais fundo o lago, maior a pressão mínima. Blocos sólidos no caminho são furados e gastam ar extra.
          Os lagos do subsolo aparecem do Y 0 para cima. Explore cavernas dessa faixa e marque os que encontrar.""",
          "pneumaticcraft:gas_lift;pneumaticcraft:drill_pipe*16", "alt_pnc_start", "60;pneumaticcraft:pressure_tube*8"),
        N("p18oil_pn2", "Refinaria por temperatura", "Calor no lugar de fogo",
          """Encoste de 2 a 4 Refinery Outputs, empilhados, no controlador da refinaria. Cada bloco extra separa mais um produto. Ela trabalha a partir de 373 K, que são 100 °C.
          Lava ou um Vortex Tube servem como fonte de calor. Ponha a parte quente encostada na base e isole o resto. O indicador na tela mostra quando a temperatura basta.
          Se a barra não anda, falta calor, falta óleo ou um dos tanques de saída encheu.""",
          "pneumaticcraft:refinery_output*4;pneumaticcraft:vortex_tube", "p18oil_pn1", "80;pneumaticcraft:ingot_iron_compressed*8"),
        N("p18oil_pn3", "Quatro produtos por vez", "Diesel, querosene, gasolina e GLP",
          """Com quatro saídas, cada 10 mB de óleo dão 2 de diesel, 3 de querosene, 3 de gasolina e 2 de GLP. Com duas, dão 4 de diesel e 2 de GLP, e o resto se perde.
          O Thermopneumatic Processing Plant ajusta a mistura depois: diesel vira querosene, querosene vira gasolina e gasolina vira GLP. Cada passo devolve 80% do volume e pede 573 K e 2 bar.
          Monte o tamanho máximo assim que puder. O óleo é o mesmo e o rendimento é bem maior.""",
          "pneumaticcraft:kerosene_bucket;pneumaticcraft:gasoline_bucket;pneumaticcraft:lpg_bucket", "p18oil_pn2", "80;pneumaticcraft:small_tank"),

        # Modern Industrialization
        N("p18oil_mi1", "Torre de perfuração", "Modern Industrialization: óleo sem procurar",
          """A Oil Drilling Rig do Modern Industrialization não depende de depósito. Ela consome energia e brocas e produz o fluido em qualquer chunk.
          Com broca de alumínio são 500 mB de óleo por ciclo de 10 segundos, a 8 EU/t. A broca tem 4% de chance de gastar em cada ciclo. Broca de aço inoxidável tira óleo de xisto, e a de cobre tira água.
          O esquema em 3D do controlador mostra os blocos que faltam. Leve um estoque de brocas para não parar.""",
          "A:modern_industrialization:oil_drilling_rig|Torre de perfuração montada;modern_industrialization:aluminum_drill*4", "alt_mi_elec", "100;T:pecas_engenharia", icon="modern_industrialization:oil_drilling_rig"),
        N("p18oil_mi2", "Destilaria ou torre?", "O tamanho muda o que você recebe",
          """A Distillery é pequena e faz um produto por receita. A Distillation Tower processa tudo de uma vez: 1.000 mB de óleo viram 500 de combustível leve, 200 de pesado e 300 de nafta.
          As três saídas são sulfurosas. Elas ainda não servem de combustível e precisam passar pelo reator químico.
          Comece com a Distillery para entender o processo. Mude para a torre quando a falta de um dos produtos parar a sua linha.""",
          "A:modern_industrialization:distillery|Fabrique a Distillery;~A:modern_industrialization:distillation_tower|Monte a Distillation Tower", "p18oil_mi1", "80;C:pecas_engenharia", icon="modern_industrialization:distillery"),
        N("p18oil_mi3", "Tire o enxofre", "Hidrogênio limpa o combustível",
          """No Chemical Reactor, 12.000 mB de combustível sulfuroso e 2.000 mB de hidrogênio viram 12.000 mB de combustível limpo. O enxofre sai como 2.000 mB de ácido sulfúrico.
          O ácido é útil em várias receitas do mod, então reserve um tanque para ele. O hidrogênio vem da eletrólise da água no Electrolyzer.
          Faça lotes completos. Quantidade menor que a da receita fica parada na entrada.""",
          "modern_industrialization:chemical_reactor;modern_industrialization:light_fuel_bucket", "p18oil_mi2", "80;minecraft:bucket*4"),
        N("p18oil_mi4", "Diesel de mistura", "O combustível de trabalho do MI",
          """No Mixer, 5.000 mB de combustível leve e 1.000 mB de pesado dão 6.000 mB de diesel. Cada mB de diesel vale 400 EU; o leve vale 160 e o pesado 240. Misturar aumenta o valor do lote.
          O diesel move os Diesel Generators do MI, a serra, a furadeira e o jetpack a diesel.
          As máquinas do MI só aceitam os fluidos do próprio MI. Diesel de outro mod não entra nelas, mas o diesel do MI serve nos motores do Create e no foguete.""",
          "modern_industrialization:diesel_bucket", "p18oil_mi3", "100;T:pecas_engenharia"),

        # Oritech
        N("p18oil_or1", "Bomba elétrica e nascentes", "Oritech: Pump",
          """O Oritech cria nascentes de óleo, raras na maior parte do mundo e mais fáceis de achar no deserto. A Pump estende um tronco para baixo e drena a poça inteira.
          Alimente a bomba com FE e deixe um tanque ao lado. Em poças grandes ela demora um pouco para mapear o líquido antes de começar.
          Um sinal de redstone desliga a bomba. Use isso para parar quando o tanque encher.""",
          "oritech:pump_block;oritech:basic_generator_block", "alt_ori_start", "60;T:pecas_engenharia"),
        N("p18oil_or2", "Módulos que destravam tanques", "Refinaria do Oritech",
          """A refinaria aceita até 2 Refinery Modules em cima. Sem módulos, só a primeira saída funciona, em dobro. Com dois, as três saídas funcionam.
          Uma carga de óleo dá metade em óleo pesado, um quarto em nafta e um quarto em ácido sulfúrico. Com Clay Catalyst Beads, a mesma carga dá metade em diesel, metade em nafta e ainda ácido.
          Nesta instalação, a refinaria aceita o óleo cru do Diesel Generators, TFMG, PneumaticCraft, MI e Ad Astra.""",
          "oritech:refinery_module_block*2;oritech:still_naphtha_bucket", "p18oil_or1", "80;minecraft:clay_ball*16"),

        N("p18oil_ponte", "Um óleo, várias refinarias", "Misture mods sem desperdiçar",
          """O óleo de um mod entra na refinaria de quase todos os outros. Você pode extrair com pumpjack do Create e refinar com pressão, ou bombear um lago e destilar na torre de aço.
          Um tanque não mistura dois óleos com nomes diferentes, mesmo que as refinarias aceitem os dois. Dê um tanque para cada origem ou esvazie antes de trocar.
          Exceção: as máquinas do Modern Industrialization usam só o óleo próprio.""",
          "?Refinei o óleo de um mod na máquina de outro.", "p18oil_cd4|p18oil_tf4|p18oil_pn3|p18oil_or2", "80;C:pecas_engenharia", icon="create:fluid_tank"),
    ]


def _chemistry() -> list[dict]:
    return [
        N("p18oil_q00", "Química: o que fazer com cada fração", "Combustível é só metade da história",
          """GLP e nafta viram plástico. Óleo pesado vira borracha, asfalto e lubrificante. Diesel e gasolina movem motores. Pensar no destino antes de construir evita tanques cheios de um produto que ninguém usa.
          Os plásticos do TFMG, PneumaticCraft, Oritech e Industrial Foregoing servem nas receitas uns dos outros. O HDPE do Mekanism e a borracha do MI têm uso próprio, com rotas opcionais neste capítulo.
          Biomassa também faz plástico, borracha e combustível. As rotas sem petróleo ficam no fim do capítulo.""",
          "?Defini o destino de pelo menos duas frações.", "", "30", icon="tfmg:plastic_sheet"),

        # Plásticos
        N("p18oil_pl1", "Quebre a nafta", "Etileno e propileno no tanque químico",
          """Monte um Chemical Vat de aço e coloque um Industrial Mixer com a pá em cima. Com calor forte embaixo, 500 mB de nafta viram 250 mB de etileno e 250 mB de propileno.
          Os dois são gases e saem misturados no mesmo tanque. Use duas saídas com filtro para separar.
          A nafta pode vir do TFMG, do Oritech ou do MI.""",
          "tfmg:steel_chemical_vat;tfmg:industrial_mixer;tfmg:ethylene_bucket", "p18oil_tf4|p18oil_or2|p18oil_mi3", "80;tfmg:steel_pipe*8"),
        N("p18oil_pl2", "Do gás à chapa", "Plástico do TFMG",
          """Aqueça 500 mB de etileno, ou de propileno, no tanque com misturador. O resultado são 500 mB de plástico líquido, na proporção de um para um.
          O Casting Basin transforma 90 mB de plástico líquido em uma chapa. Tire as chapas com um funil, porque a bacia guarda pouco e para quando enche.
          Tubos, bombas e válvulas de plástico são o primeiro uso prático.""",
          "tfmg:casting_basin;tfmg:plastic_sheet*8", "p18oil_pl1", "80;tfmg:plastic_sheet*8"),
        N("p18oil_pl3", "Plástico com pouco gás", "GLP e carvão no PneumaticCraft",
          """No Thermopneumatic Processing Plant, 100 mB de GLP e 1 carvão, a 373 K ou mais, dão 1.000 mB de plástico líquido, o bastante para 1 chapa. A montagem é curta: basta uma máquina depois da refinaria.
          Despeje o balde no mundo e espere endurecer, ou resfrie num inventário com Heat Frame a 273 K ou menos. O frio extremo pode dar chapas extras.
          O GLP do TFMG também serve. Quem já tem a torre de aço não precisa da refinaria do PneumaticCraft.""",
          "pneumaticcraft:thermopneumatic_processing_plant;pneumaticcraft:plastic*8", "p18oil_pn3|p18oil_tf4", "80;minecraft:coal*16"),
        N("p18oil_pl4", "Resina sobre areia", "O plástico do Oritech",
          """Na Centrifuge com tanque de fluido, 100 mB de nafta sobre areia dão 2 Polymer Resins. Outra passada com 500 mB de água transforma cada resina em 2 Plastic Sheets.
          Você também pode assar a resina no forno. Rende metade, mas dispensa a segunda centrífuga. Pelas receitas, é a rota de plástico que menos gasta óleo.
          Biodiesel no lugar da nafta dá 1 resina por areia. A linha continua funcionando se o petróleo acabar.""",
          "oritech:polymer_resin*4;oritech:plastic_sheet*8", "p18oil_or2", "80;minecraft:sand*32"),
        N("p18oil_pl5", "HDPE com etileno", "Uma rota de petróleo para o Mekanism",
          """O HDPE do Mekanism entra na MekaSuit, na Meka-Tool, na Elytra de HDPE e na maioria dos módulos. A receita original usa Ethene feito de biocombustível e hidrogênio.
          Neste pack, a Pressurized Reaction Chamber também aceita etileno do TFMG ou do MI: 50 mB, 10 mB de oxigênio e 1 Substrate dão 1 HDPE Pellet. É o mesmo custo e o mesmo tempo da receita original.
          O Substrate continua vindo de biomassa. O petróleo substitui só o gás.""",
          "mekanism:hdpe_pellet*8;mekanism:substrate", "p18oil_pl1", "80;T:pecas_engenharia"),
        N("p18oil_pl6", "Polímeros do MI", "Do vapor ao nylon",
          """No Chemical Reactor, 1.000 mB de nafta limpa e 100 mB de vapor formam nafta craqueada. A torre separa essa nafta em oito produtos: etileno, butadieno, benzeno e outros.
          Cada um abre uma cadeia: polietileno, PVC, nylon ou borracha sintética. Pó fino de cromo rende mais polímero que pó fino de chumbo.
          Não monte tudo de uma vez. Escolha o polímero que uma máquina sua pede e monte só essa cadeia.""",
          "modern_industrialization:polyethylene_bucket;~modern_industrialization:nylon_bucket", "p18oil_mi3", "100;C:pecas_engenharia"),

        # Pesados
        N("p18oil_pe1", "Vulcanize a borracha", "Óleo pesado e enxofre",
          """No tanque químico aquecido e com misturador, 250 mB de óleo pesado e 1 pó de enxofre fazem 1 Rubber Sheet do TFMG. Ela é usada em cabos, tanques à prova de fogo e couro sintético.
          Uma folha do TFMG vira uma folha de borracha do Modern Industrialization na bancada. Isso ajuda quem usa os dois mods e tem óleo pesado sobrando.
          Se o MI é seu mod principal, o Mixer dele continua mais barato.""",
          "tfmg:rubber_sheet*8;tfmg:sulfur_dust*4", "p18oil_tf4|p18oil_or2", "80;tfmg:rubber_sheet*4"),
        N("p18oil_pe2", "Estradas de verdade", "Betume e asfalto",
          """Prense 1.000 mB de óleo pesado em uma bacia aquecida para obter betume. Um betume com areia e cascalho no misturador dá 16 misturas de asfalto. Com escória no lugar da areia, dá 32.
          Diluída em água, a mistura vira asfalto líquido, que você derrama e deixa secar. O Diesel Generators tem outro asfalto, feito direto do óleo cru com cascalho e areia.
          Asfalto combina com pista de pouso, pátio de caminhões e doca.""",
          "tfmg:bitumen*2;tfmg:asphalt_mixture*16", "p18oil_tf4|p18oil_or2", "60;T:pacote_decoracao"),
        N("p18oil_pe3", "Lubrificante", "Mais velocidade, brocas melhores",
          """O PneumaticCraft faz lubrificante com 1.000 mB de diesel ou biodiesel e 1 pó de redstone. O TFMG tira o dele do óleo pesado. Aqui, um serve no lugar do outro.
          No PneumaticCraft, ele entra nos Speed Upgrades e nas brocas da Jackhammer. A máquina de corte do MI também usa lubrificante, mas só o do próprio MI.
          Uma pequena reserva basta. Não vale montar uma linha grande só para isso.""",
          "pneumaticcraft:lubricant_bucket;pneumaticcraft:speed_upgrade*2", "p18oil_pn3|p18oil_tf6", "80;minecraft:redstone*16"),
        N("p18oil_pe4", "Folha de carbono", "Nafta em material de alta tecnologia",
          """Na refinaria do Oritech, 500 mB de nafta e Carbon Fibre Strands fazem 1 Reinforced Carbon Sheet. Ela aparece em peças avançadas do mod.
          A mesma nafta lava pó de quartzo e dá Silicon Wash, a base do silício do Oritech. Guarde um tanque de nafta só para eletrônica quando chegar nessa fase.""",
          "oritech:reinforced_carbon_sheet;~oritech:still_silicon_wash_bucket", "p18oil_or2", "80;minecraft:quartz*16"),

        # Aplicações
        N("p18oil_ap1", "Escolha o combustível do motor", "Diesel Engine: torque por fluido",
          """No Diesel Engine comum, o diesel dá 1,5 vez a força da gasolina e do biodiesel, e 3 vezes a do etanol e do óleo vegetal. A velocidade é igual para quase todos.
          O motor modular fica mais forte a cada unidade empilhada. O grande encosta em eixos e tem a maior força dos três.
          Um sinal de redstone desliga o motor. Turbocharger aumenta a velocidade e Silencer corta o barulho.""",
          "createdieselgenerators:large_diesel_engine*2;createdieselgenerators:engine_turbocharger", "p11ca_04", "80;createdieselgenerators:engine_piston*2"),
        N("p18oil_ap2", "Motor a combustão completo", "TFMG: ar, combustível e escape",
          """O Large Engine precisa de ar entrando, combustível pela lateral e dióxido de carbono saindo. Sem um Exhaust, o gás acumula e o motor para depois de um tempo.
          Ele queima diesel, querosene, nafta e gás de forno. Aceita combustível menos refinado, então serve para o que os outros motores recusam.
          Prenda um eixo no motor para obter a saída de rotação. O modelo Simple é mais fraco e mais fácil de fazer.""",
          "tfmg:simple_large_engine;tfmg:exhaust;tfmg:air_intake", "p18oil_tf4", "80;tfmg:steel_ingot*4"),
        N("p18oil_ap3", "FE a partir de tanques", "Gerador elétrico a combustível",
          """O Fuel Generator do Oritech queima óleo, nafta, diesel ou combustível turbinado. Com 100 mB, o óleo cru dura 1 segundo, a nafta 2, o diesel 4 e o turbinado 16.
          O Diesel Generator do Immersive Engineering aceita biodiesel e creosoto, mas não diesel comum. A turbina do Advanced Generators também usa combustível líquido.
          Refinar sempre vence queimar cru. Compare com painel solar ou biomassa: petróleo compensa quando você já tem fluido sobrando.""",
          "oritech:fuel_generator_block;?Um gerador a combustível está carregando minha rede.", "p18oil_cd4|p18oil_tf4|p18oil_or2|p18oil_pn3", "80;T:pecas_engenharia"),
        N("p18oil_ap4", "Fornalhas sem carvão", "Combustível líquido no Create",
          """O Firebox do TFMG recebe GLP, butano, propano, diesel, nafta ou querosene e esquenta o que está em cima, como um Blaze Burner. Retire o dióxido de carbono dele.
          O Burner do Diesel Generators faz o mesmo papel com fluido inflamável, e uma válvula controla o consumo. Os Blaze Burners do Create também aceitam combustível líquido nesta instalação.
          Assim a própria refinaria pode se aquecer. Deixe um pouco de combustível reservado para a partida.""",
          "tfmg:firebox;createdieselgenerators:burner", "p18oil_cd4|p18oil_tf4", "60;minecraft:blaze_powder*4"),

        # Sem petróleo
        N("p18oil_bio1", "Etanol de sobra de horta", "Combustível sem poço",
          """Açúcar, maçã, batata ou cana, com farinha de osso, fermentam na bacia com Basin Lid e dão 200 mB de etanol. No Bulk Fermenter, a mesma carga dá 400 mB.
          O etanol move o Diesel Engine com um terço da força do diesel e serve de base para biodiesel. É lento, mas nunca acaba.
          Uma fazenda de cana com entrega automática já sustenta um motor pequeno.""",
          "createdieselgenerators:bulk_fermenter;createdieselgenerators:ethanol_bucket", "", "60;minecraft:bone_meal*16"),
        N("p18oil_bio2", "Prensa, fermentador e refinaria", "Biodiesel do Immersive Engineering",
          """O Squeezer tira óleo de sementes e o Fermenter tira etanol de plantas. A Refinery junta 8 mB de cada e entrega 16 mB de biodiesel, com pó de salitre como catalisador.
          Cada máquina é um multibloco: monte a forma do manual e bata com o Engineer’s Hammer. As tarefas confirmam as três montagens.
          O biodiesel alimenta o Diesel Generator do próprio mod, os motores do Create e os foguetes do Ad Astra.""",
          "A:immersiveengineering:multiblocks/mb_squeezer|Squeezer montado;A:immersiveengineering:multiblocks/mb_fermenter|Fermenter montado;A:immersiveengineering:multiblocks/mb_refinery|Refinery montada", "p11ip_03", "120;T:pecas_engenharia", icon="immersiveengineering:biodiesel_bucket"),
        N("p18oil_bio3", "Tudo sem petróleo", "Feche a cadeia só com plantas",
          """Biodiesel faz plástico no PneumaticCraft (100 mB e 1 carvão vegetal dão 1.000 mB) e lubrificante (1.000 mB e redstone). No Oritech, trigo compactado e água viram biopolímero e depois plástico.
          Látex do Industrial Foregoing faz borracha seca, que assa em plástico.
          Essas rotas pedem mais espaço e mais tempo. Em troca, funcionam em qualquer lugar, inclusive numa base sem óleo por perto.""",
          "immersiveengineering:biodiesel_bucket;~oritech:raw_biopolymer*4;~industrialforegoing:latex_bucket;?Produzi plástico ou lubrificante sem usar petróleo.", "p18oil_bio2|p18oil_bio1", "100;C:suprimentos_culinaria"),
    ]


def _transport() -> list[dict]:
    return [
        N("p18oil_t00", "Do tanque ao destino", "Tubo, trem, estrada ou mar",
          """Tubo é o caminho mais simples para perto. Pipez, Mekanism e os canos do Create levam fluido sem veículo. Ender Tank e Tesseract resolvem distância sem rota física.
          Trem, caminhão e navio são escolha de estilo e de escala. Nenhuma receita exige transporte físico.
          Antes de projetar uma rota, conte quanto o destino gasta por minuto. Um tanque grande com entrega rara costuma bastar.""",
          "?Escolhi como levar fluido até onde ele é usado.", "", "30", icon="create:fluid_pipe"),
        N("p18oil_t1", "Leve no bolso", "Galões e latas",
          """O Canister do Diesel Generators guarda fluido e não perde o conteúdo quando você quebra e pega o bloco. O Jerrycan do Immersive Engineering vai na mão e enche tanques.
          Eles são perfeitos para dar partida em um motor longe da base ou para socorrer um veículo sem combustível.
          Leve um de reserva em toda expedição com motor.""",
          "createdieselgenerators:canister;immersiveengineering:jerrycan", "p18oil_t00", "50;minecraft:bucket*2"),
        N("p18oil_t2", "Doca de fluidos", "Portable Fluid Interface",
          """Um par de Portable Fluid Interfaces, um no veículo e outro na base, se liga quando os dois ficam frente a frente. Depois disso, bombas passam o fluido como em um tubo normal.
          Funciona em trens, gantries e outras estruturas móveis do Create. Deixe um bloco de folga e alinhe a altura.
          Se não conecta, confira se as faces se olham e se a estrutura parou de verdade. Horário com espera ajuda os trens.""",
          "create:portable_fluid_interface*2;create:mechanical_pump*2", "p18oil_t00", "70;create:fluid_pipe*16"),
        N("p18oil_t3", "Vagão-tanque", "Trem com horário para combustível",
          """Monte Fluid Tanks sobre um bogie, com uma Portable Fluid Interface virada para a plataforma. No horário, mande o trem esperar até o fluido encher e depois até esvaziar.
          Uma parada na refinaria e outra no consumidor formam uma rota completa. Sinais evitam que o trem de carga prenda a linha dos passageiros.
          O projeto ascension_fuel_rail_terminal traz três braços de carga cobertos. Assente os trilhos sobre o lastro e alinhe a interface com o vagão.""",
          "?Um trem fez uma volta com fluido e descarregou sozinho.", "p18oil_t2 p11tr_04", "100;create:track*16", icon="create:fluid_tank"),
        N("p18oil_t4", "Locomotiva abastecida", "Tanque de combustível para trens",
          """O Steam ’n’ Rails tem um Fuel Tank para trens e uma Portable Fuel Interface para abastecer na estação. Um trem com combustível acelera melhor que um trem sem.
          O trem anda mesmo sem combustível. Use quando a rota for longa ou pesada.""",
          "railways:fuel_tank;railways:portable_fuel_interface", "p11tr_04", "70;T:pecas_engenharia"),
        N("p18oil_t5", "Teste antes de encher", "Fluido dentro de veículo físico",
          """Montar, mover e desmontar um veículo com tanque cheio é o momento de maior risco. O comportamento muda com o mod, o tipo de tanque e o tamanho do veículo.
          Teste com pouca carga: coloque 1 balde, monte, ande, desmonte e confira o tanque. Repita saindo e voltando ao mundo. Só depois encha de verdade.
          Se o fluido sumir ou o tanque se dividir, leve vazio e abasteça no destino com galão ou interface.""",
          "?Fiz o teste de 1 balde: montar, mover, desmontar e reabrir o mundo.", "p18oil_t1", "80;minecraft:bucket*4", icon="minecraft:bucket"),
        N("p18oil_t6", "Caminhão de abastecimento", "Offroad com tanque e engate",
          """Um chassi do Offroad com tanque pequeno leva combustível até a mina ou o canteiro. Ponha o peso baixo e centralizado: tanque alto faz o caminhão tombar em curva.
          Planeje a descarga. Um trecho plano, uma marca no chão e uma interface na altura certa valem mais que um tanque maior.
          Veículo elétrico ou mecânico não precisa de combustível. Ele também pode transportar.""",
          "offroad:wheel_mount*4;createdieselgenerators:oil_barrel*2;?Fiz uma entrega por estrada.", "p18oil_t5", "90;T:pecas_engenharia"),
        N("p18oil_t7", "Abasteça a frota", "Barco, avião e submarino",
          """O Boat Engine do High Seas queima combustível (veja no item o que ele aceita) e avisa quando acaba. Um dirigível usa o Adjustable Burner. Hélices do Create só precisam de rotação, que pode vir de um Diesel Engine a bordo.
          Reserve metade do combustível para a volta. Marque no mapa os pontos em que dá para reabastecer.
          Submarino do Deep Seas gasta rotação e oxigênio. Um motor a combustão a bordo ocupa espaço e pede um escape bem planejado.""",
          "create_high_seas:boat_engine;?Completei uma viagem de ida e volta com reserva.", "p18oil_t1", "90;T:kit_exploracao"),
        N("p18oil_t8", "Do poço ao foguete", "Combustível espacial com o seu óleo",
          """A Fuel Refinery do Ad Astra transforma 5 mB de óleo em 5 mB de Fuel, com pouca energia. Ela aceita o óleo cru de todos os mods deste capítulo.
          Diesel e biodiesel prontos também entram no tanque do foguete, sem passar por essa refinaria. Os motores do Cosmonautics aceitam diesel, gasolina, querosene, GLP, nafta e hidrogênio.
          Quem prefere não extrair nada pode usar Cryo Fuel ou biodiesel. O foguete voa igual.""",
          "ad_astra:fuel_bucket*3;ad_astra:oil_bucket", "sp_infra", "80;T:suprimentos_espaco"),
        N("p18oil_t9", "Venda o excedente", "Amadron compra combustível",
          """O Amadron Tablet, do PneumaticCraft, troca fluidos por esmeraldas com entrega por drone. Ele paga 1 esmeralda por 1.000 mB de GLP, 2.000 de gasolina, 3.000 de querosene ou 4.000 de diesel.
          Cadastre o tanque e o baú com o botão direito. Só entram os fluidos do próprio PneumaticCraft.
          Comprar óleo cru custa 1 esmeralda por 1.000 mB. Refinar óleo comprado e vender de volta dá prejuízo.""",
          "pneumaticcraft:amadron_tablet;minecraft:emerald*8", "p18oil_pn3", "80;minecraft:emerald*2"),

        # Lugares e projetos
        N("p18oil_v1", "A refinaria parada", "Vestígios da indústria antiga",
          """A Refinaria Petroquímica Abandonada guarda máquinas de refino, tanques e peças. As equipes saíram sem desligar tudo, e parte do equipamento ainda pode ser levada.
          Procure um Surface Scanner, controladores de torre e motores do Diesel Generators. Use Wrench ou picareta e confira o item antes de quebrar o próximo.
          Os baús são individuais em multijogador, mas os blocos são de quem chegar primeiro. Combine a divisão.""",
          "S:ascension:oil_refinery_complex|Refinaria Petroquímica Abandonada;~tfmg:surface_scanner;~createdieselgenerators:diesel_engine", "", "100;T:kit_exploracao", icon="tfmg:steel_distillation_controller"),
        N("p18oil_v2", "A plataforma no horizonte", "Extração em alto-mar",
          """A plataforma abandonada mostra como organizar uma extração no mar: poço no centro, tanques longe dos alojamentos e doca do lado abrigado do vento.
          Leve barco ou submarino e ar para mergulho. Os conveses altos têm bordas abertas.
          O que você recuperar aqui já serve para começar o seu próprio poço, sem fabricar tudo do zero.""",
          "S:ascension:ocean_platform|Plataforma de Petróleo;~tfmg:pumpjack_base;~createdieselgenerators:pumpjack_bearing", "", "100;T:kit_exploracao", icon="createdieselgenerators:pumpjack_head"),
        N("p18oil_p1", "Projeto: poço próprio", "Schematic ascension_oil_well",
          """Carregue ascension_oil_well na Schematic Table e confira a prévia sobre o chunk que você marcou. A base mede 17 × 17 e precisa do furo central livre até a rocha-mãe.
          O Schematicannon coloca base, tubo, bomba, tanque e sala. A viga, a cola e a coluna de tubos ficam por sua conta.
          Está pronto quando o tanque enche sem você por perto.""",
          "?Meu poço funciona e está ligado a um tanque.", "p18oil_cd3|p18oil_tf2", "150;C:pacote_decoracao", icon="create:schematic", shape="hexagon"),
        N("p18oil_p2", "Projeto: refinaria modular", "Schematic ascension_oil_refinery",
          """O projeto tem duas torres de tanque, queimadores embaixo e saídas em três alturas. Aplique o Distillation Controller à mão e acenda os queimadores antes de ligar o óleo.
          Troque os caldeirões de amostra pelos seus tanques. Deixe corredor de 3 blocos entre as torres para manutenção.
          Uma torre pode ficar para óleo cru e a outra para reserva ou óleo pesado.""",
          "?Minha refinaria faz pelo menos dois produtos sem parar.", "p18oil_cd4|p18oil_tf4|p18oil_pn3", "150;C:pecas_engenharia", icon="create:schematic", shape="hexagon"),
        N("p18oil_p3", "Projeto: parque de tanques", "Schematic ascension_tank_farm",
          """Quatro tanques em bacias de contenção, um tubo central e uma válvula por tanque. Separe um produto por tanque e abra só uma válvula por vez.
          Placas ou Display Links ajudam a ler o nível de longe. Um comparador encostado no tanque dá sinal conforme o volume.
          Deixe um tanque vazio para emergência e manutenção.""",
          "create:fluid_tank*36;create:fluid_valve*4;?Meu parque guarda pelo menos três fluidos separados.", "p18oil_t00", "120;C:pacote_decoracao", icon="create:schematic", shape="hexagon"),
        N("p18oil_p4", "Projeto: navio-tanque", "Schematic ascension_oil_tanker",
          """O arquivo ascension_oil_tanker é um casco parado, com três tanques, tubo de convés e ponte. Faltam leme, motor e lastro, que você instala conforme o High Seas.
          Monte na água ou em doca alagada e verifique a flutuação com os tanques vazios. Depois repita com um tanque pela metade.
          Se o conjunto ficar pesado demais para o servidor, use o navio como decoração do porto e transporte por trem.""",
          "?Testei o casco vazio e com pouca carga, e voltei ao porto.", "p18oil_t5 p18oil_t7", "200;C:pecas_engenharia", icon="create:schematic", shape="hexagon"),
        N("p18oil_p5", "Projeto: porto de combustível", "Junte poço, refino e frota",
          """Um porto completo recebe óleo, refina, guarda e distribui. Use a doca costeira, o parque de tanques e a refinaria como peças, e ligue o terminal ferroviário se tiver trem.
          Coloque o ponto de abastecimento de foguetes perto do parque de tanques: a Fuel Refinery e o Fuel Loader fecham a rota até a plataforma.
          É um projeto para fazer em grupo e sem pressa. Termine uma parte utilizável por vez.""",
          "?Um veículo ou foguete saiu abastecido pelo meu porto.", "p18oil_p2 p18oil_p3", "250;C:pecas_engenharia;C:pacote_decoracao", icon="create:schematic", shape="hexagon", size=1.25),
    ]


def build() -> list[dict]:
    return [
        tree_chapter("petroleo_extracao_refino", "Petróleo · Extração e refino",
                     "Seis formas de extrair e refinar. Escolha uma.", "createdieselgenerators:crude_oil_bucket", _extraction()),
        tree_chapter("petroleo_quimica_aplicacoes", "Petróleo · Química e aplicações",
                     "Plástico, borracha, lubrificante, motores e rotas sem petróleo.", "tfmg:plastic_sheet", _chemistry(),
                     links=["p11ca_04", "p18oil_ponte"]),
        tree_chapter("petroleo_transporte_projetos", "Petróleo · Transporte e projetos",
                     "Leve o combustível e construa em escala.", "railways:fuel_tank", _transport()),
    ]
