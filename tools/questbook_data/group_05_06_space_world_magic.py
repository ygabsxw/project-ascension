"""Groups 5 & 6: Espaço & Exploração (5 chapters) + Magia, Natureza & Projetos (4 chapters)."""
from questbook_lib import (
    make_checkmark_task,
    make_dimension_task,
    make_item_reward,
    make_item_task,
    make_structure_task,
    make_table_reward,
    make_xp_reward,
    quest,
)


def build_group_05_space_exploration() -> list[dict]:
    # 1. Ad Astra (Tiers 1-4)
    ch_astra = {
        "filename": "espaco_ad_astra",
        "title": "Ad Astra · Primeiro Foguete, Lua e Marte",
        "subtitle": "Combustível, oxigênio, traje espacial, pouso seguro e automação pós-descoberta",
        "icon": "ad_astra:tier_1_rocket",
        "quests": [
            quest(
                "sp_infra", 0, 0,
                "Base de Lançamento",
                "Tudo que a primeira viagem precisa, feito na Terra",
                [
                    "Quatro máquinas formam a base: a NASA Workbench monta o foguete, a Launch Pad o segura, a Fuel Refinery faz combustível e o Oxygen Loader enche o traje.",
                    "A refinaria recebe petróleo e energia. O carregador recebe água e energia. Qualquer fonte de energia do pack serve, então comece com a que você já tem.",
                    "Monte a céu aberto. O petróleo pode vir de um poço no oceano, de outro mod ou da linha de petróleo do livro.",
                ],
                [
                    make_item_task("sp_nasa", "ad_astra:nasa_workbench"),
                    make_item_task("sp_pad", "ad_astra:launch_pad"),
                    make_item_task("sp_ref", "ad_astra:fuel_refinery"),
                    make_item_task("sp_oxy", "ad_astra:oxygen_loader"),
                ],
                rewards=[make_xp_reward("sp_infra", 150), make_item_reward("sp_infra", "ad_astra:ti_69", 1)],
                shape="gear",
            ),
            quest(
                "sp_suit", 2.5, -1.5,
                "Traje Espacial",
                "Quatro peças e ar no tanque",
                [
                    "O traje segura o frio e fornece oxigênio, mas só com as quatro peças vestidas e ar dentro. Coloque o peitoral no Oxygen Loader até encher.",
                    "O ar acaba enquanto você minera. Leve um Gas Tank cheio e volte para a base quando chegar à metade.",
                    "Uma Launch Pad reserva e uma Waystone cabem na bagagem e resolvem quase todo imprevisto da volta.",
                ],
                [
                    make_item_task("sp_helm", "ad_astra:space_helmet"),
                    make_item_task("sp_chest", "ad_astra:space_suit"),
                ],
                deps=["sp_infra"],
                rewards=[make_xp_reward("sp_suit", 125)],
            ),
            quest(
                "sp_rocket1", 2.5, 1.5,
                "Foguete Tier 1",
                "O primeiro bilhete para a Lua",
                [
                    "Monte o foguete na NASA Workbench: aço no corpo, dois tanques, quatro aletas, um motor e a ponta.",
                    "Ponha o foguete sobre a Launch Pad. Clique agachado para abrir o inventário e abastecer com três baldes. Embarque e segure Espaço para a contagem.",
                    "Era VI. Antes de partir, guarde outros três baldes na carga: o foguete não volta vazio.",
                ],
                [make_item_task("sp_r1", "ad_astra:tier_1_rocket")],
                deps=["sp_infra"],
                rewards=[make_xp_reward("sp_rocket1", 200)],
                shape="diamond", size=1.15,
            ),
            quest(
                "sp_moon", 5.5, 0.0,
                "Pouso na Lua",
                "Desh, vilas e a Amostra Lunar",
                [
                    "Segure Espaço na descida até o módulo parar. Depois procure desh no subsolo: ele forma o corpo do foguete Tier 2.",
                    "Baús de vilas e ruínas lunares podem trazer a Amostra Lunar. Com ela na base, uma receita do pack produz desh sem gastar a amostra.",
                    "O ar do traje dita o ritmo. Cave perto do pouso na primeira visita e explore longe na segunda.",
                ],
                [
                    make_dimension_task("sp_moon_dim", "ad_astra:moon", "Pisar na Lua"),
                    make_item_task("sp_desh", "ad_astra:desh_ingot", 4),
                ],
                deps=["sp_suit", "sp_rocket1"],
                rewards=[make_xp_reward("sp_moon", 250), make_table_reward("sp_moon", "kit_exploracao", "choice")],
                shape="diamond", size=1.2,
            ),
            quest(
                "sp_base_oxy", 8.0, -1.5,
                "Sala com Ar",
                "Tire o capacete sem medo",
                [
                    "O Oxygen Distributor enche uma sala fechada quando recebe água e energia. Ele também deixa a temperatura segura.",
                    "Use blocos inteiros nas paredes e Airlock na entrada. O botão Show Oxygen pinta onde há ar; se a mancha sai da sala, existe uma fresta.",
                    "Comece com uma sala pequena. Quanto maior o volume, maior o consumo.",
                ],
                [make_item_task("sp_dist", "ad_astra:oxygen_distributor")],
                deps=["sp_moon"],
                rewards=[make_xp_reward("sp_base_oxy", 175)],
                optional=True,
            ),
            quest(
                "sp_mars", 8.0, 1.5,
                "Foguete Tier 2 e Marte",
                "Desh no casco, ostrum no destino",
                [
                    "O Tier 2 troca o aço por desh e chega a Marte. Lá está o ostrum, usado no Tier 3.",
                    "O planeta é frio e sem ar. Os templos guardam bom saque, inclusive a Amostra Marciana, que libera produção de ostrum em casa.",
                    "O mesmo foguete alcança Fobos e Deimos. Se pretende ir aos planetas distantes, passe lá na volta.",
                ],
                [
                    make_dimension_task("sp_mars_dim", "ad_astra:mars", "Pisar em Marte"),
                    make_item_task("sp_ostrum", "ad_astra:ostrum_ingot", 4),
                ],
                deps=["sp_moon"],
                rewards=[make_xp_reward("sp_mars", 300)],
                shape="diamond",
            ),
            quest(
                "sp_venus_glacio", 11.0, 0.0,
                "Vênus e Mercúrio",
                "Prepare o traje para o calor",
                [
                    "O Tier 3 abre os dois planetas quentes. O traje comum não protege: monte o de netherite antes de embarcar.",
                    "Vênus tem calorite, metal do Tier 4, e chuva ácida. Mercúrio tem o sol mais forte do sistema.",
                    "Com o Tier 4 você chega a Glacio, que tem ar para respirar.",
                ],
                [
                    make_item_task("sp_nsuit", "ad_astra:netherite_space_suit"),
                    make_item_task("sp_cal", "ad_astra:calorite_ingot", 4),
                ],
                deps=["sp_mars"],
                rewards=[make_xp_reward("sp_venus_glacio", 350), make_item_reward("sp_venus_glacio", "ad_astra:cryo_freezer", 1)],
            ),
            quest(
                "sp_asc_structures", 5.5, 2.5,
                "Masmorra Lunar",
                "A primeira ruína fora da Terra",
                [
                    "A Lua tem masmorras próprias, enterradas sob a poeira. Elas trazem saque melhor que o das vilas.",
                    "Use o Explorer's Compass na Lua e leve blocos para fechar o caminho atrás de você. Combate com pouca gravidade joga os dois lados longe.",
                    "Na mesma viagem, procure também a nave acidentada do pack.",
                ],
                [make_structure_task("sp_lprobe", "ad_astra:moon_dungeon", "Encontre uma masmorra lunar")],
                deps=["sp_moon"],
                rewards=[make_xp_reward("sp_asc_structures", 200), make_table_reward("sp_asc_structures", "kit_exploracao", "random")],
                icon="ascension:lunar_sample", shape="diamond", optional=True,
            ),
        ],
    }

    # 2. Ad Astra: Planets (Tiers 5-10)
    ch_planets = {
        "filename": "espaco_planets_exterior",
        "title": "Ad Astra: Planets · Sistema Solar Exterior",
        "subtitle": "Foguetes Tiers 5–10, luas de Júpiter, Saturno, Urano, Netuno, Plutão e Éris",
        "icon": "adastraplanets:tier_5_rocket",
        "quests": [
            quest(
                "pl_intro", 0, 0,
                "Além de Glacio",
                "Vinte e dois mundos opcionais",
                [
                    "O Ad Astra: Planets leva você de Fobos a Disnomia. Cada mundo tem um metal próprio, e cada foguete usa metais do grupo anterior.",
                    "O capítulo Sistema Solar Exterior mostra a ordem e o que buscar em cada lua. Aqui ficam os marcos principais.",
                    "Nenhuma era exige essas viagens. Visite os mundos que chamarem a sua atenção.",
                ],
                [make_checkmark_task("pl_intro", "Quero ir além de Glacio.")],
                rewards=[make_xp_reward("pl_intro", 100)],
                icon="ad_astra:jet_suit", shape="octagon",
            ),
            quest(
                "pl_t5_jupiter", 2.5, 0,
                "Tier 5 e Júpiter",
                "Era VIII: as grandes luas",
                [
                    "O Tier 5 junta helionite de Mercúrio, umbrite de Fobos e pallorite de Deimos na Advanced NASA Workbench.",
                    "Com ele você alcança Io, Europa, Ganimedes e Calisto. Calisto é a mais calma para o primeiro pouso.",
                    "Júpiter tem gravidade duas vezes e meia a da Terra. Uma queda pequena já machuca.",
                ],
                [
                    make_item_task("pl_r5", "adastraplanets:tier_5_rocket"),
                    make_dimension_task("pl_cal", "adastraplanets:callisto", "Pise em Calisto"),
                ],
                deps=["pl_intro"],
                rewards=[make_xp_reward("pl_t5_jupiter", 350)],
                shape="diamond",
            ),
            quest(
                "pl_t6_saturn", 5.0, -1.5,
                "Tier 6 e Saturno",
                "Titã, Encélado, Reia e Jápeto",
                [
                    "O Tier 6 usa metais das quatro luas de Júpiter e o stormium do próprio planeta.",
                    "Titã tem lagos de hidrocarboneto. Encélado tem gêiseres. As duas ficam bem longe do sol, então leve bateria.",
                ],
                [make_item_task("pl_r6", "adastraplanets:tier_6_rocket")],
                deps=["pl_t5_jupiter"],
                rewards=[make_xp_reward("pl_t6_saturn", 400)],
                optional=True,
            ),
            quest(
                "pl_t7_uranus", 5.0, 1.5,
                "Tier 7 e Urano",
                "Titânia, Oberon e Miranda",
                [
                    "O Tier 7 leva cassinium de Saturno no corpo e metais das luas nas outras peças.",
                    "A partir daqui vale ligar cada posto à base da Terra. Baús e tanques do Ender Storage usam cores iguais nas duas pontas e dispensam cabo.",
                ],
                [make_item_task("pl_r7", "adastraplanets:tier_7_rocket")],
                deps=["pl_t5_jupiter"],
                rewards=[make_xp_reward("pl_t7_uranus", 450)],
                optional=True,
            ),
            quest(
                "pl_t8_t10", 8.0, 0.0,
                "Fim do Mapa",
                "Era IX: Netuno, Plutão e Éris",
                [
                    "Os três últimos foguetes saem da Stellar NASA Workbench. O Tier 8 chega a Netuno e Tritão, o 9 a Plutão e Caronte, o 10 a Éris e Disnomia.",
                    "Faz mais de 230 graus negativos em Éris e quase não há luz. Um posto com ar, energia e um baú ligado à Terra já é uma grande obra.",
                ],
                [
                    make_item_task("pl_r10", "adastraplanets:tier_10_rocket"),
                    make_dimension_task("pl_eris", "adastraplanets:eris", "Pise em Éris"),
                ],
                deps=["pl_t5_jupiter"],
                rewards=[make_xp_reward("pl_t8_t10", 750)],
                shape="diamond", size=1.25, optional=True,
            ),
        ],
    }

    # 3. Oceanos
    ch_ocean = {
        "filename": "exploracao_oceanos",
        "title": "Oceanos · Profundezas, Recifes & Ruínas",
        "subtitle": "Hybrid Aquatic, Aquaculture 2, Deeper Oceans, Monumentos e Catalisador Abissal",
        "icon": "ascension:abyssal_catalyst",
        "quests": [
            quest(
                "oc_fishing", 0, 0,
                "Pesca Montável",
                "Anzol, linha e boia trocáveis",
                [
                    "O Aquaculture deixa você trocar as partes da vara na Tackle Box. Cada anzol muda uma coisa: peixe mais pesado, fisgada dupla ou mais durabilidade.",
                    "Pesque em biomas diferentes. Muitos peixes só aparecem em um tipo de água, e alguns só em certa hora.",
                    "Baús pescados podem trazer neptunium, material de ferramentas próprias para a água.",
                ],
                [
                    make_item_task("oc_rod", "aquaculture:iron_fishing_rod"),
                    make_item_task("oc_tbox", "aquaculture:tackle_box"),
                ],
                rewards=[make_xp_reward("oc_fishing", 75), make_item_reward("oc_fishing", "hybrid_aquatic:pearl", 2)],
            ),
            quest(
                "oc_diving", 2.5, -1.5,
                "Capacete de Mergulho",
                "Ver e respirar mais tempo",
                [
                    "O oceano deste pack é bem mais fundo que o original. O Diving Helmet é o jeito mais barato de começar a explorar.",
                    "Porta ou bloco oco cria um bolsão de ar para descansar. Poção de visão noturna muda tudo abaixo dos 40 blocos.",
                    "Para ficar horas no fundo, parta para um submarino do Create Deep Seas.",
                ],
                [make_item_task("oc_dhelm", "hybrid_aquatic:diving_helmet")],
                deps=["oc_fishing"],
                rewards=[make_xp_reward("oc_diving", 100)],
            ),
            quest(
                "oc_structures", 2.5, 1.5,
                "Monumento Oceânico",
                "Mais salas, mais guardiões",
                [
                    "O monumento foi refeito: há alas novas e um caminho menos óbvio até os Elder Guardians.",
                    "Os guardiões causam fadiga e impedem mineração rápida. Leve leite e derrote os anciãos primeiro.",
                    "Os baús de estruturas do mar podem trazer o Catalisador Abissal, ingrediente da Liga de Pressão.",
                ],
                [make_structure_task("oc_mon", "betteroceanmonuments:ocean_monument", "Encontre um Monumento Oceânico")],
                deps=["oc_fishing"],
                rewards=[make_xp_reward("oc_structures", 175), make_table_reward("oc_structures", "kit_exploracao", "random")],
                shape="diamond", optional=True,
            ),
            quest(
                "oc_abyssal", 5.5, 0.0,
                "Liga de Pressão",
                "O oceano entra na última era",
                [
                    "A Liga de Pressão nasce de um Catalisador Abissal e entra no Núcleo da Ascensão. É a ligação do mar com o fim da campanha.",
                    "O catalisador aparece em baús do oceano. Sem sorte? Fabrique com um Oxygene Diffuser do Deep Seas, coração do mar, concha de náutilo e cristais de prismarinho.",
                    "Faça duas ligas de uma vez. Uma fica para a Era X e a outra para os projetos navais.",
                ],
                [
                    make_item_task("oc_cat", "ascension:abyssal_catalyst"),
                    make_item_task("oc_alloy", "ascension:pressure_alloy", 2),
                ],
                deps=["oc_diving"],
                rewards=[make_xp_reward("oc_abyssal", 250)],
                shape="hexagon", size=1.15,
            ),
            quest(
                "oc_asc_station", 5.5, 2.0,
                "Queda de Baleia",
                "Um banquete no fundo do mar",
                [
                    "Quando uma baleia morre, o corpo vira um pequeno mundo de vida no leito do oceano. O Hybrid Aquatic recria isso.",
                    "Desça com luz fraca e observe antes de chegar perto: há animais raros em volta dos ossos.",
                    "Marque o local. Ele fica bonito em foto e serve de referência para achar a base abissal da região.",
                ],
                [make_structure_task("oc_ab_st", "hybrid_aquatic:whale_fall", "Encontre uma queda de baleia")],
                deps=["oc_diving"],
                rewards=[make_xp_reward("oc_asc_station", 175), make_table_reward("oc_asc_station", "kit_exploracao", "random")],
                icon="minecraft:bone_block", shape="diamond", optional=True,
            ),
        ],
    }

    # 4. Mundo, Biomas, The Lost Cities & Dungeons
    ch_world = {
        "filename": "exploracao_mundo_cidades",
        "title": "Mundo, Biomas, Lost Cities & Dungeons",
        "subtitle": "Regions Unexplored, Nullscape, dimensão The Lost Cities, Lootr e Ruínas",
        "icon": "explorerscompass:explorerscompass",
        "quests": [
            quest(
                "wd_biomes", 0, 0,
                "Bússola da Natureza",
                "Encontre o bioma antes de andar",
                [
                    "Regions Unexplored acrescenta dezenas de biomas. A Nature's Compass mostra a direção e a distância de qualquer um deles.",
                    "Abra a bússola, filtre pelo nome e siga a seta. Ela também mostra clima e se o bioma existe no mundo atual.",
                    "Procure por recurso, não só por beleza: madeira, flor e animal mudam de um bioma para outro.",
                ],
                [make_item_task("wd_nc", "naturescompass:naturescompass")],
                rewards=[make_xp_reward("wd_biomes", 60)],
            ),
            quest(
                "wd_lostcities", 2.5, -1.5,
                "Lost Cities",
                "Durma aqui e acorde na cidade",
                [
                    "Ponha dois blocos de diamante lado a lado e uma cama sobre eles. Cerque a cama com seis crânios de esqueleto e durma.",
                    "Você acorda em uma cidade vazia que ocupa o mundo inteiro. Há metrô, prédios e estradas, todos com saque.",
                    "Leve o material de outro portal ou uma Waystone. A cama da cidade é a sua saída.",
                ],
                [make_dimension_task("wd_lc_dim", "lostcities:lostcity", "Entre nas Lost Cities")],
                deps=["wd_biomes"],
                rewards=[make_xp_reward("wd_lostcities", 200), make_table_reward("wd_lostcities", "kit_exploracao", "choice")],
                icon="minecraft:diamond_block", shape="diamond", size=1.15,
            ),
            quest(
                "wd_dungeons", 2.5, 1.5,
                "Bússola do Explorador",
                "Da lista de ruínas ao portão",
                [
                    "A Explorer's Compass lista as estruturas do mundo onde você está. Escolha uma e siga a seta.",
                    "O Templo Abandonado é um bom primeiro alvo: cabe em uma tarde e o saque aparece logo.",
                    "Baús de ruína são individuais. O que você tira não some para os amigos.",
                ],
                [
                    make_item_task("wd_ec", "explorerscompass:explorerscompass"),
                    make_structure_task("wd_da", "dungeons_arise:abandoned_temple", "Encontre o Templo Abandonado"),
                ],
                deps=["wd_biomes"],
                rewards=[make_xp_reward("wd_dungeons", 150), make_table_reward("wd_dungeons", "kit_exploracao", "random")],
                optional=True,
            ),
            quest(
                "wd_telemetry", 5.5, 0.0,
                "Chip de Telemetria",
                "Um pedaço de memória de outra civilização",
                [
                    "O chip aparece em ruínas do pack, na terra, no mar e no espaço. Ninguém sabe ao certo quem o fabricou.",
                    "Ele tem uso prático: uma receita do JEI transforma um chip, um Núcleo Elétrico e aço em dois Processadores Digitais, metade do trabalho da Era IV.",
                    "Quer saber de onde veio? O capítulo O Legado Perdido começa por aqui.",
                ],
                [make_item_task("wd_chip", "ascension:ancient_telemetry_chip")],
                deps=["wd_biomes"],
                rewards=[make_xp_reward("wd_telemetry", 200)],
                shape="diamond", optional=True,
            ),
            quest(
                "wd_asc_outposts", 5.5, 2.0,
                "Acampamento de Illagers",
                "Treino antes das grandes ruínas",
                [
                    "O Dungeons and Taverns espalha acampamentos pequenos, com poucos inimigos e um ou dois baús.",
                    "Chegue de noite pela mata ou suba em uma árvore e use o arco. Derrote o capitão por último se não quiser uma invasão na sua vila.",
                    "Se deu certo sem gastar toda a comida, você está pronto para um bunker ou um campo de pesquisa.",
                ],
                [make_structure_task("wd_flab", "nova_structures:illager_camp", "Encontre um acampamento de illagers")],
                deps=["wd_biomes"],
                rewards=[make_xp_reward("wd_asc_outposts", 150), make_table_reward("wd_asc_outposts", "pecas_engenharia", "random")],
                icon="minecraft:crossbow", shape="diamond", optional=True,
            ),
        ],
    }

    # 5. Dimensões & Bosses
    ch_boss = {
        "filename": "exploracao_dimensoes_bosses",
        "title": "Dimensões e chefes",
        "subtitle": "Portas para outros mundos e o que enfrentar neles",
        "icon": "cataclysm:flame_eye",
        "quests": [
            quest(
                "bs_twilight", 0, -2.0,
                "The Twilight Forest",
                "Água, flores e um diamante",
                [
                    "Cave um quadrado de 2 por 2 com um bloco de profundidade, encha de água e cerque com flores, mudas ou grama. Jogue um diamante na água e saia de perto do raio.",
                    "Naga e Lich vêm primeiro. Depois abrem três caminhos: Labirinto e Hidra, Cavaleiros e Ur-Ghast, Yeti e Rainha da Neve. Áreas fora da ordem ficam protegidas.",
                    "O Magic Map mostra as estruturas como ícones. Você ganha um ao entrar.",
                ],
                [make_dimension_task("bs_tf_dim", "twilightforest:twilight_forest", "Entrar em The Twilight Forest")],
                rewards=[make_xp_reward("bs_twilight", 150), make_item_reward("bs_twilight", "twilightforest:magic_map", 1)],
                icon="twilightforest:naga_scale", shape="diamond",
            ),
            quest(
                "bs_aether", 0, 0.0,
                "The Aether",
                "Um portal claro para ilhas no céu",
                [
                    "Monte uma moldura como a do Nether, mas de Glowstone, e use um balde de água por dentro.",
                    "Ferramentas do mundo normal rendem pouco lá. Troque logo por Skyroot, Holystone e Zanite, e use o Altar para consertar e melhorar itens.",
                    "Leve blocos para pontes. Cair da borda devolve você ao Overworld, bem alto no céu, então tenha um jeito de frear a queda.",
                ],
                [make_dimension_task("bs_ae_dim", "aether:the_aether", "Entrar em The Aether")],
                rewards=[make_xp_reward("bs_aether", 150), make_item_reward("bs_aether", "aether:ambrosium_shard", 8)],
                icon="aether:enchanted_gravitite", shape="diamond",
            ),
            quest(
                "bs_otherside", 0, 2.0,
                "Coração das profundezas",
                "O Warden guarda a chave",
                [
                    "O Heart of the Deep cai do Warden. Ele abre o portal que fica no centro da Ancient City.",
                    "Lute em espaço aberto e mantenha distância, mas lembre do ataque sônico, que atravessa paredes. Outra opção é preparar o terreno com armadilhas antes de chamar o bicho.",
                    "Guarde também a Warden Carapace: ela entra no Reinforced Echo Shard e na armadura do mod.",
                ],
                [make_item_task("bs_hotd", "deeperdarker:heart_of_the_deep")],
                rewards=[make_xp_reward("bs_otherside", 250)],
                shape="diamond",
            ),
            quest(
                "bs_alexscaves", 3.0, -1.5,
                "Mapas para cavernas raras",
                "Spelunkery Table",
                [
                    "Cave Tablets aparecem em cabanas subterrâneas abandonadas. Leve um Cave Tablet e papel para a Spelunkery Table e resolva o jogo de palavras.",
                    "Acertar gera um Cave Codex. Com ele você faz um mapa que aponta para uma caverna magnética, primitiva, tóxica, abissal, sombria ou de doces.",
                    "Cada uma pede preparo próprio. Leia o livro das cavernas antes de escavar o caminho até lá.",
                ],
                [make_item_task("bs_spelunk", "alexscaves:spelunkery_table")],
                rewards=[make_xp_reward("bs_alexscaves", 150)],
            ),
            quest(
                "bs_cataclysm", 3.0, 1.5,
                "Olhos que acham chefes",
                "Eye of Flame e os outros",
                [
                    "Cada chefe do L_Ender's Cataclysm tem um olho. Lance no ar e siga a direção. O de fogo procura a Burning Arena, no Nether.",
                    "A receita do Eye of Flame leva dois Netherite Scrap, um Ender Eye, pó de blaze e areia das almas.",
                    "Esses chefes foram feitos para quem já passou do Wither ou joga em grupo. Observe os golpes na primeira tentativa em vez de insistir no dano.",
                ],
                [make_item_task("bs_feye", "cataclysm:flame_eye")],
                rewards=[make_xp_reward("bs_cataclysm", 250), make_table_reward("bs_cataclysm", "kit_exploracao", "choice")],
                shape="diamond",
            ),
            quest(
                "bs_mowzie_apoth", 6.0, 0.0,
                "Gemas do Apotheosis",
                "Um encaixe, um bônus",
                [
                    "Gemas caem de monstros e aparecem em baús. A Gem Cutting Table junta duas iguais em uma de pureza maior, com Gem Dust e material de raridade.",
                    "Encaixe a gema no equipamento pela Smithing Table. O bônus muda conforme o tipo de item, então leia a descrição antes.",
                    "Gemas repetidas ou fracas viram Gem Dust na Salvaging Table.",
                ],
                [make_item_task("bs_gemt", "apotheosis:gem_cutting_table")],
                rewards=[make_xp_reward("bs_mowzie_apoth", 175), make_item_reward("bs_mowzie_apoth", "apotheosis:gem_dust", 8)],
            ),
        ],
    }

    return [ch_astra, ch_planets, ch_ocean, ch_world, ch_boss]


def build_group_06_magic_genesis_projects() -> list[dict]:
    # 1. Artes Arcanas
    ch_magic = {
        "filename": "magia_arcana",
        "title": "Artes arcanas",
        "subtitle": "O primeiro item de cada escola de magia",
        "icon": "ars_nouveau:novice_spell_book",
        "quests": [
            quest(
                "mg_ars_start", 0, -2.0,
                "Ars Nouveau: seu primeiro feitiço",
                "Livro, forma e efeito",
                [
                    "O Novice Spell Book leva um livro e quatro ferramentas de ferro. Aperte a tecla do livro e monte: Projectile + Break já é um feitiço de mineração.",
                    "A Imbuement Chamber usa Source para transformar lápis-lazúli ou ametista em Source Gems.",
                    "Mana é sua e volta sozinha. Source é da base e precisa ser gerada.",
                ],
                [
                    make_item_task("mg_ars_bk", "ars_nouveau:novice_spell_book"),
                    make_item_task("mg_ars_im", "ars_nouveau:imbuement_chamber"),
                ],
                rewards=[make_xp_reward("mg_ars_start", 100), make_item_reward("mg_ars_start", "ars_nouveau:source_jar", 1)],
            ),
            quest(
                "mg_ars_app", 2.5, -2.0,
                "Ars Nouveau: Enchanting Apparatus",
                "A bancada das receitas avançadas",
                [
                    "O aparato fica sobre um Arcane Core, com pedestais ao redor. É nele que nascem criaturas ajudantes, joias e boa parte das ferramentas do mod.",
                    "Ele também aplica encantamentos escolhidos por você, sem sorteio. O custo aparece no JEI.",
                    "Deixe um Source Jar cheio por perto: várias receitas param no meio se faltar Source.",
                ],
                [make_item_task("mg_ars_ea", "ars_nouveau:enchanting_apparatus")],
                deps=["mg_ars_start"],
                rewards=[make_xp_reward("mg_ars_app", 125)],
            ),
            quest(
                "mg_irons", 0, 0.0,
                "Iron's Spells: o primeiro pergaminho",
                "Scroll Forge e Inscription Table",
                [
                    "Na Scroll Forge, junte papel, tinta e um foco. O foco decide a escola: Fogo, Gelo, Raio, Sagrado, Ender, Sangue, Evocação ou Natureza.",
                    "Leve o pergaminho para a Inscription Table e grave no grimório. O pergaminho também pode ser usado direto, uma vez.",
                    "A forja pede Crying Obsidian e ardósia polida. Portais em ruínas costumam ter a obsidiana.",
                ],
                [
                    make_item_task("mg_ir_sf", "irons_spellbooks:scroll_forge"),
                    make_item_task("mg_ir_it", "irons_spellbooks:inscription_table"),
                ],
                rewards=[make_xp_reward("mg_irons", 100), make_item_reward("mg_irons", "irons_spellbooks:copper_spell_book", 1)],
            ),
            quest(
                "mg_occultism", 0, 2.0,
                "Occultism: o dicionário",
                "Um livro que ensina a desenhar",
                [
                    "Quebre grama até achar a semente de Demon's Dream. A semente com um livro vira o Dictionary of Spirits, que ensina o mod inteiro.",
                    "O giz branco sai impuro da bancada. Jogue-o no fogo espiritual para purificar.",
                    "Um ritual é um desenho de giz com velas e tigelas. O dicionário projeta a prévia no chão, em tamanho real.",
                ],
                [
                    make_item_task("mg_occ_d", "occultism:dictionary_of_spirits"),
                    make_item_task("mg_occ_c", "occultism:chalk_white"),
                ],
                rewards=[make_xp_reward("mg_occultism", 100)],
            ),
            quest(
                "mg_forbidden", 3.0, 0.0,
                "Forbidden & Arcanus: cristais e pó",
                "Os dois primeiros materiais",
                [
                    "Arcane Crystal vem de minério no subsolo. Moído, ele vira a base do Mundabitur Dust, que ativa as construções do mod.",
                    "Uma receita rende quatro pós. Guarde alguns: a Forja de Hefesto e o Clibano dependem deles.",
                    "Membrana de Phantom é o ingrediente que costuma faltar. Fique três noites sem dormir ou compre de quem tem.",
                ],
                [
                    make_item_task("mg_fa_ac", "forbidden_arcanus:arcane_crystal", 4),
                    make_item_task("mg_fa_md", "forbidden_arcanus:mundabitur_dust"),
                ],
                rewards=[make_xp_reward("mg_forbidden", 125)],
            ),
            quest(
                "mg_blood_evil", 3.0, 2.0,
                "EvilCraft: gemas escuras",
                "Dark Gem e Blood Infuser",
                [
                    "Dark Gem é um minério profundo. Com uma maçã ela vira Darkened Apple; o que sobra de um animal alimentado com ela transforma um livro no manual do mod.",
                    "O Blood Infuser enche tanques com sangue e transforma itens. O núcleo dele é a Blood Infusion Core.",
                    "O sangue vem do Blood Extractor, que recolhe das criaturas derrotadas.",
                ],
                [
                    make_item_task("mg_ec_dg", "evilcraft:dark_gem", 2),
                    make_item_task("mg_ec_bi", "evilcraft:blood_infuser"),
                ],
                rewards=[make_xp_reward("mg_blood_evil", 125)],
                optional=True,
            ),
        ],
    }

    # 2. Projeto Genesis (Jurassic Reborn) — follows QUESTS.md & EXPLORATION.md!
    ch_genesis = {
        "filename": "projeto_genesis",
        "title": "Projeto Genesis · Fósseis, DNA e Parque",
        "subtitle": "Do fóssil ao parque, com o Jurassic Reborn",
        "icon": "jurassicreborn:dna_digitizer",
        "quests": [
            quest(
                "gen_fossils", 0, 0,
                "Primeiros achados",
                "Âmbar no fundo, fóssil na pedra",
                [
                    "O minério de âmbar aparece nas camadas profundas. Para guardar o bloco inteiro, use uma picareta com Silk Touch. Sítios de escavação no deserto e no gelo mostram fósseis já expostos.",
                    "Não quebre um fóssil direto: use Plaster and Bandage no bloco antes. A recompensa traz quatro.",
                    "O Projeto Genesis é um ramo opcional. Você decide quantas espécies quer e quando parar.",
                ],
                [make_item_task("gen_amber", "jurassicreborn:amber_ore")],
                rewards=[make_xp_reward("gen_fossils", 75), make_item_reward("gen_fossils", "jurassicreborn:plaster_and_bandage", 4)],
                shape="heart",
            ),
            quest(
                "gen_cleaning", 2.5, 0,
                "Limpar e digitalizar",
                "Fossil Cleaner e DNA Digitizer",
                [
                    "O Fossil Cleaner lava o bloco com gesso e entrega o osso. Basta água no tanque da esquerda.",
                    "O DNA Digitizer lê o material e grava em Storage Discs. Âmbar e carne entram na primeira coluna, tecido mole na segunda e discos vazios no centro.",
                    "Tecido mole vem do Fossil Crusher. Na escavação Genesis você pode recuperar o Fossil Cleaner e o DNA Processor.",
                ],
                [
                    make_item_task("gen_clean", "jurassicreborn:fossil_cleaner"),
                    make_item_task("gen_ext", "jurassicreborn:dna_digitizer"),
                ],
                deps=["gen_fossils"],
                rewards=[make_xp_reward("gen_cleaning", 125)],
            ),
            quest(
                "gen_sequencer", 5.0, 0,
                "Biblioteca de DNA",
                "DNA Processor e DNA Storage",
                [
                    "A parte de cima do DNA Processor é uma biblioteca. Coloque discos gravados, e ela soma os pedaços da mesma espécie até 100%.",
                    "A parte de baixo enche frascos com a espécie escolhida. Ela pede enzima e frascos vazios, e pode falhar.",
                    "Guarde os frascos no DNA Storage em até cinco minutos. Fora do frio eles se perdem.",
                ],
                [
                    make_item_task("gen_seq", "jurassicreborn:dna_processor"),
                    make_item_task("gen_syn", "jurassicreborn:dna_storage"),
                ],
                deps=["gen_cleaning"],
                rewards=[make_xp_reward("gen_sequencer", 150)],
            ),
            quest(
                "gen_incubator", 7.5, 0,
                "Ovo e incubadora",
                "Egg Processor e Incubator",
                [
                    "O Egg Processor junta um frasco viável, uma seringa vazia e um ovo de galinha. O resultado é um ovo da espécie.",
                    "O Incubator choca vários ovos ao mesmo tempo e usa Peat Moss. A temperatura influencia o sexo do filhote.",
                    "Mamíferos e animais aquáticos vão para o Cultivator em vez da incubadora.",
                ],
                [
                    make_item_task("gen_emb", "jurassicreborn:egg_processor"),
                    make_item_task("gen_inc", "jurassicreborn:incubator"),
                ],
                deps=["gen_sequencer"],
                rewards=[make_xp_reward("gen_incubator", 200), make_item_reward("gen_incubator", "jurassicreborn:feeder", 1)],
                shape="gear", size=1.15,
            ),
            quest(
                "gen_enclosure", 10.0, -1.5,
                "Comida antes do animal",
                "Feeder dentro da cerca",
                [
                    "O Feeder abre sozinho quando um animal com fome chega perto. Abasteça com a comida da dieta certa ou com uma Food Crate.",
                    "Comece com herbívoros. Eles são mais fáceis de recuperar se a cerca falhar.",
                    "Poucos animais bem cuidados pesam menos no servidor que um recinto lotado.",
                ],
                [make_item_task("gen_feed", "jurassicreborn:feeder")],
                deps=["gen_fossils"],
                rewards=[make_xp_reward("gen_enclosure", 150)],
            ),
            quest(
                "gen_park", 10.0, 1.5,
                "Um recinto aberto a visitas",
                "Do cercado ao parque",
                [
                    "Um parque começa com um recinto pronto, um caminho para o público e uma placa. O resto cresce em volta disso.",
                    "Escolha um estilo só seu: reserva natural, centro de pesquisa, aquário ou safári de carro.",
                    "Peça a um amigo para visitar e observar onde ele se perde. É o melhor teste.",
                ],
                [make_checkmark_task("gen_park", "Meu primeiro recinto está aberto para visitas.")],
                deps=["gen_enclosure"],
                rewards=[make_xp_reward("gen_park", 250), make_table_reward("gen_park", "pacote_decoracao", "choice")],
                icon="jurassicreborn:paddock_sign", shape="heart", optional=True,
            ),
            quest(
                "gen_asc_digsite", 2.5, 2.0,
                "Sítio de Escavação Genesis",
                "Uma tenda que ninguém recolheu",
                [
                    "O sítio tem uma trincheira com ossos à mostra, minério de âmbar e uma tenda de laboratório. Procure por ele com a Explorer's Compass.",
                    "Verifique os caixotes da tenda e as bordas da trincheira. Quem trabalhava ali saiu com pressa.",
                    "Leve gesso e bandagem para não perder os fósseis expostos.",
                ],
                [make_structure_task("gen_dig", "ascension:genesis_digsite_lab", "Encontrar o Sítio de Escavação Genesis")],
                deps=["gen_fossils"],
                rewards=[make_xp_reward("gen_asc_digsite", 150)],
                icon="minecraft:bone_block", shape="diamond", optional=True,
            ),
        ],
    }

    # 3. Fazenda, Culinária, Abelhas & Cultivos Místicos
    ch_farm = {
        "filename": "fazenda_abelhas_cultivos",
        "title": "Fazenda, Culinária, Abelhas & Cultivos",
        "subtitle": "Farmer's Delight, Let's Do, Productive Bees e Mystical Agriculture",
        "icon": "farmersdelight:cooking_pot",
        "quests": [
            quest(
                "fm_delight", 0, -1.5,
                "Cozinha com Calor Embaixo",
                "Farmer's Delight: fogão, panela e tábua",
                [
                    "A Cooking Pot só cozinha com calor embaixo. Ponha a panela sobre o Stove, uma fogueira ou outra fonte de fogo, coloque os ingredientes e deixe a tigela no espaço do recipiente quando o prato pedir.",
                    "Na Cutting Board, deixe o alimento na tábua e clique com uma faca. Ela rende fatias e partes que várias receitas da panela usam. O Stove também assa comida direto na chapa, sem panela.",
                    "Comece por um ensopado simples e compare no AppleSkin. Um prato completo enche mais que a carne pura e ainda pode dar efeito de Nourishment ou Comfort.",
                ],
                [
                    make_item_task("fm_stove", "farmersdelight:stove"),
                    make_item_task("fm_pot", "farmersdelight:cooking_pot"),
                    make_item_task("fm_board", "farmersdelight:cutting_board"),
                ],
                rewards=[make_xp_reward("fm_delight", 80), make_item_reward("fm_delight", "farmersdelight:iron_knife", 1)],
                shape="heart",
            ),
            quest(
                "fm_bees_start", 0, 1.5,
                "Primeira Colmeia Avançada",
                "Productive Bees: captura, favo e centrífuga",
                [
                    "Faça Bee Cages com mel e tábuas: cada receita rende 4. Clique na abelha para capturar e ponha a gaiola cheia na Advanced Beehive. Uma gaiola vazia faz o caminho contrário e retira a abelha.",
                    "Cada espécie procura uma flor ou um bloco próprio, que o JEI mostra. Deixe esse bloco perto da colmeia ou dentro de uma Feeding Slab. O favo vai para a Centrifuge, que separa mel, cera e o recurso.",
                    "Se a base estiver com muitas abelhas voando, use o upgrade de simulação. Elas ficam dentro da colmeia, mas o bloco de flor continua necessário na frente.",
                ],
                [
                    make_item_task("fm_cage", "productivebees:bee_cage"),
                    make_item_task("fm_hive", "productivebees:advanced_oak_beehive"),
                    make_item_task("fm_cent", "productivebees:centrifuge"),
                ],
                rewards=[make_xp_reward("fm_bees_start", 125)],
            ),
            quest(
                "fm_mystical_start", 3.5, 0.0,
                "Altar das Sementes",
                "Mystical Agriculture: um altar e oito pedestais",
                [
                    "Coloque o Infusion Altar no chão. Ele mostra onde vão os 8 pedestais. A semente base fica no centro e os outros ingredientes ficam ao redor, um em cada pedestal.",
                    "Com a receita montada, ative o altar com um pulso de redstone ou com a varinha do mod. Confira no JEI a posição e a essência exigida antes de gastar material caro.",
                    "Plante a primeira semente em terra irrigada e guarde parte da colheita para subir de nível. Um colhedor automático só vale a pena depois que o campo já dá sobra.",
                ],
                [
                    make_item_task("fm_altar", "mysticalagriculture:infusion_altar"),
                    make_item_task("fm_ped", "mysticalagriculture:infusion_pedestal", 8),
                ],
                rewards=[make_xp_reward("fm_mystical_start", 125), make_item_reward("fm_mystical_start", "mysticalagriculture:inferium_essence", 16)],
            ),
            quest(
                "fm_mystical_master", 6.5, 0.0,
                "Essência Suprema",
                "Quando fabricar o cristal que não quebra",
                [
                    "O Infusion Crystal transforma essência em essência do nível seguinte, mas gasta. O Master Infusion Crystal faz o mesmo e tem durabilidade infinita, por isso serve para automatizar a conversão.",
                    "Supremium é a última essência da linha principal. Ela entra em sementes de materiais raros e em equipamentos melhores. Calcule a conta toda antes: cada nível consome várias unidades do anterior.",
                    "Se a produção travar, aumente o campo de Inferium primeiro. É ele que alimenta todos os outros níveis.",
                ],
                [
                    make_item_task("fm_mcrys", "mysticalagriculture:master_infusion_crystal"),
                    make_item_task("fm_sup", "mysticalagriculture:supremium_essence", 4),
                ],
                deps=["fm_mystical_start"],
                rewards=[make_xp_reward("fm_mystical_master", 200)],
                optional=True,
            ),
        ],
    }

    # 4. Arquitetura, Decoração & Megaprojetos
    ch_arch = {
        "filename": "arquitetura_megaprojetos",
        "title": "Arquitetura, Decoração & Megaprojetos",
        "subtitle": "Chipped, FramedBlocks, Macaw's, Construction Sticks e projetos livres",
        "icon": "framedblocks:framed_cube",
        "quests": [
            quest(
                "ar_chipped", 0, -1.5,
                "Mesma Pedra, Outra Cara",
                "Chipped e Rechiseled",
                [
                    "As bancadas do Chipped trocam um bloco comum por variações do mesmo material. A Carpenter's Table cuida das madeiras; há outras para pedra, vidro, lã e luz. Coloque o bloco, escolha a textura e retire.",
                    "O Chisel do Rechiseled faz algo parecido na mão, com uma barra de ferro e um graveto. Compare os dois antes de decidir a paleta da base.",
                    "Misture duas ou três variações por parede. Uma fachada inteira com a textura mais detalhada costuma cansar mais que ajudar.",
                ],
                [make_item_task("ar_carp", "chipped:carpenters_table")],
                rewards=[make_xp_reward("ar_chipped", 60), make_table_reward("ar_chipped", "pacote_decoracao", "choice")],
                shape="heart",
            ),
            quest(
                "ar_framed", 0, 1.5,
                "Forma Primeiro, Textura Depois",
                "FramedBlocks: rampas, painéis e pilares",
                [
                    "Coloque a peça do FramedBlocks e clique nela com um bloco na mão. Ela passa a mostrar a textura desse bloco. Assim você faz telhado, viga ou rampa com quase qualquer material.",
                    "O Framed Hammer tira o revestimento sem quebrar a peça e devolve o bloco. Vale ter um na barra enquanto testa.",
                    "Faça uma amostra pequena antes de cobrir uma parede inteira: a mesma textura muda bastante em curva e em quina.",
                ],
                [
                    make_item_task("ar_fcube", "framedblocks:framed_cube", 8),
                    make_item_task("ar_fham", "framedblocks:framed_hammer"),
                ],
                rewards=[make_xp_reward("ar_framed", 60), make_table_reward("ar_framed", "pacote_decoracao", "random")],
                shape="heart",
            ),
            quest(
                "ar_tools", 3.0, 0.0,
                "Erguer Paredes sem Contar Bloco",
                "Construction Stick e a primeira mobília",
                [
                    "A Construction Stick repete o bloco para o qual você aponta e estende a fileira, o piso ou o muro. Os blocos saem do seu inventário, então leve o suficiente antes de começar.",
                    "A versão de ferro usa uma barra e dois gravetos. As de material melhor alcançam mais blocos por clique.",
                    "Depois das paredes, teste a escala do cômodo com uma cadeira e uma mesa. Uma sala boa por fora pode ficar vazia ou apertada por dentro.",
                ],
                [
                    make_item_task("ar_cstick", "constructionstick:iron_stick"),
                    make_item_task("ar_chair", "mcwfurnitures:oak_chair"),
                ],
                rewards=[make_xp_reward("ar_tools", 80), make_table_reward("ar_tools", "pacote_decoracao", "choice")],
            ),
            quest(
                "ar_megaprojects", 6.0, 0.0,
                "Quadro de Megaprojetos",
                "Escolha uma obra que o grupo vá usar",
                [
                    "Porto e estação: ligue mina, fazenda e doca por trem e navio. Aeroporto: pista, hangar e oficina para dirigíveis. Base no fundo do mar: laboratório, alojamento e doca de submarino.",
                    "Centro espacial: plataforma, refinaria e abrigo pressurizado na Lua. Parque pré-histórico: recintos, laboratório, trilho de visitação e sala de controle.",
                    "Divida a obra em partes que funcionem sozinhas. Termine a primeira, use-a por alguns dias e só então comece a próxima.",
                ],
                [make_checkmark_task("ar_megaprojects", "Escolhi ou comecei um megaprojeto no meu mundo!")],
                deps=["ar_tools"],
                rewards=[make_xp_reward("ar_megaprojects", 200), make_table_reward("ar_megaprojects", "pacote_decoracao", "choice")],
                icon="supplementaries:globe", shape="octagon", optional=True,
            ),
        ],
    }

    # =========================================================================
    # FASE 10 — Natureza, Magia, Decoração e Qualidade de Vida (3 novos capítulos)
    # =========================================================================
    ch_p10_col_cul = {
        "filename": "world_p10_colonias_estacoes_culinaria",
        "title": "Colônias, Estações, Culinária & Fauna",
        "subtitle": "MineColonies, Serene Seasons, Let's Do, Farmer's Delight e manejo animal (opcional)",
        "icon": "minecolonies:blockhuttownhall",
        "quests": [
            quest(
                "p10c_intro", 0, 0,
                "Fundar a Colônia",
                "Acampamento, terreno e prefeitura",
                [
                    "O acampamento de suprimentos leva cinco baús e entrega o material do começo. Use-o antes da prefeitura: ele só pode ser colocado uma vez por pessoa. Há também uma versão de navio, para quem começa na água.",
                    "Procure uma área plana, com espaço para crescer e longe das suas máquinas. A colônia ocupa muitos chunks e o construtor não desvia de trilho nem de cano.",
                    "A prefeitura marca o centro. Quase todos os blocos da colônia usam uma Build Tool na receita, então faça várias: é só uma pedra e dois gravetos.",
                ],
                [
                    make_item_task("p10c_camp", "minecolonies:supplycampdeployer"),
                    make_item_task("p10c_th", "minecolonies:blockhuttownhall"),
                ],
                rewards=[make_xp_reward("p10c_intro", 120), make_table_reward("p10c_intro", "suprimentos_basicos", "choice")],
                shape="gear", optional=True,
            ),
            quest(
                "p10c_domum", 2.2, -1.5,
                "Dois Materiais, uma Peça",
                "Architect's Cutter e Multi-Piston",
                [
                    "O Architect's Cutter junta dois blocos em uma peça só: moldura de um, preenchimento de outro. Serve para parede, telhado, porta e painel, em qualquer base.",
                    "As plantas do MineColonies pedem essas peças. Se o construtor parar por falta de um painel, olhe no pedido quais são os dois materiais e faça a combinação exata.",
                    "O Multi-Piston empurra uma coluna de blocos por uma distância escolhida. É uma forma simples de fazer porta de garagem ou ponte levadiça.",
                ],
                [
                    make_item_task("p10c_cut", "domum_ornamentum:architectscutter"),
                    make_item_task("p10c_mp", "multipiston:multipistonblock"),
                ],
                deps=[],
                rewards=[make_xp_reward("p10c_domum", 80)],
                optional=True,
            ),
            quest(
                "p10c_seasons", 2.2, 1.5,
                "Plantar na Estação Certa",
                "Fora da estação cresce mais devagar",
                [
                    "Cultivo fora da estação cresce mais devagar neste pack. Ele não morre e não quebra, então a fazenda antiga continua viva no inverno.",
                    "Passe o mouse sobre a semente para ver em que estações ela cresce normalmente. Abaixo da altura 64 o cultivo é sempre fértil, o que resolve com uma horta subterrânea bem iluminada.",
                    "O Calendar mostra a estação e o Season Sensor transforma isso em sinal de redstone. Use o sinal para trocar a plantação ou acender um aviso.",
                ],
                [
                    make_item_task("p10c_cal", "sereneseasons:calendar"),
                    make_item_task("p10c_sens", "sereneseasons:season_sensor"),
                ],
                rewards=[make_xp_reward("p10c_seasons", 80)],
                optional=True,
            ),
            quest(
                "p10c_farm_charm", 4.6, -1.5,
                "Secar, Moer e Assar",
                "Farm & Charm: a base das outras cozinhas",
                [
                    "O Silo seca colheitas: cevada, milho e aveia viram ingredientes de cerveja, e carne podre ou farinha de osso viram fertilizante. Nove tábuas rendem dois blocos de silo.",
                    "O Stove assa pães, tortas e bolos. A massa sai da Crafting Bowl com farinha, e o fermento sai da panela com açúcar, água e trigo.",
                    "Bakery, Candlelight e Brewery usam essas peças. Monte este canto antes e as outras três cozinhas ficam simples.",
                ],
                [
                    make_item_task("p10c_pot", "farm_and_charm:silo_wood"),
                    make_item_task("p10c_st", "farm_and_charm:stove"),
                ],
                rewards=[make_xp_reward("p10c_farm_charm", 90)],
                optional=True,
            ),
            quest(
                "p10c_letsdo_trio", 7.0, -1.5,
                "As Três Estações de Trabalho",
                "Padaria, restaurante e cervejaria",
                [
                    "A Baker Station é a bancada de massa e bolo. Leva tijolos, lajes de madeira e farinha. O pão e o bolo terminam no Stove do Farm & Charm.",
                    "A Cooking Pan do restaurante leva quatro barras de cobre e um graveto e faz os pratos rápidos. A cervejaria pede dois caldeirões, um forno, ferro e tábuas.",
                    "Fermento serve para o pão e para a cerveja. A panela do Farm & Charm faz 12 por vez com açúcar, água e trigo: deixe um baú só para ele.",
                ],
                [
                    make_item_task("p10c_bak", "bakery:baker_station"),
                    make_item_task("p10c_pan", "candlelight:cooking_pan"),
                    make_item_task("p10c_brew", "brewery:wooden_brewingstation"),
                ],
                deps=["p10c_farm_charm"],
                rewards=[make_xp_reward("p10c_letsdo_trio", 110)],
                optional=True,
            ),
            quest(
                "p10c_camp_beach", 4.6, 1.5,
                "Uma Noite Fora de Casa",
                "Grelha na trilha, cadeira na areia",
                [
                    "A grelha usa ferro e uma fogueira e prepara carne no meio da viagem. Junte uma barraca de lã e gravetos e você tem uma parada completa.",
                    "Ilumine em volta antes de escurecer. A barraca não impede monstros de nascerem.",
                    "Na praia, duas cadeiras saem de lã, gravetos e tábuas de palmeira. Um bom lugar de descanso também serve de ponto de encontro do grupo.",
                ],
                [
                    make_item_task("p10c_grill", "camping:grill"),
                    make_item_task("p10c_chair", "beachparty:beach_chair"),
                ],
                rewards=[make_xp_reward("p10c_camp_beach", 70)],
                optional=True,
            ),
            quest(
                "p10c_fd_addons", 7.0, 1.5,
                "Cozinhar Longe de Casa",
                "Nether, End e oceano na panela",
                [
                    "O Blazier é um fogão do Nether feito com oito varas de blaze e um tijolo do Nether. Algumas receitas ligam para a força do fogo: ele avisa quando está fraco ou forte demais.",
                    "No End, triture fruta do coro e junte com dois trigos. Cada receita rende oito biscoitos, uma comida leve para levar entre as ilhas.",
                    "No mar, a sopa de guardião sai em uma panela grande e é servida em tigelas. Leve algumas prontas para o monumento.",
                ],
                [
                    make_item_task("p10c_mnd", "mynethersdelight:blazier"),
                    make_item_task("p10c_ed", "ends_delight:chorus_cookie"),
                    make_item_task("p10c_od", "oceansdelight:bowl_of_guardian_soup"),
                ],
                rewards=[make_xp_reward("p10c_fd_addons", 100)],
                optional=True,
            ),
            quest(
                "p10c_fauna", 9.4, -1.5,
                "Coisas Achadas na Praia",
                "Coco, pérola e quem mora por perto",
                [
                    "O Coconut Slice vem do coco das praias quentes do Ecologics. A pérola do Critters & Companions vem do marisco no fundo do mar.",
                    "Nenhum dos dois é caro, mas ambos mostram que vale parar no litoral em vez de só passar de barco. Olhe também nas pedras, na areia e na água rasa.",
                    "Antes de levar um bicho para casa, procure no JEI o que ele come. Vários só aceitam uma comida específica.",
                ],
                [
                    make_item_task("p10c_coco", "ecologics:coconut_slice"),
                    make_item_task("p10c_pearl", "crittersandcompanions:pearl"),
                ],
                rewards=[make_xp_reward("p10c_fauna", 90)],
                optional=True,
            ),
            quest(
                "p10c_trough", 9.4, 1.5,
                "Cocho, Coleira e Escritura",
                "Rebanho alimentado e pet com nome",
                [
                    "O cocho leva cinco lajes de madeira. Abasteça com a comida da espécie e os animais por perto comem e se reproduzem sozinhos. Limite o espaço para o rebanho não crescer sem controle.",
                    "A Collar Tag usa corrente e cobre e recebe encantamentos para pets: imunidade a fogo, mais vida ou acompanhar você até em outra dimensão.",
                    "A Deed of Ownership passa um animal para outro jogador. Um aldeão que adota uma cama de pet vira Animal Tamer e, no segundo nível, vende a escritura por 3 esmeraldas.",
                ],
                [
                    make_item_task("p10c_tr", "animal_feeding_trough:feeding_trough"),
                    make_item_task("p10c_tag", "redomesticate:collar_tag"),
                    make_item_task("p10c_deed", "redomesticate:deed_of_ownership"),
                ],
                rewards=[make_xp_reward("p10c_trough", 90)],
                optional=True,
            ),
            quest(
                "p10c_yungs_extra", 11.6, 0.0,
                "Marcos do Caminho",
                "Pontes e construções que já existem",
                [
                    "O mundo já nasce com pontes sobre rios e com poços, obeliscos e pequenas ruínas em deserto e pântano. São bons pontos de referência no mapa.",
                    "Quando achar uma ponte bem colocada, ligue sua estrada nela em vez de construir outra. Reforce a iluminação e deixe uma placa.",
                    "Marque aqui quando um desses lugares passar a fazer parte da sua rota.",
                ],
                [make_checkmark_task("p10c_yungs_extra", "Usei uma ponte ou ruína do mundo como marco da minha rota.")],
                rewards=[make_xp_reward("p10c_yungs_extra", 60)],
                icon="minecraft:oak_planks", optional=True,
            ),
        ],
    }

    ch_p10_magic_dims = {
        "filename": "magic_p10_magia_dimensoes",
        "title": "Magia avançada e novas dimensões",
        "subtitle": "O segundo passo de cada escola e três dimensões opcionais",
        "icon": "botania:terra_plate",
        "quests": [
            quest(
                "p10m_ars_addons", 0, -1.5,
                "Ars com AE2 e varinha avançada",
                "Complementos que poupam caminhada",
                [
                    "O Source Acceptor, do Ars Énergistique, liga a Source à rede do AE2. Células próprias guardam o que sobra.",
                    "A receita do ME Source Jar aceita um jarro comum e uma ME Interface. Ele se comporta como jarro, mas usa o estoque da rede.",
                    "A Advanced Dominion Wand, do Ars Additions, facilita ligar muitos pontos em sequência.",
                ],
                [
                    make_item_task("p10m_wheel", "arseng:source_storage_cell_1k"),
                    make_item_task("p10m_mejar", "arseng:source_acceptor"),
                    make_item_task("p10m_wand", "ars_additions:advanced_dominion_wand"),
                ],
                rewards=[make_xp_reward("p10m_ars_addons", 140)],
                shape="gear", optional=True, deps=["mg_ars_app"],
            ),
            quest(
                "p10m_ars_elem", 2.5, -1.5,
                "Ars Elemental",
                "Quatro elementos, quatro especialidades",
                [
                    "O complemento cria focos, roupas e torretas de Fogo, Água, Ar e Terra. Cada foco fortalece a escola dele.",
                    "O Spell Horn lança o feitiço gravado em todos ao redor quando você sopra. O Advanced Spell Prism redireciona feitiços e aceita lentes.",
                    "A Mark of Mastery, que abre os focos maiores, pertence à Era IV.",
                ],
                [
                    make_item_task("p10m_horn", "ars_elemental:spell_horn"),
                    make_item_task("p10m_abyss", "ars_elemental:advanced_prism"),
                ],
                deps=["mg_ars_app"],
                rewards=[make_xp_reward("p10m_ars_elem", 150)],
                optional=True,
            ),
            quest(
                "p10m_botania", 0, 1.5,
                "Botania: gerar e levar mana",
                "Endoflame, spreader e varinha",
                [
                    "A Endoflame queima combustível que cai no chão perto dela e produz mana. Carvão jogado aos poucos rende melhor que uma pilha de uma vez.",
                    "O Mana Spreader recebe a mana da flor e dispara para a piscina. Ligue os dois com a Wand of the Forest.",
                    "Se a piscina não enche, confira a mira do spreader e se há algum bloco no caminho do disparo.",
                ],
                [
                    make_item_task("p10m_lex", "botania:mana_spreader"),
                    make_item_task("p10m_daisy", "botania:endoflame"),
                    make_item_task("p10m_pool", "botania:twig_wand"),
                ],
                rewards=[make_xp_reward("p10m_botania", 130)],
                shape="diamond", optional=True, deps=["p11mb_01"],
            ),
            quest(
                "p10m_botania_terra", 2.5, 1.5,
                "Botania: Manasteel",
                "Ferro que passou pela piscina",
                [
                    "Jogue ferro em uma piscina com mana e ele vira Manasteel. É a base de ferramentas que se consertam com mana, anéis e máquinas.",
                    "Oito lingotes cobrem um conjunto básico de ferramentas. Um Mana Tablet na mochila mantém todas inteiras.",
                    "Guarde parte do estoque: a Terra Plate e o Terrasteel pedem mais.",
                ],
                [make_item_task("p10m_tp", "botania:manasteel_ingot", 8)],
                deps=["p10m_botania"],
                rewards=[make_xp_reward("p10m_botania_terra", 160)],
                optional=True,
            ),
            quest(
                "p10m_naturesaura", 5.0, -1.5,
                "Nature's Aura: Ritual da Floresta",
                "Suportes, folhas e pedra infundida",
                [
                    "O ritual acontece em volta de uma muda. Desenhe com Gold Powder, ponha os ingredientes nos Wooden Stands e faça a árvore crescer: ela consome tudo e entrega o item.",
                    "Infused Stone sai do Natural Altar e gasta metade da aura do ferro infundido.",
                    "Faça o ritual longe da casa. A árvore cresce de verdade antes de sumir.",
                ],
                [
                    make_item_task("p10m_gf", "naturesaura:gold_leaf", 4),
                    make_item_task("p10m_altar", "naturesaura:wood_stand", 4),
                    make_item_task("p10m_ii", "naturesaura:infused_stone", 4),
                ],
                rewards=[make_xp_reward("p10m_naturesaura", 120)],
                optional=True, deps=["p11mb_04"],
            ),
            quest(
                "p10m_reliquary", 5.0, 1.5,
                "Reliquary: Void Tear e pilão",
                "Uma lágrima que guarda baús",
                [
                    "A Void Tear guarda grande quantidade de um único item, e várias relíquias usam uma vazia na receita.",
                    "O Apothecary Mortar mói ingredientes em essência. A essência vira poção no caldeirão do boticário, com efeitos combinados.",
                    "Os materiais vêm de monstros: Nebulous Heart de Enderman e Catalyzing Gland de creeper ou ghast.",
                ],
                [
                    make_item_task("p10m_hero", "reliquary:void_tear"),
                    make_item_task("p10m_staff", "reliquary:apothecary_mortar"),
                ],
                rewards=[make_xp_reward("p10m_reliquary", 130)],
                optional=True, deps=["p11mb_00"],
            ),
            quest(
                "p10m_iaf", 7.5, -1.5,
                "Ice and Fire: o bestiário",
                "Estude antes de cutucar",
                [
                    "Três manuscritos formam o Bestiary. Eles aparecem em baús de masmorra.",
                    "O Tide Trident usa presas e escamas de serpente marinha, um diamante e osso de dragão. Vá ao mar com barco reserva e poção de respiração.",
                    "Neste pack as criaturas não quebram blocos, e as grandes só surgem longe do ponto inicial do mundo.",
                ],
                [
                    make_item_task("p10m_best", "iceandfire:bestiary"),
                    make_item_task("p10m_tri", "iceandfire:tide_trident"),
                ],
                rewards=[make_xp_reward("p10m_iaf", 160)],
                shape="diamond", optional=True,
            ),
            quest(
                "p10m_bumble", 7.5, 1.5,
                "The Bumblezone",
                "Entre pela colmeia",
                [
                    "Arremesse uma Ender Pearl em uma colmeia ou ninho de abelhas para entrar.",
                    "A Honey Compass leva uma bússola, mel, cristais de mel e pólen, tudo colhido lá dentro. Ela aponta estruturas da dimensão.",
                    "Não pegue mel perto das abelhas sem preparo: a colmeia inteira reage. Para sair, suba ou desça até o limite do mundo.",
                ],
                [make_item_task("p10m_hc", "the_bumblezone:honey_compass")],
                rewards=[make_xp_reward("p10m_bumble", 140)],
                optional=True,
            ),
            quest(
                "p10m_undergarden", 10.0, -1.5,
                "The Undergarden",
                "Um jardim que não vê sol",
                [
                    "O Catalyst leva cobre, pedra e uma Ender Pearl. Use-o em uma moldura de Stone Bricks no formato do portal do Nether.",
                    "Cloggrum é o primeiro metal útil dali. A armadura protege bem e é barata.",
                    "Os Rotspawn passam a infecção uthérica. Trate cedo, porque ela piora com o tempo. O Forgotten Ingot pertence à Era V.",
                ],
                [
                    make_item_task("p10m_cat", "undergarden:catalyst"),
                    make_item_task("p10m_clog", "undergarden:cloggrum_ingot", 4),
                ],
                rewards=[make_xp_reward("p10m_undergarden", 150)],
                optional=True,
            ),
            quest(
                "p10m_deep_aether", 10.0, 1.5,
                "Deep Aether",
                "Mais andares no céu",
                [
                    "O complemento traz florestas de Skyroot diferentes, nuvens e novos minérios para o Aether. Skyjade se funde na fornalha.",
                    "Ferramentas de Skyjade usam gravetos de Skyroot, como as outras do Aether.",
                    "O Aercloud Necklace é achado, não fabricado. O Stratus Ingot pertence à Era V.",
                ],
                [
                    make_item_task("p10m_sky", "deep_aether:skyjade", 4),
                    make_item_task("p10m_neck", "deep_aether:aercloud_necklace"),
                ],
                rewards=[make_xp_reward("p10m_deep_aether", 140)],
                optional=True, deps=["bs_aether"],
            ),
        ],
    }

    ch_p10_deco_qol = {
        "filename": "world_p10_decoracao_qol_voz",
        "title": "Decoração, Parques, Economia, Fotografia & QoL",
        "subtitle": "Parques Originais, MrCrayfish Refurbished, Iluminação, Lightman's, Exposure e Voz",
        "icon": "refurbished_furniture:computer",
        "quests": [
            quest(
                "p10d_hammond", 0, -1.5,
                "Placa na Porta, Cerca no Fundo",
                "Sinalização para recinto, loja ou oficina",
                [
                    "Três barras de ouro rendem três Gold Plaques. Escreva o nome do lugar, o que há dentro e o risco. Um visitante precisa entender isso antes de abrir o portão.",
                    "O Bar Panel é uma grade que deita ou fica em pé: duas Iron Bars rendem dois. Serve de janela de observação, ralo e fechamento de corredor.",
                    "Em recinto de dinossauro ele é só a parte visível. Atrás dele, use a contenção indicada para a espécie.",
                ],
                [
                    make_item_task("p10d_sign", "suppsquared:gold_plaque"),
                    make_item_task("p10d_bar", "decorative_blocks:bar_panel"),
                ],
                rewards=[make_xp_reward("p10d_hammond", 70), make_table_reward("p10d_hammond", "pacote_decoracao", "choice")],
                optional=True,
            ),
            quest(
                "p10d_refurbished", 0, 1.5,
                "Casa com Tomada",
                "Gerador, geladeira e chave de ligação",
                [
                    "Geladeira, computador e luz deste mod usam uma rede elétrica própria. Ela não troca energia com Mekanism ou Create: precisa do Electricity Generator, feito com ferro, redstone e um alto-forno.",
                    "Ligue o gerador aos móveis com a Wrench do mod. Se aparecer aviso de falta de energia, confira a distância e se o gerador tem combustível.",
                    "Os móveis são montados no Workbench do mod. A Dark Fridge também pode sair de uma geladeira clara com corante preto.",
                ],
                [
                    make_item_task("p10d_pc", "refurbished_furniture:light_electricity_generator"),
                    make_item_task("p10d_fr", "refurbished_furniture:dark_fridge"),
                ],
                rewards=[make_xp_reward("p10d_refurbished", 80), make_table_reward("p10d_refurbished", "pacote_decoracao", "random")],
                optional=True,
            ),
            quest(
                "p10d_lights", 2.5, -1.5,
                "Luz para Cada Lugar",
                "Quatro fontes, quatro usos",
                [
                    "O Illuminant Panel é fino e combina com teto de fábrica. A Fire Pit ilumina praça e entrada, e precisa só de tijolos de pedra e carvão.",
                    "O lustre junta quatro tochas numa peça só e vai bem em salão. A Copper Lantern usa cobre e pó de blaze e serve para poste e varanda.",
                    "Primeiro garanta luz suficiente para não nascer monstro. Depois troque as tochas pelas peças que combinam com o prédio.",
                ],
                [
                    make_item_task("p10d_sl", "simplylight:illuminant_panel"),
                    make_item_task("p10d_al", "additional_lights:fire_pit_l_stone_bricks"),
                    make_item_task("p10d_ch", "decorative_blocks:chandelier"),
                    make_item_task("p10d_pl", "suppsquared:copper_lantern"),
                ],
                rewards=[make_xp_reward("p10d_lights", 80)],
                optional=True,
            ),
            quest(
                "p10d_economy", 2.5, 1.5,
                "Abrir uma Loja",
                "Lightman's Currency: caixa e vitrine",
                [
                    "O ATM troca moedas por outras de valor maior ou menor, guarda saldo em conta e transfere para outro jogador ou equipe.",
                    "A Vending Machine expõe o produto e recebe o pagamento mesmo com o dono fora. Abasteça, defina o preço e teste com outra pessoa antes de anunciar.",
                    "As moedas não têm valor no ProjectE. Combine preços pelo trabalho que o item dá, não pelo que ele seria em EMC.",
                ],
                [
                    make_item_task("p10d_atm", "lightmanscurrency:atm"),
                    make_item_task("p10d_vm", "lightmanscurrency:vending_machine"),
                ],
                rewards=[make_xp_reward("p10d_economy", 80)],
                optional=True,
            ),
            quest(
                "p10d_exposure", 5.0, -1.5,
                "Revelar uma Fotografia",
                "Exposure: câmera, filme e laboratório",
                [
                    "Coloque filme na câmera e ajuste zoom e tempo de exposição. Lugar escuro pede mais tempo; se a foto sair branca, diminua.",
                    "O filme preto e branco é revelado com uma garrafa de água. O colorido pede poções. Depois, a Lightroom imprime cada quadro em papel com corante.",
                    "O álbum leva livro com pena e membrana de phantom. Guarde nele o antes e o depois de uma obra: ninguém lembra de como era o terreno.",
                ],
                [
                    make_item_task("p10d_cam", "exposure:camera"),
                    make_item_task("p10d_alb", "exposure:album"),
                ],
                rewards=[make_xp_reward("p10d_exposure", 70)],
                optional=True,
            ),
            quest(
                "p10d_voice", 5.0, 1.5,
                "Falar com Quem Está Perto",
                "Simple Voice Chat: use só se quiser",
                [
                    "Aperte V para abrir o menu de voz. Teste o microfone, escolha entre falar sempre ou apertar uma tecla e ajuste o volume de cada pessoa. A voz fica mais baixa com a distância.",
                    "Para conversar de longe, crie um grupo. Ele pode ter senha e funciona em qualquer distância.",
                    "O pack deixa a gravação desligada e não obriga ninguém a usar voz. Quem hospeda servidor precisa liberar a porta UDP 24454; sem ela o jogo conecta, mas a voz não.",
                ],
                [make_checkmark_task("p10d_voice", "Testei meu microfone ou decidi jogar sem voz.")],
                rewards=[make_xp_reward("p10d_voice", 50)],
                icon="minecraft:note_block", optional=True,
            ),
            quest(
                "p10d_qol_inv", 7.5, -1.5,
                "Menos Tempo no Baú",
                "Atalhos de inventário e consultas no JEI",
                [
                    "O Inventory Profiles Next organiza baú e mochila com um botão. O Crafting Tweaks gira, divide e limpa a grade de fabricação. Veja as teclas em Controles e troque as que baterem com outro mod.",
                    "No JEI, abas extras mostram em que altura nasce cada minério, o que cada criatura solta, o que um aldeão troca e com que comida um animal se reproduz.",
                    "Passe o mouse sobre uma Shulker Box para ver o conteúdo sem colocá-la no chão.",
                ],
                [make_checkmark_task("p10d_qol_inv", "Usei um atalho de organização e consultei uma dessas abas do JEI.")],
                rewards=[make_xp_reward("p10d_qol_inv", 60)],
                icon="minecraft:chest", optional=True,
            ),
            quest(
                "p10d_ftb_admin", 7.5, 1.5,
                "Um Filtro no Lugar de Dez",
                "Filtro inteligente e cópias do mundo",
                [
                    "O Smart Filter guarda uma regra, não um item só. Ele aceita grupo de itens, mod de origem e combinações como ‘isto, mas não aquilo’. Leva gravetos, linha e papel.",
                    "Coloque-o no filtro do cano ou da máquina que aceitar o FTB Filter System. Teste com poucos itens antes de ligar na linha principal.",
                    "O mundo tem cópia automática a cada 2 horas, com até 3 arquivos guardados. Ainda assim, faça uma cópia sua antes de uma obra grande ou de atualizar mods.",
                ],
                [make_item_task("p10d_flt", "ftbfiltersystem:smart_filter")],
                rewards=[make_xp_reward("p10d_ftb_admin", 60)],
                icon="ftbfiltersystem:smart_filter", optional=True,
            ),
        ],
    }

    return [ch_magic, ch_genesis, ch_farm, ch_arch, ch_p10_col_cul, ch_p10_magic_dims, ch_p10_deco_qol]
