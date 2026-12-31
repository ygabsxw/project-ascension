#!/usr/bin/env python3
"""Read 1.21.1 Anvil saves to count ores in fresh chunks after save-all flush."""

import argparse
from collections import defaultdict
import gzip
import json
from pathlib import Path
import sys
import zlib


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from nbt_lib import _Reader, TAG_COMPOUND  # noqa: E402

PLACED = ROOT / "phase20-integration/overlay/kubejs/data/ascensioncore/worldgen/placed_feature"


def target_dimensions():
    expected = defaultdict(set)
    for path in sorted(PLACED.glob("*_ore.json")):
        ore = f"ascensioncore:{path.stem}"
        feature = json.loads(path.read_text())
        rule = next(p for p in feature["placement"] if p["type"] == "ascensioncore:in_dimension")
        for dimension in rule["dimensions"]:
            expected[dimension].add(ore)
    return expected


def region_directory(world, dimension):
    if dimension == "minecraft:overworld":
        return world / "region"
    if dimension == "minecraft:the_end":
        return world / "DIM1" / "region"
    if dimension == "minecraft:the_nether":
        return world / "DIM-1" / "region"
    namespace, _, path = dimension.partition(":")
    if not path or any(part in {"", "..", "."} for part in path.split("/")) or "/" in namespace:
        raise ValueError(f"Invalid dimension: {dimension}")
    return world / "dimensions" / namespace / path / "region"


def read_chunk(content, encoding, context):
    if encoding == 1:
        content = gzip.decompress(content)
    elif encoding == 2:
        content = zlib.decompress(content)
    elif encoding != 3:
        raise ValueError(f"Unsupported Anvil compression {encoding}: {context}")
    reader = _Reader(content)
    if reader.read(1) != bytes([TAG_COMPOUND]):
        raise ValueError(f"Expected an NBT compound: {context}")
    reader.read_str()
    return reader.read_payload(TAG_COMPOUND)


def region_chunks(file, bounds):
    _, rx, rz = file.stem.split(".")
    rx, rz = int(rx), int(rz)
    if bounds and (rx * 32 + 31 < bounds[0] or rx * 32 > bounds[2]
                   or rz * 32 + 31 < bounds[1] or rz * 32 > bounds[3]):
        return
    with file.open("rb") as region:
        offsets = region.read(4096)
        if not offsets:
            return
        if len(offsets) != 4096:
            raise ValueError(f"Incomplete Anvil header: {file}")
        for i in range(1024):
            cx, cz = rx * 32 + i % 32, rz * 32 + i // 32
            if bounds and not (bounds[0] <= cx <= bounds[2] and bounds[1] <= cz <= bounds[3]):
                continue
            offset = int.from_bytes(offsets[4 * i:4 * i + 3], "big")
            if offset == 0:
                continue
            region.seek(offset * 4096)
            length = int.from_bytes(region.read(4), "big")
            encoding = region.read(1)
            if len(encoding) != 1 or length < 1:
                raise ValueError(f"Incomplete chunk {cx},{cz} in {file}")
            codec = encoding[0]
            if codec & 0x80:
                payload = file.with_name(f"c.{cx}.{cz}.mcc").read_bytes()
            else:
                payload = region.read(length - 1)
                if len(payload) != length - 1:
                    raise ValueError(f"Unexpected end of chunk {cx},{cz} in {file}")
            chunk = read_chunk(payload, codec & 0x7f, f"{file} ({cx},{cz})")
            if chunk["Status"] == "minecraft:full":
                yield cx, cz, chunk


def ore_positions(chunk, wanted):
    for section in chunk["sections"]:
        states = section.get("block_states")
        if not states:
            continue
        palette = states["palette"]
        ores = {i: entry["Name"] for i, entry in enumerate(palette) if entry["Name"] in wanted}
        if not ores:
            continue
        bits = max(4, (len(palette) - 1).bit_length())
        mask = (1 << bits) - 1
        base_y = section["Y"] * 16
        for index in range(4096):
            if len(palette) == 1:
                ore = ores[0]
            else:
                word, slot = divmod(index, 64 // bits)
                ore = ores.get((states["data"][word] >> (slot * bits)) & mask)
            if ore is not None:
                yield ore, (index % 16, base_y + index // 256, (index // 16) % 16)


def sample(world, dimension, expected, ores, bounds):
    directory = region_directory(world, dimension)
    found = {}
    chunk_count = 0
    for file in sorted(directory.glob("r.*.*.mca")):
        for cx, cz, chunk in region_chunks(file, bounds):
            chunk_count += 1
            present = set()
            for ore, (x, y, z) in ore_positions(chunk, ores):
                info = found.setdefault(ore, {
                    "blocks": 0, "ore_chunks": 0, "min_y": y, "max_y": y,
                    "first": [cx * 16 + x, y, cz * 16 + z],
                })
                info["blocks"] += 1
                info["min_y"] = min(info["min_y"], y)
                info["max_y"] = max(info["max_y"], y)
                present.add(ore)
            for ore in present:
                found[ore]["ore_chunks"] += 1
    return {
        "chunks": chunk_count,
        "ores": found,
        "missing": sorted(expected - found.keys()),
        "unexpected": sorted(found.keys() - expected),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("world", type=Path, help="World directory containing level.dat")
    parser.add_argument("--dimension", action="append", help="Dimension ID, repeatable. Default: all ore dimensions.")
    parser.add_argument("--chunks", nargs=4, type=int, metavar=("MIN_X", "MIN_Z", "MAX_X", "MAX_Z"),
                        help="Inclusive chunk bounds. Default: scan all saved region files.")
    parser.add_argument("--check", action="store_true", help="Exit 1 on missing/unexpected ores or unsampled dimensions.")
    args = parser.parse_args()
    if not (args.world / "level.dat").is_file():
        parser.error("World directory must contain level.dat.")
    if args.chunks and (args.chunks[0] > args.chunks[2] or args.chunks[1] > args.chunks[3]):
        parser.error("Chunk bounds are inverted.")

    expected = target_dimensions()
    ores = set().union(*expected.values())
    dimensions = args.dimension or list(expected)
    reports = {dimension: sample(args.world, dimension, expected.get(dimension, set()), ores, args.chunks)
               for dimension in dimensions}
    print(json.dumps(reports, indent=2, sort_keys=True))
    if args.check and any(not report["chunks"] or report["missing"] or report["unexpected"]
                          for report in reports.values()):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
