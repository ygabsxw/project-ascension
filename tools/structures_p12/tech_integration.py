#!/usr/bin/env python3
"""Phase 16 — Selective real-mod architectural & recoverable equipment integration.

Enhances all 43 natural structures (32 Phase 12 + 11 legacy expanded) deterministically
without altering exterior silhouettes, roofs, stairs, doors, Jigsaw sockets, or chest access.

Every placed block is:
- Verified against dist/p12/blockstates.json (real ID + valid properties).
- Single-block (no half-doors or broken multiblocks).
- De-energized / empty (zero pre-loaded Items/Energy/Fluid/Fuel NBT).
- Free of creative blocks, endgame exploit namespaces, active reactor controllers, and Era VI+ gated items.
"""
from __future__ import annotations

import hashlib
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

import block_states

H4 = ("north", "east", "south", "west")
VEC = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}
OPP = {"north": "south", "south": "north", "east": "west", "west": "east"}

# Namespaces tracked as recoverable mod equipment in manifest.json
RECOVERABLE_NS = {
    "mekanism", "mekanismgenerators", "modern_industrialization", "oritech",
    "industrialforegoing", "immersiveengineering", "pneumaticcraft", "enderio",
    "ae2", "refinedstorage", "computercraft", "advancedperipherals",
    "jurassicreborn", "ad_astra", "ad_astra_giselle_addon", "adastraplanets",
    "create_submarine", "create_high_seas", "aeronautics", "offroad", "simulated",
    "create_flight_control", "createpropulsion", "railways", "bigreactors",
    "ars_nouveau", "botania", "occultism", "forbidden_arcanus", "naturesaura",
    "productivebees", "farmersdelight", "farm_and_charm", "bakery", "vinery", "brewery",
    "meadow", "lightmanscurrency", "bellsandwhistles", "hybrid_aquatic", "simplylight",
    "tfmg", "createdieselgenerators",
}

# Curated, verified 1x1 recoverable equipment kits per structure role.
# (All IDs verified against dist/p12/blockstates.json; zero active reactor controllers / creative / Era VI+ gates.)
KITS: dict[str, list[str]] = {
    "genesis_lab": [
        "jurassicreborn:fossil_cleaner",
        "jurassicreborn:cleaning_station",
        "jurassicreborn:dna_extractor",
        "jurassicreborn:dna_sequencer",
        "jurassicreborn:dna_synthesizer",
        "jurassicreborn:dna_processor",
        "jurassicreborn:dna_digitizer",
        "jurassicreborn:dna_storage",
        "jurassicreborn:dna_assembler",
        "jurassicreborn:embryonic_machine",
        "jurassicreborn:embryo_calcification_machine",
        "jurassicreborn:display_block",
    ],
    "genesis_paddock": [
        "jurassicreborn:feeder",
        "jurassicreborn:display_block",
        "jurassicreborn:cleaning_station",
        "jurassicreborn:corrugated_steel",
        "jurassicreborn:dna_storage",
        "farmersdelight:carrot_crate",
    ],
    "industrial_heavy": [
        "mekanism:enrichment_chamber",
        "mekanism:crusher",
        "mekanism:metallurgic_infuser",
        "mekanism:energized_smelter",
        "mekanism:basic_energy_cube",
        "mekanism:basic_fluid_tank",
        "mekanism:steel_casing",
        "modern_industrialization:steel_macerator",
        "modern_industrialization:steel_compressor",
        "modern_industrialization:steel_tank",
        "modern_industrialization:lv_steam_turbine",
        "oritech:pulverizer_block",
        "oritech:centrifuge_block",
        "oritech:basic_generator_block",
        "immersiveengineering:heavy_engineering",
        "immersiveengineering:light_engineering",
        "immersiveengineering:coil_lv",
        "immersiveengineering:capacitor_lv",
        "pneumaticcraft:air_compressor",
        "pneumaticcraft:pressure_chamber_wall",
        "pneumaticcraft:small_tank",
        "enderio:alloy_smelter",
        "enderio:sag_mill",
        "enderio:stirling_generator",
        "industrialforegoing:machine_frame_pity",
        "industrialforegoing:dissolution_chamber",
    ],
    "nuclear_incomplete": [
        "mekanismgenerators:fission_reactor_casing",
        "mekanismgenerators:reactor_glass",
        "mekanismgenerators:fission_fuel_assembly",
        "mekanismgenerators:control_rod_assembly",
        "mekanismgenerators:turbine_casing",
        "mekanismgenerators:turbine_rotor",
        "mekanismgenerators:turbine_vent",
        "mekanism:dynamic_tank",
        "mekanism:structural_glass",
        "mekanism:basic_energy_cube",
        "mekanism:basic_fluid_tank",
        "bigreactors:basic_reactorcasing",
        "bigreactors:basic_reactorfuelrod",
        "bigreactors:reinforced_turbinecasing",
        "bigreactors:reinforced_turbinerotorbearing",
        "immersiveengineering:capacitor_mv",
        "immersiveengineering:coil_mv",
    ],
    # Fase 18: campo de petróleo com TFMG e Diesel Generators (só máquinas de um bloco, vazias).
    "petroleum_field": [
        "tfmg:surface_scanner",
        "tfmg:steel_distillation_controller",
        "tfmg:steel_distillation_output",
        "tfmg:pumpjack_base",
        "tfmg:pumpjack_crank",
        "tfmg:machine_input",
        "tfmg:casting_basin",
        "tfmg:heavy_machinery_casing",
        "createdieselgenerators:diesel_engine",
        "createdieselgenerators:pumpjack_crank",
        "createdieselgenerators:pumpjack_bearing",
        "createdieselgenerators:oil_barrel",
        "createdieselgenerators:bulk_fermenter",
    ],
    "oil_refinery": [
        "pneumaticcraft:refinery",
        "pneumaticcraft:refinery_output",
        "pneumaticcraft:thermopneumatic_processing_plant",
        "pneumaticcraft:air_compressor",
        "pneumaticcraft:small_tank",
        "pneumaticcraft:pressure_chamber_wall",
        "industrialforegoing:fluid_extractor",
        "industrialforegoing:latex_processing_unit",
        "immersiveengineering:radiator",
        "immersiveengineering:metal_barrel",
        "immersiveengineering:heavy_engineering",
        "modern_industrialization:bronze_boiler",
        "modern_industrialization:steel_tank",
        "mekanism:basic_fluid_tank",
        "oritech:fuel_generator_block",
        "enderio:pressurized_fluid_tank",
    ],
    "factory_auto": [
        "create:mechanical_press",
        "create:mechanical_mixer",
        "create:millstone",
        "create:encased_fan",
        "create:gearbox",
        "create:depot",
        "create:chute",
        "create:basin",
        "oritech:assembler_block",
        "oritech:fragment_forge_block",
        "oritech:foundry_block",
        "modern_industrialization:bronze_compressor",
        "modern_industrialization:bronze_macerator",
        "modern_industrialization:bronze_furnace",
        "immersiveengineering:light_engineering",
        "immersiveengineering:rs_engineering",
        "enderio:wired_charger",
        "enderio:void_chassis",
        "industrialforegoing:machine_frame_simple",
        "mekanism:precision_sawmill",
    ],
    "mining_tech": [
        "create:millstone",
        "create:depot",
        "create:chute",
        "mekanism:crusher",
        "mekanism:enrichment_chamber",
        "mekanism:basic_energy_cube",
        "modern_industrialization:bronze_macerator",
        "modern_industrialization:bronze_boiler",
        "oritech:pulverizer_block",
        "oritech:fragment_forge_block",
        "immersiveengineering:light_engineering",
        "immersiveengineering:metal_barrel",
        "pneumaticcraft:air_compressor",
        "enderio:sag_mill",
    ],
    "hydro_power": [
        "create:fluid_tank",
        "create:mechanical_pump",
        "create:gearbox",
        "create:flywheel",
        "immersiveengineering:dynamo",
        "immersiveengineering:coil_lv",
        "immersiveengineering:capacitor_lv",
        "immersiveengineering:radiator",
        "mekanism:basic_energy_cube",
        "mekanism:basic_fluid_tank",
        "mekanismgenerators:heat_generator",
        "modern_industrialization:lv_steam_turbine",
        "bigreactors:reinforced_turbinecasing",
        "enderio:stirling_generator",
    ],
    "rail_tech": [
        "create:track_station",
        "create:track_signal",
        "create:track_observer",
        "create:display_board",
        "create:mechanical_press",
        "railways:semaphore",
        "railways:track_coupler",
        "railways:track_switch_andesite",
        "railways:smokestack_diesel",
        "railways:buffer",
        "bellsandwhistles:headlight",
        "bellsandwhistles:andesite_pilot",
        "bellsandwhistles:brass_pilot",
        "interiors:blue_chair",
        "computercraft:monitor_normal",
    ],
    "aero_tech": [
        "aeronautics:andesite_propeller",
        "aeronautics:gyroscopic_propeller_bearing",
        "aeronautics:adjustable_burner",
        "aeronautics:white_envelope",
        "offroad:wheel_mount",
        "simulated:altitude_sensor",
        "simulated:gimbal_sensor",
        "simulated:docking_connector",
        "create_flight_control:attitude_display",
        "create_flight_control:altitude_hold",
        "create_flight_control:attitude_hold",
        "create_flight_control:brass_accumulator",
        "createpropulsion:copycat_wing",
        "createpropulsion:cable_hub",
        "createpropulsion:hydropump",
        "computercraft:computer_normal",
    ],
    "ocean_tech": [
        "create_submarine:oxygene_diffuser",
        "create_submarine:ballast_tank",
        "create_submarine:ballast_vent",
        "create_submarine:pump_controller",
        "create_submarine:sonar",
        "create_submarine:submarine_propeller",
        "create_high_seas:anchor",
        "create_high_seas:buoy",
        "create_high_seas:rudder",
        "create_high_seas:white_sail",
        "hybrid_aquatic:buoy",
        "hybrid_aquatic:bell_buoy",
        "hybrid_aquatic:hybrid_crate",
        "mekanism:basic_fluid_tank",
        "create:mechanical_pump",
        "pneumaticcraft:small_tank",
    ],
    "space_tech": [
        "ad_astra:oxygen_loader",
        "ad_astra:oxygen_distributor",
        "ad_astra:fuel_refinery",
        "ad_astra:solar_panel",
        "ad_astra:coal_generator",
        "ad_astra:compressor",
        "ad_astra:water_pump",
        "ad_astra:energizer",
        "ad_astra:cryo_freezer",
        "ad_astra:launch_pad",
        "ad_astra_giselle_addon:fuel_loader",
        "ad_astra_giselle_addon:rocket_sensor",
        "adastraplanets:access_reader",
        "computercraft:monitor_normal",
        "mekanism:basic_chemical_tank",
    ],
    "datacenter_tech": [
        "ae2:drive",
        "ae2:energy_acceptor",
        "ae2:charger",
        "ae2:inscriber",
        "ae2:crafting_unit",
        "ae2:crafting_monitor",
        "ae2:molecular_assembler",
        "ae2:interface",
        "ae2:pattern_provider",
        "ae2:fluix_block",
        "refinedstorage:disk_drive",
        "refinedstorage:grid",
        "refinedstorage:crafting_grid",
        "refinedstorage:machine_casing",
        "computercraft:computer_normal",
        "computercraft:computer_advanced",
        "computercraft:monitor_normal",
        "computercraft:monitor_advanced",
        "computercraft:disk_drive",
        "computercraft:printer",
        "computercraft:wired_modem_full",
        "advancedperipherals:me_bridge",
        "advancedperipherals:rs_bridge",
        "advancedperipherals:energy_detector",
        "advancedperipherals:environment_detector",
    ],
    "magic_sanctum": [
        "ars_nouveau:enchanting_apparatus",
        "ars_nouveau:arcane_pedestal",
        "ars_nouveau:source_jar",
        "ars_nouveau:imbuement_chamber",
        "ars_nouveau:scribes_table",
        "botania:mana_pool",
        "botania:mana_spreader",
        "botania:runic_altar",
        "botania:apothecary_default",
        "occultism:golden_sacrificial_bowl",
        "occultism:sacrificial_bowl",
        "forbidden_arcanus:hephaestus_forge_tier_1",
        "forbidden_arcanus:darkstone_pedestal",
        "naturesaura:nature_altar",
        "naturesaura:offering_table",
    ],
    "farm_culinary": [
        "farmersdelight:stove",
        "farmersdelight:cooking_pot",
        "farmersdelight:cutting_board",
        "farmersdelight:oak_cabinet",
        "farmersdelight:carrot_crate",
        "farmersdelight:potato_crate",
        "farmersdelight:tomato_crate",
        "farm_and_charm:feeding_trough",
        "farm_and_charm:roaster",
        "bakery:baker_station",
        "bakery:bread_crate",
        "bakery:cake_display",
        "vinery:oak_wine_rack_big",
        "brewery:copper_brewingstation",
        "brewery:bar_counter",
        "productivebees:advanced_oak_beehive",
        "productivebees:centrifuge",
        "productivebees:powered_centrifuge",
        "productivebees:honey_generator",
        "productivebees:bottler",
    ],
    "urban_commercial": [
        "lightmanscurrency:cash_register",
        "lightmanscurrency:display_case",
        "computercraft:computer_normal",
        "computercraft:printer",
        "farmersdelight:stove",
        "farmersdelight:cooking_pot",
        "bakery:cake_display",
        "bakery:bread_crate",
        "interiors:blue_chair",
        "interiors:gray_chair",
        "simplylight:wall_lamp",
        "mekanism:basic_energy_cube",
        "industrialforegoing:machine_frame_pity",
    ],
    "urban_hospital": [
        "jurassicreborn:cleaning_station",
        "computercraft:computer_normal",
        "computercraft:monitor_normal",
        "advancedperipherals:environment_detector",
        "enderio:wired_charger",
        "mekanism:basic_fluid_tank",
        "mekanism:basic_energy_cube",
        "pneumaticcraft:charging_station",
        "industrialforegoing:dissolution_chamber",
        "lightmanscurrency:cash_register",
        "farmersdelight:cooking_pot",
        "simplylight:wall_lamp",
    ],
    "research_mixed": [
        "mekanism:enrichment_chamber",
        "mekanism:energized_smelter",
        "enderio:alloy_smelter",
        "ae2:charger",
        "ae2:drive",
        "computercraft:computer_normal",
        "computercraft:monitor_normal",
        "advancedperipherals:environment_detector",
        "jurassicreborn:fossil_cleaner",
        "ars_nouveau:source_jar",
        "ars_nouveau:scribes_table",
        "botania:mana_pool",
        "productivebees:centrifuge",
        "farmersdelight:cooking_pot",
    ],
}

# Mapping of every single one of the 43 natural structure IDs -> ordered kit names
STRUCTURE_KITS: dict[str, list[str]] = {
    # Legacy 11 expanded
    "field_lab": ["research_mixed", "farm_culinary", "magic_sanctum"],
    "industrial_bunker": ["industrial_heavy", "datacenter_tech"],
    "aeronautics_hangar": ["aero_tech", "factory_auto"],
    "rail_depot": ["rail_tech", "factory_auto"],
    "abyssal_research_station": ["ocean_tech", "research_mixed"],
    "abandoned_port": ["ocean_tech", "urban_commercial"],
    "ocean_platform": ["petroleum_field", "oil_refinery", "ocean_tech"],
    "genesis_digsite_lab": ["genesis_lab", "mining_tech"],
    "genesis_research_paddock": ["genesis_paddock", "genesis_lab"],
    "lunar_crashed_probe": ["space_tech", "datacenter_tech"],
    "mars_colony_outpost": ["space_tech", "farm_culinary"],
    # Urbano (7)
    "abandoned_modern_city": ["urban_commercial", "datacenter_tech", "farm_culinary"],
    "residential_suburb": ["farm_culinary", "urban_commercial"],
    "abandoned_hospital": ["urban_hospital", "datacenter_tech"],
    "shopping_arcade": ["urban_commercial", "farm_culinary"],
    "metro_station_ruin": ["rail_tech", "urban_commercial"],
    "medieval_hamlet": ["farm_culinary", "magic_sanctum"],
    "industrial_village": ["factory_auto", "farm_culinary"],
    # Industrial (6)
    "abandoned_nuclear_plant": ["nuclear_incomplete", "industrial_heavy"],
    "oil_refinery_complex": ["petroleum_field", "oil_refinery", "industrial_heavy"],
    "automotive_factory": ["factory_auto", "aero_tech"],
    "deep_mining_shaft": ["mining_tech", "industrial_heavy"],
    "hydroelectric_dam": ["hydro_power", "industrial_heavy"],
    "abandoned_data_center": ["datacenter_tech", "industrial_heavy"],
    # Mar (5)
    "submerged_atlantis_district": ["ocean_tech", "magic_sanctum"],
    "cargo_shipwreck": ["ocean_tech", "urban_commercial"],
    "research_vessel_wreck": ["ocean_tech", "research_mixed"],
    "crashed_submarine": ["ocean_tech", "datacenter_tech"],
    "coastal_lighthouse_drydock": ["ocean_tech", "factory_auto"],
    # Genesis (6)
    "genesis_island_complex": ["genesis_lab", "genesis_paddock"],
    "genesis_visitor_center": ["genesis_lab", "genesis_paddock"],
    "genesis_aviary_dome": ["genesis_paddock", "genesis_lab"],
    "genesis_aquatic_lagoon": ["genesis_paddock", "ocean_tech"],
    "genesis_monorail_quarantine": ["genesis_paddock", "rail_tech"],
    "genesis_predator_isles": ["genesis_paddock", "genesis_lab"],
    # Espaço (8)
    "terrestrial_launch_center": ["space_tech", "aero_tech"],
    "lunar_mining_colony": ["space_tech", "mining_tech"],
    "venus_atmospheric_lab": ["space_tech", "oil_refinery"],
    "mercury_solar_observatory": ["space_tech", "datacenter_tech"],
    "glacio_cryo_outpost": ["space_tech", "research_mixed"],
    "outer_planets_sanctuary": ["space_tech", "magic_sanctum"],
    "orbital_derelict": ["space_tech", "datacenter_tech"],
    "mars_biosphere": ["space_tech", "farm_culinary"],
}

# Fixed safe default properties for blocks that need explicit neutral/unformed/empty values
SAFE_PROP_OVERRIDES: dict[str, dict[str, str]] = {
    "ae2:crafting_unit": {"formed": "false"},
    "ae2:crafting_monitor": {"formed": "false"},
    "ars_nouveau:source_jar": {"fill": "0"},
    "farm_and_charm:feeding_trough": {"type": "none", "size": "0"},
    "bakery:cake_display": {"type": "none"},
    "brewery:bar_counter": {"type": "none"},
    "bigreactors:basic_reactorfuelrod": {"axis": "y"},
    "create:track_signal": {"powered": "false", "type": "entry_signal"},
    "create:track_observer": {"powered": "false"},
    "create_submarine:pump_controller": {"seized": "false"},
    "create_submarine:submarine_propeller": {"reversed": "false"},
    "computercraft:computer_normal": {"state": "off"},
    "computercraft:computer_advanced": {"state": "off"},
    "createdieselgenerators:oil_barrel": {"color": "none"},
    "createdieselgenerators:diesel_engine": {"powered": "false"},
}


def _safe_props(block_id: str, facing: str, states: dict) -> dict[str, str]:
    known = states.get(block_id, {})
    props: dict[str, str] = {}
    for k, v in SAFE_PROP_OVERRIDES.get(block_id, {}).items():
        if k in known and v in known[k]:
            props[k] = v
    if "facing" in known:
        if facing in known["facing"]:
            props["facing"] = facing
        elif "north" in known["facing"]:
            props["facing"] = "north"
        else:
            props["facing"] = known["facing"][0]
    if "axis" in known and "axis" not in props:
        props["axis"] = "y" if "y" in known["axis"] else known["axis"][0]
    if "active" in known and "false" in known["active"]:
        props["active"] = "false"
    if "lit" in known and "false" in known["lit"]:
        props["lit"] = "false"
    if "waterlogged" in known and "false" in known["waterlogged"]:
        props["waterlogged"] = "false"
    if "type" in known and "type" not in props and "none" in known["type"]:
        props["type"] = "none"
    if "part" in known and "part" not in props:
        # Never place a half of a multi-part block via generic helper
        return {}
    if "half" in known and "half" not in props:
        return {}
    if "bottom" in known and "bottom" not in props:
        return {}
    return props


def _is_multi_part(block_id: str, states: dict) -> bool:
    known = states.get(block_id, {})
    return any(k in known for k in ("part", "half", "bottom"))


def _is_solid_floor(block_id: str) -> bool:
    if block_id in ("minecraft:air", "minecraft:cave_air", "minecraft:water", "minecraft:lava", "minecraft:structure_void", "minecraft:jigsaw"):
        return False
    bad_suffixes = ("_carpet", "_slab", "_stairs", "_fence", "_wall", "_door", "_trapdoor", "_pane", "_bars", "ladder", "rail", "chest", "bed", "button", "lever", "pressure_plate", "torch", "lantern", "sign", "glass", "leaves", "crop", "farmland", "wheat", "carrot", "potato", "beetroot", "azalea", "fern", "flower", "grass", "moss_carpet")
    return not block_id.endswith(bad_suffixes) and "air" not in block_id and "water" not in block_id


def _is_door_or_ladder(block_id: str) -> bool:
    return any(k in block_id for k in ("door", "ladder", "stair", "jigsaw", "chest", "trapdoor"))


def _upgrade_genesis_fences(canvas, sid: str, states: dict) -> list[str]:
    """Upgrade decorative iron_bars paddock fences in Genesis structures to authentic Jurassic Reborn security fences."""
    if sid not in ("genesis_research_paddock", "genesis_island_complex", "genesis_monorail_quarantine", "genesis_predator_isles", "genesis_aviary_dome"):
        return []
    tier = "high" if sid in ("genesis_monorail_quarantine", "genesis_predator_isles") else "med"
    wire_id = f"jurassicreborn:{tier}_security_fence_wire"
    if wire_id not in states:
        return []
    wire_known = states[wire_id]
    count = 0
    for (x, y, z), (bname, pt, bnbt) in list(canvas.blocks.items()):
        if bname != "minecraft:iron_bars" or bnbt:
            continue
        # Only upgrade straight vertical bar segments sitting on another bar/stone (leave horizontal roof bars alone)
        below = canvas.blocks.get((x, y - 1, z), ("minecraft:air", (), None))[0]
        if below not in ("minecraft:iron_bars", "minecraft:stone_bricks", "minecraft:polished_deepslate", "minecraft:deepslate_bricks", wire_id):
            continue
        # Limit density so perimeter feels authentic & never breaks open sightlines or paths
        if count >= 48:
            break
        ew = (
            canvas.blocks.get((x - 1, y, z), ("", (), None))[0] in ("minecraft:iron_bars", wire_id)
            or canvas.blocks.get((x + 1, y, z), ("", (), None))[0] in ("minecraft:iron_bars", wire_id)
        )
        ns = (
            canvas.blocks.get((x, y, z - 1), ("", (), None))[0] in ("minecraft:iron_bars", wire_id)
            or canvas.blocks.get((x, y, z + 1), ("", (), None))[0] in ("minecraft:iron_bars", wire_id)
        )
        if ew == ns:
            continue
        props = {}
        if "facing" in wire_known:
            props["facing"] = "north" if ew else "east"
        for k in ("north", "south", "east", "west"):
            if k in wire_known:
                val = "true" if ((k in ("east", "west") and ew) or (k in ("north", "south") and ns)) else "false"
                if val in wire_known[k]:
                    props[k] = val
        if not block_states.check(wire_id, props, states):
            canvas.set(x, y, z, wire_id, props)
            count += 1
    return [wire_id] if count else []


def _upgrade_contextual_proxies(canvas, sid: str, states: dict) -> list[str]:
    """Replace selected scenic vanilla stand-ins with authentic recoverable mod blocks."""
    placed: list[str] = []
    # Data center / server rooms: replace a subset of black_concrete racks with real AE2/RS2/CC blocks
    if sid in ("abandoned_data_center", "field_lab", "industrial_bunker", "mercury_solar_observatory"):
        rack_pool = ["ae2:drive", "refinedstorage:disk_drive", "computercraft:computer_normal", "computercraft:monitor_normal", "ae2:crafting_unit"]
        rack_pool = [b for b in rack_pool if b in states]
        hits = 0
        for (x, y, z) in sorted(canvas.blocks.keys()):
            bname, _, bnbt = canvas.blocks[(x, y, z)]
            if bname != "minecraft:black_concrete" or bnbt:
                continue
            # Must have at least one horizontal air neighbor so front face is visible & accessible
            adj = [(d, canvas.blocks.get((x + VEC[d][0], y, z + VEC[d][1]), ("minecraft:air", (), None))[0]) for d in H4]
            open_dirs = [d for d, nb in adj if nb in ("minecraft:air", "minecraft:cave_air")]
            if not open_dirs:
                continue
            # Keep chest lids untouched
            if canvas.blocks.get((x, y - 1, z), ("", (), None))[0] == "minecraft:chest":
                continue
            if (x + y + z) % 3 == 0 and hits < 14:
                bid = rack_pool[hits % len(rack_pool)]
                props = _safe_props(bid, open_dirs[0], states)
                if not block_states.check(bid, props, states):
                    canvas.set(x, y, z, bid, props)
                    placed.append(bid)
                    hits += 1
    return placed


def integrate_structure(sid: str, loc: str, canvas, states: dict | None = None) -> list[str]:
    """Deterministically integrate real recoverable mod equipment into a built StructureCanvas.

    Returns the sorted unique list of recoverable mod equipment block IDs actually present.
    """
    states = states if states is not None else block_states.load()
    kit_names = STRUCTURE_KITS.get(sid, ["research_mixed"])
    equipment_pool: list[str] = []
    seen = set()
    for kn in kit_names:
        for bid in KITS.get(kn, []):
            if bid not in seen and bid in states and not _is_multi_part(bid, states):
                equipment_pool.append(bid)
                seen.add(bid)

    if not equipment_pool:
        return []

    rng = random.Random(int(hashlib.sha256(f"p16.{sid}.{loc}".encode()).hexdigest()[:8], 16))
    # 1. Contextual upgrades (Genesis security fences, data racks)
    _upgrade_genesis_fences(canvas, sid, states)
    _upgrade_contextual_proxies(canvas, sid, states)

    # 2. Identify safe, reachable, sheltered wall-adjacent floor spots (never touching chests, doors, ladders, jigsaw)
    protected_pos: set[tuple[int, int, int]] = set()
    for (x, y, z), (bname, _, bnbt) in canvas.blocks.items():
        if bname in ("minecraft:chest", "minecraft:jigsaw") or _is_door_or_ladder(bname) or (bnbt and "LootTable" in bnbt):
            for dx in range(-1, 2):
                for dy in range(-1, 3):
                    for dz in range(-1, 2):
                        protected_pos.add((x + dx, y + dy, z + dz))

    # Avoid putting equipment in the middle of open skies for launch pad rocket footprint!
    is_space_pod = sid in ("orbital_derelict", "lunar_crashed_probe", "mars_colony_outpost", "lunar_mining_colony", "venus_atmospheric_lab", "mercury_solar_observatory", "glacio_cryo_outpost", "outer_planets_sanctuary", "mars_biosphere")
    candidates: list[tuple[int, int, int, str]] = []
    blocks = canvas.blocks
    sx, sy, sz = canvas.sx, canvas.sy, canvas.sz
    for y in range(1, sy - 3):
        for x in range(2, sx - 2):
            for z in range(2, sz - 2):
                pos = (x, y, z)
                if pos in protected_pos:
                    continue
                cur = blocks.get(pos, ("minecraft:air", (), None))[0]
                if cur not in ("minecraft:air", "minecraft:cave_air"):
                    continue
                below = blocks.get((x, y - 1, z), ("minecraft:air", (), None))[0]
                if not _is_solid_floor(below):
                    continue
                above = blocks.get((x, y + 1, z), ("minecraft:air", (), None))[0]
                if above not in ("minecraft:air", "minecraft:cave_air"):
                    continue
                # Must have a roof overhead within 12 blocks so equipment lives inside rooms/bays/canopies
                has_roof = any(
                    blocks.get((x, ry, z), ("minecraft:air", (), None))[0] not in ("minecraft:air", "minecraft:cave_air", "minecraft:structure_void")
                    for ry in range(y + 2, min(sy, y + 13))
                )
                if not has_roof and not is_space_pod:
                    continue
                # Prefer spots backed against a solid wall with an open opposite side
                back_dirs = []
                for d in H4:
                    vx, vz = VEC[d]
                    back_b = blocks.get((x + vx, y, z + vz), ("minecraft:air", (), None))[0]
                    front_b = blocks.get((x - vx, y, z - vz), ("minecraft:air", (), None))[0]
                    if _is_solid_floor(back_b) and front_b in ("minecraft:air", "minecraft:cave_air"):
                        back_dirs.append(OPP[d])
                if not back_dirs:
                    continue
                candidates.append((x, y, z, back_dirs[0]))

    # Deterministically spread equipment across distinct areas (minimum Manhattan distance >= 3)
    rng.shuffle(candidates)
    # Target budget scales with building size so small jigsaw lots stay uncluttered
    area = sx * sz
    max_items = min(len(equipment_pool), max(5, min(22, area // 90)))
    chosen_spots: list[tuple[int, int, int, str]] = []
    for cand in candidates:
        cx, cy, cz, cf = cand
        if all(abs(cx - ox) + abs(cz - oz) + abs(cy - oy) * 2 >= 3 for ox, oy, oz, _ in chosen_spots):
            chosen_spots.append(cand)
            if len(chosen_spots) >= max_items:
                break

    for idx, (x, y, z, facing) in enumerate(chosen_spots):
        bid = equipment_pool[idx % len(equipment_pool)]
        props = _safe_props(bid, facing, states)
        if block_states.check(bid, props, states):
            continue
        canvas.set(x, y, z, bid, props)

    # Return full sorted list of recoverable mod equipment actually present in canvas
    present = sorted({
        bname for (bname, _, _) in canvas.blocks.values()
        if bname.split(":", 1)[0] in RECOVERABLE_NS
    })
    return present
