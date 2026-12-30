// Project Ascension — Phase 14 Cross-Mod Integration, Fuel Unification & Anti-Exploit Fixes
// Preserves 100% of 01_ascension_progression.js (46 recipes) and Phase 13 compatibility fixes.
// All IDs verified against NeoForge 21.1.269 dumps (dist/p3, p5, p9, p10) and installed mod JARs.

ServerEvents.tags("fluid", (event) => {
  // Unify crude oil variants across tech mods so Ad Astra Fuel Refinery accepts all of them.
  event.add("ad_astra:oil", [
    "oritech:still_oil",
    "modern_industrialization:crude_oil",
    "pneumaticcraft:oil",
    "tfmg:crude_oil",
    "createdieselgenerators:crude_oil",
  ]);

  // Unify equivalent refined fuels for Ad Astra rockets and rovers (1:1 fluid equivalence).
  event.add("ad_astra:fuel", [
    "tfmg:kerosene",
    "pneumaticcraft:kerosene",
    "modern_industrialization:boosted_diesel",
    "oritech:still_fuel",
  ]);
});

ServerEvents.recipes((event) => {
  // =========================================================================
  // 1. ANTI-EXPLOIT & PROJECTE / RELIQUARY LOOP PROTECTION
  // =========================================================================
  // Double-lock Tome of Knowledge (also disabled in config/ProjectE/common.toml).
  event.remove({ output: "projecte:tome" });

  // Remove Reliquary Alkahestry Tome positive-EMC duplication loops (redstone -> diamond/emerald)
  // and boss-drop bypass (redstone -> nether_star).
  event.remove({ id: "reliquary:alkahestry/crafting/diamond" });
  event.remove({ id: "reliquary:alkahestry/crafting/emerald" });
  event.remove({ id: "reliquary:alkahestry/crafting/nether_star" });

  // =========================================================================
  // 2. CHEMICALS & LOGISTICS BRIDGE (AE2 <-> Mekanism <-> Create)
  // =========================================================================
  // Optional industrial route for Applied Mekanistics 4k Chemical Storage Cell
  event.shaped("appmek:chemical_storage_cell_4k", ["GRG", "RCR", "SPS"], {
    G: "ae2:quartz_glass",
    R: "minecraft:redstone",
    C: "ae2:cell_component_4k",
    S: "#c:ingots/steel",
    P: "mekanism:alloy_infused",
  }).id("ascension:p14_appmek_chemical_cell_4k_alt");

  // Alternative industrial bridge uniting Create Precision Mechanism + Mekanism + AE2
  event.shaped("2x ascension:digital_processor", ["MPE", "DCD", "EPM"], {
    M: "create:precision_mechanism",
    P: "mekanism:advanced_control_circuit",
    E: "ae2:engineering_processor",
    D: "#c:plates/steel",
    C: "ascension:electrical_core",
  }).id("ascension:p14_precision_digital_bridge");

  // =========================================================================
  // 3. GENETICS FED BY INDUSTRY (Jurassic Reborn <-> Create / Mekanism / IE)
  // =========================================================================
  // Batch field supplies (plaster & bandages) via industrial press/paper supplies
  event.shaped("8x jurassicreborn:plaster_and_bandage", ["WPW", "BCB", "WPW"], {
    W: "#minecraft:wool",
    P: "minecraft:paper",
    B: "minecraft:bone_meal",
    C: "minecraft:clay_ball",
  }).id("ascension:p14_jr_plaster_batch");

  // Batch empty syringes using glass + unified steel plates
  event.shaped("6x jurassicreborn:empty_syringe", ["  N", " G ", "P  "], {
    N: "#c:nuggets/steel",
    G: "#c:glass_blocks",
    P: "#c:plates/iron",
  }).id("ascension:p14_jr_syringe_batch");

  // Optional industrial recipe for DNA Extractor (preserves original Jurassic Reborn recipe)
  event.shaped("jurassicreborn:dna_extractor", ["SPS", "RCR", "SMS"], {
    S: "#c:plates/steel",
    P: "create:precision_mechanism",
    R: "minecraft:redstone",
    C: "ascension:electrical_core",
    M: "mekanism:basic_control_circuit",
  }).id("ascension:p14_jr_dna_extractor_industrial");

  // =========================================================================
  // 4. MAGIC AS AN OPTIONAL ALTERNATIVE ROUTE (NEVER MANDATORY)
  // =========================================================================
  // Magic alternative for Abyssal Catalyst (Ars Nouveau + Botania + Ocean materials)
  event.shaped("ascension:abyssal_catalyst", ["SPS", "MHM", "SPS"], {
    S: "ars_nouveau:source_gem",
    P: "minecraft:prismarine_crystals",
    M: "botania:mana_pearl",
    H: "minecraft:nautilus_shell",
  }).id("ascension:p14_abyssal_catalyst_magic");

  // Craftable research fallback for Ancient Telemetry Chip in Era V so RNG never blocks players
  event.shaped("ascension:ancient_telemetry_chip", ["QGQ", "RDR", "QGQ"], {
    Q: "ae2:certus_quartz_crystal",
    G: "#c:plates/gold",
    R: "minecraft:redstone",
    D: "ascension:digital_processor",
  }).id("ascension:p14_telemetry_chip_research");

  // =========================================================================
  // 5. POST-DISCOVERY AUTOMATION (ERA VIII — NEVER SKIPS FIRST PLANET VISIT)
  // =========================================================================
  // Reproduces Calorite only after crafting a Quantum Core (which requires real Calorite).
  event.shaped("4x ad_astra:calorite_ingot", ["ONO", "DQD", "ONO"], {
    O: "ad_astra:ostrum_ingot",
    N: "minecraft:netherite_scrap",
    D: "draconicevolution:draconium_dust",
    Q: "ascension:quantum_core",
  }).keepIngredient("ascension:quantum_core").id("ascension:p14_automate_calorite_from_core");
});

// Jurassic Reborn 1.4.2 lists seven paintings it never registers. One missing entry makes the game drop the
// whole placeable list, vanilla paintings included, so only those seven names leave the tag.
ServerEvents.tags("painting_variant", (event) => {
  event.remove("minecraft:placeable", [
    "jurassicreborn:alvarezsaurus",
    "jurassicreborn:crassigyrinus",
    "jurassicreborn:hadrosaurus",
    "jurassicreborn:iguanodon",
    "jurassicreborn:ouranosaurus",
    "jurassicreborn:pleuroceras",
    "jurassicreborn:segisaurus",
  ]);
});
