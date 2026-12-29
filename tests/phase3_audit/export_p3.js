// Temporary Phase 3 Registry, Dimension, Structure, Biome & Recipe Audit Script
// EXCLUDED from .mrpack builds.

function p3DumpReg(reg, maxPerMod) {
  var byMod = {};
  var total = 0;
  var allIds = [];
  reg.keySet().forEach(function (rl) {
    var id = String(rl.toString());
    allIds.push(id);
    var ns = id.split(":")[0];
    if (!byMod[ns]) {
      byMod[ns] = { count: 0, ids: [] };
    }
    byMod[ns].count++;
    total++;
    if (maxPerMod <= 0 || byMod[ns].ids.length < maxPerMod) {
      byMod[ns].ids.push(id);
    }
  });
  allIds.sort();
  var sorted = {};
  Object.keys(byMod).sort().forEach(function (k) {
    byMod[k].ids.sort();
    sorted[k] = byMod[k];
  });
  return { total: total, namespaces: Object.keys(sorted).length, byMod: sorted, allIds: allIds };
}

ServerEvents.loaded(function (event) {
  try {
    var outPrefix = "kubejs/exported_p3/";
    var regAccess = event.server.registryAccess();

    var regs = {};
    regAccess.registries().forEach(function (entry) {
      regs[String(entry.key().location().toString())] = entry.value();
    });

    // 1. Loaded mods
    var mods = [];
    Platform.mods.forEach(function (modId, mod) {
      mods.push({
        modId: String(modId),
        name: String(mod.name),
        version: String(mod.version),
      });
    });
    mods.sort(function (a, b) {
      return a.modId.localeCompare(b.modId);
    });
    JsonIO.write(outPrefix + "mods_loaded.json", { total: mods.length, mods: mods });

    // 2. Registries
    var items = p3DumpReg(regs["minecraft:item"], 20);
    var blocks = p3DumpReg(regs["minecraft:block"], 20);
    var fluids = p3DumpReg(regs["minecraft:fluid"], 0);
    var entities = p3DumpReg(regs["minecraft:entity_type"], 0);
    var biomes = p3DumpReg(regs["minecraft:worldgen/biome"], 0);
    var dims = p3DumpReg(regs["minecraft:dimension"], 0);
    var structures = p3DumpReg(regs["minecraft:worldgen/structure"], 0);

    // Full IDs for Phase 3 key namespaces
    var p3Ns = [
      "ad_astra", "adastraplanets", "create_submarine", "create_high_seas",
      "jurassicreborn", "hybrid_aquatic", "aquaculture", "upgrade_aquatic",
      "lostcities", "twilightforest", "aether", "cataclysm", "mowziesmobs",
      "deeperdarker", "alexscaves",
    ];
    var p3Items = {};
    var p3Blocks = {};
    items.allIds.forEach(function (id) {
      var ns = id.split(":")[0];
      if (p3Ns.indexOf(ns) !== -1) {
        if (!p3Items[ns]) p3Items[ns] = [];
        p3Items[ns].push(id);
      }
    });
    blocks.allIds.forEach(function (id) {
      var ns = id.split(":")[0];
      if (p3Ns.indexOf(ns) !== -1) {
        if (!p3Blocks[ns]) p3Blocks[ns] = [];
        p3Blocks[ns].push(id);
      }
    });

    JsonIO.write(outPrefix + "p3_items_full.json", p3Items);
    JsonIO.write(outPrefix + "p3_blocks_full.json", p3Blocks);
    JsonIO.write(outPrefix + "entities_by_mod.json", { total: entities.total, namespaces: entities.namespaces, byMod: entities.byMod });
    JsonIO.write(outPrefix + "biomes.json", { total: biomes.total, namespaces: biomes.namespaces, byMod: biomes.byMod });
    JsonIO.write(outPrefix + "dimensions.json", { total: dims.total, ids: dims.allIds });
    JsonIO.write(outPrefix + "structures.json", { total: structures.total, namespaces: structures.namespaces, byMod: structures.byMod });
    JsonIO.write(outPrefix + "fluids_by_mod.json", { total: fluids.total, namespaces: fluids.namespaces, byMod: fluids.byMod });

    // 3. Recipes summary
    var rmByType = {};
    var rmByNs = {};
    var rmTotal = 0;
    var recTypeReg = regs["minecraft:recipe_type"];
    event.server.getRecipeManager().getRecipes().forEach(function (holder) {
      var id = String(holder.id().toString());
      var ns = id.split(":")[0];
      var rec = holder.value();
      var tKey = recTypeReg ? recTypeReg.getKey(rec.getType()) : null;
      var rType = tKey ? String(tKey.toString()) : String(rec.getType());
      rmByType[rType] = (rmByType[rType] || 0) + 1;
      rmByNs[ns] = (rmByNs[ns] || 0) + 1;
      rmTotal++;
    });
    var sortedByType = {};
    Object.keys(rmByType).sort().forEach(function (k) { sortedByType[k] = rmByType[k]; });
    var sortedByNs = {};
    Object.keys(rmByNs).sort().forEach(function (k) { sortedByNs[k] = rmByNs[k]; });
    JsonIO.write(outPrefix + "recipes_summary.json", {
      total: rmTotal,
      types: Object.keys(sortedByType).length,
      namespaces: Object.keys(sortedByNs).length,
      byType: sortedByType,
      byNamespace: sortedByNs,
    });

    JsonIO.write(outPrefix + "counts.json", {
      mods: mods.length,
      items: items.total,
      blocks: blocks.total,
      fluids: fluids.total,
      entities: entities.total,
      biomes: biomes.total,
      dimensions: dims.total,
      structures: structures.total,
      recipes: rmTotal,
      recipe_types: Object.keys(sortedByType).length,
    });

    console.info(
      "[Phase3Audit] EXPORT OK: mods=" + mods.length +
      " items=" + items.total +
      " blocks=" + blocks.total +
      " fluids=" + fluids.total +
      " entities=" + entities.total +
      " biomes=" + biomes.total +
      " dims=" + dims.total +
      " structures=" + structures.total +
      " recipes=" + rmTotal
    );
  } catch (err) {
    console.error("[Phase3Audit] EXPORT FAILED: " + err);
  }
});
