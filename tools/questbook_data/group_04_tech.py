"""Group 4: Tecnologia, Automação & Endgame (7 chapters)."""
from questbook_lib import (
    make_checkmark_task,
    make_item_reward,
    make_item_task,
    make_table_reward,
    make_xp_reward,
    quest,
)


def build_group_04_tech() -> list[dict]:
    # 1. Energia Industrial (IE, Powah, Extreme Reactors)
    ch_energy = {
        "filename": "tech_energia_reatores",
        "title": "Energia · IE, Powah & Extreme Reactors",
        "subtitle": "Geração elétrica escalável da Era III à Era VI sem risco de radiação",
        "icon": "powah:thermo_generator_basic",
        "quests": [
            quest(
                "en_ie_dynamo", 0, -1.5,
                "Immersive Engineering · Dínamo e Fiação",
                "Geração limpa com rodas d'água e postes de alta tensão",
                [
                    "Objetivo: construir um Kinetic Dynamo (immersiveengineering:dynamo) e bobinas de baixa tensão (immersiveengineering:coil_lv).",
                    "Como montar: conecte até 3 Water Wheels do IE na face frontal do Dynamo e puxe energia usando LV Wire Connectors + LV Wire Coils. Também entra na Rota B do Núcleo Elétrico (Era III)!",
                    "Dica: o Engineer's Manual (livro interno do IE) mostra a montagem em camadas de todos os multiblocos (Coke Oven, Blast Furnace, Crusher, Metal Press)."
                ],
                [
                    make_item_task("en_dyn", "immersiveengineering:dynamo"),
                    make_item_task("en_coil", "immersiveengineering:coil_lv"),
                ],
                rewards=[make_xp_reward("en_ie_dynamo", 80), make_item_reward("en_ie_dynamo", "immersiveengineering:cokebrick", 9)],
            ),
            quest(
                "en_powah_start", 0, 1.5,
                "Powah · Geradores Compactos e Energizing Orb",
                "Do Furnator ao Thermo Generator passivo",
                [
                    "Objetivo: montar o sistema de fabricação do Powah — Energizing Orb (powah:energizing_orb) e pelo menos um Energizing Rod (powah:energizing_rod_basic).",
                    "Como funciona: posicione o Energizing Rod num raio de 4 blocos apontado para o Orb e alimente o Rod com FE. Coloque os ingredientes dentro do Orb (ex.: ferro + ouro → Energized Steel) para avançar pelos tiers Starter → Basic → Hardened → Blazing → Niotic → Spirited → Nitro!",
                    "Dica: o Thermo Generator colocado sobre lava (ou Blazing Crystal Block) com água bombeada gera energia passiva 24h sem consumir combustível."
                ],
                [
                    make_item_task("en_orb", "powah:energizing_orb"),
                    make_item_task("en_rod", "powah:energizing_rod_basic"),
                ],
                rewards=[make_xp_reward("en_powah_start", 100), make_item_reward("en_powah_start", "powah:dielectric_casing", 2)],
            ),
            quest(
                "en_powah_ender", 3, 1.5,
                "Powah · Ender Cell e Cristais Niotic/Spirited",
                "Transporte FE sem fios entre bases e planetas",
                [
                    "Objetivo: fabricar um Ender Cell (powah:ender_cell_basic) e produzir Niotic Crystal (powah:crystal_niotic).",
                    "Como usar o Ender Cell: clique com o botão direito, insira uma Energy Cell do Powah dentro de um canal para aumentar a capacidade da rede sem fio, e conecte outros Ender Cells ou Ender Gates no mesmo canal em qualquer dimensão!",
                    "Progressão: Niotic Crystal entra na Rota B do Controlador Aeroespacial (Era VI) e Spirited Crystal entra na Rota Lunar do Farol Orbital (Era VII)."
                ],
                [
                    make_item_task("en_ecell", "powah:ender_cell_basic"),
                    make_item_task("en_niotic", "powah:crystal_niotic", 2),
                ],
                deps=["en_powah_start"],
                rewards=[make_xp_reward("en_powah_ender", 150)],
            ),
            quest(
                "en_powah_reactor", 6, 1.5,
                "Reator Compacto do Powah",
                "36 blocos que se montam sozinhos em um cubo 3x4x3",
                [
                    "Objetivo: fabricar blocos de Reactor (powah:reactor_starter ou tier superior).",
                    "Como montar: basta colocar 36 blocos no inventário e clicar no chão — o reator se monta automaticamente! Alimente com Uraninite (obrigatório), além de carvão, redstone, água e gelo seco/gelo para multiplicar a eficiência."
                ],
                [make_item_task("en_preactor", "powah:reactor_starter", 4)],
                deps=["en_powah_ender"],
                rewards=[make_xp_reward("en_powah_reactor", 150)],
                optional=True,
            ),
            quest(
                "en_er_reactor", 3, -1.5,
                "Extreme Reactors · Reator Seguro e Escalável",
                "Alta geração de FE sem explosões nem radiação",
                [
                    "Objetivo: fabricar Basic Reactor Controller (bigreactors:basic_reactorcontroller), Basic Reactor Casing e Fuel Rods.",
                    "Como montar o multibloco (mínimo 3x3x3): moldura externa de Reactor Casing, 1 Controller, 1 Access Port (entra Urânio/Yellorium, sai Cyanite), 1 Power Tap (saída FE) e no miolo colunas de Fuel Rods encimadas por Control Rods no teto.",
                    "Dica: preencha o espaço interno ao redor das hastes com refrigerante (água, blocos de diamante ou ferro) e use Control Rods para ajustar a potência. Também entra na Rota B da Era VI!"
                ],
                [
                    make_item_task("en_er_ctrl", "bigreactors:basic_reactorcontroller"),
                    make_item_task("en_er_case", "bigreactors:basic_reactorcasing", 16),
                    make_item_task("en_er_rod", "bigreactors:basic_reactorfuelrod", 2),
                ],
                deps=["en_ie_dynamo"],
                rewards=[make_xp_reward("en_er_reactor", 175), make_table_reward("en_er_reactor", "pecas_engenharia", "random")],
            ),
            quest(
                "en_er_turbine", 6, -1.5,
                "Extreme Reactors · Turbina a Vapor",
                "Transforme vapor do reator em dezenas de milhares de FE/t",
                [
                    "Objetivo: evoluir seu reator para modo ativo (vapor) acoplado a uma Basic Turbine (bigreactors:basic_turbinecontroller).",
                    "Por quê: uma turbina bem ajustada com bobinas de ouro, enderium ou ludicrite extrai muito mais FE por lingote de urânio do que um reator passivo."
                ],
                [make_item_task("en_er_turb", "bigreactors:basic_turbinecontroller")],
                deps=["en_er_reactor"],
                rewards=[make_xp_reward("en_er_turbine", 200)],
                optional=True,
            ),
        ],
    }

    # 2. Mekanism
    ch_mek = {
        "filename": "tech_mekanism",
        "title": "Mekanism · Do Básico à Antimatéria",
        "subtitle": "Infusão metalúrgica, multiplicação de minérios, fissão segura e SPS",
        "icon": "mekanism:metallurgic_infuser",
        "quests": [
            quest(
                "mek_infuser", 0, 0,
                "Metallurgic Infuser · A Porta do Mekanism",
                "Crie Infused Alloy, Steel e Basic Control Circuits",
                [
                    "Objetivo: fabricar um Metallurgic Infuser (mekanism:metallurgic_infuser) e um gerador inicial (Heat Generator ou Wind Generator).",
                    "Como funciona: o slot amarelo (esquerda) recebe o agente infusor (Redstone, Carvão, Diamante ou Obsidiana); o slot vermelho recebe o metal (Ferro, Ósmio ou Alloy). Use a aba 'Side Config' (canto superior esquerdo da GUI) para definir entradas (vermelho), saídas (azul) e Auto-Eject!",
                    "Dica de rendimento: passe Redstone, Carvão e Diamante na Enrichment Chamber para criar Enriched versions — cada unidade rende 8x mais infusão!"
                ],
                [make_item_task("mek_infuser", "mekanism:metallurgic_infuser")],
                rewards=[make_xp_reward("mek_infuser", 80), make_item_reward("mek_infuser", "mekanism:ingot_osmium", 8)],
                shape="gear",
            ),
            quest(
                "mek_ore_2x", 2.5, 0,
                "Duplicação e Triplicação de Minérios",
                "Enrichment Chamber, Crusher e Purification Chamber",
                [
                    "Objetivo: fabricar Enrichment Chamber (mekanism:enrichment_chamber) e Crusher (mekanism:crusher).",
                    "Cadeia 2x (simples): 3 Raw Ore → Enrichment Chamber → 4 Dust → Energized Smelter (fornalha elétrica) = 4 lingotes.",
                    "Cadeia 3x (Purification): Electrolytic Separator (separa Água em Oxigênio + Hidrogênio) → alimente Oxigênio na Purification Chamber → Crusher → Enrichment Chamber → Smelter. O Hidrogênio excedente alimenta o Gas-Burning Generator!",
                    "Dica: instale Speed Upgrades e Energy Upgrades (8 de cada) para acelerar sem drenar sua bateria."
                ],
                [
                    make_item_task("mek_enrich", "mekanism:enrichment_chamber"),
                    make_item_task("mek_crush", "mekanism:crusher"),
                ],
                deps=["mek_infuser"],
                rewards=[make_xp_reward("mek_ore_2x", 100), make_item_reward("mek_ore_2x", "mekanism:alloy_infused", 4)],
            ),
            quest(
                "mek_circuits", 5, 0,
                "Circuitos, Ligas e Fábricas (Tier Installers)",
                "Escale máquinas para processar até 9 itens simultaneamente",
                [
                    "Objetivo: produzir Advanced Control Circuit (mekanism:advanced_control_circuit) e Steel Casing (mekanism:steel_casing).",
                    "Truque prático: em vez de craftar 7 Enrichment Chambers, clique com um Basic/Advanced/Elite/Ultimate Tier Installer diretamente na máquina instalada para transformá-la em uma Factory com 3, 5, 7 ou 9 slots paralelos (ative 'Auto-Sort' na GUI!).",
                    "Progressão: Advanced Control Circuit + Alloy Reinforced + Steel Casing formam a Rota A do Processador Digital (Era IV)."
                ],
                [
                    make_item_task("mek_adv_c", "mekanism:advanced_control_circuit"),
                    make_item_task("mek_scase", "mekanism:steel_casing"),
                ],
                deps=["mek_ore_2x"],
                rewards=[make_xp_reward("mek_circuits", 125), make_table_reward("mek_circuits", "pecas_engenharia", "random")],
            ),
            quest(
                "mek_miner", 5, -2.0,
                "Digital Miner · Mineração Seletiva",
                "Extraia minérios específicos sem destruir a paisagem",
                [
                    "Objetivo: fabricar o Digital Miner (mekanism:digital_miner).",
                    "Como configurar: clique em Config → New Filter → Tag (ex.: 'c:ores/osmium' ou 'c:ores/uranium') ou Mod ID, ajuste o raio (até 32 blocos) e a faixa de altura Y, conecte energia FE e um baú/Ender Chest na saída traseira.",
                    "Dica: o modo Silk Touch gasta mais energia, mas preserva minérios raros para processamento máximo!"
                ],
                [make_item_task("mek_miner", "mekanism:digital_miner")],
                deps=["mek_circuits"],
                rewards=[make_xp_reward("mek_miner", 175)],
                optional=True,
            ),
            quest(
                "mek_fission", 7.5, 0,
                "Reator de Fissão & Segurança Nuclear",
                "Produza vapor, Plutônio e Polônio SEM derreter a base",
                [
                    "Objetivo: montar as peças principais de um Fission Reactor (mekanismgenerators:fission_reactor_casing e fission_fuel_assembly).",
                    "Regras OBRIGATÓRIAS de segurança (nunca ignore!):",
                    "1. Use o mod Just Enough Mekanism Multiblocks (já incluso no cliente!) no JEI para ver o tamanho exato e consumo de água do reator.",
                    "2. Sempre abasteça água em excesso (Sink ou múltiplas Electric Pumps) — se a água acabar, a temperatura sobe e o reator explode espalhando radiação!",
                    "3. Instale um circuito de emergência com 2 Fission Reactor Logic Adapters (Damage/High Temp → SCRAM) para desligar automaticamente antes de qualquer dano.",
                    "4. Armazene Nuclear Waste em Radioactive Waste Barrels e NUNCA quebre tubos ou barris contendo resíduo radioativo!"
                ],
                [
                    make_item_task("mek_fcas", "mekanismgenerators:fission_reactor_casing", 8),
                    make_item_task("mek_ffuel", "mekanismgenerators:fission_fuel_assembly", 2),
                ],
                deps=["mek_circuits"],
                rewards=[make_xp_reward("mek_fission", 250)],
                shape="gear", size=1.15,
            ),
            quest(
                "mek_polonium", 10, 0,
                "Polônio, Turbina Industrial & MekaSuit",
                "Converta Nuclear Waste em Polonium Pellets sob a luz do sol",
                [
                    "Objetivo: processar Nuclear Waste no Solar Neutron Activator (a céu aberto, sob luz solar) → Pressurized Reaction Chamber → Polonium Pellet (mekanism:pellet_polonium).",
                    "Dica: o Polonium é a chave tanto para a armadura modular MekaSuit quanto para a produção de Antimatéria no SPS!"
                ],
                [make_item_task("mek_pol", "mekanism:pellet_polonium")],
                deps=["mek_fission"],
                rewards=[make_xp_reward("mek_polonium", 300)],
            ),
            quest(
                "mek_sps_antimatter", 12.5, 0,
                "SPS · Síntese de Antimatéria (Era IX)",
                "Energia extrema + Polônio = Pellet of Antimatter",
                [
                    "Objetivo: montar o Supercritical Phase Shifter (mekanism:sps_casing) e sintetizar 1 Pellet of Antimatter (mekanism:pellet_antimatter).",
                    "Como alimentar: o SPS consome muita energia (centenas de milhares a milhões de FE/t) — combine sua Fission/Industrial Turbine, um Fusion Reactor do Mekanism (mekanismgenerators:fusion_reactor_controller) ou reatores Powah/Draconic.",
                    "Progressão: entra na Rota A da Matriz Cósmica (Era IX)!"
                ],
                [
                    make_item_task("mek_sps", "mekanism:sps_casing", 4),
                    make_item_task("mek_anti", "mekanism:pellet_antimatter"),
                ],
                deps=["mek_polonium"],
                rewards=[make_xp_reward("mek_sps_antimatter", 500)],
                shape="diamond", size=1.2,
            ),
            quest(
                "mek_mekasuit", 10, -2.0,
                "Armadura Modular MekaSuit",
                "Proteção elétrica com módulos configuráveis (tecla MekaSuit)",
                [
                    "Objetivo: fabricar o MekaSuit Bodyarmor (mekanism:mekasuit_bodyarmor).",
                    "Por quê: absorve dano usando energia FE interna e aceita dezenas de módulos na Modification Station (visão noturna, voo gravitacional, escudo contra radiação, alimentação automática)."
                ],
                [make_item_task("mek_suit", "mekanism:mekasuit_bodyarmor")],
                deps=["mek_polonium"],
                rewards=[make_xp_reward("mek_mekasuit", 250)],
                optional=True,
            ),
        ],
    }

    # 3. Indústria Alternativa (MI, Oritech, Ender IO, PneumaticCraft, Industrial Foregoing)
    ch_alt = {
        "filename": "tech_mi_oritech_enderio",
        "title": "Indústria · MI, Oritech, Ender IO, PNC & IF",
        "subtitle": "Cinco caminhos industriais distintos para fugir da mesmice",
        "icon": "oritech:assembler_block",
        "quests": [
            quest(
                "alt_mi_steam", 0, -2.0,
                "Modern Industrialization · Era do Vapor",
                "Automação contínua por cadeias químicas e mecânicas",
                [
                    "Objetivo: fabricar Forge Hammer (modern_industrialization:forge_hammer), Bronze Boiler e Bronze Macerator.",
                    "Filosofia do MI: diferente de mods que exigem dezenas de upgrades por bloco, o MI recompensa linhas dedicadas onde cada máquina vai acelerando (overclock) conforme trabalha sem parar!",
                    "Dica: use a chave inglesa do MI para girar a face de saída automática (quadrado amarelo) direto para a próxima máquina."
                ],
                [
                    make_item_task("alt_mi_fh", "modern_industrialization:forge_hammer"),
                    make_item_task("alt_mi_bb", "modern_industrialization:bronze_boiler"),
                ],
                rewards=[make_xp_reward("alt_mi_steam", 90)],
            ),
            quest(
                "alt_mi_elec", 2.5, -2.0,
                "Modern Industrialization · Circuitos Eletrônicos e Digitais",
                "Rota B completa das Eras IV e VIII",
                [
                    "Objetivo: avançar da era a vapor para máquinas elétricas e fabricar Electronic Circuit (modern_industrialization:electronic_circuit).",
                    "Progressão: o Electronic Circuit + Advanced Machine Hull libera a Rota B do Processador Digital (Era IV), e o Digital Circuit (modern_industrialization:digital_circuit) libera a Rota B do Núcleo Quântico (Era VIII)!"
                ],
                [make_item_task("alt_mi_ec", "modern_industrialization:electronic_circuit")],
                deps=["alt_mi_steam"],
                rewards=[make_xp_reward("alt_mi_elec", 150)],
            ),
            quest(
                "alt_ori_start", 0, 0.0,
                "Oritech · Máquinas Modulares e Addons",
                "Pulverizer, Foundry, Assembler e entregas por Drones",
                [
                    "Objetivo: fabricar Foundry (oritech:foundry_block) e Assembler (oritech:assembler_block).",
                    "Como funciona o Oritech: máquinas se expandem acoplando Machine Extenders e Addons (velocidade, eficiência, câmara de processamento) ao redor do núcleo. Use o Drone Port (oritech:drone_port_block) para logística aérea automática dentro da fábrica!",
                    "Dica: o Oritech também tem compatibilidade direta com Sable (Oritech Sable Compat já instalado)."
                ],
                [
                    make_item_task("alt_ori_f", "oritech:foundry_block"),
                    make_item_task("alt_ori_a", "oritech:assembler_block"),
                ],
                rewards=[make_xp_reward("alt_ori_start", 100), make_item_reward("alt_ori_start", "oritech:biosteel_ingot", 4)],
            ),
            quest(
                "alt_ori_adv", 2.5, 0.0,
                "Oritech · Atomic Forge e Acelerador de Partículas",
                "Rota C da Era IV e Rota B da Era IX (Heisenberg Compensator)",
                [
                    "Objetivo: fabricar Processing Unit (oritech:processing_unit) e conhecer a linha avançada (Atomic Forge + Particle Accelerator).",
                    "Progressão: o Processing Unit entra na Rota C do Processador Digital (Era IV); no endgame, o Heisenberg Compensator (oritech:heisenberg_compensator) substitui a Antimatéria do Mekanism na Rota B da Matriz Cósmica (Era IX)!"
                ],
                [make_item_task("alt_ori_pu", "oritech:processing_unit")],
                deps=["alt_ori_start"],
                rewards=[make_xp_reward("alt_ori_adv", 150)],
            ),
            quest(
                "alt_eio", 5.5, -1.0,
                "Ender IO · Alloy Smelter, SAG Mill & Conduits",
                "Ligas clássicas e múltiplos conduítes no mesmo bloco",
                [
                    "Objetivo: fabricar Alloy Smelter (enderio:alloy_smelter), SAG Mill (enderio:sag_mill) e Conduit Binder (enderio:conduit_binder).",
                    "Por quê: o Ender IO permite passar energia, itens, fluidos e redstone pelo MESMO espaço de 1 bloco usando conduítes (enderio:conduit), mantendo a fábrica limpa. Double-Layer Capacitors melhoram velocidade e entram na Rota C da Era IV!"
                ],
                [
                    make_item_task("alt_eio_as", "enderio:alloy_smelter"),
                    make_item_task("alt_eio_cb", "enderio:conduit_binder", 8),
                ],
                rewards=[make_xp_reward("alt_eio", 100), make_item_reward("alt_eio", "enderio:double_layer_capacitor", 1)],
            ),
            quest(
                "alt_pnc_start", 0, 2.0,
                "PneumaticCraft · Ar Comprimido e Câmara de Pressão",
                "Engenharia pneumática com segurança contra explosões",
                [
                    "Objetivo: fabricar Air Compressor (pneumaticcraft:air_compressor), Pressure Tubes (pneumaticcraft:pressure_tube) e Pressure Gauge (pneumaticcraft:pressure_gauge).",
                    "Regra de segurança: conecte um Pressure Gauge Tube com fio de redstone ao compressor (ou instale Safety Tube Module) para limitar em ~4,5 bar nos tubos básicos. Construa uma Pressure Chamber (cubo 3x3x3 oco) para fabricar Compressed Iron, transistores e capacitores."
                ],
                [
                    make_item_task("alt_pnc_c", "pneumaticcraft:air_compressor"),
                    make_item_task("alt_pnc_t", "pneumaticcraft:pressure_tube", 8),
                ],
                rewards=[make_xp_reward("alt_pnc_start", 100), make_item_reward("alt_pnc_start", "pneumaticcraft:pressure_gauge", 1)],
            ),
            quest(
                "alt_pnc_pcb", 2.5, 2.0,
                "PneumaticCraft · Placas de Circuito (PCB) & Drones",
                "Litografia UV e automação aérea programável",
                [
                    "Objetivo: fabricar um Printed Circuit Board (pneumaticcraft:printed_circuit_board).",
                    "Fluxo real: destile plástico na Refinery + Thermopneumatic Processing Plant → Empty PCB → exponha na UV Light Box (pneumaticcraft:uv_light_box) → corroa em Etching Acid → monte com transistores/capacitores.",
                    "Progressão: entra na Rota B do Controlador Aeroespacial (Era VI) e libera Drones programáveis!"
                ],
                [make_item_task("alt_pnc_pcb", "pneumaticcraft:printed_circuit_board")],
                deps=["alt_pnc_start"],
                rewards=[make_xp_reward("alt_pnc_pcb", 175)],
            ),
            quest(
                "alt_if_plastic", 5.5, 1.5,
                "Industrial Foregoing · Látex, Plástico & Ore Laser",
                "Extração de látex em árvores, mob farms e mineração a laser",
                [
                    "Objetivo: fabricar Fluid Extractor (industrialforegoing:fluid_extractor), Latex Processing Unit e produzir Plastic (industrialforegoing:plastic).",
                    "Como funciona: coloque o Fluid Extractor encostado em um tronco de Acácia (dá mais látex!) sem precisar de energia; bombeie o Látex + Água na Latex Processing Unit para gerar Tiny Dry Rubber → cozinhe em Plastic.",
                    "Próximo nível: Dissolution Chamber, Mob Crusher e Ore Laser Base (mineração infinita limpa alimentada por FE!)."
                ],
                [
                    make_item_task("alt_if_fe", "industrialforegoing:fluid_extractor"),
                    make_item_task("alt_if_pl", "industrialforegoing:plastic", 4),
                ],
                rewards=[make_xp_reward("alt_if_plastic", 110), make_table_reward("alt_if_plastic", "pecas_engenharia", "random")],
            ),
        ],
    }

    # 4. Redes Digitais (AE2 & Refined Storage) — follows QUESTS.md didactic example!
    ch_net = {
        "filename": "tech_redes_ae2_rs",
        "title": "Redes Digitais · AE2 & Refined Storage",
        "subtitle": "Chega de baús: células, canais, import/export e autocrafting real",
        "icon": "ae2:controller",
        "quests": [
            quest(
                "ae_start", 0, -1.5,
                "AE2 · Certus Quartz, Charger e Inscriber",
                "A base cristalina do Applied Energistics 2",
                [
                    "Objetivo: fabricar Charger (ae2:charger) e Inscriber (ae2:inscriber).",
                    "Como começar: encontre um meteorito do AE2 (use a Meteorite Compass!) para coletar as 4 Inscriber Presses (Calculation, Engineering, Logic e Silicon) e Budding Certus Quartz.",
                    "Dica: carregue Certus Quartz no Charger e jogue Charged Certus + Redstone + Nether Quartz numa poça d'água para formar Fluix Crystals!"
                ],
                [
                    make_item_task("ae_chg", "ae2:charger"),
                    make_item_task("ae_ins", "ae2:inscriber"),
                ],
                rewards=[make_xp_reward("ae_start", 100), make_item_reward("ae_start", "ae2:fluix_crystal", 8)],
            ),
            quest(
                "ae_first_net", 2.5, -1.5,
                "AE2 · Chega de Baús! (Primeira Rede ME)",
                "Energy Acceptor + ME Drive + Storage Cell + Crafting Terminal",
                [
                    "Objetivo: montar sua primeira rede digital funcional do AE2.",
                    "Entenda cada peça (sem confusão):",
                    "- Energy Acceptor (ae2:energy_acceptor): converte FE dos seus geradores em energia AE para a rede.",
                    "- ME Drive (ae2:drive): é o 'gabinete/leitor' — sozinho ele não guarda nada!",
                    "- Storage Cell (ae2:item_storage_cell_4k): é o 'disco rígido' que vai DENTRO do ME Drive. Cada célula guarda até 63 tipos diferentes de itens (então evite jogar ferramentas quebradas/armaduras com NBT único!).",
                    "- Crafting Terminal (ae2:crafting_terminal): tela ligada por Fluix Glass Cable para acessar e craftar direto do estoque.",
                    "Dica JEI: conecte um Storage Bus no seu Storage Controller do Functional Storage para somar todas as gavetas à rede ME!"
                ],
                [
                    make_item_task("ae_ea", "ae2:energy_acceptor"),
                    make_item_task("ae_drv", "ae2:drive"),
                    make_item_task("ae_cell", "ae2:item_storage_cell_4k"),
                    make_item_task("ae_term", "ae2:crafting_terminal"),
                ],
                deps=["ae_start"],
                rewards=[make_xp_reward("ae_first_net", 150), make_item_reward("ae_first_net", "ae2:fluix_smart_cable", 8)],
                shape="gear", size=1.15,
            ),
            quest(
                "ae_channels", 5, -1.5,
                "AE2 · Canais e ME Controller",
                "Saia do limite de 8 canais para redes massivas",
                [
                    "Objetivo: fabricar o ME Controller (ae2:controller) e Smart Cables (ae2:fluix_smart_cable).",
                    "Como funcionam canais: sem Controller, sua rede suporta no máximo 8 dispositivos (canais). Com 1 ME Controller, cada uma das 6 faces libera 32 canais (use Dense Cable saindo do Controller e ramifique com Smart Cables de 8 canais).",
                    "Diagnóstico: olhe para um Smart Cable com o Jade para ver 'Channels: 4 / 8'. Se um terminal ficar offline ('Missing Channel'), puxe uma nova linha de outra face do Controller! Também é a Rota A do Controlador Industrial (Era V)."
                ],
                [
                    make_item_task("ae_ctrl", "ae2:controller"),
                    make_item_task("ae_scab", "ae2:fluix_smart_cable", 8),
                ],
                deps=["ae_first_net"],
                rewards=[make_xp_reward("ae_channels", 175)],
            ),
            quest(
                "ae_buses", 7.5, -2.5,
                "AE2 · Import Bus e Export Bus",
                "Conecte fazendas, mineradores e fornalhas à rede",
                [
                    "Objetivo: fabricar Import Bus (ae2:import_bus) e Export Bus (ae2:export_bus).",
                    "- Import Bus: PUXA itens de um baú ou máquina para dentro da rede ME.",
                    "- Export Bus: EMPURRA continuamente itens filtrados da rede ME para uma máquina (ex.: manter carvão sempre abastecido num gerador).",
                    "Dica: instale Acceleration Cards nos buses para multiplicar a velocidade de transferência."
                ],
                [
                    make_item_task("ae_imp", "ae2:import_bus"),
                    make_item_task("ae_exp", "ae2:export_bus"),
                ],
                deps=["ae_channels"],
                rewards=[make_xp_reward("ae_buses", 125)],
            ),
            quest(
                "ae_autocraft", 7.5, -0.5,
                "AE2 · Autocrafting & Processamento Externo",
                "CPU de Crafting + Pattern Provider + Molecular Assembler",
                [
                    "Objetivo: montar sua primeira estrutura de autocrafting real!",
                    "Os 3 blocos essenciais:",
                    "1. Crafting CPU: um cubo sólido de Crafting Storage (ae2:crafting_unit + Co-Processing Unit) que guarda os passos do pedido.",
                    "2. Pattern Encoding Terminal (ae2:pattern_encoding_terminal): grava receitas em Blank Patterns (modo Crafting para bancada; modo Processing para máquinas como Metallurgic Infuser ou Alloy Smelter).",
                    "3. Pattern Provider (ae2:pattern_provider): encostado num Molecular Assembler (para crafts de bancada) OU encostado numa máquina externa do Mekanism/IE/Oritech (configure a máquina para devolver o produto de volta ao Pattern Provider!).",
                    "Desafio prático: automatize Infused Alloy ou Steel no Mekanism via Pattern Provider e peça 64 unidades com 1 clique! E confira ExtendedAE/AdvancedAE no JEI para versões ainda mais rápidas."
                ],
                [
                    make_item_task("ae_pp", "ae2:pattern_provider"),
                    make_item_task("ae_ma", "ae2:molecular_assembler"),
                    make_item_task("ae_cpu", "ae2:crafting_unit"),
                    make_item_task("ae_pet", "ae2:pattern_encoding_terminal"),
                ],
                deps=["ae_channels"],
                rewards=[make_xp_reward("ae_autocraft", 250), make_table_reward("ae_autocraft", "pecas_engenharia", "choice")],
                shape="diamond", size=1.15,
            ),
            quest(
                "rs_start", 0, 2.0,
                "Refined Storage · Alternativa Sem Canais",
                "Controller + Disk Drive + Storage Disk + Crafting Grid",
                [
                    "Objetivo: montar uma rede funcional do Refined Storage 2.0!",
                    "Por quê escolher RS: não tem sistema de canais nem limite de 63 tipos por disco — cada Storage Disk armazena a quantidade exata de itens indicada (1k, 4k, 16k, 64k), custando apenas energia FE crescente.",
                    "Como montar: alimente o Controller (refinedstorage:controller) com FE, encoste o Disk Drive com Storage Disks dentro e conecte a Crafting Grid (refinedstorage:crafting_grid) com Cables. É a Rota B do Controlador Industrial (Era V)!"
                ],
                [
                    make_item_task("rs_ctrl", "refinedstorage:controller"),
                    make_item_task("rs_drv", "refinedstorage:disk_drive"),
                    make_item_task("rs_dsk", "refinedstorage:1k_storage_disk"),
                    make_item_task("rs_grd", "refinedstorage:crafting_grid"),
                ],
                rewards=[make_xp_reward("rs_start", 150), make_item_reward("rs_start", "refinedstorage:cable", 12)],
                shape="gear", size=1.15,
            ),
            quest(
                "rs_autocraft", 3, 2.0,
                "Refined Storage · Importer, Exporter & Autocrafter",
                "Automatize bancadas e máquinas externas com facilidade",
                [
                    "Objetivo: fabricar Importer (refinedstorage:importer), Exporter (refinedstorage:exporter) e Autocrafter (refinedstorage:autocrafter).",
                    "Como funciona: grave Patterns na Pattern Grid e insira no Autocrafter. Para crafts de bancada, basta o Autocrafter conectado à rede; para máquinas externas (Mekanism/Ender IO), aponte o Autocrafter para a máquina e use um Importer devolvendo o resultado à rede.",
                    "Bônus: o pacote inclui Refined Storage Mekanism Integration (armazenamento de químicos/gases!) e Quartz Arsenal."
                ],
                [
                    make_item_task("rs_imp", "refinedstorage:importer"),
                    make_item_task("rs_exp", "refinedstorage:exporter"),
                    make_item_task("rs_auto", "refinedstorage:autocrafter"),
                ],
                deps=["rs_start"],
                rewards=[make_xp_reward("rs_autocraft", 200), make_table_reward("rs_autocraft", "pecas_engenharia", "choice")],
            ),
        ],
    }

    # 5. Automação, Logística & Computadores
    ch_auto = {
        "filename": "tech_automacao_logistica_cc",
        "title": "Logística, Controle & Computadores",
        "subtitle": "Pipez, Modular Routers, XNet, Super Factory Manager, CC: Tweaked e HNN",
        "icon": "sfm:manager",
        "quests": [
            quest(
                "log_pipez", 0, 0,
                "Pipez · Tubos Simples e Upgrades",
                "Transporte rápido de itens, fluidos, energia e gases",
                [
                    "Objetivo: fabricar Universal Pipe (pipez:universal_pipe) e Improved Upgrade (pipez:improved_upgrade).",
                    "Como usar: use a Wrench do Pipez (Shift + clique direito na ponta conectada ao bloco de saída) para alternar para o modo 'Extract'. Insira upgrades na ponta de extração para liberar filtros e aumentar muito a taxa de transferência."
                ],
                [
                    make_item_task("log_upipe", "pipez:universal_pipe", 4),
                    make_item_task("log_iupg", "pipez:improved_upgrade"),
                ],
                rewards=[make_xp_reward("log_pipez", 75), make_item_reward("log_pipez", "pipez:wrench", 1)],
            ),
            quest(
                "log_routers", 2.5, -1.5,
                "Modular Routers · Logística Sem Fios",
                "Envie e puxe itens pelo ar entre máquinas próximas",
                [
                    "Objetivo: fabricar um Modular Router (modularrouters:modular_router).",
                    "Por quê: com Sender Modules e Puller Modules, um único bloco substitui uma teia de tubos — ideal para fábricas estéticas, altares mágicos (Ars Nouveau / Forbidden) e automação limpa!"
                ],
                [make_item_task("log_mr", "modularrouters:modular_router")],
                deps=["log_pipez"],
                rewards=[make_xp_reward("log_routers", 100)],
            ),
            quest(
                "log_xnet", 2.5, 1.5,
                "XNet · Redes de Cabos Inteligentes",
                "Até 8 canais de itens, fluidos, energia e lógica por 1 cabo",
                [
                    "Objetivo: fabricar um XNet Controller (xnet:controller) e Connectors (xnet:connector_blue).",
                    "Por quê: permite configurar exatamente quantos itens manter num inventário ('keep 16 in machine'), prioridades e condições de redstone sem lag — excelente para reatores e linhas químicas!"
                ],
                [
                    make_item_task("log_xctrl", "xnet:controller"),
                    make_item_task("log_xcon", "xnet:connector_blue", 4),
                ],
                deps=["log_pipez"],
                rewards=[make_xp_reward("log_xnet", 125)],
            ),
            quest(
                "log_sfm", 5.0, 0.0,
                "Super Factory Manager (SFM) · Logística Programável",
                "Controle fábricas inteiras com programas simples e baixíssimo TPS",
                [
                    "Objetivo: fabricar Factory Manager (sfm:manager), Inventory Cables (sfm:cable), Program Disk (sfm:disk) e Label Gun (sfm:labelgun).",
                    "Como funciona: conecte suas máquinas ao Manager com Inventory Cables, rotule cada bloco com a Label Gun (ex.: 'entrada', 'fornalha', 'saida') e escreva um script legível no Disk como 'EVERY 20 TICKS DO INPUT FROM entrada OUTPUT TO fornalha END'.",
                    "Por quê: é um dos mods mais leves em TPS de todo o Minecraft para automação pesada!"
                ],
                [
                    make_item_task("log_sfm_m", "sfm:manager"),
                    make_item_task("log_sfm_d", "sfm:disk"),
                    make_item_task("log_sfm_g", "sfm:labelgun"),
                ],
                deps=["log_pipez"],
                rewards=[make_xp_reward("log_sfm", 150), make_item_reward("log_sfm", "sfm:cable", 16)],
                shape="gear",
            ),
            quest(
                "log_cc", 7.5, -1.5,
                "CC: Tweaked & Advanced Peripherals · Computadores Lua",
                "Monitore reatores, trens, energia e seu parque em painéis reais",
                [
                    "Objetivo: fabricar um Advanced Computer (computercraft:computer_advanced) e Monitors (computercraft:monitor_normal).",
                    "Ideias práticas: exibir o status de energia do Powah/Draconic/Mekanism num painel gigante da sala de controle, programar Turtles (computercraft:turtle_normal) para escavação ou criar placares na central do Projeto Genesis!"
                ],
                [
                    make_item_task("log_cc_c", "computercraft:computer_advanced"),
                    make_item_task("log_cc_m", "computercraft:monitor_normal", 2),
                ],
                deps=["log_sfm"],
                rewards=[make_xp_reward("log_cc", 125)],
                optional=True,
            ),
            quest(
                "log_hnn_builder", 7.5, 1.5,
                "Hostile Neural Networks & RFTools Builder",
                "Drops de mobs sem lag de mob farm + escavação em área",
                [
                    "Objetivo: fabricar a Simulation Chamber (hostilenetworks:sim_chamber) e o Loot Fabricator (hostilenetworks:loot_fabricator).",
                    "Por quê: em vez de criar mob farms gigantes que derrubam o FPS/TPS, treine um Data Model derrotando alguns mobs e simule os drops (Ender Pearls, Blaze Rods, Wither Skulls, Nether Stars) dentro da Simulation Chamber consumindo apenas energia FE e Prediction Matrix!",
                    "Dica extra: o RFTools Builder (rftoolsbuilder:builder) com Quarry Card ou Shape Card constrói domos, limpa áreas ou minera dimensões remotas com muita eficiência."
                ],
                [
                    make_item_task("log_hnn_s", "hostilenetworks:sim_chamber"),
                    make_item_task("log_hnn_l", "hostilenetworks:loot_fabricator"),
                ],
                deps=["log_sfm"],
                rewards=[make_xp_reward("log_hnn_builder", 150)],
                optional=True,
            ),
        ],
    }

    # 6. ProjectE
    ch_pe = {
        "filename": "tech_projecte",
        "title": "ProjectE · Alquimia Balanceada",
        "subtitle": "Transmute recursos comuns e preserve o valor da exploração",
        "icon": "projecte:transmutation_table",
        "quests": [
            quest(
                "pe_policy", 0, 0,
                "Como o ProjectE Funciona Neste Modpack",
                "Útil desde a Era IV–V, mas sem destruir a graça da engenharia",
                [
                    "Objetivo: entender o papel do ProjectE no Project Ascension.",
                    "Por quê existe: ninguém merece passar horas cavando argila, areia, tábuas ou ferro comum na Era V. O ProjectE converte excedentes em EMC para replicar materiais comuns e blocos decorativos instantaneamente.",
                    "Teste com ferro e diamante. A mesa só aprende itens com valor definido. A pólvora e os cogumelos ficam fora da lista. Os produtos das máquinas precisam de uma receita própria."
                ],
                [make_checkmark_task("pe_policy", "Entendi a política balanceada de EMC")],
                rewards=[make_xp_reward("pe_policy", 50)],
                icon="projecte:philosophers_stone", shape="octagon",
            ),
            quest(
                "pe_stone", 2.5, 0,
                "Pedra Filosofal (Era IV)",
                "Transmutação de blocos no mundo e crafting portátil",
                [
                    "Objetivo: fabricar a Philosopher's Stone (projecte:philosophers_stone) — desbloqueada na Era IV (ascension:era_4) integrando 1 Núcleo Elétrico.",
                    "Controles úteis: aperte 'C' (ou tecla configurada) segurando a pedra para abrir uma bancada portátil em qualquer lugar; clique com o botão direito em blocos (ex.: areia ↔ terra, carvão ↔ carvão vegetal) para transmutar no local."
                ],
                [make_item_task("pe_stone", "projecte:philosophers_stone")],
                deps=["pe_policy"],
                rewards=[make_xp_reward("pe_stone", 125)],
            ),
            quest(
                "pe_table", 5.0, 0,
                "Mesa & Tablet de Transmutação (Era V)",
                "Sua biblioteca pessoal de materiais comuns",
                [
                    "Objetivo: fabricar a Transmutation Table (projecte:transmutation_table) — desbloqueada na Era V (ascension:era_5) integrando 1 Processador Digital.",
                    "Como usar: arraste qualquer item com valor de EMC para o ícone de chama (queimar/aprender) para registrá-lo e acumular saldo de EMC. Depois, pesquise o nome na barra superior para retirar quantas unidades quiser usando seu saldo!",
                    "Dica: evolua depois para o Transmutation Tablet (projecte:transmutation_tablet) para levar sua biblioteca de EMC no bolso durante construções."
                ],
                [make_item_task("pe_table", "projecte:transmutation_table")],
                deps=["pe_stone"],
                rewards=[make_xp_reward("pe_table", 175)],
                shape="gear",
            ),
            quest(
                "pe_condenser", 7.5, -1.5,
                "Condensador de Energia & Coletor (Era VI)",
                "Automatize conversão de excedentes para sua rede AE2/RS",
                [
                    "Objetivo: fabricar Energy Condenser MK1 (projecte:condenser_mk1) — desbloqueado na Era VI.",
                    "Marque vidro, ferro ou redstone como alvo e abasteça com excedentes que tenham EMC. O condensador usa 2 Processadores Digitais. Para gerar EMC com luz, reserve 1 Controlador Industrial para o Collector MK1."
                ],
                [make_item_task("pe_cond", "projecte:condenser_mk1")],
                deps=["pe_table"],
                rewards=[make_xp_reward("pe_condenser", 200)],
                optional=True,
            ),
            quest(
                "pe_matters", 7.5, 1.5,
                "Dark Matter (Era VII) & Red Matter (Era VIII)",
                "Combustível alquímico para equipamentos e para a Matriz Cósmica",
                [
                    "Objetivo: sintetizar Dark Matter (projecte:dark_matter, Era VII) e posteriormente Red Matter (projecte:red_matter, Era VIII).",
                    "A Pedra Filosofal refina carvão em Alchemical Coal, Mobius Fuel e Aeternalis Fuel. Com Desh e Atomic Alloy você produz 3 Dark Matter por lote. Com Ostrum, transforme as três em 2 Red Matter. Guarde uma para a Matriz e outra para a rota industrial."
                ],
                [
                    make_item_task("pe_dm", "projecte:dark_matter"),
                    make_item_task("pe_rm", "projecte:red_matter"),
                ],
                deps=["pe_table"],
                rewards=[make_xp_reward("pe_matters", 250)],
            ),
        ],
    }

    # 7. Endgame: Draconic Evolution & Re:Avaritia
    ch_end = {
        "filename": "tech_endgame_draconic_avaritia",
        "title": "Endgame · Draconic Evolution & Re:Avaritia",
        "subtitle": "Fusion Crafting, Energy Core, Chaos Guardian, Neutrônio e equipamentos OP atingíveis",
        "icon": "draconicevolution:awakened_core",
        "quests": [
            quest(
                "de_draconium", 0, -1.5,
                "Draconium & Núcleo Básico",
                "O metal das estrelas e do Fim",
                [
                    "Objetivo: minerar Draconium no The End (cometas/ilhas) ou dimensões compatíveis e fabricar Draconium Core (draconicevolution:draconium_core).",
                    "Lembrete: Draconium e todos os núcleos Draconic têm EMC = 0, valorizando sua infraestrutura de mineração e energia!"
                ],
                [
                    make_item_task("de_ing", "draconicevolution:draconium_ingot", 8),
                    make_item_task("de_core", "draconicevolution:draconium_core", 2),
                ],
                rewards=[make_xp_reward("de_draconium", 150)],
            ),
            quest(
                "de_fusion", 2.5, -1.5,
                "Fusion Crafting · A Bancada de Energia Extrema",
                "Monte o Fusion Crafting Core cercado por Crafting Injectors",
                [
                    "Objetivo: fabricar o Fusion Crafting Core (draconicevolution:crafting_core) e pelo menos 4 Wyvern Crafting Injectors (draconicevolution:wyvern_crafting_injector).",
                    "Como montar corretamente: posicione os Injectors a pelo menos 1 bloco de distância do Core (até 16 blocos), com a frente de cada Injector APONTADA para o Core, e conecte cabos de energia FE na traseira de CADA Injector!",
                    "Diagnóstico: coloque o catalisador no Core e os ingredientes secundários nos Injectors. Clique em 'Start' na GUI do Core — se não iniciar, confira se o tier dos Injectors (Basic/Wyvern/Draconic/Chaotic) atende ao tier pedido no JEI."
                ],
                [
                    make_item_task("de_fcore", "draconicevolution:crafting_core"),
                    make_item_task("de_finj", "draconicevolution:wyvern_crafting_injector", 4),
                ],
                deps=["de_draconium"],
                rewards=[make_xp_reward("de_fusion", 225)],
                shape="gear", size=1.15,
            ),
            quest(
                "de_energy_core", 5.0, -2.5,
                "Draconic Energy Core · Bateria Estelar",
                "Armazene bilhões ou trilhões de FE em uma esfera visual",
                [
                    "Objetivo: fabricar o Energy Core (draconicevolution:energy_core).",
                    "Como montar: clique com o botão direito no Energy Core e ative o 'Build Guide' (holograma interno) para escolher o Tier (1 a 8) e ver exatamente onde colocar os Energy Core Stabilizers e blocos de Draconium/Redstone. Conecte Energy Pylons acima/abaixo para enviar e puxar FE!"
                ],
                [make_item_task("de_ecore", "draconicevolution:energy_core")],
                deps=["de_fusion"],
                rewards=[make_xp_reward("de_energy_core", 250)],
                optional=True,
            ),
            quest(
                "de_awakened", 5.0, -0.5,
                "Wyvern → Awakened Draconium & Equipamento Modular",
                "Armadura com escudo de energia e módulos personalizáveis",
                [
                    "Objetivo: produzir Awakened Draconium (draconicevolution:awakened_draconium_ingot) via Fusion Crafting com Dragon Heart e evoluir para Draconic Chestpiece (draconicevolution:draconic_chestpiece).",
                    "Por quê: o Draconic Chestpiece equipado no slot de peitoral (ou Curios) gera um escudo regenerativo alimentado por FE e aceita módulos de voo criativo, velocidade, escudo extra e imunidade — recompensa OP justa para o endgame!"
                ],
                [
                    make_item_task("de_aw_ing", "draconicevolution:awakened_draconium_ingot", 4),
                    make_item_task("de_chest", "draconicevolution:draconic_chestpiece"),
                ],
                deps=["de_fusion"],
                rewards=[make_xp_reward("de_awakened", 350)],
            ),
            quest(
                "de_chaos_reactor", 7.5, -1.5,
                "Chaos Guardian & Segurança do Draconic Reactor",
                "O maior desafio de combate — e o alerta máximo de engenharia",
                [
                    "Objetivo: derrotar o Chaos Guardian nas ilhas do Caos no The End (coordenadas múltiplas de 10.000, ex.: 10000, 0) para coletar Chaos Shards (draconicevolution:chaos_shard) e fabricar Chaotic Core (draconicevolution:chaotic_core).",
                    "Preparação recomendada: Draconic Chestpiece totalmente carregado + Capacitor + módulos de escudo + arco/arma de alto dano para destruir os cristais protegidos.",
                    "AVISO sobre o Draconic Reactor (draconicevolution:reactor_core): o reator do Draconic produz energia absurda, mas se o campo de contenção cair a 0%, a explosão destrói centenas de blocos! Só construa o Draconic Reactor em uma dimensão descartável ou muito longe da sua base, sempre com automação de Flux Gates/CC!"
                ],
                [
                    make_item_task("de_cshard", "draconicevolution:chaos_shard"),
                    make_item_task("de_ccore", "draconicevolution:chaotic_core"),
                ],
                deps=["de_awakened"],
                rewards=[make_xp_reward("de_chaos_reactor", 500)],
                shape="diamond", size=1.2, optional=True,
            ),
            quest(
                "av_extreme", 0, 2.0,
                "Re:Avaritia · Mesa Extrema 9×9 e Crystal Matrix",
                "Rota alternativa industrial rumo à Era X",
                [
                    "Objetivo: fabricar a Extreme Crafting Table (avaritia:extreme_crafting_table) e Crystal Matrix Ingots (avaritia:crystal_matrix_ingot).",
                    "Na Era VIII, use Calorite e Draconium para fazer 8 Crystal Matrix Ingots por estrela. Na IX, combine 4 lingotes com o Quantum Core reserva, Mechanical Crafter, Precision Mechanism e duas bancadas."
                ],
                [
                    make_item_task("av_table", "avaritia:extreme_crafting_table"),
                    make_item_task("av_cmat", "avaritia:crystal_matrix_ingot", 2),
                ],
                rewards=[make_xp_reward("av_extreme", 250)],
            ),
            quest(
                "av_neutron", 3.5, 2.0,
                "Re:Avaritia · Coletor de Nêutrons e Lingotes",
                "Automatize a produção de Neutron Ingots",
                [
                    "Fabrique um Neutron Collector. O Neutronium Compressor é um projeto opcional para quem quiser automatizar singularidades.",
                    "Extraia Neutron Piles para sua rede. Combine duas pilhas com Draconium, Calorite e Atomic Alloy para obter 4 Neutron Ingots. O lote reduz a espera e economiza espaço na fábrica."
                ],
                [
                    make_item_task("av_coll", "avaritia:neutron_collector"),
                    make_item_task("av_comp", "avaritia:neutron_ingot"),
                ],
                deps=["av_extreme"],
                rewards=[make_xp_reward("av_neutron", 350)],
            ),
            quest(
                "av_infinity", 7.5, 2.0,
                "Re:Avaritia · Infinity Catalyst & Infinity Ingot",
                "O ápice opcional da metalurgia cósmica (Era X)",
                [
                    "Objetivo: fabricar Infinity Catalyst (avaritia:infinity_catalyst) — desbloqueado na Era X — e, se desejar os equipamentos cósmicos finais, Infinity Ingot (avaritia:infinity_ingot).",
                    "Na mesa extrema, combine 4 Neutron Ingots, 4 Crystal Matrix Ingots, 4 Precision Mechanisms, 12 obsidianas e 1 Red Matter para obter 2 catalisadores. Depois da Ascensão, o núcleo reutilizável abre a produção em lotes de Infinity Ingots para a armadura e as ferramentas."
                ],
                [make_item_task("av_icat", "avaritia:infinity_catalyst")],
                deps=["av_neutron"],
                rewards=[make_xp_reward("av_infinity", 600)],
                shape="diamond", size=1.2, optional=True,
            ),
        ],
    }

    # 8. Fase 9 — Redes, Logística Avançada, Campos de Força & Utilidades
    ch_p9_nets = {
        "filename": "tech_p9_redes_logistica",
        "title": "Expansão Tech · Flux, LaserIO, Transporte & MFFS",
        "subtitle": "Energia FE sem fio, logística a laser, acesso remoto, contenção e utilidades",
        "icon": "fluxnetworks:flux_controller",
        "quests": [
            quest(
                "p9_flux", 0, -2.0,
                "Flux Networks · Energia FE Sem Fio (Era IV)",
                "Plugs, Points e recarga sem fio em qualquer dimensão",
                [
                    "Objetivo: fabricar Flux Plug (fluxnetworks:flux_plug), Flux Point (fluxnetworks:flux_point) e Flux Controller (fluxnetworks:flux_controller — integrado ao Núcleo Elétrico na Era IV).",
                    "Como usar: ligue um Flux Plug à saída do seu gerador/bateria para enviar FE à rede; coloque um Flux Point na máquina que deseja alimentar. O Flux Controller libera Wireless Charging no inventário!",
                    "Nota de equilíbrio: o chunk loading nativo do Flux Networks foi desativado — use os chunks forçados do FTB Chunks (até 12 por equipe)."
                ],
                [
                    make_item_task("p9_fplug", "fluxnetworks:flux_plug"),
                    make_item_task("p9_fpoint", "fluxnetworks:flux_point"),
                    make_item_task("p9_fctrl", "fluxnetworks:flux_controller"),
                ],
                rewards=[make_xp_reward("p9_flux", 140), make_item_reward("p9_flux", "fluxnetworks:flux_dust", 16)],
                shape="gear",
            ),
            quest(
                "p9_laserio", 2.5, -2.0,
                "LaserIO · Logística Total por Feixes",
                "Itens, fluidos, energia, químicos e redstone em 1 único bloco",
                [
                    "Objetivo: fabricar Laser Node (laserio:laser_node), Laser Wrench (laserio:laser_wrench) e cartões de item/fluido/energia.",
                    "Por quê usar: em vez de empilhar 4 tipos de tubos ao redor de uma máquina, o LaserIO transfere itens, fluidos, FE e redstone simultaneamente por canais coloridos configuráveis com filtros e Overclockers!",
                    "Dica: conecte dois Laser Nodes apontando com a Laser Wrench (Shift + clique direito para alternar modo)."
                ],
                [
                    make_item_task("p9_lnode", "laserio:laser_node", 2),
                    make_item_task("p9_lwrench", "laserio:laser_wrench"),
                    make_item_task("p9_lcard", "laserio:card_item"),
                ],
                rewards=[make_xp_reward("p9_laserio", 120)],
            ),
            quest(
                "p9_entangled_tess", 5.0, -2.0,
                "Entangled & Tesseract · Acesso Remoto (Era V)",
                "Conecte blocos e transfira recursos entre bases e planetas",
                [
                    "Objetivo: fabricar Entangled Block (entangled:block) ou Tesseract (tesseract:tesseract) — ambos integrados ao Processador Digital na Era V.",
                    "Diferença: o Entangled Block espelha TODAS as faces de um único bloco/tanque/máquina à distância (inclusive entre dimensões); o Tesseract cria canais nomeados de envio/recebimento de itens, fluidos e FE.",
                    "Aviso: não substitui a primeira viagem espacial! Use para abastecer colônias já conquistadas."
                ],
                [
                    make_item_task("p9_ent", "entangled:block"),
                    make_item_task("p9_tess", "tesseract:tesseract"),
                ],
                deps=["p9_flux"],
                rewards=[make_xp_reward("p9_entangled_tess", 180)],
            ),
            quest(
                "p9_enderstorage", 0, 0.0,
                "Ender Storage · Baús e Tanques por Código de Cor",
                "Logística interdimensional simples com 3 lãs coloridas",
                [
                    "Objetivo: fabricar Ender Chest (enderstorage:ender_chest), Ender Tank (enderstorage:ender_tank) ou Ender Pouch.",
                    "Como usar: clique com corantes nos 3 fechos superiores do baú/tanque para criar um canal exclusivo. Use um Diamante no fecho frontal para torná-lo privado (pessoal/equipe)."
                ],
                [
                    make_item_task("p9_echest", "enderstorage:ender_chest"),
                    make_item_task("p9_etank", "enderstorage:ender_tank"),
                ],
                rewards=[make_xp_reward("p9_enderstorage", 110)],
                optional=True,
            ),
            quest(
                "p9_wireless_util", 2.5, 0.0,
                "Wireless Chargers, Energy Meter & Trash Cans",
                "Diagnóstico de energia, recarga local e descarte limpo",
                [
                    "Objetivo: conhecer três utilitários leves para qualquer fábrica:",
                    "- Wireless Chargers (wirelesschargers:basic_wireless_player_charger): recarrega ferramentas no inventário na base.",
                    "- Energy Meter (energymeter:meter): mede exatamente quantos FE/t passam por uma linha de cabos.",
                    "- Trash Cans (trashcans:ultimate_trash_can): descarta excedentes de itens, fluidos e energia com filtro — e o TrashSlot adiciona lixeira direto no inventário!"
                ],
                [
                    make_item_task("p9_wchg", "wirelesschargers:basic_wireless_player_charger"),
                    make_item_task("p9_emeter", "energymeter:meter"),
                    make_item_task("p9_trash", "trashcans:ultimate_trash_can"),
                ],
                rewards=[make_xp_reward("p9_wireless_util", 100)],
                optional=True,
            ),
            quest(
                "p9_rftools_util", 5.0, 0.0,
                "RFTools Utility · Crafter & Teleporte (Era V)",
                "Crafters ultrarrápidos e Matter Transmitter/Receiver",
                [
                    "Objetivo: conhecer o Crafter Tier 3 (rftoolsutility:crafter3) e o sistema de teleporte energético (rftoolsutility:matter_transmitter + matter_receiver + dialing_device — Era V).",
                    "Dica: o Crafter Tier 3 processa até 8 receitas encadeadas num único bloco sem precisar de AE2/RS — ótimo para compactar essências do Mystical Agriculture!"
                ],
                [
                    make_item_task("p9_crafter", "rftoolsutility:crafter3"),
                    make_item_task("p9_dial", "rftoolsutility:dialing_device"),
                ],
                rewards=[make_xp_reward("p9_rftools_util", 140)],
                optional=True,
            ),
            quest(
                "p9_mffs", 2.5, 2.0,
                "MFFS · Campos de Força e Contenção (Era VI)",
                "Projetores, Coercion Deriver e segurança energética",
                [
                    "Objetivo: montar um Coercion Deriver (mffs:coercion_deriver), Fortron Capacitor (mffs:fortron_capacitor) e Force Field Projector (mffs:projector — Era VI).",
                    "Por quê usar: cria cúpulas e paredes de energia configuráveis para conter reatores, áreas de teste ou recintos de carnívoros do Projeto Genesis!"
                ],
                [
                    make_item_task("p9_mffs_d", "mffs:coercion_deriver"),
                    make_item_task("p9_mffs_c", "mffs:fortron_capacitor"),
                    make_item_task("p9_mffs_p", "mffs:projector"),
                ],
                rewards=[make_xp_reward("p9_mffs", 220)],
                optional=True,
            ),
            quest(
                "p9_building_gadgets", 0, 2.0,
                "Building Gadgets 2 · Construção de Megafábricas",
                "Building, Exchanging, Cut & Paste e Copy & Paste (Era IV)",
                [
                    "Objetivo: fabricar o Building Gadget (buildinggadgets2:gadget_building) e o Template Manager (buildinggadgets2:template_manager).",
                    "Como usar: selecione blocos com Shift + clique direito e use a tecla de menu do gadget para trocar modo (parede, coluna, escada). O Copy & Paste Gadget libera na Era IV!"
                ],
                [
                    make_item_task("p9_bg", "buildinggadgets2:gadget_building"),
                    make_item_task("p9_tm", "buildinggadgets2:template_manager"),
                ],
                rewards=[make_xp_reward("p9_building_gadgets", 120)],
                optional=True,
            ),
            quest(
                "p9_compact_mining", 5.0, 2.0,
                "Compact Machines & Every Mining Dimension",
                "Salas compactas para automação limpa e dimensão de mineração (Era V)",
                [
                    "Objetivo: conhecer as salas dimensionais do Compact Machines (compactmachines:personal_shrinking_device + new_machine) e a dimensão dedicada de mineração (everyminingdimension:teleport_overworld_mining_dimension — Era V).",
                    "Nota de design: a dimensão de mineração ajuda a poupar a paisagem do Overworld após chegar à Era V, mas NUNCA substitui a exploração espacial para Desh, Ostrum ou Calorite!"
                ],
                [
                    make_item_task("p9_cm_psd", "compactmachines:personal_shrinking_device"),
                    make_item_task("p9_cm_blk", "compactmachines:new_machine"),
                ],
                rewards=[make_xp_reward("p9_compact_mining", 160)],
                optional=True,
            ),
        ],
    }

    # 9. Fase 9 — Indústria Expandida, Mekanism+, AE2/RS2+, QuarryPlus & Abelhas Modulares
    ch_p9_ind = {
        "filename": "tech_p9_industria_ae_rs",
        "title": "Expansão Tech · Fundição, JDT, Mekanism+ & AE2/RS2+",
        "subtitle": "Productive Metalworks, Just Dire Things, Advanced Generators, QuarryPlus e addons digitais",
        "icon": "productivemetalworks:black_foundry_controller",
        "quests": [
            quest(
                "p9_metalworks", 0, -2.0,
                "Productive Metalworks · Fundição Multibloco",
                "Derreta minérios, faça ligas e molhe peças em moldes",
                [
                    "Objetivo: montar uma fundição básica com Foundry Controller (productivemetalworks:black_foundry_controller ou qualquer cor), Foundry Tap (productivemetalworks:foundry_tap) e Casting Table.",
                    "Por quê usar: excelente alternativa visual e eficiente para criar ligas e fundir minérios em paralelo ao Create, Mekanism e IE!"
                ],
                [
                    make_item_task("p9_pm_ctrl", "productivemetalworks:black_foundry_controller"),
                    make_item_task("p9_pm_tap", "productivemetalworks:foundry_tap"),
                    make_item_task("p9_pm_tbl", "productivemetalworks:casting_table"),
                ],
                rewards=[make_xp_reward("p9_metalworks", 120)],
            ),
            quest(
                "p9_advgen", 2.5, -2.0,
                "Advanced Generators Reforged · Turbinas Modulares",
                "Geração industrial com combustíveis líquidos, vapor e Syngas",
                [
                    "Objetivo: conhecer as turbinas multibloco do Advanced Generators Reforged — Gas Turbine (advgenerators:fuel_turbine_controller) ou Steam Turbine (advgenerators:steam_turbine_controller).",
                    "Dica: escale a potência adicionando blocos Turbine Tier 1–5 conforme sua produção de combustível/vapor crescer!"
                ],
                [
                    make_item_task("p9_ag_ctrl", "advgenerators:fuel_turbine_controller"),
                    make_item_task("p9_ag_t1", "advgenerators:turbine_tier1"),
                ],
                rewards=[make_xp_reward("p9_advgen", 140)],
                optional=True,
            ),
            quest(
                "p9_jdt", 5.0, -2.0,
                "Just Dire Things · Goo, Ligas & Automação",
                "Ferricore → Blazegold → Celestigem (Era V) → Eclipse Alloy (Era VIII)",
                [
                    "Objetivo: iniciar o Just Dire Things com Primogel Goo (justdirethings:gooblock_tier1) para transformar ferro em Ferricore Ingot (justdirethings:ferricore_ingot).",
                    "Equilíbrio: as máquinas têm velocidade mínima ajustada em 4 ticks para preservar o TPS. Celestigem libera na Era V; Eclipse Alloy e Time Wand liberam na Era VIII."
                ],
                [
                    make_item_task("p9_jdt_goo", "justdirethings:gooblock_tier1"),
                    make_item_task("p9_jdt_fer", "justdirethings:ferricore_ingot", 4),
                ],
                rewards=[make_xp_reward("p9_jdt", 130)],
            ),
            quest(
                "p9_mek_plus", 0, 0.0,
                "Mekanism: More Machine & More Mekanism Processing",
                "Reciclador, Estação de Plantio, Coletor Ambiente e mais minérios",
                [
                    "Objetivo: experimentar as novas máquinas do Mekanism: More Machine (mekmm:recycler, mekmm:planting_station, mekmm:ambient_gas_collector).",
                    "Bônus: o More Mekanism Processing estende automaticamente as cadeias de processamento do Mekanism para minérios de outros mods (como alumínio e outros metais compatíveis)."
                ],
                [
                    make_item_task("p9_mek_rec", "mekmm:recycler"),
                    make_item_task("p9_mek_plt", "mekmm:planting_station"),
                ],
                rewards=[make_xp_reward("p9_mek_plus", 140)],
                optional=True,
            ),
            quest(
                "p9_ae2_plus", 2.5, 0.0,
                "AE2 Expandido · Químicos, Wireless, Requester & MEGA",
                "Applied Mekanistics, ae2wtlib, ME Requester, Import/Export Card e Analyser",
                [
                    "Objetivo: levar sua rede AE2 ao nível de megafábrica com os novos addons:",
                    "- Applied Mekanistics (appmek:chemical_storage_cell_4k): armazena gases e químicos do Mekanism direto no ME Drive!",
                    "- AE2 Wireless Terminals (ae2wtlib:wireless_universal_terminal): junta Crafting/Pattern/Access em 1 terminal.",
                    "- ME Requester (merequester:requester): mantém estoque automático de peças via autocrafting.",
                    "- AE2 Network Analyser (ae2netanalyser:network_analyser) e AE2 Import Export Card (ae2importexportcard:import_card).",
                    "- MEGA Cells (megacells:item_storage_cell_1m) e AE2 Things (ae2things:disk_drive_1k) para armazenamento massivo (256M na Era VIII)."
                ],
                [
                    make_item_task("p9_appmek", "appmek:chemical_storage_cell_4k"),
                    make_item_task("p9_mereq", "merequester:requester"),
                    make_item_task("p9_aen", "ae2netanalyser:network_analyser"),
                ],
                rewards=[make_xp_reward("p9_ae2_plus", 180)],
                shape="gear",
            ),
            quest(
                "p9_rs2_plus", 5.0, 0.0,
                "Refined Storage 2 Expandido · Paridade com AE2",
                "Universal Grid, Cable Tiers, Refined Types, Curios e JEI Integration",
                [
                    "Objetivo: equipar seu Refined Storage 2 com o mesmo nível de conforto do AE2:",
                    "- Universal Grid (universalgrid:wireless_universal_grid): grade sem fio compatível com slot Curios.",
                    "- Cable Tiers (cabletiers:black_elite_exporter): exportadores, importadores e autocrafters ultrarrápidos.",
                    "- Refined Types (refinedtypes:64k_energy_storage_disk): armazenamento digital de energia e almas."
                ],
                [
                    make_item_task("p9_ugrid", "universalgrid:wireless_universal_grid"),
                    make_item_task("p9_ctier", "cabletiers:black_elite_exporter"),
                ],
                rewards=[make_xp_reward("p9_rs2_plus", 160)],
                optional=True,
            ),
            quest(
                "p9_quarry_souls", 0, 2.0,
                "QuarryPlus & Industrial Foregoing: Souls",
                "Mineração pesada (Era V/VI) e aceleração por almas (Era VI)",
                [
                    "Objetivo: conhecer a QuarryPlus (quarryplus:quarry — Era V, adv_quarry na Era VI) e o Soul Laser Base / Soul Surge do Industrial Foregoing: Souls (industrialforegoingsouls:soul_laser_base — Era VI).",
                    "Equilíbrio: o Soul Surge está calibrado para +2 ticks extras, acelerando máquinas sem comprometer o TPS do servidor!"
                ],
                [
                    make_item_task("p9_qp", "quarryplus:quarry"),
                    make_item_task("p9_ifs", "industrialforegoingsouls:soul_laser_base"),
                ],
                rewards=[make_xp_reward("p9_quarry_souls", 220)],
                optional=True,
            ),
            quest(
                "p9_modbees_mmr", 2.5, 2.0,
                "Modular Bees & Modular Machinery Reborn",
                "Colmeias multibloco e máquinas customizáveis para megafábricas",
                [
                    "Objetivo: conhecer duas plataformas multibloco de alta escala:",
                    "- Modular Bees (modularbees:modular_beehive_core + modular_centrifuge_core): substitui dezenas de colmeias por um único multibloco otimizado para TPS!",
                    "- Modular Machinery Reborn (modular_machinery_reborn:controller + blueprint): estrutura base para multiblocos industriais e expansões de endgame."
                ],
                [
                    make_item_task("p9_mbee", "modularbees:modular_beehive_core"),
                    make_item_task("p9_mmr", "modular_machinery_reborn:controller"),
                ],
                rewards=[make_xp_reward("p9_modbees_mmr", 180)],
                optional=True,
            ),
        ],
    }

    return [ch_energy, ch_mek, ch_alt, ch_net, ch_auto, ch_pe, ch_end, ch_p9_nets, ch_p9_ind]
