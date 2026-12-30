#!/usr/bin/env python3
"""Audit worldgen structures (Phase 6/8 + Phase 12 jigsaw templates), Create schematics, biome tags, pools, loot tables and manifest."""
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from nbt_lib import DATA_VERSION_1_21_1, read_gzip_nbt
import block_states
import registry_index

PACK = ROOT / "pack"
DATA = PACK / "kubejs" / "data" / "ascension"

STATES = block_states.load() if block_states.CACHE.is_file() or block_states.VANILLA.is_file() else None

# Phase 16 — Selective technology recovery policy (replaces blanket machine ban).
FORBIDDEN_BLOCKS = {
    "minecraft:spawner",
    "minecraft:trial_spawner",
    "minecraft:tnt",
    "minecraft:command_block",
    "minecraft:repeating_command_block",
    "minecraft:chain_command_block",
    "minecraft:structure_block",
    "create_power_loader:andesite_chunk_loader",
    "create_power_loader:brass_chunk_loader",
    "computercraft:computer_command",
    "rocketnautics:creative_thruster",
    "cosmowarp:creative_drive",
    "cosmowarp:test_drive",
}
CREATIVE_BLOCK_RE = re.compile(r"(^|:|_)(creative)(_|$)")
ENDGAME_EXPLOIT_NAMESPACES = {
    "projecte",
    "draconicevolution",
    "avaritia",
    "replication",
    "industrialforegoingsouls",
    "fluxnetworks",
    "quarryplus",
    "create_power_loader",
    "everyminingdimension",
    "entangled",
    "tesseract",
}
UNSAFE_MULTIBLOCK_ACTIVE = {
    "mekanismgenerators:fission_reactor_port",
    "mekanismgenerators:fission_reactor_logic_adapter",
    "mekanismgenerators:fusion_reactor_controller",
    "mekanism:sps_casing",
    "mekanism:sps_port",
    "mekanism:supercharged_coil",
    "bigreactors:basic_reactorcontroller",
    "bigreactors:reinforced_reactorcontroller",
}
FORBIDDEN_NATURAL_NBT_KEYS = {"Items", "inventory", "ForgeCaps", "Energy", "Fluid", "Fuel", "mekData", "tank"}
RECOVERABLE_NAMESPACES = {
    "mekanism", "mekanismgenerators", "modern_industrialization", "oritech",
    "industrialforegoing", "immersiveengineering", "pneumaticcraft", "enderio",
    "ae2", "refinedstorage", "computercraft", "advancedperipherals",
    "jurassicreborn", "ad_astra", "ad_astra_giselle_addon", "adastraplanets",
    "create_submarine", "create_high_seas", "aeronautics", "offroad", "simulated",
    "create_flight_control", "createpropulsion", "railways", "bigreactors",
    "ars_nouveau", "botania", "occultism", "forbidden_arcanus", "naturesaura",
    "productivebees", "farmersdelight", "farm_and_charm", "bakery", "vinery", "brewery",
    "rocketnautics", "ad_astranautics", "cosmowarp", "tfmg", "createdieselgenerators",
}


def load_policy_guards():
    late_gated = set()
    eras_path = PACK / "progression" / "eras.json"
    if eras_path.is_file():
        eras_data = json.loads(eras_path.read_text(encoding="utf-8"))
        for era in eras_data.get("eras", []):
            if era.get("number", 0) >= 6:
                late_gated.update(era.get("gated_items", []))
    positive_emc = set()
    emc_path = PACK / "config" / "ProjectE" / "custom_emc.json"
    if emc_path.is_file():
        emc_data = json.loads(emc_path.read_text(encoding="utf-8"))
        for entry in emc_data.get("entries", []):
            if entry.get("emc", 0) > 0:
                positive_emc.add(entry["id"])
    return late_gated, positive_emc


LATE_GATED_ITEMS, POSITIVE_EMC_ITEMS = load_policy_guards()
# Era VI/VII engines may be salvaged off-world: whoever gets there already owns the Era VI rocket.
SPACE_ENGINES = {"ad_astranautics:steel_engine", "rocketnautics:rocket_thruster",
                 "rocketnautics:booster_thruster", "rocketnautics:rcs_thruster"}
# Blocks that may legitimately sit on top of a chest without blocking the lid.
LID_SAFE = ("minecraft:air", "minecraft:cave_air", "minecraft:water", "minecraft:structure_void")


def load_known_items():
    registry = registry_index.load()
    return registry and registry["items"] | registry["models"] | registry_index.pack_items()


def audit_nbt(path, expected_size, is_schematic, known_items, errors, jigsaw_pools, off_world=False):
    found_loot_tables = []
    if not path.is_file():
        errors.append(f"Missing NBT file: {path}")
        return found_loot_tables
    try:
        nbt = read_gzip_nbt(path)
    except Exception as exc:
        errors.append(f"Corrupt NBT {path}: {exc}")
        return found_loot_tables

    if nbt.get("DataVersion") != DATA_VERSION_1_21_1:
        errors.append(f"Unexpected DataVersion in {path}: {nbt.get('DataVersion')}")
    if is_schematic and nbt.get("entities"):
        errors.append(f"Unexpected entities in {path.name}")
    size = nbt.get("size")
    if size != expected_size:
        errors.append(f"Size mismatch in {path}: got {size}, expected {expected_size}")
    palette = nbt.get("palette", [])
    blocks = nbt.get("blocks", [])
    if not palette or not blocks:
        errors.append(f"Empty palette/blocks in {path}")
        return found_loot_tables

    for entry in palette:
        bname = entry.get("Name", "")
        ns = bname.split(":", 1)[0]
        if bname in FORBIDDEN_BLOCKS:
            errors.append(f"Forbidden block {bname} in {path}")
        if CREATIVE_BLOCK_RE.search(bname):
            errors.append(f"Creative block {bname} forbidden in {path.name}")
        if not is_schematic:
            if ns in ENDGAME_EXPLOIT_NAMESPACES:
                errors.append(f"Endgame/exploit namespace block {bname} forbidden in natural structure {path.name}")
            if bname in UNSAFE_MULTIBLOCK_ACTIVE:
                errors.append(f"Active multiblock controller/port {bname} forbidden in natural structure {path.name}")
            if bname in LATE_GATED_ITEMS and not (off_world and bname in SPACE_ENGINES):
                errors.append(f"Era VI+ gated item {bname} forbidden in natural structure {path.name}")
            if ns in RECOVERABLE_NAMESPACES and bname in POSITIVE_EMC_ITEMS:
                errors.append(f"Recoverable equipment {bname} has positive EMC (>0) in {path.name}")
        space_plan = any(k in path.stem for k in ("lunar", "orbital", "mars", "space"))
        if is_schematic and bname.startswith("ad_astra:") and not space_plan:
            errors.append(f"Player schematic {path.name} should stay generally buildable without late modded block {bname}")
        if is_schematic and bname.startswith("jurassicreborn:") and "paddock" not in path.stem and "visitor" not in path.stem:
            errors.append(f"Player schematic {path.name} uses Jurassic Reborn block {bname} outside a park plan")
        if is_schematic and bname == "minecraft:jigsaw":
            errors.append(f"Player schematic {path.name} contains a jigsaw block")
        if STATES:
            for problem in block_states.check(bname, entry.get("Properties", {}), STATES):
                errors.append(f"{path.name}: {problem}")
        elif known_items is not None and not bname.startswith("minecraft:") and bname not in known_items:
            errors.append(f"Unverified non-vanilla block {bname} in {path.name}")

    sx, sy, sz = size
    grid = {}
    for b in blocks:
        x, y, z = b["pos"]
        st = b["state"]
        if not (0 <= x < sx and 0 <= y < sy and 0 <= z < sz):
            errors.append(f"Block out of bounds {(x, y, z)} in {path.name}")
            break
        if not (0 <= st < len(palette)):
            errors.append(f"Invalid palette state {st} in {path.name}")
            break
        grid[(x, y, z)] = palette[st]["Name"]
        bnbt = b.get("nbt")
        if is_schematic and bnbt and any(key in bnbt for key in ("Items", "inventory", "ForgeCaps")):
            errors.append(f"Inventory in {path.name} at {(x,y,z)}")
        if not is_schematic and bnbt and palette[st]["Name"] not in ("minecraft:chest", "minecraft:jigsaw"):
            bad_keys = sorted(FORBIDDEN_NATURAL_NBT_KEYS & set(bnbt.keys()))
            if bad_keys:
                errors.append(f"Pre-loaded NBT {bad_keys} on {palette[st]['Name']} in {path.name} at {(x,y,z)}")
        if bnbt and "LootTable" in bnbt:
            if is_schematic:
                errors.append(f"Player schematic {path.name} must not contain LootTable NBT!")
            found_loot_tables.append(bnbt["LootTable"])
        if bnbt and palette[st]["Name"] == "minecraft:jigsaw":
            pool = bnbt.get("pool")
            if pool and pool != "minecraft:empty":
                jigsaw_pools.add(pool)

    # A vehicle in one file must be one body: loose legs or boosters stay on the ground at assembly.
    if is_schematic and path.stem.startswith(("ascension_space_", "ascension_oil_tanker")) and "station" not in path.stem:
        solid = {tuple(b["pos"]) for b in blocks if palette[b["state"]]["Name"] != "minecraft:air"}
        start = next(iter(solid))
        body, todo = {start}, [start]
        while todo:
            x, y, z = todo.pop()
            for near in ((x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)):
                if near in solid and near not in body:
                    body.add(near)
                    todo.append(near)
        if len(body) != len(solid):
            errors.append(f"Player schematic {path.name} has loose parts: {len(solid) - len(body)} of {len(solid)} blocks")

    # Chest lid clearance (only chests with loot tables are checked; player chests too in schematics).
    for (x, y, z), name in grid.items():
        if name == "minecraft:chest" and y + 1 < sy:
            above = grid.get((x, y + 1, z))
            if above is not None and above not in LID_SAFE and not above.endswith(("_carpet", "_slab", "_stairs", "_wall_sign")):
                errors.append(f"Blocked chest lid at {(x, y, z)} in {path.name} (above: {above})")
    return found_loot_tables


def check_loot_table(table, known_items, errors):
    lt_rel = table.split(":", 1)[1]
    lt_path = DATA / "loot_table" / f"{lt_rel}.json"
    if not lt_path.is_file():
        errors.append(f"Missing structure loot table: {lt_path}")
        return

    def walk(entries):
        for entry in entries:
            name = entry.get("name")
            if entry.get("type") == "minecraft:item" and name and known_items is not None:
                if not name.startswith("minecraft:") and name not in known_items:
                    errors.append(f"Unverified loot item {name} in {lt_path.name}")
            walk(entry.get("children", []))

    for pool in json.loads(lt_path.read_text(encoding="utf-8")).get("pools", []):
        walk(pool.get("entries", []))


def main():
    # "--shard 1/4" audits one quarter of the NBT files, so four processes can share the work.
    shard, shards = 1, 1
    if len(sys.argv) == 3 and sys.argv[1] == "--shard":
        shard, shards = map(int, sys.argv[2].split("/"))
    errors = []
    manifest_path = PACK / "structures" / "manifest.json"
    if not manifest_path.is_file():
        print("AUDIT FAILED: missing pack/structures/manifest.json")
        sys.exit(1)

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("license", "").strip() == "":
        errors.append("Manifest missing license")

    known_items = load_known_items()
    registry = registry_index.load()
    known_biomes = registry and registry["biomes"]

    current = ROOT / "dist/p19/registry.json"
    if current.exists():
        known_biomes = set(json.loads(current.read_text(encoding="utf-8"))["minecraft:worldgen/biome"])
    w_structs = manifest.get("worldgen_structures", [])
    categories = set()
    salts = {}
    template_count = 0
    for index, ws in enumerate(w_structs):
        if index % shards != shard - 1:
            categories.add(ws["category"])
            continue
        sid = ws["id"].split(":", 1)[1]
        categories.add(ws["category"])
        jigsaw_pools = set()
        templates = ws.get("templates") or [{"nbt_file": ws["nbt_file"], "size": ws["size"]}]
        template_count += len(templates)
        lts = []
        for t in templates:
            lts += audit_nbt(ROOT / t["nbt_file"], t["size"], False, known_items, errors, jigsaw_pools,
                             off_world=ws["category"] == "espaco" and not any(b.startswith("minecraft:") for b in ws["biomes"]))
        # Fora do pool, mas um mundo já aberto pode ter peça salva com estes nomes: o arquivo não pode sumir.
        for rel in ws.get("legacy_templates", []):
            path = ROOT / rel
            if not path.is_file():
                errors.append(f"Missing legacy template {rel} of {ws['id']}")
                continue
            for table in audit_nbt(path, read_gzip_nbt(path)["size"], False, known_items, errors, jigsaw_pools, off_world=True):
                check_loot_table(table, known_items, errors)
        if ws["loot_table"] not in lts:
            errors.append(f"Structure {ws['id']} templates missing expected LootTable {ws['loot_table']}")

        for rel in (
            f"worldgen/structure/{sid}.json",
            f"worldgen/structure_set/{sid}.json",
            f"worldgen/template_pool/{sid}.json",
            f"tags/worldgen/biome/has_structure/{sid}.json",
        ):
            jp = DATA / rel
            if not jp.is_file():
                errors.append(f"Missing worldgen JSON: {jp}")
            else:
                data = json.loads(jp.read_text(encoding="utf-8"))
                if rel.startswith("worldgen/structure_set/"):
                    salt = data["placement"]["salt"]
                    if salt in salts:
                        errors.append(f"Duplicate structure_set salt {salt}: {sid} vs {salts[salt]}")
                    salts[salt] = sid
                    if data["placement"]["separation"] >= data["placement"]["spacing"]:
                        errors.append(f"separation >= spacing in {sid}")
                if rel.startswith("worldgen/structure/"):
                    if not 1 <= data["size"] <= 20 or data["max_distance_from_center"] > 128:
                        errors.append(f"Invalid jigsaw size/distance in {sid}")

        # Every jigsaw target pool (and its fallback chain) must exist and reference existing templates.
        pending = set(jigsaw_pools)
        seen = set()
        while pending:
            pool = pending.pop()
            if pool in seen or pool == "minecraft:empty":
                continue
            seen.add(pool)
            pp = DATA / "worldgen" / "template_pool" / f"{pool.split(':', 1)[1]}.json"
            if not pp.is_file():
                errors.append(f"Missing jigsaw template pool {pool} referenced by {sid}")
                continue
            pdata = json.loads(pp.read_text(encoding="utf-8"))
            pending.add(pdata.get("fallback", "minecraft:empty"))
            for el in pdata["elements"]:
                loc = el["element"]["location"].split(":", 1)[1]
                if not (DATA / "structure" / f"{loc}.nbt").is_file():
                    errors.append(f"Pool {pool} references missing template {loc}")

        expected = [ws["loot_table"], *ws.get("additional_loot_tables", [])]
        if sorted(set(lts)) != sorted(set(expected)):
            errors.append(f"Unexpected loot tables in {sid}: found {sorted(set(lts))}, manifest {sorted(set(expected))}")
        for table in set(expected):
            check_loot_table(table, known_items, errors)

        if known_biomes is not None:
            tag = PACK / "kubejs/data/ascension/tags/worldgen/biome/has_structure" / f"{sid.split(':')[-1]}.json"
            values = json.loads(tag.read_text(encoding="utf-8"))["values"]
            for bm in {*ws["biomes"], *(v["id"] if isinstance(v, dict) else v for v in values)}:
                if bm not in known_biomes:
                    errors.append(f"Unknown biome {bm} in {ws['id']}")

    for req_cat in ("terra", "mar", "genesis", "espaco", "urbano", "industrial"):
        if req_cat not in categories:
            errors.append(f"Missing required structure category: {req_cat}")
    if not 30 <= len(w_structs):
        errors.append(f"Expected at least 30 worldgen structure types, found {len(w_structs)}")

    schematics = manifest.get("player_schematics", [])
    if not 25 <= len(schematics):
        errors.append(f"Expected at least 25 player schematics, found {len(schematics)}")
    for sc in schematics[shard - 1::shards]:
        audit_nbt(ROOT / sc["nbt_file"], sc["size"], True, known_items, errors, set())
        if sc.get("kind") == "vehicle_shell":
            for key in ("montagem","massa","propulsao","controle","combustivel","seguranca","desmontagem"):
                if not sc.get("assembly", {}).get(key):
                    errors.append(f"Vehicle shell {sc['id']} missing {key}")

    if errors:
        print("STRUCTURE AUDIT FAILED:")
        for e in errors:
            print("  -", e)
        sys.exit(1)

    if shards > 1:
        print(f"STRUCTURE AUDIT SHARD {shard}/{shards} PASSED, 0 errors")
        return
    with_eq = sum(1 for w in w_structs if w.get("recoverable_equipment"))
    print(
        f"STRUCTURE AUDIT PASSED: {len(w_structs)} worldgen structure types ({', '.join(sorted(categories))}), "
        f"{template_count} templates, {len(schematics)} Create schematics, {with_eq}/{len(w_structs)} with recoverable equipment, "
        f"NBT/JSON/pools/biome/loot/selective-policy valid, 0 forbidden blocks, 0 blocked chest lids, 0 errors!"
    )
    if registry is None:
        print("SKIPPED (not verified): item, loot and biome IDs; the mod JARs are missing in dist/")
    if not STATES:
        print("SKIPPED (not verified): block IDs and block-state values; the mod JARs are missing in dist/")


if __name__ == "__main__":
    main()
