// Project Ascension — Phase 18 research recipes.
// Optional alternatives shown by the science chapters. Native recipes stay available, nothing here is
// required by the campaign, and no output is an era-gated or EMC-excluded item.

ServerEvents.recipes((event) => {
  // Semiconductors: silicon replaces most of the redstone of the rose quartz route.
  event.shaped("2x create:electron_tube", ["GSG", "RIR", "RIR"], {
    G: "#c:glass_panes",
    S: "#c:silicon",
    R: "#c:dusts/redstone",
    I: "#c:plates/iron",
  }).id("ascension:p18_electron_tube_silicon");

  // Computing: control circuit and polymer replace the redstone block of the native casing.
  event.shaped("2x advancedperipherals:peripheral_casing", ["SPS", "PCP", "SPS"], {
    S: "#c:ingots/steel",
    P: "#c:plates/plastic",
    C: "mekanism:basic_control_circuit",
  }).id("ascension:p18_peripheral_casing_polymer");

  // Genetics: one circuit serves four discs when the body is plastic.
  event.shaped("4x jurassicreborn:storage_disc", ["NPN", "PCP", "NPN"], {
    N: "#c:nuggets/iron",
    P: "#c:plates/plastic",
    C: "jurassicreborn:basic_circuit",
  }).id("ascension:p18_storage_disc_batch");

  // Materials: steel plate in a heated basin instead of 500 mB of lava and the pressing sequence.
  event.custom({
    type: "create:compacting",
    heat_requirement: "heated",
    ingredients: [{ tag: "c:dusts/obsidian" }, { tag: "c:plates/steel" }],
    results: [{ id: "create:sturdy_sheet" }],
  }).id("ascension:p18_sturdy_sheet_steel");

  // Chemistry: plant ethanol makes the resin that Oritech usually takes from biodiesel or naphtha.
  event.custom({
    type: "create:mixing",
    heat_requirement: "heated",
    ingredients: [
      { tag: "minecraft:sand" },
      { type: "neoforge:tag", amount: 250, tag: "c:ethanol" },
    ],
    results: [{ id: "oritech:polymer_resin" }],
  }).id("ascension:p18_polymer_resin_ethanol");
});
