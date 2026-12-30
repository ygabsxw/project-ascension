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
from questbook_data.p11_intro_campaign import build_p11_intro_campaign
from questbook_data.p11_create_vehicles import build_p11_create_vehicles
from questbook_data.p11_mekanism_mi_oritech import build_p11_mekanism_mi_oritech
from questbook_data.p11_tech_ae_rs import build_p11_tech_ae_rs
from questbook_data.p11_space_exploration import build_p11_space_exploration
from questbook_data.p12_expeditions import expeditions
from questbook_data.p13_vehicles import vehicle_chapter
from questbook_data.p11_magic_genesis import build_p11_magic_genesis
from questbook_data.p11_farm_deco_endgame import build_p11_farm_deco_endgame
from questbook_data.p14_endgame_integration import build_p14_endgame_integration
from questbook_data.p16_salvage_recovery import build_p16_salvage_recovery
from questbook_data.p17_space_program import build_p17_space_program


def build_reward_tables() -> list[dict]:
    """7 balanced support reward tables — strictly basic consumables/building/spares, NEVER gated/milestone items."""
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
        {
            "filename": "suprimentos_culinaria",
            "title": "Suprimentos de Fazenda & Culinária",
            "icon": "minecraft:bread",
            "loot_size": 1,
            "order_index": 4,
            "rewards": [
                {"item": "minecraft:wheat_seeds", "count": 16, "weight": 2.0},
                {"item": "minecraft:carrot", "count": 12, "weight": 1.8},
                {"item": "minecraft:potato", "count": 12, "weight": 1.8},
                {"item": "minecraft:bone_meal", "count": 24, "weight": 1.6},
                {"item": "minecraft:bread", "count": 16, "weight": 1.5},
            ],
        },
        {
            "filename": "suprimentos_magia",
            "title": "Suprimentos Arcanos Básicos",
            "icon": "minecraft:amethyst_shard",
            "loot_size": 1,
            "order_index": 5,
            "rewards": [
                {"item": "minecraft:lapis_lazuli", "count": 16, "weight": 2.0},
                {"item": "minecraft:amethyst_shard", "count": 12, "weight": 1.8},
                {"item": "minecraft:book", "count": 8, "weight": 1.6},
                {"item": "minecraft:glowstone_dust", "count": 16, "weight": 1.5},
                {"item": "minecraft:gold_ingot", "count": 6, "weight": 1.2},
            ],
        },
        {
            "filename": "suprimentos_espaco",
            "title": "Suprimentos de Expedição Espacial",
            "icon": "minecraft:cooked_beef",
            "loot_size": 1,
            "order_index": 6,
            "rewards": [
                {"item": "minecraft:iron_block", "count": 2, "weight": 1.5},
                {"item": "minecraft:glass", "count": 32, "weight": 1.8},
                {"item": "minecraft:coal_block", "count": 4, "weight": 1.8},
                {"item": "minecraft:cooked_beef", "count": 16, "weight": 2.0},
                {"item": "minecraft:ender_pearl", "count": 4, "weight": 1.4},
            ],
        },
    ]


def generate_questbook():
    spec = json.loads((PACK / "progression" / "eras.json").read_text(encoding="utf-8"))
    forbidden_rewards = set(spec["emc_exclusions"])
    for era in spec["eras"]:
        forbidden_rewards.update(era["gated_items"])

    p11_intro = build_p11_intro_campaign()
    p11_create = build_p11_create_vehicles()
    p11_mmo = build_p11_mekanism_mi_oritech()
    p11_tars = build_p11_tech_ae_rs()
    p11_sp = build_p11_space_exploration()
    p11_mg = build_p11_magic_genesis()
    p11_fde = build_p11_farm_deco_endgame()
    p14_eg = build_p14_endgame_integration()
    p16_sr = build_p16_salvage_recovery()
    p17_sp = build_p17_space_program()

    # Split Phase 11 chapters cleanly into preserved 6 groups + 3 new thematic groups (9 total)
    groups = [
        ("group.intro_guide", "Guia & Primeiros Passos", build_group_01_intro() + [p11_intro[0]]),
        ("group.main_campaign", "Campanha Principal — Dez Eras", build_group_02_eras() + [p11_intro[1]]),
        ("group.create_vehicles", "Engenharia Create & Veículos", build_group_03_create() + p11_create + [vehicle_chapter()]),
        ("group.tech_endgame", "Tecnologia, Indústria & Endgame", build_group_04_tech() + p11_mmo + p11_tars[:3] + p11_fde[2:4] + p14_eg),
        ("group.ae_rs_logistics", "AE2, RS2, Logística & Computação", p11_tars[3:]),
        ("group.space_exploration", "Espaço & Exploração", build_group_05_space_exploration() + p11_sp + [expeditions()] + p16_sr + p17_sp),
        ("group.magic_genesis_projects", "Magia & Dimensões", build_group_06_magic_genesis_projects() + p11_mg[:3]),
        ("group.genesis_colonies", "Genesis, Fazenda & Colônias", p11_mg[3:] + p11_fde[:2]),
        ("group.building_qol", "Construção, Economia & QoL", p11_fde[4:]),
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
