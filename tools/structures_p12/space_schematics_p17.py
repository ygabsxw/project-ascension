"""Phase 17 modular space Create schematics (12 blueprints -> 48 total)."""
from __future__ import annotations

from nbt_lib import StructureCanvas

STEEL = "ad_astra:steel_plating"
IRON = "ad_astra:iron_plating"
HULL = IRON
DESH = "ad_astra:desh_plating"
RIB = "ad_astra:iron_pillar"
S_RIB = "ad_astra:steel_pillar"
TI_CASE = "rocketnautics:titanium_casing"
TI_BLK = "rocketnautics:titanium_block"
FLOOR = "ad_astra:steel_factory_block"
GLASS = "ae2:quartz_glass"
LIGHT = "simplylight:illuminant_block_on"
STRIPE = "minecraft:orange_concrete"
BLUE = "minecraft:blue_stained_glass"
AIR = "minecraft:air"


def _fill(c: StructureCanvas, x1: int, y1: int, z1: int, x2: int, y2: int, z2: int, b: str, props: dict | None = None):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for y in range(min(y1, y2), max(y1, y2) + 1):
            for z in range(min(z1, z2), max(z1, z2) + 1):
                c.set(x, y, z, b, props)


def _hollow(c: StructureCanvas, x1: int, y1: int, z1: int, x2: int, y2: int, z2: int, wall: str, floor: str = FLOOR):
    _fill(c, x1, y1, z1, x2, y2, z2, wall)
    _fill(c, x1 + 1, y1 + 1, z1 + 1, x2 - 1, y2 - 1, z2 - 1, AIR)
    _fill(c, x1 + 1, y1, z1 + 1, x2 - 1, y1, z2 - 1, floor)


def _rocket_starter() -> StructureCanvas:
    c = StructureCanvas(9, 17, 9)
    # Four landing legs + fins
    for dx, dz in ((1, 4), (7, 4), (4, 1), (4, 7)):
        _fill(c, dx, 0, dz, dx, 4, dz, S_RIB)
        _fill(c, dx, 3, dz, 4 + 2 * ((dx > 4) - (dx < 4)), 3, 4 + 2 * ((dz > 4) - (dz < 4)), S_RIB)
    # Core fuselage
    _fill(c, 3, 2, 3, 5, 11, 5, TI_CASE)
    _fill(c, 4, 3, 4, 4, 10, 4, AIR)
    _fill(c, 3, 12, 3, 5, 13, 5, GLASS)
    c.set(4, 14, 4, DESH)
    c.set(4, 15, 4, STRIPE)
    c.set(4, 16, 4, "minecraft:end_rod", {"facing": "up"})
    c.set(4, 1, 4, "rocketnautics:rocket_thruster", {"facing": "down"})
    c.set(4, 0, 4, "rocketnautics:engine_nozzle", {"facing": "down", "nozzle_type": "1"})
    # Tanque -> bomba -> motor. A bomba recebe rotação pela engrenagem ao lado; o RPM regula o empuxo.
    for y, bottom, top in ((3, "true", "false"), (4, "false", "false"), (5, "false", "true")):
        c.set(4, y, 4, "create:fluid_tank", {"bottom": bottom, "top": top, "shape": "plain"})
    c.set(4, 2, 4, "create:mechanical_pump", {"facing": "down"})
    c.set(5, 2, 4, "create:cogwheel", {"axis": "y"})
    c.set(4, 9, 4, "rocketnautics:sputnik")
    return c


def _rocket_explorer() -> StructureCanvas:
    c = StructureCanvas(11, 21, 11)
    for dx, dz in ((1, 5), (9, 5), (5, 1), (5, 9)):
        _fill(c, dx, 0, dz, dx, 6, dz, S_RIB)
        # Perna e booster presos ao casco por duas travessas.
        for y in (3, 6):
            _fill(c, dx, y, dz, 5 + 2 * ((dx > 5) - (dx < 5)), y, 5 + 2 * ((dz > 5) - (dz < 5)), S_RIB)
        c.set(dx, 1, dz, "rocketnautics:booster_thruster", {"facing": "down", "powered": "false"})
    _fill(c, 4, 2, 4, 6, 15, 6, TI_CASE)
    _fill(c, 5, 3, 5, 5, 14, 5, AIR)
    _fill(c, 4, 16, 4, 6, 17, 6, GLASS)
    c.set(5, 18, 5, TI_BLK)
    c.set(5, 19, 5, STRIPE)
    c.set(5, 20, 5, "minecraft:end_rod", {"facing": "up"})
    c.set(5, 1, 5, "ad_astranautics:steel_engine", {"facing": "down"})
    for y, bottom, top in ((3, "true", "false"), (4, "false", "false"), (5, "false", "false"), (6, "false", "true")):
        c.set(5, y, 5, "create:fluid_tank", {"bottom": bottom, "top": top, "shape": "plain"})
    c.set(5, 2, 5, "create:mechanical_pump", {"facing": "down"})
    c.set(6, 2, 5, "create:cogwheel", {"axis": "y"})
    c.set(5, 10, 5, "rocketnautics:magnetic_stabilizer", {"powered": "false"})
    c.set(5, 13, 5, "rocketnautics:sputnik")
    c.set(3, 11, 5, "rocketnautics:rcs_thruster", {"facing": "west"})
    c.set(7, 11, 5, "rocketnautics:rcs_thruster", {"facing": "east"})
    return c


def _cargo_ship() -> StructureCanvas:
    c = StructureCanvas(15, 9, 25)
    _hollow(c, 3, 2, 4, 11, 6, 20, STEEL)
    _fill(c, 5, 6, 5, 9, 6, 8, GLASS)
    c.set(7, 5, 12, LIGHT)
    # Cargo bay chests/barrels
    for z in (11, 13, 15, 17):
        c.set(4, 3, z, "minecraft:barrel", {"facing": "east"})
        c.set(10, 3, z, "minecraft:barrel", {"facing": "west"})
    # Twin outrigger engines
    for x in (1, 13):
        _fill(c, x, 3, 16, x, 5, 22, TI_BLK)
        c.set(x, 4, 23, "rocketnautics:rocket_thruster", {"facing": "south"})
        _fill(c, min(x, 3) if x < 7 else 11, 4, 18, max(x, 3) if x < 7 else 13, 4, 18, S_RIB)
    c.set(7, 3, 6, "computercraft:computer_advanced", {"facing": "north"})
    c.set(7, 3, 19, "rocketnautics:magnetic_stabilizer", {"powered": "false"})
    return c


def _mining_vessel() -> StructureCanvas:
    c = StructureCanvas(13, 9, 17)
    _hollow(c, 3, 2, 4, 9, 6, 13, TI_CASE)
    _fill(c, 4, 4, 4, 8, 5, 4, GLASS)
    # Front drill boom
    _fill(c, 5, 3, 1, 7, 3, 3, S_RIB)
    for x in (5, 6, 7):
        c.set(x, 3, 0, "create:mechanical_drill", {"facing": "north"})
    # Side RCS + rear engine
    c.set(2, 4, 8, "rocketnautics:rcs_thruster", {"facing": "west"})
    c.set(10, 4, 8, "rocketnautics:rcs_thruster", {"facing": "east"})
    c.set(6, 3, 14, "ad_astranautics:steel_engine", {"facing": "south"})
    c.set(4, 3, 11, "minecraft:barrel", {"facing": "east"})
    c.set(8, 3, 11, "minecraft:barrel", {"facing": "west"})
    c.set(6, 5, 9, LIGHT)
    return c


def _passenger_shuttle() -> StructureCanvas:
    c = StructureCanvas(11, 7, 17)
    _hollow(c, 2, 1, 2, 8, 5, 14, HULL)
    _fill(c, 3, 3, 2, 7, 4, 2, GLASS)
    _fill(c, 2, 3, 5, 2, 3, 11, GLASS)
    _fill(c, 8, 3, 5, 8, 3, 11, GLASS)
    c.set(5, 4, 8, LIGHT)
    for z in (6, 8, 10):
        c.set(3, 2, z, "refurbished_furniture:oak_chair", {"facing": "north"})
        c.set(7, 2, z, "refurbished_furniture:oak_chair", {"facing": "north"})
    c.set(4, 2, 15, "rocketnautics:rocket_thruster", {"facing": "south"})
    c.set(6, 2, 15, "rocketnautics:rocket_thruster", {"facing": "south"})
    c.set(5, 2, 4, "computercraft:computer_normal", {"facing": "north"})
    return c


def _probe_sputnik() -> StructureCanvas:
    c = StructureCanvas(7, 7, 7)
    c.set(3, 3, 3, "rocketnautics:sputnik")
    c.set(3, 2, 3, "rocketnautics:rcs_thruster", {"facing": "down"})
    c.set(3, 4, 3, "ad_astra:solar_panel")
    for dx, dz in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        c.set(3 + dx, 3, 3 + dz, TI_CASE)
        c.set(3 + dx * 2, 3, 3 + dz * 2, BLUE)
    c.set(3, 5, 3, "minecraft:end_rod", {"facing": "up"})
    return c


def _comm_satellite() -> StructureCanvas:
    c = StructureCanvas(15, 7, 7)
    _hollow(c, 5, 2, 1, 9, 5, 5, TI_CASE)
    _fill(c, 1, 3, 2, 4, 3, 4, BLUE)
    _fill(c, 10, 3, 2, 13, 3, 4, BLUE)
    c.set(7, 3, 3, "rocketnautics:sputnik")
    c.set(6, 3, 3, "computercraft:computer_advanced", {"facing": "east"})
    c.set(8, 3, 3, "computercraft:wireless_modem_advanced", {"facing": "west"})
    c.set(7, 6, 3, "minecraft:end_rod", {"facing": "up"})
    return c


def _module_habitat() -> StructureCanvas:
    c = StructureCanvas(13, 7, 13)
    _hollow(c, 1, 1, 1, 11, 5, 11, HULL)
    _fill(c, 4, 3, 1, 8, 4, 1, GLASS)
    _fill(c, 4, 3, 11, 8, 4, 11, GLASS)
    c.set(6, 4, 6, LIGHT)
    c.set(3, 2, 3, "ad_astra:oxygen_distributor", {"facing": "south"})
    c.set(9, 2, 3, "refurbished_furniture:light_gray_sofa", {"facing": "south"})
    c.set(3, 2, 9, "minecraft:barrel", {"facing": "east"})
    c.set(9, 2, 9, "minecraft:barrel", {"facing": "west"})
    # Airlock stubs
    _fill(c, 5, 2, 0, 7, 4, 1, AIR)
    _fill(c, 5, 2, 11, 7, 4, 12, AIR)
    return c


def _module_research() -> StructureCanvas:
    c = StructureCanvas(13, 7, 13)
    _hollow(c, 1, 1, 1, 11, 5, 11, DESH)
    _fill(c, 3, 3, 1, 9, 4, 1, GLASS)
    c.set(6, 4, 6, LIGHT)
    c.set(6, 2, 6, "rocketnautics:hologram_block")
    c.set(3, 2, 3, "computercraft:computer_advanced", {"facing": "east"})
    c.set(9, 2, 3, "ae2:drive", {"facing": "west"})
    c.set(3, 2, 9, "ae2:crafting_unit", {"formed": "false"})
    c.set(9, 2, 9, "rocketnautics:sputnik")
    return c


def _module_power() -> StructureCanvas:
    c = StructureCanvas(21, 5, 9)
    _hollow(c, 8, 1, 2, 12, 4, 6, STEEL)
    _fill(c, 0, 2, 2, 7, 2, 6, BLUE)
    _fill(c, 13, 2, 2, 20, 2, 6, BLUE)
    c.set(9, 2, 4, "ad_astra:solar_panel")
    c.set(11, 2, 4, "ad_astra:energizer", {"facing": "west"})
    c.set(10, 3, 4, LIGHT)
    return c


def _module_docking() -> StructureCanvas:
    c = StructureCanvas(9, 7, 9)
    _hollow(c, 2, 1, 2, 6, 5, 6, STEEL)
    for x in (2, 6):
        _fill(c, x, 2, 3, x, 4, 5, AIR)
    for z in (2, 6):
        _fill(c, 3, 2, z, 5, 4, z, AIR)
    _fill(c, 3, 1, 3, 5, 1, 5, STRIPE)
    c.set(4, 4, 4, LIGHT)
    c.set(4, 6, 4, "rocketnautics:hose_anchor", {"facing": "up"})
    return c


def _orbital_station() -> StructureCanvas:
    c = StructureCanvas(27, 9, 19)
    # Central hub + east/west wings + solar arrays
    _hollow(c, 10, 2, 6, 16, 7, 12, STEEL)
    _hollow(c, 3, 3, 7, 10, 6, 11, HULL)
    _hollow(c, 16, 3, 7, 23, 6, 11, DESH)
    _fill(c, 12, 4, 6, 14, 5, 6, GLASS)
    _fill(c, 12, 4, 12, 14, 5, 12, GLASS)
    _fill(c, 10, 4, 8, 10, 5, 10, AIR)
    _fill(c, 16, 4, 8, 16, 5, 10, AIR)
    _fill(c, 11, 4, 1, 15, 4, 5, BLUE)
    _fill(c, 11, 4, 13, 15, 4, 17, BLUE)
    c.set(13, 6, 9, LIGHT)
    c.set(13, 3, 9, "rocketnautics:hologram_block")
    c.set(5, 4, 9, "ad_astra:oxygen_distributor", {"facing": "east"})
    c.set(6, 4, 9, "ad_astra:oxygen_loader", {"facing": "east"})
    c.set(19, 4, 9, "rocketnautics:sputnik")
    c.set(20, 4, 9, "computercraft:computer_advanced", {"facing": "west"})
    c.set(21, 4, 9, "ae2:drive", {"facing": "west"})
    c.set(13, 3, 11, "rocketnautics:magnetic_stabilizer", {"powered": "false"})
    return c


P17_SPACE_SCHEMATICS = [
    ("ascension_space_starter_rocket", "Foguete Inicial (Cosmonautics)", "Foguete compacto de primeiro lançamento com tanque, bocal e Sputnik.", "space_vehicle", _rocket_starter),
    ("ascension_space_explorer_rocket", "Foguete Explorador", "Foguete com boosters laterais, Steel Engine e estabilizador magnético.", "space_vehicle", _rocket_explorer),
    ("ascension_space_cargo_ship", "Nave Cargueira Orbital", "Cargueiro leve com baús/barris, propulsores duplos e computador avançado.", "space_vehicle", _cargo_ship),
    ("ascension_space_mining_vessel", "Nave Mineradora de Asteroides", "Veículo de mineração com trio de brocas Create e RCS lateral.", "space_vehicle", _mining_vessel),
    ("ascension_space_passenger_shuttle", "Ônibus Espacial de Passageiros", "Shuttle pressurizado com 6 assentos e propulsores traseiros.", "space_vehicle", _passenger_shuttle),
    ("ascension_space_probe_sputnik", "Sonda Sputnik Compacta", "Sonda leve não tripulada programável em Lua via CC:Tweaked.", "space_satellite", _probe_sputnik),
    ("ascension_space_comm_satellite", "Satélite de Comunicação", "Relé orbital com modem avançado sem fio e asas solares.", "space_satellite", _comm_satellite),
    ("ascension_space_module_habitat", "Módulo Orbital: Habitat", "Módulo habitacional modular com distribuidor de O2 e sala de descanso.", "space_module", _module_habitat),
    ("ascension_space_module_research", "Módulo Orbital: Pesquisa", "Módulo científico com mesa holográfica, AE2 drive e Sputnik.", "space_module", _module_research),
    ("ascension_space_module_power", "Módulo Orbital: Energia Solar", "Viga com asas fotovoltaicas, painel solar Ad Astra e energizador.", "space_module", _module_power),
    ("ascension_space_module_docking", "Módulo Orbital: Acoplamento", "Nó de acoplamento de 4 vias com âncora de mangueira.", "space_module", _module_docking),
    ("ascension_space_orbital_station", "Estação Orbital Inicial", "Estação completa com hub central, alas de suporte à vida e pesquisa.", "space_station", _orbital_station),
]
