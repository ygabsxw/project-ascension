"""Bancadas por peça ativa. Coordenadas locais, na altura dos pés, com a frente voltada à sala."""
from __future__ import annotations

# A linha da bancada avança em +X quando olha para norte/sul, em +Z quando olha para leste/oeste.
# Uma tupla dentro da linha é uma pilha, de baixo para cima.
PC = "computercraft:computer_normal"
MONITOR = "computercraft:monitor_normal"
RADIO = (PC, MONITOR)
STOVE = ("farmersdelight:stove", "farmersdelight:cooking_pot")
KITCHEN = (STOVE, ("farmersdelight:oak_cabinet", "farmersdelight:cutting_board"))
SHOP = ("lightmanscurrency:cash_register", "lightmanscurrency:display_case")
SIGNAL = ("railways:semaphore", "create:track_signal")
BUOYS = ("hybrid_aquatic:bell_buoy", "hybrid_aquatic:buoy")
OXYGEN = ("ad_astra:oxygen_loader", "ad_astra:oxygen_distributor")
CLEAN = "jurassicreborn:fossil_cleaner"
PROCESS = "jurassicreborn:dna_processor"
GENETICS = (CLEAN, PROCESS)
ENGINEERING = "immersiveengineering:heavy_engineering"
TURBINE = "bigreactors:reinforced_turbinecasing"
CRUSHING = ("mekanism:crusher", "mekanism:enrichment_chamber")
REFINING = ("tfmg:surface_scanner", "tfmg:steel_distillation_controller", "createdieselgenerators:diesel_engine")
RACK = ("ae2:drive", "refinedstorage:machine_casing")
SONAR = "create_submarine:sonar"
BALLAST = "create_submarine:ballast_tank"
PROP = "create_submarine:submarine_propeller"
ALTAR = ("ars_nouveau:arcane_pedestal", "ars_nouveau:source_jar")
FEED = ("farmersdelight:carrot_crate", "farmersdelight:potato_crate")
WORKSHOP = ("immersiveengineering:light_engineering", ENGINEERING)

# Sem ponto marcado, a peça conserva a mobília original. Isso inclui ruas, praças,
# túneis, passarelas, cercados, áreas de cultivo e as seis bases com autoria da F19.
SCENES = {
    # Legado. No campus a bancada fica na sala de rádio, longe das duas estufas.
    "field_lab": [(50, 11, 17, "north", RADIO)],
    # As quatro carcaças decorativas da Era I seguem structure_progression_rules.json.
    "industrial_bunker": [(58, 9, 4, "south", ("factory_blocks:metalbox", "factory_blocks:engineer")),
                          (68, 9, 20, "north", ("factory_blocks:grinder", "factory_blocks:factory"))],
    "aeronautics_hangar": [(24, 3, 4, "south", ("aeronautics:gyroscopic_propeller_bearing", "aeronautics:andesite_propeller"))],
    "rail_depot": [(33, 5, 27, "south", SIGNAL)],
    "abyssal_research_station": [(49, 5, 9, "west", (SONAR,)),
                                 (46, 5, 62, "south", ("create_submarine:oxygene_diffuser", BALLAST))],
    "abandoned_port": [(12, 8, 3, "north", BUOYS)],
    "ocean_platform": [(20, 14, 15, "east", ("tfmg:pumpjack_base", "createdieselgenerators:pumpjack_bearing"))],
    "genesis_digsite_lab": [(4, 7, 14, "east", GENETICS)],
    "genesis_research_paddock": [(51, 4, 55, "north", (CLEAN,))],
    "lunar_crashed_probe": [(62, 6, 37, "east", OXYGEN)],
    "mars_colony_outpost": [(31, 4, 36, "west", OXYGEN)],

    # Comércio, enfermarias, cozinhas e oficinas. Nada nas vias da cidade.
    "city_dt_store_a": [(14, 1, 10, "south", SHOP)],
    "city_mx_shops_a": [(18, 5, 16, "east", KITCHEN)],
    "city_mx_shops_b": [(16, 1, 7, "north", SHOP)],
    "city_mx_clinic_a": [(14, 1, 9, "west", (PC,))],
    "city_mx_clinic_b": [(11, 1, 7, "north", RADIO)],
    "residential_suburb_a": [(45, 16, 15, "west", KITCHEN)],
    "residential_suburb_b": [(25, 17, 14, "north", KITCHEN)],
    "residential_suburb_c": [(22, 15, 15, "north", KITCHEN)],
    "abandoned_hospital_a": [(43, 15, 19, "east", RADIO)],
    "abandoned_hospital_b": [(19, 19, 9, "east", RADIO)],
    "shopping_arcade_a": [(36, 15, 12, "east", SHOP)],
    "shopping_arcade_b": [(24, 15, 46, "north", SHOP)],
    "metro_station_ruin_a": [(18, 6, 33, "south", SIGNAL)],
    "metro_station_ruin_b": [(24, 16, 27, "south", SIGNAL)],
    "medieval_hamlet_a": [(37, 3, 44, "north", (STOVE,))],
    "medieval_hamlet_b": [(42, 3, 44, "north", ("farmersdelight:oak_cabinet",))],
    "medieval_hamlet_c": [(37, 3, 17, "north", (STOVE,))],
    "industrial_village_a": [(15, 3, 43, "east", WORKSHOP)],
    "industrial_village_b": [(46, 3, 17, "east", (ENGINEERING,))],
    "industrial_village_c": [(8, 3, 43, "west", WORKSHOP)],

    # Casas de força, controle da refinaria, linha de montagem, britagem e servidores.
    # usina em peças: coordenadas locais, com piso em y=22 (turbinas A e B nas origens 73,33 e 20,56)
    "abandoned_nuclear_plant_a_turbina": [(28, 23, 9, "south", (TURBINE,)), (28, 23, 29, "north", (TURBINE,))],
    "abandoned_nuclear_plant_b_turbina": [(31, 23, 10, "south", (TURBINE, TURBINE))],
    "oil_refinery_complex_a": [(56, 3, 47, "west", REFINING), (54, 8, 49, "south", ("pneumaticcraft:refinery", "pneumaticcraft:small_tank"))],
    "oil_refinery_complex_b": [(10, 3, 76, "north", REFINING), (10, 8, 75, "south", ("pneumaticcraft:refinery", "pneumaticcraft:small_tank"))],
    "oil_refinery_complex_c": [(25, 3, 62, "east", REFINING), (26, 3, 68, "east", ("pneumaticcraft:refinery", "pneumaticcraft:small_tank"))],
    "automotive_factory_a": [(42, 3, 30, "west", ("modern_industrialization:steel_compressor",))],
    "automotive_factory_b": [(29, 3, 49, "south", ("modern_industrialization:steel_compressor", ENGINEERING))],
    "deep_mining_shaft_a": [(18, 17, 50, "north", CRUSHING)],
    "deep_mining_shaft_b": [(60, 19, 31, "west", CRUSHING)],
    "hydroelectric_dam_a": [(15, 12, 64, "north", (TURBINE, TURBINE))],
    "hydroelectric_dam_b": [(34, 12, 59, "west", (TURBINE,)), (34, 12, 63, "west", (TURBINE,))],
    "abandoned_data_center_a": [(38, 8, 35, "west", RACK), (15, 8, 9, "north", RADIO)],
    "abandoned_data_center_b": [(38, 3, 11, "south", RACK), (39, 8, 8, "west", RADIO)],
    "abandoned_data_center_c": [(49, 8, 11, "south", (RACK[0],)), (47, 8, 11, "south", (RACK[1],)), (45, 8, 8, "east", RADIO)],

    # Peças de sinalização guardadas nos porões. A água dos naufrágios é explícita.
    "atlantis_temple_shrine": [(15, 3, 26, "north", ALTAR)],
    "cargo_shipwreck_a": [(23, 6, 7, "west", BUOYS)],
    "cargo_shipwreck_b": [(14, 8, 20, "north", BUOYS)],
    "research_vessel_wreck_a": [(45, 13, 17, "east", BUOYS)],
    "research_vessel_wreck_b": [(12, 9, 12, "east", BUOYS)],
    "crashed_submarine_a": [(31, 6, 17, "west", (SONAR,)), (64, 2, 15, "west", (BALLAST, PROP))],
    "crashed_submarine_b": [(17, 11, 27, "north", (SONAR, BALLAST)), (39, 11, 17, "south", (PROP,))],
    "coastal_lighthouse_drydock_a": [(22, 11, 23, "north", BUOYS)],
    "coastal_lighthouse_drydock_b": [(7, 12, 25, "west", BUOYS)],

    # Genesis. A ala de genética é opcional no jigsaw, o núcleo de operações é garantido.
    "genesis_ops_hub": [(4, 8, 5, "east", GENETICS)],
    "genesis_wing_genetics": [(11, 3, 8, "west", GENETICS)],
    "genesis_visitor_center_a": [(20, 3, 30, "east", GENETICS)],
    "genesis_visitor_center_b": [(19, 9, 26, "north", (PROCESS,))],
    "genesis_aviary_dome_a": [(70, 4, 40, "east", FEED)],
    "genesis_aviary_dome_b": [(59, 11, 43, "west", (FEED[0],))],
    "genesis_aquatic_lagoon_a": [(14, 8, 17, "north", ("create_submarine:pump_controller", BALLAST))],
    "genesis_aquatic_lagoon_b": [(4, 8, 9, "east", ("create_submarine:pump_controller",))],
    "genesis_monorail_quarantine_a": [(55, 3, 10, "north", SIGNAL)],
    "genesis_monorail_quarantine_b": [(44, 8, 9, "west", SIGNAL)],
    "genesis_predator_rock": [(18, 24, 35, "north", RADIO)],
    "genesis_predator_atoll": [(48, 24, 28, "north", RADIO)],

    # Controle de voo e altares no sopé das ruínas, separados do acampamento.
    "terrestrial_launch_center_a": [(7, 8, 10, "north", RADIO)],
    "terrestrial_launch_center_b": [(17, 13, 17, "north", RADIO)],
    "outer_planets_sanctuary_a": [(28, 3, 25, "south", ALTAR)],
    "outer_planets_sanctuary_b": [(28, 3, 31, "south", ALTAR)],
    "outer_planets_sanctuary_c": [(38, 5, 33, "north", (ALTAR[0],)), (37, 5, 34, "west", (ALTAR[1],))],
}
