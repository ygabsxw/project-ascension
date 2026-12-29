#!/usr/bin/env python3
"""Deterministic Phase 5 Quest Book Generator for Project Ascension (0.5.0).

Generates the full PT-BR didactic FTB Quests 2101.1.42 tree in pack/config/ftbquests/quests/:
- data.snbt
- chapter_groups.snbt (6 thematic groups)
- reward_tables/*.snbt (4 balanced support reward tables — zero milestone/EMC-excluded items)
- chapters/*.snbt (23 cohesive, deeply didactic chapters preserving all 20 Phase 4 deterministic IDs)

Also enforces reward safety against pack/progression/eras.json before writing.
"""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from questbook_lib import (
    FTBQ,
    PACK,
    fid,
    render_chapter,
    render_reward_table,
    snbt_str,
)
from questbook_data.group_01_intro_eras import build_group_01_intro, build_group_02_eras
from questbook_data.group_03_create import build_group_03_create
from questbook_data.group_04_tech import build_group_04_tech
from questbook_data.group_05_06_space_world_magic import (
    build_group_05_space_exploration,
    build_group_06_magic_genesis_projects,
)


def build_reward_tables() -> list[dict]:
    """4 balanced support reward tables — strictly basic consumables/building/spares, NEVER gated/milestone items."""
    return [
        {
            "filename": "suprimentos_basicos",
            "title": "Suprimentos de Sobrevivência",
            "icon": "minecraft:chest",
            "loot_size": 1,
            "order_index": 0,
            "rewards": [
                {"item": "minecraft:torch", "count": 32, "weight": 2.0},
                {"item": "minecraft:cooked_beef", "count": 12, "weight": 2.0},
                {"item": "minecraft:coal", "count": 24, "weight": 1.8},
                {"item": "minecraft:iron_ingot", "count": 8, "weight": 1.2},
                {"item": "minecraft:copper_ingot", "count": 16, "weight": 1.5},
                {"item": "minecraft:oak_log", "count": 32, "weight": 1.5},
            ],
        },
        {
            "filename": "pecas_engenharia",
            "title": "Peças de Engenharia",
            "icon": "create:cogwheel",
            "loot_size": 1,
            "order_index": 1,
            "rewards": [
                {"item": "create:andesite_alloy", "count": 12, "weight": 2.0},
                {"item": "create:shaft", "count": 16, "weight": 1.8},
                {"item": "create:cogwheel", "count": 8, "weight": 1.6},
                {"item": "minecraft:redstone", "count": 24, "weight": 1.8},
                {"item": "minecraft:quartz", "count": 16, "weight": 1.5},
                {"item": "pipez:universal_pipe", "count": 8, "weight": 1.2},
                {"item": "mekanism:ingot_osmium", "count": 8, "weight": 1.2},
            ],
        },
        {
            "filename": "kit_exploracao",
            "title": "Kit de Exploração",
            "icon": "minecraft:spyglass",
            "loot_size": 1,
            "order_index": 2,
            "rewards": [
                {"item": "minecraft:golden_apple", "count": 2, "weight": 1.5},
                {"item": "minecraft:ender_pearl", "count": 4, "weight": 1.5},
                {"item": "minecraft:torch", "count": 48, "weight": 2.0},
                {"item": "minecraft:cooked_porkchop", "count": 16, "weight": 1.8},
                {"item": "minecraft:glass", "count": 32, "weight": 1.5},
                {"item": "minecraft:scaffolding", "count": 32, "weight": 1.6},
            ],
        },
        {
            "filename": "pacote_decoracao",
            "title": "Pacote de Arquitetura & Decoração",
            "icon": "framedblocks:framed_cube",
            "loot_size": 1,
            "order_index": 3,
            "rewards": [
                {"item": "framedblocks:framed_cube", "count": 24, "weight": 2.0},
                {"item": "minecraft:white_concrete", "count": 32, "weight": 1.8},
                {"item": "minecraft:smooth_stone", "count": 32, "weight": 1.8},
                {"item": "minecraft:lantern", "count": 12, "weight": 1.6},
                {"item": "minecraft:glass", "count": 32, "weight": 1.5},
                {"item": "minecraft:dark_oak_log", "count": 32, "weight": 1.5},
            ],
        },
    ]


def generate_questbook():
    spec = json.loads((PACK / "progression" / "eras.json").read_text(encoding="utf-8"))
    forbidden_rewards = set(spec["emc_exclusions"])
    for era in spec["eras"]:
        forbidden_rewards.update(era["gated_items"])

    groups = [
        ("group.intro_guide", "Guia & Primeiros Passos", build_group_01_intro()),
        ("group.main_campaign", "Campanha Principal — Dez Eras", build_group_02_eras()),
        ("group.create_vehicles", "Engenharia Create & Veículos", build_group_03_create()),
        ("group.tech_endgame", "Tecnologia, Automação & Endgame", build_group_04_tech()),
        ("group.space_exploration", "Espaço & Exploração", build_group_05_space_exploration()),
        ("group.magic_genesis_projects", "Magia, Genesis & Projetos", build_group_06_magic_genesis_projects()),
    ]
    reward_tables = build_reward_tables()

    # Safety check: no reward item or reward table entry may grant a gated/EMC-excluded item!
    for rt in reward_tables:
        for entry in rt["rewards"]:
            if entry["item"] in forbidden_rewards:
                raise RuntimeError(f"SECURITY/BALANCE VIOLATION: reward table {rt['filename']} contains gated/excluded item {entry['item']}")

    for _, _, chapters in groups:
        for ch in chapters:
            for q in ch["quests"]:
                for r in q.get("rewards", []):
                    if r["type"] == "item" and r["item"] in forbidden_rewards:
                        raise RuntimeError(f"SECURITY/BALANCE VIOLATION: quest {q['key']} reward grants gated/excluded item {r['item']}")

    # Prepare directories cleanly (remove stale chapter/table snbts before regenerating deterministically)
    chapters_dir = FTBQ / "chapters"
    tables_dir = FTBQ / "reward_tables"
    chapters_dir.mkdir(parents=True, exist_ok=True)
    tables_dir.mkdir(parents=True, exist_ok=True)
    for old in chapters_dir.glob("*.snbt"):
        old.unlink()
    for old in tables_dir.glob("*.snbt"):
        old.unlink()

    # 1. Write data.snbt
    data_snbt = """{
\tdefault_autoclaim_rewards: "disabled"
\tdefault_consume_items: false
\tdefault_quest_disable_jei: false
\tdefault_quest_shape: "circle"
\tdefault_reward_team: false
\tdetection_delay: 20
\tdisable_gui: false
\tdrop_book_on_death: false
\tdrop_loot_crates: false
\temergency_items_cooldown: 300
\tfallback_locale: "en_us"
\tgrid_scale: 0.5d
\tlock_message: ""
\tloot_crate_no_drop: {
\t\tboss: 0
\t\tmonster: 600
\t\tpassive: 4000
\t}
\tpause_game: false
\tprogression_mode: "linear"
\tshow_lock_icons: true
\tverify_on_load: true
\tversion: 13
}
"""
    (FTBQ / "data.snbt").write_text(data_snbt, encoding="utf-8")

    # 2. Write chapter_groups.snbt
    grp_blocks = []
    for gkey, gtitle, _ in groups:
        gid = fid(gkey)
        grp_blocks.append(f'\t\t{{\n\t\t\tid: "{gid}"\n\t\t\ttitle: {snbt_str(gtitle)}\n\t\t}}')
    groups_snbt = "{\n\tchapter_groups: [\n" + "\n".join(grp_blocks) + "\n\t]\n}\n"
    (FTBQ / "chapter_groups.snbt").write_text(groups_snbt, encoding="utf-8")

    # 3. Write reward tables
    for rt in reward_tables:
        (tables_dir / f"{rt['filename']}.snbt").write_text(render_reward_table(rt), encoding="utf-8")

    # 4. Write chapters
    total_chapters = 0
    total_quests = 0
    total_links = 0
    for gkey, _, chapters in groups:
        gid = fid(gkey)
        for idx, ch in enumerate(chapters):
            snbt = render_chapter(ch, gid, idx)
            (chapters_dir / f"{ch['filename']}.snbt").write_text(snbt, encoding="utf-8")
            total_chapters += 1
            total_quests += len(ch["quests"])
            total_links += len(ch.get("quest_links", []))

    print(
        f"Generated Phase 5 Quest Book: {len(groups)} chapter groups, {total_chapters} chapters, "
        f"{total_quests} quests, {total_links} quest links, {len(reward_tables)} reward tables."
    )


if __name__ == "__main__":
    generate_questbook()
