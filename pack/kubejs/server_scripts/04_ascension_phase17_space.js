// Project Ascension — Phase 17 Space Technology Integration
// Unifies rocket fuels/oxidizers across Ad Astra, Cosmonautics, Oritech, MI, PneumaticCraft, TFMG & Mekanism.
// Adds 8 balanced alternative cross-mod recipes for physical rocketry, satellites, and warp drives.
// Preserves both conventional Ad Astra rockets and physical Aeronautics/Cosmonautics spacecraft without Era bypass.

ServerEvents.tags("fluid", (event) => {
  // Unify rocket fuels into rocketnautics:rocket_fuel so Cosmonautics engines accept standard pack fuels.
  const extraFuels = [
    "ad_astra:fuel",
    "ad_astra:cryo_fuel",
    "oritech:still_fuel",
    "modern_industrialization:boosted_diesel",
    "pneumaticcraft:kerosene",
    "tfmg:kerosene",
    "tfmg:gasoline",
    "tfmg:diesel",
  ];
  for (const fluidId of extraFuels) {
    event.add("rocketnautics:rocket_fuel", fluidId);
  }

  // Unify oxidizers into rocketnautics:oxidizer.
  const extraOxidizers = [
    "ad_astra:oxygen",
    "mekanism:oxygen",
    "modern_industrialization:oxygen",
  ];
  for (const fluidId of extraOxidizers) {
    event.add("rocketnautics:oxidizer", fluidId);
  }
});

ServerEvents.recipes((event) => {
  // 1. Cross-mod Titanium Alloy (Mekanism / MI / Ad Astra Steel -> Cosmonautics aerospace alloy)
  event.shaped("4x rocketnautics:titanium_alloy", [
    "STS",
    "TCT",
    "STS",
  ], {
    S: "ad_astra:steel_plate",
    T: "modern_industrialization:titanium_ingot",
    C: "mekanism:alloy_reinforced",
  }).id("ascension:p17_titanium_alloy_cross");

  // 2. Physical Steel Engine alternative route (Create + Ad Astra + Aeronautics propulsion)
  event.shaped("ad_astranautics:steel_engine", [
    "PSP",
    "AEA",
    "PTP",
  ], {
    P: "ad_astra:steel_plate",
    S: "create:sturdy_sheet",
    A: "create:precision_mechanism",
    E: "ad_astra:steel_engine",
    T: "ad_astra:steel_tank",
  }).id("ascension:p17_steel_engine_bridge");

  // 3. Cosmonautics Rocket Thruster (Titanium + Ad Astra + Mekanism circuit)
  event.shaped("rocketnautics:rocket_thruster", [
    "CTC",
    "PNP",
    "AEA",
  ], {
    C: "rocketnautics:titanium_casing",
    T: "ad_astra:desh_tank",
    P: "rocketnautics:titanium_alloy_sheet",
    N: "rocketnautics:titanium_nozzle",
    A: "mekanism:basic_control_circuit",
    E: "ad_astra:desh_engine",
  }).id("ascension:p17_rocket_thruster_alt");

  // 4. RCS Thruster precision route (Create + PneumaticCraft + Titanium)
  event.shaped("2x rocketnautics:rcs_thruster", [
    " T ",
    "CPC",
    " N ",
  ], {
    T: "rocketnautics:titanium_sheet",
    C: "create:copper_casing",
    P: "pneumaticcraft:printed_circuit_board",
    N: "rocketnautics:copper_nozzle",
  }).id("ascension:p17_rcs_thruster_alt");

  // 5. Magnetic Stabilizer alternative (Oritech + AE2 + Titanium)
  event.shaped("rocketnautics:magnetic_stabilizer", [
    "TFT",
    "AEA",
    "TCT",
  ], {
    T: "rocketnautics:titanium_alloy",
    F: "oritech:fluxite",
    A: "ae2:engineering_processor",
    E: "ascension:digital_processor",
    C: "rocketnautics:titanium_casing",
  }).id("ascension:p17_magnetic_stabilizer_alt");

  // 6. Sputnik Satellite Probe (CC:Tweaked + Ad Astra solar + Ascension telemetry)
  event.shaped("rocketnautics:sputnik", [
    "MSM",
    "DCD",
    "ATA",
  ], {
    M: "computercraft:wireless_modem_advanced",
    S: "ad_astra:solar_panel",
    D: "rocketnautics:titanium_alloy_sheet",
    C: "computercraft:computer_advanced",
    A: "ascension:ancient_telemetry_chip",
    T: "ad_astra:desh_plate",
  }).id("ascension:p17_sputnik_probe_alt");

  // 7. Warp Drive (Era VIII+ gated via Quantum Core + Ostrum + Moon Crystal)
  event.shaped("cosmowarp:warp_drive", [
    "OFO",
    "QCQ",
    "TDT",
  ], {
    O: "ad_astra:ostrum_plate",
    F: "oritech:adamant_ingot",
    Q: "ae2:quantum_entangled_singularity",
    C: "ascension:quantum_core",
    T: "rocketnautics:titanium_alloy",
    D: "cosmowarp:crystal_driver",
  }).keepIngredient("ascension:quantum_core").id("ascension:p17_warp_drive_alt");

  // 8. Hyper Drive (Era VIII+ deep space drive with Calorite + Mekanism Atomic Alloy + Warp Crystal)
  event.shaped("cosmowarp:hyper_drive", [
    "CHC",
    "UWD",
    "CMC",
  ], {
    C: "ad_astra:calorite_plate",
    H: "mekanism:alloy_atomic",
    U: "mekanism:ultimate_control_circuit",
    W: "cosmowarp:warp_drive",
    D: "cosmowarp:warp_crystal",
    M: "rocketnautics:magnetic_stabilizer",
  }).id("ascension:p17_hyper_drive_alt");
});
