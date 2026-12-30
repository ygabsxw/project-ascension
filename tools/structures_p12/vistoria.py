#!/usr/bin/env python3
"""Fast design loop for Phase 12 structures: build, check and photograph a subset.

    python3 tools/structures_p12/vistoria.py city_lot_school
    python3 tools/structures_p12/vistoria.py abandoned_modern_city --views iso top --cut 9 13
    python3 tools/structures_p12/vistoria.py ascension_modern_house --no-shots

For every template or schematic whose ID contains one of the filters it:
  1. runs the builder and writes the NBT and pools (so jigsaw previews stay current);
  2. checks block IDs and properties against the local blockstate cache;
  3. runs a walking test from the edges to every loot chest;
  4. renders PNG views with the offline visualizer in headless Chrome
     (dist/p12/shots/<id>__<view>.png).
Jigsaw structures are also assembled with jigsaw_preview and photographed whole.
The manifest is not touched: run tools/generate_structures.py for the final build.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools/visualizador"))

from nbt_lib import write_gzip_nbt  # noqa: E402
import block_states  # noqa: E402
from structures_p12 import portas  # noqa: E402

DATA = ROOT / "pack/kubejs/data/ascension"
SHOTS = ROOT / "dist/p12/shots"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

PASSABLE_WORDS = ("short_grass", "tall_grass", "fern", "flower", "sapling", "vine", "lichen",
                  "carpet", "snow", "rail", "pressure_plate", "button", "torch", "lever", "sign", "banner",
                  "redstone_wire", "cobweb", "ladder", "scaffolding", "_door", "fence_gate", "curtain", "rug",
                  "dandelion", "poppy", "orchid", "allium", "tulip", "daisy", "cornflower", "lily_of_the_valley",
                  "bush", "sprout", "dead_bush", "seagrass", "kelp", "glow_berries", "cave_vines", "roots",
                  "lupine", "hyssop", "fireweed", "clover", "moss_carpet", "leaf_litter", "coral_fan", "pickle",
                  "doormat", "door_mat", "trapdoor", "wheat", "carrots", "potatoes", "beetroots", "sugar_cane",
                  "cattail", "reed", "frogspawn", "pink_petals", "bladed", "shrub", "rope")
SOLID_WORDS = ("iron_trapdoor", "lantern", "lamp", "lightning_rod", "potted_", "flower_pot", "flowerpot",
               "flower_box", "leaves", "snow_block", "steel_scaffolding", "alu_scaffolding", "metal_trapdoor",
               "powder_snow", "hedge")


def to_props(p):
    return dict(p) if p else {}


def normalize(blocks):
    """Accept StructureCanvas.blocks or assembled dicts and return {(x,y,z): (name, props, nbt)}."""
    out = {}
    for pos, v in blocks.items():
        name, props = v[0], to_props(v[1])
        out[pos] = (name, props, v[2] if len(v) > 2 else None)
    return out


def passable(name: str) -> bool:
    short = name.split(":", 1)[1] if ":" in name else name
    if short in ("air", "cave_air", "water", "light", "structure_void"):
        return True
    if any(w in short for w in SOLID_WORDS):
        return False
    return any(w in short for w in PASSABLE_WORDS)


def climbable(name: str) -> bool:
    return any(w in name for w in ("ladder", "scaffolding", "vine", "water", "rope"))


def walk_check(blocks, size, livres=None):
    """(baús, inacessíveis). Porta de ferro sem acionador é parede; `livres` troca a lista liberada (ver portas.py)."""
    sx, sy, sz = size

    def name_at(x, y, z):
        v = blocks.get((x, y, z))
        return v[0] if v else "minecraft:air"

    def free(x, y, z):
        if not (0 <= x < sx and 0 <= z < sz) or y >= sy:
            return 0 <= y  # outside the template counts as open air
        if y < 0:
            return False
        return passable(name_at(x, y, z))

    def support(x, y, z):
        """Can a player stand with feet at y?"""
        if y <= 0:
            return True
        below = name_at(x, y - 1, z)
        here = name_at(x, y, z)
        return (not passable(below)) or climbable(here) or climbable(below)

    def ok(x, y, z):
        return free(x, y, z) and free(x, y + 1, z) and support(x, y, z)

    fechadas = portas.fechadas(blocks, livres)
    starts = set()
    for x in range(sx):
        for z in range(sz):
            if x in (0, sx - 1) or z in (0, sz - 1):
                for y in range(sy):
                    if ok(x, y, z) and (x, y, z) not in fechadas and (x, y + 1, z) not in fechadas:
                        starts.add((x, y, z))
    seen = set(starts)
    queue = deque(starts)
    while queue:
        x, y, z = queue.popleft()
        here = name_at(x, y, z)
        moves = []
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, nz = x + dx, z + dz
            if not (0 <= nx < sx and 0 <= nz < sz):
                continue
            for ny in (y, y + 1):
                if ny == y + 1 and not free(x, y + 2, z):
                    continue
                if ok(nx, ny, nz) and not portas.barra(fechadas, (x, y, z), (nx, ny, nz)):
                    moves.append((nx, ny, nz))
            # falling
            if not portas.barra(fechadas, (x, y, z), (nx, y, nz)) and free(nx, y, nz) and free(nx, y + 1, nz) and not support(nx, y, nz):
                ny = y
                while ny > 0 and not support(nx, ny, nz):
                    ny -= 1
                if ok(nx, ny, nz):
                    moves.append((nx, ny, nz))
        if climbable(here) or climbable(name_at(x, y + 1, z)):
            for ny in (y + 1, y - 1):
                if ok(x, ny, z) or (free(x, ny, z) and free(x, ny + 1, z) and climbable(name_at(x, ny, z))):
                    moves.append((x, ny, z))
        for m in moves:
            if m not in seen:
                seen.add(m)
                queue.append(m)
    chests = [(pos, v[2]) for pos, v in blocks.items() if v[2] and "LootTable" in v[2]]
    unreachable = []
    for (cx, cy, cz), _ in chests:
        hit = any((cx + dx, cy + dy, cz + dz) in seen for dx in range(-2, 3) for dz in range(-2, 3)
                  for dy in (-1, 0, 1) if abs(dx) + abs(dz) <= 2)
        if not hit:
            unreachable.append((cx, cy, cz))
    return len(chests), unreachable


def state_check(blocks, states, natural=True):
    from f19.catalog import unsafe, policy
    problems = {}
    for name, props, _ in blocks.values():
        if unsafe(name) or (natural and name in policy.LATE_GATED_ITEMS):
            key = f"bloco restrito {name}"
            problems[key] = problems.get(key, 0) + 1
        for p in block_states.check(name, props, states):
            problems[p] = problems.get(p, 0) + 1
    return problems


def specs():
    from structures_p12 import P12_SCHEMATIC_SPECS, P12_STRUCTURE_SPECS
    return P12_STRUCTURE_SPECS, P12_SCHEMATIC_SPECS


def write_pool(name, fallback, elements):
    data = {"name": f"ascension:{name}", "fallback": fallback, "elements": [
        {"weight": w, "element": {"element_type": "minecraft:single_pool_element", "location": f"ascension:{loc}",
                                  "projection": "rigid", "processors": "minecraft:empty"}} for loc, w in elements]}
    (DATA / "worldgen/template_pool" / f"{name}.json").write_text(json.dumps(data, indent=2) + "\n")


def screenshot(html: Path, ident: str, view: str, params: str, width=1400, height=1000):
    SHOTS.mkdir(parents=True, exist_ok=True)
    out = SHOTS / f"{ident.replace(':', '_')}__{view}.png"
    url = f"file://{html}#shot&id={ident}&{params}"
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    f"--user-data-dir=/tmp/chrome-p12-{abs(hash(ident)) % 9999}",
                    f"--window-size={width},{height}", "--virtual-time-budget=15000",
                    f"--screenshot={out}", url], capture_output=True, timeout=180, check=True)
    if not out.is_file():
        raise RuntimeError(f"Vista ausente: {out}")
    return out


VIEWS = {
    "iso": "a=-0.7&t=0.55",
    "iso2": "a=2.45&t=0.55",
    "iso3": "a=0.85&t=0.5",
    "iso4": "a=-2.3&t=0.5",
    "top": "a=0&t=1",
    "low": "a=-0.5&t=0.25",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("filters", nargs="*", default=[])
    ap.add_argument("--views", nargs="*", default=["iso", "iso2"])
    ap.add_argument("--cut", nargs="*", type=int, default=[], help="top-down floor plans at these layers")
    ap.add_argument("--zoom", type=float, default=1.0)
    ap.add_argument("--no-shots", action="store_true")
    ap.add_argument("--nowater", action="store_true")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--builder", nargs="*", default=[], help="module:function builders to inspect without a spec")
    a = ap.parse_args()

    from visualizador.build import item_from_blocks, write  # noqa: E402
    states = block_states.load()
    structures, schematics = specs()
    items, report = [], []
    for spec in structures:
        pools = [(spec["id"], "minecraft:empty", spec["elements"])]
        pools += [(n, p["fallback"], p["elements"]) for n, p in spec.get("extra_pools", {}).items()]
        spec_hit = any(f in spec["id"] for f in a.filters)
        for pool_name, fallback, elements in pools:
            for loc, weight, builder in elements:
                if not (spec_hit or any(f in loc for f in a.filters)):
                    continue
                c = builder()
                write_gzip_nbt(DATA / "structure" / f"{loc}.nbt", c.to_nbt())
                blocks = normalize(c.blocks)
                n, bad = walk_check(blocks, (c.sx, c.sy, c.sz))
                report.append((loc, (c.sx, c.sy, c.sz), len([b for b in blocks.values() if b[0] != "minecraft:air"]),
                               n, bad, state_check(blocks, states)))
                items.append(item_from_blocks({p: (v[0], v[1]) for p, v in blocks.items()}, [c.sx, c.sy, c.sz],
                                              f"ascension:{loc}", loc, "Peça"))
            if spec_hit:
                write_pool(pool_name, fallback, [(l, w) for l, w, _ in elements])
        if spec_hit and spec.get("extra_pools"):
            from structures_p12 import jigsaw_preview
            jigsaw_preview._cache.clear()
            result = jigsaw_preview.assemble(f"ascension:{spec['id']}", a.seed)
            blocks = {p: (n, pr, None) for p, (n, pr) in result["blocks"].items()}
            print(f"[jigsaw] {spec['id']}: {len(result['pieces'])} peças, tamanho {result['size']}, "
                  f"{len(result['dangling'])} encaixes sem peça")
            from collections import Counter
            print("         ", dict(Counter(l.split(':')[1] for l, _, _ in result["pieces"])))
            items.append(item_from_blocks({p: (v[0], v[1]) for p, v in blocks.items()}, result["size"],
                                          f"ascension:{spec['id']}", spec["id"] + " (montagem)", "Montagem"))
    import importlib
    for ref in a.builder:
        mod, fn = ref.split(":")
        c = getattr(importlib.import_module(mod), fn)()
        blocks = normalize(c.blocks)
        n, bad = walk_check(blocks, (c.sx, c.sy, c.sz))
        report.append((fn, (c.sx, c.sy, c.sz), len(blocks), n, bad, state_check(blocks, states)))
        items.append(item_from_blocks({p: (v[0], v[1]) for p, v in blocks.items()}, [c.sx, c.sy, c.sz], fn, fn, "Teste"))
    for sc_id, title, _desc, _kind, builder in schematics:
        if not any(f in sc_id for f in a.filters):
            continue
        c = builder()
        write_gzip_nbt(ROOT / "pack/schematics" / f"{sc_id}.nbt", c.to_nbt())
        blocks = normalize(c.blocks)
        n, bad = walk_check(blocks, (c.sx, c.sy, c.sz))
        report.append((sc_id, (c.sx, c.sy, c.sz), len(blocks), n, bad, state_check(blocks, states, natural=False)))
        items.append(item_from_blocks({p: (v[0], v[1]) for p, v in blocks.items()}, [c.sx, c.sy, c.sz],
                                      sc_id, title, "Schematic"))

    for loc, size, count, chests, bad, problems in report:
        flag = "OK " if not bad and not problems else "!! "
        print(f"{flag}{loc}: {size[0]}x{size[1]}x{size[2]}, {count} blocos, baús {chests - len(bad)}/{chests} acessíveis"
              + (f", inacessíveis {bad[:6]}" if bad else ""))
        for p, k in sorted(problems.items())[:12]:
            print(f"     estado: {p} ×{k}")
    if a.no_shots or not items:
        return
    import os
    html = ROOT / f"dist/p12/inspect_{os.getpid()}.html"
    write(items, html)
    extra = f"&z={a.zoom}" + ("&nowater" if a.nowater else "")
    for it in items:
        for v in a.views:
            print(screenshot(html, it["id"], v, VIEWS[v] + extra).relative_to(ROOT))
        for y in a.cut:
            print(screenshot(html, it["id"], f"cut{y}", f"a=-0.35&t=0.95&h={y}&z={1.5 * a.zoom}" + ("&nowater" if a.nowater else "")).relative_to(ROOT))
    html.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
