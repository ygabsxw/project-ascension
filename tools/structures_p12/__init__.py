"""Phase 12 modular structures: cities, industry, ocean, Genesis, space, and the Schematicannon library.

Each family module may define EXTRA_LOOT (dict of loot table key -> table) to add or
replace Phase 12 loot tables without editing loot.py.
"""
from . import city, urban, industrial, ocean, genesis, space, schematics
from .city import CITY_SPECS
from .urban import URBANO_SPECS
from .industrial import INDUSTRIAL_SPECS
from .ocean import MAR_SPECS
from .genesis import GENESIS_SPECS
from .space import ESPACO_SPECS
from .loot import P12_LOOT_TABLES as _BASE_LOOT
from .schematics import P12_SCHEMATIC_SPECS, VEHICLE_ASSEMBLY

P12_STRUCTURE_SPECS = CITY_SPECS + URBANO_SPECS + INDUSTRIAL_SPECS + MAR_SPECS + GENESIS_SPECS + ESPACO_SPECS
P12_LOOT_TABLES = dict(_BASE_LOOT)
for _mod in (city, urban, industrial, ocean, genesis, space, schematics):
    P12_LOOT_TABLES.update(getattr(_mod, "EXTRA_LOOT", {}))

__all__ = ["P12_STRUCTURE_SPECS", "P12_LOOT_TABLES", "P12_SCHEMATIC_SPECS", "VEHICLE_ASSEMBLY"]
