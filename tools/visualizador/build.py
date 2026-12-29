"""Build a standalone, offline preview from the packaged templates."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from nbt_lib import read_gzip_nbt
from textures import load_textures


def mark_hidden_faces(blocks, palette):
    # Only cull against known solid blocks. Keep partial and transparent faces.
    opaque = {tuple(b[:3]) for b in blocks
              if palette[b[3]]["Name"].endswith(("_concrete", "_planks", "_bricks",
                                                 "_terracotta", "_log", "_tiles", ":andesite",
                                                 ":stone", ":bricks", ":polished_deepslate",
                                                 ":mars_stone", ":mars_cobblestone", ":polished_mars_stone",
                                                 ":moon_stone", ":moon_cobblestone", ":moon_deepslate",
                                                 ":grass_block", ":dirt", ":coarse_dirt", ":sandstone"))}
    directions = ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0))
    for block in blocks:
        x, y, z, _ = block
        if (x, y, z) in opaque:
            block.append(sum(1 << i for i, (dx, dy, dz) in enumerate(directions)
                             if (x + dx, y + dy, z + dz) in opaque))


def build():
    manifest = json.loads((ROOT / "pack/structures/manifest.json").read_text())
    items = []
    for group, label in (("worldgen_structures", "Estrutura do mundo"),
                         ("player_schematics", "Projeto para construir")):
        for item in manifest[group]:
            nbt = read_gzip_nbt(ROOT / item["nbt_file"])
            palette = nbt["palette"]
            blocks = [b["pos"] + [b["state"]] for b in nbt["blocks"]
                      if palette[b["state"]]["Name"] not in
                      ("minecraft:air", "minecraft:cave_air", "minecraft:structure_void")]
            mark_hidden_faces(blocks, palette)
            items.append(dict(id=item["id"], title=item["title"], category=label, size=nbt["size"],
                              palette=palette, blocks=blocks))
    template = Path(__file__).with_name("template.html").read_text()
    dest = ROOT / "dist/visualizador/index.html"
    dest.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(items, ensure_ascii=False, separators=(",", ":"))
    block_ids = {item["palette"][block[3]]["Name"] for item in items for block in item["blocks"]}
    textures = load_textures(block_ids)
    missing = sorted(block_ids - textures["faces"].keys())
    print(f"Texturas locais para {len(block_ids) - len(missing)}/{len(block_ids)} blocos")
    if missing:
        print("Cores de reserva:", ", ".join(missing))
    template = template.replace("/*TEXTURES*/", json.dumps(textures))
    dest.write_text(template.replace("/*DATA*/", data.replace("<", "\\u003c")))
    print(len(items), "construções em", dest)


if __name__ == "__main__":
    build()
