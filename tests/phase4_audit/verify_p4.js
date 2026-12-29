// Temporary Phase 4 Live Server Audit Script (EXCLUDED from .mrpack builds).
// Registers /ascension_audit_emc to verify live ProjectE EMC values after EMC mapping completes!

ServerEvents.commandRegistry(function (event) {
  var Commands = event.commands;
  event.register(
    Commands.literal("ascension_audit_emc").executes(function (ctx) {
      try {
        var server = ctx.source.server;
        var regAccess = server.registryAccess();
        var regs = {};
        regAccess.registries().forEach(function (entry) {
          regs[String(entry.key().location().toString())] = entry.value();
        });

        var customItems = [];
        regs["minecraft:item"].keySet().forEach(function (rl) {
          var s = String(rl.toString());
          if (s.indexOf("ascension:") === 0) customItems.push(s);
        });
        customItems.sort();

        var customRecipes = [];
        server.getRecipeManager().getRecipes().forEach(function (holder) {
          var id = String(holder.id().toString());
          if (id.indexOf("ascension:") === 0) customRecipes.push(id);
        });
        customRecipes.sort();

        var emcResults = {};
        var IEMCProxy = Java.loadClass("moze_intel.projecte.api.proxy.IEMCProxy");
        var proxy = IEMCProxy.INSTANCE;
        var getVal = proxy["getValue(net.minecraft.world.item.ItemStack)"];
        var checkItems = [
          "minecraft:cobblestone",
          "minecraft:iron_ingot",
          "minecraft:diamond",
          "ascension:mechanical_assembly",
          "ascension:electrical_core",
          "ascension:digital_processor",
          "ascension:industrial_controller",
          "ascension:aerospace_controller",
          "ascension:orbital_beacon",
          "ascension:quantum_core",
          "ascension:cosmic_matrix",
          "ascension:ascension_core",
          "ad_astra:desh_ingot",
          "ad_astra:ostrum_ingot",
          "ad_astra:calorite_ingot",
          "adastraplanets:abyssium_ingot",
          "draconicevolution:draconium_ingot",
          "draconicevolution:wyvern_core",
          "draconicevolution:chaotic_core",
          "mekanism:pellet_antimatter",
          "avaritia:infinity_ingot",
          "projecte:tome",
        ];
        checkItems.forEach(function (id) {
          emcResults[id] = Number(getVal.call(proxy, Item.of(id)));
        });

        var report = {
          custom_items_count: customItems.length,
          custom_recipes_count: customRecipes.length,
          projecte_emc_check: emcResults,
        };
        JsonIO.write("kubejs/p4_audit_report.json", report);
        console.info("[Phase4Audit] CMD OK: " + JSON.stringify(emcResults));
        return 1;
      } catch (err) {
        console.error("[Phase4Audit] CMD FAILED: " + err);
        return 0;
      }
    })
  );
});
