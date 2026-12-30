"""Fase 18: guias avançados de Create (engenharia, addons, ferrovia e veículos)."""
from questbook_data.p18_common import N, relayout, tree_chapter


def _engineering() -> list[dict]:
    return [
        N("p18cr_e01", "A Conta do Stress", "Meça antes de ampliar",
          """Toda máquina tem um consumo por RPM. Multiplique pelo RPM do trecho e você sabe quanto SU ela pede. Exemplo: uma peça que gasta 4 SU por RPM pede 128 SU a 32 RPM.
          Some as máquinas ligadas e compare com a capacidade no Stressometer. Os óculos mostram os dois números no item e na rede.
          Guarde uma folga. Rede no limite para inteira quando alguém liga mais uma prensa.""",
          "create:stressometer*2;?Anotei a capacidade e o consumo de uma rede minha", rewards="70;create:shaft*8"),
        N("p18cr_e02", "Velocidade por Setor", "Acelere só quem precisa",
          """O Rotational Speed Controller define o RPM de um ramo pelo painel lateral. A saída é uma engrenagem grande colocada em cima dele.
          Ponha um na entrada de cada setor. Misturadores podem correr enquanto a esteira segue devagar, e o consumo cai junto com a velocidade.
          Se a engrenagem de cima não gira, vire o eixo dela com a Wrench: ela só encaixa no controlador em uma direção.""",
          "create:rotation_speed_controller", "p18cr_e01", "80;T:pecas_engenharia"),
        N("p18cr_e03", "Disjuntor da Fábrica", "Desligue um ramo, salve o resto",
          """O Overstress Clutch solta o ramo dele quando a rede fica sobrecarregada, depois de uma espera ajustável. O restante da fábrica continua girando.
          Instale um antes de cada setor secundário. Quando resolver a causa, clique nele com a Wrench para religar.
          Se ele desarmar sempre, o ramo está grande demais para a geração. Trocar por um eixo comum só devolve a parada geral.""",
          "create_connected:overstress_clutch*2", "p18cr_e01", "80;create:shaft*8"),
        N("p18cr_e04", "Bateria Cinética", "Guarde rotação para o pico",
          """A Kinetic Battery armazena esforço em vez de FE. Sem redstone, ela carrega pela frente; com redstone, devolve capacidade à rede em velocidade fixa.
          Carregue nas horas paradas e descarregue quando a linha pesada ligar. Em fila, as baterias duram mais; em paralelo, sustentam mais máquinas.
          Ela guarda a carga ao virar item. Se não carrega, a rede não tem sobra de SU ou o sinal ficou ligado.""",
          "create_connected:kinetic_battery*2", "p18cr_e02|p18cr_e03", "100;T:pecas_engenharia"),
        N("p18cr_e05", "Relógio de Processos", "Um pulso, várias ordens",
          """O Sequenced Pulse Generator executa uma lista de sinais com tempo definido. Serve para abrir a comporta, esperar, prensar e liberar, sempre na mesma ordem.
          Ele usa um Control Chip, feito em montagem sequencial com chapa de ouro, Electron Tube e redstone em 3 voltas. Um pulso por trás começa a lista; pela lateral, cancela.
          Ligue um comparador para acompanhar a etapa atual. Se a sequência recomeça sem parar, o sinal de entrada está contínuo.""",
          "create_connected:sequenced_pulse_generator;create_connected:control_chip", "p18cr_e02", "110;create:electron_tube*4"),
        N("p18cr_e06", "Lotes, Não Unidades", "Encha antes de processar",
          """Vento, pacotes e trens rendem mais quando recebem pilhas completas. O truque é segurar os itens até formar um lote e só então liberar.
          Use um Smart Observer para perceber quando o item certo chega e um funil de latão para mandar a quantidade exata. No vento, uma pilha leva bem menos tempo do que os mesmos itens passando um a um.
          Lote travado costuma ter um intruso na fila. Reserve uma saída para tudo o que não combinar com o filtro.""",
          "create:content_observer;create:filter*2", "", "80;create:brass_ingot*4"),
        N("p18cr_e07", "Catalisador de Vento Fechado", "Lave itens sem água pela base",
          """O Empty Fan Catalyst recebe o material e passa a tratar o ar como se fosse água, lava ou fogo, sem escorrer nem incendiar nada em volta.
          Para lavar, encha um deles com um balde de água no Spout. Alinhe ventilador, catalisador e Depot. Troque o bloco e a mesma bancada muda de função.
          Se o item não muda, veja no JEI qual catalisador a receita usa e se o ar realmente chega ao Depot.""",
          "create_connected:empty_fan_catalyst;create_connected:fan_splashing_catalyst", "p18cr_e06", "90;create:andesite_alloy*12"),
        N("p18cr_e08", "Lavagem de Minério em Linha", "De bruto a pepita sem tocar",
          """Uma linha completa: ferro bruto nas rodas de britagem, Crushed Raw Iron na esteira, água no vento e pepitas no cofre. Cada unidade lavada rende 9 pepitas e, às vezes, redstone.
          Ponha o catalisador de água acima da esteira e deixe o trecho comprido o bastante para o item não sair antes da hora.
          Se aparecer minério sujo no cofre, reduza o RPM da esteira. O ventilador não processa mais rápido com mais rotação.""",
          "minecraft:iron_nugget*64;?A linha lavou uma pilha sem ajuda", "p18cr_e07", "110;T:pecas_engenharia"),
        N("p18cr_e09", "Montagem Sequencial sem Etapa Pulada", "Uma máquina para cada passo da receita",
          """Em uma receita sequencial, o JEI mostra a peça inicial, as etapas e o número de voltas. Monte um Deployer ou prensa para cada etapa, na ordem exibida.
          Treine com o Steam Engine portátil do Stuff & Additions: chapa de latão, Cogwheel, Large Cogwheel, Propeller e Andesite Alloy, em 3 voltas.
          Etapa pulada significa Deployer sem item. Um baú com funil para cada máquina evita que uma falta estrague o circuito inteiro.""",
          "create_sa:steam_engine", "p18cr_e06", "110;create:cogwheel*8"),
        N("p18cr_e10", "Meta de Estoque", "A fábrica repõe o que falta",
          """O Factory Gauge acompanha um item da rede e pede ingredientes quando o estoque cai. Você define a quantidade e o endereço da oficina; ele cuida do resto.
          Ligue os medidores dos ingredientes ao medidor do produto. A saída precisa voltar para um inventário da mesma rede, senão ele pede para sempre.
          Conexão verde quer dizer meta cumprida. Um Repackager antes da oficina evita que duas encomendas se misturem.""",
          "create:factory_gauge*2", "p18cr_e06", "130;T:pecas_engenharia"),
        N("p18cr_e11", "Painel da Fábrica", "Veja o problema antes que ele cresça",
          """Um Display Link lê a máquina em que foi preso e envia o dado a um Display Board. Estoque, stress, velocidade e trens podem dividir a mesma parede.
          Clique primeiro no painel com o Link na mão e depois coloque-o na fonte. O Display Board precisa de rotação para virar as letras.
          Painel que não muda está sem rotação ou tem redstone no Link, que congela o envio até o sinal sair.""",
          "create:display_link*2;create:display_board*4", "p18cr_e10", "110;create:brass_ingot*8"),
        N("p18cr_e12", "Pedido por Botão", "Reabasteça a oficina com um pulso",
          """O Redstone Requester guarda um pedido pronto e o repete a cada pulso. Bom para kits: trilhos e lastro, comida de expedição, munição.
          Vincule-o a um Stock Link antes de posicionar, monte a lista na tela e escreva o endereço de entrega. Um botão no lugar certo vira um almoxarifado.
          Se nada chega, teste o mesmo pedido pelo Stock Ticker. Funcionou lá, o erro está no endereço ou na rede do Requester.""",
          "create:redstone_requester;create:package_filter", "p18cr_e10", "110;create:cardboard*8"),
        N("p18cr_e13", "Prova de Carga", "Quebre a fábrica de propósito",
          """Antes de ampliar, provoque três falhas: encha o destino, tire um ingrediente e derrube a rotação. O Brake serve para isso: com redstone, ele sobrecarrega a rede e para tudo.
          Observe onde os itens param. A linha boa trava limpa e volta sozinha quando a causa some. A ruim derrama itens, mistura estoques ou exige desmontar algo.
          Anote cada ponto que pediu sua mão e resolva com sensor, saída extra ou disjuntor.""",
          "?Testei destino cheio, falta de ingrediente e queda de rotação;create_connected:brake", "p18cr_e03 p18cr_e10", "160;C:pecas_engenharia", shape="diamond"),
    ]


def _addons() -> list[dict]:
    return [
        N("p18cr_a01", "Um Bloco, Duas Entradas", "Junte dois inventários com a Bridge",
          """O Inventory Access Port estende um inventário até um canto apertado. Dois deles formam a Inventory Bridge, que dá acesso a dois inventários ao mesmo tempo.
          Encoste a ponte entre os baús e ligue o funil nela. Os filtros dizem para qual lado cada item vai.
          Item recusado não combina com nenhum filtro. A ponte não guarda nada, só encaminha.""",
          "create_connected:inventory_bridge", "", "70;create:andesite_alloy*8"),
        N("p18cr_a02", "Copycats · Peças com a Cara da Parede", "Esconda eixo e cano à vista",
          """Os blocos Copycat copiam a aparência do material que recebem. Há camadas, rampas, eixos, engrenagens e canos que continuam funcionando.
          Clique com o bloco desejado para aplicar e clique de novo para girar. A Wrench retira o material.
          O Copycat Block sai do zinco no cortador de pedra. Comece trocando os Shafts que atravessam a sala.""",
          "copycats:copycat_block*8;copycats:copycat_shaft*2", "", "70;create:zinc_ingot*8"),
        N("p18cr_a03", "Passarela de Manutenção", "Ande pela fábrica sem pisar na linha",
          """O Create Deco traz passarelas, corrimãos, suportes e cascos em vários metais. Eles deixam a manutenção acessível e a obra com cara de indústria.
          Corte passarelas a partir do lingote no cortador de pedra e use os suportes para fechar o vão. Peças de andesito combinam com a primeira oficina.
          Planeje o corredor antes das máquinas. Um bloco livre ao lado de cada eixo evita desmontagens.""",
          "createdeco:brass_catwalk*16;createdeco:andesite_support*8", "p18cr_a02", "80;T:pacote_decoracao"),
        N("p18cr_a04", "Moeda de Oficina", "Um caixa para a equipe",
          """O Create Deco cunha moedas: uma pepita de latão sob a prensa vira uma moeda, e quatro moedas formam uma pilha.
          Combine com Table Cloths e um Stock Ticker para montar uma loja. O cliente escolhe na mesa, paga no caixa e recebe um pacote.
          Defina com o grupo quem pode cunhar. Moeda feita sem combinar perde o sentido em poucos dias.""",
          "createdeco:brass_coin*16;create:white_table_cloth", "p18cr_a03", "80;create:cardboard*8"),
        N("p18cr_a05", "Cinzel Mecânico", "Troque o padrão da parede em série",
          """O Rechiseled muda o desenho de um bloco sem gastar material extra. O Mechanical Chisel, do Rechiseled: Create, faz isso com rotação.
          Monte a máquina com um Andesite Casing e um cinzel, ligue o eixo e alimente os blocos por esteira ou funil. Escolha o desenho antes de soltar uma pilha.
          Teste uma unidade. Alguns padrões têm versão que se conecta aos vizinhos e outra isolada, com nomes parecidos.""",
          "rechiseledcreate:mechanical_chisel", "p18cr_a02", "80;T:pacote_decoracao"),
        N("p18cr_a06", "Tanque com Boca", "Encha e esvazie sem encanar",
          """Fluid Tanks do Create não aceitam baldes na mão. A Fluid Hatch, do Create: Dragons Plus, resolve: presa ao tanque, ela troca líquido com o recipiente que você segura.
          Clique para despejar no tanque. Agache e clique para encher o recipiente. Funciona bem perto da bancada, onde cano atrapalha.
          Se nada muda, o tanque guarda outro líquido ou já está cheio.""",
          "create_dragons_plus:fluid_hatch", "", "60;create:copper_sheet*8"),
        N("p18cr_a07", "Experiência no Encanamento", "Guarde níveis em tanque",
          """O Enchantment Industry trata experiência como líquido. A Experience Hatch, presa a um tanque, recebe os seus níveis com um clique e devolve com Shift + clique.
          Faça a Hatch aplicando um Block of Experience na Fluid Hatch. A quantidade de cada clique fica no painel.
          Cano furado solta orbes no chão. Feche o circuito antes de despejar seus níveis.""",
          "create_enchantment_industry:experience_hatch", "p18cr_a06", "90;minecraft:experience_bottle*8"),
        N("p18cr_a08", "Moa a Experiência", "Pepitas de XP viram líquido",
          """O Mechanical Grindstone desfaz experiência sólida. Coloque um sobre um Item Drain para formar a base e outro por cima para moer.
          As Crushing Wheels soltam pepitas de experiência junto com o minério. Leve-as por esteira até a pedra e guarde o líquido em um tanque.
          A mesma pedra lixa itens, como a Sand Paper. Isso acelera o Rose Quartz polido dos Electron Tubes.""",
          "create_enchantment_industry:mechanical_grindstone*2", "p18cr_a07", "90;create:andesite_alloy*12"),
        N("p18cr_a09", "Encantador a Blaze", "Escolha o nível, receba o encanto",
          """O Blaze Enchanter faz o papel da mesa de encantamento, movido a experiência líquida. Ele nasce de um Blaze Burner, de uma mesa e do molde Blaze Upgrade.
          Defina o nível no painel e entregue o item. Um item no filtro vira modelo: só saem encantos que servem para ele.
          Nível mais alto não é sempre melhor, porque alguns encantos somem da lista. Um Mechanical Arm alimenta e retira sozinho.""",
          "create_enchantment_industry:blaze_enchanter", "p18cr_a07", "130;T:suprimentos_magia"),
        N("p18cr_a10", "Impressora de Livros", "Copie manuais, horários e etiquetas",
          """A Printer copia livros escritos, livros encantados, horários de trem e Clipboards. Também dá nome a itens e muda o endereço de pacotes.
          Ponha o modelo no filtro, mande o líquido que a receita pede e passe os itens por baixo. O JEI lista o líquido de cada tipo de cópia.
          Se ela não imprime, confira se o item que passa embaixo é a versão em branco correta.""",
          "create_enchantment_industry:printer", "p18cr_a07", "110;minecraft:book*8"),
        N("p18cr_a11", "Fritadeira Mecânica", "Batata, óleo e fogo",
          """O Bitterballen leva a fritura ao Create. Triture sementes de girassol e misture com água no Basin aquecido para obter Frying Oil.
          Ponha a Mechanical Fryer sobre outro Basin, com fogo embaixo e óleo dentro. Batata cortada vira porção; cada fritura gasta 125 mB de óleo.
          Fritadeira parada pede calor ou óleo. Separe esse Basin do óleo de motor para não trocar os canos.""",
          "create_bic_bit:mechanical_fryer;create_bic_bit:fries*8", "", "80;T:suprimentos_culinaria"),
        N("p18cr_a12", "Queijo de Prateleira", "Leite, prensa e paciência",
          """O queijo começa com leite e verruga do Nether triturada em um Basin aquecido. O leite coalhado passa pela prensa e sai como queijo verde.
          Coloque o queijo no chão e espere envelhecer. Quando chegar ao ponto, use favo para encerar e parar o tempo; um machado retira a cera.
          Faça uma prateleira longe da passagem. Quebrar cedo demais devolve um queijo ainda jovem.""",
          "create_bic_bit:aged_cheese", "p18cr_a11", "90;T:suprimentos_culinaria"),
        N("p18cr_a13", "Castanhas em Linha", "Quebre, cubra e sirva",
          """O Garnished espalha árvores de castanhas pelo mundo e usa máquinas do Create para prepará-las. O Millstone quebra a casca; as rodas rendem um pouco mais.
          Depois da casca, a amêndoa recebe a cobertura Garnish: aplique o composto com um Deployer ou 250 mB do líquido no Spout.
          Plante uma muda perto da base. Colheita, moinho, Spout e baú cabem em uma linha curta.""",
          "garnished:cracked_almond*8;garnished:almond*4", "p18cr_a11", "80;T:suprimentos_culinaria"),
        N("p18cr_a14", "Ferramentas a Vapor", "Água e combustível na mão",
          """O Stuff & Additions cria equipamento movido a água e combustível. A Portable Drill quebra quase tudo e usa os dois.
          Para reabastecer, segure a ferramenta na outra mão e jogue carvão ou água. Um Filling Tank no inventário repõe a água sozinho; o de combustível é o Fueling Tank.
          Ferramenta sem força está seca. Leve um tanque de cada antes de descer para a mina.""",
          "create_sa:portable_drill;create_sa:small_filling_tank", "", "110;minecraft:coal*16"),
        N("p18cr_a15", "Pega-Bloco e Chicote Mecânico", "Mova blocos e evite quedas",
          """O Block Picker segura e carrega um bloco à distância, usando água. O Grapplin Whisk prende em superfícies e puxa você, ótimo para cavernas e copas de árvore.
          Treine o Whisk em lugar baixo. O próprio item recomenda botas de slime, porque o impulso é forte.
          Ligue o Picker só na hora de mover. Ele gasta água enquanto trabalha.""",
          "create_sa:block_picker;create_sa:grapplin_whisk", "p18cr_a14", "110;T:kit_exploracao"),
        N("p18cr_a16", "Drone de Latão", "Um ajudante que voa ao seu lado",
          """O Brass Drone segue quem carrega o Drone Controller. Módulos acrescentam carga, mineração e transporte de criaturas.
          Monte-o em Mechanical Crafters. Com o controle, ligue ou desligue o módulo e ajuste a distância do drone.
          Drone parado longe de você quer dizer controle fora do inventário. Teste a carga com itens baratos na primeira viagem.""",
          "create_sa:brass_drone_item;create_sa:drone_controller", "p18cr_a14", "140;T:pecas_engenharia"),
        N("p18cr_a17", "Ferro Fundido e Molde", "Primeiros passos no Big Cannons",
          """O Big Cannons fabrica canhões com fundição de verdade. Ferro e carvão compactados com calor viram Cast Iron; a Basin Foundry Lid derrete o metal.
          Monte o molde com Casting Sand, encha com metal líquido e espere endurecer. Depois a Cannon Drill abre o furo: ela pede água e a mesma velocidade do torno.
          Comparador no molde vai de 0 a 14 enquanto enche e marca 15 quando a peça está pronta.""",
          "createbigcannons:cast_iron_ingot*16;createbigcannons:casting_sand*16;createbigcannons:cannon_drill", "", "120;T:pecas_engenharia"),
        N("p18cr_a18", "Canhão no Suporte", "Monte, aponte e só depois carregue",
          """O Cannon Mount segura o canhão, e a rotação o levanta ou gira. Sinal na face do martelo monta a peça; sinal na face do canhão aceso dispara.
          Carregue com o canhão desmontado, com o projétil à frente e a carga atrás dele. O Cannon Loader com Ram Head empurra tudo em linha.
          Ferro fundido aguenta com segurança 2 Powder Charges. Carga demais estoura o cano, e carga de menos trava o tiro. Teste longe da base e fora de claims alheios.""",
          "createbigcannons:cannon_mount;createbigcannons:cannon_loader;createbigcannons:ram_head", "p18cr_a17", "150;createbigcannons:solid_shot*4"),
    ]


def _rails() -> list[dict]:
    return [
        N("p18cr_t01", "Desvio com Memória", "Um trilho, vários destinos",
          """O Track Switch marca o trilho em que uma linha se divide e decide para onde vai o trem que passa. Prenda-o logo antes da bifurcação.
          Clique para virar à direita e agache para virar à esquerda. Um comparador lê a posição: 1 à esquerda, 0 reto, 2 à direita.
          Trens com horário escolhem a própria rota. Use o desvio para manobra manual e pátios.""",
          "railways:track_switch_andesite", "p11tr_04", "80;create:track*16"),
        N("p18cr_t02", "Engate sem Desmontar", "Deixe vagões e siga viagem",
          """O Track Coupler solta e prende vagões com o trem montado. Ele permite que uma locomotiva sirva a várias minas.
          Prenda-o ao trilho e ajuste com a Wrench o vão entre as marcas e o modo: engatar, soltar ou os dois.
          Vagão que não solta parou fora das marcas. Use uma estação para acertar sempre o mesmo ponto.""",
          "railways:track_coupler", "p18cr_t01", "100;create:railway_casing"),
        N("p18cr_t03", "Apito de Chamada", "O trem vem até você",
          """O Conductor Whistle liga você a um condutor e ao trem dele. Depois, basta apontar um trilho ou estação e o trem parte para lá.
          Clique primeiro no condutor já a bordo. A chamada substitui o horário automático até você dispensá-la.
          O trem precisa de caminho livre até o ponto. Sinal fechado e linha sem ligação travam a chamada.""",
          "railways:conductor_whistle", "p11tr_04", "80;T:kit_exploracao"),
        N("p18cr_t04", "Handcar de Inspeção", "Percorra a via sem chamar o trem",
          """O Handcar é um carrinho de mão para trilhos do Create. Serve para vistoriar obras, alcançar um sinal com defeito e fugir da caminhada.
          Coloque-o na via, conduza e recolha com a Wrench quando terminar. Ele não carrega frota, só você.
          Confira a posição dos trens com horário antes de entrar na linha.""",
          "railways:handcar", "p11tr_04", "70;create:track*16"),
        N("p18cr_t05", "Correio na Estação", "Pacotes que pegam o trem",
          """O Postbox fica ao lado de uma estação e troca pacotes com os trens que param nela. Ele continua atendendo mesmo em chunk descarregado.
          Dê um endereço à caixa. Pacote com outro destino entra no próximo trem e sai na estação certa.
          Pacote preso no Postbox tem endereço que nenhuma outra caixa usa. Confira espaço extra e letra trocada.""",
          "create:white_postbox*2", "p11tr_08", "120;create:cardboard*16"),
        N("p18cr_t06", "Estação que Acorda a Base", "Carregue o chunk só quando o trem chega",
          """O Brass Chunk Loader encostado em uma estação ativa uma área de 3x3 chunks quando o trem para ali. Na partida, a área volta a dormir.
          O carregador vazio precisa capturar um Ghast com um clique. Ao lado da estação ele não pede rotação; fora dela, sim.
          Prefira isso a manter a mina carregada o dia todo. O servidor agradece.""",
          "create_power_loader:brass_chunk_loader", "p18cr_t05", "150;T:pecas_engenharia"),
        N("p18cr_t07", "Rolo Compactador", "Estrada e lastro em uma passada",
          """O Mechanical Roller limpa o terreno e troca a camada de baixo pelo material escolhido. Preso a um trem, prepara a faixa ao longo da via.
          Escolha o material com o veículo desmontado e coloque um baú com pedra no conjunto. O modo de preenchimento fecha buracos até o chão.
          O bloco quebrado nem sempre cai como item. Não passe o rolo sobre algo que você queira guardar.""",
          "create:mechanical_roller*3", "p18cr_t04", "120;minecraft:gravel*64"),
        N("p18cr_t08", "Vagão de Passageiros", "Porta, corrimão e poltrona",
          """Bells & Whistles cuida do acabamento do trem: degraus, corrimãos, faróis e plataformas. Interiors traz cadeiras que prendem o passageiro durante a viagem.
          Use Station Platform na altura da porta. Com a Wrench, troque os braços da cadeira e, agachado, o encosto.
          Deixe um corredor livre e confira, com o trem parado, se a porta alcança a plataforma.""",
          "bellsandwhistles:station_platform*16;bellsandwhistles:headlight*2;interiors:red_chair*2", "p11tr_02", "80;T:pacote_decoracao"),
        N("p18cr_t09", "Pane na Linha", "Recupere um trem sem perder a carga",
          """Trem parado fora da estação tem três causas comuns: sinal fechado, horário que aponta para um nome antigo ou falta de motorista.
          Vá até ele, assuma os controles e leve-o à estação mais próxima. Só ali ele desmonta com segurança. A Wrench também recoloca um trem em trilho próximo.
          Depois de consertar, faça uma volta vazia. Um registro simples das paradas ajuda a achar o próximo defeito.""",
          "?Levei um trem parado até a estação e corrigi a causa;create:track_signal*4", "p18cr_t02|p18cr_t03|p18cr_t05", "120;T:pecas_engenharia", shape="diamond"),
    ]


def _vehicles() -> list[dict]:
    return [
        N("p18cr_v01", "Raio X do Veículo", "Veja peso e forças antes de voar",
          """O Contraption Diagram abre um desenho do veículo montado, com as forças que atuam nele. É a forma mais rápida de achar um lado pesado.
          Clique com ele no veículo parado, depois com os motores ligados. Compare a sustentação com o peso e procure forças fora do centro.
          Mova baús e motores antes de aumentar a potência. Peso bem colocado dispensa correção.""",
          "simulated:contraption_diagram", "", "70;minecraft:paper*16"),
        N("p18cr_v02", "Cola que Não Pega no Hangar", "Honey Glue para veículos",
          """Honey Glue une blocos apenas em veículos físicos. Ela não prende as partes móveis comuns do Create, e por isso evita uniões por engano.
          Marque dois cantos e ajuste a área com Ctrl e a roda do mouse. Segurar Alt permite marcar um canto no ar.
          As duas colas podem conviver. O mel alcança a Super Glue sobreposta, mas o contrário não acontece.""",
          "simulated:honey_glue", "p18cr_v01", "70;minecraft:honey_bottle*4"),
        N("p18cr_v03", "Motor Portátil", "Rotação que viaja com você",
          """O Portable Engine queima combustível e gera rotação dentro do veículo. É o motor mais direto para carros, barcos e hélices pequenas.
          Abasteça à mão ou por funil e escolha o sentido do giro. Com Blaze Cake, ele entrega mais potência.
          A Engine Assembly da receita passa por 8 voltas de corte e prensa e falha em cerca de metade das tentativas. Separe chapas de ferro extras.""",
          "simulated:red_portable_engine", "p18cr_v01", "110;minecraft:coal*32"),
        N("p18cr_v04", "Acelerador e Volante na Mesma Mesa", "Comandos que respondem na medida",
          """A Throttle Lever dá um sinal de 0 a 15 arrastando o mouse. A Analog Transmission usa esse sinal para reduzir a velocidade de um eixo.
          Ligue a alavanca à transmissão e a transmissão à hélice ou às rodas. Você ganha aceleração gradual em vez de liga e desliga.
          Com o sinal no máximo, a transmissão se solta por completo. Use isso como ponto morto.""",
          "simulated:throttle_lever;simulated:analog_transmission", "p18cr_v03", "100;create:cogwheel*8"),
        N("p18cr_v05", "Leme que Gira", "Swivel Bearing nas superfícies",
          """O Swivel Bearing gira uma parte do veículo que continua com física própria. Serve a lemes, torres, braços e rodas de direção.
          Cole a peça na frente dele e dê rotação pela engrenagem. O eixo do meio atravessa sem ser afetado, então um motor pode continuar além da junta.
          Redstone solta a junta e ela gira livre. Se o leme fica mole no meio da curva, procure um sinal perdido.""",
          "simulated:swivel_bearing", "p18cr_v04", "110;create:shaft*8"),
        N("p18cr_v06", "Carga pelo Cabo", "Guincho, corda e reboque",
          """O Rope Winch enrola e solta corda com rotação. Do outro lado, um Rope Connector prende a carga.
          Clique nos dois com um Rope Coupling para ligar. Um guincho sempre precisa de um conector na outra ponta; dois guinchos não se ligam. A tesoura solta a corda.
          Levante devagar e mantenha a carga embaixo do centro de massa. Peso balançando derruba o veículo.""",
          "simulated:rope_winch;simulated:rope_connector;simulated:rope_coupling", "p18cr_v03", "110;minecraft:string*16"),
        N("p18cr_v07", "Broca de Túnel com Coleta", "Rockcutting Wheels e Auger Shaft",
          """Uma tuneladora precisa levar embora o que quebra. As Rockcutting Wheels cortam em volta de si, e o Auger Shaft recolhe os itens das peças de colheita ligadas na horizontal.
          Leve o eixo rosqueado até um baú no fim do veículo. O fluxo aparece no Auger Cog e também pelos óculos.
          O veículo trava na pedra quando avança mais rápido do que corta. Reduza a tração e mantenha a rotação da cabeça.""",
          "offroad:rockcutting_wheel*4;simulated:auger_shaft*4", "p18cr_v04", "130;T:pecas_engenharia"),
        N("p18cr_v08", "Pneus Monstruosos", "Terreno ruim pede carro largo",
          """O Monstrous Tire vence pedras e degraus que param um pneu comum. Em troca, exige mais espaço, mais torque e um chassi largo.
          Meça a roda antes de fechar a carroceria. Ponha motor e baús no nível dos eixos e deixe vão livre para a suspensão trabalhar.
          Faça a primeira subida de frente. De lado, a altura do pneu vira alavanca contra você.""",
          "offroad:monstrous_tire*4", "p18cr_v04", "120;T:kit_exploracao"),
        N("p18cr_v09", "Balão a Vapor", "Steam Vent no lugar do queimador",
          """O Steam Vent enche o balão com vapor. Assim como um Steam Engine, ele precisa de calor, água e tanque suficientes.
          Monte a caldeira abaixo do balão, regule a saída no painel e controle por redstone. Vários vents podem alimentar o mesmo balão.
          Leve água para a viagem. Se a altitude cai aos poucos, olhe a caldeira antes de jogar carga fora.""",
          "aeronautics:steam_vent;aeronautics:white_envelope*16", "p18cr_v01", "120;create:fluid_tank*2"),
        N("p18cr_v10", "Levitite · Peso que Some", "Flutuar não é subir",
          """Levitite Blend é um líquido que cristaliza com calor. Pronto, o cristal sustenta o veículo na altura em que ele está.
          Dê forma com um molde, aproxime uma fonte de calor e espere a reação se espalhar. Alguns blocos usados como molde são destruídos, e o cristal não volta a ser líquido.
          Você ainda precisa de hélice ou balão para subir. Em baixa velocidade, o material segura bastante o movimento.""",
          "aeronautics:levitite_blend_bucket;aeronautics:levitite*8", "p18cr_v09", "150;T:kit_exploracao"),
        N("p18cr_v11", "Asas de Verdade", "Sustentação pela velocidade",
          """O Propulsion: Simulated acrescenta asas leves. A Copycat Wing gera sustentação quando o avião anda; a versão simétrica só cria arrasto e serve para cauda e leme.
          Corte quatro asas de um lingote de zinco e aplique a textura que quiser. Distribua a área em torno do centro de massa.
          Avião que mergulha tem asa demais atrás. Avião que empina tem asa demais na frente.""",
          "createpropulsion:copycat_wing*8", "p18cr_v01", "100;create:zinc_ingot*8"),
        N("p18cr_v12", "Propulsor a Turpentine", "Resina de pinheiro nos tanques",
          """O Thruster do Propulsion: Simulated queima líquido e responde a redstone. A Turpentine serve e não depende de petróleo: triture troncos de abeto para obter Pine Resin e misture com água no Basin.
          Leve o combustível por cano e ligue o sinal só depois de encher. Oito propulsores em cubo 2x2x2 viram um só, abastecido apenas por trás.
          Propulsor apagado com combustível está sem redstone. Com redstone e sem chama, o líquido não serve ou entrou pelo lado errado.""",
          "createpropulsion:thruster*2;createpropulsion:turpentine_bucket", "p18cr_v11", "140;T:pecas_engenharia"),
        N("p18cr_v13", "Computador de Voo", "Quem divide a força é ele",
          """O Flight Control Computer recebe pedidos dos controladores e reparte a força entre Smart Vector Thrusters. Você pede altitude; ele decide quem empurra.
          Com o Flight Control Tool Gun, clique nos propulsores e controladores e depois no computador. Tudo precisa estar no mesmo veículo.
          Comece pela prévia de empuxo na tela. Ela mostra a divisão sem mover nada.""",
          "create_flight_control:flight_control_computer;create_flight_control:flight_control_tool_gun", "p18cr_v12", "170;T:pecas_engenharia"),
        N("p18cr_v14", "Bocal, Combustível, Autorização", "Smart Vector Thrusters prontos",
          """Um Smart Vector Thruster só empurra com três coisas: bocal instalado, combustível e estado ligado. Falta uma, e o computador o ignora.
          Clique com o Nozzle para instalar. Abasteça com lava, diesel, biodiesel, gasolina ou querosene pelas quatro faces ao redor do eixo do bocal.
          Espalhe os propulsores pelo casco. Todos no mesmo ponto empurram, mas não conseguem corrigir inclinação.""",
          "create_flight_control:smart_vector_thruster*4;create_flight_control:smart_vector_thruster_nozzle*4", "p18cr_v13", "180;T:pecas_engenharia"),
        N("p18cr_v15", "Altitude e Atitude no Automático", "Solte o comando por um minuto",
          """O Altitude Hold mantém a altura; o Attitude Hold mantém o nariz e as asas no lugar. Os dois gastam stress pelo eixo de baixo enquanto trabalham.
          Vincule-os ao computador e comece pelos ajustes prontos. Aumente P para corrigir com mais força e deixe D moderado.
          Se o veículo oscila cada vez mais, baixe P. Se ele desiste no meio, falta stress no eixo.""",
          "create_flight_control:altitude_hold;create_flight_control:attitude_hold", "p18cr_v14", "200;C:pecas_engenharia"),
        N("p18cr_v16", "Mar Aberto", "Boia, cabo e Seaglide",
          """A Buoy fica na superfície e marca o ponto de volta; também serve de assento e pode ser rebocada. O Seaglide puxa o nadador e gasta fome em vez de combustível.
          Deixe a boia sobre a entrada do mergulho e anote as coordenadas. Leve comida: o Seaglide desliga quando a barra acaba.
          Reboque por corda em velocidade baixa. Em alta, a boia quica na água.""",
          "create_high_seas:buoy;create_high_seas:seaglide", "", "90;T:kit_exploracao"),
        N("p18cr_v17", "Câmara de Mergulho", "Saia do submarino sem inundar tudo",
          """A câmara é uma sala pequena com porta para o mar e porta para o navio. Duas Decompression Chambers, ligadas por cano e bomba, enchem e esvaziam essa sala.
          Para sair, encha a sala por completo e só então abra a porta de fora. Para entrar, feche a de fora, inverta a bomba e espere secar.
          Nunca abra a porta externa com ar na sala em grande profundidade: o mar esmaga a câmara.""",
          "create_submarine:decompression_chamber*2", "p18cr_v16", "140;create:fluid_pipe*8"),
        N("p18cr_v18", "Resgate de Veículo", "Virou, afundou ou ficou longe",
          """Leve um Physics Assembler e uma Plunger Launcher no baú de emergência. Dois desentupidores presos em pontos diferentes puxam um bloco na direção do outro.
          Primeiro corte motores e sinais. Depois endireite com o Plunger ou com um guincho e, em solo firme, use qualquer Assembler para desmontar.
          Desmonte apenas em lugar plano e livre. Conte baús e motores antes de remontar.""",
          "simulated:plunger_launcher;?Endireitei ou recuperei um veículo e conferi a carga", "p18cr_v03|p18cr_v06|p18cr_v16", "150;T:kit_exploracao", shape="diamond"),
    ]


def build() -> list[dict]:
    return [
        tree_chapter("guia_create_engenharia", "Create · Engenharia de Fábrica",
                     "Conta de stress, lotes, montagem sequencial e estoque com meta.", "create:factory_gauge", _engineering(),
                     links=["cr_cogs_su", "p11cr_15"]),
        tree_chapter("guia_create_addons", "Create · Oficina de Addons",
                     "Connected, Copycats, Deco, experiência líquida, cozinha, ferramentas e canhões.", "create_connected:inventory_bridge", _addons()),
        tree_chapter("guia_create_ferrovia", "Create · Ferrovia Avançada",
                     "Desvios, engates, correio, passageiros e panes.", "railways:track_coupler", _rails(),
                     links=["p11tr_04", "p11tr_08"]),
        relayout(tree_chapter("guia_create_veiculos", "Create · Veículos Avançados",
                     "Peso, comandos, asas, computador de voo, mar e resgate.", "create_flight_control:flight_control_computer", _vehicles(),
                     links=["p11ae_01", "p11ds_01"])),
    ]
