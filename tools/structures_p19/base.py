"""Base comum dos construtores da fase 19: especificação, equipamento, geometria e terreno.

Cada módulo de frente declara construtores com @natural, @piece ou @plan. O make.py gera
NBT, pool, loot e ficha no formato do FASE19_CONTRACT.md e chama check.py.
Primitivas de fachada, mobiliário e paisagem continuam em structures_p12 (kit, interiors).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache
import json
import math
from pathlib import Path
import random

from nbt_lib import StructureCanvas
from structures_p12 import kit as k
from structures_p12.common import place_jigsaw
from structures_p12.kit import AIR, CCW, CW, H4, OPP, S, VEC, Style

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "dist/p19"
EMPTY = "minecraft:empty"
SPECS: dict[str, "Spec"] = {}
# Off values given to every machine that has the property.
OFF = {"powered": "false", "active": "false", "lit": "false", "running": "false", "waterlogged": "false",
       "working": "false", "burning": "false", "formed": "false", "assembled": "false", "open": "false",
       "enabled": "false", "on": "false", "triggered": "false", "crafting": "false", "extended": "false"}


@lru_cache(maxsize=1)
def states() -> dict:
    return json.loads((OUT / "states.json").read_text(encoding="utf-8"))


@dataclass
class Spec:
    slug: str
    kind: str
    build: object
    module: str
    meta: dict
    loot: dict = field(default_factory=dict)
    pool: list | None = None   # [(slug, weight)] for the homonymous pool
    pools: dict = field(default_factory=dict)  # extra pools {slug: [(slug, weight)]}


def _register(kind, slug, *, title, category, function, era, organization="", dimension="minecraft:overworld",
              biomes=(), manual=(), recovery="", compatibility="", floors=(), placement=None, loot=None,
              pool=None, pools=None, decoration=None, validation="pendente", **extra):
    assert slug.startswith("p19_") and not slug.startswith("p19_link_"), slug
    assert slug not in SPECS, f"slug repetido {slug}"

    def deco(fn):
        meta = dict(title=title, category=category, function=function, organization=organization, era=era,
                    dimension=dimension, biomes=list(biomes), manual=list(manual), recovery=recovery,
                    compatibility=compatibility, floors=[list(f) for f in floors], placement=placement,
                    decoration=decoration, validation=validation, **extra)
        SPECS[slug] = Spec(slug, kind, fn, fn.__module__, meta, loot or {}, pool, pools or {})
        return fn
    return deco


def natural(slug, **kw):
    """Estrutura que nasce no mundo. Exige placement=place(...) e biomes."""
    return _register("natural", slug, **kw)


def piece(slug, **kw):
    """Peça de pool. Não nasce sozinha."""
    return _register("piece", slug, **kw)


def plan(slug, **kw):
    """Planta do jogador (schematic). Exige manual."""
    return _register("schematic", slug, **kw)


def place(mode="land", ground=3, spacing=48, depth=1, radius=80):
    """land/coast/seabed: ground é a camada do piso no modelo. orbit e fixed (Nether): ground é o Y absoluto da camada 0."""
    return dict(mode=mode, ground=ground, spacing=spacing, depth=depth, radius=radius)


def table(*pools):
    """Loot do contrato: table((rolls, ["item", ("item", peso), ...]), ...). Um item por entrada."""
    out = []
    for rolls, items in pools:
        entries = []
        for it in items:
            name, w = it if isinstance(it, tuple) else (it, 1)
            name = name if ":" in name else "minecraft:" + name
            entries.append({"type": "minecraft:item", "name": name, **({"weight": w} if w != 1 else {})})
        out.append(dict(rolls=rolls, entries=entries))
    return dict(type="minecraft:chest", pools=out)


# ----------------------------------------------------------------------------- blocks

def canvas(sx, sy, sz) -> StructureCanvas:
    c = StructureCanvas(sx, sy, sz)
    c.equipment, c.fixed = set(), set()
    return c


def st(block, **props):
    """Estado conferido no índice local: rejeita propriedade ou valor inexistente."""
    block = block if ":" in block else "minecraft:" + block
    known = states().get(block)
    if known is None:
        raise KeyError(f"bloco fora do índice: {block}")
    props = {a: (str(v).lower() if isinstance(v, bool) else str(v)) for a, v in props.items()}
    for a, v in props.items():
        if v not in known.get(a, ()):
            raise ValueError(f"{block}[{a}={v}] fora de {known.get(a)}")
    return block, props


def eq(c, x, y, z, block, recoverable=True, **props):
    """Equipamento real, vazio e desligado. Entra em equipment (máximo 64 por peça)."""
    block, props = st(block, **props)
    known = states()[block]
    for a, v in OFF.items():
        if a in known and a not in props and v in known[a]:
            props[a] = v
    for a in H4:  # cables and pipes start disconnected
        if a in known and a not in props and "false" in known[a]:
            props[a] = "false"
    if not k.put(c, x, y, z, (block, props)):
        raise IndexError((block, x, y, z))
    c.equipment.add(block)
    if not recoverable:
        c.fixed.add(block)
    k.protect(c, (x, y, z))


def chest(c, x, y, z, slug, facing="north", barrel=False, waterlogged=False):
    """Baú ou barril de loot. A tabela ascension:chests/<slug> precisa estar em loot={}."""
    k.loot(c, x, y, z, slug, facing, barrel, waterlogged)


def ladder(c, x, y1, y2, z, facing):
    k.fill(c, x, y1, z, x, y2, z, S("minecraft:ladder", facing=facing, waterlogged=False))
    k.protect(c, *[(x, y, z) for y in range(y1, y2 + 1)])


# ----------------------------------------------------------------------------- geometry

def disc(c, cx, y, cz, r, state, inner=-1.0, keep=False):
    """Disco (ou anel, com inner > 0) de raio real r."""
    n = math.ceil(r)
    for dx in range(-n, n + 1):
        for dz in range(-n, n + 1):
            d = math.hypot(dx, dz)
            if inner < d <= r + .35:
                k.put(c, cx + dx, y, cz + dz, state, keep=keep)


def cylinder(c, cx, y1, y2, cz, r, wall, inside=AIR, band=None, every=4):
    """Casca cilíndrica de uma camada; inside=None preserva o miolo."""
    for y in range(y1, y2 + 1):
        if inside is not None:
            disc(c, cx, y, cz, r - 1, inside)
        disc(c, cx, y, cz, r, band if band and (y - y1) % every == every - 1 else wall, r - .65)


def dome(c, cx, y, cz, r, ry, shell, rib=None, ribs=8, inside=AIR, missing=None):
    """Meia elipsoide. missing(dx, dy, dz) -> True abre a casca naquele ponto."""
    n = math.ceil(r)
    for dy in range(0, ry + 1):
        for dx in range(-n, n + 1):
            for dz in range(-n, n + 1):
                q = math.sqrt((dx * dx + dz * dz) / (r + .35) ** 2 + (dy / (ry + .35)) ** 2)
                if q > 1:
                    continue
                q2 = max(math.sqrt((dx * dx + dz * dz) / max(.1, r - .65) ** 2 + (dy / max(.1, ry - .65)) ** 2), 0)
                if q2 <= 1:
                    if inside is not None:
                        k.put(c, cx + dx, y + dy, cz + dz, inside)
                    continue
                if missing and missing(dx, dy, dz):
                    k.put(c, cx + dx, y + dy, cz + dz, AIR)
                    continue
                ang = (math.atan2(dz, dx) / math.tau * ribs) % 1
                near = min(ang, 1 - ang) * math.tau / ribs * math.hypot(dx, dz) < .6
                k.put(c, cx + dx, y + dy, cz + dz, rib if rib and (near or dy == 0) else shell)


def line(c, a, b, state, keep=False, thick=0):
    """Reta 3D entre dois pontos."""
    n = max(abs(q - p) for p, q in zip(a, b)) or 1
    for i in range(n + 1):
        x, y, z = (round(p + (q - p) * i / n) for p, q in zip(a, b))
        for dx in range(-thick, thick + 1):
            for dz in range(-thick, thick + 1):
                k.put(c, x + dx, y, z + dz, state, keep=keep)


def truss(c, x1, y, z1, x2, z2, h, chord, web):
    """Viga treliçada horizontal ao longo de X ou Z: dois banzos e diagonais."""
    along = abs(x2 - x1) >= abs(z2 - z1)
    n = abs(x2 - x1) if along else abs(z2 - z1)
    sx, sz = (1 if x2 >= x1 else -1, 0) if along else (0, 1 if z2 >= z1 else -1)
    for i in range(n + 1):
        x, z = x1 + sx * i, z1 + sz * i
        k.put(c, x, y, z, chord)
        k.put(c, x, y + h, z, chord)
        p = i % (2 * h)
        dy = p if p <= h else 2 * h - p
        if 0 < dy < h:
            k.put(c, x, y + dy, z, web)


def flight(c, x, y, z, facing, n, block, width=1, rail=None, support=None):
    """Lance reto: n degraus subindo na direção facing. O primeiro pé fica em y."""
    dx, dz = VEC[facing]
    px, pz = VEC[CW[facing]]
    for i in range(n):
        for w in range(width):
            a, b = x + dx * i + px * w, z + dz * i + pz * w
            k.put(c, a, y + i, b, k.stair(block, facing))
            for u in range(1, 4):
                k.put(c, a, y + i + u, b, AIR)
            k.protect(c, *[(a, y + i + u, b) for u in range(4)])
            if support:
                for v in range(y, y + i):
                    k.put(c, a, v, b, support)
        if rail:
            for w in (-1, width):
                k.put(c, x + dx * i + px * w, y + i + 1, z + dz * i + pz * w, rail, keep=True)


def walkway(c, x1, y, z1, x2, z2, deck, rail=None, legs=None, every=6, ground=0):
    """Passarela plana com guarda-corpo nas bordas e apoios até ground."""
    x1, x2, z1, z2 = min(x1, x2), max(x1, x2), min(z1, z2), max(z1, z2)
    along = x2 - x1 >= z2 - z1
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            k.put(c, x, y, z, deck)
            edge = z in (z1, z2) if along else x in (x1, x2)
            if rail and edge:
                k.put(c, x, y + 1, z, rail, keep=True)
            i = x - x1 if along else z - z1
            if legs and edge and i % every == every // 2:
                for v in range(ground, y):
                    k.put(c, x, v, z, legs, keep=True)


# ----------------------------------------------------------------------------- ground

def noise(seed, x, z, scale=6.0):
    """Ruído de valor suave e determinístico, 0 a 1."""
    def h(i, j):
        n = (i * 374761393 + j * 668265263 + seed * 144665) & 0xffffffff
        n = (n ^ (n >> 13)) * 1274126177 & 0xffffffff
        return ((n ^ (n >> 16)) & 0xffff) / 65535
    u, v = x / scale, z / scale
    i, j = math.floor(u), math.floor(v)
    a, b = u - i, v - j
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    return (h(i, j) * (1 - a) + h(i + 1, j) * a) * (1 - b) + (h(i, j + 1) * (1 - a) + h(i + 1, j + 1) * a) * b


def ground(c, g, top, under="minecraft:dirt", seed=1, margin=5, air=True, patch=None, edge_air=6):
    """Terreno de contorno irregular na camada g. Células fora do contorno ficam livres para
    o relevo do mundo, evitando o tabuleiro retangular. patch=(estado, limiar) mistura outro solo.
    Devolve o conjunto de colunas ocupadas. Abaixo do piso, a massa afina para os lados."""
    cols = set()
    for x in range(c.sx):
        for z in range(c.sz):
            d = min(x, z, c.sx - 1 - x, c.sz - 1 - z)
            if d < margin and noise(seed, x, z, 5) * margin > d + .8:
                continue
            cols.add((x, z))
            t = patch[0] if patch and noise(seed + 9, x, z, 4) > patch[1] else top
            k.put(c, x, g, z, t)
            for y in range(max(0, g - 1 - min(g, d)), g):
                k.put(c, x, y, z, under)
            if air:
                hi = c.sy if d >= margin else min(c.sy, g + 1 + edge_air + d)
                for y in range(g + 1, hi):
                    k.put(c, x, y, z, AIR)
    return cols


def snow(c, seed=3, box=None, depth=3, chance=.92):
    """Neve acumulada nas superfícies cheias a céu aberto. Rodar depois de finish()."""
    x1, z1, x2, z2 = box or (0, 0, c.sx - 1, c.sz - 1)
    prot = k.protected(c)
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            for y in range(c.sy - 1, 0, -1):
                b = k.get(c, x, y, z)
                if b == AIR:
                    continue
                free = y + 1 < c.sy and (x, y + 1, z) not in prot
                if free and (k.full_block(b) or b.endswith("_leaves") or "snow_block" in b or "grass_block" in b) and noise(seed, x, z, 2.2) < chance:
                    n = 1 + int(noise(seed + 5, x, z, 5) * depth)
                    k.put(c, x, y + 1, z, S("minecraft:snow", layers=min(n, 7)))
                break


def rubble(c, x, y, z, r, rng, blocks, h=2):
    """Monte de entulho apoiado no piso y. Só ocupa ar e não invade células protegidas."""
    prot = k.protected(c)
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            d = math.hypot(dx, dz)
            top = round((1 - d / (r + .5)) * h + rng.random() * .8)
            for dy in range(top):
                p = (x + dx, y + dy, z + dz)
                if p in prot or not k.is_air(c, *p) or (dy and k.is_air(c, x + dx, y + dy - 1, z + dz)):
                    break
                k.put(c, *p, rng.choice(blocks))


# ----------------------------------------------------------------------------- identity



# Palettes follow NARRATIVE.md, section 1. Add the signal colour by hand (IND yellow, HEL orange and cyan,
# ABY sea lantern on the way out, ATL white stripe and blue light, NEX yellow, ASC cyan, orange and yellow).
ASCENSION = Style(
    wall="immersiveengineering:concrete", accent="minecraft:bricks", pilaster="immersiveengineering:sheetmetal_iron",
    base="minecraft:polished_tuff", base_slab="minecraft:polished_tuff_slab", trim_slab="minecraft:tuff_brick_slab",
    cornice="minecraft:tuff_brick_stairs", parapet="minecraft:tuff_brick_wall", floor="immersiveengineering:concrete",
    ceiling="immersiveengineering:sheetmetal_iron", roof="minecraft:gray_concrete", interior="minecraft:light_gray_concrete",
    door="mcwdoors:metal_warning_door", glass="minecraft:glass_pane", window="mcwwindows:metal_window",
    light=k.INDUSTRIAL_STEEL.light, furniture_wood="spruce", rug="yellow")
HELIOS = Style(
    wall="minecraft:white_concrete", accent="immersiveengineering:concrete", pilaster="immersiveengineering:concrete_leaded",
    base="immersiveengineering:concrete_leaded", base_slab="immersiveengineering:slab_concrete",
    trim_slab="minecraft:smooth_quartz_slab", cornice="minecraft:smooth_quartz_stairs", parapet="minecraft:diorite_wall",
    floor="minecraft:light_gray_concrete", ceiling="minecraft:white_concrete", roof="minecraft:light_gray_concrete",
    interior="minecraft:white_concrete", door="mcwdoors:metal_windowed_door", glass="minecraft:light_blue_stained_glass_pane",
    light=k.CEILING_LIGHT_OFF, furniture_wood="birch", rug="orange")
ABYSSAL = Style(
    wall="minecraft:dark_prismarine", accent="immersiveengineering:sheetmetal_steel", pilaster="minecraft:polished_deepslate",
    base="minecraft:polished_deepslate", base_slab="minecraft:polished_deepslate_slab", trim_slab="minecraft:dark_prismarine_slab",
    cornice="minecraft:dark_prismarine_stairs", parapet="minecraft:prismarine_wall", floor="minecraft:polished_deepslate",
    ceiling="minecraft:dark_prismarine", roof="minecraft:dark_prismarine", interior="minecraft:cyan_terracotta",
    door="mcwdoors:metal_reinforced_door", glass="minecraft:cyan_stained_glass_pane", light=S("minecraft:sea_lantern"),
    furniture_wood="dark_oak", rug="cyan")
GENESIS = Style(
    wall="minecraft:smooth_sandstone", accent="minecraft:orange_terracotta", pilaster="jurassicreborn:araucaria_log",
    base="minecraft:cut_sandstone", base_slab="minecraft:cut_sandstone_slab", trim_slab="minecraft:jungle_slab",
    cornice="minecraft:jungle_stairs", parapet="minecraft:sandstone_wall", floor="jurassicreborn:araucaria_planks",
    ceiling="jurassicreborn:araucaria_planks", roof="jurassicreborn:corrugated_steel", interior="minecraft:smooth_sandstone",
    door="mcwdoors:jungle_tropical_door", glass="minecraft:glass_pane", window="mcwwindows:jungle_window",
    light=S("mcwlights:jungle_ceiling_fan_light", lit=True), roof_pitch="mcwroofs:jungle", furniture_wood="jungle", rug="green")
ATLAS = Style(
    wall="minecraft:white_concrete", accent="minecraft:polished_andesite", pilaster="ad_astra:iron_plating",
    base="minecraft:polished_andesite", base_slab="minecraft:polished_andesite_slab", trim_slab="minecraft:smooth_stone_slab",
    cornice="minecraft:polished_andesite_stairs", parapet="minecraft:andesite_wall", floor="minecraft:polished_andesite",
    ceiling="minecraft:white_concrete", roof="minecraft:light_gray_concrete", interior="minecraft:white_concrete",
    door="mcwdoors:metal_windowed_door", glass="minecraft:light_blue_stained_glass_pane", light=k.CEILING_LIGHT_OFF,
    lobby_floor="minecraft:polished_diorite", furniture_wood="birch", rug="blue")
NEXUS = Style(
    wall="minecraft:gray_concrete", accent="minecraft:polished_andesite", pilaster="immersiveengineering:sheetmetal_steel",
    base="minecraft:polished_andesite", base_slab="minecraft:polished_andesite_slab", trim_slab="minecraft:polished_andesite_slab",
    cornice="minecraft:polished_andesite_stairs", parapet="minecraft:andesite_wall", floor="minecraft:polished_andesite",
    ceiling="minecraft:light_gray_concrete", roof="minecraft:gray_concrete", interior="minecraft:light_gray_concrete",
    door="mcwdoors:metal_windowed_door", glass="minecraft:gray_stained_glass_pane", light=k.CEILING_LIGHT_OFF,
    furniture_wood="dark_oak", rug="yellow")
AETHER = Style(
    wall="supplementaries:daub", accent="minecraft:stone_bricks", pilaster="minecraft:stripped_spruce_log",
    base="minecraft:stone_bricks", base_slab="minecraft:stone_brick_slab", trim_slab="minecraft:spruce_slab",
    cornice="minecraft:spruce_stairs", parapet="minecraft:stone_brick_wall", floor="minecraft:spruce_planks",
    ceiling="minecraft:spruce_planks", roof="minecraft:dark_prismarine", interior="supplementaries:daub",
    door="mcwdoors:spruce_classic_door", glass="minecraft:glass_pane", window="mcwwindows:spruce_window",
    light=k.lantern(True), roof_pitch="mcwroofs:spruce", furniture_wood="spruce", rug="cyan")
DIRECTORATE = Style(
    wall="minecraft:deepslate_bricks", accent="minecraft:polished_andesite", pilaster="minecraft:polished_deepslate",
    base="minecraft:polished_deepslate", base_slab="minecraft:polished_deepslate_slab", trim_slab="minecraft:polished_andesite_slab",
    cornice="minecraft:deepslate_brick_stairs", parapet="minecraft:deepslate_brick_wall", floor="minecraft:polished_andesite",
    ceiling="minecraft:deepslate_bricks", roof="minecraft:deepslate_tiles", interior="minecraft:light_gray_concrete",
    door="mcwdoors:metal_reinforced_door", glass="minecraft:gray_stained_glass_pane", light=S("minecraft:sea_lantern"),
    furniture_wood="dark_oak", rug="cyan")
ORGS = {"Ascension Industries": ASCENSION, "Helios Energy": HELIOS, "Abyssal Research": ABYSSAL,
        "Genesis Corporation": GENESIS, "Atlas Aerospace": ATLAS, "Nexus Technologies": NEXUS,
        "Aether Institute": AETHER, "Ascension Directorate": DIRECTORATE}
