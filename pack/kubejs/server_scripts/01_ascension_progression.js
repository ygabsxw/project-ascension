// Project Ascension — Phase 7 Progression Recipes & Canonical Tags
// Every Era Milestone (II -> X) provides >= 2 concrete alternative routes using verified real IDs.
// Preserves vanilla, decoration, QoL, early magic, and basic machines.

ServerEvents.tags("item", (event) => {
  event.add("ascension:era1_metal_pickaxes", [
    "minecraft:iron_pickaxe",
    "minecraft:golden_pickaxe",
    "minecraft:diamond_pickaxe",
    "minecraft:netherite_pickaxe",
  ]);

  event.add("ascension:era3_generators", [
    "createaddition:alternator",
    "mekanismgenerators:wind_generator",
    "mekanismgenerators:heat_generator",
    "immersiveengineering:dynamo",
  ]);

  event.add("ascension:era5_storage_controllers", [
    "ae2:controller",
    "refinedstorage:controller",
  ]);

  event.add("ascension:era6_power_cores", [
    "mekanismgenerators:fission_reactor_casing",
    "bigreactors:basic_reactorcontroller",
    "powah:reactor_starter",
    "modern_industrialization:turbo_machine_hull",
  ]);
});

ServerEvents.recipes((event) => {
  // =========================================================================
  // ERA II (Metais -> Mecânica): ascension:mechanical_assembly (2 routes)
  // =========================================================================
  // Route A: Create kinetic engineering
  event.shaped("ascension:mechanical_assembly", ["PBP", "ACA", "PBP"], {
    P: "#c:plates/iron",
    B: "create:brass_ingot",
    A: "create:andesite_alloy",
    C: "create:brass_casing",
  }).id("ascension:mechanical_assembly_create");

  // Route B: Industrial metallurgy (IE / MI / unified steel & bronze)
  event.shaped("ascension:mechanical_assembly", ["SIS", "GCG", "SIS"], {
    S: "#c:ingots/steel",
    I: "#c:ingots/bronze",
    G: "#c:gears/iron",
    C: "immersiveengineering:component_iron",
  }).id("ascension:mechanical_assembly_industrial");

  // =========================================================================
  // ERA III (Mecânica -> Elétrica): ascension:electrical_core (2 routes)
  // =========================================================================
  // Route A: Create + Crafts & Additions (SU -> FE)
  event.shaped("ascension:electrical_core", ["CTC", "MAM", "CEC"], {
    C: "createaddition:copper_spool",
    T: "create:electron_tube",
    M: "ascension:mechanical_assembly",
    A: "createaddition:alternator",
    E: "#c:ingots/electrum",
  }).id("ascension:electrical_core_create");

  // Route B: Immersive Engineering / Mekanism / Powah
  event.shaped("ascension:electrical_core", ["LRL", "MDM", "LCL"], {
    L: "immersiveengineering:coil_lv",
    R: "minecraft:redstone_block",
    M: "ascension:mechanical_assembly",
    D: "immersiveengineering:dynamo",
    C: "powah:dielectric_casing",
  }).id("ascension:electrical_core_industrial");

  // =========================================================================
  // ERA IV (Elétrica -> Digital): ascension:digital_processor (3 routes)
  // =========================================================================
  // Route A: Mekanism
  event.shaped("ascension:digital_processor", ["AIA", "CEC", "AIA"], {
    A: "mekanism:alloy_reinforced",
    I: "mekanism:advanced_control_circuit",
    C: "mekanism:steel_casing",
    E: "ascension:electrical_core",
  }).id("ascension:digital_processor_mekanism");

  // Route B: Modern Industrialization
  event.shaped("ascension:digital_processor", ["PHP", "BEB", "PHP"], {
    P: "modern_industrialization:electronic_circuit",
    H: "modern_industrialization:advanced_machine_hull",
    B: "#c:plates/steel",
    E: "ascension:electrical_core",
  }).id("ascension:digital_processor_mi");

  // Route C: Oritech + Ender IO
  event.shaped("ascension:digital_processor", ["PUP", "CEC", "PUP"], {
    P: "oritech:processing_unit",
    U: "oritech:biosteel_ingot",
    C: "enderio:double_layer_capacitor",
    E: "ascension:electrical_core",
  }).id("ascension:digital_processor_oritech");

  // ProjectE Era IV alignment: Philosopher's Stone integrates Electrical Core
  event.remove({ output: "projecte:philosophers_stone" });
  event.shaped("projecte:philosophers_stone", ["RGR", "GDG", "RER"], {
    R: "minecraft:redstone",
    G: "minecraft:glowstone_dust",
    D: "minecraft:diamond",
    E: "ascension:electrical_core",
  }).id("ascension:philosophers_stone");

  // =========================================================================
  // ERA V (Digital -> Nuclear): ascension:industrial_controller (2 routes)
  // =========================================================================
  // Route A: Applied Energistics 2
  event.shaped("ascension:industrial_controller", ["EFE", "DCD", "EFE"], {
    E: "ae2:engineering_processor",
    F: "ae2:fluix_crystal",
    D: "ascension:digital_processor",
    C: "ae2:controller",
  }).id("ascension:industrial_controller_ae2");

  // Route B: Refined Storage
  event.shaped("ascension:industrial_controller", ["AQA", "DCD", "AQA"], {
    A: "refinedstorage:advanced_processor",
    Q: "refinedstorage:quartz_enriched_iron",
    D: "ascension:digital_processor",
    C: "refinedstorage:controller",
  }).id("ascension:industrial_controller_rs");

  // ProjectE Era V alignment: Transmutation Table integrates Digital Processor
  event.remove({ output: "projecte:transmutation_table" });
  event.shaped("projecte:transmutation_table", ["OSO", "SPS", "ODO"], {
    O: "minecraft:obsidian",
    S: "minecraft:stone",
    P: "projecte:philosophers_stone",
    D: "ascension:digital_processor",
  }).id("ascension:transmutation_table");

  // =========================================================================
  // OCEAN / EXPLORATION CATALYSTS (Fallback craftable so RNG never softlocks)
  // =========================================================================
  event.shaped("ascension:abyssal_catalyst", ["PQP", "OCO", "PQP"], {
    P: "minecraft:prismarine_crystals",
    Q: "minecraft:nautilus_shell",
    O: "create_submarine:oxygene_diffuser",
    C: "minecraft:heart_of_the_sea",
  }).id("ascension:abyssal_catalyst_craft");

  event.shaped("2x ascension:pressure_alloy", ["SBS", "LAL", "SBS"], {
    S: "#c:plates/steel",
    B: "#c:plates/brass",
    L: "#c:ingots/lead",
    A: "ascension:abyssal_catalyst",
  }).id("ascension:pressure_alloy");

  // =========================================================================
  // ERA VI (Nuclear -> Espacial): ascension:aerospace_controller (2 routes)
  // ALL ingredients 100% Earth-obtainable! Unlocks 1st rocket BEFORE megareactor.
  // =========================================================================
  // Route A: Mekanism Fission / Energy + Powah
  event.shaped("ascension:aerospace_controller", ["SFS", "ICI", "SFS"], {
    S: "#c:plates/steel",
    F: "mekanismgenerators:fission_reactor_casing",
    I: "ascension:industrial_controller",
    C: "mekanism:elite_control_circuit",
  }).id("ascension:aerospace_controller_mekanism");

  // Route B: Powah / Extreme Reactors / PneumaticCraft
  event.shaped("ascension:aerospace_controller", ["SRS", "ICI", "SPS"], {
    S: "#c:plates/steel",
    R: "powah:crystal_niotic",
    I: "ascension:industrial_controller",
    C: "bigreactors:basic_reactorcontroller",
    P: "pneumaticcraft:printed_circuit_board",
  }).id("ascension:aerospace_controller_reactors");

  // Integrate Aerospace Controller into Ad Astra NASA Workbench (100% Earth-only!)
  event.remove({ output: "ad_astra:nasa_workbench" });
  event.shaped("ad_astra:nasa_workbench", ["SLS", "RAR", "SBS"], {
    S: "#c:plates/steel",
    L: "minecraft:redstone_torch",
    R: "minecraft:redstone_block",
    A: "ascension:aerospace_controller",
    B: "minecraft:crafting_table",
  }).id("ascension:nasa_workbench");

  // =========================================================================
  // ERA VII (Espacial -> Interplanetária): Lunar/Martian Samples & Orbital Beacon
  // =========================================================================
  event.shaped("ascension:lunar_sample", ["MSM", "SDS", "MSM"], {
    M: "ad_astra:moon_stone",
    S: "#c:ingots/steel",
    D: "ad_astra:desh_ingot",
  }).id("ascension:lunar_sample_moon");

  event.shaped("ascension:martian_sample", ["MSM", "SOS", "MSM"], {
    M: "ad_astra:mars_stone",
    S: "#c:ingots/steel",
    O: "ad_astra:ostrum_ingot",
  }).id("ascension:martian_sample_mars");

  // Route A: Lunar expedition + Aerospace Controller
  event.shaped("2x ascension:orbital_beacon", ["DLD", "EAE", "DLD"], {
    D: "ad_astra:desh_ingot",
    L: "ascension:lunar_sample",
    E: "powah:crystal_spirited",
    A: "ascension:aerospace_controller",
  }).id("ascension:orbital_beacon_lunar");

  // Route B: Martian expedition + Aerospace Controller
  event.shaped("2x ascension:orbital_beacon", ["OMO", "EAE", "OMO"], {
    O: "ad_astra:ostrum_ingot",
    M: "ascension:martian_sample",
    E: "mekanism:alloy_atomic",
    A: "ascension:aerospace_controller",
  }).id("ascension:orbital_beacon_martian");

  // Post-discovery automation: reproduce Desh / Ostrum after bringing back a real sample
  event.shaped("4x ad_astra:desh_ingot", ["SGS", "GLG", "SGS"], {
    S: "#c:ingots/steel",
    G: "minecraft:gold_ingot",
    L: "ascension:lunar_sample",
  }).keepIngredient("ascension:lunar_sample").id("ascension:automate_desh_from_sample");

  event.shaped("4x ad_astra:ostrum_ingot", ["SDS", "DMD", "SDS"], {
    S: "#c:ingots/steel",
    D: "minecraft:diamond",
    M: "ascension:martian_sample",
  }).keepIngredient("ascension:martian_sample").id("ascension:automate_ostrum_from_sample");

  // Bonus shortcut using Ancient Telemetry Chip (exploration reward, non-mandatory)
  event.shaped("2x ascension:digital_processor", ["CTC", "TET", "CTC"], {
    C: "ascension:ancient_telemetry_chip",
    T: "#c:plates/steel",
    E: "ascension:electrical_core",
  }).id("ascension:telemetry_chip_processor_shortcut");

  // =========================================================================
  // ERA VIII (Interplanetária -> Cósmica): ascension:quantum_core (2 routes)
  // =========================================================================
  // Route A: Mekanism Ultimate + AE2 + Calorite + Draconic Wyvern
  event.shaped("2x ascension:quantum_core", ["CWC", "UOU", "CWC"], {
    C: "ad_astra:calorite_ingot",
    W: "draconicevolution:wyvern_core",
    U: "mekanism:ultimate_control_circuit",
    O: "ascension:orbital_beacon",
  }).id("ascension:quantum_core_mekanism");

  // Route B: Modern Industrialization / Oritech + Calorite + Draconic Wyvern
  event.shaped("2x ascension:quantum_core", ["CWC", "QOQ", "CWC"], {
    C: "ad_astra:calorite_ingot",
    W: "draconicevolution:wyvern_core",
    Q: "modern_industrialization:digital_circuit",
    O: "ascension:orbital_beacon",
  }).id("ascension:quantum_core_mi");

  // =========================================================================
  // A mesma flor de energia pode crescer por etapas. O segundo controlador
  // alimenta a outra máquina sem obrigar a desmontar o armazenamento.
  event.remove({ id: "projecte:collector_mk1" });
  event.shaped("projecte:collector_mk1", ["GTG", "GCG", "GFG"], {
    G: "minecraft:glowstone",
    T: "minecraft:glass",
    C: "ascension:industrial_controller",
    F: "minecraft:furnace",
  }).id("ascension:solar_collector");

  event.remove({ id: "projecte:condenser_mk1" });
  event.shaped("projecte:condenser_mk1", ["ODO", "CAC", "ODO"], {
    O: "minecraft:obsidian",
    D: "minecraft:diamond",
    C: "ascension:digital_processor",
    A: "projecte:alchemical_chest",
  }).id("ascension:network_condenser");

  // Rota orbital em lote. As receitas alquímicas tradicionais continuam válidas.
  event.shaped("3x projecte:dark_matter", ["FAF", "DBD", "FAF"], {
    F: "projecte:aeternalis_fuel",
    A: "mekanism:alloy_atomic",
    D: "ad_astra:desh_ingot",
    B: "minecraft:diamond_block",
  }).id("ascension:orbital_dark_matter");

  event.shaped("2x projecte:red_matter", ["FOF", "DDD", "FOF"], {
    F: "projecte:aeternalis_fuel",
    O: "ad_astra:ostrum_ingot",
    D: "projecte:dark_matter",
  }).id("ascension:orbital_red_matter");

  // Alternativa à cadeia que consome um ovo de dragão e ardósia reforçada.
  event.shaped("8x avaritia:crystal_matrix_ingot", ["DGD", "WSW", "DGD"], {
    D: "minecraft:diamond_block",
    G: "ad_astra:calorite_ingot",
    W: "draconicevolution:draconium_ingot",
    S: "minecraft:nether_star",
  }).id("ascension:crystal_matrix_batch");

  event.shaped("avaritia:extreme_crafting_table", ["CMC", "TQT", "CSC"], {
    C: "avaritia:crystal_matrix_ingot",
    M: "create:mechanical_crafter",
    T: "minecraft:crafting_table",
    Q: "ascension:quantum_core",
    S: "create:precision_mechanism",
  }).id("ascension:extreme_workshop");

  event.shaped("4x avaritia:neutron_ingot", ["DND", "CAC", "DND"], {
    D: "draconicevolution:draconium_ingot",
    N: "avaritia:neutron_pile",
    C: "ad_astra:calorite_ingot",
    A: "mekanism:alloy_atomic",
  }).id("ascension:neutron_batch");

  // Mesa extrema nativa, sem exigir todas as singularidades ou bedrock.
  event.custom({
    type: "avaritia:shaped_table",
    tier: 4,
    pattern: ["OOCOO", "ONSNO", "CSRSC", "ONSNO", "OOCOO"],
    key: {
      O: { item: "minecraft:obsidian" },
      C: { item: "avaritia:crystal_matrix_ingot" },
      N: { item: "avaritia:neutron_ingot" },
      S: { item: "create:precision_mechanism" },
      R: { item: "projecte:red_matter" },
    },
    result: { id: "avaritia:infinity_catalyst", count: 2 },
  }).id("ascension:industrial_infinity_catalyst");

  // Depois do marco final o núcleo funciona como matriz reutilizável.
  event.shaped("8x avaritia:infinity_ingot", ["NCN", "IXI", "NCN"], {
    N: "avaritia:neutron_ingot",
    C: "avaritia:crystal_matrix_ingot",
    I: "avaritia:infinity_catalyst",
    X: "ascension:ascension_core",
  }).keepIngredient("ascension:ascension_core").id("ascension:infinity_batch");

  // ERA IX (Cósmica -> Ascensão): ascension:cosmic_matrix (2 routes)
  // =========================================================================
  // Route A: Mekanism Antimatter + Draconic Awakened + ProjectE Red Matter
  event.shaped("ascension:cosmic_matrix", ["ARA", "GQG", " P "], {
    R: "projecte:red_matter",
    G: "ad_astra:calorite_ingot",
    A: "draconicevolution:awakened_core",
    P: "mekanism:pellet_antimatter",
    Q: "ascension:quantum_core",
  }).id("ascension:cosmic_matrix_antimatter");

  // Route B: Oritech Quantum/AI + Draconic Awakened + ProjectE Red Matter
  event.shaped("ascension:cosmic_matrix", ["ARA", "GQG", " H "], {
    R: "projecte:red_matter",
    G: "ad_astra:calorite_ingot",
    A: "draconicevolution:awakened_core",
    H: "oritech:heisenberg_compensator",
    Q: "ascension:quantum_core",
  }).id("ascension:cosmic_matrix_oritech");

  // =========================================================================
  // ERA X (Ascensão — Objetivo Final): ascension:ascension_core (2 routes)
  // Achievable final milestone without millions-of-items grind!
  // =========================================================================
  // Route A: Industrial + Space + Ocean + Draconic Chaotic + Awakened Draconium
  event.shaped("ascension:ascension_core", ["MCM", "PXP", " O "], {
    M: "draconicevolution:awakened_draconium_ingot",
    C: "draconicevolution:chaotic_core",
    P: "ascension:pressure_alloy",
    X: "ascension:cosmic_matrix",
    O: "ascension:orbital_beacon",
  }).id("ascension:ascension_core_chaotic");

  // Route B: Avaritia Infinity + Cosmic Matrix + Pressure Alloy
  event.shaped("ascension:ascension_core", ["NIN", "PXP", " O "], {
    N: "avaritia:neutron_ingot",
    I: "avaritia:infinity_catalyst",
    P: "ascension:pressure_alloy",
    X: "ascension:cosmic_matrix",
    O: "ascension:orbital_beacon",
  }).id("ascension:ascension_core_infinity");

  // =========================================================================
  // FASE 9 — Integração Tecnológica (preserva integralmente as 37 receitas 0.8.0)
  // =========================================================================
  // Flux Networks (Era IV): controlador sem fio FE integrado ao Núcleo Elétrico
  event.remove({ output: "fluxnetworks:flux_controller" });
  event.shaped("fluxnetworks:flux_controller", ["CBC", "FEF", "CBC"], {
    C: "fluxnetworks:flux_core",
    B: "fluxnetworks:flux_block",
    F: "fluxnetworks:flux_dust",
    E: "ascension:electrical_core",
  }).id("ascension:flux_controller_p9");

  // Entangled (Era V): acesso remoto integrado ao Processador Digital
  event.remove({ output: "entangled:block" });
  event.shaped("entangled:block", ["OEO", "PDP", "OEO"], {
    O: "minecraft:obsidian",
    E: "minecraft:ender_chest",
    P: "minecraft:ender_pearl",
    D: "ascension:digital_processor",
  }).id("ascension:entangled_block_p9");

  // Tesseract (Era V): transporte remoto interdimensional integrado ao Processador Digital
  event.remove({ output: "tesseract:tesseract" });
  event.shaped("tesseract:tesseract", ["SES", "EDE", "SES"], {
    S: "#c:ingots/steel",
    E: "minecraft:ender_eye",
    D: "ascension:digital_processor",
  }).id("ascension:tesseract_p9");

  // Industrial Foregoing: Souls (Era VI): Soul Laser Base integrado ao Controlador Industrial
  event.remove({ output: "industrialforegoingsouls:soul_laser_base" });
  event.shaped("industrialforegoingsouls:soul_laser_base", ["PEP", "ICI", "SDS"], {
    P: "industrialforegoing:plastic",
    E: "minecraft:sculk_catalyst",
    I: "ascension:industrial_controller",
    C: "industrialforegoing:machine_frame_supreme",
    S: "#c:plates/steel",
    D: "minecraft:diamond_pickaxe",
  }).id("ascension:soul_laser_base_p9");

  // QuarryPlus (Era V): mineradora automatizada integrada ao Processador Digital
  event.remove({ output: "quarryplus:quarry" });
  event.shaped("quarryplus:quarry", ["IGI", "GDG", "SPS"], {
    I: "#c:ingots/steel",
    G: "#c:gears/iron",
    D: "ascension:digital_processor",
    S: "minecraft:redstone_block",
    P: "minecraft:diamond_pickaxe",
  }).id("ascension:quarryplus_quarry_p9");

  // =========================================================================
  // FASE 10 — Integração Opcional de Magia, Tech & Mundo (preserva 42 receitas)
  // =========================================================================
  // Ars Creo: roda cinética de Source integrada ao eixo/engrenagem Create
  event.shaped("ars_creo:starbuncle_wheel", ["PSP", "CGC", "PSP"], {
    P: "#c:plates/brass",
    S: "ars_nouveau:source_gem",
    C: "create:cogwheel",
    G: "minecraft:gold_ingot",
  }).id("ascension:starbuncle_wheel_p10");

  // Ars Énergistique: ME Source Jar opcional conectando Source e AE2
  event.shaped("arseng:me_source_jar", ["GSG", "JDJ", "GSG"], {
    G: "#c:glass_blocks",
    S: "ars_nouveau:source_gem",
    J: "ars_nouveau:source_jar",
    D: "ascension:digital_processor",
  }).id("ascension:me_source_jar_p10");

  // Botania Revived: Terrestrial Agglomeration Plate opcional (Era V / mana + aço)
  event.shaped("botania:terra_plate", ["LSL", "MDM", "IRI"], {
    L: "minecraft:lapis_block",
    S: "#c:ingots/steel",
    M: "botania:mana_diamond",
    D: "ascension:electrical_core",
    I: "botania:manasteel_ingot",
    R: "botania:mana_pool",
  }).id("ascension:botania_terra_plate_p10");

  // Reliquary: rota alternativa para Alkahestry Tome com Processador Digital
  event.shaped("reliquary:alkahestry_tome", ["GEG", "DBD", "GRG"], {
    G: "minecraft:glowstone",
    E: "minecraft:ender_eye",
    D: "ascension:digital_processor",
    B: "minecraft:book",
    R: "minecraft:redstone_block",
  }).id("ascension:reliquary_alkahestry_tome_p10");
});
