"""Phase 17 natural orbital and lunar structures using real mod equipment and stratified loot."""
from __future__ import annotations

from nbt_lib import StructureCanvas
from .loot_p16 import _pool, _rare_bonus

ORBITAL_BIOMES = ["ad_astra:orbit"]
LUNAR_SURFACE_BIOMES = [
    "ad_astra:lunar_wastelands",
    "rocketnautics:lunar_highlands",
    "rocketnautics:lunar_maria",
]

HULL = "ad_astra:iron_plating"
STEEL = "ad_astra:steel_plating"
DESH = "ad_astra:desh_plating"
RIB = "ad_astra:iron_pillar"
S_RIB = "ad_astra:steel_pillar"
PANEL = "ad_astra:iron_panel"
FLOOR = "ad_astra:steel_factory_block"
GLASS = "ae2:quartz_glass"
LIGHT = "simplylight:illuminant_block_on"
STRIPE = "minecraft:orange_concrete"
DARK = "minecraft:polished_deepslate"
TI_CASE = "rocketnautics:titanium_casing"
TI_BLK = "rocketnautics:titanium_block"
SOLAR_BLUE = "minecraft:blue_stained_glass"
SOLAR_FRAME = "ad_astra:iron_plating_slab"
AIR = "minecraft:air"


def _box(c: StructureCanvas, x1: int, y1: int, z1: int, x2: int, y2: int, z2: int, block: str, props: dict | None = None):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for y in range(min(y1, y2), max(y1, y2) + 1):
            for z in range(min(z1, z2), max(z1, z2) + 1):
                c.set(x, y, z, block, props)


def _hollow(c: StructureCanvas, x1: int, y1: int, z1: int, x2: int, y2: int, z2: int, wall: str, floor: str | None = None, roof: str | None = None):
    _box(c, x1, y1, z1, x2, y2, z2, wall)
    _box(c, x1 + 1, y1 + 1, z1 + 1, x2 - 1, y2 - 1, z2 - 1, AIR)
    if floor:
        _box(c, x1 + 1, y1, z1 + 1, x2 - 1, y1, z2 - 1, floor)
    if roof:
        _box(c, x1 + 1, y2, z1 + 1, x2 - 1, y2, z2 - 1, roof)


def _solar_wing(c: StructureCanvas, x1: int, y: int, z1: int, x2: int, z2: int):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for z in range(min(z1, z2), max(z1, z2) + 1):
            edge = x in (x1, x2) or z in (z1, z2)
            c.set(x, y, z, RIB if edge else SOLAR_BLUE)


def _antenna(c: StructureCanvas, x: int, y: int, z: int, height: int):
    for dy in range(height):
        c.set(x, y + dy, z, "minecraft:iron_bars")
    c.set(x, y + height, z, "minecraft:end_rod", {"facing": "up"})


def _chest(c: StructureCanvas, x: int, y: int, z: int, facing: str, loot_key: str):
    c.place_loot_chest(x, y, z, f"ascension:chests/{loot_key}", facing=facing)


def _dock_ring(c: StructureCanvas, cx: int, cy: int, cz: int, axis: str = "x"):
    for d1 in (-2, -1, 0, 1, 2):
        for d2 in (-2, -1, 0, 1, 2):
            if abs(d1) == 2 or abs(d2) == 2:
                if abs(d1) == 2 and abs(d2) == 2:
                    continue
                if axis == "x":
                    c.set(cx, cy + d1, cz + d2, STRIPE if (d1 + d2) % 2 == 0 else S_RIB)
                else:
                    c.set(cx + d1, cy + d2, cz, STRIPE if (d1 + d2) % 2 == 0 else S_RIB)
            else:
                if axis == "x":
                    c.set(cx, cy + d1, cz + d2, AIR)
                else:
                    c.set(cx + d1, cy + d2, cz, AIR)


def build_orbital_relay_satellite() -> StructureCanvas:
    """Derelict long-range orbital relay satellite: 11-block forward parabolic dish with tripod feed horn, cylindrical pressurized telemetry bus, dual mast-mounted solar wings, RCS attitude pods, and walkable aft EVA airlock."""
    import math

    c = StructureCanvas(39, 21, 31)
    cx, cy = 19, 10

    WHITE = "immersiveengineering:sheetmetal_colored_white"
    LGRAY = "immersiveengineering:sheetmetal_colored_light_gray"
    ALU = "immersiveengineering:sheetmetal_aluminum"
    IRON_SM = "immersiveengineering:sheetmetal_iron"
    STEEL_SM = "immersiveengineering:sheetmetal_steel"
    COPPER_SM = "immersiveengineering:sheetmetal_copper"
    ORANGE_SM = "immersiveengineering:sheetmetal_colored_orange"
    CASING = "tfmg:heavy_machinery_casing"
    PLATES = "factory_blocks:large_plating"
    VENT = "factory_blocks:vent"
    MBOX = "factory_blocks:metalbox"
    CIRC = "factory_blocks:circuit"
    GCIRC = "factory_blocks:gcircuit"
    BCIRC = "factory_blocks:bcircuit"
    SCAF = "immersiveengineering:steel_scaffolding_standard"
    ASCAF = "immersiveengineering:alu_scaffolding_standard"
    GRATE = "immersiveengineering:steel_scaffolding_grate_top"
    AFENCE = "immersiveengineering:alu_fence"
    CELL_B = "immersiveengineering:slab_sheetmetal_colored_blue"
    CELL_K = "immersiveengineering:slab_sheetmetal_colored_black"
    CELL_STEEL = "immersiveengineering:slab_sheetmetal_steel"
    WIN = "minecraft:light_blue_stained_glass"
    TINT = "minecraft:tinted_glass"
    QUARTZ = "minecraft:smooth_quartz"
    DOOR = "mcwdoors:metal_windowed_door"
    LAMP = "ad_astra:small_white_industrial_lamp"
    BLIGHT = "simplylight:illuminant_light_blue_block_on"
    NW = {"waterlogged": "false"}
    SLAB_B = {"type": "bottom", "waterlogged": "false"}

    # ------------------------------------------------------------------ 1. Central Cylindrical/Octagonal Bus (X=15..23, Y=6..14, Z=12..21)
    bus_cells = set()
    for z in range(12, 22):
        for x in range(15, 24):
            for y in range(6, 15):
                dx, dy = abs(x - cx), abs(y - cy)
                if dx + dy > 6:
                    continue  # octagonal cylindrical cross-section
                if z in (12, 21) and dx + dy > 5:
                    continue
                bus_cells.add((x, y, z))

    n18 = [(a, b, d) for a in (-1, 0, 1) for b in (-1, 0, 1) for d in (-1, 0, 1) if 1 <= abs(a) + abs(b) + abs(d) <= 2]
    for x, y, z in bus_cells:
        on_skin = any((x + a, y + b, z + d) not in bus_cells for a, b, d in n18)
        if not on_skin:
            c.set(x, y, z, AIR)
            continue
        if z in (13, 17, 20) and (abs(x - cx) == 4 or abs(y - cy) == 4):
            blk = STEEL_SM if z == 17 else ORANGE_SM if (z == 13 and y >= cy) else COPPER_SM
        elif abs(x - cx) == 4 and y in (9, 10, 11) and z in (15, 16, 18, 19):
            blk = WIN if y == 10 else STEEL_SM
        elif y == 14 and x == cx and z in (15, 16, 18):
            blk = TINT
        elif y == 6:
            blk = PLATES if (x + z) % 2 == 0 else STEEL_SM
        elif z == 12:
            blk = COPPER_SM if (abs(x - cx) + abs(y - cy) <= 2) else STEEL_SM
        elif z == 21:
            blk = STEEL_SM if abs(x - cx) >= 3 or abs(y - cy) >= 3 else LGRAY
        else:
            blk = WHITE if y >= 10 else LGRAY
        c.set(x, y, z, blk)

    # Interior floor deck at Y=7 (leaving clear headroom Y=8..12)
    for x in range(16, 23):
        for z in range(13, 21):
            if (x, 8, z) in bus_cells and c.blocks[(x, 8, z)][0] == AIR:
                c.set(x, 7, z, "minecraft:light_gray_concrete" if x == cx else FLOOR)
    # Central solid anchor block for spacing.centralizar()
    c.set(cx, 7, 16, FLOOR)

    # ------------------------------------------------------------------ 2. Forward Parabolic High-Gain Dish (North: Z=3..11, 11-block diameter!)
    # Gimbal collar connecting bus (Z=12) to dish spine (Z=9..11)
    for z in (10, 11):
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if abs(dx) + abs(dy) <= 1:
                    c.set(cx + dx, cy + dy, z, CASING if (dx == 0 and dy == 0) else SCAF,
                          None if (dx == 0 and dy == 0) else NW)
    # Concave parabolic dish centered at (cx, cy, Z=9..6), radius 5.3
    for dx in range(-5, 6):
        for dy in range(-5, 6):
            r = math.hypot(dx, dy)
            if r > 5.35:
                continue
            # Paraboloid depth: center at Z=9, mid ring Z=8, outer rim Z=7
            z_dish = 9 if r < 2.2 else (8 if r < 4.0 else 7)
            blk = COPPER_SM if r < 1.3 else QUARTZ if r < 3.4 else ALU if r < 4.6 else STEEL_SM
            if r >= 4.6 and (abs(dx) <= 1 or abs(dy) <= 1):
                blk = ORANGE_SM
            c.set(cx + dx, cy + dy, z_dish, blk)
            # Ensure 6-connectivity between stepped rings
            if 2.0 <= r < 4.2:
                c.set(cx + dx, cy + dy, z_dish + 1, IRON_SM if r >= 3.4 else QUARTZ)
            elif r >= 4.2:
                c.set(cx + dx, cy + dy, 8, STEEL_SM)

    # Feed horn & 4-leg tripod converging at (cx, cy, Z=3)
    for z in range(4, 10):
        c.set(cx, cy, z, SCAF if z >= 7 else AFENCE, NW)
    c.set(cx, cy, 4, CASING)
    c.set(cx, cy, 3, COPPER_SM)
    c.set(cx, cy, 2, "minecraft:end_rod", {"facing": "north"})
    for sdx, sdy in ((0, 4), (0, -4), (4, 0), (-4, 0)):
        _ref_strut(c, (cx + sdx, cy + sdy, 7), (cx, cy, 4), AFENCE, NW, keep=True)

    # ------------------------------------------------------------------ 3. Dual Mast-Mounted Solar Wings (West X=1..14, East X=24..37)
    for sgn in (-1, 1):
        # Rotary drive pod attached to bus side (X=14 / X=24)
        pod_x = cx + sgn * 5
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if abs(dy) + abs(dz) <= 1:
                    c.set(pod_x, cy + dy, 16 + dz, CASING if (dy == 0 and dz == 0) else STEEL_SM)
        # Continuous aluminum spar from X=13..2 / X=25..36 at Y=10, Z=16
        for i in range(1, 14):
            x = pod_x + sgn * i
            c.set(x, cy, 16, ASCAF, NW)
            if i in (1, 7):
                continue  # inter-panel structural gap bridged by spar
            for dz in (-3, -2, -1, 1, 2, 3):
                # Subtle derelict micrometeorite tear on far East outer corner
                if sgn == 1 and i >= 11 and dz >= 2:
                    continue
                edge = abs(dz) == 3 or i in (2, 8, 13)
                blk = CELL_STEEL if edge else CELL_K if i in (4, 10) else CELL_B
                c.set(x, cy, 16 + dz, blk, SLAB_B)
        c.set(pod_x + sgn * 13, cy, 16, STEEL_SM)
        # Struts bracing wing root to bus hull
        _ref_strut(c, (pod_x + sgn * 2, cy, 16), (cx + sgn * 4, cy + 2, 16), SCAF, NW, keep=True)
        _ref_strut(c, (pod_x + sgn * 2, cy, 16), (cx + sgn * 4, cy - 2, 16), SCAF, NW, keep=True)

    # ------------------------------------------------------------------ 4. Dorsal Telemetry Mast, Ventral Sensor & RCS Attitude Pods
    # Dorsal mast (Y=15..19, Z=17)
    c.set(cx, 15, 17, CASING)
    c.set(cx, 16, 17, SCAF, NW)
    c.set(cx, 17, 17, AFENCE, NW)
    c.set(cx, 18, 17, AFENCE, NW)
    c.set(cx, 19, 17, "minecraft:red_stained_glass")
    c.set(cx - 1, 17, 17, "minecraft:lightning_rod", {"facing": "west", "powered": "false", "waterlogged": "false"})
    c.set(cx + 1, 17, 17, "minecraft:lightning_rod", {"facing": "east", "powered": "false", "waterlogged": "false"})
    # Ventral radiator & downward RCS pod (Y=2..5, Z=16)
    for y in range(3, 6):
        c.set(cx, y, 16, SCAF, NW)
        for dx in (-2, -1, 1, 2):
            c.set(cx + dx, y, 16, IRON_SM if (abs(dx) == 2 or y == 3) else QUARTZ)
    c.set(cx, 2, 16, "rocketnautics:rcs_thruster", {"facing": "down"})
    # Side aft RCS thrusters on short mounted booms (Z=20)
    c.set(14, cy, 20, "rocketnautics:rcs_thruster", {"facing": "west"})
    c.set(24, cy, 20, "rocketnautics:rcs_thruster", {"facing": "east"})
    c.set(15, cy, 20, CASING)
    c.set(23, cy, 20, CASING)

    # ------------------------------------------------------------------ 5. Aft Walkable Airlock & EVA Approach Platform (South: Z=21..29)
    for z in range(21, 27):
        for x in range(17, 22):
            for y in range(7, 13):
                wx, wy, wz = x in (17, 21), y in (7, 12), z in (21, 26)
                if wx and wy:
                    continue
                if wx or wy or wz:
                    if y == 7:
                        blk = "minecraft:light_gray_concrete" if x == cx else HULL
                    elif y == 12:
                        blk = BLIGHT if (x == cx and z == 24) else STEEL_SM if z in (21, 24, 26) else LGRAY
                    elif z == 26:
                        blk = ORANGE_SM if y == 11 else STEEL_SM
                    elif z == 24 and wx and y in (9, 10):
                        blk = WIN
                    else:
                        blk = WHITE if y in (8, 9) else LGRAY
                    c.set(x, y, z, blk)
                else:
                    c.set(x, y, z, AIR)
    # Hand-openable inner & outer doors
    for dz_door in (21, 26):
        c.place_door(cx, 8, dz_door, DOOR, facing="south")
        c.set(cx, 10, dz_door, WIN)
        c.set(cx, 11, dz_door, BLIGHT)
    for y in (8, 9, 10):
        c.set(cx, y, 20, AIR)
        c.set(cx, y, 22, AIR)
        c.set(cx, y, 25, AIR)

    # External EVA docking platform (Z=27..29)
    for z in range(27, 30):
        for x in range(17, 22):
            rim = x in (17, 21) or z == 29
            c.set(x, 7, z, ORANGE_SM if (z == 29 and 18 <= x <= 20) else STEEL_SM if z == 29 else SCAF if rim else GRATE,
                  None if z == 29 else NW)
            if x in (17, 21) and z < 29:
                c.set(x, 8, z, AFENCE, NW)
        c.set(cx, 6, z, SCAF, NW)
    _ref_strut(c, (cx, 6, 21), (cx, 6, 27), SCAF, NW, keep=True)

    # ------------------------------------------------------------------ 6. Interior: Telemetry Core, Sputnik & Comms Vault
    # Airlock equipment
    c.set(18, 8, 24, "ad_astra:oxygen_distributor", {"face": "floor", "facing": "east", "lit": "false", "powered": "false"})
    c.set(20, 8, 24, "minecraft:barrel", {"facing": "up", "open": "false"})
    c.set(20, 9, 24, "create:gray_toolbox", {"facing": "west", "waterlogged": "false"})

    # Central Sputnik telemetry core on north pedestal (Z=14)
    c.set(cx, 8, 14, CASING)
    c.set(cx, 9, 14, "rocketnautics:sputnik")
    # West telemetry & storage rack (X=16, Z=15..19)
    c.set(16, 8, 15, "computercraft:computer_advanced", {"facing": "east", "state": "off"})
    c.set(16, 9, 15, "computercraft:wireless_modem_advanced", {"facing": "east", "on": "false", "waterlogged": "false"})
    c.set(16, 8, 16, "computercraft:disk_drive", {"facing": "east", "state": "empty"})
    c.set(16, 9, 16, CIRC)
    c.set(16, 8, 17, MBOX)
    c.set(16, 9, 17, BCIRC)
    _chest(c, 16, 8, 19, "east", "p17_orbital_comms")  # Chest 1 — clear lid!
    # East stabilizer, spare solar panel & vault (X=22, Z=15..19)
    c.set(22, 8, 15, "rocketnautics:magnetic_stabilizer", {"powered": "false"})
    c.set(22, 9, 15, VENT)
    c.set(22, 8, 16, "ad_astra:solar_panel", {"facing": "west", "lit": "false", "powered": "false"})
    c.set(22, 8, 17, MBOX)
    c.set(22, 9, 17, GCIRC)
    _chest(c, 22, 8, 19, "west", "p17_orbital_comms_vault")  # Chest 2 — clear lid!
    # North instrument console flanking Sputnik
    c.set(17, 8, 13, MBOX)
    c.set(17, 9, 13, VENT)
    c.set(21, 8, 13, MBOX)
    c.set(21, 9, 13, VENT)
    # Ceiling lamps
    for lx, lz in ((18, 16), (20, 16), (19, 19)):
        if c.blocks.get((lx, 13, lz), (AIR,))[0] != AIR:
            c.set(lx, 12, lz, LAMP, {"face": "ceiling", "facing": "north"})

    return c


def build_orbital_shipyard_berth() -> StructureCanvas:
    """Derelict orbital shipyard drydock: 2-deck control tower & workshop, C-frame gantry arches, suspended crane, partially assembled spacecraft stage, dual walkways, solar masts, and docking collar."""
    c = StructureCanvas(47, 23, 35)
    cz = 17

    WHITE = "immersiveengineering:sheetmetal_colored_white"
    LGRAY = "immersiveengineering:sheetmetal_colored_light_gray"
    ALU = "immersiveengineering:sheetmetal_aluminum"
    IRON_SM = "immersiveengineering:sheetmetal_iron"
    STEEL_SM = "immersiveengineering:sheetmetal_steel"
    COPPER_SM = "immersiveengineering:sheetmetal_copper"
    ORANGE_SM = "immersiveengineering:sheetmetal_colored_orange"
    CASING = "tfmg:heavy_machinery_casing"
    PLATES = "factory_blocks:large_plating"
    LPIPES = "factory_blocks:large_pipes"
    HAZARD = "factory_blocks:hazard"
    RUST = "factory_blocks:rust"
    VENT = "factory_blocks:vent"
    MBOX = "factory_blocks:metalbox"
    CIRC = "factory_blocks:circuit"
    GCIRC = "factory_blocks:gcircuit"
    BCIRC = "factory_blocks:bcircuit"
    SCAF = "immersiveengineering:steel_scaffolding_standard"
    ASCAF = "immersiveengineering:alu_scaffolding_standard"
    GRATE = "immersiveengineering:steel_scaffolding_grate_top"
    SFENCE = "immersiveengineering:steel_fence"
    AFENCE = "immersiveengineering:alu_fence"
    CELL_B = "immersiveengineering:slab_sheetmetal_colored_blue"
    CELL_K = "immersiveengineering:slab_sheetmetal_colored_black"
    CELL_STEEL = "immersiveengineering:slab_sheetmetal_steel"
    WIN = "minecraft:light_blue_stained_glass"
    TINT = "minecraft:tinted_glass"
    QUARTZ = "minecraft:smooth_quartz"
    DOOR = "mcwdoors:metal_windowed_door"
    LAMP = "ad_astra:small_white_industrial_lamp"
    BLIGHT = "simplylight:illuminant_light_blue_block_on"
    NW = {"waterlogged": "false"}
    SLAB_B = {"type": "bottom", "waterlogged": "false"}

    # ------------------------------------------------------------------ 1. Main Spine Keel & Ventral Radiators (X=7..43, Y=4..6)
    for x in range(7, 44):
        ring = (x - 7) % 6 == 0 or x in (7, 43)
        for z in (15, 19):
            c.set(x, 5, z, SCAF, NW)
            c.set(x, 6, z, STEEL_SM if ring else SCAF, None if ring else NW)
        c.set(x, 5, cz, SCAF, NW)
        if ring:
            for z in range(15, 20):
                c.set(x, 5, z, STEEL_SM)
                c.set(x, 6, z, STEEL_SM)
    # Central solid anchor block near (23, 6, 17) for spacing.centralizar()
    for x in range(21, 26):
        for z in range(16, 19):
            c.set(x, 6, z, FLOOR)

    # Ventral thermal radiators under keel (X=15 and X=33, Y=1..4)
    for rx in (15, 33):
        for y in range(1, 6):
            c.set(rx, y, cz, SCAF, NW)
            if y < 5:
                for dz in (-3, -2, -1, 1, 2, 3):
                    edge = y in (1, 4) or abs(dz) == 3
                    c.set(rx, y, cz + dz, IRON_SM if edge else QUARTZ if y % 2 == 0 else LGRAY)
        c.set(rx, 4, cz, STEEL_SM)

    # ------------------------------------------------------------------ 2. Control Tower & Propulsion Workshop (West: X=5..17, Y=6..18, Z=10..24)
    # Lower deck (Workshop): X=5..17, Y=6..12, Z=10..24 (chamfered octagonal corners)
    lower_cells = set()
    for x in range(5, 18):
        for z in range(10, 25):
            dx, dz = abs(x - 11), abs(z - cz)
            if dx + dz > 11:
                continue
            for y in range(6, 13):
                if y == 6 and (dx > 5 or dz > 6):
                    continue
                lower_cells.add((x, y, z))

    # Upper deck (Shipyard Command Bridge): X=6..17, Y=12..18, Z=12..22 (overlooking drydock!)
    upper_cells = set()
    for x in range(6, 18):
        for z in range(12, 23):
            dx, dz = abs(x - 11.5), abs(z - cz)
            if dx + dz > 8.5:
                continue
            for y in range(12, 19):
                if y == 18 and (dx > 4.5 or dz > 3.5):
                    continue
                upper_cells.add((x, y, z))

    tower_cells = lower_cells | upper_cells
    n18 = [(a, b, d) for a in (-1, 0, 1) for b in (-1, 0, 1) for d in (-1, 0, 1) if 1 <= abs(a) + abs(b) + abs(d) <= 2]
    for x, y, z in tower_cells:
        on_skin = any((x + a, y + b, z + d) not in tower_cells for a, b, d in n18)
        if not on_skin:
            c.set(x, y, z, AIR)
            continue
        if y >= 13:
            if y == 18:
                blk = STEEL_SM if x in (7, 11, 16) else LGRAY
            elif x == 17 and y in (14, 15, 16) and 14 <= z <= 20:
                blk = WIN  # Panoramic drydock observation window
            elif z in (12, 22) and y in (14, 15) and x in (9, 10, 13, 14):
                blk = TINT
            elif y == 17:
                blk = ORANGE_SM if x == 17 or z in (12, 22) else STEEL_SM
            elif x in (6, 11, 17) and z in (12, 17, 22):
                blk = STEEL_SM
            else:
                blk = WHITE if y in (14, 15) else LGRAY
        else:
            if y == 6:
                blk = STEEL_SM if (x + z) % 2 == 0 else PLATES
            elif y == 12:
                blk = STEEL_SM if z in (11, 14, 17, 20, 23) else LGRAY
            elif y == 11:
                blk = ORANGE_SM if x in (5, 17) or z in (10, 24) else STEEL_SM
            elif x == 5 and y in (9, 10) and z in (14, 15, 19, 20):
                blk = WIN
            elif z in (10, 24) and y in (9, 10) and x in (8, 9, 13, 14):
                blk = WIN
            elif x == 17 and y in (9, 10) and z in (13, 14, 20, 21):
                blk = WIN
            elif (x * 7 + y * 11 + z * 5) % 61 == 0 and y in (8, 9):
                blk = RUST
            else:
                blk = WHITE if y in (8, 9, 10) else LGRAY
        c.set(x, y, z, blk)

    # Interior floor decks (Workshop Y=7, Control Bridge Y=13)
    for x, y, z in tower_cells:
        if y == 7 and (x, 8, z) in tower_cells and c.blocks[(x, 8, z)][0] == AIR:
            if z in (16, 17, 18) or x in (11, 12):
                c.set(x, 7, z, "minecraft:light_gray_concrete")
            elif x == 15 and 13 <= z <= 21:
                c.set(x, 7, z, HAZARD)
            else:
                c.set(x, 7, z, HULL)
        if y == 13 and (x, 14, z) in upper_cells and c.blocks[(x, 14, z)][0] == AIR:
            c.set(x, 13, z, "minecraft:polished_andesite" if x >= 11 else FLOOR)

    # Roof vents, telemetry mast & comms dish (Y=18..22)
    for z in (15, 19):
        c.set(9, 19, z, VENT)
        c.set(14, 19, z, VENT)
    # Comms antenna mast at (10, 19..22, 17)
    c.set(10, 19, cz, CASING)
    c.set(10, 20, cz, AFENCE, NW)
    c.set(10, 21, cz, AFENCE, NW)
    c.set(10, 22, cz, "minecraft:red_stained_glass")
    c.set(9, 21, cz, "minecraft:lightning_rod", {"facing": "west", "powered": "false", "waterlogged": "false"})
    c.set(11, 21, cz, "minecraft:lightning_rod", {"facing": "east", "powered": "false", "waterlogged": "false"})

    # ------------------------------------------------------------------ 3. Mast-Mounted Solar Wings on West Side of Tower (X=1..6, Z=2..32)
    # Vertical truss boom on west wall of tower (X=4, Y=11..15, Z=15..19)
    for z in range(15, 20):
        c.set(4, 12, z, SCAF, NW)
        c.set(4, 14, z, ASCAF, NW)
    c.set(5, 13, cz, CASING)
    c.set(4, 13, cz, CASING)
    c.set(3, 13, cz, CASING)
    # Continuous solar wing spar extending North (Z=2..14) and South (Z=20..32) at X=3, Y=13
    for sgn in (-1, 1):
        for step_i in range(1, 16):
            z = cz + sgn * step_i
            c.set(3, 13, z, ASCAF, NW)
            if step_i <= 2 or step_i % 6 == 0:
                continue
            for dx in (-2, -1, 1, 2):
                x = 3 + dx
                # Subtle micrometeorite damage on far north tip (zero loose blocks)
                if sgn == -1 and step_i >= 13 and dx == -2:
                    continue
                edge = abs(dx) == 2 or step_i in (3, 15)
                blk = CELL_STEEL if edge else CELL_K if step_i % 6 == 3 else CELL_B
                c.set(x, 13, z, blk, SLAB_B)
        c.set(3, 13, cz + sgn * 15, STEEL_SM)
    _ref_strut(c, (3, 13, 11), (6, 12, 13), SCAF, NW, keep=True)
    _ref_strut(c, (3, 13, 23), (6, 12, 21), SCAF, NW, keep=True)

    # ------------------------------------------------------------------ 4. Drydock Gantry Arches & Overhead Crane (X=18..41, Y=5..19, Z=8..26)
    arch_xs = (20, 26, 32, 38)
    # Longitudinal side beams at Z=8 and Z=26 (bottom Y=6 and top Y=18)
    for z in (8, 26):
        for x in range(18, 42):
            c.set(x, 6, z, STEEL_SM if x in arch_xs else SCAF, None if x in arch_xs else NW)
            c.set(x, 18, z, STEEL_SM if x in arch_xs else SCAF, None if x in arch_xs else NW)
            if x in (18, 41):
                c.set(x, 7, z, CASING)
                c.set(x, 17, z, CASING)
        # Tie west end of gantry beams cleanly into tower hull
        _ref_strut(c, (18, 6, z), (15, 7, 11 if z < cz else 23), SCAF, NW, keep=True)
        _ref_strut(c, (18, 18, z), (16, 16, 13 if z < cz else 21), SCAF, NW, keep=True)

    # 4 heavy gantry portal arches wrapping around the drydock bay
    for ax in arch_xs:
        is_end = ax in (20, 38)
        for z in range(8, 27):
            c.set(ax, 6, z, ORANGE_SM if (is_end and z in (12, 22)) else STEEL_SM if z in (8, 12, 17, 22, 26) else SCAF,
                  None if (is_end and z in (12, 22)) or z in (8, 12, 17, 22, 26) else NW)
            c.set(ax, 18, z, STEEL_SM if z in (8, 14, 17, 20, 26) else ASCAF,
                  None if z in (8, 14, 17, 20, 26) else NW)
        # Side vertical columns (Z=8 and Z=26) with beveled haunches
        for z in (8, 26):
            for y in range(6, 19):
                blk = ORANGE_SM if (is_end and y in (11, 12)) else CASING if y in (6, 12, 18) else SCAF
                c.set(ax, y, z, blk, None if blk != SCAF else NW)
            inner_z = 9 if z == 8 else 25
            c.set(ax, 7, inner_z, SCAF, NW)
            c.set(ax, 17, inner_z, SCAF, NW)
            c.set(ax, 16, inner_z, BLIGHT if is_end else SCAF, None if is_end else NW)

    # Overhead traveling gantry crane trolley at X=29..31, Y=16..19
    for x in (29, 30, 31):
        for z in range(8, 27):
            c.set(x, 19, z, ORANGE_SM if (x == 30 and 14 <= z <= 20) else STEEL_SM if z in (8, 26) else SCAF,
                  None if (x == 30 and 14 <= z <= 20) or z in (8, 26) else NW)
    # Crane hoist arm reaching down onto spacecraft fuselage at X=30, Z=17, Y=14..18
    for y in range(14, 19):
        c.set(30, y, cz, CASING if y in (18, 15) else SCAF, None if y in (18, 15) else NW)
    c.set(30, 14, cz - 1, SCAF, NW)
    c.set(30, 14, cz + 1, SCAF, NW)

    # ------------------------------------------------------------------ 5. Dual Service Walkways & East Docking Collar (X=18..45)
    # Distribution deck right outside Tower East door (X=18..20, Y=7, Z=11..23)
    for x in range(18, 21):
        for z in range(11, 24):
            rim = z in (11, 23) or (x == 20 and 13 <= z <= 21)
            c.set(x, 7, z, STEEL_SM if rim else GRATE, None if rim else NW)
            if x == 20 and 14 <= z <= 20:
                c.set(x, 8, z, AFENCE, NW)
        c.set(x, 8, 11, AFENCE, NW)
        c.set(x, 8, 23, AFENCE, NW)
    # Connect deck to keel below
    for z in (12, 17, 22):
        c.set(19, 6, z, SCAF, NW)

    # North & South catwalks running along drydock bay (X=21..41, Z=11..12 and Z=22..23, Y=7)
    for x in range(21, 42):
        for z in (11, 12, 22, 23):
            c.set(x, 7, z, GRATE if z in (12, 22) else STEEL_SM, NW if z in (12, 22) else None)
        # Outer handrails (continuous except at gantry columns)
        if x not in arch_xs:
            c.set(x, 8, 11, AFENCE, NW)
            c.set(x, 8, 23, AFENCE, NW)
        # Struts down to arch bottom beams
        if x in arch_xs:
            c.set(x, 7, 10, SCAF, NW)
            c.set(x, 7, 9, SCAF, NW)
            c.set(x, 7, 24, SCAF, NW)
            c.set(x, 7, 25, SCAF, NW)

    # East transverse bridge & octagonal docking collar (X=41..45, Z=11..23)
    for x in range(41, 45):
        for z in range(11, 24):
            if x >= 43 and (z < 14 or z > 20):
                continue
            rim = z in (11, 23) or x == 44
            c.set(x, 7, z, ORANGE_SM if (x == 44 and 15 <= z <= 19) else STEEL_SM if rim else GRATE,
                  None if rim else NW)
    # East docking collar ring at X=44, Z=13..21, Y=8..13
    collar_yz = [
        (8, 13), (9, 13), (10, 13), (11, 13), (11, 14), (12, 14), (12, 15), (12, 16), (12, 17),
        (12, 18), (12, 19), (12, 20), (11, 20), (11, 21), (10, 21), (9, 21), (8, 21),
        (8, 14), (8, 20),
    ]
    for y, z in collar_yz:
        is_light = (y, z) in ((10, 13), (10, 21), (12, 17))
        c.set(44, y, z, BLIGHT if is_light else ORANGE_SM if (y + z) % 2 == 0 else STEEL_SM)
    c.set(43, 9, 13, "rocketnautics:hose_anchor", {"facing": "north"})
    c.set(43, 9, 21, "rocketnautics:hose_anchor", {"facing": "south"})

    # ------------------------------------------------------------------ 6. Partially Assembled Spacecraft Stage in Drydock Cradle (X=22..38, Y=8..13, Z=15..19)
    # Cradle stanchions linking spacecraft hull cleanly down to keel (X=26 and X=32)
    for cx_cr in (26, 32):
        for dz in (-2, 0, 2):
            c.set(cx_cr, 7, cz + dz, CASING if dz == 0 else SCAF, None if dz == 0 else NW)
            c.set(cx_cr, 8, cz + dz, STEEL_SM if dz == 0 else SCAF, None if dz == 0 else NW)
        # Side access catwalk bridges so player can walk right up to inspect the spacecraft engines!
        for z in (13, 14, 20, 21):
            c.set(cx_cr, 7, z, GRATE, NW)

    # Spacecraft fuselage core (octagonal cross-section, X=23..36, Y=9..13, Z=15..19)
    for x in range(23, 37):
        for y in range(9, 14):
            for z in range(15, 20):
                dy, dz = abs(y - 11), abs(z - cz)
                if dy == 2 and dz == 2:
                    continue
                on_shell = dy == 2 or dz == 2 or x in (23, 36)
                if not on_shell:
                    # Open internal frame visible at X=29..31 (mid-assembly!)
                    if 29 <= x <= 31:
                        c.set(x, y, z, "create:fluid_tank", {"bottom": "false", "top": "false", "shape": "plain"})
                    else:
                        c.set(x, y, z, STEEL_SM)
                    continue
                if 29 <= x <= 31 and dz == 2 and y == 11:
                    c.set(x, y, z, "tfmg:steel_pipe")
                elif x in (24, 28, 32, 36):
                    c.set(x, y, z, STEEL_SM)
                elif x in (25, 34):
                    c.set(x, y, z, ORANGE_SM)
                elif x == 23 and dy <= 1 and dz <= 1:
                    c.set(x, y, z, TINT if (y == 11 and dz == 0) else WHITE)
                else:
                    c.set(x, y, z, WHITE if y >= 11 else LGRAY)
    # Nose cone (West end X=22)
    for y in (10, 11, 12):
        for z in (16, 17, 18):
            if abs(y - 11) + abs(z - cz) <= 1:
                c.set(22, y, z, LGRAY if (y == 11 and z == cz) else WHITE)
    c.set(21, 11, cz, CASING)
    # Propulsion cluster (East end X=37..38) — recoverable Era VI-VII space engines!
    c.set(37, 11, cz, "rocketnautics:thruster_mount", {"facing": "east"})
    c.set(38, 11, cz, "rocketnautics:engine_nozzle", {"facing": "east", "nozzle_type": "2"})
    c.set(37, 11, cz - 1, "ad_astranautics:steel_engine", {"facing": "east", "lit": "false", "power": "0"})
    c.set(37, 11, cz + 1, "rocketnautics:rocket_thruster", {"facing": "east"})
    c.set(37, 12, cz, "rocketnautics:engine_pipes", {"facing": "east", "pipe_type": "1"})
    c.set(37, 10, cz, "rocketnautics:engine_pipes", {"facing": "east", "pipe_type": "1"})
    # RCS attitude thrusters on fuselage flanks
    c.set(25, 11, 14, "rocketnautics:rcs_thruster", {"facing": "north"})
    c.set(25, 11, 20, "rocketnautics:rcs_thruster", {"facing": "south"})

    # ------------------------------------------------------------------ 7. South Airlock & EVA Entry Deck (X=9..13, Y=7..12, Z=24..31)
    for z in range(24, 30):
        for x in range(9, 14):
            for y in range(7, 13):
                wx, wy, wz = x in (9, 13), y in (7, 12), z in (24, 29)
                if wx and wy:
                    continue
                if wx or wy or wz:
                    if y == 7:
                        blk = "minecraft:light_gray_concrete" if x == 11 else HULL
                    elif y == 12:
                        blk = BLIGHT if (x == 11 and z == 27) else STEEL_SM if z in (24, 27, 29) else LGRAY
                    elif z == 29:
                        blk = ORANGE_SM if y == 11 else STEEL_SM
                    elif z == 27 and wx and y in (9, 10):
                        blk = WIN
                    else:
                        blk = WHITE if y in (8, 9) else LGRAY
                    c.set(x, y, z, blk)
                else:
                    c.set(x, y, z, AIR)
    # Hand-openable doors on South Airlock (Z=24, Z=29) & East Drydock Exit (X=17, Z=17)
    for dz_door in (24, 29):
        c.place_door(11, 8, dz_door, DOOR, facing="south")
        c.set(11, 10, dz_door, WIN)
        c.set(11, 11, dz_door, BLIGHT)
    c.place_door(17, 8, cz, DOOR, facing="east")
    c.set(17, 10, cz, WIN)
    c.set(17, 11, cz, BLIGHT)
    # Clear air right inside/outside doors
    for y in (8, 9, 10):
        c.set(11, y, 23, AIR)
        c.set(11, y, 25, AIR)
        c.set(11, y, 28, AIR)
        c.set(16, y, cz, AIR)
        c.set(18, y, cz, AIR)

    # South external EVA landing platform (Z=30..32)
    for z in range(30, 33):
        for x in range(9, 14):
            rim = x in (9, 13) or z == 32
            c.set(x, 7, z, ORANGE_SM if (z == 32 and 10 <= x <= 12) else STEEL_SM if z == 32 else SCAF if rim else GRATE,
                  None if z == 32 else NW)
            if x in (9, 13) and z < 32:
                c.set(x, 8, z, AFENCE, NW)
        c.set(11, 6, z, SCAF, NW)
    _ref_strut(c, (11, 6, 24), (11, 6, 30), SCAF, NW, keep=True)

    # ------------------------------------------------------------------ 8. Interiors: Airlock, Propulsion Workshop & Command Bridge
    # --- South Airlock (Z=25..28, Y=8) ---
    c.set(10, 8, 27, "ad_astra:oxygen_loader", {"facing": "east", "lit": "false", "powered": "false"})
    c.set(10, 8, 26, MBOX)
    c.set(12, 8, 27, "minecraft:barrel", {"facing": "up", "open": "false"})
    c.set(12, 9, 27, "create:gray_toolbox", {"facing": "west", "waterlogged": "false"})

    # --- Internal Ladder Shaft (Workshop Y=8 -> Command Bridge Y=14) ---
    for y in range(8, 15):
        c.set(7, y, cz, "ad_astra:steel_pillar", {"axis": "y"})
        c.set(8, y, cz, "minecraft:ladder", {"facing": "east", "waterlogged": "false"})
    c.set(8, 15, cz, AIR)
    c.set(8, 16, cz, AIR)
    c.set(9, 14, cz, AIR)
    c.set(9, 15, cz, AIR)
    c.set(8, 14, cz - 1, AFENCE, NW)
    c.set(8, 14, cz + 1, AFENCE, NW)

    # --- Propulsion Workshop (Lower Deck, Floor Y=7, Y=8..11) ---
    # North engineering bench (Z=12, X=9..14) — Mechanical Crafter (cited in quest!) + industrial casing
    c.set(9, 8, 12, CASING)
    c.set(9, 9, 12, LPIPES)
    c.set(10, 8, 12, "create:mechanical_crafter", {"facing": "south", "pointing": "up"})
    c.set(11, 8, 12, CASING)
    c.set(12, 8, 12, "minecraft:polished_andesite_stairs", {"facing": "north", "half": "top", "shape": "straight", "waterlogged": "false"})
    c.set(12, 9, 12, "create:gray_toolbox", {"facing": "south", "waterlogged": "false"})
    c.set(13, 8, 12, "refurbished_furniture:birch_storage_cabinet", {"facing": "south", "hinge": "left", "open": "false"})
    _chest(c, 14, 8, 12, "south", "p17_shipyard_tech")  # Chest 1 — clear lid!
    # West tool & spare-parts wall (X=7, Z=13..15 and Z=19..21)
    c.set(7, 8, 14, MBOX)
    c.set(7, 9, 14, CIRC)
    c.set(7, 8, 20, "minecraft:barrel", {"facing": "up", "open": "false"})
    c.set(7, 8, 21, "refurbished_furniture:birch_crate", {"open": "false"})
    # South-East diagnostic racks (Z=22, X=13..15)
    c.set(13, 8, 22, MBOX)
    c.set(13, 9, 22, GCIRC)
    c.set(14, 8, 22, MBOX)
    c.set(14, 9, 22, VENT)
    c.set(15, 8, 22, CASING)
    c.set(15, 9, 22, LPIPES)
    # Workshop ceiling lights
    for lx, lz in ((10, 15), (14, 15), (10, 19), (14, 19)):
        if c.blocks.get((lx, 12, lz), (AIR,))[0] != AIR:
            c.set(lx, 11, lz, LAMP, {"face": "ceiling", "facing": "north"})

    # --- Shipyard Command Bridge (Upper Deck, Floor Y=13, Y=14..17) ---
    # Panoramic east console desk overlooking the drydock bay (X=15, Z=14..20)
    for z in range(14, 21):
        c.set(15, 14, z, "minecraft:polished_andesite_stairs", {"facing": "east", "half": "top", "shape": "straight", "waterlogged": "false"})
    c.set(15, 15, 15, "computercraft:monitor_normal", {"facing": "west"})
    c.set(15, 15, 17, "computercraft:computer_normal", {"facing": "west", "state": "off"})
    c.set(15, 15, 19, "computercraft:monitor_normal", {"facing": "west"})
    c.set(15, 15, 14, "minecraft:lever", {"face": "floor", "facing": "west", "powered": "false"})
    c.set(15, 15, 20, "minecraft:lever", {"face": "floor", "facing": "west", "powered": "false"})
    for z in (15, 17, 19):
        c.set(13, 14, z, "create:orange_seat" if z == 17 else "create:light_blue_seat", NW)
    # Central holographic spacecraft schematic table
    c.set(11, 14, cz, "rocketnautics:hologram_block")
    # North data & telemetry rack (Z=13, X=10..13)
    c.set(10, 14, 13, CASING)
    c.set(11, 14, 13, MBOX)
    c.set(11, 15, 13, BCIRC)
    c.set(12, 14, 13, "minecraft:lectern", {"facing": "south", "has_book": "false", "powered": "false"})
    # South vault alcove (Z=21, X=10..13) — Chest 2 (p17_shipyard_vault) with clear lid!
    c.set(10, 14, 21, "refurbished_furniture:birch_storage_cabinet", {"facing": "north", "hinge": "left", "open": "false"})
    _chest(c, 11, 14, 21, "north", "p17_shipyard_vault")
    c.set(12, 14, 21, "minecraft:barrel", {"facing": "up", "open": "false"})
    # Bridge ceiling lights
    for lx, lz in ((11, 15), (11, 19), (14, 17)):
        if c.blocks.get((lx, 18, lz), (AIR,))[0] != AIR:
            c.set(lx, 17, lz, LAMP, {"face": "ceiling", "facing": "north"})

    _ref_connect_steel_pipes(c)
    return c


def _ref_strut(c: StructureCanvas, a: tuple[int, int, int], b: tuple[int, int, int], block: str, props: dict | None = None, keep: bool = False):
    """6-connected strut between two 3D points (each step shares a face with the previous)."""
    n = max(abs(q - p) for p, q in zip(a, b)) or 1
    prev = list(a)
    if not (keep and prev and tuple(prev) in c.blocks and c.blocks[tuple(prev)][0] != AIR):
        c.set(*prev, block, props)
    for i in range(1, n + 1):
        for ax in (1, 0, 2):
            v = round(a[ax] + (b[ax] - a[ax]) * i / n)
            if v != prev[ax]:
                prev[ax] = v
                pos = tuple(prev)
                if not (keep and pos in c.blocks and c.blocks[pos][0] != AIR):
                    c.set(*pos, block, props)


def _ref_bullet_tank(c: StructureCanvas, cx: int, cy: int, z1: int, z2: int, r: float, wall: str, alt: str, band: str, stripe: str, wear_seed: int = 0):
    """Horizontal cylindrical propellant tank with tapered hemispherical endcaps, ribs, and service band."""
    import math

    cap = 3
    mid = (z1 + z2) // 2
    cells = set()
    for z in range(z1, z2 + 1):
        if z < z1 + cap:
            t = (z1 + cap - z) / cap
            rr = r * math.sqrt(max(0.08, 1.0 - t * t * 0.92))
        elif z > z2 - cap:
            t = (z - (z2 - cap)) / cap
            rr = r * math.sqrt(max(0.08, 1.0 - t * t * 0.92))
        else:
            rr = r
        lim = math.ceil(rr) + 1
        for dx in range(-lim, lim + 1):
            for dy in range(-lim, lim + 1):
                if math.hypot(dx, dy) <= rr + 0.25:
                    cells.add((cx + dx, cy + dy, z))
    n18 = [(a, b, d) for a in (-1, 0, 1) for b in (-1, 0, 1) for d in (-1, 0, 1) if 1 <= abs(a) + abs(b) + abs(d) <= 2]
    for x, y, z in cells:
        on_skin = any((x + a, y + b, z + d) not in cells for a, b, d in n18)
        if not on_skin:
            c.set(x, y, z, AIR)
            continue
        if z in (z1, z2):
            blk = "tfmg:heavy_machinery_casing"
        elif z in (z1 + 1, z2 - 1, z1 + cap, z2 - cap, mid):
            blk = band
        elif z in (mid - 1, mid + 1):
            blk = stripe
        elif (x * 7 + y * 13 + z * 5 + wear_seed) % 53 == 0 and y >= cy:
            blk = "factory_blocks:rust"
        else:
            blk = wall
        c.set(x, y, z, blk)


def _ref_sphere_tank(c: StructureCanvas, cx: int, cy: int, cz: int, r: float, wall: str, band: str):
    """Compact spherical cryo/pressurant tank with equatorial belt and polar valves."""
    import math

    lim = math.ceil(r) + 1
    cells = set()
    for dx in range(-lim, lim + 1):
        for dy in range(-lim, lim + 1):
            for dz in range(-lim, lim + 1):
                if math.hypot(dx, dy, dz) <= r + 0.25:
                    cells.add((cx + dx, cy + dy, cz + dz))
    n18 = [(a, b, d) for a in (-1, 0, 1) for b in (-1, 0, 1) for d in (-1, 0, 1) if 1 <= abs(a) + abs(b) + abs(d) <= 2]
    for x, y, z in cells:
        on_skin = any((x + a, y + b, z + d) not in cells for a, b, d in n18)
        if not on_skin:
            c.set(x, y, z, AIR)
        elif y == cy:
            c.set(x, y, z, band)
        elif x == cx and z == cz:
            c.set(x, y, z, "tfmg:heavy_machinery_casing")
        else:
            c.set(x, y, z, wall)


def _ref_connect_steel_pipes(c: StructureCanvas):
    """Set directional connectivity properties on every tfmg:steel_pipe block."""
    dirs = (("north", 0, 0, -1), ("south", 0, 0, 1), ("east", 1, 0, 0), ("west", -1, 0, 0), ("up", 0, 1, 0), ("down", 0, -1, 0))
    pipes = [pos for pos, (bn, _, _) in c.blocks.items() if bn == "tfmg:steel_pipe"]
    for x, y, z in pipes:
        props = {"waterlogged": "false"}
        for d, dx, dy, dz in dirs:
            nb = c.blocks.get((x + dx, y + dy, z + dz))
            props[d] = "true" if nb and nb[0] != AIR else "false"
        c.set(x, y, z, "tfmg:steel_pipe", props)


def build_orbital_fuel_refinery() -> StructureCanvas:
    """Derelict orbital propellant refinery: multi-deck hull, rounded tanks, truss spine, piping, mounted solar arrays, dock, radiators, and progression-safe interior."""
    import math

    c = StructureCanvas(49, 25, 39)
    cx, cz = 24, 19

    # Sober aerospace palette (white, light gray, aluminum, steel, orange detail — zero pink titanium)
    WHITE = "immersiveengineering:sheetmetal_colored_white"
    LGRAY = "immersiveengineering:sheetmetal_colored_light_gray"
    ALU = "immersiveengineering:sheetmetal_aluminum"
    IRON_SM = "immersiveengineering:sheetmetal_iron"
    STEEL_SM = "immersiveengineering:sheetmetal_steel"
    COPPER_SM = "immersiveengineering:sheetmetal_copper"
    ORANGE_SM = "immersiveengineering:sheetmetal_colored_orange"
    CASING = "tfmg:heavy_machinery_casing"
    PLATES = "factory_blocks:large_plating"
    LPIPES = "factory_blocks:large_pipes"
    HAZARD = "factory_blocks:hazard"
    RUST = "factory_blocks:rust"
    VENT = "factory_blocks:vent"
    MBOX = "factory_blocks:metalbox"
    CIRC = "factory_blocks:circuit"
    GCIRC = "factory_blocks:gcircuit"
    SCAF = "immersiveengineering:steel_scaffolding_standard"
    ASCAF = "immersiveengineering:alu_scaffolding_standard"
    GRATE = "immersiveengineering:steel_scaffolding_grate_top"
    SFENCE = "immersiveengineering:steel_fence"
    AFENCE = "immersiveengineering:alu_fence"
    CELL_B = "immersiveengineering:slab_sheetmetal_colored_blue"
    CELL_K = "immersiveengineering:slab_sheetmetal_colored_black"
    CELL_R = "immersiveengineering:slab_sheetmetal_iron"
    WIN = "minecraft:light_blue_stained_glass"
    TINT = "minecraft:tinted_glass"
    QUARTZ = "minecraft:smooth_quartz"
    QSLAB = "minecraft:smooth_quartz_slab"
    DOOR = "mcwdoors:metal_windowed_door"
    LAMP = "ad_astra:small_white_industrial_lamp"
    BLIGHT = "simplylight:illuminant_light_blue_block_on"
    NW = {"waterlogged": "false"}
    SLAB_B = {"type": "bottom", "waterlogged": "false"}
    SLAB_T = {"type": "top", "waterlogged": "false"}

    # ------------------------------------------------------------------ 1. Main Truss Spine (X=5..43, Y=6..8, Z=18..20)
    for x in range(5, 44):
        ring = (x - 5) % 4 == 0 or x in (5, 43)
        for y in (6, 8):
            for z in (18, 20):
                c.set(x, y, z, SCAF, NW)
        if ring:
            for z in (18, 19, 20):
                c.set(x, 6, z, STEEL_SM)
                c.set(x, 8, z, STEEL_SM)
            for y in (6, 7, 8):
                c.set(x, y, 18, STEEL_SM)
                c.set(x, y, 20, STEEL_SM)
        elif (x - 5) % 4 == 2:
            c.set(x, 7, 18, SFENCE, NW)
            c.set(x, 7, 20, SFENCE, NW)
            c.set(x, 6, 19, SCAF, NW)
    # Cross-beams under the two tank cradles (X=6..10 and X=38..42)
    for tx in (8, 40):
        for z in range(13, 26):
            c.set(tx, 6, z, SCAF, NW)
            if z in (14, 19, 24):
                for dx in (-2, -1, 0, 1, 2):
                    c.set(tx + dx, 6, z, STEEL_SM)
                    if abs(dx) == 2:
                        c.set(tx + dx, 7, z, SCAF, NW)
                        c.set(tx + dx, 8, z, SCAF, NW)
                for y in (7, 8):
                    c.set(tx, y, z, SCAF, NW)
        # End attitude-control pods (purely decorative, attached to spine ends)
        tip = 4 if tx < cx else 44
        c.set(tip, 7, 19, CASING)
        c.set(tip, 6, 19, VENT)
        c.set(tip, 8, 19, VENT)
        c.set(tip, 7, 18, SCAF, NW)
        c.set(tip, 7, 20, SCAF, NW)

    # ------------------------------------------------------------------ 2. Main Central Module (Octagonal Process Deck + Upper Control Bridge)
    # Lower deck (process hall): X=15..33, Y=7..14, Z=13..25 with chamfered corners & roof bevel
    proc_cells = set()
    for x in range(15, 34):
        for z in range(13, 26):
            dx, dz = abs(x - cx), abs(z - cz)
            if dx + dz > 13:
                continue  # chamfered octagonal plan
            for y in range(7, 15):
                if y == 7 and (dx > 8 or dz > 5):
                    continue  # beveled keel underside
                if y == 14 and (dx > 8 or dz > 5):
                    continue  # beveled shoulder
                proc_cells.add((x, y, z))

    # Upper deck (control bridge): offset slightly, chamfered octagonal dome X=18..30, Y=14..19, Z=14..23
    ctrl_cells = set()
    for x in range(18, 31):
        for z in range(14, 24):
            dx, dz = abs(x - cx), abs(z - 18.5)
            if dx + dz > 9.5:
                continue
            for y in range(14, 20):
                if y == 19 and (dx > 5 or dz > 3.5):
                    continue
                ctrl_cells.add((x, y, z))

    hull_cells = proc_cells | ctrl_cells
    n18 = [(a, b, d) for a in (-1, 0, 1) for b in (-1, 0, 1) for d in (-1, 0, 1) if 1 <= abs(a) + abs(b) + abs(d) <= 2]
    for x, y, z in hull_cells:
        on_skin = any((x + a, y + b, z + d) not in hull_cells for a, b, d in n18)
        if not on_skin:
            c.set(x, y, z, AIR)
            continue
        if y >= 15:
            # Upper control bridge skin
            if y == 19:
                blk = STEEL_SM if x in (19, 24, 29) else LGRAY
            elif y in (16, 17) and z in (14, 23) and 20 <= x <= 28 and x != 24:
                blk = WIN
            elif y == 16 and x in (18, 30) and z in (17, 18, 20, 21):
                blk = TINT
            elif y == 18:
                blk = ORANGE_SM if z in (14, 23) else STEEL_SM
            elif x in (18, 24, 30) or z in (14, 23):
                blk = WHITE if y == 15 else STEEL_SM
            else:
                blk = WHITE
        else:
            # Lower process hall skin
            if y == 7:
                blk = STEEL_SM if (x + z) % 2 == 0 else PLATES
            elif y == 14:
                blk = STEEL_SM if x in (16, 20, 24, 28, 32) else LGRAY
            elif x in (16, 20, 24, 28, 32) and z in (13, 25):
                blk = CASING if y in (9, 12) else STEEL_SM
            elif y == 12:
                blk = ORANGE_SM if z in (13, 25) else STEEL_SM
            elif y in (10, 11) and z == 13 and x in (18, 19, 21, 22, 26, 27, 29, 30):
                blk = WIN
            elif y in (10, 11) and z == 25 and x in (18, 19, 29, 30):
                blk = WIN
            elif (x * 11 + y * 7 + z * 3) % 59 == 0 and y in (9, 10, 13):
                blk = RUST
            elif y in (8, 13):
                blk = LGRAY
            else:
                blk = WHITE
        c.set(x, y, z, blk)

    # Interior floor decks (Process floor at Y=8, Control floor at Y=14)
    for x, y, z in hull_cells:
        if y == 8 and (x, 9, z) in hull_cells and c.blocks[(x, 9, z)][0] == AIR:
            if abs(x - cx) <= 1 or z in (19, 20):
                c.set(x, 8, z, "minecraft:light_gray_concrete")
            elif x in (18, 30) and 16 <= z <= 22:
                c.set(x, 8, z, HAZARD)
            else:
                c.set(x, 8, z, HULL)
        if y == 14 and (x, 15, z) in ctrl_cells and c.blocks[(x, 15, z)][0] == AIR:
            c.set(x, 14, z, "minecraft:polished_andesite" if abs(x - cx) <= 2 else FLOOR)
    # Solid center anchor block for spacing.py centralizar()
    c.set(cx, 8, cz, FLOOR)

    # Exterior roof trims, exhaust vents & handrail walkway around control bridge
    for x in (17, 31):
        for z in (16, 19, 22):
            c.set(x, 15, z, VENT)
    for x in range(20, 29):
        if x in (21, 22, 26, 27):
            c.set(x, 20, 18, VENT)
            c.set(x, 20, 19, IRON_SM)
        elif x in (20, 28):
            c.set(x, 20, 18, "immersiveengineering:slab_sheetmetal_iron", SLAB_B)
            c.set(x, 20, 19, "immersiveengineering:slab_sheetmetal_iron", SLAB_B)

    # ------------------------------------------------------------------ 3. Four Rounded Propellant Tanks (2 Main Bullets + 2 Cryo Spheres)
    # West main tank: Fuel (white/alu with steel ribs & orange propellant stripe)
    _ref_bullet_tank(c, 8, 11, 10, 28, 3.25, WHITE, ALU, STEEL_SM, ORANGE_SM, wear_seed=3)
    # East main tank: Oxidizer (light gray/white with steel ribs & subtle orange hazard collar)
    _ref_bullet_tank(c, 40, 11, 10, 28, 3.25, LGRAY, WHITE, STEEL_SM, "minecraft:gray_concrete", wear_seed=11)
    # Orange accent ring at East tank center band for unified refinery language
    for dx in range(-4, 5):
        for dy in range(-4, 5):
            pos = (40 + dx, 11 + dy, 19)
            if pos in c.blocks and c.blocks[pos][0] == STEEL_SM:
                c.set(*pos, ORANGE_SM if dy >= 0 else STEEL_SM)
    # Endcap valves / hose anchors on bullet tanks
    for tx in (8, 40):
        c.set(tx, 11, 9, "rocketnautics:hose_anchor", {"facing": "north"})
        c.set(tx, 11, 29, "rocketnautics:hose_anchor", {"facing": "south"})
        # Tank cradles tying into spine & cross-beams
        for z in (14, 24):
            for dx in (-2, 2):
                _ref_strut(c, (tx + dx, 6, z), (tx + dx, 9, z), SCAF, NW, keep=True)
            _ref_strut(c, (tx, 6, z), (tx, 8, z), STEEL_SM, keep=True)
        # Diagonal brace from spine to tank shoulder
        inner = 11 if tx < cx else 37
        mid_x = 13 if tx < cx else 35
        for z in (15, 23):
            _ref_strut(c, (mid_x, 8, 19), (inner, 9, z), SCAF, NW, keep=True)

    # Two north auxiliary cryo spheres (X=18 and X=30, Y=10, Z=9) with truss cages
    for sx in (18, 30):
        _ref_sphere_tank(c, sx, 10, 9, 2.2, WHITE, ORANGE_SM if sx < cx else STEEL_SM)
        c.set(sx, 13, 9, VENT)
        # Support frame tying sphere cleanly into main module wall (Z=13) and bottom strut
        for z in range(9, 14):
            c.set(sx, 7, z, SCAF, NW)
            if z in (9, 12):
                c.set(sx - 1, 7, z, SCAF, NW)
                c.set(sx + 1, 7, z, SCAF, NW)
        _ref_strut(c, (sx, 7, 13), (sx, 8, 14), STEEL_SM, keep=True)

    # ------------------------------------------------------------------ 4. Visible Process Piping (Tanks -> Process Hall)
    # West fuel manifold (X=11..15)
    for z in (17, 21):
        for x in range(11, 16):
            c.set(x, 10, z, ORANGE_SM if x == 13 else LPIPES if x in (11, 15) else "ad_astra:steel_pillar", None if x in (11, 13, 15) else {"axis": "x"})
        c.set(13, 9, z, SCAF, NW)
        c.set(13, 8, z, SCAF, NW)
        _ref_strut(c, (13, 8, z), (13, 8, 19), SCAF, NW, keep=True)
    # West upper vapor return line (tfmg:steel_pipe)
    c.set(8, 15, 19, COPPER_SM)
    for x in range(9, 16):
        c.set(x, 15, 19, "tfmg:steel_pipe")
    c.set(15, 14, 19, COPPER_SM)
    c.set(15, 13, 19, "tfmg:steel_pipe")
    c.set(15, 12, 19, "tfmg:steel_pipe")

    # East oxidizer manifold (X=33..37)
    for z in (17, 21):
        for x in range(33, 38):
            c.set(x, 10, z, IRON_SM if x == 35 else LPIPES if x in (33, 37) else "ad_astra:steel_pillar", None if x in (33, 35, 37) else {"axis": "x"})
        c.set(35, 9, z, SCAF, NW)
        c.set(35, 8, z, SCAF, NW)
        _ref_strut(c, (35, 8, z), (35, 8, 19), SCAF, NW, keep=True)
    # East upper vapor return line (tfmg:steel_pipe)
    c.set(40, 15, 19, COPPER_SM)
    for x in range(33, 40):
        c.set(x, 15, 19, "tfmg:steel_pipe")
    c.set(33, 14, 19, COPPER_SM)
    c.set(33, 13, 19, "tfmg:steel_pipe")
    c.set(33, 12, 19, "tfmg:steel_pipe")

    # North cryo sphere feed pipes into process hall (Z=11..13)
    for sx in (18, 30):
        c.set(sx, 10, 12, "ad_astra:steel_pillar", {"axis": "z"})
        c.set(sx, 11, 12, "tfmg:steel_pipe")
        c.set(sx, 11, 11, COPPER_SM)
        c.set(sx, 12, 11, "tfmg:steel_pipe")
        c.set(sx, 12, 10, "tfmg:steel_pipe")
        c.set(sx, 10, 13, LPIPES)

    # ------------------------------------------------------------------ 5. Mast-Mounted Solar Arrays (North Side, 100% Connected, Zero Floating)
    # Central solar truss mast extending north from main hull at X=23..25, Z=4..13, Y=12..15
    for z in range(4, 14):
        c.set(cx, 12, z, SCAF, NW)
        c.set(cx, 14, z, ASCAF, NW)
        if z in (4, 8, 12):
            c.set(cx, 13, z, STEEL_SM)
            c.set(cx - 1, 14, z, SCAF, NW)
            c.set(cx + 1, 14, z, SCAF, NW)
    # Rotary drive housing at mast tip (Z=4..5)
    for x in (23, 24, 25):
        for y in (13, 14, 15):
            c.set(x, y, 4, CASING if (x == 24 or y == 14) else STEEL_SM)
    # Diagonal mast bracing back to upper bridge & lower hull
    _ref_strut(c, (24, 15, 4), (24, 17, 14), ASCAF, NW, keep=True)
    _ref_strut(c, (23, 12, 8), (19, 11, 13), SCAF, NW, keep=True)
    _ref_strut(c, (25, 12, 8), (29, 11, 13), SCAF, NW, keep=True)

    # Two segmented solar wings (West X=2..22, East X=26..46) mounted on continuous central spar at Z=4, Y=14
    CELL_STEEL = "immersiveengineering:slab_sheetmetal_steel"
    for sgn in (-1, 1):
        for i in range(1, 22):
            x = cx + sgn * (i + 1)
            # Continuous aluminum spar along Z=4 (guarantees 6-connectivity of every single panel block!)
            c.set(x, 14, 4, ASCAF, NW)
            seg = i % 7
            if seg == 0:
                continue  # inter-panel structural gap (spar bridges it continuously)
            for dz in (-3, -2, -1, 1, 2, 3):
                z = 4 + dz
                # Derelict damage on East wing outer segment (panels torn away, spar & inner frame intact, zero loose blocks)
                if sgn == 1 and i >= 16 and dz < 0 and (i >= 18 or dz == -3):
                    continue
                edge = (seg == 1 and abs(dz) == 3) or abs(dz) == 3 or (i == 21)
                blk = CELL_STEEL if edge else CELL_K if seg == 4 else CELL_B
                c.set(x, 14, z, blk, SLAB_B)
        # Endcap clamp
        tip_x = cx + sgn * 22
        c.set(tip_x, 14, 4, STEEL_SM)

    # ------------------------------------------------------------------ 6. Ventral Thermal Radiators (Under Spine, Y=2..6)
    for rx in (13, 35):
        # Vertical truss pylon hanging from spine at Z=19, Y=2..6
        for y in range(2, 7):
            c.set(rx, y, 19, SCAF, NW)
            for dz in (-3, -2, -1, 1, 2, 3):
                z = 19 + dz
                edge = y in (2, 5) or abs(dz) == 3
                if y == 6:
                    continue
                c.set(rx, y, z, IRON_SM if edge else QUARTZ if y % 2 == 1 else LGRAY)
        c.set(rx, 5, 19, STEEL_SM)

    # ------------------------------------------------------------------ 7. Docking Collar, Walkable Airlock & EVA Approach (South Side, Z=25..37)
    # Airlock vestibule attached to south wall of process hall: X=22..26, Y=8..13, Z=25..31
    for z in range(25, 32):
        for x in range(22, 27):
            for y in range(8, 14):
                wall_x = x in (22, 26)
                wall_y = y in (8, 13)
                wall_z = z in (25, 31)
                if wall_x and wall_y:
                    continue  # chamfered airlock tube
                if wall_x or wall_y or wall_z:
                    if y == 8:
                        blk = "minecraft:light_gray_concrete" if x == cx else HULL
                    elif y == 13:
                        blk = BLIGHT if (x == cx and z == 28) else STEEL_SM if z in (25, 28, 31) else LGRAY
                    elif z == 31:
                        blk = ORANGE_SM if y == 12 else STEEL_SM
                    elif z == 28 and wall_x and y in (10, 11):
                        blk = WIN
                    else:
                        blk = WHITE if y in (9, 10) else LGRAY
                    c.set(x, y, z, blk)
                else:
                    c.set(x, y, z, AIR)
    # Airlock inner & outer hand-openable doors (in ascension_portas.json!)
    for dz_door in (25, 31):
        c.place_door(cx, 9, dz_door, DOOR, facing="south")
        c.set(cx, 11, dz_door, WIN)
        c.set(cx, 12, dz_door, BLIGHT)
    # Clear floor & headroom right inside inner door
    for y in (9, 10, 11):
        c.set(cx, y, 24, AIR)
        c.set(cx, y, 26, AIR)
        c.set(cx, y, 30, AIR)

    # External docking walkway & octagonal docking collar (Z=32..37)
    for z in range(32, 38):
        for x in range(22, 27):
            rim = x in (22, 26) or z == 37
            c.set(x, 8, z, (ORANGE_SM if (z == 37 and abs(x - cx) <= 1) else STEEL_SM if z == 37 else SCAF) if rim else GRATE, None if z == 37 else NW)
            if x in (22, 26) and z < 36:
                c.set(x, 9, z, AFENCE, NW)
        c.set(cx, 7, z, SCAF, NW)
        if z in (33, 36):
            for x in (23, 25):
                c.set(x, 7, z, SCAF, NW)
    # Continuous 6-connected docking collar ring around walkway at Z=36
    collar = [
        (21, 9), (21, 10), (21, 11), (21, 12), (22, 12), (22, 13), (23, 13), (24, 13),
        (25, 13), (26, 13), (26, 12), (27, 12), (27, 11), (27, 10), (27, 9), (22, 9), (26, 9),
    ]
    for x, y in collar:
        is_light = (x, y) in ((21, 11), (27, 11), (24, 13))
        is_orange = (x + y) % 2 == 0 and not is_light
        c.set(x, y, 36, BLIGHT if is_light else ORANGE_SM if is_orange else STEEL_SM)
    # Refueling hose anchors & struts tying dock back to airlock
    c.set(21, 10, 35, "rocketnautics:hose_anchor", {"facing": "west"})
    c.set(27, 10, 35, "rocketnautics:hose_anchor", {"facing": "east"})
    _ref_strut(c, (22, 8, 31), (21, 9, 36), SCAF, NW, keep=True)
    _ref_strut(c, (26, 8, 31), (27, 9, 36), SCAF, NW, keep=True)
    # Under-airlock support brace back to main keel
    _ref_strut(c, (cx, 7, 25), (cx, 7, 32), SCAF, NW, keep=True)

    # ------------------------------------------------------------------ 8. Communications Dish & Telemetry Mast (Bridge Roof, Y=19..24)
    # Parabolic dish on NW corner of bridge roof (X=21, Z=17)
    dx_dish, dz_dish = 21, 17
    c.set(dx_dish, 19, dz_dish, STEEL_SM)
    c.set(dx_dish, 20, dz_dish, CASING)
    for u in range(-2, 3):
        for v in range(-2, 3):
            d = math.hypot(u, v)
            if d <= 2.3:
                y = 21 + (1 if d >= 1.5 else 0)
                c.set(dx_dish + u, y, dz_dish + v, IRON_SM if d >= 1.5 else QUARTZ)
                if d >= 1.5:
                    # Keep 6-connectivity with inner bowl
                    c.set(dx_dish + u, 21, dz_dish + v, IRON_SM)
    c.set(dx_dish, 22, dz_dish, "minecraft:lightning_rod", {"facing": "up", "powered": "false", "waterlogged": "false"})
    c.set(dx_dish, 23, dz_dish, "minecraft:lightning_rod", {"facing": "up", "powered": "false", "waterlogged": "false"})
    # Secondary comms mast on SE corner of bridge roof (X=27, Z=20)
    c.set(27, 19, 20, STEEL_SM)
    c.set(27, 20, 20, AFENCE, NW)
    c.set(27, 21, 20, AFENCE, NW)
    c.set(27, 22, 20, AFENCE, NW)
    c.set(27, 23, 20, "minecraft:red_stained_glass")
    c.set(26, 22, 20, "minecraft:lightning_rod", {"facing": "west", "powered": "false", "waterlogged": "false"})
    c.set(28, 22, 20, "minecraft:lightning_rod", {"facing": "east", "powered": "false", "waterlogged": "false"})

    # ------------------------------------------------------------------ 9. Interior: Airlock, Circulation, Process Hall & Control Room
    # --- Airlock interior (Z=26..30, Y=9) ---
    # EVA suit hanging on west wall
    c.set(23, 9, 29, "minecraft:light_gray_wool")
    c.set(23, 10, 29, "minecraft:white_wool")
    c.set(23, 11, 29, "minecraft:orange_stained_glass")
    # Abandoned crew supplies near west wall
    c.set(23, 9, 27, "minecraft:barrel", {"facing": "up", "open": "false"})
    c.set(23, 10, 27, "create:gray_toolbox", {"facing": "east", "waterlogged": "false"})
    # Life-support oxygen loader on east wall (Era VI, pre-rocket)
    c.set(25, 9, 28, "ad_astra:oxygen_loader", {"facing": "west", "lit": "false", "powered": "false"})
    c.set(25, 9, 29, MBOX)

    # --- Vertical ladder shaft connecting Process Hall (Y=9) -> Control Bridge (Y=15) ---
    for y in range(9, 16):
        c.set(cx, y, 14, "ad_astra:steel_pillar", {"axis": "y"})
        c.set(cx, y, 15, "minecraft:ladder", {"facing": "south", "waterlogged": "false"})
    # Clear headroom at top of ladder & safety guardrails in Control Room
    c.set(cx, 16, 15, AIR)
    c.set(cx, 17, 15, AIR)
    c.set(cx, 15, 16, AIR)
    c.set(cx, 16, 16, AIR)
    c.set(23, 15, 15, AFENCE, NW)
    c.set(25, 15, 15, AFENCE, NW)

    # --- Process Hall (Y=9..13, Floor Y=8) ---
    # West process line (Fuel refining & loading bay — aligned with West tank manifold at X=16..17)
    c.set(17, 9, 17, CASING)
    c.set(17, 10, 17, LPIPES)
    c.set(17, 11, 17, VENT)
    c.set(17, 9, 18, "ad_astra:fuel_refinery", {"facing": "east", "lit": "false", "powered": "false"})
    c.set(17, 9, 19, "create:fluid_tank", {"bottom": "false", "top": "false", "shape": "plain"})
    c.set(17, 10, 19, "create:fluid_tank", {"bottom": "false", "top": "false", "shape": "plain"})
    c.set(17, 11, 19, "tfmg:steel_pipe")
    c.set(17, 12, 19, "tfmg:steel_pipe")
    c.set(16, 12, 19, "tfmg:steel_pipe")
    c.set(17, 9, 20, "ad_astra_giselle_addon:fuel_loader")
    c.set(17, 9, 21, CASING)
    c.set(17, 10, 21, LPIPES)
    c.set(17, 11, 21, VENT)
    # West sample & tool bench (Z=23, X=19..21)
    for x in (19, 20, 21):
        c.set(x, 9, 23, "minecraft:polished_andesite_stairs", {"facing": "south", "half": "top", "shape": "straight", "waterlogged": "false"})
    c.set(19, 10, 23, "minecraft:lever", {"face": "floor", "facing": "north", "powered": "false"})
    c.set(21, 10, 23, "refurbished_furniture:birch_crate", {"open": "false"})

    # East process line (Electrolysis & oxidizer bay — aligned with East tank manifold at X=31..32)
    c.set(31, 9, 17, CASING)
    c.set(31, 10, 17, LPIPES)
    c.set(31, 11, 17, VENT)
    c.set(31, 9, 18, MBOX)
    c.set(31, 9, 19, "create:fluid_tank", {"bottom": "false", "top": "false", "shape": "plain"})
    c.set(31, 10, 19, "create:fluid_tank", {"bottom": "false", "top": "false", "shape": "plain"})
    c.set(31, 11, 19, "tfmg:steel_pipe")
    c.set(31, 12, 19, "tfmg:steel_pipe")
    c.set(32, 12, 19, "tfmg:steel_pipe")
    c.set(31, 9, 20, MBOX)
    c.set(31, 10, 20, VENT)
    c.set(31, 9, 21, CASING)
    c.set(31, 10, 21, LPIPES)
    c.set(31, 11, 21, VENT)
    # East vault & supply alcove (Z=23, X=27..29) — Chest 2 (p17_refinery_vault) with clear lid!
    c.set(27, 9, 23, "refurbished_furniture:birch_storage_cabinet", {"facing": "north", "hinge": "left", "open": "false"})
    _chest(c, 28, 9, 23, "north", "p17_refinery_vault")
    c.set(29, 9, 23, "minecraft:barrel", {"facing": "up", "open": "false"})
    # North process wall manifold headers (Z=14, X=18..21 and X=27..30)
    for x in (18, 30):
        c.set(x, 9, 14, CASING)
        c.set(x, 10, 14, LPIPES)
        c.set(x, 11, 14, VENT)
    c.set(20, 9, 14, MBOX)
    c.set(20, 10, 14, CIRC)
    c.set(28, 9, 14, MBOX)
    c.set(28, 10, 14, GCIRC)

    # Ceiling industrial lamps in Process Hall (one omitted for derelict mood)
    for x, z in ((20, 17), (28, 17), (20, 21), (24, 21)):
        if c.blocks.get((x, 13, z), (AIR,))[0] == AIR and c.blocks.get((x, 14, z), (AIR,))[0] != AIR:
            c.set(x, 13, z, LAMP, {"face": "ceiling", "facing": "north"})

    # --- Control Room / Bridge (Y=15..18, Floor Y=14) ---
    # Panoramic south console desk (Z=22, X=21..27)
    for x in range(21, 28):
        c.set(x, 15, 22, "minecraft:polished_andesite_stairs", {"facing": "south", "half": "top", "shape": "straight", "waterlogged": "false"})
    c.set(22, 16, 22, "computercraft:monitor_normal", {"facing": "north"})
    c.set(24, 16, 22, "computercraft:computer_normal", {"facing": "north", "state": "off"})
    c.set(26, 16, 22, "computercraft:monitor_normal", {"facing": "north"})
    c.set(21, 16, 22, "minecraft:lever", {"face": "floor", "facing": "north", "powered": "false"})
    c.set(27, 16, 22, "minecraft:lever", {"face": "floor", "facing": "north", "powered": "false"})
    for x in (22, 24, 26):
        c.set(x, 15, 20, "create:orange_seat" if x == 24 else "create:light_blue_seat", NW)
    # West telemetry racks & log lectern
    for z, top_b in ((17, CIRC), (18, GCIRC), (19, VENT)):
        c.set(19, 15, z, MBOX)
        c.set(19, 16, z, top_b)
        c.set(19, 17, z, VENT)
    c.set(20, 15, 17, "minecraft:lectern", {"facing": "east", "has_book": "false", "powered": "false"})
    # East technical storage — Chest 1 (p17_refinery_tech) with clear lid!
    c.set(29, 15, 17, "refurbished_furniture:birch_storage_cabinet", {"facing": "west", "hinge": "left", "open": "false"})
    _chest(c, 29, 15, 18, "west", "p17_refinery_tech")
    c.set(29, 15, 19, "minecraft:barrel", {"facing": "up", "open": "false"})
    c.set(29, 16, 19, "create:gray_toolbox", {"facing": "west", "waterlogged": "false"})
    # Control bridge ceiling lights
    for x, z in ((22, 18), (26, 18)):
        if c.blocks.get((x, 18, z), (AIR,))[0] == AIR and c.blocks.get((x, 19, z), (AIR,))[0] != AIR:
            c.set(x, 18, z, LAMP, {"face": "ceiling", "facing": "north"})

    # Finalize directional steel pipe connections
    _ref_connect_steel_pipes(c)
    return c


def build_asteroid_mining_rig() -> StructureCanvas:
    """Derelict orbital asteroid mining complex: sculpted organic asteroid with excavation crater (<=8 titanium & <=8 desh ores), 4 hydraulic anchor claws with RCS pods, pyramidal drilling derrick & drill shaft, north solar boom, and aft pressurized ore-processing & control module."""
    import math

    c = StructureCanvas(37, 27, 37)
    cx, cz = 18, 18

    WHITE = "immersiveengineering:sheetmetal_colored_white"
    LGRAY = "immersiveengineering:sheetmetal_colored_light_gray"
    IRON_SM = "immersiveengineering:sheetmetal_iron"
    STEEL_SM = "immersiveengineering:sheetmetal_steel"
    COPPER_SM = "immersiveengineering:sheetmetal_copper"
    ORANGE_SM = "immersiveengineering:sheetmetal_colored_orange"
    CASING = "tfmg:heavy_machinery_casing"
    PLATES = "factory_blocks:large_plating"
    LPIPES = "factory_blocks:large_pipes"
    HAZARD = "factory_blocks:hazard"
    VENT = "factory_blocks:vent"
    MBOX = "factory_blocks:metalbox"
    CIRC = "factory_blocks:circuit"
    GCIRC = "factory_blocks:gcircuit"
    SCAF = "immersiveengineering:steel_scaffolding_standard"
    ASCAF = "immersiveengineering:alu_scaffolding_standard"
    GRATE = "immersiveengineering:steel_scaffolding_grate_top"
    AFENCE = "immersiveengineering:alu_fence"
    CELL_B = "immersiveengineering:slab_sheetmetal_colored_blue"
    CELL_K = "immersiveengineering:slab_sheetmetal_colored_black"
    CELL_STEEL = "immersiveengineering:slab_sheetmetal_steel"
    WIN = "minecraft:light_blue_stained_glass"
    TINT = "minecraft:tinted_glass"
    DOOR = "mcwdoors:metal_windowed_door"
    LAMP = "ad_astra:small_white_industrial_lamp"
    BLIGHT = "simplylight:illuminant_light_blue_block_on"
    NW = {"waterlogged": "false"}
    SLAB_B = {"type": "bottom", "waterlogged": "false"}

    # ------------------------------------------------------------------ 1. Sculpted Organic Asteroid Core (X=8..28, Y=2..11, Z=8..28)
    rock_cells: set[tuple[int, int, int]] = set()
    for x in range(8, 29):
        for y in range(2, 12):
            for z in range(8, 29):
                dx = (x - cx) / 9.2
                dy = (y - 6.6) / 4.4
                dz = (z - cz) / 9.2
                # Deterministic organic lumpiness
                bump = 0.14 * math.sin(x * 0.45 + z * 0.35) + 0.10 * math.cos(y * 0.65 - x * 0.4)
                d = dx * dx + dy * dy + dz * dz
                if d <= 0.88 + bump:
                    # Carve open mining crater on top around center (Y=8..11)
                    crater_r = math.hypot(x - cx, z - cz)
                    if y >= 9 and crater_r < 3.6:
                        continue
                    if y == 8 and crater_r < 2.2:
                        continue
                    rock_cells.add((x, y, z))

    # Keep only the main 6-connected asteroid mass (guarantees zero floating pebbles!)
    from collections import deque
    seed_rock = (cx, 5, cz)
    rock_cells.add(seed_rock)
    seen_r = {seed_rock}
    qr = deque([seed_rock])
    while qr:
        rx, ry, rz = qr.popleft()
        for a, b, d_ in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            np = (rx + a, ry + b, rz + d_)
            if np in rock_cells and np not in seen_r:
                seen_r.add(np)
                qr.append(np)
    rock_cells = seen_r

    # Place rock strata (strictly <= 8 titanium_ore, <= 8 moon_desh_ore, 0 moon_crystal_ore)
    for x, y, z in sorted(rock_cells):
        h = (x * 13 + y * 7 + z * 11) % 17
        if y <= 4 or h in (0, 1, 2):
            blk = "rocketnautics:lunar_aged_basalt"
        elif h in (3, 4, 5):
            blk = "minecraft:deepslate"
        elif h in (6, 7, 8, 9):
            blk = "ad_astra:moon_stone"
        else:
            blk = "rocketnautics:lunar_regolith"
        c.set(x, y, z, blk)

    # Curated ore veins exposed around the excavation crater (exactly 8 titanium, 8 desh, 6 decorative amethyst)
    ti_veins = [(16, 8, 17), (16, 8, 19), (20, 8, 17), (20, 8, 19), (15, 9, 18), (21, 9, 18), (18, 7, 16), (18, 7, 20)]
    desh_veins = [(17, 8, 16), (19, 8, 16), (17, 8, 20), (19, 8, 20), (18, 9, 15), (18, 9, 21), (16, 7, 18), (20, 7, 18)]
    crystal_veins = [(17, 7, 17), (19, 7, 19), (17, 7, 19), (19, 7, 17), (18, 7, 17), (18, 7, 19)]
    for p in ti_veins:
        c.set(*p, "rocketnautics:titanium_ore")
    for p in desh_veins:
        c.set(*p, "ad_astra:moon_desh_ore")
    for p in crystal_veins:
        c.set(*p, "minecraft:amethyst_block")

    # ------------------------------------------------------------------ 2. Elevated Ring Deck (Y=13) & 4 Hydraulic Anchor Claws
    # Octagonal mining deck at Y=13 (X=12..24, Z=12..24) with open central drill shaft (16..20, 16..20)
    for x in range(12, 25):
        for z in range(12, 25):
            dx, dz = abs(x - cx), abs(z - cz)
            if dx + dz > 10:
                continue
            if dx <= 2 and dz <= 2:
                continue  # open drill pit down to asteroid crater
            on_pit = dx <= 3 and dz <= 3
            on_edge = dx == 6 or dz == 6 or dx + dz == 10
            blk = HAZARD if on_pit else STEEL_SM if on_edge else GRATE
            c.set(x, 13, z, blk, NW if blk == GRATE else None)
            if on_edge and not (z == 24 and 16 <= x <= 20) and not (x in (12, 24) and z in (12, 24)):
                c.set(x, 14, z, AFENCE, NW)

    # Central solid anchor near center for spacing.centralizar()
    c.set(cx, 13, 21, FLOOR)

    # Service ladder descending from mining deck (Y=13) into crater floor (Y=8) at (18, Y, 15)
    for y in range(8, 14):
        c.set(cx, y, 14, "ad_astra:steel_pillar", {"axis": "y"})
        c.set(cx, y, 15, "minecraft:ladder", {"facing": "south", "waterlogged": "false"})
    # Ensure walkable landing pad at base of ladder inside crater (Y=7)
    for x in range(17, 20):
        for z in range(15, 18):
            c.set(x, 7, z, "ad_astra:moon_stone")
            c.set(x, 8, z, AIR)
            c.set(x, 9, z, AIR)

    # 4 Hydraulic anchor claws gripping the asteroid flanks + RCS pods
    for sx, sz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        # Upper shoulder at (cx + sx*5, 13, cz + sz*5) -> outer elbow (cx + sx*8, 11, cz + sz*8) -> foot embedded in asteroid (cx + sx*6, 6, cz + sz*6)
        sh = (cx + sx * 5, 13, cz + sz * 5)
        el = (cx + sx * 8, 11, cz + sz * 8)
        ft = (cx + sx * 5, 6, cz + sz * 5)
        _ref_strut(c, sh, el, STEEL_SM, keep=False)
        _ref_strut(c, el, ft, SCAF, NW, keep=False)
        _ref_strut(c, (cx + sx * 4, 12, cz + sz * 4), (cx + sx * 4, 8, cz + sz * 4), SCAF, NW, keep=True)
        c.set(*el, CASING)
        c.set(el[0], el[1] + 1, el[2], ORANGE_SM)
        # Outward RCS attitude thruster on each claw elbow
        rcs_face = "east" if sx > 0 else "west"
        c.set(el[0] + sx, el[1], el[2], "rocketnautics:rcs_thruster", {"facing": rcs_face})

    # ------------------------------------------------------------------ 3. Pyramidal Drilling Derrick & Central Drill Shaft (Y=14..25)
    # 4 legs rising from (cx±4, 14, cz±4) tapering inward to crown at (cx±2, 22, cz±2)
    for sx, sz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        _ref_strut(c, (cx + sx * 4, 14, cz + sz * 4), (cx + sx * 2, 22, cz + sz * 2), SCAF, NW, keep=False)
        c.set(cx + sx * 4, 14, cz + sz * 4, CASING)
        c.set(cx + sx * 3, 18, cz + sz * 3, ORANGE_SM)
    # Mid-derrick cross braces at Y=18 and crown frame at Y=22..23
    for y_br, rad in ((18, 3), (22, 2)):
        for d in range(-rad, rad + 1):
            c.set(cx + d, y_br, cz - rad, STEEL_SM if abs(d) == rad else SCAF, None if abs(d) == rad else NW)
            c.set(cx + d, y_br, cz + rad, STEEL_SM if abs(d) == rad else SCAF, None if abs(d) == rad else NW)
            c.set(cx - rad, y_br, cz + d, STEEL_SM if abs(d) == rad else SCAF, None if abs(d) == rad else NW)
            c.set(cx + rad, y_br, cz + d, STEEL_SM if abs(d) == rad else SCAF, None if abs(d) == rad else NW)
    # Crown motor housing (Y=22..24) + warning beacon (Y=25)
    for x in range(cx - 1, cx + 2):
        for z in range(cz - 1, cz + 2):
            c.set(x, 22, z, ORANGE_SM if (x == cx or z == cz) else STEEL_SM)
            c.set(x, 23, z, CASING if (x == cx and z == cz) else STEEL_SM)
    c.set(cx, 24, cz, AFENCE, NW)
    c.set(cx, 25, cz, "minecraft:red_stained_glass")

    # Central vertical drill string descending into crater (Y=9..21)
    for y in range(10, 22):
        c.set(cx, y, cz, "ad_astra:steel_pillar" if y % 3 == 0 else "minecraft:iron_bars",
              {"axis": "y"} if y % 3 == 0 else NW)
    c.set(cx, 9, cz, "create:mechanical_drill", {"facing": "down", "waterlogged": "false"})
    # Overhead ore-transfer pipe from drill head into South Processing Module (Z=19..24, Y=17)
    c.set(cx, 18, cz + 1, LPIPES)
    for z in range(cz + 2, 25):
        c.set(cx, 18, z, "tfmg:steel_pipe")
    c.set(cx, 17, 24, COPPER_SM)
    c.set(cx, 16, 24, "tfmg:steel_pipe")

    # ------------------------------------------------------------------ 4. North Solar Boom (Z=4..12, Y=15..16)
    for z in range(4, 13):
        c.set(cx, 15, z, SCAF, NW)
        if z in (4, 8, 12):
            c.set(cx, 16, z, CASING if z == 4 else STEEL_SM)
    _ref_strut(c, (cx, 15, 8), (cx, 18, 15), SCAF, NW, keep=True)
    # Two solar wings extending West (X=8..17) and East (X=19..28) at Z=4, Y=16
    for sgn in (-1, 1):
        for i in range(1, 11):
            x = cx + sgn * i
            c.set(x, 16, 4, ASCAF, NW)
            if i in (1, 6):
                continue
            for dz in (-2, -1, 1, 2):
                edge = abs(dz) == 2 or i in (2, 7, 10)
                c.set(x, 16, 4 + dz, CELL_STEEL if edge else CELL_K if i in (4, 8) else CELL_B, SLAB_B)
        c.set(cx + sgn * 10, 16, 4, STEEL_SM)

    # ------------------------------------------------------------------ 5. South Pressurized Control & Ore-Processing Module (X=13..23, Y=13..19, Z=23..31)
    mod_cells = set()
    for x in range(13, 24):
        for z in range(23, 32):
            dx = abs(x - cx)
            if dx == 5 and z in (23, 31):
                continue
            for y in range(13, 20):
                if y == 19 and (dx > 4 or z in (23, 31)):
                    continue
                mod_cells.add((x, y, z))

    n18 = [(a, b, d) for a in (-1, 0, 1) for b in (-1, 0, 1) for d in (-1, 0, 1) if 1 <= abs(a) + abs(b) + abs(d) <= 2]
    for x, y, z in mod_cells:
        on_skin = any((x + a, y + b, z + d) not in mod_cells for a, b, d in n18)
        if not on_skin:
            c.set(x, y, z, AIR)
            continue
        if y == 13:
            blk = PLATES if (x + z) % 2 == 0 else STEEL_SM
        elif y == 19:
            blk = STEEL_SM if x in (15, 18, 21) else LGRAY
        elif y == 18:
            blk = ORANGE_SM if z in (23, 31) or x in (13, 23) else STEEL_SM
        elif z == 23 and y in (15, 16) and x in (15, 16, 20, 21):
            blk = WIN  # Panoramic window overlooking drill pit!
        elif x in (13, 23) and y in (15, 16) and z in (26, 27, 28):
            blk = TINT
        elif x in (13, 23) and z in (24, 30):
            blk = STEEL_SM
        else:
            blk = WHITE if y in (15, 16) else LGRAY
        c.set(x, y, z, blk)

    # Module floor at Y=13 (headroom Y=14..17)
    for x, y, z in mod_cells:
        if y == 13 and (x, 14, z) in mod_cells and c.blocks[(x, 14, z)][0] == AIR:
            c.set(x, 13, z, "minecraft:light_gray_concrete" if x == cx else FLOOR)
    # Under-module diagonal braces back to asteroid
    _ref_strut(c, (15, 12, 27), (15, 9, 23), SCAF, NW, keep=True)
    _ref_strut(c, (21, 12, 27), (21, 9, 23), SCAF, NW, keep=True)

    # Two hand-openable doors: North to drill deck (Z=23) and South to EVA landing platform (Z=31)
    for dz_door in (23, 31):
        c.place_door(cx, 14, dz_door, DOOR, facing="south")
        c.set(cx, 16, dz_door, WIN)
        c.set(cx, 17, dz_door, BLIGHT)
    for y in (14, 15, 16):
        c.set(cx, y, 22, AIR)
        c.set(cx, y, 24, AIR)
        c.set(cx, y, 30, AIR)

    # South EVA landing dock (Z=32..34, Y=13)
    for z in range(32, 35):
        for x in range(16, 21):
            rim = x in (16, 20) or z == 34
            c.set(x, 13, z, ORANGE_SM if (z == 34 and 17 <= x <= 19) else STEEL_SM if z == 34 else SCAF if rim else GRATE,
                  None if z == 34 else NW)
            if x in (16, 20) and z < 34:
                c.set(x, 14, z, AFENCE, NW)
        c.set(cx, 12, z, SCAF, NW)
    _ref_strut(c, (cx, 12, 31), (cx, 12, 33), SCAF, NW, keep=True)

    # ------------------------------------------------------------------ 6. Interior: Ore Processing (West) & Telemetry/Vault (East)
    # West wall (X=14, Z=25..29): Industrial Casing, Millstone, Ore Chest
    c.set(14, 14, 25, CASING)
    c.set(14, 14, 26, "create:millstone")
    c.set(14, 14, 27, "create:fluid_tank", {"bottom": "false", "top": "false", "shape": "plain"})
    c.set(14, 15, 27, "create:fluid_tank", {"bottom": "false", "top": "false", "shape": "plain"})
    c.set(14, 14, 28, "minecraft:barrel", {"facing": "up", "open": "false"})
    _chest(c, 14, 14, 29, "east", "p17_asteroid_common")  # Chest 1 — clear lid!
    # East wall (X=22, Z=25..29): Oxygen Distributor, Telemetry Rack, Sputnik, Vault Chest
    c.set(22, 14, 25, "ad_astra:oxygen_distributor", {"face": "floor", "facing": "west", "lit": "false", "powered": "false"})
    c.set(22, 14, 26, MBOX)
    c.set(22, 15, 26, CIRC)
    c.set(22, 14, 27, CASING)
    c.set(22, 15, 27, "rocketnautics:sputnik")
    c.set(22, 14, 28, "refurbished_furniture:birch_storage_cabinet", {"facing": "west", "hinge": "left", "open": "false"})
    _chest(c, 22, 14, 29, "west", "p17_asteroid_vault")  # Chest 2 — clear lid!
    # North monitoring consoles facing drill pit (Z=24, X=15..16 and X=20..21)
    c.set(15, 14, 24, "minecraft:polished_andesite_stairs", {"facing": "north", "half": "top", "shape": "straight", "waterlogged": "false"})
    c.set(15, 15, 24, "computercraft:computer_normal", {"facing": "south", "state": "off"})
    c.set(21, 14, 24, "minecraft:polished_andesite_stairs", {"facing": "north", "half": "top", "shape": "straight", "waterlogged": "false"})
    c.set(21, 15, 24, "computercraft:monitor_normal", {"facing": "south"})
    c.set(16, 14, 26, "create:orange_seat", NW)
    c.set(20, 14, 26, "create:light_blue_seat", NW)
    # Ceiling lamps
    for lx, lz in ((16, 26), (20, 26), (18, 28)):
        if c.blocks.get((lx, 18, lz), (AIR,))[0] != AIR:
            c.set(lx, 17, lz, LAMP, {"face": "ceiling", "facing": "north"})

    _ref_connect_steel_pipes(c)
    return c


def build_deep_space_observatory() -> StructureCanvas:
    """Derelict deep-space orbital observatory: multi-layer thermal sunshield, 2-deck octagonal science bus & quartz-glass geodesic dome, angled stepped optical telescope tube aimed into deep space, dual mast-mounted solar wings, aft EVA docking airlock, and progression-safe interior (zero crystal_driver)."""
    import math

    c = StructureCanvas(41, 27, 41)
    cx, cz = 20, 20

    WHITE = "immersiveengineering:sheetmetal_colored_white"
    LGRAY = "immersiveengineering:sheetmetal_colored_light_gray"
    ALU = "immersiveengineering:sheetmetal_aluminum"
    IRON_SM = "immersiveengineering:sheetmetal_iron"
    STEEL_SM = "immersiveengineering:sheetmetal_steel"
    COPPER_SM = "immersiveengineering:sheetmetal_copper"
    ORANGE_SM = "immersiveengineering:sheetmetal_colored_orange"
    CASING = "tfmg:heavy_machinery_casing"
    PLATES = "factory_blocks:large_plating"
    HAZARD = "factory_blocks:hazard"
    VENT = "factory_blocks:vent"
    MBOX = "factory_blocks:metalbox"
    CIRC = "factory_blocks:circuit"
    GCIRC = "factory_blocks:gcircuit"
    BCIRC = "factory_blocks:bcircuit"
    SCAF = "immersiveengineering:steel_scaffolding_standard"
    ASCAF = "immersiveengineering:alu_scaffolding_standard"
    GRATE = "immersiveengineering:steel_scaffolding_grate_top"
    AFENCE = "immersiveengineering:alu_fence"
    CELL_B = "immersiveengineering:slab_sheetmetal_colored_blue"
    CELL_K = "immersiveengineering:slab_sheetmetal_colored_black"
    CELL_STEEL = "immersiveengineering:slab_sheetmetal_steel"
    WIN = "minecraft:light_blue_stained_glass"
    CYAN_G = "minecraft:cyan_stained_glass"
    TINT = "minecraft:tinted_glass"
    QUARTZ = "minecraft:smooth_quartz"
    DOOR = "mcwdoors:metal_windowed_door"
    LAMP = "ad_astra:small_white_industrial_lamp"
    BLIGHT = "simplylight:illuminant_light_blue_block_on"
    NW = {"waterlogged": "false"}
    SLAB_B = {"type": "bottom", "waterlogged": "false"}

    # ------------------------------------------------------------------ 1. Ventral Multi-Layer Thermal Sunshield (JWST-inspired, Y=4..6)
    for x in range(11, 30):
        for z in range(11, 30):
            dx, dz = abs(x - cx), abs(z - cz)
            if dx + dz > 13:
                continue
            rim = dx + dz == 13 or dx == 9 or dz == 9
            # Lower golden/desh reflective foil layer (Y=4)
            c.set(x, 4, z, STEEL_SM if rim else DESH if (x + z) % 2 == 0 else COPPER_SM)
            # Upper aluminum thermal layer (Y=6, slightly smaller diamond)
            if dx + dz <= 11:
                rim2 = dx + dz == 11 or dx == 8 or dz == 8
                c.set(x, 6, z, STEEL_SM if rim2 else ALU if (dx + dz) % 2 == 0 else WHITE)
    # Truss struts linking sunshield layers cleanly into observatory keel (Y=5..7)
    for sx, sz in ((0, 0), (-5, 0), (5, 0), (0, -5), (0, 5), (-4, -4), (4, -4), (-4, 4), (4, 4)):
        c.set(cx + sx, 5, cz + sz, CASING if (sx == 0 and sz == 0) else SCAF, None if (sx == 0 and sz == 0) else NW)
        c.set(cx + sx, 7, cz + sz, SCAF, NW)

    # ------------------------------------------------------------------ 2. Main Octagonal 2-Deck Science Core & Geodesic Dome (X=13..27, Y=7..19, Z=13..27)
    # Lower deck (Lab & Data Archive): X=13..27, Y=7..13, Z=13..27
    lab_cells = set()
    for x in range(13, 28):
        for z in range(13, 28):
            dx, dz = abs(x - cx), abs(z - cz)
            if dx + dz > 10:
                continue
            for y in range(7, 14):
                if y == 7 and dx + dz > 9:
                    continue
                lab_cells.add((x, y, z))

    # Upper deck (Geodesic Observation Dome): X=15..25, Y=13..19, Z=15..25 (stepped hemisphere)
    dome_cells = set()
    for x in range(15, 26):
        for z in range(15, 26):
            dx, dz = abs(x - cx), abs(z - cz)
            if dx + dz > 7:
                continue
            for y in range(13, 20):
                if y == 19 and dx + dz > 3:
                    continue
                if y == 18 and dx + dz > 5:
                    continue
                if y == 17 and dx + dz > 6:
                    continue
                dome_cells.add((x, y, z))

    core_cells = lab_cells | dome_cells
    n18 = [(a, b, d) for a in (-1, 0, 1) for b in (-1, 0, 1) for d in (-1, 0, 1) if 1 <= abs(a) + abs(b) + abs(d) <= 2]
    for x, y, z in core_cells:
        on_skin = any((x + a, y + b, z + d) not in core_cells for a, b, d in n18)
        if not on_skin:
            c.set(x, y, z, AIR)
            continue
        dx, dz = abs(x - cx), abs(z - cz)
        if y >= 14:
            # Geodesic glass dome with steel & orange meridian ribs
            is_rib = (x == cx) or (z == cz) or (dx == dz and y in (14, 17, 18))
            if y == 19:
                blk = STEEL_SM if (dx == 0 or dz == 0) else GLASS
            elif y == 14:
                blk = ORANGE_SM if (dx == 5 or dz == 5) else STEEL_SM
            elif is_rib:
                blk = STEEL_SM
            else:
                blk = GLASS
        else:
            if y == 7:
                blk = PLATES if (x + z) % 2 == 0 else STEEL_SM
            elif y == 13:
                blk = STEEL_SM if (dx == 0 or dz == 0 or dx + dz == 10) else LGRAY
            elif y == 12:
                blk = ORANGE_SM if (dx == 7 or dz == 7) else STEEL_SM
            elif (dx == 7 or dz == 7) and y in (10, 11) and (dx <= 2 or dz <= 2) and not (z == 27 and dx <= 1):
                blk = WIN
            elif dx + dz == 10:
                blk = STEEL_SM if y in (8, 12) else LGRAY
            else:
                blk = WHITE if y in (9, 10, 11) else LGRAY
        c.set(x, y, z, blk)

    # Interior floor decks (Lab Floor Y=8, Dome Observation Floor Y=13)
    for x, y, z in core_cells:
        if y == 8 and (x, 9, z) in lab_cells and c.blocks[(x, 9, z)][0] == AIR:
            if abs(x - cx) <= 1 or abs(z - cz) <= 1:
                c.set(x, 8, z, "minecraft:light_gray_concrete")
            else:
                c.set(x, 8, z, HULL)
        if y == 13 and (x, 14, z) in dome_cells and c.blocks[(x, 14, z)][0] == AIR:
            c.set(x, 13, z, "minecraft:polished_andesite" if abs(x - cx) <= 2 and abs(z - cz) <= 2 else FLOOR)
    # Central solid anchor block for spacing.centralizar()
    c.set(cx, 8, cz, FLOOR)

    # ------------------------------------------------------------------ 3. Monumental Angled Deep-Space Optical Telescope Tube (North-Ascending, Z=3..14, Y=14..24)
    # Stepped cylindrical barrel climbing upward as it extends North from the observatory hull!
    tube_cells: set[tuple[int, int, int]] = set()
    for step_k in range(11):
        z = 14 - step_k  # Z=14 down to Z=4
        cy_t = 15 + (step_k * 5) // 10  # climbs smoothly from Y=15 to Y=20
        rad = 3.15
        for dx in range(-4, 5):
            for dy in range(-4, 5):
                if math.hypot(dx, dy) <= rad:
                    tube_cells.add((cx + dx, cy_t + dy, z))

    for x, y, z in tube_cells:
        on_skin = any((x + a, y + b, z + d) not in tube_cells for a, b, d in n18)
        if not on_skin:
            if z == 13:
                # Primary segmented optical mirror inside tube!
                c.set(x, y, z, CYAN_G if (x + y) % 2 == 0 else GLASS)
            else:
                c.set(x, y, z, AIR)
            continue
        # Leave front aperture open at Z=4 (keep 6-connected outer rim!)
        if z == 4 and math.hypot(x - cx, y - 20) < 2.1:
            c.set(x, y, z, AIR)
            continue
        if z in (4, 8, 12):
            blk = ORANGE_SM if (z == 4 and y >= 20) else STEEL_SM
        elif z in (5, 9):
            blk = COPPER_SM if y <= 17 else ALU
        else:
            blk = WHITE if y >= 18 else LGRAY
        c.set(x, y, z, blk)

    # Secondary mirror spider & focal tip at telescope mouth (Z=2..4, Y=20)
    c.set(cx, 20, 3, CASING)
    c.set(cx, 20, 2, "minecraft:end_rod", {"facing": "north"})
    for sdx, sdy in ((3, 0), (-3, 0), (0, 3), (0, -3)):
        _ref_strut(c, (cx + sdx, 20 + sdy, 4), (cx, 20, 3), AFENCE, NW, keep=True)
    # Heavy support cradle tying telescope barrel cleanly down to north hull & sunshield
    _ref_strut(c, (cx - 3, 15, 11), (cx - 4, 11, 13), SCAF, NW, keep=True)
    _ref_strut(c, (cx + 3, 15, 11), (cx + 4, 11, 13), SCAF, NW, keep=True)
    _ref_strut(c, (cx, 13, 12), (cx, 7, 13), SCAF, NW, keep=True)

    # Top dome telemetry beacon (Y=20..23)
    c.set(cx, 20, cz, CASING)
    c.set(cx, 21, cz, AFENCE, NW)
    c.set(cx, 22, cz, AFENCE, NW)
    c.set(cx, 23, cz, "minecraft:red_stained_glass")

    # ------------------------------------------------------------------ 4. Dual Mast-Mounted Solar Wings (West X=2..12, East X=28..38, Y=10)
    for sgn in (-1, 1):
        root_x = cx + sgn * 8
        for dy in (-1, 0, 1):
            c.set(root_x, 10 + dy, cz, CASING if dy == 0 else STEEL_SM)
        for i in range(1, 11):
            x = root_x + sgn * i
            c.set(x, 10, cz, ASCAF, NW)
            if i in (1, 6):
                continue
            for dz in (-3, -2, -1, 1, 2, 3):
                if sgn == -1 and i >= 9 and dz <= -2:
                    continue  # subtle derelict panel loss
                edge = abs(dz) == 3 or i in (2, 7, 10)
                c.set(x, 10, cz + dz, CELL_STEEL if edge else CELL_K if i in (4, 8) else CELL_B, SLAB_B)
        c.set(root_x + sgn * 10, 10, cz, STEEL_SM)
        _ref_strut(c, (root_x + sgn * 2, 10, cz), (cx + sgn * 7, 12, cz), SCAF, NW, keep=True)
        _ref_strut(c, (root_x + sgn * 2, 10, cz), (cx + sgn * 7, 8, cz), SCAF, NW, keep=True)

    # ------------------------------------------------------------------ 5. Aft Docking Airlock & EVA Approach Collar (South: Z=27..38)
    for z in range(27, 34):
        for x in range(18, 23):
            for y in range(8, 14):
                wx, wy, wz = x in (18, 22), y in (8, 13), z in (27, 33)
                if wx and wy:
                    continue
                if wx or wy or wz:
                    if y == 8:
                        blk = "minecraft:light_gray_concrete" if x == cx else HULL
                    elif y == 13:
                        blk = BLIGHT if (x == cx and z == 30) else STEEL_SM if z in (27, 30, 33) else LGRAY
                    elif z == 33:
                        blk = ORANGE_SM if y == 12 else STEEL_SM
                    elif z == 30 and wx and y in (10, 11):
                        blk = WIN
                    else:
                        blk = WHITE if y in (9, 10) else LGRAY
                    c.set(x, y, z, blk)
                else:
                    c.set(x, y, z, AIR)
    for dz_door in (27, 33):
        c.place_door(cx, 9, dz_door, DOOR, facing="south")
        c.set(cx, 11, dz_door, WIN)
        c.set(cx, 12, dz_door, BLIGHT)
    for y in (9, 10, 11):
        c.set(cx, y, 26, AIR)
        c.set(cx, y, 28, AIR)
        c.set(cx, y, 32, AIR)

    # External EVA walkway & octagonal docking ring (Z=34..38)
    for z in range(34, 39):
        for x in range(18, 23):
            rim = x in (18, 22) or z == 38
            c.set(x, 8, z, ORANGE_SM if (z == 38 and 19 <= x <= 21) else STEEL_SM if z == 38 else SCAF if rim else GRATE,
                  None if z == 38 else NW)
            if x in (18, 22) and z < 37:
                c.set(x, 9, z, AFENCE, NW)
        c.set(cx, 7, z, SCAF, NW)
    collar = [
        (17, 9), (17, 10), (17, 11), (17, 12), (18, 12), (18, 13), (19, 13), (20, 13),
        (21, 13), (22, 13), (22, 12), (23, 12), (23, 11), (23, 10), (23, 9), (18, 9), (22, 9),
    ]
    for x, y in collar:
        is_light = (x, y) in ((17, 11), (23, 11), (20, 13))
        c.set(x, y, 37, BLIGHT if is_light else ORANGE_SM if (x + y) % 2 == 0 else STEEL_SM)
    _ref_strut(c, (cx, 7, 27), (cx, 7, 34), SCAF, NW, keep=True)

    # ------------------------------------------------------------------ 6. Interiors: Airlock, Science Lab (Lower) & Geodesic Dome (Upper)
    # --- Airlock (Z=28..32, Y=9) ---
    c.set(19, 9, 30, "ad_astra:oxygen_distributor", {"face": "floor", "facing": "east", "lit": "false", "powered": "false"})
    c.set(21, 9, 30, "minecraft:barrel", {"facing": "up", "open": "false"})
    c.set(21, 10, 30, "create:gray_toolbox", {"facing": "west", "waterlogged": "false"})

    # --- Internal Ladder Shaft (Lower Lab Y=9 -> Upper Geodesic Dome Y=14) ---
    for y in range(9, 15):
        c.set(cx, y, 24, "ad_astra:steel_pillar", {"axis": "y"})
        c.set(cx, y, 23, "minecraft:ladder", {"facing": "north", "waterlogged": "false"})
    c.set(cx, 15, 23, AIR)
    c.set(cx, 16, 23, AIR)
    c.set(cx, 14, 22, AIR)
    c.set(cx, 15, 22, AIR)
    c.set(19, 14, 23, AFENCE, NW)
    c.set(21, 14, 23, AFENCE, NW)

    # --- Lower Deck: Science Lab & Telemetry Archive (Floor Y=8, Y=9..12) ---
    # West computing & telemetry wing (X=15, Z=17..23)
    c.set(15, 9, 17, MBOX)
    c.set(15, 10, 17, BCIRC)
    c.set(15, 9, 18, CASING)
    c.set(15, 9, 19, MBOX)
    c.set(15, 10, 19, CIRC)
    c.set(15, 9, 21, "refurbished_furniture:birch_storage_cabinet", {"facing": "east", "hinge": "left", "open": "false"})
    _chest(c, 15, 9, 22, "east", "p17_observatory_tech")  # Chest 1 — clear lid!
    # East stabilizer, Sputnik & solar reserve wing (X=25, Z=17..23)
    c.set(25, 9, 17, "rocketnautics:magnetic_stabilizer", {"powered": "false"})
    c.set(25, 10, 17, VENT)
    c.set(25, 9, 18, "ad_astra:solar_panel", {"facing": "west", "lit": "false", "powered": "false"})
    c.set(25, 9, 19, CASING)
    c.set(25, 10, 19, "rocketnautics:sputnik")
    c.set(25, 9, 21, MBOX)
    c.set(25, 10, 21, GCIRC)
    c.set(25, 9, 22, "minecraft:barrel", {"facing": "up", "open": "false"})
    # North optical calibration bench (Z=15, X=18..22) — NO cosmowarp:crystal_driver (Era VIII)!
    for x in range(18, 23):
        c.set(x, 9, 15, "minecraft:polished_andesite_stairs", {"facing": "north", "half": "top", "shape": "straight", "waterlogged": "false"})
    c.set(19, 10, 15, BCIRC)
    c.set(20, 10, 15, CASING)
    c.set(21, 10, 15, GCIRC)
    # Lab ceiling lights
    for lx, lz in ((17, 18), (23, 18), (17, 22), (23, 22)):
        if c.blocks.get((lx, 13, lz), (AIR,))[0] != AIR:
            c.set(lx, 12, lz, LAMP, {"face": "ceiling", "facing": "north"})

    # --- Upper Deck: Geodesic Observation Dome (Floor Y=13, Y=14..18) ---
    # Central holographic star-chart table
    c.set(cx, 14, cz, "rocketnautics:hologram_block")
    # North astronomical console (Z=17, X=18..22)
    for x in range(18, 23):
        c.set(x, 14, 17, "minecraft:polished_andesite_stairs", {"facing": "north", "half": "top", "shape": "straight", "waterlogged": "false"})
    c.set(19, 15, 17, "computercraft:monitor_advanced", {"facing": "south", "orientation": "north", "state": "none"})
    c.set(20, 15, 17, "computercraft:computer_advanced", {"facing": "south", "state": "off"})
    c.set(21, 15, 17, "computercraft:monitor_advanced", {"facing": "south", "orientation": "north", "state": "none"})
    c.set(20, 14, 18, "refurbished_furniture:oak_chair", {"facing": "north", "tucked": "false"})
    c.set(17, 14, 20, "minecraft:lectern", {"facing": "east", "has_book": "false", "powered": "false"})
    # East dome vault chest (Chest 2 — p17_observatory_vault, clear lid!)
    _chest(c, 23, 14, 20, "west", "p17_observatory_vault")
    c.set(23, 14, 21, "minecraft:barrel", {"facing": "up", "open": "false"})

    return c


def build_lunar_emergency_bunker() -> StructureCanvas:
    """Derelict lunar surface refuge: armored regolith foundation & berm, vaulted pressurized habitat dome, double-door airlock with exterior ramp, emergency comms tower, tilted solar rack, external fuel skid, and survival/propulsion interior."""
    c = StructureCanvas(33, 17, 27)
    cx = 16

    WHITE = "immersiveengineering:sheetmetal_colored_white"
    LGRAY = "immersiveengineering:sheetmetal_colored_light_gray"
    IRON_SM = "immersiveengineering:sheetmetal_iron"
    STEEL_SM = "immersiveengineering:sheetmetal_steel"
    COPPER_SM = "immersiveengineering:sheetmetal_copper"
    ORANGE_SM = "immersiveengineering:sheetmetal_colored_orange"
    CASING = "tfmg:heavy_machinery_casing"
    LPIPES = "factory_blocks:large_pipes"
    HAZARD = "factory_blocks:hazard"
    VENT = "factory_blocks:vent"
    MBOX = "factory_blocks:metalbox"
    CIRC = "factory_blocks:circuit"
    GCIRC = "factory_blocks:gcircuit"
    SCAF = "immersiveengineering:steel_scaffolding_standard"
    ASCAF = "immersiveengineering:alu_scaffolding_standard"
    GRATE = "immersiveengineering:steel_scaffolding_grate_top"
    AFENCE = "immersiveengineering:alu_fence"
    CELL_B = "immersiveengineering:slab_sheetmetal_colored_blue"
    CELL_K = "immersiveengineering:slab_sheetmetal_colored_black"
    CELL_STEEL = "immersiveengineering:slab_sheetmetal_steel"
    REG_BRICK = "rocketnautics:lunar_regolith_brick"
    MOON_BRICK = "ad_astra:moon_stone_bricks"
    MOON_POL = "ad_astra:polished_moon_stone"
    REG = "rocketnautics:lunar_regolith"
    WIN = "minecraft:light_blue_stained_glass"
    TINT = "minecraft:tinted_glass"
    QUARTZ = "minecraft:smooth_quartz"
    DOOR = "mcwdoors:metal_windowed_door"
    LAMP = "ad_astra:small_white_industrial_lamp"
    BLIGHT = "simplylight:illuminant_light_blue_block_on"
    NW = {"waterlogged": "false"}
    SLAB_B = {"type": "bottom", "waterlogged": "false"}

    # ------------------------------------------------------------------ 1. Chamfered Lunar Regolith Foundation Pad & Radiation Berm (Y=0..3)
    for x in range(2, 31):
        for z in range(2, 25):
            dx, dz = abs(x - cx), abs(z - 13)
            if dx + dz > 20:
                continue
            # Solid lunar pad at Y=0..1 so beard_thin blends smoothly into lunar terrain
            pad_blk = MOON_BRICK if (dx + dz >= 18) else REG_BRICK if (x + z) % 3 != 0 else MOON_POL
            c.set(x, 0, z, pad_blk)
            if dx + dz <= 19:
                c.set(x, 1, z, MOON_POL if (dx <= 10 and dz <= 7) else REG_BRICK if (x + z) % 2 == 0 else MOON_BRICK)

    # Sloped regolith radiation berm hugging the West, North and East flanks of the habitat (Y=2..4)
    for x in range(4, 29):
        for z in range(3, 21):
            dx, dz = abs(x - cx), abs(z - 12)
            # Only around the outer skirt of the vaulted dome
            if 9 <= dx <= 12 and dz <= 7:
                h_max = 4 if dx == 9 else (3 if dx == 10 else 2)
                for y in range(2, h_max + 1):
                    c.set(x, y, z, REG_BRICK if y < h_max else REG if (x + z) % 2 == 0 else MOON_BRICK)
            elif dx <= 10 and 7 <= dz <= 9 and z < 12:
                h_max = 4 if dz == 7 else (3 if dz == 8 else 2)
                for y in range(2, h_max + 1):
                    c.set(x, y, z, REG_BRICK if y < h_max else REG if (x + z) % 2 == 0 else MOON_BRICK)

    # ------------------------------------------------------------------ 2. Vaulted Pressurized Habitat Dome (X=7..25, Y=2..9, Z=5..19)
    # Cross-section along Z (Z=5..19, center Z=12) arches over Y=2..9!
    dome_cells = set()
    for x in range(7, 26):
        for z in range(5, 20):
            dx, dz = abs(x - cx), abs(z - 12)
            if dx + dz > 14:
                continue  # chamfered corners
            for y in range(2, 10):
                # Vaulted barrel roof taper in Z and slight bevel at X ends
                if y == 9 and (dz > 3 or dx > 7):
                    continue
                if y == 8 and (dz > 5 or dx > 8):
                    continue
                if y == 7 and dz > 6:
                    continue
                dome_cells.add((x, y, z))

    n18 = [(a, b, d) for a in (-1, 0, 1) for b in (-1, 0, 1) for d in (-1, 0, 1) if 1 <= abs(a) + abs(b) + abs(d) <= 2]
    for x, y, z in dome_cells:
        on_skin = any((x + a, y + b, z + d) not in dome_cells for a, b, d in n18)
        if not on_skin:
            c.set(x, y, z, AIR)
            continue
        if y == 2:
            blk = FLOOR
        elif y == 9:
            blk = ORANGE_SM if x in (11, 16, 21) else STEEL_SM if abs(z - 12) == 3 else WHITE
        elif x in (7, 11, 16, 21, 25):
            blk = ORANGE_SM if y == 6 else STEEL_SM
        elif z == 5 and y in (4, 5) and x in (13, 14, 15, 17, 18, 19):
            blk = WIN  # North lunar horizon viewport
        elif z == 19 and y in (4, 5) and x in (10, 11, 21, 22):
            blk = TINT
        elif y in (7, 8):
            blk = LGRAY if (z + x) % 2 == 0 else WHITE
        else:
            blk = WHITE if y in (4, 5) else LGRAY
        c.set(x, y, z, blk)

    # Interior floor at Y=2 (leaving headroom Y=3..7)
    for x, y, z in dome_cells:
        if y == 2 and (x, 3, z) in dome_cells and c.blocks[(x, 3, z)][0] == AIR:
            if abs(x - cx) <= 1 or z in (12, 13):
                c.set(x, 2, z, "minecraft:light_gray_concrete")
            elif x in (12, 20) and 8 <= z <= 16:
                c.set(x, 2, z, HAZARD)
            else:
                c.set(x, 2, z, HULL)
    # Central solid anchor block for spacing.centralizar()
    c.set(cx, 2, 12, FLOOR)

    # Clear north horizon berm right in front of viewport so windows look out over the Moon!
    for x in range(13, 20):
        for y in (4, 5, 6):
            for z in (3, 4):
                c.set(x, y, z, AIR)

    # ------------------------------------------------------------------ 3. Double-Door Emergency Airlock & Lunar Surface Ramp (South: Z=19..25)
    for z in range(19, 25):
        for x in range(14, 19):
            for y in range(2, 8):
                wx, wy, wz = x in (14, 18), y in (2, 7), z in (19, 24)
                if wx and wy:
                    continue
                if wx or wy or wz:
                    if y == 2:
                        blk = "minecraft:light_gray_concrete" if x == cx else HULL
                    elif y == 7:
                        blk = BLIGHT if (x == cx and z == 22) else STEEL_SM if z in (19, 22, 24) else LGRAY
                    elif z == 24:
                        blk = ORANGE_SM if y == 6 else STEEL_SM
                    elif z == 22 and wx and y in (4, 5):
                        blk = WIN
                    else:
                        blk = WHITE if y in (3, 4) else LGRAY
                    c.set(x, y, z, blk)
                else:
                    c.set(x, y, z, AIR)

    # Two hand-openable doors in series ("duas portas, sempre uma fechada" — ATL-048!)
    for dz_door in (19, 24):
        c.place_door(cx, 3, dz_door, DOOR, facing="south")
        c.set(cx, 5, dz_door, WIN)
        c.set(cx, 6, dz_door, BLIGHT)
    for y in (3, 4, 5):
        c.set(cx, y, 18, AIR)
        c.set(cx, y, 20, AIR)
        c.set(cx, y, 23, AIR)

    # Exterior entry ramp from lunar surface (Y=1 at Z=25..26) up to airlock threshold (Y=2 at Z=24)
    for x in range(14, 19):
        c.set(x, 1, 25, MOON_POL if 15 <= x <= 17 else STEEL_SM)
        c.set(x, 1, 26, MOON_BRICK)
        c.set(x, 0, 25, MOON_BRICK)
        c.set(x, 0, 26, MOON_BRICK)
    for x in (15, 16, 17):
        c.set(x, 2, 25, "ad_astra:steel_plating_stairs", {"facing": "north", "half": "bottom", "shape": "straight", "waterlogged": "false"})
    c.set(14, 2, 25, AFENCE, NW)
    c.set(18, 2, 25, AFENCE, NW)

    # ------------------------------------------------------------------ 4. Roof Emergency Comms Tower & Tilted Solar Array (Y=9..16)
    # West solar array mounted on roof truss rack (X=9..14, Z=9..15, Y=9..11)
    for z in (10, 14):
        c.set(12, 10, z, SCAF, NW)
        c.set(10, 9, z, SCAF, NW)
        c.set(14, 10, z, SCAF, NW)
    for x in range(9, 15):
        c.set(x, 11, 12, ASCAF, NW)
        for z in (9, 10, 11, 13, 14, 15):
            edge = x in (9, 14) or z in (9, 15)
            c.set(x, 11, z, CELL_STEEL if edge else CELL_K if x == 12 else CELL_B, SLAB_B)
    c.set(12, 10, 12, CASING)

    # East emergency beacon & dish mast (X=21, Z=12, Y=9..16)
    c.set(21, 9, 12, STEEL_SM)
    c.set(21, 10, 12, CASING)
    for y in range(11, 16):
        c.set(21, y, 12, SCAF if y <= 12 else AFENCE, NW)
    c.set(21, 16, 12, "minecraft:red_stained_glass")
    c.set(20, 14, 12, "minecraft:lightning_rod", {"facing": "west", "powered": "false", "waterlogged": "false"})
    c.set(22, 14, 12, "minecraft:lightning_rod", {"facing": "east", "powered": "false", "waterlogged": "false"})
    # Compact directional dish mounted on mast at Y=12..13, Z=10..11
    for dx in (-1, 0, 1):
        for dy in (11, 12, 13):
            c.set(21 + dx, dy, 10, QUARTZ if (dx == 0 and dy == 12) else IRON_SM)
    c.set(21, 12, 11, CASING)
    c.set(21, 12, 9, "minecraft:end_rod", {"facing": "north"})

    # ------------------------------------------------------------------ 5. External Propellant Skid on East Pad (X=25..29, Y=2..6, Z=10..15)
    for x in range(25, 30):
        for z in range(10, 16):
            c.set(x, 2, z, STEEL_SM if (x == 29 or z in (10, 15)) else GRATE, None if (x == 29 or z in (10, 15)) else NW)
    # Horizontal propellant tank + piping entering bunker wall at X=25
    for z in (11, 12, 13, 14):
        c.set(27, 3, z, WHITE if z in (12, 13) else STEEL_SM)
        c.set(27, 4, z, ORANGE_SM if z == 12 else WHITE if z == 13 else STEEL_SM)
        c.set(28, 3, z, LGRAY if z in (12, 13) else STEEL_SM)
        c.set(28, 4, z, WHITE if z in (12, 13) else STEEL_SM)
    c.set(27, 3, 10, "rocketnautics:hose_anchor", {"facing": "north"})
    c.set(27, 3, 15, "rocketnautics:hose_anchor", {"facing": "south"})
    c.set(26, 3, 12, "tfmg:steel_pipe")
    c.set(26, 4, 12, "tfmg:steel_pipe")
    c.set(25, 4, 12, LPIPES)

    # ------------------------------------------------------------------ 6. Interior: Airlock Life Support, Crew Quarters, Radio Post & Propulsion Bay
    # --- Airlock (Z=20..23, Y=3) ---
    c.set(15, 3, 21, "ad_astra:oxygen_loader", {"facing": "east", "lit": "false", "powered": "false"})
    c.set(15, 3, 22, "ad_astra:oxygen_distributor", {"face": "floor", "facing": "east", "lit": "false", "powered": "false"})
    c.set(17, 3, 21, "minecraft:barrel", {"facing": "up", "open": "false"})
    c.set(17, 4, 21, "create:gray_toolbox", {"facing": "west", "waterlogged": "false"})
    c.set(17, 3, 22, MBOX)

    # --- North Radio & Telemetry Desk (Z=7, X=13..19, facing horizon window) ---
    for x in range(13, 20):
        c.set(x, 3, 7, "minecraft:polished_andesite_stairs", {"facing": "north", "half": "top", "shape": "straight", "waterlogged": "false"})
    c.set(14, 4, 7, "computercraft:monitor_normal", {"facing": "south"})
    c.set(16, 4, 7, "computercraft:computer_normal", {"facing": "south", "state": "off"})
    c.set(18, 4, 7, "computercraft:monitor_normal", {"facing": "south"})
    c.set(13, 4, 7, "minecraft:lever", {"face": "floor", "facing": "south", "powered": "false"})
    c.set(19, 4, 7, "minecraft:lever", {"face": "floor", "facing": "south", "powered": "false"})
    c.set(16, 3, 9, "create:orange_seat", NW)
    c.set(14, 3, 9, "minecraft:lectern", {"facing": "south", "has_book": "false", "powered": "false"})

    # --- West Crew Quarters & Survival Supplies (X=8..11, Z=8..17) ---
    c.place_bed(9, 3, 9, color="white", facing="west")
    c.place_bed(9, 3, 11, color="white", facing="west")
    c.set(9, 3, 15, "refurbished_furniture:light_gray_sofa", {"facing": "east", "shape": "left"})
    c.set(9, 3, 16, "refurbished_furniture:light_gray_sofa", {"facing": "east", "shape": "right"})
    c.set(11, 3, 17, "refurbished_furniture:birch_storage_cabinet", {"facing": "north", "hinge": "left", "open": "false"})
    _chest(c, 12, 3, 17, "north", "p17_lunar_bunker_common")  # Chest 1 — clear lid!
    c.set(13, 3, 17, "minecraft:barrel", {"facing": "up", "open": "false"})

    # --- East Propulsion & Salvage Workshop (X=21..24, Z=8..17) ---
    # Zero ad_astra:energizer (Tier 2 Marte)! Only Era VI-VII lunar-appropriate salvage gear:
    c.set(23, 3, 9, CASING)
    c.set(23, 4, 9, "rocketnautics:sputnik")
    c.set(23, 3, 11, "ad_astra_giselle_addon:fuel_loader")
    c.set(23, 3, 12, LPIPES)
    c.set(23, 4, 12, VENT)
    c.set(23, 3, 14, "ad_astranautics:steel_engine", {"facing": "west", "lit": "false", "power": "0"})
    c.set(23, 3, 15, "rocketnautics:booster_thruster", {"facing": "up", "powered": "false"})
    c.set(22, 3, 17, "minecraft:barrel", {"facing": "up", "open": "false"})
    _chest(c, 20, 3, 17, "north", "p17_lunar_bunker_vault")  # Chest 2 — clear lid!
    c.set(19, 3, 17, "refurbished_furniture:birch_storage_cabinet", {"facing": "north", "hinge": "left", "open": "false"})
    c.set(21, 3, 8, MBOX)
    c.set(21, 4, 8, CIRC)
    c.set(11, 3, 8, MBOX)
    c.set(11, 4, 8, GCIRC)

    # Interior partition pillars framing the three zones cleanly (with wide open walkways)
    for x in (12, 20):
        for z in (10, 14):
            for y in (3, 4, 5, 6):
                if c.blocks.get((x, y, z), (AIR,))[0] == AIR:
                    c.set(x, y, z, "ad_astra:steel_pillar", {"axis": "y"})

    # Ceiling industrial lamps
    for lx, lz in ((10, 12), (16, 12), (22, 12), (16, 15)):
        for ly in (8, 7, 6):
            if c.blocks.get((lx, ly, lz), (AIR,))[0] == AIR and c.blocks.get((lx, ly + 1, lz), (AIR,))[0] != AIR:
                c.set(lx, ly, lz, LAMP, {"face": "ceiling", "facing": "north"})
                break

    _ref_connect_steel_pipes(c)
    return c


P17_SPACE_LOOT_TABLES = {
    "p17_orbital_comms": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("ad_astra:steel_plate", 18, 2, 5),
                ("rocketnautics:titanium_sheet", 12, 1, 3),
                ("computercraft:cable", 14, 4, 8),
                ("ae2:quartz_glass", 10, 2, 6),
                ("simplylight:illuminant_panel", 10, 2, 4),
                ("ad_astra:steel_cable", 12, 2, 6),
            ]),
            _rare_bonus([("rocketnautics:sputnik", 2), ("computercraft:wireless_modem_advanced", 5), ("ascension:ancient_telemetry_chip", 4)], empty_weight=50),
        ],
    },
    "p17_orbital_comms_vault": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 4, [
                ("computercraft:wireless_modem_advanced", 12, 1, 2),
                ("ae2:engineering_processor", 10, 1, 3),
                ("rocketnautics:titanium_alloy", 10, 1, 3),
                ("ad_astra:desh_plate", 12, 2, 4),
                ("ad_astra:solar_panel", 6, 1, 1),
            ]),
            _rare_bonus([("rocketnautics:sputnik", 4), ("cosmowarp:memory_card", 4), ("ascension:digital_processor", 3)], empty_weight=45),
        ],
    },
    "p17_shipyard_tech": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("rocketnautics:titanium_ingot", 14, 2, 5),
                ("ad_astra:steel_plate", 16, 2, 6),
                ("create:sturdy_sheet", 12, 2, 4),
                ("create:precision_mechanism", 8, 1, 2),
                ("rocketnautics:hose_anchor", 16, 1, 3),
            ]),
            _rare_bonus([("rocketnautics:rcs_thruster", 4), ("rocketnautics:copper_nozzle", 6), ("ad_astra:steel_tank", 5)], empty_weight=45),
        ],
    },
    "p17_shipyard_vault": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 4, [
                ("rocketnautics:titanium_alloy_sheet", 12, 1, 3),
                ("rocketnautics:titanium_nozzle", 10, 1, 2),
                ("ad_astra:desh_tank", 8, 1, 1),
                ("mekanism:basic_control_circuit", 10, 1, 2),
                ("ad_astra:etrionic_capacitor", 6, 1, 1),
            ]),
            _rare_bonus([("ad_astranautics:steel_engine", 4), ("rocketnautics:rocket_thruster", 3), ("rocketnautics:magnetic_stabilizer", 3)], empty_weight=50),
        ],
    },
    "p17_refinery_tech": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("ad_astra:desh_fluid_pipe", 14, 2, 6),
                ("ad_astra:steel_tank", 10, 1, 2),
                ("rocketnautics:hose_anchor", 12, 1, 3),
                ("rocketnautics:titanium_sheet", 12, 2, 4),
                ("ad_astra_giselle_addon:oxygen_can", 10, 1, 2),
            ]),
            _rare_bonus([("ad_astra:fuel_bucket", 6), ("ad_astra_giselle_addon:fuel_loader", 4)], empty_weight=50),
        ],
    },
    "p17_refinery_vault": {
        "type": "minecraft:chest",
        "pools": [
            _pool(2, 4, [
                ("ad_astra:ostrum_plate", 10, 1, 3),
                ("rocketnautics:titanium_alloy", 12, 2, 4),
                ("ad_astra:desh_tank", 8, 1, 2),
                ("mekanism:alloy_reinforced", 10, 1, 3),
            ]),
            _rare_bonus([("ad_astra:cryo_freezer", 3), ("ad_astra:energizer", 3)], empty_weight=55),
        ],
    },
    "p17_asteroid_common": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("rocketnautics:raw_titanium", 18, 2, 6),
                ("rocketnautics:lunar_regolith", 14, 4, 12),
                ("ad_astra:raw_desh", 12, 2, 4),
                ("cosmowarp:raw_moon_crystal", 10, 1, 3),
                ("create:crushed_raw_iron", 12, 2, 6),
            ]),
            _rare_bonus([("cosmowarp:moon_crystal", 5), ("rocketnautics:crushed_raw_titanium", 7)], empty_weight=45),
        ],
    },
    "p17_asteroid_vault": {
        "type": "minecraft:chest",
        "pools": [
            _pool(2, 4, [
                ("cosmowarp:moon_crystal", 12, 1, 3),
                ("rocketnautics:titanium_alloy", 12, 1, 4),
                ("ad_astra:desh_ingot", 12, 2, 5),
                ("oritech:fluxite", 8, 1, 3),
            ]),
            _rare_bonus([("cosmowarp:warp_crystal", 3), ("cosmowarp:crystal_driver", 3)], empty_weight=55),
        ],
    },
    "p17_observatory_tech": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("computercraft:monitor_advanced", 10, 1, 2),
                ("ae2:calculation_processor", 12, 1, 3),
                ("ae2:logic_processor", 12, 1, 3),
                ("rocketnautics:titanium_casing", 10, 2, 4),
                ("ad_astra:solar_panel", 6, 1, 1),
            ]),
            _rare_bonus([("rocketnautics:hologram_block", 4), ("ascension:ancient_telemetry_chip", 5)], empty_weight=50),
        ],
    },
    "p17_observatory_vault": {
        "type": "minecraft:chest",
        "pools": [
            _pool(2, 4, [
                ("cosmowarp:memory_card", 10, 1, 2),
                ("cosmowarp:moon_crystal", 12, 1, 3),
                ("ae2:engineering_processor", 10, 1, 3),
                ("ad_astra:ostrum_plate", 10, 1, 3),
                ("pneumaticcraft:printed_circuit_board", 8, 1, 2),
            ]),
            _rare_bonus([("cosmowarp:warp_crystal", 4), ("rocketnautics:sputnik", 4), ("rocketnautics:music_disc_space", 5)], empty_weight=45),
        ],
    },
    "p17_lunar_bunker_common": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("rocketnautics:lunar_regolith_brick", 14, 4, 10),
                ("ad_astra_giselle_addon:oxygen_can", 10, 1, 2),
                ("ad_astra:steel_plate", 14, 2, 5),
                ("minecraft:cooked_beef", 12, 2, 5),
                ("rocketnautics:raw_titanium", 12, 2, 4),
            ]),
            _rare_bonus([("rocketnautics:space_helmet", 3), ("ad_astra:launch_pad", 5)], empty_weight=45),
        ],
    },
    "p17_lunar_bunker_vault": {
        "type": "minecraft:chest",
        "pools": [
            _pool(2, 4, [
                ("ad_astra:desh_plate", 12, 2, 4),
                ("rocketnautics:titanium_ingot", 12, 2, 5),
                ("ad_astra:steel_tank", 8, 1, 1),
                ("cosmowarp:raw_moon_crystal", 10, 1, 3),
            ]),
            _rare_bonus([("rocketnautics:jetpack", 2), ("ad_astranautics:steel_engine", 3), ("rocketnautics:music_disc_space", 5)], empty_weight=55),
        ],
    },
}


P17_SPACE_SPECS = [
    {
        "id": "orbital_relay_satellite",
        "category": "espaco",
        "title": "Satélite de Relé Orbital",
        "phase": 17,
        "biomes": ORBITAL_BIOMES,
        "heightmap": None,
        "start_y": 140,
        "terrain_adaptation": "none",
        "ignore_waterlogging": False,
        "jigsaw_size": 1,
        "max_distance_from_center": 48,
        "spacing": 132,
        "separation": 64,
        "salt": 170101,
        "loot_table": "ascension:chests/p17_orbital_comms",
        "additional_loot_tables": ["ascension:chests/p17_orbital_comms_vault"],
        "elements": [("orbital_relay_satellite", 1, build_orbital_relay_satellite)],
    },
    {
        "id": "orbital_shipyard_berth",
        "category": "espaco",
        "title": "Estaleiro Orbital Abandonado",
        "phase": 17,
        "biomes": ORBITAL_BIOMES,
        "heightmap": None,
        "start_y": 150,
        "terrain_adaptation": "none",
        "ignore_waterlogging": False,
        "jigsaw_size": 1,
        "max_distance_from_center": 48,
        "spacing": 140,
        "separation": 68,
        "salt": 170102,
        "loot_table": "ascension:chests/p17_shipyard_tech",
        "additional_loot_tables": ["ascension:chests/p17_shipyard_vault"],
        "elements": [("orbital_shipyard_berth", 1, build_orbital_shipyard_berth)],
    },
    {
        "id": "orbital_fuel_refinery",
        "category": "espaco",
        "title": "Refinaria Orbital de Propelente",
        "phase": 17,
        "biomes": ORBITAL_BIOMES,
        "heightmap": None,
        "start_y": 135,
        "terrain_adaptation": "none",
        "ignore_waterlogging": False,
        "jigsaw_size": 1,
        "max_distance_from_center": 48,
        "spacing": 136,
        "separation": 66,
        "salt": 170103,
        "loot_table": "ascension:chests/p17_refinery_tech",
        "additional_loot_tables": ["ascension:chests/p17_refinery_vault"],
        "elements": [("orbital_fuel_refinery", 1, build_orbital_fuel_refinery)],
    },
    {
        "id": "asteroid_mining_rig",
        "category": "espaco",
        "title": "Complexo de Mineração de Asteroide",
        "phase": 17,
        "biomes": ORBITAL_BIOMES,
        "heightmap": None,
        "start_y": 125,
        "terrain_adaptation": "none",
        "ignore_waterlogging": False,
        "jigsaw_size": 1,
        "max_distance_from_center": 48,
        "spacing": 136,
        "separation": 66,
        "salt": 170104,
        "loot_table": "ascension:chests/p17_asteroid_common",
        "additional_loot_tables": ["ascension:chests/p17_asteroid_vault"],
        "elements": [("asteroid_mining_rig", 1, build_asteroid_mining_rig)],
    },
    {
        "id": "deep_space_observatory",
        "category": "espaco",
        "title": "Observatório do Espaço Profundo",
        "phase": 17,
        "biomes": ORBITAL_BIOMES,
        "heightmap": None,
        "start_y": 160,
        "terrain_adaptation": "none",
        "ignore_waterlogging": False,
        "jigsaw_size": 1,
        "max_distance_from_center": 48,
        "spacing": 144,
        "separation": 70,
        "salt": 170105,
        "loot_table": "ascension:chests/p17_observatory_tech",
        "additional_loot_tables": ["ascension:chests/p17_observatory_vault"],
        "elements": [("deep_space_observatory", 1, build_deep_space_observatory)],
    },
    {
        "id": "lunar_emergency_bunker",
        "category": "espaco",
        "title": "Abrigo de Emergência Lunar",
        "phase": 17,
        "biomes": LUNAR_SURFACE_BIOMES,
        "heightmap": "WORLD_SURFACE_WG",
        "start_y": 0,
        "terrain_adaptation": "beard_thin",
        "ignore_waterlogging": False,
        "jigsaw_size": 1,
        "max_distance_from_center": 48,
        "spacing": 100,
        "separation": 48,
        "salt": 170106,
        "loot_table": "ascension:chests/p17_lunar_bunker_common",
        "additional_loot_tables": ["ascension:chests/p17_lunar_bunker_vault"],
        "elements": [("lunar_emergency_bunker", 1, build_lunar_emergency_bunker)],
    },
]


def export_space_structures(names: list[str] | None = None) -> list[Path]:
    """Gera e grava os NBTs da Fase 17 garantindo a ancora jigsaw ascension:centro."""
    import sys
    from pathlib import Path as _Path

    root = _Path(__file__).resolve().parents[2]
    tools_dir = str(root / "tools")
    if tools_dir not in sys.path:
        sys.path.insert(0, tools_dir)

    from f19 import spacing
    from nbt_lib import read_gzip_nbt, write_gzip_nbt

    out_dir = root / "pack" / "kubejs" / "data" / "ascension" / "structure"
    wanted = set(names) if names else None
    written: list[Path] = []
    for spec in P17_SPACE_SPECS:
        sid = spec["id"]
        if wanted is not None and sid not in wanted:
            continue
        for loc, _weight, builder in spec["elements"]:
            canvas = builder()
            nbt_path = out_dir / f"{loc}.nbt"
            write_gzip_nbt(nbt_path, canvas.to_nbt())
            spacing.centralizar(nbt_path)
            # Valida imediatamente que a ancora central foi gravada no NBT.
            data = read_gzip_nbt(nbt_path)
            has_centro = any(
                b.get("nbt", {}).get("name") == spacing.CENTRO
                for b in data.get("blocks", [])
            )
            if not has_centro:
                raise RuntimeError(f"{nbt_path.name}: falha ao gravar ancora {spacing.CENTRO}")
            written.append(nbt_path)
    return written


if __name__ == "__main__":
    import sys

    targets = sys.argv[1:] or None
    paths = export_space_structures(targets)
    for p in paths:
        print(f"OK {p.name} (com ancora ascension:centro)")
