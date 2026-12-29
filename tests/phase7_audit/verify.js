// Somente na instância isolada de desenvolvimento. Executar após o mapeamento.
ServerEvents.commandRegistry(event => {
  event.register(event.commands.literal("ascension_endgame").requires(src => src.hasPermission(2)).executes(ctx => {
    const server = ctx.source.server
    const access = server.registryAccess()
    const proxy = Java.loadClass("moze_intel.projecte.api.proxy.IEMCProxy").INSTANCE
    const value = proxy["getValue(net.minecraft.world.item.ItemStack)"]
    const ids = []
    const emc = {}
    access.registries().forEach(entry => {
      if (String(entry.key().location()) !== "minecraft:item") return
      entry.value().keySet().forEach(key => {
        const id = String(key)
        ids.push(id)
        const amount = Number(value.call(proxy, Item.of(id)))
        if (amount > 0) emc[id] = amount
      })
    })
    const TierInput = Java.loadClass("committee.nova.mods.avaritia.api.common.crafting.TierInput")
    const key = {
      O: "minecraft:obsidian", C: "avaritia:crystal_matrix_ingot",
      N: "avaritia:neutron_ingot", S: "create:precision_mechanism", R: "projecte:red_matter",
      A: "draconicevolution:awakened_core", G: "ad_astra:calorite_ingot", Q: "ascension:quantum_core",
      P: "mekanism:pellet_antimatter", H: "oritech:heisenberg_compensator",
      M: "draconicevolution:awakened_draconium_ingot", D: "draconicevolution:chaotic_core",
      L: "ascension:pressure_alloy", X: "ascension:cosmic_matrix", B: "ascension:orbital_beacon",
      I: "avaritia:infinity_catalyst", Z: "ascension:ascension_core"
    }
    const grids = {
      "ascension:cosmic_matrix_antimatter": "ARAGQG P ",
      "ascension:cosmic_matrix_oritech": "ARAGQG H ",
      "ascension:ascension_core_chaotic": "MDMLXL B ",
      "ascension:ascension_core_infinity": "NINLXL B ",
      "ascension:industrial_infinity_catalyst": "OOCOOONSNOCSRSCONSNOOOCOO",
      "ascension:infinity_batch": "NCNIZINCN"
    }
    const recipes = {}
    server.getRecipeManager().getRecipes().forEach(holder => {
      const id = String(holder.id())
      if (!id.startsWith("ascension:")) return
      const recipe = holder.value()
      const result = recipe.getResultItem(access)
      recipes[id] = { item: String(result.id), count: result.count, incomplete: recipe.isIncomplete() }
      const extreme = id === "ascension:industrial_infinity_catalyst"
      if (grids[id]) {
        try {
          var grid = grids[id].split("").map(c => c === " " ? Item.empty : Item.of(key[c]))
          var side = extreme ? 5 : 3
          var input = TierInput.of(side, side, grid, 4)
          recipes[id].matches = recipe.matches(input, server.overworld())
          recipes[id].assembled = recipe.assemble(input, access).count
          if (id === "ascension:infinity_batch") {
            recipes[id].returned = String(recipe.getRemainingItems(input).get(4).id)
          }
        } catch (err) { recipes[id].error = String(err) }
      }
    })
    JsonIO.write("kubejs/endgame.json", { ids: ids, emc: emc, recipes: recipes })
    console.info("Ascension endgame: " + Object.keys(recipes).length + " recipes, " + Object.keys(emc).length + " EMC")
    return 1
  }))
})
