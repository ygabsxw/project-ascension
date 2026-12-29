#!/usr/bin/env python3
"""Architecture kit for Phase 12 structures and schematics.

The kit turns the low-level StructureCanvas into building tools with real depth:
  * block states as tuples, with safe placement and protected cells;
  * styles (palettes) that use the decoration mods of the Core profile;
  * Building: massing, recessed windows, pilasters, bands, cornices, parapets,
    roofs, entrances and switchback staircases;
  * landscaping: trees, shrubs, flowers, hedges, lamps, benches and paving;
  * props: car and truck wrecks, crates, pipes, tanks and signage;
  * finishing passes: connect fences/panes/walls, weather ruins, reclaim by nature.

All IDs and properties are checked by tools/structures_p12/vistoria.py against the
blockstates shipped in the installed JARs (dist/p12/blockstates.json).
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass, field, replace

from nbt_lib import StructureCanvas, nbt_string

AIR = "minecraft:air"
H4 = ("north", "east", "south", "west")
VEC = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}
OPP = {"north": "south", "south": "north", "east": "west", "west": "east", "up": "down", "down": "up"}
CW = {"north": "east", "east": "south", "south": "west", "west": "north"}
CCW = {v: k for k, v in CW.items()}


# =============================================================================
# States and safe placement
# =============================================================================

def S(name: str, **props) -> tuple[str, dict]:
    """Block state tuple. Booleans become 'true'/'false'."""
    return (name, {k: (str(v).lower() if isinstance(v, bool) else str(v)) for k, v in props.items()})


def as_state(state) -> tuple[str, dict]:
    if isinstance(state, str):
        return (state, {})
    return state


def protected(c: StructureCanvas) -> set:
    if not hasattr(c, "protected"):
        c.protected = set()
    return c.protected


def protect(c: StructureCanvas, *cells):
    protected(c).update(cells)


def inb(c, x, y, z) -> bool:
    return 0 <= x < c.sx and 0 <= y < c.sy and 0 <= z < c.sz


def put(c: StructureCanvas, x, y, z, state, nbt=None, keep=False):
    """Place a block if inside the canvas. keep=True only fills empty or air cells."""
    if not inb(c, x, y, z):
        return False
    if keep:
        cur = c.blocks.get((x, y, z))
        if cur is not None and cur[0] != AIR:
            return False
    name, props = as_state(state)
    c.set(x, y, z, name, props, nbt)
    return True


def get(c, x, y, z) -> str:
    v = c.blocks.get((x, y, z))
    return v[0] if v else AIR


def get_props(c, x, y, z) -> dict:
    v = c.blocks.get((x, y, z))
    return dict(v[1]) if v else {}


def is_air(c, x, y, z) -> bool:
    return get(c, x, y, z) in (AIR, "minecraft:cave_air")


def fill(c, x1, y1, z1, x2, y2, z2, state, keep=False):
    name, props = as_state(state)
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for y in range(min(y1, y2), max(y1, y2) + 1):
            for z in range(min(z1, z2), max(z1, z2) + 1):
                if inb(c, x, y, z):
                    if keep and not is_air(c, x, y, z):
                        continue
                    c.set(x, y, z, name, props)


def ring(c, x1, y, z1, x2, z2, state):
    """One horizontal rectangle outline."""
    fill(c, x1, y, z1, x2, y, z1, state)
    fill(c, x1, y, z2, x2, y, z2, state)
    fill(c, x1, y, z1, x1, y, z2, state)
    fill(c, x2, y, z1, x2, y, z2, state)


def walls(c, x1, y1, z1, x2, y2, z2, state):
    for y in range(y1, y2 + 1):
        ring(c, x1, y, z1, x2, z2, state)


def clear(c, x1, y1, z1, x2, y2, z2):
    fill(c, x1, y1, z1, x2, y2, z2, AIR)


def stair(block: str, facing: str, half="bottom", shape="straight"):
    return S(block, facing=facing, half=half, shape=shape, waterlogged=False)


def slab(block: str, kind="bottom"):
    return S(block, type=kind, waterlogged=False)


def door(c, x, y, z, block, facing, hinge="left"):
    put(c, x, y, z, S(block, facing=facing, half="lower", hinge=hinge, open=False, powered=False))
    put(c, x, y + 1, z, S(block, facing=facing, half="upper", hinge=hinge, open=False, powered=False))
    protect(c, (x, y, z), (x, y + 1, z))


def double_door(c, x, y, z, block, facing, axis_dx, axis_dz):
    """Two doors side by side; (axis_dx, axis_dz) points from the left leaf to the right leaf."""
    door(c, x, y, z, block, facing, "left")
    door(c, x + axis_dx, y, z + axis_dz, block, facing, "right")


def trapdoor(block, facing, half="bottom", open_=False):
    return S(block, facing=facing, half=half, open=open_, powered=False, waterlogged=False)


def lantern(hanging=False, soul=False):
    return S("minecraft:soul_lantern" if soul else "minecraft:lantern", hanging=hanging, waterlogged=False)


def loot(c, x, y, z, table, facing="north", barrel=False, waterlogged=False):
    """Loot container with a clear lid. Lootr converts vanilla chests and barrels per player."""
    table = table if ":" in table else f"ascension:chests/{table}"
    if barrel:
        put(c, x, y, z, S("minecraft:barrel", facing="up", open=False),
            {"id": nbt_string("minecraft:barrel"), "LootTable": nbt_string(table)})
    else:
        put(c, x, y, z, S("minecraft:chest", facing=facing, type="single", waterlogged=waterlogged),
            {"id": nbt_string("minecraft:chest"), "LootTable": nbt_string(table)})
        if y + 1 < c.sy and get(c, x, y + 1, z) not in (AIR,) and not get(c, x, y + 1, z).endswith(("_carpet", "_slab")):
            put(c, x, y + 1, z, "minecraft:water" if waterlogged else AIR)
    protect(c, (x, y, z), (x, y + 1, z))


# =============================================================================
# Styles
# =============================================================================

@dataclass
class Style:
    """Material set for one architectural identity."""
    wall: str
    accent: str            # second wall material, used in bands and alternate floors
    pilaster: str          # corner and bay columns
    base: str              # plinth course (block with _slab/_stairs variants or plain)
    base_slab: str
    trim_slab: str         # floor bands and sills
    cornice: str           # stairs block for the cornice (upside-down)
    parapet: str           # block or wall on the roof edge
    floor: str
    ceiling: str
    roof: str              # flat roof deck
    interior: str          # partition walls
    door: str
    glass: str             # pane block for windows
    window: str = "pane"   # "pane" or an mcwwindows *_window id
    light: tuple = ("minecraft:lantern", {"hanging": "true", "waterlogged": "false"})
    lobby_floor: str | None = None
    roof_pitch: str | None = None   # mcwroofs base name, e.g. "mcwroofs:gray_concrete"
    sill: str | None = None
    furniture_wood: str = "oak"
    rug: str = "gray"
    ledges: bool = False   # slab ledges on the relief ring at every floor line

    def with_(self, **kw):
        return replace(self, **kw)


CEILING_LIGHT_MODERN = S("refurbished_furniture:light_ceiling_light", face="ceiling", facing="north", powered=True)
CEILING_LIGHT_OFF = S("refurbished_furniture:dark_ceiling_light", face="ceiling", facing="north", powered=False)

MODERN_OFFICE = Style(
    wall="minecraft:light_gray_concrete", accent="minecraft:gray_concrete", pilaster="minecraft:smooth_stone",
    base="minecraft:polished_andesite", base_slab="minecraft:polished_andesite_slab",
    trim_slab="minecraft:smooth_stone_slab", cornice="minecraft:polished_andesite_stairs",
    parapet="minecraft:polished_andesite_wall" if False else "minecraft:andesite_wall",
    floor="minecraft:polished_andesite", ceiling="minecraft:smooth_stone", roof="minecraft:gray_concrete",
    interior="minecraft:white_concrete", door="mcwdoors:metal_windowed_door", glass="minecraft:light_blue_stained_glass_pane",
    light=CEILING_LIGHT_MODERN, lobby_floor="minecraft:polished_diorite", furniture_wood="birch", rug="light_gray")

CIVIC_STONE = Style(
    wall="minecraft:smooth_sandstone", accent="minecraft:cut_sandstone", pilaster="minecraft:chiseled_sandstone",
    base="minecraft:stone_bricks", base_slab="minecraft:stone_brick_slab", trim_slab="minecraft:smooth_sandstone_slab",
    cornice="minecraft:smooth_sandstone_stairs", parapet="minecraft:sandstone_wall",
    floor="minecraft:dark_oak_planks", ceiling="minecraft:smooth_sandstone", roof="minecraft:smooth_stone",
    interior="minecraft:smooth_sandstone", door="mcwdoors:dark_oak_classic_door", glass="minecraft:glass_pane",
    window="mcwwindows:sandstone_window", light=S("mcwlights:iron_chandelier"), lobby_floor="minecraft:polished_diorite",
    furniture_wood="dark_oak", rug="red")

BRICK_TOWNHOUSE = Style(
    wall="minecraft:bricks", accent="immersiveengineering:clinker_brick", pilaster="minecraft:stone_bricks",
    base="minecraft:stone_bricks", base_slab="minecraft:stone_brick_slab", trim_slab="minecraft:stone_brick_slab",
    cornice="minecraft:stone_brick_stairs", parapet="minecraft:brick_wall", floor="minecraft:spruce_planks",
    ceiling="minecraft:spruce_planks", roof="minecraft:gray_concrete", interior="minecraft:white_terracotta",
    door="mcwdoors:spruce_classic_door", glass="minecraft:glass_pane", window="mcwwindows:bricks_window",
    light=S("mcwlights:white_ceiling_light", lit=True, part="base"), furniture_wood="spruce", rug="brown")

HOSPITAL_WHITE = Style(
    wall="minecraft:white_concrete", accent="minecraft:light_blue_terracotta", pilaster="minecraft:smooth_quartz",
    base="minecraft:polished_andesite", base_slab="minecraft:polished_andesite_slab", trim_slab="minecraft:smooth_quartz_slab",
    cornice="minecraft:smooth_quartz_stairs", parapet="minecraft:diorite_wall", floor="minecraft:smooth_quartz",
    ceiling="minecraft:smooth_quartz", roof="minecraft:light_gray_concrete", interior="minecraft:white_concrete",
    door="mcwdoors:metal_hospital_door", glass="minecraft:light_blue_stained_glass_pane", light=CEILING_LIGHT_MODERN,
    lobby_floor="minecraft:polished_diorite", furniture_wood="birch", rug="light_blue")

INDUSTRIAL_STEEL = Style(
    wall="immersiveengineering:sheetmetal_steel", accent="immersiveengineering:sheetmetal_colored_yellow",
    pilaster="immersiveengineering:steel_scaffolding_standard", base="immersiveengineering:concrete",
    base_slab="immersiveengineering:slab_concrete", trim_slab="minecraft:smooth_stone_slab",
    cornice="minecraft:polished_deepslate_stairs", parapet="minecraft:polished_deepslate_wall",
    floor="immersiveengineering:concrete", ceiling="immersiveengineering:sheetmetal_steel",
    roof="immersiveengineering:sheetmetal_iron", interior="minecraft:gray_concrete", door="mcwdoors:metal_warning_door",
    glass="minecraft:glass_pane", window="mcwwindows:metal_window", light=S("createdeco:yellow_industrial_iron_lamp",
                                                                              facing="down", inverted=False, lit=True, waterlogged=False),
    furniture_wood="spruce", rug="gray")

LAB_CLEAN = Style(
    wall="minecraft:white_concrete", accent="minecraft:cyan_terracotta", pilaster="minecraft:light_gray_concrete",
    base="minecraft:polished_deepslate", base_slab="minecraft:polished_deepslate_slab", trim_slab="minecraft:smooth_quartz_slab",
    cornice="minecraft:polished_deepslate_stairs", parapet="minecraft:polished_deepslate_wall", floor="minecraft:smooth_quartz",
    ceiling="minecraft:white_concrete", roof="minecraft:light_gray_concrete", interior="minecraft:white_concrete",
    door="mcwdoors:metal_windowed_door", glass="minecraft:cyan_stained_glass_pane", light=CEILING_LIGHT_MODERN,
    furniture_wood="birch", rug="cyan")

TIMBER_MEDIEVAL = Style(
    wall="supplementaries:daub", accent="supplementaries:daub_frame", pilaster="minecraft:stripped_spruce_log",
    base="minecraft:cobblestone", base_slab="minecraft:cobblestone_slab", trim_slab="minecraft:spruce_slab",
    cornice="minecraft:spruce_stairs", parapet="minecraft:cobblestone_wall", floor="minecraft:spruce_planks",
    ceiling="minecraft:spruce_planks", roof="minecraft:spruce_planks", interior="supplementaries:daub",
    door="mcwdoors:spruce_barn_door", glass="minecraft:glass_pane", window="mcwwindows:spruce_window",
    light=S("minecraft:lantern", hanging=True, waterlogged=False), roof_pitch="mcwroofs:spruce",
    furniture_wood="spruce", rug="brown")

TROPICAL_PARK = Style(
    wall="minecraft:stripped_jungle_wood", accent="minecraft:jungle_planks", pilaster="minecraft:jungle_log",
    base="minecraft:mossy_stone_bricks", base_slab="minecraft:mossy_stone_brick_slab", trim_slab="minecraft:jungle_slab",
    cornice="minecraft:jungle_stairs", parapet="minecraft:jungle_fence", floor="minecraft:stripped_bamboo_block",
    ceiling="minecraft:bamboo_planks", roof="minecraft:bamboo_mosaic", interior="minecraft:bamboo_planks",
    door="mcwdoors:jungle_tropical_door", glass="minecraft:glass_pane", window="mcwwindows:jungle_window",
    light=S("mcwlights:jungle_ceiling_fan_light", lit=True), roof_pitch="mcwroofs:jungle", furniture_wood="jungle", rug="green")

SPACE_HAB = Style(
    wall="ad_astra:iron_plating", accent="ad_astra:iron_panel", pilaster="ad_astra:iron_pillar",
    base="ad_astra:iron_factory_block", base_slab="ad_astra:iron_plating_slab", trim_slab="ad_astra:iron_plating_slab",
    cornice="ad_astra:iron_plating_stairs", parapet="ad_astra:iron_plating_slab", floor="ad_astra:iron_plateblock",
    ceiling="ad_astra:iron_panel", roof="ad_astra:iron_plating", interior="minecraft:white_concrete",
    door="ad_astra:iron_sliding_door", glass="jurassicreborn:clear_glass_pane", light=S("ad_astra:small_white_industrial_lamp",
                                                                                       face="ceiling", facing="north", waterlogged=False),
    furniture_wood="birch", rug="light_gray")

OCEAN_ATLANTEAN = Style(
    wall="minecraft:prismarine_bricks", accent="minecraft:dark_prismarine", pilaster="minecraft:quartz_pillar",
    base="minecraft:dark_prismarine", base_slab="minecraft:dark_prismarine_slab", trim_slab="minecraft:prismarine_brick_slab",
    cornice="minecraft:prismarine_brick_stairs", parapet="minecraft:prismarine_wall", floor="minecraft:dark_prismarine",
    ceiling="minecraft:prismarine_bricks", roof="minecraft:prismarine_bricks", interior="minecraft:prismarine_bricks",
    door="mcwdoors:metal_reinforced_door", glass="minecraft:cyan_stained_glass_pane",
    light=S("minecraft:sea_lantern"), furniture_wood="dark_oak", rug="cyan")

STYLES = dict(modern=MODERN_OFFICE, civic=CIVIC_STONE, brick=BRICK_TOWNHOUSE, hospital=HOSPITAL_WHITE,
              industrial=INDUSTRIAL_STEEL, lab=LAB_CLEAN, timber=TIMBER_MEDIEVAL, tropical=TROPICAL_PARK,
              space=SPACE_HAB, atlantean=OCEAN_ATLANTEAN)


# =============================================================================
# Windows
# =============================================================================

def window_column(c, x, y, z, h, style: Style, plane_axis: str):
    """Fill a window opening of height h at one column. plane_axis 'x' = wall runs along X."""
    if style.window == "pane":
        for dy in range(h):
            put(c, x, y + dy, z, style.glass)
        return
    facing = "north" if plane_axis == "x" else "east"
    parts = {1: ["base"], 2: ["bottom", "top"], 3: ["bottom", "middle", "top"]}.get(h, ["bottom"] + ["middle"] * (h - 2) + ["top"])
    for dy, part in enumerate(parts):
        put(c, x, y + dy, z, S(style.window, facing=facing, part=part, waterlogged=False))


# =============================================================================
# Building
# =============================================================================

class Building:
    """A multi-storey block with a 1-block relief ring for facade depth.

    Footprint x1..x2 / z1..z2 is inclusive. The outer ring hosts pilasters, sills,
    bands, the plinth and the cornice; walls stand one block inside.
    g is the ground level: the ground-floor slab sits at g, feet at g + 1.
    """

    def __init__(self, c, x1, z1, x2, z2, g, floors, fh, style: Style, rng: random.Random, relief=True, bay=4):
        self.c, self.style, self.rng = c, style, rng
        self.x1, self.z1, self.x2, self.z2 = x1, z1, x2, z2
        r = 1 if relief else 0
        self.wx1, self.wz1, self.wx2, self.wz2 = x1 + r, z1 + r, x2 - r, z2 - r
        self.relief = relief
        self.g, self.floors, self.fh, self.bay = g, floors, fh, bay
        self.top = g + floors * fh
        self.entrances: list[tuple[str, int, int]] = []
        self.openings: set = set()

    # --- helpers
    def fy(self, i):
        return self.g + i * self.fh

    def side_cells(self, side):
        """Wall-plane cells along one side, excluding the corners: yields (x, z)."""
        if side in ("north", "south"):
            z = self.wz1 if side == "north" else self.wz2
            return [(x, z) for x in range(self.wx1 + 1, self.wx2)]
        x = self.wx1 if side == "west" else self.wx2
        return [(x, z) for z in range(self.wz1 + 1, self.wz2)]

    def outer(self, x, z, side):
        dx, dz = VEC[side]
        return x + dx, z + dz

    def bays(self, side):
        cells = self.side_cells(side)
        n = len(cells)
        # pilaster positions spread evenly with spacing close to self.bay
        count = max(1, round((n + 1) / self.bay))
        step = (n + 1) / count
        pil = {round(step * k) - 1 for k in range(1, count)}
        return cells, pil

    # --- shell
    def shell(self, ground_accent=True, bands=True):
        c, s = self.c, self.style
        fill(c, self.wx1, self.g + 1, self.wz1, self.wx2, self.top - 1, self.wz2, AIR)
        for y in range(self.g, self.top + 1):
            ring(c, self.wx1, y, self.wz1, self.wx2, self.wz2, s.wall)
        for i in range(self.floors):
            fl = s.lobby_floor if (i == 0 and s.lobby_floor) else s.floor
            fill(c, self.wx1 + 1, self.fy(i), self.wz1 + 1, self.wx2 - 1, self.fy(i), self.wz2 - 1, fl)
            if bands and i > 0:
                ring(c, self.wx1, self.fy(i), self.wz1, self.wx2, self.wz2, s.accent)
                if self.relief:
                    for side in H4:
                        for x, z in self.side_cells(side):
                            ox, oz = self.outer(x, z, side)
                            put(c, ox, self.fy(i), oz, s.accent, keep=True)
        if ground_accent:
            ring(c, self.wx1, self.g + 1, self.wz1, self.wx2, self.wz2, s.accent)
        fill(c, self.wx1, self.top, self.wz1, self.wx2, self.top, self.wz2, s.roof)
        for x, z in ((self.wx1, self.wz1), (self.wx2, self.wz1), (self.wx1, self.wz2), (self.wx2, self.wz2)):
            fill(c, x, self.g + 1, z, x, self.top, z, s.pilaster)
        if self.relief:
            self._relief()
        return self

    def _relief(self):
        c, s = self.c, self.style
        g = self.g
        # plinth: slab skirt all around
        for side in H4:
            for x, z in self.side_cells(side) + self._corners_out(side):
                ox, oz = self.outer(x, z, side)
                put(c, ox, g + 1, oz, slab(s.base_slab), keep=True)
        for side in H4:
            cells, pil = self.bays(side)
            for idx, (x, z) in enumerate(cells):
                ox, oz = self.outer(x, z, side)
                if idx in pil:
                    fill(c, ox, g + 1, oz, ox, self.top, oz, s.pilaster)
                    fill(c, x, g + 1, z, x, self.top, z, s.pilaster)
                if s.ledges:
                    for i in range(1, self.floors):
                        put(c, ox, self.fy(i), oz, slab(s.trim_slab, "top"), keep=True)
                # cornice
                put(c, ox, self.top, oz, stair(s.cornice, OPP[side], "top"), keep=True)
        # outer corners: full pilaster column
        for ox, oz in ((self.x1, self.z1), (self.x2, self.z1), (self.x1, self.z2), (self.x2, self.z2)):
            fill(c, ox, g + 1, oz, ox, self.top, oz, s.pilaster)
        for side in H4:
            for x, z in self._corners_out(side):
                ox, oz = self.outer(x, z, side)
                fill(c, ox, g + 1, oz, ox, self.top, oz, s.pilaster)

    def _corners_out(self, side):
        if side in ("north", "south"):
            z = self.wz1 if side == "north" else self.wz2
            return [(self.wx1, z), (self.wx2, z)]
        x = self.wx1 if side == "west" else self.wx2
        return [(x, self.wz1), (x, self.wz2)]

    def windows(self, sides=H4, h=2, sill=True, skip=(), floors=None, pattern="bay", lintel=False):
        """Recessed windows between pilasters. pattern 'bay' = all cells between pilasters,
        'pairs' = 2-wide windows centered in each bay, 'ribbon' = continuous band."""
        c, s = self.c, self.style
        for side in sides:
            cells, pil = self.bays(side)
            axis = "x" if side in ("north", "south") else "z"
            groups, cur = [], []
            for idx, cell in enumerate(cells):
                if idx in pil:
                    if cur:
                        groups.append(cur)
                    cur = []
                else:
                    cur.append(cell)
            if cur:
                groups.append(cur)
            for i in floors if floors is not None else range(self.floors):
                y = self.fy(i) + 2 if self.fh >= 4 else self.fy(i) + 1
                hh = min(h, self.fh - 2) if self.fh >= 4 else 1
                for grp in groups:
                    if pattern == "pairs" and len(grp) > 2:
                        mid = len(grp) // 2
                        sel = grp[max(0, mid - 1): mid + 1] if len(grp) % 2 == 0 else grp[mid - 1: mid + 2] if len(grp) >= 5 else grp[mid: mid + 1]
                    elif pattern == "bay" and len(grp) > 2:
                        sel = grp[1:-1] if len(grp) >= 4 else grp
                    else:
                        sel = grp
                    for x, z in sel:
                        if (x, z, i) in skip or (x, z) in self.openings and i == 0:
                            continue
                        window_column(c, x, y, z, hh, s, axis)
                        if sill and self.relief:
                            ox, oz = self.outer(x, z, side)
                            put(c, ox, y - 1, oz, stair(s.sill or s.cornice, OPP[side], "top"), keep=True)
                        if lintel and self.relief:
                            ox, oz = self.outer(x, z, side)
                            put(c, ox, y + hh, oz, slab(s.trim_slab, "bottom"), keep=True)
        return self

    def curtain_wall(self, side, x_or_z_from, x_or_z_to, floors=None):
        """Full-height glazing between floor bands (modern facades)."""
        c, s = self.c, self.style
        for i in floors if floors is not None else range(self.floors):
            for (x, z) in self.side_cells(side):
                key = x if side in ("north", "south") else z
                if x_or_z_from <= key <= x_or_z_to:
                    for y in range(self.fy(i) + 1, self.fy(i + 1)):
                        put(c, x, y, z, s.glass)
        return self

    def entrance(self, side, at, width=2, canopy=True, door_block=None, steps=False):
        """Doorway on the ground floor centred at coordinate `at` along the side."""
        c, s = self.c, self.style
        db = door_block or s.door
        inward = OPP[side]
        cells = [cell for cell in self.side_cells(side)
                 if at - width // 2 <= (cell[0] if side in ("north", "south") else cell[1]) < at - width // 2 + width]
        for idx, (x, z) in enumerate(cells):
            for y in range(self.g + 1, self.g + 4):
                put(c, x, y, z, AIR)
            put(c, x, self.g + 3, z, s.accent)
            hinge = "left" if idx == 0 else "right"
            door(c, x, self.g + 1, z, db, inward, hinge)
            self.openings.add((x, z))
            ix, iz = VEC[inward]
            for k in (1, 2):
                protect(c, (x + ix * k, self.g + 1, z + iz * k), (x + ix * k, self.g + 2, z + iz * k))
            if self.relief:
                ox, oz = self.outer(x, z, side)
                put(c, ox, self.g + 1, oz, AIR)
                put(c, ox, self.g + 2, oz, AIR)
                protect(c, (ox, self.g + 1, oz), (ox, self.g + 2, oz))
        if canopy and self.relief and cells:
            # canopy slab line one block outside the relief ring when space allows
            dx, dz = VEC[side]
            for (x, z) in cells:
                for k in (1, 2):
                    put(c, x + dx * k, self.g + 4, z + dz * k, slab(s.trim_slab, "top"))
            ends = [cells[0], cells[-1]]
            perp = (1, 0) if side in ("north", "south") else (0, 1)
            a = (ends[0][0] - perp[0] + dx * 2, ends[0][1] - perp[1] + dz * 2)
            b = (ends[1][0] + perp[0] + dx * 2, ends[1][1] + perp[1] + dz * 2)
            for (x, z) in cells + [(cells[0][0] - perp[0], cells[0][1] - perp[1]), (cells[-1][0] + perp[0], cells[-1][1] + perp[1])]:
                put(c, x + dx * 2, self.g + 4, z + dz * 2, slab(s.trim_slab, "top"))
                put(c, x + dx, self.g + 4, z + dz, slab(s.trim_slab, "top"))
            for px, pz in (a, b):
                put(c, px, self.g + 3, pz, lantern(True))
        self.entrances.append((side, at, width))
        return self

    def stair_core(self, x, z, axis="x", floors=None, enclose=False, rail=None):
        """Switchback staircase. Occupies (fh + 2) x 2 starting at (x, z), runs along axis.
        Returns the cells used so room planning can avoid them."""
        c, s = self.c, self.style
        fh = self.fh
        n = self.floors if floors is None else floors
        L = fh + 2
        stair_block = s.cornice
        used = set()
        for i in range(n - 1):
            base = self.fy(i)
            lane = i % 2
            for k in range(fh):
                if axis == "x":
                    px = x + 1 + k if lane == 0 else x + fh - k
                    pz = z + lane
                    facing = "east" if lane == 0 else "west"
                else:
                    pz = z + 1 + k if lane == 0 else z + fh - k
                    px = x + lane
                    facing = "south" if lane == 0 else "north"
                y = base + 1 + k
                put(c, px, y, pz, stair(stair_block, facing))
                for yy in range(y + 1, y + 4):
                    if yy < self.fy(i + 1) + 3 and inb(c, px, yy, pz):
                        if yy != self.fy(i + 1) or k < fh - 1:
                            put(c, px, yy, pz, AIR)
                # support under the flight
                for yy in range(base + 1, y):
                    put(c, px, yy, pz, s.interior if k > 0 else s.floor)
                protect(c, (px, y, pz), (px, y + 1, pz), (px, y + 2, pz))
        for i in range(n):
            for a in range(L):
                for b in range(2):
                    px, pz = (x + a, z + b) if axis == "x" else (x + b, z + a)
                    used.add((px, pz))
        # landings stay as floor at both ends; light the core
        if enclose:
            pass
        return used

    # --- roofs
    def flat_roof(self, parapet=True, details=True, skylight=None):
        c, s = self.c, self.style
        t = self.top
        if parapet:
            ring(c, self.wx1, t + 1, self.wz1, self.wx2, self.wz2, s.parapet)
        if details:
            rng = self.rng
            spots = []
            for _ in range(3):
                w, d = rng.choice([(2, 2), (3, 2), (2, 3)])
                px = rng.randint(self.wx1 + 2, max(self.wx1 + 2, self.wx2 - 2 - w))
                pz = rng.randint(self.wz1 + 2, max(self.wz1 + 2, self.wz2 - 2 - d))
                if any(abs(px - a) < 4 and abs(pz - b) < 4 for a, b in spots):
                    continue
                spots.append((px, pz))
                hvac(c, px, t + 1, pz, w, d, rng)
            # antenna mast
            ax, az = self.wx2 - 2, self.wz1 + 2
            if not any(abs(ax - a) < 3 and abs(az - b) < 3 for a, b in spots):
                fill(c, ax, t + 1, az, ax, t + 4, az, S("minecraft:iron_bars"))
                put(c, ax, t + 5, az, S("minecraft:lightning_rod", facing="up", powered=False, waterlogged=False))
        if skylight:
            sx1, sz1, sx2, sz2 = skylight
            fill(c, sx1, t, sz1, sx2, t, sz2, "minecraft:glass")
        # roof access hatch
        return self

    def pitched_roof(self, axis="x", overhang=1, roof=None, gable=None):
        """Gable roof with mcwroofs pieces (or vanilla stairs) along `axis` (ridge direction)."""
        c, s = self.c, self.style
        base = roof or s.roof_pitch
        t = self.top
        x1, z1, x2, z2 = self.wx1 - overhang, self.wz1 - overhang, self.wx2 + overhang, self.wz2 + overhang
        gable = gable or s.wall
        if axis == "x":
            span = z2 - z1 + 1
            half = span // 2
            for k in range(half + (span % 2)):
                y = t + k
                za, zb = z1 + k, z2 - k
                if za == zb:
                    fill(c, x1, y, za, x2, y, za, slab(roof_slab(base), "bottom") if base else slab(s.trim_slab))
                    break
                fill(c, x1, y, za, x2, y, za, roof_piece(base, "south", s))
                fill(c, x1, y, zb, x2, y, zb, roof_piece(base, "north", s))
                if k > 0:
                    for gx in (self.wx1, self.wx2):
                        fill(c, gx, t, za + 1, gx, y, zb - 1, gable)
                if za + 1 <= zb - 1:
                    fill(c, self.wx1 + 1, y, za + 1, self.wx2 - 1, y, zb - 1, AIR)
        else:
            span = x2 - x1 + 1
            half = span // 2
            for k in range(half + (span % 2)):
                y = t + k
                xa, xb = x1 + k, x2 - k
                if xa == xb:
                    fill(c, xa, y, z1, xa, y, z2, slab(roof_slab(base), "bottom") if base else slab(s.trim_slab))
                    break
                fill(c, xa, y, z1, xa, y, z2, roof_piece(base, "east", s))
                fill(c, xb, y, z1, xb, y, z2, roof_piece(base, "west", s))
                if k > 0:
                    for gz in (self.wz1, self.wz2):
                        fill(c, xa + 1, t, gz, xb - 1, y, gz, gable)
                if xa + 1 <= xb - 1:
                    fill(c, xa + 1, y, self.wz1 + 1, xb - 1, y, self.wz2 - 1, AIR)
        return self


def roof_piece(base, facing, style):
    if base:
        return S(base + "_roof", facing=facing, half="bottom", shape="straight", waterlogged=False)
    return stair(style.cornice, facing)


def roof_slab(base):
    if base and base.startswith("mcwroofs:"):
        name = base.split(":")[1]
        woods = ("oak", "spruce", "birch", "jungle", "acacia", "dark_oak", "mangrove", "cherry", "crimson", "warped", "bamboo")
        if name in woods:
            return f"minecraft:{name}_slab"
        return "minecraft:smooth_stone_slab"
    return "minecraft:smooth_stone_slab"


# =============================================================================
# Rooftop, utility and street props
# =============================================================================

def hvac(c, x, y, z, w, d, rng):
    fill(c, x, y, z, x + w - 1, y, z + d - 1, "immersiveengineering:sheetmetal_iron")
    put(c, x, y + 1, z, S("factory_blocks:fan", facing="south", on=rng.random() < 0.3))
    if w > 2:
        put(c, x + 2, y + 1, z, "factory_blocks:vent")


def water_tank(c, x, y, z, rng):
    for dx, dz in ((0, 0), (2, 0), (0, 2), (2, 2)):
        fill(c, x + dx, y, z + dz, x + dx, y + 2, z + dz, S("minecraft:spruce_fence"))
    fill(c, x, y + 3, z, x + 2, y + 5, z + 2, "minecraft:spruce_planks")
    put(c, x + 1, y + 6, z + 1, slab("minecraft:spruce_slab"))
    for k in range(3):
        put(c, x - 1, y + 3 + k, z + 1, S("minecraft:ladder", facing="west", waterlogged=False))


def pipe_run(c, x1, y, z1, x2, z2, block="factory_blocks:large_pipes"):
    fill(c, x1, y, z1, x2, y, z2, block)


def tank(c, cx, y1, y2, cz, r, wall, band=None, cap=None):
    r2o = r * r + r * 0.6
    r2i = (r - 1) * (r - 1) + (r - 1) * 0.4
    for y in range(y1, y2 + 1):
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                d2 = dx * dx + dz * dz
                if d2 <= r2o:
                    edge = d2 > r2i
                    if y == y2 and cap:
                        put(c, cx + dx, y, cz + dz, cap)
                    elif edge or y == y1:
                        put(c, cx + dx, y, cz + dz, band if band and (y - y1) % 4 == 2 else wall)
                    else:
                        put(c, cx + dx, y, cz + dz, AIR)


def street_lamp(c, x, g, z, lit=True, soul=False):
    """mcwlights street lamp column (base, bottom, middle, top)."""
    kind = "mcwlights:soul_classic_street_lamp" if soul else "mcwlights:classic_street_lamp"
    put(c, x, g + 1, z, S(kind, lit=lit, part="base"))
    put(c, x, g + 2, z, S(kind, lit=lit, part="bottom"))
    put(c, x, g + 3, z, S(kind, lit=lit, part="middle"))
    put(c, x, g + 4, z, S(kind, lit=lit, part="top"))


def bench(c, x, y, z, facing, length=2, wood="oak"):
    """Park bench: stairs seats with trapdoor ends. facing = where a seated player looks."""
    dx, dz = (1, 0) if facing in ("north", "south") else (0, 1)
    for k in range(length):
        put(c, x + dx * k, y, z + dz * k, stair(f"minecraft:{wood}_stairs", OPP[facing]))


def planter(c, x, y, z, w, d, plant_rng, border="minecraft:spruce_trapdoor"):
    fill(c, x, y, z, x + w - 1, y, z + d - 1, "minecraft:grass_block")
    for px in range(x, x + w):
        for pz in range(z, z + d):
            if plant_rng.random() < 0.6:
                put(c, px, y + 1, pz, plant_rng.choice(FLOWERS_TEMPERATE))


def car(c, x, g, z, facing, color, rng, wrecked=True):
    """Compact car, 3 wide x 5 long x 2 high. facing = direction of the nose."""
    fdx, fdz = VEC[facing]
    rdx, rdz = VEC[CW[facing]]
    body = f"minecraft:{color}_concrete" if not wrecked or rng.random() < 0.6 else f"minecraft:{color}_terracotta"
    for L in range(-2, 3):
        for W in (-1, 0, 1):
            px, pz = x + fdx * L + rdx * W, z + fdz * L + rdz * W
            wheel = abs(L) == 2 and W != 0
            if wheel:
                put(c, px, g + 1, pz, slab("minecraft:blackstone_slab"))
                continue
            put(c, px, g + 1, pz, body)
            if -1 <= L <= 1:
                cabin = "minecraft:tinted_glass" if (W != 0 or abs(L) == 1) else "minecraft:black_carpet"
                if wrecked and rng.random() < 0.3:
                    cabin = AIR
                put(c, px, g + 2, pz, cabin if (W != 0 or L != 0) else slab(f"minecraft:smooth_stone_slab"))
            else:
                put(c, px, g + 2, pz, slab("minecraft:smooth_stone_slab") if L == 2 else AIR)
    # roof
    for L in (-1, 0, 1):
        for W in (-1, 0, 1):
            put(c, x + fdx * L + rdx * W, g + 3, z + fdz * L + rdz * W, slab(f"minecraft:smooth_stone_slab"))
    # headlights
    for W in (-1, 1):
        put(c, x + fdx * 3 + rdx * W, g + 1, z + fdz * 3 + rdz * W,
            S("minecraft:end_rod", facing=facing) if not wrecked else S("minecraft:iron_trapdoor", facing=OPP[facing],
                                                                        half="bottom", open=True, powered=False, waterlogged=False))


def truck(c, x, g, z, facing, color, rng, cargo="createdeco:blue_shipping_container"):
    """Cab-over truck with a box or container trailer, 3 wide x 9 long."""
    fdx, fdz = VEC[facing]
    rdx, rdz = VEC[CW[facing]]
    for L in range(-5, 4):
        for W in (-1, 0, 1):
            px, pz = x + fdx * L + rdx * W, z + fdz * L + rdz * W
            if L in (-4, -1, 2) and W != 0:
                put(c, px, g + 1, pz, "minecraft:black_concrete")
                continue
            put(c, px, g + 1, pz, "minecraft:gray_concrete")
            if L >= 2:
                put(c, px, g + 2, pz, f"minecraft:{color}_concrete" if L == 2 else ("minecraft:tinted_glass" if W != 0 or True else AIR))
                put(c, px, g + 3, pz, f"minecraft:{color}_concrete")
            elif L <= 0:
                axis = "x" if facing in ("east", "west") else "z"
                put(c, px, g + 2, pz, S(cargo, axis=axis, large=False) if cargo.endswith("_shipping_container") else cargo)
                put(c, px, g + 3, pz, S(cargo, axis=axis, large=False) if cargo.endswith("_shipping_container") else cargo)


def crate_stack(c, x, y, z, rng, h=2):
    choices = [S("minecraft:barrel", facing="up", open=False), "minecraft:spruce_planks",
               S("cluttered:cardboard_box_open", facing="north", open_state="closed", waterlogged=False)]
    for k in range(h):
        if k == 0 or rng.random() < 0.7:
            put(c, x, y + k, z, rng.choice(choices))


def sign_board(c, x, y, z, facing, color="white"):
    """Wall placard used as signage (Create Deco)."""
    put(c, x, y, z, S(f"createdeco:{color}_placard", facing=facing, waterlogged=False))


# =============================================================================
# Landscaping
# =============================================================================

FLOWERS_TEMPERATE = ["minecraft:poppy", "minecraft:dandelion", "minecraft:oxeye_daisy", "minecraft:cornflower",
                     "minecraft:azure_bluet", "minecraft:short_grass", "minecraft:short_grass", "minecraft:fern",
                     "regions_unexplored:daisy", "regions_unexplored:blue_lupine", "regions_unexplored:hyssop",
                     "regions_unexplored:fireweed", "regions_unexplored:clover"]
FLOWERS_TROPICAL = ["minecraft:fern", "minecraft:short_grass", "regions_unexplored:day_lily", "minecraft:allium",
                    "jurassicreborn:cinnamon_fern", "jurassicreborn:bristle_fern", "regions_unexplored:hyacinth_flowers",
                    "minecraft:short_grass"]
SOIL = ("minecraft:grass_block", "minecraft:dirt", "minecraft:coarse_dirt", "minecraft:podzol", "minecraft:moss_block",
        "minecraft:rooted_dirt", "minecraft:mud", "minecraft:mycelium")


def leaves(name):
    return S(name, distance=1, persistent=True, waterlogged=False)


def plant(c, x, y, z, state, soil_only=True):
    """Plant on soil at (x, y-1, z) if the cell is free."""
    if not inb(c, x, y, z) or not is_air(c, x, y, z):
        return False
    if soil_only and get(c, x, y - 1, z) not in SOIL:
        return False
    name, props = as_state(state)
    if name in ("minecraft:tall_grass", "minecraft:large_fern", "minecraft:lilac", "minecraft:rose_bush", "minecraft:peony"):
        if not is_air(c, x, y + 1, z):
            return False
        put(c, x, y, z, S(name, half="lower"))
        put(c, x, y + 1, z, S(name, half="upper"))
        return True
    put(c, x, y, z, state)
    return True


def tree(c, x, y, z, kind="oak", rng=None, h=None):
    """Hand-shaped tree on top of (x, y-1, z). kind: oak, birch, spruce, jungle, dark_oak, palm, dead, acacia."""
    rng = rng or random.Random(x * 31 + z)
    logs = {"oak": "minecraft:oak_log", "birch": "minecraft:birch_log", "spruce": "minecraft:spruce_log",
            "jungle": "minecraft:jungle_log", "dark_oak": "minecraft:dark_oak_log", "palm": "minecraft:jungle_log",
            "dead": "minecraft:oak_log", "acacia": "minecraft:acacia_log", "araucaria": "jurassicreborn:araucaria_log",
            "ginkgo": "jurassicreborn:ginkgo_log"}
    leaf = {"oak": "minecraft:oak_leaves", "birch": "minecraft:birch_leaves", "spruce": "minecraft:spruce_leaves",
            "jungle": "minecraft:jungle_leaves", "dark_oak": "minecraft:dark_oak_leaves",
            "palm": "regions_unexplored:palm_leaves", "acacia": "minecraft:acacia_leaves",
            "araucaria": "jurassicreborn:araucaria_leaves", "ginkgo": "jurassicreborn:ginkgo_leaves"}.get(kind)
    log = S(logs[kind], axis="y")
    if kind == "spruce" or kind == "araucaria":
        h = h or rng.randint(7, 10)
        fill(c, x, y, z, x, y + h - 1, z, log)
        for k in range(2, h + 1):
            r = max(0, (h - k) // 3 + (1 if k % 2 == 0 else 0))
            if k == h:
                r = 0
            for dx in range(-r, r + 1):
                for dz in range(-r, r + 1):
                    if abs(dx) + abs(dz) <= r + (0 if r < 2 else 1) and (dx or dz or k >= h - 1):
                        put(c, x + dx, y + k, z + dz, leaves(leaf), keep=True)
        put(c, x, y + h, z, leaves(leaf), keep=True)
        return
    if kind == "palm":
        h = h or rng.randint(6, 8)
        lean = rng.choice(H4)
        ldx, ldz = VEC[lean]
        px, pz = x, z
        for k in range(h):
            if k in (h // 2, h - 2):
                px, pz = px + ldx, pz + ldz
            put(c, px, y + k, pz, log)
        top = y + h
        put(c, px, top, pz, leaves(leaf))
        for d in H4:
            dx, dz = VEC[d]
            for k in range(1, 4):
                put(c, px + dx * k, top - (1 if k == 3 else 0), pz + dz * k, leaves(leaf), keep=True)
        for dx, dz in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            put(c, px + dx, top, pz + dz, leaves(leaf), keep=True)
        return
    if kind == "dead":
        h = h or rng.randint(4, 6)
        fill(c, x, y, z, x, y + h - 1, z, log)
        for d in rng.sample(list(H4), 2):
            dx, dz = VEC[d]
            put(c, x + dx, y + h - 2, z + dz, S(logs["dead"], axis="x" if dx else "z"))
            put(c, x + 2 * dx, y + h - 1, z + 2 * dz, S("minecraft:oak_fence"))
        return
    h = h or rng.randint(5, 7)
    trunk = 2 if kind == "dark_oak" else 1
    for dx in range(trunk):
        for dz in range(trunk):
            fill(c, x + dx, y, z + dz, x + dx, y + h - 1, z + dz, log)
    r = 3 if kind in ("oak", "dark_oak", "jungle") else 2
    cy = y + h - 1
    for dy in range(-2, 3):
        for dx in range(-r, r + trunk):
            for dz in range(-r, r + trunk):
                d = math.sqrt((dx - (trunk - 1) / 2) ** 2 + (dz - (trunk - 1) / 2) ** 2 + (dy * 1.4) ** 2)
                if d <= r + 0.3 and rng.random() > 0.12 * (d / r):
                    put(c, x + dx, cy + dy, z + dz, leaves(leaf), keep=True)
    if kind == "jungle":
        for _ in range(5):
            vx, vz = x + rng.randint(-r, r), z + rng.randint(-r, r)
            for d in H4:
                pass


def shrub(c, x, y, z, rng, leaf="minecraft:oak_leaves", size=1):
    for dx in range(-size, size + 1):
        for dz in range(-size, size + 1):
            if abs(dx) + abs(dz) <= size and rng.random() < 0.85:
                put(c, x + dx, y, z + dz, leaves(leaf), keep=True)
    if size >= 1 and rng.random() < 0.6:
        put(c, x, y + 1, z, leaves(leaf), keep=True)


def scatter_plants(c, x1, z1, x2, z2, rng, density=0.25, flora=None, y_hint=None):
    """Grass and flowers on every soil cell with free air above."""
    flora = flora or FLOWERS_TEMPERATE
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if rng.random() > density:
                continue
            ys = range(c.sy - 1, 0, -1) if y_hint is None else (y_hint,)
            for y in ys:
                if get(c, x, y - 1, z) in SOIL and is_air(c, x, y, z):
                    pick = rng.choice(flora)
                    if rng.random() < 0.12:
                        pick = rng.choice(["minecraft:tall_grass", "minecraft:large_fern"])
                    plant(c, x, y, z, pick)
                    break
                if not is_air(c, x, y, z) and y_hint is None and get(c, x, y, z) not in SOIL:
                    break


def hedge(c, x1, y, z1, x2, z2, block="mcwfences:oak_hedge"):
    fill(c, x1, y, z1, x2, y, z2, S(block, north=False, south=False, east=False, west=False, waterlogged=False))


# =============================================================================
# Finishing passes
# =============================================================================

FULL_SUFFIX = ("_planks", "_bricks", "_concrete", "_terracotta", "stone", "_log", "_wood", "_block", "cobblestone",
               "andesite", "diorite", "granite", "deepslate", "_tiles", "sheetmetal_", "concrete", "quartz", "prismarine",
               "sandstone", "glass", "_plating", "_panel", "daub", "clinker_brick", "calcite", "tuff", "mud", "bricks",
               "basalt", "_pillar", "blackstone", "gravel", "dirt", "_wool", "factory_block", "plateblock")
NOT_FULL = ("_slab", "_stairs", "_fence", "_wall", "_pane", "_bars", "_door", "trapdoor", "_carpet", "lantern", "chain",
            "_rod", "torch", "button", "sign", "_gate", "bed", "chest", "_lamp", "light", "leaves", "_pot", "plate",
            "ladder", "flower", "grass", "fern", "vine", "window", "curtain", "placard", "awning", "railing", "catwalk")


def full_block(name: str) -> bool:
    if name in (AIR, "minecraft:water", "minecraft:cave_air"):
        return False
    short = name.split(":", 1)[1]
    if any(w in short for w in NOT_FULL) and not short.endswith(("_wool", "_concrete")):
        return False
    return any(short.endswith(sfx) or sfx in short for sfx in FULL_SUFFIX)


def _family(name: str, props: dict) -> str | None:
    short = name.split(":", 1)[1]
    sides = all(k in props for k in H4) or name in ("minecraft:iron_bars",) or short.endswith(("_fence", "_pane", "_wall"))
    if not sides:
        return None
    if short.endswith("_wall") and name.startswith("minecraft:"):
        return "wall"
    if short.endswith(("_pane", "iron_bars")) or short == "iron_bars":
        return "pane"
    if short.endswith("_fence") or "fence" in short or "catwalk" in short or short.endswith("hedge"):
        return "fence"
    return None


def connect(c: StructureCanvas):
    """Compute side connections of fences, panes, bars, hedges and vanilla walls.
    Jigsaw pieces are placed with known shapes, so these states must be explicit."""
    fam = {}
    for pos, (name, pt, _) in c.blocks.items():
        f = _family(name, dict(pt))
        if f:
            fam[pos] = f
    for (x, y, z), f in fam.items():
        name, pt, nbt = c.blocks[(x, y, z)]
        props = dict(pt)
        conn = {}
        for d in H4:
            dx, dz = VEC[d]
            nb = (x + dx, y, z + dz)
            nname = get(c, *nb)
            nf = fam.get(nb)
            if f == "fence":
                ok = (nf == "fence" and (nname.split(":")[1].endswith("_fence") == name.split(":")[1].endswith("_fence"))) \
                    or full_block(nname) or nname.endswith("_fence_gate")
            else:
                ok = nf in ("pane", "wall") or full_block(nname)
            conn[d] = ok
        if f == "wall":
            above = get(c, x, y + 1, z)
            for d in H4:
                props[d] = ("tall" if full_block(above) or fam.get((x, y + 1, z)) == "wall" else "low") if conn[d] else "none"
            straight = (conn["north"] and conn["south"] and not conn["east"] and not conn["west"]) or \
                       (conn["east"] and conn["west"] and not conn["north"] and not conn["south"])
            props["up"] = "false" if straight and not full_block(above) and fam.get((x, y + 1, z)) != "wall" else "true"
        else:
            for d in H4:
                props[d] = "true" if conn[d] else "false"
        c.blocks[(x, y, z)] = (name, tuple(sorted(props.items())), nbt)


DECAY = {
    "minecraft:stone_bricks": [("minecraft:cracked_stone_bricks", 0.25), ("minecraft:mossy_stone_bricks", 0.25)],
    "minecraft:cobblestone": [("minecraft:mossy_cobblestone", 0.4)],
    "minecraft:polished_andesite": [("minecraft:andesite", 0.25)],
    "minecraft:deepslate_bricks": [("minecraft:cracked_deepslate_bricks", 0.3)],
    "minecraft:deepslate_tiles": [("minecraft:cracked_deepslate_tiles", 0.3)],
    "minecraft:polished_blackstone_bricks": [("minecraft:cracked_polished_blackstone_bricks", 0.3)],
    "minecraft:nether_bricks": [("minecraft:cracked_nether_bricks", 0.3)],
    "minecraft:white_concrete": [("minecraft:calcite", 0.08), ("minecraft:white_terracotta", 0.06)],
    "minecraft:light_gray_concrete": [("minecraft:andesite", 0.08), ("minecraft:light_gray_terracotta", 0.07)],
    "minecraft:gray_concrete": [("minecraft:tuff", 0.08), ("minecraft:cobbled_deepslate", 0.05)],
    "minecraft:smooth_stone": [("minecraft:stone", 0.2), ("minecraft:cobblestone", 0.08)],
    "minecraft:bricks": [("minecraft:mud_bricks", 0.06)],
    "minecraft:smooth_quartz": [("minecraft:calcite", 0.1)],
    "minecraft:prismarine_bricks": [("minecraft:prismarine", 0.25)],
    "minecraft:dark_prismarine": [("minecraft:prismarine", 0.12)],
    "minecraft:smooth_sandstone": [("minecraft:sandstone", 0.25)],
    "immersiveengineering:sheetmetal_steel": [("factory_blocks:rust_plates", 0.18)],
    "immersiveengineering:sheetmetal_iron": [("factory_blocks:rust", 0.15)],
    "immersiveengineering:concrete": [("immersiveengineering:concrete_brick_cracked", 0.12)],
    "minecraft:polished_deepslate": [("minecraft:cobbled_deepslate", 0.12)],
    "minecraft:iron_block": [("factory_blocks:rust", 0.3)],
    "minecraft:copper_block": [("minecraft:weathered_copper", 0.5), ("minecraft:oxidized_copper", 0.3)],
    "minecraft:cut_copper": [("minecraft:weathered_cut_copper", 0.5), ("minecraft:oxidized_cut_copper", 0.3)],
}
FRAGILE = ("glass_pane", "stained_glass", "minecraft:glass", "clear_glass", "_window")
PROTECT_WORDS = ("door", "bed", "ladder", "chest", "jigsaw", "barrel", "trapdoor", "rail", "sign", "spawner")


def weather(c: StructureCanvas, rng: random.Random, intensity=0.5, box=None, vegetation=True, climate="temperate",
            roof_holes=True, glass_loss=None, debris=True, lights_off=0.4, cobwebs=True):
    """Turn a clean build into an abandoned one, coherently and walkably.

    intensity 0..1 scales every effect. box=(x1,y1,z1,x2,y2,z2) restricts the pass.
    Doors, beds, ladders, rails, chests, signs and protected cells (stairs, entrances)
    are never removed; debris uses carpets and slabs, so routes stay walkable.
    climate: temperate | tropical | arid | cold | ocean | space (no plants in space).
    """
    x1, y1, z1, x2, y2, z2 = box or (0, 0, 0, c.sx - 1, c.sy - 1, c.sz - 1)
    prot = protected(c)
    glass_loss = intensity * 0.45 if glass_loss is None else glass_loss
    cells = [(p, v) for p, v in c.blocks.items() if x1 <= p[0] <= x2 and y1 <= p[1] <= y2 and z1 <= p[2] <= z2]
    # 1. material decay and broken glass
    for (x, y, z), (name, pt, nbt) in cells:
        if (x, y, z) in prot or nbt:
            continue
        if any(w in name for w in PROTECT_WORDS):
            continue
        if name in DECAY:
            roll = rng.random()
            acc = 0.0
            for new, p in DECAY[name]:
                acc += p * (0.4 + intensity)
                if roll < acc:
                    c.blocks[(x, y, z)] = (new, (), None)
                    break
        elif any(f in name for f in FRAGILE) and rng.random() < glass_loss:
            c.blocks[(x, y, z)] = (AIR, (), None)
        elif ("lamp" in name or "light" in name) and ("lit", "true") in pt and rng.random() < lights_off:
            props = dict(pt)
            props["lit"] = "false"
            c.blocks[(x, y, z)] = (name, tuple(sorted(props.items())), None)
        elif name in ("minecraft:lantern", "minecraft:soul_lantern") and rng.random() < lights_off * 0.5:
            c.blocks[(x, y, z)] = (AIR, (), None)

    # column top map: highest non-air block per column
    tops = {}
    for (x, y, z), (name, _, _) in c.blocks.items():
        if name != AIR and x1 <= x <= x2 and z1 <= z <= z2:
            if y > tops.get((x, z), -1):
                tops[(x, z)] = y

    def covered(x, y, z):
        return tops.get((x, z), -1) > y

    # 2. roof holes with rubble below
    if roof_holes and intensity > 0:
        centers = [(rng.randint(x1, x2), rng.randint(z1, z2)) for _ in range(int((x2 - x1 + 1) * (z2 - z1 + 1) * 0.004 * intensity) + 1)]
        for cx, cz in centers:
            r = rng.randint(1, 2 + int(intensity * 2))
            for dx in range(-r, r + 1):
                for dz in range(-r, r + 1):
                    if dx * dx + dz * dz > r * r + rng.random() * 2:
                        continue
                    x, z = cx + dx, cz + dz
                    ty = tops.get((x, z))
                    if ty is None or ty < y1 + 3:
                        continue
                    name = get(c, x, ty, z)
                    if (x, ty, z) in prot or any(w in name for w in PROTECT_WORDS) or c.blocks[(x, ty, z)][2]:
                        continue
                    # only remove roof decks: something walkable must exist below
                    below = [yy for yy in range(ty - 1, max(y1, ty - 12), -1) if not is_air(c, x, yy, z)]
                    if not below:
                        continue
                    c.blocks[(x, ty, z)] = (AIR, (), None)
                    fy = below[0]
                    if debris and is_air(c, x, fy + 1, z) and (x, fy + 1, z) not in prot and full_block(get(c, x, fy, z)):
                        put(c, x, fy + 1, z, rng.choice([slab("minecraft:cobblestone_slab"), slab("minecraft:andesite_slab"),
                                                          "minecraft:moss_carpet" if climate not in ("space", "arid") else
                                                          slab("minecraft:cobblestone_slab")]))
                        prot.discard((x, fy + 1, z))
                    tops[(x, z)] = fy
    if not vegetation or climate == "space":
        if cobwebs and climate != "ocean":
            _cobwebs(c, rng, intensity, (x1, y1, z1, x2, y2, z2), tops)
        return
    vine_ok = climate in ("temperate", "tropical", "ocean")
    moss = "minecraft:moss_carpet"
    # 3. vegetation on outside faces and in sunlit interiors
    for (x, y, z), (name, pt, nbt) in list(c.blocks.items()):
        if not (x1 <= x <= x2 and y1 <= y <= y2 and z1 <= z <= z2) or name == AIR:
            continue
        if not full_block(name):
            continue
        # vines hanging on exterior walls
        if vine_ok:
            for d in H4:
                dx, dz = VEC[d]
                ax, az = x + dx, z + dz
                if inb(c, ax, y, az) and is_air(c, ax, y, az) and not covered(ax, y, az) \
                        and rng.random() < 0.05 * intensity * (1.6 if climate == "tropical" else 1):
                    length = rng.randint(1, 4 + int(intensity * 4))
                    for k in range(length):
                        vy = y - k
                        if vy < 1 or not is_air(c, ax, vy, az) or (ax, vy, az) in prot or not full_block(get(c, x, vy, z)):
                            break
                        props = {s: "false" for s in ("north", "east", "south", "west", "up")}
                        props[OPP[d]] = "true"
                        c.blocks[(ax, vy, az)] = ("minecraft:vine", tuple(sorted(props.items())), None)
        # moss and grass on top surfaces
        if is_air(c, x, y + 1, z) and is_air(c, x, y + 2, z) and (x, y + 1, z) not in prot and inb(c, x, y + 1, z):
            open_sky = not covered(x, y + 1, z)
            p = (0.22 if open_sky else 0.04) * intensity
            if climate == "arid":
                p *= 0.3
            if rng.random() < p:
                if name in SOIL:
                    pick = rng.choice(FLOWERS_TROPICAL if climate == "tropical" else FLOWERS_TEMPERATE)
                    plant(c, x, y + 1, z, pick)
                elif climate == "arid":
                    put(c, x, y + 1, z, "minecraft:dead_bush" if name in ("minecraft:sand", "minecraft:red_sand", "minecraft:terracotta") else slab("minecraft:sandstone_slab"))
                else:
                    put(c, x, y + 1, z, moss)
                    if open_sky and rng.random() < 0.3:
                        c.blocks[(x, y, z)] = ("minecraft:moss_block", (), None)
                        if is_air(c, x, y + 1, z) or get(c, x, y + 1, z) == moss:
                            put(c, x, y + 1, z, rng.choice(["minecraft:short_grass", "minecraft:fern", moss]))
    if cobwebs:
        _cobwebs(c, rng, intensity, (x1, y1, z1, x2, y2, z2), tops)


def _cobwebs(c, rng, intensity, box, tops):
    x1, y1, z1, x2, y2, z2 = box
    prot = protected(c)
    for (x, y, z), (name, _, _) in list(c.blocks.items()):
        if name != AIR or (x, y, z) in prot or not (x1 <= x <= x2 and y1 <= y <= y2 and z1 <= z <= z2):
            continue
        if not full_block(get(c, x, y + 1, z)):
            continue
        walls_n = sum(1 for d in H4 if full_block(get(c, x + VEC[d][0], y, z + VEC[d][1])))
        if walls_n >= 2 and rng.random() < 0.18 * intensity:
            # upper corner only: never at head height on a walking line
            if not is_air(c, x, y - 1, z) or not is_air(c, x, y - 2, z):
                continue
            c.blocks[(x, y, z)] = ("minecraft:cobweb", (), None)


def overgrow_ground(c, x1, z1, x2, z2, g, rng, density=0.35, climate="temperate", trees=0, tree_kinds=("oak", "birch")):
    """Grass, flowers, shrubs and young trees on soil at ground level g (soil block at g)."""
    flora = FLOWERS_TROPICAL if climate == "tropical" else FLOWERS_TEMPERATE
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if get(c, x, g, z) in SOIL and is_air(c, x, g + 1, z) and rng.random() < density:
                if rng.random() < 0.06:
                    shrub(c, x, g + 1, z, rng, "minecraft:oak_leaves" if climate != "tropical" else "minecraft:jungle_leaves", 1)
                else:
                    plant(c, x, g + 1, z, rng.choice(flora) if rng.random() > 0.15 else rng.choice(["minecraft:tall_grass", "minecraft:large_fern"]))
    placed = 0
    attempts = 0
    while placed < trees and attempts < trees * 30:
        attempts += 1
        x, z = rng.randint(x1 + 2, x2 - 2), rng.randint(z1 + 2, z2 - 2)
        if get(c, x, g, z) in SOIL and all(is_air(c, x + dx, g + 1 + dy, z + dz) for dx in (-2, 0, 2) for dz in (-2, 0, 2) for dy in (0, 3)):
            if get(c, x, g + 1, z) != AIR:
                c.blocks.pop((x, g + 1, z), None)
            tree(c, x, g + 1, z, rng.choice(tree_kinds), rng)
            placed += 1


def finish(c: StructureCanvas):
    """Final pass every builder should call before returning: connections."""
    connect(c)
    return c
