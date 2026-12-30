"""Build a standalone, offline preview from the packaged templates.

Usage:
    python3 tools/visualizador/build.py                  # every model -> dist/visualizador/index.html
    python3 tools/visualizador/build.py --only city_ --out dist/p12/view.html

Jigsaw structures appear three ways: the start template, each piece of their pools
and one assembled layout produced by tools/structures_p12/jigsaw_preview.py.
"""
from collections import Counter
from functools import lru_cache
import argparse
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from nbt_lib import read_gzip_nbt
from visualizador.textures import load_textures
from structures_p12.tech_integration import KITS
from structures_p12.jigsaw_preview import assemble, load_template
LEGACY_KIT = set().union(*KITS.values())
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
    loot = sorted({b["nbt"]["LootTable"] for b in nbt["blocks"] if "LootTable" in b.get("nbt", {})})
    return dict(loot=loot, id=ident, title=title, category=category, size=nbt["size"], palette=palette, blocks=blocks)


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


@lru_cache(maxsize=1)
def item_mapping():
    p = ROOT / "dist/p19/items.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def describe(view, row, group):
    used = Counter(view["palette"][b[3]]["Name"] for b in view["blocks"])
    biomes = row.get("biomes", [])
    key = row["id"].split(":")[-1]
    tag = ROOT / f"pack/kubejs/data/ascension/tags/worldgen/biome/has_structure/{key}.json"
    if tag.exists():
        biomes = [b if isinstance(b, str) else b["id"] for b in json.loads(tag.read_text(encoding="utf-8"))["values"]]
    def dimension(b):
        if b.startswith("adastraplanets:"):
            return b.split("_")[0]
        if b.startswith("ad_astra:"):
            body = b.split(":")[1].split("_")[0]
            if body=="orbit":
                return "Órbitas Ad Astra"
            return "ad_astra:" + {"lunar":"moon","martian":"mars","infernal":"venus"}.get(body,body)
        return "minecraft:overworld"
    eq = row.get("equipment", LEGACY_KIT)
    recover = row.get("recoverable", row.get("recoverable_equipment", []))
    view.update(group=group, biomes=biomes, mods=sorted({b.split(":")[0] for b in used}),
                dimensions=[row["dimension"]] if row.get("dimension") else sorted(set(map(dimension,biomes))),
                organization=row.get("organization",""), validation=row.get("validation","legado · conferir no jogo"),
                equipment=sorted(set(eq) & used.keys()), recoverable=sorted(set(recover) & used.keys()),
                materials=dict(used.most_common()))
    mapping=item_mapping()
    view["itemIds"]={b:mapping[b] for b in used if b in mapping and b!=mapping[b]}
    for field in ("floors","era","function","manual","compatibility","recovery","description","assembly"):
        if field in row:
            view[field]=row[field]
    if "loot" not in view:
        view["loot"] = list(filter(None,[row.get("loot_table"),*row.get("additional_loot_tables",[])]))


def collect(only=None, composed=True, pieces=True, seed=1, compact=False):
    manifest = json.loads((ROOT / "pack/structures/manifest.json").read_text(encoding="utf-8"))
    items = []

    def pack_view(view):
        if compact:
            view["blocks"]=json.dumps(view["blocks"],separators=(",",":"))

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
                result = assemble(item["id"], seed)
                items.append(item_from_blocks(result["blocks"], result["size"], item["id"],
                                              f"{item['title']} (montagem de exemplo)", label))
                items[-1]["loot"] = sorted({loot for loc,_,_ in result["pieces"] for loot in load_template(loc)["loot"]})
                items[-1]["parts"] = [loc for loc,_,_ in result["pieces"]]
            else:
                items.append(item_from_nbt(ROOT / item["nbt_file"], item["id"], item["title"], label))
            describe(items[-1],item,item.get("category",item.get("kind",label)))
            pack_view(items[-1])
            if pieces:
                for t in templates:
                    if t["nbt_file"] == item["nbt_file"] and not jigsaw:
                        continue
                    if only and not wanted(t["location"], item["id"]):
                        continue
                    items.append(item_from_nbt(ROOT / t["nbt_file"], t["location"],
                                               f"{item['title']} · {t['location'].split(':')[1]}", "Peça ou variação"))
                    describe(items[-1],item,item["category"])
                    pack_view(items[-1])
    records = {p.stem:json.loads(p.read_text(encoding="utf-8")) for p in sorted((ROOT/"pack/structures/f19").glob("*.json"))}
    for key,row in records.items():
        plan = row["kind"]=="schematic"
        ident = ("ascension_" if plan else "ascension:")+key
        if not wanted(ident) or (not pieces and row["kind"]=="piece"):
            continue
        if row["kind"]=="natural" and composed:
            result = assemble(ident,seed)
            view = item_from_blocks(result["blocks"],result["size"],ident,row["title"],"Região ou estrutura")
            members = [records[loc.split(":")[1]] for loc,_,_ in result["pieces"]]
            row = dict(row,**{field:sorted({b for m in members for b in m[field]}) for field in ("equipment","recoverable")})
            view["parts"] = [m["title"] for m in members]
            view["loot"] = sorted({l for loc,_,_ in result["pieces"] for l in
                                    load_template(loc)["loot"]})
        else:
            path = ROOT/f"pack/schematics/{ident}.nbt" if plan else ROOT/f"pack/kubejs/data/ascension/structure/{key}.nbt"
            view = item_from_nbt(path,ident,row["title"],"Projeto para construir" if plan else "Peça ou variação")
        describe(view,row,row["category"])
        pack_view(view)
        items.append(view)
    # One lot can be referenced by several fallback pools.
    return list({it["id"]:it for it in items}.values())


def write(items, dest):
    for it in items:
        if "materials" not in it:
            describe(it,{},it["category"])
    template = Path(__file__).with_name("template.html").read_text(encoding="utf-8")
    dest.parent.mkdir(parents=True, exist_ok=True)
    # Defer decoding geometry until selection. A full atlas has millions of cells.
    data = json.dumps([it if isinstance(it["blocks"],str) else dict(it,blocks=json.dumps(it["blocks"],separators=(",",":"))) for it in items],
                      ensure_ascii=False,separators=(",",":"))
    block_ids = {b for item in items for b in item["materials"]}
    textures = load_textures(block_ids)
    missing = sorted(block_ids - textures["faces"].keys())
    print(f"Texturas locais para {len(block_ids) - len(missing)}/{len(block_ids)} blocos")
    if missing:
        print("Cores de reserva:", ", ".join(missing[:40]), "..." if len(missing) > 40 else "")
    template = template.replace("/*TEXTURES*/", json.dumps(textures))
    dest.write_text(template.replace("/*DATA*/", data.replace("<", "\\u003c")), encoding="utf-8", newline="\n")
    print(len(items), "construções em", dest)


def build(only=None, dest=None, composed=True, pieces=True, seed=1):
    write(collect(only, composed, pieces, seed, compact=True), dest or ROOT / "dist/visualizador/index.html")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--out")
    ap.add_argument("--no-pieces", action="store_true")
    ap.add_argument("--seed",type=int,default=1)
    a = ap.parse_args()
    build(a.only, Path(a.out).resolve() if a.out else None, pieces=not a.no_pieces,seed=a.seed)
