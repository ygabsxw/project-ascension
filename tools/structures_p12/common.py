#!/usr/bin/env python3
"""Shared architectural primitives, 1.21.1 Jigsaw helpers, and verified biome lists for Phase 12."""
from __future__ import annotations

import math
from nbt_lib import StructureCanvas, nbt_string

# =============================================================================
# VERIFIED BIOME TAG LISTS (100% cross-checked against dist/p3/dumps/biomes.json)
# =============================================================================

URBAN_FLAT_BIOMES = [
    "minecraft:plains",
    "minecraft:sunflower_plains",
    "minecraft:meadow",
    "regions_unexplored:clover_plains",
    "regions_unexplored:prairie",
    "regions_unexplored:grassland",
    "regions_unexplored:barley_fields",
]

RURAL_TEMPERATE_BIOMES = [
    "minecraft:forest",
    "minecraft:birch_forest",
    "minecraft:flower_forest",
    "minecraft:taiga",
    "minecraft:plains",
    "regions_unexplored:autumnal_maple_forest",
    "regions_unexplored:deciduous_forest",
    "regions_unexplored:maple_forest",
    "regions_unexplored:boreal_taiga",
]

INDUSTRIAL_OPEN_BIOMES = [
    "minecraft:plains",
    "minecraft:savanna",
    "minecraft:desert",
    "minecraft:badlands",
    "minecraft:windswept_hills",
    "regions_unexplored:prairie",
    "regions_unexplored:dry_bushland",
    "regions_unexplored:baobab_savanna",
    "regions_unexplored:joshua_desert",
]

MINING_HIGHLAND_BIOMES = [
    "minecraft:windswept_hills",
    "minecraft:windswept_gravelly_hills",
    "minecraft:stony_peaks",
    "minecraft:badlands",
    "minecraft:savanna_plateau",
    "minecraft:taiga",
    "regions_unexplored:arid_mountains",
    "regions_unexplored:highland_fields",
]

RIVER_VALLEY_BIOMES = [
    "minecraft:river",
    "regions_unexplored:cold_river",
    "regions_unexplored:ancient_delta",
    "minecraft:stony_shore",
]

DEEP_OCEAN_BIOMES = [
    "minecraft:deep_ocean",
    "minecraft:deep_cold_ocean",
    "minecraft:deep_lukewarm_ocean",
]

ALL_OCEAN_BIOMES = [
    "minecraft:deep_ocean",
    "minecraft:deep_cold_ocean",
    "minecraft:deep_lukewarm_ocean",
    "minecraft:ocean",
    "minecraft:cold_ocean",
    "minecraft:lukewarm_ocean",
    "minecraft:warm_ocean",
]

COASTAL_BIOMES = [
    "minecraft:beach",
    "minecraft:stony_shore",
    "minecraft:ocean",
    "minecraft:lukewarm_ocean",
    "regions_unexplored:grassy_beach",
    "regions_unexplored:gravel_beach",
    "regions_unexplored:chalk_cliffs",
]

GENESIS_TROPICAL_BIOMES = [
    "minecraft:jungle",
    "minecraft:sparse_jungle",
    "minecraft:bamboo_jungle",
    "minecraft:savanna",
    "minecraft:mangrove_swamp",
    "regions_unexplored:bayou",
    "regions_unexplored:eucalyptus_forest",
    "regions_unexplored:bamboo_forest",
    "regions_unexplored:baobab_savanna",
]

GENESIS_LAGOON_BIOMES = [
    "minecraft:beach",
    "minecraft:jungle",
    "minecraft:sparse_jungle",
    "minecraft:swamp",
    "minecraft:mangrove_swamp",
    "regions_unexplored:bayou",
    "regions_unexplored:ancient_delta",
]

LAUNCH_FLAT_BIOMES = [
    "minecraft:desert",
    "minecraft:savanna",
    "minecraft:plains",
    "minecraft:badlands",
    "regions_unexplored:joshua_desert",
    "regions_unexplored:prairie",
]

LUNAR_BIOMES = ["ad_astra:lunar_wastelands"]
VENUS_BIOMES = ["ad_astra:venus_wastelands", "ad_astra:infernal_venus_barrens"]
MERCURY_BIOMES = ["ad_astra:mercury_deltas"]
GLACIO_BIOMES = ["ad_astra:glacio_snowy_barrens", "ad_astra:glacio_ice_peaks"]
OUTER_PLANETS_BIOMES = [
    "adastraplanets:europa_ice_shell",
    "adastraplanets:titan_highlands",
    "adastraplanets:titan_dunes",
    "adastraplanets:enceladus_snow_plains",
    "adastraplanets:ganymede_grooved_terrain",
    "adastraplanets:callisto_craters",
    "adastraplanets:triton_polar_cap",
    "adastraplanets:pluto_heart",
    "adastraplanets:eris_mirror",
]


# =============================================================================
# JIGSAW & SAFE LOOT HELPERS
# =============================================================================

def place_jigsaw(
    c: StructureCanvas,
    x: int,
    y: int,
    z: int,
    orientation: str,
    name: str,
    target: str,
    pool: str,
    final_state: str = "minecraft:air",
    joint: str = "aligned",
):
    """Place a verified Minecraft 1.21.1 Jigsaw block with full BlockEntity NBT."""
    c.set(
        x,
        y,
        z,
        "minecraft:jigsaw",
        {"orientation": orientation},
        {
            "id": nbt_string("minecraft:jigsaw"),
            "name": nbt_string(name),
            "target": nbt_string(target),
            "pool": nbt_string(pool),
            "final_state": nbt_string(final_state),
            "joint": nbt_string(joint),
        },
    )


def place_safe_loot(
    c: StructureCanvas,
    x: int,
    y: int,
    z: int,
    loot_key: str,
    facing: str = "north",
    waterlogged: bool = False,
):
    """Place a Lootr-compatible chest and guarantee non-solid lid clearance at y+1."""
    table = loot_key if ":" in loot_key else f"ascension:chests/{loot_key}"
    c.set(
        x,
        y,
        z,
        "minecraft:chest",
        {"facing": facing, "type": "single", "waterlogged": "true" if waterlogged else "false"},
        {"id": nbt_string("minecraft:chest"), "LootTable": nbt_string(table)},
    )
    if y + 1 < c.sy:
        c.set(x, y + 1, z, "minecraft:water" if waterlogged else "minecraft:air")


# =============================================================================
# ARCHITECTURAL PRIMITIVES
# =============================================================================

def foundation(c: StructureCanvas, y_top: int, fill_block: str, surface_block: str, border_block: str | None = None):
    """Build a solid terrain-anchored foundation slab from y=0..y_top."""
    if y_top > 0:
        c.fill(0, 0, 0, c.sx - 1, y_top - 1, c.sz - 1, fill_block)
    c.fill(0, y_top, 0, c.sx - 1, y_top, c.sz - 1, surface_block)
    if border_block:
        c.fill(0, y_top, 0, c.sx - 1, y_top, 0, border_block)
        c.fill(0, y_top, c.sz - 1, c.sx - 1, y_top, c.sz - 1, border_block)
        c.fill(0, y_top, 0, 0, y_top, c.sz - 1, border_block)
        c.fill(c.sx - 1, y_top, 0, c.sx - 1, y_top, c.sz - 1, border_block)


def clear_above(c: StructureCanvas, y_start: int):
    """Fill y_start..sy-1 with explicit air so terrain overhang is carved cleanly."""
    if y_start < c.sy:
        c.fill(0, y_start, 0, c.sx - 1, c.sy - 1, c.sz - 1, "minecraft:air")


def framed_shell(
    c: StructureCanvas,
    x1: int,
    y1: int,
    z1: int,
    x2: int,
    y2: int,
    z2: int,
    wall: str,
    pillar: str,
    floor: str | None = None,
    roof: str | None = None,
):
    """Construct a building shell with corner/interval structural pillars and clean air interior."""
    c.hollow_box(x1, y1, z1, x2, y2, z2, wall, "minecraft:air")
    if floor:
        c.fill(x1, y1, z1, x2, y1, z2, floor)
    else:
        c.fill(x1 + 1, y1, z1 + 1, x2 - 1, y1, z2 - 1, "minecraft:air")
    if roof:
        c.fill(x1, y2, z1, x2, y2, z2, roof)
    for x in (x1, x2):
        for z in range(z1, z2 + 1, max(3, (z2 - z1) // 2 or 1)):
            c.fill(x, y1, z, x, y2, z, pillar)
        c.fill(x, y1, z2, x, y2, z2, pillar)
    for z in (z1, z2):
        for x in range(x1, x2 + 1, max(3, (x2 - x1) // 2 or 1)):
            c.fill(x, y1, z, x, y2, z, pillar)
        c.fill(x2, y1, z, x2, y2, z, pillar)


def ribbon_windows(c: StructureCanvas, x1: int, y1: int, z1: int, x2: int, y2: int, z2: int, glass: str = "minecraft:light_blue_stained_glass"):
    """Place horizontal ribbon glazing along a wall segment."""
    c.fill(x1, y1, z1, x2, y2, z2, glass)


def gable_roof(
    c: StructureCanvas,
    x1: int,
    z1: int,
    x2: int,
    z2: int,
    y_base: int,
    stair_block: str,
    slab_block: str,
    gable_wall: str,
    axis: str = "z",
):
    """Build a pitched gable roof running along Z (default) or X."""
    if axis == "z":
        half = (x2 - x1) // 2
        for step in range(half + 1):
            y = y_base + min(step, 4)
            lx = x1 + step
            rx = x2 - step
            if lx < rx:
                c.fill(lx, y, z1, lx, y, z2, stair_block, {"facing": "east", "half": "bottom", "shape": "straight", "waterlogged": "false"})
                c.fill(rx, y, z1, rx, y, z2, stair_block, {"facing": "west", "half": "bottom", "shape": "straight", "waterlogged": "false"})
                if y > y_base:
                    for gz in (z1 + 1, z2 - 1):
                        if z1 + 1 <= z2 - 1:
                            c.fill(lx + 1, y_base, gz, rx - 1, y - 1, gz, gable_wall)
            elif lx == rx:
                c.fill(lx, y, z1, lx, y, z2, slab_block, {"type": "bottom", "waterlogged": "false"})
    else:
        half = (z2 - z1) // 2
        for step in range(half + 1):
            y = y_base + min(step, 4)
            lz = z1 + step
            rz = z2 - step
            if lz < rz:
                c.fill(x1, y, lz, x2, y, lz, stair_block, {"facing": "south", "half": "bottom", "shape": "straight", "waterlogged": "false"})
                c.fill(x1, y, rz, x2, y, rz, stair_block, {"facing": "north", "half": "bottom", "shape": "straight", "waterlogged": "false"})
                if y > y_base:
                    for gx in (x1 + 1, x2 - 1):
                        if x1 + 1 <= x2 - 1:
                            c.fill(gx, y_base, lz + 1, gx, y - 1, rz - 1, gable_wall)
            elif lz == rz:
                c.fill(x1, y, lz, x2, y, lz, slab_block, {"type": "bottom", "waterlogged": "false"})


def dome_shell(
    c: StructureCanvas,
    cx: int,
    cy: int,
    cz: int,
    rx: int,
    ry: int,
    rz: int,
    glass: str,
    rib: str,
    clear_interior: bool = True,
    breach: bool = False,
):
    """Build a ribbed semi-ellipsoid dome centered at (cx, cy, cz) extending y = cy..cy+ry."""
    for dx in range(-rx, rx + 1):
        for dy in range(0, ry + 1):
            for dz in range(-rz, rz + 1):
                x, y, z = cx + dx, cy + dy, cz + dz
                if not (0 <= x < c.sx and 0 <= y < c.sy and 0 <= z < c.sz):
                    continue
                norm = (dx / max(1, rx)) ** 2 + (dy / max(1, ry)) ** 2 + (dz / max(1, rz)) ** 2
                if norm <= 1.06:
                    if breach and dx >= 2 and dy >= ry // 2 and dz >= 1 and norm >= 0.68:
                        c.set(x, y, z, "minecraft:air")
                    elif norm >= 0.76:
                        is_rib = dx == 0 or dz == 0 or abs(dx) == abs(dz) or dy == 0
                        c.set(x, y, z, rib if is_rib else glass)
                    elif clear_interior and dy > 0:
                        c.set(x, y, z, "minecraft:air")


def cylinder(
    c: StructureCanvas,
    cx: int,
    y1: int,
    y2: int,
    cz: int,
    radius: int,
    wall: str,
    band: str | None = None,
    cap: str | None = None,
    hollow: bool = True,
):
    """Build a vertical cylindrical tank, silo, or tower."""
    r2_outer = radius * radius + radius * 0.55
    r2_inner = max(0.0, (radius - 1) * (radius - 1) + (radius - 1) * 0.35)
    for y in range(y1, y2 + 1):
        mat = band if (band and (y - y1) in (1, max(1, (y2 - y1) - 1))) else wall
        for dx in range(-radius, radius + 1):
            for dz in range(-radius, radius + 1):
                x, z = cx + dx, cz + dz
                if not (0 <= x < c.sx and 0 <= y < c.sy and 0 <= z < c.sz):
                    continue
                d2 = dx * dx + dz * dz
                if d2 <= r2_outer:
                    if y == y2 and cap:
                        c.set(x, y, z, cap)
                    elif not hollow or d2 > r2_inner or y == y1:
                        c.set(x, y, z, mat)
                    else:
                        c.set(x, y, z, "minecraft:air")


def cooling_tower(
    c: StructureCanvas,
    cx: int,
    y1: int,
    y2: int,
    cz: int,
    r_base: int,
    r_waist: int,
    r_top: int,
    wall: str = "minecraft:light_gray_concrete",
    rim: str = "minecraft:white_concrete",
):
    """Build an iconic hyperboloid concrete cooling tower (100% scenic, breathable open interior)."""
    h = max(1, y2 - y1)
    for dy in range(h + 1):
        t = dy / h
        # Waist at t = 0.65
        if t <= 0.65:
            u = (0.65 - t) / 0.65
            rad = r_waist + (r_base - r_waist) * (u * u)
        else:
            u = (t - 0.65) / 0.35
            rad = r_waist + (r_top - r_waist) * (u * u)
        ro2 = (rad + 0.45) ** 2
        ri2 = max(0.0, (rad - 0.65) ** 2)
        y = y1 + dy
        for dx in range(-r_base - 1, r_base + 2):
            for dz in range(-r_base - 1, r_base + 2):
                x, z = cx + dx, cz + dz
                if not (0 <= x < c.sx and 0 <= y < c.sy and 0 <= z < c.sz):
                    continue
                d2 = dx * dx + dz * dz
                if d2 <= ro2:
                    if dy == 0 and (dx + dz) % 2 == 0 and d2 >= ri2:
                        # Air intake diagonal struts at base
                        c.set(x, y, z, "minecraft:polished_deepslate")
                    elif dy == 0 and d2 >= ri2:
                        c.set(x, y, z, "minecraft:air")
                    elif d2 >= ri2:
                        c.set(x, y, z, rim if dy in (h, h - 1) else wall)
                    elif dy > 0:
                        c.set(x, y, z, "minecraft:air")


def ladder_column(c: StructureCanvas, x: int, y1: int, y2: int, z: int, backing_dx: int, backing_dz: int, facing: str, backing_block: str = "minecraft:polished_deepslate"):
    """Place a supported vertical ladder with solid backing blocks so no ladder ever floats."""
    for y in range(y1, y2 + 1):
        c.set(x + backing_dx, y, z + backing_dz, backing_block)
        c.set(x, y, z, "minecraft:ladder", {"facing": facing, "waterlogged": "false"})


def streetlamp(c: StructureCanvas, x: int, y_ground: int, z: int, arm_dx: int = 0, arm_dz: int = 0):
    """Modern urban streetlamp with stone base, iron-bar pole, arm and hanging lantern."""
    c.set(x, y_ground + 1, z, "minecraft:stone_brick_wall")
    c.fill(x, y_ground + 2, z, x, y_ground + 4, z, "minecraft:iron_bars")
    c.set(x, y_ground + 5, z, "minecraft:smooth_stone_slab", {"type": "bottom", "waterlogged": "false"})
    if arm_dx or arm_dz:
        lx, lz = x + arm_dx, z + arm_dz
        if 0 <= lx < c.sx and 0 <= lz < c.sz:
            c.set(lx, y_ground + 5, lz, "minecraft:smooth_stone_slab", {"type": "top", "waterlogged": "false"})
            c.place_lantern(lx, y_ground + 4, lz, hanging=True)
    else:
        c.set(x, y_ground + 5, z, "minecraft:sea_lantern")


def space_bunk(c: StructureCanvas, x: int, y: int, z: int, color: str = "cyan"):
    """Non-exploding scenic wool bunk safe in Moon, Mars, Venus, Mercury, Glacio and outer moons."""
    c.fill(x, y, z, x + 1, y, z, f"minecraft:{color}_wool")
    c.set(x, y, z, "minecraft:white_wool")
    c.fill(x, y + 2, z, x + 1, y + 2, z, f"minecraft:{color}_wool")
    c.set(x, y + 2, z, "minecraft:white_wool")
    c.fill(x + 2, y, z, x + 2, y + 2, z, "minecraft:iron_bars")
