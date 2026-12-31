#!/usr/bin/env python3
"""Pure-Python Minecraft 1.21.1 Structure Template NBT encoder/decoder and 3D StructureCanvas.

Writes gzip-compressed Minecraft Structure Template .nbt files (DataVersion 3955),
compatible with both 1.21.1 worldgen (data/<ns>/structure/*.nbt) and Create 6 Schematicannon (schematics/*.nbt).
"""
from collections import Counter
import gzip
from pathlib import Path
import struct

DATA_VERSION_1_21_1 = 3955

TAG_END = 0
TAG_BYTE = 1
TAG_SHORT = 2
TAG_INT = 3
TAG_LONG = 4
TAG_FLOAT = 5
TAG_DOUBLE = 6
TAG_BYTE_ARRAY = 7
TAG_STRING = 8
TAG_LIST = 9
TAG_COMPOUND = 10
TAG_INT_ARRAY = 11
TAG_LONG_ARRAY = 12


class NbtTag:
    __slots__ = ("tag_type", "value", "elem_type")

    def __init__(self, tag_type: int, value, elem_type: int = TAG_END):
        self.tag_type = tag_type
        self.value = value
        self.elem_type = elem_type


def nbt_byte(v: int) -> NbtTag:
    return NbtTag(TAG_BYTE, int(v))


def nbt_int(v: int) -> NbtTag:
    return NbtTag(TAG_INT, int(v))


def nbt_string(v: str) -> NbtTag:
    return NbtTag(TAG_STRING, str(v))


def nbt_list(elem_type: int, items: list) -> NbtTag:
    return NbtTag(TAG_LIST, items, elem_type)


def nbt_compound(mapping: dict[str, NbtTag]) -> NbtTag:
    return NbtTag(TAG_COMPOUND, mapping)


def _write_str(buf: bytearray, s: str):
    raw = s.encode("utf-8")
    buf.extend(struct.pack(">H", len(raw)))
    buf.extend(raw)


def _write_payload(buf: bytearray, tag: NbtTag):
    t = tag.tag_type
    v = tag.value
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
    elif t == TAG_STRING:
        _write_str(buf, v)
    elif t == TAG_LIST:
        elem_type = tag.elem_type if v else TAG_END
        buf.extend(struct.pack(">bi", elem_type, len(v)))
        for item in v:
            _write_payload(buf, item)
    elif t == TAG_COMPOUND:
        for k, child in v.items():
            buf.append(child.tag_type)
            _write_str(buf, k)
            _write_payload(buf, child)
        buf.append(TAG_END)
    else:
        raise ValueError(f"Unsupported NBT tag type: {t}")


def encode_nbt(root_compound: NbtTag, root_name: str = "") -> bytes:
    buf = bytearray()
    buf.append(TAG_COMPOUND)
    _write_str(buf, root_name)
    _write_payload(buf, root_compound)
    return bytes(buf)


def write_gzip_nbt(path: Path, root_compound: NbtTag):
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = encode_nbt(root_compound)
    # Deterministic gzip mtime=0 for reproducible builds
    with path.open("wb") as fh:
        with gzip.GzipFile(filename="", mode="wb", fileobj=fh, mtime=0) as gz:
            gz.write(raw)


class _Reader:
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

    def read_payload(self, t: int):
        if t == TAG_BYTE:
            return struct.unpack(">b", self.read(1))[0]
        if t == TAG_SHORT:
            return struct.unpack(">h", self.read(2))[0]
        if t == TAG_INT:
            return struct.unpack(">i", self.read(4))[0]
        if t == TAG_LONG:
            return struct.unpack(">q", self.read(8))[0]
        if t == TAG_FLOAT:
            return struct.unpack(">f", self.read(4))[0]
        if t == TAG_DOUBLE:
            return struct.unpack(">d", self.read(8))[0]
        if t == TAG_BYTE_ARRAY:
            n = struct.unpack(">i", self.read(4))[0]
            return list(self.read(n))
        if t == TAG_STRING:
            return self.read_str()
        if t == TAG_LIST:
            et, n = struct.unpack(">bi", self.read(5))
            return [self.read_payload(et) for _ in range(n)]
        if t == TAG_COMPOUND:
            out = {}
            while True:
                ct = self.read(1)[0]
                if ct == TAG_END:
                    break
                name = self.read_str()
                out[name] = self.read_payload(ct)
            return out
        if t == TAG_INT_ARRAY:
            n = struct.unpack(">i", self.read(4))[0]
            return list(struct.unpack(f">{n}i", self.read(4 * n)))
        if t == TAG_LONG_ARRAY:
            n = struct.unpack(">i", self.read(4))[0]
            return list(struct.unpack(f">{n}q", self.read(8 * n)))
        raise ValueError(f"Unknown NBT tag type {t}")


def read_gzip_nbt(path: Path) -> dict:
    raw = gzip.decompress(path.read_bytes())
    r = _Reader(raw)
    root_type = r.read(1)[0]
    if root_type != TAG_COMPOUND:
        raise ValueError(f"Expected root TAG_Compound, got {root_type}")
    _ = r.read_str()
    return r.read_payload(TAG_COMPOUND)


class StructureCanvas:
    """3D grid builder that compiles to a valid 1.21.1 Minecraft Structure Template NBT."""

    def __init__(self, sx: int, sy: int, sz: int, fill_air: bool = False):
        self.sx = sx
        self.sy = sy
        self.sz = sz
        self.blocks: dict[tuple[int, int, int], tuple[str, tuple[tuple[str, str], ...], dict | None]] = {}
        if fill_air:
            self.fill(0, 0, 0, sx - 1, sy - 1, sz - 1, "minecraft:air")

    def set(self, x: int, y: int, z: int, block: str, props: dict[str, str] | None = None, nbt: dict | None = None):
        if not (0 <= x < self.sx and 0 <= y < self.sy and 0 <= z < self.sz):
            raise IndexError(f"Out of bounds ({x},{y},{z}) for size ({self.sx},{self.sy},{self.sz})")
        pt = tuple(sorted((str(k), str(v)) for k, v in (props or {}).items()))
        self.blocks[(x, y, z)] = (block, pt, nbt)

    def clear(self, x: int, y: int, z: int):
        self.blocks.pop((x, y, z), None)

    def fill(self, x1: int, y1: int, z1: int, x2: int, y2: int, z2: int, block: str, props: dict[str, str] | None = None):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            for y in range(min(y1, y2), max(y1, y2) + 1):
                for z in range(min(z1, z2), max(z1, z2) + 1):
                    self.set(x, y, z, block, props)

    def hollow_box(self, x1: int, y1: int, z1: int, x2: int, y2: int, z2: int, wall: str, interior: str | None = "minecraft:air"):
        lx, hx = min(x1, x2), max(x1, x2)
        ly, hy = min(y1, y2), max(y1, y2)
        lz, hz = min(z1, z2), max(z1, z2)
        for x in range(lx, hx + 1):
            for y in range(ly, hy + 1):
                for z in range(lz, hz + 1):
                    on_shell = x in (lx, hx) or y in (ly, hy) or z in (lz, hz)
                    if on_shell:
                        self.set(x, y, z, wall)
                    elif interior is not None:
                        self.set(x, y, z, interior)

    def place_door(self, x: int, y: int, z: int, door_block: str, facing: str = "north", hinge: str = "left"):
        self.set(x, y, z, door_block, {"facing": facing, "half": "lower", "hinge": hinge, "open": "false", "powered": "false"})
        self.set(x, y + 1, z, door_block, {"facing": facing, "half": "upper", "hinge": hinge, "open": "false", "powered": "false"})

    def place_loot_chest(self, x: int, y: int, z: int, loot_table: str, facing: str = "north"):
        self.set(
            x, y, z,
            "minecraft:chest",
            {"facing": facing, "type": "single", "waterlogged": "false"},
            {"id": nbt_string("minecraft:chest"), "LootTable": nbt_string(loot_table)},
        )

    def place_chest(self, x: int, y: int, z: int, facing: str = "north"):
        self.set(x, y, z, "minecraft:chest", {"facing": facing, "type": "single", "waterlogged": "false"})

    def place_lantern(self, x: int, y: int, z: int, hanging: bool = False):
        self.set(x, y, z, "minecraft:lantern", {"hanging": "true" if hanging else "false", "waterlogged": "false"})

    def place_bed(self, x: int, y: int, z: int, color: str = "white", facing: str = "north"):
        offsets = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}
        dx, dz = offsets[facing]
        block = f"minecraft:{color}_bed"
        self.set(x, y, z, block, {"facing": facing, "occupied": "false", "part": "foot"})
        self.set(x + dx, y, z + dz, block, {"facing": facing, "occupied": "false", "part": "head"})

    def material_counts(self) -> dict[str, int]:
        counts = Counter()
        for block, _, _ in self.blocks.values():
            if block not in ("minecraft:air", "minecraft:cave_air", "minecraft:structure_void"):
                counts[block] += 1
        return dict(sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])))

    def to_nbt(self) -> NbtTag:
        palette_index: dict[tuple[str, tuple[tuple[str, str], ...]], int] = {}
        palette_list: list[NbtTag] = []
        blocks_list: list[NbtTag] = []

        for (x, y, z) in sorted(self.blocks.keys()):
            block, pt, block_nbt = self.blocks[(x, y, z)]
            # These 1.21.1 families have no waterlogged property in the Core registry.
            if (block in ("minecraft:sea_lantern", "cluttered:card_index")
                    or (block.startswith("mcwwindows:") and block.endswith("_window"))
                    or (block.startswith("mcwroofs:") and block.endswith("_roof"))
                    or (block.startswith("handcrafted:") and block.endswith("_fancy_bed"))):
                pt = tuple(pair for pair in pt if pair[0] != "waterlogged")
            key = (block, pt)
            if key not in palette_index:
                palette_index[key] = len(palette_list)
                entry = {"Name": nbt_string(block)}
                if pt:
                    entry["Properties"] = nbt_compound({k: nbt_string(v) for k, v in pt})
                palette_list.append(nbt_compound(entry))
            b_entry = {
                "pos": nbt_list(TAG_INT, [nbt_int(x), nbt_int(y), nbt_int(z)]),
                "state": nbt_int(palette_index[key]),
            }
            if block_nbt:
                b_entry["nbt"] = nbt_compound(block_nbt)
            blocks_list.append(nbt_compound(b_entry))

        return nbt_compound({
            "DataVersion": nbt_int(DATA_VERSION_1_21_1),
            "size": nbt_list(TAG_INT, [nbt_int(self.sx), nbt_int(self.sy), nbt_int(self.sz)]),
            "palette": nbt_list(TAG_COMPOUND, palette_list),
            "blocks": nbt_list(TAG_COMPOUND, blocks_list),
            "entities": nbt_list(TAG_COMPOUND, []),
        })
