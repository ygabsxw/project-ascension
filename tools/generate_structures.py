#!/usr/bin/env python3
"""Deterministic generator for the original structures and the Phase 12 expansion.

Generates 100% original (CC0-1.0 / Project Ascension internal) assets:
- 11 worldgen structures across Land (4), Ocean (3), Genesis (2), Space (2) in pack/kubejs/data/ascension/:
  - structure/<id>.nbt (1.21.1 gzipped Structure Template NBT, DataVersion 3955)
  - worldgen/structure/<id>.json
  - worldgen/structure_set/<id>.json
  - worldgen/template_pool/<id>.json
  - tags/worldgen/biome/has_structure/<id>.json
  - loot_table/chests/structure_<id>.json
- 5 player-facing Create Schematicannon blueprints in pack/schematics/*.nbt (pure safe static blocks)
- Phase 12 families, modular pools, printable additions and assembly guide in the client.
- Asset/license/material manifest in pack/structures/manifest.json
"""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from nbt_lib import StructureCanvas, write_gzip_nbt
from assentar import assentar, corte
from structures_p12.entradas import acertar
from structures_p12.identity_p18 import apply_identity

PACK = ROOT / "pack"
DATA = PACK / "kubejs" / "data" / "ascension"
SCHEMATICS = PACK / "schematics"


def write_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


# =============================================================================
# 10 ORIGINAL WORLDGEN STRUCTURES (TERRA, MAR, GENESIS, ESPAÇO)
# =============================================================================

def hangar_ribs(c, accent):
    """Exterior trusses, runway edge lights and glazed clerestory."""
    mid = c.sx // 2
    top = c.sy - 1
    for side in (-1, 1):
        edge = mid + side * mid
        for z in (1, 5, 9, 13):
            c.fill(edge, 1, z, edge, top - 3, z, "minecraft:polished_andesite")
            for level in range(3):
                x = edge - side * (1 + level * 2)
                c.fill(x, top - 2 + level, z, x - side * 2, top - 2 + level, z, accent)
            c.set(mid + side * (mid - 3), 0, z, "minecraft:sea_lantern")
        for z in (2, 6, 10):
            c.fill(edge - side, 2, z, edge - side, 4, z + 2, "minecraft:light_blue_stained_glass")
        c.fill(edge - side, 1, 14, edge - side, top - 3, 14, accent)
    for z in range(2, 14, 3):
        c.set(mid, 0, z, "minecraft:gray_concrete")
    c.fill(3, top - 2, 1, c.sx - 4, top - 2, 1, "minecraft:light_blue_stained_glass")
    c.fill(5, top - 1, 1, c.sx - 6, top - 1, 1, accent)


def build_field_lab() -> StructureCanvas:
    """11x7x9 — Laboratório de Campo (Terra): fundação de pedra, paredes quartzo/tijolo, claraboia, interior acessível."""
    c = StructureCanvas(11, 7, 9, fill_air=True)
    # Foundation + floor
    c.fill(0, 0, 0, 10, 0, 8, "minecraft:stone_bricks")
    c.fill(1, 0, 1, 9, 0, 7, "minecraft:polished_andesite")
    # Walls
    c.hollow_box(1, 1, 1, 9, 4, 7, "minecraft:smooth_quartz", "minecraft:air")
    c.fill(2, 1, 2, 8, 1, 6, "minecraft:air")
    # Corner pillars
    for x in (1, 9):
        for z in (1, 7):
            c.fill(x, 1, z, x, 5, z, "minecraft:deepslate_bricks")
    # Roof with skylight
    c.fill(0, 5, 0, 10, 5, 8, "minecraft:deepslate_brick_slab", {"type": "bottom", "waterlogged": "false"})
    c.fill(2, 5, 2, 8, 5, 6, "minecraft:smooth_stone")
    c.fill(4, 4, 3, 6, 5, 5, "minecraft:glass")
    # Entrance door (south, z=7)
    c.place_door(5, 1, 7, "minecraft:oak_door", facing="north")
    c.set(5, 0, 8, "minecraft:smooth_stone")
    # Windows
    c.fill(3, 2, 1, 7, 3, 1, "minecraft:glass")
    c.fill(1, 2, 3, 1, 3, 5, "minecraft:glass")
    c.fill(9, 2, 3, 9, 3, 5, "minecraft:glass")
    # Interior lab benches, equipment, lighting & loot
    c.set(2, 1, 2, "minecraft:crafting_table")
    c.set(3, 1, 2, "minecraft:furnace", {"facing": "south", "lit": "false"})
    c.set(4, 1, 2, "create:andesite_casing")
    c.set(7, 1, 2, "minecraft:bookshelf")
    c.set(8, 1, 2, "minecraft:bookshelf")
    c.set(8, 2, 2, "minecraft:bookshelf")
    c.set(2, 1, 5, "minecraft:barrel", {"facing": "up", "open": "false"})
    c.place_loot_chest(8, 1, 5, "ascension:chests/structure_field_lab", facing="west")
    c.place_lantern(3, 4, 4, hanging=True)
    c.place_lantern(7, 4, 4, hanging=True)
    # Botanical samples, striped entrance hood and rooftop weather station.
    for x in (2, 8):
        c.fill(x, 1, 8, x, 3, 8, "minecraft:polished_andesite")
        c.fill(x, 2, 7, x + (1 if x == 2 else -1), 3, 7, "minecraft:light_blue_stained_glass")
    for x in range(2, 9):
        c.set(x, 4, 8, "minecraft:cyan_concrete" if x % 2 else "minecraft:white_concrete")
    for x in (3, 7):
        c.set(x, 1, 8, "minecraft:composter")
        c.set(x, 2, 8, "minecraft:azalea_leaves", {"persistent": "true"})
    c.fill(2, 6, 2, 3, 6, 3, "minecraft:cut_copper")
    c.set(5, 1, 4, "minecraft:cartography_table")
    c.set(5, 2, 4, "minecraft:potted_fern")
    return c


def build_industrial_bunker() -> StructureCanvas:
    """13x8x13 — Bunker Industrial semi-enterrado: deepslate + concreto + decoração estática Create + 2 baús."""
    c = StructureCanvas(13, 8, 13, fill_air=True)
    # Reinforced lower chamber (y=0..4) + reinforced surface roof (y=5..6)
    c.hollow_box(0, 0, 0, 12, 5, 12, "minecraft:deepslate_bricks", "minecraft:air")
    c.fill(1, 0, 1, 11, 0, 11, "minecraft:gray_concrete")
    # Surface cap + ventilation tower
    c.fill(1, 6, 1, 11, 6, 11, "minecraft:smooth_stone_slab", {"type": "bottom", "waterlogged": "false"})
    c.fill(5, 6, 5, 7, 7, 7, "minecraft:deepslate_tiles")
    c.set(6, 7, 6, "minecraft:iron_bars")
    # Access vestibule at south (z=12)
    c.fill(5, 1, 12, 7, 3, 12, "minecraft:air")
    c.place_door(6, 1, 11, "minecraft:iron_door", facing="north")
    c.set(5, 2, 12, "minecraft:stone_button", {"face": "wall", "facing": "south", "powered": "false"})
    c.set(5, 2, 10, "minecraft:stone_button", {"face": "wall", "facing": "north", "powered": "false"})
    # Interior pillars & static industrial decor
    for x in (3, 9):
        for z in (3, 9):
            c.fill(x, 1, z, x, 4, z, "create:industrial_iron_block")
    c.fill(2, 1, 2, 2, 2, 5, "create:copper_casing")
    c.fill(10, 1, 2, 10, 2, 5, "create:andesite_casing")
    c.set(6, 1, 2, "minecraft:anvil", {"facing": "south"})
    c.set(5, 1, 2, "minecraft:crafting_table")
    c.set(7, 1, 2, "minecraft:barrel", {"facing": "up", "open": "false"})
    # Lighting
    for x, z in ((3, 6), (9, 6), (6, 4), (6, 8)):
        c.place_lantern(x, 4, z, hanging=True)
    # Loot chests
    c.place_loot_chest(2, 1, 8, "ascension:chests/structure_industrial_bunker", facing="east")
    c.place_loot_chest(10, 1, 8, "ascension:chests/structure_industrial_bunker", facing="west")
    # Armoured portal and emergency roof access above the burial line.
    for x in (5, 7):
        c.fill(x, 1, 11, x, 3, 11, "minecraft:polished_blackstone")
        c.set(x, 3, 12, "minecraft:yellow_concrete")
        c.fill(x, 0, 3, x, 0, 10, "minecraft:yellow_concrete")
    for x in (1, 3, 9, 11):
        c.fill(x, 1, 12, x, 5, 12, "minecraft:polished_deepslate")
        c.set(x, 4, 12, "minecraft:orange_concrete")
    for x in (2, 9):
        c.fill(x, 6, 2, x + 1, 6, 4, "minecraft:polished_blackstone_bricks")
        c.fill(x, 7, 2, x + 1, 7, 4, "minecraft:iron_trapdoor")
    c.fill(8, 1, 5, 8, 6, 5, "minecraft:deepslate_tiles")
    c.fill(8, 1, 6, 8, 6, 6, "minecraft:ladder", {"facing": "south"})
    c.set(8, 7, 6, "minecraft:spruce_trapdoor", {"facing": "south"})
    return c


def research_pavilion(c, x, z, width, depth, levels, trim):
    """Steel grid, ribbon glazing, recessed floors and a fractured skylight."""
    c.fill(x, 3, z, x + width, 3, z + depth, "minecraft:smooth_stone")
    for level in range(levels):
        y = 3 + level * 7
        c.hollow_box(x, y + 1, z, x + width, y + 7, z + depth, "minecraft:white_concrete", "minecraft:air")
        c.fill(x + 1, y + 1, z + 1, x + width - 1, y + 1, z + depth - 1, "minecraft:air")
        for wall in (x, x + width):
            c.fill(wall, y + 2, z + 1, wall, y + 4, z + depth - 1, "minecraft:light_blue_stained_glass")
            c.fill(wall, y + 6, z, wall, y + 6, z + depth, trim)
            for dz in range(0, depth + 1, 5):
                c.fill(wall, y + 1, z + dz, wall, y + 6, z + dz, "minecraft:polished_deepslate")
        for wall in (z, z + depth):
            c.fill(x + 1, y + 2, wall, x + width - 1, y + 4, wall, "minecraft:light_blue_stained_glass")
            c.fill(x, y + 6, wall, x + width, y + 6, wall, trim)
            for dx in range(0, width + 1, 5):
                c.fill(x + dx, y + 1, wall, x + dx, y + 6, wall, "minecraft:polished_deepslate")
        for dx in range(5, width, 10):
            for dz in range(5, depth, 10):
                c.set(x + dx, y + 7, z + dz, "minecraft:sea_lantern")
    center = x + width // 2
    roof = 3 + levels * 7
    c.fill(center - 1, 4, z + depth, center + 1, 7, z + depth, "minecraft:air")
    c.fill(center - 3, 8, z + depth, center + 3, 8, z + depth + 2, trim)
    c.fill(x + 2, 5, z + depth, x + 3, 6, z + depth, "minecraft:air")
    c.fill(center - 3, roof, z + 3, center + 3, roof, z + depth - 3, "minecraft:glass")
    for dz in range(3, depth - 2, 5):
        c.fill(center - 3, roof, z + dz, center + 3, roof, z + dz, trim)
    c.fill(center, roof, z + 5, center + 2, roof, z + 7, "minecraft:air")
    c.fill(x + 2, roof + 1, z + 2, x + 4, roof + 1, z + 5, "minecraft:gray_concrete")
    c.fill(x + 2, roof + 2, z + 2, x + 4, roof + 2, z + 5, "minecraft:iron_trapdoor")


def research_room(c, x, y, z, subject, trim):
    """Individual specimen rooms face a shared three-block-wide gallery."""
    c.fill(x, y, z, x + 11, y, z + 10, trim)
    c.fill(x + 1, y, z + 1, x + 10, y, z + 9, "minecraft:smooth_stone")
    for wall in (x, x + 11):
        c.fill(wall, y + 1, z, wall, y + 5, z + 10, "minecraft:glass")
        c.fill(wall, y + 1, z + 4, wall, y + 3, z + 6, "minecraft:air")
    for wall in (z, z + 10):
        c.fill(x, y + 1, wall, x + 11, y + 5, wall, "minecraft:glass")
    for a in (x + 2, x + 7):
        c.fill(a, y + 1, z + 2, a + 2, y + 1, z + 3, "minecraft:smooth_quartz")
        c.fill(a, y + 1, z + 7, a + 2, y + 1, z + 7, "minecraft:polished_andesite")
        c.set(a, y + 2, z + 7, "minecraft:lectern", {"facing": "north"})
        if subject == "minerals":
            c.set(a, y + 2, z + 2, "minecraft:calcite")
            c.set(a + 1, y + 2, z + 2, "minecraft:amethyst_block")
            c.set(a + 1, y + 3, z + 2, "minecraft:amethyst_cluster", {"facing": "up"})
        elif subject == "plants":
            c.set(a, y + 2, z + 2, "minecraft:potted_fern")
            c.set(a + 2, y + 2, z + 2, "minecraft:potted_azalea_bush")
            c.set(a + 1, y + 2, z + 7, "minecraft:moss_block")
        elif subject == "optics":
            c.set(a, y + 2, z + 2, "minecraft:daylight_detector")
            c.fill(a + 2, y + 2, z + 2, a + 2, y + 3, z + 2, "minecraft:cyan_stained_glass")
            c.set(a + 2, y + 2, z + 7, "minecraft:lever", {"face": "floor"})
        else:
            c.fill(a, y + 2, z + 2, a + 2, y + 3, z + 2, "minecraft:black_concrete")
            c.set(a + 1, y + 2, z + 2, trim)
            c.set(a + 1, y + 2, z + 7, "minecraft:cartography_table")
    c.place_loot_chest(x + 9, y + 1, z + 9, "ascension:chests/field_" + subject, facing="west")
    c.set(x + 1, y + 1, z + 1, "minecraft:cobweb")


def research_greenhouse(c, z, wild):
    """An overgrown conservatory and a second house with irrigation beds."""
    c.fill(4, 3, z, 24, 3, z + 24, "minecraft:mossy_stone_bricks")
    for x in range(4, 25):
        roof = 9 + min(x - 4, 24 - x, 6)
        for dz in range(25):
            b = z + dz
            if dz in (0, 24) or x in (4, 24):
                c.fill(x, 4, b, x, roof, b, "minecraft:glass")
                c.set(x, 4, b, "minecraft:dark_prismarine")
            if dz % 6 == 0:
                c.set(x, roof, b, "minecraft:weathered_cut_copper")
                if x in (4, 24):
                    c.fill(x, 4, b, x, roof, b, "minecraft:dark_prismarine")
            else:
                c.set(x, roof, b, "minecraft:glass")
    c.fill(13, 4, z, 15, 7, z, "minecraft:air")
    c.fill(13, 4, z + 24, 15, 7, z + 24, "minecraft:air")
    c.fill(24, 4, z + 10, 24, 7, z + 14, "minecraft:air")
    c.fill(13, 3, z, 15, 3, z + 24, "minecraft:spruce_planks")
    c.fill(16, 3, z + 11, 24, 3, z + 13, "minecraft:spruce_planks")
    for x in (7, 17):
        for dz in (3, 15):
            if wild:
                c.fill(x, 3, z + dz, x + 4, 3, z + dz + 6, "minecraft:moss_block")
                park_tree(c, x + 2, z + dz + 3, 7)
                c.set(x, 4, z + dz, "minecraft:flowering_azalea")
            else:
                c.fill(x, 3, z + dz, x + 4, 3, z + dz + 6, "minecraft:farmland", {"moisture": "7"})
                crop = "minecraft:wheat" if x == 7 else "minecraft:carrots"
                c.fill(x, 4, z + dz, x + 4, 4, z + dz + 6, crop, {"age": "7"})
                c.fill(x + 2, 4, z + dz, x + 2, 4, z + dz + 6, "minecraft:air")
                c.fill(x + 2, 3, z + dz, x + 2, 3, z + dz + 6, "minecraft:water")
                c.set(x + 2, 6, z + dz + 3, "minecraft:sea_lantern")
                c.fill(x + 2, 7, z + dz + 3, x + 2, 13, z + dz + 3, "minecraft:chain")
    c.fill(10, 15, z + 7, 13, 15, z + 10, "minecraft:air")
    c.fill(4, 5, z + 13, 4, 7, z + 16, "minecraft:air")
    key = "field_canopy" if wild else "field_crops"
    c.place_loot_chest(8, 4, z + 12, "ascension:chests/" + key, facing="east")


def build_research_complex() -> StructureCanvas:
    """Two-storey research campus with a specimen hall and satellite buildings."""
    from random import Random

    c = StructureCanvas(91, 24, 73, fill_air=True)
    c.fill(0, 0, 0, 90, 1, 72, "minecraft:stone")
    c.fill(0, 2, 0, 90, 2, 72, "minecraft:dirt")
    c.fill(0, 3, 0, 90, 3, 72, "minecraft:grass_block")
    rng = Random(160101)
    for x in (26, 43, 60):
        c.fill(x, 3, 2, x + 4, 3, 71, "minecraft:stone_bricks")
    for z in (6, 15, 32, 49, 67):
        c.fill(2, 3, z, 88, 3, z + 3, "minecraft:stone_bricks")
    for _ in range(750):
        x, z = rng.randrange(91), rng.randrange(73)
        if c.blocks[x, 3, z][0] == "minecraft:stone_bricks":
            c.set(x, 3, z, rng.choice(("minecraft:mossy_stone_bricks", "minecraft:cracked_stone_bricks")))
    # Preserve the old outpost and the only telemetry roll at the southern checkpoint.
    for (x, y, z), block in build_field_lab().blocks.items():
        c.blocks[x + 40, y + 3, z + 57] = block
    research_pavilion(c, 30, 12, 30, 30, 2, "minecraft:cyan_concrete")
    for x, y, z, subject, color in (
        (32, 3, 14, "minerals", "orange"), (47, 3, 14, "plants", "lime"),
        (32, 10, 30, "optics", "light_blue"), (47, 10, 30, "signals", "yellow"),
    ):
        research_room(c, x, y, z, subject, "minecraft:" + color + "_terracotta")
    # Cross-corridor, stair flight and archive overlooking the main approach.
    for wall in (30, 60):
        c.fill(wall, 4, 26, wall, 7, 28, "minecraft:air")
    c.fill(44, 4, 12, 46, 7, 12, "minecraft:air")
    c.fill(36, 10, 26, 40, 10, 28, "minecraft:air")
    for step in range(7):
        c.fill(34 + step, 4 + step, 26, 34 + step, 4 + step, 28,
               "minecraft:stone_brick_stairs", {"facing": "east"})
        c.fill(34 + step, 3 + step, 26, 34 + step, 3 + step, 28, "minecraft:polished_deepslate")
    for x in (33, 37, 41):
        c.fill(x, 4, 32, x, 6, 38, "minecraft:bookshelf")
        c.fill(x, 7, 32, x, 7, 38, "minecraft:spruce_slab")
    c.fill(37, 4, 35, 37, 7, 37, "minecraft:air")
    c.place_loot_chest(35, 4, 37, "ascension:chests/field_archive", facing="north")
    c.fill(50, 4, 34, 57, 4, 35, "minecraft:polished_deepslate")
    c.set(54, 5, 34, "minecraft:lectern", {"facing": "south"})
    c.set(56, 5, 35, "minecraft:potted_fern")
    # Rooftop radio aerial and upstairs operations desk.
    c.fill(52, 18, 20, 52, 22, 20, "minecraft:iron_bars")
    c.fill(50, 21, 20, 54, 21, 20, "minecraft:polished_blackstone")
    c.set(52, 23, 20, "minecraft:shroomlight")
    c.fill(48, 11, 18, 56, 11, 19, "minecraft:gray_concrete")
    c.fill(48, 12, 18, 56, 13, 18, "minecraft:black_concrete")
    for x in (49, 52, 55):
        c.set(x, 12, 19, "minecraft:lever", {"face": "floor"})
    c.place_loot_chest(54, 11, 21, "ascension:chests/field_radio", facing="west")

    research_greenhouse(c, 4, True)
    research_greenhouse(c, 40, False)
    research_pavilion(c, 66, 5, 20, 25, 2, "minecraft:orange_terracotta")
    # The overhead link crosses the lane without blocking ground traffic.
    c.fill(60, 10, 24, 66, 10, 28, "minecraft:polished_deepslate")
    c.fill(60, 11, 25, 66, 14, 27, "minecraft:air")
    for z in (24, 28):
        c.fill(60, 11, z, 66, 14, z, "minecraft:light_blue_stained_glass")
    c.fill(60, 15, 24, 66, 15, 28, "minecraft:cyan_concrete")
    c.fill(62, 12, 28, 63, 14, 28, "minecraft:air")
    for x in (69, 72, 80, 83):
        for z in (10, 18):
            c.place_bed(x, 11, z, color="cyan", facing="north")
            c.set(x, 11, z + 1, "minecraft:barrel")
    c.place_loot_chest(82, 11, 25, "ascension:chests/field_crew", facing="west")
    c.fill(76, 4, 6, 76, 10, 6, "minecraft:polished_deepslate")
    c.fill(76, 4, 7, 76, 10, 7, "minecraft:ladder", {"facing": "south"})
    for x in (69, 79):
        c.fill(x, 4, 12, x + 4, 4, 13, "minecraft:spruce_planks")
        for z in (11, 14):
            c.fill(x, 4, z, x + 4, 4, z, "minecraft:spruce_stairs", {"facing": "north" if z == 11 else "south"})
    c.fill(68, 4, 23, 72, 4, 23, "minecraft:smoker", {"facing": "south"})
    c.fill(80, 4, 23, 83, 4, 24, "minecraft:barrel")
    c.place_loot_chest(79, 4, 23, "ascension:chests/field_food", facing="south")

    # Two isolated test chambers and a service gallery between them.
    research_pavilion(c, 66, 40, 20, 25, 1, "minecraft:yellow_concrete")
    for z in (50, 55):
        c.fill(67, 4, z, 85, 9, z, "minecraft:orange_stained_glass")
        c.fill(75, 4, z, 77, 7, z, "minecraft:air")
    for x in (70, 79):
        c.hollow_box(x, 4, 43, x + 3, 8, 47, "minecraft:cyan_stained_glass", "minecraft:water")
        c.fill(x + 1, 4, 44, x + 2, 4, 46, "minecraft:sea_lantern")
        c.fill(x + 1, 5, 45, x + 1, 6, 45, "minecraft:prismarine_bricks")
        c.fill(x, 4, 58, x + 3, 4, 61, "minecraft:polished_blackstone")
        c.fill(x + 1, 5, 59, x + 2, 7, 60, "minecraft:light_gray_concrete")
        c.fill(x, 8, 58, x + 3, 8, 61, "minecraft:orange_terracotta")
        c.set(x + 1, 9, 59, "create:andesite_casing")
    c.fill(80, 6, 59, 81, 7, 60, "minecraft:air")
    c.set(80, 6, 59, "minecraft:cobweb")
    c.fill(68, 4, 52, 72, 4, 52, "minecraft:gray_concrete")
    c.set(69, 5, 52, "minecraft:lever", {"face": "floor"})
    c.place_loot_chest(84, 4, 44, "ascension:chests/field_tanks", facing="south")
    c.place_loot_chest(68, 4, 62, "ascension:chests/field_pressure", facing="east")
    c.place_loot_chest(83, 4, 53, "ascension:chests/field_service", facing="north")
    # Retention pond and a collapsed pergola in the entrance garden.
    for x in range(32, 42):
        for z in range(46, 57):
            d = (x - 36)**2 + (z - 51)**2
            if d < 23:
                c.set(x, 3, z, "minecraft:water" if d < 15 else "minecraft:mossy_stone_bricks")
    for x in (51, 57):
        for z in (47, 55):
            c.fill(x, 4, z, x, 7, z, "minecraft:stripped_spruce_log")
        c.fill(x, 8, 47, x, 8, 55, "minecraft:spruce_planks")
    for z in (47, 49, 55):
        c.fill(51, 8, z, 57, 8, z, "minecraft:spruce_planks")
    c.fill(52, 4, 51, 56, 4, 51, "minecraft:spruce_log", {"axis": "x"})
    for x, z in ((7, 34), (21, 34), (34, 6), (55, 6), (60, 61), (84, 35), (36, 62)):
        park_tree(c, x, z, rng.randint(6, 9))
    for x, z in ((31, 44), (51, 45), (58, 44), (64, 32), (68, 67), (23, 65), (41, 66)):
        for dx in range(3):
            c.set(x + dx, 3, z, "minecraft:moss_block")
            c.set(x + dx, 4, z, "minecraft:azalea_leaves", {"persistent": "true"})
        c.set(x + 1, 5, z, "minecraft:flowering_azalea_leaves", {"persistent": "true"})
    return c


FIELD_SUPPLIES = {
    "field_minerals": ["minecraft:amethyst_shard", "minecraft:calcite", "minecraft:quartz", "minecraft:copper_ingot"],
    "field_plants": ["minecraft:fern", "minecraft:glass_bottle", "minecraft:bone_meal", "minecraft:moss_block"],
    "field_optics": ["minecraft:spyglass", "minecraft:glass", "minecraft:glowstone_dust", "minecraft:amethyst_shard"],
    "field_signals": ["minecraft:repeater", "minecraft:comparator", "minecraft:lever", "minecraft:redstone"],
    "field_archive": ["minecraft:paper", "minecraft:book", "minecraft:map", "minecraft:ink_sac"],
    "field_radio": ["minecraft:compass", "minecraft:copper_ingot", "minecraft:quartz", "minecraft:redstone"],
    "field_canopy": ["minecraft:oak_sapling", "minecraft:vine", "minecraft:melon_seeds", "minecraft:apple"],
    "field_crops": ["minecraft:wheat_seeds", "minecraft:carrot", "minecraft:potato", "minecraft:pumpkin_seeds"],
    "field_crew": ["minecraft:leather", "minecraft:string", "minecraft:torch", "minecraft:paper"],
    "field_food": ["minecraft:bread", "minecraft:baked_potato", "minecraft:apple", "minecraft:carrot"],
    "field_tanks": ["minecraft:prismarine_shard", "minecraft:glass_bottle", "minecraft:kelp", "minecraft:cod"],
    "field_pressure": ["create:shaft", "create:andesite_alloy", "minecraft:iron_nugget", "minecraft:chain"],
    "field_service": ["create:cogwheel", "minecraft:flint", "minecraft:coal", "minecraft:copper_ingot"],
}


BUNKER_LEVELS = (
    (16, "yellow", ("security", "archive", "crew", "supplies")),
    (8, "orange", ("press", "workshop", "freight", "dispatch")),
    (0, "cyan", ("turbines", "power", "pumps", "cooling")),
)


def bunker_gallery(c, floor, color):
    """Loop tunnels and a central cross with hazard paint and recessed lighting."""
    shell = "minecraft:deepslate_bricks"
    for x in (14, 39, 64):
        c.fill(x - 3, floor, 9, x + 3, floor + 7, 49, shell)
    for z in (12, 29, 46):
        c.fill(11, floor, z - 3, 67, floor + 7, z + 3, shell)
    for x in (14, 39, 64):
        c.fill(x - 2, floor + 1, 10, x + 2, floor + 6, 48, "minecraft:air")
        c.fill(x, floor, 10, x, floor, 48, color)
        for z in range(12, 47, 6):
            c.set(x, floor + 6, z, "minecraft:sea_lantern")
    for z in (12, 29, 46):
        c.fill(12, floor + 1, z - 2, 66, floor + 6, z + 2, "minecraft:air")
        c.fill(12, floor, z, 66, floor, z, color)
        for x in range(14, 65, 5):
            c.fill(x, floor + 5, z - 2, x, floor + 5, z + 2, "minecraft:polished_deepslate")
            c.set(x, floor + 5, z, "minecraft:sea_lantern")
        for side in (-2, 2):
            c.fill(14, floor + 4, z + side, 64, floor + 4, z + side, color)
    c.hollow_box(31, floor, 21, 47, floor + 7, 37, shell, "minecraft:air")
    for z in (21, 37):
        c.fill(37, floor + 1, z, 41, floor + 4, z, "minecraft:air")
    for x in (31, 47):
        c.fill(x, floor + 1, 27, x, floor + 4, 31, "minecraft:air")
    c.fill(31, floor, 29, 47, floor, 29, color)
    c.fill(39, floor, 21, 39, floor, 37, color)
    for x in (33, 45):
        for z in (23, 35):
            c.fill(x, floor + 1, z, x, floor + 6, z, "minecraft:polished_deepslate")
            c.set(x, floor + 3, z, "minecraft:shroomlight")
            c.set(x, floor + 4, z, color)
    # A failed ceiling section and broken supply lines leave a passable detour.
    c.fill(51, floor + 4, 27, 53, floor + 4, 27, "minecraft:air")
    c.fill(50, floor + 1, 27, 53, floor + 1, 28, "minecraft:cracked_deepslate_bricks")
    c.set(52, floor + 2, 27, "minecraft:cobweb")
    c.fill(54, floor + 3, 27, 54, floor + 5, 27, "minecraft:chain")


# No alto de cada pilha de estoque vai um objeto do lugar, não um cubo de cor solto.
BUNKER_TOPOS = {
    "archive": ("supplementaries:book_pile", {"books": "3", "waterlogged": "false"}),
    "supplies": ("refurbished_furniture:spruce_crate", {"open": "false"}),
    "freight": ("refurbished_furniture:spruce_crate", {"open": "false"}),
}


def bunker_room(c, x, floor, z, color, role):
    """Two entrances per room keep both sides of the gallery traversable."""
    y = floor + 1
    c.hollow_box(x - 10, floor, z - 9, x + 10, floor + 7, z + 9,
                 "minecraft:deepslate_bricks", "minecraft:air")
    c.fill(x - 9, floor, z - 8, x + 9, floor, z + 8, "minecraft:polished_andesite")
    for dx in (-9, 9):
        c.fill(x + dx, floor, z - 8, x + dx, floor, z + 8, color)
        for dz in (-8, 8):
            c.fill(x + dx, y, z + dz, x + dx, y + 5, z + dz, "minecraft:polished_blackstone")
    for dx in (-6, 0, 6):
        c.fill(x + dx, y + 5, z - 8, x + dx, y + 5, z + 8, "minecraft:polished_deepslate")
        for dz in (-5, 5):
            c.set(x + dx, y + 5, z + dz, "minecraft:sea_lantern")
    entrance_x = x + (10 if x < 39 else -10)
    entrance_z = z + (9 if z < 29 else -9)
    c.fill(entrance_x, y, z - 2, entrance_x, y + 3, z + 2, "minecraft:air")
    c.fill(entrance_x, y + 4, z - 2, entrance_x, y + 4, z + 2, color)
    c.fill(x - 2, y, entrance_z, x + 2, y + 3, entrance_z, "minecraft:air")
    c.fill(x - 2, y + 4, entrance_z, x + 2, y + 4, entrance_z, color)

    if role in ("security", "dispatch", "power"):
        # Instrument wall, two rows of desks and a cracked observation partition.
        c.fill(x - 7, y + 1, z - 8, x + 7, y + 4, z - 8, "minecraft:black_concrete")
        for dx in (-5, 0, 5):
            c.fill(x + dx - 1, y + 2, z - 8, x + dx + 1, y + 3, z - 8, color)
            c.set(x + dx, y + 2, z - 8, "minecraft:sea_lantern")
            for dz in (-5, -1):
                c.fill(x + dx - 1, y, z + dz, x + dx + 1, y, z + dz, "minecraft:gray_concrete")
                c.set(x + dx, y + 1, z + dz, "minecraft:lever", {"face": "floor"})
                c.set(x + dx, y, z + dz + 1, "minecraft:polished_blackstone_stairs", {"facing": "south"})
        for dx in (-7, 3):
            c.fill(x + dx, y, z + 3, x + dx + 4, y + 3, z + 3, "minecraft:cyan_stained_glass")
        c.fill(x - 6, y + 1, z + 3, x - 5, y + 3, z + 3, "minecraft:air")
        c.set(x - 6, y, z + 4, "minecraft:cobweb")
    elif role in ("archive", "supplies", "freight"):
        material = {"archive": "minecraft:bookshelf", "supplies": "minecraft:spruce_planks",
                    "freight": "minecraft:stripped_dark_oak_log"}[role]
        for dx in (-7, -3, 3, 7):
            for dz in (-7, 2):
                a, b = x + dx, z + dz
                c.fill(a, y, b, a, y + 3, b + 3, material)
                c.fill(a, y + 2, b, a, y + 2, b + 3, "minecraft:polished_deepslate")
                c.set(a, y, b + 1, "minecraft:barrel")
                c.set(a, y + 4, b + 3, *BUNKER_TOPOS[role])
        c.fill(x - 7, y, z + 3, x - 7, y + 4, z + 5, "minecraft:air")
        c.fill(x - 7, y, z + 4, x - 4, y, z + 4, "minecraft:cracked_stone_bricks")
        if role == "freight":
            c.fill(x - 8, y, z, x + 8, y, z, "minecraft:rail", {"shape": "east_west"})
    elif role == "crew":
        for dx in (-7, -4, 4, 7):
            c.place_bed(x + dx, y, z - 4, color="gray", facing="north")
            c.set(x + dx, y, z - 6, "minecraft:barrel")
        c.fill(x - 7, y, z + 2, x - 2, y, z + 2, "minecraft:smooth_stone_slab", {"type": "top"})
        c.fill(x - 7, y, z + 3, x - 2, y, z + 3, "minecraft:spruce_stairs", {"facing": "south"})
        c.fill(x + 5, y, z + 2, x + 5, y, z + 6, "minecraft:smoker", {"facing": "west"})
    elif role in ("workshop", "press"):
        # A broken conveyor passes beneath three suspended press heads.
        c.fill(x - 8, y, z - 3, x + 8, y, z - 1, "minecraft:polished_blackstone")
        for dx in (-6, 0, 6):
            c.fill(x + dx, y + 3, z - 2, x + dx, y + 5, z - 2, "minecraft:polished_andesite")
            c.fill(x + dx - 1, y + 2, z - 3, x + dx + 1, y + 2, z - 1, color)
            c.set(x + dx, y + 1, z - 2, "create:andesite_casing")
        c.fill(x + 2, y, z - 3, x + 3, y, z - 1, "minecraft:air")
        for dx in (-6, 4):
            c.fill(x + dx, y, z + 4, x + dx + 2, y, z + 4, "minecraft:blast_furnace", {"facing": "north"})
            c.set(x + dx, y + 1, z + 4, "minecraft:crafting_table")
        if role == "workshop":
            c.set(x - 4, y + 1, z + 4, "minecraft:anvil")
            c.fill(x + 4, y + 1, z + 4, x + 4, y + 5, z + 4, "minecraft:chain")
    else:
        # Generator housings, cooling lines and a contained leak in the pump room.
        for dx in (-5, 5):
            a = x + dx
            c.fill(a - 2, y, z - 6, a + 2, y + 3, z - 2, "minecraft:gray_concrete")
            for offset in (-2, 2):
                c.fill(a + offset, y, z - 6, a + offset, y + 3, z - 2, "minecraft:polished_blackstone")
            c.fill(a - 1, y + 1, z - 2, a + 1, y + 2, z - 2, "minecraft:cyan_stained_glass")
            c.set(a, y + 1, z - 3, "minecraft:sea_lantern")
            c.fill(a, y + 4, z - 4, a, y + 4, z + 6, color)
            c.fill(a, y, z + 6, a, y + 4, z + 6, color)
        if role in ("pumps", "cooling"):
            c.fill(x - 6, y, z + 2, x + 6, y, z + 5, "minecraft:stone_bricks")
            c.fill(x - 5, y, z + 3, x + 5, y, z + 4, "minecraft:water")
            c.fill(x - 1, y, z + 2, x + 1, y, z + 5, "minecraft:polished_deepslate")
            if role == "pumps":
                c.fill(x - 5, y + 4, z + 3, x - 5, y + 4, z + 4, "minecraft:air")
        else:
            c.fill(x - 5, y + 4, z + 3, x + 5, y + 4, z + 3, "minecraft:orange_terracotta")
            c.fill(x, y, z + 3, x, y + 3, z + 3, "create:industrial_iron_block")
    c.place_loot_chest(x - 7, y, z + 7, "ascension:chests/bunker_" + role, facing="east")


def build_bunker_complex() -> StructureCanvas:
    """Sparse sealed galleries below the original gatehouse. Y=27 is ground level."""
    c = StructureCanvas(79, 36, 59, fill_air=False)
    for floor, marking, rooms in BUNKER_LEVELS:
        color = "minecraft:" + marking + "_concrete"
        bunker_gallery(c, floor, color)
        for (x, z), role in zip(((14, 12), (64, 12), (14, 46), (64, 46)), rooms):
            bunker_room(c, x, floor, z, color, role)

    # Stacked stair flights. Cut the double ceiling only where headroom is needed.
    for floor in (0, 8):
        c.fill(37, floor + 7, 32, 41, floor + 8, 34, "minecraft:air")
        for step in range(8):
            c.fill(34 + step, floor + 1 + step, 32, 34 + step, floor + 1 + step, 34,
                   "minecraft:stone_brick_stairs", {"facing": "east"})
            c.fill(34 + step, floor + step, 32, 34 + step, floor + step, 34,
                   "minecraft:polished_deepslate")

    # Two protected surface routes. Service shaft reaches every floor independently.
    c.fill(30, 27, 20, 48, 27, 39, "minecraft:stone_bricks")
    c.fill(30, 28, 20, 48, 35, 39, "minecraft:air")
    for (x, y, z), block in build_industrial_bunker().blocks.items():
        c.blocks[33 + x, 27 + y, 23 + z] = block
    c.fill(36, 23, 28, 38, 26, 30, "minecraft:deepslate_bricks")
    c.fill(37, 17, 28, 37, 27, 28, "minecraft:polished_deepslate")
    c.fill(37, 17, 29, 37, 27, 29, "minecraft:ladder", {"facing": "south"})
    c.fill(66, 27, 42, 74, 27, 51, "minecraft:cracked_stone_bricks")
    c.fill(66, 28, 42, 74, 35, 51, "minecraft:air")
    c.hollow_box(67, 28, 43, 73, 32, 49, "minecraft:gray_concrete", "minecraft:air")
    c.fill(68, 28, 44, 72, 28, 48, "minecraft:air")
    c.fill(69, 28, 49, 71, 30, 49, "minecraft:air")
    c.fill(67, 31, 49, 73, 31, 49, "minecraft:yellow_concrete")
    c.fill(68, 33, 44, 72, 33, 48, "minecraft:iron_trapdoor")
    c.fill(69, 23, 45, 71, 26, 47, "minecraft:deepslate_tiles")
    c.fill(70, 1, 45, 70, 27, 45, "minecraft:polished_deepslate")
    c.fill(70, 1, 46, 70, 27, 46, "minecraft:ladder", {"facing": "south"})
    return c


BUNKER_SUPPLIES = {
    "bunker_security": ["minecraft:compass", "minecraft:lever", "minecraft:torch", "minecraft:iron_nugget"],
    "bunker_archive": ["minecraft:paper", "minecraft:book", "minecraft:map", "minecraft:ink_sac"],
    "bunker_crew": ["minecraft:cooked_beef", "minecraft:bread", "minecraft:leather", "minecraft:apple"],
    "bunker_supplies": ["minecraft:coal", "minecraft:string", "minecraft:iron_ingot", "minecraft:torch"],
    "bunker_press": ["create:andesite_alloy", "create:shaft", "minecraft:copper_ingot", "minecraft:iron_nugget"],
    "bunker_workshop": ["create:cogwheel", "minecraft:chain", "minecraft:flint", "minecraft:lever"],
    "bunker_freight": ["minecraft:rail", "create:shaft", "minecraft:coal", "minecraft:iron_ingot"],
    "bunker_dispatch": ["minecraft:repeater", "minecraft:redstone", "minecraft:comparator", "minecraft:paper"],
    "bunker_turbines": ["mekanism:ingot_steel", "minecraft:coal", "minecraft:redstone", "minecraft:copper_ingot"],
    "bunker_power": ["mekanism:ingot_osmium", "minecraft:repeater", "minecraft:quartz", "minecraft:redstone"],
    "bunker_pumps": ["pipez:universal_pipe", "minecraft:bucket", "minecraft:iron_nugget", "minecraft:lever"],
    "bunker_cooling": ["minecraft:packed_ice", "minecraft:glass_bottle", "minecraft:copper_ingot", "minecraft:iron_nugget"],
}


def build_aeronautics_hangar() -> StructureCanvas:
    """15x9x15 — Hangar de Aeronaves: grande vão livre frontal, pista com faixa amarela, oficina lateral."""
    c = StructureCanvas(15, 9, 15, fill_air=True)
    # Runway floor
    c.fill(0, 0, 0, 14, 0, 14, "minecraft:gray_concrete")
    c.fill(7, 0, 1, 7, 0, 14, "minecraft:yellow_concrete")
    c.fill(1, 0, 1, 1, 0, 13, "minecraft:light_gray_concrete")
    c.fill(13, 0, 1, 13, 0, 13, "minecraft:light_gray_concrete")
    # Side walls + back wall (front z=14 completely open for aircraft!)
    c.fill(1, 1, 1, 1, 5, 13, "minecraft:deepslate_bricks")
    c.fill(13, 1, 1, 13, 5, 13, "minecraft:deepslate_bricks")
    c.fill(1, 1, 1, 13, 5, 1, "minecraft:deepslate_bricks")
    # Arched industrial roof (y=6..8)
    c.fill(1, 6, 1, 2, 6, 13, "minecraft:deepslate_tiles")
    c.fill(12, 6, 1, 13, 6, 13, "minecraft:deepslate_tiles")
    c.fill(2, 7, 1, 4, 7, 13, "minecraft:deepslate_tiles")
    c.fill(10, 7, 1, 12, 7, 13, "minecraft:deepslate_tiles")
    c.fill(4, 8, 1, 10, 8, 13, "minecraft:smooth_stone")
    # Skylight strip
    c.fill(6, 8, 3, 8, 8, 11, "minecraft:glass")
    # Side windows
    for z in (4, 7, 10):
        c.fill(1, 2, z, 1, 3, z + 1, "minecraft:glass")
        c.fill(13, 2, z, 13, 3, z + 1, "minecraft:glass")
    # Back workshop corner
    c.set(3, 1, 2, "minecraft:crafting_table")
    c.set(4, 1, 2, "minecraft:anvil", {"facing": "south"})
    c.set(5, 1, 2, "create:brass_casing")
    c.set(9, 1, 2, "create:andesite_casing")
    c.set(10, 1, 2, "minecraft:barrel", {"facing": "up", "open": "false"})
    c.place_loot_chest(11, 1, 2, "ascension:chests/structure_aeronautics_hangar", facing="south")
    # Beacon lights at entrance
    c.set(1, 1, 14, "minecraft:glowstone")
    c.set(13, 1, 14, "minecraft:glowstone")
    for z in (3, 7, 11):
        c.place_lantern(4, 7, z, hanging=True)
        c.place_lantern(10, 7, z, hanging=True)
    hangar_ribs(c, "minecraft:orange_concrete")
    # Suspended maintenance hoist over the service bay.
    c.fill(2, 5, 4, 12, 5, 4, "minecraft:yellow_concrete")
    c.fill(3, 3, 4, 3, 4, 4, "minecraft:chain")
    c.set(3, 2, 4, "minecraft:grindstone", {"face":"ceiling"})
    return c


def build_rail_depot() -> StructureCanvas:
    """15x8x11 — Estação Ferroviária Antiga: plataforma coberta, linha de trilhos e sala de despacho."""
    c = StructureCanvas(15, 8, 11, fill_air=True)
    # Track bed (z=8..10) + raised station platform (z=0..7)
    c.fill(0, 0, 8, 14, 0, 10, "minecraft:gravel")
    c.fill(0, 1, 9, 14, 1, 9, "minecraft:rail", {"shape": "east_west", "waterlogged": "false"})
    c.fill(0, 0, 0, 14, 1, 7, "minecraft:stone_bricks")
    c.fill(1, 1, 1, 13, 1, 6, "minecraft:polished_andesite")
    # Dispatch office on west half (x=1..7, z=1..5)
    c.hollow_box(1, 2, 1, 7, 5, 5, "minecraft:spruce_planks", "minecraft:air")
    c.fill(2, 2, 2, 6, 2, 4, "minecraft:air")
    for x in (1, 7):
        for z in (1, 5):
            c.fill(x, 2, z, x, 5, z, "minecraft:stripped_dark_oak_log")
    c.place_door(4, 2, 5, "minecraft:oak_door", facing="north")
    c.fill(2, 3, 5, 3, 3, 5, "minecraft:glass")
    c.fill(5, 3, 5, 6, 3, 5, "minecraft:glass")
    # Platform canopy pillars (east half)
    for x in (10, 13):
        c.fill(x, 2, 2, x, 5, 2, "minecraft:stripped_dark_oak_log")
        c.fill(x, 2, 6, x, 5, 6, "minecraft:stripped_dark_oak_log")
    # Interior & platform details
    c.set(2, 2, 2, "minecraft:crafting_table")
    c.set(6, 2, 2, "minecraft:barrel", {"facing": "up", "open": "false"})
    c.place_loot_chest(5, 2, 2, "ascension:chests/structure_rail_depot", facing="south")
    c.set(11, 2, 3, "create:andesite_casing")
    c.set(12, 2, 3, "minecraft:barrel", {"facing": "up", "open": "false"})
    c.place_lantern(4, 4, 3, hanging=True)
    c.place_lantern(10, 5, 5, hanging=True)
    c.place_lantern(13, 5, 5, hanging=True)
    # Ridge, deep eaves, station clock and signal.
    for z in range(1, 8):
        c.fill(0, 6, z, 14, 6, z, "minecraft:dark_oak_planks")
        if 2 <= z <= 6:
            c.fill(0, 7, z, 14, 7, z, "minecraft:spruce_slab" if z != 4 else "minecraft:dark_oak_planks")
    c.fill(0, 1, 7, 14, 1, 7, "minecraft:yellow_terracotta")
    c.fill(9, 2, 4, 12, 2, 4, "minecraft:spruce_stairs", {"facing": "north"})
    c.fill(14, 2, 7, 14, 4, 7, "minecraft:polished_blackstone_wall")
    c.set(14, 5, 7, "minecraft:shroomlight")
    c.fill(3, 6, 7, 5, 6, 7, "minecraft:bricks")
    c.set(4, 6, 7, "minecraft:chiseled_quartz_block")
    for x in (9, 12):
        c.set(x, 2, 5, "minecraft:barrel")
    return c


def build_abyssal_research_station() -> StructureCanvas:
    """13x8x13 — Estação de Pesquisa Abissal (OCEAN_FLOOR_WG): câmara pressurizada SECA com prismarinho escuro e vidro ciano."""
    c = StructureCanvas(13, 8, 13, fill_air=True)
    # Sealed pressure hull (prismarine + deepslate) with dry air interior!
    c.hollow_box(1, 0, 1, 11, 6, 11, "minecraft:dark_prismarine", "minecraft:air")
    c.fill(0, 0, 0, 12, 0, 12, "minecraft:deepslate_bricks")
    c.fill(2, 0, 2, 10, 0, 10, "minecraft:polished_deepslate")
    # Panoramic submarine viewport windows
    for x in range(4, 9):
        c.fill(x, 2, 1, x, 4, 1, "minecraft:cyan_stained_glass")
        c.fill(x, 2, 11, x, 4, 11, "minecraft:cyan_stained_glass")
    for z in range(4, 9):
        c.fill(1, 2, z, 1, 4, z, "minecraft:cyan_stained_glass")
        c.fill(11, 2, z, 11, 4, z, "minecraft:cyan_stained_glass")
    # Skylight dome
    c.fill(4, 6, 4, 8, 6, 8, "minecraft:cyan_stained_glass")
    # Airlock vestibule (south, z=11..12)
    c.place_door(6, 1, 11, "minecraft:iron_door", facing="north")
    c.set(5, 2, 12, "minecraft:stone_button", {"face": "wall", "facing": "south", "powered": "false"})
    c.set(5, 2, 10, "minecraft:stone_button", {"face": "wall", "facing": "north", "powered": "false"})
    # Interior scientific consoles & sea lanterns
    for x, z in ((2, 2), (10, 2), (2, 10), (10, 10)):
        c.set(x, 5, z, "minecraft:sea_lantern")
    c.set(3, 1, 3, "minecraft:crafting_table")
    c.set(4, 1, 3, "create:copper_casing")
    c.set(8, 1, 3, "create:brass_casing")
    c.set(9, 1, 3, "minecraft:barrel", {"facing": "up", "open": "false"})
    c.place_loot_chest(6, 1, 3, "ascension:chests/structure_abyssal_station", facing="south")
    # External pressure hoops and a raised glass observation cupola.
    for i in (2, 4, 8, 10):
        for edge in (0, 12):
            for x, z in ((i, edge), (edge, i)):
                c.fill(x, 1, z, x, 5, z, "minecraft:prismarine_bricks")
                c.set(x, 5, z, "minecraft:sea_lantern")
    for x in range(3, 10):
        for z in range(3, 10):
            d = (x - 6)**2 + (z - 6)**2
            if d <= 10:
                c.set(x, 7, z, "minecraft:cyan_stained_glass" if d < 8 else "minecraft:dark_prismarine")
                c.set(x, 6, z, "minecraft:air" if d < 5 else "minecraft:prismarine_bricks")
    for x in (3, 9):
        c.fill(x, 1, 5, x, 1, 8, "minecraft:polished_deepslate")
        c.set(x, 2, 6, "minecraft:sea_lantern")
        c.set(x, 3, 6, "minecraft:cyan_stained_glass")
    return c


def abyss_module(c, x, z, accent):
    """Octagonal pressure vessel, stepped observation dome and seabed anchors."""
    for dx in range(-9, 10):
        for dz in range(-9, 10):
            edge = max(abs(dx), abs(dz), abs(dx) + abs(dz) - 5)
            if edge > 9:
                continue
            a, b = x + dx, z + dz
            floor = "minecraft:polished_deepslate" if edge >= 8 else "minecraft:smooth_stone"
            c.set(a, 4, b, floor)
            if edge == 9:
                c.fill(a, 5, b, a, 10, b, "minecraft:dark_prismarine")
                if abs(dx) != 5 and abs(dz) != 5:
                    c.fill(a, 6, b, a, 8, b, "minecraft:light_blue_stained_glass")
                c.set(a, 9, b, accent)
            else:
                c.fill(a, 5, b, a, 10, b, "minecraft:air")
            # Each concentric step overlaps the next vertically at the seam.
            y = 11 + max(0, (8 - edge) // 2)
            shell = "minecraft:prismarine_bricks" if edge >= 8 or dx == 0 or dz == 0 else "minecraft:cyan_stained_glass"
            if y > 11:
                c.fill(a, 11, b, a, y - 1, b, "minecraft:air")
            c.set(a, y, b, shell)
    for dx in (-6, 6):
        for dz in (-6, 6):
            c.fill(x + dx, 0, z + dz, x + dx, 3, z + dz, "minecraft:deepslate_bricks")
            c.set(x + dx, 10, z + dz, "minecraft:sea_lantern")
            c.set(x + dx, 4, z + dz, "minecraft:sea_lantern")
    c.set(x, 15, z, "minecraft:sea_lantern")


def abyss_corridor(c, x, z, length, along_x):
    """Bridge two hulls. The end rings replace the walls around each opening."""
    for i in range(length + 1):
        ring = i % 5 == 0 or i == length
        for offset in range(-3, 4):
            a = x + (i if along_x else offset)
            b = z + (offset if along_x else i)
            side = abs(offset)
            c.set(a, 4, b, "minecraft:sea_lantern" if ring and side == 2 else "minecraft:dark_prismarine")
            roof = 9 if side < 2 else 8
            if side == 3:
                c.fill(a, 5, b, a, 8, b, "minecraft:prismarine_bricks" if ring else "minecraft:glass")
            else:
                c.fill(a, 5, b, a, roof - 1, b, "minecraft:air")
                c.set(a, roof, b, "minecraft:polished_deepslate" if ring else "minecraft:light_blue_stained_glass")
            if ring and side == 3:
                c.fill(a, 0, b, a, 3, b, "minecraft:deepslate_bricks")


def abyss_berth(c, east):
    """A flooded approach with illuminated guidance hoops and a dry double door."""
    sign = 1 if east else -1
    for i in range(23):
        x = 41 + sign * (10 + i)
        c.fill(x, 3, 53, x, 3, 67, "minecraft:deepslate_tiles")
        for z in (54, 66):
            c.set(x, 4, z, "minecraft:yellow_concrete" if i % 4 else "minecraft:sea_lantern")
        if i in (2, 11, 21):
            for z in (53, 67):
                c.fill(x, 0, z, x, 14, z, "minecraft:prismarine_bricks")
                c.set(x, 10, z, "minecraft:sea_lantern")
            c.fill(x, 14, 53, x, 14, 67, "minecraft:dark_prismarine")
            c.fill(x, 14, 58, x, 14, 62, "minecraft:sea_lantern")
    # Explicit water clears any seabed protruding into the approach.
    c.fill(41 + sign * 10, 4, 55, 41 + sign * 32, 13, 65, "minecraft:water")
    facing = "east" if east else "west"
    for i in range(5, 10):
        x = 41 + sign * i
        c.fill(x, 5, 59, x, 7, 61, "minecraft:prismarine_bricks")
        if i in (5, 9):
            c.place_door(x, 5, 60, "minecraft:warped_door", facing=facing)
        else:
            c.fill(x, 5, 60, x, 6, 60, "minecraft:air")
            c.set(x, 7, 60, "minecraft:sea_lantern")
    c.place_loot_chest(41 + sign * 6, 5, 56,
                       "ascension:chests/abyss_" + ("salvage" if east else "diving"), facing="south")


def build_abyssal_base() -> StructureCanvas:
    """Seven dry modules linked by glass galleries, with two wet submarine bays."""
    c = StructureCanvas(83, 18, 73, fill_air=False)
    for x, z, color in ((14, 12, "lime"), (41, 12, "blue"), (68, 12, "purple"),
                        (14, 37, "orange"), (68, 37, "red"), (41, 60, "yellow")):
        abyss_module(c, x, z, f"minecraft:{color}_concrete")

    # Keep the original scientific hub, trimming the exterior air and opening the axes.
    for (x, y, z), block in build_abyssal_research_station().blocks.items():
        if 1 <= x <= 11 and 1 <= z <= 11 and (y < 7 or block[0] != "minecraft:air"):
            c.blocks[x + 35, y + 4, z + 31] = block
    for x in (14, 68):
        abyss_corridor(c, x, 21, 7, False)
    for x in (23, 50):
        abyss_corridor(c, x, 12, 9, True)
    abyss_corridor(c, 23, 37, 13, True)
    abyss_corridor(c, 46, 37, 13, True)
    abyss_corridor(c, 41, 21, 11, False)
    abyss_corridor(c, 41, 42, 9, False)
    c.set(40, 6, 41, "minecraft:air")
    c.set(41, 5, 34, "minecraft:air")
    c.place_loot_chest(39, 5, 40, "ascension:chests/structure_abyssal_station", facing="east")

    # Corroded communication mast, broken receiver and a fallen section on the seabed.
    c.fill(41, 16, 12, 41, 17, 12, "minecraft:weathered_cut_copper")
    c.fill(39, 17, 12, 43, 17, 12, "minecraft:weathered_cut_copper")
    c.set(43, 17, 12, "minecraft:sea_lantern")
    c.fill(26, 0, 20, 34, 0, 20, "minecraft:oxidized_cut_copper")
    c.fill(27, 0, 18, 27, 0, 22, "minecraft:weathered_cut_copper")
    for x, z in ((14, 12), (68, 12), (14, 37), (68, 37), (41, 60)):
        for dx, dz in ((-6, 5), (-5, 6), (5, -6), (6, -5)):
            c.set(x + dx, 11, z + dz, "minecraft:oxidized_cut_copper")
        for dx in (-4, 4):
            c.fill(x + dx, 0, z + 9, x + dx, 8, z + 9, "minecraft:cracked_deepslate_bricks")
            c.set(x + dx, 9, z + 9, "minecraft:weathered_cut_copper")
    # Detached maintenance panel and emergency lighting by the southern gallery.
    c.fill(38, 5, 46, 38, 6, 48, "minecraft:cracked_deepslate_bricks")
    c.set(39, 5, 47, "minecraft:polished_blackstone_slab")
    c.set(43, 4, 47, "minecraft:shroomlight")

    # Marine biology: sealed specimen tanks, algae benches and an overturned work area.
    for x in (10, 17):
        c.hollow_box(x, 5, 7, x + 2, 9, 9, "minecraft:glass", "minecraft:water")
        c.set(x + 1, 5, 8, "minecraft:sea_lantern")
        c.set(x + 1, 6, 8, "minecraft:kelp")
        c.fill(x, 5, 15, x + 2, 5, 16, "minecraft:cyan_terracotta")
        c.set(x, 6, 15, "minecraft:potted_fern")
    c.place_loot_chest(8, 5, 12, "ascension:chests/abyss_biology", facing="east")
    c.fill(17, 5, 13, 18, 5, 13, "minecraft:moss_block")
    c.set(17, 6, 13, "minecraft:azalea")

    # Geological assay benches, mineral samples and core storage.
    for x in (64, 72):
        for z in (7, 15):
            c.fill(x - 1, 5, z, x + 1, 5, z + 1, "minecraft:polished_deepslate")
            c.set(x, 6, z, "minecraft:amethyst_block")
            c.set(x, 7, z, "minecraft:amethyst_cluster", {"facing": "up"})
            c.set(x - 1, 6, z + 1, "minecraft:calcite")
    c.fill(74, 5, 10, 74, 6, 13, "minecraft:barrel")
    c.place_loot_chest(73, 5, 14, "ascension:chests/abyss_geology", facing="west")

    # Sonar control, archives and a darkened console.
    for x in range(35, 48):
        c.set(x, 5, 7, "minecraft:gray_concrete")
        c.set(x, 6, 6, "minecraft:black_concrete" if x % 3 else "minecraft:cyan_stained_glass")
        if x % 2:
            c.set(x, 6, 7, "minecraft:lever", {"face": "floor"})
    c.fill(35, 5, 16, 38, 7, 16, "minecraft:bookshelf")
    c.fill(44, 5, 16, 47, 5, 16, "minecraft:cartography_table")
    c.set(44, 6, 16, "minecraft:cobweb")
    c.place_loot_chest(36, 5, 15, "ascension:chests/abyss_archive", facing="north")
    c.place_loot_chest(46, 5, 8, "ascension:chests/abyss_sonar", facing="south")

    # Crew bunks and galley in the western module.
    for x in (9, 12, 16, 19):
        for z in (32, 39):
            c.place_bed(x, 5, z, color="cyan", facing="south")
            c.set(x, 5, z - 1, "minecraft:barrel")
    c.fill(11, 5, 43, 17, 5, 43, "minecraft:smooth_quartz")
    c.set(14, 5, 43, "minecraft:smoker", {"facing": "north"})
    c.set(13, 6, 43, "minecraft:cobweb")
    c.place_loot_chest(8, 5, 36, "ascension:chests/abyss_crew", facing="east")
    c.place_loot_chest(18, 5, 43, "ascension:chests/abyss_food", facing="north")

    # Pump room with ruptured pipe, maintenance stores and an intact bypass.
    for z in (33, 41):
        c.fill(62, 8, z, 74, 8, z, "minecraft:orange_terracotta")
        for x in (63, 73):
            c.fill(x, 5, z, x, 8, z, "minecraft:polished_blackstone")
            c.set(x, 6, z, "minecraft:furnace", {"facing": "south"})
        c.fill(66, 5, z, 70, 5, z, "minecraft:deepslate_tiles")
    c.fill(67, 8, 41, 68, 8, 41, "minecraft:air")
    c.fill(67, 5, 41, 68, 5, 42, "minecraft:black_concrete")
    c.place_loot_chest(74, 5, 37, "ascension:chests/abyss_engineering", facing="west")
    c.set(70, 6, 41, "minecraft:cobweb")
    for east in (False, True):
        abyss_berth(c, east)
    c.fill(39, 5, 65, 43, 5, 65, "minecraft:barrel")
    c.set(41, 6, 65, "minecraft:cartography_table")
    return c


ABYSS_SUPPLIES = {
    "abyss_biology": ["minecraft:glass_bottle", "minecraft:kelp", "minecraft:bone_meal", "minecraft:sea_pickle"],
    "abyss_geology": ["minecraft:amethyst_shard", "minecraft:calcite", "minecraft:copper_ingot", "minecraft:quartz"],
    "abyss_archive": ["minecraft:paper", "minecraft:book", "minecraft:ink_sac", "minecraft:map"],
    "abyss_sonar": ["minecraft:redstone", "minecraft:comparator", "minecraft:compass", "minecraft:repeater"],
    "abyss_crew": ["minecraft:leather", "minecraft:string", "minecraft:torch", "minecraft:book"],
    "abyss_food": ["minecraft:cooked_cod", "minecraft:dried_kelp", "minecraft:bread", "minecraft:baked_potato"],
    "abyss_engineering": ["create:andesite_alloy", "minecraft:iron_ingot", "minecraft:lever", "minecraft:chain"],
    "abyss_diving": ["minecraft:prismarine_shard", "minecraft:cod", "minecraft:glass_bottle", "minecraft:kelp"],
    "abyss_salvage": ["minecraft:copper_ingot", "minecraft:iron_nugget", "minecraft:coal", "minecraft:prismarine_crystals"],
}


def build_ocean_platform() -> StructureCanvas:
    """13x11x13 — Plataforma Oceânica: pilares sobre o mar, convés elevado, guindaste e abrigo técnico."""
    c = StructureCanvas(13, 11, 13, fill_air=False)
    # 4 sturdy legs extending down (y=0..4)
    for x in (1, 11):
        for z in (1, 11):
            c.fill(x, 0, z, x, 4, z, "minecraft:deepslate_bricks")
    # Main deck (y=4)
    c.fill(0, 4, 0, 12, 4, 12, "minecraft:gray_concrete")
    c.fill(1, 4, 1, 11, 4, 11, "minecraft:polished_andesite")
    # Safety railings on perimeter
    for i in range(0, 13):
        c.set(i, 5, 0, "minecraft:iron_bars")
        c.set(i, 5, 12, "minecraft:iron_bars")
        c.set(0, 5, i, "minecraft:iron_bars")
        c.set(12, 5, i, "minecraft:iron_bars")
    c.clear(6, 5, 12)
    c.fill(6, 0, 11, 6, 3, 11, "minecraft:deepslate_bricks")
    c.fill(6, 0, 12, 6, 4, 12, "minecraft:ladder", {"facing": "south"})
    # Control cabin (x=1..6, z=1..6, y=5..8)
    c.hollow_box(1, 5, 1, 6, 8, 6, "minecraft:white_concrete", "minecraft:air")
    c.fill(2, 5, 2, 5, 5, 5, "minecraft:air")
    c.place_door(4, 5, 6, "minecraft:oak_door", facing="north")
    c.fill(2, 6, 6, 3, 6, 6, "minecraft:glass")
    c.fill(6, 6, 2, 6, 6, 5, "minecraft:glass")
    c.set(2, 5, 2, "minecraft:crafting_table")
    c.place_bed(2, 5, 4, color="blue", facing="north")
    c.place_loot_chest(5, 5, 2, "ascension:chests/structure_ocean_platform", facing="south")
    c.place_lantern(4, 7, 3, hanging=True)
    # Beacon mast (x=10, z=2, y=5..10)
    c.fill(10, 5, 2, 10, 9, 2, "minecraft:iron_bars")
    c.set(10, 10, 2, "minecraft:sea_lantern")
    # Cargo crates on deck
    c.set(9, 5, 8, "minecraft:barrel", {"facing": "up", "open": "false"})
    c.set(10, 5, 8, "create:industrial_iron_block")
    # Offshore crane with counterweight and suspended cargo.
    c.fill(8, 5, 7, 8, 9, 7, "minecraft:yellow_concrete")
    c.fill(8, 9, 5, 8, 9, 11, "minecraft:yellow_concrete")
    c.fill(8, 8, 5, 8, 9, 5, "minecraft:polished_blackstone")
    c.fill(8, 7, 11, 8, 8, 11, "minecraft:chain")
    c.set(8, 6, 11, "minecraft:barrel")
    c.fill(1, 8, 6, 6, 8, 6, "minecraft:orange_concrete")
    c.fill(2, 9, 2, 5, 9, 4, "minecraft:blue_stained_glass")
    for x in (5, 7):
        c.fill(x, 4, 7, x, 4, 12, "minecraft:yellow_concrete")
    return c


def build_genesis_digsite_lab() -> StructureCanvas:
    """15x7x13 — Sítio de Escavação & Laboratório Genesis: trincheira com ossos/âmbar + tenda científica."""
    c = StructureCanvas(15, 7, 13, fill_air=True)
    # Ground base (y=0..1)
    c.fill(0, 0, 0, 14, 1, 12, "minecraft:sand")
    # Excavation pit on west half (x=1..6, z=2..10)
    c.fill(2, 1, 3, 6, 1, 9, "minecraft:air")
    c.fill(2, 0, 3, 6, 0, 9, "minecraft:gravel")
    # Exposed fossil skeleton ribcage + amber ore!
    for z in (4, 6, 8):
        c.set(4, 1, z, "minecraft:bone_block", {"axis": "z"})
        c.set(3, 1, z, "minecraft:bone_block", {"axis": "x"})
        c.set(5, 1, z, "minecraft:bone_block", {"axis": "x"})
    c.set(2, 0, 5, "jurassicreborn:amber_ore")
    c.set(6, 0, 7, "jurassicreborn:amber_ore")
    # Perimeter fence around dig pit
    for z in range(2, 11):
        c.set(1, 2, z, "minecraft:oak_fence")
    for x in range(1, 8):
        c.set(x, 2, 2, "minecraft:oak_fence")
        c.set(x, 2, 10, "minecraft:oak_fence")
    # Field research tent on east half (x=8..13, z=2..10, y=2..6)
    c.fill(8, 1, 2, 13, 1, 10, "minecraft:spruce_planks")
    c.hollow_box(8, 2, 2, 13, 5, 10, "minecraft:white_wool", "minecraft:air")
    c.fill(9, 2, 3, 12, 2, 9, "minecraft:air")
    for x in (8, 13):
        for z in (2, 6, 10):
            c.fill(x, 2, z, x, 5, z, "minecraft:stripped_spruce_log")
    c.fill(9, 6, 3, 12, 6, 9, "minecraft:light_gray_wool")
    # Tent open entrance facing pit
    c.fill(8, 2, 5, 8, 3, 7, "minecraft:air")
    # Lab furnishings & loot
    c.set(12, 2, 3, "minecraft:crafting_table")
    c.set(12, 2, 4, "minecraft:bookshelf")
    c.set(12, 2, 8, "minecraft:barrel", {"facing": "up", "open": "false"})
    c.place_loot_chest(12, 2, 6, "ascension:chests/structure_genesis_lab", facing="west")
    c.place_lantern(10, 4, 4, hanging=True)
    c.place_lantern(10, 4, 8, hanging=True)
    # Canvas awning over the excavation, fossil spine and raised ribs.
    for z in (3, 9):
        c.fill(6, 1, z, 6, 4, z, "minecraft:spruce_fence")
    for z in range(3, 10):
        c.fill(6, 5, z, 8, 5, z, "minecraft:orange_wool" if z % 2 else "minecraft:white_wool")
        c.set(4, 1, z, "minecraft:bone_block", {"axis": "z"})
    for z in (4, 6, 8):
        for x in (3, 5):
            c.set(x, 2, z, "minecraft:bone_block")
    c.fill(9, 3, 10, 12, 4, 10, "minecraft:glass")
    c.fill(10, 6, 2, 11, 6, 10, "minecraft:orange_wool")
    c.set(4, 2, 10, "minecraft:oak_fence_gate")
    return c


def dig_lab(c, x, trim, loot):
    """Field lab with a clerestory, service benches and a weathered entrance."""
    c.fill(x, 6, 3, x + 18, 6, 16, "minecraft:stone_bricks")
    c.hollow_box(x, 7, 3, x + 18, 12, 16, "minecraft:smooth_quartz", "minecraft:air")
    c.fill(x + 1, 7, 4, x + 17, 7, 15, "minecraft:air")
    for z in (3, 16):
        c.fill(x, 11, z, x + 18, 11, z, trim)
        for dx in (1, 5, 11, 15):
            c.fill(x + dx, 8, z, x + dx + 2, 10, z, "minecraft:light_blue_stained_glass")
        for dx in (0, 4, 14, 18):
            c.fill(x + dx, 7, z, x + dx, 12, z, "minecraft:polished_deepslate")
    for wall in (x, x + 18):
        c.fill(wall, 8, 6, wall, 10, 13, "minecraft:glass")
    c.fill(x + 8, 7, 16, x + 10, 10, 16, "minecraft:air")
    c.fill(x + 6, 11, 17, x + 12, 11, 18, trim)
    c.fill(x + 2, 9, 16, x + 3, 10, 16, "minecraft:air")
    c.fill(x + 4, 12, 6, x + 14, 12, 13, "minecraft:glass")
    for dx in (4, 9, 14):
        c.fill(x + dx, 12, 4, x + dx, 12, 15, trim)
        c.place_lantern(x + dx, 11, 9, hanging=True)
    c.fill(x + 5, 12, 10, x + 7, 12, 12, "minecraft:air")
    c.fill(x + 1, 7, 4, x + 5, 9, 4, "minecraft:bookshelf")
    c.fill(x + 13, 7, 4, x + 17, 7, 4, "minecraft:barrel")
    c.set(x + 15, 8, 4, "minecraft:cobweb")
    for dx in (3, 12):
        c.fill(x + dx, 7, 8, x + dx + 3, 7, 10, "minecraft:polished_andesite")
        c.set(x + dx, 8, 8, "minecraft:lectern", {"facing": "south"})
        c.set(x + dx + 2, 8, 9, "minecraft:bone_block", {"axis": "x"})
        c.set(x + dx + 2, 9, 9, "minecraft:glass")
    c.place_loot_chest(x + 16, 7, 13, "ascension:chests/" + loot, facing="west")


def dig_tent(c, x, color, loot):
    c.fill(x, 6, 3, x + 10, 6, 13, "minecraft:spruce_planks")
    for dx in range(11):
        height = 9 + min(dx, 10 - dx)
        c.fill(x + dx, 7, 3, x + dx, height, 3, "minecraft:white_wool")
        c.fill(x + dx, height, 2, x + dx, height, 14, color)
        for z in (4, 12):
            c.set(x + dx, height, z, "minecraft:white_wool")
    for dx in (0, 10):
        c.fill(x + dx, 7, 4, x + dx, 8, 13, color)
        c.fill(x + dx, 7, 13, x + dx, 9, 13, "minecraft:stripped_spruce_log")
    c.fill(x + 5, 7, 5, x + 5, 13, 5, "minecraft:stripped_spruce_log")
    c.place_lantern(x + 5, 13, 11, hanging=True)
    c.place_bed(x + 2, 7, 8, color="orange", facing="north")
    c.place_bed(x + 8, 7, 8, color="orange", facing="north")
    c.set(x + 8, 7, 11, "minecraft:barrel")
    c.set(x + 2, 8, 4, "minecraft:cobweb")
    c.place_loot_chest(x + 2, 7, 11, "ascension:chests/" + loot, facing="south")


def dig_trench(c, left, right, back, front, rng):
    """Five stepped strata and a timber ramp up the southern face."""
    for depth in range(5):
        a, b = left + depth, right - depth
        z, end = back + depth, front - depth
        y = 5 - depth
        c.fill(a, y + 1, z, b, y + 1, end, "minecraft:air")
        for x in range(a, b + 1):
            for row in range(z, end + 1):
                if depth == 4 or x in (a, b) or row in (z, end):
                    rock = rng.choice(("sandstone", "terracotta", "smooth_sandstone", "packed_mud"))
                    c.set(x, y, row, "minecraft:" + rock)
    center = (left + right) // 2
    for step in range(5):
        c.fill(center - 1, 2 + step, front - 4 + step, center + 1, 2 + step,
               front - 4 + step, "minecraft:spruce_stairs", {"facing": "south"})
    for x in range(left, right + 1, 6):
        for z in (back - 1, front + 1):
            if abs(x - center) > 2:
                c.set(x, 7, z, "minecraft:dark_oak_fence")
                c.place_lantern(x, 8, z, hanging=False)


def dinosaur_fossils(c):
    """Exposed Brachiosaurus and Triceratops skeletons in the two quarries."""
    bone = "minecraft:bone_block"
    # Curved tail, pelvis, barrel chest, rising neck and small skull.
    previous_y, previous_z = 2, 44
    for x in range(10, 45):
        z = 39 + max(0, 20 - x) // 2 - max(0, x - 33) // 3
        y = 2 + min(2, (x - 10) // 5) + max(0, x - 32) // 3
        c.set(x, y, z, bone, {"axis": "x"})
        if z != previous_z:
            c.set(x, previous_y, previous_z, bone, {"axis": "z"})
        if y != previous_y:
            c.set(x, previous_y, z, bone)
        previous_y, previous_z = y, z
    for x in range(21, 33, 2):
        span = 4 if 23 <= x <= 29 else 3
        c.fill(x, 4, 39 - span + 1, x, 4, 39 + span - 1, bone, {"axis": "z"})
        for sign in (-1, 1):
            c.fill(x, 2, 39 + sign * span, x, 3, 39 + sign * span, bone)
            c.set(x, 3, 39 + sign * (span - 1), bone)
    for sign in (-1, 1):
        for hip, direction in ((20, -1), (32, 1)):
            c.fill(hip, 4, 39, hip, 4, 39 + sign * 4, bone, {"axis": "z"})
            c.fill(hip, 2, 39 + sign * 4, hip, 3, 39 + sign * 4, bone)
            c.fill(hip, 2, 39 + sign * 4, hip + direction * 2, 2, 39 + sign * 4, bone, {"axis": "x"})
            c.fill(hip + direction * 2, 2, 39 + sign * 4, hip + direction * 2, 2, 39 + sign * 6, bone, {"axis": "z"})
            c.set(hip + direction * 3, 2, 39 + sign * 6, bone)
            c.fill(hip + direction * 3, 2, 39 + sign * 7, hip + direction * 4, 2, 39 + sign * 7, bone)
    c.fill(43, 8, 34, 45, 9, 36, bone)
    c.fill(44, 8, 34, 44, 8, 36, "minecraft:air")
    c.fill(45, 7, 35, 47, 7, 35, bone, {"axis": "x"})
    c.fill(45, 9, 35, 47, 9, 35, bone, {"axis": "x"})
    for x, z in ((37, 38), (43, 35)):
        c.fill(x, 2, z, x, 3 + (x - 32) // 3, z, "minecraft:dark_oak_fence")
    # The second specimen has a broad neck frill and three projecting horns.
    c.fill(62, 2, 42, 68, 2, 42, bone, {"axis": "x"})
    c.fill(67, 3, 42, 76, 3, 42, bone, {"axis": "x"})
    for x in (68, 70, 72):
        c.fill(x, 3, 40, x, 3, 44, bone, {"axis": "z"})
        for z in (39, 45):
            c.fill(x, 2, z, x, 3, z, bone)
    c.fill(74, 2, 39, 74, 5, 45, bone, {"axis": "z"})
    c.fill(74, 4, 41, 74, 4, 43, "minecraft:air")
    c.fill(75, 2, 41, 77, 4, 43, bone)
    c.fill(76, 3, 41, 76, 3, 43, "minecraft:air")
    for z in (41, 43):
        c.fill(76, 5, z, 78, 5, z, bone, {"axis": "x"})
        c.set(78, 6, z, bone)
        c.set(79, 6, z, "minecraft:calcite")
    c.set(78, 3, 42, bone)
    c.set(78, 4, 42, "minecraft:calcite")


def build_paleo_complex() -> StructureCanvas:
    from random import Random

    rng = Random(160301)
    c = StructureCanvas(89, 21, 65, fill_air=True)
    for y, rock in enumerate(("stone", "sandstone", "terracotta", "sandstone",
                              "orange_terracotta", "terracotta", "coarse_dirt")):
        c.fill(0, y, 0, 88, y, 64, "minecraft:" + rock)
    for _ in range(1100):
        c.set(rng.randrange(89), 6, rng.randrange(65),
              rng.choice(("minecraft:gravel", "minecraft:packed_mud", "minecraft:red_sand")))
    for z in (19, 57):
        c.fill(2, 6, z, 86, 6, z + 2, "minecraft:packed_mud")
    c.fill(53, 6, 15, 55, 6, 63, "minecraft:packed_mud")
    dig_trench(c, 4, 50, 25, 54, rng)
    dig_trench(c, 58, 84, 31, 54, rng)
    dinosaur_fossils(c)
    c.place_loot_chest(13, 2, 32, "ascension:chests/dig_neck", facing="south")
    c.place_loot_chest(65, 2, 48, "ascension:chests/dig_horn", facing="north")
    dig_lab(c, 3, "minecraft:orange_concrete", "dig_prep")
    dig_lab(c, 26, "minecraft:cyan_concrete", "dig_records")
    c.fill(37, 7, 11, 40, 7, 11, "minecraft:cartography_table")
    c.fill(10, 7, 4, 13, 7, 4, "minecraft:barrel")
    for x, color, loot in ((48, "yellow", "dig_camp"), (61, "green", "dig_food"), (74, "red", "dig_medic")):
        dig_tent(c, x, "minecraft:" + color + "_wool", loot)
    c.fill(75, 10, 7, 77, 12, 9, "minecraft:air")
    # Original amber trench and field station with their original special loot.
    for (x, y, z), block in build_genesis_digsite_lab().blocks.items():
        c.blocks[x + 69, y + 5, z + 16] = block
    # Tracked excavator with raised cab, jointed boom and bucket.
    for x in (58, 64):
        c.fill(x, 7, 17, x + 1, 8, 26, "minecraft:polished_blackstone")
        for z in range(18, 27, 2):
            c.set(x if x == 58 else x + 1, 7, z, "minecraft:polished_andesite")
    c.fill(58, 9, 17, 65, 9, 25, "minecraft:yellow_concrete")
    c.fill(58, 10, 17, 65, 11, 20, "minecraft:yellow_concrete")
    c.hollow_box(58, 10, 21, 61, 14, 25, "minecraft:black_stained_glass", "minecraft:air")
    c.fill(59, 10, 22, 60, 10, 24, "minecraft:air")
    c.fill(58, 10, 22, 58, 12, 23, "minecraft:air")
    c.fill(58, 14, 21, 61, 14, 25, "minecraft:yellow_concrete")
    c.fill(57, 7, 22, 57, 9, 22, "minecraft:ladder", {"facing": "west"})
    c.place_loot_chest(60, 10, 24, "ascension:chests/dig_driver", facing="north")
    for step in range(7):
        c.fill(63, 10 + step, 23 + step, 64, 12 + step, 23 + step, "minecraft:yellow_concrete")
        c.fill(63, 15 - step, 30 + step, 64, 17 - step, 30 + step, "minecraft:yellow_concrete")
    c.fill(62, 16, 29, 65, 17, 29, "minecraft:polished_deepslate")
    c.fill(63, 5, 36, 64, 9, 36, "minecraft:polished_deepslate")
    c.fill(62, 4, 35, 65, 5, 37, "minecraft:polished_blackstone")
    # Gantry over the western quarry, lifting a plaster jacket.
    for z in (23, 55):
        for x in (10, 15):
            c.fill(x, 7, z, x, 17, z, "minecraft:polished_deepslate")
            c.fill(x, 9, z, x, 10, z, "minecraft:yellow_concrete")
        c.fill(10, 17, z, 15, 17, z, "minecraft:yellow_concrete")
    for x in (10, 15):
        c.fill(x, 18, 23, x, 18, 55, "minecraft:yellow_concrete")
    c.fill(10, 19, 35, 15, 19, 37, "minecraft:polished_deepslate")
    for x in (11, 14):
        c.fill(x, 10, 36, x, 18, 36, "minecraft:chain")
    c.fill(11, 8, 35, 14, 9, 37, "minecraft:white_terracotta")
    c.fill(11, 8, 36, 14, 8, 36, "minecraft:dark_oak_planks")
    c.place_loot_chest(14, 7, 56, "ascension:chests/dig_hoist", facing="south")
    # Sorting conveyor and abandoned packing line.
    for x in range(32, 49):
        c.set(x, 8, 60, "minecraft:polished_blackstone")
        if x % 4 == 0:
            c.set(x, 7, 60, "create:andesite_casing")
        for z in (59, 61):
            c.set(x, 8, z, "minecraft:spruce_slab")
    for x in (33, 39, 45):
        c.set(x, 9, 60, "minecraft:bone_block")
    c.fill(49, 7, 59, 50, 8, 61, "minecraft:barrel")
    c.place_loot_chest(51, 7, 61, "ascension:chests/dig_packing", facing="east")
    for x, z in ((3, 18), (25, 7), (46, 15), (67, 25), (85, 46), (8, 60)):
        c.fill(x, 6, z, x + 1, 6, z + 2, "minecraft:moss_block")
        c.set(x, 7, z, "minecraft:azalea")
        c.set(x + 1, 7, z, "minecraft:cracked_stone_bricks")
    return c


DIG_SUPPLIES = {
    "dig_neck": ["jurassicreborn:bones/brachiosaurus_neck_vertebrae", "minecraft:bone", "minecraft:calcite"],
    "dig_horn": ["jurassicreborn:bones/triceratops_horn", "minecraft:bone", "minecraft:flint"],
    "dig_prep": ["jurassicreborn:plaster_and_bandage", "minecraft:glass_bottle", "minecraft:brush", "minecraft:clay_ball"],
    "dig_records": ["minecraft:book", "minecraft:paper", "minecraft:map", "minecraft:ink_sac"],
    "dig_camp": ["minecraft:leather", "minecraft:string", "minecraft:torch", "minecraft:stick"],
    "dig_food": ["minecraft:bread", "minecraft:apple", "minecraft:carrot", "minecraft:baked_potato"],
    "dig_medic": ["minecraft:honey_bottle", "minecraft:paper", "minecraft:white_wool", "minecraft:glass_bottle"],
    "dig_driver": ["minecraft:lever", "minecraft:redstone", "minecraft:coal", "minecraft:copper_ingot"],
    "dig_hoist": ["minecraft:chain", "minecraft:iron_nugget", "create:andesite_alloy", "minecraft:lead"],
    "dig_packing": ["minecraft:paper", "minecraft:string", "jurassicreborn:plaster_and_bandage", "minecraft:bone"],
}


def build_genesis_research_paddock() -> StructureCanvas:
    """15x8x15 — Recinto de Pesquisa Genesis: cercado reforçado, vidros panorâmicos e torre de observação."""
    c = StructureCanvas(15, 8, 15, fill_air=True)
    # Natural paddock ground
    c.fill(0, 0, 0, 14, 0, 14, "minecraft:dirt")
    c.fill(1, 0, 1, 13, 0, 13, "minecraft:grass_block", {"snowy": "false"})
    # Perimeter reinforced security wall (x/z = 1 or 13, y=1..4)
    for i in range(1, 14):
        for x, z in ((i, 1), (i, 13), (1, i), (13, i)):
            c.set(x, 1, z, "minecraft:stone_bricks")
            c.set(x, 2, z, "minecraft:iron_bars")
            c.set(x, 3, z, "minecraft:iron_bars")
            c.set(x, 4, z, "minecraft:smooth_stone_slab", {"type": "bottom", "waterlogged": "false"})
    # Concrete corner towers
    for x in (1, 13):
        for z in (1, 13):
            c.fill(x, 1, z, x, 5, z, "minecraft:gray_concrete")
            c.place_lantern(x, 6, z, hanging=False)
    # Observation deck on south edge (x=5..9, z=11..14, y=4..7)
    c.fill(5, 4, 11, 9, 4, 14, "minecraft:polished_andesite")
    c.hollow_box(5, 5, 11, 9, 7, 14, "minecraft:smooth_quartz", "minecraft:air")
    c.fill(6, 5, 12, 8, 5, 13, "minecraft:air")
    c.fill(6, 5, 11, 8, 6, 11, "minecraft:glass")
    c.place_loot_chest(6, 5, 13, "ascension:chests/structure_genesis_paddock", facing="north")
    c.set(8, 5, 13, "minecraft:barrel", {"facing": "up", "open": "false"})
    # A dry habitat with shade, feeding trough and sheltered lookout.
    for x in (3, 6):
        c.fill(x, 1, 4, x, 3, 4, "minecraft:stripped_jungle_log")
    c.fill(2, 4, 2, 7, 4, 6, "minecraft:jungle_leaves", {"persistent": "true"})
    c.fill(3, 5, 3, 6, 5, 5, "minecraft:azalea_leaves", {"persistent": "true"})
    c.fill(9, 1, 4, 11, 1, 4, "minecraft:hay_block")
    c.fill(8, 1, 7, 11, 1, 9, "minecraft:smooth_stone")
    c.fill(9, 1, 8, 10, 1, 8, "minecraft:water")
    c.fill(2, 1, 7, 2, 3, 7, "minecraft:air")
    c.fill(1, 1, 7, 1, 3, 7, "minecraft:air")
    c.set(1, 1, 7, "minecraft:spruce_fence_gate", {"facing": "east"})
    c.fill(7, 1, 13, 7, 4, 13, "minecraft:stone_bricks")
    c.fill(7, 1, 14, 7, 4, 14, "minecraft:ladder", {"facing": "south"})
    c.fill(7, 5, 14, 7, 6, 14, "minecraft:air")
    c.fill(5, 7, 11, 9, 7, 14, "minecraft:dark_prismarine")
    c.set(5, 6, 12, "minecraft:sea_lantern")
    return c


def park_fence(c, left, back, color, breach):
    """31 × 31 habitat with a broken section facing the central paths."""
    for i in range(31):
        for edge in (0, 30):
            for x, z, axis in ((left + i, back + edge, "x"), (left + edge, back + i, "z")):
                if i % 6 == 0:
                    c.fill(x, 4, z, x, 10, z, "jurassicreborn:reinforced_bricks")
                    c.set(x, 9, z, color)
                    c.set(x, 11, z, "minecraft:sea_lantern")
                else:
                    c.set(x, 4, z, "minecraft:cracked_stone_bricks")
                    connections = ("east", "west") if axis == "x" else ("north", "south")
                    c.fill(x, 5, z, x, 8, z, "minecraft:iron_bars", dict.fromkeys(connections, "true"))
                    c.set(x, 9, z, "minecraft:polished_deepslate")
    # Gaps in both the service wall and the viewing frontage.
    edge_x = left + (30 if left < 40 else 0)
    edge_z = back + (30 if back < 40 else 0)
    c.fill(edge_x, 4, back + 13, edge_x, 9, back + 17, "minecraft:air")
    c.fill(left + breach, 4, edge_z, left + breach + 4, 11, edge_z, "minecraft:air")
    for i in range(4):
        z = edge_z + (i if back < 40 else -i)
        c.set(left + breach + i, 4, z, "minecraft:cracked_stone_bricks")
        if i < 2:
            c.set(left + breach + i, 5, z, "minecraft:iron_bars")
    for i in range(13, 18):
        c.set(edge_x, 3, back + i, color)
    for dx in (1, 25):
        c.fill(left + dx, 5, edge_z, left + dx + 4, 7, edge_z, "minecraft:light_blue_stained_glass")


def park_tree(c, x, z, height):
    c.fill(x, 4, z, x, height + 3, z, "jurassicreborn:araucaria_log")
    for level, radius in ((height + 2, 3), (height + 3, 2), (height + 4, 1)):
        for dx in range(-radius, radius + 1):
            for dz in range(-radius, radius + 1):
                if abs(dx) + abs(dz) <= radius + 1 and (dx or dz or radius == 1):
                    c.set(x + dx, level, z + dz, "minecraft:jungle_leaves", {"persistent": "true"})


def park_tower(c, x, color, loot):
    """Elevated lookout with a glazed cabin on the park's east-west skywalk."""
    for a in (x - 3, x + 3):
        for z in (37, 43):
            c.fill(a, 4, z, a, 18, z, "jurassicreborn:reinforced_stone")
            c.fill(a, 9, z, a, 10, z, color)
    c.fill(x - 3, 14, 37, x + 3, 14, 43, "jurassicreborn:araucaria_planks")
    for z in (37, 43):
        c.fill(x - 2, 15, z, x + 2, 18, z, "minecraft:cyan_stained_glass")
    for a in (x - 3, x + 3):
        for z in (38, 42):
            c.fill(a, 15, z, a, 18, z, "minecraft:cyan_stained_glass")
    c.fill(x, 4, 42, x, 14, 42, "minecraft:polished_deepslate")
    c.fill(x, 4, 43, x, 14, 43, "minecraft:ladder", {"facing": "south"})
    c.fill(x, 15, 43, x, 17, 43, "minecraft:air")
    c.fill(x - 4, 19, 36, x + 4, 19, 44, color)
    c.fill(x - 3, 20, 37, x + 3, 20, 43, "minecraft:deepslate_tile_slab")
    c.place_lantern(x, 18, 40, hanging=True)
    c.set(x + 1, 15, 38, "minecraft:cartography_table")
    c.set(x + 1, 16, 38, "minecraft:lever", {"face": "floor"})
    c.place_loot_chest(x - 2, 15, 38, "ascension:chests/" + loot, facing="south")


def park_lab(c, back, clinical):
    """Visitor-facing treatment room or a botanical research laboratory."""
    accent = "minecraft:red_terracotta" if clinical else "minecraft:cyan_concrete"
    c.fill(40, 3, back, 56, 3, back + 14, "jurassicreborn:reinforced_stone")
    c.hollow_box(40, 4, back, 56, 10, back + 14, "minecraft:white_concrete", "minecraft:air")
    c.fill(41, 4, back + 1, 55, 4, back + 13, "minecraft:air")
    for x in (40, 56):
        c.fill(x, 5, back + 2, x, 7, back + 12, "minecraft:light_blue_stained_glass")
        c.fill(x, 4, back + 6, x, 7, back + 8, "minecraft:air")
        c.fill(x, 9, back, x, 9, back + 14, accent)
    for z in (back, back + 14):
        c.fill(40, 9, z, 56, 9, z, accent)
        for x in (42, 50):
            c.fill(x, 5, z, x + 4, 7, z, "minecraft:light_blue_stained_glass")
        c.fill(47, 4, z, 49, 7, z, "minecraft:air")
    c.fill(42, 6, back + 14, 43, 7, back + 14, "minecraft:air")
    c.fill(43, 10, back + 3, 53, 10, back + 11, "minecraft:glass")
    for x in (43, 48, 53):
        c.fill(x, 10, back + 1, x, 10, back + 13, "minecraft:polished_deepslate")
        c.place_lantern(x, 9, back + 7, hanging=True)
    c.fill(44, 10, back + 4, 46, 10, back + 6, "minecraft:air")
    c.fill(41, 4, back + 1, 45, 5, back + 1, "minecraft:bookshelf")
    c.fill(51, 4, back + 1, 55, 4, back + 1, "minecraft:barrel")
    for x in (43, 51):
        for dz in (4, 10):
            c.fill(x, 4, back + dz, x + 2, 4, back + dz + 1, "minecraft:smooth_quartz")
            if clinical:
                c.set(x, 5, back + dz, "minecraft:bone_block", {"axis": "x"})
                c.set(x + 2, 5, back + dz, "minecraft:light_gray_carpet")
                c.set(x + 2, 8, back + dz, "minecraft:sea_lantern")
                c.set(x + 2, 9, back + dz, "minecraft:chain")
            else:
                c.set(x + 1, 5, back + dz, "minecraft:potted_fern")
                c.set(x, 5, back + dz, "jurassicreborn:amber_ore")
                c.set(x, 6, back + dz, "minecraft:glass")
    c.set(42, 6, back + 1, "minecraft:cobweb")
    key = "park_vet" if clinical else "park_botany"
    c.place_loot_chest(54, 4, back + 12, "ascension:chests/" + key, facing="west")


def build_genesis_park() -> StructureCanvas:
    """Four abandoned habitats surrounding quarantine, research and a viewing walk."""
    from random import Random

    rng = Random(160302)
    c = StructureCanvas(97, 22, 81, fill_air=True)
    c.fill(0, 0, 0, 96, 1, 80, "minecraft:stone")
    c.fill(0, 2, 0, 96, 2, 80, "minecraft:dirt")
    c.fill(0, 3, 0, 96, 3, 80, "minecraft:grass_block")
    for x in (35, 58):
        c.fill(x, 3, 2, x + 3, 3, 78, "minecraft:stone_bricks")
    for z in (20, 38, 60, 69):
        c.fill(34, 3, z, 62, 3, z + 2, "minecraft:stone_bricks")
    c.fill(2, 3, 38, 94, 3, 42, "minecraft:stone_bricks")
    c.fill(45, 3, 61, 51, 3, 80, "minecraft:stone_bricks")
    for _ in range(700):
        x, z = rng.randrange(97), rng.randrange(81)
        if c.blocks[x, 3, z][0] == "minecraft:stone_bricks":
            c.set(x, 3, z, rng.choice(("minecraft:cracked_stone_bricks", "minecraft:mossy_stone_bricks")))
    colors = ("minecraft:lime_terracotta", "minecraft:red_terracotta",
              "minecraft:cyan_concrete", "minecraft:orange_terracotta")
    for (x, z, gap), color in zip(((3, 4, 9), (63, 4, 18), (3, 46, 16), (63, 46, 7)), colors):
        park_fence(c, x, z, color, gap)

    # Sauropod browse meadow, high feeders and a trampled waterhole.
    for x, z in ((9, 10), (15, 11), (27, 12), (9, 25), (25, 27)):
        park_tree(c, x, z, 10)
    for x in (12, 25):
        c.fill(x, 4, 18, x, 8, 18, "jurassicreborn:araucaria_log")
        c.fill(x - 2, 8, 17, x + 2, 8, 19, "jurassicreborn:araucaria_planks")
        c.fill(x - 1, 9, 18, x + 1, 9, 18, "minecraft:hay_block")
    for x in range(12, 24):
        for z in range(21, 32):
            d = (x - 18)**2 + (z - 26)**2
            if d < 28:
                c.set(x, 3, z, "minecraft:water" if d < 17 else "minecraft:mud")
    c.place_loot_chest(26, 4, 17, "ascension:chests/park_giants", facing="east")

    # Predator enclosure. A failed safari vehicle and a three-toed trail to the gap.
    for x, z in ((69, 10), (77, 11), (86, 10), (88, 19), (69, 26), (75, 29)):
        park_tree(c, x, z, rng.randint(6, 10))
    for x in (72, 77):
        for z in (17, 21):
            c.fill(x, 4, z, x + 1, 5, z, "minecraft:black_concrete")
    c.fill(71, 5, 18, 79, 5, 20, "minecraft:yellow_concrete")
    c.fill(74, 6, 18, 79, 6, 20, "minecraft:green_terracotta")
    c.fill(74, 7, 18, 74, 8, 20, "minecraft:glass")
    c.fill(74, 9, 17, 78, 9, 21, "minecraft:yellow_concrete")
    for z in (18, 20):
        c.fill(78, 7, z, 78, 8, z, "minecraft:polished_blackstone_wall")
        c.set(71, 5, z, "minecraft:shroomlight")
    c.set(75, 7, 19, "minecraft:cobweb")
    c.place_loot_chest(79, 7, 19, "ascension:chests/park_raptors", facing="east")
    c.set(81, 4, 20, "minecraft:cracked_stone_bricks")
    c.fill(80, 4, 20, 80, 5, 20, "minecraft:mossy_stone_bricks")
    c.fill(79, 4, 21, 79, 5, 21, "minecraft:moss_block")
    for i in range(5):
        x, z = 82 + i % 2 * 2, 14 + 4 * i
        for dx, dz in ((0, 0), (-1, 1), (0, 2), (1, 1)):
            c.set(x + dx, 3, z + dz, "minecraft:packed_mud")

    # Spinosaur wetland with a collapsed wharf and an intact boardwalk.
    for x in range(5, 32):
        for z in range(48, 75):
            d = (x - 17)**2 + (z - 61)**2
            if d < 148:
                c.set(x, 3, z, "minecraft:water" if d < 120 else "minecraft:mud")
                if d < 64:
                    c.set(x, 2, z, "minecraft:water")
                if 45 < d < 105 and rng.random() < .12:
                    c.set(x, 4, z, "minecraft:lily_pad")
    for x, z in ((8, 51), (27, 51), (8, 71), (28, 70)):
        park_tree(c, x, z, 7)
    c.fill(14, 4, 60, 32, 4, 62, "jurassicreborn:ginkgo_planks")
    c.fill(14, 4, 55, 20, 4, 65, "jurassicreborn:ginkgo_planks")
    for x in (14, 20, 26):
        for z in (60, 62):
            c.fill(x, 1, z, x, 4, z, "minecraft:stripped_mangrove_log")
    c.fill(6, 4, 57, 10, 4, 58, "minecraft:dark_oak_planks")
    c.fill(11, 3, 58, 12, 3, 58, "minecraft:dark_oak_log", {"axis": "x"})
    c.place_loot_chest(16, 5, 56, "ascension:chests/park_swamp", facing="south")

    # Stegosaur canyon with sediment ledges and an exposed plated spine.
    for x in range(66, 91):
        for z in range(49, 74):
            rise = max(0, 6 - min(abs(x - 70) + abs(z - 54), abs(x - 86) + abs(z - 68)) // 2)
            c.set(x, 3, z, rng.choice(("minecraft:coarse_dirt", "minecraft:red_sandstone", "minecraft:terracotta")))
            for h in range(rise):
                c.set(x, 4 + h, z, "minecraft:orange_terracotta" if h % 3 else "minecraft:sandstone")
    for x in range(70, 86):
        c.set(x, 4, 61, "minecraft:bone_block", {"axis": "x"})
        if x % 2 == 0 and 74 <= x <= 82:
            c.fill(x, 4, 59, x, 4, 63, "minecraft:bone_block", {"axis": "z"})
            c.fill(x, 5, 61, x, 7 - abs(78 - x) // 2, 61, "minecraft:calcite")
    c.place_loot_chest(76, 4, 66, "ascension:chests/park_canyon", facing="south")

    # Brush has grown through the perimeter and along the old visitor paths.
    for x, z in ((5, 6), (31, 9), (27, 32), (65, 6), (90, 31), (5, 74),
                 (31, 71), (65, 72), (90, 50), (10, 48), (76, 74), (88, 12)):
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                height = rng.randint(2, 5) - abs(dx) - abs(dz)
                for y in range(4, 4 + height):
                    if c.blocks[x + dx, y, z + dz][0] == "minecraft:air":
                        c.set(x + dx, y, z + dz, "minecraft:azalea_leaves", {"persistent": "true"})
    for x, z in ((35, 18), (61, 21), (35, 61), (61, 61)):
        c.fill(x, 4, z, x, 7, z, "jurassicreborn:araucaria_log")
        c.place_lantern(x, 8, z, hanging=False)
    # Original quarantine pen, a pair of specialist labs and the overhead patrol route.
    for (x, y, z), block in build_genesis_research_paddock().blocks.items():
        c.blocks[x + 41, y + 3, z + 23] = block
    park_lab(c, 4, False)
    park_lab(c, 46, True)
    c.fill(18, 14, 39, 78, 14, 41, "jurassicreborn:araucaria_planks")
    for z in (39, 41):
        c.fill(18, 15, z, 78, 15, z, "minecraft:iron_bars", {"east": "true", "west": "true"})
    for x, color, key in zip((18, 36, 60, 78), colors, ("park_west", "park_radio", "park_east", "park_guard")):
        c.fill(x - 3, 15, 39, x + 3, 15, 41, "minecraft:air")
        park_tower(c, x, color, key)
    for x in (18, 78):
        c.fill(x, 15, 37, x + 1, 16, 37, "minecraft:air")
    for x in (15, 81):
        c.fill(x, 15, 39, x, 17, 41, "minecraft:iron_bars")
    # Entry arch with an amber medallion, collapsed turnstile and ranger booths.
    for x in (40, 54):
        c.fill(x, 4, 71, x + 2, 13, 73, "jurassicreborn:reinforced_bricks")
        c.fill(x, 8, 71, x + 2, 9, 73, "minecraft:yellow_terracotta")
        c.fill(x - 2, 4, 65, x + 4, 7, 68, "jurassicreborn:ginkgo_planks")
        c.fill(x - 1, 5, 65, x + 3, 6, 68, "minecraft:air")
        c.fill(x - 2, 8, 64, x + 4, 8, 69, "minecraft:weathered_cut_copper")
    for i in range(4):
        for x in (42 + i * 2, 53 - i * 2):
            c.fill(x, 12 + i, 71, x + 2, 13 + i, 73, "minecraft:dark_prismarine")
    c.fill(47, 13, 73, 49, 15, 73, "minecraft:orange_stained_glass")
    c.set(48, 14, 73, "minecraft:shroomlight")
    c.fill(43, 4, 72, 45, 4, 72, "minecraft:iron_bars", {"east": "true", "west": "true"})
    c.fill(52, 4, 69, 55, 4, 69, "minecraft:moss_block")
    c.place_loot_chest(41, 5, 67, "ascension:chests/park_entry", facing="south")
    return c


PARK_SUPPLIES = {
    "park_giants": ["jurassicreborn:bones/apatosaurus_tail_vertebrae", "minecraft:wheat", "minecraft:carrot"],
    "park_raptors": ["jurassicreborn:bones/velociraptor_claw", "minecraft:leather", "minecraft:bone"],
    "park_swamp": ["jurassicreborn:bones/spinosaurus_tooth", "minecraft:cod", "minecraft:prismarine_shard"],
    "park_canyon": ["jurassicreborn:bones/stegosaurus_tooth", "minecraft:bone", "minecraft:calcite"],
    "park_botany": ["jurassicreborn:plant_fossil", "minecraft:glass_bottle", "minecraft:paper", "minecraft:fern"],
    "park_vet": ["jurassicreborn:empty_syringe", "jurassicreborn:plaster_and_bandage", "minecraft:white_wool"],
    "park_west": ["minecraft:spyglass", "minecraft:map", "minecraft:torch", "minecraft:bread"],
    "park_radio": ["minecraft:redstone", "minecraft:repeater", "minecraft:compass", "minecraft:paper"],
    "park_east": ["minecraft:iron_nugget", "minecraft:chain", "minecraft:lever", "minecraft:copper_ingot"],
    "park_guard": ["jurassicreborn:dart_tranquilizer", "minecraft:torch", "minecraft:arrow", "minecraft:string"],
    "park_entry": ["jurassicreborn:field_guide", "minecraft:map", "minecraft:book", "minecraft:paper"],
}


def build_lunar_crashed_probe() -> StructureCanvas:
    """11x6x11 — Sonda Lunar Caída (ad_astra:moon): cratera de pedra lunar, fuselagem metálica, painéis solares e baú."""
    c = StructureCanvas(11, 6, 11, fill_air=True)
    # Crater rim & floor using real Ad Astra Moon blocks
    c.fill(1, 0, 1, 9, 0, 9, "ad_astra:moon_stone")
    c.fill(2, 0, 2, 8, 0, 8, "ad_astra:moon_cobblestone")
    for x, z in ((1, 3), (1, 7), (9, 3), (9, 7), (3, 1), (7, 1), (3, 9), (7, 9)):
        c.set(x, 1, z, "ad_astra:moon_cobblestone")
    # Crashed probe chassis (center x=4..6, z=4..6, y=1..3)
    c.fill(4, 1, 4, 6, 2, 6, "ad_astra:steel_block")
    c.set(5, 2, 5, "minecraft:copper_block")
    c.set(5, 3, 5, "minecraft:iron_block")
    # Antenna mast + beacon
    c.set(5, 4, 5, "minecraft:iron_bars")
    c.set(5, 5, 5, "minecraft:lightning_rod", {"facing": "up", "powered": "false", "waterlogged": "false"})
    # Broken solar panel wings
    c.fill(1, 2, 5, 3, 2, 5, "minecraft:light_blue_stained_glass")
    c.fill(7, 1, 5, 9, 1, 5, "minecraft:light_blue_stained_glass")
    # Telemetry loot chest + emergency light
    c.place_loot_chest(5, 1, 7, "ascension:chests/structure_lunar_probe", facing="south")
    c.set(4, 1, 7, "minecraft:glowstone")
    # Asymmetric arrays, broken struts and a scorched impact trail.
    for x in (1, 2, 3, 7, 8, 9):
        y = 2 if x < 4 else 1
        for z in (4, 6):
            if (x, z) not in ((9, 4), (8, 6)):
                c.set(x, y, z, "minecraft:blue_stained_glass")
        c.set(x, y, 5, "minecraft:polished_deepslate")
    for x, z in ((2, 7), (3, 8), (7, 3), (8, 2), (6, 4), (9, 2)):
        c.set(x, 0, z, "minecraft:blackstone")
        c.set(x, 1, z, "minecraft:polished_blackstone_slab")
    c.fill(4, 3, 4, 6, 3, 4, "minecraft:orange_concrete")
    c.set(5, 3, 6, "minecraft:light_blue_stained_glass")
    return c


def lunar_crater(c, rng):
    """Asymmetric excavation and a low ejecta rim, blending into local Y=7."""
    from math import sin, cos

    for x in range(c.sx):
        for z in range(c.sz):
            dx = (x - 48) / 44
            dz = (z - 34) / 32
            radius = (dx * dx + dz * dz) ** .5
            radius += .025 * sin(x * .53) + .022 * cos(z * .72)
            height = 3 + max(0, min(4, round(14 * (radius - .55))))
            if .85 < radius < 1.03:
                height += round((1 - abs(radius - .94) / .09) * rng.uniform(1, 3))
            if x < 39 and abs(z - 31) <= 5:
                height = min(height, 3 + (39 - x) // 8)
            if 12 <= x <= 34 and 19 <= z <= 43:
                height = min(height, 6)
            if 37 <= x <= 76 and 25 <= z <= 43:
                height = min(height, 4)
            if 56 <= x <= 66 and 49 <= z <= 59:
                height = 5
            c.fill(x, 0, z, x, height - 1, z, "ad_astra:moon_stone")
            top = "ad_astra:moon_cobblestone" if rng.random() < .32 else "ad_astra:moon_stone"
            if (x < 39 and abs(z - 31) <= 4) or (radius < .62 and rng.random() < .17):
                top = rng.choice(("minecraft:blackstone", "ad_astra:moon_deepslate"))
            c.set(x, height, z, top)
            if .78 < radius < 1.02 and rng.random() < .055:
                c.set(x, height + 1, z, "ad_astra:moon_cobblestone")
    # Torn hull plates, exposed frames and detached thermal shielding.
    for _ in range(75):
        x, z = rng.randrange(4, 89), rng.choice((rng.randrange(4, 19), rng.randrange(46, 65)))
        if 55 <= x <= 67 and 48 <= z <= 60:
            continue
        y = next(h for h in range(1, 13) if c.blocks[x, h, z][0] == "minecraft:air")
        c.set(x, y, z, rng.choice(("minecraft:gray_concrete", "minecraft:orange_concrete",
                                   "minecraft:polished_blackstone_slab", "minecraft:iron_bars")))
    for x, z in ((9, 13), (72, 52), (81, 23), (23, 51)):
        c.fill(x, 7, z, x + 5, 7, z + 2, "minecraft:blue_stained_glass")
        c.fill(x, 7, z + 1, x + 5, 7, z + 1, "minecraft:polished_deepslate")
        c.set(x + 4, 7, z, "minecraft:air")
        c.fill(x + 1, 3, z + 1, x + 1, 6, z + 1, "minecraft:blackstone")


def lunar_engine(c, x, y, z, intact):
    """Flared exhaust bell with a recessed core and segmented turbine housing."""
    for i in range(12):
        radius = (4, 4, 3, 3, 2, 2, 3, 3, 3, 3, 3, 3)[i]
        for dy in range(-radius, radius + 1):
            for dz in range(-radius, radius + 1):
                distance = (dy * dy + dz * dz) ** .5
                if distance > radius + .25:
                    continue
                if i < 5 and distance < radius - .8:
                    material = "minecraft:air"
                elif i == 5 and distance < 1.6:
                    material = "minecraft:sea_lantern" if intact else "minecraft:magma_block"
                elif i in (0, 3, 6, 10):
                    material = "minecraft:polished_deepslate"
                elif i == 8:
                    material = "minecraft:orange_concrete"
                else:
                    material = "minecraft:gray_concrete"
                c.set(x + i, y + dy, z + dz, material)
    if not intact:
        c.fill(x, y + 1, z, x + 2, y + 4, z + 3, "minecraft:air")
        c.fill(x + 6, y + 2, z, x + 8, y + 3, z + 1, "minecraft:air")


def lunar_hull(c, start, end, y, center, nose=False):
    """Chamfered pressure hull. Both broken ends expose the main passage."""
    for x in range(start, end + 1):
        taper = max(0, x - 62) // 2 if nose else 0
        width = 9 - taper
        band = x in (start, end, 30, 45, 58, 65)
        for dz in range(-width, width + 1):
            edge = width - abs(dz)
            z = center + dz
            roof = y + 10 - max(0, 3 - edge) - taper // 2
            c.fill(x, y - 2, z, x, y, z, "minecraft:polished_deepslate")
            c.set(x, y, z, "minecraft:smooth_stone" if abs(dz) > 1 else "minecraft:gray_concrete")
            if edge == 0 or (nose and x == end):
                c.fill(x, y + 1, z, x, roof, z, "minecraft:gray_concrete" if band else "minecraft:white_concrete")
                c.set(x, y + 2, z, "minecraft:orange_concrete")
                if nose and x >= 64:
                    c.fill(x, y + 3, z, x, y + 4, z, "minecraft:cyan_stained_glass")
                elif not band:
                    c.set(x, y + 4, z, "minecraft:light_blue_stained_glass")
            else:
                c.fill(x, y + 1, z, x, roof - 1, z, "minecraft:air")
                if edge <= 3:
                    c.set(x, roof - 1, z, "minecraft:light_gray_concrete")
            skin = "minecraft:polished_deepslate" if band else "minecraft:white_concrete"
            if abs(dz) == 3:
                skin = "minecraft:orange_concrete"
            if nose and x >= 65 and abs(dz) < width - 1:
                skin = "minecraft:light_blue_stained_glass"
            c.set(x, roof, z, skin)
        if x % 5 == 0:
            for dz in (-1, 1):
                c.set(x, y, center + dz, "minecraft:sea_lantern")


def build_lunar_wreck() -> StructureCanvas:
    from random import Random

    c = StructureCanvas(93, 25, 69, fill_air=True)
    lunar_crater(c, Random(160401))
    # Swept wings, interrupted by a fracture on the southern side.
    for side in (-1, 1):
        for span in range(9, 29):
            z = 34 + side * span
            low = 42 - span // 2
            high = 66 - span
            if side == 1 and span > 17:
                continue
            c.fill(low, 9, z, high, 9, z, "minecraft:light_gray_concrete")
            c.set(high, 9, z, "minecraft:orange_concrete")
            c.set(low, 9, z, "minecraft:polished_deepslate")
            if span % 5 and span > 11:
                c.fill(low + 2, 9, z, high - 2, 9, z, "minecraft:blue_stained_glass")
    c.fill(39, 9, 48, 42, 9, 51, "minecraft:air")
    lunar_engine(c, 30, 10, 56, False)
    c.fill(36, 4, 55, 39, 7, 57, "ad_astra:moon_stone")
    c.fill(40, 4, 53, 44, 6, 57, "minecraft:blackstone")
    c.place_loot_chest(43, 7, 55, "ascension:chests/lunar_recovery", facing="south")

    # The tail skidded north, leaving an open fracture between the decks.
    lunar_hull(c, 23, 33, 7, 31)
    c.fill(23, 8, 22, 23, 14, 40, "minecraft:polished_deepslate")
    for z in (21, 31, 41):
        lunar_engine(c, 12, 11, z, z != 41)
    for i in range(7):
        c.fill(24, 17 + i, 30, 32 - i, 17 + i, 32, "minecraft:light_gray_concrete")
        c.fill(24, 17 + i, 30, 24, 17 + i, 32, "minecraft:orange_concrete")
    c.fill(29, 14, 34, 33, 17, 37, "minecraft:air")
    for z in (25, 37):
        c.fill(24, 8, z, 29, 8, z, "minecraft:blackstone")
        c.fill(25, 9, z, 27, 10, z, "minecraft:cyan_stained_glass")
        c.set(26, 9, z, "ad_astra:steel_panel")
        c.fill(25, 11, z, 27, 11, z, "minecraft:orange_terracotta")
        c.fill(26, 12, z, 26, 16, z, "minecraft:polished_blackstone_wall")
    c.place_loot_chest(24, 8, 28, "ascension:chests/lunar_propulsion", facing="east")
    c.place_loot_chest(29, 8, 38, "ascension:chests/lunar_parts", facing="north")
    for step in range(4):
        c.fill(34 + step, 7 - step, 29, 34 + step, 7 - step, 31, "minecraft:polished_deepslate")

    lunar_hull(c, 38, 76, 5, 34, nose=True)
    # Debris and torn plating at the main breach, with two entry routes.
    c.fill(38, 9, 36, 43, 15, 43, "minecraft:air")
    c.fill(39, 6, 43, 43, 9, 43, "minecraft:air")
    c.fill(39, 4, 44, 43, 4, 44, "minecraft:polished_deepslate")
    c.fill(37, 4, 33, 37, 4, 36, "minecraft:polished_deepslate")
    c.fill(38, 13, 27, 41, 15, 31, "minecraft:air")
    c.fill(44, 6, 26, 44, 8, 31, "minecraft:barrel")
    c.fill(40, 6, 26, 42, 7, 28, "minecraft:gray_concrete")
    c.place_loot_chest(42, 6, 29, "ascension:chests/lunar_cargo", facing="south")
    c.place_loot_chest(44, 6, 40, "ascension:chests/lunar_rations", facing="west")
    # Two glazed labs on opposite sides of the spine.
    for side, key in ((-1, "lunar_geology"), (1, "lunar_cryo")):
        z = 34 + side * 6
        for x in (46, 58):
            c.fill(x, 6, 34 + side * 3, x, 11, 34 + side * 8, "minecraft:white_concrete")
        c.fill(47, 6, 34 + side * 3, 57, 10, 34 + side * 3, "minecraft:cyan_stained_glass")
        c.fill(51, 6, 34 + side * 3, 53, 9, 34 + side * 3, "minecraft:air")
        c.fill(48, 6, z, 53, 6, z, "minecraft:polished_andesite")
        if side == -1:
            for x, block in ((48, "moon_stone"), (50, "moon_cobblestone"), (52, "moon_deepslate")):
                c.set(x, 7, z, "ad_astra:" + block)
                c.set(x, 8, z, "minecraft:glass")
        else:
            for x in (48, 51):
                c.fill(x, 7, z, x + 1, 9, z, "minecraft:light_blue_stained_glass")
                c.set(x, 6, z, "minecraft:sea_lantern")
        c.place_loot_chest(56, 6, z, "ascension:chests/" + key, facing="south" if side < 0 else "north")
    c.fill(48, 13, 27, 51, 15, 31, "minecraft:air")
    c.fill(54, 12, 37, 54, 14, 37, "minecraft:chain")

    # Command bridge, cracked canopy, flight seats and recorder.
    c.fill(61, 6, 26, 61, 12, 42, "minecraft:polished_deepslate")
    c.fill(61, 6, 33, 61, 9, 35, "minecraft:air")
    c.fill(68, 10, 33, 70, 15, 35, "minecraft:air")
    for z in (31, 37):
        c.set(65, 6, z, "minecraft:polished_blackstone_stairs", {"facing": "west"})
        c.fill(67, 6, z - 1, 67, 6, z + 1, "minecraft:gray_concrete")
        c.set(67, 7, z, "minecraft:lever", {"face": "floor"})
    c.fill(72, 6, 32, 72, 6, 36, "ad_astra:iron_panel")
    c.set(72, 7, 34, "minecraft:repeater", {"facing": "east"})
    c.place_loot_chest(70, 6, 36, "ascension:chests/lunar_command", facing="west")
    c.place_loot_chest(63, 6, 28, "ascension:chests/lunar_recorder", facing="south")

    # The original probe lies beyond the broken wing with its unique telemetry pool.
    for (x, y, z), block in build_lunar_crashed_probe().blocks.items():
        c.blocks[x + 56, y + 5, z + 49] = block
    return c


LUNAR_SUPPLIES = {
    "lunar_recovery": ["ad_astra:steel_nugget", "minecraft:coal", "minecraft:iron_nugget", "minecraft:copper_ingot"],
    "lunar_parts": ["ad_astra:steel_rod", "minecraft:chain", "minecraft:lever", "minecraft:iron_ingot"],
    "lunar_propulsion": ["ad_astra:steel_plate", "ad_astra:desh_nugget", "minecraft:redstone", "minecraft:copper_ingot"],
    "lunar_cargo": ["ad_astra:iron_plate", "minecraft:iron_ingot", "minecraft:quartz", "minecraft:gold_nugget"],
    "lunar_rations": ["ad_astra:cheese", "minecraft:baked_potato", "minecraft:bread", "minecraft:dried_kelp"],
    "lunar_geology": ["ad_astra:moon_cobblestone", "ad_astra:desh_nugget", "minecraft:amethyst_shard", "minecraft:flint"],
    "lunar_cryo": ["ad_astra:ice_shard", "minecraft:packed_ice", "minecraft:glass_bottle", "minecraft:blue_ice"],
    "lunar_command": ["minecraft:compass", "minecraft:clock", "minecraft:map", "minecraft:spyglass"],
    "lunar_recorder": ["minecraft:redstone", "minecraft:repeater", "minecraft:comparator", "minecraft:lapis_lazuli"],
}


def build_mars_colony_outpost() -> StructureCanvas:
    """13x8x13 — Posto Colonial Marciano (ad_astra:mars): módulo pressurizado, câmara de ar, estufa e suprimentos."""
    c = StructureCanvas(13, 8, 13, fill_air=True)
    # Martian foundation pad
    c.fill(0, 0, 0, 12, 0, 12, "ad_astra:mars_stone")
    c.fill(1, 0, 1, 11, 0, 11, "ad_astra:steel_block")
    # White pressurized habitat module
    c.hollow_box(1, 1, 1, 11, 6, 11, "minecraft:white_concrete", "minecraft:air")
    c.fill(2, 1, 2, 10, 1, 10, "minecraft:air")
    for x in (1, 11):
        for z in (1, 11):
            c.fill(x, 1, z, x, 6, z, "ad_astra:steel_block")
    # Orange-tinted Martian viewports
    c.fill(4, 2, 1, 8, 4, 1, "minecraft:orange_stained_glass")
    c.fill(1, 2, 4, 1, 4, 8, "minecraft:orange_stained_glass")
    c.fill(11, 2, 4, 11, 4, 8, "minecraft:orange_stained_glass")
    # Roof comms antenna
    c.fill(5, 7, 5, 7, 7, 7, "minecraft:gray_concrete")
    c.set(6, 7, 6, "minecraft:iron_bars")
    # Double-door airlock on south side (z=9..11)
    c.fill(5, 1, 9, 7, 3, 11, "minecraft:gray_concrete")
    c.fill(6, 1, 9, 6, 2, 11, "minecraft:air")
    c.place_door(6, 1, 11, "minecraft:iron_door", facing="north")
    c.place_door(6, 1, 9, "minecraft:iron_door", facing="north")
    c.set(5, 2, 12, "minecraft:stone_button", {"face": "wall", "facing": "south", "powered": "false"})
    c.set(5, 2, 8, "minecraft:stone_button", {"face": "wall", "facing": "north", "powered": "false"})
    # Interior hydroponic planter box + lab table + loot
    c.fill(2, 1, 2, 4, 1, 4, "minecraft:farmland", {"moisture": "7"})
    c.fill(2, 2, 2, 4, 2, 4, "minecraft:wheat", {"age": "7"})
    c.set(3, 5, 3, "minecraft:glowstone")
    c.set(9, 1, 2, "minecraft:crafting_table")
    c.set(10, 1, 2, "minecraft:barrel", {"facing": "up", "open": "false"})
    c.place_loot_chest(9, 1, 5, "ascension:chests/structure_mars_outpost", facing="west")
    c.set(9, 5, 5, "minecraft:glowstone")
    # Twin photovoltaic banks, inset airlock and planted research trays.
    for x in (2, 8):
        c.fill(x, 7, 2, x + 2, 7, 9, "minecraft:blue_stained_glass")
        for z in (2, 5, 9):
            c.fill(x, 7, z, x + 2, 7, z, "minecraft:polished_deepslate")
        c.fill(x, 2, 11, x + 2, 3, 11, "minecraft:orange_stained_glass")
    for x in (1, 4, 8, 11):
        c.fill(x, 1, 12, x, 5, 12, "minecraft:orange_terracotta")
    c.fill(4, 4, 12, 8, 4, 12, "minecraft:gray_concrete")
    c.set(6, 3, 12, "minecraft:sea_lantern")
    c.set(6, 1, 10, "minecraft:stone_pressure_plate")
    for z in (8, 12):
        c.set(6, 1, z, "minecraft:stone_pressure_plate")
    c.set(3, 2, 3, "minecraft:air")
    c.set(3, 1, 3, "minecraft:water")
    return c


def mars_habitat(c, x, z, kind):
    """Ribbed field module with a central aisle and an off-centre hull breach."""
    trim = {"rocks": "orange", "comms": "cyan", "crew": "blue"}[kind]
    stripe = f"minecraft:{trim}_concrete"
    steel = "minecraft:polished_deepslate"
    c.fill(x, 3, z, x + 16, 3, z + 14, "minecraft:smooth_stone")
    for dx in range(17):
        rise = min(3, dx, 16 - dx)
        for dz in range(15):
            a, b = x + dx, z + dz
            rib = dz in (0, 5, 10, 14)
            if dx in (0, 16) or dz in (0, 14):
                c.fill(a, 4, b, a, 9 + rise, b, "minecraft:white_concrete")
                c.set(a, 8, b, stripe)
                if (dx in (0, 16) and not rib) or (dz in (0, 14) and dx in (3, 4, 5, 11, 12, 13)):
                    c.fill(a, 5, b, a, 7, b, "minecraft:light_blue_stained_glass")
            c.set(a, 9 + rise, b, steel if rib else "minecraft:light_gray_concrete")
            if dx in (0, 16) and rib:
                c.fill(a, 4, b, a, 9, b, steel)
    c.fill(x + 7, 4, z + 14, x + 9, 7, z + 14, "minecraft:air")
    c.fill(x + 5, 8, z + 15, x + 11, 8, z + 16, stripe)
    c.fill(x + 6, 12, z + 2, x + 10, 12, z + 9, "minecraft:glass")
    c.fill(x + 7, 12, z + 3, x + 8, 12, z + 4, "minecraft:air")
    for dz in (3, 7, 11):
        c.fill(x + 7, 3, z + dz, x + 9, 3, z + dz, stripe)
        c.set(x + 8, 3, z + dz, "minecraft:sea_lantern")
    if kind == "crew":
        # Non-interactive bunks for a dimension where ordinary beds may explode.
        for dx in (2, 12):
            for dz in (2, 6, 10):
                for y in (4, 6):
                    c.fill(x + dx, y, z + dz, x + dx + 2, y, z + dz, "minecraft:blue_wool")
                    c.set(x + dx, y, z + dz, "minecraft:white_wool")
                c.fill(x + dx, 4, z + dz + 1, x + dx, 6, z + dz + 1, "minecraft:iron_bars")
                c.set(x + dx + 2, 4, z + dz + 1, "minecraft:barrel")
        c.place_loot_chest(x + 3, 4, z + 12, "ascension:chests/mars_mess", facing="east")
    else:
        for dx in (2, 11):
            for dz in (3, 9):
                c.fill(x + dx, 4, z + dz, x + dx + 3, 4, z + dz + 1, "minecraft:polished_andesite")
                if kind == "rocks":
                    c.set(x + dx, 5, z + dz, "ad_astra:mars_cobblestone")
                    c.set(x + dx + 2, 5, z + dz, "ad_astra:cracked_mars_stone_bricks")
                    c.fill(x + dx, 6, z + dz, x + dx + 2, 6, z + dz, "minecraft:glass")
                else:
                    c.fill(x + dx, 5, z + dz, x + dx + 3, 6, z + dz, "minecraft:black_concrete")
                    c.set(x + dx + 1, 5, z + dz + 1, "minecraft:lever", {"face": "floor"})
        if kind == "comms":
            c.fill(x + 12, 13, z + 5, x + 12, 19, z + 5, "minecraft:iron_bars")
            for height, span in ((16, 2), (18, 1)):
                c.fill(x + 12 - span, height, z + 5, x + 12 + span, height, z + 5, steel)
            c.set(x + 12, 20, z + 5, "minecraft:shroomlight")
        else:
            c.fill(x, 5, z + 6, x, 6, z + 8, "minecraft:air")
    c.place_loot_chest(x + 13, 4, z + 12, "ascension:chests/mars_" + kind, facing="west")


def mars_greenhouse(c, x, damaged):
    """Glass barrel vault, irrigation channels and illuminated crop beds."""
    c.fill(x, 3, 51, x + 16, 3, 69, "ad_astra:polished_mars_stone")
    for dx in range(17):
        roof = 8 + min(dx, 16 - dx, 5)
        for z in range(51, 70):
            rim = z in (51, 57, 63, 69)
            if dx in (0, 16) or z in (51, 69):
                c.fill(x + dx, 4, z, x + dx, roof, z, "minecraft:glass")
                c.set(x + dx, 4, z, "minecraft:prismarine_bricks")
            c.set(x + dx, roof, z, "minecraft:dark_prismarine" if rim else "minecraft:light_blue_stained_glass")
            if rim and dx in (0, 16):
                c.fill(x + dx, 4, z, x + dx, 8, z, "minecraft:dark_prismarine")
    for z in (51, 69):
        c.fill(x + 7, 4, z, x + 9, 7, z, "minecraft:air")
    for dx, crop in ((2, "wheat"), (11, "carrots")):
        c.fill(x + dx, 3, 54, x + dx + 3, 3, 66, "minecraft:farmland", {"moisture": "7"})
        c.fill(x + dx, 4, 54, x + dx + 3, 4, 66, "minecraft:" + crop, {"age": "7"})
        c.fill(x + dx + 1, 3, 54, x + dx + 1, 3, 66, "minecraft:water")
        c.fill(x + dx + 1, 4, 54, x + dx + 1, 4, 66, "minecraft:air")
        for z in (55, 60, 65):
            c.set(x + dx + 1, 6, z, "minecraft:sea_lantern")
            c.fill(x + dx + 1, 7, z, x + dx + 1, 10 if dx == 2 else 11, z, "minecraft:chain")
    if damaged:
        c.fill(x + 5, 12, 58, x + 8, 13, 62, "minecraft:air")
        c.fill(x + 2, 4, 57, x + 5, 4, 64, "minecraft:air")
        c.fill(x + 2, 3, 57, x + 5, 3, 64, "minecraft:coarse_dirt")
        c.set(x + 4, 4, 60, "minecraft:dead_bush")
    key = "mars_seeds" if damaged else "mars_harvest"
    c.place_loot_chest(x + 5, 4, 67, "ascension:chests/" + key, facing="south")


def mars_rover(c, x, z, cargo):
    """Stationary six-wheel survey or supply rover with a rear service step."""
    for dz in (0, 4):
        for dx in (0, 4, 8):
            c.fill(x + dx, 4, z + dz, x + dx + 1, 5, z + dz, "minecraft:black_concrete")
            c.set(x + dx, 5, z + dz, "minecraft:polished_blackstone")
    c.fill(x, 5, z + 1, x + 9, 5, z + 3, "minecraft:polished_deepslate")
    c.fill(x, 6, z + 1, x + 4, 6, z + 3, "minecraft:white_concrete")
    c.fill(x + 1, 7, z + 1, x + 4, 8, z + 3, "minecraft:cyan_stained_glass")
    c.fill(x + 1, 9, z + 1, x + 4, 9, z + 3, "minecraft:orange_concrete")
    for dz in (1, 3):
        c.set(x, 6, z + dz, "minecraft:sea_lantern")
    if cargo:
        c.fill(x + 5, 6, z + 1, x + 7, 7, z + 3, "minecraft:barrel")
    else:
        c.fill(x + 6, 6, z + 2, x + 6, 10, z + 2, "minecraft:iron_bars")
        c.fill(x + 5, 11, z + 2, x + 7, 11, z + 2, "minecraft:light_gray_concrete")
        c.fill(x + 1, 7, z + 3, x + 2, 8, z + 3, "minecraft:air")
    c.set(x + 10, 4, z + 2, "minecraft:polished_andesite")
    key = "mars_freight" if cargo else "mars_survey"
    c.place_loot_chest(x + 8, 6, z + 2, "ascension:chests/" + key, facing="east")


def mars_spaceport(c):
    """Open sky above the 3x3 pad footprint, with a separate service gantry."""
    steel = "minecraft:polished_deepslate"
    for dx in range(-15, 16):
        for dz in range(-15, 16):
            if abs(dx) + abs(dz) > 24:
                continue
            x, z = 78 + dx, 51 + dz
            c.fill(x, 4, z, x, 5, z, steel)
            radius = dx * dx + dz * dz
            surface = "minecraft:gray_concrete"
            if 92 <= radius <= 112 or max(abs(dx), abs(dz)) == 15:
                surface = "minecraft:yellow_concrete"
            if min(abs(dx), abs(dz)) == 0 and radius in (49, 64, 81):
                surface = "minecraft:sea_lantern"
            if max(abs(dx), abs(dz)) <= 1:
                surface = "minecraft:white_concrete"
            c.set(x, 6, z, surface)
    for step in range(3):
        c.fill(60 + step, 4, 49, 60 + step, 4 + step, 53, "minecraft:polished_andesite")
    for x in (85, 90):
        for z in (43, 48):
            c.fill(x, 7, z, x, 27, z, steel)
        for level in (8, 14, 20):
            for step in range(6):
                c.set(x, level + step, 43 + step, "minecraft:orange_concrete")
                c.set(x, level + step, 48 - step, "minecraft:orange_concrete")
    for y in (13, 19, 26):
        c.fill(85, y, 43, 90, y, 48, "minecraft:light_gray_concrete")
    c.fill(87, 7, 48, 87, 26, 48, steel)
    c.fill(87, 7, 49, 87, 26, 49, "minecraft:ladder", {"facing": "south"})
    c.fill(78, 26, 44, 84, 26, 46, "minecraft:orange_concrete")
    c.fill(78, 27, 44, 90, 27, 44, "minecraft:iron_bars", {"east": "true", "west": "true"})
    c.fill(79, 21, 45, 79, 25, 45, "minecraft:chain")
    c.set(79, 20, 45, "minecraft:polished_blackstone_wall")
    c.set(90, 28, 48, "minecraft:shroomlight")
    c.place_loot_chest(88, 27, 46, "ascension:chests/mars_launch", facing="south")
    for x in (70, 85):
        c.fill(x, 7, 60, x + 3, 13, 63, "minecraft:white_concrete")
        for y in (8, 12):
            c.fill(x, y, 60, x + 3, y, 63, "minecraft:orange_terracotta")
        c.fill(x + 1, 14, 61, x + 2, 14, 62, steel)
    c.fill(74, 8, 62, 78, 8, 62, steel)
    c.fill(81, 8, 62, 84, 8, 62, steel)
    c.fill(78, 6, 61, 80, 6, 63, "minecraft:blackstone")
    c.place_loot_chest(84, 7, 60, "ascension:chests/mars_fuel", facing="north")


def build_mars_base() -> StructureCanvas:
    from random import Random

    rng = Random(160402)
    c = StructureCanvas(99, 30, 75, fill_air=False)
    c.fill(0, 0, 0, 98, 3, 74, "ad_astra:mars_stone")
    c.fill(0, 4, 0, 98, 15, 74, "minecraft:air")
    c.fill(63, 16, 36, 93, 29, 66, "minecraft:air")
    for _ in range(1300):
        c.set(rng.randrange(99), 3, rng.randrange(75), "ad_astra:mars_cobblestone")
    for z in (22, 46):
        c.fill(2, 3, z, 96, 3, z + 2, "ad_astra:polished_mars_stone")
        for x in range(3, 95, 6):
            c.fill(x, 3, z + 1, x + 2, 3, z + 1, "minecraft:yellow_terracotta")
    for x in (22, 35, 58):
        c.fill(x, 3, 2, x + 2, 3, 72, "ad_astra:mars_stone_bricks")
    mars_habitat(c, 4, 4, "rocks")
    mars_habitat(c, 30, 4, "comms")
    # A damaged glazed passage connects the two research modules.
    for x in range(20, 31):
        rib = x in (20, 25, 30)
        c.fill(x, 3, 9, x, 3, 13, "minecraft:polished_deepslate")
        c.fill(x, 4, 10, x, 7, 12, "minecraft:air")
        frame = "minecraft:gray_concrete" if rib else "minecraft:light_blue_stained_glass"
        for z in (9, 13):
            c.fill(x, 4, z, x, 7, z, frame)
        c.fill(x, 8, 9, x, 8, 13, frame)
        if rib:
            c.set(x, 3, 11, "minecraft:sea_lantern")
    c.fill(22, 6, 13, 23, 8, 13, "minecraft:air")
    mars_habitat(c, 3, 27, "crew")
    for (x, y, z), block in build_mars_colony_outpost().blocks.items():
        c.blocks[21 + x, 3 + y, 27 + z] = block
    mars_greenhouse(c, 4, False)
    mars_greenhouse(c, 29, True)
    for x in (54, 68, 82):
        for z in (4, 13):
            for dx in (2, 8):
                c.fill(x + dx, 4, z + 3, x + dx, 6, z + 3, "minecraft:polished_deepslate")
            for dz in range(7):
                y = 8 - dz // 2
                for dx in range(11):
                    frame = dx % 5 == 0 or dz in (0, 6)
                    if x == 68 and z == 13 and dx + dz > 10:
                        continue
                    c.set(x + dx, y, z + dz, "minecraft:gray_concrete" if frame else "minecraft:blue_stained_glass")
            c.fill(x + 5, 4, z + 7, x + 5, 5, z + 7, "minecraft:polished_blackstone_wall")
    c.fill(56, 4, 21, 91, 4, 21, "minecraft:gray_concrete")
    c.fill(72, 4, 21, 74, 4, 21, "minecraft:air")
    c.place_loot_chest(78, 4, 20, "ascension:chests/mars_power", facing="east")
    for z in (29, 39):
        for dz in (0, 4):
            c.fill(39, 3, z + dz, 57, 3, z + dz, "minecraft:blackstone")
    mars_rover(c, 40, 29, False)
    mars_rover(c, 47, 39, True)
    mars_spaceport(c)
    for x, z in ((6, 25), (48, 16), (52, 35), (15, 71), (65, 27), (91, 29), (52, 59)):
        c.fill(x, 4, z, x + 4, 4, z + 1, "ad_astra:mars_cobblestone")
        c.fill(x + 1, 5, z, x + 2, 5, z, "ad_astra:mars_stone")
        c.set(x + 3, 4, z + 2, "minecraft:orange_concrete")
    return c


MARS_SUPPLIES = {
    "mars_rocks": ["ad_astra:ostrum_nugget", "ad_astra:mars_cobblestone", "minecraft:quartz", "minecraft:amethyst_shard"],
    "mars_comms": ["minecraft:repeater", "minecraft:redstone", "minecraft:comparator", "minecraft:compass"],
    "mars_crew": ["minecraft:book", "minecraft:leather", "minecraft:paper", "minecraft:clock"],
    "mars_mess": ["ad_astra:cheese", "minecraft:bread", "minecraft:baked_potato", "minecraft:carrot"],
    "mars_seeds": ["minecraft:wheat_seeds", "minecraft:pumpkin_seeds", "minecraft:melon_seeds", "minecraft:beetroot_seeds"],
    "mars_harvest": ["minecraft:wheat", "minecraft:carrot", "minecraft:potato", "minecraft:beetroot"],
    "mars_survey": ["minecraft:spyglass", "minecraft:map", "ad_astra:ice_shard", "minecraft:compass"],
    "mars_freight": ["ad_astra:steel_rod", "minecraft:chain", "minecraft:copper_ingot", "minecraft:iron_ingot"],
    "mars_launch": ["minecraft:lever", "minecraft:redstone", "ad_astra:iron_plate", "minecraft:repeater"],
    "mars_fuel": ["minecraft:bucket", "minecraft:coal", "ad_astra:steel_nugget", "minecraft:flint"],
    "mars_power": ["minecraft:quartz", "minecraft:copper_ingot", "minecraft:daylight_detector", "minecraft:redstone"],
}


# =============================================================================
# 5 CREATE SCHEMATICANNON BLUEPRINTS (SAFE STATIC BLOCKS ONLY!)
# =============================================================================

def build_schematic_starter_house() -> StructureCanvas:
    """9x7x9 — Casa Starter (Era I, 100% vanilla)."""
    c = StructureCanvas(9, 7, 9, fill_air=False)
    c.fill(0, 0, 0, 8, 0, 8, "minecraft:cobblestone")
    c.fill(1, 0, 1, 7, 0, 7, "minecraft:oak_planks")
    c.hollow_box(1, 1, 1, 7, 4, 7, "minecraft:oak_planks", None)
    for floor_x in range(2, 7):
        for floor_z in range(2, 7):
            c.clear(floor_x, 1, floor_z)
    for x in (1, 7):
        for z in (1, 7):
            c.fill(x, 1, z, x, 4, z, "minecraft:stripped_spruce_log")
    # Gabled roof
    for dx in range(0, 5):
        y = 4 + min(dx, 2)
        if dx == 0:
            c.fill(0, 4, 0, 0, 4, 8, "minecraft:spruce_stairs", {"facing": "east", "half": "bottom", "shape": "straight", "waterlogged": "false"})
            c.fill(8, 4, 0, 8, 4, 8, "minecraft:spruce_stairs", {"facing": "west", "half": "bottom", "shape": "straight", "waterlogged": "false"})
        elif dx == 1:
            c.fill(1, 5, 0, 1, 5, 8, "minecraft:spruce_stairs", {"facing": "east", "half": "bottom", "shape": "straight", "waterlogged": "false"})
            c.fill(7, 5, 0, 7, 5, 8, "minecraft:spruce_stairs", {"facing": "west", "half": "bottom", "shape": "straight", "waterlogged": "false"})
        elif dx == 2:
            c.fill(2, 6, 0, 6, 6, 8, "minecraft:spruce_slab", {"type": "bottom", "waterlogged": "false"})
            c.fill(2, 5, 1, 6, 5, 1, "minecraft:oak_planks")
            c.fill(2, 5, 7, 6, 5, 7, "minecraft:oak_planks")
    # Door & windows
    c.place_door(4, 1, 7, "minecraft:oak_door", facing="north")
    c.fill(2, 2, 7, 3, 2, 7, "minecraft:glass")
    c.fill(5, 2, 7, 6, 2, 7, "minecraft:glass")
    c.fill(1, 2, 3, 1, 2, 5, "minecraft:glass")
    c.fill(7, 2, 3, 7, 2, 5, "minecraft:glass")
    # Starter interior
    c.set(2, 1, 2, "minecraft:crafting_table")
    c.set(3, 1, 2, "minecraft:furnace", {"facing": "south", "lit": "false"})
    c.place_chest(6, 1, 2, facing="south")
    c.place_bed(2, 1, 5, color="red", facing="north")
    # Brick chimney, attic light, covered porch and reading nook.
    c.fill(3, 2, 2, 3, 6, 2, "minecraft:bricks")
    c.set(3, 6, 2, "minecraft:brick_wall")
    c.set(4, 5, 7, "minecraft:glass")
    c.fill(2, 4, 8, 6, 4, 8, "minecraft:spruce_slab")
    for x in (2, 6):
        c.fill(x, 1, 8, x, 3, 8, "minecraft:spruce_fence")
    c.fill(4, 1, 4, 4, 1, 6, "minecraft:red_carpet")
    c.set(6, 1, 5, "minecraft:oak_stairs", {"facing": "east"})
    c.set(6, 1, 4, "minecraft:bookshelf")
    c.set(4, 4, 4, "minecraft:oak_planks")
    c.place_lantern(4, 3, 4, hanging=True)
    return c


def build_schematic_workshop_hall() -> StructureCanvas:
    """15x8x13 — Galpão Industrial limpo para máquinas Create/Mekanism/AE2."""
    c = StructureCanvas(15, 8, 13, fill_air=False)
    c.fill(0, 0, 0, 14, 0, 12, "minecraft:polished_andesite")
    c.fill(1, 1, 1, 1, 5, 11, "minecraft:stone_bricks")
    c.fill(13, 1, 1, 13, 5, 11, "minecraft:stone_bricks")
    c.fill(1, 1, 1, 13, 5, 1, "minecraft:stone_bricks")
    c.fill(1, 1, 11, 13, 5, 11, "minecraft:stone_bricks")
    # Wide front gate (z=11)
    for x in range(5, 10):
        for y in range(1, 4):
            c.clear(x, y, 11)
    # Windows
    for x in (3, 7, 11):
        c.fill(x, 2, 1, x + 1, 3, 1, "minecraft:glass")
    for z in (3, 6, 9):
        c.fill(1, 2, z, 1, 3, z + 1, "minecraft:glass")
        c.fill(13, 2, z, 13, 3, z + 1, "minecraft:glass")
    # Roof + skylight
    c.fill(0, 6, 0, 14, 6, 12, "minecraft:deepslate_brick_slab", {"type": "bottom", "waterlogged": "false"})
    c.fill(3, 6, 3, 11, 6, 9, "minecraft:glass")
    for x in (4, 10):
        for z in (4, 8):
            c.place_lantern(x, 5, z, hanging=True)
    # Brick piers, divided rooflights and paired exhaust stacks.
    for x in (0, 14):
        for z in (1, 5, 8, 11):
            c.fill(x, 1, z, x, 5, z, "minecraft:bricks")
    for x in (4, 10):
        c.fill(x, 1, 12, x, 5, 12, "minecraft:polished_deepslate")
        c.fill(x, 0, 2, x, 0, 11, "minecraft:yellow_terracotta")
        c.fill(x, 6, 1, x + 1, 7, 2, "minecraft:bricks")
    c.fill(5, 4, 12, 9, 4, 12, "minecraft:yellow_terracotta")
    for x in (3, 7, 11):
        c.fill(x, 6, 3, x, 6, 9, "minecraft:polished_deepslate")
    for x in (2, 11):
        c.fill(x, 2, 11, x + 1, 3, 11, "minecraft:glass")
    return c


def build_schematic_airship_hangar() -> StructureCanvas:
    """17x10x15 — Hangar de Aeronaves (Create Aeronautics / Offroad)."""
    c = StructureCanvas(17, 10, 15, fill_air=False)
    c.fill(0, 0, 0, 16, 0, 14, "minecraft:gray_concrete")
    c.fill(8, 0, 1, 8, 0, 14, "minecraft:yellow_concrete")
    c.fill(1, 1, 1, 1, 6, 13, "minecraft:deepslate_bricks")
    c.fill(15, 1, 1, 15, 6, 13, "minecraft:deepslate_bricks")
    c.fill(1, 1, 1, 15, 6, 1, "minecraft:deepslate_bricks")
    # Arched roof
    c.fill(1, 7, 1, 3, 7, 13, "minecraft:deepslate_tiles")
    c.fill(13, 7, 1, 15, 7, 13, "minecraft:deepslate_tiles")
    c.fill(3, 8, 1, 5, 8, 13, "minecraft:deepslate_tiles")
    c.fill(11, 8, 1, 13, 8, 13, "minecraft:deepslate_tiles")
    c.fill(5, 9, 1, 11, 9, 13, "minecraft:smooth_stone")
    c.fill(7, 9, 3, 9, 9, 11, "minecraft:glass")
    for z in (3, 8, 12):
        c.place_lantern(5, 8, z, hanging=True)
        c.place_lantern(11, 8, z, hanging=True)
    hangar_ribs(c, "minecraft:cyan_terracotta")
    for x in (2, 14):
        c.fill(x, 1, 2, x, 1, 5, "minecraft:smooth_stone_slab", {"type": "top"})
        c.fill(x, 5, 2, x, 5, 12, "minecraft:yellow_concrete")
    c.fill(6, 2, 1, 10, 4, 1, "minecraft:light_blue_stained_glass")
    return c


def build_schematic_coastal_dock() -> StructureCanvas:
    """15x6x11 — Doca Costeira para High Seas e Deep Seas."""
    c = StructureCanvas(15, 6, 11, fill_air=False)
    # Pilings
    for x in (1, 5, 9, 13):
        for z in (1, 9):
            c.fill(x, 0, z, x, 2, z, "minecraft:stripped_dark_oak_log")
    # Pier deck
    c.fill(0, 2, 0, 14, 2, 10, "minecraft:spruce_planks")
    # Cargo shed on west side (x=1..6, z=1..6)
    c.hollow_box(1, 3, 1, 6, 5, 6, "minecraft:oak_planks", None)
    for floor_x in range(2, 6):
        for floor_z in range(2, 6):
            c.clear(floor_x, 3, floor_z)
    c.fill(0, 5, 0, 7, 5, 7, "minecraft:dark_oak_slab", {"type": "bottom", "waterlogged": "false"})
    c.place_door(4, 3, 6, "minecraft:oak_door", facing="north")
    c.set(2, 3, 2, "minecraft:barrel", {"facing": "up", "open": "false"})
    c.set(3, 3, 2, "minecraft:barrel", {"facing": "up", "open": "false"})
    c.place_chest(5, 3, 2, facing="south")
    # Mooring bollards & pier lanterns
    for x in (9, 13):
        c.set(x, 3, 1, "minecraft:oak_fence")
        c.place_lantern(x, 4, 1, hanging=False)
        c.set(x, 3, 9, "minecraft:oak_fence")
        c.place_lantern(x, 4, 9, hanging=False)
    # Dockside timber derrick, striped awning and warehouse shutters.
    for x in (1, 6):
        c.fill(x, 3, 7, x, 4, 7, "minecraft:spruce_fence")
    for x in range(1, 7):
        c.set(x, 5, 7, "minecraft:blue_wool" if x % 2 else "minecraft:white_wool")
    c.fill(2, 4, 6, 3, 4, 6, "minecraft:glass")
    c.fill(10, 3, 5, 10, 5, 5, "minecraft:stripped_dark_oak_log")
    c.fill(11, 5, 5, 14, 5, 5, "minecraft:stripped_spruce_log", {"axis": "x"})
    c.set(14, 4, 5, "minecraft:chain")
    c.set(14, 3, 5, "minecraft:barrel")
    c.fill(8, 2, 0, 8, 2, 10, "minecraft:oak_planks")
    return c


def build_schematic_research_lab() -> StructureCanvas:
    """13x7x11 — Laboratório Científico para Projeto Genesis ou Química."""
    c = StructureCanvas(13, 7, 11, fill_air=False)
    c.fill(0, 0, 0, 12, 0, 10, "minecraft:polished_andesite")
    c.hollow_box(1, 1, 1, 11, 5, 9, "minecraft:white_concrete", None)
    for floor_x in range(2, 11):
        for floor_z in range(2, 9):
            c.clear(floor_x, 1, floor_z)
    for x in (1, 11):
        for z in (1, 9):
            c.fill(x, 1, z, x, 5, z, "minecraft:gray_concrete")
    c.fill(0, 6, 0, 12, 6, 10, "minecraft:smooth_stone_slab", {"type": "bottom", "waterlogged": "false"})
    c.fill(4, 6, 3, 8, 6, 7, "minecraft:glass")
    c.place_door(6, 1, 9, "minecraft:iron_door", facing="north")
    c.set(5, 2, 10, "minecraft:stone_button", {"face": "wall", "facing": "south", "powered": "false"})
    c.set(5, 2, 8, "minecraft:stone_button", {"face": "wall", "facing": "north", "powered": "false"})
    c.fill(3, 2, 1, 9, 3, 1, "minecraft:cyan_stained_glass")
    c.fill(1, 2, 3, 1, 3, 7, "minecraft:cyan_stained_glass")
    c.fill(11, 2, 3, 11, 3, 7, "minecraft:cyan_stained_glass")
    c.set(3, 1, 2, "minecraft:crafting_table")
    c.set(9, 1, 2, "minecraft:bookshelf")
    c.place_lantern(4, 4, 5, hanging=True)
    c.place_lantern(8, 4, 5, hanging=True)
    # Two specimen bays, a glazed ceiling and recessed worktops.
    c.fill(4, 5, 3, 8, 5, 7, "minecraft:glass")
    for x in (2, 8):
        c.fill(x, 2, 9, x + 2, 3, 9, "minecraft:cyan_stained_glass")
        c.fill(x, 4, 10, x + 2, 4, 10, "minecraft:cyan_concrete")
        c.fill(x, 1, 6, x + 2, 1, 6, "minecraft:smooth_stone_slab", {"type": "top"})
        c.set(x + 1, 2, 6, "minecraft:amethyst_cluster", {"facing": "up"})
        c.fill(x, 0, 4, x + 2, 0, 4, "minecraft:cyan_concrete")
    for x in (4, 8):
        c.set(x, 5, 5, "minecraft:sea_lantern")
        c.fill(x, 1, 10, x, 3, 10, "minecraft:polished_deepslate")
    c.fill(4, 4, 10, 8, 4, 10, "minecraft:cyan_concrete")
    return c


# =============================================================================
# LOOT TABLES (BALANCED — ZERO PROGRESSION SKIP, ZERO FREE EMC LOOPS!)
# =============================================================================

LOOT_TABLES = {
    "structure_field_lab": {
        "type": "minecraft:chest",
        "pools": [
            {
                "rolls": {"min": 3, "max": 5},
                "entries": [
                    {"type": "minecraft:item", "name": "minecraft:iron_ingot", "weight": 20, "functions": [{"function": "minecraft:set_count", "count": {"min": 2, "max": 6}}]},
                    {"type": "minecraft:item", "name": "minecraft:copper_ingot", "weight": 20, "functions": [{"function": "minecraft:set_count", "count": {"min": 4, "max": 10}}]},
                    {"type": "minecraft:item", "name": "minecraft:redstone", "weight": 18, "functions": [{"function": "minecraft:set_count", "count": {"min": 4, "max": 12}}]},
                    {"type": "minecraft:item", "name": "create:andesite_alloy", "weight": 16, "functions": [{"function": "minecraft:set_count", "count": {"min": 2, "max": 6}}]},
                    {"type": "minecraft:item", "name": "minecraft:glass", "weight": 14, "functions": [{"function": "minecraft:set_count", "count": {"min": 6, "max": 14}}]},
                    {"type": "minecraft:item", "name": "minecraft:bread", "weight": 14, "functions": [{"function": "minecraft:set_count", "count": {"min": 3, "max": 8}}]},
                ],
            },
            {
                "rolls": 1,
                "entries": [
                    {"type": "minecraft:item", "name": "ascension:ancient_telemetry_chip", "weight": 25},
                    {"type": "minecraft:empty", "weight": 75},
                ],
            },
        ],
    },
    "structure_industrial_bunker": {
        "type": "minecraft:chest",
        "pools": [
            {
                "rolls": {"min": 3, "max": 6},
                "entries": [
                    {"type": "minecraft:item", "name": "mekanism:ingot_steel", "weight": 16, "functions": [{"function": "minecraft:set_count", "count": {"min": 2, "max": 5}}]},
                    {"type": "minecraft:item", "name": "mekanism:ingot_osmium", "weight": 16, "functions": [{"function": "minecraft:set_count", "count": {"min": 3, "max": 7}}]},
                    {"type": "minecraft:item", "name": "create:cogwheel", "weight": 14, "functions": [{"function": "minecraft:set_count", "count": {"min": 2, "max": 6}}]},
                    {"type": "minecraft:item", "name": "create:shaft", "weight": 16, "functions": [{"function": "minecraft:set_count", "count": {"min": 4, "max": 10}}]},
                    {"type": "minecraft:item", "name": "pipez:universal_pipe", "weight": 12, "functions": [{"function": "minecraft:set_count", "count": {"min": 2, "max": 6}}]},
                    {"type": "minecraft:item", "name": "minecraft:coal", "weight": 20, "functions": [{"function": "minecraft:set_count", "count": {"min": 8, "max": 16}}]},
                ],
            },
            {
                "rolls": 1,
                "entries": [
                    {"type": "minecraft:item", "name": "ascension:ancient_telemetry_chip", "weight": 30},
                    {"type": "minecraft:empty", "weight": 70},
                ],
            },
        ],
    },
    "structure_aeronautics_hangar": {
        "type": "minecraft:chest",
        "pools": [
            {
                "rolls": {"min": 3, "max": 5},
                "entries": [
                    {"type": "minecraft:item", "name": "create:andesite_alloy", "weight": 20, "functions": [{"function": "minecraft:set_count", "count": {"min": 4, "max": 10}}]},
                    {"type": "minecraft:item", "name": "create:brass_ingot", "weight": 12, "functions": [{"function": "minecraft:set_count", "count": {"min": 2, "max": 5}}]},
                    {"type": "minecraft:item", "name": "aeronautics:white_envelope", "weight": 14, "functions": [{"function": "minecraft:set_count", "count": {"min": 2, "max": 6}}]},
                    {"type": "minecraft:item", "name": "minecraft:white_wool", "weight": 16, "functions": [{"function": "minecraft:set_count", "count": {"min": 4, "max": 12}}]},
                    {"type": "minecraft:item", "name": "minecraft:coal", "weight": 18, "functions": [{"function": "minecraft:set_count", "count": {"min": 8, "max": 20}}]},
                ],
            },
        ],
    },
    "structure_rail_depot": {
        "type": "minecraft:chest",
        "pools": [
            {
                "rolls": {"min": 3, "max": 5},
                "entries": [
                    {"type": "minecraft:item", "name": "create:track", "weight": 20, "functions": [{"function": "minecraft:set_count", "count": {"min": 8, "max": 20}}]},
                    {"type": "minecraft:item", "name": "minecraft:rail", "weight": 20, "functions": [{"function": "minecraft:set_count", "count": {"min": 8, "max": 20}}]},
                    {"type": "minecraft:item", "name": "minecraft:iron_ingot", "weight": 18, "functions": [{"function": "minecraft:set_count", "count": {"min": 3, "max": 8}}]},
                    {"type": "minecraft:item", "name": "minecraft:coal", "weight": 20, "functions": [{"function": "minecraft:set_count", "count": {"min": 8, "max": 16}}]},
                    {"type": "minecraft:item", "name": "minecraft:cooked_beef", "weight": 16, "functions": [{"function": "minecraft:set_count", "count": {"min": 4, "max": 10}}]},
                ],
            },
        ],
    },
    "structure_abyssal_station": {
        "type": "minecraft:chest",
        "pools": [
            {
                "rolls": {"min": 3, "max": 5},
                "entries": [
                    {"type": "minecraft:item", "name": "minecraft:prismarine_crystals", "weight": 20, "functions": [{"function": "minecraft:set_count", "count": {"min": 4, "max": 12}}]},
                    {"type": "minecraft:item", "name": "minecraft:nautilus_shell", "weight": 14, "functions": [{"function": "minecraft:set_count", "count": {"min": 1, "max": 2}}]},
                    {"type": "minecraft:item", "name": "hybrid_aquatic:pearl", "weight": 14, "functions": [{"function": "minecraft:set_count", "count": {"min": 1, "max": 3}}]},
                    {"type": "minecraft:item", "name": "minecraft:copper_ingot", "weight": 18, "functions": [{"function": "minecraft:set_count", "count": {"min": 4, "max": 10}}]},
                ],
            },
            {
                "rolls": 1,
                "entries": [
                    {"type": "minecraft:item", "name": "ascension:abyssal_catalyst", "weight": 45},
                    {"type": "minecraft:item", "name": "ascension:ancient_telemetry_chip", "weight": 25},
                    {"type": "minecraft:empty", "weight": 30},
                ],
            },
        ],
    },
    "structure_ocean_platform": {
        "type": "minecraft:chest",
        "pools": [
            {
                "rolls": {"min": 3, "max": 5},
                "entries": [
                    {"type": "minecraft:item", "name": "minecraft:cooked_cod", "weight": 20, "functions": [{"function": "minecraft:set_count", "count": {"min": 4, "max": 12}}]},
                    {"type": "minecraft:item", "name": "minecraft:iron_ingot", "weight": 18, "functions": [{"function": "minecraft:set_count", "count": {"min": 2, "max": 6}}]},
                    {"type": "minecraft:item", "name": "create_high_seas:white_sail", "weight": 14, "functions": [{"function": "minecraft:set_count", "count": {"min": 2, "max": 4}}]},
                    {"type": "minecraft:item", "name": "minecraft:torch", "weight": 18, "functions": [{"function": "minecraft:set_count", "count": {"min": 12, "max": 24}}]},
                ],
            },
        ],
    },
    "structure_genesis_lab": {
        "type": "minecraft:chest",
        "pools": [
            {
                "rolls": {"min": 3, "max": 5},
                "entries": [
                    {"type": "minecraft:item", "name": "jurassicreborn:plaster_and_bandage", "weight": 22, "functions": [{"function": "minecraft:set_count", "count": {"min": 3, "max": 8}}]},
                    {"type": "minecraft:item", "name": "minecraft:bone", "weight": 20, "functions": [{"function": "minecraft:set_count", "count": {"min": 4, "max": 12}}]},
                    {"type": "minecraft:item", "name": "minecraft:iron_ingot", "weight": 16, "functions": [{"function": "minecraft:set_count", "count": {"min": 2, "max": 6}}]},
                    {"type": "minecraft:item", "name": "minecraft:paper", "weight": 18, "functions": [{"function": "minecraft:set_count", "count": {"min": 6, "max": 16}}]},
                ],
            },
            {
                "rolls": 1,
                "entries": [
                    {"type": "minecraft:item", "name": "ascension:ancient_telemetry_chip", "weight": 30},
                    {"type": "minecraft:empty", "weight": 70},
                ],
            },
        ],
    },
    "structure_genesis_paddock": {
        "type": "minecraft:chest",
        "pools": [
            {
                "rolls": {"min": 3, "max": 5},
                "entries": [
                    {"type": "minecraft:item", "name": "jurassicreborn:plaster_and_bandage", "weight": 18, "functions": [{"function": "minecraft:set_count", "count": {"min": 2, "max": 6}}]},
                    {"type": "minecraft:item", "name": "minecraft:wheat", "weight": 20, "functions": [{"function": "minecraft:set_count", "count": {"min": 8, "max": 16}}]},
                    {"type": "minecraft:item", "name": "minecraft:cooked_beef", "weight": 18, "functions": [{"function": "minecraft:set_count", "count": {"min": 4, "max": 10}}]},
                    {"type": "minecraft:item", "name": "minecraft:iron_bars", "weight": 16, "functions": [{"function": "minecraft:set_count", "count": {"min": 6, "max": 14}}]},
                ],
            },
        ],
    },
    "structure_lunar_probe": {
        "type": "minecraft:chest",
        "pools": [
            {
                "rolls": {"min": 2, "max": 4},
                "entries": [
                    {"type": "minecraft:item", "name": "ad_astra:desh_ingot", "weight": 18, "functions": [{"function": "minecraft:set_count", "count": {"min": 2, "max": 5}}]},
                    {"type": "minecraft:item", "name": "mekanism:ingot_steel", "weight": 20, "functions": [{"function": "minecraft:set_count", "count": {"min": 3, "max": 7}}]},
                    {"type": "minecraft:item", "name": "minecraft:redstone", "weight": 18, "functions": [{"function": "minecraft:set_count", "count": {"min": 6, "max": 14}}]},
                ],
            },
            {
                "rolls": 1,
                "entries": [
                    {"type": "minecraft:item", "name": "ascension:lunar_sample", "weight": 55},
                    {"type": "minecraft:item", "name": "ascension:ancient_telemetry_chip", "weight": 30},
                    {"type": "minecraft:empty", "weight": 15},
                ],
            },
        ],
    },
    "structure_mars_outpost": {
        "type": "minecraft:chest",
        "pools": [
            {
                "rolls": {"min": 3, "max": 5},
                "entries": [
                    {"type": "minecraft:item", "name": "ad_astra:ostrum_ingot", "weight": 18, "functions": [{"function": "minecraft:set_count", "count": {"min": 2, "max": 5}}]},
                    {"type": "minecraft:item", "name": "mekanism:ingot_steel", "weight": 18, "functions": [{"function": "minecraft:set_count", "count": {"min": 4, "max": 8}}]},
                    {"type": "minecraft:item", "name": "minecraft:bread", "weight": 18, "functions": [{"function": "minecraft:set_count", "count": {"min": 6, "max": 12}}]},
                    {"type": "minecraft:item", "name": "minecraft:glowstone_dust", "weight": 16, "functions": [{"function": "minecraft:set_count", "count": {"min": 4, "max": 10}}]},
                ],
            },
            {
                "rolls": 1,
                "entries": [
                    {"type": "minecraft:item", "name": "ascension:martian_sample", "weight": 60},
                    {"type": "minecraft:item", "name": "ascension:ancient_telemetry_chip", "weight": 25},
                    {"type": "minecraft:empty", "weight": 15},
                ],
            },
        ],
    },
}


OVERWORLD_LAND_BIOMES = [
    "minecraft:plains",
    "minecraft:sunflower_plains",
    "minecraft:meadow",
    "minecraft:forest",
    "minecraft:birch_forest",
    "minecraft:taiga",
    "minecraft:savanna",
    "minecraft:desert",
    "regions_unexplored:clover_plains",
    "regions_unexplored:prairie",
    "regions_unexplored:barley_fields",
    "regions_unexplored:baobab_savanna",
    "regions_unexplored:autumnal_maple_forest",
    "regions_unexplored:boreal_taiga",
    "regions_unexplored:bamboo_forest",
]

OCEAN_DEEP_BIOMES = [
    "minecraft:deep_ocean",
    "minecraft:deep_cold_ocean",
    "minecraft:deep_lukewarm_ocean",
    "minecraft:ocean",
    "minecraft:cold_ocean",
    "minecraft:lukewarm_ocean",
]

def rail_vehicle(c, x, z, body, freight=False):
    """Static coach or boxcar with a walkable aisle and doors on both platforms."""
    c.fill(x, 4, z - 2, x + 14, 4, z + 2, "minecraft:polished_deepslate")
    c.hollow_box(x, 5, z - 2, x + 14, 9, z + 2, body, "minecraft:air")
    c.fill(x + 1, 5, z - 1, x + 13, 5, z + 1, "minecraft:air")
    c.fill(x, 9, z - 1, x + 14, 9, z + 1, "minecraft:polished_andesite")
    for side in (-1, 1):
        edge = z + side * 2
        for axle in (2, 3, 11, 12):
            c.set(x + axle, 3, z + side, "minecraft:blackstone")
        c.fill(x, 8, edge, x + 14, 8, edge, "minecraft:smooth_sandstone")
        if freight:
            for rib in (0, 4, 10, 14):
                c.fill(x + rib, 5, edge, x + rib, 8, edge, "minecraft:stripped_dark_oak_log")
            c.fill(x + 6, 5, edge, x + 8, 7, edge, "minecraft:air")
            for stack in (1, 2, 11, 12):
                c.fill(x + stack, 5, z + side, x + stack, 6, z + side, "minecraft:barrel")
        else:
            for window in (3, 6, 9):
                c.fill(x + window, 6, edge, x + window + 1, 7, edge, "minecraft:light_blue_stained_glass")
                c.set(x + window, 5, z + side, "minecraft:spruce_stairs", {"facing": "west"})
            for door in (1, 13):
                c.fill(x + door, 5, edge, x + door, 7, edge, "minecraft:air")
            c.set(x + 6, 7, edge, "minecraft:air")
    c.fill(x + 4, 9, z, x + 5, 9, z + 1, "minecraft:air")
    c.place_lantern(x + 9, 8, z, hanging=True)


def build_station() -> StructureCanvas:
    """Abandoned terminus with three through lines and an elevated crossing."""
    from random import Random

    rng = Random(160104)
    c = StructureCanvas(77, 20, 43, fill_air=True)
    c.fill(0, 0, 0, 76, 1, 42, "minecraft:stone")
    c.fill(0, 2, 0, 76, 2, 42, "minecraft:grass_block")
    for line in (16, 28, 37):
        c.fill(0, 2, line - 2, 76, 2, line + 2, "minecraft:gravel")
        for x in range(0, 77, 2):
            c.fill(x, 2, line - 1, x, 2, line + 1, "minecraft:stripped_spruce_log", {"axis": "z"})
        c.fill(0, 3, line, 76, 3, line, "minecraft:rail", {"shape": "east_west"})
        for x in (2, 74):
            c.fill(x, 3, line + 2, x, 7, line + 2, "minecraft:polished_blackstone_wall")
            c.set(x, 8, line + 2, "minecraft:shroomlight")
            c.set(x, 9, line + 2, "minecraft:red_concrete")

    for low, high in ((2, 13), (19, 25), (31, 34)):
        c.fill(4, 3, low, 72, 4, high, "minecraft:stone_bricks")
        c.fill(5, 4, low, 71, 4, high, "minecraft:polished_andesite")
        for edge in (low, high):
            c.fill(4, 4, edge, 72, 4, edge, "minecraft:yellow_terracotta")
        for x, facing in ((3, "east"), (73, "west")):
            for step in (0, 1):
                a = x + (step if facing == "east" else -step)
                c.fill(a, 3 + step, low + 1, a, 3 + step, high - 1,
                       "minecraft:stone_brick_stairs", {"facing": facing})

    # Retain the earlier dispatch office and its original Create track loot.
    for (x, y, z), block in build_rail_depot().blocks.items():
        if z < 8:
            c.blocks[x + 5, y + 3, z + 5] = block
    c.fill(9, 5, 10, 9, 6, 10, "minecraft:air")
    c.set(8, 6, 10, "minecraft:air")

    # Brick ticket hall with twin gables, exposed trusses and a broken skylight.
    c.hollow_box(22, 5, 3, 41, 10, 11, "minecraft:bricks", "minecraft:air")
    c.fill(23, 5, 4, 40, 10, 10, "minecraft:air")
    for wall in (3, 11):
        c.fill(30, 5, wall, 33, 8, wall, "minecraft:air")
        for x in (24, 27, 35, 38):
            c.fill(x, 6, wall, x + 1, 8, wall, "minecraft:glass")
        for x in (22, 29, 34, 41):
            c.fill(x, 5, wall, x, 10, wall, "minecraft:stone_bricks")
    for z in range(2, 13):
        rise = min(z - 2, 12 - z)
        c.fill(21, 11 + rise, z, 42, 11 + rise, z, "minecraft:deepslate_tiles")
        for x in (22, 41):
            c.fill(x, 11, z, x, 11 + rise, z, "minecraft:bricks")
        if rise >= 3:
            c.fill(25, 11 + rise, z, 38, 11 + rise, z, "minecraft:glass")
        for x in (25, 31, 38):
            c.set(x, 11 + rise, z, "minecraft:dark_oak_planks")
    c.fill(26, 15, 6, 28, 16, 7, "minecraft:air")
    for x in (25, 31, 38):
        c.fill(x, 10, 3, x, 10, 11, "minecraft:stripped_dark_oak_log", {"axis": "z"})
        c.place_lantern(x, 9, 7, hanging=True)
    c.fill(23, 5, 7, 28, 5, 7, "minecraft:dark_oak_planks")
    c.set(26, 6, 7, "minecraft:lectern", {"facing": "south"})
    c.place_loot_chest(24, 5, 4, "ascension:chests/rail_tickets", facing="south")
    for z in (5, 9):
        c.fill(35, 5, z, 39, 5, z, "minecraft:spruce_stairs", {"facing": "north"})
    for step in (0, 1):
        c.fill(29, 3 + step, 1 + step, 34, 3 + step, 1 + step,
               "minecraft:stone_brick_stairs", {"facing": "south"})
    # Clock face and weathered copper cap over the main entrance.
    c.fill(29, 9, 10, 34, 16, 12, "minecraft:bricks")
    c.fill(30, 11, 12, 33, 14, 12, "minecraft:calcite")
    c.fill(31, 12, 12, 31, 14, 12, "minecraft:polished_blackstone")
    c.set(32, 12, 12, "minecraft:polished_blackstone")
    for level in range(3):
        c.fill(28 + level, 17 + level, 9 + level, 35 - level, 17 + level,
               13 - level, "minecraft:weathered_cut_copper")

    # Island canopy, shelters and a stairway on each platform.
    for x in range(9, 41, 6):
        c.fill(x, 5, 22, x, 9, 22, "minecraft:polished_andesite")
        c.fill(x, 9, 20, x, 9, 24, "minecraft:dark_oak_planks")
        c.place_lantern(x, 8, 21, hanging=True)
        c.fill(x + 1, 5, 22, x + 3, 5, 22, "minecraft:spruce_stairs", {"facing": "north"})
    c.fill(7, 10, 19, 41, 10, 25, "minecraft:weathered_cut_copper_slab")
    c.fill(7, 10, 21, 41, 10, 23, "minecraft:dark_oak_planks")
    c.fill(16, 10, 19, 18, 10, 22, "minecraft:air")
    c.place_loot_chest(28, 5, 23, "ascension:chests/rail_lost_property", facing="south")
    c.fill(51, 12, 9, 54, 12, 34, "minecraft:stone_bricks")
    for x in (51, 54):
        c.fill(x, 13, 9, x, 13, 34, "minecraft:iron_bars")
    for z in (11, 22, 32):
        for x in (51, 54):
            c.fill(x, 5, z, x, 11, z, "minecraft:polished_deepslate")
        c.fill(51, 13, z - 1, 51, 13, z + 1, "minecraft:air")
        for i in range(8):
            c.fill(43 + i, 5 + i, z - 1, 43 + i, 5 + i, z + 1,
                   "minecraft:stone_brick_stairs", {"facing": "east"})
            c.fill(43 + i, 4 + i, z - 1, 43 + i, 4 + i, z + 1, "minecraft:stone_bricks")

    rail_vehicle(c, 7, 16, "minecraft:green_terracotta")
    rail_vehicle(c, 23, 16, "minecraft:green_terracotta")
    rail_vehicle(c, 14, 28, "minecraft:red_terracotta", freight=True)
    rail_vehicle(c, 30, 28, "minecraft:brown_terracotta", freight=True)
    for x, z in ((22, 16), (38, 16), (29, 28)):
        c.set(x, 4, z, "minecraft:stone_brick_wall")
    c.place_loot_chest(18, 5, 15, "ascension:chests/rail_passenger", facing="south")
    c.place_loot_chest(28, 5, 17, "ascension:chests/rail_dining", facing="north")
    c.place_loot_chest(18, 5, 27, "ascension:chests/rail_tools", facing="south")
    c.place_loot_chest(40, 5, 29, "ascension:chests/rail_freight", facing="north")

    # Steam locomotive with open cab, boiler bands, headlamp and chimney.
    c.fill(39, 4, 14, 56, 4, 18, "minecraft:red_terracotta")
    for z in (15, 17):
        for x in (40, 42, 45, 47, 49, 52, 54):
            c.set(x, 3, z, "minecraft:blackstone")
    c.fill(39, 5, 14, 39, 8, 18, "minecraft:polished_blackstone")
    c.fill(39, 9, 14, 44, 9, 18, "minecraft:deepslate_tiles")
    for z in (14, 18):
        c.fill(42, 5, z, 44, 8, z, "minecraft:green_terracotta")
        c.fill(42, 6, z, 43, 7, z, "minecraft:glass")
    c.fill(44, 5, 15, 55, 7, 17, "minecraft:polished_blackstone")
    for x in (45, 49, 54):
        c.fill(x, 5, 15, x, 7, 17, "minecraft:polished_andesite")
    c.set(56, 6, 16, "minecraft:shroomlight")
    c.fill(54, 8, 16, 54, 10, 16, "minecraft:blackstone")
    c.set(54, 10, 16, "minecraft:polished_blackstone_slab")
    c.set(43, 5, 16, "minecraft:furnace", {"facing": "west"})
    c.place_loot_chest(40, 5, 15, "ascension:chests/rail_driver", facing="south")

    # The roof has fallen in above the disused eastern end of the hall.
    c.fill(36, 12, 9, 37, 14, 11, "minecraft:air")
    c.fill(38, 6, 11, 39, 7, 11, "minecraft:air")
    for x, y, z in ((36, 5, 10), (39, 5, 10), (37, 5, 8), (38, 5, 12)):
        c.set(x, y, z, "minecraft:deepslate_tile_slab")
    for x, z in ((22, 3), (41, 11), (5, 6), (69, 8), (61, 24)):
        for dx, dz, height in ((0, 0, 3), (-1, 0, 2), (0, 1, 1)):
            for y in range(5, 5 + height):
                if c.blocks[x + dx, y, z + dz][0] == "minecraft:air":
                    c.set(x + dx, y, z + dz, "minecraft:azalea_leaves", {"persistent": "true"})
    # Loading dock and encroaching vegetation, clear of all tracks.
    for x in (58, 62, 66, 70):
        c.fill(x, 5, 33, x, 5 + rng.randrange(3), 33, "minecraft:barrel")
        c.fill(x, 5, 20, x, 6, 21, "minecraft:hay_block")
    for x, z in ((6, 3), (20, 8), (45, 5), (64, 9), (67, 22), (21, 33), (10, 40), (52, 41)):
        for _ in range(20):
            a, b = x + rng.randint(-2, 2), z + rng.randint(-1, 1)
            y = 2 if b >= 40 else 4
            if c.blocks[a, y + 1, b][0] == "minecraft:air":
                c.set(a, y, b, rng.choice(("minecraft:moss_block", "minecraft:cracked_stone_bricks")))
                if rng.random() < .3:
                    c.set(a, y + 1, b, "minecraft:moss_carpet")
    return c


OPEN_LAND_BIOMES = [
    "minecraft:plains", "minecraft:sunflower_plains", "minecraft:savanna",
    "regions_unexplored:clover_plains", "regions_unexplored:prairie",
    "regions_unexplored:barley_fields",
]


def build_airport() -> StructureCanvas:
    """Two original bays, arrivals hall, control tower and a disused east-west runway."""
    from random import Random

    rng = Random(160103)
    c = StructureCanvas(73, 21, 43, fill_air=True)
    c.fill(0, 0, 0, 72, 1, 42, "minecraft:stone")
    c.fill(0, 2, 0, 72, 2, 42, "minecraft:grass_block")
    c.fill(2, 2, 2, 70, 2, 24, "minecraft:andesite")
    c.fill(1, 2, 27, 71, 2, 39, "minecraft:gray_concrete")
    for x in range(2, 71):
        for z in (28, 38):
            c.set(x, 2, z, "minecraft:white_concrete")
            if x % 8 == 4:
                c.set(x, 2, z + (1 if z == 38 else -1), "minecraft:sea_lantern")
        if 12 <= x <= 60 and x % 6 < 3:
            c.set(x, 2, 33, "minecraft:white_concrete")
    for x in (3, 66):
        for z in (29, 31, 35, 37):
            c.fill(x, 2, z, x + 3, 2, z, "minecraft:white_concrete")
    # Runway designations 09 and 27 face opposite approaches.
    digits = {"0": ("111", "101", "101", "101", "111"),
              "9": ("111", "101", "111", "001", "111"),
              "2": ("111", "001", "111", "100", "111"),
              "7": ("111", "001", "010", "010", "010")}
    for label, direction in (("09", 1), ("27", -1)):
        for i, digit in enumerate(label):
            for row, pattern in enumerate(digits[digit]):
                for col, bit in enumerate(pattern):
                    if bit == "1":
                        c.set(36 - direction * (24 + row), 2,
                              33 + direction * (4 * i + col - 3), "minecraft:white_concrete")

    for origin, bay in ((3, build_aeronautics_hangar()), (21, build_schematic_airship_hangar())):
        for (x, y, z), block in bay.blocks.items():
            c.blocks[origin + x, y + 2, z + 2] = block
        mid = origin + bay.sx // 2
        c.fill(mid - 4, 2, 17, mid + 4, 2, 27, "minecraft:gray_concrete")
        c.fill(mid, 2, 17, mid, 2, 27, "minecraft:yellow_concrete")
        for z in (18, 21, 24):
            c.fill(mid - 2, 2, z, mid + 2, 2, z, "minecraft:yellow_concrete")
        # Shattered glazing and missing roof panels only on the abandoned copies.
        for z in (5, 6, 10):
            c.set(origin + 1, 5, z, "minecraft:air")
        c.fill(mid, bay.sy + 1, 8, mid + 1, bay.sy + 1, 10, "minecraft:air")
        c.fill(origin + 2, 3, 11, origin + 3, 3, 13, "minecraft:moss_block")
        c.set(origin + 2, 4, 12, "minecraft:azalea")
    c.place_loot_chest(34, 3, 5, "ascension:chests/airport_workshop", facing="west")
    c.fill(34, 3, 6, 34, 3, 8, "minecraft:barrel")
    c.set(34, 4, 8, "minecraft:crafting_table")

    # Two-storey glazed facade with a weathered copper canopy and baggage belt.
    c.fill(40, 3, 3, 56, 8, 15, "minecraft:light_blue_stained_glass")
    c.fill(41, 3, 4, 55, 8, 14, "minecraft:air")
    for x in range(40, 57, 4):
        for z in (3, 15):
            c.fill(x, 3, z, x, 8, z, "minecraft:smooth_stone")
    c.fill(39, 9, 2, 57, 9, 16, "minecraft:polished_deepslate")
    c.fill(43, 9, 6, 53, 9, 11, "minecraft:glass")
    c.fill(45, 9, 8, 47, 9, 9, "minecraft:air")
    c.fill(47, 3, 15, 49, 6, 15, "minecraft:air")
    c.fill(42, 7, 15, 54, 7, 18, "minecraft:weathered_cut_copper")
    for x in (43, 53):
        c.fill(x, 3, 18, x, 6, 18, "minecraft:polished_andesite")
        c.place_lantern(x, 6, 17, hanging=True)
    for z in (8, 11):
        c.fill(42, 3, z, 45, 3, z, "minecraft:spruce_stairs", {"facing": "north"})
    for x in range(50, 55):
        for z in range(6, 13):
            if x in (50, 54) or z in (6, 12):
                c.set(x, 3, z, "minecraft:polished_blackstone_slab")
    c.fill(42, 3, 5, 47, 3, 5, "minecraft:smooth_quartz")
    c.set(43, 4, 5, "minecraft:lectern", {"facing": "south"})
    c.place_loot_chest(46, 3, 4, "ascension:chests/airport_luggage", facing="east")
    c.fill(51, 4, 15, 52, 5, 15, "minecraft:air")

    # Striped shaft, ladder through the observation deck, radio mast.
    for y in range(3, 14):
        material = "red_concrete" if y in (6, 7, 11, 12) else "white_concrete"
        c.fill(62, y, 6, 66, y, 10, "minecraft:" + material)
        c.fill(63, y, 7, 65, y, 9, "minecraft:air")
    c.fill(64, 3, 10, 64, 5, 10, "minecraft:air")
    c.fill(60, 13, 4, 68, 13, 12, "minecraft:polished_deepslate")
    c.fill(61, 14, 5, 67, 16, 11, "minecraft:cyan_stained_glass")
    c.fill(62, 14, 6, 66, 16, 10, "minecraft:air")
    c.fill(64, 3, 7, 64, 13, 7, "minecraft:ladder", {"facing": "south"})
    c.fill(60, 17, 4, 68, 17, 12, "minecraft:white_concrete")
    c.fill(64, 18, 8, 64, 19, 8, "minecraft:iron_bars")
    c.set(64, 20, 8, "minecraft:shroomlight")
    c.fill(62, 14, 10, 66, 14, 10, "minecraft:polished_blackstone")
    c.set(64, 15, 10, "minecraft:lever", {"face": "floor"})
    c.place_loot_chest(66, 14, 6, "ascension:chests/airport_tower", facing="south")

    # Belly-landed aircraft with a sheared wing and an open cargo compartment.
    c.fill(46, 3, 20, 60, 3, 22, "minecraft:light_gray_concrete")
    c.fill(47, 4, 20, 59, 5, 22, "minecraft:white_concrete")
    c.fill(48, 5, 20, 50, 5, 22, "minecraft:black_stained_glass")
    c.fill(58, 6, 21, 60, 7, 21, "minecraft:orange_concrete")
    c.fill(59, 8, 21, 60, 8, 21, "minecraft:white_concrete")
    c.fill(58, 5, 18, 59, 5, 24, "minecraft:orange_concrete")
    c.fill(51, 4, 16, 53, 4, 19, "minecraft:light_gray_concrete")
    c.fill(51, 4, 23, 53, 4, 25, "minecraft:light_gray_concrete")
    c.fill(52, 3, 27, 54, 3, 29, "minecraft:light_gray_concrete")
    c.fill(52, 3, 30, 54, 3, 30, "minecraft:orange_concrete")
    c.fill(55, 4, 22, 56, 5, 22, "minecraft:air")
    c.place_loot_chest(55, 4, 22, "ascension:chests/airport_cargo", facing="south")
    for x in range(39, 46):
        c.set(x, 2, 21, "minecraft:blackstone")
    for x, z in ((5, 23), (19, 12), (38, 19), (66, 20), (23, 35), (43, 30), (60, 36)):
        for _ in range(22):
            a, b = x + rng.randint(-3, 3), z + rng.randint(-2, 2)
            if c.blocks[a, 3, b][0] == "minecraft:air":
                c.set(a, 2, b, rng.choice(("minecraft:moss_block", "minecraft:gravel",
                                          "minecraft:cracked_stone_bricks")))
                if rng.random() < .25 and b < 27:
                    c.set(a, 3, b, "minecraft:moss_carpet")
    return c



def port_container(c, x, y, z, color, opened=False):
    """Ribbed shipping box with a south-facing loading door."""
    material = f"minecraft:{color}_concrete"
    c.hollow_box(x, y, z, x + 8, y + 3, z + 4, material, "minecraft:air")
    c.fill(x + 1, y, z + 1, x + 7, y, z + 3, "minecraft:air")
    for dx in (0, 4, 8):
        for dz in (0, 4):
            c.fill(x + dx, y, z + dz, x + dx, y + 3, z + dz, "minecraft:polished_deepslate")
    for dx in (2, 6):
        c.fill(x + dx, y + 1, z + 4, x + dx, y + 2, z + 4, "minecraft:light_gray_concrete")
    if opened:
        c.fill(x + 1, y, z + 4, x + 3, y + 2, z + 4, "minecraft:air")
        c.fill(x + 6, y, z + 1, x + 7, y + 1, z + 2, "minecraft:barrel")


def port_warehouse(c, x, accent, loot):
    """Brick transit shed with an open loading bay and a damaged roof."""
    c.hollow_box(x, 8, 4, x + 20, 15, 18, "minecraft:bricks", "minecraft:air")
    c.fill(x + 1, 8, 5, x + 19, 15, 17, "minecraft:air")
    for z in (4, 18):
        for dx in (0, 6, 14, 20):
            c.fill(x + dx, 8, z, x + dx, 15, z, "minecraft:polished_deepslate")
        for dx in (1, 15):
            c.fill(x + dx, 10, z, x + dx + 4, 12, z, "minecraft:light_blue_stained_glass")
    c.fill(x + 7, 8, 18, x + 13, 13, 18, "minecraft:air")
    c.fill(x + 6, 14, 18, x + 14, 14, 20, accent)
    c.fill(x + 2, 11, 18, x + 3, 12, 18, "minecraft:air")
    for z in range(3, 20):
        y = 16 + min(z - 3, 19 - z) // 2
        c.fill(x - 1, y, z, x + 21, y, z, "minecraft:deepslate_tiles")
        if 4 <= z <= 18:
            for wall in (x, x + 20):
                c.fill(wall, 16, z, wall, y, z, "minecraft:bricks")
        if 9 <= z <= 13:
            c.fill(x + 2, y, z, x + 18, y, z, "minecraft:glass")
        for dx in (1, 10, 19):
            c.set(x + dx, y, z, accent)
    c.fill(x + 4, 17, 10, x + 7, 20, 13, "minecraft:air")
    for dx in (2, 10, 18):
        c.fill(x + dx, 15, 5, x + dx, 15, 17, "minecraft:stripped_dark_oak_log", {"axis": "z"})
        c.place_lantern(x + dx, 14, 11, hanging=True)
    for dx in (2, 16):
        for z in (6, 11, 15):
            c.fill(x + dx, 8, z, x + dx + 2, 9, z + 1, "minecraft:spruce_planks")
            c.set(x + dx, 10, z, "minecraft:barrel")
        c.fill(x + dx, 7, 5, x + dx, 7, 21, "minecraft:yellow_terracotta")
    c.fill(x + 4, 8, 9, x + 6, 8, 9, "minecraft:moss_block")
    c.set(x + 5, 9, 9, "minecraft:azalea")
    c.place_loot_chest(x + 5, 8, 6, "ascension:chests/" + loot, facing="east")


def port_crane(c, x, z, reach, paint):
    """Portal crane, counterweight, glazed operator's cab and hanging hook."""
    for dx in (-2, 2):
        for dz in (-2, 2):
            c.fill(x + dx, 8, z + dz, x + dx, 19, z + dz, paint)
            c.fill(x + dx, 8, z + dz, x + dx, 9, z + dz, "minecraft:polished_deepslate")
        for y in (12, 17):
            c.fill(x + dx, y, z - 2, x + dx, y, z + 2, paint)
    c.fill(x - 3, 19, z - 3, x + 3, 19, z + 3, "minecraft:polished_deepslate")
    c.fill(x - 3, 20, z - 2, x, 22, z + 2, "minecraft:cyan_stained_glass")
    c.fill(x - 2, 20, z - 1, x, 22, z + 1, "minecraft:air")
    c.set(x - 2, 20, z - 1, "minecraft:lever", {"face": "floor"})
    c.fill(x + 2, 8, z + 3, x + 2, 19, z + 3, "minecraft:ladder", {"facing": "south"})
    c.fill(x - reach, 23, z - 1, x + 6, 23, z + 1, paint)
    c.fill(x - reach, 25, z, x + 5, 25, z, paint)
    for a in range(x - reach, x + 6, 3):
        c.set(a, 24, z, paint)
    c.fill(x + 4, 21, z - 1, x + 6, 22, z + 1, "minecraft:gray_concrete")
    c.fill(x - reach, 15, z, x - reach, 22, z, "minecraft:chain")
    c.set(x - reach, 14, z, "minecraft:polished_blackstone_wall")
    c.set(x - reach, 26, z, "minecraft:shroomlight")


def port_ship(c, x, freighter):
    """Tapered bow, sealed lower hull, accessible hold and wheelhouse."""
    paint = "minecraft:blue_concrete" if freighter else "minecraft:green_terracotta"
    for z in range(35, 60):
        width = min(5, z - 32, 60 - z)
        c.fill(x - width + 1, 2, z, x + width - 1, 3, z, "minecraft:red_terracotta")
        c.fill(x - width, 4, z, x + width, 7, z, paint)
        c.fill(x - width, 8, z, x + width, 8, z, "minecraft:spruce_planks")
        for edge in (x - width, x + width):
            c.set(edge, 7, z, "minecraft:white_concrete")
            if z not in (45, 46, 47):
                c.set(edge, 9, z, "minecraft:iron_bars")
    c.fill(x - 3, 4, 41, x + 3, 7, 53, "minecraft:air")
    c.fill(x - 3, 8, 45, x - 2, 8, 46, "minecraft:air")
    c.fill(x - 3, 4, 45, x - 3, 8, 45, "minecraft:ladder", {"facing": "east"})
    c.fill(x - 4, 8, 45, x - 4, 8, 46, "minecraft:dark_oak_planks")
    c.fill(x + 1, 4, 42, x + 3, 5, 43, "minecraft:barrel")
    c.place_lantern(x, 7, 48, hanging=True)
    hold = "port_manifest" if freighter else "port_catch"
    c.place_loot_chest(x + 2, 4, 52, "ascension:chests/" + hold, facing="north")
    c.hollow_box(x - 3, 9, 36, x + 3, 13, 42, "minecraft:white_concrete", "minecraft:air")
    c.fill(x - 2, 9, 37, x + 2, 9, 41, "minecraft:air")
    c.fill(x - 2, 10, 42, x + 2, 11, 42, "minecraft:light_blue_stained_glass")
    c.fill(x, 9, 42, x, 11, 42, "minecraft:air")
    for edge in (x - 3, x + 3):
        c.fill(edge, 10, 38, edge, 11, 40, "minecraft:glass")
    c.fill(x - 4, 13, 35, x + 4, 13, 43, paint)
    c.fill(x - 1, 14, 37, x + 1, 16, 38, "minecraft:black_concrete")
    c.fill(x - 1, 15, 37, x + 1, 15, 38, "minecraft:red_concrete")
    c.fill(x, 14, 41, x, 19, 41, "minecraft:iron_bars")
    c.fill(x - 2, 17, 41, x + 2, 17, 41, "minecraft:iron_bars")
    c.set(x, 20, 41, "minecraft:sea_lantern")
    c.set(x - 2, 9, 40, "minecraft:cartography_table")
    bridge = "port_captain" if freighter else "port_fisher"
    c.place_loot_chest(x + 2, 9, 38, "ascension:chests/" + bridge, facing="west")
    if freighter:
        port_container(c, x - 4, 9, 49, "red")
    else:
        for dx in (-3, 3):
            c.fill(x + dx, 9, 51, x + dx, 14, 51, "minecraft:stripped_spruce_log")
            c.fill(x + dx, 9, 53, x + dx, 9, 54, "minecraft:barrel")
        c.fill(x - 3, 14, 51, x + 3, 14, 51, "minecraft:dark_oak_planks")
        c.fill(x, 11, 51, x, 13, 51, "minecraft:chain")
        c.set(x, 10, 51, "minecraft:barrel")
        c.fill(x - 1, 10, 53, x + 1, 10, 53, "minecraft:cobweb")


def build_abandoned_port() -> StructureCanvas:
    """Open-water terminal. Local Y=5 is sea level, Y=7 is the quay."""
    c = StructureCanvas(85, 27, 61, fill_air=False)
    # Keep the ocean between piers. Clear only the space over the terminal.
    c.fill(1, 8, 1, 82, 18, 31, "minecraft:air")
    for left, right, back, front in ((1, 82, 1, 31), (4, 10, 32, 56),
                                     (38, 46, 32, 56), (73, 80, 32, 56)):
        c.fill(left, 6, back, right, 6, front, "minecraft:deepslate_bricks")
        c.fill(left, 7, back, right, 7, front, "minecraft:andesite")
        for edge in (left, right):
            c.fill(edge, 7, back, edge, 7, front, "minecraft:yellow_terracotta")
        for a in range(left, right + 1, 6):
            for b in range(back, front + 1, 6):
                c.fill(a, 0, b, a + 1, 5, b + 1, "minecraft:stone_bricks")
    # Preserve the small Create blueprint while giving its world copy a customs cache.
    for (x, y, z), block in build_schematic_coastal_dock().blocks.items():
        c.blocks[x, y + 5, z + 32] = block
    c.place_loot_chest(5, 8, 34, "ascension:chests/port_customs", facing="south")
    c.fill(4, 8, 38, 4, 9, 38, "minecraft:air")
    port_warehouse(c, 4, "minecraft:orange_concrete", "port_parts")
    port_warehouse(c, 29, "minecraft:cyan_concrete", "port_stores")
    for row, color in enumerate(("red", "blue", "yellow", "green")):
        z = 3 + row * 7
        port_container(c, 54, 8, z, color, opened=row == 2)
        port_container(c, 69, 8, z, color, opened=row == 0)
        if row in (0, 2):
            port_container(c, 54, 12, z, "cyan")
        if row == 1:
            port_container(c, 69, 12, z, "orange")
    c.place_loot_chest(58, 8, 18, "ascension:chests/port_textiles", facing="south")
    c.place_loot_chest(73, 8, 4, "ascension:chests/port_salvage", facing="south")
    port_ship(c, 23, True)
    port_ship(c, 60, False)
    for left, right in ((11, 17), (29, 37), (47, 54), (66, 72)):
        c.fill(left, 7, 45, right, 7, 47, "minecraft:dark_oak_planks")
        for z in (45, 47):
            c.fill(left, 8, z, right, 8, z, "minecraft:spruce_fence")
    port_crane(c, 42, 38, 14, "minecraft:yellow_concrete")
    port_crane(c, 76, 51, 12, "minecraft:orange_concrete")
    c.place_loot_chest(43, 20, 37, "ascension:chests/port_operator", facing="south")
    for x in (6, 41, 77):
        c.fill(x, 4, 56, x, 7, 56, "minecraft:stone_bricks")
        c.set(x, 4, 57, "minecraft:ladder", {"facing": "south", "waterlogged": "true"})
        c.fill(x, 5, 57, x, 7, 57, "minecraft:ladder", {"facing": "south"})
        c.set(x + 1, 8, 56, "minecraft:sea_lantern")
    for x in range(3, 82, 4):
        c.fill(x, 7, 26, x + 1, 7, 26, "minecraft:white_concrete")
    for x, z in ((5, 20), (20, 23), (32, 20), (48, 25), (66, 14), (78, 29), (39, 50)):
        c.fill(x, 7, z, x + 2, 7, z + 1, "minecraft:mossy_stone_bricks")
        c.set(x, 8, z, "minecraft:moss_carpet")
        c.set(x + 1, 8, z, "minecraft:cracked_stone_bricks")
        c.set(x + 1, 9, z, "minecraft:azalea_leaves", {"persistent": "true"})
    return c


def rig_derrick(c, x, z, stages, accent, loot):
    """Tapered steel lattice around a drill string, with a climbable service mast."""
    steel = "minecraft:polished_deepslate"
    c.fill(x - 6, 13, z - 6, x + 6, 13, z + 6, "minecraft:yellow_terracotta")
    c.fill(x - 5, 13, z - 5, x + 5, 13, z + 5, steel)
    top = 14 + stages * 6
    c.fill(x, 0, z, x, top, z, "minecraft:polished_andesite")
    for level in range(stages):
        radius = 6 - level
        base = 14 + level * 6
        for sign in (-1, 1):
            edge = sign * radius
            c.fill(x - radius, base, z + edge, x + radius, base, z + edge, accent)
            c.fill(x + edge, base, z - radius, x + edge, base, z + radius, accent)
            for corner in (-radius, radius):
                c.fill(x + corner, base, z + edge, x + corner, base + 5, z + edge, steel)
                c.set(x + corner, base + 6, z + edge, accent)
                c.set(x + corner - (1 if corner > 0 else -1), base + 6, z + edge, accent)
            for step in range(1, 6):
                offset = radius - round(radius * step / 6)
                for direction in (-1, 1):
                    c.set(x + direction * offset, base + step, z + edge, accent)
                    c.set(x + edge, base + step, z + direction * offset, accent)
    c.fill(x - 3, top, z - 3, x + 3, top, z + 3, steel)
    c.fill(x - 2, top, z + 4, x + 2, top, z + 7, steel)
    c.fill(x, 14, z + 6, x, top, z + 6, "minecraft:stone_bricks")
    c.fill(x, 14, z + 7, x, top, z + 7, "minecraft:ladder", {"facing": "south"})
    for dx in (-3, 3):
        c.fill(x + dx, top + 1, z - 3, x + dx, top + 1, z + 3, "minecraft:iron_bars")
        c.set(x + dx, top + 2, z - 3, "minecraft:shroomlight")
    c.place_loot_chest(x + 1, top + 1, z, "ascension:chests/" + loot, facing="south")
    c.fill(x - 1, 14, z - 1, x + 1, 16, z + 1, "minecraft:polished_blackstone")
    c.set(x, 15, z + 1, "minecraft:blast_furnace", {"facing": "south"})
    c.fill(x - 1, 14, z - 6, x + 1, 17, z - 6, "minecraft:air")


def rig_quarters(c):
    """Mess and operations below crew bunks, rooftop access to the landing pad."""
    for floor in (13, 19):
        c.hollow_box(9, floor + 1, 8, 26, floor + 6, 25, "minecraft:white_concrete", "minecraft:air")
        c.fill(10, floor + 1, 9, 25, floor + 1, 24, "minecraft:air")
        for z in (8, 25):
            c.fill(9, floor + 5, z, 26, floor + 5, z, "minecraft:orange_concrete")
            for x in (10, 14, 20, 23):
                c.fill(x, floor + 2, z, x + 2, floor + 3, z, "minecraft:light_blue_stained_glass")
        for x in (9, 26):
            for z in (10, 15, 20):
                c.fill(x, floor + 2, z, x, floor + 3, z + 2, "minecraft:glass")
        c.fill(17, floor + 1, 25, 18, floor + 3, 25, "minecraft:air")
        for x in (13, 22):
            for z in (12, 21):
                c.place_lantern(x, floor + 5, z, hanging=True)
    c.fill(9, 19, 26, 26, 19, 28, "minecraft:polished_andesite")
    c.fill(9, 20, 28, 26, 20, 28, "minecraft:iron_bars")
    c.fill(11, 14, 24, 11, 25, 24, "minecraft:polished_deepslate")
    c.fill(11, 14, 23, 11, 25, 23, "minecraft:ladder", {"facing": "north"})
    for x in (12, 15, 20, 23):
        for z in (11, 19):
            c.place_bed(x, 20, z, color="blue", facing="south")
            c.set(x, 20, z - 1, "minecraft:barrel")
    c.fill(21, 21, 25, 22, 22, 25, "minecraft:air")
    c.fill(20, 25, 18, 22, 25, 20, "minecraft:air")
    c.set(21, 21, 19, "minecraft:cobweb")
    c.place_loot_chest(25, 20, 23, "ascension:chests/rig_crew", facing="west")
    for x in (12, 15):
        c.fill(x, 14, 13, x, 14, 17, "minecraft:spruce_stairs",
               {"facing": "west" if x == 12 else "east"})
    c.fill(13, 14, 13, 14, 14, 17, "minecraft:smooth_stone_slab", {"type": "top"})
    c.fill(10, 14, 9, 16, 14, 9, "minecraft:barrel")
    c.set(13, 14, 9, "minecraft:smoker", {"facing": "south"})
    c.place_loot_chest(10, 14, 11, "ascension:chests/rig_galley", facing="east")
    c.fill(19, 14, 9, 19, 18, 17, "minecraft:cyan_terracotta")
    c.fill(20, 14, 10, 25, 14, 10, "minecraft:polished_deepslate")
    for x in (21, 23, 25):
        c.set(x, 15, 10, "minecraft:lever", {"face": "floor"})
    c.set(24, 14, 14, "minecraft:cartography_table")
    c.place_loot_chest(20, 14, 12, "ascension:chests/rig_control", facing="east")


def rig_helipad(c):
    """Octagonal landing deck, recessed lamps and a roof-level footbridge."""
    c.fill(12, 25, 26, 16, 25, 30, "minecraft:polished_deepslate")
    for x in (6, 22):
        for z in (32, 46):
            c.fill(x, 0, z, x + 1, 24, z + 1, "minecraft:deepslate_bricks")
            c.fill(x, 21, z, x + 1, 22, z + 1, "minecraft:yellow_concrete")
    for dx in range(-12, 13):
        for dz in range(-12, 13):
            edge = abs(dx) + abs(dz)
            if edge > 18:
                continue
            block = "gray_concrete"
            if edge == 18 or max(abs(dx), abs(dz)) == 12:
                block = "yellow_concrete"
            if 55 <= dx * dx + dz * dz <= 72:
                block = "white_concrete"
            if (abs(dx) in (2, 3) and abs(dz) <= 5) or (abs(dx) < 2 and abs(dz) <= 1):
                block = "white_concrete"
            if sorted((abs(dx), abs(dz))) == [6, 12]:
                block = "sea_lantern"
            c.set(14 + dx, 25, 39 + dz, "minecraft:" + block)
    c.fill(4, 26, 34, 4, 30, 34, "minecraft:iron_bars")
    for i in range(4):
        c.set(4 + i, 31, 34, "minecraft:red_wool" if i % 2 == 0 else "minecraft:white_wool")
    c.place_loot_chest(21, 26, 30, "ascension:chests/rig_flight", facing="west")


def build_oil_rig() -> StructureCanvas:
    """Offshore drilling complex. The original service platform is the landing stage."""
    c = StructureCanvas(75, 48, 59, fill_air=False)
    steel = "minecraft:polished_deepslate"
    for x in (8, 28, 46, 65):
        for z in (7, 24, 40):
            c.fill(x, 0, z, x + 2, 12, z + 2, "minecraft:deepslate_bricks")
            c.fill(x, 5, z, x + 2, 6, z + 2, "minecraft:orange_concrete")
        c.fill(x, 11, 5, x + 2, 12, 43, steel)
    for z in (7, 24, 40):
        c.fill(6, 12, z, 68, 12, z + 2, steel)
    c.fill(6, 13, 5, 68, 13, 43, "minecraft:polished_andesite")
    for z in (5, 43):
        c.fill(6, 14, z, 68, 14, z, "minecraft:iron_bars")
    for x in (6, 68):
        c.fill(x, 14, 5, x, 14, 43, "minecraft:iron_bars")
    for x in (28, 46, 65):
        c.fill(x, 13, 6, x, 13, 42, "minecraft:yellow_terracotta")
    for z in (24, 40):
        c.fill(7, 13, z, 67, 13, z, "minecraft:yellow_terracotta")

    for (x, y, z), block in build_ocean_platform().blocks.items():
        c.blocks[31 + x, 2 + y, 44 + z] = block
    c.fill(36, 7, 44, 38, 7, 44, "minecraft:air")
    c.fill(31, 6, 43, 61, 6, 43, "minecraft:stone_bricks")
    c.fill(44, 6, 44, 61, 6, 46, "minecraft:dark_oak_planks")
    c.fill(43, 7, 45, 43, 7, 46, "minecraft:air")
    for x in (38, 59):
        c.fill(x, 5, 42, x, 13, 42, steel)
        c.fill(x, 7, 43, x, 13, 43, "minecraft:ladder", {"facing": "south"})
        c.fill(x - 1, 14, 43, x + 1, 14, 43, "minecraft:air")
    c.fill(58, 4, 46, 58, 6, 46, steel)
    c.fill(58, 4, 47, 58, 6, 47, "minecraft:ladder", {"facing": "south"})
    c.fill(37, 4, 56, 37, 6, 56, "minecraft:ladder", {"facing": "south"})
    c.place_loot_chest(53, 7, 45, "ascension:chests/rig_diving", facing="south")
    rig_quarters(c)
    rig_helipad(c)
    rig_derrick(c, 37, 15, 5, "minecraft:orange_concrete", "rig_drill")
    rig_derrick(c, 56, 15, 4, "minecraft:yellow_concrete", "rig_service")

    # Riveted cylindrical separators with striped caps and overhead pipe racks.
    for x in (49, 61):
        for dx in range(-4, 5):
            for dz in range(-4, 5):
                r = dx * dx + dz * dz
                if r > 20:
                    continue
                if r >= 12:
                    c.fill(x + dx, 14, 32 + dz, x + dx, 21, 32 + dz, "minecraft:light_gray_concrete")
                    for y in (15, 20):
                        c.set(x + dx, y, 32 + dz, "minecraft:red_terracotta")
                c.set(x + dx, 22, 32 + dz, steel)
        c.fill(x, 23, 32, x, 24, 32, "minecraft:stone_brick_wall")
        c.fill(x, 24, 26, x, 24, 32, "minecraft:cyan_terracotta")
        c.fill(x, 18, 26, x, 24, 26, "minecraft:cyan_terracotta")
    for z, material in ((26, "minecraft:cyan_terracotta"), (28, "minecraft:orange_terracotta")):
        c.fill(30, 18, z, 65, 18, z, material)
        c.fill(30, 3, z, 30, 18, z, material)
        for x in (32, 40, 52, 63):
            c.set(x, 18, z, steel)
            c.fill(x, 14, 27, x, 17, 27, "minecraft:stone_brick_wall")
            c.fill(x, 17, 26, x, 17, 28, steel)
    for x in (37, 56):
        c.fill(x + 4, 18, 15, x + 4, 18, 26, "minecraft:cyan_terracotta")
        c.fill(x + 4, 14, 15, x + 4, 18, 15, "minecraft:cyan_terracotta")
    c.fill(34, 18, 28, 35, 18, 28, "minecraft:air")
    c.fill(33, 14, 29, 36, 14, 29, "minecraft:black_concrete")
    c.set(33, 15, 29, "minecraft:cobweb")
    c.place_loot_chest(55, 14, 33, "ascension:chests/rig_pumps", facing="south")
    # Open machine workshop under the flight deck.
    c.fill(9, 14, 30, 19, 14, 30, "minecraft:stone_bricks")
    for x in (10, 13, 16):
        c.set(x, 15, 30, "minecraft:furnace", {"facing": "south"})
        c.fill(x, 16, 30, x, 24, 30, "minecraft:polished_blackstone_wall")
    c.fill(9, 14, 37, 11, 15, 38, "minecraft:barrel")
    c.place_loot_chest(12, 14, 37, "ascension:chests/rig_tools", facing="east")
    for x, z in ((25, 35), (32, 38), (48, 38), (64, 8), (7, 17)):
        c.fill(x, 13, z, x + 1, 13, z + 2, "minecraft:cracked_stone_bricks")
        c.set(x, 14, z, "minecraft:moss_carpet")
        c.set(x + 1, 14, z, "minecraft:polished_blackstone_slab")
    return c


RIG_SUPPLIES = {
    "rig_diving": ["minecraft:prismarine_shard", "minecraft:kelp", "minecraft:string", "minecraft:cod"],
    "rig_crew": ["minecraft:book", "minecraft:leather", "minecraft:paper", "minecraft:torch"],
    "rig_galley": ["minecraft:bread", "minecraft:baked_potato", "minecraft:cooked_salmon", "minecraft:carrot"],
    "rig_control": ["minecraft:comparator", "minecraft:repeater", "minecraft:redstone", "minecraft:compass"],
    "rig_flight": ["aeronautics:white_envelope", "minecraft:white_wool", "minecraft:map", "minecraft:paper"],
    "rig_drill": ["create:brass_ingot", "create:andesite_alloy", "minecraft:iron_ingot", "minecraft:lapis_lazuli"],
    "rig_service": ["create:track", "minecraft:chain", "minecraft:copper_ingot", "minecraft:redstone"],
    "rig_pumps": ["minecraft:bucket", "minecraft:coal", "minecraft:lever", "minecraft:copper_ingot"],
    "rig_tools": ["create:andesite_alloy", "minecraft:iron_nugget", "minecraft:flint", "minecraft:chain"],
}


PORT_SUPPLIES = {
    "port_customs": ["minecraft:paper", "minecraft:book", "minecraft:gold_nugget", "minecraft:ink_sac"],
    "port_parts": ["create:andesite_alloy", "minecraft:copper_ingot", "minecraft:chain", "minecraft:iron_nugget"],
    "port_stores": ["minecraft:bread", "minecraft:potato", "minecraft:carrot", "minecraft:apple"],
    "port_textiles": ["minecraft:white_wool", "minecraft:string", "minecraft:leather", "minecraft:blue_dye"],
    "port_salvage": ["minecraft:coal", "minecraft:iron_ingot", "minecraft:flint", "minecraft:copper_ingot"],
    "port_manifest": ["minecraft:paper", "minecraft:brick", "minecraft:iron_ingot", "minecraft:lapis_lazuli"],
    "port_catch": ["minecraft:cod", "minecraft:salmon", "minecraft:kelp", "minecraft:prismarine_shard"],
    "port_captain": ["minecraft:compass", "minecraft:clock", "minecraft:map", "minecraft:spyglass"],
    "port_fisher": ["minecraft:fishing_rod", "minecraft:string", "minecraft:cooked_cod", "minecraft:nautilus_shell"],
    "port_operator": ["minecraft:redstone", "minecraft:lever", "minecraft:repeater", "minecraft:copper_ingot"],
}


AIRPORT_SUPPLIES = {
    "airport_workshop": ["create:andesite_alloy", "minecraft:iron_nugget", "minecraft:copper_ingot", "minecraft:coal"],
    "airport_luggage": ["minecraft:bread", "minecraft:apple", "minecraft:leather", "minecraft:book"],
    "airport_tower": ["minecraft:compass", "minecraft:map", "minecraft:spyglass", "minecraft:clock"],
    "airport_cargo": ["aeronautics:white_envelope", "minecraft:white_wool", "minecraft:string", "minecraft:paper"],
}
STATION_SUPPLIES = {
    "rail_tickets": ["minecraft:paper", "minecraft:book", "minecraft:ink_sac", "minecraft:gold_nugget"],
    "rail_lost_property": ["minecraft:leather", "minecraft:string", "minecraft:map", "minecraft:torch"],
    "rail_passenger": ["minecraft:book", "minecraft:apple", "minecraft:feather", "minecraft:paper"],
    "rail_dining": ["minecraft:bread", "minecraft:baked_potato", "minecraft:carrot", "minecraft:cookie"],
    "rail_tools": ["minecraft:iron_nugget", "create:andesite_alloy", "minecraft:lever", "minecraft:rail"],
    "rail_freight": ["minecraft:copper_ingot", "minecraft:coal", "minecraft:iron_ingot", "minecraft:brick"],
    "rail_driver": ["create:track", "minecraft:coal", "minecraft:redstone", "minecraft:compass"],
}
EXTRA_SUPPLIES = {
    "aeronautics_hangar": AIRPORT_SUPPLIES,
    "rail_depot": STATION_SUPPLIES,
    "ocean_platform": RIG_SUPPLIES,
    "abyssal_research_station": ABYSS_SUPPLIES,
    "genesis_digsite_lab": DIG_SUPPLIES,
    "genesis_research_paddock": PARK_SUPPLIES,
    "lunar_crashed_probe": LUNAR_SUPPLIES,
    "mars_colony_outpost": MARS_SUPPLIES,
    "industrial_bunker": BUNKER_SUPPLIES,
    "field_lab": FIELD_SUPPLIES,
    "abandoned_port": [key for key in PORT_SUPPLIES if key != "port_customs"],
}
all_supplies = (AIRPORT_SUPPLIES | STATION_SUPPLIES | PORT_SUPPLIES | RIG_SUPPLIES
                | ABYSS_SUPPLIES | DIG_SUPPLIES | PARK_SUPPLIES | LUNAR_SUPPLIES | MARS_SUPPLIES | BUNKER_SUPPLIES
                | FIELD_SUPPLIES)
for key, supplies in all_supplies.items():
    rolls = 4 if key in AIRPORT_SUPPLIES else 3
    if key in ("airport_tower", "port_captain", "port_fisher"):
        rolls = 2
    # One diagnostic specimen per major dig or habitat.
    specimen = key in ("dig_neck", "dig_horn", "park_giants", "park_raptors", "park_swamp", "park_canyon")
    ordinary = supplies[1:] if specimen else supplies
    LOOT_TABLES[key] = {
        "type": "minecraft:chest",
        "pools": [{
            "rolls": rolls,
            "entries": [{"type": "minecraft:item", "name": item} for item in ordinary],
        }],
    }
    if specimen:
        LOOT_TABLES[key]["pools"].append({
            "rolls": 1,
            "entries": [{"type": "minecraft:item", "name": supplies[0]}],
        })


# A loose pad can be placed by the player after the structure rotates in worldgen.
LOOT_TABLES["mars_launch"]["pools"].append({
    "rolls": 1,
    "entries": [{"type": "minecraft:item", "name": "ad_astra:launch_pad"}],
})


def _pool_json(name, fallback, elements, projection="rigid", processors="minecraft:empty"):
    return {
        "name": f"ascension:{name}",
        "fallback": fallback,
        "elements": [
            {
                "weight": weight,
                "element": {
                    "element_type": "minecraft:single_pool_element",
                    "location": f"ascension:{loc}",
                    "projection": projection,
                    "processors": processors,
                },
            }
            for loc, weight in elements
        ],
    }


def generate_phase12(manifest):
    """Phase 12 (0.9.0): modular cities/industry/ocean/Genesis/space + Schematicannon library.

    Appends to the manifest without touching the 11 preserved structures or 5 preserved schematics.
    """
    from structures_p12 import P12_LOOT_TABLES, P12_STRUCTURE_SPECS
    from structures_p12.loot_p16 import enhance_loot_tables
    from structures_p12.tech_integration import RECOVERABLE_NS, integrate_structure
    import block_states

    states = block_states.load()
    manifest["version"] = "0.9.1"
    p12_loot_copy = {k: v for k, v in P12_LOOT_TABLES.items()}
    p12_loot_stats = enhance_loot_tables(p12_loot_copy)
    print(f"Phase 16 loot enriched (p12): {p12_loot_stats}")
    for lkey, ldata in p12_loot_copy.items():
        write_json(DATA / "loot_table" / "chests" / f"{lkey}.json", ldata)

    for spec in P12_STRUCTURE_SPECS:
        sid = spec["id"]
        if keep_entry(manifest, "worldgen_structures", f"ascension:{sid}"):
            continue
        templates = []
        struct_recoverable = set()

        def emit(pool_name, elements):
            for loc, weight, builder in elements:
                canvas = builder()
                if getattr(canvas, "phase19", False):  # equipamento já posto à mão pelo construtor
                    eq = {b for b in canvas.material_counts() if b.split(":", 1)[0] in RECOVERABLE_NS}
                else:
                    eq = integrate_structure(sid, loc, canvas, states)
                struct_recoverable.update(eq)
                if not getattr(canvas, "identidade_pronta", False):
                    apply_identity(sid, loc, canvas)
                acertar(loc, canvas)
                if pool_name == sid:
                    assentar(sid, canvas)
                path = DATA / "structure" / f"{loc}.nbt"
                path.parent.mkdir(parents=True, exist_ok=True)
                write_gzip_nbt(path, canvas.to_nbt())
                templates.append({
                    "location": f"ascension:{loc}",
                    "pool": f"ascension:{pool_name}",
                    "weight": weight,
                    "size": [canvas.sx, canvas.sy, canvas.sz],
                    "blocks_non_air": sum(canvas.material_counts().values()),
                    "nbt_file": path.relative_to(ROOT).as_posix(),
                })

        emit(sid, spec["elements"])
        write_json(DATA / "worldgen" / "template_pool" / f"{sid}.json",
                   _pool_json(sid, "minecraft:empty", [(l, w) for l, w, _ in spec["elements"]],
                              spec.get("start_projection", "rigid")))
        for pool_name, pool in spec.get("extra_pools", {}).items():
            emit(pool_name, pool["elements"])
            write_json(DATA / "worldgen" / "template_pool" / f"{pool_name}.json",
                       _pool_json(pool_name, pool["fallback"], [(l, w) for l, w, _ in pool["elements"]],
                                  pool.get("projection", "rigid"), pool.get("processors", "minecraft:empty")))

        write_json(DATA / "tags" / "worldgen" / "biome" / "has_structure" / f"{sid}.json",
                   {"replace": False, "values": biome_values(spec["biomes"])})
        write_json(DATA / "worldgen" / "structure" / f"{sid}.json", {
            "type": "minecraft:jigsaw",
            "biomes": f"#ascension:has_structure/{sid}",
            "step": "surface_structures",
            "spawn_overrides": {},
            "terrain_adaptation": spec["terrain_adaptation"],
            "start_pool": f"ascension:{sid}",
            **({"liquid_settings": "ignore_waterlogging"} if spec["ignore_waterlogging"] else {}),
            "size": spec["jigsaw_size"],
            "start_height": {"absolute": 0 if corte(sid) else spec["start_y"]},
            **({"project_start_to_heightmap": spec["heightmap"]} if spec["heightmap"] else {}),
            "max_distance_from_center": spec["max_distance_from_center"],
            "use_expansion_hack": False,
        })
        write_json(DATA / "worldgen" / "structure_set" / f"{sid}.json", {
            "structures": [{"structure": f"ascension:{sid}", "weight": 1}],
            "placement": {
                "type": "minecraft:random_spread",
                "spacing": spec["spacing"],
                "separation": spec["separation"],
                "salt": spec["salt"],
                # Keep settlement lots out of vanilla village grid cells, without
                # applying exclusions to ocean floors or extraterrestrial biomes.
                **({"exclusion_zone": {"other_set": "minecraft:villages",
                                        "chunk_count": spec.get("village_exclusion", 8 if spec.get("extra_pools") else 5)}}
                   if spec["category"] in ("urbano", "industrial", "genesis")
                   or sid == "terrestrial_launch_center" else {}),
            },
        })
        start = templates[0]
        manifest["worldgen_structures"].append({
            "id": f"ascension:{sid}",
            "category": spec["category"],
            "title": spec["title"],
            "phase": 12,
            "size": start["size"],
            "blocks_non_air": sum(t["blocks_non_air"] for t in templates),
            "biomes": spec["biomes"],
            "heightmap": spec["heightmap"],
            "jigsaw_depth": spec["jigsaw_size"],
            "spacing": spec["spacing"],
            "separation": spec["separation"],
            "loot_table": spec["loot_table"],
            "additional_loot_tables": spec["additional_loot_tables"],
            "nbt_file": start["nbt_file"],
            "templates": templates,
            **({"legacy_templates": [(DATA / "structure" / f"{loc}.nbt").relative_to(ROOT).as_posix()
                                     for loc in spec["legacy"]]} if spec.get("legacy") else {}),
            "recoverable_equipment": sorted(struct_recoverable),
            "license": "CC0-1.0",
        })

    generate_phase12_plans(manifest)


def generate_phase12_plans(manifest):
    from structures_p12 import P12_SCHEMATIC_SPECS, VEHICLE_ASSEMBLY
    from structures_p12.schematics import printable
    from structures_p12.vehicle_plans import PLANS

    catalog = P12_SCHEMATIC_SPECS + [
        (name, title, "Casco estático para montagem em oficina.", "vehicle_shell", printable(builder))
        for name, title, builder, _ in PLANS
    ]
    new_guides = {name: guide for name, _, _, guide in PLANS}
    guides = VEHICLE_ASSEMBLY | new_guides
    for sc_id, title, desc, kind, builder in catalog:
        if keep_entry(manifest, "player_schematics", sc_id):
            continue
        canvas = builder()
        sc_path = SCHEMATICS / f"{sc_id}.nbt"
        write_gzip_nbt(sc_path, canvas.to_nbt())
        entry = {
            "id": sc_id,
            "title": title,
            "description": desc,
            "kind": kind,
            "phase": 13 if sc_id in new_guides else 12,
            "size": [canvas.sx, canvas.sy, canvas.sz],
            "total_blocks": sum(canvas.material_counts().values()),
            "materials": canvas.material_counts(),
            "nbt_file": sc_path.relative_to(ROOT).as_posix(),
            "license": "CC0-1.0",
        }
        if sc_id in guides:
            guide = guides[sc_id]
            entry["assembly"] = dict(guide, massa=f"{entry['total_blocks']} blocos antes da conversão. "
                                     "A massa depende dos materiais. " + guide["massa"])
        manifest["player_schematics"].append(entry)


def write_plans_guide(manifest):
    # Ship the bill of materials outside the Create file picker, also in offline profiles.
    lines = [
        "PROJECT ASCENSION  •  BIBLIOTECA DE CONSTRUÇÃO",
        "Escolha o arquivo .nbt em schematics na Schematic Table do Create. Confira a prévia e a área livre.",
        "Use a lista do Schematicannon para separar os itens. As quantidades abaixo contam blocos no projeto.",
        "Portas, camas, plantas e fluidos podem exigir quantidades diferentes ou acabamento à mão.",
        "Confira vedação, iluminação, energia e oxigênio no local. Não conte com inventários ou máquinas configuradas.",
        "Os veículos são cascos estáticos. Conclua a montagem com o Ponder e o capítulo de veículos antes de testar.",
        "Os arquivos são construções originais do Project Ascension sob CC0-1.0.",
    ]
    for plan in manifest["player_schematics"]:
        size = " × ".join(map(str,plan["size"]))
        lines.extend(["", plan["title"].upper(), f"{plan['id']}.nbt   •   {size}", plan["description"]])
        for key, value in plan.get("assembly", {}).items():
            label = {"propulsao":"Propulsão","seguranca":"Segurança","combustivel":"Combustível"}.get(key,key.capitalize())
            lines.append(label+" — "+(", ".join(value) if isinstance(value,list) else value))
        lines.extend(f"  {n:5} × {block}" for block,n in plan["materials"].items())
    guide = PACK / "client-overrides" / "common" / "Ascension - Plantas.txt"
    guide.parent.mkdir(parents=True, exist_ok=True)
    guide.write_text("\n".join(lines)+"\n", encoding="utf-8", newline="\n")


# Biomas equivalentes de outros mods, sempre opcionais ("required": false): sem o mod, a tag continua válida.
EQUIVALENT_BIOMES = {
    "minecraft:plains": ("biomesoplenty:grassland", "biomesoplenty:prairie", "biomesoplenty:pasture", "biomesoplenty:field"),
    "minecraft:savanna": ("biomesoplenty:lush_savanna", "biomesoplenty:scrubland", "biomesoplenty:dryland"),
    "minecraft:desert": ("biomesoplenty:lush_desert",),
    "minecraft:badlands": ("biomesoplenty:wasteland", "biomesoplenty:wasteland_steppe"),
    "minecraft:taiga": ("biomesoplenty:coniferous_forest", "biomesoplenty:fir_clearing"),
    "minecraft:windswept_hills": ("biomesoplenty:highland", "biomesoplenty:crag"),
    "ad_astra:lunar_wastelands": ("rocketnautics:lunar_highlands", "rocketnautics:lunar_maria"),
}


def biome_values(biomes):
    values = list(biomes)
    for biome in biomes:
        for extra in EQUIVALENT_BIOMES.get(biome, ()):
            if extra not in biomes and not any(isinstance(v, dict) and v["id"] == extra for v in values):
                values.append({"id": extra, "required": False})
    return values


def load_only():
    """--only a,b regenerates just those structures/schematics and keeps the other manifest entries."""
    if len(sys.argv) == 3 and sys.argv[1] == "--only":
        path = PACK / "structures" / "manifest.json"
        old = json.loads(path.read_text(encoding="utf-8"))
        return set(sys.argv[2].split(",")), old
    return None, None


def keep_entry(manifest, group, entry_id):
    """True when --only leaves this entry untouched (the previous manifest entry is copied)."""
    if ONLY is None or entry_id.split(":")[-1] in ONLY:
        return False
    entry = next((e for e in PREVIOUS[group] if e["id"] == entry_id), None)
    if entry is None:
        return False
    manifest[group].append(entry)
    return True


ONLY, PREVIOUS = load_only()


def write_lab_pieces(campus):
    """Grava as peças do complexo de pesquisa e os pools de ligação. A primeira é a peça inicial."""
    from structures_p12 import lab_terreno as lab

    pieces = lab.recortar(campus)
    templates, total = [], 0
    for name in sorted(pieces, key=lambda n: n != lab.RAIZ):
        canvas, loc = pieces[name], lab.arquivo(name)
        path = DATA / "structure" / f"{loc}.nbt"
        write_gzip_nbt(path, canvas.to_nbt())
        pool = lab.POOL if name == lab.RAIZ else f"{lab.POOL}/{name}"
        if name != lab.RAIZ:
            write_json(DATA / "worldgen" / "template_pool" / f"{pool}.json",
                       _pool_json(pool, "minecraft:empty", [(loc, 1)], lab.projecao(name)))
        count = sum(canvas.material_counts().values())
        total += count
        templates.append({"location": f"ascension:{loc}", "pool": f"ascension:{pool}", "weight": 1,
                          "size": [canvas.sx, canvas.sy, canvas.sz], "blocks_non_air": count,
                          "nbt_file": path.relative_to(ROOT).as_posix()})
    templates[0]["canvas"] = pieces[lab.RAIZ]
    return templates, total


def main():
    worldgen_specs = [
        # (id, category, title_pt, builder, biomes, heightmap, start_y, terrain_adaptation, spacing, separation, salt, loot_key)
        ("field_lab", "terra", "Complexo de Pesquisa Abandonado", build_research_complex, OPEN_LAND_BIOMES, "WORLD_SURFACE_WG", -23, "none", 34, 14, 160101, "structure_field_lab"),
        ("industrial_bunker", "terra", "Complexo Industrial Subterrâneo Abandonado", build_bunker_complex, OPEN_LAND_BIOMES, "WORLD_SURFACE_WG", -28, "none", 42, 18, 160102, "structure_industrial_bunker"),
        ("aeronautics_hangar", "terra", "Aeroporto Abandonado", build_airport, OPEN_LAND_BIOMES, "WORLD_SURFACE_WG", -3, "beard_thin", 46, 20, 160103, "structure_aeronautics_hangar"),
        ("rail_depot", "terra", "Estação Ferroviária Abandonada", build_station, OPEN_LAND_BIOMES, "WORLD_SURFACE_WG", -3, "beard_thin", 44, 18, 160104, "structure_rail_depot"),
        ("abyssal_research_station", "mar", "Base de Pesquisa Abissal Abandonada", build_abyssal_base, ["minecraft:deep_ocean", "minecraft:deep_cold_ocean", "minecraft:deep_lukewarm_ocean"], "OCEAN_FLOOR_WG", 0, "none", 40, 16, 160201, "structure_abyssal_station"),
        ("abandoned_port", "mar", "Porto Abandonado", build_abandoned_port, OCEAN_DEEP_BIOMES, "WORLD_SURFACE_WG", -5, "none", 50, 22, 160203, "port_customs"),
        ("ocean_platform", "mar", "Plataforma de Petróleo Abandonada", build_oil_rig, OCEAN_DEEP_BIOMES, "WORLD_SURFACE_WG", -5, "none", 44, 18, 160202, "structure_ocean_platform"),
        ("genesis_digsite_lab", "genesis", "Complexo Paleontológico Abandonado", build_paleo_complex, ["minecraft:desert", "minecraft:savanna", "minecraft:plains", "regions_unexplored:prairie"], "WORLD_SURFACE_WG", -7, "beard_thin", 38, 16, 160301, "structure_genesis_lab"),
        ("genesis_research_paddock", "genesis", "Parque de Dinossauros Abandonado", build_genesis_park, OPEN_LAND_BIOMES, "WORLD_SURFACE_WG", -4, "beard_thin", 46, 20, 160302, "structure_genesis_paddock"),
        ("lunar_crashed_probe", "espaco", "Nave Lunar Acidentada", build_lunar_wreck, ["ad_astra:lunar_wastelands"], "WORLD_SURFACE_WG", -8, "beard_thin", 96, 46, 160401, "structure_lunar_probe"),
        ("mars_colony_outpost", "espaco", "Base Marciana Abandonada", build_mars_base, ["ad_astra:martian_wastelands", "ad_astra:martian_canyon_creek", "ad_astra:martian_polar_caps"], "WORLD_SURFACE_WG", -4, "beard_thin", 30, 12, 160402, "structure_mars_outpost"),
    ]

    manifest = {
        "schema": 1,
        "version": "0.6.0",
        "author": "Project Ascension Team (geração programática original)",
        "license": "CC0-1.0 (assets originais do Project Ascension, sem cópia de terceiros)",
        "data_version": 3955,
        "worldgen_structures": [],
        "player_schematics": [],
    }

    from structures_p12 import talude
    talude.gerar(DATA, write_json)

    # 1. Write loot tables (enriched with Phase 16 thematic pools)
    from structures_p12.loot_p16 import enhance_loot_tables
    from structures_p12.tech_integration import integrate_structure
    import block_states
    import copy

    p16_states = block_states.load()
    legacy_loot = copy.deepcopy(LOOT_TABLES)
    legacy_loot_stats = enhance_loot_tables(legacy_loot)
    print(f"Phase 16 loot enriched (legacy): {legacy_loot_stats}")
    for lkey, ldata in legacy_loot.items():
        write_json(DATA / "loot_table" / "chests" / f"{lkey}.json", ldata)

    # 2. Write worldgen structures (NBT + template_pool + structure + structure_set + biome tag)
    for sid, cat, title, builder, biomes, heightmap, start_y, adapt, spacing, sep, salt, lkey in worldgen_specs:
        if keep_entry(manifest, "worldgen_structures", f"ascension:{sid}"):
            continue
        canvas = builder()
        eq = integrate_structure(sid, sid, canvas, p16_states)
        apply_identity(sid, sid, canvas)
        if sid == "industrial_bunker":
            from structures_p12.mobilia import bunker, sem_vegetacao
            bunker(canvas)
            sem_vegetacao(canvas)
        elif sid == "field_lab":
            from structures_p12.mobilia import dormitorio, laboratorio
            laboratorio(canvas)
            dormitorio(canvas)
        if assentar(sid, canvas):
            start_y = 0
        nbt_path = DATA / "structure" / f"{sid}.nbt"
        templates = []
        if sid == "field_lab":          # repartido em peças que seguem o relevo
            templates, total = write_lab_pieces(canvas)
            canvas = templates[0].pop("canvas")
        else:
            write_gzip_nbt(nbt_path, canvas.to_nbt())

        # Biome tag (all entries marked optional=false for verified real biomes)
        write_json(
            DATA / "tags" / "worldgen" / "biome" / "has_structure" / f"{sid}.json",
            {"replace": False, "values": biome_values(biomes)},
        )

        # Template pool
        write_json(
            DATA / "worldgen" / "template_pool" / f"{sid}.json",
            {
                "name": f"ascension:{sid}",
                "fallback": "minecraft:empty",
                "elements": [
                    {
                        "weight": 1,
                        "element": {
                            "element_type": "minecraft:single_pool_element",
                            "location": f"ascension:{sid}",
                            "projection": "rigid",
                            "processors": "minecraft:empty",
                        },
                    }
                ],
            },
        )

        # Structure definition
        write_json(
            DATA / "worldgen" / "structure" / f"{sid}.json",
            {
                "type": "minecraft:jigsaw",
                "biomes": f"#ascension:has_structure/{sid}",
                "step": "surface_structures",
                "spawn_overrides": {},
                "terrain_adaptation": adapt,
                "start_pool": f"ascension:{sid}",
                **({"liquid_settings": "ignore_waterlogging"} if builder in (build_abyssal_base, build_bunker_complex) else {}),
                "size": 8 if templates else 1,
                "start_height": {"absolute": start_y},
                "project_start_to_heightmap": heightmap,
                "max_distance_from_center": 64,
                "use_expansion_hack": False,
            },
        )

        # Structure set
        write_json(
            DATA / "worldgen" / "structure_set" / f"{sid}.json",
            {
                "structures": [{"structure": f"ascension:{sid}", "weight": 1}],
                "placement": {
                    "type": "minecraft:random_spread",
                    "spacing": spacing,
                    "separation": sep,
                    "salt": salt,
                },
            },
        )

        manifest["worldgen_structures"].append({
            "id": f"ascension:{sid}",
            "category": cat,
            "title": title,
            "size": [canvas.sx, canvas.sy, canvas.sz],
            "blocks_non_air": total if templates else sum(canvas.material_counts().values()),
            "biomes": biomes,
            "heightmap": heightmap,
            **({"templates": templates} if templates else {}),
            "loot_table": f"ascension:chests/{lkey}",
            **({"additional_loot_tables": [f"ascension:chests/{key}" for key in EXTRA_SUPPLIES[sid]]}
               if sid in EXTRA_SUPPLIES else {}),
            "nbt_file": nbt_path.relative_to(ROOT).as_posix(),
            "recoverable_equipment": eq,
            "license": "CC0-1.0",
        })

    # 3. Write 5 player Create Schematicannon schematics
    schematic_specs = [
        ("ascension_starter_house", "Casa Starter (Era I)", "Abrigo inicial 100% vanilla com bancada, fornalha, cama e telhado.", build_schematic_starter_house),
        ("ascension_workshop_hall", "Galpão Industrial", "Vão livre amplo com claraboia e portão largo para linhas Create/Mekanism/AE2.", build_schematic_workshop_hall),
        ("ascension_airship_hangar", "Hangar de Aeronaves", "Hangar com piso de pista e teto em arco para montar veículos Aeronautics/Offroad.", build_schematic_airship_hangar),
        ("ascension_coastal_dock", "Doca Costeira", "Píer com armazém coberto e amarração para barcos High Seas e submarinos Deep Seas.", build_schematic_coastal_dock),
        ("ascension_research_lab", "Laboratório Científico", "Laboratório limpo e iluminado para máquinas do Projeto Genesis ou química.", build_schematic_research_lab),
    ]

    for sc_id, title, desc, builder in schematic_specs:
        if keep_entry(manifest, "player_schematics", sc_id):
            continue
        canvas = builder()
        sc_path = SCHEMATICS / f"{sc_id}.nbt"
        write_gzip_nbt(sc_path, canvas.to_nbt())
        manifest["player_schematics"].append({
            "id": sc_id,
            "title": title,
            "description": desc,
            "size": [canvas.sx, canvas.sy, canvas.sz],
            "total_blocks": sum(canvas.material_counts().values()),
            "materials": canvas.material_counts(),
            "nbt_file": sc_path.relative_to(ROOT).as_posix(),
            "license": "CC0-1.0",
        })

    generate_phase12(manifest)
    generate_phase17_space(manifest)
    from f19.landscapes import extend, expand
    extend()
    expand(manifest)
    # A perda por vizinhança usa a interseção dos biomas, inclusive os de extend().
    from f19 import spacing
    spacing.aplicar(write=True, somente=ONLY)
    write_plans_guide(manifest)
    write_json(PACK / "structures" / "manifest.json", manifest)
    print(
        f"Phase 12: {len(manifest['worldgen_structures'])} worldgen structure types, "
        f"{sum(len(w.get('templates', [w])) for w in manifest['worldgen_structures'])} templates, "
        f"{len(manifest['player_schematics'])} schematics."
    )
    print(
        f"Generated Phase 6 structures: {len(worldgen_specs)} worldgen structures, "
        f"{len(LOOT_TABLES)} structure loot tables, {len(schematic_specs)} Create schematics, "
        f"and pack/structures/manifest.json."
    )


def generate_phase17_space(manifest):
    """Phase 17: 6 natural orbital/lunar structures + 12 space loot tables + 12 modular space schematics."""
    from structures_p12.space_p17 import P17_SPACE_LOOT_TABLES, P17_SPACE_SPECS
    from structures_p12.space_schematics_p17 import P17_SPACE_SCHEMATICS
    from structures_p12.schematics_p18 import P18_ASSEMBLY, P18_SCHEMATICS
    from structures_p12.loot_p18_docs import doc_pools
    from audit_structures import RECOVERABLE_NAMESPACES

    for lkey, ldata in P17_SPACE_LOOT_TABLES.items():
        ldata = {**ldata, "pools": [*ldata["pools"], *doc_pools(lkey)]}
        write_json(DATA / "loot_table" / "chests" / f"{lkey}.json", ldata)

    for spec in P17_SPACE_SPECS:
        sid = spec["id"]
        if keep_entry(manifest, "worldgen_structures", f"ascension:{sid}"):
            continue
        templates = []
        struct_recoverable = set()
        for loc, weight, builder in spec["elements"]:
            canvas = builder()
            for blk in canvas.material_counts():
                if blk.split(":", 1)[0] in RECOVERABLE_NAMESPACES:
                    struct_recoverable.add(blk)
            apply_identity(sid, loc, canvas)
            acertar(loc, canvas)
            path = DATA / "structure" / f"{loc}.nbt"
            write_gzip_nbt(path, canvas.to_nbt())
            from f19 import spacing as _spacing
            _spacing.centralizar(path)
            templates.append({
                "location": f"ascension:{loc}",
                "pool": f"ascension:{sid}",
                "weight": weight,
                "size": [canvas.sx, canvas.sy, canvas.sz],
                "blocks_non_air": sum(canvas.material_counts().values()),
                "nbt_file": path.relative_to(ROOT).as_posix(),
            })
        write_json(DATA / "worldgen" / "template_pool" / f"{sid}.json",
                   _pool_json(sid, "minecraft:empty", [(l, w) for l, w, _ in spec["elements"]]))
        write_json(DATA / "tags" / "worldgen" / "biome" / "has_structure" / f"{sid}.json",
                   {"replace": False, "values": biome_values(spec["biomes"])})
        write_json(DATA / "worldgen" / "structure" / f"{sid}.json", {
            "type": "minecraft:jigsaw",
            "biomes": f"#ascension:has_structure/{sid}",
            "step": "surface_structures",
            "spawn_overrides": {},
            "terrain_adaptation": spec["terrain_adaptation"],
            "start_pool": f"ascension:{sid}",
            "size": spec["jigsaw_size"],
            "start_height": {"absolute": spec["start_y"]},
            **({"project_start_to_heightmap": spec["heightmap"]} if spec["heightmap"] else {}),
            "max_distance_from_center": spec["max_distance_from_center"],
            "use_expansion_hack": False,
        })
        write_json(DATA / "worldgen" / "structure_set" / f"{sid}.json", {
            "structures": [{"structure": f"ascension:{sid}", "weight": 1}],
            "placement": {
                "type": "minecraft:random_spread",
                "spacing": spec["spacing"],
                "separation": spec["separation"],
                "salt": spec["salt"],
            },
        })
        start = templates[0]
        manifest["worldgen_structures"].append({
            "id": f"ascension:{sid}",
            "category": spec["category"],
            "title": spec["title"],
            "phase": 17,
            "size": start["size"],
            "blocks_non_air": sum(t["blocks_non_air"] for t in templates),
            "biomes": spec["biomes"],
            "heightmap": spec["heightmap"],
            "jigsaw_depth": spec["jigsaw_size"],
            "spacing": spec["spacing"],
            "separation": spec["separation"],
            "loot_table": spec["loot_table"],
            "additional_loot_tables": spec["additional_loot_tables"],
            "nbt_file": start["nbt_file"],
            "templates": templates,
            "recoverable_equipment": sorted(struct_recoverable),
            "license": "CC0-1.0",
        })

    for sc_id, title, desc, kind, builder in P17_SPACE_SCHEMATICS + P18_SCHEMATICS:
        if keep_entry(manifest, "player_schematics", sc_id):
            continue
        canvas = builder()
        sc_path = SCHEMATICS / f"{sc_id}.nbt"
        write_gzip_nbt(sc_path, canvas.to_nbt())
        manifest["player_schematics"].append({
            "id": sc_id,
            "title": title,
            "description": desc,
            "kind": kind,
            "phase": 17 if kind.startswith("space") else 18,
            "size": [canvas.sx, canvas.sy, canvas.sz],
            "total_blocks": sum(canvas.material_counts().values()),
            "materials": canvas.material_counts(),
            "nbt_file": sc_path.relative_to(ROOT).as_posix(),
            "license": "CC0-1.0",
            **({"assembly": P18_ASSEMBLY[sc_id]} if sc_id in P18_ASSEMBLY else {}),
        })

    print(
        f"Phase 17 space: +{len(P17_SPACE_SPECS)} structures, "
        f"+{len(P17_SPACE_LOOT_TABLES)} loot tables, "
        f"+{len(P17_SPACE_SCHEMATICS)} schematics; Phase 18: +{len(P18_SCHEMATICS)} schematics."
    )



if __name__ == "__main__":
    main()
