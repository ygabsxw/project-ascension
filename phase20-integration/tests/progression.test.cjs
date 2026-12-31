const { strict: assert } = require("node:assert");
const { readFileSync } = require("node:fs");
const { join } = require("node:path");
const { test } = require("node:test");
const { runInNewContext } = require("node:vm");

const scripts = join(__dirname, "../overlay/kubejs/server_scripts");
function loadScript(script, context) {
  const filename = join(scripts, script);
  runInNewContext(readFileSync(filename, "utf8"), context, { filename });
}

function fakeStack(id, count = 1) {
  return {
    id,
    count,
    isEmpty() { return this.count === 0; },
    shrink(amount) { this.count -= amount; },
  };
}

function fakeTag(entries = new Map()) {
  return {
    getCompound(key) { return entries.get(key) || fakeTag(); },
    getBoolean(key) { return entries.get(key) === true; },
    putBoolean(key, value) { entries.set(key, value); },
    put(key, value) { entries.set(key, value); },
  };
}

function fakeTeam(data = fakeTag()) {
  return {
    changes: 0,
    data,
    markDirty() { this.changes++; },
    getExtraData() { return this.data; },
  };
}

function fakePlayer(team, era, held, amethyst = 2) {
  const cost = fakeStack("minecraft:amethyst_shard", amethyst);
  const output = [];
  const inventory = {
    cost,
    output,
    full: false,
    getContainerSize() { return 1; },
    getItem() { return cost; },
    setChanged() {},
    add(stack) {
      if (!this.full) {
        output.push(stack.id);
        stack.shrink(1);
      }
    },
  };
  return {
    era, held, inventory, team,
    drops: [],
    isSpectator() { return false; },
    getInventory() { return inventory; },
    getMainHandItem() { return this.held; },
    drop(stack) { this.drops.push(stack.id); },
    tell() {},
  };
}

function certificationCommand() {
  function literal(name) {
    return {
      name,
      children: new Map(),
      then(child) { this.children.set(child.name, child); return this; },
      executes(callback) { this.run = callback; return this; },
    };
  }
  let command;
  loadScript("20_ascensioncore_discovery.js", {
    Java: { loadClass: () => ({
      api: () => ({
        getManager: () => ({ getTeamForPlayer: (player) => ({ orElse: () => player.team }) }),
      }),
    }) },
    Text: { of: (message) => message },
    PlayerStages: { of: (player) => ({ has: (stage) => stage === `ascension:era_${player.era}` }) },
    Item: { of: (id) => fakeStack(id) },
    ServerEvents: { commandRegistry: (register) => register({
      commands: { literal },
      register: (root) => { command = root; },
    }) },
  });
  return (player, material) => command.children.get(material).run({ source: { getPlayer: () => player } });
}

test("primeira certificação exige era, bruto na mão e ametista", () => {
  const issue = certificationCommand();
  const team = fakeTeam();
  const player = fakePlayer(team, 4, fakeStack("ascensioncore:raw_ascendium"));
  assert.equal(issue(player, "ascendium"), 0);
  player.era = 5;
  const raw = player.held;
  player.held = fakeStack("minecraft:air", 0);
  assert.equal(issue(player, "ascendium"), 0);
  assert.equal(team.changes, 0);
  assert.equal(player.inventory.cost.count, 2);
  player.held = raw;
  assert.equal(issue(player, "ascendium"), 1);
  assert.deepEqual(player.inventory.output, ["ascensioncore:ascendium_sample"]);
  assert.equal(raw.count, 1);
  assert.equal(player.inventory.cost.count, 1);
  assert.equal(team.changes, 1);

  const broke = fakePlayer(fakeTeam(), 5, raw, 0);
  assert.equal(issue(broke, "ascendium"), 0);
  assert.deepEqual(broke.inventory.output, []);
});

test("reposição da equipe sobrevive à reconstrução do comando e fica na equipe original", () => {
  const first = certificationCommand();
  const savedTeam = fakeTeam();
  assert.equal(first(fakePlayer(savedTeam, 7, fakeStack("ascensioncore:raw_lunarium")), "lunarium"), 1);
  const second = certificationCommand();
  const reloadedTeam = fakeTeam(savedTeam.data);
  const player = fakePlayer(reloadedTeam, 7, fakeStack("minecraft:air", 0));
  assert.equal(second(player, "lunarium"), 1);
  assert.equal(reloadedTeam.changes, 0);
  player.team = fakeTeam();
  assert.equal(second(player, "lunarium"), 0);
  assert.deepEqual(player.inventory.output, ["ascensioncore:lunarium_sample"]);
});

test("certificação da Ascensão preserva o núcleo e comporta inventário cheio", () => {
  const issue = certificationCommand();
  const core = fakeStack("ascension:ascension_core");
  const player = fakePlayer(fakeTeam(), 10, core);
  player.inventory.full = true;
  assert.equal(issue(player, "ascension"), 1);
  assert.deepEqual(player.drops, ["ascensioncore:ascension_sample"]);
  assert.equal(core.count, 1);
  assert.equal(player.inventory.cost.count, 1);
});

test("todos os IDs do núcleo recebem as três restrições do Replication", () => {
  const output = new Map();
  const ids = ["ascensioncore:astralium_sample", "ascensioncore:ascension_star", "minecraft:stick", "mekanism:meka_tool"];
  loadScript("21_ascensioncore_replication.js", {
    Platform: { isLoaded: (mod) => mod === "replication" },
    ServerEvents: { tags: (type, listener) => {
      assert.equal(type, "item");
      listener({
        getElementIds: () => ids.map((id) => ({
          getNamespace: () => id.split(":")[0],
          toString: () => id,
        })),
        add: (tag, id) => {
          if (!output.has(tag)) output.set(tag, []);
          output.get(tag).push(id);
        },
      });
    } },
  });
  assert.equal(output.size, 3);
  for (const taggedItems of output.values()) {
    assert.deepEqual(taggedItems, ids.filter((id) => id !== "minecraft:stick"));
  }
});

test("onze substituições preservam os serializers, resultados e parâmetros industriais originais", {
  skip: !process.env.F20_BASE_MODS && "Defina F20_BASE_MODS com o diretório mods da base fixada",
}, () => {
  const { execFileSync } = require("node:child_process");
  const mods = process.env.F20_BASE_MODS;
  const targets = {
    "Mekanism-1.21.1-10.7.20.86.jar": [
      ["mekanism", "atomic_disassembler", "ascendium_alloy"],
      ["mekanism", "digital_miner", "ascendium_alloy"],
      ["mekanism", "mekasuit_helmet", "interplanetary_alloy"],
      ["mekanism", "mekasuit_bodyarmor", "interplanetary_alloy"],
      ["mekanism", "mekasuit_pants", "interplanetary_alloy"],
      ["mekanism", "mekasuit_boots", "interplanetary_alloy"],
      ["mekanism", "meka_tool", "astral_alloy"],
    ],
    "Powah-6.2.10.jar": [["powah", "energizing/nitro_crystal", "solar_alloy"]],
    "megacells-4.11.0.jar": [["megacells", "cells/cell_component_256m", "quantum_alloy"]],
    "Draconic-Evolution-1.21.1-3.1.4.633.jar": [
      ["draconicevolution", "tools/draconic_staff", "astral_alloy"],
      ["draconicevolution", "tools/chaotic_bow", "quantum_alloy"],
    ],
  };
  const originals = new Map();
  for (const [jar, recipes] of Object.entries(targets)) {
    for (const [mod, path, alloy] of recipes) {
      const source = execFileSync("unzip", ["-p", join(mods, jar), `data/${mod}/recipe/${path}.json`], { encoding: "utf8" });
      originals.set(`${mod}:${path}`, { source, alloy });
    }
  }
  const removed = new Set();
  const overrides = new Map();
  const ingredients = new Map();
  loadScript("22_ascensioncore_technology.js", {
    ServerEvents: { recipes: (listener) => listener({
      forEachRecipe: ({ id }, callback) => callback({ originalJson: originals.get(id).source }),
      custom: (recipe) => ({ id: (id) => overrides.set(id, recipe) }),
      remove: ({ id }) => { removed.add(id); },
      shaped: (result, pattern, key) => ({
        keepIngredient: (retained) => ({
          id: (id) => ingredients.set(id, { result, key, retained }),
        }),
      }),
    }) },
  });
  assert.equal(removed.size, originals.size);
  assert.equal(overrides.size, originals.size);
  for (const [id, { source, alloy }] of originals) {
    const original = JSON.parse(source);
    const patched = JSON.parse(JSON.stringify(overrides.get(id)));
    assert.equal(patched.type, original.type);
    assert.deepEqual(patched.result, original.result);
    assert.equal(patched.energy, original.energy);
    assert.equal(patched.totalEnergy, original.totalEnergy);
    assert.equal(patched.techLevel, original.techLevel);
    assert.match(JSON.stringify(patched), new RegExp(`"ascensioncore:${alloy}"`));
    if (patched.pattern) {
      for (const symbol of patched.pattern.join("")) {
        assert.ok(symbol === " " || patched.key[symbol], `${id} usa símbolo indefinido: ${symbol}`);
      }
    }
  }
  assert.equal(ingredients.get("ascensioncore:infinity_batch").retained, "ascension:ascension_core");
});
