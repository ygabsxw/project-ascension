// Temporary Phase 2 Registry & Recipe Audit Script (EXCLUDED from .mrpack builds).
// Uses KubeJS built-in APIs only (JsonIO, Platform, event.server.registryAccess().registries()).

function p2DumpReg(reg, maxPerMod) {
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
    var outPrefix = "kubejs/exported/";
    var regAccess = event.server.registryAccess();

    // Index all live registries by string key (no ResourceKey class needed)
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

    // 2. Core & dynamic registries
    var items = p2DumpReg(regs["minecraft:item"], 25);
    var blocks = p2DumpReg(regs["minecraft:block"], 60);
    var fluids = p2DumpReg(regs["minecraft:fluid"], 0);
    var entities = p2DumpReg(regs["minecraft:entity_type"], 0);
    var biomes = p2DumpReg(regs["minecraft:worldgen/biome"], 0);
    var dims = p2DumpReg(regs["minecraft:dimension"], 0);

    JsonIO.write(outPrefix + "items_by_mod.json", { total: items.total, namespaces: items.namespaces, byMod: items.byMod });
    JsonIO.write(outPrefix + "blocks_by_mod.json", { total: blocks.total, namespaces: blocks.namespaces, byMod: blocks.byMod });
    JsonIO.write(outPrefix + "fluids_by_mod.json", { total: fluids.total, namespaces: fluids.namespaces, byMod: fluids.byMod });
    JsonIO.write(outPrefix + "entities_by_mod.json", { total: entities.total, namespaces: entities.namespaces, byMod: entities.byMod });
    JsonIO.write(outPrefix + "biomes.json", { total: biomes.total, namespaces: biomes.namespaces, byMod: biomes.byMod });
    JsonIO.write(outPrefix + "dimensions.json", { total: dims.total, ids: dims.allIds });

    // 3. Material tags
    var tagRoots = [
      "c:ores", "c:raw_materials", "c:ingots", "c:dusts",
      "c:plates", "c:gears", "c:nuggets", "c:storage_blocks",
      "c:wires", "c:rods", "c:gems",
    ];
    var tagsOut = {};
    regs["minecraft:item"].getTags().forEach(function (pair) {
      var tagId = String(pair.getFirst().location().toString());
      var matched = false;
      for (var i = 0; i < tagRoots.length; i++) {
        var r = tagRoots[i];
        if (tagId === r || tagId.indexOf(r + "/") === 0) {
          matched = true;
          break;
        }
      }
      if (matched) {
        var vals = [];
        pair.getSecond().forEach(function (holder) {
          var opt = holder.unwrapKey();
          if (opt.isPresent()) {
            vals.push(String(opt.get().location().toString()));
          }
        });
        vals.sort();
        tagsOut[tagId] = vals;
      }
    });
    var sortedTags = {};
    Object.keys(tagsOut).sort().forEach(function (k) {
      sortedTags[k] = tagsOut[k];
    });
    JsonIO.write(outPrefix + "tags_materials.json", { total: Object.keys(sortedTags).length, tags: sortedTags });

    // 4. Recipes summary from RecipeManager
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
    Object.keys(rmByType).sort().forEach(function (k) {
      sortedByType[k] = rmByType[k];
    });
    var sortedByNs = {};
    Object.keys(rmByNs).sort().forEach(function (k) {
      sortedByNs[k] = rmByNs[k];
    });
    JsonIO.write(outPrefix + "recipes_summary.json", {
      total: rmTotal,
      types: Object.keys(sortedByType).length,
      namespaces: Object.keys(sortedByNs).length,
      byType: sortedByType,
      byNamespace: sortedByNs,
    });

    // 5. Overall counts
    JsonIO.write(outPrefix + "counts.json", {
      mods: mods.length,
      items: items.total,
      blocks: blocks.total,
      fluids: fluids.total,
      entities: entities.total,
      biomes: biomes.total,
      dimensions: dims.total,
      recipes: rmTotal,
      recipe_types: Object.keys(sortedByType).length,
      material_tags: Object.keys(sortedTags).length,
    });

    // 6. Smoke test IDs (preferring solid, recognizable non-fluid/non-plant blocks)
    var targetNs = [
      "create", "tfmg", "createdieselgenerators", "createaddition",
      "mekanism", "modern_industrialization", "oritech", "immersiveengineering",
      "industrialforegoing", "pneumaticcraft", "enderio", "ae2", "refinedstorage",
      "powah", "bigreactors", "draconicevolution", "projecte", "avaritia",
      "ars_nouveau", "irons_spellbooks", "occultism", "forbidden_arcanus",
      "evilcraft", "neovitae", "sophisticatedstorage", "functionalstorage",
      "framedblocks", "mcwfurnitures", "regions_unexplored", "waystones",
    ];
    var smokeIds = {};
    targetNs.forEach(function (ns) {
      var entry = blocks.byMod[ns];
      if (!entry) return;
      var chosen = null;
      for (var j = 0; j < entry.ids.length; j++) {
        var x = entry.ids[j];
        if (/(casing|machine|block|frame|controller|table|furnace|chest|drawer|bench|altar|pedestal|generator|reactor|core|waystone|planks)/.test(x) && !/(fluid|liquid|molten|water|lava|air)/.test(x)) {
          chosen = x;
          break;
        }
      }
      smokeIds[ns] = chosen || entry.ids[0];
    });
    JsonIO.write(outPrefix + "smoke_ids.json", smokeIds);

    console.info(
      "[Phase2Audit] EXPORT OK: mods=" + mods.length +
      " items=" + items.total +
      " blocks=" + blocks.total +
      " fluids=" + fluids.total +
      " entities=" + entities.total +
      " biomes=" + biomes.total +
      " dims=" + dims.total +
      " recipes=" + rmTotal +
      " materialTags=" + Object.keys(sortedTags).length
    );
  } catch (err) {
    console.error("[Phase2Audit] EXPORT FAILED: " + err);
  }
});
