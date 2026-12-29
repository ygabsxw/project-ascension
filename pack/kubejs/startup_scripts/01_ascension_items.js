// Project Ascension — Phase 4 Progression Milestone & Exploration Items
// Original namespace `ascension`, deterministic IDs, PT-BR display names.

StartupEvents.registry("item", (event) => {
  const items = [
    // Era II -> X Milestone Components
    { id: "ascension:mechanical_assembly", name: "Conjunto Mecânico", rarity: "uncommon" },
    { id: "ascension:electrical_core", name: "Núcleo Elétrico", rarity: "uncommon" },
    { id: "ascension:digital_processor", name: "Processador Digital", rarity: "rare" },
    { id: "ascension:industrial_controller", name: "Controlador Industrial", rarity: "rare" },
    { id: "ascension:aerospace_controller", name: "Controlador Aeroespacial", rarity: "rare" },
    { id: "ascension:lunar_sample", name: "Amostra Lunar", rarity: "uncommon" },
    { id: "ascension:martian_sample", name: "Amostra Marciana", rarity: "rare" },
    { id: "ascension:orbital_beacon", name: "Farol Orbital", rarity: "rare" },
    { id: "ascension:quantum_core", name: "Núcleo Quântico", rarity: "epic" },
    { id: "ascension:cosmic_matrix", name: "Matriz Cósmica", rarity: "epic" },
    { id: "ascension:ascension_core", name: "Núcleo de Ascensão", rarity: "epic", glow: true },
    // Exploration & Ocean Catalysts (all have craftable fallback or multi-source loot)
    { id: "ascension:abyssal_catalyst", name: "Catalisador Abissal", rarity: "rare" },
    { id: "ascension:pressure_alloy", name: "Liga de Pressão", rarity: "rare" },
    { id: "ascension:ancient_telemetry_chip", name: "Chip de Telemetria Antigo", rarity: "uncommon" },
  ];

  items.forEach((def) => {
    const builder = event.create(def.id).displayName(def.name).rarity(def.rarity);
    if (def.glow) {
      builder.glow(true);
    }
  });
});
