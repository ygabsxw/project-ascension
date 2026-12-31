#!/usr/bin/env python3
"""Phase 16 — Stratified thematic loot table enrichment (Lootr-compatible).

Adds mod-authentic thematic pools scaled by room tier:
  - common:   everyday supplies, food, lighting, basic parts
  - tech:     wrenches, cables, pipes, plates, machine components
  - lab:      circuits, processors, DNA/amber, magic essences, sensors
  - vault:    high-value thematic salvage (strictly no creative/endgame/dimension-breaking items)

Preserves 100% of existing milestone/fossil/launch-pad pools in every table!
"""
from __future__ import annotations

import copy


def _pool(rolls_min: int, rolls_max: int, items: list[tuple[str, int, int, int]]) -> dict:
    return {
        "rolls": {"min": rolls_min, "max": rolls_max},
        "entries": [
            {
                "type": "minecraft:item",
                "name": item_id,
                "weight": weight,
                "functions": [{"function": "minecraft:set_count", "count": {"min": cmin, "max": cmax}}],
            }
            for item_id, weight, cmin, cmax in items
        ],
    }


def _rare_bonus(items: list[tuple[str, int]], empty_weight: int = 55) -> dict:
    entries = [{"type": "minecraft:item", "name": iid, "weight": w} for iid, w in items]
    if empty_weight > 0:
        entries.append({"type": "minecraft:empty", "weight": empty_weight})
    return {"rolls": 1, "entries": entries}


# Verified thematic bonus pools (100% real IDs checked against dist/p3, p5, p9, p10, p16)
FAMILY_POOLS: dict[str, dict[str, dict]] = {
    "urbano": {
        "common": _pool(1, 2, [
            ("farmersdelight:beef_stew", 16, 1, 2),
            ("bakery:croissant", 16, 1, 3),
            ("simplylight:wall_lamp", 14, 1, 4),
            ("refurbished_furniture:oak_chair", 10, 1, 2),
            ("create:andesite_alloy", 14, 2, 5),
        ]),
        "tech": _pool(1, 2, [
            ("create:wrench", 6, 1, 1),
            ("enderio:conduit_binder", 16, 2, 6),
            ("mekanism:basic_universal_cable", 12, 2, 6),
            ("computercraft:disk", 12, 1, 2),
            ("simplylight:illuminant_panel", 14, 2, 5),
        ]),
        "vault": _rare_bonus([
            ("ae2:logic_processor", 14),
            ("refinedstorage:basic_processor", 14),
            ("computercraft:computer_normal", 10),
            ("mekanism:basic_control_circuit", 12),
            ("enderio:basic_capacitor", 14),
        ], empty_weight=45),
    },
    "industrial": {
        "common": _pool(1, 2, [
            ("mekanism:ingot_steel", 16, 2, 5),
            ("modern_industrialization:bronze_plate", 16, 2, 6),
            ("immersiveengineering:component_iron", 14, 1, 3),
            ("enderio:conduit_binder", 14, 3, 8),
            ("create:brass_ingot", 12, 2, 4),
        ]),
        "tech": _pool(1, 3, [
            ("mekanism:alloy_infused", 16, 2, 5),
            ("mekanism:basic_universal_cable", 14, 3, 8),
            ("mekanism:basic_mechanical_pipe", 14, 3, 8),
            ("modern_industrialization:copper_wire", 16, 4, 10),
            ("modern_industrialization:steel_plate", 14, 2, 5),
            ("immersiveengineering:coil_lv", 12, 1, 3),
            ("pneumaticcraft:ingot_iron_compressed", 14, 2, 5),
            ("pneumaticcraft:pressure_tube", 14, 3, 8),
            ("oritech:biosteel_ingot", 12, 1, 3),
            ("industrialforegoing:plastic", 14, 2, 6),
        ]),
        "vault": _rare_bonus([
            ("mekanism:configurator", 8),
            ("immersiveengineering:hammer", 8),
            ("pneumaticcraft:pneumatic_wrench", 8),
            ("enderio:yeta_wrench", 8),
            ("modern_industrialization:wrench", 8),
            ("oritech:wrench", 8),
            ("mekanism:advanced_control_circuit", 10),
            ("pneumaticcraft:printed_circuit_board", 10),
            ("enderio:double_layer_capacitor", 10),
            ("modern_industrialization:analog_circuit", 12),
            ("oritech:motor", 12),
        ], empty_weight=35),
    },
    "datacenter": {
        "common": _pool(1, 2, [
            ("ae2:certus_quartz_crystal", 18, 2, 6),
            ("ae2:silicon", 18, 2, 6),
            ("refinedstorage:quartz_enriched_iron", 16, 2, 6),
            ("computercraft:disk", 14, 1, 2),
        ]),
        "tech": _pool(1, 3, [
            ("ae2:fluix_crystal", 16, 2, 5),
            ("refinedstorage:cable", 16, 3, 8),
            ("computercraft:wired_modem_full", 14, 1, 3),
            ("enderio:conduit_binder", 14, 3, 8),
            ("mekanism:basic_universal_cable", 14, 2, 6),
        ]),
        "vault": _rare_bonus([
            ("ae2:logic_processor", 14),
            ("ae2:calculation_processor", 14),
            ("ae2:engineering_processor", 10),
            ("ae2:cell_component_1k", 12),
            ("ae2:cell_component_4k", 8),
            ("refinedstorage:basic_processor", 14),
            ("refinedstorage:improved_processor", 10),
            ("advancedperipherals:environment_detector", 8),
            ("advancedperipherals:energy_detector", 8),
            ("computercraft:computer_normal", 12),
        ], empty_weight=30),
    },
    "nuclear": {
        "common": _pool(1, 2, [
            ("mekanism:ingot_lead", 18, 3, 7),
            ("mekanism:ingot_steel", 16, 2, 5),
            ("mekanism:fluorite_gem", 16, 2, 6),
            ("mekanism:ingot_osmium", 16, 2, 5),
        ]),
        "tech": _pool(1, 3, [
            ("mekanism:basic_control_circuit", 14, 1, 3),
            ("mekanism:alloy_infused", 16, 2, 5),
            ("mekanism:basic_mechanical_pipe", 14, 3, 8),
            ("immersiveengineering:component_steel", 14, 1, 3),
            ("pneumaticcraft:pressure_tube", 14, 3, 8),
            ("enderio:basic_capacitor", 12, 1, 3),
        ]),
        "vault": _rare_bonus([
            ("mekanism:advanced_control_circuit", 14),
            ("mekanism:basic_energy_cube", 10),
            ("mekanism:configurator", 8),
            ("immersiveengineering:component_steel", 14),
            ("pneumaticcraft:printed_circuit_board", 10),
            ("enderio:dark_steel_ingot", 14),
        ], empty_weight=35),
    },
    "rail": {
        "common": _pool(1, 2, [
            ("create:track", 20, 6, 14),
            ("create:andesite_alloy", 16, 3, 7),
            ("create:cogwheel", 14, 2, 5),
            ("farmersdelight:cooked_rice", 12, 2, 4),
        ]),
        "tech": _pool(1, 2, [
            ("railways:semaphore", 12, 1, 2),
            ("railways:track_coupler", 12, 1, 2),
            ("bellsandwhistles:headlight", 14, 1, 3),
            ("create:brass_ingot", 14, 2, 5),
            ("create:copper_sheet", 16, 3, 7),
        ]),
        "vault": _rare_bonus([
            ("create:precision_mechanism", 12),
            ("create:electron_tube", 14),
            ("create:wrench", 10),
            ("create:goggles", 10),
            ("railways:blue_conductor_cap", 8),
        ], empty_weight=40),
    },
    "aero": {
        "common": _pool(1, 2, [
            ("aeronautics:white_envelope", 18, 2, 6),
            ("create:andesite_alloy", 16, 3, 7),
            ("create:copper_sheet", 16, 3, 6),
            ("create:brass_ingot", 12, 2, 4),
        ]),
        "tech": _pool(1, 2, [
            ("aeronautics:andesite_propeller", 12, 1, 2),
            ("createpropulsion:cable_hub", 14, 1, 3),
            ("simulated:altitude_sensor", 12, 1, 2),
            ("create:electron_tube", 14, 1, 3),
        ]),
        "vault": _rare_bonus([
            ("create_flight_control:attitude_display", 10),
            ("create:precision_mechanism", 14),
            ("create:wrench", 10),
            ("create:goggles", 10),
        ], empty_weight=40),
    },
    "mar": {
        "common": _pool(1, 2, [
            ("create_high_seas:white_sail", 16, 2, 5),
            ("hybrid_aquatic:pearl", 14, 1, 3),
            ("create:copper_sheet", 16, 2, 6),
            ("farmersdelight:cooked_rice", 12, 2, 4),
        ]),
        "tech": _pool(1, 2, [
            ("create_submarine:ballast_vent", 12, 1, 2),
            ("create_high_seas:anchor", 10, 1, 1),
            ("hybrid_aquatic:buoy", 14, 1, 3),
            ("create:fluid_pipe", 16, 3, 8),
            ("mekanism:ingot_steel", 12, 2, 4),
        ]),
        "vault": _rare_bonus([
            ("create_submarine:oxygene_diffuser", 10),
            ("create_submarine:sonar", 10),
            ("create:precision_mechanism", 12),
            ("create:wrench", 10),
            ("botania:mana_pearl", 10),
        ], empty_weight=40),
    },
    "genesis": {
        "common": _pool(1, 2, [
            ("jurassicreborn:plaster_and_bandage", 18, 2, 6),
            ("jurassicreborn:empty_syringe", 16, 1, 4),
            ("jurassicreborn:amber", 12, 1, 2),
            ("farmersdelight:carrot_crate" if False else "farmersdelight:tomato", 14, 2, 5),
        ]),
        "tech": _pool(1, 2, [
            ("jurassicreborn:amber_mosquito", 12, 1, 2),
            ("jurassicreborn:amber_aphid", 12, 1, 2),
            ("jurassicreborn:plant_fossil", 14, 1, 2),
            ("jurassicreborn:dart_tranquilizer", 14, 2, 5),
            ("industrialforegoing:plastic", 12, 2, 5),
        ]),
        "vault": _rare_bonus([
            ("jurassicreborn:dna/dna_triceratops", 12),
            ("jurassicreborn:dna/dna_stegosaurus", 12),
            ("jurassicreborn:dna/dna_velociraptor", 8),
            ("jurassicreborn:field_guide", 10),
            ("mekanism:basic_control_circuit", 12),
            ("ae2:logic_processor", 10),
        ], empty_weight=35),
    },
    "espaco_terra": {
        "common": _pool(1, 2, [
            ("ad_astra:steel_ingot", 18, 2, 6),
            ("ad_astra:steel_plate", 16, 2, 5),
            ("ad_astra:cheese", 14, 1, 3),
            ("mekanism:basic_universal_cable", 12, 2, 6),
        ]),
        "tech": _pool(1, 2, [
            ("ad_astra:oxygen_gear", 10, 1, 1),
            ("ad_astra:gas_tank", 12, 1, 2),
            ("pneumaticcraft:pressure_tube", 14, 3, 7),
            ("create:precision_mechanism", 10, 1, 2),
        ]),
        "vault": _rare_bonus([
            ("ad_astra:wrench", 10),
            ("ad_astra_giselle_addon:oxygen_can", 10),
            ("ad_astra_giselle_addon:rocket_sensor", 10),
            ("mekanism:advanced_control_circuit", 10),
        ], empty_weight=45),
    },
    "espaco_fora": {
        "common": _pool(1, 2, [
            ("ad_astra:steel_plate", 16, 2, 6),
            ("ad_astra:ice_shard", 16, 3, 8),
            ("ad_astra:cheese", 14, 2, 4),
            ("ad_astra:gas_tank", 10, 1, 2),
        ]),
        "tech": _pool(1, 2, [
            ("ad_astra:desh_ingot", 16, 2, 5),
            ("ad_astra:ostrum_ingot", 12, 1, 4),
            ("adastraplanets:ancient_dust", 14, 2, 5),
            ("adastraplanets:amber_crystal_shard", 12, 1, 4),
            ("mekanism:alloy_infused", 14, 2, 5),
        ]),
        "vault": _rare_bonus([
            ("ad_astra:wrench", 8),
            ("ad_astra_giselle_addon:oxygen_can", 10),
            ("adastraplanets:aurorium_nugget", 12),
            ("adastraplanets:albedon_nugget", 12),
            ("adastraplanets:abyssium_nugget", 12),
            ("ae2:engineering_processor", 10),
        ], empty_weight=35),
    },
    "magic_farm": {
        "common": _pool(1, 2, [
            ("farmersdelight:tomato", 16, 2, 6),
            ("farmersdelight:cabbage", 16, 2, 5),
            ("farmersdelight:rice", 16, 2, 6),
            ("farmersdelight:onion", 16, 2, 5),
            ("farm_and_charm:barley", 14, 2, 6),
            ("vinery:red_grape", 14, 2, 5),
            ("productivebees:wax", 14, 2, 6),
        ]),
        "tech": _pool(1, 2, [
            ("productivebees:honey_treat", 14, 2, 4),
            ("productivebees:bee_cage", 10, 1, 2),
            ("ars_nouveau:source_gem", 16, 2, 5),
            ("ars_nouveau:magebloom_fiber", 14, 2, 5),
            ("botania:manasteel_ingot", 14, 2, 5),
            ("naturesaura:gold_leaf", 14, 2, 4),
            ("occultism:datura", 12, 2, 5),
        ]),
        "vault": _rare_bonus([
            ("botania:mana_pearl", 12),
            ("botania:mana_diamond", 8),
            ("ars_nouveau:manipulation_essence", 12),
            ("occultism:spirit_attuned_gem", 12),
            ("forbidden_arcanus:arcane_crystal", 14),
            ("naturesaura:infused_iron", 14),
        ], empty_weight=40),
    },
}


def _classify_table(key: str) -> tuple[str, str]:
    """Classify a chest loot table key into (family, tier)."""
    k = key.lower()
    # Family classification
    if any(t in k for t in ("nuclear", "reactor")):
        fam = "nuclear"
    elif any(t in k for t in ("data_center", "data", "server", "electron", "radio", "comms")):
        fam = "datacenter"
    elif any(t in k for t in ("launch", "airport_tower")):
        fam = "espaco_terra"
    elif any(t in k for t in ("lunar", "mars", "venus", "mercury", "glacio", "outer", "orbital", "martian")):
        fam = "espaco_fora"
    elif any(t in k for t in ("aeronautics", "airport", "rig_flight")):
        fam = "aero"
    elif any(t in k for t in ("rail", "metro", "station")):
        fam = "rail"
    elif any(t in k for t in ("abyss", "port", "rig", "ocean", "atlantis", "cargo_ship", "research_vessel", "submarine", "lighthouse", "diving")):
        fam = "mar"
    elif any(t in k for t in ("genesis", "dig_", "park_")):
        fam = "genesis"
    elif any(t in k for t in ("bunker", "oil", "refinery", "factory", "mine", "hydro", "workshop", "pump", "drill", "industrial")):
        fam = "industrial"
    elif any(t in k for t in ("medieval", "hamlet", "botany", "canopy", "crops", "harvest", "seeds", "food", "galley", "dining")):
        fam = "magic_farm"
    else:
        fam = "urbano"

    # Rarity tier by room/function
    if any(t in k for t in ("vault", "safe", "admin", "control", "director", "captain", "sanctuary", "archive", "genetics", "quarantine", "outer", "orbital", "reactor", "core", "tower", "operator", "secret", "locked")):
        tier = "vault"
    elif any(t in k for t in ("lab", "prep", "tech", "tool", "machine", "power", "pump", "drill", "service", "work", "substation", "forge", "mine", "refinery", "factory", "server", "data", "radio", "comms", "fuel", "launch", "survey", "vet", "aviary", "lagoon", "salvage", "parts", "hospital", "clinic", "pharmacy", "research")):
        tier = "tech"
    else:
        tier = "common"
    return fam, tier


def enhance_loot_tables(loot_tables: dict[str, dict]) -> dict[str, int]:
    """Append stratified Phase 16 thematic pools to every chest loot table (preserving all original pools)."""
    from structures_p12.loot_p18 import oil_pools
    from structures_p12.loot_p18_docs import doc_pools

    stats = {"tables": 0, "common": 0, "tech": 0, "vault": 0}
    for key, table in loot_tables.items():
        if key == "p12_suburb_despensa":  # Muitos lotes por bairro. Só mantimentos comuns.
            continue
        if not isinstance(table, dict) or table.get("type") != "minecraft:chest":
            continue
        fam, tier = _classify_table(key)
        pools = table.setdefault("pools", [])
        fpool = FAMILY_POOLS[fam]
        pools.append(copy.deepcopy(fpool["common"]))
        if tier in ("tech", "vault"):
            pools.append(copy.deepcopy(fpool["tech"]))
        if tier == "vault":
            pools.append(copy.deepcopy(fpool["vault"]))
        pools.extend(copy.deepcopy(oil_pools(key)))
        pools.extend(doc_pools(key))
        stats["tables"] += 1
        stats[tier] += 1
    return stats
