#!/usr/bin/env python3
"""Extract block-state definitions from the vanilla client JAR and the Core mod JARs.

The structure generators use many decorative blocks from mods. Their block IDs and
property values must match what the game registers. Blockstate JSON files list the
properties that change the model, so they give a reliable, local source for the IDs
and for most property values. The result is cached in dist/p12/blockstates.json.

Usage:
    python3 tools/block_states.py            # rebuild the cache
    python3 tools/block_states.py mcwroofs   # list the blocks of one namespace
"""
from __future__ import annotations

import io
import json
import re
import sys
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "dist/p12/blockstates.json"
ITEM_CACHE = ROOT / "dist/p16/item_registry.json"
VANILLA_CANDIDATES = (ROOT / "dist/vanilla/1.21.1.jar",
                      Path.home() / "Documents/curseforge/minecraft/Install/versions/1.21.1/1.21.1.jar")
VANILLA = next((p for p in VANILLA_CANDIDATES if p.is_file()), VANILLA_CANDIDATES[0])
MOD_DIR_CANDIDATES = (ROOT / "dist/p17/final/client/mods", ROOT / "dist/0.9.1-core/client/mods", ROOT / "dist/p15/client/mods")
EXTRA_MOD_DIRS = (ROOT / "dist/p17/space-test/mods-cache",)
NAME = re.compile(r"^assets/([a-z0-9_.-]+)/blockstates/([a-z0-9_./-]+)\.json$")
ITEM_NAME = re.compile(r"^assets/([a-z0-9_.-]+)/models/item/([a-z0-9_./-]+)\.json$")

# Properties that do not change the model, so blockstate files omit them.
# They are accepted on any block whose vanilla family normally carries them.
HIDDEN_PROPS = {"waterlogged", "powered", "occupied", "persistent", "distance", "open",
                "in_wall", "triggered", "enabled", "locked", "delay", "bottom", "drag",
                "signal_fire", "has_book", "unstable", "note", "instrument", "lit"}


H4 = ["north", "south", "east", "west"]
# Blocks rendered by block entities keep an empty blockstate file; their properties come from the game code.
BUILTIN = {
    "chest": {"facing": H4, "type": ["single", "left", "right"]},
    "trapped_chest": {"facing": H4, "type": ["single", "left", "right"]},
    "ender_chest": {"facing": H4},
    "bed": {"facing": H4, "part": ["head", "foot"]},
    "shulker_box": {"facing": H4 + ["up", "down"]},
    "sign": {"rotation": [str(i) for i in range(16)]},
    "wall_sign": {"facing": H4},
    "hanging_sign": {"rotation": [str(i) for i in range(16)], "attached": ["true", "false"]},
    "wall_hanging_sign": {"facing": H4},
    "banner": {"rotation": [str(i) for i in range(16)]},
    "wall_banner": {"facing": H4},
    "decorated_pot": {"facing": H4, "cracked": ["true", "false"]},
    "conduit": {},
    "skull": {"rotation": [str(i) for i in range(16)]},
    "head": {"rotation": [str(i) for i in range(16)]},
    "wall_head": {"facing": H4},
    "wall_skull": {"facing": H4},
}

# Properties the server registry has but the blockstate files omit (values copied from tests/phase19/registry.js,
# exported by a real server on 2026-12-30). Exact blocks only: any other unknown property is still an error.
SERVER_PROPS = {
    # Core 1.21.1, dist/p19/states.json. Os modelos de entidade não expõem essas propriedades.
    "jurassicreborn:fossil_cleaner": {"facing": H4, "half": ["upper", "lower"], "active": ["true", "false"]},
    "jurassicreborn:dna_processor": {"facing": H4, "half": ["upper", "lower"]},
    **{f"hybrid_aquatic:{name}": {"facing": H4} for name in ("bell_buoy", "buoy")},
    # Força do redstone, exportada pelo servidor (dist/p19/states.json); o blockstate só lista facing.
    "ad_astranautics:steel_engine": {"power": [str(i) for i in range(16)]},
}
_CHAPA = " ".join(f"dndecor:{c}_sheet_metal" for c in ("blue", "cyan", "gray", "green", "orange", "red", "yellow"))
for _prop, _values, _blocks in (
    ("multiblockslave", ["true", "false"],
     "immersiveengineering:cloche"),
    ("active", ["true", "false"],
     "mekanism:chemical_crystallizer mekanism:chemical_dissolution_chamber "
     "mekanism:chemical_infuser mekanism:chemical_oxidizer mekanism:chemical_washer "
     "mekanism:electric_pump mekanism:electrolytic_separator mekanism:formulaic_assemblicator "
     "mekanism:isotopic_centrifuge mekanism:rotary_condensentrator"),
    ("level", [str(i) for i in range(9)],
     "minecraft:composter"),
    ("age", [str(i) for i in range(16)],
     "minecraft:sugar_cane"),
    ("books", ["1", "2", "3", "4"],
     "supplementaries:book_pile"),
    ("hour", [str(i) for i in range(24)],
     "supplementaries:clock_block"),
    ("rotation", [str(i) for i in range(5)],
     "supplementaries:globe supplementaries:globe_sepia"),
    ("light_level", [str(i) for i in range(16)],
     "supplementaries:hourglass supplementaries:jar"),
    ("facing", H4,
     "supplementaries:jar"),
    ("wind_strength", [str(i) for i in range(5)],
     "supplementaries:wind_vane"),
    ("north", ["true", "false"], _CHAPA),
    ("south", ["true", "false"], _CHAPA),
    ("east", ["true", "false"], _CHAPA),
    ("west", ["true", "false"], _CHAPA),
):
    for _block in _blocks.split():
        SERVER_PROPS.setdefault(_block, {})[_prop] = _values


def builtin_props(block: str):
    short = block.split(":", 1)[1]
    for suffix in sorted(BUILTIN, key=len, reverse=True):
        if short == suffix or short.endswith("_" + suffix):
            return BUILTIN[suffix]
    return None


def jars():
    if VANILLA.is_file():
        yield VANILLA
    for directory in MOD_DIR_CANDIDATES:
        if directory.is_dir():
            yield from sorted(directory.glob("*.jar"))
            if directory == MOD_DIR_CANDIDATES[0]:
                return
            break
    for directory in EXTRA_MOD_DIRS:
        if directory.is_dir():
            yield from sorted(directory.glob("*.jar"))


def _scan_archive(archive: ZipFile, states: dict, items: dict[str, set[str]], depth: int = 0):
    for name in archive.namelist():
        if depth == 0 and name.startswith("META-INF/jarjar/") and name.endswith(".jar"):
            try:
                with ZipFile(io.BytesIO(archive.read(name))) as inner:
                    _scan_archive(inner, states, items, depth + 1)
            except Exception:
                pass
            continue
        im = ITEM_NAME.match(name)
        if im:
            items.setdefault(im.group(1), set()).add(f"{im.group(1)}:{im.group(2)}")
            continue
        match = NAME.match(name)
        if not match:
            continue
        try:
            data = json.loads(archive.read(name))
        except Exception:
            continue
        block = f"{match.group(1)}:{match.group(2)}"
        props = parse_state(data)
        merged = states.setdefault(block, {})
        for prop, values in props.items():
            merged[prop] = sorted(set(merged.get(prop, [])) | values)


def parse_state(data: dict) -> dict[str, set[str]]:
    props: dict[str, set[str]] = {}
    for key in data.get("variants", {}):
        for part in filter(None, key.split(",")):
            if "=" in part:
                name, value = part.split("=", 1)
                props.setdefault(name, set()).add(value)

    def walk(cond):
        if not isinstance(cond, dict):
            return
        for name, value in cond.items():
            if name in ("OR", "AND"):
                for sub in value:
                    walk(sub)
            else:
                for v in str(value).split("|"):
                    props.setdefault(name, set()).add(v)

    for part in data.get("multipart", []):
        walk(part.get("when", {}))
    return props


def build() -> dict:
    states: dict[str, dict[str, list[str]]] = {}
    items: dict[str, set[str]] = {}
    for jar in jars():
        try:
            archive = ZipFile(jar)
        except Exception:
            continue
        with archive:
            _scan_archive(archive, states, items)
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps(states, sort_keys=True, separators=(",", ":")))
    ITEM_CACHE.parent.mkdir(parents=True, exist_ok=True)
    ITEM_CACHE.write_text(json.dumps({k: sorted(v) for k, v in sorted(items.items())}, separators=(",", ":")))
    return states


def load() -> dict:
    if not CACHE.is_file():
        return build()
    return json.loads(CACHE.read_text())


def check(block: str, props: dict[str, str], states: dict | None = None) -> list[str]:
    """Return problems with one block state (unknown block, property or value)."""
    states = states if states is not None else load()
    if block in ("minecraft:air", "minecraft:structure_void", "minecraft:jigsaw", "minecraft:water",
                 "minecraft:lava", "minecraft:cave_air"):
        return []
    known = states.get(block)
    if known is None:
        return [f"bloco desconhecido {block}"]
    errors = []
    if block.startswith("minecraft:") and not known:
        known = builtin_props(block) or known
    if block in SERVER_PROPS:
        known = {**known, **SERVER_PROPS[block]}
    for prop, value in props.items():
        if prop in known:
            # Multipart files only list the value that adds a model part ("true").
            if known[prop] == ["true"] and value == "false":
                continue
            if value == "none" and set(known[prop]) <= {"low", "tall"}:
                continue
            if value not in known[prop]:
                errors.append(f"{block}[{prop}={value}] valor fora de {known[prop]}")
        elif prop not in HIDDEN_PROPS:
            errors.append(f"{block}[{prop}] propriedade desconhecida")
    return errors


if __name__ == "__main__":
    if len(sys.argv) > 1:
        data = load()
        for ns in sys.argv[1:]:
            for block in sorted(b for b in data if b.startswith(ns + ":") or ns in b):
                print(block, json.dumps(data[block], separators=(",", ":")))
    else:
        result = build()
        print(f"{len(result)} blocos com blockstate em {CACHE.relative_to(ROOT)}")
