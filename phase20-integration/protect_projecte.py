#!/usr/bin/env python3
"""Registra EMC explicitamente zero no perfil isolado para o conteúdo da Fase 20."""
import argparse
import json
import os
import tempfile
from pathlib import Path
from zipfile import BadZipFile, ZipFile

MODEL_DIR = "assets/ascensioncore/models/item/"
EXTERNAL_ITEMS = {
    "avaritia:infinity_ingot",
    "buildinggadgets2:gadget_destruction",
    "draconicevolution:chaotic_bow",
    "draconicevolution:chaotic_chestpiece",
    "draconicevolution:chaotic_pickaxe",
    "draconicevolution:draconic_chestpiece",
    "draconicevolution:draconic_staff",
    "megacells:cell_component_256m",
    "mekanism:atomic_disassembler",
    "mekanism:digital_miner",
    "mekanism:meka_tool",
    "mekanism:mekasuit_bodyarmor",
    "mekanism:mekasuit_boots",
    "mekanism:mekasuit_helmet",
    "mekanism:mekasuit_pants",
    "powah:crystal_nitro",
    # F21. Protege o resultado e as conversões que o devolvem na desmontagem.
    "justdirethings:time_wand",
    "mekanism:module_gravitational_modulating_unit",
    "draconicevolution:chaotic_staff",
    "powah:nitro_crystal_block",
    "mysticalagriculture:nitro_crystal_essence",
    "mysticalagriculture:nitro_crystal_seeds",
    "avaritia:infinity",
    "avaritia:infinity_nugget",
    "avaritia:infinity_catalyst",
    "ascension:ascension_core",
    "megacells:256m_crafting_storage",
    *(f"megacells:{kind}_storage_cell_256m"
      for kind in ("item", "fluid", "chemical", "mana", "source", "experience", "soul")),
    *(f"megacells:portable_{kind}_cell_256m"
      for kind in ("item", "fluid", "chemical", "mana", "source", "experience")),
}


def protected_items(jar: Path) -> set[str]:
    with ZipFile(jar) as archive:
        own_ids = {
            "ascensioncore:" + name.removeprefix(MODEL_DIR).removesuffix(".json")
            for name in archive.namelist()
            if name.startswith(MODEL_DIR) and name.endswith(".json")
        }
    required = {"ascensioncore:ascendium_sample", "ascensioncore:ascension_star"}
    if not required <= own_ids:
        missing = ", ".join(sorted(required - own_ids))
        raise ValueError(f"JAR da Fase 20 incompleto. Modelos de item ausentes: {missing}")
    return own_ids | EXTERNAL_ITEMS


def set_zero_emc(config: Path, ids: set[str]) -> int:
    original = json.loads(config.read_text(encoding="utf-8"))
    entries = original["entries"]
    if not isinstance(entries, list) or any(not isinstance(entry, dict) for entry in entries):
        raise ValueError("Formato inesperado em custom_emc.json")
    updated = {**original, "entries": [
        *(entry for entry in entries if entry.get("id") not in ids),
        *({"id": item, "emc": 0} for item in sorted(ids)),
    ]}
    if updated == original:
        return len(ids)

    handle = tempfile.NamedTemporaryFile(mode="w", dir=config.parent, encoding="utf-8", delete=False)
    temporary_path = Path(handle.name)
    try:
        with handle:
            json.dump(updated, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
        temporary_path.chmod(config.stat().st_mode)
        os.replace(temporary_path, config)
    finally:
        temporary_path.unlink(missing_ok=True)
    return len(ids)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", type=Path, help="Cópia descartável do perfil da Fase 20")
    parser.add_argument("jar", type=Path, help="JAR compilado do Ascension Core")
    args = parser.parse_args()
    profile = args.profile.resolve()
    marker = profile / "F20_DISPOSABLE"
    config = profile / "config" / "ProjectE" / "custom_emc.json"
    if not marker.is_file() or marker.is_symlink() or config.resolve() != config:
        parser.error("Use uma cópia marcada F20_DISPOSABLE sem links na configuração.")
    try:
        count = set_zero_emc(config, protected_items(args.jar))
    except (BadZipFile, ValueError, OSError, KeyError) as error:
        parser.exit(1, f"Falha ao proteger EMC: {error}\n")
    print(f"EMC zero confirmado na configuração para {count} IDs da Fase 20.")


if __name__ == "__main__":
    main()
