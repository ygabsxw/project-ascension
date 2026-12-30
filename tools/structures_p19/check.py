"""Validação fora do jogo dos modelos da fase 19 (contrato, estados, circulação, apoio, salas).

    python tools/structures_p19/check.py                # todos os p19_ desta frente
    python tools/structures_p19/check.py p19_aether     # filtro por slug
    python tools/structures_p19/check.py --register     # registros globais em dist/p19/registro (prévia)

ERRO bloqueia a entrega. AVISO pede olhar a peça; nem todo aviso é defeito.
O teste offline não prova geração, recuperação, impressão ou operação.
"""
from __future__ import annotations

from collections import Counter, deque
import json
import os
from pathlib import Path
import re
import subprocess
import sys

if __name__ == "__main__" and not sys.flags.utf8_mode:
    sys.exit(subprocess.call([sys.executable, "-X", "utf8", *sys.argv], env=dict(os.environ, PYTHONUTF8="1")))

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

from f19 import catalog  # noqa: E402
from nbt_lib import read_gzip_nbt  # noqa: E402
from structures_p12 import jigsaw_preview as preview  # noqa: E402
from structures_p12 import portas  # noqa: E402
from structures_p12.vistoria import climbable, passable, walk_check  # noqa: E402
from structures_p19 import base  # noqa: E402

AIR = "minecraft:air"
N6 = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
# Beyond the contract: owner locks, mines, chunk loaders, multiblock parts and entities disguised as blocks.
BANNED = re.compile(r"^securitycraft:|:spatial_anchor$|:chunk_loader|_nuke|tiny_tnt|debug_|bounding_block|:belt$|"
                    r"^mekanism:creative|_connection$|:item_frame|underwater_mine|command_sub|^create:.*_wheel_structure|"
                    r"swivel_bearing_link|hangar_door_helper|:piston_head|^ae2:cable_bus$|copycat_catwalk|bug_crate|"
                    r"^immersiveengineering:(arc_furnace|crusher|excavator|bucket_wheel|diesel_generator|refinery|fermenter|"
                    r"squeezer|mixer|metal_press|assembler|bottling_machine|auto_workbench|coke_oven|blast_furnace|"
                    r"advanced_blast_furnace|alloy_smelter|silo|tank|lightning_rod|sawmill|radio_tower)$")
NEEDS_FLOOR = re.compile(r"(:rail|_rail|_carpet|:snow|_pressure_plate|:repeater|:comparator|:redstone_wire|flower_pot|:potted_.*|_door)$")
PLANTS = re.compile(r":(short_grass|fern|tall_grass|large_fern|poppy|dandelion|oxeye_daisy|cornflower|azure_bluet|allium|.*_sapling|.*_tulip)$")
SOILS = re.compile(r"dirt|grass_block|podzol|moss_block|farmland|:mud$|mycelium|rooted")
FALLS = re.compile(r":(sand|red_sand|gravel|suspicious_sand|suspicious_gravel|anvil|chipped_anvil|damaged_anvil|.*_concrete_powder)$")
LAMP = re.compile(r"light(?!_|ning)|lamp|lantern|torch|glowstone|shroomlight|froglight|candle|chandelier|end_rod|campfire|sconce|bulb|illuminant")


def load(m):
    n = read_gzip_nbt(ROOT / m["nbt_file"])
    pal = [(p["Name"], p.get("Properties", {})) for p in n["palette"]]
    return {tuple(b["pos"]): (*pal[b["state"]], b.get("nbt")) for b in n["blocks"]}, n["size"]


def components(solid):
    left, out = set(solid), []
    while left:
        start = left.pop()
        comp, queue = [start], deque([start])
        while queue:
            x, y, z = queue.popleft()
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        p = (x + dx, y + dy, z + dz)
                        if p in left:
                            left.discard(p)
                            comp.append(p)
                            queue.append(p)
        out.append(comp)
    return sorted(out, key=len, reverse=True)


def reach(cells, size):
    """Standable cells, and those reachable on foot from the model edges (iron doors as portas.py says)."""
    fechadas = portas.fechadas(cells)
    sx, sy, sz = size

    def name(p):
        v = cells.get(p)
        return v[0] if v else AIR

    def free(x, y, z):
        if y < 0:
            return False
        if not (0 <= x < sx and 0 <= z < sz) or y >= sy:
            return True
        return passable(name((x, y, z)))

    def low(x, y, z):  # slabs, stairs and snow can be stepped on without a jump
        return free(x, y, z)

    def stand(x, y, z):
        if not (free(x, y, z) and free(x, y + 1, z)):
            return False
        here, below = name((x, y, z)), name((x, y - 1, z))
        return y == 0 or not passable(below) or climbable(here) or climbable(below)

    spots = {(x, y, z) for x in range(sx) for z in range(sz) for y in range(sy) if stand(x, y, z)}
    seen = {p for p in spots if p[0] in (0, sx - 1) or p[2] in (0, sz - 1)} - set(fechadas)
    queue = deque(seen)
    while queue:
        x, y, z = queue.popleft()
        nxt = []
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = x + dx, z + dz
            if portas.barra(fechadas, (x, y, z), (a, y, b)):
                continue
            if (a, y, b) in spots:
                nxt.append((a, y, b))
            if (a, y + 1, b) in spots and free(x, y + 2, z):
                nxt.append((a, y + 1, b))
            if 0 <= a < sx and 0 <= b < sz and free(a, y, b) and free(a, y + 1, b):
                v = y
                while v > 0 and (a, v, b) not in spots and free(a, v, b):
                    v -= 1
                if (a, v, b) in spots:
                    nxt.append((a, v, b))
        for v in (y + 1, y - 1):
            if (x, v, z) in spots and (climbable(name((x, y, z))) or climbable(name((x, v, z)))):
                nxt.append((x, v, z))
        for p in nxt:
            if p not in seen:
                seen.add(p)
                queue.append(p)
    return spots, seen


def quality(m, cells, size):
    """Return (errors, warnings, metrics) for one template."""
    errors, warns = [], []
    natural = m["kind"] != "schematic"
    orbit = (m.get("placement") or {}).get("mode") == "orbit" or m.get("floating_ok")
    solid = {p for p, v in cells.items() if v[0] not in (AIR, "minecraft:cave_air", "minecraft:water", "minecraft:lava", "minecraft:jigsaw")}
    for name, count in Counter(v[0] for v in cells.values()).items():
        if BANNED.search(name):
            errors.append(f"bloco vetado {name} ×{count}")
    bad = Counter()
    for (x, y, z), (name, props, nbt) in cells.items():
        below = cells.get((x, y - 1, z), (AIR,))[0]
        if y and (x, y - 1, z) in cells:
            if NEEDS_FLOOR.search(name) and props.get("half") != "upper" and "trapdoor" not in name and passable(below) and below != name:
                bad[f"sem apoio {name}"] += 1
            if PLANTS.search(name) and props.get("half") != "upper" and not SOILS.search(below):
                bad[f"planta sem solo {name}"] += 1
            if FALLS.search(name) and passable(below):
                bad[f"cai {name}"] += 1
        if name.endswith("_door") and "sliding" not in name and props.get("half") == "lower" and cells.get((x, y + 1, z), (AIR,))[0] != name:
            bad[f"meia porta {name}"] += 1
        half = props.get("half")
        if {"lower", "upper"} == set(base.states().get(name, {}).get("half", ())):  # portas, plantas altas e máquinas de dois blocos
            pair = cells.get((x, y + (1 if half == "lower" else -1), z), (AIR, {}))
            if half is None or pair[0] != name or pair[1].get("half") == half:
                bad[f"meio bloco {name}"] += 1
        if name.endswith("_bed") and props.get("part") == "foot":
            dx, dz = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}[props["facing"]]
            if cells.get((x + dx, y, z + dz), (AIR,))[0] != name:
                bad[f"meia cama {name}"] += 1
    warns += [f"{t} ×{q}" for t, q in bad.items()]
    comps = components(solid)
    loose = [comp for comp in comps[1:] if min(p[1] for p in comp) > 0]
    if loose and not orbit:
        warns.append(f"{len(loose)} partes soltas, ex. {[(min(p), len(p)) for p in loose[:4]]}")
    if natural:
        n, unreachable = walk_check(cells, size)
        presos = walk_check(cells, size, livres=portas.FERRO)[1] if unreachable else []
        if presos:
            errors.append(f"baús sem acesso {presos}")
        if set(unreachable) - set(presos):
            errors.append(f"baús atrás de porta de ferro sem acionador {sorted(set(unreachable) - set(presos))}")
    # Rooms: covered standing area the player cannot reach, and covered area without furniture.
    spots, seen = reach(cells, size)
    roof = {}
    for x, y, z in solid:
        roof[(x, z)] = max(y, roof.get((x, z), -1))
    inside = {p for p in spots if roof.get((p[0], p[2]), -1) > p[1] + 1}
    shut = inside - seen
    pockets = []
    left = set(shut)
    while left:
        start = left.pop()
        comp, queue = {start}, deque([start])
        while queue:
            x, y, z = queue.popleft()
            for dx, dy, dz in N6:
                for v in (y + dy, y + dy + 1, y + dy - 1) if not dy else (y + dy,):
                    p = (x + dx, v, z + dz)
                    if p in left:
                        left.discard(p)
                        comp.add(p)
                        queue.append(p)
        if len(comp) >= 9:
            pockets.append((len(comp), min(comp)))
    if pockets:
        warns.append(f"{len(pockets)} áreas cobertas sem acesso a pé, ex. {sorted(pockets, reverse=True)[:5]}")
    lamps = sum(1 for v in cells.values() if LAMP.search(v[0].split(":")[1]))
    modded = sum(1 for p in solid if not cells[p][0].startswith("minecraft:"))
    metrics = dict(blocos=len(solid), modded=round(modded / max(1, len(solid)), 2), paleta=len({v[0] for v in cells.values()}),
                   interior=len(inside), alcance=round(1 - len(shut) / max(1, len(inside)), 2), luzes=lamps,
                   equip=sum(1 for v in cells.values() if v[0] in set(m["equipment"])),
                   baus=sum(1 for v in cells.values() if v[2] and "LootTable" in v[2]))
    return errors, warns, metrics


def registry():
    reg = {a: set(v) for a, v in catalog.read(catalog.OUT / "registry.json").items()}
    reg["item_mapping"] = catalog.read(catalog.OUT / "items.json")
    return reg, catalog.read(catalog.OUT / "states.json")


def run(filters=(), verbose=True):
    reg, states = registry()
    evidence = json.loads((catalog.OUT / "evidence.json").read_text(encoding="utf-8"))
    failed, records, confirm = [], {}, set()
    paths = [p for p in sorted(catalog.RECORDS.glob("p19_*.json")) if not p.stem.startswith("p19_link_")
             and (not filters or any(f in p.stem for f in filters))]
    for path in paths:
        m = catalog.read(path)
        slug = m["id"]
        errors, warns, metrics = [], [], {}
        try:
            catalog.inspect(m, reg, states)
            cells, size = load(m)
            errors, warns, metrics = quality(m, cells, size)
            confirm |= {b for b in m["materials"] if evidence.get(b) == "jar"}
            if m["kind"] == "natural":
                spec = catalog.registration(m)[catalog.DATA / f"worldgen/structure/{slug}.json"]
                for seed in (1, 2, 3):
                    preview._cache.clear()
                    r = preview.assemble("ascension:" + slug, seed, spec=spec)
                    n = sum(b != AIR for b, _ in r["blocks"].values())
                    if r["dangling"] or len(r["pieces"]) > 64 or n > 250000:
                        errors.append(f"montagem seed {seed}: {len(r['pieces'])} peças, {n} blocos, soltos {r['dangling'][:3]}")
                    metrics["montagem"] = f"{len(r['pieces'])}p/{n}"
        except Exception as exc:  # contract messages come as ValueError text
            if str(exc) == f"{slug} fixed" and m.get("dimension") == "minecraft:the_nether":
                # O modo "fixed" entra no catálogo com a branch fase19-integracao.
                warns.append("modo fixed: registro só é conferido depois do merge da integração")
            else:
                errors.append(f"{type(exc).__name__}: {exc}")
        records[slug] = dict(m, metrics=metrics)
        if errors:
            failed.append(slug)
        if verbose:
            print("ERRO " if errors else "OK   ", slug, "×".join(map(str, m.get("size", []))), json.dumps(metrics, ensure_ascii=False))
            for e in errors:
                print("      ERRO", e)
            for w in warns:
                print("      aviso", w)
    print(f"{len(paths) - len(failed)}/{len(paths)} aprovados, {len(confirm)} blocos a confirmar no registro do servidor")
    return failed, records, confirm


def register_preview():
    """Compile every record as the integrator would, but write the global files only under dist."""
    target = catalog.OUT / "registro"
    original = catalog.save

    def save(path, obj):
        path = Path(path)
        original(target / path.relative_to(catalog.DATA) if catalog.DATA in path.parents else path, obj)
    catalog.save = save
    try:
        return catalog.compile_records(write=True)
    finally:
        catalog.save = original


if __name__ == "__main__":
    if "--register" in sys.argv:
        register_preview()
    else:
        sys.exit(bool(run([a for a in sys.argv[1:] if not a.startswith("-")])[0]))
