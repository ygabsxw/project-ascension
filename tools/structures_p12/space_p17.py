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


def build_orbital_fuel_refinery() -> StructureCanvas:
    """Pressurized propellant processing platform with external cryo/fuel tanks and piping."""
    c = StructureCanvas(29, 15, 21)
    # Main processing module
    _hollow(c, 7, 4, 6, 21, 10, 14, HULL, floor=FLOOR, roof=STEEL)
    _box(c, 10, 6, 6, 18, 8, 6, GLASS)
    _box(c, 10, 6, 14, 18, 8, 14, GLASS)
    c.set(11, 9, 10, LIGHT)
    c.set(17, 9, 10, LIGHT)
    # External propellant tanks
    for tx in (3, 25):
        _box(c, tx - 1, 4, 7, tx + 1, 11, 13, TI_BLK)
        _box(c, tx - 1, 7, 7, tx + 1, 8, 13, STRIPE)
        _box(c, min(tx, 7) if tx < 10 else 21, 6, 10, max(tx, 7) if tx < 10 else 25, 6, 10, "ad_astra:desh_fluid_pipe")
    # Solar arrays
    _solar_wing(c, 9, 11, 1, 19, 4)
    _solar_wing(c, 9, 11, 16, 19, 19)
    # Hose anchors & dock collar
    c.set(7, 6, 8, "rocketnautics:hose_anchor", {"facing": "west"})
    c.set(21, 6, 8, "rocketnautics:hose_anchor", {"facing": "east"})
    _dock_ring(c, 14, 7, 14, axis="z")
    # Interior machinery (safe, empty, de-energized)
    c.set(9, 5, 8, "ad_astra:fuel_refinery", {"facing": "south"})
    c.set(11, 5, 8, "ad_astra_giselle_addon:fuel_loader")
    c.set(13, 5, 8, "ad_astra:cryo_freezer", {"facing": "south"})
    c.set(15, 5, 8, "ad_astra:oxygen_loader", {"facing": "south"})
    c.set(17, 5, 8, "ad_astra:oxygen_distributor", {"facing": "south"})
    c.set(19, 5, 8, "mekanism:electrolytic_separator", {"facing": "south"})
    c.set(9, 5, 12, "rocketnautics:engine_pipes", {"facing": "north", "pipe_type": "0"})
    c.set(11, 5, 12, "rocketnautics:engine_nozzle", {"facing": "north", "nozzle_type": "1"})
    c.set(19, 5, 12, "rocketnautics:magnetic_stabilizer", {"powered": "false"})
    _chest(c, 15, 5, 12, "north", "p17_refinery_tech")
    _chest(c, 17, 5, 12, "north", "p17_refinery_vault")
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
