// Fase 21 — ajustes seletivos de equipamentos e infraestrutura avançada.
(function () {
  function item(id) {
    return { item: "ascensioncore:" + id };
  }

  function shapedUpgrade(recipe, oldPattern, newPattern, additions) {
    if (!recipe.key || JSON.stringify(recipe.pattern) !== JSON.stringify(oldPattern)) {
      return false;
    }

    recipe.pattern = newPattern;
    Object.keys(additions).forEach(function (symbol) {
      recipe.key[symbol] = item(additions[symbol]);
    });
    return true;
  }

  function fusionUpgrade(recipe, ingredientIndex, tag, material) {
    var entry = recipe.ingredients && recipe.ingredients[ingredientIndex];
    if (!entry || !entry.consume || !entry.ingredient || entry.ingredient.tag !== tag) {
      return false;
    }

    entry.ingredient = item(material);
    return true;
  }

  function upgrade(event, id, outputId, change) {
    var serializer = "minecraft:crafting_shaped";
    if (id === "mekanism:atomic_disassembler" || id === "mekanism:digital_miner") serializer = "mekanism:mek_data";
    if (id.indexOf("draconicevolution:") === 0) serializer = "draconicevolution:fusion_crafting";
    if (id === "powah:energizing/nitro_crystal") serializer = "powah:energizing";
    var overrides = [];
    event.forEachRecipe({ id: id }, function (recipe) {
      var original = JSON.parse(String(recipe.originalJson));
      if (original.type === serializer && original.result && original.result.id === outputId &&
          (original.result.count === undefined ? 1 : original.result.count) === (serializer === "powah:energizing" ? 16 : 1) &&
          change(original)) {
        overrides.push(original);
      }
    });

    if (overrides.length !== 1) {
      console.warn("[Ascension Core] Receita base divergente ou ausente: " + id);
      return;
    }

    // Reuses the original serializer and ID, including Mekanism's charge-data recipe.
    var replacement = event.custom(overrides[0]);
    if (!replacement.creationError) {
      replacement.id(id);
      event.remove({ id: id });
    } else {
      console.warn("[Ascension Core] Falha ao registrar substituição: " + id);
    }
  }

  ServerEvents.recipes(function (event) {
    upgrade(event, "mekanism:atomic_disassembler", "mekanism:atomic_disassembler", function (recipe) {
      return shapedUpgrade(recipe, ["AEA", "A#A", " I "], ["AEA", "L#A", "LI "], { L: "ascendium_alloy" });
    });

    upgrade(event, "mekanism:digital_miner", "mekanism:digital_miner", function (recipe) {
      return shapedUpgrade(recipe, ["ACA", "SRS", "TXT"], ["LCA", "SRS", "TXT"], { L: "ascendium_alloy" });
    });

    ["helmet", "bodyarmor", "pants", "boots"].forEach(function (piece) {
      var id = "mekanism:mekasuit_" + piece;
      upgrade(event, id, id, function (recipe) {
        return shapedUpgrade(recipe, ["PCP", "P#P", "AEA"], ["LCL", "P#P", "AEA"], { L: "interplanetary_alloy" });
      });
    });

    upgrade(event, "mekanism:meka_tool", "mekanism:meka_tool", function (recipe) {
      return shapedUpgrade(recipe, ["CoC", "P#P", "AEA"], ["LoC", "P#P", "AEA"], { L: "astral_alloy" });
    });

    upgrade(event, "powah:energizing/nitro_crystal", "powah:crystal_nitro", function (recipe) {
      if (!recipe.ingredients || recipe.ingredients.length !== 4) {
        return false;
      }
      recipe.ingredients.push(item("solar_alloy"));
      return true;
    });

    upgrade(event, "megacells:cells/cell_component_256m", "megacells:cell_component_256m", function (recipe) {
      return shapedUpgrade(
        recipe,
        ["aba", "cdc", "aca"],
        ["qba", "cdc", "acr"],
        { q: "quantum_alloy", r: "cryogenic_alloy" }
      );
    });

    upgrade(event, "draconicevolution:tools/draconic_staff", "draconicevolution:draconic_staff", function (recipe) {
      return fusionUpgrade(recipe, 0, "c:ingots/draconium_awakened", "astral_alloy");
    });

    upgrade(event, "draconicevolution:tools/chaotic_bow", "draconicevolution:chaotic_bow", function (recipe) {
      return fusionUpgrade(recipe, 0, "c:ingots/draconium_awakened", "quantum_alloy");
    });

    upgrade(event, "draconicevolution:tools/draconic_chestpiece", "draconicevolution:draconic_chestpiece", function (recipe) {
      return recipe.techLevel === "draconic" && fusionUpgrade(recipe, 0, "c:ingots/netherite", "thermal_cell");
    });

    [["chaotic_chestpiece", "quantum_alloy"], ["chaotic_pickaxe", "astral_alloy"]].forEach(function (part) {
      var output = "draconicevolution:" + part[0];
      upgrade(event, "draconicevolution:tools/" + part[0], output, function (recipe) {
        return recipe.techLevel === "chaotic" && fusionUpgrade(recipe, 0, "c:ingots/draconium_awakened", part[1]);
      });
    });

    // Demolição em volume pede a primeira oficina. As ferramentas de construção continuam acessíveis.
    upgrade(event, "buildinggadgets2:gadget_destruction", "buildinggadgets2:gadget_destruction", function (recipe) {
      return shapedUpgrade(recipe, ["iri", "ere", "ili"], ["iri", "eRe", "ili"], { R: "precision_rotor" });
    });

    // Resfriamento para a aceleração, sem alterar multiplicador nem custo do fluido.
    upgrade(event, "justdirethings:time_wand", "justdirethings:time_wand", function (recipe) {
      return recipe.key && recipe.key.i && recipe.key.i.item === "justdirethings:ferricore_ingot" &&
        shapedUpgrade(recipe, [" bt", " ib", "i  "], [" bt", " ib", "L  "], { L: "cryogenic_alloy" });
    });

    // A propulsão exige estabilização do End. Antimatéria e provedores ficam intactos.
    var gravity = "mekanism:module_gravitational_modulating_unit";
    upgrade(event, gravity, gravity, function (recipe) {
      return recipe.key && recipe.key.A && recipe.key.A.tag === "c:alloys/ultimate" &&
        shapedUpgrade(recipe, ["A#A", "EPE", "HHH"], ["L#A", "EPE", "HHH"], { L: "void_alloy" });
    });

    // A rota alternativa já usa o cajado Dracônico e, portanto, uma Liga Astral.
    upgrade(event, "draconicevolution:tools/chaotic_staff", "draconicevolution:chaotic_staff", function (recipe) {
      var first = recipe.ingredients && recipe.ingredients[0];
      if (recipe.techLevel !== "chaotic" || !first || !first.consume || !first.ingredient ||
          first.ingredient.item !== "draconicevolution:medium_chaos_frag") return false;
      first.ingredient = item("astral_alloy");
      return true;
    });

    // Alternativa industrial de Era X. A rota atual por Catalisador do Infinito fica disponível.
    event.shaped("4x avaritia:infinity_ingot", ["NCN", "AXA", "NCN"], {
      N: "avaritia:neutron_ingot",
      C: "avaritia:crystal_matrix_ingot",
      A: "ascensioncore:ascension_alloy",
      X: "ascension:ascension_core",
    }).keepIngredient("ascension:ascension_core").id("ascensioncore:infinity_batch");
  });
})();
