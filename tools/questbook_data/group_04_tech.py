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
                "Roda d'Água e Fios de Baixa Tensão",
                "Immersive Engineering: energia sem combustível",
                [
                    "A Water Wheel gira com água corrente e passa a rotação para um Kinetic Dynamo encostado nela. É a forma mais barata de ter energia dia e noite no Immersive Engineering.",
                    "O fio não encosta na máquina. Ponha um LV Wire Connector no dínamo e outro no consumidor, depois clique nos dois com a bobina de baixa tensão na mão. Se o fio não prender, a distância passou do limite.",
                    "Fio sem isolamento dá choque em quem encosta. Passe por cima da altura da cabeça ou use a bobina isolada. O Engineer’s Manual mostra a montagem em camadas de todas as estruturas do mod.",
                ],
                [
                    make_item_task("en_dyn", "immersiveengineering:watermill"),
                    make_item_task("en_coil", "immersiveengineering:coil_lv"),
                ],
                rewards=[make_xp_reward("en_ie_dynamo", 80), make_item_reward("en_ie_dynamo", "immersiveengineering:cokebrick", 9)],
            ),
            quest(
                "en_powah_start", 0, 1.5,
                "Energizing Orb",
                "Powah: ligas feitas com um raio de energia",
                [
                    "O Energizing Orb transforma itens usando energia. Os Energizing Rods apontam para ele e entregam a carga; eles funcionam em uma área de 9×9 em volta do Orb e precisam receber FE.",
                    "Exemplo: um lingote de ferro e um de ouro viram dois Energized Steel. Com uma blaze rod sai o Blazing Crystal, e com um diamante sai o Niotic Crystal, que gasta 300.000 FE.",
                    "Se nada acontece, confira se o rod está com carga e se a receita está completa dentro do Orb. Um rod de nível maior não muda a receita, só termina antes.",
                ],
                [
                    make_item_task("en_orb", "powah:energizing_orb"),
                    make_item_task("en_rod", "powah:energizing_rod_basic"),
                ],
                rewards=[make_xp_reward("en_powah_start", 100), make_item_reward("en_powah_start", "powah:dielectric_casing", 2)],
            ),
            quest(
                "en_powah_ender", 3, 1.5,
                "Ender Cell e Niotic Crystal",
                "Energia sem fio pelo mesmo canal",
                [
                    "A Ender Cell guarda a energia em um canal do dono, não no bloco. Coloque outra Ender Cell ou um Ender Gate no mesmo canal e a energia aparece lá, inclusive em outra dimensão.",
                    "A capacidade do canal cresce quando você insere uma Energy Cell do Powah na tela da Ender Cell. Sem isso o canal fica pequeno e parece defeito.",
                    "O Niotic Crystal entra em uma das rotas do Controlador Aeroespacial. Guarde dois antes de gastar tudo em geradores.",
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
                "36 blocos que se montam sozinhos",
                [
                    "O reator do Powah usa 36 blocos do mesmo nível. Com todos no inventário, clique no chão: ele se monta sozinho em uma área de 3×3 com 4 de altura.",
                    "Uraninite é o combustível. Carvão e redstone aumentam o rendimento, e um refrigerante sólido, como gelo seco, segura a temperatura.",
                    "No modo automático ele para quando a bateria enche e volta quando ela cai abaixo de 70%. Assim você não gasta uraninite à toa. Ele não solta radiação.",
                ],
                [make_item_task("en_preactor", "powah:reactor_starter", 4)],
                deps=["en_powah_ender"],
                rewards=[make_xp_reward("en_powah_reactor", 150)],
                optional=True,
            ),
            quest(
                "en_er_reactor", 3, -1.5,
                "Reator do Extreme Reactors",
                "Caixa, hastes e uma saída de energia",
                [
                    "O reator é uma caixa fechada de 3×3×3 ou maior. As arestas são de Reactor Casing; nas faces entram o Controller, uma porta de combustível e o Power Tap, que entrega FE.",
                    "Dentro, cada coluna de Fuel Rod vai do chão ao teto e termina em um Control Rod na tampa. O espaço em volta recebe um material que conduz calor; blocos melhores rendem mais.",
                    "O combustível é urânio ou yellorium e o resíduo é cyanite, retirado também por uma porta. Se o Controller não acende, falta uma peça na moldura: clique nele para ler o motivo.",
                ],
                [
                    make_item_task("en_er_ctrl", "bigreactors:basic_reactorpowertapfe_passive"),
                    make_item_task("en_er_case", "bigreactors:basic_reactorcasing", 16),
                    make_item_task("en_er_rod", "bigreactors:basic_reactorfuelrod", 2),
                ],
                deps=[],
                rewards=[make_xp_reward("en_er_reactor", 175), make_table_reward("en_er_reactor", "pecas_engenharia", "random")],
            ),
            quest(
                "en_er_turbine", 6, -1.5,
                "Turbina do Extreme Reactors",
                "Vapor do reator em rotação",
                [
                    "Um reator com portas de fluido trabalha em modo ativo: em vez de energia ele entrega vapor. A turbina recebe esse vapor, gira o rotor e devolve água para o reator.",
                    "O que decide o rendimento é a bobina em volta do eixo. Metal melhor segura mais energia em menos giros; pouca bobina deixa a turbina rápida demais e fraca.",
                    "Comece com uma turbina pequena e compare com o reator passivo na mesma taxa de combustível. Só aumente depois de fechar o circuito de água sem falta.",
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
        "subtitle": "Infusão, minérios multiplicados, fissão e antimatéria",
        "icon": "mekanism:metallurgic_infuser",
        "quests": [
            quest(
                "mek_infuser", 0, 0,
                "Metallurgic Infuser",
                "A porta de entrada do Mekanism",
                [
                    "Essa máquina junta um metal com um material de infusão, como redstone, carvão, diamante ou obsidiana refinada. Quase todas as peças do Mekanism passam por ela.",
                    "Exemplo: um lingote de cobre com redstone vira Infused Alloy. Um de ósmio com redstone vira o Basic Control Circuit. Faça alguns de cada antes da segunda máquina.",
                    "Ela é barata: ferro, fornalha, redstone e ósmio. Uma sobra de infusão errada trava a próxima receita; esvazie o reservatório pela própria tela.",
                ],
                [make_item_task("mek_infuser", "mekanism:metallurgic_infuser")],
                rewards=[make_xp_reward("mek_infuser", 80), make_item_reward("mek_infuser", "mekanism:ingot_osmium", 8)],
                shape="gear",
            ),
            quest(
                "mek_ore_2x", 2.5, 0,
                "Mais Metal por Minério",
                "Enrichment Chamber e Crusher",
                [
                    "A Enrichment Chamber transforma um bloco de minério em dois pós. Com o minério bruto, a conta é outra: três viram quatro pós. Quem tem Toque de Seda e quer render mais leva o bloco inteiro.",
                    "O pó vira lingote em qualquer fornalha. O Crusher faz o caminho contrário, de lingote para pó, e também fabrica biocombustível com plantas.",
                    "Com oxigênio você sobe para três partes por bloco na Purification Chamber. O guia de processamento mostra cada passo. Coloque melhorias de velocidade e de energia juntas, ou o gasto sobe demais.",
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
                "Tier Installer e Steel Casing",
                "Uma máquina vira uma fábrica",
                [
                    "Você não precisa de sete máquinas iguais. Agache e clique com um Tier Installer em uma já colocada: ela vira uma Factory com 3 espaços. Os níveis seguintes dão 5, 7 e 9.",
                    "O nível precisa subir em ordem: Basic, Advanced, Elite e Ultimate. O que está dentro e as configurações dos lados continuam lá.",
                    "Steel Casing é o corpo das máquinas médias e grandes. Circuito avançado, Reinforced Alloy e Steel Casing formam uma das rotas do Processador Digital.",
                ],
                [
                    make_item_task("mek_adv_c", "mekanism:basic_tier_installer"),
                    make_item_task("mek_scase", "mekanism:steel_casing"),
                ],
                deps=["mek_ore_2x"],
                rewards=[make_xp_reward("mek_circuits", 125), make_table_reward("mek_circuits", "pecas_engenharia", "random")],
            ),
            quest(
                "mek_miner", 5, -2.0,
                "Digital Miner",
                "Escolha o minério e ele traz",
                [
                    "Digital Miner olha uma área de até 32 blocos de raio, encontra só o que está no filtro e puxa para dentro. O terreno fica quase igual.",
                    "Ele não é máquina de começo: pede um Robit, ligas atômicas, Teleportation Cores e Steel Casing. Se está longe disso, use a Steam Quarry ou uma broca do Create.",
                    "Comece com um filtro por tag de minério e uma faixa de altura curta. O gasto cresce com raio, altura e Toque de Seda. Ponha um baú na saída, porque ele para quando enche.",
                ],
                [make_item_task("mek_miner", "mekanism:digital_miner")],
                deps=["mek_circuits"],
                rewards=[make_xp_reward("mek_miner", 175)],
                optional=True,
            ),
            quest(
                "mek_fission", 7.5, 0,
                "Peças do Reator de Fissão",
                "Fabricar é diferente de ligar",
                [
                    "Aqui você só fabrica as peças. Cada torre de Fission Fuel Assembly recebe um Control Rod Assembly no topo; sem ele a estrutura não fecha. O menor reator tem 3×4×3.",
                    "O reator produz calor. Água entra, vapor sai, e uma turbina transforma o vapor em energia. O resíduo é radioativo e precisa de saída própria desde o primeiro minuto.",
                    "Não abasteça ainda. Montagem, desligamento de emergência e primeiro teste são quests separadas no guia nuclear. O Just Enough Mekanism Multiblocks mostra tamanho e custo no JEI.",
                ],
                [
                    make_item_task("mek_fcas", "mekanismgenerators:control_rod_assembly", 2),
                    make_item_task("mek_ffuel", "mekanismgenerators:fission_fuel_assembly", 2),
                ],
                deps=["mek_circuits"],
                rewards=[make_xp_reward("mek_fission", 250)],
                shape="gear", size=1.15,
            ),
            quest(
                "mek_polonium", 10, 0,
                "Polônio",
                "O resíduo que vale mais que o combustível",
                [
                    "O Solar Neutron Activator transforma resíduo nuclear em polônio usando a luz do sol. Dez partes de resíduo viram uma de polônio, então a produção é lenta e constante.",
                    "Leve o gás para a Pressurized Reaction Chamber com água e pó de fluorita. Cada pastilha gasta 1.000 mB de polônio e deixa um resto que também é radioativo.",
                    "O ativador precisa ver o céu; vidro em cima não atrapalha. Vários ativadores pequenos ajudam mais que um tanque grande cheio de resíduo parado.",
                ],
                [make_item_task("mek_pol", "mekanism:pellet_polonium")],
                deps=["mek_fission"],
                rewards=[make_xp_reward("mek_polonium", 300)],
            ),
            quest(
                "mek_sps_antimatter", 12.5, 0,
                "SPS, a Máquina de Antimatéria",
                "O fim da linha do Mekanism",
                [
                    "O Supercritical Phase Shifter é uma estrutura oca com portas. Uma Supercharged Coil fica encostada em uma porta e recebe energia; o polônio entra por outra e a antimatéria sai pela terceira.",
                    "A quantidade de energia define a velocidade. Com pouca, ele funciona, só que devagar. Antes de montar, veja quanto sua turbina ou fusão deixa sobrar.",
                    "A antimatéria sai como gás e vira pastilha no Chemical Crystallizer, com 1.000 mB cada. Ela é uma das rotas da Matriz Cósmica; o Oritech oferece outra, sem radiação.",
                ],
                [
                    make_item_task("mek_sps", "mekanism:sps_casing", 4),
                    make_item_task("mek_anti", "mekanism:sps_port", 3),
                ],
                deps=["mek_polonium"],
                rewards=[make_xp_reward("mek_sps_antimatter", 500)],
                shape="diamond", size=1.2,
            ),
            quest(
                "mek_mekasuit", 10, -2.0,
                "MekaSuit",
                "Armadura montada por módulos",
                [
                    "A MekaSuit troca dano por energia. Sem carga ela protege pouco, então resolva a recarga antes de confiar nela: Chargepad na base e bateria na viagem.",
                    "O corpo sai simples. Os módulos entram na Modification Station: energia extra primeiro, depois visão noturna, blindagem contra radiação e o que o seu projeto pedir.",
                    "Ela é liberada na Era VIII. O módulo de voo gravitacional só chega na Era IX. Até lá um jetpack resolve.",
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
        "subtitle": "Cinco indústrias diferentes; escolha uma e avance",
        "icon": "oritech:assembler_block",
        "quests": [
            quest(
                "alt_mi_steam", 0, -2.0,
                "Martelo, Caldeira e Triturador",
                "Modern Industrialization: primeiro dia",
                [
                    "O Forge Hammer trabalha sem energia: ele transforma lingote em chapa e tira dois minérios brutos de cada bloco de minério. É por ele que o mod começa.",
                    "A Bronze Boiler queima combustível com água e entrega vapor às máquinas encostadas. O Bronze Macerator é a primeira que compensa: três brutos rendem quatro pós e meio.",
                    "Ordem que economiza bronze: martelo, compressor, caldeira e só então o triturador. Uma caldeira quente sustenta quatro máquinas de bronze.",
                ],
                [
                    make_item_task("alt_mi_fh", "modern_industrialization:forge_hammer"),
                    make_item_task("alt_mi_bb", "modern_industrialization:bronze_boiler"),
                    make_item_task("alt_mi_bm", "modern_industrialization:bronze_macerator"),
                ],
                rewards=[make_xp_reward("alt_mi_steam", 90)],
            ),
            quest(
                "alt_mi_elec", 2.5, -2.0,
                "Do Vapor à Eletrônica",
                "Modern Industrialization: cada circuito abre um nível",
                [
                    "O mod avança pelos circuitos. O analógico faz máquinas de baixa tensão; o eletrônico abre química e média tensão; o digital abre aço inox e petróleo pesado. Depois vêm a unidade de processamento e o circuito quântico.",
                    "Não pule etapas. Para o eletrônico você já precisa de turbina a vapor, montadora e forno elétrico de explosão. Feitas à mão, as peças tomam uma tarde; na montadora, saem sozinhas.",
                    "Circuito eletrônico e Advanced Machine Hull servem ao Processador Digital da Era IV. O circuito digital volta na Era VIII, no Núcleo Quântico.",
                ],
                [make_item_task("alt_mi_ec", "modern_industrialization:electronic_circuit_board", 2),
                    make_item_task("alt_mi_an", "modern_industrialization:analog_circuit", 4)],
                deps=["alt_mi_steam"],
                rewards=[make_xp_reward("alt_mi_elec", 150)],
            ),
            quest(
                "alt_ori_start", 0, 0.0,
                "Fundição e Montadora",
                "Oritech: a ordem que funciona",
                [
                    "O Oritech segue uma ordem: Basic Generator, Pulverizer, Powered Furnace, Foundry e Assembler. A montadora pede um lingote de Adamant, e ele só sai da fundição, com diamante e níquel.",
                    "As máquinas maiores têm posições de núcleo em volta. Clique na máquina para ver onde falta Machine Core; ela não liga incompleta.",
                    "A Foundry junta dois materiais: ouro e redstone viram Electrum, ferro e pó de carvão viram aço. A Assembler junta quatro e faz motores e bobinas, base de tudo que vem depois.",
                ],
                [
                    make_item_task("alt_ori_f", "oritech:foundry_block"),
                    make_item_task("alt_ori_a", "oritech:assembler_block"),
                ],
                rewards=[make_xp_reward("alt_ori_start", 100), make_item_reward("alt_ori_start", "oritech:biosteel_ingot", 4)],
            ),
            quest(
                "alt_ori_adv", 2.5, 0.0,
                "Carbono para a Processing Unit",
                "Oritech: plástico, fibra e Electrum",
                [
                    "A Processing Unit leva uma chapa de plástico, uma fibra de carbono, um Electrum e um pó de redstone na montadora. O difícil é ter plástico e fibra sem parar.",
                    "A fibra sai do pó de carvão na centrífuga. O plástico vem de biomassa ou de nafta com areia. Escolha pelo que já sobra: fazenda grande ou refinaria.",
                    "Ela serve a uma rota do Processador Digital. No fim do jogo o Oritech ainda oferece o Heisenberg Compensator no lugar da antimatéria. Faça um lote de dezesseis; tudo pede mais.",
                ],
                [make_item_task("alt_ori_pu", "oritech:carbon_fibre_strands", 8)],
                deps=["alt_ori_start"],
                rewards=[make_xp_reward("alt_ori_adv", 150)],
            ),
            quest(
                "alt_eio", 5.5, -1.0,
                "Alloy Smelter e Conduítes",
                "Ender IO: várias redes em um bloco",
                [
                    "Máquinas do Ender IO não funcionam vazias: elas precisam de um capacitor no espaço próprio. É o motivo de quase todo “está com energia e não liga”.",
                    "O Alloy Smelter junta até três materiais em uma liga. Com Conduit Binder você faz conduítes, que passam energia, item, fluido e redstone pelo mesmo bloco.",
                    "Capacitor de camada dupla deixa as máquinas mais rápidas e serve a uma rota da Era IV. Clique na ponta do conduíte com a chave para escolher entrada, saída e filtro.",
                ],
                [
                    make_item_task("alt_eio_as", "enderio:alloy_smelter"),
                    make_item_task("alt_eio_cb", "enderio:conduit_binder", 8),
                ],
                rewards=[make_xp_reward("alt_eio", 100), make_item_reward("alt_eio", "enderio:double_layer_capacitor", 1)],
            ),
            quest(
                "alt_pnc_start", 0, 2.0,
                "Ar Comprimido",
                "PneumaticCraft: pressão tem limite",
                [
                    "O Air Compressor queima carvão e enche os tubos com ar. As máquinas gastam essa pressão como outros mods gastam energia.",
                    "Tubo comum aguenta 5 bar. Passou disso, ele pode explodir. Ponha um Pressure Gauge e desligue o compressor por redstone antes do limite, ou use um módulo de segurança para soltar o excesso.",
                    "Ponta de tubo aberta vaza sem parar. Feche o circuito e observe o ponteiro por um minuto: se cai com tudo desligado, há vazamento.",
                ],
                [
                    make_item_task("alt_pnc_c", "pneumaticcraft:air_compressor"),
                    make_item_task("alt_pnc_t", "pneumaticcraft:pressure_tube", 8),
                ],
                rewards=[make_xp_reward("alt_pnc_start", 100), make_item_reward("alt_pnc_start", "pneumaticcraft:pressure_gauge", 1)],
            ),
            quest(
                "alt_pnc_pcb", 2.5, 2.0,
                "Placa de Circuito",
                "PneumaticCraft: luz, ácido e paciência",
                [
                    "A placa verde começa com plástico. Exponha a Empty PCB na UV Light Box, e só depois mergulhe no Etching Tank. A exposição define a chance de dar certo; em cem por cento você não perde nenhuma.",
                    "A placa gravada recebe transistores e capacitores, que vêm da câmara de pressão. O tanque aceita 25 placas de uma vez, então prepare um lote.",
                    "Ela entra em uma rota do Controlador Aeroespacial e abre os drones. Erro comum: tirar a placa da luz cedo para ganhar tempo e perder metade no ácido.",
                ],
                [make_item_task("alt_pnc_pcb", "pneumaticcraft:printed_circuit_board")],
                deps=["alt_pnc_start"],
                rewards=[make_xp_reward("alt_pnc_pcb", 175)],
            ),
            quest(
                "alt_if_plastic", 5.5, 1.5,
                "Látex e Plástico",
                "Industrial Foregoing: a borracha vem da árvore",
                [
                    "O Fluid Extractor tira látex de um tronco encostado. Acácia rende mais, carvalho-escuro vem depois e carvalho comum rende pouco. O tronco se gasta devagar e precisa ser trocado.",
                    "A Latex Processing Unit usa 75 mB de látex e 1.000 mB de água para cada bolinha de borracha seca. Junte as bolinhas em borracha e leve ao forno para fazer plástico.",
                    "O plástico abre as outras máquinas do mod. Automatize a troca do tronco com um colocador de blocos antes de aumentar, porque é ela que costuma parar tudo.",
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
        "subtitle": "Estoque em uma tela, entrada e saída automáticas e fabricação sob pedido",
        "icon": "ae2:controller",
        "quests": [
            quest(
                "ae_start", 0, -1.5,
                "Quartzo Certus e Inscriber",
                "AE2: começa em um meteorito",
                [
                    "Procure um meteorito com a Meteorite Compass. No centro dele há um Mysterious Cube; quebre-o para receber as prensas do Inscriber. Em volta crescem os cristais de Certus.",
                    "O Charger carrega o quartzo. Jogue um quartzo carregado, um redstone e um quartzo do Nether na água para formar Fluix, a base dos cabos.",
                    "Não quebre os blocos que fazem o cristal brotar: eles se desgastam se você minerar errado. Colha só os cristais grandes e volte depois.",
                ],
                [
                    make_item_task("ae_chg", "ae2:charger"),
                    make_item_task("ae_ins", "ae2:inscriber"),
                ],
                rewards=[make_xp_reward("ae_start", 100), make_item_reward("ae_start", "ae2:fluix_crystal", 8)],
            ),
            quest(
                "ae_first_net", 2.5, -1.5,
                "Sua Primeira Rede ME",
                "AE2: quatro peças e um cabo",
                [
                    "Cada peça tem um papel. O Energy Acceptor recebe FE. O ME Drive segura as células. A célula guarda os itens. O terminal mostra tudo e serve de bancada.",
                    "Uma célula guarda até 63 tipos. Machados gastos e armaduras com encantamentos diferentes ocupam um tipo cada um, então mantenha isso fora da rede.",
                    "Com um Storage Bus encostado em um controlador de gavetas, o estoque das gavetas aparece no terminal. É a forma mais barata de guardar muito de poucos itens.",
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
                "Canais sem Mistério",
                "AE2: por que o terminal desligou",
                [
                    "Cada aparelho ligado à rede usa um canal. Sem ME Controller, a rede inteira aceita 8. Com ele, cada face entrega 32.",
                    "Cabo comum leva 8 canais e cabo denso leva 32. Saia do controlador com o denso e separe em cabos comuns, um para cada grupo de até 8 aparelhos.",
                    "O cabo inteligente mostra os canais em uso com linhas coloridas. Quando um aparelho aparece sem canal, puxe outra linha de uma face livre em vez de alongar a cheia.",
                ],
                [
                    make_item_task("ae_ctrl", "ae2:fluix_covered_dense_cable", 4),
                    make_item_task("ae_scab", "ae2:fluix_smart_cable", 8),
                ],
                deps=["ae_first_net"],
                rewards=[make_xp_reward("ae_channels", 175)],
            ),
            quest(
                "ae_buses", 7.5, -2.5,
                "Import Bus e Export Bus",
                "AE2: a rede entra e sai das máquinas",
                [
                    "O Import Bus puxa o que está no bloco encostado e guarda na rede. O Export Bus faz o contrário, e só com o que você põe no filtro.",
                    "Exemplo: um Export Bus com carvão no filtro mantém um gerador aceso. Um Import Bus na saída da fazenda guarda a colheita sem você passar lá.",
                    "Cuidado com o Export Bus sem limite, que pode esvaziar o estoque. Cartões de aceleração movem mais itens por vez; use só onde há fila.",
                ],
                [
                    make_item_task("ae_imp", "ae2:import_bus"),
                    make_item_task("ae_exp", "ae2:export_bus"),
                ],
                deps=["ae_first_net"],
                rewards=[make_xp_reward("ae_buses", 125)],
            ),
            quest(
                "ae_autocraft", 7.5, -0.5,
                "Fabricação Automática",
                "AE2: peça e a rede faz",
                [
                    "Grave a receita em um padrão no Pattern Encoding Terminal e guarde no Pattern Provider. Encostado em um Molecular Assembler, ele faz receitas de bancada; encostado em uma máquina, entrega os ingredientes a ela.",
                    "O pedido precisa de uma CPU: um bloco retangular com pelo menos um armazenamento de fabricação. A Crafting Unit sozinha é só parede e não forma a CPU.",
                    "Na máquina, o resultado precisa voltar para a rede. Mande a saída dela para o próprio Pattern Provider. Teste com 1 item antes de pedir 64.",
                ],
                [
                    make_item_task("ae_pp", "ae2:pattern_provider"),
                    make_item_task("ae_ma", "ae2:molecular_assembler"),
                    make_item_task("ae_cpu", "ae2:crafting_unit"),
                    make_item_task("ae_pet", "ae2:pattern_encoding_terminal"),
                ],
                deps=["ae_first_net"],
                rewards=[make_xp_reward("ae_autocraft", 250), make_table_reward("ae_autocraft", "pecas_engenharia", "choice")],
                shape="diamond", size=1.15,
            ),
            quest(
                "rs_start", 0, 2.0,
                "Rede do Refined Storage",
                "A opção sem canais",
                [
                    "Refined Storage não usa canais nem limita tipos por disco. Um disco de 1k guarda mil itens, sejam iguais ou todos diferentes. Quanto mais aparelhos, mais energia ele pede.",
                    "O Controller recebe FE. Encoste ou ligue por cabo o Disk Drive com o disco e a Crafting Grid. Tudo que toca o cabo entra na rede.",
                    "Escolha um sistema para a base principal. O AE2 exige planejar canais e tem mais acessórios; o Refined Storage é direto. Os dois servem ao Controlador Industrial.",
                ],
                [
                    make_item_task("rs_ctrl", "refinedstorage:quartz_enriched_iron", 8),
                    make_item_task("rs_drv", "refinedstorage:disk_drive"),
                    make_item_task("rs_dsk", "refinedstorage:1k_storage_disk"),
                    make_item_task("rs_grd", "refinedstorage:crafting_grid"),
                ],
                rewards=[make_xp_reward("rs_start", 150), make_item_reward("rs_start", "refinedstorage:cable", 12)],
                shape="gear", size=1.15,
            ),
            quest(
                "rs_autocraft", 3, 2.0,
                "Importer, Exporter e Autocrafter",
                "Refined Storage trabalhando sozinho",
                [
                    "Importer guarda na rede o que está no bloco da frente. Exporter entrega o item do filtro. Eles resolvem fornalha, gerador e fazenda sem nenhum padrão.",
                    "Grave receitas na Pattern Grid e ponha no Autocrafter. Receita de bancada ele faz sozinho. Para máquina, aponte o Autocrafter para ela e use um Importer na saída.",
                    "Se o pedido fica parado, quase sempre é a volta: a máquina terminou e ninguém recolheu o produto. O pack também tem discos para químicos do Mekanism.",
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
                "Pipez",
                "O tubo mais simples do pack",
                [
                    "Um tubo, uma chave e pronto. Clique com a chave do Pipez na ponta encostada no bloco de origem para ligar a extração. As outras pontas entregam sozinhas.",
                    "O Universal Pipe leva item, fluido, energia e gás. Se você só precisa de um deles, o tubo próprio é mais barato.",
                    "A melhoria vai na ponta que extrai, não no destino. Ela aumenta a velocidade e libera filtros e distribuição. Se nada anda, a extração está ligada do lado errado.",
                ],
                [
                    make_item_task("log_upipe", "pipez:universal_pipe", 4),
                    make_item_task("log_iupg", "pipez:improved_upgrade"),
                ],
                rewards=[make_xp_reward("log_pipez", 75), make_item_reward("log_pipez", "pipez:wrench", 1)],
            ),
            quest(
                "log_routers", 2.5, -1.5,
                "Modular Router",
                "Um bloco, várias tarefas pequenas",
                [
                    "O Modular Router tem um espaço de item e nove módulos, que rodam em ordem. Um módulo puxa, outro envia, outro larga no chão ou quebra o bloco da frente.",
                    "Exemplo: um Puller tira do baú e um Sender manda para uma máquina à vista. Você troca uma linha de tubos por dois módulos.",
                    "Ele é ótimo em altares e salas bonitas, onde tubo aparece. Para grandes volumes, prefira cabos ou AE2. A ordem dos módulos muda o resultado.",
                ],
                [make_item_task("log_mr", "modularrouters:modular_router")],
                deps=[],
                rewards=[make_xp_reward("log_routers", 100)],
            ),
            quest(
                "log_xnet", 2.5, 1.5,
                "XNet",
                "Uma rede com regras por conexão",
                [
                    "O XNet leva item, fluido, energia e sinal pelo mesmo cabo, em até oito canais. O controlador guarda as regras; cada máquina recebe um conector da cor do cabo.",
                    "A força dele está no detalhe. Você pode manter 16 itens dentro de uma máquina, dar prioridade a um destino ou só agir com sinal de redstone.",
                    "Dê nome aos conectores assim que colocar. Sem nome, a tela vira uma lista de blocos iguais. Comece com um canal só e confirme que funciona.",
                ],
                [
                    make_item_task("log_xctrl", "xnet:controller"),
                    make_item_task("log_xcon", "xnet:connector_blue", 4),
                ],
                deps=[],
                rewards=[make_xp_reward("log_xnet", 125)],
            ),
            quest(
                "log_sfm", 5.0, 0.0,
                "Super Factory Manager",
                "Você escreve o que a fábrica faz",
                [
                    "Ligue as máquinas ao Factory Manager com cabos de inventário e marque cada uma com a Label Gun, por exemplo “entrada”, “forno” e “saida”.",
                    "O programa fica no disco e parece uma frase: EVERY 20 TICKS DO, INPUT FROM entrada, OUTPUT TO forno, END. A tela tem exemplos prontos para copiar.",
                    "Vale a pena quando tubos com filtro começam a virar um nó. Se o programa tem erro, o Manager mostra a linha. Etiqueta escrita diferente do programa é o engano mais comum.",
                ],
                [
                    make_item_task("log_sfm_m", "sfm:manager"),
                    make_item_task("log_sfm_d", "sfm:disk"),
                    make_item_task("log_sfm_g", "sfm:labelgun"),
                ],
                deps=[],
                rewards=[make_xp_reward("log_sfm", 150), make_item_reward("log_sfm", "sfm:cable", 16)],
                shape="gear",
            ),
            quest(
                "log_cc", 7.5, -1.5,
                "Computadores",
                "Um painel para a sua base",
                [
                    "Computadores do CC: Tweaked rodam programas em Lua. Encostados em um Monitor, mostram energia, estoque ou o estado de uma máquina à distância.",
                    "Digite “edit painel” para criar um programa e “painel” para rodar. O nome “startup” faz ele iniciar com o mundo.",
                    "Advanced Peripherals acrescenta leitores para redes, jogador e ambiente. Se um aparelho não aparece, ligue os modems nas duas pontas do cabo com um clique.",
                ],
                [
                    make_item_task("log_cc_c", "computercraft:computer_advanced"),
                    make_item_task("log_cc_m", "computercraft:monitor_normal", 2),
                ],
                deps=[],
                rewards=[make_xp_reward("log_cc", 125)],
                optional=True,
            ),
            quest(
                "log_hnn_builder", 7.5, 1.5,
                "Drops sem Fazenda de Monstros",
                "Hostile Neural Networks",
                [
                    "Um Data Model aprende um monstro. Faça um em branco, use no monstro e derrote alguns deles com o modelo no Deep Learner para subir o nível.",
                    "A Simulation Chamber roda o modelo com energia e gera previsões. O Loot Fabricator troca as previsões pelo item que você escolher: pérola, blaze rod, crânio.",
                    "Isso substitui salas cheias de monstros, que pesam no jogo de todo mundo. No modo de treino a câmara só ensina o modelo, sem gerar itens.",
                ],
                [
                    make_item_task("log_hnn_s", "hostilenetworks:sim_chamber"),
                    make_item_task("log_hnn_l", "hostilenetworks:loot_fabricator"),
                ],
                deps=[],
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
                "Como o ProjectE Funciona Aqui",
                "Troca de sobras por material comum",
                [
                    "O ProjectE dá um valor, o EMC, a muitos itens. Você queima o que sobra e retira material comum: terra, areia, tábua, ferro.",
                    "As peças das eras, os metais dos planetas e os produtos das máquinas ficam sem valor. Elas pedem a própria produção. O mesmo vale para pólvora e cogumelos.",
                    "Use como apoio de construção. Sobrou pedregulho? Vira vidro para a estufa. Faltou processador? Ainda é a fábrica que faz.",
                ],
                [make_checkmark_task("pe_policy", "Entendi quais itens têm EMC e quais não têm")],
                rewards=[make_xp_reward("pe_policy", 50)],
                icon="projecte:philosophers_stone", shape="octagon",
            ),
            quest(
                "pe_stone", 2.5, 0,
                "Transmutar com a Pedra",
                "Carvão que vira combustível melhor",
                [
                    "Com a Pedra Filosofal na mão, clique em um bloco para trocá-lo por outro parecido, como areia e terra. A tecla de carga aumenta a área.",
                    "Na bancada, a pedra junta quatro carvões em um Alchemical Coal. Quatro deles viram um Mobius Fuel, que queima muito mais tempo. A pedra não se gasta na receita.",
                    "A tecla extra do mod abre uma bancada portátil com a pedra na mão. Antes de carregar a área inteira, teste em um bloco: a troca não tem botão de voltar.",
                ],
                [make_item_task("pe_stone", "projecte:mobius_fuel")],
                deps=["pe_policy"],
                rewards=[make_xp_reward("pe_stone", 125)],
            ),
            quest(
                "pe_table", 5.0, 0,
                "Aprender e Retirar na Mesa",
                "A biblioteca de materiais",
                [
                    "A mesa aprende um item quando você o queima nela. A partir daí você retira cópias, pagando com o EMC acumulado.",
                    "Ensine o básico primeiro: um de cada madeira, pedra, corante e metal comum. Depois queime em pilha só o que sobra de verdade na fazenda ou na mina.",
                    "A Klein Star guarda EMC para levar com você. Quatro da menor viram uma Zwei, com quatro vezes mais espaço. O tablet é a versão de bolso da própria mesa. Item sem valor simplesmente não entra; confira o EMC na dica do item antes de insistir.",
                ],
                [make_item_task("pe_table", "projecte:klein_star_zwei")],
                deps=["pe_stone"],
                rewards=[make_xp_reward("pe_table", 175)],
                shape="gear",
            ),
            quest(
                "pe_condenser", 7.5, -1.5,
                "Condensador e Coletor",
                "EMC sem você por perto",
                [
                    "O Energy Condenser recebe um item como alvo e troca tudo o que entra por cópias dele. Ponha o vidro como modelo e mande pedregulho por um tubo.",
                    "O Collector faz EMC com a luz e entrega ao condensador encostado. É lento: serve para manter um estoque, não para uma obra com pressa.",
                    "O condensador só aceita alvo que tenha valor. No pack ele usa dois Processadores Digitais, e o coletor pede um Controlador Industrial.",
                ],
                [make_item_task("pe_cond", "projecte:condenser_mk1")],
                deps=["pe_table"],
                rewards=[make_xp_reward("pe_condenser", 200)],
                optional=True,
            ),
            quest(
                "pe_matters", 7.5, 1.5,
                "Dark Matter e Red Matter",
                "Alquimia que serve ao fim do jogo",
                [
                    "O caminho é o combustível: carvão vira Alchemical Coal, depois Mobius Fuel e, por fim, Aeternalis Fuel. Cada passo usa quatro do anterior e a Pedra Filosofal.",
                    "No pack, a Dark Matter também pede desh e Atomic Alloy, e um lote rende três. Com ostrum, as três viram duas Red Matter mais tarde, na Era VIII.",
                    "Separe uma Red Matter para a Matriz Cósmica. As ferramentas de matéria escura são boas, mas comem o estoque de que a campanha precisa.",
                ],
                [
                    make_item_task("pe_dm", "projecte:dark_matter"),
                    make_item_task("pe_rm", "projecte:aeternalis_fuel"),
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
        "subtitle": "Fusão de itens, bateria gigante, Chaos Guardian e nêutrons",
        "icon": "draconicevolution:awakened_core",
        "quests": [
            quest(
                "de_draconium", 0, -1.5,
                "Draconium",
                "O metal do End",
                [
                    "O minério de Draconium aparece no End e também dentro de cometas por lá. Leve picareta de diamante ou melhor e olhe as ilhas de fora.",
                    "Com ele você faz o Draconium Core, peça de quase tudo no mod. O bloco de Draconium ainda pode ser carregado com energia para receitas maiores.",
                    "Draconium não tem EMC no pack: precisa ser minerado. Fortuna ajuda bastante, então guarde a melhor picareta para essa viagem.",
                ],
                [
                    make_item_task("de_ing", "draconicevolution:draconium_ingot", 8),
                    make_item_task("de_core", "draconicevolution:draconium_core", 2),
                ],
                rewards=[make_xp_reward("de_draconium", 150)],
            ),
            quest(
                "de_fusion", 2.5, -1.5,
                "Fusion Crafting",
                "Um núcleo cercado de injetores",
                [
                    "O item principal vai no Fusion Crafting Core e cada ingrediente vai em um injetor. Os injetores ficam a pelo menos um bloco de distância, virados para o núcleo.",
                    "Cada injetor precisa receber energia. O nível deles também conta: uma receita Wyvern não começa com injetores básicos. O JEI mostra o nível pedido.",
                    "Se nada inicia, confira nesta ordem: direção dos injetores, energia em todos, ingredientes completos e nível.",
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
                "Energy Core",
                "A bateria que cresce em camadas",
                [
                    "O Energy Core começa pequeno e cresce por níveis. Cada nível pede mais blocos de Draconium e redstone em volta dele e guarda muito mais energia.",
                    "Abra a tela e ligue o guia de construção: ele mostra no ar onde vai cada bloco. Quatro estabilizadores ficam em volta, à mesma distância do centro.",
                    "Energy Pylons levam a energia para dentro e para fora. Só compensa quando você produz mais do que gasta; antes disso, uma Induction Matrix ocupa menos.",
                ],
                [make_item_task("de_ecore", "draconicevolution:energy_core")],
                deps=["de_fusion"],
                rewards=[make_xp_reward("de_energy_core", 250)],
                optional=True,
            ),
            quest(
                "de_awakened", 5.0, -0.5,
                "Draconium Desperto",
                "Do Wyvern ao Draconic",
                [
                    "Awakened Draconium sai de uma fusão com blocos de Draconium, núcleos e coração de dragão. Isso exige derrotar o Ender Dragon de novo, então prepare os cristais.",
                    "O Draconic Chestpiece aceita módulos de escudo, voo e energia. O espaço interno é uma grade: módulos maiores ocupam mais casas e precisam caber.",
                    "Na campanha ele chega na Era IX. Carregue antes de sair; o escudo gasta energia para voltar.",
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
                "Chaos Guardian",
                "O combate mais difícil do pack",
                [
                    "As ilhas do caos ficam no End, a cada 10.000 blocos do centro. O guardião protege o cristal de onde saem os Chaos Shards.",
                    "Destrua primeiro os cristais que curam o guardião. Leve arma de longo alcance, escudo cheio e uma bateria reserva. Marque um ponto de volta antes de começar.",
                    "Sobre o Draconic Reactor: se a contenção chegar a zero, ele explode uma área enorme. Só construa longe de tudo e com desligamento automático já testado.",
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
                "Mesa de 81 Espaços",
                "Re:Avaritia: a bancada final",
                [
                    "A Extreme Crafting Table aceita receitas de 9×9. Use o botão de transferência do JEI, porque montar à mão é onde todo mundo erra.",
                    "O Crystal Matrix Ingot vem antes, na Era VIII, com estrela do Nether, calorite e Draconium. Uma estrela rende oito lingotes.",
                    "A mesa usa quatro desses lingotes, o Núcleo Quântico reserva e peças do Create. Se você só fez um núcleo, volte e faça o segundo.",
                ],
                [
                    make_item_task("av_table", "avaritia:extreme_crafting_table"),
                    make_item_task("av_cmat", "avaritia:crystal_matrix_ingot", 2),
                ],
                rewards=[make_xp_reward("av_extreme", 250)],
            ),
            quest(
                "av_neutron", 3.5, 2.0,
                "Coletor de Nêutrons",
                "Um pouquinho por vez",
                [
                    "O Neutron Collector junta Neutron Piles sozinho, sem energia e bem devagar. Coloque cedo, ligue um tubo na saída e esqueça dele.",
                    "No pack, duas pilhas com Draconium, calorite e Atomic Alloy rendem quatro lingotes. O lote deixa a espera bem menor que a receita original.",
                    "O Neutronium Compressor faz singularidades e é opcional. Ele come blocos aos montes; pense nele só com uma mina automática sobrando.",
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
                "Infinity Catalyst",
                "O último projeto",
                [
                    "O catalisador junta o que cada caminho fez de melhor: lingotes de nêutron, Crystal Matrix, mecanismos de precisão e uma Red Matter. Uma receita rende dois.",
                    "Com ele começa o Infinity Ingot, que vira armadura e ferramentas acima de qualquer outra. Não é necessário para terminar a campanha.",
                    "Depois da Ascensão, o núcleo que não se gasta permite fazer lotes. Deixe a produção de nêutron ligada desde já.",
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
                "Flux Networks",
                "Energia sem fio na Era IV",
                [
                    "O Flux Plug recebe energia e joga na rede. O Flux Point tira da rede e entrega à máquina. Os dois precisam estar na mesma rede, escolhida na tela de cada um.",
                    "O Flux Controller recarrega o que está com você: marque armadura, mão ou barra rápida. É assim que muita gente mantém ferramenta e traje sempre cheios.",
                    "Dê uma prioridade mais alta ao que não pode parar, como oxigênio e refrigeração. O carregamento de chunks do mod está desligado; use FTB Chunks.",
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
                "LaserIO",
                "Vários recursos pelo mesmo nó",
                [
                    "O Laser Node encosta em uma máquina e se liga a outro nó por um feixe. Clique em um e depois no outro com a Laser Wrench para criar a ligação.",
                    "Dentro do nó, cada face recebe cartões. Um cartão em extração tira, outro em inserção coloca, e o canal igual faz os dois se encontrarem.",
                    "Comece com um cartão de item para cada lado, no mesmo canal. Depois acrescente fluido e energia no mesmo nó, sem mexer nos tubos.",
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
                "Entangled e Tesseract",
                "Acesso remoto na Era V",
                [
                    "O Entangled Block imita outro bloco à distância. Ligue os dois com o Entangled Binder e o que você conectar nele funciona como se estivesse no original.",
                    "O Tesseract trabalha por canal: um envia, outro recebe itens, fluidos e energia. Ele é melhor quando há vários destinos.",
                    "Os dois exigem que o lado de origem esteja carregado. Eles abastecem colônias que você já alcançou; a primeira viagem continua sendo de foguete.",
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
                "Baú e Tanque por Cores",
                "Ender Storage: três cores, um endereço",
                [
                    "Três faixas de lã em cima do baú formam um código. Todo baú com o mesmo código abre o mesmo estoque, em qualquer dimensão. O tanque faz o mesmo com fluido.",
                    "Clique com corante em cada faixa para mudar a cor. Um diamante no fecho torna o código particular.",
                    "Escolha um código seu logo no início. As três faixas brancas são o primeiro código que todo mundo usa, e itens de estranhos podem aparecer lá.",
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
                "Três Ajudantes da Fábrica",
                "Carregar, medir e descartar",
                [
                    "O carregador sem fio enche baterias e ferramentas de quem passa perto. Bom ao lado da mesa ou da saída da base.",
                    "O Energy Meter vai no meio de um cabo e mostra quanta energia passa por tick. Use antes de culpar o gerador: às vezes o gargalo é o cabo.",
                    "A lixeira apaga o excesso de item, fluido e energia. Preencha o filtro antes de ligar, porque o que entra não volta.",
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
                "Crafter e Teleporte",
                "RFTools Utility",
                [
                    "O Crafter guarda até oito receitas e roda uma depois da outra. Ele resolve compactar pepitas, essências e pó sem precisar de uma rede digital.",
                    "O teleporte usa um transmissor, um receptor e o Dialing Device perto do transmissor para escolher o destino. A viagem gasta energia e, com pouca carga, faz mal.",
                    "Transmissor e receptor chegam na Era V. Dê nome aos receptores: a lista do discador só mostra o nome.",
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
                "Campo de Força",
                "MFFS: paredes feitas de energia",
                [
                    "O Coercion Deriver transforma energia em Fortron. O capacitor guarda e distribui, e o projetor gasta para erguer a parede. Os três precisam da mesma frequência.",
                    "No projetor vai um molde, como cubo ou esfera, e módulos de tamanho. Comece pequeno: o gasto cresce com a área do campo.",
                    "Serve para conter um reator em teste ou fechar um recinto do Projeto Genesis. Pense na queda de energia; a parede some na hora. O projetor é liberado na Era VI.",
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
                "Building Gadgets",
                "Obra grande em poucos cliques",
                [
                    "O gadget de construção coloca fileiras, paredes e escadas. O de troca substitui um bloco por outro na área apontada, bom para mudar o piso inteiro.",
                    "Agache e clique em um bloco para escolher o material. A tecla de menu muda o formato e o alcance. Tudo sai do seu inventário e gasta energia.",
                    "O modelo de copiar e colar chega na Era IV e usa o Template Manager para salvar. Se errou, a tecla de desfazer devolve os últimos passos.",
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
                "Salas Compactas",
                "Uma fábrica dentro de um bloco",
                [
                    "O Personal Shrinking Device leva você para dentro de uma Compact Machine: uma sala vazia do tamanho da máquina. Túneis nas paredes passam item, fluido e energia.",
                    "É ótimo para esconder uma linha barulhenta ou separar um projeto. Uma sala cheia de máquinas pesa igual; compacto não quer dizer leve.",
                    "Na Era V existe também a dimensão de mineração, que poupa a paisagem da superfície. Ela não tem desh, ostrum nem calorite.",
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
                "Fundição do Productive Metalworks",
                "Metal líquido, molde e liga",
                [
                    "A fundição é uma caixa de tijolos refratários com o controlador na parede e o combustível em um tanque. As bobinas de aquecimento ficam na base.",
                    "Minério bruto derretido rende o dobro. Metais líquidos dentro da mesma caixa podem se misturar em uma liga, então derreta um por vez quando não quiser isso.",
                    "O Foundry Tap despeja na mesa ou na bacia. Um molde na mesa decide a forma; molde errado gasta metal na peça errada. Confira antes de abrir.",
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
                "Advanced Generators",
                "Turbinas que crescem com você",
                [
                    "O controlador é o centro. Em volta entram turbinas, entradas de fluido, saída de energia e capacitores. A tela mostra o que cada peça acrescenta.",
                    "A turbina a combustível queima líquidos refinados; a turbina a vapor usa o vapor de caldeiras e reatores. Decida pelo que você já produz.",
                    "Suba o nível das turbinas aos poucos. Uma turbina grande com pouco combustível só liga e desliga.",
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
                "Just Dire Things",
                "Gosma que evolui metal",
                [
                    "A gosma transforma o bloco encostado. Com a primeira, um bloco de ferro vira Ferricore depois de algum tempo. A gosma para e precisa ser alimentada de novo.",
                    "Ferricore faz ferramentas que ganham habilidades. Blazegold, Celestigem e Eclipse Alloy vêm em seguida; Celestigem chega na Era V e Eclipse na VIII.",
                    "As máquinas do mod trabalham no mínimo a cada 4 ticks no pack. Elas clicam, quebram e colocam blocos, e isso cobre muitas automações pequenas.",
                ],
                [
                    make_item_task("p9_jdt_goo", "justdirethings:gooblock_tier1"),
                    make_item_task("p9_jdt_fer", "justdirethings:ferricore_ingot", 4),
                ],
                rewards=[make_xp_reward("p9_jdt", 130)],
            ),
            quest(
                "p9_mek_plus", 0, 0.0,
                "Reciclador e Plantio",
                "Mekanism: More Machine",
                [
                    "O Recycler destrói blocos comuns e às vezes devolve sucata: terra e pedra em cerca de 17% das vezes. A sucata vai para caixas e receitas do mesmo mod.",
                    "A Planting Station cultiva dentro da máquina com uma solução nutritiva. Uma semente de trigo rende cinco trigos e quase sempre devolve a semente.",
                    "Ela pede circuitos Elite, então fica para o meio do jogo. Antes disso, uma fazenda do Create ou a colheita comum resolvem mais barato.",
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
                "AE2 com Acessórios",
                "Gases, estoque mínimo e diagnóstico",
                [
                    "A célula de químicos do Applied Mekanistics guarda gases do Mekanism no mesmo ME Drive. O terminal passa a mostrar oxigênio ao lado de pedra.",
                    "O ME Requester mantém um estoque: você diz “64 circuitos” e ele pede de novo quando baixa. É o que faz a fábrica parecer viva.",
                    "O Network Analyser pinta os canais no mundo e mostra onde falta. Células MEGA guardam muito mais; a maior delas chega na Era VIII.",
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
                "Refined Storage com Acessórios",
                "Alcance e velocidade",
                [
                    "A grade universal reúne várias telas em um item sem fio. Ela cabe no espaço de acessório e abre a rede de longe.",
                    "Cable Tiers traz exportadores e importadores mais rápidos, em níveis. Troque só o que tem fila; o gasto de energia sobe junto.",
                    "Refined Types guarda energia dentro da rede, em disco. Ajuda quem quer uma reserva única em vez de baterias espalhadas.",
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
                "Mineração Pesada",
                "QuarryPlus e Soul Laser",
                [
                    "Três marcadores desenham a área e a quarry escava tudo dentro dela. Ela chega na Era V e aceita encantamentos: Eficiência, Fortuna ou Toque de Seda.",
                    "Ligue a saída a um estoque com lixeira para pedra. Quem esquece isso acorda com a máquina parada e um baú de pedregulho.",
                    "O Soul Laser, na Era VI, tira almas do Warden e alimenta o Soul Surge, que acelera a máquina encostada. No pack a aceleração é moderada para não travar o servidor.",
                ],
                [
                    make_item_task("p9_qp", "quarryplus:quarry"),
                    make_item_task("p9_ifs", "industrialforegoingsouls:soul_surge"),
                ],
                rewards=[make_xp_reward("p9_quarry_souls", 220)],
                optional=True,
            ),
            quest(
                "p9_modbees_mmr", 2.5, 2.0,
                "Colmeia Modular e Paredes Industriais",
                "Estruturas grandes e opcionais",
                [
                    "A colmeia modular reúne várias colmeias em uma estrutura, e a centrífuga modular processa os favos. Compensa depois que você já tem abelhas boas.",
                    "Modular Machinery Reborn é uma base para máquinas criadas sob medida. O pack não define nenhuma máquina dele por enquanto; as carcaças servem como parede de fábrica.",
                    "Uma colmeia avançada comum atende bem até a metade da campanha.",
                ],
                [
                    make_item_task("p9_mbee", "modularbees:modular_centrifuge_core"),
                    make_item_task("p9_mmr", "modular_machinery_reborn:casing_plain", 4),
                ],
                rewards=[make_xp_reward("p9_modbees_mmr", 180)],
                optional=True,
            ),
        ],
    }

    return [ch_energy, ch_mek, ch_alt, ch_net, ch_auto, ch_pe, ch_end, ch_p9_nets, ch_p9_ind]
