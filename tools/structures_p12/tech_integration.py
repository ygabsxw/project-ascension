"""Recuperação temática nas peças legadas. O gerador da F19 coloca seu próprio equipamento."""
from __future__ import annotations

import block_states
from .scenarios import BALLAST, CLEAN, PROCESS, SCENES, SONAR

VEC = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}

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

# Catálogo histórico para identificar equipamentos no visualizador e na auditoria.
# Não é uma lista de colocação. Só SCENES pode introduzir máquinas.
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
}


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


# Famílias opacas usadas nas bancadas. Não inferir solidez pela ausência de "air":
# isso aceitaria máquinas, plantações, guarda-corpos e até a parede de uma estufa.
SUPPORTS = {
    "ad_astra:steel_block", "create:industrial_iron_block", "immersiveengineering:concrete",
    "immersiveengineering:sheetmetal_iron", "immersiveengineering:sheetmetal_steel",
    "jurassicreborn:araucaria_planks", "jurassicreborn:gypsum_tiles", "jurassicreborn:refined_gypsum_panel",
    "jurassicreborn:reinforced_stone", "jurassicreborn:reinforced_stone_tiles", "jurassicreborn:stripped_araucaria_log",
    *("minecraft:" + name for name in """andesite bone_block bricks calcite chiseled_polished_blackstone
        cobbled_deepslate dark_prismarine gold_block iron_block polished_andesite polished_blackstone
        polished_deepslate polished_diorite prismarine purpur_block smooth_basalt smooth_quartz smooth_stone stone
        tuff""".split()),
}
OPEN = {"minecraft:air", "minecraft:cave_air", "minecraft:water"}
DEFAULTS = {
    "computercraft:computer_normal": {"state": "off"},
    "computercraft:monitor_normal": {"state": "none", "orientation": "north"},
    "create:track_signal": {"powered": "false", "type": "entry_signal"},
    "create_submarine:pump_controller": {"seized": "false"},
    "create_submarine:submarine_propeller": {"reversed": "false"},
    "aeronautics:andesite_propeller": {"reversed": "false"},
    "ars_nouveau:source_jar": {"fill": "0"},
    "ad_astra:oxygen_distributor": {"face": "floor"},
    "farmersdelight:cooking_pot": {"support": "none"},
    SONAR: {"face": "floor"},
    BALLAST: {"bottom": "true", "top": "true"},
}


def solid(name):
    return name in SUPPORTS or (name.startswith("minecraft:") and name.endswith(
        ("_concrete", "_terracotta", "_bricks", "_planks", "_log", "_tiles")))


def columns(loc):
    for x, y, z, facing, parts in SCENES.get(loc, ()):
        dx, dz = VEC[facing]
        for offset, part in enumerate(parts):
            stack = part if isinstance(part, tuple) else (part,)
            if part in (CLEAN, PROCESS):
                stack = (part, part)
            yield (x + abs(dz) * offset, y, z + abs(dx) * offset), facing, stack


def check_site(loc, pos, facing, get):
    x, y, z = pos
    dx, dz = VEC[facing]
    if not all(solid(get(x - dx, y + h, z - dz)) for h in (0, 1)):
        raise ValueError(f"{loc} {pos}: sem parede opaca de dois blocos")
    for i in (0, 1, 2):
        a, b = x + i * dx, z + i * dz
        if not solid(get(a, y - 1, b)):
            raise ValueError(f"{loc} {pos}: piso incompleto")
        if i and any(get(a, y + h, b) not in OPEN for h in (0, 1)):
            raise ValueError(f"{loc} {pos}: frente obstruída")
    for a in range(x - 1, x + 2):
        for b in range(z - 1, z + 2):
            for h in range(y - 1, y + 2):
                if any(t in get(a, h, b) for t in ("chest", "door", "jigsaw", "ladder", "stairs", "farmland", "_bed")):
                    raise ValueError(f"{loc} {pos}: acesso ou plantação adjacente")


def integrate_structure(sid: str, loc: str, canvas, states: dict | None = None) -> list[str]:
    """Não procurar um substituto se a sala mudar. O autor precisa rever a bancada."""
    states = states if states is not None else block_states.load()
    _upgrade_genesis_fences(canvas, sid, states)

    def get(x, y, z):
        return canvas.blocks.get((x, y, z), ("",))[0]

    for pos, facing, stack in columns(loc):
        x, y, z = pos
        check_site(loc, pos, facing, get)
        if any(get(x, y + h, z) not in OPEN or canvas.blocks[x, y + h, z][2] for h in (0, 1)):
            raise ValueError(f"{loc} {pos}: bancada ocupada")
        for h, bid in enumerate(stack):
            known = {**states[bid], **block_states.SERVER_PROPS.get(bid, {})}
            props = dict(DEFAULTS.get(bid, {}))
            if "facing" in known:
                props["facing"] = facing
            if bid in (CLEAN, PROCESS):
                props["half"] = ("lower", "upper")[h]
            if bid.startswith("hybrid_aquatic:") or "waterlogged" in known:
                props["waterlogged"] = str(get(x, y + h, z) == "minecraft:water").lower()
            for key in ("active", "lit", "powered"):
                if key in known:
                    props[key] = "false"
            errors = block_states.check(bid, props, states)
            if errors:
                raise ValueError(f"{loc} {pos}: {errors}")
            canvas.set(x, y + h, z, bid, props)

    return sorted({b for b, _, _ in canvas.blocks.values() if b.partition(":")[0] in RECOVERABLE_NS
                   or b == "create:track_signal"})
