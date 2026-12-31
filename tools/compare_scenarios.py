"""Prova de preservação dos templates, contra uma revisão Git anterior à troca de cenários."""
from collections import Counter
import csv
import gzip
import json
import subprocess
import sys

from audit_scenarios import ROOT, CATALOG
from nbt_lib import _Reader, read_gzip_nbt
from structures_p12.tech_integration import columns


def original(base, filename):
    return subprocess.check_output(["git", "show", f"{base}:{filename}"], cwd=ROOT)


def positions(nbt):
    palette = nbt["palette"]
    return {tuple(b["pos"]): (palette[b["state"]], b.get("nbt")) for b in nbt["blocks"]}


def compare(base, filename, stats, baseline):
    path = ROOT / filename
    raw = original(base, filename)
    if raw == path.read_bytes():
        stats["intactos"] += 1
        return
    reader = _Reader(gzip.decompress(raw))
    root = reader.read(1)[0]
    reader.read_str()
    old, new = reader.read_payload(root), read_gzip_nbt(path)
    a, b = positions(old), positions(new)
    for data, grid in ((old, a), (new, b)):
        if len(grid) != len(data.pop("blocks")):
            raise ValueError(f"{filename}: posições duplicadas")
        data.pop("palette")
    if old != new:
        raise ValueError(f"{filename}: dimensões, entidades ou versão divergentes")
    planned = {(x, y + i, z): name for (x, y, z), _, stack in columns(path.stem) for i, name in enumerate(stack)}
    before = baseline.get(path.stem, {})
    for pos, (bid, _) in before.items():
        if a[pos][0]["Name"] != bid:
            raise ValueError(f"{filename} {pos}: inventário divergente")
    for pos in a.keys() | b.keys():
        state, tag = a.get(pos, ({}, None))
        dest, dest_tag = b.get(pos, ({}, None))
        name, after = state.get("Name"), dest.get("Name")
        if state == dest and tag == dest_tag:
            stats["iguais"] += 1
            if name in ("minecraft:chest", "minecraft:jigsaw") or name.endswith("_door"):
                stats[name if name.startswith("minecraft:") and not name.endswith("_door") else "portas"] += 1
            if tag and "LootTable" in tag:
                stats["loot"] += 1
            continue
        placement = pos in planned and planned[pos] == after and name in {"minecraft:air", "minecraft:water"}
        removal = (name in CATALOG and pos in before and before[pos][0] == name
                   and (after == before[pos][1] or (pos in planned and planned[pos] == after)))
        if tag or dest_tag or not (placement or removal):
            raise ValueError(f"{filename} {pos}: alteração fora do escopo {state} → {dest}")
        stats["alterados"] += 1
    stats["regenerados"] += 1


def main():
    base = sys.argv[1] if len(sys.argv) > 1 else "c135a3a"
    manifest = "pack/structures/manifest.json"
    old = json.loads(original(base, manifest))
    new = json.loads((ROOT / manifest).read_text(encoding="utf-8"))
    files = set()
    for data in (old, new):
        for row in data["worldgen_structures"]:
            row.pop("recoverable_equipment")
            row.pop("blocks_non_air")
            for part in row.get("templates", []):
                part.pop("blocks_non_air")
            files.update(t["nbt_file"] for t in row.get("templates", [row]))
            files.update(row.get("legacy_templates", []))
    if old != new:
        raise ValueError("Mudaram metadados além da contagem e dos recuperáveis")
    subprocess.run(["git", "diff", "--exit-code", "--stat", base, "--", "pack/structures/spacing.json",
                    "pack/kubejs/data/ascension/worldgen", "pack/kubejs/data/ascension/tags/worldgen",
                    "pack/kubejs/data/ascension/loot_table", "pack/kubejs/data/ascension/lithostitched"], cwd=ROOT, check=True)
    baseline = {}
    with (ROOT / "docs/cenarios/equipamentos.csv").open(encoding="utf-8-sig") as file:
        for row in csv.DictReader(file):
            if row["versao"] == "antes":
                pos = tuple(int(row[k]) for k in "xyz")
                prev = row["substrato_anterior"]
                baseline.setdefault(row["variante"], {})[pos] = (row["bloco"], None if prev == "ausente" else prev)
    stats = Counter()
    for filename in sorted(files):
        compare(base, filename, stats, baseline)
    print(dict(stats))


if __name__ == "__main__":
    main()
