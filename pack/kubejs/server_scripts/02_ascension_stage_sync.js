// Project Ascension — Phase 4 Server-Authoritative Stage Reconciliation (Chapters <-> FTB Quests/Teams)
// Preserves team progression across rejoin, respawn, and server restart without leaking stages across teams.

var ASCENSION_ERA_STAGES = [
  "ascension:era_2",
  "ascension:era_3",
  "ascension:era_4",
  "ascension:era_5",
  "ascension:era_6",
  "ascension:era_7",
  "ascension:era_8",
  "ascension:era_9",
  "ascension:era_10",
];

function syncPlayerTeamStages(player) {
  try {
    if (!player || player.level.isClientSide()) return;
    // Chapters 1.8 StagesWrapper.get() returns effective stages (including FTB Team stages when syncWithFtbTeams = true).
    var effectiveStages = PlayerStages.of(player).get();
    if (!effectiveStages) return;

    for (var i = 0; i < ASCENSION_ERA_STAGES.length; i++) {
      var stageId = ASCENSION_ERA_STAGES[i];
      var hasInChapters = effectiveStages.contains(stageId);
      var hasInKube = player.stages.has(stageId);
      if (hasInChapters && !hasInKube) {
        player.stages.add(stageId);
      } else if (!hasInChapters && hasInKube) {
        player.stages.remove(stageId);
      }
    }
  } catch (err) {
    console.warn("[Project Ascension] Stage sync warning: " + err);
  }
}

PlayerEvents.loggedIn(function (event) {
  syncPlayerTeamStages(event.player);
});

PlayerEvents.respawned(function (event) {
  syncPlayerTeamStages(event.player);
});

ChaptersEvents.stageAdded(function (event) {
  try {
    var stageId = String(event.stage);
    if (stageId.indexOf("ascension:era_") === 0 && event.player && !event.player.stages.has(stageId)) {
      event.player.stages.add(stageId);
    }
  } catch (err) {
    console.warn("[Project Ascension] Chapters stageAdded mirror warning: " + err);
  }
});

ChaptersEvents.stageRemoved(function (event) {
  try {
    var stageId = String(event.stage);
    if (stageId.indexOf("ascension:era_") === 0 && event.player && event.player.stages.has(stageId)) {
      event.player.stages.remove(stageId);
    }
  } catch (err) {
    console.warn("[Project Ascension] Chapters stageRemoved mirror warning: " + err);
  }
});
