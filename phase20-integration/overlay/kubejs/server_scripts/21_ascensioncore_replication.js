// Replication 1.2.8 usa três tags separadas para cálculo, identificação e desintegração.
ServerEvents.tags("item", function (event) {
  if (!Platform.isLoaded("replication")) {
    return;
  }

  var advancedOutputs = [
    "avaritia:infinity_ingot",
    "draconicevolution:chaotic_bow",
    "draconicevolution:draconic_staff",
    "megacells:cell_component_256m",
    "mekanism:atomic_disassembler",
    "mekanism:digital_miner",
    "mekanism:meka_tool",
    "mekanism:mekasuit_bodyarmor",
    "mekanism:mekasuit_boots",
    "mekanism:mekasuit_helmet",
    "mekanism:mekasuit_pants",
    "powah:crystal_nitro",
  ];
  event.getElementIds().forEach(function (id) {
    if (String(id.getNamespace()) !== "ascensioncore" && advancedOutputs.indexOf(String(id)) === -1) {
      return;
    }
    ["skip_calculation", "cant_be_scanned", "cant_be_disintegrated"].forEach(function (rule) {
      event.add("replication:" + rule, String(id));
    });
  });
});
