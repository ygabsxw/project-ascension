"""Regressão nos NBT de mundo das 43 famílias da fase 16, inclusive as seis substituições."""
import json
import sys
from pathlib import Path

from nbt_lib import read_gzip_nbt

ROOT = Path(__file__).resolve().parents[1]
MAGIC = {"botania", "ars_nouveau", "occultism", "forbidden_arcanus", "naturesaura"}


def check_theme(sid, loc, name):
    namespace, block = name.split(":")
    if name == "ae2:drive" and sid != "abandoned_data_center":
        raise ValueError(f"{loc}: {name} fora do centro de dados")
    if namespace in MAGIC and not (loc.startswith("outer_planets_sanctuary_") or loc == "atlantis_temple_shrine"):
        raise ValueError(f"{loc}: {name} fora de um santuário")
    if namespace == "jurassicreborn" and block.startswith(("dna_", "fossil_", "embryo", "cleaning_")) and not sid.startswith("genesis_"):
        raise ValueError(f"{loc}: {name} fora da Genesis")


def main():
    rows = json.loads((ROOT / "pack/structures/manifest.json").read_text(encoding="utf-8"))
    for row in rows["worldgen_structures"][:43]:
        sid = row["id"].split(":")[1]
        if sys.argv[1:] and sid not in sys.argv[1:]:
            continue
        for part in row.get("templates", [row]):
            path = ROOT / part["nbt_file"]
            nbt = read_gzip_nbt(path)
            for state in nbt["palette"]:
                check_theme(sid, path.stem, state["Name"])
    print("Cenários conferidos.")


if __name__ == "__main__":
    main()
