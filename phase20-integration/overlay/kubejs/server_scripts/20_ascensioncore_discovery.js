// Fase 20 — certificação de amostras no servidor com o progresso efetivo da equipe.
(function () {
  var teamApi = Java.loadClass("dev.ftb.mods.ftbteams.api.FTBTeamsAPI");
  var teamDataKey = "ascensioncore:certified_samples";
  var surveys = {
    ascendium: [5, "Ascendium"],
    abyssium: [6, "Abyssium"],
    lunarium: [7, "Lunarium"],
    solarite: [8, "Solarite"],
    cryonite: [8, "Cryonite"],
    voidium: [9, "Voidium"],
    astralium: [9, "Astralium"],
    ascension: [10, "Ascensão"],
  };

  function certify(player, material) {
    var survey = surveys[material];
    var era = survey[0];
    var name = survey[1];
    if (!PlayerStages.of(player).has("ascension:era_" + era)) {
      player.tell(Text.of("A certificação de " + name + " exige o marco da Era " + era + " na sua equipe."));
      return 0;
    }

    var team = teamApi.api().getManager().getTeamForPlayer(player).orElse(null);
    if (team === null) {
      player.tell(Text.of("Não foi possível localizar a equipe. Entre no mundo novamente e tente outra vez."));
      return 0;
    }

    var data = team.getExtraData();
    var discoveries = data.getCompound(teamDataKey);
    var alreadyCertified = discoveries.getBoolean(material);
    if (!alreadyCertified) {
      var proof = material === "ascension" ? "ascension:ascension_core" : "ascensioncore:raw_" + material;
      if (String(player.getMainHandItem().id) !== proof) {
        var required = material === "ascension" ? "o Núcleo da Ascensão" : "uma unidade de " + name + " bruto";
        player.tell(Text.of("Segure " + required + " na mão principal para a primeira certificação da equipe."));
        return 0;
      }
    }

    var inventory = player.getInventory();
    var cost = null;
    for (var slot = 0; slot < inventory.getContainerSize(); slot++) {
      var stack = inventory.getItem(slot);
      if (!stack.isEmpty() && String(stack.id) === "minecraft:amethyst_shard") {
        cost = stack;
        break;
      }
    }
    if (cost === null) {
      player.tell(Text.of("A certificação custa um Fragmento de Ametista no inventário."));
      return 0;
    }

    var sample = Item.of("ascensioncore:" + material + "_sample");
    if (sample.isEmpty()) {
      console.error("[Ascension Core] Amostra não registrada para " + material);
      return 0;
    }

    cost.shrink(1);
    inventory.setChanged();
    // add() decrements the live stack by the amount inserted.
    inventory.add(sample);
    if (!sample.isEmpty()) {
      player.drop(sample, false, true);
    }

    if (!alreadyCertified) {
      discoveries.putBoolean(material, true);
      data.put(teamDataKey, discoveries);
      team.markDirty();
    }

    player.tell(Text.of("Amostra de " + name + " emitida. A equipe pode solicitar outra com um Fragmento de Ametista."));
    return 1;
  }

  ServerEvents.commandRegistry(function (event) {
    var root = event.commands.literal("ascension_amostra");
    Object.keys(surveys).forEach(function (material) {
      root.then(event.commands.literal(material).executes(function (context) {
        var player = context.source.getPlayer();
        if (player === null || player.isSpectator()) {
          return 0;
        }
        return certify(player, material);
      }));
    });
    event.register(root);
  });
})();
