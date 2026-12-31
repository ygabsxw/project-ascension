// Fase 20 — ajustes seletivos de equipamentos e infraestrutura avançada.
(function () {
  function item(id) {
    return { item: "ascensioncore:" + id };
  }

  function shapedUpgrade(recipe, oldPattern, newPattern, additions) {
    if (JSON.stringify(recipe.pattern) !== JSON.stringify(oldPattern)) {
      return false;
    }

    recipe.pattern = newPattern;
    Object.keys(additions).forEach(function (symbol) {
      recipe.key[symbol] = item(additions[symbol]);
    });
    return true;
  }

  function fusionUpgrade(recipe, ingredientIndex, alloy) {
    var entry = recipe.ingredients && recipe.ingredients[ingredientIndex];
    if (!entry || !entry.consume || entry.ingredient.tag !== "c:ingots/draconium_awakened") {
      return false;
    }

    entry.ingredient = item(alloy);
    return true;
  }

  function upgrade(event, id, outputId, change) {
    var overrides = [];
    event.forEachRecipe({ id: id }, function (recipe) {
      var original = JSON.parse(String(recipe.originalJson));
      if (original.result && original.result.id === outputId && change(original)) {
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
      if (recipe.type !== "powah:energizing" || recipe.ingredients.length !== 4) {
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
      return fusionUpgrade(recipe, 0, "astral_alloy");
    });

    upgrade(event, "draconicevolution:tools/chaotic_bow", "draconicevolution:chaotic_bow", function (recipe) {
      return fusionUpgrade(recipe, 0, "quantum_alloy");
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
