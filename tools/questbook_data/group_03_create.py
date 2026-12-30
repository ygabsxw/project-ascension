"""Group 3: Engenharia Create & Veículos (4 chapters)."""
from questbook_lib import (
    make_checkmark_task,
    make_item_reward,
    make_item_task,
    make_table_reward,
    make_xp_reward,
    quest,
)


def build_group_03_create() -> list[dict]:
    ch_kin = {
        "filename": "create_cinetica_processamento",
        "title": "Create · Cinética, Stress & Processamento",
        "subtitle": "Domine SU, RPM, engrenagens, prensas, mistura de latão e Schematicannon",
        "icon": "create:cogwheel",
        "quests": [
            quest(
                "cr_andesite", 0, 0,
                "Liga de Andesito e Ferramentas",
                "Sua chave-inglesa (Wrench) e Óculos de Engenheiro",
                [
                    "Andesite Alloy é a matéria-prima de quase todo o começo do Create. Com ela você faz a Wrench e as primeiras engrenagens.",
                    "A Wrench gira peças e recolhe blocos inteiros com Shift + clique direito. Os Engineer's Goggles mostram RPM, uso de SU e nível de líquidos quando você olha para uma máquina.",
                    "Segure W sobre um bloco do Create, no inventário ou no JEI, para ver a montagem animada. Isso resolve a maior parte das dúvidas de posição.",
                ],
                [
                    make_item_task("cr_wrench", "create:wrench"),
                    make_item_task("cr_goggles", "create:goggles"),
                ],
                rewards=[make_xp_reward("cr_andesite", 60), make_item_reward("cr_andesite", "create:andesite_alloy", 8)],
                shape="gear",
            ),
            quest(
                "cr_waterwheel", 2, 0,
                "Energia Cinética: Roda d'Água (Water Wheel)",
                "Sua primeira fonte constante de SU e RPM",
                [
                    "A Large Water Wheel dá mais capacidade de SU que a roda comum, girando na metade da velocidade. É uma boa base para a primeira oficina.",
                    "Faça a água correr por um dos lados, sempre no mesmo sentido, e leve a rotação com Shafts. Cobrir mais lados com água não aumenta o rendimento.",
                    "Roda parada é água sem correnteza ou dois fluxos opostos. Se as máquinas ficarem lentas, use uma engrenagem grande tocando uma pequena para dobrar o RPM.",
                ],
                [make_item_task("cr_waterwheel", "create:large_water_wheel")],
                deps=["cr_andesite"],
                rewards=[make_xp_reward("cr_waterwheel", 60), make_item_reward("cr_waterwheel", "create:shaft", 12)],
            ),
            quest(
                "cr_cogs_su", 4, 0,
                "Engrenagens, RPM e Medição de Stress",
                "Acelere ou reduza a velocidade sem travar a rede",
                [
                    "Engrenagens mudam a velocidade, e o Stressometer mostra quanto do esforço disponível está em uso.",
                    "De engrenagem grande para pequena, o RPM dobra, e o consumo de SU das máquinas depois dela também. No sentido contrário, os dois caem pela metade.",
                    "Olhe para o Stressometer com os óculos antes de ligar cada máquina nova. Passou do limite, tudo para: acrescente uma roda ou reduza a velocidade de um trecho.",
                ],
                [
                    make_item_task("cr_cog", "create:cogwheel", 4),
                    make_item_task("cr_lcog", "create:large_cogwheel", 2),
                    make_item_task("cr_stress", "create:stressometer"),
                ],
                deps=["cr_waterwheel"],
                rewards=[make_xp_reward("cr_cogs_su", 75), make_item_reward("cr_cogs_su", "create:gearbox", 2)],
            ),
            quest(
                "cr_press", 6, -1.5,
                "Prensa Mecânica (Mechanical Press)",
                "Um lingote, uma chapa",
                [
                    "A Mechanical Press transforma um lingote em uma chapa. Chapas entram em tubos, máquinas e no marco da Era II.",
                    "Deixe um bloco vazio entre a prensa e o Depot, a esteira ou o Basin. Ligue o Shaft pela lateral e ponha os lingotes embaixo. Sobre um Basin, ela compacta em vez de achatar.",
                    "Se a prensa não desce, falta rotação ou o item não tem receita. Próximo passo: o Mixer, que usa a mesma distância e abre o caminho do latão.",
                ],
                [make_item_task("cr_press", "create:mechanical_press")],
                deps=["cr_cogs_su"],
                rewards=[make_xp_reward("cr_press", 75), make_item_reward("cr_press", "create:depot", 1)],
            ),
            quest(
                "cr_mixer_blaze", 6, 1.5,
                "Misturador Mecânico, Bacia e Blaze Burner",
                "Fundição de Latão (Brass) e receitas aquecidas",
                [
                    "O Mechanical Mixer mistura o que está no Basin. Com um Blaze Burner aceso embaixo, cobre e zinco viram latão.",
                    "Leve um Empty Blaze Burner ao Nether e clique em um Blaze ou em seu gerador. Monte Burner, Basin, um bloco vazio e Mixer, nessa ordem de baixo para cima. Alimente com carvão ou madeira.",
                    "O Mixer só trabalha a partir de 30 RPM. Se ele gira e nada acontece, o fogo apagou ou o Basin guarda sobras de outra receita.",
                ],
                [
                    make_item_task("cr_mixer", "create:mechanical_mixer"),
                    make_item_task("cr_basin", "create:basin"),
                    make_item_task("cr_blaze", "create:blaze_burner"),
                ],
                deps=["cr_cogs_su"],
                rewards=[make_xp_reward("cr_mixer_blaze", 100), make_item_reward("cr_mixer_blaze", "create:brass_ingot", 4)],
            ),
            quest(
                "cr_brass_age", 8, 0,
                "Era do Latão: Brass Casing & Deployer",
                "Desbloqueie automação precisa e montagem sequencial",
                [
                    "O latão separa a oficina manual da fábrica que decide sozinha. Dele saem funis com filtro, o Mechanical Arm e o Deployer.",
                    "Aplique um Brass Ingot em tronco descascado para fazer Brass Casing. O Deployer age dois blocos à frente e usa o item que segura, como um jogador faria.",
                    "Quatro Brass Casings cobrem este passo e servem à Rota A do Conjunto Mecânico, na Era II. Depois escolha: britagem, vapor ou construção automática.",
                ],
                [
                    make_item_task("cr_bcasing", "create:brass_casing", 4),
                    make_item_task("cr_deployer", "create:deployer"),
                ],
                deps=["cr_press", "cr_mixer_blaze"],
                rewards=[make_xp_reward("cr_brass_age", 100), make_table_reward("cr_brass_age", "pecas_engenharia", "random")],
            ),
            quest(
                "cr_crushing", 10, -1.5,
                "Rodas de Britagem (Crushing Wheels)",
                "Processamento avançado de minérios e subprodutos",
                [
                    "Um par de Crushing Wheels tritura minério em volume. Rende Crushed Ore, sobras úteis e um pouco de experiência.",
                    "Faça as rodas em Mechanical Crafters. Coloque-as com um bloco de vão, girando uma contra a outra, e jogue o minério por cima. Um funil ou esteira recolhe embaixo.",
                    "Passe o Crushed Ore pela água de um Encased Fan para obter pepitas e um subproduto. Se os itens não entram, uma das rodas gira ao contrário.",
                ],
                [make_item_task("cr_crushing", "create:crushing_wheel", 2)],
                deps=["cr_brass_age"],
                rewards=[make_xp_reward("cr_crushing", 125)],
            ),
            quest(
                "cr_steam", 10, 1.5,
                "Motor a Vapor (Steam Engine)",
                "Água, calor e tamanho em equilíbrio",
                [
                    "O Steam Engine entrega muito mais SU que a água e cresce com a caldeira. É o motor das fábricas grandes do Create.",
                    "Empilhe pelo menos 4 Fluid Tanks sobre calor, mantenha água entrando por bomba e encaixe o motor na lateral. Um Shaft no motor cria a saída.",
                    "Olhe a caldeira com os óculos: o nível é limitado pelo menor valor entre água, calor e tamanho. Suba só o que estiver baixo. Cada nível a mais sustenta outro motor a plena carga.",
                ],
                [make_item_task("cr_steam", "create:steam_engine")],
                deps=["cr_brass_age"],
                rewards=[make_xp_reward("cr_steam", 150), make_item_reward("cr_steam", "create:fluid_tank", 4)],
            ),
            quest(
                "cr_schematicannon", 8, 2.5,
                "Schematicannon · Construção Automatizada & Blueprints",
                "Use as plantas prontas do pack ou grave as suas",
                [
                    "O Schematicannon lê uma planta e a constrói bloco por bloco. A Schematic Table grava o arquivo em um Empty Schematic.",
                    "O pack já traz plantas próprias na pasta schematics, de casas e galpões a cascos de veículos. O arquivo Ascension - Plantas.txt lista cada uma, com materiais e cuidados.",
                    "Posicione o holograma, encoste no canhão baús com os blocos e abasteça de pólvora. Se ele parar, a tela diz qual bloco está faltando. Confira o terreno antes de disparar.",
                ],
                [
                    make_item_task("cr_cannon", "create:schematicannon"),
                    make_item_task("cr_stable", "create:schematic_table"),
                ],
                deps=["cr_brass_age"],
                rewards=[make_xp_reward("cr_schematicannon", 100), make_item_reward("cr_schematicannon", "minecraft:gunpowder", 16)],
                optional=True,
            ),
        ],
    }

    ch_log = {
        "filename": "create_logistica_trens_energia",
        "title": "Create · Logística, Trens, Petróleo & FE",
        "subtitle": "Esteiras, Packagers, trens Steam 'n' Rails, Diesel/TFMG e Eletricidade",
        "icon": "create:track",
        "quests": [
            quest(
                "crl_belts", 0, 0,
                "Esteiras, Funis e Calhas",
                "Movimente itens entre máquinas sem usar tubos externos",
                [
                    "Esteiras transportam itens à vista de todos, e funis fazem a ponte com baús e máquinas. É a logística mais barata do Create.",
                    "Clique com o Belt Connector em dois Shafts alinhados e dê rotação a um deles. O Andesite Funnel puxa ou empurra conforme o lado; inverta com a Wrench.",
                    "Item parado na ponta quer um destino. Para descer, use Chutes; para separar por tipo, espere pelos funis de latão.",
                ],
                [
                    make_item_task("crl_belt", "create:belt_connector", 2),
                    make_item_task("crl_funnel", "create:andesite_funnel", 2),
                ],
                rewards=[make_xp_reward("crl_belts", 60), make_item_reward("crl_belts", "create:chute", 4)],
            ),
            quest(
                "crl_logistics6", 2, 0,
                "Logística Create 6: Packagers & Frogports",
                "Envie caixas endereçadas por correntes aéreas",
                [
                    "Em vez de uma esteira para cada produto, o Create 6 põe tudo em caixas com endereço. O Packager embala, e o Package Frogport despacha e recebe.",
                    "Encoste o Packager em um baú, dê redstone e veja a caixa sair. O Frogport trabalha perto de um Chain Conveyor e entrega no inventário abaixo dele.",
                    "Dê nomes curtos e únicos aos destinos. Caixa rodando sem parar na corrente não encontrou ninguém com o endereço escrito nela.",
                ],
                [
                    make_item_task("crl_pkg", "create:packager"),
                    make_item_task("crl_frog", "create:package_frogport"),
                ],
                deps=["crl_belts"],
                rewards=[make_xp_reward("crl_logistics6", 100), make_item_reward("crl_logistics6", "create:chain_conveyor", 2)],
            ),
            quest(
                "crl_trains", 4, -1.5,
                "Ferrovia Create & Steam 'n' Rails",
                "Transporte grandes volumes entre biomas e dimensões",
                [
                    "Uma ferrovia básica pede trilhos, uma estação e controles. Com isso já dá para dirigir.",
                    "Coloque a estação junto do trilho, crie o trem na tela dela e monte bogeys e vagões. Prenda tudo com Super Glue e deixe os controles voltados para a frente.",
                    "O trem só desmonta em estação, então planeje uma perto da oficina. Horários, sinais e carga automática estão no capítulo Create · Trens, Ferrovias & Steam 'n' Rails.",
                ],
                [
                    make_item_task("crl_track", "create:track", 16),
                    make_item_task("crl_station", "create:track_station"),
                    make_item_task("crl_controls", "create:controls"),
                ],
                deps=["crl_logistics6"],
                rewards=[make_xp_reward("crl_trains", 125), make_item_reward("crl_trains", "railways:blue_conductor_cap", 1)],
            ),
            quest(
                "crl_electric", 4, 1.5,
                "Eletricidade Create (Crafts & Additions)",
                "Converta SU ↔ FE com Alternator e Electric Motor",
                [
                    "O Alternator transforma rotação em FE. O Electric Motor faz a volta: gasta FE e gira no RPM escolhido.",
                    "O Alternator começa a gerar com 32 RPM e rende mais quanto mais rápido. No motor, ajuste a velocidade no painel de trás e confira o consumo antes de aumentar.",
                    "O Alternator também vale como Rota A da Era III. Não ligue um ao outro esperando energia grátis: a conversão perde. Use o motor onde não há água nem vapor, e o Alternator onde sobra rotação.",
                ],
                [
                    make_item_task("crl_alt", "createaddition:alternator"),
                    make_item_task("crl_motor", "createaddition:electric_motor"),
                ],
                deps=["crl_belts"],
                rewards=[make_xp_reward("crl_electric", 100), make_item_reward("crl_electric", "createaddition:copper_spool", 4)],
            ),
            quest(
                "crl_diesel_tfmg", 6, 1.5,
                "Petróleo, Diesel & Indústria Pesada (Diesel Gen / TFMG)",
                "Perfure petróleo, destile combustível e rode motores a combustão",
                [
                    "Motores a combustão levam muita força a lugares sem água. O caminho mais curto é o Diesel Engine, abastecido por cano.",
                    "Sem petróleo por perto? Biodiesel e etanol saem de plantas e também movem o motor. Com petróleo, Diesel Generators resolve o refino simples e TFMG abre a petroquímica pesada.",
                    "Um sinal de redstone desliga o motor. O capítulo de petróleo explica como achar o chunk certo, montar o Pumpjack e destilar.",
                ],
                [make_item_task("crl_diesel", "createdieselgenerators:diesel_engine")],
                deps=["crl_electric"],
                rewards=[make_xp_reward("crl_diesel_tfmg", 125), make_table_reward("crl_diesel_tfmg", "pecas_engenharia", "random")],
                optional=True,
            ),
            quest(
                "crl_jetpack_loader", 6, -1.5,
                "Jetpack a Ar e Power Loader",
                "Mobilidade na fábrica e carregamento cinético de chunks",
                [
                    "O jetpack do Create voa com ar comprimido, abastecido em rotação como um Backtank. É ótimo para erguer fábricas altas.",
                    "Pule para subir e agache para descer. G liga ou desliga o motor e H ativa o modo de pairar. Fique de olho no ar antes de sair da borda.",
                    "O Power Loader mantém chunks carregados enquanto recebe rotação e avisa por comparador quando está ativo. Use poucos: cada um pesa no servidor.",
                ],
                [make_item_task("crl_jetpack", "create_jetpack:jetpack")],
                deps=["crl_trains"],
                rewards=[make_xp_reward("crl_jetpack_loader", 100)],
                optional=True,
            ),
        ],
    }

    ch_aero = {
        "filename": "create_aeronautics_offroad",
        "title": "Aeronautics & Offroad · Aviação e Veículos",
        "subtitle": "Construa dirigíveis, aviões, helicópteros e veículos 4x4 com física real (Sable)",
        "icon": "aeronautics:andesite_propeller",
        "quests": [
            quest(
                "aero_intro", 0, 0,
                "Física Real com Sable & AeroClaims",
                "Como funcionam veículos montados no Project Ascension",
                [
                    "Aeronautics, Offroad e Deep Seas transformam blocos em veículos com física: massa, centro de gravidade, empuxo e atrito. O motor por trás disso é o Sable.",
                    "Por isso, um carro alto capota e um avião pesado de um lado gira. O AeroClaims estende aos veículos a proteção de terreno da sua equipe.",
                    "Não leve um veículo montado por um portal comum: essa travessia não foi testada no pack. Para trocar de planeta, use os foguetes do Ad Astra e monte o veículo no destino.",
                ],
                [make_checkmark_task("aero_intro", "Entendi a física Sable e o AeroClaims")],
                rewards=[make_xp_reward("aero_intro", 50)],
                icon="aeronautics:aviators_goggles", shape="octagon",
            ),
            quest(
                "aero_goggles_prop", 2, -1.5,
                "Óculos de Aviador e Hélices (Propellers)",
                "Empuxo aéreo acionado pela sua rotação Create",
                [
                    "Aviator's Goggles mostram os mesmos dados dos óculos de engenheiro, em um visual de piloto. A Andesite Propeller é a hélice pronta mais simples.",
                    "Ligue a hélice a um motor embarcado, como Electric Motor, diesel ou Portable Engine. Mais RPM dá mais empuxo; inverter a rotação empurra para o outro lado.",
                    "Olhe a hélice com os óculos para ler empuxo e fluxo de ar. A força diminui com a altitude, então deixe margem de potência.",
                ],
                [
                    make_item_task("aero_goggles", "aeronautics:aviators_goggles"),
                    make_item_task("aero_prop", "aeronautics:andesite_propeller"),
                ],
                deps=["aero_intro"],
                rewards=[make_xp_reward("aero_goggles_prop", 100), make_item_reward("aero_goggles_prop", "create:white_seat", 1)],
            ),
            quest(
                "aero_airship", 4, -1.5,
                "Primeiro Dirigível: Envelope e Queimador",
                "Sustentação com balão de ar quente",
                [
                    "O dirigível é o melhor primeiro veículo voador: sobe com ar quente, paira e pousa em qualquer clareira.",
                    "Feche um volume com blocos de Envelope, sem frestas, e ponha o Adjustable Burner embaixo. O sinal de redstone controla o ar quente.",
                    "O balão enche de cima para baixo, e o tamanho dele limita a sustentação. Se não sobe, aumente o volume ou tire peso. Teste sobre água ou campo aberto.",
                ],
                [
                    make_item_task("aero_env", "aeronautics:white_envelope", 8),
                    make_item_task("aero_burner", "aeronautics:adjustable_burner"),
                ],
                deps=["aero_goggles_prop"],
                rewards=[make_xp_reward("aero_airship", 125), make_table_reward("aero_airship", "kit_exploracao", "random")],
            ),
            quest(
                "aero_gyro", 6, -1.5,
                "Voo Ágil: Gyroscopic Propeller Bearing & Levitite",
                "Avance para helicópteros, aviões rápidos e naves avançadas",
                [
                    "O Gyroscopic Propeller Bearing inclina a própria hélice para mantê-la apontada para cima. É a peça que faz um helicóptero parar de rodopiar.",
                    "Monte-o sobre o centro de massa. Redstone zera a inclinação quando você não quer a correção. Virado para baixo, ele estabiliza estruturas pesadas no topo.",
                    "Levitite é outra opção de sustentação: segura o peso, mas não faz subir sozinho. Antes de sair do servidor, pouse em terreno plano e corte o empuxo.",
                ],
                [make_item_task("aero_gyro", "aeronautics:gyroscopic_propeller_bearing")],
                deps=["aero_airship"],
                rewards=[make_xp_reward("aero_gyro", 150)],
                optional=True,
            ),
            quest(
                "offroad_wheels", 2, 1.5,
                "Offroad · Rodas, Suspensão e Veículos 4x4",
                "Suspensão, tração e carga por terra",
                [
                    "Rodas do Offroad têm suspensão e atrito reais. Cada Wheel Mount recebe um pneu e a rotação que move o carro.",
                    "Monte quatro suportes em pares, leve a rotação do motor até eles e clique com o pneu. Motor e carga devem ficar baixos, entre os eixos.",
                    "Redstone por cima do suporte freia; pela lateral, vira a roda para aquele lado. Se patinar em subida, reduza a carga antes de trocar o motor.",
                ],
                [
                    make_item_task("off_tire", "offroad:tire", 4),
                    make_item_task("off_mount", "offroad:wheel_mount", 4),
                ],
                deps=["aero_intro"],
                rewards=[make_xp_reward("offroad_wheels", 100), make_item_reward("offroad_wheels", "create:shaft", 8)],
            ),
            quest(
                "offroad_bore", 4, 1.5,
                "Máquina Tuneladora Offroad",
                "Combine pneus pesados com Borehead Bearing e Rockcutting Wheel",
                [
                    "O Borehead Bearing gira uma cabeça de Rockcutting Wheels e abre túneis largos. Combina com ferrovias e estradas em montanha.",
                    "As rodas de corte grudam umas nas outras sem cola. Inclua um baú ou vault na cabeça: é nele que os blocos quebrados vão parar.",
                    "Quanto mais blocos ao mesmo tempo, mais devagar ela avança. Divida a área em dois bearings ou aumente a rotação. Sem armazenamento, ela não perfura.",
                ],
                [make_item_task("off_bore", "offroad:borehead_bearing")],
                deps=["offroad_wheels"],
                rewards=[make_xp_reward("offroad_bore", 125)],
                optional=True,
            ),
            quest(
                "aero_flight_check", 6, 0.0,
                "Checklist de Pilotagem e Primeira Expedição",
                "Valide decolagem, curva, pouso e retorno à base",
                [
                    "Faça uma volta completa com o seu primeiro veículo: sair da base, cumprir um trajeto, parar e retornar inteiro. Vale carro, barco ou aeronave.",
                    "Leve combustível para o dobro da distância e anote as coordenadas do ponto de parada. Uma Waystone portátil evita a caminhada se algo quebrar.",
                    "Depois, liste o que incomodou: curva larga, freio fraco, subida lenta. Corrija uma coisa por vez e repita o mesmo trajeto.",
                ],
                [make_checkmark_task("aero_flight_check", "Realizei meu primeiro teste de pilotagem com sucesso")],
                deps=["aero_intro"],
                rewards=[make_xp_reward("aero_flight_check", 100), make_table_reward("aero_flight_check", "kit_exploracao", "random")],
                icon="minecraft:spyglass", shape="diamond", optional=True,
            ),
        ],
    }

    ch_sea = {
        "filename": "create_deep_seas",
        "title": "Deep Seas & High Seas · Navios e Submarinos",
        "subtitle": "Embarcações de superfície, casco pressurizado, lastro, sonar e oxigênio marinho",
        "icon": "create_submarine:command_sub",
        "quests": [
            quest(
                "sea_highseas", 0, -1.5,
                "High Seas · Leme e Âncora",
                "As duas peças que fazem um barco obedecer",
                [
                    "Um barco começa por leme e âncora. O Rudder diz onde fica a popa e guia a curva; a Anchor segura o casco no lugar.",
                    "Monte um casco leve, com o leme atrás e abaixo da linha da água. A recompensa traz quatro velas para a primeira viagem.",
                    "Ligue a âncora a um Rope Winch com cabo de aço e baixe-a até tocar o fundo. Sem isso, o barco pode derivar enquanto você mergulha.",
                ],
                [
                    make_item_task("sea_rudder", "create_high_seas:rudder"),
                    make_item_task("sea_anchor", "create_high_seas:anchor"),
                ],
                rewards=[make_xp_reward("sea_highseas", 75), make_item_reward("sea_highseas", "create_high_seas:white_sail", 4)],
            ),
            quest(
                "sea_diving_gear", 0, 1.5,
                "Equipamento de Mergulho",
                "Proteja o corpo e enxergue a pressão no casco",
                [
                    "O Diving Chestplate protege da pressão e as Pressure Goggles mostram onde o casco sofre mais.",
                    "O peitoral é uma parte do traje. Sem capacete, calças e botas, a pressão começa a ferir depois de 120 m. O Space Suit do Ad Astra não substitui nenhuma dessas peças.",
                    "Use os óculos na superfície: eles mostram em vermelho os blocos que vão rachar primeiro. Reforce-os antes do mergulho.",
                ],
                [
                    make_item_task("sea_dive_chest", "create_submarine:diving_chestplate"),
                    make_item_task("sea_goggles", "create_submarine:pressure_goggles"),
                ],
                rewards=[make_xp_reward("sea_diving_gear", 100)],
            ),
            quest(
                "sea_sub_core", 2.5, 0.0,
                "Coração do Submarino: Comando, Hélice e Lastro",
                "Os três subsistemas para submergir, navegar e voltar à superfície",
                [
                    "Um submarino precisa de comando, lastro e propulsão. Com essas três partes ele desce, anda e volta.",
                    "O Command Sub é o computador de bordo: nele você marca profundidade e velocidade. Os Ballast Tanks enchem de água para descer e esvaziam para subir.",
                    "A Submarine Propeller recebe rotação de um motor a bordo. Ligue tanques, bomba e Ballast Vent antes do teste, porque sem a válvula a água não entra nem sai.",
                    "Feche a cabine por completo e faça a entrada por uma câmara dupla. Um bloco fraco no casco decide a profundidade máxima.",
                ],
                [
                    make_item_task("sea_cmd", "create_submarine:command_sub"),
                    make_item_task("sea_ballast", "create_submarine:ballast_tank", 2),
                    make_item_task("sea_prop", "create_submarine:submarine_propeller"),
                ],
                deps=["sea_highseas", "sea_diving_gear"],
                min_required_dependencies=1,
                rewards=[make_xp_reward("sea_sub_core", 150), make_item_reward("sea_sub_core", "create_submarine:ballast_vent", 2)],
                shape="gear", size=1.15,
            ),
            quest(
                "sea_oxygen_sonar", 5.0, 0.0,
                "Suporte de Vida: Oxigênio, Sonar e Barômetro",
                "Respire no abismo e enxergue o relevo submarino",
                [
                    "Três instrumentos separam um passeio de uma expedição: ar para respirar, sonar para enxergar e barômetro para saber quando parar.",
                    "O Oxygene Diffuser espalha oxigênio feito por um Electrolyzer e só liga com redstone. O Sonar desenha o fundo, rochas e outras naves.",
                    "O Barometer compara a pressão atual com o limite do bloco mais fraco. Suba quando os dois se aproximarem, sem esperar o alarme.",
                    "O Diffuser também entra na receita do Catalisador Abissal. Guarde dois se você não encontrar o item em tesouros do mar.",
                ],
                [
                    make_item_task("sea_oxy", "create_submarine:oxygene_diffuser"),
                    make_item_task("sea_sonar", "create_submarine:sonar"),
                    make_item_task("sea_baro", "create_submarine:barometer"),
                ],
                deps=["sea_sub_core"],
                rewards=[make_xp_reward("sea_oxygen_sonar", 150), make_table_reward("sea_oxygen_sonar", "kit_exploracao", "random")],
            ),
            quest(
                "sea_expedition_check", 7.5, 0.0,
                "Teste de Profundidade e Expedição Abissal",
                "Mergulhe, localize uma ruína submersa e retorne à superfície",
                [
                    "Desça com submarino ou traje, visite uma estrutura submersa e volte à superfície com tudo o que levou.",
                    "Marque a doca no mapa e deixe luz ou boia no ponto de saída. Uma Decompression Chamber permite sair e entrar debaixo d'água sem inundar a cabine.",
                    "Em pane, esvazie o lastro primeiro e procure o defeito na superfície.",
                    "Próximo passo: o capítulo de oceanos, onde o Catalisador Abissal vira Liga de Pressão.",
                ],
                [make_checkmark_task("sea_expedition_check", "Completei um mergulho de teste e retorno com sucesso")],
                deps=["sea_oxygen_sonar"],
                rewards=[make_xp_reward("sea_expedition_check", 125)],
                icon="ascension:abyssal_catalyst", shape="diamond", optional=True,
            ),
        ],
    }

    return [ch_kin, ch_log, ch_aero, ch_sea]
