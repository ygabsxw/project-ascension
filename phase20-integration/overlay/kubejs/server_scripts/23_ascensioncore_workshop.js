// Rotas de especialização. Equipamentos no gabarito voltam com seus componentes.
(function () {
  function fixture(event, name, result, pattern, key, equipment) {
    event.shaped(result, pattern, key).keepIngredient(equipment).id("ascensioncore:" + name);
  }

  ServerEvents.recipes(function (event) {
    fixture(event, "workshop_drill_batch", "4x create:mechanical_drill", ["ALA", "CPC", " L "], {
      A: "create:andesite_alloy",
      L: "ascensioncore:ascendium_ingot",
      C: "create:andesite_casing",
      P: "ascensioncore:ascendium_pickaxe",
    }, "ascensioncore:ascendium_pickaxe");

    fixture(event, "workshop_scuba_upgrade", "pneumaticcraft:scuba_upgrade", ["LTH", "PRP", " B "], {
      L: "#pneumaticcraft:upgrade_components",
      T: "pneumaticcraft:advanced_pressure_tube",
      H: "ascensioncore:abyssal_helmet",
      P: "#pneumaticcraft:plastic_sheets",
      R: "pneumaticcraft:regulator_tube_module",
      B: "ascensioncore:abyssium_ingot",
    }, "ascensioncore:abyssal_helmet");

    fixture(event, "workshop_wireless_boosters", "4x ae2:wireless_booster", ["FCE", "AMA"], {
      F: "#c:dusts/fluix",
      C: "#ae2:all_certus_quartz",
      E: "#c:dusts/ender_pearl",
      A: "ascensioncore:lunarium_ingot",
      M: "ascensioncore:orbital_amulet",
    }, "ascensioncore:orbital_amulet");

    event.custom({
      type: "powah:energizing",
      energy: 2500000,
      ingredients: [{ tag: "c:gems/emerald" }, { tag: "c:gems/emerald" }, { item: "ascensioncore:solarite_ingot" }],
      result: { id: "powah:crystal_spirited", count: 3 },
    }).id("ascensioncore:workshop_spirited_batch");

    event.shaped("justdirethings:template_eclipsealloy", [" X ", "SBC", " X "], {
      X: "justdirethings:eclipsealloy_ingot",
      S: "ascensioncore:solarite_ingot",
      B: "justdirethings:upgrade_blank",
      C: "ascensioncore:cryonite_crystal",
    }).id("ascensioncore:workshop_eclipse_template");

    // Uma peça de expedição serve como molde. Mantém a netherita, a célula,
    // o circuito, o HDPE e todo o polônio da rota com duas ligas.
    [
      ["helmet", "helmet", "abyssal_helmet"],
      ["bodyarmor", "chestplate", "lunar_chestplate"],
      ["pants", "leggings", "solar_leggings"],
      ["boots", "boots", "cryogenic_boots"],
    ].forEach(function (piece) {
      var equipment = "ascensioncore:" + piece[2];
      fixture(event, "workshop_mekasuit_" + piece[0], "mekanism:mekasuit_" + piece[0],
        ["LCM", "PNP", "AEA"], {
          L: "ascensioncore:interplanetary_alloy",
          C: "#c:circuits/ultimate",
          M: equipment,
          P: "mekanism:hdpe_sheet",
          N: "minecraft:netherite_" + piece[1],
          A: "#c:pellets/polonium",
          E: "mekanism:basic_induction_cell",
        }, equipment);
    });

    fixture(event, "workshop_quantum_rings", "2x ae2:quantum_ring", ["VLA", "ECD", " ML"], {
      V: "ascensioncore:voidium_ingot",
      L: "ae2:logic_processor",
      A: "ascensioncore:astralium_ingot",
      E: "ae2:engineering_processor",
      C: "ae2:energy_cell",
      D: "#ae2:smart_dense_cable",
      M: "ascensioncore:dimensional_ring",
    }, "ascensioncore:dimensional_ring");
  });
})();
