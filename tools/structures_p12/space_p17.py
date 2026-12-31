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
    """Compact derelict communications satellite with Sputnik core, solar wings, and telemetry vault."""
    c = StructureCanvas(25, 13, 19)
    # Central pressurized bus
    _hollow(c, 9, 3, 6, 15, 9, 12, TI_CASE, floor=FLOOR, roof=HULL)
    _box(c, 10, 6, 6, 14, 6, 6, GLASS)
    _box(c, 10, 6, 12, 14, 6, 12, GLASS)
    c.set(12, 8, 9, LIGHT)
    # Solar wings
    _solar_wing(c, 1, 6, 7, 8, 11)
    _solar_wing(c, 16, 6, 7, 23, 11)
    _box(c, 8, 6, 9, 9, 6, 9, S_RIB)
    _box(c, 15, 6, 9, 16, 6, 9, S_RIB)
    # Dorsal & ventral comms masts
    _antenna(c, 12, 10, 9, 2)
    c.set(12, 2, 9, "rocketnautics:rcs_thruster", {"facing": "down"})
    c.set(9, 6, 9, "rocketnautics:rcs_thruster", {"facing": "west"})
    c.set(15, 6, 9, "rocketnautics:rcs_thruster", {"facing": "east"})
    # Interior equipment (de-energized, recoverable)
    c.set(12, 4, 9, "rocketnautics:sputnik")
    c.set(10, 4, 10, "computercraft:computer_advanced", {"facing": "north"})
    c.set(11, 4, 10, "computercraft:disk_drive", {"facing": "north"})
    c.set(13, 4, 10, "ae2:drive", {"facing": "north"})
    c.set(14, 4, 10, "ad_astra:solar_panel")
    c.set(10, 4, 7, "ad_astra:oxygen_distributor", {"facing": "south"})
    c.set(14, 4, 7, "rocketnautics:magnetic_stabilizer", {"powered": "false"})
    _chest(c, 12, 4, 7, "south", "p17_orbital_comms")
    _chest(c, 12, 4, 11, "north", "p17_orbital_comms_vault")
    return c


def build_orbital_shipyard_berth() -> StructureCanvas:
    """Open truss drydock frame for assembling spacecraft with docking collar and control room."""
    c = StructureCanvas(33, 17, 25)
    # Control cabin at west end
    _hollow(c, 1, 5, 8, 9, 11, 16, STEEL, floor=FLOOR, roof=HULL)
    _box(c, 9, 7, 10, 9, 9, 14, GLASS)
    c.set(4, 10, 12, LIGHT)
    c.set(7, 10, 12, LIGHT)
    # Gantry truss framing drydock bay
    for z in (4, 20):
        _box(c, 10, 3, z, 30, 3, z, S_RIB)
        _box(c, 10, 13, z, 30, 13, z, S_RIB)
        for x in (10, 16, 22, 28):
            _box(c, x, 3, z, x, 13, z, RIB)
    for x in (10, 16, 22, 28):
        _box(c, x, 3, 4, x, 3, 20, STRIPE if x in (10, 28) else DARK)
        _box(c, x, 13, 4, x, 13, 20, RIB)
    # Docked walkway & ring
    _box(c, 10, 5, 11, 29, 5, 13, "ad_astra:iron_plating_slab", {"type": "top"})
    _dock_ring(c, 30, 8, 12, axis="x")
    # Control cabin & engineering gear
    c.set(3, 6, 10, "rocketnautics:hologram_block")
    c.set(3, 6, 14, "computercraft:computer_advanced", {"facing": "east"})
    c.set(4, 6, 14, "ae2:crafting_unit", {"formed": "false"})
    c.set(5, 6, 14, "mekanism:metallurgic_infuser", {"facing": "north"})
    c.set(6, 6, 14, "ad_astra:oxygen_loader", {"facing": "north"})
    c.set(2, 6, 12, "ad_astra:energizer", {"facing": "east"})
    c.set(12, 6, 12, "rocketnautics:thruster_mount", {"facing": "east"})
    c.set(14, 6, 12, "ad_astranautics:steel_engine", {"facing": "west"})
    c.set(18, 6, 10, "rocketnautics:rocket_thruster", {"facing": "west"})
    c.set(18, 6, 14, "rocketnautics:rcs_thruster", {"facing": "north"})
    c.set(5, 6, 9, "create:mechanical_crafter", {"facing": "south"})
    _chest(c, 7, 6, 9, "south", "p17_shipyard_tech")
    _chest(c, 7, 6, 15, "north", "p17_shipyard_vault")
    _solar_wing(c, 2, 12, 1, 8, 6)
    _solar_wing(c, 2, 12, 18, 8, 23)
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
    c.set(31, 9, 18, "mekanism:electrolytic_separator", {"facing": "west", "active": "false"})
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
    """Ore-rich artificial asteroid cluster anchored to an automated mining rig."""
    c = StructureCanvas(25, 19, 25)
    # Irregular asteroid core with real titanium & moon crystal ores
    for x in range(4, 21):
        for y in range(2, 11):
            for z in range(4, 21):
                dx, dy, dz = (x - 12) / 7.5, (y - 6) / 4.2, (z - 12) / 7.5
                d = dx * dx + dy * dy + dz * dz
                if d <= 0.92:
                    if (x + y * 3 + z * 5) % 19 == 0:
                        blk = "rocketnautics:titanium_ore"
                    elif (x * 7 + y + z * 3) % 23 == 0:
                        blk = "cosmowarp:moon_crystal_ore"
                    elif (x + y + z) % 17 == 0:
                        blk = "ad_astra:moon_desh_ore"
                    elif (x * 2 + z) % 5 == 0:
                        blk = "rocketnautics:lunar_aged_basalt"
                    else:
                        blk = "rocketnautics:lunar_regolith"
                    c.set(x, y, z, blk)
    # Drilling gantry mounted on top of asteroid
    _hollow(c, 8, 10, 8, 16, 15, 16, TI_CASE, floor=FLOOR, roof=STEEL)
    _box(c, 10, 12, 8, 14, 13, 8, GLASS)
    _box(c, 10, 12, 16, 14, 13, 16, GLASS)
    c.set(12, 14, 12, LIGHT)
    # Vertical drill shaft down into asteroid
    _box(c, 12, 5, 12, 12, 10, 12, "minecraft:iron_bars")
    c.set(12, 11, 12, "create:mechanical_drill", {"facing": "down"})
    # Side RCS stabilization thrusters
    c.set(7, 12, 12, "rocketnautics:rcs_thruster", {"facing": "west"})
    c.set(17, 12, 12, "rocketnautics:rcs_thruster", {"facing": "east"})
    _antenna(c, 12, 16, 12, 1)
    # Interior mining control & storage
    c.set(9, 11, 14, "mekanism:enrichment_chamber", {"facing": "north"})
    c.set(10, 11, 14, "ad_astra:oxygen_distributor", {"facing": "north"})
    c.set(14, 11, 14, "computercraft:computer_normal", {"facing": "north"})
    c.set(15, 11, 14, "ae2:drive", {"facing": "north"})
    c.set(9, 11, 9, "create:millstone")
    c.set(15, 11, 9, "rocketnautics:sputnik")
    _chest(c, 11, 11, 9, "south", "p17_asteroid_common")
    _chest(c, 13, 11, 9, "south", "p17_asteroid_vault")
    return c


def build_deep_space_observatory() -> StructureCanvas:
    """Deep-space science station with hologram command dome, research lab, and observation deck."""
    c = StructureCanvas(27, 16, 27)
    # Octagonal/box core
    _hollow(c, 7, 4, 7, 19, 10, 19, DESH, floor=FLOOR, roof=HULL)
    _box(c, 9, 11, 9, 17, 14, 17, GLASS)
    _box(c, 9, 14, 9, 17, 14, 17, STEEL)
    _box(c, 11, 14, 11, 15, 14, 15, GLASS)
    c.set(13, 9, 13, LIGHT)
    # Four symmetric solar wings
    _solar_wing(c, 1, 7, 11, 6, 15)
    _solar_wing(c, 20, 7, 11, 25, 15)
    _solar_wing(c, 11, 7, 1, 15, 6)
    _solar_wing(c, 11, 7, 20, 15, 25)
    # Interior labs & command deck
    c.set(13, 5, 13, "rocketnautics:hologram_block")
    c.set(9, 5, 9, "rocketnautics:sputnik")
    c.set(10, 5, 9, "computercraft:computer_advanced", {"facing": "south"})
    c.set(11, 5, 9, "computercraft:monitor_advanced", {"facing": "south"})
    c.set(16, 5, 9, "ae2:drive", {"facing": "south"})
    c.set(17, 5, 9, "ae2:crafting_unit", {"formed": "false"})
    c.set(9, 5, 17, "ad_astra:oxygen_distributor", {"facing": "north"})
    c.set(11, 5, 17, "ad_astra:solar_panel")
    c.set(15, 5, 17, "cosmowarp:crystal_driver", {"facing": "north"})
    c.set(17, 5, 17, "rocketnautics:magnetic_stabilizer", {"powered": "false"})
    c.set(13, 5, 17, "refurbished_furniture:oak_chair", {"facing": "north"})
    _chest(c, 8, 5, 13, "east", "p17_observatory_tech")
    _chest(c, 18, 5, 13, "west", "p17_observatory_vault")
    return c


def build_lunar_emergency_bunker() -> StructureCanvas:
    """Pressurized lunar surface refuge built from lunar regolith bricks, titanium casing, and airlock."""
    c = StructureCanvas(23, 12, 19)
    # Foundation pad
    _box(c, 1, 0, 1, 21, 1, 17, "rocketnautics:lunar_regolith_brick")
    _hollow(c, 3, 1, 3, 19, 7, 15, TI_CASE, floor=FLOOR, roof=STEEL)
    # Airlock vestibule on south side
    _hollow(c, 9, 1, 15, 13, 5, 18, STEEL, floor=FLOOR, roof=HULL)
    _box(c, 11, 2, 18, 11, 3, 18, AIR)
    _box(c, 11, 2, 15, 11, 3, 15, AIR)
    # Windows & roof lights
    _box(c, 6, 4, 3, 16, 5, 3, GLASS)
    c.set(7, 6, 9, LIGHT)
    c.set(15, 6, 9, LIGHT)
    # Exterior solar rack & antenna
    _solar_wing(c, 4, 8, 5, 10, 9)
    _antenna(c, 17, 8, 13, 2)
    c.set(14, 8, 8, "ad_astra:solar_panel")
    # Interior survival & salvage gear
    c.set(5, 2, 5, "ad_astra:oxygen_loader", {"facing": "south"})
    c.set(6, 2, 5, "ad_astra:oxygen_distributor", {"facing": "south"})
    c.set(8, 2, 5, "ad_astra_giselle_addon:fuel_loader")
    c.set(10, 2, 5, "ad_astra:energizer", {"facing": "south"})
    c.set(16, 2, 5, "computercraft:computer_normal", {"facing": "south"})
    c.set(17, 2, 5, "rocketnautics:sputnik")
    c.set(5, 2, 13, "refurbished_furniture:light_gray_sofa", {"facing": "north"})
    c.set(17, 2, 13, "ad_astranautics:steel_engine", {"facing": "north"})
    c.set(15, 2, 13, "rocketnautics:booster_thruster", {"facing": "up", "powered": "false"})
    _chest(c, 11, 2, 13, "north", "p17_lunar_bunker_common")
    _chest(c, 13, 2, 13, "north", "p17_lunar_bunker_vault")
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
        "spacing": 24,
        "separation": 10,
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
        "spacing": 32,
        "separation": 14,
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
        "spacing": 30,
        "separation": 12,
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
        "spacing": 28,
        "separation": 12,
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
        "spacing": 34,
        "separation": 14,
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
        "spacing": 26,
        "separation": 11,
        "salt": 170106,
        "loot_table": "ascension:chests/p17_lunar_bunker_common",
        "additional_loot_tables": ["ascension:chests/p17_lunar_bunker_vault"],
        "elements": [("lunar_emergency_bunker", 1, build_lunar_emergency_bunker)],
    },
]
