#!/usr/bin/env python3
"""Audit Phase 7 progression DAG, multi-chapter FTB Quests, reward tables, item/dimension/structure/loot IDs, routes, and EMC exclusions."""
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import registry_index
from questbook_lib import qid as quest_id

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "pack"
KUBEJS = PACK / "kubejs"
FTBQ = PACK / "config" / "ftbquests" / "quests"
# Chapters of the optional Phase 18 pillars: the main campaign may never depend on them.
OPTIONAL_PILLARS = ("petroleo_", "ciencia_", "legado_")


def main():
    errors = []
    spec = json.loads((PACK / "progression" / "eras.json").read_text(encoding="utf-8"))

    # 1. Check Chapters stages exist and form a strict acyclic chain
    era_stage_order = {None: 1}
    item_unlock_era = {}
    for era in spec["eras"]:
        n = era["number"]
        if era["required_stage"]:
            era_stage_order[era["required_stage"]] = n
        for item in era["gated_items"]:
            if item in item_unlock_era:
                errors.append(f"Item gated in multiple eras: {item}")
            item_unlock_era[item] = n

        if era["gated_items"]:
            sf = KUBEJS / "data" / "ascension" / "chapters" / "stages" / f"{era['id']}.json"
            if not sf.is_file():
                errors.append(f"Missing Chapters stage file: {sf}")
            else:
                sd = json.loads(sf.read_text(encoding="utf-8"))
                if sd["items"] != era["gated_items"]:
                    errors.append(f"Stage file items mismatch for {era['id']}")
                if sd["restrictions"]["dropFromInventory"] or sd["restrictions"]["preventPickup"] or sd["restrictions"]["hideInJei"]:
                    errors.append(f"Anti-frustration flag violated in {era['id']}")

    # 2. Check DAG of milestone crafting recipes in 01_ascension_progression.js + 03_ascension_phase14_integration.js + 04_ascension_phase17_space.js
    recipe_js = (KUBEJS / "server_scripts" / "01_ascension_progression.js").read_text(encoding="utf-8")
    recipe_pat = r'event\.shaped\(\s*"([^"]+)"\s*,\s*\[[^\]]+\]\s*,\s*\{([^}]+)\}\s*\)(?:\.keepIngredient\([^)]+\))?\.id\(\s*"([^"]+)"\s*\)'
    recipe_blocks = re.findall(recipe_pat, recipe_js, re.S)
    # Every later phase script (03_, 04_, 05_...) is audited automatically.
    phase_blocks = []
    phase_items = set()
    for script in sorted((KUBEJS / "server_scripts").glob("0[3-9]_*.js")):
        found = re.findall(recipe_pat, script.read_text(encoding="utf-8"), re.S)
        phase_blocks += found
        print(f"Parsed {len(found)} recipes in {script.name}")
    # Phase 18 scripts also use shapeless and native JSON recipes: check every statement, whatever its shape.
    side_recipes = 0
    for script in sorted((KUBEJS / "server_scripts").glob("0[5-9]_*.js")):
        body = re.sub(r"^\s*//.*$", "", script.read_text(encoding="utf-8"), flags=re.M)
        for block in re.split(r"(?=\bevent\.(?:shaped|shapeless|custom|smelting|blasting|smoking|stonecutting)\()", body)[1:]:
            rid = re.search(r"\.id\(\s*[\"']([^\"']+)", block)
            if not rid or not rid[1].startswith("ascension:"):
                errors.append(f"{script.name}: recipe without an ascension:* id: {block[:80]!r}")
                continue
            side_recipes += 1
            block = block[: rid.start()]
            outs = re.findall(r'\bid:\s*"([^"]+)"', block) if block.startswith("event.custom") else re.findall(r'\(\s*"(?:\d+x )?([^"]+)"', block)[:1]
            if not outs and "chemical" not in block and "fluid" not in block:
                errors.append(f"{rid[1]}: output not found")
            for out in outs:
                if out in item_unlock_era or out in spec["emc_exclusions"]:
                    errors.append(f"{rid[1]}: optional recipe gives era-gated or EMC-excluded item {out}")
            phase_items.update((i, rid[1]) for i in outs + re.findall(r'\bitem:\s*"([^"]+)"', block) + re.findall(r':\s*"([a-z0-9_]+:[a-z0-9_/]+)"', block.split("{", 1)[-1] if not block.startswith("event.custom") else ""))
    print(f"Parsed {side_recipes} optional Phase 18 recipes")
    print(f"Parsed {len(recipe_blocks)} progression recipes in 01_ascension_progression.js")
    if len(recipe_blocks) < 20:
        errors.append(f"Expected >=20 progression recipes, found {len(recipe_blocks)}")

    routes_by_output = {}
    recipe_inputs = {}
    for out_raw, map_body, rid in recipe_blocks + phase_blocks:
        out_id = out_raw.split()[-1]
        inputs = re.findall(r'"([^"]+)"', map_body)
        routes_by_output.setdefault(out_id, []).append(rid)
        recipe_inputs[rid] = (out_id, inputs)

        out_era = item_unlock_era.get(out_id)
        if out_era is not None:
            for inp in inputs:
                if inp.startswith("#"):
                    continue
                inp_era = item_unlock_era.get(inp, 1)
                if inp_era > out_era:
                    errors.append(f"CYCLE/SOFTLOCK: recipe {rid} (output {out_id} at Era {out_era}) requires {inp} gated at Era {inp_era}!")

    # Validate datapack recipes under pack/kubejs/data/ascension/recipe/*.json
    dp_recipe_dir = KUBEJS / "data" / "ascension" / "recipe"
    dp_recipes = sorted(dp_recipe_dir.glob("*.json")) if dp_recipe_dir.is_dir() else []
    if not dp_recipes:
        errors.append("Missing datapack recipes in pack/kubejs/data/ascension/recipe/")
    for rf in dp_recipes:
        try:
            rdata = json.loads(rf.read_text(encoding="utf-8"))
            if "type" not in rdata or "result" not in rdata:
                errors.append(f"Invalid datapack recipe JSON (missing type/result): {rf.name}")
        except Exception as exc:
            errors.append(f"Corrupt datapack recipe JSON {rf.name}: {exc}")
    print(f"Validated {len(dp_recipes)} datapack recipe JSON(s): {[p.name for p in dp_recipes]}")

    for era in spec["eras"]:
        if era["number"] >= 2:
            m_item = era["milestone_item"]
            rlist = routes_by_output.get(m_item, [])
            if len(rlist) < 2:
                errors.append(f"Era {era['number']} milestone {m_item} has fewer than 2 alternative routes: {rlist}")

    earth_only_outputs = {"ascension:aerospace_controller", "ad_astra:nasa_workbench"}
    forbidden_before_space = ("ad_astra:desh", "ad_astra:ostrum", "ad_astra:calorite", "ad_astra:moon", "ad_astra:mars", "adastraplanets:")
    for rid, (out_id, inputs) in recipe_inputs.items():
        if out_id in earth_only_outputs:
            for inp in inputs:
                if inp.startswith(forbidden_before_space):
                    errors.append(f"SPACE SOFTLOCK: {rid} ({out_id}) requires extraterrestrial item {inp} before 1st rocket!")

    # 3. Verify custom ascension items, textures, models, and EMC exclusions
    ascension_items = set(re.findall(r'id:\s*"(ascension:[a-z0-9_]+)"', (KUBEJS / "startup_scripts" / "01_ascension_items.js").read_text()))
    print(f"Registered custom ascension items: {len(ascension_items)}")

    for aid in sorted(ascension_items):
        short = aid.split(":")[1]
        if not (KUBEJS / "assets" / "ascension" / "textures" / "item" / f"{short}.png").is_file():
            errors.append(f"Missing texture for {aid}")
        if not (KUBEJS / "assets" / "ascension" / "models" / "item" / f"{short}.json").is_file():
            errors.append(f"Missing model for {aid}")

    emc_policy = json.loads((PACK / "config" / "ProjectE" / "custom_emc.json").read_text())
    emc_excluded = {e["id"] for e in emc_policy["entries"] if e.get("emc") == 0}
    expected = dict.fromkeys(spec["emc_exclusions"], 0)
    expected.update(spec["emc_values"])
    if len(emc_policy["entries"]) != len(expected) or {e["id"]: e["emc"] for e in emc_policy["entries"]} != expected:
        errors.append("ProjectE custom EMC differs from eras.json")
    if set(spec["emc_values"]) & (set(item_unlock_era) | emc_excluded):
        errors.append("Positive EMC on a gated or excluded item")

    fusion = json.loads((KUBEJS / "data/ascension/recipe/orbital_fusion.json").read_text())
    if fusion["result"] != {"id": "draconicevolution:awakened_core", "count": 2} or len(fusion["ingredients"]) != 8:
        errors.append("Orbital fusion must supply both cores with eight injectors")
    for part in fusion["ingredients"]:
        if item_unlock_era.get(part["ingredient"]["item"], 1) > 9:
            errors.append(f"Fusion blocked in era IX by {part}")
    for route, key in [("chaotic", "draconicevolution:chaotic_core"), ("infinity", "avaritia:infinity_catalyst")]:
        required = {key, "ascension:cosmic_matrix", "ascension:pressure_alloy", "ascension:orbital_beacon"}
        _, inputs = recipe_inputs.get("ascension:ascension_core_" + route, (None, []))
        if not required.issubset(inputs):
            errors.append(f"Missing final ingredients for {route}: {required.difference(inputs)}")

    for aid in sorted(ascension_items):
        if aid not in emc_excluded:
            errors.append(f"Ascension item missing from ProjectE EMC exclusion policy: {aid}")

    forbidden_rewards = set(emc_excluded) | set(item_unlock_era.keys())

    # 4. Audit ALL FTB Quests chapter groups, reward tables, chapters, links, global DAG, and real registry IDs
    groups_text = (FTBQ / "chapter_groups.snbt").read_text(encoding="utf-8")
    valid_group_ids = set(re.findall(r'id:\s*"([A-F0-9]{16})"', groups_text))

    table_files = sorted((FTBQ / "reward_tables").glob("*.snbt")) if (FTBQ / "reward_tables").is_dir() else []
    valid_table_longs = set()
    all_global_ids = {}  # id -> source file
    referenced_items = set()
    referenced_dims = set()
    referenced_structs = set()
    referenced_biomes = set()
    referenced_entities = set()
    referenced_advancements = set()
    line_warnings = []
    quest_chapter = {}
    quest_task_items = {}

    def register_id(hex_id: str, src: str):
        if hex_id[0] not in "1234567":
            errors.append(f"FTB Quests ID {hex_id} in {src} overflows signed Java Long.parseLong(hex, 16) (must start with 1..7)")
        if hex_id in all_global_ids:
            errors.append(f"Duplicate FTB Quests ID {hex_id} in {src} (already in {all_global_ids[hex_id]})")
        else:
            all_global_ids[hex_id] = src

    for gid in valid_group_ids:
        register_id(gid, "chapter_groups.snbt")

    for tf in table_files:
        txt = tf.read_text(encoding="utf-8")
        ids = re.findall(r'\bid:\s*"([A-F0-9]{16})"', txt)
        if not ids:
            errors.append(f"Reward table missing id: {tf.name}")
            continue
        table_hex = ids[0]
        valid_table_longs.add(int(table_hex, 16))
        for i in ids:
            register_id(i, f"reward_tables/{tf.name}")
        for it in re.findall(r'item:\s*\{\s*count:\s*\d+,\s*id:\s*"([^"]+)"\s*\}', txt):
            referenced_items.add(it)
            if it in forbidden_rewards:
                errors.append(f"Reward table {tf.name} grants gated/EMC-excluded item: {it}")

    chapter_files = sorted((FTBQ / "chapters").glob("*.snbt"))
    if not chapter_files:
        errors.append("No FTB Quests chapter files found!")

    q_deps = {}
    q_links = []
    stage_unlocks_found = set()
    chapter_cmd_unlocks_found = set()

    for cf in chapter_files:
        txt = cf.read_text(encoding="utf-8")
        # Check group ref
        mg = re.search(r'\tgroup:\s*"([A-F0-9]{16})"', txt)
        if not mg or mg.group(1) not in valid_group_ids:
            errors.append(f"Chapter {cf.name} references unknown group ID")

        # Register chapter ID + quest/task/reward/link IDs (excluding dependencies/linked_quest/group)
        for line in txt.splitlines():
            m = re.match(r'^\t+id:\s*"([A-F0-9]{16})"$', line)
            if m:
                register_id(m.group(1), f"chapters/{cf.name}")

        # Parse quest links
        for lq in re.findall(r'linked_quest:\s*"([A-F0-9]{16})"', txt):
            q_links.append((cf.name, lq))

        # Parse referenced items (icons, tasks, rewards), dimensions, structures, table_ids
        for it in re.findall(r'(?:icon|item):\s*\{[^}]*\bid:\s*"([a-z0-9_]+:[a-z0-9_/.-]+)"', txt):
            referenced_items.add(it)
        for dim in re.findall(r'\tdimension:\s*"([^"]+)"', txt):
            referenced_dims.add(dim)
        for st in re.findall(r'\tstructure:\s*"([^"]+)"', txt):
            referenced_structs.add(st)
        referenced_biomes.update(re.findall(r'\tbiome:\s*"([^"#]+)"', txt))
        referenced_entities.update(re.findall(r'\tentity:\s*"([^"]+)"', txt))
        referenced_advancements.update(re.findall(r'\tadvancement:\s*"([^"]+)"', txt))
        for tid in re.findall(r'\ttable_id:\s*(\d+)L', txt):
            if int(tid) not in valid_table_longs:
                errors.append(f"Chapter {cf.name} references unknown reward table_id: {tid}L")

        # Check stage rewards
        for stg in re.findall(r'\tstage:\s*"(ascension:era_\d+)"', txt):
            stage_unlocks_found.add(stg)
        for cmd in re.findall(r'\tcommand:\s*"/chapters add @s (ascension:era_\d+)"', txt):
            chapter_cmd_unlocks_found.add(cmd)

        # Parse quests and rewards inside quests section
        chapter_coords = []
        q_section = txt.split("\tquests: [\n", 1)[1] if "\tquests: [\n" in txt else ""
        quest_chunks = re.split(r"(?:^|\n)\t\t\{\n", q_section)[1:]
        for qc in quest_chunks:
            m_id = re.search(r'(?:^|\n)\t\t\tid:\s*"([A-F0-9]{16})"', qc)
            if not m_id:
                continue
            qid = m_id.group(1)
            m_deps = re.search(r'dependencies:\s*\[([^\]]+)\]', qc)
            deps = re.findall(r'"([A-F0-9]{16})"', m_deps.group(1)) if m_deps else []
            q_deps[qid] = deps
            quest_chapter[qid] = cf.stem
            quest_task_items[qid] = re.findall(r'\bid:\s*"([a-z0-9_]+:[^"]+)"', qc.split("\t\t\ttasks: [", 1)[-1])

            # Validate non-empty title, description, tasks
            if not re.search(r'(?:^|\n)\t\t\ttitle:\s*"[^"]+"', qc):
                errors.append(f"Quest {qid} in {cf.name} has empty/missing title")
            if not re.search(r'(?:^|\n)\t\t\tdescription:\s*\[', qc):
                errors.append(f"Quest {qid} in {cf.name} has empty/missing description")
            if not re.search(r'(?:^|\n)\t\t\ttasks:\s*\[', qc):
                errors.append(f"Quest {qid} in {cf.name} has empty/missing tasks")

            # Check coordinates for overlaps inside chapter
            mx = re.search(r'(?:^|\n)\t\t\tx:\s*(-?\d+(?:\.\d+)?)d', qc)
            my = re.search(r'(?:^|\n)\t\t\ty:\s*(-?\d+(?:\.\d+)?)d', qc)
            if mx and my:
                chapter_coords.append((qid, float(mx.group(1)), float(my.group(1))))

            # Verify no reward item in this quest grants a gated/excluded item
            m_rew = re.search(r'\trewards:\s*\[(.*?)\n\t\t\t\]', qc, re.S)
            if m_rew:
                for rit in re.findall(r'item:\s*\{\s*count:\s*\d+,\s*id:\s*"([^"]+)"\s*\}', m_rew.group(1)):
                    if rit in forbidden_rewards:
                        errors.append(f"Quest {qid} in {cf.name} rewards gated/excluded item: {rit}")

        # Include quest_link coordinates in overlap check
        if "\tquest_links: [\n" in txt:
            ql_sec = txt.split("\tquest_links: [\n", 1)[1].split("\n\t]", 1)[0]
            for qlc in re.split(r"(?:^|\n)\t\t\{\n", ql_sec)[1:]:
                mlid = re.search(r'(?:^|\n)\t\t\tid:\s*"([A-F0-9]{16})"', qlc)
                mx = re.search(r'(?:^|\n)\t\t\tx:\s*(-?\d+(?:\.\d+)?)d', qlc)
                my = re.search(r'(?:^|\n)\t\t\ty:\s*(-?\d+(?:\.\d+)?)d', qlc)
                if mlid and mx and my:
                    chapter_coords.append((f"link:{mlid.group(1)}", float(mx.group(1)), float(my.group(1))))

        # Dependency lines must not run over an unrelated node (they become unreadable in the book).
        where = {qid: (x, y) for qid, x, y in chapter_coords}
        for qid, (x2, y2) in where.items():
            for dep in q_deps.get(qid, []):
                if dep not in where:
                    continue
                x1, y1 = where[dep]
                span = (x2 - x1) ** 2 + (y2 - y1) ** 2
                for other, (x0, y0) in where.items():
                    if other in (qid, dep) or not span:
                        continue
                    t = ((x0 - x1) * (x2 - x1) + (y0 - y1) * (y2 - y1)) / span
                    if 0.02 < t < 0.98 and abs((x2 - x1) * (y1 - y0) - (x1 - x0) * (y2 - y1)) / span ** 0.5 < 0.45:
                        line_warnings.append(f"{cf.stem}: {dep} -> {qid} over {other}")

        for i in range(len(chapter_coords)):
            id1, x1, y1 = chapter_coords[i]
            for j in range(i + 1, len(chapter_coords)):
                id2, x2, y2 = chapter_coords[j]
                dist = ((x1 - x2) ** 2 + (y1 - y2) ** 2) ** 0.5
                if dist < 0.75:
                    errors.append(f"Overlapping nodes in {cf.name}: {id1} ({x1},{y1}) vs {id2} ({x2},{y2}) dist={dist:.2f}")

    # Verify all 9 Era stages (era_2..era_10) have BOTH gamestage and /chapters add rewards
    expected_stages = {f"ascension:era_{i}" for i in range(2, 11)}
    if stage_unlocks_found != expected_stages:
        errors.append(f"Missing gamestage rewards for eras: {sorted(expected_stages - stage_unlocks_found)}")
    if chapter_cmd_unlocks_found != expected_stages:
        errors.append(f"Missing /chapters add command rewards for eras: {sorted(expected_stages - chapter_cmd_unlocks_found)}")

    # Verify all quest links point to real quest IDs
    for cname, lq in q_links:
        if lq not in q_deps:
            errors.append(f"Chapter {cname} quest_link references unknown quest ID {lq}")

    # Global cross-chapter DFS cycle detection
    state = {}
    def dfs(node):
        if state.get(node) == 1:
            return True
        if state.get(node) == 2:
            return False
        state[node] = 1
        for dep in q_deps.get(node, []):
            if dep not in q_deps:
                errors.append(f"FTB Quest {node} depends on unknown quest ID {dep}")
            elif dfs(dep):
                return True
        state[node] = 2
        return False

    for q in q_deps:
        if dfs(q):
            errors.append(f"Cycle detected in FTB Quests dependency graph at {q}")
            break

    # The main campaign must finish without the optional pillars and never ask for an item from a later era.
    gate = {i: era["number"] for era in spec["eras"] for i in era["gated_items"]}
    for number in range(1, 11):
        todo, path = [quest_id(f"era_{number}")], set()
        while todo:
            node = todo.pop()
            if node not in path:
                path.add(node)
                todo.extend(q_deps.get(node, []))
        for node in path:
            if quest_chapter[node].startswith(OPTIONAL_PILLARS):
                errors.append(f"Era {number} depends on optional pillar quest {node} ({quest_chapter[node]})")
            for item in quest_task_items[node]:
                if gate.get(item, 0) > number:
                    errors.append(f"Era {number} path asks for {item}, unlocked only in era {gate[item]} ({node})")

    # 5. Real registry check, read from the locked JARs. Never silent when the JARs are missing.
    skipped = []
    registry = registry_index.load()
    if registry is None:
        skipped.append("registry (items, dimensions, structures, biomes, entities, recipe inputs): JARs missing in dist/")
    else:
        known_items = registry["items"] | registry["models"] | registry_index.pack_items()
        manifest_path = PACK / "structures" / "manifest.json"
        own = {w["id"] for w in json.loads(manifest_path.read_text(encoding="utf-8"))["worldgen_structures"]}
        # Dimensions made in code have no JSON; each one below is named in the mod's language file or docs.
        code_dims = {"minecraft:the_nether", "minecraft:the_end", "minecraft:overworld", "compactmachines:compact_world",
                     "everyminingdimension:overworld_mining_dimension", "everyminingdimension:nether_mining_dimension",
                     "everyminingdimension:end_mining_dimension"}
        for label, refs, known in (
            ("item", referenced_items, known_items),
            ("dimension", referenced_dims, registry["dimensions"] | code_dims),
            ("structure", referenced_structs, registry["structures"] | own),
            ("biome", referenced_biomes, registry["biomes"]),
            ("entity", referenced_entities, registry["entities"]),
            ("advancement", referenced_advancements, registry["advancements"]),
        ):
            for ref in sorted(refs):
                if ref not in known:
                    errors.append(f"Unknown {label} ID in FTB Quests: {ref}")
        for ref, rid in sorted(phase_items):
            if ref not in known_items:
                errors.append(f"{rid}: unknown item {ref}")
        for rid, (out_id, inputs) in recipe_inputs.items():
            for ref in [out_id, *inputs]:
                if not ref.startswith("#") and ref not in known_items:
                    errors.append(f"Unknown item {ref} in recipe {rid}")

    # The Phase 17 IDs (quests, tasks, rewards, links, chapters) are player progress: none may disappear.
    base = json.loads((ROOT / "tools/baseline/quests_p17.json").read_text(encoding="utf-8"))
    for kind in ("quest_ids", "task_ids", "reward_ids", "link_ids"):
        lost = set(base[kind]) - set(all_global_ids)
        if lost:
            errors.append(f"Phase 17 {kind} lost ({len(lost)}): {sorted(lost)[:5]}")
    lost = set(base["chapters"]) - {cf.stem for cf in chapter_files}
    if lost:
        errors.append(f"Phase 17 chapters lost: {sorted(lost)}")

    # 6. Check Loot Modifiers JSON validity
    glm_index = json.loads((KUBEJS / "data" / "neoforge" / "loot_modifiers" / "global_loot_modifiers.json").read_text())
    for entry in glm_index["entries"]:
        name = entry.split(":")[1]
        mf = KUBEJS / "data" / "ascension" / "loot_modifiers" / f"{name}.json"
        if not mf.is_file():
            errors.append(f"Missing loot modifier file: {mf}")
        else:
            md = json.loads(mf.read_text())
            trel = md["table"].split(":")[1]
            lt = KUBEJS / "data" / "ascension" / "loot_table" / f"{trel}.json"
            if not lt.is_file():
                errors.append(f"Missing bonus loot table: {lt}")

    if errors:
        print("AUDIT FAILED:")
        for e in errors:
            print("  -", e)
        sys.exit(1)

    print(
        f"PROGRESSION & QUESTBOOK AUDIT PASSED: {len(spec['eras'])} eras, {len(recipe_blocks)} recipes (>=2 routes/era), "
        f"{len(valid_group_ids)} quest groups, {len(chapter_files)} chapters, {len(q_deps)} acyclic quests, "
        f"{len(q_links)} quest links, {len(table_files)} reward tables, {len(referenced_items)} unique item refs {"NOT checked" if skipped else "checked against the JARs"}, "
        f"{len(emc_excluded)} EMC exclusions, {len(glm_index['entries'])} loot modifiers, 0 errors!"
    )
    print(f"Dependency lines crossing another node: {len(line_warnings)}")
    for warning in line_warnings[:15]:
        print("  -", warning)
    for item in skipped:
        print("SKIPPED (not verified):", item)


if __name__ == "__main__":
    main()
