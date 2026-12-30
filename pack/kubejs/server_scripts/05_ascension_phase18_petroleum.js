// Project Ascension — Phase 18 Petroleum & Petrochemistry Integration
// Native recipes stay untouched. This file only lets equivalent fluids and materials meet, plus two optional routes.
// IDs, tags and JSON formats checked against the locked mod JARs (tools/registry_index.py).

ServerEvents.tags("fluid", (event) => {
  // Oritech reads #c:oil; Diesel Generators, TFMG and PneumaticCraft read #c:crude_oil.
  // Crude oil is only ever consumed by these tags: no recipe that reads them gives crude oil back.
  event.add("c:oil", [
    "createdieselgenerators:crude_oil",
    "tfmg:crude_oil",
    "pneumaticcraft:oil",
    "modern_industrialization:crude_oil",
  ]);
  event.add("c:crude_oil", ["ad_astra:oil", "oritech:still_oil"]);

  // TFMG heavy oil distillation returns 200 mB of products for 200 mB of heavy oil (100 mB of it heavy oil again).
  event.add("c:heavy_oil", "oritech:still_heavy_oil");

  // Same lubricant, two tag names. It is only an ingredient (upgrades, drill bits, potentiometer), never a fuel here.
  event.add("c:lubricant", "tfmg:lubrication_oil");
  event.add("c:lubrication_oil", ["pneumaticcraft:lubricant", "modern_industrialization:lubricant"]);

  // Modern Industrialization calls plant oil "plant_oil"; the other mods use "plantoil".
  event.add("c:plantoil", "modern_industrialization:plant_oil");

  // Crafts & Additions bioethanol is ethanol. The Mekanism one stays out: it burns as a chemical with its own balance.
  event.add("c:ethanol", "createaddition:bioethanol");
});

ServerEvents.tags("item", (event) => {
  // One plastic sheet for one plastic sheet. No recipe reading these tags returns more plastic than it takes.
  event.add("c:plastics", ["tfmg:plastic_sheet", "pneumaticcraft:plastic"]);
  event.add("c:plates/plastic", ["tfmg:plastic_sheet", "pneumaticcraft:plastic"]);
  event.add("pneumaticcraft:plastic_sheets", ["tfmg:plastic_sheet", "industrialforegoing:plastic"]);
});

ServerEvents.recipes((event) => {
  // HDPE from petroleum ethylene. Same amounts, time and energy as mekanism:reaction/substrate/ethene_oxygen.
  // #c:ethylene is deliberately NOT merged into #c:ethene: the Rotary Condensentrator would turn it into a
  // very dense gas fuel. Here the ethylene can only become plastic, which does not burn.
  event.custom({
    type: "mekanism:reaction",
    chemical_input: { amount: 10, chemical: "mekanism:oxygen" },
    duration: 60,
    energy_required: 1000,
    fluid_input: { amount: 50, tag: "c:ethylene" },
    item_input: { count: 1, item: "mekanism:substrate" },
    item_output: { count: 1, id: "mekanism:hdpe_pellet" },
  }).id("ascension:p18_hdpe_from_ethylene");

  // Rubber made from heavy oil and sulfur (TFMG vat) serves the Modern Industrialization cables, one for one.
  // There is no recipe back, and the native mixer route (2 to 12 sheets per batch) stays cheaper.
  event.shapeless("modern_industrialization:rubber_sheet", ["#c:ingots/rubber"])
    .id("ascension:p18_mi_rubber_from_petroleum");
});
