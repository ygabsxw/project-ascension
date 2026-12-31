"""Confere o que chega ao jogador nos NBT dos 43 tipos da fase 16. Aceita filtros por ID."""
import json
from pathlib import Path
import sys

from nbt_lib import read_gzip_nbt
from structures_p12.tech_integration import KITS, RECOVERABLE_NS, check_site, columns
from structures_p12.scenarios import SCENES

ROOT = Path(__file__).resolve().parents[1]
CATALOG = set().union(*KITS.values())
# Materiais incorporados pelo construtor original, fora das bancadas de recuperação.
FABRIC = {"jurassicreborn:corrugated_steel", "tfmg:heavy_machinery_casing",
          "immersiveengineering:metal_barrel", "create_high_seas:anchor"}
TRACKED = CATALOG - FABRIC
MAGIC = {"botania", "ars_nouveau", "occultism", "forbidden_arcanus", "naturesaura"}
# A alteração de uma bancada não pode autorizar outro tema por consequência.
ALLOWED = {
    "field_lab": {"computercraft"},
    "industrial_bunker": {"factory_blocks"},
    "aeronautics_hangar": {"aeronautics"},
    "ocean_platform": {"tfmg", "createdieselgenerators"},
    "abandoned_modern_city": {"farmersdelight", "lightmanscurrency", "computercraft"},
    "shopping_arcade": {"lightmanscurrency"},
    "industrial_village": {"immersiveengineering"},
    "oil_refinery_complex": {"tfmg", "createdieselgenerators", "pneumaticcraft"},
    "automotive_factory": {"modern_industrialization", "immersiveengineering"},
    "deep_mining_shaft": {"mekanism"},
    "abandoned_data_center": {"ae2", "refinedstorage", "computercraft"},
    **{s: {"jurassicreborn"} for s in ("genesis_digsite_lab", "genesis_research_paddock",
                                     "genesis_island_complex", "genesis_visitor_center")},
    **{s: {"computercraft"} for s in ("abandoned_hospital", "genesis_predator_isles", "terrestrial_launch_center")},
    **{s: {"create_submarine"} for s in ("abyssal_research_station", "crashed_submarine", "genesis_aquatic_lagoon")},
    **{s: {"ad_astra"} for s in ("lunar_crashed_probe", "mars_colony_outpost")},
    **{s: {"farmersdelight"} for s in ("residential_suburb", "medieval_hamlet", "genesis_aviary_dome")},
    **{s: {"ars_nouveau"} for s in ("submerged_atlantis_district", "outer_planets_sanctuary")},
    **{s: {"bigreactors"} for s in ("abandoned_nuclear_plant", "hydroelectric_dam")},
    **{s: {"railways", "create"} for s in ("rail_depot", "metro_station_ruin", "genesis_monorail_quarantine")},
    **{s: {"hybrid_aquatic"} for s in ("abandoned_port", "cargo_shipwreck", "research_vessel_wreck", "coastal_lighthouse_drydock")},
}


# Contrato independente da lista de coordenadas. Cada variante inicial deve cumprir as
# promessas do livro, inclusive quando uma ala opcional de jigsaw não nascer.
REQUIRED = {
    "industrial_bunker": {"factory_blocks:metalbox", "factory_blocks:engineer",
                          "factory_blocks:grinder", "factory_blocks:factory"},
    "aeronautics_hangar": {"aeronautics:andesite_propeller"},
    "ocean_platform": {"tfmg:pumpjack_base", "createdieselgenerators:pumpjack_bearing"},
    "oil_refinery_complex": {"tfmg:surface_scanner", "tfmg:steel_distillation_controller",
                             "createdieselgenerators:diesel_engine", "pneumaticcraft:refinery", "pneumaticcraft:small_tank"},
    "lunar_crashed_probe": {"ad_astra:oxygen_loader"},
    "mercury_solar_observatory": {"ad_astra:solar_panel", "ad_astra:oxygen_loader"},
    "abandoned_data_center": {"ae2:drive", "refinedstorage:machine_casing", "computercraft:computer_normal"},
    "genesis_visitor_center": {"jurassicreborn:dna_processor"},
    "automotive_factory": {"modern_industrialization:steel_compressor"},
    "deep_mining_shaft": {"mekanism:crusher", "mekanism:enrichment_chamber"},
    "crashed_submarine": {"create_submarine:sonar", "create_submarine:ballast_tank", "create_submarine:submarine_propeller"},
    "abyssal_research_station": {"create_submarine:sonar", "create_submarine:ballast_tank", "create_submarine:oxygene_diffuser"},
    "outer_planets_sanctuary": {"ars_nouveau:arcane_pedestal", "ars_nouveau:source_jar"},
    **{s: {"jurassicreborn:fossil_cleaner"} for s in ("genesis_digsite_lab", "genesis_island_complex", "genesis_research_paddock")},
    **{s: {"bigreactors:reinforced_turbinecasing"} for s in ("abandoned_nuclear_plant", "hydroelectric_dam")},
    **{s: {"railways:semaphore", "create:track_signal"} for s in ("rail_depot", "metro_station_ruin", "genesis_monorail_quarantine")},
    **{s: {"hybrid_aquatic:bell_buoy"} for s in ("abandoned_port", "cargo_shipwreck", "research_vessel_wreck", "coastal_lighthouse_drydock")},
}


def check_theme(sid, loc, name):
    namespace, block = name.split(":")
    if name == "ae2:drive" and sid != "abandoned_data_center":
        raise ValueError(f"{loc}: {name} fora do centro de dados")
    if namespace in MAGIC and not (loc.startswith("outer_planets_sanctuary_") or loc == "atlantis_temple_shrine"):
        raise ValueError(f"{loc}: {name} fora de um santuário")
    if namespace == "jurassicreborn" and block.startswith(("dna_", "fossil_", "embryo", "cleaning_")) and not sid.startswith("genesis_"):
        raise ValueError(f"{loc}: {name} fora da Genesis")


def inspect(sid, path, authored):
    loc = path.stem
    nbt = read_gzip_nbt(path)
    palette = nbt["palette"]
    for state in palette:
        check_theme(sid, loc, state["Name"])
    names = [s["Name"] for s in palette]
    grid = {tuple(b["pos"]): b["state"] for b in nbt["blocks"]}
    present = {names[i] for i in set(grid.values())}
    if not authored:
        expected = {}
        for (x, y, z), facing, stack in columns(loc):
            check_site(loc, (x, y, z), facing, lambda *p: names[grid[p]] if p in grid else "")
            for h, bid in enumerate(stack):
                pos = x, y + h, z
                if bid.partition(":")[0] not in ALLOWED[sid]:
                    raise ValueError(f"{loc} {pos}: {bid} incompatível com a função de {sid}")
                if sid == "field_lab" and 4 <= x <= 24 and (4 <= z <= 28 or 40 <= z <= 64):
                    raise ValueError(f"{loc} {pos}: máquina na estufa")
                expected[pos] = bid
                state = palette[grid[pos]]
                props = state.get("Properties", {})
                if state["Name"] != bid or props.get("facing", facing) != facing:
                    raise ValueError(f"{loc} {pos}: esperava {bid} para {facing}, há {state}")
                if bid in {"jurassicreborn:fossil_cleaner", "jurassicreborn:dna_processor"}:
                    if props.get("half") != ("lower", "upper")[h]:
                        raise ValueError(f"{loc} {pos}: máquina incompleta")
        for pos, idx in grid.items():
            name = names[idx]
            if name in TRACKED and expected.get(pos) != name:
                raise ValueError(f"{loc} {pos}: {name} fora da bancada prevista")
    count = sum(names[i] not in {"minecraft:air", "minecraft:structure_void"} for i in grid.values())
    return present, count


def certas(path):
    """Peças que nascem junto com esta: ligadas por pools de um único elemento, em cadeia."""
    data = ROOT / "pack/kubejs/data/ascension"
    fila, vistas = [path], set()
    while fila:
        nbt = read_gzip_nbt(fila.pop())
        for b in nbt["blocks"]:
            pool = b.get("nbt", {}).get("pool", "minecraft:empty")
            if pool == "minecraft:empty":
                continue
            elementos = json.loads((data / f"worldgen/template_pool/{pool.split(':')[1]}.json").read_text(encoding="utf-8"))["elements"]
            local = elementos[0]["element"]["location"].split(":")[1]
            if len(elementos) == 1 and local not in vistas:
                vistas.add(local)
                fila.append(data / f"structure/{local}.nbt")
    return [data / f"structure/{v}.nbt" for v in vistas]


def nomes(path):
    nbt = read_gzip_nbt(path)
    return {nbt["palette"][b["state"]]["Name"] for b in nbt["blocks"]}


def main():
    manifest = json.loads((ROOT / "pack/structures/manifest.json").read_text(encoding="utf-8"))
    rows = {w["id"].split(":")[1]: w for w in manifest["worldgen_structures"] if w.get("phase") != 17}
    if len(rows) != 43 or set(ALLOWED) != {s for s, w in rows.items() if not w.get("legacy_templates")}:
        raise ValueError("Escopo das 43 famílias mudou. Rever o contrato.")
    seen = set()
    for sid in sys.argv[1:] or rows:
        row = rows[sid]
        recovered = set()
        total = 0
        for part in row.get("templates", [row]):
            path = ROOT / part["nbt_file"]
            present, count = inspect(sid, path, bool(row.get("legacy_templates")))
            seen.add(path.stem)
            if count != part["blocks_non_air"]:
                raise ValueError(f"{path.stem}: contagem divergente no manifest")
            total += count
            if part.get("pool", row["id"]) == row["id"]:
                missing = REQUIRED.get(sid, set()) - present
                if missing and not row.get("legacy_templates"):
                    missing -= set().union(*map(nomes, certas(path)), set())
                if missing:
                    raise ValueError(f"{path.stem}: faltam itens do livro {missing}")
            recovered.update(b for b in present if b.partition(":")[0] in RECOVERABLE_NS or b == "create:track_signal")
        diff = recovered.symmetric_difference(row["recoverable_equipment"])
        if diff or total != row["blocks_non_air"]:
            raise ValueError(f"{sid}: manifest divergente {diff}, total {total}")
    if not sys.argv[1:] and SCENES.keys() - seen:
        raise ValueError(f"Cenas sem peça ativa: {SCENES.keys() - seen}")
    print(f"Cenários conferidos em {len(seen)} NBT distintos.")


if __name__ == "__main__":
    main()
