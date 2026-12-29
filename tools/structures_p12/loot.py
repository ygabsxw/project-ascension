#!/usr/bin/env python3
"""Phase 12 Thematic Chest Loot Tables — 100% verified runtime IDs, balanced across Eras, zero progression/EMC bypass."""
from __future__ import annotations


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


def _bonus_pool(entries: list[tuple[str | None, int]]) -> dict:
    return {
        "rolls": 1,
        "entries": [
            {"type": "minecraft:item", "name": item_id, "weight": weight}
            if item_id
            else {"type": "minecraft:empty", "weight": weight}
            for item_id, weight in entries
        ],
    }


P12_LOOT_TABLES: dict[str, dict] = {
    # --- URBANO ---
    "p12_city_plaza": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("minecraft:iron_ingot", 20, 2, 6),
                ("minecraft:copper_ingot", 20, 4, 10),
                ("minecraft:emerald", 10, 1, 3),
                ("minecraft:bread", 18, 3, 7),
                ("minecraft:book", 16, 2, 5),
                ("minecraft:lantern", 14, 2, 4),
            ]),
            _bonus_pool([("ascension:ancient_telemetry_chip", 20), (None, 80)]),
        ],
    },
    "p12_city_residential": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("minecraft:bread", 22, 2, 6),
                ("minecraft:apple", 18, 2, 5),
                ("minecraft:baked_potato", 18, 3, 6),
                ("minecraft:white_wool", 16, 3, 8),
                ("minecraft:book", 16, 1, 4),
                ("minecraft:clock", 8, 1, 1),
            ]),
        ],
    },
    "p12_city_commercial": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 6, [
                ("minecraft:paper", 20, 4, 12),
                ("minecraft:emerald", 12, 1, 4),
                ("minecraft:gold_nugget", 18, 4, 12),
                ("minecraft:cookie", 18, 4, 10),
                ("minecraft:glass", 16, 4, 12),
                ("minecraft:leather", 14, 2, 5),
            ]),
        ],
    },
    "p12_city_hospital": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("minecraft:golden_apple", 8, 1, 1),
                ("minecraft:honey_bottle", 18, 1, 3),
                ("minecraft:glass_bottle", 20, 3, 8),
                ("minecraft:paper", 18, 4, 10),
                ("minecraft:white_wool", 18, 4, 8),
                ("minecraft:glistering_melon_slice", 12, 1, 3),
            ]),
            _bonus_pool([("ascension:ancient_telemetry_chip", 18), (None, 82)]),
        ],
    },
    "p12_city_school": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("minecraft:book", 24, 3, 8),
                ("minecraft:paper", 22, 6, 14),
                ("minecraft:ink_sac", 16, 2, 5),
                ("minecraft:feather", 16, 2, 6),
                ("minecraft:compass", 10, 1, 1),
                ("minecraft:apple", 16, 2, 5),
            ]),
        ],
    },
    "p12_city_admin": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("minecraft:paper", 20, 6, 16),
                ("minecraft:book", 18, 2, 6),
                ("minecraft:map", 14, 1, 2),
                ("minecraft:redstone", 16, 4, 10),
                ("minecraft:gold_ingot", 10, 1, 3),
            ]),
            _bonus_pool([("ascension:ancient_telemetry_chip", 28), (None, 72)]),
        ],
    },
    "p12_city_substation": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("minecraft:copper_ingot", 24, 6, 14),
                ("minecraft:redstone", 22, 6, 16),
                ("minecraft:repeater", 14, 1, 3),
                ("minecraft:comparator", 12, 1, 2),
                ("create:copper_sheet", 16, 2, 6),
                ("pipez:energy_pipe", 12, 2, 6),
            ]),
        ],
    },
    "p12_metro_station": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("create:track", 20, 6, 16),
                ("minecraft:rail", 20, 8, 20),
                ("create:andesite_alloy", 18, 4, 10),
                ("minecraft:iron_ingot", 18, 3, 7),
                ("minecraft:lantern", 14, 2, 5),
            ]),
        ],
    },
    "p12_medieval_hamlet": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("minecraft:bread", 22, 3, 8),
                ("minecraft:iron_ingot", 18, 2, 5),
                ("minecraft:coal", 20, 6, 14),
                ("minecraft:wheat", 20, 6, 14),
                ("minecraft:leather", 16, 2, 6),
                ("minecraft:arrow", 14, 4, 12),
            ]),
        ],
    },
    "p12_industrial_village": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("create:andesite_alloy", 22, 4, 10),
                ("create:shaft", 18, 4, 12),
                ("create:cogwheel", 18, 2, 6),
                ("minecraft:coal", 20, 8, 18),
                ("minecraft:cooked_porkchop", 14, 2, 6),
            ]),
        ],
    },

    # --- INDUSTRIAL ---
    "p12_nuclear_scenic": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("mekanism:ingot_steel", 18, 2, 6),
                ("mekanism:ingot_lead", 20, 3, 8),
                ("mekanism:fluorite_gem", 16, 3, 8),
                ("mekanism:ingot_osmium", 18, 3, 7),
                ("minecraft:redstone", 18, 6, 14),
            ]),
            _bonus_pool([("ascension:ancient_telemetry_chip", 32), (None, 68)]),
        ],
    },
    "p12_oil_refinery": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("create:fluid_pipe", 20, 4, 12),
                ("pipez:fluid_pipe", 16, 3, 8),
                ("mekanism:ingot_steel", 18, 2, 6),
                ("minecraft:copper_ingot", 20, 6, 14),
                ("minecraft:bucket", 12, 1, 2),
                ("minecraft:coal", 18, 8, 16),
            ]),
        ],
    },
    "p12_auto_factory": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 6, [
                ("create:andesite_alloy", 20, 4, 12),
                ("create:brass_ingot", 12, 2, 5),
                ("create:iron_sheet", 18, 3, 8),
                ("create:cogwheel", 16, 3, 8),
                ("minecraft:black_wool", 16, 4, 8),
                ("minecraft:redstone", 16, 4, 12),
            ]),
        ],
    },
    "p12_deep_mine": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 6, [
                ("minecraft:raw_iron", 22, 6, 14),
                ("minecraft:raw_copper", 22, 8, 18),
                ("minecraft:raw_gold", 14, 3, 7),
                ("create:zinc_ingot", 18, 3, 8),
                ("mekanism:ingot_tin", 16, 3, 8),
                ("minecraft:rail", 16, 8, 16),
            ]),
        ],
    },
    "p12_hydro_dam": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("create:copper_sheet", 20, 4, 10),
                ("create:shaft", 18, 6, 14),
                ("minecraft:copper_ingot", 22, 6, 16),
                ("minecraft:redstone", 18, 6, 16),
                ("pipez:energy_pipe", 14, 2, 6),
            ]),
        ],
    },
    "p12_data_center": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("ae2:certus_quartz_crystal", 20, 3, 8),
                ("ae2:silicon", 18, 3, 8),
                ("minecraft:quartz", 20, 4, 12),
                ("minecraft:redstone", 20, 6, 16),
                ("minecraft:gold_ingot", 14, 2, 5),
            ]),
            _bonus_pool([("ascension:ancient_telemetry_chip", 35), (None, 65)]),
        ],
    },

    # --- MAR ---
    "p12_atlantis_sanctuary": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("minecraft:prismarine_crystals", 22, 4, 12),
                ("minecraft:prismarine_shard", 22, 6, 14),
                ("hybrid_aquatic:pearl", 16, 1, 3),
                ("minecraft:nautilus_shell", 14, 1, 2),
                ("minecraft:sea_lantern", 14, 2, 4),
            ]),
            _bonus_pool([
                ("ascension:abyssal_catalyst", 45),
                ("ascension:ancient_telemetry_chip", 25),
                (None, 30),
            ]),
        ],
    },
    "p12_atlantis_archive": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("minecraft:book", 20, 3, 8),
                ("minecraft:amethyst_shard", 18, 3, 8),
                ("minecraft:lapis_lazuli", 18, 4, 12),
                ("minecraft:gold_ingot", 14, 2, 5),
                ("hybrid_aquatic:pearl", 14, 1, 2),
            ]),
            _bonus_pool([("ascension:ancient_telemetry_chip", 30), (None, 70)]),
        ],
    },
    "p12_cargo_shipwreck": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 6, [
                ("minecraft:iron_ingot", 20, 3, 8),
                ("minecraft:copper_ingot", 20, 4, 12),
                ("create:andesite_alloy", 18, 4, 10),
                ("minecraft:emerald", 12, 1, 4),
                ("create_high_seas:white_sail", 14, 2, 5),
            ]),
        ],
    },
    "p12_research_vessel": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("minecraft:prismarine_crystals", 18, 3, 8),
                ("minecraft:spyglass", 10, 1, 1),
                ("minecraft:compass", 12, 1, 1),
                ("minecraft:glass_bottle", 18, 3, 6),
                ("hybrid_aquatic:pearl", 14, 1, 2),
            ]),
            _bonus_pool([("ascension:abyssal_catalyst", 35), (None, 65)]),
        ],
    },
    "p12_crashed_submarine": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("create:copper_sheet", 20, 4, 10),
                ("mekanism:ingot_steel", 18, 2, 6),
                ("minecraft:redstone", 18, 4, 12),
                ("minecraft:prismarine_shard", 16, 4, 10),
                ("minecraft:cooked_salmon", 14, 3, 6),
            ]),
            _bonus_pool([
                ("ascension:abyssal_catalyst", 40),
                ("ascension:ancient_telemetry_chip", 20),
                (None, 40),
            ]),
        ],
    },
    "p12_lighthouse_drydock": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("create:copper_sheet", 20, 4, 10),
                ("create:andesite_alloy", 20, 4, 10),
                ("create_high_seas:white_sail", 16, 2, 6),
                ("minecraft:lantern", 16, 2, 5),
                ("minecraft:cooked_cod", 18, 4, 8),
            ]),
        ],
    },

    # --- GENESIS (100% live runtime verified jurassicreborn IDs!) ---
    "p12_genesis_ops": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("jurassicreborn:field_guide", 10, 1, 1),
                ("jurassicreborn:plaster_and_bandage", 22, 3, 8),
                ("jurassicreborn:dart_tranquilizer", 16, 2, 6),
                ("minecraft:iron_bars", 18, 6, 14),
                ("minecraft:redstone", 16, 4, 10),
            ]),
            _bonus_pool([("ascension:ancient_telemetry_chip", 25), (None, 75)]),
        ],
    },
    "p12_genesis_genetics": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("jurassicreborn:amber", 16, 1, 2),
                ("jurassicreborn:amber_mosquito", 10, 1, 1),
                ("jurassicreborn:empty_syringe", 20, 2, 5),
                ("jurassicreborn:plant_fossil", 18, 1, 3),
                ("minecraft:glass_bottle", 20, 4, 8),
            ]),
        ],
    },
    "p12_genesis_visitor": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("jurassicreborn:field_guide", 12, 1, 1),
                ("jurassicreborn:amber", 12, 1, 2),
                ("minecraft:book", 20, 2, 6),
                ("minecraft:bread", 20, 3, 8),
                ("minecraft:paper", 18, 4, 12),
            ]),
            _bonus_pool([("jurassicreborn:bones/triceratops_skull", 45), (None, 55)]),
        ],
    },
    "p12_genesis_aviary": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("jurassicreborn:plaster_and_bandage", 20, 2, 6),
                ("minecraft:feather", 22, 4, 12),
                ("minecraft:cod", 18, 3, 8),
                ("minecraft:glass", 18, 6, 14),
            ]),
            _bonus_pool([("jurassicreborn:bones/pteranodon_wing_bones", 55), (None, 45)]),
        ],
    },
    "p12_genesis_lagoon": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("minecraft:cod", 22, 4, 10),
                ("minecraft:salmon", 20, 4, 10),
                ("minecraft:prismarine_shard", 18, 4, 10),
                ("jurassicreborn:empty_syringe", 16, 2, 4),
            ]),
            _bonus_pool([("jurassicreborn:bones/mosasaurus_tooth", 55), (None, 45)]),
        ],
    },
    "p12_genesis_quarantine": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("jurassicreborn:dart_tranquilizer", 20, 2, 6),
                ("jurassicreborn:empty_syringe", 18, 2, 5),
                ("minecraft:cooked_beef", 20, 4, 10),
                ("minecraft:iron_bars", 18, 6, 16),
                ("create:track", 16, 4, 12),
            ]),
            _bonus_pool([("jurassicreborn:bones/tyrannosaurus_tooth", 45), (None, 55)]),
        ],
    },

    # --- ESPAÇO ---
    "p12_launch_center": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("ad_astra:steel_ingot", 20, 3, 8),
                ("mekanism:ingot_steel", 18, 3, 7),
                ("minecraft:copper_ingot", 18, 6, 14),
                ("minecraft:redstone", 18, 6, 14),
                ("minecraft:bucket", 12, 1, 2),
            ]),
            _bonus_pool([
                ("ascension:ancient_telemetry_chip", 35),
                ("minecraft:spyglass", 20),
                (None, 45),
            ]),
        ],
    },
    "p12_martian_garden": {
        "type":"minecraft:chest",
        "pools":[_pool(3, 5, [("minecraft:potato", 18, 2, 6), ("minecraft:beetroot_seeds", 10, 2, 4),
                              ("minecraft:bone_meal", 16, 2, 5), ("ad_astra:steel_ingot", 10, 1, 3),
                              ("minecraft:golden_carrot", 8, 1, 2)])],
    },
    "p12_lunar_colony": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("ad_astra:desh_ingot", 20, 2, 6),
                ("ad_astra:ice_shard", 18, 3, 8),
                ("ad_astra:cheese", 16, 2, 6),
                ("ad_astra:steel_ingot", 18, 3, 7),
            ]),
            _bonus_pool([
                ("ascension:lunar_sample", 55),
                ("ascension:ancient_telemetry_chip", 25),
                (None, 20),
            ]),
        ],
    },
    "p12_venus_lab": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("ad_astra:calorite_ingot", 18, 2, 5),
                ("ad_astra:ostrum_ingot", 16, 2, 5),
                ("minecraft:gold_ingot", 18, 3, 8),
                ("minecraft:quartz", 18, 6, 14),
                ("minecraft:magma_cream", 16, 2, 6),
            ]),
            _bonus_pool([("ascension:ancient_telemetry_chip", 40), (None, 60)]),
        ],
    },
    "p12_mercury_obs": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("ad_astra:calorite_ingot", 16, 2, 4),
                ("ad_astra:steel_ingot", 20, 4, 8),
                ("minecraft:iron_ingot", 20, 6, 14),
                ("minecraft:amethyst_shard", 18, 4, 10),
                ("minecraft:daylight_detector", 12, 1, 3),
            ]),
            _bonus_pool([("ascension:ancient_telemetry_chip", 35), (None, 65)]),
        ],
    },
    "p12_glacio_cryo": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("ad_astra:ice_shard", 24, 4, 12),
                ("ad_astra:calorite_ingot", 14, 1, 4),
                ("ad_astra:ostrum_ingot", 16, 2, 5),
                ("minecraft:packed_ice", 18, 6, 16),
                ("minecraft:cooked_beef", 16, 4, 8),
            ]),
            _bonus_pool([("ascension:ancient_telemetry_chip", 40), (None, 60)]),
        ],
    },
    "p12_outer_sanctuary": {
        "type": "minecraft:chest",
        "pools": [
            _pool(3, 5, [
                ("adastraplanets:ancient_dust", 22, 2, 6),
                ("adastraplanets:amber_crystal_shard", 18, 2, 6),
                ("adastraplanets:aurorium_nugget", 14, 2, 6),
                ("adastraplanets:albedon_nugget", 14, 2, 6),
                ("adastraplanets:abyssium_nugget", 14, 2, 6),
                ("minecraft:ender_pearl", 16, 2, 4),
            ]),
            _bonus_pool([("ascension:ancient_telemetry_chip", 45), (None, 55)]),
        ],
    },
}
