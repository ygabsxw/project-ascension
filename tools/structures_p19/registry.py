"""Índice local de blocos, estados, itens, biomas e dimensões da fase 19.

    python tools/structures_p19/registry.py            # reconstrói dist/p19/*.json
    python tools/structures_p19/registry.py find mekanism tank
    python tools/structures_p19/registry.py show create:shaft

Gera os mesmos três arquivos que o extrator do servidor (registry, states, items) e o
índice blocks.json usado por tools/f19/find.py. A origem é offline: JARs do lock,
relatório oficial de dados do Minecraft 1.21.1 e modelos já aceitos pelo servidor.

evidence.json classifica cada bloco:
  servidor  ID já presente em NBT publicado e conferido no dump do servidor da base;
  vanilla   relatório de dados do próprio jogo;
  jar       blockstate + nome, drop ou item no JAR do mod. Confirmar no registro.
Blocos que só têm arquivo de blockstate ficam fora do índice (caso navy_display_board).
O dump do servidor substitui estes arquivos na integração.
"""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import io
import json
from pathlib import Path
import re
import sys
from zipfile import BadZipFile, ZipFile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

OUT = ROOT / "dist/p19"
MODS = ROOT / "dist/0.9.1-core/client/mods"
REPORTS = OUT / "vanilla/out/reports"
H4 = ["north", "south", "east", "west"]
TF = ["true", "false"]
from registry_index import UNREGISTERED

# Published by earlier phases as absent from the live registry in spite of having assets.
ABSENT = {"dndecor:navy_display_board", "copycats:copycat_catwalk", "rocketnautics:fluid_hose",
          "jurassicreborn:bug_crate"}
FAMILIES = [
    ("_stairs", {"facing": H4, "half": ["top", "bottom"], "shape": ["straight", "inner_left", "inner_right", "outer_left", "outer_right"], "waterlogged": TF}),
    ("_slab", {"type": ["top", "bottom", "double"], "waterlogged": TF}),
    ("_wall", {**{d: ["none", "low", "tall"] for d in H4}, "up": TF, "waterlogged": TF}),
    ("_fence", {**{d: TF for d in H4}, "waterlogged": TF}),
    ("_pane", {**{d: TF for d in H4}, "waterlogged": TF}),
    ("_fence_gate", {"facing": H4, "in_wall": TF, "open": TF, "powered": TF}),
    ("_trapdoor", {"facing": H4, "half": ["top", "bottom"], "open": TF, "powered": TF, "waterlogged": TF}),
    ("_door", {"facing": H4, "half": ["lower", "upper"], "hinge": ["left", "right"], "open": TF, "powered": TF}),
    ("_leaves", {"distance": [str(i) for i in range(1, 8)], "persistent": TF, "waterlogged": TF}),
]
PAT = {
    "state": re.compile(r"^assets/([a-z0-9_.-]+)/blockstates/([a-z0-9_./-]+)\.json$"),
    "item": re.compile(r"^assets/([a-z0-9_.-]+)/models/item/([a-z0-9_./-]+)\.json$"),
    "drop": re.compile(r"^data/([a-z0-9_.-]+)/loot_tables?/blocks/([a-z0-9_./-]+)\.json$"),
    "biome": re.compile(r"^data/([a-z0-9_.-]+)/worldgen/biome/([a-z0-9_./-]+)\.json$"),
    "dimension": re.compile(r"^data/([a-z0-9_.-]+)/dimension/([a-z0-9_./-]+)\.json$"),
}
LANG = re.compile(r"^assets/[a-z0-9_.-]+/lang/en_us\.json$")


def dump(name, obj):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False), encoding="utf-8", newline="\n")


def read(name):
    return json.loads((OUT / name).read_text(encoding="utf-8"))


def published():
    """States of every template or plan published before this branch (accepted by the live registry)."""
    from nbt_lib import read_gzip_nbt
    out: dict[str, dict[str, set]] = {}
    paths = [*(ROOT / "pack/kubejs/data/ascension/structure").glob("*.nbt"), *(ROOT / "pack/schematics").glob("*.nbt")]
    for path in paths:
        if "p19_" in path.name and "p19_link_" not in path.name:
            continue
        for entry in read_gzip_nbt(path)["palette"]:
            props = out.setdefault(entry["Name"], {})
            for k, v in entry.get("Properties", {}).items():
                props.setdefault(k, set()).add(v)
    return out


def scan_jar(path):
    """Collect the evidence of one JAR (and its nested JARs)."""
    from block_states import parse_state
    found = {k: set() for k in PAT}
    states: dict[str, dict[str, set]] = {}
    named, items = set(), set()

    def scan(archive, depth=0):
        for name in archive.namelist():
            if name.startswith("META-INF/jarjar/") and name.endswith(".jar") and depth < 2:
                try:
                    with ZipFile(io.BytesIO(archive.read(name))) as inner:
                        scan(inner, depth + 1)
                except BadZipFile:
                    pass
                continue
            if LANG.match(name):
                try:
                    lang = json.loads(archive.read(name).decode("utf-8-sig"), strict=False)
                except ValueError:
                    continue
                for key in lang:
                    p = key.split(".")
                    if len(p) == 3 and p[0] == "block":
                        named.add(f"{p[1]}:{p[2]}")
                    elif len(p) == 3 and p[0] == "item":
                        items.add(f"{p[1]}:{p[2]}")
                continue
            for kind, pat in PAT.items():
                m = pat.match(name)
                if not m:
                    continue
                ident = f"{m[1]}:{m[2]}"
                found[kind].add(ident)
                if kind == "state":
                    try:
                        props = parse_state(json.loads(archive.read(name)))
                    except Exception:
                        props = {}
                    states[ident] = props
                break

    with ZipFile(path) as archive:
        scan(archive)
    return found, states, named, items


def build():
    found = {k: set() for k in PAT}
    states: dict[str, dict[str, set]] = {}
    named, items = set(), set()
    # Largest first keeps the four workers balanced.
    jars = sorted(MODS.glob("*.jar"), key=lambda p: -p.stat().st_size)
    with ProcessPoolExecutor(4) as pool:
        for f, st, n, i in pool.map(scan_jar, jars):
            for k in found:
                found[k] |= f[k]
            named |= n
            items |= i
            for ident, props in st.items():
                slot = states.setdefault(ident, {})
                for k, v in props.items():
                    slot.setdefault(k, set()).update(v)

    vanilla = json.loads((REPORTS / "blocks.json").read_text(encoding="utf-8"))
    vreg = json.loads((REPORTS / "registries.json").read_text(encoding="utf-8"))
    vitems = set(vreg["minecraft:item"]["entries"])
    seen = published()
    out_states, mapping, evidence = {}, {}, {}
    for b, spec in vanilla.items():
        out_states[b] = {k: list(v) for k, v in spec.get("properties", {}).items()}
        mapping[b] = b if b in vitems else "minecraft:air"
        evidence[b] = "vanilla"
    for b, props in states.items():
        if b.startswith("minecraft:") or b in ABSENT:
            continue
        if b not in seen and not (b in named or b in found["drop"] or b in found["item"]):
            continue
        props = {k: {str(x).lower() for x in v} for k, v in props.items()}  # multiparte usa booleano JSON
        props = {k: v | {"true", "false"} if v & {"true", "false"} else v for k, v in props.items()}
        for k, v in list(props.items()):
            if v <= {"true"} or v <= {"false"}:
                props[k] = set(TF)
        for suffix, extra in FAMILIES:
            if b.endswith(suffix) and any(k in props for k in extra) and not (suffix == "_door" and b.endswith("_trapdoor")):
                for k, v in extra.items():
                    if k in props or k in ("waterlogged", "powered", "in_wall", "distance", "persistent"):
                        props.setdefault(k, set()).update(v)
        for k, v in seen.get(b, {}).items():
            props.setdefault(k, set()).update(v)
        out_states[b] = {k: sorted(v) for k, v in sorted(props.items())}
        mapping[b] = b if (b in found["item"] or b in items or (b in named and b in found["drop"])) else "minecraft:air"
        evidence[b] = "servidor" if b in seen else "jar"
    for b, props in seen.items():  # dynamic blocks without JAR blockstate, already accepted by the server
        if b not in out_states:
            out_states[b] = {k: sorted(v) for k, v in props.items()}
            mapping[b] = b
            evidence[b] = "servidor"
    all_items = vitems | items | found["item"] | {b for b, i in mapping.items() if i != "minecraft:air"}
    all_items = {i for i in all_items if "/" not in i} - ABSENT - UNREGISTERED
    dims = found["dimension"] | {"minecraft:overworld", "minecraft:the_nether", "minecraft:the_end"}
    for n in (2, 3):
        dims |= set(json.loads((ROOT / f"docs/phase{n}-registry-summary.json").read_text(encoding="utf-8"))["dimensions"])
    dump("registry.json", {"minecraft:block": sorted(out_states), "minecraft:item": sorted(all_items),
                           "minecraft:worldgen/biome": sorted(found["biome"]), "minecraft:dimension": sorted(dims)})
    dump("states.json", out_states)
    dump("items.json", mapping)
    dump("evidence.json", evidence)
    from f19.catalog import policy, unsafe
    from f19.kit import roles
    dump("blocks.json", {b: dict(item=mapping[b], asset=True, roles=roles(b), states=s, evidence=evidence[b],
                                 restricted=bool(unsafe(b) or b in policy.LATE_GATED_ITEMS)) for b, s in out_states.items()})
    from collections import Counter
    print(len(out_states), "blocos", dict(Counter(evidence.values())), len(all_items), "itens", len(found["biome"]), "biomas", len(dims), "dimensões")


if __name__ == "__main__":
    if len(sys.argv) > 2:
        blocks = read("blocks.json")
        if sys.argv[1] == "show":
            for b in sys.argv[2:]:
                print(b, json.dumps(blocks.get(b), ensure_ascii=False))
        else:
            hits = [b for b in sorted(blocks) if all(t in b for t in sys.argv[2:])]
            print(len(hits), "blocos")
            for b in hits[:80]:
                i = blocks[b]
                print(b, "" if i["item"] == b else "→" + i["item"], i["evidence"], "RESTRITO" if i["restricted"] else "",
                      json.dumps(i["states"], separators=(",", ":")))
    else:
        build()
