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
                    "Objetivo: fabricar uma Wrench (create:wrench) e os Engineer's Goggles (create:goggles).",
                    "Por quê: a Wrench gira, desmonta instantaneamente (Shift + clique direito) e ajusta máquinas do Create sem quebrá-las. Os Óculos de Engenheiro revelam SU, RPM e nível de fluidos ao olhar para qualquer máquina!",
                    "Dica Ponder: segure 'W' sobre quase qualquer bloco do Create no inventário ou JEI para assistir à animação interativa (Ponder) direto dentro do jogo!"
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
                    "Objetivo: fabricar uma Water Wheel ou Large Water Wheel (create:large_water_wheel).",
                    "Como instalar: posicione a roda e faça água corrente fluir ao redor das pás na mesma direção para gerar rotação contínua. A Large Water Wheel gera o dobro de capacidade de SU (512 SU) a metade do RPM (4 RPM).",
                    "Diagnóstico: use Shafts e Gearboxes para transmitir a rotação. Se a roda parar, confira se a água realmente está fluindo (não apenas blocos parados sem correnteza)."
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
                    "Objetivo: fabricar Cogwheel, Large Cogwheel, Gearbox e um Stressometer (create:stressometer).",
                    "Regra de transmissão: ligar uma Large Cogwheel (engrenagem grande) a uma Small Cogwheel (engrenagem pequena) DOBRA o RPM — mas também DOBRA o consumo de SU das máquinas ligadas depois dela!",
                    "Diagnóstico: olhe para o Stressometer com Engineer's Goggles para ver a barra de uso (ex.: 192 / 512 SU). Se passar de 100%, a linha entra em 'Overstressed' — adicione mais fontes de energia ou reduza a marcha."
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
                "Produza chapas metálicas com rendimento 1:1",
                [
                    "Objetivo: fabricar a Mechanical Press (create:mechanical_press).",
                    "Como montar: coloque a prensa 2 blocos acima de um Depot (ou esteira) ou 2 blocos acima de um Basin (para compactação). Conecte um Shaft lateralmente e jogue lingotes de ferro, cobre ou ouro embaixo para obter chapas (Sheets/Plates).",
                    "Próximo passo: combine a prensa com um Mechanical Mixer para criar ligas como Latão."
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
                    "Objetivo: montar Mechanical Mixer (create:mechanical_mixer), Basin (create:basin) e Blaze Burner (create:blaze_burner).",
                    "Como capturar um Blaze: leve um Empty Blaze Burner ao Nether e clique com o botão direito em um Blaze (ou em um spawner de Blaze). Coloque o Blaze Burner logo abaixo do Basin e alimente-o com carvão/madeira.",
                    "Atenção ao RPM: o Mechanical Mixer exige no mínimo 30 RPM para girar! Use uma redução inversa (Large → Small Cogwheel) para acelerar sua Water Wheel."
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
                    "Objetivo: fabricar Brass Casing (create:brass_casing) e um Deployer (create:deployer).",
                    "Por quê: o Latão libera máquinas inteligentes do Create — filtros exatos no Brass Funnel, o braço mecânico (Mechanical Arm) e o Deployer, que simula cliques de jogador para montar Precision Mechanisms e circuitos complexos.",
                    "Dica: o Brass Casing também é ingrediente da Rota A do Conjunto Mecânico (Era II)."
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
                    "Objetivo: fabricar um par de Crushing Wheels (create:crushing_wheel) usando Mechanical Crafters (21 blocos em formato circular).",
                    "Como instalar: posicione as duas rodas com 1 bloco de espaço entre elas, girando EM DIREÇÕES OPOSTAS para dentro (a seta do meio puxa os itens para baixo). Jogue minérios brutos por cima para gerar Crushed Ore + XP nuggets!",
                    "Dica: lave Crushed Ore atrás de um Encased Fan com água (Bulk Washing) para extrair pepitas extras e subprodutos raros."
                ],
                [make_item_task("cr_crushing", "create:crushing_wheel", 2)],
                deps=["cr_brass_age"],
                rewards=[make_xp_reward("cr_crushing", 125)],
            ),
            quest(
                "cr_steam", 10, 1.5,
                "Turbina a Vapor (Steam Engine)",
                "Milhares de SU compactos para megafábricas",
                [
                    "Objetivo: fabricar um Steam Engine (create:steam_engine).",
                    "Como montar: construa um tanque de Fluid Tanks (ex.: 2x2x3 ou 3x3x4) sobre Blaze Burners, bombeie água continuamente com Mechanical Pumps e encaixe Steam Engines + Shafts nas laterais da caldeira.",
                    "Diagnóstico: use os Óculos de Engenheiro para verificar o nível de água, calor e tamanho da caldeira. Um boiler nível 9 gera mais de 147.000 SU!"
                ],
                [make_item_task("cr_steam", "create:steam_engine")],
                deps=["cr_brass_age"],
                rewards=[make_xp_reward("cr_steam", 150), make_item_reward("cr_steam", "create:fluid_tank", 4)],
            ),
            quest(
                "cr_schematicannon", 8, 2.5,
                "Schematicannon · Construção Automatizada & Blueprints",
                "Salve ou use os 5 schematics prontos do Project Ascension!",
                [
                    "Objetivo: fabricar uma Schematicannon (create:schematicannon) e uma Schematic Table (create:schematic_table).",
                    "Como usar: capture uma construção com Schematic And Quill ou selecione um dos 5 blueprints originais já incluídos na pasta schematics/ (Casa Starter, Galpão Industrial, Hangar de Aeronaves, Doca Costeira e Laboratório Científico) na Schematic Table!",
                    "Posicione o holograma no mundo, coloque a Schematicannon ao lado com pólvora e um baú com os blocos necessários — o canhão constrói tudo bloco por bloco."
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
                    "Objetivo: fabricar Belt Connector (create:belt_connector), Andesite Funnel (create:andesite_funnel) e Chute (create:chute).",
                    "Como montar: clique com o Belt Connector em dois Shafts paralelos e alinhados (na horizontal ou a 45°). Encaixe Funnels em baús/máquinas para puxar ou empurrar itens na direção da seta (inverta com Wrench)."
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
                    "Objetivo: experimentar o sistema nativo de logística do Create 6 — Packager (create:packager), Chain Conveyor (create:chain_conveyor) e Package Frogport (create:package_frogport).",
                    "Por quê: em vez de cruzar dezenas de esteiras, o Packager embala itens com endereço e o Frogport despacha e recebe pacotes por correntes suspensas entre salas inteiras da fábrica!",
                    "Dica: segure 'W' sobre o Packager e o Frogport para ver o Ponder animado."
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
                    "Objetivo: montar uma ferrovia básica com Train Track (create:track), Train Station (create:track_station) e Train Controls (create:controls).",
                    "Como funciona: coloque a Train Station ao lado do trilho, clique em 'Create New Train', monte bogeys, vagões com baús/tanques e um Train Controls virado para frente, e clique em 'Assemble Train'.",
                    "Bônus Steam 'n' Rails: pesquise '@railways' no JEI para trilhos largos/estreitos, acopladores (Track Coupler), chaminés e chapéus de maquinista (Conductor Cap) que automatizam horários!"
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
                    "Objetivo: fabricar o Alternator (createaddition:alternator) e o Electric Motor (createaddition:electric_motor).",
                    "Uso duplo: o Alternator transforma força cinética (SU) em energia elétrica (FE); o Electric Motor faz o oposto — consome FE da sua rede elétrica para girar linhas do Create exatamente no RPM que você ajustar!",
                    "Dica: use Modular Accumulator e Connectors para distribuir energia por cabos aéreos."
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
                    "Objetivo: iniciar extração/refino de petróleo com Create: Diesel Generators (createdieselgenerators:pumpjack_head / diesel_engine) ou TFMG (tfmg:pumpjack_base / steel_distillation_controller).",
                    "Por quê: oferece motores compactos de alto torque (SU), combustíveis refinados (diesel/gasolina/biodiesel) e concreto industrial para fábricas e pistas de pouso.",
                    "Dica JEI: pesquise '@createdieselgenerators' para biodiesel vegetal rápido ou '@tfmg' para refinaria petroquímica completa."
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
                    "Objetivo: conhecer o Create Jetpack (create_jetpack:jetpack) e o Create Power Loader (create_power_loader:andesite_chunk_loader).",
                    "Jetpack: usa ar pressurizado (carregado em Backtank no Create) — ótimo para construir fábricas altas e hangares!",
                    "Power Loader: um carregador de chunk que exige rotação constante (SU) para manter uma área ativa (lembre-se de moderar o número de chunk loaders em servidores)."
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
                    "Objetivo: entender as regras de construção e proteção de veículos físicos.",
                    "Como funciona: Create Aeronautics, Offroad e Deep Seas montam estruturas reais de blocos em sublevels físicos (motor Rapier/Sable) — ou seja, seu avião, carro ou barco tem massa, centro de gravidade e empuxo de verdade!",
                    "Proteção em equipe: o mod AeroClaims está configurado para respeitar os claims do FTB Chunks e equipes do FTB Teams.",
                    "Atenção importante: veículos físicos (Sable) operam na dimensão onde foram construídos — NÃO tente atravessar portais dimensionais com um veículo montado; construa ou use foguetes Ad Astra para trocar de planeta."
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
                    "Objetivo: fabricar Aviator's Goggles (aeronautics:aviators_goggles) e uma Andesite Propeller (aeronautics:andesite_propeller).",
                    "Como funciona: a hélice conectada a uma fonte de rotação (ex.: motor a vapor, Electric Motor ou motor a diesel embarcado) gera empuxo proporcional à velocidade e ao tamanho das pás.",
                    "Dica Ponder: segure 'W' sobre os blocos do Aeronautics para visualizar a orientação do empuxo e o posicionamento correto dos controles!"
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
                "Sustentação segura com balão de ar quente (Envelope + Burner)",
                [
                    "Objetivo: fabricar envelopes de dirigível (aeronautics:white_envelope) e um Adjustable Burner (aeronautics:adjustable_burner).",
                    "Por quê: um dirigível (airship) é a aeronave mais fácil e segura para começar! O envelope fornece sustentação para cima conforme o queimador aquece o ar, permitindo pairar, pousar em qualquer clareira e carregar baús de expedição.",
                    "Dica de equilíbrio: mantenha o centro de massa simétrico (mesmo peso à esquerda e à direita) e teste o primeiro voo em um terreno aberto ou sobre água."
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
                    "Objetivo: fabricar o Gyroscopic Propeller Bearing (aeronautics:gyroscopic_propeller_bearing).",
                    "Por quê: permite inclinação controlada e manobras responsivas para helicópteros (excelentes para cavernas grandes, ilhas e o Projeto Genesis) e aeronaves de alta velocidade.",
                    "Dica de save/reopen: sempre estacione ou pouse em local plano e desligue o empuxo antes de desconectar do servidor."
                ],
                [make_item_task("aero_gyro", "aeronautics:gyroscopic_propeller_bearing")],
                deps=["aero_airship"],
                rewards=[make_xp_reward("aero_gyro", 150)],
                optional=True,
            ),
            quest(
                "offroad_wheels", 2, 1.5,
                "Offroad · Rodas, Suspensão e Veículos 4x4",
                "Caminhões de carga, jipes de safári e escavadeiras móveis",
                [
                    "Objetivo: fabricar pneus (offroad:tire) e suportes de roda (offroad:wheel_mount).",
                    "Como montar: conecte os Wheel Mounts ao chassi com transmissão de rotação (Shafts/Gearboxes ligados a um motor embarcado) e instale um assento/controle de direção. Pneus maiores (Large Tire / Monstrous Tire) sobem terrenos acidentados com facilidade!",
                    "Uso recomendado: expedições por estradas entre bases, transporte de carga pesada e safári no seu parque do Projeto Genesis."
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
                    "Objetivo: conhecer o Borehead Bearing (offroad:borehead_bearing) e a Rockcutting Wheel (offroad:rockcutting_wheel).",
                    "Por quê: permite montar uma tuneladora sobre rodas para abrir túneis ferroviários ou rodovias inteiras através de montanhas!",
                    "Dica: instale baús ou vaults no chassi com funis para coletar automaticamente toda a pedra escavada."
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
                    "Objetivo (confirmação manual honesta): após montar seu primeiro carro, barco ou aeronave, realize uma volta completa saindo da base, pousando/estacionando e retornando inteiro.",
                    "Dica de segurança: leve sempre uma Waystone ou coordenadas anotadas no Xaero's Map e combustível/carvão reserva para a viagem de volta!"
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
                "High Seas · Seu Primeiro Barco a Vela ou Motor",
                "Cruze oceanos, ilhas e navios piratas do Seven Seas",
                [
                    "Objetivo: fabricar uma vela (create_high_seas:white_sail) ou motor naval (create_high_seas:boat_engine) e um leme (create_high_seas:rudder).",
                    "Por quê: antes dos submarinos da Era IV–V, barcos de superfície são ideais para explorar arquipélagos, naufrágios, vilas costeiras e navios do When Dungeons Arise: Seven Seas.",
                    "Dica: leve uma Âncora (create_high_seas:anchor) para fundear o navio sem que ele derive enquanto você mergulha."
                ],
                [
                    make_item_task("sea_rudder", "create_high_seas:rudder"),
                    make_item_task("sea_anchor", "create_high_seas:anchor"),
                ],
                rewards=[make_xp_reward("sea_highseas", 75), make_item_reward("sea_highseas", "create_high_seas:white_sail", 4)],
            ),
            quest(
                "sea_diving_gear", 0, 1.5,
                "Equipamento de Mergulho (Deep Seas vs Ad Astra)",
                "Proteção individual para reparos externos e exploração",
                [
                    "Objetivo: fabricar o Diving Chestplate (create_submarine:diving_chestplate) e Pressure Goggles (create_submarine:pressure_goggles).",
                    "Atenção fundamental: o oxigênio e a proteção contra pressão do Create Deep Seas são EXCLUSIVOS deste mod — não confunda com o Space Suit do Ad Astra, que serve apenas para o espaço!",
                    "Próximo passo: prepare o casco, tanques de lastro e o posto de comando do seu submarino."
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
                    "Objetivo: fabricar Command Sub (create_submarine:command_sub), Ballast Tank (create_submarine:ballast_tank) e Submarine Propeller (create_submarine:submarine_propeller).",
                    "Como funciona cada peça:",
                    "- Command Sub: painel de controle central do submarino.",
                    "- Ballast Tank + Ballast Vent: enchem de água para afundar e expulsam água para subir.",
                    "- Submarine Propeller: conectada à sua fonte de rotação (SU) embarcada, impulsiona o submarino sob a água.",
                    "Dica de casco: mantenha o interior totalmente vedado com blocos sólidos/janelas resistentes e uma câmara de acesso."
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
                    "Objetivo: fabricar o Oxygene Diffuser (create_submarine:oxygene_diffuser), Sonar (create_submarine:sonar) e Barometer (create_submarine:barometer).",
                    "Por quê: o Oxygene Diffuser mantém a cabine respirável durante mergulhos longos (e também serve na receita craftável de fallback do ascension:abyssal_catalyst!). O Sonar e o Barometer ajudam a evitar colisões no fundo escuro e monitorar a profundidade.",
                    "Diagnóstico: teste imersão, flutuação neutra e retorno à superfície em águas rasas antes de descer para fossas profundas do Deeper Oceans."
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
                    "Objetivo (confirmação manual): realize um mergulho real com seu submarino (ou equipamento de mergulho), verifique vedação/oxigênio, visite uma estrutura oceânica e retorne com segurança.",
                    "Dica de retorno: marque sua doca ou base costeira no Xaero's Map antes de submergir e leve uma Decompression Chamber (create_submarine:decompression_chamber) para expedições extremas.",
                    "Próximo passo: confira o capítulo 'Oceanos · Profundezas, Recifes & Ruínas Submersas' para obter o Catalisador Abissal e a Liga de Pressão."
                ],
                [make_checkmark_task("sea_expedition_check", "Completei um mergulho de teste e retorno com sucesso")],
                deps=["sea_oxygen_sonar"],
                rewards=[make_xp_reward("sea_expedition_check", 125)],
                icon="ascension:abyssal_catalyst", shape="diamond", optional=True,
            ),
        ],
    }

    return [ch_kin, ch_log, ch_aero, ch_sea]
