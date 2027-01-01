#!/usr/bin/env python3
"""Aplica automaticamente as trocas de blocos definidas em tools/structure_progression_rules.json.

Passo pós-gerador determinístico e idempotente (segunda execução não altera nenhum arquivo):
  - lê todas as estruturas de worldgen e regras de tools/structure_progression_rules.json;
  - pula estruturas em temporary_excluded_structures (exibindo aviso visível);
  - troca blocos acima da etapa permitida ou acima de max_count_per_structure pelo substituto;
  - preserva propriedades válidas de orientação do substituto (facing, axis, waterlogged, etc.),
    aplica padrões desligados seguros e remove o BlockEntity (nbt) da máquina trocada;
  - preserva intactos baús, barris, LootTable, portas, jigsaws, entidades, size, DataVersion
    e contagem total de blocos;
  - mantém pack/structures/manifest.json e pack/structures/f19/*.json sincronizados.

Uso:
    python tools/apply_structure_progression.py
    python tools/apply_structure_progression.py --dry-run
    python tools/apply_structure_progression.py --include-excluded
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures
import gzip
import json
from pathlib import Path
import struct
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from audit_structure_progression import (
    DEFAULT_RULES,
    F19_DIR,
    MANIFEST_PATH,
    STRUCT_DIR,
    is_structure_allowed,
    load_worldgen_index,
    resolve_barrel_tables,
    resolve_rule,
    structure_cap_for,
)
from nbt_lib import (
    TAG_BYTE,
    TAG_BYTE_ARRAY,
    TAG_COMPOUND,
    TAG_DOUBLE,
    TAG_END,
    TAG_FLOAT,
    TAG_INT,
    TAG_INT_ARRAY,
    TAG_LIST,
    TAG_LONG,
    TAG_LONG_ARRAY,
    TAG_SHORT,
    TAG_STRING,
    NbtTag,
    nbt_compound,
    nbt_int,
    nbt_list,
    nbt_string,
)
from structures_p12.tech_integration import RECOVERABLE_NS

# Fallback specs (verified against Core 1.21.1 server dist/p19/states.json) so the script works
# identically even in a clean git checkout without dist/.
EMBEDDED_SUBSTITUTE_SPECS: dict[str, dict[str, list[str]]] = {
    "ad_astra:iron_panel": {},
    "ad_astra:moon_stone": {},
    "ad_astra:steel_factory_block": {},
    "ad_astra:steel_plating": {},
    "ad_astra:vent": {},
    "aether:carved_stone": {},
    "computercraft:computer_normal": {
        "facing": ["north", "south", "west", "east"],
        "state": ["off", "on", "blinking"],
    },
    "computercraft:monitor_normal": {
        "facing": ["north", "south", "west", "east"],
        "orientation": ["up", "down", "north"],
        "state": ["none", "l", "r", "lr", "u", "d", "ud", "rd", "ld", "ru", "lu", "lrd", "rud", "lud", "lru", "lrud"],
    },
    "create:andesite_casing": {},
    "create:copper_casing": {},
    "create:industrial_iron_block": {},
    "create:large_cogwheel": {
        "axis": ["x", "y", "z"],
        "waterlogged": ["true", "false"],
    },
    "createdeco:industrial_iron_hull": {
        "facing": ["north", "east", "south", "west", "up", "down"],
    },
    "factory_blocks:bcircuit": {},
    "factory_blocks:cables": {},
    "factory_blocks:engineer": {},
    "factory_blocks:exhaust": {},
    "factory_blocks:factory": {},
    "factory_blocks:fan_side": {},
    "factory_blocks:gcircuit": {},
    "factory_blocks:gears": {},
    "factory_blocks:grate": {},
    "factory_blocks:grinder": {},
    "factory_blocks:large_pipes": {},
    "factory_blocks:large_plating": {},
    "factory_blocks:megacell": {},
    "factory_blocks:metalbox": {},
    "factory_blocks:old_vents": {},
    "factory_blocks:piping": {},
    "factory_blocks:sturdy": {},
    "factory_blocks:vent": {},
    "factory_blocks:wgpanel": {},
    "immersiveengineering:clinker_brick": {},
    "immersiveengineering:sheetmetal_aluminum": {},
    "immersiveengineering:sheetmetal_colored_blue": {},
    "immersiveengineering:sheetmetal_colored_brown": {},
    "immersiveengineering:sheetmetal_colored_cyan": {},
    "immersiveengineering:sheetmetal_colored_gray": {},
    "immersiveengineering:sheetmetal_colored_green": {},
    "immersiveengineering:sheetmetal_colored_light_blue": {},
    "immersiveengineering:sheetmetal_colored_orange": {},
    "immersiveengineering:sheetmetal_colored_red": {},
    "immersiveengineering:sheetmetal_colored_white": {},
    "immersiveengineering:sheetmetal_colored_yellow": {},
    "immersiveengineering:sheetmetal_steel": {},
    "immersiveengineering:slab_sheetmetal_colored_blue": {
        "type": ["top", "bottom", "double"],
        "waterlogged": ["true", "false"],
    },
    "jurassicreborn:corrugated_steel": {},
    "minecraft:air": {},
    "minecraft:basalt": {"axis": ["x", "y", "z"]},
    "minecraft:blackstone": {},
    "minecraft:blast_furnace": {
        "facing": ["north", "south", "west", "east"],
        "lit": ["true", "false"],
    },
    "minecraft:cartography_table": {},
    "minecraft:chiseled_stone_bricks": {},
    "minecraft:cut_copper": {},
    "minecraft:daylight_detector": {
        "inverted": ["true", "false"],
        "power": [str(i) for i in range(16)],
    },
    "minecraft:nether_bricks": {},
    "minecraft:tuff": {},
    "minecraft:waxed_cut_copper": {},
    "minecraft:yellow_terracotta": {},
    "refurbished_furniture:computer": {
        "facing": ["north", "south", "west", "east"],
        "powered": ["true", "false"],
    },
    "tfmg:industrial_pipe": {"concretelogged": ["true", "false"]},
}

# Safe static defaults for properties when a substitute has them and the original block did not.
SAFE_PROP_DEFAULTS: dict[str, str] = {
    "facing": "north",
    "axis": "y",
    "type": "bottom",
    "orientation": "north",
    "lit": "false",
    "powered": "false",
    "waterlogged": "false",
    "concretelogged": "false",
    "inverted": "false",
    "power": "0",
    "state": "off",
}


class _TypedReader:
    __slots__ = ("data", "pos")

    def __init__(self, data: bytes):
        self.data = data
        self.pos = 0

    def read(self, n: int) -> bytes:
        chunk = self.data[self.pos : self.pos + n]
        if len(chunk) != n:
            raise EOFError("Unexpected EOF in NBT stream")
        self.pos += n
        return chunk

    def read_str(self) -> str:
        length = struct.unpack(">H", self.read(2))[0]
        return self.read(length).decode("utf-8")

    def read_tag(self, t: int) -> NbtTag:
        if t == TAG_BYTE:
            return NbtTag(t, struct.unpack(">b", self.read(1))[0])
        if t == TAG_SHORT:
            return NbtTag(t, struct.unpack(">h", self.read(2))[0])
        if t == TAG_INT:
            return NbtTag(t, struct.unpack(">i", self.read(4))[0])
        if t == TAG_LONG:
            return NbtTag(t, struct.unpack(">q", self.read(8))[0])
        if t == TAG_FLOAT:
            return NbtTag(t, struct.unpack(">f", self.read(4))[0])
        if t == TAG_DOUBLE:
            return NbtTag(t, struct.unpack(">d", self.read(8))[0])
        if t == TAG_BYTE_ARRAY:
            n = struct.unpack(">i", self.read(4))[0]
            return NbtTag(t, self.read(n))
        if t == TAG_STRING:
            return NbtTag(t, self.read_str())
        if t == TAG_LIST:
            et, n = struct.unpack(">bi", self.read(5))
            return NbtTag(t, [self.read_tag(et) for _ in range(n)], et)
        if t == TAG_COMPOUND:
            out: dict[str, NbtTag] = {}
            while True:
                ct = self.read(1)[0]
                if ct == TAG_END:
                    break
                name = self.read_str()
                out[name] = self.read_tag(ct)
            return NbtTag(t, out)
        if t == TAG_INT_ARRAY:
            n = struct.unpack(">i", self.read(4))[0]
            return NbtTag(t, list(struct.unpack(f">{n}i", self.read(4 * n))))
        if t == TAG_LONG_ARRAY:
            n = struct.unpack(">i", self.read(4))[0]
            return NbtTag(t, list(struct.unpack(f">{n}q", self.read(8 * n))))
        raise ValueError(f"Unknown NBT tag type {t}")


def _write_str(buf: bytearray, s: str):
    raw = s.encode("utf-8")
    buf.extend(struct.pack(">H", len(raw)))
    buf.extend(raw)


def _write_typed_payload(buf: bytearray, tag: NbtTag):
    t, v = tag.tag_type, tag.value
    if t == TAG_BYTE:
        buf.extend(struct.pack(">b", v))
    elif t == TAG_SHORT:
        buf.extend(struct.pack(">h", v))
    elif t == TAG_INT:
        buf.extend(struct.pack(">i", v))
    elif t == TAG_LONG:
        buf.extend(struct.pack(">q", v))
    elif t == TAG_FLOAT:
        buf.extend(struct.pack(">f", v))
    elif t == TAG_DOUBLE:
        buf.extend(struct.pack(">d", v))
    elif t == TAG_BYTE_ARRAY:
        buf.extend(struct.pack(">i", len(v)))
        buf.extend(v)
    elif t == TAG_STRING:
        _write_str(buf, v)
    elif t == TAG_LIST:
        et = tag.elem_type if v else TAG_END
        buf.extend(struct.pack(">bi", et, len(v)))
        for item in v:
            _write_typed_payload(buf, item)
    elif t == TAG_COMPOUND:
        for k, child in v.items():
            buf.append(child.tag_type)
            _write_str(buf, k)
            _write_typed_payload(buf, child)
        buf.append(TAG_END)
    elif t == TAG_INT_ARRAY:
        buf.extend(struct.pack(f">i{len(v)}i", len(v), *v))
    elif t == TAG_LONG_ARRAY:
        buf.extend(struct.pack(f">i{len(v)}q", len(v), *v))
    else:
        raise ValueError(f"Unsupported NBT tag type: {t}")


def read_gzip_nbt_typed(path: Path) -> NbtTag:
    raw = gzip.decompress(path.read_bytes())
    r = _TypedReader(raw)
    root_type = r.read(1)[0]
    if root_type != TAG_COMPOUND:
        raise ValueError(f"Expected root TAG_Compound, got {root_type}")
    _ = r.read_str()
    return r.read_tag(TAG_COMPOUND)


def write_gzip_nbt_typed(path: Path, root: NbtTag):
    buf = bytearray()
    buf.append(TAG_COMPOUND)
    _write_str(buf, "")
    _write_typed_payload(buf, root)
    with path.open("wb") as fh:
        with gzip.GzipFile(filename="", mode="wb", fileobj=fh, mtime=0) as gz:
            gz.write(bytes(buf))


def load_state_specs() -> dict[str, dict[str, list[str]]]:
    specs = dict(EMBEDDED_SUBSTITUTE_SPECS)
    for cand in (ROOT / "dist/p19/states.json", ROOT / "dist/p12/blockstates.json"):
        if cand.is_file():
            loaded = json.loads(cand.read_text(encoding="utf-8"))
            specs.update(loaded)
            break
    return specs


def build_substitute_props(sub_block: str, old_props: dict[str, str], state_specs: dict) -> dict[str, str]:
    spec = state_specs.get(sub_block, {})
    if not spec:
        return {}
    out: dict[str, str] = {}
    for prop, allowed in sorted(spec.items()):
        if prop in old_props and old_props[prop] in allowed:
            out[prop] = old_props[prop]
        elif prop == "axis" and "facing" in old_props:
            f = old_props["facing"]
            mapped = "z" if f in ("north", "south") else ("x" if f in ("east", "west") else "y")
            if mapped in allowed:
                out[prop] = mapped
        elif prop == "state" and "none" in allowed:
            out[prop] = "none"
        elif prop in SAFE_PROP_DEFAULTS and SAFE_PROP_DEFAULTS[prop] in allowed:
            out[prop] = SAFE_PROP_DEFAULTS[prop]
        elif allowed:
            out[prop] = allowed[0]
    return out


def palette_key(name: str, props: dict[str, str]) -> tuple[str, tuple[tuple[str, str], ...]]:
    return (name, tuple(sorted((str(k), str(v)) for k, v in props.items())))


def extract_palette(root: NbtTag) -> list[tuple[str, dict[str, str]]]:
    out = []
    for ptag in root.value["palette"].value:
        d = ptag.value
        name = d["Name"].value
        props = {k: v.value for k, v in d["Properties"].value.items()} if "Properties" in d else {}
        out.append((name, props))
    return out


_BARREL_OPEN_HINTS = (
    "air", "void", "water", "torch", "lantern", "carpet", "button", "lever",
    "rail", "ladder", "chain", "bars", "pane", "fence", "trapdoor", "door",
    "slab", "stairs", "sign", "banner", "wire", "cable", "pipe", "rod",
    "grate", "catwalk", "railing", "scaffolding", "pressure_plate", "vine",
    "grass", "flower", "candle", "snow", "cobweb", "glass",
)
_BARREL_PARTIAL_BLOCKS = {
    "cluttered:cardboard_box_open",
    "another_furniture:birch_shelf",
    "another_furniture:oak_shelf",
    "another_furniture:spruce_shelf",
    "supplementaries:sack",
    "minecraft:chest",
    "minecraft:trapped_chest",
    "minecraft:cauldron",
    "minecraft:grindstone",
}


def _is_non_sealing_neighbor(bname: str | None) -> bool:
    if bname is None or bname in _BARREL_PARTIAL_BLOCKS:
        return True
    short = bname.split(":", 1)[-1]
    return any(h in short for h in _BARREL_OPEN_HINTS)


def _select_spaced_barrels(
    empty_barrels: list[tuple[tuple[int, int, int], bool]],
    filled_positions: list[tuple[int, int, int]],
    budget: int,
) -> set[tuple[int, int, int]]:
    """Seleciona deterministicamente até `budget` barris vazios bem distribuídos no espaço."""
    if budget <= 0 or not empty_barrels:
        return set()
    if len(empty_barrels) <= budget:
        return {pos for pos, _ in empty_barrels}

    # Prioriza barris acessíveis (não selados nas 6 faces) antes dos selados
    open_cands = sorted([pos for pos, sealed in empty_barrels if not sealed], key=lambda p: (p[1], p[0], p[2]))
    sealed_cands = sorted([pos for pos, sealed in empty_barrels if sealed], key=lambda p: (p[1], p[0], p[2]))
    chosen: list[tuple[int, int, int]] = []
    anchors: list[tuple[int, int, int]] = list(filled_positions)

    def pick_from(pool: list[tuple[int, int, int]]):
        remaining = list(pool)
        while remaining and len(chosen) < budget:
            if not anchors:
                nxt = remaining.pop(0)
            else:
                best_idx = 0
                best_dist = -1
                for idx, cand in enumerate(remaining):
                    dmin = min(
                        (cand[0] - a[0]) ** 2 + (cand[1] - a[1]) ** 2 + (cand[2] - a[2]) ** 2
                        for a in anchors
                    )
                    if dmin > best_dist:
                        best_dist = dmin
                        best_idx = idx
                nxt = remaining.pop(best_idx)
            chosen.append(nxt)
            anchors.append(nxt)

    pick_from(open_cands)
    if len(chosen) < budget:
        pick_from(sealed_cands)
    return set(chosen)


BARREL_TABLE_PREFIX = "ascension:barrels/"


def _scan_nbt_worker(args: tuple[str, dict]):
    path_str, rules = args
    nf = Path(path_str)
    root = read_gzip_nbt_typed(nf)
    pal = extract_palette(root)
    relevant = set()
    for bname, _ in pal:
        r = resolve_rule(bname, rules)
        if r and r.get("action") != "MANTER":
            relevant.add(bname)
    links: set[str] = set()
    pos_map: dict[str, list[tuple[int, int, int]]] = collections.defaultdict(list)
    fixed_counts: collections.Counter[str] = collections.Counter()
    non_air = 0
    rec_blocks: set[str] = set()
    has_barrel = any(bn == "minecraft:barrel" for bn, _ in pal)
    pos_to_name: dict[tuple[int, int, int], str] = {}
    empty_barrel_positions: list[tuple[int, int, int]] = []
    filled_barrel_positions: list[tuple[int, int, int]] = []
    barrel_tables: set[str] = set()
    size_tag = root.value.get("size")
    size = tuple(x.value for x in size_tag.value) if size_tag else (0, 0, 0)

    for btag in root.value["blocks"].value:
        bd = btag.value
        bname = pal[bd["state"].value][0]
        pos = tuple(x.value for x in bd["pos"].value)
        if has_barrel:
            pos_to_name[pos] = bname
        if bname not in ("minecraft:air", "minecraft:cave_air", "minecraft:structure_void"):
            non_air += 1
            if bname.partition(":")[0] in RECOVERABLE_NS or bname == "create:track_signal":
                rec_blocks.add(bname)
        if bname == "minecraft:barrel":
            bnbt = bd["nbt"].value if "nbt" in bd else {}
            has_lt = "LootTable" in bnbt and bool(bnbt["LootTable"].value)
            has_items = "Items" in bnbt and len(bnbt["Items"].value) > 0
            if has_lt and bnbt["LootTable"].value.startswith(BARREL_TABLE_PREFIX):
                barrel_tables.add(bnbt["LootTable"].value)
            if has_lt or has_items:
                filled_barrel_positions.append(pos)
            else:
                empty_barrel_positions.append(pos)
        if bname == "minecraft:jigsaw" and "nbt" in bd:
            nd = bd["nbt"].value
            if "pool" in nd and nd["pool"].value != "minecraft:empty":
                links.add(nd["pool"].value)
            if "final_state" in nd:
                fs = nd["final_state"].value.partition("[")[0]
                if fs and fs not in ("minecraft:air", "minecraft:structure_void", "minecraft:cave_air"):
                    fixed_counts[fs] += 1
        if bname in relevant:
            pos_map[bname].append(pos)

    empty_barrels_info: list[tuple[tuple[int, int, int], bool]] = []
    for pos in empty_barrel_positions:
        x, y, z = pos
        sealed = True
        for dx, dy, dz in ((0, 1, 0), (0, -1, 0), (0, 0, -1), (0, 0, 1), (1, 0, 0), (-1, 0, 0)):
            nx, ny, nz = x + dx, y + dy, z + dz
            if 0 <= nx < size[0] and 0 <= ny < size[1] and 0 <= nz < size[2]:
                nb = pos_to_name.get((nx, ny, nz), "minecraft:air")
            else:
                nb = None
            if _is_non_sealing_neighbor(nb):
                sealed = False
                break
        empty_barrels_info.append((pos, sealed))

    return (
        nf.stem,
        sorted(links),
        dict(pos_map),
        dict(fixed_counts),
        non_air,
        sorted(rec_blocks),
        empty_barrels_info,
        filled_barrel_positions,
        sorted(barrel_tables),
    )


def _apply_nbt_worker(args: tuple[str, dict, dict, dict, bool]):
    path_str, pos_changes, barrel_loot_plan, state_specs, dry_run = args
    path = Path(path_str)
    stem = path.stem
    root = read_gzip_nbt_typed(path)
    old_pal = extract_palette(root)
    old_blocks = root.value["blocks"].value

    old_total_blocks = len(old_blocks)
    old_non_air = 0
    old_protected: dict[tuple[int, int, int], tuple[str, dict[str, str], str | None]] = {}

    for btag in old_blocks:
        bd = btag.value
        pos = tuple(x.value for x in bd["pos"].value)
        bname, bprops = old_pal[bd["state"].value]
        if bname not in ("minecraft:air", "minecraft:cave_air", "minecraft:structure_void"):
            old_non_air += 1
        if bname in ("minecraft:chest", "minecraft:barrel", "minecraft:trapped_chest", "minecraft:jigsaw") or bname.endswith("_door"):
            lt = None
            if "nbt" in bd and "LootTable" in bd["nbt"].value:
                lt = bd["nbt"].value["LootTable"].value
            old_protected[pos] = (bname, bprops, lt)

    new_pal_index: dict[tuple[str, tuple[tuple[str, str], ...]], int] = {}
    new_pal_tags: list[NbtTag] = []
    new_blocks_tags: list[NbtTag] = []
    counts_after: collections.Counter[str] = collections.Counter()
    new_protected: dict[tuple[int, int, int], tuple[str, dict[str, str], str | None]] = {}
    changed_here = 0
    barrels_here = 0
    barrels_by_table: collections.Counter[str] = collections.Counter()
    replaced_block: collections.Counter[str] = collections.Counter()
    replaced_pair: collections.Counter[tuple[str, str]] = collections.Counter()

    def intern_state(name: str, props: dict[str, str]) -> int:
        key = palette_key(name, props)
        if key not in new_pal_index:
            new_pal_index[key] = len(new_pal_tags)
            entry: dict[str, NbtTag] = {"Name": nbt_string(name)}
            if props:
                entry["Properties"] = nbt_compound({k: nbt_string(v) for k, v in sorted(props.items())})
            new_pal_tags.append(nbt_compound(entry))
        return new_pal_index[key]

    for btag in old_blocks:
        bd = btag.value
        pos = tuple(x.value for x in bd["pos"].value)
        bname, bprops = old_pal[bd["state"].value]

        if pos in pos_changes:
            expected_old, sub_block = pos_changes[pos]
            assert bname == expected_old, f"{stem} {pos}: esperava {expected_old}, achou {bname}"
            new_props = build_substitute_props(sub_block, bprops, state_specs)
            st_idx = intern_state(sub_block, new_props)
            new_bd: dict[str, NbtTag] = {
                "pos": bd["pos"],
                "state": nbt_int(st_idx),
            }
            new_blocks_tags.append(nbt_compound(new_bd))
            changed_here += 1
            replaced_block[bname] += 1
            replaced_pair[(bname, sub_block)] += 1
            final_name, final_props = sub_block, new_props
            final_lt = None
        elif pos in barrel_loot_plan:
            assert bname == "minecraft:barrel", f"{stem} {pos}: esperava minecraft:barrel, achou {bname}"
            old_bnbt = dict(bd["nbt"].value) if "nbt" in bd else {}
            assert "LootTable" not in old_bnbt and not (
                "Items" in old_bnbt and len(old_bnbt["Items"].value) > 0
            ), f"{stem} {pos}: tentativa de sobrescrever barril já preenchido"
            target_lt = barrel_loot_plan[pos]
            old_bnbt.setdefault("id", nbt_string("minecraft:barrel"))
            old_bnbt["LootTable"] = nbt_string(target_lt)
            st_idx = intern_state(bname, bprops)
            new_bd = {
                "pos": bd["pos"],
                "state": nbt_int(st_idx),
                "nbt": nbt_compound(old_bnbt),
            }
            new_blocks_tags.append(nbt_compound(new_bd))
            changed_here += 1
            barrels_here += 1
            barrels_by_table[target_lt] += 1
            final_name, final_props = bname, bprops
            final_lt = target_lt
        else:
            st_idx = intern_state(bname, bprops)
            new_bd = {
                "pos": bd["pos"],
                "state": nbt_int(st_idx),
            }
            if "nbt" in bd:
                new_bd["nbt"] = bd["nbt"]
            new_blocks_tags.append(nbt_compound(new_bd))
            final_name, final_props = bname, bprops
            final_lt = None
            if "nbt" in bd and "LootTable" in bd["nbt"].value:
                final_lt = bd["nbt"].value["LootTable"].value

        if final_name not in ("minecraft:air", "minecraft:cave_air", "minecraft:structure_void"):
            counts_after[final_name] += 1
        if final_name in ("minecraft:chest", "minecraft:barrel", "minecraft:trapped_chest", "minecraft:jigsaw") or final_name.endswith("_door"):
            new_protected[pos] = (final_name, final_props, final_lt)

    expected_protected = dict(old_protected)
    for bpos, target_lt in barrel_loot_plan.items():
        oname, oprops, olt = expected_protected[bpos]
        assert oname == "minecraft:barrel" and olt is None
        expected_protected[bpos] = (oname, oprops, target_lt)

    assert len(new_blocks_tags) == old_total_blocks, f"{stem}: contagem de entradas divergente"
    assert new_protected == expected_protected, f"{stem}: alteração indevida em baú/porta/jigsaw/loot"
    air_removals = sum(1 for _, sub in pos_changes.values() if sub == "minecraft:air")
    assert sum(counts_after.values()) == old_non_air - air_removals, f"{stem}: contagem não-ar divergente"

    # Primeiro distribuir o loot, depois abrir acessos e mover os barris com as tags originais.
    from acessos_internos import ALVOS, ajustar
    if barrels_here and stem in ALVOS:
        counts_after = ajustar(stem, new_blocks_tags, new_pal_tags, intern_state)

    if changed_here > 0 and not dry_run:
        root.value["palette"] = nbt_list(TAG_COMPOUND, new_pal_tags)
        root.value["blocks"] = nbt_list(TAG_COMPOUND, new_blocks_tags)
        write_gzip_nbt_typed(path, root)

    return stem, changed_here, barrels_here, dict(barrels_by_table), dict(replaced_block), dict(replaced_pair), dict(counts_after)


def apply_progression(rules_path: Path, dry_run: bool = False, include_excluded: bool = False, workers: int = 1) -> dict:
    rules = json.loads(rules_path.read_text(encoding="utf-8"))
    dim_tiers: dict[str, float] = rules["dimension_access_tier"]
    struct_overrides: dict[str, float] = rules.get("structure_access_overrides", {})
    excluded_cfg: dict[str, dict] = rules.get("temporary_excluded_structures", {})
    state_specs = load_state_specs()

    structures, pools, _ = load_worldgen_index()
    nbt_files = sorted(STRUCT_DIR.glob("*.nbt"))

    # Single scan of all NBTs for jigsaw links + relevant block positions + fixed jigsaw final_states + barrels
    jigsaw_links: dict[str, list[str]] = {}
    stem_block_positions: dict[str, dict[str, list[tuple[int, int, int]]]] = {}
    stem_fixed_counts: dict[str, dict[str, int]] = {}
    stem_non_air: dict[str, int] = {}
    stem_recoverable: dict[str, set[str]] = {}
    stem_empty_barrels: dict[str, list[tuple[tuple[int, int, int], bool]]] = {}
    stem_filled_barrels: dict[str, list[tuple[int, int, int]]] = {}
    stem_barrel_tables: dict[str, set[str]] = {}
    scan_args = [(str(p), rules) for p in nbt_files]
    if workers > 1:
        with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as ex:
            scan_iter = list(ex.map(_scan_nbt_worker, scan_args))
    else:
        scan_iter = [_scan_nbt_worker(a) for a in scan_args]
    for stem, links, pos_map, f_cnts, non_air, rec_blks, eb_info, fb_pos, b_tables in scan_iter:
        jigsaw_links[stem] = links
        stem_barrel_tables[stem] = set(b_tables)
        stem_non_air[stem] = non_air
        stem_recoverable[stem] = set(rec_blks)
        if pos_map:
            stem_block_positions[stem] = pos_map
        if f_cnts:
            stem_fixed_counts[stem] = f_cnts
        if eb_info:
            stem_empty_barrels[stem] = eb_info
        if fb_pos:
            stem_filled_barrels[stem] = fb_pos

    struct_to_nbts: dict[str, list[str]] = {}
    for sid, sinfo in structures.items():
        visited_pools: set[str] = set()
        queue = [sinfo["start_pool"]]
        reached: set[str] = set()
        while queue:
            pid = queue.pop(0)
            if not pid or pid == "minecraft:empty" or pid in visited_pools:
                continue
            visited_pools.add(pid)
            pinfo = pools.get(pid)
            if not pinfo:
                continue
            if pinfo["fallback"] and pinfo["fallback"] != "minecraft:empty":
                queue.append(pinfo["fallback"])
            for loc in pinfo["locations"]:
                stem = loc.split(":", 1)[1] if ":" in loc else loc
                if stem not in reached and stem in jigsaw_links:
                    reached.add(stem)
                    for tp in jigsaw_links[stem]:
                        queue.append(tp)
        struct_to_nbts[sid] = sorted(reached)

    excluded_templates: set[str] = set()
    excluded_report: list[dict] = []
    if not include_excluded:
        for sid, info in sorted(excluded_cfg.items()):
            stems = struct_to_nbts.get(sid, info.get("templates", []))
            excluded_templates.update(stems)
            excluded_report.append({
                "structure": sid,
                "templates": stems,
                "reason": info.get("reason", "Exceção temporária"),
            })

    # Build deterministic replacement plan: plan[stem][pos] = (old_block, new_block)
    plan: dict[str, dict[tuple[int, int, int], tuple[str, str]]] = collections.defaultdict(dict)

    for sid, stems in sorted(struct_to_nbts.items()):
        if not include_excluded and sid in excluded_cfg:
            continue
        dim_key = structures[sid]["dim_key"]
        access_tier = struct_overrides.get(sid, dim_tiers.get(dim_key, 1.0))

        struct_pos: dict[str, list[tuple[str, tuple[int, int, int]]]] = collections.defaultdict(list)
        struct_fixed: collections.Counter[str] = collections.Counter()
        for stem in stems:
            if stem in excluded_templates:
                continue
            struct_fixed.update(stem_fixed_counts.get(stem, {}))
            if stem not in stem_block_positions:
                continue
            for bname, coords in stem_block_positions[stem].items():
                for pos in coords:
                    struct_pos[bname].append((stem, pos))

        for bname, occs in sorted(struct_pos.items()):
            rule = resolve_rule(bname, rules)
            if not rule or rule.get("action") == "MANTER":
                continue
            if is_structure_allowed(sid, rule):
                continue
            struct_cap = structure_cap_for(sid, rule)
            min_tier = float(rule.get("min_tier", 1.0))
            max_cnt = struct_cap if struct_cap is not None else rule.get("max_count_per_structure")
            tier_fail = False if struct_cap is not None else (min_tier > access_tier)
            sub = rule.get("substitute") if rule.get("action") == "TROCAR" else "minecraft:air"
            if not sub:
                raise ValueError(f"Regra TROCAR sem substituto para {bname}")

            if tier_fail:
                for stem, pos in occs:
                    plan[stem][pos] = (bname, sub)
            elif max_cnt is not None and (len(occs) + struct_fixed.get(bname, 0)) > int(max_cnt):
                keep_budget = max(0, int(max_cnt) - struct_fixed.get(bname, 0))
                ordered = sorted(occs, key=lambda item: (item[0], item[1][1], item[1][0], item[1][2]))
                for stem, pos in ordered[keep_budget:]:
                    plan[stem][pos] = (bname, sub)

    # Build deterministic barrel loot plan for active non-excluded templates
    barrel_plan: dict[str, dict[tuple[int, int, int], str]] = {}
    barrel_cfg = rules.get("barrel_loot_rules", {})
    max_full_per_tpl = int(barrel_cfg.get("max_full_barrels_per_template", 12))
    stem_to_active_sids: dict[str, list[str]] = collections.defaultdict(list)
    for sid, stems in sorted(struct_to_nbts.items()):
        if not include_excluded and sid in excluded_cfg:
            continue
        for stem in stems:
            if stem not in excluded_templates:
                stem_to_active_sids[stem].append(sid)

    for stem, sids in sorted(stem_to_active_sids.items()):
        eb_info = stem_empty_barrels.get(stem)
        if not eb_info:
            continue
        min_access = min(
            struct_overrides.get(s, dim_tiers.get(structures[s]["dim_key"], 1.0))
            for s in sids
        )
        full_table, overflow_table = resolve_barrel_tables(stem, sids, min_access, rules)
        filled_pos = stem_filled_barrels.get(stem, [])
        full_budget = max(0, max_full_per_tpl - len(filled_pos))
        chosen_full = _select_spaced_barrels(eb_info, filled_pos, full_budget)
        bmap: dict[tuple[int, int, int], str] = {}
        for pos, _ in eb_info:
            bmap[pos] = full_table if pos in chosen_full else overflow_table
        barrel_plan[stem] = bmap

    # Apply pass only on NBTs that have block changes or barrel loot assignments
    modified_nbts: dict[str, int] = {}
    modified_block_nbts: set[str] = set()
    replaced_by_block: collections.Counter[str] = collections.Counter()
    replaced_by_pair: collections.Counter[tuple[str, str]] = collections.Counter()
    barrels_assigned_by_table: collections.Counter[str] = collections.Counter()
    total_barrels_assigned = 0
    new_nbt_counts: dict[str, collections.Counter[str]] = {}

    all_target_stems = sorted(set(plan.keys()) | set(barrel_plan.keys()))
    work_items = [
        (str(STRUCT_DIR / f"{stem}.nbt"), plan.get(stem, {}), barrel_plan.get(stem, {}), state_specs, dry_run)
        for stem in all_target_stems
        if plan.get(stem) or barrel_plan.get(stem)
    ]
    if work_items:
        if workers > 1:
            with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as ex:
                apply_iter = list(ex.map(_apply_nbt_worker, work_items))
        else:
            apply_iter = [_apply_nbt_worker(w) for w in work_items]
        for stem, changed_here, barrels_here, b_by_tbl, r_blk, r_pair, cnts in apply_iter:
            if changed_here > 0:
                modified_nbts[stem] = changed_here
                if r_blk:
                    modified_block_nbts.add(stem)
                replaced_by_block.update(r_blk)
                replaced_by_pair.update(r_pair)
                barrels_assigned_by_table.update(b_by_tbl)
                total_barrels_assigned += barrels_here
                new_nbt_counts[stem] = collections.Counter(cnts)

    # Third pass: synchronize pack/structures/manifest.json and pack/structures/f19/*.json
    manifest_updated = False
    if MANIFEST_PATH.is_file():
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        for ws in manifest.get("worldgen_structures", []):
            sid = ws["id"].split(":", 1)[1]
            if not include_excluded and sid in excluded_cfg:
                continue
            parts = ws.get("templates") or [ws]
            recovered: set[str] = set()
            total_non_air = 0
            barrel_tables: set[str] = set()
            for part in parts:
                pstem = Path(part["nbt_file"]).stem
                barrel_tables |= stem_barrel_tables.get(pstem, set())
                barrel_tables |= set(barrel_plan.get(pstem, {}).values())
                if pstem in new_nbt_counts:
                    cnts = new_nbt_counts[pstem]
                    part_non_air = sum(cnts.values())
                    part_rec = {b for b in cnts if b.partition(":")[0] in RECOVERABLE_NS or b == "create:track_signal"}
                else:
                    part_non_air = stem_non_air[pstem]
                    part_rec = stem_recoverable[pstem]
                if part.get("blocks_non_air") != part_non_air:
                    part["blocks_non_air"] = part_non_air
                    manifest_updated = True
                total_non_air += part_non_air
                recovered.update(part_rec)
            if ws.get("blocks_non_air") != total_non_air:
                ws["blocks_non_air"] = total_non_air
                manifest_updated = True
            new_rec = sorted(recovered)
            if ws.get("recoverable_equipment") != new_rec:
                ws["recoverable_equipment"] = new_rec
                manifest_updated = True
            # Os barris têm tabela própria e audit_structures.py confere a lista exata.
            old_extra = ws.get("additional_loot_tables", [])
            new_extra = [t for t in old_extra if not t.startswith(BARREL_TABLE_PREFIX)]
            new_extra += sorted(barrel_tables - {ws.get("loot_table")})
            if new_extra != old_extra:
                ws["additional_loot_tables"] = new_extra
                manifest_updated = True
        if manifest_updated and not dry_run:
            MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    f19_updated: list[str] = []
    if F19_DIR.is_dir() and modified_block_nbts:
        for stem in sorted(modified_block_nbts):
            cnts = new_nbt_counts[stem]
            f19_path = F19_DIR / f"{stem}.json"
            if not f19_path.is_file():
                continue
            m = json.loads(f19_path.read_text(encoding="utf-8"))
            changed_meta = False
            present = set(cnts.keys())
            new_eq = [b for b in m.get("equipment", []) if b in present]
            new_rec = [b for b in m.get("recoverable", []) if b in set(new_eq)]
            old_dec = m.get("decoration", [])
            new_dec = [b for b in old_dec if b in present]
            # Keep decoration non-empty by adding non-vanilla substitutes that entered this template
            if len(new_dec) < len(old_dec):
                added_subs = sorted({sub for _, sub in plan[stem].values() if not sub.startswith("minecraft:") and sub in present and sub not in new_dec and sub not in new_eq})
                for sub in added_subs:
                    new_dec.append(sub)
            if new_eq != m.get("equipment", []):
                m["equipment"] = new_eq
                changed_meta = True
            if new_rec != m.get("recoverable", []):
                m["recoverable"] = new_rec
                changed_meta = True
            if new_dec != old_dec:
                m["decoration"] = new_dec
                changed_meta = True
            if changed_meta:
                f19_updated.append(stem)
                if not dry_run:
                    f19_path.write_text(json.dumps(m, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    return {
        "dry_run": dry_run,
        "excluded_structures": excluded_report,
        "modified_nbts_count": len(modified_nbts),
        "total_blocks_replaced": sum(replaced_by_block.values()),
        "unique_blocks_replaced": len(replaced_by_block),
        "total_barrels_assigned": total_barrels_assigned,
        "barrels_assigned_by_table": dict(sorted(barrels_assigned_by_table.items(), key=lambda kv: (-kv[1], kv[0]))),
        "manifest_updated": manifest_updated,
        "f19_records_updated": f19_updated,
        "modified_nbts": modified_nbts,
        "replaced_by_pair": [
            {"from": a, "to": b, "count": c}
            for (a, b), c in sorted(replaced_by_pair.items(), key=lambda kv: (-kv[1], kv[0]))
        ],
    }


def main():
    ap = argparse.ArgumentParser(description="Aplica as trocas de blocos definidas em structure_progression_rules.json.")
    ap.add_argument("--rules", type=Path, default=DEFAULT_RULES, help="Caminho do arquivo JSON de regras.")
    ap.add_argument("--dry-run", action="store_true", help="Apenas simula e imprime o plano sem alterar arquivos.")
    ap.add_argument("--include-excluded", action="store_true", help="Inclui estruturas marcadas em temporary_excluded_structures.")
    ap.add_argument("--workers", type=int, default=1, help="Número de processos (padrão 1 para baixo uso de CPU).")
    ap.add_argument("--json", type=Path, default=None, help="Salva o resumo da execução em JSON.")
    args = ap.parse_args()

    res = apply_progression(args.rules, dry_run=args.dry_run, include_excluded=args.include_excluded, workers=args.workers)
    from apply_interior_air import aplicar as interiores_sem_broto
    interiores_sem_broto(args.dry_run)          # depois das trocas, que podem abrir ar novo dentro de cômodo
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    mode = "[DRY-RUN] " if args.dry_run else ""
    print(
        f"{mode}NBTs alterados: {res['modified_nbts_count']} | "
        f"Blocos trocados: {res['total_blocks_replaced']} ({res['unique_blocks_replaced']} IDs únicos) | "
        f"Barris preenchidos: {res['total_barrels_assigned']} | "
        f"manifest.json: {'atualizado' if res['manifest_updated'] else 'intacto'} | "
        f"fichas F19 atualizadas: {len(res['f19_records_updated'])}"
    )
    if res["barrels_assigned_by_table"]:
        print("[LOOT DE BARRIS APLICADO POR TABELA]")
        for tbl, cnt in res["barrels_assigned_by_table"].items():
            print(f"  - {tbl}: {cnt}")
    if res["excluded_structures"]:
        print("[EXCEÇÕES TEMPORÁRIAS — PULADAS]")
        for ex in res["excluded_structures"]:
            print(f"  - {ex['structure']} ({', '.join(ex['templates'])}): {ex['reason']}")


if __name__ == "__main__":
    main()
