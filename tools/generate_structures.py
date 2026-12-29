#!/usr/bin/env python3
"""Deterministic Phase 6 Structure & Schematic Generator for Project Ascension (0.6.0).

Generates 100% original (CC0-1.0 / Project Ascension internal) assets:
- 10 worldgen structures across Land (4), Ocean (2), Genesis (2), Space (2) in pack/kubejs/data/ascension/:
  - structure/<id>.nbt (1.21.1 gzipped Structure Template NBT, DataVersion 3955)
  - worldgen/structure/<id>.json
  - worldgen/structure_set/<id>.json
  - worldgen/template_pool/<id>.json
  - tags/worldgen/biome/has_structure/<id>.json
  - loot_table/chests/structure_<id>.json
- 5 player-facing Create Schematicannon blueprints in pack/schematics/*.nbt (pure safe static blocks)
- Asset/license/material manifest in pack/structures/manifest.json
"""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from nbt_lib import StructureCanvas, write_gzip_nbt

PACK = ROOT / "pack"
DATA = PACK / "kubejs" / "data" / "ascension"
SCHEMATICS = PACK / "schematics"


def write_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


# =============================================================================
# 10 ORIGINAL WORLDGEN STRUCTURES (TERRA, MAR, GENESIS, ESPAÇO)
# =============================================================================

def build_field_lab() -> StructureCanvas:
    """11x7x9 — Laboratório de Campo (Terra): fundação de pedra, paredes quartzo/tijolo, claraboia, interior acessível."""
    c = StructureCanvas(11, 7, 9, fill_air=True)
    # Foundation + floor
    c.fill(0, 0, 0, 10, 0, 8, "minecraft:stone_bricks")
    c.fill(1, 0, 1, 9, 0, 7, "minecraft:polished_andesite")
    # Walls
    c.hollow_box(1, 1, 1, 9, 4, 7, "minecraft:smooth_quartz", "minecraft:air")
    # Corner pillars
    for x in (1, 9):
        for z in (1, 7):
            c.fill(x, 1, z, x, 5, z, "minecraft:deepslate_bricks")
    # Roof with skylight
    c.fill(0, 5, 0, 10, 5, 8, "minecraft:deepslate_brick_slab", {"type": "bottom", "waterlogged": "false"})
    c.fill(2, 5, 2, 8, 5, 6, "minecraft:smooth_stone")
    c.fill(4, 5, 3, 6, 5, 5, "minecraft:glass")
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
    return c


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
    # Gabled roof covering whole depot
    c.fill(0, 6, 1, 14, 6, 7, "minecraft:dark_oak_slab", {"type": "bottom", "waterlogged": "false"})
    c.fill(1, 7, 2, 13, 7, 6, "minecraft:dark_oak_slab", {"type": "bottom", "waterlogged": "false"})
    # Interior & platform details
    c.set(2, 2, 2, "minecraft:crafting_table")
    c.set(6, 2, 2, "minecraft:barrel", {"facing": "up", "open": "false"})
    c.place_loot_chest(5, 2, 2, "ascension:chests/structure_rail_depot", facing="south")
    c.set(11, 2, 3, "create:andesite_casing")
    c.set(12, 2, 3, "minecraft:barrel", {"facing": "up", "open": "false"})
    c.place_lantern(4, 4, 3, hanging=True)
    c.place_lantern(10, 5, 6, hanging=True)
    c.place_lantern(13, 5, 6, hanging=True)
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
    c.fill(5, 7, 5, 7, 7, 7, "minecraft:sea_lantern")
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
    return c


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
    c.set(6, 5, 12, "minecraft:air")  # boat docking access
    # Control cabin (x=1..6, z=1..6, y=5..8)
    c.hollow_box(1, 5, 1, 6, 8, 6, "minecraft:white_concrete", "minecraft:air")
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
    return c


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
    c.fill(6, 5, 11, 8, 6, 11, "minecraft:glass")
    # Ladder access on exterior south wall
    for y in range(1, 5):
        c.set(7, y, 14, "minecraft:ladder", {"facing": "south", "waterlogged": "false"})
    c.set(7, 4, 14, "minecraft:air")
    c.place_loot_chest(6, 5, 13, "ascension:chests/structure_genesis_paddock", facing="north")
    c.set(8, 5, 13, "minecraft:barrel", {"facing": "up", "open": "false"})
    c.place_lantern(7, 6, 12, hanging=True)
    return c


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
    return c


def build_mars_colony_outpost() -> StructureCanvas:
    """13x8x13 — Posto Colonial Marciano (ad_astra:mars): módulo pressurizado, câmara de ar, estufa e suprimentos."""
    c = StructureCanvas(13, 8, 13, fill_air=True)
    # Martian foundation pad
    c.fill(0, 0, 0, 12, 0, 12, "ad_astra:mars_stone")
    c.fill(1, 0, 1, 11, 0, 11, "ad_astra:steel_block")
    # White pressurized habitat module
    c.hollow_box(1, 1, 1, 11, 6, 11, "minecraft:white_concrete", "minecraft:air")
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
    c.set(5, 2, 10, "minecraft:stone_button", {"face": "wall", "facing": "east", "powered": "false"})
    c.set(5, 2, 8, "minecraft:stone_button", {"face": "wall", "facing": "north", "powered": "false"})
    # Interior hydroponic planter box + lab table + loot
    c.fill(2, 1, 2, 4, 1, 4, "minecraft:dirt")
    c.fill(2, 2, 2, 4, 2, 4, "minecraft:wheat", {"age": "7"})
    c.set(3, 5, 3, "minecraft:glowstone")
    c.set(9, 1, 2, "minecraft:crafting_table")
    c.set(10, 1, 2, "minecraft:barrel", {"facing": "up", "open": "false"})
    c.place_loot_chest(9, 1, 5, "ascension:chests/structure_mars_outpost", facing="west")
    c.set(9, 5, 5, "minecraft:glowstone")
    return c


# =============================================================================
# 5 CREATE SCHEMATICANNON BLUEPRINTS (SAFE STATIC BLOCKS ONLY!)
# =============================================================================

def build_schematic_starter_house() -> StructureCanvas:
    """9x7x9 — Casa Starter (Era I, 100% vanilla)."""
    c = StructureCanvas(9, 7, 9, fill_air=False)
    c.fill(0, 0, 0, 8, 0, 8, "minecraft:cobblestone")
    c.fill(1, 0, 1, 7, 0, 7, "minecraft:oak_planks")
    c.hollow_box(1, 1, 1, 7, 4, 7, "minecraft:oak_planks", None)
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
    c.place_lantern(4, 4, 4, hanging=True)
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
    return c


def build_schematic_research_lab() -> StructureCanvas:
    """13x7x11 — Laboratório Científico para Projeto Genesis ou Química."""
    c = StructureCanvas(13, 7, 11, fill_air=False)
    c.fill(0, 0, 0, 12, 0, 10, "minecraft:polished_andesite")
    c.hollow_box(1, 1, 1, 11, 5, 9, "minecraft:white_concrete", None)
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

GENESIS_BIOMES = [
    "minecraft:jungle",
    "minecraft:sparse_jungle",
    "minecraft:bamboo_jungle",
    "minecraft:desert",
    "minecraft:savanna",
    "minecraft:plains",
    "regions_unexplored:bamboo_forest",
    "regions_unexplored:baobab_savanna",
    "regions_unexplored:bayou",
    "regions_unexplored:prairie",
]


def main():
    worldgen_specs = [
        # (id, category, title_pt, builder, biomes, heightmap, start_y, terrain_adaptation, spacing, separation, salt, loot_key)
        ("field_lab", "terra", "Laboratório de Campo", build_field_lab, OVERWORLD_LAND_BIOMES, "WORLD_SURFACE_WG", 0, "beard_thin", 34, 14, 160101, "structure_field_lab"),
        ("industrial_bunker", "terra", "Bunker Industrial", build_industrial_bunker, OVERWORLD_LAND_BIOMES, "WORLD_SURFACE_WG", -3, "beard_box", 42, 18, 160102, "structure_industrial_bunker"),
        ("aeronautics_hangar", "terra", "Hangar de Aeronaves", build_aeronautics_hangar, OVERWORLD_LAND_BIOMES, "WORLD_SURFACE_WG", 0, "beard_thin", 46, 20, 160103, "structure_aeronautics_hangar"),
        ("rail_depot", "terra", "Estação Ferroviária Antiga", build_rail_depot, OVERWORLD_LAND_BIOMES, "WORLD_SURFACE_WG", 0, "beard_thin", 44, 18, 160104, "structure_rail_depot"),
        ("abyssal_research_station", "mar", "Estação de Pesquisa Abissal", build_abyssal_research_station, OCEAN_DEEP_BIOMES, "OCEAN_FLOOR_WG", 0, "beard_box", 40, 16, 160201, "structure_abyssal_station"),
        ("ocean_platform", "mar", "Plataforma Oceânica de Sondagem", build_ocean_platform, OCEAN_DEEP_BIOMES, "WORLD_SURFACE_WG", -4, "none", 44, 18, 160202, "structure_ocean_platform"),
        ("genesis_digsite_lab", "genesis", "Sítio de Escavação & Laboratório Genesis", build_genesis_digsite_lab, GENESIS_BIOMES, "WORLD_SURFACE_WG", -1, "beard_thin", 38, 16, 160301, "structure_genesis_lab"),
        ("genesis_research_paddock", "genesis", "Recinto de Pesquisa Genesis", build_genesis_research_paddock, GENESIS_BIOMES, "WORLD_SURFACE_WG", 0, "beard_thin", 46, 20, 160302, "structure_genesis_paddock"),
        ("lunar_crashed_probe", "espaco", "Sonda Lunar Caída", build_lunar_crashed_probe, ["ad_astra:lunar_wastelands"], "WORLD_SURFACE_WG", -1, "beard_thin", 26, 10, 160401, "structure_lunar_probe"),
        ("mars_colony_outpost", "espaco", "Posto Colonial Marciano", build_mars_colony_outpost, ["ad_astra:martian_wastelands", "ad_astra:martian_canyon_creek", "ad_astra:martian_polar_caps"], "WORLD_SURFACE_WG", 0, "beard_thin", 30, 12, 160402, "structure_mars_outpost"),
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

    # 1. Write loot tables
    for lkey, ldata in LOOT_TABLES.items():
        write_json(DATA / "loot_table" / "chests" / f"{lkey}.json", ldata)

    # 2. Write 10 worldgen structures (NBT + template_pool + structure + structure_set + biome tag)
    for sid, cat, title, builder, biomes, heightmap, start_y, adapt, spacing, sep, salt, lkey in worldgen_specs:
        canvas = builder()
        nbt_path = DATA / "structure" / f"{sid}.nbt"
        write_gzip_nbt(nbt_path, canvas.to_nbt())

        # Biome tag (all entries marked optional=false for verified real biomes)
        write_json(
            DATA / "tags" / "worldgen" / "biome" / "has_structure" / f"{sid}.json",
            {"replace": False, "values": biomes},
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
                "size": 1,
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
            "blocks_non_air": sum(canvas.material_counts().values()),
            "biomes": biomes,
            "heightmap": heightmap,
            "loot_table": f"ascension:chests/{lkey}",
            "nbt_file": nbt_path.relative_to(ROOT).as_posix(),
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

    write_json(PACK / "structures" / "manifest.json", manifest)
    print(
        f"Generated Phase 6 structures: {len(worldgen_specs)} worldgen structures, "
        f"{len(LOOT_TABLES)} structure loot tables, {len(schematic_specs)} Create schematics, "
        f"and pack/structures/manifest.json."
    )


if __name__ == "__main__":
    main()
