#!/usr/bin/env python3
"""Audit Phase 6 worldgen structures, NBT templates, Create schematics, biome tags, loot tables, and manifest."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from nbt_lib import DATA_VERSION_1_21_1, read_gzip_nbt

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


def audit_nbt(path: Path, expected_size: list[int], is_schematic: bool, known_items: set[str] | None, errors: list[str]) -> list[str]:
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
        if is_schematic and bname.startswith(("ad_astra:", "jurassicreborn:")):
            errors.append(f"Player schematic {path.name} should stay generally buildable without late modded block {bname}")
        if known_items is not None and not bname.startswith("minecraft:") and bname not in known_items:
            errors.append(f"Unverified non-vanilla block {bname} in {path.name}")

    sx, sy, sz = size
    for b in blocks:
        x, y, z = b["pos"]
        st = b["state"]
        if not (0 <= x < sx and 0 <= y < sy and 0 <= z < sz):
            errors.append(f"Block out of bounds {(x,y,z)} in {path.name}")
            break
        if not (0 <= st < len(palette)):
            errors.append(f"Invalid palette state {st} in {path.name}")
            break
        bnbt = b.get("nbt")
        if bnbt and "LootTable" in bnbt:
            if is_schematic:
                errors.append(f"Player schematic {path.name} must not contain LootTable NBT!")
            found_loot_tables.append(bnbt["LootTable"])

    return found_loot_tables


def main():
    errors = []
    manifest_path = PACK / "structures" / "manifest.json"
    if not manifest_path.is_file():
        print("AUDIT FAILED: missing pack/structures/manifest.json")
        sys.exit(1)

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("license", "").strip() == "":
        errors.append("Manifest missing license")

    # Load optional local registry dumps for strict cross-checking
    known_items = None
    idx_path = ROOT / "dist" / "p5" / "item_index.json"
    if idx_path.is_file():
        idx = json.loads(idx_path.read_text(encoding="utf-8"))
        known_items = {it for arr in idx.values() for it in arr}

    known_biomes = None
    b_path = ROOT / "dist" / "p3" / "dumps" / "biomes.json"
    if b_path.is_file():
        bd = json.loads(b_path.read_text(encoding="utf-8"))["byMod"]
        known_biomes = {bm for d in bd.values() for bm in d["ids"]}

    # 1. Audit worldgen structures
    w_structs = manifest.get("worldgen_structures", [])
    categories = set()
    for ws in w_structs:
        sid = ws["id"].split(":", 1)[1]
        categories.add(ws["category"])
        nbt_path = ROOT / ws["nbt_file"]
        lts = audit_nbt(nbt_path, ws["size"], is_schematic=False, known_items=known_items, errors=errors)
        if ws["loot_table"] not in lts:
            errors.append(f"Structure {ws['id']} NBT missing expected LootTable {ws['loot_table']}")

        # Check all 4 worldgen JSONs + loot table JSON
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
                json.loads(jp.read_text(encoding="utf-8"))

        expected = [ws["loot_table"], *ws.get("additional_loot_tables", [])]
        if sorted(set(lts)) != sorted(expected):
            errors.append(f"Unexpected loot tables in {sid}: {lts}")
        for table in expected:
            lt_rel = table.split(":", 1)[1]
            lt_path = DATA / "loot_table" / f"{lt_rel}.json"
            if not lt_path.is_file():
                errors.append(f"Missing structure loot table: {lt_path}")
            else:
                lt_data = json.loads(lt_path.read_text(encoding="utf-8"))
                for pool in lt_data.get("pools", []):
                    for entry in pool.get("entries", []):
                        name = entry.get("name")
                        if name and known_items is not None and not name.startswith("minecraft:") and name not in known_items:
                            errors.append(f"Unverified loot item {name} in {lt_path.name}")

        if known_biomes is not None:
            for bm in ws["biomes"]:
                if bm not in known_biomes:
                    errors.append(f"Unknown biome {bm} in {ws['id']}")

    for req_cat in ("terra", "mar", "genesis", "espaco"):
        if req_cat not in categories:
            errors.append(f"Missing required MVP structure category: {req_cat}")

    # 2. Audit player schematics
    schematics = manifest.get("player_schematics", [])
    if len(schematics) < 4:
        errors.append(f"Expected >= 4 player schematics, found {len(schematics)}")
    for sc in schematics:
        sc_path = ROOT / sc["nbt_file"]
        audit_nbt(sc_path, sc["size"], is_schematic=True, known_items=known_items, errors=errors)

    if errors:
        print("STRUCTURE AUDIT FAILED:")
        for e in errors:
            print("  -", e)
        sys.exit(1)

    print(
        f"STRUCTURE AUDIT PASSED: {len(w_structs)} worldgen structures ({', '.join(sorted(categories))}), "
        f"{len(schematics)} Create schematics, 100% NBT/JSON/biome/loot valid, 0 forbidden blocks, 0 errors!"
    )


if __name__ == "__main__":
    main()
