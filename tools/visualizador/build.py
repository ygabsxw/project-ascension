"""Build a standalone, offline preview from the packaged templates.

Usage:
    python3 tools/visualizador/build.py                  # every model -> dist/visualizador/index.html
    python3 tools/visualizador/build.py --only city_ --out dist/p12/view.html

Jigsaw structures appear three ways: the start template, each piece of their pools
and one assembled layout produced by tools/structures_p12/jigsaw_preview.py.
"""
import argparse
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from nbt_lib import read_gzip_nbt
from textures import load_textures
AIRS = ("minecraft:air", "minecraft:cave_air", "minecraft:structure_void", "minecraft:jigsaw")


def mark_hidden_faces(blocks, palette):
    # Only cull against known solid blocks. Keep partial and transparent faces.
    opaque = {tuple(b[:3]) for b in blocks
              if palette[b[3]]["Name"].endswith(("_concrete", "_planks", "_bricks",
                                                 "_terracotta", "_log", "_tiles", ":andesite",
                                                 ":stone", ":bricks", ":polished_deepslate",
                                                 ":mars_stone", ":mars_cobblestone", ":polished_mars_stone",
                                                 ":moon_stone", ":moon_cobblestone", ":moon_deepslate",
                                                 ":grass_block", ":dirt", ":coarse_dirt", ":sandstone",
                                                 "_wool", ":smooth_stone", ":calcite", ":smooth_quartz",
                                                 ":quartz_bricks", "_block", ":gravel", ":sand", ":mud"))
              and not palette[b[3]]["Name"].endswith(("glass", "_slab", "_stairs"))}
    directions = ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0))
    for block in blocks:
        x, y, z, _ = block
        if (x, y, z) in opaque:
            block.append(sum(1 << i for i, (dx, dy, dz) in enumerate(directions)
                             if (x + dx, y + dy, z + dz) in opaque))


def item_from_nbt(path, ident, title, category):
    nbt = read_gzip_nbt(path)
    palette = nbt["palette"]
    blocks = [b["pos"] + [b["state"]] for b in nbt["blocks"] if palette[b["state"]]["Name"] not in AIRS]
    mark_hidden_faces(blocks, palette)
    return dict(id=ident, title=title, category=category, size=nbt["size"], palette=palette, blocks=blocks)


def item_from_blocks(blocks, size, ident, title, category):
    index, palette, out = {}, [], []
    for (x, y, z), (name, props) in sorted(blocks.items()):
        if name in AIRS:
            continue
        key = (name, tuple(sorted(props.items())))
        if key not in index:
            index[key] = len(palette)
            palette.append({"Name": name, **({"Properties": dict(props)} if props else {})})
        out.append([x, y, z, index[key]])
    mark_hidden_faces(out, palette)
    return dict(id=ident, title=title, category=category, size=size, palette=palette, blocks=out)


def collect(only=None, composed=True, pieces=True):
    manifest = json.loads((ROOT / "pack/structures/manifest.json").read_text())
    items = []

    def wanted(*names):
        return not only or any(o in n for o in only for n in names)

    for group, label in (("worldgen_structures", "Estrutura do mundo"),
                         ("player_schematics", "Projeto para construir")):
        for item in manifest[group]:
            templates = item.get("templates") or []
            names = [item["id"], *(t["location"] for t in templates)]
            if not wanted(*names):
                continue
            jigsaw = len(templates) > 1 and any(t["pool"] != f"ascension:{item['id'].split(':')[1]}" for t in templates)
            if jigsaw and composed:
                from structures_p12.jigsaw_preview import assemble
                result = assemble(item["id"], 1)
                items.append(item_from_blocks(result["blocks"], result["size"], item["id"],
                                              f"{item['title']} (montagem de exemplo)", label))
            else:
                items.append(item_from_nbt(ROOT / item["nbt_file"], item["id"], item["title"], label))
            if "materials" in item:
                items[-1].update({k:item[k] for k in ("materials","assembly","description") if k in item})
            if pieces:
                for t in templates:
                    if t["nbt_file"] == item["nbt_file"] and not jigsaw:
                        continue
                    if only and not wanted(t["location"], item["id"]):
                        continue
                    items.append(item_from_nbt(ROOT / t["nbt_file"], t["location"],
                                               f"{item['title']} · {t['location'].split(':')[1]}", "Peça ou variação"))
    # One lot can be referenced by several fallback pools.
    return list({it["id"]:it for it in items}.values())


def write(items, dest):
    template = Path(__file__).with_name("template.html").read_text()
    dest.parent.mkdir(parents=True, exist_ok=True)
    # Defer decoding geometry until selection. A full atlas has millions of cells.
    data = json.dumps([dict(it,blocks=json.dumps(it["blocks"],separators=(",",":"))) for it in items],
                      ensure_ascii=False,separators=(",",":"))
    block_ids = {item["palette"][block[3]]["Name"] for item in items for block in item["blocks"]}
    textures = load_textures(block_ids)
    missing = sorted(block_ids - textures["faces"].keys())
    print(f"Texturas locais para {len(block_ids) - len(missing)}/{len(block_ids)} blocos")
    if missing:
        print("Cores de reserva:", ", ".join(missing[:40]), "..." if len(missing) > 40 else "")
    template = template.replace("/*TEXTURES*/", json.dumps(textures))
    dest.write_text(template.replace("/*DATA*/", data.replace("<", "\\u003c")))
    print(len(items), "construções em", dest)


def build(only=None, dest=None, composed=True, pieces=True):
    write(collect(only, composed, pieces), dest or ROOT / "dist/visualizador/index.html")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--out")
    ap.add_argument("--no-pieces", action="store_true")
    a = ap.parse_args()
    build(a.only, Path(a.out).resolve() if a.out else None, pieces=not a.no_pieces)
