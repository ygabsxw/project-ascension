"""Compara as peças p19_ com o registro exportado por um servidor de verdade.

    python tools/structures_p19/real.py [filtro]     # relatório: blocos, propriedades, loot, biomas
    python tools/structures_p19/real.py --adopt      # troca o índice de JAR em dist/p19 pelo registro real
    python tools/structures_p19/real.py --registro PASTA   # copia f19_*.json de um servidor para dist/p19/real

Sai com erro se houver divergência ou se o registro for anterior ao corte dos módulos do Every Compat (CORTADOS).

O registro sai de tests/phase19/registry.js e fica em dist/p19/real/{registry,states,items}.json.
"""
from __future__ import annotations

from collections import defaultdict
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from nbt_lib import read_gzip_nbt  # noqa: E402

OUT = ROOT / "dist/p19"
DATA = ROOT / "pack/kubejs/data/ascension"
# Chipped, Rechiseled, Handcrafted e Another Furniture saíram do Every Compat: 82.360 blocos viraram 56.124.
CORTADOS = tuple(f"everycomp:{m}/" for m in ("ch", "rcd", "hc", "af"))


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def names(node):
    if isinstance(node, dict):
        if node.get("type") == "minecraft:item":
            yield node["name"]
        node = node.values()
    elif not isinstance(node, list):
        return
    for child in node:
        yield from names(child)


def ler(pasta, prefixo=""):
    """registry, states e items de uma pasta; recusa pasta incompleta e registro de antes do corte."""
    arquivos = [Path(pasta) / f"{prefixo}{n}.json" for n in ("registry", "states", "items")]
    faltam = [str(a) for a in arquivos if not a.is_file()]
    if faltam:
        sys.exit(f"registro incompleto, faltam {', '.join(faltam)}: use --registro com a pasta kubejs do servidor atual")
    reg, states, items = map(load, arquivos)
    if not states or any(b.startswith(CORTADOS) for b in states):
        sys.exit(f"registro antigo ou vazio ({len(states)} blocos), de antes do corte do Every Compat: use --registro com a pasta kubejs do servidor atual")
    return reg, states, items


def report(words=()):
    reg, states, _ = ler(OUT / "real")
    reg = {k: set(v) for k, v in reg.items()}
    chosen = lambda p: not words or any(w in p.name for w in words)  # noqa: E731
    bad = defaultdict(set)
    slugs = 0
    for path in [*DATA.glob("structure/p19_*.nbt"), *DATA.glob("structure/*_f19*.nbt"), *(ROOT / "pack/schematics").glob("ascension_p19_*.nbt")]:
        if "p19_link" in path.name or not chosen(path):
            continue
        slugs += 1
        for entry in read_gzip_nbt(path)["palette"]:
            name, props = entry["Name"], entry.get("Properties", {})
            if name not in states:
                bad[f"bloco {name}"].add(path.stem)
                continue
            for key, value in props.items():
                if key not in states[name]:
                    bad[f"propriedade {name}[{key}]"].add(path.stem)
                elif value not in states[name][key]:
                    bad[f"valor {name}[{key}={value}] aceita {states[name][key]}"].add(path.stem)
    for path in DATA.glob("loot_table/chests/p19_*.json"):  # cheap, always all
        for item in set(names(load(path))) - reg["minecraft:item"]:
            bad[f"loot {item}"].add(path.stem)
    for path in (ROOT / "pack/structures/f19").glob("p19_*.json"):
        m = load(path)
        for biome in set(m["biomes"]) - reg["minecraft:worldgen/biome"]:
            bad[f"bioma {biome}"].add(path.stem)
        if m["dimension"] not in reg["minecraft:dimension"]:
            bad[f"dimensão {m['dimension']}"].add(path.stem)
    for problem, where in sorted(bad.items()):
        print(problem[:170], "|", ", ".join(sorted(where))[:160])
    print(f"{slugs} modelos, {len(bad)} divergências com o registro real ({len(states)} blocos)")
    return bad


def dump(path, obj):
    fresh = path.with_suffix(".new")
    fresh.write_text(json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False), encoding="utf-8", newline="\n")
    os.replace(fresh, path)


def importar(pasta):
    dados = ler(pasta, "f19_")   # valida antes de trocar o que já existe
    (OUT / "real").mkdir(parents=True, exist_ok=True)
    for name, obj in zip(("registry", "states", "items"), dados):
        dump(OUT / f"real/{name}.json", obj)


def adopt():
    reg, states, items = ler(OUT / "real")
    blocks = load(OUT / "blocks.json")
    gone = [b for b in blocks if b not in states]
    for b in gone:
        del blocks[b]
    for b, spec in blocks.items():
        spec.update(states=states[b], item=items.get(b, "minecraft:air"), evidence="servidor")
    dump(OUT / "blocks.json", blocks)
    dump(OUT / "evidence.json", {b: "servidor" for b in states})
    for name, obj in (("registry", reg), ("states", states), ("items", items)):
        dump(OUT / f"{name}.json", obj)
    print(f"índice trocado: {len(states)} blocos reais, {len(gone)} do JAR não existem no servidor")
    print(" ".join(gone[:60]))


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--registro" in args:
        i = args.index("--registro")
        importar(args[i + 1])
        del args[i:i + 2]
    if "--adopt" in args:
        adopt()
    else:
        sys.exit(bool(report(args)))
