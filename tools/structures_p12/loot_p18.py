"""Fase 18: loot de petróleo por tipo de sala."""
from __future__ import annotations

from structures_p12.loot_p16 import _pool, _rare_bonus

OIL_KEYS = ("oil", "refinery", "rig", "ocean_platform")

OIL_COMMON = _pool(1, 2, [
    ("createdieselgenerators:canister", 8, 1, 1),
    ("tfmg:steel_pipe", 14, 2, 6),
    ("tfmg:industrial_pipe", 12, 3, 8),
    ("tfmg:cast_iron_ingot", 12, 2, 5),
    ("tfmg:bitumen", 10, 1, 4),
    ("tfmg:sulfur_dust", 10, 2, 5),
])
OIL_TECH = _pool(1, 2, [
    ("tfmg:screwdriver", 6, 1, 1),
    ("tfmg:steel_mechanical_pump", 10, 1, 2),
    ("tfmg:plastic_sheet", 14, 2, 6),
    ("tfmg:rubber_sheet", 12, 2, 5),
    ("createdieselgenerators:engine_piston", 10, 1, 3),
    ("create:fluid_tank", 12, 1, 3),
])
OIL_VAULT = _rare_bonus([
    ("createdieselgenerators:oil_scanner", 14),
    ("createdieselgenerators:distillation_controller", 10),
    ("tfmg:steel_mechanism", 14),
    ("tfmg:surface_scanner", 6),
], empty_weight=50)


def oil_pools(key: str) -> list[dict]:
    k = key.lower()
    if not any(k.startswith(p) or f"_{p}" in k or p in k.split("/")[-1].split("_") for p in OIL_KEYS):
        return []
    if any(t in k for t in ("galley", "crew", "diving", "flight")):
        return [OIL_COMMON]
    pools = [OIL_COMMON, OIL_TECH]
    if any(t in k for t in ("vault", "safe", "admin", "control", "director", "operator", "locked", "lab")):
        pools.append(OIL_VAULT)
    return pools
