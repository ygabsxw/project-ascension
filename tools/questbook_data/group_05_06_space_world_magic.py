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
                "Infraestrutura de Lançamento (100% Terrestre)",
                "NASA Workbench, Launch Pad, Fuel Refinery e Oxygen Loader",
                [
                    "Objetivo: montar o complexo de lançamento na Terra com NASA Workbench (ad_astra:nasa_workbench), Launch Pad (ad_astra:launch_pad), Fuel Refinery (ad_astra:fuel_refinery) e Oxygen Loader (ad_astra:oxygen_loader).",
                    "Como produzir combustível: bombeie Petróleo (encontrado em poços no oceano/terra ou via refinaria) na Fuel Refinery alimentada por FE para gerar Fuel.",
                    "Como produzir oxigênio: bombeie Água no Oxygen Loader alimentado por FE — coloque seu Space Suit (ou tanques de oxigênio) no slot direito para encher até 100%!"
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
                "Traje Espacial & Checklist de Sobrevivência",
                "Nunca decole sem oxigênio cheio, combustível de volta e Launch Pad reserva!",
                [
                    "Objetivo: fabricar o Space Suit (ad_astra:space_suit) e Space Helmet (ad_astra:space_helmet) completos e carregá-los no Oxygen Loader.",
                    "CHECKLIST OBRIGATÓRIO ANTES DE DECOLAR:",
                    "1. Traje espacial completo equipado e tanque de oxigênio em 100% (leve baldes/tanques extras!).",
                    "2. Leve 3+ baldes de Fuel extras no inventário do foguete (Shift + clique direito no foguete) para abastecer a volta!",
                    "3. Leve 1 Launch Pad extra para recolocar o foguete na Lua — e uma Waystone caso queira linkar sua base lunar!",
                    "4. Na descida da cápsula (Lander), SEGURE ESPAÇO para frear antes de tocar o solo ou a cápsula explode!"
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
                "Foguete Tier 1 · Rumo à Lua",
                "Monte na NASA Workbench e abasteça 3 baldes de Fuel",
                [
                    "Objetivo: fabricar o Tier 1 Rocket (ad_astra:tier_1_rocket) na NASA Workbench.",
                    "Passos de lançamento: posicione o Launch Pad a céu aberto, coloque o foguete sobre ele, abra com Shift + clique direito para colocar 3 baldes de Fuel (e seu equipamento de retorno), embarque e segure ESPAÇO para iniciar a contagem regressiva!",
                    "Dica: o computador portátil TI-69 (ad_astra:ti_69) exibe gravidade, oxigênio e temperatura do planeta onde você estiver."
                ],
                [make_item_task("sp_r1", "ad_astra:tier_1_rocket")],
                deps=["sp_infra"],
                rewards=[make_xp_reward("sp_rocket1", 200)],
                shape="diamond", size=1.15,
            ),
            quest(
                "sp_moon", 5.5, 0.0,
                "Pousando na Lua · Desh, Vilas e Amostra Lunar",
                "Primeira expedição extraterrestre (Era VII)",
                [
                    "Objetivo: aterrissar na Lua (ad_astra:moon), minerar Desh Ingot (ad_astra:desh_ingot) e coletar sua Amostra Lunar (ascension:lunar_sample).",
                    "Exploração recompensada: vilas lunares (ad_astra:lunarian_village) e dungeons lunares contêm loot especial integrado (Amostra Lunar e Ancient Telemetry Chip)!",
                    "Automação pós-descoberta: ao trazer a Amostra Lunar à base, a receita 'automate_desh_from_sample' no JEI sintetiza 4x Desh com aço e ouro sem consumir a amostra."
                ],
                [
                    make_dimension_task("sp_moon_dim", "ad_astra:moon", "Pisar na Lua (ad_astra:moon)"),
                    make_item_task("sp_desh", "ad_astra:desh_ingot", 4),
                ],
                deps=["sp_suit", "sp_rocket1"],
                rewards=[make_xp_reward("sp_moon", 250), make_table_reward("sp_moon", "kit_exploracao", "choice")],
                shape="diamond", size=1.2,
            ),
            quest(
                "sp_base_oxy", 8.0, -1.5,
                "Base Lunar Pressurizada & Rover",
                "Respire sem capacete dentro de domos selados",
                [
                    "Objetivo: fabricar o Oxygen Distributor (ad_astra:oxygen_distributor) e, opcionalmente, o Tier 1 Rover (ad_astra:tier_1_rover).",
                    "Como funciona: construa uma sala totalmente fechada (sem buracos ou escadas abertas), use Airlocks nas portas, alimente o Oxygen Distributor com FE + Água e clique em 'Show Oxygen' na GUI para confirmar se a sala está 100% selada!"
                ],
                [make_item_task("sp_dist", "ad_astra:oxygen_distributor")],
                deps=["sp_moon"],
                rewards=[make_xp_reward("sp_base_oxy", 175)],
                optional=True,
            ),
            quest(
                "sp_mars", 8.0, 1.5,
                "Foguete Tier 2 · Marte e Ostrum",
                "Conquiste o Planeta Vermelho e o Templo de Marte",
                [
                    "Objetivo: fabricar o Tier 2 Rocket (ad_astra:tier_2_rocket) com Desh, viajar a Marte (ad_astra:mars) e minerar Ostrum Ingot (ad_astra:ostrum_ingot).",
                    "Dica: baús do Templo de Marte (ad_astra:mars_temple) oferecem alta chance de Amostra Marciana (ascension:martian_sample), que libera a automação de Ostrum na base e serve como Rota B do Farol Orbital!"
                ],
                [
                    make_dimension_task("sp_mars_dim", "ad_astra:mars", "Pisar em Marte (ad_astra:mars)"),
                    make_item_task("sp_ostrum", "ad_astra:ostrum_ingot", 4),
                ],
                deps=["sp_moon"],
                rewards=[make_xp_reward("sp_mars", 300)],
                shape="diamond",
            ),
            quest(
                "sp_venus_glacio", 11.0, 0.0,
                "Vênus, Mercúrio e Glacio · Calorite & Traje de Netherite",
                "Prepare-se para temperaturas extremas e o salto para Tiers 5–10",
                [
                    "Objetivo: fabricar Netherite Space Suit (ad_astra:netherite_space_suit) para resistir ao calor extremo de Vênus/Mercúrio, viajar com o Tier 3 Rocket e coletar Calorite Ingot (ad_astra:calorite_ingot).",
                    "Próximo passo: o Tier 4 Rocket leva a Glacio (planeta gelado com oxigênio natural!) e abre caminho para o Sistema Solar Exterior no capítulo 'Ad Astra: Planets'."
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
                "Estruturas Ascension: Sonda Lunar & Posto Marciano",
                "Explore as instalações originais do modpack na Lua e em Marte",
                [
                    "Objetivo (opcional): localizar a Sonda Lunar Caída (ascension:lunar_crashed_probe) na Lua ou o Posto Colonial Marciano (ascension:mars_colony_outpost) em Marte usando a Explorer's Compass.",
                    "Por quê ir: abrigam baús (compatíveis com Lootr) com suprimentos, Desh/Ostrum, Amostras Espaciais e Chips de Telemetria Antigos!"
                ],
                [make_structure_task("sp_lprobe", "ascension:lunar_crashed_probe", "Encontrar a Sonda Lunar Caída (ascension:lunar_crashed_probe)")],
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
                "Além do Cinturão de Asteroides (Tiers 5–10)",
                "Mais de 20 novos mundos e luas — exploração sem obrigação de visitar todos",
                [
                    "Objetivo: conhecer a expansão Ad Astra: Planets instalada no modpack (65 dimensões totais!).",
                    "Filosofia do Project Ascension: você NÃO é obrigado a farmar cada lua para avançar a Era principal. O Sistema Solar Exterior oferece destinos grandiosos, ruínas alienígenas (107 estruturas), metais exóticos e desafios opcionais de engenharia espacial.",
                    "Nota: o Jet Suit (ad_astra:jet_suit) e o Cryo Fuel facilitam muito a exploração de luas com baixa gravidade e frio extremo."
                ],
                [make_checkmark_task("pl_intro", "Entendi a progressão do Sistema Solar Exterior")],
                rewards=[make_xp_reward("pl_intro", 100)],
                icon="ad_astra:jet_suit", shape="octagon",
            ),
            quest(
                "pl_t5_jupiter", 2.5, 0,
                "Tier 5 · Sistema de Júpiter (Europa, Calisto, Io, Ganímedes)",
                "Primeiros passos além de Marte e Glacio (Era VIII)",
                [
                    "Objetivo: fabricar o Tier 5 Rocket (adastraplanets:tier_5_rocket) — desbloqueado na Era VIII — e visitar uma lua de Júpiter como Calisto (adastraplanets:callisto) ou Europa (adastraplanets:europa).",
                    "Exploração: Calisto abriga ruínas alienígenas e acampamentos abandonados (adastraplanets:callisto/alien_ruin) integrados ao loot de Ancient Telemetry Chip!"
                ],
                [
                    make_item_task("pl_r5", "adastraplanets:tier_5_rocket"),
                    make_dimension_task("pl_cal", "adastraplanets:callisto", "Visitar Calisto (adastraplanets:callisto)"),
                ],
                deps=["pl_intro"],
                rewards=[make_xp_reward("pl_t5_jupiter", 350)],
                shape="diamond",
            ),
            quest(
                "pl_t6_saturn", 5.0, -1.5,
                "Tier 6 · Sistema de Saturno (Titã, Encélado, Reia)",
                "Mares de hidrocarbonetos e luas geladas",
                [
                    "Objetivo: fabricar o Tier 6 Rocket (adastraplanets:tier_6_rocket) e explorar Titã (adastraplanets:titan) ou Encélado (adastraplanets:enceladus).",
                    "Dica: pesquise '@adastraplanets' no JEI para ver os metais exclusivos de cada tier (como Abyssium, Helionite e Aurorium — todos com EMC = 0 para preservar a descoberta)."
                ],
                [make_item_task("pl_r6", "adastraplanets:tier_6_rocket")],
                deps=["pl_t5_jupiter"],
                rewards=[make_xp_reward("pl_t6_saturn", 400)],
                optional=True,
            ),
            quest(
                "pl_t7_uranus", 5.0, 1.5,
                "Tier 7 · Sistema de Urano (Titânia, Oberon, Miranda)",
                "Gigante de gelo na fronteira média",
                [
                    "Objetivo: fabricar o Tier 7 Rocket (adastraplanets:tier_7_rocket) e explorar as luas de Urano.",
                    "Dica de logística: use Ender Chests, Powah Ender Cells ou AE2 Quantum Link Chamber para conectar postos avançados interplanetários diretamente à sua base principal na Terra!"
                ],
                [make_item_task("pl_r7", "adastraplanets:tier_7_rocket")],
                deps=["pl_t5_jupiter"],
                rewards=[make_xp_reward("pl_t7_uranus", 450)],
                optional=True,
            ),
            quest(
                "pl_t8_t10", 8.0, 0.0,
                "Tiers 8–10 · Netuno, Tritão, Plutão e Éris (Era IX)",
                "A fronteira mais distante do Sistema Solar",
                [
                    "Objetivo: desbloquear na Era IX os foguetes finais — Tier 8 (Netuno/Tritão), Tier 9 (Plutão/Caronte) e Tier 10 (adastraplanets:tier_10_rocket → Éris e Disnomia).",
                    "Conquista de explorador: estabelecer uma estação permanente em Éris (adastraplanets:eris) com energia, oxigênio e ligação logística à Terra."
                ],
                [
                    make_item_task("pl_r10", "adastraplanets:tier_10_rocket"),
                    make_dimension_task("pl_eris", "adastraplanets:eris", "Alcançar Éris (adastraplanets:eris)"),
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
                "Pesca Avançada (Aquaculture 2 & Hybrid Aquatic)",
                "Varas personalizadas, caixa de iscas e fauna marinha viva",
                [
                    "Objetivo: fabricar uma Iron Fishing Rod (aquaculture:iron_fishing_rod) e uma Tackle Box (aquaculture:tackle_box).",
                    "Por quê: o Aquaculture 2 permite equipar anzóis, iscas e linhas especiais na Tackle Box, além de pescar tesouros contendo Neptunium (aquaculture:neptunium_ingot). Já o Hybrid Aquatic e o Upgrade Aquatic povoam recifes e fossas com tubarões, raias, pérolas e criaturas abissais!"
                ],
                [
                    make_item_task("oc_rod", "aquaculture:iron_fishing_rod"),
                    make_item_task("oc_tbox", "aquaculture:tackle_box"),
                ],
                rewards=[make_xp_reward("oc_fishing", 75), make_item_reward("oc_fishing", "hybrid_aquatic:pearl", 2)],
            ),
            quest(
                "oc_diving", 2.5, -1.5,
                "Equipamento de Mergulho e Redes Marinhas",
                "Explore naufrágios e vilas submersas com visibilidade",
                [
                    "Objetivo: fabricar o Diving Helmet (hybrid_aquatic:diving_helmet) ou equipamento de mergulho do Create Deep Seas.",
                    "Dica: oceanos agora são muito mais profundos por causa do Deeper Oceans — traga poções de visão noturna, portas/condutores ou um submarino do capítulo 'Deep Seas & High Seas'!"
                ],
                [make_item_task("oc_dhelm", "hybrid_aquatic:diving_helmet")],
                deps=["oc_fishing"],
                rewards=[make_xp_reward("oc_diving", 100)],
            ),
            quest(
                "oc_structures", 2.5, 1.5,
                "Frotas, Monumentos e Vilas Submersas",
                "Seven Seas, YUNG's Better Ocean Monuments e Underwater Village",
                [
                    "Objetivo: localizar e explorar um Monumento Oceânico aprimorado (betteroceanmonuments:ocean_monument) ou um navio da frota Seven Seas (dungeons_arise_seven_seas:corsair_corvette).",
                    "Dica: use a Explorer's Compass para encontrar essas estruturas sem navegar horas ao acaso! Seus baús possuem o loot modifier aditivo 'ascension:ocean_exploration_loot' com chance de dropar Catalisador Abissal e Ancient Telemetry Chip."
                ],
                [make_structure_task("oc_mon", "betteroceanmonuments:ocean_monument", "Encontrar um Monumento Oceânico (YUNG's)")],
                deps=["oc_fishing"],
                rewards=[make_xp_reward("oc_structures", 175), make_table_reward("oc_structures", "kit_exploracao", "random")],
                shape="diamond", optional=True,
            ),
            quest(
                "oc_abyssal", 5.5, 0.0,
                "Catalisador Abissal & Liga de Pressão",
                "Conquiste via loot oceânico OU pela rota craftável garantida",
                [
                    "Objetivo: obter um Catalisador Abissal (ascension:abyssal_catalyst) e transformá-lo em Liga de Pressão (ascension:pressure_alloy).",
                    "Zero dependência de sorte pura: você pode encontrar o Catalisador Abissal em tesouros oceânicos (Monumentos, Seven Seas, Underwater Village ou Estação de Pesquisa Abissal ascension:abyssal_research_station) OU fabricá-lo diretamente com Oxygene Diffuser (Deep Seas) + Heart of the Sea + Nautilus Shell + Prismarine Crystals!",
                    "Importância: a Liga de Pressão conecta a engenharia oceânica ao marco final da Era X (ascension:ascension_core)."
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
                "Estação de Pesquisa Abissal (Ascension)",
                "Câmara submarina seca no fundo do oceano",
                [
                    "Objetivo (opcional): localizar uma Estação de Pesquisa Abissal (ascension:abyssal_research_station) ou Plataforma Oceânica (ascension:ocean_platform) com a Explorer's Compass.",
                    "Por quê ir: oferece um abrigo pressurizado seco no fundo do mar e baú com alta chance de Catalisador Abissal!"
                ],
                [make_structure_task("oc_ab_st", "ascension:abyssal_research_station", "Encontrar a Estação de Pesquisa Abissal")],
                deps=["oc_diving"],
                rewards=[make_xp_reward("oc_asc_station", 175), make_table_reward("oc_asc_station", "kit_exploracao", "random")],
                icon="minecraft:sea_lantern", shape="diamond", optional=True,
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
                "Regions Unexplored & Nullscape",
                "78 novos biomas no Overworld e um The End épico",
                [
                    "Objetivo: usar a Nature's Compass (naturescompass:naturescompass) para explorar biomas do Regions Unexplored e, quando estiver pronto, visitar o The End transformado pelo Nullscape.",
                    "Dica: o Overworld mantém geração natural limpa (sem ser coberto por prédios do Lost Cities), preservando montanhas, florestas de bordo, pântanos e oceanos profundos."
                ],
                [make_item_task("wd_nc", "naturescompass:naturescompass")],
                rewards=[make_xp_reward("wd_biomes", 60)],
            ),
            quest(
                "wd_lostcities", 2.5, -1.5,
                "The Lost Cities · Como Entrar na Dimensão Urbana",
                "Metrópoles abandonadas em dimensão dedicada sem poluir o Overworld",
                [
                    "Objetivo: viajar até a dimensão The Lost Cities (lostcities:lostcity).",
                    "COMO ABRIR O PORTAL (regra oficial do mod):",
                    "1. Coloque 2 blocos de Diamante (minecraft:diamond_block) lado a lado no chão.",
                    "2. Coloque uma Cama em cima dos 2 blocos de Diamante.",
                    "3. Posicione 6 crânios de esqueleto (Skeleton Skull) ao redor da cama (nos 6 blocos adjacentes em volta).",
                    "4. Durma nessa cama — você acordará no meio das cidades abandonadas! (Leve uma cama, blocos de diamante/crânios ou uma Waystone para voltar facilmente!)",
                    "Por quê ir: prédios inteiros, metrôs, arranha-céus, loot abundante e um cenário incrível para montar bases urbanas ou extrair recursos."
                ],
                [make_dimension_task("wd_lc_dim", "lostcities:lostcity", "Entrar em The Lost Cities (lostcities:lostcity)")],
                deps=["wd_biomes"],
                rewards=[make_xp_reward("wd_lostcities", 200), make_table_reward("wd_lostcities", "kit_exploracao", "choice")],
                icon="minecraft:diamond_block", shape="diamond", size=1.15,
            ),
            quest(
                "wd_dungeons", 2.5, 1.5,
                "Dungeons, Lootr & Bússola de Estruturas",
                "When Dungeons Arise, Dungeon Crawl, Dungeons and Taverns e YUNG's",
                [
                    "Objetivo: fabricar a Explorer's Compass (explorerscompass:explorerscompass) e visitar uma grande dungeon como o Templo Abandonado (dungeons_arise:abandoned_temple).",
                    "Co-op justo (Lootr): quase todos os baús de estruturas são gerenciados pelo Lootr — cada jogador da equipe vê e coleta seu próprio loot individual sem esvaziar o baú dos amigos!"
                ],
                [
                    make_item_task("wd_ec", "explorerscompass:explorerscompass"),
                    make_structure_task("wd_da", "dungeons_arise:abandoned_temple", "Localizar Abandoned Temple (Dungeons Arise)"),
                ],
                deps=["wd_biomes"],
                rewards=[make_xp_reward("wd_dungeons", 150), make_table_reward("wd_dungeons", "kit_exploracao", "random")],
                optional=True,
            ),
            quest(
                "wd_telemetry", 5.5, 0.0,
                "Pistas da Civilização Antiga (Telemetry Chip)",
                "Recompensa de exploração que acelera sua Era IV",
                [
                    "Objetivo: encontrar um Chip de Telemetria Antigo (ascension:ancient_telemetry_chip) explorando ruínas terrestres (Dungeons Arise, Laboratórios de Campo e Bunkers Industriais do Project Ascension), estruturas oceânicas, laboratórios Genesis ou ruínas espaciais.",
                    "Utilidade real: além de registrar os vestígios da civilização antiga do Project Ascension, o chip libera uma receita de atalho no JEI que transforma 1 Núcleo Elétrico + aço em 2x Processador Digital!"
                ],
                [make_item_task("wd_chip", "ascension:ancient_telemetry_chip")],
                deps=["wd_biomes"],
                rewards=[make_xp_reward("wd_telemetry", 200)],
                shape="diamond", optional=True,
            ),
            quest(
                "wd_asc_outposts", 5.5, 2.0,
                "Instalações do Project Ascension no Overworld",
                "Laboratório de Campo, Bunker, Hangar e Estação Ferroviária",
                [
                    "Objetivo (opcional): localizar um Laboratório de Campo (ascension:field_lab) — ou procure também o Bunker Industrial (ascension:industrial_bunker), Hangar de Aeronaves (ascension:aeronautics_hangar) e Estação Ferroviária (ascension:rail_depot) na Explorer's Compass!",
                    "Por quê ir: estruturas próprias originais com interiores seguros, suprimentos industriais e pistas tecnológicas."
                ],
                [make_structure_task("wd_flab", "ascension:field_lab", "Encontrar um Laboratório de Campo (ascension:field_lab)")],
                deps=["wd_biomes"],
                rewards=[make_xp_reward("wd_asc_outposts", 150), make_table_reward("wd_asc_outposts", "pecas_engenharia", "random")],
                icon="create:andesite_casing", shape="diamond", optional=True,
            ),
        ],
    }

    # 5. Dimensões & Bosses
    ch_boss = {
        "filename": "exploracao_dimensoes_bosses",
        "title": "Dimensões & Chefes · Aventura e Combate",
        "subtitle": "Twilight Forest, Aether, Otherside, Alex's Caves, Cataclysm, Mowzie e Apotheosis",
        "icon": "cataclysm:flame_eye",
        "quests": [
            quest(
                "bs_twilight", 0, -2.0,
                "The Twilight Forest · A Floresta do Crepúsculo",
                "Crie o portal 2x2 com água, flores e 1 diamante",
                [
                    "Objetivo: abrir o portal e entrar em The Twilight Forest (twilightforest:twilight_forest).",
                    "Como montar o portal: cave um quadrado 2x2 de 1 bloco de profundidade, encha de água, cerque toda a borda com flores/grama/mudas e jogue 1 Diamante na água!",
                    "Progressão interna: faça um Magic Map (twilightforest:magic_map) para localizar a ordem dos chefes: Naga → Twilight Lich → Minoshroom → Hydra → Ur-Ghast → Snow Queen."
                ],
                [make_dimension_task("bs_tf_dim", "twilightforest:twilight_forest", "Entrar em The Twilight Forest")],
                rewards=[make_xp_reward("bs_twilight", 150), make_item_reward("bs_twilight", "twilightforest:magic_map", 1)],
                icon="twilightforest:naga_scale", shape="diamond",
            ),
            quest(
                "bs_aether", 0, 0.0,
                "The Aether · Ilhas Celestiais",
                "Moldura de Glowstone ativada com Balde de Água",
                [
                    "Objetivo: entrar na dimensão The Aether (aether:the_aether) e conhecer o Altar (aether:altar) e Freezer (aether:freezer).",
                    "Como montar o portal: faça uma moldura igual à do Nether usando Glowstone e clique na base interna com um Balde de Água!",
                    "Dica: equipamentos vanilla são mais fracos no Aether — use ferramentas de Zanite e Gravitite e enfrente as dungeons Bronze, Silver e Gold."
                ],
                [make_dimension_task("bs_ae_dim", "aether:the_aether", "Entrar em The Aether")],
                rewards=[make_xp_reward("bs_aether", 150), make_item_reward("bs_aether", "aether:ambrosium_shard", 8)],
                icon="aether:enchanted_gravitite", shape="diamond",
            ),
            quest(
                "bs_otherside", 0, 2.0,
                "Deeper and Darker · A Dimensão Otherside",
                "Derrote o Warden para coletar o Heart of the Deep",
                [
                    "Objetivo: obter um Heart of the Deep (deeperdarker:heart_of_the_deep) derrotando o Warden nas Ancient Cities e entrar na dimensão Otherside (deeperdarker:otherside).",
                    "Como abrir o portal: limpe os blocos de Sculk do grande portal central da Ancient City e clique na moldura com o Heart of the Deep!",
                    "Recompensa do mod: armadura Warden (melhor que Netherite) e Soul Elytra."
                ],
                [make_item_task("bs_hotd", "deeperdarker:heart_of_the_deep")],
                rewards=[make_xp_reward("bs_otherside", 250)],
                shape="diamond",
            ),
            quest(
                "bs_alexscaves", 3.0, -1.5,
                "Alex's Caves · Biomas Subterrâneos Únicos",
                "Decifre Cave Tablets na Spelunkery Table para gerar mapas",
                [
                    "Objetivo: fabricar a Spelunkery Table (alexscaves:spelunkery_table) e decifrar um Cave Tablet (encontrado em Underground Cabins).",
                    "Como funciona: coloque o Cave Tablet + papel na Spelunkery Table e complete o minigame de palavras para gerar um Cave Codex → transforme em Biome Map e siga até cavernas magnéticas, abissais, primordiais, tóxicas ou doces!"
                ],
                [make_item_task("bs_spelunk", "alexscaves:spelunkery_table")],
                rewards=[make_xp_reward("bs_alexscaves", 150)],
            ),
            quest(
                "bs_cataclysm", 3.0, 1.5,
                "L_Ender's Cataclysm · Chefes Épicos & Olhos Localizadores",
                "Ignis, Leviathan, Harbinger, Maledictus e Ancient Remnant",
                [
                    "Objetivo: fabricar um olho localizador como o Eye of Flame (cataclysm:flame_eye) ou Eye of Abyss (cataclysm:abyss_eye).",
                    "Como usar: clique com o botão direito para lançar o olho no ar — ele flutua na direção exata da arena daquele chefe (como a Burning Arena no Nether) e NÃO quebra!",
                    "Loot: armas e armaduras lendárias como Ignitium e Bulwark of the Flame."
                ],
                [make_item_task("bs_feye", "cataclysm:flame_eye")],
                rewards=[make_xp_reward("bs_cataclysm", 250), make_table_reward("bs_cataclysm", "kit_exploracao", "choice")],
                shape="diamond",
            ),
            quest(
                "bs_mowzie_apoth", 6.0, 0.0,
                "Mowzie's Mobs, Apotheosis, Artifacts & Relics",
                "Aprimore equipamentos com gemas, afixos e acessórios Curios",
                [
                    "Objetivo: fabricar a Gem Cutting Table (apotheosis:gem_cutting_table) para lapidar Gemas do Apotheosis e encaixá-las em armas e armaduras.",
                    "Exploração e combate: procure chefes únicos do Mowzie's Mobs (Ferrous Wroughtnaut em cavernas, Umvuthi em savanas, Frostmaw em biomas nevados) e equipe acessórios descobertos de Artifacts e Relics nos seus slots de Curios!"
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
        "title": "Artes Arcanas · Magia em Paralelo",
        "subtitle": "Ars Nouveau, Iron's Spells, Occultism, Forbidden & Arcanus, Neo Vitae e EvilCraft",
        "icon": "ars_nouveau:novice_spell_book",
        "quests": [
            quest(
                "mg_ars_start", 0, -2.0,
                "Ars Nouveau · Crie Seus Próprios Feitiços",
                "Livro de feitiços modular, Source Jars e automação com Starbuncles",
                [
                    "Objetivo: fabricar o Novice Spell Book (ars_nouveau:novice_spell_book) e a Imbuement Chamber (ars_nouveau:imbuement_chamber).",
                    "Como funciona: aperte 'C' com o livro na mão para montar magias combinando Forma (Projectile, Self, Touch) + Efeito (Break, Harm, Heal, Leap, Light). Desbloqueie novos glifos na Scribe's Table e gere Source usando um Agronomic Sourcelink perto de plantações + Source Jar!",
                    "Dica: totalmente liberado desde cedo para complementar exploração, combate e até logística mágica."
                ],
                [
                    make_item_task("mg_ars_bk", "ars_nouveau:novice_spell_book"),
                    make_item_task("mg_ars_im", "ars_nouveau:imbuement_chamber"),
                ],
                rewards=[make_xp_reward("mg_ars_start", 100), make_item_reward("mg_ars_start", "ars_nouveau:source_jar", 1)],
            ),
            quest(
                "mg_ars_app", 2.5, -2.0,
                "Ars Nouveau · Enchanting Apparatus & Tier 2",
                "Encantamentos determinísticos e armaduras de mana",
                [
                    "Objetivo: montar o Enchanting Apparatus (ars_nouveau:enchanting_apparatus) sobre um Arcane Core cercado por Arcane Pedestals e evoluir para o Apprentice Spell Book.",
                    "Por quê: permite encantar ferramentas e armaduras exatamente com o encantamento que você precisa, sem depender da sorte da mesa vanilla!"
                ],
                [make_item_task("mg_ars_ea", "ars_nouveau:enchanting_apparatus")],
                deps=["mg_ars_start"],
                rewards=[make_xp_reward("mg_ars_app", 125)],
            ),
            quest(
                "mg_irons", 0, 0.0,
                "Iron's Spells 'n Spellbooks · Grimórios de Combate",
                "Forje pergaminhos, melhore magias e equipe grimórios",
                [
                    "Objetivo: fabricar o Scroll Forge (irons_spellbooks:scroll_forge), Inscription Table (irons_spellbooks:inscription_table) e um Copper/Iron Spell Book.",
                    "Como jogar: crie pergaminhos de escolas elementais (Fogo, Gelo, Raio, Ender, Sagrado) usando Ink encontrado em torres/estruturas ou feito no Alchemist Cauldron; depois transfira os pergaminhos para o seu Spell Book na Inscription Table e equipe o livro no slot de Curios!"
                ],
                [
                    make_item_task("mg_ir_sf", "irons_spellbooks:scroll_forge"),
                    make_item_task("mg_ir_it", "irons_spellbooks:inscription_table"),
                ],
                rewards=[make_xp_reward("mg_irons", 100), make_item_reward("mg_irons", "irons_spellbooks:copper_spell_book", 1)],
            ),
            quest(
                "mg_occultism", 0, 2.0,
                "Occultism · Rituais de Giz & Espíritos",
                "Armazenamento dimensional mágico e multiplicação de minérios",
                [
                    "Objetivo: fabricar o Dictionary of Spirits (occultism:dictionary_of_spirits) e White Chalk (occultism:chalk_white).",
                    "Como começar: queime Demon's Dream Fruit (semente obtida quebrando grama) e jogue um livro no Spiritfire roxo para criar o guia do mod. O guia projeta no chão o desenho exato de cada círculo ritual!",
                    "Destaque: espíritos trituradores multiplicam minérios em até 6x e o Dimensional Storage Actuator oferece um cofre mágico sem fios."
                ],
                [
                    make_item_task("mg_occ_d", "occultism:dictionary_of_spirits"),
                    make_item_task("mg_occ_c", "occultism:chalk_white"),
                ],
                rewards=[make_xp_reward("mg_occultism", 100)],
            ),
            quest(
                "mg_forbidden", 3.0, 0.0,
                "Forbidden and Arcanus · Forja de Hefesto",
                "Crie itens indestrutíveis com Eternal Stella",
                [
                    "Objetivo: coletar Arcane Crystal (forbidden_arcanus:arcane_crystal) e Mundabitur Dust (forbidden_arcanus:mundabitur_dust) para montar a Hephaestus Forge.",
                    "Por quê: a Forja de Hefesto combina Aureal, Souls, Blood e XP para forjar relíquias lendárias — incluindo a famosa Eternal Stella, que torna ferramentas e armaduras indestrutíveis!"
                ],
                [
                    make_item_task("mg_fa_ac", "forbidden_arcanus:arcane_crystal", 4),
                    make_item_task("mg_fa_md", "forbidden_arcanus:mundabitur_dust"),
                ],
                rewards=[make_xp_reward("mg_forbidden", 125)],
            ),
            quest(
                "mg_blood_evil", 3.0, 2.0,
                "Neo Vitae & EvilCraft · Alquimia Sanguínea",
                "Rituais de sangue, Blood Orbs e Blood Infuser",
                [
                    "Objetivo: explorar a magia sombria com EvilCraft (evilcraft:dark_gem / blood_infuser) ou Neo Vitae (neovitae:blood_orb_weak / incense_altar).",
                    "Nota: completamente opcionais — excelentes para quem gosta de automação alternativa de encantamentos, purificação e ferramentas especiais."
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
        "subtitle": "Campanha genética opcional (Jurassic Reborn): fóssil → DNA → incubação → parque próprio",
        "icon": "jurassicreborn:dna_extractor",
        "quests": [
            quest(
                "gen_fossils", 0, 0,
                "1. Descoberta: Fósseis, Âmbar e Escavações",
                "Inicie sua pesquisa paleontológica pelo mundo",
                [
                    "Objetivo: coletar Fósseis encapsulados ou Minério de Âmbar (jurassicreborn:amber_ore) minerando em cavernas ou explorando sítios arqueológicos do Jurassic Reborn (como jurassicreborn:desert_digsite ou jurassicreborn:abandoned_paddock).",
                    "Identidade própria: o Projeto Genesis é 100% opcional (nunca trava eras tech) e convida você a projetar um parque científico, reserva natural ou aquário original — sem exigir completar todas as espécies!"
                ],
                [make_item_task("gen_amber", "jurassicreborn:amber_ore")],
                rewards=[make_xp_reward("gen_fossils", 75), make_item_reward("gen_fossils", "jurassicreborn:plaster_and_bandage", 4)],
                shape="heart",
            ),
            quest(
                "gen_cleaning", 2.5, 0,
                "2. Laboratório: Cleaning Station & DNA Extractor",
                "Limpe fósseis encapsulados e extraia sequências genéticas",
                [
                    "Objetivo: fabricar a Cleaning Station (jurassicreborn:cleaning_station) e o DNA Extractor (jurassicreborn:dna_extractor).",
                    "Fluxo científico real:",
                    "1. Coloque fósseis encapsulados + balde de água na Cleaning Station para revelar ossos limpos.",
                    "2. Insira ossos limpos ou âmbar + Storage Discs no DNA Extractor (alimentado por energia) para extrair discos de DNA com qualidade percentual!"
                ],
                [
                    make_item_task("gen_clean", "jurassicreborn:cleaning_station"),
                    make_item_task("gen_ext", "jurassicreborn:dna_extractor"),
                ],
                deps=["gen_fossils"],
                rewards=[make_xp_reward("gen_cleaning", 125)],
            ),
            quest(
                "gen_sequencer", 5.0, 0,
                "3. Sequenciamento e Síntese Genética",
                "DNA Sequencer + DNA Synthesizer → genoma completo (100%)",
                [
                    "Objetivo: fabricar o DNA Sequencer (jurassicreborn:dna_sequencer) e o DNA Synthesizer (jurassicreborn:dna_synthesizer).",
                    "Como funciona: combine discos parciais da mesma espécie no DNA Sequencer até atingir 100% de qualidade (ou crie híbridos/variações quando o registro permitir). Depois, sintetize o DNA purificado em tubo de ensaio no DNA Synthesizer!"
                ],
                [
                    make_item_task("gen_seq", "jurassicreborn:dna_sequencer"),
                    make_item_task("gen_syn", "jurassicreborn:dna_synthesizer"),
                ],
                deps=["gen_cleaning"],
                rewards=[make_xp_reward("gen_sequencer", 150)],
            ),
            quest(
                "gen_incubator", 7.5, 0,
                "4. Embrião e Incubação",
                "Embryonic Machine + Incubator (ou Cultivator para espécies marinhas)",
                [
                    "Objetivo: fabricar a Embryonic Machine (jurassicreborn:embryonic_machine) e o Incubator (jurassicreborn:incubator).",
                    "Passos: transforme o DNA sintetizado + ovos/nutrientes em um embrião/ovo fecundado na Embryonic Machine e coloque-o no Incubator (com Peat Moss) para ajustar temperatura até a eclosão! Para criaturas marinhas/plantas pré-históricas, use o Cultivator (jurassicreborn:cultivator_bottom)."
                ],
                [
                    make_item_task("gen_emb", "jurassicreborn:embryonic_machine"),
                    make_item_task("gen_inc", "jurassicreborn:incubator"),
                ],
                deps=["gen_sequencer"],
                rewards=[make_xp_reward("gen_incubator", 200), make_item_reward("gen_incubator", "jurassicreborn:feeder", 1)],
                shape="gear", size=1.15,
            ),
            quest(
                "gen_enclosure", 10.0, -1.5,
                "5. Contenção, Alimentação e Bem-Estar",
                "Construa recintos seguros ANTES de soltar carnívoros!",
                [
                    "Objetivo: fabricar um Feeder (jurassicreborn:feeder) e montar seu primeiro recinto cercado.",
                    "Boas práticas de segurança e performance:",
                    "- Comece por herbívoros tranquilos (ex.: Ankylosaurus, Triceratops, Brachiosaurus) antes de incubar predadores.",
                    "- Use cercas reforçadas / SecurityCraft / vidros resistentes e mantenha o Feeder sempre abastecido com carne ou plantas.",
                    "- Controle a quantidade de animais por chunk para manter o servidor leve em 20 TPS!"
                ],
                [make_item_task("gen_feed", "jurassicreborn:feeder")],
                deps=["gen_incubator"],
                rewards=[make_xp_reward("gen_enclosure", 150)],
            ),
            quest(
                "gen_park", 10.0, 1.5,
                "6. Seu Parque Científico Original",
                "Integre monotrilho Create, safári Offroad, aquário e painel CC",
                [
                    "Objetivo (projeto criativo opcional): construir seu próprio complexo — centro de visitantes, recintos temáticos (terrestre, aquário marinho e aviário), linha de trem/monotrilho Create, passeio 4x4 com Offroad ou helicóptero do Aeronautics!",
                    "Dica: estruturas abandonadas do Jurassic Reborn e os sítios originais do Project Ascension (ascension:genesis_digsite_lab e ascension:genesis_research_paddock) também podem ser localizados com a Explorer's Compass para inspiração e loot."
                ],
                [make_checkmark_task("gen_park", "Construí meu primeiro recinto/parque do Projeto Genesis")],
                deps=["gen_incubator"],
                rewards=[make_xp_reward("gen_park", 250), make_table_reward("gen_park", "pacote_decoracao", "choice")],
                icon="jurassicreborn:cultivator_bottom", shape="heart", optional=True,
            ),
            quest(
                "gen_asc_digsite", 2.5, 2.0,
                "Sítio de Escavação Genesis (Ascension)",
                "Fósseis expostos, minério de âmbar e tenda científica",
                [
                    "Objetivo (opcional): localizar um Sítio de Escavação Genesis (ascension:genesis_digsite_lab) usando a Explorer's Compass.",
                    "Por quê ir: contém ossos expostos, blocos de Amber Ore na trincheira e um laboratório de campo com ataduras, materiais de pesquisa e chance de Ancient Telemetry Chip!"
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
                "Farmer's Delight & Let's Do · Cozinha Nutritiva",
                "Pratos completos dão buffs de regeneração e muito mais saturação",
                [
                    "Objetivo: fabricar Stove (farmersdelight:stove), Cooking Pot (farmersdelight:cooking_pot), Cutting Board e Iron Knife.",
                    "Como usar: coloque o Cooking Pot sobre o Stove (ou fogueira), combine ingredientes e tigelas para preparar ensopados, massas e banquetes com efeitos Nourishment e Comfort (veja a saturação real na barra de fome via AppleSkin!).",
                    "Extra: explore também vinhos, queijos e chás nos mods [Let's Do] Vinery, Meadow e HerbalBrews!"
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
                "Productive Bees · Apicultura Industrial",
                "Produza minérios e materiais renováveis com abelhas",
                [
                    "Objetivo: fabricar uma Bee Cage (productivebees:bee_cage), uma Advanced Beehive (productivebees:advanced_oak_beehive) e uma Centrifuge (productivebees:centrifuge).",
                    "Como funciona: capture abelhas com a Bee Cage, coloque-as na Advanced Beehive com um Expansion Box em cima e posicione o bloco de alimentação (Feeding Slab / bloco do minério) na frente da colmeia. Processe os favos (Combs) na Centrifuge para extrair mel, cera e recursos!",
                    "Dica: use Simulation Upgrade dentro da colmeia para as abelhas produzirem sem precisar sair voando (reduz muito o lag em bases grandes!)."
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
                "Mystical Agriculture · Sementes de Recursos",
                "Cultive essências para automatizar metais, gemas e insumos",
                [
                    "Objetivo: montar o Infusion Altar (mysticalagriculture:infusion_altar) cercado por 8 Infusion Pedestals (mysticalagriculture:infusion_pedestal) e coletar Inferium Essence.",
                    "Como funciona: coloque a semente base no Altar central e as essências/materiais nos 8 Pedestais ao redor, depois dê um pulso de redstone (botão/alavanca) no Altar para infundir novas sementes!",
                    "Dica de automação: combine com Hydroponic Beds (Industrial Foregoing), Harvester Pylons ou enxadas/regadores para colher fazendas inteiras direto para sua rede AE2/RS."
                ],
                [
                    make_item_task("fm_altar", "mysticalagriculture:infusion_altar"),
                    make_item_task("fm_ped", "mysticalagriculture:infusion_pedestal", 8),
                ],
                rewards=[make_xp_reward("fm_mystical_start", 125), make_item_reward("fm_mystical_start", "mysticalagriculture:inferium_essence", 16)],
            ),
            quest(
                "fm_mystical_master", 6.5, 0.0,
                "Cristal Mestre & Essência Supremium",
                "Escale sua produção agrícola até o endgame",
                [
                    "Objetivo: fabricar o Master Infusion Crystal (mysticalagriculture:master_infusion_crystal — durabilidade infinita!) e refinar essências até Supremium Essence (mysticalagriculture:supremium_essence).",
                    "Uso: libera sementes avançadas e armaduras/ferramentas modulares do Mystical Agriculture."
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
                "Chipped & Rechiseled · Milhares de Texturas",
                "Decoração liberada desde a Era I sem travar progressão",
                [
                    "Objetivo: fabricar uma bancada do Chipped (ex.: chipped:carpenters_table ou chipped:mason_table) ou o Chisel do Rechiseled (rechiseled:chisel).",
                    "Por quê: transforma pedra, madeira, vidro, concreto e tijolos comuns em dezenas de variações arquitetônicas instantaneamente, sem custo extra!"
                ],
                [make_item_task("ar_carp", "chipped:carpenters_table")],
                rewards=[make_xp_reward("ar_chipped", 60), make_table_reward("ar_chipped", "pacote_decoracao", "choice")],
                shape="heart",
            ),
            quest(
                "ar_framed", 0, 1.5,
                "FramedBlocks & Copycats+ · Formas Personalizadas",
                "Aplique qualquer textura a rampas, arcos, painéis e vigas",
                [
                    "Objetivo: fabricar Framed Cubes (framedblocks:framed_cube) e um Framed Hammer (framedblocks:framed_hammer).",
                    "Como usar: coloque qualquer formato do FramedBlocks (rampa, escada, pilar, painel) e clique com o botão direito segurando QUALQUER bloco sólido para copiar a textura dele! Use o Framed Hammer para remover o revestimento sem quebrar a peça."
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
                "Construction Sticks, Macaw's & Mobília",
                "Construa paredes inteiras em 1 clique e mobilie interiores",
                [
                    "Objetivo: fabricar uma Construction Stick (constructionstick:iron_stick) e uma peça de mobília (ex.: mcwfurnitures:oak_chair ou supplementaries:globe).",
                    "Dica: a Construction Stick estende fileiras, pisos e muros automaticamente puxando blocos do seu inventário! Pesquise '@mcw', '@handcrafted', '@another_furniture', '@cluttered', '@beautify' e '@supplementaries' no JEI para mobiliar fábricas, casas e laboratórios."
                ],
                [
                    make_item_task("ar_cstick", "constructionstick:iron_stick"),
                    make_item_task("ar_chair", "mcwfurnitures:oak_chair"),
                ],
                deps=["ar_chipped", "ar_framed"],
                min_required_dependencies=1,
                rewards=[make_xp_reward("ar_tools", 80), make_table_reward("ar_tools", "pacote_decoracao", "choice")],
            ),
            quest(
                "ar_megaprojects", 6.0, 0.0,
                "Quadro de Ideias · Megaprojetos da Civilização",
                "Inspirações opcionais para expandir seu mundo no mid/endgame",
                [
                    "Sem obrigação — escolha os projetos que mais combinam com a sua equipe:",
                    "1. Estação Ferroviária & Porto Industrial: conecte minas, fazendas e docas usando Create Trains, Steam 'n' Rails e High Seas.",
                    "2. Aeroporto & Hangar de Dirigíveis: pista de concreto (TFMG/Diesel Generators) + hangares para aeronaves do Aeronautics.",
                    "3. Base Submarina de Pesquisa: laboratório abissal pressurizado com doca seca para submarinos Deep Seas.",
                    "4. Centro Espacial & Colônia Lunar: complexo de lançamento com múltiplas plataformas, refinaria e domos pressurizados na Lua/Marte.",
                    "5. Parque Projeto Genesis: reserva com monotrilho, safári Offroad, aquário e sala de controle CC: Tweaked."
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
                "MineColonies · Sua Própria Vila Viva",
                "Comece com Supply Camp e Town Hall (100% opcional)",
                [
                    "Objetivo: posicionar um Supply Camp (minecolonies:supplycampdeployer) e depois construir o Town Hall (minecolonies:blockhuttownhall) para fundar sua colônia.",
                    "Por quê: aldeões construtores, fazendeiros, lenhadores e guardas coletam recursos e constroem edifícios reais automaticamente com blueprints do Structurize.",
                    "Dica: escolha terreno plano fora do spawn principal e longe de áreas onde sua base Create/Sable precisa de espaço."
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
                "Domum Ornamentum & Multi-Piston",
                "Materiais customizáveis exigidos pela colônia e ótimos para decoração",
                [
                    "Objetivo: fabricar o Architect's Cutter (domum_ornamentum:architectscutter) e um Multi-Piston (multipiston:multipistonblock).",
                    "Como usar: combine dois blocos no Architect's Cutter para gerar paredes, telhados, portas e molduras em centenas de combinações — usado por obras do MineColonies e livre para qualquer base."
                ],
                [
                    make_item_task("p10c_cut", "domum_ornamentum:architectscutter"),
                    make_item_task("p10c_mp", "multipiston:multipistonblock"),
                ],
                deps=["p10c_intro"],
                rewards=[make_xp_reward("p10c_domum", 80)],
                optional=True,
            ),
            quest(
                "p10c_seasons", 2.2, 1.5,
                "Serene Seasons · Estações sem Frustração",
                "Cultivos fora de estação crescem mais devagar, mas nunca quebram!",
                [
                    "Objetivo: fabricar um Calendar (sereneseasons:calendar) e, opcionalmente, um Season Sensor (sereneseasons:season_sensor).",
                    "Configuração do pack: out_of_season_crop_behavior = 0 (crescem mais devagar, sem morrer!) e underground_fertility_level = 64 para estufas e bases subterrâneas.",
                    "Dica: passe o mouse sobre sementes para ver em quais estações elas são férteis."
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
                "Let's Do: Farm & Charm · Cozinha Completa",
                "Base compartilhada de Bakery, Candlelight e Brewery",
                [
                    "Objetivo: fabricar o Cooking Pot (farm_and_charm:cooking_pot) e o Stove (farm_and_charm:stove) do Farm & Charm.",
                    "Por quê: este mod alimenta as receitas da padaria, do jantar elegante e da cervejaria da coleção Let's Do."
                ],
                [
                    make_item_task("p10c_pot", "farm_and_charm:cooking_pot"),
                    make_item_task("p10c_st", "farm_and_charm:stove"),
                ],
                rewards=[make_xp_reward("p10c_farm_charm", 90)],
                optional=True,
            ),
            quest(
                "p10c_letsdo_trio", 7.0, -1.5,
                "Padaria, Restaurante & Cervejaria",
                "Bakery, Candlelight e Brewery integrados ao Farm & Charm",
                [
                    "Objetivo: montar uma Baker Station (bakery:baker_station), uma Cooking Pan (candlelight:cooking_pan) ou uma Wooden Brewing Station (brewery:wooden_brewingstation).",
                    "Dica: use o JEI filtrando '@bakery', '@candlelight' e '@brewery' para explorar pratos com ótimos bônus de saturação e decoração acolhedora."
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
                "Acampamento & Praia (Camping / Beachparty)",
                "Barracas, mochilas e mobília costeira para expedições",
                [
                    "Objetivo: fabricar uma Grill (camping:grill) ou uma Beach Chair (beachparty:beach_chair).",
                    "Uso: acampamentos com sacos de dormir coloridos facilitam longas explorações; itens de Beachparty decoram ilhas, portos e praias."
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
                "Culinária de Dimensões (Farmer's Delight Addons)",
                "My Nether's Delight, End's Delight e Ocean's Delight",
                [
                    "Objetivo: experimentar pratos do Nether (mynethersdelight:blazier), do End (ends_delight:chorus_cookie) ou dos oceanos (oceansdelight:bowl_of_guardian_soup).",
                    "Por quê: transforma drops de exploração em refeições nutritivas que recompensam viagens além do Overworld."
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
                "Ecossistemas Vivos: Ecologics, Friends&Foes & Critters",
                "Mais vida em praias, desertos, pântanos e cavernas",
                [
                    "Objetivo: coletar um Coconut Slice (ecologics:coconut_slice) ou uma Pearl (crittersandcompanions:pearl) durante sua exploração.",
                    "Nota: Friends&Foes adiciona golems e mobs votados com habitats e cabanas compatíveis com Repurposed Structures. Use o JEBr no JEI para ver comidas de domesticação!"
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
                "Cocho Automático & Manejo de Pets",
                "Animal Feeding Trough e Redomesticate (substituto de Domestication Innovation)",
                [
                    "Objetivo: fabricar um Feeding Trough (animal_feeding_trough:feeding_trough), uma Collar Tag (redomesticate:collar_tag) ou um Deed of Ownership (redomesticate:deed_of_ownership).",
                    "Como funciona: abasteça o cocho com trigo, cenoura ou sementes — os animais próximos se reproduzem sozinhos até o limite natural sem lag!"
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
                "Pontes e Detalhes (YUNG's Bridges & Extras)",
                "Exploração terrestre mais variada e fotogênica",
                [
                    "Sem obrigação: YUNG's Bridges gera pontes naturais sobre rios e cânions, enquanto YUNG's Extras adiciona poços, obeliscos e detalhes de pântano/deserto.",
                    "Dica: marque esta quest ao encontrar sua primeira ponte natural ou detalhe YUNG's pelo Overworld!"
                ],
                [make_checkmark_task("p10c_yungs_extra", "Explorei pontes e estruturas extras no Overworld!")],
                rewards=[make_xp_reward("p10c_yungs_extra", 60)],
                icon="minecraft:oak_planks", optional=True,
            ),
        ],
    }

    ch_p10_magic_dims = {
        "filename": "magic_p10_magia_dimensoes",
        "title": "Magia Expandida & Novas Dimensões",
        "subtitle": "Botania Revived, Ice and Fire CE, Ars Addons, Nature's Aura, Reliquary e dimensões",
        "icon": "botania:terra_plate",
        "quests": [
            quest(
                "p10m_ars_addons", 0, -1.5,
                "Ars Nouveau × Create × AE2",
                "Ars Creo, Ars Énergistique, Ars Elemental e Ars Additions",
                [
                    "Objetivo: fabricar a Starbuncle Wheel (ars_creo:starbuncle_wheel), o ME Source Jar (arseng:me_source_jar) e o Advanced Dominion Wand (ars_additions:advanced_dominion_wand).",
                    "Integração: converta energia mágica Source em rotação Create (Ars Creo), armazene Source diretamente na rede AE2 (Ars Énergistique) e desbloqueie focos elementais com Ars Elemental."
                ],
                [
                    make_item_task("p10m_wheel", "ars_creo:starbuncle_wheel"),
                    make_item_task("p10m_mejar", "arseng:me_source_jar"),
                    make_item_task("p10m_wand", "ars_additions:advanced_dominion_wand"),
                ],
                rewards=[make_xp_reward("p10m_ars_addons", 140)],
                shape="gear", optional=True,
            ),
            quest(
                "p10m_ars_elem", 2.5, -1.5,
                "Ars Elemental & Cataclysm: Spellbooks",
                "Focos elementais e grimórios temáticos de bosses",
                [
                    "Objetivo: fabricar o Spell Horn (ars_elemental:spell_horn) ou conquistar o Abyss Spell Book (cataclysm_spellbooks:abyss_spell_book) em desafios do Cataclysm.",
                    "Atenção de Era: Mark of Mastery (Era IV) e os Spell Books de Cataclysm (Era VI) são opcionais e excluídos do ProjectE."
                ],
                [
                    make_item_task("p10m_horn", "ars_elemental:spell_horn"),
                    make_item_task("p10m_abyss", "cataclysm_spellbooks:abyss_spell_book"),
                ],
                deps=["p10m_ars_addons"],
                rewards=[make_xp_reward("p10m_ars_elem", 150)],
                optional=True,
            ),
            quest(
                "p10m_botania", 0, 1.5,
                "Botania Revived · Mana & Natureza",
                "Automação elegante com flores geradoras (100% opcional)",
                [
                    "Objetivo: fabricar o Lexica Botania (botania:lexicon), uma Pure Daisy (botania:pure_daisy) e uma Mana Pool (botania:mana_pool).",
                    "Como começar: coloque pedra ou madeira ao redor da Pure Daisy para obter Livingrock/Livingwood. Depois gere mana com Endoflames para encher sua Mana Pool."
                ],
                [
                    make_item_task("p10m_lex", "botania:lexicon"),
                    make_item_task("p10m_daisy", "botania:pure_daisy"),
                    make_item_task("p10m_pool", "botania:mana_pool"),
                ],
                rewards=[make_xp_reward("p10m_botania", 130)],
                shape="diamond", optional=True,
            ),
            quest(
                "p10m_botania_terra", 2.5, 1.5,
                "Botania: Terra Plate & Terrasteel",
                "Ponte opcional com aço e Electrical Core na Fase 10",
                [
                    "Objetivo: fabricar a Terrestrial Agglomeration Plate (botania:terra_plate) — receita integrada com aço e Electrical Core — e avançar rumo a Terrasteel (Era V) e Gaia Ingot (Era VIII).",
                    "Dica: o portal de Alfheim (botania:alfheim_portal) exige mana contínua e abre trocas avançadas. Itens de endgame do Botania não possuem EMC."
                ],
                [make_item_task("p10m_tp", "botania:terra_plate")],
                deps=["p10m_botania"],
                rewards=[make_xp_reward("p10m_botania_terra", 160)],
                optional=True,
            ),
            quest(
                "p10m_naturesaura", 5.0, -1.5,
                "Nature's Aura · Alquimia Ambiental",
                "Use a aura viva ao redor da sua base sem destruí-la",
                [
                    "Objetivo: fabricar Gold Fiber (naturesaura:gold_fiber), um Nature Altar (naturesaura:nature_altar) e Infused Iron (naturesaura:infused_iron).",
                    "Dica: não esgote a aura do mesmo chunk sem replantar ou usar geradores de aura — fique atento aos efeitos ambientais!"
                ],
                [
                    make_item_task("p10m_gf", "naturesaura:gold_fiber", 4),
                    make_item_task("p10m_altar", "naturesaura:nature_altar"),
                    make_item_task("p10m_ii", "naturesaura:infused_iron"),
                ],
                rewards=[make_xp_reward("p10m_naturesaura", 120)],
                optional=True,
            ),
            quest(
                "p10m_reliquary", 5.0, 1.5,
                "Reliquary Reincarnations · Relíquias Úteis",
                "Tochas infinitas, XP portátil e Alkahestry Tome (Era V)",
                [
                    "Objetivo: fabricar o Hero's Medallion (reliquary:hero_medallion) para armazenar XP ou o Sojourner's Staff (reliquary:sojourner_staff) para iluminação em expedições.",
                    "Rota alternativa Fase 10: o Alkahestry Tome possui receita adicional com Digital Processor. Phoenix Down e Angelic Feather ficam em Era VI."
                ],
                [
                    make_item_task("p10m_hero", "reliquary:hero_medallion"),
                    make_item_task("p10m_staff", "reliquary:sojourner_staff"),
                ],
                rewards=[make_xp_reward("p10m_reliquary", 130)],
                optional=True,
            ),
            quest(
                "p10m_iaf", 7.5, -1.5,
                "Ice and Fire CE · Dragões (Sem Griefing!)",
                "Dragões, bestiário e Tide Trident em segurança",
                [
                    "Objetivo: fabricar o Bestiary (iceandfire:bestiary) e preparar equipamentos contra dragões e serpentes marinhas.",
                    "Proteção da base: no Project Ascension, griefing de dragões, ciclopes e serpentes marinhas está DESLIGADO (griefing=false) e a distância segura do spawn é 1.500 blocos!",
                    "Endgame opcional: lingotes Dragonsteel (Fogo, Gelo e Raio) ficam em Era VIII e fora do ProjectE."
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
                "The Bumblezone · Dimensão das Abelhas",
                "Jogue uma Ender Pearl em uma colmeia para entrar!",
                [
                    "Objetivo: obter uma Honey Compass (the_bumblezone:honey_compass) e explorar a dimensão opcional the_bumblezone:the_bumblezone.",
                    "Como sair: desça abaixo de Y=0 ou suba acima de Y=256 dentro da colmeia para retornar ao Overworld. Excelente sinergia com Productive Bees!"
                ],
                [make_item_task("p10m_hc", "the_bumblezone:honey_compass")],
                rewards=[make_xp_reward("p10m_bumble", 140)],
                optional=True,
            ),
            quest(
                "p10m_undergarden", 10.0, -1.5,
                "The Undergarden · Mundo Subterrâneo",
                "Portal de Stone Bricks aceso com Catalyst",
                [
                    "Objetivo: fabricar o Catalyst (undergarden:catalyst) e minerar Cloggrum Ingot (undergarden:cloggrum_ingot) na dimensão undergarden:undergarden.",
                    "Como entrar: construa uma moldura igual ao portal do Nether usando Stone Bricks e clique com o Catalyst. Forgotten Ingot fica em Era V."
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
                "Deep Aether · Expansão Celeste",
                "Novos biomas, Skyjade e Stratus no Aether",
                [
                    "Objetivo: coletar Skyjade (deep_aether:skyjade) e experimentar o Aercloud Necklace (deep_aether:aercloud_necklace) explorando os novos biomas de The Aether.",
                    "Dica: o portal do Aether usa Glowstone + Balde d'Água. Stratus Ingot fica em Era V como metal avançado opcional."
                ],
                [
                    make_item_task("p10m_sky", "deep_aether:skyjade", 4),
                    make_item_task("p10m_neck", "deep_aether:aercloud_necklace"),
                ],
                rewards=[make_xp_reward("p10m_deep_aether", 140)],
                optional=True,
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
                "Sinalização & Cercas de Parques Originais",
                "Placas, grades e arquitetura própria para seus recintos",
                [
                    "Objetivo: fabricar uma Gold Plaque (suppsquared:gold_plaque) e um Bar Panel (decorative_blocks:bar_panel) para sinalizar e cercar recintos do seu parque pré-histórico junto ao Jurassic Reborn.",
                    "Nota: o mod decorativo externo MineJurassic: Hammond's Legacy foi removido na Fase 10 por bloat (355 MB, texturas fora do padrão degradando mipmaps e atlas). Use Domum Ornamentum, FramedBlocks, Simply Light e Supplementaries² para identidade visual original!"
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
                "MrCrayfish's Furniture: Refurbished",
                "Móveis modernos funcionais para casas e escritórios",
                [
                    "Objetivo: fabricar um Computer (refurbished_furniture:computer) ou uma Dark Fridge (refurbished_furniture:dark_fridge).",
                    "Dica: utilize o Workbench de móveis e geradores elétricos do mod para ligar fogões, geladeiras, computadores e iluminação."
                ],
                [
                    make_item_task("p10d_pc", "refurbished_furniture:computer"),
                    make_item_task("p10d_fr", "refurbished_furniture:dark_fridge"),
                ],
                rewards=[make_xp_reward("p10d_refurbished", 80), make_table_reward("p10d_refurbished", "pacote_decoracao", "random")],
                optional=True,
            ),
            quest(
                "p10d_lights", 2.5, -1.5,
                "Iluminação & Detalhes Arquitetônicos",
                "Simply Light, Additional Lights, Decorative Blocks Reborn & Supplementaries²",
                [
                    "Objetivo: testar Illuminant Block (simplylight:illuminant_block), Stone Lamp (additional_lights:al_lamp_stone), Chandelier (decorative_blocks:chandelier) ou Gold Plaque (suppsquared:gold_plaque).",
                    "Por quê: combina estética industrial limpa, lamparinas rústicas e sinalização de museus/lojas sem custo de era."
                ],
                [
                    make_item_task("p10d_sl", "simplylight:illuminant_block"),
                    make_item_task("p10d_al", "additional_lights:al_lamp_stone"),
                    make_item_task("p10d_ch", "decorative_blocks:chandelier"),
                    make_item_task("p10d_pl", "suppsquared:gold_plaque"),
                ],
                rewards=[make_xp_reward("p10d_lights", 80)],
                optional=True,
            ),
            quest(
                "p10d_economy", 2.5, 1.5,
                "Lightman's Currency · Economia Opcional",
                "Lojas e trocas entre jogadores em multiplayer",
                [
                    "Objetivo: fabricar um ATM (lightmanscurrency:atm) ou uma Vending Machine (lightmanscurrency:vending_machine).",
                    "Balanceamento: moedas de ouro, esmeralda, diamante e netherita do mod são explicitamente EXCLUÍDAS do ProjectE para evitar inflação/loops!"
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
                "Exposure · Fotografia & Álbuns",
                "Registre suas expedições espaciais, bases e parques!",
                [
                    "Objetivo: fabricar uma Camera (exposure:camera) e um Album (exposure:album).",
                    "Como usar: carregue um rolo de filme na câmera, tire fotos em campo, revele na crafting table e pendure em molduras ou guarde no álbum!"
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
                "Simple Voice Chat · Voz por Proximidade",
                "Opcional em solo e cooperativo (porta UDP 24454)",
                [
                    "Pressione V no jogo para abrir o menu de voz, testar microfone, ativar push-to-talk e criar grupos de equipe.",
                    "Privacidade e servidor: gravação desligada por padrão (allow_recording=false), mod opcional para conectar (force_voice_chat=false) e porta UDP dedicada 24454."
                ],
                [make_checkmark_task("p10d_voice", "Configurei ou optei por não usar o Simple Voice Chat")],
                rewards=[make_xp_reward("p10d_voice", 50)],
                icon="minecraft:note_block", optional=True,
            ),
            quest(
                "p10d_qol_inv", 7.5, -1.5,
                "QoL: Inventário, JEI Turbinado & Shulkers",
                "IPN, Crafting Tweaks, Shulker Box Tooltip, JER, JEP e JEBr",
                [
                    "Recursos adicionados no cliente/servidor:",
                    "• Inventory Profiles Next (IPN) + Crafting Tweaks: organizar baús, girar/limpar/balancear a grade de crafting.",
                    "• JER, JEP e JEBr no JEI: consulte geração de minérios, drops de mobs, profissões de aldeões e comidas de reprodução.",
                    "• Shulker Box Tooltip, Better Advancements, Advancement Plaques e BetterF3 para leitura limpa."
                ],
                [make_checkmark_task("p10d_qol_inv", "Conheci os novos atalhos de inventário e abas do JEI!")],
                rewards=[make_xp_reward("p10d_qol_inv", 60)],
                icon="minecraft:chest", optional=True,
            ),
            quest(
                "p10d_ftb_admin", 7.5, 1.5,
                "FTB Admin: Filter System, Ranks & Backups 2",
                "Filtros inteligentes, permissões e cópias de segurança",
                [
                    "Objetivo: fabricar um Smart Filter (ftbfiltersystem:smart_filter) para reutilizar regras avançadas de filtragem.",
                    "Administração: FTB Ranks gerencia cargos/permissões em servidores e FTB Backups 2 mantém até 3 backups automáticos ZIP a cada 2h (complementando tools/backup.py)."
                ],
                [make_item_task("p10d_flt", "ftbfiltersystem:smart_filter")],
                rewards=[make_xp_reward("p10d_ftb_admin", 60)],
                optional=True,
            ),
        ],
    }

    return [ch_magic, ch_genesis, ch_farm, ch_arch, ch_p10_col_cul, ch_p10_magic_dims, ch_p10_deco_qol]
