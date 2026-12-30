"""Fase 18: natureza, mesa, colônia, biomas, casa e estoque (tudo opcional).

Receitas, avanços e biomas citados foram conferidos nos JARs do lock. Mods pequenos dividem a mesma quest.
"""
from questbook_data.p18_common import N, tree_chapter


def _fauna() -> list[dict]:
    return [
        N("p18wd_f00", "Caderno de Campo", "Observe antes de domar ou atacar",
          """O Animal Dictionary explica cada criatura do Alex's Mobs: onde vive, o que come e o que solta. Junte um livro, corante verde e uma parte de animal aceita pela receita.
          Abra a página antes de chegar perto. Muitos bichos ignoram você até o primeiro golpe, e alguns só aceitam uma comida.
          Os ramos deste capítulo são livres. Escolha pelo bicho que apareceu perto da sua base.""",
          "alexsmobs:animal_dictionary", "", "30"),
        N("p18wd_f01", "Levar sem Machucar", "Rede, gaiola e mochila de couro",
          """A Capture Net leva bambu e linha e serve para bichos pequenos do Naturalist, como borboleta e vagalume. A Cage usa ferro, grades e lajes de madeira e carrega um animal pequeno com você.
          O Knapsack é feito de Hide e também recolhe e solta animais. Teste perto de casa antes de contar com ele numa viagem longa.
          Prepare o cercado antes da captura. Bicho solto na pressa costuma acabar em lava ou perdido.""",
          "naturalist:capture_net;supplementaries:cage;~naturalist:knapsack", "", "50;minecraft:string*16"),
        N("p18wd_f02", "Comida Certa, Bicho Certo", "Urso, hipopótamo e girafa",
          """Solte um favo de mel para o urso do Naturalist e veja se ele pega. O hipopótamo aceita melancia da sua mão. A girafa serve de mirante: monte nela com um mapa preenchido na mão.
          O Whistle leva cobre e linha. Ele alterna o seu animal entre seguir, passear e ficar parado.
          O urso-pardo do Alex's Mobs é outro bicho. Esse é domado com mel e salmão.""",
          "A:naturalist:husbandry/feed_bear_honeycomb|Alimentar um urso com favo;A:naturalist:husbandry/feed_hippo_melon|Dar melancia a um hipopótamo;~A:naturalist:husbandry/ride_giraffe_with_map|Usar um mapa montado na girafa;~A:alexsmobs:alexsmobs/tame_grizzly_bear|Domar um urso-pardo", "", "70;naturalist:whistle"),
        N("p18wd_f03", "Falcoaria", "Uma águia no braço",
          """A águia-careca é domada com Fish Oil, feito com quatro Blobfish e uma garrafa. Depois disso, a Falconry Glove de couro e pelo de urso deixa você pegar a ave. Dê um soco no ar olhando para um alvo e ela voa, ataca e volta.
          O capuz usa couro e pena de papa-léguas. Com ele você pilota a águia em voo e agacha para parar. Além de 150 blocos ela tenta voltar.
          Para achar Blobfish, desça ao fundo do mar. Tesoura tira o capuz.""",
          "A:alexsmobs:alexsmobs/tame_bald_eagle|Domar uma águia;alexsmobs:falconry_glove;~alexsmobs:falconry_hood", "", "90;T:kit_exploracao"),
        N("p18wd_f04", "O Peso de um Elefante", "Acácia na mão e paciência",
          """Elefantes vivem em savana e são domados com Acacia Blossom, uma flor que cai raramente das acácias. O adulto selvagem com presas não aceita. Para ter um assim, dome o filhote.
          Domado, ele aceita montaria, tapete e um baú com bastante espaço. A tesoura tira os dois.
          A manada se defende junta. Não bata em um deles para chamar atenção.""",
          "A:alexsmobs:alexsmobs/tame_elephant|Domar um elefante;alexsmobs:acacia_blossom*4", "", "80;minecraft:acacia_sapling*4"),
        N("p18wd_f05", "Formigueiro de Folhas", "Uma fazenda que caminha",
          """As Leafcutter Ants vivem na selva e levam folhas para o formigueiro. Nas câmaras embaixo dele cresce a Gongylidia, um fungo que sacia bem.
          Clique numa câmara coberta de fungo para colher. Sem um Shroomlight por perto, a colônia inteira ataca.
          Quebrar uma câmara raramente solta uma pupa, que na terra começa um formigueiro novo. Faça isso longe de árvore decorativa e de plantação.""",
          "alexsmobs:gongylidia*4;~alexsmobs:leafcutter_ant_pupa", "", "70;minecraft:bone_meal*16"),
        N("p18wd_f06", "Roupa com Função", "Peças do Alex's Mobs para situações específicas",
          """As Roadrunner Boots aceleram na areia. O peitoral de escamas de crocodilo leva oito Crocodile Scutes. O Rocky Chestplate faz você rolar ao correr, e as calças de emu têm chance de desviar de projéteis.
          Nenhuma delas troca a sua armadura de combate. Guarde num baú perto da saída e vista a peça certa para a viagem.
          Escolha uma para começar. As outras tarefas são opcionais.""",
          "alexsmobs:roadrunner_boots;~alexsmobs:crocodile_chestplate;~alexsmobs:rocky_chestplate;~alexsmobs:emu_leggings", "", "80;T:kit_exploracao"),
        N("p18wd_f07", "Ouvir a Pedra", "Ecolocalizador e portal do End",
          """O Echolocator usa dois dentes de cachalote, âmbar cinzento e ferro. O som dele revela cavernas próximas.
          Junte o aparelho a quatro Ender Pearls e ele vira Endolocator. Nessa forma ele aponta o portal do End quando há uma fortaleza por perto. Os dois têm usos limitados.
          O cachalote às vezes perde um dente ao atacar lulas. Em tempestade forte ele pode encalhar na praia: empurre-o de volta sem ferir e ele pode deixar o âmbar como agradecimento.""",
          "alexsmobs:echolocator;~alexsmobs:endolocator", "", "90;minecraft:ender_pearl*4"),
        N("p18wd_f08", "A Isca do Vazio", "Void Worm: prepare antes de soltar a minhoca",
          """Coloque uma Crimson Mosquito Larva numa Capsid para obter a Mysterious Worm. Jogada no vazio do End, ela chama o Void Worm, um chefe comprido que atravessa portais.
          Bata só na cabeça. Se um segmento do corpo se rompe, o chefe vira dois. Lute sobre uma ilha larga, com arma de alcance e algo contra queda.
          Mandíbulas e olho do chefe, com netherita, formam o Dimensional Carver. Ele abre um portal até o seu ponto de renascimento e outro de volta, que dura um minuto. São só 20 usos.""",
          "A:alexsmobs:alexsmobs/void_worm_summon|Chamar o Void Worm;A:alexsmobs:alexsmobs/void_worm_kill|Vencer o Void Worm;~alexsmobs:dimensional_carver", "", "250;C:kit_exploracao", icon="alexsmobs:mysterious_worm", shape="diamond"),
        N("p18wd_f09", "Ajudantes de Cobre e Folha", "Golem de cobre e Glare",
          """O golem de cobre do Friends & Foes anda pela sala e aperta botões de cobre. Dá para usar isso em iluminação, porta e brinquedo de redstone. Com o tempo ele oxida, como o bloco.
          O Glare vive em caverna exuberante e se irrita com lugar escuro. Dome com Glow Berries e leve-o para conferir a luz da mina.""",
          "A:friendsandfoes:adventure/summon_copper_golem|Montar um golem de cobre;A:friendsandfoes:husbandry/tame_a_glare|Domar um Glare", "", "70;minecraft:glow_berries*8", icon="minecraft:carved_pumpkin"),
        N("p18wd_f10", "Esconde-esconde", "Encontre o Rascal três vezes",
          """O Rascal aparece no fundo de minas e quer brincar. Ache-o três vezes e a brincadeira termina. Não bata nele: basta encontrar.
          O Illusioner é o oposto. Ele cria cópias de si mesmo e atira. Derrote o verdadeiro; o Totem of Illusion que ele solta usa o mesmo truque a seu favor quando sua vida cai abaixo da metade.""",
          "A:friendsandfoes:adventure/complete_hide_and_seek_game|Vencer o esconde-esconde;~A:friendsandfoes:adventure/kill_illusioner|Derrotar o Illusioner;~friendsandfoes:totem_of_illusion", "", "90;T:kit_exploracao", icon="minecraft:lantern"),
        N("p18wd_f11", "A Cidadela no Nether", "Wildfire guarda a coroa",
          """A cidadela parece uma fortaleza, mas quem manda nela é o Wildfire. Ele usa escudos, então espere cada um cair antes de gastar suas melhores flechas.
          Leve poção de resistência ao fogo e blocos para fechar corredor. Os fragmentos que ele solta formam a Wildfire Crown.
          Marque o portal antes de entrar. Voltar com a mochila cheia é a parte que mais dá errado.""",
          "A:friendsandfoes:nether/find_citadel|Entrar em uma cidadela;A:friendsandfoes:nether/obtain_wildfire_crown|Conseguir a coroa", "", "150;C:kit_exploracao", icon="friendsandfoes:wildfire_crown", shape="diamond"),
        N("p18wd_f12", "Gelo de um Lado, Areia do Outro", "Pinguins e tartarugas",
          """Crie dois pinguins do Ecologics e espere o filhote crescer para receber uma Penguin Feather. Ele precisa de frio e de água por perto.
          Na praia quente, faça um Sandcastle com areia, um graveto e uma concha. Colocado junto aos ovos de tartaruga, ele protege o ninho.
          São duas formas de aumentar uma população sem levar nada embora.""",
          "A:ecologics:husbandry/breed_penguin|Criar pinguins;ecologics:sandcastle", "", "70;minecraft:cod*8"),
        N("p18wd_f13", "Seda e Gancho", "Critters & Companions na escalada",
          """Corte os casulos com tesoura para colher seda. Quatro unidades e uma barra de ferro fazem um Grappling Hook, que prende longe e puxa você.
          A Silk Lead é uma guia feita com seda e slime.
          Treine o gancho em altura baixa. Ele não cancela dano de queda se você soltar cedo.""",
          "crittersandcompanions:grappling_hook;~crittersandcompanions:silk_lead", "", "70;minecraft:slime_ball*4"),
        N("p18wd_f14", "Projeto: Reserva", "Um lugar para bichos que você quer manter",
          """Escolha três espécies que vivam no mesmo tipo de lugar. Faça um cercado largo, água limpa, sombra e um portão duplo para nenhum fugir quando você entrar.
          O Hummingbird Feeder de cobre, vidro e girassol segura beija-flores por perto. Ponha flores ao redor.
          Deixe o caminho de visita do lado de fora. Placa, banco e luz baixa bastam para o lugar parecer cuidado.""",
          "alexsmobs:hummingbird_feeder;?Minha reserva abriga pelo menos três espécies.", "p18wd_f01", "150;C:pacote_decoracao", shape="hexagon"),
    ]


def _mesa() -> list[dict]:
    return [
        N("p18wd_m01", "A Primeira Parreira", "Vinery: sementes e suporte",
          """Quebre moitas de uva silvestre para achar sementes. Cada região tem uma variedade: selva, taiga, savana e a comum.
          Dois troncos rendem quatro Grapevine Stems. Plantar neles aumenta a colheita. As uvas da selva sobem melhor em treliça de madeira.
          Colha com a parreira madura e deixe a planta no lugar. Ela produz de novo.""",
          "A:vinery:main/wild_harvest|Achar sementes de uva;vinery:grapevine_stem*4", "", "40;minecraft:bone_meal*8"),
        N("p18wd_m02", "Do Suco à Garrafa", "Prensa, barril e tempo",
          """O Apple Press amassa maçã e faz suco. A uva vai no Grapevine Pot, seis de um mesmo tipo por vez, e você pisa em cima para tirar o suco.
          O barril de fermentação leva um barril comum e gravetos. Ele recebe o suco, o açúcar e o que mais a receita pedir. Cada vinho tem um efeito próprio, mostrado na garrafa.
          O vinho guarda a idade. Deixe algumas garrafas de lado: as mais velhas valem mais que as abertas no mesmo dia.""",
          "vinery:apple_press;A:vinery:main/the_noble_drop|Produzir um vinho", "p18wd_m01", "80;T:suprimentos_culinaria"),
        N("p18wd_m03", "Leite de Altitude", "Meadow: madeira, balde e latão",
          """O latão de leite usa cinco barras de ferro. Deixe-o perto das vacas e ele enche sozinho; retire com um balde.
          O Woodcutter corta tronco em porta, escada e laje. Coloque-o no chão e bata nele com um machado para começar.
          Nas montanhas há búfalos, e o leite deles vira um queijo diferente. Eles se defendem, então tire leite com calma.""",
          "meadow:milk_can;meadow:woodcutter", "", "50;minecraft:wheat*16"),
        N("p18wd_m04", "Queijo Leva Duas Etapas", "Coalho na panela, queijo na forma",
          """Primeiro o coalho: ovo, sal, água e uma garrafa no Cookpot rendem dois Rennet. O sal alpino sai do minério das montanhas ou de calcita cozida com água.
          Depois, um balde de leite e um coalho vão para a Cheese Form de madeira. Troque o tipo de leite e o queijo muda.
          Um queijo inteiro pode ser servido em fatias. O Fondue Pot aproveita o que sobra com pão.""",
          "A:meadow:main/get_rennet|Fazer coalho;A:meadow:main/get_cheese|Fazer um queijo;~meadow:fondue_pot", "p18wd_m03", "80;T:suprimentos_culinaria", icon="meadow:cheese_form"),
        N("p18wd_m05", "Roupa de Montanha", "Pele, corda e lã desenhada",
          """O conjunto de pele usa couro, pele de coelho e penas. Vestido, ele segura melhor contra empurrão, o que ajuda em beirada de penhasco.
          A Climbing Rope leva ferro e uma guia. Prenda no alto e ela desenrola para baixo. É mais segura que uma coluna de água na neve.
          A agulha de feltro transforma lã comum em lã estampada. Segure a lã na outra mão.""",
          "meadow:fur_chestplate;meadow:climbing_rope*2;~meadow:felting_needle", "", "60;minecraft:leather*4"),
        N("p18wd_m06", "Hora do Chá", "HerbalBrews: folha, fogo e bule",
          """Corte as flores de chá com tesoura e deixe as folhas secando ao sol. O tempo de secagem muda o tipo: o mesmo pé dá chá verde, oolong ou preto.
          O Tea Kettle precisa de água e de calor. O calor sobe com pó de blaze, então guarde um punhado perto do fogão.
          A Jug aceita até três chás diferentes. Quem bebe recebe o efeito de todos.""",
          "A:herbalbrews:main/find_tea_blossom|Colher flor de chá;herbalbrews:tea_kettle;~herbalbrews:jug", "", "70;minecraft:sugar*8"),
        N("p18wd_m07", "Três Poções num Frasco", "Caldeirão de ervas",
          """O caldeirão do HerbalBrews junta poções em um Flask. A Herbal Infusion serve de catalisador e leva folhas de chá preto, verde e oolong.
          Escolha poções que façam sentido juntas, como visão noturna e respiração. O frasco economiza espaço na mochila em viagem longa.
          O chapéu de bruxa usa lã e ouro e reduz o dano mágico em 40%.""",
          "herbalbrews:herbal_infusion;A:herbalbrews:main/get_a_flask|Preparar um frasco;~herbalbrews:witch_hat", "p18wd_m06", "90;T:suprimentos_magia", icon="herbalbrews:cauldron"),
        N("p18wd_m08", "Primeira Rodada", "Brewery: do grão seco à caneca",
          """Seque cevada no silo do Farm & Charm. A cerveja de cevada leva lúpulo, cevada seca e fermento na Wooden Brewing Station.
          Durante o preparo, panela, forno, relógio e apito pedem atenção. Atenda cada aviso: é isso que define a qualidade da cerveja.
          Cobre melhora a estação por uma mesa de ferraria. Não exagere no consumo: o efeito começa útil e termina com você caindo.""",
          "A:brewery:main/get_dried_barley|Secar cevada;A:brewery:main/get_beer_barley|Servir uma cerveja de cevada;~A:brewery:main/copper_brewmaster|Trabalhar na estação de cobre", "p10c_farm_charm", "90;T:suprimentos_culinaria", icon="brewery:hops"),
        N("p18wd_m09", "Horta e Açougue", "Adubo, irrigação e moedor",
          """Nove fertilizantes viram um bloco de Fertilized Soil. O silo faz fertilizante de carne podre ou farinha de osso, então a sobra da fazenda de monstros tem uso.
          O Water Sprinkler molha a terra em volta e não deixa secar. O galinheiro leva ferro, lajes e um ninho, e fica bem ao lado da horta.
          O Mincer de manivela faz carne moída; o Roaster prepara assados com vários ingredientes. Muitos pedem tigela, então deixe algumas prontas.""",
          "farm_and_charm:fertilized_soil*4;farm_and_charm:water_sprinkler;A:farm_and_charm:main/get_minced_beef|Moer carne;~farm_and_charm:roaster;~farm_and_charm:chicken_coop", "p10c_farm_charm", "80;minecraft:bone_meal*16"),
        N("p18wd_m11", "Vitrine da Padaria", "Pão na parede, geleia no pote",
          """A Small Cooking Pot faz geleia: duas maçãs e um açúcar rendem três potes. O pote de vidro volta quando você usa a geleia num bolo.
          Asse o pão no Stove e pendure no Wall Display. Clientes, amigos e aldeões entendem na hora o que a loja vende.
          Uma torta cortada em fatias rende mais para um grupo que um pão por pessoa.""",
          "bakery:apple_jam;bakery:jar*4;A:bakery:main/use_bread_on_wall_display|Expor um pão", "p10c_farm_charm", "70;minecraft:apple*8"),
        N("p18wd_m12", "Jantar Servido", "Candlelight: mesa, luz e bilhete",
          """Um prato servido na mesa posta enche mais que o mesmo prato comido na mão. Vela ou lamparina ao lado conta como parte da mesa, e bebida pode ir na taça.
          Com a roupa de chef completa, a panela e a frigideira têm 25% de chance de render uma porção a mais.
          Convide alguém com uma carta. A máquina de escrever de ferro também serve para recado de base.""",
          "candlelight:cooking_hat;A:candlelight:main/write_letter|Escrever uma carta;~candlelight:typewriter_iron", "", "70;C:pacote_decoracao"),
        N("p18wd_m13", "Seiva de Bordo", "Uma torneira na árvore",
          """Ache um bordo com seiva aparente e coloque nele um Spile, feito com uma barra e uma pepita de ferro. Pendure um balde e espere encher.
          Despeje a seiva num caldeirão com fogo embaixo. Quando ferver, recolha o xarope com garrafas.
          Ele vai em panqueca, torta e biscoito. Uma fileira de árvores perto da cozinha resolve o abastecimento.""",
          "A:ecologics:husbandry/place_spile|Instalar uma torneira;A:ecologics:husbandry/collect_maple_syrup_bottle|Engarrafar o xarope", "", "70;minecraft:glass_bottle*8", icon="ecologics:maple_syrup_bottle"),
        N("p18wd_m14", "Projeto: Taverna", "Uma casa que serve comida de verdade",
          """Junte três cozinhas num prédio só: bebida, prato quente e sobremesa. Deixe o depósito atrás, o preparo no meio e as mesas na frente.
          Calcule o trajeto. Quem cozinha não deve atravessar o salão a cada ingrediente.
          Está pronta quando você consegue receber o grupo e servir todo mundo com o que saiu da sua fazenda.""",
          "?Minha taverna serviu uma refeição com bebida, prato e sobremesa.", "p18wd_m02|p18wd_m06|p18wd_m08", "150;C:pacote_decoracao;T:suprimentos_culinaria", icon="minecraft:barrel", shape="hexagon"),
    ]


def _colonia() -> list[dict]:
    a = "A:minecolonies:"
    return [
        N("p18wd_c01", "O Primeiro Construtor", "Nada sobe sem ele",
          """Coloque a Builder's Hut com a Build Tool e mande o construtor erguer a própria casa. Ele é contratado sozinho no começo.
          Fique por perto nessa obra. Ele vai pedir ferramenta, madeira e comida, e para enquanto não recebe.
          Aumentar o nível dessa casa libera os níveis das outras.""",
          a + "minecolonies/start_builder|Iniciar a primeira obra;" + a + "minecolonies/build_builder|Terminar a casa do construtor", "p10c_intro", "80;minecraft:bread*16", icon="minecolonies:blockhutbuilder"),
        N("p18wd_c02", "Lista de Compras", "Como ler e atender um pedido",
          """Abra a casa do trabalhador e veja a lista de pedidos. Um botão entrega direto do seu inventário. O Clipboard mostra os pedidos da colônia toda sem você andar de porta em porta.
          O construtor aprende receitas 2x2. Ensine tocha e outras simples para não receber o mesmo pedido todo dia.
          O Resource Scroll ajuda numa obra só: ele lista o que falta antes de você ir ao depósito.""",
          a + "minecolonies/fulfill_request|Atender um pedido;minecolonies:clipboard;~minecolonies:resourcescroll", "p18wd_c01", "60;minecraft:torch*16"),
        N("p18wd_c03", "Teto e Lenha", "Taverna e casa do lenhador",
          """A taverna dá moradia inicial e recebe visitantes que podem ser recrutados. Construa antes de fazer muitas casas.
          O lenhador traz madeira, que é o material mais pedido no começo. Dê espaço: ele corta e replanta em volta da casa.
          Criança só nasce se houver cama livre. Se a população parou, confira moradia e comida.""",
          a + "minecolonies/build_tavern|Construir a taverna;" + a + "production/build_lumberjack|Construir a casa do lenhador", "p18wd_c01", "90;minecraft:oak_sapling*8", icon="minecolonies:blockhuttavern"),
        N("p18wd_c04", "Colônia com Fome Para", "Fazenda e refeitório",
          """O fazendeiro só planta em campo marcado pelo espantalho. Coloque o Field, escolha a semente e ligue-o à casa dele.
          O refeitório distribui comida. Sem ele, cada morador depende do que você entrega na mão.
          Quem come mal trabalha mal. Varie o cardápio e deixe sempre combustível no fogão.""",
          a + "production/build_farmer|Construir a fazenda;" + a + "production/build_cook|Construir o refeitório", "p18wd_c03", "90;T:suprimentos_culinaria", icon="minecolonies:blockhutfield"),
        N("p18wd_c05", "Entrega sem Você no Meio", "Depósito e entregador",
          """O depósito centraliza tudo e o entregador leva até quem pediu. Com os dois prontos, você deixa material num lugar e a colônia se resolve.
          Na Postbox você pede itens do depósito e espera a entrega. Na Stash você deixa itens para o entregador levar ao depósito.
          Construa o depósito no meio da vila. Distância demais deixa o entregador na estrada o dia todo.""",
          a + "production/build_warehouse|Construir o depósito;" + a + "production/build_delivery_person|Contratar um entregador;~" + a + "production/post_and_stash|Usar a Postbox e a Stash", "p18wd_c02 p18wd_c03", "120;T:pecas_engenharia", icon="minecolonies:blockpostbox"),
        N("p18wd_c06", "Ofícios que Trabalham sob Pedido", "Serraria e receitas ensinadas",
          """O carpinteiro da serraria só fabrica quando outro trabalhador pede. Ensine a receita na casa dele; uma porta é um bom teste.
          Depois vêm pedreiro, ferreiro, olaria e outros. Cada um aprende o que combina com a função.
          Não ensine a mesma receita para dois ofícios sem motivo. Fica difícil saber quem está parado.""",
          a + "production/build_sawmill|Construir a serraria;" + a + "minecolonies/building_add_recipe_door|Ensinar uma receita de porta", "p18wd_c05", "100;T:pecas_engenharia", icon="minecolonies:blockhutsawmill"),
        N("p18wd_c07", "A Vila Chamou Atenção", "Guardas antes do primeiro ataque",
          """Colônia grande atrai saqueadores. Uma torre de guarda perto da entrada já muda o resultado.
          Entregue arma e armadura para o guarda e defina a rota. Luz e muro ajudam, mas não substituem gente treinada.
          O quartel abriga mais guardas em menos espaço. Ele cresce com quatro torres próprias.""",
          a + "minecolonies/build_guard_tower|Construir uma torre de guarda;~" + a + "military/build_barracks|Construir o quartel", "p18wd_c04", "120;minecraft:arrow*32", icon="minecolonies:blockhutguardtower"),
        N("p18wd_c08", "Gente que Estuda", "Biblioteca e pesquisa",
          """Morador habilidoso trabalha melhor. A biblioteca aumenta os atributos de quem estuda nela, e a escola faz isso com crianças.
          A universidade abre pesquisas que valem para a colônia toda. Leia o custo: algumas levam dias de jogo.
          Mande estudar quem ainda não tem função importante. Tirar o construtor da obra custa caro.""",
          a + "production/build_library|Construir a biblioteca;~minecolonies:blockhutuniversity", "p18wd_c04", "100;minecraft:book*8", icon="minecolonies:blockhutlibrary"),
        N("p18wd_c09", "Minério nas Mãos Certas", "Fundição, peneira e triturador",
          """A fundição processa minério para você. No nível 3 ela aplica Fortuna 2; no nível 5, Fortuna 4. Guarde blocos de minério para depois dessa melhoria.
          O triturador faz cascalho de pedregulho. A peneira procura recursos em terra, areia e cascalho.
          As máquinas da sua base podem render mais, mas aqui o trabalho acontece mesmo enquanto você cuida de outra coisa na vila.""",
          a + "production/build_smeltery|Construir a fundição;~" + a + "production/build_smeltery_3|Fundição no nível 3;~" + a + "production/build_sifter|Construir a peneira;~" + a + "production/build_crusher|Construir o triturador", "p18wd_c05", "120;T:pecas_engenharia", icon="minecolonies:blockhutsmeltery"),
        N("p18wd_c10", "Quando Alguém Não Volta", "Cemitério e segunda chance",
          """Um morador morto deixa uma lápide que some com o tempo. Dá para recolher à mão, mas sem cemitério a vila fica de luto por mais tempo.
          O coveiro às vezes traz a pessoa de volta. Não conte com isso: cure os doentes e ilumine os caminhos.""",
          a + "minecolonies/citizen_bury|Enterrar um morador;~" + a + "minecolonies/citizen_resurrect|Ver um morador voltar", "p18wd_c03", "60;minecraft:candle*4", icon="minecolonies:blockhutgraveyard"),
        N("p18wd_c11", "Projeto: Vila de 25", "Crescer sem perder o controle",
          """Com 10 moradores já dá para dividir funções. Para chegar a 25, reserve um bairro de casas, um segundo campo e uma rota curta até o depósito.
          Antes de cada casa nova, veja se há comida sobrando e se ninguém está sem trabalho.
          Ligue a vila à sua base por estrada ou trem. É quando ela deixa de ser enfeite e passa a abastecer seus projetos.""",
          a + "minecolonies/colony_population_10|Chegar a 10 moradores;" + a + "minecolonies/colony_population_25|Chegar a 25 moradores", "p18wd_c05 p18wd_c07", "250;C:pecas_engenharia;C:pacote_decoracao", icon="minecolonies:colonymap", shape="hexagon"),
    ]


def _biomas() -> list[dict]:
    return [
        N("p18wd_b01", "Vapor e Cinza", "Fontes termais e vulcão",
          """As fontes termais ficam em região fria, com calcita, basalto e saídas de vapor. É um bom ponto para casa de inverno.
          O vulcão é pedra escura, magma e lava na superfície. Leve água, bloco e botas inteiras. Pise olhando para o chão.
          Procure os dois pelo nome na bússola de biomas e marque uma parada no caminho.""",
          "B:biomesoplenty:hot_springs|Fontes termais;B:biomesoplenty:volcano|Vulcão", "", "60;T:kit_exploracao", icon="minecraft:magma_block"),
        N("p18wd_b02", "Cor, Luz e Sombra", "Lavanda, bosque místico e mata sinistra",
          """O campo de lavanda e a Flower Glade são abertos e cheios de flor. Servem para corante, chá e apiário, já que várias abelhas pedem uma flor específica.
          O Mystic Grove é claro, com hortênsias, trevos e cogumelos grandes. A Ominous Woods é o contrário: fechada e seca. Nela, acenda o caminho de volta conforme avança.
          Leve mudas e flores para casa em vez de limpar o lugar. As duas madeiras juntas dão bom contraste numa casa de magia.""",
          "B:biomesoplenty:lavender_field|Campo de lavanda;B:biomesoplenty:mystic_grove|Bosque místico;~B:bloomingnature:flower_glade|Clareira de flores;~B:biomesoplenty:ominous_woods|Mata sinistra", "", "60;minecraft:bone_meal*16", icon="minecraft:allium"),
        N("p18wd_b04", "Árvores que Fazem Torre", "Sequoias e a floresta antiga",
          """Uma sequoia rende madeira para uma casa inteira. Suba por dentro ou com corda e corte de cima para baixo, para não deixar copa flutuando.
          O Alpha Grove imita a aparência dos mundos antigos, com flores que não existem em outro lugar. É pequeno e fácil de passar sem ver.
          Uma casa na árvore entre troncos largos fica protegida e quase não ocupa chão.""",
          "B:biomesoplenty:redwood_forest|Floresta de sequoias;~B:regions_unexplored:alpha_grove|Bosque dos mundos antigos", "", "60;minecraft:oak_sapling*4", icon="minecraft:spruce_log"),
        N("p18wd_b05", "Onde Há Água no Deserto", "Saguaros e oásis",
          """O deserto de saguaros é denso em cacto. Ande devagar e abra caminho com ferramenta em vez de correr.
          O oásis tem lago, árvores e capim no meio do seco. É a melhor parada para montar abrigo e reabastecer antes de seguir para ruínas.
          Guarde a posição do oásis. Achar outro pode custar muitos chunks.""",
          "B:regions_unexplored:saguaro_desert|Deserto de saguaros;B:bloomingnature:desert_oasis|Oásis", "", "60;T:kit_exploracao", icon="minecraft:cactus"),
        N("p18wd_b07", "Cavernas com Cor", "Quatro lugares embaixo da terra",
          """A gruta brilhante tem cogumelos gigantes e fios luminosos. O Prismachasm é forrado de cristais coloridos. As Redstone Caves têm veios grandes e pontas de redstone no teto.
          O Spider Nest é cheio de teia e ovos. Leve tesoura ou espada, leite e saída livre atrás de você.
          Procure um por viagem. Encontrar dois já completa esta quest; os outros são bônus.""",
          "B:biomesoplenty:glowing_grotto|Gruta brilhante;B:regions_unexplored:prismachasm|Abismo de prismarita;~B:regions_unexplored:redstone_caves|Cavernas de redstone;~B:biomesoplenty:spider_nest|Ninho de aranhas", "", "90;T:kit_exploracao", icon="minecraft:glow_lichen"),
        N("p18wd_b08", "Além do Portal", "Cristal no Nether, recife no End",
          """O Crystalline Chasm tem quartzo rosa do tamanho de pilares. O Undergrowth é uma mata fechada no Nether, com espinhos que prendem quem corre.
          No End, o End Reef parece um fundo de mar sem água: coral morto, poças e cracas.
          Leve um bloco que não exista no lugar para marcar a trilha. Nessas regiões tudo tem a mesma cor.""",
          "B:biomesoplenty:crystalline_chasm|Abismo cristalino;B:biomesoplenty:end_reef|Recife do End;~B:biomesoplenty:undergrowth|Mata do Nether", "", "120;C:kit_exploracao", icon="minecraft:amethyst_cluster", shape="diamond"),
        N("p18wd_b09", "Neve de Verdade", "Telhado branco e floresta gelada",
          """Neste pack a neve acumula em camadas e também cobre laje, escada, cerca e muro. Seu telhado muda no inverno sem você construir nada.
          Isso pode tampar caminho e trilho. Deixe cobertura ou luz forte sobre a passagem que você usa todo dia.
          Visite a Snowblossom Grove, uma mata de flor em plena neve, e as Spires, com colunas de gelo.""",
          "B:biomesoplenty:snowblossom_grove|Mata de flor na neve;~B:regions_unexplored:spires|Colunas de gelo", "", "60;minecraft:lantern*4", icon="minecraft:snow_block"),
    ]


def _casa() -> list[dict]:
    return [
        N("p18wd_k01", "Telhado com Caimento", "Macaw's Roofs e o martelo",
          """Dois troncos e um graveto rendem duas peças de telhado. Comece pela beirada, suba uma fileira por vez e feche com a peça de cumeeira.
          O Roofing Hammer troca o formato da peça do topo com um clique. Isso resolve quina e encontro de duas águas.
          Calhas completam a borda. Faça o telhado passar um bloco da parede para dar sombra na fachada.""",
          "mcwroofs:roofing_hammer;mcwroofs:oak_lower_roof*8;~mcwroofs:gutter_base*4", "", "50;minecraft:oak_log*16"),
        N("p18wd_k02", "Janela que se Ajusta", "Macaw's Windows: martelo, chave e persiana",
          """O martelo de janelas muda o formato do vidro sem trocar a peça. Junte várias janelas e ajuste até formar um painel só.
          A chave trava a janela, útil quando há mais gente na casa. Persianas e cortinas abrem e fecham com um clique.
          Prefira janela alta em sala funda. Assim a luz chega à parede de trás.""",
          "mcwwindows:hammer;mcwwindows:oak_blinds*3;~mcwwindows:key", "", "50;minecraft:glass_pane*16"),
        N("p18wd_k03", "Porta do Tamanho Certo", "Do celeiro à garagem",
          """Porta de celeiro combina com oficina, porta de garagem com veículo e portcullis com muralha. A de garagem usa cinco barras de ferro e um vidro e rende três peças.
          Meça o veículo com folga de um bloco em cada lado antes de levantar o vão. É mais fácil que refazer a parede.
          Para portão de criatura grande, use contenção reforçada. Estas portas são de uso comum.""",
          "mcwdoors:garage_white_door*3;~mcwdoors:iron_portcullis*3;~mcwdoors:oak_barn_door", "", "60;minecraft:iron_ingot*8"),
        N("p18wd_k04", "Atravessar com Estilo", "Pontes, pilares e trilho",
          """Coloque as peças da ponte em linha e com pelo menos dois blocos de largura. O alicate da Macaw's ajusta a entrada e os corrimãos.
          Pilares embaixo fazem a ponte parecer apoiada. Tochas e lanternas próprias encaixam no corrimão.
          Há também a versão com trilho para carrinho. Para trem do Create, faça outra estrutura: a curva e o peso são diferentes.""",
          "mcwbridges:pliers;mcwbridges:oak_log_bridge_middle*8;~mcwbridges:oak_bridge_pier*3;~mcwbridges:oak_rail_bridge*4", "", "60;minecraft:lantern*4"),
        N("p18wd_k05", "Caminho e Divisa", "Piso, cerca viva e placa",
          """Uma laje de carvalho rende três blocos de caminho. Use um piso na rua principal e outro nas trilhas: a pessoa entende por onde ir sem ler nada.
          A cerca viva é feita de folhas e fecha um jardim sem parecer prisão. A de estacas serve para horta.
          Em cruzamento, ponha uma placa de estrada do Supplementaries e aponte cada lado para um lugar.""",
          "mcwpaths:oak_planks_path*16;mcwfences:oak_hedge*8;A:supplementaries:adventure/road_sign|Montar uma placa de estrada;~mcwfences:oak_picket_fence*6", "", "60;C:pacote_decoracao"),
        N("p18wd_k06", "Subir, Olhar e Enxergar", "Varanda, escada e poste",
          """A escada da Macaw's tem plataforma, corrimão e varanda. Até quatro varandas cabem num bloco só, uma em cada lado. A tesoura muda o estilo.
          O poste de rua leva lanterna, cerca e muro de tijolos e rende três peças. O lustre de ferro usa linha e favo e pede teto alto.
          Ilumine degrau e quina primeiro. São os lugares onde alguém cai ou onde nasce um monstro.""",
          "mcwstairs:oak_balcony*6;mcwlights:classic_street_lamp*3;~mcwstairs:oak_platform*12;~mcwlights:iron_chandelier", "", "60;minecraft:torch*32"),
        N("p18wd_k07", "Sala que se Reforma", "Handcrafted e Another Furniture",
          """O martelo do Handcrafted muda a aparência ou a forma do móvel no lugar. Clique com almofada no sofá e com lençol na cama para trocar a cor.
          O balcão aceita outro tampo: clique com madeira ou pedra. Pratos na mesa aceitam qualquer item.
          Sofás do Another Furniture se unem em fileira, e a campainha de balcão serve para loja e recepção.""",
          "handcrafted:hammer;handcrafted:oak_couch;handcrafted:oak_counter;~another_furniture:white_sofa;~another_furniture:service_bell", "", "70;minecraft:white_wool*16"),
        N("p18wd_k08", "Canto de Leitura e Plantas", "Beautify e Cluttered",
          """O Bookstack é uma pilha de três livros que ainda aumenta a força da mesa de encantamento. Agache e clique para mudar o arranjo.
          Pendure vasos em corda e aumente a corda para baixo. Farinha de osso faz a planta crescer; tesoura encurta.
          A furadeira do Cluttered troca detalhes de alguns blocos e, com você agachado, gira a peça. A câmera Polaroid usa papel.""",
          "beautify:bookstack*4;beautify:hanging_pot*2;cluttered:hand_drill;~cluttered:polaroid_camera", "", "70;minecraft:book*6"),
        N("p18wd_k10", "Projeto: Casa Pronta para Visita", "Uma casa pequena, inteira por dentro",
          """Limite a planta a 11 × 11 e termine tudo: telhado, janelas, entrada, luz e móveis. Casa pequena acabada vale mais que mansão vazia.
          Use três materiais principais e um de destaque. Repita o destaque na porta, na janela e no jardim.
          Peça para alguém entrar sem explicação. Se a pessoa achar a cama, a cozinha e a saída, a planta funciona.""",
          "?Terminei uma casa por dentro e por fora e recebi uma visita, ou tirei uma foto dela.", "p18wd_k01 p18wd_k07", "150;C:pacote_decoracao;C:pacote_decoracao", icon="minecraft:oak_door", shape="hexagon"),
    ]


def _estoque() -> list[dict]:
    return [
        N("p18wd_s01", "O Baú que Cresce", "Sophisticated Storage: melhore sem esvaziar",
          """O Basic Tier Upgrade leva gravetos e uma alavanca e transforma um baú ou barril comum em versão do mod, com tudo dentro. As melhorias seguintes aumentam o espaço do mesmo jeito.
          Barril economiza espaço e abre mesmo com bloco em cima. Baú duplo é melhor para o que você abre toda hora.
          A Packing Tape lacra o móvel cheio para mudança. Ela gasta, então confira os usos restantes.""",
          "sophisticatedstorage:basic_tier_upgrade;~sophisticatedstorage:packing_tape", "", "40;minecraft:lever*4"),
        N("p18wd_s02", "Um Item por Barril", "Limited Barrel para material a granel",
          """O Limited Barrel tem de um a quatro espaços, mas cada um guarda muito mais que uma pilha. Menos espaços, mais capacidade por item. O desenho na frente mostra o conteúdo.
          Use para pedregulho, ferro, redstone e o que mais lotar os baús. Clique para guardar e bata para retirar.
          Stack Upgrade dobra a pilha já no primeiro nível e custa troncos e a base de melhoria.""",
          "sophisticatedstorage:limited_barrel_1;~sophisticatedstorage:limited_barrel_4;~sophisticatedstorage:stack_upgrade_tier_1", "p18wd_s01", "60;minecraft:oak_log*16"),
        N("p18wd_s03", "Parede que se Fala", "Controlador, ligação e entrada única",
          """O Storage Controller junta os móveis encostados num estoque só. Jogue os itens nele e cada um vai para o lugar onde já existe igual.
          Para um grupo separado, use o Storage Link e ligue os dois com a Storage Tool. A mesma ferramenta trava espaços e esconde contadores.
          Os blocos de entrada e saída recebem funil ou cano. É um bom sistema antes de AE2 ou Refined Storage, e continua útil depois.""",
          "sophisticatedstorage:controller;sophisticatedstorage:storage_tool;~sophisticatedstorage:storage_link;~sophisticatedstorage:storage_io", "p18wd_s02", "90;T:pecas_engenharia"),
        N("p18wd_s04", "Baú que Trabalha", "Compactar, recolher e descartar",
          """A Upgrade Base leva tábuas e ferro e serve para todas as melhorias. A de compactação junta itens em 2x2; a avançada faz 3x3, então pepita vira barra e barra vira bloco.
          O ímã recolhe o que cai por perto. O Void apaga o excesso: marque só o que você tem certeza que sobra.
          Ponha compactação na saída da mina e ímã na fazenda. Uma melhoria bem escolhida substitui várias máquinas pequenas.""",
          "sophisticatedstorage:upgrade_base*2;sophisticatedstorage:compacting_upgrade;~sophisticatedstorage:magnet_upgrade;~sophisticatedstorage:void_upgrade", "p18wd_s01", "80;minecraft:redstone*16"),
        N("p18wd_s05", "Projeto: Sala de Estoque", "Bonita, com nome e com espaço livre",
          """A Decoration Table pinta os móveis com a textura dos seus blocos, e o pincel aplica o mesmo desenho em vários de uma vez.
          Agrupe por uso, não por mod: construção, comida, metais, magia e peças. Deixe um quinto dos espaços livre para o que ainda não existe.
          Está pronta quando outra pessoa guarda uma mochila cheia sem perguntar onde vai cada coisa.""",
          "sophisticatedstorage:decoration_table;sophisticatedstorage:paintbrush;?Alguém guardou itens na minha sala sem pedir ajuda, ou eu testei uma mochila cheia.", "p18wd_s03", "120;C:pacote_decoracao", shape="hexagon"),
    ]


def build() -> list[dict]:
    return [
        tree_chapter("guia_natureza_fauna", "Natureza · Animais e criaturas",
                     "Observe, alimente, dome ou enfrente. Cada ramo é livre.", "naturalist:capture_net", _fauna(),
                     links=["p10c_trough", "p10c_fauna"]),
        tree_chapter("guia_natureza_mesa", "Natureza · Da horta à mesa",
                     "Vinho, queijo, chá, cerveja, pão e um lugar para servir.", "vinery:apple_press", _mesa(),
                     links=["p10c_farm_charm", "p10c_letsdo_trio"]),
        tree_chapter("guia_natureza_colonia", "Natureza · Vida na colônia",
                     "Do primeiro construtor a uma vila de 25 moradores.", "minecolonies:blockhutbuilder", _colonia(),
                     links=["p10c_domum"]),
        tree_chapter("guia_exploracao_biomas", "Exploração · Biomas para visitar",
                     "Lugares que valem a viagem. Use a bússola de biomas.", "minecraft:filled_map", _biomas(),
                     links=["wd_biomes"]),
        tree_chapter("guia_construcao_casa", "Construção · Casa completa",
                     "Telhado, janela, porta, caminho, luz e móveis.", "mcwroofs:roofing_hammer", _casa(),
                     links=["ar_chipped", "ar_framed"]),
        tree_chapter("guia_construcao_estoque", "Construção · Estoque organizado",
                     "Baús que crescem e trabalham.", "sophisticatedstorage:controller", _estoque()),
    ]
