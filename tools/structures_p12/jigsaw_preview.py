#!/usr/bin/env python3
"""Offline jigsaw assembler used to preview and check modular structures.

It follows the 1.21.1 rules that matter for rigid pieces: a parent jigsaw connects
to a child jigsaw whose name equals the parent's target and whose front faces the
opposite direction; the child is placed one block in front of the parent jigsaw;
bounding boxes may not overlap and must stay inside max_distance_from_center.
Pool weights, fallback pools and the depth limit are honoured. The real game uses
its own random source, so a preview shows one plausible layout, not the exact one.
"""
from __future__ import annotations

import json
import random
from pathlib import Path

from nbt_lib import read_gzip_nbt

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "pack/kubejs/data/ascension"
CW = {"north": "east", "east": "south", "south": "west", "west": "north", "up": "up", "down": "down"}
VEC = {"north": (0, 0, -1), "south": (0, 0, 1), "east": (1, 0, 0), "west": (-1, 0, 0), "up": (0, 1, 0), "down": (0, -1, 0)}
OPP = {"north": "south", "south": "north", "east": "west", "west": "east", "up": "down", "down": "up"}

_cache: dict[str, dict] = {}


def load_template(location: str) -> dict:
    if location not in _cache:
        nbt = read_gzip_nbt(DATA / "structure" / f"{location.split(':', 1)[1]}.nbt")
        palette = nbt["palette"]
        blocks, jigsaws, centro = [], [], None
        for b in nbt["blocks"]:
            entry = palette[b["state"]]
            name = entry["Name"]
            props = dict(entry.get("Properties", {}))
            x, y, z = b["pos"]
            if name == "minecraft:jigsaw":
                data = b.get("nbt", {})
                if data.get("name") == "ascension:centro":  # eixo de rotação, não liga peça; ver tools/f19/spacing.py
                    centro = (x, y, z)
                    name, _, rest = data["final_state"].partition("[")
                    blocks.append((x, y, z, name, dict(p.split("=") for p in rest[:-1].split(",")) if rest else {}))
                    continue
                jigsaws.append(dict(pos=(x, y, z), front=props.get("orientation", "north_up").split("_")[0],
                                    name=data.get("name", ""), target=data.get("target", ""),
                                    pool=data.get("pool", "minecraft:empty"),
                                    final=data.get("final_state", "minecraft:air"),
                                    priority=int(data.get("placement_priority", 0)),
                                    selection=int(data.get("selection_priority", 0))))
                continue
            blocks.append((x, y, z, name, props))
        _cache[location] = dict(size=tuple(nbt["size"]), blocks=blocks, jigsaws=jigsaws, centro=centro,
                                loot={b["nbt"]["LootTable"] for b in nbt["blocks"] if "LootTable" in b.get("nbt", {})},
                                containers={tuple(b["pos"]) for b in nbt["blocks"] if "LootTable" in b.get("nbt", {})},
                                tagged=sum("nbt" in b for b in nbt["blocks"]))
    return _cache[location]


def load_pool(pool: str) -> dict | None:
    if pool == "minecraft:empty":
        return None
    path = DATA / "worldgen/template_pool" / f"{pool.split(':', 1)[1]}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None


def rot_dir(d: str, r: int) -> str:
    for _ in range(r % 4):
        d = CW[d]
    return d


def rot_pos(x: int, z: int, sx: int, sz: int, r: int) -> tuple[int, int]:
    """Rotate a local position clockwise r times and keep it in the positive quadrant."""
    for _ in range(r % 4):
        x, z = sz - 1 - z, x
        sx, sz = sz, sx
    return x, z


def rot_props(props: dict, r: int) -> dict:
    if r % 4 == 0:
        return props
    out = dict(props)
    if out.get("facing") in CW:
        out["facing"] = rot_dir(out["facing"], r)
    if "axis" in out and r % 2 == 1 and out["axis"] in ("x", "z"):
        out["axis"] = "z" if out["axis"] == "x" else "x"
    sides = [s for s in ("north", "east", "south", "west") if s in props]
    if len(sides) == 4:
        for s in sides:
            out[rot_dir(s, r)] = props[s]
    shape = props.get("shape")
    if shape in ("east_west", "north_south", "xo", "zo") and r % 2:
        out["shape"] = {"east_west":"north_south", "north_south":"east_west", "xo":"zo", "zo":"xo"}[shape]
    elif shape and shape.startswith("ascending_"):
        out["shape"] = "ascending_" + rot_dir(shape[10:], r)
    elif shape in ("north_east", "north_west", "south_east", "south_west"):
        pair = [rot_dir(v, r) for v in shape.split("_")]
        out["shape"] = "_".join(sorted(pair, key=lambda v:v in ("east","west")))
    if "rotation" in out:
        out["rotation"] = str((int(out["rotation"]) + 4 * r) % 16)
    return out


class Piece:
    def __init__(self, location: str, rotation: int, origin: tuple[int, int, int], depth: int):
        self.location, self.rotation, self.origin, self.depth = location, rotation, origin, depth
        t = load_template(location)
        sx, sy, sz = t["size"]
        self.size = (sz, sy, sx) if rotation % 2 else (sx, sy, sz)
        ox, oy, oz = origin
        self.box = (ox, oy, oz, ox + self.size[0] - 1, oy + sy - 1, oz + self.size[2] - 1)

    def world(self, x, y, z):
        t = load_template(self.location)
        sx, _, sz = t["size"]
        rx, rz = rot_pos(x, z, sx, sz, self.rotation)
        return self.origin[0] + rx, self.origin[1] + y, self.origin[2] + rz

    def jigsaws(self):
        for j in load_template(self.location)["jigsaws"]:
            yield dict(j, wpos=self.world(*j["pos"]), wfront=rot_dir(j["front"], self.rotation))


def overlaps(a, b) -> bool:
    return not (a[3] < b[0] or b[3] < a[0] or a[4] < b[1] or b[4] < a[1] or a[5] < b[2] or b[5] < a[2])


def weighted_elements(pool_data: dict, rng: random.Random) -> list[str]:
    items = []
    for e in pool_data["elements"]:
        el = e["element"]
        if el.get("element_type") == "minecraft:empty_pool_element":
            continue
        items += [el["location"]] * int(e.get("weight", 1))
    rng.shuffle(items)
    return items


def assemble(structure_id: str, seed: int = 1, spec=None, blocks_too=True) -> dict:
    sid = structure_id.split(":", 1)[1]
    sdef = spec or json.loads((DATA / "worldgen/structure" / f"{sid}.json").read_text(encoding="utf-8"))
    rng = random.Random(seed)
    start_pool = load_pool(sdef["start_pool"])
    start_loc = weighted_elements(start_pool, rng)[0]
    root = Piece(start_loc, rng.randrange(4), (0, 0, 0), 0)
    cx, cz = (root.box[0] + root.box[3]) // 2, (root.box[2] + root.box[5]) // 2
    dist = sdef.get("max_distance_from_center", 80)
    limit = (cx - dist, -64, cz - dist, cx + dist, 400, cz + dist)
    max_depth = sdef["size"]
    pieces = [root]
    queue = [root]
    root.priority = 0
    dangling = []
    eixo = load_template(start_loc)["centro"]
    while queue:
        piece = queue.pop(queue.index(max(queue, key=lambda p: p.priority)))
        for j in sorted(piece.jigsaws(), key=lambda j: -j["selection"]):
            if j.get("used"):
                continue
            jx, jy, jz = j["wpos"]
            if piece.depth >= max_depth:
                continue
            fx, fy, fz = VEC[j["wfront"]]
            tx, ty, tz = jx + fx, jy + fy, jz + fz
            if any(p is not piece and p.box[0] <= tx <= p.box[3] and p.box[1] <= ty <= p.box[4]
                   and p.box[2] <= tz <= p.box[5] for p in pieces):
                # The slot is already covered by another piece, as happens when two sockets meet.
                continue
            pool = load_pool(j["pool"])
            if pool is None:
                continue
            candidates = weighted_elements(pool, rng)
            fallback = load_pool(pool.get("fallback", "minecraft:empty"))
            if fallback:
                candidates += weighted_elements(fallback, rng)
            placed = False
            for loc in dict.fromkeys(candidates):
                rotations = [0, 1, 2, 3]
                rng.shuffle(rotations)
                for r in rotations:
                    t = load_template(loc)
                    sx, _, sz = t["size"]
                    for k in t["jigsaws"]:
                        if k["name"] != j["target"] or rot_dir(k["front"], r) != OPP[j["wfront"]]:
                            continue
                        kx, kz = rot_pos(k["pos"][0], k["pos"][2], sx, sz, r)
                        origin = (tx - kx, ty - k["pos"][1], tz - kz)
                        child = Piece(loc, r, origin, piece.depth + 1)
                        b = child.box
                        if b[0] < limit[0] or b[2] < limit[2] or b[3] > limit[3] or b[5] > limit[5]:
                            continue
                        if any(overlaps(b, p.box) for p in pieces):
                            continue
                        pieces.append(child)
                        child.used_jigsaw = k["pos"]
                        child.priority = j["priority"]
                        queue.append(child)
                        placed = True
                        break
                    if placed:
                        break
                if placed:
                    break
            if not placed:
                dangling.append((piece.location, j["wpos"], j["target"]))
    # Merge into one block list, shifted to positive coordinates.
    minx = min(p.box[0] for p in pieces)
    miny = min(p.box[1] for p in pieces)
    minz = min(p.box[2] for p in pieces)
    maxx = max(p.box[3] for p in pieces)
    maxy = max(p.box[4] for p in pieces)
    maxz = max(p.box[5] for p in pieces)
    blocks = {}
    for p in pieces if blocks_too else ():
        t = load_template(p.location)
        for x, y, z, name, props in t["blocks"]:
            wx, wy, wz = p.world(x, y, z)
            blocks[(wx - minx, wy - miny, wz - minz)] = (name, rot_props(props, p.rotation))
    return dict(size=[maxx - minx + 1, maxy - miny + 1, maxz - minz + 1], blocks=blocks,
                pieces=[(p.location, p.rotation, p.depth) for p in pieces], dangling=dangling,
                boxes=[p.box for p in pieces], centro=eixo and root.world(*eixo)[::2])


if __name__ == "__main__":
    import sys
    result = assemble(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1)
    from collections import Counter
    print("size", result["size"], "pieces", len(result["pieces"]))
    print(Counter(loc for loc, _, _ in result["pieces"]).most_common())
    print("dangling", len(result["dangling"]))
