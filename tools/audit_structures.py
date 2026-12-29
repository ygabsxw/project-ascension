#!/usr/bin/env python3
"""Audit worldgen structures (Phase 6/8 + Phase 12 jigsaw templates), Create schematics, biome tags, pools, loot tables and manifest."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from nbt_lib import DATA_VERSION_1_21_1, read_gzip_nbt
import block_states

PACK = ROOT / "pack"
DATA = PACK / "kubejs" / "data" / "ascension"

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
}
STATES = block_states.load() if block_states.CACHE.is_file() or block_states.VANILLA.is_file() else None
# Placing these in a natural structure would hand out working machines or progression blocks.
import re
MACHINE_NAMESPACES = {"mekanism", "mekanismgenerators", "mekanismadditions", "oritech", "modern_industrialization",
                      "extended_industrialization", "powah", "bigreactors", "industrialforegoing", "replication",
                      "projecte", "draconicevolution", "avaritia", "mekmm", "advgenerators", "justdirethings"}
MACHINE_PATTERN = re.compile(
    r"^(ae2:(?!.*(quartz|sky_stone|smooth|chiseled|_block$|fluix_block|_stairs|_slab|_wall)).*"
    r"|jurassicreborn:(dna_|embryo|cultivat|incubator|fossil_grinder|fossil_cleaner|skeleton_assembly|cleaning_station)"
    r"|ad_astra:(oxygen_|fuel_refinery|compressor|etrionic|solar_panel|water_pump|energizer|cryo_freezer|nasa_workbench|gravity)"
    r"|immersiveengineering:(crusher|arc_furnace|excavator|assembler|metal_press|squeezer|fermenter|refinery|mixer|bottling|sawmill|lightning|capacitor|tesla|thermoelectric|dynamo|generator)"
    r"|create:(mechanical_(press|mixer|drill|saw|harvester|crafter|arm)|crushing_wheel|deployer|millstone|encased_fan|steam_engine|blaze_burner|creative_))")
# Blocks that may legitimately sit on top of a chest without blocking the lid.
LID_SAFE = ("minecraft:air", "minecraft:cave_air", "minecraft:water", "minecraft:structure_void")


def load_known_items():
    known = None
    sources = [
        ROOT / "dist" / "p5" / "item_index.json",
        ROOT / "dist" / "p9" / "dumps" / "p9_items.json",
        ROOT / "dist" / "p10" / "dumps" / "p10_items.json",
    ]
    for path in sources:
        if path.is_file():
            data = json.loads(path.read_text(encoding="utf-8"))
            known = known or set()
            known.update(it for arr in data.values() for it in arr)
    live = ROOT / "dist" / "p12" / "live_registries.json"
    if known is not None and live.is_file():
        data = json.loads(live.read_text(encoding="utf-8"))
        known.update(data.get("items", []))
        known.update(data.get("blocks", []))
    return known


def audit_nbt(path, expected_size, is_schematic, known_items, errors, jigsaw_pools):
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
        if bname in FORBIDDEN_BLOCKS:
            errors.append(f"Forbidden block {bname} in {path}")
        if not is_schematic and (bname.split(":")[0] in MACHINE_NAMESPACES or MACHINE_PATTERN.match(bname)):
            errors.append(f"Functional machine {bname} in natural structure {path.name}")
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
        if bnbt and "LootTable" in bnbt:
            if is_schematic:
                errors.append(f"Player schematic {path.name} must not contain LootTable NBT!")
            found_loot_tables.append(bnbt["LootTable"])
        if bnbt and palette[st]["Name"] == "minecraft:jigsaw":
            pool = bnbt.get("pool")
            if pool and pool != "minecraft:empty":
                jigsaw_pools.add(pool)

    # Chest lid clearance (only chests with loot tables are checked; player chests too in schematics).
    for (x, y, z), name in grid.items():
        if name == "minecraft:chest" and y + 1 < sy:
            above = grid.get((x, y + 1, z))
            if above is not None and above not in LID_SAFE and not above.endswith(("_carpet", "_slab", "_stairs")):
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
    errors = []
    manifest_path = PACK / "structures" / "manifest.json"
    if not manifest_path.is_file():
        print("AUDIT FAILED: missing pack/structures/manifest.json")
        sys.exit(1)

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("license", "").strip() == "":
        errors.append("Manifest missing license")

    known_items = load_known_items()
    known_biomes = None
    b_path = ROOT / "dist" / "p3" / "dumps" / "biomes.json"
    if b_path.is_file():
        bd = json.loads(b_path.read_text(encoding="utf-8"))["byMod"]
        known_biomes = {bm for d in bd.values() for bm in d["ids"]}

    w_structs = manifest.get("worldgen_structures", [])
    categories = set()
    salts = {}
    template_count = 0
    for ws in w_structs:
        sid = ws["id"].split(":", 1)[1]
        categories.add(ws["category"])
        jigsaw_pools = set()
        templates = ws.get("templates") or [{"nbt_file": ws["nbt_file"], "size": ws["size"]}]
        template_count += len(templates)
        lts = []
        for t in templates:
            lts += audit_nbt(ROOT / t["nbt_file"], t["size"], False, known_items, errors, jigsaw_pools)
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
            for bm in ws["biomes"]:
                if bm not in known_biomes:
                    errors.append(f"Unknown biome {bm} in {ws['id']}")

    for req_cat in ("terra", "mar", "genesis", "espaco", "urbano", "industrial"):
        if req_cat not in categories:
            errors.append(f"Missing required structure category: {req_cat}")
    if not 30 <= len(w_structs) <= 50:
        errors.append(f"Expected 30-50 worldgen structure types, found {len(w_structs)}")

    schematics = manifest.get("player_schematics", [])
    if not 25 <= len(schematics) <= 40:
        errors.append(f"Expected 25-40 player schematics, found {len(schematics)}")
    for sc in schematics:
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

    print(
        f"STRUCTURE AUDIT PASSED: {len(w_structs)} worldgen structure types ({', '.join(sorted(categories))}), "
        f"{template_count} templates, {len(schematics)} Create schematics, NBT/JSON/pools/biome/loot valid, "
        f"0 forbidden blocks, 0 blocked chest lids, 0 errors!"
    )


if __name__ == "__main__":
    main()
